#!/usr/bin/env python3
"""ZOCKZIEGEL – lokaler Spiele-Server.

Aufgaben
--------
* liefert das Spielemenue (software/www) und die Spiele (games/<id>/) per HTTP
  an den Browser auf dem Geraet aus (nur 127.0.0.1, kein Zugriff aus dem Netz),
* listet die installierten Spiele (/api/games),
* stellt Lautstaerke, Systemstatus und Ausschalten als kleine JSON-API bereit,
* meldet die MENU-Taste per Server-Sent-Events an das Menue (/api/events),
* kann Hardwaretasten pro Spiel auf andere Tastaturtasten umlegen (optional,
  benoetigt python3-evdev und /dev/uinput; ohne beides laeuft alles andere weiter).

Nur Python-Standardbibliothek; python3-evdev ist optional.

Start:   python3 server.py --config /etc/zockziegel/config.json
Test:    python3 server.py --games ../games --www ../www --port 8080 --fake-system
"""
from __future__ import annotations

import argparse
import json
import mimetypes
import os
import posixpath
import queue
import re
import shutil
import subprocess
import sys
import threading
import time
import urllib.parse
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

VERSION = "0.1.0"
HERE = os.path.dirname(os.path.abspath(__file__))

DEFAULT_CONFIG = {
    "bind": "127.0.0.1",
    "port": 8080,
    "www_dir": os.path.join(HERE, "..", "www"),
    "games_dir": os.path.join(HERE, "..", "games"),
    # Jedes Spiel bekommt eine eigene Herkunft (http://<id>.localhost:PORT/),
    # damit sich Spielstaende (localStorage/IndexedDB) nicht gegenseitig ueberschreiben.
    "origin_per_game": True,
    # ALSA-Mixer: Name des Lautstaerkereglers (siehe docs/04_software.md).
    "alsa_control": "PCM",
    "alsa_card": None,            # None = Standardkarte
    "volume_step": 6,
    "volume_min": 0,
    "volume_max": 100,
    # Tasten: Namen aus linux/input-event-codes.h
    "menu_keys": ["KEY_F13"],                 # MENU-Taste (der Pico sendet F13)
    "menu_combo": ["KEY_ENTER", "KEY_ESC"],   # START + SELECT gemeinsam halten
    "menu_combo_hold_s": 1.0,
    "volume_up_keys": ["KEY_VOLUMEUP"],
    "volume_down_keys": ["KEY_VOLUMEDOWN"],
    # Logische Tastennamen -> Standard-Tastencode (muss zu config.txt passen).
    "buttons": {
        "UP": "KEY_UP", "DOWN": "KEY_DOWN", "LEFT": "KEY_LEFT", "RIGHT": "KEY_RIGHT",
        "A": "KEY_SPACE", "B": "KEY_Z", "X": "KEY_X", "Y": "KEY_C",
        "START": "KEY_ENTER", "SELECT": "KEY_ESC", "MENU": "KEY_F13",
    },
    # Eingebaute Gamepad-Tasten (z. B. eines Handhelds) -> logische Tasten. Der Server
    # sendet dafuer die Tastaturcodes aus "buttons" ueber eine virtuelle Tastatur.
    # Beispiel: {"BTN_DPAD_UP": "UP", "BTN_EAST": "A", "BTN_MODE": "MENU"} – die Namen
    # des eigenen Geraets zeigt das Programm "evtest". Leer = aus (Pico-Tastatur).
    "gamepad_map": {},
    "gamepad_hat": False,         # Steuerkreuz als ABS_HAT0X/ABS_HAT0Y auswerten
    "poweroff_cmd": ["sudo", "-n", "/usr/sbin/poweroff"],
    "reboot_cmd": ["sudo", "-n", "/usr/sbin/reboot"],
    "fake_system": False,         # True: keine echten System-Befehle (PC-Test)
}

