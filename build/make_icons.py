"""Generate original Izoh PWA icons (bookbinding teal + serif 'I.' monogram)."""
from PIL import Image, ImageDraw
import pathlib

OUT = pathlib.Path(__file__).resolve().parent.parent / "icons"
OUT.mkdir(parents=True, exist_ok=True)

TEAL = (30, 77, 69)       # #1E4D45 — deep bookbinding teal
CREAM = (247, 243, 235)   # #F7F3EB — archival paper cream
GOLD = (200, 161, 101)    # #C8A165 — subtle bookmark gold


def draw_icon(size: int, maskable: bool = False) -> Image.Image:
    # Draw at 4x resolution for crisp anti-aliased edges
    S = size * 4
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    if maskable:
        d.rectangle([(0, 0), (S, S)], fill=TEAL)
        scale = 0.72
    else:
        r = int(S * 0.18)
        d.rounded_rectangle([(0, 0), (S, S)], radius=r, fill=TEAL)
        scale = 1.0

    # Subtle inner binding frame (skip on tiny favicons <= 32px)
    if size >= 180:
        pad = int(S * (0.20 if maskable else 0.10))
        bw = max(2, int(S * 0.012))
        d.rounded_rectangle(
            [(pad, pad), (S - pad, S - pad)],
            radius=int(S * 0.08),
            outline=GOLD + (140,),
            width=bw,
        )

    cx = S * (0.46 if size >= 32 else 0.50)
    cy = S * 0.50

    # Classic serif 'I' geometry
    h = S * 0.50 * scale
    stem_w = max(2, S * 0.105 * scale)
    serif_w = S * 0.28 * scale
    serif_h = max(2, S * 0.055 * scale)

    top = cy - h / 2
    bot = cy + h / 2

    # Vertical stem
    d.rectangle([cx - stem_w / 2, top + serif_h * 0.4, cx + stem_w / 2, bot - serif_h * 0.4], fill=CREAM)
    # Top & bottom serifs
    d.rectangle([cx - serif_w / 2, top, cx + serif_w / 2, top + serif_h], fill=CREAM)
    d.rectangle([cx - serif_w / 2, bot - serif_h, cx + serif_w / 2, bot], fill=CREAM)

    # Warm gold period dot ('I.') for dictionary mark
    if size >= 32:
        dot_r = S * 0.048 * scale
        dot_x = cx + serif_w * 0.52 + dot_r * 0.55
        dot_y = bot - dot_r
        d.ellipse([dot_x - dot_r, dot_y - dot_r, dot_x + dot_r, dot_y + dot_r], fill=GOLD)

    return img.resize((size, size), Image.Resampling.LANCZOS)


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
