"""3.1: "darker", "more bass", "bigger hooks"... stay with the beat: tags, Mixer, export. Real ffmpeg on a small synthetic beat."""
import copy
import os
import re
import subprocess
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _setup import studio
import _sound as A

S = studio()
import composer as C  # noqa: E402

SONG = C.compose("trap", 140, "Am", 5, "", None, 60.0)


def song(hooks=2):
    """A 24 second song at 120 BPM with this many hooks."""
    s = copy.deepcopy(SONG)
    s.bpm, s.bar_s, s.duration = 120.0, 2.0, 24.0
    s.sections = {0: [("verse1", 0, 12)], 1: [("verse1", 0, 6), ("hook1", 6, 6)], 2: [("verse1", 0, 3), ("hook1", 3, 3), ("verse2", 6, 3), ("hook2", 9, 3)],
                  3: [("verse1", 0, 2), ("hook1", 2, 2), ("verse2", 4, 2), ("hook2", 6, 2), ("verse3", 8, 2), ("hook3", 10, 2)]}[hooks]
    return s


def tags(path):
    r = subprocess.run([A.FFMPEG, "-v", "error", "-i", path, "-f", "ffmetadata", "-"], capture_output=True, text=True, encoding="utf-8")
    return dict(x.split("=", 1) for x in r.stdout.splitlines() if "=" in x)


