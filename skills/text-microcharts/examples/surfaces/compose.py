#!/usr/bin/env python3
"""Compose in-practice chart text from Konstrukt · Text primitives.

All figures are sample data for the skill screenshots — not a live report.
The 30-day spark samples to 24 cells; the peak caret is derived with
`peak_col`, not hand-counted. Week mini-bars share one scale.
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


# Unique peak 3.6M on 03-12 (index 11 of Mar 1–30). Sample series.
TOK_DAY = [
    0.8, 0.9, 1.0, 1.1, 1.3, 1.6, 1.9, 2.2, 2.6, 2.9, 3.2, 3.6,
    2.8, 2.4, 1.7, 1.4, 1.2, 1.5, 1.6, 1.4, 1.3, 1.1, 1.0, 1.2,
    1.3, 1.5, 1.3, 1.1, 1.0, 1.2,
]

# Sunday week-starts. Daily splits feed `spark` on one shared scale;
# the numbers on the right are the week totals.
WEEKS = [
    ("02-22", [0.10, 0.11, 0.12, 0.12, 0.12, 0.11, 0.12], "0.8M"),
    ("03-01", [1.1, 1.3, 1.5, 1.6, 1.4, 1.3, 1.2], "9.4M"),
    ("03-08", [1.5, 1.9, 2.3, 3.6, 2.1, 1.3, 1.1], "13.8M"),
    ("03-15", [1.3, 1.4, 1.2, 1.3, 1.1, 1.0, 0.8], "8.1M"),
    ("03-22", [1.2, 1.3, 1.2, 1.4, 1.1, 0.9, 0.7], "7.8M"),
    ("03-29", [1.2, 0.9, 0.0, 0.0, 0.0, 0.0, 0.0], "2.1M"),
]


def _head(left: str, right: str, cols: int) -> str:
    gap = cols - width(left) - width(right)
    if gap < 1:
        return f"{left} {right}"[:cols]
    return f"{left}{' ' * gap}{right}"


def tokenomics(cols: int = CHAT) -> str:
    assert TOK_DAY.index(max(TOK_DAY)) == 11
    watch = f"{pill('watch')} 03-28"
    lines = [
        _head("TOKENOMICS", watch, cols),
        "─" * cols,
        "  03-01 → 03-30  30 days",
    ]
    sp = spark(TOK_DAY, n=24)
    prefix = "  tok/day "
    spark_line = f"{prefix}{sp}  1.2M/d"
    lines.append(
        annotate(spark_line, width(prefix) + peak_col(sp), "peak 03-12 3.6M", width=cols)
    )
    lines.extend(
        [
            "",
            "  30d  41.8M tok  $12.40 booked  640 sess",
            "  7d    8.6M tok  $2.55  +12% vs prior",
            "  yday  1.2M tok  $0.36  16 sess",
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
        top = 40.9
        for label, mag, txt in items:
            lines.append(row(label, txt, hbar(mag, top), label_w=22))

    section(
        "SURFACE",
        [("chat", 26.4, "26.4M"), ("cron", 14.9, "14.9M"), ("oneshot", 0.500, "500K")],
    )
    section(
        "MODEL",
        [
            ("flash-lite", 40.9, "40.9M"),
            ("ridge-2", 0.520, "520K"),
            ("copper-1", 0.380, "380K"),
        ],
    )
    section(
        "PROFILE",
        [("atlas", 28.6, "28.6M"), ("hopper", 8.8, "8.8M"), ("willow", 4.4, "4.4M")],
    )
    lines.extend(["", "  ! sample board — cached tokens omitted"])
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
            "DINNER  +640 kcal",
            "38p · 72c · 22f",
            "",
            "TODAY" + " " * 14 + "┃ = target",
            _thin("pro", 69, cols=cols),
            _thin("kcal", 110, cols=cols),
            _thin("carb", 110, cols=cols),
            _thin("fat", 147, cols=cols),
            "→ 44g protein to go",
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
