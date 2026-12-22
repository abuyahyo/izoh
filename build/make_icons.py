"""Generate premium dark-green gradient Izoh icons with 'izohli lug‘at' text."""
from PIL import Image, ImageDraw, ImageFont
import pathlib

OUT = pathlib.Path(__file__).resolve().parent.parent / "icons"
OUT.mkdir(parents=True, exist_ok=True)

# Subtle dark emerald leather gradient (top-left -> bottom-right)
C_START = (31, 86, 71)     # #1F5647
C_END = (11, 34, 28)       # #0B221C
CREAM = (247, 243, 235)    # #F7F3EB
GOLD = (200, 161, 101)     # #C8A165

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
    # Fast smooth diagonal gradient using a small base stretched with bicubic
    small = 64
    grad = Image.new("RGBA", (small, small))
    px = grad.load()
    denom = float((small - 1) * 2)
    for y in range(small):
        for x in range(small):
            t = (x * 0.55 + y * 0.45) / (small - 1)
            r = int(C_START[0] + (C_END[0] - C_START[0]) * t)
            g = int(C_START[1] + (C_END[1] - C_START[1]) * t)
            b = int(C_START[2] + (C_END[2] - C_START[2]) * t)
            px[x, y] = (r, g, b, 255)
    return grad.resize((size, size), Image.Resampling.BICUBIC)


def draw_icon(size: int, maskable: bool = False) -> Image.Image:
    S = size * 4
    bg = make_gradient(S)

    if maskable:
        canvas = bg
        scale = 0.76
    else:
        mask = Image.new("L", (S, S), 0)
        ImageDraw.Draw(mask).rounded_rectangle([(0, 0), (S, S)], radius=int(S * 0.19), fill=255)
        canvas = Image.new("RGBA", (S, S), (0, 0, 0, 0))
        canvas.paste(bg, (0, 0), mask)
        scale = 1.0

    d = ImageDraw.Draw(canvas)

    # Subtle embossed gold inner frame on larger icons
    if size >= 180:
        pad = int(S * (0.17 if maskable else 0.085))
        bw = max(2, int(S * 0.009))
        d.rounded_rectangle(
            [(pad, pad), (S - pad, S - pad)],
            radius=int(S * 0.09),
            outline=GOLD + (135,),
            width=bw,
        )

    if size >= 180:
        # Crisp two-line "izohli / lug‘at" serif wordmark
        font_sz = int(S * 0.175 * scale)
        font = load_font(font_sz)
        line1 = "izohli"
        line2 = "lug‘at"

        b1 = d.textbbox((0, 0), line1, font=font)
        b2 = d.textbbox((0, 0), line2, font=font)
        w1, h1 = b1[2] - b1[0], b1[3] - b1[1]
        w2, h2 = b2[2] - b2[0], b2[3] - b2[1]
        gap = int(S * 0.035 * scale)
        rule_h = max(2, int(S * 0.011 * scale))
        rule_w = int(S * 0.22 * scale)
        total_h = h1 + gap + rule_h + gap + h2

        y = (S - total_h) / 2
        d.text(((S - w1) / 2 - b1[0], y - b1[1]), line1, font=font, fill=CREAM)
        y += h1 + gap
        d.rectangle([(S - rule_w) / 2, y, (S + rule_w) / 2, y + rule_h], fill=GOLD)
        y += rule_h + gap
        d.text(((S - w2) / 2 - b2[0], y - b2[1]), line2, font=font, fill=CREAM)
    else:
        # Tiny favicons (16/32px): crisp serif "I." mark
        cx = S * (0.46 if size >= 32 else 0.50)
        cy = S * 0.50
        h = S * 0.54
        stem_w = max(2, S * 0.12)
        serif_w = S * 0.32
        serif_h = max(2, S * 0.065)
        top, bot = cy - h / 2, cy + h / 2
        d.rectangle([cx - stem_w / 2, top + serif_h * 0.3, cx + stem_w / 2, bot - serif_h * 0.3], fill=CREAM)
        d.rectangle([cx - serif_w / 2, top, cx + serif_w / 2, top + serif_h], fill=CREAM)
        d.rectangle([cx - serif_w / 2, bot - serif_h, cx + serif_w / 2, bot], fill=CREAM)
        if size >= 32:
            dot_r = S * 0.055
            d.ellipse([cx + serif_w * 0.54, bot - dot_r * 2, cx + serif_w * 0.54 + dot_r * 2, bot], fill=GOLD)

    return canvas.resize((size, size), Image.Resampling.LANCZOS)


def main():
    targets = [
        ("icon-192.png", 192, False),
        ("icon-512.png", 512, False),
        ("icon-192-maskable.png", 192, True),
        ("icon-512-maskable.png", 512, True),
        ("apple-touch-icon.png", 180, False),
        ("favicon-32.png", 32, False),
        ("favicon-16.png", 16, False),
    ]
    for name, size, maskable in targets:
        img = draw_icon(size, maskable)
        path = OUT / name
        img.save(path, "PNG", optimize=True)
        print(f"  {path.name:<28} {size}x{size}  {path.stat().st_size/1024:.1f} KB")


if __name__ == "__main__":
    main()
