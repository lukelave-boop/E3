"""Assign portions of an edited bitmap to a linked vector and the retained raster."""
from __future__ import annotations

import math

import cv2
import numpy as np

from ..project.image_edit import default_edit, edit_settings, process_image, subtract_pixel_mask
from ..project.raster_asset import RasterAssetPayload, decode_raster_payload_planes
from .image_editor import _TraceWorker
from .image_processing import verify_edit_source
from .qt import require_qt
from .workspace import native_painter_path

QtCore, QtGui, QtWidgets = require_qt()

_RASTER = "#0877bc"
_VECTOR = "#d45b0c"
_SELECTED = "#079669"


class _PartsView(QtWidgets.QGraphicsView):
    """Source pixel coordinates. Only the gesture overlay changes during dragging."""

    def __init__(self, editor):
        super().__init__(editor)
        self.editor = editor
        self.setScene(QtWidgets.QGraphicsScene(self))
        self.image = self.scene().addPixmap(QtGui.QPixmap())
        self.image.setTransformationMode(QtCore.Qt.TransformationMode.SmoothTransformation)
        pen = QtGui.QPen(QtGui.QColor(_VECTOR), 1.5)
        pen.setCosmetic(True)
        self.outline = self.scene().addPath(QtGui.QPainterPath(), pen)
        self.outline.setPos(editor.columns / 2, editor.rows / 2)
        self.setRenderHint(QtGui.QPainter.RenderHint.Antialiasing)
        self.setSceneRect(0, 0, editor.columns, editor.rows)
        self.setBackgroundBrush(QtGui.QColor("#404449"))
        self.setTransformationAnchor(QtWidgets.QGraphicsView.ViewportAnchor.AnchorUnderMouse)
        self.setMinimumSize(240, 150)
        self.setCursor(QtCore.Qt.CursorShape.CrossCursor)
        self.tool = "connected"
        self.points = []
        self._pan = None

    def fit(self):
        self.fitInView(self.sceneRect(), QtCore.Qt.AspectRatioMode.KeepAspectRatio)

    def zoom(self, factor):
        if .01 <= self.transform().m11() * factor <= 256:
            self.scale(factor, factor)

    def wheelEvent(self, event):
        self.zoom(1.25 if event.angleDelta().y() > 0 else .8)
        event.accept()

    def set_tool(self, tool):
        self.tool = tool
        self.points.clear()
        self.viewport().update()

    def mousePressEvent(self, event):
        if event.button() == QtCore.Qt.MouseButton.MiddleButton:
            self._pan = event.position()
            self.setCursor(QtCore.Qt.CursorShape.ClosedHandCursor)
        elif event.button() == QtCore.Qt.MouseButton.LeftButton:
            point = self.mapToScene(event.position().toPoint())
            if self.tool == "connected":
                self.editor.toggle_connected(math.floor(point.x()), math.floor(point.y()))
            else:
                self.points = [point]
                self.viewport().update()

    def mouseMoveEvent(self, event):
        if self._pan is not None:
            delta = event.position() - self._pan
            self._pan = event.position()
            self.horizontalScrollBar().setValue(self.horizontalScrollBar().value() - round(delta.x()))
            self.verticalScrollBar().setValue(self.verticalScrollBar().value() - round(delta.y()))
        elif self.points:
            point = self.mapToScene(event.position().toPoint())
            if self.tool == "rectangle":
                self.points[1:] = [point]
            elif QtCore.QLineF(self.points[-1], point).length() * self.transform().m11() >= 2:
                self.points.append(point)
            self.viewport().update()

    def mouseReleaseEvent(self, event):
        if event.button() == QtCore.Qt.MouseButton.MiddleButton:
            self._pan = None
            self.setCursor(QtCore.Qt.CursorShape.CrossCursor)
        elif event.button() == QtCore.Qt.MouseButton.LeftButton and self.points:
            points, self.points = self.points, []
            points.append(self.mapToScene(event.position().toPoint()))
            self.viewport().update()
            self.editor.toggle_area(self.tool, [(math.floor(p.x()), math.floor(p.y())) for p in points])

    def drawForeground(self, painter, rect):
        if len(self.points) < 2:
            return
        path = QtGui.QPainterPath()
        if self.tool == "rectangle":
            path.addRect(QtCore.QRectF(self.points[0], self.points[-1]).normalized())
        else:
            path.addPolygon(QtGui.QPolygonF(self.points))
            path.closeSubpath()
        painter.save()
        painter.setPen(QtGui.QPen(QtGui.QColor(_SELECTED), 2 / self.transform().m11(),
                                  QtCore.Qt.PenStyle.DashLine))
        painter.fillPath(path, QtGui.QColor(7, 150, 105, 40))
        painter.drawPath(path)
        painter.restore()


