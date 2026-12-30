# ACwing GPS rev B: compose the KiCad 10 raytraced renders into ACwing_GPS_B_pcb.png and ACwing_GPS_B_3D.png
# (same layout as tools/outputs/compose_board_renders.py).   python3 compose_b.py <render dir> <docs dir>
import sys
from PIL import Image, ImageDraw, ImageFont
F = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
R, D = sys.argv[1].rstrip('/') + '/', sys.argv[2].rstrip('/') + '/'
def load(p, size):
    im = Image.open(p).convert('RGBA')
    bg = Image.new('RGBA', im.size, (255, 255, 255, 255)); bg.alpha_composite(im)
    a = im.split()[3].point(lambda v: 255 if v > 20 else 0); bb = a.getbbox()
    m = 12; bb = (max(0, bb[0] - m), max(0, bb[1] - m), min(im.width, bb[2] + m), min(im.height, bb[3] + m))
    c = bg.crop(bb).convert('RGB'); c.thumbnail((size, size), Image.LANCZOS); return c
def panel(W, H, items, title=None, top=0):
    out = Image.new('RGB', (W, H), 'white'); d = ImageDraw.Draw(out)
    fnt = ImageFont.truetype(F, 22); tf = ImageFont.truetype(F, 26)
    if title:
        d.text((20, 12), title, fill='black', font=tf)
    n = len(items); cw = W // n
    for k, (im, cap) in enumerate(items):
        x = k * cw + (cw - im.width) // 2; y = top + (H - top - 50 - im.height) // 2
        out.paste(im, (x, y)); tw = d.textlength(cap, font=fnt); d.text((k * cw + (cw - tw) / 2, H - 42), cap, fill=(60, 60, 60), font=fnt)
    return out
n = 'ACwing_GPS_B'
panel(1900, 1030, [(load(R + n + '_top.png', 920), 'Top'), (load(R + n + '_bot.png', 920), 'Bottom (seen from below)')],
      title='ACwing GPS rev B', top=55).save(D + n + '_pcb.png', optimize=True)
panel(1920, 680, [(load(R + n + '_top.png', 610), 'Top'), (load(R + n + '_iso.png', 610), 'Isometric'),
                  (load(R + n + '_bot.png', 610), 'Bottom')]).save(D + n + '_3D.png', optimize=True)
print('composed', n)
