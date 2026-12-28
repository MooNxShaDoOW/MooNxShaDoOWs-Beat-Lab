"""Version 48: more of the forms g-funk really has - two leads that take turns, five kinds of lead, more beds, six ways for the bass - and a check that knows them
and still catches the wrong ones."""
import json
import types
import unittest
from collections import Counter

import _setup  # noqa: F401
import composer as C
import gfunk as G
import gfunk_play as GP
import instruments as I
import progressions as PG
import team_room as T
from test_gfunk_team import BAR, bad as faults, beat as beat41

AV = set(I.SPECS) | set(I.SYNTHS) | {"wah_guitar"}
MEL = ("chords", "lead", "counter", "arp", "double", "pad")
_CHAIN = []


def beat(**k):
    """The small right beat of test_gfunk_team, as version 48."""
    return beat41(**{"replay": {"variety": 48, "words": "", "style": ""}, **k})


def make(seed, variety=48, words="", prefs=None, recent=(), **kw):
    return C.compose("g-funk", kw.pop("bpm", None), kw.pop("key", None), seed, words, None, kw.pop("duration", 200.0), AV, prefs=prefs or {}, recent=list(recent), variety=variety, **kw)


def entry(S):
    return {"genre": "g-funk", "shape": S.form, "bpm": round(S.bpm), "key": S.key, "prog": S.prog, "inst": {k: v for k, v in S.inst.items() if k != "bass" and S.notes.get(k)}, "bass": S.inst["bass"],
            "design": json.loads(json.dumps({k: S.design.get(k) for k in C.REMEMBERED}, default=str))}


def chain():
    """Eighty beats, each knowing the six before it."""
    rec = []
    for i in range(0 if _CHAIN else 80):
        S = make(900 + i * 7919, recent=rec[:6])
        _CHAIN.append(S)
        rec.insert(0, entry(S))
    return _CHAIN


def inside(S, p, b0, nb):
    return [n for n in S.notes.get(p) or [] if b0 * S.bar_s - .04 <= n[0] < (b0 + nb) * S.bar_s - .04]


