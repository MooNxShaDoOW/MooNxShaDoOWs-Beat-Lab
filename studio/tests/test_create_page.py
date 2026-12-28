"""The Create page for a first beat (Surprise me, what a genre is, House, length and hooks) and the window by keyboard and screen reader.
The JavaScript checks need Node and are skipped where it isn't installed."""
import json
import os
import re
import subprocess
import sys
import unittest
from unittest import mock

import _setup
import composer as C
import story as ST
import styles as SY
import test_ui_works as W

UI, ui = W.UI, W.ui
sys.path.insert(0, os.path.join(_setup.STUDIO, "app"))
import studio_app as APP

HEAD = """const window = {}, localStorage = {d: {}, getItem(k) { return this.d[k] ?? null; }, setItem(k, v) { this.d[k] = v; }}, document = {addEventListener() {}, querySelector: () => null, querySelectorAll: () => []};
const $ = () => null, esc = s => String(s), t = (s, ...a) => s.replace(/\\{(\\d)\\}/g, (_, n) => a[+n]), toast = () => {}, api = async () => ({}), BUSY = false, REQ_SAID = {};
const mmss = s => `${Math.floor(s / 60)}:${String(s % 60).padStart(2, "0")}`, art = g => /^[aeiou]|^r&b/.test(g) ? "an" : "a";
const GENRES = [], MX_HOOKS_UNTIL = UNTIL, MX_LONG_SAYS = "long"; let BEATS = [], sent = [];
const run = async s => { sent.push(s); return true; };
""".replace("UNTIL,", f"{int(ST.HOOKS_UNTIL)},")


def catalog():
    with mock.patch.dict(APP.STATE, {"S": None}):
        return APP.catalog()


def js(code):
    """builder.js with the studio's own catalogue, then this code; what it logs comes back."""
    r = subprocess.run([W.NODE, "-"], input=HEAD + ui("builder.js") + "\nCAT = " + json.dumps(catalog()) + ";\n" + code,
                       capture_output=True, text=True, encoding="utf-8", timeout=60)      # (too long for a command line)
    if r.returncode:
        raise AssertionError(r.stderr[-800:])
    return json.loads(r.stdout)


def rows():
    """The interface's texts: {English: [14 translations]}."""
    out, t = {}, ui("i18n.js")
    t = t[t.index("const UI_T = {"):t.index("const FIX_RX")]
    for k, v in re.findall(r'\n  ("(?:[^"\\]|\\.)*"): ?(\[(?:"(?:[^"\\]|\\.)*"|[\s,])*\])', t):
        out[json.loads(k)] = json.loads(v)
    return out


def understood(text):
    """What really reaches the composer for a sentence -> (the beat's settings, the wishes)."""
    S = _setup.studio()
    got = []
    with mock.patch.object(S, "generate_Instrumental_Track", lambda **a: got.append((a, dict(S._comp.WISHES or {}))) or "SUCCESS"), \
            mock.patch.object(S, "_research_style", lambda m: {"notes": [], "genre": "", "sounds": []}):
        S._studio_run(text)
    return got[0]


