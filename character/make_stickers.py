import math
import sys
from pathlib import Path
from typing import List, Literal, Optional, Tuple

from PIL import Image, ImageDraw, ImageFilter, ImageFont
from pydantic import BaseModel

SS = 2
SIZE = 512
W = SIZE * SS
INK = (28, 24, 36, 255)
CREAM = (255, 248, 231, 255)
FUTURA = "/System/Library/Fonts/Supplemental/Futura.ttc"

Shape = Literal["circle", "pill", "burst", "shield", "bubble", "star", "bolt", "heart"]
RGBA = Tuple[int, int, int, int]


class Sticker(BaseModel):
    file: str
    shape: Shape
    fill: RGBA
    lines: List[str] = []
    small: Optional[str] = None
    text: RGBA = CREAM
    font: str = FUTURA
    font_index: int = 4


STICKERS: List[Sticker] = [
    Sticker(file="01-tech-support.png", shape="circle", fill=(22, 140, 134, 255), lines=["TECH", "SUPPORT"], small="2020"),
    Sticker(file="02-business-analyst.png", shape="pill", fill=(240, 176, 38, 255), lines=["BUSINESS", "ANALYST"], small="2022", text=INK),
    Sticker(file="03-qa-analyst.png", shape="burst", fill=(232, 76, 61, 255), lines=["QA", "ANALYST"], small="2025"),
    Sticker(file="04-60-articles.png", shape="shield", fill=(46, 84, 170, 255), lines=["60", "ARTICLES"], small="MIGRATED SOLO"),
    Sticker(file="05-ai-automation.png", shape="bubble", fill=(132, 72, 196, 255), lines=["AI", "AUTOMATION"], small="NOW"),
    Sticker(file="06-python.png", shape="pill", fill=(78, 160, 92, 255), lines=["PYTHON"]),
    Sticker(file="07-vilnius.png", shape="heart", fill=(236, 98, 140, 255), lines=["VILNIUS"]),
    Sticker(file="08-star.png", shape="star", fill=(250, 204, 21, 255)),
    Sticker(file="09-bolt.png", shape="bolt", fill=(255, 128, 32, 255)),
]


def star_points(cx: float, cy: float, r_out: float, r_in: float, n: int, rot: float = -90) -> List[Tuple[float, float]]:
    pts = []
    for i in range(n * 2):
        r = r_out if i % 2 == 0 else r_in
        a = math.radians(rot + i * 180 / n)
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def draw_shape(d: ImageDraw.ImageDraw, shape: Shape, color: RGBA, inset: float) -> Tuple[int, int, int, int]:
    c = W / 2
    m = W * 0.14 + inset
    if shape == "circle":
        d.ellipse([m, m, W - m, W - m], fill=color)
        return (int(m), int(m), int(W - m), int(W - m))
    if shape == "pill":
        box = (m, W * 0.30 + inset, W - m, W * 0.70 - inset)
        d.rounded_rectangle(box, radius=(box[3] - box[1]) / 2, fill=color)
        return tuple(int(v) for v in box)  # type: ignore[return-value]
    if shape == "burst":
        d.polygon(star_points(c, c, W / 2 - m, W / 2 - m - W * 0.06, 18), fill=color)
        return (int(W * 0.24), int(W * 0.24), int(W * 0.76), int(W * 0.76))
    if shape == "shield":
        top, bot, l, r = m * 0.9, W - m * 0.8, m * 1.05, W - m * 1.05
        pts = [(l, top + W * 0.06), (c, top), (r, top + W * 0.06), (r, W * 0.55), (c, bot), (l, W * 0.55)]
        d.polygon(pts, fill=color)
        return (int(l + W * 0.06), int(top + W * 0.1), int(r - W * 0.06), int(W * 0.66))
    if shape == "bubble":
        box = (m, m * 1.15, W - m, W * 0.72 - inset)
        d.rounded_rectangle(box, radius=W * 0.12 - inset * 0.5, fill=color)
        tail = [(W * 0.30, box[3] - 2), (W * 0.24 + inset * 0.3, W * 0.88 - inset * 1.4), (W * 0.48, box[3] - 2)]
        d.polygon(tail, fill=color)
        return tuple(int(v) for v in box)  # type: ignore[return-value]
    if shape == "star":
        if inset == 0:
            d.polygon(star_points(c, c * 1.04, W / 2 - m, (W / 2 - m) * 0.48, 5), fill=color)
        else:
            d.polygon(star_points(c, c * 1.04, W / 2 - m, (W / 2 - m) * 0.48, 5), fill=color, outline=darker(color), width=int(inset))
        return (0, 0, 0, 0)
    if shape == "bolt":
        raw = [(0.60, 0.08), (0.22, 0.56), (0.46, 0.56), (0.36, 0.92), (0.78, 0.40), (0.54, 0.40), (0.66, 0.08)]
        pts = [(c + (x - 0.5) * W * 0.95, c + (y - 0.5) * W * 0.95) for x, y in raw]
        if inset == 0:
            d.polygon(pts, fill=color)
        else:
            d.polygon(pts, fill=color, outline=darker(color), width=int(inset))
        return (0, 0, 0, 0)
    if shape == "heart":
        pts = []
        sc = (W / 2 - m) / 17
        for i in range(200):
            t = 2 * math.pi * i / 200
            x = 16 * math.sin(t) ** 3
            y = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
            pts.append((c + x * sc, c * 0.98 - y * sc))
        d.polygon(pts, fill=color)
        return (int(W * 0.2), int(W * 0.3), int(W * 0.8), int(W * 0.62))
    raise ValueError(shape)


