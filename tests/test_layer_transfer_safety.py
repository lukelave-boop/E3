"""Layer transfer authority applies to the whole edit, including undo/redo."""

import pytest
from planning_golden_support import canonical_program

from laser_aligner.config import LaserSettings
from laser_aligner.project.history import AssignLayerCommand, CommandStack, RemoveLayerCommand
from laser_aligner.project.model import (
    LayerMode,
    LayerOutputChangeError,
    OperationLayer,
    ProjectDocument,
    SceneObject,
)
from laser_aligner.project.toolpath import generate_project_gcode


def _pair(**source_options):
    destination = OperationLayer(name="Production", power_percent=85)
    source = OperationLayer(name="Sketch cut", **source_options)
    document = ProjectDocument(layers=[destination, source])
    obj = document.add_object(SceneObject.rectangle(source.id, center=(50, 50)))
    return document, source, destination, obj


@pytest.mark.parametrize("source_options", [
    {"visible": False, "power_percent": 85},
    {"power_percent": 0},
    {"power_percent": 35},
    {"output_enabled": False, "power_percent": 85},
])
@pytest.mark.parametrize("route", ["automatic", "named", "assign", "command", "remove_command"])
def test_transfer_cannot_start_or_raise_power_without_explicit_review(source_options, route):
    doc, source, target, obj = _pair(**source_options)
    stack = CommandStack()
    before = doc.to_dict()
    with pytest.raises(LayerOutputChangeError) as error:
        if route == "automatic":
            doc.remove_layer(source.id)
        elif route == "named":
            doc.remove_layer(source.id, target.id)
        elif route == "assign":
            doc.assign_layer([obj.id], target.id)
        elif route == "command":
            stack.execute(AssignLayerCommand(doc, [obj.id], target.id))
        else:
            stack.execute(RemoveLayerCommand(doc, source.id, target.id))
    assert "Sketch cut" in str(error.value) and "Production" in str(error.value)
    assert "85%" in str(error.value)
    assert doc.to_dict() == before
    assert not stack.can_undo and stack.is_clean


@pytest.mark.parametrize("source_options", [
    {"visible": False, "power_percent": 85},
    {"power_percent": 0},
    {"power_percent": 35},
])
def test_assigned_linked_circle_cannot_inherit_live_layer_on_removal(source_options):
    doc, source, target, parent = _pair(**source_options)
    parent.is_sketch_guide = True
    hole = doc.add_object(SceneObject.circle(
        source.id, center=(50, 50), diameter_mm=6, sketch_center_id=parent.id,
    ))
    doc.assign_layer([hole.id], source.id, promote_guides=True, confirm_output_change=True)
    doc.add_object(SceneObject.rectangle(target.id, center=(100, 100)))
    settings = LaserSettings()
    job = generate_project_gcode(doc, settings)
    before = doc.to_dict()
    with pytest.raises(LayerOutputChangeError):
        RemoveLayerCommand(doc, source.id)
    assert doc.to_dict() == before
    assert canonical_program(generate_project_gcode(doc, settings).text) == canonical_program(job.text)
    assert hole.sketch_center_id == parent.id


@pytest.mark.parametrize("attribute", ["visible", "output_enabled"])
@pytest.mark.parametrize("source_power", [0, 10])
def test_inactive_fallback_is_not_a_way_to_raise_power(attribute, source_power):
    doc, source, target, obj = _pair(power_percent=source_power, output_enabled=False)
    setattr(target, attribute, False)
    original = doc.to_dict()
    with pytest.raises(LayerOutputChangeError):
        doc.remove_layer(source.id)
    with pytest.raises(LayerOutputChangeError):
        doc.assign_layer([obj.id], target.id)
    assert doc.to_dict() == original


def test_removal_review_is_invalidated_by_an_extra_shape():
    doc, source, target, _ = _pair(power_percent=0)
    command = RemoveLayerCommand(doc, source.id, target.id, confirm_output_change=True)
    doc.add_object(SceneObject.rectangle(source.id, center=(25, 25)))
    original = doc.to_dict()
    with pytest.raises(LayerOutputChangeError):
        command.redo()
    assert doc.to_dict() == original


@pytest.mark.parametrize("mode", list(LayerMode))
def test_more_positive_power_correction_requires_review(mode):
    doc, source, target, obj = _pair(power_percent=85, mode=mode)
    target.mode = mode
    correction = "raster_power_correction" if mode == LayerMode.RASTER else "vector_power_correction"
    setattr(target, correction, 10)
    with pytest.raises(LayerOutputChangeError, match="correction"):
        doc.assign_layer([obj.id], target.id)
    with pytest.raises(LayerOutputChangeError, match="correction"):
        doc.remove_layer(source.id)
    setattr(target, correction, 0)
    doc.remove_layer(source.id)
    assert obj.layer_id == target.id


