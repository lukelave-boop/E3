"""Desktop regressions from the independent review of the first sketch tools."""
# ruff: noqa: E402
import os

import pytest
from planning_golden_support import canonical_program

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
pytest.importorskip("PySide6")

from PySide6 import QtCore, QtTest, QtWidgets

from laser_aligner.config import LaserSettings
from laser_aligner.project import (
    LayerMode,
    SceneObject,
    generate_project_gcode,
    load_project,
    save_project,
)
from laser_aligner.project.model import LayerOutputChangeError
from tests import test_desktop_sketch_flow as flow

editor = flow.editor


def _cuts(window):
    rows = window.layer_panel.layer_list
    return [rows.topLevelItem(i).text(0) for i in range(rows.topLevelItemCount())]


def _verify_order(window, expected):
    assert _cuts(window) == expected
    for optimize in (False, True):
        job = generate_project_gcode(window.document, LaserSettings(power_max=1000), optimize_order=optimize)
        positions = [job.text.index(f"; Layer {name}") for name in expected]
        assert positions == sorted(positions), job.text[:500]
        # Every layer here has one path. Check the powered blocks too, independent of comments.
        powers = {layer.name: int(layer.power_percent * 10) for layer in window.document.layers}
        assert [line for line in job.text.splitlines() if line.startswith("M4 ")] == [
            f"M4 S{powers[name]}" for name in expected
        ]


def test_assign_cut_after_deleting_earlier_rows_then_move_undo_reopen(editor, tmp_path):
    doc = editor.document
    _, hole = flow.draw_pair(editor)
    original = doc.layers[0]
    first = doc.add_layer(name="Spare A")
    second = doc.add_layer(name="Spare B")
    engrave = doc.add_layer(name="Engrave")
    doc.add_object(SceneObject.rectangle(engrave.id, center=(70, 70), width_mm=8, height_mm=8))
    editor._refresh_document()
    editor.remove_layer(first.id)
    editor.remove_layer(second.id)
    editor.workspace.select_objects([hole])
    editor._assign_guide_operation("Cut")
    cut = doc.get_layer(doc.get_object(hole).layer_id)
    assert not cut.output_enabled and cut.power_percent == 0
    assert _cuts(editor) == [original.name, "Engrave", cut.name]
    # Use a second actual path on the initial layer so every row emits G-code.
    original.name, original.power_percent, original.output_enabled = "Mark", 5, True
    doc.add_object(SceneObject.rectangle(original.id, center=(45, 45), width_mm=8, height_mm=8))
    cut.output_enabled, cut.power_percent = True, 15
    doc.touch()
    editor._refresh_document()
    _verify_order(editor, ["Mark", "Engrave", cut.name])
    editor.move_layer(cut.id, -1)
    _verify_order(editor, ["Mark", cut.name, "Engrave"])
    assert editor.history.undo()
    _verify_order(editor, ["Mark", "Engrave", cut.name])
    assert editor.history.redo()
    editor.document = load_project(save_project(doc, tmp_path / "order.e3laser"))
    editor._refresh_document()
    _verify_order(editor, ["Mark", cut.name, "Engrave"])


def test_legacy_priorities_and_ties_match_cuts_and_reorder(editor):
    doc = editor.document
    a = doc.layers[0]
    a.name, a.priority, a.output_enabled, a.power_percent = "A", 20, True, 5
    b = doc.add_layer(name="B")
    c = doc.add_layer(name="C")
    b.priority = c.priority = 2
    b.power_percent, c.power_percent = 10, 15
    for i, layer in enumerate((a, b, c)):
        doc.add_object(SceneObject.rectangle(layer.id, center=(50 + 20 * i, 50), width_mm=8, height_mm=8))
    editor._refresh_document()
    _verify_order(editor, ["B", "C", "A"])
    editor.move_layer(a.id, -1)
    _verify_order(editor, ["B", "A", "C"])
    assert editor.history.undo()
    _verify_order(editor, ["B", "C", "A"])


def _start_draft(window, text="6"):
    view = window.workspace
    window.actions["ellipse"].trigger()
    flow.place_center(view, window.document.work_area.center)
    QtTest.QTest.keyClicks(view, text)
    assert view.sketch_draft_active
    return view


def test_save_shortcut_preserves_unfinished_dimensions(editor, tmp_path):
    editor.project_path = tmp_path / "draft.e3laser"
    view = _start_draft(editor, "6.25")
    QtTest.QTest.keyClick(view, QtCore.Qt.Key.Key_S, QtCore.Qt.KeyboardModifier.ControlModifier)
    assert view.sketch_draft_active and not editor.project_path.exists()
    assert not editor.save_project(save_as=True)
    editor.actions["save_template"].trigger()
    assert view.sketch_draft_active
    QtTest.QTest.keyClick(view, QtCore.Qt.Key.Key_Return)
    assert editor.save_project()
    circle, = load_project(editor.project_path).objects
    assert circle.transform.width_mm == circle.transform.height_mm == 6.25


def test_undo_first_discards_only_the_draft_then_undo_redo_work(editor):
    view = _start_draft(editor)
    assert editor.actions["undo"].isEnabled()
    editor.actions["undo"].trigger()
    assert not view.sketch_draft_active and editor.history.depth == 0
    pair = flow.draw_pair(editor)
    view = _start_draft(editor, "12")
    QtTest.QTest.keyClick(view, QtCore.Qt.Key.Key_Z, QtCore.Qt.KeyboardModifier.ControlModifier)
    assert not view.sketch_draft_active
    assert tuple(obj.id for obj in editor.document.objects) == pair
    editor.actions["undo"].trigger()
    assert len(editor.document.objects) == 1 and editor.history.can_redo
    _start_draft(editor)
    assert not editor.actions["redo"].isEnabled()
    editor.actions["undo"].trigger()
    editor.actions["redo"].trigger()
    assert tuple(obj.id for obj in editor.document.objects) == pair


