"""Observe the real Windows bundle's first-run window in a disposable profile.

This deliberately supplies no E3 configuration or state override. It exercises
the same packaged entry point as a new download, cancels setup through WM_CLOSE,
and repeats with the state left by that canceled launch. It never completes
setup, selects a machine, or operates hardware.
"""

from __future__ import annotations

import argparse
import ctypes
import hashlib
import json
import math
import os
import subprocess
import sys
import tempfile
import time
from collections.abc import Mapping
from ctypes import wintypes
from pathlib import Path

WIZARD_TITLE = "E3 First-Run Setup"


class Windows:
    """Only inspect and close visible top-level windows of our exact child."""

    def __init__(self) -> None:
        if sys.platform != "win32":
            raise RuntimeError("Frozen first-launch verification requires Windows")
        self.api = ctypes.WinDLL("user32", use_last_error=True)
        self.callback_type = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
        signatures = {
            "EnumWindows": ([self.callback_type, wintypes.LPARAM], wintypes.BOOL),
            "IsWindowVisible": ([wintypes.HWND], wintypes.BOOL),
            "GetWindowThreadProcessId": ([wintypes.HWND, ctypes.POINTER(wintypes.DWORD)], wintypes.DWORD),
            "GetWindowTextLengthW": ([wintypes.HWND], ctypes.c_int),
            "GetWindowTextW": ([wintypes.HWND, wintypes.LPWSTR, ctypes.c_int], ctypes.c_int),
            "PostMessageW": ([wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM], wintypes.BOOL),
        }
        for name, (arguments, result) in signatures.items():
            function = getattr(self.api, name)
            function.argtypes = arguments
            function.restype = result

    def visible(self, pid: int) -> list[tuple[int, str]]:
        windows = []

        def collect(handle, _parameter):
            owner = wintypes.DWORD()
            self.api.GetWindowThreadProcessId(handle, ctypes.byref(owner))
            if owner.value == pid and self.api.IsWindowVisible(handle):
                length = self.api.GetWindowTextLengthW(handle)
                buffer = ctypes.create_unicode_buffer(length + 1)
                self.api.GetWindowTextW(handle, buffer, len(buffer))
                if buffer.value:
                    windows.append((int(handle), buffer.value))
            return True

        if not self.api.EnumWindows(self.callback_type(collect), 0):
            raise ctypes.WinError(ctypes.get_last_error())
        return windows

    def close(self, handle: int, pid: int) -> None:
        owner = wintypes.DWORD()
        self.api.GetWindowThreadProcessId(handle, ctypes.byref(owner))
        if owner.value != pid:
            raise RuntimeError("First-run window no longer belongs to the launched process")
        if not self.api.PostMessageW(handle, 0x0010, 0, 0):  # WM_CLOSE: cancel QWizard.
            raise ctypes.WinError(ctypes.get_last_error())


def clean_environment(profile: Path, inherited: Mapping[str, str]) -> dict[str, str]:
    """Redirect native profile roots without bypassing normal E3 state setup."""
    environment = {
        key: value for key, value in inherited.items()
        if not key.upper().startswith(("E3_", "_PYI_", "PYTHON", "QT_"))
        and key.upper() != "_MEIPASS2"
    }
    roots = {
        "LOCALAPPDATA": profile / "AppData" / "Local",
        "APPDATA": profile / "AppData" / "Roaming",
        "USERPROFILE": profile,
        "HOME": profile,
        "XDG_DATA_HOME": profile / "xdg-data",
        "TEMP": profile / "Temp",
        "TMP": profile / "Temp",
    }
    for key, path in roots.items():
        path.mkdir(parents=True, exist_ok=True)
        environment[key] = str(path)
    environment["HOMEDRIVE"] = profile.drive
    environment["HOMEPATH"] = str(profile)[len(profile.drive):]
    environment["QT_QPA_PLATFORM"] = "windows"
    return environment


def stop_child(process: subprocess.Popen) -> None:
    """On a failure, terminate only the process tree created by this probe."""
    if process.poll() is not None:
        return
    if sys.platform == "win32":
        try:
            subprocess.run(
                ["taskkill", "/PID", str(process.pid), "/T", "/F"],
                check=False, timeout=10, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            )
        except (OSError, subprocess.TimeoutExpired):
            process.kill()
    else:  # Portable injected-process tests; the CLI rejects non-Windows hosts.
        process.kill()
    try:
        process.wait(timeout=10)
    except subprocess.TimeoutExpired:
        process.kill()
        process.wait(timeout=5)


