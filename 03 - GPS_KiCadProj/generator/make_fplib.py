"""Footprint library of the project: copies from the FC rev B, GPS rev B and KiCad libraries, own footprints for the antenna and the holes.

usage: make_fplib.py <project dir> <repository dir>
"""
import os, re, shutil, sys
import design as d
OUT, REPO = sys.argv[1:3]; LIB = os.path.join(OUT, 'ACwing_GPS.pretty'); shutil.rmtree(LIB, ignore_errors=True); os.makedirs(LIB)
SRC = [os.path.join(REPO, '90 - Archive/FC_B_KiCadProj', 'ACwing.pretty'), os.path.join(REPO, '90 - Archive/GPS_A_B_KiCadProj', 'ACwing_GPS.pretty')]
HEAD = '(footprint "%s" (version 20240108) (generator "acwing") (layer "F.Cu")\n  (descr "%s")\n  (attr %s)\n'
TXT = '  (fp_text reference "REF**" (at 0 -2) (layer "F.Fab") hide (effects (font (size 1 1) (thickness 0.15))))\n  (fp_text value "%s" (at 0 2) (layer "F.Fab") hide (effects (font (size 1 1) (thickness 0.15))))\n'
rect = lambda x, y, ly, w=.05: '  (fp_rect (start %g %g) (end %g %g) (stroke (width %g) (type solid)) (fill none) (layer "%s"))\n' % (-x, -y, x, y, w, ly)


def patch(name):
    """Pin 2.5 mm off centre: 1.0 mm hole, 1.4 mm pad on the antenna side, 2.2 mm on the solder side (Taoglas SPE-21-8-082, sections 4.2 and 4.3)."""
    t = HEAD % (name, 'Taoglas GVLB258.A / GVLB256.A stacked L1/L5 patch, 25 x 25 mm, pin type, adhesive', 'through_hole') + TXT % name
    t += rect(12.5, 12.5, 'F.Fab', .1) + rect(12.75, 12.75, 'F.CrtYd')
    t += '  (pad "1" thru_hole circle (at 0 2.5) (size 1.4 1.4) (drill 1) (layers "*.Cu" "F.Mask"))\n  (pad "1" smd circle (at 0 2.5) (size 2.2 2.2) (layers "B.Cu" "B.Mask"))\n'
    return t + '  (model "${KIPRJMOD}/3d/patch_l1l5.step" (offset (xyz 0 0 0)) (scale (xyz 1 1 1)) (rotate (xyz 0 0 0)))\n)\n'


def hole(name):
    circ = ''.join('  (fp_circle (center 0 0) (end %g 0) (stroke (width 0.05) (type solid)) (fill none) (layer "%s.CrtYd"))\n' % (d.HEAD, s) for s in 'FB')
    return HEAD % (name, '3.2 mm hole, no copper, %g mm keep-out for a nylon screw head and washer' % (2 * d.HEAD), 'exclude_from_pos_files exclude_from_bom') + TXT % name + circ + '  (pad "" np_thru_hole circle (at 0 0) (size 3.2 3.2) (drill 3.2) (layers "*.Cu" "*.Mask") (clearance 0.5)))\n'


OWN = {'Taoglas_GVLB25x.A_25x25mm_Pin': patch, 'MountingHole_3.2mm_Keepout': hole}
def bare(t):
    """No silkscreen in the footprint: silk.py draws it."""
    for s in ('(fp_line', '(fp_arc', '(fp_poly', '(fp_circle', '(fp_rect'):
        i = 0
        while (i := t.find(s, i)) >= 0:
            k, e = 0, i
            while True:
                k += (t[e] == '(') - (t[e] == ')'); e += 1
                if k == 0: break
            t, i = (t[:i] + t[e:], i) if 'SilkS' in t[i:e] else (t, e)
    return t


for fp in sorted({p['fp'] for p in d.PARTS.values()}):
    dst = os.path.join(LIB, fp + '.kicad_mod')
    if fp in OWN: open(dst, 'w').write(OWN[fp](fp)); print(fp, 'own'); continue
    src = next(p for p in (os.path.join(s, fp + '.kicad_mod') for s in SRC) if os.path.exists(p))
    t = open(src).read()
    if fp.startswith('ST_Teseo'): t = re.sub(r'\$\{KIPRJMOD\}/3d/', '${KIPRJMOD}/3d/', t)
    open(dst, 'w').write(bare(t)); print(fp, src.split('/')[-2])
