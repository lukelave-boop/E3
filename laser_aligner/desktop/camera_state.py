"""Camera freshness for desktop presentation and explicit refresh."""

from __future__ import annotations

import math
from collections.abc import Mapping
from typing import Any

from ..camera.service import CameraStatus

STALE_SECONDS = 2.0


def frame_age_seconds(value: object) -> float | None:
    if type(value) in (float, int) and 0 <= value and math.isfinite(value):
        return float(value)
    return None


def camera_feed_state(status: CameraStatus | Mapping[str, Any] | None) -> str:
    """Separate frame delivery from the camera's connection flag."""
    if not status:
        return "offline"
    if isinstance(status, Mapping):
        connected = status.get("connected")
        age = status.get("frame_age_seconds")
        error = status.get("last_error")
        count = status.get("frames_read")
    else:
        connected = status.connected
        age = getattr(status, "frame_age_seconds", None)
        error = status.last_error
        count = status.frames_read
    if not connected:
        return "offline"
    # Legacy status responses may omit age. Preserve their original retry rules.
    if age is not None and (frame_age_seconds(age) is None or age >= STALE_SECONDS):
        return "stale"
    if error:
        return "error"
    if count is not None and count <= 0:
        return "waiting"
    return "online"