def observe_launch(
    exe: Path, profile: Path, environment: Mapping[str, str], windows: Windows,
    timeout_seconds: float,
) -> dict[str, object]:
    started = time.monotonic()
    process = subprocess.Popen(
        [str(exe)], cwd=profile, env=dict(environment), stdin=subprocess.DEVNULL,
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    try:
        while time.monotonic() - started < timeout_seconds:
            if process.poll() is not None:
                raise RuntimeError(f"E3 exited before first-run setup appeared (exit {process.returncode})")
            visible = windows.visible(process.pid)
            unexpected = [title for _handle, title in visible if title != WIZARD_TITLE]
            if unexpected:
                raise RuntimeError(f"E3 opened an unexpected window before setup: {unexpected!r}")
            for handle, title in visible:
                if title == WIZARD_TITLE:
                    elapsed = time.monotonic() - started
                    windows.close(handle, process.pid)
                    returncode = process.wait(timeout=15)
                    if returncode != 0:
                        raise RuntimeError(f"Canceling first-run setup returned exit {returncode}")
                    return {
                        "window_title": title, "startup_seconds": round(elapsed, 3),
                        "cancel_exit_code": returncode,
                    }
            time.sleep(0.1)
        raise RuntimeError(f"E3 did not show first-run setup within {timeout_seconds:g} seconds")
    finally:
        stop_child(process)


def verify(exe: Path, *, timeout_seconds: float = 60) -> dict[str, object]:
    if not math.isfinite(timeout_seconds) or timeout_seconds <= 0:
        raise ValueError("First-launch timeout must be a positive finite number")
    exe = exe.resolve(strict=True)
    if exe.suffix.lower() != ".exe" or not exe.is_file():
        raise ValueError("First-launch verification requires the built E3.exe")
    bundle = exe.parent
    if not (bundle / "config" / "default.json").is_file():
        raise ValueError("The bundle has no default configuration template")
    if (bundle / "config" / "network-local.json").exists():
        raise ValueError("First-launch verification requires an unseeded public bundle")
    metadata = json.loads((bundle / "build-info.json").read_text(encoding="utf-8"))
    windows = Windows()
    with tempfile.TemporaryDirectory(prefix="e3-first-launch-") as temporary:
        profile = Path(temporary).resolve() / "profile"
        environment = clean_environment(profile, os.environ)
        launches = []
        for _ in range(2):
            launches.append(observe_launch(exe, profile, environment, windows, timeout_seconds))
            if any(profile.rglob("network-local.json")):
                raise RuntimeError("Canceled setup unexpectedly saved a machine configuration")
        scopes = list((profile / "AppData" / "Local").rglob("state-scope.json"))
        if len(scopes) != 1:
            raise RuntimeError(f"Expected one installed-build state scope, observed {len(scopes)}")
        scope = json.loads(scopes[0].read_text(encoding="utf-8"))
        if scope.get("build_revision") != metadata.get("revision"):
            raise RuntimeError("First launch prepared state for an unexpected build revision")
    return {
        "status": "passed", "canonical_exe_launched": True,
        "exe_sha256": hashlib.sha256(exe.read_bytes()).hexdigest(),
        "build_info": metadata, "launches": launches,
        "setup_completed": False, "machine_configuration_created": False,
        "disposable_profile_removed": True,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--exe", type=Path, required=True)
    parser.add_argument("--report", type=Path, required=True)
    parser.add_argument("--timeout-seconds", type=float, default=60)
    arguments = parser.parse_args()
    try:
        result = verify(arguments.exe, timeout_seconds=arguments.timeout_seconds)
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as exc:
        result = {"status": "failed", "error": str(exc)}
        arguments.report.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
        raise SystemExit(f"Frozen first-launch verification failed: {exc}") from exc
    arguments.report.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print("Verified the frozen E3 first-run window, cancellation and setup on relaunch")


if __name__ == "__main__":
    main()
