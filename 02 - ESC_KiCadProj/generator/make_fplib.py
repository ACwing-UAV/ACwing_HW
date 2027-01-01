"""Builds ACwing_ESC.pretty: copies from the FC library and the KiCad library, own land patterns for the power parts.

usage: make_fplib.py <project dir> <repository root> <KiCad footprint library>
"""
import glob, os, re, shutil, sys
import design as d
OUT, ROOT, KLIB = sys.argv[1:4]; LIB = os.path.join(OUT, 'ACwing_ESC.pretty'); FC = os.path.join(ROOT, '90 - Archive/FC_B_KiCadProj'); os.makedirs(LIB, exist_ok=True)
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
    return '  (fp_poly (pts (xy %g %g) (xy %g %g) (xy %g %g)) (stroke (width 0) (type solid)) (fill solid) (layer "F.Fab"))' % (x, y, x - 1.6 * s, y - s, x - 1.6 * s, y + s)


def quad(name, descr, n, pitch, c, l, w, ep, model):
    """Four-sided package, pin 1 at the top left, counter-clockwise. c = pad centre, l x w = pad."""
    s = n // 4; a = (s - 1) * pitch / 2; it = []
    for i in range(s):
        q = -a + i * pitch
        e = 0; m, k = c + e / 2, l - e                  # corner pads shorter: solder mask web between the two sides
        it += [pad(i + 1, -m, q, k, w), pad(s + i + 1, q, m, w, k), pad(2 * s + i + 1, m, -q, k, w), pad(3 * s + i + 1, -q, -m, w, k)]
    if ep:
        it.append(pad(n + 1, 0, 0, ep, ep, '"F.Cu" "F.Mask"', ' (zone_connect 2)', 'rect')); k = ep / 2
        it += [pad('', sx * k / 2, sy * k / 2, k - .22, k - .22, '"F.Paste"') for sx in (-1, 1) for sy in (-1, 1)]
    e = c + l / 2 + .2
    write(name, descr, it + [tri(-e - .02, -a)], (2.07, 2.07), model, -.001 if pitch < .45 else .02)


def fet():
    """TDSON-8 FL, lands and stencil of the Infineon drawing Z8B000193699 rev 03 (figures 1 and 2), leads at the bottom, both ends 0.1 mm shorter (grommets and ceramics; the metal ends at 3.21 mm at most). Pins 1-3 = one land in three pieces (the source metal is one piece below the body)."""
    solid = ' (zone_connect 2)'; x = (-2.315, -1.26, .01, .885)
    it = [pad(i + 1, (x[i] - (.01 if i else 0) + x[i + 1]) / 2, 2.725, x[i + 1] - x[i] + (.01 if i else 0), 1.0, '"F.Cu" "F.Mask"', solid, 'rect') for i in range(3)] + [pad(4, 1.905, 2.725, .5, 1.0, '"F.Cu" "F.Mask"', '', 'rect'), pad(5, 0, -1.0, 4.41, 4.45, '"F.Cu" "F.Mask"', solid, 'rect')]
    win = lambda x, y, w, h: pad('', x, y, w, h, '"F.Paste"', shape='rect')
    it += [win(sx * .85, y, 1.5, 1.5) for sx in (-1, 1) for y in (-1.5, .2)] + [win(q, -2.85, .5, .65) for q in (-1.905, -.635, .635, 1.905)]
    it += [win(q, 2.5, .9, .45) for q in (-1.815, -.715, .385)] + [win(q, 3.05, .4, .25) for q in (-1.905, -.635, .635)] + [win(1.905, 2.5, .4, .45), win(1.905, 3.05, .4, .25)]
    write('PG-TDSON-8', 'Infineon PG-TDSON-8 FL: pins 1-3 source (one land), 4 gate, tab 5 drain with bars to 2.7 mm at both sides. ISC009N06NM6 (PG-TDSON-8-U04, same lands and paste), BSC016N06NS, BSC010N04LS6. Lands and paste: drawing Z8B000193699 rev 03, figure 2', it, (2.75, 3.22), 'PG-TDSON-8')