@pytest.mark.parametrize("inactive", ["disabled", "hidden", "zero", "lower"])
def test_layer_removal_and_click_require_review_of_output(editor, monkeypatch, inactive):
    doc = editor.document
    target = doc.layers[0]
    target.name, target.power_percent, target.output_enabled = "High", 85, True
    source = doc.add_layer(name="Source")
    source.power_percent = 0 if inactive == "zero" else 10
    source.visible = inactive != "hidden"
    source.output_enabled = inactive != "disabled"
    item = doc.add_object(SceneObject.rectangle(source.id, center=(80, 80)))
    editor._refresh_document([item.id])
    before = doc.to_dict()
    errors = []
    monkeypatch.setattr(editor, "show_error", errors.append)
    editor.remove_layer(source.id)
    assert errors and "85%" in errors[0]
    assert doc.to_dict() == before and editor.history.depth == 0
    buttons = QtWidgets.QMessageBox.StandardButton
    responses = iter((buttons.Cancel, buttons.Yes))
    questions = []

    def review(dialog):
        assert dialog.defaultButton() is dialog.button(buttons.Cancel)
        questions.append(dialog.text())
        return next(responses)

    monkeypatch.setattr(QtWidgets.QMessageBox, "exec", review)
    editor.set_active_layer(source.id)
    editor._apply_layer_choice([item.id], target.id, False)
    assert questions and "85%" in questions[0] and source.name in questions[0]
    assert editor.active_layer_id == source.id
    assert doc.to_dict() == before and editor.history.depth == 0
    editor._apply_layer_choice([item.id], target.id, False)
    assert item.layer_id == target.id and editor.history.depth == 1
    assert len(questions) == 2 and editor.history.undo()
    assert item.layer_id == source.id and editor.history.redo()
    assert item.layer_id == target.id


@pytest.mark.parametrize("origin, from_cuts", [(LayerMode.FILL, True), (LayerMode.RASTER, False)])
def test_cross_type_transfer_requires_review_and_cancel_preserves_job(editor, monkeypatch, origin, from_cuts):
    doc = editor.document
    target = doc.layers[0]
    source = doc.add_layer(name="Source")
    target.name = "Target"
    source.mode, target.mode = origin, LayerMode.LINE
    for layer in (source, target):
        layer.output_enabled = layer.visible = True
        layer.power_percent, layer.speed_mm_min = 40, 2000
        layer.vector_power_correction = layer.raster_power_correction = 20
        layer.overscan_percent = 20
    item = doc.add_object(SceneObject.rectangle(source.id, center=(80, 80), width_mm=10, height_mm=10))
    editor._refresh_document([item.id])
    editor.set_active_layer(source.id)
    settings = LaserSettings(power_max=1000)
    before = doc.to_dict()
    program = canonical_program(generate_project_gcode(doc, settings).text)
    assert "S400" in program and "S417" not in program
    errors = []
    monkeypatch.setattr(editor, "show_error", errors.append)
    editor.remove_layer(source.id)
    assert len(errors) == 1 and "operation type" in errors[0]
    assert doc.to_dict() == before and editor.history.depth == 0

    buttons = QtWidgets.QMessageBox.StandardButton
    answers = iter((buttons.Cancel, buttons.Yes))

    def review(dialog):
        assert dialog.defaultButton() is dialog.button(buttons.Cancel)
        assert origin.value.title() in dialog.text() and "Line" in dialog.text()
        assert "laser power" in dialog.text()
        return next(answers)

    monkeypatch.setattr(QtWidgets.QMessageBox, "exec", review)
    editor._apply_layer_choice([item.id], target.id, from_cuts)
    assert editor.active_layer_id == source.id and editor.history.depth == 0
    assert doc.to_dict() == before and canonical_program(generate_project_gcode(doc, settings).text) == program

    editor._apply_layer_choice([item.id], target.id, from_cuts)
    assert item.layer_id == target.id and editor.history.depth == 1
    assert "S417" in generate_project_gcode(doc, settings).text
    assert editor.history.undo() and item.layer_id == source.id
    assert canonical_program(generate_project_gcode(doc, settings).text) == program
    target.mode = LayerMode.RASTER if origin == LayerMode.FILL else LayerMode.FILL
    with pytest.raises(LayerOutputChangeError, match="changed"):
        editor.history.redo()
    assert item.layer_id == source.id and editor.history.can_redo


def test_review_does_not_approve_changed_power(editor, monkeypatch):
    doc = editor.document
    source = doc.layers[0]
    source.power_percent = 0
    target = doc.add_layer(name="Target")
    item = doc.add_object(SceneObject.rectangle(source.id))
    editor._refresh_document([item.id])

    def change_during_review(_warning):
        target.power_percent = 85
        return True

    monkeypatch.setattr(editor, "_confirm_layer_transfer", change_during_review)
    assert not editor._assign_layer([item.id], target.id)
    assert item.layer_id == source.id and editor.history.depth == 0


def test_new_layer_with_selected_artwork_never_activates_it(editor):
    doc = editor.document
    source = doc.layers[0]
    source.output_enabled = False
    item = doc.add_object(SceneObject.rectangle(source.id))
    editor._refresh_document([item.id])
    editor.add_layer()
    target = doc.layers[-1]
    assert item.layer_id == target.id
    assert target.power_percent == 0 and not target.output_enabled
