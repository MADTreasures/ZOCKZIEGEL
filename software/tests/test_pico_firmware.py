#!/usr/bin/env python3
"""Durchlauf der Pico-Firmware (software/pico/code.py, boot.py) am PC mit
nachgebildeten CircuitPython-Modulen. Prueft nur die Logik – kein Ersatz fuer den
Test auf dem echten Pico.   Aufruf: python3 software/tests/test_pico_firmware.py"""
import os
import sys
import types

PICO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "pico")
sys.path.insert(0, os.path.join(PICO, "lib"))


class Pin:
    def __init__(self, name):
        self.name = name


board = types.ModuleType("board")
for i in range(29):
    setattr(board, f"GP{i}", Pin(f"GP{i}"))
sys.modules["board"] = board
micropython = types.ModuleType("micropython")       # CircuitPython-Eigenheit: const() gibt den Wert zurueck
micropython.const = lambda v: v
sys.modules["micropython"] = micropython


class Event:
    def __init__(self, key_number, pressed):
        self.key_number, self.pressed = key_number, pressed


class Queue:
    def __init__(self, events):
        self.events = list(events)

    def get(self):
        return self.events.pop(0) if self.events else None


SCRIPT = []
keypad = types.ModuleType("keypad")


class Keys:
    def __init__(self, pins, value_when_pressed, pull, interval):
        assert len(pins) == 11 and value_when_pressed is False and pull is True
        assert len({p.name for p in pins}) == 11, "Pins doppelt belegt"
        self.events = Queue(SCRIPT)


keypad.Keys = Keys
sys.modules["keypad"] = keypad

REPORTS = []


class Device:
    usage_page, usage = 0x01, 0x06
    KEYBOARD = "kbd"

    def send_report(self, report, *args):
        REPORTS.append(bytes(report))

    last_received_report = None


usb_hid = types.ModuleType("usb_hid")
usb_hid.Device = Device
usb_hid.devices = [Device()]
usb_hid.enabled = None
usb_hid.enable = lambda devs: setattr(usb_hid, "enabled", devs)
sys.modules["usb_hid"] = usb_hid

# ---- boot.py: START nicht gedrueckt -> Laufwerk und Konsole aus -----------------
calls = []
digitalio = types.ModuleType("digitalio")


class DIO:
    value = True                                    # Pull-up: nicht gedrueckt

    def __init__(self, pin):
        assert pin.name == "GP10"

    def switch_to_input(self, pull):
        pass

    def deinit(self):
        pass


digitalio.DigitalInOut = DIO
digitalio.Pull = types.SimpleNamespace(UP="up")
sys.modules["digitalio"] = digitalio
for name, attr in (("storage", "disable_usb_drive"), ("usb_cdc", "disable"), ("usb_midi", "disable")):
    mod = types.ModuleType(name)
    setattr(mod, attr, lambda n=name: calls.append(n))
    sys.modules[name] = mod
exec(compile(open(os.path.join(PICO, "boot.py"), encoding="utf-8").read(), "boot.py", "exec"), {})
assert sorted(calls) == ["storage", "usb_cdc", "usb_midi"], calls
assert usb_hid.enabled == ("kbd",)
calls.clear()
DIO.value = False                                   # START gehalten -> Wartungsmodus
exec(compile(open(os.path.join(PICO, "boot.py"), encoding="utf-8").read(), "boot.py", "exec"), {})
assert calls == ["usb_midi"], calls

# ---- code.py --------------------------------------------------------------------
src = open(os.path.join(PICO, "code.py"), encoding="utf-8").read()
assert src.rstrip().endswith("main()")
ns = {}
exec(compile(src.rstrip()[: -len("main()")], "code.py", "exec"), ns)
names = [t[0] for t in ns["TASTEN"]]
assert names == ["UP", "DOWN", "LEFT", "RIGHT", "A", "B", "X", "Y", "START", "SELECT", "MENU"]


def keys_in(report):
    return sorted(b for b in report[2:] if b)


# A druecken, RIGHT druecken, A loslassen, RIGHT loslassen
SCRIPT[:] = [Event(4, True), Event(3, True), Event(4, False), Event(3, False)]
ns["main"](durchlaeufe=10)
assert [keys_in(r) for r in REPORTS] == [[0x2C], [0x2C, 0x4F], [0x4F], []], REPORTS

# 7 Tasten gleichzeitig: die 7. wird ignoriert, Loslassen bleibt konsistent
REPORTS.clear()
SCRIPT[:] = [Event(i, True) for i in range(7)] + [Event(6, False), Event(0, False)]
ns["main"](durchlaeufe=20)
assert len(keys_in(REPORTS[5])) == 6 and len(REPORTS) == 7, len(REPORTS)
assert len(keys_in(REPORTS[-1])) == 5

# MENU sendet F13 (0x68)
REPORTS.clear()
SCRIPT[:] = [Event(10, True), Event(10, False)]
ns["main"](durchlaeufe=5)
assert keys_in(REPORTS[0]) == [0x68]

# Tastencodes passen zur Server-Konfiguration
sys.path.insert(0, os.path.join(PICO, "..", "zockziegel"))
import server  # noqa: E402
HID2LINUX = {0x52: "KEY_UP", 0x51: "KEY_DOWN", 0x50: "KEY_LEFT", 0x4F: "KEY_RIGHT", 0x2C: "KEY_SPACE", 0x1D: "KEY_Z",
             0x1B: "KEY_X", 0x06: "KEY_C", 0x28: "KEY_ENTER", 0x29: "KEY_ESC", 0x68: "KEY_F13"}
for name, _pin, code in ns["TASTEN"]:
    assert server.DEFAULT_CONFIG["buttons"][name] == HID2LINUX[code], (name, hex(code))
assert "KEY_F13" in server.DEFAULT_CONFIG["menu_keys"]
print("OK – Pico-Firmware-Logik bestanden")
