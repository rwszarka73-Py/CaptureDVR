"""Capture DVR - entry point."""

import os
import sys


def main():
    from .player import vlc_available
    from .sysutil import IS_WINDOWS
    # VLC embeds its video through X11, so on a Wayland desktop run the app under XWayland.
    # (The built-in player, used when VLC isn't installed, works either way.)
    if (not IS_WINDOWS and vlc_available() and os.environ.get("WAYLAND_DISPLAY")
            and not os.environ.get("QT_QPA_PLATFORM")):
        os.environ["QT_QPA_PLATFORM"] = "xcb"

    from PySide6.QtWidgets import QApplication
    from .main_window import MainWindow

    app = QApplication(sys.argv)
    # Names that match the menu entry PyStudio's Publish creates (capturedvr.desktop,
    # StartupWMClass=CaptureDVR), so the taskbar shows the app's icon.
    app.setApplicationName("CaptureDVR")
    app.setApplicationDisplayName("Capture DVR")
    app.setDesktopFileName("capturedvr")
    w = MainWindow()
    w.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
