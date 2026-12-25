# Sources to finished board (about 2 minutes). Needs the text-to-cad CLI (cad), gcc and shapely.
set -e; cd "$(dirname "$0")"; P="$(cd .. && pwd)"; B="$P/ACwing_Flow_A.kicad_pcb"; W=/tmp/fl2; mkdir -p $W
[ -f $W/template.kicad_pcb ] || { cp "$B" $W/template.kicad_pcb; cp "$P/ACwing_Flow_A.kicad_pro" $W/template.kicad_pro; }     # stack-up and rules come from the board itself
fill() { cad run refill.py "$B" 2>&1 | grep -v "saved in the board" || true; }
python3 place.py; python3 check_place.py; python3 gen_sch.py "$P" > $W/sch.log; cad run kicad-cli sch upgrade "$P/ACwing_Flow_A.kicad_sch" > /dev/null 2>&1
cad run kicad-cli sch export netlist --format kicadxml -o $W/n.xml "$P/ACwing_Flow_A.kicad_sch" > /dev/null; python3 check_net.py $W/n.xml
cad run kicad-cli sch export netlist -o $W/b.net "$P/ACwing_Flow_A.kicad_sch" > /dev/null
cad run build_board.py "$P" $W $W/b.net 2>&1 | grep -v "saved in the board"; cad run verify_place.py "$B"; python3 "$P/../99 - Tools/board_audit/house_rules.py" "$B" "$P/ACwing_Flow.pretty"
gcc -O3 -march=native -o $W/router router.c -lm
python3 route.py "$B" plan; python3 route.py "$B" route; python3 route.py "$B" stitch; fill; cp "$B" $W/presilk.kicad_pcb
[ -f silk.py ] && python3 silk.py "$B" "$P/ACwing_Flow.pretty" && fill; cad kicad_pcb drc "$B" --json > $W/drc.json 2>/dev/null || true
python3 copper_check.py "$B" || true
