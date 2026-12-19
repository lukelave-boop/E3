"""Vector part selection keeps imported artwork editable and opt-in for output."""

from __future__ import annotations

from dataclasses import replace

import pytest

from laser_aligner.project.gcode_import import parse_gcode_project
from laser_aligner.project.history import CommandStack, UpdateLayerCommand, UpdateTransformCommand
from laser_aligner.project.io import load_project, save_project
from laser_aligner.project.lightburn import parse_lightburn_project
from laser_aligner.project.model import (
    OBJECT_ROLE_KEY,
    STOCK_BOUNDARY_ROLE,
    LayerMode,
    ObjectKind,
    ProjectDocument,
    SceneObject,
    Transform,
)
from laser_aligner.project.part_operations import can_rasterize_subpath, make_part_operations_command
from laser_aligner.project.path_geometry import (
    NativePathGeometry,
    PathCubicSegment,
    PathFillRule,
    PathLineSegment,
    PathSubpath,
    reverse_subpath,
)
from laser_aligner.project.svg_import import load_svg_project
from laser_aligner.project.toolpath import _scanline_rows


def _square(radius):
    return PathSubpath(
        (-radius, -radius),
        (
            PathLineSegment((radius, -radius)),
            PathLineSegment((radius, radius)),
            PathLineSegment((-radius, radius)),
        ),
        closed=True,
    )


def _content(project):
    return [layer.to_dict() for layer in project.layers], [obj.to_dict() for obj in project.objects]


def test_mixed_grouped_assignment_preserves_placement_order_and_history(tmp_path):
    project = ProjectDocument.new()
    active = project.active_layer_id
    source_layer = project.add_layer(mode=LayerMode.FILL)
    source_layer.priority = 40
    source_layer.power_percent = 76
    geometry = NativePathGeometry(
        (
            _square(0.5),
            PathSubpath((0, 0), (PathCubicSegment((0.1, 0.17), (0.2, 0.05), (0.25, 0.4)),), closed=True),
            _square(0.2),
            _square(0.1),
        ),
        fill_rule=PathFillRule.NONZERO,
    )
    original = SceneObject.native_path(
        source_layer.id, geometry, transform=Transform(57, 68, 12, 32, -38.5, True, False),
        source_svg="<svg/>", source_name="card.svg",
    )
    untouched = SceneObject.ellipse(active)
    last = SceneObject.rectangle(active, corner_radius_mm=1.5)
    for item in (original, untouched, last):
        item.group_id = "group"
        project.add_object(item)
    before = _content(project)
    stack = CommandStack()
    command = make_part_operations_command(project, {
        (last.id, 0): LayerMode.RASTER,
        (original.id, 2): LayerMode.RASTER,
        (original.id, 1): LayerMode.LINE,
        (original.id, 0): LayerMode.RASTER,
    })
    assert _content(project) == before
    stack.execute(command)
    assert stack.depth == 1
    assert project.active_layer_id == active
    assert _content(project)[0][:2] == before[0]
    assert tuple(layer.id for layer in project.layers[2:]) == command.layer_ids
    assert [layer.mode for layer in project.layers[2:]] == [LayerMode.RASTER, LayerMode.LINE]
    assert [layer.priority for layer in project.layers[2:]] == [41, 42]
    assert all(
        layer.visible and not layer.output_enabled and layer.power_percent == 0 and not layer.air_assist
        for layer in project.layers[2:]
    )
    remaining, raster, vector, other, rounded = project.objects
    assert other is untouched
    assert project.group_members("group") == [remaining, untouched]
    assert command.result_ids == (raster.id, vector.id, rounded.id)
    assert all(project.get_object(item_id).group_id is None for item_id in command.result_ids)
    assert raster.layer_id == rounded.layer_id == command.layer_ids[0]
    assert vector.layer_id == command.layer_ids[1]
    assert rounded.kind == last.kind and rounded.geometry == last.geometry
    assert remaining.layer_id == source_layer.id and remaining.id == original.id
    assert remaining.path_geometry() == replace(geometry, subpaths=(geometry.subpaths[3],))
    assert raster.path_geometry() == replace(geometry, subpaths=geometry.subpaths[::2])
    assert vector.path_geometry() == replace(geometry, subpaths=(geometry.subpaths[1],))
    for part in (remaining, raster, vector):
        assert part.transform == original.transform
        assert part.transform is not original.transform
        assert part.metadata["source_name"] == "card.svg"
    assert [obj.metadata.get("source_svg") for obj in (remaining, raster, vector)] == ["<svg/>", None, None]
    after = _content(project)
    assert _content(load_project(save_project(project, tmp_path / "parts.e3laser"))) == after

    reviewed = replace(project.layers[-1], output_enabled=True, power_percent=10.0)
    stack.execute(UpdateLayerCommand(project, reviewed.id, reviewed))
    stack.execute(UpdateTransformCommand(project, vector.id, vector.transform.copy(x_mm=100)))
    assert remaining.transform == raster.transform == original.transform
    assert stack.undo()
    assert stack.undo() and _content(project) == after
    assert stack.undo() and _content(project) == before
    assert project.objects[0] is original
    assert stack.redo() and _content(project) == after
    assert stack.redo() and project.get_layer(reviewed.id) == reviewed
    assert stack.redo() and project.get_object(vector.id).transform.x_mm == 100


