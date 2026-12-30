from PIL import Image
im = Image.open('/tmp/escm_build/pics/rt.png'); w, h = im.size
for n, b in (('F', (90, 70, w // 2, h // 2)), ('B', (w // 2 + 80, 70, w, h // 2))): c = im.crop(b); c.resize((1500, int(1500 * c.size[1] / c.size[0]))).save('/tmp/escm_build/pics/rt_%s.png' % n)
