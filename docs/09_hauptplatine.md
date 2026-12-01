# 9 · Eigene Hauptplatine (Rev A)

Kennzeichnung wie in [Kapitel 1](01_machbarkeit_hardware.md): **[F]** dokumentiert, **[A]** Annahme, **[S]** Schätzung, **[O]** offen.

> **Stand: Entwurf, nur am PC geprüft.** Die Platine wurde **nicht gefertigt, nicht bestückt und nicht gemessen**. Geprüft sind die Entwurfsdateien (Regelprüfung in KiCad, Abgleich mit Gehäuse, Datenblatt und Firmware, Gegenlesen der Fertigungsdateien – siehe 9.6). Ein Entwurfsfehler, den diese Prüfungen nicht finden, kostet dich einen Satz Platinen. Bestell deshalb erst, wenn du 9.7 gelesen hast.

## 9.1 Was die Platine ist – und was nicht

Du wolltest ein eigenes Board, das du fertigen lassen kannst. Das hier ist es: eine **zweilagige Trägerplatine**, die du bei einem Leiterplattenfertiger bestellst und selbst bestückst. Sie ersetzt die Lochrasterplatine samt ihrer Handverdrahtung.

![Vorderseite](img/platine_vorn.png)
![Rückseite](img/platine_hinten.png)

*Bilder: aus den exportierten Fertigungsdateien gezeichnet (Vorschau), kein Foto.*

| Auf der Platine | Weiterhin gekaufte Module |
|---|---|
| 11 Taster, Schiebeschalter | Rechner (Raspberry Pi Zero 2 WH – oder künftig ein anderer, siehe [Kapitel 10](10_orange_pi_zero_3w.md)) |
| Raspberry Pi Pico, **flach aufgelötet** (Rückseite) | Display |
| Verstärkermodul PAM8302A auf einer Stiftleiste (Vorderseite) | Lade- und Wandlerplatine, Akku |
| Tonfilter (R1, R2, C1) und Pegelanpassung „Akku leer“ (R3, R4, C2) | Lautsprecher |
| 9 beschriftete Lötaugen für die Litzen | |

**Was sie nicht ist:** kein eigener Rechner. Prozessor, Arbeitsspeicher und Funk selbst auf eine Platine zu setzen, braucht Bauteile mit Hunderten von Kontakten unter dem Gehäuse, vier und mehr Lagen und Messgeräte, die im Hobbykeller nicht stehen – davon rate ich weiterhin ab ([Kapitel 8.9](08_variante_30.md)). Der „eigene Chip“ ist bei dieser Platine der Pico: Er sitzt als Baustein direkt auf deinem Board.

**Was sie bringt:** statt rund 40 von Hand gezogener Verbindungen auf Lochraster bleiben **8 Litzen**. Die Taster sitzen ohne Aufbiegen der Beinchen exakt unter den Tastenkappen. Billiger wird das Gerät dadurch **nicht** (siehe 9.5).

## 9.2 Aufbau

| Merkmal | Wert |
|---|---|
| Größe | 70,0 × 79,0 mm (Hauptfeld 70 × 50 mm wie die Lochrasterplatine, dazu ein Lappen 62,2 × 29 mm nach unten), Ecken R 1 mm |
| Lagen, Dicke | 2 Kupferlagen, 1,6 mm, beidseitig Lötstopp und Aufdruck |
| Leiterbahnen | 0,40 mm breit, Abstand mindestens 0,30 mm verlegt (Regelgrenze 0,20 mm) |
| Durchkontaktierungen | 72 Stück, Bohrung 0,5 mm, Auge 0,9 mm (28 in Signalleitungen, 44 verbinden die Masseflächen) |
| Bohrungen | 157: 72 × 0,5 · 14 × 0,8 · 19 × 1,0 · 44 × 1,1 (metallisiert) · 2 × 1,3 · 2 × 1,85 · 4 × 2,2 (nicht metallisiert) |
| Masse | Kupferfläche auf beiden Seiten; alle GND-Augen hängen daran |
| Befestigung | dieselben vier M2-Löcher und Distanzhülsen wie bisher |

