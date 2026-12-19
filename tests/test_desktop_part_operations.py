"""Exercise part picking from desktop import through the saved job model."""
from __future__ import annotations

import os
import time

import cv2
import numpy as np
import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
pytest.importorskip("PySide6")
from PySide6 import QtCore, QtGui, QtTest, QtWidgets

from laser_aligner.config import LaserSettings
from laser_aligner.desktop.bitmap_parts import BitmapPartsDialog
from laser_aligner.desktop.vector_parts import VectorPartsDialog
from laser_aligner.desktop.workspace import ObjectGraphicsItem
from laser_aligner.project import (
    LayerMode,
    ObjectKind,
    ProjectDocument,
    SceneObject,
    generate_project_gcode,
    load_project,
    save_project,
)
from laser_aligner.project.image_edit import process_image
from tests.test_desktop_job_async import _dispose, _window


@pytest.fixture(scope="module")
def app():
    return QtWidgets.QApplication.instance() or QtWidgets.QApplication([])


@pytest.fixture
def window(app, tmp_path, monkeypatch):
    main, errors, notices = _window(tmp_path, monkeypatch)
    app.processEvents()
    monkeypatch.setattr("laser_aligner.desktop.main_window.review_import_manifest", lambda *_: True)
    try:
        yield main, errors, notices
    finally:
        # These tests replace exec(), so Qt never gets the normal modal event
        # loop that disposes child dialogs before their parent is closed.
        for dialog in (*main.findChildren(VectorPartsDialog), *main.findChildren(BitmapPartsDialog)):
            app.sendPostedEvents(dialog, QtCore.QEvent.Type.DeferredDelete)
        main.workspace.select_objects([])
        _dispose(app, main)
        app.sendPostedEvents(main, QtCore.QEvent.Type.DeferredDelete)


def _contours(layer):
    return SceneObject.path(layer, [
        {"points": [[0, 0], [80, 0], [80, 80], [0, 80]], "closed": True},
        {"points": [[10, 10], [30, 10], [30, 30], [10, 30]], "closed": True},
        {"points": [[40, 10], [60, 10], [60, 30], [40, 30]], "closed": True},
        {"points": [[10, 60], [50, 60]], "closed": False},
    ], center=(40, 40))


def test_click_contained_box_toggle_and_open_strokes(app):
    source = _contours("source")
    dialog = VectorPartsDialog([source])
    dialog.show()
    app.processEvents()
    view = dialog.view
    left = QtCore.Qt.MouseButton.LeftButton
    mod = QtCore.Qt.KeyboardModifier

    def click(x, y, modifiers=mod.NoModifier):
        QtTest.QTest.mouseClick(view.viewport(), left, modifiers, view.mapFromScene(x, -y))

    click(20, 20)
    assert dialog.selected == {(source.id, 1)}
    click(50, 20, mod.ShiftModifier)
    assert dialog.selected == {(source.id, 1), (source.id, 2)}
    click(20, 20, mod.ControlModifier)
    assert dialog.selected == {(source.id, 2)}
    QtTest.QTest.mousePress(view.viewport(), left, pos=view.mapFromScene(64, -33))
    QtTest.QTest.mouseMove(view.viewport(), view.mapFromScene(8, -7))
    QtTest.QTest.mouseRelease(view.viewport(), left, pos=view.mapFromScene(8, -7))
    assert dialog.selected == {(source.id, 1), (source.id, 2)}
    dialog.raster.click()
    assert set(dialog.assignments.values()) == {LayerMode.RASTER}
    assert dialog.apply.isEnabled()
    click(30, 60)
    assert dialog.selected == {(source.id, 3)}
    assert not dialog.raster.isEnabled() and not dialog.apply.isEnabled()
    assert "open" in dialog.status.text()
    dialog.vector.click()
    assert dialog.assignments[source.id, 3] is LayerMode.LINE
    click(30, 60)
    dialog.keep.click()
    assert (source.id, 3) not in dialog.assignments
    click(75, 70)
    assert dialog.selected == {(source.id, 0)}
    dialog.vector.click()
    assert dialog.assignments[source.id, 0] == LayerMode.LINE
    dialog.reset()
    assert dialog.assignments == {} and not dialog.apply.isEnabled()
    dialog.reject()
    dialog.deleteLater()
    app.sendPostedEvents(dialog, QtCore.QEvent.Type.DeferredDelete)


def test_mirrored_rotated_paths_match_canvas_and_separate_mixed_objects(app):
    project = ProjectDocument.new()
    item = _contours(project.active_layer_id)
    item.transform.mirror_x = True
    item.transform.rotation_deg = 61
    line = SceneObject.line(project.active_layer_id)
    ellipse = SceneObject.ellipse(project.active_layer_id)
    dialog = VectorPartsDialog([item, line, ellipse])
    graphic = ObjectGraphicsItem(item, project.get_layer(item.layer_id))
    part = dialog.view.parts[item.id, 1]
    assert part.path.contains(graphic.mapToScene(QtCore.QPointF(-20, 20)))
    dialog.select(set(dialog.view.parts))
    assert not dialog.raster.isEnabled()
    next(w for w in dialog.findChildren(QtWidgets.QPushButton) if w.text() == "Closed only").click()
    assert dialog.raster.isEnabled()
    assert (item.id, 3) not in dialog.selected
    assert (line.id, 0) not in dialog.selected
    assert (ellipse.id, 0) in dialog.selected
    dialog.reject()
    dialog.deleteLater()
    app.sendPostedEvents(dialog, QtCore.QEvent.Type.DeferredDelete)


