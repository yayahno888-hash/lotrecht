"""Technik-Renders (PNG mit Alpha, Schattenfänger) für die Seite: Ränder des Schattens weich auslaufen lassen,
auf 1400 px verkleinern, WebP. Aufruf: py -3.12 tools/eqconv.py <png-ordner>"""
import os
import sys

from PIL import Image, ImageChops, ImageDraw, ImageFilter

src = sys.argv[1]
dst = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'public', 'assets', '3d', 'equipment')
for name, out in (('truck.png', 'truck_1400.webp'), ('loader.png', 'loader_1400.webp')):
    im = Image.open(os.path.join(src, name)).convert('RGBA')
    w, h = im.size
    # Maske: zum Bildrand hin (4 %) auf 0, damit der Schatten nicht hart abgeschnitten wird
    m = Image.new('L', (w, h), 0)
    pad = int(min(w, h) * 0.04)
    ImageDraw.Draw(m).rectangle([pad, pad, w - pad, h - pad], fill=255)
    m = m.filter(ImageFilter.GaussianBlur(pad / 2))
    r, g, b, a = im.split()
    im = Image.merge('RGBA', (r, g, b, ImageChops.multiply(a, m)))
    nh = round(h * 1400 / w)
    im.resize((1400, nh), Image.LANCZOS).save(os.path.join(dst, out), quality=88, method=6)
    print(out, 1400, nh, os.path.getsize(os.path.join(dst, out)) // 1024, 'KB')