Die Lage im Gehäuse ist unverändert: Die Vorderseite liegt 8,5 mm hinter der Frontfläche, die Taster drücken von vorn. Der Lappen reicht hinter den Lautsprecher und hält ihn in seinem Ring (dazwischen Schaumklebeband).

![Leiterbahnen](img/platine_leiterbahnen.png)

*Rot = Vorderseite, blau = Rückseite, Ansicht von vorn. Verlegt hat die Leitungen ein kleines Programm (`pcb/make_board.py`); geprüft hat sie KiCad.*

### Schaltung

Elektrisch ist es dieselbe Schaltung wie in [Kapitel 3](03_verdrahtung_strom.md), nur fest verdrahtet:

| Netz | Verbindet | Hinweis |
|---|---|---|
| BTN_UP … BTN_MENU (11 Netze) | je ein Taster ↔ Pico GP2 … GP12 (Pins 4–7, 9–12, 14–16) | gleiche Belegung wie die Firmware; der diagonal gegenüberliegende Tasterkontakt liegt an GND, die beiden übrigen Augen sind frei – so funktioniert es unabhängig von der inneren Brückung des Tasters |
| GND | Masseflächen, Pico-Pins 3, 8, 13, 18, 23, 28, 33, 38, Verstärker GND und A−, linker Schalterkontakt | |
| +5V | Lötauge „5V“ → Pico Pin 40 (VBUS) und Verstärker VIN | |
| USB_DP / USB_DM | Lötaugen „D+“ / „D−“ → Pico-Testpunkte TP3 / TP2 | TP3 = USB D+, TP2 = USB D− [F] (Pico-Datenblatt Kap. 2.1; Lage nach Abb. 5 und KiCad-Bibliothek) |
| AUD_PWM → AUD_K1 | Lötauge „AUD“ → R1 270 Ω → Verstärker A+; von dort R2 150 Ω und C1 33 nF nach GND | Tonfilter aus Kapitel 3.5 |
| LBO → BATLOW | Lötauge „LBO“ → R3 560 kΩ → Lötauge „BAT“; von dort R4 1 MΩ und C2 100 nF nach GND | Pegelanpassung aus Kapitel 3.6; Annahme A8 gilt weiter |
| EN | Lötauge „EN“ → mittlerer Schalterkontakt | Hebel links = EN an GND = aus |

### Die 8 Litzen

Lötaugen am linken Rand, von oben nach unten (Aufdruck auf beiden Seiten):

| Auge | Geht an | Bisherige Leitung (Kap. 3.3) |
|---|---|---|
| LBO | PowerBoost **LBO** (JP2 Pin 6) | Nr. 6 |
| BAT | Pi, Stiftleiste **Pin 37** (GPIO 26) | Nr. 7 |
| AUD | Pi, Stiftleiste **Pin 35** (GPIO 19) | Nr. 9 |
| EN | PowerBoost **EN** (JP2 Pin 4) | Nr. 4 |
| GND | frei (Messpunkt; oder zweite Masseleitung zur Ladeplatine) | – |
| 5V | Pi, Stiftleiste Pin 4 oder Testpunkt 5V | Nr. 12, 15 |
| D+ | Pi, Testpunkt **USB_DP** | Nr. 17 |
| D− | Pi, Testpunkt **USB_DM** | Nr. 18 |
| GND | Pi, Testpunkt GND oder Stiftleiste Pin 9 | Nr. 13, 16 |

Unverändert direkt verdrahtet bleiben: PowerBoost 5V/GND → Pi (Nr. 2, 3), Akku → PowerBoost (Nr. 8) und die zwei Litzen des Lautsprechers – die kommen jetzt an die beiden Lötaugen der **Verstärkerplatine** (im Aufdruck „Lautsprecher“). Die Leitung „PowerBoost GND → Schalter“ (Nr. 5) entfällt, weil der Schalter an der Massefläche hängt.

