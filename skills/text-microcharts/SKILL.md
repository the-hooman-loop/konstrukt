---
name: text-microcharts
description: Use when an agent must show data as text — chat, CLI, Slack, Telegram, SMS, logs, or any plain-text channel. Renders Konstrukt · Text character-cell microcharts and lints the block before sending.
---

# Konstrukt · Text

Character-cell charts for channels that render characters, not pixels. Glyphs, column budgets, and reserved marks are a Konstrukt contract (The Hooman Loop, MIT). Do not invent a parallel ladder.

Spec: `docs/text.md`. Renderer: `src/text/renderer.py` (vendored as `dist/text.py`). Linter: `src/text/lint.py`.

Put every chart in a fenced code block so the channel keeps a monospace grid.

## When to use each primitive

Closed set of nine, plus two atoms used with them. Anything else is composition.

| Name | Function | Use when |
|------|----------|----------|
| **spark** | `spark(values, n=8, …)` | One series as a curve. Self-normalised. Sampling is inside the primitive. |
| **hbar** | `hbar(value, top, cells=8, fixed=None)` | A magnitude on a fixed scale. Pin percents with `fixed=(0, 100)`. |
| **grid** | `grid(rows, header=…)` | A pattern over time (habits, weeks). 4-step ladder; `None` is absence, not zero. |
| **range** | `range_bar(lo, hi, value, cells=16)` | The span matters as much as the point (sleep window, price band). |
| **multi** | `multi(series, cells=12)` | Several rows that must share one scale so they are comparable. |
| **annotate** | `annotate(line, col, label, width=…)` | Point at a column of the row above. Derive `col` with `peak_col`. |
| **kv** / **row** | `kv(pairs)` / `row(label, value, bar)` | Metadata (dot leaders) or a labelled bar+number line. |
| **frame** | `frame(label, meta, body_lines, width=44)` | A Konstrukt module in text: heavy box, label left, meta right. |
| **pill** | `pill("watch")` | Status. Always `[NORMAL]` `[WATCH]` `[VET]` — never colour or bold alone. |
| **ruler** | `ruler(columns=44)` | Calibrate a new channel once. Ragged output means proportional font: charts must live in a code block there. |
| **board** | `board(enc="unicode")` | The review artifact. Print it to see every primitive; do not paste it as a user-facing chart. |