@pytest.mark.parametrize("outcome", ["apply", "cancel", "stale"])
def test_svg_parts_from_file_picker_via_objects_button(window, tmp_path, monkeypatch, outcome):
    main, errors, notices = window
    path = tmp_path / "example.SVG"
    path.write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" width="70mm" height="60mm" viewBox="0 0 70 60">'
        '<rect x="3" y="3" width="60" height="50"/><rect x="12" y="12" width="12" height="20"/></svg>',
        encoding="utf8",
    )
    monkeypatch.setattr(QtWidgets.QFileDialog, "getOpenFileName", lambda *_: (str(path), ""))
    main.actions["import_file"].trigger()
    assert not errors and len(main.document.objects) == 1
    source = main.document.objects[0]
    old_layers = list(main.document.layers)
    depth = main.history.depth

    def review(dialog):
        if outcome == "cancel":
            return dialog.DialogCode.Rejected
        dialog.select({(source.id, 0)})
        dialog.vector.click()
        dialog.select({(source.id, 1)})
        dialog.raster.click()
        if outcome == "stale":
            main.document.touch()
        return dialog.DialogCode.Accepted

    monkeypatch.setattr(VectorPartsDialog, "exec", review)
    button = main.object_panel.findChild(QtWidgets.QToolButton, "assignPartsButton")
    assert button.defaultAction() is main.actions["assign_parts"]
    assert button.defaultAction().shortcut() == QtGui.QKeySequence("Ctrl+Shift+R")
    button.click()
    assert bool(errors) == (outcome == "stale"), errors
    if outcome == "apply":
        assert main.history.depth == depth + 1
        assert [layer.mode for layer in main.document.layers[-2:]] == [LayerMode.RASTER, LayerMode.LINE]
        assert all(not layer.output_enabled and layer.power_percent == 0 for layer in main.document.layers[-2:])
        assert len(main.document.objects) == 2 and len(main.workspace.selected_object_ids()) == 2
        assert "Cuts" in notices[-1]
        main.history.undo()
    assert main.document.layers == old_layers and main.document.objects == [source]


@pytest.mark.parametrize("outcome", ["partial", "all", "replaced", "cancel"])
def test_bitmap_to_saved_mixed_job_one_undo(window, app, tmp_path, monkeypatch, outcome):
    main, errors, _ = window
    gray = np.full((80, 100), 255, np.uint8)
    gray[6:74, 5:95] = 0
    gray[12:68, 11:89] = 255
    gray[32:48, 40:60] = 0
    path = tmp_path / "border.png"
    path.write_bytes(cv2.imencode(".png", gray)[1].tobytes())
    main.import_image(str(path))
    assert not errors
    document = main.document
    source = document.objects[0]
    original = source.to_dict()
    depth = main.history.depth

    def review(dialog):
        if outcome == "cancel":
            return dialog.DialogCode.Rejected
        dialog.outside_only.setChecked(True)
        if outcome == "all":
            dialog.select_all()
        else:
            dialog.toggle_connected(6, 17)
        dialog.vector_button.click()
        dialog.apply_button.click()
        deadline = time.monotonic() + 15
        while dialog._worker is not None and time.monotonic() < deadline:
            app.processEvents()
            time.sleep(.005)
        assert dialog.result() == dialog.DialogCode.Accepted, dialog.status.text()
        if outcome == "replaced":
            path.write_bytes(cv2.imencode(".png", 255 - gray)[1].tobytes())
        return dialog.result()

    monkeypatch.setattr(BitmapPartsDialog, "exec", review)
    main.actions["assign_parts"].trigger()
    assert bool(errors) == (outcome == "replaced"), errors
    if outcome in {"cancel", "replaced"}:
        assert source.to_dict() == original and len(document.objects) == 1 and main.history.depth == depth
        return
    assert main.history.depth == depth + 1
    assert len(document.objects) == 2
    assert source.visible == (outcome == "partial")
    outline = document.objects[1]
    assert outline.kind == ObjectKind.PATH
    assert outline.transform == source.transform
    assert outline.metadata["image_outline"]["linked"]
    assert not outline.metadata["image_outline"]["include_holes"]
    assert len(outline.path_geometry().subpaths) == (2 if outcome == "all" else 1)
    main.history.undo()
    assert source.to_dict() == original and len(document.objects) == 1
    main.history.redo()
    restored = load_project(save_project(document, tmp_path / "parts.e3laser"))
    source, outline = restored.objects
    vector = restored.get_layer(outline.layer_id)
    raster = restored.get_layer(source.layer_id)
    assert vector.mode == LayerMode.LINE and not vector.output_enabled and vector.power_percent == 0
    raster.line_interval_mm, raster.overscan_percent = .5, 0
    raster.power_percent, raster.output_enabled = 10, True
    if outcome == "partial":
        processed, allowed = process_image(gray, source.geometry)
        assert allowed[40, 50] and processed[40, 50] == 0
        assert not allowed[6, 20] and processed[6, 20] == 255
        raster_job = generate_project_gcode(restored, LaserSettings())
        lit = [move for move in raster_job.plan.moves if move.laser_on]
        assert lit and all(abs(m.start_x - source.transform.x_mm) < 10 for m in lit)
    # Only the isolated test document enables output for offline planning.
    vector.power_percent, vector.output_enabled = 10, True
    job = generate_project_gcode(restored, LaserSettings())
    assert len(job.layer_summaries) == (2 if outcome == "partial" else 1)
    assert all(not move.laser_on for move in job.plan.moves if move.rapid)
