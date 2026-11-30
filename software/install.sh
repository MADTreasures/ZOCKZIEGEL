#!/bin/bash
# ZOCKZIEGEL – Installation auf Raspberry Pi OS Lite (Debian 13 "Trixie", 2026).
#
# Voraussetzungen: Der Pi haengt im WLAN (in Raspberry Pi Imager eingetragen) und
# dieser Ordner "software" liegt auf dem Pi, z. B. auf der Boot-Partition als
# /boot/firmware/zockziegel-install/ .
#
#   sudo bash /boot/firmware/zockziegel-install/install.sh
#
# Das Skript kann gefahrlos mehrfach ausgefuehrt werden.
#
# UNGETESTET AUF ECHTER HARDWARE: Die Befehle wurden aus der Dokumentation von
# Raspberry Pi, Debian und Waveshare zusammengestellt, aber nicht auf einem
# Raspberry Pi ausgefuehrt. Bei Fehlern: docs/06_bau_testplan.md.
set -euo pipefail

[ "$(id -u)" -eq 0 ] || { echo "Bitte mit sudo starten."; exit 1; }
SRC="$(cd "$(dirname "$0")" && pwd)"
ZZ_USER="${SUDO_USER:-$(id -un 1000)}"
ZZ_HOME="$(getent passwd "$ZZ_USER" | cut -d: -f6)"
BOOT=/boot/firmware
DEST=/opt/zockziegel
echo "Installiere fuer Benutzer: $ZZ_USER  (Quelle: $SRC)"

echo "== 1/7 Pakete =="
apt-get update
apt-get install -y --no-install-recommends \
  chromium labwc cage python3 python3-evdev alsa-utils fonts-dejavu-core device-tree-compiler
# Optionaler schlanker Ersatzbrowser (WPE WebKit); Fehler hier sind unkritisch:
apt-get install -y --no-install-recommends cog || echo "Hinweis: Paket 'cog' nicht installiert (optional)."

echo "== 2/7 Dateien nach $DEST =="
mkdir -p "$DEST" /etc/zockziegel
cp -r "$SRC/zockziegel" "$SRC/www" "$SRC/system" "$DEST/"
mkdir -p "$DEST/games"
cp -rn "$SRC/games/." "$DEST/games/"            # vorhandene Spiele/Spielstaende nicht ueberschreiben
chmod +x "$DEST/system/kiosk-session.sh"
chown -R "$ZZ_USER": "$DEST/games"
[ -f /etc/zockziegel/config.json ] || cp "$SRC/system/config.json" /etc/zockziegel/config.json
[ -f /etc/zockziegel/kiosk.conf ] || cat > /etc/zockziegel/kiosk.conf <<'CONF'
# ZOCKZIEGEL Kiosk-Einstellungen (siehe /opt/zockziegel/system/kiosk-session.sh)
ZZ_COMPOSITOR=labwc
ZZ_BROWSER=chromium
ZZ_BROWSER_FLAGS_EXTRA=""
CONF
mkdir -p "$BOOT/zockziegel-spiele"
[ -f "$BOOT/zockziegel-spiele/lies-mich.txt" ] || printf 'Neue Spiele hier ablegen: je Spiel ein Ordner (mit index.html) oder eine ZIP-Datei.\r\nBeim naechsten Start werden sie uebernommen. Ergebnis: import-protokoll.txt\r\n' > "$BOOT/zockziegel-spiele/lies-mich.txt"

echo "== 3/7 Display, Ton, Akku-Signal (config.txt) =="
if dtc -@ -I dts -O dtb -o "$BOOT/overlays/zockziegel-audio.dtbo" "$SRC/system/zockziegel-audio.dts" 2>/dev/null; then
  echo "Audio-Overlay uebersetzt."
else
  cp "$SRC/system/zockziegel-audio.dtbo" "$BOOT/overlays/zockziegel-audio.dtbo"
  echo "Audio-Overlay: mitgelieferte Datei kopiert."
fi
CFG="$BOOT/config.txt"
cp -n "$CFG" "$CFG.vor-zockziegel"               # einmalige Sicherung
# alten ZOCKZIEGEL-Block entfernen, Standardzeilen auskommentieren, neuen Block anhaengen
sed -i '/^# >>> ZOCKZIEGEL/,/^# <<< ZOCKZIEGEL/d' "$CFG"
sed -i -E 's/^(dtparam=audio=on|dtoverlay=vc4-kms-v3d.*|camera_auto_detect=1|display_auto_detect=1)$/#\1  # (ZOCKZIEGEL: siehe Block unten)/' "$CFG"
cat "$SRC/system/config.txt.zockziegel" >> "$CFG"
cp "$SRC/system/asound.conf" /etc/asound.conf

echo "== 4/7 Rechte: Ausschalten, Tasten, Ton =="
usermod -aG input,audio,video,render "$ZZ_USER"
cat > /etc/sudoers.d/zockziegel <<SUDO
$ZZ_USER ALL=(root) NOPASSWD: /usr/sbin/poweroff, /usr/sbin/reboot
SUDO
chmod 440 /etc/sudoers.d/zockziegel
echo 'KERNEL=="uinput", GROUP="input", MODE="0660"' > /etc/udev/rules.d/60-zockziegel-uinput.rules
echo uinput > /etc/modules-load.d/zockziegel.conf

echo "== 5/7 Dienste =="
for unit in zockziegel-server zockziegel-import; do
  sed "s/__USER__/$ZZ_USER/g" "$SRC/system/$unit.service" > "/etc/systemd/system/$unit.service"
done
systemctl daemon-reload
systemctl enable zockziegel-import.service zockziegel-server.service

echo "== 6/7 Automatischer Start des Spielemenues =="
raspi-config nonint do_boot_behaviour B2          # Textkonsole mit automatischer Anmeldung
PROFILE_FILE="$ZZ_HOME/.bash_profile"
touch "$PROFILE_FILE"
if ! grep -q zockziegel "$PROFILE_FILE"; then
  cat >> "$PROFILE_FILE" <<'PROFILE'

# ZOCKZIEGEL: Spielemenue auf dem eingebauten Display starten (nur auf tty1, nicht bei SSH)
if [ -z "${WAYLAND_DISPLAY:-}" ] && [ "$(tty)" = "/dev/tty1" ]; then
  /opt/zockziegel/system/kiosk-session.sh
fi
PROFILE
fi
chown "$ZZ_USER": "$PROFILE_FILE"

echo "== 7/7 Lautstaerkeregler suchen =="
if amixer -c Headphones scontrols >/dev/null 2>&1; then
  CTL="$(amixer -c Headphones scontrols | head -n1 | sed -E "s/.*'([^']+)'.*/\1/")"
  echo "Gefunden: $CTL"
  python3 - "$CTL" <<'PY'
import json, sys
path = "/etc/zockziegel/config.json"
cfg = json.load(open(path))
cfg["alsa_control"] = sys.argv[1]
json.dump(cfg, open(path, "w"), indent=2)
PY
else
  echo "Soundkarte 'Headphones' ist erst nach dem Neustart sichtbar – danach install.sh einfach noch einmal starten."
fi

echo
echo "Fertig. Jetzt neu starten:  sudo reboot"