@unittest.skipUnless(W.NODE, "Node isn't installed")
class TheRequest(unittest.TestCase):
    def test_length_and_hooks_reach_the_composer(self):
        asked = [(h, n) for h in (None, 0, 1, 2, 3, 4) for n in (0, 120, 150, 300, 315, 600)]
        said = js("console.log(JSON.stringify(%s.map(([h, n]) => { resetBuilder(); Object.assign(B, {genres: ['trap'], hooks: h, len: n, bpm: 140, key: 'C#m', early: true}); return sentence(); })))" % json.dumps(asked))
        for (h, n), text in zip(asked, said):
            a, w = understood(text)
            r = w.get("rules") or {}
            self.assertEqual((a["genre"], a["bpm"], a["musical_key"]), ("trap", 140, "C# minor"), text)
            self.assertEqual(r.get("length"), n or None, text)
            self.assertEqual(r.get("hooks"), None if n > ST.HOOKS_UNTIL else h, text)      # a long beat has none anyway
            self.assertEqual("hook early" in text, h != 0 and n <= ST.HOOKS_UNTIL, text)

    def test_every_genre_and_style_with_everything_picked(self):
        cat = catalog()
        want = [(g, "") for g in cat["genres"] + list(cat["tops"])]
        want += [(g, s["name"]) for g in cat["genres"] for s in cat["styles"].get(g, [])]
        said = js("console.log(JSON.stringify(%s.map(([g, s]) => { resetBuilder(); Object.assign(B, {genres: [g], style: s, n: 2, moods: ['sad'], instr: ['piano', 'flute'], hooks: 2, len: 150}); return sentence(); })))" % json.dumps(want))
        for (g, s), text in zip(want, said):
            a, w = understood(text)
            style = s or (g if g in cat["tops"] else "")
            if s in cat["tops"] or (s and any(s.endswith(" " + x) for x in cat["tops"])):
                continue                                                        # (found under House: the next test)
            self.assertEqual((a["genre"], a["takes"], w.get("style", "")), (cat["tops"].get(g, g), 2, style), text)
            self.assertEqual(w["rules"], {"hooks": 2, "length": 150}, text)

    def test_house_is_a_genre_here(self):
        self.assertEqual(catalog()["tops"], {"house": "pop"})
        r = js("""const see = g => { B.genres = [g]; return stylesOf().map(s => s.name); };
resetBuilder(); const out = {list: genreList(), pop: see("pop"), house: see("house")};
out.said = out.house.map(s => { B.style = s; return sentence(); }); console.log(JSON.stringify(out));""")
        self.assertIn("house", r["list"])
        self.assertEqual(r["house"], ["deep house", "tech house", "afro house"])
        self.assertEqual(sorted(r["pop"] + r["house"] + ["house"]), sorted(n for n, s in SY.STYLES.items() if s["parent"] == "pop"))
        for s, text in zip(r["house"], r["said"]):
            a, w = understood(text)
            self.assertEqual((a["genre"], w["style"]), ("pop", s))

    def test_several_genres_keep_every_choice(self):
        both = [["house", "pop"], ["trap", "house"], ["r&b", "lo-fi", "house"], ["trap", "drill"]]
        said = js("console.log(JSON.stringify(%s.map(g => { resetBuilder(); Object.assign(B, {genres: g, moods: ['dark'], instr: ['piano', 'flute'], bpm: 120, key: 'Am', hooks: 2, len: 150, best: true}); return sentence(); })))" % json.dumps(both))
        for g, text in zip(both, said):
            a, w = understood(text)
            self.assertEqual([x.lower() for x in a["take_genres"]], ["pop" if x == "house" else x for x in g], text)
            self.assertEqual((a["takes"], a["bpm"], a["musical_key"], a["quality"]), (len(g), 120, "A minor", "best"), text)
            self.assertEqual(w["rules"], {"hooks": 2, "length": 150}, text)
            for word in ("dark", "piano", "flute"):
                self.assertIn(word, a["prompt_tags"], text)
            if "house" in g:
                self.assertEqual(w["styles"], ["house" if x == "house" else "" for x in g], text)

    def test_the_mixers_long_beats_say_so_too(self):
        r = js("""const out = [], at = (g, c, len) => { resetBuilder(); B.genres = [g]; B.len = len; MIXCFG = c; out.push(tooLong()); };
at("trap", null, 0); at("trap", {all: {rules: {length: 400}}}, 0); at("trap", {all: {rules: {length: 400}}, genres: {trap: {rules: {length: 200}}}}, 0);
at("house", {genres: {pop: {rules: {length: 400}}}}, 0); at("trap", {all: {rules: {length: 400}}}, 180); at("trap", null, 315);
at("house", {genres: {}, styles: {house: {rules: {length: 400}}}}, 0); at("pop", {genres: {}, styles: {house: {rules: {length: 400}}}}, 0);
const style = (g, s, c) => { resetBuilder(); B.genres = [g]; B.style = s; MIXCFG = c; out.push(tooLong()); };
style("trap", "detroit", {genres: {trap: {rules: {length: 200}}}, styles: {detroit: {rules: {length: 400}}}}); style("trap", "crunk", {genres: {trap: {rules: {length: 400}}}, styles: {detroit: {rules: {length: 200}}}});
style("house", "deep house", {genres: {}, styles: {house: {rules: {length: 400}}, "deep house": {rules: {length: 200}}}}); console.log(JSON.stringify(out));""")
        self.assertEqual(r, [False, True, False, False, False, True, True, False, True, True, False])   # (the style, else its genre - house is one - else all)

    def test_other_tasks_leave_house_and_the_form_out(self):
        r = js("""resetBuilder(); Object.assign(B, {genres: ["house"], hooks: 2, len: 400, link: "https://youtu.be/abcdefghi"}); const out = [];
for (const a of ["like", "remix", "swap"]) { setAction(a); out.push([sentence(), genreList()]); } console.log(JSON.stringify(out));""")
        for text, genres in r:
            self.assertNotRegex(text, r"house|hook|long")
            self.assertNotIn("house", genres)


