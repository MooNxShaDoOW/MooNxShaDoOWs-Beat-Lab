"""Several things of a beat changed at once: what is kept has the same notes and is played the same way, the rest is new, all in one new beat."""
import contextlib
import copy
import json
import os
import pickle
import random
import sys
import unittest
from collections import Counter
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _setup import studio
import test_create_page as P
import test_ui_works as W

S = studio()
import composer as C  # noqa: E402
import instruments as I  # noqa: E402

AV = set(I.SPECS) | set(I.SYNTHS)
SYNTHS = {"chords": "synth_pad", "lead": "square_lead", "counter": "synth_lead", "pad": "analog_pad", "double": "synth_pad", "arp": "pluck", "bass": "moog_bass"}
REAL = C.render


def song(genre="trap", seed=5, secs=60.0, style=""):
    s = C.compose(genre, None, None, seed, "", None, secs, AV, prefs={}, recent=[], variety=48, style=style)
    for p in s.notes:
        s.inst[p] = SYNTHS[p]
    return s


class Player:
    """A built-in synth that throws dice for every note, as the recorded instruments do: these need samples, which a test can't count on."""

    def __init__(self, inst):
        self.__dict__["inst"] = inst

    def __getattr__(self, k):
        if k == "perform":
            raise AttributeError(k)
        return getattr(self.inst, k)

    def __setattr__(self, k, v):
        setattr(self.inst, k, v)

    def render(self, m, v, d, rng):
        y = self.inst.render(m, v, d, rng)
        return None if y is None else y[: int(len(y) * rng.uniform(0.6, 1.0))]


def player(*_a):
    return Player(I._Synth("moog_bass"))


class Played(BaseException):
    """Every part has been played: the mixing that follows takes most of the time and isn't looked at here."""


def listen(s, to_the_end=False):
    """Plays a beat -> ({part: its sound before the mix}, [everything the bass and the drums place])."""
    parts, rest = {}, []
    prod, place = C._producer_part, C._place

    def p_(S_, p, name, y, *a):
        parts[p] = y.copy()
        rest.clear()
        return prod(S_, p, name, y, *a)

    def pl_(buf, y, t, pan=0.0):
        rest.append((round(t, 6), None if y is None else (len(y), float(abs(y).sum()))))
        return place(buf, y, t, pan)

    def enough(*_a):
        raise Played
    with mock.patch.object(C, "_producer_part", p_), mock.patch.object(C, "_place", pl_), mock.patch.object(I, "get", player), \
            mock.patch.object(C, "aim_at_refs", C.aim_at_refs if to_the_end else enough), contextlib.suppress(Played):
        REAL(s, os.path.join(S.STUDIO_DIR, "samples"), None, None, S.FFMPEG)
    return parts, rest


#  Four groups of one kind, so they can run side by side.
class Editing:
    def setUp(self):
        self.got = []

        def made(*a, project=None, **k):
            self.got.append(project)
            return {"text": "", "bpm": 1, "key": "Am", "ev": {"verdict": "GOOD"}}
        for p in (mock.patch.object(S, "_composed_beat", made), mock.patch.object(S, "_critique_line", lambda e: ""), mock.patch.object(S, "_folder_trouble", lambda: ""),
                  mock.patch.object(S._ins, "available", lambda *a: AV)):
            p.start()
            self.addCleanup(p.stop)
        random.seed(4)

    def edit(self, s, ch, quick=None):
        S._save_project("beat", s, {"kit": "classic"}, quick=quick)
        f = os.path.join(S.PROJECTS_DIR, "beat.pkl")
        before = open(f, "rb").read()
        r = S.edit_beat("beat.mp3", ch)
        self.assertEqual(open(f, "rb").read(), before)                        # the beat it comes from is never touched
        return r, (self.got.pop() if self.got else None)


