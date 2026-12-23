from __future__ import annotations

# ruff: noqa: E402, I001
import os

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
pytest.importorskip("PySide6")
from PySide6 import QtCore, QtGui, QtTest, QtWidgets

from laser_aligner.desktop.workspace import WorkspaceView
from laser_aligner.project import Bounds, ProjectDocument, SceneObject
from laser_aligner.project.stock_layout import mark_stock_boundary

LEFT = QtCore.Qt.MouseButton.LeftButton
KEY = QtCore.Qt.Key
MOD = QtCore.Qt.KeyboardModifier


@pytest.fixture(scope="module")
def application():
    yield QtWidgets.QApplication.instance() or QtWidgets.QApplication([])


@pytest.fixture
def canvas(application):
    doc = ProjectDocument.new(work_area=Bounds(0, 0, 100, 100))
    view = WorkspaceView(doc.work_area)
    commits = []
    view.sketchCreated.connect(lambda *args: commits.append(args))
    view.resize(720, 540)
    view.show()
    view.set_document(doc)
    view.fit_work_area()
    view.set_creation_tool("circle")
    application.processEvents()
    yield view, doc, commits
    view.close()
    view.deleteLater()
    application.processEvents()


def point(view, x, y):
    return view.mapFromScene(view.workspace_scene.machine_to_scene(x, y))


def click(view, x, y, modifier=MOD.NoModifier):
    QtTest.QTest.mouseClick(view.viewport(), LEFT, modifier, point(view, x, y))


def hover(view, x, y):
    pos = point(view, x, y)
    QtWidgets.QApplication.sendEvent(view.viewport(), QtGui.QMouseEvent(
        QtCore.QEvent.Type.MouseMove, QtCore.QPointF(pos),
        QtCore.QPointF(view.viewport().mapToGlobal(pos)),
        QtCore.Qt.MouseButton.NoButton, QtCore.Qt.MouseButton.NoButton, MOD.NoModifier,
    ))


@pytest.mark.parametrize("tool,bounds", [
    ("circle", Bounds(40, 40, 60, 60)),
    ("center_rectangle", Bounds(44, 42, 56, 58)),
])
def test_sizing_is_preview_only_until_second_click_then_remains_armed(canvas, tool, bounds):
    view, doc, commits = canvas
    view.set_creation_tool(tool)
    click(view, 50, 50)
    hover(view, 44, 42)
    assert view._sketch._bounds() == bounds
    assert not view.viewport().grab().isNull()
    assert not commits and not doc.objects
    click(view, 44, 42)
    assert commits == [(tool, bounds, None)]
    assert view.creation_tool == tool
    click(view, 40, 40)
    click(view, 50, 50)
    assert len(commits) == 2
    assert commits[-1][1].center == (40, 40)


def test_center_link_beats_grid_and_shift_suppresses_it(canvas):
    view, doc, commits = canvas
    rect = doc.add_object(SceneObject.rectangle(doc.active_layer_id, center=(50.25, 49.75)))
    view.set_document(doc)
    view.select_objects([rect.id])
    hover(view, 51, 50)
    assert view._sketch.link_id == rect.id
    assert not view.viewport().grab().isNull()
    QtTest.QTest.keyPress(view, KEY.Key_Shift)
    assert view._sketch.link_id is None
    QtTest.QTest.keyRelease(view, KEY.Key_Shift)
    assert view._sketch.link_id == rect.id
    click(view, 51, 50)
    QtTest.QTest.keyClicks(view, "6")
    QtTest.QTest.keyClick(view, KEY.Key_Return)
    assert commits == [("circle", Bounds(47.25, 46.75, 53.25, 52.75), rect.id)]
    click(view, 51, 50, MOD.ShiftModifier)
    click(view, 54, 50)
    assert commits[-1] == ("circle", Bounds(48, 47, 54, 53), None)
    assert rect.transform.bounds().center == (50.25, 49.75)


@pytest.mark.parametrize("hidden", ["object", "layer", "stock", "transparent"])
def test_ineligible_rectangles_are_not_inferred(canvas, hidden):
    view, doc, commits = canvas
    rect = SceneObject.rectangle(doc.active_layer_id, center=(50, 50))
    if hidden == "object":
        rect.visible = False
    elif hidden == "layer":
        doc.get_layer(doc.active_layer_id).visible = False
    elif hidden == "stock":
        mark_stock_boundary(rect)
    doc.add_object(rect)
    view.set_document(doc)
    if hidden == "transparent":
        view.select_objects([rect.id])
        view.set_selection_transparency(100)
    click(view, 50, 50)
    click(view, 53, 50)
    assert commits == [("circle", Bounds(47, 47, 53, 53), None)]


