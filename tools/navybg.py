"""Transparente PNG-Folge auf eine Volltonfarbe legen: py -3.12 tools/navybg.py <ein> <aus> [#1b2230]"""
import os, sys
from PIL import Image
src, dst = sys.argv[1], sys.argv[2]
col = sys.argv[3] if len(sys.argv) > 3 else '#1b2230'
rgb = tuple(int(col.lstrip('#')[i:i + 2], 16) for i in (0, 2, 4))
os.makedirs(dst, exist_ok=True)
n = 0
for f in sorted(os.listdir(src)):
    if f.lower().endswith('.png'):
        im = Image.open(os.path.join(src, f)).convert('RGBA')
        bg = Image.new('RGBA', im.size, rgb + (255,))
        Image.alpha_composite(bg, im).convert('RGB').save(os.path.join(dst, f))
        n += 1
print('NAVY_OK', n)
