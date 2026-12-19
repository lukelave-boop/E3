"""Copy a calibrated owner's E3 profile to the Pi over an existing trusted SSH connection."""

from __future__ import annotations

import argparse
import ast
import base64
import hashlib
import io
import ipaddress
import json
import os
import re
import secrets
import ssl
import subprocess
import sys
import time
import zipfile
from pathlib import Path

from laser_aligner.home_setup import CALIBRATION, LIMIT, NETWORKS, PIN, fetch
from laser_aligner.storage import strict_json_loads

ROOT = Path(__file__).resolve().parents[1]
PROFILE = "1920x1080-manual-focus-010"
CONFIG = "config/network-local.json"
TOKEN = "secrets/bridge-token.txt"
REGISTRY = "data/machines.json"
PROFILE_PATH = f"data/calibration_profiles/{PROFILE}"
VENV = '"$HOME/Projects/laser-camera-aligner/.venv/bin/python"'


def _read(root, relative):
    path = root / relative
    if not path.resolve().is_relative_to(root.resolve()) or path.is_symlink() or not path.is_file():
        raise ValueError(f"Missing or unsafe file: {relative}")
    with path.open("rb") as f:
        data = f.read(LIMIT + 1)
    if len(data) > LIMIT:
        raise ValueError("Oversized E3 file")
    return data


def _source(installed, host):
    # Never guess from mtimes, old development scopes, Tailscale backups or camera defaults.
    pointer = strict_json_loads(_read(installed, "last-successful.json").decode("utf-8"))
    name = pointer["scope"]
    version = pointer["version"]
    if not re.fullmatch(r"\d+\.\d+\.\d+", version) or tuple(map(int, version.split("."))) < (0, 8, 60):
        raise ValueError("Open the working installed E3 version 0.8.60 or later first")
    if name != f"{version}-{pointer['revision']}" or not re.fullmatch(r"[0-9a-f]{40}", pointer["revision"]):
        raise ValueError("Unexpected installed E3 version directory")
    root = installed / name
    if root.resolve().parent != installed.resolve() or root.is_symlink():
        raise ValueError("Unexpected E3 location")
    files = {filename: _read(root, filename) for filename in (CONFIG, TOKEN)}
    if (root / REGISTRY).exists():
        files[REGISTRY] = _read(root, REGISTRY)
    cfg = strict_json_loads(files[CONFIG].decode("utf-8-sig"))
    camera = cfg["camera"]
    ctrl = camera["controls"]
    if (
        cfg["machine"]["port"] != f"e3bridge://{host}:8765"
        or camera["device"] != f"e3camera://{host}:8766"
        or (camera["width"], camera["height"]) != (1920, 1080)
        or ctrl.get("focus_automatic_continuous", ctrl.get("focus_auto", 0))
        or ctrl.get("focus_absolute") != 10
        or (root / "config" / cfg["app"].get("data_dir", "../data")).resolve() != (root / "data").resolve()
    ):
        raise ValueError("Use the calibrated Home profile on the LAN with 1920 x 1080 and saved manual focus 10")
    # Staged config is read by Linux. Never send the Windows data path or
    # change the owner's live config to make it portable.
    cfg["app"]["data_dir"] = "../data"
    files[CONFIG] = json.dumps(cfg, allow_nan=False).encode()
    files[TOKEN] = files[TOKEN].decode("utf-8-sig").strip().encode()
    directory = root / PROFILE_PATH
    names = (CALIBRATION - {"fixture_reach.json"}) | {
        p.relative_to(directory).as_posix()
        for p in (directory / "camera_endpoint_bindings").glob("*.json")
        if re.fullmatch(r"[0-9a-f]{64}", p.stem)
    }
    for filename in sorted(names):
        if filename in {"bed_calibration.json", "profile.json", "bed_points.json"} or (directory / filename).exists():
            relative = f"{PROFILE_PATH}/{filename}"
            files[relative] = _read(root, relative)
            if sum(map(len, files.values())) > LIMIT:
                raise ValueError("E3 calibration exceeds the Home service limit")
    return root, files


def _keys(kit):
    if not kit or not kit.is_file():
        return {}  # An already provisioned Pi can reuse its installed certificate.
    # Extract data only. Never execute an older installer or transfer its code.
    line = next((s for s in kit.read_text(encoding="utf-8-sig").splitlines() if s.startswith("BUNDLE=")), "")
    if not line or len(line) > 1_000_000:
        raise ValueError("Expected the original private E3 Home setup file")
    bundle = ast.literal_eval(line.split("=", 1)[1])
    keys = {name: base64.b64decode(bundle[name], validate=True) for name in ("cert.pem", "key.pem")}
    if hashlib.sha256(ssl.PEM_cert_to_DER_cert(keys["cert.pem"].decode("ascii"))).hexdigest() != PIN:
        raise ValueError("The original Home certificate does not match this E3 build")
    return keys


