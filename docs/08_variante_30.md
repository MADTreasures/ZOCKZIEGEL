# 8 · Variante für höchstens 30.–

**Status: Konzept, ungeprüft.** Dieses Kapitel beantwortet deine Vorgabe „höchstens 30.–, HTML5, billiges Board aus China“. Die Angaben mit **[R]** stammen aus einer kurzen Web-Recherche vom 30.11.2026 (Zusammenfassungen von Suchergebnissen, nicht im Volltext nachgeprüft). Nichts davon ist auf einem Gerät ausprobiert.

## 8.1 Kurzfassung

- **Mit Einzelteilen geht es nicht.** Rechner, Display, Akku mit Ladeelektronik und Speicherkarte kosten zusammen rund 100.–, auch mit China-Boards.
- **Es gibt aber ein „Board“, das alles mitbringt:** ein fertiges China-Handheld vom Typ **R36S** für etwa 21–30 US-$ [R]. Darin stecken Rechner mit Grafikchip, 3,5″-Bildschirm mit 640 × 480, Akku, Ladeschaltung, Lautsprecher, Tasten und zwei Kartensteckplätze.
- **Der Haken:** Ob auf diesem Gerät ein Browser mit HTML5-Spielen läuft, habe ich **nirgends dokumentiert gefunden**. Auf dem Papier bringt es mehr mit als der Raspberry Pi Zero 2 W. Ob es klappt, zeigt erst ein Versuch am Gerät – und den kann ich von hier aus nicht machen.
- **Das Risiko ist klein:** Das Gerät funktioniert vom ersten Tag an als Retro-Handheld mit seiner mitgelieferten Software. Die Versuche laufen auf einer zweiten Speicherkarte; am Gerät wird zunächst nichts verändert.

## 8.2 Warum Einzelteile nicht in 30.– passen

| Baugruppe | günstigste bekannte Lösung | Preis |
|---|---|---|
| Rechner, der einen Browser mit Grafikbeschleunigung schafft | Raspberry Pi Zero 2 W | 19–21 € [F], vielerorts ausverkauft |
| | Orange Pi Zero 2W, 1 GB | zum Start 12,90 US-$ [R][^opi], aktuelle Angebote schwanken stark und liegen teils weit darüber [R] |
| Display mit brauchbarer Ansteuerung | Waveshare 3,5″ DPI | 30–43 € [F] |
| Akku + Laden + 5 V | PowerBoost + LiPo | rund 30 € [F] |
| Speicherkarte, Tasten, Ton | – | rund 20 € |

Billige Mikrocontroller-Boards mit Display (ESP32, 10–15 US-$) scheiden aus dem Grund aus Kapitel 1 aus: Es gibt dafür keinen Browser, also kein HTML5.

## 8.3 Das R36S als „Board“

| Eigenschaft | R36S [R][^wiki][^tt] | zum Vergleich: bisheriger Plan |
|---|---|---|
| Prozessor | Rockchip RK3326, 4 × Cortex-A35 | 4 × Cortex-A53, 1 GHz |
| Arbeitsspeicher | **1 GB** | 512 MB |
| Grafik | Mali-G31 MP2 | VideoCore IV (nur WebGL 1) |
| Bildschirm | 3,5″ IPS, **640 × 480** | 3,5″, 640 × 480 |
| Akku | 3200–3500 mAh (Angaben schwanken), Stecker am Mainboard | 2500 mAh |
| Bauform | hochkant, Steuerkreuz, 4 Aktionstasten, 2 Sticks, Schultertasten | hochkant |
| Speicher | zwei microSD-Steckplätze (System / Spiele) | einer |
| Preis | etwa 21–30 US-$ bei AliExpress-Angeboten 2026 [R][^deal]; in deutschen Tests „unter 25–30 €“ [R][^de] | rund 125–160 € |

Die Auflösung ist dieselbe wie im bisherigen Plan, und 1 GB erfüllt die Speicher-Empfehlung für Chromium, an der der Pi Zero 2 W scheitert. Der Grafikchip kann grundsätzlich mehr als der des Pi [A] – ob die Software auf dem Gerät das nutzt, ist offen.

**Achtung, Nachbauten [R][^clones]:** Unter dem Namen R36S werden viele verschiedene Geräte verkauft, manche mit nur 512 MB oder anderer Platine. Beim Kauf auf „RK3326“, „1 GB“, „3,5″ 640 × 480“ und zwei Kartensteckplätze achten und einen Händler mit vielen Bewertungen nehmen. Für die Echtheitsprüfung nach dem Kauf gibt es Anleitungen (Startmeldung, Analyse der Gerätedateien) [R][^tt].

## 8.4 Was ungeklärt ist

