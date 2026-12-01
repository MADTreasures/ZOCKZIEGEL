# 2 · Einkaufsliste (Variante A)

Preise in **Euro inkl. MwSt., Markt Deutschland, abgerufen am 30.11.2026**, ohne Versand. **[F]** = am Stichtag auf der Händlerseite gelesen, **[S]** = Schätzung (nicht geprüft). Lieferbarkeit schwankt stark; mehrere Teile waren am Stichtag nicht lieferbar (vermerkt).

> **Mit der eigenen Hauptplatine** ([Kapitel 9](09_hauptplatine.md)) ändern sich einige Zeilen: E11 Lochraster entfällt, dafür kommt die Leiterplatte; M4 nur noch 7 Schrauben; Näheres in 9.3. **Mit dem Orange Pi Zero 3W** als Rechner passen E1, E3, E5 und E6 nicht mehr – siehe [Kapitel 10](10_orange_pi_zero_3w.md), dort gibt es noch keine geprüfte Einkaufsliste.

> **Erst Stufe 1 bestellen, dann testen.** Mit Pi, Speicherkarte und einem Monitor kannst du Testschritt 7 (3D-Leistung) prüfen, bevor du Geld für den Rest ausgibst. Details in [06_bau_testplan.md](06_bau_testplan.md).

## 2.1 Elektronik