def _operation_pair(origin, destination, *, overscan=20, correction=20):
    settings = dict(
        speed_mm_min=2000, power_percent=40, vector_power_correction=correction,
        raster_power_correction=correction, overscan_percent=overscan,
    )
    source = OperationLayer(name="Source", mode=origin, **settings)
    target = OperationLayer(name="Target", mode=destination, **settings)
    doc = ProjectDocument(layers=[target, source])
    shape = doc.add_object(SceneObject.rectangle(source.id, center=(60, 60), width_mm=10, height_mm=10))
    return doc, source, target, shape


def _program(doc):
    return canonical_program(generate_project_gcode(doc, LaserSettings(power_max=1000)).text)


def _power_words(program):
    # Include inline G1 S-words. M4 alone misses corner and scan-edge correction.
    return {
        int(word[1:]) for line in program.splitlines()
        for word in line.partition(";")[0].split() if word.startswith("S")
    }


@pytest.mark.parametrize("origin", list(LayerMode))
@pytest.mark.parametrize("destination", list(LayerMode))
def test_operation_transfer_checks_generated_power_and_undo(origin, destination):
    doc, source, target, shape = _operation_pair(origin, destination)
    stack = CommandStack()
    expected = {
        LayerMode.FILL: {400},
        LayerMode.RASTER: {0, 400},
        LayerMode.LINE: {400, 403, 410, 417},
    }
    before = doc.to_dict()
    initial = _program(doc)
    assert _power_words(initial) == expected[origin]
    if origin == destination:
        stack.execute(RemoveLayerCommand(doc, source.id))
        assert shape.layer_id == target.id and _power_words(_program(doc)) == expected[origin]
        return

    with pytest.raises(LayerOutputChangeError, match="operation type"):
        doc.remove_layer(source.id)
    with pytest.raises(LayerOutputChangeError):
        RemoveLayerCommand(doc, source.id, target.id)
    with pytest.raises(LayerOutputChangeError):
        stack.execute(AssignLayerCommand(doc, [shape.id], target.id))
    assert not stack.can_undo and doc.to_dict() == before and _program(doc) == initial

    stack.execute(AssignLayerCommand(doc, [shape.id], target.id, confirm_output_change=True))
    transferred = _program(doc)
    assert _power_words(transferred) == expected[destination]
    assert stack.undo() and _program(doc) == initial
    assert stack.redo() and _program(doc) == transferred


def test_short_scan_can_increase_commanded_power_even_with_lower_displayed_power():
    doc, source, target, shape = _operation_pair(LayerMode.FILL, LayerMode.RASTER, overscan=2.5)
    target.power_percent = 39
    assert max(_power_words(_program(doc))) == 400
    with pytest.raises(LayerOutputChangeError):
        doc.remove_layer(source.id)
    doc.assign_layer([shape.id], target.id, confirm_output_change=True)
    assert max(_power_words(_program(doc))) > 400


def test_mode_change_without_correction_still_changes_the_powered_path():
    doc, source, target, shape = _operation_pair(LayerMode.FILL, LayerMode.LINE, correction=0)
    before = _program(doc)
    with pytest.raises(LayerOutputChangeError):
        doc.remove_layer(source.id)
    doc.assign_layer([shape.id], target.id, confirm_output_change=True)
    after = _program(doc)
    assert _power_words(before) == _power_words(after) == {400}
    assert before.count("M4 S400") > after.count("M4 S400")


@pytest.mark.parametrize("enabled", [False, True])
def test_zero_to_zero_cross_type_transfer_stays_inert(enabled):
    doc, source, target, shape = _operation_pair(LayerMode.RASTER, LayerMode.LINE)
    source.power_percent = target.power_percent = 0
    source.output_enabled = target.output_enabled = enabled
    if enabled:
        assert _power_words(_program(doc)) <= {0}
    doc.remove_layer(source.id)
    assert shape.layer_id == target.id and target.power_percent == 0 and target.output_enabled is enabled
    if enabled:
        assert _power_words(_program(doc)) <= {0}
    else:
        assert not doc.visible_output_objects()


@pytest.mark.parametrize("state", ["off", "zero"])
def test_inactive_cross_type_transfer_preserves_source_and_fallback(state):
    doc, source, target, shape = _operation_pair(LayerMode.RASTER, LayerMode.LINE)
    if state == "off":
        source.output_enabled = False
    else:
        source.power_percent = 0
    before = doc.to_dict()
    with pytest.raises(LayerOutputChangeError):
        doc.remove_layer(source.id)
    with pytest.raises(LayerOutputChangeError):
        doc.assign_layer([shape.id], target.id)
    assert doc.to_dict() == before
    if state == "off":
        assert not doc.visible_output_objects()
    else:
        assert _power_words(_program(doc)) <= {0}


