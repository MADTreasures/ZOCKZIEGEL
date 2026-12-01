# 10 · Orange Pi Zero 3W (1 GB) als Rechner – Einschätzung und erster Plan

Kennzeichnung: **[F]** dokumentiert (Quelle am Ende), **[A]** Annahme, **[S]** Schätzung, **[O]** offen.

> **Stand: Einschätzung aus Presseberichten und Erfahrungsberichten Dritter, 1.12.2026.** Die Herstellerseite war beim Abruf nicht erreichbar; Handbuch, Schaltplan und Maßzeichnung des Boards habe ich **nicht** gelesen. Ich habe das Board nicht in der Hand gehabt und nichts darauf ausgeführt. Dieses Kapitel ist deshalb ein **Plan unter Annahmen**, kein Bauplan. Gehäuse, Stromversorgung und Installationsskript in den Kapiteln 1–7 gelten weiter für den Raspberry Pi Zero 2 W.

## 10.1 Kurz gesagt

Du möchtest statt des Raspberry Pi Zero 2 W den **Orange Pi Zero 3W mit 1 GB** verwenden. Das geht grundsätzlich, und der Rechner ist viel stärker. Es ist aber **kein Austausch eins zu eins**:

| Was | Folge |
|---|---|
| **Display** | Das geplante Waveshare-Display (DPI) funktioniert **nur** am Raspberry Pi. Es braucht ein anderes Display – am ehesten eines mit HDMI. |
| **Strom** | Der Orange Pi braucht unter Last etwa dreimal so viel wie der Pi Zero. Die geplante Ladeplatine (1 A) reicht nicht; die Akkulaufzeit sinkt. |
| **Wärme** | Ohne Lüfter erreicht er unter Volllast 90 °C und drosselt [F]. Ein geschlossenes Kunststoffgehäuse braucht Kühlkörper und Luftschlitze, eventuell einen Lüfter. |
| **Software** | Das größte Fragezeichen: Ob der Browser unter Linux die Grafikeinheit nutzt, ist nur durch einen einzelnen Erfahrungsbericht belegt. Das muss **zuerst** getestet werden (10.5). |
| **Tastenplatine (Kapitel 9)** | bleibt verwendbar – Taster, Pico, Schalter und USB sind vom Rechner unabhängig. |
| **Gehäuse** | untere Hälfte (Tasten, Lautsprecher) bleibt; obere Hälfte muss ich für Display und Board neu auslegen. |

## 10.2 Das Board – was belegt ist

| Merkmal | Orange Pi Zero 3W | zum Vergleich: Pi Zero 2 W |
|---|---|---|
| Prozessor | Allwinner A733: 2 × Cortex-A76 (bis 2,0 GHz) + 6 × Cortex-A55 (bis 1,79 GHz) [F] | 4 × Cortex-A53, 1,0 GHz |
| Grafik | Imagination PowerVR BXM-4-64 MC1; laut Datenblattangaben OpenGL ES 3.2, Vulkan 1.3 [F] | VideoCore IV, OpenGL ES 2.0 |
| Arbeitsspeicher | 1 / 2 / 4 / 6 / 8 / 12 GB [F] – **1 GB genügt** für Menü und Browserspiele [S] (der Pi Zero hat 512 MB) | 512 MB |
| Bildausgänge | Mini-HDMI 2.0, USB-C mit DisplayPort, MIPI-DSI (4 Leitungspaare) [F] – **kein** paralleler RGB-Ausgang (DPI) belegt | DPI über die Stiftleiste |
| USB | 1 × USB-C (USB 3.1 OTG, mit DisplayPort), 1 × USB-C nur zur Stromversorgung (USB 2.0) [F] | Micro-USB OTG + Testpunkte |
| Stiftleiste | 40 Pins: GPIO, UART, I²C, SPI, PWM [F]; 5 V an Pin 2/4, 3,3 V an Pin 1/17, GND an 6, 9, 14, 20, 25, 30, 34, 39 [F, Drittquelle]. I²S/Ton an der Leiste: **[O]**. Ob die Leiste bestückt geliefert wird: **[O]** | 40 Pins |
| Funk | WLAN 6, Bluetooth 5.4 [F] | WLAN 4, Bluetooth 4.2 |
| Größe | 65 × 32 mm, 1,2 mm dick, 14 g [F] – **2 mm breiter** als der Pi Zero; Lochbild **[O]** | 65 × 30 mm |
| Versorgung | 5 V / 3 A über USB-C empfohlen [F] | 5 V / 2,5 A |
| Leistungsaufnahme | Leerlauf 2–2,5 W, unter Last bis etwa 6,6 W (ein Testbericht, Variante mit 4 GB) [F] | typisch 1,75 W, Spitze 2,3 W (Kapitel 3.6) |
| Temperatur | Leerlauf 55–60 °C; Volllast ohne Lüfter 90 °C mit Drosselung auf 400 MHz [F, derselbe Testbericht] | – |
| Preis | Listenpreis 25 US-$ für 1 GB [F]; dein Angebot: CHF 29.07 plus Versand | ca. 19–21 € |
| Betriebssysteme | vom Hersteller: Orange Pi OS, Ubuntu, Debian, Android 15 [F]. Kernel des Herstellers (6.6), keine Unterstützung im Standard-Linux-Kernel [F] | Raspberry Pi OS, gepflegt |

