"""Reversible sketch geometry, role and schema behavior without Qt."""
from __future__ import annotations

import json

import pytest

from laser_aligner.project.history import (
    AddObjectsCommand,
    AssignLayerCommand,
    CommandStack,
    DetachSketchCenterCommand,
    DuplicateObjectsCommand,
    RemoveObjectsCommand,
    ReplaceObjectsCommand,
    UpdateObjectShapeCommand,
    UpdateTransformCommand,
    UpdateTransformsCommand,
)
from laser_aligner.project.io import load_project, save_autosave, save_project
from laser_aligner.project.model import (
    PROJECT_SCHEMA_VERSION,
    ProjectDocument,
    ProjectFormatError,
    SceneObject,
    Transform,
)
from laser_aligner.project.sketch import linked_transform_updates


def _sketch():
    document = ProjectDocument.new()
    base = document.add_object(SceneObject.rectangle(
        document.active_layer_id, center=(40, 20), width_mm=80, height_mm=40, is_sketch_guide=True,
    ))
    hole = document.add_object(SceneObject.circle(
        document.active_layer_id, center=(40, 20), diameter_mm=6, sketch_center_id=base.id,
    ))
    return document, base, hole


def test_centered_hole_follows_corner_anchored_resize_after_save_reopen_and_undo(tmp_path):
    original, base, hole = _sketch()
    path = save_project(original, tmp_path / "label")
    assert json.loads(path.read_text(encoding="utf-8"))["schema_version"] == PROJECT_SCHEMA_VERSION == 7
    document = load_project(path)
    base, hole = document.get_object(base.id), document.get_object(hole.id)
    assert hole.sketch_center_id == base.id
    assert base.is_sketch_guide and hole.is_sketch_guide and hole.is_sketch_circle
    requested = base.transform.copy(x_mm=60, width_mm=120)
    preview = linked_transform_updates(document, {base.id: requested})
    assert preview[hole.id] == Transform(60, 20, 6, 6)
    assert hole.transform == Transform(40, 20, 6, 6)
    stack = CommandStack()
    revision = document.revision
    stack.execute(UpdateObjectShapeCommand(document, base.id, requested, {"corner_radius_mm": 2}))
    assert document.revision == revision + 1
    assert hole.transform == preview[hole.id] and base.transform == requested
    assert stack.undo()
    assert base.transform == Transform(40, 20, 80, 40)
    assert hole.transform == Transform(40, 20, 6, 6)
    assert stack.redo() and hole.transform == preview[hole.id]
    autosave = save_autosave(document, project_path=path, autosave_root=tmp_path / "backups")
    assert load_project(autosave).to_dict() == document.to_dict()
    save_project(document, path)
    assert load_project(path.with_suffix(".e3laser.bak")).to_dict() == original.to_dict()


def test_diameter_is_independent_and_detach_is_reversible():
    document, base, hole = _sketch()
    stack = CommandStack()
    stack.execute(UpdateTransformCommand(document, hole.id, Transform(40, 20, 8, 8)))
    document.update_transform(base.id, Transform(62, 50, 125, 40, 30))
    assert hole.transform == Transform(62, 50, 8, 8)
    stack.execute(DetachSketchCenterCommand(document, hole.id))
    assert hole.sketch_center_id is None and hole.is_sketch_circle
    assert stack.undo() and hole.sketch_center_id == base.id
    assert stack.redo()
    document.update_transform(base.id, Transform(35, 30, 35, 30))
    assert hole.transform == Transform(62, 50, 8, 8)


def test_conflicting_moves_locks_and_ovals_fail_atomically():
    document, base, hole = _sketch()
    stack = CommandStack()
    before = document.to_dict()
    for changes in (
        {hole.id: Transform(42, 20, 6, 6)},
        {base.id: Transform(65, 35, 30, 20), hole.id: Transform(65, 30, 6, 6)},
        {base.id: Transform(65, 35, 40, 20), hole.id: Transform(65, 35, 3, 3)},
        {hole.id: Transform(40, 20, 6, 4)},
    ):
        with pytest.raises(ValueError, match="circle"):
            stack.execute(UpdateTransformsCommand(document, changes))
        assert document.to_dict() == before and not stack.can_undo
    hole.locked = True
    with pytest.raises(ValueError, match="Unlock"):
        document.update_transform(base.id, base.transform.copy(x_mm=35))
    assert base.transform.x_mm == 40
    document.update_transform(base.id, base.transform.copy(width_mm=100))
    assert hole.transform == Transform(40, 20, 6, 6)


@pytest.mark.parametrize("replace", [False, True])
def test_delete_or_replace_parent_detaches_retained_circle_and_undo_restores_link(replace):
    document, base, hole = _sketch()
    stack = CommandStack()
    command = (
        ReplaceObjectsCommand(document, [base.id], [SceneObject.rectangle(base.layer_id)])
        if replace else RemoveObjectsCommand(document, [base.id])
    )
    stack.execute(command)
    for _ in range(2):
        assert hole.sketch_center_id is None and hole.is_sketch_circle and hole.is_sketch_guide
        assert hole.transform == Transform(40, 20, 6, 6)
        document.validate()
        assert stack.undo() and hole.sketch_center_id == base.id
        document.validate()
        assert stack.redo()


