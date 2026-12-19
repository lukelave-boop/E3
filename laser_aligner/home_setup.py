"""Pinned transport and first-run import for a locally administered E3 Home node."""

from __future__ import annotations

import base64
import hashlib
import ipaddress
import json
import os
import re
import secrets
import socket
import ssl
import tempfile
import time
from pathlib import Path

from .deployment import user_config_path, user_state_root
from .storage import atomic_write_bytes_if_absent, strict_json_loads

PIN = "4d33ca4609790dc7e6459f2122f2ee13a66ac91f8c77325318fb10652bc2bbf7"
PORT = 38767
LIMIT = 24 * 1024 * 1024
NETWORKS = tuple(ipaddress.ip_network(s) for s in ("10.0.0.0/8", "172.16.0.0/12", "192.168.0.0/16"))
CALIBRATION = {
    "profile.json",
    "lens_calibration.json",
    "bed_points.json",
    "bed_calibration.json",
    "honeycomb_support.json",
    "bed_reference.png",
    "bed_reference.jpg",
    "honeycomb_visual_reference.png",
    "honeycomb_visual_reference.json",
    "base_bed_mapping.json",
    "fine_registration.json",
    "accuracy_validation.json",
    "dense_calibration.json",
    "dense_validation.json",
    "dense_confirmation.json",
    "surface_height_calibration.json",
    "fixture_reach.json",
}


def discover(targets=("255.255.255.255",)):
    nonce = secrets.token_bytes(16)
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
        sock.setsockopt(socket.IPPROTO_IP, socket.IP_TTL, 1)
        deadline = time.monotonic() + 1.5
        for _ in range(2):
            for target in targets:
                try:
                    sock.sendto(b"E3HOME1?" + nonce, (target, PORT))
                except OSError:
                    continue  # One unavailable adapter must not block the others.
            until = min(deadline, time.monotonic() + 0.7)
            while time.monotonic() < until:
                sock.settimeout(max(0.001, until - time.monotonic()))
                try:
                    reply, (ip, port) = sock.recvfrom(128)
                except TimeoutError:
                    break
                if (
                    port == PORT
                    and reply == b"E3HOME1!" + nonce
                    and any(ipaddress.ip_address(ip) in net for net in NETWORKS)
                ):
                    return ip
    return None


def fetch(ip):
    return _exchange(ip, b"E3HOME1\n")


def head(ip):
    return _exchange(ip, b"E3HEAD1\n")


def save(ip, payload):
    encoded = json.dumps(payload, allow_nan=False, separators=(",", ":")).encode()
    if len(encoded) > LIMIT:
        raise ValueError("Calibration exceeds Home transfer limit")
    return _exchange(ip, b"E3SAVE1\n" + len(encoded).to_bytes(4, "big") + encoded)


def _exchange(ip, request):
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    context.check_hostname = False
    # Exact DER pin replaces CA validation for this private self-signed node.
    context.verify_mode = ssl.CERT_NONE
    context.minimum_version = ssl.TLSVersion.TLSv1_3
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as raw:
        raw.settimeout(3)
        raw.setsockopt(socket.IPPROTO_IP, socket.IP_TTL, 1)
        raw.connect((ip, PORT))
        with context.wrap_socket(raw) as conn:
            if not secrets.compare_digest(hashlib.sha256(conn.getpeercert(True)).hexdigest(), PIN):
                raise ValueError("Unrecognized Home node")
            conn.sendall(request)
            end = time.monotonic() + 10
            data = bytearray()
            while len(data) <= LIMIT:
                remaining = end - time.monotonic()
                if remaining <= 0:
                    raise TimeoutError
                conn.settimeout(remaining)
                part = conn.recv(65536)
                if not part:
                    return strict_json_loads(data.decode("utf-8"))
                data.extend(part)
            raise ValueError("Home profile too large")


def _encode(obj):
    return (json.dumps(obj, allow_nan=False) + "\n").encode()


