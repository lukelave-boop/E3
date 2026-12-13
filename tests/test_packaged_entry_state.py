from __future__ import annotations

import importlib.util
import json
import os
import sys
from pathlib import Path
from types import ModuleType, SimpleNamespace

import pytest

from laser_aligner import deployment, state_scope, storage
from laser_aligner.identity import REVISION_ENVIRONMENT_VARIABLE, VERSION_ENVIRONMENT_VARIABLE

_ENTRY_ENVIRONMENT_KEYS = (
    "E3_USER_STATE_DIR", "E3_CONFIG_PATH", "E3_STATE_ISOLATED", "E3_DEV_TEST",
    "E3_BRIDGE_TOKEN", "E3_BRIDGE_TOKEN_FILE",
    REVISION_ENVIRONMENT_VARIABLE, VERSION_ENVIRONMENT_VARIABLE,
)


@pytest.mark.parametrize("explicit_token", [None, "explicit-process-token"])
@pytest.mark.parametrize("inherited_environment", [False, True])
def test_packaged_relaunch_reads_its_scoped_token_before_legacy_changes(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, explicit_token: str | None,
    inherited_environment: bool,
) -> None:
    for key in _ENTRY_ENVIRONMENT_KEYS:
        monkeypatch.setenv(key, f"inherited-{key}")
        if not inherited_environment:
            monkeypatch.delenv(key)
    before = {key: os.environ.get(key) for key in _ENTRY_ENVIRONMENT_KEYS}

    with monkeypatch.context() as launch_patch:
        _assert_packaged_relaunch(tmp_path, launch_patch, explicit_token)

    assert {key: os.environ.get(key) for key in _ENTRY_ENVIRONMENT_KEYS} == before


def _assert_packaged_relaunch(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, explicit_token: str | None,
) -> None:
    """Frozen startup must choose its independent state before token lookup."""
    legacy = tmp_path / "legacy"
    config = legacy / "config" / "network-local.json"
    config.parent.mkdir(parents=True)
    config.write_text(json.dumps({"app": {"data_dir": "../data"}}), encoding="utf-8")
    token_file = legacy / "secrets" / "bridge-token.txt"
    token_file.parent.mkdir()
    token_file.write_text("initial-legacy-token", encoding="utf-8")
    build = SimpleNamespace(version="0.8.1", revision="a" * 40)
    monkeypatch.setattr(deployment, "load_build_info", lambda: build)
    monkeypatch.setattr(deployment, "application_root", lambda: tmp_path / "bundle")
    monkeypatch.setattr(storage, "platform_user_data_dir", lambda: legacy)
    monkeypatch.setattr(state_scope, "platform_user_data_dir", lambda: legacy)
    monkeypatch.setattr(state_scope, "legacy_user_data_dir", lambda: tmp_path / "absent")
    monkeypatch.setattr(state_scope, "_runtime_publication", None)
    monkeypatch.setattr(sys, "frozen", True, raising=False)
    for key in _ENTRY_ENVIRONMENT_KEYS:
        # Register absent keys for undo before startup writes os.environ itself.
        monkeypatch.setenv(key, "")
        monkeypatch.delenv(key)

    state_scope.prepare_runtime_state()
    scoped_config = Path(os.environ["E3_CONFIG_PATH"])
    scoped_token = Path(os.environ["E3_USER_STATE_DIR"]) / "secrets" / "bridge-token.txt"
    scoped_token.write_text("this-installed-build-token", encoding="utf-8")
    token_file.write_text("changed-by-other-version", encoding="utf-8")
    before = {path: path.read_bytes() for path in (config, token_file, scoped_config, scoped_token)}
    for key in _ENTRY_ENVIRONMENT_KEYS:
        monkeypatch.delenv(key, raising=False)
    if explicit_token is not None:
        monkeypatch.setenv("E3_BRIDGE_TOKEN", explicit_token)

    calls = []
    desktop = ModuleType("laser_aligner.desktop.main")

    def desktop_main(arguments):
        calls.append(arguments)
        assert arguments == ["--config", str(scoped_config)]
        assert os.environ["E3_BRIDGE_TOKEN"] == (explicit_token or "this-installed-build-token")
        assert deployment.read_bridge_token() == (explicit_token or "this-installed-build-token")
        return 19

    desktop.main = desktop_main
    monkeypatch.setitem(sys.modules, "laser_aligner.desktop.main", desktop)
    entry = Path(__file__).resolve().parents[1] / "packaging" / "e3_entry.py"
    spec = importlib.util.spec_from_file_location("packaged_entry_state_test", entry)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)

    assert module.run() == 19
    assert len(calls) == 1
    assert os.environ[REVISION_ENVIRONMENT_VARIABLE] == build.revision
    assert os.environ[VERSION_ENVIRONMENT_VARIABLE] == build.version
    assert all(path.read_bytes() == contents for path, contents in before.items())


