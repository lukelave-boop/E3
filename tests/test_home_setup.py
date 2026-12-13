import json

import pytest

from laser_aligner import home_setup as home
from laser_aligner.config import load_settings
from laser_aligner.first_run import save_hardware_setup
from laser_aligner.machine.profiles import MachineRegistry

IP = "10.0.0.42"


@pytest.fixture
def fresh(tmp_path, monkeypatch):
    for key in ("E3_BRIDGE_TOKEN", "E3_BRIDGE_TOKEN_FILE", "E3_CONFIG_PATH", "E3_DEV_TEST"):
        monkeypatch.delenv(key, raising=False)
    src = tmp_path / "source"
    monkeypatch.setenv("E3_USER_STATE_DIR", str(src))
    config = save_hardware_setup(
        home.Path("config/default.json"),
        bridge_token="x" * 32,
        host=IP,
        controller_port=8765,
        camera_port=8766,
        width_mm=220.0,
        height_mm=220.0,
    )
    profile = {
        "token": "x" * 32,
        "config": json.loads(config.read_bytes()),
        "registry": json.loads((src / "data/machines.json").read_bytes()),
    }
    root = tmp_path / "fresh"
    monkeypatch.setenv("E3_USER_STATE_DIR", str(root))
    monkeypatch.setattr(home, "discover", lambda: IP)
    monkeypatch.setattr(home, "fetch", lambda ip: profile)
    return root, profile


def test_home_setup_once(fresh, monkeypatch):
    root, profile = fresh
    config = home.auto_setup()
    assert config == root / "config/network-local.json"
    settings = load_settings(config)
    assert settings.app.data_dir == root / "data"
    registry = MachineRegistry.load_or_migrate(settings)
    assert registry.resolve_machine().machine.port == "e3bridge://10.0.0.42:8765"
    assert (root / "secrets/bridge-token.txt").read_text() == profile["token"]
    monkeypatch.setattr(home, "discover", lambda: pytest.fail("unexpected discovery"))
    assert home.auto_setup() is None


@pytest.mark.parametrize("case", ["host", "token", "path", "offline", "timeout", "pin"])
def test_no_import_on_invalid_home(fresh, case, monkeypatch):
    root, profile = fresh
    if case == "host":
        profile["config"]["machine"]["port"] = "other"
    elif case == "token":
        profile["token"] = ""
    elif case == "path":
        profile["calibration"] = {"../file": ""}
    elif case == "offline":
        monkeypatch.setattr(home, "discover", lambda: None)
    else:

        def fail(ip):
            raise TimeoutError if case == "timeout" else ValueError("unrecognized")

        monkeypatch.setattr(home, "fetch", fail)
    assert home.auto_setup() is None
    assert not root.exists()


def test_home_rollback(fresh, monkeypatch):
    root, _ = fresh
    publish = home.atomic_write_bytes_if_absent

    def fail_last(path, data):
        if path.name == "network-local.json":
            raise OSError
        return publish(path, data)

    monkeypatch.setattr(home, "atomic_write_bytes_if_absent", fail_last)
    assert home.auto_setup() is None
    assert not any(p.is_file() for p in root.rglob("*"))
