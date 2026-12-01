# ZOCKZIEGEL

Selbst gebaute, tragbare Retro-Spielkonsole, die **HTML5-/JavaScript-Spiele direkt auf dem Gerät** ausführt – in einem 3D-gedruckten Gehäuse, das aussieht wie ein Stück Ziegelmauer.

![ZOCKZIEGEL](docs/img/montage_vorn.png)

> **Version 0.4 – vorläufiger Entwurf, Stand 1.12.2026.** Neu: eigene **Hauptplatine** zum Fertigenlassen ([Kapitel 9](docs/09_hauptplatine.md)) und eine Einschätzung zum **Orange Pi Zero 3W** als Rechner ([Kapitel 10](docs/10_orange_pi_zero_3w.md)).
> Bauplan, Software und Gehäuse sind aus Herstellerunterlagen entwickelt. **Nichts davon wurde bisher auf echter Hardware gebaut, gemessen oder gedruckt.** Am PC getestet sind Menü, Server und Beispielspiele; rechnerisch geprüft sind die STL-Dateien und die virtuelle Montage. Was genau geprüft ist, steht in [docs/07_pruefstatus.md](docs/07_pruefstatus.md).

## Auf einen Blick

| | |
|---|---|
| Rechner | Raspberry Pi Zero 2 WH (4 × 1 GHz, 512 MB) |
| Display | Waveshare 3,5″ DPI, 640 × 480, IPS, 60 Hz |
| Tasten | Steuerkreuz, A/B/X/Y, START, SELECT, MENU (11 Taster an einem Raspberry Pi Pico als USB-Tastatur) – auf einer **eigenen Leiterplatte** |
| Ton | Lautsprecher 28 mm, Lautstärke im Menü |
| Strom | LiPo 2500 mAh, Laden über Micro-USB, Spielen beim Laden möglich; Laufzeit rund 2–4 h (geschätzt) |
| Speicher | eine microSD-Karte für System und Spiele |
| Software | Raspberry Pi OS Lite, Chromium im Vollbild, eigenes Spielemenü, startet automatisch, läuft offline |
| Gehäuse | 83 × 157 × 33 mm, Ziegelmauer-Optik mit Fugen, 9 Druckteile, ohne Stützstrukturen druckbar |
| Kosten | Raspberry-Pi-Aufbau: rund 125 € (Sparvariante) bis 165 € plus Versand · 30.–-Variante: siehe Kapitel 8 |

## Machbarkeit in drei Sätzen

2D-Browserspiele sind auf dieser Hardware realistisch. Einfache 3D-Spiele sind **nur mit WebGL 1** möglich; ob das festgelegte Ziel (rund 5 000 Dreiecke bei 640 × 480 mit mindestens 30 Bildern pro Sekunde) erreicht wird, ist geschätzt und muss in Testschritt 7 gemessen werden – am besten **bevor** du das Gehäuse druckst. Mehr Reserve (WebGL 2) bietet ein Raspberry Pi 4, der aber ein größeres Gehäuse und eine stärkere Stromversorgung braucht.

## Stand der Rückfragen

| Frage | Deine Antwort | Folge |
|---|---|---|
| Spiele | HTML5 | Plan bleibt; Java ist kein Thema |
| Budget | **höchstens 30.–**, mit billigem Board aus China | Mit dem Raspberry-Pi-Aufbau unerreichbar (Sparvariante rund 125 €). Neuer Weg in [Kapitel 8](docs/08_variante_30.md): ein fertiges China-Handheld (R36S, ca. 21–30 US-$) als „Board“ – **Konzept, ob HTML5 darauf läuft, ist ungeprüft** |
| 3D-Druck | machst du selbst | **noch offen: Bauraum** – die Schalen brauchen mindestens 160 × 90 mm Bett |
| Eigenes Board | ja, zum Fertigenlassen | [Kapitel 9](docs/09_hauptplatine.md): Trägerplatine für Tasten, Pico, Verstärker – am PC geprüft, **nicht gefertigt**. Ein eigener Rechner-Chip auf eigener Platine bleibt unrealistisch (Kapitel 8.9) |
| Rechner | **Orange Pi Zero 3W, 1 GB** (dein Wunsch vom 1.12.) | Möglich, aber kein Austausch eins zu eins: anderes Display, stärkere Stromversorgung, Kühlung, ungeprüfte Grafikbeschleunigung im Browser. Einschätzung und Testplan in [Kapitel 10](docs/10_orange_pi_zero_3w.md). **Kapitel 1–7 beschreiben weiterhin den Aufbau mit dem Raspberry Pi Zero 2 W** |

