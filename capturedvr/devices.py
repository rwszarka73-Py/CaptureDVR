"""Asks the computer about the capture hardware: video devices, their modes, audio sources,
working H.264 encoders and the graphics chip.

Linux: V4L2 (v4l2-ctl when installed, else the driver directly), PipeWire/PulseAudio (pactl) or ALSA.
Windows: DirectShow, through FFmpeg."""

import glob
import json
import os
import re
from dataclasses import dataclass

from . import ffmpeg_tool
from .sysutil import IS_WINDOWS, run as _run

# V4L2 fourcc -> FFmpeg -input_format
FOURCC_TO_FFMPEG = {"YUYV": "yuyv422", "MJPG": "mjpeg", "NV12": "nv12", "YU12": "yuv420p"}

ALSA_PREFIX = "alsa:"          # audio_source values read with FFmpeg's ALSA input, e.g. "alsa:plughw:CARD=Video"


# ---------------------------------------------------------------- video devices
@dataclass
class VideoDevice:
    path: str   # Linux: stable /dev/v4l/by-id/... path when available, else /dev/videoN. Windows: DirectShow name
    node: str   # Linux: /dev/videoN it currently points to. Windows: DirectShow name
    name: str   # card name, e.g. "USB3 Video"

    def __str__(self):
        return self.name if IS_WINDOWS else f"{self.name}   ({self.node})"


def _card_name(node: str) -> str:
    _, out, _ = _run(["v4l2-ctl", "-d", node, "--info"], 5)
    m = re.search(r"Card type\s*:\s*(.+)", out)
    name = m.group(1).strip() if m else _sys_name(node)
    # "USB3 Video: USB3 Video" -> "USB3 Video"
    if ":" in name:
        a, b = [s.strip() for s in name.split(":", 1)]
        if a == b or b.startswith(a[:8]):
            name = a
    return name


def _sys_name(node: str) -> str:
    try:
        with open(f"/sys/class/video4linux/{os.path.basename(node)}/name", encoding="utf-8") as f:
            return f.read().strip() or os.path.basename(node)
    except OSError:
        return os.path.basename(node)


def _has_v4l2_ctl() -> bool:
    import shutil
    return shutil.which("v4l2-ctl") is not None


def _has_capture_formats(node: str) -> bool:
    if _has_v4l2_ctl():
        _, out, _ = _run(["v4l2-ctl", "-d", node, "--list-formats"], 5)
        return bool(re.search(r"\[\d+\]:", out))
    from . import v4l2
    return v4l2.is_capture_device(node)


def list_video_devices():
    """Capture-capable video devices."""
    if IS_WINDOWS:
        vids, _ = _dshow_devices()
        return [VideoDevice(n, n, n) for n in vids]
    devices, seen = [], set()
    for link in sorted(glob.glob("/dev/v4l/by-id/*-video-index*")):
        node = os.path.realpath(link)
        if node in seen or not _has_capture_formats(node):
            continue
        seen.add(node)
        devices.append(VideoDevice(link, node, _card_name(node)))
    for node in sorted(glob.glob("/dev/video*"), key=lambda p: int(re.sub(r"\D", "", p) or 0)):
        if node in seen or not _has_capture_formats(node):
            continue
        seen.add(node)
        devices.append(VideoDevice(node, node, _card_name(node)))
    return devices


def resolve_device(path: str) -> str:
    """Linux: current /dev/videoN for a stored path (by-id links survive replugging). Windows: the name."""
    if IS_WINDOWS:
        return path
    return os.path.realpath(path) if path else ""


def preferred_device_index(devices, saved_path=""):
    for i, d in enumerate(devices):
        if saved_path and d.path == saved_path:
            return i
    for pattern in (r"usb3 video", r"ms21|macrosilicon", r"capture|hdmi|cam link", r"usb video|uvc camera"):
        for i, d in enumerate(devices):
            if re.search(pattern, d.name, re.I) and not re.search(r"integrated|webcam", d.name, re.I):
                return i
    for i, d in enumerate(devices):
        if not re.search(r"integrated|webcam|facetime", d.name, re.I):
            return i
    return 0 if devices else -1


