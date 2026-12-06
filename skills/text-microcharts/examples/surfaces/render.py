#!/usr/bin/env python3
"""Render in-context surface mockups for the text-microcharts skill.

Three channels, one look each: Slack (dark message + code block), a terminal
window with a prompt, Telegram (phone + bot bubble). Generic chrome — no
product logos. Square Konstrukt traffic lights on the terminal.

  python3 skills/text-microcharts/examples/surfaces/render.py
"""

from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
EXAMPLES = HERE.parent


def _repo_root() -> Path:
    for path in [HERE, *HERE.parents]:
        if (path / "src" / "text" / "renderer.py").is_file():
            return path
    raise FileNotFoundError("could not find konstrukt src/text/renderer.py")


ROOT = _repo_root()
SCALE = 2

FONT_MONO = "/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-Regular.ttf"
FONT_MONO_MED = "/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-Medium.ttf"
FONT_SANS = "/usr/share/fonts/truetype/macos/Inter-Regular.ttf"
FONT_SANS_MED = "/usr/share/fonts/truetype/macos/Inter-Medium.ttf"
FONT_SANS_SEMI = "/usr/share/fonts/truetype/macos/Inter-SemiBold.ttf"
FONT_SANS_BOLD = "/usr/share/fonts/truetype/macos/Inter-Bold.ttf"

ORIGINAL_SRC = Path(
    "/home/ubuntu/.cursor/projects/agent-repos-konstrukt/assets/"
    "cc6bea28d0dea3cc86d9ae06bd4d7d316f05d1ec65f5f029b1077a5735fabb15.png"
)

# Slack-like dark (not a Slack clone — no hash-S mark).
SLACK = {
    "page": (26, 26, 30),
    "text": (209, 210, 211),
    "name": (232, 232, 232),
    "muted": (171, 171, 173),
    "code_bg": (34, 37, 41),
    "code_fg": (232, 232, 226),
    "code_border": (58, 60, 64),
    "badge_bg": (44, 45, 48),
    "badge_fg": (171, 171, 173),
    "badge_border": (63, 65, 69),
    "avatar": (180, 82, 42),
    "on_avatar": (255, 255, 255),
}

# Telegram-like dark phone.
TG = {
    "bezel": (18, 18, 18),
    "page": (14, 22, 33),
    "header": (23, 33, 43),
    "text": (228, 236, 242),
    "name": (107, 178, 242),
    "muted": (109, 127, 143),
    "bubble_in": (24, 37, 51),
    "bubble_out": (43, 82, 120),
    "pre_bg": (19, 30, 42),
    "pre_fg": (228, 236, 242),
    "rule": (36, 52, 68),
}

# Terminal: atelier dark, square chrome.
TERM = {
    "desk": (36, 36, 34),
    "chrome": (22, 22, 20),
    "page": (10, 10, 10),
    "ink": (230, 230, 224),
    "muted": (138, 138, 138),
    "accent": (5, 112, 121),
    "border": (58, 58, 54),
    "close": (179, 38, 30),
    "min": (122, 78, 0),
    "max": (47, 107, 58),
}


def _px(n: float) -> int:
    return int(round(n * SCALE))


def _font(path: str, css_px: float):
    from PIL import ImageFont
    return ImageFont.truetype(path, _px(css_px))


def _size(font, text: str) -> tuple[int, int]:
    bbox = font.getbbox(text)
    return bbox[2] - bbox[0], bbox[3] - bbox[1]


def _center_text(d, xy, box, text, font, fill):
    x, y = xy
    w, h = box
    tw, th = _size(font, text)
    bbox = font.getbbox(text)
    d.text(
        (x + (w - tw) / 2 - bbox[0], y + (h - th) / 2 - bbox[1]),
        text,
        font=font,
        fill=fill,
    )


def _wrap(font, text: str, max_w: int) -> list[str]:
    lines = []
    for para in text.split("\n"):
        if para == "":
            lines.append("")
            continue
        words = para.split(" ")
        cur = words[0]
        for w in words[1:]:
            trial = f"{cur} {w}"
            if _size(font, trial)[0] <= max_w:
                cur = trial
            else:
                lines.append(cur)
                cur = w
        lines.append(cur)
    return lines


def _ensure_pillow():
    try:
        from PIL import Image  # noqa: F401
    except ImportError:
        import subprocess
        subprocess.check_call([sys.executable, "-m", "pip", "install", "--quiet", "pillow"])