def test_packaged_clean_install_cancellation_setup_and_relaunch(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
) -> None:
    from laser_aligner.desktop.main import _prepare_runtime_startup, build_parser

    bundle = tmp_path / "bundle"
    template = bundle / "config" / "default.json"
    template.parent.mkdir(parents=True)
    template.write_text('{"app":{"data_dir":"../data"}}', encoding="utf-8")
    build = SimpleNamespace(version="0.8.60", revision="a" * 40)
    monkeypatch.setattr(deployment, "load_build_info", lambda: build)
    monkeypatch.setattr(deployment, "application_root", lambda: bundle)
    monkeypatch.setattr(state_scope, "platform_user_data_dir", lambda: tmp_path / "user")
    monkeypatch.setattr(state_scope, "legacy_user_data_dir", lambda: tmp_path / "absent")
    monkeypatch.setattr(state_scope, "_runtime_publication", None)
    monkeypatch.setattr(sys, "frozen", True, raising=False)
    entry = Path(__file__).resolve().parents[1] / "packaging" / "e3_entry.py"
    spec = importlib.util.spec_from_file_location("fresh_entry", entry)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    events: list[str] = []
    scopes: list[Path] = []

    def desktop_main(arguments):
        explicit = build_parser().parse_args(arguments).config
        saved = deployment.user_config_path()
        scopes.append(Path(os.environ["E3_USER_STATE_DIR"]))

        def wizard(path):
            events.append("wizard")
            assert path.name == "default.json" and saved.name == "network-local.json"
            assert not saved.exists()
            if len(events) == 1:
                return None
            saved.write_text('{"app":{"data_dir":"../data"}}', encoding="utf-8")
            return SimpleNamespace(config_path=saved, open_machine_setup=False)

        def runtime(path):
            assert path == saved and path.is_file()
            events.append("runtime")

        _prepare_runtime_startup(
            explicit or deployment.resolve_launch_profile().config_path,
            preserved_user_config=saved,
            explicit_config=explicit is not None,
            first_run_runner=wizard,
            recovery_inspector=lambda path: None,
            recovery_runner=lambda plan: pytest.fail("unexpected recovery"),
            before_runtime=lambda: None,
            runtime_factory=runtime,
        )
        if events == ["wizard"]:
            assert not saved.exists()
        return 0

    desktop = ModuleType("laser_aligner.desktop.main")
    desktop.main = desktop_main
    monkeypatch.setitem(sys.modules, "laser_aligner.desktop.main", desktop)
    for _ in range(3):
        for key in _ENTRY_ENVIRONMENT_KEYS:
            monkeypatch.setenv(key, "")
            monkeypatch.delenv(key)
        assert module.run() == 0
    assert events == ["wizard", "wizard", "runtime", "runtime"]
    assert len(scopes) == 3 and scopes[0] == scopes[1] == scopes[2]
    assert scopes[0].is_dir()


@pytest.mark.parametrize("config_name", ["default.json", "custom-machine.json"])
def test_packaged_explicit_configuration_remains_explicit(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, config_name: str,
) -> None:
    config = tmp_path / "operator" / "config" / config_name
    config.parent.mkdir(parents=True)
    contents = {"app": {"data_dir": "../data"}, "operator_choice": config_name}
    config.write_text(json.dumps(contents), encoding="utf-8")
    before = config.read_bytes()
    build = SimpleNamespace(version="0.8.60", revision="b" * 40)
    monkeypatch.setattr(deployment, "load_build_info", lambda: build)
    monkeypatch.setattr(deployment, "application_root", lambda: tmp_path / "bundle")
    monkeypatch.setattr(state_scope, "platform_user_data_dir", lambda: tmp_path / "user")
    monkeypatch.setattr(state_scope, "legacy_user_data_dir", lambda: tmp_path / "absent")
    monkeypatch.setattr(state_scope, "_runtime_publication", None)
    monkeypatch.setattr(sys, "frozen", True, raising=False)
    for key in _ENTRY_ENVIRONMENT_KEYS:
        monkeypatch.setenv(key, "")
        monkeypatch.delenv(key)
    monkeypatch.setenv("E3_CONFIG_PATH", str(config))
    calls = []

    def desktop_main(arguments):
        calls.append(arguments)
        selected = Path(os.environ["E3_CONFIG_PATH"])
        assert arguments == ["--config", str(selected)]
        assert selected.name == config_name
        assert json.loads(selected.read_text(encoding="utf-8"))["operator_choice"] == config_name
        assert selected == config.resolve()
        assert Path(os.environ["E3_USER_STATE_DIR"]).is_dir()
        return 23

    desktop = ModuleType("laser_aligner.desktop.main")
    desktop.main = desktop_main
    monkeypatch.setitem(sys.modules, "laser_aligner.desktop.main", desktop)
    entry = Path(__file__).resolve().parents[1] / "packaging" / "e3_entry.py"
    spec = importlib.util.spec_from_file_location("explicit_entry", entry)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    assert module.run() == 23
    assert len(calls) == 1
    assert config.read_bytes() == before
