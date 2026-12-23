"""A visible sketch guide must never contribute to a job or a frame."""

from dataclasses import replace

import pytest
from planning_golden_support import canonical_program

from laser_aligner.config import LaserSettings
from laser_aligner.planning.cache import PlanningCache
from laser_aligner.project import (
    Bounds,
    LayerMode,
    ProjectDocument,
    ProjectFormatError,
    SceneObject,
    generate_project_frame,
    generate_project_gcode,
    is_output_geometry,
)
from laser_aligner.project.history import AssignLayerCommand, CommandStack, RemoveLayerCommand, UpdateLayerCommand
from laser_aligner.project.job_preflight import JobPreflightContext, build_job_preflight_report
from laser_aligner.project.part_operations import make_part_operations_command
from laser_aligner.project.toolpath import object_polylines
from laser_aligner.templates import CutTemplate, TemplateFormatError, instantiate_template, template_from_project

AREA = Bounds(0, 0, 160, 120)
CONTEXT = JobPreflightContext(machine_work_area=AREA)


def _guides(project):
    rect = SceneObject.rectangle(
        project.active_layer_id, center=(50, 35), width_mm=80, height_mm=40, is_sketch_guide=True,
    )
    circle = SceneObject.circle(
        project.active_layer_id, center=(50, 35), diameter_mm=6, sketch_center_id=rect.id,
    )
    project.add_object(rect)
    project.add_object(circle)
    return rect, circle


@pytest.mark.parametrize("mode", list(LayerMode))
def test_guides_only_on_enabled_layer_cannot_generate_frame_or_request_air_assist(mode):
    project = ProjectDocument.new("Guides", work_area=AREA)
    project.layers[0].mode = mode
    project.layers[0].power_percent = 95
    project.layers[0].air_assist = True
    guides = _guides(project)
    assert project.visible_output_objects() == []
    for item in guides:
        assert not is_output_geometry(item)
        assert object_polylines(item) == []
    report = build_job_preflight_report(project, CONTEXT)
    assert not report.ready
    findings = {finding.code: finding for finding in report.findings}
    assert "Sketch guides" in findings["output.none_enabled"].message
    assert "air_assist.output_unconfigured" not in findings
    with pytest.raises(ValueError, match="Sketch guides"):
        generate_project_gcode(project, LaserSettings(), require_verified_raster_travel_limits=True)
    with pytest.raises(ValueError, match="Sketch guides"):
        generate_project_frame(project, LaserSettings())
    with pytest.raises(TemplateFormatError):
        template_from_project(project, "No cuts")


@pytest.mark.parametrize("mode", list(LayerMode))
def test_guides_on_same_layer_leave_job_summary_preflight_and_frame_unchanged(mode):
    project = ProjectDocument.new("With artwork", work_area=AREA)
    project.layers[0].mode = mode
    artwork = SceneObject.rectangle(project.active_layer_id, center=(120, 92), width_mm=10, height_mm=8)
    project.add_object(artwork)
    settings = LaserSettings()
    baseline = generate_project_gcode(project, settings)
    frame = generate_project_frame(project, settings)
    report = build_job_preflight_report(project, CONTEXT)
    assert report.ready
    _guides(project)
    assert project.visible_output_objects() == [artwork]
    assert build_job_preflight_report(project, CONTEXT) == report
    mixed = generate_project_gcode(project, settings)
    assert canonical_program(mixed.text) == canonical_program(baseline.text)
    assert mixed.layer_summaries == baseline.layer_summaries
    assert mixed.bounds_mm == baseline.bounds_mm
    assert canonical_program(generate_project_frame(project, settings).text) == canonical_program(frame.text)
    assert [item.id for item in template_from_project(project, "Cuts").objects] == [artwork.id]


@pytest.mark.parametrize("mode", [LayerMode.LINE, LayerMode.RASTER])
def test_explicit_parts_assignment_retains_center_and_requires_layer_review(mode):
    project = ProjectDocument.new("Hole", work_area=AREA)
    parent, circle = _guides(project)
    other = project.add_layer(name="Already enabled")
    project.assign_layer([circle.id], other.id)
    assert project.visible_output_objects() == []
    stack = CommandStack()
    assign = make_part_operations_command(project, {(circle.id, 0): mode})
    stack.execute(assign)
    hole = project.get_object(circle.id)
    assert hole.is_sketch_circle and not hole.is_sketch_guide
    assert hole.sketch_center_id == parent.id
    assert project.get_object(parent.id).is_sketch_guide
    assert assign.result_ids == (hole.id,)
    layer = project.get_layer(hole.layer_id)
    assert layer.mode == mode and layer.power_percent == 0 and not layer.output_enabled
    assert project.visible_output_objects() == []
    stack.execute(UpdateLayerCommand(project, layer.id, replace(layer, output_enabled=True, power_percent=10)))
    assert project.visible_output_objects() == [hole]
    assert build_job_preflight_report(project, CONTEXT).ready
    assert generate_project_gcode(project, LaserSettings()).path_count > 0
    assert generate_project_frame(project, LaserSettings()).bounds_mm == pytest.approx((47, 32, 53, 38))
    hole_only = template_from_project(project, "Hole only")
    assert len(hole_only.objects) == 1 and hole_only.objects[0].sketch_center_id is None
    assert hole.sketch_center_id == parent.id
    assert stack.undo() and stack.undo()
    assert project.get_object(circle.id).is_sketch_guide
    assert project.visible_output_objects() == []
    assert stack.redo() and stack.redo()
    assert project.get_object(circle.id).sketch_center_id == parent.id


