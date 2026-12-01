# 5 · Gehäuse und 3D-Druck

**Status: VORLÄUFIG.** Die Konstruktion beruht auf Herstellerzeichnungen, 3D-Modellen und Platinendateien, nicht auf Messungen an echten Teilen. Bitte erst die Teststücke drucken und die markierten Maße an deinen Bauteilen nachmessen, bevor du die großen Schalen druckst.

| Art der Prüfung | Status |
|---|---|
| **Rechnerische Geometrieprüfung** aller STL-Dateien | durchgeführt, bestanden (Abschnitt 5.6) |
| **Virtuelle Montage** mit vereinfachten Bauteil-Körpern, Kollisionsprüfung | durchgeführt, keine Kollision (Abschnitt 5.7) |
| **Probedruck** | **nicht durchgeführt** – ich habe keinen Drucker |

## 5.1 Ansichten

| | |
|---|---|
| ![Montage von vorn](img/montage_vorn.png) | ![Montage von hinten](img/montage_hinten.png) |
| Zusammengebaut, von vorn | Von hinten: Namensstein, offene Fugen als Lüftung |
| ![Explosionsdarstellung](img/explosion.png) | |
| Explosionsdarstellung | |
| ![Innenleben](img/montage_hinten_offen.png) | ![Frontschale innen](img/front_innen.png) |
| Rückschale abgenommen (Ansicht von hinten) | Frontschale von innen |

Längsschnitt (links = Unterkante des Geräts, oben = Front):

![Schnitt](img/schnitt_seite.png)

Farben in den Bildern: ziegelrot = Schalen · grau = Fugen (ausgemalt dargestellt) und Tasten · gelb = Träger und Hülsen · schwarz = Display · grün = Pi und Pico · gold = Hauptplatine · blau = Ladeplatine und Verstärker · hellgrau = Akku.

## 5.2 Aufbau

Außenmaße **83 × 157 × 33 mm**. Die Trennfuge läuft ringsum 14 mm hinter der Front. Alles ist an der **Frontschale** befestigt; die Rückschale ist nur Deckel – so bleibt beim Löten und bei Reparaturen alles zugänglich.

| Bauteil | Befestigung | Teile aus der Einkaufsliste |
|---|---|---|
| Display | Glas liegt innen an der Frontwand; seitlich Gehäusewände, oben zwei Rippen, unten zwei Rippen; von hinten hält der **obere Träger** (an den zwei M2,5-Muttern des Displays und an zwei Domen der Frontschale verschraubt, 0,2 mm Vorspannung) | M5 (2×), M4 (2×), M1 (2×) |
| Raspberry Pi | steckt in der Buchsenleiste des Displays; zwei Stützen in der Rückschale verhindern, dass er nach hinten herausrutscht (0,3 mm Luft) | – |
| Hauptplatine (Kapitel 9) | vier Dome in der Frontschale; ihr Lappen reicht nach unten hinter den Lautsprecher | M3 (4×), M1 (4×) |
| unterer Träger | auf vier Distanzhülsen über der Hauptplatine (dieselben vier Senkschrauben) und zwei seitlichen Domen | M4 (2×), M1 (2×) |
| Akku | Wanne im unteren Träger (64 × 52 × 9 mm), mit Schaumklebeband fixiert; drei Rippen der Rückschale halten ihn (0,5 mm Luft, Platz zum Aufquellen); vollständig von Kunststoff umgeben | M7 |
| Pico | flach auf die Rückseite der Hauptplatine gelötet (Lappen) | – |
| Verstärker | auf einer Stiftleiste auf der Vorderseite der Hauptplatine | – |
| Ladeplatine | zwei Schrauben in Pfosten des oberen Trägers | M4 (2×) |
| Lautsprecher | Ring in der Frontschale, angedrückt vom Lappen der Hauptplatine (dazwischen Schaumklebeband) | M7 |
| Gehäuse | vier Schrauben von hinten in die Eckdome; umlaufende Zunge/Falz richtet die Schalen aus | M2 (4×), M1 (4×) |

### Ziegelmauer-Optik

Das Gehäuse sieht aus wie ein Stück Klinkermauer: kantige Form (Eckenradius 2,5 mm), Steine im Läuferverband mit vertieften Fugen auf Front, Rückseite und allen vier Seiten.