## 10.3 Was das für jeden Teil des ZOCKZIEGEL bedeutet

### Display

Das Waveshare 3.5inch DPI LCD belegt am Raspberry Pi fast die ganze Stiftleiste mit einem Bildsignal, das nur dessen Grafikchip erzeugt. Am Orange Pi bleibt es dunkel. Möglichkeiten:

| Weg | Bewertung |
|---|---|
| **HDMI-Display**, z. B. Waveshare „3.5inch HDMI LCD (E)“, 640 × 480, IPS [F] | am wenigsten Risiko: HDMI funktioniert mit jedem Betriebssystem. Laut Händlerangabe mit Tonausgang (3,5-mm-Buchse und 4-poliger Anschluss) [F, Händler] – das könnte zugleich die Tonfrage lösen. Nachteile: braucht ein kurzes Mini-HDMI-Kabel oder einen Winkeladapter im Gehäuse (Platz!) und eigene 5-V-Versorgung; Maße, Bauhöhe und Stromaufnahme habe ich **nicht** geprüft [O] |
| MIPI-DSI-Display | flach, ein Flachbandkabel – aber das Display muss zum Anschluss **und** zum Kernel des Herstellers passen. Welche Displays unterstützt werden, ist [O]. Ohne Handbuch nicht planbar |
| SPI-Display | langsam (wenige Bilder pro Sekunde bei 640 × 480), für Spiele ungeeignet |

### Stromversorgung und Laufzeit

Rechnung mit den Zahlen aus 10.2 **[S]**: Rechner 2–6,6 W, dazu Display (HDMI-Displays dieser Größe: Größenordnung 1 W [S]), Pico und Verstärker 0,2–1,5 W. Das sind **rund 3,5 W beim ruhigen Spielen und bis etwa 9 W in der Spitze**, also 0,7 bis 1,8 A bei 5 V.

- Der PowerBoost 1000C ist für 1 A ausgelegt (Kapitel 3.6) – **zu schwach**. Es braucht eine Lade-/Wandlerschaltung mit mindestens 2,5–3 A bei 5 V. Ein konkretes, geprüftes Bauteil habe ich dafür noch nicht ausgewählt [O].
- Akku 2500 mAh (9,25 Wh): bei 3,5–5 W und 80 % nutzbarer Energie etwa **1,5 bis 2 Stunden** [S] statt 2–4 Stunden.
- Der Akku muss den Strom liefern können: 9 W bei 3,3 V Akkuspannung und 85 % Wirkungsgrad sind 3,2 A. Der bisher gewählte Akku ist für 1,5 A Dauerstrom angegeben (Kapitel 2) – **zu wenig**; es braucht einen Akku mit höherer Strombelastbarkeit oder zwei Zellen parallel [O].

