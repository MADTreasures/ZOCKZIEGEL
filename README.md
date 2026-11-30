# ZOCKZIEGEL

Selbst gebaute, tragbare Retro-Spielkonsole im Game-Boy-Stil, die **HTML5-/JavaScript-Spiele direkt auf dem Gerät** ausführt – mit 3D-gedrucktem Gehäuse.

![ZOCKZIEGEL](docs/img/montage_vorn.png)

> **Version 0.1 – vorläufiger Entwurf, Stand 30.11.2026.**
> Bauplan, Software und Gehäuse sind aus Herstellerunterlagen entwickelt. **Nichts davon wurde bisher auf echter Hardware gebaut, gemessen oder gedruckt.** Am PC getestet sind Menü, Server und Beispielspiele; rechnerisch geprüft sind die STL-Dateien und die virtuelle Montage. Was genau geprüft ist, steht in [docs/07_pruefstatus.md](docs/07_pruefstatus.md).

## Auf einen Blick

| | |
|---|---|
| Rechner | Raspberry Pi Zero 2 WH (4 × 1 GHz, 512 MB) |
| Display | Waveshare 3,5″ DPI, 640 × 480, IPS, 60 Hz |
| Tasten | Steuerkreuz, A/B/X/Y, START, SELECT, MENU (11 Taster an einem Raspberry Pi Pico als USB-Tastatur) |
| Ton | Lautsprecher 28 mm, Lautstärke im Menü |
| Strom | LiPo 2500 mAh, Laden über Micro-USB, Spielen beim Laden möglich; Laufzeit rund 2–4 h (geschätzt) |
| Speicher | eine microSD-Karte für System und Spiele |
| Software | Raspberry Pi OS Lite, Chromium im Vollbild, eigenes Spielemenü, startet automatisch, läuft offline |
| Gehäuse | 83 × 157 × 33 mm, 10 Druckteile, ohne Stützstrukturen druckbar |
| Kosten | rund 150–165 € plus Versand |

## Machbarkeit in drei Sätzen

2D-Browserspiele sind auf dieser Hardware realistisch. Einfache 3D-Spiele sind **nur mit WebGL 1** möglich; ob das festgelegte Ziel (rund 5 000 Dreiecke bei 640 × 480 mit mindestens 30 Bildern pro Sekunde) erreicht wird, ist geschätzt und muss in Testschritt 7 gemessen werden – am besten **bevor** du das Gehäuse druckst. Mehr Reserve (WebGL 2) bietet ein Raspberry Pi 4, der aber ein größeres Gehäuse und eine stärkere Stromversorgung braucht.

## Drei Rückfragen an dich

1. **Welche Spiele?** Meinst du mit „HTML/Java“ wirklich HTML5 + JavaScript (meine Annahme) – oder echte Java-Programme bzw. alte Java-Handyspiele? Und hast du bestimmte Spiele oder Werkzeuge im Auge? (Exporte aus Godot 4 oder aktuellem Unity brauchen WebGL 2 und damit Variante B.)
2. **Budget und Bauform?** Passen rund 160 € und ein 33 mm dicker „Ziegel“ mit 3,5″-Querformat-Display – oder soll es flacher werden (2,8″-Hochformat-Display, neues Gehäuse)? In welchem Land bestellst du (Preise und Händler)?
3. **Welcher 3D-Drucker?** Bauraum, Düsendurchmesser, Material – und traust du dir feine Lötarbeiten zu (vier Lötpunkte mit rund 1,5 mm Durchmesser)?

Bis dahin gelten die Annahmen aus [docs/07_pruefstatus.md](docs/07_pruefstatus.md#72-annahmen).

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

## Dateien

| Was | Wo |
|---|---|
| STL-Dateien (10 Druckteile, 3 Teststücke) | [`cad/stl/`](cad/stl) |
| CAD-Quelle (OpenSCAD, parametrisch) | [`cad/zockziegel.scad`](cad/zockziegel.scad) |
| Software für den Pi | [`software/`](software) |
| Tastenfirmware für den Pico | [`software/pico/`](software/pico) |
| Alles in einer Datei | [`zockziegel_v0.1.zip`](zockziegel_v0.1.zip) |

## Empfohlene Reihenfolge

1. Kapitel 1 lesen, Rückfragen beantworten.
2. **Bestellstufe 1** (Pi + Speicherkarte, rund 39 €) – Testschritte 1 und 7 am Monitor.
3. Reicht die 3D-Leistung: Rest bestellen, Schritte 2–8 auf dem Tisch aufbauen.
4. Teststücke drucken, Maße prüfen, dann Gehäuse drucken und montieren.

## Lizenzen fremder Bestandteile

three.js r162 (MIT) im Beispielspiel „Ziegelflug“ · Adafruit CircuitPython HID 6.1.10 (MIT) in der Tastenfirmware. Die Lizenztexte liegen jeweils im Ordner.