EXTRA_MIME = {
    ".js": "text/javascript", ".mjs": "text/javascript", ".json": "application/json",
    ".wasm": "application/wasm", ".webmanifest": "application/manifest+json",
    ".ogg": "audio/ogg", ".oga": "audio/ogg", ".opus": "audio/ogg", ".mp3": "audio/mpeg",
    ".wav": "audio/wav", ".m4a": "audio/mp4", ".webm": "video/webm", ".mp4": "video/mp4",
    ".webp": "image/webp", ".avif": "image/avif", ".svg": "image/svg+xml",
    ".glb": "model/gltf-binary", ".gltf": "model/gltf+json", ".bin": "application/octet-stream",
    ".ktx2": "image/ktx2", ".data": "application/octet-stream", ".map": "application/json",
    ".ttf": "font/ttf", ".woff": "font/woff", ".woff2": "font/woff2", ".txt": "text/plain",
    ".css": "text/css", ".html": "text/html", ".htm": "text/html", ".ico": "image/x-icon",
    ".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".gif": "image/gif",
}
TEXT_TYPES = ("text/", "application/json", "application/manifest+json", "image/svg+xml")
ID_RE = re.compile(r"^[a-z0-9][a-z0-9-]{0,39}$")


def log(*args):
    print(time.strftime("%H:%M:%S"), *args, file=sys.stderr, flush=True)


# --------------------------------------------------------------------------- #
# Spieleverzeichnis
# --------------------------------------------------------------------------- #
def scan_games(games_dir: str) -> list[dict]:
    """Liest alle Unterordner mit index.html bzw. game.json ein."""
    games = []
    try:
        names = sorted(os.listdir(games_dir))
    except OSError:
        return games
    for name in names:
        path = os.path.join(games_dir, name)
        if not os.path.isdir(path) or name.startswith((".", "_")):
            continue
        if not ID_RE.match(name):
            log(f"Spielordner uebersprungen (Name nur a-z, 0-9, '-' erlaubt): {name!r}")
            continue
        meta = {}
        manifest = os.path.join(path, "game.json")
        if os.path.isfile(manifest):
            try:
                with open(manifest, encoding="utf-8") as fh:
                    meta = json.load(fh)
                if not isinstance(meta, dict):
                    raise ValueError("game.json muss ein JSON-Objekt sein")
            except (OSError, ValueError) as exc:
                log(f"game.json fehlerhaft in {name}: {exc}")
                meta = {}
        entry = str(meta.get("entry", "index.html")).lstrip("/")
        if not os.path.isfile(os.path.join(path, entry)):
            continue
        keys = meta.get("keys") if isinstance(meta.get("keys"), dict) else {}
        games.append({
            "id": name,
            "title": str(meta.get("title", name)),
            "description": str(meta.get("description", "")),
            "type": str(meta.get("type", "2d")),
            "controls": str(meta.get("controls", "")),
            "icon": str(meta.get("icon", "")),
            "entry": entry,
            "keys": {str(k).upper(): str(v) for k, v in keys.items()},
            "order": meta.get("order", 100) if isinstance(meta.get("order", 100), (int, float)) else 100,
        })
    games.sort(key=lambda g: (g["order"], g["title"].lower()))
    return games


