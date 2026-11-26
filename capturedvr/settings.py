"""User settings, saved to settings.json in the config folder
(Linux: ~/.config/capturedvr, Windows: %APPDATA%\\CaptureDVR).
Nothing about the capture hardware is hard-coded - everything is chosen in Settings."""

import json
import os
from dataclasses import asdict, dataclass, fields

from .sysutil import CONFIG_DIR, DATA_DIR, videos_dir

SETTINGS_PATH = os.path.join(CONFIG_DIR, "settings.json")


@dataclass
class AppSettings:
    # Capture device
    video_device: str = ""        # Linux: stable /dev/v4l/by-id/... path. Windows: DirectShow name, e.g. "USB3 Video"
    video_device_name: str = ""   # e.g. "USB3 Video"
    audio_source: str = ""        # Linux: PipeWire/PulseAudio source. Windows: DirectShow audio name ("" = no audio)
    format_kind: str = ""         # input format: "yuyv422" or "mjpeg"
    width: int = 0
    height: int = 0
    fps: float = 0.0
    # Encoding / buffer
    encoder: str = ""             # h264_vaapi, h264_nvenc, h264_qsv, h264_amf or libx264
    bitrate_mbps: int = 8
    buffer_minutes: int = 10
    audio_offset_ms: int = 0      # + delays audio, - delays video
    # Folders
    recordings_folder: str = ""
    buffer_folder: str = ""
    # Misc
    roku_ip: str = ""
    volume: int = 100

    def __post_init__(self):
        if not self.recordings_folder:
            self.recordings_folder = os.path.join(videos_dir(), "Capture DVR")
        if not self.buffer_folder:
            self.buffer_folder = os.path.join(DATA_DIR, "buffer")

    @property
    def is_capture_configured(self) -> bool:
        return bool(self.video_device and self.encoder and self.width > 0 and self.height > 0)

    def capture_signature(self) -> str:
        """Changes to any of these values require restarting the capture."""
        return "|".join(str(v) for v in (
            self.video_device, self.audio_source, self.format_kind, self.width, self.height, self.fps,
            self.encoder, self.bitrate_mbps, self.buffer_minutes, self.buffer_folder, self.audio_offset_ms))

    def clone(self) -> "AppSettings":
        return AppSettings(**asdict(self))

    @staticmethod
    def load() -> "AppSettings":
        try:
            with open(SETTINGS_PATH, encoding="utf-8") as f:
                data = json.load(f)
            known = {f.name for f in fields(AppSettings)}
            return AppSettings(**{k: v for k, v in data.items() if k in known})
        except Exception:
            return AppSettings()

    def save(self) -> None:
        try:
            os.makedirs(CONFIG_DIR, exist_ok=True)
            with open(SETTINGS_PATH, "w", encoding="utf-8") as f:
                json.dump(asdict(self), f, indent=2)
        except Exception:
            pass
