# 3 · Verdrahtung und Stromversorgung

Kennzeichnung wie in [01](01_machbarkeit_hardware.md): **[F]** dokumentiert, **[A]** Annahme, **[S]** Schätzung, **[O]** offen. **Die gesamte Schaltung ist aus Herstellerunterlagen abgeleitet und nicht aufgebaut oder gemessen.**

> **Mit der eigenen Hauptplatine** ([Kapitel 9](09_hauptplatine.md)) sind die Leitungen 5, 10, 11 und 19–30 dieser Tabelle Leiterbahnen; von Hand zu verdrahten bleiben die Stromversorgung (Nr. 2, 3, 8), der Lautsprecher (Nr. 14) und die acht Litzen aus Kapitel 9.2. Abschnitt 3.4 (Bestückungsplan Lochraster) gilt dann nicht mehr. Die Schaltung selbst ist dieselbe.

## 3.1 Überblick

```
 USB-Ladekabel ──► PowerBoost 1000C ──5 V──► Raspberry Pi Zero 2 WH ══40 Pins══► Display 640×480
                    ▲      │  │ EN                 │ Pin 35 (GPIO19, Ton)
       LiPo 2500 mAh┘      │  └─ Schiebeschalter   ├─► Filter ─► PAM8302A ─► Lautsprecher
                           │ LBO („Akku leer“)     │ Pin 37 (GPIO26) ◄─ Spannungsteiler ◄─ LBO
                           └───────────────────────┘
                                                   │ USB-Lötpunkte (D+, D−) + 5 V + GND
                                                   └─► Raspberry Pi Pico ◄─ 11 Taster
```

Alle Leitungen zum Pi werden an dessen **Unterseite** gelötet (Lötstellen der Stiftleiste und Testpunkte). Die Oberseite zeigt zum Display und ist nach dem Aufstecken nicht mehr zugänglich; die Unterseite zeigt zur Gehäuserückseite.

## 3.2 Was das Display belegt

Pinbelegung laut Waveshare-Wiki [F][^ws]:

| Funktion | GPIO | Stiftleisten-Pins |
|---|---|---|
| Versorgung | 5 V, GND | 2, 4 / 6, 9, 14, 20, 25, 30, 34, 39 |
| Takt, DE, VSYNC, HSYNC | 0, 1, 2, 3 | 27, 28, 3, 5 |
| Blau B2–B7 | 4–9 | 7, 29, 31, 26, 24, 21 |
| Grün G2–G7 | 12–17 | 32, 33, 8, 10, 36, 11 |
| Rot R2–R7 | 20–25 | 38, 40, 15, 16, 18, 22 |
| Hintergrundbeleuchtung | 18 | 12 |
| Touch (hier ungenutzt) | 10, 11, 27 | 19, 23, 13 |
| **frei** | **19, 26** | **35, 37** |
| vom Display nicht benutzt | 3,3 V | 1, 17 |

**Pin-Konflikte:** I²C (GPIO 2/3), SPI, UART und I²S stehen nicht zur Verfügung. Deshalb hängen die Tasten an einem Pico (USB) und der Ton kommt als PWM aus GPIO 19. Geprüft: Kein Signal ist doppelt vergeben.

**Bildwiederholrate:** Zeitwerte aus dem Hersteller-Overlay `waveshare-35dpi` [F]: 25,02 MHz Pixeltakt, 834 × 500 Takte je Bild → **60,0 Hz**, direkt vom Grafikchip, ohne Umweg über SPI oder einen Bildspeicher.

## 3.3 Verbindungstabelle

Stiftleisten-Pins des Pi nach offizieller Nummerierung; Testpunkte nach dem offiziellen Dokument „Raspberry Pi Zero 2 W Test Pad locations“ [F][^pads] (Ansicht von unten, Ursprung an der Ecke unten links, wenn die Stiftleiste oben liegt).

