# Sources to finished board (about 2 minutes). Needs the text-to-cad CLI (cad), gcc, shapely.
set -e; cd "$(dirname "$0")"; P="$(cd .. && pwd)"; R="$(cd ../.. && pwd)"; B="$P/ACwing_GPS.kicad_pcb"; export W="${W:-/tmp/gpsc}"; mkdir -p $W
fill() { cad run refill.py "$B" 2>&1 | grep -v "saved in the board" || true; }
python3 make_fplib.py "$P" "$R" > $W/lib.log; python3 place.py; python3 check_place.py
python3 gen_sch.py "$P" > $W/sch.log; cad run kicad-cli sch upgrade "$P/ACwing_GPS.kicad_sch" > /dev/null 2>&1
cad run kicad-cli sch export netlist --format kicadxml -o $W/n.xml "$P/ACwing_GPS.kicad_sch" > /dev/null; python3 check_net.py $W/n.xml
cad run kicad-cli sch export netlist -o $W/b.net "$P/ACwing_GPS.kicad_sch" > /dev/null
cad run build_board.py "$P" "$R/90 - Archive/GPS_A_B_KiCadProj" $W/b.net 2>&1 | grep -v "saved in the board"; cad run verify_place.py "$B"; python3 "$R/99 - Tools/board_audit/house_rules.py" "$B" "$P/ACwing_GPS.pretty"
gcc -O3 -march=native -o $W/router router.c -lm
python3 route.py "$B" plan; fill; python3 route.py "$B" route; fill; python3 route.py "$B" stitch; fill; cp "$B" $W/no_silk.kicad_pcb
python3 shift_vias.py "$B"; python3 silk.py "$B"; cad kicad_pcb drc "$B" --json > $W/drc.json 2>/dev/null || true
python3 copper_check.py "$B" || true; python3 emi_check.py "$B"
