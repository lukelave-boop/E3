"""Pi half of the Home installer. Run as the machine owner, never as root."""

from __future__ import annotations

import argparse
import hashlib
import os
import re
import shutil
import ssl
import subprocess
import sys
from pathlib import Path

from laser_aligner.home_node import Revisions, _interface
from laser_aligner.home_profile import export_profile
from laser_aligner.home_setup import PIN
from laser_aligner.storage import atomic_write_json, strict_json_loads

SERVICE = "e3-home-sync.service"
LEGACY = "e3-home-setup.service"
UNITS = Path("/etc/systemd/system")
OLD_FILES = Path("/var/lib/e3-home-setup")
HOME = Path.home() / ".e3-home-sync"
CURRENT = HOME / "current"
STATE = HOME / "state"
SEED = STATE / "seed.json"
DB = STATE / "revisions.db"
RECEIPT = Path("install-receipt.json")


def _nic(host):
    for nic in Path("/sys/class/net").iterdir():
        try:
            if str(_interface(nic.name).ip) == host:
                return nic.name
        except (ValueError, OSError):
            pass
    raise ValueError("No physical LAN interface matches the configured Pi address")


def _unit(user, python, nic):
    if not re.fullmatch(r"[a-z_][a-z0-9_-]*", user) or not re.fullmatch(r"[a-zA-Z0-9_.-]+", nic):
        raise ValueError("Unexpected service user or interface")
    for path in (python, HOME):
        if not re.fullmatch(r"/[a-zA-Z0-9_./-]+", str(path)):
            raise ValueError("Unexpected Home installation path")
    return f"""[Unit]
Description=E3 Home calibration
After=network-online.target
Wants=network-online.target

[Service]
User={user}
WorkingDirectory={CURRENT}
ExecStart={python} -B -m laser_aligner.home_node --interface {nic} --profile {SEED} --state {DB} --cert {CURRENT}/cert.pem --key {CURRENT}/key.pem
UMask=0077
NoNewPrivileges=yes
ProtectSystem=strict
ReadWritePaths={STATE}
PrivateDevices=yes
PrivateTmp=yes
RestrictAddressFamilies=AF_UNIX AF_INET
CapabilityBoundingSet=
Restart=on-failure
RestartSec=10

[Install]
WantedBy=multi-user.target
"""


def _control(*args):
    subprocess.run(["sudo", "systemctl", *args], check=True)


def _status(unit, action):
    return subprocess.run(["systemctl", action, "--quiet", unit]).returncode == 0


def _credentials(release):
    source = Path.cwd() if Path("cert.pem").is_file() else CURRENT if CURRENT.is_dir() else OLD_FILES
    for name in ("cert.pem", "key.pem"):
        if not (source / name).is_file():
            raise ValueError("Place the original private E3-Enable-Home.cmd beside the installer and retry")
        shutil.copyfile(source / name, release / name)
    cert = (release / "cert.pem").read_text(encoding="ascii")
    if hashlib.sha256(ssl.PEM_cert_to_DER_cert(cert)).hexdigest() != PIN:
        raise ValueError("Unrecognized E3 Home certificate")
    ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER).load_cert_chain(release / "cert.pem", release / "key.pem")


def _point(target):
    link = HOME / f"next-{os.getpid()}"
    link.symlink_to(target, target_is_directory=True)
    os.replace(link, CURRENT)


def _restore():
    prior = strict_json_loads(RECEIPT.read_text())
    if CURRENT.is_symlink():
        if CURRENT.readlink().name != Path.cwd().name:
            raise RuntimeError("Service changed during setup. Check the Pi before restoring")
        if (UNITS / SERVICE).is_file():
            _control("stop", SERVICE)
            if not prior["enabled"]:
                _control("disable", SERVICE)
            if not prior["unit"]:
                subprocess.run(["sudo", "rm", "--", str(UNITS / SERVICE)], check=True)
                _control("daemon-reload")
        if prior["current"]:
            _point(prior["current"])
            if prior["active"]:
                _control("start", SERVICE)
        else:
            CURRENT.unlink()
    if prior["legacy_enabled"]:
        _control("enable", LEGACY)
    if prior["legacy_active"]:
        _control("start", LEGACY)
    print("Previous service state restored. Shared calibration history was retained.")


