"""Portable optical evidence for a single E3 Home machine.

The owner supplies the initial settings. Later saves carry only optical
settings and validated profile files. Machine policy and live Pi state
never come from those saves.
"""

from __future__ import annotations

import base64
import copy
import hashlib
import ipaddress
import json
import re
import tempfile
from dataclasses import asdict
from pathlib import Path

from .calibration.profiles import CalibrationProfileSignature, signature_from_camera_settings, signature_from_values
from .config import DEFAULT_CONFIG, Settings, load_settings
from .errors import LaserAlignerError
from .home_setup import CALIBRATION, LIMIT, NETWORKS
from .machine.network_transport import parse_bridge_uri
from .machine.profiles import MachineRegistry
from .state_scope import _checked_path
from .storage import io_path, strict_json_loads

_BINDING = re.compile(r"camera_endpoint_bindings/[a-f0-9]{64}\.json")
_INVALID = (KeyError, IndexError, TypeError, AttributeError, RecursionError, OverflowError, LaserAlignerError)


def optics(config: dict) -> dict:
    """Return the transport's four optical fields, including E3 defaults."""
    defaults = DEFAULT_CONFIG["camera"]
    camera = config["camera"]
    return asdict(signature_from_values(
        width=camera.get("width", defaults["width"]),
        height=camera.get("height", defaults["height"]),
        controls={**defaults["controls"], **camera.get("controls", {})},
    ))


def _read(path: Path, limit: int = LIMIT) -> bytes:
    path = _checked_path(path)
    if not path.is_file() or path.stat().st_size > limit:
        raise ValueError(f"Missing or oversized E3 file: {path.name}")
    with path.open("rb") as stream:
        data = stream.read(limit + 1)
    if len(data) > limit:
        raise ValueError("E3 file changed size")
    return data


def read_calibration(directory: Path) -> dict:
    """Read only named profile artifacts. Do not recurse into evidence photos."""
    directory = _checked_path(directory)
    names = set(CALIBRATION) - {"fixture_reach.json"}
    bindings = _checked_path(directory / "camera_endpoint_bindings")
    if bindings.is_dir():
        for item in bindings.iterdir():
            name = f"camera_endpoint_bindings/{item.name}"
            if _BINDING.fullmatch(name):
                names.add(name)
    result = {}
    remaining = LIMIT
    for name in sorted(names):
        path = _checked_path(io_path(directory / name))
        if path.exists():
            encoded = base64.b64encode(_read(path, remaining)).decode("ascii")
            remaining -= len(encoded)
            if remaining < 0:
                raise ValueError("Home calibration is too large")
            result[name] = encoded
    return result


