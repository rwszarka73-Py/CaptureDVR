"""Remote button mapping. USB-dongle remotes and FLIRC show up as keyboard keys.
Button ids are "key:modifiers" (Qt values). Saved to ~/.config/capturedvr/remote.json as buttonId -> actionId."""

import json
import os

from PySide6.QtCore import QKeyCombination, Qt
from PySide6.QtGui import QKeySequence

from .settings import CONFIG_DIR

REMOTE_PATH = os.path.join(CONFIG_DIR, "remote.json")

# (id, name, group)
ACTIONS = [
    ("Roku:Up", "Up", "Roku"),
    ("Roku:Down", "Down", "Roku"),
    ("Roku:Left", "Left", "Roku"),
    ("Roku:Right", "Right", "Roku"),
    ("Roku:Select", "OK / Select", "Roku"),
    ("Roku:Back", "Back", "Roku"),
    ("Roku:Home", "Home", "Roku"),
    ("Roku:Info", "Options (*)", "Roku"),
    ("Roku:Play", "Play / Pause", "Roku"),
    ("Roku:Rev", "Rewind", "Roku"),
    ("Roku:Fwd", "Fast-forward", "Roku"),
    ("Roku:InstantReplay", "Instant replay", "Roku"),
    ("Roku:Search", "Search", "Roku"),
    ("Record", "Record (start / stop)", "DVR"),
    ("Record30", "Record 30 minutes", "DVR"),
    ("Record60", "Record 1 hour", "DVR"),
    ("StopRecording", "Stop recording", "DVR"),
    ("LiveTV", "Live TV", "DVR"),
    ("Fullscreen", "TV mode (full screen) on/off", "App"),
    ("PCVolumeUp", "Volume up", "App"),
    ("PCVolumeDown", "Volume down", "App"),
    ("PCMute", "Mute", "App"),
]

_MOD_MASK = (Qt.KeyboardModifier.ControlModifier | Qt.KeyboardModifier.ShiftModifier |
             Qt.KeyboardModifier.AltModifier | Qt.KeyboardModifier.MetaModifier).value


def _int(x) -> int:
    """Qt enums/flags -> int (PySide6 flags have no __int__)."""
    return x if isinstance(x, int) else int(getattr(x, "value", x))
IGNORED_KEYS = {Qt.Key.Key_Control, Qt.Key.Key_Shift, Qt.Key.Key_Alt, Qt.Key.Key_Meta,
                Qt.Key.Key_AltGr, Qt.Key.Key_unknown}


def key_id(key, modifiers=0) -> str:
    return f"{_int(key)}:{_int(modifiers) & _MOD_MASK}"


def event_id(event) -> str:
    return key_id(event.key(), event.modifiers())


def button_name(bid: str) -> str:
    try:
        k, m = (int(x) for x in bid.split(":"))
        text = QKeySequence(QKeyCombination(Qt.KeyboardModifier(m), Qt.Key(k))).toString()
        return text or f"Key {k:#x}"
    except Exception:
        return bid


def action_name(aid: str) -> str:
    for i, n, _ in ACTIONS:
        if i == aid:
            return n
    return aid


def defaults() -> dict:
    K = Qt.Key
    d = {}

    def put(key, action):
        d[key_id(key)] = action

    put(K.Key_Up, "Roku:Up"); put(K.Key_Down, "Roku:Down")
    put(K.Key_Left, "Roku:Left"); put(K.Key_Right, "Roku:Right")
    put(K.Key_Return, "Roku:Select"); put(K.Key_Enter, "Roku:Select")
    put(K.Key_Escape, "Roku:Back"); put(K.Key_Backspace, "Roku:Back"); put(K.Key_Back, "Roku:Back")
    put(K.Key_Home, "Roku:Home"); put(K.Key_HomePage, "Roku:Home")
    put(K.Key_Menu, "Roku:Info")
    put(K.Key_Space, "Roku:Play"); put(K.Key_MediaTogglePlayPause, "Roku:Play")
    put(K.Key_MediaPlay, "Roku:Play"); put(K.Key_MediaPause, "Roku:Play")
    put(K.Key_MediaNext, "Roku:Fwd"); put(K.Key_MediaPrevious, "Roku:Rev")
    put(K.Key_MediaStop, "StopRecording"); put(K.Key_MediaRecord, "Record")
    put(K.Key_VolumeUp, "PCVolumeUp"); put(K.Key_VolumeDown, "PCVolumeDown"); put(K.Key_VolumeMute, "PCMute")
    put(K.Key_R, "Record"); put(K.Key_L, "LiveTV"); put(K.Key_F11, "Fullscreen")
    return d


def load() -> dict:
    try:
        with open(REMOTE_PATH, encoding="utf-8") as f:
            d = json.load(f)
        if isinstance(d, dict):
            return d
    except Exception:
        pass
    return defaults()


def save(m: dict):
    try:
        os.makedirs(CONFIG_DIR, exist_ok=True)
        with open(REMOTE_PATH, "w", encoding="utf-8") as f:
            json.dump(m, f, indent=2)
    except Exception:
        pass
