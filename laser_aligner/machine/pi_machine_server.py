from __future__ import annotations

import copy
import hashlib
import json
import logging
import math
import select
import socket
import threading
import time
import uuid
from collections import OrderedDict
from collections.abc import Mapping
from contextlib import contextmanager
from dataclasses import dataclass
from typing import Any

from ..errors import MachineError, SafetyError
from ..identity import application_version, build_revision
from ..raster_safety import CAPABILITY as RASTER_TRAVEL_CAPABILITY
from ..raster_safety import SURFACE_CAPABILITY as RASTER_SURFACE_TRAVEL_CAPABILITY
from .material_surface import CAPABILITY as MATERIAL_SURFACE_CAPABILITY
from .pi_job_protocol import (
    ACTION_JOB_ACTIVE,
    ACTION_JOB_BEGIN,
    ACTION_JOB_CANCEL,
    ACTION_JOB_CHUNK,
    ACTION_JOB_CHUNK_COMPRESSED,
    ACTION_JOB_DELETE,
    ACTION_JOB_FINALIZE,
    ACTION_JOB_LATEST,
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
    ERROR_CONTROLLER_BUSY,
    ERROR_CONTROLLER_IN_USE,
    ERROR_CONTROLLER_REJECTED,
    ERROR_CONTROLLER_STALE_SESSION,
    ERROR_INTERNAL,
    ERROR_INVALID_REQUEST,
    ERROR_JOB_ACTIVE,
    ERROR_REQUEST_CONFLICT,
    ERROR_SAFETY_REJECTED,
    ERROR_SERVICE_SHUTTING_DOWN,
    PROTOCOL_VERSION,
    AuthenticatedChannel,
    PiJobProtocolError,
    authenticate_server,
    decode_compressed_upload_chunk,
    decode_upload_chunk,
    validate_boot_id,
    validate_client_id,
    validate_guarded_output_polygon,
    validate_job_id,
    validate_job_name,
    validate_job_size,
    validate_request_id,
    validate_session_generation,
    validate_sha256,
    validate_upload_offset,
)
from .pi_job_service import EXECUTION_OWNER, PiJobService, PiJobServiceError
from .probe_pin import ProbePinDiagnosticError

LOGGER = logging.getLogger(__name__)

ACTION_SERVICE_CAPABILITIES = "service.capabilities"
ACTION_MACHINE_STATUS = "machine.status"
ACTION_MACHINE_CONNECT = "machine.connect"
ACTION_MACHINE_REPLACE_CONNECTION = "machine.replace_connection"
ACTION_MACHINE_DISCONNECT = "machine.disconnect"
ACTION_MACHINE_CONTROL_RELEASE = "machine.control_release"
ACTION_MACHINE_PREPARE_PHOTO_POSITION = "machine.prepare_photo_position"
ACTION_MACHINE_PREPARE_JOB_START = "machine.prepare_job_start"
ACTION_MACHINE_JOG = "machine.jog"
ACTION_MACHINE_PROBE_Z = "machine.probe_z"
ACTION_MACHINE_PROBE_PIN = "machine.probe_pin"
ACTION_MACHINE_MAINBOARD = "machine.mainboard"
ACTION_MACHINE_FOCUS = "machine.focus_control"
ACTION_MACHINE_COMMAND = "machine.command"
ACTION_MACHINE_REALTIME_POSITION = "machine.realtime_position"
ACTION_MACHINE_STEPPER_HOLD = "machine.stepper_hold"
ACTION_MACHINE_STEPPER_HOLD_RELEASE = "machine.stepper_hold.release"

MACHINE_ACTIONS = frozenset(
    {
        ACTION_MACHINE_STATUS,
        ACTION_MACHINE_CONNECT,
        ACTION_MACHINE_REPLACE_CONNECTION,
        ACTION_MACHINE_DISCONNECT,
        ACTION_MACHINE_CONTROL_RELEASE,
        ACTION_MACHINE_PREPARE_PHOTO_POSITION,
        ACTION_MACHINE_PREPARE_JOB_START,
        ACTION_MACHINE_JOG,
        ACTION_MACHINE_PROBE_Z,
        ACTION_MACHINE_PROBE_PIN,
        ACTION_MACHINE_MAINBOARD,
        ACTION_MACHINE_FOCUS,
        ACTION_MACHINE_COMMAND,
        ACTION_MACHINE_REALTIME_POSITION,
        ACTION_MACHINE_STEPPER_HOLD,
        ACTION_MACHINE_STEPPER_HOLD_RELEASE,
    }
)

SERVER_CAPABILITIES = (
    "pi-job-stop-retain-z-v1",
    CAPABILITY_PI_COMPRESSED_UPLOAD,
    "pi-job-pause-v1",
    "pi-job-controls-v1",
    RASTER_TRAVEL_CAPABILITY,
    RASTER_SURFACE_TRAVEL_CAPABILITY,
    MATERIAL_SURFACE_CAPABILITY,
    "pi-mainboard-z-v1",
    "pi-laser-focus-v1",
    "pi-laser-focus-xy-v1",
    "pi-laser-focus-click-v1",
    "pi-laser-focus-recovery-v1",
    "pi-laser-focus-xy-recovery-v1",
    "pi-job-focus-v1",
    "pi-workpiece-focus-v1",
    "pi-operation-focus-v1",
    "pi-thickness-focus-v2",
    "pi-manual-workpiece-height-v1",
    "pi-saved-workpiece-v1",
    "pi-guarded-jog-home-v1",
    "pi-creality-z-probe-v1",
    CAPABILITY_PI_OWNED_JOBS,
    CAPABILITY_PI_SECONDARY_MARLIN_FAN,
    CAPABILITY_PI_EXECUTION_POLICY_DIAGNOSTICS,
    CAPABILITY_PI_CONTROLLER_SESSION,
    CAPABILITY_PI_STRUCTURED_ERRORS,
    CAPABILITY_PI_COHERENT_STATUS,
    CAPABILITY_PI_CONTROL_OWNER,
    "same-channel-stepper-hold-v1",
)

