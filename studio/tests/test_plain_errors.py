"""Every error on screen is a plain sentence that ends with something to do; instruments under other names are played, and it is said."""
import json
import os
import re
import sys
import tempfile
import unittest
import urllib.error

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "app"))
import plain_errors as P


def read(*p):
    with open(os.path.join(ROOT, *p), encoding="utf-8") as f:
        return f.read()


class Errors(unittest.TestCase):
    def said(self, do):
        with tempfile.TemporaryDirectory() as d:
            try:
                do()
            except Exception as e:
                out = P.say(e, d)
                with open(os.path.join(d, "errors.log"), encoding="utf-8") as f:
                    self.assertIn(type(e).__name__, f.read())                 # the technical side is kept
                return out
        self.fail("nothing went wrong")

    def test_each_kind(self):
        def up(e):
            def f():
                raise e
            return f
        full = OSError(28, "No space left on device")
        for do, want in ((lambda: open(os.path.join(ROOT, "no", "such.wav")), P.GONE), (up(PermissionError(13, "Permission denied")), P.HELD), (up(full), P.FULL),
                         (up(MemoryError()), P.MEMORY), (lambda: __import__("no_such_part"), P.MISSING), (up(urllib.error.URLError("x")), P.ONLINE),
                         (lambda: {}["x"], P.OTHER), (lambda: float("a b"), P.OTHER), (lambda: json.loads("{a b"), P.OTHER)):
            self.assertEqual(self.said(do), want)
        self.assertEqual(self.said(up(RuntimeError("CUDA out of memory. Tried to allocate 2 GiB"))), P.CARD)

    def test_a_sentence_of_our_own_stays(self):
        def do():
            raise ValueError("that file isn't audio the studio can read")
        self.assertEqual(self.said(do), "that file isn't audio the studio can read")

    def test_every_one_ends_with_a_step(self):
        for s in P.ALL:
            self.assertRegex(s, r"(try again|press Repair|run the health check)\.$")

    def test_no_raw_text_reaches_the_screen(self):
        for f in (("app", "studio_app.py"), ("studio_parts", "07_beats.py"), ("studio_parts", "10_remix.py")):
            s = read(*f)
            self.assertNotRegex(s, r'"(why|error)": (str\(e\)|f"\{type)', f)
            self.assertNotRegex(s, r"ERROR: \{e\}", f)

    def test_in_every_language(self):
        s = read("app", "ui", "i18n.js")
        for x in P.ALL:
            m = re.search("^  " + re.escape(json.dumps(x, ensure_ascii=False)) + r": (\[.*\]),$", s, re.M)
            self.assertTrue(m, x)
            self.assertEqual(len(json.loads(m.group(1))), 14, x)


class Guide(unittest.TestCase):
    LANGS = ("en", "ar", "zh", "hi", "es", "fr", "bn", "pt", "ru", "ur", "tr", "id", "ja", "ko", "de")

    def sections(self):
        s = read("app", "ui", "guide.js").replace("\r\n", "\n")
        s = s[s.index("const GUIDE = {"):s.index("\n};\n")]
        out = {}
        for l in self.LANGS:
            m = re.search(r"^" + l + r": \[\n(.*?)^\],$", s, re.S | re.M)
            self.assertTrue(m, l)
            out[l] = re.findall(r'^\["(\w+)", "([^"]+)", `(.*?)`\]', m.group(1), re.S | re.M)
        return out

    def test_the_whole_guide_in_every_language(self):
        g = self.sections()
        tags = lambda h: re.findall(r"</?(?:p|ul|ol|li|h\d|table|tr|td|th|div)\b", h)
        en = g["en"]
        self.assertEqual(len(en), 13)
        for l in self.LANGS[1:]:
            self.assertEqual([x[0] for x in g[l]], [x[0] for x in en], l)
            for (k, title, h), (_, _, en_h) in zip(g[l], en):
                self.assertEqual(tags(h), tags(en_h), (l, k))
                same = set(re.findall(r"<(?:p|li)>([^<{]{40,})<", h)) & set(re.findall(r"<(?:p|li)>([^<{]{40,})<", en_h))
                self.assertFalse(same, (l, k))                                # no English sentence left behind

    def test_folder_names_keep_their_backslash(self):
        self.assertNotRegex(read("app", "ui", "guide.js"), r"(?<!\\)\\_")

    def test_every_button_it_names_exists(self):
        words = read("app", "ui", "i18n.js")
        for l, secs in self.sections().items():
            for k, _, h in secs:
                for x in re.findall(r"\{\{~?(.+?)\}\}(?!\})", h):
                    key = json.dumps(x.split("|")[0], ensure_ascii=False)
                    self.assertRegex(words, r"(?m)^\s*(?:.*, )?" + re.escape(key) + r":", (l, k))

class Names(unittest.TestCase):
    def test_every_name_leads_to_a_sound_there_is(self):
        import composer as C
        import genre_instruments as G
        import other_names as O
        for to in O.NEAREST:
            self.assertTrue(to in C.WORDS or to in G.KIT_WORDS or to in G.all_instruments(), to)

    def test_it_is_said(self):
        import other_names as O
        t, said = O.nearest("a boom bap beat with Hammond B3 and viola")
        self.assertEqual(t, "a boom bap beat with organ and strings")
        self.assertEqual(len(said), 2)
        self.assertEqual(O.nearest("a trap beat with piano"), ("a trap beat with piano", []))
        self.assertEqual(O.nearest("no viola")[0], "no strings")
        self.assertEqual(O.nearest("no piano, no arp")[0], "no piano, no arp")
        self.assertEqual(O.nearest("a harp beat")[0], "a harp beat")          # (no "arp" inside a harp)

    def test_a_song_keeps_its_title(self):
        import other_names as O
        for t in ("make a beat like Prince - Viola", "remix Fiddle Song to trap", "https://youtu.be/abc arp", 'a beat called "Juno"'):
            self.assertEqual(O.nearest(t), (t, []))


if __name__ == "__main__":
    unittest.main()