# ---------------------------------------------------------------- Windows: DirectShow (through FFmpeg)
def parse_dshow_devices(text: str):
    """(video names, audio names) from `ffmpeg -list_devices true -f dshow -i dummy`.
    Handles both layouts: '"Name" (video)' lines (FFmpeg 5+) and the older section headers."""
    vids, auds, section = [], [], None
    for line in text.splitlines():
        if "Alternative name" in line:
            continue
        if "DirectShow video devices" in line:
            section = vids
            continue
        if "DirectShow audio devices" in line:
            section = auds
            continue
        m = re.search(r'"([^"]+)"\s*(\((video|audio|none)\))?', line)
        if not m:
            continue
        name, kind = m.group(1), m.group(3)
        target = vids if kind == "video" else auds if kind == "audio" else section if kind is None else None
        if target is not None and name not in target:
            target.append(name)
    return vids, auds


def _dshow_devices():
    _, out, err = _run([ffmpeg_tool.exe(), "-hide_banner", "-list_devices", "true", "-f", "dshow", "-i", "dummy"], 20)
    return parse_dshow_devices(out + err)


def parse_dshow_modes(text: str):
    """Video modes from `ffmpeg -f dshow -list_options true -i video=NAME`. Each line gives a pixel format
    or codec with a size and an fps range; the top of the range is offered, and 30 fps too when it's inside."""
    modes = []
    for line in text.splitlines():
        m = re.search(r"(?:pixel_format|vcodec)=(\w+)\s+min s=(\d+)x(\d+) fps=([\d.]+)\s+max s=(\d+)x(\d+) fps=([\d.]+)",
                      line)
        if not m:
            continue
        kind = m.group(1)
        if kind not in ("yuyv422", "mjpeg", "nv12", "yuv420p"):
            continue
        w, h = int(m.group(5)), int(m.group(6))
        lo, hi = float(m.group(4)), float(m.group(7))
        rates = [round(hi, 3)]
        if lo <= 30 < hi - 0.5:
            rates.append(30.0)
        for fps in rates:
            if not any(x.kind == kind and x.width == w and x.height == h and abs(x.fps - fps) < 0.01 for x in modes):
                modes.append(VideoMode(kind, w, h, fps))
    modes.sort(key=lambda x: (x.width * x.height, x.fps, x.is_raw), reverse=True)
    return modes


# ---------------------------------------------------------------- video modes
@dataclass
class VideoMode:
    kind: str     # ffmpeg input format (yuyv422 / mjpeg)
    width: int
    height: int
    fps: float

    @property
    def is_raw(self):
        return self.kind != "mjpeg"

    def matches(self, s) -> bool:
        return (self.kind == s.format_kind and self.width == s.width and self.height == s.height
                and abs(self.fps - s.fps) < 0.01)

    def __str__(self):
        fmt = "uncompressed" if self.is_raw else "MJPEG"
        return f"{self.width}x{self.height} @ {fps_text(self.fps)} fps - {fmt}"


def fps_text(fps: float) -> str:
    return str(int(round(fps))) if abs(fps - round(fps)) < 0.01 else f"{fps:.2f}".rstrip("0").rstrip(".")


def parse_modes(text: str):
    modes, kind, size = [], None, None
    for line in text.splitlines():
        m = re.search(r"\[\d+\]:\s*'(\w+)'", line)
        if m:
            kind = FOURCC_TO_FFMPEG.get(m.group(1))
            size = None
            continue
        m = re.search(r"Size:\s*Discrete\s+(\d+)x(\d+)", line)
        if m:
            size = (int(m.group(1)), int(m.group(2)))
            continue
        m = re.search(r"Interval:.*\(([\d.]+)\s*fps\)", line)
        if m and kind and size:
            vm = VideoMode(kind, size[0], size[1], round(float(m.group(1)), 3))
            if not any(x.kind == vm.kind and x.width == vm.width and x.height == vm.height
                       and abs(x.fps - vm.fps) < 0.01 for x in modes):
                modes.append(vm)
    # Best first: biggest picture, then highest fps, then uncompressed.
    modes.sort(key=lambda x: (x.width * x.height, x.fps, x.is_raw), reverse=True)
    return modes