# This mapping is the discoverable server contract used by the desktop client.
# `action` and canonical UUID `request_id` are required on every request in
# addition to the per-action fields below.
SERVER_ACTION_SCHEMAS: dict[str, dict[str, tuple[str, ...] | str]] = {
    ACTION_MACHINE_FOCUS: {
        "required": ("control", "confirmed", "value", "clearance_z_mm", "gap_mm", "measurement_id", "preview_id"),
        "optional": (),
        "response": ("result",),
    },
    ACTION_MACHINE_MAINBOARD: {
        "required": ("control", "value", "confirmed"),
        "optional": (),
        "response": ("result",),
    },
    ACTION_SERVICE_CAPABILITIES: {
        "required": (),
        "optional": (),
        "response": (
            "protocol_version",
            "capabilities",
            "actions",
            "boot_id",
            "build",
        ),
    },
    ACTION_MACHINE_STATUS: {
        "required": (),
        "optional": ("client_id",),
        "response": ("status", "active_job", "latest_job"),
    },
    ACTION_MACHINE_CONTROL_RELEASE: {
        "required": ("client_id", "expected_boot_id", "expected_control_owner_revision"),
        "optional": (),
        "response": ("released",),
    },
    ACTION_MACHINE_CONNECT: {
        "required": (),
        "optional": (),
        "response": ("status",),
    },
    ACTION_MACHINE_REPLACE_CONNECTION: {
        "required": (),
        "optional": (),
        "response": ("status",),
    },
    ACTION_MACHINE_DISCONNECT: {
        "required": (),
        "optional": ("expected_control_owner_revision",),
        "response": ("status",),
    },
    ACTION_MACHINE_PREPARE_PHOTO_POSITION: {
        "required": (),
        "optional": ("capture_home_position",),
        "response": ("result",),
    },
    ACTION_MACHINE_PREPARE_JOB_START: {
        "required": (),
        "optional": (),
        "response": ("result",),
    },
    ACTION_MACHINE_JOG: {
        "required": ("dx_mm", "dy_mm", "feed_mm_min"),
        "optional": ("full_control",),
        "response": ("result",),
    },
    ACTION_MACHINE_PROBE_Z: {
        "required": ("operation", "confirmed", "clearance_z_mm", "support_height_mm"),
        "optional": (),
        "response": ("result",),
    },
    ACTION_MACHINE_PROBE_PIN: {
        "required": ("pin_action", "confirmed"),
        "optional": (),
        "response": ("result",),
    },
    ACTION_MACHINE_COMMAND: {
        "required": ("line",),
        "optional": ("timeout",),
        "response": ("responses",),
    },
    ACTION_MACHINE_REALTIME_POSITION: {
        "required": (),
        "optional": ("timeout",),
        "response": ("position",),
    },
    ACTION_MACHINE_STEPPER_HOLD: {
        "required": (),
        "optional": (),
        "response": ("state", "lease_id"),
        "replay": "forbidden",
    },
    ACTION_MACHINE_STEPPER_HOLD_RELEASE: {
        "required": ("lease_id",),
        "optional": (),
        "response": ("state", "lease_id"),
        "transport": "same authenticated channel as machine.stepper_hold",
    },
    ACTION_JOB_BEGIN: {
        "required": ("job_id", "name", "expected_size", "expected_sha256"),
        "optional": ("guarded_output_polygon_mm",),
        "response": ("job",),
    },
    ACTION_JOB_CHUNK: {
        "required": ("job_id", "offset", "data_b64"),
        "optional": (),
        "response": ("job",),
    },
    ACTION_JOB_CHUNK_COMPRESSED: {
        "required": ("job_id", "offset", "data_b64"),
        "optional": (),
        "response": ("job",),
    },
    ACTION_JOB_FINALIZE: {
        "required": (
            "job_id",
            "program_digest",
            "requires_laser_authorization",
            "requires_motion",
            "guarded_output_polygon_mm",
            "execution_policy_digest",
        ),
        "optional": ("execution_policy_diagnostic",),
        "response": ("job", "ready", "verification_seconds"),
    },
    ACTION_JOB_START: {
        "required": (
            "job_id",
            "program_digest",
            "requires_laser_authorization",
            "requires_motion",
            "guarded_output_polygon_mm",
            "execution_policy_digest",
        ),
        "optional": ("authorization_phrase", "execution_policy_diagnostic"),
        "response": (
            "accepted",
            "duplicate",
            "execution_owner",
            "job",
            "start_latency_seconds",
        ),
    },
    ACTION_JOB_STATUS: {
        "required": ("job_id",),
        "optional": (),
        "response": ("job",),
    },
    ACTION_JOB_ACTIVE: {
        "required": (),
        "optional": (),
        "response": ("job",),
    },
    ACTION_JOB_RESULT: {
        "required": ("job_id",),
        "optional": (),
        "response": ("job",),
    },
    ACTION_JOB_LATEST: {
        "required": (),
        "optional": (),
        "response": ("job",),
    },
    ACTION_JOB_STOP: {
        "required": (),
        "optional": ("job_id", "emergency", "retain_z"),
        "response": ("job",),
        "priority": "bypasses ordinary operation serialization",
    },
    ACTION_JOB_CANCEL: {
        "required": ("job_id", "expected_run_id", "expected_pause_revision", "finish_buffered"),
        "optional": (),
        "response": ("status",),
    },
    ACTION_JOB_PAUSE: {
        "required": ("job_id", "expected_run_id", "expected_pause_revision"),
        "optional": (),
        "response": ("status",),
    },
    ACTION_JOB_RESUME: {
        "required": ("job_id", "expected_run_id", "expected_pause_revision"),
        "optional": (),
        "response": ("status",),
    },
    ACTION_JOB_DELETE: {
        "required": ("job_id",),
        "optional": (),
        "response": ("job",),
    },
}

_MONITOR_ACTIONS = frozenset(
    {
        ACTION_MACHINE_STATUS,
        ACTION_JOB_STATUS,
        ACTION_JOB_ACTIVE,
        ACTION_JOB_RESULT,
        ACTION_JOB_LATEST,
    }
)
_MAX_CLIENTS = 16
_PRIORITY_RESERVE_CLIENTS = 2
_MAX_REPLAY_ENTRIES = 256
_HANDSHAKE_TIMEOUT_SECONDS = 5.0
_PRIORITY_HANDSHAKE_TIMEOUT_SECONDS = 1.0
_REQUEST_TIMEOUT_SECONDS = 130.0
_STEPPER_HOLD_LEASE_SECONDS = 120.0
_MAX_COMMAND_TIMEOUT_SECONDS = 120.0
_MAX_REALTIME_TIMEOUT_SECONDS = 10.0
_MAX_ERROR_CHARACTERS = 512
_SHUTDOWN_JOIN_SECONDS = 2.0
_CONTROL_LEASE_SECONDS = 30.0