class KeptParts(Editing, unittest.TestCase):
    def test_the_dice_are_found_again(self):
        s = song()
        for n in (0, 1, 7, 623, 624, 625, 5000):
            d = C._Dice(s, False)
            for _ in range(n):
                d.rng.getrandbits(32)
            self.assertEqual(d.count()[0], n)
            d.part("lead")
            nxt = d.rng.random()
            s2 = copy.deepcopy(s)
            s2.dice_kept = dict(s.dice)
            e = C._Dice(s2, False)
            e.rng.random()
            e.part("lead")
            self.assertEqual(e.rng.random(), nxt)

    def test_nothing_is_played_after_the_parts(self):
        s = song("trap", 5, 30.0)
        (a, a_rest), (b, b_rest) = listen(copy.deepcopy(s)), listen(copy.deepcopy(s), True)
        self.assertEqual(set(a), set(b))
        self.assertTrue(all((a[p] == b[p]).all() for p in a))
        self.assertEqual(a_rest, b_rest)

    def test_kept_parts_sound_exactly_as_before(self):
        differs = []
        for genre, seed in (("trap", 5), ("boom bap", 3)):
            s = song(genre, seed, 30.0)
            a, a_rest = listen(copy.deepcopy(s))
            self.assertGreater(len(a), 3)
            self.assertTrue(all(abs(x).max() > 0 for x in a.values()))
            for old in (False, True):                                         # old: a beat from before the dice were noted
                s0 = copy.deepcopy(s)
                if not old:
                    listen(s0)
                    self.assertIn("bass", s0.dice)
                with mock.patch.object(I, "get", player):
                    r, pj = self.edit(s0, {"reroll": ["lead"]})
                self.assertIn("SUCCESS", r)
                n = pj["S"]
                self.assertNotEqual(n.notes["lead"], s.notes["lead"])
                for p in s.notes:
                    if p != "lead":
                        self.assertEqual(n.notes[p], s.notes[p], p)
                self.assertEqual((n.drums, n.inst, n.sections, n.chords), (s.drums, s.inst, s.sections, s.chords))
                b, b_rest = listen(n)
                self.assertEqual(set(a), set(b))
                for p in a:
                    self.assertEqual(bool((a[p] == b[p]).all()), p != "lead", (genre, p, old))
                self.assertEqual(a_rest, b_rest, (genre, old))
            loose = copy.deepcopy(n)
            loose.dice_kept = {}
            b, b_rest = listen(loose)
            differs.append((any((a[p] != b[p]).any() for p in a if p != "lead"), b_rest != a_rest))
        self.assertTrue(any(x[0] for x in differs) and any(x[1] for x in differs), differs)   # (without them another melody changes how the others are played)

    def test_a_beat_that_isnt_changed_plays_as_ever(self):
        s = song("trap", 7, 30.0)
        a = listen(s)
        for again in (s, copy.deepcopy(s)):
            b = listen(again)
            self.assertTrue(all((a[0][p] == b[0][p]).all() for p in a[0]) and a[1] == b[1])


class ManyChanges(Editing, unittest.TestCase):
    def test_everything_at_once(self):
        s = song("g-funk", 6, 90.0)
        old = [{"do": {"wide": 1.0}, "hooks": []}]
        r, pj = self.edit(s, {"reroll": ["lead", "drums"], "inst": {"bass": "fm_bass"}, "quick": "a little darker, bigger hooks"}, quick=old)
        self.assertIn("SUCCESS", r)
        n = pj["S"]
        self.assertEqual(n.inst, dict(s.inst, bass="fm_bass"))
        self.assertEqual(pj["var"]["kit"], "classic")
        self.assertNotEqual(n.drums, s.drums)
        for p in s.notes:
            self.assertEqual(n.notes[p] == s.notes[p], p != "lead", p)
        self.assertEqual([x["do"] for x in pj["quick"]], [{"wide": 1.0}, {"dark": 0.5, "hooks": 1.0}])
        self.assertEqual(len(pj["quick"][1]["hooks"]), len([x for x in S._hook_places("beat", "", {"S": s})]))
        for w in ("new lead melody, drum pattern", "bass:", "darker (a little)", "bigger hooks"):
            self.assertIn(w, pj["note"])

    def test_other_kit_and_only_a_quick_change(self):
        with mock.patch.object(S, "_slib", lambda: mock.Mock(kits=lambda: ["classic", "deep"], flavours808=lambda: [])):
            _r, pj = self.edit(song(), {"kit": "deep"})
        self.assertEqual((pj["var"]["kit"], pj["S"].notes), ("deep", song().notes))
        _r, pj = self.edit(song(), {"quick": "darker"})
        self.assertEqual(pj["quick"], [{"do": {"dark": 1.0}, "hooks": []}])
        r, pj = self.edit(song(), {})
        self.assertTrue(r.startswith("ERROR") and pj is None)


