"""21 Dec (MooNxShaDoOW: "a beat like <link>, follow it closely" came out as a plain g-funk beat, and "where is the
researcher in the Word report"): a link that can't be downloaded stops the beat with a clear message, and the
Researcher has his own part in the report - in the .txt and the Word copy."""
import os
import re
import tempfile
import unittest
import zipfile

import _setup
import composer as C


class LinkThatCantBeFetched(unittest.TestCase):
    def run_with(self, err):
        import studio_mcp as S_
        made = []

        def fake(*a, **k):
            made.append(1)
            return {"ev": {"verdict": "ok", "problems": []}, "bpm": 95, "key": "Am", "text": ""}

        def blocked(q, *a, **k):
            raise RuntimeError(err)
        old = (S_._composed_beat, S_._download_yt_audio)
        S_._composed_beat, S_._download_yt_audio = fake, blocked
        try:
            out = S_.generate_Instrumental_Track(genre="g-funk", reference_audio_path="https://www.youtube.com/watch?v=UAMkKUG0-x8",
                                                 melody_strength=0.6)
        finally:
            S_._composed_beat, S_._download_yt_audio = old
        return out, made

    def test_youtube_bot_check_stops_the_beat(self):
        out, made = self.run_with("YouTube is temporarily blocking downloads from this connection (its bot check)")
        self.assertTrue(out.startswith("ERROR: Nothing was made"), out[:200])
        self.assertIn("within a few hours", out)
        self.assertEqual(made, [], "no plain genre beat in place of the song he linked")

    def test_any_download_error_stops_the_beat(self):
        out, made = self.run_with("yt-dlp: video unavailable")
        self.assertTrue(out.startswith("ERROR: Nothing was made"))
        self.assertIn("video unavailable", out)
        self.assertEqual(made, [])


REPORT = """=== STUDIO SESSION REPORT (New beat - composed by the studio, real instruments) ===
file: D:\\beats\\GFunk_99BPM_Am_Hook1@39s_Hook2@87s.mp3
length: 3:14
composed: g-funk at 99 BPM in Am

THE RESEARCHER (team member #1 - what he read, looked up and found)
  read / looked up: gfunk -> g-funk
  the link, measured: reference: tempo 99 and key Am measured from 'Some Song'
  the g-funk genre DNA comes from his web research (1 sources: https://en.wikipedia.org/wiki/G-funk)

THE GENRE DNA (the team's reference - genre_dna.py)
G-FUNK: laid-back
"""


class ResearcherInTheWordReport(unittest.TestCase):
    def test_word_copy_has_the_researcher(self):
        import report_to_word as W
        with tempfile.TemporaryDirectory() as d:
            txt = os.path.join(d, "GFunk_99BPM_Am_Hook1@39s_Hook2@87s.txt")
            with open(txt, "w", encoding="utf-8") as fh:
                fh.write(REPORT)
            for lang in ("en", "ar"):
                out = W.to_word(txt, out_dir=d, reports_dir=d, lang=lang)
                path = out if isinstance(out, str) and out.endswith(".docx") else os.path.join(d, os.path.splitext(os.path.basename(txt))[0] + ".docx")
                xml = zipfile.ZipFile(path).read("word/document.xml").decode("utf-8")
                plain = re.sub(r"<[^>]+>", "", xml)
                self.assertIn("Researcher" if lang == "en" else "الباحث", plain)
                self.assertIn("gfunk -&gt; g-funk", plain.replace("->", "-&gt;"))
                self.assertIn("Some Song", plain)

    def test_the_composed_report_writes_the_researcher(self):
        with open(os.path.join(_setup.STUDIO, "studio_parts", "07_beats.py"), encoding="utf-8") as fh:
            src = fh.read()
        self.assertIn('"THE RESEARCHER (team member #1', src)


if __name__ == "__main__":
    unittest.main()
