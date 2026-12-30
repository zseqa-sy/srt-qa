# srt-qa

Subtitle timing quality checks for short-form video: characters per second
(CPS), line length, line count, cue duration, gaps, and overlaps for `.srt`
and `.vtt` files. Standard library only, no dependencies.

Born from a real short-form animation workflow: captions that flash by too
fast are the most common readability bug, and they are easy to catch before
rendering instead of after publishing.

> Bahasa Indonesia: [README.id.md](README.id.md)

## Quick start

```bash
pip install .
srt-qa examples/contoh.srt
```

Output:

```text
cue 2: [gap] gap to next cue is 0.040s, under 0.08s
cue 3: [cps] 125.0 chars/sec exceeds 20
cue 3: [line-length] line has 50 chars, max 42: 'Baris ini sengaja dibuat terlalu cepat dan panjang'
cue 3: [line-length] line has 44 chars, max 42: 'supaya contoh laporan srt-qa terlihat jelas.'
cue 3: [too-short] duration 0.76s is under 0.8s
3 cues, 5 issue(s)
```

Exit code is `1` when issues are found, `0` when clean — handy in CI or a
render pipeline. Add `--json` for machine-readable output.

## Checks and defaults

| Check | Default | Flag |
|---|---|---|
| Characters per second | ≤ 20 | `--max-cps` |
| Characters per line | ≤ 42 | `--max-line-chars` |
| Lines per cue | ≤ 2 | `--max-lines` |
| Cue duration | 0.8–7 s | `--min-duration`, `--max-duration` |
| Gap to next cue | ≥ 0.08 s | `--min-gap` |
| Overlap / empty cue | always | — |

Defaults follow common caption guidance; they are checks, not hard rules.
Tune them per platform and audience (kids' content usually wants lower CPS).

## Library use

```python
from srt_qa import parse_srt, check_cues

cues = parse_srt(open("video.srt", encoding="utf-8-sig").read())
for issue in check_cues(cues, max_cps=17):
    print(issue.cue_index, issue.kind, issue.detail)
```

## Development

```bash
python -m unittest discover -s tests -v
```

## Contributing

Issues and pull requests are welcome — see [CONTRIBUTING.md](CONTRIBUTING.md).
Good first contributions: ASS/SSA parsing, per-platform presets, or
Indonesian reading-speed research links.

## License

MIT — see [LICENSE](LICENSE).
