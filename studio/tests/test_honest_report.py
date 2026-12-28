"""The score is Beat Lab's own opinion and never stands without its weakest point; the report says why a beat is the way it is, only from what was
really used; "Report a problem" opens GitHub's form with nothing private in the address. The JavaScript checks need Node."""
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
import urllib.parse
import zipfile

import _setup
import composer as C
import genre_ways as GW
import report_i18n as RI
import report_to_word as RW
import styles as SY
import why
import test_finished
import test_ui_works as W

ui = W.ui
sys.path.insert(0, os.path.join(_setup.STUDIO, "app"))
import studio_app as APP

BENGALI = str.maketrans("০১২৩৪৫৬৭৮৯", "0123456789")
LANGS = [x for x in RI.ORDER if x != "en"]
FORMS = next((d for d in (os.path.join(_setup.STUDIO, "..", x, "ISSUE_TEMPLATE") for x in (".github", "github")) if os.path.isdir(d)), "")
HEAD = """const document = {addEventListener() {}, querySelector: () => null, querySelectorAll: () => [], body: {classList: {toggle() {}}}, documentElement: {}, getElementById: () => null, createTreeWalker: () => ({nextNode: () => null})};
const window = {}, NodeFilter = {}; class MutationObserver { observe() {} }
"""
APP_HEAD = """const esc = s => String(s ?? "").replace(/[&<>"]/g, c => ({"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;"}[c])), gradeCls = () => "g1", toast = x => out.toasts.push(x);
const els = {"#modal-body": {innerHTML: "", querySelectorAll: () => []}, "#modal": {classList: {remove() {}}}}, $ = q => els[q];
let BEATS = [], TEXT = ""; const out = {toasts: []}, api = async () => ({text: TEXT});
"""


def app_js(code):
    """The score's words, the report view and the problem buttons of app.js with every language, then this code; what it logs comes back."""
    a = ui("app.js")
    part = a[a.index("const weakOf ="):a.index("const IC =")] + a[a.index("async function readReport("):a.index('$("#modal-x").onclick')]
    r = subprocess.run([W.NODE, "-"], input=HEAD + ui("i18n.js") + APP_HEAD + part + "\n(async () => {" + code + "})();", capture_output=True, text=True, encoding="utf-8", timeout=60)
    if r.returncode:
        raise AssertionError(r.stderr[-800:])
    return json.loads(r.stdout)


def make(genre, seed, style="", bpm=None, prefs=None, words=""):
    return C.compose(genre, bpm, None, seed, words, None, 210.0, W.AV, prefs=prefs or {}, recent=[], **({"style": style} if style else {}))


REPORT = """=== STUDIO SESSION REPORT (New beat - composed by the studio, real instruments) ===
file: Trap_140BPM_Am.mp3
Head of Quality: 7.5/10 - biggest fix: hooks don't lift: only 1.2 dB over the verses, so they feel small
why: 140 BPM: the usual tempo of trap is 130 to 150. The tune: bells, a typical sound of trap.
length: 3:30
composed: trap at 140 BPM in Am (minor)

WHAT HAPPENED (the session, step by step)
  9. Head of Quality: 7.5/10 - biggest fix: hooks don't lift

PRODUCER CHECKS (structure + genre DNA)
  OK   the hook comes first, on purpose: Hook 1 at 0:07, after an intro of 7s
  FIX  the tense note of the hook doesn't resolve
"""


