"""Capture DVR main window. Layout: ui/main_window.ui (edit it in Qt Designer)."""

import os
import time
from datetime import datetime, timedelta

from PySide6.QtCore import QEvent, QObject, Qt, QTimer, Signal
from PySide6.QtGui import QAction, QIcon
from PySide6.QtWidgets import (QAbstractSpinBox, QApplication, QComboBox, QInputDialog, QLineEdit, QMenu,
                               QMessageBox, QProgressDialog, QPushButton, QTreeWidgetItem, QWidget)

from . import capture_engine as ce
from . import devices, ffmpeg_tool, power, recording, remote_map, schedule
from .paths import ICON
from .player import POS_BOTTOM_LEFT, POS_TOP_RIGHT, make_player
from .sysutil import open_folder
from .qtutil import load_ui, run_bg
from .remote_setup_dialog import RemoteSetupDialog
from .roku import RokuEcp
from .schedule_dialog import ScheduleDialog
from .settings import AppSettings
from .settings_dialog import SettingsDialog

MEDIA_EXTS = (".mp4", ".ts", ".mkv")
IDLE, LIVE, FILE = 0, 1, 2
SCHED_LEAD = timedelta(seconds=45)


def fmt(seconds: float) -> str:
    s = int(max(0, seconds))
    h, rem = divmod(s, 3600)
    m, sec = divmod(rem, 60)
    return f"{h}:{m:02d}:{sec:02d}" if h else f"{m}:{sec:02d}"


class _Bridge(QObject):
    """Moves events from background threads (FFmpeg) onto the UI thread."""
    engine_fault = Signal(str)


