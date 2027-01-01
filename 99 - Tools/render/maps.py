"""Surface of a board for the photorealistic pictures, taken from the Gerber files that are ordered.

Black mask, finish OSP: bare copper without gold.

usage: python3 maps.py <gerber zip> <output folder> [capped]        capped: vias filled and plated over (ESC): no dimples
writes for the top (F) and the bottom (B): colour, roughness + metal, height (16 bit), and board.json with outline and holes.
"""
import json
import os
import re
import sys
import tempfile
import zipfile

import cv2
import numpy as np
from shapely.geometry import LineString, Point
from shapely.ops import polygonize, unary_union

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'board_audit'))
import gerber  # noqa: E402

PIXELS = 4300                                 # longest side of a map
MASK_ON_COPPER, MASK_ON_LAMINATE = (24, 25, 27), (11, 11, 12)      # black solder mask
BARE, TIN, LAMINATE, INK = (206, 132, 100), (205, 205, 202), (146, 134, 92), (240, 240, 235)


def rings(area):
    for g in getattr(area, 'geoms', [area]):
        if g.geom_type == 'Polygon' and not g.is_empty:
            yield g


class Canvas:
    """Draws shapely areas into images of the board."""

    def __init__(self, bounds):
        self.x0, self.y0, self.x1, self.y1 = bounds
        self.k = PIXELS / max(self.x1 - self.x0, self.y1 - self.y0)
        self.size = (round((self.y1 - self.y0) * self.k), round((self.x1 - self.x0) * self.k))

    def points(self, ring):
        c = np.asarray(ring.coords)[:, :2]
        return np.round(np.stack([(c[:, 0] - self.x0) * self.k, (self.y1 - c[:, 1]) * self.k], 1) * 16).astype(np.int32)

    def draw(self, areas):
        img = np.zeros(self.size, np.uint8)
        for area in areas:
            for p in rings(area):
                if p.interiors:
                    one = np.zeros(self.size, np.uint8) if p.area > 4 else None
                    if one is None:
                        x = [self.points(p.exterior)] + [self.points(i) for i in p.interiors]
                        cv2.fillPoly(img, x, 255, cv2.LINE_AA, 4)
                        continue
                    cv2.fillPoly(one, [self.points(p.exterior)] + [self.points(i) for i in p.interiors], 255, cv2.LINE_AA, 4)
                    img = np.maximum(img, one)
                else:
                    cv2.fillPoly(img, [self.points(p.exterior)], 255, cv2.LINE_AA, 4)
        return img.astype(np.float32) / 255


def blend(base, colour, amount):
    return base * (1 - amount[..., None]) + np.asarray(colour, np.float32) * amount[..., None]


def side(folder, name, cv, vias, capped, out, letter):
    """Colour, roughness, metal and height of one side."""
    read = lambda layer: [g for g, _ in gerber.read(os.path.join(folder, '%s-%s_%s.gbr' % (name, letter, layer)))]
    copper, opening, paste, ink = (cv.draw(read(x)) for x in ('Cu', 'Mask', 'Paste', 'Silkscreen'))
    blur = lambda img, mm: cv2.GaussianBlur(img, (0, 0), mm * cv.k)
    relief = blur(copper, .035)
    bare, solder = opening * copper, (paste > .5).astype(np.uint8) * (opening * copper > .5)
    dome = np.clip(cv2.distanceTransform(solder.astype(np.uint8), cv2.DIST_L2, 5) / cv.k / .16, 0, 1)
    dome = np.sqrt(1 - (1 - dome) ** 2)
    tin = blur(solder.astype(np.float32), .012)
    drill = np.zeros(cv.size, np.float32) if capped else blur(cv.draw([Point(p).buffer(.13) for p in vias]), .045)
    drill *= 1 - np.clip(opening, 0, 1)
    ink = ink * (1 - np.clip(opening, 0, 1))
    colour = np.empty(cv.size + (3,), np.float32)
    colour[:] = MASK_ON_LAMINATE
    colour = blend(colour, MASK_ON_COPPER, blur(copper, .02))
    colour *= (1 - .55 * drill)[..., None]
    colour = blend(colour, LAMINATE, opening * (1 - copper))
    colour = blend(colour, BARE, bare)
    colour = blend(colour, TIN, tin)
    colour = blend(colour, INK, ink)
    metal = np.maximum(.72 * bare, tin)
    rough = .27 * np.ones(cv.size, np.float32)
    for amount, value in ((opening * (1 - copper), .6), (bare, .24), (tin, .2), (ink, .55)):
        rough = rough * (1 - amount) + value * amount
    height = 20 + 32 * relief - 45 * drill                                    # micrometres
    height = height * (1 - opening) + (35 * copper) * opening + 55 * dome * (solder > 0) + 14 * blur(ink, .015)
    save = lambda kind, img: cv2.imwrite('%s/%s_%s.png' % (out, letter, kind), img)
    save('colour', np.clip(colour[..., ::-1], 0, 255).astype(np.uint8))
    save('surface', (np.stack([np.zeros(cv.size), metal, rough], 2) * 255).astype(np.uint8))      # R roughness, G metal
    save('height', np.clip(height / 150 * 65535, 0, 65535).astype(np.uint16))


def holes_of(path):
    """[(diameter, x1, y1, x2, y2)]: a slot has two different ends."""
    size, tool, res = {}, None, []
    for line in open(path):
        head = re.match(r'T(\d+)C([\d.]+)', line)
        ends = [(float(x), float(y)) for x, y in re.findall(r'X([-\d.]+)Y([-\d.]+)', line)]
        if head:
            size[head[1]] = float(head[2])
        elif re.fullmatch(r'T\d+\s*', line):
            tool = line.strip()[1:]
        elif ends:
            res.append((size[tool], *ends[0], *ends[-1]))
    return res


def main():
    package, out, capped = sys.argv[1], sys.argv[2], 'capped' in sys.argv[3:]
    name = os.path.basename(package).replace('_gerber.zip', '')
    os.makedirs(out, exist_ok=True)
    folder = tempfile.mkdtemp()
    zipfile.ZipFile(package).extractall(folder)
    path = lambda x: os.path.join(folder, name + '-' + x)
    edge = unary_union([LineString(a['points']) for g, a in gerber.read(path('Edge_Cuts.gbr')) if a['kind'] == 'line'])
    outline = max(polygonize(edge), key=lambda p: p.area)
    plated, plain = holes_of(path('PTH.drl')), holes_of(path('NPTH.drl'))
    vias = [h[1:3] for h in plated if h[0] < .45]
    cv = Canvas(outline.bounds)
    for letter in 'FB':
        side(folder, name, cv, vias, capped, out, letter)
    holes = [[*h, p] for group, p in ((plated, 1), (plain, 0)) for h in group if h[0] >= .45]
    json.dump({'name': name, 'bounds': outline.bounds, 'outline': list(outline.exterior.coords), 'holes': holes}, open(out + '/board.json', 'w'))
    print(name, 'maps %d x %d' % cv.size[::-1], 'holes', len(holes), 'vias', len(vias))


if __name__ == '__main__':
    main()