| Nr. | Bauteilanschluss | Anschluss am Board | Physische Pinnummer | GPIO-/Signalname | Spannung | Hinweis |
|---|---|---|---|---|---|---|
| 1 | Display, 40-pol. Buchse | Pi, Stiftleiste | 1–40 | siehe 3.2 | 5 V / 3,3 V | nur aufstecken; Pin 1 auf Pin 1 |
| 2 | PowerBoost **5V** (JP2 Pin 8) | Pi, Stiftleiste (Unterseite) | 2 | 5 V | 5,2 V | Litze 0,25 mm² oder zwei dünne parallel; versorgt Pi **und** Display |
| 3 | PowerBoost **GND** (JP2 Pin 7) | Pi, Stiftleiste | 6 | GND | 0 V | gleiche Stärke wie Nr. 2 |
| 4 | PowerBoost **EN** (JP2 Pin 4) | Schiebeschalter, mittlerer Kontakt (Tastenplatine Spalte 4, Reihe 17) | – | EN | Akkuspannung | interner 200-kΩ-Pull-up [F] |
| 5 | PowerBoost **GND** (JP2 Pin 5) | Schiebeschalter, linker Kontakt (Spalte 3, Reihe 17) | – | GND | 0 V | **Hebel links = EN an GND = AUS** [F]; rechter Kontakt bleibt frei |
| 6 | PowerBoost **LBO** (JP2 Pin 6) | R3 560 kΩ → Knoten K2 | – | LBO | 0 V / 3–5 V | LBO darf **nicht** direkt an einen GPIO [F] |
| 7 | Knoten K2 | Pi, Stiftleiste | 37 | GPIO26 | ≤ 3,1 V | zusätzlich R4 1 MΩ und C2 100 nF von K2 nach GND |
| 8 | Akku, JST-PH-Stecker | PowerBoost, JST-Buchse | – | BAT | 3,0–4,2 V | **Polung prüfen** (siehe 3.6) – zuletzt einstecken |
| 9 | Pi, Stiftleiste | R1 270 Ω → Knoten K1 | 35 | GPIO19 (PWM1, ALT5) | 3,3 V | Tonsignal |
| 10 | Knoten K1 | PAM8302A **A+** | – | Ton | ≤ 1,2 V Spitze-Spitze | zusätzlich R2 150 Ω und C1 33 nF von K1 nach GND |
| 11 | PAM8302A **A−** | GND am Tonfilter | – | GND | 0 V | kurze Leitung |
| 12 | PAM8302A **Vin** | Pi, Stiftleiste | 4 | 5 V | 5,2 V | |
| 13 | PAM8302A **GND** | Pi, Stiftleiste | 9 | GND | 0 V | |
| 14 | PAM8302A Ausgang **+ / −** | Lautsprecher | – | – | bis 5 V | Ausgänge **nie** mit GND verbinden (Brückenverstärker) |
| 15 | Pico **VBUS** | Pi, Testpunkt **5V** (8,75 / 11,05) oder Stiftleiste Pin 4 | Pico 40 | 5 V | 5,2 V | |
| 16 | Pico **GND** | Pi, Testpunkt **GND** (17,29 / 2,41) | Pico 38 | GND | 0 V | zusammen mit Nr. 17/18 verdrillen |
| 17 | Pico **TP3** (Unterseite) | Pi, Testpunkt **USB_DP** (22,55 / 1,92) | TP3 | USB D+ | 3,3 V | dünne Litze, ≤ 15 cm, mit Nr. 18 verdrillen |
| 18 | Pico **TP2** (Unterseite) | Pi, Testpunkt **USB_DM** (24,68 / 1,92) | TP2 | USB D− | 3,3 V | |
| 19 | Taster UP | Pico | 4 | GP2 | 3,3 V | jeder Taster: ein Kontakt an den GPIO, der diagonal gegenüberliegende an GND |
| 20 | Taster DOWN | Pico | 5 | GP3 | 3,3 V | |
| 21 | Taster LEFT | Pico | 6 | GP4 | 3,3 V | |
| 22 | Taster RIGHT | Pico | 7 | GP5 | 3,3 V | |
| 23 | Taster A | Pico | 9 | GP6 | 3,3 V | |
| 24 | Taster B | Pico | 10 | GP7 | 3,3 V | |
| 25 | Taster X | Pico | 11 | GP8 | 3,3 V | |
| 26 | Taster Y | Pico | 12 | GP9 | 3,3 V | |
| 27 | Taster START | Pico | 14 | GP10 | 3,3 V | beim Einschalten gehalten = Wartungsmodus des Pico |
| 28 | Taster SELECT | Pico | 15 | GP11 | 3,3 V | |
| 29 | Taster MENU | Pico | 16 | GP12 | 3,3 V | |
| 30 | GND-Sammelleitung der Taster | Pico | 13 (oder 8, 18) | GND | 0 V | alle schwarzen Punkte im Bestückungsplan verbinden |