def fit_font(path: str, index: int, text: str, max_w: float, max_h: float) -> ImageFont.FreeTypeFont:
    size = int(max_h)
    while size > 8:
        f = ImageFont.truetype(path, size, index=index)
        l, t, r, b = f.getbbox(text)
        if r - l <= max_w and b - t <= max_h:
            return f
        size -= 4
    return ImageFont.truetype(path, 8, index=index)


def darker(c: RGBA, k: float = 0.72) -> RGBA:
    return (int(c[0] * k), int(c[1] * k), int(c[2] * k), 255)


def dilate(alpha: Image.Image, px: int) -> Image.Image:
    return alpha.filter(ImageFilter.GaussianBlur(px / 2)).point(lambda v: 255 if v > 8 else 0).filter(ImageFilter.GaussianBlur(1.5))


def render(s: Sticker) -> Image.Image:
    body = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    d = ImageDraw.Draw(body)
    box = draw_shape(d, s.shape, darker(s.fill), 0)
    draw_shape(d, s.shape, s.fill, W * 0.018)

    if s.lines:
        l, t, r, b = box
        pad_x = (r - l) * 0.08
        avail_h = (b - t) * (0.74 if s.small else 0.86)
        line_h = avail_h / len(s.lines)
        fonts = [fit_font(s.font, s.font_index, ln, (r - l) - 2 * pad_x, line_h * 0.86) for ln in s.lines]
        common = min(f.size for f in fonts)
        fonts = [ImageFont.truetype(s.font, common if len(ln) > 2 else f.size, index=s.font_index) for ln, f in zip(s.lines, fonts)]
        heights = [f.getbbox(ln)[3] - f.getbbox(ln)[1] for ln, f in zip(s.lines, fonts)]
        gap = line_h * 0.12
        small_f = ImageFont.truetype(FUTURA, int(min(line_h * 0.42, W * 0.065)), index=4) if s.small else None
        small_h = (small_f.getbbox(s.small)[3] - small_f.getbbox(s.small)[1] + gap * 2) if (s.small and small_f) else 0
        total = sum(heights) + gap * (len(heights) - 1) + small_h
        y = (t + b) / 2 - total / 2
        cx = (l + r) / 2
        for ln, f, h in zip(s.lines, fonts, heights):
            bb = f.getbbox(ln)
            x = cx - (bb[2] - bb[0]) / 2 - bb[0]
            yy = y - bb[1]
            shadow = W * 0.008
            d.text((x + shadow, yy + shadow), ln, font=f, fill=darker(s.fill, 0.45))
            d.text((x, yy), ln, font=f, fill=s.text)
            y += h + gap
        if s.small and small_f:
            y += gap
            bb = small_f.getbbox(s.small)
            d.text((cx - (bb[2] - bb[0]) / 2 - bb[0], y - bb[1]), s.small, font=small_f, fill=s.text)

    alpha = body.split()[3]
    white_a = dilate(alpha, int(W * 0.05))
    ink_a = dilate(white_a, int(W * 0.012))
    out = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    out.paste(Image.new("RGBA", (W, W), INK), (0, 0), ink_a)
    out.paste(Image.new("RGBA", (W, W), (255, 255, 255, 255)), (0, 0), white_a)
    out.alpha_composite(body)
    out = out.resize((SIZE, SIZE), Image.LANCZOS)
    bbox = out.split()[3].point(lambda v: 255 if v > 4 else 0).getbbox()
    if bbox:
        pad = 6
        out = out.crop((max(0, bbox[0] - pad), max(0, bbox[1] - pad), min(SIZE, bbox[2] + pad), min(SIZE, bbox[3] + pad)))
    return out


def contact_sheet(images: List[Image.Image], path: Path) -> None:
    cell = 360
    sheet = Image.new("RGBA", (cell * 3, cell * 3), (225, 228, 232, 255))
    d = ImageDraw.Draw(sheet)
    label = ImageFont.truetype(FUTURA, 26, index=4)
    for i, im in enumerate(images):
        cx, cy = (i % 3) * cell, (i // 3) * cell
        th = im.copy()
        th.thumbnail((cell - 50, cell - 50))
        sheet.alpha_composite(th, (cx + (cell - th.width) // 2, cy + (cell - th.height) // 2 + 10))
        d.text((cx + 12, cy + 8), str(i + 1), font=label, fill=INK)
    sheet.save(path)


def main(out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    images = []
    for s in STICKERS:
        im = render(s)
        im.save(out_dir / s.file)
        images.append(im)
    contact_sheet(images, out_dir / "contact.png")
    print(f"wrote {len(images)} stickers + contact.png to {out_dir}")


if __name__ == "__main__":
    main(Path(sys.argv[1]).expanduser() if len(sys.argv) > 1 else Path.home() / "Desktop" / "career-stickers")
