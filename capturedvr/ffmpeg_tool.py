"""Finds FFmpeg, or downloads the app's own copy the first time, so users never install anything.

Linux: the system's ffmpeg when there is one (Ubuntu's build has PipeWire/PulseAudio and VAAPI),
otherwise a static build in ~/.local/share/capturedvr/tools.
Windows: a build with DirectShow, NVENC, Quick Sync and AMF in %LOCALAPPDATA%\\CaptureDVR\\tools."""

import os
import shutil
import tarfile
import tempfile
import urllib.request
import zipfile

from .sysutil import DATA_DIR, IS_WINDOWS, run

TOOLS_DIR = os.path.join(DATA_DIR, "tools", "ffmpeg")
EXE = "ffmpeg.exe" if IS_WINDOWS else "ffmpeg"
OWN_COPY = os.path.join(TOOLS_DIR, EXE)

if IS_WINDOWS:
    SOURCES = ["https://github.com/BtbN/FFmpeg-Builds/releases/download/latest/ffmpeg-master-latest-win64-gpl.zip",
               "https://www.gyan.dev/ffmpeg/builds/ffmpeg-release-essentials.zip"]
else:
    SOURCES = ["https://github.com/BtbN/FFmpeg-Builds/releases/download/latest/ffmpeg-master-latest-linux64-gpl.tar.xz",
               "https://johnvansickle.com/ffmpeg/releases/ffmpeg-release-amd64-static.tar.xz"]

_devices_cache = {}


def path() -> str:
    """The ffmpeg to use, or "" when there is none yet."""
    if not IS_WINDOWS:
        system = shutil.which("ffmpeg")
        if system:
            return system
    if os.path.isfile(OWN_COPY) and (IS_WINDOWS or os.access(OWN_COPY, os.X_OK)):
        return OWN_COPY
    return shutil.which("ffmpeg") or ""


def exe() -> str:
    """For command lines: the ffmpeg path (falls back to plain 'ffmpeg' so errors still make sense)."""
    return path() or "ffmpeg"


def supports_input(fmt: str) -> bool:
    """Can this ffmpeg read from input device fmt (pulse, alsa, v4l2, dshow)?"""
    ff = path()
    if ff not in _devices_cache:
        _, out, err = run([exe(), "-hide_banner", "-devices"], 10)
        _devices_cache[ff] = out + err
    for line in _devices_cache[ff].splitlines():
        parts = line.split()
        if len(parts) >= 2 and "D" in parts[0] and parts[1] == fmt:
            return True
    return False


def download(progress=None) -> str:
    """Downloads and unpacks the app's own ffmpeg. progress(text) is called from this thread.
    Returns the path. Blocking - run it off the UI thread."""
    os.makedirs(TOOLS_DIR, exist_ok=True)
    errors = []
    for url in SOURCES:
        host = url.split("/")[2]
        suffix = ".zip" if url.endswith(".zip") else ".tar.xz"
        fd, archive = tempfile.mkstemp(prefix="capturedvr_ffmpeg_", suffix=suffix)
        os.close(fd)
        try:
            _fetch(url, archive, lambda t: progress and progress(f"Downloading FFmpeg from {host}... {t}"))
            progress and progress("Unpacking FFmpeg...")
            if not _extract(archive) or not os.path.isfile(OWN_COPY):
                raise RuntimeError("ffmpeg wasn't in the download")
            code, out, err = run([OWN_COPY, "-hide_banner", "-version"], 20)
            if code != 0 or not out.lower().startswith("ffmpeg"):
                raise RuntimeError((err or out).strip()[-300:] or "the downloaded ffmpeg doesn't run")
            _devices_cache.clear()
            return OWN_COPY
        except Exception as e:  # noqa: BLE001 - try the next source
            errors.append(f"{host}: {e}")
            for name in (EXE, "ffprobe.exe" if IS_WINDOWS else "ffprobe"):
                try:
                    os.remove(os.path.join(TOOLS_DIR, name))      # never leave a broken copy behind
                except OSError:
                    pass
        finally:
            try:
                os.remove(archive)
            except OSError:
                pass
    raise RuntimeError("Could not download FFmpeg:\n" + "\n".join(errors))


def _fetch(url, dest, report):
    req = urllib.request.Request(url, headers={"User-Agent": "CaptureDVR"})
    with urllib.request.urlopen(req, timeout=60) as r, open(dest, "wb") as f:
        total = int(r.headers.get("Content-Length") or 0)
        done = 0
        while True:
            chunk = r.read(1 << 20)
            if not chunk:
                break
            f.write(chunk)
            done += len(chunk)
            mb = done / 1048576
            report(f"{mb:.0f} of {total / 1048576:.0f} MB" if total else f"{mb:.0f} MB")


def _extract(archive) -> int:
    """Copies ffmpeg and ffprobe out of the archive (they sit in a versioned bin folder)."""
    wanted = {EXE, "ffprobe.exe" if IS_WINDOWS else "ffprobe"}
    count = 0

    def put(name, src):
        nonlocal count
        target = os.path.join(TOOLS_DIR, name)
        with open(target + ".new", "wb") as f:
            shutil.copyfileobj(src, f)
        if not IS_WINDOWS:
            os.chmod(target + ".new", 0o755)
        os.replace(target + ".new", target)
        count += 1

    if archive.endswith(".zip"):
        with zipfile.ZipFile(archive) as z:
            for info in z.infolist():
                name = os.path.basename(info.filename)
                if name in wanted and not info.is_dir():
                    with z.open(info) as src:
                        put(name, src)
    else:
        with tarfile.open(archive, "r:*") as tar:
            for m in tar:
                name = os.path.basename(m.name)
                if m.isfile() and name in wanted:
                    put(name, tar.extractfile(m))
    return count
