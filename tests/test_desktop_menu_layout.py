from __future__ import annotations

# The Qt platform must be selected before importing PySide6-backed modules.
# ruff: noqa: E402, I001

import os
from collections.abc import Iterator
from types import SimpleNamespace
from unittest.mock import Mock

import pytest


os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
pytest.importorskip("PySide6", reason="PySide6 is required for desktop menu tests")

from PySide6 import QtGui, QtWidgets

from laser_aligner.desktop.main_window import E3MainWindow
from laser_aligner.project import DEFAULT_IMPORTER_REGISTRY
from tests.test_desktop_job_async import _dispose, _window


@pytest.fixture(scope="module")
def qt_application() -> Iterator[QtWidgets.QApplication]:
    application = QtWidgets.QApplication.instance() or QtWidgets.QApplication([])
    yield application
    application.processEvents()


class _MenuHarness(QtWidgets.QMainWindow):
    _create_actions = E3MainWindow._create_actions
    _create_menus = E3MainWindow._create_menus
    _undo_edit = E3MainWindow._undo_edit
    _redo_edit = E3MainWindow._redo_edit

    def __init__(self) -> None:
        super().__init__()

        def no_op(*_args: object, **_kwargs: object) -> None:
            return None

        self.history = SimpleNamespace(undo=no_op, redo=no_op)
        self.workspace = SimpleNamespace(
            sketch_draft_active=False,
            select_objects=no_op,
            fit_work_area=no_op,
            fit_selection=no_op,
            zoom_in=no_op,
            zoom_out=no_op,
            set_snap_enabled=no_op,
        )
        self.controller = SimpleNamespace(
            retry_camera_image=no_op,
            capture_for_placement=no_op,
            emergency_stop=no_op,
        )
        for callback_name in (
            "new_project",
            "open_project",
            "save_project",
            "save_current_as_template",
            "import_file",
            "assign_parts",
            "delete_selection",
            "duplicate_selection",
            "group_selection",
            "ungroup_selection",
            "align_selection",
            "distribute_selection",
            "reorder_selection",
            "_activate_selection_tool",
            "add_rectangle",
            "add_ellipse",
            "add_line",
            "add_text",
            "open_grid_template_designer",
            "open_trace_panel",
            "open_template_panel",
            "open_machine_manager",
            "open_machine_setup",
            "generate_toolpath",
            "show_job_preview",
            "export_gcode",
            "_toggle_maximized",
            "_reset_window_size",
            "_reset_workspace_layout",
            "_precision_placement_changed",
            "show_about",
        ):
            setattr(self, callback_name, no_op)
        self._create_actions()
        self._create_menus()


def _top_level_menu(window: QtWidgets.QMainWindow, label: str) -> QtWidgets.QMenu:
    matches = [
        action.menu()
        for action in window.menuBar().actions()
        if action.text().replace("&", "") == label
    ]
    assert len(matches) == 1
    assert matches[0] is not None
    return matches[0]


def test_file_menu_and_toolbar_share_one_direct_import_picker(
    qt_application: QtWidgets.QApplication, tmp_path, monkeypatch
) -> None:
    window, errors, _notices = _window(tmp_path, monkeypatch)
    try:
        file_menu = _top_level_menu(window, "File")
        action = window.actions["import_file"]
        assert [
            entry for entry in file_menu.actions()
            if entry.text().replace("&", "").startswith("Import")
        ] == [action]
        assert action.menu() is None
        assert not action.icon().isNull()
        assert action.shortcuts() == [
            QtGui.QKeySequence("Ctrl+I"),
            QtGui.QKeySequence("Ctrl+Shift+I"),
        ]
        toolbar = window.findChild(QtWidgets.QToolBar, "fileToolbar")
        button = toolbar.widgetForAction(action)
        assert button.defaultAction() is action
        assert button.menu() is None

        picker = Mock(return_value=("", ""))
        monkeypatch.setattr(QtWidgets.QFileDialog, "getOpenFileName", picker)
        before = window.document.to_dict()
        action.trigger()
        picker.assert_called_once()
        parent, title, _directory, file_filter = picker.call_args.args
        assert parent is window and title == "Import"
        assert file_filter.startswith("Supported files (") and file_filter.endswith(")")
        patterns = file_filter.removeprefix("Supported files (").removesuffix(")").split()
        assert {pattern.casefold() for pattern in patterns} == {
            f"*{suffix}" for spec in DEFAULT_IMPORTER_REGISTRY.specs for suffix in spec.suffixes
        }
        filename = tmp_path / "House ornament.v2.SvG"
        filename.write_text(
            '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 20 20">'
            '<rect width="15" height="10"/></svg>',
            encoding="utf-8",
        )
        picker.return_value = (str(filename), "")
        review = Mock(return_value=False)
        monkeypatch.setattr("laser_aligner.desktop.main_window.review_import_manifest", review)
        button.click()
        assert picker.call_count == 2
        review.assert_called_once()
        manifest, parent = review.call_args.args
        assert manifest.importer_id == "svg" and manifest.ready_for_parse
        assert parent is window
        assert window.document.to_dict() == before
        assert not errors

        window._set_authoring_frozen(123, True)
        assert not action.isEnabled() and not button.isEnabled()
        window._set_authoring_frozen(123, False)
        assert action.isEnabled() and button.isEnabled()
    finally:
        _dispose(qt_application, window)


@pytest.mark.parametrize(
    ("suffix", "handler"),
    [
        (".sVg", "import_svg"),
        (".PNG", "import_image"),
        (".jpg", "import_image"),
        (".JpEg", "import_image"),
        (".bmp", "import_image"),
        (".lbrn", "import_lightburn"),
        (".LBRN2", "import_lightburn"),
        (".gc", "import_gcode"),
        (".GCODE", "import_gcode"),
        (".nc", "import_gcode"),
        (".TaP", "import_gcode"),
        (".e3laser", "show_error"),
        (".png.exe", "show_error"),
        (".pdf", "show_error"),
    ],
)
def test_import_uses_only_final_suffix_and_one_picker(monkeypatch, suffix, handler) -> None:
    filename = f"Christmas ornament ❶.v2{suffix}"
    picker = Mock(return_value=(filename, ""))
    monkeypatch.setattr(QtWidgets.QFileDialog, "getOpenFileName", picker)
    window = Mock()
    E3MainWindow.import_file(window)
    picker.assert_called_once()
    assert len(window.method_calls) == 1
    if handler == "show_error":
        assert "Unsupported file type" in window.show_error.call_args.args[0]
    else:
        getattr(window, handler).assert_called_once_with(filename)


def test_tools_menu_omits_left_sidebar_duplicates(qt_application):
    window = _MenuHarness()
    menu = _top_level_menu(window, "Tools")
    assert menu.actions() == [window.actions[key] for key in (
        "refresh_camera", "capture_placement", "machine_manager", "machine_setup",
    )]
    for key in ("rectangle", "ellipse", "line", "text", "trace_objects", "template_alignment"):
        assert not window.actions[key].shortcut().isEmpty()
    window.close()
