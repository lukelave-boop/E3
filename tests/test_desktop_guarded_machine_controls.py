import os

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
pytest.importorskip("PySide6", reason="PySide6 is required for desktop widget tests")

from laser_aligner.desktop.laser_focus import LaserFocusPanel
from laser_aligner.desktop.panels import MachinePanel
from tests.test_desktop_laser_focus import app, result, status  # noqa: F401


def test_compact_machine_actions_follow_current_controller_state(app, monkeypatch):  # noqa: F811
    machine = MachinePanel(max_travel_feed_mm_min=6000)
    panel = LaserFocusPanel(calibration_mode=False)
    panel._status = status()
    machine.set_status(panel._status)
    machine.z_control.attach_focus_workspace(panel)
    panel.install_machine_controls(machine)
    machine.show()
    app.processEvents()
    try:
        assert panel.reference_group.isHidden() and panel.next_step.isHidden()
        assert machine.z_control.height.parentWidget() is machine
        assert machine.z_control.confirm.isHidden()
        panel.set_result(result(surface=None, reference_ready=False,
                                current_readback={"z_known": False, "z_mm": 0., "fresh": True}))
        assert machine.park_button.text() == "Home / park / reference"
        calls = []
        panel.actionRequested.connect(lambda action, args: calls.append(action))
        choices = []
        monkeypatch.setattr("laser_aligner.desktop.motion_confirmation.confirm_motion",
                            lambda parent, title, prompt, callback: choices.append(callback))
        machine.park_button.click()
        assert not calls
        choices.pop()()
        assert calls == ["lift_home_reference"]
        panel.set_result(result(surface=None, xy_sequence=None, position_probe_available=True,
                                probe_xy_offset_mm=[0, 0]))
        machine.park_button.click()
        assert calls[-1] == "park_known"
        panel._camera_live = True
        panel._sync()
        assert panel.compact_probe.text() == "Position probe"
        panel.compact_probe.click()
        assert panel.position_probe.isChecked()
        panel._camera_target = {"target_machine_xy_mm": [20., 20.]}
        panel._sync()
        assert panel.compact_probe.text() == "Move probe here"
        moved = []
        panel.cameraMoveRequested.connect(lambda: moved.append(True))
        panel.compact_probe.click()
        assert moved and calls == ["lift_home_reference", "park_known"]
        panel._camera_target = None
        panel.set_result(result(surface=None, xy_sequence={"phase": "probe"}, thickness_focus_available=True))
        assert panel.compact_probe.text() == "Measure surface"
        panel.compact_probe.click()
        choices.pop()()
        assert calls[-1] == "measure_workpiece"
        panel.set_result(result(xy_sequence={"phase": "probe"}))
        assert panel.compact_probe.text() == "Position probe"
        panel.invalidate("Disconnected", clear_confirmation=True)
        assert not machine.park_button.isEnabled() and not panel.compact_probe.isEnabled()
    finally:
        machine.close()


def test_slider_defaults_to_limits_and_resets_on_reconnect(app):  # noqa: F811
    machine = MachinePanel(max_travel_feed_mm_min=6000)
    machine.set_status(status())
    bounded, full = [], []
    machine.jogRequested.connect(lambda *args: bounded.append(args))
    machine.fullJogRequested.connect(lambda *args: full.append(args))
    machine._jog(1, 0)
    machine.jog_limits.setValue(1)
    machine._jog(1, 0)
    assert bounded == full == [(0.1, 0., 2000.)]
    machine.set_status({})
    assert machine.jog_limits.value() == 0