class MainWindow(QWidget):
    def __init__(self):
        super().__init__()
        load_ui(self, "main_window.ui")
        if os.path.exists(ICON):
            self.setWindowIcon(QIcon(ICON))
        self.splitter.setStretchFactor(0, 1)
        self.splitter.setSizes([940, 340])
        self.treeRecordings.setColumnWidth(0, 170)
        self.treeSchedule.setColumnWidth(0, 110)
        self.treeSchedule.setColumnWidth(1, 120)

        self.settings = AppSettings.load()
        self.engine = None
        self.mode = IDLE
        self.video_seen = False
        self.no_video_warned = False
        self.last_seg_index, self.last_seg_change = -1, time.time()
        self.restarting_stall = False
        self.recording = False
        self.rec_start_index = 0
        self.rec_started_at = datetime.now()
        self.rec_title = ""
        self.rec_end = None
        self.finalize_protects = []
        self.current_file = ""
        self.dragging_timeline = False
        self.last_auto_retry = 0.0
        self.osd_text, self.osd_until = "", 0.0
        self.tv_mode = False
        self.was_maximized = False
        self.closing = False
        self.confirmed_close = False
        self.roku = RokuEcp()
        self.remote_map = remote_map.load()
        self.schedules = schedule.load()
        self.sched_prepped = set()
        self.sched_active = None
        self.sched_end = None
        self.sched_waiting = False
        self.sched_capture_tried = False
        self.last_sched_check = 0.0

        self.bridge = _Bridge()
        self.bridge.engine_fault.connect(self.handle_engine_fault)

        self.player = None
        try:
            self.player = make_player(self.videoFrame)      # VLC when installed, else the built-in player
            self.player.set_volume(self.settings.volume)
            self.player.ended.connect(self.on_player_ended, Qt.ConnectionType.QueuedConnection)
            self.player.error.connect(lambda: self.recover_playback("Playback error."), Qt.ConnectionType.QueuedConnection)
        except Exception as ex:  # noqa: BLE001
            msg = f"Could not start the video player.\n{ex}"
            QTimer.singleShot(0, lambda: QMessageBox.critical(self, "Capture DVR", msg))
        self.sliderVolume.setValue(max(0, min(100, self.settings.volume)))

        self._wire_up()
        self.refresh_recordings()
        self.refresh_schedule_list()
        self.update_ui()

        self.timer = QTimer(self)
        self.timer.setInterval(250)
        self.timer.timeout.connect(self.tick)
        self.timer.start()
        QApplication.instance().installEventFilter(self)
        QTimer.singleShot(0, self.startup)

    # ================================================================ wiring
    def _wire_up(self):
        menu = QMenu(self)
        for text, minutes in (("Record 30 minutes", 30), ("Record 1 hour", 60),
                              ("Record 2 hours", 120), ("Record until I stop", 0)):
            act = QAction(text, self)
            act.triggered.connect(lambda _=False, m=minutes: self.start_timed_recording(m))
            menu.addAction(act)
        self.btnRecord.setMenu(menu)
        self.btnRecord.clicked.connect(self.toggle_record)

        self.btnLive.clicked.connect(self.on_live_clicked)
        self.btnReplay.clicked.connect(lambda: self.transport("InstantReplay", -8))
        self.btnRew.clicked.connect(lambda: self.transport("Rev", -30))
        self.btnPlayPause.clicked.connect(lambda: self.transport("Play", 0, pause=True))
        self.btnFwd.clicked.connect(lambda: self.transport("Fwd", 30))
        self.btnSettings.clicked.connect(self.open_settings)
        self.btnRemoteSetup.clicked.connect(self.open_remote_setup)
        self.btnTvMode.clicked.connect(self.toggle_tv_mode)
        self.sliderVolume.valueChanged.connect(self.on_volume)
        self.sliderTimeline.sliderPressed.connect(lambda: setattr(self, "dragging_timeline", True))
        self.sliderTimeline.sliderReleased.connect(self.on_timeline_released)

        self.btnRokuFind.clicked.connect(self.on_roku_find)
        self.btnLaunch.clicked.connect(self.on_launch_app)
        for b in self.tabRemote.findChildren(QPushButton):
            key = b.property("rokuKey")
            if key:
                b.clicked.connect(lambda _=False, k=key: self.send_roku_key(k))

        self.btnRecPlay.clicked.connect(lambda: self.play_file(self.selected_recording()))
        self.treeRecordings.itemDoubleClicked.connect(lambda *_: self.play_file(self.selected_recording()))
        self.btnRecRename.clicked.connect(self.rename_recording)
        self.btnRecDelete.clicked.connect(self.delete_recording)
        self.btnRecFolder.clicked.connect(self.open_recordings_folder)
        self.btnRecRefresh.clicked.connect(self.refresh_recordings)

        self.btnSchedAdd.clicked.connect(self.add_schedule)
        self.btnSchedEdit.clicked.connect(self.edit_schedule)
        self.treeSchedule.itemDoubleClicked.connect(lambda *_: self.edit_schedule())
        self.btnSchedDelete.clicked.connect(self.delete_schedule)

    def status(self, text):
        self.lblStatus.setText(text)

    # ================================================================ startup / shutdown
    def startup(self):
        ce.clean_buffer_root(self.settings.buffer_folder)
        self.init_roku()
        if not ffmpeg_tool.path():
            self.download_ffmpeg()          # first run: get FFmpeg, then carry on
            return
        self.startup_capture()

    def download_ffmpeg(self):
        """Capture DVR records with FFmpeg. Without one on this computer it downloads its own (once)."""
        box = QProgressDialog("Getting FFmpeg (used to record)...", "", 0, 0, self)
        box.setWindowTitle("Capture DVR - first run")
        box.setCancelButton(None)
        box.setMinimumWidth(420)
        box.setWindowModality(Qt.WindowModality.WindowModal)
        box.show()
        latest = ["Getting FFmpeg (used to record)..."]
        poll = QTimer(self)
        poll.timeout.connect(lambda: box.setLabelText(latest[0]))
        poll.start(200)
        self.status("Downloading FFmpeg...")

        def done(_path, err):
            poll.stop()
            box.close()
            if err:
                self.status("FFmpeg is missing - recording can't start.")
                if QMessageBox.warning(self, "Capture DVR", f"{err}\n\nCheck the internet connection.",
                                       QMessageBox.StandardButton.Retry | QMessageBox.StandardButton.Close) \
                        == QMessageBox.StandardButton.Retry:
                    self.download_ffmpeg()
                return
            self.status("FFmpeg ready.")
            self.startup_capture()

        run_bg(lambda: ffmpeg_tool.download(lambda t: latest.__setitem__(0, t)), done)

    def startup_capture(self):
        if not self.settings.is_capture_configured:
            if self.show_settings():
                self.refresh_recordings()
            else:
                self.status("Open Settings to choose your capture device.")
        if self.settings.is_capture_configured:
            self.start_capture()

    def closeEvent(self, event):
        if (not self.confirmed_close and
                any(s.current_or_next(datetime.now()) for s in self.schedules)):
            if QMessageBox.question(self, "Capture DVR", "Scheduled recordings only happen while Capture DVR is open.\n"
                                    "Close anyway?") != QMessageBox.StandardButton.Yes:
                event.ignore()
                return
        self.confirmed_close = True
        if self.recording or self.finalize_protects:
            event.ignore()
            if not self.closing:
                self.closing = True
                self.status("Saving recording before closing...")
                if self.recording:
                    self.stop_recording()
                self._close_when_saved()
            return
        self.timer.stop()
        QApplication.instance().removeEventFilter(self)
        self.settings.volume = self.sliderVolume.value()
        self.settings.save()
        if self.player:
            self.player.stop()
        self.stop_capture()
        if self.player:
            self.player.release()
        power.keep_awake(False)
        event.accept()

    def _close_when_saved(self):
        if self.finalize_protects:
            QTimer.singleShot(200, self._close_when_saved)
        else:
            self.close()

    def show_settings(self) -> bool:
        dlg = SettingsDialog(self.settings, self)
        if dlg.exec() != SettingsDialog.DialogCode.Accepted:
            return False
        self.settings = dlg.work
        self.settings.save()
        return True

    # ================================================================ capture engine
    def start_capture(self):
        self.stop_capture()
        if not self.settings.is_capture_configured:
            return
        eng = ce.CaptureEngine(self.settings, on_fault=self.bridge.engine_fault.emit)
        try:
            eng.start()
        except Exception as ex:  # noqa: BLE001
            self.status("Could not start capture.")
            QMessageBox.critical(self, "Capture DVR", f"Could not start FFmpeg capture:\n{ex}")
            return
        self.engine = eng
        self.video_seen = self.no_video_warned = False
        self.last_seg_index, self.last_seg_change = -1, time.time()
        s = self.settings
        self.lblEncoder.setText(f"{devices.encoder_display(s.encoder)}  |  {s.width}x{s.height} @ {devices.fps_text(s.fps)}")
        self.status("Starting capture...")
        self.go_live()

    def stop_capture(self):
        if self.mode == LIVE and self.player:
            self.player.stop()
            self.mode = IDLE
        eng, self.engine = self.engine, None
        if eng:
            eng.on_fault = None
            eng.shutdown()
            eng.delete_folder()

    def handle_engine_fault(self, message):
        self.status("Capture stopped - see error.")
        if self.recording:
            self.stop_recording()
        QMessageBox.warning(self, "Capture DVR",
                            "FFmpeg capture stopped unexpectedly:\n\n" + message +
                            "\n\nTips: close any other app using the capture card (Camera, OBS), make sure the Roku is on, "
                            "or pick a different video mode / encoder in Settings.")

    def restart_stalled_capture(self):
        """The card stopped delivering frames without FFmpeg exiting - save any recording and restart."""
        if self.restarting_stall:
            return
        self.restarting_stall = True
        self.status("Capture card stopped sending video - restarting capture...")
        resume = self.recording and self.sched_active is not None

        def restart():
            self.start_capture()
            if resume and self.sched_active is not None:
                self.sched_waiting = True
            self.restarting_stall = False

        if self.recording:
            self.stop_recording(after=restart)
        else:
            restart()

    def protect_index(self) -> int:
        p = 1 << 62
        if self.recording:
            p = min(p, self.rec_start_index)
        for i in self.finalize_protects:
            p = min(p, i)
        return p

    def tick(self):
        eng = self.engine
        if eng:
            eng.protect_index = self.protect_index()
            eng.poll()
            ci = eng.completed_index
            if ci != self.last_seg_index:
                self.last_seg_index, self.last_seg_change = ci, time.time()
            elif self.video_seen and time.time() - self.last_seg_change > 10:
                self.restart_stalled_capture()
            if not self.video_seen and ci >= 0:
                self.video_seen = True
                self.status("Live.")
            elif not self.video_seen and not self.no_video_warned and time.time() - eng.started_at > 15:
                self.no_video_warned = True
                self.status("No video from the capture card yet. Is the Roku on? Is another app using the card?")
        if self.recording and self.rec_end and datetime.now() >= self.rec_end:
            self.rec_end = None
            self.toggle_record()
        self.check_schedules()
        self.update_timeline()
        self.update_ui()

    # ================================================================ playback
    def go_live(self):
        if not self.engine or not self.player:
            return
        self.current_file = ""
        self.mode = LIVE
        self.player.play_url(self.engine.preview_url, [":network-caching=500", ":demux=ts"])
        self.update_ui()

    def on_live_clicked(self):
        self.go_live()
        self.status("Live.")

    def play_file(self, path):
        if not path or not os.path.exists(path) or not self.player:
            return
        self.mode = FILE
        self.current_file = path
        self.player.play_file(path)
        self.status(f"Playing recording: {os.path.splitext(os.path.basename(path))[0]}   (press Live TV to go back)")
        self.update_ui()

    def jump_file(self, seconds):
        if self.mode != FILE:
            return
        t = self.player.time_ms() + seconds * 1000
        if self.player.length_ms() > 0:
            t = min(t, self.player.length_ms() - 1000)
        self.player.set_time_ms(max(0, t))

    def transport(self, roku_key, file_seconds, pause=False):
        """Live: the button controls the Roku. Playing a recording: it controls the PC player."""
        if self.mode == FILE:
            if pause:
                self.player.pause_toggle()
            else:
                self.jump_file(file_seconds)
            self.update_ui()
            return
        self.send_roku_key(roku_key)

    def on_player_ended(self):
        if self.mode == FILE:
            self.status("Recording finished.   (press Live TV to go back)")
        else:
            self.recover_playback("Live view stopped.")

    def recover_playback(self, reason):
        """If the live view drops, reconnect it (at most every 5 seconds)."""
        if self.mode != LIVE or not self.engine:
            self.status(reason)
            return
        if time.time() - self.last_auto_retry < 5:
            self.status(reason + " Press Live TV to retry.")
            return
        self.last_auto_retry = time.time()
        self.status(reason + " Reconnecting...")
        self.go_live()

    def on_volume(self, v):
        if self.player:
            self.player.set_volume(v)

    def on_timeline_released(self):
        self.dragging_timeline = False
        if self.mode == FILE:
            self.player.set_position(self.sliderTimeline.value() / 1000.0)

    # ================================================================ recording
    def toggle_record(self):
        if self.recording:
            self.stop_recording()
        else:
            self.start_recording()

    def start_recording(self, title=""):
        if not self.engine or self.engine.completed_index < 0:
            self.status("Nothing to record yet.")
            return
        self.rec_start_index = max(self.engine.completed_index, self.engine.oldest_index)
        self.rec_started_at = datetime.now()
        self.rec_title = title or ""
        self.rec_end = None
        self.recording = True
        self.status(f"Recording: {title}" if title else "Recording...")
        self.update_ui()

    def start_timed_recording(self, minutes):
        """Starts recording if needed and stops it automatically after N minutes (0 = until stopped)."""
        if not self.recording:
            self.start_recording()
        if not self.recording:
            return
        if minutes > 0:
            self.rec_end = datetime.now() + timedelta(minutes=minutes)
            msg = f"Recording until {self.rec_end:%-I:%M %p}"
        else:
            self.rec_end = None
            msg = "Recording until you press Stop"
        self.status(msg + ".")
        self.show_osd("● " + msg)
        self.update_ui()

    def stop_recording(self, after=None):
        """Stops recording and saves the file in the background. after() runs once it is saved."""
        if not self.recording:
            if after:
                after()
            return
        self.recording = False
        self.rec_end = None
        eng = self.engine
        if eng is None:
            if after:
                after()
            return
        eng.poll()
        start_idx, end_idx, folder = self.rec_start_index, eng.completed_index, eng.folder
        base = (self.rec_title or "Recording").strip()
        out = recording.unique_path(self.settings.recordings_folder, f"{base} {self.rec_started_at:%Y-%m-%d %-I-%M %p}")
        self.finalize_protects.append(start_idx)
        self.status("Saving recording...")
        self.update_ui()

        def done(saved, err):
            self.finalize_protects.remove(start_idx)
            if err:
                self.status("Saving the recording failed.")
                QMessageBox.warning(self, "Capture DVR", f"Could not save the recording:\n{err}")
            else:
                self.status("Saved: " + os.path.basename(saved))
            self.refresh_recordings()
            self.update_ui()
            if after:
                after()

        run_bg(lambda: recording.save(folder, start_idx, end_idx, out), done)

    # ================================================================ UI updates
    def show_osd(self, text):
        self.osd_text, self.osd_until = text, time.time() + 3

    def update_timeline(self):
        if self.dragging_timeline:
            return
        if self.mode == FILE and self.player:
            self.sliderTimeline.setEnabled(True)
            self.sliderTimeline.setValue(int(min(1000, self.player.position() * 1000)))
            self.lblTimeline.setText(f"{fmt(self.player.time_ms() / 1000)} / {fmt(self.player.length_ms() / 1000)}")
        else:
            self.sliderTimeline.setEnabled(False)
            self.sliderTimeline.setValue(0)
            self.lblTimeline.setText("● LIVE" if self.mode == LIVE else "")

    def update_ui(self):
        running = self.engine is not None
        active = self.mode != IDLE
        self.btnLive.setEnabled(running)
        for b in (self.btnReplay, self.btnRew, self.btnPlayPause, self.btnFwd):
            b.setEnabled(active)
        self.btnRecord.setEnabled(running)
        if self.mode == FILE and self.player:
            pause_text = "▶ Play" if not self.player.is_playing() else "❚❚ Pause"
        else:
            pause_text = "▶ ❚❚ Play/Pause"
        if self.btnPlayPause.text() != pause_text:
            self.btnPlayPause.setText(pause_text)
        rec_text = "■ Stop Rec" if self.recording else "● Record"
        if self.btnRecord.text() != rec_text:
            self.btnRecord.setText(rec_text)
            self.btnRecord.setStyleSheet("color: red;" if self.recording else "")

        rec_label = ""
        if self.recording and self.engine:
            secs = max(0, self.engine.completed_index - self.rec_start_index) * ce.SEGMENT_SECONDS
            rec_label = "REC " + fmt(secs)
            if self.rec_end:
                rec_label += f"  (stops {self.rec_end:%-I:%M %p})"
        elif self.finalize_protects:
            rec_label = "Saving..."
        self.lblRecTime.setText(rec_label)

        # On-screen overlay: a short message wins, otherwise the REC badge.
        if self.player:
            if self.osd_text and time.time() < self.osd_until:
                self.player.overlay(self.osd_text, 0xFFFFFF, POS_BOTTOM_LEFT, 36)
            elif self.recording and self.engine:
                secs = max(0, self.engine.completed_index - self.rec_start_index) * ce.SEGMENT_SECONDS
                self.player.overlay("● REC " + fmt(secs), 0xFF2020, POS_TOP_RIGHT, 32)
            else:
                self.osd_text = ""
                self.player.overlay("")

    # ================================================================ settings / remote setup / TV mode
    def open_settings(self):
        if self.recording or self.finalize_protects:
            QMessageBox.information(self, "Capture DVR", "Stop the recording (and let it finish saving) before changing settings.")
            return
        old_ip = self.settings.roku_ip
        # Settings probes the capture card, and the card can't be shared with a running capture,
        # so release the card first and restart afterwards.
        self.stop_capture()
        self.status("Capture paused while Settings is open...")
        ok = self.show_settings()
        if ok:
            self.refresh_recordings()
        self.start_capture()
        if ok and old_ip != self.settings.roku_ip:
            self.init_roku()

    def open_remote_setup(self):
        dlg = RemoteSetupDialog(self.remote_map, self)
        if dlg.exec() == RemoteSetupDialog.DialogCode.Accepted:
            self.remote_map = dlg.result_map
            remote_map.save(self.remote_map)
            self.status("Remote buttons saved.")

    def toggle_tv_mode(self):
        self.tv_mode = not self.tv_mode
        for w in (self.toolbar, self.statusBar, self.timelineBar, self.tabSide):
            w.setVisible(not self.tv_mode)
        if self.tv_mode:
            self.was_maximized = self.isMaximized()
            self.showFullScreen()
            self.setFocus()
            self.show_osd("TV mode")
        else:
            self.showMaximized() if self.was_maximized else self.showNormal()

    def eventFilter(self, obj, event):
        """Every key / remote button goes through the remote map (Remote Setup)."""
        if event.type() == QEvent.Type.KeyPress and QApplication.activeWindow() is self:
            fw = QApplication.focusWidget()
            if isinstance(fw, (QLineEdit, QAbstractSpinBox)):
                return False
            if isinstance(fw, QComboBox) and fw.view().isVisible():
                return False
            action = self.remote_map.get(remote_map.event_id(event))
            if action:
                if event.isAutoRepeat() and not action.startswith(("Roku:", "PCVolume")):
                    return True   # holding Record must not toggle it on and off
                self.run_action(action)
                return True
        return False

    # ================================================================ remote actions
    def run_action(self, action):
        if action == "Record":
            self.toggle_record()
            self.show_osd("● Recording" if self.recording else "■ Recording stopped")
        elif action == "Record30":
            self.start_timed_recording(30)
        elif action == "Record60":
            self.start_timed_recording(60)
        elif action == "StopRecording":
            if self.recording:
                self.toggle_record()
                self.show_osd("■ Recording stopped")
        elif action == "LiveTV":
            self.go_live()
            self.show_osd("Live TV")
        elif action == "Fullscreen":
            self.toggle_tv_mode()
        elif action in ("PCVolumeUp", "PCVolumeDown"):
            self.sliderVolume.setValue(self.sliderVolume.value() + (5 if action == "PCVolumeUp" else -5))
            self.show_osd(f"Volume {self.sliderVolume.value()}")
        elif action == "PCMute" and self.player:
            self.show_osd("Muted" if self.player.toggle_mute() else "Sound on")
        elif action.startswith("Roku:"):
            self.roku_or_file(action[5:])

    def roku_or_file(self, key):
        """Live: send the key to the Roku. Playing a recording: the same buttons control the PC player."""
        if self.mode == FILE:
            if key in ("Play", "Select"):
                self.player.pause_toggle()
            elif key in ("Left", "Right", "Rev", "Fwd", "InstantReplay"):
                self.jump_file({"Left": -10, "Right": 10, "Rev": -30, "Fwd": 30, "InstantReplay": -8}[key])
            elif key in ("Back", "Home"):
                self.go_live()
                self.show_osd("Live TV")
            return
        self.send_roku_key(key)

    # ================================================================ Roku
    def send_roku_key(self, key):
        if not self.roku.ip:
            self.status("No Roku connected - open the Roku Remote tab and click Find Roku.")
            self.show_osd("No Roku connected")
            return

        def done(_, err):
            if err:
                self.status(f"Roku did not respond: {err}")
                self.show_osd("Roku not responding")

        run_bg(lambda: self.roku.keypress(key), done)

    def init_roku(self):
        self.lblRoku.setText("Roku: searching your network..." if not self.settings.roku_ip else
                             f"Roku: {self.settings.roku_ip} (connecting...)")
        saved_ip = self.settings.roku_ip

        def work():
            ip = saved_ip or RokuEcp.discover(3.0)
            if not ip:
                return None, None, []
            r = RokuEcp(ip)
            return ip, r.device_name(), r.apps()

        def done(result, err):
            if err:
                self.roku.ip = saved_ip
                self.lblRoku.setText(f"Roku: {saved_ip} not responding. On the Roku turn on Settings > System > "
                                     "Advanced system settings > Control by mobile apps.")
                return
            ip, name, apps = result
            self.cboApps.clear()
            if not ip:
                self.roku.ip = ""
                self.lblRoku.setText("Roku: not found. Click Find Roku, or enter its IP in Settings.")
                return
            self.roku.ip = ip
            if ip != self.settings.roku_ip:
                self.settings.roku_ip = ip
                self.settings.save()
            self.lblRoku.setText(f"Roku: {name}  ({ip})")
            for a in apps:
                self.cboApps.addItem(a.name, a)

        run_bg(work, done)

    def on_roku_find(self):
        self.settings.roku_ip = ""
        self.init_roku()

    def on_launch_app(self):
        app = self.cboApps.currentData()
        if not app or not self.roku.ip:
            return

        def done(_, err):
            self.status(f"Roku did not respond: {err}" if err else f"Launched {app.name} on the Roku.")

        run_bg(lambda: self.roku.launch(app.id), done)

    # ================================================================ recordings library
    def refresh_recordings(self):
        self.treeRecordings.clear()
        folder = self.settings.recordings_folder
        if not os.path.isdir(folder):
            return
        try:
            files = [os.path.join(folder, f) for f in os.listdir(folder)
                     if f.lower().endswith(MEDIA_EXTS) and not f.endswith(".partial.ts")]
        except OSError as ex:
            self.status(f"Could not read recordings folder: {ex}")
            return
        for p in sorted(files, key=os.path.getmtime, reverse=True):
            st = os.stat(p)
            it = QTreeWidgetItem([os.path.splitext(os.path.basename(p))[0],
                                  datetime.fromtimestamp(st.st_mtime).strftime("%-m/%-d/%Y %-I:%M %p"),
                                  f"{st.st_size / 1048576:.0f} MB"])
            it.setData(0, Qt.ItemDataRole.UserRole, p)
            it.setTextAlignment(2, Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            self.treeRecordings.addTopLevelItem(it)

    def selected_recording(self):
        it = self.treeRecordings.currentItem()
        return it.data(0, Qt.ItemDataRole.UserRole) if it else None

    def _stop_file_if(self, path):
        if self.mode == FILE and self.current_file == path:
            self.player.stop()
            self.mode, self.current_file = IDLE, ""

    def rename_recording(self):
        p = self.selected_recording()
        if not p:
            return
        cur = os.path.splitext(os.path.basename(p))[0]
        new, ok = QInputDialog.getText(self, "Rename recording", "New name:", text=cur)
        new = "".join("_" if c in '/\\:*?"<>|' else c for c in (new or "")).strip()
        if not ok or not new or new == cur:
            return
        dest = os.path.join(os.path.dirname(p), new + os.path.splitext(p)[1])
        if os.path.exists(dest):
            QMessageBox.information(self, "Capture DVR", "A recording with that name already exists.")
            return
        self._stop_file_if(p)
        try:
            os.rename(p, dest)
        except OSError as ex:
            QMessageBox.warning(self, "Capture DVR", f"Could not rename: {ex}")
        self.refresh_recordings()

    def delete_recording(self):
        p = self.selected_recording()
        if not p:
            return
        if QMessageBox.question(self, "Capture DVR", f'Delete "{os.path.splitext(os.path.basename(p))[0]}"?') \
                != QMessageBox.StandardButton.Yes:
            return
        self._stop_file_if(p)
        try:
            os.remove(p)
        except OSError as ex:
            QMessageBox.warning(self, "Capture DVR", f"Could not delete: {ex}")
        self.refresh_recordings()

    def open_recordings_folder(self):
        open_folder(self.settings.recordings_folder)

    # ================================================================ scheduling
    def check_schedules(self):
        """Once a second: prep the Roku, start and stop scheduled recordings, keep the PC awake."""
        now_t = time.time()
        if now_t - self.last_sched_check < 1:
            return
        self.last_sched_check = now_t
        now = datetime.now()

        # 1) Finish the active scheduled recording.
        if self.sched_active is not None and now >= self.sched_end:
            self.sched_active = None
            self.sched_waiting = False
            if self.recording:
                self.toggle_record()
            self.refresh_schedule_list()

        # 2) Start recording as soon as the capture has video.
        if self.sched_active is not None and self.sched_waiting:
            if self.engine is None and not self.sched_capture_tried and self.settings.is_capture_configured:
                self.sched_capture_tried = True
                self.start_capture()
            if self.engine and self.engine.completed_index >= 0:
                self.sched_waiting = False
                if self.recording:
                    self.rec_title = self.sched_active.name   # adopt a manual recording already running
                else:
                    self.start_recording(self.sched_active.name)

        # 3) Prep the Roku shortly before an item starts, then start it.
        soon = False
        for item in list(self.schedules):
            occ = item.current_or_next(now)
            if occ is None:
                continue
            if occ - now < timedelta(hours=12):
                soon = True
            if self.sched_active is not None:
                continue
            key = f"{item.id}|{occ.isoformat()}"
            if now >= occ - SCHED_LEAD and key not in self.sched_prepped:
                self.sched_prepped.add(key)
                self.prepare_roku(item)
            if now >= occ:
                self.start_scheduled(item, occ)

        power.keep_awake(self.recording or self.sched_active is not None or soon)

    def start_scheduled(self, item, occ):
        item.last_run_start = occ.isoformat()
        if item.repeat == schedule.ONCE:
            item.enabled = False
        schedule.save(self.schedules)
        self.sched_active = item
        self.sched_end = occ + timedelta(minutes=item.duration_minutes)
        self.sched_waiting = True
        self.sched_capture_tried = False
        self.status(f"Scheduled recording: {item.name} (until {self.sched_end:%-I:%M %p})")
        self.refresh_schedule_list()

    def prepare_roku(self, item):
        if not item.roku_app_id and not item.key_sequence:
            return
        if not self.roku.ip:
            self.status("Scheduled: no Roku connected - recording whatever is on.")
            return
        self.status(f'Scheduled: getting the Roku ready for "{item.name}"...')
        app_id, keys = item.roku_app_id, item.key_sequence

        def done(_, err):
            if err:
                self.status(f"Scheduled: Roku did not respond ({err}) - recording whatever is on.")

        run_bg(lambda: self.roku.run_schedule_actions(app_id, keys), done)

    def refresh_schedule_list(self):
        self.treeSchedule.clear()
        now = datetime.now()
        for item in sorted(self.schedules, key=lambda x: x.current_or_next(now) or datetime.max):
            if item is self.sched_active:
                nxt = "● Recording now"
            else:
                occ = item.current_or_next(now)
                nxt = occ.strftime("%a %-m/%-d %-I:%M %p") if occ else ("-" if item.enabled else "Off")
            it = QTreeWidgetItem([item.name, nxt, f"{item.duration_minutes} min", item.repeat_text()])
            it.setData(0, Qt.ItemDataRole.UserRole, item.id)
            if not item.enabled and item is not self.sched_active:
                for c in range(4):
                    it.setForeground(c, self.palette().placeholderText())
            self.treeSchedule.addTopLevelItem(it)

    def selected_schedule(self):
        it = self.treeSchedule.currentItem()
        if not it:
            return None
        sid = it.data(0, Qt.ItemDataRole.UserRole)
        return next((s for s in self.schedules if s.id == sid), None)

    def _apps(self):
        return [self.cboApps.itemData(i) for i in range(self.cboApps.count())]

    def add_schedule(self):
        start = (datetime.now() + timedelta(hours=1)).replace(minute=0, second=0, microsecond=0)
        item = schedule.ScheduleItem(start=start.isoformat())
        if ScheduleDialog(item, self._apps(), self.roku, self).exec() == ScheduleDialog.DialogCode.Accepted:
            self.schedules.append(item)
            schedule.save(self.schedules)
            self.refresh_schedule_list()

    def edit_schedule(self):
        item = self.selected_schedule()
        if not item:
            return
        if item is self.sched_active:
            QMessageBox.information(self, "Capture DVR", "This one is recording right now. Stop it (or wait for it to finish) before editing.")
            return
        if ScheduleDialog(item, self._apps(), self.roku, self).exec() == ScheduleDialog.DialogCode.Accepted:
            schedule.save(self.schedules)
            self.refresh_schedule_list()

    def delete_schedule(self):
        item = self.selected_schedule()
        if not item:
            return
        if QMessageBox.question(self, "Capture DVR", f'Delete the schedule "{item.name}"?') != QMessageBox.StandardButton.Yes:
            return
        if item is self.sched_active:
            self.sched_active = None
            self.sched_waiting = False
            if self.recording:
                self.toggle_record()   # saves what was recorded so far
        self.schedules.remove(item)
        schedule.save(self.schedules)
        self.refresh_schedule_list()