def shunt():
    write('R_Shunt_2512_CSS2H', 'Yezhan ASR-S-3-0.2F, 0.2 mOhm, 6.3 x 3.1 mm, 2.1 mm high at most; lands of its data sheet: 7.0 outside, 1.8 x 3.4, gap 3.4 mm (Bourns CSS2H-2512R: the same)', [pad(1, -2.6, 0, 1.8, 3.4, shape='rect', extra=' (zone_connect 2)'), pad(2, 2.6, 0, 1.8, 3.4, shape='rect', extra=' (zone_connect 2)')], (3.6, 1.8), 'R_Shunt_2512_CSS2H', -.001)
def windows(length, pane=1.1, gap=.35):
    """Centres of the paste windows along one side and their size: about 60 % of the pad, 0.15 mm inside its edge."""
    n = max(1, round((length - .3 + gap) / (pane + gap))); size = round((length - .3 - gap * (n - 1)) / n, 3)
    return [round((k - (n - 1) / 2) * (size + gap), 4) for k in range(n)], size
def wire(w, h):
    (xs, a), (ys, b) = windows(w), windows(h)
    tin = [pad('', x, y, a, b, '"F.Paste"', shape='rect') for x in xs for y in ys]
    write('WirePad_%gx%gmm' % (w, h), 'Solder pad for a wire, tinned with paste in windows: the finish is OSP', [pad(1, 0, 0, w, h, '"F.Cu" "F.Mask"', ' (zone_connect 2)')] + tin, (w / 2 + .1, h / 2 + .1), margin=-.001 if h > 5 else None, attr='smd exclude_from_pos_files exclude_from_bom')
