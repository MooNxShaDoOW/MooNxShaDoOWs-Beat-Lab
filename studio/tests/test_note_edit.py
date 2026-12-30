"""Change the notes of a beat (note_edit.py, ui/notes.js): only what was touched changes, hooks stay the same, and the new beat keeps it."""
import copy
import json
import os
import re
import sys
import tempfile
import types
import unittest
from unittest import mock

import _setup
sys.path.insert(0, os.path.join(_setup.STUDIO, "app"))
import composer as C
import instruments as I
import note_edit as NE
import plain_errors

C.HISTORY_FILE = os.path.join(os.environ["BEATLAB_DATA"], "beat_history.json")
HAVE = set(I.SPECS) | {"cowbell808", "gfunk_whistle", "dist_lead", "reese", "moog_bass"}
BEAT = "Trap_140BPM_Am_Hook1@30s_Hook2@75s.mp3"
SONGS = {}


def song(genre="trap", seed=9):
    if (genre, seed) not in SONGS:
        SONGS[genre, seed] = C.compose(genre, None, "", seed, "", None, 180.0, HAVE, prefs={"rules": {"hooks": 2}}, recent=[])
    return copy.deepcopy(SONGS[genre, seed])


def view(S, part):
    return json.loads(json.dumps(NE.view(S, part)))                           # as the page gets it


def sec(V, name="hook"):
    return next(s for s in V["sections"] if s["name"].startswith(name) and s["notes"])


def rel(S, part, k):
    a = S.sections[k][1] * S.bar_s
    return [(round(S.notes[part][i][0] - a, 2), S.notes[part][i][1], round(S.notes[part][i][2], 2)) for i in NE._in(S, part, k)]