@unittest.skipUnless(W.NODE, "Node isn't installed")
class SurpriseMe(unittest.TestCase):
    def test_not_the_last_beats_genres(self):
        r = js("""const pool = genreList(), last = ["trap", "drill", "house", "pop"], seen = {};
for (let i = 0; i < 3000; i++) { const g = surprisePick(pool, last); seen[g] = (seen[g] || 0) + 1; }
console.log(JSON.stringify({pool, seen, none: surprisePick(["trap"], ["trap"]), two: surprisePick(["trap", "pop"], ["pop", "trap"], () => 0)}));""")
        self.assertEqual(set(r["seen"]), set(r["pool"]) - {"trap", "drill", "house", "pop"})
        self.assertGreater(min(r["seen"].values()), 200)                       # all of them come up
        self.assertEqual((r["none"], r["two"]), ("trap", "trap"))

    def test_one_click_makes_one_beat(self):
        r = js("""(async () => { BEATS = [{genre: "deep house", parent: "pop"}, {genre: "detroit", parent: "trap"}, {genre: "g-funk"}];
const near = lastGenres(); B.moods = ["dark"]; for (let i = 0; i < 6; i++) { B.sending = false; await surprise(); }
console.log(JSON.stringify({near, sent, left: B.genres})); process.exit(0); })();""")
        self.assertEqual(r["near"], ["house", "trap", "g-funk"])
        self.assertEqual(len(r["sent"]), 6)
        got = [understood(x) for x in r["sent"]]
        names = [w.get("style") or a["genre"] for a, w in got]
        for a, b in zip(names, names[1:]):
            self.assertNotEqual(a, b)
        self.assertFalse({"house", "trap", "g-funk"} & set(names))
        for a, w in got[:1]:                                                    # what was picked already stays ("dark" plugg is a style of its own)
            self.assertIn("dark", f"{a.get('prompt_tags', '')} {w.get('style', '')}".split())
        self.assertEqual(r["left"], [])

    def test_a_picked_mood_stays_whatever_genre_comes_up(self):
        said = js("console.log(JSON.stringify(genreList().map(g => { resetBuilder(); Object.assign(B, {genres: [g], moods: ['dark']}); return [g, sentence()]; })))")
        self.assertIn("plugg", dict(said))
        for g, text in said:
            a, w = understood(text)
            self.assertEqual((a.get("prompt_tags", ""), w.get("style", "")), ("", "dark plugg") if g == "plugg" else ("dark", "house" if g == "house" else ""), text)


class Words(unittest.TestCase):
    def test_every_genre_and_style_has_its_line(self):
        said = dict(re.findall(r'\n  "?([\w&\- ]+?)"?: "((?:[^"\\]|\\.)*)"', ui("builder.js").split("const SAYS = {")[1].split("\n};")[0]))
        self.assertEqual(set(said), set(C.GENRES) | set(SY.STYLES))
        tr = rows()
        for k, v in said.items():
            self.assertLess(len(v), 90, k)
            self.assertIn(v, tr, k)

    def test_all_texts_have_14_translations_with_the_same_slots(self):
        tr = rows()
        self.assertGreater(len(tr), 700)
        for k, v in tr.items():
            self.assertEqual(len(v), 14, k)
            for x in v:
                self.assertTrue(x.strip(), k)
                self.assertEqual(sorted(set(re.findall(r"\{\d\}", x))), sorted(set(re.findall(r"\{\d\}", k))), (k, x))

    def test_what_the_window_says_is_translated(self):
        tr = rows()
        for f in ("builder.js", "a11y.js"):
            for k in re.findall(r'(?<![\w.])t\(("(?:[^"\\]|\\.)*")', ui(f)):
                self.assertIn(json.loads(k), tr, f)
        page = ui("index.html")
        for a in ("aria-label", "title"):
            for k in re.findall(rf'<(?!div class="brand")[^>]* {a}="([^"]+)"', page):
                self.assertIn(k, tr, a)
        for f in ("app.js", "mixer.js", "mysounds.js"):                          # names of buttons and fields written straight into the page
            for k in re.findall(r'(?:title|aria-label)="([^"$<>]+)"', ui(f)):
                self.assertIn(k, tr, f)

    def test_the_guide_explains_the_words(self):
        g = ui("guide.js")
        for part in (g[:g.index("\nar: [")], g[g.index("\nar: ["):]):
            box = part[part.index('["words"'):]
            box = box[:box.index("`]")]
            for w in ("Hook", "Verse", "808", "BPM", "Key", "Stems", "Master"):
                self.assertIn(f"<b>{w}</b>", box)
        self.assertIn('"words"', ui("builder.js"))                             # one click away from the Create page