def list_modes(device_path: str):
    if IS_WINDOWS:
        _, out, err = _run([ffmpeg_tool.exe(), "-hide_banner", "-f", "dshow", "-list_options", "true",
                            "-i", f"video={device_path}"], 20)
        return parse_dshow_modes(out + err)
    node = resolve_device(device_path)
    if _has_v4l2_ctl():
        _, out, _ = _run(["v4l2-ctl", "-d", node, "--list-formats-ext"], 10)
        return parse_modes(out)
    from . import v4l2
    modes = []
    for fourcc, w, h, fps in v4l2.list_modes(node):
        kind = FOURCC_TO_FFMPEG.get(fourcc)
        if kind and not any(x.kind == kind and x.width == w and x.height == h and abs(x.fps - fps) < 0.01
                            for x in modes):
            modes.append(VideoMode(kind, w, h, round(fps, 3)))
    modes.sort(key=lambda x: (x.width * x.height, x.fps, x.is_raw), reverse=True)
    return modes


def default_mode_index(modes, settings=None):
    """Saved mode if present, otherwise 1080p30 (uncompressed preferred), otherwise the first."""
    if settings is not None:
        for i, m in enumerate(modes):
            if m.matches(settings):
                return i
    for want_raw in (True, False):
        for i, m in enumerate(modes):
            if (m.width, m.height) == (1920, 1080) and abs(m.fps - 30) < 0.5 and m.is_raw == want_raw:
                return i
    for i, m in enumerate(modes):
        if (m.width, m.height) == (1920, 1080):
            return i
    return 0 if modes else -1


# ---------------------------------------------------------------- audio
@dataclass
class AudioSource:
    name: str
    description: str

    def __str__(self):
        return self.description or self.name


def list_audio_sources():
    if IS_WINDOWS:
        _, auds = _dshow_devices()
        return [AudioSource(a, a) for a in auds]
    sources = []
    rc, out, _ = _run(["pactl", "-f", "json", "list", "sources"], 8)
    if rc == 0 and out.strip().startswith("["):
        try:
            for s in json.loads(out):
                name = s.get("name", "")
                if name.endswith(".monitor") or s.get("monitor_of_sink") not in (None, "", "n/a"):
                    continue
                sources.append(AudioSource(name, s.get("description", name)))
            return sources
        except Exception:
            sources = []
    rc, out, _ = _run(["pactl", "list", "short", "sources"], 8)
    for line in out.splitlines():
        parts = line.split("\t")
        if len(parts) >= 2 and not parts[1].endswith(".monitor"):
            sources.append(AudioSource(parts[1], parts[1]))
    if rc != 0 and not sources:          # no PipeWire/PulseAudio tools: the sound cards themselves
        sources = alsa_cards()
    return sources


def alsa_cards():
    """ALSA capture cards from /proc/asound (no tools needed)."""
    out = []
    for card_dir in sorted(glob.glob("/proc/asound/card[0-9]*")):     # wincheck: ignore - Linux only (sound cards)
        if not glob.glob(os.path.join(card_dir, "pcm*c")):
            continue                     # no capture side
        try:
            with open(os.path.join(card_dir, "id"), encoding="utf-8") as f:
                cid = f.read().strip()
        except OSError:
            continue
        desc = cid
        try:
            with open("/proc/asound/cards", encoding="utf-8") as f:
                m = re.search(rf"^\s*{re.escape(os.path.basename(card_dir)[4:])}\s+\[[^\]]*\]:\s*(.+)$", f.read(), re.M)
                if m:
                    desc = m.group(1).strip()
        except OSError:
            pass
        out.append(AudioSource(f"{ALSA_PREFIX}plughw:CARD={cid}", f"{desc} (ALSA)"))
    return out


