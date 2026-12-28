"""Version 49: plain pop is six clearly different kinds of beat (rnbpop.KINDS), each with its own tempo, drums, bass and sounds, a rise into the hook,
and a check that knows them and catches what isn't pop."""
import copy
import json
import unittest
from collections import Counter

import _setup  # noqa: F401
import composer as C
import critic as CR
import instrument_book as IB
import instruments as I
import maker_drums as MD
import rnbpop as RP
import team_room as T
import timekeeper as TK
import tuning

AV = set(I.SPECS) | set(I.SYNTHS)
MEL = ("chords", "lead", "counter", "arp", "double", "pad")
_CHAIN = []


def make(seed, words="", prefs=None, recent=(), **kw):
    return C.compose("pop", kw.pop("bpm", None), kw.pop("key", None), seed, words, None, kw.pop("duration", 180.0), kw.pop("av", AV), prefs=prefs or {}, recent=list(recent), variety=kw.pop("variety", 49), **kw)


def entry(S):
    return {"genre": "pop", "shape": S.form, "bpm": round(S.bpm), "key": S.key, "prog": S.prog, "inst": {k: v for k, v in S.inst.items() if k != "bass" and S.notes.get(k)}, "bass": S.inst["bass"],
            "design": json.loads(json.dumps({k: S.design.get(k) for k in C.REMEMBERED}, default=str))}


def chain():
    """Sixty beats, each knowing the six before it."""
    rec = []
    for i in range(0 if _CHAIN else 60):
        S = make(700 + i * 7919, recent=rec[:6])
        _CHAIN.append(S)
        rec.insert(0, entry(S))
    return _CHAIN


def kind(S):
    return S.design["pop"]["kind"]


def secs(S, what):
    return [(b, n) for k, b, n in S.sections if k.startswith(what)]


def hits(S, part, b, n=1):
    """The 16ths a drum plays in bars b..b+n."""
    T_ = S.bar_s
    return [round((t - b * T_) / T_ * 16) for t, p, _ in S.drums if p == part and b * T_ - .04 <= t < (b + n) * T_ - .04]


def faults(S):
    return [k for ok, k, _ in RP.check(S) if not ok]


class SixKinds(unittest.TestCase):
    def test_the_shares(self):
        n = Counter(kind(S) for S in chain())
        self.assertEqual(set(n), set(RP.KINDS))
        self.assertTrue(all(4 <= x <= 18 for x in n.values()), n)
        many = Counter(RP.kind(s, ()) for s in range(4000))
        for k, K in RP.KINDS.items():
            self.assertAlmostEqual(many[k] / 4000, K["weight"] / 100, delta=.03)
        self.assertFalse([1 for a, b in zip(chain(), chain()[1:]) if kind(a) == kind(b)])

    def test_the_tempos(self):
        t = [S.bpm for S in chain()]
        for S in chain():
            lo, hi = RP.KINDS[kind(S)]["bpm"]
            self.assertTrue(lo <= S.bpm <= hi, (kind(S), S.bpm))
        self.assertGreaterEqual(len(set(t)), 25)
        self.assertTrue(min(t) <= 84 and max(t) >= 120)
        self.assertTrue(.45 <= sum(95 <= x <= 119 for x in t) / 60 <= .85)              # where most hits are

    def test_the_sounds_and_lines_are_spread(self):
        for p, least, most in (("lead", 9, .3), ("bass", 5, .5), ("chords", 7, .35)):
            n = Counter(S.inst[p] for S in chain())
            self.assertGreaterEqual(len(n), least, (p, n))
            self.assertLessEqual(max(n.values()) / 60, most, (p, n))
        kicks = Counter(tuple(S.design["groove"]["kick"]) for S in chain())
        self.assertGreaterEqual(len(kicks), 12)
        self.assertLessEqual(max(kicks.values()) / 60, .4, kicks)
        self.assertGreaterEqual(len({tuple(S.design["groove"]["hats"]) for S in chain()}), 5)
        self.assertGreaterEqual(len({S.design["loop"] for S in chain()}), 10)
        alike = [1 for a, b in zip(chain(), chain()[1:]) if sum(a.inst[p] == b.inst[p] for p in ("chords", "lead", "bass")) == 3]
        self.assertFalse(alike)

    def test_every_sound_is_one_the_studio_has_and_fits_its_part(self):
        import keys as KY
        for k, K in RP.KINDS.items():
            for p in MEL + ("bass",):
                for x in K[p]:
                    self.assertTrue(x in AV or x == "808", x)
                    self.assertNotIn(x, C.NOT_AUTO, x)
                    self.assertNotIn(x, RP.FOREIGN)
                    self.assertTrue(p == "bass" or not KY.unfit(p, x, "pop", ""), (k, p, x))
            self.assertIn("pop " + k, MD.FOR)
            self.assertIn("pop " + k, TK.FOR)
            self.assertIn("pop " + k, RP.FIGURES)

    def test_no_kind_can_look_like_g_funk(self):
        for S in chain():
            self.assertFalse({S.inst[p] for p in MEL + ("bass",)} & set(RP.FOREIGN))
            self.assertFalse(S.inst["chords"] == "guitar" and S.inst["lead"] in ("synth_lead", "square_lead"))


