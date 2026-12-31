# finish.sh without the sliver loop: shows what is wrong at the source
cd "$(dirname "$0")"; B=../ACwing_ESC.kicad_pcb; W=${ESC_WORK:-/tmp/escm6}; cp $W/unrouted.kicad_pcb $B
f() { cad run refill.py $B 2>&1 | grep -v "saved in the board" || true; }
python3 copper.py $B plan; python3 copper.py $B apply routes.json; python3 copper.py $B boost; f; python3 copper.py $B stitch; f; python3 copper_check.py $B > $W/cc0.txt; cat $W/cc0.txt | cut -c1-300