class NewTakes(Editing, unittest.TestCase):
    def test_a_new_take_is_a_new_one(self):
        """It is there, it is another one, the hooks stay the same as each other as they were, and the bass stays on the kept kicks."""
        def hits(s, p):
            g = s.bar_s / 16
            return Counter((round(n[0] / g), n[1] % 12) for n in s.notes[p]) if p != "drums" else Counter((round(t / g), q) for t, q, _v in s.drums)

        def alike(a, b):
            return sum((a & b).values()) / max(1, sum(a.values()), sum(b.values()))

        def hooks(s, p):
            h = [round(b0 * 16) for n, b0, nb in s.sections if n.startswith("hook")][:2]
            size = 16 * min(nb for n, b0, nb in s.sections if n.startswith("hook"))
            a, b = (Counter({(t - o, q): c for (t, q), c in hits(s, p).items() if o <= t < o + size}) for o in h)
            return alike(a, b)
        for genre, seed in (("drill", 9), ("pop", 4), ("g-funk", 6)):
            s = song(genre, seed, 120.0)
            for p in ("lead", "bass", "drums"):
                took, same = S._new_take(s, s.replay, [p])
                self.assertEqual(same, [], (genre, p))
                n = took[p]
                self.assertTrue(n.notes["bass"] and n.drums)
                self.assertLess(alike(hits(n, p), hits(s, p)), 0.96, (genre, p))
                if len([x for x in s.sections if x[0].startswith("hook")]) > 1:
                    self.assertGreater(hooks(n, p), hooks(s, p) - 0.2, (genre, p))


class InRange(Editing, unittest.TestCase):
    def test_a_new_melody_for_a_swapped_instrument_lies_in_its_range(self):
        import instrument_book as IB
        s = song("trap", 5)
        s.inst["lead"] = "tuba" if IB.entry("tuba") else "upright_bass"
        C.fit_swap(s, "lead")
        e = IB.entry(s.inst["lead"])
        _r, pj = self.edit(s, {"reroll": ["lead"]})
        ns = pj["S"].notes["lead"]
        oc = (s.design.get("oct") or {}).get("lead", 0)
        self.assertGreater(sum(e["lo"] - 5 <= n[1] + oc <= e["hi"] + 5 for n in ns) / len(ns), 0.7)

    def test_what_was_switched_off_stays_off(self):
        s = next(x for x in (song("g-funk", k, 90.0) for k in range(1, 30)) if any(p == "scratch" for _, p, _ in x.drums))
        s.drums = [d for d in s.drums if d[1] != "scratch"]
        s.mix_edit = {"extras": {"scratch": "off"}}
        for _ in range(3):
            _r, pj = self.edit(s, {"reroll": ["drums"]})
            self.assertFalse([1 for _, p, _ in pj["S"].drums if p == "scratch"])

    def test_the_sounds_offered_are_the_beats_own(self):
        g, d = S._own_sounds(song("pop", 3)), S._own_sounds(song("pop", 3, style="deep house"))
        for p, x in (("chords", g), ("lead", g), ("chords", d), ("lead", d)):
            self.assertGreater(len(x[p]), 1)
        self.assertNotEqual(g["chords"], d["chords"])
        own = S.mixer_defaults("deep house")["inst"]
        self.assertTrue(set(own["chords"]) <= set(d["chords"]))
        s = song("pop", 3)
        s.prefs = {"inst": {"lead": {g["lead"][0]: 0}}}                       # set to Never: not offered either
        self.assertNotIn(g["lead"][0], S._own_sounds(s)["lead"])
        S._save_project("beat", song("pop", 3), {})
        info = S.mixer_info("beat")
        self.assertEqual({p["part"]: p["new"] for p in info["parts"] if p["inst"]}["chords"], False)
        json.dumps(info)
        with open(os.path.join(S.PROJECTS_DIR, "beat.pkl"), "rb") as fh:
            self.assertTrue(pickle.load(fh))


