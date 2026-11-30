# 4 · Software

**Teststatus in einem Satz:** Menü, Server, Beispielspiele und die Logik der Tastenfirmware habe ich am PC automatisch getestet; **auf einem Raspberry Pi oder Pico ist nichts davon gelaufen.** Alle Dateien, die echte Hardware brauchen, tragen den Vermerk „UNGETESTET AUF ECHTER HARDWARE“. Einzelheiten in [07_pruefstatus.md](07_pruefstatus.md).

## 4.1 Aufbau

```
Einschalten
  └─ Raspberry Pi OS Lite startet, meldet den Benutzer automatisch auf der Textkonsole an
       ├─ Dienst zockziegel-import   : übernimmt neue Spiele von der Boot-Partition
       ├─ Dienst zockziegel-server   : lokaler Webserver http://localhost:8080 (nur auf dem Gerät erreichbar)
       └─ kiosk-session.sh           : startet labwc (Wayland) + Chromium im Vollbild
             └─ Spielemenü (www/)    : Liste der Spiele, Einstellungen, Pausenmenü
                   └─ Spiel im eingebetteten Rahmen, jedes mit eigener Adresse http://<name>.localhost:8080/
```

| Baustein | Version / Paket | Herkunft |
|---|---|---|
| Betriebssystem | Raspberry Pi OS **Lite**, Debian 13 „Trixie“, Ausgabe 30.11.2026, Kernel 6.18 | [F] Versionshinweise |
| Architektur | **32 Bit** empfohlen [A] (weniger Speicherbedarf bei 512 MB); 64 Bit als Ausweichmöglichkeit | Annahme, nicht gemessen |
| Fensterverwaltung | **labwc** 0.20 (Standard bei Raspberry Pi OS); Ersatz: cage 0.3 | [F] Paketliste |
| Browser | **Chromium** 156 (Paket `chromium`); Ersatz: **cog** 0.18 mit WPE WebKit 2.48 | [F] Paketlisten |
| Grafiktreiber | Mesa 26.2, Treiber `vc4` → OpenGL ES 2.0 → WebGL 1 | [F] |
| Spiele-Server | `software/zockziegel/server.py`, Python 3 (nur Standardbibliothek), optional `python3-evdev` | dieses Projekt |
| 3D-Bibliothek der Beispiele | three.js **r162** (letzte Version mit WebGL 1), liegt lokal im Spielordner | [F] |
| Tastenfirmware | CircuitPython für „Raspberry Pi Pico“ + Bibliothek `adafruit_hid` 6.1.10 (liegt bei) | aktuelle stabile CircuitPython-Version von circuitpython.org [O – Versionsnummer nicht geprüft] |

**Lokaler Webserver – warum?** Über `file://` verweigern Browser Module, `fetch()` und vieles mehr. Über `http://localhost` läuft alles wie im Netz, ohne Netz. Jedes Spiel bekommt eine eigene Adresse (`http://ziegelflug.localhost:8080/`), damit sich die Spielstände verschiedener Spiele nicht überschreiben und ein Spiel weder das Menü verlassen noch das Gerät ausschalten kann.

Bildschirmfotos aus dem PC-Test (640 × 480, Headless-Chromium – nicht vom Gerät):

| | |
|---|---|
| ![Spielemenü](img/bild_menue.png) | ![Pausenmenü](img/bild_pausenmenue.png) |
| Spielemenü | Pausenmenü über einem laufenden Spiel |
| ![Ziegelflug](img/bild_ziegelflug.png) | ![3D-Leistungstest](img/bild_3d_test.png) |
| 3D-Beispielspiel „Ziegelflug“ | 3D-Leistungstest (hier mit dem Software-Renderer des Testrechners, daher der rote Hinweis) |

## 4.2 Installation

### Schritt 1 – Speicherkarte vorbereiten (am PC)

