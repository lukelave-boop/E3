"""Assign individual vector contours to reviewed Raster or Vector layers."""

from __future__ import annotations

from collections.abc import Mapping
from copy import deepcopy
from dataclasses import replace

from .history import Command
from .image_outline import validate_outline_metadata
from .model import (
    DEFAULT_LAYER_COLORS,
    LayerMode,
    ObjectKind,
    OperationLayer,
    ProjectDocument,
    SceneObject,
)
from .path_geometry import PathCubicSegment, PathSubpath

_LABELS = {LayerMode.RASTER: "Raster", LayerMode.LINE: "Vector"}


def can_rasterize_subpath(subpath: PathSubpath) -> bool:
    """Require a closed contour, including a G-code stroke returning exactly to its start."""
    if not subpath.closed and subpath.segments[-1].to != subpath.start:
        return False
    # A point or a line traced back on itself cannot enclose an engraving area.
    x, y = subpath.start
    direction = None
    for segment in subpath.segments:
        points = (segment.to,)
        if isinstance(segment, PathCubicSegment):
            points = (segment.control_1, segment.control_2, segment.to)
        for px, py in points:
            if (px, py) == subpath.start:
                continue
            if direction is None:
                direction = (px - x, py - y)
            elif direction[0] * (py - y) != direction[1] * (px - x):
                return True
    return False


def _split(
    source: SceneObject,
    choices: dict[int, LayerMode],
    layers: dict[LayerMode, OperationLayer],
) -> tuple[SceneObject, ...]:
    """Keep a source's contours together per operation so fill rules still see holes."""
    paths = source.path_geometry() if source.kind in {ObjectKind.PATH, ObjectKind.POLYGON} else None
    if paths is None and source.kind not in {ObjectKind.RECTANGLE, ObjectKind.ELLIPSE, ObjectKind.LINE}:
        raise ValueError("Select vector artwork to assign individual contours")
    count = len(paths.subpaths) if paths else 1
    if any(index >= count for index in choices):
        raise ValueError("The selected contour no longer exists")
    if source.kind is ObjectKind.LINE and choices[0] is LayerMode.RASTER:
        raise ValueError("An open line requires Vector")

    grouped: dict[LayerMode | None, list[PathSubpath]] = {}
    if paths:
        for index, subpath in enumerate(paths.subpaths):
            mode = choices.get(index)
            if mode is LayerMode.RASTER:
                if not can_rasterize_subpath(subpath):
                    raise ValueError("Raster requires a closed contour. Use Vector for an open stroke.")
                if not subpath.closed:
                    subpath = replace(subpath, closed=True)
            grouped.setdefault(mode, []).append(subpath)
    else:
        grouped[choices[0]] = []

    pieces = []
    metadata = source.metadata.copy()
    if len(grouped) > 1:
        # A fragment no longer represents the complete original camera trace.
        metadata.pop("trace_orientation_eligible", None)
    for mode in (None, *layers):
        if mode not in grouped:
            continue
        geometry = replace(paths, subpaths=tuple(grouped[mode])).to_dict() if paths else source.geometry
        if mode is None:
            # Keep untouched contours in the source group on their original layer.
            piece = replace(source, geometry=geometry, metadata=metadata, transform=source.transform.copy())
        else:
            piece = SceneObject(
                name=f"{source.name} · {_LABELS[mode]}",
                kind=source.kind,
                layer_id=layers[mode].id,
                geometry=geometry,
                transform=source.transform.copy(),
                metadata=metadata,
            )
        pieces.append(piece)
        # Preserve the embedded source once, even after repeated splits.
        metadata.pop("source_svg", None)
    return tuple(pieces)


