"""Overlay Render über Foto 1. Aufruf: py -3.12 tools/poing_overlay.py render.png out.jpg"""
import sys
from PIL import Image
a = Image.open('_material/haus_fotos/1.webp').convert('RGBA')
b = Image.open(sys.argv[1]).convert('RGBA').resize(a.size)
b.putalpha(b.getchannel('A').point(lambda v: int(v * 0.75)))
Image.alpha_composite(a, b).convert('RGB').resize((1440, 1080)).save(sys.argv[2], quality=88)
