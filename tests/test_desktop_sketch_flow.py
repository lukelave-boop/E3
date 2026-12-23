"""Desktop acceptance tests for centered sketch guides without hardware."""

# ruff: noqa: E402
import json
import os
from pathlib import Path

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
pytest.importorskip("PySide6")

from PySide6 import QtCore, QtTest, QtWidgets

from laser_aligner.core import CoreRuntime
from laser_aligner.desktop.main_window import E3MainWindow
from laser_aligner.project import LayerMode, SceneObject, load_project, save_project
from tests.test_desktop_material_recipes import _dispose, _wait_until


@pytest.fixture
def editor(tmp_path, monkeypatch):
    app = QtWidgets.QApplication.instance() or QtWidgets.QApplication([])
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path / "local"))
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path / "xdg"))
    cfg = json.loads((Path(__file__).parents[1] / "config/default.json").read_text())
    cfg["app"]["data_dir"] = str(tmp_path / "data")
    cfg["camera"]["autostart"] = False
    cfg["machine"].update(port="COM_TEST", allow_motion=False)
    path = tmp_path / "config.json"
    path.write_text(json.dumps(cfg))
    window = E3MainWindow(CoreRuntime.from_config(path, hardware_enabled=False))
    window.resize(1366, 768)
    window.show()
    try:
        _wait_until(app, lambda: window.runtime.running and not window.controller.has_active_tasks, timeout=15)
        window.workspace.fit_work_area()
        window.workspace.setFocus()
        app.processEvents()
        yield window
    finally:
        _dispose(app, window)
        # Do not let a later Qt test dispose this window and its child dialogs.
        app.sendPostedEvents(window, QtCore.QEvent.Type.DeferredDelete)


def place_center(view, center, *dimensions):
    point = view.mapFromScene(view.workspace_scene.machine_to_scene(*center))
    QtTest.QTest.mouseClick(view.viewport(), QtCore.Qt.MouseButton.LeftButton, pos=point)
    for dimension in dimensions:
        QtTest.QTest.keyClicks(view, str(dimension))
        QtTest.QTest.keyClick(view, QtCore.Qt.Key.Key_Return)


def draw_pair(window):
    view = window.workspace
    center = window.document.work_area.center
    before = window.document.revision
    window.actions["center_rectangle"].trigger()
    assert view.creation_tool == "center_rectangle"
    assert not window.document.objects and window.document.revision == before
    place_center(view, center, 80, 40)
    rect, = window.document.objects
    assert rect.is_sketch_guide
    assert (rect.transform.width_mm, rect.transform.height_mm) == pytest.approx((80, 40))
    assert window.context_bar.guide_button.isVisible()
    window.actions["ellipse"].trigger()
    assert window.actions["ellipse"].text() == "Circle"
    assert len(window.document.objects) == 1
    assert view.creation_tool == "circle"
    place_center(view, center, 6)
    rect, circle = window.document.objects
    assert view.creation_tool == "circle"
    assert circle.is_sketch_guide and circle.sketch_center_id == rect.id
    assert circle.transform.width_mm == circle.transform.height_mm == pytest.approx(6)
    assert window.history.depth == 2
    window.actions["select_tool"].trigger()
    return rect.id, circle.id


def test_draw_resize_reopen_undo_and_detach(editor, tmp_path):
    rect_id, circle_id = draw_pair(editor)
    doc = editor.document
    rect = doc.get_object(rect_id)
    initial = rect.transform.copy()
    editor.workspace.select_objects([rect_id])
    view = editor.workspace
    view.fit_work_area()
    handle = view._object_transform_overlay.resize_handles["top_right"]
    start = view.mapFromScene(handle.scenePos())
    end = view.mapFromScene(view.workspace_scene.machine_to_scene(initial.x_mm + 80, initial.y_mm + 20))
    QtTest.QTest.mousePress(view.viewport(), QtCore.Qt.MouseButton.LeftButton, pos=start)
    QtTest.QTest.mouseMove(view.viewport(), end, 20)
    QtTest.QTest.mouseRelease(view.viewport(), QtCore.Qt.MouseButton.LeftButton, pos=end)
    assert rect.transform == initial.copy(x_mm=initial.x_mm + 20, width_mm=120)
    moved = doc.get_object(circle_id).transform
    assert moved.x_mm == initial.x_mm + 20
    assert moved.y_mm == initial.y_mm
    assert moved.width_mm == moved.height_mm == pytest.approx(6)
    assert editor.history.undo()
    assert doc.get_object(circle_id).transform.x_mm == initial.x_mm
    assert editor.history.redo()
    path = save_project(doc, tmp_path / "linked.e3laser")
    restored = load_project(path)
    assert restored.get_object(circle_id).sketch_center_id == rect_id
    assert restored.get_object(circle_id).transform == moved

    editor.workspace.select_objects([circle_id])
    for panel in (editor.context_bar, editor.transform_panel):
        assert not panel.x_spin.isEnabled() and not panel.y_spin.isEnabled()
        assert not panel.height_spin.isVisible()
        assert panel.width_label.text() in {"Diameter", "Ø"}
    editor.context_bar.width_spin.setValue(7.5)
    editor.context_bar.width_spin.editingFinished.emit()
    circle = doc.get_object(circle_id)
    assert circle.transform.width_mm == circle.transform.height_mm == 7.5
    editor.transform_panel.width_spin.setValue(8.125)
    editor.transform_panel.width_spin.editingFinished.emit()
    assert circle.transform.width_mm == circle.transform.height_mm == 8.125
    assert not editor.transform_panel.detach_center.isHidden()
    editor.transform_panel.detach_center.click()
    assert circle.sketch_center_id is None and editor.context_bar.x_spin.isEnabled()
    assert editor.history.undo() and circle.sketch_center_id == rect_id
    assert not editor.runtime.context.machine.status()["armed"]


