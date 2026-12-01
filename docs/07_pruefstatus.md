# 7 · Prüfstatus, Annahmen und offene Punkte

Stand: 1.12.2026, Version 0.4 (**vorläufig**). Neu in 0.2: Gehäuse im Ziegelmauer-Look, Sparliste, deine Antworten auf die Rückfragen. Neu in 0.3: Konzept für höchstens 30.– (Kapitel 8), Gamepad-Tasten im Server. Neu in 0.4: eigene Hauptplatine (Kapitel 9) mit angepassten Trägern, Einschätzung zum Orange Pi Zero 3W (Kapitel 10).

## 7.1 Was wirklich geprüft wurde – und wie

| Gegenstand | Art der Prüfung | Ergebnis | Nicht abgedeckt |
|---|---|---|---|
| Bauteildaten (Maße, Pins, Ströme) | aus Herstellerzeichnungen, 3D-Modellen (STEP), Platinendateien (Eagle), Datenblättern und Wikis gelesen; Displaymaße an Zeichnung **und** 3D-Modell abgeglichen | in den Kapiteln mit Quelle belegt | Messung an echten Teilen |
| Display-Treiberzeilen | Hersteller-Overlay zurückübersetzt und mit dem Standard-Overlay des Pi-Kernels verglichen: gleicher Aufbau, gleiche Signalpolarität | Zeitwerte übernommen | Betrieb am Display |
| Audio-Overlay | mit dem Gerätebaum-Compiler `dtc` 1.7.0 übersetzt | fehlerfrei | Laden auf dem Pi, Tonausgabe |
| Spiele-Server, Tastenlogik, Pfadschutz | Python-Selbsttest `test_buttonlogic.py` | bestanden | echte Eingabegeräte (evdev/uinput) |
| Spiele-Import (Ordner, ZIP, bösartiges ZIP) | `test_import.py` | bestanden | FAT-Dateisystem der echten Karte |
| Pico-Firmware | Logik mit nachgebildeten CircuitPython-Modulen (`test_pico_firmware.py`) | bestanden | echter Pico, USB, Prellen |
| Menü, Rückkehr zum Menü, Pausenmenü, Lautstärke, Spielstände je Spiel, Sperre der System-API für Spiele, Ton ohne Klick, 4 Beispielprogramme | automatischer Ablauf im Headless-Chromium 158 auf einem x86-PC, 44 Prüfpunkte, bei 480×320, 640×480 und 480×640, mit denselben Browser-Schaltern wie im Kiosk-Start | alle bestanden | Chromium 156 auf ARM, Wayland, echte Tasten, echter Lautsprecher |
| 3D-Beispiele | rendern mit WebGL 1 im Software-Renderer des Testrechners; Dreiecks- und Aufrufzahlen wie geplant (4 992 / 26 und 4 464 / 11) | bestanden | **Bildrate auf dem Zero 2 W – nicht gemessen** |
| Installationsskript, Kiosk-Start | Syntaxprüfung (`bash -n`) | fehlerfrei | **Ausführung auf Raspberry Pi OS** |
| STL-Dateien | rechnerische Geometrieprüfung (`check_stl.py`), 14 Dateien (9 Druckteile, 3 Teststücke, 2 Varianten ohne Gewindeeinsätze) | alle bestanden | Wandstärken-/Überhanganalyse durch einen Slicer |
| Zusammenbau | virtuelle Montage mit Hauptplatine, Pico und Verstärker an ihren neuen Plätzen, 18 Körper, 153 Paare | keine Kollision | Kabel, Schrauben, Fertigungstoleranzen |
| Hauptplatine: Entwurf | KiCad-Regelprüfung (7.0.11); eigene Nachverfolgung aller 20 Netze im Kupferbild; Abgleich mit CAD, Pico-Datenblatt und Firmware (`pcb/check_board.py`) | 0 Verstöße, 0 unverbundene Anschlüsse, alle Abgleiche bestanden | **gefertigte Platine, Lötbarkeit, Funktion** |
| Hauptplatine: Fertigungsdateien | Gerber- und Bohrdateien exportiert und mit unabhängigen Lesern wieder eingelesen (`pcb/check_gerber.py`) | 157 Bohrungen und Umriss stimmen mit der Platine überein | Annahme durch einen Fertiger – **nicht bestellt** |
| Orange Pi Zero 3W | Auswertung von zwei Berichten und einem Erfahrungsbericht (Kapitel 10) | Einschätzung | **alles** – weder Herstellerunterlagen gelesen noch Board getestet |
| Mauerfugen | Teil der Geometrieprüfung; Lage so gewählt, dass keine Stützen nötig sind | bestanden | ob 1,6 mm breite Fugen in der ersten Schicht auf deinem Drucker sauber offen bleiben; Ausmalen mit Farbe |
| Druck | – | **kein Probedruck** | alles |
| Elektrischer Aufbau | – | **nicht aufgebaut** | alles |

