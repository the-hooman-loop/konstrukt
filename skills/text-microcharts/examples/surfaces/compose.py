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


# Mar 1–30 sample, Sunday weeks. Unique peak 3.6M on 03-12 (index 11).
# Tenths of a million so 30d / 7d / yday / week totals are the series, not
# a second set of numbers.
_TOK_TENTHS = [
    7, 8, 8, 9, 10, 11, 12,          # 03-01
    14, 17, 22, 28, 36, 24, 16,      # 03-08, peak Thu 03-12
    15, 14, 13, 14, 12, 11, 10,      # 03-15
    12, 13, 12, 14, 11, 10, 9,       # 03-22
    11, 12,                          # 03-29 (Mar 29–30)
]
TOK_DAY = [n / 10 for n in _TOK_TENTHS]


def _fmt_tok(x: float) -> str:
    if x >= 1:
        return f"{x:.1f}M"
    return f"{int(round(x * 1000))}K"


def _weeks_from_days(days: list[float]) -> list[tuple[str, list[float], str]]:
    labels = ["03-01", "03-08", "03-15", "03-22", "03-29"]
    out = []
    for i, lab in enumerate(labels):
        chunk = list(days[i * 7:(i + 1) * 7])
        total = sum(chunk)
        while len(chunk) < 7:
            chunk.append(0.0)
        out.append((lab, chunk, _fmt_tok(total)))
    return out


def _head(left: str, right: str, cols: int) -> str:
    gap = cols - width(left) - width(right)
    if gap < 1:
        return f"{left} {right}"[:cols]
    return f"{left}{' ' * gap}{right}"


def tokenomics(cols: int = CHAT) -> str:
    days = TOK_DAY
    assert len(days) == 30
    assert days.index(max(days)) == 11
    assert days.count(max(days)) == 1
    sum30 = sum(days)
    sum7 = sum(days[-7:])
    prior7 = sum(days[-14:-7])
    yday = days[-1]
    delta = round((sum7 - prior7) / prior7 * 100)
    vs = f"+{delta}%" if delta >= 0 else f"−{abs(delta)}%"
    weeks = _weeks_from_days(days)
    watch = f"{pill('watch')} 03-30"
    lines = [
        _head("TOKENOMICS", watch, cols),
        "─" * cols,
        "  03-01 → 03-30  30 days",
    ]
    sp = spark(days, n=24)
    prefix = "  tok/day "
    spark_line = f"{prefix}{sp}  {_fmt_tok(yday)}/d"
    lines.append(
        annotate(
            spark_line,
            width(prefix) + peak_col(sp),
            f"peak 03-12 {_fmt_tok(max(days))}",
            width=cols,
        )
    )
    lines.extend(
        [
            "",
            f"  30d  {_fmt_tok(sum30)} tok  $12.45 booked  640 sess",
            f"  7d    {_fmt_tok(sum7)} tok  $2.37  {vs} vs prior",
            f"  yday  {_fmt_tok(yday)} tok  $0.36  18 sess",
            "",
            "  tokens by week · one scale",
        ]
    )
    hi = max(v for _, vals, _ in weeks for v in vals)
    for name, vals, total in weeks:
        bar = spark(vals, n=7, low=0, high=hi)
        lines.append(f"  {name}  {bar}  {total}")
    lines.append("")

    surfaces = [("chat", 26.1, "26.1M"), ("cron", 14.9, "14.9M"), ("oneshot", 0.500, "500K")]
    models = [
        ("flash-lite", 40.6, "40.6M"),
        ("ridge-2", 0.520, "520K"),
        ("copper-1", 0.380, "380K"),
    ]
    profiles = [("atlas", 28.5, "28.5M"), ("hopper", 8.6, "8.6M"), ("willow", 4.4, "4.4M")]
    for group in (surfaces, models, profiles):
        got = round(sum(mag for _, mag, _ in group), 1)
        if got != round(sum30, 1):
            raise SystemExit(f"breakdown {got} != 30d {round(sum30, 1)}")
    top = max(mag for group in (surfaces, models, profiles) for _, mag, _ in group)

    def section(title: str, items: list[tuple[str, float, str]]) -> None:
        lines.append(f"  {title}")
        for label, mag, txt in items:
            lines.append(row(label, txt, hbar(mag, top), label_w=22))

    section("SURFACE", surfaces)
    section("MODEL", models)
    section("PROFILE", profiles)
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
