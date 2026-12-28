"""Styles in the Mixer: all genres < genre < style, and house as a genre of its own (all genres < house < deep, tech, afro house).
The JavaScript checks need Node and are skipped where it isn't installed."""
import json
import os
import re
import subprocess
import sys
import unittest
from collections import Counter
from unittest import mock

import _setup
import composer as C
import rnbpop as RP
import instruments as I
import styles as SY
import test_ui_works as W

sys.path.insert(0, os.path.join(_setup.STUDIO, "app"))
import studio_app as APP

AV = sorted(set(I.SPECS) | set(I.SYNTHS))
HOUSES = ("house", "deep house", "tech house", "afro house")


def beat(genre, style="", seed=3, prefs=None, **k):
    return C.compose(genre, None, "", seed, "", None, 210.0, AV, prefs=prefs, recent=[], style=style, **k)


def same(a, b):
    return (a.inst, a.sections, a.notes, a.drums, a.bpm, a.key, a.design, a.checks) == (b.inst, b.sections, b.notes, b.drums, b.bpm, b.key, b.design, b.checks)


class Saved(unittest.TestCase):
    """What stands in the file."""
    def setUp(self):
        self.S = _setup.studio()
        self.S.mixer_settings(reset="all")
        self.addCleanup(self.S.mixer_settings, reset="all")
        self.addCleanup(setattr, C, "WISHES", {})

    def put(self, who, **k):
        return self.S.mixer_settings(update={"genre": who, **k})

    def test_the_narrower_one_wins(self):
        self.put("all", volume={"hats": -3, "bass": 1}, mute=["crash"], rules={"length": 180, "hooks": 2}, feel={"tone": "warm"}, inst={"lead": {"piano": 2}})
        self.put("trap", volume={"bass": 2}, mute=["perc"], rules={"length": 240}, inst={"lead": {"piano": .5, "bell": 0}})
        self.put("detroit", volume={"bass": 4}, mute=["pad"], rules={"length": 300}, feel={"tone": "dark"}, inst={"lead": {"piano": 100}})
        self.assertEqual(C.user_prefs("trap", "detroit"), {"inst": {"lead": {"piano": 100.0, "bell": 0.0}}, "volume": {"hats": -3.0, "bass": 4.0}, "mute": ["crash", "pad", "perc"],
                                                           "rules": {"length": 300.0, "hooks": 2}, "feel": {"tone": "dark"}})
        trap = C.user_prefs("trap")
        self.assertEqual((trap["volume"]["bass"], trap["rules"]["length"], trap["feel"]["tone"], trap["mute"]), (2.0, 240.0, "warm", ["crash", "perc"]))
        self.assertEqual(C.user_prefs("trap", "crunk"), trap)                  # a style without its own follows its genre
        self.assertEqual(C.user_prefs("drill", "detroit"), C.user_prefs("drill"))   # not a style of this genre
        self.assertEqual(C.user_prefs("trap", "no such style"), trap)

    def test_house_is_apart_from_pop(self):
        self.put("all", volume={"hats": -3})
        self.put("pop", volume={"bass": 5}, rules={"length": 300})
        for s in HOUSES:
            self.assertEqual(C.user_prefs("pop", s), {"inst": {}, "volume": {"hats": -3.0}, "mute": [], "rules": {}, "feel": {}}, s)
        for s in ("", "synth-pop", "dance pop"):
            self.assertEqual(C.user_prefs("pop", s)["volume"], {"hats": -3.0, "bass": 5.0}, s)
        self.put("house", volume={"bass": -2, "kick": 1})
        self.put("deep house", volume={"bass": -4})
        self.assertEqual(C.user_prefs("pop", "house")["volume"], {"hats": -3.0, "bass": -2.0, "kick": 1.0})
        self.assertEqual(C.user_prefs("pop", "afro house"), C.user_prefs("pop", "house"))
        self.assertEqual(C.user_prefs("pop", "deep house")["volume"], {"hats": -3.0, "bass": -4.0, "kick": 1.0})
        self.assertEqual(C.user_prefs("pop")["volume"]["bass"], 5.0)
        with open(C.prefs_file(), encoding="utf-8") as fh:                     # an older release reads "all" and "genres": nothing of house in there
            self.assertEqual(set(json.load(fh)["genres"]), {"pop"})

    def test_a_name_finds_its_page(self):
        self.put("UK drill", volume={"bass": 3})                               # (a style that names its genre)
        self.assertEqual(self.S.mixer_settings()["styles"], {"uk drill": {"volume": {"bass": 3}}})
        self.assertEqual(C.user_prefs("deep house"), C.user_prefs("pop", "deep house"))
        self.assertRaises(ValueError, self.put, "polka", volume={"bass": 3})

    def test_the_requests_style_is_known(self):
        self.put("detroit", rules={"length": 300})
        self.assertNotIn("length", C.user_prefs("trap").get("rules", {}))
        C.WISHES = {"style": "detroit"}
        self.assertEqual(C.user_prefs("trap")["rules"]["length"], 300.0)
        self.assertFalse(any(C.user_prefs("trap", "").values()))
        C.WISHES = {"style": "detroit", "rules": {"length": 120}}              # the request's own words win over every page
        self.assertEqual(C.user_prefs("trap")["rules"]["length"], 120)

    def test_reset_takes_one_page(self):
        for w in ("all", "trap", "detroit", "crunk", "house", "deep house"):
            self.put(w, volume={"bass": 2})
        self.assertEqual(set(self.S.mixer_settings(reset="detroit")["styles"]), {"crunk", "house", "deep house"})
        d = self.S.mixer_settings(reset="house")
        self.assertEqual((set(d["styles"]), set(d["genres"])), ({"crunk", "deep house"}, {"trap"}))
        self.assertEqual(set(self.S.mixer_settings(reset="trap")["styles"]), {"crunk", "deep house"})
        self.assertEqual(self.S.mixer_settings(reset="all"), {"genres": {}})

    def test_checked_like_a_genre(self):
        dirty = {"volume": {"bass": 3, "zz": 2, "lead": "x"}, "rules": {"hooks": 99, "length": 200}, "feel": {"swing": "none", "nope": 1}, "mute": ["bass", 7], "inst": "x"}
        clean = {"volume": {"bass": 3.0}, "rules": {"length": 200.0}, "feel": {"swing": "none"}, "mute": ["bass"]}
        got = C.clean_settings({"genres": {}, "styles": {"detroit": dirty, "House": dirty, "polka": dirty, "trap": dirty, "crunk": 5, "jerk": {}}})
        self.assertEqual(got, {"genres": {}, "styles": {"detroit": clean, "house": clean}})
        for bad in (None, 5, [], "x"):
            self.assertEqual(C.clean_settings({"genres": {}, "styles": bad}), {"genres": {}})

    def test_a_broken_file_breaks_no_beat(self):
        for bad in ({"genres": {}, "styles": 5}, {"genres": {}, "styles": {"detroit": 5}}, {"styles": {"detroit": {"inst": 5, "volume": [], "mute": 3, "rules": 1, "feel": 2}}}, {"genres": 4, "all": 3, "styles": []}):
            os.makedirs(os.path.dirname(C.prefs_file()), exist_ok=True)
            with open(C.prefs_file(), "w", encoding="utf-8") as fh:
                json.dump(bad, fh)
            self.assertEqual(C.user_prefs("trap", "detroit"), {}, bad)
            self.put("detroit", volume={"bass": 2})
            self.assertEqual(C.user_prefs("trap", "detroit")["volume"], {"bass": 2.0}, bad)

    def test_older_files_stay_as_they_are(self):
        old = {"all": {"volume": {"hats": -3.0}}, "genres": {"pop": {"rules": {"length": 300.0}}, "trap": {"mute": ["perc"]}}}
        self.assertEqual(C.clean_settings(old), old)
        self.assertNotIn("styles", C.clean_settings(old))

    def test_shared_settings_keep_the_styles(self):
        self.put("trap", volume={"bass": 1})
        self.put("detroit", volume={"bass": 2})
        self.put("house", rules={"length": 300}, inst={"lead": {"my_none": 100}})
        r = self.S.mixer_presets("save", "with styles")
        self.assertEqual({p["name"]: p["genres"] for p in r["presets"]}["with styles"], ["detroit", "house", "trap"])
        with open(os.path.join(r["folder"], "with styles.json"), encoding="utf-8") as fh:
            text = fh.read()
        self.assertEqual(set(json.loads(text)["genres"]), {"trap"})            # what an older release takes from it
        self.assertFalse(self.S.mixer_presets("default")["custom"])
        r = self.S.mixer_presets("import", "", text)
        self.assertTrue(r["ok"])
        self.S.mixer_presets("load", r["picked"])
        self.assertEqual(C.user_prefs("trap", "detroit")["volume"], {"bass": 2.0})
        self.assertEqual(C.user_prefs("pop", "deep house")["rules"], {"length": 300.0})
        self.assertEqual(self.S._mx_my_ids(self.S.mixer_settings()), ["my_none"])

    def test_only_a_style_is_something_of_his_own(self):
        self.put("detroit", volume={"bass": 2})
        self.assertTrue(self.S.mixer_presets("list")["custom"])