_SESSION_MUTATING_ACTIONS = frozenset(
    {
        ACTION_JOB_CANCEL,
        ACTION_JOB_PAUSE,
        ACTION_JOB_RESUME,
        ACTION_MACHINE_MAINBOARD,
        ACTION_MACHINE_FOCUS,
        ACTION_MACHINE_PROBE_Z,
        ACTION_MACHINE_PROBE_PIN,
        ACTION_MACHINE_CONNECT,
        ACTION_MACHINE_REPLACE_CONNECTION,
        ACTION_MACHINE_DISCONNECT,
        ACTION_MACHINE_PREPARE_PHOTO_POSITION,
        ACTION_MACHINE_PREPARE_JOB_START,
        ACTION_MACHINE_JOG,
        ACTION_MACHINE_COMMAND,
        ACTION_MACHINE_REALTIME_POSITION,
        ACTION_MACHINE_STEPPER_HOLD,
        ACTION_JOB_START,
    }
)
_SESSION_CONTEXT_FIELDS = (
    "client_id",
    "expected_boot_id",
    "expected_session_generation",
)
for _session_action in _SESSION_MUTATING_ACTIONS:
    _session_schema = SERVER_ACTION_SCHEMAS[_session_action]
    _session_schema["required"] = (
        *tuple(_session_schema["required"]),
        *_SESSION_CONTEXT_FIELDS,
    )
    _session_schema["optional"] = (
        *tuple(_session_schema["optional"]),
        "control_lease",
    )
_CONTROL_CLAIM_ACTIONS = frozenset(
    {ACTION_MACHINE_CONNECT, ACTION_MACHINE_REPLACE_CONNECTION, ACTION_JOB_START}
)
_SHUTDOWN_ALLOWED_ACTIONS = _MONITOR_ACTIONS | frozenset(
    {ACTION_SERVICE_CAPABILITIES, ACTION_JOB_STOP, ACTION_MACHINE_CONTROL_RELEASE}
)
_ERROR_CODES = frozenset(
    {
        ERROR_CONTROLLER_BUSY,
        ERROR_CONTROLLER_IN_USE,
        ERROR_CONTROLLER_REJECTED,
        ERROR_CONTROLLER_STALE_SESSION,
        ERROR_INTERNAL,
        ERROR_INVALID_REQUEST,
        ERROR_JOB_ACTIVE,
        ERROR_REQUEST_CONFLICT,
        ERROR_SAFETY_REJECTED,
        ERROR_SERVICE_SHUTTING_DOWN,
    }
)
_ACTIONS_REQUIRED = frozenset(
    {"refresh_status", "restart_service", "retry", "wait_for_job"}
)


@dataclass(slots=True)
class _ReplayEntry:
    fingerprint: str
    ready: threading.Event
    response: dict[str, Any] | None = None


def _bounded_error(exc: BaseException) -> str:
    text = " ".join(str(exc).split())
    if not text:
        text = type(exc).__name__
    return text[:_MAX_ERROR_CHARACTERS]


def _request_fingerprint(request: Mapping[str, Any]) -> str:
    try:
        encoded = json.dumps(
            dict(request),
            allow_nan=False,
            ensure_ascii=False,
            separators=(",", ":"),
            sort_keys=True,
        ).encode("utf-8")
    except (TypeError, ValueError, RecursionError) as exc:
        raise PiJobProtocolError("Request is not canonical strict JSON") from exc
    return hashlib.sha256(encoded).hexdigest()


def _number(
    value: object,
    label: str,
    *,
    positive: bool = False,
    maximum: float | None = None,
) -> float:
    if type(value) not in {int, float}:
        raise PiJobProtocolError(f"{label} must be a finite number")
    result = float(value)
    if (
        not math.isfinite(result)
        or (positive and result <= 0.0)
        or (maximum is not None and result > maximum)
    ):
        raise PiJobProtocolError(f"{label} must be a finite number")
    return result


def _exact_bool(value: object, label: str) -> bool:
    if type(value) is not bool:
        raise PiJobProtocolError(f"{label} must be a JSON boolean")
    return value


