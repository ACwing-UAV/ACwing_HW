# Routed board to finished board: ground stitching, slivers, artwork, checks
set -e; cd "$(dirname "$0")"; B=../ACwing_ESC4in1_A.kicad_pcb; W=/tmp/esc4; T="../../99 - Tools"
fill() { cad run refill.py $B 2>&1 | grep -v "saved in the board" || true; }
python3 "$T/board_audit/house_rules.py" $B ../ACwing_ESC4in1.pretty; fill; python3 copper.py $B stitch; fill
for i in 1 2 3 4 5; do python3 copper_check.py $B fix && break; fill; done
cp $B $W/presilk.kicad_pcb; python3 silk.py $B; python3 copper_check.py $B || true
cad kicad_pcb drc $B --json > $W/drc.json 2>/dev/null || true; python3 drcsum.py $W/drc.json; cad kicad_sch erc ../ACwing_ESC4in1_A.kicad_sch || true
