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

    def test_youtube_bot_check_stops_the_beat_and_asks_for_another_way(self):
        out, made = self.run_with("YouTube is blocking downloads from this connection for now (its bot check)")
        self.assertTrue(out.startswith("ERROR: Nothing was made"), out[:200])
        self.assertIn("generic genre beat", out)
        for w in ("Spotify", "Apple Music", "Deezer", "SoundCloud", "MP3"):
            self.assertIn(w, out)
        self.assertEqual(made, [], "no plain genre beat in place of the song he linked")

    def test_any_download_error_stops_the_beat(self):
        out, made = self.run_with("yt-dlp: video unavailable")
        self.assertTrue(out.startswith("ERROR: Nothing was made"))
        self.assertIn("video unavailable", out)
        self.assertEqual(made, [])


class OtherWaysToGiveTheSong(unittest.TestCase):
    """21 Dec: "if yt blocks access ask user for a Spotify link or any alternative"."""

    def setUp(self):
        import studio_mcp as S_
        self.S = S_
        self.saved = (S_._web_text, S_._web_json, S_.subprocess.run, S_.REF_CACHE_DIR)
        self.tmp = tempfile.TemporaryDirectory()
        S_.REF_CACHE_DIR = self.tmp.name          # never the real song cache (a fake download must not be reused)

    def tearDown(self):
        self.S._web_text, self.S._web_json, self.S.subprocess.run, self.S.REF_CACHE_DIR = self.saved
        self.tmp.cleanup()

    def test_service_links_give_the_song_name(self):
        S_ = self.S
        S_._web_text = lambda u, *a, **k: "<html><title>Gin and Juice - song and lyrics by Snoop Dogg | Spotify</title></html>"
        self.assertEqual(S_._song_from_service("https://open.spotify.com/track/1fRaO3mH6TIuOb5GKH6jCs"), "Snoop Dogg - Gin and Juice")
        S_._web_text = lambda u, *a, **k: ('<meta property="og:title" content="Regulate" />'
                                           '<meta property="og:description" content="Warren G · Regulate...G Funk Era · Song · 1994" />')
        self.assertEqual(S_._song_from_service("https://open.spotify.com/track/abc"), "Warren G - Regulate")
        S_._web_json = lambda u, *a, **k: ({"results": [{"artistName": "Dr. Dre", "trackName": "Let Me Ride"}]} if "itunes" in u
                                           else {"title": "Who Am I", "artist": {"name": "Snoop Dogg"}})
        self.assertEqual(S_._song_from_service("https://music.apple.com/us/album/x/123?i=456"), "Dr. Dre - Let Me Ride")
        self.assertEqual(S_._song_from_service("https://www.deezer.com/track/789"), "Snoop Dogg - Who Am I")

    def test_only_the_same_song_is_kept(self):
        self.assertTrue(self.S._same_song("Snoop Dogg - Gin and Juice", "Snoop Dogg - Gin & Juice (Official Audio)"))
        self.assertTrue(self.S._same_song("Warren G - Regulate (feat. Nate Dogg) - Remastered", "Warren G - Regulate"))
        self.assertTrue(self.S._same_song("Warren G - Regulate", "Warren G ft. Nate Dogg - Regulate"))
        self.assertFalse(self.S._same_song("Warren G - Regulate", "Regulate (slowed reverb remix) by dj x"))

    def fake_ytdlp(self, behaviour):
        import types
        calls = []

        def run(cmd, **k):
            bf = cmd[cmd.index("--batch-file") + 1]
            with open(bf, encoding="utf-8") as fh_:
                line = fh_.read().strip()
            calls.append(line)
            out = cmd[cmd.index("-o") + 1].replace("%(ext)s", "mp3")
            title, err = behaviour(line)
            if title:
                with open(out, "wb") as fh:
                    fh.write(b"x")
            return types.SimpleNamespace(returncode=0 if title else 1, stdout=title + "\n" if title else "", stderr=err)
        self.S.subprocess.run = run
        return calls

    def test_spotify_link_downloads_from_soundcloud(self):
        S_ = self.S
        S_._web_text = lambda u, *a, **k: "<title>Regulate - song and lyrics by Warren G | Spotify</title>"
        calls = self.fake_ytdlp(lambda line: ("Warren G - Regulate", "") if line.startswith("scsearch") else ("", "?"))
        path, title = S_._download_yt_audio("https://open.spotify.com/track/test", trim_intro=False)
        self.assertTrue(calls[0].startswith("scsearch5:Warren G - Regulate"), calls)
        self.assertTrue(os.path.exists(path))

    def test_wrong_song_on_soundcloud_is_refused(self):
        S_ = self.S
        S_._web_text = lambda u, *a, **k: "<title>Regulate - song and lyrics by Warren G | Spotify</title>"
        self.fake_ytdlp(lambda line: ("Some Other Track", ""))
        with self.assertRaises(RuntimeError) as cm:
            S_._download_yt_audio("https://open.spotify.com/track/wrong", trim_intro=False)
        self.assertIn("MP3 file", str(cm.exception))

    def test_a_song_name_falls_back_to_soundcloud_when_youtube_blocks(self):
        calls = self.fake_ytdlp(lambda line: ("", "ERROR: Sign in to confirm you're not a bot") if line.startswith("ytsearch")
                                else ("Warren G - Regulate", ""))
        path, _ = self.S._download_yt_audio("Warren G - Regulate", trim_intro=False, song_check=False)
        self.assertTrue(calls[0].startswith("ytsearch") and calls[1].startswith("scsearch"), calls)

    def test_a_blocked_youtube_link_asks_for_another_way(self):
        self.fake_ytdlp(lambda line: ("", "ERROR: [youtube] x: Sign in to confirm you're not a bot"))
        with self.assertRaises(RuntimeError) as cm:
            self.S._download_yt_audio("https://www.youtube.com/watch?v=blocked", trim_intro=False)
        self.assertIn("Spotify", str(cm.exception))


