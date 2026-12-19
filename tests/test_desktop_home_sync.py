from __future__ import annotations

import json
import os
import threading
import time
from types import SimpleNamespace

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
pytest.importorskip("PySide6")

from PySide6 import QtCore, QtWidgets

from laser_aligner import home_setup
from laser_aligner.desktop import home_sync
from laser_aligner.desktop.controller import DesktopController
from laser_aligner.desktop.first_run import run_first_run_setup
from laser_aligner.desktop.main import _prepare_runtime_startup


class Window(QtWidgets.QMainWindow):
    shutdownStarted = QtCore.Signal(float)

    def __init__(self):
        super().__init__()
        self.help_menu = self.menuBar().addMenu("Help")
        self.controller = SimpleNamespace(home_sync_enabled=False)


@pytest.fixture
def desktop(tmp_path, monkeypatch):
    app = QtWidgets.QApplication.instance() or QtWidgets.QApplication([])
    window = Window()
    config = tmp_path / "config/network-local.json"
    monkeypatch.setenv("E3_USER_STATE_DIR", str(tmp_path))
    monkeypatch.delenv("E3_DEV_TEST", raising=False)
    sync = SimpleNamespace(enabled=True, startup=lambda: "", poll=lambda: "")
    monkeypatch.setattr(home_sync, "HomeSync", lambda root: sync)
    monitor = home_sync.HomeSyncMonitor()
    yield app, window, config, sync, monitor
    monitor.stop()
    window.deleteLater()
    app.processEvents()


@pytest.mark.parametrize("first_run", [True, False])
def test_home_sync_before_runtime_on_first_run_and_packaged_relaunch(desktop, monkeypatch, first_run):
    _, window, config, sync, monitor = desktop
    events = []

    def provision(*, broadcasts):
        events.append("setup")
        return config, ""

    def refresh():
        events.append("sync")
        return "Loaded Pi calibration."

    monkeypatch.setattr(home_setup, "try_home", provision)
    monkeypatch.setattr(QtWidgets.QWizard, "exec", lambda self: pytest.fail("unexpected setup wizard"))
    sync.startup = refresh
    result = _prepare_runtime_startup(
        config.with_name("default.json") if first_run else config,
        preserved_user_config=config,
        explicit_config=not first_run,
        first_run_runner=run_first_run_setup,
        recovery_inspector=lambda path: None,
        recovery_runner=lambda plan: pytest.fail("unexpected simulator"),
        prepare_home=monitor.prepare,
        before_runtime=lambda: events.append("token"),
        runtime_factory=lambda path: events.append("runtime") or path,
    )
    assert result == (config, False)
    assert events == (["setup"] if first_run else []) + ["sync", "token", "runtime"]
    monitor.install(window)
    assert window.controller.home_sync_enabled
    assert window.statusBar().currentMessage() == "Loaded Pi calibration."
    assert monitor._timer.isActive()


def test_no_sync_for_other_configs_dev_test_or_unlinked_machines(desktop, monkeypatch):
    _, window, config, sync, monitor = desktop
    sync.startup = lambda: pytest.fail("unexpected Home check")
    monitor.prepare(config.with_name("local.json"))
    monitor.prepare(config.with_name("default.json"))
    monitor.prepare(config.parent.parent / "network-local.json")
    monkeypatch.setenv("E3_DEV_TEST", "1")
    monitor.prepare(config)
    monkeypatch.delenv("E3_DEV_TEST")
    sync.enabled = False
    sync.startup = lambda: ""
    monitor.prepare(config)
    monitor.install(window)
    assert not window.controller.home_sync_enabled
    assert not window.help_menu.actions()
    assert not monitor._timer.isActive()


def wait_for_result(app, monitor):
    deadline = time.monotonic() + 3
    while monitor._busy and time.monotonic() < deadline:
        app.processEvents()
        time.sleep(0.005)
    assert not monitor._busy


def test_poll_off_ui_thread_serialized_and_no_updates_after_shutdown(desktop):
    app, window, config, sync, monitor = desktop
    started = threading.Event()
    release = threading.Event()
    workers = []

    def delayed_poll():
        workers.append(threading.current_thread())
        started.set()
        release.wait(3)
        return "Late result"

    sync.poll = delayed_poll
    monitor.prepare(config)
    monitor.install(window)
    try:
        monitor._poll()
        assert started.wait(2)
        monitor._poll()
        assert len(workers) == 1
        assert workers[0] is not threading.current_thread()
        window.shutdownStarted.emit(0.0)
    finally:
        release.set()
    wait_for_result(app, monitor)
    assert not monitor._timer.isActive()
    assert window.statusBar().currentMessage() == ""


def test_warning_retries_and_clears_after_success_without_leaking_errors(desktop):
    app, window, config, sync, monitor = desktop

    def bad_response():
        raise ValueError("private data")

    sync.poll = bad_response
    monitor.prepare(config)
    monitor.install(window)
    monitor._poll()
    wait_for_result(app, monitor)
    assert "retry" in window.statusBar().currentMessage()
    assert "private data" not in window.statusBar().currentMessage()
    assert monitor._timer.isActive()
    sync.poll = lambda: ""
    monitor._poll()
    wait_for_result(app, monitor)
    assert not window.help_menu.actions()[0].statusTip()
    assert not window.statusBar().currentMessage()


