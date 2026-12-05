"""Ask for physical observations when the operator requests manual motion."""
from PySide6 import QtCore, QtWidgets


def confirm_motion(parent, title, prompt, accepted):
    previous = parent.findChild(QtWidgets.QMessageBox, "motionConfirmation")
    if previous is not None:
        previous.raise_()
        return
    box = QtWidgets.QMessageBox(parent)
    box.setObjectName("motionConfirmation")
    box.setWindowTitle(title)
    box.setText(prompt)
    buttons = QtWidgets.QMessageBox.StandardButton
    box.setStandardButtons(buttons.Yes | buttons.Cancel)
    box.setDefaultButton(buttons.Cancel)
    box.setAttribute(QtCore.Qt.WidgetAttribute.WA_DeleteOnClose)
    box.setWindowModality(QtCore.Qt.WindowModality.NonModal)
    box.finished.connect(lambda result: accepted() if result == buttons.Yes else None)
    box.show()
