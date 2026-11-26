"""Runs one FFmpeg process that reads the capture card (Linux: V4L2 + PipeWire/ALSA audio,
Windows: DirectShow), encodes once,
and sends it two places (tee muxer):
  1) 1-second MPEG-TS segments on disk (seg_000000.ts, ...) used for recording
  2) a continuous MPEG-TS stream on stdout, relayed to VLC for the live view.
Old segments are deleted to keep the temp buffer at the configured length."""

import collections
import glob
import os
import shutil
import subprocess
import threading
import time

from . import devices, ffmpeg_tool
from .live_relay import LiveRelay
from .sysutil import IS_WINDOWS, popen

SEGMENT_SECONDS = 1.0


def segment_name(index: int) -> str:
    return f"seg_{index:06d}.ts"


def buffer_segments(settings) -> int:
    return max(30, int(settings.buffer_minutes * 60 / SEGMENT_SECONDS))


def clean_buffer_root(root: str) -> None:
    """Deletes leftover run folders from previous sessions."""
    for d in glob.glob(os.path.join(root, "run_*")):
        shutil.rmtree(d, ignore_errors=True)


def build_arguments(s, folder: str, video_node: str, render_dev: str = "") -> list:
    """The full FFmpeg command line (without the leading 'ffmpeg')."""
    a = ["-hide_banner", "-loglevel", "warning", "-nostats", "-y"]
    vaapi = s.encoder == "h264_vaapi"
    if vaapi:
        a += ["-vaapi_device", render_dev or devices.render_device() or "/dev/dri/renderD128"]  # wincheck: ignore - VAAPI is Linux only

    # ---- Inputs: the capture card (video) and its audio ----
    has_audio = bool(s.audio_source)
    if IS_WINDOWS:
        # DirectShow: video and audio from one input, so they stay in sync
        a += ["-f", "dshow", "-rtbufsize", "1024M", "-thread_queue_size", "1024", "-audio_buffer_size", "80"]
        if s.format_kind == "mjpeg":
            a += ["-vcodec", "mjpeg"]
        elif s.format_kind:
            a += ["-pixel_format", s.format_kind]
        if s.width > 0 and s.height > 0:
            a += ["-video_size", f"{s.width}x{s.height}"]
        if s.fps > 0:
            a += ["-framerate", devices.fps_text(s.fps)]
        a += ["-i", f"video={video_node}" + (f":audio={s.audio_source}" if has_audio else "")]
        a += ["-map", "0:v:0"]
        if has_audio:
            a += ["-map", "0:a:0"]
    else:
        a += ["-f", "v4l2", "-thread_queue_size", "1024"]
        if s.format_kind:
            a += ["-input_format", s.format_kind]
        if s.width > 0 and s.height > 0:
            a += ["-video_size", f"{s.width}x{s.height}"]
        if s.fps > 0:
            a += ["-framerate", devices.fps_text(s.fps)]
        a += ["-i", video_node]
        if has_audio:
            a += ["-thread_queue_size", "1024"] + audio_input(s.audio_source)
        a += ["-map", "0:v:0"]
        if has_audio:
            a += ["-map", "1:a:0"]

    # ---- Filters: A/V sync correction (Settings > Audio delay) + GPU upload ----
    vf = []
    if has_audio and s.audio_offset_ms > 0:
        a += ["-af", f"adelay=delays={s.audio_offset_ms}:all=1"]
    elif has_audio and s.audio_offset_ms < 0:
        vf.append(f"setpts=PTS+{-s.audio_offset_ms / 1000.0:.3f}/TB")
    if vaapi:
        vf += ["format=nv12", "hwupload"]
    if vf:
        a += ["-vf", ",".join(vf)]

    # ---- Video encode ----
    br = max(1, s.bitrate_mbps)
    rate = ["-b:v", f"{br}M", "-maxrate", f"{int(br * 1.5 + 0.5)}M", "-bufsize", f"{br * 2}M"]
    if vaapi:
        a += ["-c:v", "h264_vaapi"] + rate
    elif s.encoder == "h264_nvenc":
        a += ["-c:v", "h264_nvenc", "-preset", "p4", "-pix_fmt", "yuv420p"] + rate
    elif s.encoder == "h264_qsv":
        a += ["-c:v", "h264_qsv", "-preset", "veryfast", "-pix_fmt", "nv12"] + rate
    elif s.encoder == "h264_amf":
        a += ["-c:v", "h264_amf", "-quality", "speed", "-pix_fmt", "nv12"] + rate
    else:
        a += ["-c:v", "libx264", "-preset", "veryfast", "-tune", "zerolatency", "-pix_fmt", "yuv420p"] + rate
    fps = s.fps if s.fps > 0 else 30.0
    a += ["-g", str(max(1, round(fps * SEGMENT_SECONDS))),
          "-force_key_frames", f"expr:gte(t,n_forced*{SEGMENT_SECONDS:g})"]

    # ---- Audio encode ----
    if has_audio:
        a += ["-c:a", "aac", "-b:a", "160k", "-ar", "48000", "-ac", "2"]

    # ---- Outputs ----
    seg_path = os.path.join(folder, "seg_%06d.ts")
    seg_spec = (f"[f=segment:segment_time={SEGMENT_SECONDS:g}:segment_format=mpegts:"
                f"segment_start_number=0:reset_timestamps=0]{seg_path}")
    a += ["-f", "tee", seg_spec + "|[f=mpegts:onfail=ignore]pipe:1"]
    return a


