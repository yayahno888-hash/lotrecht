"""Intro-Film aus der quadratischen PNG-Folge (blender/intro.py) bauen.

Desktop: mittiger 16:9-Ausschnitt → 1280 × 720. Handy: mittiger 9:16-Ausschnitt → 720 × 1280.
Je WebM (VP9) und MP4 (H.264, faststart), ohne Ton, 25 Bilder/s. Standbild = letztes Bild (WebP).
Aufruf: py -3.12 tools/introvid.py <png-ordner> [ziel=img/intro]
"""
import os
import subprocess
import sys

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = os.path.abspath(sys.argv[1])
dst = os.path.join(ROOT, sys.argv[2] if len(sys.argv) > 2 else 'img/intro')
os.makedirs(dst, exist_ok=True)
frames = sorted(f for f in os.listdir(src) if f.endswith('.png'))
side = Image.open(os.path.join(src, frames[0])).size[0]
FPS = 25

variants = {
    'd': (side, round(side * 9 / 16), 1280, 720),
    'm': (round(side * 9 / 16), side, 720, 1280),
}
pattern = os.path.join(src, '%04d.png')
for key, (cw, ch, ow, oh) in variants.items():
    vf = f'crop={cw}:{ch}:{(side - cw) // 2}:{(side - ch) // 2},scale={ow}:{oh}:flags=lanczos,format=yuv420p'
    base = os.path.join(dst, f'intro-{key}')
    common = ['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(FPS), '-i', pattern, '-vf', vf, '-an']
    subprocess.run(common + ['-c:v', 'libx264', '-preset', 'slow', '-crf', '27', '-movflags', '+faststart',
                             '-profile:v', 'high', base + '.mp4'], check=True)
    subprocess.run(common + ['-c:v', 'libvpx-vp9', '-b:v', '0', '-crf', '38', '-row-mt', '1', '-deadline', 'good',
                             '-cpu-used', '2', base + '.webm'], check=True)
    last = Image.open(os.path.join(src, frames[-1])).convert('RGB')
    l, t = (side - cw) // 2, (side - ch) // 2
    last.crop((l, t, l + cw, t + ch)).resize((ow, oh), Image.LANCZOS).save(base + '.webp', quality=72, method=6)
    for ext in ('mp4', 'webm', 'webp'):
        print(f'intro-{key}.{ext}', os.path.getsize(f'{base}.{ext}') // 1024, 'KB')
print('INTRO_OK', len(frames), 'Bilder', round(len(frames) / FPS, 2), 's')
