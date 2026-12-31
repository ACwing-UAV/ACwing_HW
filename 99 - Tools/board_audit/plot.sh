# Plots the Gerbers of a board into a folder and audits them. usage: plot.sh <board.kicad_pcb> <folder> [--jlcpcb]
set -e; H="$(cd "$(dirname "$0")" && pwd)"; mkdir -p "$2"; L=F.Cu,B.Cu,F.Paste,B.Paste,F.Silkscreen,B.Silkscreen,F.Mask,B.Mask,Edge.Cuts
for i in 1 2 3 4 5 6; do if grep -q "\"In$i.Cu\"" "$1"; then L=$L,In$i.Cu; fi; done
cad run kicad-cli pcb export gerbers --no-protel-ext -l $L --subtract-soldermask --use-drill-file-origin -o "$2/" "$1" > /dev/null 2>&1
cad run kicad-cli pcb export drill --excellon-separate-th --excellon-units mm --drill-origin plot -o "$2/" "$1" > /dev/null 2>&1
python3 "$H/audit.py" "$2" $3