class ByKeyboard(unittest.TestCase):
    def test_nothing_clickable_is_out_of_reach(self):
        css = ui("app.css")
        self.assertNotRegex(css, r"\.tg input\{[^}]*display:none")
        for f in sorted(x for x in os.listdir(UI) if x.endswith((".js", ".html"))):
            t = ui(f)
            self.assertNotRegex(t, r"<i [^>]*data-ms(?:unuse|x)", f)
            self.assertNotRegex(t, r"<i [^>]*data-mxx", f)
            self.assertNotRegex(t, r"<a data-", f)
            self.assertNotRegex(t, r"<input type=\"file\"[^>]*data-mxpimp hidden", f)
            for m in re.finditer(r'<div [^>]*data-(?:play|rateopen)="[^>]*>', t):
                self.assertIn('role="button" tabindex="0"', m.group(0), f)

    def test_the_page_loads_it(self):
        page = ui("index.html")
        self.assertLess(page.index("/ui/i18n.js"), page.index("/ui/a11y.js"))
        self.assertLess(page.index("/ui/a11y.js"), page.index("/ui/app.js"))
        self.assertRegex(page, r'id="modal"[^>]*>\s*<div class="modal-card glass" role="dialog" aria-modal="true"')
        self.assertRegex(page, r'id="toast" role="status"')

    @unittest.skipUnless(W.NODE, "Node isn't installed")
    def test_the_create_page_waits_for_the_other_files(self):
        """It is drawn with the Mixer's 5:00 rule, and mixer.js is loaded after builder.js."""
        code = HEAD.replace("MX_HOOKS_UNTIL =", "NOT_HERE =").replace("$ = () => null", "$ = () => ({querySelector: () => null, querySelectorAll: () => []})")
        r = subprocess.run([W.NODE, "-"], input=code + ui("builder.js"), capture_output=True, text=True, encoding="utf-8", timeout=60)
        self.assertEqual(r.returncode, 0, r.stderr[-400:])

    @unittest.skipUnless(W.NODE, "Node isn't installed")
    def test_space(self):
        t = ui("a11y.js")
        f = t[t.index("function spacePlays"):]
        r = W.TheWindow.run_js(self, f[:f.index("\n}\n") + 3] + """
const el = (tag, type, role) => ({tagName: tag, type, getAttribute: () => role || null}), out = {};
for (const [n, e] of Object.entries({nothing: null, button: el("BUTTON"), card: el("DIV", "", "button"), sw: el("INPUT", "checkbox"), slider: el("INPUT", "range"),
  text: el("INPUT", "text"), pad: el("TEXTAREA"), select: el("SELECT"), wave: el("DIV", "", "slider")})) out[n] = [spacePlays(e, true), spacePlays(e, false)];
console.log(JSON.stringify(out));""")
        self.assertEqual(r["nothing"], [True, True])
        for k in ("button", "card", "sw"):                                       # focused with the keyboard: pressed. Clicked with the mouse: music, as ever
            self.assertEqual(r[k], [False, True], k)
        for k in ("text", "pad", "select"):
            self.assertEqual(r[k], [False, False], k)
        for k in ("slider", "wave"):
            self.assertEqual(r[k], [True, True], k)


def _rgb(x):
    x = x if len(x) == 7 else "#" + "".join(c * 2 for c in x[1:])
    return [int(x[i:i + 2], 16) for i in (1, 3, 5)]


def _over(c, a, b):
    return [c[i] * a + b[i] * (1 - a) for i in range(3)]