# --------------------------------------------------------------------------- #
# Systemfunktionen (Lautstaerke, Status, Ausschalten)
# --------------------------------------------------------------------------- #
class System:
    def __init__(self, cfg: dict):
        self.cfg = cfg
        self.fake = bool(cfg["fake_system"])
        self._fake_volume = 60
        self._lock = threading.Lock()

    def _amixer(self, *args) -> str:
        cmd = ["amixer", "-M"]            # -M: gehoerrichtige Skala statt roher dB-Werte
        if self.cfg["alsa_card"] is not None:
            cmd += ["-c", str(self.cfg["alsa_card"])]
        cmd += list(args)
        out = subprocess.run(cmd, capture_output=True, text=True, timeout=4)
        if out.returncode != 0:
            raise RuntimeError(out.stderr.strip() or "amixer fehlgeschlagen")
        return out.stdout

    def get_volume(self) -> int | None:
        if self.fake:
            return self._fake_volume
        try:
            text = self._amixer("sget", self.cfg["alsa_control"])
        except (OSError, RuntimeError, subprocess.TimeoutExpired) as exc:
            log("Lautstaerke lesen fehlgeschlagen:", exc)
            return None
        match = re.search(r"\[(\d{1,3})%\]", text)
        return int(match.group(1)) if match else None

    def set_volume(self, value: int) -> int | None:
        value = max(self.cfg["volume_min"], min(self.cfg["volume_max"], int(value)))
        with self._lock:
            if self.fake:
                self._fake_volume = value
                return value
            try:
                self._amixer("sset", self.cfg["alsa_control"], f"{value}%")
            except (OSError, RuntimeError, subprocess.TimeoutExpired) as exc:
                log("Lautstaerke setzen fehlgeschlagen:", exc)
                return None
        return self.get_volume()

    def change_volume(self, delta: int) -> int | None:
        current = self.get_volume()
        if current is None:
            return None
        return self.set_volume(current + delta)

    @staticmethod
    def _read(path: str) -> str | None:
        try:
            with open(path, encoding="ascii", errors="replace") as fh:
                return fh.read().strip()
        except OSError:
            return None

    def status(self) -> dict:
        temp = self._read("/sys/class/thermal/thermal_zone0/temp")
        throttled = None
        if not self.fake and shutil.which("vcgencmd"):
            try:
                out = subprocess.run(["vcgencmd", "get_throttled"], capture_output=True,
                                     text=True, timeout=3).stdout
                match = re.search(r"0x([0-9a-fA-F]+)", out)
                throttled = int(match.group(1), 16) if match else None
            except (OSError, subprocess.TimeoutExpired):
                pass
        uptime = self._read("/proc/uptime")
        mem = self._read("/proc/meminfo") or ""
        mem_avail = re.search(r"MemAvailable:\s+(\d+) kB", mem)
        return {
            "version": VERSION,
            "volume": self.get_volume(),
            "temp_c": round(int(temp) / 1000, 1) if temp and temp.lstrip("-").isdigit() else None,
            # Bit 0: Unterspannung jetzt, Bit 2: gedrosselt jetzt,
            # Bit 16/18: seit dem Start aufgetreten (Raspberry-Pi-Dokumentation zu get_throttled).
            "throttled": throttled,
            "undervoltage_now": bool(throttled & 0x1) if throttled is not None else None,
            "throttled_now": bool(throttled & 0x4) if throttled is not None else None,
            "uptime_s": int(float(uptime.split()[0])) if uptime else None,
            "mem_available_mb": int(mem_avail.group(1)) // 1024 if mem_avail else None,
        }

    def power(self, action: str) -> bool:
        cmd = {"poweroff": self.cfg["poweroff_cmd"], "reboot": self.cfg["reboot_cmd"]}.get(action)
        if not cmd:
            return False
        log("Systemaktion:", action)
        if self.fake:
            return True
        try:
            subprocess.run(["sync"], timeout=10)
            subprocess.Popen(cmd)
            return True
        except (OSError, subprocess.TimeoutExpired) as exc:
            log("Systemaktion fehlgeschlagen:", exc)
            return False


# --------------------------------------------------------------------------- #
# Ereignisverteiler (Server-Sent Events)
# --------------------------------------------------------------------------- #
class EventHub:
    def __init__(self):
        self._subs: set[queue.Queue] = set()
        self._lock = threading.Lock()

    def subscribe(self) -> queue.Queue:
        q: queue.Queue = queue.Queue(maxsize=32)
        with self._lock:
            self._subs.add(q)
        return q

    def unsubscribe(self, q: queue.Queue) -> None:
        with self._lock:
            self._subs.discard(q)

    def publish(self, event: str, data: dict | None = None) -> None:
        with self._lock:
            subs = list(self._subs)
        for q in subs:
            try:
                q.put_nowait((event, data or {}))
            except queue.Full:
                pass