Die untersten vier Augen (5V, D+, D−, GND) liegen in der Reihenfolge der Adern eines USB-Kabels. Das ist Absicht: Zum Testen kannst du dort ein abgeschnittenes USB-Kabel anlöten (9.4, Schritt 6).

## 9.3 Was du anders einkaufst

Gegenüber der [Einkaufsliste](02_einkaufsliste.md):

| Änderung | Teil | Preis |
|---|---|---|
| **entfällt** | E11 Lochrasterplatine | −4,20 € |
| **neu** | Leiterplatte nach `pcb/zockziegel_hauptplatine_revA_gerber.zip`, 2 Lagen, 1,6 mm – Mindestmenge beim Fertiger meist 5 Stück | **[S]** wenige Euro für 5 Stück plus Versand; **nicht geprüft** – der genaue Betrag steht im Bestellformular, bevor du bezahlst |
| **neu** | Stiftleiste 1 × 5, Raster 2,54 mm, gerade | Cent-Betrag; liegt Adafruit-Modulen üblicherweise bei [A] |
| bleibt | E4 Pico **ohne** Stiftleisten (wichtig: nur dann lässt er sich flach auflöten) | |
| bleibt | E9 Taster 6 × 6 × 5,0 mm, E10 Schiebeschalter, E12 Widerstände, E7 Verstärker, E8 Lautsprecher | |
| genauer | E13 Kondensatoren 33 nF und 100 nF: bedrahtete Keramik-Vielschichtkondensatoren, Raster 2,54 oder 5,08 mm, **Bauhöhe höchstens 5,5 mm** (vor der Platine sind 6,5 mm Platz) | |
| weniger | M4 Schrauben M2 × 6: nur noch **7** statt 11 (Pico und Verstärker werden nicht mehr geschraubt) | |
| weniger | E14 Litze: rund 1 m genügt | |

Werkzeug: zusätzlich **Flussmittel** (Stift oder Gel) und Entlötlitze – für die Randkontakte des Pico sehr hilfreich. Der 2,2-mm-Bohrer entfällt.

## 9.4 Bestücken – Reihenfolge und Prüfungen

Niedrige Teile zuerst. „Vorn“ ist die Seite mit den Tastern.

