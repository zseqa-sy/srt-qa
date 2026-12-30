import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from srt_qa import check_cues, parse_srt, parse_vtt  # noqa: E402
from srt_qa.cli import main  # noqa: E402

SRT = """1
00:00:00,000 --> 00:00:02,000
Halo, selamat datang.

2
00:00:02,040 --> 00:00:03,000
Baris ini terlalu cepat dibaca penonton
karena teksnya panjang sekali untuk satu detik saja
"""

VTT = """WEBVTT

00:00.500 --> 00:02.500
<v Kala>Halo dari Kampung Melati.</v>

NOTE ini komentar, bukan cue

00:03.000 --> 00:04.000
Baris kedua.
"""


class ParseTests(unittest.TestCase):
    def test_parse_srt(self):
        cues = parse_srt(SRT)
        self.assertEqual(len(cues), 2)
        self.assertEqual(cues[0].start, 0.0)
        self.assertEqual(cues[0].end, 2.0)
        self.assertEqual(cues[1].lines[0], "Baris ini terlalu cepat dibaca penonton")

    def test_parse_vtt_skips_note_and_strips_tags(self):
        cues = parse_vtt(VTT)
        self.assertEqual(len(cues), 2)
        self.assertEqual(cues[0].plain_text, "Halo dari Kampung Melati.")

    def test_cps_and_wpm(self):
        cue = parse_srt(SRT)[0]
        self.assertAlmostEqual(cue.cps, len("Halo, selamat datang.") / 2)
        self.assertAlmostEqual(cue.wpm, 3 / 2 * 60)


class CheckTests(unittest.TestCase):
    def test_flags_fast_and_long_lines(self):
        kinds = {i.kind for i in check_cues(parse_srt(SRT))}
        self.assertIn("cps", kinds)
        self.assertIn("line-length", kinds)
        self.assertIn("gap", kinds)  # 40ms gap under 80ms default

    def test_overlap_and_empty(self):
        text = (
            "1\n00:00:00,000 --> 00:00:02,000\nSatu\n\n"
            "2\n00:00:01,500 --> 00:00:03,000\n<i></i>\n"
        )
        kinds = {i.kind for i in check_cues(parse_srt(text))}
        self.assertIn("overlap", kinds)
        self.assertIn("empty", kinds)

    def test_clean_file_has_no_issues(self):
        text = "1\n00:00:00,000 --> 00:00:02,000\nHalo semua.\n"
        self.assertEqual(check_cues(parse_srt(text)), [])


class CliTests(unittest.TestCase):
    def test_cli_exit_codes(self):
        import tempfile

        with tempfile.TemporaryDirectory() as tmp:
            bad = Path(tmp) / "bad.srt"
            bad.write_text(SRT, encoding="utf-8")
            self.assertEqual(main([str(bad)]), 1)
            good = Path(tmp) / "good.srt"
            good.write_text(
                "1\n00:00:00,000 --> 00:00:02,000\nHalo semua.\n", encoding="utf-8"
            )
            self.assertEqual(main([str(good)]), 0)


if __name__ == "__main__":
    unittest.main()