fet(); shunt(); wire(3.1, 7); wire(3.3, 3.2)
write('TestPoint_Pad_D1.0mm', 'Test pad 1.0 mm, tinned with paste: the finish is OSP', [pad(1, 0, 0, 1, 1, '"F.Cu" "F.Mask"', shape='circle'), pad('', 0, 0, .65, .65, '"F.Paste"', shape='circle')], (.6, .6), margin=-.106, attr='smd exclude_from_pos_files exclude_from_bom')
open(os.path.join(LIB, 'MountingHole_4.0mm_M3_Grommet.kicad_mod'), 'w').write(open(os.path.join(FC, 'ACwing.pretty', 'MountingHole_4.0mm_M3_Grommet.kicad_mod')).read().replace('(end 4 0)', '(end 3.4 0)').replace('8 mm keep-out', '3.4 mm radius keep-out'))
quad('QFN-28-1EP_4x4mm_P0.4mm', 'AT32F421 QFN28, 4 x 4 x 0.75 mm, 0.4 mm pitch, lead 0.2 x 0.4 mm, exposed pad 2.4 mm = ground, vias filled and capped, paste on two thirds; courtyard = body + 0.07 mm, lands reach 2.25 mm', 28, .4, 1.9, .7, .2, 2.4, 'QFN-28_4x4mm')
quad('VQFN-24-1EP_4x4mm_P0.5mm', 'TI RGE VQFN24, 4 x 4 x 1 mm, 0.5 mm pitch, exposed pad 2.45 mm = ground, vias filled and capped, paste on two thirds; courtyard = body + 0.07 mm, lands reach 2.25 mm', 24, .5, 1.9, .7, .24, 2.45, 'VQFN-24_4x4mm')
GEN = {'MountingHole_4.0mm_M3_Grommet', 'PG-TDSON-8', 'R_Shunt_2512_CSS2H', 'WirePad_3.1x7mm', 'WirePad_3.3x3.2mm', 'TestPoint_Pad_D1.0mm', 'QFN-28-1EP_4x4mm_P0.4mm', 'VQFN-24-1EP_4x4mm_P0.5mm'}
NEW = {}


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
        t = strip(t, ('fp_line', 'fp_arc', 'fp_poly', 'fp_circle', 'fp_rect', 'fp_text user')); t = re.sub(r'"?F\.SilkS"?', '"F.Fab"', t)
        for m in re.findall(r'\$\{KIPRJMOD\}/3d/([^"]+)', t): shutil.copy(os.path.join(FC, '3d', m), os.path.join(OUT, '3d', m))
    if fp == 'C_0805_2012Metric': t = re.sub(r'\(fp_(line|rect|poly).*?\n\t\)', lambda m: '' if 'CrtYd' in m[0] else m[0], t, flags=re.S); t = t[:t.rindex(')')] + '\t(fp_rect (start -1.65 -0.86) (end 1.65 0.86) (stroke (width 0.05) (type solid)) (fill none) (layer "F.CrtYd"))\n)\n'   # rows of capacitors 1.75 mm apart
    if fp == 'C_0402_1005Metric': t = re.sub(r'\(at (-?)0\.48 0\)(\s*)\(size 0\.56 0\.62\)', r'(at \g<1>0.51 0)\2(size 0.54 0.62)', t)      # C 0402 land: gap 0.48 mm like the resistors, one gate or phase track fits between the pads
    if fp == 'R_Array_Convex_4x0402':                                                  # narrower pads: 0.15 mm mask between them
        t = re.sub(r'\(at (-?)0\.5 (-?)0\.75\) \(size 0\.5 0\.4\)', r'(at \g<1>0.5 \g<2>0.765) (size 0.5 0.35)', t); t = re.sub(r'\(at (-?)0\.5 (-?)0\.25\) \(size 0\.5 0\.3\)', r'(at \g<1>0.5 \g<2>0.25) (size 0.5 0.28)', t); t = t.replace('(attr smd)', '(solder_mask_margin -0.001) (attr smd)', 1)
    if fp in ('C_0402_1005Metric', 'R_0402_1005Metric'): t = t.replace('(attr smd)', '(solder_mask_margin 0.01) (attr smd)', 1)      # JLCPCB, 2 oz outside: 0.20 mm of solder mask between two openings
    if fp == 'TSSOP-8_4.4x3mm_P0.65mm': t = t.replace('(attr smd)', '(solder_mask_margin 0.02) (attr smd)', 1)
    if fp[:2] in ('C_', 'R_', 'L_', 'D_', 'SO'):                                        # dense board: courtyard = land or body + 0.10 mm (parts 0.20 mm apart)
        n = [[float(x) for x in re.search(r'\(at ([-\d. ]+)\)', q)[1].split()[:2] + re.search(r'\(size ([-\d. ]+)\)', q)[1].split()] for q in t.replace('\n', ' ').split('(pad ')[1:] if 'Cu' in q]; body = {'SOT-23-6': (.8, 1.45), 'D_SOD-123F': (1.4, .9), 'D_SMB': (2.3, 1.97), 'L_Bourns-SRN4018': (2, 2)}.get(fp, (0, 0))
        w, h = max([abs(a) + c / 2 for a, _, c, _ in n] + [body[0] ]) + .1, max([abs(b) + e / 2 for _, b, _, e in n] + [body[1] ]) + .1
        t = strip(t, ('fp_line', 'fp_rect', 'fp_poly', 'fp_circle'), ('CrtYd',)); t = t[:t.rindex(')')] + '(fp_rect (start %.3f %.3f) (end %.3f %.3f) (stroke (width 0.05) (type solid)) (fill none) (layer "F.CrtYd"))\n)\n' % (-w, -h, w, h)
    if fp == 'D_SMB': t = re.sub(r'(\(pad "?[12]"? smd rect )', r'\1', t); t = re.sub(r'(\(pad "?[12]"? smd rect \(at [^)]*\) \(size [^)]*\) \(layers [^)]*\))', r'\1 (zone_connect 2)', t)      # surge diode: solid to the pours
    if fp[:3] == 'JST':                                                                 # courtyard along pads and body, so that the grommet beside the corner fits
        t = strip(t, ('fp_line', 'fp_rect', 'fp_poly'), ('CrtYd',)); t = t[:t.rindex(')')] + '(fp_poly (pts (xy -3.95 -2.9) (xy 3.95 -2.9) (xy 3.95 -1.5) (xy 5.1 -1.5) (xy 5.1 .85) (xy 5.5 .85) (xy 5.5 2.9) (xy -5.5 2.9) (xy -5.5 .85) (xy -5.1 .85) (xy -5.1 -1.5) (xy -3.95 -1.5)) (stroke (width 0.05) (type solid)) (fill none) (layer "F.CrtYd"))\n)\n'
    open(dst, 'w').write(t); print(fp, src.split('/')[-2])
