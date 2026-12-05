"""Windows facade for the Pi-owned ``E3MACHINE/2`` machine service.

The desktop remains responsible for deterministic program preflight and upload.
Once ``job.start`` is acknowledged, the Raspberry Pi owns execution.  Status
monitoring is deliberately observational: losing this client is never a run
enable signal and never stops an accepted job.
"""

from __future__ import annotations

import copy
import hashlib
import logging
import math
import re
import socket
import threading
import time
import uuid
from collections.abc import Mapping
from contextlib import contextmanager
from typing import Any

from ..air_assist import AirAssistMode, coerce_air_assist_mode
from ..config import LaserSettings, MachineSettings
from ..errors import MachineError, SafetyError
from ..operation_focus import CAPABILITY as OPERATION_FOCUS_CAPABILITY
from ..operation_focus import validate_targets
from ..raster_safety import CAPABILITY as RASTER_TRAVEL_CAPABILITY
from ..raster_safety import SURFACE_CAPABILITY as RASTER_SURFACE_TRAVEL_CAPABILITY
from ..raster_safety import parse_raster_travel_envelope
from .job_focus import CAPABILITY as JOB_FOCUS_CAPABILITY
from .job_focus import WORKPIECE_FOCUS_CAPABILITY
from .job_focus import attach as attach_job_focus
from .laser_focus import CLICK_CAPABILITY as FOCUS_CLICK_CAPABILITY
from .laser_focus import (
    MANUAL_HEIGHT_CAPABILITY,
    THICKNESS_CAPABILITY,
    validate_setup_evidence,
    validate_thickness_plan,
)
from .laser_focus import PI_CAPABILITY as FOCUS_CAPABILITY
from .laser_focus import RECOVERY_CAPABILITY as FOCUS_RECOVERY_CAPABILITY
from .laser_focus import XY_CAPABILITY as FOCUS_XY_CAPABILITY
from .laser_focus import XY_RECOVERY_CAPABILITY as FOCUS_XY_RECOVERY_CAPABILITY
from .laser_focus import validate_request as validate_focus_request
from .mainboard import validate_control
from .material_surface import CAPABILITY as MATERIAL_SURFACE_CAPABILITY
from .material_surface import snapshot_from_plan, validate_program_binding
from .network_transport import bridge_token_from_environment, parse_bridge_uri
from .pi_job_protocol import (
    ACTION_JOB_ACTIVE,
    ACTION_JOB_BEGIN,
    ACTION_JOB_CANCEL,
    ACTION_JOB_FINALIZE,
    ACTION_JOB_PAUSE,
    ACTION_JOB_RESULT,
    ACTION_JOB_RESUME,
    ACTION_JOB_START,
    ACTION_JOB_STATUS,
    ACTION_JOB_STOP,
    CAPABILITY_PI_COHERENT_STATUS,
    CAPABILITY_PI_COMPRESSED_UPLOAD,
    CAPABILITY_PI_CONTROL_OWNER,
    CAPABILITY_PI_CONTROLLER_SESSION,
    CAPABILITY_PI_EXECUTION_POLICY_DIAGNOSTICS,
    CAPABILITY_PI_OWNED_JOBS,
    CAPABILITY_PI_SECONDARY_MARLIN_FAN,
    CAPABILITY_PI_STRUCTURED_ERRORS,
    MAX_EXPANDED_CHUNK_BYTES,
    MAX_JOB_BYTES,
    MAX_UPLOAD_CHUNK_BYTES,
    PROTOCOL_VERSION,
    PiJobProtocolError,
    authenticate_client,
    encode_upload_piece,
    request_response,
    validate_job_name,
)
from .pi_job_service import (
    EXECUTION_POLICY_MISMATCH_ERROR,
    canonical_program_bytes,
    execution_policy_diagnostic_profile,
    execution_policy_digest,
)
from .pi_machine_server import (
    ACTION_JOB_LATEST,
    ACTION_MACHINE_COMMAND,
    ACTION_MACHINE_CONNECT,
    ACTION_MACHINE_CONTROL_RELEASE,
    ACTION_MACHINE_DISCONNECT,
    ACTION_MACHINE_FOCUS,
    ACTION_MACHINE_JOG,
    ACTION_MACHINE_MAINBOARD,
    ACTION_MACHINE_PREPARE_JOB_START,
    ACTION_MACHINE_PREPARE_PHOTO_POSITION,
    ACTION_MACHINE_PROBE_Z,
    ACTION_MACHINE_REALTIME_POSITION,
    ACTION_MACHINE_REPLACE_CONNECTION,
    ACTION_MACHINE_STATUS,
    ACTION_MACHINE_STEPPER_HOLD,
    ACTION_MACHINE_STEPPER_HOLD_RELEASE,
    ACTION_SERVICE_CAPABILITIES,
)
from .service import MachineService, ValidatedProgram
from .z_limits import HARD_MAX_Z_MM, MIN_Z_MM, PI_Z_CAPABILITY, validate_max_z
from .z_probe import finite_number

_DEFAULT_RPC_TIMEOUT_SECONDS = 130.0
_FOCUS_XY_RECOVERY_RPC_TIMEOUT_SECONDS = 360.0
_CONNECT_RPC_TIMEOUT_SECONDS = 20.0
_MONITOR_RPC_TIMEOUT_SECONDS = 0.75
_STOP_RPC_TIMEOUT_SECONDS = 1.0
_SHUTDOWN_DISCONNECT_TIMEOUT_SECONDS = 0.75
_SHUTDOWN_DETACH_JOIN_SECONDS = 0.05
_HOLD_CONNECT_TIMEOUT_SECONDS = 5.0
_HOLD_SESSION_TIMEOUT_SECONDS = 180.0
_DEFAULT_MONITOR_INTERVAL_SECONDS = 0.75
_MAX_MONITOR_BACKOFF_SECONDS = 8.0
_MACHINE_STATUS_MAX_AGE_SECONDS = 3.0
_NODE_CONTACT_MAX_AGE_SECONDS = 5.0
_MAX_CLIENT_DIAGNOSTIC_JOBS = 8
_MAX_LOCAL_JOB_IDENTITIES = 32
_START_RECOVERY_POLL_SECONDS = 2.0
_START_RECOVERY_POLL_INTERVAL_SECONDS = 0.1
_PROGRAM_DIGEST_PATTERN = re.compile(r"^[0-9a-f]{64}$")
_STRUCTURED_CODE_PATTERN = re.compile(r"^[a-z][a-z0-9_.-]{0,63}$")
_ACTION_REQUIRED_PATTERN = re.compile(r"^[a-z][a-z0-9_.-]{0,63}$")
_CONTROLLER_STATES = frozenset(
    {
        "DISCONNECTED",
        "OPENING",
        "SYNCHRONIZING",
        "READY_HOME_REQUIRED",
        "READY_MOTION",
        "JOB_RUNNING",
        "STOPPING",
        "RECOVERING",
        "RECONNECT_REQUIRED",
        "FAULTED",
        "SHUTTING_DOWN",
    }
)
_ACTIVE_JOB_STATES = frozenset({"starting", "running", "stopping"})
_TERMINAL_JOB_STATES = frozenset(
    {"complete", "failed", "stopped", "interrupted", "deleted"}
)
_CLIENT_POLICY_MISMATCH_ERROR = (
    "Windows and Pi machine-safety settings do not match. "
    "Open Machine Setup / Machine Manager or inspect node diagnostics."
)
_SESSION_MUTATING_ACTIONS = frozenset(
    {
        ACTION_JOB_CANCEL,
        ACTION_JOB_PAUSE,
        ACTION_JOB_RESUME,
        ACTION_MACHINE_PROBE_Z,
        ACTION_MACHINE_MAINBOARD,
        ACTION_MACHINE_FOCUS,
        ACTION_MACHINE_CONNECT,
        ACTION_MACHINE_DISCONNECT,
        ACTION_MACHINE_JOG,
        ACTION_MACHINE_PREPARE_JOB_START,
        ACTION_MACHINE_PREPARE_PHOTO_POSITION,
        ACTION_MACHINE_REALTIME_POSITION,
        ACTION_MACHINE_REPLACE_CONNECTION,
        ACTION_MACHINE_COMMAND,
        ACTION_MACHINE_STEPPER_HOLD,
        ACTION_JOB_START,
    }
)

LOGGER = logging.getLogger(__name__)


class _RemoteRequestRejected(MachineError):
    """The Pi returned a complete, authenticated rejection response."""

    def __init__(
        self,
        message: str,
        *,
        error_code: str | None = None,
        retryable: bool = False,
        action_required: str | None = None,
    ) -> None:
        super().__init__(message)
        self.error_code = error_code
        self.code = error_code
        self.retryable = retryable
        self.action_required = action_required


def _polygon_payload(
    polygon: tuple[tuple[float, float], ...] | None,
) -> list[list[float]] | None:
    if polygon is None:
        return None
    return [[float(x), float(y)] for x, y in polygon]


def _job_state(record: Mapping[str, Any] | None) -> str:
    if record is None:
        return "idle"
    raw = record.get("state", record.get("phase", "idle"))
    return raw.lower() if isinstance(raw, str) else "idle"


def _validated_ender_z_telemetry(raw: object) -> dict[str, Any] | None:
    """Reject malformed observation data without changing machine authority."""
    if not isinstance(raw, Mapping):
        return None
    value = dict(raw)
    if any(type(value.get(key)) is not bool for key in ("supported", "valid", "known", "homing", "moving")):
        return None
    generation, sequence = value.get("controller_generation"), value.get("sequence")
    z, age = value.get("z_mm"), value.get("age_seconds")
    if type(generation) is not int or generation < 0:
        return None
    if sequence is not None and (type(sequence) is not int or not 0 <= sequence <= 0xFFFFFFFF):
        return None
    if z is not None and (type(z) not in {int, float} or not math.isfinite(z) or not -1000 <= z <= 1000):
        return None
    if age is not None and (type(age) not in {int, float} or not math.isfinite(age) or age < 0):
        return None
    if value["homing"] and value["known"]:
        return None
    value["valid"] = bool(value["valid"] and value["supported"] and z is not None
                          and sequence is not None and age is not None and age <= 1.5)
    return value