def _light(c):
    r = [v / 12.92 if v <= .03928 else ((v + .055) / 1.055) ** 2.4 for v in (x / 255 for x in c)]
    return .2126 * r[0] + .7152 * r[1] + .0722 * r[2]


def contrast(a, b):
    a, b = sorted((_light(a), _light(b)), reverse=True)
    return (a + .05) / (b + .05)


def looks():
    """{(theme, accent): the colours} from app.css itself."""
    css = ui("app.css")
    base = dict(re.findall(r"--([\w-]+):([^;}]+)", css[:css.index("}")]))
    acc = {"violet": {}}
    for n, b in re.findall(r'body\[data-accent="(\w+)"\]\{([^}]*)\}', css):
        acc.setdefault(n, {}).update(re.findall(r"--([\w-]+):([^;}]+)", b))
    th = {"midnight": {}, "oled": dict(re.findall(r"--([\w-]+):([^;}]+)", re.search(r'body\[data-theme="oled"\]\{([^}]*)\}', css).group(1)))}
    return {(t, a): {**base, **x, **y} for t, x in th.items() for a, y in acc.items()}


def surfaces(c, glow):
    """The window, a panel on it, and the lighter fields on a panel; glow: how much of the accent's light lies behind them."""
    m = re.match(r"rgba\((\d+),(\d+),(\d+),([\d.]+)\)", c["panel"])
    page = _over(_rgb(c["a1"]), glow, _rgb(c["bg"]))
    panel = _over([int(x) for x in m.groups()[:3]], float(m.group(4)), page)
    return {"page": page, "panel": panel, "field": _over([255] * 3, .05, panel), "marked": _over([255] * 3, .07, panel)}


class FirstStart(unittest.TestCase):
    def test_a_name_typed_before_the_language_counts(self):
        """Name first, then the language: 'Let's go' stayed greyed out."""
        t = ui("app.js")
        t = t[t.index("function askName"):]
        self.assertIn('$("#nick-in").value = v; $("#nick-in").oninput();', t[:t.index("\n}\n")])


class Contrast(unittest.TestCase):
    def test_all_text_colours_in_both_themes_and_every_accent(self):
        worst = {}
        for (th, ac), c in looks().items():
            for glow in (0, .10 if th == "oled" else .22):
                for where, bg in surfaces(c, glow).items():
                    for name in ("tx", "mut", "dim", "a2t", "good", "mid", "bad"):
                        v = c[name] if c[name].startswith("#") else c["a2"]
                        k = contrast(_rgb(v), bg)
                        worst[(name, th)] = min(worst.get((name, th), 99), k)
                        self.assertGreaterEqual(round(k, 2), 4.5, (name, v, th, ac, where, glow))
            for a in ("a1", "a2"):                                               # the dark words on a picked chip
                self.assertGreaterEqual(contrast(_rgb("#0b0b12"), _rgb(c[a])), 4.5, (ac, a))

    def test_the_light_that_follows_the_music_leaves_text_readable(self):
        """For whoever asked Windows for more contrast. (The usual glow is brighter at its short peaks: that is its look.)"""
        css = ui("app.css").split("@media (prefers-contrast:more)")[1]
        for orb, colour, var in (("o1", "a1", "pulse"), ("o2", "a2", "glow")):
            low, more = map(float, re.search(rf"\.{orb}\{{opacity:calc\((\.\d+) \+ var\(--{var}\) \* (\.\d+)\)", css).groups())
            for (th, ac), c in looks().items():
                page = _over(_rgb(c[colour]), low + more, _rgb(c["bg"]))
                self.assertGreaterEqual(contrast(_rgb(c["mut"]), page), 4.5, (orb, th, ac))

    def test_no_accent_text_or_faded_words_around_it(self):
        css = ui("app.css")
        self.assertNotRegex(css, r"(?<![\w-])color:var\(--a2\)")
        self.assertNotRegex(css, r"\.chip small\{[^}]*opacity")
        for m in re.finditer(r"([^{}]+)\{([^}]*linear-gradient\((?:90|135)deg,var\(--a[12]\),var\(--a[12]\)\)[^}]*)\}", css):
            self.assertNotRegex(m.group(2), r"(?<![\w-])color:#fff", m.group(1).strip()[-60:])


if __name__ == "__main__":
    unittest.main()
