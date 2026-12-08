"""Projektbilder: PNG -> public/assets/projects/<name>-1600.webp und -800.webp, mittig auf ein Seitenverhältnis zugeschnitten.

Aufruf: py -3.12 tools/projimg.py <eingabe.png> <name> <breite:hoehe> [fokus_x=0.5] [fokus_y=0.5]
"""
import os
import sys
from PIL import Image

src, name, ratio = sys.argv[1], sys.argv[2], sys.argv[3]
fx = float(sys.argv[4]) if len(sys.argv) > 4 else 0.5
fy = float(sys.argv[5]) if len(sys.argv) > 5 else 0.5
rw, rh = (int(v) for v in ratio.split(':'))
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'public', 'assets', 'projects')
os.makedirs(out, exist_ok=True)
im = Image.open(src).convert('RGB')
target = rw / rh
if im.width / im.height > target:
    w = round(im.height * target)
    x = round((im.width - w) * fx)
    im = im.crop((x, 0, x + w, im.height))
else:
    h = round(im.width / target)
    y = round((im.height - h) * fy)
    im = im.crop((0, y, im.width, y + h))
for w in (1600, 800):
    im.resize((w, round(w / target)), Image.LANCZOS).save(os.path.join(out, f'{name}-{w}.webp'), quality=78, method=6)
print('IMG_OK', name)
