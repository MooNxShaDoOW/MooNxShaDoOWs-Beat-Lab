"""The composer, for every genre: no empty part, no instrument the genre bans, all its own checks pass, and the
forms vary from seed to seed. Works without sample libraries (it plans; it doesn't render audio)."""
import collections
import os
import unittest

import _setup
import composer as C
import genre_dna as GD
import instruments as I

C.HISTORY_FILE = os.path.join(os.environ["BEATLAB_DATA"], "beat_history.json")   # never the real history
GENRES = ["trap", "drill", "rage", "plugg", "phonk", "boom bap", "hip hop", "g-funk", "lo-fi", "r&b"]
BPM = {"trap": 140, "drill": 142, "rage": 150, "plugg": 145, "phonk": 130, "boom bap": 90, "hip hop": 92,
       "g-funk": 94, "lo-fi": 80, "r&b": 72}
EVERYTHING = set(I.SPECS) | {"cowbell808", "gfunk_whistle", "dist_lead", "reese", "moog_bass"}   # a fully set-up PC


class Composer(unittest.TestCase):
    def test_every_genre(self):
        problems = []
        for g in GENRES:
            forms = set()
            for sd in range(12):
                S = C.compose(g, BPM[g] if sd % 2 else None, "Am" if sd % 3 else "", seed=sd, available=EVERYTHING)
                for part, inst in S.inst.items():
                    if not inst:
                        problems.append((g, sd, "empty", part))
                    if inst in (GD.dna(g).get("not_inst") or []):
                        problems.append((g, sd, "banned", part, inst))
                problems += [(g, sd, r) for ok, r in S.checks if not ok]
                forms.add(tuple((n.rstrip("0123456789"), nb) for n, _, nb in S.sections))
            if len(forms) < 3:
                problems.append((g, "forms barely vary", len(forms)))
        self.assertEqual(problems[:10], [])


if __name__ == "__main__":
    unittest.main()
