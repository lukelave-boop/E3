import io
import json
import os
import sys
import zipfile
from pathlib import Path

import pytest
from test_home_profile import IP, make_profile

from laser_aligner import home_setup
from scripts import install_home_service as service
from scripts import install_home_sync as owner


@pytest.fixture
def source(tmp_path):
    installed = tmp_path / "installed"
    scope = f"0.8.60-{'f' * 40}"
    root = installed / scope
    profile = make_profile(tmp_path)
    home_setup.install(root, IP, profile)
    (installed / "last-successful.json").write_text(json.dumps(dict(scope=scope, version="0.8.60", revision="f" * 40)))
    return installed, root


def test_owner_only_shares_active_calibration(source, monkeypatch, tmp_path):
    installed, root = source
    (root / owner.PROFILE_PATH / "capture.jpg").write_bytes(b"private")
    (root / "config/network-local.json.z-limits.json").write_text("{}")
    original = (root / owner.CONFIG).read_bytes()
    selected, files = owner._source(installed, IP)
    assert selected == root
    assert len(files) == 6
    archive = owner._bundle(files, {})
    with zipfile.ZipFile(io.BytesIO(archive)) as z:
        assert "laser_aligner/home_node.py" in z.namelist()
        assert not any("capture.jpg" in n or "z-limits" in n for n in z.namelist())
        assert f"source/{owner.TOKEN}" in z.namelist()
        z.extractall(tmp_path / "stage")
    assert (root / owner.CONFIG).read_bytes() == original
    monkeypatch.chdir(tmp_path / "stage")
    monkeypatch.setattr(service, "_credentials", lambda _: None)
    state = tmp_path / "state"
    monkeypatch.setattr(service, "STATE", state)
    monkeypatch.setattr(service, "SEED", state / "seed.json")
    monkeypatch.setattr(service, "DB", state / "revisions.db")
    service._prepare(tmp_path / "release", IP)
    seed = service.SEED.read_bytes()
    assert json.loads(seed)["token"] == "a" * 32
    Path("source", owner.CONFIG).unlink()
    service._prepare(tmp_path / "release2", IP)
    assert service.SEED.read_bytes() == seed
    Path("source", owner.TOKEN).write_text("other")
    with pytest.raises(ValueError, match="different"):
        service._prepare(tmp_path / "release3", IP)


def test_refuse_unmatched_camera_and_bad_scope(source):
    installed, root = source
    config = json.loads((root / owner.CONFIG).read_bytes())
    config["camera"]["controls"]["focus_absolute"] = 40
    (root / owner.CONFIG).write_text(json.dumps(config))
    with pytest.raises(ValueError, match="manual focus"):
        owner._source(installed, IP)
    pointer = installed / "last-successful.json"
    pointer.write_text(json.dumps(dict(scope="../bad", version="0.8.60", revision="f" * 40)))
    with pytest.raises(ValueError, match="directory"):
        owner._source(installed, IP)


def test_owner_arguments_and_kit(tmp_path):
    assert "StrictHostKeyChecking=yes" in owner._ssh(IP, "example", None)
    for host, user in [("8.8.8.8", "example"), (IP, "-oBad"), ("localhost", "example")]:
        with pytest.raises(ValueError):
            owner._ssh(host, user, None)
    kit = tmp_path / "private.cmd"
    assert not owner._keys(kit)
    kit.write_text("BUNDLE=exit(0)")
    with pytest.raises(ValueError):
        owner._keys(kit)
    kit.write_text("BUNDLE={'cert.pem':'ZmFrZQ==','key.pem':'ZmFrZQ=='}")
    with pytest.raises(ValueError):
        owner._keys(kit)


def test_network_check_rejects_bad_profile(monkeypatch):
    profile = {
        "revision": 2,
        "config": {"machine": {"port": f"e3bridge://{IP}:8765"}},
        "token": "test",
        "calibration": {"bed_calibration.json": "data"},
    }
    monkeypatch.setattr(owner, "fetch", lambda host: profile)
    assert owner._check(IP, b"test") == 2
    with pytest.raises(ValueError):
        owner._check(IP, b"wrong")
    del profile["revision"]
    with pytest.raises(ValueError):
        owner._check(IP, b"test")


@pytest.mark.skipif(sys.platform != "linux", reason="Pi service installation")
def test_systemd_rollback_preserves_prior_service(tmp_path, monkeypatch):
    stage = tmp_path / "stage"
    stage.mkdir()
    monkeypatch.chdir(stage)
    monkeypatch.setattr(service, "HOME", tmp_path)
    monkeypatch.setattr(service, "CURRENT", tmp_path / "current")
    monkeypatch.setattr(service, "UNITS", tmp_path)
    unit = service._unit("operator", "/path/to/python", "eth0")
    assert "User=operator" in unit and "PrivateDevices=yes" in unit
    assert "hardware-node" not in unit
    (tmp_path / service.SERVICE).write_text(unit)
    calls = []
    monkeypatch.setattr(service, "_control", lambda *args: calls.append(args))
    service._point(stage)
    prior = dict(
        current=str(tmp_path / "old"), active=True, enabled=True, legacy_active=False, legacy_enabled=False, unit=True
    )
    service.RECEIPT.write_text(json.dumps(prior))
    service._restore()
    assert os.readlink(service.CURRENT) == prior["current"]
    assert calls == [("stop", service.SERVICE), ("start", service.SERVICE)]


@pytest.mark.skipif(sys.platform != "linux", reason="Pi service installation")
def test_failed_activation_restores_old_provider(tmp_path, monkeypatch):
    stage = tmp_path / "stage"
    stage.mkdir()
    units = tmp_path / "units"
    units.mkdir()
    (units / service.LEGACY).write_text("ExecStart=/usr/bin/python3 -I /var/lib/e3-home-setup/provider.py\n")
    home = tmp_path / "home"
    monkeypatch.chdir(stage)
    monkeypatch.setattr(service, "UNITS", units)
    monkeypatch.setattr(service, "HOME", home)
    monkeypatch.setattr(service, "CURRENT", home / "current")
    monkeypatch.setattr(service, "_nic", lambda _: "eth0")
    monkeypatch.setattr(service, "_unit", lambda *args: "safe")
    monkeypatch.setattr(service, "_status", lambda *_: True)
    monkeypatch.setattr(service, "_prepare", lambda path, _: path.mkdir())
    calls = []

    def sudo(args, **kwargs):
        assert args[0] == "sudo"
        if args[1] == "tee":
            Path(args[2]).write_bytes(kwargs["input"])
        elif args[1] == "rm":
            Path(args[-1]).unlink()
        elif args[1] == "systemctl":
            calls.append(tuple(args[2:]))
            if args[2] == "restart":
                raise RuntimeError("activation failed")

    monkeypatch.setattr(service.subprocess, "run", sudo)
    with pytest.raises(RuntimeError, match="activation failed"):
        service.install(IP)
    assert calls[-2:] == [("enable", service.LEGACY), ("start", service.LEGACY)]
    assert not service.CURRENT.is_symlink()
    assert not (units / service.SERVICE).exists()