@unittest.skipUnless(A.FFMPEG, "needs ffmpeg")
class QuickChange(unittest.TestCase):
    def setUp(self):
        for p in (mock.patch.multiple(S, FFMPEG=A.FFMPEG, sf=A.soundfile, _check=lambda f, *a: {"duration": 24.0}, _evaluate=lambda *a, **k: {}, _team_avg=lambda e: 7.0,
                                      _critique_line=lambda e: "ok"), mock.patch.dict(sys.modules, {"soundfile": A.soundfile})):
            p.start()
            self.addCleanup(p.stop)
        os.makedirs(S.BEATS_DIR, exist_ok=True)
        self.addCleanup(self.clean)
        self.clean()
        self.parts = A.parts()
        self.mix = sum(self.parts.values())

    def clean(self):
        for d in (S.BEATS_DIR, S.PROJECTS_DIR):
            for f in os.listdir(d) if os.path.isdir(d) else []:
                if os.path.isfile(os.path.join(d, f)):
                    os.remove(os.path.join(d, f))

    def beat(self, name="Trap_120BPM_Am_Hook1@6s_Hook2@18s", hooks=2, project=True):
        wav, mp3 = os.path.join(S.BEATS_DIR, "x.wav"), os.path.join(S.BEATS_DIR, name + ".mp3")
        A.soundfile.write(wav, self.mix * 0.5, A.SR)
        with mock.patch.dict(S._sp.CFG, {"artist": "Somebody", "album": "First Album"}):
            subprocess.run([A.FFMPEG, "-y", "-v", "error", "-i", wav, *S._beat_tags("trap", "Am", 120, "made here"), *S.MP3_ARGS, mp3], check=True)
        os.remove(wav)
        if project:
            S._save_project(name, song(hooks), {"kit": "x"})
        return mp3

    def change(self, mp3, words):
        r = S.revise_track(os.path.basename(mp3), words)
        self.assertIn("SUCCESS", r)
        return re.search(r"(?m)^file: (.+)$", r).group(1), r

    def test_tags_and_original_stay(self):
        mp3 = self.beat()
        before = open(mp3, "rb").read()
        out, r = self.change(mp3, "make it darker")
        self.assertEqual(open(mp3, "rb").read(), before)
        a, b = tags(mp3), tags(out)
        for k in ("title", "artist", "album_artist", "album", "genre", "TBPM", "TKEY", "encoded_by", "comment"):
            self.assertTrue(a.get(k), k)
            self.assertEqual(a[k], b.get(k), k)
        self.assertIn(f"original kept: {mp3}", r)
        self.assertIn("hook_sections: 0:06-0:12 and 0:18-0:24", r)
        x, y = A.decode(mp3), A.decode(out)
        self.assertLess((A.band(y, 5000, 9000) - A.band(y, 200, 400)) - (A.band(x, 5000, 9000) - A.band(x, 200, 400)), -1.2)

    def test_every_hook_gets_bigger(self):
        mp3 = self.beat("Trap_120BPM_Am_Hook1@4s_Hook2@12s", hooks=3)
        out, r = self.change(mp3, "bigger hooks a lot")
        x, y = A.decode(mp3), A.decode(out)
        lift = [A.db(y[int(s * A.SR):int((s + 3) * A.SR)]) - A.db(x[int(s * A.SR):int((s + 3) * A.SR)]) for s in (0.5, 4.5, 8.5, 12.5, 16.5, 20.5)]
        for i in (1, 3, 5):
            self.assertGreater(lift[i] - lift[i - 1], 2.5, lift)
        self.assertIn("3 hooks hit harder", r)

    def test_one_hook_and_no_hook(self):
        out, _ = self.change(self.beat("Trap_120BPM_Am_Hook1@12s", hooks=1), "bigger hooks")
        self.assertEqual(S._load_project(os.path.basename(out))["quick"][0]["hooks"], [[12.0, 24.0]])
        mp3 = self.beat("Trap_120BPM_Am_NoHook", hooks=0)
        r = S.revise_track(os.path.basename(mp3), "bigger hooks")
        self.assertRegex(r, r"ERROR: This beat has no hook.*Pick another change")
        out, r = self.change(mp3, "darker, bigger hooks")
        self.assertIn("no hook, so", r)
        self.assertEqual(S._load_project(os.path.basename(out))["quick"][0]["do"], {"dark": 1.0})
        self.change(mp3, "emptier verses")

    def test_beat_without_a_project(self):
        mp3 = self.beat("Trap_120BPM_Am_Hook1@12s", project=False)
        out, r = self.change(mp3, "bigger hooks")
        self.assertEqual(tags(out)["TBPM"], "120")
        self.assertIsNone(S._load_project(os.path.basename(out)))
        os.makedirs(os.path.join(S.LOG_DIR, "sessions"), exist_ok=True)
        rep = os.path.join(S.LOG_DIR, "sessions", "Trap_120BPM_Am_Hook1@4s_Hook2@12s.txt")
        with open(rep, "w", encoding="utf-8") as fh:
            fh.write("x\nhook_sections: 0:04-0:08 and 0:12-0:16 and 0:20-0:24\n")
        self.addCleanup(os.remove, rep)
        self.assertEqual(len(S._hook_places("Trap_120BPM_Am_Hook1@4s_Hook2@12s", mp3)), 3)

    def test_changes_add_up_and_the_mixer_knows(self):
        one, _ = self.change(self.beat(), "more bass a lot")
        two, _ = self.change(one, "a little darker, louder")
        pj = S._load_project(os.path.basename(two))
        self.assertEqual([list(x["do"]) for x in pj["quick"]], [["bass_up"], ["dark", "louder"]])
        self.assertEqual(pj["from"], os.path.splitext(os.path.basename(one))[0])
        i = S.mixer_info(os.path.basename(two))
        self.assertTrue(i["ok"])
        self.assertEqual(i["quick"], [["More bass", 2.0], ["Darker", 0.5], ["Louder", 1.0]])
        got = {}
        with mock.patch.object(S, "_composed_beat", lambda *a, **k: got.update(k["project"]) or {"ev": {"verdict": "ok"}, "bpm": 120, "key": "Am", "text": ""}):
            S.edit_beat(os.path.basename(two), {"volume": {"kick": -2}})
        self.assertEqual(got["quick"], pj["quick"])

    def test_the_new_master_gets_the_same_changes(self):
        """What the Mixer does after mastering lands where the quick change itself landed."""
        mp3 = self.beat()
        out, _ = self.change(mp3, "a lot more bass, bigger hooks, punchier drums, wider")
        d = S.tempfile.mkdtemp()
        w, m = os.path.join(d, "m.wav"), os.path.join(d, "new.mp3")
        A.soundfile.write(w, self.mix * 0.5, A.SR)
        S._ADAPT.clear()
        S._quick_on_master(m, w, S._load_project(os.path.basename(out))["quick"], S._beat_tags("trap", "Am", 120, "x"))
        a, b, c = A.decode(out), A.decode(m), A.soundfile.read(w)[0]
        for lo, hi in ((40, 80), (200, 400), (3000, 5000), (6000, 12000)):
            self.assertAlmostEqual(A.band(a, lo, hi), A.band(b, lo, hi), delta=0.5)
        self.assertAlmostEqual(A.db(b), A.db(c) + S._ADAPT["master_cut"], delta=0.3)
        self.assertEqual(tags(m)["TKEY"], "Am")
        S._ADAPT.clear()

    def test_changed_stems_add_up_to_the_changed_mix(self):
        steps = [{"do": {"bass_up": 2.0, "punch": 1.0, "wide": 1.0, "hooks": 1.0, "pocket": 1.0, "louder": 1.0}, "hooks": [[6.0, 12.0], [18.0, 24.0]]}, {"do": {"bright": 2.0}, "hooks": []}]
        out = {"parts": dict(self.parts), "mix": self.mix}
        S._quick_parts(out, steps, 0.56)
        self.assertEqual(len(out["mix"]), len(self.mix))
        self.assertLess(float(abs(sum(out["parts"].values()) - out["mix"]).max()), 0.002)
        self.assertLess(float(abs(out["mix"]).max()) * 0.56, 1.0)
        self.assertGreater(A.band(out["mix"], 40, 80) - A.band(self.mix, 40, 80), 1.0)

    def test_bad_steps_are_left_out(self):
        self.assertEqual(S._quick_steps([{"do": {"dark": 1, "rm -rf": 1, "wide": 99}}, 5, {"do": None}, {"do": {"dark": "x"}}]), [{"do": {"dark": 1.0}, "hooks": []}])
        self.assertEqual(S._quick_steps(None), [])

    def test_a_beat_without_changes_is_stored_as_before(self):
        S._save_project("Plain", song(), {"kit": "x"})
        self.assertEqual(set(S._load_project("Plain")), {"v", "S", "var", "grade", "t"})

    def test_louder_never_turns_a_loud_beat_down(self):
        self.assertEqual(S._quick_level({"louder": 1.0}, -8.0), -8.0)
        self.assertEqual(S._quick_level({"louder": 2.0}, -14.0), -12.0)
        self.assertEqual(S._quick_level({"quieter": 1.0}, -14.0), -15.5)


if __name__ == "__main__":
    unittest.main()
