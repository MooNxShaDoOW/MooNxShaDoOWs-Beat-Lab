"""25 Dec:
every new g-funk beat is held against gfunk.py before he hears it, and the whole team knows the same numbers."""
import random
import types
import unittest
from unittest import mock

import _setup  # noqa: F401
import composer as C
import genre_dna as GD
import gfunk as G
import instruments as I
import session_player as SP
import team_room as T

try:
    import critic as CR
except Exception:
    CR = None
AV = set(I.SPECS) | set(I.SYNTHS)
BAR = 240.0 / 94


def beat(**k):
    """A small g-funk beat that is right in everything: intro, verse, hook."""
    n, secs = 20, [("intro", 0, 4), ("verse1", 4, 8), ("hook1", 12, 8)]
    drums = []
    for b in range(n):
        drums += [((b + x) * BAR, "kick", 0.9) for x in (0, 7 / 16, 0.5)] + [((b + x) * BAR, "snare", 0.9) for x in (0.25, 0.75)]
        drums += [((b + i / 8) * BAR, "hat", 0.5) for i in range(8)] + [((b + 15 / 16) * BAR, "hat", 0.2)]
    at = lambda xs: [((b + x) * BAR, m, d * BAR, 0.6) for b in range(n) for x, m, d in xs]
    S = types.SimpleNamespace(
        genre="g-funk", bpm=94.0, felt=94.0, bar_s=BAR, n_bars=n, sections=secs, drums=drums, words="", prefs={}, feel={}, design={"oct": {"lead": 0}, "loop": "i i IV IV"}, art={}, remix=False,
        voice={"way": "answer", "out": 0}, checks=[], inst={"lead": "gfunk_whistle", "bass": "moog_bass", "chords": "epiano", "pad": "strings", "arp": "clavinet"},
        notes={"lead": at([(.5, 76, .2), (.7, 79, .2)]), "bass": [x + (None,) for x in at([(0, 36, .2), (.44, 38, .2)])], "chords": at([(0, 60, .4), (0, 63, .4)]), "pad": at([(0, 55, 1)]), "arp": [x for x in at([(2 / 16, 60, .04), (6 / 16, 63, .04), (7 / 16, 60, .04)]) if x[0] >= 12 * BAR - .01]},
        replay={"variety": 41, "words": "", "style": ""})
    for a, v in k.items():
        setattr(S, a, v)
    return S


def bad(S):
    return [k for ok, k, _ in G.check(S) if not ok]


