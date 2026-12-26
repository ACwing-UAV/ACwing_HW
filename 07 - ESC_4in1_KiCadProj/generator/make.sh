# Sources to unrouted board: library, 3D models, schematic, netlist, placement
set -e; cd "$(dirname "$0")"; P="$(cd .. && pwd)"; R="$(cd ../.. && pwd)"; N=ACwing_ESC4in1_A; T=/tmp/esc4; mkdir -p $T
python3 make_fplib.py "$P" "$R" "${KLIB:-/home/claude/klib/gh}" > $T/lib.log
python3 gen_sch.py "$P" > $T/sch.log; for f in "$P"/*.kicad_sch; do cad run kicad-cli sch upgrade "$f" > /dev/null 2>&1; done
cad run kicad-cli sch export netlist --format kicadxml -o $T/n.xml "$P/$N.kicad_sch" > /dev/null; python3 check_net.py $T/n.xml
cad run kicad-cli sch export netlist -o $T/b.net "$P/$N.kicad_sch" > /dev/null
python3 check_place.py; cad run build_board.py "$P" "$R/05 - FC_B_KiCadProj" $T/b.net 2>&1 | grep -v "saved in the board"; cad run verify_place.py "$P/$N.kicad_pcb"
