"""3.2 lyrics follow a beat into its new versions; 3.3 the library finds a genre however it is written, and lists every beat fast."""
import json
import os
import subprocess
import sys
import tempfile
import time
import types
import unittest
from unittest import mock

import _setup
import test_ui_works as W

sys.path.insert(0, os.path.join(_setup.STUDIO, "app"))
import studio_app as A  # noqa: E402


def write(path, text=""):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)


class Lyrics(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp()
        song = types.SimpleNamespace(bpm=90.0, felt=90.0, bar_s=2.0, sections=[("verse1", 0, 16), ("hook1", 16, 8)])
        self.made = {"Trap_1": {"S": song}, "Trap_1_mix": {"S": song, "from": "Trap_1"}, "New name": {"S": song, "from": "Trap_1_mix"}}
        for p in (mock.patch.object(A, "_paths", lambda: types.SimpleNamespace(BEATS_DIR=self.d)),
                  mock.patch.dict(A.STATE, {"S": types.SimpleNamespace(_load_project=self.made.get)})):
            p.start()
            self.addCleanup(p.stop)

    def test_a_new_version_opens_with_the_lyrics(self):
        A.lyrics_save("Trap_1.mp3", {"0": "first line", "1": "the hook"})
        for n in ("Trap_1_mix.mp3", "New name.mp3", "Trap_1_rev.mp3", "Trap_1_rev_123456.mp3", "Trap_1_mix_rev_mix_101010.mp3"):
            r = A.lyrics_get(n)
            self.assertEqual(r["parts"], {"0": "first line", "1": "the hook"}, n)
            self.assertEqual(len(r["sections"]), 2, n)                        # an older quick change has no project: its beat's sections
        self.assertEqual(A.lyrics_get("Trap_2.mp3")["parts"], {})

    def test_each_goes_its_own_way_after_that(self):
        A.lyrics_save("Trap_1.mp3", {"0": "first"})
        A.lyrics_save("Trap_1_mix.mp3", {"0": "second"})
        self.assertEqual(A.lyrics_get("Trap_1.mp3")["parts"], {"0": "first"})
        self.assertEqual(A.lyrics_get("New name.mp3")["parts"], {"0": "second"})
        A.lyrics_save("Trap_1_mix.mp3", {"0": " "})                           # emptied on purpose stays empty
        self.assertEqual(A.lyrics_get("Trap_1_mix.mp3")["parts"], {})

    def test_a_circle_ends(self):
        self.made["a"], self.made["b"] = {"from": "b"}, {"from": "a"}
        self.assertEqual(A.lyrics_get("a.mp3")["parts"], {})


class Library(unittest.TestCase):
    def test_two_thousand_beats(self):
        d = tempfile.mkdtemp()
        P = types.SimpleNamespace(BEATS_DIR=os.path.join(d, "beats"), LOG_DIR=os.path.join(d, "logs"))
        for i in range(2000):
            n = f"{('Trap', 'GFunk', 'UKDrill', 'RB')[i % 4]}_{90 + i % 60}BPM_Am_Hook1@30s_{i:06d}"
            write(os.path.join(P.BEATS_DIR, n + ".mp3"), "x")
            if i % 2:
                write(os.path.join(P.LOG_DIR, "sessions", n + ".txt"), "Head of Quality: 7.5/10 - biggest fix: hats\nhook_sections: 0:30-0:50\n")
            if i % 4 == 0:
                write(os.path.join(P.LOG_DIR, "projects", n + ".pkl"), "x")
        with mock.patch.object(A, "_paths", lambda: P):
            t0 = time.time()
            L = A._list_beats()
            first, t0 = time.time() - t0, time.time()
            A._list_beats()
            again = time.time() - t0
        self.assertEqual(len(L), 2000)
        self.assertEqual((sum(b["mixer"] for b in L), sum(bool(b["report"]) for b in L), sum(b.get("hoq") == 7.5 for b in L)), (500, 1000, 1000))
        print(f"2000 beats: {first:.2f} s, then {again:.2f} s", file=sys.stderr)
        self.assertLess(again, 3.0, f"first {first:.2f} s, then {again:.2f} s")

    @unittest.skipUnless(W.NODE, "Node isn't installed")
    def test_search(self):
        js = W.ui("app.js")

        def cut(a, b):
            return js[js.index(a):js.index(b)]
        code = cut("const plainWord", "async function loadBeats") + cut("function niceName", "function tile")
        beats = [{"name": "GFunk_94BPM_Fm_Hook1@30s.mp3", "genre": "g-funk", "bpm": 94, "key": "Fm"}, {"name": "RB_80BPM_Am.mp3", "genre": "r&b", "bpm": 80, "key": "Am"},
                 {"name": "UKDrill_144BPM_A#m.mp3", "genre": "uk drill", "parent": "drill", "album": "Night Songs", "bpm": 144, "key": "A#m"},
                 {"name": "LoFi_82BPM_B.mp3", "genre": "lo-fi", "bpm": 82, "key": "B"}, {"name": "BoomBap_90BPM_Am.mp3", "genre": "boom bap", "bpm": 90, "key": "Am"},
                 {"name": "Song_Remix.mp3", "kind": "remix", "album": "أغاني الليل", "fix": "ticky hats"}]
        ask = {"g-funk": [0], "G Funk": [0], "gfunk": [0], "r&b": [1], "RnB": [1], "R and B": [1], "rb": [1], "drill": [2], "UK-drill": [2], "night songs": [2], "lofi": [3],
               "Lo-Fi": [3], "boom-bap": [4], "boombap": [4], "90": [4], "drill 144": [2], "144 drill": [2], "الليل": [5], "ticky": [5], "polka": [], "": [0, 1, 2, 3, 4, 5]}
        r = subprocess.run([W.NODE, "-"], input=code + f"\nconst B = {json.dumps(beats)}, Q = {json.dumps(list(ask))};\n"
                           "console.log(JSON.stringify(Q.map(q => B.map((b, i) => beatMatch(b, q) ? i : -1).filter(i => i >= 0))));",
                           capture_output=True, text=True, encoding="utf-8", timeout=60)
        self.assertEqual(r.returncode, 0, r.stderr)
        for (q, want), got in zip(ask.items(), json.loads(r.stdout)):
            self.assertEqual(got, want, q)

    @unittest.skipUnless(W.NODE, "Node isn't installed")
    def test_names_are_written_right(self):
        js = W.ui("app.js")
        code = js[js.index("function niceName"):js.index("function tile")]
        want = {"uk drill": "UK Drill", "ny drill": "NY Drill", "pluggnb": "PluggnB", "r&b": "R&B", "lo-fi": "Lo-Fi", "neo soul": "Neo Soul"}
        r = subprocess.run([W.NODE, "-"], input=code + f"\nconsole.log(JSON.stringify({json.dumps(list(want))}.map(g => niceName({{genre: g, bpm: 90, key: 'Am'}}))));",
                           capture_output=True, text=True, encoding="utf-8", timeout=60)
        self.assertEqual(json.loads(r.stdout), [n + " · Am" for n in want.values()], r.stderr)

    def test_a_page_opens_only_once_its_file_is_there(self):
        self.assertRegex(W.ui("app.js"), r'addEventListener\("DOMContentLoaded", \(\) => \{ if \(VIEWS\.includes\(location\.hash')
        self.assertIn('if (CUR_VIEW === "mixer") mxLoad();', W.ui("mixer.js"))       # a studio that is still starting: it asks again by itself

    def test_every_place_searches_the_same_way(self):
        self.assertEqual(W.ui("app.js").count("beatMatch(b, "), 3)            # itself, the library, the chooser
        self.assertIn("beatMatch(b, q)", W.ui("mixer.js"))


if __name__ == "__main__":
    unittest.main()
