"""The light push from the ratings (rating_push.py): only from clear ratings of this genre, small, and never past the genre's checks or the long memory."""
import json
import os
import sys
import tempfile
import types
import unittest
from unittest import mock

import _setup
import rating_push as RT
import studio_paths as SP
import team_room as TR

sys.path.insert(0, os.path.join(_setup.STUDIO, "app"))
import studio_app as A


def beat(lead, variety=49, genre="trap", **more):
    return types.SimpleNamespace(genre=genre, inst={"lead": lead, "chords": "piano", "bass": "808"}, density="medium", form="classic", design={}, replay={"variety": variety}, **more)


def rated(lead, mine, t=100, genre="trap"):
    return {"file": f"{lead}{mine}{t}.mp3", "mine": mine, "t": t, "made": {"genre": genre, "lead": lead}}


def verdict(total, **more):
    return {"total": total, "broken": [], **more}


class Push(unittest.TestCase):
    def setUp(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.log = d.name
        os.makedirs(os.path.join(d.name, "benchmark"))
        self.cfg = {}
        for p in (mock.patch.object(SP, "LOG_DIR", d.name), mock.patch.object(SP, "CFG", self.cfg)):
            p.start()
            self.addCleanup(p.stop)
        self.rows([rated("flute", 9)] * 3 + [rated("bell", 2)] * 3)

    def rows(self, rows):
        with open(os.path.join(self.log, "benchmark", "my_scores.jsonl"), "w", encoding="utf-8") as fh:
            fh.write("not a row\n" + "".join(json.dumps(r) + "\n" for r in rows))

    def push(self, *drafts):
        pool = [(S, i, v) for i, (S, v) in enumerate(drafts)]
        RT.push(pool)
        return [v["total"] for _, _, v in pool]

    def test_the_liked_one_moves_up_a_little_and_nobody_down(self):
        a, b = self.push((beat("flute"), verdict(8.0)), (beat("bell"), verdict(8.1)))
        self.assertEqual((a, b), (round(8 + RT.MOST, 3), 8.1))

    def test_few_or_unclear_ratings_do_nothing(self):
        for rows in ([], [rated("flute", 9)] * 4, [rated("flute", 7)] * 9, [rated("flute", 9, genre="drill")] * 9, [rated("flute", 9)] + [rated(f"x{i}", 9) for i in range(6)]):
            self.rows(rows)
            self.assertEqual(self.push((beat("flute"), verdict(8.0)), (beat("bell"), verdict(8.1))), [8.0, 8.1])

    def test_never_against_the_genre_or_the_memory(self):
        top = (beat("bell"), verdict(8.1, paper=8.2))
        for worse in (verdict(8.0, paper=8.6), verdict(8.0, paper=8.1, broken=["backbeat"]), verdict(7.4, paper=7.4)):
            self.assertEqual(self.push((beat("flute"), dict(worse)), (top[0], dict(top[1])))[0], worse["total"])

    def test_older_versions_stay_as_they_are(self):
        self.assertEqual(self.push((beat("flute", 48), verdict(8.0)), (beat("bell", 48), verdict(8.0))), [8.0, 8.0])

    def test_off_and_forget(self):
        two = lambda: self.push((beat("flute"), verdict(8.0)), (beat("bell"), verdict(8.0)))
        self.cfg["learn"] = "off"
        self.assertEqual(two(), [8.0, 8.0])
        self.cfg.update(learn="on", learn_since="101")
        self.assertEqual(two(), [8.0, 8.0])
        self.cfg["learn_since"] = "99"
        self.assertGreater(two()[0], 8.0)

    def test_a_meeting_uses_it_and_says_so(self):
        leads = iter(("bell", "flute"))
        with mock.patch.object(TR, "judge", lambda S, r=(): verdict(8.0)), mock.patch.object(TR, "say", lambda S, v, *a: setattr(S, "said", RT.says(v))):
            (S, _, v), = TR.meeting(lambda seed: beat(next(leads)), drafts=2, new_seed=lambda: 1)
        self.assertEqual(S.inst["lead"], "flute")
        self.assertIn("flute as lead", S.said)

    def test_a_rating_keeps_what_the_beat_was_made_of(self):
        self.rows([{"file": "old.mp3", "mine": 9}])
        load = lambda f: {"S": beat("flute")} if f != "gone.mp3" else None
        with mock.patch.dict(A.STATE, {"S": types.SimpleNamespace(_load_project=load), "paths": types.SimpleNamespace(LOG_DIR=self.log, BEATS_DIR=self.log)}), mock.patch.object(A, "_report_for", lambda f: None):
            A.rate("new.mp3", 8)
            A.rate("gone.mp3", 8)
        R = {r["file"]: r for r in RT._rows()}
        self.assertEqual(R["new.mp3"]["made"], {"genre": "trap", "lead": "flute", "chords": "piano", "bass": "808", "density": "medium", "form": "classic"})
        self.assertEqual((R["old.mp3"]["made"]["lead"], R["gone.mp3"]["made"]), ("flute", {}))
        self.assertGreater(R["new.mp3"]["t"], 0)
        self.assertEqual(RT.made(beat("flute", remix=True)), {})


if __name__ == "__main__":
    unittest.main()