| Element | Ausführung |
|---|---|
| Steine | Schichthöhe 11,5 mm, zwei Steine je Schicht (41,5 mm), jede zweite Schicht um einen halben Stein versetzt |
| Fugen | 1,6 mm breit, 0,6 mm tief (Seiten: 1,4 mm breit, 0,5 mm tief); die Trennfuge der beiden Schalen läuft wie eine senkrechte Fuge durch die Seitenflächen |
| Display | sitzt wie ein Fenster in der Mauer; darunter die „Fensterbank“ – ein durchgehender Stein mit dem Schriftzug ZOCKZIEGEL |
| Rückseite | ein „Namensstein“ mit dem Schriftzug; sechs Fugenstücke hinter dem Pi sind offen und dienen als Lüftung |
| Tasten | A/B/X/Y quadratisch (8,6 mm), START/SELECT rechteckig, MENU als kleines Quadrat; um jede Tastengruppe bleibt die Fläche glatt |
| Lautsprecher | Schlitze im selben Verband |

So wird es dem Foto ähnlich:

- **Farbe:** Schalen in mattem Ziegelrot/Terrakotta drucken, Tasten in Hellgrau oder Sandfarbe. Träger und Hülsen sieht man nicht – Restfilament genügt.
- **Graue Fugen:** dünnflüssige graue Acrylfarbe in die Fugen laufen lassen und die Oberfläche sofort mit einem Tuch abwischen; die Farbe bleibt nur in den Vertiefungen. Vorher am Tasten-Teststück üben, es hat dafür ein Stück Fuge. Alternative für Front und Rückseite: im Slicer bei 0,6 mm Höhe für eine Schicht auf graues Filament wechseln – dann ist der Fugengrund grau (an den Seitenflächen wirkt das nicht).
- **Raue Oberfläche:** Front und Rückseite auf einer strukturierten Druckplatte drucken. Für die Seitenwände im Slicer „Fuzzy Skin“ (raue Außenhaut, nur Außenwände) einschalten.
- **Fugen sauber halten:** Elefantenfuß-Kompensation im Slicer aktivieren, sonst laufen die 1,6-mm-Fugen der ersten Schicht zu.

Die Fugen sind so gelegt, dass sie ohne Stützen druckbar sind: auf Front und Rückseite sind es 1,6 mm kurze Brücken in der vierten Schicht, an den Seitenwänden laufen sie in Druckrichtung senkrecht.

**Öffnungen:** Displayfenster (71,7 × 54,4 mm, außen angefast) · Tastenöffnungen · Schlitz mit Mulde für den Schiebeschalter (Front unten links) · Lautsprecherschlitze (Front unten rechts) · Micro-USB-Ladebuchse (linke Seite oben) · microSD-Schlitz mit Fingerkerbe (rechte Seite) · sechs offene Fugenstücke hinter dem Pi als Lüftung · drei Lichtlöcher für die Lade-Leuchtdioden.

**Tastenmechanik:** Die Aktionstasten sind quadratisch und können sich in ihren Öffnungen nicht verdrehen. Jede Kappe hat unten einen Kragen, der hinter der Frontwand liegt (kann nicht herausfallen) und auf dem Stößel des Tasters aufsitzt. Der Taster bestimmt Hub (0,25 mm) und Anschlag. Zwischen Kragen und Frontwand sind 0,3 mm Luft, damit kein Taster dauerhaft gedrückt ist. Das **Steuerkreuz** ist eine Scheibe auf vier Tastern; in seine Unterseite wird eine Schraube M2 × 6 gedreht, deren Kopf als Kippgelenk auf der Platine aufsitzt – mit der Einschraubtiefe stellst du das Spiel ein.

**Isolation:** Der Akku liegt in einer geschlossenen Kunststoffwanne, getrennt von allen Lötstellen. Zwischen Tastenplatine und unterem Träger sind 5,9 mm Platz für Lötstellen und Litzen. Die Lötseiten von Pi und Pico zeigen zur Rückwand aus Kunststoff (Platinenabstand mindestens 3 mm).

**Wärme:** Der Prozessor sitzt zwischen Pi und Display (rund 9 mm Luft), hinter dem Pi sind sechs Fugenstücke offen (zusammen 182 mm²). Ob das reicht, zeigt Testschritt 10 [O].

## 5.3 Druckteile

Alle STL-Dateien liegen in `cad/stl/`, **Einheit Millimeter**, bereits in Druckausrichtung (Auflagefläche bei z = 0). Kein Teil braucht Stützstrukturen.