class TheScore(unittest.TestCase):
    def test_one_name_everywhere(self):
        for f in ("app.js", "index.html", "guide.js", "builder.js", "mixer.js", "notes.js", "update.js"):
            text = re.sub(r"/\^?Head of Quality:", "", ui(f))                    # (what reads the saved report)
            self.assertEqual(re.findall(r".{0,40}(?:Head of Quality|HEAD OF QUALITY|HoQ|رئيس الجودة).{0,20}", text), [], f)

    @unittest.skipUnless(W.NODE, "Node isn't installed")
    def test_the_weakest_point_stands_next_to_it(self):
        r = app_js("""const a = {hoq: 7.5, fix: "thin: only 9% low end - no weight at all"}, b = {hoq: 9, fix: ""}, said = {};
for (const l of UI_LANGS) { LANG_NOW = l; said[l] = [opinionOf(a), opinionOf(b), opinionOf({hoq: null, fix: ""})]; } console.log(JSON.stringify(said));""")
        self.assertEqual(r["en"], ["Beat Lab's own opinion: 7.5/10 · Weakest point: thin: only 9% low end - no weight", "Beat Lab's own opinion: 9/10 · No important weak point", ""])
        for lang in LANGS:
            self.assertRegex(r[lang][0].translate(BENGALI), r"(?<!\d)9 ?%|%9", lang)
            self.assertNotRegex(" ".join(r[lang]), r"opinion|[Ww]eak|only|thin", lang)

    def test_every_place_with_a_score_has_it(self):
        a = ui("app.js")
        for name, start in (("card", "function renderResult("), ("tile", "function tile("), ("row", "function row("), ("player", "async function play("), ("done", "function done(")):
            body = a[a.index(start):]
            self.assertRegex(body[:body.index("\n}\n")], r"weakOf\(|opinionOf\(", name)
        self.assertRegex(re.search(r'\$\("#pk-list"\)\.innerHTML.*', a).group(0), r"weakOf\(")

    @unittest.skipUnless(W.NODE, "Node isn't installed")
    def test_the_plain_words_know_every_fix(self):
        r = app_js("""LANG_NOW = "de"; console.log(JSON.stringify(%s.map(trFix)));""" % json.dumps([
            "not neo soul yet", "not trap yet: closer to drill", "clarity", "small / narrow - stereo width 0.12 (typical releases ~0.2-0.45)", "doesn't sound like the linked song yet (4/10 - less like it than a typical pop song)",
            "the master lowered production quality (take 7.1 -> beat 6.4)", "wrong vibe: asked for trap, but it sounds more like deep house (0.31)"]))
        self.assertEqual((r[0], r[1]), ("noch nicht neo soul", "noch nicht trap"))
        self.assertIn("0.12", r[3])
        self.assertIn("4/10", r[4])
        self.assertTrue(r[6].endswith("deep house"), r[6])
        for x in r:
            self.assertNotRegex(x, r"\b(yet|sounds|lowered|stereo width|clarity)\b")


class TheReport(unittest.TestCase):
    @unittest.skipUnless(W.NODE, "Node isn't installed")
    def test_the_top_of_the_report(self):
        r = app_js("""TEXT = %s; const page = async mine => { BEATS = [{name: "x.mp3", genre: "trap", mine}]; await readReport("x.mp3"); return els["#modal-body"].innerHTML; };
out.un = await page(null); out.rated = await page(8); LANG_NOW = "ar"; out.ar = await page(8); LANG_NOW = "en"; TEXT = ""; out.none = await page(null); console.log(JSON.stringify(out));""" % json.dumps(REPORT))
        top, pre = r["un"].split("<pre", 1)
        self.assertIn("7.5/10", top)
        self.assertIn("Weakest point: hooks don't lift: only 1.2 dB over the verses", top)
        self.assertIn("You haven't rated it yet", top)
        self.assertIn("The tune: bells, a typical sound of trap.", top)
        self.assertNotIn("why:", pre)                                          # (said once)
        self.assertNotIn("Head of Quality", pre)
        self.assertEqual(pre.count("Beat Lab's own opinion: 7.5/10 - weakest point:"), 1)      # the session's own step stays
        self.assertRegex(r["rated"], r'class="rp-you"><b>Your score: 8/10')
        self.assertNotRegex(r["ar"].split("<pre")[0], r"typical|usual|Weakest|opinion")
        self.assertIn("No report found", r["none"])
        self.assertNotIn("rp-top", r["none"])

    def test_the_word_copy(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "Trap_140BPM_Am.txt")
            for text in (REPORT, REPORT.replace(" - biggest fix: hooks don't lift: only 1.2 dB over the verses, so they feel small", " - nothing important left to fix")):
                with open(p, "w", encoding="utf-8") as fh:
                    fh.write(text)
                out = RW.to_word(p, out_dir=d, reports_dir=d, lang="en")
                with zipfile.ZipFile(out) as z:
                    said = " ".join(re.findall(r"<w:t[^>]*>([^<]*)", z.read("word/document.xml").decode("utf-8"))).replace("&apos;", "'")
                self.assertIn("Beat Lab's own opinion", said)
                self.assertIn("Weakest point:" if text is REPORT else "No important weak point", said)
                self.assertIn("usual tempo of trap", said)
                self.assertIn("the tense note of the hook", said)              # a check that failed isn't left out

    def test_the_newer_genres_lines_in_every_language(self):
        lines = ["no hook, on purpose: 3 long verses (24, 24, 20 bars)", "a short intro (7s), then the verse", "the hook comes first, on purpose: Hook 1 at 0:07, after an intro of 7s",
                 "3 hooks, 40 s or more apart", "one minor chord moved along whole, the bass and the tune go with it", "one short tense note in the hook, a half step from where it goes",
                 "club form: 32 bars of drums first, no tune before the groove", "2 drops at 1:02, 3:10, with kick and bass", "the kick is out in the breakdown", "32 bars of drums to mix out on",
                 "32 bars of drums to mix in on", "the hook opens the song, then 16 bars for the verse", "no hook to wait for: 24 bars to write on from the start", "a DJ intro: drums first, on purpose",
                 "the intro isn't one to mix in on", "the chord from outside the key (iv) clashes with the bass at 34s", "the moved chord clashes with the lead at 34s",
                 "the tense note of the hook doesn't resolve", "chords, bass and tune turn the corner together", "the bass stays behind when a chord comes early", "chords are struck right beside the bass",
                  "the riff hangs on a note outside the chord", "the part without chords at 34s isn't cowbell, bass and drums"]
        lines += ["parts without chords, on purpose: only the cowbell, the bass and the drums " + x for x in ("when the hooks begin", "in parts of the verses", "when the hooks begin and in parts of the verses")]
        lines += [f"one chord from outside the key: {a} for v, {b}; the bass and the tune go with it" for a, b in list(GW.WHAT.items()) + [("II7", "which pulls to the V")]]
        source = "".join(open(os.path.join(_setup.STUDIO, f), encoding="utf-8").read() for f in ("genre_ways.py", "club_form.py", "critic.py"))
        for x in ("long verses (", "or more apart", "moved along whole", "a half step from where it goes", "no tune before the groove", "with kick and bass", "is out in the breakdown", "to mix out on",
                  "opens the song, then", "to write on from the start", "a DJ intro: drums first", "doesn't resolve", "isn't cowbell, bass and drums", "when the hooks begin and in parts of the verses"):
            self.assertIn(x, source)                                           # (reworded there: it needs its translations again)
        self.every_language(lines + self.whys())

    def whys(self):
        return ["140 BPM: the usual tempo of r&b is 130 to 150.", "97 BPM: the tempo you chose.", "The tune: whistle lead, a typical sound of g-funk.", "The tune: oud, your choice.",
                "No hook: many detroit songs have none.", "The hook comes first: many hip hop songs start with it.", "Drums alone at the start and the end: a DJ can mix deep house in and out there."]

    def every_language(self, lines):
        was = RW.LANG
        try:
            for x in lines:
                RW.LANG = "en"
                self.assertEqual(RW._ar(x), x)
                nums = re.findall(r"\d+", x)
                for lang in LANGS:
                    RW.LANG = lang
                    got = RW._ar(x)
                    self.assertNotEqual(got, x, lang)
                    self.assertNotRegex(got, r"\\\d|\b(the|on purpose|with|which|from|tune|usual|many|bars)\b", (lang, x))
                    for n in nums:
                        self.assertIn(n, got.translate(BENGALI), (lang, x, got))
        finally:
            RW.LANG = was


