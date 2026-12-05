"""Taught gauge focus, using the shared Ender owner and measured surface coordinates.

Calibration survives restart. A separately validated clean-shutdown checkpoint
may restore the border datum; surfaces and movement previews never survive.
"""
from __future__ import annotations

import copy
import json
import logging
import math
import re
import time
import uuid
from contextlib import ExitStack
from pathlib import Path

from ..errors import MachineError, SafetyError
from ..storage import atomic_write_json, strict_json_loads
from .mainboard import parse_status
from .setup_motion import require_z_setup_speed, z_feed_mm_min
from .z_probe import finite_number, parse_position

CAPABILITY = "Cap:E3_SURFACE_HEIGHT_V2:1"
PI_CAPABILITY = "pi-laser-focus-v1"
XY_CAPABILITY = "pi-laser-focus-xy-v1"
CLICK_CAPABILITY = "pi-laser-focus-click-v1"
RECOVERY_CAPABILITY = "pi-laser-focus-recovery-v1"
XY_RECOVERY_CAPABILITY = "pi-laser-focus-xy-recovery-v1"
THICKNESS_CAPABILITY = "pi-thickness-focus-v2"
MANUAL_HEIGHT_CAPABILITY = "pi-manual-workpiece-height-v1"
# Operator-reported rig datum (2026-09-06), explicitly selected for this workflow.
HONEYCOMB_HEIGHT_MM = -1.5
THICKNESS_POLICY = "linear-0-6mm-v2"
ACTIONS = {"status", "park_known", "lift_home_reference", "reference", "measure", "jog", "teach", "preview", "move",
           "clearance", "clear_surface", "forget", "set_xy_offset", "align_probe", "align_laser",
           "position_probe", "recover", "recover_xy", "use_job", "forget_z", "set_job_gap", "measure_workpiece", "set_honeycomb_height", "set_workpiece_height", "reuse_workpiece"}
_NUM = r"[+-]?(?:\d+(?:\.\d*)?|\.\d+)"
_GEOMETRY = re.compile(rf"E3SG:2 PROBE_Z:({_NUM}) RETRACT:({_NUM}) MIN:({_NUM}) MAX:({_NUM}) CEILING:({_NUM})")
_CONTACT = re.compile(rf"E3MH:2 Z:({_NUM})")
LOGGER = logging.getLogger(__name__)


def focus_calibration_path(config_path: Path) -> Path:
    return config_path.with_name(config_path.name + ".laser-focus.json")


def thickness_focus(elevation_mm, spacer_mm, honeycomb_height_mm=HONEYCOMB_HEIGHT_MM):
    """Derive sheet thickness and gap; negative thickness is invalid, not thin paper."""
    elevation = finite_number(elevation_mm, "Surface elevation", -100, 100)
    spacer = finite_number(spacer_mm, "Spacer thickness", 0, 80)
    honeycomb = finite_number(honeycomb_height_mm, "Honeycomb height", -10, 10)
    thickness = finite_number(elevation - honeycomb - spacer,
                              "Material thickness", 0, 100)
    return dict(focus_policy=THICKNESS_POLICY, material_thickness_mm=thickness,
                spacer_thickness_mm=spacer, honeycomb_height_mm=honeycomb,
                surface_elevation_mm=elevation, gap_mm=max(3.0, 7.0 - thickness * 2.0 / 3.0))


def validate_thickness_plan(plan):
    """Recheck the derived values at remote observation and job admission."""
    if plan.get("height_source") == "manual":
        values = validate_manual_height(plan.get("entered_height"))
        border = finite_number(plan["reference"]["border_z_mm"], "Border reference", -.5, .5)
        honeycomb = finite_number(plan["honeycomb_height_mm"], "Honeycomb height", -10, 10)
        expected_contact = honeycomb + values["material_thickness_mm"] + values["spacer_thickness_mm"] + border
        if (plan.get("surface_elevation_mm") != expected_contact - border
                or plan.get("contact_z_mm") != expected_contact
                or "focus_policy" not in plan):
            raise SafetyError("Manual workpiece height changed; enter the height again")
    if "focus_policy" not in plan:
        return
    derived = thickness_focus(plan.get("surface_elevation_mm"), plan.get("spacer_thickness_mm"),
                              plan.get("honeycomb_height_mm"))
    if any(plan.get(key) != value for key, value in derived.items()):
        raise SafetyError("Thickness-derived focus changed; measure the workpiece again")


def validate_manual_height(value):
    if type(value) is not dict or set(value) != {"material_thickness_mm", "spacer_thickness_mm"}:
        raise SafetyError("Enter material thickness and spacer height in millimetres")
    finite_number(value["material_thickness_mm"], "Material thickness", 0, 100)
    finite_number(value["spacer_thickness_mm"], "Spacer thickness", 0, 80)
    return dict(value)


def validate_request(action, confirmed=False, value=None, clearance_z_mm=30.0,
                     gap_mm=7.0, measurement_id=None, preview_id=None):
    if type(action) is not str or action not in ACTIONS:
        raise SafetyError("Unknown laser focus action")
    if type(confirmed) is not bool or (action != "status" and not confirmed):
        raise SafetyError("Confirm the laser-off focus setup operation")
    finite_number(clearance_z_mm, "Focus clearance", 20, 80)
    finite_number(gap_mm, "Focus gauge gap", 3, 7)
    if gap_mm not in (3, 5, 7):
        raise SafetyError("Select a 3, 5 or 7 mm focus gap")
    if action == "set_workpiece_height":
        validate_manual_height(value)
    elif action == "measure_workpiece":
        finite_number(value, "Spacer thickness", 0, 80)
    elif action == "set_honeycomb_height":
        finite_number(value, "Honeycomb height", -10, 10)
    elif action == "jog":
        if finite_number(value, "Focus jog", -5, 5) == 0:
            raise SafetyError("Focus jog must be nonzero")
    elif action == "set_xy_offset":
        validate_xy_offset(value)
    elif action == "position_probe":
        validate_probe_target(value)
    elif value is not None:
        raise SafetyError("Only focus jog, XY offset and probe positioning accept a value")
    for label, token in (("measurement", measurement_id), ("preview", preview_id)):
        if token is not None and (type(token) is not str or len(token) != 36):
            raise SafetyError(f"Invalid focus {label} ID")
    if action in {"jog", "teach", "preview", "align_laser"} and measurement_id is None:
        raise SafetyError("Measure this surface before teaching or positioning focus")
    if action in {"move", "use_job"} and preview_id is None:
        raise SafetyError("Preview the focus target before moving")
    if action == "teach" and gap_mm != 7:
        raise SafetyError("Teach with the 7 mm gauge; 5 and 3 mm are derived offsets")


