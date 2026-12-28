# Routed board to finished board: stitching, slivers, silkscreen, checks
set -e; cd "$(dirname "$0")"; B=../ACwing_FC_Mini_A.kicad_pcb; W=/tmp/fcm_build; cp $W/routed.kicad_pcb $B
python3 "../../99 - Tools/board_audit/house_rules.py" $B ../ACwing.pretty; python3 silk.py $B; cp $W/routed.kicad_pcb $B; python3 "../../99 - Tools/board_audit/house_rules.py" $B ../ACwing.pretty      # first pass only for the outlines of the artwork
fill() { cad run refill.py $B 2>&1 | grep -v "saved in the board" || true; }
drc() { cad kicad_pcb drc $B --json > $W/drc.json 2>/dev/null || true; }
for i in 1 2 3; do drc; python3 finish.py $B $W/drc.json clean; done; python3 finish.py $B $W/drc.json; fill
for i in 1 2 3; do python3 copper_check.py $B fix && break; fill; done
cp $B $W/presilk.kicad_pcb; python3 silk.py $B
python3 copper_check.py $B || true; python3 dc_check.py $B
drc