class Followed(unittest.TestCase):
    """The composer does what the page of a style says."""
    def setUp(self):
        self.S = _setup.studio()
        self.S.mixer_settings(reset="all")
        self.addCleanup(self.S.mixer_settings, reset="all")
        self.addCleanup(setattr, C, "WISHES", {})

    def test_saved_settings_reach_the_beat(self):
        kw = dict(volume={"kick": 3}, mute=["crash"], feel={"tone": "dark"}, rules={"bpm": [150, 152], "key": "Am", "hooks": 1, "intro": False}, inst={"lead": {"oud": 100}, "bass": {"bass_guitar": 100}})
        for genre, style in (("trap", "detroit"), ("hip hop", "modern west coast"), ("r&b", "neo soul"), ("pop", "house"), ("pop", "deep house")):
            self.S.mixer_settings(reset="all")
            self.S.mixer_settings(update={"genre": style, **kw})
            plain, C.WISHES = beat(genre, "", 5), {}
            by_wish = None
            for how in ("argument", "request"):
                C.WISHES = {"style": style} if how == "request" else {}
                S = beat(genre, style if how == "argument" else None, 5)
                n = [x[0] for x in S.sections]
                self.assertEqual((S.inst["lead"], S.inst["bass"], S.key, n[0] == "intro", sum(x.startswith("hook") for x in n)), ("oud", "bass_guitar", "Am", False, 1), (style, how))
                self.assertTrue(150 <= S.bpm <= 152, style)
                self.assertEqual((S.prefs["volume"], S.prefs["mute"], S.feel), ({"kick": 3.0}, ["crash"], {"tone": "dark"}))
                self.assertEqual(S.replay["prefs"], S.prefs)
                self.assertIn("muddy", C.user_choices(S))                      # the judges know it is his choice
                self.assertIn("intro_off", C.user_choices(S))
                self.assertTrue(C.his_pick(S, "lead", "oud"))
                self.assertTrue(by_wish is None or same(S, by_wish), (style, how))
                by_wish = S
            C.WISHES = {}
            self.assertEqual(plain.prefs, {}, style)                           # its genre is left alone

    def test_a_beat_plays_again_as_it_was(self):
        self.S.mixer_settings(update={"genre": "detroit", "feel": {"melody": "sparse"}, "inst": {"lead": {"flute": 100}}})
        a = beat("trap", "detroit", 8)
        self.S.mixer_settings(reset="all")
        self.S.mixer_settings(update={"genre": "detroit", "feel": {"melody": "busy"}})
        b = C.compose(**{k: v for k, v in a.replay.items()})
        self.assertEqual((a.inst["lead"], b.inst["lead"]), ("flute", "flute"))
        self.assertTrue(same(a, b))

    def test_every_weight_in_every_style(self):
        for n, s in SY.STYLES.items():
            D = self.S.mixer_defaults(n)["inst"]
            for role in ("lead", "chords", "bass"):
                x = D[role][0]
                never = [beat(s["parent"], n, sd, {"inst": {role: {x: 0}}}).inst[role] for sd in range(1, 4)]
                self.assertNotIn(x, never, (n, role))
                always = {beat(s["parent"], n, sd, {"inst": {role: {x: 100}}}).inst[role] for sd in range(1, 3)}
                self.assertEqual(always, {x}, (n, role))

    def test_an_added_sound_is_heard(self):
        for g, n in (("trap", "detroit"), ("drill", "uk drill"), ("boom bap", "jazz rap"), ("pop", "tech house")):
            got = sum(beat(g, n, sd, {"inst": {"lead": {"oud" if "oud" in AV else "sitar": 2}}}).inst["lead"] in ("oud", "sitar") for sd in range(1, 31))
            self.assertGreaterEqual(got, 10, n)

    def test_less_bass_of_a_kind_means_less(self):
        for g, n in (("drill", "uk drill"), ("r&b", "neo soul"), ("pop", "house")):
            x = self.S.mixer_defaults(n)["inst"]["bass"][0]
            was = sum(beat(g, n, sd, {}).inst["bass"] == x for sd in range(1, 41))
            now = sum(beat(g, n, sd, {"inst": {"bass": {x: .5}}}).inst["bass"] == x for sd in range(1, 41))
            self.assertLess(now, was, n)
            self.assertGreater(now, 0, n)

    def test_house_swings_as_told(self):
        odd = lambda S: max([abs(t / (S.bar_s / 16) - round(t / (S.bar_s / 16))) for t, p, _ in S.drums if p == "hat" and round(t / (S.bar_s / 16)) % 2] or [0])
        off = lambda S: S.design["house"]["swing"]
        for n in HOUSES:
            self.assertEqual(off(beat("pop", n, 4, {"feel": {"swing": "none"}})), 0, n)
            self.assertGreater(off(beat("pop", n, 4, {"feel": {"swing": "heavy"}})), off(beat("pop", n, 4, {"feel": {"swing": "light"}})), n)
            self.assertGreater(odd(beat("pop", n, 4, {"feel": {"swing": "heavy"}})), .02, n)
            a, b = beat("pop", n, 4, {"feel": {"swing": "heavy"}}, variety=47), beat("pop", n, 4, {}, variety=47)
            self.assertEqual(off(a), off(b), n)                                # (a beat of an older version stays what it was)

    def test_house_slides_as_told(self):
        n = lambda S: sum(1 for x in S.notes["bass"] if len(x) > 4 and x[4] is not None) / S.n_bars * 8
        for s in HOUSES:
            none, few, many = (n(beat("pop", s, 4, {"feel": f})) for f in ({}, {"slides": "few"}, {"slides": "many"}))
            self.assertTrue(none == 0 < few < many <= 3.5, (s, none, few, many))

    def test_the_length_of_the_style_is_used(self):
        self.S.mixer_settings(update={"genre": "pop", "rules": {"length": 400}})
        self.S.mixer_settings(update={"genre": "deep house", "rules": {"length": 260}})
        seen = []
        with mock.patch.object(self.S, "_composed_beat", lambda g, w, bpm, key, vb, dur, *a, **k: seen.append(dur) or (_ for _ in ()).throw(RuntimeError("enough"))):
            for style in ("deep house", "house", "dance pop"):
                C.WISHES = {"style": style}
                self.S.generate_Instrumental_Track(genre="pop")
        self.assertEqual(seen, [260.0, float(self.S.MAX_DUR), 400.0])


