"""Review individual imported contours before assigning operation layers."""
from __future__ import annotations

from dataclasses import dataclass, replace

from ..project import LayerMode, ObjectKind, SceneObject
from ..project.part_operations import can_rasterize_subpath
from .qt import require_qt
from .workspace import ObjectGraphicsItem, native_painter_path

QtCore, QtGui, QtWidgets = require_qt()

Key = tuple[str, int]
RASTER = "#0877bc"
VECTOR = "#d45b0c"
SELECTED = "#079669"
UNCHANGED = "#485468"


@dataclass(frozen=True)
class _Part:
    path: QtGui.QPainterPath
    bounds: QtCore.QRectF
    closed: bool


def _parts(objects: list[SceneObject]) -> dict[Key, _Part]:
    parts = {}
    for item in objects:
        t = item.transform
        # Match the order of operations in ObjectGraphicsItem, including mirrored rotations.
        frame = QtWidgets.QGraphicsPathItem()
        frame.setPos(t.x_mm, -t.y_mm)
        frame.setRotation(-t.rotation_deg)
        frame.setTransform(QtGui.QTransform.fromScale(-1 if t.mirror_x else 1, -1 if t.mirror_y else 1))
        matrix = frame.sceneTransform()
        if item.kind in {ObjectKind.PATH, ObjectKind.POLYGON}:
            geometry = item.path_geometry()
            for index, contour in enumerate(geometry.subpaths):
                one = replace(geometry, subpaths=(contour,))
                path = matrix.map(native_painter_path(one, t.width_mm, t.height_mm))
                parts[item.id, index] = _Part(path, path.boundingRect(), can_rasterize_subpath(contour))
        elif item.kind in {ObjectKind.RECTANGLE, ObjectKind.ELLIPSE, ObjectKind.LINE}:
            path = matrix.map(ObjectGraphicsItem._path_for_object(item))
            parts[item.id, 0] = _Part(path, path.boundingRect(), item.kind != ObjectKind.LINE)
        else:
            raise ValueError("Select imported paths together, or select a single bitmap image.")
    if not parts:
        raise ValueError("Select artwork with at least one path.")
    return parts