### Wärme

Ein Rechner, der offen auf dem Tisch ohne Lüfter 90 °C erreicht, wird in einem geschlossenen PLA-Gehäuse (PLA wird ab etwa 55–60 °C weich) zum Problem. Nötig sind mindestens ein Kühlkörper auf dem Prozessor, Luftschlitze oben und unten und PETG statt PLA für die Rückschale; wahrscheinlich ein kleiner Lüfter (das Board hat einen 2-poligen Lüfteranschluss [F]). Browserspiele lasten selten alle acht Kerne aus, deshalb könnte es auch ohne Lüfter reichen – das zeigt nur eine Messung [O].

### Software: Browser und 3D

Meine Software (Spielemenü, Server, Spiele) ist normales HTML5 und Python und läuft auf jedem Linux. Offen ist die **Grafikbeschleunigung im Browser**:

- Der Grafiktreiber ist ein geschlossenes Herstellerpaket. Ein Erfahrungsbericht für genau dieses Board (Debian 13, Kernel 6.6.98 des Herstellers) nennt: Vulkan und OpenGL ES laufen auf der Hardware; die übliche Desktop-Grafik (GLX) läuft nur in Software; Wayland-Oberflächen mit Beschleunigung gehen nicht, weil dem Treiber die Wayland-Anbindung fehlt [F, Einzelbericht]. Derselbe Bericht führt Chromium mit dem Schalter `--use-angle=vulkan` als „WebGL auf Hardware“ auf – ohne Messwerte [F, Einzelbericht, von mir nicht nachgeprüft].
- Folge für den ZOCKZIEGEL: Mein Kiosk-Start setzt auf Wayland (labwc/cage). Für den Orange Pi müsste er auf **X11** umgestellt und Chromium mit Vulkan gestartet werden. Das ist machbar, aber ungetestet; `install.sh` ist auf Raspberry Pi OS zugeschnitten (Display-, Ton- und Abschalt-Einstellungen) und muss für das Orange-Pi-System neu geschrieben werden.
- Fällt die Beschleunigung aus, rechnet der Prozessor die 3D-Grafik selbst. Die zwei schnellen Kerne schaffen bei 640 × 480 vermutlich einfache Szenen [S], aber mit hoher Wärme und kurzer Laufzeit.
- **Ausweg Android 15:** Dort ist die Grafikeinheit vollständig eingebunden; der Browser kann dann sehr wahrscheinlich WebGL 2 [A]. Dafür wäre das Menü als Android-Kiosk neu aufzusetzen (kein Python-Server) – ein eigenes Teilprojekt.
- „Eigenes Betriebssystem“: Realistisch ist ein **angepasstes Abbild** auf Basis des Hersteller-Systems, das direkt ins ZOCKZIEGEL-Menü startet – so wie es `install.sh` heute für den Raspberry Pi einrichtet. Ein von Grund auf eigenes System scheitert bei diesem Chip am geschlossenen Grafiktreiber und daran, dass er im Standard-Kernel nicht unterstützt wird [F].

### Tasten

Der Pico auf der Hauptplatine meldet sich als USB-Tastatur – das funktioniert unter Linux und Android ohne Treiber. Zu lösen ist nur der Anschluss: Der Orange Pi hat **keine** dokumentierten USB-Lötpunkte [O], sondern eine USB-C-Buchse. Geplant: ein USB-C-Stecker mit herausgeführten Kontakten (oder ein kurzer USB-C-OTG-Adapter), dessen Adern an die Augen 5V/D+/D−/GND der Platine gehen. Der Stecker muss sich als „Gerät am Host“ anmelden (zwei Widerstände 5,1 kΩ an den CC-Kontakten; OTG-Adapter haben sie eingebaut) [A]. Damit ist die einzige Daten-USB-Buchse belegt.

