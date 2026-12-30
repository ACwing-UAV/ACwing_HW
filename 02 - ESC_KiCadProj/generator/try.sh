# quick routing trial from placement.json without KiCad: try.sh <tag> [routes to start from]; result /tmp/escm_build/<tag>.routes, <tag>.log
cd "$(dirname "$0")"; T=/tmp/escm_build; printf '(kicad_pcb\n)\n' > $T/$1.kicad_pcb
nice -n 5 python3 copper.py $T/$1.kicad_pcb route $2 > $T/$1.txt 2>&1; cp $T/router.log $T/$1.log; python3 save_routes.py $T/$1.kicad_pcb $T/$1.routes