| Nr. | Offener Punkt | Wie er sich klärt |
|---|---|---|
| U1 | **Läuft ein Browser mit beschleunigtem WebGL?** Für das Gerät gibt es Debian-basierte Systeme (dArkOS / dArkOSRE, Stand „Trixie“) [R][^darkos]; Debian enthält die Browser `chromium` und `cog`. Ob der Grafiktreiber dort mit einem Browser zusammenspielt, ist nicht dokumentiert. | mein 3D-Leistungstest auf dem Gerät |
| U2 | WLAN: unklar, ob dein Exemplar WLAN hat. Für die einmalige Installation braucht es Internet – notfalls über einen USB-WLAN-Stick (wenige Franken) [A]. | nach dem Kauf nachsehen |
| U3 | Eingebaute Tasten melden sich als Gamepad, nicht als Tastatur. | **erledigt in der Software:** Der Server setzt Gamepad-Tasten in Tastaturtasten um (`gamepad_map`, nur als Logik getestet) |
| U4 | Maße von Platine, Display und Tasten für ein eigenes Ziegel-Gehäuse sind nirgends veröffentlicht [R][^ifixit]. | am eigenen Gerät messen |
| U5 | Start direkt ins ZOCKZIEGEL-Menü statt in die mitgelieferte Oberfläche | Installationsskript schreibe ich, sobald ich den Aufbau des Systems auf deinem Gerät kenne |

## 8.5 Kosten

| Posten | Betrag |
|---|---|
| R36S (mit Speicherkarte geliefert) | etwa 21–30 US-$ [R] |
| zweite microSD-Karte für die Versuche | vorhanden oder ca. 5.– [S] |
| Filament für das Ziegel-Gehäuse | ca. 3.– [S] |
| USB-WLAN-Stick, falls nötig | ca. 3–5.– [S] |
| **Summe** | **etwa 30.–**, je nach Angebot knapp darunter oder darüber |

## 8.6 Vorgehen – jeder Schritt lässt sich rückgängig machen

1. **Kaufen** und mit der mitgelieferten Karte ausprobieren. Diese Karte beiseitelegen; sie ist die Rückfallebene.
2. **Echtheit prüfen** (Anleitung in den Quellen [^tt]).
3. **Zweite Karte** mit dArkOSRE bespielen (Anleitung des Projekts [^darkos]), einlegen, starten, ins Netz bringen.
4. **Mir vier Ausgaben schicken** (per SSH oder Tastatur am Gerät):
   ```bash
   cat /etc/os-release; uname -a
   ls /dev/dri; ls /dev/input/by-path
   free -m
   systemctl list-units --type=service | head -40
   ```
   Daraus schreibe ich das passende Installationsskript und die Tastenzuordnung.
5. **Browser und ZOCKZIEGEL-Software installieren, 3D-Leistungstest starten.** Zeigt er „Hardware-Beschleunigung aktiv“ und rund 30 Bilder pro Sekunde, ist die Variante bestätigt.
6. **Erst dann das Ziegel-Gehäuse:** Gerät öffnen, Platine, Display, Tastenlage und Anschlüsse mit dem Messschieber aufnehmen (Liste schicke ich dir). Die vorhandene CAD-Datei bekommt dafür eine zweite Innenaufteilung; Ziegelmuster, Fugen und Schriftzug bleiben.

Scheitert Schritt 5, hast du ein funktionierendes Retro-Handheld und nichts zerstört. Dann bleiben als bewährte Wege für HTML5 ein gebrauchtes Android-Handy im Ziegel-Gehäuse oder der teurere Raspberry-Pi-Aufbau.

## 8.7 Was vom bisherigen Projekt bleibt

| Bleibt | Entfällt in dieser Variante |
|---|---|
| Spielemenü, Server, Beispielspiele, 3D-Leistungstest, alle Tests | Raspberry Pi, Waveshare-Display, Pico, PowerBoost, Verstärker, Verdrahtung |
| Ziegel-Optik und parametrische CAD-Datei als Grundlage | die Innenaufteilung des jetzigen Gehäuses |
| Spiele-Ordner, `game.json`, Bedienkonzept | `install.sh` für Raspberry Pi OS (wird durch ein neues Skript ersetzt) |

Der Raspberry-Pi-Aufbau aus den Kapiteln 1–7 bleibt als durchgerechnete, aber teure Variante im Projekt.

## Quellen

[^wiki]: Handhelds Wiki, R36S Overview – <https://handhelds.wiki/R36S_Overview>
[^clones]: Handhelds Wiki, R36S Clones – <https://handhelds.wiki/R36S_Clones>
[^tt]: TechTactician, R36S Setup Guide 2026 (Clone Check, dArkOSRE) – <https://techtactician.com/r36s-handheld-full-starter-guide/>
[^deal]: Preisbeispiele 2026 – <https://slickdeals.net/f/19607268-20-89-r36s-retro-game-handheld-free-u-s-shipping-aliexpress>, <https://slickdeals.net/f/19490253-retro-game-emulation-handhelds-r36s-29-70-batlexp-g350-32-15-free-u-s-shipping-via-aliexpress>
[^de]: Tests – <https://www.smartzone.de/r36s-test/>, <https://www.mydealz.de/magazin/retro-handheld-r36s-im-test-retro-gaming-fuer-unter-25-euro-erleben-35677>
[^darkos]: dArkOS (Debian-basiert) – <https://github.com/kutaos/dArkOS>; dArkOSRE für R36 – <https://github.com/southoz/dArkOSRE-R36>
[^ifixit]: iFixit, R36S Teardown – <https://www.ifixit.com/Teardown/R36S+Teardown/220069>
[^opi]: Tom's Hardware zum Orange Pi Zero 2W – <https://www.tomshardware.com/news/orange-pi-zero-2w-released>