# --------------------------------------------------------------------------- #
# Tastenlogik (ohne Hardware testbar)
# --------------------------------------------------------------------------- #
class ButtonLogic:
    """Wertet Tastenereignisse aus: MENU-Taste, START+SELECT-Kombination,
    Lautstaerketasten und die optionale Umbelegung pro Spiel.

    feed(code_name, value, now) -> Liste von Aktionen:
      ("menu",), ("volume", +1/-1), ("emit", code_name, value)
    feed_logical(button, value, now): dasselbe fuer eine Gamepad-Taste, die einer
      logischen Taste ("A", "UP", "MENU" ...) zugeordnet ist; liefert ("emit!", ...)
      = immer als Tastaturtaste senden.
    value: 1 = gedrueckt, 0 = losgelassen, 2 = Tastenwiederholung
    """

    def __init__(self, cfg: dict):
        self.menu_keys = set(cfg["menu_keys"])
        self.combo = list(cfg["menu_combo"])
        self.combo_hold = float(cfg["menu_combo_hold_s"])
        self.vol_up = set(cfg["volume_up_keys"])
        self.vol_down = set(cfg["volume_down_keys"])
        self.buttons = dict(cfg["buttons"])
        self.down: dict[str, float] = {}
        self.combo_fired = False
        self.remap: dict[str, str] = {}

    def set_remap(self, keys: dict | None) -> dict:
        """keys: {"A": "KEY_X", ...} – logischer Tastenname -> gewuenschter Tastencode."""
        remap = {}
        for button, target in (keys or {}).items():
            source = self.buttons.get(str(button).upper())
            target = str(target).upper()
            if source and target.startswith("KEY_") and source != target:
                remap[source] = target
        self.remap = remap
        return remap

    def feed(self, code: str, value: int, now: float) -> list[tuple]:
        actions: list[tuple] = []
        if value == 1:
            self.down[code] = now
        elif value == 0:
            self.down.pop(code, None)
            if not all(k in self.down for k in self.combo):
                self.combo_fired = False
        if code in self.menu_keys:
            if value == 1:
                actions.append(("menu",))
            return actions
        if code in self.vol_up or code in self.vol_down:
            if value in (1, 2):
                actions.append(("volume", 1 if code in self.vol_up else -1))
            return actions
        actions.append(("emit", self.remap.get(code, code), value))
        return actions

    def feed_logical(self, button: str, value: int, now: float) -> list[tuple]:
        code = self.buttons.get(str(button).upper())
        if code is None:
            return []
        return [("emit!", a[1], a[2]) if a[0] == "emit" else a for a in self.feed(code, value, now)]

    def feed_hat(self, axis: str, value: int, now: float) -> list[tuple]:
        """Steuerkreuz als Achse: axis "X" oder "Y", value -1/0/+1."""
        neg, pos = ("LEFT", "RIGHT") if axis == "X" else ("UP", "DOWN")
        actions: list[tuple] = []
        for button, active in ((neg, value < 0), (pos, value > 0)):
            code = self.buttons.get(button)
            if code and active != (code in self.down):
                actions += self.feed_logical(button, 1 if active else 0, now)
        return actions

    def poll(self, now: float) -> list[tuple]:
        """Regelmaessig aufrufen: erkennt die gehaltene START+SELECT-Kombination."""
        if self.combo and not self.combo_fired and all(k in self.down for k in self.combo):
            if now - max(self.down[k] for k in self.combo) >= self.combo_hold:
                self.combo_fired = True
                return [("menu",)]
        return []


