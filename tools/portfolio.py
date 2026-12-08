"""Bilder für Instagram (1080 × 1350, 4:5) aus den Blender-Renders und einem Handy-Screenshot.

Aufruf: py -3.12 tools/portfolio.py   → _portfolio/01-…png
Quellen (vorher rendern): _render/bau_v3, _render/ausbau_v3 bzw. ausbau_v2, _render/intro, _render/eq_v3,
_portfolio/_phone.png (Screenshot 375 × 812 @3x, per Playwright).
"""
import os

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R = os.path.join(ROOT, '_render')
OUT = os.path.join(ROOT, '_portfolio')
FONT = os.path.join(ROOT, 'fonts', 'archivo-var-latin.woff2')
MONO = os.path.join(ROOT, 'fonts', 'plex-mono-500-latin.woff2')
W, H = 1080, 1350
GRAFIT = (15, 20, 28)
NAVY = (27, 34, 48)
ORANGE = (242, 90, 29)
WEISS = (246, 245, 242)


def font(size, weight=700, width=100):
    f = ImageFont.truetype(FONT, size)
    f.set_variation_by_axes([weight, width])
    return f


def mono(size):
    try:
        return ImageFont.truetype(MONO, size)
    except OSError:
        return font(size, 500, 100)


def first(*paths):
    for p in paths:
        if os.path.exists(p):
            return p
    raise FileNotFoundError(paths[0])


def cover(img, w, h, fx=0.5, fy=0.5):
    s = max(w / img.width, h / img.height)
    img = img.resize((round(img.width * s), round(img.height * s)), Image.LANCZOS)
    l = round((img.width - w) * fx)
    t = round((img.height - h) * fy)
    return img.crop((l, t, l + w, t + h))


def tracked(d, xy, text, f, fill, tracking=0.0):
    x, y = xy
    for ch in text:
        d.text((x, y), ch, font=f, fill=fill)
        x += d.textlength(ch, font=f) + tracking * f.size
    return x


def wordmark(d, x, y, size, color=WEISS, mark=ORANGE):
    """Lot-Zeichen + LOTRECHT, wie im Logo."""
    f = font(size, 700, 125)
    _, t, _, b = f.getbbox('L')
    cap = b - t
    mh = cap * 1.3
    mw = mh * 9 / 22
    lw = max(2, round(mh * 0.06))
    d.rectangle([x + mw / 2 - lw / 2, y, x + mw / 2 + lw / 2, y + mh * 13 / 22], fill=mark)
    d.polygon([(x, y + mh * 12 / 22), (x + mw, y + mh * 12 / 22), (x + mw / 2, y + mh)], fill=mark)
    tracked(d, (x + mw + size * 0.4, y + (mh - cap) * 0.3 - t), 'LOTRECHT', f, color, 0.16)


def shade(img, top=0.0, bottom=0.55):
    """Verlauf nach unten (Lesbarkeit der Bildzeile)."""
    g = Image.new('L', (1, H))
    for yy in range(H):
        p = yy / H
        a = 0 if p < 1 - bottom else (p - (1 - bottom)) / bottom
        a2 = 0 if p > top else (top - p) / top if top else 0
        g.putpixel((0, yy), int(255 * min(1, max(a, a2) ** 1.4 * 0.85)))
    g = g.resize((W, H))
    dark = Image.new('RGB', (W, H), GRAFIT)
    return Image.composite(dark, img, g)


def caption(img, kicker, title, sub=None):
    d = ImageDraw.Draw(img)
    wordmark(d, 64, 64, 30)
    tracked(d, (64, H - 290), kicker.upper(), mono(22), ORANGE, 0.08)
    fy = H - 250
    for line in title.split('\n'):
        d.text((62, fy), line.upper(), font=font(76, 800, 80), fill=WEISS)
        fy += 76
    if sub:
        d.text((64, fy + 18), sub, font=font(28, 400, 100), fill=(220, 222, 226))
    return img