def alsa_device_for(pulse_source: str) -> str:
    """The ALSA device behind a PipeWire/PulseAudio source, for an FFmpeg built without PulseAudio."""
    rc, out, _ = _run(["pactl", "-f", "json", "list", "sources"], 8)
    if rc == 0 and out.strip().startswith("["):
        try:
            for s in json.loads(out):
                if s.get("name") != pulse_source:
                    continue
                props = s.get("properties", {})
                card = props.get("alsa.card")
                dev = props.get("alsa.device", "0")
                if card is not None:
                    try:
                        with open(f"/proc/asound/card{card}/id", encoding="utf-8") as f:
                            return f"plughw:CARD={f.read().strip()},DEV={dev}"
                    except OSError:
                        return f"plughw:{card},{dev}"
        except Exception:
            pass
    return "default"


def preferred_audio_index(sources, video_name=""):
    """Index of the capture card's audio, or -1."""
    key = re.sub(r"\W+", "_", video_name or "").strip("_").lower()
    for i, s in enumerate(sources):
        if key and key in s.name.lower():
            return i
    if IS_WINDOWS and video_name:          # e.g. "Digital Audio Interface (USB3 Video)"
        for i, s in enumerate(sources):
            if video_name.lower() in s.name.lower():
                return i
    for pattern in (r"macrosilicon|ms21", r"usb3_video|usb3 video", r"usb.*video|capture|hdmi|digital audio interface"):
        for i, s in enumerate(sources):
            if re.search(pattern, s.name + " " + s.description, re.I):
                return i
    return -1


# ---------------------------------------------------------------- encoders / GPU
def render_device() -> str:
    if IS_WINDOWS:
        return ""
    nodes = sorted(glob.glob("/dev/dri/renderD*"))
    return nodes[0] if nodes else ""


def encoder_display(enc: str) -> str:
    return {"h264_vaapi": "GPU - VAAPI (Intel/AMD)",
            "h264_nvenc": "GPU - NVIDIA NVENC",
            "h264_qsv": "GPU - Intel Quick Sync",
            "h264_amf": "GPU - AMD AMF",
            "libx264": "CPU - software x264"}.get(enc, enc)


def _encodes(*args) -> bool:
    rc, _, _ = _run([ffmpeg_tool.exe(), "-hide_banner", "-loglevel", "error", *args], 20)
    return rc == 0


_TEST_SOURCE = ["-f", "lavfi", "-i", "color=c=black:s=1280x720:r=30", "-frames:v", "10"]


def detect_encoders():
    """H.264 encoders that actually work on this PC. Software x264 is always last."""
    found = []
    if IS_WINDOWS:
        if _encodes(*_TEST_SOURCE, "-pix_fmt", "yuv420p", "-c:v", "h264_nvenc", "-f", "null", "-"):
            found.append("h264_nvenc")
        if _encodes(*_TEST_SOURCE, "-pix_fmt", "nv12", "-c:v", "h264_qsv", "-f", "null", "-"):
            found.append("h264_qsv")
        if _encodes(*_TEST_SOURCE, "-pix_fmt", "nv12", "-c:v", "h264_amf", "-f", "null", "-"):
            found.append("h264_amf")
        found.append("libx264")
        return found
    rd = render_device()
    if rd and _encodes("-vaapi_device", rd, *_TEST_SOURCE, "-vf", "format=nv12,hwupload", "-c:v", "h264_vaapi",
                       "-f", "null", "-"):
        found.append("h264_vaapi")
    if _encodes(*_TEST_SOURCE, "-pix_fmt", "yuv420p", "-c:v", "h264_nvenc", "-f", "null", "-"):
        found.append("h264_nvenc")
    found.append("libx264")
    return found


@dataclass
class GpuInfo:
    vendor: str      # "intel", "amd", "nvidia" or "unknown"
    device_id: int
    name: str


