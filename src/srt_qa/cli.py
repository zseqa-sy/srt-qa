"""Command line interface: srt-qa FILE.srt|FILE.vtt [--json] [limits]."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .core import check_cues, parse_srt, parse_vtt


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="srt-qa",
        description="Check subtitle timing/readability (CPS, line length, gaps, overlaps).",
    )
    parser.add_argument("file", help="subtitle file (.srt or .vtt)")
    parser.add_argument("--json", action="store_true", help="emit JSON")
    parser.add_argument("--max-cps", type=float, default=20.0)
    parser.add_argument("--max-line-chars", type=int, default=42)
    parser.add_argument("--max-lines", type=int, default=2)
    parser.add_argument("--min-duration", type=float, default=0.8)
    parser.add_argument("--max-duration", type=float, default=7.0)
    parser.add_argument("--min-gap", type=float, default=0.08)
    args = parser.parse_args(argv)

    path = Path(args.file)
    text = path.read_text(encoding="utf-8-sig")
    cues = parse_vtt(text) if path.suffix.lower() == ".vtt" else parse_srt(text)
    issues = check_cues(
        cues,
        max_cps=args.max_cps,
        max_line_chars=args.max_line_chars,
        max_lines=args.max_lines,
        min_duration=args.min_duration,
        max_duration=args.max_duration,
        min_gap=args.min_gap,
    )
    if args.json:
        print(json.dumps(
            {"file": str(path), "cues": len(cues),
             "issues": [vars(i) for i in issues]},
            ensure_ascii=False, indent=2))
    else:
        for issue in issues:
            print(f"cue {issue.cue_index}: [{issue.kind}] {issue.detail}")
        print(f"{len(cues)} cues, {len(issues)} issue(s)")
    return 1 if issues else 0


if __name__ == "__main__":
    sys.exit(main())
