"""Revision-aware Home calibration. Only replace a map before constructing AppContext."""

from __future__ import annotations

import base64
import hashlib
import ipaddress
import json
import os
import re
import secrets
import shutil
import tempfile
from pathlib import Path

from . import home_setup as node
from .calibration.profiles import CalibrationProfileSignature
from .home_profile import optics, read_calibration, validate_profile
from .state_scope import _checked_path, _snapshot_tree
from .storage import atomic_write_bytes, atomic_write_json, io_path, strict_json_loads

CONFLICT = ("This PC and the Pi have different calibrations. Both copies were kept. "
            "See Help > Pi calibration to use the Pi copy.")
RESTART = "The Pi has a newer calibration. Restart E3 before using camera placement."
INVALID = "Pi calibration could not be verified. Check machine, camera and bed settings. Local files kept."
PENDING = "Checking local calibration changes before saving them to the Pi."


def _read(path):
    return strict_json_loads(path.read_text(encoding="utf-8-sig"))


def _key(camera):
    return CalibrationProfileSignature(**camera).key


def _digest(camera, files):
    return hashlib.sha256(json.dumps([camera, files], sort_keys=True, allow_nan=False).encode()).hexdigest()


def _revision(response):
    value = response["revision"]
    if type(value) is not int or value < 1:
        raise ValueError("Invalid Home revision")
    return value


def _active(registry):
    return next(m for m in registry["machines"] if m["id"] == registry["active_machine_id"])


def _geometry(cfg, machine):
    return (
        machine["machine"]["work_area"],
        machine["machine"]["protocol"],
        machine["laser"].get("spot_offset_x_mm", 0),
        machine["laser"].get("spot_offset_y_mm", 0),
        cfg.get("calibration", {}).get("bed", {}).get("pixels_per_mm", 4),
    )


def _bound(machine, key):
    return machine.get("camera_profile_id") == key == machine.get("calibration_profile_id")