## 7.2 Annahmen

| Nr. | Annahme | Wirkung, falls falsch |
|---|---|---|
| A1 | – entfällt: HTML5 + JavaScript + WebGL ist von dir bestätigt – | |
| A2 | 33 mm Dicke und 640×480-Querformat sind dir lieber als ein flacheres Gerät mit Hochformat-Display | anderes Display, neues Gehäuse |
| A3 | Du druckst selbst (bestätigt). Weiter angenommen: FDM, Düse 0,4 mm, **Bett mindestens 160 × 90 mm**, PLA oder PETG | bei kleinerem Bett müssen die Schalen geteilt werden (Neukonstruktion der Trennstelle) |
| A4 | Markt Deutschland, Preise in Euro | Bezugsquellen und Summe |
| A5 | Sockel der Pi-Stiftleiste 2,54 mm, Pi-Platine 1,5 mm dick | Lage des microSD-Schlitzes und der Pi-Stützen (± 0,5 mm) – Parameter `pi_hdr_base`, `pi_t` |
| A6 | 32-Bit-System spart auf 512 MB spürbar Speicher | sonst 64 Bit nehmen |
| A7 | Wandler-Wirkungsgrad 90 %, 90 % der Akkuenergie nutzbar | Laufzeit ± 15 % |
| A8 | Vortransistor am LBO-Pin hat 4,7 kΩ / 47 kΩ (Typ MMUN2133) | Spannungsteiler an GPIO 26 neu rechnen |
| A9 | Die Koppelkondensatoren auf der Verstärkerplatine liegen in den Eingängen | sonst 10 µF in Reihe ergänzen |
| A10 | Verstärkermodul samt Bauteilen höchstens 3 mm dick (Hersteller: 2 mm); Pico-Bauteile höchstens 2,8 mm hoch | Platz vor bzw. hinter der Hauptplatine wird knapp (Kapitel 9.7, P3) |
| A11 | Pico-Testpunkte: TP3 = D+, TP2 = D− an den Stellen aus Datenblatt Abb. 5 | D+/D−-Litzen am Rechner tauschen |

## 7.3 Offene Punkte

**Vor der Bestellung**

| Nr. | Punkt |
|---|---|
| O1 | Noch offen aus den Rückfragen: Bauraum deines Druckers (mindestens 160 × 90 mm?), Land/Händler, ob 33 mm Dicke in Ordnung sind |
| O1c | **Rechner:** Du möchtest den Orange Pi Zero 3W (1 GB). Vor jeder weiteren Bestellung den Test aus Kapitel 10.5 machen und die drei Fragen aus 10.6 beantworten. Die Hauptplatine erst bestellen, wenn Display und Stromversorgung feststehen (Kapitel 9.7, P7) |
| O1b | Preis: Deine Obergrenze von 30.– ist mit dem Raspberry-Pi-Aufbau nicht erreichbar. Kapitel 8 beschreibt den einzigen gefundenen Weg (China-Handheld als Board); dessen HTML5-Tauglichkeit ist ungeprüft |
| O2 | Lieferbarkeit: Pi Zero 2 W(H), PowerBoost 1000C und passende Akkus waren am Stichtag bei mehreren Händlern vergriffen |
| O3 | Schiebeschalter mit 4-mm-Hebel: Bezeichnung „G4“ beim Händler gegen dessen Maßbild prüfen |
| O4 | Aktuelle stabile CircuitPython-Version für den Pico notieren |

**Vor dem Anschließen**

| Nr. | Punkt |
|---|---|
| O5 | Polung des Akkusteckers messen |
| O6 | Ausgangsspannung der Ladeplatine ohne Last messen (5,1–5,3 V), bevor der Pi angeschlossen wird |
| O7 | Farbbelegung/Position der USB-Testpunkte anhand des offiziellen Dokuments abgleichen; D+ und D− nicht vertauschen |
| O8 | Spannungsteiler „Akku leer“ ist selbst berechnet → zunächst weglassen oder Spannung an GPIO 26 messen (≤ 3,3 V) |

**Vor dem endgültigen Druck**

| Nr. | Punkt |
|---|---|
| O9 | Testschritt 7 (3D-Leistung) – entscheidet, ob Variante A genügt |
| O10 | Teststücke drucken; Maße aus Kapitel 5.5 an den eigenen Bauteilen nachmessen |
| O11 | Bauteilhöhen auf der Displayrückseite im Bereich des oberen Trägers ansehen (im Modell pauschal 2,3 mm) |
| O12 | Überstand der Micro-USB-Buchse der Ladeplatine über die Platinenkante messen (im Modell 0,4 mm) |
| O13 | Export mit dem bei dir installierten OpenSCAD ausprobieren, falls du Parameter änderst |