class InputWatcher(threading.Thread):
    """Liest Tastenereignisse ueber evdev. Ohne python3-evdev beendet sich der
    Thread sofort; dann funktioniert alles ausser MENU-Taste und Umbelegung.

    UNGETESTET AUF ECHTER HARDWARE (in der Entwicklungsumgebung gab es kein
    /dev/input). Die Auswertelogik (ButtonLogic) ist per Selbsttest geprueft.
    """

    VIRTUAL_NAME = "ZOCKZIEGEL Tasten (virtuell)"

    def __init__(self, cfg: dict, hub: EventHub, system: System):
        super().__init__(daemon=True, name="input")
        self.cfg, self.hub, self.system = cfg, hub, system
        self.logic = ButtonLogic(cfg)
        self._pending_remap: dict | None = None
        self._remap_dirty = threading.Event()
        self.available = False

    def request_remap(self, keys: dict | None) -> None:
        self._pending_remap = keys or {}
        self._remap_dirty.set()

    def run(self) -> None:
        try:
            import evdev  # type: ignore
            from evdev import ecodes  # type: ignore
        except ImportError:
            log("python3-evdev nicht installiert – MENU-Taste/Umbelegung deaktiviert.")
            return
        import selectors

        self.available = True
        devices: dict[str, object] = {}
        selector = selectors.DefaultSelector()
        uinput = None
        grabbed = False
        last_scan = 0.0

        def key_name(code: int) -> str:
            name = ecodes.KEY.get(code) or ecodes.BTN.get(code) or f"KEY_{code}"
            return name[0] if isinstance(name, (list, tuple)) else name

        pad_map = {}
        for name, button in dict(self.cfg.get("gamepad_map") or {}).items():
            num = getattr(ecodes, str(name), None)
            if isinstance(num, int):
                pad_map[num] = str(button).upper()
            else:
                log("gamepad_map: unbekannter Tastenname", name)
        use_hat = bool(self.cfg.get("gamepad_hat"))
        if pad_map or use_hat:
            try:
                uinput = evdev.UInput(name=self.VIRTUAL_NAME)
            except (OSError, evdev.UInputError) as exc:
                log("uinput nicht verfuegbar – Gamepad-Tasten koennen nicht als Tastatur gesendet werden:", exc)

        def rescan() -> None:
            for path in evdev.list_devices():
                if path in devices:
                    continue
                try:
                    dev = evdev.InputDevice(path)
                    if dev.name == self.VIRTUAL_NAME or ecodes.EV_KEY not in dev.capabilities():
                        dev.close()
                        continue
                    devices[path] = dev
                    selector.register(dev, selectors.EVENT_READ, path)
                    if grabbed:
                        dev.grab()
                    log("Eingabegeraet:", path, dev.name)
                except OSError:
                    continue

        def set_grab(enable: bool) -> None:
            nonlocal grabbed, uinput
            if enable and uinput is None:
                try:
                    uinput = evdev.UInput(name=self.VIRTUAL_NAME)
                except (OSError, evdev.UInputError) as exc:
                    log("uinput nicht verfuegbar – Umbelegung deaktiviert:", exc)
                    self.logic.remap = {}
                    return
            for dev in devices.values():
                try:
                    dev.grab() if enable else dev.ungrab()
                except OSError:
                    pass
            grabbed = enable

        def handle(actions: list[tuple]) -> None:
            for action in actions:
                if action[0] == "menu":
                    self.hub.publish("menu")
                elif action[0] == "volume":
                    vol = self.system.change_volume(action[1] * self.cfg["volume_step"])
                    self.hub.publish("volume", {"volume": vol})
                elif uinput is not None and (action[0] == "emit!" or (action[0] == "emit" and grabbed)):
                    code = getattr(ecodes, action[1], None)
                    if code is not None:
                        uinput.write(ecodes.EV_KEY, code, action[2])
                        uinput.syn()

        while True:
            now = time.monotonic()
            if now - last_scan > 5:
                rescan()
                last_scan = now
            if self._remap_dirty.is_set():
                self._remap_dirty.clear()
                remap = self.logic.set_remap(self._pending_remap)
                want = bool(remap)
                if want != grabbed:
                    set_grab(want)
                log("Tastenumbelegung:", remap or "aus")
            for key, _ in selector.select(timeout=0.1):
                dev = devices.get(key.data)
                try:
                    for event in dev.read():
                        if event.type == ecodes.EV_KEY and event.code in pad_map:
                            handle(self.logic.feed_logical(pad_map[event.code], event.value, time.monotonic()))
                        elif event.type == ecodes.EV_KEY:
                            handle(self.logic.feed(key_name(event.code), event.value, time.monotonic()))
                        elif use_hat and event.type == ecodes.EV_ABS and event.code in (ecodes.ABS_HAT0X, ecodes.ABS_HAT0Y):
                            handle(self.logic.feed_hat("X" if event.code == ecodes.ABS_HAT0X else "Y", event.value, time.monotonic()))
                except OSError:
                    selector.unregister(dev)
                    devices.pop(key.data, None)
            handle(self.logic.poll(time.monotonic()))


