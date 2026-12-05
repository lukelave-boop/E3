from __future__ import annotations

import copy
import hashlib
import hmac
import json
import logging
import math
import threading
import time
import uuid
from collections.abc import Iterator, Mapping
from contextlib import contextmanager
from dataclasses import dataclass, field
from typing import Any

from ..air_assist import AirAssistCommands, AirAssistTarget
from ..errors import MachineError, SafetyError
from .pi_job_protocol import (
    ERROR_CONTROLLER_BUSY,
    ERROR_CONTROLLER_REJECTED,
    ERROR_CONTROLLER_STALE_SESSION,
    ERROR_JOB_ACTIVE,
    ERROR_SAFETY_REJECTED,
    ERROR_SERVICE_SHUTTING_DOWN,
    validate_guarded_output_polygon,
    validate_session_generation,
)
from .pi_job_store import JobValidation, PiJobStore
from .service import MachineService, ValidatedProgram

LOGGER = logging.getLogger(__name__)

EXECUTION_OWNER = "pi"
EXECUTION_POLICY_SCHEMA = "e3-pi-execution-policy-v1"
EXECUTION_POLICY_DIAGNOSTIC_SCHEMA = "e3-pi-execution-policy-diagnostic-v1"
EXECUTION_POLICY_FIELD_LABELS = (
    "machine.backend",
    "machine.protocol",
    "machine.allow_motion",
    "process.hardware_enabled",
    "process.laser_lockout",
    "machine.home_before_photo",
    "machine.home_and_release_after_powered_job",
    "machine.work_area.x_min",
    "machine.work_area.x_max",
    "machine.work_area.y_min",
    "machine.work_area.y_max",
    "laser.boundary_margin_mm",
    "laser.spot_offset_x_mm",
    "laser.spot_offset_y_mm",
    "laser.power_max",
    "machine.max_travel_feed_mm_min",
    "machine.max_work_feed_mm_min",
    "laser.travel_feed_mm_min",
    "laser.arm_timeout_seconds",
    "machine.photo_x",
    "machine.photo_y",
    "machine.photo_z",
    "laser.configured_guarded_output_polygon",
    "job.guarded_output_polygon",
    "air_assist.mapping",
    "machine.raster_travel_envelope",
)
EXECUTION_POLICY_MISMATCH_ERROR = (
    "Execution policy does not match Pi-local safety settings"
)

_ACTIVE_STATES = frozenset({"starting", "running", "stopping"})
_TERMINAL_STATES = frozenset({"complete", "failed", "stopped", "interrupted"})
_STARTED_STATES = _ACTIVE_STATES | _TERMINAL_STATES
_EXECUTION_POLICY_DIAGNOSTIC_KEYS = frozenset({"schema", "profile"})
_MAX_EXECUTION_POLICY_DIAGNOSTIC_BYTES = 16 * 1024
_MAX_PUBLIC_ERROR_CHARS = 512
_LIFECYCLE_JOIN_TIMEOUT_SECONDS = 20.0
_WATCH_INTERVAL_SECONDS = 0.1

_PUBLIC_RECORD_FIELDS = frozenset(
    {
        "job_id",
        "revision",
        "name",
        "state",
        "expected_size",
        "expected_sha256",
        "received_size",
        "guarded_output_polygon_mm",
        "program_digest",
        "requires_laser_authorization",
        "requires_motion",
        "execution_policy_digest",
        "verification_seconds",
        "start_latency_seconds",
        "start_accepted_at",
        "ownership_accepted",
        "created_at",
        "prepared_at",
        "started_at",
        "finished_at",
        "updated_at",
        "completed_lines",
        "total_lines",
        "phase",
        "powered",
        "protocol",
        "error",
        "result",
        "program_retained",
    }
)


class PiJobServiceError(MachineError):
    """A high-level Pi-owned machine or job request was rejected."""

    def __init__(
        self,
        message: str,
        *,
        code: str = ERROR_CONTROLLER_REJECTED,
        retryable: bool = False,
        action_required: str | None = None,
    ) -> None:
        super().__init__(message)
        self.code = code
        self.retryable = retryable
        self.action_required = action_required


@dataclass(slots=True)
class _LifecycleFlight:
    expected_session_generation: int | None
    ready: threading.Event
    join_observed: threading.Event = field(default_factory=threading.Event)
    result: dict[str, Any] | None = None
    failure: tuple[str, str, bool, str | None] | None = None


def _canonical_execution_policy_bytes(safety_profile: object) -> bytes:
    try:
        return json.dumps(
            {
                "schema": EXECUTION_POLICY_SCHEMA,
                "safety_profile": safety_profile,
            },
            allow_nan=False,
            ensure_ascii=True,
            separators=(",", ":"),
            sort_keys=True,
        ).encode("ascii")
    except (TypeError, ValueError, RecursionError) as exc:
        raise SafetyError("Execution policy contains non-canonical values") from exc


def execution_policy_digest(program: ValidatedProgram) -> str:
    """Return a stable digest of the exact local preflight safety authority."""

    if type(program) is not ValidatedProgram or type(program.safety_profile) is not tuple:
        raise SafetyError("Execution policy requires an exact local preflight result")
    return hashlib.sha256(
        _canonical_execution_policy_bytes(program.safety_profile)
    ).hexdigest()


def execution_policy_diagnostic_profile(program: ValidatedProgram) -> dict[str, Any]:
    """Return the bounded authenticated diagnostic preimage for one policy digest."""

    if (
        type(program) is not ValidatedProgram
        or type(program.safety_profile) is not tuple
        or len(program.safety_profile) not in {len(EXECUTION_POLICY_FIELD_LABELS) - 1, len(EXECUTION_POLICY_FIELD_LABELS)}
    ):
        raise SafetyError(
            "Execution-policy diagnostics require the exact versioned safety profile"
        )
    encoded = _canonical_execution_policy_bytes(program.safety_profile)
    if len(encoded) > _MAX_EXECUTION_POLICY_DIAGNOSTIC_BYTES:
        raise SafetyError("Execution-policy diagnostic profile exceeds its size limit")
    # Round-trip through the same canonical representation so this helper emits
    # only JSON values, including lists rather than Python-only tuples.
    normalized = json.loads(encoded.decode("ascii"))["safety_profile"]
    diagnostic = {
        "schema": EXECUTION_POLICY_DIAGNOSTIC_SCHEMA,
        "profile": normalized,
    }
    diagnostic_bytes = json.dumps(
        diagnostic,
        allow_nan=False,
        ensure_ascii=True,
        separators=(",", ":"),
        sort_keys=True,
    ).encode("ascii")
    if len(diagnostic_bytes) > _MAX_EXECUTION_POLICY_DIAGNOSTIC_BYTES:
        raise SafetyError("Execution-policy diagnostic profile exceeds its size limit")
    return diagnostic


def _execution_policy_field_digest(value: object) -> bytes:
    encoded = json.dumps(
        value,
        allow_nan=False,
        ensure_ascii=True,
        separators=(",", ":"),
        sort_keys=True,
    ).encode("ascii")
    return hashlib.sha256(encoded).digest()