Alternative ohne Pico: Weil ein HDMI-Display die Stiftleiste frei lässt, könnten die Taster direkt an GPIOs hängen. Das braucht eine Tastendefinition im Kernel des Herstellers – ungeprüft, deshalb bleibe ich beim Pico.

### Ton

Der bisherige Weg (PWM-Ton aus GPIO 19) ist eine Besonderheit des Raspberry Pi. Am Orange Pi kommt Ton sicher über HDMI. Mit einem HDMI-Display mit Tonausgang geht dessen Signal an den Verstärker auf der Hauptplatine; R1/R2/C1 bekommen dann andere Werte (Eingang für Kopfhörerpegel statt PWM) [A]. Ob das Board einen analogen Ausgang oder I²S an der Stiftleiste hat, ist [O].

### Hauptplatine (Kapitel 9)

| Teil der Platine | mit Orange Pi |
|---|---|
| Taster, Pico, Schiebeschalter, Befestigung | unverändert |
| Augen 5V / D+ / D− / GND | an den USB-C-Stecker statt an Testpunkte |
| Auge AUD, R1, R2, C1 | Werte neu festlegen, sobald die Tonquelle feststeht |
| Augen LBO / BAT / EN, R3, R4, C2 | hängen von der neuen Lade-/Wandlerschaltung ab; bleiben notfalls unbestückt |

**Empfehlung:** Die Platine erst bestellen, wenn Display und Stromversorgung für den Orange Pi feststehen. Dann kann Rev B gleich dazu passen.

### Gehäuse

Bleibt: Format, Ziegeloptik, Tasten, Lautsprecher, untere Hälfte. Neu auszulegen: Displayaufnahme (andere Platine, andere Bauhöhe, HDMI-Stecker), Halterung des Boards (32 mm breit, Lochbild [O]), Öffnungen für USB-C (Laden) und microSD an neuer Stelle, Luftschlitze, eventuell Lüfter, größere Akkuwanne. Ob 33 mm Dicke reichen, hängt vom HDMI-Display und vom Stecker ab [O].

## 10.4 Kosten – grobe Einordnung

**[S], keine geprüften Preise außer den genannten:** Board 1 GB CHF 29 (dein Angebot, ohne Versand) · HDMI-Display 3,5″ in der Größenordnung des bisherigen Displays (35–45 €) · stärkere Lade-/Wandlerschaltung und Akku ähnlich wie bisher oder etwas mehr · Kühlkörper/Lüfter wenige Franken · Rest wie Sparliste. Das Gerät wird damit **nicht billiger** als der Raspberry-Pi-Aufbau (rund 125 €), eher gleich teuer oder etwas teurer – dafür deutlich schneller.

## 10.5 Vorschlag: erst testen, dann umbauen

Die Reihenfolge schützt dich davor, Display, Akku und Platinen für einen Aufbau zu kaufen, auf dem der Browser dann ruckelt.

| Schritt | Was | Ergebnis, das zählt |
|---|---|---|
| 1 | **Nur** das Board (1 GB), eine microSD-Karte, ein Mini-HDMI-Kabel und ein USB-C-Netzteil 5 V / 3 A besorgen; dazu ein USB-C-OTG-Adapter für Tastatur/Maus. | – |
| 2 | Aktuelles Debian- oder Ubuntu-Abbild des Herstellers aufspielen, am Monitor starten. | Board läuft, WLAN geht |
| 3 | Meinen Ordner `software/` kopieren, Server starten (`python3 software/zockziegel/server.py`, Einzelheiten in Kapitel 4.9) und im Browser `http://localhost:8080` öffnen. | Menü und „Ziegelbrecher“ laufen |
| 4 | Chromium einmal normal und einmal mit `--use-angle=vulkan` starten, jeweils `chrome://gpu` ansehen und das Programm **„3D-Leistungstest“** auf Stufe 2 laufen lassen. | **Entscheidend:** Steht bei WebGL „Hardware accelerated“? Wie viele Bilder pro Sekunde zeigt der Test? Ziel wie in Kapitel 1: mindestens 30 |
| 5 | Dabei Temperatur beobachten (`cat /sys/class/thermal/thermal_zone0/temp`). | bleibt sie ohne Lüfter unter etwa 75 °C? |
| 6 | Mir die Ergebnisse schicken (Foto von `chrome://gpu` genügt). | Danach lege ich Display, Stromversorgung, Gehäuse und – falls nötig – Rev B der Platine fest |