class PiMachineServer:
    """Authenticated concurrent E3MACHINE/2 server for one PiJobService."""

    def __init__(
        self,
        service: PiJobService,
        *,
        host: str,
        port: int,
        token: str,
    ) -> None:
        if not isinstance(service, PiJobService):
            raise TypeError("service must be a PiJobService")
        if type(host) is not str or not host:
            raise ValueError("host must be a non-empty string")
        if type(port) is not int or not 0 <= port <= 65535:
            raise ValueError("port must be an integer from 0 through 65535")
        self.service = service
        self.host = host
        self.port = port
        self.token = token
        self._stop = threading.Event()
        self._probe_connection = threading.local()
        self._listener: socket.socket | None = None
        self._bound_port: int | None = None
        self._slots = threading.BoundedSemaphore(_MAX_CLIENTS)
        self._priority_slots = threading.BoundedSemaphore(_PRIORITY_RESERVE_CLIENTS)
        self._threads_lock = threading.Lock()
        self._threads: set[threading.Thread] = set()
        self._connections: set[socket.socket] = set()
        self._monitor_lock = threading.Lock()
        self._monitoring_requests_in_flight = 0
        self._replay_lock = threading.Lock()
        self._replay: OrderedDict[str, _ReplayEntry] = OrderedDict()
        self._lease_ids: OrderedDict[str, None] = OrderedDict()
        self._control_lock = threading.Lock()
        self._control_clock = time.monotonic
        self._control_owner: str | None = None
        self._control_deadline: float | None = None
        self._control_inflight = 0
        self._control_confirmed = False
        self._control_release_pending = False
        self._control_revision = 0
        self._build = {
            "version": application_version(),
            "revision": build_revision(),
        }

    @property
    def bound_port(self) -> int:
        if self._bound_port is None:
            raise RuntimeError("Pi machine server is not listening")
        return self._bound_port

    def stop(self) -> None:
        """Stop accepting network clients without stopping a Pi-owned job."""

        self.service.begin_shutdown()
        self._stop.set()
        listener = self._listener
        if listener is not None:
            try:
                listener.close()
            except OSError:
                pass
        with self._threads_lock:
            connections = tuple(self._connections)
        for conn in connections:
            try:
                conn.shutdown(socket.SHUT_RDWR)
            except OSError:
                pass
            try:
                conn.close()
            except OSError:
                pass

    def _monitor_count(self) -> int:
        with self._monitor_lock:
            return self._monitoring_requests_in_flight

    def _status(self) -> dict[str, Any]:
        status = self.service.status()
        status["monitoring_requests_in_flight"] = self._monitor_count()
        status.update(self._control_metadata())
        return status

    def _snapshot(self) -> dict[str, Any]:
        snapshot = self.service.monitor_snapshot()
        status = dict(snapshot["status"])
        status["monitoring_requests_in_flight"] = self._monitor_count()
        status.update(self._control_metadata())
        snapshot["status"] = status
        return snapshot

    def _response_metadata(self) -> dict[str, Any]:
        return {
            "protocol_version": PROTOCOL_VERSION,
            "build": dict(self._build),
            **self.service.response_metadata(),
            **self._control_metadata(),
        }

    def _clear_control_owner_locked(self) -> None:
        self._control_owner = None
        self._control_deadline = None
        self._control_confirmed = False
        self._control_release_pending = False
        self._control_revision += 1

    def _expire_control_owner_locked(self) -> None:
        # Operator ownership never controls Pi-owned execution. Expiry changes
        # bookkeeping only, and admitted work pins its owner until it unwinds.
        if (self._control_owner is not None and not self._control_inflight
                and self._control_deadline is not None
                and self._control_clock() >= self._control_deadline):
            self._clear_control_owner_locked()

    def _control_metadata(self) -> dict[str, Any]:
        with self._control_lock:
            self._expire_control_owner_locked()
            return {
                "control_owner_client_id": self._control_owner,
                "control_owner_leased": self._control_deadline is not None,
                "control_owner_revision": self._control_revision,
                "control_owner_lease_seconds": _CONTROL_LEASE_SECONDS,
            }

    @staticmethod
    def _control_in_use(*, unclaimed: bool = False) -> PiJobServiceError:
        return PiJobServiceError(
            "Connect this E3 app before controlling the Pi."
            if unclaimed else
            "Another E3 app retains control of this Pi. Disconnect that app first; "
            "this app can still monitor and use STOP.",
            code=ERROR_CONTROLLER_IN_USE,
            retryable=False,
        )

    def _renew_control_owner(self, client_id: str | None) -> None:
        with self._control_lock:
            self._expire_control_owner_locked()
            if (client_id is not None and self._control_owner == client_id
                    and self._control_deadline is not None
                    and not self._control_release_pending):
                self._control_deadline = self._control_clock() + _CONTROL_LEASE_SECONDS

    def _require_control_revision_locked(self, expected_revision: int) -> None:
        if self._control_revision != expected_revision:
            raise PiJobServiceError(
                "Pi control ownership changed before this app's cleanup could run",
                code=ERROR_CONTROLLER_STALE_SESSION,
                retryable=False,
                action_required="refresh_status",
            )

    def _release_control_owner(self, client_id: str, expected_revision: int) -> bool:
        with self._control_lock:
            self._expire_control_owner_locked()
            if self._control_owner != client_id:
                raise self._control_in_use(unclaimed=self._control_owner is None)
            self._require_control_revision_locked(expected_revision)
            if self._control_inflight:
                self._control_release_pending = True
                return False
            self._clear_control_owner_locked()
            return True

    @contextmanager
    def _control_operation(
        self, client_id: str, action: str, leased: bool,
        *, expected_revision: int | None = None,
    ):
        with self._control_lock:
            self._expire_control_owner_locked()
            existing_owner = self._control_owner is not None
            if self._control_owner is None:
                if action not in _CONTROL_CLAIM_ACTIONS:
                    raise self._control_in_use(unclaimed=True)
                self._control_owner = client_id
                self._control_confirmed = False
                self._control_revision += 1
                self._control_deadline = (
                    self._control_clock() + _CONTROL_LEASE_SECONDS if leased else None
                )
            if self._control_owner != client_id or self._control_release_pending:
                raise self._control_in_use()
            if expected_revision is not None:
                self._require_control_revision_locked(expected_revision)
            if existing_owner and action in {
                ACTION_MACHINE_CONNECT, ACTION_MACHINE_REPLACE_CONNECTION,
            }:
                # Each admitted connection request establishes a fresh claim
                # incarnation, even when the serial connection is already ready.
                # A delayed release from before this request cannot clear it.
                # RPC replay returns its stored response without re-admission.
                self._control_revision += 1
            self._control_inflight += 1
        succeeded = False
        try:
            yield
            succeeded = True
        finally:
            with self._control_lock:
                self._control_inflight -= 1
                if succeeded:
                    self._control_confirmed = True
                    if action == ACTION_MACHINE_DISCONNECT:
                        self._control_release_pending = True
                    elif self._control_deadline is not None:
                        self._control_deadline = self._control_clock() + _CONTROL_LEASE_SECONDS
                if not self._control_inflight and (
                    self._control_release_pending or not self._control_confirmed
                ):
                    self._clear_control_owner_locked()

    @staticmethod
    def _request_id_for_error(request: Mapping[str, Any]) -> str | None:
        raw = request.get("request_id")
        if type(raw) is str and len(raw) <= 64:
            return raw
        return None

    def _error_response(
        self,
        request_id: str | None,
        exc: BaseException,
    ) -> dict[str, Any]:
        code = getattr(exc, "code", None)
        retryable = getattr(exc, "retryable", False)
        action_required = getattr(exc, "action_required", None)
        if type(code) is not str or code not in _ERROR_CODES:
            if isinstance(exc, PiJobProtocolError):
                code = ERROR_INVALID_REQUEST
            elif isinstance(exc, SafetyError):
                code = ERROR_SAFETY_REJECTED
            elif isinstance(exc, MachineError):
                code = ERROR_CONTROLLER_REJECTED
            else:
                code = ERROR_INTERNAL
        return {
            "ok": False,
            "request_id": request_id,
            "error": _bounded_error(exc),
            "error_code": code,
            "retryable": retryable is True,
            "action_required": (
                action_required
                if type(action_required) is str
                and action_required in _ACTIONS_REQUIRED
                else None
            ),
            **({"diagnostic": exc.diagnostic} if isinstance(exc, ProbePinDiagnosticError) else {}),
            **self._response_metadata(),
        }

    @staticmethod
    def _validate_schema(request: Mapping[str, Any], action: str) -> None:
        schema = SERVER_ACTION_SCHEMAS.get(action)
        if schema is None:
            raise PiJobProtocolError(f"Unsupported E3 machine action: {action}")
        required = set(schema["required"])
        optional = set(schema["optional"])
        allowed = {
            "action",
            "request_id",
            "client_id",
            "expected_boot_id",
            "expected_session_generation",
        } | required | optional
        missing = required - set(request)
        if missing:
            raise PiJobProtocolError(
                f"{action} is missing required fields: {', '.join(sorted(missing))}"
            )
        unexpected = set(request) - allowed
        if unexpected:
            raise PiJobProtocolError(
                f"{action} contains unsupported fields: {', '.join(sorted(unexpected))}"
            )

    @staticmethod
    def _request_context(
        request: Mapping[str, Any],
    ) -> tuple[str | None, str | None, int | None]:
        raw_client_id = request.get("client_id")
        client_id = (
            None if raw_client_id is None else validate_client_id(raw_client_id)
        )
        raw_boot_id = request.get("expected_boot_id")
        expected_boot_id = (
            None if raw_boot_id is None else validate_boot_id(raw_boot_id)
        )
        raw_generation = request.get("expected_session_generation")
        expected = (
            None
            if raw_generation is None
            else validate_session_generation(raw_generation)
        )
        return client_id, expected_boot_id, expected

    @staticmethod
    def _binding(request: Mapping[str, Any]) -> dict[str, Any]:
        return {
            "program_digest": validate_sha256(
                request.get("program_digest"),
                label="program_digest",
            ),
            "requires_laser_authorization": _exact_bool(
                request.get("requires_laser_authorization"),
                "requires_laser_authorization",
            ),
            "requires_motion": _exact_bool(
                request.get("requires_motion"),
                "requires_motion",
            ),
            "guarded_output_polygon_mm": validate_guarded_output_polygon(
                request.get("guarded_output_polygon_mm")
            ),
            "policy_digest": validate_sha256(
                request.get("execution_policy_digest"),
                label="execution_policy_digest",
            ),
            "policy_diagnostic": request.get("execution_policy_diagnostic"),
        }

    def _validate_context(
        self, request: Mapping[str, Any], action: str,
    ) -> tuple[str | None, str | None, int | None]:
        self._validate_schema(request, action)
        client_id, expected_boot_id, expected_generation = self._request_context(
            request
        )
        if action in _SESSION_MUTATING_ACTIONS:
            if (
                client_id is None
                or expected_boot_id is None
                or expected_generation is None
            ):
                raise PiJobProtocolError(
                    "Controller mutation requires client/session context"
                )
            if "control_lease" in request:
                _exact_bool(request["control_lease"], "control_lease")
            if action == ACTION_MACHINE_DISCONNECT and "expected_control_owner_revision" in request:
                validate_session_generation(
                    request["expected_control_owner_revision"],
                    label="expected_control_owner_revision",
                )
        elif action == ACTION_MACHINE_CONTROL_RELEASE:
            if client_id is None or expected_boot_id is None or expected_generation is not None:
                raise PiJobProtocolError("Control release requires client, Pi boot and control revision without session expectations")
            validate_session_generation(
                request.get("expected_control_owner_revision"),
                label="expected_control_owner_revision",
            )
        elif action == ACTION_MACHINE_STATUS:
            if expected_generation is not None or expected_boot_id is not None:
                raise PiJobProtocolError("Machine status accepts client identity without session expectations")
        elif (
            client_id is not None
            or expected_generation is not None
            or expected_boot_id is not None
        ):
            raise PiJobProtocolError(
                "Controller-session expectations are not valid for this action"
            )
        if expected_boot_id is not None and expected_boot_id != self.service.boot_id:
            raise PiJobServiceError(
                "Pi process restarted before the request could run",
                code=ERROR_CONTROLLER_STALE_SESSION,
                retryable=True,
                action_required="refresh_status",
            )
        return client_id, expected_boot_id, expected_generation

    def _dispatch(self, request: Mapping[str, Any], action: str) -> dict[str, Any]:
        client_id, _boot_id, _generation = self._validate_context(request, action)
        if action == ACTION_MACHINE_CONTROL_RELEASE:
            assert client_id is not None
            return {"released": self._release_control_owner(
                client_id, request["expected_control_owner_revision"],
            )}
        if action in _SESSION_MUTATING_ACTIONS:
            assert client_id is not None
            with self._control_operation(
                client_id, action, request.get("control_lease") is True,
                expected_revision=request.get("expected_control_owner_revision"),
            ):
                return self._dispatch_action(request, action)
        if action == ACTION_MACHINE_STATUS:
            # Renew only an already-owned successful status observation. The
            # request cannot acquire or revive an expired control lease.
            body = self._dispatch_action(request, action)
            self._renew_control_owner(client_id)
            body["status"].update(self._control_metadata())
            return body
        return self._dispatch_action(request, action)

    def _dispatch_action(self, request: Mapping[str, Any], action: str) -> dict[str, Any]:
        _client_id, _boot_id, expected_generation = self._request_context(request)
        if action not in _SHUTDOWN_ALLOWED_ACTIONS:
            self.service.require_accepting_requests(action)
        if action == ACTION_SERVICE_CAPABILITIES:
            return {
                "protocol_version": PROTOCOL_VERSION,
                "capabilities": list(SERVER_CAPABILITIES),
                "actions": copy.deepcopy(SERVER_ACTION_SCHEMAS),
                "boot_id": self.service.boot_id,
                "build": dict(self._build),
                "execution_owner": EXECUTION_OWNER,
            }
        if action == ACTION_MACHINE_STATUS:
            return self._snapshot()
        if action == ACTION_MACHINE_CONNECT:
            self.service.connect(
                expected_session_generation=expected_generation,
            )
            return {"status": self._status()}
        if action == ACTION_MACHINE_REPLACE_CONNECTION:
            self.service.replace_connection(
                expected_session_generation=expected_generation,
            )
            return {"status": self._status()}
        if action == ACTION_MACHINE_DISCONNECT:
            self.service.disconnect(
                expected_session_generation=expected_generation,
            )
            return {"status": self._status()}
        if action == ACTION_MACHINE_PREPARE_PHOTO_POSITION:
            capture_home = _exact_bool(
                request.get("capture_home_position", False),
                "capture_home_position",
            )
            return {
                "result": self.service.prepare_photo_position(
                    capture_home_position=capture_home,
                    expected_session_generation=expected_generation,
                )
            }
        if action == ACTION_MACHINE_PREPARE_JOB_START:
            return {
                "result": self.service.prepare_job_start(
                    expected_session_generation=expected_generation,
                )
            }
        if action == ACTION_MACHINE_FOCUS:
            return {"result": self.service.focus_control(
                request.get("control"), confirmed=_exact_bool(request.get("confirmed"), "confirmed"),
                value=request.get("value"), clearance_z_mm=_number(request.get("clearance_z_mm"), "clearance_z_mm"),
                gap_mm=_number(request.get("gap_mm"), "gap_mm"),
                measurement_id=request.get("measurement_id"), preview_id=request.get("preview_id"),
                expected_session_generation=expected_generation,
                connection_alive=getattr(self._probe_connection, "alive", None),
            )}
        if action == ACTION_MACHINE_MAINBOARD:
            return {"result": self.service.mainboard_control(
                request.get("control"), request.get("value"),
                confirmed=_exact_bool(request.get("confirmed"), "confirmed"),
                expected_session_generation=expected_generation,
                connection_alive=getattr(self._probe_connection, "alive", None),
            )}
        if action == ACTION_MACHINE_PROBE_PIN:
            return {"result": self.service.probe_pin(
                request.get("pin_action"),
                confirmed=_exact_bool(request.get("confirmed"), "confirmed"),
                expected_session_generation=expected_generation,
                connection_alive=getattr(self._probe_connection, "alive", None),
            )}
        if action == ACTION_MACHINE_PROBE_Z:
            return {"result": self.service.probe_z(
                request.get("operation"),
                confirmed=_exact_bool(request.get("confirmed"), "confirmed"),
                clearance_z_mm=_number(request.get("clearance_z_mm"), "clearance_z_mm"),
                support_height_mm=_number(request.get("support_height_mm"), "support_height_mm"),
                expected_session_generation=expected_generation,
                connection_alive=getattr(self._probe_connection, "alive", None),
            )}
        if action == ACTION_MACHINE_JOG:
            return {
                "result": self.service.jog(
                    _number(request.get("dx_mm"), "dx_mm"),
                    _number(request.get("dy_mm"), "dy_mm"),
                    _number(
                        request.get("feed_mm_min"),
                        "feed_mm_min",
                        positive=True,
                    ),
                    full_control=_exact_bool(request.get("full_control", False), "full_control"),
                    expected_session_generation=expected_generation,
                )
            }
        if action == ACTION_MACHINE_COMMAND:
            line = request.get("line")
            if type(line) is not str:
                raise PiJobProtocolError("line must be a string")
            timeout_raw = request.get("timeout")
            timeout = (
                None
                if timeout_raw is None
                else _number(
                    timeout_raw,
                    "timeout",
                    positive=True,
                    maximum=_MAX_COMMAND_TIMEOUT_SECONDS,
                )
            )
            return {
                "responses": self.service.manual_command(
                    line,
                    timeout,
                    expected_session_generation=expected_generation,
                )
            }
        if action == ACTION_MACHINE_REALTIME_POSITION:
            return {
                "position": self.service.realtime_position(
                    _number(
                        request.get("timeout", 1.5),
                        "timeout",
                        positive=True,
                        maximum=_MAX_REALTIME_TIMEOUT_SECONDS,
                    ),
                    expected_session_generation=expected_generation,
                )
            }
        if action == ACTION_JOB_BEGIN:
            job = self.service.begin_upload(
                validate_job_id(request.get("job_id")),
                validate_job_name(request.get("name")),
                validate_job_size(request.get("expected_size")),
                validate_sha256(
                    request.get("expected_sha256"),
                    label="expected_sha256",
                ),
                validate_guarded_output_polygon(
                    request.get("guarded_output_polygon_mm")
                ),
            )
            return {"job": job}
        if action in {ACTION_JOB_CHUNK, ACTION_JOB_CHUNK_COMPRESSED}:
            job = self.service.append_upload_chunk(
                validate_job_id(request.get("job_id")),
                validate_upload_offset(request.get("offset")),
                (decode_compressed_upload_chunk if action == ACTION_JOB_CHUNK_COMPRESSED
                 else decode_upload_chunk)(request.get("data_b64")),
            )
            return {"job": job}
        if action == ACTION_JOB_FINALIZE:
            job = self.service.finalize_upload(
                validate_job_id(request.get("job_id")),
                **self._binding(request),
            )
            return {
                "job": job,
                "ready": True,
                "verification_seconds": job.get("verification_seconds"),
            }
        if action == ACTION_JOB_START:
            phrase = request.get("authorization_phrase")
            if phrase is not None and (type(phrase) is not str or len(phrase) > 128):
                raise PiJobProtocolError(
                    "authorization_phrase must be bounded text when provided"
                )
            response = self.service.start(
                validate_job_id(request.get("job_id")),
                authorization_phrase=phrase,
                expected_session_generation=expected_generation,
                **self._binding(request),
            )
            job = response.get("job")
            response["start_latency_seconds"] = (
                job.get("start_latency_seconds") if isinstance(job, dict) else None
            )
            return response
        if action == ACTION_JOB_STATUS:
            return {"job": self.service.get(validate_job_id(request.get("job_id")))}
        if action == ACTION_JOB_ACTIVE:
            active = self.service.active()
            if active is not None:
                LOGGER.debug(
                    "Authenticated monitor observed active Pi job %s",
                    str(active.get("job_id", "unknown"))[:8],
                )
            return {"job": active}
        if action == ACTION_JOB_RESULT:
            return {
                "job": self.service.result(validate_job_id(request.get("job_id")))
            }
        if action == ACTION_JOB_LATEST:
            return {"job": self.service.latest_result()}
        if action == ACTION_JOB_CANCEL:
            return {"status": self.service.cancel(
                validate_job_id(request.get("job_id")),
                expected_run_id=validate_session_generation(request.get("expected_run_id"), label="expected_run_id"),
                expected_pause_revision=validate_session_generation(request.get("expected_pause_revision"), label="expected_pause_revision"),
                finish_buffered=request.get("finish_buffered"),
                expected_session_generation=request.get("expected_session_generation"),
            )}
        if action in {ACTION_JOB_PAUSE, ACTION_JOB_RESUME}:
            return {"status": self.service.pause(
                validate_job_id(request.get("job_id")),
                resume=action == ACTION_JOB_RESUME,
                expected_run_id=validate_session_generation(request.get("expected_run_id"), label="expected_run_id"),
                expected_pause_revision=validate_session_generation(request.get("expected_pause_revision"), label="expected_pause_revision"),
                expected_session_generation=expected_generation,
            )}
        if action == ACTION_JOB_STOP:
            raw_job_id = request.get("job_id")
            requested_job_id = (
                None if raw_job_id is None else validate_job_id(raw_job_id)
            )
            emergency = _exact_bool(request.get("emergency", False), "emergency")
            retain_z = _exact_bool(request.get("retain_z", False), "retain_z")
            return {
                "job": self.service.stop(
                    emergency=emergency,
                    requested_job_id=requested_job_id,
                    **({"retain_z": True} if retain_z else {}),
                )
            }
        if action == ACTION_JOB_DELETE:
            return {"job": self.service.delete(validate_job_id(request.get("job_id")))}
        if action in {ACTION_MACHINE_STEPPER_HOLD, ACTION_MACHINE_STEPPER_HOLD_RELEASE}:
            raise PiJobProtocolError(
                "Stepper-hold messages require their dedicated same-channel session"
            )
        raise PiJobProtocolError(f"Unsupported E3 machine action: {action}")

    def _dispatch_monitored(
        self,
        request: Mapping[str, Any],
        action: str,
    ) -> dict[str, Any]:
        monitoring = action in _MONITOR_ACTIONS
        if monitoring:
            with self._monitor_lock:
                self._monitoring_requests_in_flight += 1
        try:
            return self._dispatch(request, action)
        finally:
            if monitoring:
                with self._monitor_lock:
                    self._monitoring_requests_in_flight -= 1

    def _trim_replay_locked(self) -> None:
        while len(self._replay) > _MAX_REPLAY_ENTRIES:
            removable = next(
                (
                    request_id
                    for request_id, entry in self._replay.items()
                    if entry.ready.is_set()
                ),
                None,
            )
            if removable is None:
                break
            del self._replay[removable]

    def _replayable_response(
        self,
        request: Mapping[str, Any],
        *,
        replay_wait_timeout: float = _REQUEST_TIMEOUT_SECONDS,
    ) -> dict[str, Any]:
        request_id = validate_request_id(request.get("request_id"))
        action = request.get("action")
        if type(action) is not str:
            raise PiJobProtocolError("E3 machine request is missing an action")
        fingerprint = _request_fingerprint(request)
        with self._replay_lock:
            entry = self._replay.get(request_id)
            if entry is None:
                entry = _ReplayEntry(fingerprint, threading.Event())
                self._replay[request_id] = entry
                owner = True
            else:
                self._replay.move_to_end(request_id)
                owner = False
                if entry.fingerprint != fingerprint:
                    raise PiJobServiceError(
                        "request_id was already used for a different request",
                        code=ERROR_REQUEST_CONFLICT,
                    )
        if not owner:
            if not entry.ready.wait(replay_wait_timeout):
                raise PiJobServiceError(
                    "Original request is still in progress",
                    code=ERROR_CONTROLLER_BUSY,
                    retryable=True,
                    action_required="retry",
                )
            assert entry.response is not None
            return copy.deepcopy(entry.response)
        try:
            try:
                body = self._dispatch_monitored(request, action)
                if action == ACTION_MACHINE_STATUS:
                    status = body["status"]
                    metadata = {
                        "protocol_version": PROTOCOL_VERSION,
                        "boot_id": self.service.boot_id,
                        "build": dict(self._build),
                        "state_revision": status["state_revision"],
                        "controller_session_generation": status["controller_session_generation"],
                        "controller_state": status["controller_state"],
                        **{key: value for key, value in status.items()
                           if key.startswith("control_owner_")},
                    }
                else:
                    metadata = self._response_metadata()
                    if isinstance(body.get("status"), dict):
                        body["status"].update({key: value for key, value in metadata.items()
                                               if key.startswith("control_owner_")})
                response = {
                    "ok": True,
                    "request_id": request_id,
                    **body,
                    **metadata,
                }
            except Exception as exc:
                response = self._error_response(request_id, exc)
            entry.response = copy.deepcopy(response)
            return response
        finally:
            entry.ready.set()
            with self._replay_lock:
                self._trim_replay_locked()

    def _claim_lease_request(self, request_id: str) -> None:
        with self._replay_lock:
            if request_id in self._lease_ids or request_id in self._replay:
                raise PiJobProtocolError(
                    "machine.stepper_hold requests cannot be replayed"
                )
            self._lease_ids[request_id] = None
            self._lease_ids.move_to_end(request_id)
            while len(self._lease_ids) > _MAX_REPLAY_ENTRIES:
                self._lease_ids.popitem(last=False)

    def _stepper_hold_session(
        self,
        conn: socket.socket,
        channel: AuthenticatedChannel,
        request: Mapping[str, Any],
    ) -> None:
        error_request_id = self._request_id_for_error(request)
        try:
            request_id = validate_request_id(request.get("request_id"))
            error_request_id = request_id
            client_id, _expected_boot_id, expected_generation = self._validate_context(
                request, ACTION_MACHINE_STEPPER_HOLD,
            )
            assert client_id is not None
            self.service.require_accepting_requests(ACTION_MACHINE_STEPPER_HOLD)
            self._claim_lease_request(request_id)
            lease_id = str(uuid.uuid4())
            release_request_id: str | None = None
            with self._control_operation(
                client_id, ACTION_MACHINE_STEPPER_HOLD, request.get("control_lease") is True,
            ), self.service.temporary_stepper_hold(
                expected_session_generation=expected_generation,
            ):
                channel.send_json(
                    {
                        "ok": True,
                        "request_id": request_id,
                        "state": "held",
                        "lease_id": lease_id,
                        **self._response_metadata(),
                    }
                )
                conn.settimeout(_STEPPER_HOLD_LEASE_SECONDS)
                release = channel.receive_json()
                error_request_id = self._request_id_for_error(release)
                release_request_id = validate_request_id(release.get("request_id"))
                error_request_id = release_request_id
                self._claim_lease_request(release_request_id)
                if release.get("action") != ACTION_MACHINE_STEPPER_HOLD_RELEASE:
                    raise PiJobProtocolError(
                        "Held channel requires machine.stepper_hold.release"
                    )
                self._validate_schema(release, ACTION_MACHINE_STEPPER_HOLD_RELEASE)
                if release.get("lease_id") != lease_id:
                    raise PiJobProtocolError("Stepper-hold lease_id does not match")
            channel.send_json(
                {
                    "ok": True,
                    "request_id": release_request_id,
                    "state": "released",
                    "lease_id": lease_id,
                    **self._response_metadata(),
                }
            )
        except Exception as exc:
            try:
                channel.send_json(self._error_response(error_request_id, exc))
            except Exception:
                pass

    def _handle(self, conn: socket.socket, address: tuple[object, ...]) -> None:
        started = time.monotonic()
        stage = "admission"
        acquired = self._slots.acquire(blocking=False)
        priority_acquired = False
        if not acquired:
            priority_acquired = self._priority_slots.acquire(blocking=False)
        authenticated = False
        request: Mapping[str, Any] = {}
        current = threading.current_thread()
        with self._threads_lock:
            self._connections.add(conn)
        with conn:
            try:
                if not acquired and not priority_acquired:
                    return
                conn.settimeout(
                    _HANDSHAKE_TIMEOUT_SECONDS
                    if acquired
                    else _PRIORITY_HANDSHAKE_TIMEOUT_SECONDS
                )
                stage = "authentication"
                channel = authenticate_server(conn, self.token)
                authenticated = True
                conn.settimeout(
                    _REQUEST_TIMEOUT_SECONDS
                    if acquired
                    else _PRIORITY_HANDSHAKE_TIMEOUT_SECONDS
                )
                stage = "request_read"
                request = channel.receive_json()
                action = request.get("action")
                if priority_acquired and action != ACTION_JOB_STOP:
                    channel.send_json(
                        self._error_response(
                            self._request_id_for_error(request),
                            PiJobServiceError(
                                "Server is busy; reserved admission accepts only STOP",
                                code=ERROR_CONTROLLER_BUSY,
                                retryable=True,
                                action_required="retry",
                            ),
                        )
                    )
                    return
                if request.get("action") == ACTION_MACHINE_STEPPER_HOLD:
                    stage = "stepper_hold"
                    self._stepper_hold_session(conn, channel, request)
                    return
                stage = "dispatch"
                def connection_alive() -> bool:
                    try:
                        readable, _, _ = select.select([conn], [], [], 0)
                        return not readable or conn.recv(1, socket.MSG_PEEK) != b""
                    except OSError:
                        return False

                self._probe_connection.alive = connection_alive
                try:
                    response = self._replayable_response(
                        request,
                        replay_wait_timeout=(
                            _PRIORITY_HANDSHAKE_TIMEOUT_SECONDS
                            if priority_acquired
                            else _REQUEST_TIMEOUT_SECONDS
                        ),
                    )
                except Exception as exc:
                    response = self._error_response(
                        self._request_id_for_error(request),
                        exc,
                    )
                stage = "response_write"
                channel.send_json(response)
                request_id = self._request_id_for_error(request)
                client_id = request.get("client_id")
                LOGGER.info(
                    "Pi RPC completed action=%s request=%s client=%s ok=%s peer=%s",
                    action if type(action) is str else "invalid",
                    "none" if request_id is None else request_id[:8],
                    client_id[:8] if type(client_id) is str else "legacy",
                    response.get("ok") is True,
                    str(address[0])[:96] if address else "unknown",
                )
            except Exception as exc:
                action = request.get("action")
                request_id = self._request_id_for_error(request)
                LOGGER.warning(
                    "E3 machine client session ended (%s) peer=%s stage=%s "
                    "action=%s request=%s authenticated=%s elapsed_seconds=%.3f detail=%s",
                    type(exc).__name__,
                    str(address[0])[:96] if address else "unknown",
                    stage,
                    action if type(action) is str and action in SERVER_ACTION_SCHEMAS else "unknown",
                    "none" if request_id is None else request_id[:8],
                    authenticated,
                    time.monotonic() - started,
                    _bounded_error(exc),
                )
            finally:
                if authenticated:
                    LOGGER.debug(
                        "Authenticated machine client detached; Pi execution continues independently"
                    )
                if acquired:
                    self._slots.release()
                if priority_acquired:
                    self._priority_slots.release()
                with self._threads_lock:
                    self._threads.discard(current)
                    self._connections.discard(conn)

    def serve_forever(self) -> None:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as listener:
            listener.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            listener.bind((self.host, self.port))
            listener.listen(_MAX_CLIENTS)
            listener.settimeout(0.25)
            self._listener = listener
            self._bound_port = int(listener.getsockname()[1])
            while not self._stop.is_set():
                try:
                    conn, address = listener.accept()
                except TimeoutError:
                    continue
                except OSError:
                    if self._stop.is_set():
                        break
                    raise
                worker = threading.Thread(
                    target=self._handle,
                    args=(conn, address),
                    name="e3-pi-machine-client",
                    daemon=True,
                )
                with self._threads_lock:
                    self._threads.add(worker)
                try:
                    worker.start()
                except Exception:
                    with self._threads_lock:
                        self._threads.discard(worker)
                    conn.close()
                    raise
            self._listener = None
        with self._threads_lock:
            workers = tuple(self._threads)
        join_deadline = time.monotonic() + _SHUTDOWN_JOIN_SECONDS
        for worker in workers:
            remaining = join_deadline - time.monotonic()
            if remaining <= 0.0:
                break
            worker.join(timeout=remaining)


