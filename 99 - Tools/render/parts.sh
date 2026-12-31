# 3D parts of a board, without the board itself, as GLB. usage: parts.sh <board.kicad_pcb> <folder with STEP models> <out.glb>
# Models named in the board are looked for by file name, first in the folder, then beside the board. Prints what is missing.
set -e; T=$(mktemp -d); P="$(cd "$(dirname "$1")" && pwd)"
python3 - "$1" "$2" "$P" "$T/board.kicad_pcb" <<'P'
import os, re, sys
board, models, project, out = sys.argv[1:]
missing = set()
def find(m):
    name = os.path.splitext(os.path.basename(m[1]))[0] + '.step'
    for folder in (models, project + '/3d'):
        if os.path.exists(os.path.join(folder, name)): return '(model "%s"' % os.path.join(folder, name)
    missing.add(name); return m[0]
text = re.sub(r'\(model "([^"]*)"', find, open(board).read())
# KiCad draws this package with pin 1 at the other end than our footprint (checked for every chip with the dot of the model)
text = re.sub(r'(\(model "[^"]*PG-TDSON-8\.step"(?:(?!\(model).)*?\(rotate\s*\(xyz [-\d.]+ [-\d.]+ )([-\d.]+)', lambda m: m[1] + '%g' % (float(m[2]) + 270), text, flags=re.S)
open(out, 'w').write(text)
print('models missing:', sorted(missing))
P
cad run kicad-cli pcb export glb -f --subst-models --no-dnp --no-board-body -o "$3" "$T/board.kicad_pcb" 2>&1 | grep -i "could not\|error" || true
rm -r "$T"
