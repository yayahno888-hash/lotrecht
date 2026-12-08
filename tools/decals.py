"""Firmenbeschriftung für die 3D-Technik als PNG-Decals (für blender/lb_brand.py).

Wortmarke wie im Website-Logo: Archivo Bold, Breite 125, Laufweite 0,16 em, Lot-Zeichen (Strich + Dreieck).
Aufruf: py -3.12 tools/decals.py   → blender/tex/*.png
"""
import os

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'blender', 'tex')
FONT = os.path.join(ROOT, 'fonts', 'archivo-var-latin.woff2')
GRAFIT = (22, 26, 32, 255)
WEISS = (246, 245, 242, 255)
ORANGE = (240, 72, 12, 255)


def font(size, weight=700, width=125):
    f = ImageFont.truetype(FONT, size)
    f.set_variation_by_axes([weight, width])
    return f


def spaced(draw, xy, text, f, fill, tracking):
    """Text mit Laufweite (tracking in em) zeichnen, gibt die Breite zurück."""
    x, y = xy
    for ch in text:
        draw.text((x, y), ch, font=f, fill=fill)
        x += draw.textlength(ch, font=f) + tracking * f.size
    return x - xy[0] - tracking * f.size


def text_width(draw, text, f, tracking):
    return sum(draw.textlength(ch, font=f) for ch in text) + tracking * f.size * (len(text) - 1)


def plumb(draw, x, top, h, color):
    """Lot-Zeichen: dünner Faden, darunter das Dreieck (Proportionen wie im Logo: 9 × 22)."""
    w = h * 9 / 22
    line_h = h * 13 / 22
    lw = max(2, round(h * 0.06))
    draw.rectangle([x + w / 2 - lw / 2, top, x + w / 2 + lw / 2, top + line_h], fill=color)
    draw.polygon([(x, top + h * 12 / 22), (x + w, top + h * 12 / 22), (x + w / 2, top + h)], fill=color)
    return w


def wordmark(size, color, mark_color=None, sub=None, sub_color=None, pad=0.25, bg=None, number=None):
    """Lot-Zeichen + LOTRECHT (+ optional Unterzeile und Wagennummer)."""
    f = font(size)
    probe = ImageDraw.Draw(Image.new('RGBA', (10, 10)))
    tw = text_width(probe, 'LOTRECHT', f, 0.16)
    l, t, r, b = f.getbbox('L')
    cap = b - t
    mark_h = cap * 1.3
    gap = size * 0.4
    w = int(mark_h * 9 / 22 + gap + tw + size * pad * 2)
    fs = font(int(size * 0.27), 500, 100) if sub else None
    h = int(mark_h + size * pad * 2 + (size * 0.5 if sub else 0))
    img = Image.new('RGBA', (w, h), bg or (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    x0 = size * pad
    top = size * pad
    mw = plumb(d, x0, top, mark_h, mark_color or color)
    # Versalhöhe mittig zum Lot-Zeichen, das Dreieck hängt etwas unter die Grundlinie
    spaced(d, (x0 + mw + gap, top + (mark_h - cap) * 0.3 - t), 'LOTRECHT', f, color, 0.16)
    if sub:
        spaced(d, (x0 + mw + gap, top + mark_h + size * 0.12), sub, fs, sub_color or color, 0.12)
    if number:
        fn = font(int(size * 0.42), 600, 100)
        nw = text_width(d, number, fn, 0.08)
        spaced(d, (w - nw - size * pad, top + mark_h + size * 0.08), number, fn, sub_color or color, 0.08)
    return img


def main():
    os.makedirs(OUT, exist_ok=True)
    # Lkw-Fahrerhaus: Grafit auf Orange, Unterzeile, Wagennummer
    wordmark(220, GRAFIT, sub='HOCHBAU & SCHLÜSSELFERTIGBAU', number=None).save(os.path.join(OUT, 'cab.png'))
    # Wagennummer klein
    fn = font(150, 600, 100)
    im = Image.new('RGBA', (520, 200), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    spaced(d, (20, 10), 'LB 07', fn, GRAFIT, 0.06)
    im.save(os.path.join(OUT, 'nr07.png'))
    im = Image.new('RGBA', (520, 200), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    spaced(d, (20, 10), 'LB 12', fn, GRAFIT, 0.06)
    im.save(os.path.join(OUT, 'nr12.png'))
    # Auflieger-Seitenverkleidung: große Wortmarke Grafit auf Orange + Unterzeile
    wordmark(300, GRAFIT, sub='HOCHBAU & SCHLÜSSELFERTIGBAU · BREMEN', pad=0.2).save(os.path.join(OUT, 'trailer.png'))
    # Radlader: Wortmarke Grafit
    wordmark(220, GRAFIT, pad=0.2).save(os.path.join(OUT, 'loader.png'))
    # Kran-Werbetafel: Weiß auf Orange, volle Fläche (Tafel 8 × 1,6 m → 5:1)
    board = Image.new('RGBA', (2500, 500), ORANGE)
    wm = wordmark(260, WEISS, pad=0.0)
    board.alpha_composite(wm, ((board.width - wm.width) // 2, (board.height - wm.height) // 2))
    d = ImageDraw.Draw(board)
    d.rectangle([14, 14, board.width - 15, board.height - 15], outline=WEISS, width=10)
    board.save(os.path.join(OUT, 'crane_board.png'))
    # Typenschild am Mast: Grafit auf Weiß
    plate = Image.new('RGBA', (1000, 400), WEISS)
    wm = wordmark(105, GRAFIT, mark_color=ORANGE, sub='KRAN 03 · TEL. 0421 6930287-0', pad=0.0)
    plate.alpha_composite(wm, ((plate.width - wm.width) // 2, (plate.height - wm.height) // 2))
    plate.save(os.path.join(OUT, 'crane_plate.png'))
    # Intro-Träger: Weiß auf Grafit-Steg
    wordmark(300, WEISS, mark_color=ORANGE, pad=0.1).save(os.path.join(OUT, 'beam.png'))
    for n in sorted(os.listdir(OUT)):
        print(n, Image.open(os.path.join(OUT, n)).size)


if __name__ == '__main__':
    main()
