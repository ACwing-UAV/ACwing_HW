# Complete build: sources to finished board. placement.json, islands.json and routes.txt come from local.py; negotiate.py starts from routes.txt.
set -e; cd "$(dirname "$0")"; B=../ACwing_FC_Mini_A.kicad_pcb; W=/tmp/fcm_build; mkdir -p $W; bash make.sh | grep -v "^<"; python3 prelayout.py $B
gcc -Ofast -march=native -DITER=60 -o $W/router router.c -lm; env -u PROBE INIT="$PWD/routes.txt" python3 negotiate.py $B; tail -5 $W/router.log; python3 widen.py $B; python3 split.py $B -m
cp $B $W/routed.kicad_pcb; bash post.sh
