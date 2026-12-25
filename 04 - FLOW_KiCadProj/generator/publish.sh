# Checked board to production files, pictures and STEP. usage: publish.sh
set -e; cd "$(dirname "$0")"; P="$(cd .. && pwd)"; N=ACwing_Flow_A; O="$P/../00 - Docs/03 - FLOW_Docs"; K="cad run kicad-cli"; W=/tmp/fl2
rm -rf $W/k10; mkdir -p $W/k10; $K project downgrade --target 10.0 -o $W/k10 "$P/$N.kicad_pro" > /dev/null 2>&1; F=$(find $W/k10 -name "$N.kicad_pcb"); cp "$F" "$P/"; cp "$(dirname "$F")/$N.kicad_sch" "$(dirname "$F")/$N.kicad_pro" "$P/"      # KiCad 10 format
python3 fab.py "$O"; python3 mech_dxf.py "$O/${N}_mech_outline.dxf"
$K pcb drc --severity-all --format report -o "$O/${N}_DRC.rpt" "$P/$N.kicad_pcb" > /dev/null; $K sch export pdf -o "$O/${N}_schematic.pdf" "$P/$N.kicad_sch" > /dev/null
$K pcb export step --subst-models --drill-origin -f -D KIPRJMOD="$P" -o "$O/$N.step" "$P/$N.kicad_pcb" > /dev/null
r() { $K pcb render --quality high --use-board-stackup-colors --background transparent -D KIPRJMOD="$P" -o $W/$1.png "${@:2}" "$P/$N.kicad_pcb" > /dev/null 2>&1; }
r t --side top -w 1300 -h 1512 --zoom .95; r b --side bottom -w 1300 -h 1512 --zoom .95; r i --side top --rotate -40,0,25 --perspective -w 1500 -h 1400 --zoom .72; r j --side bottom --rotate -40,0,-25 --perspective -w 1500 -h 1400 --zoom .72
python3 - "$O/$N" <<'P'
import sys
import cv2, numpy as np
from PIL import Image
def clear(n):
    """Render on white: shadows off, via drills dark instead of see-through."""
    x = np.array(Image.open('/tmp/fl2/%s.png' % n).convert('RGBA')); hole = (x[..., 3] < 250).astype('uint8'); k, lab, st, _ = cv2.connectedComponentsWithStats(hole)
    x[hole == 1] = (236, 240, 244, 255)
    for i in range(1, k):
        if st[i, cv2.CC_STAT_AREA] < 900: x[lab == i] = (24, 30, 66, 255)
    return x[..., :3]
for a, b, n in (('t', 'b', '_pcb.png'), ('i', 'j', '_3D.png')): Image.fromarray(np.hstack([clear(a), clear(b)])).save(sys.argv[1] + n)
P
tail -4 "$O/${N}_DRC.rpt"
rm -rf $W/$N; mkdir -p $W/$N; unzip -qo "$O/${N}_gerber.zip" -d $W/$N; python3 "$P/../99 - Tools/board_audit/audit.py" $W/$N > "$O/${N}_audit.txt" || { grep BAD "$O/${N}_audit.txt"; exit 1; }