def _vendor_of(name: str) -> str:
    n = name.lower()
    return ("nvidia" if "nvidia" in n or "geforce" in n or "quadro" in n else
            "amd" if "amd" in n or "radeon" in n else
            "intel" if "intel" in n else "unknown")


def detect_gpu() -> GpuInfo:
    if IS_WINDOWS:
        _, out, _ = _run(["powershell", "-NoProfile", "-NonInteractive", "-Command",
                          "(Get-CimInstance Win32_VideoController).Name"], 15)
        best = GpuInfo("unknown", 0, "")
        for line in out.splitlines():
            name = line.strip()
            v = _vendor_of(name)
            if name and (best.vendor == "unknown" or (best.vendor == "intel" and v in ("amd", "nvidia"))):
                best = GpuInfo(v, 0, name)
        return best
    vendors = {"0x8086": "intel", "0x1002": "amd", "0x10de": "nvidia"}
    best = None
    for card in sorted(glob.glob("/sys/class/drm/card[0-9]")):
        try:
            with open(os.path.join(card, "device", "vendor"), encoding="utf-8") as f:
                vid = f.read().strip()
            with open(os.path.join(card, "device", "device"), encoding="utf-8") as f:
                did = int(f.read().strip(), 16)
        except Exception:
            continue
        v = vendors.get(vid)
        if v and (best is None or (best.vendor == "intel" and v in ("amd", "nvidia"))):
            best = GpuInfo(v, did, "")
    if best is None:
        return GpuInfo("unknown", 0, "")
    _, out, _ = _run(["lspci"], 5)
    for line in out.splitlines():
        if re.search(r"vga|3d|display", line, re.I) and re.search(best.vendor, line, re.I):
            best.name = line.split(": ", 1)[-1].strip()
            break
    return best


def package_installed(pkg: str) -> bool:
    rc, out, _ = _run(["dpkg-query", "-W", "-f=${Status}", pkg], 5)
    return rc == 0 and "install ok installed" in out


@dataclass
class DriverSuggestion:
    package: str     # apt package to install, or "" when nothing can be installed automatically
    message: str


_GPU_ENCODERS = ("h264_vaapi", "h264_nvenc", "h264_qsv", "h264_amf")


def driver_suggestion(gpu: GpuInfo, encoders) -> DriverSuggestion:
    """What (if anything) would turn on GPU encoding for this machine."""
    if any(e in encoders for e in _GPU_ENCODERS):
        return DriverSuggestion("", "GPU encoding is working.")
    if IS_WINDOWS:
        site = {"intel": "Intel (intel.com/support)", "amd": "AMD (amd.com/support)",
                "nvidia": "NVIDIA (nvidia.com/drivers)"}.get(gpu.vendor)
        if site:
            return DriverSuggestion("", f"GPU encoding isn't available - using CPU. Installing the latest graphics "
                                        f"driver from {site} usually turns it on.")
        return DriverSuggestion("", "No supported graphics chip found - recording uses the CPU.")
    if gpu.vendor == "intel":
        # Broadwell (2014) and newer use the iHD driver; older chips use i965.
        pkg = "intel-media-va-driver-non-free" if gpu.device_id >= 0x1600 else "i965-va-driver-shaders"
        if package_installed(pkg):
            return DriverSuggestion("", f"Intel video driver ({pkg}) is installed but GPU encoding still fails - using CPU.")
        return DriverSuggestion(pkg, "Intel graphics found. Installing the Intel video driver turns on faster GPU recording.")
    if gpu.vendor == "amd":
        if package_installed("mesa-va-drivers"):
            return DriverSuggestion("", "AMD video driver is installed but GPU encoding still fails - using CPU.")
        return DriverSuggestion("mesa-va-drivers", "AMD graphics found. Installing the AMD video driver turns on GPU recording.")
    if gpu.vendor == "nvidia":
        return DriverSuggestion("", "NVIDIA graphics found. Install NVIDIA's driver with Ubuntu's "
                                    "'Additional Drivers' tool to turn on GPU recording.")
    return DriverSuggestion("", "No supported graphics chip found - recording uses the CPU.")