| Datei | Stück | Maße X × Y × Z (mm) | Liegt auf | Hinweise |
|---|---|---|---|---|
| `zockziegel_front.stl` | 1 | 83,0 × 157,0 × 16,0 | Außenseite der Front | Bettoberfläche wird Sichtfläche; glatte oder strukturierte Platte nach Geschmack |
| `zockziegel_back.stl` | 1 | 83,0 × 157,0 × 19,0 | Außenseite der Rückwand | microSD-Schlitz wird als 13-mm-Brücke gedruckt |
| `zockziegel_dpad.stl` | 1 | 30,0 × 30,0 × 6,0 | Scheibe | langsam drucken; Schichthöhe 0,12–0,16 mm für schönere Oberseite |
| `zockziegel_action_button.stl` | **4** | 11,2 × 11,2 × 5,3 | Kragen | quadratisch; alle Tasten zusammen in einem Druck |
| `zockziegel_pill_button.stl` | **2** | 12,6 × 7,1 × 4,5 | Kragen | START und SELECT |
| `zockziegel_menu_button.stl` | 1 | 8,1 × 8,1 × 3,8 | Kragen | |
| `zockziegel_lower_tray.stl` | 1 | 77,4 × 80,1 × 11,0 | Platte | Akkuwanne zeigt nach oben; seit v0.4 ohne Pfosten für den Pico |
| `zockziegel_upper_tray.stl` | 1 | 77,2 × 39,3 × 4,6 | Platte | seit v0.4 ohne Pfosten für den Verstärker |
| `zockziegel_spacer.stl` | **4** | 5,6 × 5,6 × 5,9 | Stirnfläche | Distanzhülsen |
| `zockziegel_test_button.stl` | 1 | 34,0 × 30,0 × 8,5 | Frontseite | Teststück, siehe 5.5 |
| `zockziegel_test_fit.stl` | 1 | 40,0 × 22,0 × 7,0 | – | Teststück |
| `zockziegel_test_lip.stl` | 1 (2 Hälften) | 30,0 × 22,0 × 8,0 | – | Teststück |
| `zockziegel_front_ohne_einsaetze.stl` | (statt `front`) | 83,0 × 157,0 × 16,0 | Außenseite der Front | **Sparvariante:** Kernlöcher 1,7 mm, M2-Schrauben direkt in den Kunststoff, keine Gewindeeinsätze |
| `zockziegel_test_button_ohne_einsaetze.stl` | (statt `test_button`) | 34,0 × 30,0 × 8,5 | Frontseite | Teststück zur Sparvariante |

Teilevolumen zusammen 110 cm³ → etwa 110–140 g Filament [S]. Druckzeit insgesamt grob 8–10 Stunden [S].

## 5.4 Angenommene Druckbedingungen

| Größe | Annahme [A] | Begründung |
|---|---|---|
| Verfahren | Schmelzschichtung (FDM), Düse 0,4 mm | Standard bei Heimdruckern |
| Bauraum | mindestens 160 × 90 mm Grundfläche (z. B. 180 × 180 mm) | größtes Teil 157 × 83 mm. **Auf ein 150 × 150-mm-Bett passen die Schalen nicht, auch nicht diagonal** – dann bitte Rückfrage 3 beantworten, die Schalen müssten geteilt werden. |
| Material | PLA (einfach) oder PETG (zäher, wärmefester – besser, wenn das Gerät im Sommer im Auto liegen könnte) | kein Bauteil wird im Betrieb heißer als etwa 60 °C [S] |
| Schichthöhe | 0,2 mm (Tasten wahlweise 0,12–0,16 mm) | alle Höhen im Modell sind Vielfache von 0,2 mm oder unkritisch |
| Wandlinien | 3 (bei 2,4 mm Wand ergibt das massive Wände) | Festigkeit, Halt der Gewindeeinsätze |
| Boden/Decke | 5 Schichten | Frontwand ist nur 2,0 mm dick |
| Füllung | 20 %, Gyroid oder Gitter | die meisten Bereiche sind ohnehin massiv |
| Stützen | keine | alle Überhänge ≤ 45° oder kurze Brücken |
| Haftung | bei den Schalen 5-mm-Rand (Brim) empfehlenswert | lange flache Teile heben an den Ecken gern ab |
| Erste Schicht | Elefantenfuß-Kompensation an | die Fugen der Mauer-Optik liegen in den ersten drei Schichten |

