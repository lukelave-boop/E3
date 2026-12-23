"""File-level compatibility and center constraints for cutting templates."""
import json

import pytest

from laser_aligner.project import ProjectDocument, SceneObject
from laser_aligner.project.history import CommandStack, UpdateTransformCommand
from laser_aligner.templates import (
    TEMPLATE_SCHEMA_VERSION,
    CutTemplate,
    TemplateFormatError,
    TemplateLibrary,
    instantiate_template,
    template_from_project,
)


def _pair(*, linked=True):
    project = ProjectDocument.new("Label")
    rect = project.add_object(SceneObject.rectangle(
        project.active_layer_id, center=(40, 20), width_mm=80, height_mm=40,
    ))
    hole = SceneObject.circle(
        project.active_layer_id, center=(40, 20), diameter_mm=6,
        sketch_center_id=rect.id if linked else None,
    )
    hole.is_sketch_guide = False
    project.add_object(hole)
    return template_from_project(project, "Label with hole")


def _check_0_8_72_header(raw):
    # The released reader rejects other schemas before its object parser
    # can silently discard the unrecognized sketch field.
    schema = raw["schema_version"]
    if schema != 1:
        raise TemplateFormatError(f"Unsupported template schema {schema}; expected 1")


@pytest.mark.parametrize("linked", [True, False], ids=["linked", "independent-circle"])
def test_sketch_template_requires_a_new_reader(tmp_path, linked):
    library = TemplateLibrary(tmp_path)
    template = _pair(linked=linked)
    path = library.save(template)
    raw = json.loads(path.read_text(encoding="utf-8"))
    assert raw["schema_version"] == template.schema_version == TEMPLATE_SCHEMA_VERSION == 2
    with pytest.raises(TemplateFormatError, match="Unsupported template schema 2"):
        _check_0_8_72_header(raw)
    assert library.load(path).to_dict() == template.to_dict()


@pytest.mark.parametrize("draft", [False, True], ids=["new", "early-schema-1-sketch"])
def test_loaded_template_keeps_center_when_resized_and_upgrades_on_save(tmp_path, draft):
    library = TemplateLibrary(tmp_path)
    path = library.save(_pair())
    if draft:
        raw = json.loads(path.read_text(encoding="utf-8"))
        raw["schema_version"] = 1
        path.write_text(json.dumps(raw), encoding="utf-8")
    before = path.read_bytes()
    template = library.load(path)
    assert path.read_bytes() == before
    assert library.replace(template) == path
    assert json.loads(path.read_text(encoding="utf-8"))["schema_version"] == 2
    restored = library.load(path)
    project = ProjectDocument.new()
    rect, hole = instantiate_template(restored, 40, 20, target_layer_id=project.active_layer_id)
    assert rect.id != restored.objects[0].id
    assert hole.sketch_center_id == rect.id
    project.add_object(rect)
    project.add_object(hole)
    history = CommandStack()
    history.execute(UpdateTransformCommand(project, rect.id, rect.transform.copy(x_mm=60, width_mm=120)))
    assert rect.transform.x_mm == hole.transform.x_mm == 60
    assert hole.transform.width_mm == hole.transform.height_mm == 6
    assert history.undo() and hole.transform.x_mm == 40
    assert history.redo() and hole.transform.x_mm == 60
    project.validate()


def test_legacy_ellipse_with_equal_axes_is_not_promoted_to_a_sketch(tmp_path):
    project = ProjectDocument.new()
    project.add_object(SceneObject.rectangle(
        project.active_layer_id, center=(40, 20), width_mm=80, height_mm=40,
    ))
    project.add_object(SceneObject.ellipse(
        project.active_layer_id, center=(40, 20), width_mm=6, height_mm=6,
    ))
    library = TemplateLibrary(tmp_path)
    path = library.save(template_from_project(project, "Legacy"))
    raw = json.loads(path.read_text(encoding="utf-8"))
    assert raw["schema_version"] == 1
    _check_0_8_72_header(raw)
    loaded = library.load(path)
    assert loaded.schema_version == 1 and loaded.to_dict() == raw
    assert not loaded.objects[1].is_sketch_circle
    assert loaded.objects[1].sketch_center_id is None


@pytest.mark.parametrize("schema", [1, 2])
def test_dangling_template_center_is_rejected_in_both_schemas(schema):
    raw = _pair().to_dict()
    raw["schema_version"] = schema
    raw["objects"][1]["sketch"]["center_id"] = "missing"
    with pytest.raises(TemplateFormatError, match="existing non-stock rectangle"):
        CutTemplate.from_dict(raw)
