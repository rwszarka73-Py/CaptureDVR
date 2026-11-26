"""Remote Setup: map remote buttons to actions. Layout: ui/remote_setup_dialog.ui (edit it in Qt Designer)."""

from PySide6.QtCore import QEvent, Qt
from PySide6.QtWidgets import QApplication, QDialog, QTreeWidgetItem

from . import remote_map
from .qtutil import load_ui


class RemoteSetupDialog(QDialog):
    def __init__(self, current: dict, parent=None):
        super().__init__(parent)
        load_ui(self, "remote_setup_dialog.ui")
        self.result_map = dict(current)
        self._capturing = None
        self.treeActions.setColumnWidth(0, 210)
        self.treeActions.setColumnWidth(1, 60)
        self.btnAssign.clicked.connect(self.start_assign)
        self.treeActions.itemDoubleClicked.connect(lambda *_: self.start_assign())
        self.btnClear.clicked.connect(self.clear_selected)
        self.btnDefaults.clicked.connect(self.reset_defaults)
        self.buttonBox.accepted.connect(self.accept)
        self.buttonBox.rejected.connect(self.reject)
        self.fill()
        if self.treeActions.topLevelItemCount():
            self.treeActions.setCurrentItem(self.treeActions.topLevelItem(0))
        # Catch every key before the list or buttons use it.
        QApplication.instance().installEventFilter(self)

    def done(self, r):
        QApplication.instance().removeEventFilter(self)
        super().done(r)

    def selected_action(self):
        it = self.treeActions.currentItem()
        return it.data(0, Qt.ItemDataRole.UserRole) if it else None

    def fill(self):
        sel = self.selected_action()
        self.treeActions.clear()
        for aid, name, group in remote_map.ACTIONS:
            buttons = [remote_map.button_name(b) for b, a in self.result_map.items() if a == aid]
            it = QTreeWidgetItem([name, group, ",  ".join(buttons)])
            it.setData(0, Qt.ItemDataRole.UserRole, aid)
            self.treeActions.addTopLevelItem(it)
            if aid == sel:
                self.treeActions.setCurrentItem(it)

    def start_assign(self):
        aid = self.selected_action()
        if not aid:
            return
        self._capturing = aid
        self.lblCapture.setStyleSheet("color: red;")
        self.lblCapture.setText("Press the remote button for:  " + remote_map.action_name(aid))

    def clear_selected(self):
        aid = self.selected_action()
        for b in [b for b, a in self.result_map.items() if a == aid]:
            del self.result_map[b]
        self.fill()

    def reset_defaults(self):
        self.result_map = remote_map.defaults()
        self.fill()

    def eventFilter(self, obj, event):
        if event.type() == QEvent.Type.KeyPress and QApplication.activeWindow() is self:
            if event.key() in remote_map.IGNORED_KEYS or event.isAutoRepeat():
                return False
            bid = remote_map.event_id(event)
            name = remote_map.button_name(bid)
            if self._capturing:
                self.result_map[bid] = self._capturing   # a button does one thing - replaces its old action
                self.lblCapture.setStyleSheet("color: darkgreen;")
                self.lblCapture.setText(f"{name}  →  {remote_map.action_name(self._capturing)}")
                self._capturing = None
                self.fill()
                return True
            does = remote_map.action_name(self.result_map[bid]) if bid in self.result_map else "(not assigned)"
            self.lblCapture.setStyleSheet("")
            self.lblCapture.setText(f"Last button pressed: {name}   -   {does}")
            return True   # remote buttons (Enter, Esc...) must not click Save/Cancel while testing
        return False