class TheDrums(unittest.TestCase):
    def test_backbeat_and_kick(self):
        for S in chain():
            leads = {b - 1 for b, _ in secs(S, "hook")}
            bars = [i for b, n in secs(S, "hook") + secs(S, "verse") for i in range(b, b + n) if i not in leads]
            good = [i for i in bars if all(x in hits(S, "snare", i) + hits(S, "clap", i) for x in (4, 12))]
            self.assertGreaterEqual(len(good) / len(bars), .85, S.seed)                 # (the rest: a stop at the end of a phrase)
            k = sorted(t for t, p, _ in S.drums if p == "kick")
            self.assertLess(sum(b - a < .15 for a, b in zip(k, k[1:])), .02 * len(k) + 1, S.seed)
            G = S.design["groove"]
            self.assertTrue({0, 16} <= set(G["kick"]) and set(G["kick_verse"]) <= set(G["kick"]), G)

    def test_the_kick_of_a_kind(self):
        for S in chain():
            line = set(S.design["groove"]["kick"])
            if kind(S) == "disco":
                self.assertEqual(line, set(range(0, 32, 4)))
            if kind(S) in ("band", "piano"):
                self.assertTrue(len(line) <= 6 and 4 not in line)
            if kind(S) == "tropical":
                self.assertTrue({0, 6, 16, 22} <= line and 8 not in line)

    def test_hats_dont_tick(self):
        for S in chain():
            self.assertTrue(all(x % 6 == 0 for x in S.design["groove"]["hats"]))
            H = [t for t, p, _ in S.drums if p in ("hat", "ohat")]
            self.assertLess(sum(round(t % S.bar_s / S.bar_s * 16) % 2 for t in H), .1 * len(H) + 2, S.seed)

    def test_one_sound_in_the_verse_two_in_the_hook(self):
        for S in chain():
            a, b = secs(S, "verse")[0][0] + 1, secs(S, "hook")[0][0] + 1
            on = lambda i: {p for p in ("snare", "clap") if 4 in hits(S, p, i)}
            self.assertEqual((len(on(a)), len(on(b))), (1, 2), (S.seed, kind(S)))


