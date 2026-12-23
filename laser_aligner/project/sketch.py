"""Relationships for sketch circles on the desktop project canvas."""
from __future__ import annotations

from collections.abc import Iterable, Mapping

from .model import ObjectKind, ProjectDocument, ProjectFormatError, SceneObject, Transform


def validate_sketch_links(items: Iterable[SceneObject], available: Iterable[SceneObject]) -> None:
    """Check each center reference against the complete post-edit object set."""
    by_id = None
    for item in items:
        item.validate_sketch()
        if item.sketch_center_id is None:
            continue
        if by_id is None:
            by_id = {obj.id: obj for obj in available}
        parent = by_id.get(item.sketch_center_id)
        if parent is None or parent.kind is not ObjectKind.RECTANGLE or parent.is_stock_boundary:
            raise ProjectFormatError("A linked circle needs an existing non-stock rectangle")
        if (item.transform.x_mm, item.transform.y_mm) != (parent.transform.x_mm, parent.transform.y_mm):
            raise ProjectFormatError("A linked circle must share its rectangle's center")


def linked_transform_updates(
    document: ProjectDocument, transforms: Mapping[str, Transform],
    *, allow_linked_driver: bool = False,
) -> dict[str, Transform]:
    """Resolve a complete preview or commit without changing model state."""
    from .image_outline import linked_transform_updates as image_updates

    after = image_updates(document, transforms, allow_linked_driver=allow_linked_driver)
    for circle in document.objects:
        if not circle.is_sketch_circle:
            continue
        parent_id = circle.sketch_center_id
        requested = after.get(circle.id)
        if requested is None and parent_id not in after:
            continue
        updated = requested if requested is not None else circle.transform
        if updated.width_mm != updated.height_mm:
            raise ValueError("A sketch circle needs one diameter. Set equal width and height.")
        if parent_id is not None:
            parent = after[parent_id] if parent_id in after else document.get_object(parent_id).transform
            if requested is not None and (updated.x_mm, updated.y_mm) != (parent.x_mm, parent.y_mm):
                raise ValueError("This circle is centered on a rectangle. Detach its center to move it separately.")
            if parent_id in after and updated.width_mm != circle.transform.width_mm:
                raise ValueError("A linked circle keeps its diameter when scaling the rectangle. Resize the circle separately.")
            updated = updated.copy(x_mm=parent.x_mm, y_mm=parent.y_mm)
        if circle.locked and updated != circle.transform:
            raise ValueError("Unlock the circle before changing its size or moving its center.")
        after[circle.id] = updated
    return after