Die Testpunkte des Pico (TP1 GND, TP2 USB DM, TP3 USB DP) nennt das Pico-Datenblatt ausdrücklich als Ersatz für die Micro-USB-Buchse [F][^pico].

> **Nie gleichzeitig** die Micro-USB-Buchse des Pico mit einem PC verbinden, solange TP2/TP3 am Pi hängen und der ZOCKZIEGEL eingeschaltet ist – dann wären zwei USB-Hosts und zwei 5-V-Quellen verbunden. Den Pico **vor** dem Verdrahten am PC einrichten (Kapitel 4); spätere Änderungen gehen über den Pi.

## 3.4 Tastenplatine

![Bestückungsplan](img/tastenplatine.png)

Rasterpositionen (Spalte von links, Reihe von oben, von der Gerätefront gesehen). Verdrahtet wird an der Diagonale, das funktioniert unabhängig davon, welche Beinchen im Taster intern verbunden sind:

| Taster | Signal (rot) | GND (schwarz) |
|---|---|---|
| LEFT | Spalte 0, Reihe 5 | Spalte 3, Reihe 7 |
| RIGHT | Spalte 7, Reihe 5 | Spalte 10, Reihe 7 |
| UP | Spalte 4, Reihe 1 | Spalte 6, Reihe 4 |
| DOWN | Spalte 4, Reihe 8 | Spalte 6, Reihe 11 |
| Y (links) | Spalte 13, Reihe 5 | Spalte 16, Reihe 7 |
| A (rechts) | Spalte 20, Reihe 5 | Spalte 23, Reihe 7 |
| X (oben) | Spalte 17, Reihe 1 | Spalte 19, Reihe 4 |
| B (unten) | Spalte 17, Reihe 8 | Spalte 19, Reihe 11 |
| SELECT | Spalte 5, Reihe 13 | Spalte 8, Reihe 15 |
| MENU | Spalte 10, Reihe 13 | Spalte 13, Reihe 15 |
| START | Spalte 15, Reihe 13 | Spalte 18, Reihe 15 |

- Die Beinchen der Taster (6,5 × 4,5 mm) müssen für das Raster (7,62 × 5,08 mm) leicht aufgebogen werden.
- **Befestigung:** die vier Ecklöcher des Rasters (Spalte 0/23, Reihe 0/17) auf 2,2 mm aufbohren.
- **Mitte des Steuerkreuzes** (Spalte 5, Reihe 6) frei lassen – dort sitzt der Kopf der Kippschraube auf.
- **Schiebeschalter:** Spalten 3–5, Reihe 17. Erst einlöten, wenn die Platine probeweise in der Frontschale liegt: so hoch setzen, dass der Hebel bündig mit der Gehäusefront abschließt (bei 4-mm-Hebel etwa 1,2 mm über der Platine).
- **Tonfilter und Spannungsteiler:** im freien Mittelfeld (Spalten 11–12, Reihen 1–11).
- **Entprellung:** übernimmt der Pico (Abtastung alle 10 ms, CircuitPython-Modul `keypad`).
- **Gleichzeitige Tasten:** jeder Taster hat einen eigenen Eingang, also keine Geistertasten. USB-Tastaturen melden höchstens **6 Tasten gleichzeitig** (zwei Richtungen + vier Aktionstasten passen genau).