class PartOperationsCommand(Command):
    """Apply a complete assignment in one history entry, preserving object order."""

    description = "Assign Raster and Vector parts"

    def __init__(
        self, project: ProjectDocument, assignments: Mapping[tuple[str, int], LayerMode]
    ) -> None:
        self.project = project
        if not assignments:
            raise ValueError("Assign at least one part to Raster or Vector")
        by_object: dict[str, dict[int, LayerMode]] = {}
        for (object_id, index), mode in assignments.items():
            if type(index) is not int or index < 0:
                raise ValueError("Invalid contour index")
            if not isinstance(mode, LayerMode) or mode not in _LABELS:
                raise ValueError("Choose Raster or Vector for each assigned part")
            by_object.setdefault(object_id, {})[index] = mode

        modes = set(assignments.values())
        layers = {}
        priority = max(layer.priority for layer in project.layers) + 1
        for mode, label in _LABELS.items():
            if mode in modes:
                index = len(project.layers) + len(layers)
                layers[mode] = OperationLayer(
                    name=f"{label} parts",
                    mode=mode,
                    power_percent=0.0,
                    output_enabled=False,
                    color=DEFAULT_LAYER_COLORS[index % len(DEFAULT_LAYER_COLORS)],
                    priority=priority + len(layers),
                )
        self._layers = tuple(layers.values())
        self.layer_ids = tuple(layer.id for layer in self._layers)
        self._pieces: dict[str, tuple[SceneObject, ...]] = {}
        originals: dict[str, SceneObject] = {}
        source_layers = {layer.id: layer for layer in project.layers}
        center_targets = {item.sketch_center_id for item in project.objects if item.sketch_center_id}
        for source in project.objects:
            if source.id not in by_object:
                continue
            if source.is_stock_boundary or source.locked:
                raise ValueError("Locked objects and stock boundaries cannot be split")
            if not source.visible or not source_layers[source.layer_id].visible:
                raise ValueError("Show the selected object and its layer before assigning parts")
            outline = validate_outline_metadata(source)
            if outline and outline["linked"]:
                raise ValueError("Detach the linked image outline before assigning parts")
            originals[source.id] = source
            choices = by_object[source.id]
            if source.is_sketch_guide or source.is_sketch_circle or source.id in center_targets:
                # Sketch primitives have a single contour. Replacing their IDs
                # would break a center reference on either side of the edit.
                if choices.keys() != {0} or source.kind not in {ObjectKind.RECTANGLE, ObjectKind.ELLIPSE}:
                    raise ValueError("Select the whole sketch circle or rectangle to assign an operation")
                self._pieces[source.id] = (
                    replace(
                        source,
                        layer_id=layers[choices[0]].id,
                        is_sketch_guide=False,
                        transform=source.transform.copy(),
                        group_id=None,
                    ),
                )
            else:
                self._pieces[source.id] = _split(source, choices, layers)
        if by_object.keys() != self._pieces.keys():
            raise ValueError("The selected object no longer exists")
        self._originals = deepcopy(originals)
        self._source_layers = deepcopy({item.layer_id: source_layers[item.layer_id] for item in originals.values()})
        self.result_ids = tuple(
            piece.id for parts in self._pieces.values() for piece in parts if piece.layer_id in self.layer_ids
        )

    def _apply(self, layers: list[OperationLayer], swaps: dict[str, tuple[SceneObject, ...]]) -> None:
        # A single replace-all command would move non-adjacent sources together.
        # Validate the complete proposed project before publishing either list.
        objects = [piece for item in self.project.objects for piece in swaps.get(item.id, (item,))]
        candidate = replace(self.project, layers=layers, objects=objects)
        self.project.layers[:] = candidate.layers
        self.project.objects[:] = candidate.objects
        self.project.touch()

    def redo(self) -> None:
        current = {obj.id: obj for obj in self.project.objects if obj.id in self._originals}
        layers = {layer.id: layer for layer in self.project.layers if layer.id in self._source_layers}
        if current != self._originals or layers != self._source_layers:
            raise ValueError("The selected artwork or its layer changed. Review the parts again.")
        self._apply([*self.project.layers, *deepcopy(self._layers)], self._pieces)
        # Once removed, the actual objects can serve as our undo snapshots.
        self._originals = current

    def undo(self) -> None:
        swaps = {piece.id: () for parts in self._pieces.values() for piece in parts}
        for object_id, parts in self._pieces.items():
            swaps[parts[0].id] = (self._originals[object_id],)
        # While the originals are editable again, keep an independent redo guard.
        expected = deepcopy(self._originals)
        self._apply([layer for layer in self.project.layers if layer.id not in self.layer_ids], swaps)
        self._originals = expected


def make_part_operations_command(
    project: ProjectDocument, assignments: Mapping[tuple[str, int], LayerMode],
) -> PartOperationsCommand:
    """Use native contour indices for paths and index zero for primitive shapes."""
    return PartOperationsCommand(project, assignments)
