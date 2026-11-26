"""The video player inside the main window. On-screen text (REC badge, short messages) is drawn on top
of the video.

VLC is used when it's installed (Linux: embedded through X11, so the app runs under XWayland on a Wayland
desktop; Windows: embedded through the window handle). Without VLC a built-in Qt player is used, so the
app works with nothing extra installed. make_player() picks one."""

import os

from PySide6.QtCore import QEvent, QObject, QRectF, Qt, QUrl, Signal

from .sysutil import IS_WINDOWS

try:
    import vlc
    vlc.libvlc_get_version()        # libvlc itself must load, not just the python-vlc wrapper
except Exception as ex:  # noqa: BLE001
    vlc = None
    VLC_ERROR = str(ex)
else:
    VLC_ERROR = ""

# Marquee positions (bit flags, VLC's): 1 = left, 2 = right, 4 = top, 8 = bottom
POS_TOP_RIGHT = 6
POS_BOTTOM_LEFT = 9


def vlc_available() -> bool:
    return vlc is not None and os.environ.get("CAPTUREDVR_PLAYER", "").lower() != "builtin"


def make_player(video_widget):
    """VLC when it's installed and starts, else the built-in player."""
    if vlc_available():
        try:
            return Player(video_widget)
        except Exception:  # noqa: BLE001 - fall back to the built-in player
            pass
    return BuiltinPlayer(video_widget)


class Player(QObject):
    """VLC."""
    ended = Signal()
    error = Signal()
    name = "VLC"

    def __init__(self, video_widget):
        super().__init__()
        if vlc is None:
            raise RuntimeError("VLC (libvlc) is not available: " + VLC_ERROR)
        video_widget.setAttribute(Qt.WidgetAttribute.WA_NativeWindow, True)
        self._inst = vlc.Instance(["--no-video-title-show", "--quiet"])
        self._mp = self._inst.media_player_new()
        if IS_WINDOWS:
            self._mp.set_hwnd(int(video_widget.winId()))
        else:
            self._mp.set_xwindow(int(video_widget.winId()))
        # Let Qt get the mouse and keyboard (the remote), not VLC's video window.
        self._mp.video_set_mouse_input(False)
        self._mp.video_set_key_input(False)
        em = self._mp.event_manager()
        em.event_attach(vlc.EventType.MediaPlayerEndReached, lambda e: self.ended.emit())
        em.event_attach(vlc.EventType.MediaPlayerEncounteredError, lambda e: self.error.emit())
        self._media = None
        self._marquee = None

    def _play(self, mrl, options=()):
        m = self._inst.media_new(mrl)
        for o in options:
            m.add_option(o)
        self._mp.set_media(m)
        self._mp.play()
        self._media = m
        self._marquee = None   # re-apply the overlay on the new video

    def play_url(self, url, options=()):
        self._play(url, options)

    def play_file(self, path):
        self._play(path)

    def stop(self):
        self._mp.stop()

    def pause_toggle(self):
        self._mp.pause()

    def is_playing(self) -> bool:
        return bool(self._mp.is_playing())

    def time_ms(self) -> int:
        return max(0, self._mp.get_time())

    def length_ms(self) -> int:
        return max(0, self._mp.get_length())

    def set_time_ms(self, t: int):
        self._mp.set_time(int(max(0, t)))

    def position(self) -> float:
        return max(0.0, self._mp.get_position())

    def set_position(self, p: float):
        self._mp.set_position(float(p))

    def set_volume(self, v: int):
        self._mp.audio_set_volume(int(v))

    def toggle_mute(self) -> bool:
        self._mp.audio_set_mute(not self._mp.audio_get_mute())
        return bool(self._mp.audio_get_mute())

    def overlay(self, text: str, color=0xFFFFFF, position=POS_BOTTOM_LEFT, size=32):
        """On-screen text over the video ('' hides it). Cheap to call repeatedly."""
        state = (text, color, position, size)
        if state == self._marquee:
            return
        self._marquee = state
        o = vlc.VideoMarqueeOption
        if not text:
            self._mp.video_set_marquee_int(o.Enable, 0)
            return
        self._mp.video_set_marquee_int(o.Enable, 1)
        self._mp.video_set_marquee_int(o.Size, size)
        self._mp.video_set_marquee_int(o.Color, color)
        self._mp.video_set_marquee_int(o.Position, position)
        self._mp.video_set_marquee_int(o.Timeout, 0)
        # Older python-vlc builds call these marquee_X / marquee_Y.
        self._mp.video_set_marquee_int(getattr(o, "X", None) or getattr(o, "marquee_X"), 24)
        self._mp.video_set_marquee_int(getattr(o, "Y", None) or getattr(o, "marquee_Y"), 24)
        self._mp.video_set_marquee_string(o.Text, text)

    def release(self):
        try:
            self._mp.stop()
            self._mp.release()
            self._inst.release()
        except Exception:
            pass


