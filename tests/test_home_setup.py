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


def test_direct_retry_keeps_validation_and_existing_state(fresh, monkeypatch):
    root, profile = fresh
    monkeypatch.setattr(home, "discover", lambda: pytest.fail("direct retry used UDP"))
    monkeypatch.setattr(home, "fetch", lambda ip: pytest.fail("unexpected fetch"))
    for address in ("localhost", "127.0.0.1", "203.0.113.4", "::1"):
        assert home.try_home(address)[0] is None
    monkeypatch.setattr(home, "fetch", lambda ip: profile)
    assert home.try_home("10.0.0.41")[0] is None
    assert not root.exists()
    assert home.try_home(IP) == (root / "config/network-local.json", "")
    monkeypatch.setattr(home, "fetch", lambda ip: pytest.fail("replaced saved state"))
    assert home.try_home(IP) == (None, "")


def test_discovery_uses_other_adapters_after_send_error(monkeypatch):
    sent = []

    class Adapter:
        def __enter__(self):
            return self

        def __exit__(self, *args):
            pass

        def setsockopt(self, *args):
            pass

        def settimeout(self, seconds):
            pass

        def sendto(self, data, destination):
            sent.append(destination)
            if len(sent) == 1:
                raise OSError
            self.reply = b"E3HOME1!" + data[8:]

        def recvfrom(self, size):
            return self.reply, (IP, home.PORT)

    monkeypatch.setattr(home.socket, "socket", lambda *args: Adapter())
    assert home.discover(("255.255.255.255", "10.0.0.255")) == IP
    assert sent == [("255.255.255.255", home.PORT), ("10.0.0.255", home.PORT)]


def test_welcome_retry_loads_home_without_manual_setup(fresh, monkeypatch):
    pytest.importorskip("PySide6")
    from laser_aligner.desktop import first_run as ui

    app = ui.QtWidgets.QApplication.instance() or ui.QtWidgets.QApplication([])
    monkeypatch.setattr(home, "discover", lambda *args: None)
    monkeypatch.setattr(ui, "_home_broadcasts", lambda: ["10.0.0.255"])

    def submit(wizard):
        wizard.welcome.findChild(ui.QtWidgets.QLineEdit).setText(IP)
        wizard.welcome.findChild(ui.QtWidgets.QPushButton).click()
        return wizard.result()

    monkeypatch.setattr(ui.FirstRunWizard, "exec", submit)
    result = ui.run_first_run_setup(home.Path("config/default.json"))
    assert result == ui.FirstRunResult(fresh[0] / "config/network-local.json", False)
    assert app is not None


def test_no_private_data_in_home_save_error(fresh, monkeypatch):
    root, profile = fresh

    def fail(path, content):
        raise PermissionError(13, profile["token"], str(root))

    monkeypatch.setattr(home, "atomic_write_bytes_if_absent", fail)
    result, message = home.try_home()
    assert result is None and "13" in message
    assert str(root) not in message and profile["token"] not in message


def test_installed_home_switch_separate_across_update_then_return(tmp_path, fresh, monkeypatch):
    from types import SimpleNamespace

    from laser_aligner import deployment, state_scope

    _, profile = fresh
    seed = tmp_path / "source"
    monkeypatch.setattr(state_scope, "platform_user_data_dir", lambda: seed)
    monkeypatch.setattr(state_scope, "legacy_user_data_dir", lambda: tmp_path / "legacy")
    monkeypatch.setattr(state_scope, "_runtime_publication", None)
    monkeypatch.setattr(state_scope.sys, "frozen", True, raising=False)
    for key in ("E3_USER_STATE_DIR", "E3_CONFIG_PATH", "E3_STATE_ISOLATED", "E3_DEV_TEST"):
        monkeypatch.setenv(key, "")

    def launch(version):
        for key in ("E3_USER_STATE_DIR", "E3_CONFIG_PATH", "E3_STATE_ISOLATED"):
            monkeypatch.delenv(key, raising=False)
        build = SimpleNamespace(version=version, revision="a" * 40)
        monkeypatch.setattr(deployment, "load_build_info", lambda: build)
        state_scope.prepare_runtime_state()
        state_scope.record_runtime_startup()
        return deployment.user_state_root()

    root = launch("0.8.1")
    original = (root / "data/machines.json").read_bytes()
    profile["registry"]["machines"][0]["name"] = "Pi setup"
    assert "Restart" in home.switch_home()
    assert deployment.user_state_root() == root
    assert (root / "data/machines.json").read_bytes() == original
    assert launch("0.8.1") == root / state_scope.HOME_FOLDER
    upgraded = launch("0.8.2")
    assert upgraded.name == state_scope.HOME_FOLDER and upgraded.parent != root
    assert json.loads((upgraded / "data/machines.json").read_bytes())["machines"][0]["name"] == "Pi setup"
    assert "Restart" in home.switch_home()
    assert launch("0.8.2") == upgraded.parent
    assert (upgraded.parent / "data/machines.json").read_bytes() == original
