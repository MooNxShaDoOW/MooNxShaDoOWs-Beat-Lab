"""Version 48: a style is judged as itself. The critic asked every beat of a style whether it sounds like the genre the style lives in: a jersey club beat was "asked for trap,
sounds more like plugg", 5/10. Now it is held against the style's own real songs (judged_as.py), and a beat that misses its style is still marked down."""
import os
import sys
import unittest
from unittest import mock

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _setup  # noqa: E402,F401
import critic as CR  # noqa: E402
import judged_as as J  # noqa: E402

PLUGG = {"plugg": .55, "trap": .1, "drill": .08, "phonk": .07, "rage": .05, "g-funk": .04, "boom bap": .03, "lo-fi": .03, "hip hop": .02, "r&b": .02, "pop": .01}


def judged(emb, genre="trap", style="jersey club", variety=48, bpm=140, **r):
    """What the critic says of the genre alone: the ear is a real song's stored fingerprint."""
    keep = {k: CR._STATE.get(k) for k in ("style", "anchors", "outside", "composed")}
    CR._STATE.update(style=style, anchors={}, outside=[], composed=True)
    try:
        with mock.patch.object(CR, "embed_audio", lambda *a, **k: np.asarray(emb)), mock.patch.object(CR, "genre_scores", lambda e: dict(PLUGG)), \
                mock.patch.object(CR, "aspect_scores", lambda e: dict.fromkeys(("mix", "drums", "energy", "groove", "clarity"), .6)), mock.patch.object(CR, "_taste_view", lambda *a: None), mock.patch.object(CR, "genre_base", lambda *a: (None, 0, None)):
            return CR.evaluate(f"Beat_{bpm}BPM_Am.mp3", dict({"variety": variety, "bass_share": .5, "width": .4, "kick_pattern": "", "steadiness": .5}, **r), genre, "beat")
    finally:
        CR._STATE.update(keep)


def tags(ev):
    return {t for t, _ in ev["problems"]} & {"vibe", "vibe_partial"}


class Itself(unittest.TestCase):
    def test_a_jersey_club_song_is_jersey_club(self):
        for e in J._songs("jersey club"):
            self.assertNotIn("vibe", tags(judged(e)))
        old = judged(J._songs("jersey club")[0], variety=47)                  # (an older beat keeps the rule it was made under)
        self.assertIn("vibe", tags(old))
        self.assertIn("asked for trap", " ".join(t for _, t in old["problems"]))

    def test_a_beat_that_misses_its_style_does_not_pass(self):
        for asked, genre, others in (("jersey club", "trap", ("neo soul", "jazzhop", "synth-pop", "house")), ("house", "pop", ("detroit", "jazz rap", "ny drill", "neo soul")),
                                     ("deep house", "pop", ("detroit", "ny drill", "crunk")), ("neo soul", "r&b", ("ny drill", "house", "drift phonk"))):
            for o in others:
                got = [tags(judged(e, genre, asked)) for e in J._songs(o)]
                self.assertGreaterEqual(sum(bool(g) for g in got) / len(got), .8, (asked, o))
                self.assertGreaterEqual(sum("vibe" in g for g in got) / len(got), .5, (asked, o))

    def test_every_style_knows_itself(self):
        import styles as SY
        ok = n = 0
        for st in SY.STYLES:
            for e in J._songs(st) if len(J._songs(st)) >= J.FEW else ():
                ok, n = ok + ("vibe" not in tags(judged(e, SY.STYLES[st]["parent"], st))), n + 1
        self.assertGreater(ok / n, .97)

    def test_a_better_match_scores_higher(self):
        h = [J.heard(e, "jersey club") for e in J._songs("jersey club") + J._songs("neo soul")]
        a, b = [J.mark(x) for x in h[:len(J._songs("jersey club"))]], [J.mark(x) for x in h[len(J._songs("jersey club")):]]
        self.assertGreater(min(a), max(b))

    def test_a_new_beat_is_heard_in_the_songs_own_format(self):
        good, off = J._songs("jersey club")[0], J._songs("neo soul")[0]
        for variety, like, want in ((49, good, False), (49, None, True), (48, good, True)):   # (older beats and an ffmpeg without the format: as before)
            with mock.patch.object(CR, "embed_like_records", lambda *a: None if like is None else np.asarray(like)):
                self.assertEqual("vibe" in tags(judged(off, variety=variety)), want, (variety, like is None))

    def test_no_such_format_no_harm(self):
        self.assertIsNone(CR.embed_like_records("nothing.mp3", "no_such_ffmpeg"))

    def test_nothing_to_compare_with_is_no_fault(self):
        with mock.patch.object(J, "_songs", lambda name: []):
            self.assertFalse(tags(judged(np.ones(512) / 512 ** .5)))

    def test_the_wrong_kick_is_still_wrong(self):
        ev = judged(J._songs("jerk")[0], "plugg", "jerk", bpm=120, kick_pattern="every beat")
        self.assertIn("WRONG GROOVE", " ".join(t for _, t in ev["problems"]))

    def test_a_plain_genre_is_judged_by_its_own_records(self):
        R = J._records()
        self.assertEqual(sorted(R), sorted(["trap", "drill", "rage", "plugg", "phonk", "g-funk", "boom bap", "hip hop", "r&b", "lo-fi", "pop", "house"]))
        got = [tags(judged(e, g, "", dna={"genre": g})) for g, v in R.items() if g != "house" for e in v]
        self.assertGreaterEqual(sum(not t for t in got) / len(got), .9)       # (the words called most of these something else)
        self.assertGreaterEqual(sum("vibe" not in t for t in got) / len(got), .95)
        for g, others in (("g-funk", ("rage", "drill", "house", "phonk")), ("phonk", ("r&b", "lo-fi", "g-funk", "house")), ("lo-fi", ("rage", "phonk", "house"))):
            for o in others:
                self.assertGreaterEqual(sum(bool(tags(judged(e, g, "", dna={"genre": g}))) for e in R[o]) / len(R[o]), .7, (g, o))

    def test_an_older_beat_of_a_genre_is_judged_as_before(self):
        self.assertIn("vibe", tags(judged(J._records()["g-funk"][0], "g-funk", "", variety=47, dna={"genre": "g-funk"})))


if __name__ == "__main__":
    unittest.main()
