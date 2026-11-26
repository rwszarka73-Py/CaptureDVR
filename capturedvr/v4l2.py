"""Linux only: reads a capture card's formats, sizes and frame rates straight from the V4L2 driver
(the same questions v4l2-ctl asks), so a clean Ubuntu needs no extra tools."""

import fcntl        # wincheck: ignore - this module is only used on Linux
import os
import struct

_CAPTURE = 1                       # V4L2_BUF_TYPE_VIDEO_CAPTURE
_CAP_VIDEO_CAPTURE = 0x00000001
_CAP_DEVICE_CAPS = 0x80000000


def _iowr(nr, size):
    return (3 << 30) | (size << 16) | (ord("V") << 8) | nr


def _ior(nr, size):
    return (2 << 30) | (size << 16) | (ord("V") << 8) | nr


VIDIOC_QUERYCAP = _ior(0, 104)              # struct v4l2_capability
VIDIOC_ENUM_FMT = _iowr(2, 64)              # struct v4l2_fmtdesc
VIDIOC_ENUM_FRAMESIZES = _iowr(74, 44)      # struct v4l2_frmsizeenum
VIDIOC_ENUM_FRAMEINTERVALS = _iowr(75, 52)  # struct v4l2_frmivalenum


def _open(node):
    return os.open(node, os.O_RDWR | os.O_NONBLOCK)


def is_capture_device(node: str) -> bool:
    try:
        fd = _open(node)
    except OSError:
        return False
    try:
        buf = bytearray(104)
        fcntl.ioctl(fd, VIDIOC_QUERYCAP, buf)
        caps, device_caps = struct.unpack_from("<II", buf, 84)
        use = device_caps if caps & _CAP_DEVICE_CAPS else caps
        if not use & _CAP_VIDEO_CAPTURE:
            return False
        return bool(_formats(fd))
    except OSError:
        return False
    finally:
        os.close(fd)


def _formats(fd):
    out = []
    for i in range(64):
        buf = bytearray(64)
        struct.pack_into("<II", buf, 0, i, _CAPTURE)
        try:
            fcntl.ioctl(fd, VIDIOC_ENUM_FMT, buf)
        except OSError:
            break
        pixfmt = struct.unpack_from("<I", buf, 44)[0]
        out.append(pixfmt)
    return out


def _fourcc(code: int) -> str:
    return "".join(chr((code >> (8 * i)) & 0xFF) for i in range(4)).strip()


def _sizes(fd, pixfmt):
    out = []
    for i in range(256):
        buf = bytearray(44)
        struct.pack_into("<II", buf, 0, i, pixfmt)
        try:
            fcntl.ioctl(fd, VIDIOC_ENUM_FRAMESIZES, buf)
        except OSError:
            break
        kind = struct.unpack_from("<I", buf, 8)[0]
        if kind == 1:                                   # discrete
            out.append(struct.unpack_from("<II", buf, 12))
        else:                                           # stepwise / continuous: offer the common sizes in range
            min_w, max_w, _sw, min_h, max_h, _sh = struct.unpack_from("<6I", buf, 12)
            for w, h in ((3840, 2160), (2560, 1440), (1920, 1080), (1280, 720), (720, 480), (640, 480)):
                if min_w <= w <= max_w and min_h <= h <= max_h:
                    out.append((w, h))
            break
    return out


def _rates(fd, pixfmt, w, h):
    out = []
    for i in range(64):
        buf = bytearray(52)
        struct.pack_into("<IIII", buf, 0, i, pixfmt, w, h)
        try:
            fcntl.ioctl(fd, VIDIOC_ENUM_FRAMEINTERVALS, buf)
        except OSError:
            break
        kind = struct.unpack_from("<I", buf, 16)[0]
        if kind == 1:                                   # discrete: an interval num/den seconds per frame
            num, den = struct.unpack_from("<II", buf, 20)
            if num:
                out.append(den / num)
        else:                                           # stepwise: min interval = max fps
            num, den, num2, den2 = struct.unpack_from("<4I", buf, 20)
            fast = den / num if num else 0
            slow = den2 / num2 if num2 else 0
            out += [r for r in (fast, 30.0) if r and slow <= r <= fast]
            break
    return out


def list_modes(node: str):
    """[(fourcc, width, height, fps)] the card offers."""
    modes = []
    try:
        fd = _open(node)
    except OSError:
        return modes
    try:
        for pixfmt in _formats(fd):
            for w, h in _sizes(fd, pixfmt):
                for fps in _rates(fd, pixfmt, w, h):
                    modes.append((_fourcc(pixfmt), w, h, fps))
    finally:
        os.close(fd)
    return modes