class TheCheck(unittest.TestCase):
    """What is planned passes; the same thing without a plan, or done wrong, does not."""

    def test_the_right_beat_is_right_here_too(self):
        self.assertEqual(faults(beat()), [])

    def test_tempo(self):
        for t, ok in ((85, False), (86, True), (102, True), (103, False)):
            self.assertEqual("tempo" not in faults(beat(felt=t, bpm=t)), ok, t)
        self.assertEqual(faults(beat41(felt=88, bpm=88)), ["tempo"])                    # an older beat keeps its numbers

    def lead(self, who, up=0, counter=None, at=(0, 4), **design):
        S = beat()
        S.inst = dict(S.inst, lead=who, **({"counter": counter} if counter else {}))
        S.notes = dict(S.notes, lead=[(t, m + up, d, v) for t, m, d, v in S.notes["lead"] if not (counter and at[0] * BAR <= t < at[1] * BAR)])
        if counter:
            S.notes["counter"] = [((b + x) * BAR, 67, .2 * BAR, .5) for b in range(*at) for x in (0, .25)]
        S.design = dict(S.design, **design)
        return faults(S)

    def test_who_leads(self):
        self.assertEqual(self.lead("square_lead", -10), [])
        self.assertEqual(self.lead("square_lead"), ["height"])                          # as high as a whistle: a second whistle
        self.assertEqual(self.lead("synth_lead"), ["height"])
        self.assertEqual(self.lead("organ", -8), ["lead"])                              # nobody planned that
        self.assertEqual(self.lead("organ", -8, lead_role="guest"), ["lead"])           # planned, but none of the signature sounds is heard
        self.assertEqual(self.lead("organ", -8, "talkbox", lead_role="guest"), [])
        self.assertEqual(self.lead("guitar", -8, "wurli", lead_role="guest"), ["lead"])
        for x in ("flute", "harp", "pluck", "strings_pizz", "marimba", "alto_sax"):
            self.assertIn("lead", self.lead(x, 0, "talkbox", lead_role="guest"), x)     # never, planned or not

    def test_a_wind_player_is_a_guest(self):
        self.assertEqual(self.lead("gfunk_whistle", 0, "flute"), [])                    # outside the hooks
        self.assertEqual(self.lead("gfunk_whistle", 0, "flute", (12, 16)), ["lead"])    # in the hook
        self.assertEqual(self.lead("gfunk_whistle", 0, "alto_sax", (14, 16)), ["lead"])

    def test_two_leads_take_turns(self):
        S = beat(inst=dict(beat().inst, counter="organ"), design=dict(beat().design, second={"who": "organ", "jobs": ["bridge"]}))
        S.notes["counter"] = [(t, 67, d, v) for t, m, d, v in S.notes["lead"]]
        self.assertEqual(faults(S), ["gliders"])
        S.notes["counter"] = [(t - .4 * BAR, 67, d, v) for t, m, d, v in S.notes["lead"]]
        self.assertEqual(faults(S), [])

    def test_every_bar_of_the_figure_breathes(self):
        with C.TUNE_.as_of(48):
            for s in range(400):
                f = GP.figure(s, "clavinet")
                for bar in f["bars"] + [f["turn"]]:
                    self.assertGreaterEqual(GP._gap([x[0] for x in bar]), 5, s)
                    self.assertLessEqual(len(bar), 7, s)

    def test_the_beds(self):
        S = beat()
        for x in G.SOFT_BEDS:
            self.assertEqual(faults(beat(inst=dict(S.inst, chords=x, pad="organ_soft"))), [], x)
            self.assertIn("bed", faults(beat(inst=dict(S.inst, chords=x, pad="organ_soft"), notes=dict(S.notes, arp=[]))))   # it lies still and nobody plays on it
        self.assertEqual(faults(beat(inst=dict(S.inst, chords="piano"))), ["bed"])
        strokes = [((b + p / 16) * BAR, m, .05 * BAR, .5) for b in range(20) for p in (2, 6, 7, 11) for m in (60, 63)]
        clav = dict(S.inst, chords="clavinet", arp="guitar")
        self.assertEqual(faults(beat(inst=clav, notes=dict(S.notes, chords=strokes, arp=[]))), [])
        self.assertIn("bed", faults(beat(inst=clav, notes=dict(S.notes, chords=strokes, arp=[], pad=[]))))   # no pad under it
        self.assertIn("bed", faults(beat(inst=clav)))                                   # a clavinet that is held
        run = [((b + p / 16) * BAR, 60, .05 * BAR, .5) for b in range(20) for p in range(16)]
        self.assertEqual(faults(beat(inst=clav, notes=dict(S.notes, chords=run, arp=[]))), ["figure"])

    def test_no_figure_only_when_somebody_answers(self):
        S = beat()
        answers = dict(S.notes, arp=[], counter=[((b + .05) * BAR, 60, .3 * BAR, .4) for b in range(12, 20)])
        inst, none = dict(S.inst, counter="organ"), dict(S.design, figure="none")
        self.assertEqual(faults(beat(inst=inst, notes=answers, design=none)), [])
        self.assertEqual(faults(beat(inst=inst, notes=answers)), ["figure"])            # not planned
        self.assertEqual(faults(beat(inst=inst, notes=dict(answers, counter=[]), design=none)), ["figure"])   # planned, but it is empty there

    def test_long_roots(self):
        long_ = lambda x, **k: faults(beat(notes=dict(beat().notes, bass=[(b * BAR, 36, x * BAR, .8, None) for b in range(20)]), design=dict(beat().design, **k)))
        self.assertEqual(long_(.75), ["bass"])
        self.assertEqual(long_(.75, bass_riff={"way": "long"}), [])
        self.assertEqual(long_(.97, bass_riff={"way": "long"}), ["bass"])               # it still has to let go
        self.assertEqual(long_(.75, bass_riff={"way": "octave"}), ["bass"])

    def test_the_intro_rule(self):
        S = make(5)
        rule = lambda S: next(ok for ok, w in C.producer_review(S) if "Hook 1 at" in w)
        for v, bpm, bars, ok in ((48, 95, 8, True), (48, 86, 8, True), (48, 95, 10, False), (47, 95, 8, False), (47, 95, 6, True)):
            S.bpm = S.felt = float(bpm)
            S.bar_s, S.hook1 = 240.0 / bpm, 60
            S.sections = [("intro", 0, bars)] + [(k, b, n) for k, b, n in S.sections[1:]]
            S.replay = dict(S.replay, variety=v)
            self.assertEqual(rule(S), ok, (v, bpm, bars))