def test_center_drag_over_selected_artwork_does_not_move_it(canvas):
    view, doc, commits = canvas
    art = doc.add_object(SceneObject.rectangle(doc.active_layer_id, center=(50, 50)))
    view.set_document(doc)
    view.select_objects([art.id])
    view.set_creation_tool("center_rectangle")
    moves = []
    view.objectMoveCommitted.connect(lambda *args: moves.append(args))
    QtTest.QTest.mousePress(view.viewport(), LEFT, pos=point(view, 50, 50))
    QtTest.QTest.mouseMove(view.viewport(), point(view, 60, 60))
    QtTest.QTest.mouseRelease(view.viewport(), LEFT, pos=point(view, 60, 60))
    assert commits == [("center_rectangle", Bounds(40, 40, 60, 60), None)]
    assert not moves
    assert view._items_by_id[art.id].pos() == QtCore.QPointF(50, -50)


def test_exact_dimensions_and_backspace_keep_previous_artwork(canvas):
    view, _, commits = canvas
    deleted = []
    view.deleteRequested.connect(lambda: deleted.append(True))
    view.set_creation_tool("center_rectangle")
    click(view, 50, 50)
    QtTest.QTest.keyClicks(view, "80")
    QtTest.QTest.keyClick(view, KEY.Key_Return)
    assert not commits
    QtTest.QTest.keyClicks(view, "41")
    QtTest.QTest.keyClick(view, KEY.Key_Backspace)
    QtTest.QTest.keyClicks(view, "0.5")
    QtTest.QTest.keyClick(view, KEY.Key_Return)
    assert commits == [("center_rectangle", Bounds(10, 29.75, 90, 70.25), None)]
    assert not deleted


@pytest.mark.parametrize("invalid", ["0.01", "-6", "1/8", "1.3.2", "600000"])
def test_invalid_size_stays_a_draft_and_tool_change_or_escape_cancels(canvas, invalid):
    view, _, commits = canvas
    click(view, 5, 5)
    click(view, 5, 5)
    click(view, 20, 5)
    QtTest.QTest.keyClicks(view, invalid)
    QtTest.QTest.keyClick(view, KEY.Key_Return)
    assert not view.viewport().grab().isNull()
    assert not commits
    view.set_creation_tool("center_rectangle")
    assert view._sketch.center is None
    click(view, 5, 5)
    click(view, 15, 15)
    QtTest.QTest.keyClick(view, KEY.Key_Escape)
    assert not commits and view.creation_tool == ""


def test_shortcuts_require_canvas_focus_and_panning_does_not_commit(canvas, application):
    view, _, commits = canvas
    requested = []
    view.sketchToolRequested.connect(requested.append)
    view.activateWindow()
    view.setFocus()
    application.processEvents()
    QtTest.QTest.keyClick(view, KEY.Key_C)
    QtTest.QTest.keyClick(view, KEY.Key_R)
    QtTest.QTest.keyClick(view, KEY.Key_C, MOD.ControlModifier)
    assert requested == ["circle", "center_rectangle"]
    click(view, 50, 50)
    QtTest.QTest.keyPress(view, KEY.Key_Space)
    click(view, 58, 60)
    QtTest.QTest.keyRelease(view, KEY.Key_Space)
    assert not commits
    assert view._sketch.center == (50, 50)
    view.clearFocus()
    QtTest.QTest.keyClick(view, KEY.Key_R)
    assert len(requested) == 2


def test_live_resize_preserves_center_and_roundness_without_mutating_document(canvas):
    view, doc, _ = canvas
    rect = doc.add_object(SceneObject.rectangle(
        doc.active_layer_id, center=(40, 40), width_mm=40, height_mm=30, is_sketch_guide=True,
    ))
    circle = doc.add_object(SceneObject.circle(
        doc.active_layer_id, center=(40, 40), diameter_mm=6, sketch_center_id=rect.id,
    ))
    view.set_document(doc)
    view.set_creation_tool(None)
    view.select_objects([rect.id])
    overlay = view._object_transform_overlay
    overlay.begin_resize("top_right", QtCore.QPointF(60, -55))
    overlay.update_resize(QtCore.QPointF(80, -55))
    marker = view._items_by_id[circle.id]
    assert marker.pos() == QtCore.QPointF(50, -40)
    assert marker.path().boundingRect().width() == 6
    assert circle.transform.x_mm == 40
    overlay.cancel_interaction()
    assert marker.pos() == QtCore.QPointF(40, -40)
    view.select_objects([circle.id])
    overlay = view._object_transform_overlay
    assert not overlay.rotation_handle.isVisible()
    assert [k for k, h in overlay.resize_handles.items() if h.isVisible()] == ["top_right"]
    assert overlay.resize_handles["top_right"].scenePos() == QtCore.QPointF(43, -40)
    overlay.begin_resize("top_right", QtCore.QPointF(43, -40))
    overlay.update_resize(QtCore.QPointF(44, -43))
    assert overlay.display_transform == circle.transform.copy(width_mm=10, height_mm=10)
    assert circle.transform.width_mm == 6
    overlay.cancel_interaction()
    view.set_creation_tool("circle")
    assert view._object_transform_overlay is None
    view.set_creation_tool(None)
    assert view._object_transform_overlay.object_id == circle.id
