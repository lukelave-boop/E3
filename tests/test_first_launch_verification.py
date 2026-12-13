from __future__ import annotations

import importlib.util
import json
import os
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def verifier():
    spec = importlib.util.spec_from_file_location("first_launch_verifier", ROOT / "packaging/verify_first_launch.py")
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_clean_profile_does_not_inherit_state_tokens_python_or_qt_overrides(verifier, tmp_path):
    inherited = {
        "LOCALAPPDATA": "old-local", "USERPROFILE": "old-home", "PATH": "system-path",
        "E3_CONFIG_PATH": "configured.json", "e3_bridge_token": "old-token",
        "E3_STATE_ORIGINAL_ENV": "old-profile", "PYTHONPATH": "source-checkout",
        "_PYI_APPLICATION_HOME_DIR": "other-bundle", "_MEIPASS2": "other-bundle",
        "QT_QPA_PLATFORM": "offscreen", "QT_PLUGIN_PATH": "other-qt",
    }
    original = dict(inherited)
    profile = tmp_path / "empty-profile"
    result = verifier.clean_environment(profile, inherited)
    assert inherited == original
    assert not any(key.upper().startswith(("E3_", "_PYI_", "PYTHON")) for key in result)
    assert "_MEIPASS2" not in result and "QT_PLUGIN_PATH" not in result
    assert result["QT_QPA_PLATFORM"] == "windows" and result["PATH"] == "system-path"
    for name in ("LOCALAPPDATA", "APPDATA", "HOME", "USERPROFILE", "TEMP", "TMP", "XDG_DATA_HOME"):
        assert Path(result[name]).is_relative_to(profile)
        assert Path(result[name]).is_dir()
    assert not list(profile.rglob("*.json"))


@pytest.fixture
def launched(verifier, monkeypatch):
    class Child:
        pid = 4271
        returncode = None
        killed = False

        def poll(self):
            return self.returncode

        def wait(self, timeout):
            assert timeout > 0
            self.returncode = 0
            return self.returncode

        def kill(self):
            self.killed = True
            self.returncode = -9

    child = Child()
    calls = []

    def start(arguments, **options):
        calls.append((arguments, options))
        return child

    monkeypatch.setattr(verifier.subprocess, "Popen", start)
    monkeypatch.setattr(verifier.time, "sleep", lambda _seconds: None)
    return child, calls


def test_observe_launch_closes_only_exact_child_wizard(verifier, launched, tmp_path):
    child, calls = launched
    observations = iter([[], [(73, verifier.WIZARD_TITLE)]])
    closed = []
    windows = SimpleNamespace(
        visible=lambda pid: next(observations) if pid == child.pid else pytest.fail("wrong PID"),
        close=lambda handle, pid: closed.append((handle, pid)),
    )
    result = verifier.observe_launch(tmp_path / "E3.exe", tmp_path, {"LOCALAPPDATA": "private"}, windows, 1)
    assert result["window_title"] == verifier.WIZARD_TITLE and result["cancel_exit_code"] == 0
    assert closed == [(73, child.pid)] and not child.killed
    assert calls[0][0] == [str(tmp_path / "E3.exe")]
    assert calls[0][1]["env"] == {"LOCALAPPDATA": "private"}
    assert calls[0][1]["cwd"] == tmp_path


@pytest.mark.parametrize("failure", ["configuration-error", "early-exit", "timeout", "cancel-failure"])
def test_failed_smoke_never_passes_and_cleans_up_its_child(verifier, launched, monkeypatch, tmp_path, failure):
    child, _calls = launched
    windows = SimpleNamespace(visible=lambda _pid: [], close=lambda *_args: None)
    if failure == "configuration-error":
        windows.visible = lambda _pid: [(75, "E3 Positioning System")]
    elif failure == "early-exit":
        child.returncode = 1
    elif failure == "timeout":
        ticks = iter([0, 2])
        monkeypatch.setattr(verifier.time, "monotonic", lambda: next(ticks))
    else:
        windows.visible = lambda _pid: [(73, verifier.WIZARD_TITLE)]

        def wait(timeout):
            if not child.killed:
                raise subprocess.TimeoutExpired("E3.exe", timeout)
            return child.returncode

        child.wait = wait
    # Tests must never invoke taskkill against the operating system.
    stopped = []

    def stop(process):
        stopped.append(process)
        if process.poll() is None:
            process.kill()

    monkeypatch.setattr(verifier, "stop_child", stop)
    with pytest.raises((RuntimeError, subprocess.TimeoutExpired)):
        verifier.observe_launch(tmp_path / "E3.exe", tmp_path, {}, windows, 1)
    assert stopped == [child]
    assert child.killed == (failure != "early-exit")