def test_guide_dropdown_uses_one_undo_step_and_keeps_other_guides(editor):
    rect_id, circle_id = draw_pair(editor)
    doc = editor.document
    layer_count = len(doc.layers)
    before = editor.history.depth
    editor.last_job = object()
    editor.last_job_revision = doc.revision
    for action, name, expected in zip(
        editor.context_bar.guide_button.menu().actions(),
        ("Raster", "Vector", "Cut"),
        (LayerMode.RASTER, LayerMode.LINE, LayerMode.LINE),
        strict=True,
    ):
        editor.workspace.select_objects([circle_id])
        action.trigger()
        assert editor.history.depth == before + 1
        circle = doc.get_object(circle_id)
        assert not circle.is_sketch_guide and circle.sketch_center_id == rect_id
        assert doc.get_object(rect_id).is_sketch_guide
        layer = doc.get_layer(circle.layer_id)
        assert layer.name.startswith(name) and layer.mode == expected
        assert not layer.output_enabled and layer.power_percent == 0
        assert editor.last_job is None
        assert editor.history.undo()
        assert len(doc.layers) == layer_count and doc.get_object(circle_id).is_sketch_guide
        assert editor.history.redo()
        assert not doc.get_object(circle_id).is_sketch_guide
        assert editor.history.undo()


def test_delete_during_dimension_entry_spares_the_retained_selection(editor):
    rect_id, _ = draw_pair(editor)
    view = editor.workspace
    view.select_objects([rect_id])
    editor.actions["ellipse"].trigger()
    place_center(view, editor.document.work_area.center)
    QtTest.QTest.keyClicks(view, "6")
    assert view.sketch_draft_active and view.selected_object_ids() == [rect_id]
    QtTest.QTest.keyClick(view, QtCore.Qt.Key.Key_Delete)
    editor.actions["delete"].trigger()
    assert editor.history.depth == 2
    QtTest.QTest.keyClicks(view, ".5")
    QtTest.QTest.keyClick(view, QtCore.Qt.Key.Key_Return)
    assert not view.sketch_draft_active
    _, _, circle = editor.document.objects
    assert circle.sketch_center_id == rect_id
    assert circle.transform.width_mm == pytest.approx(6.5)
    editor.actions["delete"].trigger()
    assert len(editor.document.objects) == 2


def test_panel_preserves_exact_center_and_unedited_dimensions(editor):
    rect_id, circle_id = draw_pair(editor)
    rect, circle = editor.document.objects
    x, y = 60.123456, 52.987654
    rect.transform = rect.transform.copy(x_mm=x, y_mm=y, height_mm=40.12345, rotation_deg=1.00021)
    rect.geometry["corner_radius_mm"] = 1.23456
    circle.transform = circle.transform.copy(x_mm=x, y_mm=y, width_mm=6.12345, height_mm=6.12345)
    circle.locked = True
    initial_rect, initial_circle = rect.transform.copy(), circle.transform.copy()
    editor._refresh_document([rect_id])
    panel = editor.transform_panel
    panel.width_spin.editingFinished.emit()
    assert editor.history.depth == 2
    panel.width_spin.setValue(95)
    panel.width_spin.editingFinished.emit()
    assert rect.transform == initial_rect.copy(width_mm=95)
    assert rect.geometry["corner_radius_mm"] == 1.23456
    assert circle.transform == initial_circle
    circle.locked = False
    editor._refresh_document([circle_id])
    assert editor.workspace.selected_object_ids() == [circle_id]
    panel.mirror_x.toggle()
    assert circle.transform == initial_circle.copy(mirror_x=True)


def test_locked_link_conflict_and_old_ellipses(editor):
    rect_id, circle_id = draw_pair(editor)
    doc = editor.document
    circle = doc.get_object(circle_id)
    circle.locked = True
    start = doc.get_object(rect_id).transform.copy()
    editor.workspace.select_objects([rect_id])
    editor._object_transform_committed(rect_id, start, start.copy(x_mm=start.x_mm + 10))
    assert doc.get_object(rect_id).transform == start
    assert circle.transform.x_mm == start.x_mm
    assert editor.history.depth == 2
    oval = SceneObject.ellipse(editor.active_layer_id, center=doc.work_area.center, width_mm=10, height_mm=5)
    doc.add_object(oval)
    editor._refresh_document([oval.id])
    assert not editor.context_bar.height_field.isHidden()
    assert not editor.transform_panel.height_spin.isHidden()
    assert editor.context_bar.width_label.text() in {"Width", "W"}
    assert not editor.context_bar.guide_button.isVisible()
    assert oval.transform.height_mm == 5
