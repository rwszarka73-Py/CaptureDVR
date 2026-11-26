"""Roku External Control Protocol (ECP) - controls the Roku over your network (port 8060).
On the Roku: Settings > System > Advanced system settings > Control by mobile apps > Network access = Default."""

import re
import socket
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from dataclasses import dataclass

TIMEOUT = 4


@dataclass
class RokuApp:
    id: str
    name: str

    def __str__(self):
        return self.name


class RokuEcp:
    def __init__(self, ip=""):
        self.ip = ip

    @property
    def base(self):
        return f"http://{self.ip}:8060"

    def _post(self, path):
        req = urllib.request.Request(self.base + path, data=b"", method="POST")
        with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
            r.read()

    def _get(self, path) -> str:
        with urllib.request.urlopen(self.base + path, timeout=TIMEOUT) as r:
            return r.read().decode("utf-8", "replace")

    def keypress(self, key: str):
        self._post("/keypress/" + key)

    def launch(self, app_id: str):
        self._post("/launch/" + urllib.parse.quote(app_id))

    def apps(self):
        root = ET.fromstring(self._get("/query/apps"))
        apps = [RokuApp(a.get("id", ""), (a.text or "").strip()) for a in root.iter("app")]
        return sorted([a for a in apps if a.id], key=lambda a: a.name.lower())

    def device_name(self) -> str:
        root = ET.fromstring(self._get("/query/device-info"))
        for tag in ("user-device-name", "friendly-device-name", "model-name"):
            el = root.find(tag)
            if el is not None and (el.text or "").strip():
                return el.text.strip()
        return "Roku"

    def run_schedule_actions(self, app_id: str, key_sequence: str):
        """Scheduled-recording setup: optionally open an app, then press the key sequence. Blocking."""
        if app_id:
            self.keypress("Home")
            time.sleep(2)
            self.launch(app_id)
            time.sleep(10)  # give the app time to load
        self.run_key_sequence(key_sequence)

    def run_key_sequence(self, sequence: str):
        """Comma-separated keys, e.g. "Down,Down,Select". "Wait:3" pauses 3 s, "Text:ESPN" types letters."""
        for raw in (sequence or "").split(","):
            token = raw.strip()
            if not token:
                continue
            if token.lower().startswith("wait:"):
                try:
                    time.sleep(max(0.0, min(120.0, float(token[5:]))))
                except ValueError:
                    pass
                continue
            if token.lower().startswith("text:"):
                for ch in token[5:]:
                    self.keypress("Lit_" + urllib.parse.quote(ch, safe=""))
                    time.sleep(0.15)
            else:
                self.keypress(token)
            time.sleep(0.7)

    @staticmethod
    def discover(timeout=3.0):
        """Finds a Roku on the local network with SSDP. Returns its IP or None."""
        msg = ("M-SEARCH * HTTP/1.1\r\nHost: 239.255.255.250:1900\r\n"
               "Man: \"ssdp:discover\"\r\nST: roku:ecp\r\n\r\n").encode()
        rx = re.compile(r"LOCATION:\s*http://([\d.]+):8060", re.I)
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM, socket.IPPROTO_UDP)
        try:
            s.setsockopt(socket.IPPROTO_IP, socket.IP_MULTICAST_TTL, 2)
            s.settimeout(0.5)
            for _ in range(2):
                s.sendto(msg, ("239.255.255.250", 1900))
            end = time.time() + timeout
            while time.time() < end:
                try:
                    data, _ = s.recvfrom(2048)
                except socket.timeout:
                    continue
                m = rx.search(data.decode("ascii", "replace"))
                if m:
                    return m.group(1)
        except OSError:
            pass
        finally:
            s.close()
        return None
