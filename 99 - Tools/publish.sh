# Checked board to KiCad 10 files, production package, audit, schematic, outline and STEP. The pictures are made by render/render.sh.
# usage: publish.sh <project folder> <board name> <docs folder>      e.g. publish.sh "03 - GPS_KiCadProj" ACwing_GPS "00 - Docs/02 - GPS_Docs"
# 3D models of the KiCad library: set KICAD10_3DMODEL_DIR when KiCad is not installed.
set -e; T="$(cd "$(dirname "$0")" && pwd)"; R="$T/.."; P="$R/$1"; N="$2"; O="$R/$3"; W=/tmp/publish_$N; K="cad run kicad-cli"; M="${KICAD10_3DMODEL_DIR:-/usr/share/kicad/3dmodels}"
rm -rf "$W"; mkdir -p "$W/k10" "$W/$N"
$K project downgrade --target 10.0 -o "$W/k10" "$P/$N.kicad_pro" > /dev/null 2>&1; F="$(dirname "$(find "$W/k10" -name "$N.kicad_pcb" | head -1)")"; for e in pcb sch pro; do cp "$F/$N.kicad_$e" "$P/"; done
D="$O/${N}_production"; [ -d "$D" ] || D="$O"
(cd "$P/generator"; python3 fab.py "$D"; python3 mech_dxf.py "$O/${N}_mech_outline.dxf")
grep -q "'capped': True" "$P/generator/silk.py" || python3 "$T/jlc_fab.py" "$P" "$N" "$D"      # second package: FC, GPS and Flow can be made by JLCPCB too
unzip -qo "$D/${N}_gerber.zip" -d "$W/$N"; python3 "$T/board_audit/audit.py" "$W/$N" $(grep -q "'capped': True" "$P/generator/silk.py" && echo --jlcpcb) > "$O/${N}_audit.txt" || { grep BAD "$O/${N}_audit.txt"; exit 1; }
python3 "$T/check_package.py" "$D"
$K sch export pdf -o "$O/${N}_schematic.pdf" "$P/$N.kicad_sch" > /dev/null 2>&1
# The ESC has its own script: plain boxes for the parts without a model, origin in the board centre.
if [ -f "$P/generator/step.sh" ]; then sh "$P/generator/step.sh" "$O/$N.step" > /dev/null
else $K pcb export step -f --subst-models --no-dnp -D KICAD10_3DMODEL_DIR="$M" -D KIPRJMOD="$P" -o "$O/$N.step" "$P/$N.kicad_pcb" > /dev/null 2>&1; fi
python3 "$T/check_step.py" "$P/$N.kicad_pcb" "$O/$N.step"
echo "pictures: 99 - Tools/render/render.sh"
