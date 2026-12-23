from __future__ import annotations

import copy
import hashlib
import logging
import threading
import time
import uuid
from collections.abc import Callable
from pathlib import Path
from typing import Any

from ..core import CoreRuntime
from ..gcode.job_plan import (
    JobPlanCancelled,
    build_job_plan,
    restart_program_from_move,
)
from ..geometry.polygon import normalize_convex_polygon
from ..identity import (
    application_icon_filename,
    application_identity,
    application_window_title,
)
from ..machine.controller_dialects import resolve_air_assist_commands
from ..materials import (
    MaterialDatabase,
    MaterialPreset,
    builtin_material_presets,
    resolve_new_project_operation_defaults,
)
from ..planning import PlanningCache
from ..project import (
    DEFAULT_IMPORTER_REGISTRY,
    GCODE_IMPORTER_SPEC,
    LIGHTBURN_IMPORTER_SPEC,
    RASTER_IMPORTER_SPEC,
    SVG_IMPORTER_SPEC,
    AddLayerCommand,
    AddObjectCommand,
    AddObjectsCommand,
    Alignment,
    AssignLayerCommand,
    Bounds,
    CommandStack,
    CoordinateSpace,
    DuplicateObjectsCommand,
    FunctionalCommand,
    GroupObjectsCommand,
    JobPreflightCancelled,
    JobPreflightContext,
    JobPreflightReport,
    LayerMode,
    NativePathGeometry,
    ObjectKind,
    OperationLayer,
    PathAffineTransform,
    PathFillRule,
    ProjectDocument,
    ProjectJob,
    RasterVectorizationOptions,
    RasterVectorizationResult,
    RemoveLayerCommand,
    RemoveObjectsCommand,
    ReorderLayersCommand,
    ReorderObjectsCommand,
    ReplaceObjectsCommand,
    SceneObject,
    ToolpathGenerationCancelled,
    Transform,
    UngroupObjectsCommand,
    UpdateLayerCommand,
    UpdateObjectPropertiesCommand,
    UpdateObjectShapeCommand,
    UpdateTransformCommand,
    UpdateTransformsCommand,
    aligned_transforms,
    autosave_is_newer,
    autosave_path,
    build_job_preflight_report,
    center_selection_on_stock,
    clear_autosave,
    fit_selection_to_stock,
    generate_project_gcode,
    is_stock_boundary,
    load_gcode_project,
    load_lightburn_project,
    load_project,
    load_svg_project,
    mark_stock_boundary,
    native_path_bounds,
    read_raster_asset_payload,
    save_autosave,
    save_project,
    scan_gcode_file,
    scan_lightburn_file,
    scan_raster_file,
    scan_svg_file,
    snap_selection_rotation_to_stock,
    stock_boundaries,
    transform_native_path,
    verify_project_job_assets,
)
from ..project.arc_fit import MAX_ARC_FIT_SEGMENTS
from ..project.history import DetachSketchCenterCommand
from ..project.model import LayerOutputChangeError
from ..project.polygon import create_regular_polygon
from ..storage import atomic_write_text
from ..templates import (
    CutTemplate,
    RectangleGridSpec,
    TemplateLibrary,
    instantiate_template,
    template_from_project,
    template_from_rectangle_grid,
)
from ..vision.trace_orientation import (
    MAX_TRACE_ORIENTATION_SEGMENTS,
    MAX_TRACE_ORIENTATION_SUBPATHS,
    TraceOrientationEstimate,
    TraceOrientationGeometry,
    estimate_trace_orientation,
    trace_rotation_transform,
)
from .arc_fit_dialog import ArcFitDialog
from .camera_state import camera_feed_state
from .context_bar import ContextPropertyBar
from .controller import (
    DESKTOP_SHUTDOWN_TIMEOUT_SECONDS,
    DesktopController,
    image_to_qimage,
)
from .controls import InspectorTabs, MeasurementSpinBox, WheelGuard
from .distribution_dialog import DistributionDialog
from .icons import action_icon, apply_action_icons
from .import_review import review_import_manifest
from .job_preflight import JobPreflightDialog
from .job_preview import (
    JobPreviewDialog,
    JobPreviewPreparationCancelled,
    PreparedJobPreview,
    prepare_job_preview,
)
from .laser_focus import LaserFocusWorkspace
from .layer_profiles import LayerProfilesBar
from .machine_manager import MachineManagerDialog
from .machine_setup import MachineSetupDialog
from .machine_state import ControllerUiState, job_start_block_reason, project_machine_state
from .mainboard_z import MainboardZCoordinator
from .panels import (
    CameraPanel,
    ConsolePanel,
    JobProgressWidget,
    LayerPanel,
    MachinePanel,
    MaterialPanel,
    ObjectPanel,
    TracePanel,
    TransformPanel,
)
from .preferences import desktop_preferences
from .qt import require_qt
from .raster_vectorize_dialog import RasterVectorizationDialog
from .runtime_strip import RuntimeSafetyStrip
from .scroll_position import StableScrollArea
from .setup_guide import show_setup_guide
from .speed_controls import format_speed_percent, speed_tooltip
from .stock_layout_bar import StockLayoutToolBar
from .template_designer import WORK_AREA_TOLERANCE_MM, GridTemplateDesignerDialog
from .template_panel import TemplatePanel
from .text_creation import CreateTextCommand
from .text_dialog import VectorTextDialog
from .workspace import WorkspaceFrame, WorkspaceView

QtCore, QtGui, QtWidgets = require_qt()

LOGGER = logging.getLogger(__name__)


def _qimage_content_sha256(image: QtGui.QImage) -> str:
    """Hash active QImage bytes without format-dependent row padding."""

    digest = hashlib.sha256()
    pixels = image.constBits()
    active_row_bytes = (image.width() * image.depth() + 7) // 8
    stride = image.bytesPerLine()
    for row in range(image.height()):
        start = row * stride
        digest.update(pixels[start : start + active_row_bytes])
    return digest.hexdigest()

_DESIGN_DOCK_MIN_WIDTH = 360
_DESIGN_DOCK_DEFAULT_WIDTH = 420
_PRIMARY_CONTROLS_INLINE_WIDTH = 1800
_STATUS_LAYOUT_RESERVE = 56
_STATUS_MESSAGE_PADDING = 12

_AUTHORING_ACTION_KEYS = (
    "new",
    "open",
    "save",
    "save_as",
    "save_template",
    "import_file",
    "assign_parts",
    "undo",
    "redo",
    "delete",
    "duplicate",
    "select_all",
    "group",
    "ungroup",
    "align_left",
    "align_center_x",
    "align_right",
    "align_bottom",
    "align_center_y",
    "align_top",
    "distribute_h",
    "distribute_v",
    "bring_front",
    "raise",
    "lower",
    "send_back",
    "rectangle",
    "center_rectangle",
    "polygon",
    "ellipse",
    "line",
    "text",
    "grid_template_designer",
    "trace_objects",
    "template_alignment",
)


LAYER_PALETTE_COLORS = (
    "#101010", "#185CFF", "#F02C3D", "#2DD12D", "#E5DA19",
    "#FF8A18", "#18C9D4", "#ED23D2", "#8A8A8A", "#25358E",
    "#A71927", "#178A35", "#9A941A", "#A75E1D", "#15828A",
    "#9A248B", "#B2B2B2", "#5367B5", "#B35F70", "#61B471",
    "#B9B35D", "#C88A56", "#5EAFB5", "#B065A8", "#D0D0D0",
    "#7184DC", "#DA7D8A", "#83CB91", "#D6CD77", "#DD9B68",
)


class _StockMarginDialog(QtWidgets.QDialog):
    """Use the same editable measurement control as the rest of the editor."""

    def __init__(self, value: float, parent: QtWidgets.QWidget) -> None:
        super().__init__(parent)
        self.setWindowTitle("Fit to stock margin")
        layout = QtWidgets.QFormLayout(self)
        self.margin = MeasurementSpinBox()
        self.margin.setRange(0.0, 1000.0)
        self.margin.setDecimals(2)
        self.margin.setSuffix(" mm")
        self.margin.setValue(value)
        layout.addRow("Uncut edge margin:", self.margin)
        self.buttons = QtWidgets.QDialogButtonBox(
            QtWidgets.QDialogButtonBox.StandardButton.Ok
            | QtWidgets.QDialogButtonBox.StandardButton.Cancel,
        )
        self.buttons.button(QtWidgets.QDialogButtonBox.StandardButton.Ok).setFocusPolicy(
            QtCore.Qt.FocusPolicy.NoFocus,
        )
        self.buttons.accepted.connect(self.accept)
        self.buttons.rejected.connect(self.reject)
        layout.addRow(self.buttons)

    def accept(self) -> None:
        if not self.margin.hasAcceptableInput():
            self.margin.setFocus()
            return
        self.margin.interpretText()
        super().accept()


class LayerPaletteBar(QtWidgets.QWidget):
    layerSelected = QtCore.Signal(str)
    addLayerRequested = QtCore.Signal()
    presetLayerRequested = QtCore.Signal(str)

    def __init__(
        self, parent: QtWidgets.QWidget | None = None,
        *, max_work_feed_mm_min: float | None = None,
    ) -> None:
        super().__init__(parent)
        self._max_work_feed_mm_min = max_work_feed_mm_min
        outer = QtWidgets.QHBoxLayout(self)
        outer.setContentsMargins(2, 1, 2, 1)
        outer.setSpacing(3)
        self._buttons: dict[str, QtWidgets.QToolButton] = {}
        self._preset_buttons: dict[int, QtWidgets.QToolButton] = {}
        self.setSizePolicy(
            QtWidgets.QSizePolicy.Policy.Expanding,
            QtWidgets.QSizePolicy.Policy.Preferred,
        )

        self._scroll = StableScrollArea()
        self._scroll.setObjectName("layerPaletteScroll")
        self._scroll.setWidgetResizable(True)
        self._scroll.setFrameShape(QtWidgets.QFrame.Shape.NoFrame)
        self._scroll.setHorizontalScrollBarPolicy(
            QtCore.Qt.ScrollBarPolicy.ScrollBarAsNeeded
        )
        self._scroll.setVerticalScrollBarPolicy(
            QtCore.Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )
        self._scroll.setMinimumWidth(70)
        self._scroll.setFixedHeight(31)
        self._scroll.setSizePolicy(
            QtWidgets.QSizePolicy.Policy.Expanding,
            QtWidgets.QSizePolicy.Policy.Fixed,
        )
        self._button_host = QtWidgets.QWidget()
        self._button_host.setObjectName("layerPaletteButtonHost")
        self._layout = QtWidgets.QHBoxLayout(self._button_host)
        self._layout.setContentsMargins(0, 0, 0, 0)
        self._layout.setSpacing(2)
        self._layout.setSizeConstraint(
            QtWidgets.QLayout.SizeConstraint.SetMinimumSize
        )
        self._scroll.setWidget(self._button_host)
        outer.addWidget(self._scroll, 1)

        self.add_button = QtWidgets.QToolButton()
        self.add_button.setText("+")
        self.add_button.setToolTip("Create a new operation layer")
        self.add_button.setAccessibleName("Add operation layer")
        self.add_button.setFixedSize(26, 24)
        self.add_button.clicked.connect(self.addLayerRequested)
        outer.addWidget(self.add_button)

    def set_layers(self, layers: list[OperationLayer], active_layer_id: str) -> None:
        while self._layout.count():
            item = self._layout.takeAt(0)
            widget = item.widget()
            if widget is not None:
                widget.deleteLater()
        self._buttons.clear()
        self._preset_buttons.clear()

        swatch_count = max(len(LAYER_PALETTE_COLORS), len(layers))
        for index in range(swatch_count):
            layer = layers[index] if index < len(layers) else None
            color_value = (
                layer.color
                if layer is not None
                else LAYER_PALETTE_COLORS[index % len(LAYER_PALETTE_COLORS)]
            )
            button = QtWidgets.QToolButton()
            button.setCheckable(True)
            button.setChecked(layer is not None and layer.id == active_layer_id)
            button.setText(f"{index:02d}")
            if layer is not None:
                button.setAccessibleName(f"Operation {index:02d}: {layer.name}")
                mode_status = f"{layer.mode.value.title()} toolpath"
                button.setToolTip(
                    f"{index:02d} · {layer.name}\n"
                    f"{mode_status} · {format_speed_percent(layer.speed_mm_min, self._max_work_feed_mm_min)} speed · "
                    f"{layer.power_percent:g}% power\n"
                    f"{speed_tooltip(layer.speed_mm_min, self._max_work_feed_mm_min)}\n"
                    f"Output {'on' if layer.output_enabled else 'off'} · "
                    f"{'shown' if layer.visible else 'hidden'}\n"
                    "Click to make active; selected objects are assigned to this layer."
                )
                button.clicked.connect(
                    lambda checked=False, layer_id=layer.id: self.layerSelected.emit(
                        layer_id
                    )
                )
                self._buttons[layer.id] = button
            else:
                button.setAccessibleName(f"Unused operation color {index:02d}")
                button.setToolTip(
                    f"{index:02d} · unused operation color\n"
                    "Click to create a new line operation with this color."
                )
                button.clicked.connect(
                    lambda checked=False, color=color_value: self.presetLayerRequested.emit(
                        color
                    )
                )
            button.setFixedSize(27, 23)
            swatch = QtGui.QColor(color_value)
            foreground = "#07130F" if swatch.lightnessF() >= 0.58 else "#FFFFFF"
            button.setStyleSheet(
                "QToolButton {"
                f"background: {color_value}; color: {foreground}; border: 1px solid "
                f"{'#FFFFFF' if layer is not None and layer.id == active_layer_id else '#303030'};"
                "border-radius: 2px; padding: 0; font-size: 8pt;"
                "}"
            )
            self._layout.addWidget(button)
            self._preset_buttons[index] = button

        self._layout.addStretch(1)
        self._button_host.adjustSize()
        self._scroll.horizontalScrollBar().setValue(0)


def _image_layer_targets(objects: dict[str, SceneObject], selected: list[str], layer_id: str) -> list[str]:
    """Find the members on a clicked layer when browsing one image and its paths."""
    def source_id(obj: SceneObject) -> str:
        # An outline retains its source ID even with linked movement turned off.
        return obj.metadata.get("image_outline", {}).get("source_id", obj.id)

    sources = {source_id(objects[key]) for key in selected if key in objects}
    if len(sources) != 1:
        return []
    source = objects.get(next(iter(sources)))
    if source is None or source.kind is not ObjectKind.IMAGE:
        return []
    return [obj.id for obj in objects.values() if obj.layer_id == layer_id and source_id(obj) == source.id]


def _incompatible_image_mode(document: ProjectDocument, layer: OperationLayer, new_mode: LayerMode) -> bool:
    return new_mode != layer.mode and new_mode != LayerMode.RASTER and any(
        obj.layer_id == layer.id and obj.kind is ObjectKind.IMAGE for obj in document.objects
    )


def _apply_selection_transforms(
    window: E3MainWindow, transforms: dict[str, Transform], description: str,
) -> bool:
    try:
        window.history.execute(UpdateTransformsCommand(window.document, transforms, description=description))
    except ValueError as exc:
        window.show_notice(str(exc))
        return False
    return True