Noch nicht beantwortet: Bauraum des Druckers, 33 mm Dicke – und die drei Fragen zum Orange Pi in Kapitel 10.6.

## Bauplan

| Kapitel | Inhalt |
|---|---|
| [1 · Machbarkeit und Hardware](docs/01_machbarkeit_hardware.md) | Plattformvergleich, Grenzen, 3D-Ziel, Empfehlung, Bedeutung von „HTML/Java“ |
| [2 · Einkaufsliste](docs/02_einkaufsliste.md) | alle Teile mit Modell, Preis, Quelle; Gesamtkosten; Werkzeug |
| [3 · Verdrahtung und Strom](docs/03_verdrahtung_strom.md) | Verbindungstabelle, Bestückungsplan, Leistungsbilanz, Akkulaufzeit, Ausschalten |
| [4 · Software](docs/04_software.md) | Installation, Ordner, Tasten, Spiele hinzufügen, Wiederherstellung |
| [5 · Gehäuse und Druck](docs/05_gehaeuse_druck.md) | Druckteile, Einstellungen, Teststücke, Prüfergebnisse, CAD-Export |
| [6 · Bau- und Testplan](docs/06_bau_testplan.md) | zehn Schritte mit erwartetem Ergebnis und Fehlersuche, Montagefolge |
| [7 · Prüfstatus](docs/07_pruefstatus.md) | was geprüft ist, Annahmen, offene Punkte, Dateiübersicht |
| [8 · Variante für 30.–](docs/08_variante_30.md) | Konzept mit einem China-Handheld als Board, Vorgehen in sechs Schritten |
| [9 · Eigene Hauptplatine](docs/09_hauptplatine.md) | Leiterplatte zum Fertigenlassen: Aufbau, Bestücken, Bestellen, Prüfungen, Risiken |
| [10 · Orange Pi Zero 3W](docs/10_orange_pi_zero_3w.md) | was sich mit diesem Rechner ändert, erster Plan unter Annahmen, Test vor dem Kauf der übrigen Teile |

## Dateien

| Was | Wo |
|---|---|
| STL-Dateien (9 Druckteile, 3 Teststücke) | [`cad/stl/`](cad/stl) |
| Hauptplatine: Fertigungsdaten (Gerber + Bohrdaten) | [`pcb/zockziegel_hauptplatine_revA_gerber.zip`](pcb/zockziegel_hauptplatine_revA_gerber.zip) |
| Hauptplatine: KiCad-Datei, Erzeuger- und Prüfskripte | [`pcb/`](pcb) |
| CAD-Quelle (OpenSCAD, parametrisch) | [`cad/zockziegel.scad`](cad/zockziegel.scad) |
| Software für den Pi | [`software/`](software) |
| Tastenfirmware für den Pico | [`software/pico/`](software/pico) |
| 3D-Teileplaner (Tasten, Joystick, Display selbst platzieren) | [`werkzeuge/teileplaner/`](werkzeuge/teileplaner) |
| Alles in einer Datei | [`zockziegel_v0.4.zip`](zockziegel_v0.4.zip) |
| Vorheriger Stand mit Lochrasterplatine | [`zockziegel_v0.3.zip`](zockziegel_v0.3.zip) |

## Empfohlene Reihenfolge

0. **Wenn es der Orange Pi werden soll:** zuerst Kapitel 10 lesen und den Test in 10.5 machen – die Schritte unten gelten für den Raspberry Pi Zero 2 W.
1. Kapitel 1 lesen, Sparliste (Kapitel 2.6) durchgehen.
2. **Bestellstufe 1** (Pi + Speicherkarte, rund 39 €) – Testschritte 1 und 7 am Monitor.
3. Reicht die 3D-Leistung: Rest bestellen, Schritte 2–8 auf dem Tisch aufbauen.
4. Teststücke drucken, Maße prüfen, dann Gehäuse drucken und montieren.

## Lizenzen fremder Bestandteile

three.js r162 (MIT) im Beispielspiel „Ziegelflug“ · Adafruit CircuitPython HID 6.1.10 (MIT) in der Tastenfirmware. Die Lizenztexte liegen jeweils im Ordner.