class Untouched(unittest.TestCase):
    """Nothing set for a style: every beat stays the beat it was."""
    def setUp(self):
        self.S = _setup.studio()
        self.S.mixer_settings(reset="all")
        self.addCleanup(self.S.mixer_settings, reset="all")

    def test_a_genres_settings_reach_its_styles_as_before(self):
        pf = {"volume": {"bass": 2}, "rules": {"length": 180}, "feel": {"tone": "warm"}, "inst": {"lead": {"piano": 2}}}
        for n, s in SY.STYLES.items():
            if n in HOUSES:
                continue
            self.S.mixer_settings(reset="all")
            self.S.mixer_settings(update={"genre": s["parent"], **pf})
            was = C._saved_prefs(s["parent"], "")
            self.assertTrue(same(beat(s["parent"], n, 6), beat(s["parent"], n, 6, was)), n)

    def test_settings_of_others_change_nothing(self):
        plain = {n: beat(s["parent"], n, 6, {}) for n, s in SY.STYLES.items()}
        genre = {g: beat(g, "", 6, {}) for g in C.GENRES}
        self.S.mixer_settings(update={"genre": "detroit", "inst": {"lead": {"oud": 100}}, "rules": {"length": 300}})
        self.S.mixer_settings(update={"genre": "house", "feel": {"tone": "dark"}, "rules": {"hooks": 1}})
        for n, s in SY.STYLES.items():
            self.assertEqual(same(beat(s["parent"], n, 6), plain[n]), n != "detroit" and n not in HOUSES, n)
        for g in C.GENRES:
            self.assertTrue(same(beat(g, "", 6), genre[g]), g)