@pytest.mark.parametrize("off", [False, True])
def test_reviewed_transfer_to_inactive_operation_keeps_output_inactive(off):
    doc, source, target, shape = _operation_pair(LayerMode.FILL, LayerMode.LINE)
    if off:
        target.output_enabled = False
    else:
        target.power_percent = 0
    before = _program(doc)
    stack = CommandStack()
    with pytest.raises(LayerOutputChangeError):
        RemoveLayerCommand(doc, source.id)
    assert _program(doc) == before
    stack.execute(RemoveLayerCommand(doc, source.id, target.id, confirm_output_change=True))
    assert shape.layer_id == target.id
    if off:
        assert not target.output_enabled and not doc.visible_output_objects()
    else:
        assert target.power_percent == 0 and _power_words(_program(doc)) <= {0}
    assert stack.undo() and _program(doc) == before


def test_mixed_transfer_rejection_is_atomic_and_preserves_actual_generated_job():
    doc, _, target, obj = _pair(power_percent=0)
    safe = doc.add_layer(name="High")
    safe.power_percent = 90
    active = doc.add_object(SceneObject.rectangle(safe.id, center=(100, 60)))
    guide = doc.add_object(SceneObject.circle(safe.id, center=(100, 60), diameter_mm=6))
    stack = CommandStack()
    before = doc.to_dict()
    settings = LaserSettings()
    job = generate_project_gcode(doc, settings)
    with pytest.raises(LayerOutputChangeError):
        stack.execute(AssignLayerCommand(doc, [active.id, guide.id, obj.id], target.id))
    assert doc.to_dict() == before
    assert canonical_program(generate_project_gcode(doc, settings).text) == canonical_program(job.text)
    assert not stack.can_undo
    stack.execute(AssignLayerCommand(doc, [active.id, guide.id], target.id))
    assert active.layer_id == target.id == guide.layer_id
    assert guide.is_sketch_guide and obj not in _target_objects(doc, target)
    assert stack.undo() and active.layer_id == guide.layer_id == safe.id
    assert stack.redo() and active.layer_id == guide.layer_id == target.id


def _target_objects(doc, layer):
    return [obj for obj in doc.visible_output_objects() if obj.layer_id == layer.id]


def test_reassigning_a_guide_is_inert_and_promotion_requires_review():
    doc, source, target, _ = _pair(power_percent=0)
    guide = doc.add_object(SceneObject.circle(source.id, center=(30, 30), diameter_mm=6))
    doc.assign_layer([guide.id], target.id)
    assert guide.is_sketch_guide and not _target_objects(doc, target)
    with pytest.raises(LayerOutputChangeError):
        doc.assign_layer([guide.id], target.id, promote_guides=True)
    assert guide.is_sketch_guide and not _target_objects(doc, target)
    doc.assign_layer([guide.id], target.id, promote_guides=True, confirm_output_change=True)
    assert _target_objects(doc, target) == [guide]


@pytest.mark.parametrize("remove", [False, True])
def test_approval_is_bound_to_reviewed_layer_settings_and_selection(remove):
    doc, source, target, obj = _pair(visible=False, power_percent=0)
    stack = CommandStack()
    if remove:
        command = RemoveLayerCommand(doc, source.id, target.id, confirm_output_change=True)
    else:
        command = AssignLayerCommand(doc, [obj.id], target.id, confirm_output_change=True)
    stack.execute(command)
    assert _target_objects(doc, target) == [obj]
    assert stack.undo() and obj.layer_id == source.id and not doc.visible_output_objects()
    assert stack.redo() and stack.undo()
    target.power_percent = 100
    before = doc.to_dict()
    with pytest.raises(LayerOutputChangeError):
        stack.redo()
    assert stack.can_redo and doc.to_dict() == before


@pytest.mark.parametrize("remove", [False, True])
def test_unconfirmed_redo_checks_live_settings(remove):
    doc, source, target, obj = _pair(power_percent=90)
    stack = CommandStack()
    stack.execute(RemoveLayerCommand(doc, source.id) if remove else AssignLayerCommand(doc, [obj.id], target.id))
    assert stack.undo()
    target.power_percent = 95
    before = doc.to_dict()
    with pytest.raises(LayerOutputChangeError):
        stack.redo()
    assert stack.can_redo and doc.to_dict() == before


def test_no_approval_for_automatic_layer_choice():
    doc, source, _, _ = _pair(power_percent=0)
    original = doc.to_dict()
    with pytest.raises(ValueError, match="Choose a destination"):
        doc.remove_layer(source.id, confirm_output_change=True)
    assert doc.to_dict() == original