# --------------------------------------------------------------------------- #
# HTTP
# --------------------------------------------------------------------------- #
class App:
    def __init__(self, cfg: dict):
        self.cfg = cfg
        self.www = os.path.realpath(cfg["www_dir"])
        self.games = os.path.realpath(cfg["games_dir"])
        self.system = System(cfg)
        self.hub = EventHub()
        self.input = InputWatcher(cfg, self.hub, self.system)
        self.current_game: str | None = None

    def game_url(self, game: dict) -> str:
        port = self.cfg["port"]
        if self.cfg["origin_per_game"]:
            return f"http://{game['id']}.localhost:{port}/{game['entry']}"
        return f"/games/{game['id']}/{game['entry']}"

    def list_games(self) -> list[dict]:
        games = scan_games(self.games)
        for game in games:
            game["url"] = self.game_url(game)
            if game["icon"]:
                game["icon_url"] = f"/games/{game['id']}/{game['icon'].lstrip('/')}"
        return games


def safe_join(root: str, rel: str) -> str | None:
    """Verhindert Pfadausbrueche (../) – gibt None zurueck, wenn rel root verlaesst."""
    rel = posixpath.normpath("/" + urllib.parse.unquote(rel)).lstrip("/")
    full = os.path.realpath(os.path.join(root, *rel.split("/"))) if rel else root
    if full != root and not full.startswith(root + os.sep):
        return None
    return full


