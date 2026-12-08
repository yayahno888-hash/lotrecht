"""Bilder fuer poing.html (Villa im Stil der ARDMERE-Referenz).
py -3.12 tools/villa_assets.py            -> Raeume + Hero-Hintergrund
py -3.12 tools/villa_assets.py cut        -> zusaetzlich Hausfreisteller (braucht _render/villa/house_cut.png)
"""
import sys
from pathlib import Path
from PIL import Image, ImageFilter, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "_material" / "haus_fotos"
OUT = ROOT / "img" / "villa"
OUT.mkdir(parents=True, exist_ok=True)

ROOMS = [17, 15, 18, 19, 20, 3, 12, 5, 7, 11, 1]
SKY = 0.42  # zusaetzlicher Himmel ueber dem Foto, Anteil der Fotohoehe


def save(im, name, sizes=((2000, 84), (1100, 76))):
    for w, q in sizes:
        h = round(im.height * w / im.width)
        im.resize((w, h), Image.LANCZOS).save(OUT / f"{name}-{w}.webp", "WEBP", quality=q, method=5)


def house_mask(size):
    """Gefuellter Hausumriss aus dem rembg-Freisteller (Fenster sind dort transparent)."""
    cut = Image.open(ROOT / "_render" / "villa" / "house_cut.png").convert("RGBA").resize(size)
    a = cut.getchannel("A").point(lambda v: 255 if v > 90 else 0)
    # von aussen fluten: alles, was nicht erreicht wird, liegt innerhalb des Hauses
    small = a.resize((size[0] // 4, size[1] // 4), Image.NEAREST).convert("L")
    w, h = small.size
    pad = Image.new("L", (w + 2, h + 2), 0)
    pad.paste(small, (1, 1))
    ImageDraw.floodfill(pad, (0, 0), 128)
    inside = pad.crop((1, 1, w + 1, h + 1)).point(lambda v: 0 if v == 128 else 255)
    inside = inside.resize(size, Image.BILINEAR).filter(ImageFilter.GaussianBlur(1.2))
    inside = inside.point(lambda v: 255 if v > 140 else int(v * 255 / 140))
    # Rasen/Boden unten nicht mitnehmen: unterhalb der Terrasse ist der Titel ohnehin nicht
    return inside


def extend_sky(im, mask=None):
    """Haengt oben einen Nachthimmel an; Baeume blenden weich aus, das Haus bleibt scharf."""
    w, h = im.size
    add = round(h * SKY)
    H = h + add
    sky_col = im.crop((w // 3, 8, w // 3 * 2, 40)).resize((1, 1), Image.BOX).getpixel((0, 0))
    top_col = (5, 10, 24)
    grad = Image.new("RGB", (1, H))
    for y in range(H):
        t = min(1.0, y / (add + h * 0.15)) ** 1.4
        grad.putpixel((0, y), tuple(round(top_col[i] + (sky_col[i] - top_col[i]) * t) for i in range(3)))
    canvas = grad.resize((w, H), Image.BICUBIC)
    feather = round(h * 0.30)
    fade = Image.linear_gradient("L").resize((w, feather))
    pm = Image.new("L", (w, h), 255)
    pm.paste(fade, (0, 0))
    if mask is not None:
        from PIL import ImageChops
        pm = ImageChops.lighter(pm, mask)
    canvas.paste(im, (0, add), pm)
    return canvas


def main():
    for n in ROOMS:
        im = Image.open(SRC / f"{n}.webp").convert("RGB")
        save(im, f"r{n}")
    photo = Image.open(SRC / "1.webp").convert("RGB")
    mask = house_mask(photo.size)
    hero = extend_sky(photo, mask)
    save(hero, "hero")
    if True:
        cut = photo.convert("RGBA")
        cut.putalpha(mask)
        full = Image.new("RGBA", hero.size, (0, 0, 0, 0))
        full.paste(cut, (0, hero.height - cut.height), cut)
        for w, q in ((2000, 86), (1100, 80)):
            h = round(full.height * w / full.width)
            full.resize((w, h), Image.LANCZOS).save(OUT / f"hero-cut-{w}.webp", "WEBP", quality=q, method=5)
    print("VILLA_OK", sorted(p.name for p in OUT.iterdir()))


if __name__ == "__main__":
    main()