class TheWayUp(unittest.TestCase):
    def test_the_hook_is_wider_not_louder(self):
        for S in chain():
            h, v = RP._sizes(S)
            self.assertGreaterEqual(h, v + .4, S.seed)
            loud = lambda what: sorted(x[2] for x in S.drums if x[1] == "kick" and any(b * S.bar_s <= x[0] < (b + n) * S.bar_s for b, n in secs(S, what)))
            a, b = loud("hook"), loud("verse")
            self.assertLess(a[len(a) // 2] / b[len(b) // 2], 1.35, S.seed)

    def test_climb_and_down(self):
        n = Counter()
        for S in chain():
            how = S.design["pop"]["build"]
            n[how] += 1
            if not S.design["pop"].get("rises"):
                continue
            for i, (name, b, nb) in enumerate(S.sections[:-1]):
                if name.startswith("verse") and S.sections[i + 1][0].startswith("hook") and nb >= 8:
                    z = b + nb - 4
                    if how == "climb":
                        got = hits(S, "kick", z + 1)
                        self.assertTrue(all(any(abs(q - x) <= 1 for x in got) for q in (0, 4, 8, 12)), (S.seed, got))
                    if how == "down":
                        self.assertFalse(hits(S, "kick", z, 2) + hits(S, "hat", z, 2), S.seed)
                        self.assertTrue(hits(S, "snare", z) + hits(S, "clap", z), S.seed)
        self.assertTrue(min(n[x] for x in ("climb", "down", "none")) >= 6, n)

    def test_whole_phrases_and_a_last_hook(self):
        for S in chain():
            h = [n for _, n in secs(S, "hook")]
            self.assertTrue(h[0] in (8, 16) and len(set(h[:-1])) == 1 and h[-1] in (h[0], h[0] + 8) and 2 <= len(h) <= 3, S.sections)   # (the last one may go on for eight bars)
            self.assertTrue(all(n in (8, 12, 16) for _, n in secs(S, "verse")), S.sections)
            self.assertFalse([1 for b, _ in secs(S, "verse") if b > secs(S, "hook")[-1][0]], S.sections)
            self.assertTrue(24 <= secs(S, "hook")[0][0] * S.bar_s <= 62, S.sections)
            self.assertLess(secs(S, "verse")[0][0] * S.bar_s, 12)
            self.assertLess(abs(S.duration - 180), 32, S.sections)

    def test_two_or_three_hooks_as_drawn(self):
        for s in range(8):
            for n in (2, 3):
                for d in (180.0, 210.0):
                    S = make(s, hooks_pick=n, duration=d)
                    self.assertTrue(len(secs(S, "hook")) == 2 if n == 2 else len(secs(S, "hook")) in (2, 3), S.sections)
                    self.assertLess(abs(S.duration - d), .2 * d, S.sections)

    def test_the_hook_is_the_same_every_time(self):
        for S in chain():
            hs = secs(S, "hook")
            for p, ns in S.notes.items():
                at = [sorted((round(x[0] - b * S.bar_s, 2), x[1]) for x in ns if b * S.bar_s - .04 <= x[0] < (b + hs[0][1]) * S.bar_s - .04) for b, _ in hs]
                self.assertTrue(all(x == at[0] for x in at), (S.seed, p))


class ChosenKind(unittest.TestCase):
    """Mixer > pop > Kind of pop."""

    def test_how_often_each_kind_comes(self):
        """Version 50: the kinds most pop songs are come most, the slow and the acoustic one less; none is gone, and what is asked for comes."""
        self.assertEqual(set(RP.OFTEN), set(RP.KINDS))
        self.assertEqual(sum(RP.OFTEN.values()), 100)
        now, old = (Counter(RP.kind(s, (), version=v) for s in range(3000)) for v in (50, 49))
        for k in ("piano", "acoustic"):
            self.assertTrue(180 < now[k] < .7 * old[k], (k, now, old))
        self.assertGreater(now["electro"] + now["disco"], 1350)
        self.assertEqual(RP.kind(1, [], None, "a sad pop beat", version=50), "piano")

    def test_the_mixer_and_the_beats_know_the_same_kinds(self):
        self.assertEqual(set(C.FEEL_OPTS["pop_kind"]), set(RP.KINDS))

    def test_the_choice_wins_and_a_word_in_one_request_goes_first(self):
        for k in RP.KINDS:
            for s in range(4):
                self.assertEqual(RP.kind(s, [], None, "", (), k), k)
                self.assertEqual(RP.kind(s, [{"design": {"pop": {"kind": k}}}], 150, "", (), k), k)     # again, and at a tempo of another kind
        self.assertEqual(RP.kind(1, [], None, "a sad pop beat", (), "disco"), "piano")
        self.assertIn(RP.kind(1, [], None, "", (), "nonsense"), RP.KINDS)


class Playable(unittest.TestCase):
    def test_every_note_is_on_its_instrument(self):
        for S in chain():
            for p in MEL + ("bass",):
                e = IB.entry(S.inst.get(p))
                for x in S.notes.get(p) or []:
                    if e and S.inst[p] != "808":                                      # (its slides leave the book's low notes, as in every genre)
                        self.assertTrue(e["lo"] <= x[1] <= e["hi"], (S.seed, p, S.inst[p], x[1]))
                    self.assertGreater(x[2], 0)

    def test_the_tune_leaves_room_and_can_be_sung(self):
        for S in chain():
            for b, n in secs(S, "hook"):
                t = sorted({round(x[0], 3) for x in S.notes["lead"] if b * S.bar_s - .02 <= x[0] < (b + n) * S.bar_s - .02})
                quick = [y - x < .14 for x, y in zip(t, t[1:])]
                self.assertFalse(any(p and q for p, q in zip(quick, quick[1:])), S.seed)

    def test_a_slow_song_rings_until_the_hook(self):
        grow = [S for S in chain() if S.design["pop"].get("grow")]
        self.assertTrue(grow)
        for S in grow:
            many = lambda what: sum(len({round(x[0], 1) for x in S.notes["chords"] if b * S.bar_s - .05 <= x[0] < (b + n) * S.bar_s - .05}) for b, n in secs(S, what)) / sum(n for _, n in secs(S, what))
            self.assertGreater(many("hook"), 1.8 * many("verse"), S.seed)

    def test_the_figures_have_one_string(self):
        for k in RP.KINDS:
            for f in RP.FIGURES["pop " + k]:
                self.assertTrue(all(a[0] + a[2] <= b[0] + .01 for a, b in zip(f, f[1:])), (k, f))


class TheCheck(unittest.TestCase):
    def wrong(self, k=None, **ch):
        S = copy.deepcopy(next(S for S in chain() if kind(S) == (k or kind(S))))
        for a, b in ch.items():
            setattr(S, a, b(S) if callable(b) else b)
        return faults(S)

    def test_every_beat_passes(self):
        for S in chain():
            self.assertEqual([w for ok, _, w in RP.check(S) if not ok], [], S.seed)
            self.assertEqual([w for ok, w in S.checks if not ok], [], S.seed)
            J = T.judge(S)
            self.assertEqual((J["broken"], J["faults"]), ([], []), S.seed)

    def test_what_is_wrong_is_caught(self):
        T8 = lambda S: S.bar_s / 16
        self.assertIn("tempo", self.wrong("disco", bpm=93.0))
        self.assertIn("backbeat", self.wrong(drums=lambda S: [x for x in S.drums if x[1] not in ("snare", "clap") or round(x[0] / T8(S)) % 16 != 12]))
        self.assertIn("kicks", self.wrong(drums=lambda S: S.drums + [(t + T8(S), p, v) for t, p, v in S.drums if p == "kick"]))
        self.assertIn("kicks", self.wrong(drums=lambda S: [x for x in S.drums if x[1] != "kick" or round(x[0] / T8(S)) % 16]))
        self.assertIn("hats", self.wrong(drums=lambda S: S.drums + [(b * S.bar_s + i * T8(S), "hat", .4) for b in range(S.n_bars) for i in range(1, 16, 2)]))
        self.assertIn("lift", self.wrong(notes=lambda S: dict({p: [] for p in S.notes}, bass=S.notes["bass"], chords=S.notes["chords"])))
        self.assertIn("sounds", self.wrong(inst=lambda S: dict(S.inst, counter="wurli", chords="wurli")))
        self.assertIn("sounds", self.wrong(inst=lambda S: dict(S.inst, chords="guitar", lead="synth_lead")))
        self.assertIn("bright", self.wrong(design=lambda S: dict(S.design, tone=dict(S.design["tone"], chords="dark"))))
        self.assertIn("hook", self.wrong(sections=lambda S: [(k, b, 12 if k.startswith("hook") else n) for k, b, n in S.sections]))
        self.assertIn("voice", self.wrong(notes=lambda S: dict(S.notes, lead=[(b * S.bar_s, 72, S.bar_s, .5) for b in range(S.n_bars)])))
        self.assertIn("bass", self.wrong("piano", inst=lambda S: dict(S.inst, bass="bass_guitar"), notes=lambda S: dict(S.notes, bass=[(b * S.bar_s + i * T8(S), 40, .1, .8) for b in range(S.n_bars) for i in range(12)])))

    def test_the_team_says_it(self):
        S = copy.deepcopy(chain()[0])
        J = T.judge(S)
        T.say(S, J, 3, [J["total"]])
        said = " ".join(w for _, w in S.checks)
        self.assertIn("Pop check: passed", said)
        self.assertIn("how this pop is played", said)
        self.assertNotIn("g-funk", said.lower())

    def test_a_fault_costs_the_draft(self):
        S = copy.deepcopy(chain()[1])
        good = T.judge(S)["total"]
        S.inst = dict(S.inst, chords="guitar", lead="synth_lead")
        J = T.judge(S)
        self.assertIn("sounds", J["faults"])
        self.assertLess(J["total"], good - .5)

    def test_a_slow_song_is_in_range_for_the_critic(self):
        self.assertEqual(CR._dna_ref({"dna": {"genre": "pop", "bpm": [70, 128]}})[1]["bpm"], (70, 128))
        self.assertEqual(CR._dna_ref({"dna": {"genre": "pop"}})[1]["bpm"], (96, 124))


class HisChoices(unittest.TestCase):
    def test_sounds(self):
        for s in range(8):
            self.assertIn("wurli", {make(s, "pop with a wurlitzer", duration=120.0).inst[p] for p in MEL})
            for p, x in (("lead", "alto_sax"), ("chords", "organ"), ("bass", "808"), ("counter", "strings"), ("lead", "synth_lead")):
                S = make(s, prefs={"inst": {p: {x: 100}}}, duration=120.0)
                self.assertEqual(S.inst[p], x)
                self.assertNotIn("sounds", faults(S))
            for p, x in (("chords", "guitar"), ("bass", "bass_guitar"), ("lead", "piano"), ("pad", "synth_pad")):
                self.assertNotEqual(make(s, prefs={"inst": {p: {x: 0}}}, duration=120.0).inst[p], x)

    def test_a_tempo_decides_the_kind(self):
        for s in range(10):
            for t, ks in ((74, {"piano"}), (93, {"acoustic"}), (127, {"electro"}), (140, {"electro"}), (60, {"piano"})):
                S = make(s, bpm=t, duration=120.0)
                self.assertEqual(S.bpm, t)
                self.assertTrue(kind(S) in ks, (t, kind(S)))
                self.assertNotIn("tempo", faults(S))

    def test_words_decide_the_kind(self):
        for s in range(5):
            for w, k in (("a sad pop ballad", "piano"), ("disco pop", "disco"), ("tropical summer pop", "tropical"), ("acoustic pop", "acoustic")):
                self.assertEqual(kind(make(s, w, duration=120.0)), k)

    def test_form_and_feel(self):
        for s in range(6):
            S = make(s, prefs={"rules": {"hooks": 1, "outro": False}})
            self.assertEqual((len(secs(S, "hook")), len(secs(S, "outro"))), (1, 0))
            S = make(s, prefs={"rules": {"verse_bars": 20}})
            self.assertNotIn("hook", faults(S))
            S = make(s, prefs={"feel": {"drums": "strict"}})
            self.assertEqual(S.design["groove"]["kick"], S.design["groove"]["kick_verse"])
            self.assertFalse(S.design["pop"].get("rises"))
            S = make(s, prefs={"feel": {"tone": "dark"}})
            self.assertTrue(all(v == "dark" for v in S.design["tone"].values()))
            self.assertNotIn("bright", faults(S))

    def test_odd_wishes_dont_break_it(self):
        for kw in (dict(duration=330.0), dict(duration=95.0), dict(duration=60.0), dict(prefs={"feel": {"voice": "off"}}), dict(prefs={"feel": {"density": "lush"}}), dict(prefs={"feel": {"drums": "wild"}}), dict(prefs={"feel": {"hat_rolls": "on"}}),
                   dict(prefs={"mute": ["kick", "lead"]}), dict(prefs={"feel": {"melody": "busy"}}), dict(alt=5), dict(key="F#m"), dict(hooks_pick=2), dict(prefs={"rules": {"bridge": False}})):
            for s in range(5):
                S = make(s, **kw)
                self.assertIn(kind(S), RP.KINDS)
                self.assertEqual([x for x in faults(S) if x not in ("lift", "hook")], [], (kw, s))

    def test_a_pc_with_few_sounds(self):
        few = {"piano", "strings", "synth_pad", "guitar", "bass_guitar", "pluck"}
        for s in range(12):
            S = make(s, av=few)
            self.assertTrue({v for p, v in S.inst.items() if S.notes.get(p)} <= few | {"808"}, S.inst)

    def test_a_new_take_is_the_same_song(self):
        for s in range(8):
            a, b = make(s), make(s, alt=9)
            self.assertEqual((kind(a), a.bpm, a.key, a.inst["lead"], a.inst["chords"]), (kind(b), b.bpm, b.key, b.inst["lead"], b.inst["chords"]))

    def test_the_same_seed_is_the_same_beat(self):
        a, b = make(77), make(77)
        self.assertEqual((a.notes, a.drums, a.sections, a.inst), (b.notes, b.drums, b.sections, b.inst))


class NobodyElse(unittest.TestCase):
    """Older pop, the styles of pop and a beat like a song know nothing of it."""
    def test_older_pop(self):
        for s in range(5):
            S = make(s, variety=48)
            self.assertIsNone(S.design.get("pop"))
            self.assertEqual(RP.check(S), [])
            self.assertNotIn("faults", T.judge(S))

    def test_the_styles_are_the_same_as_before(self):
        for st in ("synth-pop", "dance pop", "house", "tech house", "afro house"):   # (deep house got chords of its own: test_genres_49.py)
            a, b = make(9, style=st), make(9, style=st, variety=48)
            self.assertIsNone(a.design.get("pop"))
            self.assertEqual((a.notes, a.drums, a.inst, a.bpm, a.sections), (b.notes, b.drums, b.inst, b.bpm, b.sections), st)

    def test_a_beat_like_a_song(self):
        f = {"like": {"aim": {"bass": .6, "width": .2, "punch_db": 9}}}
        a, b = make(9, follow=f), make(9, follow=f, variety=48)
        self.assertIsNone(a.design.get("pop"))
        self.assertEqual((a.notes, a.drums, a.inst), (b.notes, b.drums, b.inst))

    def test_the_shared_dice_are_left_alone(self):
        import random
        random.seed(5)
        want = random.random()
        random.seed(5)
        make(3)
        self.assertEqual(random.random(), want)

    def test_the_version(self):
        self.assertGreaterEqual(tuning.latest(), RP.SINCE)


class MixerPage(unittest.TestCase):
    """The Mixer's page of pop shows who really plays."""
    @classmethod
    def setUpClass(cls):
        cls.S = _setup.studio()

    def test_everybody_who_plays_is_on_it(self):
        D = self.S.mixer_defaults("pop")
        for S in chain():
            for p in MEL + ("bass",):
                self.assertIn(S.inst[p], D["inst"][p], p)
                self.assertTrue(p == "bass" or S.inst[p] in D["own"], S.inst[p])
            self.assertTrue(D["rules"]["bpm"][0] <= S.bpm <= D["rules"]["bpm"][1])
        self.assertEqual({p: D["inst"][p] for p in RP.PLAYERS}, {p: list(x) for p, x in RP.PLAYERS.items()})
        real = {p: Counter(S.inst[p] for S in chain()) for p in ("lead", "chords", "bass")}
        for p, n in real.items():                                                     # nobody on the page who never comes
            self.assertGreaterEqual(len(n), .6 * len(D["inst"][p]), p)

    def test_the_pages_of_its_styles_stay(self):
        D = self.S.mixer_defaults("synth-pop")
        self.assertNotIn("steel_drum", D["own"])
        self.assertNotEqual(D["inst"]["counter"], list(RP.PLAYERS["counter"]))


if __name__ == "__main__":
    unittest.main()