class BuiltinPlayer(QObject):
    """Qt Multimedia (comes with PySide6): same controls as the VLC player, text drawn over the video."""
    ended = Signal()
    error = Signal()
    name = "built-in player"

    def __init__(self, video_widget):
        super().__init__()
        from PySide6.QtGui import QBrush, QColor, QPainter
        from PySide6.QtMultimedia import QAudioOutput, QMediaPlayer
        from PySide6.QtMultimediaWidgets import QGraphicsVideoItem
        from PySide6.QtWidgets import QFrame, QGraphicsScene, QGraphicsSimpleTextItem, QGraphicsView, QVBoxLayout

        self._QMediaPlayer = QMediaPlayer
        self._scene = QGraphicsScene(self)
        self._scene.setBackgroundBrush(QBrush(QColor("black")))
        self._view = QGraphicsView(self._scene, video_widget)
        self._view.setFrameShape(QFrame.Shape.NoFrame)
        self._view.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self._view.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self._view.setFocusPolicy(Qt.FocusPolicy.NoFocus)          # keys go to the window (the remote)
        self._view.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, True)
        self._view.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, True)
        self._view.setStyleSheet("background: black; border: none;")
        lay = video_widget.layout()
        if lay is None:
            lay = QVBoxLayout(video_widget)
            lay.setContentsMargins(0, 0, 0, 0)
        lay.addWidget(self._view)

        self._video = QGraphicsVideoItem()
        self._scene.addItem(self._video)
        self._text = QGraphicsSimpleTextItem()
        self._text.setZValue(10)
        self._text.setPen(QColor(0, 0, 0, 200))                    # dark outline so text reads on any picture
        self._scene.addItem(self._text)
        self._QColor = QColor

        self._mp = QMediaPlayer(self)
        self._audio = QAudioOutput(self)
        self._mp.setAudioOutput(self._audio)
        self._mp.setVideoOutput(self._video)
        self._mp.mediaStatusChanged.connect(self._status)
        self._mp.errorOccurred.connect(lambda *_: self.error.emit())
        self._video.nativeSizeChanged.connect(lambda *_: self._layout())
        self._view.viewport().installEventFilter(self)
        self._marquee = None
        self._layout()

    # ---- layout: video fills the view keeping its shape, text sits in a corner ----
    def eventFilter(self, obj, event):
        if event.type() == QEvent.Type.Resize:
            self._layout()
        return False

    def _layout(self):
        vp = self._view.viewport().size()
        w, h = max(1, vp.width()), max(1, vp.height())
        self._scene.setSceneRect(QRectF(0, 0, w, h))
        self._video.setSize(QRectF(0, 0, w, h).size())
        self._video.setPos(0, 0)
        self._place_text()

    def _place_text(self):
        if not self._marquee or not self._marquee[0]:
            return
        _text, _color, position, size = self._marquee
        rect = self._scene.sceneRect()
        font = self._text.font()
        font.setPixelSize(max(12, int(size * rect.height() / 1080 * 1.6)))   # VLC sizes are video pixels
        font.setBold(True)
        self._text.setFont(font)
        br = self._text.boundingRect()
        margin = max(12, rect.height() * 0.03)
        x = rect.width() - br.width() - margin if position & 2 else margin
        y = margin if position & 4 else rect.height() - br.height() - margin
        self._text.setPos(x, y)

    def _status(self, status):
        if status == self._QMediaPlayer.MediaStatus.EndOfMedia:
            self.ended.emit()

    # ---- controls ----
    def play_url(self, url, options=()):
        self._mp.setSource(QUrl(url))
        self._mp.play()

    def play_file(self, path):
        self._mp.setSource(QUrl.fromLocalFile(path))
        self._mp.play()

    def stop(self):
        self._mp.stop()

    def pause_toggle(self):
        if self.is_playing():
            self._mp.pause()
        else:
            self._mp.play()

    def is_playing(self) -> bool:
        return self._mp.playbackState() == self._QMediaPlayer.PlaybackState.PlayingState

    def time_ms(self) -> int:
        return max(0, self._mp.position())

    def length_ms(self) -> int:
        return max(0, self._mp.duration())

    def set_time_ms(self, t: int):
        self._mp.setPosition(int(max(0, t)))

    def position(self) -> float:
        d = self._mp.duration()
        return max(0.0, self._mp.position() / d) if d > 0 else 0.0

    def set_position(self, p: float):
        d = self._mp.duration()
        if d > 0:
            self._mp.setPosition(int(d * max(0.0, min(1.0, p))))

    def set_volume(self, v: int):
        self._audio.setVolume(max(0, min(100, int(v))) / 100.0)

    def toggle_mute(self) -> bool:
        self._audio.setMuted(not self._audio.isMuted())
        return self._audio.isMuted()

    def overlay(self, text: str, color=0xFFFFFF, position=POS_BOTTOM_LEFT, size=32):
        state = (text, color, position, size)
        if state == self._marquee:
            return
        self._marquee = state
        self._text.setVisible(bool(text))
        if text:
            self._text.setText(text)
            self._text.setBrush(self._QColor((color >> 16) & 255, (color >> 8) & 255, color & 255))
            self._place_text()

    def release(self):
        try:
            self._mp.stop()
            self._mp.setSource(QUrl())
        except Exception:
            pass
