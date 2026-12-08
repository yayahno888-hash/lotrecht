"""Bauablauf-Frames → Scroll-Sequenz img/seq/poing_bau/{d,m}, am Ende Überblendung ins echte Foto 1.
Aufruf: py -3.12 tools/poing_seq.py <frames_dir> [anzahl_blend=14]"""
import json, os, sys, time
from PIL import Image
src = sys.argv[1]
nb = int(sys.argv[2]) if len(sys.argv) > 2 else 14
out = 'img/seq/poing_bau'
frames = sorted(f for f in os.listdir(src) if f.endswith('.png'))
foto = Image.open('_material/haus_fotos/1.webp').convert('RGB')
SIZES = {'d': (1600, 1200), 'm': (960, 720)}
for k in SIZES: os.makedirs(f'{out}/{k}', exist_ok=True)
seq = [Image.open(os.path.join(src, f)).convert('RGB') for f in frames]
last = seq[-1]
for i in range(1, nb + 1):          # Rendering → Foto (weich, smoothstep)
    t = i / nb; a = t * t * (3 - 2 * t)
    seq.append(Image.blend(last.resize(foto.size, Image.LANCZOS), foto, a))
n = 0
for i, im in enumerate(seq, 1):
    for k, (w, h) in SIZES.items():
        im.resize((w, h), Image.LANCZOS).save(f'{out}/{k}/{i:04d}.webp', quality=80 if k == 'd' else 74, method=4)
    n = i
json.dump({'count': n, 'ratio': round(4 / 3, 4), 'v': int(time.time())}, open(f'{out}/manifest.json', 'w'))
print('SEQ_OK', n)
