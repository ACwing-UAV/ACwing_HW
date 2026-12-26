"""Simple STEP models of the packages without a library model. usage: python models.py <out dir>"""
import sys
from build123d import *
OUT = sys.argv[1]
BLACK, TIN, GREY, COPPER = Color(.06, .06, .07), Color(.82, .82, .84), Color(.2, .2, .22), Color(.72, .45, .28)
def b(w, d, h, x=0, y=0, z=0, c=BLACK, r=0):
    s = Pos(x, y, z + h / 2) * Box(w, d, h)
    if r: s = fillet(s.edges().filter_by(Axis.Z), r)
    s = Solid(s.solids()[0].wrapped) if hasattr(s, 'solids') else s; s.color = c; return s
def dot(x, y, z, r=.2): s = Pos(x, y, z) * Cylinder(r, .02); s = Solid(s.solids()[0].wrapped); s.color = Color(.75, .75, .78); return s
def save(n, parts): export_step(Compound(label=n, children=parts), '%s/%s.step' % (OUT, n)); print(n)
# PowerFLAT 5x6 (y up here = -y of the footprint): drain on top, sources and gate below
save('ST_PowerFLAT_5x6', [b(4.9, 5.75, .85, z=.1)] + [b(.4, .7, .25, x=-1.905 + 1.27 * i, y=-2.68, z=0, c=TIN) for i in range(4)] + [b(.4, .5, .25, x=-1.905 + 1.27 * i, y=2.78, z=0, c=TIN) for i in range(4)] + [b(4.2, 3.6, .1, y=.7, c=TIN), dot(-1.9, -2.3, .96)])
def qfn(n, count, size, h, ep=0):
    s = count // 4; a = (s - 1) * .25; e = size / 2 - .19; p = [b(size, size, h, z=.02)]
    for i in range(s):
        q = -a + .5 * i; p += [b(.42, .25, .2, x=-e, y=q, c=TIN), b(.42, .25, .2, x=e, y=q, c=TIN), b(.25, .42, .2, x=q, y=-e, c=TIN), b(.25, .42, .2, x=q, y=e, c=TIN)]
    save(n, p + [dot(-size / 2 + .55, size / 2 - .55, h + .02)] + ([b(ep, ep, .03, c=TIN)] if ep else []))
qfn('ST_UFQFPN-28_4x4mm', 28, 4, .55); qfn('ST_VFQFPN-24_4x4mm', 24, 4, .9, 2.7)
save('DFN-10_3x3mm', [b(3, 3, .75, z=.02), dot(-1.05, 1.05, .77)] + [b(.42, .23, .2, x=s * 1.31, y=-1 + .5 * i, c=TIN) for i in range(5) for s in (-1, 1)])
save('MSOP-8_3x3mm', [b(3, 3, .85, z=.12), dot(-1, 1, .97)] + [b(.95, .3, .15, x=s * 1.98, y=-.975 + .65 * i, c=TIN) for i in range(4) for s in (-1, 1)])
save('R_Shunt_2512_CSS2H', [b(1.7, 3.05, .8, x=s * 2.32, c=TIN) for s in (-1, 1)] + [b(3.0, 3.0, .6, z=.12, c=GREY)])
save('L_Coilcraft_LPS4018', [b(3.9, 3.9, 1.6, z=.1, c=GREY, r=.6)] + [b(1.1, 3.4, .25, x=s * 1.4, c=TIN) for s in (-1, 1)])
save('D_SMB', [b(4.4, 3.6, 2.1, z=.15), b(.6, 3.62, .02, x=-1.6, z=2.25, c=Color(.75, .75, .78))] + [b(1.1, 2.0, .2, x=s * 2.25, c=TIN) for s in (-1, 1)])
save('D_SOD-523', [b(1.2, .8, .6, z=.05), b(.2, .81, .02, x=-.4, z=.65, c=Color(.75, .75, .78))] + [b(.35, .3, .15, x=s * .7, c=TIN) for s in (-1, 1)])
save('D_SOD-323', [b(1.75, 1.3, .9, z=.05), b(.3, 1.31, .02, x=-.55, z=.95, c=Color(.75, .75, .78))] + [b(.45, .3, .15, x=s * 1.08, c=TIN) for s in (-1, 1)])