class Notes(unittest.TestCase):
    def test_nothing_changed_is_nothing_changed(self):
        for g, sd in (("trap", 9), ("drill", 3), ("gfunk", 5)):
            S0 = song(g, sd)
            for part in [p for p in NE.PARTS if S0.notes.get(p)]:
                S, V = copy.deepcopy(S0), view(S0, part)
                same = {str(s["i"]): {"sum": s["sum"], "set": [[i] + n for i, n in enumerate(s["notes"])]} for s in V["sections"]}
                self.assertEqual(NE.apply(S, {part: same}), {})
                self.assertEqual((S.notes, S.drums, getattr(S, "art", None)), (S0.notes, S0.drums, getattr(S0, "art", None)))

    def test_every_note_is_shown_once(self):
        S = song()
        for part in [p for p in NE.PARTS if S.notes.get(p)]:
            got = [i for k in range(len(S.sections)) for i in NE._in(S, part, k)]
            self.assertEqual(sorted(got), sorted(set(got)))
            end = sum(S.sections[-1][1:3]) * S.bar_s
            self.assertTrue(all(n[0] >= end - 0.01 for i, n in enumerate(S.notes[part]) if i not in got), part)   # (only the last chord, ringing on after the end)

    def test_a_hook_change_goes_to_every_hook_and_nowhere_else(self):
        S0 = song()
        part = "lead" if S0.notes.get("lead") else "chords"
        V = view(S0, part)
        s = sec(V)
        self.assertGreaterEqual(s["hooks"], 2)
        self.assertEqual(sum(1 for x in V["sections"] if x["name"].startswith("hook")), 1, "hooks are shown once")
        t, m, d = s["notes"][0]
        m2 = m + 1 if m < V["hi"] else m - 1
        ops = {"sum": s["sum"], "set": [[0, t, m2, d]], "del": [len(s["notes"]) - 1], "add": [[V["bar"] / 2, m2, V["bar"] / 8]]}
        S = copy.deepcopy(S0)
        self.assertTrue(NE.apply(S, {part: {str(s["i"]): ops}})[part])
        hooks = NE.twins(S, s["i"])
        for k in hooks[1:]:
            self.assertEqual(rel(S, part, k), rel(S, part, hooks[0]))
        self.assertNotEqual(rel(S, part, hooks[0]), rel(S0, part, hooks[0]))
        for k in set(range(len(S.sections))) - set(hooks) - {h - 1 for h in hooks}:
            self.assertEqual([S.notes[part][i] for i in NE._in(S, part, k)], [S0.notes[part][i] for i in NE._in(S0, part, k)])
        self.assertEqual({p: n for p, n in S.notes.items() if p != part}, {p: n for p, n in S0.notes.items() if p != part})
        self.assertEqual(S.drums, S0.drums)

    def test_a_shorter_hook_holds_nothing_over_its_end(self):
        """30 Dec, an outside review: a long note went over from an eight bar hook to a four bar one and rang on into the verse."""
        S = types.SimpleNamespace(bar_s=2.0, bpm=120, genre="trap", sections=[("hook1", 0, 8), ("verse", 8, 4), ("hook2", 12, 4)],
                                  notes={"lead": [(6.0, 60, .5, 90), (30.0, 60, .5, 90), (31.0, 64, 3.0, 90)]})
        k, k2 = 0, 2
        o = NE._over(S, "lead", k, {"set": {0: (6.0, 60, 9.0)}, "del": set(), "add": [(7.0, 62, 6.0), (1.0, 62, .5), (9.0, 62, 1.0)]}, k2)
        self.assertEqual(o["set"], {1: (6.0, 60, 2.0)})
        self.assertEqual(o["add"], [(7.0, 62, 1.0), (1.0, 62, .5)])
        same = NE._over(S, "lead", k2, {"set": {1: (6.0, 60, 9.0)}, "del": set(), "add": [(7.0, 62, 6.0)]}, k)
        self.assertEqual((same["set"], same["add"]), ({0: (6.0, 60, 9.0)}, [(7.0, 62, 6.0)]))      # a longer one has the room

    def test_one_verse_stays_one_verse(self):
        S0 = song()
        part = next(p for p in ("chords", "lead", "bass") if any(x["name"].startswith("verse") and x["notes"] for x in view(S0, p)["sections"]))
        s, S = sec(view(S0, part), "verse"), copy.deepcopy(S0)
        NE.apply(S, {part: {str(s["i"]): {"sum": s["sum"], "del": [0]}}})
        self.assertEqual(len(S.notes[part]), len(S0.notes[part]) - 1)

    def test_the_bass_keeps_its_shape(self):
        S = song()
        V = view(S, "bass")
        self.assertTrue(V["mono"])
        s = sec(V)
        t, m, d = s["notes"][0]
        NE.apply(S, {"bass": {str(s["i"]): {"sum": s["sum"], "add": [[t + d / 2, m, V["bar"]]]}}})
        k = s["i"]
        ns = [S.notes["bass"][i] for i in NE._in(S, "bass", k)]
        self.assertTrue(all(len(n) == 5 and (n[4] is None or isinstance(n[4], int)) for n in ns))
        for a, b in zip(ns, ns[1:]):
            self.assertLessEqual(a[0] + a[2], b[0] + 0.3)
        self.assertAlmostEqual(ns[0][0] + ns[0][2], ns[1][0], 3, "the note before lets go")

    def test_a_slide_moves_with_its_note(self):
        S = song()
        k = sec(view(S, "bass"))["i"]
        i = NE._in(S, "bass", k)[0]
        n = S.notes["bass"][i]
        S.notes["bass"][i] = n[:4] + (int(n[1]) + 5,)
        nx = sorted(S.notes["bass"])[sorted(S.notes["bass"]).index(S.notes["bass"][i]) + 1]
        s = sec(view(S, "bass"))
        t, m, d = s["notes"][0]
        NE.apply(S, {"bass": {str(k): {"sum": s["sum"], "set": [[0, t, m + 1, d]]}}})
        got = S.notes["bass"][NE._in(S, "bass", k)[0]]
        self.assertEqual(got[1], n[1] + 1)
        self.assertEqual(got[4], n[1] + 6 if nx[1] != n[1] + 5 else nx[1])

    def test_the_touch_goes_with_a_moved_note(self):
        S = song()
        part = "lead" if S.notes.get("lead") else "chords"
        s = sec(view(S, part))
        n = S.notes[part][NE._in(S, part, s["i"])[0]]
        S.art = {part: {round(n[0], 3): {"cut": 1.0, "vib": 0.3, "glide": 0.1, "slur": True}}}
        t, m, d = s["notes"][0]
        NE.apply(S, {part: {str(s["i"]): {"sum": s["sum"], "set": [[0, t + 0.05, m, d]]}}})
        a = S.sections[s["i"]][1] * S.bar_s
        self.assertEqual(S.art[part].get(round(a + t + 0.05, 3)), {"cut": 1.0, "vib": 0.3})
        self.assertNotIn(round(n[0], 3), S.art[part])

    def test_range_and_key(self):
        S = song()
        V = view(S, "bass")
        heard = [n[1] for s in V["sections"] for n in s["notes"]]
        self.assertTrue(V["lo"] <= min(heard) and max(heard) <= V["hi"])
        for s in V["sections"]:
            self.assertEqual(len(s["keys"]), s["bars"])
            self.assertTrue(all(k and set(k) <= set(range(12)) for k in s["keys"]))
        s = sec(V)
        for m in (V["lo"] - 1, V["hi"] + 1, 400, -9):
            with self.assertRaises(NE.NoteError):
                NE.apply(copy.deepcopy(S), {"bass": {str(s["i"]): {"sum": s["sum"], "add": [[0, m, 0.2]]}}})

    def test_bad_input_changes_nothing(self):
        S0 = song()
        s = sec(view(S0, "bass"))
        k, q, m = str(s["i"]), s["sum"], s["notes"][0][1]
        nan, inf = float("nan"), float("inf")
        bad = [None, [], {}, {"bass": {}}, {"bass": None}, {"drums": {k: {"sum": q}}}, {"__class__": {k: {"sum": q}}}, {"bass": {"99": {"sum": q}}}, {"bass": {"-1": {"sum": q}}}, {"bass": {"x": {"sum": q}}},
               {"bass": {k: []}}, {"bass": {k: {}}}, {"bass": {k: {"sum": q + 1, "del": [0]}}}]
        for ops in ({"set": 5}, {"set": [[0, 0, m]]}, {"set": [[0.5, 0, m, 1]]}, {"set": [[9999, 0, m, 1]]}, {"set": [["0", 0, m, 1]]}, {"del": [-1]}, {"del": [None]}, {"del": [True]}, {"del": "0"},
                    {"add": [[nan, m, 1]]}, {"add": [[0, m, inf]]}, {"add": [[0, m + 0.5, 1]]}, {"add": [[-5, m, 1]]}, {"add": [[1e9, m, 1]]}, {"add": [[0, m, 0]]}, {"add": [[0, m, -1]]}, {"add": [[0, 10 ** 400, 1]]},
                    {"add": [[0, m, 0.1]] * (NE.MAX_NOTES + 1)}, {"set": [[0, 0, m, 1]], "del": [0]}):
            bad.append({"bass": {k: dict(ops, sum=q)}})
        for c in bad:
            S = copy.deepcopy(S0)
            with self.assertRaises(NE.NoteError, msg=str(c)[:120]) as e:
                NE.apply(S, c)
            self.assertIn(str(e.exception), NE.SAYS)
            self.assertEqual((S.notes, getattr(S, "art", None)), (S0.notes, getattr(S0, "art", None)))

    def test_an_empty_part_is_refused(self):
        S0 = song()
        V, S = view(S0, "bass"), copy.deepcopy(S0)
        S.notes["bass"] = S0.notes["bass"] = [S0.notes["bass"][i] for i in NE._in(S0, "bass", sec(V)["i"])]
        s = sec(view(S, "bass"))
        with self.assertRaises(NE.NoteError) as e:
            NE.apply(S, {"bass": {str(s["i"]): {"sum": s["sum"], "del": list(range(len(s["notes"])))}}})
        self.assertEqual((str(e.exception), S.notes), (NE.EMPTY, S0.notes))


