#!/bin/bash
# ZOCKZIEGEL-Hauptplatine: Fertigungsdaten erzeugen (Gerber + Bohrdaten) und pruefen.
#
#   ./export_fab.sh            Platine neu erzeugen, pruefen, exportieren, ZIP packen
#   ./export_fab.sh --nur-export   vorhandene .kicad_pcb exportieren (ohne Neuverlegung)
#
# Braucht KiCad 7 (kicad-cli, Python-Modul pcbnew), numpy, shapely. Fuer die
# Gegenpruefung der Gerber-Dateien optional das Python-Paket "gerbonara".
set -euo pipefail
cd "$(dirname "$0")"
NAME=zockziegel_hauptplatine
OUT=gerber

if [ "${1:-}" != "--nur-export" ]; then
  python3 make_board.py
fi
python3 check_board.py

rm -rf "$OUT" && mkdir -p "$OUT"
kicad-cli pcb export gerbers --output "$OUT/" \
  --layers "F.Cu,B.Cu,F.Mask,B.Mask,F.SilkS,B.SilkS,Edge.Cuts" \
  --subtract-soldermask --no-netlist "$NAME.kicad_pcb"
kicad-cli pcb export drill --output "$OUT/" --format excellon --excellon-units mm \
  --excellon-zeros-format decimal --excellon-separate-th "$NAME.kicad_pcb"
rm -f "$OUT"/*.gbrjob

python3 check_gerber.py

rm -f "${NAME}_revA_gerber.zip"
( cd "$OUT" && zip -q -X "../${NAME}_revA_gerber.zip" ./* )
echo "Fertigungsdaten: pcb/${NAME}_revA_gerber.zip"
unzip -l "${NAME}_revA_gerber.zip"
