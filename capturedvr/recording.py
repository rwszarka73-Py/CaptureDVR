"""Turns a range of buffer segments into a saved recording (.mp4)."""

import os
import re
import subprocess

from . import ffmpeg_tool
from .capture_engine import segment_name
from .sysutil import NO_WINDOW


def unique_path(folder: str, base_name: str) -> str:
    os.makedirs(folder, exist_ok=True)
    safe = re.sub(r'[/\\:*?"<>|]', "_", base_name).strip() or "Recording"
    p = os.path.join(folder, safe + ".mp4")
    n = 2
    while os.path.exists(p) or os.path.exists(p[:-4] + ".ts"):
        p = os.path.join(folder, f"{safe} ({n}).mp4")
        n += 1
    return p


def save(segment_folder: str, start_index: int, end_index: int, out_mp4: str) -> str:
    """Joins segments start..end into one .ts, then remuxes to .mp4 (no re-encode).
    If the remux fails the .ts is kept instead. Returns the saved file path. Blocking - run in a thread."""
    if end_index < start_index:
        raise RuntimeError("The recording is empty (no video was captured).")
    temp_ts = out_mp4[:-4] + ".partial.ts"
    copied = 0
    with open(temp_ts, "wb") as dst:
        for i in range(start_index, end_index + 1):
            p = os.path.join(segment_folder, segment_name(i))
            if not os.path.exists(p):
                continue
            with open(p, "rb") as src:
                while True:
                    b = src.read(1 << 20)
                    if not b:
                        break
                    dst.write(b)
            copied += 1
    if copied == 0:
        _try_delete(temp_ts)
        raise RuntimeError("No video segments were found for this recording.")

    try:
        rc = subprocess.run([ffmpeg_tool.exe(), "-hide_banner", "-loglevel", "error", "-y", "-i", temp_ts,
                             "-map", "0", "-c", "copy", "-movflags", "+faststart", out_mp4],
                            capture_output=True, timeout=30 * 60, creationflags=NO_WINDOW).returncode
    except subprocess.TimeoutExpired:
        rc = -1
    if rc == 0 and os.path.exists(out_mp4):
        _try_delete(temp_ts)
        return out_mp4
    # Remux failed - keep the MPEG-TS file (plays fine in VLC/Roku).
    _try_delete(out_mp4)
    ts_out = out_mp4[:-4] + ".ts"
    os.replace(temp_ts, ts_out)
    return ts_out


def _try_delete(p):
    try:
        if os.path.exists(p):
            os.remove(p)
    except OSError:
        pass