def validate_xy_offset(value):
    if type(value) not in {list, tuple} or len(value) != 2:
        raise SafetyError("Provide both measured probe XY offsets")
    return [round(finite_number(v, "Probe XY offset", -100, 100), 3) for v in value]


def validate_probe_target(value):
    if type(value) not in {list, tuple} or len(value) != 2:
        raise SafetyError("Provide both selected probe target coordinates")
    # The service independently checks the selected point and offset carriage
    # target against its configured work area before any XY move.
    return [finite_number(v, "Probe target XY", -1e6, 1e6) for v in value]


def parse_geometry(lines):
    tokens = " ".join(lines).split()
    caps = [s for s in tokens if s.startswith("Cap:E3_SURFACE_HEIGHT")]
    if caps != [CAPABILITY]:
        raise MachineError("Install the E3 surface-height V2 firmware before using laser focus")
    reports = [s.strip() for s in lines if s.strip().startswith("E3SG")]
    match = _GEOMETRY.fullmatch(reports[0]) if len(reports) == 1 else None
    if match is None:
        raise MachineError("Expected one complete E3 surface geometry report")
    values = tuple(float(match[i]) for i in range(1, 6))
    if not all(math.isfinite(v) for v in values) or not -10 <= values[0] <= 0 or not 0 < values[1] <= 5 or values[2] not in (-10, -2) or values[3:] != (65, 80):
        raise MachineError("Unsupported E3 surface geometry")
    return dict(zip(("probe_z_mm", "retract_mm", "min_mm", "max_mm", "ceiling_mm"), values, strict=True))


def validate_setup_evidence(raw, *, primary_generation=None):
    """Validate observational setup provenance; it never grants motion authority."""
    if raw is None:
        return None
    fields = {"schema_version", "reference", "reference_id", "controller_session", "session",
              "calibration", "calibration_compatible", "probe_xy_offset_mm", "firmware_geometry"}
    if (type(raw) is not dict or set(raw) != fields or type(raw["schema_version"]) is not int
            or raw["schema_version"] != 1 or type(raw["calibration_compatible"]) is not bool):
        raise SafetyError("Invalid setup evidence schema")
    session = raw["session"]
    if (type(session) is not list or len(session) != 3
            or any(type(value) is not int or value < 0 for value in session)
            or type(raw["controller_session"]) is not int or raw["controller_session"] != session[1]
            or (primary_generation is not None and session[1] != primary_generation)):
        raise SafetyError("Setup evidence controller session changed")
    reference = raw["reference"]
    try:
        if type(raw["reference_id"]) is not str or str(uuid.UUID(raw["reference_id"])) != raw["reference_id"]:
            raise ValueError("invalid reference identity")
        if (type(reference) is not dict or set(reference) != {"border_z_mm", "firmware", "geometry"}
                or type(reference["firmware"]) is not str or not 1 <= len(reference["firmware"]) <= 8192):
            raise ValueError("invalid reference")
        finite_number(reference["border_z_mm"], "Border reference", -.5, .5)
        geometry = parse_geometry(reference["firmware"].splitlines())
        if reference["geometry"] != geometry or raw["firmware_geometry"] != geometry:
            raise ValueError("reference geometry differs")
        calibration = raw["calibration"]
        if calibration is not None:
            calibration_fields = {"id", "focus_offset_mm", "gauge_mm", "taught_z_mm", "taught_contact_z_mm",
                                  "taught_at", "firmware", "geometry"}
            if (type(calibration) is not dict or set(calibration) != calibration_fields
                    or type(calibration.get("id")) is not str
                    or str(uuid.UUID(calibration["id"])) != calibration["id"]
                    or type(calibration.get("gauge_mm")) not in (int, float) or calibration["gauge_mm"] != 7
                    or type(calibration["firmware"]) is not str):
                raise ValueError("invalid gauge identity")
            gauge_geometry = parse_geometry(calibration["firmware"].splitlines())
            if calibration["geometry"] != gauge_geometry:
                raise ValueError("gauge geometry differs")
            finite_number(calibration["taught_z_mm"], "Taught Z", 0, 80)
            finite_number(calibration["taught_at"], "Taught time", 0, 1e12)
            finite_number(calibration["taught_contact_z_mm"], "Taught contact", gauge_geometry["min_mm"], gauge_geometry["max_mm"])
            finite_number(calibration["focus_offset_mm"], "Gauge focus offset", -80, 80 - gauge_geometry["min_mm"])
            if abs(calibration["taught_z_mm"] - calibration["taught_contact_z_mm"] - calibration["focus_offset_mm"]) > 1e-6:
                raise ValueError("gauge offset differs")
        compatible = (calibration is not None and calibration.get("firmware") == reference["firmware"]
                      and calibration.get("geometry") == geometry)
        if raw["calibration_compatible"] is not compatible:
            raise ValueError("gauge compatibility differs")
        if raw["probe_xy_offset_mm"] is not None:
            if validate_xy_offset(raw["probe_xy_offset_mm"]) != raw["probe_xy_offset_mm"]:
                raise ValueError("noncanonical probe offset")
        # Reject nested nonfinite values and return an independent snapshot.
        strict_json_loads(json.dumps(raw, allow_nan=False))
    except (ValueError, TypeError, KeyError, MachineError) as exc:
        raise SafetyError("Invalid retained setup reference or gauge evidence") from exc
    return copy.deepcopy(raw)


