# Complete build: sources to finished board (about 5 minutes)
set -e; cd "$(dirname "$0")"; B=../ACwing_FC_Mini_A.kicad_pcb; W=/tmp/fcm_build; bash make.sh; python3 prelayout.py $B; cp $B $W/prelayout.kicad_pcb
cad run refill.py $B 2>&1 | grep -v "saved in the board" || true
gcc -O3 -march=native -o $W/router router.c -lm; python3 negotiate.py $B 2>&1 | tail -30
cad run refill.py $B 2>&1 | grep -v "saved in the board" || true
cp $B $W/routed.kicad_pcb; bash post.sh
# Vias still below the ink (board audit): python3 nudge.py $W/presilk.kicad_pcb, copy it to $B, then silk.py, refill.py and the DRC
