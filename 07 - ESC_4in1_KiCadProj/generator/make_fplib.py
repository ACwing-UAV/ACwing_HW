"""Builds ACwing_ESC4in1.pretty: copies from the FC library and the KiCad library, own land patterns for the power parts.

usage: make_fplib.py <project dir> <repository root> <KiCad footprint library>
"""
import glob, os, re, shutil, sys
import design as d
OUT, ROOT, KLIB = sys.argv[1:4]; LIB = os.path.join(OUT, 'ACwing_ESC4in1.pretty'); FC = os.path.join(ROOT, '05 - FC_B_KiCadProj'); os.makedirs(LIB, exist_ok=True)
F3 = '"F.Cu" "F.Mask" "F.Paste"'


def pad(n, x, y, w, h, layers=F3, extra='', shape='roundrect'):
    return '  (pad "%s" smd %s (at %g %g) (size %g %g) (layers %s)%s%s)' % (n, shape, x, y, w, h, layers, ' (roundrect_rratio %.3f)' % min(.25, .12 / min(w, h)) if shape == 'roundrect' else '', extra)


def write(name, descr, items, court, model=None, margin=None, attr='smd', rot=(0, 0, 0)):
    x, y = court
    t = ['(footprint "%s" (version 20240108) (generator "acwing") (layer "F.Cu")' % name, '  (descr "%s")' % descr] + (['  (solder_mask_margin %g)' % margin] if margin is not None else []) + ['  (attr %s)' % attr,
         '  (fp_text reference "REF**" (at 0 %g) (layer "F.Fab") hide (effects (font (size 1 1) (thickness 0.15))))' % (-y - 1), '  (fp_text value "%s" (at 0 %g) (layer "F.Fab") hide (effects (font (size 1 1) (thickness 0.15))))' % (name, y + 1),
         '  (fp_rect (start %g %g) (end %g %g) (stroke (width 0.05) (type solid)) (fill none) (layer "F.CrtYd"))' % (-x, -y, x, y)] + items
    if model: t.append('  (model "${KIPRJMOD}/3d/%s.step" (offset (xyz 0 0 0)) (scale (xyz 1 1 1)) (rotate (xyz %g %g %g)))' % (model, *rot))
    open(os.path.join(LIB, name + '.kicad_mod'), 'w').write('\n'.join(t) + '\n)\n')


def tri(x, y, s=.3):
    """Pin 1 mark: small triangle that points to the pin (at the left of it)."""
    return '  (fp_poly (pts (xy %g %g) (xy %g %g) (xy %g %g)) (stroke (width 0) (type solid)) (fill solid) (layer "F.SilkS"))' % (x, y, x - 1.6 * s, y - s, x - 1.6 * s, y + s)


def quad(name, descr, n, pitch, c, l, w, ep, model):
    """Four-sided package, pin 1 at the top left, counter-clockwise. c = pad centre, l x w = pad."""
    s = n // 4; a = (s - 1) * pitch / 2; it = []
    for i in range(s):
        q = -a + i * pitch
        e = .1 if s == 7 and i in (0, 6) else 0; m, k = c + e / 2, l - e                  # corner pads shorter: solder mask web between the two sides
        it += [pad(i + 1, -m, q, k, w), pad(s + i + 1, q, m, w, k), pad(2 * s + i + 1, m, -q, k, w), pad(3 * s + i + 1, -q, -m, w, k)]
    if ep:
        it.append(pad(n + 1, 0, 0, ep, ep, '"F.Cu" "F.Mask"', ' (zone_connect 2)', 'rect')); k = ep / 2
        it += [pad('', sx * k / 2, sy * k / 2, k - .35, k - .35, '"F.Paste"') for sx in (-1, 1) for sy in (-1, 1)]
    e = c + l / 2 + .2
    write(name, descr, it + [tri(-e - .02, -a)], (e, e), model, .03)


own = {}
def fet():
    it = [pad(i + 1, -1.905 + 1.27 * i, 2.65, .72, 1.1, extra=' (zone_connect 2)' if i < 3 else '') for i in range(4)] + [pad(5, 0, -.83, 4.4, 4.66, '"F.Cu" "F.Mask"', ' (zone_connect 2)', 'rect')]
    it += [pad('', sx * 1.05, y, 1.75, 1.2, '"F.Paste"') for sx in (-1, 1) for y in (-2.35, -.85, .65)]
    write('ST_PowerFLAT_5x6', 'ST PowerFLAT 5x6 (types B, C, R): pins 1-3 source, 4 gate, tab 5 drain. Land for STL160N6LF7, STL320N4LF8, STL42P4LLF6; compare with the ST drawing before ordering', it, (2.62, 3.35), 'ST_PowerFLAT_5x6')