**Wandstärken:** Seitenwände 2,4 mm (6 Bahnen: außen 1,1 mm Falz + 0,2 mm Luft + 1,1 mm Zunge). Front- und Rückwand 2,0 mm (10 Schichten; in Fugen und Schriftzug bleiben 1,4 mm). In den Seitenfugen bleiben 1,9 mm. Dome für Gewindeeinsätze: Bohrung 3,2 mm, Wand mindestens 1,6 mm (Hersteller verlangt 1,3 mm [F][^ruthex]). Akkuwanne 1,2 mm, Trägerplatten 1,6 und 2,0 mm.

**Passungen:**

| Parameter | Wert | Wo |
|---|---|---|
| `tol` | 0,25 mm radial | Tasten in ihren Öffnungen (beweglich) |
| `fit` | 0,35 mm | um Display, Lautsprecher (eingelegt) |
| `lip_gap` | 0,2 mm | Zunge/Falz zwischen den Schalen |
| `btn_play` | 0,3 mm | Luft über dem Tastenkragen |
| `insert_d` | 3,2 mm | Bohrung für Gewindeeinsatz M2 × 4 [F] |
| `selftap_d` | 1,7 mm | M2-Schraube direkt in Kunststoff [A] |

Druckt dein Drucker Bohrungen zu eng (häufig), verstelle zuerst die Loch-/XY-Kompensation im Slicer – oder die Parameter oben und exportiere neu.

## 5.5 Teststücke – vor den Schalen drucken

| Teststück | Was du prüfst | Wenn es nicht passt |
|---|---|---|
| `test_fit` | Gewindeeinsatz in Bohrung 3,2 und 3,4 mm einschmelzen; M2-Schraube in Kernloch 1,7 und 1,9 mm drehen; Micro-USB-Stecker durch die 12 × 8-mm-Öffnung; microSD-Karte durch den Schlitz; Schalterhebel durch den Schlitz; MENU-Kappe durch die 6-mm-Bohrung | `insert_d`, `selftap_d`, `tol` anpassen |
| `test_button` | Enthält auch ein Stück Mauerfuge zum Üben des Ausmalens. Zwei Einsätze einschmelzen. Ein Reststück Lochraster (mind. 7 × 4 Löcher, zwei Löcher diagonal im Abstand 6 Spalten / 3 Reihen auf 2,2 mm aufbohren) mit einem Taster in der Mitte aufschrauben, Aktionstaste einlegen. **Soll:** Die Taste klickt, hat kaum Spiel und klemmt nicht; in Ruhe ist der Taster nicht gedrückt. | klemmt: `tol` größer · dauernd gedrückt: `btn_play` größer · klappert stark: `btn_play` kleiner · Taster anderer Höhe: `sw_h` |
| `test_lip` | Die beiden Hälften zusammenstecken: saugend, ohne Gewalt | `lip_gap` ändern |

Maße, die du **an deinen Bauteilen nachmessen** solltest, bevor du die Schalen druckst [O]:

| Maß | Im Modell | Parameter |
|---|---|---|
| Displayplatine Breite × Höhe | 77,01 × 64,94 mm | `dp_pcb_w`, `dp_pcb_h` |
| Display: Glasvorderseite bis Platinenrückseite | 7,6 mm | `dp_stack` |
| Display: Höhe der Buchsenleiste | 14,1 mm | `dp_hdr_h` |
| Abstand Pi-Oberseite bis Buchsenleiste (Kunststoffsockel der Stiftleiste) | 2,54 mm **[A]** | `pi_hdr_base` |
| Dicke der Pi-Platine | 1,5 mm **[A]** | `pi_t` |
| Höhe des Lautsprechers | 5,5 mm | `spk_h` |
| Höhe der Taster über der Platine | 5,0 mm | `sw_h` |
| Akku | 62,5 × 50,5 × 8,1 mm | `bat_l`, `bat_w`, `bat_t` |
| Hebellänge des Schiebeschalters | 4 mm | (Einbauhöhe beim Löten anpassen) |

Am wichtigsten sind die Tiefenmaße rund um Display und Pi: Aus ihnen ergeben sich die Lage des microSD-Schlitzes (Mitte 7,7 mm über der Rückseite) und der Abstand zur Rückwand.

## 5.6 Rechnerische Geometrieprüfung

Durchgeführt mit `cad/check_stl.py` (trimesh, manifold3d). Ergebnis in `cad/check/pruefbericht.json`.