Schlägt Schritt 4 unter Linux fehl, wiederholen wir ihn mit dem Android-Abbild.

## 10.6 Was ich von dir brauche

1. **Display:** Einverstanden mit einem 3,5″-HDMI-Display (640 × 480), auch wenn das Gerät dadurch voraussichtlich etwas dicker wird?
2. **Lüfter:** Wäre ein kleiner, hörbarer Lüfter in Ordnung, falls die Messung ihn nötig macht?
3. **Laufzeit:** Reichen dir etwa 1,5–2 Stunden pro Akkuladung, oder soll ein größerer Akku (dickeres Gehäuse) eingeplant werden?

## 10.7 Offene Punkte zum Orange Pi

| Nr. | Punkt |
|---|---|
| Q1 | Handbuch, Schaltplan, Maßzeichnung und Lochbild des Boards lesen (Herstellerseite war nicht erreichbar) |
| Q2 | Grafikbeschleunigung im Browser unter dem Hersteller-Linux – Test 10.5 |
| Q3 | Leistungsaufnahme und Temperatur der 1-GB-Variante beim Spielen messen |
| Q4 | Stiftleiste: bestückt? Darf das Board über die 5-V-Pins versorgt werden? I²S oder analoger Ton vorhanden? |
| Q5 | HDMI-Display: Maße, Bauhöhe, Stromaufnahme, Tonausgang, Lage der Buchsen |
| Q6 | Lade-/Wandlerschaltung ≥ 2,5 A und Akku mit ausreichender Strombelastbarkeit auswählen |
| Q7 | USB-Anschluss des Pico an die USB-C-Buchse (Stecker, CC-Widerstände) |

## Quellen

- CNX Software, „Orange Pi Zero 3W – An Allwinner A733 SBC in Raspberry Pi Zero form factor“, 15.4.2026 (Daten, Preise, Betriebssysteme, Stand im Linux-Kernel): <https://www.cnx-software.com/2026/04/15/orange-pi-zero-3w-an-allwinner-a733-sbc-in-raspberry-pi-zero-form-factor/>
- Boiling Steam, „OrangePi Zero 3W Review: Tiny Yet Powerful“, 11.9.2026 (Maße, Leistungsaufnahme, Temperaturen): <https://boilingsteam.com/orange-pi-zero-3w-review-tiny-yet-powerful/>
- Haidegger22, „opi-zero3w-gpu-debian13“ (Erfahrungsbericht Grafiktreiber unter Debian 13, russisch): <https://github.com/Haidegger22/opi-zero3w-gpu-debian13>
- Play with Circuit, „Getting Started with Orange Pi Zero 3W SBC“ (Stiftleiste, Drittquelle): <https://playwithcircuit.com/getting-started-with-orange-pi-zero-3w/>
- Orange Pi, Produktseite (beim Abruf nicht erreichbar, daher nicht ausgewertet): <http://www.orangepi.org/html/hardWare/computerAndMicrocontrollers/details/Orange-Pi-Zero-3W.html>
- Waveshare, „3.5inch HDMI LCD (E)“ (Wiki; nur Eckdaten ausgewertet): <https://www.waveshare.com/wiki/3.5inch_HDMI_LCD_(E)>
- Core Electronics, Händlerseite zum selben Display (Auflösung, Tonausgang): <https://core-electronics.com.au/waveshare-3-5inch-hdmi-touch-lcd-ips-640x480-e.html>
