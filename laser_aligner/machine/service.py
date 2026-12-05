from __future__ import annotations

import copy
import hashlib
import json
import logging
import math
import re
import threading
import time
import weakref
from collections import deque
from collections.abc import Callable
from contextlib import contextmanager, nullcontext
from dataclasses import asdict, dataclass, field, replace
from pathlib import Path
from typing import Any

from ..air_assist import (
    AIR_ASSIST_DIRECTIVE_PREFIX,
    AirAssistCommands,
    AirAssistSettings,
    AirAssistTarget,
    validate_air_assist_settings,
)
from ..config import LaserSettings, MachineSettings
from ..errors import MachineError, SafetyError
from ..gcode.limits import MAX_STREAM_COMMANDS
from ..gcode.preview import contains_motion, parse_words, strip_comment
from ..geometry.polygon import (
    ConvexPolygon,
    convex_polygon_contains_normalized,
    normalize_convex_polygon,
    prepared_convex_polygon_contains,
)
from ..operation_focus import PREFIX as OPERATION_FOCUS_PREFIX
from ..operation_focus import mode as operation_focus_mode
from ..raster_safety import PREFIX as RASTER_BOUNDARY_PREFIX
from ..raster_safety import (
    parse_raster_boundary,
    parse_raster_travel_envelope,
    program_raster_boundary,
    require_verified_raster_travel,
)
from .controller_dialects import (
    CONTROLLER_DIALECT_REGISTRY,
    GRBL_DIALECT,
    MANUAL_QUERY_COMMANDS,
    MARLIN_DIALECT,
    CommandResponseKind,
    ControllerDialect,
    HomingResponseKind,
    clean_firmware_diagnostic,
    is_exact_grbl_locked_error_response,
    parse_grbl_coordinate_state,
    parse_grbl_realtime_status,
    parse_grbl_step_idle_delay,
    resolve_air_assist_commands,
)
from .controller_receiver import ControllerReceiver
from .controller_session import (
    CONNECTED_CONTROLLER_STATES,
    CONNECTING_CONTROLLER_STATES,
    ControllerSession,
    ControllerSessionDiagnostics,
    ControllerState,
)
from .focus_bounds import FocusXYBounds
from .grbl_stream import GrblStreamCompactor, canonical_linear_move, parse_stream_window
from .io_diagnostics import thread_snapshot
from .job_focus import FocusProgramMetadata, preserve_through_park, program_binding, retain_after_job, selected_plan
from .job_focus import binding_id as focus_binding_id
from .job_focus import check_context as check_job_focus_context
from .job_focus import move as move_job_focus
from .job_focus import program_metadata as focus_program_metadata
from .job_focus import selection_snapshot as focus_selection_snapshot
from .job_pause import JobPause
from .laser_focus import LaserFocus, validate_setup_evidence
from .laser_focus import validate_request as validate_focus_request
from .mainboard import control as control_mainboard
from .mainboard import validate_control
from .material_surface import PREFIX as MATERIAL_SURFACE_PREFIX
from .material_surface import parse as parse_material_surface
from .material_surface import program_binding as material_surface_binding
from .material_surface import snapshot_from_plan, validate_program_binding
from .probe_pin import ProbePinDiagnosticError, run_pin_diagnostic
from .secondary_controller import SecondaryMarlinFanController
from .serial_backend import list_serial_ports as list_serial_ports
from .stopped_z import capture as capture_stopped_z
from .stopped_z import connection_matches as stopped_z_connection_matches
from .stopped_z import restore as restore_stopped_z
from .transport import MachineTransport
from .transport_factory import create_machine_transport
from .z_limits import MainboardZLimits, validate_max_z
from .z_probe import CrealityZProbe, finite_number, native_homing_endpoint, parse_position
from .z_retention import ZRetention, capture_z, restore_z, z_retention_path

LOGGER = logging.getLogger(__name__)
# Withdrawn after an operator observed descent with the CR Touch pin retracted.
# Reference/Measure have no runtime override. The separately confirmed native
# homing test produces no measurement/reference authority.
_PROBE_SUSPENSION_REASON = (
    "Material probing is suspended after an unexpected descent with the probe pin "
    "retracted. Do not retry Reference border or Measure Z offset. "
    "The deployment and clearance sequence requires investigation."
)
_QUERY_COMMANDS = set(MANUAL_QUERY_COMMANDS)
_STREAM_G_CODES = {0, 1, 21, 90}
_STREAM_M_CODES = {3, 4, 5}
_STREAM_LETTERS = {"G", "M", "X", "Y", "F", "S"}
_PHOTO_COMMAND_ACK_TIMEOUT_SECONDS = 6.0
_FOCUS_OPERATION_TIMEOUT_SECONDS = 120.0
_FOCUS_XY_RECOVERY_TIMEOUT_SECONDS = 350.0
_INITIAL_CONNECT_RETRY_DELAY_SECONDS = 0.2
_CONTROLLER_CONNECT_ATTEMPTS = 3
_CONTROLLER_CONNECT_DEADLINE_SECONDS = 15.0
_CONTROLLER_SYNC_QUIET_SECONDS = 0.2
_CONTROLLER_SYNC_TIMEOUT_SECONDS = 2.0
# Compatibility timing seams retained for deterministic homing race tests. The
# production defaults come from the immutable GRBL dialect policy.
_GRBL_HOMING_STATUS_QUERY_INTERVAL_SECONDS = float(
    GRBL_DIALECT.homing.status_query_interval_seconds or 0.2
)
_GRBL_HOMING_TIMEOUT_SECONDS = GRBL_DIALECT.homing.timeout_floor_seconds
_JOB_COMMAND_ACK_TIMEOUT_SECONDS = 120.0
_GRBL_COORDINATE_EPSILON_MM = 0.001
_NONZERO_OUTPUT_MOTION_EPSILON_MM = 1e-9
_REALTIME_STOP_WRITE_DEADLINE_SECONDS = 0.35
# GRBL line responses carry no request identifier.  Hold a modest bounded quiet
# boundary after every completed transaction so reader/kernel scheduling jitter
# immediately behind a terminal response cannot silently donate a duplicate to
# the following command.  This is deliberately long enough to cover ordinary
# USB-reader scheduling while adding only 10 ms per acknowledged line.
_POST_TERMINAL_QUIET_SECONDS = 0.010
_MAX_ARM_TIMEOUT_SECONDS = 600
_PROGRAM_DIGEST_PATTERN = re.compile(r"^[0-9a-f]{64}$")

_CONTROLLER_ACTION_REQUIRED: dict[ControllerState, str] = {
    ControllerState.DISCONNECTED: "CONNECT",
    ControllerState.OPENING: "WAIT",
    ControllerState.SYNCHRONIZING: "WAIT",
    ControllerState.READY_HOME_REQUIRED: "HOME",
    ControllerState.READY_MOTION: "NONE",
    ControllerState.JOB_RUNNING: "STOP_ONLY",
    ControllerState.STOPPING: "WAIT",
    ControllerState.RECOVERING: "WAIT",
    ControllerState.RECONNECT_REQUIRED: "RECONNECT",
    ControllerState.FAULTED: "CONNECT",
    ControllerState.SHUTTING_DOWN: "NONE",
}

_ALLOWED_CONTROLLER_STATE_TRANSITIONS: dict[
    ControllerState,
    frozenset[ControllerState],
] = {
    ControllerState.DISCONNECTED: frozenset(
        {ControllerState.OPENING, ControllerState.SHUTTING_DOWN}
    ),
    ControllerState.OPENING: frozenset(
        {
            ControllerState.SYNCHRONIZING,
            ControllerState.FAULTED,
            ControllerState.RECONNECT_REQUIRED,
            ControllerState.STOPPING,
            ControllerState.DISCONNECTED,
            ControllerState.SHUTTING_DOWN,
        }
    ),
    ControllerState.SYNCHRONIZING: frozenset(
        {
            ControllerState.OPENING,
            ControllerState.READY_HOME_REQUIRED,
            ControllerState.FAULTED,
            ControllerState.RECONNECT_REQUIRED,
            ControllerState.STOPPING,
            ControllerState.DISCONNECTED,
            ControllerState.SHUTTING_DOWN,
        }
    ),
    ControllerState.READY_HOME_REQUIRED: frozenset(
        {
            ControllerState.READY_MOTION,
            ControllerState.JOB_RUNNING,
            ControllerState.STOPPING,
            ControllerState.RECONNECT_REQUIRED,
            ControllerState.DISCONNECTED,
            ControllerState.SHUTTING_DOWN,
        }
    ),
    ControllerState.READY_MOTION: frozenset(
        {
            ControllerState.READY_HOME_REQUIRED,
            ControllerState.JOB_RUNNING,
            ControllerState.STOPPING,
            ControllerState.RECONNECT_REQUIRED,
            ControllerState.DISCONNECTED,
            ControllerState.SHUTTING_DOWN,
        }
    ),
    ControllerState.JOB_RUNNING: frozenset(
        {
            ControllerState.READY_HOME_REQUIRED,
            ControllerState.READY_MOTION,
            ControllerState.STOPPING,
            ControllerState.RECONNECT_REQUIRED,
            ControllerState.SHUTTING_DOWN,
        }
    ),
    ControllerState.STOPPING: frozenset(
        {
            ControllerState.RECOVERING,
            ControllerState.RECONNECT_REQUIRED,
            ControllerState.DISCONNECTED,
            ControllerState.SHUTTING_DOWN,
        }
    ),
    ControllerState.RECOVERING: frozenset(
        {
            ControllerState.READY_HOME_REQUIRED,
            ControllerState.RECONNECT_REQUIRED,
            ControllerState.STOPPING,
            ControllerState.DISCONNECTED,
            ControllerState.SHUTTING_DOWN,
        }
    ),
    ControllerState.RECONNECT_REQUIRED: frozenset(
        {
            ControllerState.OPENING,
            ControllerState.RECOVERING,
            ControllerState.STOPPING,
            ControllerState.DISCONNECTED,
            ControllerState.SHUTTING_DOWN,
        }
    ),
    ControllerState.FAULTED: frozenset(
        {
            ControllerState.OPENING,
            ControllerState.DISCONNECTED,
            ControllerState.SHUTTING_DOWN,
        }
    ),
    ControllerState.SHUTTING_DOWN: frozenset(),
}

_FAILURE_CONTROLLER = "controller.failure"
_FAILURE_OPEN = "controller.open_failed"
_FAILURE_SYNC = "controller.sync_failed"
_FAILURE_IDENTITY = "controller.identity_mismatch"
_FAILURE_HANDSHAKE = "controller.handshake_incompatible"
_FAILURE_COMMAND_TIMEOUT = "controller.command_timeout"
_FAILURE_SESSION_QUARANTINED = "controller.session_quarantined"
_FAILURE_RECONNECT_REQUIRED = "controller.reconnect_required"
_FAILURE_HOME = "controller.home_failed"
_FAILURE_COORDINATE_QUERY = "controller.coordinate_query_failed"


def _connect_failure_code(error: BaseException) -> str:
    """Return one stable bounded diagnostic code for a candidate failure."""

    detail = str(error).lower()
    if "grbl handshake incompatibility" in detail:
        return _FAILURE_HANDSHAKE
    if "synchroniz" in detail or "quiet interval" in detail:
        return _FAILURE_SYNC
    if any(
        marker in detail
        for marker in (
            "protocol could not be identified",
            "protocol is not configured",
            "identity mismatch",
        )
    ):
        return _FAILURE_IDENTITY
    if "did not acknowledge" in detail or "overall 15 second deadline" in detail:
        return _FAILURE_COMMAND_TIMEOUT
    if any(token in detail for token in ("coordinate", "workspace", "g92")):
        return _FAILURE_COORDINATE_QUERY
    return _FAILURE_OPEN


def _add_exception_note(error: BaseException, note: str) -> None:
    """Attach cleanup context on Python 3.10 as well as newer runtimes."""

    add_note = getattr(error, "add_note", None)
    if callable(add_note):
        add_note(note)
        return
    notes = list(getattr(error, "__notes__", ()))
    notes.append(note)
    error.__notes__ = notes


def _program_line_contains_motion(line: str) -> bool:
    """Exclude strict E3-owned auxiliary instructions from G-code parsing."""

    return (focus_binding_id(line) is None
            and not line.startswith((AIR_ASSIST_DIRECTIVE_PREFIX, MATERIAL_SURFACE_PREFIX, OPERATION_FOCUS_PREFIX, RASTER_BOUNDARY_PREFIX))
            and contains_motion(line))


class _ControllerCommandRejected(MachineError):
    """A complete controller rejection whose response has been consumed."""


@dataclass(slots=True)
class JobStatus:
    running: bool = False
    phase: str = "idle"
    name: str = ""
    total_lines: int = 0
    completed_lines: int = 0
    started_at: float | None = None
    finished_at: float | None = None
    error: str | None = None
    program_digest: str = ""
    powered: bool = False

    def to_dict(self) -> dict[str, Any]:
        elapsed = None
        if self.started_at is not None:
            end = self.finished_at or time.time()
            elapsed = max(0.0, end - self.started_at)
        return {
            "running": self.running,
            "phase": self.phase,
            "name": self.name,
            "total_lines": self.total_lines,
            "completed_lines": self.completed_lines,
            "progress": 0.0 if self.total_lines == 0 else self.completed_lines / self.total_lines,
            "started_at": self.started_at,
            "finished_at": self.finished_at,
            "elapsed_seconds": elapsed,
            "error": self.error,
            "program_digest": self.program_digest or None,
            "powered": self.powered,
        }


class _JobCancelled(Exception):
    """New command admission ended; drain acknowledged ownership before cleanup."""


@dataclass(frozen=True, slots=True, eq=False)
class _JobRunContext:
    identity: int
    session: ControllerSession
    stop_event: threading.Event
    status: JobStatus
    air_assist_commands: AirAssistCommands | None
    air_assist_off_commands: tuple[str, ...]
    focus_plan: dict[str, Any] | None = None
    retained_workpiece_plan: dict[str, Any] | None = None
    pause: JobPause = field(default_factory=JobPause)
    cancel_event: threading.Event = field(default_factory=threading.Event)
    cancel_cleanup: threading.Event = field(default_factory=threading.Event)
    verified_z: dict[str, float] = field(default_factory=dict)


@dataclass(frozen=True, slots=True)
class ValidatedProgram:
    lines: tuple[str, ...]
    digest: str
    requires_laser_authorization: bool
    requires_motion: bool
    safety_profile: tuple[Any, ...]
    air_assist_commands: AirAssistCommands | None = None
    guarded_output_polygon_mm: ConvexPolygon | None = None


@dataclass(frozen=True, slots=True)
class _ProgramProof:
    program: ValidatedProgram
    snapshot: ValidatedProgram
    focus: FocusProgramMetadata
    material_lines: tuple[str, ...]