**Technisch ungeklärt (zeigt erst der Aufbau)**

| Nr. | Punkt |
|---|---|
| O14 | Läuft Chromium mit 512 MB stabil genug? Ersatz: cog |
| O15 | WebGL-Beschleunigung unter labwc bzw. cage auf dem Zero 2 W; ein Bericht nennt Flackern unter cage auf einem Pi 3B+ |
| O16 | PWM-Ton an GPIO 19 zusammen mit dem DPI-Display |
| O17 | Schaltet `gpio-poweroff` die Beleuchtung nach dem Herunterfahren zuverlässig ab? |
| O18 | Wärme im geschlossenen Gehäuse |
| O19 | Tastenumbelegung pro Spiel über uinput |

## 7.4 Passen Einkaufsliste, Verdrahtung, Stromversorgung, Software und Gehäuse zusammen?

| Prüfung | Ergebnis |
|---|---|
| Jedes Bauteil der Verdrahtung steht in der Einkaufsliste | ja (E1–E14; mit Hauptplatine zusätzlich Leiterplatte und Stiftleiste 1 × 5, Kapitel 9.3) |
| Jede Schraube/jeder Einsatz im Gehäuse steht in der Einkaufsliste | ja: 12 Einsätze; M2 × 10: 4; M2 × 14 Senkkopf: 4; M2 × 6: 7 mit Hauptplatine (2 unterer Träger, 2 oberer Träger, 2 Ladeplatine, 1 Kippgelenk), 11 mit Lochraster; M2,5 × 5: 2 |
| Pinbelegung: Display, Ton, Akkusignal ohne Doppelbelegung | ja – GPIO 19 Ton, GPIO 26 Akkusignal, GPIO 18 Beleuchtung, Rest Display |
| Tastencodes: Pico-Firmware = Server-Konfiguration = Menü = Beispielspiele | ja, per Test abgeglichen |
| Tasterpositionen: Hauptplatine = Gehäuseöffnungen | ja, die Platine wird aus den Parametern der CAD-Datei erzeugt; Abweichung 0,00 mm |
| Belegung: Taster auf der Platine → Pico-Pin → Firmware | ja, 11 von 11 (automatischer Abgleich) |
| Strombedarf ≤ Wandler | ja, typisch 0,56 A von 1 A; Spitze 0,92 A (knapp) |
| Akku passt in die Wanne, Ladeplatine auf ihre Pfosten, Pico und Verstärker auf der Hauptplatine ohne Kollision | ja (virtuelle Montage) |
| Lautsprecherhöhe, Tasterhöhe | als Parameter geführt; Einkaufsliste nennt dieselben Werte wie das Modell |
| Bekannte Unverträglichkeiten | in Kapitel 2.5 aufgeführt |

## 7.5 Dateiübersicht

| Pfad | Inhalt |
|---|---|
| `README.md` | Überblick, Rückfragen |
| `docs/01` … `10` | dieser Bauplan |
| `docs/img/` | Montageansicht, Explosionsdarstellung, Schnitt, Bestückungsplan |
| `cad/zockziegel.scad` | parametrische CAD-Quelle |
| `cad/stl/*.stl` | 9 Druckteile + 3 Teststücke (Tabelle in Kapitel 5.3) |
| `pcb/` | Hauptplatine: Fertigungsdaten, KiCad-Datei, Erzeuger- und Prüfskripte, Prüfberichte (Kapitel 9.8) |
| `cad/check/` | Teile in Einbaulage, Bauteil-Körper, `pruefbericht.json` |
| `cad/render/` | Körper für die grau dargestellten Fugen (nur für Bilder) |
| `cad/export_stl.sh`, `cad/check_stl.py` | Export und Prüfung |
| `software/install.sh` | Installation auf dem Pi |
| `software/zockziegel/` | Server und Spiele-Import |
| `software/www/` | Spielemenü |
| `software/games/` | Ziegelbrecher (2D), Ziegelflug (3D), Tasten-/Soundtest, 3D-Leistungstest |
| `software/pico/` | Tastenfirmware (CircuitPython) + Bibliothek `adafruit_hid` (MIT-Lizenz) |
| `software/system/` | `config.txt`-Block, Audio-Overlay, Kiosk-Start, Dienste |
| `software/tests/` | automatische Tests |
| `zockziegel_v0.4.zip` | alles zusammen |
| `zockziegel_v0.3.zip` | vorheriger Stand (Aufbau mit Lochrasterplatine) |

Fremde Bestandteile: three.js r162 (MIT-Lizenz, `software/games/ziegelflug/THREE-LICENSE.txt`), Adafruit CircuitPython HID 6.1.10 (MIT-Lizenz, `software/pico/lib/adafruit_hid/LICENSE.txt`).
