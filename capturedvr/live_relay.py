"""Relays FFmpeg's live MPEG-TS output (read from its stdout pipe) to VLC over a
local HTTP connection on 127.0.0.1. TCP never drops data, so no frozen frames."""

import queue
import socket
import threading

MAX_QUEUED_CHUNKS = 2048   # a few seconds of video per viewer


class LiveRelay:
    def __init__(self):
        self._sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self._sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self._sock.bind(("127.0.0.1", 0))
        self._sock.listen(8)
        self.port = self._sock.getsockname()[1]
        self._clients = []
        self._lock = threading.Lock()
        self._closed = False
        threading.Thread(target=self._accept_loop, name="relay-accept", daemon=True).start()

    @property
    def url(self) -> str:
        return f"http://127.0.0.1:{self.port}/live.ts"

    def broadcast(self, data: bytes) -> None:
        """Called by the stdout reader for every chunk FFmpeg writes. Never blocks."""
        with self._lock:
            for client in list(self._clients):
                q, conn = client
                try:
                    q.put_nowait(data)
                except queue.Full:
                    # Viewer fell too far behind - disconnect it (Live TV reconnects).
                    self._clients.remove(client)
                    try:
                        conn.shutdown(socket.SHUT_RDWR)
                    except OSError:
                        pass

    def _accept_loop(self):
        while not self._closed:
            try:
                conn, _ = self._sock.accept()
            except OSError:
                break
            threading.Thread(target=self._serve, args=(conn,), name="relay-client", daemon=True).start()

    def _serve(self, conn: socket.socket):
        q = queue.Queue(maxsize=MAX_QUEUED_CHUNKS)
        client = None
        try:
            conn.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
            conn.settimeout(10)
            buf = b""
            while b"\r\n\r\n" not in buf and len(buf) < 16384:
                part = conn.recv(4096)
                if not part:
                    return
                buf += part
            conn.settimeout(None)
            conn.sendall(b"HTTP/1.1 200 OK\r\nContent-Type: video/mp2t\r\n"
                         b"Cache-Control: no-cache\r\nConnection: close\r\n\r\n")
            client = (q, conn)
            with self._lock:
                self._clients.append(client)
            while not self._closed:
                chunk = q.get()
                if chunk is None:
                    break
                conn.sendall(chunk)
        except OSError:
            pass  # VLC disconnected / app closing - normal
        finally:
            with self._lock:
                if client in self._clients:
                    self._clients.remove(client)
            try:
                conn.close()
            except OSError:
                pass

    def close(self):
        self._closed = True
        try:
            self._sock.close()
        except OSError:
            pass
        with self._lock:
            for q, conn in self._clients:
                try:
                    conn.shutdown(socket.SHUT_RDWR)
                except OSError:
                    pass
            self._clients.clear()