class TheNewBeat(unittest.TestCase):
    def edit(self, beat, changes):
        """edit_beat up to the moment the song would be played: the song it hands over."""
        M, got = _setup.studio(), []

        class Stop(Exception):
            pass

        def make(*a, **k):
            got.append(k["project"])
            raise Stop
        with mock.patch.object(M, "_load_project", return_value={"S": beat, "var": {}}), mock.patch.object(M, "_composed_beat", make):
            try:
                said = M.edit_beat(BEAT, changes)
            except Stop:
                said = ""
        return got[0] if got else None, said

    def test_it_is_kept_in_the_new_beat_only(self):
        import pro_export as X
        S0 = song()
        was = copy.deepcopy(S0)
        s = sec(view(S0, "bass"))
        t, m, d = s["notes"][0]
        pj, _ = self.edit(S0, {"notes": {"bass": {str(s["i"]): {"sum": s["sum"], "set": [[0, t, m + 1, d]]}}}})
        S = pj["S"]
        self.assertEqual(S0.notes, was.notes, "the original stays")
        self.assertIn("notes by hand: bass", pj["note"])
        self.assertEqual(S.mix_edit["notes"], ["bass"])
        want = rel(S, "bass", s["i"])
        self.assertEqual(want[0][1], m + 1)
        again, _ = self.edit(S, {"volume": {"bass": -2}})                     # a later edit
        self.assertEqual(again["S"].notes, S.notes)
        self.assertEqual([n[1] for n in X._parts(again["S"], C)["bass"]], [n[1] for n in S.notes["bass"]])   # and the MIDI

    def test_without_notes_nothing_is_different(self):
        S0 = song()
        pj, _ = self.edit(S0, {"volume": {"bass": 1}})
        self.assertEqual((pj["S"].notes, pj["S"].drums), (S0.notes, S0.drums))
        self.assertNotIn("notes", pj["S"].mix_edit)

    def test_a_beat_that_changed_is_refused(self):
        pj, said = self.edit(song(), {"notes": {"bass": {"0": {"sum": 1, "del": [0]}}}})
        self.assertIsNone(pj)
        self.assertIn(NE.CHANGED, said)

    def test_hearing_a_part(self):
        M, S = _setup.studio(), song()
        S.inst["bass"] = "moog_bass"

        class Tone:                                                           # (no samples in the tests)
            def range(self):
                return 24, 60

            def render(self, m, v, d, rng):
                import numpy as np
                n = int(d * C.SR)
                return np.repeat(np.sin(np.arange(n) * 6.2832 * 440 * 2 ** ((m - 69) / 12) / C.SR)[:, None] * v, 2, 1).astype("float32")
        V = view(S, "bass")
        s = sec(V)

        def write(p, y, sr):                                                  # (soundfile isn't there in the tests)
            self.assertTrue(0.5 < abs(y).max() <= 0.71 and len(y) > sr)
            open(p, "wb").close()
        with tempfile.TemporaryDirectory() as d, mock.patch.object(M, "PREVIEW_DIR", d), mock.patch.object(M.sf, "write", write), mock.patch.object(M, "_load_project", lambda n: {"S": copy.deepcopy(S), "var": {}}), \
                mock.patch.object(M._ins, "get", return_value=Tone()):
            for _ in range(7):
                p = M.hear_notes(BEAT, "bass", s["i"], {str(s["i"]): {"sum": s["sum"], "del": [0]}}, 0, V["bar"] * 2)
                self.assertTrue(os.path.isfile(p))
            self.assertLessEqual(len(os.listdir(d)), 5, "old ones are cleared away")
            with self.assertRaises(NE.NoteError):
                M.hear_notes(BEAT, "drums", 0, {})
            with self.assertRaises(NE.NoteError):
                M.hear_notes(BEAT, "bass", 99, {})


