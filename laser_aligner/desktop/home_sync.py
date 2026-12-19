"""Desktop lifecycle for the Pi's shared camera calibration."""

from __future__ import annotations

import os
import threading
from pathlib import Path

from ..deployment import user_state_root
from ..home_sync import HomeSync
from .qt import require_qt

QtCore, _, QtWidgets = require_qt()


class HomeSyncMonitor(QtCore.QObject):
    """Refresh once before runtime construction. Never swap a live bed map."""

    _result = QtCore.Signal(str)
    _selection = QtCore.Signal(str)

    def __init__(self) -> None:
        super().__init__()
        self._sync: HomeSync | None = None
        self._message = ""
        self._stopped = False
        self._busy = False
        self._timer = QtCore.QTimer(self)
        self._timer.setSingleShot(True)
        self._timer.setInterval(10_000)
        self._timer.timeout.connect(self._poll)
        self._result.connect(self._finished, QtCore.Qt.ConnectionType.QueuedConnection)

    def prepare(self, config: Path) -> None:
        # The packaged launcher passes --config even for normal relaunches.
        root = user_state_root()
        if os.getenv("E3_DEV_TEST") or config != root / "config/network-local.json":
            return
        self._sync = HomeSync(root)
        self._message = self._sync.startup()

    def install(self, window: QtWidgets.QMainWindow) -> None:
        from ..state_scope import installed_home_choice

        choice = installed_home_choice()
        if self._sync is not None and choice is not None and (choice[1] or not self._sync.enabled):
            label = "Return to previous setup…" if choice[1] else "Load Home from Pi…"
            self.setParent(window)
            self._window = window
            self._switch_action = window.help_menu.addAction(label)
            self._switch_action.triggered.connect(lambda: self._switch(window, choice[1]))
            self._selection.connect(self._selected, QtCore.Qt.ConnectionType.QueuedConnection)
            window.shutdownStarted.connect(self.stop)
        if self._sync is None or not (self._sync.enabled or self._message):
            return
        self.setParent(window)
        self._window = window
        self._action = window.help_menu.addAction("Pi calibration…")
        self._action.triggered.connect(self._show_status)
        window.shutdownStarted.connect(self.stop)
        QtWidgets.QApplication.instance().aboutToQuit.connect(self.stop)
        if self._sync.enabled:
            window.controller.home_sync_enabled = True
            self._timer.start()
        self._notify()

    def _switch(self, window, current_home):
        prompt = ("Return to the previous machine on the next launch?" if current_home else
                  "Load the Home machine and calibration for the next launch? "
                  "Your current settings and materials will stay in the previous setup.")
        buttons = QtWidgets.QMessageBox.StandardButton
        if QtWidgets.QMessageBox.question(window, "E3 Home", prompt, buttons.Yes | buttons.No, buttons.No) == buttons.Yes:
            self._run_switch()

    def _run_switch(self, address=""):
        from ..home_setup import switch_home
        from .first_run import _home_broadcasts

        self._switch_action.setEnabled(False)
        broadcasts = _home_broadcasts()
        completed = self._selection

        def select():
            try:
                message = switch_home(broadcasts=broadcasts, address=address)
            except Exception:
                message = "Home setup could not finish. Reopen E3 to try again."
            try:
                completed.emit(message)
            except RuntimeError:
                pass  # Already closed.

        threading.Thread(target=select, name="E3 Home setup", daemon=True).start()

    def _selected(self, message):
        from ..home_setup import NO_HOME

        if not self._stopped:
            self._switch_action.setEnabled(True)
            if message == NO_HOME:
                address, accepted = QtWidgets.QInputDialog.getText(self._window, "E3 Home", NO_HOME)
                if accepted:
                    self._run_switch(address.strip())
                return
            QtWidgets.QMessageBox.information(self._window, "E3 Home", message)

    def stop(self) -> None:
        # Never wait for a network operation during controller shutdown.
        self._stopped = True
        self._timer.stop()

    def _poll(self) -> None:
        if self._stopped or self._busy:
            return
        self._timer.stop()
        self._busy = True
        poll = self._sync.poll
        finished = self._result

        def run() -> None:
            try:
                message = poll()
            except Exception:
                # Do not put network responses, credentials or local paths in the UI.
                message = "Could not check Pi calibration. Check the Home connection. E3 will retry."
            try:
                finished.emit(message)
            except RuntimeError:
                pass  # The window was destroyed while the Pi was responding.

        threading.Thread(target=run, name="E3 Pi calibration", daemon=True).start()

    def _finished(self, message: str) -> None:
        self._busy = False
        if self._stopped:
            return
        if message != self._message:
            if self._message and self._window.statusBar().currentMessage() == self._message:
                self._window.statusBar().clearMessage()
            self._message = message
            self._notify()
        self._timer.start()

    def _notify(self) -> None:
        self._action.setStatusTip(self._message)
        if self._message:
            self._window.statusBar().showMessage(self._message, 15_000)

    def _show_status(self) -> None:
        if self._stopped:
            return
        self._timer.stop()
        box = QtWidgets.QMessageBox(self._window)
        box.setWindowTitle("Pi calibration")
        box.setTextFormat(QtCore.Qt.TextFormat.PlainText)
        box.setText(self._message or "E3 checks the Pi for calibration changes every 10 seconds.")
        box.setStandardButtons(QtWidgets.QMessageBox.StandardButton.Close)
        box.setDefaultButton(QtWidgets.QMessageBox.StandardButton.Close)
        prefer = None
        if self._busy:
            box.setInformativeText("Checking the Pi. Reopen this panel when the check finishes.")
        elif self._sync.enabled:
            box.setInformativeText(
                "To resolve conflicting edits, you can back up this PC’s copy and load the "
                "Pi’s calibration at the next launch. This leaves the current session unchanged."
            )
            prefer = box.addButton("Use Pi on next launch", QtWidgets.QMessageBox.ButtonRole.ActionRole)
        box.exec()
        use_pi = prefer is not None and box.clickedButton() is prefer
        box.deleteLater()
        if self._stopped:
            return
        if use_pi:
            self._message = self._sync.prefer_pi()
            self._notify()
        if self._sync.enabled and not self._busy:
            self._timer.start()