class TheBeats(unittest.TestCase):
    def test_every_beat_passes(self):
        for S in chain():
            self.assertEqual(faults(S), [], S.seed)
            self.assertEqual([w for ok, w in S.checks if not ok], [], S.seed)
            self.assertEqual(T.judge(S)["broken"], [], S.seed)

    def test_the_leads_and_their_shares(self):
        n = Counter(GP._kind(S.inst["lead"]) for S in chain())
        for k, lo, hi in (("whistle", .25, .45), ("talk box", .15, .38), ("low synth", .05, .25), ("keys", .06, .27), ("guitar", .03, .2)):
            self.assertTrue(lo <= n[k] / 80 <= hi, (k, n))
        who = [S.inst["lead"] for S in chain()]
        whistle = ["gfunk_whistle" in {S.inst[p] for p in MEL if S.notes.get(p)} for S in chain()]
        self.assertFalse([i for i, (a, b) in enumerate(zip(who, who[1:])) if GP._kind(a) == GP._kind(b)])
        self.assertFalse([i for i, (a, b) in enumerate(zip(whistle, whistle[1:])) if a and b])
        old = {"inst": {"lead": "synth_lead"}, "design": {}}                            # an older beat's synth lead was a high one
        self.assertFalse([s for s in range(60) if make(s, recent=[old], duration=100.0).inst["lead"] == "gfunk_whistle"])

    def test_two_leads_take_turns(self):
        two = [S for S in chain() if S.design.get("second")]
        self.assertGreater(len(two), 60)
        for S in two:
            sec, at = S.design["second"], [x for x in S.design["lead_plan"]["at"] if x[3] in S.design["second"]["jobs"]]
            self.assertEqual(S.inst["counter"], sec["who"])
            self.assertNotEqual(sec["who"], S.inst["lead"])
            self.assertTrue(at and "theme" not in sec["jobs"])
            for x in at:
                self.assertFalse(inside(S, "lead", x[1], x[2]), S.seed)
                self.assertTrue(inside(S, "counter", x[1], x[2]) or x[3] != sec["jobs"][0], S.seed)
            for a in S.notes["lead"]:
                self.assertFalse([b for b in S.notes["counter"] if min(a[0] + a[2], b[0] + b[2]) - max(a[0], b[0]) > .12], S.seed)
            lo, hi = GP._where(S, sec["who"])[1]
            self.assertTrue(all(lo <= n[1] <= hi for a, z in sec["at"] for n in S.notes["counter"] if a - .06 <= n[0] < z), S.seed)

    def test_guests(self):
        for S in chain():
            if S.inst["lead"] in G.GUESTS:
                self.assertIn(S.design["second"]["who"], G.SIGNATURE)
        self.assertTrue({S.inst["lead"] for S in chain()} <= set(G.SIGNATURE) | set(G.GUESTS))
        winds, r = 0, []
        for i in range(160):
            S = make(20 + i * 37, recent=r[:6], duration=120.0)
            r.insert(0, entry(S))
            if S.inst["counter"] in G.WINDS and S.notes["counter"]:
                winds += 1
                self.assertFalse([1 for k, b, n in S.sections if k.startswith("hook") and inside(S, "counter", b, n)], S.seed)
        self.assertTrue(1 <= winds <= 13, winds)

    def test_what_waits_for_the_hook_really_waits(self):
        for S in chain():
            p, hooks = S.design.get("hook_sound"), [(b, n) for k, b, n in S.sections if k.startswith("hook")]
            if p:
                self.assertTrue(all(any(b * S.bar_s - .1 <= x[0] < (b + n) * S.bar_s for b, n in hooks) for x in S.notes[p]), (S.seed, p))

    def test_the_hook_is_the_same_every_time(self):
        for S in chain():
            hs = [(b, n) for k, b, n in S.sections if k.startswith("hook")]
            for p in list(S.notes):
                a = [[(round(x[0] - b * S.bar_s, 2), x[1]) for x in inside(S, p, b, min(n, hs[0][1]))] for b, n in hs]
                self.assertTrue(all(x == a[0] for x in a), (S.seed, p))

    def test_loops(self):
        n = Counter(PG._key(S.design["loop"]) for S in chain())
        self.assertGreaterEqual(len(n), 14)
        major = [S for S in chain() if S.scale_name == "major"]
        self.assertTrue(1 <= len(major) <= 8, len(major))
        for S in major:
            self.assertFalse(S.key.endswith("m"))
        for S in chain():
            self.assertLessEqual(len(set(S.design["loop"].split())), 3)
        for i in range(60):
            self.assertNotEqual(make(i, key="Am", duration=100.0).scale_name, "major")          # a key that was asked for stays
        got = Counter()
        with C.TUNE_.as_of(48):
            for s in range(3000):
                got[PG._key(PG.pick("g-funk", "minor", s, few="key")[0])] += 1
        self.assertLess(abs(got[PG._key("i i iv iv")] / got[PG._key("i iv i iv")] - 1), .2)     # its two spellings are one circle
        self.assertLess(got[PG._key("i i iv v")], .35 * got[PG._key("i iv i iv")])              # one source only: rare

    def test_a_verse_may_stay_home(self):
        home = [S for S in chain() if S.design.get("stay")]
        self.assertTrue(8 <= len(home) <= 28, len(home))
        for S in home:
            for k, b, n in S.sections:
                if k.startswith("verse"):
                    self.assertEqual({d for d, _ in S.chords[b:b + n]}, {0})
            self.assertTrue(any(len({d for d, _ in S.chords[b:b + n]}) > 1 for k, b, n in S.sections if k.startswith("hook")))

    def test_chord_colours(self):
        n = Counter(S.design["colour"] for S in chain())
        self.assertTrue(n[7] > n[11] < n[9] and n[11], n)
        self.assertEqual(C.chord_notes(C.SCALES["dorian"], 0, 0, 11)[0], [0, 3, 5, 10])         # the 11th of a minor chord
        self.assertEqual(C.chord_notes(C.SCALES["dorian"], 0, 3, 11)[0], [5, 9, 0, 3])          # not on a major one: it would rub
        self.assertEqual(make(3, prefs={"feel": {"chords": "simple"}}).design.get("colour"), None)

    def test_beds(self):
        kind = lambda x: next(k for k, (_, xs) in GP.BEDS.items() if x in xs)
        n = Counter(kind(S.inst["chords"]) for S in chain())
        for k, lo, hi in (("keys", .38, .7), ("organ", .05, .27), ("pad", .1, .34), ("stabs", .03, .2)):
            self.assertTrue(lo <= n[k] / 80 <= hi, (k, n))
        none = [S for S in chain() if S.design.get("figure") == "none"]
        self.assertTrue(1 <= len(none) <= 16, len(none))
        for S in chain():
            if kind(S.inst["chords"]) == "stabs":
                self.assertTrue(all(x[2] < .15 * S.bar_s for x in S.notes["chords"]))
                self.assertFalse(S.notes["arp"])
                self.assertGreater(sum(x[2] for x in S.notes["pad"]), 1.5 * sum(b for _, _, b in S.sections) * S.bar_s)

    def test_the_bass_has_six_ways(self):
        way = [S.design["bass_riff"]["way"] for S in chain()]
        n = Counter(way)
        self.assertEqual(set(n), set(GP.WAYS_BASS))
        self.assertLess(n["long"], 9)
        self.assertFalse([1 for a, b in zip(way, way[1:]) if a == b])
        for S in chain():
            on, did = {round(x[0], 3) for x in S.notes["bass"]}, S.design["bass_riff"].get("did") or {}
            art = [a["glide"] for t, a in S.art["bass"].items() if a.get("glide") and t in on]
            if S.inst["bass"] == "bass_guitar" or S.design["bass_riff"]["way"] != "slide":
                self.assertFalse(art, S.seed)                                          # a slide is the synth's
            else:
                bars = sum(n for k, _, n in S.sections if k.startswith(("verse", "hook")))
                self.assertTrue(0 < len(art) <= bars / 2 + 4, S.seed)
                self.assertTrue(all(-5 <= k <= -2 and 40 <= ms <= 90 for k, ms, *_ in art))
            for x in S.notes["bass"]:
                sc = S.chords[min(int((x[0] + .04) / S.bar_s), S.n_bars - 1)][1]
                self.assertIn((x[1] - S.tonic) % 12, {q % 12 for q in sc}, S.seed)
                self.assertTrue(28 <= x[1] <= 55, x[1])
            if S.design["bass_riff"]["way"] == "passing" and len(set(S.design["loop"].split())) > 1 and not S.design.get("stay"):
                self.assertGreater(did.get("passing", 0) + (S.design["loop"].split()[3] == S.design["loop"].split()[0]), 0, S.seed)
        n = Counter(S.inst["bass"] for S in chain())
        self.assertLess(abs(n["bass_guitar"] - n["moog_bass"]), 24)

    def test_the_bass_is_played_by_hand(self):
        for S in chain()[:30]:
            for k, b0, nb in S.sections:
                if k.startswith("verse") and nb >= 8:
                    v = [round(x[3], 3) for b in range(b0, b0 + nb) for x in inside(S, "bass", b, 1)[:1]]
                    self.assertGreater(len(set(v)), len(v) // 2, S.seed)

    def test_tempo_and_form(self):
        t = [round(S.bpm) for S in chain()]
        self.assertTrue(all(86 <= x <= 102 for x in t))
        self.assertTrue(.6 <= sum(91 <= x <= 98 for x in t) / 80 <= .88)
        self.assertTrue(any(x < 91 for x in t) and any(x > 98 for x in t))
        self.assertGreaterEqual(len(set(t)), 13)
        eight = [S for S in chain() if S.sections[0][2] == 8]
        self.assertTrue(6 <= len(eight) <= 32, len(eight))
        self.assertTrue(all(S.sections[1][1] * S.bar_s <= 22.5 for S in eight))

    def test_a_soft_conga(self):
        n = Counter(S.design.get("hand") for S in chain())
        self.assertTrue(8 <= n["conga"] <= 28, n)
        for S in chain():
            if S.design.get("hand") == "conga":
                self.assertLess(max(v for _, p, v in S.drums if p == "perc"), .3)

    def test_variety_in_numbers(self):
        fam = lambda S: GP._kind(S.inst["lead"])
        alike = sum(fam(a) == fam(b) and a.inst["chords"] == b.inst["chords"] and a.design["bass_riff"]["way"] == b.design["bass_riff"]["way"] for a, b in zip(chain(), chain()[1:]))
        self.assertEqual(alike, 0)
        self.assertGreaterEqual(len({S.inst["chords"] for S in chain()}), 8)


class HisChoices(unittest.TestCase):
    def test_what_he_names_or_turns_up_plays(self):
        for s in range(8):
            self.assertIn("flute", {make(s, words="g-funk with a flute", duration=120.0).inst[p] for p in MEL})
            self.assertEqual(make(s, prefs={"inst": {"chords": {"piano": 100}}}, duration=120.0).inst["chords"], "piano")
            self.assertEqual(make(s, prefs={"inst": {"lead": {"synth_lead": 100}}}, duration=120.0).inst["lead"], "synth_lead")
            self.assertEqual(make(s, prefs={"inst": {"counter": {"strings": 100}}}, duration=120.0).inst["counter"], "strings")
            self.assertNotEqual(make(s, prefs={"inst": {"lead": {"gfunk_whistle": 0}}}, duration=120.0).inst["lead"], "gfunk_whistle")
            self.assertEqual(make(s, bpm=80, duration=120.0).bpm, 80)
            S = make(s, prefs={"mute": ["counter"]}, duration=120.0)
            self.assertIsNone(S.design.get("second"))                                  # nobody hears that part: the lead keeps its entrances
            self.assertIn(S.inst["lead"], G.SIGNATURE)

    def test_odd_wishes_dont_break_it(self):
        for kw in (dict(prefs={"feel": {"voice": "off"}}), dict(duration=330.0), dict(duration=95.0), dict(prefs={"rules": {"hooks": 1, "outro": False}}), dict(prefs={"feel": {"density": "lush"}}),
                   dict(prefs={"inst": {"bass": {"808": 100}}}), dict(alt=5), dict(prefs={"feel": {"melody": "busy"}}), dict(words="g-funk with a clavinet and a guitar"), dict(prefs={"rules": {"bridge": False}})):
            for s in range(6):
                S = make(s, **kw)
                self.assertEqual([x for x in faults(S) if x in ("lead", "gliders", "height", "bed")], [], (kw, s))

    def test_a_pc_with_few_sounds(self):
        few = {"epiano", "gfunk_whistle", "strings", "synth_pad", "guitar", "bass_guitar", "piano"}
        for s in range(5):
            S = C.compose("g-funk", None, None, s, "", None, 150.0, few, prefs={}, recent=[], variety=48)
            self.assertTrue({v for p, v in S.inst.items() if S.notes.get(p)} <= few)

    def test_a_new_take_is_the_same_band(self):
        for s in range(5):
            a, b = make(s), make(s, alt=9)
            self.assertEqual((a.inst["lead"], a.inst["chords"], a.bpm, a.design["loop"], a.design.get("colour")), (b.inst["lead"], b.inst["chords"], b.bpm, b.design["loop"], b.design.get("colour")))


class TheTeamAndOlderBeats(unittest.TestCase):
    def test_the_new_sounds_belong(self):
        for S in chain():
            self.assertGreater(T.measure(S)["faithful"], .8, S.seed)

    def test_the_bass_marks_know_the_way(self):
        for S in chain():
            if S.design["bass_riff"]["way"] in ("eighths", "long"):
                self.assertGreater(T.judge(S)["marks"]["bass"], .55, S.seed)

    def test_the_report_says_it(self):
        S = next(S for S in chain() if S.design.get("second"))
        self.assertIn("two leads take turns", GP.say(S))
        self.assertIn("86-102 BPM", G.knows(T.KNOWS["g-funk"])[0])

    def test_older_beats_know_nothing_of_it(self):
        for s in range(6):
            S = make(s, variety=47)
            self.assertFalse({"second", "lead_role", "stay", "colour", "clav"} & {k for k, v in S.design.items() if v})
            self.assertNotIn("way", S.design["bass_riff"])
            self.assertIn(S.inst["lead"], G.LEADS)
            self.assertTrue(91 <= S.bpm <= 98)

    def test_both_jobs_of_the_counter_are_heard(self):
        import numpy as np
        sr, n = 8000, 8000 * 8
        S = types.SimpleNamespace(replay={"variety": 48}, notes={"lead": [(0, 72, 1, .5)], "counter": [(2, 60, 1, .5), (5, 60, 1, .5)]}, design={"second": {"who": "organ", "at": [[2, 3.5]]}, "voices": {"on": True}})
        tone = lambda a: (a * np.sin(2 * np.pi * 300 * np.arange(n) / sr))[:, None].repeat(2, 1).astype(np.float32)
        mel = {"lead": tone(.2), "counter": tone(.1)}
        GP.behind(S, mel, sr, {})
        level = lambda a, b: float(np.sqrt((mel["counter"][int(a * sr):int(b * sr)] ** 2).mean()))
        self.assertGreater(level(2.1, 2.9), 1.5 * level(5.2, 5.9))                      # the second lead stands in front, the voices behind
        self.assertGreater(level(5.2, 5.9), 0)
        self.assertLess(level(0, .9), 1e-4)


class SecondLead(unittest.TestCase):
    """A second lead is a lead: it isn't pressed down like a background line, and the report doesn't call the studio's own pick the user's."""
    def beat(self, variety=48, second=True, prefs=None):
        import types
        return types.SimpleNamespace(gf=True, genre="g-funk", replay={"variety": variety}, design={"second": {"who": "talkbox"} if second else None}, dna={}, prefs=prefs or {},
                                     inst={"lead": "square_lead", "counter": "talkbox"}, choir_is="")

    def test_how_far_it_may_stand_out(self):
        import in_place as P
        self.assertEqual(P.less({"counter": 2.0}, P.limits(self.beat())), {})
        self.assertIn("counter", P.less({"counter": 2.0}, P.limits(self.beat(47))))
        self.assertIn("counter", P.less({"counter": 2.0}, P.limits(self.beat(second=False))))
        self.assertIn("counter", P.less({"counter": 4.0}, P.limits(self.beat())))

    def test_whose_choice_it_was(self):
        import composer as C
        self.assertEqual(C.outside_instruments(self.beat()), [])
        self.assertEqual(C.outside_instruments(self.beat(prefs={"inst": {"lead": {"square_lead": 2}}})), ["square_lead"])


class MixerPage(unittest.TestCase):
    """The Mixer's page of the genre shows who really plays, and a bass set there is obeyed."""
    def beats(self, genre, n, prefs=None):
        import composer as C
        import instruments as I
        av, rec, out = set(I.SPECS) | set(I.SYNTHS), [], []
        for s in range(n):
            S = C.compose(genre, None, None, s * 37 + 11, "", None, 180.0, av, prefs=prefs or {}, recent=rec[:6])
            rec.insert(0, {"inst": dict(S.inst), "genre": genre})
            out.append(dict(S.inst))
        return out

    def test_everybody_who_plays_is_on_it(self):
        import gfunk as G
        for b in self.beats("g-funk", 45):
            for role, names in G.PLAYERS.items():
                self.assertIn(b.get(role) or names[0], names, role)

    def test_a_bass_is_obeyed(self):
        n = lambda g, x, w=None: sum(b["bass"] == x for b in self.beats(g, 24, {"inst": {"bass": {x: w}}} if w is not None else None))
        self.assertEqual(n("g-funk", "moog_bass", 0), 0)
        self.assertEqual(n("g-funk", "moog_bass", 100), 24)
        for g, x in (("g-funk", "bass_guitar"), ("hip hop", "bass_guitar"), ("trap", "moog_bass")):
            self.assertLessEqual(n(g, x, .35), n(g, x), (g, x))


if __name__ == "__main__":
    unittest.main()