| Nr. | Bauteil | Exakte Modellbezeichnung und Revision | Anz. | Funktion | Anschluss / Spannung | Preis | Quelle | Kompatibilitätshinweis |
|---|---|---|---|---|---|---|---|---|
| E1 | Rechner | **Raspberry Pi Zero 2 WH** (Zero 2 W mit aufgelöteter 40-pol. Stiftleiste) | 1 | führt Browser und Spiele aus | 5 V, typ. 0,35 A [F]; Logik 3,3 V | 20,90 € [F] | [Berrybase](https://www.berrybase.de/raspberry-pi-zero-2-wh) – am Stichtag nicht lieferbar | Die Variante **WH** nehmen: Das Display wird auf die Stiftleiste gesteckt. *Stufe 1* |
| E2 | Speicherkarte | microSDHC 32 GB, Klasse A1, z. B. SanDisk Ultra oder offizielle Raspberry-Pi-Karte | 1 | Betriebssystem **und** Spiele | Kartenhalter des Pi | 17,90 € [F] (SanDisk) / 9,90 € [F] (offizielle Karte, Welectron, nicht lieferbar) | [Berrybase](https://www.berrybase.de/) | Raspberry Pi nennt mind. 8 GB für „Lite“ [F]. *Stufe 1* |
| E3 | Display | **Waveshare 3.5inch DPI LCD**, SKU **19173**, 640×480, IPS, kapazitiver Touch (Touch bleibt ungenutzt) | 1 | Farbbildschirm | steckt auf allen 40 Pins; 5 V / 130 mA [F] | 42,90 € [F] (lagernd) / 35,69 € [F] (ca. 3 Wochen) | [Welectron](https://welectron.com/Waveshare-19173-35inch-DPI-LCD) / [Eckstein](https://eckstein-shop.de/WaveShare-Display-LCD-TFT-EN__240x240_1__640x480_1__DPI_1) | **Nicht** die HDMI-Variante „(E)“ und **nicht** das 3,5″-SPI-Display kaufen. Frei bleiben nur Pin 35 und 37. |
| E4 | Tasten-Controller | **Raspberry Pi Pico** (RP2040, SC0915), **ohne** Stiftleisten | 1 | meldet die 11 Tasten als USB-Tastatur | 5 V an VBUS; USB über Lötpunkte TP2/TP3 | ca. 4,50 € [S] | Berrybase, Welectron, Reichelt | Pico 2 geht ebenfalls (gleiche Maße, CircuitPython verfügbar) [A]. Kein „Pico W“ nötig. |
| E5 | Lade- und Wandlerplatine | **Adafruit PowerBoost 1000 Charger („1000C“), Art. 2465, Rev B** | 1 | lädt den Akku, schützt, erzeugt 5 V, schaltet unterbrechungsfrei auf USB um | Eingang Micro-USB 5 V/2 A; Ausgang 5,2 V, 1 A [F] | 23,90 € [F] (nicht lieferbar) / 18,79 € netto [F] (7 Stück) | [Berrybase](https://www.berrybase.de/adafruit-powerboost-1000) / [Kiwi Electronics](https://www.kiwi-electronics.com/en/powerboost-1000-charger-rechargeable-5v-lipo-usb-boost--1a-1824) | Nicht verwechseln mit „PowerBoost 1000 **Basic**“ (ohne Ladeteil) oder „500“. |
| E6 | Akku | LiPo 3,7 V **2500 mAh, Bauform 785060** (max. 62,5 × 50,5 × 8,1 mm), **mit Schutzschaltung**, Stecker JST-PH 2,0 mm, z. B. PKCELL LP785060 (= Adafruit 328) | 1 | Energie | 3,0–4,2 V; max. 1,5 A Dauerstrom [F] | 7,70 € [F] (nicht lieferbar) bis ca. 15 € | [Berrybase](https://www.berrybase.de/lp-785060-lithium-polymer-lipo-akku-3-7v-2500mah-mit-2-pin-jst-stecker), Adafruit 328 | **Polung vor dem Einstecken mit dem Multimeter prüfen** – bei Fremdfabrikaten kann sie vertauscht sein und zerstört dann die Platine [F]. |
| E7 | Verstärker | **Adafruit PAM8302A Mono-Verstärker, Art. 2130** | 1 | treibt den Lautsprecher; Trimmer für Höchstlautstärke | 2–5,5 V; Eingang analog | 3,90 € [F] | Berrybase | Die Schraubklemme **nicht** einlöten (Bauhöhe). |
| E8 | Lautsprecher | rund, **Ø 28 mm**, 8 Ω, 0,5–2 W, Höhe ≤ 6 mm, z. B. LD-SP-2808 (Ø 28 × 4,7 mm) | 1 | Tonausgabe | 8 Ω | 2,40 € [F] | Berrybase | Höhe im CAD einstellbar (`spk_h`, Standard 5,5 mm). Bei 0,5-W-Typen den Trimmer zurückdrehen. |
| E9 | Taster | Kurzhubtaster **6 × 6 mm, Höhe 5,0 mm**, bedrahtet, ca. 1 N (Omron B3F-1020 oder baugleich) | 11 (+3 Reserve) | Steuerkreuz 4, A/B/X/Y 4, START, SELECT, MENU | schalten Pico-GPIO gegen GND | 0,09 € je Stück [F] | Berrybase (nicht lieferbar), jedes Sortiment „6x6x5“ | **Höhe 5,0 mm** ist maßgeblich für den Tastenhub. 4,3-mm-Typen passen nicht ohne CAD-Änderung (`sw_h`). |
| E10 | Schiebeschalter | Miniatur-Schiebeschalter 1×UM, **SS-12D00 G4** (Körper 8,5 × 3,5 × 3,5 mm, Raster 2,5 mm, **Hebel 4 mm**) | 1 | Ein/Aus (schaltet nur das Steuersignal EN) | wenige µA | 0,30–0,70 € [S] | Elektronikhandel | Hebellänge im Datenblatt des Händlers prüfen [O]; mit 3-mm-Hebel ragt er nicht weit genug heraus. |
| E11 | Tastenplatine | Lochrasterplatine **50 × 70 mm**, Raster 2,54 mm, 18 × 24 Löcher, 1,6 mm | 1 | trägt Taster, Schalter, Tonfilter | – | 4,20 € / 10 Stück [F] | [Berrybase](https://www.berrybase.de/lochrasterplatine-doppelseitig-5x7cm-10-stueck) | Lochzahl nachzählen: 18 × 24. |
| E12 | Widerstände | 270 Ω, 150 Ω, 560 kΩ, 1 MΩ (je 0,25 W) | je 1 | Tonfilter; Pegelanpassung „Akku leer“ | – | ca. 1 € [S] | Elektronikhandel | – |
| E13 | Kondensatoren | 33 nF und 100 nF (Keramik oder Folie) | je 1 | Tonfilter; Entstörung | – | in E12 enthalten | Elektronikhandel | 10 nF statt 33 nF geht auch [F] (Adafruit). |
| E14 | Litze | flexibel, 0,14 mm² (AWG 26), mehrere Farben, zusammen ca. 3 m | – | Verdrahtung | – | ca. 6 € [S] | Elektronikhandel | Für die USB-Lötpunkte dünnere Litze (AWG 30) nehmen. |
| E15 | Ladekabel + Netzteil | Micro-USB-Kabel, USB-Netzteil 5 V / 2 A | 1 | Laden | – | meist vorhanden | – | Schwache Netzteile verlängern nur die Ladezeit. |

## 2.2 Mechanik

| Nr. | Bauteil | Exakte Bezeichnung | Anz. | Verwendung (eindeutige Zuordnung) | Preis | Quelle |
|---|---|---|---|---|---|---|
| M1 | Gewindeeinsätze | **M2 × 4 mm** zum Einschmelzen, Außen-Ø 3,6 mm (Ruthex RX-M2x4), Bohrung im Druckteil 3,2 mm | 12 | Frontschale: 4 Dome Tastenplatine, 2 seitliche Dome unterer Träger, 2 Dome oberer Träger, 4 Eckdome Gehäuse | 8,99 € / 70 Stück [F] | [ruthex.de](https://www.ruthex.de) |
| M2 | Schrauben M2 × 10, Linsen- oder Zylinderkopf, Kopf-Ø ≤ 4 mm | ISO 7045 / DIN 912 | 4 | Gehäuse: von hinten durch die Rückschale in die Eckdome | zusammen ca. 9 € [S] (Sortiment) | Schraubenhandel, Sortiment „M2“ |
| M3 | Schrauben **M2 × 14 Senkkopf** | ISO 7046 / DIN 965 | 4 | unterer Träger → Distanzhülse → Tastenplatine → Dom | in M2 | |
| M4 | Schrauben M2 × 6, Linsenkopf | ISO 7045 | 11 | 2 unterer Träger an Seitendomen · 2 oberer Träger an Frontschale · 2 Pico · 2 Ladeplatine · 2 Verstärker · 1 Kippgelenk im Steuerkreuz | in M2 | |
| M5 | Schrauben **M2,5 × 5**, Linsenkopf | ISO 7045 | 2 | oberer Träger an die zwei Muttern auf der Displayrückseite | in M2 | Nicht länger als 5 mm (Sackgewinde, 4 mm tief). |
| M6 | Filament | PLA oder PETG, 1,75 mm; **mattes Ziegelrot/Terrakotta** für die Schalen (ca. 100 g), Hellgrau oder Sandfarbe für die Tasten (ca. 10 g), Rest beliebig | ca. 150 g | alle Druckteile inkl. Teststücke (Teilevolumen zusammen 110 cm³) | ca. 3,50 € [S] (anteilig) | – |
| M7 | Schaumklebeband doppelseitig, 1 mm; Kaptonband; Schrumpfschlauch | – | – | Akku fixieren, Lautsprecher andrücken, Isolation | ca. 4 € [S] | – |

Kühlung: zunächst **keine**. Falls Testschritt 7 mehr als 75 °C zeigt: selbstklebender Kühlkörper 14 × 14 × 6 mm auf den Prozessor (zwischen Pi und Display sind rund 9 mm Platz) – ca. 1 € [S].

## 2.3 Kosten

| Posten | Betrag |
|---|---|
| Elektronik E1–E14 (Display bei Welectron, SanDisk-Karte) | 136,99 € |
| Mechanik M1–M7 | 25,49 € |
| **Summe Variante A** | **162,48 €** – mit günstigeren Angeboten (Display 35,69 €, offizielle Karte 9,90 €) 147,27 € |
| **Sparvariante** (Abschnitt 2.6) | **rund 125 €** |
| Versand (3–4 Händler) | ca. 15–20 € [S] |

In der Summe stecken Packungspreise, von denen du nur einen Teil verbrauchst (Einsätze, Lochraster, Schrauben, Litze: zusammen etwa 28 €).

Bestellstufen:

| Stufe | Teile | Betrag | Zweck |
|---|---|---|---|
| 1 | E1, E2 | ca. 39 € | Testschritte 1 und 7 am Monitor – klärt, ob die 3D-Leistung reicht |
| 2 | E3–E15, M1–M7 | ca. 124 € | restlicher Aufbau |

### Optionale Extras

| Teil | Zweck | Preis |
|---|---|---|
| Mini-HDMI-Adapter oder -Kabel | Testschritt 1 und 7 am Monitor/Fernseher | ca. 5 € [S] |
| Micro-USB-OTG-Adapter + USB-Tastatur | Fehlersuche direkt am Pi | ca. 4 € [S] |
| Kühlkörper 14 × 14 × 6 mm | siehe oben | ca. 1 € [S] |
| zweite Speicherkarte | Sicherungskopie des fertigen Systems | ca. 10 € |
| graue Acrylfarbe, kleines Fläschchen | Mauerfugen ausmalen (Kapitel 5.2) | ca. 3 € [S] |

### Werkzeug (nicht in der Summe)

3D-Drucker · Lötkolben mit feiner Spitze (auch zum Einschmelzen der Einsätze) und Lötzinn · **Multimeter** (Pflicht: Polung und Spannungen prüfen) · Seitenschneider, Abisolierzange, Pinzette · Kreuzschlitz-Schraubendreher PH0/PH1 mit mindestens 25 mm langem, höchstens 4 mm dickem Schaft · Bohrer 2,2 mm mit Handbohrer oder Akkuschrauber (vier Löcher in der Lochrasterplatine aufbohren) · PC mit microSD-Kartenleser · Micro-USB-**Daten**kabel (für den Pico).

## 2.4 Reicht der microSD-Steckplatz des Pi?

Ja. Auf der einen Karte liegen Betriebssystem, Spielemenü, Spiele und Spielstände; ein zusätzlicher Kartenleser im Gerät ist nicht nötig. Die Karte bleibt durch einen Schlitz in der rechten Gehäusewand zugänglich. Neue Spiele kopierst du am PC auf die Boot-Partition der Karte (die ist an jedem Rechner lesbar) oder per WLAN – siehe [04_software.md](04_software.md).

## 2.5 Was nicht zusammenpasst (bitte nicht kaufen)

| Teil | Warum es mit dem gewählten Display nicht geht |
|---|---|
| Waveshare UPS HAT (C), PiSugar S/2/3 | nutzen Federkontakte auf GPIO 2/3; das sind hier die Synchronsignale des Displays [F] |
| I2S-Verstärker MAX98357A, Audio-HATs | brauchen GPIO 18/19/21; 18 und 21 sind vom Display belegt [F] |
| Tasten direkt an den Pi-GPIOs | nur zwei Pins frei |

## 2.6 Sparliste – was noch geht

Du hast gesagt, der Preis sei zu hoch. Der Kern lässt sich nicht wegsparen: Rechner, Display, Stromversorgung mit Akku und Speicherkarte kosten zusammen rund 100 €. Sparen lässt sich am Drumherum.

**Ohne Abstriche an der Funktion:**

| Maßnahme | Ersparnis | Bemerkung |
|---|---|---|
| Display bei Eckstein (35,69 €) statt Welectron (42,90 €) | 7,21 € [F] | etwa 3 Wochen Lieferzeit |
| offizielle Raspberry-Pi-Karte 32 GB (9,90 €) statt SanDisk (17,90 €) | 8,00 € [F] | am Stichtag bei Welectron nicht lieferbar; jede Markenkarte mit 32 GB und A1 geht |
| **keine Gewindeeinsätze**: `zockziegel_front_ohne_einsaetze.stl` drucken, M2-Schrauben direkt in den Kunststoff | 8,99 € [F] | Gewinde im Kunststoff verträgt nur wenige Male Auf- und Zuschrauben – Gehäuseschrauben mit Gefühl anziehen |
| nur die 21 benötigten Schrauben kaufen statt eines Sortiments | ca. 4 € [S] | Stückliste in 2.2 |
| Litze aus alten Kabeln (Netzwerk-, Flachband-, USB-Kabel) | ca. 6 € [S] | für die 5-V-Leitungen zwei Adern parallel |
| Klebeband und Schrumpfschlauch aus dem Bestand | ca. 4 € [S] | |
| **zusammen** | **ca. 38 €** | **162 € → rund 125 €** |

**Möglich, aber mit Haken:**

| Maßnahme | Ersparnis | Haken |
|---|---|---|
| Pi Zero 2 W ohne Stiftleiste (18,90 €) und Leiste selbst einlöten | ca. 1,50 € | 40 Lötstellen, die exakt gerade sitzen müssen – lohnt nicht |
| Display direkt bei Waveshare (29,99 US-$) | einige Euro [S] | Versand, Einfuhrumsatzsteuer und Lieferzeit kommen dazu; Endpreis nicht geprüft |
| billigere Lade-/Wandlerplatine statt PowerBoost 1000C | 10–20 € [S] | Adafruit-Platine mit bq25185 und 5-V-Wandler (8,90 €): laut Hersteller bleibt der Wandler hängen, wenn beim Einschalten schon mehr als 200 mA fließen – genau das tut ein Pi mit Display. No-Name-Platinen mit IP5306 (2–4 € [S]): Verhalten beim Ein- und Ausstecken des Ladekabels und Abschaltverhalten sind nicht verlässlich dokumentiert. **Nur nehmen, wenn du bereit bist, das auf dem Tisch auszuprobieren.** |
| kleinerer Akku (2000 mAh) | ca. 2 € [S] | ein Fünftel weniger Laufzeit; Akkuwanne anpassen (`bat_l`, `bat_w`) |

Eine gezielte Suche nach günstigeren Händlern für Display, Pi und Ladeplatine konnte ich in dieser Sitzung nicht abschließen; die Preise in den Zeilen mit [S] sind deshalb Schätzungen. Unter etwa 110 € wird es mit diesem Aufbau nicht gehen [S].

**Grundsätzlich anderer Weg, falls das Budget deutlich niedriger liegen muss [O]:** ein gebrauchtes Android-Handy als Rechner, Display, Akku und Lautsprecher in einem Ziegelgehäuse, dazu nur der Pico mit den Tasten als USB-Tastatur. Das wäre viel billiger und in 3D deutlich schneller (WebGL 2), aber ein anderes Projekt: Gehäuse und Software müsste ich für das konkrete Handy neu auslegen.
