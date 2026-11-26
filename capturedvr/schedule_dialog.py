"""Add / edit a scheduled recording. Layout: ui/schedule_dialog.ui (edit it in Qt Designer)."""

from datetime import datetime, timedelta

from PySide6.QtCore import QDate, QTime
from PySide6.QtWidgets import QDialog, QMessageBox

from . import schedule
from .qtutil import load_ui, run_bg


class ScheduleDialog(QDialog):
    def __init__(self, item, apps, roku, parent=None):
        super().__init__(parent)
        load_ui(self, "schedule_dialog.ui")
        self.item, self.roku = item, roku
        self.day_boxes = [self.chkSun, self.chkMon, self.chkTue, self.chkWed, self.chkThu, self.chkFri, self.chkSat]

        self.cboApp.addItem("(don't change - record whatever is on)", "")
        for a in apps:
            self.cboApp.addItem(a.name, a.id)
        if item.roku_app_id and all(a.id != item.roku_app_id for a in apps):
            self.cboApp.addItem(item.roku_app_name or item.roku_app_id, item.roku_app_id)

        st = item.start_dt
        self.txtName.setText(item.name)
        self.dateEdit.setDate(QDate(st.year, st.month, st.day))
        self.timeEdit.setTime(QTime(st.hour, st.minute))
        self.spinDuration.setValue(item.duration_minutes)
        self.cboRepeat.setCurrentIndex(item.repeat)
        for i, b in enumerate(self.day_boxes):
            b.setChecked(i in item.days)
        idx = self.cboApp.findData(item.roku_app_id)
        self.cboApp.setCurrentIndex(idx if idx >= 0 else 0)
        self.txtKeys.setText(item.key_sequence)
        self.chkEnabled.setChecked(item.enabled)
        if not roku or not roku.ip:
            self.lblStatus.setText("No Roku connected - the app/keys will be skipped.")

        self.cboRepeat.currentIndexChanged.connect(self.update_days)
        self.btnTest.clicked.connect(self.test_on_roku)
        self.buttonBox.accepted.connect(self.on_ok)
        self.buttonBox.rejected.connect(self.reject)
        self.update_days()

    def update_days(self):
        weekly = self.cboRepeat.currentIndex() == schedule.WEEKLY
        for b in self.day_boxes:
            b.setEnabled(weekly)

    def selected_start(self) -> datetime:
        d, t = self.dateEdit.date(), self.timeEdit.time()
        return datetime(d.year(), d.month(), d.day(), t.hour(), t.minute())

    def test_on_roku(self):
        if not self.roku or not self.roku.ip:
            self.lblStatus.setText("No Roku connected. Use Find Roku on the Roku Remote tab first.")
            return
        app_id, keys = self.cboApp.currentData() or "", self.txtKeys.text()
        self.btnTest.setEnabled(False)
        self.lblStatus.setText("Running on the Roku... watch the TV.")

        def done(_, err):
            self.btnTest.setEnabled(True)
            self.lblStatus.setText(f"Roku did not respond: {err}" if err else "Done. Did it land on the right channel?")

        run_bg(lambda: self.roku.run_schedule_actions(app_id, keys), done)

    def on_ok(self):
        name = self.txtName.text().strip()
        if not name:
            QMessageBox.information(self, self.windowTitle(), "Enter a name.")
            return
        kind = max(0, self.cboRepeat.currentIndex())
        days = [i for i, b in enumerate(self.day_boxes) if b.isChecked()]
        if kind == schedule.WEEKLY and not days:
            QMessageBox.information(self, self.windowTitle(), "Pick at least one day.")
            return
        start = self.selected_start()
        if kind == schedule.ONCE and start + timedelta(minutes=self.spinDuration.value()) <= datetime.now():
            QMessageBox.information(self, self.windowTitle(), "That time has already passed.")
            return
        it = self.item
        it.name, it.start = name, start.isoformat()
        it.duration_minutes, it.repeat, it.days = self.spinDuration.value(), kind, days
        it.roku_app_id = self.cboApp.currentData() or ""
        it.roku_app_name = self.cboApp.currentText() if it.roku_app_id else ""
        it.key_sequence = self.txtKeys.text().strip()
        it.enabled = self.chkEnabled.isChecked()
        it.last_run_start = ""
        self.accept()