def shunt():
    write('R_Shunt_2512_CSS2H', 'Bourns CSS2H-2512R, 0.3 mOhm, 6.35 x 3.05 mm, pads 1.8 x 3.4 mm', [pad(1, -2.575, 0, 1.8, 3.4, shape='rect', extra=' (zone_connect 2)'), pad(2, 2.575, 0, 1.8, 3.4, shape='rect', extra=' (zone_connect 2)')], (3.55, 1.72), 'R_Shunt_2512_CSS2H')
def wire(w, h):
    write('WirePad_%gx%gmm' % (w, h), 'Solder pad for a wire, no paste', [pad(1, 0, 0, w, h, '"F.Cu" "F.Mask"', ' (zone_connect 2)')], (w / 2 + .1, h / 2 + .1), attr='smd exclude_from_pos_files exclude_from_bom')
def coil():
    write('L_Coilcraft_LPS4018', 'Coilcraft LPS4018, 3.9 x 3.9 x 1.7 mm', [pad(i + 1, x, 0, 1.3, 3.9) for i, x in enumerate((-1.45, 1.45))], (2.25, 2.1), 'L_Coilcraft_LPS4018')
coil(); fet(); shunt(); wire(4.4, 2.5); wire(6, 3.4); wire(6, 6.8)
quad('ST_UFQFPN-28_4x4mm_P0.5mm', 'ST UFQFPN28, 4 x 4 x 0.55 mm, no exposed pad', 28, .5, 1.975, .55, .25, 0, 'ST_UFQFPN-28_4x4mm')
quad('ST_VFQFPN-24-1EP_4x4mm_P0.5mm_EP2.7x2.7mm', 'ST VFQFPN24, 4 x 4 x 1 mm, exposed pad 2.7 mm = ground', 24, .5, 1.95, .7, .27, 2.6, 'ST_VFQFPN-24_4x4mm')
GEN = {'L_Coilcraft_LPS4018', 'ST_PowerFLAT_5x6', 'R_Shunt_2512_CSS2H', 'WirePad_4.4x2.5mm', 'WirePad_6x3.4mm', 'WirePad_6x6.8mm', 'ST_UFQFPN-28_4x4mm_P0.5mm', 'ST_VFQFPN-24-1EP_4x4mm_P0.5mm_EP2.7x2.7mm'}
NEW = {'MSOP-8_3x3mm_P0.65mm': 'MSOP-8_3x3mm', 'DFN-10-1EP_3x3mm_P0.5mm_EP1.65x2.38mm': 'DFN-10_3x3mm', 'D_SMB': 'D_SMB', 'D_SOD-523': 'D_SOD-523', 'D_SOD-323': 'D_SOD-323'}


def strip(t, kinds, layers=('SilkS',)):
    for s in kinds:
        i = 0
        while (i := t.find('(' + s, i)) >= 0:
            k, e = 0, i
            while True:
                k += (t[e] == '(') - (t[e] == ')'); e += 1
                if k == 0: break
            t, i = (t[:i] + t[e:], i) if any('.' + l in t[i:e] for l in layers) else (t, e)
    return t


for fp in sorted({p['fp'] for p in d.PARTS.values()} - GEN):
    dst = os.path.join(LIB, fp + '.kicad_mod'); src = os.path.join(FC, 'ACwing.pretty', fp + '.kicad_mod')
    if not os.path.exists(src): src = glob.glob(os.path.join(KLIB, '*.pretty', fp + '.kicad_mod'))[0]
    t = open(src).read()
    if fp in NEW:
        t = strip(t, ('fp_line', 'fp_arc', 'fp_poly', 'fp_circle', 'model', 'fp_text user')); i = t.index('(model') if '(model' in t else t.rindex(')')
        t = t[:i].rstrip() + '\n  (model "${KIPRJMOD}/3d/%s.step" (offset (xyz 0 0 0)) (scale (xyz 1 1 1)) (rotate (xyz 0 0 0)))\n)\n' % NEW[fp]
        if fp[:3] in ('DFN', 'MSO'): t = t.replace('(attr smd)', '(solder_mask_margin 0.03) (attr smd)', 1); t = t[:t.rindex(')')] + (tri(-2.05, -1, .2) if fp[0] == 'D' else tri(-3.05, -.975)) + '\n)\n'
    else:
        t = strip(t, ('fp_line', 'fp_arc', 'fp_poly', 'fp_circle', 'fp_rect')) if fp[0] in 'RCLTD' else t
        for m in re.findall(r'\$\{KIPRJMOD\}/3d/([^"]+)', t): shutil.copy(os.path.join(FC, '3d', m), os.path.join(OUT, '3d', m))
    if fp == 'C_0805_2012Metric': t = re.sub(r'\(fp_(line|rect|poly).*?\n\t\)', lambda m: '' if 'CrtYd' in m[0] else m[0], t, flags=re.S); t = t[:t.rindex(')')] + '\t(fp_rect (start -1.65 -0.86) (end 1.65 0.86) (stroke (width 0.05) (type solid)) (fill none) (layer "F.CrtYd"))\n)\n'   # rows of capacitors 1.75 mm apart
    open(dst, 'w').write(t); print(fp, src.split('/')[-2])