class _PartsView(QtWidgets.QGraphicsView):
    picked = QtCore.Signal(object, bool)

    def __init__(self, parts: dict[Key, _Part], parent):
        super().__init__(parent)
        self.setScene(QtWidgets.QGraphicsScene(self))
        self.setRenderHint(QtGui.QPainter.RenderHint.Antialiasing)
        self.setBackgroundBrush(QtGui.QColor("white"))
        self.setTransformationAnchor(self.ViewportAnchor.AnchorUnderMouse)
        self.setCursor(QtCore.Qt.CursorShape.CrossCursor)
        self.parts = parts
        self.origin = None
        self.pan = None
        self.band = QtWidgets.QRubberBand(QtWidgets.QRubberBand.Shape.Rectangle, self.viewport())
        self.selection = QtGui.QPainterPath()
        bounds = QtCore.QRectF()
        for part in parts.values():
            bounds = bounds.united(part.bounds)
        margin = max(bounds.width(), bounds.height(), 0.01) * 0.05
        self.setSceneRect(bounds.adjusted(-margin, -margin, margin, margin))

    def fit(self):
        self.fitInView(self.sceneRect(), QtCore.Qt.AspectRatioMode.KeepAspectRatio)
        self.base_scale = self.transform().m11()

    def zoom(self, factor):
        if 0.25 <= self.transform().m11() * factor / self.base_scale <= 128:
            self.scale(factor, factor)

    def wheelEvent(self, event):
        self.zoom(1.25 if event.angleDelta().y() > 0 else 0.8)
        event.accept()

    def _hit(self, pos):
        # Prefer the stroke over a surrounding fill. Nested interiors pick the innermost part.
        tolerance = 5 / self.transform().m11()
        stroke = QtGui.QPainterPathStroker()
        stroke.setWidth(2 * tolerance)
        hits = []
        for key, part in self.parts.items():
            box = part.bounds
            if not box.adjusted(-tolerance, -tolerance, tolerance, tolerance).contains(pos):
                continue
            on_edge = stroke.createStroke(part.path).contains(pos)
            if on_edge or (part.closed and part.path.contains(pos)):
                hits.append((not on_edge, box.width() * box.height(), key))
        return {min(hits)[2]} if hits else set()

    def mousePressEvent(self, event):
        point = event.position().toPoint()
        if event.button() == QtCore.Qt.MouseButton.MiddleButton:
            self.pan = point
            self.setCursor(QtCore.Qt.CursorShape.ClosedHandCursor)
        elif event.button() == QtCore.Qt.MouseButton.LeftButton:
            self.origin = point
            self.band.setGeometry(QtCore.QRect(point, point))
        else:
            super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        point = event.position().toPoint()
        if self.pan is not None:
            delta = point - self.pan
            self.horizontalScrollBar().setValue(self.horizontalScrollBar().value() - delta.x())
            self.verticalScrollBar().setValue(self.verticalScrollBar().value() - delta.y())
            self.pan = point
        elif self.origin is not None:
            self.band.setGeometry(QtCore.QRect(self.origin, point).normalized())
            self.band.show()
        else:
            super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        if event.button() == QtCore.Qt.MouseButton.MiddleButton:
            self.pan = None
            self.setCursor(QtCore.Qt.CursorShape.CrossCursor)
        elif event.button() == QtCore.Qt.MouseButton.LeftButton and self.origin is not None:
            self.band.hide()
            point = event.position().toPoint()
            start, self.origin = self.origin, None
            if (point - start).manhattanLength() < QtWidgets.QApplication.startDragDistance():
                keys = self._hit(self.mapToScene(point))
            else:
                rect = QtCore.QRectF(self.mapToScene(start), self.mapToScene(point)).normalized()
                keys = {key for key, part in self.parts.items()
                        if rect.contains(part.bounds.topLeft()) and rect.contains(part.bounds.bottomRight())}
            mods = QtCore.Qt.KeyboardModifier
            self.picked.emit(keys, bool(event.modifiers() & (mods.ControlModifier | mods.ShiftModifier)))
        else:
            super().mouseReleaseEvent(event)

    def drawForeground(self, painter, rect):
        pen = QtGui.QPen(QtGui.QColor(SELECTED), 3)
        pen.setCosmetic(True)
        painter.setPen(pen)
        painter.setBrush(QtCore.Qt.BrushStyle.NoBrush)
        painter.drawPath(self.selection)

    def show_assignments(self, assignments):
        # Compound raster previews must retain the source fill rule and its holes.
        self.scene().clear()
        groups = {}
        for key, part in self.parts.items():
            mode = assignments.get(key)
            group = (key[0], mode)
            if group not in groups:
                groups[group] = QtGui.QPainterPath()
                groups[group].setFillRule(part.path.fillRule())
            groups[group].addPath(part.path)
        for (_, mode), path in groups.items():
            color = {LayerMode.RASTER: RASTER, LayerMode.LINE: VECTOR, None: UNCHANGED}[mode]
            pen = QtGui.QPen(QtGui.QColor(color), 2 if mode else 1.5)
            pen.setCosmetic(True)
            brush = QtGui.QBrush()
            if mode == LayerMode.RASTER:
                fill = QtGui.QColor(color)
                fill.setAlpha(58)
                brush = QtGui.QBrush(fill)
            self.scene().addPath(path, pen, brush)