class BitmapPartsDialog(QtWidgets.QDialog):
    """Commit a verified mask and native path together, or discard the draft."""

    def __init__(self, payload: RasterAssetPayload, geometry: dict, width_mm: float,
                 height_mm: float, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Raster / Vector parts")
        gray, source_allowed = decode_raster_payload_planes(payload)
        self.rows, self.columns = gray.shape
        self.settings = edit_settings(geometry) or default_edit(payload.identity.sha256, [self.columns, self.rows])
        verify_edit_source(payload, self.settings)
        self._gray, self._allowed = process_image(gray, geometry, source_allowed=source_allowed)
        self.selected = np.zeros_like(self._allowed)
        self.vector = np.zeros_like(self._allowed)
        self.vector_outline = None
        self._preview = None
        self.hide_source = False
        self._worker = None
        self._default_tolerance = min(254, self.settings["trace"]["tolerance"])
        self._build_ui(width_mm, height_mm)
        self._detect()
        size = self.screen().availableGeometry().size()
        self.resize(min(920, size.width() - 32), min(640, size.height() - 74))

    def _build_ui(self, width_mm, height_mm):
        layout = QtWidgets.QVBoxLayout(self)
        hint = QtWidgets.QLabel("Click marks to toggle them, or drag a rectangle or lasso. "
                                "Choose Vector to outline them. Other marks stay raster.")
        hint.setWordWrap(True)
        layout.addWidget(hint)
        self.controls = QtWidgets.QWidget()
        tools = QtWidgets.QHBoxLayout(self.controls)
        tools.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self.controls)
        self.view = _PartsView(self)

        def button(row, title, action, tip=""):
            control = QtWidgets.QPushButton(title)
            control.setAutoDefault(False)
            control.setToolTip(tip)
            control.clicked.connect(action)
            row.addWidget(control)
            return control

        self.tool_group = QtWidgets.QButtonGroup(self)
        for tool, title in (("connected", "Connected"), ("rectangle", "Rectangle"), ("lasso", "Lasso")):
            control = button(tools, title, lambda checked=False, key=tool: self.view.set_tool(key))
            control.setCheckable(True)
            self.tool_group.addButton(control)
            control.setChecked(tool == "connected")
        tools.addSpacing(8)
        button(tools, "Select all", self.select_all)
        button(tools, "Clear selection", self.clear_selection)
        tools.addStretch()
        for title, factor, tip in (("−", .8, "Zoom out"), ("+", 1.25, "Zoom in")):
            zoom = button(tools, title, lambda checked=False, scale=factor: self.view.zoom(scale), tip)
            zoom.setAccessibleName(tip)
            zoom.setFixedWidth(32)
        button(tools, "Fit", self.view.fit)
        self.view.setToolTip("Scroll to zoom. Drag with the middle mouse button to pan.")
        layout.addWidget(self.view, 1)

        options = QtWidgets.QHBoxLayout()
        layout.addLayout(options)
        options.addWidget(QtWidgets.QLabel(f"{width_mm:g} × {height_mm:g} mm"))
        options.addStretch()
        for name, color in (("Raster", _RASTER), ("Vector", _VECTOR), ("Selected", _SELECTED)):
            label = QtWidgets.QLabel(f'<span style="color:{color}">■</span> {name}')
            options.addWidget(label)
            options.addSpacing(8)
        options.addStretch()
        options.addWidget(QtWidgets.QLabel("White tolerance"))
        self.tolerance = QtWidgets.QSpinBox()
        self.tolerance.setRange(0, 254)
        self.tolerance.setValue(self._default_tolerance)
        self.tolerance.setAccessibleName("White tolerance")
        self.tolerance.setToolTip("Raise to ignore pale backgrounds when picking. Lower to pick lighter marks. "
                                  "Gray pixels stay raster. Changing tolerance clears only the selection.")
        self.tolerance.valueChanged.connect(self._detect)
        options.addWidget(self.tolerance)
        self.status = QtWidgets.QLabel()
        self.status.setWordWrap(True)
        self.status.setTextFormat(QtCore.Qt.TextFormat.PlainText)
        layout.addWidget(self.status)
        self.pale = QtWidgets.QLabel("Gray pixels stay raster. Lower White tolerance to select them.")
        self.pale.setWordWrap(True)
        layout.addWidget(self.pale)
        actions = QtWidgets.QHBoxLayout()
        layout.addLayout(actions)
        self.raster_button = button(actions, "Raster", lambda: self.assign(False), "Keep selection as raster")
        self.vector_button = button(actions, "Vector", lambda: self.assign(True), "Outline selection and remove it from raster")
        self.reset_button = button(actions, "Reset", self.reset)
        actions.addStretch()
        self.outside_only = QtWidgets.QCheckBox("Outside edges only")
        self.outside_only.setToolTip("Trace one outside edge per mark. Leave unchecked to trace inner edges too.")
        self.outside_only.toggled.connect(self._invalidate_preview)
        actions.addWidget(self.outside_only)
        self.preview_button = button(actions, "Preview edges", self.preview)
        actions.addStretch()
        self.apply_button = button(actions, "Apply", self.accept)
        self.apply_button.setProperty("role", "primary")
        button(actions, "Cancel", self.reject)

    def showEvent(self, event):
        super().showEvent(event)
        self.view.fit()

    def _detect(self):
        self.selected.fill(False)
        self.marks = self._allowed & (self._gray < 255 - self.tolerance.value())
        self._refresh()

    def toggle_connected(self, x, y):
        if not (0 <= x < self.columns and 0 <= y < self.rows):
            return
        pixels = (self.marks | self.vector).astype(np.uint8)
        if not pixels[y, x]:
            self.status.setText("No mark here. Click a colored pixel or lower White tolerance.")
            return
        cv2.floodFill(pixels, None, (x, y), 2, flags=8)
        self.selected[pixels == 2] = not self.selected[y, x]
        self._refresh()

    def toggle_area(self, tool, points):
        area = np.zeros(self._gray.shape, np.uint8)
        if tool == "rectangle":
            cv2.rectangle(area, points[0], points[-1], 1, -1)
        elif len(points) >= 3:
            cv2.fillPoly(area, [np.asarray(points, np.int32)], 1)
        inside = (self.marks | self.vector) & (area != 0)
        self.selected[inside] = not self.selected[inside].all()
        self._refresh()

    def select_all(self):
        self.selected[:] = self.marks | self.vector
        self._refresh()

    def clear_selection(self):
        self.selected.fill(False)
        self._refresh()

    def assign(self, vector):
        self.vector[self.selected] = vector
        self._preview = None
        self.clear_selection()

    def reset(self):
        self.vector.fill(False)
        self._preview = None
        self.outside_only.setChecked(False)
        self.tolerance.setValue(self._default_tolerance)
        self.clear_selection()

    def _invalidate_preview(self):
        self._preview = None
        self._refresh()

    def _refresh(self):
        # Tint the grayscale preview, retaining tonal differences in photographs.
        blue = np.array(QtGui.QColor(_RASTER).getRgb()[:3], dtype=float)
        palette = np.rint(blue + (255 - blue) * np.arange(256)[:, None] / 255).astype(np.uint8)
        rgb = palette[self._gray]
        pale = ~self.marks & ~self.vector & (self._gray < 255)
        self.pale.setVisible(bool(pale.any()))
        rgb[pale] = self._gray[pale, None]
        previewing = self._preview is not None and not self.selected.any()
        self.view.outline.setVisible(previewing)
        rgb[self.vector] = 255 if previewing else QtGui.QColor(_VECTOR).getRgb()[:3]
        rgb[self.selected] = QtGui.QColor(_SELECTED).getRgb()[:3]
        image = QtGui.QImage(rgb.data, self.columns, self.rows, rgb.strides[0], QtGui.QImage.Format.Format_RGB888)
        self.view.image.setPixmap(QtGui.QPixmap.fromImage(image))
        count = np.count_nonzero(self.selected)
        assigned = np.count_nonzero(self.vector)
        self.vector_button.setEnabled(bool(count))
        self.raster_button.setEnabled(bool(count))
        self.apply_button.setEnabled(bool(assigned and not count))
        self.preview_button.setEnabled(self.apply_button.isEnabled())
        self.preview_button.setText("Show marks" if previewing else "Preview edges")
        if count:
            self.status.setText(f"{count:,} pixels selected. Choose Raster or Vector, or clear the selection.")
        elif assigned:
            extra = " The empty raster will be hidden." if self._raster_empty() else ""
            label = f"{len(self._preview.subpaths)} vector contours" if previewing else f"{assigned:,} vector pixels"
            self.status.setText(f"{label}. The new path starts with output off and power at 0%.{extra}")
        elif self.marks.any():
            self.status.setText("All marks are raster. Select the ones to outline, then choose Vector.")
        else:
            self.status.setText("No marks detected. Lower White tolerance to include lighter pixels.")

    def _raster_empty(self):
        return not (self._allowed & (self._gray < 255) & ~self.vector).any()

    def preview(self):
        if self._preview is not None:
            self._invalidate_preview()
        else:
            self._trace(apply=False)

    def accept(self):
        if self._worker is not None or self.selected.any() or not self.vector.any():
            return
        if self._preview is None:
            self._trace(apply=True)
            return
        try:
            self.settings = subtract_pixel_mask(self.settings, self.vector)
        except ValueError as exc:
            self.status.setText(f"Cannot separate these marks. {exc}")
            return
        self.vector_outline = self._preview
        self.hide_source = self._raster_empty()
        super().accept()

    def _trace(self, *, apply):
        options = dict(self.settings["trace"], minimum_component_area=1, include_holes=True, smoothing=0.0)
        worker = _TraceWorker(0, self.vector.copy(), options, edited_mask=True,
                              outside_per_mark=self.outside_only.isChecked())
        worker.signals.finished.connect(self._trace_finished)
        self._worker = worker
        self._apply_after_trace = apply
        for widget in (self.controls, self.view, self.tolerance, self.reset_button,
                       self.outside_only, self.preview_button, self.raster_button,
                       self.vector_button, self.apply_button):
            widget.setEnabled(False)
        self.status.setText("Tracing vector outlines…")
        QtCore.QThreadPool.globalInstance().start(worker)

    @QtCore.Slot(int, object, object)
    def _trace_finished(self, generation, native, error):
        if self._worker is None:
            return
        self._worker = None
        for widget in (self.controls, self.view, self.tolerance, self.reset_button, self.outside_only):
            widget.setEnabled(True)
        if native is None or error:
            self._refresh()
            self.status.setText(f"Cannot outline these marks. {error or 'No valid outline was found'}")
            return
        self._preview = native
        self.view.outline.setPath(native_painter_path(native, self.columns, self.rows))
        self._refresh()
        if self._apply_after_trace:
            self.accept()

    def reject(self):
        if self._worker is not None:
            self._worker.cancelled.set()
            self._worker = None
        super().reject()