## 3.5 Ton

Schaltung nach der Adafruit-Anleitung für PWM-Ton am Pi Zero, die den Tonfilter des Raspberry Pi B wiedergibt [F][^adaaudio]:

```
Pi Pin 35 (GPIO19) ──[R1 270 Ω]──┬──────────► PAM8302A A+
                                 ├──[R2 150 Ω]── GND      (teilt 3,3 V auf 1,18 V)
                                 └──[C1 33 nF]── GND      (Tiefpass, 17,9 kHz)
                                              GND ───────► PAM8302A A−
```

| Punkt | Bewertung |
|---|---|
| Pegel | 3,3 V × 150 / (270 + 150) = **1,18 V** Spitze-Spitze – rechnerisch geprüft |
| Belastung des GPIO | 3,3 V / 420 Ω = 7,9 mA, unter dem üblichen Grenzwert von 16 mA |
| Gleichspannung | Die Verstärkerplatine hat eigene Koppelkondensatoren (C1/C2 = 1 µF laut Platinendatei [F]); ein zusätzlicher Kondensator ist nicht nötig [A] |
| Verstärker ↔ Lautsprecher | PAM8302A liefert an 8 Ω etwa 1,4 W bei 5 V; feste Verstärkung 24 dB [F]. Mit dem **Trimmer auf der Platine** die Höchstlautstärke einmalig so einstellen, dass nichts verzerrt (bei 0,5-W-Lautsprechern weiter zurück). |
| Lautstärkeregelung | per Software: im Menü (Einstellungen / Pausenmenü), in 6-%-Schritten. Einen Drehregler gibt es in dieser Version nicht. |
| Mono | Der Ton wird in der Software zu Mono gemischt und auf beide PWM-Kanäle gelegt; angeschlossen ist nur einer. |
| Klangqualität | PWM-Ton rauscht hörbar stärker als ein I²S-Wandler [S]. Für einen kleinen Lautsprecher reicht es. |

Weshalb nicht einfach das Standard-Overlay `audremap,pins_18_19`? Es würde auch GPIO 18 auf Ton umschalten – das ist die Hintergrundbeleuchtung. Deshalb liegt ein eigenes, vom offiziellen abgeleitetes Overlay bei (`software/system/zockziegel-audio.dts`).

## 3.6 Stromversorgung

### Leistungsbilanz der 5-V-Schiene

| Verbraucher | typisch | Spitze | Herkunft |
|---|---|---|---|
| Raspberry Pi Zero 2 W | 0,35 A | 0,46 A | typisch [F][^rpipower]; Spitze: alle 4 Kerne ausgelastet [M][^geerling] |
| Display | 0,13 A | 0,13 A | [F][^ws] |
| Pico | 0,03 A | 0,03 A | [S] |
| Verstärker + Lautsprecher | 0,05 A | 0,30 A | [S] (Zimmerlautstärke / kurzzeitig 1 W) |
| **Summe** | **0,56 A** | **0,92 A** | |

Der PowerBoost 1000C liefert „1000 mA+“ [F][^pb]. Reserve: 44 % typisch, 8 % in der rechnerischen Spitze. Das ist knapp bemessen: Wenn im Betrieb das Blitz-/Unterspannungssymbol auftaucht (das Menü zeigt „AKKU/SPANNUNG!“), Lautstärke senken und die Leitungen Nr. 2/3 dicker oder kürzer ausführen.

### Akkulaufzeit (Rechnung)

Annahmen [A]: Wirkungsgrad des Wandlers 90 % (Adafruit: „90%+“ [F]); nutzbar 90 % der Nennenergie, weil bei 3,25 V abgeschaltet wird; Nennenergie 2,5 Ah × 3,7 V = 9,25 Wh → nutzbar 8,3 Wh.

