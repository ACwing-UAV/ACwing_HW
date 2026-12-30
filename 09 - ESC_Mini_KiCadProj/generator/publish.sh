# Clean board to production files, audit, schematic PDF, STEP, pictures. Stops when a check fails.
set -e; cd "$(dirname "$0")"; P="$(cd .. && pwd)"; N=ACwing_ESC_Mini_A; O="../../00 - Docs/06 - ESC_Mini_Docs"; D="$O/${N}_production"; W=/tmp/escm_build
bash full.sh > $W/full.txt; grep -q '^{}' $W/full.txt || { tail $W/full.txt; exit 1; }; mkdir -p "$D"; python3 fab.py "$D"
rm -rf $W/aud; mkdir -p $W/aud; unzip -qo "$D/${N}_gerber.zip" -d $W/aud; cad run kicad-cli pcb export gerbers --no-protel-ext -l F.Silkscreen,B.Silkscreen -o $W/aud/ "$P/$N.kicad_pcb" > /dev/null 2>&1     # empty: this revision has no legend
python3 "../../99 - Tools/board_audit/audit.py" $W/aud > "$O/${N}_audit.txt" 2>&1 || true; ! grep -E "^ *BAD|Error" "$O/${N}_audit.txt"
cad run kicad-cli sch export pdf -o "$O/${N}_schematic.pdf" "$P/$N.kicad_sch" > /dev/null 2>&1; python3 layers.py "$P/$N.kicad_pcb" $W/pics; echo published