def execution_policy_mismatch_labels(
    left: tuple[Any, ...] | list[Any],
    right: tuple[Any, ...] | list[Any],
) -> tuple[str, ...]:
    """Compare policy fields while returning only the fixed manifest labels."""

    if type(left) not in {tuple, list} or type(right) not in {tuple, list}:
        return EXECUTION_POLICY_FIELD_LABELS
    if len(left) > len(EXECUTION_POLICY_FIELD_LABELS) or len(right) > len(
        EXECUTION_POLICY_FIELD_LABELS
    ):
        return EXECUTION_POLICY_FIELD_LABELS
    mismatches: list[str] = []
    for index, label in enumerate(EXECUTION_POLICY_FIELD_LABELS):
        if index >= len(left) and index >= len(right):
            continue
        if index >= len(left) or index >= len(right):
            mismatches.append(label)
            continue
        try:
            same = hmac.compare_digest(
                _execution_policy_field_digest(left[index]),
                _execution_policy_field_digest(right[index]),
            )
        except (TypeError, ValueError, RecursionError):
            same = False
        if not same:
            mismatches.append(label)
    return tuple(mismatches)


def canonical_program_bytes(program: ValidatedProgram) -> bytes:
    """Return the one byte representation accepted by the Pi job store."""

    if type(program) is not ValidatedProgram or type(program.lines) is not tuple:
        raise SafetyError("Canonical bytes require an exact local preflight result")
    if any(type(line) is not str for line in program.lines):
        raise SafetyError("Canonical program lines must be strings")
    return "\n".join(program.lines).encode("utf-8")


def _bounded_error(exc: BaseException) -> str:
    text = " ".join(str(exc).split())
    if not text:
        text = type(exc).__name__
    return text[:_MAX_PUBLIC_ERROR_CHARS]


def _record_value(record: Mapping[str, Any], key: str, default: Any = None) -> Any:
    return record[key] if key in record else default


def _public_record(record: Mapping[str, Any] | None) -> dict[str, Any] | None:
    if record is None:
        return None
    return {
        key: value
        for key, value in record.items()
        if key in _PUBLIC_RECORD_FIELDS
    }


def _normalize_polygon(
    raw: object,
) -> tuple[tuple[float, float], ...] | None:
    return validate_guarded_output_polygon(raw)


