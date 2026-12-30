"""Core parsing and quality checks. Standard library only."""
from __future__ import annotations

import re
from dataclasses import dataclass

_TAG = re.compile(r"<[^>]+>|\{\\[^}]*\}")
_TIME = re.compile(
    r"(?:(\d+):)?(\d{1,2}):(\d{2})[.,](\d{1,3})\s*-->\s*"
    r"(?:(\d+):)?(\d{1,2}):(\d{2})[.,](\d{1,3})"
)


@dataclass(frozen=True)
class Cue:
    index: int
    start: float  # seconds
    end: float  # seconds
    lines: tuple[str, ...]

    @property
    def duration(self) -> float:
        return self.end - self.start

    @property
    def text(self) -> str:
        return " ".join(self.lines)

    @property
    def plain_text(self) -> str:
        return _TAG.sub("", self.text).strip()

    @property
    def cps(self) -> float:
        """Characters per second of visible text."""
        if self.duration <= 0:
            return float("inf")
        return len(self.plain_text) / self.duration

    @property
    def wpm(self) -> float:
        if self.duration <= 0:
            return float("inf")
        return len(self.plain_text.split()) / self.duration * 60


@dataclass(frozen=True)
class Issue:
    cue_index: int
    kind: str
    detail: str


def _seconds(h, m, s, ms) -> float:
    return int(h or 0) * 3600 + int(m) * 60 + int(s) + int(ms.ljust(3, "0")) / 1000


def _parse_blocks(text: str) -> list[Cue]:
    cues: list[Cue] = []
    blocks = re.split(r"\n\s*\n", text.replace("\r\n", "\n").strip())
    for block in blocks:
        lines = [ln.rstrip() for ln in block.split("\n") if ln.strip()]
        timing_at = next((i for i, ln in enumerate(lines) if "-->" in ln), None)
        if timing_at is None:
            continue
        match = _TIME.search(lines[timing_at])
        if not match:
            continue
        g = match.groups()
        start = _seconds(g[0], g[1], g[2], g[3])
        end = _seconds(g[4], g[5], g[6], g[7])
        body = tuple(lines[timing_at + 1 :])
        cues.append(Cue(index=len(cues) + 1, start=start, end=end, lines=body))
    return cues


def parse_srt(text: str) -> list[Cue]:
    return _parse_blocks(text)


def parse_vtt(text: str) -> list[Cue]:
    text = re.sub(r"^WEBVTT[^\n]*\n", "", text.lstrip("\ufeff"), count=1)
    # Drop NOTE/STYLE/REGION blocks: they have no timing line, parser skips them.
    return _parse_blocks(text)


def check_cues(
    cues: list[Cue],
    *,
    max_cps: float = 20.0,
    max_line_chars: int = 42,
    max_lines: int = 2,
    min_duration: float = 0.8,
    max_duration: float = 7.0,
    min_gap: float = 0.08,
) -> list[Issue]:
    """Return readability/timing issues, in cue order.

    Defaults follow common short-form caption guidance (<=20 CPS,
    <=42 chars/line, <=2 lines). They are checks, not hard rules:
    tune them per platform and audience.
    """
    issues: list[Issue] = []
    for pos, cue in enumerate(cues):
        if cue.duration <= 0:
            issues.append(Issue(cue.index, "invalid-duration",
                                f"end ({cue.end:.3f}s) is not after start ({cue.start:.3f}s)"))
            continue
        if not cue.plain_text:
            issues.append(Issue(cue.index, "empty", "cue has no visible text"))
        if cue.cps > max_cps:
            issues.append(Issue(cue.index, "cps",
                                f"{cue.cps:.1f} chars/sec exceeds {max_cps:g}"))
        if len(cue.lines) > max_lines:
            issues.append(Issue(cue.index, "lines",
                                f"{len(cue.lines)} lines exceeds {max_lines}"))
        for line in cue.lines:
            visible = _TAG.sub("", line).strip()
            if len(visible) > max_line_chars:
                issues.append(Issue(cue.index, "line-length",
                                    f"line has {len(visible)} chars, max {max_line_chars}: {visible!r}"))
        if cue.duration < min_duration:
            issues.append(Issue(cue.index, "too-short",
                                f"duration {cue.duration:.2f}s is under {min_duration:g}s"))
        if cue.duration > max_duration:
            issues.append(Issue(cue.index, "too-long",
                                f"duration {cue.duration:.2f}s exceeds {max_duration:g}s"))
        if pos + 1 < len(cues):
            gap = cues[pos + 1].start - cue.end
            if gap < 0:
                issues.append(Issue(cue.index, "overlap",
                                    f"overlaps next cue by {-gap:.3f}s"))
            elif gap < min_gap:
                issues.append(Issue(cue.index, "gap",
                                    f"gap to next cue is {gap:.3f}s, under {min_gap:g}s"))
    return issues