| Nr. | Schritt | Prüfung danach |
|---|---|---|
| 0 | Leere Platine ansehen: Aufdruck lesbar, vier Befestigungslöcher frei. Mit dem Multimeter (Durchgang): Auge „5V“ gegen „GND“ → **kein** Durchgang; „D+“ gegen „D−“ → kein Durchgang. | deckt grobe Fertigungsfehler auf |
| 1 | **Pico einrichten, bevor er aufgelötet wird:** CircuitPython und Firmware aufspielen ([Kapitel 4.2](04_software.md), Schritt 2). | am PC erscheint eine Tastatur |
| 2 | **Pico auf die Rückseite:** Bauteile sichtbar, USB-Buchse an die Platinenkante (Pfeil im Aufdruck), Pin 1 an die Ecke mit der „1“. Mit Klebeband fixieren, zuerst zwei diagonale Randkontakte heften, Lage prüfen, dann alle 40 verlöten (Flussmittel!). | Lupe: jede Lötstelle benetzt Fläche **und** Randkontakt; keine Brücken. Durchgang: Pico-Pin 38 ↔ Auge „GND“, Pin 40 ↔ Auge „5V“ |
| 3 | **USB-Testpunkte:** Platine umdrehen. In den beiden Löchern „D+“ und „D−“ (links neben dem Verstärkerfeld) sieht man die goldenen Punkte TP3/TP2 auf der Unterseite des Pico. Feine Spitze ins Loch, 2–3 s wärmen, Lot zugeben, bis das Loch gefüllt ist. | Die beiden Löcher sind 2 mm auseinander: **keine Brücke**. Durchgang zwischen den Augen „D+“ und „D−“ muss weiterhin offen sein |
| 4 | Widerstände R1–R4 und Kondensatoren C1, C2 von vorn einstecken (Werte stehen im Aufdruck), hinten löten, Beinchen kürzen. | R1 270 Ω: zwischen Auge „AUD“ und Verstärker-Auge „A+“ messen → 270 Ω |
| 5 | **Taster** von vorn einstecken (sie rasten ein), hinten löten. Schiebeschalter erst in Schritt 9. | Durchgang zwischen Tasterauge oben links und GND nur bei gedrückter Taste |
| 6 | **Zwischentest am PC:** Micro-USB-Kabel in die Buchse des Pico. | Jede Taste tippt ihr Zeichen. **Optional, prüft die Lötstellen aus Schritt 3:** Pico-Kabel abziehen, ein abgeschnittenes USB-Kabel an die Augen 5V (rot), D+ (grün), D− (weiß), GND (schwarz) löten [A: übliche Aderfarben – nachmessen] und am PC einstecken → die Tastatur muss ebenfalls erscheinen. Danach wieder ablöten |
| 7 | **Verstärker:** Stiftleiste 1 × 5 von vorn in die Augen GND/VIN/SD/A−/A+ stecken und hinten löten. Modul hochkant aufsetzen (Bauteile nach vorn, Beschriftung der Stifte muss zum Aufdruck passen), oben löten, **Stifte bündig abkneifen** – darüber sind nur rund 0,4 mm Luft bis zur Frontwand. Unter das freie Ende des Moduls ein Stück Schaumklebeband. Die Schraubklemme nicht einlöten. | Durchgang Modul-„Vin“ ↔ Auge „5V“; Modul-„GND“ ↔ Auge „GND“ |
| 8 | Litzen (9.2) von hinten in die Augen stecken und löten; Lautsprecherlitzen an die Augen des Verstärkermoduls. | Zugprobe |
| 9 | Platine probeweise in die Frontschale legen, **Schiebeschalter** so hoch einlöten, dass der Hebel bündig mit der Front abschließt (wie in Kapitel 3.4). | Hebel lässt sich schieben, klemmt nicht |
| 10 | Auf die Vorderseite im markierten Kreis **Schaumklebeband** kleben, so dick, dass der Lautsprecher beim Einbau leicht angedrückt wird (Spalt rechnerisch 1,0 mm bei 5,5 mm Lautsprecherhöhe). | Lautsprecher wackelt nicht, Platine liegt ohne Spannung auf den Domen |

Die Montage im Gehäuse läuft danach wie in [Kapitel 6](06_bau_testplan.md); es entfallen das Aufschrauben von Pico und Verstärker und das Druckstück des Lautsprechers.

> **Nie** gleichzeitig die USB-Buchse des Pico mit einem PC verbinden, solange die Platine am eingeschalteten ZOCKZIEGEL hängt (zwei USB-Hosts, zwei 5-V-Quellen). In der Frontschale kommt man ohnehin nicht an die Buchse.

## 9.5 Bestellen und Kosten

Datei für den Fertiger: **`pcb/zockziegel_hauptplatine_revA_gerber.zip`** (9 Dateien: Kupfer, Lötstopp und Aufdruck je vorn/hinten, Umriss, zwei Bohrdateien).

| Angabe im Bestellformular | Wert |
|---|---|
| Lagen / Größe | 2 / 70 × 79 mm (wird aus der Datei gelesen – vergleichen!) |
| Dicke / Kupfer | 1,6 mm / 35 µm (1 oz) |
| Oberfläche | bleifrei verzinnt (HASL bleifrei) genügt; chemisch Gold (ENIG) ist ebener und lötet sich an den Pico-Flächen angenehmer |
| Farbe | beliebig |
| Bestückung durch den Fertiger | **nein** (alles von Hand) |
| Durchkontaktierungen | abgedeckt („tented“), das ist in den Dateien so angelegt |

Bitte die **Vorschau des Fertigers** mit den Bildern oben vergleichen: Umriss mit Lappen, vier große Löcher, Schrift lesbar und auf der Rückseite spiegelverkehrt angelegt (damit sie auf der fertigen Rückseite richtig herum steht).

