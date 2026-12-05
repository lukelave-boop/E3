import pytest

from laser_aligner.errors import MachineError
from tests import test_laser_focus as helpers

focus_machine = helpers.focus_machine
focus = helpers.focus
machine_probe = helpers.machine_probe


def test_unknown_z_home_orders_lift_xy_probe(focus_machine, monkeypatch):
    machine, focus, primary = focus_machine
    focus.serial.homed, focus.serial.z = False, 0.
    events = []
    for device in (primary, focus.serial):
        write = device.write_line
        def record(line, original=write):
            events.append(line)
            return original(line)
        monkeypatch.setattr(device, "write_line", record)
    result = machine.focus_control("lift_home_reference", confirmed=True)
    lift = next(i for i, line in enumerate(events) if line.startswith("G1 Z5.000 "))
    home = events.index("$H")
    park = next(i for i, line in enumerate(events) if line.startswith("G0 X"))
    assert lift < events.index("M400", lift) < events.index("M114", lift) < home < park < events.index("G28 Z R0")
    assert sum(line.startswith("G1 Z5.000 ") for line in events) == 1
    assert result["reference_ready"] and not result["requires_clearance"]
    assert result["current_readback"]["z_mm"] == 30


@pytest.mark.parametrize("fault", ["confirmation", "known", "offset", "recovery", "stow", "lift_readback"])
def test_unknown_z_refuses_xy_on_bad_preconditions(focus_machine, monkeypatch, fault):
    machine, focus, primary = focus_machine
    focus.serial.homed, focus.serial.z = fault == "known", 2. if fault == "offset" else 0.
    if fault == "recovery":
        focus.state.requires_clearance = True
    if fault == "stow":
        focus.serial.overrides["M119"] = ["z_min: open", "test_axis_known_z_flag = false", "ok"]
    if fault == "lift_readback":
        focus.serial.overrides["M114"] = ["X:0 Y:0 Z:0 E:0", "ok"]
    writes = []
    original = primary.write_line
    def write(line):
        writes.append(line)
        return original(line)
    monkeypatch.setattr(primary, "write_line", write)
    with pytest.raises(MachineError):
        machine.focus_control("lift_home_reference", confirmed=fault != "confirmation")
    assert not any(line.startswith(("$H", "G0 X", "G1 X")) for line in writes)
    assert "G28 Z R0" not in focus.serial.writes


def test_only_explicit_full_jog_can_cross_work_area(focus_machine):
    machine, _, _ = focus_machine
    x, y = machine._jog_position_mm
    edge = machine.settings.work_area.x_max
    assert machine.jog(edge - x, 0, 300)["position"]["x"] == edge
    for kwargs in ({}, {"full_control": 1}):
        with pytest.raises(MachineError):
            machine.jog(1, 0, 300, **kwargs)
    assert machine._jog_position_mm == (edge, y)
    assert machine.jog(1, 0, 300, full_control=True)["position"]["x"] == edge + 1


def test_lost_monitor_after_lift_prevents_xy_and_descent(focus_machine, monkeypatch):
    machine, focus, primary = focus_machine
    focus.serial.homed, focus.serial.z = False, 0.
    writes = []
    original = primary.write_line
    def write(line):
        writes.append(line)
        return original(line)
    monkeypatch.setattr(primary, "write_line", write)
    def alive():
        return not any(line.startswith("G1 Z5.000 ") for line in focus.serial.writes)
    with pytest.raises(MachineError):
        machine.focus_control("lift_home_reference", confirmed=True, _connection_alive=alive)
    assert "$H" not in writes and "G28 Z R0" not in focus.serial.writes


def test_full_control_does_not_bypass_z_clearance(focus_machine):
    machine, focus, _ = focus_machine
    focus.state.requires_clearance = True
    with pytest.raises(MachineError, match="clearance"):
        machine.jog(1, 0, 300, full_control=True)


def test_known_home_rechecks_ender_before_xy(focus_machine, monkeypatch):
    machine, focus, primary = focus_machine
    writes = []
    original = primary.write_line
    def record(line):
        writes.append(line)
        return original(line)
    monkeypatch.setattr(primary, "write_line", record)
    focus.serial.homed, focus.serial.z = False, 0.
    with pytest.raises(MachineError, match="Z reference changed"):
        machine.focus_control("park_known", confirmed=True)
    assert "$H" not in writes
    machine.focus_control("reference", confirmed=True)
    focus.serial.writes.clear()
    result = machine.focus_control("park_known", confirmed=True)
    assert result["reference_ready"] and "$H" in writes
    assert "G28 Z R0" not in focus.serial.writes