class HomeSync:
    """A baseline records exactly which local files matched a given Pi revision."""

    def __init__(self, root: Path):
        self.root = root.resolve()
        self.config = self.root / "config/network-local.json"
        self.registry = self.root / "data/machines.json"
        self.profiles = self.root / "data/calibration_profiles"
        self.marker = self.root / "home-calibration.json"
        self.prefer = self.root / "home-use-pi.json"
        self.enabled = False
        self.pending = None
        self.blocked = ""
        self.linked = False

    def _local(self):
        cfg = _read(_checked_path(self.config))
        registry = _read(_checked_path(self.registry))
        active = _active(registry)
        endpoint = f"e3bridge://{self.ip}:8765"
        if (
            cfg["machine"]["port"] != endpoint
            or active["machine"]["port"] != endpoint
            or cfg["camera"]["device"] != f"e3camera://{self.ip}:8766"
            or _checked_path(self.config.parent / cfg["app"]["data_dir"]) != self.root / "data"
            or active["id"] != self.machine_id
        ):
            raise ValueError("Active machine changed")
        return cfg, registry

    def _files(self, camera):
        path = _checked_path(self.profiles / _key(camera))
        return read_calibration(path) if path.exists() else {}

    def _record(self, revision, digest):
        atomic_write_json(self.marker, dict(revision=revision, digest=digest, ip=self.ip, machine=self.machine_id))
        self.base = revision, digest
        self.pending = None
        self.blocked = ""
        self.prefer.unlink(missing_ok=True)

    def prefer_pi(self):
        try:
            atomic_write_json(self.prefer, {"ip": self.ip, "machine": self.machine_id})
            self.enabled = False
            return "Restart E3 to back up this PC’s calibration and load the Pi copy."
        except OSError:
            return "Could not save the choice. Check the E3 folder permissions."

    def startup(self):
        try:
            cfg = _read(_checked_path(self.config))
            match = re.fullmatch(r"e3bridge://([0-9.]+):8765", cfg["machine"]["port"])
            if not match or not any(ipaddress.ip_address(match[1]) in net for net in node.NETWORKS):
                return ""
            self.ip = match[1]
            self.machine_id = _read(_checked_path(self.registry))["active_machine_id"]
            cfg, registry = self._local()
            self.token = _checked_path(self.root / "secrets/bridge-token.txt").read_text(encoding="utf-8-sig").strip()
            if not self.token or os.getenv("E3_BRIDGE_TOKEN", self.token) != self.token:
                return ""
            self.linked = self.marker.exists() or self.prefer.exists()
            profile = node.fetch(self.ip)
            if "revision" not in profile:  # Original one-time Home provider.
                return ""
            validate_profile(profile, self.ip)
            if not secrets.compare_digest(self.token.encode(), profile["token"].encode()):
                return "Pi calibration requires the same Home credential. Local configuration kept."
            self.enabled = True
            revision = _revision(profile)
            self.active = optics(cfg)
            self.base = None
            if self.marker.exists():
                baseline = _read(_checked_path(self.marker))
                if baseline["ip"] != self.ip or baseline["machine"] != self.machine_id:
                    raise ValueError("Different machine")
                self.base = _revision(baseline), baseline["digest"]
            use_pi = self.prefer.exists() and _read(_checked_path(self.prefer)) == {
                "ip": self.ip, "machine": self.machine_id,
            }
            remote = optics(profile["config"])
            files = self._files(self.active)
            here = _digest(self.active, files)
            there = _digest(remote, profile["calibration"])
            machine = _active(registry)
            source = _active(profile["registry"])
            self.geometry = _geometry(profile["config"], source)
            if _geometry(cfg, machine) != self.geometry:
                self.enabled = False
                return "Home machine dimensions, laser offset or controller differ. Check Machine Setup before sharing calibration."
            if any(
                m["id"] != self.machine_id and _key(remote) in (m.get("calibration_profile_id"), m.get("camera_profile_id"))
                for m in registry["machines"]
            ):
                self.enabled = False
                return "Another saved machine also uses this profile. Shared calibration is paused."
            if self.base and revision < self.base[0] and not use_pi:
                self.blocked = CONFLICT
            elif here == there and _bound(machine, _key(remote)) and not use_pi:
                self._record(revision, there)
            elif not use_pi and self.base and self.base[0] == revision and self.base[1] == there:
                # Local edits survived a shutdown or an offline session.
                return PENDING
            elif not use_pi and (
                (self.base and self.base[1] != here)
                or (not self.base and set(files) - {"profile.json"})
                or (remote != self.active and set(self._files(remote)) - {"profile.json"})
            ):
                self.blocked = CONFLICT
            else:
                self._replace(cfg, registry, profile, here)
                self.active = remote
                self._record(revision, there)
                return f"Loaded Pi calibration revision {revision}. Verify camera alignment before use."
            return self.blocked
        except Exception:
            # A profile or network problem must never start the wizard over configured state.
            verified = self.enabled
            self.enabled = False
            if verified or self.linked:
                return "Pi sync unavailable. Check Home connection and calibration before use, then restart E3."
            return ""

    def _replace(self, cfg, registry, profile, here):
        camera = profile["config"]["camera"]
        key = _key(optics(profile["config"]))
        target = _checked_path(self.profiles / key)
        backups = io_path(_checked_path(self.root / "backups/home-calibration"), tree=True)
        backups.mkdir(parents=True, exist_ok=True)
        backup = Path(tempfile.mkdtemp(dir=backups))
        original = _snapshot_tree(target)
        # Keep local image sets and diagnostics. Only the validated shareable files are replaced.
        with tempfile.TemporaryDirectory(dir=backups) as staging:
            new = Path(staging) / key
            if target.exists():
                shutil.copytree(io_path(target, tree=True), new)
                for name in read_calibration(target):
                    (new / name).unlink()
            for name, content in profile["calibration"].items():
                atomic_write_bytes(new / name, base64.b64decode(content, validate=True))
            if (self._local() != (cfg, registry) or _snapshot_tree(target) != original
                    or _digest(self.active, self._files(self.active)) != here):
                raise ValueError("Local state changed during import")
            shutil.copyfile(self.config, backup / self.config.name)
            shutil.copyfile(self.registry, backup / self.registry.name)
            for field in ("width", "height", "controls", "fourcc"):
                if field in camera:
                    cfg["camera"][field] = camera[field]
            machine = _active(registry)
            machine["camera_profile_id"] = machine["calibration_profile_id"] = key
            if target.exists():
                target.rename(backup / key)
            try:
                target.parent.mkdir(parents=True, exist_ok=True)
                new.rename(target)
                atomic_write_json(self.registry, registry)
                atomic_write_json(self.config, cfg)
            except Exception:
                if target.exists():
                    target.rename(new)
                if (backup / key).exists():
                    (backup / key).rename(target)
                for path in (self.registry, self.config):
                    atomic_write_bytes(path, (backup / path.name).read_bytes())
                raise

    def poll(self):
        if not self.enabled or self.blocked:
            return self.blocked
        try:
            cfg, registry = self._local()
            camera = optics(cfg)
            if _geometry(cfg, _active(registry)) != self.geometry:
                return "Machine geometry changed. Restart E3 to review Pi calibration."
            if camera != self.active:
                return "Restart E3 to select the saved focus before sharing calibration."
            if not _bound(_active(registry), _key(camera)):
                return "Review and bind the optical profile in Machine Setup before sharing calibration."
            files = self._files(camera)
            digest = _digest(camera, files)
            revision, baseline = self.base
            if self.prefer.exists():
                return "Restart E3 to load the Pi calibration."
            if _revision(node.head(self.ip)) != revision:
                self.blocked = RESTART if digest == baseline else CONFLICT
                return self.blocked
            if digest == baseline:
                self.pending = None
                return ""
            if "bed_calibration.json" not in files:
                return "Local map incomplete. The Pi keeps the last valid calibration."
            if digest != self.pending:
                self.pending = digest
                return PENDING
            result = node.save(self.ip, dict(token=self.token, revision=revision, camera=camera, calibration=files))
            if result.get("ok") is not True:
                if result.get("error") == "conflict":
                    self.blocked = CONFLICT
                    return self.blocked
                return INVALID
            saved = _revision(result)
            if saved not in (revision, revision + 1):
                return INVALID
            self._record(saved, digest)
            return f"Saved calibration revision {saved} on the Pi."
        except Exception:
            self.pending = None
            return "Could not sync calibration. Check the Home connection and camera settings. E3 will retry."