class E3MainWindow(QtWidgets.QMainWindow):
    shutdownStarted = QtCore.Signal(float)
    layerChoiceRequested = QtCore.Signal(list, str, bool)

    def __init__(
        self,
        runtime: CoreRuntime,
        parent: QtWidgets.QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        window_flags = self.windowFlags()
        window_flags &= ~QtCore.Qt.WindowType.FramelessWindowHint
        window_flags |= (
            QtCore.Qt.WindowType.Window
            | QtCore.Qt.WindowType.WindowTitleHint
            | QtCore.Qt.WindowType.WindowSystemMenuHint
            | QtCore.Qt.WindowType.WindowMinimizeButtonHint
            | QtCore.Qt.WindowType.WindowMaximizeButtonHint
            | QtCore.Qt.WindowType.WindowCloseButtonHint
        )
        self.setWindowFlags(window_flags)
        self.runtime = runtime
        self.controller = DesktopController(runtime, self)
        self._wheel_guard = WheelGuard(self)
        application = QtWidgets.QApplication.instance()
        if application is not None:
            application.installEventFilter(self._wheel_guard)
        self.material_database = MaterialDatabase()
        self.material_database.seed(builtin_material_presets())
        self.template_library = TemplateLibrary(
            self.runtime.settings.app.data_dir / "templates"
        )
        self._templates: dict[str, CutTemplate] = {}
        self._planning_cache = PlanningCache()
        self._new_project_defaults_notice: str | None = None
        self._new_project_defaults_source: str | None = None
        self.document = self._new_document()
        self._pending_layer_edits: list[tuple[ProjectDocument, str, dict[str, Any]]] = []
        self.history = CommandStack(max_depth=300)
        self.project_path: Path | None = None
        self.active_layer_id = self.document.active_layer_id
        self.last_job: Any | None = None
        self.last_job_name = ""
        self.last_job_powered = False
        self.last_job_revision: int | None = None
        self.last_job_work_area: tuple[float, float, float, float] | None = None
        self.last_job_coordinate_frame: tuple[Any, ...] | None = None
        self.last_job_preview_data: PreparedJobPreview | None = None
        self.last_job_preflight_report: JobPreflightReport | None = None
        self._job_preflight_dialog: JobPreflightDialog | None = None
        self._job_preview_dialog: JobPreviewDialog | None = None
        self._machine_manager_dialog: MachineManagerDialog | None = None
        self._machine_setup_dialog: MachineSetupDialog | None = None
        self._pending_calibration_capture: dict[str, Any] | None = None
        self._busy = False
        self._controller_busy = False
        self._job_preparation_busy = False
        self._machine_status: dict[str, Any] = {}
        self._machine_ui_state: ControllerUiState = project_machine_state(None)
        self._job_preparation_label = ""
        self._job_preparation_owner: tuple[str, int] | None = None
        self._job_request_id = 0
        self._job_worker_requests: dict[int, threading.Event] = {}
        self._job_worker_phases: dict[int, str] = {}
        self._job_cancel_reason = ""
        self._job_render_request_id: int | None = None
        self._job_render_pending: set[str] = set()
        self._job_render_progress: dict[str, float] = {}
        self._authoring_freeze_owner: int | None = None
        self._authoring_action_states: dict[str, bool] = {}
        self._closing = False
        self._close_requested = False
        self._expanding_group_selection = False
        self._trace_result: dict[str, Any] | None = None
        self._active_trace_request_id: int | None = None
        self._trace_raster_preview_images: dict[str, QtGui.QImage] = {}
        self._trace_raster_preview_area: Bounds | None = None
        self._trace_raster_preview_signature: object | None = None
        self._template_match_result: dict[str, Any] | None = None

        self._application_identity = application_identity()
        self.setWindowTitle(self._application_identity)
        icon_path = (
            Path(__file__).resolve().parent
            / "assets"
            / application_icon_filename()
        )
        if icon_path.exists():
            self.setWindowIcon(QtGui.QIcon(str(icon_path)))
        self.setMinimumSize(900, 600)
        self.resize(1320, 820)
        self.setDockOptions(
            QtWidgets.QMainWindow.DockOption.AllowNestedDocks
            | QtWidgets.QMainWindow.DockOption.AllowTabbedDocks
            | QtWidgets.QMainWindow.DockOption.AnimatedDocks
        )

        self.workspace = WorkspaceView(self.document.work_area)
        self.workspace_frame = WorkspaceFrame(self.workspace)
        self.setCentralWidget(self.workspace_frame)

        self._create_actions()
        self._create_menus()
        self._create_toolbars()
        self._create_docks()
        self._create_status_bar()
        if self._new_project_defaults_notice is not None:
            self.show_notice(self._new_project_defaults_notice)
        self._default_window_state = self.saveState(7)
        self._connect_signals()
        self.controller.set_live_camera(
            self.camera_panel.live_enabled(),
            self.camera_panel.refresh_interval_ms(),
        )

        self.history.add_listener(self._history_changed)
        self._autosave_timer = QtCore.QTimer(self)
        self._autosave_timer.setInterval(60_000)
        self._autosave_timer.timeout.connect(self._autosave)
        self._autosave_timer.start()

        self._restore_window_state()
        QtCore.QTimer.singleShot(0, self._ensure_window_visible)
        QtCore.QTimer.singleShot(0, self.workspace.fit_work_area)
        self._refresh_document()
        self._refresh_template_library()
        self.controller.start()

    def _new_document(self) -> ProjectDocument:
        support = self.runtime.context._current_honeycomb_support()
        # The authoring/display frame and execution authority are deliberately
        # separate.  A current legacy three-point reference is still enough to
        # place the camera raster and the empty X0/Y0 drafting surface over the
        # physical honeycomb.  It remains unable to generate or run a powered
        # honeycomb-local job: _project_coordinate_frame() requires the newer
        # automatic four-corner evidence before toolpath preparation.
        if support is not None:
            document = ProjectDocument.new(
                work_area=Bounds(
                    0.0,
                    0.0,
                    support.support_width_mm,
                    support.support_height_mm,
                ),
                coordinate_space=CoordinateSpace.HONEYCOMB_LOCAL,
            )
        else:
            area = self.runtime.settings.machine.work_area
            document = ProjectDocument.new(
                work_area=Bounds(area.x_min, area.y_min, area.x_max, area.y_max)
            )
        identity = self.runtime.context.machine_identity
        defaults = resolve_new_project_operation_defaults(
            machine_profile_id=identity.machine_profile_id,
            tool_head_profile_id=identity.tool_head_profile_id,
            max_work_feed_mm_min=(
                self.runtime.settings.machine.max_work_feed_mm_min
            ),
        )
        document.layers = list(defaults.layers)
        self._new_project_defaults_source = defaults.source.value
        self._new_project_defaults_notice = defaults.notice
        return document

    def _running_material_profile_ids(self) -> tuple[str, str]:
        """Return stable profiles from the running context, never next launch."""

        identity = self.runtime.context.machine_identity
        return (
            identity.machine_profile_id,
            identity.tool_head_profile_id,
        )

    def _create_actions(self) -> None:
        style = self.style()
        self.actions: dict[str, QtGui.QAction] = {}

        def action(
            key: str,
            text: str,
            shortcut: str | None = None,
            icon: QtWidgets.QStyle.StandardPixmap | None = None,
            checkable: bool = False,
        ) -> QtGui.QAction:
            item = QtGui.QAction(
                style.standardIcon(icon) if icon is not None else QtGui.QIcon(),
                text,
                self,
            )
            if shortcut:
                item.setShortcut(QtGui.QKeySequence(shortcut))
            item.setCheckable(checkable)
            self.actions[key] = item
            return item

        action("new", "New project", "Ctrl+N", QtWidgets.QStyle.StandardPixmap.SP_FileIcon)
        action("open", "Open project…", "Ctrl+O", QtWidgets.QStyle.StandardPixmap.SP_DialogOpenButton)
        action("save", "Save project", "Ctrl+S", QtWidgets.QStyle.StandardPixmap.SP_DialogSaveButton)
        action("save_as", "Save project as…", "Ctrl+Shift+S")
        action("save_template", "Save project as cutting template…")
        import_file = action("import_file", "Import…")
        import_file.setShortcuts(
            [QtGui.QKeySequence("Ctrl+I"), QtGui.QKeySequence("Ctrl+Shift+I")]
        )
        import_file.setToolTip("Import an image, SVG, LightBurn project or G-code file")
        action("quit", "Quit", "Ctrl+Q")
        action("undo", "Undo", "Ctrl+Z", QtWidgets.QStyle.StandardPixmap.SP_ArrowBack)
        action("redo", "Redo", "Ctrl+Shift+Z", QtWidgets.QStyle.StandardPixmap.SP_ArrowForward)
        action("delete", "Delete", "Delete", QtWidgets.QStyle.StandardPixmap.SP_TrashIcon)
        action("duplicate", "Duplicate", "Ctrl+D")
        action("select_all", "Select all", "Ctrl+A")
        action("assign_parts", "Raster / Vector parts…", "Ctrl+Shift+R").setToolTip(
            "Select parts of an image or individual contours and choose Raster or Vector"
        )
        action("group", "Group", "Ctrl+G")
        action("ungroup", "Ungroup", "Ctrl+Shift+G")
        action("align_left", "Align left")
        action("align_center_x", "Align horizontal centers")
        action("align_right", "Align right")
        action("align_bottom", "Align bottom")
        action("align_center_y", "Align vertical centers")
        action("align_top", "Align top")
        action("distribute_h", "Distribute horizontally…")
        action("distribute_v", "Distribute vertically…")
        action("bring_front", "Bring to front", "Ctrl+Shift+]")
        action("raise", "Raise one step", "Ctrl+]")
        action("lower", "Lower one step", "Ctrl+[")
        action("send_back", "Send to back", "Ctrl+Shift+[")
        action("fit", "Fit work area", "Home")
        action("fit_selection", "Fit selection", "Shift+F")
        action("zoom_in", "Zoom in", "Ctrl++")
        action("zoom_out", "Zoom out", "Ctrl+-")
        action("snap", "Snap to grid", "Ctrl+Alt+G", checkable=True)
        self.actions["snap"].setChecked(True)
        action("precision_placement", "Precision placement", checkable=True)
        self.actions["precision_placement"].setChecked(True)
        self.actions["precision_placement"].setToolTip(
            "Preserve calibrated camera detail and suspend grid snapping for precise placement."
        )
        action("select_tool", "Select tool", checkable=True)
        action("rectangle", "Draw rectangle", "Alt+R", checkable=True)
        action("polygon", "Draw polygon", checkable=True)
        action("ellipse", "Circle", "Alt+E", checkable=True)
        action("center_rectangle", "Center Rectangle", checkable=True)
        self.actions["ellipse"].setToolTip(
            "Circle (C) — Click the center, then the edge or type a diameter in mm. "
            "Hold Shift to skip linking to a rectangle center."
        )
        self.actions["center_rectangle"].setToolTip(
            "Center Rectangle (R) — Click the center, then a corner or type width and height in mm."
        )
        action("line", "Add line", "Alt+L")
        action("text", "Add text", "Alt+T")
        action("grid_template_designer", "Design grid cutting template…")
        action("trace_objects", "Detect / trace camera objects…", "Ctrl+Alt+T")
        action("template_alignment", "Cutting template alignment…", "Ctrl+Alt+A")
        action("refresh_camera", "Refresh camera", "F5")
        action("capture_placement", "Capture for placement")
        self.actions["capture_placement"].setToolTip(
            "Home and park with laser off, then capture the measured surface for placement review."
        )
        action("machine_manager", "Manage machines…", "Ctrl+Alt+Shift+M")
        action("machine_setup", "Machine Setup…", "Ctrl+Alt+M")
        action("generate", "Generate toolpath", "Ctrl+Alt+Enter")
        action("optimize_paths", "Optimize path ordering")
        action("preview_job", "Preview generated job", "Alt+P")
        action("export_gcode", "Export generated G-code…", "Ctrl+Shift+E")
        action("stop", "Software stop / laser off")
        action("cancel_tool", "Cancel current tool / deselect", "Esc")
        self.actions["cancel_tool"].setAutoRepeat(False)
        self.addAction(self.actions["cancel_tool"])
        self.actions["cancel_tool"].triggered.connect(
            lambda: self._cancel_current_function()
        )
        action("minimize_window", "Minimize window", "Ctrl+M")
        action("maximize_window", "Maximize / restore window", "Ctrl+Shift+M")
        action("reset_window_size", "Reset window size")
        action("reset_workspace_layout", "Reset workspace layout")
        action("setup_guide", "Permanent camera setup guide…")
        action("about", "About E3 Positioning System")

        self._drawing_action_group = QtGui.QActionGroup(self)
        self._drawing_action_group.setExclusive(True)
        self._drawing_action_group.addAction(self.actions["select_tool"])
        self._drawing_action_group.addAction(self.actions["rectangle"])
        self._drawing_action_group.addAction(self.actions["polygon"])
        self._drawing_action_group.addAction(self.actions["ellipse"])
        self._drawing_action_group.addAction(self.actions["center_rectangle"])
        self.actions["select_tool"].setChecked(True)

        apply_action_icons(self.actions, size=20)

        self.actions["undo"].setEnabled(False)
        self.actions["redo"].setEnabled(False)
        self.actions["export_gcode"].setEnabled(False)
        self.actions["optimize_paths"].setCheckable(True)
        self.actions["optimize_paths"].setChecked(True)

        self.actions["new"].triggered.connect(self.new_project)
        self.actions["open"].triggered.connect(self.open_project)
        self.actions["save"].triggered.connect(self.save_project)
        self.actions["save_as"].triggered.connect(lambda: self.save_project(save_as=True))
        self.actions["save_template"].triggered.connect(self.save_current_as_template)
        self.actions["import_file"].triggered.connect(self.import_file)
        self.actions["assign_parts"].triggered.connect(self.assign_parts)
        self.actions["quit"].triggered.connect(self.close)
        self.actions["undo"].triggered.connect(self._undo_edit)
        self.actions["redo"].triggered.connect(self._redo_edit)
        self.actions["delete"].triggered.connect(self.delete_selection)
        self.actions["duplicate"].triggered.connect(self.duplicate_selection)
        self.actions["select_all"].triggered.connect(
            lambda: self.workspace.select_objects([item.id for item in self.document.objects])
        )
        self.actions["group"].triggered.connect(self.group_selection)
        self.actions["ungroup"].triggered.connect(self.ungroup_selection)
        self.actions["align_left"].triggered.connect(lambda: self.align_selection(Alignment.LEFT))
        self.actions["align_center_x"].triggered.connect(lambda: self.align_selection(Alignment.CENTER_X))
        self.actions["align_right"].triggered.connect(lambda: self.align_selection(Alignment.RIGHT))
        self.actions["align_bottom"].triggered.connect(lambda: self.align_selection(Alignment.BOTTOM))
        self.actions["align_center_y"].triggered.connect(lambda: self.align_selection(Alignment.CENTER_Y))
        self.actions["align_top"].triggered.connect(lambda: self.align_selection(Alignment.TOP))
        self.actions["distribute_h"].triggered.connect(lambda: self.distribute_selection(horizontal=True))
        self.actions["distribute_v"].triggered.connect(lambda: self.distribute_selection(horizontal=False))
        self.actions["bring_front"].triggered.connect(lambda: self.reorder_selection("front"))
        self.actions["raise"].triggered.connect(lambda: self.reorder_selection("raise"))
        self.actions["lower"].triggered.connect(lambda: self.reorder_selection("lower"))
        self.actions["send_back"].triggered.connect(lambda: self.reorder_selection("back"))
        self.actions["fit"].triggered.connect(self.workspace.fit_work_area)
        self.actions["fit_selection"].triggered.connect(self.workspace.fit_selection)
        self.actions["zoom_in"].triggered.connect(self.workspace.zoom_in)
        self.actions["zoom_out"].triggered.connect(self.workspace.zoom_out)
        self.actions["snap"].toggled.connect(self.workspace.set_snap_enabled)
        self.actions["precision_placement"].toggled.connect(self._precision_placement_changed)
        self.actions["select_tool"].triggered.connect(
            lambda checked=False: self._activate_selection_tool()
        )
        self.actions["rectangle"].triggered.connect(
            lambda checked=False: self.add_rectangle()
        )
        self.actions["polygon"].triggered.connect(
            lambda checked=False: self.add_polygon()
        )
        self.actions["ellipse"].triggered.connect(lambda: self._activate_sketch_tool("circle"))
        self.actions["center_rectangle"].triggered.connect(
            lambda: self._activate_sketch_tool("center_rectangle")
        )
        self.actions["line"].triggered.connect(self.add_line)
        self.actions["text"].triggered.connect(self.add_text)
        self.actions["grid_template_designer"].triggered.connect(
            lambda: self.open_grid_template_designer(None)
        )
        self.actions["trace_objects"].triggered.connect(self.open_trace_panel)
        self.actions["template_alignment"].triggered.connect(self.open_template_panel)
        self.actions["refresh_camera"].triggered.connect(self.controller.retry_camera_image)
        self.actions["capture_placement"].triggered.connect(self.controller.capture_for_placement)
        self.actions["machine_manager"].triggered.connect(self.open_machine_manager)
        self.actions["machine_setup"].triggered.connect(self.open_machine_setup)
        self.actions["setup_guide"].triggered.connect(
            lambda: show_setup_guide(self)
        )
        self.actions["generate"].triggered.connect(self.generate_toolpath)
        self.actions["preview_job"].triggered.connect(self.show_job_preview)
        self.actions["export_gcode"].triggered.connect(self.export_gcode)
        self.actions["stop"].triggered.connect(self.controller.emergency_stop)
        self.actions["minimize_window"].triggered.connect(self.showMinimized)
        self.actions["maximize_window"].triggered.connect(self._toggle_maximized)
        self.actions["reset_window_size"].triggered.connect(self._reset_window_size)
        self.actions["reset_workspace_layout"].triggered.connect(
            self._reset_workspace_layout
        )
        self.actions["about"].triggered.connect(self.show_about)

    def _create_menus(self) -> None:
        file_menu = self.menuBar().addMenu("&File")
        for key in (
            "new",
            "open",
            "save",
            "save_as",
            "save_template",
            "import_file",
        ):
            file_menu.addAction(self.actions[key])
        file_menu.addSeparator()
        file_menu.addAction(self.actions["quit"])

        edit_menu = self.menuBar().addMenu("&Edit")
        for key in ("undo", "redo", "duplicate", "delete", "select_all"):
            edit_menu.addAction(self.actions[key])
        edit_menu.addSeparator()
        edit_menu.addAction(self.actions["group"])
        edit_menu.addAction(self.actions["ungroup"])
        edit_menu.addAction(self.actions["assign_parts"])

        tools_menu = self.menuBar().addMenu("&Tools")
        tools_menu.addAction(self.actions["refresh_camera"])
        tools_menu.addAction(self.actions["capture_placement"])
        tools_menu.addAction(self.actions["machine_manager"])
        tools_menu.addAction(self.actions["machine_setup"])

        align_menu = self.menuBar().addMenu("&Arrange")
        for key in (
            "align_left",
            "align_center_x",
            "align_right",
            "align_bottom",
            "align_center_y",
            "align_top",
        ):
            align_menu.addAction(self.actions[key])
        align_menu.addSeparator()
        align_menu.addAction(self.actions["distribute_h"])
        align_menu.addAction(self.actions["distribute_v"])
        align_menu.addSeparator()
        for key in ("bring_front", "raise", "lower", "send_back"):
            align_menu.addAction(self.actions[key])

        laser_menu = self.menuBar().addMenu("&Laser Tools")
        for key in (
            "generate",
            "optimize_paths",
            "preview_job",
            "export_gcode",
            "stop",
        ):
            laser_menu.addAction(self.actions[key])

        self.window_menu = self.menuBar().addMenu("&Window")
        self.window_menu.addAction(self.actions["minimize_window"])
        self.window_menu.addAction(self.actions["maximize_window"])
        self.window_menu.addAction(self.actions["reset_window_size"])
        self.window_menu.addAction(self.actions["reset_workspace_layout"])
        self.window_menu.addSeparator()
        for key in ("fit", "fit_selection", "zoom_in", "zoom_out", "snap", "precision_placement"):
            self.window_menu.addAction(self.actions[key])
        self.window_menu.addSeparator()

        self.help_menu = self.menuBar().addMenu("&Help")
        self.help_menu.addAction(self.actions["setup_guide"])
        self.help_menu.addSeparator()
        self.help_menu.addAction(self.actions["about"])

    def _create_toolbars(self) -> None:
        machine_toolbar = self.addToolBar("Machine")
        machine_toolbar.setObjectName("machineToolbar")
        machine_toolbar.setIconSize(QtCore.QSize(20, 20))
        machine_toolbar.setToolButtonStyle(
            QtCore.Qt.ToolButtonStyle.ToolButtonTextBesideIcon
        )
        machine_label = QtWidgets.QLabel("Machine:")
        machine_label.setToolTip(
            "Running machine and the machine selected for the next E3 launch"
        )
        machine_toolbar.addWidget(machine_label)
        self._updating_machine_selector = False
        self.machine_selector = QtWidgets.QComboBox()
        self.machine_selector.setObjectName("machineSelector")
        self.machine_selector.setMinimumWidth(250)
        self.machine_selector.setSizeAdjustPolicy(
            QtWidgets.QComboBox.SizeAdjustPolicy.AdjustToContents
        )
        self.machine_selector.activated.connect(self._machine_selector_activated)
        machine_toolbar.addWidget(self.machine_selector)
        machine_toolbar.addAction(self.actions["machine_manager"])
        self._refresh_machine_selector()

        file_toolbar = self.addToolBar("File")
        file_toolbar.setObjectName("fileToolbar")
        file_toolbar.setIconSize(QtCore.QSize(20, 20))
        file_toolbar.setToolButtonStyle(
            QtCore.Qt.ToolButtonStyle.ToolButtonIconOnly
        )
        for key in ("new", "open", "save", "import_file"):
            file_toolbar.addAction(self.actions[key])

        edit_toolbar = self.addToolBar("Edit")
        edit_toolbar.setObjectName("editToolbar")
        edit_toolbar.setIconSize(QtCore.QSize(20, 20))
        edit_toolbar.setToolButtonStyle(
            QtCore.Qt.ToolButtonStyle.ToolButtonIconOnly
        )
        for key in ("undo", "redo", "duplicate", "delete", "group", "ungroup"):
            edit_toolbar.addAction(self.actions[key])

        tools = QtWidgets.QToolBar("Drawing tools", self)
        tools.setObjectName("drawingToolbar")
        tools.setOrientation(QtCore.Qt.Orientation.Vertical)
        tools.setIconSize(QtCore.QSize(22, 22))
        tools.setToolButtonStyle(QtCore.Qt.ToolButtonStyle.ToolButtonTextBesideIcon)
        tools.setMinimumWidth(112)
        tools.setMaximumWidth(132)
        tool_labels = {
            "select_tool": "Select", "line": "Line", "rectangle": "Rectangle",
            "center_rectangle": "Center rect",
            "polygon": "Polygon", "ellipse": "Circle", "text": "Text",
            "grid_template_designer": "Grid", "trace_objects": "Trace",
            "template_alignment": "Align", "fit": "Fit bed",
            "fit_selection": "Fit selected", "zoom_in": "Zoom in",
            "zoom_out": "Zoom out", "snap": "Snap",
            "precision_placement": "Precise",
        }
        for key, label in tool_labels.items():
            self.actions[key].setIconText(label)
        self.addToolBar(QtCore.Qt.ToolBarArea.LeftToolBarArea, tools)

        for key in ("select_tool", "line", "rectangle", "center_rectangle", "polygon", "ellipse", "text"):
            tools.addAction(self.actions[key])
        tools.addSeparator()
        for key in (
            "grid_template_designer",
            "trace_objects",
            "template_alignment",
        ):
            tools.addAction(self.actions[key])
        tools.addSeparator()
        for key in ("fit", "fit_selection", "zoom_in", "zoom_out"):
            tools.addAction(self.actions[key])

        snap_button = QtWidgets.QToolButton()
        snap_button.setDefaultAction(self.actions["snap"])
        snap_button.setPopupMode(
            QtWidgets.QToolButton.ToolButtonPopupMode.MenuButtonPopup
        )
        snap_button.setToolButtonStyle(QtCore.Qt.ToolButtonStyle.ToolButtonTextBesideIcon)
        snap_menu = QtWidgets.QMenu(snap_button)
        snap_group = QtGui.QActionGroup(snap_menu)
        snap_group.setExclusive(True)
        for step in (0.1, 0.5, 1.0, 2.0, 5.0, 10.0):
            step_action = snap_menu.addAction(f"{step:g} mm grid")
            step_action.setCheckable(True)
            step_action.setChecked(step == 1.0)
            step_action.triggered.connect(
                lambda checked=False, value=step: self.workspace.set_snap_step(value)
            )
            snap_group.addAction(step_action)
        snap_button.setMenu(snap_menu)
        tools.addWidget(snap_button)
        precision_button = QtWidgets.QToolButton()
        precision_button.setDefaultAction(self.actions["precision_placement"])
        precision_button.setToolButtonStyle(QtCore.Qt.ToolButtonStyle.ToolButtonTextOnly)
        tools.addWidget(precision_button)

        arrange_toolbar = self.addToolBar("Arrange")
        arrange_toolbar.setObjectName("arrangeToolbar")
        arrange_toolbar.setIconSize(QtCore.QSize(20, 20))

        def arrange_menu_button(
            title: str,
            action_keys: tuple[str, ...],
        ) -> QtWidgets.QToolButton:
            button = QtWidgets.QToolButton()
            button.setText(title)
            button.setIcon(action_icon(title.lower(), size=20))
            button.setIconSize(QtCore.QSize(20, 20))
            button.setToolButtonStyle(QtCore.Qt.ToolButtonStyle.ToolButtonIconOnly)
            button.setToolTip(f"{title} selected objects")
            button.setAccessibleName(f"{title} selected objects")
            button.setPopupMode(
                QtWidgets.QToolButton.ToolButtonPopupMode.InstantPopup
            )
            menu = QtWidgets.QMenu(button)
            for action_key in action_keys:
                menu.addAction(self.actions[action_key])
            button.setMenu(menu)
            return button

        arrange_toolbar.addWidget(
            arrange_menu_button(
                "Align",
                (
                    "align_left",
                    "align_center_x",
                    "align_right",
                    "align_bottom",
                    "align_center_y",
                    "align_top",
                ),
            )
        )
        arrange_toolbar.addWidget(
            arrange_menu_button(
                "Distribute",
                ("distribute_h", "distribute_v"),
            )
        )
        arrange_toolbar.addWidget(
            arrange_menu_button(
                "Order",
                ("bring_front", "raise", "lower", "send_back"),
            )
        )

        job_toolbar = self.addToolBar("Job")
        job_toolbar.setObjectName("jobToolbar")
        job_toolbar.setIconSize(QtCore.QSize(20, 20))
        job_toolbar.setToolButtonStyle(QtCore.Qt.ToolButtonStyle.ToolButtonTextBesideIcon)
        self.actions["refresh_camera"].setIconText("Capture")
        self.actions["generate"].setIconText("Generate")
        self.actions["preview_job"].setIconText("Preview")
        job_toolbar.addAction(self.actions["refresh_camera"])
        job_toolbar.addSeparator()
        for key in ("generate", "preview_job"):
            job_toolbar.addAction(self.actions[key])

        self.safety_toolbar = QtWidgets.QToolBar("Runtime and safety", self)
        self.safety_toolbar.setObjectName("safetyToolbar")
        self.safety_toolbar.setMovable(False)
        self.safety_toolbar.setFloatable(False)
        self.safety_toolbar.setAllowedAreas(
            QtCore.Qt.ToolBarArea.TopToolBarArea
        )
        self.safety_toolbar.setContextMenuPolicy(
            QtCore.Qt.ContextMenuPolicy.PreventContextMenu
        )
        self.safety_toolbar.toggleViewAction().setEnabled(False)
        self.runtime_strip = RuntimeSafetyStrip(self)
        self.runtime_strip.set_chrome_mode(True)
        self.safety_toolbar.addWidget(self.runtime_strip)
        self.addToolBar(
            QtCore.Qt.ToolBarArea.TopToolBarArea,
            self.safety_toolbar,
        )
        self._safety_on_own_row = False

        self.addToolBarBreak(QtCore.Qt.ToolBarArea.TopToolBarArea)
        context_toolbar = QtWidgets.QToolBar("Selection properties", self)
        context_toolbar.setObjectName("contextToolbar")
        context_toolbar.setMovable(False)
        context_toolbar.setFloatable(False)
        self.context_bar = ContextPropertyBar(self)
        context_toolbar.addWidget(self.context_bar)
        self.addToolBar(QtCore.Qt.ToolBarArea.TopToolBarArea, context_toolbar)

        self.stock_layout_toolbar = StockLayoutToolBar(self)
        self.addToolBar(
            QtCore.Qt.ToolBarArea.TopToolBarArea,
            self.stock_layout_toolbar,
        )

        self.palette = LayerPaletteBar(
            max_work_feed_mm_min=self.runtime.settings.machine.max_work_feed_mm_min,
        )
        palette_toolbar = QtWidgets.QToolBar("Layer palette", self)
        palette_toolbar.setObjectName("layerPaletteToolbar")
        palette_toolbar.addWidget(self.palette)
        self.addToolBar(QtCore.Qt.ToolBarArea.BottomToolBarArea, palette_toolbar)

    def _dock(
        self,
        title: str,
        object_name: str,
        widget: QtWidgets.QWidget,
        area: QtCore.Qt.DockWidgetArea,
    ) -> QtWidgets.QDockWidget:
        dock = QtWidgets.QDockWidget(title, self)
        dock.setObjectName(object_name)
        dock.setWidget(widget)
        dock.setAllowedAreas(
            QtCore.Qt.DockWidgetArea.LeftDockWidgetArea
            | QtCore.Qt.DockWidgetArea.RightDockWidgetArea
            | QtCore.Qt.DockWidgetArea.BottomDockWidgetArea
        )
        self.addDockWidget(area, dock)
        return dock

    def _create_docks(self) -> None:
        self.layer_panel = LayerPanel(
            max_work_feed_mm_min=self.runtime.settings.machine.max_work_feed_mm_min,
        )
        self.layer_profiles_bar = LayerProfilesBar(self)
        self.layer_panel.layout().insertWidget(0, self.layer_profiles_bar)
        self.object_panel = ObjectPanel()
        self.assign_parts_button = QtWidgets.QToolButton(self.object_panel)
        self.assign_parts_button.setObjectName("assignPartsButton")
        self.assign_parts_button.setToolButtonStyle(QtCore.Qt.ToolButtonStyle.ToolButtonTextOnly)
        self.assign_parts_button.setSizePolicy(
            QtWidgets.QSizePolicy.Policy.Expanding, QtWidgets.QSizePolicy.Policy.Fixed
        )
        self.object_panel.layout().insertWidget(0, self.assign_parts_button)
        self.transform_panel = TransformPanel()
        self.trace_panel = TracePanel()
        self.template_panel = TemplatePanel()
        self.camera_panel = CameraPanel()
        self.camera_panel.set_focus_controls(
            dict(self.runtime.settings.camera.controls)
        )
        self.machine_panel = MachinePanel(
            max_travel_feed_mm_min=self.runtime.settings.machine.max_travel_feed_mm_min,
        )
        machine_profile_id, tool_head_profile_id = (
            E3MainWindow._running_material_profile_ids(self)
        )
        self.material_panel = MaterialPanel(
            self.material_database,
            machine_profile_id=machine_profile_id,
            tool_head_profile_id=tool_head_profile_id,
            max_work_feed_mm_min=self.runtime.settings.machine.max_work_feed_mm_min,
        )
        self.console_panel = ConsolePanel()
        # Design, camera, machine, and material controls share one full-height
        # sidebar so the central bed/camera workspace can use the full window
        # height. Exact job review remains in its dedicated modal Preview.
        self.inspector_tabs = InspectorTabs(self)
        self.inspector_tabs.setTabPosition(QtWidgets.QTabWidget.TabPosition.South)
        self.inspector_tabs.add_panel(
            "layers", "Cuts", self.layer_panel, tooltip="Cuts / Layers"
        )
        self.inspector_tabs.add_panel(
            "camera", "Camera", self.camera_panel, tooltip="Camera controls"
        )
        self.inspector_tabs.add_panel("objects", "Objects", self.object_panel)
        self.inspector_tabs.add_panel(
            "transform", "Shape", self.transform_panel, tooltip="Shape Properties"
        )
        self.inspector_tabs.add_panel("templates", "Templates", self.template_panel)
        self.inspector_tabs.add_panel("trace", "Trace", self.trace_panel)
        self.inspector_tabs.add_panel("machine", "Machine", self.machine_panel)
        self.inspector_tabs.add_panel(
            "materials",
            "Material Recipes",
            self.material_panel,
        )

        right = QtCore.Qt.DockWidgetArea.RightDockWidgetArea
        bottom = QtCore.Qt.DockWidgetArea.BottomDockWidgetArea
        self.setCorner(QtCore.Qt.Corner.TopRightCorner, right)
        self.setCorner(QtCore.Qt.Corner.BottomRightCorner, right)
        self.setCorner(QtCore.Qt.Corner.BottomLeftCorner, bottom)
        self.layer_dock = self._dock(
            "Cuts / Layers",
            "layersDock",
            self.inspector_tabs,
            right,
        )
        self.layer_dock.setMinimumWidth(_DESIGN_DOCK_MIN_WIDTH)
        self.console_dock = self._dock(
            "Console",
            "consoleDock",
            self.console_panel,
            bottom,
        )
        self.resizeDocks(
            [self.layer_dock],
            [_DESIGN_DOCK_DEFAULT_WIDTH],
            QtCore.Qt.Orientation.Horizontal,
        )
        self.layer_dock.raise_()
        self.console_dock.hide()

        for dock in (
            self.layer_dock,
            self.console_dock,
        ):
            self.window_menu.addAction(dock.toggleViewAction())

    def _create_status_bar(self) -> None:
        status_bar = self.statusBar()
        self.direct_edit_label = QtWidgets.QLabel("Move  •  Size  •  Rotate")
        self.direct_edit_label.setObjectName("directEditStatus")
        self.direct_edit_label.setToolTip(
            "Drag an object to move it; use its corner and rotation handles for "
            "direct editing. Hold Ctrl for horizontal/vertical; Shift for 15° snapping."
        )
        self.cursor_label = QtWidgets.QLabel("X —  Y —")
        self.selection_label = QtWidgets.QLabel("0 objects selected")
        self.job_progress = JobProgressWidget(self)
        self._job_progress_maximum_width = self.job_progress.maximumWidth()
        self.zoom_label = QtWidgets.QLabel("Zoom —")
        self.runtime_label = QtWidgets.QLabel("Starting core services…")
        status_bar.setMinimumHeight(self.job_progress.height() + 6)
        status_bar.addWidget(self.direct_edit_label)
        status_bar.addWidget(self.cursor_label)
        status_bar.addWidget(self.selection_label)
        status_bar.addPermanentWidget(self.job_progress, 1)
        status_bar.addPermanentWidget(self.zoom_label)
        status_bar.addPermanentWidget(self.runtime_label)
        status_bar.messageChanged.connect(
            lambda _message: self._update_status_bar_layout()
        )
        self._update_status_bar_layout()

    def _connect_signals(self) -> None:
        self.workspace.cursorPositionChanged.connect(self._set_cursor_status)
        self.workspace.zoomChanged.connect(self._set_zoom_status)
        self.workspace.selectionIdsChanged.connect(self._selection_changed)
        self.workspace.objectMoveCommitted.connect(self._object_moved)
        self.workspace.objectTransformCommitted.connect(
            self._object_transform_committed
        )
        self.workspace.templatePlacementEdited.connect(
            self._template_canvas_placement_edited
        )
        self.workspace.templatePlacementCommitted.connect(
            self._template_canvas_placement_committed
        )
        self.workspace.deleteRequested.connect(self.delete_selection)
        self.workspace.pointPicked.connect(self._trace_point_picked)
        self.workspace.creationToolChanged.connect(self._creation_tool_changed)
        self.workspace.polygonDrawCommitted.connect(self._polygon_draw_committed)
        self.workspace.sketchToolRequested.connect(self._activate_sketch_tool)
        self.workspace.sketchCreated.connect(self._sketch_created)
        self.workspace.sketchDraftChanged.connect(self._sketch_draft_changed)
        self.workspace.rectangleDraftChanged.connect(self._rectangle_draft_changed)
        self.workspace.rectangleDrawCommitted.connect(
            self._rectangle_draw_committed
        )

        self.layerChoiceRequested.connect(
            self._apply_layer_choice, QtCore.Qt.ConnectionType.QueuedConnection,
        )
        self.palette.layerSelected.connect(self._queue_layer_choice)
        self.palette.addLayerRequested.connect(self.add_layer)
        self.palette.presetLayerRequested.connect(self.add_palette_layer)
        self.layer_panel.activeLayerChanged.connect(self._queue_layer_choice)
        # Layer table checkbox edits originate inside QTreeWidget::itemChanged.
        # Updating the project synchronously rebuilds that same tree, so defer
        # the edit until Qt has returned from the native itemChanged signal.
        self.layer_panel.layerEdited.connect(self._queue_layer_edit)
        self.layer_panel.addLayerRequested.connect(self.add_layer)
        self.layer_panel.removeLayerRequested.connect(self.remove_layer)
        self.layer_panel.moveLayerRequested.connect(self.move_layer)

        self.assign_parts_button.setDefaultAction(self.actions["assign_parts"])
        self.object_panel.selectionRequested.connect(self.workspace.select_objects)
        self.object_panel.assignLayerRequested.connect(
            lambda ids, layer_id: self.layerChoiceRequested.emit(ids, layer_id, False)
        )
        # Editing a tree item executes a history command, whose synchronous
        # refresh rebuilds this same tree.  Queue the edit until Qt has returned
        # from QTreeWidget::itemChanged so the emitting item is never deleted
        # while its native signal frame is still active.
        self.object_panel.objectEdited.connect(
            self._object_edited,
            QtCore.Qt.ConnectionType.QueuedConnection,
        )
        self.object_panel.layerColorEditRequested.connect(
            self.layer_panel.choose_color
        )
        self.object_panel.backgroundCleanupRequested.connect(self.clean_image_background)
        self.object_panel.imageEditorRequested.connect(self.edit_image_for_engraving)
        self.object_panel.detachImageOutlineRequested.connect(self.detach_image_outline)
        self.object_panel.rasterVectorizeRequested.connect(
            self.vectorize_raster_image
        )
        self.transform_panel.transformEdited.connect(self._transform_edited)
        self.transform_panel.rectangleShapeEdited.connect(
            self._rectangle_shape_edited
        )
        self.transform_panel.assignLayerRequested.connect(self._assign_layer)
        self.transform_panel.detachCenterRequested.connect(self._detach_sketch_center)
        self.context_bar.guideOperationRequested.connect(self._assign_guide_operation)
        self.transform_panel.fitArcRequested.connect(self.fit_selected_arc)
        self.transform_panel.straightenRequested.connect(
            self._straighten_selected_trace_objects
        )
        self.context_bar.transformEdited.connect(self._transform_edited)
        self.context_bar.rectangleShapeEdited.connect(
            self._rectangle_shape_edited
        )
        self.stock_layout_toolbar.centerHorizontalRequested.connect(
            lambda: self._center_selection_in_stock(horizontal=True)
        )
        self.stock_layout_toolbar.centerVerticalRequested.connect(
            lambda: self._center_selection_in_stock(vertical=True)
        )
        self.stock_layout_toolbar.centerBothRequested.connect(
            lambda: self._center_selection_in_stock(
                horizontal=True,
                vertical=True,
            )
        )
        self.stock_layout_toolbar.snapRotationRequested.connect(
            self._snap_selection_rotation_to_stock
        )
        self.stock_layout_toolbar.fitRequested.connect(
            self._fit_selection_to_stock
        )
        self.stock_layout_toolbar.customMarginRequested.connect(
            self._set_custom_stock_margin
        )

        self.trace_panel.detectRequested.connect(self._detect_trace_objects)
        self.trace_panel.selectDetectionAreaRequested.connect(self._begin_trace_detection_area)
        self.trace_panel.clearDetectionAreaRequested.connect(self._clear_trace_detection_area)
        self.workspace.traceDetectionAreaSelected.connect(self._trace_detection_area_selected)
        self.workspace.traceDetectionAreaSelectionCancelled.connect(self._trace_detection_area_cancelled)
        self.trace_panel.pickColorRequested.connect(
            self._begin_trace_color_pick
        )
        self.trace_panel.clearRequested.connect(
            self._clear_trace_preview
        )
        self.trace_panel.createRequested.connect(
            self._create_traced_objects
        )
        self.trace_panel.generateRequested.connect(self.actions["generate"].trigger)
        self.trace_panel.selectionChanged.connect(
            self._trace_selection_changed
        )
        self.trace_panel.rasterPreviewModeChanged.connect(
            self._trace_raster_preview_mode_changed
        )
        self.workspace.traceSelectionIdsChanged.connect(
            self._trace_canvas_selection_changed
        )

        self.template_panel.saveRequested.connect(self.save_current_as_template)
        self.template_panel.newGridRequested.connect(
            lambda: self.open_grid_template_designer(None)
        )
        self.template_panel.editGridRequested.connect(
            self.open_grid_template_designer
        )
        self.template_panel.deleteRequested.connect(self.delete_cut_template)
        self.template_panel.refreshRequested.connect(self._refresh_template_library)
        self.template_panel.templateSelected.connect(self._template_selected)
        self.template_panel.autoMatchRequested.connect(
            lambda: self._request_template_match(None)
        )
        self.template_panel.matchSelectedRequested.connect(
            self._request_template_match
        )
        self.template_panel.placementChanged.connect(
            self._template_placement_changed
        )
        self.template_panel.applyRequested.connect(self._apply_template_objects)
        self.template_panel.generateRequested.connect(
            self.actions["generate"].trigger
        )
        self.template_panel.clearRequested.connect(self._clear_template_preview)

        self.camera_panel.refreshRequested.connect(self.controller.retry_camera_image)
        self.camera_panel.monitorRequested.connect(self.open_live_monitor)
        self.camera_panel.liveChanged.connect(self.controller.set_live_camera)
        self.camera_panel.refreshIntervalChanged.connect(
            self.controller.set_live_camera_interval
        )
        self.camera_panel.captureRequested.connect(self.controller.capture_camera_still)
        self.camera_panel.placementCaptureRequested.connect(self.controller.capture_for_placement)
        self.camera_panel.opacityChanged.connect(self.workspace.set_camera_opacity)
        self.camera_panel.focusApplyRequested.connect(
            self.controller.apply_camera_focus
        )
        self.camera_panel.focusSaveRequested.connect(
            self.controller.save_camera_focus
        )
        self.camera_panel.sharpnessRequested.connect(
            self.controller.measure_camera_sharpness
        )
        self.camera_panel.focusSweepRequested.connect(
            self.controller.test_camera_focus_range
        )
        self.camera_panel.lensCalibrationRequested.connect(
            lambda: self.open_machine_setup(1)
        )
        self.camera_panel.bedCalibrationRequested.connect(
            lambda: self.open_machine_setup(2)
        )

        self.machine_panel.fullJogRequested.connect(
            lambda dx, dy, feed: self.controller.jog(dx, dy, feed, full_control=True)
        )
        self.machine_panel.jogRequested.connect(self.controller.jog)
        self.mainboard_z = MainboardZCoordinator(
            self.machine_panel.z_control, self.controller, self,
        )
        self.focus_workspace = LaserFocusWorkspace(
            self.controller, self.machine_panel.z_control, calibration_mode=False,
            main_view=self.workspace,
        )
        self.machine_panel.z_control.attach_focus_workspace(self.focus_workspace)
        self.focus_workspace.panel.install_machine_controls(self.machine_panel)
        self.console_panel.commandSubmitted.connect(self.controller.send_diagnostic)
        self.controller.diagnosticOutput.connect(self.console_panel.append_line)
        self.material_panel.applyPresetRequested.connect(self.apply_material_preset)
        self.material_panel.notice.connect(self.show_notice)
        self.material_panel.error.connect(self.show_error)

        self.runtime_strip.connectRequested.connect(self.controller.connect_machine)
        self.runtime_strip.reconnectRequested.connect(
            self.controller.reconnect_machine
        )
        self.runtime_strip.disconnectRequested.connect(
            self.controller.disconnect_machine
        )
        self.runtime_strip.pauseRequested.connect(self.controller.pause_resume)
        self.runtime_strip.cancelRequested.connect(self._cancel_running_job)
        self.runtime_strip.stopRequested.connect(self.controller.emergency_stop)
        self.actions["generate"].changed.connect(self._sync_generate_controls)
        self._sync_generate_controls()

        self.controller.statusChanged.connect(self._runtime_status)
        self.controller.cameraImageReady.connect(self._camera_image_ready)
        self.controller.cameraImageInvalidated.connect(
            self._camera_image_invalidated
        )
        self.controller.cameraFocusChanged.connect(
            self._camera_focus_changed
        )
        self.controller.traceResultReady.connect(
            self._trace_result_ready
        )
        self.controller.traceRasterPreviewReady.connect(
            self._trace_raster_preview_ready,
            QtCore.Qt.ConnectionType.QueuedConnection,
        )
        self.controller.traceDetectionFailed.connect(
            self._trace_detection_failed
        )
        self.controller.traceColorReady.connect(
            self._trace_color_ready
        )
        self.controller.traceColorFailed.connect(
            self._trace_color_failed
        )
        self.controller.templateMatchReady.connect(
            self._template_match_ready
        )
        self.controller.reviewEvidenceInvalidated.connect(
            self._calibration_review_evidence_invalidated
        )
        self.controller.errorOccurred.connect(self.show_error)
        self.controller.cameraErrorOccurred.connect(self.show_camera_error)
        self.controller.cameraMappingRequired.connect(
            self.show_camera_mapping_required
        )
        self.controller.cameraOverlayErrorOccurred.connect(
            self.show_camera_overlay_error
        )
        self.controller.notice.connect(self.show_notice)
        self.controller.busyChanged.connect(self._busy_changed)
        self.controller.stopInitiated.connect(self._software_stop_started)
        self.controller.jobStarted.connect(self._job_started)
        self.controller.tasksDrained.connect(self._background_tasks_drained)

    def _cancel_running_job(self) -> None:
        self.controller.cancel_job()


    def _refresh_document(self, selected_ids: list[str] | None = None) -> None:
        self.controller.set_workspace_coordinate_space(
            self.document.coordinate_space.value
        )
        if not any(layer.id == self.active_layer_id for layer in self.document.layers):
            self.active_layer_id = self.document.active_layer_id
        if self.workspace.creation_tool in {"rectangle", "polygon"}:
            self.workspace.set_creation_color(
                self.document.get_layer(self.active_layer_id).color
            )
        self.workspace.set_document(self.document)
        self.layer_panel.set_document(self.document, self.active_layer_id)
        self.layer_profiles_bar.update_save_highlight()
        self.object_panel.set_document(
            self.document,
            selected_ids or self.workspace.selected_object_ids(),
        )
        self.transform_panel.set_document_layers(self.document)
        self.palette.set_layers(self.document.layers_in_cut_order(), self.active_layer_id)
        if selected_ids:
            self.workspace.select_objects(selected_ids)
        self._selection_changed(self.workspace.selected_object_ids())
        self._update_title()

    def _set_cursor_status(self, x: float, y: float) -> None:
        prefix = (
            "Honeycomb "
            if self.document.coordinate_space is CoordinateSpace.HONEYCOMB_LOCAL
            else ""
        )
        self.cursor_label.setText(f"{prefix}X {x:8.3f}  Y {y:8.3f} mm")
        self._update_status_bar_layout()

    def _set_zoom_status(self, zoom: float) -> None:
        self.zoom_label.setText(f"Zoom {zoom * 100:.0f}%")
        self._update_status_bar_layout()

    def _selection_changed(self, object_ids: list[str]) -> None:
        known = {item.id: item for item in self.document.objects}
        object_ids = [object_id for object_id in object_ids if object_id in known]
        if not self._expanding_group_selection:
            group_ids = {
                known[object_id].group_id
                for object_id in object_ids
                if known[object_id].group_id is not None
            }
            expanded = set(object_ids)
            for group_id in group_ids:
                expanded.update(item.id for item in self.document.group_members(group_id))
            if expanded != set(object_ids):
                self._expanding_group_selection = True
                try:
                    self.workspace.select_objects(list(expanded))
                finally:
                    self._expanding_group_selection = False
                object_ids = list(expanded)
        objects = [known[object_id] for object_id in object_ids]
        selected_layers = {item.layer_id for item in objects}
        if len(selected_layers) == 1:
            layer_id = next(iter(selected_layers))
            if layer_id != self.active_layer_id:
                # Presentation follows actual assignment. Programmatic panel
                # refresh must never assign a layer to the selection.
                self.set_active_layer(layer_id)
        count = len(objects)
        if not objects:
            selection_text = "0 objects selected"
        else:
            bounds = objects[0].bounds()
            for item in objects[1:]:
                bounds = bounds.union(item.bounds())
            selection_text = (
                f"{count} object{'s' if count != 1 else ''} selected · "
                f"{bounds.width:.3f} × {bounds.height:.3f} mm"
            )
        self.selection_label.setText(selection_text)
        self._update_status_bar_layout()
        self.object_panel.set_selection(object_ids)
        self.transform_panel.set_selection(objects, self.document)
        self.context_bar.set_selection(objects, self.document)
        layout_selection_count = sum(
            1
            for item in objects
            if not is_stock_boundary(item) and not item.locked
        )
        self.stock_layout_toolbar.set_context(
            has_stock=bool(stock_boundaries(self.document)),
            selection_count=layout_selection_count,
        )
        self._update_selected_trace_orientation(objects)

    def _sketch_draft_changed(self, active: bool) -> None:
        if self._authoring_freeze_owner is None:
            self.actions["undo"].setEnabled(active or self.history.can_undo)
            self.actions["redo"].setEnabled(not active and self.history.can_redo)
        undo_label = f"Undo {self.history.undo_text}" if self.history.undo_text else "Undo"
        self.actions["undo"].setText("Cancel unfinished sketch" if active else undo_label)

    def _undo_edit(self) -> None:
        if self.workspace.sketch_draft_active:
            self.workspace.cancel_shape_draft()
            self.show_notice("Unfinished sketch canceled.")
            return
        self.history.undo()

    def _redo_edit(self) -> None:
        if not self.workspace.sketch_draft_active:
            try:
                self.history.redo()
            except LayerOutputChangeError as exc:
                self.show_notice(str(exc))

    def _history_changed(self, stack: CommandStack) -> None:
        if getattr(self, "_job_preparation_busy", False):
            self._cancel_job_preparation(
                "Project changed; discarded the unfinished job preparation"
            )
        blocked_preflight = getattr(self, "_job_preflight_dialog", None)
        if blocked_preflight is not None:
            self._job_preflight_dialog = None
            self.last_job_preflight_report = None
            blocked_preflight.close()
        if (
            self.last_job is not None
            and self.last_job_revision != self.document.revision
        ):
            self._invalidate_generated_job()
        self.actions["undo"].setEnabled(stack.can_undo)
        self.actions["redo"].setEnabled(stack.can_redo)
        self.actions["undo"].setText(
            f"Undo {stack.undo_text}" if stack.undo_text else "Undo"
        )
        self.actions["redo"].setText(
            f"Redo {stack.redo_text}" if stack.redo_text else "Redo"
        )
        self._refresh_document(self.workspace.selected_object_ids())

    def _invalidate_generated_job(self, *, cancel_preparation: bool = True) -> None:
        self._pending_calibration_capture = None
        if cancel_preparation and getattr(self, "_job_preparation_busy", False):
            self._cancel_job_preparation(
                "Project changed; discarded the unfinished job preparation"
            )
        cancel_render = getattr(self, "_cancel_job_render", None)
        if cancel_render is not None:
            cancel_render()
        self.last_job = None
        self.last_job_name = ""
        self.last_job_powered = False
        self.last_job_revision = None
        self.last_job_work_area = None
        self.last_job_coordinate_frame = None
        self.last_job_preview_data = None
        self.last_job_preflight_report = None
        preflight_dialog = getattr(self, "_job_preflight_dialog", None)
        if preflight_dialog is not None:
            preflight_dialog.close()
            self._job_preflight_dialog = None
        preview_dialog = getattr(self, "_job_preview_dialog", None)
        if preview_dialog is not None:
            preview_dialog.close()
            self._job_preview_dialog = None
        if hasattr(self, "workspace"):
            self.workspace.clear_toolpath_preview()
        clear_prepared_job = getattr(
            getattr(self, "job_progress", None), "clear_prepared_job", None
        )
        if clear_prepared_job is not None:
            clear_prepared_job()
        if hasattr(self, "actions") and "export_gcode" in self.actions:
            self.actions["export_gcode"].setEnabled(False)
            if "preview_job" in self.actions:
                self.actions["preview_job"].setEnabled(False)

    def _document_center(self) -> tuple[float, float]:
        return self.document.work_area.center

    def set_active_layer(self, layer_id: str) -> None:
        layer = self.document.get_layer(layer_id)
        self.active_layer_id = layer_id
        if self.workspace.creation_tool in {"rectangle", "polygon"}:
            self.workspace.set_creation_color(layer.color)
        self.layer_panel.set_document(self.document, layer_id)
        self.palette.set_layers(self.document.layers_in_cut_order(), layer_id)

    def _queue_layer_choice(self, layer_id: str) -> None:
        # Capture the selection now, but let the native tree/button signal
        # return before history refresh rebuilds its widgets.
        self.layerChoiceRequested.emit(self.workspace.selected_object_ids(), layer_id, True)

    def _apply_layer_choice(self, selected: list[str], layer_id: str, from_cuts: bool) -> None:
        self._commit_project_numeric_edit()
        if layer_id not in {layer.id for layer in self.document.layers}:
            return
        known = {item.id: item for item in self.document.objects}
        previous_layer = self.active_layer_id
        self.set_active_layer(layer_id)
        changed = [
            object_id
            for object_id in selected
            if object_id in known and known[object_id].layer_id != layer_id
        ]
        if not changed:
            return
        if from_cuts and (related := _image_layer_targets(known, selected, layer_id)):
            self.workspace.select_objects(related)
            return
        if not self._assign_layer(changed, layer_id):
            if any(layer.id == previous_layer for layer in self.document.layers):
                self.set_active_layer(previous_layer)
        else:
            layer = self.document.get_layer(layer_id)
            self.show_notice(
                f"Assigned {len(changed)} selected object"
                f"{'s' if len(changed) != 1 else ''} to {layer.name}"
            )

    def apply_material_preset(self, preset: MaterialPreset) -> None:
        machine_profile_id, tool_head_profile_id = (
            E3MainWindow._running_material_profile_ids(self)
        )
        compatibility = preset.compatibility(
            machine_profile_id=machine_profile_id,
            tool_head_profile_id=tool_head_profile_id,
        )
        if not compatibility.can_apply:
            self.show_error(
                f"Cannot apply {preset.material} \N{MIDDLE DOT} {preset.name}: "
                f"the recipe is {compatibility.label.lower()} for the running "
                "machine and tool-head profiles."
            )
            return
        layer = self.document.get_layer(self.active_layer_id)
        if _incompatible_image_mode(self.document, layer, preset.mode):
            self.show_notice("This layer contains an image. Choose a Raster recipe or select the outline first.")
            return
        replacement = preset.apply_to_layer(
            layer,
            machine_profile_id=machine_profile_id,
            tool_head_profile_id=tool_head_profile_id,
        )
        self.history.execute(
            UpdateLayerCommand(
                self.document,
                layer.id,
                replacement,
                description=f"Apply {preset.material} recipe",
            )
        )
        self._refresh_document(self.workspace.selected_object_ids())
        self.show_notice(
            f"Applied {preset.material} · {preset.name} to {layer.name}"
        )

    def add_layer(self) -> None:
        self._create_layer()

    def add_palette_layer(self, color: str) -> None:
        self._create_layer(color=str(color))

    def _create_layer(self, color: str | None = None) -> None:
        selected = self.workspace.selected_object_ids()
        index = len(self.document.layers)
        layer = OperationLayer(
            name=f"Layer {index + 1:02d}",
            color=color or self.document.next_layer_color(),
            priority=self.document.next_layer_priority(),
        )
        if selected:
            layer.output_enabled = False
            layer.power_percent = 0.0
        self.history.execute(AddLayerCommand(self.document, layer))
        self.active_layer_id = layer.id
        self._refresh_document()
        if selected and self._assign_layer(selected, layer.id):
            self.show_notice(
                f"Created {layer.name} and assigned {len(selected)} selected object"
                f"{'s' if len(selected) != 1 else ''}"
            )

    def move_layer(self, layer_id: str, delta: int) -> None:
        order = [layer.id for layer in self.document.layers_in_cut_order()]
        index = order.index(layer_id)
        target = max(0, min(index + int(delta), len(order) - 1))
        if target == index:
            return
        order.pop(index)
        order.insert(target, layer_id)
        self.history.execute(
            ReorderLayersCommand(
                self.document,
                order,
                description="Move layer up" if delta < 0 else "Move layer down",
            )
        )
        self.active_layer_id = layer_id
        self._refresh_document(self.workspace.selected_object_ids())

    def remove_layer(self, layer_id: str) -> None:
        self._commit_project_numeric_edit()
        try:
            command = RemoveLayerCommand(self.document, layer_id)
            self.history.execute(command)
        except ValueError as exc:
            self.show_error(str(exc))
            return
        self.active_layer_id = command.fallback_id
        self._refresh_document()

    def _queue_layer_edit(self, layer_id: str, changes: dict[str, Any]) -> None:
        self._pending_layer_edits.append((self.document, layer_id, dict(changes)))
        QtCore.QTimer.singleShot(0, self._flush_layer_edits)

    def _flush_layer_edits(self) -> None:
        pending, self._pending_layer_edits = self._pending_layer_edits, []
        for document, layer_id, changes in pending:
            if document is self.document and layer_id in {layer.id for layer in document.layers}:
                self._layer_edited(layer_id, changes)

    def _commit_project_numeric_edit(self) -> None:
        # Toolbar clicks and shortcuts need not move keyboard focus. Finish the
        # active project editor before saving or capturing a toolpath snapshot.
        focused = QtWidgets.QApplication.focusWidget()
        while focused is not None and not isinstance(focused, QtWidgets.QAbstractSpinBox):
            focused = focused.parentWidget()
        if focused is not None and any(
            panel.isAncestorOf(focused)
            for panel in (self.layer_panel, self.context_bar, self.transform_panel)
        ):
            focused.clearFocus()
        # Drain only our data queue, without re-entering unrelated Qt events or
        # rebuilding a tree from inside its native itemChanged signal frame.
        self._flush_layer_edits()

    def _layer_edited(self, layer_id: str, changes: dict[str, Any]) -> None:
        layer = self.document.get_layer(layer_id)
        payload = layer.to_dict()
        payload.update(changes)
        payload["mode"] = str(changes.get("mode", payload["mode"]))
        replacement = OperationLayer.from_dict(payload)
        if replacement.to_dict() == layer.to_dict():
            return
        if _incompatible_image_mode(self.document, layer, replacement.mode):
            self.layer_panel.set_document(self.document, layer_id)
            self.show_notice("This layer contains an image. Keep it on Raster and select its outline for Line.")
            return
        self.history.execute(
            UpdateLayerCommand(
                self.document,
                layer_id,
                replacement,
                description=f"Edit {layer.name}",
            )
        )
        self._refresh_document(self.workspace.selected_object_ids())

    def _add_object(self, item: SceneObject, description: str) -> None:
        command = AddObjectCommand(self.document, item, description=description)
        self.history.execute(command)
        self.workspace.select_objects([item.id])

    def _cancel_current_function(self) -> None:
        self.workspace.cancel_authoring_interaction()
        self.actions["select_tool"].setChecked(True)
        self.show_notice("Current tool cancelled; selection cleared")

    def _activate_selection_tool(self, *, show_message: bool = True) -> None:
        self.actions["select_tool"].setChecked(True)
        cancel_area = getattr(self.workspace, "cancel_trace_detection_area_selection", None)
        if callable(cancel_area):
            cancel_area()
        self.workspace.set_creation_tool(None)
        self.workspace.cancel_point_pick()
        self.workspace.setFocus(QtCore.Qt.FocusReason.OtherFocusReason)
        if show_message:
            self.show_notice("Selection tool active")

    def add_rectangle(self) -> None:
        layer = self.document.get_layer(self.active_layer_id)
        self.actions["rectangle"].setChecked(True)
        self.workspace.set_creation_tool("rectangle", color=layer.color)
        self.show_notice(
            "Rectangle tool: drag between opposite corners; choose Select or "
            "right-click the canvas to finish."
        )

    def add_polygon(self) -> None:
        layer = self.document.get_layer(self.active_layer_id)
        self.actions["polygon"].setChecked(True)
        self.workspace.set_creation_tool("polygon", color=layer.color)
        self.show_notice(
            "Polygon: click the center, move to set size and angle, then click again. "
            "Enter 3–12 sides to preview; Create finishes, Cancel discards."
        )

    def _polygon_draw_committed(
        self, center_x_mm: float, center_y_mm: float, radius_mm: float,
        angle_deg: float, sides: int,
    ) -> None:
        self._add_object(
            create_regular_polygon(
                self.active_layer_id, (center_x_mm, center_y_mm), radius_mm, angle_deg, sides,
            ),
            "Add polygon",
        )
        self.show_notice(f"Created {sides}-sided polygon, radius {radius_mm:.3f} mm")

    def _creation_tool_changed(self, tool: str) -> None:
        drawing_rectangle = tool == "rectangle"
        self.actions["rectangle"].setChecked(drawing_rectangle)
        self.actions["polygon"].setChecked(tool == "polygon")
        self.actions["ellipse"].setChecked(tool == "circle")
        self.actions["center_rectangle"].setChecked(tool == "center_rectangle")
        self.actions["select_tool"].setChecked(not tool)
        if drawing_rectangle:
            self.direct_edit_label.setText("Rectangle | drag to draw")
            self.direct_edit_label.setToolTip(
                "Drag between opposite corners. The active operation color is "
                "used; choose Select or right-click the canvas to finish."
            )
        elif tool in {"circle", "center_rectangle"}:
            name = "Circle" if tool == "circle" else "Center rectangle"
            self.direct_edit_label.setText(f"{name} | click center, then size")
            key = "ellipse" if tool == "circle" else tool
            self.direct_edit_label.setToolTip(self.actions[key].toolTip())
        elif tool == "polygon":
            self.direct_edit_label.setText("Polygon | click center, then size")
            self.direct_edit_label.setToolTip(
                "Click the center, move to size and rotate, then click to lock. "
                "Type 3–12 sides for a live preview. Right-click exits drawing."
            )
        else:
            self.direct_edit_label.setText("Move | Size | Rotate")
            self.direct_edit_label.setToolTip(
                "Drag an object to move it; use its corner and rotation handles "
                "for direct editing. Hold Ctrl for horizontal/vertical; Shift for 15-degree snapping."
            )
        self._update_status_bar_layout()

    def _rectangle_draft_changed(self, bounds: Bounds | None) -> None:
        if bounds is None:
            if self.workspace.creation_tool == "rectangle":
                self.direct_edit_label.setText("Rectangle | drag to draw")
                self._update_status_bar_layout()
            return
        self.direct_edit_label.setText(
            f"Rectangle | W {bounds.width:.3f}  H {bounds.height:.3f} mm"
        )
        self._update_status_bar_layout()

    def _rectangle_draw_committed(
        self,
        center_x_mm: float,
        center_y_mm: float,
        width_mm: float,
        height_mm: float,
    ) -> None:
        self._add_object(
            SceneObject.rectangle(
                self.active_layer_id,
                center=(center_x_mm, center_y_mm),
                width_mm=width_mm,
                height_mm=height_mm,
                corner_radius_mm=0.0,
            ),
            "Add rectangle",
        )
        self.show_notice(
            f"Rectangle created: {width_mm:.3f} x {height_mm:.3f} mm"
        )

    def _activate_sketch_tool(self, tool: str) -> None:
        key = "ellipse" if tool == "circle" else tool
        if not self.actions[key].isEnabled():
            return
        self.actions[key].setChecked(True)
        self.workspace.set_creation_tool(tool, color="#079669")
        self.show_notice(self.actions[key].toolTip())

    def _sketch_created(self, tool: str, bounds: Bounds, parent_id: str | None) -> None:
        if self._closing or self._authoring_freeze_owner is not None or tool != self.workspace.creation_tool:
            return
        area = self.document.work_area
        if not (area.contains(bounds.x_min, bounds.y_min) and area.contains(bounds.x_max, bounds.y_max)):
            self.show_notice("Draw the entire sketch inside the work area.")
            return
        layer = self.document.get_layer(self.active_layer_id)
        if not layer.visible:
            self.show_notice("Choose a visible layer before placing a guide.")
            return
        try:
            if tool == "circle":
                center = bounds.center
                if parent_id is not None:
                    parent = self.document.get_object(parent_id)
                    center = (parent.transform.x_mm, parent.transform.y_mm)
                    if not parent.visible or not self.document.get_layer(parent.layer_id).visible or any(
                        abs(a - b) > 1e-8 for a, b in zip(center, bounds.center, strict=True)
                    ):
                        raise ValueError("The rectangle changed. Pick its center again.")
                item = SceneObject.circle(
                    layer.id, center=center, diameter_mm=bounds.width, sketch_center_id=parent_id,
                )
            elif tool == "center_rectangle":
                item = SceneObject.rectangle(
                    layer.id, name="Center rectangle", center=bounds.center,
                    width_mm=bounds.width, height_mm=bounds.height, is_sketch_guide=True,
                )
            else:
                return
            self._add_object(item, f"Draw {item.name.lower()}")
        except (KeyError, ValueError) as exc:
            self.show_notice(str(exc))
            return
        message = "Center linked. " if parent_id is not None else ""
        self.show_notice(message + "Guide created. Choose Guide above the canvas to assign Raster, Vector or Cut.")

    def _detach_sketch_center(self, object_id: str) -> None:
        if self._closing or self._authoring_freeze_owner is not None:
            return
        try:
            self.history.execute(DetachSketchCenterCommand(self.document, object_id))
        except (KeyError, ValueError) as exc:
            self.show_notice(str(exc))
            return
        self.show_notice("Center link removed. The circle can move independently.")

    def _assign_guide_operation(self, operation: str) -> None:
        if self._closing or self._authoring_freeze_owner is not None:
            return
        if operation not in {"Raster", "Vector", "Cut"}:
            raise ValueError("Unknown sketch operation")
        ids = self.workspace.selected_object_ids()
        guides = [self.document.get_object(key) for key in ids]
        if not guides or any(not obj.is_sketch_guide or obj.locked for obj in guides):
            self.show_notice("Select only unlocked guides to assign an operation.")
            return
        # Vector and Cut both follow the outline. Never infer power from an operation name.
        layer = OperationLayer(
            name=f"{operation} {len(self.document.layers) + 1:02d}",
            mode=LayerMode.RASTER if operation == "Raster" else LayerMode.LINE,
            color={"Raster": "#101010", "Vector": "#079669", "Cut": "#F02C3D"}[operation],
            power_percent=0.0, output_enabled=False, priority=self.document.next_layer_priority(),
        )
        add = AddLayerCommand(self.document, layer)
        assign = AssignLayerCommand(self.document, ids, layer.id, promote_guides=True)

        def redo() -> None:
            add.redo()
            try:
                assign.redo()
            except Exception:
                add.undo()
                raise

        def undo() -> None:
            assign.undo()
            add.undo()

        self.history.execute(FunctionalCommand(f"Assign {operation} to guides", redo, undo))
        self.workspace.select_objects(ids)
        self.show_notice(f"{layer.name} created with output off and power at 0%. Review settings in Cuts.")

    def add_line(self) -> None:
        self._activate_selection_tool(show_message=False)
        self._add_object(
            SceneObject.line(
                self.active_layer_id,
                center=self._document_center(),
                length_mm=40.0,
            ),
            "Add line",
        )

    def add_text(self) -> None:
        self._activate_selection_tool(show_message=False)
        dialog = VectorTextDialog(self)
        if dialog.exec() != QtWidgets.QDialog.DialogCode.Accepted:
            return
        try:
            command = CreateTextCommand(
                self.document,
                self.active_layer_id,
                dialog.options(),
                center=self._document_center(),
            )
            self.history.execute(command)
        except Exception as exc:
            self.show_error(f"Could not create vector text: {exc}")
            return
        self.workspace.select_objects([item.id for item in command.items])
        item = command.items[0]
        if command.layers:
            self.show_notice(
                "Created text operations with Output off. Set speed and power "
                "in Cuts / Layers, then enable Output."
            )
        elif item.metadata.get("text_vector_mode") == "stencil":
            self.show_notice(
                "Created stencil-safe vector text with "
                f"{int(item.metadata.get('text_bridge_count', 0))} material "
                "bridge"
                f"{'s' if int(item.metadata.get('text_bridge_count', 0)) != 1 else ''}"
            )

    def delete_selection(self) -> None:
        # A sketch retains the previous selection while the user types dimensions.
        if self.workspace.sketch_draft_active:
            return
        selected = self.workspace.selected_object_ids()
        if selected:
            self.history.execute(RemoveObjectsCommand(self.document, selected))

    def duplicate_selection(self) -> None:
        selected = self.workspace.selected_object_ids()
        if not selected:
            return
        command = DuplicateObjectsCommand(self.document, selected)
        self.history.execute(command)
        self.workspace.select_objects([item.id for item in command.duplicates])

    def _object_moved(
        self,
        object_id: str,
        before: tuple[float, float],
        after: tuple[float, float],
    ) -> None:
        item = self.document.get_object(object_id)
        delta_x = after[0] - before[0]
        delta_y = after[1] - before[1]
        members = self.document.group_members(item.group_id) if item.group_id else [item]
        transforms = {
            member.id: member.transform.copy(
                x_mm=member.transform.x_mm + delta_x,
                y_mm=member.transform.y_mm + delta_y,
            )
            for member in members
        }
        try:
            self.history.execute(
                UpdateTransformsCommand(
                    self.document,
                    transforms,
                    description="Move group" if item.group_id else "Move object",
                )
            )
        except ValueError as exc:
            self._refresh_document([member.id for member in members])
            self.show_notice(str(exc))
            return
        self.workspace.select_objects([member.id for member in members])

    def _object_transform_committed(
        self,
        object_id: str,
        before: Transform,
        after: Transform,
    ) -> None:
        item = self.document.get_object(object_id)
        if item.transform.to_dict() != before.to_dict():
            self.workspace.refresh_object(object_id)
            self.show_notice("The object changed; direct transform was cancelled")
            return
        if item.kind == ObjectKind.RECTANGLE:
            radius = min(
                float(item.geometry.get("corner_radius_mm", 0.0)),
                min(after.width_mm, after.height_mm) / 2.0,
            )
            self._rectangle_shape_edited(object_id, after, radius)
            return
        self._transform_edited(object_id, after)

    def _object_edited(self, object_id: str, changes: dict[str, Any]) -> None:
        item = self.document.get_object(object_id)
        if all(getattr(item, name) == value for name, value in changes.items()):
            return
        self.history.execute(
            UpdateObjectPropertiesCommand(
                self.document,
                object_id,
                changes,
                description=f"Edit {item.name}",
            )
        )
        self.workspace.select_objects([object_id])

    def _transform_edited(self, object_id: str, transform: Transform) -> None:
        current = self.document.get_object(object_id).transform
        if current.to_dict() == transform.to_dict():
            return
        try:
            self.history.execute(UpdateTransformCommand(self.document, object_id, transform))
        except ValueError as exc:
            self._refresh_document([object_id])
            self.show_notice(str(exc))
            return
        self.workspace.select_objects([object_id])

    def _rectangle_shape_edited(
        self,
        object_id: str,
        transform: Transform,
        corner_radius_mm: float,
    ) -> None:
        item = self.document.get_object(object_id)
        geometry = dict(item.geometry)
        geometry["corner_radius_mm"] = float(corner_radius_mm)
        if (
            item.transform.to_dict() == transform.to_dict()
            and item.geometry == geometry
        ):
            return
        try:
            self.history.execute(
                UpdateObjectShapeCommand(
                    self.document,
                    object_id,
                    transform,
                    geometry,
                    description=f"Edit {item.name} shape",
                )
            )
        except ValueError as exc:
            self._refresh_document([object_id])
            self.show_notice(str(exc))
            return
        self.workspace.select_objects([object_id])

    def _confirm_layer_transfer(self, warning: str) -> bool:
        dialog = QtWidgets.QMessageBox(self)
        dialog.setWindowTitle("Review laser output")
        dialog.setIcon(QtWidgets.QMessageBox.Icon.Warning)
        dialog.setTextFormat(QtCore.Qt.TextFormat.PlainText)
        dialog.setText(warning)
        dialog.setInformativeText("Apply these layer settings to the affected artwork?")
        buttons = QtWidgets.QMessageBox.StandardButton
        dialog.setStandardButtons(buttons.Yes | buttons.Cancel)
        dialog.setDefaultButton(buttons.Cancel)
        try:
            return dialog.exec() == buttons.Yes
        finally:
            dialog.deleteLater()

    def _assign_layer(self, object_ids: list[str], layer_id: str) -> bool:
        if self.document.get_layer(layer_id).mode != LayerMode.RASTER:
            requested = set(object_ids)
            if any(obj.id in requested and obj.kind is ObjectKind.IMAGE for obj in self.document.objects):
                # Reject the whole assignment, including mixed selections. Restore
                # the pickers to the actual layers without touching undo history.
                self._refresh_document(self.workspace.selected_object_ids())
                self.show_notice("Images need a Raster layer. Select the outline in Objects to assign a Line layer.")
                return False
        try:
            self.history.execute(AssignLayerCommand(self.document, object_ids, layer_id))
        except LayerOutputChangeError as exc:
            # Bind review to this exact selection and layer settings before opening the dialog.
            command = AssignLayerCommand(self.document, object_ids, layer_id, confirm_output_change=True)
            if not self._confirm_layer_transfer(str(exc)) or self.document is not command.document:
                self._refresh_document(self.workspace.selected_object_ids())
                return False
            try:
                self.history.execute(command)
            except (KeyError, ValueError) as changed:
                self._refresh_document(self.workspace.selected_object_ids())
                self.show_notice(str(changed))
                return False
        self.workspace.select_objects(object_ids)
        return True

    def fit_selected_arc(self) -> None:
        """Preview a selected edge; the ordinary shape command owns the commit."""

        if (
            getattr(self, "_closing", False)
            or getattr(self, "_authoring_freeze_owner", None) is not None
        ):
            return
        selected = self.workspace.selected_object_ids()
        if len(selected) != 1:
            self.show_notice("Select one unlocked vector to fit an arc")
            return
        document = self.document
        try:
            source = document.get_object(selected[0])
        except KeyError:
            self.show_notice("Select one unlocked vector to fit an arc")
            return
        if source.locked or source.kind not in {ObjectKind.PATH, ObjectKind.POLYGON}:
            self.show_notice("Select one unlocked vector to fit an arc")
            return
        if source.path_geometry().segment_count > MAX_ARC_FIT_SEGMENTS:
            self.show_notice("This vector has too many edge segments; simplify it before fitting an arc")
            return
        snapshot = copy.deepcopy(source.to_dict())
        dialog = ArcFitDialog(source, self)
        if dialog.exec() != QtWidgets.QDialog.DialogCode.Accepted:
            return
        result = dialog.accepted_fit
        if result is None:
            self.show_notice("Choose a valid arc preview before applying")
            return
        if (
            getattr(self, "_closing", False)
            or getattr(self, "_authoring_freeze_owner", None) is not None
            or self.document is not document
            or self.workspace.selected_object_ids() != selected
        ):
            self.show_notice("The project changed; reopen Fit arc to review the current edge")
            return
        try:
            current = document.get_object(source.id)
        except KeyError:
            current = None
        if current is not source or current.to_dict() != snapshot:
            self.show_notice("The vector changed; reopen Fit arc to review the current edge")
            return
        try:
            self.history.execute(
                UpdateObjectShapeCommand(
                    document, source.id, source.transform, result.geometry.to_dict(),
                    description="Fit arc",
                )
            )
        except (TypeError, ValueError) as exc:
            self.show_error(f"Could not apply arc: {exc}")
            return
        self.workspace.select_objects(selected)


    def group_selection(self) -> None:
        selected = self.workspace.selected_object_ids()
        if len(selected) < 2:
            self.show_notice("Select at least two objects to group")
            return
        command = GroupObjectsCommand(self.document, selected)
        self.history.execute(command)
        self.workspace.select_objects(selected)

    def ungroup_selection(self) -> None:
        selected = self.workspace.selected_object_ids()
        try:
            command = UngroupObjectsCommand(self.document, selected)
        except ValueError as exc:
            self.show_notice(str(exc))
            return
        affected = list(command.before)
        self.history.execute(command)
        self.workspace.select_objects(affected)

    def align_selection(self, alignment: Alignment) -> None:
        selected = self.workspace.selected_object_ids()
        transforms = aligned_transforms(self.document, selected, alignment)
        if not transforms:
            self.show_notice("Select at least two objects to align")
            return
        if not _apply_selection_transforms(self, transforms, f"Align {alignment.value}"):
            return
        self.workspace.select_objects(selected)

    def _center_selection_in_stock(
        self,
        *,
        horizontal: bool = False,
        vertical: bool = False,
    ) -> None:
        selected = self.workspace.selected_object_ids()
        try:
            transforms = center_selection_on_stock(
                self.document,
                selected,
                horizontal=horizontal,
                vertical=vertical,
            )
        except ValueError as exc:
            self.show_notice(str(exc))
            return
        description = (
            "Center selection in stock"
            if horizontal and vertical
            else "Center selection horizontally in stock"
            if horizontal
            else "Center selection vertically in stock"
        )
        if not _apply_selection_transforms(self, transforms, description):
            return
        self.workspace.select_objects(selected)
        self.show_notice(description)

    def _snap_selection_rotation_to_stock(self, edge_mode: str) -> None:
        selected = self.workspace.selected_object_ids()
        try:
            transforms, edge = snap_selection_rotation_to_stock(
                self.document,
                selected,
                edge_mode=edge_mode,
            )
        except ValueError as exc:
            self.show_notice(str(exc))
            return
        if not _apply_selection_transforms(self, transforms, "Snap rotation to stock edge"):
            return
        self.workspace.select_objects(selected)
        self.show_notice(
            f"Rotated selection parallel to the {edge_mode} stock edge "
            f"({edge.angle_deg:.2f}°)"
        )

    def _fit_selection_to_stock(self, margin_mm: float) -> None:
        selected = self.workspace.selected_object_ids()
        try:
            transforms = fit_selection_to_stock(
                self.document,
                selected,
                margin_mm=margin_mm,
            )
        except ValueError as exc:
            self.show_notice(str(exc))
            return
        if not _apply_selection_transforms(self, transforms, f"Fit selection to stock with {margin_mm:g} mm margin"):
            return
        self.workspace.select_objects(selected)
        self.show_notice(
            f"Fit selection inside the stock boundary with a {margin_mm:g} mm margin"
        )

    def _set_custom_stock_margin(self) -> None:
        dialog = _StockMarginDialog(self.stock_layout_toolbar.fit_margin_mm, self)
        if dialog.exec() != QtWidgets.QDialog.DialogCode.Accepted:
            return
        margin = dialog.margin.value()
        self.stock_layout_toolbar.set_fit_margin(margin)
        self._fit_selection_to_stock(margin)

    def distribute_selection(self, *, horizontal: bool) -> None:
        selected = self.workspace.selected_object_ids()
        if not selected:
            self.show_notice("Select the objects to distribute first")
            return
        dialog = DistributionDialog(
            self.document, selected, horizontal=horizontal, parent=self,
        )
        if dialog.exec() != QtWidgets.QDialog.DialogCode.Accepted:
            return
        transforms = dialog.transforms
        if not _apply_selection_transforms(self, transforms, "Distribute horizontally" if horizontal else "Distribute vertically"):
            return
        self.workspace.select_objects(selected)

    def reorder_selection(self, mode: str) -> None:
        selected = self.workspace.selected_object_ids()
        if not selected:
            self.show_notice("Select at least one object to reorder")
            return
        selected_set = set(selected)
        order = [item.id for item in self.document.objects]
        if mode == "front":
            order = [object_id for object_id in order if object_id not in selected_set] + [
                object_id for object_id in order if object_id in selected_set
            ]
            description = "Bring to front"
        elif mode == "back":
            order = [object_id for object_id in order if object_id in selected_set] + [
                object_id for object_id in order if object_id not in selected_set
            ]
            description = "Send to back"
        elif mode == "raise":
            for index in range(len(order) - 2, -1, -1):
                if order[index] in selected_set and order[index + 1] not in selected_set:
                    order[index], order[index + 1] = order[index + 1], order[index]
            description = "Raise objects"
        elif mode == "lower":
            for index in range(1, len(order)):
                if order[index] in selected_set and order[index - 1] not in selected_set:
                    order[index], order[index - 1] = order[index - 1], order[index]
            description = "Lower objects"
        else:
            raise ValueError(f"Unknown object-order mode: {mode}")
        current = [item.id for item in self.document.objects]
        if order == current:
            return
        self.history.execute(
            ReorderObjectsCommand(self.document, order, description=description)
        )
        self.workspace.select_objects(selected)

    def import_file(self) -> None:
        handlers = {
            SVG_IMPORTER_SPEC: self.import_svg,
            RASTER_IMPORTER_SPEC: self.import_image,
            LIGHTBURN_IMPORTER_SPEC: self.import_lightburn,
            GCODE_IMPORTER_SPEC: self.import_gcode,
        }
        patterns = " ".join(
            f"*{suffix} *{suffix.upper()}" for spec in handlers for suffix in spec.suffixes
        )
        filename, _ = QtWidgets.QFileDialog.getOpenFileName(
            self,
            "Import",
            str(Path.home()),
            f"Supported files ({patterns})",
        )
        if not filename:
            return
        handler = handlers.get(DEFAULT_IMPORTER_REGISTRY.for_path(filename))
        if handler is None:
            self.show_error("Unsupported file type. Choose a file listed in the Import dialog.")
            return
        handler(filename)

    def import_svg(self, filename: str) -> None:
        try:
            manifest = scan_svg_file(filename)
        except Exception as exc:
            self.show_error(f"Could not inspect SVG: {exc}")
            return
        if (
            not review_import_manifest(manifest, self)
            or not manifest.ready_for_parse
        ):
            return
        try:
            result = load_svg_project(
                filename,
                expected_source_sha256=manifest.source_sha256,
            )
            geometry = result.geometry
            polylines = [
                {
                    "points": [[float(x), float(-y)] for x, y in line.points],
                    "closed": line.closed,
                }
                for line in geometry.physical_polylines()
            ]
            item = SceneObject.path(
                self.active_layer_id,
                polylines,
                name=Path(result.source_name).stem,
                center=self._document_center(),
                source_name=result.source_name,
                source_svg=result.source_text,
            )
            self._add_object(item, "Import SVG")
        except Exception as exc:
            self.show_error(f"Could not import SVG: {exc}")

    def import_gcode(self, filename: str) -> None:
        try:
            manifest = scan_gcode_file(filename)
        except Exception as exc:
            self.show_error(f"Could not inspect G-code: {exc}")
            return
        if (
            not review_import_manifest(manifest, self)
            or not manifest.ready_for_parse
        ):
            return
        try:
            result = load_gcode_project(
                filename,
                center=self._document_center(),
                expected_source_sha256=manifest.source_sha256,
            )
            layer_start = len(self.document.layers)
            priority = self.document.next_layer_priority()
            for offset, layer in enumerate(result.layers):
                layer.priority = priority + offset
            layer_commands = [
                AddLayerCommand(
                    self.document,
                    layer,
                    index=layer_start + offset,
                    description="Import G-code layer",
                )
                for offset, layer in enumerate(result.layers)
            ]
            object_command = AddObjectsCommand(
                self.document,
                result.objects,
                description="Import G-code objects",
            )
            previous_active_layer_id = self.active_layer_id
            imported_layer_id = result.layers[0].id

            def redo_import() -> None:
                for command in layer_commands:
                    command.redo()
                object_command.redo()
                self.active_layer_id = imported_layer_id

            def undo_import() -> None:
                object_command.undo()
                for command in reversed(layer_commands):
                    command.undo()
                self.active_layer_id = previous_active_layer_id

            self.history.execute(
                FunctionalCommand(
                    "Import G-code",
                    redo_import,
                    undo_import,
                )
            )
        except Exception as exc:
            self.show_error(f"Could not import G-code: {exc}")
            return

        self._activate_selection_tool(show_message=False)
        object_ids = [item.id for item in result.objects]
        self.workspace.select_objects(object_ids)
        if result.warnings:
            details = "\n".join(f"• {warning}" for warning in result.warnings[:12])
            if len(result.warnings) > 12:
                details += f"\n• …and {len(result.warnings) - 12} more warning(s)"
            QtWidgets.QMessageBox.warning(
                self,
                "G-code import review required",
                "The design was imported, but these items need review:\n\n" + details,
            )
        self.show_notice(
            f"Imported {len(result.objects)} G-code operation object"
            f"{'s' if len(result.objects) != 1 else ''} on {len(result.layers)} "
            f"output-disabled layer{'s' if len(result.layers) != 1 else ''}; "
            "review every speed and power value before enabling output"
        )

    def import_lightburn(self, filename: str) -> None:
        try:
            manifest = scan_lightburn_file(filename)
        except Exception as exc:
            self.show_error(f"Could not inspect LightBurn project: {exc}")
            return
        if (
            not review_import_manifest(manifest, self)
            or not manifest.ready_for_parse
        ):
            return
        try:
            result = load_lightburn_project(
                filename,
                center=self._document_center(),
                expected_source_sha256=manifest.source_sha256,
            )
            layer_start = len(self.document.layers)
            priority = self.document.next_layer_priority()
            for offset, layer in enumerate(result.layers):
                layer.priority = priority + offset
            layer_commands = [
                AddLayerCommand(
                    self.document,
                    layer,
                    index=layer_start + offset,
                    description="Import LightBurn layer",
                )
                for offset, layer in enumerate(result.layers)
            ]
            object_command = AddObjectsCommand(
                self.document,
                result.objects,
                description="Import LightBurn objects",
            )
            previous_active_layer_id = self.active_layer_id
            imported_layer_id = result.layers[0].id

            def redo_import() -> None:
                for command in layer_commands:
                    command.redo()
                object_command.redo()
                self.active_layer_id = imported_layer_id

            def undo_import() -> None:
                object_command.undo()
                for command in reversed(layer_commands):
                    command.undo()
                self.active_layer_id = previous_active_layer_id

            self.history.execute(
                FunctionalCommand(
                    "Import LightBurn project",
                    redo_import,
                    undo_import,
                )
            )
        except Exception as exc:
            self.show_error(f"Could not import LightBurn project: {exc}")
            return

        self._activate_selection_tool(show_message=False)
        object_ids = [item.id for item in result.objects]
        self.workspace.select_objects(object_ids)
        if result.warnings:
            details = "\n".join(f"• {warning}" for warning in result.warnings[:12])
            if len(result.warnings) > 12:
                details += f"\n• …and {len(result.warnings) - 12} more warning(s)"
            QtWidgets.QMessageBox.warning(
                self,
                "LightBurn import review required",
                "The project was imported, but these items need review:\n\n" + details,
            )
        self.show_notice(
            f"Imported {len(result.objects)} LightBurn object"
            f"{'s' if len(result.objects) != 1 else ''} on {len(result.layers)} "
            f"output-disabled layer{'s' if len(result.layers) != 1 else ''}; "
            "review every setting before enabling output"
        )

    def import_image(self, filename: str) -> None:
        try:
            manifest = scan_raster_file(filename)
        except Exception as exc:
            self.show_error(f"Could not inspect raster image: {exc}")
            return
        if (
            not review_import_manifest(manifest, self)
            or not manifest.ready_for_parse
        ):
            return
        try:
            payload = read_raster_asset_payload(
                filename,
                expected_source_sha256=manifest.source_sha256,
            )
        except Exception as exc:
            self.show_error(f"Could not import raster image: {exc}")
            return
        metadata = payload.metadata
        image_size = QtCore.QSize(metadata.width, metadata.height)
        layer = self.document.get_layer(self.active_layer_id)
        if layer.mode != LayerMode.RASTER:
            layer = OperationLayer(
                name=f"Raster {len(self.document.layers) + 1:02d}",
                color=self.document.next_layer_color(),
                mode=LayerMode.RASTER,
                priority=self.document.next_layer_priority(),
                output_enabled=True,
            )
            self.history.execute(
                AddLayerCommand(self.document, layer, description="Add raster layer")
            )
            self.active_layer_id = layer.id
        width_mm = min(80.0, self.document.work_area.width * 0.5)
        height_mm = width_mm * image_size.height() / image_size.width()
        if height_mm > self.document.work_area.height * 0.5:
            height_mm = self.document.work_area.height * 0.5
            width_mm = height_mm * image_size.width() / image_size.height()
        item = SceneObject(
            name=Path(filename).stem,
            kind=ObjectKind.IMAGE,
            layer_id=layer.id,
            transform=Transform(
                *self._document_center(),
                width_mm=width_mm,
                height_mm=height_mm,
            ),
            geometry={"asset": str(Path(filename).resolve())},
        )
        self._add_object(item, "Import raster image")
        self.show_notice(
            "Imported grayscale raster image with deterministic ordered dithering"
        )

    def detach_image_outline(self, object_id: str) -> None:
        from ..project.image_outline import DetachOutlineCommand

        try:
            if self.document.get_object(object_id).locked:
                raise ValueError("Unlock the outline before detaching it")
            self.history.execute(DetachOutlineCommand(self.document, object_id))
        except Exception as exc:
            self.show_error(f"Could not detach image outline: {exc}")

    def assign_parts(self) -> None:
        """Review the selection without ever emitting machine commands."""
        from ..project.part_operations import make_part_operations_command
        from .vector_parts import VectorPartsDialog

        if self._closing or self._authoring_freeze_owner is not None:
            return
        selection = set(self.workspace.selected_object_ids())
        document = self.document
        revision = document.revision
        objects = [item for item in document.objects if item.id in selection]
        if not objects:
            self.show_notice("Select one image or the vector artwork to separate first.")
            return
        dialog = None
        try:
            for item in objects:
                if item.locked or is_stock_boundary(item):
                    raise ValueError("Select unlocked artwork without stock boundaries.")
                if not item.visible or not document.get_layer(item.layer_id).visible:
                    raise ValueError("Show the artwork and its layer first.")
                if item.metadata.get("image_outline", {}).get("linked"):
                    raise ValueError("Detach the linked outline in Objects before splitting it.")
            if len(objects) == 1 and objects[0].kind is ObjectKind.IMAGE:
                self.edit_image_for_engraving(objects[0].id, parts=True)
                return
            dialog = VectorPartsDialog(objects, self)
            if dialog.exec() != QtWidgets.QDialog.DialogCode.Accepted:
                return
            if (self._closing or self._authoring_freeze_owner is not None
                    or self.document is not document or document.revision != revision
                    or set(self.workspace.selected_object_ids()) != selection):
                raise ValueError("The project or selection changed. Review the parts again.")
            command = make_part_operations_command(document, dialog.assignments)
            self.history.execute(command)
            self.workspace.select_objects(list(command.result_ids))
            self.show_notice("Parts assigned. Review the new layers in Cuts. Output is off and power is 0%.")
        except Exception as exc:
            self.show_error(f"Could not assign parts: {exc}")
        finally:
            if dialog is not None:
                dialog.deleteLater()

    def edit_image_for_engraving(self, object_id: str, *, parts: bool = False) -> None:
        from ..project.image_edit import offset_outline
        from ..project.image_outline import AddOutlineCommand
        from .image_editor import ImageEditorDialog

        dialog = None
        try:
            source = self.document.get_object(object_id)
            if (self.workspace.selected_object_ids() != [object_id]
                    or source.kind is not ObjectKind.IMAGE or source.locked):
                raise ValueError("Select one unlocked image to edit")
            identity = self.workspace.raster_preview_identity_for_object(object_id)
            if identity is None:
                raise ValueError("The image needs a readable, verified canvas preview")
            asset = source.geometry["asset"]
            payload = read_raster_asset_payload(asset, expected_source_sha256=identity[1])
            if payload.identity.path != identity[0]:
                raise ValueError("The image source differs from its canvas preview")
            before = source.to_dict()
            document = self.document
            revision = document.revision
            editor = ImageEditorDialog
            if parts:
                from .bitmap_parts import BitmapPartsDialog

                editor = BitmapPartsDialog
            dialog = editor(payload, source.geometry, source.transform.width_mm, source.transform.height_mm, self)
            if dialog.exec() != QtWidgets.QDialog.DialogCode.Accepted:
                return
            current = read_raster_asset_payload(asset, expected_source_sha256=payload.identity.sha256)
            if (current.identity.path != payload.identity.path
                    or self.document is not document or document.revision != revision
                    or self.document.get_object(object_id).to_dict() != before
                    or self.workspace.selected_object_ids() != [object_id]
                    or getattr(self, "_closing", False)
                    or getattr(self, "_authoring_freeze_owner", None) is not None):
                raise ValueError("The image changed during review; reopen the image editor")
            geometry = dict(source.geometry)
            geometry["image_edit"] = dialog.settings
            commands = []
            hide_source = parts and dialog.hide_source
            if hide_source:
                commands.append(UpdateObjectPropertiesCommand(document, object_id, {"visible": False}))
            elif geometry != source.geometry:
                commands.append(UpdateObjectShapeCommand(
                    self.document, object_id, source.transform, geometry,
                    description="Edit image for engraving",
                ))
            outline_command = None
            if parts:
                if dialog.vector_outline is None or not commands:
                    raise ValueError("Choose at least one mark to convert to Vector.")
                if not hide_source and document.get_layer(source.layer_id).mode != LayerMode.RASTER:
                    raise ValueError("Assign the image to a Raster layer before splitting it.")
                outline_command = AddOutlineCommand(
                    document, object_id, dialog.vector_outline, include_holes=not dialog.outside_only.isChecked()
                )
            elif dialog.create_vector:
                outline = offset_outline(
                    dialog.vector_outline, source.transform.width_mm, source.transform.height_mm,
                    dialog.offset_mm, include_holes=dialog.include_holes,
                )
                outline_command = AddOutlineCommand(
                    self.document, object_id, outline, linked=dialog.link_vector,
                    offset_mm=dialog.offset_mm, include_holes=dialog.include_holes,
                )
            if outline_command is not None:
                commands.append(outline_command)
            if not commands:
                return

            def redo() -> None:
                completed = []
                try:
                    for command in commands:
                        command.redo()
                        completed.append(command)
                except Exception:
                    for command in reversed(completed):
                        command.undo()
                    raise

            def undo() -> None:
                for command in reversed(commands):
                    command.undo()

            description = "Assign Raster and Vector parts" if parts else "Edit image for engraving"
            self.history.execute(FunctionalCommand(description, redo, undo))
            if outline_command is None:
                self.workspace.select_objects([object_id])
            else:
                self.workspace.select_objects([outline_command.item.id])
                self.inspector_tabs.select_panel("layers")
                self.show_notice("Outline selected in Cuts. Output is off and power is 0%.")
        except Exception as exc:
            self.show_error(f"Could not apply image edits: {exc}")
        finally:
            if dialog is not None:
                # History commands retain copied model data, not this parented
                # dialog's decoded images, draft history, and graphics scene.
                dialog.deleteLater()

    def clean_image_background(self, object_id: str) -> None:
        from .background_cleanup import BackgroundCleanupDialog

        try:
            source = self.document.get_object(object_id)
            if (self.workspace.selected_object_ids() != [object_id]
                    or source.kind is not ObjectKind.IMAGE or source.locked):
                raise ValueError("Select one unlocked image to clean its background")
            identity = self.workspace.raster_preview_identity_for_object(object_id)
            if identity is None:
                raise ValueError("The image needs a readable, verified canvas preview")
            asset = source.geometry["asset"]
            payload = read_raster_asset_payload(asset, expected_source_sha256=identity[1])
            if payload.identity.path != identity[0]:
                raise ValueError("The image source differs from its canvas preview")
            before = source.to_dict()
            dialog = BackgroundCleanupDialog(payload, source.geometry, self)
            if dialog.exec() != QtWidgets.QDialog.DialogCode.Accepted:
                return
            read_raster_asset_payload(asset, expected_source_sha256=payload.identity.sha256)
            if self.document.get_object(object_id).to_dict() != before:
                raise ValueError("The image changed during review; reopen background cleanup")
            geometry = dict(source.geometry)
            geometry["background_cleanup"] = dialog.settings
            if geometry == source.geometry:
                return
            self.history.execute(UpdateObjectShapeCommand(
                self.document, object_id, source.transform, geometry,
                description="Clean image background",
            ))
            self.workspace.select_objects([object_id])
        except Exception as exc:
            self.show_error(f"Could not apply background cleanup: {exc}")

    def vectorize_raster_image(self, object_id: str) -> None:
        """Open the offline raster-to-vector review for one selected image."""

        selected = self.workspace.selected_object_ids()
        if selected != [object_id]:
            self.show_error("Select exactly one raster image to trace to vectors")
            return
        try:
            source = self.document.get_object(object_id)
        except KeyError:
            self.show_error("The selected raster image no longer exists")
            return
        if source.kind is not ObjectKind.IMAGE:
            self.show_error("Select exactly one raster image to trace to vectors")
            return

        asset = str(source.geometry.get("asset", "")).strip()
        if not asset:
            self.show_error("The selected raster image has no source asset")
            return
        preview_identity = self.workspace.raster_preview_identity_for_object(
            object_id
        )
        if preview_identity is None:
            self.show_error(
                "The selected raster source is missing, unreadable, or has no "
                "identity-verified canvas preview"
            )
            return
        preview_path, preview_sha256 = preview_identity
        try:
            payload = read_raster_asset_payload(
                asset,
                expected_source_sha256=preview_sha256,
            )
        except Exception as exc:
            self.show_error(
                "Could not open Raster Vectorization because the exact source no "
                f"longer matches its canvas preview: {exc}"
            )
            return
        if payload.identity.path != preview_path:
            self.show_error(
                "The raster canvas preview and selected image refer to different "
                "source assets"
            )
            return

        dialog = RasterVectorizationDialog(
            payload,
            source.transform.width_mm,
            source.transform.height_mm,
            self,
        )
        if dialog.exec() != QtWidgets.QDialog.DialogCode.Accepted:
            return
        result = dialog.vectorization_result
        options = dialog.accepted_options
        if result is None or options is None:
            self.show_error("Raster Vectorization closed without a current result")
            return

        # The dialog works only from the immutable bounded payload. Re-read the
        # source through the same strict path immediately before the history
        # operation so replacement on disk cannot be committed under stale review.
        try:
            current = read_raster_asset_payload(
                asset,
                expected_source_sha256=payload.identity.sha256,
            )
        except Exception as exc:
            self.show_error(
                "Could not create vectors because the raster source changed while "
                f"the dialog was open: {exc}"
            )
            return
        if current.identity.sha256 != result.source_sha256:
            self.show_error(
                "Could not create vectors because the reviewed raster identity is stale"
            )
            return
        try:
            self._commit_raster_vectorization(
                source,
                result,
                options,
                source_handling=dialog.source_handling,
                hide_source_after=dialog.hide_source_after,
            )
        except Exception as exc:
            self.show_error(f"Could not create raster vectors: {exc}")

    @staticmethod
    def _raster_vector_layer_is_appropriate(layer: OperationLayer) -> bool:
        return (
            layer.mode is LayerMode.LINE
            and layer.power_percent == 0.0
            and not layer.output_enabled
            and layer.visible
        )

    def _commit_raster_vectorization(
        self,
        source: SceneObject,
        result: RasterVectorizationResult,
        options: RasterVectorizationOptions,
        *,
        source_handling: str,
        hide_source_after: bool,
    ) -> SceneObject:
        """Commit the safe layer, source choice, and compound PATH atomically."""

        if source.kind is not ObjectKind.IMAGE:
            raise ValueError("Raster vectorization source must be an image object")
        if self.document.get_object(source.id) is not source:
            raise ValueError("Raster vectorization source is no longer current")
        handling = str(source_handling).strip().casefold()
        if handling not in {"replace", "keep"}:
            raise ValueError("Raster source handling must be replace or keep")
        if not isinstance(result, RasterVectorizationResult):
            raise TypeError("result must be a RasterVectorizationResult")
        if not isinstance(options, RasterVectorizationOptions):
            raise TypeError("options must be RasterVectorizationOptions")

        previous_active_layer_id = self.active_layer_id
        active_layer = self.document.get_layer(previous_active_layer_id)
        layer_command: AddLayerCommand | None = None
        if E3MainWindow._raster_vector_layer_is_appropriate(active_layer):
            output_layer = active_layer
        else:
            output_layer = OperationLayer(
                name=f"{source.name} trace",
                color=self.document.next_layer_color(),
                mode=LayerMode.LINE,
                power_percent=0.0,
                output_enabled=False,
                visible=True,
                priority=self.document.next_layer_priority(),
            )
            layer_command = AddLayerCommand(
                self.document,
                output_layer,
                index=len(self.document.layers),
                description="Add raster trace layer",
            )

        metadata = result.metadata()
        metadata.update(
            {
                "source_name": source.name,
                "source_asset": str(source.geometry.get("asset", "")),
                "raster_vectorization_detection_mode": options.detection_mode.value,
                "raster_vectorization_manual_threshold": options.threshold,
                "raster_vectorization_invert": options.invert,
                "raster_vectorization_alpha_cutoff": options.alpha_cutoff,
                "raster_vectorization_minimum_feature_area_mm2": (
                    options.minimum_feature_area_mm2
                ),
                "raster_vectorization_smoothing_mm": options.smoothing_mm,
                "raster_vectorization_simplification_tolerance_mm": (
                    options.simplification_tolerance_mm
                ),
                "raster_vectorization_contour_output": options.contour_output.value,
                "raster_vectorization_source_handling": handling,
            }
        )
        vector = SceneObject.native_path(
            output_layer.id,
            result.project_path_geometry(),
            name=f"{source.name} trace",
            transform=source.transform.copy(),
        )
        vector.metadata.update(metadata)

        if handling == "replace":
            object_command: AddObjectCommand | ReplaceObjectsCommand = (
                ReplaceObjectsCommand(
                    self.document,
                    [source.id],
                    [vector],
                    description="Replace raster with vectors",
                )
            )
            visibility_command = None
        else:
            object_command = AddObjectCommand(
                self.document,
                vector,
                description="Add raster vectors",
            )
            visibility_command = (
                UpdateObjectPropertiesCommand(
                    self.document,
                    source.id,
                    {"visible": False},
                    description="Hide raster source",
                )
                if hide_source_after and source.visible
                else None
            )

        def redo_vectorization() -> None:
            completed: list[Any] = []
            try:
                if layer_command is not None:
                    layer_command.redo()
                    completed.append(layer_command)
                object_command.redo()
                completed.append(object_command)
                if visibility_command is not None:
                    visibility_command.redo()
                    completed.append(visibility_command)
            except Exception:
                for command in reversed(completed):
                    command.undo()
                self.active_layer_id = previous_active_layer_id
                raise
            self.active_layer_id = output_layer.id

        def undo_vectorization() -> None:
            if visibility_command is not None:
                visibility_command.undo()
            object_command.undo()
            if layer_command is not None:
                layer_command.undo()
            self.active_layer_id = previous_active_layer_id

        self.history.execute(
            FunctionalCommand(
                "Vectorize raster image",
                redo_vectorization,
                undo_vectorization,
            )
        )
        self.workspace.select_objects([vector.id])
        self.show_notice(
            f"Created {len(result.contours)} contour"
            f"{'s' if len(result.contours) != 1 else ''} as one native path on "
            f"output-disabled 0% layer {output_layer.name}"
        )
        return vector

    def new_project(self) -> None:
        if not self._confirm_discard_changes():
            return
        document = self._new_document()
        self.document = document
        self.project_path = None
        E3MainWindow._reset_trace_detection_area(self)
        self.active_layer_id = self.document.active_layer_id
        self.history.clear()
        self.history.mark_clean()
        self._invalidate_generated_job()
        self._clear_trace_preview()
        self._clear_template_preview(show_message=False)
        self._refresh_document()
        if self._new_project_defaults_notice is not None:
            self.show_notice(self._new_project_defaults_notice)

    def open_project(self) -> None:
        if not self._confirm_discard_changes():
            return
        filename, _ = QtWidgets.QFileDialog.getOpenFileName(
            self,
            "Open E3 project",
            str(Path.home()),
            "E3 Laser Projects (*.e3laser)",
        )
        if not filename:
            return
        try:
            document = load_project(filename)
            if autosave_is_newer(document, filename):
                answer = QtWidgets.QMessageBox.question(
                    self,
                    "Recover autosave",
                    "A newer autosave exists for this project. Recover it?",
                    QtWidgets.QMessageBox.StandardButton.Yes
                    | QtWidgets.QMessageBox.StandardButton.No,
                    QtWidgets.QMessageBox.StandardButton.Yes,
                )
                if answer == QtWidgets.QMessageBox.StandardButton.Yes:
                    document = load_project(
                        autosave_path(document, project_path=filename)
                    )
        except Exception as exc:
            self.show_error(f"Could not open project: {exc}")
            return
        self.document = document
        self.project_path = Path(filename)
        E3MainWindow._reset_trace_detection_area(self)
        self.active_layer_id = self.document.active_layer_id
        self.history.clear()
        self.history.mark_clean()
        self._invalidate_generated_job()
        self._clear_trace_preview()
        self._clear_template_preview(show_message=False)
        self._refresh_document()

    def _can_save_sketch(self) -> bool:
        if not self.workspace.sketch_draft_active:
            return True
        self.show_notice("Finish the sketch or press Esc to cancel it, then save again.")
        self.workspace.setFocus()
        return False

    def save_project(self, save_as: bool = False) -> bool:
        if not self._can_save_sketch():
            return False
        self._commit_project_numeric_edit()
        destination = self.project_path
        if save_as or destination is None:
            filename, _ = QtWidgets.QFileDialog.getSaveFileName(
                self,
                "Save E3 project",
                str(destination or (Path.home() / f"{self.document.name}.e3laser")),
                "E3 Laser Projects (*.e3laser)",
            )
            if not filename:
                return False
            destination = Path(filename)
        try:
            self.project_path = save_project(self.document, destination)
        except Exception as exc:
            self.show_error(f"Could not save project: {exc}")
            return False
        clear_autosave(self.document, project_path=self.project_path)
        self.history.mark_clean()
        self.show_notice(f"Saved {self.project_path.name}")
        return True

    def _autosave(self) -> None:
        if self.history.is_clean or not self.document.objects:
            return
        try:
            save_autosave(self.document, project_path=self.project_path)
        except Exception as exc:
            self.statusBar().showMessage(f"Autosave failed: {exc}", 5000)

    def generate_toolpath(self) -> None:
        self._begin_job_generation()

    def _begin_job_generation(self) -> None:
        if self._job_preparation_owner is not None:
            self.show_notice("A job preparation is already in progress")
            return

        self._commit_project_numeric_edit()
        source_document = self.document
        revision = self.document.revision
        try:
            machine = copy.deepcopy(self.runtime.settings.machine)
            laser = copy.deepcopy(self.runtime.settings.laser)
            machine_work_area = machine.work_area
            work_area = self._work_area_signature(machine_work_area)
            air_assist_commands = resolve_air_assist_commands(
                machine.air_assist,
                protocol=machine.protocol,
            )
            coordinate_frame, coordinate_frame_signature = (
                self._capture_job_coordinate_authority()
            )
            coordinate_readiness = self._capture_job_coordinate_readiness()
            calibration_guidance = self._capture_job_calibration_guidance()
            guarded_output_polygon_mm = (
                laser.guarded_output_polygon_mm
                if coordinate_frame_signature is not None
                else None
            )
            start_position = (float(machine.photo_x), float(machine.photo_y))
            optimize_order = self.actions["optimize_paths"].isChecked()
            app_context = self.runtime.context
            surface_provider = getattr(app_context, "material_surface_signature", None)
            surface_signature = surface_provider() if callable(surface_provider) else None
            surface_metadata_provider = getattr(self.runtime.context, "material_surface_metadata", None)
            surface_metadata = (copy.deepcopy(surface_metadata_provider())
                                if callable(surface_metadata_provider) else None)
            placement_capture_signature = (self.controller.placement_capture_signature()
                                           if surface_signature is not None else None)
            identity = app_context.machine_identity
            active_calibration_profile_id = (
                app_context.calibration_profiles.current.key
            )
            preflight_context = JobPreflightContext(
                machine_work_area=machine_work_area,
                controller_power_max=laser.power_max,
                machine_max_work_feed_mm_min=machine.max_work_feed_mm_min,
                machine_max_travel_feed_mm_min=machine.max_travel_feed_mm_min,
                planned_travel_feed_mm_min=laser.travel_feed_mm_min,
                spot_offset_x_mm=laser.spot_offset_x_mm,
                spot_offset_y_mm=laser.spot_offset_y_mm,
                air_assist_commands=air_assist_commands,
                coordinate_frame=coordinate_frame,
                honeycomb_execution_signature=coordinate_frame_signature,
                guarded_output_polygon_mm=guarded_output_polygon_mm,
                machine_id=identity.machine_id,
                machine_profile_id=identity.machine_profile_id,
                expected_calibration_profile_id=(
                    identity.expected_calibration_profile_id
                ),
                active_calibration_profile_id=active_calibration_profile_id,
                bed_calibration_state=coordinate_readiness[0],
                bed_calibration_reasons=coordinate_readiness[1],
                bed_calibration_reason_codes=calibration_guidance[
                    "bed_reason_codes"
                ],
                honeycomb_support_state=coordinate_readiness[2],
                honeycomb_support_reasons=coordinate_readiness[3],
                honeycomb_support_reason_codes=calibration_guidance[
                    "support_reason_codes"
                ],
                camera_readiness_state=calibration_guidance["camera_state"],
                camera_readiness_reasons=calibration_guidance["camera_reasons"],
                camera_readiness_reason_codes=calibration_guidance[
                    "camera_reason_codes"
                ],
                lens_model_state=calibration_guidance["lens_state"],
                lens_model_reasons=calibration_guidance["lens_reasons"],
                lens_model_reason_codes=calibration_guidance[
                    "lens_reason_codes"
                ],
                physical_honeycomb_span_configured=calibration_guidance[
                    "physical_span_configured"
                ],
                execution_ready=bool(machine.allow_motion),
                execution_unready_reason=(
                    "Motion is blocked in the running machine configuration."
                    if not machine.allow_motion
                    else ""
                ),
            )
        except Exception as exc:
            self.show_error(f"Job preflight failed: {exc}")
            return
        timestamp = time.strftime("%Y%m%d-%H%M%S")
        filename = f"{source_document.name}-{timestamp}.gcode"

        self._invalidate_generated_job(cancel_preparation=False)
        self._job_request_id += 1
        request_id = self._job_request_id
        cancellation = threading.Event()
        self._job_worker_requests[request_id] = cancellation
        self._job_worker_phases[request_id] = "snapshot"
        self._job_cancel_reason = ""
        owner = ("worker", request_id)
        self._claim_job_preparation(owner, "Snapshotting project…")
        self._set_authoring_frozen(request_id, True)
        context = {
            "source_document": source_document,
            "revision": revision,
            "project_work_area": source_document.work_area,
            "coordinate_space": source_document.coordinate_space,
            "work_area": work_area,
            "machine_work_area": machine_work_area,
            "raster_travel_envelope": machine.raster_travel_envelope,
            "air_assist_commands": air_assist_commands,
            "coordinate_frame": coordinate_frame,
            "coordinate_frame_signature": coordinate_frame_signature,
            "material_surface_signature": surface_signature,
            "placement_capture_signature": placement_capture_signature,
            "guarded_output_polygon_mm": guarded_output_polygon_mm,
            "start_position": start_position,
            "optimize_order": optimize_order,
            "laser": laser,
            "filename": filename,
            "planning_cache": self._planning_cache,
            "preflight_context": preflight_context,
            "machine_id": identity.machine_id,
            "machine_profile_id": identity.machine_profile_id,
            "expected_calibration_profile_id": (
                identity.expected_calibration_profile_id
            ),
            "active_calibration_profile_id": active_calibration_profile_id,
            "allow_motion": bool(machine.allow_motion),
            "max_work_feed_mm_min": float(machine.max_work_feed_mm_min),
            "max_travel_feed_mm_min": float(machine.max_travel_feed_mm_min),
            "coordinate_readiness": coordinate_readiness,
            "calibration_guidance_signature": (
                self._calibration_guidance_signature(calibration_guidance)
            ),
        }

        if callable(surface_metadata_provider):
            context["material_surface_metadata"] = surface_metadata

        def snapshot_operation() -> ProjectDocument | None:
            if cancellation.is_set():
                return None
            snapshot = source_document.clone()
            if cancellation.is_set() or source_document.revision != revision:
                return None
            return snapshot

        self.controller.run_background(
            snapshot_operation,
            on_success=lambda snapshot, request_id=request_id, context=context: (
                self._job_snapshot_ready(request_id, context, snapshot)
            ),
            on_failure=lambda message, request_id=request_id: (
                self._job_worker_failed(request_id, "Project snapshot", message)
            ),
            cancel=cancellation.set,
            label="Snapshot project for job generation",
        )

    def _job_snapshot_ready(
        self,
        request_id: int,
        context: dict[str, Any],
        snapshot: ProjectDocument | None,
    ) -> None:
        if self._job_worker_phases.get(request_id) != "snapshot":
            return
        self._set_authoring_frozen(request_id, False)
        cancellation = self._job_worker_requests.get(request_id)
        owner = ("worker", request_id)
        if (
            cancellation is None
            or cancellation.is_set()
            or snapshot is None
            or request_id != self._job_request_id
            or self._job_preparation_owner != owner
            or not self._job_request_context_is_current(context)
        ):
            self._finish_stale_job_worker(request_id)
            return

        self._job_worker_phases[request_id] = "preflight"
        stage = "Checking project and machine readiness"
        self._update_job_preparation(owner, stage)

        def operation() -> JobPreflightReport | None:
            if cancellation.is_set():
                return None
            try:
                report = build_job_preflight_report(
                    snapshot,
                    context["preflight_context"],
                    cancel_check=cancellation.is_set,
                )
            except JobPreflightCancelled:
                return None
            return None if cancellation.is_set() else report

        self.controller.run_background(
            operation,
            on_success=lambda report, request_id=request_id, context=context, snapshot=snapshot: (
                self._job_preflight_ready(request_id, context, snapshot, report)
            ),
            on_failure=lambda message, request_id=request_id: (
                self._job_preflight_failed(request_id, message)
            ),
            cancel=cancellation.set,
            label=stage,
        )

    @QtCore.Slot(int, object, object, object)
    def _job_preflight_ready(
        self,
        request_id: int,
        context: dict[str, Any],
        snapshot: ProjectDocument,
        report: JobPreflightReport | None,
    ) -> None:
        if self._job_worker_phases.get(request_id) != "preflight":
            return
        cancellation = self._job_worker_requests.get(request_id)
        owner = ("worker", request_id)
        if (
            cancellation is None
            or cancellation.is_set()
            or report is None
            or request_id != self._job_request_id
            or self._job_preparation_owner != owner
            or not self._job_request_context_is_current(context)
        ):
            self._finish_stale_job_worker(request_id)
            return
        if report.has_blockers:
            self._finish_job_worker(request_id)
            self._release_job_preparation(owner)
            self.last_job_preflight_report = report
            self._show_blocked_job_preflight(report)
            return
        context["preflight_report"] = report
        self._start_exact_job_generation(request_id, context, snapshot)

    @QtCore.Slot(int, str)
    def _job_preflight_failed(self, request_id: int, message: str) -> None:
        if self._job_worker_phases.get(request_id) != "preflight":
            return
        self._job_worker_failed(request_id, "Job preflight", message)

    def _show_blocked_job_preflight(self, report: JobPreflightReport) -> None:
        previous = self._job_preflight_dialog
        if previous is not None:
            previous.close()
        dialog = JobPreflightDialog(report, self)
        dialog.setWindowModality(QtCore.Qt.WindowModality.NonModal)
        dialog.setAttribute(QtCore.Qt.WidgetAttribute.WA_DeleteOnClose, True)
        dialog.setWindowTitle("Job preflight blocked")
        dialog.cancel_button.setText("Close")
        dialog.navigationRequested.connect(
            lambda target, source=dialog: self._preflight_navigation_requested(
                source,
                target,
            )
        )
        dialog.destroyed.connect(
            lambda _object=None, target=dialog: (
                self._preflight_dialog_destroyed(target)
            )
        )
        self._job_preflight_dialog = dialog
        dialog.show()
        dialog.raise_()
        dialog.activateWindow()

    def _preflight_navigation_requested(
        self,
        dialog: JobPreflightDialog,
        target: str,
    ) -> None:
        """Dismiss one blocked report and route an allowlisted UI-only target."""

        if dialog is not self._job_preflight_dialog:
            return
        target_id = str(target).strip()
        finding = dialog.preflight_view.selected_finding()
        if target_id == "objects.image_layer":
            if (finding is None or finding.code != "object.unsupported_layer_mode"
                    or finding.navigation_target != target_id):
                return
            image_id = finding.context.get("object_id")
            if not any(obj.id == image_id and obj.kind is ObjectKind.IMAGE for obj in self.document.objects):
                return
            dialog.close()
            self.inspector_tabs.select_panel("objects")
            self.workspace.select_objects([image_id])
            self.object_panel.focus_layer_selector(image_id)
            return
        setup_tabs = {
            "machine_setup.camera": 0,
            "machine_setup.lens": 1,
            "machine_setup.bed_mapping": 2,
            "machine_setup.fine_registration": 3,
            "machine_setup.accuracy_validation": 4,
            "machine_setup.coordinate_audit": 5,
        }
        if target_id not in setup_tabs and target_id != "machine_manager":
            return

        dialog.close()
        if target_id == "machine_manager":
            finding_code = str(getattr(finding, "code", ""))
            if finding_code == "honeycomb.output_polygon_invalid":
                focus_target = "guarded_output_polygon"
            elif finding_code in {
                "work_area.machine_missing",
                "work_area.mismatch",
                "honeycomb.machine_work_area_missing",
                "coordinate_space.unsupported",
            }:
                focus_target = "work_area"
            else:
                focus_target = "honeycomb_span"
            QtCore.QTimer.singleShot(
                0,
                lambda: self.open_machine_manager(focus_target=focus_target),
            )
            return
        QtCore.QTimer.singleShot(
            0,
            lambda target_id=target_id: self.open_machine_setup(
                setup_tabs[target_id],
                navigation_target=target_id,
            ),
        )

    def _preflight_dialog_destroyed(self, dialog: JobPreflightDialog) -> None:
        if self._job_preflight_dialog is dialog:
            self._job_preflight_dialog = None
            if self.last_job is None:
                self.last_job_preflight_report = None

    def _start_exact_job_generation(
        self,
        request_id: int,
        context: dict[str, Any],
        snapshot: ProjectDocument,
    ) -> None:
        cancellation = self._job_worker_requests.get(request_id)
        owner = ("worker", request_id)
        if (
            cancellation is None
            or cancellation.is_set()
            or request_id != self._job_request_id
            or self._job_preparation_owner != owner
            or not self._job_request_context_is_current(context)
        ):
            self._finish_stale_job_worker(request_id)
            return
        self._job_worker_phases[request_id] = "planning"
        stage = "Generating exact toolpath"
        self._update_job_preparation(owner, stage)

        def operation() -> dict[str, Any] | None:
            if cancellation.is_set():
                return None
            laser = context["laser"]
            start_position = context["start_position"]
            try:
                job = generate_project_gcode(
                    snapshot,
                    laser,
                    optimize_order=bool(context["optimize_order"]),
                    start_position=start_position,
                    coordinate_frame=context["coordinate_frame"],
                    machine_work_area=context["machine_work_area"],
                    raster_travel_envelope=context.get("raster_travel_envelope"),
                    require_verified_raster_travel_limits=True,
                    guarded_output_polygon_mm=context["guarded_output_polygon_mm"],
                    planning_cache=context["planning_cache"],
                    material_surface_metadata=context.get("material_surface_metadata"),
                    air_assist_commands=context["air_assist_commands"],
                    cancel_check=cancellation.is_set,
                )
                app_context = self.runtime.context
                surface_provider = getattr(app_context, "material_surface_signature", None)
                if callable(surface_provider) and surface_provider() != context.get("material_surface_signature"):
                    raise ValueError("Material surface changed; regenerate the toolpath")
                capture_signature = context.get("placement_capture_signature")
                if capture_signature is not None and capture_signature != self.controller.placement_capture_signature():
                    raise ValueError("Placement photograph changed; review and generate the toolpath again")
                job.placement_capture_signature = capture_signature
                bind_surface = getattr(app_context, "bind_material_surface_program", None)
                if "material_surface_metadata" not in context and callable(bind_surface):
                    bound_text = bind_surface(job.text)
                    if bound_text != job.text:
                        job.text = bound_text
                        job.plan = None
                plan = job.plan
                if plan is None:
                    plan = build_job_plan(
                        job.text,
                        power_max=laser.power_max,
                        default_feed_mm_min=laser.travel_feed_mm_min,
                        start_position=start_position,
                        acceleration_mm_s2=laser.preview_acceleration_mm_s2,
                        command_delay_ms=laser.preview_command_delay_ms,
                        air_assist_commands=context["air_assist_commands"],
                        cancel_check=cancellation.is_set,
                    )
                    job.plan = plan
                if cancellation.is_set():
                    return None
                prepared = prepare_job_preview(
                    plan,
                    cancel_check=cancellation.is_set,
                )
            except (
                JobPlanCancelled,
                JobPreviewPreparationCancelled,
                ToolpathGenerationCancelled,
            ):
                return None
            powered = plan.powered
            if cancellation.is_set():
                return None
            verify_project_job_assets(job)
            return {
                "job": job,
                "prepared": prepared,
                "filename": context["filename"],
                "powered": powered,
                "revision": context["revision"],
                "work_area": context["work_area"],
                "coordinate_frame_signature": context[
                    "coordinate_frame_signature"
                ],
                "preflight_report": context["preflight_report"],
                "request_context": context,
            }

        self.controller.run_background(
            operation,
            on_success=lambda payload, request_id=request_id: (
                self._job_generation_ready(request_id, payload)
            ),
            on_failure=lambda message, request_id=request_id: (
                self._job_generation_failed(request_id, message)
            ),
            cancel=cancellation.set,
            label=stage,
        )

    @QtCore.Slot(int, object)
    def _job_generation_ready(
        self,
        request_id: int,
        payload: dict[str, Any] | None,
    ) -> None:
        if self._job_worker_phases.get(request_id) != "planning":
            return
        cancellation = self._job_worker_requests.get(request_id)
        self._finish_job_worker(request_id)
        owner = ("worker", request_id)
        try:
            current_frame_signature = self._project_execution_signature()
        except Exception:
            current_frame_signature = object()
        authority_current = False
        request_context_current = True
        if payload is not None:
            authority_current = self._prepared_output_authority_is_current(
                payload["job"]
            )
            request_context = payload.get("request_context")
            if request_context is not None:
                request_context_current = self._job_request_context_is_current(
                    request_context
                )
            start_here_context = payload.get("start_here_request_context")
            if start_here_context is not None:
                request_context_current = (
                    request_context_current
                    and self._start_here_request_context_is_current(
                        start_here_context
                    )
                )
        if (
            payload is None
            or cancellation is None
            or cancellation.is_set()
            or request_id != self._job_request_id
            or self._job_preparation_owner != owner
            or int(payload["revision"]) != self.document.revision
            or payload.get("coordinate_frame_signature")
            != current_frame_signature
            or not authority_current
            or not request_context_current
        ):
            if self._job_preparation_owner == owner:
                self._release_job_preparation(owner)
                self.show_notice(
                    self._job_cancel_reason
                    or "Project changed; discarded the stale generated result"
                )
            return
        if not self._prepared_raster_preview_matches(payload["job"], owner):
            return
        self._install_generated_job(request_id, payload)

    @QtCore.Slot(int, bool, str)
    def _job_generation_failed(
        self,
        request_id: int,
        message: str,
    ) -> None:
        if self._job_worker_phases.get(request_id) != "planning":
            return
        if request_id != self._job_request_id:
            self._finish_stale_job_worker(request_id)
            return
        self._finish_job_worker(request_id)
        owner = ("worker", request_id)
        if self._job_preparation_owner != owner:
            return
        self._release_job_preparation(owner)
        self.show_error(f"Toolpath generation failed: {message}")

    def _job_worker_failed(self, request_id: int, label: str, message: str) -> None:
        if request_id not in self._job_worker_requests:
            return
        if request_id != self._job_request_id:
            self._finish_stale_job_worker(request_id)
            return
        self._set_authoring_frozen(request_id, False)
        self._finish_job_worker(request_id)
        owner = ("worker", request_id)
        if self._job_preparation_owner != owner:
            return
        self._release_job_preparation(owner)
        self._invalidate_generated_job(cancel_preparation=False)
        self.show_error(f"{label} failed: {message}")

    def _finish_job_worker(self, request_id: int) -> None:
        self._job_worker_requests.pop(request_id, None)
        self._job_worker_phases.pop(request_id, None)

    def _finish_stale_job_worker(self, request_id: int) -> None:
        self._set_authoring_frozen(request_id, False)
        self._finish_job_worker(request_id)
        owner = ("worker", request_id)
        if self._job_preparation_owner == owner:
            self._release_job_preparation(owner)
            self.show_notice(self._job_cancel_reason or "Job preparation cancelled")

    def _install_generated_job(
        self,
        request_id: int,
        payload: dict[str, Any],
    ) -> None:
        job = payload["job"]
        prepared_space = getattr(job, "coordinate_space", CoordinateSpace.MACHINE)
        prepared_signature = payload.get("coordinate_frame_signature")
        if prepared_space is CoordinateSpace.HONEYCOMB_LOCAL:
            if prepared_signature is None:
                raise ValueError(
                    "A honeycomb-local prepared job is missing its execution binding"
                )
            frame_signature = getattr(job, "coordinate_frame_signature", None)
            if tuple(prepared_signature[:3]) != tuple(frame_signature or ()):
                raise ValueError(
                    "Prepared honeycomb job and execution binding disagree"
                )
        elif prepared_signature is not None:
            raise ValueError(
                "A machine-coordinate prepared job cannot carry a honeycomb binding"
            )
        if not self._prepared_output_authority_is_current(job):
            raise ValueError(
                "Prepared job and configured laser-output authority disagree"
            )
        job.execution_signature = prepared_signature
        self.last_job = job
        self.last_job_name = str(payload["filename"])
        self.last_job_powered = bool(payload["powered"])
        self.last_job_revision = int(payload["revision"])
        self.last_job_work_area = tuple(payload["work_area"])
        self.last_job_coordinate_frame = prepared_signature
        self.last_job_preview_data = payload["prepared"]
        self.last_job_preflight_report = payload.get("preflight_report")
        if payload.get("summary"):
            summary = str(payload["summary"])
        else:
            summary = (
                f"{job.path_count} paths · {job.cut_length_mm:.1f} mm cut · "
                f"{job.travel_length_mm:.1f} mm travel · "
                f"estimated {job.estimated_seconds:.1f} s"
                + self._laser_spot_offset_summary()
            )
        self._set_prepared_job_status(summary)
        if payload.get("notice"):
            self.show_notice(str(payload["notice"]))
        else:
            self.show_notice("Generated and validated exact in-memory job")
        self._start_job_render(request_id, open_preview=True)

    def _start_job_render(self, request_id: int, *, open_preview: bool) -> None:
        if (
            self.last_job is None
            or self.last_job.plan is None
            or self.last_job_preview_data is None
        ):
            owner = self._job_preparation_owner
            if owner is not None:
                self._release_job_preparation(owner)
            self._invalidate_generated_job(cancel_preparation=False)
            self.show_error("The generated job has no exact preview plan")
            return
        self._cancel_job_render()
        self._job_render_request_id = request_id
        owner = ("render", request_id)
        self._job_render_pending = {"workspace"}
        if open_preview:
            self._job_render_pending.add("dialog")
        self._job_render_progress = {
            stage: 0.0 for stage in self._job_render_pending
        }
        self._claim_job_preparation(owner, "Building exact previews")
        self.actions["export_gcode"].setEnabled(False)

        try:
            plan = self.last_job.plan
            preview_kwargs = {
                "on_progress": lambda completed, total, request_id=request_id: (
                    self._job_render_progressed(
                        request_id,
                        "workspace",
                        completed,
                        total,
                    )
                ),
                "on_finished": lambda completed, request_id=request_id: (
                    self._job_render_stage_finished(request_id, "workspace")
                    if completed
                    else None
                ),
                "on_failed": lambda message, request_id=request_id: (
                    self._job_render_failed(
                        request_id,
                        f"Workspace preview failed: {message}",
                    )
                ),
            }
            coordinate_frame = self._job_preview_coordinate_frame()
            if coordinate_frame is not None:
                preview_kwargs["coordinate_frame"] = coordinate_frame
            self.workspace.start_toolpath_preview(
                plan,
                **preview_kwargs,
            )
        except Exception as exc:
            self._job_render_failed(
                request_id,
                f"Exact job preview startup failed: {exc}",
            )
            return
        if open_preview and request_id == self._job_render_request_id:
            self._open_job_preview_dialog(request_id, deferred=True)

    def _open_job_preview_dialog(
        self,
        request_id: int,
        *,
        deferred: bool,
    ) -> None:
        if (
            self.last_job is None
            or self.last_job.plan is None
            or self.last_job_preview_data is None
        ):
            self._job_render_failed(
                request_id,
                "Exact job Preview lost its prepared plan before construction",
            )
            return
        if not self._prepared_frame_is_current():
            self._job_render_failed(
                request_id,
                "Exact job Preview authority changed before construction; regenerate",
            )
            return
        previous = self._job_preview_dialog
        if previous is not None:
            previous.close()
        area = self.document.work_area
        try:
            coordinate_frame = self._job_preview_coordinate_frame()
            dialog = JobPreviewDialog(
                self.last_job.plan,
                (area.x_min, area.x_max, area.y_min, area.y_max),
                self.last_job_name or self.document.name,
                self,
                prepared=self.last_job_preview_data,
                defer_render=deferred,
                max_work_feed_mm_min=(
                    self.runtime.settings.machine.max_work_feed_mm_min
                ),
                max_travel_feed_mm_min=(
                    self.runtime.settings.machine.max_travel_feed_mm_min
                ),
                coordinate_frame=coordinate_frame,
                engraving_surface_mm=getattr(self.last_job, "engraving_surface_mm", None),
                preflight_report=self.last_job_preflight_report,
            )
        except Exception as exc:
            self._job_render_failed(
                request_id,
                f"Exact job Preview failed: {exc}",
            )
            return
        dialog.setAttribute(QtCore.Qt.WidgetAttribute.WA_DeleteOnClose, True)
        dialog.destroyed.connect(
            lambda _object=None, target=dialog, request_id=request_id: (
                self._preview_dialog_destroyed(target, request_id)
            )
        )
        dialog.startHereRequested.connect(self._prepare_start_here)
        dialog.runRequested.connect(
            lambda target=dialog: self._run_from_job_preview(target)
        )
        self._sync_job_preview_machine_gate(dialog)
        if deferred:
            dialog.renderProgress.connect(
                lambda completed, total, request_id=request_id: (
                    self._job_render_progressed(
                        request_id,
                        "dialog",
                        completed,
                        total,
                    )
                )
            )
            dialog.renderFinished.connect(
                lambda request_id=request_id: self._job_render_stage_finished(
                    request_id,
                    "dialog",
                )
            )
            dialog.renderCancelled.connect(
                lambda request_id=request_id: self._job_render_cancelled(
                    request_id
                )
            )
            dialog.renderFailed.connect(
                lambda message, request_id=request_id: self._job_render_failed(
                    request_id,
                    f"Exact job Preview failed: {message}",
                )
            )
        self._job_preview_dialog = dialog
        dialog.show()
        dialog.raise_()
        dialog.activateWindow()

    def _job_render_progressed(
        self,
        request_id: int,
        stage: str,
        completed: int,
        total: int,
    ) -> None:
        owner = ("render", request_id)
        if (
            request_id != self._job_render_request_id
            or self._job_preparation_owner != owner
        ):
            return
        self._job_render_progress[stage] = max(
            0.0,
            min(1.0, float(completed) / max(1, int(total))),
        )
        overall = sum(self._job_render_progress.values()) / max(
            1,
            len(self._job_render_progress),
        )
        self._update_job_preparation(
            owner,
            f"Building exact previews · {overall * 100:.0f}%",
            completed=int(round(overall * 1000)),
            total=1000,
        )

    def _job_render_stage_finished(self, request_id: int, stage: str) -> None:
        owner = ("render", request_id)
        if (
            request_id != self._job_render_request_id
            or self._job_preparation_owner != owner
        ):
            return
        self._job_render_pending.discard(stage)
        self._job_render_progress[stage] = 1.0
        if self._job_render_pending:
            self._job_render_progressed(request_id, stage, 1, 1)
            return
        self._job_render_request_id = None
        self._job_render_progress = {}
        self._release_job_preparation(owner)
        self.actions["export_gcode"].setEnabled(self.last_job is not None)
        self.show_notice("Exact job and previews are ready for review")

    def _cancel_job_render(self) -> None:
        request_id = self._job_render_request_id
        owner = None if request_id is None else ("render", request_id)
        self._job_render_request_id = None
        self._job_render_pending.clear()
        self._job_render_progress.clear()
        if hasattr(self, "workspace"):
            self.workspace.clear_toolpath_preview()
        dialog = getattr(self, "_job_preview_dialog", None)
        if dialog is not None:
            self._job_preview_dialog = None
            dialog.close()
        if owner is not None:
            self._release_job_preparation(owner)

    def _job_render_cancelled(self, request_id: int) -> None:
        if request_id != self._job_render_request_id:
            return
        self._job_request_id += 1
        self._cancel_job_render()
        self._invalidate_generated_job(cancel_preparation=False)
        self.show_notice(
            "Preview closed before preparation finished; regenerate before run or export"
        )

    def _job_render_failed(self, request_id: int, message: str) -> None:
        if request_id != self._job_render_request_id:
            return
        self._job_request_id += 1
        self._cancel_job_render()
        self._invalidate_generated_job(cancel_preparation=False)
        self.show_error(message)

    def _cancel_job_preparation(self, reason: str) -> None:
        owner = self._job_preparation_owner
        if owner is None:
            return
        self._job_request_id += 1
        self._job_cancel_reason = str(reason)
        if owner[0] == "worker":
            cancellation = self._job_worker_requests.get(owner[1])
            if cancellation is not None:
                cancellation.set()
            self._update_job_preparation(owner, "Cancelling job preparation…")
        else:
            self._cancel_job_render()
            self._invalidate_generated_job(cancel_preparation=False)

    def _software_stop_started(self) -> None:
        self._pending_calibration_capture = None
        if self._job_preparation_owner is None:
            return
        self._cancel_job_preparation(
            "Software Stop cancelled the unfinished job preparation"
        )
        self.show_notice("Software Stop cancelled the unfinished job preparation")

    def _planned_job_start_position(self) -> tuple[float, float]:
        machine = self.runtime.settings.machine
        return float(machine.photo_x), float(machine.photo_y)

    def _capture_job_coordinate_authority(
        self,
    ) -> tuple[Any | None, tuple[Any, ...] | None]:
        """Capture current coordinate authority without rejecting missing setup."""

        coordinate_space = getattr(
            self.document,
            "coordinate_space",
            CoordinateSpace.MACHINE,
        )
        if coordinate_space is CoordinateSpace.MACHINE:
            return None, None
        support = self.runtime.context._current_honeycomb_support()
        coordinate_frame = (
            support.coordinate_frame
            if support is not None and support.is_execution_verifiable
            else None
        )
        signature = self.runtime.context.honeycomb_execution_signature()
        return (
            coordinate_frame,
            None if signature is None else tuple(signature),
        )

    def _capture_job_coordinate_readiness(
        self,
    ) -> tuple[str | None, tuple[str, ...], str | None, tuple[str, ...]]:
        """Capture read-only calibration/support readiness for local projects."""

        if self.document.coordinate_space is CoordinateSpace.MACHINE:
            return None, (), None, ()
        app_context = self.runtime.context
        bed = app_context.bed_calibration_validity()
        support = app_context.honeycomb_support_status()

        def status(value: Any) -> tuple[str, tuple[str, ...]]:
            state = str(value.get("state") or "UNKNOWN").strip().upper()
            reasons = tuple(
                message
                for item in value.get("reasons", ())
                if (message := str(item).strip())
            )
            return state, reasons

        bed_state, bed_reasons = status(bed)
        support_state, support_reasons = status(support)
        return bed_state, bed_reasons, support_state, support_reasons

    def _capture_job_calibration_guidance(self) -> dict[str, Any]:
        """Capture detached recovery facts without changing execution authority."""

        empty: dict[str, Any] = {
            "bed_reason_codes": (),
            "support_reason_codes": (),
            "camera_state": None,
            "camera_reasons": (),
            "camera_reason_codes": (),
            "lens_state": None,
            "lens_reasons": (),
            "lens_reason_codes": (),
            "physical_span_configured": None,
        }
        if self.document.coordinate_space is CoordinateSpace.MACHINE:
            return empty

        app_context = self.runtime.context
        bed = app_context.bed_calibration_validity()
        support = app_context.honeycomb_support_status()
        camera = app_context.camera_calibration_readiness()

        def values(value: Any, key: str) -> tuple[str, ...]:
            return tuple(
                text
                for item in value.get(key, ())
                if (text := str(item).strip())
            )

        model = app_context.lens.model
        if model is None:
            lens_state = "MISSING"
            lens_reasons = ("No accepted lens model is active.",)
            lens_reason_codes = ("lens.model_missing",)
        else:
            gate = str(model.quality.get("gate") or "").strip().casefold()
            if gate in {"pass", "warning"}:
                lens_state = "QUALIFIED"
                lens_reasons = ()
                lens_reason_codes = ()
            else:
                lens_state = "UNQUALIFIED"
                lens_reasons = (
                    "The active lens model does not have accepted pose-diversity "
                    "and coverage diagnostics.",
                )
                lens_reason_codes = ("lens.model_unqualified",)

        return {
            "bed_reason_codes": values(bed, "reason_codes"),
            "support_reason_codes": values(support, "reason_codes"),
            "camera_state": str(camera.get("state") or "UNKNOWN").strip().upper(),
            "camera_reasons": values(camera, "reasons"),
            "camera_reason_codes": values(camera, "reason_codes"),
            "lens_state": lens_state,
            "lens_reasons": lens_reasons,
            "lens_reason_codes": lens_reason_codes,
            "physical_span_configured": (
                self.runtime.settings.machine.honeycomb_span_mm is not None
            ),
        }

    @staticmethod
    def _calibration_guidance_signature(
        guidance: dict[str, Any],
    ) -> tuple[Any, ...]:
        """Return only stable state/code facts; diagnostic prose may contain ages."""

        return (
            guidance["bed_reason_codes"],
            guidance["support_reason_codes"],
            guidance["camera_state"],
            guidance["camera_reason_codes"],
            guidance["lens_state"],
            guidance["lens_reason_codes"],
            guidance["physical_span_configured"],
        )

    def _job_request_context_is_current(self, context: dict[str, Any]) -> bool:
        """Reject detached preflight/planning inputs after any authority change."""

        try:
            if (
                context["source_document"] is not self.document
                or int(context["revision"]) != self.document.revision
                or context["project_work_area"] != self.document.work_area
                or context["coordinate_space"] is not self.document.coordinate_space
            ):
                return False
            machine = self.runtime.settings.machine
            if self._work_area_signature(machine.work_area) != tuple(
                context["work_area"]
            ):
                return False
            if (float(machine.photo_x), float(machine.photo_y)) != tuple(
                context["start_position"]
            ):
                return False
            if bool(machine.allow_motion) != bool(context["allow_motion"]):
                return False
            if resolve_air_assist_commands(
                machine.air_assist,
                protocol=machine.protocol,
            ) != context["air_assist_commands"]:
                return False
            if (
                float(machine.max_work_feed_mm_min)
                != float(context["max_work_feed_mm_min"])
                or float(machine.max_travel_feed_mm_min)
                != float(context["max_travel_feed_mm_min"])
                or self._capture_job_coordinate_readiness()
                != context["coordinate_readiness"]
                or self._calibration_guidance_signature(
                    self._capture_job_calibration_guidance()
                )
                != context["calibration_guidance_signature"]
            ):
                return False
            if self.runtime.settings.machine.raster_travel_envelope != context.get("raster_travel_envelope"):
                return False
            if self.runtime.settings.laser != context["laser"]:
                return False
            if self.actions["optimize_paths"].isChecked() != bool(
                context["optimize_order"]
            ):
                return False
            coordinate_frame, signature = self._capture_job_coordinate_authority()
            if (
                coordinate_frame != context["coordinate_frame"]
                or signature != context["coordinate_frame_signature"]
            ):
                return False
            app_context = self.runtime.context
            surface_provider = getattr(app_context, "material_surface_signature", None)
            if callable(surface_provider) and surface_provider() != context.get("material_surface_signature"):
                return False
            if (context.get("placement_capture_signature") is not None
                    and context["placement_capture_signature"] != self.controller.placement_capture_signature()):
                return False
            identity = app_context.machine_identity
            return (
                identity.machine_id == context["machine_id"]
                and identity.machine_profile_id == context["machine_profile_id"]
                and identity.expected_calibration_profile_id
                == context["expected_calibration_profile_id"]
                and app_context.calibration_profiles.current.key
                == context["active_calibration_profile_id"]
            )
        except Exception:
            return False

    def _capture_start_here_request_context(
        self,
        plan: Any,
        source_job: ProjectJob,
    ) -> dict[str, Any]:
        """Snapshot the machine facts used to rebuild a Start Here program."""

        machine = self.runtime.settings.machine
        air_assist_commands = resolve_air_assist_commands(
            machine.air_assist,
            protocol=machine.protocol,
        )
        if air_assist_commands != getattr(plan, "air_assist_commands", None):
            raise ValueError(
                "The configured Air Assist mapping changed; regenerate the job "
                "before using Start Here"
            )
        laser = self.runtime.settings.laser
        spot_offset_mm = (
            float(laser.spot_offset_x_mm),
            float(laser.spot_offset_y_mm),
        )
        prepared_spot_offset_mm = tuple(
            float(value) for value in source_job.spot_offset_mm
        )
        if len(prepared_spot_offset_mm) != 2:
            raise ValueError("The prepared job has an invalid laser spot offset")
        if spot_offset_mm != prepared_spot_offset_mm:
            raise ValueError(
                "The configured laser spot offset changed; regenerate the job "
                "before using Start Here"
            )
        return {
            "air_assist_commands": air_assist_commands,
            "power_mode": str(laser.power_mode),
            "raster_travel_envelope": machine.raster_travel_envelope,
            "spot_offset_mm": spot_offset_mm,
            "start_position": tuple(self._planned_job_start_position()),
            "work_area": self._work_area_signature(machine.work_area),
            "placement_capture_signature": getattr(source_job, "placement_capture_signature", None),
        }

    def _start_here_request_context_is_current(
        self,
        context: dict[str, Any],
    ) -> bool:
        """Reject a completed Start Here rebuild after its machine facts change."""

        try:
            machine = self.runtime.settings.machine
            capture_signature = context.get("placement_capture_signature")
            if capture_signature is not None and capture_signature != self.controller.placement_capture_signature():
                return False
            return (
                resolve_air_assist_commands(
                    machine.air_assist,
                    protocol=machine.protocol,
                )
                == context["air_assist_commands"]
                and machine.raster_travel_envelope == context.get("raster_travel_envelope")
                and str(self.runtime.settings.laser.power_mode)
                == str(context["power_mode"])
                and (
                    float(self.runtime.settings.laser.spot_offset_x_mm),
                    float(self.runtime.settings.laser.spot_offset_y_mm),
                )
                == tuple(context["spot_offset_mm"])
                and tuple(self._planned_job_start_position())
                == tuple(context["start_position"])
                and self._work_area_signature(machine.work_area)
                == tuple(context["work_area"])
            )
        except Exception:
            return False

    @staticmethod
    def _work_area_signature(area: Any) -> tuple[float, float, float, float]:
        return (
            float(area.x_min),
            float(area.x_max),
            float(area.y_min),
            float(area.y_max),
        )

    def _project_coordinate_frame(self) -> Any | None:
        coordinate_space = getattr(
            self.document,
            "coordinate_space",
            CoordinateSpace.MACHINE,
        )
        if coordinate_space is CoordinateSpace.MACHINE:
            return None
        support = self.runtime.context._current_honeycomb_support()
        if support is None or not support.is_execution_verifiable:
            raise ValueError(
                "This project uses honeycomb-local coordinates, but no current "
                "automatic four-corner honeycomb reference is available. "
                "Re-detect the honeycomb."
            )
        expected = (support.support_width_mm, support.support_height_mm)
        actual = (self.document.work_area.width, self.document.work_area.height)
        if any(abs(left - right) > 1e-6 for left, right in zip(expected, actual, strict=True)):
            raise ValueError(
                "The project honeycomb dimensions do not match the current "
                f"reference ({actual[0]:g} × {actual[1]:g} mm project; "
                f"{expected[0]:g} × {expected[1]:g} mm detected)."
            )
        if abs(self.document.work_area.x_min) > 1e-6 or abs(self.document.work_area.y_min) > 1e-6:
            raise ValueError("Honeycomb-local projects must start at X0 Y0")
        return support.coordinate_frame

    def _job_preview_coordinate_frame(self) -> Any | None:
        """Map every machine-space plan into the active local canvas."""
        if self.document.coordinate_space is CoordinateSpace.HONEYCOMB_LOCAL:
            return self._project_coordinate_frame()
        return None

    def _project_execution_signature(self) -> tuple[Any, ...] | None:
        if getattr(
            self.document,
            "coordinate_space",
            CoordinateSpace.MACHINE,
        ) is CoordinateSpace.MACHINE:
            return None
        self._project_coordinate_frame()
        signature = self.runtime.context.honeycomb_execution_signature()
        if signature is None:
            raise ValueError(
                "The active honeycomb or camera-to-machine mapping is not current"
            )
        return tuple(signature)

    def _configured_guarded_output_polygon(
        self,
    ) -> tuple[tuple[float, float], ...] | None:
        polygon = getattr(
            getattr(getattr(self, "runtime", None), "settings", None),
            "laser",
            None,
        )
        polygon = getattr(polygon, "guarded_output_polygon_mm", None)
        if polygon is None:
            return None
        return E3MainWindow._canonical_guarded_output_polygon(
            polygon,
            label="laser.guarded_output_polygon_mm",
        )

    @staticmethod
    def _canonical_guarded_output_polygon(
        polygon: Any,
        *,
        label: str,
    ) -> tuple[tuple[float, float], ...]:
        normalized = normalize_convex_polygon(
            polygon,
            label=label,
        )
        start = min(range(len(normalized)), key=lambda index: normalized[index])
        return normalized[start:] + normalized[:start]

    def _prepared_output_authority_is_current(self, job: ProjectJob) -> bool:
        coordinate_space = getattr(job, "coordinate_space", CoordinateSpace.MACHINE)
        prepared_polygon = getattr(job, "guarded_output_polygon_mm", None)
        if coordinate_space is CoordinateSpace.MACHINE:
            return prepared_polygon is None
        if coordinate_space is not CoordinateSpace.HONEYCOMB_LOCAL:
            return False
        try:
            if prepared_polygon is not None:
                prepared_polygon = E3MainWindow._canonical_guarded_output_polygon(
                    prepared_polygon,
                    label="prepared guarded output polygon",
                )
            return prepared_polygon == E3MainWindow._configured_guarded_output_polygon(
                self
            )
        except (TypeError, ValueError):
            return False

    def _prepared_frame_is_current(self) -> bool:
        job = self.last_job
        if job is None:
            return False
        try:
            validate_surface = getattr(getattr(self.runtime, "context", None), "validate_material_surface_program", None)
            if callable(validate_surface):
                validate_surface(job.text)
            capture_signature = getattr(job, "placement_capture_signature", None)
            if capture_signature is not None and capture_signature != self.controller.placement_capture_signature():
                return False
        except Exception:
            return False
        try:
            laser = self.runtime.settings.laser
            prepared_travel = getattr(job, "raster_travel_envelope", None)
            if prepared_travel is not None and prepared_travel != self.runtime.settings.machine.raster_travel_envelope:
                return False
            prepared_spot_offset_mm = tuple(
                float(value) for value in job.spot_offset_mm
            )
            if len(prepared_spot_offset_mm) != 2 or prepared_spot_offset_mm != (
                float(laser.spot_offset_x_mm),
                float(laser.spot_offset_y_mm),
            ):
                return False
            prepared_air_assist = getattr(job, "air_assist_commands", None)
            if prepared_air_assist is not None:
                machine = self.runtime.settings.machine
                if resolve_air_assist_commands(
                    machine.air_assist,
                    protocol=machine.protocol,
                ) != prepared_air_assist:
                    return False
        except (AttributeError, TypeError, ValueError):
            return False
        coordinate_space = getattr(job, "coordinate_space", CoordinateSpace.MACHINE)
        if coordinate_space is CoordinateSpace.MACHINE:
            return (
                self.last_job_coordinate_frame is None
                and E3MainWindow._prepared_output_authority_is_current(self, job)
            )
        if (
            coordinate_space is not CoordinateSpace.HONEYCOMB_LOCAL
            or self.last_job_coordinate_frame is None
            or getattr(job, "execution_signature", None)
            != self.last_job_coordinate_frame
        ):
            return False
        try:
            frame_signature = getattr(job, "coordinate_frame_signature", None)
            if tuple(self.last_job_coordinate_frame[:3]) != tuple(
                frame_signature or ()
            ):
                return False
            if not E3MainWindow._prepared_output_authority_is_current(self, job):
                return False
            return self.last_job_coordinate_frame == self._project_execution_signature()
        except Exception:
            return False

    def _require_project_machine_work_area_match(self) -> None:
        if getattr(
            self.document,
            "coordinate_space",
            CoordinateSpace.MACHINE,
        ) is CoordinateSpace.HONEYCOMB_LOCAL:
            self._project_coordinate_frame()
            return
        project = self._work_area_signature(self.document.work_area)
        machine = self._work_area_signature(self.runtime.settings.machine.work_area)
        if any(abs(left - right) > 1e-6 for left, right in zip(project, machine, strict=True)):
            raise ValueError(
                "Project work area does not match the configured machine work area. "
                f"Project X{project[0]:g}..{project[1]:g} "
                f"Y{project[2]:g}..{project[3]:g}; machine "
                f"X{machine[0]:g}..{machine[1]:g} Y{machine[2]:g}..{machine[3]:g}."
            )

    def _current_job_plan(self) -> Any | None:
        if self.last_job is None:
            return None
        plan = getattr(self.last_job, "plan", None)
        if plan is not None:
            return plan
        return build_job_plan(
            self.last_job.text,
            power_max=self.runtime.settings.laser.power_max,
            default_feed_mm_min=self.runtime.settings.laser.travel_feed_mm_min,
            start_position=self._planned_job_start_position(),
            air_assist_commands=getattr(
                self.last_job,
                "air_assist_commands",
                None,
            ),
        )

    def _set_prepared_job_status(self, summary: str) -> None:
        plan = self._current_job_plan()
        controller_power = 0.0 if plan is None else float(plan.maximum_power)
        power_percent = (
            0.0
            if plan is None
            else controller_power / max(1, plan.power_max) * 100.0
        )
        self.job_progress.set_prepared_job(
            summary,
            power_percent=power_percent,
            controller_power=controller_power,
        )
        self._update_status_bar_layout()

    def _verify_prepared_job_assets(self, action: str) -> bool:
        job = self.last_job
        if job is None:
            return False
        try:
            verify_project_job_assets(job)
        except ValueError as exc:
            self._invalidate_generated_job()
            self.show_error(
                f"Could not continue {action}: {exc} Regenerate the job and "
                "review its exact Preview again."
            )
            return False
        return True

    def _prepared_raster_preview_matches(
        self,
        job: ProjectJob,
        owner: tuple[str, int],
    ) -> bool:
        mismatches = self.workspace.raster_preview_mismatches(job.raster_assets)
        if not mismatches:
            return True
        refreshed = self.workspace.refresh_raster_previews(mismatches)
        self._job_request_id += 1
        self._release_job_preparation(owner)
        self._invalidate_generated_job(cancel_preparation=False)
        detail = ", ".join(Path(path).name for path in mismatches)
        if refreshed:
            self.show_error(
                "Raster source content changed after its canvas preview was "
                f"loaded ({detail}). The canvas has been refreshed; Generate "
                "again and review the replacement exact Preview."
            )
        else:
            self.show_error(
                "Raster source content no longer matches its canvas preview "
                f"and could not be refreshed ({detail}). Restore the source, "
                "then Generate again."
            )
        return False

    def show_job_preview(self) -> None:
        if self.last_job is None:
            self.show_error("Generate a project toolpath first")
            return
        if self.last_job_revision != self.document.revision:
            self._invalidate_generated_job()
            self.show_error("The project changed; regenerate before previewing")
            return
        if not self._prepared_frame_is_current():
            self._invalidate_generated_job()
            self.show_error(
                "The prepared coordinate, output-boundary, laser spot-offset, or "
                "Air Assist authority changed; regenerate before previewing"
            )
            return
        if not self._verify_prepared_job_assets("opening Preview"):
            return
        if self._job_preparation_busy:
            self.show_notice("The exact Preview is still being prepared")
            return
        plan = self.last_job.plan
        self._job_request_id += 1
        request_id = self._job_request_id
        if plan is not None and self.last_job_preview_data is not None:
            self._job_render_request_id = request_id
            self._job_render_pending = {"dialog"}
            self._job_render_progress = {"dialog": 0.0}
            self._claim_job_preparation(
                ("render", request_id),
                "Building exact Preview",
            )
            self._open_job_preview_dialog(request_id, deferred=True)
            return

        revision = self.document.revision
        text = self.last_job.text
        air_assist_commands = getattr(
            self.last_job,
            "air_assist_commands",
            None,
        )
        laser = self.runtime.settings.laser
        start_position = self._planned_job_start_position()
        cancellation = threading.Event()
        self._job_worker_requests[request_id] = cancellation
        self._job_worker_phases[request_id] = "preview"
        owner = ("worker", request_id)
        self._claim_job_preparation(owner, "Indexing exact Preview")

        def prepare() -> tuple[Any, PreparedJobPreview] | None:
            if cancellation.is_set():
                return None
            try:
                exact_plan = plan or build_job_plan(
                    text,
                    power_max=laser.power_max,
                    default_feed_mm_min=laser.travel_feed_mm_min,
                    start_position=start_position,
                    acceleration_mm_s2=laser.preview_acceleration_mm_s2,
                    command_delay_ms=laser.preview_command_delay_ms,
                    air_assist_commands=air_assist_commands,
                    cancel_check=cancellation.is_set,
                )
                prepared = prepare_job_preview(
                    exact_plan,
                    cancel_check=cancellation.is_set,
                )
            except (JobPlanCancelled, JobPreviewPreparationCancelled):
                return None
            return None if cancellation.is_set() else (exact_plan, prepared)

        self.controller.run_background(
            prepare,
            on_success=lambda result, request_id=request_id, revision=revision: (
                self._preview_index_ready(request_id, revision, result)
            ),
            on_failure=lambda message, request_id=request_id: (
                self._preview_index_failed(request_id, message)
            ),
            cancel=cancellation.set,
            label="Index exact job Preview",
        )

    def _preview_index_ready(
        self,
        request_id: int,
        revision: int,
        result: tuple[Any, PreparedJobPreview] | None,
    ) -> None:
        if self._job_worker_phases.get(request_id) != "preview":
            return
        cancellation = self._job_worker_requests.get(request_id)
        self._finish_job_worker(request_id)
        owner = ("worker", request_id)
        if (
            result is None
            or cancellation is None
            or cancellation.is_set()
            or request_id != self._job_request_id
            or revision != self.document.revision
            or self._job_preparation_owner != owner
        ):
            if self._job_preparation_owner == owner:
                self._release_job_preparation(owner)
                self.show_notice(self._job_cancel_reason or "Discarded stale Preview")
            return
        plan, prepared = result
        if self.last_job is None:
            self._release_job_preparation(owner)
            return
        self.last_job.plan = plan
        self.last_job_preview_data = prepared
        self._job_render_request_id = request_id
        self._job_render_pending = {"dialog"}
        self._job_render_progress = {"dialog": 0.0}
        self._claim_job_preparation(("render", request_id), "Building exact Preview")
        self._open_job_preview_dialog(request_id, deferred=True)

    def _preview_index_failed(self, request_id: int, message: str) -> None:
        if self._job_worker_phases.get(request_id) != "preview":
            return
        self._finish_job_worker(request_id)
        owner = ("worker", request_id)
        if request_id != self._job_request_id or self._job_preparation_owner != owner:
            return
        self._release_job_preparation(owner)
        self.show_error(f"Preview preparation failed: {message}")

    def _preview_dialog_destroyed(
        self,
        dialog: JobPreviewDialog,
        request_id: int | None = None,
    ) -> None:
        if getattr(self, "_job_preview_dialog", None) is dialog:
            self._job_preview_dialog = None

    def _run_from_job_preview(self, dialog: JobPreviewDialog) -> None:
        if getattr(self, "_job_preview_dialog", None) is not dialog:
            return
        dialog.close()
        self.run_current_job()

    def _prepare_start_here(self, move_index: int) -> None:
        plan = self._current_job_plan()
        source_job = self.last_job
        if (
            plan is None
            or source_job is None
            or self.last_job_revision != self.document.revision
        ):
            self._invalidate_generated_job()
            self.show_error("The project changed; regenerate before using Start Here")
            return
        if not self._prepared_frame_is_current():
            self._invalidate_generated_job()
            self.show_error(
                "The prepared coordinate, laser spot-offset, or Air Assist authority "
                "changed; regenerate before using Start Here"
            )
            return
        preview = getattr(self, "_job_preview_dialog", None)
        message_parent = (
            preview
            if preview is not None and preview.isVisible()
            else self
        )
        answer = QtWidgets.QMessageBox.warning(
            message_parent,
            "Prepare Start Here job",
            f"This will replace the prepared job with a guarded program beginning "
            f"at preview move {move_index + 1}. Earlier moves will not run.\n\n"
            "The machine will not start. Review the replacement Preview before "
            "execution.",
            QtWidgets.QMessageBox.StandardButton.Ok
            | QtWidgets.QMessageBox.StandardButton.Cancel,
            QtWidgets.QMessageBox.StandardButton.Cancel,
        )
        if answer != QtWidgets.QMessageBox.StandardButton.Ok:
            return
        try:
            start_here_request_context = (
                self._capture_start_here_request_context(plan, source_job)
            )
        except (TypeError, ValueError) as exc:
            self._invalidate_generated_job()
            self.show_error(str(exc))
            return
        revision = self.document.revision
        work_area = start_here_request_context["work_area"]
        coordinate_frame_signature = self.last_job_coordinate_frame
        power_mode = start_here_request_context["power_mode"]
        controller_start_position = start_here_request_context[
            "start_position"
        ]
        source_preflight_report = getattr(
            self,
            "last_job_preflight_report",
            None,
        )
        self._invalidate_generated_job(cancel_preparation=False)
        self._job_request_id += 1
        request_id = self._job_request_id
        cancellation = threading.Event()
        self._job_worker_requests[request_id] = cancellation
        self._job_worker_phases[request_id] = "planning"
        self._job_cancel_reason = ""
        owner = ("worker", request_id)
        self._claim_job_preparation(owner, "Preparing guarded Start Here job")

        def operation() -> dict[str, Any] | None:
            if cancellation.is_set():
                return None
            try:
                text, restarted = restart_program_from_move(
                    plan,
                    move_index,
                    power_mode=power_mode,
                    start_position=controller_start_position,
                    cancel_check=cancellation.is_set,
                )
            except JobPlanCancelled:
                return None
            job = ProjectJob(
                text=text,
                bounds_mm=restarted.bounds_mm,
                cut_length_mm=restarted.cut_distance_mm,
                travel_length_mm=restarted.travel_distance_mm,
                estimated_seconds=restarted.total_seconds,
                path_count=sum(1 for move in restarted.moves if move.laser_on),
                point_count=len(restarted.moves),
                plan=restarted,
                spot_offset_mm=tuple(
                    start_here_request_context["spot_offset_mm"]
                ),
                air_assist_commands=restarted.air_assist_commands,
                raster_assets=source_job.raster_assets,
                engraving_surface_mm=getattr(source_job, "engraving_surface_mm", None),
                raster_travel_envelope=getattr(source_job, "raster_travel_envelope", None),
                placement_capture_signature=getattr(source_job, "placement_capture_signature", None),
                coordinate_space=getattr(
                    source_job,
                    "coordinate_space",
                    CoordinateSpace.MACHINE,
                ),
                coordinate_frame_signature=getattr(
                    source_job,
                    "coordinate_frame_signature",
                    None,
                ),
                guarded_output_polygon_mm=getattr(
                    source_job,
                    "guarded_output_polygon_mm",
                    None,
                ),
            )
            job.execution_signature = coordinate_frame_signature
            if cancellation.is_set():
                return None
            verify_project_job_assets(job)
            try:
                prepared = prepare_job_preview(
                    restarted,
                    cancel_check=cancellation.is_set,
                )
            except JobPreviewPreparationCancelled:
                return None
            if cancellation.is_set():
                return None
            return {
                "job": job,
                "prepared": prepared,
                "filename": f"start-here-move-{move_index + 1}.gcode",
                "powered": restarted.powered,
                "revision": revision,
                "work_area": work_area,
                "coordinate_frame_signature": coordinate_frame_signature,
                "preflight_report": source_preflight_report,
                "start_here_request_context": start_here_request_context,
                "frame": False,
                "summary": (
                    f"Start Here at original move {move_index + 1} · "
                    f"{restarted.cut_distance_mm:.1f} mm cut · "
                    f"estimated {restarted.total_seconds:.1f} s"
                ),
                "notice": "Prepared Start Here job; machine has not started",
            }

        self.controller.run_background(
            operation,
            on_success=lambda payload, request_id=request_id: (
                self._job_generation_ready(request_id, payload)
            ),
            on_failure=lambda message, request_id=request_id: (
                self._start_here_failed(request_id, message)
            ),
            cancel=cancellation.set,
            label="Prepare Start Here job",
        )

    def _start_here_failed(self, request_id: int, message: str) -> None:
        if self._job_worker_phases.get(request_id) != "planning":
            return
        if request_id != self._job_request_id:
            self._finish_stale_job_worker(request_id)
            return
        self._finish_job_worker(request_id)
        owner = ("worker", request_id)
        if self._job_preparation_owner != owner:
            return
        self._release_job_preparation(owner)
        self.show_error(message)

    def _laser_spot_offset_summary(self) -> str:
        laser = self.runtime.settings.laser
        if (
            abs(laser.spot_offset_x_mm) < 1e-12
            and abs(laser.spot_offset_y_mm) < 1e-12
        ):
            return ""
        return (
            f" · spot offset X{laser.spot_offset_x_mm:g} "
            f"Y{laser.spot_offset_y_mm:g} mm"
        )

    def export_gcode(self) -> None:
        if self.last_job is None:
            self.show_error("Generate a project toolpath first")
            return
        if self._job_preparation_busy:
            self.show_error("Wait for exact job Preview preparation before exporting")
            return
        if self.last_job_revision != self.document.revision:
            self._invalidate_generated_job()
            self.show_error("The project changed; regenerate before exporting")
            return
        if not self._prepared_frame_is_current():
            self._invalidate_generated_job()
            self.show_error(
                "The prepared coordinate, laser spot-offset, or Air Assist authority "
                "changed; regenerate before exporting"
            )
            return
        machine_area = self._work_area_signature(
            self.runtime.settings.machine.work_area
        )
        if self.last_job_work_area != machine_area:
            self.show_error(
                "The prepared job work area does not match the configured machine. "
                "Regenerate or prepare the job for this machine before exporting."
            )
            return
        if not self._verify_prepared_job_assets("exporting"):
            return
        path, _ = QtWidgets.QFileDialog.getSaveFileName(
            self,
            "Export validated G-code",
            self.last_job_name or "job.gcode",
            "G-code (*.gcode *.nc);;All files (*)",
        )
        if not path:
            return
        try:
            atomic_write_text(Path(path), self.last_job.text)
        except OSError as exc:
            self.show_error(f"Could not export G-code: {exc}")
            return
        self.show_notice(f"Exported {Path(path).name}")

    def run_current_job(self) -> None:
        if self.last_job is None:
            self.show_error("Generate a project toolpath first")
            return
        if getattr(self, "_job_preparation_busy", False):
            self.show_error("Wait for exact job Preview preparation before running")
            return
        if self.last_job_revision != self.document.revision:
            self._invalidate_generated_job()
            self.show_error("The project changed; regenerate the toolpath before running")
            return
        if not self._prepared_frame_is_current():
            self._invalidate_generated_job()
            self.show_error(
                "The prepared coordinate, laser spot-offset, or Air Assist authority "
                "changed; regenerate the toolpath before running"
            )
            return
        if not self._verify_prepared_job_assets("running"):
            return
        machine_area = self._work_area_signature(
            self.runtime.settings.machine.work_area
        )
        if self.last_job_work_area != machine_area:
            self.show_error(
                "The prepared job work area does not match the configured machine. "
                "Regenerate or prepare the job for this machine before running."
            )
            return
        if not self.runtime.settings.machine.allow_motion:
            self.show_error("Motion is blocked in the local configuration")
            return

        machine = self.runtime.context.machine.status()
        machine_ui_state = project_machine_state(
            machine,
            operation_busy=self._controller_busy or self._job_preparation_busy,
        )
        if not machine_ui_state.can_start_job:
            self.show_error(machine_ui_state.blocked_reason("START JOB"))
            self._sync_job_preview_machine_gate()
            return
        phrase: str | None = None
        if self.last_job_powered:
            phrase = str(machine.get("arm_phrase", "ENABLE LASER CONTROL"))

        pending = self._pending_calibration_capture
        if pending is not None and self.last_job_name == pending.get("filename"):
            pending["submitted"] = True
            pending["baseline_job"] = self._machine_job_identity(machine.get("job"))
            pending.pop("started_at", None)
            pending.pop("program_digest", None)

        run_options: dict[str, Any] = {"arm_phrase": phrase}
        if getattr(self.last_job, "placement_capture_signature", None) is not None:
            run_options["placement_capture_signature"] = self.last_job.placement_capture_signature
        if self.last_job_coordinate_frame is not None:
            run_options["honeycomb_signature"] = self.last_job_coordinate_frame
            run_options["guarded_output_polygon_mm"] = getattr(
                self.last_job,
                "guarded_output_polygon_mm",
                None,
            )
        elif self.last_job_powered:
            calibration_signature = (
                self.runtime.context.calibration_job_honeycomb_signature(
                    self.last_job_name
                )
            )
            if calibration_signature is not None:
                run_options["honeycomb_signature"] = calibration_signature
                run_options["guarded_output_polygon_mm"] = (
                    self.runtime.context.calibration_job_guarded_output_polygon(
                        self.last_job_name
                    )
                )
        self.controller.run_job(
            self.last_job.text,
            self.last_job_name,
            **run_options,
        )
        if bool(
            getattr(self.runtime.context.machine, "pi_owned_execution", False)
        ):
            self.show_notice(
                "Preparing and uploading the exact job to the Raspberry Pi; "
                "Home / park will run first if required…"
            )
        elif self.runtime.settings.machine.backend == "serial":
            self.show_notice("Starting the exact validated controller job…")

    @staticmethod
    def _grid_spec_from_template(
        template: CutTemplate,
    ) -> RectangleGridSpec | None:
        try:
            return RectangleGridSpec.from_template(template)
        except (TypeError, ValueError):
            return None

    def open_grid_template_designer(
        self,
        template_id: str | None = None,
    ) -> None:
        existing: CutTemplate | None = None
        initial_spec: RectangleGridSpec | None = None
        if template_id is not None:
            existing = self._templates.get(str(template_id))
            if existing is None:
                self.show_notice("That cutting template is no longer available")
                self._refresh_template_library()
                return
            initial_spec = self._grid_spec_from_template(existing)
            if initial_spec is None:
                self.show_notice(
                    "This template was created from freeform project geometry. "
                    "Edit its objects in a project, then save a new template."
                )
                return

        def submit(action: str, payload: dict[str, Any]) -> None:
            nonlocal existing
            spec = RectangleGridSpec.from_dict(payload)
            if action == "project":
                self._add_rectangle_grid_to_project(spec)
            elif action == "save":
                try:
                    self._save_rectangle_grid_template(spec, existing=existing)
                except Exception as exc:
                    if existing is not None:
                        try:
                            latest = self.template_library.get(existing.id)
                        except Exception:
                            pass
                        else:
                            if latest.modified_at != existing.modified_at:
                                existing = latest
                                raise RuntimeError(
                                    f"{exc}. The latest library version is now "
                                    "loaded; review your values and press Update "
                                    "again to replace it."
                                ) from exc
                    raise
            else:
                raise ValueError(f"Unknown grid-template action: {action}")

        dialog = GridTemplateDesignerDialog(
            self,
            editing=existing is not None,
            max_width_mm=self.document.work_area.width,
            max_height_mm=self.document.work_area.height,
            submit_handler=submit,
        )
        if initial_spec is not None:
            dialog.set_spec(initial_spec.to_dict())
        try:
            dialog.exec()
        finally:
            dialog.deleteLater()

    def _save_rectangle_grid_template(
        self,
        spec: RectangleGridSpec,
        *,
        existing: CutTemplate | None = None,
    ) -> None:
        template = template_from_rectangle_grid(
            spec,
            trace_options=(
                existing.trace_options
                if existing is not None
                else self.trace_panel.options()
            ),
            existing=existing,
        )
        path = (
            self.template_library.replace(
                template,
                expected_modified_at=existing.modified_at,
            )
            if existing is not None
            else self.template_library.save(template)
        )
        self._refresh_template_library(template.id)
        self.inspector_tabs.select_panel("templates")
        self._set_manual_template_placement(template.id)
        verb = "Updated" if existing is not None else "Saved"
        self.show_notice(
            f"{verb} grid template {template.name}: "
            f"{spec.rows} x {spec.columns} cuts in {path.name}"
        )

    def _add_rectangle_grid_to_project(self, spec: RectangleGridSpec) -> None:
        template = template_from_rectangle_grid(
            spec,
            trace_options=self.trace_panel.options(),
        )
        center_x, center_y = self._document_center()
        objects = instantiate_template(
            template,
            target_x_mm=center_x,
            target_y_mm=center_y,
            rotation_deg=0.0,
            target_layer_id=self.active_layer_id,
        )
        area = self.document.work_area.expanded(WORK_AREA_TOLERANCE_MM)
        if any(
            not area.contains(x, y)
            for item in objects
            for x, y in item.transform.corners()
        ):
            raise ValueError("The grid does not fit inside the project work area")
        self._clear_template_preview(show_message=False)
        self.history.execute(
            AddObjectsCommand(
                self.document,
                objects,
                description=f"Create {spec.name} grid",
            )
        )
        self.workspace.select_objects([item.id for item in objects])
        self.inspector_tabs.select_panel("objects")
        self.show_notice(
            f"Created {len(objects)} editable rounded rectangles as one undoable grid"
        )

    def _refresh_template_library(self, selected_id: str | None = None) -> None:
        self.controller.cancel_template_match()
        self._template_match_result = None
        self.workspace.clear_template_preview()
        if hasattr(self, "template_panel"):
            self.template_panel.set_busy(False)
        catalog = self.template_library.scan()
        templates = list(catalog.templates)
        self._templates = {item.id: item for item in templates}
        summaries = []
        for item in templates:
            summaries.append(
                {
                    "id": item.id,
                    "name": item.name,
                    "description": item.description,
                    "feature_count": len(item.features),
                    "width_mm": item.width_mm,
                    "height_mm": item.height_mm,
                    "grid_editable": self._grid_spec_from_template(item) is not None,
                }
            )
        self.template_panel.set_templates(summaries, selected_id=selected_id)
        if catalog.diagnostics:
            first = catalog.diagnostics[0]
            count = len(catalog.diagnostics)
            self.show_notice(
                f"Loaded {len(templates)} cutting template"
                f"{'s' if len(templates) != 1 else ''}; ignored {count} invalid "
                f"library file{'s' if count != 1 else ''}. "
                f"First: {first.path.name}: {first.message}"
            )

    def open_template_panel(self) -> None:
        selected_id = self.template_panel.current_template_id()
        self._refresh_template_library(selected_id)
        self.inspector_tabs.select_panel("templates")
        self.template_panel.set_calibration_ready(
            self.runtime.context.bed.calibration is not None
        )
        selected_id = self.template_panel.current_template_id()
        if selected_id:
            self._set_manual_template_placement(selected_id)
            self.show_notice(
                "Template preview ready. Align from the camera or adjust X, Y and rotation manually."
            )
        else:
            self.show_notice(
                "Create cut geometry, then save the project as a cutting template."
            )

    def save_current_as_template(self) -> None:
        if not self._can_save_sketch():
            return
        if not self.document.visible_output_objects():
            self.show_notice("Add at least one visible cut object before saving a template")
            return
        default_name = self.document.name.strip() or "Label sheet"
        name, accepted = QtWidgets.QInputDialog.getText(
            self,
            "Save cutting template",
            "Template name:",
            text=default_name,
        )
        name = name.strip()
        if not accepted or not name:
            return
        try:
            template = template_from_project(
                self.document.clone(),
                name,
                trace_options=self.trace_panel.options(),
            )
            path = self.template_library.save(template)
        except Exception as exc:
            self.show_error(f"Could not save cutting template: {exc}")
            return
        self._refresh_template_library(template.id)
        self.inspector_tabs.select_panel("templates")
        self._set_manual_template_placement(template.id)
        self.show_notice(f"Saved cutting template {template.name} to {path.name}")

    def delete_cut_template(self, template_id: str) -> None:
        template = self._templates.get(str(template_id))
        if template is None:
            self.show_notice("That cutting template is no longer available")
            self._refresh_template_library()
            return
        answer = QtWidgets.QMessageBox.question(
            self,
            "Delete cutting template",
            f"Delete the reusable template '{template.name}'?\n\n"
            "Existing project objects will not be changed.",
            QtWidgets.QMessageBox.StandardButton.Yes
            | QtWidgets.QMessageBox.StandardButton.No,
            QtWidgets.QMessageBox.StandardButton.No,
        )
        if answer != QtWidgets.QMessageBox.StandardButton.Yes:
            return
        try:
            deleted = self.template_library.delete(template.id)
        except Exception as exc:
            self.show_error(f"Could not delete cutting template: {exc}")
            return
        self._clear_template_preview(show_message=False)
        self._refresh_template_library()
        self.show_notice(
            f"Deleted cutting template {template.name}"
            if deleted
            else "That cutting template was already removed"
        )

    def _set_manual_template_placement(self, template_id: str) -> None:
        if template_id not in self._templates:
            return
        self.controller.cancel_template_match()
        self._template_match_result = None
        self._manual_template_surface_review = None
        try:
            self._manual_template_surface_review = E3MainWindow._manual_template_surface_context(self)
        except Exception as exc:
            self.template_panel.clear_placement()
            self.template_panel.set_match_message(str(exc))
            return
        center_x, center_y = self._document_center()
        self.template_panel.set_placement(center_x, center_y, 0.0)
        if self.runtime.context.bed.calibration is not None:
            self.template_panel.set_match_message(
                "Manual placement is active. Choose Align to workpiece "
                "to replace it with a camera alignment."
            )
        else:
            self.template_panel.set_match_message(
                "Manual placement is active. Bed mapping is required for camera alignment."
            )

    def _template_selected(self, template_id: str) -> None:
        self.workspace.clear_template_preview()
        self._set_manual_template_placement(template_id)

    def _request_template_match(self, template_id: str | None = None) -> None:
        if not self._templates:
            self.show_notice("No cutting templates are available")
            return
        if template_id is not None and template_id not in self._templates:
            self.show_notice("The selected cutting template is no longer available")
            return
        if not self.runtime.running:
            self.show_notice("Camera services are still starting")
            return
        if self.runtime.context.bed.calibration is None:
            self.show_notice("Bed mapping is required before camera template alignment")
            return
        self._clear_trace_preview()
        snapshots = [
            CutTemplate.from_dict(item.to_dict())
            for item in self._templates.values()
        ]
        self.template_panel.set_match_message(
            "Detecting one corrected camera frame and comparing label geometry…"
        )
        self.controller.set_template_review_active(True)
        self.template_panel.set_busy(True)
        self.controller.match_cut_templates(snapshots, template_id=template_id)

    def _template_match_ready(self, payload: dict[str, Any]) -> None:
        self.template_panel.set_busy(False)
        camera_image = payload.get("camera_image")
        if isinstance(camera_image, QtGui.QImage) and not camera_image.isNull():
            if payload.get("camera_image_area") is None:
                self._camera_image_ready(camera_image)
            else:
                self._camera_image_ready(
                    camera_image,
                    image_area=E3MainWindow._camera_image_area(
                        payload.get("camera_image_area")
                    ),
                    pixels_per_mm=payload.get("pixels_per_mm"),
                    fit=True,
                )
        candidates = [dict(item) for item in payload.get("candidates", [])]
        self.template_panel.set_rankings(candidates)
        template_id = str(payload.get("template_id") or "")
        if template_id and template_id not in self._templates:
            self.controller.set_template_review_active(False)
            self._template_match_result = None
            self.workspace.clear_template_preview()
            self.template_panel.clear_placement()
            self.template_panel.set_match_message(
                "The matched template is no longer in the library. Run alignment again."
            )
            return
        if not payload.get("matched") or not payload.get("template_id"):
            self.controller.set_template_review_active(False)
            self._template_match_result = None
            self.workspace.clear_template_preview()
            self.template_panel.clear_placement()
            self.template_panel.set_match_message(
                str(payload.get("message", "No viable cutting-template match was found."))
            )
            self.show_notice(str(payload.get("message", "Template matching complete")))
            return
        self._template_match_result = dict(payload)
        self.template_panel.set_match_result(payload)
        self.inspector_tabs.select_panel("templates")
        self.show_notice(str(payload.get("message", "Template alignment ready for review")))

    def _manual_template_surface_context(self) -> tuple[Any, dict[str, Any] | None]:
        context = getattr(getattr(self, "runtime", None), "context", None)
        provider = getattr(context, "material_surface_metadata", None)
        surface = provider() if callable(provider) else None
        if surface is None:
            return None, None
        capture = getattr(self.controller, "_placement_capture", None)
        if capture is None or not self.controller.review_signature_is_current(capture["review_signature"]):
            raise ValueError("Use Capture for placement, then review the template on the measured surface")
        signature = (self.controller._placement_capture_epoch, capture["review_signature"])
        return signature, copy.deepcopy(surface)

    def _template_placement_changed(self, payload: dict[str, Any]) -> None:
        template_id = str(payload.get("template_id") or "")
        template = self._templates.get(template_id)
        if template is None:
            self.workspace.clear_template_preview()
            return
        center_x = float(payload.get("center_x_mm", 0.0))
        center_y = float(payload.get("center_y_mm", 0.0))
        rotation = float(payload.get("rotation_deg", 0.0))
        self._update_template_match_adjustment(payload)
        try:
            if self._template_match_result is None:
                self._manual_template_surface_review = E3MainWindow._manual_template_surface_context(self)
            objects = instantiate_template(
                template,
                target_x_mm=center_x,
                target_y_mm=center_y,
                rotation_deg=rotation,
                target_layer_id=self.active_layer_id,
            )
        except Exception as exc:
            self.workspace.clear_template_preview()
            self.template_panel.clear_placement()
            self.show_notice(f"Could not preview cutting template: {exc}")
            return
        detections: list[dict[str, Any]] = []
        if (
            self._template_match_result is not None
            and self._template_match_result.get("template_id") == template_id
        ):
            signature = self._template_match_result.get("review_signature")
            if signature is not None and not self.controller.review_signature_is_current(
                signature
            ):
                self._calibration_review_evidence_invalidated()
                self.show_notice(
                    "The honeycomb or bed mapping changed; run template alignment again"
                )
                return
            detections = list(self._template_match_result.get("detections", []))
        self.workspace.set_template_preview(
            objects,
            detections=detections,
            center_x_mm=center_x,
            center_y_mm=center_y,
            rotation_deg=rotation,
        )

    def _template_canvas_placement_edited(
        self,
        center_x_mm: float,
        center_y_mm: float,
        rotation_deg: float,
    ) -> None:
        """Mirror a live canvas gesture into the numeric placement controls."""

        self.template_panel.set_placement(
            center_x_mm,
            center_y_mm,
            rotation_deg,
            emit=False,
        )
        self._update_template_match_adjustment(self.template_panel.placement())

    def _template_canvas_placement_committed(
        self,
        center_x_mm: float,
        center_y_mm: float,
        rotation_deg: float,
    ) -> None:
        """Redraw a completed gesture from the panel's canonical precision."""

        self.template_panel.set_placement(
            center_x_mm,
            center_y_mm,
            rotation_deg,
            emit=False,
        )
        payload = dict(self.template_panel.placement())
        self._update_template_match_adjustment(payload)
        QtCore.QTimer.singleShot(
            0,
            lambda payload=payload: self._template_placement_changed(payload),
        )

    def _update_template_match_adjustment(self, payload: dict[str, Any]) -> None:
        result = self._template_match_result
        if result is None:
            return
        template_id = str(payload.get("template_id") or "")
        if template_id != str(result.get("template_id") or ""):
            return
        tolerance = 0.0005 + 1e-9
        center_changed = (
            abs(
                float(payload.get("center_x_mm", 0.0))
                - float(result.get("center_x_mm", 0.0))
            )
            > tolerance
            or abs(
                float(payload.get("center_y_mm", 0.0))
                - float(result.get("center_y_mm", 0.0))
            )
            > tolerance
        )
        rotation_delta = (
            float(payload.get("rotation_deg", 0.0))
            - float(result.get("rotation_deg", 0.0))
            + 180.0
        ) % 360.0 - 180.0
        self.template_panel.set_match_adjusted(
            center_changed or abs(rotation_delta) > tolerance
        )

    def _apply_template_objects(self, payload: dict[str, Any]) -> None:
        template_id = str(payload.get("template_id") or "")
        template = self._templates.get(template_id)
        if template is None:
            self.show_notice("Select an available cutting template first")
            return
        if self._template_match_result is not None:
            signature = self._template_match_result.get("review_signature")
            if signature is not None and not self.controller.review_signature_is_current(
                signature
            ):
                self._calibration_review_evidence_invalidated()
                self.show_error(
                    "The honeycomb or bed mapping changed; run template alignment again"
                )
                return
        try:
            surface = None
            if self._template_match_result is None:
                review = E3MainWindow._manual_template_surface_context(self)
                if review[1] is not None:
                    if review != getattr(self, "_manual_template_surface_review", None):
                        raise ValueError("Material surface or placement photograph changed; review the template again")
                    surface = review[1]
            else:
                surface = self._template_match_result.get("material_surface")
            objects = instantiate_template(
                template,
                target_x_mm=float(payload.get("center_x_mm", 0.0)),
                target_y_mm=float(payload.get("center_y_mm", 0.0)),
                rotation_deg=float(payload.get("rotation_deg", 0.0)),
                target_layer_id=self.active_layer_id,
            )
            area = self.document.work_area.expanded(WORK_AREA_TOLERANCE_MM)
            if isinstance(surface, dict):
                for item in objects:
                    item.metadata["material_surface"] = copy.deepcopy(surface)
            outside = [
                item.name
                for item in objects
                if any(not area.contains(x, y) for x, y in item.transform.corners())
            ]
            if outside:
                raise ValueError(
                    f"{len(outside)} cut object{'s are' if len(outside) != 1 else ' is'} "
                    "outside the configured work area"
                )
            self.history.execute(
                AddObjectsCommand(
                    self.document,
                    objects,
                    description=f"Apply {template.name} template",
                )
            )
            if isinstance(surface, dict):
                self.document.metadata["material_surface"] = copy.deepcopy(surface)
        except Exception as exc:
            self.show_error(f"Could not apply cutting template: {exc}")
            return
        self.workspace.select_objects([item.id for item in objects])
        self._clear_template_preview(show_message=False)
        self.show_notice(
            f"Created {len(objects)} aligned cut object"
            f"{'s' if len(objects) != 1 else ''} from {template.name}"
        )

    def _clear_template_preview(self, show_message: bool = True) -> None:
        self.controller.cancel_template_match()
        self._template_match_result = None
        self._manual_template_surface_review = None
        self.workspace.clear_template_preview()
        if hasattr(self, "template_panel"):
            self.template_panel.set_busy(False)
            self.template_panel.clear_placement()
            if show_message:
                self.template_panel.set_match_message("Template preview cleared.")
        if show_message:
            self.show_notice("Template preview cleared")


    def open_trace_panel(self) -> None:
        self.inspector_tabs.select_panel("trace")
        self.trace_panel.set_calibration_ready(
            self.runtime.context.bed.calibration is not None
        )
        self.show_notice(
            "Trace mode: detect candidates, then click, Ctrl-click, or drag on "
            "the camera image to choose the outlines you want."
        )

    def _detect_trace_objects(self, raw_options: dict[str, Any]) -> None:
        cancel_area = getattr(self.workspace, "cancel_trace_detection_area_selection", None)
        if callable(cancel_area):
            cancel_area()
        state = project_machine_state(
            self.runtime.context.machine.status(),
            operation_busy=self._controller_busy or self._job_preparation_busy,
        )
        if not state.can_motion_calibration:
            self.show_error(state.blocked_reason("Detect objects"))
            return
        # A new request immediately retires any old, non-project candidate
        # overlays. Workspace project objects are owned separately and remain.
        E3MainWindow._retire_trace_preview_ui(self)
        self._reconcile_pristine_project_frame()
        try:
            self._require_project_machine_work_area_match()
        except Exception as exc:
            self.controller.cancel_trace_detection()
            self.show_error(f"Object detection unavailable: {exc}")
            return
        self._clear_template_preview(show_message=False)
        if hasattr(self, "trace_panel"):
            self.trace_panel.begin_detection()
        area = getattr(self, "_trace_detection_area_mm", None)
        area_options = {} if area is None else {"detection_area_mm": area}
        self._active_trace_request_id = self.controller.detect_trace_objects(raw_options, **area_options)

    def _begin_trace_detection_area(self) -> None:
        if self.workspace.trace_detection_area_selection_active:
            self.workspace.cancel_trace_detection_area_selection()
            return
        if self.runtime.context.bed.calibration is None:
            self.show_error("Bed mapping is required before selecting a detection area")
            return
        if self.trace_panel.regular_grid.isChecked():
            self.show_notice("Turn off Use grid before selecting a detection area")
            return
        if self.trace_panel._color_pick_sampling:
            self.show_notice("Wait for color sampling to finish before selecting a detection area")
            return
        self._reconcile_pristine_project_frame()
        try:
            self._require_project_machine_work_area_match()
        except Exception as exc:
            self.show_error(f"Area selection unavailable: {exc}")
            return
        if getattr(self.workspace, "_camera_image_area", None) is None:
            self.show_notice("Refresh the camera image before selecting a detection area")
            return
        self._clear_trace_preview()
        self._activate_selection_tool(show_message=False)
        self.trace_panel.set_color_pick_active(False)
        self.workspace.begin_trace_detection_area_selection()
        self.trace_panel.set_detection_area(
            getattr(self, "_trace_detection_area_mm", None), selecting=True
        )
        self.show_notice("Drag a detection box around the objects. Leave a little space around their edges.")

    def _trace_detection_area_selected(self, area: object) -> None:
        self._clear_trace_preview()
        self._trace_detection_area_mm = tuple(area)
        self.workspace.set_trace_detection_area(self._trace_detection_area_mm)
        self.trace_panel.set_detection_area(self._trace_detection_area_mm)
        self.show_notice("Detection area selected. Press Detect objects.")

    def _trace_detection_area_cancelled(self) -> None:
        self.trace_panel.set_detection_area(getattr(self, "_trace_detection_area_mm", None))

    def _reset_trace_detection_area(self) -> None:
        self._trace_detection_area_mm = None
        workspace = getattr(self, "workspace", None)
        cancel = getattr(workspace, "cancel_trace_detection_area_selection", None)
        if callable(cancel):
            cancel()
        setter = getattr(workspace, "set_trace_detection_area", None)
        if callable(setter):
            setter(None)
        panel_setter = getattr(getattr(self, "trace_panel", None), "set_detection_area", None)
        if callable(panel_setter):
            panel_setter(None)

    def _clear_trace_detection_area(self) -> None:
        E3MainWindow._reset_trace_detection_area(self)
        self._clear_trace_preview()
        self.show_notice("Detection area cleared. Detection uses the full eligible camera view.")

    def _begin_trace_color_pick(self) -> None:
        self.workspace.cancel_trace_detection_area_selection()
        if self.runtime.context.bed.calibration is None:
            self.show_error("Bed mapping is required before sampling camera color")
            return
        self._reconcile_pristine_project_frame()
        try:
            self._require_project_machine_work_area_match()
        except Exception as exc:
            self.show_error(f"Color sampling unavailable: {exc}")
            return
        if self.workspace.point_pick_active:
            self.workspace.cancel_point_pick()
            self.trace_panel.set_color_pick_active(False)
            self.show_notice("Color picking cancelled")
            return
        self._activate_selection_tool(show_message=False)
        self._clear_template_preview(show_message=False)
        self.inspector_tabs.select_panel("trace")
        self.workspace.begin_point_pick()
        self.trace_panel.set_color_pick_active(True)
        self.show_notice("Click the center of one target object in the camera image")

    def _trace_point_picked(self, x_mm: float, y_mm: float) -> None:
        self.trace_panel.set_color_pick_active(True, sampling=True)
        self.controller.sample_trace_color(x_mm, y_mm)

    def _trace_color_ready(self, payload: dict[str, Any]) -> None:
        self.trace_panel.set_color_sample(payload)
        self.inspector_tabs.select_panel("trace")
        if "honeycomb_x" in payload:
            self.show_notice(
                f"Sampled target color at honeycomb X{payload['honeycomb_x']:.2f} "
                f"Y{payload['honeycomb_y']:.2f}"
            )
            return
        self.show_notice(
            f"Sampled target color at X{payload['machine_x']:.2f} "
            f"Y{payload['machine_y']:.2f}"
        )

    def _trace_color_failed(self, message: str) -> None:
        self.trace_panel.set_color_pick_failed(message)
        self.show_error(f"Sample trace color failed: {message}")

    @staticmethod
    def _trace_raster_preview_value(preview: object, name: str) -> object:
        """Adapt the frozen vision value without coupling the UI to its class."""

        if isinstance(preview, dict):
            return preview.get(name)
        return getattr(preview, name, None)

    @QtCore.Slot(int, object)
    def _trace_raster_preview_ready(
        self,
        request_id: int,
        payload: object,
    ) -> None:
        if (
            getattr(self, "_close_requested", False)
            or getattr(self, "_closing", False)
            or getattr(self.controller, "_shutdown_started", False)
        ):
            return
        if request_id != self._active_trace_request_id:
            return
        if not isinstance(payload, dict):
            return
        signature = payload.get("review_signature")
        if signature is None or not self.controller.review_signature_is_current(
            signature
        ):
            return
        preview = payload.get("preview")
        if preview is None:
            return
        arrays = {
            "camera": self._trace_raster_preview_value(preview, "camera_bgr"),
            "exposed_bed": self._trace_raster_preview_value(
                preview,
                "exposed_bed_mask",
            ),
            "eligible": self._trace_raster_preview_value(
                preview,
                "eligible_mask",
            ),
            "normalized": self._trace_raster_preview_value(
                preview,
                "normalized_grayscale",
            ),
            "mask": self._trace_raster_preview_value(
                preview,
                "contour_mask",
            ),
        }
        if any(value is None for value in arrays.values()):
            return
        try:
            images = {
                name: image_to_qimage(value)
                for name, value in arrays.items()
            }
        except (AttributeError, TypeError, ValueError):
            return
        if any(image.isNull() for image in images.values()):
            return
        area = self._camera_image_area(payload.get("camera_image_area"))
        if area is None:
            return
        # Temporary physical-build evidence for the Camera-to-Mask display
        # boundary. Avoid hashing full frames when INFO diagnostics are disabled.
        if LOGGER.isEnabledFor(logging.INFO):
            for name, image in images.items():
                image_format = image.format()
                LOGGER.info(
                    "Camera Trace preview slot %s: %d x %d, format=%s, "
                    "bytes=%d, pixel_sha256=%s",
                    name,
                    image.width(),
                    image.height(),
                    getattr(image_format, "name", str(image_format)),
                    image.sizeInBytes(),
                    _qimage_content_sha256(image),
                )
        self._trace_raster_preview_images = images
        self._trace_raster_preview_area = area
        self._trace_raster_preview_signature = signature
        self._trace_raster_preview_pixels_per_mm = payload.get("pixels_per_mm")
        strategy = self._trace_raster_preview_value(preview, "strategy")
        selected_strategy = bool(
            self._trace_raster_preview_value(preview, "selected_strategy")
        )
        native_fitting_completed = bool(
            self._trace_raster_preview_value(preview, "native_fitting_completed")
        )
        self.trace_panel.set_raster_preview_available(
            "" if strategy is None else str(strategy),
            selected_strategy=selected_strategy,
            native_fitting_completed=native_fitting_completed,
        )
        self._trace_raster_preview_mode_changed(
            self.trace_panel.raster_preview_mode()
        )

    def _trace_raster_preview_mode_changed(self, mode: str) -> None:
        image = self._trace_raster_preview_images.get(str(mode))
        if image is None or image.isNull():
            return
        camera = self._trace_raster_preview_images.get("camera")
        display_ppm: float | None = None
        source_resolution_multiplier = 1
        if camera is not None and not camera.isNull() and camera.width() > 0:
            if (
                camera.height() <= 0
                or image.width() % camera.width() != 0
                or image.height() % camera.height() != 0
            ):
                self._trace_raster_preview_display_failed(
                    mode,
                    "the selected image is not an integer-resolution derivative "
                    "of the corrected Camera frame",
                )
                return
            source_resolution_multiplier = image.width() // camera.width()
            if (
                source_resolution_multiplier < 1
                or image.height() // camera.height()
                != source_resolution_multiplier
            ):
                self._trace_raster_preview_display_failed(
                    mode,
                    "the selected image has inconsistent horizontal and vertical "
                    "resolution multipliers",
                )
                return
            scale = float(source_resolution_multiplier)
            runtime = getattr(self, "runtime", None)
            settings = getattr(runtime, "settings", None)
            calibration = getattr(settings, "calibration", None)
            bed = getattr(calibration, "bed", None)
            base_ppm = getattr(self, "_trace_raster_preview_pixels_per_mm", None)
            if base_ppm is None:
                base_ppm = getattr(bed, "pixels_per_mm", None)
            if base_ppm is not None:
                display_ppm = float(base_ppm) * scale
            elif self._trace_raster_preview_area is not None:
                display_ppm = (
                    camera.width() / self._trace_raster_preview_area.width * scale
                )
        try:
            self._camera_image_ready(
                image,
                image_area=self._trace_raster_preview_area,
                pixels_per_mm=display_ppm,
                source_resolution_multiplier=source_resolution_multiplier,
            )
        except ValueError as exc:
            self._trace_raster_preview_display_failed(mode, str(exc))

    def _trace_raster_preview_display_failed(self, mode: str, reason: str) -> None:
        message = f"Could not display Camera Trace {str(mode).title()} preview: {reason}"
        LOGGER.error(message)
        workspace = getattr(self, "workspace", None)
        image_setter = getattr(workspace, "set_camera_image", None)
        if callable(image_setter):
            image_setter(None)
        notice = getattr(self, "show_notice", None)
        if callable(notice):
            notice(message)

    @QtCore.Slot(int, str, bool)
    def _trace_detection_failed(
        self,
        request_id: int,
        message: str,
        retain_preview: bool,
    ) -> None:
        if request_id != self._active_trace_request_id:
            return
        self._active_trace_request_id = None
        self._trace_result = None
        retained = bool(
            retain_preview
            and self._trace_raster_preview_images
            and self._trace_raster_preview_area is not None
        )
        if not retained:
            self._trace_raster_preview_images = {}
            self._trace_raster_preview_area = None
            self._trace_raster_preview_signature = None
            if retain_preview:
                # A retained controller hold without a delivered diagnostic
                # would be invisible to the operator, so fail back to live view.
                self.controller.cancel_trace_detection()
        self.workspace.clear_trace_preview()
        self.trace_panel.set_detection_failed(
            message,
            retain_preview=retained,
        )
        self.inspector_tabs.select_panel("trace")

    def _trace_result_ready(self, result: dict[str, Any]) -> None:
        request_id = result.get("request_id")
        if request_id is not None and request_id != self._active_trace_request_id:
            return
        self._active_trace_request_id = None
        camera_image = result.get("camera_image")
        if isinstance(camera_image, QtGui.QImage) and not camera_image.isNull():
            if self._trace_raster_preview_images:
                self._trace_raster_preview_images["camera"] = camera_image.copy()
                area = E3MainWindow._camera_image_area(
                    result.get("camera_image_area")
                )
                if area is not None:
                    self._trace_raster_preview_area = area
                self._trace_raster_preview_mode_changed(
                    self.trace_panel.raster_preview_mode()
                )
            elif result.get("camera_image_area") is None:
                self._camera_image_ready(camera_image)
            else:
                self._camera_image_ready(
                    camera_image,
                    image_area=E3MainWindow._camera_image_area(
                        result.get("camera_image_area")
                    ),
                    pixels_per_mm=result.get("pixels_per_mm"),
                    fit=True,
                )
        self._trace_result = result
        self.trace_panel.set_result(result)
        self.inspector_tabs.select_panel("trace")
        preview_args = (
            list(result.get("detections", [])),
            self.trace_panel.selected_ids(),
            result.get("honeycomb_support"),
        )
        if result.get("output_work_area") is None:
            output_polygon = result.get("output_polygon_local_mm")
            if output_polygon is None:
                self.workspace.set_trace_preview(*preview_args)
            else:
                self.workspace.set_trace_preview(
                    *preview_args,
                    output_polygon=output_polygon,
                )
        else:
            self.workspace.set_trace_preview(
                *preview_args,
                result.get("output_work_area"),
            )
        self.show_notice(str(result.get("message", "Object detection complete")))

    def _trace_selection_changed(self, selected_ids: list[str]) -> None:
        if self._trace_result is None:
            return
        self.workspace.set_trace_selected_ids(selected_ids)

    def _trace_canvas_selection_changed(self, selected_ids: list[str]) -> None:
        if self._trace_result is None:
            return
        self.trace_panel.set_selected_ids(selected_ids)

    @staticmethod
    def _trace_object_world_geometry(item: SceneObject) -> NativePathGeometry:
        """Return one finished native project object in current world coordinates."""

        transform = item.transform
        affine = PathAffineTransform.from_components(
            scale_x=transform.width_mm * (-1.0 if transform.mirror_x else 1.0),
            scale_y=transform.height_mm * (-1.0 if transform.mirror_y else 1.0),
            rotation_deg=transform.rotation_deg,
            translate_x=transform.x_mm,
            translate_y=transform.y_mm,
        )
        return transform_native_path(item.path_geometry(), affine)

    def _selected_trace_orientation_geometry(
        self,
        objects: list[SceneObject],
    ) -> tuple[TraceOrientationGeometry, ...]:
        """Adapt an eligible normal project selection to the image-free estimator."""

        if not objects:
            return ()
        candidates: list[tuple[SceneObject, str]] = []
        artwork_members: dict[str, list[tuple[int, int, str]]] = {}
        total_subpaths = 0
        total_segments = 0
        for item in objects:
            metadata = item.metadata
            trace_source = metadata.get("trace_source")
            artwork_id = metadata.get("trace_artwork_id")
            member_index = metadata.get("trace_artwork_member_index")
            member_count = metadata.get("trace_artwork_member_count")
            if (
                metadata.get("trace_orientation_eligible") is not True
                or metadata.get("trace_output_mode") != "native"
                or not isinstance(trace_source, str)
                or not trace_source.strip()
                or metadata.get("trace_grid_normalized") is True
                or is_stock_boundary(item)
                or item.kind not in {ObjectKind.PATH, ObjectKind.POLYGON}
                or not isinstance(artwork_id, str)
                or not artwork_id.strip()
                or type(member_index) is not int
                or type(member_count) is not int
                or member_count < 1
                or not 0 <= member_index < member_count
                or metadata.get("trace_creation_mode") not in {"combined", "separate"}
            ):
                return ()

            raw_subpaths = item.geometry.get("subpaths")
            if not isinstance(raw_subpaths, list):
                return ()
            total_subpaths += len(raw_subpaths)
            if total_subpaths > MAX_TRACE_ORIENTATION_SUBPATHS:
                return ()
            for raw_subpath in raw_subpaths:
                if not isinstance(raw_subpath, dict):
                    return ()
                raw_segments = raw_subpath.get("segments")
                if not isinstance(raw_segments, list):
                    return ()
                total_segments += len(raw_segments)
                if total_segments > MAX_TRACE_ORIENTATION_SEGMENTS:
                    return ()

            candidates.append((item, artwork_id))
            artwork_members.setdefault(artwork_id, []).append(
                (
                    member_index,
                    member_count,
                    str(metadata["trace_creation_mode"]),
                )
            )
        for members in artwork_members.values():
            member_counts = {member[1] for member in members}
            creation_modes = {member[2] for member in members}
            if len(member_counts) != 1 or len(creation_modes) != 1:
                return ()
            member_count = next(iter(member_counts))
            creation_mode = next(iter(creation_modes))
            if len(members) != member_count or {
                member[0] for member in members
            } != set(range(member_count)):
                return ()
            if creation_mode == "combined" and member_count != 1:
                return ()

        adapted: list[TraceOrientationGeometry] = []
        for item, artwork_id in candidates:
            try:
                world_geometry = self._trace_object_world_geometry(item)
            except (TypeError, ValueError):
                return ()
            adapted.append(
                TraceOrientationGeometry(
                    object_id=item.id,
                    artwork_id=artwork_id,
                    geometry=world_geometry,
                )
            )
        return tuple(adapted)

    def _estimate_selected_trace_orientation(
        self,
        objects: list[SceneObject],
    ) -> TraceOrientationEstimate | None:
        geometry = self._selected_trace_orientation_geometry(objects)
        if not geometry:
            return None
        estimate = estimate_trace_orientation(geometry)
        LOGGER.info(
            "Selected Camera Trace artwork orientation estimate: %s",
            estimate.to_diagnostics(),
        )
        return estimate

    def _update_selected_trace_orientation(
        self,
        objects: list[SceneObject],
    ) -> TraceOrientationEstimate | None:
        panel = getattr(self, "transform_panel", None)
        if panel is None:
            return None
        estimate = self._estimate_selected_trace_orientation(objects)
        if estimate is None:
            clearer = getattr(panel, "clear_straighten_review", None)
            if callable(clearer):
                clearer()
            return None
        setter = getattr(panel, "set_straighten_review", None)
        if callable(setter):
            setter(estimate, eligible=True)
        return estimate

    def _straighten_selected_trace_objects(self) -> None:
        selected = set(self.workspace.selected_object_ids())
        objects = [item for item in self.document.objects if item.id in selected]
        estimate = self._update_selected_trace_orientation(objects)
        ordered_ids = tuple(item.id for item in objects)
        if (
            estimate is None
            or not estimate.offered
            or estimate.selected_ids != ordered_ids
            or estimate.correction_deg is None
            or estimate.pivot_mm is None
        ):
            return

        rotation = trace_rotation_transform(
            estimate.correction_deg,
            estimate.pivot_mm,
        )
        transforms: dict[str, Transform] = {}
        for item in objects:
            center_x, center_y = rotation.apply(
                (item.transform.x_mm, item.transform.y_mm)
            )
            transforms[item.id] = item.transform.copy(
                x_mm=center_x,
                y_mm=center_y,
                rotation_deg=item.transform.rotation_deg + estimate.correction_deg,
            )
        if not _apply_selection_transforms(self, transforms, "Straighten Trace artwork"):
            return
        self.workspace.select_objects(list(ordered_ids))

    def _retire_trace_preview_ui(self) -> None:
        preview_camera = getattr(self, "_trace_raster_preview_images", {}).get(
            "camera"
        )
        preview_area = getattr(self, "_trace_raster_preview_area", None)
        preview_signature = getattr(
            self,
            "_trace_raster_preview_signature",
            None,
        )
        signature_checker = getattr(
            self.controller,
            "review_signature_is_current",
            None,
        )
        restore_camera = bool(
            isinstance(preview_camera, QtGui.QImage)
            and not preview_camera.isNull()
            and preview_signature is not None
            and callable(signature_checker)
            and signature_checker(preview_signature)
        )
        self._active_trace_request_id = None
        self._trace_raster_preview_images = {}
        self._trace_raster_preview_area = None
        self._trace_raster_preview_signature = None
        self._trace_result = None
        workspace = getattr(self, "workspace", None)
        workspace_clear = getattr(workspace, "clear_trace_preview", None)
        if callable(workspace_clear):
            workspace_clear()
        if hasattr(self, "trace_panel"):
            self.trace_panel.clear_result()
        camera_publisher = getattr(self, "_camera_image_ready", None)
        if restore_camera and callable(camera_publisher):
            camera_publisher(preview_camera, image_area=preview_area)

    def _clear_trace_preview(self) -> None:
        E3MainWindow._retire_trace_preview_ui(self)
        self.controller.cancel_trace_detection()

    def _trace_detection_to_object(
        self,
        detection: dict[str, Any],
        output_mode: str,
    ) -> SceneObject:
        index = int(detection.get("index", 0))
        name = f"Traced object {index:02d}"
        diagnostics = detection.get("diagnostics") or {}
        if diagnostics.get("grid_normalized"):
            name = (
                f"Grid R{int(diagnostics.get('grid_row', 0)) + 1} "
                f"C{int(diagnostics.get('grid_column', 0)) + 1}"
            )
        center = tuple(float(value) for value in detection["center_mm"])
        if (
            output_mode == "rounded"
            and detection.get("shape") == "rounded_rectangle"
        ):
            item = SceneObject.rectangle(
                self.active_layer_id,
                name=name,
                center=center,
                width_mm=float(detection["width_mm"]),
                height_mm=float(detection["height_mm"]),
                corner_radius_mm=float(detection.get("corner_radius_mm", 0.0)),
            )
            item.transform = item.transform.copy(
                rotation_deg=float(detection.get("rotation_deg", 0.0))
            )
        elif (
            output_mode == "rounded"
            and detection.get("shape") in {"circle", "ellipse"}
        ):
            item = SceneObject.ellipse(
                self.active_layer_id,
                name=name,
                center=center,
                width_mm=float(detection["width_mm"]),
                height_mm=float(detection["height_mm"]),
            )
            item.transform = item.transform.copy(
                rotation_deg=float(detection.get("rotation_deg", 0.0))
            )
        elif detection.get("native_verified") and detection.get("native_path"):
            item = SceneObject.native_path(
                self.active_layer_id,
                detection["native_path"],
                name=name,
                center=tuple(
                    float(value)
                    for value in detection.get("native_center_mm", center)
                ),
                width_mm=float(detection["native_width_mm"]),
                height_mm=float(detection["native_height_mm"]),
                source_name="camera trace",
            )
            item.metadata["trace_detector_center_mm"] = list(center)
        else:
            raw_contours = detection.get("vector_contours_mm") or [
                detection.get("vector_contour_mm")
                or detection.get("contour_mm")
                or []
            ]
            contours = [
                [[float(point[0]), float(point[1])] for point in contour]
                for contour in raw_contours
                if len(contour) >= 3
            ]
            points = [point for contour in contours for point in contour]
            if len(points) < 3:
                raise ValueError(f"Trace {index} has no usable contour")
            path_center = (
                (min(point[0] for point in points) + max(point[0] for point in points))
                / 2.0,
                (min(point[1] for point in points) + max(point[1] for point in points))
                / 2.0,
            )
            item = SceneObject.path(
                self.active_layer_id,
                [
                    {"points": contour, "closed": True}
                    for contour in contours
                ],
                name=name,
                center=path_center,
                source_name="camera trace",
            )
            item.metadata["trace_detector_center_mm"] = list(center)
        item.metadata.update(
            {
                "trace_source": detection.get("source", "direct"),
                "trace_confidence": float(detection.get("confidence", 0.0)),
                "trace_shape": detection.get("shape", output_mode),
                "shape_kind": detection.get("shape", "freeform_contour"),
            }
        )
        diagnostics = detection.get("diagnostics") or {}
        if detection.get("shape") == "washer" and "hole_ratio" in diagnostics:
            item.metadata["hole_ratio"] = float(diagnostics["hole_ratio"])
        if diagnostics.get("grid_normalized"):
            item.metadata.update(
                {
                    "trace_grid_normalized": True,
                    "trace_grid_row": int(diagnostics.get("grid_row", 0)),
                    "trace_grid_column": int(diagnostics.get("grid_column", 0)),
                }
            )
        return item

    @staticmethod
    def _trace_detection_world_geometry(
        detection: dict[str, Any],
    ) -> NativePathGeometry:
        if detection.get("native_verified") and detection.get("native_path"):
            geometry = NativePathGeometry.from_dict(detection["native_path"])
            center = detection.get("native_center_mm") or detection["center_mm"]
            return transform_native_path(
                geometry,
                PathAffineTransform.from_components(
                    scale_x=float(detection["native_width_mm"]),
                    scale_y=float(detection["native_height_mm"]),
                    translate_x=float(center[0]),
                    translate_y=float(center[1]),
                ),
            )
        raw_contours = detection.get("vector_contours_mm") or [
            detection.get("vector_contour_mm")
            or detection.get("contour_mm")
            or []
        ]
        contours = [
            {
                "points": [
                    [float(point[0]), float(point[1])] for point in contour
                ],
                "closed": True,
            }
            for contour in raw_contours
            if len(contour) >= 3
        ]
        if not contours:
            raise ValueError(
                f"Trace {detection.get('index', 0)} has no usable contour"
            )
        return NativePathGeometry.from_legacy_polylines(contours)

    def _combined_trace_object(
        self,
        detections: list[dict[str, Any]],
    ) -> SceneObject:
        world_subpaths = []
        for detection in detections:
            world_subpaths.extend(
                self._trace_detection_world_geometry(detection).subpaths
            )
        world_geometry = NativePathGeometry(
            tuple(world_subpaths),
            fill_rule=PathFillRule.EVENODD,
        )
        min_x, min_y, max_x, max_y = native_path_bounds(world_geometry)
        width = max_x - min_x
        height = max_y - min_y
        if width <= 0.0 or height <= 0.0:
            raise ValueError("Combined camera trace has zero width or height")
        center_x = (min_x + max_x) / 2.0
        center_y = (min_y + max_y) / 2.0
        normalized = transform_native_path(
            world_geometry,
            PathAffineTransform.from_components(
                scale_x=1.0 / width,
                scale_y=1.0 / height,
                translate_x=-center_x / width,
                translate_y=-center_y / height,
            ),
        )
        item = SceneObject.native_path(
            self.active_layer_id,
            normalized,
            name="Combined camera trace",
            center=(center_x, center_y),
            width_mm=width,
            height_mm=height,
            source_name="combined camera trace",
        )
        item.metadata.update(
            {
                "trace_source": "combined",
                "trace_compound": True,
                "trace_detection_ids": [
                    str(detection.get("id")) for detection in detections
                ],
                "trace_detection_count": len(detections),
            }
        )
        return item

    def _create_traced_objects(self, payload: dict[str, Any]) -> None:
        if self._trace_result is None:
            self.show_error("Run object detection before creating vector paths")
            return
        signature = self._trace_result.get("review_signature")
        if signature is not None and not self.controller.review_signature_is_current(
            signature
        ):
            self._clear_trace_preview()
            self.show_error(
                "The honeycomb or bed mapping changed; run object detection again"
            )
            return
        selected = set(str(value) for value in payload.get("selected_ids", []))
        detections = [
            item
            for item in self._trace_result.get("detections", [])
            if str(item.get("id")) in selected
        ]
        if not detections:
            self.show_notice("Select at least one detected outline")
            return
        output_mode = str(payload.get("output_mode", "rounded"))
        purpose = str(payload.get("purpose", "cut"))
        combine = bool(payload.get("combine", False)) and purpose == "cut"
        if purpose == "stock" and len(detections) != 1:
            self.show_notice("Select exactly one outline for the Stock boundary")
            return
        if output_mode == "native" and any(
            detection.get("native_verified") is not True
            or not detection.get("native_path")
            for detection in detections
        ):
            self.show_error(
                "The selected native Trace geometry is not verified; run detection again"
            )
            return
        options = self._trace_result.get("options") or {}
        trace_detail = str(options.get("trace_detail", "full")).strip().lower()
        if trace_detail not in {"full", "outer_silhouette"}:
            trace_detail = "full"
        grid_result = bool(
            options.get("regular_grid", False)
            or self._trace_result.get("grid")
            or any(
                bool((detection.get("diagnostics") or {}).get("grid_normalized"))
                for detection in detections
            )
        )
        orientation_eligible = bool(
            self._trace_result.get("detected") is True
            and purpose == "cut"
            and output_mode == "native"
            and not grid_result
        )
        replaced_count = 0
        try:
            objects = (
                [self._combined_trace_object(detections)]
                if combine
                else [
                    self._trace_detection_to_object(item, output_mode)
                    for item in detections
                ]
            )
            if purpose == "stock":
                objects = [mark_stock_boundary(objects[0])]
            surface = self._trace_result.get("material_surface")
            if isinstance(surface, dict):
                for item in objects:
                    item.metadata["material_surface"] = copy.deepcopy(surface)
            if trace_detail == "outer_silhouette":
                for item in objects:
                    item.metadata["trace_detail"] = trace_detail
            if orientation_eligible and all(
                item.kind in {ObjectKind.PATH, ObjectKind.POLYGON}
                for item in objects
            ):
                artwork_id = f"trace-artwork-{uuid.uuid4().hex}"
                creation_mode = "combined" if combine else "separate"
                member_count = len(objects)
                for member_index, item in enumerate(objects):
                    item.metadata.update(
                        {
                            "trace_orientation_eligible": True,
                            "trace_output_mode": "native",
                            "trace_artwork_id": artwork_id,
                            "trace_artwork_member_index": member_index,
                            "trace_artwork_member_count": member_count,
                            "trace_creation_mode": creation_mode,
                        }
                    )
            replace_previous = bool(payload.get("replace_previous", True))
            previous_trace_ids = [
                item.id
                for item in self.document.objects
                if (
                    is_stock_boundary(item)
                    if purpose == "stock"
                    else "trace_source" in item.metadata
                    and not is_stock_boundary(item)
                )
            ]
            if purpose == "stock":
                create_description = "Create Stock boundary"
                replace_description = "Replace previous Stock boundary"
            else:
                if combine:
                    create_description = "Create combined Trace vector"
                    replace_description = "Replace previous Trace objects with combined vector"
                else:
                    suffix = "" if len(objects) == 1 else "s"
                    create_description = f"Create {len(objects)} traced object{suffix}"
                    replace_description = (
                        "Replace previous Trace objects with "
                        f"{len(objects)} object{suffix}"
                    )
            if replace_previous and previous_trace_ids:
                replaced_count = len(previous_trace_ids)
                command = ReplaceObjectsCommand(
                    self.document,
                    previous_trace_ids,
                    objects,
                    description=replace_description,
                )
            else:
                command = AddObjectsCommand(
                    self.document,
                    objects,
                    description=create_description,
                )
            self.history.execute(command)
            if isinstance(surface, dict):
                self.document.metadata["material_surface"] = copy.deepcopy(surface)
        except Exception as exc:
            self.show_error(f"Could not create traced objects: {exc}")
            return
        self._clear_trace_preview()
        self.workspace.select_objects([item.id for item in objects])
        if purpose == "cut":
            inspector = getattr(self, "inspector_tabs", None)
            select_panel = getattr(inspector, "select_panel", None)
            if callable(select_panel):
                select_panel("transform")
        if purpose == "stock":
            self.show_notice(
                "Created a locked Stock boundary. It is visible for layout, "
                "never included in laser output, and enables the Stock layout "
                "toolbar when artwork is selected."
            )
        elif replaced_count:
            self.show_notice(
                f"Replaced {replaced_count} earlier Trace object"
                f"{'s' if replaced_count != 1 else ''} with {len(objects)} new "
                f"object{'s' if len(objects) != 1 else ''}"
            )
        else:
            self.show_notice(
                f"Created {len(objects)} editable vector object"
                f"{'s' if len(objects) != 1 else ''}"
            )

    @staticmethod
    def _camera_image_area(payload: object) -> Bounds | None:
        if not isinstance(payload, dict):
            return None
        try:
            return Bounds(
                float(payload["x_min"]),
                float(payload["y_min"]),
                float(payload["x_max"]),
                float(payload["y_max"]),
            )
        except (KeyError, TypeError, ValueError):
            return None

    def _camera_image_ready(
        self,
        payload: object,
        *,
        image_area: Bounds | None = None,
        pixels_per_mm: float | None = None,
        source_resolution_multiplier: int = 1,
        fit: bool = False,
    ) -> None:
        image = payload
        if isinstance(payload, dict):
            image = payload.get("image")
            if pixels_per_mm is None:
                pixels_per_mm = payload.get("pixels_per_mm")
            if image_area is None:
                image_area = self._camera_image_area(
                    payload.get("camera_image_area")
                )
        if not isinstance(image, QtGui.QImage) or image.isNull():
            return
        effective_area = (
            self.workspace.workspace_scene.work_area
            if image_area is None
            else image_area
        )
        area_changed = getattr(
            self.workspace,
            "_camera_image_area",
            None,
        ) != effective_area
        self.workspace.set_camera_image(
            image,
            pixels_per_mm=(
                self.runtime.settings.calibration.bed.pixels_per_mm
                * source_resolution_multiplier
                if pixels_per_mm is None
                else pixels_per_mm
            ),
            image_area=image_area,
            source_resolution_multiplier=source_resolution_multiplier,
            focus_frame_metadata=payload.get("focus_frame_metadata") if isinstance(payload, dict) else None,
        )
        if fit or area_changed:
            self.workspace.fit_camera_image()
        self.camera_panel.set_image_updated()
        frame_metadata = payload.get("focus_frame_metadata") if isinstance(payload, dict) else None
        if isinstance(frame_metadata, dict) and frame_metadata.get("approximate_support_preview"):
            self.camera_panel.image_state.setText(
                "APPROXIMATE support-plane preview · probe a broad solid patch, then capture for placement"
            )

    def _camera_image_invalidated(self) -> None:
        had_area = getattr(self, "_trace_detection_area_mm", None) is not None
        E3MainWindow._reset_trace_detection_area(self)
        if had_area:
            self._clear_trace_preview()
        self.workspace.set_camera_image(None)

    def _precision_placement_changed(self, enabled: bool) -> None:
        self.controller.set_precision_placement_enabled(enabled)
        self.controller.release_placement_capture()
        self._sync_precision_placement()
        self._clear_trace_preview()
        self._clear_template_preview(show_message=False)

    def _sync_precision_placement(self) -> None:
        action = self.actions.get("precision_placement")
        if action is None:
            return
        provider = getattr(self.runtime.context, "material_surface_signature", None)
        try:
            surface_signature = provider() if callable(provider) else None
            active = bool(action.isChecked() and self.runtime.context.bed.calibration is not None)
        except Exception as exc:
            surface_signature = ("invalid", str(exc))
            # Invalid material evidence cannot restore grid rounding to a precision review.
            active = bool(action.isChecked() and self.workspace.precision_placement_enabled)
        previous_signature = getattr(self, "_observed_material_surface_signature", surface_signature)
        self._observed_material_surface_signature = surface_signature
        if previous_signature != surface_signature:
            self.controller.release_placement_capture()
            self._clear_trace_preview()
            self._clear_template_preview(show_message=False)
            self._invalidate_generated_job()
            self.workspace.set_camera_image(None)
        self.workspace.set_precision_placement_enabled(active)
        snap = self.actions["snap"]
        blocker = QtCore.QSignalBlocker(snap)
        snap.setChecked(self.workspace.snap_enabled)
        snap.setEnabled(not active)
        del blocker

    def _camera_focus_changed(
        self,
        payload: dict[str, Any],
    ) -> None:
        self.camera_panel.set_focus_result(payload)
        if payload.get("changed"):
            self._clear_template_preview(show_message=False)
            self.show_notice(
                "Camera focus changed. Verify or redo lens and "
                "bed calibration before precision work."
            )

    def _runtime_status(self, status: dict[str, Any]) -> None:
        state = status.get("runtime_state", "unknown")
        camera = status.get("camera")
        machine = status.get("machine")
        machine_profile_id, tool_head_profile_id = (
            E3MainWindow._running_material_profile_ids(self)
        )
        self.material_panel.set_profile_context(
            machine_profile_id,
            tool_head_profile_id,
        )
        self.camera_panel.set_status(camera)
        self.camera_panel.set_calibration_profile(status.get("calibration_profile"))
        self._sync_precision_placement()
        calibration_ready = bool((status.get("bed") or {}).get("calibrated", False))
        self.camera_panel.set_calibration_ready(calibration_ready)
        self.trace_panel.set_calibration_ready(calibration_ready)
        self.template_panel.set_calibration_ready(calibration_ready)
        self._machine_status = dict(machine or {})
        self._machine_ui_state = project_machine_state(
            self._machine_status,
            operation_busy=(
                getattr(self, "_controller_busy", False)
                or getattr(self, "_job_preparation_busy", False)
            ),
        )
        self.trace_panel.set_machine_state(self._machine_ui_state)
        self.machine_panel.set_status(self._machine_status)
        self.runtime_strip.set_status(status)
        if machine:
            self.console_panel.set_status(self._machine_status)
            self.console_panel.set_lines(list(machine.get("log", [])))
            self.job_progress.set_machine_status(machine)
            self.job_progress.set_job_status(machine.get("job"))
        else:
            self.console_panel.set_status(None)
        setup_dialog = self._machine_setup_dialog
        if setup_dialog is not None:
            setup_dialog.set_machine_status(self._machine_status)
        manager_dialog = self._machine_manager_dialog
        if manager_dialog is not None:
            manager_dialog.set_running_status(self._machine_status)
        self._sync_job_preview_machine_gate()
        if state == "running":
            camera_state = f"camera {camera_feed_state(camera)}"
            machine_job = (machine or {}).get("job") or {}
            if (
                machine_job.get("running")
                and machine_job.get("execution_owner") == "pi"
                and machine
                and machine.get("monitor_connected") is False
            ):
                machine_state = "Pi job running · connection lost"
            else:
                machine_state = self._machine_ui_state.connection_text.lower()
            self.runtime_label.setText(f"{camera_state} · {machine_state}")
        else:
            self.runtime_label.setText(f"Runtime {state}")
        if status.get("runtime_error"):
            self.runtime_label.setText(status["runtime_error"])
        self._update_status_bar_layout()
        self._maybe_start_calibration_capture(machine)

    def _maybe_start_calibration_capture(
        self,
        machine: dict[str, Any] | None,
    ) -> None:
        pending = self._pending_calibration_capture
        if (
            pending is None
            or not machine
            or not pending.get("submitted", False)
            or pending.get("started_at") is None
            or not pending.get("program_digest")
        ):
            return
        job = machine.get("job") or {}
        if job.get("running") or job.get("finished_at") is None:
            return
        if str(job.get("name") or "") != str(pending["filename"]):
            return
        if (
            job.get("started_at") != pending["started_at"]
            or str(job.get("program_digest") or "") != pending["program_digest"]
            or self._machine_job_identity(job) == pending.get("baseline_job")
        ):
            return
        if job.get("error") or str(job.get("phase") or "") != "complete":
            self._pending_calibration_capture = None
            return
        self._pending_calibration_capture = None
        tab_index = int(pending["tab_index"])
        capture_action = str(pending["capture_action"])
        QtCore.QTimer.singleShot(
            0,
            lambda: self._open_automatic_calibration_capture(
                tab_index, capture_action
            ),
        )

    @staticmethod
    def _machine_job_identity(job: Any) -> tuple[Any, Any, str, str]:
        payload = job if isinstance(job, dict) else {}
        job_id = payload.get("job_id")
        if isinstance(job_id, str) and job_id:
            return (
                job_id,
                None,
                str(payload.get("program_digest") or ""),
                str(payload.get("name") or ""),
            )
        return (
            payload.get("started_at"),
            payload.get("finished_at"),
            str(payload.get("program_digest") or ""),
            str(payload.get("name") or ""),
        )

    def _job_started(self, job: dict[str, Any]) -> None:
        pending = self._pending_calibration_capture
        if (
            pending is None
            or not pending.get("submitted", False)
            or str(job.get("name") or "") != str(pending.get("filename") or "")
            or job.get("started_at") is None
            or not job.get("program_digest")
        ):
            return
        identity = self._machine_job_identity(job)
        if identity == pending.get("baseline_job"):
            return
        pending["started_at"] = job["started_at"]
        pending["program_digest"] = str(job["program_digest"])
        # A fast controller peer can finish before the queued start callback
        # reaches Qt. Poll once so the matching terminal state is not lost.
        self.controller.poll_status()

    def _open_automatic_calibration_capture(
        self,
        tab_index: int,
        capture_action: str,
    ) -> None:
        if self._closing:
            return
        self.open_machine_setup(
            tab_index,
            automatic_capture=capture_action,
        )

    def _busy_changed(self, busy: bool) -> None:
        self._controller_busy = bool(busy)
        self._sync_busy_indicators()

    def _claim_job_preparation(
        self,
        owner: tuple[str, int],
        label: str,
    ) -> None:
        self._job_preparation_owner = owner
        self._set_job_preparation_busy(True, label)

    def _update_job_preparation(
        self,
        owner: tuple[str, int],
        label: str,
        *,
        completed: int | None = None,
        total: int | None = None,
    ) -> None:
        if self._job_preparation_owner != owner:
            return
        self._set_job_preparation_busy(
            True,
            label,
            completed=completed,
            total=total,
        )

    def _release_job_preparation(self, owner: tuple[str, int]) -> None:
        if self._job_preparation_owner != owner:
            return
        self._job_preparation_owner = None
        self._set_job_preparation_busy(False)

    def _set_authoring_frozen(self, request_id: int, frozen: bool) -> None:
        if frozen:
            if self._authoring_freeze_owner is not None:
                raise RuntimeError("Another project snapshot already owns authoring")
            self._authoring_freeze_owner = request_id
            self._authoring_action_states = {
                key: self.actions[key].isEnabled()
                for key in _AUTHORING_ACTION_KEYS
                if key in self.actions
            }
            for key in self._authoring_action_states:
                self.actions[key].setEnabled(False)
            for widget in (
                self.workspace,
                self.inspector_tabs,
                self.context_bar,
                self.stock_layout_toolbar,
                self.palette,
            ):
                widget.setEnabled(False)
            return
        if self._authoring_freeze_owner != request_id:
            return
        self._authoring_freeze_owner = None
        for key, enabled in self._authoring_action_states.items():
            if key in self.actions:
                if key == "undo":
                    enabled = self.history.can_undo or self.workspace.sketch_draft_active
                elif key == "redo":
                    enabled = self.history.can_redo and not self.workspace.sketch_draft_active
                self.actions[key].setEnabled(enabled)
        self._authoring_action_states = {}
        for widget in (
            self.workspace,
            self.inspector_tabs,
            self.context_bar,
            self.stock_layout_toolbar,
            self.palette,
        ):
            widget.setEnabled(True)

    def _set_job_preparation_busy(
        self,
        busy: bool,
        label: str = "",
        *,
        completed: int | None = None,
        total: int | None = None,
    ) -> None:
        self._job_preparation_busy = bool(busy)
        self._job_preparation_label = str(label) if busy else ""
        self.job_progress.set_preparing(
            busy,
            label or "Preparing exact job preview",
            completed=completed,
            total=total,
        )
        self._update_status_bar_layout()
        self.actions["generate"].setEnabled(not busy)
        ready = self.last_job is not None and not busy
        self.actions["preview_job"].setEnabled(ready)
        self.actions["export_gcode"].setEnabled(ready)
        self._sync_busy_indicators()

    def _sync_generate_controls(self) -> None:
        enabled = self.actions["generate"].isEnabled()
        self.template_panel.set_generate_enabled(enabled)
        self.trace_panel.set_generate_enabled(enabled)

    def _sync_busy_indicators(self) -> None:
        busy = self._controller_busy or self._job_preparation_busy
        self._busy = busy
        self.template_panel.set_busy(busy)
        self.machine_panel.set_busy(busy)
        self.runtime_strip.set_busy(busy)
        self.console_panel.set_busy(busy)
        self._machine_ui_state = project_machine_state(
            self._machine_status,
            operation_busy=busy,
        )
        self.trace_panel.set_machine_state(self._machine_ui_state)
        self._sync_job_preview_machine_gate()
        if self._job_preparation_busy:
            self.statusBar().showMessage(
                self._job_preparation_label or "Preparing exact job preview…"
            )
        else:
            self.statusBar().showMessage(
                "Working…" if self._controller_busy else "",
                0 if self._controller_busy else 1000,
            )

    def _sync_job_preview_machine_gate(
        self,
        dialog: JobPreviewDialog | None = None,
    ) -> None:
        target = dialog or self._job_preview_dialog
        if target is None:
            return
        state = project_machine_state(
            self._machine_status,
            operation_busy=self._controller_busy or self._job_preparation_busy,
        )
        reason = (
            job_start_block_reason(
                self._machine_status, powered=target.requires_laser_output,
            ) if state.can_start_job else state.blocked_reason("START JOB")
        )
        target.set_run_enabled(state.can_start_job and not reason, reason)


    def _refresh_machine_selector(self, selected_id: str | None = None) -> None:
        if not hasattr(self, "machine_selector"):
            return
        registry = self.runtime.machine_registry
        next_launch_id = registry.active_machine_id
        target_id = selected_id or next_launch_id
        running_identity = self.runtime.context.machine_identity
        self._updating_machine_selector = True
        try:
            self.machine_selector.clear()
            selected_index = 0
            for index, machine in enumerate(registry.machines()):
                badges: list[str] = []
                if machine.id == self.runtime.running_machine_id:
                    if machine.name == running_identity.machine_name:
                        badges.append("running")
                    else:
                        badges.append(
                            f"running as {running_identity.machine_name}"
                        )
                if machine.id == next_launch_id:
                    badges.append("next launch")
                suffix = f" ({', '.join(badges)})" if badges else ""
                self.machine_selector.addItem(machine.name + suffix, machine.id)
                if machine.id == target_id:
                    selected_index = index
            self.machine_selector.setCurrentIndex(selected_index)
            self.machine_selector.setToolTip(
                "Select the saved machine E3 should use on its next launch. "
                "Use Manage Machines to edit controller, work-area, laser, camera, "
                "and calibration bindings."
            )
        finally:
            self._updating_machine_selector = False

    @QtCore.Slot(int)
    def _machine_selector_activated(self, index: int) -> None:
        if self._updating_machine_selector or index < 0:
            return
        machine_id = self.machine_selector.itemData(index)
        if not machine_id:
            return
        try:
            self.runtime.machine_registry.set_active(str(machine_id))
            machine = self.runtime.machine_registry.get_machine(str(machine_id))
        except Exception as exc:
            QtWidgets.QMessageBox.warning(self, "Machine selection", str(exc))
            self._refresh_machine_selector()
            return
        self._refresh_machine_selector(str(machine_id))
        self.statusBar().showMessage(
            f"{machine.name} selected for the next E3 launch. "
            "The running controller was not changed.",
            8000,
        )

    def open_machine_manager(
        self,
        *,
        focus_honeycomb_span: bool = False,
        focus_target: str | None = None,
    ) -> None:
        dialog = MachineManagerDialog(self.runtime, self)
        self._machine_manager_dialog = dialog
        if self._machine_status:
            dialog.set_running_status(self._machine_status)
        dialog.registryChanged.connect(self._refresh_machine_selector)
        try:
            if focus_honeycomb_span:
                focus_target = "honeycomb_span"
            if focus_target is not None:
                QtCore.QTimer.singleShot(
                    0,
                    lambda: dialog.focus_navigation_target(focus_target),
                )
            dialog.exec()
        finally:
            self._machine_manager_dialog = None
            self._refresh_machine_selector()

    def open_machine_setup(
        self,
        tab_index: int = 0,
        *,
        automatic_capture: str | None = None,
        navigation_target: str | None = None,
    ) -> None:
        focus_workspace = getattr(self, "focus_workspace", None)
        if focus_workspace is not None and focus_workspace.coordinator.mutation_busy:
            self.statusBar().showMessage("Wait for the Z operation to finish before opening Machine Setup.")
            return
        existing = self._machine_setup_dialog
        if existing is not None:
            existing.tabs.setCurrentIndex(int(tab_index))
            if navigation_target is not None:
                QtCore.QTimer.singleShot(
                    0,
                    lambda: existing.focus_navigation_target(navigation_target),
                )
            if automatic_capture is not None:
                capture = getattr(existing, automatic_capture)
                QtCore.QTimer.singleShot(0, capture)
            existing.show()
            existing.raise_()
            existing.activateWindow()
            return
        was_live = self.camera_panel.live_enabled()
        dialog = None
        if focus_workspace is not None:
            focus_workspace.set_suspended(True)
        try:
            self.controller.set_live_camera(False)
            dialog = MachineSetupDialog(
                self.runtime,
                self,
                navigation_only=navigation_target is not None,
                controller_operation_scope=self.controller.controller_worker_scope,
                controller=self.controller,
            )
            self._machine_setup_dialog = dialog
            if self._machine_status:
                dialog.set_machine_status(self._machine_status)
            dialog.tabs.setCurrentIndex(tab_index)
            if navigation_target is not None:
                QtCore.QTimer.singleShot(
                    0,
                    lambda: dialog.focus_navigation_target(navigation_target),
                )
            dialog.calibrationChanged.connect(self.controller.poll_status)
            dialog.calibrationChanged.connect(self.controller.calibration_changed)
            dialog.calibrationChanged.connect(self._calibration_project_frame_changed)
            # Build the Preview only after the modal Setup event loop has unwound.
            # Constructing it synchronously from accept() can strand the first render
            # behind the closing modal dialog.
            dialog.registrationJobPrepared.connect(
                self._load_fine_registration_job,
                QtCore.Qt.ConnectionType.QueuedConnection,
            )
            dialog.validationJobPrepared.connect(
                self._load_fine_registration_job,
                QtCore.Qt.ConnectionType.QueuedConnection,
            )
            self.controller.set_calibration_review_active(True)
            if automatic_capture is not None:
                capture = getattr(dialog, automatic_capture)
                QtCore.QTimer.singleShot(0, capture)
            dialog.exec()
        finally:
            if dialog is not None:
                dialog.shutdown_focus_workspace(force=self._close_requested)
                if self._machine_setup_dialog is dialog:
                    self._machine_setup_dialog = None
                dialog.deleteLater()
            self.controller.set_calibration_review_active(False)
            if not self._close_requested:
                self.controller.set_live_camera(was_live, self.camera_panel.refresh_interval_ms())
                if focus_workspace is not None:
                    focus_workspace.set_suspended(False)
                self.controller.poll_status()

    def _reconcile_pristine_project_frame(self) -> bool:
        """Move only a disposable empty project into the current coordinate frame."""

        if (
            self.project_path is not None
            or self.document.objects
            or not self.history.is_clean
        ):
            return False
        replacement = self._new_document()
        current_frame = (
            self.document.coordinate_space,
            self._work_area_signature(self.document.work_area),
        )
        replacement_frame = (
            replacement.coordinate_space,
            self._work_area_signature(replacement.work_area),
        )
        if current_frame == replacement_frame:
            return False
        self._invalidate_generated_job()
        self.document = replacement
        E3MainWindow._reset_trace_detection_area(self)
        self.active_layer_id = self.document.active_layer_id
        self.history.clear()
        self.history.mark_clean()
        self._clear_trace_preview()
        self._clear_template_preview(show_message=False)
        self._refresh_document()
        if self.document.coordinate_space is CoordinateSpace.HONEYCOMB_LOCAL:
            self.show_notice(
                "Updated the empty project to the detected honeycomb X0 Y0 frame "
                f"({self.document.work_area.width:g} × "
                f"{self.document.work_area.height:g} mm)"
            )
        else:
            self.show_notice(
                "Returned the empty project to machine coordinates because no "
                "honeycomb reference is current"
            )
        return True

    def _calibration_project_frame_changed(self) -> None:
        """Reconcile prepared work and a pristine project with a new fixture pose."""

        if not self._reconcile_pristine_project_frame():
            self._invalidate_generated_job()

    def _calibration_review_evidence_invalidated(self) -> None:
        """Remove camera evidence whose coordinates belonged to the old map/pose."""

        E3MainWindow._reset_trace_detection_area(self)
        self._active_trace_request_id = None
        self._trace_raster_preview_images = {}
        self._trace_raster_preview_area = None
        self._trace_raster_preview_signature = None
        self._trace_result = None
        self._template_match_result = None
        self.workspace.clear_trace_preview()
        self.workspace.clear_template_preview()
        if hasattr(self, "trace_panel"):
            self.trace_panel.clear_result()
        if hasattr(self, "template_panel"):
            self.template_panel.set_busy(False)
            self.template_panel.clear_placement()
            self.template_panel.set_match_message(
                "Camera alignment changed. Run template alignment again."
            )

    def _load_fine_registration_job(self, registration_job: Any) -> None:
        source_job = registration_job.program
        registration_spot_offset_mm = (
            float(self.runtime.settings.laser.spot_offset_x_mm),
            float(self.runtime.settings.laser.spot_offset_y_mm),
        )
        plan = getattr(source_job, "plan", None) or build_job_plan(
            source_job.text,
            power_max=self.runtime.settings.laser.power_max,
            default_feed_mm_min=self.runtime.settings.laser.travel_feed_mm_min,
            start_position=self._planned_job_start_position(),
        )
        if isinstance(source_job, ProjectJob):
            job = source_job
            job.plan = plan
            job.coordinate_space = CoordinateSpace.MACHINE
            job.coordinate_frame_signature = None
            job.execution_signature = None
            job.guarded_output_polygon_mm = getattr(
                registration_job,
                "guarded_output_polygon_mm",
                None,
            )
        else:
            job = ProjectJob(
                text=source_job.text,
                bounds_mm=source_job.bounds_mm,
                cut_length_mm=source_job.cut_length_mm,
                travel_length_mm=source_job.travel_length_mm,
                estimated_seconds=plan.total_seconds,
                path_count=source_job.path_count,
                point_count=source_job.point_count,
                plan=plan,
                spot_offset_mm=registration_spot_offset_mm,
                coordinate_space=CoordinateSpace.MACHINE,
            )
        job.spot_offset_mm = registration_spot_offset_mm
        exact_powered = plan.powered
        mode = (
            f"powered at {registration_job.power_percent:g}%"
            if exact_powered
            else "laser power 0%"
        )
        display_name = str(
            getattr(registration_job, "display_name", "Fine registration")
        )
        self._invalidate_generated_job()
        automatic_captures = {
            "Base bed mapping": (2, "capture_base_bed_mapping"),
            "Surface height calibration": (2, "capture_surface_height_evidence"),
            "Fine registration": (3, "capture_fine_registration"),
            "Dense local correction": (3, "capture_dense_calibration"),
            "Accuracy validation": (4, "capture_accuracy_validation"),
            "Dense mesh validation": (4, "capture_dense_validation"),
            "Dense mesh confirmation": (4, "capture_dense_confirmation"),
        }
        capture = automatic_captures.get(display_name)
        self._pending_calibration_capture = (
            {
                "filename": str(registration_job.filename),
                "tab_index": capture[0],
                "capture_action": capture[1],
                "submitted": False,
                "baseline_job": None,
            }
            if exact_powered and capture is not None
            else None
        )
        self._job_request_id += 1
        request_id = self._job_request_id
        self._install_generated_job(
            request_id,
            {
                "job": job,
                "prepared": prepare_job_preview(plan),
                "filename": registration_job.filename,
                "powered": exact_powered,
                "revision": self.document.revision,
                "work_area": self._work_area_signature(
                    self.runtime.settings.machine.work_area
                ),
                "coordinate_frame_signature": None,
                "frame": not exact_powered,
                "summary": (
                    f"{display_name} · {len(registration_job.targets)} crosses · "
                    f"{mode} · bounds X{job.bounds_mm[0]:.2f}..{job.bounds_mm[2]:.2f} "
                    f"Y{job.bounds_mm[1]:.2f}..{job.bounds_mm[3]:.2f}"
                ),
                "notice": (
                    f"{display_name} job loaded. Review the G-code preview and "
                    "run the prepared job when ready."
                ),
            },
        )

    def show_notice(self, message: str) -> None:
        self.statusBar().showMessage(message, 7000)

    def open_live_monitor(self) -> None:
        from .live_monitor import LiveMonitorWindow

        monitor = getattr(self, "_live_monitor_window", None)
        if monitor is None:
            monitor = LiveMonitorWindow(self.runtime.context.camera, self)
            monitor.destroyed.connect(
                lambda: setattr(self, "_live_monitor_window", None)
            )
            self._live_monitor_window = monitor
        monitor.show()
        monitor.raise_()
        monitor.activateWindow()

    def show_error(self, message: str) -> None:
        self.statusBar().showMessage(message, 10000)
        QtWidgets.QMessageBox.critical(self, "E3 Positioning System", message)

    def show_camera_error(self, message: str) -> None:
        """Acknowledge one latched camera fault without recurring focus theft."""
        self.statusBar().showMessage(message.split("\n", 1)[0], 15000)
        QtWidgets.QMessageBox.warning(
            self,
            "Camera unavailable",
            message,
            QtWidgets.QMessageBox.StandardButton.Ok,
        )

    def show_camera_mapping_required(self, payload: dict[str, Any]) -> None:
        """Explain a calibration block without misreporting the camera source."""
        camera_online = payload.get("camera_online") is True
        setup_tab = 2 if payload.get("setup_tab") == 2 else 1
        reasons = [str(reason) for reason in payload.get("reasons", []) if reason]
        details = "; ".join(reasons) or "The saved bed map is not current"
        if setup_tab == 1:
            recovery = (
                "Open Machine Setup at Lens, complete an accepted lens solve, then "
                "continue to Bed mapping and use Fresh automatic base mapping."
            )
        else:
            recovery = (
                "Open Machine Setup at Bed mapping and use Fresh automatic base "
                "mapping."
            )
        status = (
            "Camera is online; the corrected overlay needs a new bed map."
            if camera_online
            else "The corrected overlay needs a new bed map."
        )
        self.statusBar().showMessage(status, 15000)
        if not camera_online:
            return
        choice = QtWidgets.QMessageBox.question(
            self,
            "Bed mapping required",
            f"{status}\n\n{recovery} No coordinate entry is required.\n\n"
            f"Details: {details}",
            (
                QtWidgets.QMessageBox.StandardButton.Open
                | QtWidgets.QMessageBox.StandardButton.Cancel
            ),
            QtWidgets.QMessageBox.StandardButton.Open,
        )
        if choice == QtWidgets.QMessageBox.StandardButton.Open:
            QtCore.QTimer.singleShot(
                0,
                lambda setup_tab=setup_tab: self.open_machine_setup(setup_tab),
            )

    def show_camera_overlay_error(self, message: str) -> None:
        """Report corrected-view processing separately from camera ownership."""
        self.statusBar().showMessage(message.split("\n", 1)[0], 15000)
        QtWidgets.QMessageBox.warning(
            self,
            "Corrected overlay unavailable",
            message,
            QtWidgets.QMessageBox.StandardButton.Ok,
        )

    def show_about(self) -> None:
        QtWidgets.QMessageBox.about(
            self,
            "About E3 Positioning System",
            "<h2>E3 Positioning System</h2>"
            f"<p>{self._application_identity}</p>"
            "<p>Native camera-assisted laser design and control workspace for the "
            "Ender-3 S1 Pro, Creality Falcon controller and Logitech C920.</p>"
            "<p>This is an original interface built on the existing E3 calibrated "
            "camera, G-code and guarded machine-control core.</p>",
        )

    def _confirm_discard_changes(self) -> bool:
        self._commit_project_numeric_edit()
        if self.history.is_clean:
            return True
        answer = QtWidgets.QMessageBox.question(
            self,
            "Unsaved changes",
            "Save changes to the current project?",
            QtWidgets.QMessageBox.StandardButton.Save
            | QtWidgets.QMessageBox.StandardButton.Discard
            | QtWidgets.QMessageBox.StandardButton.Cancel,
            QtWidgets.QMessageBox.StandardButton.Save,
        )
        if answer == QtWidgets.QMessageBox.StandardButton.Cancel:
            return False
        if answer == QtWidgets.QMessageBox.StandardButton.Save:
            return self.save_project()
        return True

    def _update_title(self) -> None:
        filename = self.project_path.name if self.project_path else self.document.name
        self.setWindowTitle(
            application_window_title(filename, dirty=not self.history.is_clean)
        )

    def _available_geometry(self) -> QtCore.QRect:
        screen = self.screen() or QtGui.QGuiApplication.primaryScreen()
        if screen is None:
            return QtCore.QRect(0, 0, 1280, 720)
        return screen.availableGeometry()

    def _ensure_window_visible(self, reset_size: bool = False) -> None:
        if self.isMaximized() or self.isFullScreen():
            return

        available = self._available_geometry()
        margin_x = 40
        margin_y = 50
        maximum_width = max(900, available.width() - margin_x)
        maximum_height = max(600, available.height() - margin_y)

        if reset_size:
            width = min(1320, maximum_width)
            height = min(820, maximum_height)
        else:
            width = min(max(self.width(), self.minimumWidth()), maximum_width)
            height = min(max(self.height(), self.minimumHeight()), maximum_height)

        self.resize(width, height)

        frame = self.frameGeometry()
        if not available.contains(frame):
            frame.moveCenter(available.center())
            if frame.left() < available.left():
                frame.moveLeft(available.left())
            if frame.top() < available.top():
                frame.moveTop(available.top())
            if frame.right() > available.right():
                frame.moveRight(available.right())
            if frame.bottom() > available.bottom():
                frame.moveBottom(available.bottom())
            self.move(frame.topLeft())

    def _toggle_maximized(self) -> None:
        if self.isMaximized():
            self.showNormal()
            QtCore.QTimer.singleShot(0, self._ensure_window_visible)
        else:
            self.showMaximized()

    def resizeEvent(self, event: QtGui.QResizeEvent) -> None:
        super().resizeEvent(event)
        if hasattr(self, "safety_toolbar"):
            self._update_chrome_toolbar_layout()
        if hasattr(self, "job_progress"):
            self._update_status_bar_layout()

    def _update_status_bar_layout(self) -> None:
        """Preserve job progress and temporary messages before compact details."""

        status_bar = self.statusBar()
        temporary_message = status_bar.currentMessage()
        detail_labels = (
            self.direct_edit_label,
            self.cursor_label,
            self.selection_label,
        )
        progress_width = self.job_progress.minimumWidth()
        progress_bar = self.job_progress.currentWidget()
        if isinstance(progress_bar, QtWidgets.QProgressBar):
            progress_width = max(
                progress_width,
                progress_bar.fontMetrics().horizontalAdvance(
                    progress_bar.format()
                )
                + 8,
            )
        self.job_progress.setMaximumWidth(
            progress_width
            if temporary_message
            else self._job_progress_maximum_width
        )
        message_width = 0
        if temporary_message:
            message_width = (
                status_bar.fontMetrics().horizontalAdvance(temporary_message)
                + _STATUS_MESSAGE_PADDING
            )
        required_width = progress_width + _STATUS_LAYOUT_RESERVE + message_width
        show_runtime = (
            required_width + self.runtime_label.sizeHint().width()
            <= self.width()
        )
        self.runtime_label.setVisible(show_runtime)
        if show_runtime:
            required_width += self.runtime_label.sizeHint().width()

        show_zoom = (
            required_width + self.zoom_label.sizeHint().width() <= self.width()
        )
        self.zoom_label.setVisible(show_zoom)
        if show_zoom:
            required_width += self.zoom_label.sizeHint().width()

        show_details = (
            not temporary_message
            and required_width
            + sum(label.sizeHint().width() for label in detail_labels)
            <= self.width()
        )
        for label in detail_labels:
            label.setVisible(show_details)
        tooltip_lines: list[str] = []
        if (
            temporary_message
            and required_width > self.width()
        ):
            tooltip_lines.append(temporary_message)
        if not show_runtime:
            tooltip_lines.append(f"Runtime: {self.runtime_label.text()}")
        status_bar.setToolTip("\n".join(tooltip_lines))

    def _update_chrome_toolbar_layout(self, *, force: bool = False) -> None:
        """Keep STOP inline on wide screens and guaranteed visible on narrow ones."""

        own_row = self.width() < _PRIMARY_CONTROLS_INLINE_WIDTH
        if not force and own_row == self._safety_on_own_row:
            return
        self.removeToolBarBreak(self.safety_toolbar)
        if own_row:
            self.insertToolBarBreak(self.safety_toolbar)
        self._safety_on_own_row = own_row

    def _reset_window_size(self) -> None:
        settings = desktop_preferences()
        settings.remove("mainWindow/geometry-v7")
        settings.remove("mainWindow/geometry-v6")
        settings.remove("mainWindow/geometry-v5")
        settings.remove("mainWindow/geometry-v4")
        settings.remove("mainWindow/geometry-v3")
        self.showNormal()
        self._ensure_window_visible(reset_size=True)

    def _reset_workspace_layout(self) -> None:
        settings = desktop_preferences()
        settings.remove("mainWindow/state-v7")
        settings.remove("mainWindow/state-v6")
        settings.remove("mainWindow/state-v5")
        settings.remove("mainWindow/state-v4")
        settings.remove("mainWindow/state-v3")
        settings.remove("mainWindow/inspector-tab-v7")
        settings.remove("mainWindow/inspector-tab-v6")
        settings.remove("mainWindow/inspector-tab-v5")
        settings.remove("mainWindow/inspector-tab-v4")
        settings.remove("mainWindow/inspector-tab-v3")
        settings.remove("mainWindow/job-tab-v6")
        settings.remove("mainWindow/job-tab-v5")
        self.restoreState(self._default_window_state, 7)
        self.inspector_tabs.setCurrentIndex(0)
        self.layer_dock.show()
        self.layer_dock.raise_()
        self.console_dock.hide()
        # The captured default predates responsive toolbar breaks. Recompute
        # the non-hideable primary-control row after restoring those dock bytes
        # so compact Reset Layout cannot clip software STOP.
        self._update_chrome_toolbar_layout(force=True)
        self._update_status_bar_layout()
        self.show_notice("Workspace layout reset")

    def _restore_window_state(self) -> None:
        settings = desktop_preferences()
        geometry = settings.value("mainWindow/geometry-v7")
        if geometry is None:
            geometry = settings.value("mainWindow/geometry-v6")
        if geometry is None:
            geometry = settings.value("mainWindow/geometry-v5")
        if geometry is None:
            geometry = settings.value("mainWindow/geometry-v4")
        if geometry is None:
            geometry = settings.value("mainWindow/geometry-v3")
        # Dock topology changed in v7. Deliberately do not restore opaque v6
        # dock bytes, which would recreate the removed bottom panel row.
        state = settings.value("mainWindow/state-v7")
        restored_geometry = bool(geometry and self.restoreGeometry(geometry))
        if state:
            self.restoreState(state, 7)
        # The runtime authority and software-stop control are intentionally not
        # user-hideable, including when an older saved layout says otherwise.
        self.safety_toolbar.show()
        self.safety_toolbar.toggleViewAction().setEnabled(False)
        inspector_index = int(
            settings.value(
                "mainWindow/inspector-tab-v6",
                settings.value("mainWindow/inspector-tab-v5", 0),
            )
        )
        inspector_index = int(
            settings.value("mainWindow/inspector-tab-v7", inspector_index)
        )
        if hasattr(self, "inspector_tabs"):
            self.inspector_tabs.setCurrentIndex(
                max(0, min(inspector_index, self.inspector_tabs.count() - 1))
            )
        self._update_chrome_toolbar_layout(force=True)
        self._ensure_window_visible(reset_size=not restored_geometry)

    def _save_window_state(self) -> None:
        settings = desktop_preferences()
        settings.setValue("mainWindow/geometry-v7", self.saveGeometry())
        settings.setValue("mainWindow/state-v7", self.saveState(7))
        if hasattr(self, "inspector_tabs"):
            settings.setValue(
                "mainWindow/inspector-tab-v7",
                self.inspector_tabs.currentIndex(),
            )

    def _prepare_close_request(
        self,
        *,
        before_shutdown_cleanup: Callable[[], None] | None = None,
    ) -> bool:
        if self._close_requested:
            return True
        if not self._confirm_discard_changes():
            return False
        # Installer creation is not teardown. Windows may take longer than our
        # entire shutdown budget to start an external executable. Complete that
        # handoff before committing Close or arming the process-exit watchdog.
        # An exception here leaves the running desktop available to report it.
        if before_shutdown_cleanup is not None:
            before_shutdown_cleanup()
        self._close_requested = True
        shutdown_deadline = time.monotonic() + DESKTOP_SHUTDOWN_TIMEOUT_SECONDS
        # Arm the production process boundary before any service or worker
        # cleanup can block. Unit-created windows have no watchdog connection.
        self.shutdownStarted.emit(shutdown_deadline)
        self._save_window_state()
        self._cancel_job_preparation("Application is closing")
        self._cancel_job_render()
        self._invalidate_generated_job(cancel_preparation=False)
        focus_workspace = getattr(self, "focus_workspace", None)
        if focus_workspace is not None:
            focus_workspace.shutdown(force=True)
        machine_setup_dialog = getattr(self, "_machine_setup_dialog", None)
        if machine_setup_dialog is not None:
            try:
                machine_setup_dialog.begin_shutdown()
            except Exception:
                LOGGER.exception("Could not cancel Machine Setup during shutdown")
        self.controller.begin_shutdown(shutdown_deadline)
        return True

    def closeEvent(self, event: QtGui.QCloseEvent) -> None:
        if self._closing:
            event.accept()
            return
        if not self._prepare_close_request():
            event.ignore()
            return
        self._closing = True
        self.statusBar().showMessage("Closing E3…")
        self.controller.stop(deadline=self.controller.begin_shutdown())
        event.accept()

    def _background_tasks_drained(self) -> None:
        if getattr(self, "_e3_update_idle_handoff", None) is not None:
            return
        if self._close_requested and not self._closing:
            QtCore.QTimer.singleShot(0, self.close)