1. [Raspberry Pi Imager](https://www.raspberrypi.com/software/) starten. Gerät: *Raspberry Pi Zero 2 W*. System: *Raspberry Pi OS (other)* → **Raspberry Pi OS Lite (32-bit)**.
2. In den Einstellungen des Imagers eintragen: Hostname `zockziegel`, Benutzer (z. B. `zock`) mit Passwort, **WLAN-Zugang**, Sprache/Tastatur `de`, **SSH aktivieren**.
3. Karte schreiben, danach einmal aus- und wieder einstecken. Es erscheint das Laufwerk **bootfs**.
4. Den Ordner `software` aus diesem Projekt nach `bootfs` kopieren und in **`zockziegel-install`** umbenennen.

### Schritt 2 – Tastenplatine (Pico) einrichten (am PC, vor dem Verdrahten)

1. CircuitPython für das Board „Raspberry Pi Pico“ von <https://circuitpython.org/board/raspberry_pi_pico/> laden (`.uf2`-Datei).
2. Am Pico die Taste **BOOTSEL** gedrückt halten und ihn per Micro-USB-Datenkabel an den PC stecken. Es erscheint das Laufwerk `RPI-RP2`. Die `.uf2`-Datei darauf ziehen. Nach kurzer Zeit erscheint das Laufwerk `CIRCUITPY`.
3. Aus `software/pico/` kopieren: den Ordner **`lib`** und die Datei **`code.py`**.
4. Test: Texteditor öffnen, mit einem Draht Pin 9 (GP6) kurz mit Pin 8 (GND) verbinden → es wird ein Leerzeichen getippt. Pin 4 (GP2) → Cursor geht nach oben.
5. Erst jetzt **`boot.py`** kopieren. Beim nächsten Einstecken meldet sich der Pico nur noch als Tastatur; das Laufwerk erscheint nur, wenn Pin 14 (GP10, später die START-Taste) beim Einstecken mit GND verbunden ist.

Spätere Änderungen an `code.py` (ohne das Gerät zu zerlegen): START gedrückt halten und einschalten, dann per SSH auf dem Pi:

```bash
sudo mount /dev/disk/by-label/CIRCUITPY /mnt
sudo nano /mnt/code.py          # Belegung ändern, speichern
sudo umount /mnt && sudo reboot
```

### Schritt 3 – Installation auf dem Pi

Karte in den Pi, Strom anschließen (für den ersten Test das Netzteil an **PWR IN**), zwei Minuten warten. Dann vom PC aus:

```bash
ssh zock@zockziegel.local
sudo bash /boot/firmware/zockziegel-install/install.sh
sudo reboot
```

Das Skript (vollständig in `software/install.sh`) erledigt:

| Nr. | Was | Wie |
|---|---|---|
| 1 | Pakete | `chromium labwc cage python3-evdev alsa-utils fonts-dejavu-core device-tree-compiler`, optional `cog` – **braucht einmalig Internet** |
| 2 | Dateien | nach `/opt/zockziegel`, Einstellungen nach `/etc/zockziegel` |
| 3 | Display, Ton, Akkusignal | Block in `/boot/firmware/config.txt` (Original wird als `config.txt.vor-zockziegel` gesichert), Audio-Overlay, `/etc/asound.conf` |
| 4 | Rechte | Ausschalten ohne Passwort (nur `poweroff`/`reboot`), Zugriff auf Tasten und Ton |
| 5 | Dienste | `zockziegel-server`, `zockziegel-import` |
| 6 | Autostart | automatische Anmeldung auf der Konsole, Start des Menüs aus `~/.bash_profile` |
| 7 | Lautstärkeregler | Name des ALSA-Reglers wird gesucht und eingetragen (nach dem ersten Neustart `install.sh` noch einmal ausführen) |

Der Block für `config.txt` steht in `software/system/config.txt.zockziegel`. Die Display-Zeilen benutzen den Standardtreiber des Raspberry-Pi-Kernels (`vc4-kms-dpi-generic`) mit den Zeitwerten aus dem Hersteller-Overlay; beide sind gleich aufgebaut [F]. Falls das Bild damit nicht stimmt, ist der dokumentierte Weg des Herstellers die Alternative: Overlays von der Waveshare-Wiki-Seite nach `/boot/firmware/overlays/` kopieren und statt der vier Display-Zeilen `dtoverlay=waveshare-35dpi` eintragen [F].

Nach der Einrichtung läuft alles **ohne Netz**. WLAN abschalten (spart Strom): `sudo nmcli radio wifi off`; wieder einschalten mit `on`.

## 4.3 Ordner auf dem Gerät

```
/opt/zockziegel/
├── zockziegel/server.py, import_games.py     Server und Spiele-Import
├── www/                                      Spielemenü (index.html, launcher.js, style.css)
├── system/                                   Kiosk-Start, Overlay, Vorlagen
└── games/                                    ◄── hier liegen die Spiele
    ├── ziegelbrecher/   index.html, game.json
    ├── ziegelflug/      index.html, game.json, three.module.min.js
    ├── tastentest/      …
    └── dreid-test/      …
/etc/zockziegel/config.json, kiosk.conf       Einstellungen
/boot/firmware/zockziegel-spiele/             Ablage für neue Spiele (am PC sichtbar als bootfs)
```

Ordnernamen der Spiele: nur `a–z`, `0–9` und `-`. Der Name wird Teil der Adresse.

`game.json` (optional – ohne die Datei erscheint das Spiel unter seinem Ordnernamen):

```json
{
  "title": "Mein Spiel",
  "description": "Kurzer Text fürs Menü",
  "type": "2d",
  "entry": "index.html",
  "controls": "◀ ▶ laufen · A springen",
  "order": 30,
  "keys": { "A": "KEY_X", "UP": "KEY_W", "LEFT": "KEY_A", "DOWN": "KEY_S", "RIGHT": "KEY_D" }
}
```

## 4.4 Weitere Spiele installieren

**Ohne Netz:** Karte in den PC, Spielordner oder ZIP-Datei nach `bootfs/zockziegel-spiele/` kopieren, Karte zurück, einschalten. Das Ergebnis steht danach in `zockziegel-spiele/import-protokoll.txt`.

**Mit WLAN:** `scp -r meinspiel zock@zockziegel.local:/opt/zockziegel/games/`, dann im Menü *Einstellungen → Spieleliste neu laden*.

Was ein Spiel können muss:

| Anforderung | Grund |
|---|---|
| Startdatei `index.html` (oder `entry` in `game.json`) | sonst erscheint es nicht im Menü |
| **alle** Dateien im eigenen Ordner, keine Adressen ins Internet (CDN, Schriften, Analyse) | Offline-Betrieb |
| vollständig mit Tastatur bedienbar | es gibt weder Maus noch Touch |
| WebGL **1**, keine Instanzierung, Texturen ≤ 2048 px | Grafikchip des Zero 2 W |
| genügsam beim Speicher | 512 MB für alles |

## 4.5 Tasten

| Taste | Pico-Pin | USB-Taste | Linux-Code | im Browser (`event.code`) |
|---|---|---|---|---|
| Steuerkreuz ▲ ▼ ◀ ▶ | GP2, GP3, GP4, GP5 | Pfeiltasten | `KEY_UP` … | `ArrowUp` … |
| A (rechts) | GP6 | Leertaste | `KEY_SPACE` | `Space` |
| B (unten) | GP7 | Z | `KEY_Z` | `KeyZ` |
| X (oben) | GP8 | X | `KEY_X` | `KeyX` |
| Y (links) | GP9 | C | `KEY_C` | `KeyC` |
| START | GP10 | Enter | `KEY_ENTER` | `Enter` |
| SELECT | GP11 | Escape | `KEY_ESC` | `Escape` |
| MENU | GP12 | F13 | `KEY_F13` | wird vom Server abgefangen |

Die Codes sind unabhängig vom eingestellten Tastaturlayout (bei deutschem Layout liefert die Taste „Z“ das Zeichen „y“, `event.code` bleibt `KeyZ`).

**Warum X und Y zusätzlich zu A/B?** Viele Browser-Spiele benutzen drei oder vier Aktionstasten (etwa Z/X/C oder Leertaste + Umschalt). Zwei Taster mehr kosten wenige Cent. **Warum eine eigene MENU-Taste?** Damit die Rückkehr ins Menü nie mit einer Spieltaste kollidiert. Schultertasten habe ich weggelassen: selten gebraucht, deutlich mehr Mechanik.

**Andere Belegung für ein einzelnes Spiel:** In `game.json` unter `keys` eintragen, welche Taste das Spiel erwartet (Linux-Namen wie `KEY_W`). Der Server übernimmt dann, solange dieses Spiel läuft, die Tastatur und sendet die umgesetzten Tasten über eine virtuelle Tastatur (uinput). Dieser Teil ist **nur als Logik getestet**, nicht mit echten Eingabegeräten.

**Gamepad-Schnittstelle des Browsers:** wird nicht bedient; die Tasten erscheinen als Tastatur. Das ist die mit Abstand verbreitetste Steuerung bei Browser-Spielen.

## 4.6 Bedienung ohne Maus und Touch

| Wo | Taste | Wirkung |
|---|---|---|
| Menü | ▲ ▼ | Spiel wählen (◀ ▶ springt vier Einträge) |
| Menü | A | Spiel starten |
| Menü | START | Einstellungen: Lautstärke, Spieleliste neu laden, Neu starten, Ausschalten |
| im Spiel | **MENU** | Pausenmenü: Weiter spielen, Lautstärke, Spiel neu starten, Zurück zum Menü, Neu starten, Ausschalten |
| im Spiel | START + SELECT eine Sekunde halten | wie MENU (Ersatz, falls die MENU-Taste ausfällt) |
| Dialoge | ▲ ▼ wählen, ◀ ▶ ändern, A oder START bestätigen, B oder SELECT zurück | |

- **Rückkehr zum Menü:** Die MENU-Taste wird nicht vom Browser, sondern vom Server direkt am Eingabegerät gelesen und dem Menü gemeldet. Das funktioniert auch, wenn ein Spiel hängt oder alle Tasten für sich beansprucht. Bleibt der Server-Teil aus (Paket `python3-evdev` fehlt), zeigt das Menü unter *Einstellungen* den Hinweis „MENU-Taste: Dienst nicht aktiv“.
- **Ton ohne Klick:** Browser erlauben Ton normalerweise erst nach einer Benutzeraktion. Chromium wird deshalb mit `--autoplay-policy=no-user-gesture-required` gestartet [F], das Spielfenster erhält zusätzlich die Freigabe `allow="autoplay"`. Am PC geprüft: Der Testton startet ohne Mausklick.
- **Lautstärke:** im Menü und im Pausenmenü; gespeichert vom ALSA-Mixer.
- **Spielstände:** `localStorage`/IndexedDB des Browsers, je Spiel getrennt; sie liegen im Browserprofil `~/.config/zockziegel-browser` auf der Karte.
- **Eigene Spiele** können das Menü auch selbst rufen: `parent.postMessage({ zockziegel: 'exit' }, '*')`.

## 4.7 Wiederherstellung nach einem Softwarefehler

| Problem | Abhilfe |
|---|---|
| Spiel hängt | MENU → *Zurück zum Menü* |
| Browser stürzt ab | wird automatisch neu gestartet; nach vier Fehlstarts in Folge bleibt die Textkonsole mit dem Fehlerprotokoll stehen |
| Menü startet nicht mehr | **Rettungsmodus:** Karte in den PC, in `bootfs` eine leere Datei `zockziegel-rescue.txt` anlegen. Das Gerät startet dann ohne Menü und ist per SSH erreichbar. Datei löschen = Normalbetrieb. |
| Bild oder Ton nach Änderung an `config.txt` weg | in `bootfs` die Sicherung `config.txt.vor-zockziegel` zurückkopieren |
| Software durcheinander | `install.sh` erneut ausführen (Spiele und Spielstände bleiben erhalten) |
| Karte defekt | Sicherungsabbild zurückspielen. **Empfehlung:** Wenn alles läuft, mit dem Imager oder einem Abbildprogramm eine Kopie der Karte ziehen. |
| Protokolle | `journalctl -u zockziegel-server -e` · `~/.cache/zockziegel-kiosk.log` |

## 4.8 Stellschrauben, falls etwas nicht läuft

In `/etc/zockziegel/kiosk.conf`:

| Einstellung | Wirkung | Wann |
|---|---|---|
| `ZZ_BROWSER=cog` | WPE WebKit statt Chromium, deutlich weniger Speicher. Zusätzlich in `/etc/zockziegel/config.json` `"origin_per_game": false` setzen. | Chromium ist zu träge oder stürzt wegen Speichermangel ab |
| `ZZ_COMPOSITOR=cage` | einfachste Fensterverwaltung | Bildfehler oder kein Bild unter labwc |
| `ZZ_BROWSER_FLAGS_EXTRA="--ignore-gpu-blocklist"` | erzwingt Grafikbeschleunigung | der 3D-Test meldet „Software-Rendering“ |

Ob WebGL unter cog/WPE auf dem Zero 2 W hardwarebeschleunigt läuft, habe ich nirgends dokumentiert gefunden [O].

## 4.9 Tests am PC wiederholen

```bash
python3 software/tests/test_buttonlogic.py      # Tastenlogik, Pfadprüfung, Spieleliste
python3 software/tests/test_import.py           # Spiele-Import inkl. ZIP-Schutz
python3 software/tests/test_pico_firmware.py    # Firmware-Logik mit nachgebildeten Modulen
node software/tests/test_browser.mjs 640 480    # kompletter Ablauf im Headless-Chromium (braucht Playwright)
python3 software/zockziegel/server.py --fake-system   # Menü am PC ansehen: http://localhost:8080
```
