# code.py – ZOCKZIEGEL Tastenplatine (Raspberry Pi Pico, CircuitPython 9 oder neuer)
#
# Elf Taster haengen je zwischen einem GPIO und GND (interner Pull-up, keine
# Matrix -> beliebige Tasten gleichzeitig, kein "Ghosting"). Der Pico meldet sie
# dem Raspberry Pi als normale USB-Tastatur. Die Entprellung uebernimmt das
# Modul "keypad" (Abtastung alle 10 ms, laenger als das Prellen der Taster).
#
# Belegung aendern: einfach die Tabelle TASTEN anpassen. Die Tastencodes muessen
# zu "buttons" in /etc/zockziegel/config.json passen (siehe docs/04_software.md).
#
# Benoetigt den Ordner lib/adafruit_hid (liegt bei, MIT-Lizenz, Adafruit).
#
# UNGETESTET AUF ECHTER HARDWARE. Die Logik wurde am PC mit nachgebildeten
# Modulen durchlaufen (software/tests/test_pico_firmware.py).
import time

import board
import keypad
import usb_hid
from adafruit_hid.keyboard import Keyboard
from adafruit_hid.keycode import Keycode

#        Name      Pico-Pin   gesendete Taste      Bedeutung im Browser
TASTEN = (
    ("UP",     board.GP2,  Keycode.UP_ARROW),     # ArrowUp
    ("DOWN",   board.GP3,  Keycode.DOWN_ARROW),   # ArrowDown
    ("LEFT",   board.GP4,  Keycode.LEFT_ARROW),   # ArrowLeft
    ("RIGHT",  board.GP5,  Keycode.RIGHT_ARROW),  # ArrowRight
    ("A",      board.GP6,  Keycode.SPACE),        # Space
    ("B",      board.GP7,  Keycode.Z),            # KeyZ
    ("X",      board.GP8,  Keycode.X),            # KeyX
    ("Y",      board.GP9,  Keycode.C),            # KeyC
    ("START",  board.GP10, Keycode.ENTER),        # Enter
    ("SELECT", board.GP11, Keycode.ESCAPE),       # Escape
    ("MENU",   board.GP12, Keycode.F13),          # wird vom ZOCKZIEGEL-Server abgefangen
)


def main(durchlaeufe=None):
    tasten = keypad.Keys(tuple(t[1] for t in TASTEN), value_when_pressed=False,
                         pull=True, interval=0.01)
    tastatur = Keyboard(usb_hid.devices)           # wartet, bis der Pi die Tastatur erkannt hat
    gedrueckt = set()
    n = 0
    while durchlaeufe is None or n < durchlaeufe:
        n += 1
        ereignis = tasten.events.get()
        if ereignis is None:
            time.sleep(0.001)
            continue
        code = TASTEN[ereignis.key_number][2]
        try:
            if ereignis.pressed:
                # USB-Tastaturen melden hoechstens 6 Tasten gleichzeitig; eine 7. wird ignoriert
                if len(gedrueckt) < 6:
                    tastatur.press(code)
                    gedrueckt.add(code)
            elif code in gedrueckt:
                tastatur.release(code)
                gedrueckt.discard(code)
        except (OSError, ValueError):
            # USB kurz nicht bereit (z. B. Pi startet neu): Zustand zuruecksetzen
            gedrueckt.clear()
            try:
                tastatur.release_all()
            except OSError:
                pass
            time.sleep(0.1)


main()
