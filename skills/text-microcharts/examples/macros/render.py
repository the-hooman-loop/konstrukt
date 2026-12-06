#!/usr/bin/env python3
"""Render Macros chat-message PNGs for the text-microcharts skill.

Looks like a Slack / Grok Bot reply: sender row + a monospace code block.
Phone width 390 CSS px at 2x. Pillow + JetBrains Mono / Inter (no browser).

  python3 skills/text-microcharts/examples/macros/render.py
"""

from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCALE = 2
CSS_WIDTH = 390
WIDTH = CSS_WIDTH * SCALE

BG = (245, 245, 240)
SURFACE = (255, 255, 255)
INK = (10, 10, 10)
MUTED = (106, 106, 106)
ACCENT = (5, 112, 121)
ON_ACCENT = (255, 255, 255)
CODE_BG = (30, 30, 34)
CODE_FG = (230, 230, 224)

FONT_MONO = "/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-Regular.ttf"
FONT_SANS = "/usr/share/fonts/truetype/macos/Inter-Medium.ttf"

# Spark rows need extra line box so the 8-level ladder has height (R13).
LINE_HEIGHT = {
    "01-rejected": 1.22,
    "02-liked": 1.38,
    "03-recommended": 1.22,
    "04-seven-day": 1.22,
}

EXAMPLES = (
    "01-rejected",
    "02-liked",
    "03-recommended",
    "04-seven-day",
)


def _font(path: str, px: int):
    from PIL import ImageFont
    return ImageFont.truetype(path, px)


def _text_size(font, text: str) -> tuple[int, int]:
    bbox = font.getbbox(text)
    return bbox[2] - bbox[0], bbox[3] - bbox[1]


def render_card(text: str, line_height: float):
    from PIL import Image, ImageDraw

    pad = 12 * SCALE
    border = 2 * SCALE
    outer = 12 * SCALE
    meta_gap = 8 * SCALE
    av = 22 * SCALE
    pre_pad_x = 11 * SCALE
    pre_pad_y = 11 * SCALE
    code_size = int(12.5 * SCALE)
    who_size = 13 * SCALE
    via_size = 9 * SCALE

    mono = _font(FONT_MONO, code_size)
    sans = _font(FONT_SANS, who_size)
    via_font = _font(FONT_MONO, via_size)

    lines = text.rstrip("\n").split("\n")
    line_px = max(int(code_size * line_height), code_size + 2)
    pre_w_text = max((_text_size(mono, ln)[0] if ln else 0) for ln in lines)
    pre_h_text = line_px * len(lines)

    inner_w = max(pre_w_text + 2 * pre_pad_x, 300 * SCALE)
    # Cap to the phone column; shrink type one step if a line overflows.
    max_inner = WIDTH - 2 * outer - 2 * border - 2 * pad
    code_font = mono
    if inner_w > max_inner:
        code_size = int(11.5 * SCALE)
        code_font = _font(FONT_MONO, code_size)
        line_px = max(int(code_size * line_height), code_size + 2)
        pre_w_text = max((_text_size(code_font, ln)[0] if ln else 0) for ln in lines)
        pre_h_text = line_px * len(lines)
        inner_w = max_inner

    pre_w = min(max(inner_w, pre_w_text + 2 * pre_pad_x), max_inner)
    pre_h = pre_h_text + 2 * pre_pad_y

    meta_h = av
    card_w = pre_w + 2 * pad
    card_h = pad + meta_h + 10 * SCALE + pre_h + pad
    img_w = card_w + 2 * outer + 2 * border
    # Keep phone-column width even if the card is narrower.
    img_w = max(img_w, WIDTH)
    img_h = card_h + 2 * outer + 2 * border

    im = Image.new("RGB", (img_w, img_h), BG)
    d = ImageDraw.Draw(im)

    card_x = (img_w - (card_w + 2 * border)) // 2
    card_y = outer
    d.rectangle(
        [card_x, card_y, card_x + card_w + 2 * border - 1, card_y + card_h + 2 * border - 1],
        fill=INK,
    )
    d.rectangle(
        [card_x + border, card_y + border,
         card_x + border + card_w - 1, card_y + border + card_h - 1],
        fill=SURFACE,
    )

    cx = card_x + border + pad
    cy = card_y + border + pad

    d.rectangle([cx, cy, cx + av - 1, cy + av - 1], fill=ACCENT)
    mb = sans.getbbox("M")
    d.text(
        (cx + (av - (mb[2] - mb[0])) / 2 - mb[0],
         cy + (av - (mb[3] - mb[1])) / 2 - mb[1]),
        "M",
        font=sans,
        fill=ON_ACCENT,
    )

    d.text((cx + av + meta_gap, cy + (av - who_size) / 2 - 1), "Macros", font=sans, fill=INK)
    via = "GROK BOT · SLACK"
    vw, vh = _text_size(via_font, via)
    d.text(
        (cx + pre_w - vw, cy + (av - vh) / 2),
        via,
        font=via_font,
        fill=MUTED,
    )

    pre_x = cx
    pre_y = cy + meta_h + 10 * SCALE
    d.rectangle(
        [pre_x, pre_y, pre_x + pre_w - 1, pre_y + pre_h - 1],
        fill=CODE_BG,
    )

    # Anchor each line from the font's ascent so empty lines still occupy a row.
    ascent, _ = code_font.getmetrics()
    tx = pre_x + pre_pad_x
    ty = pre_y + pre_pad_y
    for i, ln in enumerate(lines):
        d.text((tx, ty + i * line_px + (line_px - ascent) // 2), ln, font=code_font, fill=CODE_FG)

    return im


def compress(im):
    from PIL import Image
    return im.quantize(
        colors=48,
        method=Image.Quantize.MAXCOVERAGE,
        dither=Image.Dither.NONE,
    )


def main() -> int:
    try:
        from PIL import Image  # noqa: F401
    except ImportError:
        import subprocess
        subprocess.check_call([sys.executable, "-m", "pip", "install", "--quiet", "pillow"])
        from PIL import Image  # noqa: F401

    from PIL import Image as PILImage

    for stem in EXAMPLES:
        text = (HERE / f"{stem}.txt").read_text(encoding="utf-8")
        im = render_card(text, LINE_HEIGHT[stem])
        im = compress(im)
        out = HERE / f"{stem}.png"
        im.save(out, "PNG", optimize=True, compress_level=9)
        print(f"{out.relative_to(HERE.parents[3])}  {out.stat().st_size} bytes  {PILImage.open(out).size}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