class PiJobService:
    """Own one Pi-local MachineService and its durable high-level job lifecycle."""

    def __init__(
        self,
        machine: MachineService,
        store: PiJobStore,
        *,
        boot_id: str | None = None,
        watch_interval_seconds: float = _WATCH_INTERVAL_SECONDS,
    ):
        if not isinstance(machine, MachineService):
            raise TypeError("machine must be a MachineService")
        if not isinstance(store, PiJobStore):
            raise TypeError("store must be a PiJobStore")
        if (
            type(watch_interval_seconds) not in {int, float}
            or not math.isfinite(float(watch_interval_seconds))
            or float(watch_interval_seconds) <= 0.0
        ):
            raise ValueError("watch_interval_seconds must be positive and finite")
        self.machine = machine
        self.store = store
        self.boot_id = str(uuid.uuid4()) if boot_id is None else str(boot_id)
        self._watch_interval = float(watch_interval_seconds)
        self._ordinary_lock = threading.RLock()
        self._admission_lock = threading.Lock()
        self._state_lock = threading.RLock()
        self._cache_lock = threading.Lock()
        self._stop_event = threading.Event()
        self._shutting_down = False
        self._watcher: threading.Thread | None = None
        self._active_job_id: str | None = None
        self._stop_requested_for: str | None = None
        self._active_physical_operation: str | None = None
        self._lifecycle_flight: _LifecycleFlight | None = None
        reconciled = self.store.reconcile_boot()
        interrupted = [
            record
            for record in reconciled
            if _record_value(record, "state") == "interrupted"
        ]
        if not interrupted:
            interrupted = [
                record
                for record in self.store.list_records()
                if _record_value(record, "state") == "interrupted"
            ]
        for record in interrupted:
            LOGGER.warning(
                "Pi job %s is interrupted after node restart; it will not resume",
                str(_record_value(record, "job_id", "unknown"))[:8],
            )
        active = self.store.active()
        if active is not None:
            # A store implementation must never return an active record after
            # reconciliation. Refuse to adopt or resume it if it does.
            job_id = str(_record_value(active, "job_id", ""))
            if job_id:
                self.store.update_state(
                    job_id,
                    "interrupted",
                    phase="interrupted",
                    error="Pi process restarted before job completion",
                    finished_at=time.time(),
                )
        self._latest_terminal_record: dict[str, Any] | None = None
        self._refresh_latest_result_cache()
        self._cached_machine_status: dict[str, Any] = {}
        self._prepared_program: tuple[str, ValidatedProgram] | None = None
        self._refresh_machine_status()

    def begin_shutdown(self) -> None:
        """Close admission before sockets and controller resources are unwound."""

        with self._state_lock:
            self._shutting_down = True

    def require_accepting_requests(self, operation: str) -> None:
        with self._state_lock:
            shutting_down = self._shutting_down
        if shutting_down:
            raise PiJobServiceError(
                f"Cannot {operation} while the Pi machine service is shutting down",
                code=ERROR_SERVICE_SHUTTING_DOWN,
                action_required="restart_service",
            )

    @staticmethod
    def _require_sha256(value: object, label: str) -> str:
        if type(value) is not str or len(value) != 64:
            raise PiJobServiceError(f"{label} must be a lowercase SHA-256 digest")
        try:
            decoded = bytes.fromhex(value)
        except ValueError as exc:
            raise PiJobServiceError(
                f"{label} must be a lowercase SHA-256 digest"
            ) from exc
        if len(decoded) != 32 or value != value.lower():
            raise PiJobServiceError(f"{label} must be a lowercase SHA-256 digest")
        return value

    @staticmethod
    def _require_flag(value: object, label: str) -> bool:
        if type(value) is not bool:
            raise PiJobServiceError(f"{label} must be a JSON boolean")
        return value

    @staticmethod
    def _same_digest(left: str, right: str) -> bool:
        return hmac.compare_digest(left.encode("ascii"), right.encode("ascii"))

    def _validate_policy_diagnostic(
        self,
        raw: object,
        *,
        policy_digest: str,
    ) -> tuple[Any, ...] | None:
        if raw is None:
            return None
        rejection = (
            "Execution-policy diagnostic profile is malformed or is not bound "
            "to its digest"
        )
        try:
            if type(raw) is not dict or set(raw) != _EXECUTION_POLICY_DIAGNOSTIC_KEYS:
                raise ValueError
            if raw.get("schema") != EXECUTION_POLICY_DIAGNOSTIC_SCHEMA:
                raise ValueError
            profile = raw.get("profile")
            if type(profile) is not list or len(profile) not in {
                len(EXECUTION_POLICY_FIELD_LABELS) - 1, len(EXECUTION_POLICY_FIELD_LABELS)
            }:
                raise ValueError
            diagnostic_bytes = json.dumps(
                raw,
                allow_nan=False,
                ensure_ascii=True,
                separators=(",", ":"),
                sort_keys=True,
            ).encode("ascii")
            if len(diagnostic_bytes) > _MAX_EXECUTION_POLICY_DIAGNOSTIC_BYTES:
                raise ValueError
            normalized_policy = _canonical_execution_policy_bytes(profile)
            normalized_profile = tuple(
                json.loads(normalized_policy.decode("ascii"))["safety_profile"]
            )
            diagnostic_digest = hashlib.sha256(normalized_policy).hexdigest()
        except (KeyError, TypeError, ValueError, RecursionError, SafetyError):
            raise PiJobServiceError(rejection) from None
        if not self._same_digest(diagnostic_digest, policy_digest):
            raise PiJobServiceError(rejection)
        return normalized_profile

    @staticmethod
    def _log_execution_policy_mismatch(
        diagnostic_profile: tuple[Any, ...] | None,
        local_profile: tuple[Any, ...],
    ) -> None:
        if diagnostic_profile is None:
            return
        labels = execution_policy_mismatch_labels(
            diagnostic_profile,
            local_profile,
        )
        # A bound 25-field profile with a different aggregate digest must differ
        # in at least one field. Keep the fallback fixed-label-only if an
        # unexpected canonicalization edge is ever encountered.
        if not labels:
            labels = EXECUTION_POLICY_FIELD_LABELS
        LOGGER.warning("execution policy mismatch: %s", ", ".join(labels))

    def _assert_program_binding(
        self,
        program: ValidatedProgram,
        *,
        program_digest: object,
        requires_laser_authorization: object,
        requires_motion: object,
        guarded_output_polygon_mm: object,
        policy_digest: object,
        diagnostic_profile: tuple[Any, ...] | None = None,
    ) -> None:
        expected_program_digest = self._require_sha256(
            program_digest,
            "Program digest",
        )
        expected_policy_digest = self._require_sha256(
            policy_digest,
            "Execution-policy digest",
        )
        expected_powered = self._require_flag(
            requires_laser_authorization,
            "requires_laser_authorization",
        )
        expected_motion = self._require_flag(requires_motion, "requires_motion")
        expected_polygon = _normalize_polygon(guarded_output_polygon_mm)
        actual_policy_digest = execution_policy_digest(program)
        if not self._same_digest(program.digest, expected_program_digest):
            raise SafetyError("Uploaded program digest does not match local preflight")
        if program.requires_laser_authorization is not expected_powered:
            raise SafetyError("Uploaded powered-program flag does not match local preflight")
        if program.requires_motion is not expected_motion:
            raise SafetyError("Uploaded motion flag does not match local preflight")
        if program.guarded_output_polygon_mm != expected_polygon:
            raise SafetyError("Uploaded guarded output authority does not match local preflight")
        if not self._same_digest(actual_policy_digest, expected_policy_digest):
            self._log_execution_policy_mismatch(
                diagnostic_profile,
                program.safety_profile,
            )
            raise SafetyError(EXECUTION_POLICY_MISMATCH_ERROR)

    def _validate_canonical_text(
        self,
        text: str,
        polygon: tuple[tuple[float, float], ...] | None,
    ) -> ValidatedProgram:
        if type(text) is not str:
            raise SafetyError("Stored program is not UTF-8 text")
        program = self.machine.preflight_program(
            text,
            guarded_output_polygon_mm=polygon,
        )
        if text.encode("utf-8") != canonical_program_bytes(program):
            raise SafetyError(
                "Uploaded program bytes are not the canonical preflight representation"
            )
        return program

    def begin_upload(
        self,
        job_id: str,
        name: str,
        expected_size: int,
        expected_sha256: str,
        guarded_output_polygon_mm: object = None,
    ) -> dict[str, Any]:
        with self._ordinary_lock:
            record = self.store.begin(
                job_id,
                name=name,
                expected_size=expected_size,
                expected_sha256=expected_sha256,
                guarded_output_polygon_mm=_normalize_polygon(
                    guarded_output_polygon_mm
                ),
            )
        LOGGER.info(
            "Pi job upload begun id=%s name=%r size=%d",
            str(_record_value(record, "job_id", "unknown"))[:8],
            str(_record_value(record, "name", ""))[:80],
            int(_record_value(record, "expected_size", 0)),
        )
        return _public_record(record) or {}

    def append_upload_chunk(
        self,
        job_id: str,
        offset: int,
        data: bytes,
    ) -> dict[str, Any]:
        with self._ordinary_lock:
            record = self.store.append_chunk(job_id, offset=offset, data=data)
        return _public_record(record) or {}

    def finalize_upload(
        self,
        job_id: str,
        *,
        program_digest: str,
        requires_laser_authorization: bool,
        requires_motion: bool,
        guarded_output_polygon_mm: object,
        policy_digest: str,
        policy_diagnostic: object = None,
    ) -> dict[str, Any]:
        verification_started = time.monotonic()
        expected_polygon = _normalize_polygon(guarded_output_polygon_mm)
        expected_policy_digest = self._require_sha256(
            policy_digest,
            "Execution-policy digest",
        )
        diagnostic_profile = self._validate_policy_diagnostic(
            policy_diagnostic,
            policy_digest=expected_policy_digest,
        )

        def validator(
            text: str,
            stored_polygon: tuple[tuple[float, float], ...] | None,
        ) -> JobValidation:
            if stored_polygon != expected_polygon:
                raise SafetyError(
                    "Finalized guarded output authority differs from upload metadata"
                )
            program = self._validate_canonical_text(text, stored_polygon)
            self._assert_program_binding(
                program,
                program_digest=program_digest,
                requires_laser_authorization=requires_laser_authorization,
                requires_motion=requires_motion,
                guarded_output_polygon_mm=expected_polygon,
                policy_digest=expected_policy_digest,
                diagnostic_profile=diagnostic_profile,
            )
            return JobValidation(
                program_digest=program.digest,
                requires_laser_authorization=program.requires_laser_authorization,
                requires_motion=program.requires_motion,
                execution_policy_digest=execution_policy_digest(program),
                value=program,
            )

        with self._ordinary_lock:
            finalized = self.store.finalize(job_id, validator=validator)
            self._prepared_program = (job_id, finalized.validation.value)
            verification_seconds = round(
                max(0.0, time.monotonic() - verification_started),
                6,
            )
            record = self.store.update_state(
                job_id,
                "prepared",
                verification_seconds=verification_seconds,
            )
        LOGGER.info(
            "Pi job verified and prepared id=%s bytes=%d verify_seconds=%.6f",
            str(_record_value(record, "job_id", "unknown"))[:8],
            int(_record_value(record, "expected_size", 0)),
            verification_seconds,
        )
        return _public_record(record) or {}

    def _assert_record_binding(
        self,
        record: Mapping[str, Any],
        *,
        program_digest: str,
        requires_laser_authorization: bool,
        requires_motion: bool,
        guarded_output_polygon_mm: object,
        policy_digest: str,
    ) -> None:
        stored_digest = str(_record_value(record, "program_digest", ""))
        stored_policy = str(_record_value(record, "execution_policy_digest", ""))
        expected_digest = self._require_sha256(program_digest, "Program digest")
        expected_policy = self._require_sha256(
            policy_digest,
            "Execution-policy digest",
        )
        if not self._same_digest(stored_digest, expected_digest):
            raise SafetyError("START program digest does not match the prepared job")
        if not self._same_digest(stored_policy, expected_policy):
            raise SafetyError("START execution policy does not match the prepared job")
        if (
            _record_value(record, "requires_laser_authorization")
            is not self._require_flag(
                requires_laser_authorization,
                "requires_laser_authorization",
            )
        ):
            raise SafetyError("START powered-program flag does not match the prepared job")
        if _record_value(record, "requires_motion") is not self._require_flag(
            requires_motion,
            "requires_motion",
        ):
            raise SafetyError("START motion flag does not match the prepared job")
        if _normalize_polygon(
            _record_value(record, "guarded_output_polygon_mm")
        ) != _normalize_polygon(guarded_output_polygon_mm):
            raise SafetyError("START guarded output authority does not match the prepared job")

    def _preflight_committed_program(
        self,
        record: Mapping[str, Any],
        *,
        diagnostic_profile: tuple[Any, ...] | None = None,
    ) -> ValidatedProgram:
        job_id = str(record["job_id"])
        raw = self.store.read_program_bytes(job_id)
        expected_size = _record_value(record, "expected_size")
        expected_sha256 = str(_record_value(record, "expected_sha256", ""))
        if type(expected_size) is not int or len(raw) != expected_size:
            raise SafetyError("Committed program byte count changed after finalization")
        actual_sha256 = hashlib.sha256(raw).hexdigest()
        if not self._same_digest(actual_sha256, expected_sha256):
            raise SafetyError("Committed program digest changed after finalization")
        try:
            text = raw.decode("utf-8", errors="strict")
        except UnicodeError as exc:
            raise SafetyError("Committed program is not valid UTF-8") from exc
        polygon = _normalize_polygon(
            _record_value(record, "guarded_output_polygon_mm")
        )
        cached = self._prepared_program
        if cached is not None and cached[0] == job_id:
            program = cached[1]
            # Disk bytes are still read and hashed above on every START. Only
            # reuse this process's exact validation after comparing those bytes.
            if raw != canonical_program_bytes(program):
                raise SafetyError("Committed bytes changed after local validation")
            current_profile = self.machine._program_safety_profile(polygon)
            if current_profile != program.safety_profile:
                self._log_execution_policy_mismatch(diagnostic_profile, current_profile)
                raise SafetyError(EXECUTION_POLICY_MISMATCH_ERROR)
            self.machine._require_validated_program_integrity(program)
        else:
            program = self._validate_canonical_text(text, polygon)
        self._assert_program_binding(
            program,
            program_digest=_record_value(record, "program_digest"),
            requires_laser_authorization=_record_value(
                record,
                "requires_laser_authorization",
            ),
            requires_motion=_record_value(record, "requires_motion"),
            guarded_output_polygon_mm=polygon,
            policy_digest=_record_value(record, "execution_policy_digest"),
            diagnostic_profile=diagnostic_profile,
        )
        if not self._same_digest(program.digest, actual_sha256):
            raise SafetyError("Committed bytes are not bound to the canonical program digest")
        return program

    def _current_active_record(self) -> Mapping[str, Any] | None:
        active = self.store.active()
        if active is not None:
            return active
        with self._state_lock:
            active_job_id = self._active_job_id
        if active_job_id is None:
            return None
        try:
            record = self.store.get(active_job_id)
        except Exception:
            return None
        if _record_value(record, "state") in _ACTIVE_STATES:
            return record
        return None

    def _require_idle(self, operation: str) -> None:
        active = self._current_active_record()
        if active is not None:
            raise PiJobServiceError(
                f"Cannot {operation} while Pi-owned job {active['job_id']} is active",
                code=ERROR_JOB_ACTIVE,
                retryable=True,
                action_required="wait_for_job",
            )

    def _require_session_generation(self, expected: int | None) -> None:
        if expected is None:
            return
        expected = validate_session_generation(expected)
        status = self.machine.status()
        current = status.get("controller_session_generation")
        if type(current) is not int or current < 0:
            raise PiJobServiceError(
                "Pi-local controller status omitted its session generation"
            )
        if expected != current:
            raise PiJobServiceError(
                "Controller session changed before the request could run",
                code=ERROR_CONTROLLER_STALE_SESSION,
                retryable=True,
                action_required="refresh_status",
            )

    @staticmethod
    def _busy(operation: str) -> PiJobServiceError:
        return PiJobServiceError(
            f"Cannot {operation} because another physical controller operation is active",
            code=ERROR_CONTROLLER_BUSY,
            retryable=True,
            action_required="retry",
        )

    def _try_claim_physical_operation(self, operation: str) -> bool:
        with self._admission_lock:
            if not self._ordinary_lock.acquire(blocking=False):
                return False
            with self._state_lock:
                self._active_physical_operation = operation
            return True

    def _release_physical_operation(self) -> None:
        with self._admission_lock:
            with self._state_lock:
                self._active_physical_operation = None
            self._ordinary_lock.release()

    @staticmethod
    def _lifecycle_failure(
        exc: BaseException,
    ) -> tuple[str, str, bool, str | None]:
        code = getattr(exc, "code", None)
        if type(code) is not str or not code:
            code = (
                ERROR_SAFETY_REJECTED
                if isinstance(exc, SafetyError)
                else ERROR_CONTROLLER_REJECTED
            )
        retryable = getattr(exc, "retryable", False) is True
        action_required = getattr(exc, "action_required", None)
        return (
            _bounded_error(exc),
            code,
            retryable,
            action_required if type(action_required) is str else None,
        )

    @staticmethod
    def _raise_lifecycle_failure(
        failure: tuple[str, str, bool, str | None],
    ) -> None:
        message, code, retryable, action_required = failure
        raise PiJobServiceError(
            message,
            code=code,
            retryable=retryable,
            action_required=action_required,
        )

    def _update_terminal(
        self,
        job_id: str,
        state: str,
        *,
        job: Mapping[str, Any] | None = None,
        error: str | None = None,
    ) -> dict[str, Any]:
        fields: dict[str, Any] = {
            "phase": state,
            "finished_at": time.time(),
            "error": None if error is None else error[:_MAX_PUBLIC_ERROR_CHARS],
        }
        if job is not None:
            fields.update(
                {
                    "completed_lines": int(job.get("completed_lines") or 0),
                    "total_lines": int(job.get("total_lines") or 0),
                    "powered": bool(job.get("powered")),
                }
            )
        record = self.store.update_state(job_id, state, **fields)
        record = self._clear_recovery_if_acknowledged(record)
        log = LOGGER.info if state == "complete" else LOGGER.warning
        log("Pi job %s reached terminal state %s", job_id[:8], state)
        with self._state_lock:
            if record.get("ownership_accepted") is True:
                self._latest_terminal_record = dict(record)
            if self._active_job_id == job_id:
                self._active_job_id = None
            if self._stop_requested_for == job_id:
                self._stop_requested_for = None
        return record

    def _clear_recovery_if_acknowledged(
        self,
        record: Mapping[str, Any],
    ) -> dict[str, Any]:
        """Clear durable recovery only when the exact typed owner reports OFF ACK."""

        pending = next(
            (
                recovery
                for recovery in self.store.pending_secondary_recoveries()
                if recovery.job_id == record.get("job_id")
            ),
            None,
        )
        if pending is None:
            return dict(record)
        try:
            status = self.machine.status().get("secondary_air_assist")
        except Exception:
            return dict(record)
        binding = pending.binding
        if (
            not isinstance(status, dict)
            or status.get("ready") is not True
            or status.get("enabled") is not False
            or status.get("mapping_digest") != binding.mapping_digest
            or status.get("port") != binding.port
            or status.get("baudrate") != binding.baudrate
        ):
            return dict(record)
        try:
            return self.store.clear_secondary_recovery(
                pending.job_id,
                acknowledged_binding=binding,
            )
        except Exception:
            LOGGER.exception(
                "Could not clear acknowledged secondary recovery for Pi job %s",
                pending.job_id[:8],
            )
            return dict(record)

    @staticmethod
    def _secondary_recovery_binding(
        program: ValidatedProgram,
    ) -> AirAssistCommands | None:
        binding = program.air_assist_commands
        if binding is None or binding.target is AirAssistTarget.PRIMARY:
            return None
        if (
            type(binding) is not AirAssistCommands
            or binding.target is not AirAssistTarget.PI_SECONDARY
        ):
            raise SafetyError("Program contains unsupported secondary recovery authority")
        return binding

    def _start_watcher(self, job_id: str, program_digest: str) -> None:
        watcher = threading.Thread(
            target=self._watch_job,
            args=(job_id, program_digest),
            name=f"pi-job-watch-{job_id[:8]}",
            daemon=True,
        )
        watcher.start()
        with self._state_lock:
            self._watcher = watcher

    def _watch_job(self, job_id: str, program_digest: str) -> None:
        last_progress: tuple[object, ...] | None = None
        try:
            while not self._stop_event.is_set():
                machine_status = self.machine.status()
                self._set_machine_status(machine_status)
                job = machine_status.get("job")
                if not isinstance(job, dict):
                    raise PiJobServiceError("Machine status omitted its local job record")
                if job.get("program_digest") != program_digest:
                    raise PiJobServiceError("Local runner changed its active program identity")
                progress = (
                    job.get("phase"),
                    job.get("completed_lines"),
                    job.get("total_lines"),
                    job.get("running"),
                )
                if progress != last_progress and bool(job.get("running")):
                    with self._state_lock:
                        stop_requested = self._stop_requested_for == job_id
                    if not stop_requested:
                        try:
                            self.store.update_state(
                                job_id,
                                "running",
                                phase=str(job.get("phase") or "running")[:64],
                                completed_lines=int(
                                    job.get("completed_lines") or 0
                                ),
                                total_lines=int(job.get("total_lines") or 0),
                                powered=bool(job.get("powered")),
                            )
                        except Exception:
                            # STOP may have durably advanced running -> stopping
                            # between the fast flag check and this atomic write.
                            with self._state_lock:
                                stop_requested = (
                                    self._stop_requested_for == job_id
                                )
                            if not stop_requested:
                                raise
                        else:
                            last_progress = progress
                if not bool(job.get("running")):
                    with self._state_lock:
                        was_stopped = self._stop_requested_for == job_id
                    error = job.get("error")
                    if was_stopped:
                        self._update_terminal(job_id, "stopped", job=job)
                    elif job.get("phase") == "stopped" and error is None:
                        self._update_terminal(job_id, "stopped", job=job)
                    elif job.get("phase") == "complete" and error is None:
                        self._update_terminal(job_id, "complete", job=job)
                    else:
                        self._update_terminal(
                            job_id,
                            "failed",
                            job=job,
                            error=str(error or "Pi-local machine execution failed"),
                        )
                    self._refresh_machine_status()
                    return
                self._stop_event.wait(self._watch_interval)
        except Exception as exc:
            self.machine.request_stop(emergency=False)
            try:
                self._update_terminal(
                    job_id,
                    "failed",
                    error=_bounded_error(exc),
                )
            except Exception:
                pass
            self._refresh_machine_status()

    def start(
        self,
        job_id: str,
        *,
        program_digest: str,
        requires_laser_authorization: bool,
        requires_motion: bool,
        guarded_output_polygon_mm: object,
        policy_digest: str,
        policy_diagnostic: object = None,
        authorization_phrase: str | None = None,
        expected_session_generation: int | None = None,
    ) -> dict[str, Any]:
        self.require_accepting_requests("start a Pi-owned job")
        if not self._try_claim_physical_operation("job.start"):
            raise self._busy("start a Pi-owned job")
        try:
            self._require_session_generation(expected_session_generation)
            return self._start_locked(
                job_id,
                program_digest=program_digest,
                requires_laser_authorization=requires_laser_authorization,
                requires_motion=requires_motion,
                guarded_output_polygon_mm=guarded_output_polygon_mm,
                policy_digest=policy_digest,
                policy_diagnostic=policy_diagnostic,
                authorization_phrase=authorization_phrase,
                expected_session_generation=expected_session_generation,
            )
        finally:
            self._release_physical_operation()

    def _start_locked(
        self,
        job_id: str,
        *,
        program_digest: str,
        requires_laser_authorization: bool,
        requires_motion: bool,
        guarded_output_polygon_mm: object,
        policy_digest: str,
        policy_diagnostic: object = None,
        authorization_phrase: str | None = None,
        expected_session_generation: int | None = None,
    ) -> dict[str, Any]:
        start_requested = time.monotonic()
        requested_generation = self.machine.operation_generation()
        expected_policy_digest = self._require_sha256(
            policy_digest,
            "Execution-policy digest",
        )
        diagnostic_profile = self._validate_policy_diagnostic(
            policy_diagnostic,
            policy_digest=expected_policy_digest,
        )
        with self._ordinary_lock:
            record = self.store.get(job_id)
            self._assert_record_binding(
                record,
                program_digest=program_digest,
                requires_laser_authorization=requires_laser_authorization,
                requires_motion=requires_motion,
                guarded_output_polygon_mm=guarded_output_polygon_mm,
                policy_digest=expected_policy_digest,
            )
            state = str(_record_value(record, "state", ""))
            if state in _STARTED_STATES:
                LOGGER.debug(
                    "Duplicate START observed for Pi job %s in state %s",
                    job_id[:8],
                    state,
                )
                return {
                    "accepted": (
                        record.get("ownership_accepted") is True
                        and state != "interrupted"
                    ),
                    "duplicate": True,
                    "execution_owner": EXECUTION_OWNER,
                    "job": _public_record(record),
                }
            if state != "prepared":
                raise PiJobServiceError("Only a fully prepared job can be started")
            pending_recovery = self.store.pending_secondary_recoveries()
            # STOP cleanup can finish after the terminal watcher, or the operator
            # can reconnect the exact owner later. Reconcile that acknowledged
            # OFF without requiring a node restart. Never clear active jobs.
            for pending in pending_recovery:
                previous = self.store.get(pending.job_id)
                if previous.get("state") in _TERMINAL_STATES:
                    self._clear_recovery_if_acknowledged(previous)
            pending_recovery = self.store.pending_secondary_recoveries()
            if pending_recovery:
                raise PiJobServiceError(
                    "A previous Pi job still has unresolved secondary Air Assist "
                    "OFF recovery; restore that controller and restart the Pi node"
                )
            active = self._current_active_record()
            if active is not None and active.get("job_id") != job_id:
                raise PiJobServiceError(
                    f"Pi-owned job {active['job_id']} is already active"
                )
            try:
                program = self._preflight_committed_program(
                    record,
                    diagnostic_profile=diagnostic_profile,
                )
                self._assert_program_binding(
                    program,
                    program_digest=program_digest,
                    requires_laser_authorization=requires_laser_authorization,
                    requires_motion=requires_motion,
                    guarded_output_polygon_mm=guarded_output_polygon_mm,
                    policy_digest=expected_policy_digest,
                    diagnostic_profile=diagnostic_profile,
                )
            except Exception as exc:
                self._update_terminal(
                    job_id,
                    "failed",
                    error=_bounded_error(exc),
                )
                raise
            record = self.store.begin_execution(
                job_id,
                secondary_recovery_binding=self._secondary_recovery_binding(program),
                phase="starting",
                error=None,
            )
            with self._state_lock:
                self._active_job_id = job_id
                self._stop_requested_for = None
            try:
                with self.machine.operation_scope(requested_generation):
                    self.machine.ensure_connected()
                    local_job = self.machine.start_preflighted_program(
                        program,
                        str(_record_value(record, "name", "generated.gcode")),
                        authorization_phrase=authorization_phrase,
                        expected_session_generation=expected_session_generation,
                    )
                if not isinstance(local_job, dict) or not bool(local_job.get("running")):
                    raise PiJobServiceError(
                        "Local MachineService did not accept the prepared job"
                    )
                machine_status = self.machine.status()
                record = self.store.update_state(
                    job_id,
                    "running",
                    phase=str(local_job.get("phase") or "streaming")[:64],
                    started_at=float(local_job.get("started_at") or time.time()),
                    completed_lines=int(local_job.get("completed_lines") or 0),
                    total_lines=int(local_job.get("total_lines") or len(program.lines)),
                    powered=bool(local_job.get("powered")),
                    protocol=machine_status.get("protocol"),
                    ownership_accepted=True,
                    start_accepted_at=time.time(),
                    start_latency_seconds=round(
                        max(0.0, time.monotonic() - start_requested),
                        6,
                    ),
                )
                self._set_machine_status(machine_status)
                self._start_watcher(job_id, program.digest)
                LOGGER.info(
                    "Pi job START accepted; local execution began id=%s lines=%d",
                    job_id[:8],
                    int(local_job.get("total_lines") or len(program.lines)),
                )
            except Exception as exc:
                # Snapshot cancellation before our own cleanup changes generation.
                was_stopped = (
                    self.machine.operation_generation() != requested_generation
                )
                original_error = _bounded_error(exc)
                try:
                    self.machine.request_stop(emergency=False)
                except Exception as cleanup_exc:
                    LOGGER.warning("Pi job START cleanup failed id=%s: %s",
                                   job_id[:8], _bounded_error(cleanup_exc))
                with self._state_lock:
                    was_stopped = was_stopped or self._stop_requested_for == job_id
                LOGGER.error("Pi job START failed id=%s stopped=%s: %s",
                             job_id[:8], was_stopped, original_error)
                try:
                    self._update_terminal(
                        job_id,
                        "stopped" if was_stopped else "failed",
                        error=None if was_stopped else original_error,
                    )
                except Exception as journal_exc:
                    LOGGER.error("Pi job START journal failed id=%s: %s",
                                 job_id[:8], _bounded_error(journal_exc))
                    with self._state_lock:
                        if self._active_job_id == job_id:
                            self._active_job_id = None
                try:
                    self._refresh_machine_status()
                except Exception:
                    pass
                raise
            return {
                "accepted": True,
                "duplicate": False,
                "execution_owner": EXECUTION_OWNER,
                "job": _public_record(record),
            }

    def pause(self, job_id: str, *, resume: bool, expected_run_id: int,
              expected_pause_revision: int, expected_session_generation: int | None) -> dict[str, Any]:
        self.require_accepting_requests("pause/resume a job")
        # Serialize admission with START, but never with STOP or the job worker.
        with self._ordinary_lock:
            self._require_session_generation(expected_session_generation)
            with self._state_lock:
                if self._active_job_id != job_id or self._stop_requested_for == job_id:
                    raise PiJobServiceError("Pause/resume requires the exact active job")
            status = self.machine.request_pause(
                resume=resume, expected_run_id=expected_run_id,
                expected_pause_revision=expected_pause_revision,
            )
            self._set_machine_status(status)
            return status

    def cancel(self, job_id: str, *, expected_run_id: int, expected_pause_revision: int,
               finish_buffered: bool, expected_session_generation: int | None) -> dict[str, Any]:
        self.require_accepting_requests("stop a job normally")
        with self._ordinary_lock:
            self._require_session_generation(expected_session_generation)
            with self._state_lock:
                if self._active_job_id != job_id or self._stop_requested_for == job_id:
                    raise PiJobServiceError("Stop job requires the exact active job")
            status = self.machine.request_cancel(
                expected_run_id=expected_run_id, expected_pause_revision=expected_pause_revision,
                finish_buffered=finish_buffered,
            )
            self._set_machine_status(status)
            return status

    def stop(
        self,
        *,
        emergency: bool = False,
        retain_z: bool = False,
        requested_job_id: str | None = None,
        _recover: bool = True,
    ) -> dict[str, Any] | None:
        if type(emergency) is not bool:
            raise PiJobServiceError("emergency must be a JSON boolean")
        if type(retain_z) is not bool or (retain_z and emergency):
            raise PiJobServiceError("retain_z requires a non-emergency stop and a JSON boolean")
        # Deliberately bypass _ordinary_lock: request_stop is the local immediate
        # stop primitive and must interrupt an ACK wait or a queued operation.
        # Do not put even a durable-store read in front of the controller stop.
        with self._state_lock:
            active_job_id = self._active_job_id
            if active_job_id is not None:
                self._stop_requested_for = active_job_id
        if retain_z:
            self.machine.request_job_stop()
        else:
            self.machine.request_stop(emergency=emergency, _recover=_recover)
        LOGGER.warning(
            "Pi-local STOP issued active_job=%s emergency=%s",
            "none" if active_job_id is None else active_job_id[:8],
            emergency,
        )
        active: Mapping[str, Any] | None = None
        if active_job_id is None and requested_job_id is not None:
            try:
                requested = self.store.get(requested_job_id)
            except Exception:
                requested = None
            if requested is not None:
                requested_state = str(_record_value(requested, "state", ""))
                if requested_state in {"receiving", "prepared"}:
                    try:
                        requested = self._update_terminal(
                            requested_job_id,
                            "failed",
                            error="STOP cancelled the job before controller START",
                        )
                    except Exception:
                        pass
                active = requested
        if active_job_id is None:
            try:
                active_record = self.store.active()
            except Exception:
                active_record = None
            if active_record is not None:
                active = active_record
                active_job_id = (
                    str(_record_value(active_record, "job_id", "")) or None
                )
                with self._state_lock:
                    if active_job_id is not None:
                        self._stop_requested_for = active_job_id
        if active_job_id:
            try:
                active = self.store.update_state(
                    active_job_id,
                    "stopping",
                    phase="stopping",
                )
            except Exception:
                # Controller interruption has already happened. The watcher will
                # make another bounded persistence attempt at terminal state.
                try:
                    active = self.store.get(active_job_id)
                except Exception:
                    active = None
        self._refresh_machine_status()
        return _public_record(active)

    def get(self, job_id: str) -> dict[str, Any]:
        return _public_record(self.store.observed_get(job_id)) or {}

    def active(self) -> dict[str, Any] | None:
        active, _latest = self._observed_jobs()
        return active

    def _observed_jobs(self) -> tuple[dict[str, Any] | None, dict[str, Any] | None]:
        # Only monitor endpoints use this committed projection. Admission, START
        # integrity, and recovery retain their durable store reads. In particular,
        # hashing/validation/fsync must never hold a machine.status reply hostage.
        records = self.store.observed_records()
        active = [record for record in records if record.get("state") in _ACTIVE_STATES]
        if len(active) > 1:
            raise PiJobServiceError("Multiple persisted Pi jobs claim execution ownership")
        latest = max(
            (
                record for record in records
                if record.get("state") in _TERMINAL_STATES
                and record.get("ownership_accepted") is True
            ),
            key=self._terminal_sort_key,
            default=None,
        )
        return (
            None if not active else _public_record(active[0]),
            _public_record(latest),
        )

    def result(self, job_id: str) -> dict[str, Any]:
        record = self.store.get(job_id)
        if _record_value(record, "state") not in _TERMINAL_STATES:
            raise PiJobServiceError("Job has no terminal result yet")
        return _public_record(record) or {}

    @staticmethod
    def _terminal_sort_key(record: Mapping[str, Any]) -> tuple[float, str]:
        raw_time = record.get(
            "finished_at",
            record.get("updated_at", record.get("created_at", 0.0)),
        )
        timestamp = (
            float(raw_time)
            if type(raw_time) in {int, float} and math.isfinite(float(raw_time))
            else 0.0
        )
        return timestamp, str(record.get("job_id", ""))

    def _refresh_latest_result_cache(self) -> None:
        eligible = [
            record
            for record in self.store.list_records()
            if record.get("state") in _TERMINAL_STATES
            and record.get("ownership_accepted") is True
        ]
        latest = max(eligible, key=self._terminal_sort_key, default=None)
        with self._state_lock:
            self._latest_terminal_record = None if latest is None else dict(latest)

    def latest_result(self) -> dict[str, Any] | None:
        """Return the newest bounded accepted terminal result from this Pi."""

        with self._state_lock:
            latest = self._latest_terminal_record
            return _public_record(latest)

    def delete(self, job_id: str) -> dict[str, Any]:
        with self._ordinary_lock:
            active = self._current_active_record()
            if active is not None and active.get("job_id") == job_id:
                raise PiJobServiceError("Cannot delete an active Pi-owned job")
            deleted = _public_record(self.store.delete(job_id)) or {}
            self._refresh_latest_result_cache()
            return deleted

    def _run_idle_machine_operation(
        self,
        operation: str,
        function: Any,
        *,
        expected_session_generation: int | None = None,
    ) -> Any:
        self.require_accepting_requests(operation)
        requested_generation = self.machine.operation_generation()
        if not self._try_claim_physical_operation(operation):
            raise self._busy(operation)
        try:
            self._require_idle(operation)
            self._require_session_generation(expected_session_generation)
            try:
                with self.machine.operation_scope(requested_generation):
                    return function()
            finally:
                self._refresh_machine_status()
        finally:
            self._release_physical_operation()

    def _run_lifecycle_operation(
        self,
        operation: str,
        function: Any,
        *,
        expected_session_generation: int | None,
    ) -> dict[str, Any]:
        """Join a concurrent connect/recovery without rerunning replacement."""

        self.require_accepting_requests(operation)
        if expected_session_generation is not None:
            expected_session_generation = validate_session_generation(
                expected_session_generation
            )
        requested_generation = self.machine.operation_generation()
        with self._admission_lock:
            owner = self._ordinary_lock.acquire(blocking=False)
            if owner:
                flight = _LifecycleFlight(
                    expected_session_generation,
                    threading.Event(),
                )
                with self._state_lock:
                    self._active_physical_operation = "controller.lifecycle"
                    self._lifecycle_flight = flight
            else:
                with self._state_lock:
                    active_operation = self._active_physical_operation
                    flight = self._lifecycle_flight
                if active_operation != "controller.lifecycle" or flight is None:
                    raise self._busy(operation)
                if (
                    expected_session_generation is not None
                    and flight.expected_session_generation is not None
                    and expected_session_generation
                    != flight.expected_session_generation
                ):
                    raise PiJobServiceError(
                        "Controller session changed before the request could join recovery",
                        code=ERROR_CONTROLLER_STALE_SESSION,
                        retryable=True,
                        action_required="refresh_status",
                    )
                flight.join_observed.set()
        if not owner:
            if not flight.ready.wait(_LIFECYCLE_JOIN_TIMEOUT_SECONDS):
                raise self._busy(operation)
            if flight.failure is not None:
                self._raise_lifecycle_failure(flight.failure)
            if flight.result is None:
                raise PiJobServiceError(
                    "Shared controller lifecycle operation ended without a result"
                )
            return copy.deepcopy(flight.result)

        try:
            try:
                self._require_idle(operation)
                status = self.machine.status()
                current_session_generation = status.get(
                    "controller_session_generation"
                )
                newer_than_request = (
                    expected_session_generation is not None
                    and type(current_session_generation) is int
                    and current_session_generation > expected_session_generation
                )
                stable = (
                    newer_than_request
                    and status.get("controller_reconnect_required") is not True
                    and status.get("controller_recovery_in_progress") is not True
                    and status.get("connected") is True
                )
                if stable:
                    self._set_machine_status(status)
                    result = status
                else:
                    self._require_session_generation(expected_session_generation)
                    with self.machine.operation_scope(requested_generation):
                        result = function()
            finally:
                self._refresh_machine_status()
            if not isinstance(result, Mapping):
                raise PiJobServiceError(
                    "Controller lifecycle operation returned invalid status"
                )
            flight.result = copy.deepcopy(dict(result))
            return copy.deepcopy(flight.result)
        except Exception as exc:
            flight.failure = self._lifecycle_failure(exc)
            raise
        finally:
            with self._admission_lock:
                with self._state_lock:
                    if self._lifecycle_flight is flight:
                        self._lifecycle_flight = None
                        self._active_physical_operation = None
                self._ordinary_lock.release()
                flight.ready.set()

    def connect(
        self,
        *,
        expected_session_generation: int | None = None,
    ) -> dict[str, Any]:
        # Explicit operator reattachment to an active job claims only the server
        # control lease. It must never call connect/reset on the retained serial
        # session. The server still rejects an owner held by another desktop.
        with self._state_lock:
            active = self._active_job_id is not None and self._stop_requested_for != self._active_job_id
        if active:
            with self._ordinary_lock:
                self.require_accepting_requests("reattach to an active job")
                self._require_session_generation(expected_session_generation)
                status = self.machine.status()
                if ((status.get("job_pause") or {}).get("state") in {"running", "paused", "pausing", "resuming"}
                        and (status.get("job_pause") or {}).get("available") is True):
                    self._set_machine_status(status)
                    return status
        return self._run_lifecycle_operation(
            "connect to the controller",
            self.machine.connect,
            expected_session_generation=expected_session_generation,
        )

    def replace_connection(
        self,
        *,
        expected_session_generation: int | None = None,
    ) -> dict[str, Any]:
        return self._run_lifecycle_operation(
            "replace the controller connection",
            self.machine.replace_connection,
            expected_session_generation=expected_session_generation,
        )

    def disconnect(
        self,
        *,
        expected_session_generation: int | None = None,
    ) -> dict[str, Any]:
        def disconnect() -> dict[str, Any]:
            self.machine.disconnect()
            return self.machine.status()

        return self._run_idle_machine_operation(
            "disconnect the controller",
            disconnect,
            expected_session_generation=expected_session_generation,
        )

    def prepare_photo_position(
        self,
        *,
        capture_home_position: bool = False,
        expected_session_generation: int | None = None,
    ) -> dict[str, Any]:
        return self._run_idle_machine_operation(
            "prepare the photography position",
            lambda: self.machine.prepare_photo_position(
                capture_home_position=capture_home_position
            ),
            expected_session_generation=expected_session_generation,
        )

    def prepare_job_start(
        self,
        *,
        expected_session_generation: int | None = None,
    ) -> dict[str, Any]:
        return self._run_idle_machine_operation(
            "prepare a job start",
            self.machine.prepare_job_start,
            expected_session_generation=expected_session_generation,
        )

    def focus_control(
        self, action: str, *, confirmed=False, value=None, clearance_z_mm=30.0,
        gap_mm=7.0, measurement_id=None, preview_id=None,
        expected_session_generation=None, connection_alive=None,
    ):
        return self._run_idle_machine_operation(
            "recover XY at the current height" if action == "recover_xy" else "position laser focus",
            lambda: self.machine.focus_control(
                action, confirmed=confirmed, value=value, clearance_z_mm=clearance_z_mm,
                gap_mm=gap_mm, measurement_id=measurement_id, preview_id=preview_id,
                _connection_alive=connection_alive,
            ), expected_session_generation=expected_session_generation,
        )

    def mainboard_control(
        self, action: str, value: int | float | None, *, confirmed: bool,
        expected_session_generation: int | None = None, connection_alive: Any = None,
    ) -> dict[str, Any]:
        return self._run_idle_machine_operation(
            "control the mainboard",
            lambda: self.machine.mainboard_control(
                action, value, confirmed=confirmed, _connection_alive=connection_alive,
            ),
            expected_session_generation=expected_session_generation,
        )

    def probe_pin(
        self, pin_action: str, *, confirmed: bool,
        expected_session_generation: int | None = None, connection_alive: Any = None,
    ) -> dict[str, Any]:
        return self._run_idle_machine_operation(
            "inspect or operate the probe pin",
            lambda: self.machine.probe_pin(
                pin_action, confirmed=confirmed, _connection_alive=connection_alive,
            ),
            expected_session_generation=expected_session_generation,
        )

    def probe_z(
        self, operation: str, *, confirmed: bool, clearance_z_mm: float,
        support_height_mm: float, expected_session_generation: int | None = None,
        connection_alive: Any = None,
    ) -> dict[str, Any]:
        return self._run_idle_machine_operation(
            "probe Z",
            lambda: self.machine.probe_z(
                operation, confirmed=confirmed, clearance_z_mm=clearance_z_mm,
                support_height_mm=support_height_mm, _connection_alive=connection_alive,
            ),
            expected_session_generation=expected_session_generation,
        )

    def jog(
        self,
        dx_mm: float,
        dy_mm: float,
        feed_mm_min: float,
        *,
        full_control: bool = False,
        expected_session_generation: int | None = None,
    ) -> dict[str, Any]:
        return self._run_idle_machine_operation(
            "jog the controller",
            lambda: self.machine.jog(dx_mm, dy_mm, feed_mm_min, full_control=full_control),
            expected_session_generation=expected_session_generation,
        )

    def manual_command(
        self,
        line: str,
        timeout: float | None = None,
        *,
        expected_session_generation: int | None = None,
    ) -> list[str]:
        return self._run_idle_machine_operation(
            "send a manual controller command",
            lambda: self.machine.send_command(line, timeout=timeout),
            expected_session_generation=expected_session_generation,
        )

    def realtime_position(
        self,
        timeout: float = 1.5,
        *,
        expected_session_generation: int | None = None,
    ) -> dict[str, Any]:
        return self._run_idle_machine_operation(
            "sample controller position",
            lambda: self.machine.sample_realtime_position(timeout=timeout),
            expected_session_generation=expected_session_generation,
        )

    @contextmanager
    def temporary_stepper_hold(
        self,
        *,
        expected_session_generation: int | None = None,
    ) -> Iterator[None]:
        self.require_accepting_requests("hold the controller steppers")
        requested_generation = self.machine.operation_generation()
        if not self._try_claim_physical_operation("stepper_hold"):
            raise self._busy("hold the controller steppers")
        try:
            self._require_idle("hold the controller steppers")
            self._require_session_generation(expected_session_generation)
            try:
                with self.machine.operation_scope(requested_generation):
                    with self.machine.temporary_stepper_hold():
                        yield
            finally:
                self._refresh_machine_status()
        finally:
            self._release_physical_operation()

    @staticmethod
    def _safe_machine_status(raw: Mapping[str, Any]) -> dict[str, Any]:
        status = dict(raw)
        # MachineService's local diagnostics contain controller G-code and the
        # literal arm phrase. Neither belongs in remote monitoring responses.
        status.pop("log", None)
        status.pop("arm_phrase", None)
        return status

    @staticmethod
    def _legacy_controller_state(status: Mapping[str, Any]) -> str:
        if status.get("controller_recovery_in_progress") is True:
            return "RECOVERING"
        if status.get("connecting") is True:
            return "OPENING"
        if status.get("controller_reconnect_required") is True:
            return "RECONNECT_REQUIRED"
        if status.get("connected") is not True:
            return "DISCONNECTED"
        if status.get("coordinate_reference_ready") is not True:
            return "READY_HOME_REQUIRED"
        return "READY_MOTION"

    def _set_machine_status(self, raw: Mapping[str, Any]) -> bool:
        safe = self._safe_machine_status(raw)
        session_generation = safe.get("controller_session_generation")
        if type(session_generation) is not int or session_generation < 0:
            raise PiJobServiceError(
                "Pi-local controller status omitted its session generation"
            )
        state_revision = safe.get("controller_state_revision")
        if type(state_revision) is not int or state_revision < 0:
            raise PiJobServiceError(
                "Pi-local controller status omitted its state revision"
            )
        controller_state = safe.get("controller_state")
        if type(controller_state) is not str or not controller_state:
            controller_state = self._legacy_controller_state(safe)
        safe.update(
            {
                "boot_id": self.boot_id,
                # `generation` is retained for older desktop clients. It is the
                # STOP-cancellation epoch and is not a controller-session CAS.
                "generation": self.machine.operation_generation(),
                "controller_state": controller_state,
                "controller_session_generation": session_generation,
                "controller_state_revision": state_revision,
                "state_revision": state_revision,
                "execution_owner": EXECUTION_OWNER,
            }
        )
        with self._cache_lock:
            cached_revision = self._cached_machine_status.get(
                "controller_state_revision"
            )
            cached_generation = self._cached_machine_status.get(
                "controller_session_generation"
            )
            if (
                type(cached_revision) is int
                and state_revision < cached_revision
            ) or (
                type(cached_generation) is int
                and session_generation < cached_generation
            ):
                return False
            self._cached_machine_status = safe
        return True

    def _refresh_machine_status(self) -> bool:
        return self._set_machine_status(self.machine.status())

    def status(self) -> dict[str, Any]:
        # MachineService recovery is asynchronous. A monitor request must sample
        # the authoritative live state instead of freezing the status captured
        # immediately after STOP at RECOVERING.
        self._refresh_machine_status()
        with self._cache_lock:
            return dict(self._cached_machine_status)

    def response_metadata(self) -> dict[str, Any]:
        status = self.status()
        return {
            "boot_id": self.boot_id,
            "state_revision": int(status.get("controller_state_revision", 0)),
            "controller_session_generation": int(
                status.get("controller_session_generation", 0)
            ),
            "controller_state": str(status.get("controller_state", "DISCONNECTED")),
        }

    def monitor_snapshot(self) -> dict[str, Any]:
        """Return one bounded machine/job observation for a monitor poll."""

        status = self.status()
        active, latest = self._observed_jobs()
        return {
            "status": status,
            "active_job": active,
            "latest_job": None if active is not None else latest,
        }

    def shutdown(self, *, stop_machine: bool = True, clean_exit: bool = True) -> None:
        self.begin_shutdown()
        failures: list[str] = []
        if stop_machine:
            with self._state_lock:
                if self._active_job_id is not None:
                    self._stop_requested_for = self._active_job_id
            if not clean_exit:
                self.machine._invalidate_retained_z("Pi service failed; reference Z again")
            try:
                # MachineService distinguishes an idle clean checkpoint from
                # the busy/faulted priority STOP path. An earlier unconditional
                # STOP would discard the datum before it could be verified.
                self.machine.shutdown(deadline=time.monotonic() + 2.0)
            except Exception as exc:
                failures.append(_bounded_error(exc))
                try:
                    self.machine.request_stop(emergency=False, _recover=False)
                except Exception as fallback_exc:
                    failures.append(_bounded_error(fallback_exc))
        watcher = self._watcher
        if watcher is not None and watcher.is_alive():
            watcher.join(timeout=2.0)
        self._stop_event.set()
        if watcher is not None and watcher.is_alive():
            watcher.join(timeout=0.25)
        if watcher is not None and watcher.is_alive():
            failures.append("Pi job watcher did not stop before the shutdown deadline")
        with self._state_lock:
            active_job_id = self._active_job_id
        if active_job_id is not None:
            try:
                self._update_terminal(
                    active_job_id,
                    "interrupted",
                    error="Pi machine service shut down before a terminal controller result",
                )
            except Exception as exc:
                failures.append(_bounded_error(exc))
        try:
            self._refresh_machine_status()
        except Exception as exc:
            failures.append(_bounded_error(exc))
        if failures:
            raise PiJobServiceError(
                f"Pi machine shutdown incomplete: {'; '.join(failures)}"
            )
