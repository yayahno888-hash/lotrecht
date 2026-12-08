"""Raster-Ausschnitte aus Foto 1 zum Ablesen von Pixelkoordinaten.
Aufruf: py -3.12 tools/poing_grid.py x0 y0 x1 y1 out.jpg [step]"""
import sys
from PIL import Image, ImageDraw
x0, y0, x1, y1 = map(int, sys.argv[1:5]); out = sys.argv[5]
step = int(sys.argv[6]) if len(sys.argv) > 6 else 50
SRC = __import__('os').environ.get('SRC', '_material/haus_fotos/1.webp')
im = Image.open(SRC).convert('RGB').crop((x0, y0, x1, y1))
s = max(1, round(900 / max(im.size)))
im = im.resize((im.width * s, im.height * s), Image.LANCZOS)
d = ImageDraw.Draw(im)
for x in range((x0 // step + 1) * step, x1, step):
    X = (x - x0) * s; d.line([(X, 0), (X, im.height)], fill=(255, 0, 255), width=1); d.text((X + 2, 2), str(x), fill=(255, 255, 0))
for y in range((y0 // step + 1) * step, y1, step):
    Y = (y - y0) * s; d.line([(0, Y), (im.width, Y)], fill=(0, 255, 255), width=1); d.text((2, Y + 2), str(y), fill=(255, 255, 0))
im.save(out, quality=90)