class Words(unittest.TestCase):
    def read(self, *p):
        with open(os.path.join(_setup.STUDIO, *p), encoding="utf-8") as f:
            return f.read()

    def test_translated(self):
        js, ui = self.read("app", "ui", "i18n.js"), self.read("app", "ui", "notes.js")
        keys = set(re.findall(r'\b(?:E|t)\("((?:[^"\\]|\\.)+)"', ui)) | set(NE.SAYS) | {"There's nothing to hear here."}
        self.assertGreater(len(keys), 25)
        for k in sorted(keys):
            m = re.search(r'^\s*' + re.escape(json.dumps(k, ensure_ascii=False)) + r'\s*:\s*(\[.*?\])\s*,?\s*$', js, re.M)
            self.assertTrue(m, k)
            self.assertEqual(len(json.loads(m[1])), 14, k)

    def test_the_page_is_loaded_and_says_that_hooks_are_one(self):
        self.assertIn("/ui/notes.js", self.read("app", "ui", "index.html"))
        self.assertIn("a change here goes into every hook", self.read("app", "ui", "notes.js"))

    def test_errors_reach_the_screen_as_they_are(self):
        try:
            NE.apply(song(), {})
        except NE.NoteError as e:
            with tempfile.TemporaryDirectory() as d:
                self.assertEqual(plain_errors.say(e, d), NE.BAD)


if __name__ == "__main__":
    unittest.main()