class Handler(BaseHTTPRequestHandler):
    server_version = "Zockziegel/" + VERSION
    protocol_version = "HTTP/1.1"
    app: App

    def log_message(self, fmt, *args):  # ruhiger Betrieb
        if os.environ.get("ZZ_HTTP_LOG"):
            log(self.address_string(), fmt % args)

    # -- Hilfen ------------------------------------------------------------- #
    def _host_parts(self) -> tuple[str, str | None]:
        host = (self.headers.get("Host") or "").split(":")[0].lower()
        if host.endswith(".localhost"):
            sub = host[: -len(".localhost")]
            return host, sub if ID_RE.match(sub) else "__invalid__"
        return host, None

    def _send_json(self, obj, status=HTTPStatus.OK):
        body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)

    def _send_error(self, status: HTTPStatus, text: str = ""):
        body = (text or status.phrase).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)

    def _send_file(self, path: str):
        if os.path.isdir(path):
            path = os.path.join(path, "index.html")
        try:
            stat = os.stat(path)
            fh = open(path, "rb")
        except OSError:
            return self._send_error(HTTPStatus.NOT_FOUND, "Nicht gefunden")
        with fh:
            ext = os.path.splitext(path)[1].lower()
            ctype = EXTRA_MIME.get(ext) or mimetypes.guess_type(path)[0] or "application/octet-stream"
            if ctype.startswith(TEXT_TYPES) or ctype == "text/javascript":
                ctype += "; charset=utf-8"
            size, start, end = stat.st_size, 0, stat.st_size - 1
            status = HTTPStatus.OK
            rng = self.headers.get("Range")
            if rng:
                match = re.match(r"bytes=(\d*)-(\d*)$", rng.strip())
                if match and (match.group(1) or match.group(2)):
                    if match.group(1):
                        start = int(match.group(1))
                        end = min(int(match.group(2)), size - 1) if match.group(2) else size - 1
                    else:
                        start = max(0, size - int(match.group(2)))
                    if start > end or start >= size:
                        self.send_response(HTTPStatus.REQUESTED_RANGE_NOT_SATISFIABLE)
                        self.send_header("Content-Range", f"bytes */{size}")
                        self.send_header("Content-Length", "0")
                        self.end_headers()
                        return
                    status = HTTPStatus.PARTIAL_CONTENT
            length = end - start + 1
            self.send_response(status)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(length))
            self.send_header("Accept-Ranges", "bytes")
            # Immer neu validieren: nach dem Austausch von Spieldateien keine alten Staende.
            self.send_header("Cache-Control", "no-cache")
            self.send_header("Last-Modified", self.date_time_string(int(stat.st_mtime)))
            self.send_header("X-Content-Type-Options", "nosniff")
            if status == HTTPStatus.PARTIAL_CONTENT:
                self.send_header("Content-Range", f"bytes {start}-{end}/{size}")
            self.end_headers()
            if self.command == "HEAD":
                return
            fh.seek(start)
            remaining = length
            while remaining > 0:
                chunk = fh.read(min(65536, remaining))
                if not chunk:
                    break
                self.wfile.write(chunk)
                remaining -= len(chunk)

    def _read_json(self) -> dict | None:
        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            return None
        if length > 65536:
            return None
        try:
            data = json.loads(self.rfile.read(length) or b"{}")
        except ValueError:
            return None
        return data if isinstance(data, dict) else None

    def _api_allowed(self) -> bool:
        """Die API darf nur das Menue (Hauptherkunft) benutzen, nicht ein Spiel.
        Der Zusatzkopf erzwingt bei fremder Herkunft eine CORS-Vorabfrage, die
        dieser Server nie erlaubt."""
        _, sub = self._host_parts()
        if sub is not None:
            return False
        if self.command == "POST" and self.headers.get("X-Zockziegel") != "1":
            return False
        origin = self.headers.get("Origin")
        if origin:
            port = self.app.cfg["port"]
            return origin in (f"http://localhost:{port}", f"http://127.0.0.1:{port}")
        return True

    # -- Routen ------------------------------------------------------------- #
    def do_HEAD(self):
        self.do_GET()

    def do_GET(self):
        app = self.app
        url = urllib.parse.urlsplit(self.path)
        path = url.path
        _, sub = self._host_parts()
        if sub is not None:  # Spiel-Herkunft: http://<id>.localhost/
            if sub == "__invalid__":
                return self._send_error(HTTPStatus.NOT_FOUND)
            root = safe_join(app.games, sub)
            full = safe_join(root, path) if root and os.path.isdir(root) else None
            return self._send_file(full) if full else self._send_error(HTTPStatus.NOT_FOUND)
        if path.startswith("/api/"):
            if not self._api_allowed():
                return self._send_error(HTTPStatus.FORBIDDEN)
            if path == "/api/games":
                return self._send_json({"games": app.list_games()})
            if path == "/api/status":
                status = app.system.status()
                status["input_available"] = app.input.available
                status["current_game"] = app.current_game
                return self._send_json(status)
            if path == "/api/events":
                return self._events()
            return self._send_error(HTTPStatus.NOT_FOUND)
        if path.startswith("/games/"):
            full = safe_join(app.games, path[len("/games/"):])
            return self._send_file(full) if full else self._send_error(HTTPStatus.NOT_FOUND)
        full = safe_join(app.www, path)
        return self._send_file(full) if full else self._send_error(HTTPStatus.NOT_FOUND)

    def do_POST(self):
        app = self.app
        path = urllib.parse.urlsplit(self.path).path
        if not path.startswith("/api/") or not self._api_allowed():
            self.close_connection = True
            return self._send_error(HTTPStatus.FORBIDDEN)
        data = self._read_json()
        if data is None:
            return self._send_error(HTTPStatus.BAD_REQUEST, "JSON erwartet")
        if path == "/api/volume":
            if isinstance(data.get("value"), (int, float)):
                vol = app.system.set_volume(int(data["value"]))
            elif isinstance(data.get("delta"), (int, float)):
                vol = app.system.change_volume(int(data["delta"]))
            else:
                return self._send_error(HTTPStatus.BAD_REQUEST, "value oder delta fehlt")
            return self._send_json({"volume": vol})
        if path == "/api/power":
            ok = app.system.power(str(data.get("action", "")))
            return self._send_json({"ok": ok}, HTTPStatus.OK if ok else HTTPStatus.BAD_REQUEST)
        if path == "/api/debug/menu" and app.cfg["fake_system"]:
            # Nur im Testbetrieb (--fake-system): MENU-Taste ohne Hardware ausloesen.
            app.hub.publish("menu")
            return self._send_json({"ok": True})
        if path == "/api/session":
            game_id = data.get("game")
            keys = {}
            if isinstance(game_id, str):
                match = [g for g in app.list_games() if g["id"] == game_id]
                if not match:
                    return self._send_error(HTTPStatus.NOT_FOUND, "Spiel unbekannt")
                keys = match[0]["keys"]
                app.current_game = game_id
            else:
                app.current_game = None
            app.input.request_remap(keys)
            return self._send_json({"ok": True, "game": app.current_game, "keys": keys})
        return self._send_error(HTTPStatus.NOT_FOUND)

    def _events(self):
        hub = self.app.hub
        q = hub.subscribe()
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", "text/event-stream; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Connection", "close")
        self.end_headers()
        self.close_connection = True
        try:
            self.wfile.write(b"retry: 2000\n\nevent: hello\ndata: {}\n\n")
            self.wfile.flush()
            while True:
                try:
                    event, data = q.get(timeout=15)
                    payload = f"event: {event}\ndata: {json.dumps(data)}\n\n"
                except queue.Empty:
                    payload = ": ping\n\n"
                self.wfile.write(payload.encode("utf-8"))
                self.wfile.flush()
        except (BrokenPipeError, ConnectionResetError, OSError):
            pass
        finally:
            hub.unsubscribe(q)