class LaserFocus:
    def __init__(self, path: Path | None, controller_port: str):
        self.path, self.controller_port = path, controller_port
        self.calibration = self._load()
        self.honeycomb_path = None if path is None else path.with_name(path.stem + "-honeycomb.json")
        self.honeycomb_height_mm = self._load_honeycomb()
        # A lost workpiece datum must never downgrade a calibrated machine to
        # ordinary unfocused output. Restart restores compatible material focus after verified XY Home.
        self.job_focus_required = (self.calibration is not None
                                   or (self.honeycomb_path is not None and self.honeycomb_path.exists()))
        self.job_focus_block_reason = "Measure the workpiece before starting a powered job"
        self.xy_path = None if path is None else path.with_name(path.stem + "-xy.json")
        self.probe_xy_offset_mm = self._load_xy_offset()
        self.requires_clearance = False
        self.xy_recovery_pending_reference = False
        self.selected_clearance = 30.0
        self.saved_workpiece = None
        self._z_reference = None
        self._z_reference_generation = None
        self._reference_id = None
        self.z_reference_required = False
        self.invalidate()

    def invalidate(self):
        self.job_plan = None
        self.reference = self.surface = self.preview = None
        self.xy_sequence = None
        self.session = None

    def retain_z_reference(self, owner_generation):
        """The border datum follows Ender Z, independently of primary XY Home."""
        if self.z_reference_required or self._z_reference_generation != owner_generation:
            return None
        return copy.deepcopy(self._z_reference)

    def restore_z_reference(self, reference, owner_generation, clearance):
        """Called only after a complete fresh reference or retained-Z readback."""
        self.invalidate()
        self._z_reference = copy.deepcopy(reference)
        self._z_reference_generation = owner_generation
        self._reference_id = str(uuid.uuid4())
        self.selected_clearance = clearance
        self.z_reference_required = False

    def drop_z_reference(self, *, require_reference=True):
        self.saved_workpiece = None
        self.invalidate()
        self._z_reference = None
        self._z_reference_generation = None
        self._reference_id = None
        if require_reference:
            self.z_reference_required = True

    def clear_surface(self, *, keep_alignment=False):
        self.saved_workpiece = None
        self.job_plan = None
        self.surface = self.preview = None
        if not keep_alignment:
            self.xy_sequence = None

    def require_job_focus(self):
        if self.job_focus_required and self.job_plan is None:
            raise SafetyError(self.job_focus_block_reason)

    def _select_measured_job(self, *, firmware, geometry, maximum, session, xy,
                             current, clearance, gap, compatible):
        """Bind one flat workpiece for repeated jobs, without a positioning move."""
        self.job_focus_required = True
        self.job_plan = None
        if not compatible:
            self.job_focus_block_reason = "Teach the 7 mm focus gauge, then measure the workpiece before starting a powered job"
            return
        contact = self.surface["contact_z_mm"]
        target = contact + self.calibration["focus_offset_mm"] + gap - 7
        if (not 0 <= target < clearance or target > maximum
                or clearance < contact + 15 or current > clearance + .05
                or self.xy_recovery_pending_reference):
            self.job_focus_block_reason = "Measured job focus is outside the available Z clearance; correct the setup and measure again"
            return
        laser_target = (self.xy_sequence["laser_target_xy_mm"]
                        if self.xy_sequence else list(xy))
        measured_spot = (self.xy_sequence["surface_target_xy_mm"]
                         if self.xy_sequence else list(xy))
        self.selected_clearance = clearance
        self.job_plan = copy.deepcopy(dict(
            id=str(uuid.uuid4()), measurement_id=self.surface["id"],
            contact_z_mm=contact,
            calibration_id=self.calibration["id"], gap_mm=gap,
            target_z_mm=target, current_z_mm=current, clearance_z_mm=clearance,
            session=session, firmware=firmware, geometry=geometry, maximum=maximum,
            xy=list(xy), measurement_xy_mm=list(measured_spot),
            laser_target_xy_mm=list(laser_target), calibration=self.calibration,
            reference=self.reference, reusable=True,
        ))
        self.job_focus_block_reason = "Measured workpiece focus is no longer current; measure the workpiece again"

    def unavailable_status(self, *, action, maximum, clearance, ender, laser_spot_offset):
        """Configuration remains inspectable without inventing live Z authority."""
        self.invalidate()
        clearance = min(clearance, maximum)
        return copy.deepcopy({
            "action": action, "available": False, "reference_ready": False,
            "reference": None, "surface": None, "preview": None, "xy_sequence": None,
            "reference_id": None,
            "current_readback": {"z_mm": None, "z_known": False, "fresh": False},
            "max_z_mm": maximum, "clearance_z_mm": clearance,
            "contact_min_mm": None, "contact_max_mm": clearance - 15,
            "calibration": self.calibration, "calibration_compatible": False,
            "calibration_persistent": self.path is not None,
            "probe_xy_offset_mm": self.probe_xy_offset_mm,
            "laser_spot_offset_mm": list(laser_spot_offset),
            "xy_offset_available": True, "position_probe_available": True,
            "current_carriage_xy_mm": None, "firmware_geometry": None,
            "requires_clearance": self.requires_clearance,
            "job_focus_required": self.job_focus_required, "job_focus": self.job_plan,
            "workpiece_focus_available": True,
            "honeycomb_height_mm": self.honeycomb_height_mm,
            "honeycomb_height_persistent": self.honeycomb_path is not None,
            "job_focus_block_reason": self.job_focus_block_reason if self.job_plan is None else None,
            "xy_recovery_pending_reference": self.xy_recovery_pending_reference,
            "return_clearance_mm": self.selected_clearance,
            "ender": ender, "recovery_available": True,
            "transcript": [], "physical_feedback": False,
        })

    def _load_honeycomb(self):
        if self.honeycomb_path is None:
            return HONEYCOMB_HEIGHT_MM
        try:
            data = strict_json_loads(self.honeycomb_path.read_text(encoding="utf-8"))
            if (type(data) is not dict
                or set(data) != {"schema_version", "controller_port", "honeycomb_height_mm"}
                or type(data["schema_version"]) is not int or data["schema_version"] != 1
                or data["controller_port"] != self.controller_port):
                raise ValueError("Unknown honeycomb height format or controller binding")
            return finite_number(data["honeycomb_height_mm"], "Honeycomb height", -10, 10)
        except FileNotFoundError:
            return HONEYCOMB_HEIGHT_MM
        except (OSError, UnicodeError, ValueError, MachineError) as exc:
            raise MachineError(f"Invalid saved honeycomb height: {exc}") from exc

    def persist_honeycomb(self, value):
        height = finite_number(value, "Honeycomb height", -10, 10)
        if self.honeycomb_path is None:
            raise MachineError("Persistent honeycomb height is unavailable; update the E3 node")
        try:
            atomic_write_json(self.honeycomb_path, {
                "schema_version": 1, "controller_port": self.controller_port,
                "honeycomb_height_mm": height,
            })
        except OSError as exc:
            raise MachineError(f"Cannot save honeycomb height: {exc}") from exc
        self.honeycomb_height_mm = height
        self.clear_surface()
        self.job_focus_required = True
        self.job_focus_block_reason = "Honeycomb height saved; measure the workpiece again before starting a job"

    def _load_xy_offset(self):
        if self.xy_path is None:
            return None
        try:
            data = strict_json_loads(self.xy_path.read_text(encoding="utf-8"))
        except FileNotFoundError:
            return None
        except (OSError, UnicodeError, ValueError) as exc:
            raise MachineError(f"Cannot read probe XY offset: {exc}") from exc
        try:
            if (type(data) is not dict or set(data) != {"schema_version", "controller_port", "probe_xy_offset_mm"}
                or type(data["schema_version"]) is not int or data["schema_version"] != 1
                or data["controller_port"] != self.controller_port):
                raise ValueError("Unknown XY offset format or controller binding")
            return validate_xy_offset(data["probe_xy_offset_mm"])
        except (ValueError, TypeError, MachineError) as exc:
            raise MachineError(f"Invalid saved probe XY offset: {exc}") from exc

    def persist_xy_offset(self, value):
        offset = validate_xy_offset(value)
        if self.xy_path is None:
            raise MachineError("Persistent probe XY offset is unavailable; update the E3 node")
        try:
            atomic_write_json(self.xy_path, {"schema_version": 1, "controller_port": self.controller_port,
                                             "probe_xy_offset_mm": offset})
        except OSError as exc:
            raise MachineError(f"Cannot save probe XY offset: {exc}") from exc
        self.probe_xy_offset_mm = offset
        self.clear_surface()

    def _load(self):
        if self.path is None:
            return None
        try:
            raw = strict_json_loads(self.path.read_text(encoding="utf-8"))
        except FileNotFoundError:
            return None
        except (OSError, UnicodeError, ValueError) as exc:
            raise MachineError(f"Cannot read focus calibration: {exc}") from exc
        try:
            if type(raw) is not dict or set(raw) != {"schema_version", "controller_port", "calibration"} or type(raw["schema_version"]) is not int or raw["schema_version"] != 1 or raw["controller_port"] != self.controller_port:
                raise ValueError("Unknown format or controller binding")
            calibration = raw["calibration"]
            if calibration is None:
                return None
            expected = {"id", "focus_offset_mm", "gauge_mm", "taught_z_mm", "taught_contact_z_mm", "taught_at", "firmware", "geometry"}
            if type(calibration) is not dict or set(calibration) != expected:
                raise ValueError("Incomplete calibration")
            if type(calibration["id"]) is not str or str(uuid.UUID(calibration["id"])) != calibration["id"]:
                raise ValueError("Invalid calibration ID")
            finite_number(calibration["taught_z_mm"], "Taught Z", 0, 80)
            finite_number(calibration["taught_at"], "Taught time", 0, 1e12)
            if calibration["gauge_mm"] != 7 or type(calibration["gauge_mm"]) not in {int, float} or type(calibration["firmware"]) is not str or not 1 <= len(calibration["firmware"]) <= 8192:
                raise ValueError("Unsupported gauge or firmware identity")
            if type(calibration["geometry"]) is not dict or any(type(v) not in {int, float} or not math.isfinite(v) for v in calibration["geometry"].values()):
                raise ValueError("Invalid geometry number")
            geometry = parse_geometry(calibration["firmware"].splitlines())
            if calibration["geometry"] != geometry:
                raise ValueError("Geometry binding mismatch")
            finite_number(calibration["taught_contact_z_mm"], "Taught contact", geometry["min_mm"], geometry["max_mm"])
            finite_number(calibration["focus_offset_mm"], "Focus offset", -80, 80 - geometry["min_mm"])
            if abs(calibration["taught_z_mm"] - calibration["taught_contact_z_mm"] - calibration["focus_offset_mm"]) > 1e-6:
                raise ValueError("Inconsistent taught offset")
            return calibration
        except (ValueError, TypeError, AttributeError, MachineError) as exc:
            raise MachineError(f"Invalid saved focus calibration: {exc}") from exc

    def persist(self, calibration):
        if self.path is None:
            raise MachineError("Persistent focus calibration is unavailable; update the E3 node")
        try:
            atomic_write_json(self.path, {"schema_version": 1, "controller_port": self.controller_port,
                                         "calibration": calibration})
        except OSError as exc:
            raise MachineError(f"Cannot save focus calibration: {exc}") from exc
        self.calibration = calibration
        if calibration is not None:
            self.job_focus_required = True
            self.job_focus_block_reason = "Measure the workpiece before starting a powered job"

    def execute(self, owner, probe, action, **options):
        with ExitStack() as telemetry_scope:
            return self._execute(owner, probe, action, _telemetry_scope=telemetry_scope, **options)

    def _execute(self, owner, probe, action, *, confirmed, value, clearance_z_mm,
                gap_mm, measurement_id, preview_id, maximum, primary_generation,
                stop_epoch, xy, guard, on_motion_start, on_failure, move_xy=None,
                laser_spot_offset=(0.0, 0.0), park_after_lift=None, _telemetry_scope):
        validate_request(action, confirmed, value, clearance_z_mm, gap_mm, measurement_id, preview_id)
        requested_action = action
        if action == "lift_home_reference":
            if park_after_lift is None or self.requires_clearance or self.xy_recovery_pending_reference:
                raise SafetyError("Raised Home cannot replace interrupted-probe recovery")
            action = "reference"
        automatic = action == "measure_workpiece"
        if automatic:
            action = "measure"
        if self.xy_recovery_pending_reference and action in {"jog", "move", "clearance"}:
            raise SafetyError("Reference the border after XY recovery before moving Z")
        spot_offset = validate_probe_target(laser_spot_offset)
        clearance = finite_number(min(clearance_z_mm, maximum) if action in {"status", "forget", "clear_surface"} else clearance_z_mm,
                                  "Focus clearance", 20, maximum)
        transcript = []
        motion_started = False
        session = (owner.generation, primary_generation, stop_epoch)
        if self.session is not None and self.session[2] != stop_epoch:
            self.drop_z_reference()
        if self._z_reference is not None and self._z_reference_generation != owner.generation:
            self.drop_z_reference()
        if self.session != session:
            self.invalidate()
            self.session = session

        def send(command, motion=False):
            nonlocal motion_started
            with guard():
                if self.session != session or owner.generation != session[0]:
                    raise MachineError("Focus session changed")
            if motion:
                motion_started = True
                on_motion_start()
            started = time.monotonic()
            lines = owner._execute_acknowledged(command, allow_open=False, timeout=90 if command.startswith("G28") else 35,
                                               write_guard=guard, on_failure=on_failure if motion_started else None,
                                               interrupt_on_failure=motion_started)
            transcript.append({"command": command, "responses": list(lines),
                               "duration_seconds": round(time.monotonic() - started, 6)})
            with guard():
                if self.session != session or owner.generation != session[0]:
                    raise MachineError("Focus session changed")
            return lines

        identity_lines = send("M115")
        geometry = parse_geometry(identity_lines)
        owner.set_live_z_support(identity_lines)
        _telemetry_scope.enter_context(owner.live_z_stream(
            send, enabled=action in {"reference", "measure", "jog", "move", "clearance"}))
        firmware = "\n".join(identity_lines)
        if action in {"reference", "measure", "jog", "move", "clearance"}:
            require_z_setup_speed(firmware)
        board = parse_status(send("M123"))
        current = parse_position(send("M114"))
        if not board["z_known"]:
            self.drop_z_reference()
            self.session = session
        if self.preview and abs(self.preview["current_z_mm"] - current) > .05:
            self.preview = None
        retained = self.retain_z_reference(owner.generation)
        if retained and (retained["firmware"] != firmware or retained["geometry"] != geometry):
            self.drop_z_reference()
            self.session = session
            retained = None
        if self.reference and (self.reference["firmware"] != firmware or self.reference["geometry"] != geometry):
            self.drop_z_reference()
            self.session = session
            retained = None
        if retained is not None and board["z_known"] and 0 <= current <= maximum:
            self.reference = retained
        if self.surface and tuple(self.surface["carriage_xy_mm"]) != tuple(xy):
            self.clear_surface()
        if self.xy_sequence:
            expected_xy = self.xy_sequence["probe_carriage_xy_mm" if self.xy_sequence["phase"] == "probe" else "laser_target_xy_mm"]
            if tuple(expected_xy) != tuple(xy) or self.xy_sequence["laser_spot_offset_mm"] != spot_offset:
                self.clear_surface()
        compatible = self.calibration is not None and self.calibration["firmware"] == firmware and self.calibration["geometry"] == geometry

        def stowed():
            states = [s.strip().lower() for s in send("M119") if s.strip().lower().startswith("z_min:")]
            if states != ["z_min: triggered"]:
                raise SafetyError("Expected the confirmed stowed probe")

        def known():
            if self.z_reference_required or not board["z_known"] or not 0 <= current <= maximum:
                raise SafetyError("Reference the border before focus positioning")
            stowed()

        def move_to(target, *, fine=False):
            nonlocal current
            finite_number(target, "Focus target Z", 0, maximum)
            self.selected_clearance = clearance
            # Before a downward move, retain the restriction even if STOP makes
            # the final Z unknown. Only a verified clearance lift releases it.
            if target < clearance - .05:
                self.requires_clearance = True
            send("G21")
            send("G90")
            send(f"G1 Z{target:.3f} F{z_feed_mm_min(current, target, fine=fine)}", True)
            send("M400")
            current = parse_position(send("M114"))
            if abs(current - target) > .05:
                raise MachineError("Focus Z movement was not confirmed")
            if not parse_status(send("M123"))["z_known"]:
                raise MachineError("Focus move lost its Z reference")
            stowed()
            self.requires_clearance = self.xy_recovery_pending_reference or current < clearance - .05

        def contact_at(start):
            nonlocal current
            maximum_contact = start - 15
            send("G21")
            send("G90")
            self.requires_clearance = True
            reports = [s.strip() for s in send(f"G39 C{start:.3f} H{maximum_contact:.3f}", True) if s.strip().startswith("E3MH")]
            match = _CONTACT.fullmatch(reports[0]) if len(reports) == 1 else None
            if match is None:
                raise MachineError("G39 must report exactly one V2 surface contact")
            contact = finite_number(float(match[1]), "Surface contact", geometry["min_mm"], maximum_contact)
            stowed()
            if not parse_status(send("M123"))["z_known"]:
                raise MachineError("Probe lost its Z reference; no further move sent")
            returned = parse_position(send("M114"))
            if not contact - geometry["probe_z_mm"] - .1 <= returned <= start + .05:
                raise MachineError("Unexpected post-probe Z; no further move sent")
            current = returned
            move_to(start)
            return contact

        def measured():
            if self.surface is not None and self.surface.get("height_source") == "manual":
                raise SafetyError("Probe the surface before gauge teaching or calibration positioning")
            if self.surface is None or measurement_id != self.surface["id"]:
                raise SafetyError("Surface measurement changed; measure and preview again")
            if clearance < self.surface["contact_z_mm"] + 15:
                raise SafetyError("Selected clearance does not clear the measured surface envelope")
            return self.surface["contact_z_mm"]

        def laser_aligned():
            if self.xy_sequence and self.xy_sequence["phase"] != "laser":
                raise SafetyError("Align the laser over the measured point before lowering or teaching Z")

        if action in {"jog", "teach", "forget", "set_xy_offset"}:
            self.saved_workpiece = None
            self.job_plan = None
        if action == "reference":
            if park_after_lift is not None and (board["z_known"] or not -.25 <= current <= .25):
                raise SafetyError("Raised Home requires fresh unknown Z at its reset position")
            self.drop_z_reference()
            self.session = session
            # Service admits reference only at the confirmed border. A previous
            # teaching jog can leave a healthy, known axis below Z20; normalize
            # either side of that native-cycle starting point without a reset.
            if board["z_known"]:
                finite_number(current, "Current Z", 0, maximum)
                if maximum < 25:
                    raise SafetyError("Reference initial lift exceeds the configured ceiling")
                stowed()
                if abs(current - 20) > .05:
                    move_to(20)
            if current + 5 > maximum:
                raise SafetyError("Reference initial lift exceeds the configured ceiling")
            self.requires_clearance = True
            result = probe.native_cycle_test(guard=guard, on_motion_start=on_motion_start,
                                             expected_firmware=firmware, after_lift=park_after_lift)
            transcript.extend(result["transcript"])
            board["z_known"] = True
            current = 20.0
            border = contact_at(20)
            if abs(border) > .5:
                raise MachineError("Border contact is not near homed zero")
            move_to(clearance)
            self.reference = {"border_z_mm": border, "firmware": firmware, "geometry": geometry}
            self._reference_id = str(uuid.uuid4())
            self._z_reference = copy.deepcopy(self.reference)
            self._z_reference_generation = owner.generation
            self.z_reference_required = False
        elif action == "set_xy_offset":
            self.persist_xy_offset(value)
        elif action in {"align_probe", "align_laser", "position_probe"}:
            known()
            if self.reference is None:
                raise SafetyError("Reference the border before probe XY alignment")
            if self.requires_clearance or abs(current - clearance) > .05:
                raise SafetyError("Return to the selected clearance before probe XY alignment")
            if self.probe_xy_offset_mm is None:
                raise SafetyError("Apply the measured probe XY offset before alignment")
            if move_xy is None:
                raise MachineError("Shared controller XY alignment is unavailable")
            if action in {"align_probe", "position_probe"}:
                if action == "align_probe" and self.xy_sequence and self.xy_sequence["phase"] == "probe":
                    raise SafetyError("Probe is already aligned; measure before aligning the laser")
                surface_target = (validate_probe_target(value) if action == "position_probe" else
                                  [a+b for a, b in zip(xy, spot_offset, strict=True)])
                laser_target = [a-b for a, b in zip(surface_target, spot_offset, strict=True)]
                target = [round(a-b, 3) for a, b in zip(laser_target, self.probe_xy_offset_mm, strict=True)]
                sequence = {"laser_target_xy_mm": [round(v, 3) for v in laser_target],
                            "surface_target_xy_mm": surface_target,
                            "laser_spot_offset_mm": spot_offset,
                            "probe_carriage_xy_mm": target, "phase": "probe"}
                self.clear_surface()
            else:
                measured()
                if self.xy_sequence is None or self.xy_sequence["phase"] != "probe":
                    raise SafetyError("No measured probe alignment is available to return")
                target = self.xy_sequence["laser_target_xy_mm"]
                sequence = dict(self.xy_sequence, phase="laser")
                laser_target = target
                surface_target = sequence["surface_target_xy_mm"]
            result = move_xy(tuple(target), guard, surface_target=tuple(surface_target),
                             laser_target=tuple(laser_target))
            transcript.extend(result["transcript"])
            xy = tuple(target)
            self.xy_sequence = sequence
            self.preview = None
            if self.surface:
                self.surface["carriage_xy_mm"] = list(xy)
            if action == "align_laser" and self.job_plan is not None:
                self.job_plan["xy"] = list(xy)
        elif action == "set_workpiece_height":
            # A manual assertion uses the existing machine datum and gauge;
            # it is never evidence of probe contact or a new Z reference.
            self.job_focus_required = True
            self.clear_surface()
            self.job_focus_block_reason = "Enter a valid workpiece height or measure the surface before jobs"
            known()
            if self.reference is None or self.xy_recovery_pending_reference:
                raise SafetyError("Reference the border before entering workpiece height")
            if not compatible:
                raise SafetyError("Teach the 7 mm focus gauge before entering workpiece height")
            if self.requires_clearance or abs(current - clearance) > .05:
                raise SafetyError("Return to the selected clearance before entering workpiece height")
            entered = validate_manual_height(value)
            elevation = (self.honeycomb_height_mm + entered["material_thickness_mm"]
                         + entered["spacer_thickness_mm"])
            contact = finite_number(elevation + self.reference["border_z_mm"],
                                    "Manual surface datum", geometry["min_mm"], min(geometry["max_mm"], clearance - 15))
            elevation = contact - self.reference["border_z_mm"]
            derived = thickness_focus(elevation, entered["spacer_thickness_mm"], self.honeycomb_height_mm)
            target = contact + self.calibration["focus_offset_mm"] + derived["gap_mm"] - 7
            raster_target = contact + self.calibration["focus_offset_mm"]
            if not (0 <= target <= maximum and target < clearance
                    and 0 <= raster_target <= maximum and raster_target < clearance):
                raise SafetyError("Manual workpiece focus exceeds the available Z clearance")
            self.surface = dict(id=str(uuid.uuid4()), contact_z_mm=contact, elevation_mm=elevation,
                                carriage_xy_mm=list(xy), height_source="manual", entered_at=time.time(),
                                entered_height=entered, **derived)
            self._select_measured_job(firmware=firmware, geometry=geometry, maximum=maximum,
                                     session=session, xy=xy, current=current, clearance=clearance,
                                     gap=derived["gap_mm"], compatible=compatible)
            if self.job_plan is None:
                self.clear_surface()
                raise SafetyError(self.job_focus_block_reason)
            self.job_plan.update(derived, height_source="manual", entered_height=entered)
            self.job_focus_block_reason = "Manual workpiece height is no longer current; enter it again"
        elif action == "reuse_workpiece":
            from .saved_workpiece import reuse_workpiece

            known()
            with guard():
                reuse_workpiece(self, firmware=firmware, geometry=geometry, maximum=maximum,
                                session=session, xy=xy, current=current, clearance=clearance)
        elif action == "measure":
            self.saved_workpiece = None
            self.job_focus_required = True
            self.job_plan = None
            known()
            if self.xy_sequence and self.xy_sequence["phase"] == "laser":
                raise SafetyError("Align the probe again before remeasuring the laser target")
            if self.reference is None:
                raise SafetyError("Reference the border before measuring")
            if abs(current - clearance) > .05:
                raise SafetyError("Raise to the selected clearance before measuring this surface")
            # Only alignment created by the explicit action survives measurement.
            self.clear_surface(keep_alignment=self.xy_sequence is not None and self.xy_sequence["phase"] == "probe")
            contact = contact_at(clearance)
            self.surface = {"id": str(uuid.uuid4()), "contact_z_mm": contact,
                            "elevation_mm": contact - self.reference["border_z_mm"],
                            "carriage_xy_mm": list(xy), "measured_at": time.time()}
            derived = None
            if automatic:
                # contact_at has already verified the clearance return. A bad
                # derived thickness blocks jobs, but is not a motion failure.
                # Discard the surface so manual selection cannot reuse it.
                elevation = self.surface["elevation_mm"]
                try:
                    derived = thickness_focus(elevation, value, self.honeycomb_height_mm)
                except SafetyError:
                    thickness = elevation - self.honeycomb_height_mm - value
                    self.clear_surface(keep_alignment=True)
                    self.job_focus_block_reason = (
                        f"Invalid material thickness {thickness:.3f} mm: measured elevation "
                        f"{elevation:.3f} mm, honeycomb datum {self.honeycomb_height_mm:.3f} mm, "
                        f"spacers {value:.3f} mm. Check the datum, spacers and probe location, "
                        "then measure again. Z returned to clearance."
                    )
                    LOGGER.warning("Workpiece measurement rejected: %s", self.job_focus_block_reason)
                else:
                    self.surface.update(derived)
                    gap_mm = derived["gap_mm"]
            if not automatic or derived is not None:
                self._select_measured_job(firmware=firmware, geometry=geometry, maximum=maximum,
                                          session=session, xy=xy, current=current, clearance=clearance,
                                          gap=gap_mm, compatible=compatible)
            if derived is not None and self.job_plan is not None:
                self.job_plan.update(derived)
        elif action in {"jog", "teach", "preview"}:
            known()
            laser_aligned()
            contact = measured()
            # Probe contact is a datum, not the laser-face collision plane.
            # Teaching may legitimately yield a negative mounting offset.
            floor = 0.0
            if action == "jog":
                self.preview = None
                target = current + value
                if target < floor:
                    raise SafetyError("Focus jog would cross the Z travel minimum")
                # Only sub-millimetre downward fitting uses the fine feed.
                # Upward steps clear the gauge at the normal lift speed.
                move_to(target, fine=abs(value) < 1)
            elif action == "teach":
                if current < floor:
                    raise SafetyError("Taught position is below the Z travel minimum")
                self.preview = None
                self.persist({"id": str(uuid.uuid4()), "focus_offset_mm": current - contact,
                              "gauge_mm": 7, "taught_z_mm": current, "taught_contact_z_mm": contact,
                              "taught_at": time.time(), "firmware": firmware, "geometry": geometry})
                compatible = True
            else:
                if not compatible:
                    raise SafetyError("Teach the 7 mm focus gauge with this firmware and probe geometry first")
                target = contact + self.calibration["focus_offset_mm"] + gap_mm - 7
                finite_number(target, "Focus target", floor, maximum)
                self.preview = {"id": str(uuid.uuid4()), "measurement_id": self.surface["id"],
                                "calibration_id": self.calibration["id"], "gap_mm": gap_mm,
                                "target_z_mm": target, "current_z_mm": current,
                                "clearance_z_mm": clearance}
        elif action in {"move", "use_job"}:
            known()
            laser_aligned()
            preview = self.preview
            if not compatible or preview is None or preview_id != preview["id"] or self.surface is None or preview["measurement_id"] != self.surface["id"] or preview["calibration_id"] != self.calibration["id"] or preview["gap_mm"] != gap_mm or preview["clearance_z_mm"] != clearance or abs(preview["current_z_mm"] - current) > .05:
                raise SafetyError("Focus preview is stale; preview the current surface again")
            self.preview = None
            floor = 0.0
            finite_number(preview["target_z_mm"], "Focus target", floor, maximum)
            if action == "use_job":
                if "focus_policy" in self.surface:
                    raise SafetyError("Workpiece focus is calculated from thickness; measure again in the Machine panel")
                measured_contact = self.surface["contact_z_mm"]
                if current > clearance + .05 or self.xy_recovery_pending_reference:
                    raise SafetyError("Job focus needs a known Z at or below the selected clearance")
                if clearance < measured_contact + 15 or preview["target_z_mm"] >= clearance:
                    raise SafetyError("Job focus needs clearance above the surface and focus target")
                if self.requires_clearance and clearance < self.selected_clearance:
                    raise SafetyError("Job focus cannot reduce the retained return clearance")
                self.selected_clearance = clearance
                self.job_plan = copy.deepcopy(dict(
                    preview, id=str(uuid.uuid4()), session=session, firmware=firmware,
                    geometry=geometry, maximum=maximum, xy=list(xy),
                    calibration=self.calibration, reference=self.reference,
                    reusable=True, measurement_xy_mm=list(xy), laser_target_xy_mm=list(xy),
                    contact_z_mm=self.surface["contact_z_mm"],
                ))
                self.job_focus_required = True
            else:
                self.job_plan = None
                move_to(preview["target_z_mm"])
        elif action == "set_job_gap":
            known()
            plan = self.job_plan
            if plan is not None and "focus_policy" in plan:
                raise SafetyError("Workpiece focus is calculated from thickness; measure again to change the workpiece")
            if (plan is None or not compatible or plan["session"] != session
                    or plan["calibration"] != self.calibration
                    or plan["reference"] != self.reference
                    or plan["firmware"] != firmware or plan["geometry"] != geometry
                    or plan["maximum"] != maximum or tuple(plan["xy"]) != tuple(xy)
                    or self.xy_recovery_pending_reference):
                raise SafetyError("Workpiece focus is stale; measure the workpiece again")
            target = plan["contact_z_mm"] + self.calibration["focus_offset_mm"] + gap_mm - 7
            finite_number(target, "Workpiece focus target", 0, maximum)
            if target >= plan["clearance_z_mm"]:
                raise SafetyError("Workpiece focus target must remain below clearance")
            self.job_plan = copy.deepcopy(dict(plan, id=str(uuid.uuid4()),
                                              gap_mm=gap_mm, target_z_mm=target))
        elif action == "clearance":
            known()
            if self.requires_clearance and clearance < self.selected_clearance:
                raise SafetyError("Return to at least the clearance selected before lowering Z")
            if current > clearance + .05:
                raise SafetyError("Clearance return only raises Z; select clearance above current Z")
            self.preview = None
            move_to(clearance)
        elif action == "set_honeycomb_height":
            with guard():
                self.persist_honeycomb(value)
        elif action == "clear_surface":
            self.clear_surface()
        elif action == "forget":
            self.preview = None
            self.persist(None)
            compatible = False
        with guard():
            if self.session != session or owner.generation != session[0]:
                raise MachineError("Focus operation was cancelled")
            if action == "reference":
                self.xy_recovery_pending_reference = False
                self.requires_clearance = False
        return copy.deepcopy({"action": requested_action, "available": True, "job_focus_available": True, "job_focus": self.job_plan, "reference_ready": self.reference is not None,
                              "reference": self.reference,
                              "reference_id": self._reference_id if self.reference is not None else None,
                              "saved_workpiece_available": True,
                              "saved_workpiece": self.saved_workpiece,
                              "thickness_focus_available": True,
                              "manual_height_available": True,
                              "workpiece_focus_available": True,
                              "honeycomb_height_mm": self.honeycomb_height_mm,
                              "honeycomb_height_persistent": self.honeycomb_path is not None,
                              "job_focus_required": self.job_focus_required,
                              "job_focus_block_reason": self.job_focus_block_reason if self.job_plan is None else None,
                              "ender": owner.recovery_status(), "recovery_available": True,
                              "current_readback": {"z_mm": current, "z_known": board["z_known"], "fresh": True},
                              "surface": self.surface, "calibration": self.calibration,
                              "calibration_compatible": compatible, "calibration_persistent": self.path is not None,
                              "preview": self.preview, "max_z_mm": maximum, "clearance_z_mm": clearance,
                              "contact_min_mm": geometry["min_mm"], "contact_max_mm": clearance - 15,
                              "firmware_geometry": geometry, "transcript": transcript,
                              "requires_clearance": self.requires_clearance,
                              "xy_recovery_pending_reference": self.xy_recovery_pending_reference,
                              "return_clearance_mm": self.selected_clearance,
                              "max_teaching_step_mm": 5,
                              "focus_travel_min_z_mm": 0.0,
                              "xy_offset_available": True,
                              "position_probe_available": True,
                              "laser_spot_offset_mm": spot_offset,
                              "probe_xy_offset_mm": self.probe_xy_offset_mm,
                              "xy_sequence": self.xy_sequence,
                              "current_carriage_xy_mm": list(xy),
                              "physical_feedback": False})
