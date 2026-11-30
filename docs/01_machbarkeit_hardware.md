# 1 · Machbarkeit und Hardwareempfehlung

Stand: 30.11.2026. Kennzeichnung in allen Dokumenten:

| Kürzel | Bedeutung |
|---|---|
| **[F]** | Fakt aus Herstellerdokumentation, Datenblatt oder Quelltext (Quelle verlinkt) |
| **[M]** | von Dritten gemessen und veröffentlicht (Quelle verlinkt) |
| **[A]** | Annahme, die ich getroffen habe |
| **[S]** | Schätzung |
| **[O]** | offener Punkt, vor Bestellung/Anschluss/Druck zu klären |

Nichts in diesem Projekt wurde bisher auf echter Hardware gebaut oder gemessen. Was ich tatsächlich ausgeführt habe (Software-Tests am PC, Geometrieprüfung der STL-Dateien), steht in [07_pruefstatus.md](07_pruefstatus.md).

## 1.1 Kurzfassung

- **Machbar: ja, mit klaren Grenzen.** Ein Game-Boy-großes Gerät, das HTML5-/JavaScript-Spiele selbst ausführt und anzeigt, braucht einen echten Browser mit Grafiktreiber – also einen kleinen Linux-Rechner, keinen Mikrocontroller.
- **Günstigste realistische Plattform: Raspberry Pi Zero 2 W.** 2D-Spiele sind unkritisch. Bei 3D gilt: nur **WebGL 1**, einfache Szenen. Ob das unten definierte 3D-Ziel erreicht wird, ist **geschätzt, nicht gemessen** – das klärt Testschritt 7, *bevor* du das Gehäuse druckst.
- **Wichtigstes Risiko:** Chromium rät offiziell von weniger als 1 GB RAM ab; der Zero 2 W hat 512 MB. Es gibt einen dokumentierten Schalter, der den Start trotzdem erlaubt, und einen schlankeren Ersatzbrowser (WPE WebKit „cog“).
- **Mehr Reserve: Raspberry Pi 4 Model B (1 oder 2 GB).** WebGL 2, offiziell für den Browser-Kioskbetrieb geeignet, aber größer, stromhungriger und teurer; er braucht ein anderes Gehäuse und eine andere Stromversorgung als hier konstruiert.

## 1.2 Was bedeutet „HTML/Java“?

**Von dir bestätigt: HTML5 + JavaScript + WebGL.** Darauf sind Hardware, Software und Tests ausgelegt. Die Tabelle zeigt, was sich bei Java ändern würde.

| Gemeint sein könnte | Was das für den ZOCKZIEGEL heißt |
|---|---|
| **HTML5 + JavaScript (+ WebGL)** | Läuft im Browser auf dem Gerät. Das ist der hier geplante Weg. |
| **Echte Java-Programme** (Java SE, `.jar` für den PC) | Kein Browser, sondern eine Java-Laufzeit (OpenJDK). Das Spielemenü müsste native Programme starten können. Java-Spiele mit 3D (LWJGL) setzen meist OpenGL 3 oder neuer voraus; der Zero 2 W bietet OpenGL 2.1 [F]. 512 MB RAM sind für Java knapp. Realistisch erst mit einem Pi 4/5. |
| **Java-ME-Handyspiele** (`.jar`/`.jad`, 2000er-Jahre) | Braucht einen Emulator (z. B. FreeJ2ME). Technisch leichter als Browser-3D, aber: eigener Programmstart aus dem Menü, Handytastatur (Ziffern, Softkeys) auf 11 Tasten abbilden, typische Auflösung 240×320 im Hochformat. Display und Tasten des Entwurfs würden reichen, die Software wäre eine andere. |

Sollte später doch Java dazukommen, ändert sich vor allem die Software (Kapitel 4), bei „echtem“ Java auch die Plattform.

## 1.3 Webseiten ausliefern ist nicht dasselbe wie Spiele ausführen

| | liefert Webseiten aus | führt Browser-Spiele selbst aus und zeigt sie an |
|---|---|---|
| Was dafür nötig ist | Netzwerk + kleiner Webserver | Browser-Engine mit DOM, JavaScript-JIT, WebGL und Grafiktreiber, dazu Betriebssystem mit Speicherverwaltung |
| ESP32-S3 | ja (HTTP-Server) | **nein** – kein Browser mit DOM + WebGL verfügbar [F] |
| Raspberry Pi Zero 2 W | ja | ja (Chromium oder WPE WebKit, WebGL 1) |
| Raspberry Pi 4/5 | ja | ja (WebGL 2) |

Ein ESP32-S3 könnte Spiele nur an ein *anderes* Gerät (Handy) schicken. Das erfüllt die Anforderung „auf dem ZOCKZIEGEL selbst“ nicht.

## 1.4 Plattformvergleich