def _bundle(files, keys):
    stream = io.BytesIO()
    with zipfile.ZipFile(stream, "w", zipfile.ZIP_DEFLATED) as z:
        for name, value in files.items():
            z.writestr(f"source/{name}", value)
        for name, value in keys.items():
            z.writestr(name, value)
        for path in [
            ROOT / "scripts/install_home_service.py",
            ROOT / "config/default.json",
            *(ROOT / "laser_aligner").rglob("*.py"),
        ]:
            z.write(path, path.relative_to(ROOT).as_posix())
    return stream.getvalue()


def _ssh(host, user, identity):
    if not any(ipaddress.IPv4Address(host) in net for net in NETWORKS) or not re.fullmatch(r"[a-z_][a-z0-9_-]*", user):
        raise ValueError("Expected a private IPv4 address and a Pi user name")
    ssh = ["ssh", "-o", "StrictHostKeyChecking=yes", "-o", "ConnectTimeout=10"]
    if identity and identity.is_file():
        ssh.extend(["-o", "IdentitiesOnly=yes", "-i", str(identity)])
    return [*ssh, f"{user}@{host}"]


def _check(host, token):
    for _ in range(20):
        try:
            profile = fetch(host)
        except OSError:
            time.sleep(1)
            continue
        if (
            type(profile.get("revision")) is int
            and profile["revision"] >= 1
            and secrets.compare_digest(profile["token"].encode(), token)
            and profile["config"]["machine"]["port"] == f"e3bridge://{host}:8765"
            and "bed_calibration.json" in profile["calibration"]
        ):
            return profile["revision"]
        raise ValueError("Unexpected Pi Home profile")
    raise RuntimeError("Could not verify the new service on the Home LAN")


def run():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--host", required=True)
    p.add_argument("--user", required=True)
    p.add_argument("--identity", type=Path)
    p.add_argument("--owner-kit", type=Path)
    args = p.parse_args()
    ssh = _ssh(args.host, args.user, args.identity)
    installed = Path(os.environ["LOCALAPPDATA"]) / "E3 Positioning System/state-scopes/installed"
    source, files = _source(installed, args.host)
    archive = _bundle(files, _keys(args.owner_kit))
    print(f"Home calibration source: {source}\n1920 x 1080, manual focus 10.")
    print("All devices on the Pi's LAN will be able to get the bridge credential and save calibration.")
    print("Run only on your trusted home network. Close E3 before installing.")
    if input("Install the Pi service now? [y/N] ").strip().lower() not in {"y", "yes"}:
        return
    stage = ".e3-home-stage-" + secrets.token_hex(12)
    receive = (
        f"umask 077 && test -x {VENV} && mkdir {stage} && cd {stage} && "
        "python3 -I -c 'import io,sys,zipfile; zipfile.ZipFile(io.BytesIO(sys.stdin.buffer.read())).extractall()'"
    )
    invoke = ["ssh", "-tt", *ssh[1:]]
    setup = f"cd {stage} && {VENV} -m scripts.install_home_service {args.host}"
    try:
        print(
            "Copying the isolated service and selected calibration over SSH. Use your Pi login if prompted.", flush=True
        )
        subprocess.run([*ssh, receive], input=archive, check=True)
        subprocess.run([*invoke, setup], check=True)
        try:
            revision = _check(args.host, files[TOKEN].decode("utf-8-sig").strip().encode())
        except BaseException:
            print("LAN verification failed. Restoring the previous service.", flush=True)
            subprocess.run([*invoke, setup + " --rollback"], check=True)
            raise
    finally:
        subprocess.run([*ssh, f"rm -rf -- {stage}"], check=False)
    print(f"Verified Pi Home calibration revision {revision} on the LAN. Now open updated E3 on the other PC.")


if __name__ == "__main__":
    try:
        run()
    except Exception as exc:
        # Avoid printing credentials, invalid JSON or the contents of malformed kit files.
        print(
            "Setup stopped.",
            str(exc) if type(exc) in (RuntimeError, ValueError, FileNotFoundError) else type(exc).__name__,
        )
        sys.exit(1)
