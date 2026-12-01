# 6 · Bau-, Montage- und Testplan

Grundsatz: **Erst auf dem Tisch zum Laufen bringen, dann einbauen.** Jeder Schritt hat ein überprüfbares Ergebnis. Geh erst weiter, wenn es erreicht ist. Keiner dieser Schritte ist von mir an echter Hardware ausgeführt worden; „erwartetes Ergebnis“ beschreibt, was laut Dokumentation passieren soll.

Sicherheit vorab:

- **LiPo-Akku:** nie kurzschließen, nicht quetschen, nicht anstechen, nicht am Akku selbst löten. Polung vor dem ersten Einstecken messen. Beim Laden nicht unbeaufsichtigt lassen, solange das Gerät neu ist.
- **Vor jedem Löten:** Akku abstecken, USB abziehen.
- Statische Aufladung: Platinen an den Kanten anfassen.

## Schritt 1 · Grundsystem mit externer Stromversorgung starten

| | |
|---|---|
| Aufbau | Pi **ohne** Display. Speicherkarte nach Kapitel 4.2 (Schritt 1). USB-Netzteil 5 V / 2 A an **PWR IN**. Optional Monitor am Mini-HDMI-Anschluss. |
| Erwartetes Ergebnis | Grüne Leuchtdiode flackert; nach 1–2 Minuten antwortet `ssh zock@zockziegel.local`. `uname -a` zeigt Kernel 6.18. |
| Typische Fehler | Kein WLAN (Tippfehler im Imager) · falsche Buchse (USB statt PWR IN) · nur Ladekabel ohne ausreichenden Querschnitt |
| Fehlersuche | Leuchtdiode dunkel → Netzteil/Kabel tauschen. Leuchtdiode blinkt regelmäßig → Karte neu schreiben. Kein SSH → Monitor und USB-Tastatur anschließen, `nmcli device wifi list`, `hostname -I`. |

Danach `install.sh` ausführen (Kapitel 4.2, Schritt 3) und neu starten.

**Solange das Display noch nicht aufgesteckt ist** (Test am HDMI-Monitor): in `/boot/firmware/config.txt` die vier Display-Zeilen (`dtoverlay=vc4-kms-dpi-generic…` und die drei `dtparam`-Zeilen darunter) mit `#` auskommentieren. Sonst gibt der Pi das Menü auf dem nicht angeschlossenen Display-Ausgang aus. Vor Schritt 2 die `#` wieder entfernen.

## Schritt 2 · Display einrichten

| | |
|---|---|
| Aufbau | Strom ab. Display auf die Stiftleiste stecken (Pin 1 auf Pin 1, alle 40 Pins greifen; der Pi liegt hinter der unteren Displayhälfte). Strom an. |
| Erwartetes Ergebnis | Beleuchtung an, nach 30–60 s das Spielemenü, scharf, 640 × 480, Schrift lesbar. `kmsprint` oder `cat /sys/class/drm/card*-DPI-1/modes` zeigt `640x480`. |
| Typische Fehler | um einen Pin versetzt aufgesteckt · `config.txt`-Block fehlt oder steht vor einem `[cm4]`-Abschnitt · Bild steht kopf |
| Fehlersuche | **Dunkel, Beleuchtung an:** `dmesg \| grep -i -E "dpi\|panel\|vc4"`. Auf das Hersteller-Overlay wechseln (Kapitel 4.2). **Beleuchtung aus:** `sudo pinctrl set 18 op dh` [F]. **Falsche Farben/Flimmern:** Sitz der Stiftleiste; Pixeltakt im Overlay prüfen. **Kopfüber:** in `kiosk.conf` `ZZ_COMPOSITOR=cage` und in `kiosk-session.sh` `cage -r -r --` verwenden, oder Kernel-Parameter `video=DPI-1:640x480M@60,rotate=180` [F]. |

> **Mit der eigenen Hauptplatine** ([Kapitel 9](09_hauptplatine.md)): Das Bestücken und die Zwischentests der Platine stehen in 9.4 und ersetzen das Löten der Lochrasterplatine in Schritt 3 und den Aufbau des Tonfilters in Schritt 4. Die erwarteten Ergebnisse der Schritte bleiben gleich.

## Schritt 3 · Tasten einzeln und in Kombination testen