def compress(im):
    from PIL import Image
    return im.quantize(
        colors=64,
        method=Image.Quantize.MAXCOVERAGE,
        dither=Image.Dither.NONE,
    )


def save(im, path: Path) -> None:
    from PIL import Image as PILImage
    path.parent.mkdir(parents=True, exist_ok=True)
    out = compress(im)
    out.save(path, "PNG", optimize=True, compress_level=9)
    info = PILImage.open(path)
    print(f"{path.relative_to(ROOT)}  {path.stat().st_size} bytes  {info.size}")


def _code_block(d, x, y, w, h, lines, mono, line_px, fg, bg, border, pad_x, pad_y, radius=0):
    box = [x, y, x + w - 1, y + h - 1]
    if radius:
        d.rounded_rectangle(box, radius=radius, fill=bg, outline=border, width=_px(1))
    else:
        d.rectangle(box, fill=bg, outline=border, width=_px(1))
    ascent, _ = mono.getmetrics()
    tx = x + pad_x
    ty = y + pad_y
    for i, ln in enumerate(lines):
        d.text((tx, ty + i * line_px + (line_px - ascent) // 2), ln, font=mono, fill=fg)
    return h


def render_slack(
    messages: list[dict],
    css_width: int = 520,
    spark_lh: float = 1.42,
) -> "Image.Image":
    """messages: {name, initial, time, body, code, footer?, code_lh?}"""
    from PIL import Image, ImageDraw

    W = css_width * SCALE
    pad = _px(16)
    av = _px(36)
    gap = _px(10)
    name_font = _font(FONT_SANS_BOLD, 15)
    body_font = _font(FONT_SANS, 15)
    time_font = _font(FONT_SANS, 12)
    badge_font = _font(FONT_SANS_SEMI, 10)
    mono = _font(FONT_MONO, 12.5)
    code_pad_x, code_pad_y = _px(12), _px(12)
    radius = _px(6)
    text_x = pad + av + gap
    text_w = W - text_x - pad

    # Measure.
    blocks = []
    total_h = pad
    for i, msg in enumerate(messages):
        has_spark = any(ch in "▁▂▃▄▅▆▇█" for ch in msg["code"])
        lh = msg.get("code_lh", spark_lh if has_spark else 1.32)
        line_px = max(int(_px(12.5) * lh), _px(12.5) + 2)
        code_lines = msg["code"].rstrip("\n").split("\n")
        # Shrink mono until the longest line fits the code box.
        code_font = mono
        code_size = 12.5
        max_code_w = text_w - 2 * code_pad_x - _px(4)
        while code_size >= 9.5:
            code_font = _font(FONT_MONO, code_size)
            longest = max((_size(code_font, ln)[0] if ln else 0) for ln in code_lines)
            if longest <= max_code_w:
                break
            code_size -= 0.5
            line_px = max(int(_px(code_size) * lh), _px(code_size) + 2)
        body_lines = _wrap(body_font, msg["body"], text_w)
        footer = msg.get("footer") or ""
        footer_lines = _wrap(body_font, footer, text_w) if footer else []
        body_lh = _px(22)
        code_h = line_px * len(code_lines) + 2 * code_pad_y
        code_w = text_w
        header_h = av
        body_h = body_lh * max(1, len(body_lines))
        footer_h = body_lh * len(footer_lines) if footer_lines else 0
        gap_body = _px(8)
        block_h = header_h + gap_body + body_h + _px(8) + code_h
        if footer_h:
            block_h += _px(10) + footer_h
        blocks.append(
            {
                "msg": msg,
                "body_lines": body_lines,
                "footer_lines": footer_lines,
                "code_lines": code_lines,
                "code_font": code_font,
                "line_px": line_px,
                "code_h": code_h,
                "code_w": code_w,
                "body_lh": body_lh,
                "header_h": header_h,
                "y": total_h,
            }
        )
        total_h += block_h + (_px(18) if i < len(messages) - 1 else pad)

    im = Image.new("RGB", (W, total_h), SLACK["page"])
    d = ImageDraw.Draw(im)

    for b in blocks:
        msg = b["msg"]
        y = b["y"]
        # Avatar
        d.rectangle([pad, y, pad + av - 1, y + av - 1], fill=SLACK["avatar"])
        _center_text(d, (pad, y), (av, av), msg["initial"], name_font, SLACK["on_avatar"])

        # Name + AGENT + time
        nx = text_x
        ny = y + _px(2)
        d.text((nx, ny), msg["name"], font=name_font, fill=SLACK["name"])
        nw = _size(name_font, msg["name"])[0]
        bx = nx + nw + _px(8)
        badge = "AGENT"
        bw, bh = _size(badge_font, badge)
        badge_h = bh + _px(4)
        badge_w = bw + _px(8)
        by = ny + _px(3)
        d.rounded_rectangle(
            [bx, by, bx + badge_w, by + badge_h],
            radius=_px(2),
            fill=SLACK["badge_bg"],
            outline=SLACK["badge_border"],
            width=_px(1),
        )
        _center_text(d, (bx, by), (badge_w, badge_h), badge, badge_font, SLACK["badge_fg"])
        tx = bx + badge_w + _px(8)
        d.text((tx, ny + _px(3)), msg["time"], font=time_font, fill=SLACK["muted"])

        # Body
        by_text = y + b["header_h"] + _px(4)
        for i, ln in enumerate(b["body_lines"]):
            d.text((text_x, by_text + i * b["body_lh"]), ln, font=body_font, fill=SLACK["text"])
        code_y = by_text + len(b["body_lines"]) * b["body_lh"] + _px(8)
        _code_block(
            d, text_x, code_y, b["code_w"], b["code_h"],
            b["code_lines"], b["code_font"], b["line_px"],
            SLACK["code_fg"], SLACK["code_bg"], SLACK["code_border"],
            code_pad_x, code_pad_y, radius=radius,
        )
        if b["footer_lines"]:
            fy = code_y + b["code_h"] + _px(10)
            for i, ln in enumerate(b["footer_lines"]):
                d.text(
                    (text_x, fy + i * b["body_lh"]),
                    ln,
                    font=body_font,
                    fill=SLACK["muted"],
                )
    return im


def render_telegram(user_text: str, bot_name: str, code: str, css_width: int = 390) -> "Image.Image":
    from PIL import Image, ImageDraw

    W = css_width * SCALE
    bezel = _px(10)
    inner_w = W - 2 * bezel
    header_h = _px(52)
    status_h = _px(28)
    pad = _px(10)
    name_font = _font(FONT_SANS_SEMI, 13)
    meta_font = _font(FONT_SANS, 11)
    body_font = _font(FONT_SANS, 14)
    mono = _font(FONT_MONO, 11)
    time_font = _font(FONT_SANS, 10)

    code_lines = code.rstrip("\n").split("\n")
    lh = 1.26 if any(ch in "▁▂▃▄▅▆▇█━" for ch in code) else 1.2
    code_size = 11.0
    bubble_w = inner_w - _px(28)
    pre_pad_x, pre_pad_y = _px(10), _px(8)
    while code_size >= 8.5:
        mono = _font(FONT_MONO, code_size)
        longest = max((_size(mono, ln)[0] if ln else 0) for ln in code_lines)
        if longest <= bubble_w - 2 * pre_pad_x - _px(16):
            break
        code_size -= 0.4
    line_px = max(int(_px(code_size) * lh), _px(code_size) + 2)
    pre_h = line_px * len(code_lines) + 2 * pre_pad_y

    user_font = body_font
    user_lines = _wrap(user_font, user_text, _px(200))
    user_lh = _px(20)
    user_h = user_lh * len(user_lines) + _px(16)
    user_w = max(_size(user_font, ln)[0] for ln in user_lines) + _px(24)

    name_h = _px(18)
    time_h = _px(16)
    bot_h = name_h + _px(6) + pre_h + time_h + _px(12)
    bot_w = bubble_w

    content_h = status_h + header_h + pad + user_h + pad + bot_h + _px(28)
    H = content_h + 2 * bezel

    im = Image.new("RGB", (W, H), TG["bezel"])
    d = ImageDraw.Draw(im)
    sx, sy = bezel, bezel
    d.rectangle([sx, sy, sx + inner_w - 1, sy + content_h - 1], fill=TG["page"])

    # Status bar
    d.text((sx + _px(16), sy + _px(8)), "8:14", font=meta_font, fill=TG["text"])
    d.text((sx + inner_w - _px(56), sy + _px(8)), "●●●", font=meta_font, fill=TG["muted"])

    # Header
    hy = sy + status_h
    d.rectangle([sx, hy, sx + inner_w - 1, hy + header_h - 1], fill=TG["header"])
    d.line([(sx, hy + header_h - 1), (sx + inner_w - 1, hy + header_h - 1)], fill=TG["rule"], width=_px(1))
    chev = _font(FONT_SANS, 20)
    d.text((sx + _px(12), hy + _px(12)), "<", font=chev, fill=TG["name"])
    av_s = _px(28)
    av_x = sx + _px(36)
    av_y = hy + (header_h - av_s) // 2
    d.rectangle([av_x, av_y, av_x + av_s - 1, av_y + av_s - 1], fill=SLACK["avatar"])
    _center_text(d, (av_x, av_y), (av_s, av_s), bot_name[:1], _font(FONT_SANS_BOLD, 14), (255, 255, 255))
    d.text((av_x + av_s + _px(8), hy + _px(8)), bot_name, font=_font(FONT_SANS_SEMI, 16), fill=TG["text"])
    d.text((av_x + av_s + _px(8), hy + _px(28)), "bot", font=meta_font, fill=TG["muted"])

    y = hy + header_h + pad
    # Outgoing user bubble (right)
    ux = sx + inner_w - pad - user_w
    d.rounded_rectangle(
        [ux, y, ux + user_w - 1, y + user_h - 1],
        radius=_px(12),
        fill=TG["bubble_out"],
    )
    for i, ln in enumerate(user_lines):
        d.text((ux + _px(12), y + _px(8) + i * user_lh), ln, font=user_font, fill=TG["text"])

    y += user_h + pad
    # Incoming bot bubble
    bx = sx + pad
    d.rounded_rectangle(
        [bx, y, bx + bot_w - 1, y + bot_h - 1],
        radius=_px(12),
        fill=TG["bubble_in"],
    )
    d.text((bx + _px(12), y + _px(8)), bot_name, font=name_font, fill=TG["name"])
    pre_x = bx + _px(8)
    pre_y = y + name_h + _px(6)
    pre_w = bot_w - _px(16)
    d.rectangle(
        [pre_x, pre_y, pre_x + pre_w - 1, pre_y + pre_h - 1],
        fill=TG["pre_bg"],
    )
    ascent, _ = mono.getmetrics()
    for i, ln in enumerate(code_lines):
        d.text(
            (pre_x + pre_pad_x, pre_y + pre_pad_y + i * line_px + (line_px - ascent) // 2),
            ln,
            font=mono,
            fill=TG["pre_fg"],
        )
    d.text((bx + bot_w - _px(40), y + bot_h - time_h - _px(2)), "8:14", font=time_font, fill=TG["muted"])

    # Home indicator
    bar_w = _px(110)
    bar_y = sy + content_h - _px(12)
    d.rounded_rectangle(
        [(W - bar_w) // 2, bar_y, (W + bar_w) // 2, bar_y + _px(4)],
        radius=_px(2),
        fill=TG["muted"],
    )
    return im


def render_terminal(prompt: str, output: str, title: str, css_width: int = 720) -> "Image.Image":
    from PIL import Image, ImageDraw

    mono = _font(FONT_MONO, 11)
    mono_med = _font(FONT_MONO_MED, 11)
    title_font = _font(FONT_SANS, 12)
    lines = output.rstrip("\n").split("\n")
    lh = 1.34
    line_px = max(int(_px(11) * lh), _px(11) + 2)
    pad_x, pad_y = _px(14), _px(12)
    chrome_h = _px(32)
    # Terminal budget is 78 columns; size the window to that, not to the
    # 44-col board, so the unused columns read as the channel.
    col_w = max(_size(mono, "M")[0], 1)
    inner_w = 78 * col_w + 2 * pad_x
    win_w = inner_w + _px(2)
    body_h = line_px * (len(lines) + 2) + 2 * pad_y  # prompt + blank + output
    win_h = chrome_h + body_h
    W = win_w + _px(24)
    H = win_h + _px(24)

    im = Image.new("RGB", (W, H), TERM["desk"])
    d = ImageDraw.Draw(im)
    x, y = _px(12), _px(12)
    d.rectangle([x, y, x + win_w - 1, y + win_h - 1], fill=TERM["page"], outline=TERM["border"], width=_px(2))
    d.rectangle([x, y, x + win_w - 1, y + chrome_h - 1], fill=TERM["chrome"])
    d.line([(x, y + chrome_h), (x + win_w - 1, y + chrome_h)], fill=TERM["border"], width=_px(1))

    # Square traffic lights (Konstrukt, not Apple circles).
    lights = [TERM["close"], TERM["min"], TERM["max"]]
    lx = x + _px(10)
    ly = y + _px(10)
    side = _px(10)
    for i, color in enumerate(lights):
        d.rectangle([lx + i * _px(16), ly, lx + i * _px(16) + side - 1, ly + side - 1], fill=color)

    tw = _size(title_font, title)[0]
    d.text(((x + (win_w - tw) / 2), y + _px(8)), title, font=title_font, fill=TERM["muted"])

    tx = x + pad_x
    ty = y + chrome_h + pad_y
    ascent, _ = mono.getmetrics()

    def blit(text, font, fill, row):
        d.text((tx, ty + row * line_px + (line_px - ascent) // 2), text, font=font, fill=fill)

    blit(prompt, mono_med, TERM["accent"], 0)
    for i, ln in enumerate(lines):
        blit(ln, mono, TERM["ink"], i + 2)
    return im


def copy_original(dest: Path, max_css_w: int = 540) -> None:
    from PIL import Image
    src = ORIGINAL_SRC
    if not src.is_file():
        alt = Path("/home/workdir/attachments/image.png")
        src = alt if alt.is_file() else None
    if src is None:
        print("skip original screenshot (source missing)")
        return
    im = Image.open(src)
    if im.mode == "RGBA":
        bg = Image.new("RGB", im.size, SLACK["page"])
        bg.paste(im, mask=im.split()[-1])
        im = bg
    else:
        im = im.convert("RGB")
    max_w = max_css_w * SCALE
    if im.width > max_w:
        h = int(im.height * max_w / im.width)
        im = im.resize((max_w, h), Image.Resampling.LANCZOS)
    save(im, dest)


def main() -> int:
    _ensure_pillow()
    sys.path.insert(0, str(HERE))
    sys.path.insert(0, str(ROOT / "src"))
    import compose

    tok = compose.tokenomics()
    compose.assert_clean(tok, compose.CHAT, "tokenomics")
    (EXAMPLES / "tokenomics.txt").write_text(tok + "\n", encoding="utf-8")

    phone = compose.macros_phone()
    compose.assert_clean(phone, compose.PHONE, "macros-phone")
    (EXAMPLES / "macros" / "03-phone.txt").write_text(phone + "\n", encoding="utf-8")

    rejected = (EXAMPLES / "macros" / "01-rejected.txt").read_text(encoding="utf-8")
    liked = (EXAMPLES / "macros" / "02-liked.txt").read_text(encoding="utf-8")

    from text.renderer import render_board

    board = render_board("unicode")

    slack_tok = render_slack(
        [
            {
                "name": "StraatBot",
                "initial": "S",
                "time": "8:40 AM",
                "body": (
                    "Cronjob Response: Tokenomics micro-chart — weekly (Mon 8:40)\n"
                    "(job_id: b94d752a026c)\n"
                    "\n"
                    "----------"
                ),
                "code": tok,
                "code_lh": 1.42,
                "footer": (
                    'To stop or manage this job, send me a new message '
                    '(e.g. "stop reminder Tokenomics micro-chart — weekly (Mon 8:40)").'
                ),
            }
        ],
        css_width=580,
    )
    save(slack_tok, HERE / "slack-tokenomics.png")

    slack_macros = render_slack(
        [
            {
                "name": "Macros",
                "initial": "M",
                "time": "8:14 AM",
                "body": "Don't — full-block bars fuse into a slab on a phone (R12).",
                "code": rejected,
                "code_lh": 1.22,
            },
            {
                "name": "Macros",
                "initial": "M",
                "time": "8:15 AM",
                "body": "Friday digest — one spark per metric, inside a code block.",
                "code": liked,
                "code_lh": 1.58,
            },
        ],
        css_width=480,
    )
    save(slack_macros, HERE / "slack-macros.png")

    tg = render_telegram(
        user_text="today's log?",
        bot_name="Macros",
        code=phone,
        css_width=390,
    )
    save(tg, HERE / "telegram-macros.png")

    term = render_terminal(
        prompt="$ python3 src/text/cli.py board --encoding unicode",
        output=board,
        title="konstrukt — text",
        css_width=720,
    )
    save(term, HERE / "terminal-board.png")

    copy_original(HERE / "tokenomics-original.png", max_css_w=360)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
