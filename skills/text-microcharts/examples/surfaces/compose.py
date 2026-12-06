#!/usr/bin/env python3
"""Compose in-practice chart text from Konstrukt · Text primitives.

Tokenomics values are transcribed from a real StraatBot weekly Slack post
(Hermes agent, week ending 11-29). Daily series under the 30-day spark and
the per-week mini-bars are reconstructed so the primitives can draw them;
KPI totals, peak label, and SURFACE / MODEL / PROFILE magnitudes match the
post. The 30-day spark samples to 24 cells; the peak caret is derived with
`peak_col`, not hand-counted.
"""

from __future__ import annotations

import sys
from pathlib import Path

def _repo_root() -> Path:
    here = Path(__file__).resolve()
    for path in [here.parent, *here.parents]:
        if (path / "src" / "text" / "renderer.py").is_file():
            return path
    raise FileNotFoundError("could not find konstrukt src/text/renderer.py")


ROOT = _repo_root()
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from text.lint import lint, width  # noqa: E402
from text.renderer import annotate, hbar, peak_col, pill, row, spark  # noqa: E402

CHAT = 44
PHONE = 34


# Unique peak 4.2M on 11-12 (index 11 of Nov 1–30).
TOK_DAY = [
    1.1, 1.3, 1.5, 1.6, 1.9, 2.3, 2.7, 3.0, 3.4, 3.7, 3.9, 4.2,
    3.5, 3.1, 2.2, 1.8, 1.6, 1.9, 2.1, 1.9, 1.7, 1.5, 1.4, 1.6,
    1.8, 2.0, 1.7, 1.4, 1.3, 1.8,
]

# Week-start labels and totals as posted. Daily splits are reconstructed so
# `spark` can draw a 7-cell week on one shared scale (peak day ~3.5M in
# week 11-09); the numbers on the right are the posted week totals.
WEEKS = [
    ("10-26", [0.12, 0.14, 0.16, 0.15, 0.15, 0.14, 0.14], "1.0M"),
    ("11-02", [1.4, 1.8, 2.1, 2.4, 2.2, 1.7, 1.4], "13.0M"),
    ("11-09", [1.8, 2.4, 2.8, 3.5, 2.9, 2.0, 1.5], "16.9M"),
    ("11-16", [1.6, 1.8, 1.5, 1.7, 1.4, 1.3, 1.1], "10.4M"),
    ("11-23", [1.5, 1.7, 1.6, 1.8, 1.4, 1.2, 1.0], "10.2M"),
    ("11-30", [2.7, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0], "2.7M"),
]


def _head(left: str, right: str, cols: int) -> str:
    gap = cols - width(left) - width(right)
    if gap < 1:
        return f"{left} {right}"[:cols]
    return f"{left}{' ' * gap}{right}"


def tokenomics(cols: int = CHAT) -> str:
    assert TOK_DAY.index(max(TOK_DAY)) == 11
    watch = f"{pill('watch')} 11-29"
    lines = [
        _head("TOKENOMICS", watch, cols),
        "─" * cols,
        "  11-01 → 11-30  30 days",
    ]
    sp = spark(TOK_DAY, n=24)
    prefix = "  tok/day "
    spark_line = f"{prefix}{sp}  1.8M/d"
    lines.append(
        annotate(spark_line, width(prefix) + peak_col(sp), "peak 11-12 4.2M", width=cols)
    )
    lines.extend(
        [
            "",
            "  30d  54.3M tok  $16.11 booked  821 sess",
            "  7d   11.2M tok  $3.19  +17% vs prior",
            "  yday  1.6M tok  $0.47  20 sess",
            "",
            "  tokens by week · one scale",
        ]
    )
    hi = max(v for _, vals, _ in WEEKS for v in vals)
    for name, vals, total in WEEKS:
        bar = spark(vals, n=7, low=0, high=hi)
        lines.append(f"  {name}  {bar}  {total}")
    lines.append("")

    def section(title: str, items: list[tuple[str, float, str]]) -> None:
        lines.append(f"  {title}")
        top = 53.9
        for label, mag, txt in items:
            lines.append(row(label, txt, hbar(mag, top), label_w=22))

    section(
        "SURFACE",
        [("slack", 33.1, "33.1M"), ("cron", 19.5, "19.5M"), ("oneshot", 0.578, "578K")],
    )
    section(
        "MODEL",
        [
            ("v4-flash", 53.9, "53.9M"),
            ("abliterated-model-1a", 0.194, "194K"),
            ("opus-5-5", 0.164, "164K"),
        ],
    )
    section(
        "PROFILE",
        [("straatbot", 39.1, "39.1M"), ("loopbot", 9.1, "9.1M"), ("sonebot", 4.3, "4.3M")],
    )
    lines.extend(["", "  ! Hermes under-reports Claude spend..."])
    return "\n".join(lines)


def _thin(label: str, pct: int, cells: int = 14, cols: int = PHONE) -> str:
    filled = round(pct / 100 * cells)
    on, off, mark = "━", "─", "┃"
    if filled <= cells:
        bar = on * filled + off * (cells - filled) + mark
    else:
        bar = on * cells + mark + on * (filled - cells)
    left = f"{label:<4} {bar}"
    right = f"{pct}%"
    pad = cols - width(left) - width(right)
    return left + " " * max(1, pad) + right


def macros_phone(cols: int = PHONE) -> str:
    """Recommended thin-bar + target meal log, fitted to the phone budget."""
    return "\n".join(
        [
            "DINNER  +780 kcal",
            "52p · 64c · 34f",
            "",
            "TODAY" + " " * 14 + "┃ = target",
            _thin("pro", 81, cols=cols),
            _thin("kcal", 109, cols=cols),
            _thin("carb", 117, cols=cols),
            _thin("fat", 143, cols=cols),
            "→ 38g protein to go",
        ]
    )


def assert_clean(text: str, budget: int, label: str) -> None:
    issues = lint(text, budget)
    if issues:
        dump = "\n".join(f"  {width(ln):2} {ln}" for ln in text.splitlines())
        raise SystemExit(f"{label} lint failed at {budget}:\n{issues}\n{dump}")


def main() -> int:
    here = Path(__file__).resolve().parent
    examples = here.parent
    tok = tokenomics()
    assert_clean(tok, CHAT, "tokenomics")
    (examples / "tokenomics.txt").write_text(tok + "\n", encoding="utf-8")
    phone = macros_phone()
    assert_clean(phone, PHONE, "macros-phone")
    (examples / "macros" / "03-phone.txt").write_text(phone + "\n", encoding="utf-8")
    print(f"tokenomics  {max(width(l) for l in tok.splitlines())} cols")
    print(tok)
    print("---")
    print(f"macros-phone  {max(width(l) for l in phone.splitlines())} cols")
    print(phone)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
