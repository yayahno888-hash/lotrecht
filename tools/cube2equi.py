"""krpano-Würfelpanorama (pano_f/b/l/r/u/d.jpg) → equirektangulares Bild (2:1) für Blender.

Konvention krpano: f = Blick ath 0, r = 90°, b = 180°, l = 270°, u = oben, d = unten.
Bildmitte des Ergebnisses = Blickrichtung f. Bilinear, zeilenweise in Blöcken (wenig Speicher).

Aufruf: py -3.12 tools/cube2equi.py <ordner_mit_pano_x.jpg> <ausgabe.jpg> [breite=8192]
"""
import os
import sys

import numpy as np
from PIL import Image

src, out = sys.argv[1], sys.argv[2]
W = int(sys.argv[3]) if len(sys.argv) > 3 else 8192
H = W // 2
faces = {k: np.asarray(Image.open(os.path.join(src, f'pano_{k}.jpg')).convert('RGB'), dtype=np.float32)
         for k in 'fblrud'}
S = faces['f'].shape[0]
res = np.zeros((H, W, 3), dtype=np.uint8)

lon = (np.arange(W, dtype=np.float32) + 0.5) / W * 2 * np.pi - np.pi
for y0 in range(0, H, 256):
    y1 = min(H, y0 + 256)
    lat = np.pi / 2 - (np.arange(y0, y1, dtype=np.float32) + 0.5) / H * np.pi
    LON, LAT = np.meshgrid(lon, lat)
    x = np.cos(LAT) * np.sin(LON)
    yy = np.sin(LAT)
    z = np.cos(LAT) * np.cos(LON)
    ax, ay, az = np.abs(x), np.abs(yy), np.abs(z)
    block = np.zeros(x.shape + (3,), dtype=np.float32)
    # (Fläche, Maske, u, v) mit u nach rechts, v nach unten, beide in −1..1
    sel = [
        ('f', (az >= ax) & (az >= ay) & (z > 0), x / az, -yy / az),
        ('b', (az >= ax) & (az >= ay) & (z <= 0), -x / az, -yy / az),
        ('r', (ax > az) & (ax >= ay) & (x > 0), -z / ax, -yy / ax),
        ('l', (ax > az) & (ax >= ay) & (x <= 0), z / ax, -yy / ax),
        ('u', (ay > ax) & (ay > az) & (yy > 0), x / ay, z / ay),
        ('d', (ay > ax) & (ay > az) & (yy <= 0), x / ay, -z / ay),
    ]
    for k, m, u, v in sel:
        if not m.any():
            continue
        fu = np.clip((u[m] + 1) / 2 * S - 0.5, 0, S - 1.001)
        fv = np.clip((v[m] + 1) / 2 * S - 0.5, 0, S - 1.001)
        i0, j0 = fv.astype(np.int32), fu.astype(np.int32)
        dv, du = (fv - i0)[:, None], (fu - j0)[:, None]
        img = faces[k]
        block[m] = (img[i0, j0] * (1 - du) * (1 - dv) + img[i0, j0 + 1] * du * (1 - dv)
                    + img[i0 + 1, j0] * (1 - du) * dv + img[i0 + 1, j0 + 1] * du * dv)
    res[y0:y1] = np.clip(block, 0, 255).astype(np.uint8)
Image.fromarray(res).save(out, quality=92)
print('EQUI_OK', out, W, H)