def audio_input(source: str) -> list:
    """Linux audio input arguments. PipeWire/PulseAudio when this FFmpeg can read it, else the same
    card through ALSA (some standalone FFmpeg builds have no PulseAudio support)."""
    if source.startswith(devices.ALSA_PREFIX):
        return ["-f", "alsa", "-i", source[len(devices.ALSA_PREFIX):]]
    if ffmpeg_tool.supports_input("pulse"):
        return ["-f", "pulse", "-i", source]
    return ["-f", "alsa", "-i", devices.alsa_device_for(source)]


class CaptureEngine:
    def __init__(self, settings, on_fault=None):
        self.settings = settings
        self.folder = os.path.join(settings.buffer_folder, "run_" + time.strftime("%Y%m%d_%H%M%S"))
        self.on_fault = on_fault           # called (from a background thread) with FFmpeg's last error lines
        self.protect_index = 1 << 62       # segments >= this are never deleted (recordings being saved)
        self.started_at = 0.0
        self._relay = LiveRelay()
        self._proc = None
        self._err = collections.deque(maxlen=25)
        self._writing = -1
        self._completed = -1
        self._oldest = 0
        self._stopping = False
        self._exited = False

    # ---- state ----
    @property
    def preview_url(self) -> str:
        return self._relay.url

    @property
    def completed_index(self) -> int:
        return self._completed

    @property
    def oldest_index(self) -> int:
        return self._oldest

    def segment_path(self, index: int) -> str:
        return os.path.join(self.folder, segment_name(index))

    def last_errors(self) -> str:
        return "\n".join(self._err) or "(FFmpeg gave no error output)"

    # ---- start / stop ----
    def start(self):
        os.makedirs(self.folder, exist_ok=True)
        node = devices.resolve_device(self.settings.video_device)
        if not node or (not IS_WINDOWS and not os.path.exists(node)):
            raise RuntimeError(f"Capture device not found: {self.settings.video_device_name or self.settings.video_device}\n"
                               "Is the capture card plugged in?")
        args = [ffmpeg_tool.exe()] + build_arguments(self.settings, self.folder, node)
        self._proc = popen(args, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                           stderr=subprocess.PIPE, cwd=self.folder, bufsize=0)
        self.started_at = time.time()
        threading.Thread(target=self._read_stdout, name="ffmpeg-live", daemon=True).start()
        threading.Thread(target=self._read_stderr, name="ffmpeg-err", daemon=True).start()

    def _read_stdout(self):
        out = self._proc.stdout
        try:
            while True:
                chunk = out.read(65536)
                if not chunk:
                    break
                self._relay.broadcast(chunk)
        except Exception:
            pass

    def _read_stderr(self):
        proc = self._proc
        try:
            for raw in iter(proc.stderr.readline, b""):
                self._err.append(raw.decode("utf-8", "replace").rstrip())
        except Exception:
            pass
        proc.wait()
        self._exited = True
        if not self._stopping and self.on_fault:
            self.on_fault(self.last_errors())

    def shutdown(self):
        """Stops FFmpeg gracefully (sends 'q'), killing it if needed."""
        self._stopping = True
        self._relay.close()
        p = self._proc
        if p is None:
            return
        try:
            if p.poll() is None:
                try:
                    p.stdin.write(b"q")
                    p.stdin.flush()
                except Exception:
                    pass
                try:
                    p.wait(4)
                except subprocess.TimeoutExpired:
                    p.kill()
                    p.wait(2)
        except Exception:
            pass
        self._proc = None

    def delete_folder(self):
        shutil.rmtree(self.folder, ignore_errors=True)

    # ---- polling ----
    def poll(self):
        """Call regularly (UI timer). Finds new segments and trims the buffer."""
        if self._proc is None and not self._exited:
            return
        w = self._writing
        while os.path.exists(self.segment_path(w + 1)):
            w += 1
        self._writing = w
        c = w if self._exited else w - 1
        self._completed = c

        target = min(c - buffer_segments(self.settings) + 1, self.protect_index)
        o = self._oldest
        while o < target and o <= c:
            try:
                os.remove(self.segment_path(o))
            except OSError:
                pass
            o += 1
        self._oldest = o
