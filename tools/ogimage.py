"""Link-Vorschau 1200 × 630: Render rechts, links dunkler Verlauf mit Wortmarke und Titel.

Aufruf: py -3.12 tools/ogimage.py [render.png]   → img/og-image.jpg
"""
import os
import sys

from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from decals import ORANGE, WEISS, font, spaced, wordmark  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H = 1200, 630
NAVY = (8, 12, 19)

src = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, '_render', 'bau_v3', '0096.png')
if not os.path.exists(src):
    src = os.path.join(ROOT, '_render', 'bau_v2', '0096.png')
im = Image.open(src).convert('RGB')
# auf 1200 × 630 füllen, Gebäude leicht nach rechts
scale = max(W / im.width, H / im.height) * 1.17  # etwas näher, Turm rückt nach rechts
im = im.resize((round(im.width * scale), round(im.height * scale)), Image.LANCZOS)
x = 0
y = round((im.height - H) * 0.5)
canvas = im.crop((x, y, x + W, y + H)).convert('RGBA')

# Verlauf links (wie Hero-Schatten): 0,9 → 0 bei 70 %
shade = Image.new('RGBA', (W, H))
px = shade.load()
for i in range(W):
    a = max(0.0, 1 - i / (W * 0.7))
    a = int(255 * 0.9 * a ** 1.3)
    for j in range(H):
        px[i, j] = (*NAVY, a)
canvas.alpha_composite(shade)

d = ImageDraw.Draw(canvas)
m = 64
wm = wordmark(46, WEISS, mark_color=ORANGE, pad=0.0)
canvas.alpha_composite(wm, (m, m))
ft = font(60, 800, 100)
lines = ['Vom leeren Grundstück', 'zum Haus im Lot.']
ty = 250
for ln in lines:
    spaced(d, (m, ty), ln, ft, WEISS, -0.01)
    ty += 72
fs = font(24, 500, 100)
spaced(d, (m, ty + 26), 'HOCHBAU & SCHLÜSSELFERTIGBAU · BREMEN', fs, (226, 228, 232, 255), 0.12)
d.rectangle([m, H - m - 4, m + 90, H - m], fill=ORANGE)

out = os.path.join(ROOT, 'img', 'og-image.jpg')
canvas.convert('RGB').save(out, quality=86, optimize=True, progressive=True)
print('OG_OK', out, os.path.getsize(out) // 1024, 'KB', 'aus', os.path.relpath(src, ROOT))
