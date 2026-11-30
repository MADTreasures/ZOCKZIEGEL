#!/bin/bash
# ZOCKZIEGEL – startet nach der automatischen Anmeldung auf tty1 die grafische
# Oberflaeche (Wayland) und darin den Browser im Vollbild mit dem Spielemenue.
#
# Einstellungen stehen in /etc/zockziegel/kiosk.conf (wird hier eingelesen):
#   ZZ_COMPOSITOR=labwc|cage     Fensterverwaltung (Standard: labwc)
#   ZZ_BROWSER=chromium|cog      Browser (Standard: chromium)
#   ZZ_URL=http://localhost:8080/
#   ZZ_BROWSER_FLAGS_EXTRA="..." zusaetzliche Schalter fuer den Browser
#
# Rettungsmodus: Liegt auf der Boot-Partition die Datei zockziegel-rescue.txt,
# startet das Menue NICHT; man landet in der Textkonsole (siehe docs/04_software.md).
#
# UNGETESTET AUF ECHTER HARDWARE.

ZZ_COMPOSITOR=labwc
ZZ_BROWSER=chromium
ZZ_URL=http://localhost:8080/
ZZ_BROWSER_FLAGS_EXTRA=""
[ -r /etc/zockziegel/kiosk.conf ] && . /etc/zockziegel/kiosk.conf

if [ -e /boot/firmware/zockziegel-rescue.txt ]; then
  echo
  echo "=== ZOCKZIEGEL RETTUNGSMODUS ==="
  echo "Die Datei zockziegel-rescue.txt liegt auf der Boot-Partition, das Spielemenue wurde nicht gestartet."
  echo "IP-Adresse(n): $(hostname -I 2>/dev/null)"
  echo "Menue von Hand starten:   /opt/zockziegel/system/kiosk-session.sh --force"
  echo "Rettungsmodus beenden:    sudo rm /boot/firmware/zockziegel-rescue.txt && sudo reboot"
  [ "$1" = "--force" ] || exit 0
fi

PROFILE="$HOME/.config/zockziegel-browser"
LOG="$HOME/.cache/zockziegel-kiosk.log"
mkdir -p "$PROFILE" "$(dirname "$LOG")"

# Auf den Spiele-Server warten (hoechstens 40 s)
for _ in $(seq 1 80); do
  python3 -c "import urllib.request,sys; urllib.request.urlopen('${ZZ_URL}api/status', timeout=1)" 2>/dev/null && break
  sleep 0.5
done

browser_cmd() {
  case "$ZZ_BROWSER" in
    cog)
      # WPE WebKit: schlanker als Chromium. In /etc/zockziegel/config.json "origin_per_game": false setzen.
      echo "cog --platform=wl --autoplay-policy=allow $ZZ_BROWSER_FLAGS_EXTRA $ZZ_URL"
      ;;
    *)
      # --no-memcheck: unterdrueckt den Hinweisdialog des Raspberry-Pi-Starters bei weniger als 1 GB RAM
      echo "chromium --kiosk --no-memcheck --no-first-run --noerrdialogs --disable-infobars \
--hide-crash-restore-bubble --autoplay-policy=no-user-gesture-required \
--ozone-platform=wayland --password-store=basic --disable-pinch \
--disable-features=OverscrollHistoryNavigation,Translate \
--disable-site-isolation-trials --user-data-dir=$PROFILE \
$ZZ_BROWSER_FLAGS_EXTRA $ZZ_URL"
      ;;
  esac
}

# Chromium nach hartem Ausschalten nicht mit "Sitzung wiederherstellen?" starten lassen
PREFS="$PROFILE/Default/Preferences"
if [ -f "$PREFS" ]; then
  sed -i 's/"exit_type":"Crashed"/"exit_type":"Normal"/; s/"exited_cleanly":false/"exited_cleanly":true/' "$PREFS"
fi

fehlstarts=0
while true; do
  start=$(date +%s)
  echo "$(date '+%F %T') Start: $ZZ_COMPOSITOR + $ZZ_BROWSER" >> "$LOG"
  if [ "$ZZ_COMPOSITOR" = "cage" ]; then
    cage -- sh -c "$(browser_cmd)" >> "$LOG" 2>&1
  else
    # labwc beendet sich nicht von selbst, wenn der Browser endet -> danach "labwc --exit"
    labwc -s "sh -c '$(browser_cmd); labwc --exit'" >> "$LOG" 2>&1
  fi
  dauer=$(( $(date +%s) - start ))
  echo "$(date '+%F %T') beendet nach ${dauer}s" >> "$LOG"
  if [ "$dauer" -lt 20 ]; then fehlstarts=$((fehlstarts + 1)); else fehlstarts=0; fi
  if [ "$fehlstarts" -ge 4 ]; then
    echo
    echo "=== ZOCKZIEGEL: Die Oberflaeche ist viermal hintereinander sofort abgestuerzt. ==="
    echo "Protokoll: $LOG"
    tail -n 15 "$LOG"
    echo "IP-Adresse(n): $(hostname -I 2>/dev/null)   – Anmeldung per SSH moeglich."
    exit 1
  fi
  # Nur das Display-Log klein halten
  tail -n 400 "$LOG" > "$LOG.tmp" && mv "$LOG.tmp" "$LOG"
  sleep 1
done