__all__ = [
    "ACTION_JOB_ACTIVE",
    "ACTION_JOB_BEGIN",
    "ACTION_JOB_CHUNK",
    "ACTION_JOB_DELETE",
    "ACTION_JOB_FINALIZE",
    "ACTION_JOB_LATEST",
    "ACTION_JOB_RESULT",
    "ACTION_JOB_START",
    "ACTION_JOB_STATUS",
    "ACTION_JOB_STOP",
    "ACTION_MACHINE_COMMAND",
    "ACTION_MACHINE_CONNECT",
    "ACTION_MACHINE_DISCONNECT",
    "ACTION_MACHINE_CONTROL_RELEASE",
    "ACTION_MACHINE_JOG",
    "ACTION_MACHINE_PROBE_PIN",
    "ACTION_MACHINE_PROBE_Z",
    "ACTION_MACHINE_PREPARE_JOB_START",
    "ACTION_MACHINE_PREPARE_PHOTO_POSITION",
    "ACTION_MACHINE_REALTIME_POSITION",
    "ACTION_MACHINE_REPLACE_CONNECTION",
    "ACTION_MACHINE_STATUS",
    "ACTION_MACHINE_STEPPER_HOLD",
    "ACTION_MACHINE_STEPPER_HOLD_RELEASE",
    "ACTION_SERVICE_CAPABILITIES",
    "MACHINE_ACTIONS",
    "PiMachineServer",
    "SERVER_ACTION_SCHEMAS",
    "SERVER_CAPABILITIES",
]