def test_batch_order_and_duplicate_link_identity():
    document, base, hole = _sketch()
    document.objects.reverse()
    stack = CommandStack()
    stack.execute(RemoveObjectsCommand(document, [base.id, hole.id]))
    assert stack.undo() and document.objects == [hole, base]
    assert stack.redo() and stack.undo() and hole.sketch_center_id == base.id
    clone = DuplicateObjectsCommand(document, [hole.id, base.id])
    stack.execute(clone)
    new_hole, new_base = clone.duplicates
    assert new_hole.sketch_center_id == new_base.id != base.id
    assert stack.undo() and stack.redo()
    assert new_hole.sketch_center_id == new_base.id
    assert document.duplicate_objects([hole.id])[0].sketch_center_id is None
    document.validate()
    another = ProjectDocument(layers=document.layers)
    stack = CommandStack()
    stack.execute(AddObjectsCommand(another, [hole, base]))
    assert stack.undo() and stack.redo()
    assert another.objects[0].sketch_center_id == base.id
    another.validate()


@pytest.mark.parametrize("same_layer", [True, False])
def test_only_explicit_promotion_enables_output_and_undo_reinstates_guide(same_layer):
    document, base, hole = _sketch()
    output = document.layers[0] if same_layer else document.add_layer()
    output.output_enabled = True
    layer_before = hole.layer_id
    assert document.visible_output_objects() == []
    stack = CommandStack()
    stack.execute(AssignLayerCommand(document, [hole.id], output.id))
    assert document.visible_output_objects() == [] and hole.is_sketch_guide
    assert stack.undo()
    stack.execute(AssignLayerCommand(
        document, [hole.id], output.id, promote_guides=True, confirm_output_change=True,
    ))
    assert document.visible_output_objects() == [hole] and not hole.is_sketch_guide
    assert hole.is_sketch_circle and hole.sketch_center_id == base.id and base.is_sketch_guide
    assert stack.undo() and hole.is_sketch_guide and hole.layer_id == layer_before
    assert document.visible_output_objects() == []
    assert stack.redo() and document.visible_output_objects() == [hole]
    reopened = document.clone()
    assert reopened.get_object(hole.id).sketch_center_id == base.id
    assert not reopened.get_object(hole.id).is_sketch_guide


def test_legacy_ellipse_stays_independent_even_when_already_centered():
    document = ProjectDocument.new()
    rectangle = document.add_object(SceneObject.rectangle(document.active_layer_id))
    ellipse = document.add_object(SceneObject.ellipse(document.active_layer_id, width_mm=6, height_mm=6))
    raw = document.to_dict()
    assert raw["schema_version"] == 6 and all("sketch" not in item for item in raw["objects"])
    reopened = ProjectDocument.from_dict(raw)
    oval = reopened.get_object(ellipse.id)
    assert oval.is_output_geometry and not oval.is_sketch_circle and oval.sketch_center_id is None
    reopened.update_transform(rectangle.id, rectangle.transform.copy(x_mm=40))
    reopened.update_transform(oval.id, oval.transform.copy(height_mm=9))
    assert oval.transform == Transform(0, 0, 6, 9)


@pytest.mark.parametrize("invalid", [
    "missing_guide", "wrong_role", "unknown_field", "bad_id", "dangling", "self_link",
    "mismatch", "oval", "stock", "old_schema", "non_circle", "invalid_guide_type", "empty_record",
])
def test_reject_malformed_or_unversioned_sketch(invalid):
    document, base, hole = _sketch()
    raw = document.to_dict()
    parent, child = raw["objects"]
    sketch = child["sketch"]
    if invalid == "missing_guide":
        del sketch["guide"]
    elif invalid == "wrong_role":
        sketch["circle"] = "true"
    elif invalid == "unknown_field":
        sketch["operation"] = "cut"
    elif invalid == "bad_id":
        sketch["center_id"] = 1
    elif invalid == "dangling":
        sketch["center_id"] = "missing"
    elif invalid == "self_link":
        sketch["center_id"] = hole.id
    elif invalid == "mismatch":
        child["transform"]["x_mm"] += 0.5
    elif invalid == "oval":
        child["transform"]["width_mm"] += 1
    elif invalid == "stock":
        del parent["sketch"]
        parent["metadata"]["e3_role"] = "stock_boundary"
    elif invalid == "old_schema":
        raw["schema_version"] = 6
    elif invalid == "non_circle":
        parent["sketch"]["center_id"] = base.id
    elif invalid == "invalid_guide_type":
        sketch["guide"] = 0
    elif invalid == "empty_record":
        parent["sketch"]["guide"] = False
    with pytest.raises(ProjectFormatError):
        ProjectDocument.from_dict(raw)
