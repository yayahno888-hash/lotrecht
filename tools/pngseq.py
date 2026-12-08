"""PNG-Bildfolge aus Blender -> img/seq/<name>/{d,m}/0001.webp + manifest.json.

Aufruf: py -3.12 tools/pngseq.py <png_ordner> <name> [d_breite=1440] [m_breite=900] [d_qual=74] [m_qual=72]
"""
import json
import time
import os
import sys

from PIL import Image

src, name = sys.argv[1], sys.argv[2]
dw = int(sys.argv[3]) if len(sys.argv) > 3 else 1440
mw = int(sys.argv[4]) if len(sys.argv) > 4 else 900
dq = int(sys.argv[5]) if len(sys.argv) > 5 else 74
mq = int(sys.argv[6]) if len(sys.argv) > 6 else 72
root = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'img', 'seq', name)
files = sorted(f for f in os.listdir(src) if f.lower().endswith('.png'))
for sub in ('d', 'm'):
    os.makedirs(os.path.join(root, sub), exist_ok=True)
    for f in os.listdir(os.path.join(root, sub)):
        os.remove(os.path.join(root, sub, f))
ratio = None
for i, f in enumerate(files, 1):
    im = Image.open(os.path.join(src, f)).convert('RGB')
    ratio = round(im.width / im.height, 4)
    for sub, w, q in (('d', dw, dq), ('m', mw, mq)):
        h = round(w / ratio)
        im.resize((w, h), Image.LANCZOS).save(os.path.join(root, sub, f'{i:04d}.webp'), quality=q, method=6)
with open(os.path.join(root, 'manifest.json'), 'w') as fh:
    json.dump({'count': len(files), 'ratio': ratio, 'v': int(time.time())}, fh)
print('SEQ_OK', name, len(files), ratio)
