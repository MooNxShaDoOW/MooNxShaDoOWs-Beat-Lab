"""The long memory (idea_memory.py): the ideas of many earlier beats help to choose a draft, and nothing else."""
import json
import os
import random
import sys
import tempfile
import unittest
from types import SimpleNamespace as NS
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import composer as C
import idea_memory as IM
import team_room as TR


def beat(seed, genre="trap"):
    return C.compose(genre, seed=seed, prefs={})


class Memory(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.TemporaryDirectory()
        self.addCleanup(self.d.cleanup)
        p = mock.patch.object(C, "HISTORY_FILE", os.path.join(self.d.name, "logs", "beat_history.json"))
        p.start()
        self.addCleanup(p.stop)
        os.makedirs(os.path.join(self.d.name, "logs"))

    def test_the_same_beat_is_the_same_and_another_one_is_not(self):
        for g in ("trap", "g-funk", "drill"):
            a, b = IM.idea(beat(11, g)), IM.idea(beat(12, g))
            self.assertAlmostEqual(IM.alike(a, a)[0], 1.0, places=6)
            self.assertLess(IM.alike(a, b)[0], 0.8)
            self.assertEqual(json.loads(json.dumps(a)), a)                    # comes back from the file as it went in

    def test_another_key_and_octave_is_still_the_same_tune(self):
        a = [[0, 0], [3, 7], [6, 5], [8, 3], [11, 0]]
        S = NS(bar_s=1.6, key="Am", sections=[("hook1", 0, 8)], notes={"lead": [(x / 16 * 1.6 + .004, 69 + n, .1, .5) for x, n in a]}, design={}, prog=[0], inst={}, bpm=150)
        T = NS(**{**vars(S), "key": "C#m", "notes": {"lead": [(x / 16 * 1.6, 73 - 12 + n, .1, .5) for x, n in a]}})
        self.assertEqual(IM.idea(S)["tune"], IM.idea(T)["tune"])
        self.assertEqual(IM.idea(S)["tune"], a)

    def test_it_keeps_so_many_per_genre_and_one_genre_never_pushes_another_out(self):
        S = beat(5)
        with mock.patch.object(IM, "KEEP", 4):
            for i in range(7):
                S.bpm = 140 + i
                IM.remember(S)
            H = beat(6, "drill")
            IM.remember(H)
            self.assertEqual([x["bpm"] for x in IM.past("trap")], [146, 145, 144, 143])
            self.assertEqual(len(IM.past("drill")), 1)

    def test_the_repeat_loses_against_a_draft_as_good(self):
        S, T = beat(21), beat(22)
        IM.remember(S)
        pool = [(S, 1, {"total": 8.0}), (T, 2, {"total": 7.9})]
        self.assertEqual(IM.weigh(pool, "trap"), 1)
        self.assertGreater(pool[1][2]["total"], pool[0][2]["total"])
        self.assertEqual(pool[0][2]["paper"], 8.0)                            # the mark as music stays what it was

    def test_a_weak_draft_never_wins_by_being_different(self):
        S, T = beat(21), beat(22)
        IM.remember(S)
        pool = [(S, 1, {"total": 8.0}), (T, 2, {"total": 8.0 - IM.NEAR - 0.05})]
        IM.weigh(pool, "trap")
        self.assertGreaterEqual(pool[0][2]["total"], pool[1][2]["total"])

    def test_no_memory_or_a_damaged_one_changes_nothing(self):
        v = {"total": 8.0}
        self.assertEqual(IM.weigh([(beat(3), 1, v)], "trap"), 0)
        self.assertEqual(v, {"total": 8.0})
        with open(IM._file(), "w") as fh:
            fh.write('{"trap": [{"tune": 5}, 7, {"sounds": []}]}')
        IM.weigh([(beat(3), 1, v)], "trap")
        self.assertGreater(v["total"], 8.0 - 2 * IM.MOST)
        with open(IM._file(), "w") as fh:
            fh.write("{broken")
        self.assertEqual(IM.past("trap"), [])

    def test_a_repeat_costs_more_the_more_often_and_the_newer_it_is(self):
        x, y = IM.idea(beat(50)), IM.idea(beat(51))
        self.assertGreater(IM.again(x, [x])[0], IM.again(x, [y] * 60 + [x])[0])
        self.assertGreaterEqual(IM.again(x, [x, x, x])[0], IM.again(x, [y, y, x])[0])
        self.assertLessEqual(IM.COST + IM.again(x, [x] * 5)[0], IM.MOST)
        self.assertEqual(IM.again({}, [{}, {"tune": 3}])[1][:0], [])

    def test_no_kind_of_bass_is_dearer(self):
        c = IM.fair([("808", 1.0), ("808", 2.0), ("moog_bass", 0.2), ("moog_bass", 0.4)])
        self.assertAlmostEqual(c[0] + c[1], c[2] + c[3])
        self.assertLess(c[0], c[1])
        self.assertLess(c[2], c[3])
        self.assertEqual(IM.fair([]), [])

    def test_the_draft_itself_is_never_changed(self):
        S = beat(31)
        before = json.dumps([S.notes, S.inst, S.sections], default=str)
        IM.remember(beat(32))
        IM.weigh([(S, 1, {"total": 8.0})], "trap")
        self.assertEqual(json.dumps([S.notes, S.inst, S.sections], default=str), before)

    def test_the_meeting_uses_it_and_the_report_says_so(self):
        R = random.Random(4)
        IM.remember(beat(40))
        S, _, v = TR.meeting(beat, drafts=3, new_seed=lambda: R.randint(1, 10 ** 6))[0]
        self.assertIn("alike", v)
        self.assertTrue(any("closest one is" in t for _, t in S.checks))


if __name__ == "__main__":
    unittest.main()
