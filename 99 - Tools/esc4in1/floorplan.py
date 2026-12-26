"""Block floor plan of the ACwing ESC 4-in-1, top view, FC coordinates (u right, v front, origin at the centre). Checks overlaps and keep-outs.

It proves that the parts fit, it is not a placement: sizes are body plus assembly margin, passives go on the bottom.
"""
import sys
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyBboxPatch, Rectangle

HALF, HOLE, HOLE_R = 27.5, 22.5, 3.9            # board, M3 holes, copper-free radius (same rule as the FC)
ANTENNA = (-27.5, -14.0, -24.9, 6.0)            # Bluetooth antenna of the FC above: nothing here
COL = {'fet': '#2f6fb3', 'pad': '#d9a441', 'mcu': '#4b9b6e', 'drv': '#7d62b3', 'pwr': '#b3543f', 'con': '#8a8f98'}
parts = []                                      # name, kind, u, v, width, height


def add(name, kind, u, v, w, h):
    parts.append((name, kind, u, v, w, h))


for edge, first in ((+1, 1), (-1, 3)):          # two channels on the front edge, two on the rear edge
    for ch in range(2):
        for ph in range(3):
            u = (ch - 0.5) * 18.2 + (ph - 1) * 5.9
            add('ABC'[ph], 'pad', u, edge * 25.6, 4.6, 3.0)
            add('H', 'fet', u, edge * 20.4, 5.5, 6.5)
            add('L', 'fet', u, edge * 13.7, 5.5, 6.5)
        add('MCU %d' % (first + ch), 'mcu', (ch - 0.5) * 18.2 - 4.0, edge * 6.6, 6.0, 6.0)
        add('DRV %d' % (first + ch), 'drv', (ch - 0.5) * 18.2 + 3.2, edge * 6.6, 5.2, 5.2)
add('BAT +', 'pad', 23.3, 12.4, 7.6, 8.0)
add('BAT -', 'pad', 23.3, 3.4, 7.6, 8.0)
add('C +', 'pad', 23.3, -5.2, 7.6, 5.0)
add('C -', 'pad', 23.3, -11.2, 7.6, 5.0)
add('SHUNT', 'pwr', 14.6, 0.0, 7.2, 6.6)
add('SENSE', 'pwr', 8.2, 0.0, 5.2, 3.6)
add('TVS', 'pwr', 2.7, 0.0, 5.2, 6.4)
add('3.3 V', 'pwr', -7.2, 0.0, 14.0, 6.4)
add('LINK 8p', 'con', -22.8, 12.4, 8.0, 11.2)


def box(p):
    return p[2] - p[4] / 2, p[3] - p[5] / 2, p[2] + p[4] / 2, p[3] + p[5] / 2


def hit(a, b):
    return a[0] < b[2] - 1e-9 and b[0] < a[2] - 1e-9 and a[1] < b[3] - 1e-9 and b[1] < a[3] - 1e-9


bad = []
for i, p in enumerate(parts):
    b = box(p)
    if min(b[:2]) < -HALF or max(b[2:]) > HALF:
        bad.append('%s over the board edge' % p[0])
    if hit(b, ANTENNA):
        bad.append('%s in the antenna area' % p[0])
    for cu in (-HOLE, HOLE):
        for cv in (-HOLE, HOLE):
            du, dv = max(b[0] - cu, 0, cu - b[2]), max(b[1] - cv, 0, cv - b[3])
            if (du * du + dv * dv) ** 0.5 < HOLE_R:
                bad.append('%s %.1f mm from the hole (%g, %g)' % (p[0], (du * du + dv * dv) ** 0.5, cu, cv))
    bad += ['%s (%.1f, %.1f) over %s (%.1f, %.1f)' % (*p[:1], *p[2:4], q[0], *q[2:4]) for q in parts[i + 1:] if hit(b, box(q))]
area = sum(p[4] * p[5] for p in parts)
print('parts %d, %.0f mm2 = %.0f %% of the top side; problems: %s' % (len(parts), area, 100 * area / (4 * HALF * HALF), bad or 'none'))

if len(sys.argv) > 1:
    fig, ax = plt.subplots(figsize=(7, 7.6))
    ax.add_patch(FancyBboxPatch((-HALF + 3.5, -HALF + 3.5), 2 * HALF - 7, 2 * HALF - 7, boxstyle='round,pad=3.5', fc='#eef2f7', ec='#1c2733', lw=1.6))
    ax.add_patch(Rectangle(ANTENNA[:2], ANTENNA[2] - ANTENNA[0], ANTENNA[3] - ANTENNA[1], fc='none', ec='#c0392b', hatch='////', lw=1))
    for cu in (-HOLE, HOLE):
        for cv in (-HOLE, HOLE):
            ax.add_patch(Circle((cu, cv), HOLE_R, fc='none', ec='#8a8f98', ls='--'))
            ax.add_patch(Circle((cu, cv), 2.0, fc='white', ec='#1c2733'))
    for name, kind, u, v, w, h in parts:
        ax.add_patch(Rectangle((u - w / 2, v - h / 2), w, h, fc=COL[kind], ec='white', lw=1))
        ax.text(u, v, name.replace(' ', '\n', 1) if kind in ('mcu', 'drv', 'con') else name, color='white', ha='center', va='center', fontsize=8 if name == 'SENSE' else 10, weight='bold')
    for u, v, t in ((-9.1, 29.0, 'motor 4'), (9.1, 29.0, 'motor 2'), (-9.1, -30.2, 'motor 3'), (9.1, -30.2, 'motor 1')):
        ax.text(u, v, t, ha='center', fontsize=11)
    ax.text(0, 32.2, 'FRONT', ha='center', fontsize=12, weight='bold')
    ax.text(-28.4, -4, 'FC antenna: keep empty', rotation=90, ha='right', va='center', fontsize=9, color='#c0392b')
    ax.set_xlim(-32, 30)
    ax.set_ylim(-33, 35)
    ax.set_aspect('equal')
    ax.axis('off')
    fig.savefig(sys.argv[1], dpi=170, bbox_inches='tight')
sys.exit(1 if bad else 0)
