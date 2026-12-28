"""Version 49: ways of their own for drift phonk, detroit, trap, hip hop, r&b, neo soul, deep house and uk drill (genre_ways.py).
How often they come, no clash, what somebody set wins, and the judges read them as they were meant - and still find real faults."""
import copy
import os
import sys
import types
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import composer as C
import genre_ways as G
import team_room as TR
import trackcheck as TC

AV = set(C.INS.SPECS) | set(C.INS.SYNTHS) | {"cowbell808", "gfunk_whistle", "dist_lead", "reese", "moog_bass"}
AT = {v: k for k, v in G.WHO.items()}
_made = {}


def beat(name, i, variety=49, **kw):
    k = (name, i, variety, repr(sorted(kw.items())))
    if k not in _made:
        g, s = AT[name] if name in AT else name
        _made[k] = C.compose(g, seed=i * 104729, style=s, variety=variety, available=AV, **{"prefs": {}, "recent": [], **kw})
    return copy.deepcopy(_made[k])


def some(name, n=40, **kw):
    return [beat(name, i, **kw) for i in range(1, n + 1)]


def share(name, what, n=4000):
    return sum(G.draw(str(i), name, *what) for i in range(n)) / n


def bad(S):
    return [t for ok, t in S.checks if not ok]


class Genres49(unittest.TestCase):
    def test_only_these_genres_and_only_from_49(self):
        assert G.who(49, "phonk", "drift phonk") and not G.who(48, "phonk", "drift phonk")
        assert not G.who(49, "phonk", "") and not G.who(49, "pop", "") and not G.who(49, "drill", "")
        assert not G.who(49, "trap", "", plan={"x": 1}) and not G.who(49, "trap", "", follow={"like": 1})

    def test_the_shares(self):
        for name, what, want in (("drift phonk", ("bell", G.COWBELL), .92), ("drift phonk", ("bare", G.BARE), .4), ("detroit", ("form", G.NO_HOOK), .25), ("trap", ("form", G.HOOK_FIRST), .4),
                                 ("hip hop", ("form", G.HOOK_FIRST), .4), ("neo soul", ("outside", .35), .35), ("r&b", ("outside", .3), .3), ("deep house", ("shape", G.SHAPE), .5), ("uk drill", ("tense", G.TENSE), .15)):
            assert abs(share(name, what) - want) < .03, name

    def test_every_draft_of_a_beat_draws_the_same(self):
        old = [{"seed": 5, "design": {"loop": "i iv"}}, {"seed": 6}]
        assert len({G.key_of(s, old) for s in range(16)}) == 1 and G.key_of(1, []) != G.key_of(2, [])
        for name in ("detroit", "trap"):
            assert len({S.form in G.SHAPES for S in (beat(name, i, recent=old) for i in range(1, 7))}) == 1

    # ---- drift phonk

    def test_the_cowbell_carries_drift_phonk(self):
        B = some("drift phonk")
        R = [S for S in B if S.design.get("riff")]
        assert len(R) >= 32 and all(S.inst["lead"] == "cowbell808" and G.carried(S) >= .9 for S in R)
        assert all(not bad(S) for S in B)

    def test_parts_without_chords_are_cowbell_bass_and_drums(self):
        B = [S for S in some("drift phonk") if S.design.get("bare")]
        assert 8 <= len(B) <= 26
        for S in B:
            T = S.bar_s
            for b, n in S.form_plan["bare"]:
                t0, t1 = b * T, (b + n) * T
                assert not any(t0 - .03 <= x[0] < t1 - .06 for p in G.MEL if p != "lead" for x in S.notes.get(p) or [])
                assert all(any(t0 - .03 <= x[0] < t1 for x in S.notes[p]) for p in ("lead", "bass")) and any(d[1] == "kick" and t0 <= d[0] < t1 for d in S.drums)
            assert any(S.notes.get(p) for p in G.MEL if p != "lead")              # the rest of the song has its chords
            S.notes["pad"] = (S.notes.get("pad") or []) + [(S.form_plan["bare"][0][0] * T + .5, 60, 1.0, .5)]
            assert any(not ok for ok, _ in G.checks(S))                           # a chord left in there is a fault

    def test_a_cowbell_that_goes_missing_is_a_fault(self):
        S = next(S for S in some("drift phonk") if S.design.get("riff"))
        S.notes["lead"] = []
        assert any(not ok and "cowbell" in t for ok, t in C.dna_review(S))

    def test_classic_phonk_stays_its_own_thing(self):
        assert not any(beat(("phonk", ""), i).design.get("riff") for i in range(1, 9))

    def test_what_somebody_set_wins_over_the_cowbell(self):
        assert all(beat("drift phonk", i, words="with flute").inst["lead"] == "flute" for i in range(1, 6))
        assert all(not beat("drift phonk", i, prefs={"feel": {"voice": "more"}}).design.get("riff") for i in range(1, 6))
        assert all(beat("drift phonk", i, words="piano melody").inst["chords"] == "piano" and not beat("drift phonk", i, words="piano melody").design.get("bare") for i in range(1, 9))

    # ---- the forms

    def test_detroit_without_a_hook(self):
        B = some("detroit", 60)
        N = [S for S in B if S.form == "no hook"]
        assert 6 <= len(N) <= 27
        for S in N:
            v = [nb // round(S.bpm / S.felt) for k, _, nb in S.sections if k.startswith("verse")]
            assert not any(k.startswith("hook") for k, _, _ in S.sections) and len(v) >= 2 and min(v) >= 16 and S.sections[0][2] * S.bar_s <= 16
            assert 195 <= S.duration <= 225 and not bad(S) and "HOOK" in G.knows(S)

    def test_detroit_keeps_its_hooks_when_asked(self):
        for kw in ({"words": "dark piano, big hook"}, {"prefs": {"rules": {"hooks": 2}}}, {"verse_bars": 16}):
            assert all(any(k.startswith("hook") for k, _, _ in beat("detroit", i, **kw).sections) for i in range(1, 11)), kw

    def test_the_hook_first(self):
        for name in ["trap", "hip hop"]:
            with self.subTest(name):
                B = some(name)
                F = [S for S in B if S.form == "hook first"]
                assert 8 <= len(F) <= 25
                for S in F:
                    h = [b * S.bar_s for k, b, _ in S.sections if k.startswith("hook")]
                    assert [k for k, _, _ in S.sections][:2] == ["intro", "hook1"] and h[0] < 30 and len(h) >= 2 and all(b - a >= 40 for a, b in zip(h, h[1:]))
                    assert not bad(S) and 195 <= S.duration <= 225
                assert all(S.hook1 >= 30 for S in B if S.form != "hook first")

    def test_asked_for_the_hook_first(self):
        for name in ["trap", "hip hop"]:
            with self.subTest(name):
                for kw in ({"words": "start with the hook, dark"}, {"verse_bars": 0}):
                    assert all(beat(name, i, **kw).hook1 < 30 for i in range(1, 7)), kw
                for kw in ({"verse_bars": 16}, {"prefs": {"rules": {"hooks": 2}}}, {"words": "slow with a long intro"}):
                    assert all(beat(name, i, **kw).form != "hook first" for i in range(1, 11)), kw

    def test_the_checks_know_the_forms(self):
        S = next(S for S in some("trap") if S.form == "hook first")
        r = {"form_plan": S.form_plan}
        assert G.hooks_ok(r, 10, 80) and not G.hooks_ok(r, 45, 100) and not G.hooks_ok(r, 10, 30) and not G.hooks_ok({}, 10, 80)
        S.sections = [("intro", 0, 24)] + [(k, b + 20, n) for k, b, n in S.sections[1:]]
        assert any(not ok for ok, _ in G.review(S))                               # a long intro is not a song that starts with its hook
        N = next(S for S in some("detroit", 60) if S.form == "no hook")
        N.sections = [(k, b, 4 if k == "verse2" else n) for k, b, n in N.sections]
        assert any(not ok for ok, _ in G.review(N))

    def test_the_check_sheet_and_the_critic_say_so(self):
        import critic as CR
        sheet = dict(name="x", bpm=70, steadiness=.5, fade_db=9, duration=210, intro_sec=13, hook_lift_db=3.0, composed=True, drums_stem=True, mix={}, bass_share=.5, width=.4, kick_pattern="")
        F, N = next(S for S in some("trap") if S.form == "hook first"), next(S for S in some("detroit", 60) if S.form == "no hook")
        r = dict(sheet, hooks=(13, 95), form_plan=F.form_plan)
        said = lambda r, name: next(x for x in CR._panel({"problems": [], "works": [], "mix": {}, "aspects": {}, "mode": "beat"}, r, "beat", name) if x[0].startswith("Rapper"))
        self.assertIn("the hook opens the song", str(said(r, "Trap_140BPM_Am.mp3")))
        self.assertIn("no hook to wait for", str(said(dict(sheet, hooks=None, hook_lift_db=None, form_plan=N.form_plan), "Detroit_190BPM_Am.mp3")))

    def test_the_lift_leaves_out_what_is_bare(self):
        import numpy as np
        plan = {"kind": "song", "bar_s": 2.0, "drops": [[8, 8]], "verses": [[0, 8]], "bare": [[8, 4]]}
        m = np.ones((44100 * 32, 2)) * .1
        m[44100 * 16:44100 * 24] *= .3                                        # the hook's first half: no chords
        m[44100 * 24:] *= 1.2589                                              # its second half: 2 dB over the verse
        with mock.patch.object(TC, "_decode_stereo", lambda *a, **k: m):
            self.assertAlmostEqual(TC.follow_plan({"hook_lift_db": -5.0}, plan, "x")["hook_lift_db"], 2.0, places=1)
            self.assertAlmostEqual(TC.follow_plan({"hook_lift_db": 9.0}, dict(plan, bare=[], kind="hook first"), "x")["hook_lift_db"], -4.2, places=0)
            self.assertEqual(TC.follow_plan({"hook_lift_db": 9.0}, {"kind": "song"}, "x")["hook_lift_db"], 9.0)

    def test_the_team_is_fair_to_the_forms(self):
        import statistics as st
        for name, has in (("trap", lambda S: S.form == "hook first"), ("detroit", lambda S: S.form == "no hook"), ("drift phonk", lambda S: bool(S.design.get("bare")))):
            B = some(name, 60 if name == "detroit" else 40)
            a, b = [TR.judge(S, [])["total"] for S in B if has(S)], [TR.judge(S, [])["total"] for S in B if not has(S)]
            assert abs(st.mean(a) - st.mean(b)) < .45, name

    # ---- the chords

    def test_one_chord_from_outside_and_everybody_goes_with_it(self):
        for name, least in [("neo soul", 8), ("r&b", 6)]:
            with self.subTest(name):
                B = [S for S in some(name, 60) if S.design.get("outside")]
                assert least <= len(B) <= 33
                for S in B:
                    home = set(C.SCALES[S.scale_name])
                    out = {str(c) for c in S.chords if {x % 12 for x in c[1]} != home and {x % 12 for x in c[1]} != set(C.SCALES["harmonic"])}
                    assert len(out) == 1 and len({str(c) for c in S.chords}) >= 2 and S.chords[0][1] is not None
                    assert G.off_chord(S) == [] and not bad(S) and S.design["outside"]["chord"] in C.describe(S, {})

    def test_a_clash_is_found(self):
        S = next(S for S in some("neo soul", 60) if S.design.get("outside"))
        home = {x % 12 for x in C.SCALES[S.scale_name]}
        b, sc = next((b, {x % 12 for x in c[1]}) for b, c in enumerate(S.chords) if {x % 12 for x in c[1]} != home)
        S.notes["lead"].append((b * S.bar_s, 60 + (S.tonic + next(x for x in range(12) if x not in sc)) % 12, 1.0, .6))
        assert G.off_chord(S) and any(not ok for ok, _ in G.checks(S))
        G.fit(S)
        assert not G.off_chord(S)

    def test_the_chords_somebody_set_stay(self):
        for kw in ({"prefs": {"feel": {"chords": "simple"}}},):
            assert not any(beat(n, i, **kw).design.get("outside") for n in ("neo soul", "r&b") for i in range(1, 9))
            assert not any(beat("deep house", i, **kw).design.get("planing") for i in range(1, 9))

    def test_deep_house_moves_one_shape(self):
        B = [S for S in some("deep house") if S.design.get("planing")]
        assert 8 <= len(B) <= 24
        for S in B:
            shapes = {tuple(sorted((sc[(d + i) % 7] - sc[d]) % 12 for i in (0, 2, 4, 6))) for d, sc in S.chords}
            assert shapes == {(0, 3, 7, 10)} and len({d for d, _ in S.chords}) >= 2 and G.off_chord(S) == [] and not bad(S)

    # ---- uk drill

    def test_one_tense_note_that_resolves(self):
        B = [S for S in some("uk drill", 60) if S.design.get("tense")]
        assert 3 <= len(B) <= 18
        for S in B:
            assert G.tense_ok(S) and not bad(S)
            x, h = S.design["tense"], next(b for k, b, _ in S.sections if k == "hook1")
            assert (x["note"] - S.tonic) % 12 not in {q % 12 for q in S.chords[h + int(x["at"] / S.bar_s)][1]} and abs(x["note"] - x["to"]) == 1
        S = B[0]
        S.notes["lead"] = [(n[0], n[1], 1.5, n[3]) if abs(n[0] - h * S.bar_s - x["at"]) < .04 else n for h in [next(b for k, b, _ in S.sections if k == "hook1")] for x in [S.design["tense"]] for n in S.notes["lead"]]
        assert not G.tense_ok(S)                                                  # held, it is a wrong note

    # ---- the hook's tune, for the lines it has

    def test_the_best_line_is_heard_in_a_short_hook(self):
        for name in ["deep house", "trap", "r&b"]:
            with self.subTest(name):
                import melodist as ML
                got, old = [], ML.write
                watch = lambda *a, **k: got.append((k.get("slots"), old(*a, **k))) or got[-1][1]
                short = 0
                for i in range(1, 9):
                    got.clear()
                    g, s = AT[name]
                    with mock.patch.object(ML, "write", watch):
                        C.compose(g, seed=i * 7919, style=s, variety=49, available=AV, recent=[], prefs={"rules": {"hooks": 4, "length": 120}})
                    slots, t = got[-1]
                    n, top = min(slots, 4), max(x[2] for p in t["parts"] for x in p)
                    short += n < 4
                    assert slots and any(x[2] == top for p in t["parts"][:n] for x in p)
                assert short

    def test_lines_for(self):
        t = {"parts": [[(0, 1, 0)], [(0, 1, 2)], [(0, 1, 5)], [(0, 1, 1)]], "form": ("a", "b", "c", "d")}
        assert G.lines_for(t, 2)["form"] == ("a", "c", "a", "c") and G.lines_for(t, 3)["form"][:3] == ("a", "c", "d") and G.lines_for(t, 4) is t

    # ---- the house rules

    def test_every_hook_is_the_same_hook(self):
        for name in sorted(AT):
            with self.subTest(name):
                for S in some(name, 12):
                    hk = [(b, n) for k, b, n in S.sections if k.startswith("hook")]
                    if len(hk) < 2:
                        continue
                    m = min(n for _, n in hk) * S.bar_s - .3
                    say = [[(round(x[0] - b * S.bar_s, 2), x[1]) for x in sorted(S.notes.get("lead") or []) if 0.05 <= x[0] - b * S.bar_s < m] for b, _ in hk]
                    assert all(x == say[0] for x in say), (name, S.seed)

    def test_short_snares_and_claps_where_they_belong(self):
        """r&b and drill build their snare and clap around a short bright recording; a picked kit, "Same" drums, older beats and other genres keep the kit's own."""
        def of(g, s="", variety=49, seed=5, **kw):
            return G.recordings(types.SimpleNamespace(genre=g, seed=seed, replay={"variety": variety, "style": s, "follow": kw.get("follow")}, remix=kw.get("remix", False)))
        for g, s in (("r&b", ""), ("r&b", "neo soul"), ("r&b", "trap soul"), ("drill", ""), ("drill", "uk drill"), ("drill", "ny drill")):
            got = [of(g, s, seed=i) for i in range(60)]
            assert {x["snare"] for x in got} == set(G.SHORT["snare"]) and {x["clap"] for x in got} == set(G.SHORT["clap"]), (g, s)
            assert not of(g, s, variety=48) and not of(g, s, remix=True) and not of(g, s, follow={"like": 1})
        for g, s in (("r&b", "new jack swing"), ("pop", ""), ("trap", "detroit"), ("boom bap", ""), ("g-funk", ""), ("lo-fi", "")):
            assert not of(g, s), (g, s)

    def test_whose_snare_the_render_takes(self):
        """What the render really asks for, not what the rule says."""
        class Enough(Exception):
            pass

        def asked(S):
            seen = {}

            class Lib:
                built = ""

                def drum(self, folder, kit, sr, suffix=""):
                    seen[folder] = kit
                    if folder == "rim":
                        raise Enough
            with self.assertRaises(Enough):
                C.render(S, "", Lib(), {"kit": "boombap"}, "")
            return seen
        S = beat(("r&b", ""), 3)
        S.notes = {k: [] for k in S.notes}
        mine = asked(copy.deepcopy(S))
        assert mine["kick"] == mine["hat_closed"] == "boombap" and (mine["snare"], mine["clap"]) == tuple(G.recordings(S)[p] for p in ("snare", "clap")), mine
        for change in (lambda x: x.__setattr__("mix_edit", {"swapped": ["kit"]}), lambda x: x.__setattr__("prefs", {"inst": {"kit": {"boombap": 100}}}),
                       lambda x: x.__setattr__("feel", dict(x.feel or {}, drum_variety="same"))):
            x = copy.deepcopy(S)
            change(x)
            assert set(asked(x).values()) == {"boombap"}

    def test_the_bed_of_trap_soul_and_uk_drill(self):
        """Strings come more often, the FM piano hardly ever; nothing is the only sound, and what is set in the Mixer wins."""
        def beds(page, n=40, **kw):
            return [S.inst["chords"] for S in some(page, n, **kw)]
        for page, few in ((("r&b", "trap soul"), "fm_piano"), (("drill", "uk drill"), "dark_keys")):
            now, old = beds(page), beds(page, variety=48)
            assert now.count("strings") > old.count("strings") and now.count("strings") <= 26 and len(set(now)) >= 4, (page, now)
            assert now.count(few) <= old.count(few), (page, now.count(few), old.count(few))
        assert set(beds(("r&b", "trap soul"), 6, prefs={"inst": {"chords": {"fm_piano": 100}}})) == {"fm_piano"}

    def test_only_phonk_is_put_on_tape(self):
        """From version 49, a little different in every beat, and the Mixer's clean 808 keeps it off."""
        for page in (("phonk", "drift phonk"), ("phonk", "")):
            t = [G.tape(S) for S in some(page, 6)]
            assert all(3.0 <= x <= 4.5 for x in t) and len(set(t)) >= 4, (page, t)
            assert not any(G.tape(S) for S in some(page, 2, variety=48)), page
            S = some(page, 1)[0]
            S.feel = dict(S.feel or {}, drive="clean")
            assert G.tape(S) == 0.0
        for page in (("pop", ""), ("r&b", "trap soul"), ("trap", ""), ("house", "")):
            assert not any(G.tape(S) for S in some(page, 1)), page

    def test_a_light_touch_holds_pop_together(self):
        """From version 50, plain pop only, far less than phonk gets; its older beats and its styles stay as they are."""
        t = [G.tape(S) for S in some(("pop", ""), 6, variety=50)]
        assert all(1.6 <= x <= 2.4 for x in t) and len(set(t)) >= 4, t
        assert not any(G.tape(S) for S in some(("pop", ""), 2, variety=49))
        for page in (("pop", "synth-pop"), ("pop", "house"), ("r&b", "")):
            assert not any(G.tape(S) for S in some(page, 1, variety=50)), page
        S = some(("phonk", ""), 1, variety=50)[0]
        assert 3.0 <= G.tape(S) <= 4.5

    def test_detroits_snare_and_hats_stand_back(self):
        """From version 50, detroit only; the kick and the 808 keep their level, older beats and other styles too."""
        g = G.drum_gain(some(("trap", "detroit"), 1, variety=50)[0])
        assert set(g) == {"snare", "clap", "hat", "ohat"} and all(.45 < v < .6 for v in g.values()), g
        for page, v in ((("trap", "detroit"), 49), (("trap", ""), 50), (("drill", "uk drill"), 50)):
            assert not G.drum_gain(some(page, 1, variety=v)[0]), page

    def test_the_tape_leaves_the_deep_bass(self):
        """A bass note and a tone together: the note stays as it was, the tone gets overtones, the level holds, the pieces join without a click."""
        import tempfile
        import numpy as np
        import soundfile as sf
        try:
            import studio_mcp as M
        except ImportError as e:                                               # (GitHub's test machine has none of the studio's packages)
            self.skipTest(f"the studio's packages aren't here ({e})")
        sr, f = 44100, os.path.join(tempfile.mkdtemp(), "m.wav")
        t = np.arange(sr * 25) / sr
        x = .3 * np.sin(2 * np.pi * 45 * t) + .2 * np.sin(2 * np.pi * 1000 * t)
        sf.write(f, np.stack([x, x], 1).astype("float32"), sr, subtype="FLOAT")
        M._worn_tape(f, 4.0, [(2.0, 10.0)])
        assert "worn tape" in M._mix_line(), "the report must tell it"
        M._FIXES_PRE.clear()
        assert M._mix_line() == ""
        import glob
        import re
        for p in glob.glob(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "studio_parts", "*.py")):   # code inside a text must be read as code: '...{x:+.1f}...' without its f is printed as it stands
            for n, line in enumerate(open(p, encoding="utf-8"), 1):
                assert not re.search(r"\+ '[^']*\{\w+:[+.\d]*f\}", line), (p, n)
        y = sf.read(f)[0][:, 0]
        at = lambda s, hz: 2 * abs(np.mean(s[sr * 15:sr * 25] * np.exp(-2j * np.pi * hz * t[sr * 15:sr * 25])))
        assert len(y) == len(x) and abs(20 * np.log10(at(y, 45) / at(x, 45))) < 1.0
        assert at(y, 3000) > 30 * at(x, 3000) and at(y, 3000) > .005
        assert abs(20 * np.log10(np.sqrt(np.mean(y ** 2) / np.mean(x ** 2)))) < .5
        assert np.abs(np.diff(y[sr * 20 - 50:sr * 20 + 50])).max() < 1.2 * np.abs(np.diff(y[sr * 15:sr * 16])).max()

    def test_a_clap_alone_in_some_beats(self):
        n, page = 0, ("r&b", "trap soul")
        S = beat(page, 3)
        q = S.bar_s / 4
        main = [h for h in S.drums if h[1] == "snare" and h[2] >= .6 and abs(h[0] / q - round(h[0] / q)) < .06]
        assert len(main) > 20
        for seed in range(200):
            S.seed = seed
            got = G.clapped(S, S.drums)
            if got is S.drums:
                continue
            n += 1
            claps, soft = [h for h in got if h[1] == "clap"], lambda hits: [h for h in hits if h[1] == "snare" and h[2] < .6]
            assert [h[0] for h in claps if any(h[0] == m[0] for m in main)] == [m[0] for m in main] and soft(got) == soft(S.drums)
            assert all(b[0] - a[0] > .05 for a, b in zip(claps, claps[1:])), "two claps at once"
            assert [h for h in got if h[1] not in ("snare", "clap")] == [h for h in S.drums if h[1] not in ("snare", "clap")]
        assert 70 < n < 130
        S.replay["style"] = "ny drill"
        assert all(G.clapped(S, S.drums) is S.drums for S.seed in range(60))

    def test_version_48_has_none_of_it(self):
        for name in AT:
            for i in range(1, 7):
                S = beat(name, i, variety=48)
                assert S.form not in G.SHAPES and not {"riff", "bare", "outside", "planing", "tense"} & set(S.design) and G.checks(S) == []