def _validate_evidence(files: dict, settings: Settings, temp: Path) -> None:
    from .app import _camera_provenance_matches
    from .calibration.bed import BedCalibration, BedMapper
    from .calibration.lens import LensModel
    from .calibration.support import HoneycombSupportReference
    from .calibration.surface import SurfaceCalibrationStore
    from .imaging import probe_encoded_image_dimensions

    signature = signature_from_camera_settings(settings.camera)
    size = (signature.width, signature.height)
    records = {}
    for name, value in files.items():
        if name == "fixture_reach.json" or (name not in CALIBRATION and not _BINDING.fullmatch(name)):
            raise ValueError("Unexpected Home calibration file")
        if not isinstance(value, str):
            raise ValueError("Home calibration file must be base64")
        payload = base64.b64decode(value, validate=True)
        if name.endswith((".png", ".jpg")):
            if probe_encoded_image_dimensions(payload) != size:
                raise ValueError("Camera reference has the wrong size")
            continue
        obj = strict_json_loads(payload.decode("utf-8"))
        # Reject exponent overflow as well as literal non-finite values.
        json.dumps(obj, allow_nan=False)
        if not isinstance(obj, dict) and name != "bed_points.json":
            raise ValueError("Expected a calibration object")
        if _BINDING.fullmatch(name) and (
            len(payload) > 1024 or set(obj) != {"schema_version", "identity"} or obj["schema_version"] != 1
            or not re.fullmatch("[a-f0-9]{64}", obj["identity"])
        ):
            raise ValueError("Invalid camera binding")
        if name == "surface_height_calibration.json":
            (temp / name).write_bytes(payload)
            SurfaceCalibrationStore(temp).load()
        records[name] = obj

    if json.dumps(records.get("profile.json"), sort_keys=True) != json.dumps(signature.to_dict(), sort_keys=True):
        raise ValueError("The saved optical profile does not match camera settings")
    if "bed_calibration.json" not in records or "bed_points.json" not in records:
        raise ValueError("Home requires a solved bed map and its matching observations")
    raw = records["bed_calibration.json"]
    bed = BedCalibration.from_dict(raw)
    points = BedMapper._points_from_payload(records["bed_points.json"])
    # A subsequent registration homography may fit a different number of
    # observations. Compare against the original model's sample count.
    original = bed.refinement_base or bed
    if len(points) != original.point_count or points != BedMapper._points_from_payload(raw["points"]):
        raise ValueError("Bed-map points do not match the saved solution")
    if (bed.image_width, bed.image_height) != size:
        raise ValueError("Bed map has the wrong resolution")
    lens_id = None
    if "lens_calibration.json" in records:
        lens = LensModel.from_dict(records["lens_calibration.json"])
        if lens.image_size != size:
            raise ValueError("Lens model has the wrong resolution")
        lens_id = lens.model_id
    saved = bed.provenance
    if not saved or (
        saved.get("schema_version") != 1 or saved["lens_model_id"] != lens_id
        or saved["work_area"] != asdict(settings.machine.work_area)
        or saved["pixels_per_mm"] != settings.calibration.bed.pixels_per_mm
    ):
        raise ValueError("Bed-map lens, work area or resolution does not match this machine")
    camera = settings.camera
    current = {key: getattr(camera, key) for key in ("width", "height", "device", "fourcc", "controls")}
    if not _camera_provenance_matches(saved["camera"], current, camera.device):
        # A previously enrolled endpoint alias is rechecked against the live
        # camera identity by AppContext before the map can be used.
        canonical = json.dumps(bed.to_dict(), sort_keys=True, allow_nan=False, separators=(",", ":"))
        digest = hashlib.sha256(canonical.encode()).hexdigest()
        previous = saved["camera"]["device"]
        if (
            not previous.startswith("e3camera://")
            or f"camera_endpoint_bindings/{digest}.json" not in records
            or {**current, "device": previous} != saved["camera"]
        ):
            raise ValueError("Bed map belongs to different camera settings")
    if "honeycomb_support.json" in records:
        HoneycombSupportReference.from_dict(records["honeycomb_support.json"])


def validate_profile(profile: dict, ip: str) -> None:
    """Validate a complete snapshot without installing or connecting anything."""
    try:
        if set(profile) - {"token", "config", "registry", "calibration", "revision"}:
            raise ValueError("Unexpected Home profile field")
        version = profile.get("revision", 1)
        if type(version) is not int or version < 1:
            raise ValueError("Invalid Home revision")
        if not any(ipaddress.IPv4Address(ip) in network for network in NETWORKS):
            raise ValueError("Expected a local IPv4 address")
        if len(json.dumps(profile, allow_nan=False, separators=(",", ":"))) > LIMIT:
            raise ValueError("Home profile is too large")
        token = profile["token"]
        if not isinstance(token, str) or not re.fullmatch(r"[!-~]{24,4096}", token):
            raise ValueError("Invalid Home credential")
        config = profile["config"]
        if config["app"]["data_dir"] != "../data":
            raise ValueError("Home configuration needs a portable data directory")
        with tempfile.TemporaryDirectory() as staging:
            temp = Path(staging)
            source = temp / "config/network-local.json"
            source.parent.mkdir()
            source.write_text(json.dumps(config), encoding="utf-8")
            settings = load_settings(source)
            registry = MachineRegistry(temp / "machines.json")
            registry.path.write_text(json.dumps(profile["registry"]), encoding="utf-8")
            registry.load()
            machine = registry.active_machine
            if (
                len(profile["registry"]["machines"]) != 1
                or settings.machine.port != f"e3bridge://{ip}:8765"
                or settings.camera.device != f"e3camera://{ip}:8766"
                or machine.machine != settings.machine or machine.laser != settings.laser
            ):
                raise ValueError("Expected a single matching Home controller and camera")
            signature = signature_from_camera_settings(settings.camera)
            if (
                machine.camera_profile_id != signature.key or machine.calibration_profile_id != signature.key
                or signature.focus_absolute > 250 or signature.width * signature.height > 64_000_000
            ):
                raise ValueError("Bind this machine to the active optical profile before sharing")
            _validate_evidence(profile["calibration"], settings, temp)
    except _INVALID as exc:
        raise ValueError("Malformed Home calibration profile") from exc


