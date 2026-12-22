"""Generate clean frameless dark-emerald gradient Izoh icons."""
from PIL import Image, ImageDraw, ImageFont
import pathlib

OUT = pathlib.Path(__file__).resolve().parent.parent / "icons"
OUT.mkdir(parents=True, exist_ok=True)

C_START = (31, 86, 71)   # #1F5647
C_END = (11, 34, 28)     # #0B221C
CREAM = (247, 243, 235)  # #F7F3EB

FONT_CANDIDATES = [
    "/system/fonts/NotoSerif-Bold.ttf",
    "/system/fonts/DroidSerif-Bold.ttf",
    "/system/fonts/NotoSerif-Regular.ttf",
    "/data/data/com.termux/files/usr/share/fonts/TTF/DejaVuSerif-Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
    "/system/fonts/Roboto-Bold.ttf",
]


def load_font(px: int):
    for fp in FONT_CANDIDATES:
        if pathlib.Path(fp).exists():
            try:
                return ImageFont.truetype(fp, px)
            except Exception:
                pass
    return ImageFont.load_default(size=px)


def make_gradient(size: int) -> Image.Image:
    small = 64
    grad = Image.new("RGBA", (small, small))
    px = grad.load()
    for y in range(small):
        for x in range(small):
            t = (x * 0.55 + y * 0.45) / (small - 1)
            r = int(C_START[0] + (C_END[0] - C_START[0]) * t)
            g = int(C_START[1] + (C_END[1] - C_START[1]) * t)
            b = int(C_START[2] + (C_END[2] - C_START[2]) * t)
            px[x, y] = (r, g, b, 255)
    return grad.resize((size, size), Image.BICUBIC)


def render_icon(size: int, rounded: bool = True, maskable: bool = False):
    scale = 4
    S = size * scale
    img = make_gradient(S)

    if rounded:
        mask = Image.new("L", (S, S), 0)
        md = ImageDraw.Draw(mask)
        md.rounded_rectangle((0, 0, S - 1, S - 1), radius=int(S * 0.22), fill=255)
        bg = Image.new("RGBA", (S, S), (0, 0, 0, 0))
        bg.paste(img, (0, 0), mask)
        img = bg

    draw = ImageDraw.Draw(img)

    if size >= 180:
        font_px = int(S * (0.19 if maskable else 0.23))
        font = load_font(font_px)
        line1 = "izohli"
        line2 = "lug\u2018at"
        b1 = draw.textbbox((0, 0), line1, font=font)
        b2 = draw.textbbox((0, 0), line2, font=font)
        w1, h1 = b1[2] - b1[0], b1[3] - b1[1]
        w2, h2 = b2[2] - b2[0], b2[3] - b2[1]
        gap = int(S * (0.045 if maskable else 0.055))
        total_h = h1 + gap + h2
        top = (S - total_h) / 2
        draw.text(((S - w1) / 2 - b1[0], top - b1[1]), line1, font=font, fill=CREAM)
        draw.text(((S - w2) / 2 - b2[0], top + h1 + gap - b2[1]), line2, font=font, fill=CREAM)
    else:
        font = load_font(int(S * 0.62))
        txt = "I."
        b = draw.textbbox((0, 0), txt, font=font)
        w, h = b[2] - b[0], b[3] - b[1]
        draw.text(((S - w) / 2 - b[0], (S - h) / 2 - b[1]), txt, font=font, fill=CREAM)

    return img.resize((size, size), Image.LANCZOS)


targets = [
    ("icon-512.png", 512, True, False),
    ("icon-192.png", 192, True, False),
    ("icon-512-maskable.png", 512, False, True),
    ("icon-192-maskable.png", 192, False, True),
    ("apple-touch-icon.png", 180, False, True),
    ("favicon-32.png", 32, True, False),
    ("favicon-16.png", 16, True, False),
]

for name, sz, rnd, msk in targets:
    out = render_icon(sz, rounded=rnd, maskable=msk)
    out.save(OUT / name, "PNG", optimize=True)
    print(f"[+] {name} ({sz}x{sz})")
