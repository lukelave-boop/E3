"""Desktop placement over an imported bitmap and a complete sketch reopen cycle."""

# ruff: noqa: E402
import os

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
pytest.importorskip("PySide6")

from PySide6 import QtCore, QtGui, QtTest, QtWidgets

from laser_aligner.project import ObjectKind
from laser_aligner.project.image_outline import validate_outline_metadata
from tests import test_desktop_sketch_flow as flow

editor = flow.editor


def test_drawing_over_a_bitmap_does_not_attach_guides_to_the_image(editor, tmp_path, monkeypatch):
    image_file = tmp_path / "artwork.png"
    artwork = QtGui.QImage(64, 32, QtGui.QImage.Format.Format_RGB32)
    artwork.fill(QtGui.QColor("#45588A"))
    assert artwork.save(str(image_file), "PNG")
    monkeypatch.setattr("laser_aligner.desktop.main_window.review_import_manifest", lambda *_: True)
    monkeypatch.setattr(editor, "show_error", pytest.fail)
    editor.import_image(str(image_file))
    doc, view = editor.document, editor.workspace
    bitmap, = doc.objects
    assert bitmap.kind is ObjectKind.IMAGE
    assert not view._items_by_id[bitmap.id]._raster_image.isNull()
    original = bitmap.to_dict()
    output_ids = [item.id for item in doc.visible_output_objects()]
    view.fit_work_area()
    x, y = bitmap.transform.x_mm, bitmap.transform.y_mm
    editor.actions["ellipse"].trigger()
    flow.place_center(view, (x + 16, y), 6)
    editor.actions["center_rectangle"].trigger()
    flow.place_center(view, (x, y), 60, 30)
    editor.actions["ellipse"].trigger()
    flow.place_center(view, (x, y), 6)
    editor.actions["select_tool"].trigger()

    _, independent, rect, linked = doc.objects
    assert independent.is_sketch_circle and independent.sketch_center_id is None
    assert independent.transform.x_mm == x + 16
    assert rect.kind is ObjectKind.RECTANGLE and rect.sketch_center_id is None
    assert linked.is_sketch_circle and linked.sketch_center_id == rect.id
    assert all(item.is_sketch_guide and validate_outline_metadata(item) is None for item in doc.objects[1:])
    assert bitmap.to_dict() == original
    guides = [item.to_dict() for item in doc.objects[1:]]

    view.select_objects([bitmap.id])
    editor.context_bar.x_spin.setValue(x + 12)
    editor.context_bar.x_spin.editingFinished.emit()
    assert bitmap.transform.x_mm == x + 12
    assert [item.to_dict() for item in doc.objects[1:]] == guides
    assert [item.id for item in doc.visible_output_objects()] == output_ids
    assert editor.last_job is None and not editor.runtime.context.machine.status()["armed"]


def test_reopen_desktop_project_then_drag_rectangle_and_undo_redo(editor, tmp_path, monkeypatch):
    path = tmp_path / "linked.e3laser"
    monkeypatch.setattr(QtWidgets.QFileDialog, "getSaveFileName", lambda *_a, **_kw: (str(path), ""))
    monkeypatch.setattr(QtWidgets.QFileDialog, "getOpenFileName", lambda *_a, **_kw: (str(path), ""))
    monkeypatch.setattr(editor, "show_error", pytest.fail)
    rect_id, hole_id = flow.draw_pair(editor)
    original = editor.document
    assert editor.save_project()
    assert editor.history.is_clean and path.is_file()
    editor.new_project()
    assert not editor.document.objects
    editor.open_project()
    doc, view = editor.document, editor.workspace
    assert doc is not original and doc.id == original.id and editor.project_path == path
    assert editor.history.depth == 0 and doc.visible_output_objects() == []
    rect, hole = doc.get_object(rect_id), doc.get_object(hole_id)
    assert rect.is_sketch_guide and hole.is_sketch_guide and hole.is_sketch_circle
    assert hole.sketch_center_id == rect_id
    before, hole_before = rect.transform.copy(), hole.transform.copy()
    view.select_objects([rect_id])
    view.fit_work_area()
    handle = view._object_transform_overlay.resize_handles["top_right"]
    start = view.mapFromScene(handle.scenePos())
    end = view.mapFromScene(view.workspace_scene.machine_to_scene(before.x_mm + 80, before.y_mm + 20))
    QtTest.QTest.mousePress(view.viewport(), QtCore.Qt.MouseButton.LeftButton, pos=start)
    QtTest.QTest.mouseMove(view.viewport(), end, 20)
    QtTest.QTest.mouseRelease(view.viewport(), QtCore.Qt.MouseButton.LeftButton, pos=end)

    resized = before.copy(width_mm=120, x_mm=before.x_mm + 20)
    moved_hole = hole_before.copy(x_mm=resized.x_mm)
    assert editor.history.depth == 1 and not editor.history.is_clean
    assert rect.transform == resized and hole.transform == moved_hole
    assert hole.transform.width_mm == hole.transform.height_mm == 6
    editor.actions["undo"].trigger()
    assert editor.history.is_clean and rect.transform == before and hole.transform == hole_before
    editor.actions["redo"].trigger()
    assert rect.transform == resized and hole.transform == moved_hole
    assert hole.sketch_center_id == rect.id and doc.visible_output_objects() == []
    assert editor.last_job is None and not editor.runtime.context.machine.status()["armed"]