**Kosten ehrlich eingeordnet:** Die Platine selbst ist ein kleiner Posten [S]. Sie ersetzt aber nur Lochraster und Litze. Rechner, Display, Stromversorgung und Akku bleiben, damit bleibt der Gesamtpreis in der Größenordnung der [Sparliste](02_einkaufsliste.md) (rund 125 €) – eher einige Euro darüber, weil Versand und gegebenenfalls Einfuhrabgaben für die Platinenbestellung dazukommen ([Kapitel 8.8](08_variante_30.md)). Die früher genannte Spanne von 80–100.– erreicht dieser Aufbau nach heutigem Stand nicht.

## 9.6 Was geprüft ist

Alles **rechnerisch am PC**, mit `pcb/check_board.py` und `pcb/check_gerber.py`; die Berichte liegen als `pcb/pruefbericht_platine.json` und `pcb/pruefbericht_gerber.json` bei.

| Prüfung | Werkzeug | Ergebnis |
|---|---|---|
| Regelprüfung: Abstände, Kurzschlüsse, Bohrungen, Rand, Bauteil-Grundrisse | KiCad 7.0.11 (DRC) | 0 Verstöße, 0 unverbundene Anschlüsse. Abgeschaltet ist nur die Meldung „Grundriss stammt nicht aus einer Bibliothek“ (die Grundrisse erzeugt das Skript) |
| Jedes der 20 Netze von Anschluss zu Anschluss verbunden, kein Kontakt zu fremden Netzen oder freien Augen | eigene Nachverfolgung im Kupferbild (unabhängig von KiCad) | bestanden (73 Anschlüsse, 44 freie Augen) |
| Tastermitten, Befestigungslöcher, Schalter = Gehäuseöffnungen | Abgleich mit `cad/zockziegel.scad` | Abweichung 0,00 mm (beide rechnen aus denselben Parametern) |
| Umriss frei von Wand, Eckblöcken, Seitendomen, Display | Abgleich mit dem CAD | kleinster Abstand 1,00 mm |
| Platine, Pico und Verstärker im Gehäuse | virtuelle Montage (`cad/check_stl.py`), 18 Körper, 153 Paare | keine Kollision |
| Pico-Lötflächen | gegen die Maße aus dem Pico-Datenblatt (Abb. 5) nachgerechnet | 40 Flächen und TP2/TP3 an der Soll-Position |
| Belegung Taster → GPIO → Pico-Pin | gegen `software/pico/code.py` | 11 von 11 stimmen |
| Fertigungsdateien | Bohrdateien mit eigenem Leser, Gerber mit dem Paket gerbonara 1.6.3 wieder eingelesen | 149 + 8 Bohrungen in Zahl, Durchmesser und Lage gleich der Platine; Umriss 70 × 79 mm; alle sechs Lagen enthalten Daten |

**Nicht geprüft und nur am echten Teil zu klären:** ob der Fertiger die Dateien ohne Rückfrage annimmt · Lötbarkeit der Randkontakte und der Testpunkt-Löcher · ob der Pico plan aufliegt · Bauhöhe deiner Kondensatoren und des Verstärkermoduls · Störungen auf den USB-Leitungen (je rund 34 mm auf der Platine, dazu die Litzen; für die langsame USB-Betriebsart des Pico erwarte ich keine Probleme [S]) · Tastenhub mit echten Tastern.

## 9.7 Risiken und offene Punkte