CLI motion (not data): spinner `▘▝▗▖` (ASCII `| / - \`), then a resolved state. Never animate a number.

## Hard rules

- **Fixed 8-level spark ladder.** Unicode `▁▂▃▄▅▆▇█`. ASCII `.:-=+*#@`. Not 5, not 7, not `#` mixed with `█`.
- **hbar is 8 cells.** On `█`, off `░`. ASCII on `#`, off `.`. Bounded domains pin `fixed=(0, 100)` so 9% cannot fill the bar.
- **grid is 4-step.** `░▒▓█` (ASCII `-=#@`). Blank cells rstrip; absence is not zero.
- **Square corners only.** `┌┐└┘` / heavy `┏┓┗┛`. Never `╭╮`.
- **Column budgets.** phone 34, chat 44, terminal 78. Never wrap a chart. Truncate with `…`.
- **Numbers ride with the shape.** A spark without a number on the line is a lie (T5). A bar whose fill contradicts the `%` beside it is a lie (T6).
- **Widen flat ranges.** `spark(..., min_spread=8)` so a 2° drift does not look like mountains.
- **One mark, one meaning.** `▲` caret (points at a column). `↑`/`↓` only next to a number (high/low). `·` separator or idle. `●` present/active. Wind is spelled cardinal (`SSW`), never drawn. Emoji are section labels (`📅 agenda`), never values.
- **Colour and bold are never load-bearing.** Status is a pill. The shape must read in plain text.
- **Animation resolves.** Print `▘` then the four-frame ladder, then the done state. Reduced motion = the resolved frame only.
- **Align by column index.** Spaces, not tabs. No trailing whitespace.

## Example

Temp + rain spark, peak caret derived from the rendered rain series, two pinned bars. Stay inside the chat budget (44).

```python
# Konstrukt checkout, from the repo root:
#   PYTHONPATH=src python3
# Vendored: copy dist/text.py next to the caller and `import text`.
from text.renderer import spark, hbar, row, annotate, peak_col, pill

temps = [56, 54, 58, 63, 68, 72, 70, 64]
rain = [5, 4, 8, 18, 44, 78, 61, 22]
temp_bar = spark(temps, min_spread=8)
rain_bar = spark(rain, low=0, high=100)
head = f"{temp_bar} temp 56→72°    "
line = f"{head}{rain_bar} rain"
print(annotate(line, len(head) + peak_col(rain_bar), "peak 78% 17:00", width=44))
print(row("Deep work", "62%", hbar(62, 100, fixed=(0, 100))))
print(row("Admin", "9%", hbar(9, 100, fixed=(0, 100))))
print(pill("watch"))
```

Wrap the printed block in ` ``` ` before sending it to chat. For SMS, logs, or a broken font, pass `enc="ascii"` to every primitive.

## In practice

Charts in the channel they ship in, not as isolated cards. Source text lives next to the mockups (`examples/tokenomics.txt`, `examples/macros/*.txt`). Always wrap a chart in a fenced code block so the channel keeps a monospace grid.

### Slack (budget 44)

Proportional message font — without a ` ``` ` fence the grid collapses. Dark theme, bot name + AGENT badge, then the chart in a code block.

**Tokenomics — weekly (real StraatBot / Hermes report).** Header with `[WATCH]` pill, 30-day tok/day spark + peak caret, KPI rows, tokens-by-week on one scale, SURFACE / MODEL / PROFILE hbars. Totals transcribed from the live Monday cron post; the spark and week mini-bars are reconstructed so the primitives can draw them.

![Slack mockup: StraatBot Tokenomics weekly report in a code block](examples/surfaces/slack-tokenomics.png)

The original post, for comparison (live bot avatar; the mockup above is generic):

<img src="examples/surfaces/tokenomics-original.png" width="360" alt="Original StraatBot Slack post of the Tokenomics weekly micro-chart">

**Macros spark digest, and the rejected full-block version.** One spark per metric fits the chat budget. Full-block `█▒░` scorecards fuse into a slab (R12) — that is a don't.

![Slack mockup: Macros don't (fused full-block bars) then a spark digest](examples/surfaces/slack-macros.png)

Each spark is self-scaled, so a peak on protein is not the same magnitude as a peak on kcal. A shared scale (`▄` = on target) would make the rows comparable.

### Telegram (budget 34)

Phone column. This is how Luis talks to agents on the go. Thin bar + `┃` target marker; dinner line is sample data, today totals are real. The 40-col chat version (`examples/macros/03-recommended.txt`) does not fit this budget — lint at 34 and truncate.

![Telegram mockup: Macros meal log with thin bars in a phone bubble](examples/surfaces/telegram-macros.png)

### Terminal (budget 78)

`$ python3 src/text/cli.py board --encoding unicode` — the review board in a window with a prompt. Use it to see every primitive. Do not paste the board as a user-facing chart.

![Terminal mockup: Konstrukt text CLI demo board](examples/surfaces/terminal-board.png)

### Pattern: thin bar + target marker

Not a primitive. Do not add a fifth ladder. Compose from glyphs already in `tokens/text.json`:

| Glyph | Token | Role |
|-------|--------|------|
| `━` | box-ink `h` | filled (eaten / done) |
| `─` | box-light `h` | remaining |
| `┃` | box-ink `v` | target (100%) |
| `›` | mark `pointer` | over-target, optional |

Column of `┃` is the target. Fill with `━` up to the value; `─` to the marker; continue past `┃` when over, optionally ending `›`. Filled cells (before and after the marker) must equal `round(pct / 100 * cells_to_marker)` — T6 only sees `█░`, so this family will lint clean while still lying. The golden board does not include this pattern; `hbar` remains the 8-cell `█░` bar.

Lessons from this agent: wrap in a code block for Slack; never `● ○ ▰ ▱` or emoji in bars (double-width on some phone fonts, which breaks the grid); thin bars + a target marker read better than heavy full blocks when the question is "vs target".

## Must not

- Invent a 5- or 7-level ladder, or mix `#` bars with `█` bars on one surface.
- Hand 15 raw points to a spark. The primitive samples to 8; bypassing it blows the budget (T1).
- Let a 2° drift render as mountains — set `min_spread`.
- Hand-count a caret column. Use `peak_col` on the series you mean.
- Rounded corners (`╭`), braille spinners (`⠋⠙⠹⠸`), emoji as values, colour-only status.
- Two unlabeled series on one line (T11). Tabs or trailing spaces (T2, T3).
- Encode meaning in bold or ANSI colour alone. ASCII illustration (cat faces) is out of scope.
- Full-block `█▒░` bars for a vs-target scorecard — they fuse into a slab on a phone.
- `● ○ ▰ ▱` or emoji as bar fills (double-width on some phone fonts).

## Verify

From the Konstrukt repo root:

```bash
python3 src/text/cli.py board                     # review board; must match build/canonical-text-board.txt
python3 src/text/cli.py lint --file chart.txt --budget 44
cat chart.txt | python3 src/text/cli.py lint --budget 34
python3 src/text/cli.py lint --self-test          # 11 of 11
python3 src/text/cli.py check                     # same as npm run check:text
```

Existing entry points still work: `python3 src/text/renderer.py`, `python3 src/text/lint.py`, `npm run check:text`. After `npm run build`, `python3 dist/text.py` is the vendored board renderer (linter is not baked in).

| Id | Catches |
|----|---------|
| T1 | line wider than the column budget |
| T2 | tab characters |
| T3 | trailing whitespace |
| T4 | bar ladder and spark ladder mixed in one line |
| T5 | a curve with no number on the line |
| T6 | bar length contradicts the percentage beside it |
| T7 | caret points past its row, or at whitespace |
| T8 | frame lines that do not close |
| T9 | emoji used as a data mark |
| T10 | `↑` `↓` away from a number |
| T11 | two series on one line with no label for either |

If lint fails, fix the block. Do not disable a rule.
