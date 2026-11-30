# boot.py – ZOCKZIEGEL Tastenplatine (Raspberry Pi Pico, CircuitPython 9 oder neuer)
#
# Laeuft einmal direkt nach dem Einschalten, noch vor code.py.
# Normalbetrieb:   Der Pico meldet sich NUR als USB-Tastatur.
# Wartungsmodus:   START beim Einschalten gedrueckt halten -> zusaetzlich erscheinen
#                  das Laufwerk CIRCUITPY und die serielle Konsole. So laesst sich
#                  code.py spaeter vom Raspberry Pi (oder einem PC) aus aendern.
#
# UNGETESTET AUF ECHTER HARDWARE (siehe docs/07_pruefstatus.md).
import board
import digitalio
import storage
import usb_cdc
import usb_hid
import usb_midi

start = digitalio.DigitalInOut(board.GP10)          # START-Taste, schaltet gegen GND
start.switch_to_input(pull=digitalio.Pull.UP)
wartung = not start.value
start.deinit()

usb_midi.disable()
usb_hid.enable((usb_hid.Device.KEYBOARD,))          # nur Tastatur, kein Maus-/Mediengeraet
if not wartung:
    storage.disable_usb_drive()
    usb_cdc.disable()