class RemoteMachineService:
    """MachineService-compatible client whose execution owner is the Pi."""

    ARM_PHRASE = MachineService.ARM_PHRASE
    pi_owned_execution = True

    def __init__(
        self,
        settings: MachineSettings,
        laser_settings: LaserSettings,
        hardware_enabled: bool = False,
        laser_lockout: bool = False,
        *,
        monitor_interval_seconds: float = _DEFAULT_MONITOR_INTERVAL_SECONDS,
    ) -> None:
        if type(hardware_enabled) is not bool:
            raise TypeError("hardware_enabled must be an exact boolean")
        if type(laser_lockout) is not bool:
            raise TypeError("laser_lockout must be an exact boolean")
        if type(monitor_interval_seconds) not in {int, float} or not math.isfinite(
            float(monitor_interval_seconds)
        ):
            raise TypeError("monitor_interval_seconds must be a finite number")
        if float(monitor_interval_seconds) <= 0.0:
            raise ValueError("monitor_interval_seconds must be positive")

        self.settings = settings
        self.laser_settings = laser_settings
        self.hardware_enabled = hardware_enabled
        self.laser_lockout = laser_lockout
        if settings.backend != "serial":
            raise MachineError(
                "Remote Pi machine execution requires machine.backend='serial'"
            )
        self._target = parse_bridge_uri(settings.port)

        # This instance is never connected.  It is the single local authority
        # for parsing and binding ValidatedProgram values before any upload.
        self._policy = MachineService(
            settings,
            laser_settings,
            hardware_enabled=hardware_enabled,
            laser_lockout=laser_lockout,
        )

        self._state_lock = threading.RLock()
        self._operation_lock = threading.Lock()
        self._capability_lock = threading.Lock()
        self._stop_epoch_lock = threading.Lock()
        self._operation_context = threading.local()
        self._stop_epoch = 0
        self._authorization_epoch = 0

        self._armed_until = 0.0
        self._armed_until_monotonic = 0.0
        self._armed_program_digest: str | None = None
        self._armed_authorization_phrase: str | None = None

        self._upload_job_id: str | None = None
        self._accepted_job_id: str | None = None
        self._tracked_job_id: str | None = None
        self._tracked_program_digest: str | None = None
        self._start_ownership_uncertain = False
        self._client_diagnostics: dict[str, dict[str, int | float]] = {}
        self._local_job_created_at: dict[str, float] = {}

        self._monitor_interval_seconds = float(monitor_interval_seconds)
        self._live_z_poll_count = 0
        self._monitor_stop = threading.Event()
        self._monitor_thread: threading.Thread | None = None
        self._monitor_requested = False
        self._detached = False
        self._shutdown_started = False
        self._shutdown_idle_disconnect_allowed: bool | None = None
        self._capabilities_verified = False
        self._policy_diagnostics_supported = False
        self._session_metadata_supported = False
        self._structured_errors_supported = False
        self._coherent_status_supported = False
        self._client_id = str(uuid.uuid4())
        self._control_ownership_supported = False
        self._control_owner_id: str | None = None
        self._control_owner_revision: int | None = None
        self._control_claimed = False
        self._control_claim_attempted = False
        self._control_request_sequence = 0
        self._node_boot_id: str | None = None
        self._node_build: dict[str, str] | None = None
        self._node_capabilities: tuple[str, ...] | None = None
        self._controller_state_revision: int | None = None
        self._controller_session_generation: int | None = None
        self._controller_state: str | None = None
        self._last_machine_status_monotonic: float | None = None
        self._last_node_response_monotonic: float | None = None
        self._machine_observation_sequence = 0
        self._job_observation_sequence = 0
        self._job_submission: dict[str, Any] | None = None
        self._monitor_wake = threading.Event()
        self._retired_boot_ids: set[str] = set()
        self._selected_job_focus: dict[str, Any] | None = None
        self._material_honeycomb_height: float | None = None
        self._setup_evidence: dict[str, Any] | None = None
        self._job_focus_required = False
        self._workpiece_focus_observed = False
        self._focus_observation_epoch = 0
        self._job_focus_block_reason = "Refresh the measured workpiece focus before starting a powered job"

        self._hold_lock = threading.RLock()
        self._hold_context = threading.local()

        self._status_cache = self._initial_status()

    def _initial_status(self) -> dict[str, Any]:
        status = copy.deepcopy(self._policy.status())
        status.update(
            {
                "port": self.settings.port,
                "node_protocol": PROTOCOL_VERSION,
                "execution_target": "pi",
                "execution_owner": "pi",
                "pi_owned_execution": True,
                "monitor_connected": False,
                "status_stale": True,
                "status_error": None,
                "status_refresh_error": None,
                "node_reachable": False,
                "job_status_error": None,
                "node_boot_id": None,
                "node_build": None,
                "node_capabilities": None,
                "state_revision": None,
                "controller_session_generation": None,
            }
        )
        status["job"] = self._normalize_job(status.get("job"))
        return status

    @property
    def connected(self) -> bool:
        with self._state_lock:
            return self._status_cache.get("connected") is True

    @property
    def armed(self) -> bool:
        with self._state_lock:
            self._expire_arm_locked()
            return self._armed_program_digest is not None

    @property
    def pi_owned_job_active(self) -> bool:
        with self._state_lock:
            if self._start_ownership_uncertain:
                return True
            job = self._status_cache.get("job")
            return bool(
                isinstance(job, Mapping)
                and job.get("ownership_accepted") is True
                and _job_state(job) in _ACTIVE_JOB_STATES
            )

    def _clear_arm_locked(self) -> None:
        self._armed_until = 0.0
        self._armed_until_monotonic = 0.0
        self._armed_program_digest = None
        self._armed_authorization_phrase = None

    def _expire_arm_locked(self) -> None:
        if (
            self._armed_program_digest is not None
            and time.monotonic() >= self._armed_until_monotonic
        ):
            self._clear_arm_locked()

    def operation_generation(self) -> int:
        with self._stop_epoch_lock:
            return self._stop_epoch

    @contextmanager
    def operation_scope(self, generation: int):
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
        return self.operation_generation() if bound is None else int(bound)

    def _require_operation_current(self, generation: int) -> None:
        with self._stop_epoch_lock:
            if self._stop_epoch != generation:
                raise MachineError("Operation was cancelled by software STOP")

    def _require_hardware_authority(self) -> None:
        if self.hardware_enabled is not True:
            raise SafetyError(
                "The current process was not granted hardware authority and cannot "
                "control the remote Pi machine"
            )

    def _require_explicit_protocol_binding(self) -> None:
        if self.settings.protocol not in {"grbl", "marlin"}:
            raise MachineError(
                "Remote Pi machine execution requires an explicit matching "
                "machine.protocol of grbl or marlin; auto cannot bind the Pi safety "
                "policy"
            )

    @staticmethod
    def _request_id() -> str:
        return str(uuid.uuid4())

    def _validate_response(
        self,
        response: object,
        *,
        request_id: str,
        action: str,
    ) -> dict[str, Any]:
        if not isinstance(response, dict):
            raise PiJobProtocolError(
                f"Remote {action} response was not a JSON object"
            )
        if response.get("request_id") != request_id:
            raise PiJobProtocolError(
                f"Remote {action} response did not match its request ID"
            )
        if self._control_ownership_supported:
            self._response_metadata(response, required=True)
            self._accept_control_metadata(response)
        if response.get("ok") is False:
            raw_error = response.get("error")
            detail = (
                raw_error
                if isinstance(raw_error, str) and raw_error
                else f"Remote {action} request was rejected"
            )
            if detail == EXECUTION_POLICY_MISMATCH_ERROR:
                detail = _CLIENT_POLICY_MISMATCH_ERROR
            error_code = response.get("error_code")
            retryable = response.get("retryable", False)
            action_required = response.get("action_required")
            with self._state_lock:
                structured = self._structured_errors_supported
                session_metadata = self._session_metadata_supported
            if structured and (
                type(error_code) is not str
                or _STRUCTURED_CODE_PATTERN.fullmatch(error_code) is None
                or type(retryable) is not bool
                or (
                    action_required is not None
                    and (
                        type(action_required) is not str
                        or _ACTION_REQUIRED_PATTERN.fullmatch(action_required) is None
                    )
                )
            ):
                raise _RemoteRequestRejected(
                    " ".join(detail.split())[:512]
                    + " (rejection omitted structured error metadata)"
                )
            if session_metadata:
                try:
                    self._response_metadata(response, required=True)
                except PiJobProtocolError as exc:
                    raise _RemoteRequestRejected(
                        " ".join(detail.split())[:512]
                        + " (rejection contained invalid session metadata)"
                    ) from exc
            raise _RemoteRequestRejected(
                " ".join(detail.split())[:512],
                error_code=error_code if type(error_code) is str else None,
                retryable=retryable is True,
                action_required=(
                    action_required if type(action_required) is str else None
                ),
            )
        if response.get("ok") is not True:
            raise PiJobProtocolError(
                f"Remote {action} response omitted an exact success flag"
            )
        return response

    def _accept_control_metadata(self, response: Mapping[str, Any]) -> None:
        """Operator ownership has its own revision, independent of USB state."""
        owner = response.get("control_owner_client_id")
        revision = response.get("control_owner_revision")
        leased = response.get("control_owner_leased")
        try:
            valid_owner = owner is None or (
                type(owner) is str and str(uuid.UUID(owner)) == owner
            )
        except ValueError:
            valid_owner = False
        if (not valid_owner or type(revision) is not int or revision < 0
            or type(leased) is not bool or (owner is None and leased)):
            raise PiJobProtocolError("Pi returned invalid control ownership metadata")
        with self._state_lock:
            if response.get("boot_id") != self._node_boot_id:
                return
            if self._control_owner_revision is not None:
                if revision < self._control_owner_revision:
                    return
                if revision == self._control_owner_revision and owner != self._control_owner_id:
                    raise PiJobProtocolError("Pi control owner changed without a new revision")
            self._control_owner_id = owner
            self._control_owner_revision = revision
            self._control_claimed = owner == self._client_id and not self._detached

    def _control_status_locked(self) -> dict[str, Any]:
        owned = self._control_claimed and not self._detached
        in_use = self._control_ownership_supported and self._control_owner_id not in {None, self._client_id}
        return {
            "control_ownership_supported": self._control_ownership_supported,
            "control_owner_client_id": self._control_owner_id,
            "control_owned": owned,
            "control_in_use": in_use,
            "control_status": (
                "Pi is in use by another E3 app. Disconnect that app first."
                if in_use else "Connect to take control of the Pi."
                if self._control_ownership_supported and not owned else None
            ),
        }

    def _response_metadata(
        self,
        response: Mapping[str, Any],
        *,
        required: bool | None = None,
    ) -> tuple[str, int, int, str, dict[str, str]] | None:
        if required is None:
            with self._state_lock:
                required = self._session_metadata_supported
        fields = (
            response.get("boot_id"),
            response.get("state_revision"),
            response.get("controller_session_generation"),
            response.get("controller_state"),
            response.get("build"),
        )
        if not required and all(value is None for value in fields):
            return None
        if response.get("protocol_version") != PROTOCOL_VERSION:
            raise PiJobProtocolError(
                "Remote response contained an invalid protocol version"
            )
        boot_id, state_revision, session_generation, controller_state, raw_build = fields
        try:
            canonical_boot_id = str(uuid.UUID(boot_id)) if type(boot_id) is str else ""
        except ValueError:
            canonical_boot_id = ""
        if canonical_boot_id != boot_id:
            raise PiJobProtocolError("Remote response contained an invalid Pi boot ID")
        if type(state_revision) is not int or state_revision < 0:
            raise PiJobProtocolError("Remote response contained an invalid state revision")
        if type(session_generation) is not int or session_generation < 0:
            raise PiJobProtocolError(
                "Remote response contained an invalid controller-session generation"
            )
        if (
            type(controller_state) is not str
            or controller_state not in _CONTROLLER_STATES
        ):
            raise PiJobProtocolError("Remote response contained an invalid controller state")
        if not isinstance(raw_build, Mapping):
            raise PiJobProtocolError("Remote response contained invalid build identity")
        version = raw_build.get("version")
        revision = raw_build.get("revision")
        if (
            type(version) is not str
            or not version
            or len(version) > 128
            or type(revision) is not str
            or not revision
            or len(revision) > 128
        ):
            raise PiJobProtocolError("Remote response contained invalid build identity")
        return (
            boot_id,
            state_revision,
            session_generation,
            controller_state,
            {"version": version, "revision": revision},
        )

    def _commit_response_metadata(
        self,
        response: Mapping[str, Any],
        *,
        required: bool | None = None,
    ) -> tuple[bool, bool]:
        metadata = self._response_metadata(response, required=required)
        if metadata is None:
            return True, False
        boot_id, state_revision, session_generation, controller_state, build = metadata
        with self._state_lock:
            if boot_id in self._retired_boot_ids:
                return False, False
            previous_boot = self._node_boot_id
            boot_changed = previous_boot is not None and previous_boot != boot_id
            if previous_boot == boot_id:
                if self._node_build is not None and self._node_build != build:
                    raise PiJobProtocolError(
                        "Remote response changed build identity without a Pi restart"
                    )
                if (
                    self._controller_state_revision is not None
                    and state_revision < self._controller_state_revision
                ) or (
                    self._controller_session_generation is not None
                    and session_generation < self._controller_session_generation
                ):
                    return False, False
                if (
                    self._controller_state_revision == state_revision
                    and self._controller_state is not None
                    and controller_state != self._controller_state
                ):
                    raise PiJobProtocolError(
                        "Remote response changed controller state without a new revision"
                    )
            if boot_changed:
                self._retired_boot_ids.add(previous_boot)
                self._capabilities_verified = False
                self._policy_diagnostics_supported = False
                self._structured_errors_supported = False
                self._coherent_status_supported = False
                self._node_capabilities = None
                self._control_ownership_supported = False
                self._control_owner_id = None
                self._control_owner_revision = None
                self._control_claimed = False
                self._control_claim_attempted = False
                self._authorization_epoch += 1
                self._clear_arm_locked()
            if boot_changed or (
                self._controller_session_generation is not None
                and self._controller_session_generation != session_generation
            ):
                self._selected_job_focus = None
                self._workpiece_focus_observed = False
                self._job_focus_block_reason = "Controller session changed; reference and measure the workpiece again"
            if (
                boot_changed
                or self._controller_state_revision != state_revision
                or self._controller_session_generation != session_generation
            ):
                # Metadata from a job-only reply cannot refresh the rest of a
                # machine snapshot from an older controller state/generation.
                self._status_cache["status_stale"] = True
                self._status_cache["monitor_connected"] = False
                self._monitor_wake.set()
            self._node_boot_id = boot_id
            self._node_build = build
            self._controller_state_revision = state_revision
            self._controller_session_generation = session_generation
            self._controller_state = controller_state
            if self._control_ownership_supported:
                self._accept_control_metadata(response)
            self._status_cache.update(
                {
                    "node_boot_id": boot_id,
                    "node_build": copy.deepcopy(build),
                    "node_capabilities": (
                        None
                        if self._node_capabilities is None
                        else list(self._node_capabilities)
                    ),
                    "state_revision": state_revision,
                    "controller_state": controller_state,
                    "controller_session_generation": session_generation,
                }
            )
        return True, boot_changed

    def _rpc(
        self,
        action: str,
        payload: Mapping[str, Any] | None = None,
        *,
        timeout: float = _DEFAULT_RPC_TIMEOUT_SECONDS,
        deadline: float | None = None,
    ) -> dict[str, Any]:
        request_id = self._request_id()
        request: dict[str, Any] = {"request_id": request_id, "action": action}
        if payload:
            request.update(payload)
        with self._state_lock:
            metadata_supported = self._session_metadata_supported
            boot_id = self._node_boot_id
            session_generation = self._controller_session_generation
            control_supported = self._control_ownership_supported
            owner_revision = self._control_owner_revision
            detached = self._detached
            control_sequence = None
            if action in {
                ACTION_MACHINE_CONNECT, ACTION_MACHINE_REPLACE_CONNECTION,
                ACTION_JOB_START, ACTION_MACHINE_DISCONNECT,
            }:
                self._control_request_sequence += 1
                control_sequence = self._control_request_sequence
                if action != ACTION_MACHINE_DISCONNECT:
                    self._control_claim_attempted = True
        if metadata_supported and action in _SESSION_MUTATING_ACTIONS:
            request["client_id"] = self._client_id
            if control_supported:
                request["control_lease"] = True
                if action == ACTION_MACHINE_DISCONNECT:
                    request["expected_control_owner_revision"] = owner_revision
            if boot_id is not None:
                request.setdefault("expected_boot_id", boot_id)
            if session_generation is not None:
                request.setdefault("expected_session_generation", session_generation)
        if control_supported and action == ACTION_MACHINE_STATUS and not detached:
            request["client_id"] = self._client_id
        if control_supported and action == ACTION_MACHINE_CONTROL_RELEASE:
            request["client_id"] = self._client_id
            request["expected_boot_id"] = boot_id
        request_kwargs: dict[str, float] = {"timeout": timeout}
        if deadline is not None:
            request_kwargs["deadline"] = deadline
        started = time.monotonic()
        try:
            response = request_response(
                self._target.host,
                self._target.port,
                bridge_token_from_environment(),
                request,
                **request_kwargs,
            )
            # An authenticated reply proves contact, not machine authority.
            with self._state_lock:
                self._last_node_response_monotonic = time.monotonic()
            result = self._validate_response(
                response, request_id=request_id, action=action,
            )
            with self._state_lock:
                if (control_sequence == self._control_request_sequence
                        and not control_supported and not self._detached) and action in {
                    ACTION_MACHINE_CONNECT, ACTION_MACHINE_REPLACE_CONNECTION, ACTION_JOB_START,
                }:
                    self._control_claimed = True
                if (action == ACTION_MACHINE_DISCONNECT
                        and control_sequence == self._control_request_sequence):
                    self._control_claimed = False
                    self._control_claim_attempted = False
            return result
        except MachineError as exc:
            if isinstance(exc, _RemoteRequestRejected) and exc.error_code == "controller.in_use":
                with self._state_lock:
                    if control_sequence == self._control_request_sequence:
                        self._control_claim_attempted = False
            LOGGER.warning(
                "Pi request failed action=%s request=%s elapsed_seconds=%.3f "
                "timeout_seconds=%.3f error=%s detail=%s",
                action, request_id[:8], time.monotonic() - started,
                timeout, type(exc).__name__, " ".join(str(exc).split())[:512],
            )
            raise

    def _require_capabilities(
        self,
        *,
        timeout: float = _DEFAULT_RPC_TIMEOUT_SECONDS,
        deadline: float | None = None,
    ) -> None:
        # Keep an offline legacy profile inspectable in setup/UI, but fail before
        # the first controller, upload, or monitoring RPC.  The Pi resolves one
        # concrete dialect and Windows must bind the same policy explicitly.
        self._require_explicit_protocol_binding()
        with self._state_lock:
            if self._capabilities_verified:
                return
        capability_lock_acquired = False
        if deadline is None:
            self._capability_lock.acquire()
            capability_lock_acquired = True
        else:
            remaining = min(float(timeout), deadline - time.monotonic())
            if remaining <= 0.0:
                raise PiJobProtocolError(
                    "Remote machine shutdown deadline expired before capability "
                    "verification"
                )
            capability_lock_acquired = self._capability_lock.acquire(timeout=remaining)
            if not capability_lock_acquired:
                raise PiJobProtocolError(
                    "Remote machine shutdown deadline expired waiting for capability "
                    "verification"
                )
        try:
            with self._state_lock:
                if self._capabilities_verified:
                    return
            rpc_timeout = float(timeout)
            if deadline is not None:
                rpc_timeout = min(rpc_timeout, deadline - time.monotonic())
                if rpc_timeout <= 0.0:
                    raise PiJobProtocolError(
                        "Remote machine shutdown deadline expired before capability "
                        "request"
                    )
            response = self._rpc(
                ACTION_SERVICE_CAPABILITIES,
                timeout=rpc_timeout,
                deadline=deadline,
            )
            capabilities = response.get("capabilities")
            actions = response.get("actions")
            if response.get("protocol_version") != PROTOCOL_VERSION:
                raise PiJobProtocolError(
                    "Remote machine capability response did not match E3MACHINE/2"
                )
            if (
                not isinstance(capabilities, list)
                or any(
                    type(capability) is not str
                    or not capability
                    or len(capability) > 128
                    for capability in capabilities
                )
                or len(set(capabilities)) != len(capabilities)
                or CAPABILITY_PI_OWNED_JOBS not in capabilities
                or not isinstance(actions, Mapping)
                or ACTION_JOB_START not in actions
                or ACTION_JOB_STATUS not in actions
                or ACTION_JOB_STOP not in actions
                or ACTION_JOB_LATEST not in actions
            ):
                raise PiJobProtocolError(
                    "The remote node does not advertise the required Pi-owned job "
                    "capability; update/start the combined Pi node"
                )
            air_assist_mode = coerce_air_assist_mode(
                self.settings.air_assist.mode
            )
            if (
                air_assist_mode is AirAssistMode.SECONDARY_MARLIN_FAN
                and CAPABILITY_PI_SECONDARY_MARLIN_FAN not in capabilities
            ):
                raise PiJobProtocolError(
                    "The remote node does not advertise the required Pi-owned "
                    "secondary Marlin fan capability; update/start the combined Pi node"
                )
            session_metadata_supported = (
                CAPABILITY_PI_CONTROLLER_SESSION in capabilities
            )
            if session_metadata_supported:
                accepted, _boot_changed = self._commit_response_metadata(
                    response,
                    required=True,
                )
                if not accepted:
                    raise PiJobProtocolError(
                        "Remote capability response regressed controller state"
                    )
            with self._state_lock:
                self._node_capabilities = tuple(capabilities)
                self._status_cache["node_capabilities"] = list(capabilities)
                self._policy_diagnostics_supported = (
                    CAPABILITY_PI_EXECUTION_POLICY_DIAGNOSTICS in capabilities
                )
                self._session_metadata_supported = session_metadata_supported
                self._structured_errors_supported = (
                    CAPABILITY_PI_STRUCTURED_ERRORS in capabilities
                )
                self._coherent_status_supported = (
                    CAPABILITY_PI_COHERENT_STATUS in capabilities
                )
                self._control_ownership_supported = CAPABILITY_PI_CONTROL_OWNER in capabilities
                if self._control_ownership_supported:
                    if not session_metadata_supported or ACTION_MACHINE_CONTROL_RELEASE not in actions:
                        raise PiJobProtocolError("Pi control ownership requires session and release support")
                    self._accept_control_metadata(response)
                self._capabilities_verified = True
        finally:
            if capability_lock_acquired:
                self._capability_lock.release()

    def _require_controller_session_capability(self) -> None:
        with self._state_lock:
            supported = self._session_metadata_supported
        if not supported:
            raise PiJobProtocolError(
                "The remote node does not advertise pi-controller-session-v1; "
                "update/start the combined Pi node before controller operations"
            )

    @staticmethod
    def _normalize_job(raw: object) -> dict[str, Any]:
        record = copy.deepcopy(dict(raw)) if isinstance(raw, Mapping) else {}
        state = _job_state(record)
        raw_phase = record.get("phase")
        phase = raw_phase if isinstance(raw_phase, str) and raw_phase else state
        total_raw = record.get("total_lines", record.get("total_commands", 0))
        completed_raw = record.get(
            "completed_lines", record.get("completed_commands", 0)
        )
        total = total_raw if type(total_raw) is int and total_raw >= 0 else 0
        completed = (
            completed_raw
            if type(completed_raw) is int and 0 <= completed_raw <= total
            else 0
        )
        started_at = record.get("started_at")
        finished_at = record.get("finished_at")
        elapsed = record.get("elapsed_seconds")
        if type(elapsed) not in {int, float} or not math.isfinite(float(elapsed)):
            if type(started_at) in {int, float} and math.isfinite(float(started_at)):
                end = (
                    float(finished_at)
                    if type(finished_at) in {int, float}
                    and math.isfinite(float(finished_at))
                    else time.time()
                )
                elapsed = max(0.0, end - float(started_at))
            else:
                elapsed = None
        digest = record.get("program_digest", record.get("expected_sha256"))
        powered = record.get(
            "powered", record.get("requires_laser_authorization", False)
        )
        ownership_accepted = record.get("ownership_accepted") is True
        execution_owner = (
            "pi"
            if ownership_accepted
            else ("uncertain" if state == "starting" else "windows")
        )
        record.update(
            {
                "state": state,
                "running": ownership_accepted and state in _ACTIVE_JOB_STATES,
                "phase": phase,
                "name": record.get("name", ""),
                "total_lines": total,
                "completed_lines": completed,
                "progress": 0.0 if total == 0 else completed / total,
                "started_at": started_at,
                "finished_at": finished_at,
                "elapsed_seconds": elapsed,
                "error": record.get("error"),
                "program_digest": digest if isinstance(digest, str) else None,
                "powered": powered is True,
                "ownership_accepted": ownership_accepted,
                "execution_owner": execution_owner,
                "ownership_uncertain": state == "starting" and not ownership_accepted,
                "status_stale": record.get("status_stale") is True,
                "monitor_connected": record.get("monitor_connected") is True,
            }
        )
        return record

    def _observe_job_locked(
        self,
        record: Mapping[str, Any],
        *,
        accepted: bool | None = None,
    ) -> dict[str, Any]:
        job = self._normalize_job(record)
        self._job_observation_sequence += 1
        job_id = job.get("job_id")
        digest = job.get("program_digest")
        if isinstance(job_id, str):
            self._tracked_job_id = job_id
            diagnostics = self._client_diagnostics.get(job_id)
            if diagnostics is not None:
                job.update(diagnostics)
        if isinstance(digest, str):
            self._tracked_program_digest = digest
        state = _job_state(job)
        ownership_accepted = job.get("ownership_accepted") is True
        if ownership_accepted:
            if isinstance(job_id, str):
                self._accepted_job_id = job_id
            self._start_ownership_uncertain = False
        elif state in _ACTIVE_JOB_STATES:
            # Durable `starting` is written before controller open/Home/arm and
            # is not the ownership boundary. Keep cleanup non-destructive while
            # monitoring for the explicit acceptance marker.
            self._start_ownership_uncertain = True
        elif accepted is False:
            self._start_ownership_uncertain = False
        elif state in _TERMINAL_JOB_STATES:
            self._start_ownership_uncertain = False
        self._status_cache["job"] = job
        return job

    def _record_client_diagnostics(
        self,
        job_id: str,
        **values: int | float,
    ) -> None:
        with self._state_lock:
            diagnostics = self._client_diagnostics.setdefault(job_id, {})
            diagnostics.update(values)
            while len(self._client_diagnostics) > _MAX_CLIENT_DIAGNOSTIC_JOBS:
                oldest = next(iter(self._client_diagnostics))
                del self._client_diagnostics[oldest]
            cached_job = self._status_cache.get("job")
            if isinstance(cached_job, dict) and cached_job.get("job_id") == job_id:
                cached_job.update(diagnostics)
        LOGGER.info(
            "Pi job submission timing job=%s %s", job_id[:8],
            " ".join(f"{key}={value}" for key, value in sorted(values.items())),
        )

    def _record_local_job_identity(self, job_id: str, created_at: float) -> None:
        with self._state_lock:
            self._local_job_created_at[job_id] = created_at
            while len(self._local_job_created_at) > _MAX_LOCAL_JOB_IDENTITIES:
                oldest = next(iter(self._local_job_created_at))
                del self._local_job_created_at[oldest]

    def _cache_remote_status(
        self,
        raw_status: Mapping[str, Any],
        *,
        job_record: Mapping[str, Any] | None,
        response: Mapping[str, Any] | None = None,
        focus_observation_epoch: int | None = None,
    ) -> bool:
        status = copy.deepcopy(dict(raw_status))
        status["ender_z_telemetry"] = _validated_ender_z_telemetry(status.get("ender_z_telemetry"))
        with self._state_lock:
            boot_changed = False
            status["job_controls_supported"] = "pi-job-controls-v1" in (self._node_capabilities or ())
            old_pause = self._status_cache.get("job_pause")
            new_pause = status.get("job_pause")
            if (isinstance(old_pause, Mapping) and isinstance(new_pause, Mapping)
                    and (response is None or response.get("boot_id") == self._node_boot_id)
                    and status.get("controller_session_generation") == self._status_cache.get("controller_session_generation")
                    and old_pause.get("run_id") == new_pause.get("run_id")
                    and type(old_pause.get("revision")) is int and type(new_pause.get("revision")) is int
                    and old_pause["revision"] > new_pause["revision"]):
                status["job_pause"] = copy.deepcopy(old_pause)
            if response is not None:
                accepted, boot_changed = self._commit_response_metadata(response)
                if not accepted:
                    return False
            if WORKPIECE_FOCUS_CAPABILITY in (self._node_capabilities or ()):
                if focus_observation_epoch is None or focus_observation_epoch == self._focus_observation_epoch:
                    self._cache_workpiece_focus(status.get("workpiece_focus"))
                    try:
                        self._setup_evidence = validate_setup_evidence(
                            status.get("setup_evidence"), primary_generation=self._controller_session_generation,
                        ) if MATERIAL_SURFACE_CAPABILITY in (self._node_capabilities or ()) else None
                    except SafetyError as exc:
                        self._setup_evidence = None
                        raise PiJobProtocolError(str(exc)) from exc
                # An idle focus edit need not change the primary state revision.
                # A status request begun before its accepted reply cannot undo it.
                status["workpiece_focus"] = copy.deepcopy({
                    "job_focus_required": self._job_focus_required,
                    "job_focus": self._selected_job_focus,
                    "honeycomb_height_mm": self._material_honeycomb_height,
                    "job_focus_block_reason": (self._job_focus_block_reason
                                               if self._selected_job_focus is None else None),
                })
                status["honeycomb_height_mm"] = self._material_honeycomb_height
                status["setup_evidence"] = copy.deepcopy(self._setup_evidence)
            self._last_machine_status_monotonic = time.monotonic()
            self._last_node_response_monotonic = time.monotonic()
            self._machine_observation_sequence += 1
            previous_job = self._status_cache.get("job")
            monitor_connected = not self._detached
            status.update(
                {
                    "port": self.settings.port,
                    "node_protocol": PROTOCOL_VERSION,
                    "execution_target": "pi",
                    "execution_owner": "pi",
                    "pi_owned_execution": True,
                    "monitor_connected": monitor_connected,
                    "status_stale": not monitor_connected or boot_changed,
                    "status_error": (
                        "Pi restarted; capabilities must be revalidated"
                        if boot_changed
                        else None
                    ),
                    "job_status_error": None,
                    "status_refresh_error": None,
                    "node_boot_id": self._node_boot_id,
                    "node_build": copy.deepcopy(self._node_build),
                    "node_capabilities": (
                        None
                        if self._node_capabilities is None
                        else list(self._node_capabilities)
                    ),
                    "state_revision": self._controller_state_revision,
                    "controller_session_generation": (
                        self._controller_session_generation
                    ),
                }
            )
            if self._controller_state is not None:
                status["controller_state"] = self._controller_state
            self._status_cache = status
            self._status_cache["controller_job"] = copy.deepcopy(status.get("job"))
            observed = job_record
            if observed is None and isinstance(previous_job, Mapping):
                observed = {**previous_job, "status_stale": True}
            if observed is not None:
                self._observe_job_locked(observed)
            else:
                self._status_cache["job"] = self._normalize_job(None)
            cached_job = self._status_cache["job"]
            cached_job["monitor_connected"] = monitor_connected
            cached_job["status_stale"] = (
                self._status_cache["status_stale"]
                or isinstance(observed, Mapping) and observed.get("status_stale") is True
            )
        return True

    def _cache_job_record(
        self,
        raw_job: Mapping[str, Any],
        *,
        accepted: bool | None = None,
    ) -> dict[str, Any]:
        with self._state_lock:
            job = self._observe_job_locked(raw_job, accepted=accepted)
            monitor_connected = not self._detached
            job["monitor_connected"] = monitor_connected
            job["status_stale"] = not monitor_connected
            self._status_cache["job_status_error"] = None
            return copy.deepcopy(job)

    def _mark_monitor_disconnected(
        self, error: str | None, *, expected_observation: int | None = None,
    ) -> None:
        with self._state_lock:
            if (
                expected_observation is not None
                and expected_observation != self._machine_observation_sequence
            ):
                return
            self._status_cache["monitor_connected"] = False
            self._status_cache["status_stale"] = True
            self._status_cache["status_error"] = error
            self._status_cache["status_refresh_error"] = error
            job = self._status_cache.get("job")
            if isinstance(job, Mapping):
                cached = self._normalize_job(job)
            else:
                cached = self._normalize_job(None)
            accepted_active = bool(
                cached.get("ownership_accepted") is True
                and _job_state(cached) in _ACTIVE_JOB_STATES
            )
            if accepted_active:
                cached["running"] = True
                cached["execution_owner"] = "pi"
            elif self._start_ownership_uncertain:
                cached["running"] = False
                cached["ownership_uncertain"] = True
                cached["execution_owner"] = "uncertain"
            cached["monitor_connected"] = False
            cached["status_stale"] = True
            self._status_cache["job"] = cached

    @staticmethod
    def _response_mapping(response: Mapping[str, Any], key: str) -> dict[str, Any]:
        raw = response.get(key)
        if not isinstance(raw, Mapping):
            raise PiJobProtocolError(f"Remote response contained invalid {key} data")
        return copy.deepcopy(dict(raw))

    def _commit_current_response(
        self,
        response: Mapping[str, Any],
        *,
        action: str,
    ) -> None:
        accepted, boot_changed = self._commit_response_metadata(response)
        if not accepted:
            raise PiJobProtocolError(
                f"Remote {action} response was older than the cached controller state"
            )
        if boot_changed:
            raise PiJobProtocolError(
                f"The Pi restarted during {action}; capabilities must be revalidated"
            )

    def _refresh_once(self) -> None:
        generation = self.operation_generation()
        self._require_capabilities(timeout=_MONITOR_RPC_TIMEOUT_SECONDS)
        with self._state_lock:
            requested_job_observation = self._job_observation_sequence
            focus_observation_epoch = self._focus_observation_epoch
        observation_started = time.monotonic()
        machine_response = self._rpc(
            ACTION_MACHINE_STATUS,
            timeout=_MONITOR_RPC_TIMEOUT_SECONDS,
        )
        raw_status = self._response_mapping(machine_response, "status")
        telemetry = _validated_ender_z_telemetry(raw_status.get("ender_z_telemetry"))
        if telemetry is not None and telemetry["age_seconds"] is not None:
            # Conservatively include the entire round trip; a delayed reply
            # cannot make an older firmware sample appear newly received.
            telemetry["age_seconds"] += max(0.0, time.monotonic() - observation_started)
        raw_status["ender_z_telemetry"] = telemetry
        self._require_operation_current(generation)
        # Publish this independently of any later job-detail request. Keep
        # STOP's epoch check and publication atomic with respect to STOP.
        with self._stop_epoch_lock, self._state_lock:
            if self._stop_epoch != generation:
                raise MachineError("Operation was cancelled by software STOP")
            # Coherent job ownership belongs to this same publication. A raw
            # MachineService job lacks the durable Pi acceptance marker and
            # must not temporarily replace a known Pi-owned job during refresh.
            job_record = None
            tracked_job_id = self._upload_job_id or (
                self._tracked_job_id if self._start_ownership_uncertain else self._accepted_job_id
            )
            job_superseded = requested_job_observation != self._job_observation_sequence
            if self._coherent_status_supported and not job_superseded:
                active = machine_response.get("active_job")
                latest = machine_response.get("latest_job")
                if isinstance(active, Mapping):
                    job_record = active
                elif active is None and isinstance(latest, Mapping) and (
                    tracked_job_id is None or latest.get("job_id") == tracked_job_id
                ):
                    job_record = latest
            previous_job = self._status_cache.get("job")
            if job_record is None and isinstance(previous_job, Mapping) and previous_job.get("job_id"):
                job_record = (
                    previous_job if job_superseded else {**previous_job, "status_stale": True}
                )
            if not self._cache_remote_status(
                raw_status, job_record=job_record, response=machine_response,
                focus_observation_epoch=focus_observation_epoch,
            ):
                return
            observation = self._machine_observation_sequence
            job_observation = self._job_observation_sequence
        if job_superseded:
            return
        with self._state_lock:
            if self._live_z_poll_count:
                return  # Focus owns an idle operation; the coherent snapshot suffices.
        try:
            self._refresh_job_status(
                machine_response, generation=generation, observation=observation,
                job_observation=job_observation,
            )
        except MachineError as exc:
            # Job monitoring has its own freshness. It cannot erase a valid
            # machine snapshot or imply that the Pi/controller disconnected.
            with self._stop_epoch_lock, self._state_lock:
                if (
                    generation == self._stop_epoch
                    and observation == self._machine_observation_sequence
                    and job_observation == self._job_observation_sequence
                ):
                    self._status_cache["job_status_error"] = str(exc)
                    self._status_cache["job"]["status_stale"] = True
            LOGGER.warning("Pi job monitoring failed: %s", " ".join(str(exc).split())[:512])

    def _refresh_job_status(
        self, machine_response: Mapping[str, Any], *, generation: int, observation: int,
        job_observation: int,
    ) -> None:
        job_response = machine_response
        with self._state_lock:
            coherent_status = self._coherent_status_supported
        if coherent_status:
            active_raw = machine_response.get("active_job")
            latest_raw = machine_response.get("latest_job")
        else:
            active_response = self._rpc(
                ACTION_JOB_ACTIVE,
                timeout=_MONITOR_RPC_TIMEOUT_SECONDS,
            )
            active_raw = active_response.get("job")
            job_response = active_response
            latest_raw = None
        if active_raw is not None and not isinstance(active_raw, Mapping):
            raise PiJobProtocolError("Remote active-job response was invalid")
        if latest_raw is not None and not isinstance(latest_raw, Mapping):
            raise PiJobProtocolError("Remote latest-job response was invalid")

        record = copy.deepcopy(dict(active_raw)) if isinstance(active_raw, Mapping) else None
        with self._state_lock:
            # A newly created upload supersedes an older terminal result for
            # monitoring purposes.  Once START dispatch is committed, the same
            # exact tracked UUID remains authoritative until acceptance or a
            # terminal rejection is observed.
            tracked_job_id = self._upload_job_id or (
                self._tracked_job_id
                if self._start_ownership_uncertain
                else self._accepted_job_id
            )
        if record is None and tracked_job_id is not None:
            if isinstance(latest_raw, Mapping) and latest_raw.get("job_id") == tracked_job_id:
                record = copy.deepcopy(dict(latest_raw))
            else:
                status_response = self._rpc(
                    ACTION_JOB_STATUS,
                    {"job_id": tracked_job_id},
                    timeout=_MONITOR_RPC_TIMEOUT_SECONDS,
                )
                record = self._response_mapping(status_response, "job")
                job_response = status_response
        elif record is None:
            if not coherent_status:
                latest_response = self._rpc(
                    ACTION_JOB_LATEST,
                    timeout=_MONITOR_RPC_TIMEOUT_SECONDS,
                )
                latest_raw = latest_response.get("job")
                job_response = latest_response
                if latest_raw is not None and not isinstance(latest_raw, Mapping):
                    raise PiJobProtocolError("Remote latest-job response was invalid")
            if isinstance(latest_raw, Mapping):
                record = copy.deepcopy(dict(latest_raw))
        with self._stop_epoch_lock:
            if self._stop_epoch != generation:
                raise MachineError("Operation was cancelled by software STOP")
            with self._state_lock:
                # A delayed job read cannot overwrite a newer lifecycle result.
                if (
                    observation != self._machine_observation_sequence
                    or job_observation != self._job_observation_sequence
                ):
                    return
                accepted, boot_changed = self._commit_response_metadata(job_response)
                if accepted and not boot_changed and record is not None:
                    self._cache_job_record(record)

    def _monitor_loop(self) -> None:
        delay = 0.0
        failures = 0
        while not self._monitor_stop.is_set():
            self._monitor_wake.wait(delay)
            self._monitor_wake.clear()
            if self._monitor_stop.is_set():
                break
            generation = self.operation_generation()
            with self._state_lock:
                observation = self._machine_observation_sequence
            try:
                self._refresh_once()
            except MachineError as exc:
                failures += 1
                with self._stop_epoch_lock:
                    if generation == self._stop_epoch:
                        self._mark_monitor_disconnected(
                            str(exc), expected_observation=observation,
                        )
                delay = min(
                    _MAX_MONITOR_BACKOFF_SECONDS,
                    self._monitor_interval_seconds * (2 ** min(failures - 1, 4)),
                )
            else:
                failures = 0
                with self._state_lock:
                    delay = min(self._monitor_interval_seconds, .2) if self._live_z_poll_count else self._monitor_interval_seconds

        # A reattach can clear the stop event after this loop decided to exit.
        # Retain its identity until here, then start the replacement only after
        # all observation work in this thread has finished.
        with self._state_lock:
            if self._monitor_thread is threading.current_thread():
                self._monitor_thread = None
                if not self._monitor_stop.is_set():
                    self._resume_monitoring_locked()

    @contextmanager
    def _live_z_monitor_scope(self, active: bool):
        if active:
            with self._state_lock:
                self._live_z_poll_count += 1
            self._monitor_wake.set()
        try:
            yield
        finally:
            if active:
                with self._state_lock:
                    self._live_z_poll_count -= 1
                self._monitor_wake.set()

    def _resume_monitoring_locked(self) -> None:
        if not self._monitor_requested or self._detached or self._shutdown_started:
            return
        self._monitor_stop.clear()
        thread = self._monitor_thread
        if thread is not None and thread.is_alive():
            return
        thread = threading.Thread(
            target=self._monitor_loop,
            name="remote-machine-status",
            daemon=True,
        )
        self._monitor_thread = thread
        # Publish and start under the state lock so shutdown cannot mistake an
        # unstarted thread for a quiescent observer.
        thread.start()

    def start_monitoring(self) -> None:
        with self._state_lock:
            if self._shutdown_started:
                if self._monitor_thread is not None and not self._monitor_thread.is_alive():
                    self._monitor_thread = None
                return
            self._monitor_requested = True
            self._detached = False
            self._shutdown_idle_disconnect_allowed = None
            self._resume_monitoring_locked()

    def detach(
        self,
        *,
        deadline: float | None = None,
        remember_idle_for_shutdown: bool = False,
    ) -> None:
        """Detach this desktop observer without issuing disconnect, M5, or STOP."""

        self._monitor_stop.set()
        self._monitor_wake.set()
        idle_snapshot: bool | None = None
        # The stop epoch is the local linearization boundary for uploads and
        # START dispatch.  A pre-START operation that has not yet committed
        # ownership observes the new generation and leaves the Pi job inert.
        # No remote STOP is sent here: a committed or accepted Pi job remains
        # wholly Pi-owned while this desktop observer goes away.
        with self._stop_epoch_lock:
            self._stop_epoch += 1
            with self._state_lock:
                if remember_idle_for_shutdown:
                    job = self._status_cache.get("job")
                    active = self._start_ownership_uncertain or bool(
                        isinstance(job, Mapping)
                        and job.get("ownership_accepted") is True
                        and _job_state(job) in _ACTIVE_JOB_STATES
                    )
                    idle_snapshot = bool(
                        self._status_cache.get("status_stale") is False
                        and not active
                    )
                    # Do not expose the remembered idle decision until an
                    # in-flight monitor has actually stopped. Its final reply
                    # may still establish accepted or uncertain Pi ownership.
                    self._shutdown_idle_disconnect_allowed = False
                self._authorization_epoch += 1
                thread = self._monitor_thread
                self._clear_arm_locked()
                self._upload_job_id = None
                self._job_submission = None
                self._detached = True
        if (
            thread is not None
            and thread.is_alive()
            and thread is not threading.current_thread()
        ):
            join_timeout = 1.0
            if deadline is not None:
                join_timeout = min(join_timeout, max(0.0, deadline - time.monotonic()))
            if join_timeout > 0.0:
                thread.join(timeout=join_timeout)
        monitor_stopped = thread is None or not thread.is_alive()
        with self._state_lock:
            if remember_idle_for_shutdown:
                job = self._status_cache.get("job")
                active = self._start_ownership_uncertain or bool(
                    isinstance(job, Mapping)
                    and job.get("ownership_accepted") is True
                    and _job_state(job) in _ACTIVE_JOB_STATES
                )
                self._shutdown_idle_disconnect_allowed = bool(
                    idle_snapshot and monitor_stopped and not active
                )
            if self._monitor_thread is thread and monitor_stopped:
                self._monitor_thread = None
        self._mark_monitor_disconnected(None)
        if not remember_idle_for_shutdown:
            self._release_control(deadline=deadline)

    def _release_control(self, *, deadline: float | None = None) -> None:
        """Relinquish operator admission without changing Pi-owned execution."""
        with self._state_lock:
            release = self._control_ownership_supported and self._control_claim_attempted
            owner_revision = self._control_owner_revision
            self._control_request_sequence += 1
            self._control_claimed = False
            self._control_claim_attempted = False
        if not release:
            return
        end = time.monotonic() + 0.25
        if deadline is not None:
            end = min(end, deadline)
        remaining = end - time.monotonic()
        if remaining <= 0:
            return  # The Pi lease expires independently if release cannot arrive.
        try:
            self._rpc(
                ACTION_MACHINE_CONTROL_RELEASE,
                {"expected_control_owner_revision": owner_revision},
                timeout=remaining, deadline=end,
            )
        except MachineError as exc:
            LOGGER.info("Pi control release was not confirmed: %s", exc)

    def abandon_start_attempt(self) -> None:
        """Drop desktop preparation state without touching possible Pi execution."""

        with self._state_lock:
            self._authorization_epoch += 1
            self._clear_arm_locked()
            self._upload_job_id = None

    def status(self) -> dict[str, Any]:
        """Return the current cache without performing network I/O."""

        with self._state_lock:
            self._expire_arm_locked()
            status = copy.deepcopy(self._status_cache)
            now = time.monotonic()
            telemetry = status.get("ender_z_telemetry")
            if isinstance(telemetry, dict) and telemetry.get("age_seconds") is not None:
                received_at = self._last_machine_status_monotonic
                telemetry["age_seconds"] += max(0.0, now - received_at) if received_at is not None else 1.5
                telemetry["valid"] = bool(telemetry["valid"] and telemetry["age_seconds"] <= 1.5
                                          and not self._detached
                                          and status.get("monitor_connected") is True
                                          and status.get("status_stale") is not True)
            submission = copy.deepcopy(self._job_submission)
            if submission is not None:
                submission["elapsed_seconds"] = max(
                    0.0, now - submission.pop("started_monotonic")
                )
            status["job_submission"] = submission
            status["node_reachable"] = (
                not self._detached
                and self._last_node_response_monotonic is not None
                and now - self._last_node_response_monotonic <= _NODE_CONTACT_MAX_AGE_SECONDS
            )
            if (
                self._last_machine_status_monotonic is not None
                and now - self._last_machine_status_monotonic > _MACHINE_STATUS_MAX_AGE_SECONDS
            ):
                status["status_stale"] = True
                status["monitor_connected"] = False
                status["status_error"] = status.get("status_error") or "Machine status expired; waiting for a fresh Pi snapshot"
            status["armed"] = self._armed_program_digest is not None
            status["armed_until"] = (
                self._armed_until if self._armed_program_digest is not None else None
            )
            status["arm_phrase"] = self.ARM_PHRASE
            status["pi_owned_execution"] = True
            status.update(self._control_status_locked())
            return status

    def _validate_connection_identity(
        self,
        port: str | None,
        protocol: str | None,
        baudrate: int | None,
    ) -> None:
        if port is not None and port != self.settings.port:
            raise MachineError(
                "A running remote-machine profile cannot switch Pi endpoints; "
                "select or edit the saved machine instead"
            )
        if protocol is not None and protocol != self.settings.protocol:
            raise MachineError(
                "The requested controller protocol does not match the remote profile"
            )
        if baudrate is not None and baudrate != self.settings.baudrate:
            raise MachineError(
                "The requested controller baud rate does not match the remote profile"
            )

    def _machine_status_action(
        self,
        action: str,
        payload: Mapping[str, Any] | None = None,
        *,
        timeout: float = _DEFAULT_RPC_TIMEOUT_SECONDS,
        deadline: float | None = None,
    ) -> dict[str, Any]:
        generation = self._operation_stop_epoch()
        self._require_operation_current(generation)
        self._require_capabilities(timeout=timeout, deadline=deadline)
        self._require_controller_session_capability()
        self._require_operation_current(generation)
        rpc_timeout = float(timeout)
        if deadline is not None:
            rpc_timeout = min(rpc_timeout, deadline - time.monotonic())
            if rpc_timeout <= 0.0:
                raise PiJobProtocolError(
                    f"Remote machine shutdown deadline expired before {action}"
                )
        with self._state_lock:
            focus_observation_epoch = self._focus_observation_epoch
        response = self._rpc(
            action,
            payload,
            timeout=rpc_timeout,
            deadline=deadline,
        )
        remote_status = self._response_mapping(response, "status")
        self._require_operation_current(generation)
        if not self._cache_remote_status(
            remote_status,
            job_record=None,
            response=response,
            focus_observation_epoch=focus_observation_epoch,
        ):
            raise PiJobProtocolError(
                f"Remote {action} response was older than the cached controller state"
            )
        return self.status()

    def refresh_status(self) -> dict[str, Any]:
        """Read one current Pi snapshot without changing the connection."""
        return self._machine_status_action(
            ACTION_MACHINE_STATUS, timeout=_MONITOR_RPC_TIMEOUT_SECONDS,
        )

    def connect(
        self,
        port: str | None = None,
        protocol: str | None = None,
        baudrate: int | None = None,
    ) -> dict[str, Any]:
        self._require_hardware_authority()
        self._validate_connection_identity(port, protocol, baudrate)
        with self._state_lock:
            if self._shutdown_started:
                raise MachineError("Remote machine service is shutting down")
            self._detached = False
        try:
            return self._machine_status_action(
                ACTION_MACHINE_CONNECT,
                timeout=_CONNECT_RPC_TIMEOUT_SECONDS,
            )
        finally:
            with self._state_lock:
                self._resume_monitoring_locked()

    def ensure_connected(self) -> dict[str, Any]:
        # The Pi owns the actual connection.  An authenticated idempotent connect
        # verifies it rather than trusting a possibly stale observer cache.
        return self.connect()

    def replace_connection(self) -> dict[str, Any]:
        self._require_hardware_authority()
        with self._state_lock:
            if self._shutdown_started:
                raise MachineError("Remote machine service is shutting down")
            self._detached = False
        try:
            return self._machine_status_action(
                ACTION_MACHINE_REPLACE_CONNECTION,
                timeout=_CONNECT_RPC_TIMEOUT_SECONDS,
            )
        finally:
            with self._state_lock:
                self._resume_monitoring_locked()

    def disconnect(self) -> None:
        # Never wait for an upload/START operation while attempting controller
        # cleanup.  Revoking its generation causes every pre-START path to stop
        # at its next bounded RPC boundary; a committed START stays uncertain
        # and therefore remains non-destructive.
        with self._state_lock:
            owns_control = self._control_claimed
        if not owns_control:
            self.detach()
            return
        if not self._operation_lock.acquire(blocking=False):
            self.detach()
            return
        try:
            if self.pi_owned_job_active:
                self.detach()
                return
            with self._stop_epoch_lock:
                self._stop_epoch += 1
                disconnect_generation = self._stop_epoch
            # A desktop worker remains bound to the generation captured before
            # this deliberate revocation. Bind only our cleanup RPC to the new
            # generation so disconnect cannot cancel itself. A later STOP (or
            # detach) advances the epoch again and still cancels this RPC at the
            # ordinary pre/post-transport generation checks.
            with self.operation_scope(disconnect_generation):
                self._machine_status_action(ACTION_MACHINE_DISCONNECT)
            with self._state_lock:
                self._authorization_epoch += 1
                self._clear_arm_locked()
        finally:
            self._operation_lock.release()

    def shutdown(self, *, deadline: float) -> None:
        """Bound application-exit cleanup without disturbing Pi-owned execution.

        ``deadline`` is one absolute ``time.monotonic()`` deadline shared with the
        desktop shutdown sequence.  An idle controller gets one best-effort,
        shutdown-specific disconnect attempt.  Accepted or ownership-uncertain
        execution remains wholly Pi-owned and is detached without any RPC.
        """

        if (
            isinstance(deadline, bool)
            or not isinstance(deadline, (int, float))
            or not math.isfinite(float(deadline))
        ):
            raise TypeError("Remote machine shutdown deadline must be finite")
        deadline = float(deadline)
        with self._state_lock:
            self._shutdown_started = True
        self._monitor_stop.set()

        acquired = self._operation_lock.acquire(blocking=False)
        try:
            with self._state_lock:
                remembered_idle = self._shutdown_idle_disconnect_allowed
                self._shutdown_idle_disconnect_allowed = None
                monitor_thread = self._monitor_thread
                monitor_stopped = (
                    monitor_thread is None or not monitor_thread.is_alive()
                )
                job = self._status_cache.get("job")
                active = self._start_ownership_uncertain or bool(
                    isinstance(job, Mapping)
                    and job.get("ownership_accepted") is True
                    and _job_state(job) in _ACTIVE_JOB_STATES
                )
                known_idle = bool(
                    not active
                    and (
                        remembered_idle is True
                        or (
                            remembered_idle is None
                            and monitor_stopped
                            and self._status_cache.get("status_stale") is False
                        )
                    )
                )
            with self._state_lock:
                owns_control = self._control_claimed or (
                    self._control_ownership_supported
                    and self._control_owner_id == self._client_id
                    and self._control_claim_attempted
                )
            if not acquired or not known_idle or not owns_control:
                return

            with self._stop_epoch_lock:
                self._stop_epoch += 1
                disconnect_generation = self._stop_epoch
            attempt_deadline = min(
                deadline,
                time.monotonic() + _SHUTDOWN_DISCONNECT_TIMEOUT_SECONDS,
            )
            if attempt_deadline <= time.monotonic():
                LOGGER.warning(
                    "Remote machine shutdown deadline expired; detaching without "
                    "controller disconnect"
                )
                return
            try:
                with self.operation_scope(disconnect_generation):
                    self._machine_status_action(
                        ACTION_MACHINE_DISCONNECT,
                        timeout=_SHUTDOWN_DISCONNECT_TIMEOUT_SECONDS,
                        deadline=attempt_deadline,
                    )
            except Exception as exc:
                # Application exit is best-effort.  A failed idle Disconnect must
                # never be retried with the ordinary operation-grade timeout and
                # must never be converted into STOP or controller output cleanup.
                LOGGER.warning(
                    "Remote machine disconnect during bounded shutdown failed: %s",
                    exc,
                )
        finally:
            if acquired:
                self._operation_lock.release()
            self.detach(
                deadline=min(
                    deadline,
                    time.monotonic() + _SHUTDOWN_DETACH_JOIN_SECONDS,
                )
            )

    def preflight_program(
        self,
        text: str,
        *,
        guarded_output_polygon_mm: tuple[tuple[float, float], ...] | None = None,
    ) -> ValidatedProgram:
        program = self._policy.preflight_program(
            text, guarded_output_polygon_mm=guarded_output_polygon_mm,
        )
        focused_text = text
        if program.requires_laser_authorization:
            with self._state_lock:
                self._require_workpiece_focus()
                focused_text = attach_job_focus(text, self._selected_job_focus)
        if focused_text == text:
            # Reuse only this exact preflight. Existing focus bindings and
            # unpowered jobs do not need the same full validation twice.
            # Current settings and immutable fields still have to match.
            self._policy._require_validated_program_integrity(program)
            result = program
        else:
            # Adding a focus directive changes the authorized bytes. Keep the
            # full validation, including material/focus cross-binding checks.
            result = self._policy.preflight_program(
                focused_text,
                guarded_output_polygon_mm=guarded_output_polygon_mm,
            )
        if self._policy._program_proof(result).material_lines:
            self._require_material_surface_capability()
        self._require_operation_focus(result)
        self._require_raster_travel_capability(result)
        return result

    def _require_current_program(self, program: ValidatedProgram) -> None:
        if type(program) is not ValidatedProgram:
            raise SafetyError("Program authorization requires an exact preflight result")
        proof = self._policy._program_proof(program)
        if program.requires_laser_authorization:
            with self._state_lock:
                self._require_workpiece_focus()
                token = proof.focus.token
                if self._selected_job_focus is not None and token != self._selected_job_focus["id"]:
                    raise SafetyError("Workpiece focus changed after preflight; prepare the job again")
                if token is not None and self._selected_job_focus is None:
                    raise SafetyError("Measured workpiece focus is no longer current; measure the workpiece again")
        if proof.material_lines:
            self._require_material_surface_capability()
            validate_program_binding(proof.material_lines, self.material_surface_snapshot())

        self._require_operation_focus(program)
        self._require_raster_travel_capability(program)

    def _require_raster_travel_capability(self, program: ValidatedProgram) -> None:
        boundary = self._policy._program_proof(program).focus.raster_boundary
        envelope = parse_raster_travel_envelope(self.settings.raster_travel_envelope)
        capabilities = self._node_capabilities or ()
        if ((boundary is not None and boundary.travel_surface_polygon_mm is not None)
                or (envelope is not None and envelope.surface is not None)):
            if RASTER_SURFACE_TRAVEL_CAPABILITY not in capabilities:
                raise SafetyError("Update the Pi companion and configure matching verified surface travel before preparing this job")
        if boundary is not None and RASTER_TRAVEL_CAPABILITY not in capabilities:
            raise SafetyError("Update the Pi companion and configure matching verified raster travel limits before preparing this job")

    def _require_operation_focus(self, program: ValidatedProgram) -> None:
        modes = self._policy._program_proof(program).focus.mode_lines
        if not modes:
            return
        if OPERATION_FOCUS_CAPABILITY not in (self._node_capabilities or ()):
            raise SafetyError("Update the Pi companion before running raster jobs with 7 mm surface focus")
        with self._state_lock:
            validate_targets(modes, self._selected_job_focus)

    def _require_current_material_surface(self, program: ValidatedProgram) -> None:
        material_lines = self._policy._program_proof(program).material_lines
        if material_lines:
            self._require_material_surface_capability()
            validate_program_binding(material_lines, self.material_surface_snapshot())

    def _require_material_surface_capability(self) -> None:
        if MATERIAL_SURFACE_CAPABILITY not in (self._node_capabilities or ()):
            raise SafetyError("Update the Pi companion before using material-plane corrected jobs")

    def setup_evidence_snapshot(self) -> dict[str, Any] | None:
        """Return fresh accepted setup provenance without an RPC or motion grant."""
        with self._state_lock:
            if (self._setup_evidence is None or self._detached or not self._capabilities_verified
                    or self._setup_evidence.get("controller_session") != self._controller_session_generation
                    or MATERIAL_SURFACE_CAPABILITY not in (self._node_capabilities or ())
                    or self._controller_state != "READY_MOTION"
                    or self._status_cache.get("connected") is not True
                    or self._status_cache.get("status_stale") is not False
                    or self._status_cache.get("monitor_connected") is not True
                    or self._last_machine_status_monotonic is None
                    or time.monotonic() - self._last_machine_status_monotonic > _MACHINE_STATUS_MAX_AGE_SECONDS):
                return None
            return validate_setup_evidence(self._setup_evidence, primary_generation=self._controller_session_generation)

    def material_surface_snapshot(self) -> dict[str, Any] | None:
        """Return accepted, fresh Pi measurement evidence without network I/O."""
        with self._state_lock:
            now = time.monotonic()
            if (self._selected_job_focus is None or self._detached
                    or self._status_cache.get("connected") is not True
                    or self._controller_state != "READY_MOTION"):
                return None
            if (
                MATERIAL_SURFACE_CAPABILITY not in (self._node_capabilities or ())
                or not self._capabilities_verified or not self._workpiece_focus_observed
                or self._last_machine_status_monotonic is None
                or now - self._last_machine_status_monotonic > _MACHINE_STATUS_MAX_AGE_SECONDS
                or self._status_cache.get("status_stale") is not False
                or self._status_cache.get("monitor_connected") is not True
            ):
                raise SafetyError("Selected material surface status is stale or incompatible; refresh the Pi and measure again")
            try:
                result = snapshot_from_plan(
                    self._selected_job_focus, honeycomb_height_mm=self._material_honeycomb_height,
                )
                if result["session"][1] != self._controller_session_generation:
                    raise SafetyError("Selected material surface controller session changed; measure the workpiece again")
                return result
            except (KeyError, TypeError, ValueError) as exc:
                raise SafetyError("Selected material surface metadata is invalid; measure the workpiece again") from exc

    def _require_workpiece_focus(self) -> None:
        capabilities = self._node_capabilities or ()
        if FOCUS_CAPABILITY in capabilities and WORKPIECE_FOCUS_CAPABILITY not in capabilities:
            raise SafetyError("Update the Pi companion before running jobs with automatic workpiece focus")
        if WORKPIECE_FOCUS_CAPABILITY in capabilities and not self._workpiece_focus_observed:
            raise SafetyError("Refresh the Pi workpiece focus status before starting a powered job")
        if self._job_focus_required and self._selected_job_focus is None:
            raise SafetyError(self._job_focus_block_reason)

    def _cache_workpiece_focus(self, raw: object) -> None:
        """Cache only accepted Pi evidence; this never creates focus authority."""
        self._selected_job_focus = None
        self._material_honeycomb_height = None
        self._workpiece_focus_observed = False
        if not isinstance(raw, Mapping) or type(raw.get("job_focus_required")) is not bool:
            self._job_focus_required = True
            raise PiJobProtocolError("Pi did not return the measured workpiece focus state")
        self._job_focus_required = self._job_focus_required or raw["job_focus_required"]
        reason = raw.get("job_focus_block_reason")
        if reason is not None and (type(reason) is not str or not 1 <= len(reason) <= 2048):
            raise PiJobProtocolError("Pi returned an invalid workpiece focus reason")
        self._job_focus_block_reason = reason or "Measure the workpiece before starting a powered job"
        honeycomb = raw.get("honeycomb_height_mm")
        if honeycomb is not None:
            try:
                self._material_honeycomb_height = finite_number(honeycomb, "Honeycomb height", -10, 10)
                self._status_cache["honeycomb_height_mm"] = self._material_honeycomb_height
            except SafetyError as exc:
                raise PiJobProtocolError(str(exc)) from exc
        plan = raw.get("job_focus")
        if plan is None:
            self._workpiece_focus_observed = True
            return
        try:
            if type(plan) is not dict or plan.get("reusable") is not True or raw["job_focus_required"] is not True:
                raise SafetyError("Pi returned an invalid reusable workpiece focus")
            attach_job_focus("M5", plan)
            target = finite_number(plan.get("target_z_mm"), "Workpiece focus Z", 0, 80)
            clearance = finite_number(plan.get("clearance_z_mm"), "Workpiece clearance", 20, 80)
            finite_number(plan.get("gap_mm"), "Workpiece gap", 3, 7)
            validate_thickness_plan(plan)
            if target >= clearance:
                raise SafetyError("Pi returned an invalid workpiece focus target")
        except (SafetyError, KeyError) as exc:
            raise PiJobProtocolError(str(exc)) from exc
        self._selected_job_focus = copy.deepcopy(plan)
        self._workpiece_focus_observed = True

    def arm(
        self,
        phrase: str,
        *,
        program_digest: str | None = None,
        _expected_stop_epoch: int | None = None,
        _expected_authorization_epoch: int | None = None,
    ) -> float:
        """Reject digest-only arming; remote authority requires the exact program."""

        del phrase, program_digest, _expected_stop_epoch, _expected_authorization_epoch
        raise SafetyError(
            "Remote Pi execution can be armed only with an exact preflighted program"
        )

    def arm_program(self, phrase: str, program: ValidatedProgram) -> float:
        self._require_hardware_authority()
        generation = self._operation_stop_epoch()
        with self._state_lock:
            self._authorization_epoch += 1
            authorization_epoch = self._authorization_epoch
            self._clear_arm_locked()
        self._require_operation_current(generation)
        self._require_current_program(program)
        if type(phrase) is not str or phrase.strip() != self.ARM_PHRASE:
            raise SafetyError("Arming phrase did not match")
        if self.laser_lockout:
            raise SafetyError("Laser output is locked out for this process")
        if self.pi_owned_job_active:
            raise MachineError("Cannot change arming state while a Pi job is active")
        timeout = float(self.laser_settings.arm_timeout_seconds)
        with self._stop_epoch_lock:
            if self._stop_epoch != generation:
                raise MachineError("Arming was cancelled by software STOP")
            with self._state_lock:
                if self._authorization_epoch != authorization_epoch:
                    raise MachineError("Arming was cancelled by disarm")
                self._require_current_material_surface(program)
                self._armed_until = time.time() + timeout
                self._armed_until_monotonic = time.monotonic() + timeout
                self._armed_program_digest = program.digest
                self._armed_authorization_phrase = phrase
                return self._armed_until

    def _consume_start_authorization(
        self,
        program: ValidatedProgram,
    ) -> tuple[str, float, int] | None:
        with self._state_lock:
            self._expire_arm_locked()
            if not program.requires_laser_authorization:
                self._clear_arm_locked()
                return None
            if (
                self._armed_program_digest != program.digest
                or self._armed_authorization_phrase is None
            ):
                self._clear_arm_locked()
                raise SafetyError(
                    "Laser control is not armed for this exact preflighted program"
                )
            phrase = self._armed_authorization_phrase
            expires_monotonic = self._armed_until_monotonic
            authorization_epoch = self._authorization_epoch
            # Authorization is one-use even when upload or START later fails.
            self._clear_arm_locked()
            return phrase, expires_monotonic, authorization_epoch

    def _authorization_phrase_for_start(
        self,
        authorization: tuple[str, float, int] | None,
    ) -> str | None:
        if authorization is None:
            return None
        phrase, expires_monotonic, authorization_epoch = authorization
        with self._state_lock:
            if (
                self._authorization_epoch != authorization_epoch
                or time.monotonic() >= expires_monotonic
            ):
                raise SafetyError(
                    "Laser START authorization expired or was revoked during upload; "
                    "the prepared Pi job remains inert"
                )
        return phrase

    def disarm(self) -> None:
        with self._state_lock:
            self._authorization_epoch += 1
            self._clear_arm_locked()
        if self.pi_owned_job_active:
            self.request_stop(emergency=False)
        # Before START, authorization exists only in this Windows facade. There
        # is no Pi-side grant to clear and therefore no idle disarm RPC.

    def prepare_photo_position(
        self, *, capture_home_position: bool = False
    ) -> dict[str, Any]:
        if type(capture_home_position) is not bool:
            raise TypeError("capture_home_position must be an exact boolean")
        self._require_hardware_authority()
        generation = self._operation_stop_epoch()
        self._require_operation_current(generation)
        self._require_capabilities()
        self._require_controller_session_capability()
        self._require_operation_current(generation)
        response = self._rpc(
            ACTION_MACHINE_PREPARE_PHOTO_POSITION,
            {"capture_home_position": capture_home_position},
        )
        result = self._response_mapping(response, "result")
        self._require_operation_current(generation)
        self._commit_current_response(
            response,
            action=ACTION_MACHINE_PREPARE_PHOTO_POSITION,
        )
        return result

    def prepare_job_start(self) -> dict[str, Any]:
        self._require_hardware_authority()
        generation = self._operation_stop_epoch()
        self._require_operation_current(generation)
        self._require_capabilities()
        self._require_controller_session_capability()
        self._require_operation_current(generation)
        response = self._rpc(ACTION_MACHINE_PREPARE_JOB_START)
        result = self._response_mapping(response, "result")
        self._require_operation_current(generation)
        self._commit_current_response(
            response,
            action=ACTION_MACHINE_PREPARE_JOB_START,
        )
        return result

    def focus_control(
        self, action: str, *, confirmed=False, value=None, clearance_z_mm=30.0,
        gap_mm=7.0, measurement_id=None, preview_id=None,
    ) -> dict[str, Any]:
        validate_focus_request(action, confirmed, value, clearance_z_mm, gap_mm, measurement_id, preview_id)
        self._require_hardware_authority()
        generation = self._operation_stop_epoch()
        self._require_operation_current(generation)
        self._require_capabilities()
        self._require_controller_session_capability()
        if FOCUS_CAPABILITY not in (self._node_capabilities or ()):
            raise MachineError("Update the E3 Pi service to use taught laser focus")
        if action == "set_workpiece_height" and MANUAL_HEIGHT_CAPABILITY not in (self._node_capabilities or ()):
            raise MachineError("Update the Pi companion before entering manual workpiece height")
        if action in {"lift_home_reference", "park_known"} and "pi-guarded-jog-home-v1" not in (self._node_capabilities or ()):
            raise MachineError("Update the Pi companion to lift Z before XY Home")
        if action == "reuse_workpiece" and "pi-saved-workpiece-v1" not in (self._node_capabilities or ()):
            raise MachineError("Update the Pi companion before reusing saved material setup")
        if action in {"measure_workpiece", "set_honeycomb_height", "set_workpiece_height"} and THICKNESS_CAPABILITY not in (self._node_capabilities or ()):
            self._job_focus_required = True
            self._selected_job_focus = None
            raise MachineError("Update the Pi companion before measuring thickness-based focus")
        if action in {"set_xy_offset", "align_probe", "align_laser"} and FOCUS_XY_CAPABILITY not in (self._node_capabilities or ()):
            raise MachineError("Update the E3 Pi service to use probe XY alignment")
        if action == "position_probe" and FOCUS_CLICK_CAPABILITY not in (self._node_capabilities or ()):
            raise MachineError("Update the E3 Pi service to position the probe at a selected point")
        if action == "use_job" and JOB_FOCUS_CAPABILITY not in (self._node_capabilities or ()):
            raise MachineError("Update the Pi companion before selecting measured job focus")
        workpiece_supported = WORKPIECE_FOCUS_CAPABILITY in (self._node_capabilities or ())
        if action in {"measure", "measure_workpiece", "set_workpiece_height", "set_job_gap"} and not workpiece_supported:
            self._job_focus_required = True
            self._selected_job_focus = None
            raise MachineError("Update the Pi companion before measuring automatic workpiece focus")
        recovery_supported = FOCUS_RECOVERY_CAPABILITY in (self._node_capabilities or ())
        if action == "recover" and not recovery_supported:
            raise MachineError("Update the E3 Pi service to reconnect the Ender from this window")
        xy_recovery_supported = FOCUS_XY_RECOVERY_CAPABILITY in (self._node_capabilities or ())
        if action == "recover_xy" and not xy_recovery_supported:
            raise MachineError("Update the E3 Pi service to recover XY at the current height")
        if action not in {"status", "recover"} and self.settings.allow_motion is not True:
            raise SafetyError("Laser focus requires machine.allow_motion")
        if self.armed or self.pi_owned_job_active:
            raise SafetyError("Laser focus requires an idle machine and disarmed laser")
        with self._live_z_monitor_scope(action in {"reference", "measure", "measure_workpiece", "jog", "move", "clearance"}):
            response = self._rpc(ACTION_MACHINE_FOCUS, {
                "control": action, "confirmed": confirmed, "value": value,
                "clearance_z_mm": clearance_z_mm, "gap_mm": gap_mm,
                "measurement_id": measurement_id, "preview_id": preview_id,
            }, timeout=_FOCUS_XY_RECOVERY_RPC_TIMEOUT_SECONDS + 125.0 if action in {"lift_home_reference", "park_known"}
                else _FOCUS_XY_RECOVERY_RPC_TIMEOUT_SECONDS if action == "recover_xy" else 125.0)
        result = self._response_mapping(response, "result")
        if action == "lift_home_reference" and (
            result.get("action") != action or result.get("reference_ready") is not True
            or result.get("requires_clearance") is not False
            or (result.get("current_readback") or {}).get("z_known") is not True
        ):
            raise PiJobProtocolError("Pi did not confirm the raised Home and border reference")
        if action == "set_workpiece_height":
            plan = result.get("job_focus")
            if (result.get("manual_height_available") is not True or type(plan) is not dict
                    or plan.get("height_source") != "manual" or plan.get("entered_height") != value):
                self._job_focus_required = True
                self._selected_job_focus = None
                raise PiJobProtocolError("Pi did not confirm the entered workpiece height")
        if action in {"measure_workpiece", "set_workpiece_height", "reuse_workpiece"} and (
            result.get("thickness_focus_available") is not True
            or (result.get("job_focus") is not None
                and (type(result["job_focus"]) is not dict
                     or result["job_focus"].get("focus_policy") != "linear-0-6mm-v2"))
        ):
            self._job_focus_required = True
            self._selected_job_focus = None
            raise PiJobProtocolError("Pi did not confirm thickness-derived workpiece focus")
        if action == "reuse_workpiece" and type(result.get("job_focus")) is not dict:
            self._job_focus_required = True
            self._selected_job_focus = None
            raise PiJobProtocolError("Pi did not select the saved material setup")
        if action == "set_honeycomb_height" and (
            result.get("honeycomb_height_mm") != value
            or result.get("honeycomb_height_persistent") is not True
            or result.get("job_focus_required") is not True
            or any(result.get(key) is not None for key in ("surface", "preview", "job_focus"))
        ):
            self._selected_job_focus = None
            self._job_focus_required = True
            raise PiJobProtocolError("Pi did not confirm the saved honeycomb height and cleared measurement")
        if not xy_recovery_supported:
            result["xy_recovery_available"] = False
        readback = result.get("current_readback")
        if action == "forget_z":
            if (result.get("action") != action or result.get("available") is not False
                or result.get("reference_ready") is not False
                or type(readback) is not dict or readback.get("fresh") is not False
                or readback.get("z_known") is not False or readback.get("z_mm") is not None
                or any(result.get(key) is not None for key in ("reference", "surface", "preview", "xy_sequence"))):
                raise PiJobProtocolError("The Pi did not confirm that Z was forgotten")
        elif result.get("available") is False and recovery_supported and action in {"status", "recover"}:
            ender = result.get("ender")
            if (result.get("action") != action or result.get("reference_ready") is not False
                or type(readback) is not dict or readback.get("fresh") is not False
                or readback.get("z_known") is not False or readback.get("z_mm") is not None
                or any(result.get(key) is not None for key in ("reference", "surface", "preview", "xy_sequence"))
                or type(ender) is not dict or ender.get("ready") is not False
                or type(ender.get("fault")) is not str or not 1 <= len(ender["fault"]) <= 2048
                or type(ender.get("generation")) is not int or ender["generation"] < 0
                or ender.get("recovery_required") is not True
                or result.get("recovery_available") is not True):
                raise PiJobProtocolError("The Pi returned an invalid Ender recovery status")
        elif (result.get("action") != action or result.get("available") is not True
            or type(readback) is not dict or readback.get("fresh") is not True
            or type(readback.get("z_known")) is not bool
            or type(result.get("reference_ready")) is not bool):
            raise PiJobProtocolError("The Pi did not return a fresh laser focus result")
        if action == "recover_xy":
            ender = result.get("ender")
            if (result.get("requires_clearance") is not True or result.get("reference_ready") is not False
                    or result.get("xy_recovery_pending_reference") is not True
                    or any(result.get(key) is not None for key in ("reference", "surface", "preview", "xy_sequence"))
                    or type(ender) is not dict or ender.get("ready") is not True
                    or ender.get("recovery_required") is not False):
                raise PiJobProtocolError("The Pi returned an invalid XY recovery result")
        try:
            if result.get("available") is True:
                finite_number(readback.get("z_mm"), "Focus readback", -1000, 1000)
            validate_max_z(result.get("max_z_mm"))
        except SafetyError as exc:
            raise PiJobProtocolError(str(exc)) from exc
        if MATERIAL_SURFACE_CAPABILITY in (self._node_capabilities or ()):
            reference, reference_id = result.get("reference"), result.get("reference_id")
            try:
                if result.get("reference_ready") is True:
                    if (type(reference) is not dict or set(reference) != {"border_z_mm", "firmware", "geometry"}
                            or type(reference_id) is not str or str(uuid.UUID(reference_id)) != reference_id
                            or type(reference["firmware"]) is not str or not reference["firmware"]
                            or reference["geometry"] != result.get("firmware_geometry")):
                        raise ValueError("inconsistent reference identity")
                    finite_number(reference["border_z_mm"], "Border reference", -.5, .5)
                elif result.get("reference_ready") is not False or reference is not None or reference_id is not None:
                    raise ValueError("unexpected reference without current authority")
            except (ValueError, TypeError, SafetyError) as exc:
                with self._state_lock:
                    self._selected_job_focus = None
                    self._workpiece_focus_observed = False
                raise PiJobProtocolError("Pi returned an invalid current border reference identity") from exc
        self._require_operation_current(generation)
        with self._stop_epoch_lock, self._state_lock:
            if self._stop_epoch != generation:
                raise MachineError("Operation was cancelled by software STOP")
            self._commit_current_response(response, action=ACTION_MACHINE_FOCUS)
            if workpiece_supported:
                self._focus_observation_epoch += 1
                self._setup_evidence = None
                self._status_cache["setup_evidence"] = None
                self._cache_workpiece_focus(result)
        result["workpiece_focus_available"] = workpiece_supported
        result["saved_workpiece_available"] = "pi-saved-workpiece-v1" in (self._node_capabilities or ())
        if not result["saved_workpiece_available"]:
            result.pop("saved_workpiece", None)
        result["thickness_focus_available"] = THICKNESS_CAPABILITY in (self._node_capabilities or ())
        result["manual_height_available"] = MANUAL_HEIGHT_CAPABILITY in (self._node_capabilities or ())
        if not workpiece_supported and action == "use_job":
            plan = result.get("job_focus")
            if type(plan) is not dict:
                raise PiJobProtocolError("Pi did not return the selected job focus")
            attach_job_focus("M5", plan)
            self._selected_job_focus = dict(plan)
        elif not workpiece_supported and action not in {"status", "clearance"}:
            self._selected_job_focus = None
        if action == "preview":
            # The monitor may still cache this completed operation as active.
            # Publish a real post-completion snapshot before the desktop accepts
            # the preview, otherwise its next poll revokes that preview as busy.
            completed = self._machine_status_action(
                ACTION_MACHINE_STATUS, timeout=_MONITOR_RPC_TIMEOUT_SECONDS,
            )
            self._require_operation_current(generation)
            if (completed.get("node_boot_id") != response.get("boot_id")
                or completed.get("controller_session_generation") != response.get("controller_session_generation")):
                raise MachineError("Controller session changed after the focus preview")
        return result

    def mainboard_control(
        self, action: str, value: int | float | None = None, *, confirmed: bool = False,
    ) -> dict[str, Any]:
        """Request one typed operation; the Pi owns Z position and saved ceiling."""
        validate_control(action, value, confirmed)
        self._require_hardware_authority()
        generation = self._operation_stop_epoch()
        self._require_operation_current(generation)
        self._require_capabilities()
        self._require_controller_session_capability()
        if PI_Z_CAPABILITY not in (self._node_capabilities or ()):
            raise MachineError("Update the E3 Pi service to use Z controls and saved Z limits")
        if action in {"z", "z_jog"} and self.settings.allow_motion is not True:
            raise SafetyError("Z movement requires machine.allow_motion")
        if self.armed or self.pi_owned_job_active:
            raise SafetyError("Mainboard controls require an idle machine and disarmed laser")
        self._require_operation_current(generation)
        with self._live_z_monitor_scope(action in {"z", "z_jog"}):
            response = self._rpc(ACTION_MACHINE_MAINBOARD, {
                "control": action, "value": value, "confirmed": confirmed,
            }, timeout=35.0)
        result = self._response_mapping(response, "result")
        # Missing, malformed or old-node data is never presented as a live Z.
        for key in ("z_known", "firmware_z_limit_verified", "max_z_persistent"):
            if type(result.get(key)) is not bool:
                raise PiJobProtocolError(f"Invalid mainboard response: {key} is missing or invalid")
        if (result.get("action") != action or result.get("available") is not True
                or result.get("fresh") is not True
                or type(result.get("hard_max_z_mm")) not in {int, float}
                or result["hard_max_z_mm"] != HARD_MAX_Z_MM
                or type(result.get("min_z_mm")) not in {int, float}
                or result["min_z_mm"] != MIN_Z_MM):
            raise PiJobProtocolError("The Pi did not return a current bounded mainboard status")
        try:
            validate_max_z(result.get("max_z_mm"))
            finite_number(result.get("z_mm"), "Reported Z", -1000, 1000)
        except SafetyError as exc:
            raise PiJobProtocolError(f"Invalid mainboard response: {exc}") from exc
        if action == "z_max" and (result["max_z_persistent"] is not True
                                   or result["max_z_mm"] != float(value)):
            raise PiJobProtocolError("The Pi did not confirm the saved Z maximum")
        self._require_operation_current(generation)
        self._commit_current_response(response, action=ACTION_MACHINE_MAINBOARD)
        return result

    def probe_z(
        self, operation: str, *, confirmed: bool,
        clearance_z_mm: float = 20.0, support_height_mm: float = 0.0,
    ) -> dict[str, Any]:
        self._require_hardware_authority()
        generation = self._operation_stop_epoch()
        self._require_operation_current(generation)
        self._require_capabilities()
        self._require_controller_session_capability()
        if "pi-creality-z-probe-v1" not in (self._node_capabilities or ()):
            raise MachineError("Update the E3 Pi service to this feature revision to use the probe")
        response = self._rpc(ACTION_MACHINE_PROBE_Z, {
            "operation": operation, "confirmed": confirmed,
            "clearance_z_mm": clearance_z_mm, "support_height_mm": support_height_mm,
        })
        result = self._response_mapping(response, "result")
        self._require_operation_current(generation)
        self._commit_current_response(response, action=ACTION_MACHINE_PROBE_Z)
        return result

    def jog(self, dx_mm: float, dy_mm: float, feed_mm_min: float, *, full_control: bool = False) -> dict[str, Any]:
        self._require_hardware_authority()
        generation = self._operation_stop_epoch()
        self._require_operation_current(generation)
        self._require_capabilities()
        self._require_controller_session_capability()
        self._require_operation_current(generation)
        if type(full_control) is not bool:
            raise SafetyError("Full control must be an exact boolean")
        if "pi-guarded-jog-home-v1" not in (self._node_capabilities or ()):
            raise MachineError("Update the Pi companion to use guarded jog controls")
        response = self._rpc(
            ACTION_MACHINE_JOG,
            {
                "full_control": full_control,
                "dx_mm": dx_mm,
                "dy_mm": dy_mm,
                "feed_mm_min": feed_mm_min,
            },
        )
        result = self._response_mapping(response, "result")
        self._require_operation_current(generation)
        self._commit_current_response(response, action=ACTION_MACHINE_JOG)
        return result

    def send_command(
        self,
        line: str,
        timeout: float | None = None,
        *,
        _internal_motion: bool = False,
        _expected_stop_epoch: int | None = None,
    ) -> list[str]:
        self._require_hardware_authority()
        if _internal_motion:
            raise SafetyError(
                "Remote clients cannot request internal-motion command privileges"
            )
        generation = (
            self._operation_stop_epoch()
            if _expected_stop_epoch is None
            else _expected_stop_epoch
        )
        self._require_operation_current(generation)
        self._require_capabilities()
        self._require_controller_session_capability()
        self._require_operation_current(generation)
        payload: dict[str, Any] = {"line": line}
        if timeout is not None:
            payload["timeout"] = timeout
        response = self._rpc(ACTION_MACHINE_COMMAND, payload)
        raw = response.get("responses")
        if not isinstance(raw, list) or any(type(item) is not str for item in raw):
            raise PiJobProtocolError("Remote command response was invalid")
        self._require_operation_current(generation)
        self._commit_current_response(response, action=ACTION_MACHINE_COMMAND)
        return list(raw)

    def sample_realtime_position(
        self,
        timeout: float = 1.5,
        *,
        coordinate_state: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        self._require_hardware_authority()
        # Coordinate interpretation belongs to the Pi's trusted controller
        # session. A caller-provided local snapshot cannot replace it remotely.
        _ = coordinate_state
        generation = self._operation_stop_epoch()
        self._require_operation_current(generation)
        self._require_capabilities()
        self._require_controller_session_capability()
        self._require_operation_current(generation)
        response = self._rpc(
            ACTION_MACHINE_REALTIME_POSITION,
            {"timeout": timeout},
        )
        position = self._response_mapping(response, "position")
        self._require_operation_current(generation)
        self._commit_current_response(
            response,
            action=ACTION_MACHINE_REALTIME_POSITION,
        )
        return position

    def _open_stepper_hold(self) -> tuple[socket.socket, Any, str]:
        self._require_hardware_authority()
        expected_stop_epoch = self._operation_stop_epoch()
        self._require_operation_current(expected_stop_epoch)
        self._require_capabilities()
        self._require_controller_session_capability()
        self._require_operation_current(expected_stop_epoch)
        token = bridge_token_from_environment()
        sock: socket.socket | None = None
        request_id = self._request_id()
        with self._state_lock:
            metadata_supported = self._session_metadata_supported
            boot_id = self._node_boot_id
            session_generation = self._controller_session_generation
        try:
            sock = socket.create_connection(
                (self._target.host, self._target.port),
                timeout=_HOLD_CONNECT_TIMEOUT_SECONDS,
            )
            sock.settimeout(_HOLD_SESSION_TIMEOUT_SECONDS)
            channel = authenticate_client(sock, token)
            request = {
                "request_id": request_id,
                "action": ACTION_MACHINE_STEPPER_HOLD,
            }
            if metadata_supported:
                request["client_id"] = self._client_id
                if self._control_ownership_supported:
                    request["control_lease"] = True
                if boot_id is not None:
                    request["expected_boot_id"] = boot_id
                if session_generation is not None:
                    request["expected_session_generation"] = session_generation
            channel.send_json(request)
            response = self._validate_response(
                channel.receive_json(),
                request_id=request_id,
                action=ACTION_MACHINE_STEPPER_HOLD,
            )
            self._require_operation_current(expected_stop_epoch)
            self._commit_current_response(
                response,
                action=ACTION_MACHINE_STEPPER_HOLD,
            )
            lease_id = response.get("lease_id")
            if response.get("state") != "held" or not isinstance(lease_id, str):
                raise PiJobProtocolError(
                    "Remote stepper-hold response did not establish a lease"
                )
            return sock, channel, lease_id
        except Exception:
            if sock is not None:
                sock.close()
            raise

    def _release_stepper_hold(
        self,
        channel: Any,
        lease_id: str,
        *,
        expected_stop_epoch: int,
    ) -> None:
        request_id = self._request_id()
        request = {
            "request_id": request_id,
            "action": ACTION_MACHINE_STEPPER_HOLD_RELEASE,
            "lease_id": lease_id,
        }
        channel.send_json(request)
        response = self._validate_response(
            channel.receive_json(),
            request_id=request_id,
            action=ACTION_MACHINE_STEPPER_HOLD_RELEASE,
        )
        if response.get("state") != "released" or response.get("lease_id") != lease_id:
            raise PiJobProtocolError(
                "Remote stepper-hold release did not match its active lease"
            )
        self._require_operation_current(expected_stop_epoch)
        self._commit_current_response(
            response,
            action=ACTION_MACHINE_STEPPER_HOLD_RELEASE,
        )

    @contextmanager
    def temporary_stepper_hold(self):
        """Hold Pi steppers across local camera work on one authenticated session."""

        with self._hold_lock:
            depth = int(getattr(self._hold_context, "depth", 0))
            if depth:
                self._hold_context.depth = depth + 1
                try:
                    yield
                finally:
                    self._hold_context.depth -= 1
                return

            generation = self._operation_stop_epoch()
            self._require_operation_current(generation)
            sock, channel, lease_id = self._open_stepper_hold()
            self._require_operation_current(generation)
            self._hold_context.depth = 1
            body_error: BaseException | None = None
            try:
                yield
            except BaseException as exc:
                body_error = exc
                raise
            finally:
                self._hold_context.depth = 0
                try:
                    self._release_stepper_hold(
                        channel,
                        lease_id,
                        expected_stop_epoch=generation,
                    )
                except Exception as cleanup_error:
                    if body_error is None:
                        raise
                    add_note = getattr(body_error, "add_note", None)
                    if callable(add_note):
                        add_note(
                            f"Remote temporary stepper-hold cleanup failed: {cleanup_error}"
                        )
                finally:
                    sock.close()

    def _start_binding(self, program: ValidatedProgram) -> dict[str, Any]:
        binding: dict[str, Any] = {
            "program_digest": program.digest,
            "requires_laser_authorization": program.requires_laser_authorization,
            "requires_motion": program.requires_motion,
            "guarded_output_polygon_mm": _polygon_payload(
                program.guarded_output_polygon_mm
            ),
            "execution_policy_digest": execution_policy_digest(program),
        }
        with self._state_lock:
            diagnostics_supported = self._policy_diagnostics_supported
        if diagnostics_supported:
            binding["execution_policy_diagnostic"] = (
                execution_policy_diagnostic_profile(program)
            )
        return binding

    def _mark_start_uncertain(
        self,
        *,
        job_id: str,
        name: str,
        program: ValidatedProgram,
        generation: int,
    ) -> None:
        # This is the local dispatch commitment. Detach linearizes either before
        # it (generation changes and START is never sent) or after it (ownership
        # remains uncertain/accepted and detach stays non-destructive).
        with self._stop_epoch_lock:
            if self._stop_epoch != generation:
                raise MachineError("Job START was cancelled by desktop detach")
            with self._state_lock:
                self._accepted_job_id = None
                self._start_ownership_uncertain = True
                self._tracked_job_id = job_id
                self._tracked_program_digest = program.digest
                previous = self._status_cache.get("job")
                record = (
                    dict(previous)
                    if isinstance(previous, Mapping) and previous.get("job_id") == job_id
                    else {}
                )
                record.update(
                    {
                        "job_id": job_id,
                        "name": name,
                        "state": "starting",
                        "phase": "starting",
                        "error": None,
                        "started_at": None,
                        "finished_at": None,
                        "ownership_accepted": False,
                        "start_accepted_at": None,
                        "completed_lines": 0,
                        "status_stale": False,
                        "program_digest": program.digest,
                        "requires_laser_authorization": (
                            program.requires_laser_authorization
                        ),
                        "requires_motion": program.requires_motion,
                    }
                )
                self._cache_job_record(record)

    def _recover_lost_start(
        self,
        *,
        job_id: str,
        original_error: MachineError,
        expected_stop_epoch: int,
    ) -> dict[str, Any]:
        self._mark_monitor_disconnected(
            "START response unavailable; querying the same Pi job before any further action"
        )
        deadline = time.monotonic() + _START_RECOVERY_POLL_SECONDS
        while True:
            try:
                self._require_operation_current(expected_stop_epoch)
                remaining = deadline - time.monotonic()
                if remaining <= 0.0:
                    raise PiJobProtocolError(
                        "Pi START ownership recovery deadline expired"
                    )
                response = self._rpc(
                    ACTION_JOB_STATUS,
                    {"job_id": job_id},
                    timeout=remaining,
                    deadline=deadline,
                )
                record = self._response_mapping(response, "job")
                self._require_operation_current(expected_stop_epoch)
                self._commit_current_response(
                    response,
                    action=ACTION_JOB_STATUS,
                )
            except MachineError as recovery_error:
                self._mark_monitor_disconnected(str(recovery_error))
                raise MachineError(
                    "The Pi START response was lost and job ownership is uncertain. "
                    "The desktop did not retry START; reconnect and inspect this same "
                    f"job ({job_id}) before taking further action. Initial error: "
                    f"{original_error}"
                ) from recovery_error

            state = _job_state(record)
            ownership_accepted = record.get("ownership_accepted") is True
            if ownership_accepted and (
                state in _ACTIVE_JOB_STATES or state in _TERMINAL_JOB_STATES
            ):
                job = self._cache_job_record(record, accepted=True)
                return self._start_result(job, accepted=True, duplicate=True)

            self._cache_job_record(record)
            if state not in _ACTIVE_JOB_STATES:
                with self._state_lock:
                    self._start_ownership_uncertain = False
                    self._accepted_job_id = None
                self._cache_job_record(record, accepted=False)
                raise MachineError(
                    "The Pi did not accept START before the response was lost; the "
                    "prepared or failed job was not restarted automatically. "
                    + " ".join(str(record.get("error") or original_error).split())[:512]
                ) from original_error
            if time.monotonic() >= deadline:
                raise MachineError(
                    "The Pi is still performing final START checks without a durable "
                    "ownership-acceptance marker. The desktop did not retry START; "
                    f"continue monitoring this same job ({job_id})"
                ) from original_error
            time.sleep(_START_RECOVERY_POLL_INTERVAL_SECONDS)

    @staticmethod
    def _start_result(
        job: Mapping[str, Any],
        *,
        accepted: bool,
        duplicate: bool,
    ) -> dict[str, Any]:
        result = copy.deepcopy(dict(job))
        result.update(
            {
                "accepted": accepted,
                "duplicate": duplicate,
                "execution_owner": "pi",
            }
        )
        return result

    @contextmanager
    def _submission_scope(self):
        # Local presentation of this one submission, never machine authority.
        # The operation lock spans entry/exit so a previous worker cannot clear
        # a newer submission. Monitor job replies do not write these fields.
        with self._state_lock:
            self._job_submission = None
        try:
            yield
        except Exception as exc:
            with self._state_lock:
                if self._job_submission is not None:
                    self._job_submission.update(
                        phase="starting" if self._start_ownership_uncertain else "failed",
                        error=str(exc)[:512],
                    )
            raise
        else:
            with self._state_lock:
                self._job_submission = None
        finally:
            self._monitor_wake.set()

    def _submission_progress(self, job_id: str, **fields: Any) -> None:
        with self._state_lock:
            if self._job_submission is not None and self._job_submission["job_id"] == job_id:
                self._job_submission.update(fields)

    def start_validated_program(
        self,
        program: ValidatedProgram,
        name: str = "generated.gcode",
        *,
        _expected_stop_epoch: int | None = None,
        _deferred_authorization: tuple[str, int] | None = None,
    ) -> dict[str, Any]:
        generation = (
            self._operation_stop_epoch()
            if _expected_stop_epoch is None
            else _expected_stop_epoch
        )
        with self._operation_lock, self._submission_scope():
            self._require_hardware_authority()
            self._require_operation_current(generation)
            self._require_capabilities()
            self._require_controller_session_capability()
            self._require_operation_current(generation)
            self._require_current_program(program)
            validated_name = validate_job_name(name)
            canonical = canonical_program_bytes(program)
            if not 1 <= len(canonical) <= MAX_JOB_BYTES:
                raise MachineError(
                    f"Canonical job must contain 1 through {MAX_JOB_BYTES} bytes"
                )
            if hashlib.sha256(canonical).hexdigest() != program.digest:
                raise SafetyError("Canonical job bytes did not match the preflight digest")
            authorization = (
                self._consume_start_authorization(program)
                if _deferred_authorization is None else None
            )
            # Validation remains bounded, but its budget scales with job size.
            # This affects preparation/START only, never status or STOP deadlines.
            preparation_timeout = max(_DEFAULT_RPC_TIMEOUT_SECONDS, min(900.0, len(program.lines) / 1000.0))
            job_id = str(uuid.uuid4())
            local_job_created_at = time.time()
            self._record_local_job_identity(job_id, local_job_created_at)
            self._record_client_diagnostics(
                job_id,
                job_created_at=local_job_created_at,
            )
            binding = self._start_binding(program)
            with self._state_lock:
                preparation_session = (self._node_boot_id, self._controller_session_generation)
                cached_job = self._status_cache.get("job")
                accepted_active = bool(
                    isinstance(cached_job, Mapping)
                    and cached_job.get("ownership_accepted") is True
                    and _job_state(cached_job) in _ACTIVE_JOB_STATES
                )
                if self._start_ownership_uncertain or accepted_active:
                    raise MachineError(
                        "Cannot prepare another job while Pi execution is active or "
                        "START ownership is uncertain"
                    )
                # A completed prior UUID must not outrank this new upload in the
                # background monitor. The local identity map remains available
                # for exact receipt validation.
                self._accepted_job_id = None
                self._upload_job_id = job_id
                self._tracked_job_id = job_id
                self._tracked_program_digest = program.digest
                self._job_submission = {
                    "job_id": job_id, "phase": "uploading",
                    "expected_size": len(canonical), "received_size": 0,
                    "started_monotonic": time.monotonic(),
                }
                self._cache_job_record({
                    "job_id": job_id, "name": validated_name, "state": "receiving",
                    "phase": "uploading", "program_digest": program.digest,
                    "ownership_accepted": False,
                    "expected_size": len(canonical), "received_size": 0,
                })

            upload_started = time.monotonic()
            try:
                self._require_operation_current(generation)
                begin = self._rpc(
                    ACTION_JOB_BEGIN,
                    {
                        "job_id": job_id,
                        "name": validated_name,
                        "expected_size": len(canonical),
                        "expected_sha256": program.digest,
                        "guarded_output_polygon_mm": binding[
                            "guarded_output_polygon_mm"
                        ],
                    },
                )
                self._require_operation_current(generation)
                self._commit_current_response(begin, action=ACTION_JOB_BEGIN)
                self._cache_job_record(self._response_mapping(begin, "job"))
                offset = 0
                compressed_upload = CAPABILITY_PI_COMPRESSED_UPLOAD in (self._node_capabilities or ())
                piece_limit = MAX_EXPANDED_CHUNK_BYTES if compressed_upload else MAX_UPLOAD_CHUNK_BYTES
                while offset < len(canonical):
                    self._require_operation_current(generation)
                    chunk_action, encoded_chunk, chunk_size = encode_upload_piece(
                        canonical[offset : offset + piece_limit], compressed=compressed_upload,
                    )
                    self._require_operation_current(generation)
                    chunk_response = self._rpc(
                        chunk_action,
                        {
                            "job_id": job_id,
                            "offset": offset,
                            "data_b64": encoded_chunk,
                        },
                    )
                    self._require_operation_current(generation)
                    self._commit_current_response(
                        chunk_response,
                        action=chunk_action,
                    )
                    self._cache_job_record(
                        self._response_mapping(chunk_response, "job")
                    )
                    offset += chunk_size
                    self._submission_progress(job_id, received_size=offset)
                upload_seconds = max(0.0, time.monotonic() - upload_started)
                self._record_client_diagnostics(
                    job_id,
                    upload_bytes=len(canonical),
                    upload_seconds=round(upload_seconds, 6),
                    throughput_bps=round(
                        len(canonical) / max(upload_seconds, 1e-9),
                        3,
                    ),
                )
                self._require_operation_current(generation)
                finalize_started = time.monotonic()
                self._submission_progress(job_id, phase="verifying")
                finalize = self._rpc(
                    ACTION_JOB_FINALIZE,
                    {"job_id": job_id, **binding},
                    timeout=preparation_timeout,
                )
                self._require_operation_current(generation)
                self._commit_current_response(
                    finalize,
                    action=ACTION_JOB_FINALIZE,
                )
                if finalize.get("ready") is not True:
                    raise PiJobProtocolError(
                        "Remote job finalization did not report an exact READY state"
                    )
                finalize_seconds = max(0.0, time.monotonic() - finalize_started)
                self._record_client_diagnostics(
                    job_id,
                    finalize_seconds=round(finalize_seconds, 6),
                )
                self._cache_job_record(self._response_mapping(finalize, "job"))
                self._require_operation_current(generation)
            except Exception as exc:
                with self._state_lock:
                    self._upload_job_id = None
                    self._status_cache["job"] = {
                        "job_id": job_id, "name": validated_name,
                        "state": "failed", "phase": "failed", "running": False,
                        "ownership_accepted": False,
                        "error": "Job preparation failed: " + str(exc)[:512],
                    }
                raise

            try:
                if _deferred_authorization is not None:
                    # Explicit START intent spans inert preparation. Create the
                    # short-lived one-use grant only after the Pi is ready; STOP,
                    # disarm and session changes must still revoke that intent.
                    phrase, authorization_epoch = _deferred_authorization
                    self._require_current_program(program)
                    with self._stop_epoch_lock, self._state_lock:
                        if self._stop_epoch != generation:
                            raise MachineError("Start was cancelled by software STOP")
                        if self._authorization_epoch != authorization_epoch:
                            raise SafetyError("START authorization was revoked during preparation; the prepared Pi job remains inert")
                        if preparation_session != (self._node_boot_id, self._controller_session_generation):
                            raise SafetyError("Controller session changed during preparation; prepare the job again")
                        authorization = (phrase, time.monotonic() + float(self.laser_settings.arm_timeout_seconds), authorization_epoch)
                self._require_current_material_surface(program)
                authorization_phrase = self._authorization_phrase_for_start(
                    authorization
                )
            except Exception:
                with self._state_lock:
                    self._upload_job_id = None
                raise
            start_payload: dict[str, Any] = {
                "job_id": job_id, **binding,
                "expected_boot_id": preparation_session[0],
                "expected_session_generation": preparation_session[1],
            }
            if authorization_phrase is not None:
                start_payload["authorization_phrase"] = authorization_phrase
            self._mark_start_uncertain(
                job_id=job_id,
                name=validated_name,
                program=program,
                generation=generation,
            )
            start_requested = time.monotonic()
            self._submission_progress(job_id, phase="starting")
            try:
                self._require_operation_current(generation)
                start = self._rpc(ACTION_JOB_START, start_payload, timeout=preparation_timeout)
            except _RemoteRequestRejected as exc:
                self._require_operation_current(generation)
                with self._state_lock:
                    self._start_ownership_uncertain = False
                    self._accepted_job_id = None
                    self._upload_job_id = None
                    self._status_cache["job"].update(
                        state="failed", phase="failed", running=False,
                        ownership_uncertain=False, execution_owner="none",
                        error=" ".join(str(exc).split())[:512],
                    )
                raise
            except MachineError as exc:
                with self._state_lock:
                    self._upload_job_id = None
                return self._recover_lost_start(
                    job_id=job_id,
                    original_error=exc,
                    expected_stop_epoch=generation,
                )
            finally:
                self._record_client_diagnostics(
                    job_id,
                    start_latency_seconds=round(
                        max(0.0, time.monotonic() - start_requested),
                        6,
                    ),
                )

            self._require_operation_current(generation)
            self._commit_current_response(start, action=ACTION_JOB_START)
            start_job = self._response_mapping(start, "job")
            start_accepted_at = start_job.get("start_accepted_at")
            durable_acceptance = bool(
                start_job.get("ownership_accepted") is True
                and type(start_accepted_at) in {int, float}
                and math.isfinite(float(start_accepted_at))
            )
            if (
                start.get("accepted") is not True
                or start.get("execution_owner") != "pi"
                or not durable_acceptance
            ):
                invalid = PiJobProtocolError(
                    "Remote START response did not transfer execution ownership to the Pi"
                )
                with self._state_lock:
                    self._upload_job_id = None
                return self._recover_lost_start(
                    job_id=job_id,
                    original_error=invalid,
                    expected_stop_epoch=generation,
                )
            job = self._cache_job_record(
                start_job,
                accepted=True,
            )
            with self._state_lock:
                self._upload_job_id = None
            duplicate = start.get("duplicate")
            if type(duplicate) is not bool:
                raise PiJobProtocolError(
                    "Remote START response contained an invalid duplicate flag"
                )
            return self._start_result(job, accepted=True, duplicate=duplicate)

    def start_preflighted_program(
        self,
        program: ValidatedProgram,
        name: str = "generated.gcode",
        *,
        authorization_phrase: str | None = None,
    ) -> dict[str, Any]:
        generation = self._operation_stop_epoch()
        with self._state_lock:
            self._authorization_epoch += 1
            self._clear_arm_locked()
            authorization_epoch = self._authorization_epoch
        self._require_current_program(program)
        deferred = None
        if program.requires_laser_authorization:
            if authorization_phrase is None:
                raise SafetyError(
                    "This powered program requires explicit START authorization"
                )
            if type(authorization_phrase) is not str or authorization_phrase.strip() != self.ARM_PHRASE:
                raise SafetyError("Arming phrase did not match")
            if self.laser_lockout:
                raise SafetyError("Laser output is locked out for this process")
            deferred = (authorization_phrase.strip(), authorization_epoch)
        return self.start_validated_program(
            program, name, _expected_stop_epoch=generation,
            _deferred_authorization=deferred,
        )

    def start_job(self, text: str, name: str = "generated.gcode") -> dict[str, Any]:
        generation = self._operation_stop_epoch()
        try:
            program = self.preflight_program(text)
        except Exception:
            operation_current = self.operation_generation() == generation
            with self._state_lock:
                if operation_current:
                    self._clear_arm_locked()
            raise
        return self.start_validated_program(
            program,
            name,
            _expected_stop_epoch=generation,
        )

    def request_pause(self, *, resume: bool = False, expected_run_id: int | None = None,
                      expected_pause_revision: int | None = None) -> dict[str, Any]:
        if type(resume) is not bool:
            raise SafetyError("resume must be an exact boolean")
        self._require_hardware_authority()
        generation = self._operation_stop_epoch()
        self._require_capabilities()
        self._require_controller_session_capability()
        with self._state_lock:
            if "pi-job-pause-v1" not in (self._node_capabilities or ()):
                raise MachineError("Update the Pi companion to enable job Pause / Resume")
            job_id = self._accepted_job_id
            if job_id is None:
                raise MachineError("Pause/resume requires an accepted Pi-owned job")
        self._require_operation_current(generation)
        action = ACTION_JOB_RESUME if resume else ACTION_JOB_PAUSE
        # Never retry a timed-out motion-authorizing operation. Monitoring tells
        # the operator whether the Pi accepted it, using the same job identity.
        response = self._rpc(action, {
            "job_id": job_id, "expected_run_id": expected_run_id,
            "expected_pause_revision": expected_pause_revision,
        }, timeout=3.0)
        self._require_operation_current(generation)
        self._commit_current_response(response, action=action)
        status = self._response_mapping(response, "status")
        with self._state_lock:
            record = copy.deepcopy(self._status_cache.get("job"))
        self._cache_remote_status(status, job_record=record, response=response)
        return self.status()

    def request_cancel(self, *, expected_run_id: int, expected_pause_revision: int,
                       finish_buffered: bool = False) -> dict[str, Any]:
        self._require_hardware_authority()
        generation = self._operation_stop_epoch()
        self._require_capabilities()
        self._require_controller_session_capability()
        with self._state_lock:
            if "pi-job-controls-v1" not in (self._node_capabilities or ()):
                raise MachineError("Update the Pi companion to enable normal Stop job")
            job_id = self._accepted_job_id
            if job_id is None:
                raise MachineError("Stop job requires an accepted Pi-owned job")
        self._require_operation_current(generation)
        response = self._rpc(ACTION_JOB_CANCEL, {
            "job_id": job_id, "expected_run_id": expected_run_id,
            "expected_pause_revision": expected_pause_revision, "finish_buffered": finish_buffered,
        }, timeout=3.0)
        self._require_operation_current(generation)
        self._commit_current_response(response, action=ACTION_JOB_CANCEL)
        status = self._response_mapping(response, "status")
        with self._state_lock:
            record = copy.deepcopy(self._status_cache.get("job"))
        self._cache_remote_status(status, job_record=record, response=response)
        return self.status()

    def request_job_stop(self) -> None:
        # Use only already cached capabilities: STOP never waits for negotiation.
        with self._state_lock:
            supported = "pi-job-stop-retain-z-v1" in (self._node_capabilities or ())
        self.request_stop(emergency=not supported, _retain_z=supported)

    def request_stop(self, emergency: bool = False, *, _retain_z: bool = False) -> None:
        if type(emergency) is not bool:
            raise TypeError("emergency must be an exact boolean")
        with self._stop_epoch_lock:
            self._stop_epoch += 1
            stop_generation = self._stop_epoch
        with self._state_lock:
            self._authorization_epoch += 1
            self._clear_arm_locked()
            job_id = self._accepted_job_id or self._tracked_job_id
            self._job_submission = None
        payload: dict[str, Any] = {"emergency": emergency}
        if _retain_z:
            payload["retain_z"] = True
        if job_id is not None:
            payload["job_id"] = job_id
        stop_deadline = time.monotonic() + _STOP_RPC_TIMEOUT_SECONDS
        response = self._rpc(
            ACTION_JOB_STOP,
            payload,
            timeout=_STOP_RPC_TIMEOUT_SECONDS,
            deadline=stop_deadline,
        )
        self._require_operation_current(stop_generation)
        self._commit_current_response(response, action=ACTION_JOB_STOP)
        raw_job = response.get("job")
        if raw_job is not None:
            if not isinstance(raw_job, Mapping):
                raise PiJobProtocolError("Remote STOP response contained invalid job data")
            self._cache_job_record(raw_job, accepted=True)

    def stop_job(self, emergency: bool = False) -> None:
        self.request_stop(emergency=emergency)

    @staticmethod
    def _receipt_from_job(
        job: Mapping[str, Any],
        *,
        program_digest: str,
    ) -> dict[str, Any] | None:
        candidate = job.get("receipt", job.get("last_successful_job"))
        if isinstance(candidate, Mapping):
            receipt = copy.deepcopy(dict(candidate))
            if "job_id" not in receipt and isinstance(job.get("job_id"), str):
                receipt["job_id"] = job["job_id"]
        elif _job_state(job) == "complete" and not job.get("error"):
            receipt = {
                "name": job.get("name", ""),
                "program_digest": job.get(
                    "program_digest", job.get("expected_sha256")
                ),
                "powered": job.get(
                    "powered", job.get("requires_laser_authorization", False)
                ),
                "started_at": job.get("started_at"),
                "finished_at": job.get("finished_at"),
                "completed_lines": job.get(
                    "completed_lines", job.get("completed_commands", 0)
                ),
                "total_lines": job.get("total_lines", job.get("total_commands", 0)),
                "backend": job.get("backend", "serial"),
                "protocol": job.get("protocol"),
                "hardware_enabled": job.get("hardware_enabled", True),
                "execution_owner": "pi",
                "job_id": job.get("job_id"),
            }
        else:
            return None
        finished_at = receipt.get("finished_at")
        if (
            receipt.get("program_digest") != program_digest
            or type(finished_at) not in {int, float}
            or not math.isfinite(float(finished_at))
        ):
            return None
        return receipt

    def _receipt_started_locally_after(
        self,
        receipt: Mapping[str, Any],
        threshold: float,
    ) -> bool:
        job_id = receipt.get("job_id")
        if not isinstance(job_id, str):
            return False
        with self._state_lock:
            created_at = self._local_job_created_at.get(job_id)
        return created_at is not None and created_at >= threshold

    def successful_job_receipt(
        self,
        program_digest: str,
        *,
        not_before: float,
    ) -> dict[str, Any] | None:
        if (
            type(program_digest) is not str
            or _PROGRAM_DIGEST_PATTERN.fullmatch(program_digest) is None
            or type(not_before) not in {int, float}
            or not math.isfinite(float(not_before))
        ):
            return None
        threshold = float(not_before)
        with self._state_lock:
            status = copy.deepcopy(self._status_cache)
            job_id = self._tracked_job_id
        last = status.get("last_successful_job")
        if isinstance(last, Mapping):
            receipt = self._receipt_from_job(
                {"state": "complete", "receipt": last},
                program_digest=program_digest,
            )
            if receipt is not None and self._receipt_started_locally_after(
                receipt,
                threshold,
            ):
                return receipt
        cached_job = status.get("job")
        if isinstance(cached_job, Mapping):
            receipt = self._receipt_from_job(
                cached_job,
                program_digest=program_digest,
            )
            if receipt is not None and self._receipt_started_locally_after(
                receipt,
                threshold,
            ):
                return receipt
        if job_id is None:
            return None
        generation = self._operation_stop_epoch()
        try:
            self._require_operation_current(generation)
            response = self._rpc(ACTION_JOB_RESULT, {"job_id": job_id})
            job = self._response_mapping(response, "job")
            self._require_operation_current(generation)
            self._commit_current_response(response, action=ACTION_JOB_RESULT)
        except MachineError:
            return None
        self._cache_job_record(job, accepted=True)
        receipt = self._receipt_from_job(
            job,
            program_digest=program_digest,
        )
        if receipt is None or not self._receipt_started_locally_after(
            receipt,
            threshold,
        ):
            return None
        return receipt


__all__ = ["RemoteMachineService"]