def load_config(args) -> dict:
    cfg = dict(DEFAULT_CONFIG)
    if args.config:
        with open(args.config, encoding="utf-8") as fh:
            user = json.load(fh)
        unknown = set(user) - set(cfg)
        if unknown:
            log("Unbekannte Konfigurationsschluessel ignoriert:", ", ".join(sorted(unknown)))
        cfg.update({k: v for k, v in user.items() if k in cfg})
    for key in ("port", "bind", "games", "www"):
        value = getattr(args, key)
        if value is not None:
            cfg[{"games": "games_dir", "www": "www_dir"}.get(key, key)] = value
    if args.fake_system:
        cfg["fake_system"] = True
    if args.no_origin_per_game:
        cfg["origin_per_game"] = False
    return cfg


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="ZOCKZIEGEL Spiele-Server")
    parser.add_argument("--config")
    parser.add_argument("--port", type=int)
    parser.add_argument("--bind")
    parser.add_argument("--games")
    parser.add_argument("--www")
    parser.add_argument("--fake-system", action="store_true",
                        help="keine echten Systembefehle (zum Testen am PC)")
    parser.add_argument("--no-origin-per-game", action="store_true")
    parser.add_argument("--list", action="store_true", help="Spiele auflisten und beenden")
    args = parser.parse_args(argv)
    cfg = load_config(args)
    app = App(cfg)
    if args.list:
        print(json.dumps(app.list_games(), indent=2, ensure_ascii=False))
        return 0
    Handler.app = app
    httpd = ThreadingHTTPServer((cfg["bind"], cfg["port"]), Handler)
    httpd.daemon_threads = True
    app.input.start()
    log(f"ZOCKZIEGEL-Server {VERSION} auf http://{cfg['bind']}:{cfg['port']}/ – "
        f"Spiele: {app.games}")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