def save(img, name):
    os.makedirs(OUT, exist_ok=True)
    p = os.path.join(OUT, name)
    img.convert('RGB').save(p, quality=92)
    print(name, img.size, os.path.getsize(p) // 1024, 'KB')


def main():
    bau = os.path.join(R, 'bau_v3') if os.path.exists(os.path.join(R, 'bau_v3', '0096.png')) else os.path.join(R, 'bau_v2')
    # 1 · Hero: fertiges Bürohaus
    im = cover(Image.open(os.path.join(bau, '0096.png')).convert('RGB'), W, H, 0.66)
    save(caption(shade(im, 0.18, 0.5), 'Bürohaus Westkai · Bremen', 'Vom leeren\nGrundstück\nzum Haus im Lot.'), '01-hero.jpg')

    # 2 · Bauablauf in vier Etappen
    im = Image.new('RGB', (W, H), GRAFIT)
    d = ImageDraw.Draw(im)
    wordmark(d, 64, 64, 30)
    tracked(d, (64, 150), 'IN 21 MONATEN', mono(22), ORANGE, 0.08)
    d.text((62, 186), 'VIER ETAPPEN.', font=font(76, 800, 80), fill=WEISS)
    cells = [('0001', '01 Grundstück'), ('0034', '02 Rohbau'), ('0066', '03 Hülle'), ('0096', '04 Übergabe')]
    cw, ch, gx, top = 468, 468, 16, 330
    for k, (f, label) in enumerate(cells):
        x = 64 + (k % 2) * (cw + gx)
        y = top + (k // 2) * (ch + 62)
        tile = cover(Image.open(os.path.join(bau, f + '.png')).convert('RGB'), cw, ch, 0.66)
        im.paste(tile, (x, y))
        d.text((x, y + ch + 14), label, font=font(26, 600, 100), fill=WEISS)
    save(im, '02-bauablauf.jpg')

    # 3 · Innenausbau fertig
    ausbau = first(os.path.join(R, 'ausbau_v3', '0072.png'), os.path.join(R, 'ausbau_v2', '0072.png'))
    im = cover(Image.open(ausbau).convert('RGB'), W, H, 0.5)
    save(caption(shade(im, 0.18, 0.5), 'Innenausbau · Übergabe', 'Schlüssel-\nfertig.', 'Ein Vertrag, ein Festpreis, ein Termin.'), '03-innenausbau.jpg')

    # 4 · Kran mit Logo-Träger (Intro)
    im = cover(Image.open(os.path.join(R, 'intro', '0060.png')).convert('RGB'), W, H, 0.5, 0.42)
    save(caption(shade(im, 0.0, 0.42), 'Eigene Krane · eigene Teams', 'Gebaut\nwird im Lot.'), '04-kran.jpg')

    # 5 · Flotte: Lkw auf hellem Beton, oranger Streifen als Boden
    im = Image.new('RGB', (W, H), (233, 230, 224))
    d = ImageDraw.Draw(im)
    wordmark(d, 64, 64, 30, GRAFIT, ORANGE)
    tracked(d, (64, 150), 'EIGENE FLOTTE', mono(22), (184, 58, 14), 0.08)
    d.text((62, 186), 'EIGENE\nLEUTE.', font=font(110, 800, 80), fill=GRAFIT, spacing=-6)
    truck = Image.open(os.path.join(R, 'eq_v3', 'truck.png')).convert('RGBA')
    tw = 1560
    truck = truck.resize((tw, round(truck.height * tw / truck.width)), Image.LANCZOS)
    ground = 1060
    sh = Image.new('L', (W, H), 0)
    ImageDraw.Draw(sh).ellipse([-200, ground - 40, W + 60, ground + 40], fill=110)
    im.paste(Image.new('RGB', (W, H), (150, 146, 140)), (0, 0), sh.filter(ImageFilter.GaussianBlur(28)))
    im.paste(truck, (W - tw + 40, ground - truck.height + 18), truck)
    d.rectangle([0, 1250, W, H], fill=GRAFIT)
    d.rectangle([0, 1244, W, 1250], fill=ORANGE)
    d.text((64, 1280), '12 Turmdrehkrane · 38 Baumaschinen · 460 Fachkräfte', font=font(26, 500, 100), fill=WEISS)
    save(im, '05-flotte.jpg')

    # 6 · Handy-Mockup (neutraler Rahmen, keine Marke)
    phone = os.path.join(OUT, '_phone.png')
    if os.path.exists(phone):
        shot = Image.open(phone).convert('RGB')
        im = Image.new('RGB', (W, H), NAVY)
        d = ImageDraw.Draw(im)
        wordmark(d, 64, 64, 30)
        pw = 560
        ph = round(pw * shot.height / shot.width)
        x0, y0 = (W - pw) // 2, 190
        b = 22
        shadow = Image.new('L', (W, H), 0)
        ImageDraw.Draw(shadow).rounded_rectangle([x0 - b + 20, y0 - b + 40, x0 + pw + b + 20, y0 + ph + b + 40], 86, fill=150)
        im.paste(Image.new('RGB', (W, H), (8, 11, 17)), (0, 0), shadow.filter(ImageFilter.GaussianBlur(40)))
        d.rounded_rectangle([x0 - b, y0 - b, x0 + pw + b, y0 + ph + b], 80, fill=(12, 14, 18), outline=(70, 76, 86), width=3)
        mask = Image.new('L', (pw, ph), 0)
        ImageDraw.Draw(mask).rounded_rectangle([0, 0, pw, ph], 60, fill=255)
        im.paste(shot.resize((pw, ph), Image.LANCZOS), (x0, y0), mask)
        d.rounded_rectangle([W // 2 - 60, y0 + 14, W // 2 + 60, y0 + 46], 16, fill=(12, 14, 18))
        save(im.crop((0, 0, W, H)), '06-mobil.jpg')


if __name__ == '__main__':
    main()
