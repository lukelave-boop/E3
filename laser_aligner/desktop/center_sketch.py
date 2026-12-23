"""Transient, center-first drawing on the desktop workspace."""

from __future__ import annotations

import math
import re
from typing import TYPE_CHECKING

from ..project import Bounds, ObjectKind
from .qt import require_qt

if TYPE_CHECKING:
    from .workspace import WorkspaceView

QtCore, QtGui, QtWidgets = require_qt()
Point = tuple[float, float]
CENTER_TOOLS = {"circle", "center_rectangle"}


class CenterSketch:
    """Keep all incomplete gestures out of the document, history and output."""

    def __init__(self, view: WorkspaceView) -> None:
        self.view = view
        self.center: Point | None = None
        self.pointer: Point | None = None
        self.hover_point: Point | None = None
        self.link_id: str | None = None
        self.press_position: QtCore.QPoint | None = None
        self.width: float | None = None
        self.entry = ""
        self.size_requested = False

    @property
    def circle(self) -> bool:
        return self.view.creation_tool == "circle"

    def _target(self, point: Point, modifiers: QtCore.Qt.KeyboardModifier) -> Point:
        self.link_id = None
        candidate = self.view._snap_and_clamp_machine_point(point)
        doc = self.view._document
        if not self.circle or not doc or modifiers & QtCore.Qt.KeyboardModifier.ShiftModifier:
            return candidate
        # Test against the raw pointer before grid rounding. Prefer the topmost
        # visible rectangle when two centers coincide.
        best = 9.0 / max(abs(self.view.transform().m11()), 1e-6)
        for obj in reversed(doc.objects):
            if obj.kind != ObjectKind.RECTANGLE or obj.is_stock_boundary:
                continue
            item = self.view._items_by_id.get(obj.id)
            if item is None or not item.isVisible() or item.display_transparency == 100:
                continue
            center = (obj.transform.x_mm, obj.transform.y_mm)
            distance = math.dist(point, center)
            if distance < best and doc.work_area.contains(*center):
                best, candidate, self.link_id = distance, center, obj.id
        return candidate

    def move(self, point: Point, modifiers: QtCore.Qt.KeyboardModifier) -> None:
        if self.center is None:
            self.hover_point = point
            self.pointer = self._target(point, modifiers) if self.view.workspace_scene.work_area.contains(*point) else None
        else:
            # A linked center can be off the grid or slightly away from the
            # initial click. Neither offset is an intentional radius.
            center_pixel = self.view.mapFromScene(self.view.workspace_scene.machine_to_scene(*self.center))
            pointer_pixel = self.view.mapFromScene(self.view.workspace_scene.machine_to_scene(*point))
            if point == self.hover_point or pointer_pixel == center_pixel:
                self.pointer = self.center
            elif not self.view.workspace_scene.work_area.contains(*point):
                # Preserve the invalid dimension so the user can correct it.
                # Even grid rounding must not pull an outside click onto the bed.
                self.pointer = point
            else:
                self.pointer = self.view._snap_machine_point(point)
            self.size_requested = False
        self.view.viewport().update()

    def press(self, event: QtGui.QMouseEvent) -> None:
        position = event.position().toPoint()
        point = self.view.workspace_scene.scene_to_machine(self.view.mapToScene(position))
        self.move(point, event.modifiers())
        if self.center is None:
            if self.pointer is not None:
                self.center = self.pointer
                self.press_position = position
                self.view.sketchDraftChanged.emit(True)
        else:
            self._commit()

    def release(self, event: QtGui.QMouseEvent) -> None:
        start, self.press_position = self.press_position, None
        position = event.position().toPoint()
        if start is not None and (position - start).manhattanLength() >= QtWidgets.QApplication.startDragDistance():
            self.move(self.view.workspace_scene.scene_to_machine(self.view.mapToScene(position)), event.modifiers())
            self._commit()

    def _entry_error(self) -> str:
        if not self.entry:
            return ""
        if len(self.entry) > 16:
            return "Use at most 16 characters"
        if not re.fullmatch(r"(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)", self.entry):
            return "Use a decimal in mm"
        if float(self.entry) < self.view._MINIMUM_DRAW_SIZE_MM:
            return f"Minimum {self.view._MINIMUM_DRAW_SIZE_MM:g} mm"
        return ""

    def _bounds(self) -> Bounds:
        cx, cy = self.center
        x, y = self.pointer
        entered = float(self.entry) / 2 if self.entry and not self._entry_error() else 0.0
        if self.circle:
            dx = dy = entered if self.entry else math.hypot(x - cx, y - cy)
        else:
            dx = self.width / 2 if self.width is not None else entered if self.entry else abs(x - cx)
            dy = entered if self.width is not None and self.entry else abs(y - cy)
        return Bounds(cx - dx, cy - dy, cx + dx, cy + dy)

    def _fits(self, bounds: Bounds) -> bool:
        area = self.view.workspace_scene.work_area
        return area.contains(bounds.x_min, bounds.y_min) and area.contains(bounds.x_max, bounds.y_max)

    def _size_error(self, bounds: Bounds) -> str:
        if error := self._entry_error():
            return error
        if not self._fits(bounds):
            return "Outside work area"
        if self.size_requested and not self.view._rectangle_bounds_are_drawable(bounds):
            return f"Minimum {self.view._MINIMUM_DRAW_SIZE_MM:g} mm"
        return ""

    def _commit(self) -> None:
        self.size_requested = True
        bounds = self._bounds()
        if self._size_error(bounds):
            self.view.viewport().update()
            return
        self.view.cancel_shape_draft()
        self.view.sketchCreated.emit(self.view.creation_tool, bounds, self.link_id)

    def type_dimension(self, event: QtGui.QKeyEvent) -> bool:
        if self.center is None:
            return False
        key = event.key()
        if key == QtCore.Qt.Key.Key_Backspace:
            if self.entry:
                self.entry = self.entry[:-1]
            elif self.width is not None:
                self.width = None
        elif key in (QtCore.Qt.Key.Key_Return, QtCore.Qt.Key.Key_Enter):
            if not self.circle and self.width is None and self.entry:
                bounds = self._bounds()
                if not self._entry_error() and self._fits(
                    Bounds(bounds.x_min, self.center[1], bounds.x_max, self.center[1])
                ):
                    self.width = float(self.entry)
                    self.entry = ""
            else:
                self._commit()
        elif event.text() and event.text().isprintable() and (
            event.text() in "0123456789.,-+" or self.entry and not event.text().isspace()
        ):
            if len(self.entry) < 16:
                self.entry += event.text().replace(",", ".")
            elif len(self.entry) == 16:
                self.entry += "…"
        else:
            return False
        self.view.viewport().update()
        return True

    def paint(self, painter: QtGui.QPainter) -> None:
        if self.pointer is None:
            return
        view = self.view
        center = self.center or self.pointer
        where = view.mapFromScene(view.workspace_scene.machine_to_scene(*center))
        label = "Link center  ·  Shift to skip" if self.link_id else ""
        color = QtGui.QColor("#008573") if self.link_id else view._creation_color
        painter.save()
        if self.center:
            b = self._bounds()
            if error := self._size_error(b):
                color = QtGui.QColor("#E34A33")
                label = error
            elif self.link_id:
                label = "Center linked"
            dims = f"Ø {b.width:.3f}" if self.circle else f"{b.width:.3f} × {b.height:.3f}"
            if self.entry or self.width is not None:
                field = "Ø" if self.circle else "W" if self.width is None else f"W {self.width:g}   H"
                dims = f"{field} {self.entry or '…'}"
            label = f"{dims} mm" + (f"   ·   {label}" if label else "")
            pen = QtGui.QPen(color, 1.5)
            pen.setCosmetic(True)
            painter.setPen(pen)
            painter.setBrush(QtCore.Qt.BrushStyle.NoBrush)
            if self._fits(b):
                rect = QtCore.QRectF(b.x_min, -b.y_max, b.width, b.height)
                if self.circle:
                    painter.drawEllipse(rect)
                else:
                    painter.drawRect(rect)
        painter.resetTransform()
        painter.setPen(QtGui.QPen(color, 2))
        painter.setBrush(QtCore.Qt.BrushStyle.NoBrush)
        painter.drawLine(where.x() - 6, where.y(), where.x() + 6, where.y())
        painter.drawLine(where.x(), where.y() - 6, where.x(), where.y() + 6)
        if self.link_id:
            painter.drawEllipse(where, 9, 9)
        if label:
            block = painter.fontMetrics().boundingRect(label).adjusted(-8, -5, 8, 5)
            pos = view.mapFromScene(view.workspace_scene.machine_to_scene(*self.pointer))
            block.moveLeft(max(0, min(pos.x() + 14, view.viewport().width() - block.width())))
            block.moveTop(max(0, min(pos.y() + 14, view.viewport().height() - block.height())))
            painter.setBrush(QtGui.QColor("#15252D"))
            painter.setPen(QtCore.Qt.PenStyle.NoPen)
            painter.drawRoundedRect(block, 4, 4)
            painter.setPen(QtGui.QColor("#FFFFFF"))
            painter.drawText(block, QtCore.Qt.AlignmentFlag.AlignCenter, label)
        painter.restore()