@pytest.mark.parametrize("index", [0, 1], ids=["rectangle", "circle"])
def test_removing_new_operation_cannot_implicitly_enable_assigned_sketch(index):
    project = ProjectDocument.new("Unreviewed", work_area=AREA)
    project.layers[0].power_percent = 85
    target = _guides(project)[index]
    operation = project.add_layer(name="Cut")
    operation.output_enabled = False
    operation.power_percent = 0
    stack = CommandStack()
    stack.execute(AssignLayerCommand(project, [target.id], operation.id, promote_guides=True))
    assert target.is_output_geometry and project.visible_output_objects() == []
    before = project.to_dict()
    with pytest.raises(ValueError, match="would enable output"):
        RemoveLayerCommand(project, operation.id)
    with pytest.raises(ValueError, match="would enable output"):
        project.remove_layer(operation.id)
    assert project.to_dict() == before

    stack.execute(RemoveLayerCommand(
        project, operation.id, reassign_to=project.active_layer_id, confirm_output_change=True,
    ))
    assert project.visible_output_objects() == [target]
    assert stack.undo() and target.layer_id == operation.id
    assert project.visible_output_objects() == []
    assert stack.redo() and project.visible_output_objects() == [target]
    assert stack.undo()
    project.remove_layer(operation.id, reassign_to=project.active_layer_id, confirm_output_change=True)
    assert project.visible_output_objects() == [target]


def test_removing_guide_only_layer_keeps_guides_inert_on_enabled_destination():
    project = ProjectDocument.new("Guides", work_area=AREA)
    guides = _guides(project)
    operation = project.add_layer(name="Guides")
    operation.output_enabled = False
    project.assign_layer([item.id for item in guides], operation.id)
    stack = CommandStack()
    stack.execute(RemoveLayerCommand(project, operation.id))
    assert all(item.layer_id == project.active_layer_id and item.is_sketch_guide for item in guides)
    assert project.visible_output_objects() == []
    assert stack.undo() and all(item.layer_id == operation.id for item in guides)
    project.remove_layer(operation.id)
    assert project.visible_output_objects() == []
    project.validate()


def test_implicit_removal_rechecks_disabled_destination_on_redo():
    project = ProjectDocument.new("Disabled destination", work_area=AREA)
    project.layers[0].output_enabled = False
    operation = project.add_layer(name="Cut")
    operation.output_enabled = False
    item = project.add_object(SceneObject.rectangle(operation.id))
    stack = CommandStack()
    stack.execute(RemoveLayerCommand(project, operation.id))
    assert item.layer_id == project.active_layer_id and project.visible_output_objects() == []
    assert stack.undo()
    project.layers[0].output_enabled = True
    before = project.to_dict()
    with pytest.raises(ValueError, match="would enable output"):
        stack.redo()
    assert stack.can_redo and project.to_dict() == before


def test_undo_assignment_does_not_reuse_a_cached_circle_on_an_enabled_layer():
    project = ProjectDocument.new("Cache", work_area=AREA)
    project.add_object(SceneObject.rectangle(project.active_layer_id, center=(120, 92), width_mm=10, height_mm=8))
    _, circle = _guides(project)
    cache = PlanningCache()
    settings = LaserSettings()
    original = generate_project_gcode(project, settings, planning_cache=cache)
    stack = CommandStack()
    stack.execute(AssignLayerCommand(
        project, [circle.id], project.active_layer_id, promote_guides=True, confirm_output_change=True,
    ))
    assigned = generate_project_gcode(project, settings, planning_cache=cache)
    assert assigned.path_count == original.path_count + 1
    assert stack.undo()
    undone = generate_project_gcode(project, settings, planning_cache=cache)
    assert canonical_program(undone.text) == canonical_program(original.text)
    assert stack.redo()
    redone = generate_project_gcode(project, settings, planning_cache=cache)
    assert canonical_program(redone.text) == canonical_program(assigned.text)


def test_reassigning_parent_and_placing_template_keeps_relationship_local():
    project = ProjectDocument.new("Linked pair", work_area=AREA)
    parent, circle = _guides(project)
    assign = make_part_operations_command(project, {(parent.id, 0): LayerMode.LINE, (circle.id, 0): LayerMode.LINE})
    assign.redo()
    second = make_part_operations_command(project, {(parent.id, 0): LayerMode.RASTER})
    second.redo()
    assert project.get_object(circle.id).sketch_center_id == parent.id
    for layer_id in (*assign.layer_ids, *second.layer_ids):
        project.get_layer(layer_id).output_enabled = True
    template = CutTemplate.from_dict(template_from_project(project, "Pair").to_dict())
    rect, hole = instantiate_template(template, 80, 60, rotation_deg=22, target_layer_id=project.active_layer_id)
    assert rect.id != parent.id and hole.id != circle.id
    assert hole.sketch_center_id == rect.id
    project.add_object(rect)
    project.add_object(hole)
    project.validate()
    raw = template.to_dict()
    raw["objects"][1]["sketch"]["guide"] = True
    with pytest.raises(TemplateFormatError, match="guides"):
        CutTemplate.from_dict(raw)


@pytest.mark.parametrize("invalid", ["broken_link", "guide_flag", "oval"])
def test_invalid_sketch_is_blocked_by_preflight_and_exact_planners(invalid):
    project = ProjectDocument.new("Invalid sketch", work_area=AREA)
    _, circle = _guides(project)
    circle.is_sketch_guide = False
    if invalid == "broken_link":
        circle.sketch_center_id = "missing"
    elif invalid == "guide_flag":
        circle.is_sketch_guide = 0
    else:
        circle.transform = circle.transform.copy(height_mm=9)
    report = build_job_preflight_report(project, CONTEXT)
    assert not report.ready
    assert "object.sketch_invalid" in {finding.code for finding in report.findings}
    for generate in (generate_project_gcode, generate_project_frame):
        with pytest.raises(ProjectFormatError):
            generate(project, LaserSettings())