class Why(unittest.TestCase):
    def test_only_what_is_true(self):
        for genre, style in (("trap", ""), ("drill", "uk drill"), ("g-funk", ""), ("trap", "detroit"), ("pop", "deep house"), ("phonk", "drift phonk"), ("r&b", "neo soul"), ("pop", "")):
            for seed in (2, 33, 64, 95):
                S = make(genre, seed, style)
                got = why.lines(S)
                self.assertLessEqual(len(got), 1)
                text = got[0] if got else ""
                name = style or genre
                m = re.search(r"(\d+) BPM: the usual tempo of (.+?) is (\d+) to (\d+)\.", text)
                if m:
                    self.assertEqual((int(m[1]), m[2]), (round(S.bpm), name))
                    self.assertEqual((int(m[3]), int(m[4])), tuple(SY.dna(genre, style)["bpm"]))
                    self.assertTrue(int(m[3]) <= int(m[1]) <= int(m[4]))
                self.assertEqual("No hook:" in text, S.form == "no hook")
                self.assertEqual("The hook comes first:" in text, S.form == "hook first")
                self.assertEqual("Drums alone" in text, S.form == "club")
                self.assertLessEqual(len(re.findall(r"\.(?: |$)", text)), 2, text)

    def test_what_somebody_chose(self):
        self.assertNotIn("usual tempo", "".join(why.lines(make("trap", 5, bpm=140))))         # asked for: no reason of ours
        S = make("drill", 5, prefs={"rules": {"bpm": 141}, "inst": {"lead": {"oud": 100}}})
        self.assertEqual(S.inst["lead"], "oud")
        self.assertEqual(why.lines(S), ["why: 141 BPM: the tempo you chose. The tune: oud, your choice."])
        S.mix_edit = {"mute": ["lead"]}
        self.assertNotIn("tune", why.lines(S)[0])                              # nobody hears it
        S = next(s for s in (make("trap", n, words="start with the hook") for n in range(1, 9)) if s.form == "hook first")
        self.assertNotIn("comes first", "".join(why.lines(S)))

    def test_a_finished_beat_has_the_line(self):
        F = test_finished.OnlyFinished()
        F.setUp()
        self.addCleanup(F.doCleanups)
        text = F.beat(lambda *a, **k: {})["text"]
        got = re.search(r"(?m)^why: .+$", text)
        self.assertTrue(got, text[:600])
        bpm = re.search(r"(?m)^composed: trap at (\d+) BPM", text).group(1)
        self.assertIn(f"{bpm} BPM: the usual tempo of trap is 130 to 150.", got.group(0))
        self.assertEqual(text.count("why: "), 1)

    def test_a_linked_song_is_not_given_reasons_of_ours(self):
        S = make("trap", 5)
        S.replay = dict(S.replay, follow={"like": {}})
        S.form = "classic"
        self.assertEqual(why.lines(S), [])

    @unittest.skipUnless(W.NODE, "Node isn't installed")
    def test_every_sentence_in_every_language(self):
        said = TheReport().whys()
        r = app_js("""const all = %s, o = {}; for (const l of UI_LANGS) { LANG_NOW = l; o[l] = all.map(trWhy).concat(trWhy(all[0] + " " + all[2]), trWhy("Something older.")); } console.log(JSON.stringify(o));""" % json.dumps(said))
        self.assertEqual(r["en"][:len(said)], said)
        for lang in LANGS:
            self.assertFalse(set(r[lang][:len(said)]) & set(said), lang)
            self.assertNotRegex(r[lang][len(said)], r"usual|typical")
            self.assertEqual(r[lang][-1], "Something older.")
        with open(why.__file__, encoding="utf-8") as fh:
            made = [re.sub(r"\{[^}]+\}", "{}", x) for x in re.findall(r'f"((?:No |The |Drums|\{S)[^"]*\.)"', fh.read())]
        keys = re.search(r"const WHY_SAYS = \[(.*?)\];", ui("i18n.js"), re.S).group(1)
        self.assertEqual(sorted(made), sorted(re.sub(r"\{\d\}", "{}", json.loads(x)) for x in re.findall(r'"(?:[^"\\]|\\.)*"', keys)))


