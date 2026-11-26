"""Settings window. Layout: ui/settings_dialog.ui (edit it in Qt Designer)."""

import os
import subprocess

from PySide6.QtCore import QTimer
from PySide6.QtWidgets import QDialog, QFileDialog, QMessageBox

from . import devices
from .paths import GPU_DRIVER_SCRIPT
from .qtutil import load_ui, run_bg
from .roku import RokuEcp

NO_AUDIO = "(no audio)"


class SettingsDialog(QDialog):
    _encoder_cache = None   # detected once per session (re-checked after a driver install)

    def __init__(self, settings, parent=None):
        super().__init__(parent)
        load_ui(self, "settings_dialog.ui")
        self.work = settings.clone()
        self._driver_pkg = ""

        self.spinBitrate.setValue(self.work.bitrate_mbps)
        self.spinBuffer.setValue(self.work.buffer_minutes)
        self.spinAudioOffset.setValue(self.work.audio_offset_ms)
        self.txtRecFolder.setText(self.work.recordings_folder)
        self.txtBufFolder.setText(self.work.buffer_folder)
        self.txtRokuIp.setText(self.work.roku_ip)

        self.buttonBox.accepted.connect(self.on_ok)
        self.buttonBox.rejected.connect(self.reject)
        self.btnRefreshDevices.clicked.connect(self.load_devices)
        self.cboVideo.currentIndexChanged.connect(self.load_modes)
        self.btnBrowseRec.clicked.connect(lambda: self.browse(self.txtRecFolder))
        self.btnBrowseBuf.clicked.connect(lambda: self.browse(self.txtBufFolder))
        self.btnDiscover.clicked.connect(self.discover_roku)
        self.btnInstallDriver.clicked.connect(self.install_driver)
        QTimer.singleShot(0, self.start_loading)

    def status(self, text):
        self.lblStatus.setText(text)

    def start_loading(self):
        self.load_devices()
        self.load_encoders()
        if not self.txtRokuIp.text().strip():
            self.discover_roku()

    # ------------------------------------------------------------ devices / modes
    def load_devices(self):
        self.status("Scanning capture devices...")
        self.btnRefreshDevices.setEnabled(False)

        def work():
            return devices.list_video_devices(), devices.list_audio_sources()

        def done(result, err):
            self.btnRefreshDevices.setEnabled(True)
            if err:
                self.status(f"Device scan failed: {err}")
                return
            vids, auds = result
            self.cboAudio.clear()
            self.cboAudio.addItem(NO_AUDIO, "")
            for a in auds:
                self.cboAudio.addItem(str(a), a.name)
            if self.work.video_device and not self.work.audio_source:
                a_idx = 0   # user previously chose no audio
            else:
                saved = [i for i, a in enumerate(auds) if a.name == self.work.audio_source]
                pick = saved[0] if saved else devices.preferred_audio_index(
                    auds, vids[devices.preferred_device_index(vids)].name if vids else "")
                a_idx = pick + 1 if pick >= 0 else 0
            self.cboAudio.setCurrentIndex(a_idx)

            self.cboVideo.blockSignals(True)
            self.cboVideo.clear()
            for v in vids:
                self.cboVideo.addItem(str(v), (v.path, v.name))
            self.cboVideo.blockSignals(False)
            self.cboVideo.setCurrentIndex(-1)
            self.cboVideo.setCurrentIndex(devices.preferred_device_index(vids, self.work.video_device))
            if not vids:
                self.status("No video capture devices found. Plug in the card (blue USB 3 port) and click Refresh.")

        run_bg(work, done)

    def load_modes(self):
        data = self.cboVideo.currentData()
        self.cboMode.clear()
        if not data:
            return
        path = data[0]
        self.status("Reading video modes...")

        def done(modes, err):
            if self.cboVideo.currentData() is None or self.cboVideo.currentData()[0] != path:
                return   # selection changed meanwhile
            self.cboMode.clear()
            if err:
                self.status(f"Could not read video modes: {err}")
                return
            for m in modes:
                self.cboMode.addItem(str(m), m)
            self.cboMode.setCurrentIndex(devices.default_mode_index(modes, self.work))
            self.status("" if modes else "This device reported no video modes. Close other apps using it and click Refresh.")

        run_bg(lambda: devices.list_modes(path), done)

    # ------------------------------------------------------------ encoders / GPU driver
    def load_encoders(self, force=False):
        if force:
            SettingsDialog._encoder_cache = None
        self.lblGpu.setText("Checking graphics...")

        def work():
            if SettingsDialog._encoder_cache is None:
                SettingsDialog._encoder_cache = devices.detect_encoders()
            gpu = devices.detect_gpu()
            return SettingsDialog._encoder_cache, gpu, devices.driver_suggestion(gpu, SettingsDialog._encoder_cache)

        def done(result, err):
            if err:
                self.lblGpu.setText(f"Encoder test failed: {err}")
                encs = ["libx264"]
                gpu_name, sug = "", None
            else:
                encs, gpu, sug = result
                gpu_name = gpu.name or gpu.vendor.upper()
            self.cboEncoder.clear()
            for e in encs:
                self.cboEncoder.addItem(f"{devices.encoder_display(e)}   [{e}]", e)
            idx = encs.index(self.work.encoder) if self.work.encoder in encs else 0
            self.cboEncoder.setCurrentIndex(idx)
            if sug:
                self.lblGpu.setText((gpu_name + "\n" if gpu_name else "") + sug.message)
                self._driver_pkg = sug.package
                self.btnInstallDriver.setVisible(bool(sug.package))

        run_bg(work, done)

    def install_driver(self):
        pkg = self._driver_pkg
        if not pkg:
            return
        if QMessageBox.question(self, "Install video driver",
                                f"Install {pkg}?\n\nUbuntu will ask for your password. This only adds the graphics "
                                "driver for faster recording; nothing else is changed.") != QMessageBox.StandardButton.Yes:
            return
        self.btnInstallDriver.setEnabled(False)
        self.status(f"Installing {pkg}... (enter your password in the prompt)")

        def done(result, err):
            self.btnInstallDriver.setEnabled(True)
            if err or result.returncode != 0:
                msg = str(err) if err else (result.stdout + result.stderr).strip()[-600:]
                self.status("Driver install did not finish.")
                QMessageBox.warning(self, "Install video driver", "The driver was not installed.\n\n" + (msg or "Canceled."))
                return
            self.status(f"{pkg} installed. Re-testing GPU encoding...")
            self.load_encoders(force=True)

        # through bash: the published program's copy of the script may not be marked executable
        run_bg(lambda: subprocess.run(["pkexec", "/bin/bash", GPU_DRIVER_SCRIPT, pkg], capture_output=True, text=True),  # wincheck: ignore - Linux only
               done)

    # ------------------------------------------------------------ folders / Roku / OK
    def browse(self, box):
        start = box.text() if os.path.isdir(box.text()) else os.path.expanduser("~")
        d = QFileDialog.getExistingDirectory(self, "Choose folder", start)
        if d:
            box.setText(d)

    def discover_roku(self):
        self.btnDiscover.setEnabled(False)
        self.status("Looking for your Roku on the network...")

        def done(ip, err):
            self.btnDiscover.setEnabled(True)
            if ip:
                self.txtRokuIp.setText(ip)
                self.status(f"Found Roku at {ip}")
            else:
                self.status("No Roku found. Make sure it is on the same network, or type its IP "
                            "(Roku: Settings > Network > About).")

        run_bg(lambda: RokuEcp.discover(3.0), done)

    def on_ok(self):
        vd = self.cboVideo.currentData()
        if not vd:
            QMessageBox.information(self, "Settings", "Choose a video device.")
            return
        mode = self.cboMode.currentData()
        if mode is None:
            QMessageBox.information(self, "Settings", "Choose a video mode (wait for the list to load).")
            return
        enc = self.cboEncoder.currentData()
        if not enc:
            QMessageBox.information(self, "Settings", "Choose an encoder (wait for the test to finish).")
            return
        rec, buf = self.txtRecFolder.text().strip(), self.txtBufFolder.text().strip()
        try:
            os.makedirs(rec, exist_ok=True)
            os.makedirs(buf, exist_ok=True)
        except OSError as ex:
            QMessageBox.warning(self, "Settings", f"Folder problem: {ex}")
            return
        w = self.work
        w.video_device, w.video_device_name = vd
        w.audio_source = self.cboAudio.currentData() or ""
        w.format_kind, w.width, w.height, w.fps = mode.kind, mode.width, mode.height, mode.fps
        w.encoder = enc
        w.bitrate_mbps = self.spinBitrate.value()
        w.buffer_minutes = self.spinBuffer.value()
        w.audio_offset_ms = self.spinAudioOffset.value()
        w.recordings_folder, w.buffer_folder = rec, buf
        w.roku_ip = self.txtRokuIp.text().strip()
        self.accept()
