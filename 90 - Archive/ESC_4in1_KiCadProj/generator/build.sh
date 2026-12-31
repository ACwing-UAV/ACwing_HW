# Placement to planned board; the router input is written, the router runs with ROUTER_IT passes
set -e; cd "$(dirname "$0")"; B=../ACwing_ESC4in1_A.kicad_pcb; W=/tmp/esc4; bash make.sh > $W/make.log 2>&1 || { tail -5 $W/make.log; exit 1; }; tail -2 $W/make.log; cp $B $W/unrouted.kicad_pcb
python3 copper.py $B plan; cad run refill.py $B 2>&1 | grep -v "saved in the board" || true; cp $B $W/planned.kicad_pcb
gcc -O3 -march=native -o $W/router router.c -lm; python3 copper.py $B route routes.json "${SKIP:-^$}" > $W/route.txt 2>&1 || tail -3 $W/route.txt
