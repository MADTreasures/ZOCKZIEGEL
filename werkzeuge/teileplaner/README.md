# Teileplaner

3D-Werkzeug zum Platzieren von Display, Joystick, Tasten, Schalter, Lautsprecher und Innenteilen auf dem Gehäuse – mit echten Bauteilmassen aus Herstellerunterlagen, Kollisionsprüfung und Stückliste.

| Datei | Zweck |
|---|---|
| `teileplaner_lokal.html` | im Browser öffnen (Doppelklick). Braucht beim ersten Laden Internet für die 3D-Bibliothek three.js 0.162 (cdn.jsdelivr.net). Entwürfe als Datei sichern/öffnen. |
| `teileplaner.html` | Quelle der Online-Fassung bei Claude (dort zusätzlich: Entwürfe im Konto speichern) |

Bedienung: Teil links anklicken → erscheint auf der Front. Im 3D-Bild ziehen: das Teil springt auf die Gehäusefläche unter dem Zeiger (vorn, hinten, Seiten, oben, unten). Leere Fläche ziehen dreht die Ansicht. Tasten: Pfeile (Umschalt = ×10), R / Umschalt+R = ±90°, Q / E = ±5°, Entf = entfernen, Esc = Auswahl aufheben.

Prüfung: rechnerisch mit vereinfachten Körpern (Quader/Zylinder). Kabel, Schrauben, Halterungen und der Eckenradius des Gehäuses sind nicht erfasst. Masse mit „Annahme“ oder „geschätzt“ vor dem Bau am echten Teil prüfen.

Dateiformat (`zockziegel-layout`, Version 1): `case` = Gehäuse (w, h, t, wall in mm), `parts` = Liste mit `type`, bei Bedienteilen `face`, `u`, `v` (mm von der Flächenmitte), `rot` (Grad), bei Innenteilen `x`, `y` (mm von der Gehäusemitte), `lift` (mm über der Rückwand-Innenseite), `flip`; dazu `p` (Teileparameter) und `label`.
