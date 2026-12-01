#!/usr/bin/env bash
# Exportiert alle Druckteile und Teststuecke als STL (Einheit: Millimeter).
#
#   ./export_stl.sh                      # nimmt "openscad" aus dem PATH
#   OPENSCAD="node /pfad/oscad.mjs" ...  # siehe cad/README.md (WebAssembly-Variante)
#
# Die Dateien landen in cad/stl/. Die Zusatzexporte in cad/check/ (Einbaulage
# und Bauteil-Attrappen) braucht nur das Pruefskript check_stl.py.
set -euo pipefail
cd "$(dirname "$0")"
OPENSCAD=${OPENSCAD:-openscad}
mkdir -p stl check

run() {  # run <part> <mode> <ausgabedatei>
  if [[ "$OPENSCAD" == *oscad.mjs* ]]; then
    $OPENSCAD . zockziegel.scad "$3" -D "part=\"$1\"" -D "mode=\"$2\"" -D "board_variant=\"$VARIANTE\""
  else
    $OPENSCAD -o "$3" --export-format binstl -D "part=\"$1\"" -D "mode=\"$2\"" -D "board_variant=\"$VARIANTE\"" zockziegel.scad
  fi
}

# Standard ist der Aufbau mit der eigenen Hauptplatine (board_variant = "pcb" in der .scad-Datei).
# Fuer den frueheren Lochraster-Aufbau:  VARIANTE=lochraster ./export_stl.sh   (dann kommt das
# Lautsprecher-Druckstueck dazu, und die Traeger bekommen die Pfosten fuer Pico und Verstaerker).
VARIANTE=${VARIANTE:-pcb}
PRINT="front back dpad action_button pill_button menu_button lower_tray upper_tray spacer"
if [[ "$VARIANTE" == "lochraster" ]]; then PRINT="$PRINT speaker_pad"; fi
TESTS="test_button test_fit test_lip"
MOCKS="mock_display mock_pi mock_board mock_pico mock_powerboost mock_pam mock_battery mock_speaker mock_plugs"

for p in $PRINT; do run "$p" print "stl/zockziegel_$p.stl"; done
for p in $TESTS; do run "$p" print "stl/zockziegel_$p.stl"; done
# Sparvariante: Frontschale und Tasten-Teststueck mit 1,7-mm-Kernloechern (M2-Schrauben direkt in den Kunststoff)
EXTRA='-D insert_d=1.7'
if [[ "$OPENSCAD" == *oscad.mjs* ]]; then
  $OPENSCAD . zockziegel.scad stl/zockziegel_front_ohne_einsaetze.stl -D 'part="front"' -D 'mode="print"' $EXTRA
  $OPENSCAD . zockziegel.scad stl/zockziegel_test_button_ohne_einsaetze.stl -D 'part="test_button"' -D 'mode="print"' $EXTRA
else
  $OPENSCAD -o stl/zockziegel_front_ohne_einsaetze.stl --export-format binstl -D 'part="front"' -D 'mode="print"' $EXTRA zockziegel.scad
  $OPENSCAD -o stl/zockziegel_test_button_ohne_einsaetze.stl --export-format binstl -D 'part="test_button"' -D 'mode="print"' $EXTRA zockziegel.scad
fi
if [[ "${1:-}" != "--nur-druckteile" ]]; then
  for p in $PRINT; do run "$p" asm "check/asm_$p.stl"; done
  for p in $MOCKS; do run "$p" asm "check/$p.stl"; done
  mkdir -p render
  for p in paint_front paint_back; do run "$p" asm "render/$p.stl"; done   # graue Fugen, nur fuer die Bilder
fi
echo "Fertig."