INFO = {"ok": True, "genre": "trap", "reroll": True, "kit": "classic", "parts": [{"part": p, "inst": i} for p, i in (("chords", "piano"), ("lead", "bell"), ("pad", "strings"), ("bass", "808"), ("kick", None))],
        "own": {"lead": ["bell", "flute", "piano"], "chords": ["piano"], "bass": ["808", "moog_bass"], "kit": ["classic", "deep"], "pad": ["strings", "choir"]},
        "choices": {"melodic": [{"id": x, "name": x.title()} for x in ("piano", "bell", "flute", "strings")], "bass": [{"id": "808", "name": "808"}, {"id": "moog_bass", "name": "Moog bass"}],
                    "kit": [{"id": "classic", "name": "classic"}, {"id": "deep", "name": "deep"}]}}


@unittest.skipUnless(W.NODE, "Node isn't installed")
class ThePage(unittest.TestCase):
    def ask(self, info, *does):
        code = """const mxPart = p => ({lead: "Lead melody", chords: "Chords", bass: "Bass", pad: "Pad"})[p] || p, mxKind = r => r === "bass" ? "bass" : "inst", niceName = (b, n) => n;
        BEATS = [{name: "A.mp3", mixer: true}]; const INFO = %s, out = [];
        for (const d of %s) { resetBuilder(); Object.assign(B, {action: "change", info: INFO, infoFor: "A.mp3", ...d}); out.push([problem(), summary(), sentence(), partsField()]); }
        console.log(JSON.stringify(out));""" % (json.dumps(info), json.dumps(does))
        return P.js(code)

    def test_one_line_and_one_request(self):
        nothing, much, surprise, chips = self.ask(INFO, {}, {"parts": {"lead": {"how": "new"}, "bass": {"how": "other", "id": "moog_bass"}}, "changes": ["darker"], "amt": {"darker": "little"}},
                                                  {"parts": {"lead": {"how": "other", "id": ""}, "drums": {"how": "other", "id": ""}}}, {"changes": ["darker"]})
        self.assertIn("pick what to change", nothing[0])
        self.assertEqual(much[0], "")
        self.assertEqual(much[1], "Stays: Drums, Chords · New: Lead melody · Other sound: Bass (Moog bass) · Darker (a little)")
        d = json.loads(much[2][len("mixer edit "):])
        self.assertEqual((d["beat"], d["changes"]), ("A.mp3", {"reroll": ["lead"], "inst": {"bass": "moog_bass"}, "quick": "a little darker"}))
        d = json.loads(surprise[2][len("mixer edit "):])["changes"]           # never the one it has, nor one another part plays
        self.assertEqual(d, {"inst": {"lead": "flute"}, "kit": "deep"})
        self.assertEqual(chips[2], "make it darker")                          # only a quick change: as always
        h = nothing[3]
        self.assertNotIn('data-bp="chords|', h.replace('data-bp="chords|"', ""))   # no new take of the chords, no other sound here: no buttons that do nothing
        self.assertIn('data-bp="lead|new"', h)
        self.assertIn("More parts", h)

    def test_another_beat_never_shows_the_rows_of_the_one_before(self):
        said = P.js("""const mxPart = p => p, niceName = (b, n) => n, el = {innerHTML: "", querySelector: () => null, querySelectorAll: () => []};
        document.querySelector = q => q === "#builder" ? el : null;
        BEATS = [{name: "A.mp3", mixer: true}, {name: "old.mp3", mixer: false}]; resetBuilder();
        Object.assign(B, {action: "change", info: %s, infoFor: "A.mp3", parts: {lead: {how: "new"}}, target: "old.mp3"});
        partsField(); loadParts(); console.log(JSON.stringify([B.info, B.parts, partsField()]));""" % json.dumps(INFO))
        self.assertEqual(said[:2], [{"ok": False}, {}])
        self.assertEqual(said[2].count("<button"), said[2].count("disabled"))
        d = W.ui("builder.js").split("function drawBuilder()")[1]
        self.assertLess(d.index("loadParts()"), d.index("partsField()"))

    def test_a_beat_without_a_project(self):
        (why, _s, _q, h), (ok, _s2, q, _h2) = self.ask({"ok": False}, {}, {"changes": ["more bass"], "parts": {"lead": {"how": "new"}}})
        self.assertTrue(why)
        self.assertIn("can't be played again", h)
        self.assertEqual(h.count("<button"), h.count("disabled"))
        self.assertEqual((ok, q), ("", "make it more bass"))


if __name__ == "__main__":
    unittest.main()