class Detroit50(unittest.TestCase):
    """Version 50: a short, high piano over the 808; before it nothing moved."""
    PAGE = {"chord_reg": (50, 70), "lead_reg": (67, 88)}

    def test_its_place_on_the_keyboard(self):
        import genre_ways as GW
        inst = {"chords": "piano", "lead": "piano"}
        self.assertIs(GW.height(self.PAGE, "detroit", 49, inst), self.PAGE)
        self.assertIs(GW.height(self.PAGE, "trap", 50, inst), self.PAGE)
        up = GW.height(self.PAGE, "detroit", 50, inst)
        self.assertGreater(up["chord_reg"][0], 55)
        self.assertGreater(up["lead_reg"][0], up["chord_reg"][0])
        self.assertEqual(GW.height(self.PAGE, "detroit", 50, {"chords": "piano", "lead": "trumpet"})["lead_reg"], self.PAGE["lead_reg"])   # (shrill up there)

    def test_its_tune_is_a_piano_or_a_bell(self):
        import genre_ways as GW
        self.assertEqual([GW.tune("detroit", 50, x) for x in ("grand_piano", "dark_keys")], [1.0] * 2)
        self.assertLess(GW.tune("detroit", 50, "brass_stac"), .2)
        self.assertEqual([GW.tune("detroit", 49, "brass_stac"), GW.tune("trap", 50, "brass_stac")], [1.0, 1.0])

    def test_held_strings_are_a_guest(self):
        import genre_ways as GW
        self.assertEqual(GW.bed("detroit", 49), {})
        self.assertLess(GW.bed("detroit", 50)["strings"], .1)
        self.assertEqual(GW.bed("uk drill", 50), GW.BED["uk drill"])


if __name__ == "__main__":
    unittest.main()