REPORT = """=== STUDIO SESSION REPORT (New beat - composed by the studio, real instruments) ===
file: D:\\beats\\GFunk_99BPM_Am_Hook1@39s_Hook2@87s.mp3
length: 3:14
composed: g-funk at 99 BPM in Am

THE RESEARCHER (team member #1 - what was read, looked up and found)
  read / looked up: gfunk -> g-funk
  the link, measured: reference: tempo 99 and key Am measured from 'Some Song'
  the g-funk genre DNA comes from his web research (1 sources: https://en.wikipedia.org/wiki/G-funk)

WHAT HAPPENED (the session, step by step)
  1. Request: "make a g-funk beat like a link, follow it closely"
  2. Team meeting (Producer + Composer): g-funk at 99 BPM in Am; 2 hooks, 9 sections
  3. Head of Quality: 9/10 - biggest fix: ticky hats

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
                self.assertIn("What happened in the session" if lang == "en" else "وش صار في الجلسة", plain)
                self.assertIn("ticky hats", plain)

    def test_the_session_story(self):
        import studio_mcp as S_
        import instruments as I
        everything = set(I.SPECS) | {"moog_bass", "gfunk_whistle"}
        S = C.compose("g-funk", None, "", 7, "", None, 195.0, everything, prefs={"rules": {"length": 195}}, recent=[])
        best = {"score": 0.61, "var": {"label": "kit 'classic'"}}
        cands = [{"score": 0.55}, best]
        chk = {"dna": {"ok": 1, "n": 1, "missing": [], "passed": ["snare on 2 and 4"]}}
        ev = {"panel": [("Producer", 9), ("Listener", 8)], "verdict": "GOOD"}
        sp = {"grade": 9, "fix": "ticky hats"}
        tm = [("start", 0.0), ("compose + play", 20.0), ("mastering", 58.0)]
        S_._WARNINGS[:] = ["the song couldn't be measured"]
        try:
            st = S_._session_story("g-funk", S, best, cands, best["var"], None, "producer tag 'shadow' at 0:09", ["impact"], chk, ev,
                                   sp, tm, "", None, None, ["no link"])
        finally:
            S_._WARNINGS.clear()
        text = "\n".join(st)
        for want in ("Team meeting", "composed 2 takes", "kept #2", "Engineer:", "DJ: added impact", "Producer: producer tag",
                     "Head of Quality: 9/10", "The team listened: 8.5/10", "Problems on the way: the song couldn't be measured",
                     "Time: compose + play 20s, mastering 38s"):
            self.assertIn(want, text)
        self.assertTrue(all(re.match(r"^\d+\. [^:]+: ", l) for l in st), st)

    def test_the_composed_report_writes_the_researcher(self):
        with open(os.path.join(_setup.STUDIO, "studio_parts", "07_beats.py"), encoding="utf-8") as fh:
            src = fh.read()
        self.assertIn('"THE RESEARCHER (team member #1', src)
        self.assertIn('"WHAT HAPPENED (the session, step by step)"', src)


if __name__ == "__main__":
    unittest.main()


class HookHighlightOnTheCard(unittest.TestCase):
    """21 Dec (MooNxShaDoOW's Phonk_144BPM_G#m card, 2:30, hooks at 0:40 / 1:20 / 2:00): the coloured hook parts of the
    wave started earlier and were shorter than the Hook bars - the wave was drawn as if every beat were 3:30 long, and
    both guessed 27 s per hook."""

    def test_card_gets_real_hook_sections(self):
        import importlib
        sys_path = os.path.join(_setup.STUDIO, "app")
        import sys
        if sys_path not in sys.path:
            sys.path.insert(0, sys_path)
        sa = importlib.import_module("studio_app")
        r = sa.parse_result("SUCCESS\nfile: D:\\beats\\Phonk_144BPM_G#m_Hook1@40s_Hook2@80s.mp3\nlength: 2:30\nhook 1: 0:40 (start singing the hook here)\n"
                            "hook 2: 1:20\nhook 3: 2:00\nhook_sections: 0:40-0:53 and 1:20-1:33 and 2:00-2:13\n")
        self.assertEqual(r["takes"][0]["hook_secs"], [[40, 53], [80, 93], [120, 133]])

    def test_wave_and_bars_use_the_same_numbers(self):
        with open(os.path.join(_setup.STUDIO, "app", "ui", "app.js"), encoding="utf-8") as fh:
            js = fh.read()
        self.assertIn('data-len="${len}"', js, "the card's wave knows the beat's real length")
        self.assertIn("+el.dataset.len || 210", js)
        self.assertIn("t.hook_secs", js, "the card uses each hook's real start and end")
        self.assertNotIn("hl = 27", js)