| Betrieb | Strom bei 5,2 V | Leistung aus dem Akku | Laufzeit |
|---|---|---|---|
| Menü, einfaches 2D-Spiel (Pi 0,15 A [S]) | 0,36 A | 2,1 W | **ca. 4,0 h** |
| typisches Spiel | 0,56 A | 3,2 W | **ca. 2,6 h** |
| 3D unter Volllast | 0,67 A | 3,9 W | **ca. 2,1 h** |

Alle drei Werte sind **geschätzt**. Akkustrom im typischen Fall 0,87 A, in der Spitze bei fast leerem Akku rund 1,6 A – der Akku ist für 1,5 A Dauerstrom angegeben [F]; kurze Spitzen darüber fängt seine Schutzschaltung erst bei 2–5 A ab [F].

### Schutz, Laden, Betrieb beim Laden

| Funktion | Wer sie übernimmt | Quelle |
|---|---|---|
| Überladung (4,25 V), Tiefentladung (2,5 V), Überstrom/Kurzschluss (2–5 A) | Schutzplatine **im Akku** – deshalb nur Akkus *mit* Schutzschaltung | [F] Datenblatt LP785060 |
| Ladeverfahren (Konstantstrom/Konstantspannung, max. 1 A) | MCP73871 auf dem PowerBoost | [F] |
| Spielen während des Ladens | Lastumschaltung des MCP73871: Bei angestecktem USB wird das Gerät aus USB versorgt, der Akku nebenbei geladen, „ohne Unterbrechung am Ausgang“ | [F][^pb] |
| Netzteil | 5 V / 2 A empfohlen (Eingang bis 1,8 A) | [F] |
| „Akku leer“ | LBO geht bei etwa 3,25 V auf 0 V | [F] (Spannungsteiler 1,87 MΩ / 340 kΩ) |
| Ladedauer | etwa 3 h bei ausgeschaltetem Gerät | [S] |
| Ruhestrom ausgeschaltet | 20 µA | [F] |

**Anzeigen:** Die drei Leuchtdioden der Ladeplatine scheinen durch kleine Löcher in der Rückschale: orange = lädt, grün = voll, rot = Akku leer.

**Polung des Akkus [F]:** Platine so halten, dass die Micro-USB-Buchse links ist und die Beschriftung lesbar – dann ist an der JST-Buchse **links Minus, rechts Plus**. Mit dem Multimeter am Akkustecker nachmessen, bevor du ihn einsteckst. Bei vertauschter Polung die Kontakte im Steckergehäuse umstecken.

### „Akku leer“ an GPIO 26

Am LBO-Pin hängt auf der Platine ein Transistor für die rote Leuchtdiode (Schaltplan Rev B [F]). Jede nennenswerte Last an LBO würde diese Leuchtdiode einschalten. Deshalb ein sehr hochohmiger Teiler:

```
PowerBoost LBO ──[R3 560 kΩ]──┬──► Pi Pin 37 (GPIO26)
                              ├──[R4 1 MΩ]── GND
                              └──[C2 100 nF]── GND
```

| Zustand | Spannung an GPIO 26 (gerechnet) |
|---|---|
| Akku voll (4,2 V) | 2,6 V → „High“ |
| am USB-Netzteil (bis 5,0 V) | 3,1 V → „High“, unter 3,3 V |
| Akku fast leer (3,3 V) | 2,0 V → „High“ |
| LBO aktiv | 0 V → „Low“ → System fährt herunter |

Strom durch den Teiler höchstens 3,1 µA; an der Basis des Transistors entstehen dadurch rund 0,15 V – zu wenig, um ihn einzuschalten. **Diese Dimensionierung ist von mir berechnet, nicht von Adafruit dokumentiert und nicht gemessen [O].** Sie ist für die Grundfunktion nicht nötig: Du kannst die Leitungen Nr. 6/7 zunächst weglassen (und die Zeile `dtoverlay=gpio-shutdown…` auskommentieren); dann schaltet bei leerem Akku die Schutzschaltung hart ab.

## 3.7 Ein- und Ausschalten, Schutz vor Datenverlust