| | |
|---|---|
| Aufbau | Erst nur den Pico am **PC** (Kapitel 4.2, Schritt 2). Dann Tastenplatine nach [Bestückungsplan](03_verdrahtung_strom.md#34-tastenplatine) löten und mit dem Pico verbinden, weiter am PC testen. Zuletzt Pico an den Pi (Leitungen 15–18). |
| Erwartetes Ergebnis | Am PC: Jede Taste tippt ihr Zeichen (Pfeile, Leerzeichen, y/z, x, c, Enter, Esc). Am Gerät im Programm **„Tasten- und Soundtest“**: alle zehn Felder werden grün, „Erkannt 10/10“; ▲ + ◀ + A + B + X gleichzeitig → „maximal 5“. MENU öffnet das Pausenmenü. |
| Typische Fehler | Taster um 90° verdreht (dann ist er dauernd geschlossen) · kalte Lötstelle · GND-Sammelleitung nicht durchverbunden · D+ und D− vertauscht |
| Fehlersuche | **Am Pi keine Tastatur:** `lsusb` muss ein Gerät „Raspberry Pi Pico“/„CircuitPython“ zeigen; `dmesg \| tail`. Fehlt es → D+/D− tauschen, 5 V an VBUS messen. **Eine Taste dauernd aktiv:** Taster diagonal verdrahtet? Mit Multimeter prüfen. **Taste prellt doppelt:** in `code.py` `interval=0.02`. **MENU ohne Wirkung:** `systemctl status zockziegel-server`, Hinweis „python3-evdev nicht installiert“ im Protokoll. |

## Schritt 4 · Sound und Lautstärke prüfen

| | |
|---|---|
| Aufbau | Tonfilter, Verstärker, Lautsprecher (Leitungen 9–14). Trimmer am Verstärker zunächst auf ein Drittel. |
| Erwartetes Ergebnis | `speaker-test -c2 -t sine -f 440 -l 1` gibt einen klaren Ton. Im Tastentest: A + B → 1 s Ton; X → Tonleiter. Lautstärke im Menü ändert die Lautheit in Stufen. Kein Dauerbrummen in der Stille. |
| Typische Fehler | Overlay nicht geladen · Lautsprecher an GND statt an beide Ausgänge · Trimmer am Anschlag (verzerrt) |
| Fehlersuche | `aplay -l` muss „Headphones“ listen; sonst `dmesg \| grep -i bcm2835` und `cat /proc/cmdline \| grep enable_headphones`. `pinctrl get 19` muss `a5` zeigen. Kein Regler → `amixer -c Headphones scontrols`, Namen in `/etc/zockziegel/config.json` eintragen. Leise trotz 100 % → Trimmer. Rauschen stark → Massepunkt des Filters direkt an A−/GND des Verstärkers. |

## Schritt 5 · microSD-Zugriff und Spielemenü testen

| | |
|---|---|
| Aufbau | Gerät aus. Karte in den PC, einen Spielordner nach `bootfs/zockziegel-spiele/` kopieren (zum Üben: Kopie von `ziegelbrecher` als `probe`). Karte zurück, einschalten. |
| Erwartetes Ergebnis | Das Menü startet von selbst im Vollbild und zeigt fünf Einträge; `import-protokoll.txt` enthält „INSTALLIERT probe“. Auswahl mit ▲▼, Start mit A, Rückkehr mit MENU. |
| Typische Fehler | Ordnername mit Großbuchstaben oder Leerzeichen (wird umgewandelt) · `index.html` fehlt |
| Fehlersuche | Menü leer → `curl -s localhost:8080/api/games`. Menü startet nicht → `~/.cache/zockziegel-kiosk.log`; Rettungsmodus (Kapitel 4.7). |

## Schritt 6 · Einfaches HTML5-/JavaScript-Spiel offline ausführen

| | |
|---|---|
| Aufbau | WLAN abschalten: `sudo nmcli radio wifi off`, neu starten. |
| Erwartetes Ergebnis | „Ziegelbrecher“ startet in unter 5 s, läuft ruckelfrei, Ton bei jedem Treffer, Schläger folgt dem Steuerkreuz ohne spürbare Verzögerung. Bestwert bleibt nach Aus- und Einschalten erhalten. |
| Typische Fehler | Spiel lädt Dateien aus dem Internet (bei fremden Spielen) |
| Fehlersuche | Bestwert weg → Gerät wurde ohne Herunterfahren abgeschaltet. Ruckeln → `top` per SSH: Auslastung, freier Speicher (`free -m`); auf cog umstellen (Kapitel 4.8). |

## Schritt 7 · 3D-Testszene: Leistung und Stabilität

**Dieser Schritt entscheidet über Variante A.** Er lässt sich schon mit Bestellstufe 1 am HDMI-Monitor durchführen. Damit die Messung vergleichbar ist, die Auflösung auf 640 × 480 begrenzen: an die Zeile in `/boot/firmware/cmdline.txt` ` video=HDMI-A-1:640x480M@60` anhängen (später wieder entfernen).

| | |
|---|---|
| Aufbau | Programm **„3D-Leistungstest“**, Stufe 2, Taste A startet 60 s Messung. Danach „Ziegelflug“ 10 Minuten spielen; per SSH `vcgencmd measure_temp` und `vcgencmd get_throttled` beobachten. |
| Erwartetes Ergebnis (Ziel) | Zeile „Hardware-Beschleunigung aktiv“, Treibername enthält „VC4“/„V3D“. **Mittel ≥ 30 Bilder/s, schlechtestes 1 % ≥ 20 Bilder/s** → „Ziel erreicht“. Temperatur unter 80 °C, `get_throttled` = `0x0`. Ziegelflug zeigt mit Taste Y rund 4 500 Dreiecke und 30 Bilder/s oder mehr. |
| Typische Fehler | Software-Rendering (roter Hinweis) · Speicher knapp · Unterspannung bei schwachem Netzteil |
| Fehlersuche | **„Software-Rendering“:** in `kiosk.conf` `ZZ_BROWSER_FLAGS_EXTRA="--ignore-gpu-blocklist"` setzen; das Protokoll `~/.cache/zockziegel-kiosk.log` nach Grafikfehlern durchsuchen. **Unter 30 Bilder/s:** Stufe 1 und Stufe 4 messen (zeigt, ob Dreiecke oder Zeichenaufrufe bremsen), cog testen, 64-Bit-System testen. **Flackern:** anderen Compositor wählen. **Über 80 °C:** Kühlkörper. |
| Ergebnis festhalten | Die Messwerte bitte notieren (stehen auch nach einem Neustart im Test) – damit wird aus der Schätzung ein Messwert. |

Wird das Ziel auch mit den Stellschrauben deutlich verfehlt: **vor dem Gehäusedruck anhalten** und Variante B erwägen.

## Schritt 8 · Akkubetrieb, Laden, geordnetes Ausschalten

| | |
|---|---|
| Aufbau | Schalter auf AUS. Polung des Akkusteckers messen. Akku an die Ladeplatine, Ausgang 5 V/GND an den Pi (Leitungen 2–5, 8). Erst **ohne** Pi: Ausgangsspannung messen. |
| Erwartetes Ergebnis | Ohne Last 5,1–5,3 V am Ausgang, bei Schalter AUS 0 V. Mit Pi: Start aus dem Akku. USB-Ladekabel an: orange Leuchtdiode, Gerät läuft ohne Neustart weiter; Kabel ab: läuft weiter. Menü → *Ausschalten*: nach etwa 15 s wird der Bildschirm dunkel; dann Schalter auf AUS. Voller Akku: grüne Leuchtdiode. |
| Messung | Laufzeit mit „Ziegelflug“ in Dauerschleife; erwartet rund 2 h [S]. Mit Multimeter in der Akkuleitung: etwa 0,9 A typisch [S]. |
| Typische Fehler | Akku verpolt (Platine sofort defekt) · EN und LBO vertauscht · dünne 5-V-Leitung → Unterspannung |
| Fehlersuche | **Neustart beim An-/Abstecken des Ladekabels:** Lötstellen 2/3 prüfen, Netzteil mit 2 A verwenden. **„AKKU/SPANNUNG!“ im Menü:** Leitungen kürzen/verstärken, Lautstärke senken. **Fährt sofort wieder herunter:** Spannungsteiler an GPIO 26 prüfen (2,0–3,1 V am Pin?), sonst Zeile `dtoverlay=gpio-shutdown…` auskommentieren. **Bildschirm bleibt nach dem Herunterfahren hell:** 20 s warten und trotzdem abschalten; `gpio-poweroff`-Zeile prüfen. |

## Schritt 9 · Kritische Gehäuse- und Tastenpassungen mit Testdrucken prüfen

Die drei Teststücke nach [Kapitel 5.5](05_gehaeuse_druck.md#55-teststücke--vor-den-schalen-drucken) drucken und prüfen; die dort aufgeführten Maße an den eigenen Bauteilen nachmessen. Erst wenn Taste, Einsätze, Stecker und Falz passen, die Schalen drucken.

| Erwartetes Ergebnis | Typische Fehler | Abhilfe |
|---|---|---|
| Einsatz sitzt bündig und fest; Schraube dreht leicht | Bohrung zu eng, Einsatz schief | Lötkolben senkrecht, wenig Druck; `insert_d` + 0,2 mm |
| Taste klickt, klemmt nicht, klappert kaum | „Elefantenfuß“ der ersten Schicht verengt Öffnungen | Kanten entgraten; Elefantenfuß-Kompensation im Slicer; `tol` erhöhen |
| Falz-Hälften lassen sich fügen und trennen | zu stramm | `lip_gap` 0,3 mm |

## Schritt 10 · Gehäuse drucken, montieren, Dauertest

### Montagefolge

0. Wer graue Fugen möchte: **Fugen ausmalen**, solange die Schalen leer sind (Kapitel 5.2), und trocknen lassen.
1. **Gewindeeinsätze** (12 Stück) in die Frontschale einschmelzen (entfällt bei der Variante ohne Einsätze): vier Dome der Hauptplatine, zwei Seitendome, zwei obere Dome, vier Eckdome.
2. Frontschale mit der Sichtseite nach unten auf ein weiches Tuch legen. **Tasten einlegen:** Steuerkreuz (vorher Schraube M2 × 6 etwa 2,5 mm tief in seine Unterseite drehen), vier Aktionstasten, START/SELECT, MENU.
3. **Lautsprecher** in den Ring legen (Litzen nach oben, durch die Lücke im Ring). Auf der Hauptplatine klebt an der markierten Stelle Schaumklebeband (Kapitel 9.4, Schritt 10).
4. **Hauptplatine** auflegen (Taster treffen die Tastenkragen, der Lappen liegt hinter dem Lautsprecher). Pico und Verstärker sitzen schon darauf; an ihr hängen die acht Litzen aus Kapitel 9.2, je 12–15 cm lang, und die zwei Lautsprecherlitzen. Noch nicht verschrauben.
5. Vier **Distanzhülsen** auf die Bohrungen, **unteren Träger** darauf, mit vier Senkschrauben M2 × 14 und zwei M2 × 6 (Seitendome) verschrauben. Jede Taste probedrücken: klarer Klick. Steuerkreuz: Kippschraube so einstellen, dass ein Druck auf die Mitte nichts auslöst.
6. **Display** einlegen (Schutzfolie ab; Buchsenleiste zeigt zur Tastenplatine). **Oberen Träger** auflegen, mit zwei M2,5 × 5 an den Display-Muttern und zwei M2 × 6 an den oberen Domen befestigen.
7. **Ladeplatine** (Micro-USB zur linken Wand, Bauteile nach hinten) auf den oberen Träger schrauben.
8. **Pi** auf die Buchsenleiste stecken (**ohne** Speicherkarte).
9. **Verdrahten** nach Kapitel 9.2 (acht Litzen) und Kapitel 3.3 (Stromversorgung Nr. 2, 3, 8). Litzen links am Pi vorbei nach oben führen, nicht über den Akku.
10. **Akku** mit Schaumklebeband in die Wanne, Kabel durch die seitliche Aussparung; Stecker **zuletzt** und bei Schalter AUS einstecken.
11. Offen testen (Schritte 3, 4, 8 wiederholen).
12. **Rückschale** aufsetzen (Zunge in den Falz, kein Kabel einklemmen), vier Schrauben M2 × 10 durch die tiefen Bohrungen eindrehen – handfest. **Speicherkarte** durch den Schlitz einstecken.

Zum Öffnen: erst die Speicherkarte herausziehen (sie ragt durch die Wand der Rückschale), dann die vier Schrauben lösen.

### Dauertest

| | |
|---|---|
| Durchführung | Akku voll laden. 60 Minuten „Ziegelflug“, danach 30 Minuten „Ziegelbrecher“, zwischendurch zehnmal ins Menü und zurück. Am Ende ordentlich ausschalten, wieder einschalten. |
| Erwartetes Ergebnis | Kein Absturz, kein Neustart, kein „HEISS“ und kein „AKKU/SPANNUNG!“ im Menü; Gehäuse handwarm; Spielstände erhalten; alle Tasten reagieren am Ende wie am Anfang; Schrauben fest. |
| Typische Fehler | Wärmestau · eingeklemmte Litze drückt auf einen Taster · Akkustecker löst sich |
| Fehlersuche | „HEISS“ → Kühlkörper, zusätzliche Schlitze (CAD), Leistung begrenzen. Taste hängt nach dem Schließen → Litzen neu verlegen. Neustarts → Versorgungsleitungen, Lötstellen 2/3. |
