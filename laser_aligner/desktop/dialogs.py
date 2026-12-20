from __future__ import annotations

import weakref
from typing import Any

from .qt import require_qt

QtCore, _QtGui, QtWidgets = require_qt()


class WorkAreaDialog(QtWidgets.QDialog):
    """Keep dialog actions on the monitor while the contents can scroll."""

    def __init__(self, parent, width: int, height: int):
        super().__init__(parent)
        self._work_screen = parent.screen() if parent is not None else self.screen()
        self._area_connection = self._work_screen.availableGeometryChanged.connect(self._fit_work_area)
        self._watching_window = False
        self.resize(QtCore.QSize(width, height).boundedTo(self._client_limit()))

    def _available_geometry(self):
        return self._work_screen.availableGeometry()

    def _client_limit(self):
        # Qt reports logical pixels excluding the taskbar. Allow for the native
        # title bar and borders before the first framed window is available.
        frame = self.frameGeometry().size() - self.size()
        reserve = (frame + QtCore.QSize(12, 12)).expandedTo(QtCore.QSize(32, 60))
        return self._available_geometry().size() - reserve

    def showEvent(self, event):
        super().showEvent(event)
        if not self._watching_window:
            self.windowHandle().screenChanged.connect(self._screen_changed)
            self._watching_window = True
        self._fit_work_area()

    def _screen_changed(self, screen):
        if screen is None or screen is self._work_screen:
            return
        # A disconnected monitor may already have lost its QScreen object.
        QtCore.QObject.disconnect(self._area_connection)
        self._work_screen = screen
        self._area_connection = screen.availableGeometryChanged.connect(self._fit_work_area)
        self._fit_work_area()

    def _fit_work_area(self):
        if self.isMaximized():
            return
        self.resize(self.size().boundedTo(self._client_limit()))
        area = self._available_geometry()
        frame = self.frameGeometry()
        if not area.contains(frame):
            frame.moveCenter(area.center())
            self.move(frame.topLeft())

    @staticmethod
    def scrollable_body(content):
        scroll = QtWidgets.QScrollArea()
        scroll.setFrameShape(QtWidgets.QFrame.Shape.NoFrame)
        scroll.setWidgetResizable(True)
        scroll.setWidget(content)
        return scroll


class ConfirmationButtonColorFilter(QtCore.QObject):
    """Tag dialog answers by their Qt role, independently of the default button."""

    def eventFilter(self, watched: Any, event: Any) -> bool:  # noqa: N802
        if event.type() == QtCore.QEvent.Type.Show and isinstance(
            watched, (QtWidgets.QMessageBox, QtWidgets.QDialogButtonBox)
        ):
            for button in watched.buttons():
                role = watched.buttonRole(button)
                roles = type(watched).ButtonRole
                standard = type(watched).StandardButton
                answer = ""
                if role == roles.YesRole:
                    answer = "yes"
                elif role == roles.NoRole:
                    answer = "no"
                elif watched.standardButton(button) == standard.Cancel:
                    answer = "cancel"
                if button.property("confirmationAnswer") != answer:
                    button.setProperty("confirmationAnswer", answer)
                    button.style().unpolish(button)
                    button.style().polish(button)
                    button.update()
        return False


def install_confirmation_button_colors(application: Any) -> ConfirmationButtonColorFilter:
    """Retain one application-wide filter for static and custom dialog APIs."""
    existing = application.property("e3ConfirmationButtonColorFilter")
    if isinstance(existing, ConfirmationButtonColorFilter):
        return existing
    event_filter = ConfirmationButtonColorFilter(application)
    application.installEventFilter(event_filter)
    application.setProperty("e3ConfirmationButtonColorFilter", event_filter)
    return event_filter


class ModalDialogFirstPaintFilter(QtCore.QObject):
    """Schedule one bounded repaint after a modal message box is exposed."""

    repaintScheduled = QtCore.Signal(object)
    repaintCompleted = QtCore.Signal(object)

    def eventFilter(self, watched: Any, event: Any) -> bool:  # noqa: N802
        if (
            event.type() == QtCore.QEvent.Type.Show
            and isinstance(watched, QtWidgets.QMessageBox)
            and watched.isModal()
        ):
            dialog_ref = weakref.ref(watched)
            self.repaintScheduled.emit(watched)
            QtCore.QTimer.singleShot(
                0,
                lambda dialog_ref=dialog_ref: self._repaint_dialog(dialog_ref),
            )
        return False

    def _repaint_dialog(self, dialog_ref: Any) -> None:
        dialog = dialog_ref()
        if dialog is None or not dialog.isVisible():
            return
        dialog.ensurePolished()
        for child in dialog.findChildren(QtWidgets.QWidget):
            child.ensurePolished()
            child.update()
        dialog.updateGeometry()
        dialog.update()
        dialog.repaint()
        self.repaintCompleted.emit(dialog)


def install_modal_dialog_first_paint_fix(application: Any) -> ModalDialogFirstPaintFilter:
    """Install and retain the shared modal-message first-paint workaround."""

    existing = application.property("e3ModalDialogFirstPaintFilter")
    if isinstance(existing, ModalDialogFirstPaintFilter):
        return existing
    event_filter = ModalDialogFirstPaintFilter(application)
    application.installEventFilter(event_filter)
    application.setProperty("e3ModalDialogFirstPaintFilter", event_filter)
    return event_filter


__all__ = ["ModalDialogFirstPaintFilter", "WorkAreaDialog", "install_modal_dialog_first_paint_fix"]
