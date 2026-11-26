"""Keeps the computer from sleeping while a recording is running or coming up (the screen may still turn off).
Linux: systemd-inhibit. Windows: SetThreadExecutionState."""

import subprocess

from .sysutil import IS_WINDOWS, popen

_proc = None
_awake = False

# Windows: SetThreadExecutionState flags
_ES_CONTINUOUS = 0x80000000
_ES_SYSTEM_REQUIRED = 0x00000001


def keep_awake(awake: bool):
    global _proc, _awake
    if IS_WINDOWS:
        if awake != _awake:
            try:
                import ctypes
                flags = _ES_CONTINUOUS | (_ES_SYSTEM_REQUIRED if awake else 0)
                ctypes.windll.kernel32.SetThreadExecutionState(flags)
                _awake = awake
            except Exception:
                pass
        return
    if awake and _proc is None:
        try:
            _proc = popen(["systemd-inhibit", "--what=sleep:idle", "--who=Capture DVR",
                           "--why=Recording or scheduled recording coming up", "--mode=block",
                           "sleep", "infinity"],
                          stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        except Exception:
            _proc = None
    elif not awake and _proc is not None:
        try:
            _proc.terminate()
        except Exception:
            pass
        _proc = None