def _prepare(release, host):
    release.mkdir(mode=0o700)
    _credentials(release)
    shutil.copytree("laser_aligner", release / "laser_aligner", ignore=shutil.ignore_patterns("__pycache__"))
    shutil.copytree("config", release / "config")
    if SEED.is_file():
        if not DB.is_file():
            raise ValueError("Existing seed without its database. Recover the Pi history before retrying")
        seed = strict_json_loads(SEED.read_text(encoding="utf-8"))
        if seed["token"] != Path("source/secrets/bridge-token.txt").read_text(encoding="utf-8-sig").strip():
            raise ValueError("The Pi uses a different Home credential")
        print("Preserving the existing Pi calibration and revision history.")
        Revisions(DB, seed, host)
    else:
        if DB.exists():
            raise ValueError("Existing database without its seed. Recover the Pi seed before retrying")
        seed = export_profile(Path("source"), host)
        # Stage a complete initial store before publishing its directory.
        stage = release / "bootstrap"
        stage.mkdir(mode=0o700)
        atomic_write_json(stage / SEED.name, seed)
        Revisions(stage / DB.name, seed, host)
        stage.rename(STATE)


def install(host):
    import pwd

    nic = _nic(host)
    user = pwd.getpwuid(os.getuid()).pw_name
    unit = _unit(user, sys.executable, nic)
    target = UNITS / SERVICE
    if target.is_symlink() or (target.exists() and target.read_text() != unit):
        raise ValueError("Unrecognized Home sync service. No changes made")
    old = UNITS / LEGACY
    if old.is_symlink() or (
        old.exists()
        and "ExecStart=/usr/bin/python3 -I /var/lib/e3-home-setup/provider.py" not in old.read_text().splitlines()
    ):
        raise ValueError("Unrecognized older Home service. No changes made")
    if CURRENT.is_symlink() and (CURRENT.resolve().parent != HOME.resolve() or not CURRENT.is_dir()):
        raise ValueError("Invalid previous Pi service directory")
    prior = {
        "current": str(CURRENT.readlink()) if CURRENT.is_symlink() else "",
        "unit": target.exists(),
        "enabled": target.exists() and _status(SERVICE, "is-enabled"),
        "active": target.exists() and _status(SERVICE, "is-active"),
        "legacy_enabled": old.exists() and _status(LEGACY, "is-enabled"),
        "legacy_active": old.exists() and _status(LEGACY, "is-active"),
    }
    if target.exists() != bool(prior["current"]):
        raise ValueError("Incomplete previous Home service. Check the Pi before retrying")
    HOME.mkdir(mode=0o700, exist_ok=True)
    if HOME.is_symlink() or HOME.stat().st_mode & 0o077:
        raise ValueError("Home service files require a private directory")
    release = HOME / Path.cwd().name
    subprocess.run(["sudo", "-v"], check=True)
    _prepare(release, host)
    atomic_write_json(RECEIPT, prior)
    _point(release)
    try:
        if prior["legacy_enabled"] or prior["legacy_active"]:
            _control("disable", "--now", LEGACY)
        if not target.exists():
            subprocess.run(["sudo", "tee", str(target)], input=unit.encode(), stdout=subprocess.DEVNULL, check=True)
            _control("daemon-reload")
        _control("enable", SERVICE)
        _control("restart", SERVICE)
    except BaseException:
        _restore()
        raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("host")
    parser.add_argument("--rollback", action="store_true")
    args = parser.parse_args()
    if sys.platform != "linux" or not os.getuid() or not re.fullmatch(r"\.e3-home-stage-[0-9a-f]{24}", Path.cwd().name):
        raise RuntimeError("Run via the owner installer as the unprivileged Pi user")
    os.umask(0o077)
    if args.rollback:
        _restore()
    else:
        install(args.host)


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(
            "Home service setup failed.",
            str(exc) if type(exc) in (RuntimeError, ValueError, OSError) else type(exc).__name__,
        )
        sys.exit(1)
