"""Footprint library of the project: copies from the FC rev B, GPS rev B and KiCad libraries, own footprints for the antenna, the LNA and the holes.

usage: make_fplib.py <project dir> <repository dir> <KiCad Filter_1411-5 footprint>
"""
import os, re, shutil, sys
import design as d
OUT, REPO, SAW = sys.argv[1:4]; LIB = os.path.join(OUT, 'ACwing_GPS_C.pretty'); os.makedirs(LIB, exist_ok=True)
SRC = [os.path.join(REPO, '05 - FC_B_KiCadProj', 'ACwing.pretty'), os.path.join(REPO, '03 - GPS_KiCadProj', 'ACwing_GPS.pretty')]
HEAD = '(footprint "%s" (version 20240108) (generator "acwing") (layer "F.Cu")\n  (descr "%s")\n  (attr %s)\n'
TXT = '  (fp_text reference "REF**" (at 0 -2) (layer "F.Fab") hide (effects (font (size 1 1) (thickness 0.15))))\n  (fp_text value "%s" (at 0 2) (layer "F.Fab") hide (effects (font (size 1 1) (thickness 0.15))))\n'
rect = lambda x, y, ly, w=.05: '  (fp_rect (start %g %g) (end %g %g) (stroke (width %g) (type solid)) (fill none) (layer "%s"))\n' % (-x, -y, x, y, w, ly)


def patch(name):
    """Eight ground pads 7.2 mm on a 9 mm grid and the feed pad; paste reduced to 5.25 mm squares. Copper-free window round the feed."""
    t = HEAD % (name, 'Taoglas 25 x 25 x 4 mm SMD patch: SGGP.25.4.A.02 (also DSGP.1575.25.4.A.02). CHECK AGAINST THE MAKER DRAWING BEFORE ORDERING', 'smd') + TXT % name
    t += rect(12.5, 12.5, 'F.Fab', .1) + '  (fp_rect (start -12.75 -12.75) (end 12.75 13.95) (stroke (width 0.05) (type solid)) (fill none) (layer "F.CrtYd"))\n'
    t += '  (pad "1" smd rect (at 0 12.55) (size 2 2.5) (layers "F.Cu" "F.Mask"))\n  (pad "" smd rect (at 0 12.55) (size 1.5 1.875) (layers "F.Paste"))\n'
    for x in (-9, 0, 9):
        for y in (-9, 0, 9):
            if (x, y) != (0, 9): t += '  (pad "MP" smd rect (at %d %d) (size 7.2 7.2) (layers "F.Cu" "F.Mask") (zone_connect 2))\n  (pad "" smd rect (at %d %d) (size 5.25 5.25) (layers "F.Paste"))\n' % (x, y, x, y)
    return t + '  (model "${KIPRJMOD}/3d/patch_25x25x4.step" (offset (xyz 0 0 0)) (scale (xyz 1 1 1)) (rotate (xyz 0 0 0)))\n)\n'


def lna(name):
    t = HEAD % (name, 'Infineon TSLP-6-2, 0.7 x 1.1 mm, pads 0.25 mm on 0.4 mm', 'smd') + '  (solder_mask_margin 0.02)\n' + TXT % name + rect(.6, .8, 'F.CrtYd') + rect(.35, .55, 'F.Fab')
    for i, (x, y) in enumerate(((-.2, -.4), (-.2, 0), (-.2, .4), (.2, .4), (.2, 0), (.2, -.4)), 1): t += '  (pad "%d" smd rect (at %g %g) (size 0.25 0.25) (layers "F.Cu" "F.Mask" "F.Paste"))\n' % (i, x, y)
    return t + '  (model "${KIPRJMOD}/3d/lna.step" (offset (xyz 0 0 0)) (scale (xyz 1 1 1)) (rotate (xyz 0 0 0)))\n)\n'


def hole(name):
    circ = ''.join('  (fp_circle (center 0 0) (end 3.9 0) (stroke (width 0.05) (type solid)) (fill none) (layer "%s.CrtYd"))\n' % s for s in 'FB')
    return HEAD % (name, '3.2 mm hole, no copper, 7.8 mm keep-out for a nylon screw head', 'exclude_from_pos_files exclude_from_bom') + TXT % name + circ + '  (pad "" np_thru_hole circle (at 0 0) (size 3.2 3.2) (drill 3.2) (layers "*.Cu" "*.Mask") (clearance 0.5)))\n'


OWN = {'Taoglas_Patch_25x25mm_SMD': patch, 'Infineon_TSLP-6-2_0.7x1.1mm_P0.4mm': lna, 'MountingHole_3.2mm_Keepout': hole}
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
    src = SAW if fp.startswith('Filter') else next(p for p in (os.path.join(s, fp + '.kicad_mod') for s in SRC) if os.path.exists(p))
    t = open(src).read()
    if fp.startswith('Filter'): t = t.replace('(attr smd)', '(attr smd) (solder_mask_margin 0.02)', 1); t = re.sub(r'\(model .*?\.wrl', '(model ${KIPRJMOD}/3d/saw.step', t, flags=re.S)
    if fp.startswith('ST_Teseo'): t = re.sub(r'\$\{KIPRJMOD\}/3d/', '${KIPRJMOD}/3d/', t)
    open(dst, 'w').write(bare(t)); print(fp, src.split('/')[-2])