def test_windows_cleanup_targets_only_created_process_tree(verifier, launched, monkeypatch):
    child, _calls = launched
    commands = []
    monkeypatch.setattr(verifier.sys, "platform", "win32")
    monkeypatch.setattr(verifier.subprocess, "run", lambda argv, **kwargs: commands.append((argv, kwargs)))
    verifier.stop_child(child)
    assert commands[0][0] == ["taskkill", "/PID", str(child.pid), "/T", "/F"]
    assert commands[0][1]["timeout"] == 10


def test_cleanup_still_kills_child_if_taskkill_cannot_run(verifier, launched, monkeypatch):
    child, _calls = launched
    monkeypatch.setattr(verifier.sys, "platform", "win32")

    def fail(*_args, **_kwargs):
        raise subprocess.TimeoutExpired("taskkill", 10)

    monkeypatch.setattr(verifier.subprocess, "run", fail)
    verifier.stop_child(child)
    assert child.killed


@pytest.fixture
def public_bundle(tmp_path):
    bundle = tmp_path / "bundle"
    (bundle / "config").mkdir(parents=True)
    (bundle / "config" / "default.json").write_text("{}", encoding="utf-8")
    (bundle / "build-info.json").write_text(json.dumps({"revision": "a" * 40}), encoding="utf-8")
    exe = bundle / "E3.exe"
    exe.write_bytes(b"inert fixture; never launch")
    return exe


def test_verify_reuses_canceled_profile_and_removes_it(verifier, public_bundle, monkeypatch):
    monkeypatch.setattr(verifier, "Windows", lambda: object())
    profiles = []
    original_environment = dict(os.environ)

    def observe(exe, profile, environment, _windows, timeout):
        assert exe == public_bundle and timeout == 60
        profiles.append(profile)
        assert not any(key.startswith("E3_") for key in environment)
        scope = Path(environment["LOCALAPPDATA"]) / "E3 Positioning System" / "state-scopes" / "installed" / "build"
        marker = scope / "state-scope.json"
        assert marker.exists() == (len(profiles) == 2)
        scope.mkdir(parents=True, exist_ok=True)
        marker.write_text(json.dumps({"build_revision": "a" * 40}), encoding="utf-8")
        return {"window_title": verifier.WIZARD_TITLE, "cancel_exit_code": 0}

    monkeypatch.setattr(verifier, "observe_launch", observe)
    result = verifier.verify(public_bundle)
    assert result["status"] == "passed" and len(result["launches"]) == 2
    assert result["canonical_exe_launched"] and result["disposable_profile_removed"]
    assert not result["setup_completed"] and not result["machine_configuration_created"]
    assert profiles[0] == profiles[1] and not profiles[0].exists()
    assert dict(os.environ) == original_environment


def test_verify_rejects_seeded_bundle_before_launch(verifier, public_bundle, monkeypatch):
    (public_bundle.parent / "config" / "network-local.json").write_text("{}", encoding="utf-8")
    monkeypatch.setattr(verifier, "Windows", lambda: pytest.fail("must not initialize or launch"))
    with pytest.raises(ValueError, match="unseeded"):
        verifier.verify(public_bundle)


def test_failed_probe_removes_profile_and_rejects_accidental_setup(verifier, public_bundle, monkeypatch):
    monkeypatch.setattr(verifier, "Windows", lambda: object())
    profiles = []

    def observe(_exe, profile, _environment, _windows, _timeout):
        profiles.append(profile)
        (profile / "network-local.json").write_text("{}", encoding="utf-8")
        return {}

    monkeypatch.setattr(verifier, "observe_launch", observe)
    with pytest.raises(RuntimeError, match="unexpectedly saved"):
        verifier.verify(public_bundle)
    assert len(profiles) == 1 and not profiles[0].exists()


@pytest.mark.parametrize("timeout", [0, -1, float("inf"), float("nan")])
def test_invalid_timeout_is_rejected_before_launch(verifier, public_bundle, timeout):
    with pytest.raises(ValueError, match="positive finite"):
        verifier.verify(public_bundle, timeout_seconds=timeout)


@pytest.mark.skipif(sys.platform == "win32", reason="Non-Windows rejection contract")
def test_non_windows_cannot_claim_real_gui_verification(verifier, public_bundle):
    with pytest.raises(RuntimeError, match="requires Windows"):
        verifier.verify(public_bundle)