class TheCheck(unittest.TestCase):
    def test_a_right_beat_passes_everything(self):
        r = G.check(beat())
        self.assertEqual({k for _, k, _ in r}, set(G.NAMES))
        self.assertEqual([x for x in r if not x[0]], [])
        self.assertEqual(len(G.report(beat())), 1)
        self.assertIn("G-funk check: passed", G.report(beat())[0][1])

    def test_the_lead(self):
        for x in G.LEADS:
            self.assertNotIn("lead", bad(beat(inst=dict(beat().inst, lead=x))), x)
        self.assertEqual(bad(beat(inst=dict(beat().inst, lead="pluck"))), ["lead"])
        self.assertIn("lead", bad(beat(notes=dict(beat().notes, lead=[]))))

    def test_the_whistles_height(self):
        up = lambda k: dict(beat().notes, lead=[(t, m + k, d, v) for t, m, d, v in beat().notes["lead"]])
        for k, ok in ((-3, True), (4, True), (9, False), (12, False), (-12, False)):
            self.assertEqual("height" not in bad(beat(notes=up(k))), ok, k)
        self.assertEqual(bad(beat(design={"oct": {"lead": 12}})), ["height"])          # an octave added when it is played counts too
        one = beat()
        one.notes["lead"].append((3 * BAR, 91, 0.3, 0.5))
        self.assertEqual(bad(one), ["height"])                                         # one shrill note is enough
        self.assertEqual(bad(beat(inst=dict(beat().inst, lead="synth_lead"), notes=up(12))), [])   # (this rule is the whistle's)

    def test_one_gliding_voice(self):
        two = dict(beat().inst, counter="talkbox")
        self.assertEqual(bad(beat(inst=two, notes=dict(beat().notes, counter=beat().notes["lead"]))), ["gliders"])
        turn = [(t - 0.5 * BAR, m, d, v) for t, m, d, v in beat().notes["lead"]]       # they take turns: fine
        self.assertEqual(bad(beat(inst=two, notes=dict(beat().notes, counter=turn))), [])

    def test_kicks(self):
        no = [d for d in beat().drums if d[1] != "kick"]
        for k, ok in ((1, False), (2, False), (3, True), (4, True), (6, False)):
            S = beat(drums=no + [((b + i / k) * BAR, "kick", 0.9) for b in range(20) for i in range(k)])
            self.assertEqual("kicks" not in bad(S), ok, k)
        self.assertEqual(bad(beat(drums=no)), ["kicks"])
        rest = [d for d in beat().drums if not (d[1] == "kick" and 4 * BAR <= d[0] < 6 * BAR - 0.02)]
        self.assertEqual(bad(beat(drums=rest)), [])                                    # two bars without a kick are a rest

    def test_the_backbeat(self):
        S = beat()
        clap = [(t, "clap" if p == "snare" else p, v) for t, p, v in S.drums]
        self.assertEqual(bad(beat(drums=clap)), [])
        gone = lambda n: [d for d in S.drums if not (d[1] == "snare" and 4 * BAR <= d[0] < (4 + n) * BAR)]
        self.assertEqual(bad(beat(drums=gone(1))), [])                                 # 15 of 16 bars
        self.assertEqual(bad(beat(drums=gone(3))), ["backbeat"])
        self.assertEqual(bad(beat(drums=[(t, p, 0.2 if p == "snare" else v) for t, p, v in S.drums])), ["backbeat"])   # ghosts are no backbeat

    def test_the_hats(self):
        no = [d for d in beat().drums if d[1] != "hat"]
        hats = lambda xs: beat(drums=no + [((b + i / 16) * BAR, "hat", v) for b in range(20) for i, v in xs])
        self.assertEqual(bad(hats([(i, .5) for i in range(16)])), ["hats"])            # hard 16ths
        self.assertEqual(bad(hats([(i, .5 if i % 2 == 0 else .2) for i in range(16)])), [])   # soft ones in between
        self.assertEqual(bad(hats([(0, .5), (8, .5)])), ["hats"])                      # never an eighth in the whole beat
        thin = [d for d in beat().drums if not (d[1] == "hat" and 4 * BAR <= d[0] < 12 * BAR - .01 and round(d[0] / BAR * 16) % 4)]
        self.assertEqual(bad(beat(drums=thin)), [])                                    # a verse with only the beats, or without hats, is on purpose
        self.assertEqual(bad(beat(drums=[d for d in beat().drums if not (d[1] == "hat" and 4 * BAR <= d[0] < 12 * BAR - .01)])), [])
        self.assertEqual(bad(hats([])), ["hats"])

    def test_the_bass_rests(self):
        b = lambda xs: beat(notes=dict(beat().notes, bass=[((k + x) * BAR, 36, d * BAR, .8, None) for k in range(20) for x, d in xs]))
        self.assertEqual(bad(b([(0, 1)])), ["bass"])                                   # never stops
        self.assertEqual(bad(b([(0, .1)])), ["bass"])                                  # hardly there
        self.assertEqual(bad(b([(i / 8, .065) for i in range(8)])), ["bass"])          # half the time, but never a rest
        self.assertEqual(bad(b([])), ["bass"])
        S = b([(0, .5), (.5, .5)])
        S.art = {"bass": {round(x[0], 3): {"cut": .2 * BAR} for x in S.notes["bass"]}}   # the finger lifts early
        self.assertEqual(bad(S), [])

    def test_the_tempo(self):
        for t, ok in ((90, False), (91, True), (98, True), (99, False)):
            self.assertEqual("tempo" not in bad(beat(felt=t, bpm=t)), ok, t)

    def test_the_verses_stay_open(self):
        more = {p: beat().notes["pad"] for p in ("double", "arp")}
        S = beat(inst=dict(beat().inst, double="organ_soft", arp="guitar"), notes=dict(beat().notes, **more))
        self.assertEqual(bad(S), ["verse"])
        S.notes = dict(S.notes, **{p: [x for x in ns if x[0] >= 12 * BAR - .01] for p, ns in more.items()})   # in the hook they may
        self.assertEqual(bad(S), [])

    def test_the_band(self):
        S = beat()
        self.assertEqual(bad(beat(notes=dict(S.notes, arp=[]))), ["figure"])
        run = [((b + i / 16) * BAR, 60, .1, .5) for b in range(12, 20) for i in range(16)]
        self.assertEqual(bad(beat(notes=dict(S.notes, arp=run))), ["figure"])
        self.assertEqual(bad(beat(inst=dict(S.inst, chords="strings", pad="organ_soft"))), ["bed"])
        self.assertEqual(bad(beat(design=dict(S.design, loop="i VII VI V"))), ["loop"])

    def test_the_producer_knows_the_style(self):
        level = lambda g, st, k: SP.producer41(g, st, False, 5)["levels"][k]
        self.assertGreater(level("plugg", "pluggnb", "chords"), level("plugg", "", "chords"))
        self.assertLess(level("phonk", "drift phonk", "chords"), level("phonk", "", "chords"))
        self.assertLessEqual(level("rage", "", "pad"), level("trap", "", "pad"))                      # an extra layer sits low in rage
        self.assertEqual(SP.producer29("rage", False, 5)["levels"]["pad"] - 3, level("rage", "", "pad"))   # older beats keep theirs
        self.assertGreater(SP.producer41("g-funk")["box"], SP.producer41("trap")["box"])
        self.assertEqual(SP.producer41("trap", "", True, 9)["levels"], SP.producer29("trap", True, 9)["levels"])
        self.assertTrue(all(abs(v) <= 3 for t in (SP.PRODUCER_STYLE, SP.PRODUCER_GENRE41) for d in t.values() for v in d.values()))

    def test_a_verse_is_never_bare(self):
        S = beat()
        late = lambda p: [x for x in S.notes[p] if x[0] >= 12 * BAR - .01]
        self.assertEqual(bad(beat(notes=dict(S.notes, pad=late("pad"), lead=late("lead")))), ["bare"])

    def test_room_for_a_voice(self):
        self.assertEqual(bad(beat(voice=None)), ["voice"])
        self.assertEqual(bad(beat(voice={"way": "off", "out": 0})), ["voice"])
        self.assertEqual(bad(beat(notes=dict(beat().notes, lead=[(b * BAR, 76, BAR, .6) for b in range(20)]))), ["voice"])

    def test_what_he_chose_is_never_a_fault(self):
        pluck = dict(beat().inst, lead="pluck")
        self.assertEqual(bad(beat(inst=pluck, prefs={"inst": {"lead": {"pluck": 2}}})), [])
        self.assertEqual(bad(beat(inst=dict(pluck, lead="piano"), replay={"variety": 41, "words": "g-funk with a piano"})), [])
        self.assertEqual(bad(beat(felt=80, bpm=80, replay={"variety": 41, "bpm": 80})), [])
        self.assertEqual(bad(beat(felt=80, bpm=80, prefs={"rules": {"bpm": [78, 82]}})), [])
        self.assertEqual(bad(beat(voice={"way": "off"}, feel={"voice": "off"})), [])
        S = beat()
        self.assertEqual(bad(beat(drums=[], prefs={"mute": ["kick", "snare", "hats"]})), [])
        self.assertEqual(bad(beat(notes=dict(S.notes, bass=[]), prefs={"mute": ["bass"]})), [])
        long = dict(S.notes, bass=[(b * BAR, 36, BAR, .8, None) for b in range(20)])
        self.assertEqual(bad(beat(notes=long, inst=dict(S.inst, bass="808"), prefs={"inst": {"bass": {"808": 100}}})), [])

    def test_only_new_gfunk(self):
        for k in (dict(replay={"variety": 40}), dict(replay=None), dict(genre="trap"), dict(remix=True), dict(design={"style": "modern west coast"}),
                  dict(replay={"variety": 41, "follow": {"like": {}}})):
            self.assertEqual(G.check(beat(drums=[], **k)), [], k)
            self.assertEqual(G.report(beat(drums=[], **k)), [], k)

    def test_odd_beats_dont_break_it(self):
        odd = [dict(sections=[]), dict(sections=[("verse1", 0, 20)]), dict(sections=[("verse1", 0, 1)], n_bars=1), dict(notes={}), dict(notes={"lead": None}), dict(drums=[]), dict(inst={}),
               dict(drums=[], notes={}, sections=[], inst={}), dict(design=None, art=None, prefs=None, feel=None, voice=None), dict(bpm=188.0, felt=94.0, bar_s=BAR / 2), dict(bar_s=0)]
        for k in odd:
            for ok, key, words in G.check(beat(**k)):
                self.assertIn(key, G.NAMES)
                self.assertTrue(words)
        self.assertEqual(G.check(types.SimpleNamespace(genre="g-funk", replay={"variety": 41})), [])

    def test_real_drafts(self):
        for v in (40, 41):
            S = C.compose("g-funk", None, None, 7, "", None, 180.0, AV, prefs={}, recent=[], variety=v)
            self.assertEqual(any(G.SAYS in t for _, t in S.checks), v >= 41)            # in the team report, in plain words
            self.assertEqual(bool(G.check(S)), v >= 41)