def install(root: Path, ip: str, profile: dict) -> Path:
    from .calibration.profiles import signature_from_camera_settings
    from .config import load_settings
    from .machine.profiles import MachineRegistry

    config = root / "config/network-local.json"
    machines = root / "data/machines.json"
    if "revision" in profile:
        from .home_profile import validate_profile

        validate_profile(profile, ip)
    token = profile["token"]
    if not isinstance(token, str) or not 24 <= len(token.strip()) <= 4096:
        raise ValueError("Invalid Home credential")
    payload = profile["config"]
    payload["app"]["data_dir"] = "../data"
    with tempfile.TemporaryDirectory() as staging:
        temp = Path(staging)
        (temp / "config.json").write_bytes(_encode(payload))
        settings = load_settings(temp / "config.json")
        registry = MachineRegistry(temp / "machines.json")
        registry.path.write_bytes(_encode(profile["registry"]))
        registry.load()
        port = f"e3bridge://{ip}:8765"
        if (
            len(registry.machines()) != 1
            or registry.resolve_machine().machine.port != port
            or settings.machine.port != port
            or settings.camera.device != f"e3camera://{ip}:8766"
        ):
            raise ValueError("Home profile endpoints do not match the authenticated node")
        key = signature_from_camera_settings(settings.camera).key
    files = {
        machines: _encode(profile["registry"]),
        root / "secrets/bridge-token.txt": token.strip().encode(),
        root / "first-run.json": _encode({"schema_version": 1, "deferred": False, "configured": True}),
    }
    for name, value in profile.get("calibration", {}).items():
        if name not in CALIBRATION and not re.fullmatch(r"camera_endpoint_bindings/[a-f0-9]{64}\.json", name):
            raise ValueError("Unexpected calibration file")
        files[root / "data/calibration_profiles" / key / name] = base64.b64decode(value, validate=True)
    for suffix, value in profile.get("sidecars", {}).items():
        if suffix not in (".laser-focus.json", ".z-limits.json"):
            raise ValueError("Unexpected config sidecar")
        files[config.with_name(config.name + suffix)] = _encode(value)
    files[config] = _encode(payload)  # Publish last so a partial setup cannot launch.
    for path in files:
        if path.exists() or path.is_symlink() or not path.resolve().is_relative_to(root.resolve()):
            raise FileExistsError("Existing E3 state will not be replaced")
    created = []
    try:
        for path, content in files.items():
            if not atomic_write_bytes_if_absent(path, content):
                raise FileExistsError("Concurrent Home setup")
            created.append(path)
    except Exception:
        for path in reversed(created):
            if path.read_bytes() == files[path]:
                path.unlink()
        raise
    return config


def try_home(address="", *, broadcasts=()) -> tuple[Path | None, str]:
    """Only offer retries on a clean first launch. Never expose profile contents."""
    root = user_state_root()
    if (
        user_config_path() != root / "config/network-local.json"
        or any(os.getenv(k) for k in ("E3_CONFIG_PATH", "E3_BRIDGE_TOKEN", "E3_BRIDGE_TOKEN_FILE", "E3_DEV_TEST"))
        or any(
            (root / path).exists()
            for path in (
                "config/network-local.json",
                "data/machines.json",
                "secrets/bridge-token.txt",
                "first-run.json",
            )
        )
    ):
        return None, ""
    failure = "Home Pi discovery failed. Check your LAN connection or enter the Pi address."
    try:
        if address:
            failure = "Enter the Pi's private IPv4 address."
            ip = str(ipaddress.IPv4Address(address))
            if not any(ipaddress.IPv4Address(ip) in net for net in NETWORKS):
                return None, failure
        else:
            ip = discover(("255.255.255.255", *broadcasts)) if broadcasts else discover()
            if not ip:
                return None, "No Home Pi answered discovery. Enter its LAN address or retry."
        failure = "Could not retrieve a verified Home profile. Check the Pi address and Home service."
        profile = fetch(ip)
        failure = "E3 received the Home profile but could not validate or save it. Check calibration and local files."
        return install(root, ip, profile), ""
    except (OSError, ValueError, KeyError, TypeError, AttributeError, RecursionError):
        return None, failure


def auto_setup() -> Path | None:
    return try_home()[0]
