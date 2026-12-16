"""Draw the link preview card (assets/og.png, 1200x630) from the GitHub avatar.

Usage: python scripts/make_og.py path/to/avatar.png
Needs Pillow. Fonts are DejaVu (free licence), shipped in scripts/fonts.
"""
import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
FONTS = Path(__file__).resolve().parent / "fonts"
W, H = 1200, 630
BG, INK, SOFT = (8, 17, 23), (233, 239, 241), (159, 179, 187)
COPPER, ROUTE, LAND = (200, 133, 82), (236, 95, 51), (17, 37, 48)


def font(bold, size):
    return ImageFont.truetype(str(FONTS / ("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf")), size)


def background():
    img = Image.new("RGB", (W, H), BG)
    glow = Image.new("RGB", (W, H), BG)
    g = ImageDraw.Draw(glow)
    for i in range(40, 0, -1):  # soft radial glow, top right
        r = i * 22
        c = tuple(int(BG[k] + (np_ - BG[k]) * (1 - i / 40)) for k, np_ in enumerate((18, 48, 60)))
        g.ellipse((880 - r, 200 - r, 880 + r, 200 + r), fill=c)
    img = Image.blend(img, glow.filter(ImageFilter.GaussianBlur(40)), 1)
    d = ImageDraw.Draw(img, "RGBA")
    for x in range(0, W, 100):
        d.line((x, 0, x, H), fill=(233, 239, 241, 12))
    for y in range(0, H, 100):
        d.line((0, y, W, y), fill=(233, 239, 241, 12))
    # contour lines
    for cx, cy, base, n in ((860, 360, 300, 6), (1080, 120, 150, 4)):
        for i in range(n):
            s = base * (1 - i / (n + 0.6))
            pts = [(cx + s * 1.25 * math.cos(t) * (1 + 0.08 * math.sin(3 * t + i)),
                    cy + s * 0.8 * math.sin(t) * (1 + 0.08 * math.cos(2 * t))) for t in
                   [k * 2 * math.pi / 90 for k in range(91)]]
            d.line(pts, fill=COPPER + (110,), width=2)
    # dashed route with stops
    route = [(640, 600), (720, 470), (860, 430), (900, 300), (1040, 250), (1110, 110)]
    for (x1, y1), (x2, y2) in zip(route, route[1:]):
        L = math.hypot(x2 - x1, y2 - y1)
        for k in range(0, int(L), 22):
            a, b = k / L, min(1, (k + 13) / L)
            d.line((x1 + (x2 - x1) * a, y1 + (y2 - y1) * a, x1 + (x2 - x1) * b, y1 + (y2 - y1) * b), fill=ROUTE, width=5)
    for x, y in route[1:]:
        d.ellipse((x - 11, y - 11, x + 11, y + 11), fill=LAND, outline=ROUTE, width=5)
    return img


def main():
    avatar_path = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "assets" / "ma-monogram.png"
    img = background()
    size = 270
    av = Image.open(avatar_path).convert("RGB").resize((size, size), Image.LANCZOS)
    mask = Image.new("L", (size * 4, size * 4), 0)
    ImageDraw.Draw(mask).ellipse((0, 0, size * 4, size * 4), fill=255)
    mask = mask.resize((size, size), Image.LANCZOS)
    ax, ay = 80, 90
    d = ImageDraw.Draw(img)
    d.ellipse((ax - 9, ay - 9, ax + size + 9, ay + size + 9), fill=ROUTE)
    img.paste(av, (ax, ay), mask)
    tx = 80
    d.text((tx, 400), "Mouad AIT HA", font=font(True, 66), fill=INK)
    d.text((tx, 486), "Cloud Data & AI Engineer", font=font(True, 32), fill=ROUTE)
    d.text((tx, 532), "Google Cloud Professional Data & ML Engineer", font=font(False, 24), fill=SOFT)
    d.text((tx, 572), "mouadah2003.github.io", font=font(False, 22), fill=COPPER)
    out = ROOT / "assets" / "og.png"
    img.save(out, optimize=True)
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
