# Regenerates library, schematic, netlist, placement and unrouted board
set -e
cd "$(dirname "$0")"; P="$(cd .. && pwd)"; A="$P/../01 - FC_KiCadProj"; T=${TMPDIR:-/tmp}/fcm_build; mkdir -p "$T"
python3 make_fplib.py "$P" "$A" "${KLIB:-/home/claude/klib/kicad-footprints-new}" > "$T/lib.log"
python3 gen_sch.py "$P" > "$T/sch.log"
for f in "$P"/*.kicad_sch; do cad run kicad-cli sch upgrade "$f" > /dev/null 2>&1; done
cad run kicad-cli sch export netlist --format kicadxml -o "$T/n.xml" "$P/ACwing_FC_Mini_A.kicad_sch" > /dev/null; python3 check_net.py "$T/n.xml"
cad run kicad-cli sch export netlist -o "$T/b.net" "$P/ACwing_FC_Mini_A.kicad_sch" > /dev/null
python3 check_place.py; cad run build_board.py "$P" "$A" "$T/b.net" 2>&1 | grep -v "saved in the board"; python3 fixzones.py "$P/ACwing_FC_Mini_A.kicad_pcb"; cad run verify_place.py "$P/ACwing_FC_Mini_A.kicad_pcb"