| Prüfpunkt | Ergebnis für alle 14 Dateien |
|---|---|
| geschlossener Volumenkörper | ja |
| offene Kanten | 0 |
| nicht-manifolde Kanten | 0 |
| Flächenausrichtung einheitlich, Volumen positiv | ja |
| entartete Dreiecke / doppelte Flächen (Flächen ohne Dicke) | 0 / 0 |
| Selbstüberschneidungen (Dreieck-Dreieck-Test) | 0 |
| getrennte Körper | 1 (Falz-Teststück: 2, gewollt) |
| Auflage auf dem Druckbett | z = 0 |

Einschränkung des Tests: Dreieckspaare mit gemeinsamem Eckpunkt werden nicht auf Überschneidung geprüft. Mindestwandstärken und Überhänge prüft das Skript nicht; die habe ich konstruktiv festgelegt und an den Bildern kontrolliert.

Die Prüfung hat während der Konstruktion mehrere echte Fehler aufgedeckt, die behoben sind (unter anderem ein achteckig statt kreuzförmig geratenes Steuerkreuz und Schraubtürme, die mit der Zunge der Frontschale kollidierten).

## 5.7 Virtuelle Montage

Alle neun Druckteile in Einbaulage plus neun vereinfachte Bauteil-Körper (Display, Pi mit Buchsen und Karte, Hauptplatine mit Tastern, Pico und Verstärker an ihren neuen Plätzen auf der Platine, Ladeplatine, Akku, Lautsprecher, Stecker): **18 Körper, 153 Paare geprüft, kein Schnittvolumen über 0,05 mm³** (Stand v0.4).

Grenzen dieser Prüfung:

- Die Bauteil-Körper sind **Quader und Zylinder** nach Zeichnungsmaßen, keine exakten Abbilder. Bauteile auf der Displayrückseite sind als durchgehende 2,3-mm-Schicht angenommen.
- **Kabel sind nicht modelliert.** Kabelwege: links neben dem Pi ein 12 mm breiter Kanal von unten nach oben; zwischen Akkuwanne und Seitenwänden je 5,9 mm; hinter der Akkuwanne 4 mm.
- Schrauben sind nicht modelliert; ihre Längen sind von Hand nachgerechnet (Kapitel 2).

## 5.8 CAD-Quelle und erneuter Export

| Datei | Inhalt |
|---|---|
| `cad/zockziegel.scad` | **eine** parametrische OpenSCAD-Datei für alle Teile, Teststücke, Bauteil-Körper und die Montageansicht |
| `cad/export_stl.sh` | exportiert alle STL-Dateien |
| `cad/check_stl.py` | Geometrie- und Kollisionsprüfung |
| `cad/tools/render_views.mjs` | erzeugt die Bilder in `docs/img/` (Hilfswerkzeug) |
| `cad/render/` | dünne Körper für die grau dargestellten Fugen – nur für die Bilder, nicht drucken |

**Zwei Aufbauten:** `board_variant = "pcb"` (Standard seit v0.4: eigene Hauptplatine) oder `"lochraster"` (früherer Aufbau: Pfosten für Pico und Verstärker an den Trägern, zusätzliches Druckstück für den Lautsprecher; Export mit `VARIANTE=lochraster ./export_stl.sh`). Die fertigen Dateien des Lochraster-Aufbaus liegen in `zockziegel_v0.3.zip`.

**In OpenSCAD von Hand:** Datei öffnen, oben `part = "front";` (oder im Customizer wählen) und `mode = "print";` setzen, F6 (Rendern), dann *Datei → Exportieren → STL*. `part = "assembly"` zeigt die Montage, `part = "exploded"` die Explosionsdarstellung.

**Alle auf einmal:**

```bash
cd cad
./export_stl.sh                 # benötigt "openscad" im Suchpfad
python3 check_stl.py            # benötigt: pip install trimesh manifold3d rtree numpy
```

Exportiert und geprüft habe ich mit **OpenSCAD 2025.01.19** (WebAssembly-Ausgabe aus dem npm-Paket `openscad-wasm-prebuilt`, Manifold-Rechenkern), weil sich in meiner Arbeitsumgebung das normale OpenSCAD nicht installieren ließ. Die Datei benutzt nur Grundfunktionen; mit der verbreiteten Version 2021.01 habe ich sie **nicht** ausprobiert [O]. Der Schriftzug besteht aus eigenen Pixelbuchstaben und hängt deshalb nicht von installierten Schriftarten ab.

Import-/Exportkonvention: 1 Einheit = 1 mm. Fragt dein Slicer nach der Einheit, wähle Millimeter.

[^ruthex]: Ruthex, Maßtabelle Gewindeeinsätze – <https://www.ruthex.de>