| Nr. | Punkt | Was tun |
|---|---|---|
| P1 | **D+ und D− vertauscht?** Die Zuordnung TP2/TP3 stammt aus zwei Unterlagen, ist aber nicht am Gerät gemessen. | Auf der Unterseite deines Pico stehen „TP2“ und „TP3“ aufgedruckt – vor dem Auflöten mit dem Aufdruck „D−“/„D+“ der Platine vergleichen. Sollte die Tastatur am Pi nicht erscheinen: die Litzen D+ und D− am **Pi** tauschen, die Platine bleibt, wie sie ist |
| P2 | Lötstelle durch ein 1-mm-Loch auf einen verdeckten Punkt (Schritt 3) ist die heikelste Stelle. | Prüfung mit dem abgeschnittenen USB-Kabel (Schritt 6) |
| P3 | Verstärkermodul: Maße aus der Platinendatei des Herstellers [F], Dicke laut Hersteller 2 mm [F]; mit Stiftleistensockel bleiben rechnerisch rund 1 mm bis zur Frontwand, an den gekürzten Stiften 0,4 mm. | Modul vor dem Löten auflegen und Höhe messen: Oberkante höchstens 6,3 mm über der Platine. Sonst die Stiftleiste ohne Kunststoffsockel verwenden (Modul 1 mm tiefer setzen) |
| P4 | Schiebeschalter: Stiftraster 2,5 mm laut Händlerangabe, nicht am Datenblatt geprüft (O3). Die Bohrungen (1,0 mm) nehmen 2,5 und 2,54 mm auf. | Schalter vor dem Löten probestecken |
| P5 | Taster mit anderem Lochbild als 6,5 × 4,5 mm passen nicht. | „6×6 mm, bedrahtet, 4 Beinchen“ kaufen |
| P6 | Es ist Rev A. Ich rechne damit, dass nach dem ersten Aufbau Kleinigkeiten zu ändern sind. | Erst **eine** Platine vollständig aufbauen und testen |
| P7 | Soll ein anderer Rechner als der Pi Zero 2 W verwendet werden (Kapitel 10), bleiben Taster, Pico, Schalter und USB gleich; die Werte von R1/R2/C1 und die Leitungen AUD/BAT/LBO hängen dann von Tonquelle und Stromversorgung ab. | **Vor der Bestellung der Platine** klären |

## 9.8 Dateien und Neuerzeugung

| Datei | Inhalt |
|---|---|
| `pcb/zockziegel_hauptplatine_revA_gerber.zip` | Fertigungsdaten |
| `pcb/gerber/` | dieselben Dateien einzeln |
| `pcb/zockziegel_hauptplatine.kicad_pcb`, `.kicad_pro` | Platine für KiCad 7 oder neuer (zum Ansehen und Ändern) |
| `pcb/make_board.py` | erzeugt die Platine aus den Maßen in `cad/zockziegel.scad` |
| `pcb/check_board.py`, `pcb/check_gerber.py` | Prüfungen aus 9.6 |
| `pcb/export_fab.sh` | alles in einem Durchlauf: erzeugen, prüfen, exportieren, ZIP packen |
| `pcb/netzliste.json` | alle Anschlüsse mit Lage und Netz |
| `pcb/leiterbahnplan.svg`, `pcb/gerber_vorschau_*.svg` | Bilder |
| `pcb/drc_bericht.txt`, `pcb/pruefbericht_*.json` | Prüfberichte |

Einen Schaltplan als KiCad-Datei gibt es nicht; die Verbindungen stehen in 9.2 und in `netzliste.json`. Änderst du Gehäusemaße oder Tasterpositionen im CAD, erzeugt `./pcb/export_fab.sh` eine dazu passende Platine neu (KiCad 7 mit Python-Modul, numpy, shapely).

Das Gehäuse kennt beide Aufbauten: `board_variant = "pcb"` (Standard) oder `"lochraster"` in `cad/zockziegel.scad`. Die Version mit Lochraster liegt vollständig in `zockziegel_v0.3.zip`.

## Quellen

- Raspberry Pi Pico Datasheet, Kap. 2.1 (Testpunkte) und 2.2, Abb. 5 (Lötflächen): <https://datasheets.raspberrypi.com/pico/pico-datasheet.pdf>
- KiCad-Bibliothek, Grundriss `RaspberryPi_Pico_SMD` (Lage und Benennung TP1–TP6): <https://gitlab.com/kicad/libraries/kicad-footprints/-/tree/master/Module.pretty>
- Adafruit PAM8302, Platinendatei (Maße, Stiftbelegung): <https://github.com/adafruit/Adafruit-PAM8302-Mono-Amplifier-PCB>
- Omron B3F, Datenblatt des Herstellers (Lochbild 6,5 × 4,5 mm, Anschlussnummern) – wie in Kapitel 2