@pytest.mark.parametrize("kind", [ObjectKind.PATH, ObjectKind.POLYGON])
@pytest.mark.parametrize("rule", [PathFillRule.EVENODD, PathFillRule.NONZERO])
def test_compound_holes_survive_raster_assignment_and_actual_scanlines(kind, rule):
    project = ProjectDocument.new()
    hole = _square(0.25)
    if rule is PathFillRule.NONZERO:
        hole = reverse_subpath(hole)
    source = SceneObject(
        layer_id=project.active_layer_id, kind=kind,
        geometry=NativePathGeometry((_square(0.5), hole, _square(0.1)), fill_rule=rule).to_dict(),
    )
    project.add_object(source)
    command = make_part_operations_command(project, {
        (source.id, 0): LayerMode.RASTER, (source.id, 1): LayerMode.RASTER,
        (source.id, 2): LayerMode.LINE,
    })
    command.redo()
    raster, vector = project.objects
    assert raster.kind is kind and vector.kind is kind
    rows = _scanline_rows(raster, project.get_layer(raster.layer_id))
    center = next(row for row in rows if abs(row.points[0, 1]) < 1e-8)
    assert sorted(tuple(sorted(span.points[:, 0])) for span in center.spans) == [(-5, -2.5), (2.5, 5)]


def test_svg_multiple_edits_keep_only_one_embedded_source(tmp_path):
    filename = tmp_path / "badge.svg"
    filename.write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" width="20mm" height="20mm" viewBox="0 0 20 20">'
        '<path d="M1 1 H19 V19 H1 Z M4 4 H16 V16 H4 Z M8 10 H12"/></svg>',
        encoding="utf-8",
    )
    imported = load_svg_project(filename)
    project = ProjectDocument.new()
    source = SceneObject.path(
        project.active_layer_id,
        [
            {"points": [(x, -y) for x, y in line.points], "closed": line.closed}
            for line in imported.geometry.physical_polylines()
        ],
        source_svg=imported.source_text,
        source_name=imported.source_name,
    )
    project.add_object(source)
    before = _content(project)
    history = CommandStack()
    history.execute(make_part_operations_command(project, {(source.id, 2): LayerMode.LINE}))
    history.execute(make_part_operations_command(project, {(source.id, 0): LayerMode.RASTER}))
    assert len(project.objects) == 3
    assert sum("source_svg" in obj.metadata for obj in project.objects) == 1
    assert project.get_object(source.id).metadata["source_svg"] == imported.source_text
    assert all(obj.metadata["source_name"] == "badge.svg" for obj in project.objects)
    after = _content(project)
    assert history.undo() and history.undo() and _content(project) == before
    assert history.redo() and history.redo() and _content(project) == after


def test_gcode_preserves_review_settings_and_only_promotes_closed_raster_loops():
    imported = parse_gcode_project(
        "G21 G90 M4\nG0 X0 Y0\nG1 F1200 S500 X20 Y0\nY10\nX0\nY0\nG0 X5 Y5\nG1 X10 Y5\nM5",
        source_name="card.nc",
    )
    project = ProjectDocument(layers=imported.layers, objects=imported.objects)
    source, = project.objects
    ring, stroke = source.path_geometry().subpaths
    assert not ring.closed and can_rasterize_subpath(ring)
    assert not can_rasterize_subpath(stroke)
    before = _content(project)
    with pytest.raises(ValueError, match="closed"):
        make_part_operations_command(project, {(source.id, 0): LayerMode.LINE, (source.id, 1): LayerMode.RASTER})
    assert _content(project) == before
    command = make_part_operations_command(project, {(source.id, 0): LayerMode.RASTER})
    command.redo()
    remaining, raster = project.objects
    assert remaining.path_geometry().subpaths == (stroke,)
    assert raster.path_geometry().subpaths == (replace(ring, closed=True),)
    assert raster.metadata == remaining.metadata == source.metadata
    assert raster.metadata["gcode_import_review_required"]
    assert not any(layer.output_enabled for layer in project.layers)
    assert project.layers[-1].power_percent == 0
    assert _scanline_rows(raster, project.layers[-1])
    command.undo()
    assert _content(project) == before
    make_part_operations_command(project, {(source.id, 0): LayerMode.LINE}).redo()
    assert project.objects[-1].path_geometry().subpaths == (ring,)


