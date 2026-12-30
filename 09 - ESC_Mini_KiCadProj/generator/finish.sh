# Placed board to finished board: planned copper, saved routes, pours, stitching, slivers, checks
set -e; cd "$(dirname "$0")"; B=../ACwing_ESC_Mini_A.kicad_pcb; W=/tmp/escm_build; cp $W/unrouted.kicad_pcb $B
fill() { cad run refill.py $B 2>&1 | grep -v "saved in the board" || true; }
python3 copper.py $B plan; python3 copper.py $B apply routes.json; python3 copper.py $B boost; fill; python3 copper.py $B stitch; fill
for i in 1 2 3 4 5; do python3 copper_check.py $B fix > $W/cc.txt && break; fill; done; tail -4 $W/cc.txt
cad kicad_pcb drc $B --json > $W/drc.json 2>/dev/null || true; python3 drcsum.py $W/drc.json; cad kicad_sch erc ../ACwing_ESC_Mini_A.kicad_sch || true