| | ESP32-S3 | **Raspberry Pi Zero 2 W** | Raspberry Pi 4 Model B |
|---|---|---|---|
| Prozessor | 2 Kerne Xtensa LX7, 240 MHz [F][^esp] | 4 Kerne Cortex-A53, 1 GHz [F][^rp3a0] | 4 Kerne Cortex-A72, 1,8 GHz [F][^pi4] |
| RAM | 512 KB + bis 16 MB PSRAM [F] | 512 MB [F] | 1 / 2 / 4 / 8 GB |
| Grafik | keine GPU [F] | VideoCore IV, OpenGL ES 2.0 [F][^vc4] | VideoCore VI, OpenGL ES 3.1 [F][^v3d] |
| WebGL | – | **nur WebGL 1**; keine Instanzierung, keine Float-Texturen, Texturen max. 2048 px [F][^vc4feat] | WebGL 1 und 2 |
| Betriebssystem | keins / FreeRTOS | Raspberry Pi OS (Debian 13 „Trixie“), Version vom 30.11.2026, Kernel 6.18 [F][^relnotes] | dasselbe |
| Browser | keiner; nur HTML/CSS-Teilmengen ohne JavaScript [F][^lws] | Chromium 156 (Paket `chromium`) oder cog 0.18 / WPE WebKit 2.48 [F][^pkgs] | dasselbe |
| Offizielle Eignung für Browser-Kiosk | – | **nein**: Anleitung verlangt „mindestens 1 GB RAM“ [F][^kiosk]; Start nur mit `--no-memcheck` [F][^launcher] | ja (ab 1 GB) |
| Leistungsaufnahme | < 0,5 W | Leerlauf 0,6 W, 4 Kerne Volllast etwa 2,3 W [M][^geerling][^pidramble] | Leerlauf 2,7 W, Volllast 6,4 W [M][^pidramble] |
| Wärme | unkritisch | 63 °C unter Dauerlast bei 26 °C, offen, ohne Drosselung [M][^cnx]; Drosselung ab 80 °C [F][^thermal] | braucht Kühlkörper im Gehäuse |
| Größe | 18 × 24 mm | 65 × 30 mm [F] | 85 × 56 mm |
| Preis Board (DE) | etwa 6–12 € [S] | 18,90 € ohne / 20,90 € mit Stiftleiste (Berrybase) [F][^bb] | 39,90 € (1 GB) / 71,90 € (2 GB) (Berrybase) [F] |
| Display über Stiftleiste (DPI) | Mikrocontroller-Displays | ja [F][^dpi] | ja |
| Urteil | **ungeeignet** für die Kernanforderung | **günstigste realistische Wahl** | **Alternative mit Reserve** |

Weitere geprüfte Kandidaten: Raspberry Pi 3 A+ (26,90 €) hat dieselbe Grafik und ebenfalls 512 MB – kein Gewinn. Radxa Zero 3W und Orange Pi Zero 2W hätten dank Mali-Grafik WebGL 2 im Pi-Zero-Format, aber Display-Anbindung über die Stiftleiste und Browser-Reife sind nicht dokumentiert [O]; für ein Erstprojekt rate ich davon ab.

Verfügbarkeit [F, Stand 30.11.2026]: Der Zero 2 W war bei Berrybase, Reichelt und Bastelgarage nicht lieferbar, bei Welectron „im Zulauf“. Rechne mit Wartezeit oder kaufe dort, wo er gerade vorrätig ist.

## 1.5 Grenzen bei 2D und 3D auf dem Zero 2 W

| Bereich | Einschätzung | Art |
|---|---|---|
| 2D mit Canvas, DOM, kleinen Sprites (Phaser 3, PixiJS mit WebGL 1, eigene Spiele) | flüssig spielbar bei 640×480 | [S] |
| Spiele-Bibliotheken | three.js bis **r162** (ab r163 kein WebGL 1 mehr) [F][^three]; Phaser 3 ja, **Phaser 4 nein** (braucht Instanzierung) [F]; PixiJS 8 mit `preferWebGLVersion: 1` [F]; Babylon.js fällt auf WebGL 1 zurück [F]; PlayCanvas nur Engine v1 [F]; **Godot-4- und aktuelle Unity-Web-Exporte laufen nicht** (WebGL 2 nötig) [F] | [F] |
| Arbeitsspeicher | ein Spiel gleichzeitig; große Spiele (viele Texturen, > 150 MB Arbeitsspeicher) können den Browser zum Absturz bringen | [S] |
| Native 3D-Leistung der Grafik | glmark2-es2 auf dem Pi 3 (gleiche Grafik): 121–203 Punkte bei 1920×1080 [M][^glmark] – der ZOCKZIEGEL rechnet nur 640×480 (ein Siebtel der Bildpunkte) | [M] |
| 3D im Browser | keine veröffentlichte Messung für WebGL/three.js auf dem Zero 2 W gefunden | [O] |

