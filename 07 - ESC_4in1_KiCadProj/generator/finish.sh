# Placed board to finished board from the saved routes: planned copper, routes, stitching, artwork, checks
set -e; cd "$(dirname "$0")"; B=../ACwing_ESC4in1_A.kicad_pcb; W=/tmp/esc4; cp $W/unrouted.kicad_pcb $B; python3 copper.py $B plan; python3 copper.py $B apply routes.json; bash post.sh
