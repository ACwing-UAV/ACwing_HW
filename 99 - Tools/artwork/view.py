"""Quick picture of the artwork from its shapes, without KiCad: view(art, side, pixels per mm, parts)."""
from PIL import Image, ImageDraw
from shapely import affinity

from art import parts_of

BLUE, LIGHT, GOLD, WHITE = (38, 58, 170), (58, 80, 196), (222, 184, 66), (246, 247, 250)


def view(a, side, scale=20, parts=False, back=(236, 238, 242), free=False):
    k, b = scale * 2, a.b
    w, h = int((b.w + 2) * k), int((b.h + 2) * k)
    im = Image.new('RGB', (w, h), back)
    d = ImageDraw.Draw(im)

    def fill(g, c):
        g = affinity.scale(g, -1, 1, origin=(0, 0)) if side == 'B' else g
        for p in parts_of(g):
            q = [[(w / 2 + x * k, h / 2 - y * k) for x, y in r.coords] for r in [p.exterior, *p.interiors]]
            if len(q) > 1:
                m = Image.new('1', (w, h))
                e = ImageDraw.Draw(m)
                e.polygon(q[0], fill=1)
                for r in q[1:]:
                    e.polygon(r, fill=0)
                im.paste(c, (0, 0), m)
            else:
                d.polygon(q[0], fill=c)
    fill(b.outline, BLUE)
    fill(b.ground[side], LIGHT)
    for _, g in b.tracks[side]:
        fill(g, LIGHT)
    if free:
        fill(a.block[side].intersection(b.outline), (150, 60, 60))
    fill(a.open[side], GOLD)
    for g in a.gold[side]:
        fill(g, GOLD)
    for g in a.ink[side]:
        fill(g, WHITE)
    fill(a.drill, (24, 30, 80))
    for p in b.parts.values():
        for q in p.pads:
            if q.drill > 1:
                fill(q.area.centroid.buffer(q.drill / 2), back)
        if parts and p.side == side and p.ref[0] != 'H' and p.ref[:2] != 'TP' and p.ref[:3] != 'FID':
            fill(p.body, (225, 225, 220) if p.ref[0] in 'J' or p.ref[:3] in ('ANT', 'LED') else (52, 52, 56) if p.ref[0] not in 'CRL' else (120, 100, 90))
    return im.resize((w // 2, h // 2), Image.LANCZOS)