### Überprüfbares Ziel für „einfache 3D-Spiele“

| Größe | Festlegung |
|---|---|
| Referenzszene | `3D-Leistungstest`, Stufe 2 (liegt bei): 4 992 Dreiecke in 26 Zeichenaufrufen |
| Referenzspiel | `Ziegelflug` (liegt bei): three.js r162, rund 4 500 Dreiecke, 11 Zeichenaufrufe |
| Auflösung | 640 × 480, volle Displayauflösung, kein Antialiasing |
| Grafikaufwand | ein gerichtetes Licht + Umgebungslicht, Beleuchtung pro Eckpunkt, keine Texturen, keine Schatten, keine Nachbearbeitung |
| **Ziel** | im Mittel **≥ 30 Bilder/s**, schlechtestes 1 % **≥ 20 Bilder/s**, 60 Sekunden Messung, danach 10 Minuten ohne Drosselung (< 80 °C) |
| Erwartung | 20–45 Bilder/s im Browser **[S] – geschätzt, große Unsicherheit** |

Beide Programme zeigen Bildrate, Dreiecke und den verwendeten Grafiktreiber an und melden, falls nur Software-Rendering aktiv ist.

Wird das Ziel verfehlt, sind die kleinsten sinnvollen Änderungen in dieser Reihenfolge:

1. Browser wechseln (cog statt Chromium, siehe Kapitel 5) – kostet nichts.
2. 3D-Spiele intern mit 320 × 240 rechnen und hochskalieren – nur Software.
3. Plattform wechseln (Variante B) – neues Gehäuse nötig.

## 1.6 Empfehlung

### Variante A – günstigste realistisch geeignete Lösung (hierfür sind Gehäuse, Verdrahtung und Software ausgearbeitet)

| Baugruppe | Wahl | Begründung |
|---|---|---|
| Rechner | **Raspberry Pi Zero 2 WH** (mit Stiftleiste) | billigster Rechner mit Browser + WebGL; wird ohne Löten aufs Display gesteckt |
| Display | **Waveshare 3.5inch DPI LCD, 640×480 IPS** (SKU 19173) | Querformat 4:3 passt zu HTML5-Spielen; 60 Hz direkt vom Grafikchip, kein Zusatzprozessor; 130 mA [F]; günstigstes geprüftes Display; Maßzeichnung und 3D-Modell vorhanden |
| Tasten | 11 Taster an einem **Raspberry Pi Pico** als USB-Tastatur | das Display belegt fast alle Pins des Pi (nur GPIO 19 und 26 bleiben frei [F][^ws35]); eine USB-Tastatur braucht keine Treiber und lässt sich an jedem PC testen |
| Ton | PWM-Ton an **GPIO 19** → Filter → **Adafruit PAM8302A** → Lautsprecher 28 mm | einziger freier Tonweg; Lautstärke per Software, Höchstpegel am Trimmer |
| Strom | **Adafruit PowerBoost 1000C** + LiPo 2500 mAh + Schiebeschalter | einziges geprüftes Modul, das Laden, Lastumschaltung, 5 V/1 A und Schaltpin dokumentiert vereint [F][^pb] |

Zwei Dinge sind die Folge des Displays und sollten dir bewusst sein:

- **Dicke 33 mm.** Das Display hat eine 14 mm hohe Buchsenleiste [F]; der Pi sitzt entsprechend weit hinten. Das Gerät wird 83 × 157 × 33 mm – etwa so groß wie der erste Game Boy (90 × 148 × 32 mm). Zum Namen „Ziegel“ passt das, „kompakt“ ist es nur bedingt.
- **Ton und Tasten gehen Umwege** (PWM-Ton auf einem Pin, Pico als Tastatur). Das sind dokumentierte Einzelbausteine, aber die Kombination ist ungetestet.

Flachere Alternative innerhalb von Variante A [O]: Waveshare 2.8inch DPI LCD (480×640, 36,90 €). Der Pi sitzt direkt dahinter, das Gerät würde rund 24 mm dick. Nachteile: Hochformat (Querformat-Spiele erscheinen nur etwa 43 × 32 mm groß), und Waveshare beschreibt beim Zero 2 W einen Farbfehler mit Ersatztreiber. Dafür müsste ich das Gehäuse neu konstruieren.

### Variante B – mehr Leistungsreserve (nur als Konzept, nicht auskonstruiert)

