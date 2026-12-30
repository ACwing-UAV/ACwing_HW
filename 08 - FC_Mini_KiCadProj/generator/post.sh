# Routed board to finished board: wide power copper, ground stitching, slivers, checks
set -e; cd "$(dirname "$0")"; B=../ACwing_FC_Mini_A.kicad_pcb; W=/tmp/fcm_build; cp $W/routed.kicad_pcb $B
fill() { cad run refill.py $B > $W/fill.log 2>&1 || { tail -3 $W/fill.log; exit 1; }; }
drc() { cad kicad_pcb drc $B --json > $W/drc.json 2>/dev/null || true; }
python3 "../../99 - Tools/board_audit/house_rules.py" $B ../ACwing.pretty; fill
for i in 1 2; do drc; python3 finish.py $B $W/drc.json clean; done; fill; drc; python3 finish.py $B $W/drc.json; fill
for i in 1 2 3; do drc; python3 spokes.py $B $W/drc.json; fill; done
for i in 1 2 3 4 5 6 7; do python3 copper_check.py $B fix && break; fill; done
python3 copper_check.py $B || true; python3 angle_check.py $B; python3 verify.py $B; python3 dc_check.py $B; cad run emi_check.py $B
drc; python3 drc_list.py $W/drc.json
