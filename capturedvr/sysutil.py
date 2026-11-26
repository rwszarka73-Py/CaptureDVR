"""What differs between Windows and Linux: where files go, running helper programs without a
console window flashing up (Windows), and opening a folder in the file manager."""

import os
import subprocess
import sys

IS_WINDOWS = sys.platform == "win32"

# A windowed Windows program that starts a console program (ffmpeg, powershell) gets a black
# console window for each one unless it asks for none.
NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0) if IS_WINDOWS else 0


def _base_dirs():
    if IS_WINDOWS:
        roaming = os.environ.get("APPDATA") or os.path.join(os.path.expanduser("~"), "AppData", "Roaming")
        local = os.environ.get("LOCALAPPDATA") or os.path.join(os.path.expanduser("~"), "AppData", "Local")
        return os.path.join(roaming, "CaptureDVR"), os.path.join(local, "CaptureDVR")
    home = os.path.expanduser("~")
    return os.path.join(home, ".config", "capturedvr"), os.path.join(home, ".local", "share", "capturedvr")


CONFIG_DIR, DATA_DIR = _base_dirs()      # settings / schedules / remote  |  buffer, downloaded tools


def run(args, timeout=15, **kw):
    """subprocess.run with captured text output and no console window. Returns (code, stdout, stderr)."""
    try:
        p = subprocess.run(args, capture_output=True, text=True, errors="replace", timeout=timeout,
                           creationflags=NO_WINDOW, **kw)
        return p.returncode, p.stdout, p.stderr
    except subprocess.TimeoutExpired:
        return -1, "", "timeout"
    except (FileNotFoundError, PermissionError, OSError) as e:
        return -2, "", f"{args[0]} could not run: {e}"


def popen(args, **kw):
    """subprocess.Popen without a console window."""
    return subprocess.Popen(args, creationflags=NO_WINDOW, **kw)


def videos_dir() -> str:
    if not IS_WINDOWS:
        code, out, _ = run(["xdg-user-dir", "VIDEOS"], 3)
        out = out.strip()
        if code == 0 and out and out != os.path.expanduser("~"):
            return out
    return os.path.join(os.path.expanduser("~"), "Videos")


def open_folder(path: str) -> None:
    os.makedirs(path, exist_ok=True)
    if IS_WINDOWS:
        os.startfile(path)            # noqa: S606 - Explorer
    else:
        popen(["xdg-open", path], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