| | |
|---|---|
| Rechner | Raspberry Pi 4 Model B, 1 GB (39,90 €) oder 2 GB (71,90 €) |
| Gewinn | WebGL 2 (damit auch Godot-4-Exporte), 2–3-fache Rechenleistung pro Kern, offiziell für Chromium-Kiosk geeignet |
| Preis dafür | Platine 85 × 56 mm, 2,7–6,4 W [M] → Akku und Wandler mit 5 V/3 A nötig (der PowerBoost 1000C reicht nicht), Kühlkörper, Gehäuse etwa 95 × 170 × 38 mm [S] |
| Mehrkosten | etwa 50–90 € gegenüber Variante A [S] |
| Status | Display- und Stromkonzept müssten neu geprüft werden [O] |

## 1.7 Quellen

[^esp]: Espressif, ESP32-S3 Datasheet v2.2 – <https://documentation.espressif.com/esp32-s3_datasheet_en.pdf>
[^lws]: Espressif, HTML/CSS-Renderer ohne JavaScript – <https://www.espressif.com/en/news/HTML_CSS_renderer>
[^rp3a0]: Raspberry Pi, RP3A0 – <https://github.com/raspberrypi/documentation/blob/master/documentation/asciidoc/computers/processors/rp3a0.adoc>; Produktseite <https://www.raspberrypi.com/products/raspberry-pi-zero-2-w/>
[^pi4]: <https://www.raspberrypi.com/products/raspberry-pi-4-model-b/>
[^vc4]: Mesa, VC4-Treiber („nearly conformant GLES2 driver“) – <https://docs.mesa3d.org/drivers/vc4.html>
[^vc4feat]: Mesa features.txt und vc4_screen.c – <https://gitlab.freedesktop.org/mesa/mesa/-/raw/main/docs/features.txt>, <https://gitlab.freedesktop.org/mesa/mesa/-/raw/main/src/gallium/drivers/vc4/vc4_screen.c>
[^v3d]: Mesa, V3D-Treiber – <https://docs.mesa3d.org/drivers/v3d.html>
[^relnotes]: Raspberry Pi OS, Versionshinweise – <https://downloads.raspberrypi.com/raspios_arm64/release_notes.txt>
[^pkgs]: Paketlisten – <https://archive.raspberrypi.com/debian/dists/trixie/main/binary-arm64/Packages.gz>, <https://qa.debian.org/madison.php?package=cog,wpewebkit>
[^kiosk]: Raspberry Pi, Kiosk-Anleitung – <https://www.raspberrypi.com/tutorials/how-to-use-a-raspberry-pi-in-kiosk-mode/>
[^launcher]: Startskript `/usr/bin/chromium` im Paket `chromium` 1:156.0.8078.114-1~deb13u1+rpt1 (Dialog bei ≤ 524 288 kB RAM, Schalter `--no-memcheck`); aus dem entpackten Paket gelesen
[^geerling]: Jeff Geerling – <https://www.jeffgeerling.com/blog/2021/disabling-cores-reduce-pi-zero-2-ws-power-consumption-half/>
[^pidramble]: Pi Dramble, Power Consumption – <https://www.pidramble.com/wiki/benchmarks/power-consumption>
[^cnx]: CNX Software – <https://www.cnx-software.com/2021/10/29/raspberry-pi-zero-2-w-mini-review-benchmarks-and-thermal-performance/>
[^thermal]: Raspberry Pi, frequency-management – <https://github.com/raspberrypi/documentation/blob/master/documentation/asciidoc/computers/raspberry-pi/frequency-management.adoc>
[^bb]: <https://www.berrybase.de/raspberry-pi-zero-2-w>, <https://www.berrybase.de/raspberry-pi-zero-2-wh> (abgerufen 30.11.2026)
[^dpi]: Raspberry Pi, Parallel Display Interface – <https://github.com/raspberrypi/documentation/blob/master/documentation/asciidoc/computers/raspberry-pi/display-parallel-interface.adoc>
[^three]: three.js Migration Guide – <https://github.com/mrdoob/three.js/wiki/Migration-Guide>; Phaser 4 <https://github.com/phaserjs/phaser/blob/HEAD/src/renderer/webgl/WebGLRenderer.js>; PixiJS <https://github.com/pixijs/pixijs/blob/dev/src/rendering/renderers/gl/context/GlContextSystem.ts>; Babylon.js <https://doc.babylonjs.com/setup/support/webGL2>; PlayCanvas <https://blog.playcanvas.com/playcanvas-engine-hits-2-0-0>; Godot <https://docs.godotengine.org/en/stable/tutorials/export/exporting_for_web.html>
[^glmark]: <https://oopsmonk.github.io/posts/2017-06-05-raspberrypi3-glmark2-using-weston-with-drm-backend/>
[^ws35]: Waveshare-Wiki 3.5inch DPI LCD – <https://www.waveshare.com/wiki/3.5inch_DPI_LCD>
[^pb]: Adafruit PowerBoost 1000C – <https://learn.adafruit.com/adafruit-powerboost-1000c-load-share-usb-charge-boost>