def test_lightburn_individual_group_members_and_same_mode_assignment():
    imported = parse_lightburn_project("""
        <LightBurnProject>
          <Shape Type="Group" CutIndex="0"><Children>
            <Shape Type="Rect" W="10" H="4"><XForm>1 0 0 1 -10 0</XForm></Shape>
            <Shape Type="Ellipse" Rx="2" Ry="2"><XForm>1 0 0 1 10 0</XForm></Shape>
          </Children></Shape>
        </LightBurnProject>
    """)
    project = ProjectDocument(layers=imported.layers, objects=imported.objects)
    before = _content(project)
    first, last = project.objects
    assert first.group_id == last.group_id and first.group_id
    assert project.layers[0].mode is LayerMode.LINE
    history = CommandStack()
    history.execute(make_part_operations_command(project, {(last.id, 0): LayerMode.LINE}))
    new = project.objects[1]
    assert new.layer_id != last.layer_id and new.group_id is None
    assert new.metadata == last.metadata and new.metadata["lightburn_settings_review_required"]
    assert new.transform == last.transform and new.geometry == last.geometry
    assert project.objects[0] is first
    assert project.layers[-1].power_percent == 0 and not project.layers[-1].output_enabled
    assert history.undo() and _content(project) == before


def test_invalid_selections_are_atomic_and_never_close_open_strokes():
    project = ProjectDocument.new()
    line = project.add_object(SceneObject.line(project.active_layer_id))
    ellipse = project.add_object(SceneObject.ellipse(project.active_layer_id))
    before = project.to_dict()
    for invalid in (
        {}, {(line.id, 0): LayerMode.RASTER}, {(ellipse.id, 1): LayerMode.RASTER},
        {(line.id, 0): LayerMode.LINE, ("unknown", 0): LayerMode.LINE},
        {(ellipse.id, -1): LayerMode.LINE}, {(ellipse.id, True): LayerMode.LINE},
        {(ellipse.id, 0): LayerMode.FILL},
    ):
        with pytest.raises(ValueError):
            make_part_operations_command(project, invalid)
        assert project.to_dict() == before
    assert not can_rasterize_subpath(PathSubpath((0, 0), (PathLineSegment((1, 0)),), closed=True))
    ring = _square(0.5)
    gap = PathLineSegment((-0.5, -0.5 + 1e-12))
    assert not can_rasterize_subpath(replace(ring, closed=False, segments=(*ring.segments, gap)))
    assert can_rasterize_subpath(PathSubpath((0, 0), (PathCubicSegment((1, 1), (0, 1), (0, 0)),)))
    make_part_operations_command(project, {(line.id, 0): LayerMode.LINE, (ellipse.id, 0): LayerMode.RASTER}).redo()
    assert project.objects[0].geometry == line.geometry and project.objects[1].kind is ObjectKind.ELLIPSE


@pytest.mark.parametrize("protection", ["lock", "hide", "layer", "stock", "link", "image", "text"])
def test_protected_objects_are_rejected_even_in_mixed_assignments(protection):
    project = ProjectDocument.new()
    eligible = project.add_object(SceneObject.rectangle(project.active_layer_id))
    layer = project.add_layer()
    item = SceneObject.native_path(layer.id, NativePathGeometry((_square(0.5),)))
    if protection == "lock":
        item.locked = True
    elif protection == "hide":
        item.visible = False
    elif protection == "layer":
        layer.visible = False
    elif protection == "stock":
        item.metadata[OBJECT_ROLE_KEY] = STOCK_BOUNDARY_ROLE
    elif protection == "link":
        source = project.add_object(SceneObject(kind=ObjectKind.IMAGE, layer_id=layer.id))
        item.metadata["image_outline"] = {
            "source_id": source.id, "linked": True, "offset_mm": 0, "include_holes": True,
        }
    elif protection in {"image", "text"}:
        item = SceneObject(kind=ObjectKind(protection), layer_id=layer.id)
    project.add_object(item)
    before = project.to_dict()
    with pytest.raises(ValueError):
        make_part_operations_command(project, {(eligible.id, 0): LayerMode.LINE, (item.id, 0): LayerMode.LINE})
    assert project.to_dict() == before


@pytest.mark.parametrize("mutation", ["lock", "layer", "transform", "remove"])
def test_changed_sources_abort_without_partial_commands(mutation):
    project = ProjectDocument.new()
    source = project.add_object(SceneObject.rectangle(project.active_layer_id))
    command = make_part_operations_command(project, {(source.id, 0): LayerMode.RASTER})
    if mutation == "lock":
        source.locked = True
    elif mutation == "layer":
        project.layers[0].visible = False
    elif mutation == "transform":
        source.transform.x_mm += 5
    else:
        project.remove_object(source.id)
    before = project.to_dict()
    history = CommandStack()
    with pytest.raises(ValueError, match="changed"):
        history.execute(command)
    assert not history.can_undo and project.to_dict() == before


def test_failed_redo_preserves_current_document_and_history():
    project = ProjectDocument.new()
    source = project.add_object(SceneObject.ellipse(project.active_layer_id))
    history = CommandStack()
    command = make_part_operations_command(project, {(source.id, 0): LayerMode.RASTER})
    history.execute(command)
    assert history.undo()
    source.locked = True
    before = project.to_dict()
    with pytest.raises(ValueError, match="changed"):
        history.redo()
    assert history.can_redo and project.to_dict() == before
    source.locked = False
    collision = project.add_layer()
    collision.id = command.layer_ids[0]
    before = project.to_dict()
    with pytest.raises(ValueError, match="unique"):
        history.redo()
    assert history.can_redo and project.to_dict() == before