class TheTeam(unittest.TestCase):
    def draft(self, sd, v=41, g="g-funk"):
        return C.compose(g, None, None, sd, "", None, 150.0, AV, prefs={}, recent=[], variety=v)

    def meet(self, right, v=41, g="g-funk", **k):
        """A meeting where only the drafts right(number) says so pass the check. -> (what was picked, how many were written)"""
        n = [0]

        def seed():
            n[0] += 1
            return n[0]
        with mock.patch.object(G, "check", lambda S: [(bool(right(S.seed)), "tempo", "94 BPM")] if G.counts(S) else []):
            return T.meeting(lambda sd: self.draft(sd, v, g), new_seed=seed, **k), n[0]

    def test_a_right_draft_always_wins(self):
        S = self.draft(3)
        with mock.patch.object(G, "check", lambda S: [(True, "tempo", "")]):
            clean = T.judge(S)
            poor = types.SimpleNamespace(**dict(vars(S), drums=[], notes=dict(S.notes, chords=[]), checks=[(False, "x")] * 10))
            worst = T.judge(poor)
        with mock.patch.object(G, "check", lambda S: [(False, "tempo", "")]):
            wrong = T.judge(S)
        with mock.patch.object(G, "check", lambda S: [(False, "tempo", ""), (False, "bass", "")]):
            two = T.judge(S)
        self.assertEqual(clean["total"], clean["paper"])
        self.assertEqual(wrong["faults"], ["tempo"])
        self.assertLess(two["total"], wrong["total"])
        self.assertLess(wrong["total"], worst["total"])                                # even the poorest right one
        self.assertLess(10 - sum(T.FAULT), -4.5 - 0.8 * 15)
        (got,), n = self.meet(lambda sd: sd == 5, drafts=8)
        self.assertEqual((got[1], n), (5, 8))

    def test_more_drafts_until_one_is_right(self):
        (got,), n = self.meet(lambda sd: sd == 9, drafts=4)
        self.assertEqual((got[1], n), (9, 9))
        self.assertEqual(got[0].team["drafts"], 9)
        self.assertTrue(any("5 of them extra" in t for _, t in got[0].checks))
        (got,), n = self.meet(lambda sd: False, drafts=4)
        self.assertEqual(n, 4 + T.EXTRA)
        self.assertLessEqual(T.EXTRA, 12)
        self.assertTrue(any("still misses: tempo" in t for _, t in got[0].checks))
        self.assertTrue(any(not ok and t.endswith(G.SAYS + "94 BPM") for ok, t in got[0].checks))
        self.assertTrue(0 < got[2]["paper"] <= 10 and any(f"{got[2]['paper']:.1f}/10 on paper" in t for _, t in got[0].checks))

    def test_several_takes_and_a_fixed_first_seed(self):
        got, n = self.meet(lambda sd: sd in (2, 6, 7), drafts=4, keep=3)               # three takes for the ears: three right ones
        self.assertEqual((sorted(x[1] for x in got), n), ([2, 6, 7], 7))
        first, r, seen = iter([77]), random.Random(4), []

        def seed():
            seen.append(next(first, None) or r.randint(1, 10 ** 6))
            return seen[-1]
        with mock.patch.object(G, "check", lambda S: [(False, "tempo", "94 BPM")]):
            T.meeting(self.draft, drafts=3, new_seed=seed)
        self.assertEqual((seen[0], len(seen), len(set(seen))), (77, 3 + T.EXTRA, 3 + T.EXTRA))

    def test_a_fault_costs_once_and_is_said_once(self):
        with mock.patch.object(G, "check", lambda S: [(False, "tempo", "88 BPM")]):
            S = self.draft(3)                                                          # producer_review wrote the line
            v = T.judge(S)
            bare = types.SimpleNamespace(**dict(vars(S), checks=[c for c in S.checks if G.SAYS not in c[1]]))
            self.assertEqual(T.judge(bare)["total"], v["total"])
            T.say(S, v, 16, [1, 2])
        self.assertEqual(sum(G.SAYS in t for _, t in S.checks), 1)

    def test_everything_else_meets_as_before(self):
        for g, v in (("g-funk", 40), ("trap", 41), ("boom bap", 41)):
            (got,), n = self.meet(lambda sd: False, v, g, drafts=4)
            self.assertEqual(n, 4, (g, v))
            self.assertNotIn("faults", got[2])
            self.assertFalse(any(G.SAYS in t for _, t in got[0].checks))

    def test_they_all_know_the_same(self):
        self.assertIn(f"{G.TEMPO[0]}-{G.TEMPO[1]} BPM", T.KNOWS["g-funk"][0])
        self.assertIn(f"{G.GLIDE_MS[0]}-{G.GLIDE_MS[1]} ms", SP.GFUNK_WAY["glide_lead"])
        way = " ".join(SP.gfunk_way(beat()))
        for w in ("one hand", "held notes", "rests", "Rhodes", "no extra swing"):
            self.assertIn(w, way)
        for src in (T.SOURCES["g-funk"], SP.SOURCES["g-funk"], GD.GENRE_DNA["g-funk"]["sources"]):
            self.assertTrue(any("syntorial" in x for x in src))
        self.assertIn("whine", GD.GENRE_DNA["g-funk"]["traits"][1])

    @unittest.skipIf(CR is None or not hasattr(CR, "_panel"), "critic not importable here")
    def test_the_producer_says_it(self):
        ev = {"problems": [], "works": [], "lines": [], "verdict": "GOOD", "mix": {}, "aspects": {}}
        said = lambda dna: next(x for x in CR._panel(ev, {"dna": dict(dna, genre="g-funk")}, "beat", "GFunk_94BPM_Am.mp3") if x[0] == "Producer")
        ok = said({"n": 2, "ok": 2, "missing": [], "passed": ["snare on 2 and 4", "G-funk check: passed - the whistle leads"]})
        no = said({"n": 2, "ok": 1, "missing": ["G-funk check: 88 BPM: it should be 91 to 98"], "passed": []})
        self.assertIn(("+", "G-funk check: passed - the whistle leads"), ok[3])
        self.assertIn(("-", "G-funk check: 88 BPM: it should be 91 to 98"), no[3])
        self.assertLess(no[1], ok[1])


if __name__ == "__main__":
    unittest.main()
