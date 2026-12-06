#!/usr/bin/env python3
"""Konstrukt · Text CLI — board, lint, check.

A thin dispatcher. Rendering is unchanged: `board` is the same output as
`python3 src/text/renderer.py`. Lint and check delegate to the existing
modules.

Usage (from the repo root):
  python3 src/text/cli.py board [--encoding unicode|ascii|both]
  python3 src/text/cli.py lint [--file PATH] [--budget 44]
  python3 src/text/cli.py lint --self-test
  python3 src/text/cli.py check
"""

from __future__ import annotations

import sys
from pathlib import Path

USAGE = """\
usage: python3 src/text/cli.py {board|lint|check} ...

  board   print the review board (same as src/text/renderer.py)
  lint    lint a rendered block from --file or stdin
  check   run the text-layer gate (same as npm run check:text)
"""


def _ensure_src_on_path() -> None:
    src = Path(__file__).resolve().parents[1]
    src_s = str(src)
    if src_s not in sys.path:
        sys.path.insert(0, src_s)


def main(argv: list[str] | None = None) -> int:
    _ensure_src_on_path()
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv or argv[0] in ("-h", "--help"):
        sys.stdout.write(USAGE)
        return 0
    cmd, rest = argv[0], argv[1:]
    if cmd == "board":
        from text.renderer import main as board_main
        return board_main(rest)
    if cmd == "lint":
        from text.lint import main as lint_main
        return lint_main(rest)
    if cmd == "check":
        from text.check import main as check_main
        return check_main()
    sys.stderr.write(f"unknown command {cmd!r}\n{USAGE}")
    return 2


if __name__ == "__main__":
    sys.exit(main())
