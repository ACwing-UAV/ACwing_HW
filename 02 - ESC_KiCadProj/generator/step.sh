#!/bin/sh
# STEP of the ESC with the board centre as origin. Parts without a STEP model are plain boxes of the body size (step_boxes.py).
# Usage: sh step.sh OUT.step
set -e
OUT=$(realpath -m "$1"); cd "$(dirname "$0")"; T=$(mktemp -d); P=$(cd .. && pwd)
cad run step_boxes.py "$T/3d" > /dev/null
cp "$P"/3d/*.step "$T/3d/"
sed -E 's#\$\{KISYS3DMOD\}/[A-Za-z_]+\.3dshapes/([^"]+)\.wrl#${KIPRJMOD}/3d/\1.step#' "$P/ACwing_ESC.kicad_pcb" > "$T/ACwing_ESC.kicad_pcb"
cad run kicad-cli pcb export step -f --no-dnp --user-origin 150x100mm -D KIPRJMOD="$T" -o "$OUT" "$T/ACwing_ESC.kicad_pcb"
rm -rf "$T"
