"""Copies every footprint used by design.py into ACwing.pretty (rev A project first, then the KiCad library)."""
import glob, os, re, shutil, sys
import design as d
OUT, REVA, KLIB = sys.argv[1:4]
for fp in sorted({p['fp'] for p in d.PARTS.values()}):
    dst = os.path.join(OUT, 'ACwing.pretty', fp + '.kicad_mod')
    src = os.path.join(REVA, 'ACwing.pretty', fp + '.kicad_mod'); origin = 'rev A'
    if not os.path.exists(src):
        c = glob.glob(os.path.join(KLIB, '*.pretty', fp + '.kicad_mod')); src = c[0] if c else None; origin = 'KiCad'
    if fp.startswith('MountingHole_4.0'):
        open(dst, 'w').write('''(footprint "%s" (version 20240108) (generator "acwing") (layer "F.Cu")
  (descr "4.0 mm hole for M3 rubber grommets, no copper, 8 mm keep-out for grommet and screw head")
  (attr exclude_from_pos_files exclude_from_bom)
  (fp_text reference "REF**" (at 0 -5) (layer "F.Fab") hide (effects (font (size 1 1) (thickness 0.15))))
  (fp_text value "%s" (at 0 5) (layer "F.Fab") hide (effects (font (size 1 1) (thickness 0.15))))
  (fp_circle (center 0 0) (end 4 0) (stroke (width 0.05) (type solid)) (fill none) (layer "F.CrtYd"))
  (fp_circle (center 0 0) (end 4 0) (stroke (width 0.05) (type solid)) (fill none) (layer "B.CrtYd"))
  (pad "" np_thru_hole circle (at 0 0) (size 4 4) (drill 4) (layers "*.Cu" "*.Mask") (clearance 0.5)))\n''' % (fp, fp)); print(fp, 'own'); continue
    if fp.startswith('Fiducial'):
        open(dst, 'w').write('''(footprint "%s" (version 20240108) (generator "acwing") (layer "F.Cu")
  (descr "1 mm fiducial, 2 mm mask opening") (attr smd exclude_from_pos_files exclude_from_bom)
  (fp_text reference "REF**" (at 0 -2) (layer "F.Fab") hide (effects (font (size 1 1) (thickness 0.15))))
  (fp_text value "%s" (at 0 2) (layer "F.Fab") hide (effects (font (size 1 1) (thickness 0.15))))
  (fp_circle (center 0 0) (end 1.1 0) (stroke (width 0.05) (type solid)) (fill none) (layer "F.CrtYd"))
  (pad "" smd circle (at 0 0) (size 1 1) (layers "F.Cu") (clearance 0.65))
  (pad "" smd circle (at 0 0) (size 2 2) (layers "F.Mask") (solder_mask_margin 0)))\n''' % (fp, fp)); continue
    assert src, fp
    shutil.copy(src, dst); print(fp, origin)

def edit(name, f):
    p = os.path.join(OUT, 'ACwing.pretty', name + '.kicad_mod'); t = f(open(p).read()); open(p, 'w').write(t)
# debug pads: normal clearance (the 1 mm of rev A served a pogo fixture)
edit('TestPoint_Pad_D1.5mm', lambda t: re.sub(r'\(clearance [^)]*\)', '(clearance 0.2)', t))
# finish OSP: test and buzzer pads are tinned with paste
def tinned(name, shape, size):
    edit(name, lambda t: t if 'F.Paste' in t else t[:t.rindex(')')] + '\t(pad "" smd %s (at 0 0) (size %g %g) (layers "F.Paste"))\n)\n' % (shape, size, size))
tinned('TestPoint_Pad_D1.5mm', 'circle', 1.1)
tinned('TestPoint_Pad_1.75x2.0mm', 'rect', 1.5)     # paste 1.25 x 1.5 mm
# BLE module: 0.15 mm pad gaps need a smaller mask opening to keep a 0.13 mm solder mask web (black mask)
edit('ST-SiP-LGA-86-11x7.3mm', lambda t: t.replace('(attr smd)', '(attr smd)\n\t(solder_mask_margin 0.005)', 1))
# clean silkscreen: passives, debug pads and the parts redrawn by silk.py carry no outline
edit('DFN-6-1EP_3x3mm_P0.95mm_EP1.7x2.6mm', lambda t: t.replace('(attr smd)', '(attr smd)\n\t(solder_mask_margin 0.02)', 1))
# 0.5 mm pitch parts: solder mask web of at least 0.13 mm
for f in ('LQFP-100_14x14mm_P0.5mm', 'LGA-14_3x2.5mm_P0.5mm_LayoutBorder3x4y', 'ST_HLGA-10_2x2mm_P0.5mm_LayoutBorder3x2y', 'LGA-12_2x2mm_P0.5mm'):
    edit(f, lambda t: t.replace('(attr smd)', '(attr smd)\n\t(solder_mask_margin 0.03)', 1))
BARE = {p['fp'] for r, p in d.PARTS.items() if re.match(r'(R|C|FB|L|TP|D)\d+$', r) or r == 'J8'}
def bare(t, kinds=('fp_line', 'fp_arc', 'fp_poly', 'fp_circle', 'fp_rect')):
    for s in kinds:
        i = 0
        while (i := t.find('(' + s, i)) >= 0:
            k, e = 0, i
            while True:
                k += (t[e] == '(') - (t[e] == ')'); e += 1
                if k == 0: break
            t, i = (t[:i] + t[e:], i) if '.SilkS"' in t[i:e] else (t, e)
    return t
for fp in BARE: edit(fp, bare)
edit('ST-SiP-LGA-86-11x7.3mm', lambda t: bare(t, ('fp_line',)))   # sits on the board edge: pin 1 mark only