class MachineService:
    ARM_PHRASE = "ENABLE LASER CONTROL"
    # Exact generator form only. All other syntax uses the general allowlist.
    _RASTER_MOTION = re.compile(
        r"G([01]) X(-?[0-9]+(?:\.[0-9]+)?) Y(-?[0-9]+(?:\.[0-9]+)?) "
        r"F([0-9]+(?:\.[0-9]+)?)(?: S([0-9]+(?:\.[0-9]+)?))?",
        re.ASCII,
    )

    def _raster_motion_values(self, line: str) -> tuple[int, float, float, float | None] | None:
        if len(line) > 256:
            raise SafetyError("Single streamed G-code line exceeds 256 characters")
        match = self._RASTER_MOTION.fullmatch(line)
        if match is None:
            return None
        code, x, y, feed, power = match.groups()
        if code == "0" and power is not None:
            return None  # General parser rejects S on G0.
        x_value, y_value, feed_value = float(x), float(y), float(feed)
        power_value = None if power is None else float(power)
        # The complete line is at most 256 ASCII characters and this exact
        # decimal grammar has no exponent. Every parsed magnitude is therefore
        # below 1e256, far below float overflow. Other numeric spellings retain
        # the general parser's explicit finite checks; derived spots are still
        # checked by the powered/travel predicates.
        if feed_value <= 0:
            raise SafetyError("Feed rate must be positive")
        maximum = self.settings.max_travel_feed_mm_min if code == "0" else self.settings.max_work_feed_mm_min
        if feed_value > maximum:
            motion = "travel" if code == "0" else "work"
            raise SafetyError(f"{motion.capitalize()} feed F{feed_value:g} exceeds the configured {motion} ceiling of {maximum:g} mm/min")
        if power_value is not None and not 0 <= power_value <= self.laser_settings.power_max:
            raise SafetyError(f"S power must be between 0 and {self.laser_settings.power_max}")
        # The common raster form needs no per-command word dictionary or code
        # sets. All other spellings still pass through the complete allowlist.
        return (0 if code == "0" else 1), x_value, y_value, power_value

    @property
    def _protocol(self) -> str:
        """Compatibility view of the selected or resolved dialect ID."""

        return self._protocol_id

    @_protocol.setter
    def _protocol(self, value: str) -> None:
        self._protocol_id = value
        try:
            self._dialect = CONTROLLER_DIALECT_REGISTRY.get(value)
        except KeyError:
            self._dialect = None

    def _require_resolved_dialect(self) -> ControllerDialect:
        dialect = self._dialect
        if dialect is None:
            raise MachineError("Controller protocol has not been resolved")
        return dialect

    def _resolved_air_assist_commands(self) -> AirAssistCommands | None:
        settings = self.settings.air_assist
        if type(settings) is not AirAssistSettings:
            raise SafetyError("machine.air_assist must be typed AirAssistSettings")
        try:
            validate_air_assist_settings(
                settings,
                protocol=self.settings.protocol,
                primary_port=self.settings.port,
            )
            commands = resolve_air_assist_commands(
                settings,
                protocol=self.settings.protocol,
            )
        except (TypeError, ValueError) as exc:
            raise SafetyError(str(exc)) from exc
        if commands is not None and commands.target is AirAssistTarget.PRIMARY:
            self._air_assist_off_commands = commands.off_commands
        else:
            self._air_assist_off_commands = ()
        return commands

    def _require_air_assist_dialect_compatibility(self) -> None:
        commands = self._resolved_air_assist_commands()
        dialect = self._require_resolved_dialect()
        if (
            commands is not None
            and commands.target is AirAssistTarget.PRIMARY
            and commands.protocol != dialect.id
        ):
            raise SafetyError(
                "Configured air-assist output does not match the connected controller dialect"
            )

    def _air_assist_command_kind(
        self,
        line: str,
        *,
        commands: AirAssistCommands | None = None,
        resolved: bool = False,
    ) -> str | None:
        if commands is None and not resolved:
            commands = self._resolved_air_assist_commands()
        if commands is None:
            if line.strip().startswith(AIR_ASSIST_DIRECTIVE_PREFIX):
                raise SafetyError(
                    "E3 air-assist instruction has no resolved machine mapping"
                )
            return None
        try:
            return commands.kind_for_program_line(line)
        except ValueError as exc:
            raise SafetyError(str(exc)) from exc

    def _best_effort_fail_off(
        self,
        transport: MachineTransport,
        *,
        context: str,
    ) -> None:
        """Write laser-off first, then the cached configured air-off commands."""

        with self._transport_write_lock:
            self._best_effort_fail_off_locked(transport, context=context)

    def _best_effort_fail_off_locked(
        self,
        transport: MachineTransport,
        *,
        context: str,
    ) -> None:
        """Write fail-off commands while the caller owns the transport write gate."""

        off_commands = tuple(
            dict.fromkeys(
                (
                    *self._active_job_air_assist_off_commands,
                    *self._air_assist_off_commands,
                )
            )
        )
        for command in ("M5", *off_commands):
            try:
                transport.write_line(command)
                self._append_log("TX", f"{command} ({context})")
            except Exception as exc:
                self._append_log(
                    "ERROR",
                    f"{context} command {command!r} failed: {exc}",
                )

    def _attempt_grbl_abort(self, session: ControllerSession, *, deadline: float) -> None:
        """Bound realtime interruption of the exact published GRBL session."""
        policy = session.dialect.emergency_stop
        if session.dialect is not GRBL_DIALECT or policy.raw_command is None:
            return
        finished = threading.Event()
        failures: list[Exception] = []

        def interrupt() -> None:
            try:
                session.transport.write_raw(policy.raw_command)
            except Exception as exc:
                failures.append(exc)
            finally:
                finished.set()

        try:
            threading.Thread(target=interrupt, name="controller-realtime-stop", daemon=True).start()
        except Exception as exc:
            self._append_log("ERROR", f"{policy.failure_label} could not start: {exc}; continuing with M5")
            return
        if not finished.wait(max(0.0, deadline - time.monotonic())):
            self._append_log("ERROR", f"{policy.failure_label} write timed out; continuing with M5")
        elif failures:
            self._append_log("ERROR", f"{policy.failure_label} failed: {failures[0]}")
        else:
            self._append_log("TX", policy.success_log)

    def _start_bounded_stop_cleanup(
        self,
        session: ControllerSession,
        *,
        context: str,
        deadline: float,
        emergency_line: str | None = None,
        emergency_success_log: str | None = None,
        emergency_failure_label: str | None = None,
    ) -> None:
        """Order fail-off behind an in-flight write without blocking STOP forever."""

        finished = threading.Event()

        def cleanup() -> None:
            try:
                with self._transport_write_lock:
                    if emergency_line is not None:
                        try:
                            session.transport.write_line(emergency_line)
                        except Exception as exc:
                            self._append_log(
                                "ERROR",
                                f"{emergency_failure_label or 'Emergency stop'} failed: {exc}",
                            )
                        else:
                            self._append_log(
                                "TX",
                                emergency_success_log or emergency_line,
                            )
                    self._best_effort_fail_off_locked(
                        session.transport,
                        context=context,
                    )
            finally:
                try:
                    session.transport.close()
                except Exception as exc:
                    session.diagnostics.record_event(f"STOP close failed: {exc}")
                finished.set()

        try:
            threading.Thread(
                target=cleanup,
                name=f"controller-stop-cleanup-{session.generation}",
                daemon=True,
            ).start()
        except Exception as exc:
            self._append_log(
                "ERROR",
                f"{context} worker could not start: {exc}",
            )
            remaining = max(0.0, deadline - time.monotonic())
            acquired = self._transport_write_lock.acquire(timeout=remaining)
            try:
                if acquired:
                    self._best_effort_fail_off_locked(
                        session.transport,
                        context=f"{context} synchronous fallback",
                    )
            finally:
                if acquired:
                    self._transport_write_lock.release()
                try:
                    session.transport.close()
                except Exception as close_error:
                    session.diagnostics.record_event(
                        f"STOP fallback close failed: {close_error}"
                    )
            return
        remaining = max(0.0, deadline - time.monotonic())
        if not finished.wait(remaining):
            self._append_log(
                "ERROR",
                f"{context} M5/close remains queued behind an in-flight write",
            )
            LOGGER.error(
                "primary controller STOP cleanup pending generation=%d endpoint=%s "
                "protocol=%s code=STOP_CLEANUP_TIMEOUT detail=%s",
                session.generation,
                session.resolved_endpoint,
                session.dialect.id,
                f"{context} M5/close queued behind in-flight write",
            )

    def _secondary_controller_for(
        self,
        commands: AirAssistCommands | None,
    ) -> SecondaryMarlinFanController | None:
        if commands is None or commands.target is not AirAssistTarget.PI_SECONDARY:
            return None
        controller = self._secondary_air_assist
        if controller is None:
            raise SafetyError(
                "The Pi-owned secondary Marlin Air Assist controller is unavailable"
            )
        if controller.binding != commands:
            raise SafetyError(
                "The Pi-owned secondary Air Assist controller does not match the "
                "immutable job mapping"
            )
        return controller

    def _prepare_secondary_air_assist_for_start(
        self,
        program: ValidatedProgram,
    ) -> None:
        controller = self._secondary_controller_for(program.air_assist_commands)
        if controller is None:
            candidate = self._secondary_air_assist
            if candidate is None or not candidate.owner._mainboard_fan1_used:
                return
            controller = candidate
        try:
            controller.ensure_off()
        except Exception as exc:
            raise SafetyError(
                "Pi-owned secondary Air Assist could not establish acknowledged OFF: "
                + " ".join(str(exc).split())[:320]
            ) from exc
        self._append_log("AUX", "M106 S0 (acknowledged pre-start OFF)")

    @contextmanager
    def _secondary_job_write_guard(self):
        """Linearize only an auxiliary write, never its acknowledgement wait."""

        with self._secondary_write_gate:
            if self._current_job_stop_event().is_set():
                raise MachineError("Job stopped")
            yield

    def _raise_if_secondary_faulted(self) -> None:
        context = self._current_job_run_context()
        commands = (
            context.air_assist_commands
            if context is not None
            else self._active_job_air_assist_commands
        )
        controller = self._secondary_controller_for(commands)
        if controller is None:
            return
        controller.raise_if_faulted()

    def _execute_secondary_air_assist_instruction(self, line: str) -> bool:
        context = self._current_job_run_context()
        commands = (
            context.air_assist_commands
            if context is not None
            else self._active_job_air_assist_commands
        )
        if commands is None or commands.target is not AirAssistTarget.PI_SECONDARY:
            return False
        kind = self._air_assist_command_kind(line, commands=commands)
        if kind is None:
            return False
        controller = self._secondary_controller_for(commands)
        assert controller is not None
        self._check_line_safety(line, job_execution=True)
        enabled = kind == "on"
        controller.set_enabled(
            enabled,
            mapping_digest=commands.mapping_digest,
            write_guard=self._secondary_job_write_guard,
        )
        physical = commands.on_commands if enabled else commands.off_commands
        self._append_log("AUX", f"{' / '.join(physical)} (acknowledged)")
        return True

    def _best_effort_secondary_off(
        self,
        *,
        context: str,
        commands: AirAssistCommands | None = None,
        allow_reopen: bool = True,
        interrupt_on_failure: bool = False,
    ) -> None:
        if commands is None:
            commands = self._active_job_air_assist_commands
        if commands is None:
            try:
                commands = self._resolved_air_assist_commands()
            except Exception:
                commands = None
        try:
            controller = self._secondary_controller_for(commands)
        except Exception as exc:
            self._append_log(
                "ERROR",
                f"{context} secondary Air Assist OFF unavailable: {exc}",
            )
            return
        if controller is None:
            candidate = self._secondary_air_assist
            if candidate is None or not candidate.owner._mainboard_fan1_used:
                return
            controller = candidate
        try:
            off = (controller.best_effort_off() if allow_reopen and not interrupt_on_failure else
                   controller.best_effort_off(allow_reopen=allow_reopen, interrupt_on_failure=interrupt_on_failure))
            if off:
                self._append_log("AUX", f"M106 S0 ({context})")
            else:
                self._append_log(
                    "ERROR",
                    f"{context} secondary command 'M106 S0' was not acknowledged",
                )
        except Exception as exc:
            self._append_log(
                "ERROR",
                f"{context} secondary command 'M106 S0' failed: {exc}",
            )

    def _queue_secondary_off(self, *, context: str, allow_reopen=True, interrupt_on_failure=False) -> None:
        commands = self._active_job_air_assist_commands
        mainboard_used = self._secondary_air_assist is not None and self._secondary_air_assist.owner._mainboard_fan1_used
        if not mainboard_used and (commands is None or commands.target is not AirAssistTarget.PI_SECONDARY):
            return

        def cleanup() -> None:
            try:
                self._best_effort_secondary_off(context=context, allow_reopen=allow_reopen,
                                                interrupt_on_failure=interrupt_on_failure)
            finally:
                with self._secondary_cleanup_lock:
                    if self._secondary_cleanup_thread is threading.current_thread():
                        self._secondary_cleanup_thread = None

        with self._secondary_cleanup_lock:
            current = self._secondary_cleanup_thread
            if current is not None and current.is_alive():
                return
            thread = threading.Thread(
                target=cleanup,
                name="secondary-air-assist-off",
                daemon=True,
            )
            self._secondary_cleanup_thread = thread
            try:
                thread.start()
            except Exception:
                self._secondary_cleanup_thread = None
                raise

    def _uses_grbl_coordinate_state(self) -> bool:
        dialect = self._dialect
        return bool(
            self.settings.backend == "serial"
            and dialect is not None
            and dialect.coordinate_state_query_commands
        )

    def __init__(
        self,
        settings: MachineSettings,
        laser_settings: LaserSettings,
        hardware_enabled: bool = False,
        laser_lockout: bool = False,
        *,
        secondary_air_assist: SecondaryMarlinFanController | None = None,
        cpu_cooling_enabled: bool = False,
        mainboard_limits_path: Path | None = None,
        focus_calibration_path: Path | None = None,
    ):
        if type(laser_lockout) is not bool:
            raise TypeError("laser_lockout must be an exact boolean")
        if type(cpu_cooling_enabled) is not bool:
            raise TypeError("cpu_cooling_enabled must be an exact boolean")
        if cpu_cooling_enabled and (hardware_enabled is not True or secondary_air_assist is None):
            raise SafetyError("CPU cooling requires hardware authority and the shared Ender connection")
        self.cpu_cooling_enabled = cpu_cooling_enabled
        self._cpu_cooling_session: tuple[int, int] | None = None
        self.settings = settings
        self._laser_focus = LaserFocus(focus_calibration_path, settings.air_assist.port)
        self._mainboard_z_limits = MainboardZLimits(mainboard_limits_path, settings.air_assist.port)
        settings.mainboard_max_z_mm = self._mainboard_z_limits.load(settings.mainboard_max_z_mm)
        self.laser_settings = laser_settings
        self.hardware_enabled = hardware_enabled
        self.laser_lockout = laser_lockout
        if (
            secondary_air_assist is not None
            and not isinstance(
                secondary_air_assist,
                SecondaryMarlinFanController,
            )
        ):
            raise TypeError(
                "secondary_air_assist must be SecondaryMarlinFanController or None"
            )
        self._secondary_air_assist = secondary_air_assist
        self._z_probe = (
            None if secondary_air_assist is None else CrealityZProbe(
                secondary_air_assist.owner, lambda: self.request_stop(_recover=False)
            )
        )
        self._z_probe_active = False
        self._focus_operation_active = False
        self._z_probe_result: dict[str, Any] | None = None
        self._controller_state = ControllerState.DISCONNECTED
        self._controller_state_revision = 0
        self._controller_session_generation = 0
        self._session: ControllerSession | None = None
        self._candidate_session: ControllerSession | None = None
        self._candidate_connect_deadline: float | None = None
        self._last_session_diagnostics: ControllerSessionDiagnostics | None = None
        self._last_controller_failure: str | None = None
        self._last_controller_failure_code: str | None = None
        self._last_controller_failed_command: str | None = None
        self._last_controller_stop_at: float | None = None
        self._last_controller_recovery_at: float | None = None
        self._recovery_thread: threading.Thread | None = None
        self._recovery_stop_epoch: int | None = None
        self._recovery_endpoint: str | None = None
        self._recovery_protocol: str | None = None
        self._recovery_baudrate: int | None = None
        self._shutdown_requested = False
        self._last_replacement_request_epoch: int | None = None
        self._last_replacement_session_generation: int | None = None
        self._transport: MachineTransport | None = None
        # Keep the last known valid OFF mapping available even if mutable
        # settings later become invalid during an emergency cleanup path.
        self._air_assist_off_commands: tuple[str, ...] = ()
        self._active_job_air_assist_off_commands: tuple[str, ...] = ()
        self._active_job_air_assist_commands: AirAssistCommands | None = None
        self._protocol = settings.protocol
        self._active_port = settings.port
        self._active_baudrate = settings.baudrate
        self._connected = False
        self._connecting = False
        self._trusted_controller_session_established = False
        self._controller_reconnect_required = False
        self._coordinate_reference_ready = False
        self._coordinate_reference_session_generation: int | None = None
        self._coordinate_state_reference: dict[str, Any] | None = None
        # Incremental UI jogging is translated to absolute moves.  This
        # position is published only by Home / park or a completed jog and is
        # invalidated whenever another operation can change machine position.
        self._jog_position_mm: tuple[float, float] | None = None
        self._armed_until = 0.0
        self._armed_until_monotonic = 0.0
        self._armed_program_digest: str | None = None
        self._lock = threading.RLock()
        # One locally validated immutable program, never a persisted/client proof.
        self._validated_program_cache: _ProgramProof | None = None
        # Own each command/ack exchange, and allow a multi-command operation
        # to retain that ownership through its complete controller sequence.
        # Emergency stop intentionally bypasses this lock.
        self._command_lock = threading.RLock()
        # This tiny gate orders software STOP after any in-flight job write.
        # It is never held while waiting for a controller acknowledgement.
        self._transport_write_lock = threading.RLock()
        # Admission may wait for secondary ACKs; never block primary STOP cleanup.
        self._job_pause_write_lock = threading.RLock()
        self._validated_stream_window: tuple[tuple[str, ...], int] | None = None
        # STOP never waits for a secondary acknowledgement.  This gate spans
        # only the actual auxiliary serial write so STOP can order an already
        # authorized ON before its independently queued OFF cleanup.
        self._secondary_write_gate = threading.Lock()
        self._secondary_cleanup_lock = threading.Lock()
        self._secondary_cleanup_thread: threading.Thread | None = None
        self._job = JobStatus()
        self._job_thread: threading.Thread | None = None
        self._job_stop = threading.Event()
        self._active_job_context: _JobRunContext | None = None
        self._job_context = threading.local()
        self._job_identity = 0
        self._stop_epoch_lock = threading.Lock()
        self._stop_epoch = 0
        self._authorization_epoch = 0
        self._operation_context = threading.local()
        self._job_laser_authorized = False
        self._last_successful_job: dict[str, Any] | None = None
        self._log: deque[str] = deque(maxlen=200)
        self._z_retention_configured = secondary_air_assist is not None and focus_calibration_path is not None
        self._z_retention_binding = self._retained_z_binding()
        retention_path = z_retention_path(focus_calibration_path) if self._z_retention_configured else None
        self._z_retention = ZRetention(retention_path, self._z_retention_binding)
        # Consume a clean checkpoint before the Pi startup path can open either
        # controller. Failure to publish dirty state must prevent connection.
        self._pending_retained_z = self._z_retention.take()
        self._stopped_z = None
        self._z_retention_restored = False
        self._clean_z_disconnected = False
        self._z_retention_reason = "No clean Z checkpoint is available"
        try:
            configured_air = resolve_air_assist_commands(
                self.settings.air_assist,
                protocol=self.settings.protocol,
            )
        except (AttributeError, TypeError, ValueError):
            configured_air = None
        if (
            configured_air is not None
            and configured_air.target is AirAssistTarget.PRIMARY
        ):
            self._air_assist_off_commands = configured_air.off_commands

    def _retained_z_binding(self) -> dict[str, Any]:
        """Bind retained physical coordinates to this exact configured rig."""
        if not self._z_retention_configured:
            return {}
        binding = {
            "primary": [self.settings.backend, self.settings.protocol,
                        self.settings.port, self.settings.baudrate],
            "secondary": [self.settings.air_assist.port, self.settings.air_assist.baudrate],
            "maximum": self.settings.mainboard_max_z_mm,
            "work_area": asdict(self.settings.work_area),
            "photo": [self.settings.photo_x, self.settings.photo_y, self.settings.photo_z],
            "spot_offset": [self.laser_settings.spot_offset_x_mm, self.laser_settings.spot_offset_y_mm],
            "guarded_output_polygon_mm": self.laser_settings.guarded_output_polygon_mm,
        }
        return json.loads(json.dumps(binding, allow_nan=False))

    def _invalidate_retained_z(self, reason: str, *, require_reference: bool = True) -> None:
        """Revoke memory authority without waiting for disk or serial locks."""
        self._z_retention.invalidate()
        self._clean_z_disconnected = False
        self._pending_retained_z = None
        self._stopped_z = None
        self._z_retention_restored = False
        self._z_retention_reason = reason
        self._laser_focus.drop_z_reference(require_reference=require_reference)

    def discard_retained_z(self, reason: str = "Reference Z again before using focus", *,
                           require_reference: bool = True) -> None:
        self._invalidate_retained_z(reason, require_reference=require_reference)
        self._z_retention.discard()

    def _retained_z_status(self) -> dict[str, Any]:
        current = (self._z_probe is not None and
                   self._laser_focus.retain_z_reference(self._z_probe.owner.generation) is not None)
        restored = self._z_retention_restored and current
        reason = ("Restored Z is no longer current; reference the border again"
                  if self._z_retention_restored and not current else self._z_retention_reason)
        return {**self._z_retention.status(), "restored": restored, "reason": reason}

    def _restore_retained_z_after_connect(self, session: ControllerSession, epoch: int) -> None:
        snapshot, self._pending_retained_z = self._pending_retained_z, None
        if snapshot is None:
            return
        owner = None if self._z_probe is None else self._z_probe.owner
        deadline = time.monotonic() + 8.0
        generation = None if owner is None else owner.generation

        @contextmanager
        def guard():
            with self._secondary_write_gate, self._stop_epoch_lock:
                if (self._stop_epoch != epoch or self._shutdown_requested
                    or not self._same_controller_session(self._session, session)
                    or owner is None or owner.generation != generation
                    or self._retained_z_binding() != self._z_retention_binding
                    or time.monotonic() >= deadline):
                    raise MachineError("Retained Z restore was cancelled or its machine binding changed")
                yield

        try:
            if (session.dialect is not GRBL_DIALECT or owner is None or not owner.ready
                or self.hardware_enabled is not True or self.settings.allow_motion is not True):
                raise MachineError("Retained Z needs the initialized separate Ender controller")
            with self._z_retention.claim_guard():
                with owner._lock:
                    restore_z(owner, self._laser_focus, snapshot, self.settings.mainboard_max_z_mm, guard)
                with guard():
                    self._z_retention_restored = True
                    self._z_retention_reason = "Z reference restored after a clean exit; XY Home is still required"
        except Exception as exc:
            self.discard_retained_z(f"Retained Z was not restored: {exc}")
            self._append_log("INFO", self._z_retention_reason)

    def _capture_retained_z_for_disconnect(self, deadline: float) -> tuple[dict, int, int] | None:
        """Read an idle checkpoint while the caller exclusively owns commands."""
        owner = None if self._z_probe is None else self._z_probe.owner
        if owner is None or not owner._lock.acquire(blocking=False):
            return None
        try:
            return self._capture_retained_z_locked(deadline)
        finally:
            owner._lock.release()

    def _capture_retained_z_locked(self, deadline: float) -> tuple[dict, int, int] | None:
        owner = self._z_probe.owner
        with self._lock:
            session = self._session
            if (self._z_retention.path is None or owner is None or not owner.ready
                or session is None or session.dialect is not GRBL_DIALECT
                or session.configured_endpoint != self.settings.port
                or session.baudrate != self.settings.baudrate
                or session.dialect.id != self.settings.protocol
                or self._controller_state is not ControllerState.READY_MOTION
                or self._job.running or self.armed or self._z_probe_active or self._focus_operation_active
                or self._laser_focus.requires_clearance or self._laser_focus.xy_recovery_pending_reference
                or self._recovery_stop_epoch is not None
                or self._retained_z_binding() != self._z_retention_binding
                or self._laser_focus.retain_z_reference(owner.generation) is None):
                return None
        epoch = self.operation_generation()
        generation = owner.generation

        @contextmanager
        def guard():
            with self._secondary_write_gate, self._stop_epoch_lock:
                if (self._stop_epoch != epoch or not self._same_controller_session(self._session, session)
                    or owner.generation != generation or self._job.running or self.armed
                    or time.monotonic() >= deadline):
                    raise MachineError("Clean Z checkpoint was cancelled or exceeded the shutdown deadline")
                yield

        try:
            self.send_command("M5", timeout=max(.001, min(.5, deadline - time.monotonic())),
                              _expected_stop_epoch=epoch, _write_guard=guard)
            self.send_command(session.dialect.motion_barrier_command,
                              timeout=max(.001, min(.5, deadline - time.monotonic())),
                              _internal_motion=True, _expected_stop_epoch=epoch, _write_guard=guard)
            if self.sample_realtime_position(_write_guard=guard)["state"].lower() != "idle":
                raise MachineError("Primary controller did not confirm idle for clean Z retention")
            with owner._lock:
                owner._all_fans_off(allow_open=False, write_guard=guard, timeout=.5,
                                   interrupt_on_failure=False)
                if self._laser_focus.job_plan is not None:
                    from .job_focus import selection_snapshot

                    selection_snapshot(self, self._laser_focus.job_plan["id"])
                snapshot = capture_z(owner, self._laser_focus, self.settings.mainboard_max_z_mm, guard)
            with guard():
                pass
            return snapshot, generation, epoch
        except Exception as exc:
            self.discard_retained_z(f"Clean Z checkpoint was not saved: {exc}")
            self._append_log("INFO", self._z_retention_reason)
            return None

    def _set_controller_state_locked(
        self,
        state: ControllerState,
        *,
        session: ControllerSession | None = None,
        failure: object | None = None,
        failure_code: str | None = None,
        failed_command: str | None = None,
        force_terminal: bool = False,
    ) -> None:
        """Publish one coherent controller state and its compatibility views."""

        if not isinstance(state, ControllerState):
            raise TypeError("controller state must be ControllerState")
        previous = self._controller_state
        if (
            previous is not state
            and state not in _ALLOWED_CONTROLLER_STATE_TRANSITIONS[previous]
            and not (
                force_terminal
                and state
                in {ControllerState.DISCONNECTED, ControllerState.SHUTTING_DOWN}
            )
        ):
            raise MachineError(
                "Invalid primary-controller state transition: "
                f"{previous.value} -> {state.value}"
            )
        if previous is not state:
            self._controller_state = state
            self._controller_state_revision += 1
            target_for_log = session or self._session or self._candidate_session
            LOGGER.info(
                "primary controller transition previous=%s state=%s revision=%d "
                "generation=%s endpoint=%s protocol=%s reason=%s",
                previous.value,
                state.value,
                self._controller_state_revision,
                (
                    self._controller_session_generation
                    if target_for_log is None
                    else target_for_log.generation
                ),
                "-" if target_for_log is None else target_for_log.resolved_endpoint,
                "-" if target_for_log is None else target_for_log.dialect.id,
                "-" if failure is None else str(failure)[:240],
            )
        target = session or self._session or self._candidate_session
        if target is not None:
            target.diagnostics.set_state(state)
            self._last_session_diagnostics = target.diagnostics
            if failure is not None:
                target.diagnostics.record_failure(
                    failure,
                    code=failure_code or _FAILURE_CONTROLLER,
                    command=failed_command,
                )
        if failure is not None:
            self._last_controller_failure = str(failure)[:500]
            self._last_controller_failure_code = (
                failure_code
                or (
                    _FAILURE_OPEN
                    if state is ControllerState.FAULTED
                    else _FAILURE_SESSION_QUARANTINED
                )
            )
            self._last_controller_failed_command = failed_command
        self._connected = state in CONNECTED_CONTROLLER_STATES
        self._connecting = state in CONNECTING_CONTROLLER_STATES
        self._controller_reconnect_required = (
            state is ControllerState.RECONNECT_REQUIRED
        )

    def _next_controller_session_generation_locked(self) -> int:
        self._controller_session_generation += 1
        return self._controller_session_generation

    @staticmethod
    def _transport_endpoint(
        transport: MachineTransport,
        attribute: str,
        fallback: str,
    ) -> str:
        try:
            value = getattr(transport, attribute)
            if callable(value):
                value = value()
        except Exception:
            value = None
        if type(value) is str and value.strip():
            return value.strip()
        return fallback

    def _make_controller_session(
        self,
        *,
        transport: MachineTransport,
        dialect: ControllerDialect,
        endpoint: str,
        baudrate: int,
        state: ControllerState,
    ) -> ControllerSession:
        with self._lock:
            generation = self._next_controller_session_generation_locked()
        diagnostics = ControllerSessionDiagnostics(state)
        return ControllerSession(
            generation=generation,
            transport=transport,
            dialect=dialect,
            configured_endpoint=self._transport_endpoint(
                transport,
                "configured_endpoint",
                endpoint,
            ),
            resolved_endpoint=self._transport_endpoint(
                transport,
                "resolved_endpoint",
                endpoint,
            ),
            baudrate=baudrate,
            created_at=time.time(),
            created_monotonic=time.monotonic(),
            diagnostics=diagnostics,
        )

    def _attach_controller_receiver(self, session: ControllerSession) -> ControllerSession:
        """Attach receive ownership only after the private handshake succeeded."""
        if session.dialect is not GRBL_DIALECT:
            return session
        owner = weakref.ref(self)

        def failed(reason: str) -> None:
            machine = owner()
            if machine is not None:
                machine._mark_controller_command_state_untrusted(session, reason=reason)

        def realtime(line: str) -> bool:
            machine = owner()
            return machine._observe_job_pause(session, line) if machine is not None else False

        receiver = ControllerReceiver(
            session.transport, session.dialect,
            on_failure=failed,
            on_idle=lambda line: session.diagnostics.record_rx(None, line),
            owner_alive=lambda: owner() is not None,
            on_realtime=realtime,
        )
        return replace(session, receiver=receiver)

    @staticmethod
    def _read_session_line(session: ControllerSession, *, timeout: float) -> str | None:
        source = session.receiver or session.transport
        return source.read_line(timeout=timeout)

    @staticmethod
    def _raise_session_failure(session: ControllerSession) -> None:
        if session.receiver is not None and session.receiver.failure is not None:
            raise MachineError(session.receiver.failure)

    @staticmethod
    def _begin_session_transaction(
        session: ControllerSession, sequence: int, write: Callable[[], None],
    ) -> None:
        if session.receiver is not None:
            session.receiver.begin(sequence, write)
        else:
            write()

    def _end_session_transaction(self, session: ControllerSession, sequence: int | None) -> None:
        if session.receiver is not None:
            try:
                session.receiver.end(sequence)
            except Exception as exc:
                self._mark_controller_command_state_untrusted(session, reason=exc)
                raise

    @staticmethod
    def _same_controller_session(
        left: ControllerSession | None,
        right: ControllerSession | None,
    ) -> bool:
        return bool(left is not None and left.matches(right))

    def _adopt_legacy_test_session_locked(self) -> ControllerSession | None:
        """Bridge old tests that directly install the former private fields.

        Product code never mutates those fields directly. Keeping this narrow
        adapter lets focused legacy safety tests continue to construct a
        transport without weakening publication of real connection candidates.
        """

        if self._session is not None:
            return self._session
        transport = self._transport
        if (
            transport is None
            or not self._connected
            or self._controller_reconnect_required
            or getattr(
                transport,
                "test_only_allow_legacy_input_synchronization",
                False,
            )
            is not True
        ):
            return None
        dialect = self._dialect
        if dialect is None:
            return None
        session = self._make_controller_session(
            transport=transport,
            dialect=dialect,
            endpoint=self._active_port,
            baudrate=self._active_baudrate,
            state=(
                ControllerState.READY_MOTION
                if self._coordinate_reference_ready
                else ControllerState.READY_HOME_REQUIRED
            ),
        )
        drain = getattr(transport, "drain", None)
        discarded = drain() if callable(drain) else []
        session.diagnostics.set_synchronization(
            {
                "method": "legacy-test-adoption",
                "discarded_lines": len(discarded),
            }
        )
        self._session = session
        if self._controller_state in {
            ControllerState.DISCONNECTED,
            ControllerState.FAULTED,
        }:
            self._set_controller_state_locked(ControllerState.OPENING, session=session)
            self._set_controller_state_locked(
                ControllerState.SYNCHRONIZING,
                session=session,
            )
        self._set_controller_state_locked(
            ControllerState.READY_HOME_REQUIRED,
            session=session,
        )
        if self._coordinate_reference_ready:
            self._coordinate_reference_session_generation = session.generation
            self._set_controller_state_locked(
                ControllerState.READY_MOTION,
                session=session,
            )
        return session

    def _current_job_run_context(self) -> _JobRunContext | None:
        context = getattr(self._job_context, "current", None)
        if isinstance(context, _JobRunContext):
            return context
        return self._active_job_context

    def _current_job_stop_event(self) -> threading.Event:
        context = self._current_job_run_context()
        return self._job_stop if context is None else context.stop_event

    @property
    def controller_state(self) -> ControllerState:
        with self._lock:
            return self._controller_state

    @property
    def connected(self) -> bool:
        with self._lock:
            if self._session is None and self._transport is not None and self._connected:
                # Compatibility only for older tests that directly install
                # private fields instead of calling connect().
                return not self._connecting and not self._controller_reconnect_required
            return self._controller_state in CONNECTED_CONTROLLER_STATES

    @property
    def armed(self) -> bool:
        return self.connected and time.monotonic() < self._armed_until_monotonic

    def _clear_arm_authorization(self) -> None:
        self._armed_until = 0.0
        self._armed_until_monotonic = 0.0
        self._armed_program_digest = None

    def _invalidate_coordinate_reference(self) -> None:
        self._pause_hold_session_generation = None
        self._laser_focus.invalidate()
        if self._z_probe is not None:
            self._z_probe.invalidate()
            self._z_probe_result = None
        self._coordinate_reference_ready = False
        self._coordinate_reference_session_generation = None
        self._coordinate_state_reference = None
        self._jog_position_mm = None

    def _mark_controller_command_state_untrusted(
        self,
        session: ControllerSession | None = None,
        *,
        reason: object = "controller exchange became ambiguous",
        recover: bool = True,
        failure_code: str = _FAILURE_SESSION_QUARANTINED,
        failed_command: str | None = None,
    ) -> None:
        """Quarantine only the exact session whose response position is unknown."""

        with self._lock:
            if session is None:
                session = self._adopt_legacy_test_session_locked()
            if session is None:
                self._invalidate_coordinate_reference()
                return
            if not self._same_controller_session(self._session, session):
                return
            self._invalidate_retained_z("Controller communication failed; reference Z again")
            session.diagnostics.record_failure(
                reason,
                code=failure_code,
                command=failed_command,
            )
            # Use the published session, including its receive owner. Identity
            # remains exact transport+generation even for an earlier snapshot.
            session = self._session
            assert session is not None
            if session.receiver is not None:
                session.receiver.stop()
            self._session = None
            self._transport = None
            self._invalidate_coordinate_reference()
            self._set_controller_state_locked(
                ControllerState.RECONNECT_REQUIRED,
                session=session,
                failure=reason,
                failure_code=failure_code,
                failed_command=failed_command,
            )
            transcript = session.diagnostics.snapshot()["transcript"][-8:]
            LOGGER.warning(
                "primary controller session quarantined generation=%d endpoint=%s "
                "protocol=%s code=%s command=%s detail=%s transcript=%s",
                session.generation,
                session.resolved_endpoint,
                session.dialect.id,
                failure_code,
                failed_command or "-",
                str(reason)[:500],
                " | ".join(str(item) for item in transcript)[:1200],
            )
        with self._stop_epoch_lock:
            self._authorization_epoch += 1
            self._clear_arm_authorization()
            self._job_laser_authorized = False
            context = self._active_job_context
            if context is not None and context.session.matches(session):
                context.stop_event.set()
            recovery_epoch = self._stop_epoch
        # Quarantine means execution/response authority is uncertain, not normal
        # completion. GRBL M5 may wait behind powered planner work, so first
        # attempt the same bounded realtime abort used by explicit STOP. Do not
        # manufacture an operator STOP epoch or replace the initiating failure.
        deadline = time.monotonic() + _REALTIME_STOP_WRITE_DEADLINE_SECONDS
        if session.dialect is GRBL_DIALECT:
            self._attempt_grbl_abort(session, deadline=deadline)
        self._start_bounded_stop_cleanup(
            session, context="uncertain-session quarantine", deadline=deadline,
        )
        try:
            self._z_retention.discard()
        except Exception as exc:
            self._append_log("ERROR", f"Could not invalidate saved Z after controller failure: {exc}")
        if recover and callable(getattr(session.transport, "synchronize_input", None)):
            self._schedule_controller_recovery(recovery_epoch, session=session)

    def operation_generation(self) -> int:
        """Capture the STOP generation when an operation is requested.

        Queue owners should retain this value and bind it in
        :meth:`operation_scope` inside the eventual worker. That makes a STOP
        cancel work which was already queued but had not begun executing.
        """

        with self._stop_epoch_lock:
            return self._stop_epoch

    @contextmanager
    def operation_scope(self, generation: int):
        """Bind a request-time STOP generation to machine calls on this thread."""

        if isinstance(generation, bool) or not isinstance(generation, int):
            raise TypeError("Machine operation generation must be an integer")
        previous = getattr(self._operation_context, "stop_epoch", None)
        self._operation_context.stop_epoch = generation
        try:
            yield
        finally:
            if previous is None:
                try:
                    del self._operation_context.stop_epoch
                except AttributeError:
                    pass
            else:
                self._operation_context.stop_epoch = previous

    def _operation_stop_epoch(self) -> int:
        bound = getattr(self._operation_context, "stop_epoch", None)
        if bound is not None:
            return int(bound)
        return self.operation_generation()

    def _require_operation_generation_current(
        self,
        generation: int,
        *,
        operation: str,
    ) -> None:
        with self._stop_epoch_lock:
            if self._stop_epoch != generation:
                raise MachineError(f"{operation} was cancelled by software STOP")

    def _require_expected_session_generation_locked(
        self,
        expected_session_generation: int | None,
        *,
        operation: str,
    ) -> None:
        """Compare one caller-observed generation at the mutation point.

        The caller must own ``_command_lock`` and ``_lock``.  Comparing the
        monotonic service generation (rather than only ``_session``) also works
        while an exact failed session is quarantined and no active session is
        published.
        """

        if expected_session_generation is None:
            return
        if (
            isinstance(expected_session_generation, bool)
            or not isinstance(expected_session_generation, int)
            or expected_session_generation < 0
        ):
            raise TypeError("Expected controller session generation must be a non-negative integer")
        if self._controller_session_generation != expected_session_generation:
            raise MachineError(
                f"{operation} expected controller session generation "
                f"{expected_session_generation}, but current generation is "
                f"{self._controller_session_generation}"
            )

    def _append_log(self, direction: str, line: str) -> None:
        entry = f"{time.strftime('%H:%M:%S')} {direction} {line}"
        self._log.append(entry)
        LOGGER.debug("machine %s %s", direction, line)

    def _classify_and_record_rx(
        self,
        session: ControllerSession,
        sequence: int | None,
        response: str,
    ) -> CommandResponseKind:
        kind = session.dialect.classify_command_response(response)
        if kind is CommandResponseKind.FIRMWARE_DIAGNOSTIC:
            clean = clean_firmware_diagnostic(response)
            assert clean is not None
            command = session.diagnostics.snapshot()["last_tx_command"] or "unowned input"
            session.diagnostics.record_rx(sequence, clean)
            session.diagnostics.record_event(
                f"firmware_diagnostic generation={session.generation} "
                f"transaction={command}: {clean}"
            )
            self._append_log(
                "INFO",
                f"Controller firmware diagnostic generation={session.generation} "
                f"during {command}: {clean}",
            )
            LOGGER.warning(
                "primary controller firmware diagnostic generation=%d sequence=%s "
                "command=%r message=%s",
                session.generation,
                "-" if sequence is None else sequence,
                command,
                clean,
            )
            return kind
        self._append_log("RX", response)
        session.diagnostics.record_rx(sequence, response)
        return kind

    def connect(
        self,
        port: str | None = None,
        protocol: str | None = None,
        baudrate: int | None = None,
    ) -> dict[str, Any]:
        """Establish one fully synchronized controller session.

        A newly opened transport remains a private candidate until every
        non-motion bring-up transaction succeeds. No ordinary command can
        resolve that transport through ``_require_connection`` before the
        final publication compare-and-set.
        """

        self._require_safety_configuration()
        connect_stop_epoch = self._operation_stop_epoch()
        with self._command_lock:
            with self._lock:
                self._adopt_legacy_test_session_locked()
                if self._shutdown_requested:
                    raise MachineError("Controller service is shutting down")
                if (
                    self._session is not None
                    and self._controller_state in CONNECTED_CONTROLLER_STATES
                ):
                    return self.status()
                recovery = self._controller_state in {
                    ControllerState.RECONNECT_REQUIRED,
                    ControllerState.RECOVERING,
                    ControllerState.STOPPING,
                }
            selected_protocol = self.settings.protocol if protocol is None else protocol
            if type(selected_protocol) is not str:
                raise MachineError("Protocol must be auto, grbl, or marlin")
            selected = selected_protocol.lower()
            if selected not in {"auto", *CONTROLLER_DIALECT_REGISTRY.ids}:
                raise MachineError("Protocol must be auto, grbl, or marlin")
            active_port = self.settings.port if port is None else port
            if type(active_port) is not str or not active_port.strip():
                raise MachineError("Controller port must be a non-empty string")
            active_baudrate = self.settings.baudrate if baudrate is None else baudrate
            if type(active_baudrate) is not int or active_baudrate <= 0:
                raise MachineError("Controller baud rate must be a positive integer")
            # A clean file must never coexist with a newly admitted controller
            # session. A failed dirty write rejects connection before opening.
            if self._pending_retained_z is None:
                saved = self._z_retention.take()
            else:
                self._z_retention.assert_claim()
                saved = None
            self._clean_z_disconnected = False
            if saved is not None:
                self._pending_retained_z = saved
            stopped_z = self._stopped_z
            retain_stopped_z = stopped_z_connection_matches(
                self, stopped_z, active_port, selected, active_baudrate, connect_stop_epoch,
            )
            if not retain_stopped_z and (recovery or self._retained_z_binding() != self._z_retention_binding
                or active_port != self.settings.port or selected != self.settings.protocol
                or active_baudrate != self.settings.baudrate):
                self.discard_retained_z("Changed connection or recovery requires a fresh Z reference")
            # A new primary session may inherit Z from a consumed clean checkpoint
            # or an explicit stationary-Z job stop. Drop the live datum before opening;
            # successful restoration below establishes its verified successor.
            self._laser_focus.drop_z_reference(require_reference=False)
            self._z_retention_restored = False
            return self._connect_locked(
                active_port=active_port,
                selected_protocol=selected,
                active_baudrate=active_baudrate,
                expected_stop_epoch=connect_stop_epoch,
                recovery=recovery,
            )

    def _connect_locked(
        self,
        *,
        active_port: str,
        selected_protocol: str,
        active_baudrate: int,
        expected_stop_epoch: int,
        recovery: bool,
    ) -> dict[str, Any]:
        if self.hardware_enabled is not True:
            raise SafetyError(
                "The current process was not granted hardware authority "
                "and cannot open the configured controller."
            )
        started = time.monotonic()
        deadline = started + _CONTROLLER_CONNECT_DEADLINE_SECONDS
        with self._lock:
            self._candidate_connect_deadline = deadline
        last_error: BaseException | None = None
        attempted_transports: list[MachineTransport] = []
        for attempt in range(1, _CONTROLLER_CONNECT_ATTEMPTS + 1):
            self._raise_if_connection_cancelled(expected_stop_epoch)
            if time.monotonic() >= deadline:
                last_error = MachineError(
                    "Controller connection exceeded the overall 15 second deadline"
                )
                break
            LOGGER.info(
                "primary controller connect attempt=%d/%d endpoint=%s protocol=%s "
                "baudrate=%d recovery=%s",
                attempt,
                _CONTROLLER_CONNECT_ATTEMPTS,
                active_port,
                selected_protocol,
                active_baudrate,
                recovery,
            )
            with self._lock:
                self._set_controller_state_locked(
                    ControllerState.RECOVERING if recovery else ControllerState.OPENING
                )
            transport = create_machine_transport(
                self.settings.backend,
                active_port,
                active_baudrate,
            )
            if any(transport is previous for previous in attempted_transports):
                # A retry is useful only with a genuinely new input stream.
                # Reusing an object that may still contain a late terminal line
                # would turn a fresh-session retry into same-session ambiguity.
                break
            # Retain the bounded candidates: Python may recycle an id once an
            # earlier object is collected, even for a genuinely fresh stream.
            attempted_transports.append(transport)
            provisional_dialect = (
                GRBL_DIALECT
                if selected_protocol == "auto"
                else CONTROLLER_DIALECT_REGISTRY.get(selected_protocol)
            )
            candidate = self._make_controller_session(
                transport=transport,
                dialect=provisional_dialect,
                endpoint=active_port,
                baudrate=active_baudrate,
                state=(
                    ControllerState.RECOVERING
                    if recovery
                    else ControllerState.OPENING
                ),
            )
            with self._lock:
                self._candidate_session = candidate
                self._last_session_diagnostics = candidate.diagnostics
            try:
                transport.open()
                self._raise_if_connection_cancelled(expected_stop_epoch)
                with self._lock:
                    if not recovery:
                        self._set_controller_state_locked(
                            ControllerState.SYNCHRONIZING,
                            session=candidate,
                        )
                self._wait_for_controller_startup(
                    expected_stop_epoch=expected_stop_epoch
                )
                dialect_id = self._identify_protocol(
                    expected_stop_epoch=expected_stop_epoch,
                    selected_protocol=selected_protocol,
                )
                dialect = CONTROLLER_DIALECT_REGISTRY.get(dialect_id)
                candidate = replace(candidate, dialect=dialect)
                with self._lock:
                    if (
                        self._candidate_session is None
                        or self._candidate_session.generation != candidate.generation
                    ):
                        raise MachineError(
                            "Controller connection was cancelled before synchronization"
                        )
                    self._candidate_session = candidate
                self._validate_candidate_air_assist(dialect)
                if self.settings.backend == "serial" and dialect is GRBL_DIALECT:
                    try:
                        self._normalize_and_release_grbl_after_connect(
                            session=candidate,
                            expected_stop_epoch=expected_stop_epoch,
                        )
                        self._verify_grbl_candidate_alignment(
                            candidate,
                            expected_stop_epoch=expected_stop_epoch,
                        )
                    except (MachineError, _ControllerCommandRejected) as exc:
                        if any(
                            marker in str(exc).lower()
                            for marker in ("cancelled", "superseded", "shutdown")
                        ):
                            raise
                        raise MachineError(
                            f"GRBL handshake incompatibility: {exc}"
                        ) from exc
                elif self.settings.backend == "serial" and dialect is MARLIN_DIALECT:
                    self._send_candidate_command(
                        candidate,
                        MARLIN_DIALECT.laser_off_command,
                        timeout=max(
                            _PHOTO_COMMAND_ACK_TIMEOUT_SECONDS,
                            self.settings.read_timeout,
                        ),
                        expected_stop_epoch=expected_stop_epoch,
                    )
                air_assist = resolve_air_assist_commands(
                    self.settings.air_assist,
                    protocol=dialect.id,
                )
                if (
                    air_assist is not None
                    and air_assist.target is AirAssistTarget.PRIMARY
                ):
                    for command in air_assist.off_commands:
                        self._send_candidate_command(
                            candidate,
                            command,
                            timeout=max(
                                _PHOTO_COMMAND_ACK_TIMEOUT_SECONDS,
                                self.settings.read_timeout,
                            ),
                            expected_stop_epoch=expected_stop_epoch,
                        )
                self._raise_if_connection_cancelled(expected_stop_epoch)
                candidate = self._attach_controller_receiver(candidate)
                if candidate.receiver is not None:
                    candidate.receiver.start()
                with self._lock, (
                    candidate.receiver.authority()
                    if candidate.receiver is not None
                    else nullcontext()
                ):
                    if (
                        self._candidate_session is None
                        or self._candidate_session.generation != candidate.generation
                        or self._shutdown_requested
                    ):
                        raise MachineError(
                            "Controller connection was cancelled before publication"
                        )
                    self._session = candidate
                    self._candidate_session = None
                    self._candidate_connect_deadline = None
                    self._transport = candidate.transport
                    self._protocol = dialect.id
                    self._active_port = active_port
                    self._active_baudrate = active_baudrate
                    self._invalidate_coordinate_reference()
                    self._clear_arm_authorization()
                    self._trusted_controller_session_established = True
                    if recovery:
                        self._last_controller_recovery_at = time.time()
                    self._set_controller_state_locked(
                        ControllerState.READY_HOME_REQUIRED,
                        session=candidate,
                    )
                self._resolved_air_assist_commands()
                self._restore_retained_z_after_connect(candidate, expected_stop_epoch)
                stopped_z = self._stopped_z
                if stopped_z is not None:
                    try:
                        restore_stopped_z(self, stopped_z, candidate, expected_stop_epoch)
                    except Exception as exc:
                        with self._stop_epoch_lock:
                            if self._stop_epoch == expected_stop_epoch:
                                self._invalidate_retained_z(f"Stop job could not retain Z: {exc}")
                        self._append_log("INFO", f"Stop job could not retain Z: {exc}")
                    finally:
                        with self._stop_epoch_lock:
                            if self._stopped_z is stopped_z:
                                self._stopped_z = None
                self._append_log(
                    "INFO",
                    f"connected session {candidate.generation} using {dialect.id}",
                )
                LOGGER.info(
                    "primary controller session ready generation=%d endpoint=%s "
                    "protocol=%s recovery=%s action_required=HOME",
                    candidate.generation,
                    candidate.resolved_endpoint,
                    dialect.id,
                    recovery,
                )
                return self.status()
            except BaseException as exc:
                last_error = exc
                # Admission already dirtied the file. Do not place another
                # fallible disk flush in front of candidate M5/close cleanup.
                self._invalidate_retained_z("Controller connection failed; reference Z again")
                candidate.diagnostics.record_failure(
                    exc,
                    code=_connect_failure_code(exc),
                )
                attempt_transcript = candidate.diagnostics.snapshot()["transcript"][-8:]
                LOGGER.warning(
                    "primary controller connect attempt failed attempt=%d/%d "
                    "generation=%d endpoint=%s protocol=%s detail=%s transcript=%s",
                    attempt,
                    _CONTROLLER_CONNECT_ATTEMPTS,
                    candidate.generation,
                    candidate.resolved_endpoint,
                    candidate.dialect.id,
                    str(exc)[:500],
                    " | ".join(str(item) for item in attempt_transcript)[:1200],
                )
                with self._lock:
                    if (
                        self._candidate_session is not None
                        and self._candidate_session.generation == candidate.generation
                    ):
                        self._candidate_session = None
                if candidate.receiver is not None:
                    candidate.receiver.stop()
                self._best_effort_fail_off(
                    candidate.transport,
                    context=f"connection attempt {attempt} cleanup",
                )
                try:
                    candidate.transport.close()
                except Exception as close_error:
                    candidate.diagnostics.record_failure(
                        f"connection cleanup close failed: {close_error}"
                    )
                self._active_job_air_assist_off_commands = ()
                self._best_effort_secondary_off(context="connection cleanup")
                self._raise_if_connection_cancelled(expected_stop_epoch)
                if isinstance(exc, (SafetyError, _ControllerCommandRejected)) or (
                    "authentication_failed" in str(exc).lower()
                ):
                    break
                if attempt >= _CONTROLLER_CONNECT_ATTEMPTS:
                    break
                remaining = deadline - time.monotonic()
                if remaining <= _INITIAL_CONNECT_RETRY_DELAY_SECONDS:
                    break
                self._append_log(
                    "INFO",
                    "Controller session attempt failed; opening a fresh transport",
                )
                time.sleep(_INITIAL_CONNECT_RETRY_DELAY_SECONDS)
        assert last_error is not None
        with self._lock:
            self._session = None
            self._transport = None
            self._candidate_connect_deadline = None
            self._invalidate_coordinate_reference()
            self._clear_arm_authorization()
            self._set_controller_state_locked(
                (
                    ControllerState.RECONNECT_REQUIRED
                    if recovery or self._trusted_controller_session_established
                    else ControllerState.FAULTED
                ),
                failure=last_error,
                failure_code=_connect_failure_code(last_error),
            )
            LOGGER.error(
                "primary controller connect failed endpoint=%s protocol=%s "
                "recovery=%s code=%s detail=%s",
                active_port,
                selected_protocol,
                recovery,
                _connect_failure_code(last_error),
                str(last_error)[:500],
            )
        raise last_error

    def _raise_if_connection_cancelled(self, expected_stop_epoch: int) -> None:
        with self._stop_epoch_lock:
            cancelled = self._stop_epoch != expected_stop_epoch
        with self._lock:
            shutting_down = self._shutdown_requested
        if cancelled:
            raise MachineError("Controller connection was cancelled by software STOP")
        if shutting_down:
            raise MachineError("Controller connection was cancelled by shutdown")

    def _remaining_candidate_timeout(self, requested: float) -> float:
        with self._lock:
            deadline = self._candidate_connect_deadline
        if deadline is None:
            return requested
        remaining = deadline - time.monotonic()
        if remaining <= 0.0:
            raise MachineError(
                "Controller connection exceeded the overall 15 second deadline"
            )
        return min(requested, remaining)

    def ensure_connected(self) -> dict[str, Any]:
        """Return a trusted connection, reconnecting when necessary."""

        requested_stop_epoch = self._operation_stop_epoch()
        with self._stop_epoch_lock:
            if self._stop_epoch != requested_stop_epoch:
                raise MachineError("Controller connection was cancelled by software STOP")
        # Keep the observe-disconnect-connect sequence under the same ownership
        # used by controller operations. Otherwise two queued operations can
        # both observe one untrusted connection and the later caller can tear
        # down the fresh connection established by the first caller.
        with self._command_lock:
            with self._lock:
                self._adopt_legacy_test_session_locked()
                connected = (
                    self._session is not None
                    and self._controller_state in CONNECTED_CONTROLLER_STATES
                )
            if connected:
                return self.status()
            return self.connect()

    def _wait_for_controller_startup(
        self,
        *,
        expected_stop_epoch: int,
    ) -> list[str]:
        with self._lock:
            session = self._candidate_session
        if session is None:
            raise MachineError("Controller connection candidate is unavailable")
        startup_delay = max(0.0, self.settings.controller_startup_delay)
        if startup_delay:
            bounded_delay = self._remaining_candidate_timeout(startup_delay)
            time.sleep(bounded_delay)
            if bounded_delay < startup_delay:
                raise MachineError(
                    "Controller startup settling exceeded the overall connection deadline"
                )
        self._raise_if_connection_cancelled(expected_stop_epoch)
        synchronize = getattr(session.transport, "synchronize_input", None)
        if callable(synchronize):
            synchronization_timeout = self._remaining_candidate_timeout(
                _CONTROLLER_SYNC_TIMEOUT_SECONDS
            )
            if synchronization_timeout < _CONTROLLER_SYNC_QUIET_SECONDS:
                raise MachineError(
                    "Controller connection deadline cannot accommodate the required quiet interval"
                )
            try:
                evidence = synchronize(
                    quiet_interval=_CONTROLLER_SYNC_QUIET_SECONDS,
                    timeout=synchronization_timeout,
                )
            except TypeError:
                # Compatibility for narrow scripted fakes predating the keyword
                # API. Product transports implement the keyword-only contract.
                evidence = synchronize()
            session.diagnostics.set_synchronization(evidence)
            startup: list[str] = []
        else:
            if (
                getattr(
                    session.transport,
                    "test_only_allow_legacy_input_synchronization",
                    False,
                )
                is not True
            ):
                raise MachineError(
                    "Primary-controller transport does not implement bounded input "
                    "synchronization"
                )
            # Explicitly tagged test-only compatibility seam. Both supported
            # product transports implement bounded quiet synchronization.
            startup = session.transport.drain()
            session.diagnostics.set_synchronization(
                {
                    "method": "legacy-test-drain",
                    "discarded_lines": len(startup),
                }
            )
        for line in startup:
            self._classify_and_record_rx(session, None, line)
        return startup

    def _identify_protocol(
        self,
        *,
        expected_stop_epoch: int,
        selected_protocol: str = "auto",
    ) -> str:
        with self._lock:
            session = self._candidate_session
        if session is None:
            raise MachineError("Controller connection candidate is unavailable")
        probes = (
            CONTROLLER_DIALECT_REGISTRY.probe_attempts
            if selected_protocol == "auto"
            else tuple(
                probe
                for probe in CONTROLLER_DIALECT_REGISTRY.probe_attempts
                if probe.dialect_id == selected_protocol
            )
        )
        for probe in probes:
            dialect = CONTROLLER_DIALECT_REGISTRY.get(probe.dialect_id)
            probe_session = replace(session, dialect=dialect)
            with self._lock:
                if not self._same_controller_session(self._candidate_session, session):
                    raise MachineError("Controller connection candidate was superseded")
                self._candidate_session = probe_session
            session = probe_session
            try:
                responses = self._send_candidate_command(
                    session,
                    probe.command,
                    timeout=probe.timeout_seconds,
                    expected_stop_epoch=expected_stop_epoch,
                    terminal_error_consumed=probe.terminal_error_consumed,
                )
            except _ControllerCommandRejected as exc:
                if selected_protocol != "auto":
                    raise MachineError(
                        f"Controller identity query did not terminate cleanly: {exc}"
                    ) from exc
                responses = []
            if dialect.recognizes_identity(responses):
                session.diagnostics.set_firmware_identity(responses)
                return dialect.id
            if selected_protocol != "auto":
                contradictory = next(
                    (
                        other
                        for other in CONTROLLER_DIALECT_REGISTRY.dialects
                        if other.id != selected_protocol
                        and other.recognizes_identity(responses)
                    ),
                    None,
                )
                if contradictory is not None:
                    raise MachineError(
                        "Controller identity mismatch: configured protocol "
                        f"{selected_protocol} but $I reported {contradictory.display_name} identity"
                    )
                identity_payload = tuple(
                    response
                    for response in responses
                    if dialect.classify_command_response(response)
                    is not CommandResponseKind.ACKNOWLEDGEMENT
                )
                if selected_protocol == "grbl" and not identity_payload:
                    session.diagnostics.set_firmware_identity(())
                    message = (
                        "identity payload unavailable; continuing explicit-GRBL "
                        "capability verification"
                    )
                    self._append_log("INFO", message)
                    LOGGER.info(
                        "primary controller %s generation=%d endpoint=%s",
                        message,
                        session.generation,
                        session.resolved_endpoint,
                    )
                    return selected_protocol
                break
        if selected_protocol == "auto":
            raise MachineError(
                "Controller protocol is not configured and could not be inferred from "
                "controller identity payload. Configure machine.protocol only after "
                "verifying the controller dialect."
            )
        raise MachineError(
            f"Controller identity mismatch: configured protocol {selected_protocol} "
            "did not match the controller identity response."
        )

    def _validate_candidate_air_assist(self, dialect: ControllerDialect) -> None:
        try:
            commands = resolve_air_assist_commands(
                self.settings.air_assist,
                protocol=dialect.id,
            )
        except (TypeError, ValueError) as exc:
            raise SafetyError(str(exc)) from exc
        if (
            commands is not None
            and commands.target is AirAssistTarget.PRIMARY
            and commands.protocol != dialect.id
        ):
            raise SafetyError(
                "Configured air-assist output does not match the connected controller dialect"
            )

    def _send_candidate_command(
        self,
        session: ControllerSession,
        command: str,
        *,
        timeout: float,
        expected_stop_epoch: int,
        terminal_error_consumed: bool = False,
    ) -> list[str]:
        """Execute one transaction against an unpublished exact candidate."""

        self._raise_if_connection_cancelled(expected_stop_epoch)
        with self._lock:
            current = self._candidate_session
            if not self._same_controller_session(current, session):
                raise MachineError("Controller connection candidate was superseded")
        transaction_started = time.monotonic()
        sequence = session.diagnostics.next_command(command)
        with self._transport_write_lock:
            self._raise_if_connection_cancelled(expected_stop_epoch)
            try:
                session.transport.write_line(command)
                self._append_log("TX", command)
            except Exception as exc:
                raise MachineError(
                    f"Command {command!r} failed while writing candidate session: {exc}"
                ) from exc
        try:
            responses = self._wait_for_ack(
                self._remaining_candidate_timeout(timeout),
                expected_stop_epoch=expected_stop_epoch,
                terminal_error_consumed=terminal_error_consumed,
                session=session,
                command_sequence=sequence,
                transaction_started_at=transaction_started,
                require_active_session=False,
            )
            LOGGER.info(
                "primary controller handshake transaction generation=%d endpoint=%s "
                "protocol=%s sequence=%d command=%r duration_seconds=%.6f terminal=%s",
                session.generation,
                session.resolved_endpoint,
                session.dialect.id,
                sequence,
                command,
                max(0.0, time.monotonic() - transaction_started),
                CommandResponseKind.ACKNOWLEDGEMENT.value,
            )
            return responses
        except _ControllerCommandRejected:
            raise
        except Exception as exc:
            raise MachineError(f"Command {command!r} failed: {exc}") from exc

    def _verify_grbl_candidate_alignment(
        self,
        session: ControllerSession,
        *,
        expected_stop_epoch: int,
    ) -> None:
        timeout = max(_PHOTO_COMMAND_ACK_TIMEOUT_SECONDS, self.settings.read_timeout)
        modal_command, offsets_command = GRBL_DIALECT.coordinate_state_query_commands
        modal = self._send_candidate_command(
            session,
            modal_command,
            timeout=timeout,
            expected_stop_epoch=expected_stop_epoch,
        )
        offsets = self._send_candidate_command(
            session,
            offsets_command,
            timeout=timeout,
            expected_stop_epoch=expected_stop_epoch,
        )
        coordinate_state = parse_grbl_coordinate_state(modal, offsets)
        transaction_started = time.monotonic()
        sequence = session.diagnostics.next_command("?")
        with self._transport_write_lock:
            self._raise_if_connection_cancelled(expected_stop_epoch)
            try:
                session.transport.write_raw(b"?")
                self._append_log("TX", "? (connection synchronization)")
            except Exception as exc:
                raise MachineError(
                    f"GRBL realtime synchronization query failed while writing: {exc}"
                ) from exc
        realtime_timeout = self._remaining_candidate_timeout(timeout)
        deadline = time.monotonic() + realtime_timeout
        while time.monotonic() < deadline:
            self._raise_if_connection_cancelled(expected_stop_epoch)
            try:
                response = self._read_session_line(session,
                    timeout=min(0.2, max(0.0, deadline - time.monotonic()))
                )
            except Exception as exc:
                raise MachineError(
                    f"GRBL realtime synchronization query failed while reading: {exc}"
                ) from exc
            if not response:
                continue
            kind = self._classify_and_record_rx(session, sequence, response)
            if kind is CommandResponseKind.FIRMWARE_DIAGNOSTIC:
                continue
            stripped = response.strip()
            if stripped.startswith("<") and stripped.endswith(">"):
                parse_grbl_realtime_status(
                    stripped,
                    coordinate_state=coordinate_state,
                )
                self._reject_queued_unowned_responses(
                    session,
                    command_sequence=sequence,
                    transaction_deadline=deadline,
                )
                session.diagnostics.record_success(
                    sequence,
                    started_monotonic=transaction_started,
                    terminal_classification=CommandResponseKind.REALTIME_STATUS.value,
                )
                return
            if kind is CommandResponseKind.ACKNOWLEDGEMENT:
                raise MachineError(
                    "Unexpected unowned acknowledgement while synchronizing GRBL status"
                )
            if kind in {CommandResponseKind.ERROR, CommandResponseKind.ALARM}:
                raise MachineError(stripped)
            raise MachineError(
                "Unexpected startup or malformed response while synchronizing GRBL status: "
                f"{stripped!r}"
            )
        raise MachineError(
            "Controller did not provide a valid GRBL realtime status within "
            f"{realtime_timeout:g} seconds"
        )

    def _schedule_controller_recovery(
        self,
        expected_stop_epoch: int,
        *,
        session: ControllerSession,
    ) -> None:
        """Start or retarget one communication-only recovery worker."""

        with self._lock:
            if self._shutdown_requested:
                return
            self._recovery_stop_epoch = expected_stop_epoch
            self._recovery_endpoint = session.configured_endpoint
            self._recovery_protocol = session.dialect.id
            self._recovery_baudrate = session.baudrate
            running = self._recovery_thread
            if running is not None and running.is_alive():
                if self._controller_state is ControllerState.STOPPING:
                    self._set_controller_state_locked(ControllerState.RECOVERING)
                return
            if self._controller_state in {
                ControllerState.STOPPING,
                ControllerState.RECONNECT_REQUIRED,
            }:
                self._set_controller_state_locked(ControllerState.RECOVERING)
            thread = threading.Thread(
                target=self._controller_recovery_worker,
                name="primary-controller-recovery",
                daemon=True,
            )
            self._recovery_thread = thread
            try:
                thread.start()
            except Exception as exc:
                self._recovery_thread = None
                self._set_controller_state_locked(
                    ControllerState.RECONNECT_REQUIRED,
                    failure=f"Controller recovery worker could not start: {exc}",
                )

    def _controller_recovery_worker(self) -> None:
        """Recover communication only; never Home, move, arm, or resume a job."""

        try:
            while True:
                with self._lock:
                    if self._shutdown_requested:
                        return
                    expected_stop_epoch = self._recovery_stop_epoch
                    endpoint = self._recovery_endpoint
                    protocol = self._recovery_protocol
                    baudrate = self._recovery_baudrate
                if (
                    expected_stop_epoch is None
                    or endpoint is None
                    or protocol is None
                    or baudrate is None
                ):
                    return
                try:
                    with self.operation_scope(expected_stop_epoch):
                        self.connect(
                            port=endpoint,
                            protocol=protocol,
                            baudrate=baudrate,
                        )
                except Exception as exc:
                    with self._lock:
                        if self._shutdown_requested:
                            return
                        if self._recovery_stop_epoch != expected_stop_epoch:
                            if self._controller_state is ControllerState.STOPPING:
                                self._set_controller_state_locked(
                                    ControllerState.RECOVERING
                                )
                            continue
                        if self._controller_state is ControllerState.RECOVERING:
                            self._set_controller_state_locked(
                                ControllerState.RECONNECT_REQUIRED,
                                failure=exc,
                                failure_code=_FAILURE_RECONNECT_REQUIRED,
                            )
                    LOGGER.warning(
                        "primary controller recovery failed endpoint=%s protocol=%s "
                        "stop_epoch=%d code=%s detail=%s",
                        endpoint,
                        protocol,
                        expected_stop_epoch,
                        _FAILURE_RECONNECT_REQUIRED,
                        str(exc)[:500],
                    )
                    return
                with self._lock:
                    if self._recovery_stop_epoch != expected_stop_epoch:
                        continue
                    LOGGER.info(
                        "primary controller recovery complete stop_epoch=%d "
                        "generation=%s endpoint=%s protocol=%s action_required=HOME",
                        expected_stop_epoch,
                        "-" if self._session is None else self._session.generation,
                        endpoint,
                        protocol,
                    )
                return
        finally:
            with self._lock:
                if self._recovery_thread is threading.current_thread():
                    self._recovery_thread = None

    def disconnect(self, *, deadline: float | None = None) -> None:
        # Capture only an already-idle machine. A busy operation goes directly
        # through priority STOP; closing the app never waits for it to become
        # eligible for retention or initiates a clearance move.
        deadline = time.monotonic() + 2.0 if deadline is None else deadline
        with self._lock:
            if self._clean_z_disconnected and self._session is None and not self._job.running:
                return
        acquired = self._command_lock.acquire(blocking=False)
        checkpoint = None
        try:
            if acquired:
                try:
                    checkpoint = self._capture_retained_z_for_disconnect(deadline)
                except Exception as exc:
                    # Persistence/validation failure must never skip ordinary
                    # disconnect's priority M5/STOP cleanup below.
                    self._invalidate_retained_z(f"Clean Z checkpoint failed: {exc}")
                    self._append_log("ERROR", self._z_retention_reason)
            # request_stop owns exact-session M5, close and cancellation. Its
            # ordinary invalidation happens before a new clean file is written.
            self.stop_job(emergency=False, _recover=False)
            with self._command_lock, self._lock:
                self._best_effort_secondary_off(context="disconnect cleanup", allow_reopen=False,
                                                interrupt_on_failure=False)
                self._active_job_air_assist_off_commands = ()
                self._active_job_air_assist_commands = None
                self._session = None
                self._candidate_session = None
                self._candidate_connect_deadline = None
                self._transport = None
                self._invalidate_coordinate_reference()
                self._clear_arm_authorization()
                self._job_laser_authorized = False
                self._recovery_stop_epoch = None
                if not self._shutdown_requested:
                    self._set_controller_state_locked(ControllerState.DISCONNECTED, force_terminal=True)
            if checkpoint is not None:
                self._save_disconnected_z(checkpoint, deadline)
        finally:
            if acquired:
                self._command_lock.release()

    def _save_disconnected_z(self, checkpoint: tuple[dict, int, int], deadline: float) -> None:
        snapshot, generation, captured_epoch = checkpoint
        owner = self._z_probe.owner
        cleanup = self._secondary_cleanup_thread
        if cleanup is not None and cleanup.is_alive():
            cleanup.join(timeout=max(0., min(.5, deadline - time.monotonic())))
        revision = self._z_retention.revision()

        @contextmanager
        def guard():
            # Disk staging/fsync happens outside this small gate. The store
            # checks its memory revision before the atomic publish; STOP can
            # invalidate a staged save without waiting on disk or an ACK.
            with self._stop_epoch_lock:
                if (self._stop_epoch != captured_epoch + 1 or self._session is not None
                    or owner.generation != generation or not owner._trusted
                    or owner._secondary_fan_enabled is not False
                    or (cleanup is not None and cleanup.is_alive())
                    or self._job.running or self._z_probe_active or self._focus_operation_active
                    or self._active_port != self.settings.port
                    or self._active_baudrate != self.settings.baudrate
                    or self._protocol != self.settings.protocol
                    or self._retained_z_binding() != self._z_retention_binding
                    or time.monotonic() >= deadline):
                    raise MachineError("Z checkpoint lost clean-shutdown authority")
                yield

        try:
            if not self._z_retention.save(snapshot, expected_revision=revision, guard=guard):
                raise MachineError("Z checkpoint was invalidated while it was being saved")
            with guard():
                self._clean_z_disconnected = True
                self._z_retention_reason = "Known Z saved after a clean idle exit"
            self._append_log("INFO", self._z_retention_reason)
        except Exception as exc:
            self.discard_retained_z(f"Known Z was not saved: {exc}")
            self._append_log("INFO", self._z_retention_reason)

    def replace_connection(self) -> dict[str, Any]:
        """Explicitly replace an untrusted session under a fresh STOP generation.

        ``disconnect()`` intentionally advances the STOP generation as part of
        its laser-off cleanup.  A reconnect worker is normally still bound to
        the generation captured when the UI action was queued, so the new
        ``connect()`` must receive a scope captured after that cleanup.  Exactly
        one generation advance belongs to disconnect itself; any additional
        advance proves that a concurrent STOP raced with replacement and must
        cancel the attempt.
        """

        requested_generation = self._operation_stop_epoch()
        with self._command_lock:
            with self._stop_epoch_lock:
                current_generation = self._stop_epoch
            with self._lock:
                if (
                    current_generation != requested_generation
                    and self._last_replacement_request_epoch == requested_generation
                    and self._session is not None
                    and self._last_replacement_session_generation
                    == self._session.generation
                    and self._controller_state in CONNECTED_CONTROLLER_STATES
                ):
                    return self.status()
                if current_generation != requested_generation:
                    raise MachineError(
                        "Controller reconnection was cancelled by software STOP"
                    )
                # Reconnect is idempotent after another caller or automatic
                # recovery has already published a trusted successor.
                if (
                    self._session is not None
                    and self._controller_state in CONNECTED_CONTROLLER_STATES
                    and not self._controller_reconnect_required
                ):
                    return self.status()
                previous = self._session
                endpoint = (
                    previous.configured_endpoint
                    if previous is not None
                    else self._active_port
                )
                protocol = (
                    previous.dialect.id if previous is not None else self._protocol
                )
                baudrate = (
                    previous.baudrate
                    if previous is not None
                    else self._active_baudrate
                )
            self.stop_job(emergency=False, _recover=False)
            replacement_generation = self.operation_generation()
            try:
                with self.operation_scope(replacement_generation):
                    result = self.connect(
                        port=endpoint,
                        protocol=protocol,
                        baudrate=baudrate,
                    )
            except Exception as exc:
                with self._stop_epoch_lock:
                    cancelled = self._stop_epoch != replacement_generation
                with self._lock:
                    if not cancelled and self._controller_state not in {
                        ControllerState.RECONNECT_REQUIRED,
                        ControllerState.FAULTED,
                        ControllerState.DISCONNECTED,
                        ControllerState.SHUTTING_DOWN,
                    }:
                        self._set_controller_state_locked(
                            ControllerState.RECONNECT_REQUIRED,
                            failure=exc,
                            failure_code=_FAILURE_RECONNECT_REQUIRED,
                        )
                raise
            with self._lock:
                self._invalidate_coordinate_reference()
                self._clear_arm_authorization()
                self._job_laser_authorized = False
                self._last_replacement_request_epoch = requested_generation
                self._last_replacement_session_generation = (
                    None if self._session is None else self._session.generation
                )
            return result

    def arm(
        self,
        phrase: str,
        *,
        program_digest: str | None = None,
        _expected_stop_epoch: int | None = None,
        _expected_authorization_epoch: int | None = None,
    ) -> float:
        # Arming participates in controller-operation ownership even though it
        # does not write to the transport. This keeps a jog or Home / park from
        # passing its unarmed gate and then becoming armed mid-motion.
        requested_stop_epoch = (
            self._operation_stop_epoch()
            if _expected_stop_epoch is None
            else _expected_stop_epoch
        )
        with self._stop_epoch_lock:
            if self._stop_epoch != requested_stop_epoch:
                raise MachineError("Arming was cancelled by software STOP")
            requested_authorization_epoch = (
                self._authorization_epoch
                if _expected_authorization_epoch is None
                else _expected_authorization_epoch
            )
            if self._authorization_epoch != requested_authorization_epoch:
                raise MachineError("Arming was cancelled by disarm")
            # Preserve the request-time one-use semantics while waiting for a
            # controller operation to finish.
            self._clear_arm_authorization()
        with self._command_lock:
            if self._laser_focus.requires_clearance:
                raise SafetyError("Return Z to focus clearance before arming; taught focus is setup-only")
            return self._arm_locked(
                phrase,
                program_digest=program_digest,
                _expected_stop_epoch=requested_stop_epoch,
                _expected_authorization_epoch=requested_authorization_epoch,
            )

    def _arm_locked(
        self,
        phrase: str,
        *,
        program_digest: str | None,
        _expected_stop_epoch: int | None,
        _expected_authorization_epoch: int | None,
    ) -> float:
        # Every attempt consumes an earlier grant, even when this attempt is
        # malformed or rejected. A temporary grant must not survive for replay.
        requested_stop_epoch = (
            self._operation_stop_epoch()
            if _expected_stop_epoch is None
            else _expected_stop_epoch
        )
        with self._stop_epoch_lock:
            arm_stop_epoch = requested_stop_epoch
            if self._stop_epoch != arm_stop_epoch:
                raise MachineError("Arming was cancelled by software STOP")
            arm_authorization_epoch = (
                self._authorization_epoch
                if _expected_authorization_epoch is None
                else _expected_authorization_epoch
            )
            if self._authorization_epoch != arm_authorization_epoch:
                raise MachineError("Arming was cancelled by disarm")
            self._clear_arm_authorization()
        self._require_safety_configuration()
        if self.laser_lockout:
            raise SafetyError("Laser output is locked out for this process")
        if phrase.strip() != self.ARM_PHRASE:
            raise SafetyError("Arming phrase did not match")
        controller_session = self._require_session()
        if self.settings.backend == "serial" and (
            not self._coordinate_reference_ready
            or self._coordinate_reference_session_generation
            != controller_session.generation
            or self._controller_state is not ControllerState.READY_MOTION
        ):
            raise SafetyError(
                "Home / park must complete after this controller connection or reset "
                "before laser control can be armed"
            )
        if self._job.running:
            raise MachineError("Cannot change arming state while a job is running")
        timeout = float(self.laser_settings.arm_timeout_seconds)
        with self._stop_epoch_lock:
            if self._stop_epoch != arm_stop_epoch:
                raise MachineError("Arming was cancelled by software STOP")
            if self._authorization_epoch != arm_authorization_epoch:
                raise MachineError("Arming was cancelled by disarm")
            if self._controller_reconnect_required:
                raise MachineError(
                    "Controller command state is untrusted after software STOP; "
                    "disconnect and reconnect before arming"
                )
            with (
                controller_session.receiver.authority()
                if controller_session.receiver is not None
                else nullcontext()
            ):
                self._armed_until = time.time() + timeout
                self._armed_until_monotonic = time.monotonic() + timeout
                self._armed_program_digest = program_digest
        self._append_log("INFO", "laser control armed temporarily")
        return self._armed_until

    def arm_program(
        self, phrase: str, program: ValidatedProgram, *,
        _expected_authorization_epoch: int | None = None,
    ) -> float:
        arm_stop_epoch = self._operation_stop_epoch()
        with self._stop_epoch_lock:
            if self._stop_epoch != arm_stop_epoch:
                raise MachineError("Arming was cancelled by software STOP")
            arm_authorization_epoch = (
                self._authorization_epoch
                if _expected_authorization_epoch is None
                else _expected_authorization_epoch
            )
            if self._authorization_epoch != arm_authorization_epoch:
                raise MachineError("Arming was cancelled by disarm")
            self._clear_arm_authorization()
        # Full program validation may be expensive. Keep command ownership free
        # so disarm can issue M5 and cancel this attempt while it is validating.
        self._require_current_safety_profile(program)
        with self._command_lock:
            self._require_current_material_surface(program)
            return self.arm(
                phrase,
                program_digest=program.digest,
                _expected_stop_epoch=arm_stop_epoch,
                _expected_authorization_epoch=arm_authorization_epoch,
            )

    def disarm(self) -> None:
        # Authorization has its own generation so disarm can defeat an arm
        # currently being validated without cancelling unrelated laser-off motion.
        with self._stop_epoch_lock:
            self._authorization_epoch += 1
            self._clear_arm_authorization()
            self._job_laser_authorized = False
        if self._z_probe_active or self._focus_operation_active:
            self.request_stop(_recover=False)
            return
        if self._job.running:
            self.stop_job(emergency=False)
            return
        if self._transport is None:
            self._best_effort_secondary_off(context="disarm without primary connection")
            return
        # No powered job is active, so wait for command ownership. A trusted
        # stream consumes the M5 acknowledgement; an already-untrusted stream
        # receives a fresh best-effort M5 and remains reconnect-only.
        with self._command_lock:
            if self._job.running:
                self.stop_job(emergency=False)
                return
            transport = self._transport
            if transport is None:
                return
            if self._controller_reconnect_required:
                self._best_effort_fail_off(
                    transport,
                    context="disarm on untrusted connection",
                )
                self._best_effort_secondary_off(
                    context="disarm on untrusted connection"
                )
                return
            controller_session = self._require_session()
            transport = controller_session.transport
            fail_off_error: Exception | None = None
            for command in ("M5", *self._air_assist_off_commands):
                try:
                    self._send_command_locked(
                        command,
                        timeout=_PHOTO_COMMAND_ACK_TIMEOUT_SECONDS,
                        _internal_air_assist_off=(command != "M5"),
                    )
                except Exception as exc:
                    fail_off_error = fail_off_error or exc
                    self._append_log(
                        "ERROR",
                        f"Disarm command {command!r} failed: {exc}",
                    )
            if fail_off_error is not None:
                self._mark_controller_command_state_untrusted(
                    controller_session,
                    reason=f"Disarm fail-off became ambiguous: {fail_off_error}",
                )
            self._best_effort_secondary_off(context="disarm cleanup")

    def _require_session(self) -> ControllerSession:
        with self._lock:
            session = self._adopt_legacy_test_session_locked()
            if self._controller_reconnect_required:
                raise MachineError(
                    "Controller command state is untrusted after STOP or an uncertain "
                    "controller exchange; reconnect before issuing more commands"
                )
            if (
                session is None
                or self._controller_state not in CONNECTED_CONTROLLER_STATES
            ):
                raise MachineError("Controller is not connected")
            self._raise_session_failure(session)
            return session

    def _require_connection(self) -> MachineTransport:
        return self._require_session().transport

    @staticmethod
    def _codes(words: list[Any], letter: str) -> set[int]:
        output: set[int] = set()
        for word in words:
            if word.letter != letter:
                continue
            rounded = round(word.value)
            if abs(word.value - rounded) < 1e-9:
                output.add(int(rounded))
        return output

    def _check_line_safety(
        self,
        line: str,
        *,
        job_execution: bool = False,
        preflight: bool = False,
    ) -> None:
        line_commands = (
            self._active_job_air_assist_commands
            if (
                job_execution
                and not preflight
                and self._active_job_air_assist_commands is not None
            )
            else self._resolved_air_assist_commands()
        )
        air_assist_kind = self._air_assist_command_kind(
            line,
            commands=line_commands,
        )
        if (
            air_assist_kind is not None
            and line_commands is not None
            and line_commands.target is AirAssistTarget.PI_SECONDARY
        ):
            self._require_safety_configuration()
            laser_authorized = preflight or self.armed or (
                job_execution and self._job_laser_authorized
            )
            if air_assist_kind == "on" and not laser_authorized:
                raise SafetyError(
                    "Air-assist enable is allowed only inside an authorized powered job"
                )
            if not (preflight or job_execution):
                raise SafetyError(
                    "Air-assist commands are allowed only in streamed jobs"
                )
            if (
                self.settings.backend == "serial"
                and self.hardware_enabled is not True
            ):
                raise SafetyError("Hardware control is not enabled for this process")
            return
        cleaned = strip_comment(line)
        if not cleaned:
            return
        words = parse_words(cleaned)
        m_codes = self._codes(words, "M")
        g_codes = self._codes(words, "G")
        air_assist_kind = self._air_assist_command_kind(
            cleaned,
            commands=line_commands,
        )
        powers = (
            []
            if air_assist_kind is not None
            else [word.value for word in words if word.letter == "S"]
        )
        requests_laser = bool(m_codes.intersection({3, 4}) or any(value > 0 for value in powers))
        requests_air_assist = air_assist_kind is not None
        is_homing = cleaned.upper() == "$H" or 28 in g_codes
        requests_motion = contains_motion(cleaned) or is_homing
        if requests_laser or requests_motion or requests_air_assist:
            self._require_safety_configuration()
        if g_codes in ({0}, {1}):
            feeds = [word.value for word in words if word.letter == "F"]
            if len(feeds) != 1 or not math.isfinite(feeds[0]) or feeds[0] <= 0:
                raise SafetyError("Every G0/G1 line must include one positive finite F feed rate")
            maximum_feed = (
                self.settings.max_travel_feed_mm_min
                if g_codes == {0}
                else self.settings.max_work_feed_mm_min
            )
            if feeds[0] > maximum_feed:
                motion = "travel" if g_codes == {0} else "work"
                raise SafetyError(
                    f"{motion.capitalize()} feed F{feeds[0]:g} exceeds the "
                    f"configured {motion} ceiling of {maximum_feed:g} mm/min"
                )
        # Static program preflight must be possible before homing and temporary
        # arming. Runtime command paths still require live authorization.
        laser_authorized = preflight or self.armed or (
            job_execution and self._job_laser_authorized
        )
        if requests_laser and not laser_authorized:
            raise SafetyError("Laser-enable or positive-power command blocked because control is not armed")
        if air_assist_kind == "on" and not laser_authorized:
            raise SafetyError(
                "Air-assist enable is allowed only inside an authorized powered job"
            )
        if requests_air_assist and not (preflight or job_execution):
            raise SafetyError("Air-assist commands are allowed only in streamed jobs")
        if requests_motion and self.settings.allow_motion is not True:
            raise SafetyError("Motion commands are disabled in machine.allow_motion")
        if (
            (requests_laser or requests_motion or requests_air_assist)
            and self.settings.backend == "serial"
            and self.hardware_enabled is not True
        ):
            raise SafetyError("Hardware control is not enabled for this process")

    def _validate_manual_command(self, line: str) -> str:
        cleaned = strip_comment(line).upper()
        if not cleaned:
            raise MachineError("Controller command is empty")
        if cleaned in _QUERY_COMMANDS or cleaned == "M5":
            return cleaned
        raise SafetyError(
            "Manual commands are limited to read-only identity/status queries and M5. "
            "Use the guarded photography-position action or a validated generated job for motion."
        )

    def send_command(
        self,
        line: str,
        timeout: float | None = None,
        *,
        _internal_motion: bool = False,
        _expected_stop_epoch: int | None = None,
        _write_guard=None,
    ) -> list[str]:
        expected_stop_epoch = (
            self._operation_stop_epoch()
            if _expected_stop_epoch is None
            else _expected_stop_epoch
        )
        with self._command_lock:
            return self._send_command_locked(
                line,
                timeout=timeout,
                _internal_motion=_internal_motion,
                _expected_stop_epoch=expected_stop_epoch,
                _write_guard=_write_guard,
            )

    def _send_command_locked(
        self,
        line: str,
        timeout: float | None = None,
        *,
        _internal_motion: bool = False,
        _internal_air_assist_off: bool = False,
        _expected_stop_epoch: int | None = None,
        _terminal_error_consumed: bool = False,
        _write_guard=None,
    ) -> list[str]:
        if len(line) > 256:
            raise MachineError("Single controller command exceeds 256 characters")
        if self._job.running:
            raise MachineError("Manual commands are disabled while a job is running")
        if _internal_air_assist_off:
            cleaned = " ".join(strip_comment(line).upper().split())
            trusted_off_commands = {
                *self._active_job_air_assist_off_commands,
                *self._air_assist_off_commands,
            }
            if cleaned not in trusted_off_commands:
                raise SafetyError(
                    "Internal air-off command does not match a trusted configured mapping"
                )
        else:
            cleaned = (
                strip_comment(line).upper()
                if _internal_motion
                else self._validate_manual_command(line)
            )
        if not cleaned:
            raise MachineError("Controller command is empty")
        session: ControllerSession
        sequence: int
        write_error: Exception | None = None
        with self._transport_write_lock:
            if _expected_stop_epoch is not None:
                with self._stop_epoch_lock:
                    if self._stop_epoch != _expected_stop_epoch:
                        raise MachineError("Operation was cancelled by software STOP")
            if not _internal_air_assist_off:
                self._check_line_safety(cleaned)
            session = self._require_session()
            transaction_started = time.monotonic()
            sequence = session.diagnostics.next_command(cleaned)
            def write_command():
                with _write_guard() if _write_guard is not None else nullcontext():
                    session.transport.write_line(cleaned)
            try:
                self._begin_session_transaction(
                    session, sequence, write_command,
                )
                self._append_log("TX", cleaned)
            except Exception as exc:
                write_error = exc
        if write_error is not None:
            # Retire partial writes after releasing the physical-write lock,
            # so bounded M5/close cleanup can acquire it immediately.
            self._mark_controller_command_state_untrusted(
                session,
                reason=f"Command {cleaned!r} write failed: {write_error}",
                failure_code=_FAILURE_SESSION_QUARANTINED,
                failed_command=cleaned,
            )
            raise MachineError(
                f"Command {cleaned!r} failed while writing: {write_error}"
            ) from write_error
        acknowledgement_timeout = timeout or self.settings.read_timeout
        try:
            responses = self._wait_for_ack(
                acknowledgement_timeout,
                expected_stop_epoch=_expected_stop_epoch,
                terminal_error_consumed=_terminal_error_consumed,
                session=session,
                command_sequence=sequence,
                transaction_started_at=transaction_started,
                response_guard=_write_guard,
            )
            LOGGER.info(
                "primary controller transaction generation=%d endpoint=%s protocol=%s "
                "sequence=%d command=%r duration_seconds=%.6f terminal=%s",
                session.generation,
                session.resolved_endpoint,
                session.dialect.id,
                sequence,
                cleaned,
                max(0.0, time.monotonic() - transaction_started),
                CommandResponseKind.ACKNOWLEDGEMENT.value,
            )
            return responses
        except Exception as exc:
            if not isinstance(exc, _ControllerCommandRejected):
                # A timeout, read failure, cancellation, or disconnect leaves
                # the command/response position unknowable. An explicit
                # controller error/alarm is different: that terminal response
                # has been consumed and callers may apply a documented fallback.
                detail = str(exc)
                if "restarted" in detail:
                    failure_code = _FAILURE_SESSION_QUARANTINED
                elif "malformed" in detail:
                    failure_code = _FAILURE_SESSION_QUARANTINED
                elif "did not acknowledge" in detail:
                    failure_code = _FAILURE_COMMAND_TIMEOUT
                elif "read failed" in detail:
                    failure_code = _FAILURE_SESSION_QUARANTINED
                else:
                    failure_code = _FAILURE_SESSION_QUARANTINED
                self._mark_controller_command_state_untrusted(
                    session,
                    reason=f"Command {cleaned!r} response became ambiguous: {exc}",
                    failure_code=failure_code,
                    failed_command=cleaned,
                )
            if isinstance(exc, _ControllerCommandRejected) and _terminal_error_consumed:
                raise
            raise MachineError(f"Command {cleaned!r} failed: {exc}") from exc

    def _wait_for_ack(
        self,
        timeout: float,
        *,
        expected_stop_epoch: int | None = None,
        terminal_error_consumed: bool = False,
        session: ControllerSession | None = None,
        command_sequence: int | None = None,
        transaction_started_at: float | None = None,
        require_active_session: bool = True,
        response_guard=None,
    ) -> list[str]:
        # Candidate synchronization is owned by its STOP epoch, never by an old
        # job context that may still be unwinding on another thread.
        job_stop = (
            self._current_job_stop_event() if require_active_session else None
        )
        if session is None:
            context = self._current_job_run_context()
            session = context.session if context is not None else self._require_session()
            pending = getattr(self._job_context, "pending_transaction", None)
            if (
                command_sequence is None
                and isinstance(pending, tuple)
                and len(pending) == 3
                and self._same_controller_session(pending[0], session)
            ):
                command_sequence = pending[1]
                transaction_started_at = pending[2]

        def clear_pending_transaction() -> None:
            pending = getattr(self._job_context, "pending_transaction", None)
            if (
                isinstance(pending, tuple)
                and len(pending) == 3
                and self._same_controller_session(pending[0], session)
                and (command_sequence is None or pending[1] == command_sequence)
            ):
                self._job_context.pending_transaction = None

        try:
            self._raise_session_failure(session)
            if self._job.running and job_stop is not None and job_stop.is_set():
                raise MachineError("Job stopped")
            if require_active_session:
                with self._lock:
                    if not self._same_controller_session(self._session, session):
                        if job_stop is not None and job_stop.is_set():
                            raise MachineError("Job stopped") from None
                        raise MachineError("Controller session was superseded")
            clock = self._job_ack_clock if job_stop is not None else time.monotonic
            deadline = clock() + timeout
            responses: list[str] = []
            while clock() < deadline:
                job_context = self._current_job_run_context() if job_stop is not None else None
                if job_context is not None:
                    self._job_pause_checkpoint(job_context)
                # Focus XY completion can legitimately outlast an ordinary ACK.
                # Recheck its network/Ender/deadline guard between bounded reads;
                # never retain either guard lock while waiting for serial input.
                with response_guard() if response_guard is not None else nullcontext():
                    pass
                self._raise_session_failure(session)
                if expected_stop_epoch is not None:
                    with self._stop_epoch_lock:
                        if self._stop_epoch != expected_stop_epoch:
                            raise MachineError("Operation was cancelled by software STOP")
                if self._job.running and job_stop is not None and job_stop.is_set():
                    raise MachineError("Job stopped")
                try:
                    response = self._read_session_line(session,
                        timeout=min(0.2, max(0.0, deadline - clock()))
                    )
                except Exception as exc:
                    self._raise_session_failure(session)
                    if expected_stop_epoch is not None:
                        with self._stop_epoch_lock:
                            if self._stop_epoch != expected_stop_epoch:
                                raise MachineError("Operation was cancelled by software STOP") from exc
                    raise MachineError(f"Controller read failed: {exc}") from exc
                with response_guard() if response_guard is not None else nullcontext():
                    pass
                if not response:
                    continue
                self._raise_session_failure(session)
                if self._job.running and job_stop is not None and job_stop.is_set():
                    raise MachineError("Job stopped")
                if expected_stop_epoch is not None:
                    with self._stop_epoch_lock:
                        if self._stop_epoch != expected_stop_epoch:
                            raise MachineError("Operation was cancelled by software STOP")
                response_kind = self._classify_and_record_rx(
                    session, command_sequence, response
                )
                if response_kind is CommandResponseKind.FIRMWARE_DIAGNOSTIC:
                    continue
                if response_kind is CommandResponseKind.REALTIME_STATUS:
                    # Asynchronous telemetry belongs to neither command payload
                    # nor its terminal acknowledgement.
                    continue
                if response_kind is CommandResponseKind.ACKNOWLEDGEMENT:
                    responses.append(response)
                    self._reject_queued_unowned_responses(
                        session,
                        command_sequence=command_sequence,
                        transaction_deadline=time.monotonic() + max(0, deadline - clock()),
                    )
                    if command_sequence is not None:
                        session.diagnostics.record_success(
                            command_sequence,
                            started_monotonic=(
                                time.monotonic()
                                if transaction_started_at is None
                                else transaction_started_at
                            ),
                            terminal_classification=response_kind.value,
                        )
                    return responses
                if response_kind in {
                    CommandResponseKind.ERROR,
                    CommandResponseKind.ALARM,
                }:
                    self._reject_queued_unowned_responses(
                        session,
                        command_sequence=command_sequence,
                        transaction_deadline=time.monotonic() + max(0, deadline - clock()),
                    )
                    raise _ControllerCommandRejected(response)
                if response_kind is CommandResponseKind.STARTUP:
                    raise MachineError(
                        "Controller restarted during an in-flight command transaction"
                    )
                if response_kind is CommandResponseKind.MALFORMED:
                    if (
                        terminal_error_consumed
                        and re.fullmatch(r"error:[\x20-\x7e]{1,128}", response, re.IGNORECASE)
                    ):
                        self._reject_queued_unowned_responses(
                            session,
                            command_sequence=command_sequence,
                            transaction_deadline=time.monotonic() + max(0, deadline - clock()),
                        )
                        raise _ControllerCommandRejected(response)
                    raise MachineError(
                        f"Controller returned a malformed response frame: {response!r}"
                    )
                responses.append(response)
            self._record_ack_timeout_evidence(session, command_sequence, timeout)
            raise MachineError(
                f"Controller did not acknowledge command within {timeout:g} seconds"
            )
        finally:
            clear_pending_transaction()
            self._end_session_transaction(session, command_sequence)

    def _record_ack_timeout_evidence(
        self, session: ControllerSession, sequence: int | None, timeout: float,
        *, command: str | None = None,
    ) -> None:
        # Observe the exact failed generation BEFORE end()/quarantine/close.
        # This sends no query, consumes no input, and grants no authority.
        try:
            diagnostics = session.diagnostics.snapshot()
            evidence: dict[str, Any] = {
                "schema": 1, "observed_at": time.time(),
                "observed_monotonic": time.monotonic(),
                "generation": session.generation,
                "endpoint": session.resolved_endpoint,
                "protocol": session.dialect.id,
                "sequence": sequence,
                "command": diagnostics["last_tx_command"] if command is None else command,
                "timeout_seconds": timeout,
                "last_success": diagnostics["last_successful_transaction"],
                "transcript": diagnostics["transcript"][-8:],
                "waiter": thread_snapshot(threading.current_thread()),
            }
            context = self._current_job_run_context()
            if context is not None and self._same_controller_session(context.session, session):
                evidence["job"] = {
                    "phase": context.status.phase,
                    "completed_lines": context.status.completed_lines,
                    "total_lines": context.status.total_lines,
                }
            for label, owner in (("serial", session.transport), ("receiver", session.receiver)):
                snapshot = getattr(owner, "diagnostic_snapshot", None)
                if callable(snapshot):
                    try:
                        evidence[label] = snapshot()
                    except Exception as exc:
                        evidence[label] = {"snapshot_error": type(exc).__name__}
            if session.diagnostics.record_ack_timeout(evidence):
                LOGGER.warning(
                    "primary controller ACK timeout evidence=%s",
                    json.dumps(evidence, separators=(",", ":"), ensure_ascii=True),
                )
        except Exception:
            # An observational failure must never replace the initiating timeout.
            LOGGER.warning("Could not collect controller ACK timeout evidence", exc_info=True)

    def _reject_queued_unowned_responses(
        self,
        session: ControllerSession,
        *,
        command_sequence: int | None,
        transaction_deadline: float,
        allow_one_acknowledgement: bool = False,
    ) -> list[str]:
        """Require a short quiet boundary after a terminal line response.

        GRBL has no request identifiers. Once one terminal response has completed
        a transaction, a later terminal or payload line has no safe owner and must
        never be retained to acknowledge the next command. The bounded quiet
        interval also covers reader-thread scheduling immediately after ``ok``.
        Realtime status remains asynchronous telemetry and may be diverted safely,
        but it restarts the quiet interval.
        """

        consumed_owned: list[str] = []
        quiet_started = time.monotonic()
        while True:
            now = time.monotonic()
            quiet_remaining = _POST_TERMINAL_QUIET_SECONDS - (now - quiet_started)
            transaction_remaining = transaction_deadline - now
            if quiet_remaining <= 0.0:
                return consumed_owned
            if transaction_remaining <= 0.0:
                raise MachineError(
                    "Controller transaction ended without a quiet post-terminal boundary"
                )
            try:
                response = self._read_session_line(session,
                    timeout=min(quiet_remaining, transaction_remaining)
                )
            except Exception as exc:
                raise MachineError(
                    f"Controller read failed while checking transaction boundary: {exc}"
                ) from exc
            if not response:
                continue
            response_kind = self._classify_and_record_rx(
                session, command_sequence, response
            )
            if response_kind is CommandResponseKind.FIRMWARE_DIAGNOSTIC:
                continue
            if response_kind is CommandResponseKind.REALTIME_STATUS:
                quiet_started = time.monotonic()
                continue
            if (
                allow_one_acknowledgement
                and response_kind is CommandResponseKind.ACKNOWLEDGEMENT
            ):
                allow_one_acknowledgement = False
                consumed_owned.append(response)
                quiet_started = time.monotonic()
                continue
            raise MachineError(
                "Controller returned an unowned response after the terminal "
                f"acknowledgement: {response!r} ({response_kind.value})"
            )

    def query_identity(self) -> list[str]:
        # Preserve the pre-connection failure path: unresolved ``auto`` uses
        # M115 and then fails through the ordinary connection gate.
        dialect = self._dialect or MARLIN_DIALECT
        return self.send_command(dialect.identity_query_command, timeout=3.0)

    @staticmethod
    def _reported_grbl_step_idle_delay(responses: list[str]) -> int | None:
        return parse_grbl_step_idle_delay(responses)

    @staticmethod
    def _is_exact_grbl_locked_error(error: BaseException) -> bool:
        """Return whether a consumed terminal response was exactly GRBL error:9."""

        current: BaseException | None = error
        while current is not None:
            if isinstance(current, _ControllerCommandRejected):
                return is_exact_grbl_locked_error_response(str(current))
            current = current.__cause__
        return False

    def _laser_off_with_pre_home_grbl_unlock(
        self,
        execute: Callable[[str], list[str]],
        *,
        context: str,
        dialect: ControllerDialect | None = None,
    ) -> None:
        """Require M5, narrowly unlocking an exact GRBL pre-home alarm lock."""

        try:
            execute(GRBL_DIALECT.laser_off_command)
        except MachineError as exc:
            if not (
                (self._dialect if dialect is None else dialect) is GRBL_DIALECT
                and self.settings.home_before_photo
                and self._is_exact_grbl_locked_error(exc)
            ):
                raise
            self._append_log(
                "INFO",
                f"M5 was blocked by the GRBL alarm lock during {context}; "
                "unlocking before mandatory Home / park",
            )
            session = GRBL_DIALECT.grbl_session
            assert session is not None
            execute(session.unlock_command)
            execute(GRBL_DIALECT.laser_off_command)

    def _normalize_and_release_grbl_after_connect(
        self,
        *,
        session: ControllerSession | None = None,
        expected_stop_epoch: int | None = None,
    ) -> None:
        """Normalize a newly connected controller without resetting it."""

        policy = GRBL_DIALECT.grbl_session
        assert policy is not None
        timeout = _PHOTO_COMMAND_ACK_TIMEOUT_SECONDS
        normal = int(self.settings.grbl_step_idle_delay_ms)

        def execute(command: str) -> list[str]:
            if session is not None:
                if expected_stop_epoch is None:
                    raise MachineError("Candidate normalization requires a STOP epoch")
                try:
                    return self._send_candidate_command(
                        session,
                        command,
                        timeout=timeout,
                        expected_stop_epoch=expected_stop_epoch,
                    )
                except _ControllerCommandRejected as exc:
                    raise MachineError(
                        f"Command {command!r} was rejected by the controller: {exc}"
                    ) from exc
            return self.send_command(command, timeout=timeout, _internal_motion=True)

        # Establish an acknowledged laser-off state before inspecting or
        # changing settings. The only fallback remains the exact GRBL error:9
        # path guarded by mandatory Home / park configuration.
        self._laser_off_with_pre_home_grbl_unlock(
            execute,
            context="connection normalization",
            dialect=GRBL_DIALECT if session is not None else None,
        )
        responses = execute(policy.settings_query_command)
        if session is not None:
            identity = session.diagnostics.snapshot()["firmware_identity"]
            versions = [line for line in identity if line.startswith("[VER:")]
            # The established GRBL handshake permits an omitted optional $I
            # payload (including the installed controller). Require observed
            # laser mode, reject contradictory versions, and confirm Door:0
            # before allowing any resume. Never change $32 to enable Pause.
            if ([line.strip() for line in responses if line.strip().startswith("$32=")] == ["$32=1"]
                    and all(re.match(r"\[VER:1\.1[a-z][.:]", line) for line in versions)):
                self._pause_session_generation = session.generation
        current = self._reported_grbl_step_idle_delay(responses)
        if current is None:
            raise MachineError("GRBL $$ did not report the $1 step-idle delay")
        # An ordinary connection has not moved the machine, so it does not need
        # the $SLP/soft-reset fallback used after a held capture or powered job.
        if current == policy.held_step_idle_delay_ms:
            execute(policy.format_step_idle_delay(normal))
            verification = execute(policy.settings_query_command)
            if self._reported_grbl_step_idle_delay(verification) != normal:
                raise MachineError(
                    "GRBL did not verify the configured finite $1 step-idle delay"
                )
        self._invalidate_coordinate_reference()
        if current == policy.held_step_idle_delay_ms:
            self._append_log(
                "INFO",
                f"Recovered stale camera motor hold at connection; restored $1={normal}",
            )

    def _release_grbl_motors(
        self,
        *,
        restore_idle_delay: int | None,
        job_execution: bool,
        context: str,
    ) -> None:
        """Restore scoped hold state and explicitly release GRBL motors."""

        session = GRBL_DIALECT.grbl_session
        assert session is not None
        timeout = _PHOTO_COMMAND_ACK_TIMEOUT_SECONDS
        failures: list[str] = []

        def execute(command: str) -> list[str]:
            if job_execution:
                return self._execute_running_job_command(command, timeout=timeout)
            return self.send_command(
                command,
                timeout=timeout,
                _internal_motion=True,
            )

        try:
            execute(GRBL_DIALECT.laser_off_command)
        except Exception as exc:
            failures.append(f"M5 failed: {exc}")

        if restore_idle_delay is not None:
            try:
                execute(session.format_step_idle_delay(restore_idle_delay))
            except Exception as exc:
                failures.append(f"idle-delay restore failed: {exc}")

        try:
            # Standard GRBL releases stepper enable after the finite $1 delay.
            # $MD is unsupported by some firmware, and $SLP sleeps the controller
            # rather than merely releasing its motors.
            self._append_log(
                "INFO",
                f"{context}: motors release through finite GRBL $1 step-idle delay",
            )
        finally:
            self._invalidate_coordinate_reference()
            if not job_execution:
                with self._lock:
                    if (
                        self._session is not None
                        and self._controller_state is ControllerState.READY_MOTION
                    ):
                        self._set_controller_state_locked(
                            ControllerState.READY_HOME_REQUIRED,
                            session=self._session,
                        )

        if failures:
            raise MachineError(f"{context} cleanup incomplete: {'; '.join(failures)}")

    def _ensure_grbl_steppers_held(
        self,
        execute: Callable[[str], list[str]],
        *,
        context: str,
    ) -> None:
        """Verify GRBL's supported indefinite stepper hold before trusting position."""

        session = GRBL_DIALECT.grbl_session
        assert session is not None
        responses = execute(session.settings_query_command)
        current = self._reported_grbl_step_idle_delay(responses)
        if current is None:
            raise MachineError(
                f"{context}: GRBL did not report the $1 step-idle delay"
            )
        held = session.held_step_idle_delay_ms
        if current != held:
            execute(session.format_step_idle_delay(held))
            verification = execute(session.settings_query_command)
            if self._reported_grbl_step_idle_delay(verification) != held:
                raise MachineError(
                    f"{context}: GRBL did not verify the held-stepper $1={held} policy"
                )
        self._pause_hold_session_generation = self._controller_session_generation
        self._append_log("INFO", f"{context}: GRBL steppers held with $1={held}")

    @contextmanager
    def temporary_stepper_hold(self):
        """Keep GRBL steppers energized only for a scoped camera operation."""

        with self._command_lock:
            with self._temporary_stepper_hold_locked():
                yield

    @contextmanager
    def _temporary_stepper_hold_locked(self):
        """Implement a camera hold while the caller owns controller replies."""

        self._require_safety_configuration()
        if self.settings.backend != "serial" or self._dialect is not GRBL_DIALECT:
            yield
            return
        controller_session = self._require_session()
        session = GRBL_DIALECT.grbl_session
        assert session is not None
        responses = self.send_command(
            session.settings_query_command,
            timeout=max(6.0, self.settings.read_timeout),
        )
        original = self._reported_grbl_step_idle_delay(responses)
        if original is None:
            raise MachineError("GRBL did not report $1, so temporary stepper holding was not started")
        restore_delay = (
            int(self.settings.grbl_step_idle_delay_ms)
            if original == session.held_step_idle_delay_ms
            else original
        )
        operation_error: BaseException | None = None
        try:
            if original != session.held_step_idle_delay_ms:
                self.send_command(
                    session.format_step_idle_delay(session.held_step_idle_delay_ms),
                    timeout=max(6.0, self.settings.read_timeout),
                    _internal_motion=True,
                )
                self._append_log("INFO", f"Temporary camera hold enabled; saved $1={original}")
            yield
        except BaseException as exc:
            operation_error = exc
            raise
        finally:
            with self._lock:
                same_session = self._same_controller_session(
                    self._session,
                    controller_session,
                )
            if same_session:
                try:
                    self._release_grbl_motors(
                        restore_idle_delay=restore_delay,
                        job_execution=False,
                        context="temporary camera hold",
                    )
                except Exception as cleanup_error:
                    self._append_log(
                        "ERROR",
                        f"Temporary camera motor-release cleanup failed: {cleanup_error}",
                    )
                    if operation_error is None:
                        raise
                    _add_exception_note(
                        operation_error,
                        f"Temporary camera motor-release cleanup also failed: {cleanup_error}"
                    )
                else:
                    self._append_log(
                        "INFO",
                        f"Temporary camera hold released; restored $1={restore_delay}",
                    )

    def _wait_for_motion_complete(
        self,
        timeout: float = 120.0,
        *,
        expected_stop_epoch: int | None = None,
    ) -> list[str]:
        """Wait behind all previously accepted planner motion.

        GRBL's short positive ``G4`` dwell enters the planner synchronization
        path after preceding motion. This is more portable across GRBL-derived controllers than
        requiring a particular realtime ``?`` status-report shape. Marlin has
        a dedicated synchronization command.
        """

        command = self._require_resolved_dialect().motion_barrier_command
        return self.send_command(
            command,
            timeout=timeout,
            _internal_motion=True,
            _expected_stop_epoch=expected_stop_epoch,
        )

    def _execute_grbl_homing_exchange(
        self,
        *,
        timeout: float,
        write_homing_command: Callable[[], None],
        is_cancelled: Callable[[], bool],
        cancellation_message: str,
        session: ControllerSession | None = None,
    ) -> list[str]:
        """Complete a written ``$H`` with one shared GRBL acceptance policy.

        A normal terminal acknowledgement remains authoritative.  Otherwise,
        fallback success requires a controller-reported active homing state
        followed by Idle.  Idle alone is deliberately ambiguous.
        """

        if is_cancelled():
            raise MachineError(cancellation_message)
        homing = GRBL_DIALECT.homing
        assert homing.realtime_status_query is not None
        if session is None:
            session = self._require_session()
        transport = session.transport
        responses: list[str] = []
        saw_active_homing = False
        deadline = time.monotonic() + timeout
        transaction_started = time.monotonic()
        sequence = session.diagnostics.next_command(GRBL_DIALECT.homing.command)
        next_status_query = (
            time.monotonic() + _GRBL_HOMING_STATUS_QUERY_INTERVAL_SECONDS
        )

        try:
            self._begin_session_transaction(session, sequence, write_homing_command)
            while time.monotonic() < deadline:
                self._raise_session_failure(session)
                if is_cancelled():
                    raise MachineError(cancellation_message)
                now = time.monotonic()
                if now >= next_status_query:
                    transport.write_raw(homing.realtime_status_query)
                    self._append_log("TX", "?")
                    next_status_query = (
                        now + _GRBL_HOMING_STATUS_QUERY_INTERVAL_SECONDS
                    )
                line = self._read_session_line(session,
                    timeout=min(0.1, max(0.0, deadline - time.monotonic()))
                )
                if not line:
                    continue
                self._raise_session_failure(session)
                if is_cancelled():
                    raise MachineError(cancellation_message)
                response_kind = GRBL_DIALECT.classify_homing_response(line)
                if response_kind is HomingResponseKind.FIRMWARE_DIAGNOSTIC:
                    self._classify_and_record_rx(session, sequence, line)
                    continue
                responses.append(line)
                self._append_log("RX", line)
                session.diagnostics.record_rx(sequence, line)
                if response_kind is HomingResponseKind.ACKNOWLEDGEMENT:
                    self._reject_queued_unowned_responses(
                        session,
                        command_sequence=sequence,
                        transaction_deadline=deadline,
                    )
                    session.diagnostics.record_success(
                        sequence,
                        started_monotonic=transaction_started,
                        terminal_classification=response_kind.value,
                    )
                    LOGGER.info(
                        "primary controller homing transaction generation=%d "
                        "endpoint=%s protocol=%s sequence=%d command='$H' "
                        "duration_seconds=%.6f terminal=%s",
                        session.generation,
                        session.resolved_endpoint,
                        session.dialect.id,
                        sequence,
                        max(0.0, time.monotonic() - transaction_started),
                        response_kind.value,
                    )
                    return responses
                if response_kind is HomingResponseKind.REJECTION:
                    raise _ControllerCommandRejected(line)
                if response_kind is HomingResponseKind.STARTUP:
                    raise MachineError(
                        "Controller restarted during the in-flight GRBL homing exchange"
                    )
                if response_kind is HomingResponseKind.MALFORMED:
                    raise MachineError(
                        f"Controller returned a malformed GRBL homing frame: {line!r}"
                    )
                if response_kind is HomingResponseKind.ACTIVE:
                    saw_active_homing = True
                elif (
                    response_kind is HomingResponseKind.IDLE
                    and saw_active_homing
                    and homing.accepts_active_to_idle_without_ack
                ):
                    responses.extend(
                        self._reject_queued_unowned_responses(
                            session,
                            command_sequence=sequence,
                            transaction_deadline=deadline,
                            allow_one_acknowledgement=True,
                        )
                    )
                    session.diagnostics.record_success(
                        sequence,
                        started_monotonic=transaction_started,
                        terminal_classification="active_to_idle",
                    )
                    LOGGER.info(
                        "primary controller homing transaction generation=%d "
                        "endpoint=%s protocol=%s sequence=%d command='$H' "
                        "duration_seconds=%.6f terminal=active_to_idle",
                        session.generation,
                        session.resolved_endpoint,
                        session.dialect.id,
                        sequence,
                        max(0.0, time.monotonic() - transaction_started),
                    )
                    self._append_log(
                        "INFO",
                        "GRBL homing completed from active-to-idle realtime status evidence without a terminal ok",
                    )
                    return responses
            raise MachineError(
                "Controller did not provide an acknowledgement or a verified active-to-idle homing transition "
                f"within {timeout:g} seconds"
            )
        except Exception as exc:
            stopped = is_cancelled() and (
                session.receiver is None or session.receiver.failure is None
            )
            if not isinstance(exc, _ControllerCommandRejected):
                failure_code = (
                    _FAILURE_COMMAND_TIMEOUT
                    if "did not provide" in str(exc)
                    else _FAILURE_SESSION_QUARANTINED
                )
                self._mark_controller_command_state_untrusted(
                    session,
                    reason=f"GRBL homing exchange became ambiguous: {exc}",
                    failure_code=failure_code,
                    failed_command=GRBL_DIALECT.homing.command,
                )
            if stopped:
                raise MachineError(cancellation_message) from exc
            if isinstance(exc, _ControllerCommandRejected):
                raise MachineError(f"Command '$H' failed: {exc}") from exc
            if isinstance(exc, MachineError) and str(exc).startswith("Command '$H'"):
                raise
            raise MachineError(f"Command '$H' failed: {exc}") from exc
        finally:
            self._end_session_transaction(session, sequence)

    def _execute_grbl_homing_locked(
        self,
        *,
        timeout: float,
        expected_stop_epoch: int,
        write_guard=None,
    ) -> list[str]:
        """Run ``$H`` while an ordinary operation owns the command lock."""

        session = self._require_session()

        def is_cancelled() -> bool:
            if write_guard is not None:
                try:
                    with write_guard():
                        pass
                except MachineError:
                    return True
            with self._stop_epoch_lock:
                return self._stop_epoch != expected_stop_epoch

        def write_homing_command() -> None:
            with self._transport_write_lock, write_guard() if write_guard is not None else nullcontext():
                # The supplied guard already owns the STOP/write gates. Do not
                # recursively enter those non-reentrant locks here.
                if self._stop_epoch != expected_stop_epoch:
                    raise MachineError("Home / park was cancelled by software STOP")
                self._check_line_safety(GRBL_DIALECT.homing.command)
                with self._lock:
                    if not self._same_controller_session(self._session, session):
                        raise MachineError(
                            "Home / park controller session was superseded"
                        )
                try:
                    session.transport.write_line(GRBL_DIALECT.homing.command)
                    self._append_log("TX", GRBL_DIALECT.homing.command)
                except Exception as exc:
                    raise MachineError(f"Command '$H' failed while writing: {exc}") from exc

        return self._execute_grbl_homing_exchange(
            timeout=timeout,
            write_homing_command=write_homing_command,
            is_cancelled=is_cancelled,
            cancellation_message="Home / park was cancelled by software STOP",
            session=session,
        )

    def _execute_running_job_grbl_homing(self, *, timeout: float) -> list[str]:
        """Run ``$H`` while the active job owns transport access."""

        context = self._current_job_run_context()
        if context is None:
            raise MachineError("Controller job context is unavailable")
        return self._execute_grbl_homing_exchange(
            timeout=timeout,
            write_homing_command=lambda: self._write_running_job_line(
                GRBL_DIALECT.homing.command,
                track_transaction=False,
            ),
            is_cancelled=context.stop_event.is_set,
            cancellation_message="Job stopped",
            session=context.session,
        )

    @staticmethod
    def _parse_grbl_coordinate_state(
        modal_responses: list[str],
        offset_responses: list[str],
    ) -> dict[str, Any]:
        return parse_grbl_coordinate_state(modal_responses, offset_responses)

    def _read_grbl_coordinate_state(self) -> dict[str, Any]:
        modal_command, offsets_command = GRBL_DIALECT.coordinate_state_query_commands
        modal = self.send_command(
            modal_command,
            timeout=max(_PHOTO_COMMAND_ACK_TIMEOUT_SECONDS, self.settings.read_timeout),
        )
        offsets = self.send_command(
            offsets_command,
            timeout=max(_PHOTO_COMMAND_ACK_TIMEOUT_SECONDS, self.settings.read_timeout),
        )
        return self._parse_grbl_coordinate_state(modal, offsets)

    def _read_running_job_grbl_coordinate_state(
        self, *, timeout: float
    ) -> dict[str, Any]:
        modal_command, offsets_command = GRBL_DIALECT.coordinate_state_query_commands
        modal = self._execute_running_job_command(modal_command, timeout=timeout)
        offsets = self._execute_running_job_command(offsets_command, timeout=timeout)
        return self._parse_grbl_coordinate_state(modal, offsets)

    @classmethod
    def _parse_grbl_realtime_status(
        cls,
        response: str,
        *,
        coordinate_state: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        return parse_grbl_realtime_status(
            response,
            coordinate_state=coordinate_state,
        )

    def sample_realtime_position(
        self,
        timeout: float = 1.5,
        *,
        coordinate_state: dict[str, Any] | None = None,
        _write_guard=None,
    ) -> dict[str, Any]:
        """Read one diagnostic GRBL position snapshot using only ``?``."""

        if type(timeout) not in {int, float} or not math.isfinite(float(timeout)):
            raise MachineError("Realtime position timeout must be a finite number")
        timeout_seconds = float(timeout)
        if timeout_seconds <= 0.0 or timeout_seconds > 10.0:
            raise MachineError(
                "Realtime position timeout must be greater than 0 and at most 10 seconds"
            )
        with self._command_lock:
            if self._job.running:
                raise MachineError("Cannot sample realtime position while a job is running")
            controller_session = self._require_session()
            transport = controller_session.transport
            dialect = self._require_resolved_dialect()
            if dialect.realtime_status_query is None:
                raise MachineError(
                    "Realtime MPos/WPos/WCO sampling is currently available only for GRBL"
                )
            sequence: int | None = None
            write_failed = False
            try:
                with self._transport_write_lock, _write_guard() if _write_guard is not None else nullcontext():
                    transaction_started = time.monotonic()
                    sequence = controller_session.diagnostics.next_command("?")
                    try:
                        self._begin_session_transaction(
                            controller_session, sequence,
                            lambda: transport.write_raw(dialect.realtime_status_query),
                        )
                    except Exception as exc:
                        write_failed = True
                        raise MachineError(
                            f"Realtime position query failed while writing: {exc}"
                        ) from exc
                    self._append_log("TX", "? (realtime position snapshot)")
                deadline = time.monotonic() + timeout_seconds
                while time.monotonic() < deadline:
                    with _write_guard() if _write_guard is not None else nullcontext():
                        pass
                    response = self._read_session_line(controller_session,
                        timeout=min(0.2, max(0.0, deadline - time.monotonic()))
                    )
                    with _write_guard() if _write_guard is not None else nullcontext():
                        pass
                    if not response:
                        continue
                    response_kind = self._classify_and_record_rx(
                        controller_session, sequence, response
                    )
                    if response_kind is CommandResponseKind.FIRMWARE_DIAGNOSTIC:
                        continue
                    stripped = response.strip()
                    if stripped.startswith("<") and stripped.endswith(">"):
                        snapshot = self._parse_grbl_realtime_status(
                            stripped,
                            coordinate_state=(
                                self._coordinate_state_reference
                                if coordinate_state is None
                                else coordinate_state
                            ),
                        )
                        if snapshot["xy_complete"] is not True:
                            raise MachineError(
                                "GRBL realtime status did not provide a complete XY position"
                            )
                        snapshot["sampled_at"] = time.time()
                        try:
                            self._reject_queued_unowned_responses(
                                controller_session,
                                command_sequence=sequence,
                                transaction_deadline=deadline,
                            )
                        except Exception as exc:
                            self._mark_controller_command_state_untrusted(
                                controller_session,
                                reason=(
                                    "Realtime position response boundary became "
                                    f"ambiguous: {exc}"
                                ),
                                failure_code=_FAILURE_SESSION_QUARANTINED,
                                failed_command="?",
                            )
                            raise MachineError(
                                "Controller response alignment became uncertain after "
                                "realtime sampling"
                            ) from exc
                        controller_session.diagnostics.record_success(
                            sequence,
                            started_monotonic=transaction_started,
                            terminal_classification=CommandResponseKind.REALTIME_STATUS.value,
                        )
                        with _write_guard() if _write_guard is not None else nullcontext():
                            return snapshot
                    if response_kind in {
                        CommandResponseKind.ALARM,
                        CommandResponseKind.ERROR,
                    }:
                        raise MachineError(
                            f"GRBL rejected realtime position sampling: {stripped}"
                        )
                    if response_kind is CommandResponseKind.ACKNOWLEDGEMENT:
                        self._mark_controller_command_state_untrusted(
                            controller_session,
                            reason="Unowned acknowledgement arrived during realtime position sampling",
                        )
                        raise MachineError(
                            "Controller response alignment is uncertain after an unowned acknowledgement"
                        )
                    if response_kind in {
                        CommandResponseKind.STARTUP,
                        CommandResponseKind.MALFORMED,
                    }:
                        self._mark_controller_command_state_untrusted(
                            controller_session,
                            reason=(
                                "Controller restart or malformed frame arrived during "
                                "realtime position sampling"
                            ),
                        )
                        raise MachineError(
                            "Controller response alignment became uncertain during realtime sampling"
                        )
                raise MachineError(
                    "GRBL did not return realtime position status within "
                    f"{timeout_seconds:g} seconds"
                )
            except Exception as exc:
                # A missing/incomplete diagnostic position is not loss of
                # controller authority. Transport faults and fatal RX events
                # are latched by the owner; ordinary telemetry has no ACK to
                # donate to a later command if a snapshot times out.
                if write_failed or (
                    controller_session.receiver is not None
                    and controller_session.receiver.failure is not None
                ):
                    self._mark_controller_command_state_untrusted(
                        controller_session, reason=f"Realtime position sampling failed: {exc}",
                    )
                raise
            finally:
                self._end_session_transaction(controller_session, sequence)

    @staticmethod
    def _coordinate_state_difference(
        reference: dict[str, Any], current: dict[str, Any]
    ) -> str | None:
        if current["active_workspace"] != reference["active_workspace"]:
            return (
                f"active workspace changed from {reference['active_workspace']} "
                f"to {current['active_workspace']}"
            )
        for label, key in (
            (current["active_workspace"], "active_offset_mm"),
            ("G92", "g92_offset_mm"),
        ):
            before = reference[key]
            after = current[key]
            if any(
                abs(float(after[index]) - float(before[index]))
                > _GRBL_COORDINATE_EPSILON_MM
                for index in range(3)
            ):
                return f"{label} changed from {before} mm to {after} mm"
        return None

    def _verify_grbl_coordinate_state(self) -> dict[str, Any]:
        controller_session = self._require_session()
        current = self._read_grbl_coordinate_state()
        reference = self._coordinate_state_reference
        if reference is None:
            raise SafetyError(
                "Home / park did not record a GRBL work-coordinate reference for this connection"
            )
        difference = self._coordinate_state_difference(reference, current)
        if difference is not None:
            self._invalidate_coordinate_reference()
            with self._lock:
                if (
                    self._same_controller_session(
                        self._session,
                        controller_session,
                    )
                    and self._controller_state is ControllerState.READY_MOTION
                ):
                    self._set_controller_state_locked(
                        ControllerState.READY_HOME_REQUIRED,
                        session=controller_session,
                    )
            raise SafetyError(
                "GRBL coordinate state changed after Home / park: "
                f"{difference}. The job was blocked; Home / park and realign the camera job."
            )
        return current

    @staticmethod
    def _coordinate_state_summary(state: dict[str, Any]) -> str:
        workspace = state["active_workspace"]
        active = ",".join(f"{float(value):g}" for value in state["active_offset_mm"])
        g92 = ",".join(f"{float(value):g}" for value in state["g92_offset_mm"])
        return f"{workspace}=[{active}] mm; G92=[{g92}] mm"

    @staticmethod
    def _require_zero_xy_coordinate_offsets(state: dict[str, Any]) -> None:
        nonzero: list[str] = []
        for label, key in (
            (str(state["active_workspace"]), "active_offset_mm"),
            ("G92", "g92_offset_mm"),
        ):
            values = [float(value) for value in state[key]][:2]
            if any(abs(value) > _GRBL_COORDINATE_EPSILON_MM for value in values):
                nonzero.append(
                    f"{label} XY=[{values[0]:g},{values[1]:g}] mm"
                )
        if nonzero:
            raise SafetyError(
                "Home / park requires zero GRBL XY work offsets so configured "
                "absolute positions match the physical machine: " + "; ".join(nonzero)
            )

    @contextmanager
    def _manual_home_command_scope(self):
        if not self._command_lock.acquire(blocking=False):
            raise MachineError("Home / park is unavailable while another controller operation is active")
        try:
            yield
        finally:
            self._command_lock.release()

    def prepare_photo_position(
        self, *, capture_home_position: bool = False
    ) -> dict[str, Any]:
        """Home if configured, then park XY at the repeatable camera pose.

        This routine never emits a laser-enable command. It remains subject to
        the normal serial-hardware and ``machine.allow_motion`` gates.
        """
        if type(capture_home_position) is not bool:
            raise TypeError("capture_home_position must be an exact boolean")
        operation_stop_epoch = self._operation_stop_epoch()
        started = time.monotonic()
        with self._lock:
            attempt_session = self._session
        with self._manual_home_command_scope():
            try:
                with preserve_through_park(self) as focus_park_guard:
                    result = self._prepare_photo_position_locked(
                        operation_stop_epoch=operation_stop_epoch,
                        park_at_photo_position=True,
                        capture_home_position=capture_home_position,
                        allow_rehome=True,
                        focus_park_guard=focus_park_guard,
                    )
                self._reuse_saved_material_after_home(operation_stop_epoch, attempt_session)
            except BaseException as exc:
                self._invalidate_retained_z("Home / park failed; reference Z again")
                self._log_home_outcome(
                    session=attempt_session,
                    started=started,
                    error=exc,
                )
                raise
            self._log_home_outcome(
                session=attempt_session,
                started=started,
                error=None,
            )
            return result

    def prepare_job_start(self) -> dict[str, Any]:
        """Home once and establish coordinates without moving to the camera pose.

        This routine never emits a laser-enable command.  The validated program
        remains responsible for its initial laser-off travel from Home to the
        first toolpath position.
        """

        operation_stop_epoch = self._operation_stop_epoch()
        started = time.monotonic()
        with self._lock:
            attempt_session = self._session
        with self._command_lock:
            try:
                result = self._prepare_photo_position_locked(
                    operation_stop_epoch=operation_stop_epoch,
                    park_at_photo_position=False,
                    capture_home_position=False,
                )
            except BaseException as exc:
                self._invalidate_retained_z("Job-start Home failed; reference Z again")
                self._log_home_outcome(
                    session=attempt_session,
                    started=started,
                    error=exc,
                )
                raise
            self._log_home_outcome(
                session=attempt_session,
                started=started,
                error=None,
            )
            return result

    def _reuse_saved_material_after_home(self, stop_epoch, session):
        """Reuse unchanged material after successful ordinary XY Home only."""
        if self._laser_focus.saved_workpiece is None:
            return
        # Retain Home's original epoch. STOP cannot authorize a new selection.
        with self.operation_scope(stop_epoch):
            if (not self._z_retention_restored
                    or not self._same_controller_session(self._session, session)):
                raise SafetyError("Saved material lost its restored machine reference")
            self.focus_control("reuse_workpiece", confirmed=True,
                               clearance_z_mm=self._laser_focus.selected_clearance)
        self._append_log("INFO", "Saved material focus reused automatically after XY Home")

    def _log_home_outcome(
        self,
        *,
        session: ControllerSession | None,
        started: float,
        error: BaseException | None,
    ) -> None:
        duration = max(0.0, time.monotonic() - started)
        if error is None:
            LOGGER.info(
                "primary controller Home complete generation=%s endpoint=%s "
                "protocol=%s duration_seconds=%.6f state=READY_MOTION",
                "-" if session is None else session.generation,
                "-" if session is None else session.resolved_endpoint,
                "-" if session is None else session.dialect.id,
                duration,
            )
            return
        with self._lock:
            session_was_quarantined = bool(
                session is not None
                and not self._same_controller_session(self._session, session)
                and self._last_controller_failure_code is not None
            )
            if not session_was_quarantined:
                self._last_controller_failure_code = _FAILURE_HOME
                self._last_controller_failure = str(error)[:500]
                self._last_controller_failed_command = "$H"
            code = self._last_controller_failure_code or _FAILURE_HOME
        transcript: list[str] = []
        if session is not None:
            if session_was_quarantined:
                session.diagnostics.record_event(f"Home failed: {error}")
            else:
                session.diagnostics.record_failure(
                    error,
                    code=code,
                    command="$H",
                )
            transcript = session.diagnostics.snapshot()["transcript"][-8:]
        LOGGER.error(
            "primary controller Home failed generation=%s endpoint=%s protocol=%s "
            "duration_seconds=%.6f code=%s detail=%s transcript=%s",
            "-" if session is None else session.generation,
            "-" if session is None else session.resolved_endpoint,
            "-" if session is None else session.dialect.id,
            duration,
            code,
            str(error)[:500],
            " | ".join(transcript)[:1200],
        )

    def _prepare_photo_position_locked(
        self,
        *,
        operation_stop_epoch: int,
        park_at_photo_position: bool,
        capture_home_position: bool,
        allow_rehome: bool = False,
        focus_recovery_guard=None,
        focus_park_guard=None,
        raised_reference_guard=None,
    ) -> dict[str, Any]:
        with self._stop_epoch_lock:
            if self._stop_epoch != operation_stop_epoch:
                raise MachineError("Home / park was cancelled by software STOP")
        self._require_safety_configuration()
        if self._laser_focus.requires_clearance and focus_recovery_guard is None and raised_reference_guard is None:
            try:
                self.focus_control("clearance", confirmed=True,
                                   clearance_z_mm=self._laser_focus.selected_clearance)
            except MachineError as exc:
                self._laser_focus.requires_clearance = True
                raise SafetyError(f"Home / park blocked: clearance lift failed: {exc}") from exc
            with self._stop_epoch_lock:
                if self._stop_epoch != operation_stop_epoch:
                    raise MachineError("Home / park was cancelled during the clearance lift")
            if self._laser_focus.requires_clearance:
                raise SafetyError("Home / park requires a verified focus clearance lift")
        if focus_recovery_guard is not None:
            # Only the separately confirmed split-controller recovery supplies
            # this bound guard. Ordinary Home and job startup keep their gate.
            if not park_at_photo_position or capture_home_position or allow_rehome:
                raise SafetyError("Focus XY recovery requires the complete Home / park sequence")
            with focus_recovery_guard():
                pass
        if self._job.running:
            raise MachineError("Cannot move to the photography position while a job is running")
        controller_session = self._require_session()
        with self._lock:
            if self.armed:
                raise SafetyError("Disarm before Home / park")
            if self._controller_state is not ControllerState.READY_HOME_REQUIRED and not (
                allow_rehome and self._controller_state is ControllerState.READY_MOTION
            ):
                raise MachineError(
                    "Home / park is allowed only when the synchronized controller "
                    "session requires Home"
                )
        if self.settings.backend == "serial" and not self.settings.home_before_photo:
            raise SafetyError(
                "Serial hardware requires machine.home_before_photo=true so Home / park "
                "can establish a repeatable absolute coordinate reference"
            )
        x = float(self.settings.photo_x)
        y = float(self.settings.photo_y)
        if park_at_photo_position and not self.settings.work_area.contains(
            x,
            y,
            self.laser_settings.boundary_margin_mm,
        ):
            raise SafetyError("Configured photography position lies outside the safe work area")

        transcript: list[dict[str, Any]] = []
        idle_responses: list[str] = []
        home_position_snapshot: dict[str, Any] | None = None

        def require_not_stopped() -> None:
            with write_guard() if write_guard is not None else nullcontext():
                pass
            with self._stop_epoch_lock:
                if self._stop_epoch != operation_stop_epoch:
                    raise MachineError("Home / park was cancelled by software STOP")

        def execute(command: str, timeout: float | None = None) -> list[str]:
            acknowledgement_timeout = (
                max(_PHOTO_COMMAND_ACK_TIMEOUT_SECONDS, self.settings.read_timeout)
                if timeout is None
                else timeout
            )
            responses = self.send_command(
                command,
                timeout=acknowledgement_timeout,
                _internal_motion=True,
                _expected_stop_epoch=operation_stop_epoch,
                **({"_write_guard": write_guard} if write_guard is not None else {}),
            )
            transcript.append({"command": command, "responses": responses})
            return responses

        def read_coordinates():
            if write_guard is None:
                return self._read_grbl_coordinate_state()
            modal, offsets = GRBL_DIALECT.coordinate_state_query_commands
            return self._parse_grbl_coordinate_state(execute(modal), execute(offsets))

        write_guard = raised_reference_guard or focus_recovery_guard or focus_park_guard
        with self._lock:
            self._invalidate_coordinate_reference()
            if self._controller_state is ControllerState.READY_MOTION:
                self._set_controller_state_locked(
                    ControllerState.READY_HOME_REQUIRED, session=controller_session,
                )
        dialect = self._require_resolved_dialect()
        try:
            self._laser_off_with_pre_home_grbl_unlock(
                execute,
                context="Home / park",
            )
            if dialect is GRBL_DIALECT:
                self._ensure_grbl_steppers_held(
                    execute,
                    context="Home / park",
                )
            if self.settings.home_before_photo:
                if dialect is GRBL_DIALECT:
                    homing_responses = self._execute_grbl_homing_locked(
                        timeout=max(
                            _GRBL_HOMING_TIMEOUT_SECONDS,
                            self.settings.read_timeout,
                        ),
                        expected_stop_epoch=operation_stop_epoch,
                        **({"write_guard": write_guard} if write_guard is not None else {}),
                    )
                    transcript.append(
                        {"command": dialect.homing.command, "responses": homing_responses}
                    )
                else:
                    execute(
                        dialect.homing.command,
                        timeout=max(
                            dialect.homing.timeout_floor_seconds,
                            self.settings.read_timeout,
                        ),
                    )
            coordinate_state = (
                read_coordinates()
                if self._uses_grbl_coordinate_state()
                else None
            )
            require_not_stopped()
            if coordinate_state is not None:
                # Work/G92 offsets affect G0 coordinates even immediately after
                # homing. Reject them before issuing the photography-position
                # move, then verify again after the move below.
                self._require_zero_xy_coordinate_offsets(coordinate_state)
            if capture_home_position and self.settings.home_before_photo:
                try:
                    home_position_snapshot = {
                        "available": True,
                        **self.sample_realtime_position(
                            coordinate_state=coordinate_state,
                        ),
                    }
                except Exception as exc:
                    home_position_snapshot = {
                        "available": False,
                        "error": str(exc),
                    }
                    self._append_log(
                        "INFO",
                        f"Post-home realtime position was unavailable: {exc}",
                    )
            execute("G21")
            execute("G90")
            if park_at_photo_position:
                execute(
                    f"G0 X{x:.3f} Y{y:.3f} F{float(self.laser_settings.travel_feed_mm_min):.3f}",
                    timeout=max(
                        _PHOTO_COMMAND_ACK_TIMEOUT_SECONDS,
                        self.settings.read_timeout,
                    ),
                )
                idle_responses = (
                    execute(dialect.motion_barrier_command, timeout=120.0)
                    if write_guard is not None else
                    self._wait_for_motion_complete(
                        timeout=120.0, expected_stop_epoch=operation_stop_epoch,
                    )
                )
                parked_coordinate_state = (
                    read_coordinates()
                    if self._uses_grbl_coordinate_state()
                    else None
                )
                require_not_stopped()
                if parked_coordinate_state is not None:
                    self._require_zero_xy_coordinate_offsets(parked_coordinate_state)
                    coordinate_state = parked_coordinate_state
            if coordinate_state is not None:
                self._append_log(
                    "INFO",
                    ("Home / park" if park_at_photo_position else "Job-start Home")
                    + " GRBL coordinate reference: "
                    + self._coordinate_state_summary(coordinate_state),
                )
        except Exception:
            self._invalidate_coordinate_reference()
            raise
        with self._stop_epoch_lock:
            stopped = self._stop_epoch != operation_stop_epoch
        with (raised_reference_guard or focus_recovery_guard or nullcontext)(), self._lock:
            if (
                stopped
                or not self._same_controller_session(
                    self._session,
                    controller_session,
                )
                or self._controller_state
                is not ControllerState.READY_HOME_REQUIRED
            ):
                self._invalidate_coordinate_reference()
                raise MachineError(
                    "Home / park was cancelled because its controller session was stopped or superseded"
                )
            with (
                controller_session.receiver.authority()
                if controller_session.receiver is not None
                else nullcontext()
            ):
                self._coordinate_reference_ready = True
                self._coordinate_reference_session_generation = (
                    controller_session.generation
                )
                self._coordinate_state_reference = coordinate_state
                self._jog_position_mm = (x, y) if park_at_photo_position else None
                self._set_controller_state_locked(
                    ControllerState.READY_MOTION,
                    session=controller_session,
                )
        return {
            "position": (
                {"x": x, "y": y, "z": self.settings.photo_z}
                if park_at_photo_position
                else None
            ),
            "homed": self.settings.home_before_photo,
            "parked": park_at_photo_position,
            "transcript": transcript,
            "idle_responses": idle_responses,
            "coordinate_state": coordinate_state,
            "home_position_snapshot": home_position_snapshot,
            "warning": (
                "photo_position.z is recorded but is not moved automatically; set laser focus/material height manually."
                if park_at_photo_position and self.settings.photo_z is not None
                else None
            ),
        }

    def update_cpu_cooling(self, pwm: int) -> dict[str, Any]:
        """Local opt-in FAN1 only; never opens hardware, homes, arms or touches FAN2."""
        from .cpu_cooling import update_fan

        if not self.cpu_cooling_enabled or self.hardware_enabled is not True:
            raise SafetyError("Automatic CPU cooling is not hardware-enabled")
        if type(pwm) is not int or pwm not in (0, 255):
            raise SafetyError("CPU cooling accepts only OFF or full speed")
        fan = self._secondary_air_assist
        if fan is None or self._z_probe_active or self._focus_operation_active:
            return {"state": "deferred"}
        owner = fan.owner
        if not owner._lock.acquire(blocking=False):
            return {"state": "busy"}
        try:
            if not owner.ready:
                return {"state": "unavailable"}
            generation = owner.generation
            epoch = self.operation_generation()
            previous = self._cpu_cooling_session
            if previous is not None and previous[0] == generation and previous[1] != epoch:
                return {"state": "paused_until_reconnect"}
            self._cpu_cooling_session = (generation, epoch)

            @contextmanager
            def guard():
                with self._secondary_write_gate, self._stop_epoch_lock:
                    if (self._stop_epoch != epoch or owner.generation != generation
                            or not self.cpu_cooling_enabled or self._z_probe_active or self._focus_operation_active):
                        raise MachineError("CPU cooling cancelled by stop, probe or session change")
                    yield

            try:
                result = update_fan(owner, pwm, guard=guard)
            except Exception:
                self._cpu_cooling_session = (generation, -1)
                raise
            return dict(result, state="active")
        finally:
            owner._lock.release()

    def focus_control(
        self, action: str, *, confirmed: bool = False, value=None,
        clearance_z_mm: float = 30.0, gap_mm: float = 7.0,
        measurement_id: str | None = None, preview_id: str | None = None,
        _connection_alive: Callable[[], bool] | None = None,
    ) -> dict[str, Any]:
        """Explicit gauge teaching and positioning, never job or laser authority."""
        validate_focus_request(action, confirmed, value, clearance_z_mm, gap_mm, measurement_id, preview_id)
        deadline = time.monotonic() + (
            _FOCUS_XY_RECOVERY_TIMEOUT_SECONDS + _FOCUS_OPERATION_TIMEOUT_SECONDS if action in {"lift_home_reference", "park_known"}
            else _FOCUS_XY_RECOVERY_TIMEOUT_SECONDS if action == "recover_xy"
            else _FOCUS_OPERATION_TIMEOUT_SECONDS
        )
        focus_bounds = FocusXYBounds(self.settings.work_area, self.laser_settings.guarded_output_polygon_mm)
        epoch = self._operation_stop_epoch()
        with self._manual_home_command_scope():
            self._require_safety_configuration()
            if self.hardware_enabled is not True:
                raise SafetyError("Laser focus requires hardware authority")
            if action not in {"status", "recover"} and self.settings.allow_motion is not True:
                raise SafetyError("Laser focus requires machine.allow_motion")
            session = self._require_session()
            if self._job.running or self.armed:
                raise SafetyError("Laser focus requires an idle machine and disarmed laser")
            probe = self._z_probe
            if probe is None:
                raise MachineError("Connect the shared Ender controller before laser focus")

            def split_home_configuration():
                return (
                    self.hardware_enabled is True and self.settings.allow_motion is True
                    and self.settings.backend == "serial" and self.settings.home_before_photo is True
                    and session.dialect is GRBL_DIALECT
                    and self._secondary_air_assist is not None
                    and self._secondary_air_assist.owner is probe.owner
                    and Path(session.resolved_endpoint).resolve() != Path(probe.owner.session.port).resolve()
                    and self._z_probe is probe
                )

            def recovery_configuration_valid():
                return split_home_configuration() and self._laser_focus.requires_clearance

            if action == "lift_home_reference" and (
                not split_home_configuration() or self._laser_focus.requires_clearance
                or self._laser_focus.xy_recovery_pending_reference
                or self._controller_state not in {ControllerState.READY_MOTION, ControllerState.READY_HOME_REQUIRED}
                or not self.settings.work_area.contains(self.settings.photo_x, self.settings.photo_y,
                                                        self.laser_settings.boundary_margin_mm)
            ):
                raise SafetyError("Raised Home requires an idle split controller and a clear recovery state")

            def xy_recovery_available():
                return (recovery_configuration_valid()
                        and self._controller_state is ControllerState.READY_HOME_REQUIRED)

            def unavailable(error=None):
                ender = probe.owner.recovery_status()
                if error is not None:
                    ender.update(ready=False, fault=str(error)[:512], recovery_required=True)
                result = self._laser_focus.unavailable_status(
                    action=action, maximum=validate_max_z(self.settings.mainboard_max_z_mm),
                    clearance=clearance_z_mm, ender=ender,
                    laser_spot_offset=(self.laser_settings.spot_offset_x_mm, self.laser_settings.spot_offset_y_mm))
                result["xy_recovery_available"] = xy_recovery_available()
                result["z_retention"] = self._retained_z_status()
                return result

            if action == "forget_z":
                self.discard_retained_z("Z forgotten by the operator; reference the border again")
                # Forgetting coordinates is local state only: neither a status
                # read nor a controller write is needed to remove authority.
                result = unavailable()
                result["action"] = "forget_z"
                return result

            if action == "recover_xy" and not xy_recovery_available():
                raise SafetyError(
                    "Recover XY at current height requires retained focus clearance, "
                    "a separate Ender Z controller and a GRBL connection requiring Home"
                )

            if not probe.owner.recovery_status()["ready"] and action != "recover":
                if action == "status":
                    return unavailable()
                raise MachineError("Connect the shared Ender controller before laser focus")
            retained_clearance = (
                action == "clearance" and xy_recovery_available() and self._z_retention_restored
                and self._laser_focus.retain_z_reference(probe.owner.generation) is not None
                and not self._laser_focus.xy_recovery_pending_reference
            )
            if not retained_clearance and action not in {"status", "recover", "recover_xy", "lift_home_reference", "park_known", "forget", "clear_surface", "set_xy_offset", "set_honeycomb_height"}:
                if (self._controller_state is not ControllerState.READY_MOTION
                    or not self._coordinate_reference_ready
                    or self._coordinate_reference_session_generation != session.generation
                    or self._jog_position_mm is None):
                    raise SafetyError("Home / park must establish primary XY before laser focus")
                if not focus_bounds.contains(self._jog_position_mm):
                    raise SafetyError("The focus setup point is outside the configured positioning areas")
                if action == "reference" and any(abs(a-b) > .01 for a,b in zip(
                    self._jog_position_mm, (self.settings.photo_x, self.settings.photo_y), strict=True)):
                    raise SafetyError("Position over the border before referencing focus Z")
                if self._uses_grbl_coordinate_state():
                    self._verify_grbl_coordinate_state()
            secondary_generation = probe.owner.generation
            motion_started = False
            recovery_configuration = (
                self.settings.photo_x, self.settings.photo_y, self.settings.mainboard_max_z_mm,
                self.laser_settings.travel_feed_mm_min,
            )

            @contextmanager
            def guard(*, require_secondary=True):
                # Cooling and Ender exchanges own the controller before taking
                # the write gate. The initial primary M5 must use that same
                # order: ready reads the owner lock, even before focus is active.
                with probe.owner._lock, self._secondary_write_gate, self._stop_epoch_lock:
                    if self._stop_epoch != epoch or not self._same_controller_session(self._session, session):
                        raise MachineError("Focus operation cancelled or session changed")
                    if require_secondary and action != "recover" and (not probe.owner.ready or probe.owner.generation != secondary_generation):
                        raise MachineError("Focus Ender connection changed")
                    if retained_clearance and (
                        not self._z_retention_restored
                        or self._laser_focus.retain_z_reference(secondary_generation) is None
                        or recovery_configuration != (
                            self.settings.photo_x, self.settings.photo_y, self.settings.mainboard_max_z_mm,
                            self.laser_settings.travel_feed_mm_min,
                        )
                    ):
                        raise MachineError("Retained Z clearance authority changed")
                    if action in {"recover_xy", "lift_home_reference"} and (
                        not split_home_configuration()
                        or (action == "recover_xy" and not self._laser_focus.requires_clearance)
                        or recovery_configuration != (
                            self.settings.photo_x, self.settings.photo_y, self.settings.mainboard_max_z_mm,
                            self.laser_settings.travel_feed_mm_min,
                        )
                        or self._job.running or self.armed
                    ):
                        raise MachineError("Focus XY recovery authority or configuration changed")
                    if FocusXYBounds(self.settings.work_area, self.laser_settings.guarded_output_polygon_mm).polygons != focus_bounds.polygons:
                        raise MachineError("Focus positioning bounds changed during the operation")
                    if time.monotonic() >= deadline:
                        raise MachineError("Focus operation exceeded its time limit")
                    if _connection_alive is not None and not _connection_alive():
                        raise MachineError("Focus monitoring connection was lost")
                    yield

            def motion_start():
                nonlocal motion_started
                motion_started = True
                self._z_probe_active = True
                probe.invalidate()
                self._z_probe_result = None

            def primary_motion_start():
                nonlocal motion_started
                motion_started = True
                probe.invalidate()
                self._z_probe_result = None

            def check_focus_xy(expected, write_guard):
                if expected is None or not self._uses_grbl_coordinate_state():
                    raise SafetyError("Probe XY alignment requires verified GRBL coordinates")
                with write_guard():
                    pass
                if action in {"recover_xy", "lift_home_reference"}:
                    modal, offsets = GRBL_DIALECT.coordinate_state_query_commands
                    def query(command):
                        return self.send_command(
                            command, timeout=max(_PHOTO_COMMAND_ACK_TIMEOUT_SECONDS, self.settings.read_timeout),
                            _expected_stop_epoch=epoch, _write_guard=write_guard,
                        )
                    coordinates = self._parse_grbl_coordinate_state(query(modal), query(offsets))
                    reference = self._coordinate_state_reference
                    if reference is None or self._coordinate_state_difference(reference, coordinates) is not None:
                        raise MachineError("XY recovery coordinate state changed after parking")
                    reported = self.sample_realtime_position(coordinate_state=coordinates, _write_guard=write_guard)
                else:
                    coordinates = self._verify_grbl_coordinate_state()
                    reported = self.sample_realtime_position(coordinate_state=coordinates)
                if reported["state"].lower() != "idle" or any(abs(a-b) > .05 for a, b in zip(reported["wpos_mm"][:2], expected, strict=True)):
                    raise MachineError("Probe XY alignment position was not confirmed")
                with write_guard():
                    pass

            def move_focus_xy(target, write_guard, *, surface_target, laser_target):
                """Only the measured offset transfer may retain surface authority."""
                origin = self._jog_position_mm
                if origin is None or not all(focus_bounds.contains(point) for point in (origin, target, surface_target, laser_target)):
                    raise SafetyError("Probe target and carriage endpoints must be inside the configured work area or honeycomb polygon")
                # Check the exact rounded command and the later same-spot return.
                # Endpoint membership alone is insufficient for a union of areas.
                commanded_target = tuple(float(f"{v:.3f}") for v in target)
                commanded_laser = tuple(float(f"{v:.3f}") for v in laser_target)
                if not (focus_bounds.contains_segment(origin, commanded_target)
                        and focus_bounds.contains_segment(commanded_target, commanded_laser)):
                    raise SafetyError("Probe transfer path leaves the configured positioning areas")
                if not self._uses_grbl_coordinate_state():
                    raise SafetyError("Probe XY alignment requires verified GRBL coordinates")
                feed_limits = (self.laser_settings.travel_feed_mm_min,
                               self.settings.max_travel_feed_mm_min,
                               self.settings.max_work_feed_mm_min)
                if any(type(v) not in {int, float} or not math.isfinite(v) or v <= 0 for v in feed_limits):
                    raise SafetyError("Probe alignment needs a positive configured travel feed")
                feed = min(feed_limits)
                travel_seconds = math.dist(origin, target) * 60.0 / feed
                completion_timeout = max(float(self.settings.read_timeout), travel_seconds * 1.5 + 5.0)
                # The final readback performs two coordinate queries and one
                # realtime snapshot. Reserve their full waits, the G1 ACK before
                # the barrier, and scheduling margin inside the operation budget.
                coordinate_timeout = max(_PHOTO_COMMAND_ACK_TIMEOUT_SECONDS, self.settings.read_timeout)
                completion_overhead = self.settings.read_timeout + 2 * coordinate_timeout + 1.5 + 1.0

                def require_movement_budget():
                    # Reject before motion instead of clamping an inadequate wait.
                    if completion_timeout + completion_overhead > deadline - time.monotonic():
                        raise SafetyError("Probe XY travel cannot finish within the focus operation time limit")

                require_movement_budget()
                entries = []

                def execute(command, *, timeout=None):
                    with write_guard():
                        pass
                    responses = self.send_command(command, timeout=timeout, _internal_motion=True,
                                                  _expected_stop_epoch=epoch, _write_guard=write_guard)
                    entries.append({"command": command, "responses": responses})
                    with write_guard():
                        pass

                check_focus_xy(origin, write_guard)
                execute("M5")
                execute("G21")
                execute("G90")
                with write_guard():
                    require_movement_budget()
                    self._jog_position_mm = None
                    primary_motion_start()
                execute(f"G1 X{target[0]:.3f} Y{target[1]:.3f} F{feed:.3f}")
                execute(self._require_resolved_dialect().motion_barrier_command,
                        timeout=completion_timeout)
                check_focus_xy(target, write_guard)
                with write_guard():
                    if self._controller_state is not ControllerState.READY_MOTION or self._coordinate_reference_session_generation != session.generation:
                        raise MachineError("Probe alignment lost its XY reference")
                    self._jog_position_mm = target
                return {"transcript": entries}

            if action != "status":
                self.send_command("M5", _internal_motion=True, _expected_stop_epoch=epoch, _write_guard=guard)
            self._focus_operation_active = action != "status"
            try:
                if action == "recover":
                    self.discard_retained_z("Ender recovery requires a fresh Z reference")
                    probe.invalidate()
                    self._z_probe_result = None
                    probe.owner.recover_off(write_guard=guard, deadline=min(deadline, time.monotonic() + 60))
                    secondary_generation = probe.owner.generation
                with probe.owner._lock:
                    if action == "reuse_workpiece" or (self._laser_focus.xy_sequence and action in {"measure", "measure_workpiece", "jog", "teach", "preview", "move"}):
                        check_focus_xy(self._jog_position_mm, guard)

                    def park_after_lift():
                        self._prepare_photo_position_locked(
                            operation_stop_epoch=epoch, park_at_photo_position=True,
                            capture_home_position=False, allow_rehome=True, raised_reference_guard=guard,
                        )
                        check_focus_xy((self.settings.photo_x, self.settings.photo_y), guard)
                        # Home revoked the old XY pose and focus session. Rebind this
                        # in-flight reference only after the new parked pose is verified.
                        with guard():
                            self._laser_focus.session = (secondary_generation, session.generation, epoch)

                    def execute_focus(focus_action):
                        return self._laser_focus.execute(
                            probe.owner, probe, focus_action, confirmed=confirmed, value=value,
                            clearance_z_mm=clearance_z_mm, gap_mm=gap_mm,
                            measurement_id=measurement_id, preview_id=preview_id,
                            maximum=validate_max_z(self.settings.mainboard_max_z_mm),
                            primary_generation=session.generation, stop_epoch=epoch,
                            xy=(self.settings.photo_x, self.settings.photo_y) if action == "lift_home_reference"
                            else self._jog_position_mm or (0., 0.), guard=guard,
                            on_motion_start=motion_start,
                            on_failure=lambda: self.request_stop(_recover=False),
                            move_xy=move_focus_xy,
                            park_after_lift=park_after_lift if action == "lift_home_reference" else None,
                            laser_spot_offset=(self.laser_settings.spot_offset_x_mm,
                                               self.laser_settings.spot_offset_y_mm),
                        )

                    def recovery_readback():
                        # Queries only. M119 checks consistency; the separate
                        # operator confirmation is the evidence of physical stow.
                        result = execute_focus("status")
                        maximum = validate_max_z(self.settings.mainboard_max_z_mm)
                        finite_number(clearance_z_mm, "Focus clearance", 20, maximum)
                        if maximum < 25 or maximum > result["firmware_geometry"]["ceiling_mm"]:
                            raise SafetyError("Reference initial lift exceeds the configured ceiling")
                        firmware = next(entry["responses"] for entry in result["transcript"] if entry["command"] == "M115")
                        identity = " ".join(firmware)
                        if "marlin" not in identity.lower() or "ender-3 s1 pro" not in identity.lower():
                            raise SafetyError("XY recovery requires the separate Ender Marlin Z controller")
                        native_homing_endpoint(identity)
                        flags = probe.owner._execute_acknowledged("M119", allow_open=False,
                                                                 timeout=10, write_guard=guard)
                        result["transcript"].append({"command": "M119", "responses": list(flags)})
                        flags = [line.strip().lower() for line in flags]
                        known = result["current_readback"]["z_known"]
                        if ([line for line in flags if line.startswith("z_min:")] != ["z_min: triggered"]
                            or [line for line in flags if line.startswith("test_axis_known_z_flag")]
                            != [f"test_axis_known_z_flag = {str(known).lower()}"]):
                            raise SafetyError("Expected consistent Ender Z state and the physically confirmed stowed probe")
                        current = result["current_readback"]["z_mm"]
                        if known:
                            finite_number(current, "Current Z", 0, maximum)
                        elif not -.25 <= current <= .25:
                            raise SafetyError("Unknown nonzero Z cannot enter border reference; reconnect the Ender first")
                        with guard():
                            pass
                        return result, firmware

                    if action == "park_known":
                        before = execute_focus("status")
                        if (not split_home_configuration() or self._laser_focus.xy_recovery_pending_reference
                                or before["current_readback"]["z_known"] is not True):
                            raise SafetyError("Z reference changed; refresh Home before moving XY")
                        with guard():
                            pass
                        with self.operation_scope(epoch):
                            self.prepare_photo_position()
                        with guard():
                            pass
                        result = execute_focus("status")
                    elif action == "recover_xy":
                        self._laser_focus.invalidate()
                        probe.invalidate()
                        self._z_probe_result = None
                        before, firmware = recovery_readback()
                        with guard():
                            self._laser_focus.xy_recovery_pending_reference = True
                            primary_motion_start()
                        home = self._prepare_photo_position_locked(
                            operation_stop_epoch=epoch, park_at_photo_position=True,
                            capture_home_position=False, focus_recovery_guard=guard,
                        )
                        check_focus_xy((self.settings.photo_x, self.settings.photo_y), guard)
                        result, final_firmware = recovery_readback()
                        if (firmware != final_firmware
                            or before["current_readback"]["z_known"] != result["current_readback"]["z_known"]
                            or abs(before["current_readback"]["z_mm"] - result["current_readback"]["z_mm"]) > .05):
                            raise MachineError("Ender state changed during XY recovery; reference was not authorized")
                        result["xy_recovery"] = home
                        result["transcript"] = before["transcript"] + result["transcript"]
                    else:
                        result = execute_focus("status" if action == "recover" else action)
                    result["action"] = action
                    if action in {"reference", "lift_home_reference"}:
                        self._z_retention_reason = "Fresh Z reference established; a clean idle exit can save it"
                    result["xy_recovery_available"] = xy_recovery_available()
                    result["z_retention"] = self._retained_z_status()
                    with guard():
                        return result
            except BaseException as exc:
                # A rejected bound/selection before any move loses focus
                # authority, but does not make the controller's healthy Z
                # coordinate unknown or prevent its existing clearance return.
                self._invalidate_retained_z(
                    "Focus operation failed; reference Z again",
                    require_reference=motion_started or not isinstance(exc, SafetyError),
                )
                if action in {"status", "recover"} and isinstance(exc, MachineError) and not motion_started:
                    # Cancellation is never turned into a successful diagnostic
                    # result. Other failures expose saved settings, not stale Z.
                    with guard(require_secondary=False):
                        pass
                    probe.owner.close()
                    return unavailable(exc)
                if motion_started and self.operation_generation() == epoch:
                    self.request_stop(_recover=False)
                raise
            finally:
                self._z_probe_active = False
                self._focus_operation_active = False

    def mainboard_control(
        self, action: str, value: int | float | None = None, *, confirmed: bool = False,
        _connection_alive: Callable[[], bool] | None = None,
    ) -> dict[str, Any]:
        """Exclusive typed fan / Z controls; the Pi retains the sole serial owner."""
        validate_control(action, value, confirmed)
        if action == "fan1" and self.cpu_cooling_enabled:
            if value != 0:
                raise SafetyError("FAN1 is owned by automatic CPU cooling; disable E3_CPU_COOLING to use manual ON")
            if self._secondary_air_assist is not None:
                self._cpu_cooling_session = (self._secondary_air_assist.owner.generation, -1)
        moving = action in {"z", "z_jog"}
        if action == "z_max" and self._mainboard_z_limits.path is None:
            raise MachineError("Persistent Z limits are unavailable in this process; update the E3 node")
        epoch = self._operation_stop_epoch()
        with self._manual_home_command_scope():
            if moving and self._laser_focus.z_reference_required:
                raise SafetyError("Reference the border again before moving Z")
            if moving and self._laser_focus.xy_recovery_pending_reference:
                raise SafetyError("Reference the border after XY recovery before moving Z")
            self._require_safety_configuration()
            if self.hardware_enabled is not True:
                raise SafetyError("Mainboard controls require hardware authority")
            if moving and self.settings.allow_motion is not True:
                raise SafetyError("Z movement requires machine.allow_motion")
            session = self._require_session()
            if self._job.running or self.armed:
                raise SafetyError("Mainboard controls require an idle machine and disarmed laser")
            if self._secondary_air_assist is None:
                raise MachineError("Configure the shared Creality connection first")
            owner = self._secondary_air_assist.owner
            if not owner.ready:
                raise MachineError("The shared Creality connection must already be initialized")
            deadline = time.monotonic() + 30

            @contextmanager
            def guard():
                with self._secondary_write_gate, self._stop_epoch_lock:
                    if self._stop_epoch != epoch or not self._same_controller_session(self._session, session):
                        raise MachineError("Mainboard operation cancelled or session changed")
                    if time.monotonic() >= deadline:
                        raise MachineError("Mainboard operation exceeded its time limit")
                    if _connection_alive is not None and not _connection_alive():
                        raise MachineError("Mainboard monitoring connection was lost")
                    yield

            if action in {"z", "z_jog", "fan1", "fan2"}:
                self.send_command("M5", _internal_motion=True, _expected_stop_epoch=epoch)
            if moving:
                self.discard_retained_z("Manual Z positioning requires a new focus reference",
                                        require_reference=False)
                if self._z_probe is not None:
                    self._z_probe.invalidate()
                self._z_probe_result = None
                self._z_probe_active = True
            try:
                with owner._lock:
                    result = control_mainboard(
                        owner, action, value, confirmed=confirmed, guard=guard,
                        on_failure=lambda: self.request_stop(_recover=False),
                        max_z_mm=self.settings.mainboard_max_z_mm,
                    )
                    if action == "z_max":
                        self.discard_retained_z("Z maximum changed; reference the border again",
                                                require_reference=False)
                        maximum = validate_max_z(value)
                        if result["z_known"] and result["z_mm"] > maximum:
                            raise SafetyError("Maximum Z cannot be below the current acknowledged Z position")
                        with guard():
                            pass
                        # Disk flush may stall. Keep it outside the STOP/write
                        # gates; ordinary operations remain serialized by the
                        # owner/manual scope. A completed save is authoritative
                        # even if STOP arrived during fsync, so publish its value
                        # before rejecting the cancelled/stale observation.
                        self._mainboard_z_limits.save(maximum)
                        self.settings.mainboard_max_z_mm = maximum
                        with guard():
                            pass
                        result["max_z_mm"] = maximum
                    result["max_z_persistent"] = self._mainboard_z_limits.path is not None
                    return result
            except Exception:
                if action in {"z", "z_jog", "fan1", "fan2"} and self.operation_generation() == epoch:
                    self.request_stop(_recover=False)
                raise
            finally:
                if moving:
                    self._z_probe_active = False

    def probe_pin(
        self, pin_action: str, *, confirmed: bool = False,
        _connection_alive: Callable[[], bool] | None = None,
    ) -> dict[str, Any]:
        """Operator-triggered pin inspection; never homes or moves an axis."""
        if type(pin_action) is not str or pin_action not in {"inspect", "deploy", "stow"}:
            raise SafetyError("Pin action must be inspect, deploy or stow")
        if type(confirmed) is not bool:
            raise SafetyError("Pin clearance confirmation must be an exact boolean")
        if pin_action != "inspect" and not confirmed:
            raise SafetyError("Confirm 10 mm clearance below the pin and laser unable to emit")
        epoch = self._operation_stop_epoch()
        with self._manual_home_command_scope():
            self._require_safety_configuration()
            if self.hardware_enabled is not True:
                raise SafetyError("Pin diagnostics require hardware authority")
            if pin_action != "inspect" and self.settings.allow_motion is not True:
                raise SafetyError("Pin actuation requires machine.allow_motion")
            session = self._require_session()
            if self._job.running or self.armed:
                raise SafetyError("Pin diagnostics require an idle machine and disarmed laser")
            if self._secondary_air_assist is None:
                raise MachineError("The shared Creality controller is not configured")
            owner = self._secondary_air_assist.owner
            deadline = time.monotonic() + 20.0

            @contextmanager
            def guard():
                with self._secondary_write_gate, self._stop_epoch_lock:
                    if self._stop_epoch != epoch or not self._same_controller_session(self._session, session):
                        raise MachineError("Pin diagnostic cancelled or controller session changed")
                    if time.monotonic() >= deadline:
                        raise MachineError("Pin diagnostic exceeded its 20-second limit")
                    if _connection_alive is not None and not _connection_alive():
                        raise MachineError("Pin diagnostic monitoring connection was lost")
                    yield

            self.discard_retained_z("Probe pin inspection requires a new focus reference",
                                    require_reference=False)
            if self._z_probe is not None:
                self._z_probe.invalidate()
            self._z_probe_result = None
            try:
                with guard():
                    pass
                self.send_command("M5", _internal_motion=True, _expected_stop_epoch=epoch)
                # No axis command is in this diagnostic. Uncertain ACKs close
                # the existing owner without M112, reopening, or an automatic
                # pin action. Hold its lock through the acknowledged fan cache.
                with owner._lock:
                    owner._execute_acknowledged(
                        "M106 S0", write_guard=guard, allow_open=False, timeout=3.0,
                        on_failure=lambda: None, interrupt_on_failure=False,
                    )
                    owner._secondary_fan_enabled = False
                result = run_pin_diagnostic(owner, pin_action, guard, lambda: None)
                result["off_commands_acknowledged"] = ["M5", "M106 S0"]
                with guard():
                    LOGGER.info("Probe pin diagnostic: %s", json.dumps(result, ensure_ascii=True))
                    return result
            except Exception as exc:
                detail = (
                    json.dumps(exc.diagnostic, ensure_ascii=True)
                    if isinstance(exc, ProbePinDiagnosticError) else str(exc)[:512]
                )
                LOGGER.warning("Probe pin diagnostic %s failed: %s", pin_action, detail)
                raise

    def probe_z(
        self, operation: str, *, confirmed: bool,
        clearance_z_mm: float = 20.0, support_height_mm: float = 0.0,
        _connection_alive: Callable[[], bool] | None = None,
    ) -> dict[str, Any]:
        """Admit a probe operation or the separate operator native homing test.

        The exact existing Creality owner also serves Air Assist. No primary XY
        movement occurs here; Home / park and Jog retain their existing paths.
        """
        native_operation = type(operation) is str and operation in {"native_test", "native_reference", "native_measure"}
        if _PROBE_SUSPENSION_REASON and not native_operation:
            raise SafetyError(_PROBE_SUSPENSION_REASON)
        if type(operation) is not str or operation not in {"reference", "measure", "native_test", "native_reference", "native_measure"}:
            raise SafetyError("Unknown probe operation")
        if confirmed is not True:
            raise SafetyError("Confirm the solid probe surface, disconnected Creality XY and Z clearance")
        clearance = finite_number(clearance_z_mm, "Z clearance", 20, 80)
        support = finite_number(support_height_mm, "Honeycomb height", -20, 20)
        if native_operation and clearance != 20.0:
            raise SafetyError("The native cycle test uses a 5 mm initial lift and fixed Z 20 mm final clearance")
        epoch = self._operation_stop_epoch()
        with self._manual_home_command_scope():
            self._laser_focus.invalidate()
            self._require_safety_configuration()
            if self.hardware_enabled is not True or self.settings.allow_motion is not True:
                raise SafetyError("Probe motion requires hardware authority and machine.allow_motion")
            session = self._require_session()
            probe = self._z_probe
            if probe is None:
                raise MachineError("Configure the Pi-owned secondary Creality connection before probing")
            if self._job.running or self.armed:
                raise SafetyError("Probing requires an idle machine and disarmed laser")
            if (
                self._controller_state is not ControllerState.READY_MOTION
                or not self._coordinate_reference_ready
                or self._coordinate_reference_session_generation != session.generation
                or self._jog_position_mm is None
            ):
                raise SafetyError("Home / park must establish the primary XY position before probing")
            position = self._jog_position_mm
            if not self.settings.work_area.contains(*position):
                raise SafetyError("The current probe carriage position is outside the configured work area")
            if operation in {"reference", "native_test", "native_reference"} and any(
                abs(actual - expected) > 0.01
                for actual, expected in zip(
                    position, (self.settings.photo_x, self.settings.photo_y), strict=True
                )
            ):
                raise SafetyError("Return to Home / park over the black border before referencing Z")
            if operation in {"measure", "native_measure"} and probe.reference is None:
                raise SafetyError("Reference the border before measuring material")
            if operation in {"measure", "native_measure"} and probe.reference is not None and (
                clearance != probe.reference.clearance_z_mm
                or support != probe.reference.support_height_mm
            ):
                raise SafetyError("Probe clearance or honeycomb offset changed; reference the border again")
            if self._uses_grbl_coordinate_state():
                self._verify_grbl_coordinate_state()
            deadline = time.monotonic() + 110.0

            @contextmanager
            def guard():
                with self._secondary_write_gate, self._stop_epoch_lock:
                    if self._stop_epoch != epoch:
                        raise MachineError("Probing was cancelled by software STOP")
                    if time.monotonic() >= deadline:
                        raise MachineError("Probe operation exceeded its 110-second limit")
                    if _connection_alive is not None and not _connection_alive():
                        raise MachineError("Probe monitoring connection was lost")
                    if not self._same_controller_session(self._session, session):
                        raise MachineError("Primary controller session changed during probing")
                    yield

            self.send_command("M5", _internal_motion=True, _expected_stop_epoch=epoch)
            self.discard_retained_z("Native probing changes the Z datum; reference focus again")
            self._z_probe_result = None
            self._z_probe_active = not native_operation
            if native_operation:
                probe.native_motion_started = False

            def native_motion_start():
                self._z_probe_active = True
            try:
                with guard():
                    pass
                with probe.owner._lock:
                    maximum = validate_max_z(self.settings.mainboard_max_z_mm)
                    if clearance > maximum:
                        raise SafetyError("Probe clearance exceeds the configured maximum Z")
                    current_z = parse_position(probe.owner._execute_acknowledged(
                        "M114", allow_open=False, timeout=3, write_guard=guard,
                    ))
                    if current_z > maximum:
                        raise SafetyError("Current Z exceeds the configured maximum; probing was not started")
                    if operation in {"native_test", "native_reference"} and current_z + 5 > maximum:
                        raise SafetyError("The native probe's 5 mm initial lift exceeds the configured maximum Z")
                    if operation == "native_test":
                        result = probe.native_cycle_test(guard=guard, on_motion_start=native_motion_start)
                    elif operation == "native_reference":
                        result = probe.native_reference(
                            support_height_mm=support, primary_generation=session.generation,
                            stop_epoch=epoch, carriage_xy_mm=position, guard=guard,
                            on_motion_start=native_motion_start,
                        )
                    elif operation == "native_measure":
                        result = probe.native_measure(
                            primary_generation=session.generation, stop_epoch=epoch,
                            carriage_xy_mm=position, guard=guard, on_motion_start=native_motion_start,
                        )
                    elif operation == "reference":
                        result = probe.establish_reference(
                            clearance_z_mm=clearance, support_height_mm=support,
                            primary_generation=session.generation, stop_epoch=epoch,
                            carriage_xy_mm=position, guard=guard,
                        )
                    else:
                        result = probe.measure(
                            primary_generation=session.generation, stop_epoch=epoch,
                            carriage_xy_mm=position, guard=guard,
                        )
                self.send_command("M5", _internal_motion=True, _expected_stop_epoch=epoch)
                with guard():
                    self._z_probe_result = result
                if native_operation:
                    LOGGER.info("Native probe cycle test: %s", json.dumps(result, ensure_ascii=True))
                return result
            except BaseException as exc:
                probe.invalidate()
                self._z_probe_result = None
                for entry in probe.transcript:
                    self._append_log("Z PROBE", json.dumps(entry))
                    LOGGER.warning("Probe failure transcript: %s", json.dumps(entry, ensure_ascii=True))
                self._append_log("ERROR", f"Probe failed: {exc}")
                LOGGER.warning(
                    "Probe operation=%s failed motion_started=%s detail=%s",
                    operation, self._z_probe_active, str(exc)[:512],
                )
                if self.operation_generation() == epoch and (
                    not native_operation or probe.native_motion_started
                ):
                    self.request_stop(_recover=False)
                raise
            finally:
                self._z_probe_active = False

    def jog(self, dx_mm: float, dy_mm: float, feed_mm_min: float, *, full_control: bool = False) -> dict[str, Any]:
        """Make one laser-off XY move from the last trusted jog pose.

        Home / park establishes the starting pose.  Incremental requests are
        converted to absolute moves so controller modal state cannot change
        their meaning. Only explicit full control permits targets outside the work area.
        Any attempted jog move invalidates the cached pose until the planner
        confirms completion.
        """

        if type(full_control) is not bool:
            raise SafetyError("Full control must be an exact boolean")
        values = {
            "X jog distance": dx_mm,
            "Y jog distance": dy_mm,
            "Jog feed": feed_mm_min,
        }
        invalid_types = [
            label for label, value in values.items() if type(value) not in {int, float}
        ]
        if invalid_types:
            raise SafetyError(
                "Jog distances and feed must be finite numbers: "
                + ", ".join(invalid_types)
            )
        finite = {label: float(value) for label, value in values.items()}
        invalid = [label for label, value in finite.items() if not math.isfinite(value)]
        if invalid:
            raise SafetyError(
                "Jog distances and feed must be finite numbers: " + ", ".join(invalid)
            )
        dx = finite["X jog distance"]
        dy = finite["Y jog distance"]
        feed = finite["Jog feed"]
        if dx == 0.0 and dy == 0.0:
            raise SafetyError("Jog distance must move X or Y")
        if feed <= 0.0:
            raise SafetyError("Jog feed must be positive")

        operation_stop_epoch = self._operation_stop_epoch()
        with self._command_lock, preserve_through_park(self, lift=False):
            with self._stop_epoch_lock:
                if self._stop_epoch != operation_stop_epoch:
                    raise MachineError("Jog was cancelled by software STOP")
            self._require_safety_configuration()
            if self.settings.allow_motion is not True:
                raise SafetyError("Jogging is disabled in machine.allow_motion")
            if feed > float(self.settings.max_travel_feed_mm_min):
                raise SafetyError(
                    f"Jog feed F{feed:g} exceeds the configured travel ceiling of "
                    f"{float(self.settings.max_travel_feed_mm_min):g} mm/min"
                )
            controller_session = self._require_session()
            if self._job.running:
                raise MachineError("Cannot jog while a controller job is running")
            if self.armed:
                raise SafetyError("Disarm laser control before jogging")
            with self._lock:
                motion_ready = bool(
                    self._controller_state is ControllerState.READY_MOTION
                    and self._coordinate_reference_ready
                    and self._coordinate_reference_session_generation
                    == controller_session.generation
                )
            if not motion_ready or self._jog_position_mm is None:
                raise SafetyError(
                    "Home / park must complete before jogging so the current XY position is known"
                )
            if self._uses_grbl_coordinate_state():
                self._verify_grbl_coordinate_state()

            if self._laser_focus.requires_clearance:
                raise SafetyError("Return Z to the selected focus clearance before XY jogging")
            current_x, current_y = self._jog_position_mm
            target_x = round(current_x + dx, 3)
            target_y = round(current_y + dy, 3)
            if not full_control and not self.settings.work_area.contains(target_x, target_y):
                raise SafetyError("Jog target is outside the configured work area")
            if target_x == current_x and target_y == current_y:
                raise SafetyError("Jog distance is below the 0.001 mm controller resolution")

            transcript: list[dict[str, Any]] = []

            def execute(command: str, timeout: float | None = None) -> None:
                responses = self.send_command(
                    command,
                    timeout=(
                        max(_PHOTO_COMMAND_ACK_TIMEOUT_SECONDS, self.settings.read_timeout)
                        if timeout is None
                        else timeout
                    ),
                    _internal_motion=True,
                    _expected_stop_epoch=operation_stop_epoch,
                )
                transcript.append({"command": command, "responses": responses})

            self._laser_focus.clear_surface()
            execute("M5")
            execute("G21")
            execute("G90")
            with self._stop_epoch_lock:
                if self._stop_epoch != operation_stop_epoch:
                    raise MachineError("Jog was cancelled by software STOP")
                # From this point the controller may accept motion.  Do not
                # expose the old position during the command/ACK window.
                self._jog_position_mm = None
            execute(f"G1 X{target_x:.3f} Y{target_y:.3f} F{feed:.3f}")
            idle_responses = self._wait_for_motion_complete(
                timeout=120.0,
                expected_stop_epoch=operation_stop_epoch,
            )
            with self._stop_epoch_lock, self._lock:
                if self._stop_epoch != operation_stop_epoch:
                    raise MachineError("Jog was cancelled by software STOP")
                if (
                    not self._same_controller_session(
                        self._session,
                        controller_session,
                    )
                    or self._controller_state is not ControllerState.READY_MOTION
                    or self._coordinate_reference_session_generation
                    != controller_session.generation
                ):
                    raise MachineError(
                        "Controller command state became untrusted during jogging; "
                        "a fresh synchronized session and explicit Home are required"
                    )
                self._jog_position_mm = (target_x, target_y)
            return {
                "position": {"x": target_x, "y": target_y},
                "delta": {"x": dx, "y": dy},
                "feed_mm_min": feed,
                "transcript": transcript,
                "idle_responses": idle_responses,
            }

    def _validate_stream_line(
        self, line: str, *, commands: AirAssistCommands | None = None,
        resolved: bool = False,
    ) -> tuple[list[Any], set[int], set[int]]:
        if len(line) > 256:
            raise SafetyError("Single streamed G-code line exceeds 256 characters")
        if not resolved:
            commands = self._resolved_air_assist_commands()
        air_assist_kind = self._air_assist_command_kind(line, commands=commands, resolved=True)
        if (
            air_assist_kind is not None
            and commands is not None
            and commands.target is AirAssistTarget.PI_SECONDARY
        ):
            return [], set(), set()
        try:
            words = parse_words(line, require_full_match=True)
        except ValueError as exc:
            raise SafetyError(str(exc)) from exc
        if not words:
            raise SafetyError("Executable G-code line contains no supported words")
        g_codes = self._codes(words, "G")
        m_codes = self._codes(words, "M")
        auxiliary_m_codes = m_codes.intersection({8, 9, 106, 107})
        if auxiliary_m_codes and air_assist_kind is None:
            raise SafetyError(
                "Streamed air-assist command does not match the exact configured output"
            )
        letters = {word.letter for word in words}
        allowed_letters = _STREAM_LETTERS | ({"P"} if air_assist_kind is not None else set())
        unsupported = letters - allowed_letters
        if unsupported:
            raise SafetyError(f"Unsupported G-code word(s): {', '.join(sorted(unsupported))}")
        if any(word.letter in {"G", "M"} and abs(word.value - round(word.value)) >= 1e-9 for word in words):
            raise SafetyError("G and M codes must be whole numbers")
        if len(g_codes) > 1 or len(m_codes) > 1 or (g_codes and m_codes):
            raise SafetyError("Each streamed line may contain only one G code or one M code")
        if auxiliary_m_codes:
            return words, g_codes, m_codes
        if not g_codes.issubset(_STREAM_G_CODES):
            raise SafetyError(f"Unsupported streamed G code: {sorted(g_codes - _STREAM_G_CODES)}")
        if not m_codes.issubset(_STREAM_M_CODES):
            raise SafetyError(f"Unsupported streamed M code: {sorted(m_codes - _STREAM_M_CODES)}")

        counts: dict[str, int] = {}
        values: dict[str, float] = {}
        for word in words:
            counts[word.letter] = counts.get(word.letter, 0) + 1
            values[word.letter] = word.value
        for letter in ("G", "M", "X", "Y", "F", "S"):
            if counts.get(letter, 0) > 1:
                raise SafetyError(f"Duplicate {letter} word on streamed line")
        if "F" in values and values["F"] <= 0:
            raise SafetyError("Feed rate must be positive")
        if "F" in values and not math.isfinite(values["F"]):
            raise SafetyError("Feed rate must be finite")
        if "S" in values and not 0 <= values["S"] <= self.laser_settings.power_max:
            raise SafetyError(f"S power must be between 0 and {self.laser_settings.power_max}")

        if g_codes in ({0}, {1}):
            if "X" not in values and "Y" not in values:
                raise SafetyError("G0/G1 line must contain X and/or Y")
            if "F" not in values:
                raise SafetyError("Every G0/G1 line must include an explicit F feed rate")
            maximum_feed = (
                self.settings.max_travel_feed_mm_min
                if g_codes == {0}
                else self.settings.max_work_feed_mm_min
            )
            if values["F"] > maximum_feed:
                motion = "travel" if g_codes == {0} else "work"
                raise SafetyError(
                    f"{motion.capitalize()} feed F{values['F']:g} exceeds the "
                    f"configured {motion} ceiling of {maximum_feed:g} mm/min"
                )
            allowed_motion_letters = {"G", "X", "Y", "F"}
            if g_codes == {1}:
                allowed_motion_letters.add("S")
            if any(word.letter not in allowed_motion_letters for word in words):
                raise SafetyError(
                    "Only X, Y, F, and bounded inline S on G1 are permitted "
                    "on streamed motion lines"
                )
        elif g_codes in ({21}, {90}):
            if len(words) != 1:
                raise SafetyError("G21 and G90 must be standalone lines")
        elif m_codes in ({3}, {4}):
            if counts.get("S", 0) != 1 or len(words) != 2:
                raise SafetyError("M3/M4 must include exactly one S value on the same line")
        elif m_codes == {5}:
            if len(words) != 1:
                raise SafetyError("M5 must be a standalone line")
        else:
            raise SafetyError("Unsupported streamed G-code line")
        return words, g_codes, m_codes

    def _configured_guarded_output_polygon(self) -> ConvexPolygon | None:
        configured = self.laser_settings.guarded_output_polygon_mm
        if configured is None:
            return None
        try:
            return normalize_convex_polygon(
                configured,
                label="laser.guarded_output_polygon_mm",
            )
        except ValueError as exc:
            raise SafetyError(str(exc)) from exc

    def _resolve_guarded_output_polygon(
        self,
        requested: tuple[tuple[float, float], ...] | None,
    ) -> ConvexPolygon | None:
        if requested is None:
            return None
        configured = self._configured_guarded_output_polygon()
        if configured is None:
            raise SafetyError(
                "A support-bound output polygon was requested, but none is configured"
            )
        try:
            normalized = normalize_convex_polygon(
                requested,
                label="guarded output polygon",
            )
        except ValueError as exc:
            raise SafetyError(str(exc)) from exc
        if normalized != configured:
            raise SafetyError(
                "The requested guarded output polygon does not match the configured authority"
            )
        return normalized

    def _analyze_program(
        self,
        text: str,
        guarded_output_polygon_mm: ConvexPolygon | None = None,
    ) -> tuple[list[str], bool]:
        self._require_safety_configuration()
        guarded_polygon = self._resolve_guarded_output_polygon(
            guarded_output_polygon_mm
        )
        air_assist_commands = self._resolved_air_assist_commands()
        lines: list[str] = []
        for raw_line_number, raw_line in enumerate(text.splitlines(), start=1):
            instruction = raw_line.strip()
            if instruction.startswith("E3"):
                raster_directive = parse_raster_boundary(instruction)
                if raster_directive is not None:
                    lines.append(raster_directive.directive)
                    continue
                if instruction.startswith(MATERIAL_SURFACE_PREFIX):
                    parse_material_surface(instruction)
                    lines.append(instruction)
                    continue
            try:
                air_assist_kind = self._air_assist_command_kind(
                    instruction,
                    commands=air_assist_commands,
                    resolved=True,
                )
            except SafetyError as exc:
                raise SafetyError(
                    f"Line {raw_line_number}: invalid E3 air-assist instruction: {exc}"
                ) from exc
            if (
                air_assist_kind is not None
                and air_assist_commands is not None
                and air_assist_commands.target is AirAssistTarget.PI_SECONDARY
            ):
                lines.append(instruction)
                continue
            cleaned = strip_comment(raw_line)
            if cleaned:
                lines.append(cleaned)
        if not lines:
            raise SafetyError("G-code program is empty")
        if len(lines) > MAX_STREAM_COMMANDS:
            raise SafetyError(
                f"G-code program exceeds the {MAX_STREAM_COMMANDS:,}-line limit"
            )

        raster_boundary = program_raster_boundary(lines)
        if raster_boundary is not None:
            if self.settings.protocol == "marlin":
                raise SafetyError("Raster travel envelopes require GRBL with verified zero XY work offsets; Marlin is not supported")
            envelope = require_verified_raster_travel(self.settings.raster_travel_envelope)
            raster_boundary.require_matches_envelope(
                envelope,
                (float(self.laser_settings.spot_offset_x_mm),
                 float(self.laser_settings.spot_offset_y_mm)),
            )
            for point in raster_boundary.engraving_polygon_mm:
                allowed = (
                    convex_polygon_contains_normalized(point, guarded_polygon)
                    if guarded_polygon is not None
                    else self.settings.work_area.contains(*point, self.laser_settings.boundary_margin_mm)
                )
                if not allowed:
                    raise SafetyError("Raster engraving surface extends outside the configured guarded output authority")
            raster_boundary.require_travel_point(
                (float(self.settings.photo_x), float(self.settings.photo_y)),
                label="Initial Home / park transfer",
            )

        raster_contains = (prepared_convex_polygon_contains(raster_boundary.engraving_polygon_mm)
                           if raster_boundary is not None else None)
        guarded_contains = (prepared_convex_polygon_contains(guarded_polygon)
                            if guarded_polygon is not None else None)
        last_powered_point: tuple[float, float, float, float] | None = None

        def require_powered_point(px: float, py: float, line_number: int) -> None:
            nonlocal last_powered_point
            assert raster_boundary is not None
            spot = (px + float(self.laser_settings.spot_offset_x_mm),
                    py + float(self.laser_settings.spot_offset_y_mm))
            point_key = (px, py, *spot)
            # Only reuse a successful proof under the two fixed polygons in
            # this analysis. Include the physical spot so changed offsets cannot
            # reuse it; the mutable legacy work-area predicate is never cached.
            if guarded_contains is not None and point_key == last_powered_point:
                return
            assert raster_contains is not None
            if not raster_contains(spot):
                raster_boundary.require_powered_point(spot, label=f"Line {line_number}")
            for point, kind in (((px, py), "controller"), (spot, "physical beam")):
                if kind == "physical beam" and spot == (px, py):
                    continue  # The identical guarded point just passed.
                allowed = (
                    guarded_contains(point)
                    if guarded_contains is not None
                    else self.settings.work_area.contains(*point, self.laser_settings.boundary_margin_mm)
                )
                if not allowed:
                    raise SafetyError(f"Line {line_number}: powered {kind} point lies outside the configured guarded output authority")
            last_powered_point = point_key

        has_operation_focus = any(operation_focus_mode(line) is not None for line in lines)
        selected_focus_mode = None
        job_focus_id = program_binding(lines)
        material_surface_binding(lines)
        seen_mm = False
        seen_absolute = False
        seen_initial_m5 = False
        laser_on = False
        air_assist_on = False
        seen_air_assist_command = False
        air_interval_had_powered_motion = False
        last_air_assist_kind: str | None = None
        requires_laser_authorization = False
        position_established = False
        x: float | None = None
        y: float | None = None
        last_m_code: int | None = None
        last_line_is_m5 = False

        for index, line in enumerate(lines, start=1):
            # Application metadata cannot begin with a G/M command. Avoid
            # probing every raster move through three separate directive parsers.
            application_line = line.startswith("E3")
            if application_line:
                if parse_raster_boundary(line) is not None:
                    if position_established or requires_laser_authorization:
                        raise SafetyError("E3RASTER boundary must occur before any motion or laser enable")
                    last_line_is_m5 = False
                    continue
            if index % 1024 == 0:
                # Give status/STOP workers a turn during CPU-heavy validation.
                time.sleep(0)
            if application_line:
                if focus_binding_id(line) is not None or line.startswith(MATERIAL_SURFACE_PREFIX):
                    continue
                focus_mode = operation_focus_mode(line)
                if focus_mode is not None:
                    if not (seen_mm and seen_absolute and seen_initial_m5 and last_line_is_m5) or laser_on:
                        raise SafetyError("Operation focus requires G21, G90 and an immediately preceding M5")
                    selected_focus_mode = focus_mode
                    last_line_is_m5 = False
                    continue
            raster_motion = self._raster_motion_values(line)
            if raster_motion is None:
                words, g_codes, m_codes = self._validate_stream_line(
                    line, commands=air_assist_commands, resolved=True,
                )
                values = {word.letter: word.value for word in words}
                g_code = next(iter(g_codes), None)
                m_code = next(iter(m_codes), None)
                motion_x, motion_y, power = values.get("X"), values.get("Y"), values.get("S")
                air_assist_kind = self._air_assist_command_kind(
                    line, commands=air_assist_commands, resolved=True,
                )
            else:
                g_code, motion_x, motion_y, power = raster_motion
                m_code = None
                air_assist_kind = None
            last_line_is_m5 = m_code == 5
            # The strict stream parser above already checks feeds, power and
            # syntax. Do not reparse each line through the manual/runtime path.
            # Preflight needs static hardware gates, not live arming authority.
            requests_motion = g_code in (0, 1)
            requests_laser = m_code in (3, 4) or (power is not None and power > 0)
            if requests_motion and self.settings.allow_motion is not True:
                raise SafetyError(f"Line {index}: Motion commands are disabled in machine.allow_motion")
            if (requests_motion or requests_laser or air_assist_kind is not None) and self.hardware_enabled is not True:
                raise SafetyError(f"Line {index}: Hardware control is not enabled for this process")

            if g_code == 21:
                seen_mm = True
            elif g_code == 90:
                seen_absolute = True
            elif requests_motion:
                if not seen_mm or not seen_absolute:
                    raise SafetyError(f"Line {index}: G21 and G90 must appear before motion")
                if not seen_initial_m5:
                    raise SafetyError(f"Line {index}: M5 must appear before the first motion")
                if power is not None:
                    if g_code != 1 or last_m_code not in {3, 4}:
                        raise SafetyError(
                            f"Line {index}: inline S is allowed only on G1 after M3/M4"
                        )
                    requires_laser_authorization = True
                    laser_on = power > 0
                if x is None or y is None:
                    if motion_x is None or motion_y is None:
                        raise SafetyError(f"Line {index}: the first move must establish both X and Y")
                new_x = x if motion_x is None else motion_x
                new_y = y if motion_y is None else motion_y
                assert new_x is not None and new_y is not None
                has_xy_displacement = (
                    air_assist_on
                    and laser_on
                    and x is not None
                    and y is not None
                    and math.hypot(new_x - x, new_y - y)
                    > _NONZERO_OUTPUT_MOTION_EPSILON_MM
                )
                # Raster travel has its own envelope; powered raster endpoints
                # are checked by require_powered_point below. Do not compute
                # these legacy-area predicates when their results are unused.
                controller_allowed = raster_boundary is not None or (
                    convex_polygon_contains_normalized(
                        (new_x, new_y), guarded_polygon
                    )
                    if guarded_polygon is not None
                    else self.settings.work_area.contains(
                        new_x,
                        new_y,
                        self.laser_settings.boundary_margin_mm,
                    )
                )
                if raster_boundary is not None:
                    if raster_boundary.travel_surface_polygon_mm is None:
                        # The preceding endpoint (or initial park) already
                        # passed this same immutable convex rectangle.
                        raster_boundary.require_travel_point((new_x, new_y), label=f"Line {index}")
                    else:
                        # The rectangle/surface union need not be convex. Check
                        # the complete segment, including the planned approach.
                        start = ((x, y) if x is not None and y is not None else
                                 (float(self.settings.photo_x), float(self.settings.photo_y)))
                        raster_boundary.require_travel_segment(start, (new_x, new_y), label=f"Line {index}")
                    if laser_on:
                        if x is None or y is None:
                            raise SafetyError("Powered raster movement requires an established start position")
                        require_powered_point(x, y, index)
                        require_powered_point(new_x, new_y, index)
                if raster_boundary is None and not controller_allowed:
                    raise SafetyError(
                        f"Line {index}: G-code point X{new_x:.3f} Y{new_y:.3f} "
                        "lies outside the configured guarded output authority"
                    )
                if raster_boundary is None:
                    spot_x = new_x + float(self.laser_settings.spot_offset_x_mm)
                    spot_y = new_y + float(self.laser_settings.spot_offset_y_mm)
                    spot_allowed = (
                        convex_polygon_contains_normalized(
                            (spot_x, spot_y), guarded_polygon
                        )
                        if guarded_polygon is not None
                        else self.settings.work_area.contains(
                            spot_x,
                            spot_y,
                            self.laser_settings.boundary_margin_mm,
                        )
                    )
                    if not spot_allowed:
                        raise SafetyError(
                            f"Line {index}: physical laser spot X{spot_x:.3f} "
                            f"Y{spot_y:.3f} lies outside the configured guarded output authority"
                        )
                if g_code == 0 and laser_on:
                    raise SafetyError(f"Line {index}: rapid G0 motion is blocked while the laser is enabled")
                x, y = new_x, new_y
                position_established = True
                if (
                    g_code == 1
                    and has_xy_displacement
                    and laser_on
                    and air_assist_on
                ):
                    air_interval_had_powered_motion = True

            if m_code in (3, 4):
                if has_operation_focus and selected_focus_mode is None:
                    raise SafetyError("Select operation focus before laser enable")
                if not seen_mm or not seen_absolute or not seen_initial_m5:
                    raise SafetyError(f"Line {index}: G21, G90, and an initial M5 are required before laser enable")
                if not position_established:
                    raise SafetyError(
                        f"Line {index}: an absolute XY move with the laser off "
                        "is required before laser enable"
                    )
                requires_laser_authorization = True
                assert power is not None
                laser_on = power > 0
                if raster_boundary is not None and laser_on:
                    assert x is not None and y is not None
                    require_powered_point(x, y, index)
                last_m_code = m_code
            elif m_code == 5:
                laser_on = False
                seen_initial_m5 = True
                last_m_code = 5

            if air_assist_kind is not None:
                if not seen_mm or not seen_absolute or not seen_initial_m5:
                    raise SafetyError(
                        f"Line {index}: G21, G90, and an initial M5 are required "
                        "before air-assist commands"
                    )
                if not seen_air_assist_command and air_assist_kind != "off":
                    raise SafetyError(
                        f"Line {index}: the first air-assist command must establish OFF"
                    )
                if air_assist_kind == "on" and last_air_assist_kind == "on":
                    raise SafetyError(
                        f"Line {index}: duplicate air-assist {air_assist_kind.upper()} command"
                    )
                if air_assist_kind == "on":
                    if laser_on:
                        raise SafetyError(
                            f"Line {index}: air assist must be enabled while the laser is off"
                        )
                    if not position_established:
                        raise SafetyError(
                            f"Line {index}: establish an absolute XY position before enabling air assist"
                    )
                    air_assist_on = True
                    air_interval_had_powered_motion = False
                else:
                    if laser_on:
                        raise SafetyError(
                            f"Line {index}: M5 must disable the laser before air assist is disabled"
                        )
                    if air_assist_on and not air_interval_had_powered_motion:
                        raise SafetyError(
                            f"Line {index}: air-assist ON interval contained no powered work motion"
                        )
                    air_assist_on = False
                seen_air_assist_command = True
                last_air_assist_kind = air_assist_kind

        if not seen_mm or not seen_absolute:
            raise SafetyError("Program must explicitly set millimetres (G21) and absolute positioning (G90)")
        if not seen_initial_m5:
            raise SafetyError("Program must contain M5 before motion or laser commands")
        if laser_on or last_m_code != 5 or not last_line_is_m5:
            raise SafetyError("Program must end with a standalone M5 laser-off command")
        if air_assist_on:
            raise SafetyError("Program must disable air assist before its final M5")
        if job_focus_id is not None and not requires_laser_authorization:
            raise SafetyError("Measured job focus requires a powered job")
        return lines, requires_laser_authorization

    def _require_safety_configuration(self) -> None:
        try:
            parse_raster_travel_envelope(self.settings.raster_travel_envelope)
        except (TypeError, ValueError) as exc:
            raise SafetyError(str(exc)) from exc
        if type(self.settings.backend) is not str or self.settings.backend != "serial":
            raise SafetyError("Machine backend must be exactly 'serial'")
        if type(self.settings.protocol) is not str or self.settings.protocol not in {
            "auto",
            "grbl",
            "marlin",
        }:
            raise SafetyError("Machine protocol must be exactly auto, grbl, or marlin")
        self._resolved_air_assist_commands()

        boolean_values = {
            "machine.allow_motion": self.settings.allow_motion,
            "machine.home_before_photo": self.settings.home_before_photo,
            "machine.home_and_release_after_powered_job": (
                self.settings.home_and_release_after_powered_job
            ),
            "process.hardware_enabled": self.hardware_enabled,
            "process.laser_lockout": self.laser_lockout,
        }
        invalid_booleans = [
            label for label, value in boolean_values.items() if type(value) is not bool
        ]
        if invalid_booleans:
            raise SafetyError(
                "Machine safety gates must be exact booleans: "
                + ", ".join(invalid_booleans)
            )

        area = self.settings.work_area
        values = {
            "machine.work_area.x_min": area.x_min,
            "machine.work_area.x_max": area.x_max,
            "machine.work_area.y_min": area.y_min,
            "machine.work_area.y_max": area.y_max,
            "machine.max_travel_feed_mm_min": self.settings.max_travel_feed_mm_min,
            "machine.max_work_feed_mm_min": self.settings.max_work_feed_mm_min,
            "machine.read_timeout": self.settings.read_timeout,
            "machine.controller_startup_delay": self.settings.controller_startup_delay,
            "machine.photo_x": self.settings.photo_x,
            "machine.photo_y": self.settings.photo_y,
            "laser.boundary_margin_mm": self.laser_settings.boundary_margin_mm,
            "laser.spot_offset_x_mm": self.laser_settings.spot_offset_x_mm,
            "laser.spot_offset_y_mm": self.laser_settings.spot_offset_y_mm,
            "laser.travel_feed_mm_min": self.laser_settings.travel_feed_mm_min,
        }
        if self.settings.photo_z is not None:
            values["machine.photo_z"] = self.settings.photo_z
        invalid_numeric_types = [
            label for label, value in values.items() if type(value) not in {int, float}
        ]
        if invalid_numeric_types:
            raise SafetyError(
                "Machine safety settings must be finite numbers: "
                + ", ".join(invalid_numeric_types)
            )
        finite = {label: float(value) for label, value in values.items()}
        invalid = [label for label, value in finite.items() if not math.isfinite(value)]
        if invalid:
            raise SafetyError(
                "Machine safety settings must be finite numbers: " + ", ".join(invalid)
            )
        if (
            finite["machine.work_area.x_max"] <= finite["machine.work_area.x_min"]
            or finite["machine.work_area.y_max"] <= finite["machine.work_area.y_min"]
        ):
            raise SafetyError("Machine work-area bounds are invalid")
        if (
            finite["machine.max_travel_feed_mm_min"] <= 0
            or finite["machine.max_work_feed_mm_min"] <= 0
        ):
            raise SafetyError("Machine feed ceilings must be positive")
        if finite["machine.read_timeout"] <= 0:
            raise SafetyError("Machine read timeout must be positive")
        if finite["machine.controller_startup_delay"] < 0:
            raise SafetyError("Machine controller startup delay cannot be negative")
        arm_timeout = self.laser_settings.arm_timeout_seconds
        if type(arm_timeout) is not int or not 1 <= arm_timeout <= _MAX_ARM_TIMEOUT_SECONDS:
            raise SafetyError(
                "Laser arm timeout must be an integer from 1 through "
                f"{_MAX_ARM_TIMEOUT_SECONDS} seconds"
            )
        travel_feed = finite["laser.travel_feed_mm_min"]
        if travel_feed <= 0:
            raise SafetyError("Laser travel feed must be positive")
        if travel_feed > finite["machine.max_travel_feed_mm_min"]:
            raise SafetyError(
                "Laser travel feed exceeds the configured machine travel ceiling"
            )
        margin = finite["laser.boundary_margin_mm"]
        width = finite["machine.work_area.x_max"] - finite["machine.work_area.x_min"]
        height = finite["machine.work_area.y_max"] - finite["machine.work_area.y_min"]
        if margin < 0 or margin * 2 >= min(width, height):
            raise SafetyError("Laser boundary margin leaves no valid work area")
        if type(self.laser_settings.power_max) is not int or self.laser_settings.power_max <= 0:
            raise SafetyError("Laser power ceiling must be a positive integer")
        if type(self.settings.baudrate) is not int or self.settings.baudrate <= 0:
            raise SafetyError("Machine baud rate must be a positive integer")
        if (
            type(self.settings.grbl_step_idle_delay_ms) is not int
            or not 0 <= self.settings.grbl_step_idle_delay_ms < 255
        ):
            raise SafetyError("GRBL step idle delay must be an integer from 0 through 254")
        if type(self.settings.port) is not str or not self.settings.port.strip():
            raise SafetyError("Machine controller port must be a non-empty string")

    def validate_program(self, text: str) -> list[str]:
        return list(self.preflight_program(text).lines)

    def _program_safety_profile(
        self,
        guarded_output_polygon_mm: ConvexPolygon | None = None,
    ) -> tuple[Any, ...]:
        self._require_safety_configuration()
        area = self.settings.work_area
        air_assist = self._resolved_air_assist_commands()
        air_assist_profile = (
            None
            if air_assist is None
            else (
                air_assist.mode.value,
                air_assist.target.value,
                air_assist.protocol,
                air_assist.fan_index,
                air_assist.port,
                air_assist.baudrate,
                air_assist.on_commands,
                air_assist.off_commands,
                air_assist.mapping_digest,
            )
        )
        profile = (
            self.settings.backend,
            self.settings.protocol,
            self.settings.allow_motion,
            self.hardware_enabled,
            self.laser_lockout,
            self.settings.home_before_photo,
            self.settings.home_and_release_after_powered_job,
            float(area.x_min),
            float(area.x_max),
            float(area.y_min),
            float(area.y_max),
            float(self.laser_settings.boundary_margin_mm),
            float(self.laser_settings.spot_offset_x_mm),
            float(self.laser_settings.spot_offset_y_mm),
            int(self.laser_settings.power_max),
            float(self.settings.max_travel_feed_mm_min),
            float(self.settings.max_work_feed_mm_min),
            float(self.laser_settings.travel_feed_mm_min),
            self.laser_settings.arm_timeout_seconds,
            float(self.settings.photo_x),
            float(self.settings.photo_y),
            None if self.settings.photo_z is None else float(self.settings.photo_z),
            self._configured_guarded_output_polygon(),
            guarded_output_polygon_mm,
            air_assist_profile,
        )
        # Preserve the established wire policy when this feature is unconfigured.
        # A configured envelope always participates, even for a non-raster job.
        if self.settings.raster_travel_envelope is not None:
            profile += (parse_raster_travel_envelope(self.settings.raster_travel_envelope).digest,)
        return profile

    def preflight_program(
        self,
        text: str,
        *,
        guarded_output_polygon_mm: tuple[tuple[float, float], ...] | None = None,
    ) -> ValidatedProgram:
        guarded_polygon = self._resolve_guarded_output_polygon(
            guarded_output_polygon_mm
        )
        initial_profile = self._program_safety_profile(guarded_polygon)
        lines, requires_laser_authorization = self._analyze_program(
            text,
            guarded_polygon,
        )
        if self.laser_lockout and requires_laser_authorization:
            raise SafetyError(
                "Program contains laser-enable commands while process laser lockout is active"
            )
        if requires_laser_authorization:
            self._laser_focus.require_job_focus()
        if requires_laser_authorization and self._laser_focus.job_plan is not None and program_binding(lines) is None:
            lines.insert(0, "E3FOCUS " + self._laser_focus.job_plan["id"])
        canonical = "\n".join(lines).encode("utf-8")
        air_assist_commands = self._resolved_air_assist_commands()
        program = ValidatedProgram(
            lines=tuple(lines),
            digest=hashlib.sha256(canonical).hexdigest(),
            requires_laser_authorization=requires_laser_authorization,
            requires_motion=any(_program_line_contains_motion(line) for line in lines),
            safety_profile=self._program_safety_profile(guarded_polygon),
            air_assist_commands=air_assist_commands,
            guarded_output_polygon_mm=guarded_polygon,
        )
        if program.safety_profile != initial_profile:
            raise SafetyError("Machine safety settings changed during program validation")
        self._remember_validated_program(program)
        return program

    def _remember_validated_program(
        self, program: ValidatedProgram, *, _snapshot: ValidatedProgram | None = None,
    ) -> _ProgramProof:
        snapshot = replace(program) if _snapshot is None else _snapshot
        focus = focus_program_metadata(snapshot.lines)
        material = material_surface_binding(snapshot.lines)
        # Full-program parsers above reject misplaced/duplicate directives.
        # Rechecking current material uses only its immutable validated prefix.
        material_lines = snapshot.lines[:2] if material is not None else ()
        if not self._same_program_snapshot(program, snapshot):
            raise SafetyError("Program changed while recording its validation proof")
        proof = _ProgramProof(program, snapshot, focus, material_lines)
        with self._lock:
            self._validated_program_cache = proof
        return proof

    @staticmethod
    def _same_program_snapshot(program: ValidatedProgram, snapshot: ValidatedProgram) -> bool:
        return (program.lines is snapshot.lines and program == snapshot
                and all(type(getattr(program, name)) is type(getattr(snapshot, name))
                        for name in ValidatedProgram.__dataclass_fields__))

    def _program_proof(self, program: ValidatedProgram) -> _ProgramProof:
        # Return the proof actually checked, even if another preflight replaces
        # the single-entry cache before this caller uses its immutable facts.
        return self._require_validated_program_integrity(program)

    def _require_current_material_surface(self, program: ValidatedProgram) -> None:
        proof = self._program_proof(program)
        if proof.material_lines:
            validate_program_binding(proof.material_lines, self.material_surface_snapshot())

    def _require_current_safety_profile(self, program: ValidatedProgram) -> None:
        self._require_current_material_surface(program)

    def setup_evidence_snapshot(self) -> dict[str, Any] | None:
        """Read retained setup provenance without a controller query or motion grant."""
        with self._lock:
            probe, primary, focus = self._z_probe, self._session, self._laser_focus
            if (probe is None or primary is None or not self._connected or self._job.running
                    or self._focus_operation_active or self._z_probe_active
                    or self._controller_state is not ControllerState.READY_MOTION
                    or not probe.owner.recovery_status()["ready"] or focus.xy_recovery_pending_reference):
                return None
            reference = focus.retain_z_reference(probe.owner.generation)
            if reference is None or focus._reference_id is None:
                return None
            calibration = focus.calibration
            evidence = {
                "schema_version": 1, "reference": reference, "reference_id": focus._reference_id,
                "controller_session": primary.generation,
                "session": [probe.owner.generation, primary.generation, self._operation_stop_epoch()],
                "calibration": calibration,
                "calibration_compatible": (calibration is not None and calibration["firmware"] == reference["firmware"]
                                           and calibration["geometry"] == reference["geometry"]),
                "probe_xy_offset_mm": focus.probe_xy_offset_mm,
                "firmware_geometry": reference["geometry"],
            }
            try:
                return validate_setup_evidence(evidence, primary_generation=primary.generation)
            except SafetyError:
                return None

    def material_surface_snapshot(self) -> dict[str, Any] | None:
        """Return currently validated measured-plane evidence without controller I/O."""
        with self._lock:
            plan = self._laser_focus.job_plan
            if (plan is None or not self._connected or self._job.running
                    or self._controller_state is not ControllerState.READY_MOTION):
                return None
            try:
                return snapshot_from_plan(
                    focus_selection_snapshot(self, plan["id"]),
                    honeycomb_height_mm=self._laser_focus.honeycomb_height_mm,
                )
            except (KeyError, TypeError, ValueError) as exc:
                raise SafetyError("Selected material surface metadata is invalid; measure the workpiece again") from exc

    def _require_validated_program_integrity(self, program: ValidatedProgram) -> _ProgramProof:
        if type(program) is not ValidatedProgram:
            raise SafetyError("Program authorization requires an exact preflight result")
        snapshot = replace(program)
        if type(snapshot.lines) is not tuple:
            raise SafetyError("Program authorization contains invalid line data")
        if type(snapshot.digest) is not str:
            raise SafetyError("Program authorization contains an invalid digest")
        if (
            type(snapshot.requires_laser_authorization) is not bool
            or type(snapshot.requires_motion) is not bool
            or type(snapshot.safety_profile) is not tuple
            or (
                snapshot.air_assist_commands is not None
                and type(snapshot.air_assist_commands) is not AirAssistCommands
            )
            or (
                snapshot.guarded_output_polygon_mm is not None
                and type(snapshot.guarded_output_polygon_mm) is not tuple
            )
        ):
            raise SafetyError("Program authorization contains invalid safety metadata")

        with self._lock:
            cached = self._validated_program_cache
        if cached is not None and program is cached.program:
            self._resolve_guarded_output_polygon(snapshot.guarded_output_polygon_mm)
            # Tuple/string contents cannot change in place. Keep a separate field
            # snapshot so replacing even a frozen dataclass field is detected.
            if (not self._same_program_snapshot(snapshot, cached.snapshot)
                    or snapshot.safety_profile != self._program_safety_profile(snapshot.guarded_output_polygon_mm)
                    or snapshot.air_assist_commands != self._resolved_air_assist_commands()
                    or not self._same_program_snapshot(program, snapshot)):
                raise SafetyError("Program lines, digest, flags, air-assist mapping or machine safety settings changed after program preflight; validate the exact program again")
            return cached

        if any(type(line) is not str for line in snapshot.lines):
            raise SafetyError("Program authorization contains invalid line data")
        lines, requires_laser_authorization = self._analyze_program(
            "\n".join(snapshot.lines),
            snapshot.guarded_output_polygon_mm,
        )
        canonical_lines = tuple(lines)
        canonical_digest = hashlib.sha256("\n".join(lines).encode("utf-8")).hexdigest()
        requires_motion = any(_program_line_contains_motion(line) for line in lines)
        current_profile = self._program_safety_profile(
            snapshot.guarded_output_polygon_mm
        )
        current_air_assist_commands = self._resolved_air_assist_commands()
        if (
            snapshot.lines != canonical_lines
            or snapshot.digest != canonical_digest
            or snapshot.requires_laser_authorization is not requires_laser_authorization
            or snapshot.requires_motion is not requires_motion
            or snapshot.safety_profile != current_profile
            or snapshot.air_assist_commands != current_air_assist_commands
        ):
            raise SafetyError(
                "Program lines, digest, flags, machine bounds, offsets, feed ceilings, "
                "air-assist mapping, or hardware gates changed after program preflight; validate the exact "
                "program again"
            )
        return self._remember_validated_program(program, _snapshot=snapshot)

    def start_validated_program(
        self,
        program: ValidatedProgram,
        name: str = "generated.gcode",
        *,
        _expected_stop_epoch: int | None = None,
    ) -> dict[str, Any]:
        # A STOP that arrives after this request begins must cancel this exact
        # start, even if it lands during controller-state verification.
        start_stop_epoch = (
            self._operation_stop_epoch()
            if _expected_stop_epoch is None
            else _expected_stop_epoch
        )
        with self._command_lock:
            try:
                self._require_current_safety_profile(program)
                return self._start_validated_program(
                    program,
                    name,
                    start_stop_epoch=start_stop_epoch,
                )
            except Exception:
                with self._stop_epoch_lock:
                    if self._stop_epoch == start_stop_epoch:
                        self._clear_arm_authorization()
                raise

    def start_preflighted_program(
        self,
        program: ValidatedProgram,
        name: str = "generated.gcode",
        *,
        authorization_phrase: str | None = None,
        expected_session_generation: int | None = None,
    ) -> dict[str, Any]:
        """Run the complete guarded local start sequence for one exact program.

        Remote Pi-owned execution implements the same public seam, but transfers
        the immutable program to the node before its local MachineService performs
        these controller-side steps.  Keeping the desktop handoff at this level
        prevents UI code from pretending that a network transport owns execution.
        """

        # Home and execution belong to one request, immutable program, and
        # controller session. STOP/disarm during Home must defeat continuation;
        # taking a fresh authorization generation after Home would revive it.
        stop_epoch = self._operation_stop_epoch()
        with self._stop_epoch_lock:
            authorization_epoch = self._authorization_epoch
        with self._lock:
            requested_session = self._session
        with self.operation_scope(stop_epoch), self._command_lock:
            self._require_operation_generation_current(stop_epoch, operation="Start")
            self._require_current_safety_profile(program)
            if program.requires_laser_authorization:
                if authorization_phrase is None:
                    raise SafetyError(
                        "This powered program requires explicit START authorization"
                    )
                if authorization_phrase.strip() != self.ARM_PHRASE:
                    raise SafetyError("Arming phrase did not match")
            if requested_session is not None:
                self._require_program_stream_window(program, requested_session)
            selected_focus = self._selected_job_focus(program)
            if selected_focus is not None and self._laser_focus.requires_clearance:
                self.focus_control("clearance", confirmed=True,
                                   clearance_z_mm=selected_focus["clearance_z_mm"])
                self._require_operation_generation_current(stop_epoch, operation="Start")
            with self._lock:
                self._require_expected_session_generation_locked(
                    expected_session_generation, operation="Start",
                )
                session = self._require_session()
                if session is not requested_session:
                    raise MachineError("Controller session changed before Start")
                needs_home = (
                    self.settings.backend == "serial"
                    and self._controller_state is ControllerState.READY_HOME_REQUIRED
                )
            if needs_home:
                self._append_log("INFO", "START: Home / park before exact prepared job")
                self.prepare_photo_position()
            self._require_operation_generation_current(stop_epoch, operation="Start")
            with self._lock:
                if self._require_session() is not session:
                    raise MachineError("Controller session changed during Start")
            self._require_current_safety_profile(program)
            with self._stop_epoch_lock:
                if self._authorization_epoch != authorization_epoch:
                    raise MachineError("Start was cancelled by disarm or controller recovery")
            if program.requires_laser_authorization:
                self.arm_program(
                    authorization_phrase, program,
                    _expected_authorization_epoch=authorization_epoch,
                )
            return self.start_validated_program(program, name)

    def start_job(self, text: str, name: str = "generated.gcode") -> dict[str, Any]:
        start_stop_epoch = self._operation_stop_epoch()
        try:
            program = self.preflight_program(text)
        except Exception:
            with self._stop_epoch_lock:
                if self._stop_epoch == start_stop_epoch:
                    self._clear_arm_authorization()
            raise
        return self.start_validated_program(
            program,
            name,
            _expected_stop_epoch=start_stop_epoch,
        )

    def _start_validated_program(
        self,
        program: ValidatedProgram,
        name: str,
        *,
        start_stop_epoch: int,
    ) -> dict[str, Any]:
        with self._lock:
            if self._laser_focus.requires_clearance:
                raise SafetyError("Return Z to focus clearance before starting a job")
            focus_plan = self._selected_job_focus(program)
            retained_workpiece_plan = None
            if focus_plan is None and self._laser_focus.job_plan is not None:
                retained_workpiece_plan = focus_selection_snapshot(self, self._laser_focus.job_plan["id"])
            requires_laser_authorization = program.requires_laser_authorization
            requires_motion = program.requires_motion
            start_authorization_epoch: int | None = None
            with self._stop_epoch_lock:
                if self._stop_epoch != start_stop_epoch:
                    raise MachineError("Job start was cancelled by software STOP")
                if requires_laser_authorization:
                    start_authorization_epoch = self._authorization_epoch
                    if (
                        not self._connected
                        or time.monotonic() >= self._armed_until_monotonic
                        or self._armed_program_digest != program.digest
                    ):
                        raise SafetyError(
                            "This powered program must be armed immediately before "
                            "starting using its exact preflight result"
                        )
            if self._job.running:
                raise MachineError("A controller job is already running")
            # The Pi-side secondary owner must prove an acknowledged OFF state
            # before this exact immutable program can become active.
            self._prepare_secondary_air_assist_for_start(program)
            controller_session = self._require_session()
            self._require_program_stream_window(program, controller_session)
            lines = list(program.lines)
            focus_metadata = self._program_proof(program).focus
            raster_boundary = focus_metadata.raster_boundary
            if (
                requires_motion
                and self.settings.backend == "serial"
                and (
                    not self._coordinate_reference_ready
                    or self._coordinate_reference_session_generation
                    != controller_session.generation
                    or self._controller_state is not ControllerState.READY_MOTION
                )
            ):
                raise SafetyError(
                    "Home / park must complete after this controller connection or reset "
                    "before an absolute-motion job can start"
                )
            if (
                requires_motion
                and self._uses_grbl_coordinate_state()
            ):
                coordinate_state = self._verify_grbl_coordinate_state()
                if raster_boundary is not None:
                    self._require_zero_xy_coordinate_offsets(coordinate_state)
                    # Home-only preparation deliberately has no cached endpoint.
                    # A fresh read-only status establishes the actual approach;
                    # it never substitutes for the existing homing authority.
                    current_xy = self._jog_position_mm
                    if current_xy is None:
                        snapshot = self.sample_realtime_position(coordinate_state=coordinate_state)
                        if snapshot["state"] != "Idle":
                            raise SafetyError("Raster Start requires an idle current carriage position")
                        current_xy = tuple(snapshot["mpos_mm"][:2])
                    raster_boundary.require_travel_point(current_xy, label="Actual initial carriage transfer")
                    if focus_metadata.first_move is None:
                        raise SafetyError("Raster Start requires a validated first carriage move")
                    raster_boundary.require_travel_segment(
                        current_xy, focus_metadata.first_move,
                        label="Actual initial carriage transfer",
                    )
            if raster_boundary is not None and not self._uses_grbl_coordinate_state():
                raise SafetyError("Raster travel envelopes require a GRBL controller with verified zero XY work offsets")
            if (
                requires_laser_authorization
                and self.settings.backend == "serial"
                and self.settings.home_and_release_after_powered_job
            ):
                if not self.settings.home_before_photo:
                    raise SafetyError(
                        "Automatic post-job Home / park requires machine.home_before_photo=true"
                    )
            with self._stop_epoch_lock:
                if self._stop_epoch != start_stop_epoch:
                    raise MachineError("Job start was cancelled by software STOP")
                if requires_laser_authorization:
                    if self._authorization_epoch != start_authorization_epoch:
                        raise MachineError("Job start was cancelled by disarm")
                    if (
                        not self._connected
                        or time.monotonic() >= self._armed_until_monotonic
                        or self._armed_program_digest != program.digest
                    ):
                        raise SafetyError(
                            "This powered program must be armed immediately before "
                            "starting using its exact preflight result"
                        )
                self._job_laser_authorized = requires_laser_authorization
                # Bind cleanup to the exact immutable mapping that passed the
                # pre-start integrity check. Mutable settings may change after
                # that check, but they must never redirect cleanup away from the
                # output named in the already-validated program.
                active_air_assist = program.air_assist_commands
                self._active_job_air_assist_commands = active_air_assist
                self._active_job_air_assist_off_commands = (
                    ()
                    if (
                        active_air_assist is None
                        or active_air_assist.target is AirAssistTarget.PI_SECONDARY
                    )
                    else active_air_assist.off_commands
                )
                # Every start consumes any temporary grant. A powered job keeps
                # its exact authorization only in this running-job state.
                self._clear_arm_authorization()
                if requires_motion:
                    self._jog_position_mm = None
                job_status = JobStatus(
                    running=True,
                    phase="streaming",
                    name=name[:160],
                    total_lines=len(lines),
                    completed_lines=0,
                    started_at=time.time(),
                    program_digest=program.digest,
                    powered=requires_laser_authorization,
                )
                self._job_identity += 1
                job_stop = threading.Event()
                context = _JobRunContext(
                    identity=self._job_identity,
                    session=controller_session,
                    stop_event=job_stop,
                    status=job_status,
                    air_assist_commands=active_air_assist,
                    air_assist_off_commands=self._active_job_air_assist_off_commands,
                    focus_plan=focus_plan,
                    retained_workpiece_plan=retained_workpiece_plan,
                )
                self._laser_focus.invalidate()
                self._job = job_status
                self._job_stop = job_stop
                self._active_job_context = context
                self._set_controller_state_locked(
                    ControllerState.JOB_RUNNING,
                    session=controller_session,
                )
                self._job_thread = threading.Thread(
                    target=self._run_job,
                    args=(
                        context,
                        lines,
                        requires_laser_authorization,
                        requires_motion,
                        program.digest,
                    ),
                    name="gcode-streamer",
                    daemon=True,
                )
                try:
                    self._job_thread.start()
                except Exception as exc:
                    # No command worker exists to run the normal failure
                    # cleanup.  Revoke the exact job authority, publish a real
                    # terminal failure instead of a phantom running job, and
                    # still attempt laser-off before returning the error.
                    self._job.finished_at = time.time()
                    self._job.error = f"Job runner could not start: {exc}"
                    self._job.phase = "failed"
                    self._job.running = False
                    # The cleanup M5 below is intentionally unacknowledged.  Its
                    # eventual `ok` must never be allowed to satisfy a later
                    # command exchange, so revoke this controller session before
                    # attempting the write (we already hold _stop_epoch_lock).
                    transport = controller_session.transport
                    self._session = None
                    self._transport = None
                    self._invalidate_coordinate_reference()
                    self._set_controller_state_locked(
                        ControllerState.RECONNECT_REQUIRED,
                        session=controller_session,
                        failure=f"Job runner could not start: {exc}",
                    )
                    self._authorization_epoch += 1
                    self._clear_arm_authorization()
                    self._job_laser_authorized = False
                    context.stop_event.set()
                    self._active_job_context = None
                    if transport is None:
                        self._append_log(
                            "ERROR",
                            "Job-start failure cleanup could not reach the controller",
                        )
                    else:
                        self._best_effort_fail_off(
                            transport,
                            context="job-start failure cleanup",
                        )
                        transport.close()
                        if callable(
                            getattr(transport, "synchronize_input", None)
                        ):
                            self._schedule_controller_recovery(
                                self._stop_epoch,
                                session=controller_session,
                            )
                    self._best_effort_secondary_off(
                        context="job-start failure cleanup"
                    )
                    raise
            return self._job.to_dict()

    def _execute_running_job_command(
        self,
        command: str,
        *,
        timeout: float | None = None,
    ) -> list[str]:
        """Execute an internal completion command while the job owns the transport."""

        if not self._write_running_job_line(command):
            raise MachineError(
                "Internal primary-controller completion command was routed as auxiliary"
            )
        try:
            return self._wait_for_ack(timeout or self.settings.read_timeout)
        except MachineError as exc:
            raise MachineError(f"Command {command!r} failed: {exc}") from exc

    def _set_running_job_phase(self, phase: str) -> None:
        context = self._current_job_run_context()
        if context is None:
            raise MachineError("Controller job context is unavailable")
        while True:
            self._job_pause_checkpoint(context)
            with self._transport_write_lock:
                if getattr(context, "pause", None) is not None and context.pause.state != "running":
                    continue
                self._check_job_cancel_admission(context)
                with self._lock:
                    if self._active_job_context is context:
                        context.status.phase = phase
                return

    def _observe_job_pause(self, session: ControllerSession, response: str) -> bool:
        # Called under RX ingress: never acquire service or physical-write locks.
        context = self._active_job_context
        if (context is None or context.stop_event.is_set()
                or not self._same_controller_session(context.session, session)):
            return False
        return context.pause.observe(response)

    def _pause_supported(self, context: _JobRunContext | None) -> bool:
        return bool(context is not None and context.session.receiver is not None
                    and context.session.dialect is GRBL_DIALECT
                    and callable(getattr(context.session.transport, "write_raw_guarded", None))
                    and self._coordinate_reference_ready
                    and getattr(self, "_pause_hold_session_generation", None) == context.session.generation
                    and getattr(self, "_pause_session_generation", None) == context.session.generation)

    def _require_pause_authority(self, context: _JobRunContext) -> None:
        self._raise_session_failure(context.session)
        if not self._pause_supported(context):
            raise MachineError("Pause/resume lost its verified controller or motor-hold reference")
        if (context.stop_event.is_set() or self._active_job_context is not context
                or not self._same_controller_session(self._session, context.session)
                or self._controller_state is not ControllerState.JOB_RUNNING):
            raise MachineError("Job stopped or its controller session changed")
        if self.hardware_enabled is not True or self.settings.allow_motion is not True:
            raise SafetyError("Hardware/motion permission was revoked")
        if context.status.powered and (not self._job_laser_authorized or self.laser_lockout):
            raise SafetyError("Powered job authorization was revoked")
        self._raise_if_secondary_faulted()
        check_job_focus_context(self, context)

    def request_cancel(self, *, expected_run_id: int, expected_pause_revision: int,
                       finish_buffered: bool = False) -> dict[str, Any]:
        """End this job after accepted moves; never reset a healthy controller.

        A paused queue moves again only with explicit finish_buffered consent.
        The original immutable job authorization covers only that accepted tail.
        """
        if type(finish_buffered) is not bool:
            raise SafetyError("finish_buffered must be an exact boolean")
        if any(type(v) is not int or v < 0 for v in (expected_run_id, expected_pause_revision)):
            raise SafetyError("Cancel requires an exact job identity and pause revision")
        context = self._active_job_context
        if context is None:
            raise MachineError("Stop job requires an active job")
        with self._job_pause_write_lock, self._transport_write_lock:
            self._require_pause_authority(context)
            if expected_run_id != context.identity or expected_pause_revision != context.pause.revision:
                raise MachineError("Stop job request is stale; refresh job status")
            if context.cancel_cleanup.is_set() or context.status.phase not in {"streaming", "draining"}:
                raise MachineError("Stop job is unavailable during focus or Home / park")
            if context.pause.state not in {"running", "paused"}:
                raise MachineError("Wait for the current pause/resume transition")
            if context.pause.state == "paused":
                if not finish_buffered:
                    raise MachineError("Stopping a paused job requires confirmation to finish buffered moves")
                self.request_pause(resume=True, expected_run_id=expected_run_id,
                                   expected_pause_revision=expected_pause_revision)
            with context.pause._lock:
                context.cancel_event.set()
                context.pause.revision += 1
            self._append_log("INFO", "Stop job requested; finishing buffered moves before laser-off")
        return self.status()

    @staticmethod
    def _check_job_cancel_admission(context: _JobRunContext) -> None:
        if (getattr(context, "cancel_event", None) is not None
                and context.cancel_event.is_set() and not context.cancel_cleanup.is_set()):
            raise _JobCancelled()

    def request_pause(self, *, resume: bool = False, expected_run_id: int | None = None,
                      expected_pause_revision: int | None = None) -> dict[str, Any]:
        if type(resume) is not bool:
            raise SafetyError("resume must be an exact boolean")
        for value in (expected_run_id, expected_pause_revision):
            if value is not None and (type(value) is not int or value < 0):
                raise SafetyError("Pause identity/revision must be nonnegative integers")
        context = self._active_job_context
        if context is None or not self._pause_supported(context):
            raise MachineError("Pause requires an active laser-mode GRBL job with reported $32=1")
        # Serialize line admission, then primary writes; STOP uses neither
        # the admission gate nor the secondary controller's ACK wait.
        with self._job_pause_write_lock, self._transport_write_lock:
            self._require_pause_authority(context)
            if context.cancel_event.is_set():
                raise MachineError("Job cancellation is already in progress")
            if (expected_run_id is not None and expected_run_id != context.identity
                    or expected_pause_revision is not None and expected_pause_revision != context.pause.revision):
                raise MachineError("Pause/resume request is stale; refresh job status")
            if context.status.phase not in {"streaming", "draining"}:
                raise MachineError("Pause is unavailable during focus or Home / park")
            if context.pause.request(resume=resume):
                try:
                    # $32=1 prevents GRBL parking and makes restore start with motion.
                    # Do not inject M5 into the suspended planner or replay G-code.
                    def guard() -> None:
                        self._raise_session_failure(context.session)
                        if (context.stop_event.is_set() or self._active_job_context is not context
                                or not self._same_controller_session(self._session, context.session)
                                or self.hardware_enabled is not True or self.settings.allow_motion is not True
                                or context.status.powered and (not self._job_laser_authorized or self.laser_lockout)):
                            raise MachineError("Pause/resume authority was revoked before write")
                    context.session.transport.write_raw_guarded(b"~" if resume else b"\x84", guard)
                    self._append_log("TX", "Resume requested" if resume else "Pause requested")
                except Exception as exc:
                    self._mark_controller_command_state_untrusted(context.session, reason=f"Pause/resume write failed: {exc}")
                    raise MachineError(f"Pause/resume write failed: {exc}") from exc
        return self.status()

    def _job_pause_checkpoint(self, context: _JobRunContext) -> None:
        pause = getattr(context, "pause", None)
        if pause is None:
            return  # Historical test-only contexts; never a production job.
        while pause.state != "running":
            self._require_pause_authority(context)
            pause.check()
            now = time.monotonic()
            if now - pause.last_query >= 0.2:
                with self._transport_write_lock:
                    self._require_pause_authority(context)
                    context.session.transport.write_raw(b"?")
                    pause.last_query = now
            assert context.session.receiver is not None
            context.session.receiver.poll_suspended(0.02)
            context.stop_event.wait(0.01)

    def _job_ack_clock(self) -> float:
        context = self._current_job_run_context()
        pause = getattr(context, "pause", None)
        return time.monotonic() if pause is None else pause.clock()

    def _write_running_job_line(
        self, command: str, **kwargs: Any,
    ) -> bool:
        context = self._current_job_run_context()
        if context is None:
            raise MachineError("Controller job context is unavailable")
        while True:
            self._job_pause_checkpoint(context)
            with self._job_pause_write_lock:
                pause = getattr(context, "pause", None)
                if pause is not None and pause.state != "running":
                    continue
                self._check_job_cancel_admission(context)
                return self._write_unpaused_job_line(command, **kwargs)

    def _write_unpaused_job_line(
        self,
        command: str,
        *,
        track_transaction: bool = True,
        stream_write: Callable[[Callable[[], None]], bool] | None = None,
        wire_command: str | None = None,
    ) -> bool:
        """Execute one job line; return whether the primary controller was written."""

        context = self._current_job_run_context()
        if context is None:
            raise MachineError("Controller job context is unavailable")
        job_stop = context.stop_event
        self._raise_session_failure(context.session)
        if job_stop.is_set():
            raise MachineError("Job stopped")
        if command != "M5":
            check_job_focus_context(self, context)
        if self._execute_secondary_air_assist_instruction(command):
            return False
        self._raise_if_secondary_faulted()

        write_error: Exception | None = None
        with self._transport_write_lock:
            self._raise_session_failure(context.session)
            if job_stop.is_set():
                raise MachineError("Job stopped")
            self._check_line_safety(command, job_execution=True)
            with self._lock:
                if (
                    not self._same_controller_session(
                        self._session,
                        context.session,
                    )
                    or self._controller_state is not ControllerState.JOB_RUNNING
                ):
                    if job_stop.is_set():
                        raise MachineError("Job stopped") from None
                    raise MachineError("Controller job session was superseded")
            transaction_started = time.monotonic()
            sequence = (
                context.session.diagnostics.next_command(command)
                if track_transaction and stream_write is None
                else None
            )
            try:
                if stream_write is not None:
                    if not track_transaction or wire_command is None:
                        raise MachineError("Invalid streamed motion transaction")

                    def write_stream_line() -> None:
                        nonlocal sequence, transaction_started
                        # Admission drains queued input first. STOP may have
                        # latched during that drain, before receiver retirement.
                        # Do not acquire the service lock while RX ingress is
                        # owned: session retirement sets this event first.
                        if job_stop.is_set():
                            raise MachineError("Job stopped")
                        self._raise_session_failure(context.session)
                        if self.settings.allow_motion is not True:
                            raise SafetyError("Motion commands are disabled in machine.allow_motion")
                        if self.hardware_enabled is not True:
                            raise SafetyError("Hardware control is not enabled for this process")
                        if context.status.powered and not self._job_laser_authorized:
                            raise SafetyError("Powered job authorization was revoked")
                        if (
                            not self._same_controller_session(self._session, context.session)
                            or self._controller_state is not ControllerState.JOB_RUNNING
                        ):
                            raise MachineError("Controller job session was superseded")
                        transaction_started = time.monotonic()
                        sequence = context.session.diagnostics.next_command(wire_command)
                        context.session.transport.write_line(wire_command)

                    if not stream_write(write_stream_line):
                        return False
                    self._job_context.last_stream_transaction = (sequence, transaction_started)
                elif sequence is not None:
                    self._begin_session_transaction(
                        context.session, sequence,
                        lambda: context.session.transport.write_line(command),
                    )
                else:
                    context.session.transport.write_line(command)
                self._append_log("TX", wire_command if stream_write is not None else command)
            except Exception as exc:
                write_error = exc
            if sequence is not None and stream_write is None:
                self._job_context.pending_transaction = (
                    context.session,
                    sequence,
                    transaction_started,
                )
        if write_error is not None:
            self._mark_controller_command_state_untrusted(
                context.session,
                reason=f"Job command {command!r} write failed: {write_error}",
            )
            raise MachineError(
                f"Job command {command!r} failed while writing: {write_error}"
            ) from write_error
        return True

    def _require_program_stream_window(
        self, program: ValidatedProgram, session: ControllerSession,
    ) -> None:
        """Reject unstreamable runs before Start can arm, Home or move focus."""
        if session.receiver is None or session.dialect is not GRBL_DIALECT:
            return
        window = parse_stream_window(session.diagnostics.snapshot()["firmware_identity"])
        capacity = window.rx_bytes or 127
        lines = program.lines
        with self._lock:
            cached = self._validated_stream_window
        # This check depends only on immutable source lines and byte capacity.
        # Reuse a completed check before/after arming, never a partial scan.
        # All current policy, session and authorization checks remain separate.
        if cached is not None and lines is cached[0] and capacity == cached[1]:
            return
        # The exact decimal compactor only removes characters. If every
        # eligible source line already fits, encoding the whole raster again
        # cannot add information. Long eligible lines retain the exact scan.
        if all((len(line) < capacity and line.isascii()) or not canonical_linear_move(line)
               for line in lines):
            with self._lock:
                self._validated_stream_window = (lines, capacity)
            return
        index = 0
        while index < len(lines):
            if (not canonical_linear_move(lines[index]) or index + 1 >= len(lines)
                    or not canonical_linear_move(lines[index + 1])):
                index += 1
                continue
            compactor = GrblStreamCompactor()
            while index < len(lines) and canonical_linear_move(lines[index]):
                if len(compactor.encode(lines[index]).encode("ascii")) + 1 > capacity:
                    raise SafetyError(
                        f"Program line {index + 1} exceeds the controller stream "
                        f"byte window ({capacity} bytes including newline)"
                    )
                index += 1
        with self._lock:
            self._validated_stream_window = (lines, capacity)

    def _stream_running_job_moves(
        self, context: _JobRunContext, lines: list[str], start: int, *, timeout: float,
    ) -> int:
        """Stream one contiguous canonical G1 run, fencing every other command.

        Validation and authorization always use the original immutable program.
        Only redundant modal words/decimal spelling are removed on the wire.
        Unknown controller capacity permits just one outstanding line; it still
        avoids the per-pixel quiet delay and background-reader lock handoff.
        """
        session = context.session
        receiver = session.receiver
        if receiver is None or session.dialect is not GRBL_DIALECT:
            raise MachineError("Continuous motion streaming requires a GRBL receive owner")
        window = parse_stream_window(session.diagnostics.snapshot()["firmware_identity"])
        # One line does not require an assumed controller RX capacity. Known
        # capacity is bounded again by the receive owner, counting the newline.
        capacity = window.rx_bytes or 127
        token = start + 1
        pending: deque[tuple[int, int, float, str, float]] = deque()
        compactor = GrblStreamCompactor()

        def acknowledge() -> None:
            source_index, sequence, started, wire_command, ack_started = pending[0]
            while True:
                self._job_pause_checkpoint(context)
                self._raise_session_failure(session)
                if context.stop_event.is_set():
                    raise MachineError("Job stopped")
                self._raise_if_secondary_faulted()
                remaining = ack_started + timeout - context.pause.clock()
                if remaining <= 0:
                    self._record_ack_timeout_evidence(session, sequence, timeout, command=wire_command)
                    raise MachineError(f"Controller did not acknowledge streamed motion within {timeout:g} seconds")
                reply = receiver.stream_read_ack(token, timeout=min(0.05, remaining))
                if reply is None:
                    continue
                owner, response = reply
                if owner != source_index:
                    raise MachineError("Controller stream acknowledgement ownership mismatch")
                self._classify_and_record_rx(session, sequence, response)
                session.diagnostics.record_success(
                    sequence, started_monotonic=started,
                    terminal_classification=CommandResponseKind.ACKNOWLEDGEMENT.value,
                )
                pending.popleft()
                with self._lock:
                    if self._active_job_context is context:
                        context.status.completed_lines = source_index + 1
                return

        receiver.begin_stream(token)
        index = start
        # A failed exchange stays owned until the existing exact-session abort
        # retires it. Never release an ambiguous stream for another command.
        cancelled = False
        try:
            while index < len(lines) and canonical_linear_move(lines[index]):
                command = lines[index]
                wire = compactor.encode(command)
                byte_count = len(wire.encode("ascii")) + 1
                if byte_count > capacity:
                    raise MachineError("Motion command exceeds the controller stream byte window")
                while True:
                    if pending and (len(pending) >= window.max_pending
                                    or context.pause.clock() >= pending[0][4] + timeout):
                        acknowledge()
                        continue
                    accepted = self._write_running_job_line(
                        command, wire_command=wire,
                        stream_write=lambda write, source_index=index, size=byte_count: receiver.stream_write(
                            token, source_index, size, write, capacity=capacity,
                        ),
                    )
                    if accepted:
                        sequence, started = self._job_context.last_stream_transaction
                        pending.append((index, sequence, started, wire, context.pause.clock()))
                        break
                    if not pending:
                        raise MachineError("Controller stream window cannot admit a motion line")
                    acknowledge()
                index += 1
        except _JobCancelled:
            cancelled = True
        while pending:
            acknowledge()
        receiver.finish_stream(token, quiet_interval=_POST_TERMINAL_QUIET_SECONDS, timeout=timeout)
        self._job_context.last_stream_transaction = None
        if cancelled:
            raise _JobCancelled()
        return index

    def _selected_job_focus(self, program):
        proof = self._program_proof(program)
        if proof.material_lines:
            validate_program_binding(proof.material_lines, self.material_surface_snapshot())
        return selected_plan(self, proof.snapshot, _metadata=proof.focus)

    def _move_job_focus(self, context, *, clearance, focus_mode="CUT"):
        return move_job_focus(self, context, clearance=clearance, focus_mode=focus_mode)

    def _finish_powered_job_home_park_and_hold(self) -> None:
        """Home and park after a successful laser job, retaining GRBL coordinate trust."""

        self._require_safety_configuration()
        dialect = self._require_resolved_dialect()
        if not self.settings.home_before_photo:
            raise SafetyError(
                "Automatic post-job Home / park requires machine.home_before_photo=true"
            )
        x = float(self.settings.photo_x)
        y = float(self.settings.photo_y)
        travel_feed = float(self.laser_settings.travel_feed_mm_min)
        setup_timeout = max(_PHOTO_COMMAND_ACK_TIMEOUT_SECONDS, self.settings.read_timeout)
        positioning_error: Exception | None = None
        coordinate_state: dict[str, Any] | None = None
        try:
            if not self.settings.work_area.contains(
                x,
                y,
                self.laser_settings.boundary_margin_mm,
            ):
                raise SafetyError(
                    "Configured photography position lies outside the safe work area"
                )
            # GRBL acknowledges planner acceptance before physical motion is
            # necessarily complete. Synchronize behind the final job move before
            # issuing the system-level homing command, which GRBL rejects in Run.
            self._execute_running_job_command(
                dialect.motion_barrier_command,
                timeout=max(
                    _JOB_COMMAND_ACK_TIMEOUT_SECONDS,
                    self.settings.read_timeout,
                ),
            )
            self._set_running_job_phase("homing")
            if dialect is GRBL_DIALECT:
                self._execute_running_job_grbl_homing(
                    timeout=max(
                        _GRBL_HOMING_TIMEOUT_SECONDS,
                        self.settings.read_timeout,
                    ),
                )
            else:
                self._execute_running_job_command(
                    dialect.homing.command,
                    timeout=max(
                        dialect.homing.timeout_floor_seconds,
                        self.settings.read_timeout,
                    ),
                )
            self._set_running_job_phase("parking")
            self._execute_running_job_command("G21", timeout=setup_timeout)
            self._execute_running_job_command("G90", timeout=setup_timeout)
            self._execute_running_job_command(
                f"G0 X{x:.3f} Y{y:.3f} "
                f"F{travel_feed:.3f}",
                timeout=setup_timeout,
            )
            self._execute_running_job_command(
                dialect.motion_barrier_command,
                timeout=max(120.0, self.settings.read_timeout),
            )
            if dialect is GRBL_DIALECT:
                self._ensure_grbl_steppers_held(
                    lambda command: self._execute_running_job_command(
                        command,
                        timeout=setup_timeout,
                    ),
                    context="post-job Home / park",
                )
                coordinate_state = self._read_running_job_grbl_coordinate_state(
                    timeout=setup_timeout
                )
                self._require_zero_xy_coordinate_offsets(coordinate_state)
        except BaseException as exc:
            positioning_error = exc
        if positioning_error is not None:
            raise positioning_error
        context = self._current_job_run_context()
        if context is None:
            raise MachineError("Post-job Home / park lost its controller job context")
        if dialect is GRBL_DIALECT:
            with self._lock, (
                context.session.receiver.authority()
                if context.session.receiver is not None
                else nullcontext()
            ):
                if not self._same_controller_session(self._session, context.session):
                    raise MachineError("Post-job Home / park controller session was superseded")
                self._coordinate_reference_ready = True
                self._coordinate_reference_session_generation = context.session.generation
                self._coordinate_state_reference = coordinate_state
                self._jog_position_mm = (x, y)
        else:
            # No validated indefinite-hold policy exists for this dialect.
            self._invalidate_coordinate_reference()
            self._set_running_job_phase("releasing")
            self._execute_running_job_command(
                dialect.motor_release_command,
                timeout=setup_timeout,
            )
        self._append_log(
            "INFO",
            "Powered job completed; machine homed and parked with GRBL steppers held"
            if dialect is GRBL_DIALECT
            else "Powered job completed; machine homed, parked, and motors released",
        )

    def _stream_job_body(self, context, lines, job_ack_timeout):
        self._write_running_job_line("M5")
        self._wait_for_ack(job_ack_timeout)
        # The service-level prelude covers powered setup/calibration jobs
        # that intentionally contain no layer Air Assist commands. Bind it
        # only to the immutable mapping that passed program integrity checks.
        for command in context.air_assist_off_commands:
            self._write_running_job_line(command)
            self._wait_for_ack(job_ack_timeout)
        focused = False
        active_focus_mode = "CUT"
        if context.focus_plan is not None:
            self._move_job_focus(context, clearance=True)
        streamed_through = 0
        for index, line in enumerate(lines, start=1):
            if index <= streamed_through:
                continue
            if parse_raster_boundary(line) is not None:
                continue
            if focus_binding_id(line) is not None or line.startswith(MATERIAL_SURFACE_PREFIX):
                continue
            requested_focus_mode = operation_focus_mode(line)
            if requested_focus_mode is not None:
                if context.focus_plan is not None and focused and requested_focus_mode != active_focus_mode:
                    self._execute_running_job_command("M5", timeout=job_ack_timeout)
                    self._execute_running_job_command(context.session.dialect.motion_barrier_command,
                                                      timeout=job_ack_timeout)
                    self._move_job_focus(context, clearance=True)
                    focused = False
                active_focus_mode = requested_focus_mode
                continue
            focus_words = ({word.letter: word.value for word in parse_words(line)}
                           if context.focus_plan is not None and not focused
                           and not line.startswith(AIR_ASSIST_DIRECTIVE_PREFIX) else {})
            raster_lead_mode = (
                active_focus_mode == "RASTER"
                and focus_words.get("M") in (3, 4)
                and focus_words.get("S") == 0
            )
            if (context.focus_plan is not None and not focused
                    and (raster_lead_mode or (
                        focus_words.get("S", 0) > 0
                        and (focus_words.get("M") in (3, 4) or focus_words.get("G") == 1)
                    ))):
                # Lower at the completed row approach, before zero-power
                # acceleration. A barrier at the first powered sample would
                # discard the already-planned run-up and start it at rest.
                self._execute_running_job_command(context.session.dialect.motion_barrier_command,
                                                  timeout=job_ack_timeout)
                self._move_job_focus(context, clearance=False, focus_mode=active_focus_mode)
                focused = True
            if (context.session.dialect is GRBL_DIALECT
                    and context.session.receiver is not None
                    and (context.focus_plan is None or focused)
                    and canonical_linear_move(line)
                    and index < len(lines) and canonical_linear_move(lines[index])):
                streamed_through = self._stream_running_job_moves(
                    context, lines, index - 1, timeout=job_ack_timeout,
                )
                continue
            primary_written = self._write_running_job_line(line)
            # GRBL may delay an acknowledgement while its planner is full or
            # while a standalone laser-state command synchronizes queued
            # motion. A short interactive-command timeout can therefore turn
            # a healthy finishing move into a false job failure.
            if primary_written:
                self._wait_for_ack(job_ack_timeout)
            with self._lock:
                if self._active_job_context is context:
                    context.status.completed_lines = index

    def _run_job(
        self,
        context: _JobRunContext,
        lines: list[str],
        requires_laser_authorization: bool,
        requires_motion: bool,
        program_digest: str,
    ) -> None:
        self._job_context.current = context
        error: str | None = None
        air_assist_off_acknowledged = context.air_assist_commands is None
        try:
            job_ack_timeout = max(
                _JOB_COMMAND_ACK_TIMEOUT_SECONDS,
                self.settings.read_timeout,
            )
            try:
                self._stream_job_body(context, lines, job_ack_timeout)
            except _JobCancelled:
                pass
            # No new source commands can enter after cancellation. Cleanup still
            # uses the same session, original job authority and guarded writes.
            with self._transport_write_lock:
                context.cancel_cleanup.set()
            run_completion = (
                requires_laser_authorization
                and not context.cancel_event.is_set()
                and self.settings.backend == "serial"
                and self.settings.home_and_release_after_powered_job
            )
            if run_completion:
                self._set_running_job_phase("draining")
                self._append_log(
                    "INFO",
                    "Powered toolpath streamed; waiting for queued motion to finish before Home / park",
                )
            self._write_running_job_line("M5")
            self._wait_for_ack(job_ack_timeout)
            for command in context.air_assist_off_commands:
                self._write_running_job_line(command)
                self._wait_for_ack(job_ack_timeout)
            active_air_assist = context.air_assist_commands
            secondary = self._secondary_controller_for(active_air_assist)
            if secondary is not None:
                secondary.set_enabled(
                    False,
                    mapping_digest=active_air_assist.mapping_digest,
                    write_guard=self._secondary_job_write_guard,
                )
            air_assist_off_acknowledged = True
            if context.focus_plan is not None:
                self._execute_running_job_command(context.session.dialect.motion_barrier_command,
                                                  timeout=job_ack_timeout)
                self._move_job_focus(context, clearance=True)
            if run_completion:
                self._finish_powered_job_home_park_and_hold()
            elif self.settings.backend == "serial" and requires_motion:
                # Controller acknowledgement proves planner acceptance, not
                # physical completion. Do not publish a successful terminal
                # job while accepted motion may still be running.
                self._set_running_job_phase("draining")
                self._execute_running_job_command(
                    self._require_resolved_dialect().motion_barrier_command,
                    timeout=max(
                        _JOB_COMMAND_ACK_TIMEOUT_SECONDS,
                        self.settings.read_timeout,
                    ),
                )
            self._set_running_job_phase("finishing")
            self._raise_session_failure(context.session)
            if context.stop_event.is_set():
                raise MachineError("Job stopped")
            if context.focus_plan is not None or context.retained_workpiece_plan is not None:
                final_xy = self._jog_position_mm
                if final_xy is None:
                    final_xy = tuple((context.focus_plan or context.retained_workpiece_plan)["xy"])
                    for line in lines[:context.status.completed_lines]:
                        if (focus_binding_id(line) is not None
                                or line.startswith((AIR_ASSIST_DIRECTIVE_PREFIX, MATERIAL_SURFACE_PREFIX,
                                                    OPERATION_FOCUS_PREFIX, RASTER_BOUNDARY_PREFIX))):
                            continue
                        words = {word.letter: word.value for word in parse_words(line)}
                        if words.get("G") in (0, 1):
                            final_xy = (words.get("X", final_xy[0]), words.get("Y", final_xy[1]))
                retain_after_job(self, context, final_xy)
        except BaseException as exc:
            with self._lock:
                stopped_by_request = bool(
                    context.stop_event.is_set()
                    and self._last_controller_stop_at is not None
                    and self._last_controller_stop_at >= context.status.started_at
                )
            error = (
                context.session.receiver.failure
                if context.session.receiver is not None and context.session.receiver.failure
                else "Job stopped" if stopped_by_request else str(exc)
            )
            # After any failed streamed command, the controller's receive queue
            # and planner acknowledgement position are not provable. Keep the
            # transport subject to a reconnect boundary so stale acknowledgements
            # cannot be mistaken for later command responses.
            self._mark_controller_command_state_untrusted(
                context.session,
                reason=f"Controller job failed: {exc}",
            )
            LOGGER.error("Controller job failed: %s", exc)
            self._append_log("ERROR", f"Controller job failed: {exc}")
            self._best_effort_secondary_off(
                context="job cleanup",
                commands=context.air_assist_commands,
                # STOP cleanup cannot revive the failed owner in a later job
                # worker after the immediate STOP path deliberately retired it.
                allow_reopen=not stopped_by_request,
            )
        finally:
            with self._lock:
                is_current = self._active_job_context is context
                with self._stop_epoch_lock, (
                    context.session.receiver.terminal_evidence()
                    if context.session.receiver is not None
                    else nullcontext(None)
                ) as receive_failure:
                    error = error or receive_failure
                    if error is None and context.stop_event.is_set():
                        error = "Job stopped"
                    context.status.finished_at = time.time()
                    context.status.error = error
                    context.status.phase = (
                        "failed" if error is not None else "stopped" if context.cancel_event.is_set() else "complete"
                    )
                    if error is None and is_current and not context.cancel_event.is_set():
                        self._last_successful_job = {
                            "name": context.status.name,
                            "program_digest": program_digest,
                            "powered": requires_laser_authorization,
                            "started_at": context.status.started_at,
                            "finished_at": context.status.finished_at,
                            "completed_lines": context.status.completed_lines,
                            "total_lines": context.status.total_lines,
                            "backend": self.settings.backend,
                            "protocol": context.session.dialect.id,
                            "hardware_enabled": self.hardware_enabled,
                        }
                    # Publish running=False last on this exact job object. A
                    # superseded worker cannot overwrite a successor job.
                    context.status.running = False
                    if is_current:
                        self._job = context.status
                        self._active_job_context = None
                        self._clear_arm_authorization()
                        self._job_laser_authorized = False
                        if air_assist_off_acknowledged:
                            self._active_job_air_assist_off_commands = ()
                            self._active_job_air_assist_commands = None
                        if (
                            self._same_controller_session(
                                self._session,
                                context.session,
                            )
                            and self._controller_state
                            is ControllerState.JOB_RUNNING
                        ):
                            if receive_failure is not None:
                                self._invalidate_coordinate_reference()
                            coordinate_ready = bool(
                                self._coordinate_reference_ready
                                and self._coordinate_reference_session_generation
                                == context.session.generation
                            )
                            self._set_controller_state_locked(
                                (
                                    ControllerState.RECONNECT_REQUIRED
                                    if receive_failure is not None
                                    else ControllerState.READY_MOTION
                                    if coordinate_ready
                                    else ControllerState.READY_HOME_REQUIRED
                                ),
                                session=context.session,
                                failure=receive_failure,
                            )
            if receive_failure is not None:
                # Finish exact-session retirement outside publication locks;
                # a delayed receiver callback is harmless and idempotent.
                self._mark_controller_command_state_untrusted(
                    context.session, reason=receive_failure,
                )
            self._job_context.current = None
            self._job_context.pending_transaction = None
            self._job_context.last_stream_transaction = None

    def request_job_stop(self) -> None:
        """Abort the planner, retaining only independently verified stationary Z."""
        self.request_stop(_retain_z=True)

    def request_stop(self, emergency: bool = False, *, _recover: bool = True, _retain_z: bool = False) -> None:
        """Quarantine the exact session and issue bounded priority laser-off.

        Communication recovery is asynchronous and can publish only
        ``READY_HOME_REQUIRED``. It never homes, moves, arms, or resumes work.
        """

        stop_at = time.time()
        stop_call_deadline = time.monotonic() + _REALTIME_STOP_WRITE_DEADLINE_SECONDS
        with self._stop_epoch_lock:
            stopped_z = None
            if _retain_z and not emergency:
                try:
                    stopped_z = capture_stopped_z(self)
                except Exception:
                    # Optional retention can never prevent the priority abort.
                    stopped_z = None
            if _retain_z and stopped_z is None:
                emergency = True
            self._invalidate_retained_z("Software STOP discarded Z; reference the border again")
            self._stopped_z = stopped_z
            if stopped_z is not None:
                self._z_retention_reason = "Stop job: checking unchanged Ender Z after XY recovery"
            interrupt_secondary_motion = emergency or self._z_probe_active
            self._stop_epoch += 1
            if self.cpu_cooling_enabled and self._secondary_air_assist is not None:
                # Read the generation snapshot without waiting for the serial lock:
                # STOP must not wait for an auxiliary acknowledgement.
                self._cpu_cooling_session = (self._secondary_air_assist.owner._generation, -1)
            stop_epoch = self._stop_epoch
            self._authorization_epoch += 1
            self._job_stop.set()
            context = self._active_job_context
            if context is not None:
                context.stop_event.set()
            self._job_laser_authorized = False
            self._clear_arm_authorization()
        with self._lock:
            self._last_controller_stop_at = stop_at
            session = self._adopt_legacy_test_session_locked()
            candidate = self._candidate_session
            if session is not None or candidate is not None:
                if self._controller_state is not ControllerState.SHUTTING_DOWN:
                    self._set_controller_state_locked(ControllerState.STOPPING)
            self._session = None
            self._candidate_session = None
            self._candidate_connect_deadline = None
            self._transport = None
            self._invalidate_coordinate_reference()
            if not _recover:
                self._recovery_stop_epoch = None
            LOGGER.info(
                "primary controller STOP latched stop_epoch=%d emergency=%s "
                "generation=%s endpoint=%s protocol=%s recovery_requested=%s",
                stop_epoch,
                emergency,
                "-" if session is None else session.generation,
                "-" if session is None else session.resolved_endpoint,
                "-" if session is None else session.dialect.id,
                _recover,
            )

        for retired in (session, candidate):
            if retired is not None and retired.receiver is not None:
                retired.receiver.stop()

        quarantined: list[ControllerSession] = []
        for item in (session, candidate):
            if item is not None and all(
                item.transport is not existing.transport for existing in quarantined
            ):
                quarantined.append(item)

        if session is not None:
            stop_dialect = session.dialect
            # Between ACK and the next barrier, no transaction may be active
            # while accepted planner motion is still running. STOP always
            # retires GRBL authority; never infer physical idle from RPC/job
            # flags or line-transaction ownership.
            stop_policy = (
                stop_dialect.emergency_stop
                if emergency or session.dialect is GRBL_DIALECT
                else None
            )
            if stop_policy is not None and stop_policy.raw_command is not None:
                self._attempt_grbl_abort(session, deadline=stop_call_deadline)
        for item in quarantined:
            is_primary = session is not None and item.transport is session.transport
            item_stop_policy = (
                item.dialect.emergency_stop
                if emergency and is_primary
                else None
            )
            self._start_bounded_stop_cleanup(
                item,
                context=(
                    "software STOP"
                    if is_primary
                    else "software STOP candidate cleanup"
                ),
                deadline=stop_call_deadline,
                emergency_line=(
                    None if item_stop_policy is None else item_stop_policy.line_command
                ),
                emergency_success_log=(
                    None if item_stop_policy is None else item_stop_policy.success_log
                ),
                emergency_failure_label=(
                    None if item_stop_policy is None else item_stop_policy.failure_label
                ),
            )
        # The primary path above is authoritative and complete before this
        # independent bounded cleanup is even dispatched.  Never wait here for
        # the secondary exchange lock or its acknowledgement.
        self._laser_focus.invalidate()
        if self._z_probe is not None:
            self._z_probe.invalidate()
            self._z_probe_result = None
            if interrupt_secondary_motion:
                owner = self._z_probe.owner
                probe_generation = owner.generation

                def interrupt_probe() -> None:
                    try:
                        owner.interrupt_probe(probe_generation)
                    except Exception as exc:
                        self._append_log("ERROR", f"Secondary probe interruption failed: {exc}")

                threading.Thread(target=interrupt_probe, daemon=True, name="e3-probe-stop").start()
        try:
            self._queue_secondary_off(context="software STOP", allow_reopen=False,
                                      interrupt_on_failure=interrupt_secondary_motion)
        except Exception as exc:
            self._append_log(
                "ERROR",
                f"software STOP secondary OFF cleanup could not start: {exc}",
            )

        # Priority controller interruption above must never wait for a disk
        # flush. The in-memory revision already prevents a concurrent clean
        # checkpoint from being published by a stale shutdown worker.
        try:
            self._z_retention.discard()
        except Exception as exc:
            self._append_log("ERROR", f"Could not invalidate saved Z after STOP: {exc}")

        recovery_source = session or candidate
        if (
            _recover
            and recovery_source is not None
            and callable(
                getattr(recovery_source.transport, "synchronize_input", None)
            )
        ):
            self._schedule_controller_recovery(
                stop_epoch,
                session=recovery_source,
            )
        else:
            with self._lock:
                if self._controller_state is ControllerState.STOPPING:
                    self._set_controller_state_locked(
                        ControllerState.RECONNECT_REQUIRED
                        if _recover and recovery_source is not None
                        else ControllerState.DISCONNECTED
                    )

    def stop_job(self, emergency: bool = False, *, _recover: bool = True) -> None:
        self.request_stop(emergency=emergency, _recover=_recover)
        if (
            self._job_thread
            and self._job_thread.is_alive()
            and threading.current_thread() is not self._job_thread
        ):
            self._job_thread.join(timeout=1.5)

    def shutdown(self, *, deadline: float | None = None) -> None:
        """Permanently prevent publication and perform bounded fail-off cleanup."""

        with self._lock:
            if self._shutdown_requested:
                return
            self._shutdown_requested = True
            self._recovery_stop_epoch = None
        try:
            self.disconnect(deadline=deadline)
        finally:
            with self._lock:
                self._set_controller_state_locked(
                    ControllerState.SHUTTING_DOWN,
                    force_terminal=True,
                )
        with self._lock:
            recovery = self._recovery_thread
        if (
            recovery is not None
            and recovery.is_alive()
            and recovery is not threading.current_thread()
        ):
            timeout = 1.5
            if deadline is not None:
                timeout = max(0.0, min(timeout, deadline - time.monotonic()))
            recovery.join(timeout=timeout)

    def successful_job_receipt(
        self,
        program_digest: str,
        *,
        not_before: float,
    ) -> dict[str, Any] | None:
        """Return a completed exact-program receipt, never a prepared/running job."""

        if (
            type(program_digest) is not str
            or _PROGRAM_DIGEST_PATTERN.fullmatch(program_digest) is None
            or type(not_before) not in {int, float}
            or not math.isfinite(float(not_before))
        ):
            return None
        threshold = float(not_before)
        with self._lock:
            receipt = self._last_successful_job
            if (
                receipt is None
                or receipt.get("program_digest") != program_digest
                or float(receipt.get("finished_at") or 0.0) < threshold
            ):
                return None
            return dict(receipt)

    def status(self) -> dict[str, Any]:
        probe_reference = None if self._z_probe is None else self._z_probe.reference
        ender_z_telemetry = (None if self._z_probe is None else self._z_probe.owner.live_z_telemetry())
        secondary_status = None
        if self._secondary_air_assist is not None:
            snapshot = self._secondary_air_assist.status
            secondary_status = {
                "ready": snapshot.ready,
                "enabled": snapshot.enabled,
                "fault": snapshot.fault,
                "port": snapshot.port,
                "baudrate": snapshot.baudrate,
                "mapping_digest": snapshot.mapping_digest,
            }
        with self._lock:
            state = self._controller_state
            workpiece_focus = copy.deepcopy({
                "job_focus_required": self._laser_focus.job_focus_required,
                "job_focus": self._laser_focus.job_plan,
                "honeycomb_height_mm": self._laser_focus.honeycomb_height_mm,
                "job_focus_block_reason": (self._laser_focus.job_focus_block_reason
                                           if self._laser_focus.job_plan is None else None),
            })
            session = self._session or self._candidate_session
            session_snapshot = None if session is None else session.status_snapshot()
            diagnostics = (
                session.diagnostics
                if session is not None
                else self._last_session_diagnostics
            )
            session_diagnostics = (
                None if diagnostics is None else diagnostics.snapshot()
            )
            diagnostic_snapshot = (
                {
                    "state_revision": self._controller_state_revision,
                    "last_failure": self._last_controller_failure,
                    "last_failure_code": self._last_controller_failure_code,
                    "last_failed_command": self._last_controller_failed_command,
                    "last_successful_transaction": None,
                    "synchronization": None,
                    "last_successful_sync_at": None,
                    "firmware_identity": [],
                    "transcript": [],
                }
                if session_diagnostics is None
                else {
                    **session_diagnostics,
                    "state_revision": self._controller_state_revision,
                    "last_failure": (
                        session_diagnostics["last_failure"]
                        or self._last_controller_failure
                    ),
                    "last_failure_code": (
                        session_diagnostics["last_failure_code"]
                        or self._last_controller_failure_code
                    ),
                    "last_failed_command": (
                        session_diagnostics["last_failed_command"]
                        or self._last_controller_failed_command
                    ),
                }
            )
            diagnostic_snapshot.update(
                {
                    "failure_detail": diagnostic_snapshot["last_failure"],
                    "last_stop_at": self._last_controller_stop_at,
                    "last_recovery_at": self._last_controller_recovery_at,
                    "action_required": _CONTROLLER_ACTION_REQUIRED[state],
                }
            )
            connected = state in CONNECTED_CONTROLLER_STATES
            connecting = state in CONNECTING_CONTROLLER_STATES
            reconnect_required = state is ControllerState.RECONNECT_REQUIRED
            coordinate_reference_ready = bool(
                connected
                and self._session is not None
                and self._coordinate_reference_ready
                and self._coordinate_reference_session_generation
                == self._session.generation
                and state in {ControllerState.READY_MOTION, ControllerState.JOB_RUNNING}
            )
            jog_position = self._jog_position_mm
            job = self._job.to_dict()
            context = self._active_job_context
            pause = getattr(context, "pause", None)
            job_pause = {
                "supported": self._pause_supported(context),
                "state": pause.state if pause is not None else "unavailable",
                "revision": pause.revision if pause is not None else 0,
                "run_id": context.identity if context is not None else None,
                "available": bool(context is not None and self._pause_supported(context)
                                  and context.status.phase in {"streaming", "draining"}
                                  and not context.stop_event.is_set()
                                  and not context.cancel_event.is_set()),
                "cancelling": context is not None and context.cancel_event.is_set(),
                "cancel_available": bool(context is not None and self._pause_supported(context)
                                         and context.status.phase in {"streaming", "draining"}
                                         and not context.cancel_cleanup.is_set()
                                         and not context.cancel_event.is_set()
                                         and not context.stop_event.is_set()),
            }
            if job["running"] and pause is not None and pause.state != "running":
                job["phase"] = pause.state
            if job["running"] and context is not None and context.cancel_event.is_set():
                job["phase"] = "cancelling"
            last_successful_job = (
                None
                if self._last_successful_job is None
                else dict(self._last_successful_job)
            )
        armed = self.armed
        return {
            "connected": connected,
            "job_controls_supported": True,
            "connecting": connecting,
            "controller_state": state.value,
            "controller_session_generation": self._controller_session_generation,
            "controller_state_revision": self._controller_state_revision,
            "controller_recovery_in_progress": state is ControllerState.RECOVERING,
            "controller_action_required": _CONTROLLER_ACTION_REQUIRED[state],
            "controller_session": session_snapshot,
            "controller_diagnostics": diagnostic_snapshot,
            "backend": self.settings.backend,
            "hardware_enabled": self.hardware_enabled,
            "laser_lockout": self.laser_lockout,
            "protocol": self._protocol,
            "port": self._active_port,
            "baudrate": self._active_baudrate,
            "allow_motion": self.settings.allow_motion,
            "coordinate_reference_ready": coordinate_reference_ready,
            "coordinate_reference_session_generation": (
                self._coordinate_reference_session_generation
                if coordinate_reference_ready
                else None
            ),
            "coordinate_state_reference": self._coordinate_state_reference,
            "jog_position_mm": (
                None
                if jog_position is None
                else {"x": jog_position[0], "y": jog_position[1]}
            ),
            "jog_ready": bool(
                state is ControllerState.READY_MOTION
                and coordinate_reference_ready
                and jog_position is not None
                and not armed
                and not job["running"]
            ),
            "max_travel_feed_mm_min": self.settings.max_travel_feed_mm_min,
            "controller_reconnect_required": reconnect_required,
            "armed": armed,
            "armed_until": self._armed_until if armed else None,
            "arm_phrase": self.ARM_PHRASE,
            "secondary_air_assist": secondary_status,
            "ender_z_telemetry": ender_z_telemetry,
            "z_retention": self._retained_z_status(),
            "workpiece_focus": workpiece_focus,
            "honeycomb_height_mm": workpiece_focus["honeycomb_height_mm"],
            "setup_evidence": self.setup_evidence_snapshot(),
            "z_probe": {
                "available": self._z_probe is not None and not _PROBE_SUSPENSION_REASON,
                "unavailable_reason": _PROBE_SUSPENSION_REASON or None,
                "active": self._z_probe_active or self._focus_operation_active,
                "reference_ready": bool(
                    not _PROBE_SUSPENSION_REASON
                    and self._z_probe is not None and probe_reference is not None
                    and probe_reference.controller_generation == self._z_probe.owner.generation
                    and probe_reference.primary_generation == self._controller_session_generation
                    and probe_reference.stop_epoch == self._stop_epoch
                ),
            },
            "job": job,
            "job_pause": job_pause,
            "last_successful_job": last_successful_job,
            "log": list(self._log)[-80:],
        }
