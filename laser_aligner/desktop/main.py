from __future__ import annotations

import argparse
import os
import sys
import time
from collections.abc import Callable
from pathlib import Path
from typing import Any

from ..identity import (
    APPLICATION_NAME,
    application_version,
    configure_windows_app_user_model_id,
)
from .qt import PYSIDE6_IMPORT_ERROR, require_qt
from .startup_error import report_frozen_desktop_import_error


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="e3-positioning-system",
        description="Native E3 camera-assisted laser workspace",
    )
    parser.add_argument(
        "--config",
        type=Path,
        default=None,
        help="JSON configuration file; defaults to config/local.json when present",
    )
    return parser


def _default_config() -> Path | None:
    project_root = Path(__file__).resolve().parents[2]
    local = project_root / "config" / "local.json"
    if local.exists():
        return local
    default = project_root / "config" / "default.json"
    return default if default.exists() else None


def configure_application_identity(application: Any) -> None:
    application.setApplicationName(APPLICATION_NAME)
    # X11 appends a non-empty application display name to native window titles.
    # Each E3 window supplies its own complete caption, so leave this empty to
    # avoid a second "— E3 Positioning System" suffix in the title bar.
    application.setApplicationDisplayName("")
    application.setApplicationVersion(application_version())


def _recovery_config_destination(
    config: Path,
    *,
    preserved_user_config: Path,
    explicit_config: bool,
) -> Path:
    """Keep explicit configs in place; move legacy fallbacks to durable state."""

    config = Path(config).expanduser().resolve()
    preserved = Path(preserved_user_config).expanduser().resolve()
    if explicit_config or config == preserved or preserved.is_file():
        return config
    return preserved


def _prepare_runtime_startup(
    config: Path,
    *,
    preserved_user_config: Path,
    explicit_config: bool,
    first_run_runner: Callable[[Path], Any],
    recovery_inspector: Callable[[Path], Any],
    recovery_runner: Callable[[Any], Any],
    before_runtime: Callable[[], None],
    runtime_factory: Callable[[Path], Any],
    prepare_home: Callable[[Path], None] | None = None,
) -> tuple[Any, bool] | None:
    """Complete every required setup transaction before runtime construction."""

    open_machine_setup = False
    needs_first_run = not explicit_config and config.name == "default.json"
    if needs_first_run and preserved_user_config.is_file():
        config = preserved_user_config
        needs_first_run = False

    recovery = recovery_inspector(config)
    if recovery is None and needs_first_run:
        first_run = first_run_runner(config)
        if first_run is None:
            return None
        config = Path(first_run.config_path)
        open_machine_setup = bool(first_run.open_machine_setup)
        recovery = recovery_inspector(config)
    if recovery is not None:
        recovered = recovery_runner(recovery)
        if recovered is None:
            return None
        config = Path(recovered.config_path)
        open_machine_setup = bool(recovered.open_machine_setup)

    if prepare_home is not None:
        prepare_home(config)
    before_runtime()
    return runtime_factory(config), open_machine_setup


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    arguments = parser.parse_args(argv)

    if PYSIDE6_IMPORT_ERROR is not None:
        if getattr(sys, "frozen", False):
            report_frozen_desktop_import_error(PYSIDE6_IMPORT_ERROR)
            return 2
        print(
            "PySide6 is not installed.\n"
            "Install the native desktop dependencies with:\n\n"
            '  python -m pip install -e ".[desktop]"\n',
            file=sys.stderr,
        )
        return 2

    QtCore, QtGui, QtWidgets = require_qt()
    try:
        from ..core import CoreRuntime
        from ..deployment import read_bridge_token, resolve_launch_profile, user_config_path
        from ..first_run import inspect_simulator_recovery
        from .controller import DESKTOP_SHUTDOWN_TIMEOUT_SECONDS
        from .dialogs import install_modal_dialog_first_paint_fix
        from .first_run import (
            install_first_run_menu,
            run_first_run_setup,
            run_simulator_recovery,
        )
        from .home_sync import HomeSyncMonitor
        from .main_window import E3MainWindow
        from .shutdown import arm_process_exit_watchdog
        from .theme import apply_dark_theme
        from .update_ui import install_update_menu
    except ImportError as exc:
        if not getattr(sys, "frozen", False):
            raise
        report_frozen_desktop_import_error(exc)
        return 2

    configure_windows_app_user_model_id()
    application = QtWidgets.QApplication([sys.argv[0]])
    configure_application_identity(application)
    application.setOrganizationName("E3")
    application.setOrganizationDomain("local.e3-positioning-system")
    apply_dark_theme(application)
    install_modal_dialog_first_paint_fix(application)

    config = arguments.config
    explicit_config = config is not None
    from ..state_scope import prepare_runtime_state

    try:
        prepare_runtime_state(config)
        if config is None:
            config = resolve_launch_profile().config_path

        def configure_bridge_token() -> None:
            token = read_bridge_token()
            if token:
                os.environ["E3_BRIDGE_TOKEN"] = token

        preserved_config = user_config_path()

        def inspect_recovery(prepared_config: Path) -> Any:
            return inspect_simulator_recovery(
                prepared_config,
                replacement_config_path=_recovery_config_destination(
                    prepared_config,
                    preserved_user_config=preserved_config,
                    explicit_config=explicit_config,
                ),
            )

        home = HomeSyncMonitor()
        prepared = _prepare_runtime_startup(
            Path(config),
            preserved_user_config=preserved_config,
            explicit_config=explicit_config,
            first_run_runner=run_first_run_setup,
            recovery_inspector=inspect_recovery,
            recovery_runner=run_simulator_recovery,
            prepare_home=home.prepare,
            before_runtime=configure_bridge_token,
            runtime_factory=lambda prepared_config: CoreRuntime.from_config(
                prepared_config,
                hardware_enabled=True,
                laser_lockout=False,
            ),
        )
    except Exception as exc:
        QtWidgets.QMessageBox.critical(
            None,
            "E3 Positioning System",
            f"Could not load the configuration:\n{exc}",
        )
        return 1
    if prepared is None:
        return 0
    runtime, open_first_run_machine_setup = prepared

    window = E3MainWindow(runtime)
    from ..state_scope import record_runtime_startup

    record_runtime_startup()
    watchdog_armed = False

    def arm_watchdog_once(deadline: float) -> None:
        nonlocal watchdog_armed
        if watchdog_armed:
            return
        watchdog_armed = True
        arm_process_exit_watchdog(deadline)

    def prepare_direct_application_quit() -> None:
        if watchdog_armed:
            return
        deadline = time.monotonic() + DESKTOP_SHUTDOWN_TIMEOUT_SECONDS
        arm_watchdog_once(deadline)
        window.controller.begin_shutdown(deadline)

    window.shutdownStarted.connect(arm_watchdog_once)
    install_update_menu(window)
    install_first_run_menu(window)
    home.install(window)
    application.aboutToQuit.connect(prepare_direct_application_quit)
    application.aboutToQuit.connect(window.controller.stop)
    window.show()
    if open_first_run_machine_setup:
        QtCore.QTimer.singleShot(500, lambda: window.open_machine_setup(0))
    return int(application.exec())


if __name__ == "__main__":
    raise SystemExit(main())