@pytest.mark.parametrize("accept", [True, False])
def test_choosing_pi_requires_explicit_confirmation(desktop, monkeypatch, accept):
    _, window, config, sync, monitor = desktop
    sync.startup = lambda: "Conflicting calibration."
    requests = []
    def prefer_pi():
        requests.append("prefer")
        sync.enabled = False
        return "Restart to use the Pi version."

    sync.prefer_pi = prefer_pi
    monitor.prepare(config)
    monitor.install(window)

    def choose(box):
        assert "Conflicting" in box.text()
        assert box.defaultButton() == box.button(QtWidgets.QMessageBox.StandardButton.Close)
        if accept:
            next(b for b in box.buttons() if "Use Pi" in b.text()).click()
        else:
            box.defaultButton().click()

    monkeypatch.setattr(QtWidgets.QMessageBox, "exec", choose)
    monitor._show_status()
    assert requests == (["prefer"] if accept else [])
    assert monitor._timer.isActive() is not accept
    if accept:
        assert "Restart" in window.statusBar().currentMessage()


@pytest.mark.parametrize("linked", [True, False])
def test_save_focus_targets_linked_home_config_only(desktop, linked):
    _, _, config, _, _ = desktop
    config.parent.mkdir()
    original = {"other": 42, "camera": {"controls": {"gain": 3}}}
    config.write_text(json.dumps(original), encoding="utf-8")
    settings = SimpleNamespace(source_path=config, project_root=config.parent.parent)
    controller = DesktopController(SimpleNamespace(settings=settings))
    controller.home_sync_enabled = linked
    target = controller._persist_camera_focus(False, 10)
    assert target == (config if linked else config.with_name("local.json"))
    data = json.loads(target.read_bytes())
    assert data["camera"]["controls"]["focus_absolute"] == 10
    assert data["camera"]["controls"]["gain"] == 3
    assert data["other"] == 42
    if not linked:
        assert json.loads(config.read_bytes()) == original


@pytest.mark.parametrize("existing", [False, True])
def test_cold_import_and_manual_setup_use_actual_profile_before_runtime(tmp_path, monkeypatch, existing):
    from test_home_profile import IP, make_profile

    from laser_aligner.config import load_settings
    from laser_aligner.first_run import save_hardware_setup

    app = QtWidgets.QApplication.instance() or QtWidgets.QApplication([])
    root = tmp_path / "client"
    config = root / "config/network-local.json"
    template = root / "config/default.json"
    for key in ("E3_CONFIG_PATH", "E3_BRIDGE_TOKEN", "E3_BRIDGE_TOKEN_FILE", "E3_DEV_TEST"):
        monkeypatch.delenv(key, raising=False)
    monkeypatch.setenv("E3_USER_STATE_DIR", str(root))
    profile = dict(make_profile(tmp_path / "author"), revision=1)
    monkeypatch.setattr(home_setup, "fetch", lambda host: profile)

    monkeypatch.setattr("laser_aligner.desktop.first_run._home_broadcasts", lambda: ["10.0.0.255"])
    monkeypatch.setattr(QtWidgets.QWizard, "exec", lambda self: pytest.fail("unexpected setup wizard"))

    def discover(targets):
        assert targets == ("255.255.255.255", "10.0.0.255")
        assert not existing
        return IP

    monkeypatch.setattr(home_setup, "discover", discover)
    if existing:
        from pathlib import Path

        save_hardware_setup(
            Path("config/default.json"),
            bridge_token=profile["token"], host=IP, controller_port=8765, camera_port=8766,
            width_mm=220, height_mm=220, focus_value=40,
        )
        monkeypatch.setenv("E3_CONFIG_PATH", str(config))
        monkeypatch.setenv("E3_BRIDGE_TOKEN", profile["token"])
    monitor = home_sync.HomeSyncMonitor()
    settings, open_setup = _prepare_runtime_startup(
        config if existing else template,
        preserved_user_config=config,
        explicit_config=existing,
        first_run_runner=run_first_run_setup,
        recovery_inspector=lambda path: None,
        recovery_runner=lambda plan: pytest.fail("unexpected simulator"),
        prepare_home=monitor.prepare,
        before_runtime=lambda: None,
        runtime_factory=load_settings,
    )
    assert not open_setup
    assert settings.source_path == config
    assert settings.camera.controls["focus_absolute"] == 10
    calibration = settings.app.data_dir / "calibration_profiles/1920x1080-manual-focus-010"
    assert (calibration / "bed_calibration.json").is_file()
    assert (root / "home-calibration.json").is_file()
    assert monitor._sync.enabled
    monitor.stop()
    app.processEvents()


def test_installed_unlinked_machine_can_select_home_on_restart(desktop, monkeypatch):
    from laser_aligner import state_scope

    app, window, config, sync, monitor = desktop
    monkeypatch.setattr(state_scope, "installed_home_choice", lambda: (config.parent.parent, False))
    sync.enabled = False
    monitor.prepare(config)
    monitor.install(window)
    assert monitor._switch_action.text() == "Load Home from Pi…"
    assert not monitor._timer.isActive()
    captured = []
    monkeypatch.setattr(QtWidgets.QMessageBox, "question", lambda *args: QtWidgets.QMessageBox.StandardButton.Yes)
    monkeypatch.setattr(QtWidgets.QMessageBox, "information", lambda *args: captured.append(args[-1]))
    attempts = []

    def select(*, address, broadcasts):
        attempts.append(address)
        return "Restart E3" if address else home_setup.NO_HOME

    monkeypatch.setattr(QtWidgets.QInputDialog, "getText", lambda *args: ("10.0.0.42", True))
    monkeypatch.setattr(home_setup, "switch_home", select)
    monitor._switch_action.trigger()
    until = time.monotonic() + 3
    while not captured and time.monotonic() < until:
        app.processEvents()
        time.sleep(0.005)
    assert captured == ["Restart E3"]
    assert attempts == ["", "10.0.0.42"]
    assert not window.controller.home_sync_enabled
