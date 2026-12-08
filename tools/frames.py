"""Schneidet ein Video in gleichmäßig verteilte Einzelbilder für die Scroll-Sequenz.

    py -3.12 tools/frames.py source/v1_bau.mp4 bau 120

Ergebnis: img/seq/<name>/d/0001.webp ... (1600 px breit, Desktop)
          img/seq/<name>/m/0001.webp ... (900 px breit, Handy)
          img/seq/<name>/manifest.json   (Anzahl und Seitenverhältnis)
Braucht ffmpeg und ffprobe im PATH.
"""
import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SIZES = {'d': 1600, 'm': 900}


def probe(video):
    out = subprocess.run(
        ['ffprobe', '-v', 'error', '-select_streams', 'v:0',
         '-show_entries', 'stream=width,height:format=duration', '-of', 'json', str(video)],
        capture_output=True, text=True, check=True).stdout
    data = json.loads(out)
    s = data['streams'][0]
    return float(data['format']['duration']), s['width'], s['height']


def main():
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    video, name, count = Path(sys.argv[1]), sys.argv[2], int(sys.argv[3])
    if not video.is_absolute():
        video = ROOT / video
    duration, w, h = probe(video)
    out = ROOT / 'img' / 'seq' / name
    if out.exists():
        shutil.rmtree(out)
    for key, width in SIZES.items():
        target = out / key
        target.mkdir(parents=True)
        # fps so wählen, dass genau "count" Bilder über die ganze Länge verteilt herauskommen
        fps = count / duration
        subprocess.run(
            ['ffmpeg', '-v', 'error', '-i', str(video),
             '-vf', f'fps={fps:.6f},scale={width}:-2:flags=lanczos',
             '-frames:v', str(count), '-c:v', 'libwebp', '-quality', '72',
             str(target / '%04d.webp')], check=True)
    made = len(list((out / 'd').glob('*.webp')))
    (out / 'manifest.json').write_text(json.dumps({'count': made, 'ratio': round(w / h, 4)}), encoding='utf-8')
    size = sum(f.stat().st_size for f in out.rglob('*.webp')) / 1e6
    print(f'{name}: {made} Bilder, {size:.1f} MB -> {out}')


if __name__ == '__main__':
    main()