class AProblem(unittest.TestCase):
    def test_nothing_private_in_the_address(self):
        for kind, genre, want in (("broken", "", {"template": "bug_report.yml"}), ("genre", "r&b", {"template": "wrong_genre.yml", "genre": "r&b"}), ("genre", "deep house", {"template": "wrong_genre.yml", "genre": "deep house"}),
                                  ("genre", r"C:\Users\someone\beat.mp3", {"template": "wrong_genre.yml"}), ("broken", "https://youtu.be/abc", {"template": "bug_report.yml"})):
            u = urllib.parse.urlsplit(APP.problem_url(kind, genre))
            self.assertEqual((u.scheme, u.netloc, u.path), ("https", "github.com", f"/{APP.REPO}/issues/new"))
            self.assertEqual(dict(urllib.parse.parse_qsl(u.query)), dict(want, version=APP.VERSION))
            self.assertNotRegex(APP.problem_url(kind, genre), r'[\s"]')

    def test_it_opens_the_form_and_nothing_else(self):
        _setup.OPENED.clear()
        self.assertFalse(APP._open_problem("other", "trap"))
        self.assertEqual(_setup.OPENED, [])
        if os.name == "nt":
            self.assertTrue(APP._open_problem("genre", "trap"))
            self.assertEqual(_setup.OPENED, [f'explorer.exe "{APP.problem_url("genre", "trap")}"'])

    @unittest.skipUnless(FORMS, "the GitHub forms aren't next to this copy")
    def test_the_forms_have_these_fields(self):
        for kind, f in APP.PROBLEM_FORMS.items():
            with open(os.path.join(FORMS, f), encoding="utf-8") as fh:
                form = fh.read()
            ids = re.findall(r"(?m)^    id: (\w+)$", form)
            self.assertEqual(len(ids), len(set(ids)), f)
            self.assertLessEqual(set(dict(urllib.parse.parse_qsl(urllib.parse.urlsplit(APP.problem_url(kind, "trap")).query))) - {"template"}, set(ids), f)
        with open(os.path.join(FORMS, "bug_report.yml"), encoding="utf-8") as fh:
            self.assertIn("only needed for remixes", fh.read())

    @unittest.skipUnless(W.NODE, "Node isn't installed")
    def test_two_buttons_in_the_report_and_the_guide(self):
        r = app_js("""for (const l of UI_LANGS) { LANG_NOW = l; out[l] = problemRow("r&b"); } console.log(JSON.stringify(out));""")
        for lang in RI.ORDER:
            self.assertEqual(re.findall(r'data-problem="(\w+)"', r[lang]), ["broken", "genre"])
            self.assertIn('data-genre="r&amp;b"', r[lang])
            self.assertEqual("Report a problem" in r[lang], lang == "en")
        self.assertIn("problemRow()", ui("guide.js"))
        self.assertIn("wireProblem(el)", ui("guide.js"))


if __name__ == "__main__":
    unittest.main()
