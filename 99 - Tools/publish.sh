# Checked board to KiCad 10 files, production package, audit, STEP and pictures.
# usage: publish.sh <project folder> <board name> <docs folder> <picture size>      e.g. publish.sh "03 - GPS_KiCadProj" ACwing_GPS "00 - Docs/02 - GPS_Docs" 1300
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
$K pcb export step -f --subst-models --no-dnp -D KICAD10_3DMODEL_DIR="$M" -D KIPRJMOD="$P" -o "$O/$N.step" "$P/$N.kicad_pcb" > /dev/null 2>&1
r() { $K pcb render --quality high --use-board-stackup-colors --background transparent -D KICAD10_3DMODEL_DIR="$M" -D KIPRJMOD="$P" -w $4 -h $4 -o "$W/$1.png" --side $2 $3 "$P/$N.kicad_pcb" > /dev/null 2>&1; }
r top top "--zoom 0.95" "$4"; r bottom bottom "--zoom 0.95" "$4"; r iso top "--rotate -40,0,25 --perspective --zoom 0.68" "$4"; r isob bottom "--rotate -40,0,-25 --perspective --zoom 0.68" "$4"
python3 "$T/compose.py" "$W" "$O/$N"