def updated_profile(profile: dict, camera: dict, calibration: dict) -> dict:
    """Build a replacement without accepting a client-supplied machine or token."""
    try:
        signature = CalibrationProfileSignature(**camera)
        result = copy.deepcopy(profile)
        config = result["config"]
        previous = optics(config)
        if camera == previous:
            for name, value in profile["calibration"].items():
                if _BINDING.fullmatch(name) and calibration.get(name) != value:
                    raise ValueError("Cannot remove or replace an enrolled camera identity")
        else:
            target = config["camera"]
            target.update(width=signature.width, height=signature.height)
            target.setdefault("controls", {}).update(
                focus_auto=int(signature.autofocus),
                focus_automatic_continuous=int(signature.autofocus),
                focus_absolute=signature.focus_absolute,
            )
        machine = result["registry"]["machines"][0]
        machine.update(camera_profile_id=signature.key, calibration_profile_id=signature.key)
        result["calibration"] = copy.deepcopy(calibration)
        validate_profile(result, parse_bridge_uri(config["machine"]["port"]).host)
        return result
    except _INVALID as exc:
        raise ValueError("Malformed Home calibration update") from exc


def export_profile(root: Path, ip: str) -> dict:
    """Read one installed version. Never migrate or modify the owner's files."""
    root = _checked_path(root)
    source = _checked_path(root / "config/network-local.json")
    config = strict_json_loads(_read(source).decode("utf-8-sig"))
    # The installer checks the original data path on the owner's computer.
    # Resolve only the staged portable copy on the Pi, never the Windows path.
    config["app"] = {**DEFAULT_CONFIG["app"], "open_browser": False, "data_dir": "../data"}
    data = _checked_path(root / "data")
    registry_path = _checked_path(data / "machines.json")
    # MachineRegistry may migrate a legacy/deprecated entry when it loads.
    # Run even those migrations only on a disposable copy.
    with tempfile.TemporaryDirectory() as staging:
        candidate = Path(staging) / "config" / source.name
        candidate.parent.mkdir()
        candidate.write_text(json.dumps(config), encoding="utf-8")
        settings = load_settings(candidate)
        path = Path(staging) / "machines.json"
        if registry_path.exists():
            path.write_text(_read(registry_path).decode("utf-8-sig"), encoding="utf-8")
        registry = MachineRegistry.load_or_migrate(settings, path)
        active = registry.active_machine.to_dict()
    config["machine"] = active["machine"]
    config["laser"] = active["laser"]
    config["camera"] = asdict(settings.camera)
    key = signature_from_camera_settings(settings.camera).key
    profile = {
        "config": config,
        "registry": {"schema_version": 1, "active_machine_id": active["id"], "machines": [active]},
        "token": _read(root / "secrets/bridge-token.txt", 8192).decode("utf-8-sig").strip(),
        "calibration": read_calibration(data / "calibration_profiles" / key),
    }
    validate_profile(profile, ip)
    return profile