class TheirOwnDefaults(unittest.TestCase):
    """What the page of a style shows is what the style does."""
    @classmethod
    def setUpClass(cls):
        cls.S = _setup.studio()
        cls.D = {n: cls.S.mixer_defaults(n) for n in SY.STYLES}
        cls.B = {n: [beat(s["parent"], n, sd * 31 + 2, {}) for sd in range(12)] for n, s in SY.STYLES.items()}

    def test_sounds(self):
        for n, bs in self.B.items():
            I_ = self.D[n]["inst"]
            for role, least in (("lead", .3), ("chords", .6), ("bass", 1)):
                got = Counter(b.inst[role] for b in bs)
                self.assertGreaterEqual(sum(v for k, v in got.items() if k in I_[role]) / len(bs), least, (n, role, got, I_[role]))
            for role in C.INST_ROLES:
                self.assertTrue(I_[role], (n, role))
                self.assertEqual(len(I_[role]), len(set(I_[role])), (n, role))
                self.assertFalse(set(I_[role]) - set(self.D[n]["own"]) - set(I_["bass"]), (n, role))
        self.assertEqual(self.D["uk drill"]["inst"]["bass"], ["808"])
        self.assertEqual(self.D["jazz rap"]["inst"]["bass"], ["upright_bass"])

    def test_tempo_and_form(self):
        for n, bs in self.B.items():
            R = self.D[n]["rules"]
            self.assertEqual(R["bpm"], list(SY.dna(SY.STYLES[n]["parent"], n)["bpm"]), n)
            self.assertTrue(all(R["bpm"][0] <= b.bpm <= R["bpm"][1] for b in bs), n)
            v = [b[2] // max(1, round(S.bpm / S.felt)) for S in bs for b in S.sections if b[0].startswith("verse")]
            self.assertGreaterEqual(sum(R["verse_bars"][0] <= x <= R["verse_bars"][1] for x in v) / len(v), .8, (n, R["verse_bars"], Counter(v)))
            self.assertGreater(sum(x >= R["verse_bars"][1] - 4 for x in v), 0, (n, R["verse_bars"], Counter(v)))

    def test_feel(self):
        for n, bs in self.B.items():
            F = self.D[n]["feel"]
            self.assertEqual(set(F), set(C.feel_defaults("trap")), n)
            self.assertFalse({b.scale_name for b in bs} - set(F["scale"].split(" / ")), n)
            sw = sum((b.design["house"]["swing"] * 2 if n in HOUSES else b.swing) for b in bs) / len(bs)
            self.assertEqual(F["swing"], "none" if sw < .05 else "light" if sw < .15 else "heavy", (n, sw))
            sl = sum(sum(1 for x in b.notes["bass"] if len(x) > 4 and x[4] is not None) / b.n_bars * 8 for b in bs) / len(bs)
            self.assertEqual(F["slides"] == "none", sl == 0, (n, sl))
        self.assertEqual([self.D[n]["feel"]["chords"] for n in ("detroit", "deep house", "neo soul")], ["simple", "9ths", "9ths"])

    def test_the_genres_pages_are_as_before(self):
        for g in C.GENRES:
            d = self.S.mixer_defaults(g)
            self.assertEqual((d["genre"], d["rules"]["bpm"]), (g, list(RP.TEMPO if g == "pop" else C.GD.dna(g)["bpm"])))   # (plain pop: its six kinds together)


HEAD = """const window = {}, localStorage = {getItem: () => null, setItem() {}}, document = {addEventListener() {}, querySelector: () => null, querySelectorAll: () => []};
const $ = () => null, esc = s => String(s), toast = () => {}, mmss = s => Math.floor(s / 60) + ":" + String(s % 60).padStart(2, "0"), GENRES = [], BEATS = [];
const t = (s, ...a) => s.replace(/\\{(\\d)\\}/g, (_, n) => a[+n]); window.t = t; const sent = []; let FILE = {genres: {}};
const api = async (p, d) => { if (d) sent.push([p, d]); return {ok: true, settings: FILE, defaults: DEFS, choices: CH, genres: GS, styles: ST, tops: TOPS, presets: []}; };
"""


@unittest.skipUnless(W.NODE, "Node isn't installed")
class ThePage(unittest.TestCase):
    def js(self, code, page="detroit"):
        S = _setup.studio()
        data = {"DEFS": S.mixer_defaults(page), "CH": {"melodic": [{"id": x, "name": x, "fam": "Keys", "feel": ""} for x in AV], "bass": [], "kit": [], "808": [], "drums": {}, "my808": []},
                "GS": list(C.GENRES), "ST": APP._styles(), "TOPS": APP._tops()}
        src = HEAD + "".join(f"const {k} = {json.dumps(v)};\n" for k, v in data.items()) + W.ui("mixer.js") + W.ui("mysounds.js") + "\n(async () => {\n" + code + "\n})();"
        r = subprocess.run([W.NODE, "-"], input=src, capture_output=True, text=True, encoding="utf-8", timeout=60)
        self.assertEqual(r.returncode, 0, r.stderr[-900:])
        return json.loads(r.stdout)

    def test_the_server_tells_the_page(self):
        with open(os.path.join(_setup.STUDIO, "app", "studio_app.py"), encoding="utf-8") as fh:
            src = fh.read()
        a = src.index('if u.path == "/api/mixer/genre"')
        self.assertIn('"styles": _styles(), "tops": _tops()', src[a:a + 1100])

    def test_two_rows(self):
        r = self.js("""const see = async g => { MX.genre = g; FILE = {all: {volume: {hats: -3}}, genres: {pop: {volume: {bass: 2}}}, styles: {detroit: {volume: {bass: 1}}, "deep house": {mute: ["perc"]}}};
  await mxLoad(); const h = mxGenreHTML(); return [...h.matchAll(/<div class="mx-genres[^"]*"[^>]*>(.*?)<\\/div>/gs)].map(m => [...m[1].matchAll(/<button class="chip ([^"]*)" (?:data-mxst )?data-mxg="([^"]*)"[^>]*>(.*?)<\\/button>/gs)].map(b => [b[2], b[1].trim(), b[3].includes("mx-dot")])); };
const out = {}; for (const g of ["all", "trap", "detroit", "house", "deep house", "pop", "rage"]) out[g] = await see(g); console.log(JSON.stringify(out));""")
        self.assertEqual([x[0] for x in r["all"][0]], ["all"] + list(C.GENRES) + ["house"])
        self.assertEqual((len(r["all"]), len(r["rage"])), (1, 1))              # (rage has no styles)
        styles = lambda g: [n for n, s in SY.STYLES.items() if s["parent"] == g and n not in HOUSES]
        self.assertEqual([x[0] for x in r["trap"][1]], ["trap"] + styles("trap"))
        self.assertEqual([x[0] for x in r["pop"][1]], ["pop"] + styles("pop"))
        self.assertEqual([x[0] for x in r["house"][1]], list(HOUSES))
        on = lambda g: [[x[0] for x in row if x[1] == "on"] for row in r[g]]
        self.assertEqual([on(g) for g in ("trap", "detroit", "house", "deep house")], [[["trap"], ["trap"]], [["trap"], ["detroit"]], [["house"], ["house"]], [["house"], ["deep house"]]])
        dots = lambda row: {x[0] for x in row if x[2]}
        self.assertEqual(dots(r["trap"][0]), {"trap", "house", "pop"})         # a genre is marked for its styles too
        self.assertEqual((dots(r["trap"][1]), dots(r["house"][1]), dots(r["pop"][1])), ({"detroit"}, {"deep house"}, {"pop"}))

    def test_what_it_says(self):
        r = self.js("""const see = async (g, f) => { MX.genre = g; FILE = f; await mxLoad(); return mxGenreHTML(); };
console.log(JSON.stringify([await see("detroit", {genres: {trap: {rules: {length: 300}}}}), await see("detroit", {genres: {}, styles: {detroit: {rules: {length: 150}}}}), await see("trap", {genres: {trap: {mute: ["perc"]}}})]));""")
        self.assertIn("Your settings for detroit. What you don't change here follows trap.", r[0])
        self.assertIn("Follows trap", r[0])
        self.assertIn("<small>~5:00</small>", r[0])                            # what it follows, not the studio's 3:30
        self.assertIn("<small>144–200</small>", r[0])                          # its own tempo, not trap's
        self.assertIn('data-mxreset="detroit">Reset only detroit<', r[1])
        self.assertIn("Your settings for trap. Anything you don't change stays the studio's default.", r[2])
        self.assertIn("Restore our defaults for trap", r[2])

    def test_pop_settings_and_house(self):
        r = self.js("""const see = async (g, f) => { MX.genre = g; FILE = f; await mxLoad(); return mxGenreHTML().includes("data-mxcopy"); }, pop = () => ({pop: {volume: {bass: 2}}});
console.log(JSON.stringify([await see("house", {genres: pop()}), await see("house", {genres: {}}), await see("house", {genres: pop(), styles: {house: {mute: ["perc"]}}}), await see("pop", {genres: pop()}), await see("deep house", {genres: pop()})]));""", "house")
        self.assertEqual(r, [True, False, False, False, False])

    def test_a_change_is_saved_where_it_belongs(self):
        r = self.js("""for (const g of ["detroit", "trap", "house"]) { MX.genre = g; FILE = {genres: {}}; await mxLoad(); mxTarget().volume = {bass: 2}; mxSave(); await mxFlush(); sent.push(JSON.parse(JSON.stringify(MX.cfg))); }
const c = {genres: {}}; MX.cfg = c; for (const g of ["all", "trap", "detroit", "house"]) mxTarget(g).inst = {lead: {my_x: 100}};
console.log(JSON.stringify({sent: sent.filter(Array.isArray).map(x => x[1].genre), cfg: c, uses: msUses("my_x").map(x => x.g)}));""")
        sec = {"inst": {"lead": {"my_x": 100}}}
        self.assertEqual(r, {"sent": ["detroit", "trap", "house"], "cfg": {"all": sec, "genres": {"trap": sec}, "styles": {"detroit": sec, "house": sec}}, "uses": ["all", "trap", "detroit", "house"]})

    def test_all_fourteen_languages(self):
        import test_create_page as P
        rows = P.rows()
        for text in ("Your settings for {0}. What you don't change here follows {1}.", "Reset only {0}", "{0} follows {1} again", "Follows {0}",
                     "House has its own page now: your {0} settings no longer reach it.", "Copy them here"):
            self.assertIn(text, W.ui("mixer.js"))
            self.assertEqual(len(set(rows[text])) > 10 and len(rows[text]), 14, text)
            for x in rows[text]:
                self.assertEqual(sorted(re.findall(r"\{\d\}", x)), sorted(re.findall(r"\{\d\}", text)), x)


if __name__ == "__main__":
    unittest.main()
