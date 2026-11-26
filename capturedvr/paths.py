"""Where the app's own files live: next to the code when run from the project, or inside the
published program (PyStudio's Publish copies the packaging folder in with it)."""

import os

PKG_DIR = os.path.dirname(os.path.abspath(__file__))
APP_DIR = os.path.dirname(PKG_DIR)


def _first(*candidates):
    for c in candidates:
        if os.path.exists(c):
            return c
    return candidates[0]


GPU_DRIVER_SCRIPT = _first(os.path.join(APP_DIR, "install-gpu-driver.sh"),
                           os.path.join(APP_DIR, "packaging", "install-gpu-driver.sh"))
ICON = _first(os.path.join(APP_DIR, "packaging", "capture-dvr.png"),
              os.path.join(APP_DIR, "packaging", "capture-dvr.svg"))
