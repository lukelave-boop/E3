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


def linked_pair(view, doc):
    rect = doc.add_object(SceneObject.rectangle(
        doc.active_layer_id, center=(40, 40), width_mm=40, height_mm=30, is_sketch_guide=True,
    ))
    hole = doc.add_object(SceneObject.circle(
        doc.active_layer_id, center=(40, 40), diameter_mm=6, sketch_center_id=rect.id,
    ))
    view.set_document(doc)
    view.set_creation_tool(None)
    view.select_objects([rect.id])
    return rect, hole


@pytest.mark.parametrize("cancel", ["action", "escape", "right_click", "tool"])
@pytest.mark.parametrize("operation", ["move", "resize"])
def test_cancel_restores_both_items_and_ignores_late_release(canvas, operation, cancel):
    view, doc, commits = canvas
    rect, hole = linked_pair(view, doc)
    before_revision = doc.revision
    view.objectMoveCommitted.connect(lambda *args: commits.append(args))
    view.objectTransformCommitted.connect(lambda *args: commits.append(args))
    handles = view._object_transform_overlay.resize_handles
    start = point(view, 30, 40) if operation == "move" else view.mapFromScene(handles["top_right"].scenePos())
    end = start + QtCore.QPoint(80, -30)
    viewport = view.viewport()
    QtTest.QTest.mousePress(viewport, LEFT, pos=start)
    QtTest.QTest.mouseMove(viewport, end, 10)
    center = QtCore.QPointF(40, -40)
    assert view._items_by_id[rect.id].pos() != center
    assert view._items_by_id[hole.id].pos() == view._items_by_id[rect.id].pos()
    if cancel == "action":
        view.cancel_authoring_interaction()
    elif cancel == "escape":
        QtTest.QTest.keyClick(view, KEY.Key_Escape)
    elif cancel == "right_click":
        QtTest.QTest.mouseClick(viewport, QtCore.Qt.MouseButton.RightButton, pos=end)
    else:
        view.set_creation_tool("circle")
    QtTest.QTest.mouseRelease(viewport, LEFT, pos=end)
    assert not commits
    assert view.workspace_scene.mouseGrabberItem() is None
    assert view._items_by_id[rect.id].pos() == center
    assert view._items_by_id[rect.id].path().boundingRect().width() == 40
    assert view._items_by_id[hole.id].pos() == center
    assert view._items_by_id[hole.id].path().boundingRect().width() == 6
    assert doc.revision == before_revision
    if cancel == "tool":
        # The old release must not become the new tool's first click.
        assert view.creation_tool == "circle" and not view.sketch_draft_active
        click(view, 40, 40)
        QtTest.QTest.keyClicks(view, "6")
        QtTest.QTest.keyClick(view, KEY.Key_Return)
        assert commits == [("circle", Bounds(37, 37, 43, 43), rect.id)]


@pytest.mark.parametrize("start,end", [((43, 43), (43, 43)), ((44, 43), (44, 43)), ((44, 43), (43, 43))])
def test_linked_center_does_not_grow_a_circle_from_grid_rounding(canvas, start, end):
    view, doc, commits = canvas
    rect = doc.add_object(SceneObject.rectangle(doc.active_layer_id, center=(43, 43)))
    view.set_document(doc)
    view.set_snap_step(10)
    click(view, *start)
    assert view._sketch.link_id == rect.id
    hover(view, *end)
    QtTest.QTest.keyClick(view, KEY.Key_Return)
    click(view, *end)
    assert not commits
    assert view._sketch._bounds().width == 0
    QtTest.QTest.keyClicks(view, "6")
    QtTest.QTest.keyClick(view, KEY.Key_Return)
    assert commits == [("circle", Bounds(40, 40, 46, 46), rect.id)]


@pytest.mark.parametrize("tool", ["circle", "center_rectangle"])
@pytest.mark.parametrize("drag", [False, True])
def test_outside_pointer_cannot_commit_a_clipped_shape(canvas, tool, drag):
    view, _, commits = canvas
    view.set_creation_tool(tool)
    view.set_snap_step(10)
    start, end = point(view, 70, 50), point(view, 104, 50 if tool == "circle" else 60)
    viewport = view.viewport()
    if drag:
        QtTest.QTest.mousePress(viewport, LEFT, pos=start)
        QtTest.QTest.mouseMove(viewport, end)
        QtTest.QTest.mouseRelease(viewport, LEFT, pos=end)
    else:
        QtTest.QTest.mouseClick(viewport, LEFT, pos=start)
        QtTest.QTest.mouseClick(viewport, LEFT, pos=end)
    assert not commits and view.sketch_draft_active
    assert not view._sketch._fits(view._sketch._bounds())
    assert not viewport.grab().isNull()
    click(view, 90, 50 if tool == "circle" else 60)
    assert len(commits) == 1
    assert commits[0][1].width == 40


def test_overlong_dimension_requires_visible_correction(canvas):
    view, _, commits = canvas
    click(view, 50, 50)
    QtTest.QTest.keyClicks(view, "00000000000000062")
    QtTest.QTest.keyClick(view, KEY.Key_Return)
    assert not commits and view.sketch_draft_active
    assert "16" in view._sketch._entry_error()
    QtTest.QTest.keyClick(view, KEY.Key_Backspace)
    QtTest.QTest.keyClick(view, KEY.Key_Return)
    assert commits == [("circle", Bounds(47, 47, 53, 53), None)]


def test_same_pixel_qt_double_click_and_draft_state_notifications(canvas):
    view, doc, commits = canvas
    rect = doc.add_object(SceneObject.rectangle(doc.active_layer_id, center=(43.125, 43.375)))
    view.set_document(doc)
    view.set_snap_step(10)
    changes = []
    view.sketchDraftChanged.connect(changes.append)
    click(view, 43.125, 43.375)
    same = point(view, 43.125, 43.375)
    QtTest.QTest.mouseDClick(view.viewport(), LEFT, pos=same)
    assert not commits and changes == [True]
    assert "Minimum" in view._sketch._size_error(view._sketch._bounds())
    QtTest.QTest.mouseClick(view.viewport(), QtCore.Qt.MouseButton.RightButton, pos=same)
    assert not commits and changes == [True, False]
    view.set_creation_tool("circle")
    click(view, 43.125, 43.375)
    QtTest.QTest.keyClicks(view, "6")
    QtTest.QTest.keyClick(view, KEY.Key_Return)
    assert commits == [("circle", Bounds(40.125, 40.375, 46.125, 46.375), rect.id)]
    assert changes == [True, False, True, False]
    view.cancel_shape_draft()
    assert changes == [True, False, True, False]


@pytest.mark.parametrize("tool", ["circle", "center_rectangle"])
def test_typed_oversize_rejected_with_inline_error_and_correctable(canvas, tool):
    view, _, commits = canvas
    view.set_creation_tool(tool)
    click(view, 95, 95)
    if tool == "center_rectangle":
        QtTest.QTest.keyClicks(view, "6")
        QtTest.QTest.keyClick(view, KEY.Key_Return)
    QtTest.QTest.keyClicks(view, "64")
    QtTest.QTest.keyClick(view, KEY.Key_Return)
    assert not commits and view.sketch_draft_active
    assert "Outside" in view._sketch._size_error(view._sketch._bounds())
    QtTest.QTest.keyClick(view, KEY.Key_Backspace)
    QtTest.QTest.keyClick(view, KEY.Key_Return)
    assert commits == [(tool, Bounds(92, 92, 98, 98), None)]