| Vorgang | Ablauf |
|---|---|
| **Einschalten** | Schiebeschalter nach rechts → Wandler liefert 5 V → Pi startet → Menü nach etwa 30–60 s [S] |
| **Ausschalten** | 1. Im Menü *Einstellungen → Ausschalten* (oder im Spiel MENU → Ausschalten). 2. Warten, bis der Bildschirm dunkel wird (das Overlay `gpio-poweroff` schaltet die Beleuchtung ab). 3. Schiebeschalter nach links. |
| **Akku leer** | LBO → GPIO 26 → Overlay `gpio-shutdown` → geordnetes Herunterfahren, Bildschirm dunkel. Danach Schalter aus und laden. |
| **Schalter ohne Herunterfahren umgelegt** | Der Strom ist sofort weg. Das Dateisystem (ext4 mit Journal) übersteht das in der Regel, zuletzt geschriebene Spielstände können verloren gehen, im ungünstigen Fall wird die Karte beschädigt → Wiederherstellung siehe Kapitel 4. |

Der Schiebeschalter trennt nur das Steuersignal (EN), nicht den Laststrom [F]; ein kleiner Signalschalter genügt. Nach dem Herunterfahren **muss** der Schalter umgelegt werden: Der angehaltene Pi und die Displayelektronik ziehen sonst weiter Strom und leeren den Akku innerhalb etwa eines Tages [S].

Mögliche spätere Verbesserung [O]: ein Taster-Leistungsschalter, der den Pi erst herunterfahren lässt und dann selbst abschaltet (z. B. Pimoroni OnOff SHIM). Mit dem gewählten Display sind dessen Standard-Pins belegt, das müsste eigens geprüft werden.

## 3.8 Pegel im Überblick

| Verbindung | Pegel | Anpassung |
|---|---|---|
| Pi ↔ Display | 3,3 V, direkt gesteckt | keine |
| Pi ↔ Pico (USB) | USB-Pegel | keine |
| Taster ↔ Pico | 3,3 V mit internem Pull-up | keine |
| GPIO 19 → Verstärker | 3,3 V PWM → 1,18 V | Teiler R1/R2 |
| LBO → GPIO 26 | bis 5 V → ≤ 3,1 V | Teiler R3/R4 |
| Hintergrundbeleuchtung GPIO 18 | 3,3 V, High = an [F] | keine |

## Quellen

[^ws]: Waveshare-Wiki 3.5inch DPI LCD (Pinbelegung, 5 V/130 mA, Beleuchtung über GPIO 18) – <https://www.waveshare.com/wiki/3.5inch_DPI_LCD>; Overlay-Paket <https://files.waveshare.com/wiki/3.5inch%20DPI%20LCD/3.5DPI-dtbo.zip>
[^pads]: Raspberry Pi Zero 2 W, Test Pad locations – <https://datasheets.raspberrypi.com/rpizero2/raspberry-pi-zero-2-w-test-pads.pdf>
[^pico]: Raspberry Pi Pico Datasheet, Abschnitt 2.1 – <https://datasheets.raspberrypi.com/pico/pico-datasheet.pdf>
[^adaaudio]: Adafruit, Adding Basic Audio Output to Raspberry Pi Zero – <https://learn.adafruit.com/adding-basic-audio-ouput-to-raspberry-pi-zero>; PAM8302A <https://learn.adafruit.com/adafruit-pam8302-mono-2-5w-class-d-audio-amplifier>
[^rpipower]: Raspberry Pi, power-supplies – <https://github.com/raspberrypi/documentation/blob/master/documentation/asciidoc/computers/raspberry-pi/power-supplies.adoc>
[^geerling]: <https://www.jeffgeerling.com/blog/2021/disabling-cores-reduce-pi-zero-2-ws-power-consumption-half/>
[^pb]: Adafruit PowerBoost 1000C, Anleitung und Platinendateien – <https://learn.adafruit.com/adafruit-powerboost-1000c-load-share-usb-charge-boost>, <https://github.com/adafruit/Adafruit-PowerBoost-1000C>