class VectorPartsDialog(QtWidgets.QDialog):
    def __init__(self, objects: list[SceneObject], parent=None):
        super().__init__(parent)
        self.setWindowTitle("Raster / Vector parts")
        size = self.screen().availableGeometry().size()
        self.resize(min(920, size.width() - 32), min(640, size.height() - 74))
        self.assignments: dict[Key, LayerMode] = {}
        self.selected: set[Key] = set()
        self.view = _PartsView(_parts(objects), self)
        self.view.picked.connect(self.select)
        layout = QtWidgets.QVBoxLayout(self)
        hint = QtWidgets.QLabel(
            "Click a contour or drag around whole parts. Shift-click to add or remove. "
            "Scroll to zoom. Middle-drag to pan."
        )
        hint.setWordWrap(True)
        layout.addWidget(hint)
        toolbar = QtWidgets.QHBoxLayout()
        layout.addLayout(toolbar)

        def button(row, label, action):
            widget = QtWidgets.QPushButton(label)
            widget.setAutoDefault(False)
            widget.clicked.connect(action)
            row.addWidget(widget)
            return widget

        button(toolbar, "Select all", lambda: self.select(set(self.view.parts)))
        button(toolbar, "Closed only", lambda: self.select(
            {k for k in (self.selected or self.view.parts) if self.view.parts[k].closed}
        ))
        button(toolbar, "Clear selection", lambda: self.select(set()))
        toolbar.addStretch()
        for title, factor, tip in (("−", .8, "Zoom out"), ("+", 1.25, "Zoom in")):
            zoom = button(toolbar, title, lambda checked=False, scale=factor: self.view.zoom(scale))
            zoom.setAccessibleName(tip)
            zoom.setToolTip(tip)
            zoom.setFixedWidth(32)
        button(toolbar, "Fit", self.view.fit)
        layout.addWidget(self.view, 1)
        self.status = QtWidgets.QLabel()
        self.status.setWordWrap(True)
        layout.addWidget(self.status)
        explanation = QtWidgets.QLabel(
            "Keep holes with their outer contour for Raster. Gray parts keep their current layer. "
            "New layers start with Output off and 0% power."
        )
        explanation.setWordWrap(True)
        layout.addWidget(explanation)
        bottom = QtWidgets.QHBoxLayout()
        self.raster = button(bottom, "Raster", lambda: self.assign(LayerMode.RASTER))
        self.vector = button(bottom, "Vector", lambda: self.assign(LayerMode.LINE))
        self.keep = button(bottom, "Keep original", lambda: self.assign(None))
        button(bottom, "Reset", self.reset)
        bottom.addStretch()
        self.apply = button(bottom, "Apply", self.accept)
        self.apply.setProperty("role", "primary")
        button(bottom, "Cancel", self.reject)
        layout.addLayout(bottom)
        self.reset()

    def showEvent(self, event):
        super().showEvent(event)
        self.view.fit()

    def select(self, keys: set[Key], toggle=False):
        self.selected = self.selected ^ keys if toggle else set(keys)
        self.view.selection = QtGui.QPainterPath()
        for key in self.selected:
            self.view.selection.addPath(self.view.parts[key].path)
        self.view.viewport().update()
        open_count = sum(not self.view.parts[key].closed for key in self.selected)
        raster = sum(mode == LayerMode.RASTER for mode in self.assignments.values())
        vector = len(self.assignments) - raster
        self.status.setText(
            f'<span style="color:{SELECTED}">■</span> {len(self.selected)} of {len(self.view.parts)} selected'
            f' &nbsp; <span style="color:{RASTER}">■</span> {raster} Raster'
            f' &nbsp; <span style="color:{VECTOR}">■</span> {vector} Vector'
            + (f"  ·  {open_count} open. Choose Closed only to rasterize." if open_count else "")
        )
        self.raster.setEnabled(bool(self.selected) and not open_count)
        self.vector.setEnabled(bool(self.selected))
        self.keep.setEnabled(bool(self.selected.intersection(self.assignments)))
        self.apply.setEnabled(bool(self.assignments and not self.selected))

    def assign(self, mode):
        if mode == LayerMode.RASTER and not self.raster.isEnabled():
            return
        for key in self.selected:
            if mode is None:
                self.assignments.pop(key, None)
            else:
                self.assignments[key] = mode
        self.view.show_assignments(self.assignments)
        self.select(set())

    def reset(self):
        self.assignments.clear()
        self.view.show_assignments(self.assignments)
        self.select(set())
