"""26 Dec 2026: the uninstaller keeps what the user made - his beats folder wherever Settings put it, his own sounds, his taste -
and with "My beats" ticked it takes only what the Beat Lab made there, never another file.

Nothing real is ever touched: every test builds a small pretend studio in a temporary folder. The helper .bat does run, but only
after every path in it was seen to lie inside that folder; the shortcuts, the registry and the AI models are left out."""
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import types
import unittest
from unittest import mock

import _setup  # noqa: F401
import uninstall as U

RUN = subprocess.run
BEAT = "Trap_140BPM_Dm_Hook1@30s_Hook2@90s"
OURS = [BEAT + ".mp3", BEAT + "_mix.mp3", BEAT + "_mix_062125.mp3", "LoFi_82BPM_F#_NoHook_rev.mp3", "RB_80BPM_A#m_Hook1@30s.mp3",
        "Song_Drill_Remix.mp3", "Song_Drill_Remix_v2.mp3", "My-Song_ArabicRock_Remix_s60_alt_rev_101112.mp3", BEAT + ".mp3.tagging.mp3",
        BEAT + ".mp3.4711.beatlab-part",
        "Mixer Settings/evening.json", f"Lyrics/{BEAT}.json", f"stems/{BEAT}/drums.mp3", "stems/Song_Drill_Remix/vocals.wav",
        f"parts/{BEAT}/melody_all.wav", f"Pro Exports/{BEAT}/Read me.txt", f"Pro Exports/{BEAT} (2)/140BPM Dm - Master.wav",
        f"Pro Exports/{BEAT}/140BPM Dm - Unmastered mix.wav", f"Pro Exports/{BEAT}/Stems/07 Bass (moog bass) - 140BPM Dm.wav",
        f"Pro Exports/{BEAT}/MIDI/00 Full beat - 140BPM Dm.mid",
        f"Pro Exports/{BEAT}/Ready to send/Night Drive - 140BPM Dm.mp3", f"Pro Exports/{BEAT}/Ready to send/Night Drive - 140BPM Dm (no tag).wav",
        f"Pro Exports/{BEAT}/Ready to send/Cover.jpg", "Pro Exports/Song_Drill_Remix/Ready to send/Song - Remix (louder).mp3", f"benchmark/20261216_2344/01_{BEAT}.mp3",
        "benchmark/20261216_2344/SCORECARD.txt", "benchmark/20261216_2344/MY_SCORES.txt"]
FOREIGN = ["Artist - Song.mp3", "Artist - Song (Remix).mp3", "song_140BPM.mp3", BEAT + " my vocals.mp3", BEAT + "_vocals.mp3", BEAT + ".wav",
           "Family videos/beach.mp4", "Lyrics/my poem.txt", "Lyrics/Artist - Song.json", f"stems/{BEAT}/my take.wav", "stems/Another song/drums.wav",
           f"parts/{BEAT}/notes.txt", f"Pro Exports/{BEAT}/my project.flp", f"Pro Exports/{BEAT}/Stems/my guitar.wav", f"Pro Exports/{BEAT}/Ready to send/my vocals.mp3", "Mixer Settings/desk.png",
           "benchmark/readme.txt", "Backup/" + BEAT + ".mp3"]
PROGRAM = ["uninstall.py", "studio_config.example.json", "INSTALLED.txt", "studio_parts/01_helpers.py", ".venv/Scripts/python.exe",
           "app/ui/app.js", "samples/studio_built/piano/C4.wav", "samples/signature.json", "models/ear.bin", "work/cache.bin"]
MINE = ["samples/_mine/sounds.json", "samples/_mine/my_flute/my_flute_C4.wav", "samples/producer_tag/my_tag.wav"]


def put(root, *names):
    for n in names:
        p = os.path.join(root, n)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w", encoding="utf-8") as fh:
            fh.write("x")


def files(root):
    """Every file below root, links not followed."""
    out = set()
    for r, ds, fs in os.walk(root):
        ds[:] = [d for d in ds if not U._is_link(os.path.join(r, d))] if hasattr(U, "_is_link") else ds
        out |= {os.path.relpath(os.path.join(r, f), root).replace("\\", "/") for f in fs}
    return out


@unittest.skipUnless(os.name == "nt", "the uninstaller is for Windows")
class Base(unittest.TestCase):
    TOP = "Beat Lab"

    def setUp(self):
        self.root = os.path.realpath(tempfile.mkdtemp(prefix="fake_"))
        self.addCleanup(shutil.rmtree, self.root, ignore_errors=True)
        self.top = os.path.join(self.root, self.TOP)
        self.st = os.path.join(self.top, "studio")
        put(self.top, "Setup.bat", "README.md", ".github/x.yml")
        put(self.st, *PROGRAM)
        put(self.st, *MINE)
        put(self.st, "logs/calibration.json")
        shutil.copy(os.path.join(_setup.STUDIO, "studio_paths.py"), self.st)
        self.asked, self.opened = [], []

    def at(self, *p):
        return os.path.join(self.root, *p)

    def config(self, **k):
        with open(os.path.join(self.st, "studio_config.json"), "w", encoding="utf-8") as fh:
            json.dump(k, fh)

    def settings(self, folder):
        with open(os.path.join(self.st, "app", "app_settings.json"), "w", encoding="utf-8") as fh:
            json.dump({"nickname": "N", "beats_dir": folder}, fh)

    def clean(self):
        """The environment of a normal PC (the other tests' own data folder is not in it)."""
        return mock.patch.dict(os.environ, {k: v for k, v in os.environ.items() if k not in ("BEATLAB_DATA", "BEATS_DIR")}, clear=True)

    def go(self, beats=False, taste=False, sounds=False):
        """Presses Uninstall in the pretend studio and lets the helper really work - inside the temporary folder only."""
        v = lambda x: types.SimpleNamespace(get=lambda: x)
        me = types.SimpleNamespace(v_beats=v(beats), v_taste=v(taste), v_sounds=v(sounds), v_models=v(False), destroy=lambda: None)
        tmp = tempfile.mkdtemp(prefix="helper 5% & ^ ! \u00e9_")   # a user name can look like this
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        path, mod = list(sys.path), sys.modules.pop("studio_paths", None)
        try:
            with self.clean(), mock.patch.object(U, "S", self.st), mock.patch.object(U, "shortcuts", lambda: []), \
                    mock.patch.object(U, "user_models", lambda: []), mock.patch.object(U, "unregister", lambda: None), \
                    mock.patch.object(U.messagebox, "askyesno", lambda t, m, **k: self.asked.append(m) or True), \
                    mock.patch.object(tempfile, "tempdir", tmp), mock.patch.object(subprocess, "Popen") as start:
                U.Uninstall.go(me)
        finally:
            sys.path[:] = path
            sys.modules.pop("studio_paths", None)
            if mod is not None:
                sys.modules["studio_paths"] = mod
        self.assertEqual(start.call_count, 1)
        for n in os.listdir(tmp):
            with open(os.path.join(tmp, n), "rb") as fh:
                raw = fh.read()
            self.assertEqual(raw.count(b"\n"), raw.count(b"\r\n"), "Windows line ends")
            text = raw.decode("utf-8")
            for p in re.findall(r'(?:[A-Za-z]:|\\)\\[^"|\r\n]*', text):          # before anything runs: only the pretend studio
                self.assertTrue(os.path.normcase(p.replace("%%", "%") + os.sep).startswith(os.path.normcase(self.root) + os.sep), p)
            with open(os.path.join(tmp, n), "wb") as fh:
                fh.write(text.replace('start "" explorer', "echo OPENED").encode("utf-8"))
        self.assertEqual(start.call_args[1]["cwd"], tmp)
        r = RUN(start.call_args[0][0], cwd=tmp, stdin=subprocess.DEVNULL, capture_output=True, timeout=300,   # (only for a stuck helper: 3 s alone, 30 s on a very busy PC)
                creationflags=subprocess.CREATE_NO_WINDOW)
        self.out = r.stdout.decode("utf-8", "replace")
        self.opened = re.findall(r'OPENED "([^"\r\n]*)"', self.out)
        self.assertEqual(os.listdir(tmp), [], "the helper cleans up after itself")
        return files(self.root)

    def here(self, folder, names):
        rel = os.path.relpath(folder, self.root).replace("\\", "/")
        return {f"{rel}/{n}" for n in names}


class KeptUnlessTicked(Base):
    def kept(self, folder, also=()):
        """After a plain uninstall: this folder is whole, the user's sounds and taste are there, and nothing else is."""
        put(folder, *OURS, *FOREIGN)
        left = self.go()
        want = self.here(folder, OURS + FOREIGN) | self.here(self.st, MINE + ["logs/calibration.json"]) | set(also)
        self.assertEqual(left, want)

    def test_next_to_the_studio(self):
        self.config(beats_dir=os.path.join(self.top, "My Beats"))
        self.kept(os.path.join(self.top, "My Beats"))
        self.assertEqual(self.opened, [os.path.join(self.top, "My Beats")])

    def test_the_folder_picked_in_settings(self):
        self.config(beats_dir=os.path.join(self.top, "My Beats"))
        self.settings(os.path.join(self.st, "mybeats"))
        self.kept(os.path.join(self.st, "mybeats"))
        self.assertEqual(self.opened, [os.path.join(self.st, "mybeats")])

    def test_deep_inside_the_studio(self):
        self.settings(os.path.join(self.st, "work", "beats"))              # work\cache.bin beside it still goes
        self.kept(os.path.join(self.st, "work", "beats"))

    def test_from_the_config_deep_inside(self):
        self.config(beats_dir=os.path.join(self.st, "work", "beats"))
        self.kept(os.path.join(self.st, "work", "beats"))

    def test_other_letter_case_and_slashes(self):
        os.makedirs(os.path.join(self.st, "MyBeats"))
        self.settings(os.path.join(self.st, "MYBEATS").replace("\\", "/") + "/")
        self.kept(os.path.join(self.st, "MyBeats"))

    def test_inside_a_program_folder(self):
        self.settings(os.path.join(self.st, "samples", "beats"))
        self.kept(os.path.join(self.st, "samples", "beats"))

    def test_the_default_one_when_settings_point_elsewhere(self):
        put(os.path.join(self.st, "beats"), BEAT + ".mp3")
        self.settings(self.at("Music"))
        self.kept(self.at("Music"), self.here(self.st, ["beats/" + BEAT + ".mp3"]))

    def test_an_earlier_folder_that_still_holds_beats(self):
        put(os.path.join(self.st, "old ones", "2025"), BEAT + ".mp3")       # Settings name another one by now
        self.settings(self.at("Music"))
        self.kept(self.at("Music"), self.here(self.st, ["old ones/2025/" + BEAT + ".mp3"]))

    def test_through_a_junction(self):
        import _winapi
        os.makedirs(os.path.join(self.st, "work", "beats"))
        _winapi.CreateJunction(os.path.join(self.st, "work"), self.at("link"))
        self.settings(self.at("link", "beats"))
        self.kept(os.path.join(self.st, "work", "beats"))

    def test_the_studio_folder_itself(self):
        self.settings(self.st)
        put(self.st, *OURS, *FOREIGN)
        left = self.go()
        self.assertLessEqual(self.here(self.st, OURS + FOREIGN + MINE), left)
        self.assertFalse({n for n in left if n.endswith((".py", ".exe", "ear.bin"))})

    def test_a_folder_around_the_studio(self):
        self.settings(self.root)                                           # the program goes, the beats beside it stay
        put(self.root, *OURS, *FOREIGN)
        self.assertEqual(self.go(), set(OURS + FOREIGN) | self.here(self.st, MINE + ["logs/calibration.json"]))

    def test_damaged_settings_keep_more(self):
        for bad in ('{"beats_dir": "C:\\\\x', "[]", '{"beats_dir": 5}', ""):
            with self.subTest(bad):
                put(self.st, *PROGRAM)
                with open(os.path.join(self.st, "app", "app_settings.json"), "w") as fh:
                    fh.write(bad)
                put(os.path.join(self.st, "somewhere"), *FOREIGN)
                put(os.path.join(self.st, "models", "deep"), BEAT + ".mp3")
                left = self.go()
                self.assertLessEqual(self.here(self.st, ["somewhere/" + f for f in FOREIGN] + ["models/deep/" + BEAT + ".mp3"]), left)
                self.assertFalse({n for n in left if n.endswith((".py", ".exe", "ear.bin"))})
                self.assertIn("settings can't be read", self.asked[-1])

    def test_a_damaged_config_keeps_more(self):
        with open(os.path.join(self.st, "studio_config.json"), "w") as fh:
            fh.write("{")
        put(os.path.join(self.st, "somewhere"), *FOREIGN)
        self.assertLessEqual(self.here(self.st, ["somewhere/" + f for f in FOREIGN]), self.go())

    def test_settings_that_were_set_aside_as_damaged(self):
        self.settings("")                                                  # the app began a new file: it no longer names the folder
        put(self.st, "app/app_settings.json.damaged-20261226-101112")
        put(os.path.join(self.st, "somewhere"), *FOREIGN)
        self.assertLessEqual(self.here(self.st, ["somewhere/" + f for f in FOREIGN]), self.go())

    def test_taste_kept_elsewhere_in_the_studio(self):
        self.config(log_dir=os.path.join(self.st, "work", "taste"))
        put(self.st, "work/taste/calibration.json")
        self.assertIn("Beat Lab/studio/work/taste/calibration.json", self.go())


class OwnSounds(Base):
    def test_gone_only_when_ticked(self):
        left = self.go(beats=True, taste=True)
        self.assertEqual(left, self.here(self.st, MINE))
        self.assertIn("samples", os.listdir(self.st))
        put(self.top, "Setup.bat")
        self.assertEqual(self.go(beats=True, taste=True, sounds=True), set())
        self.assertFalse(os.path.exists(self.top))                         # nothing kept: the empty folders go too
        self.assertIn("OWN SOUNDS WILL BE DELETED", self.asked[-1])
        self.assertNotIn("OWN SOUNDS", self.asked[0])


class BeatsTicked(Base):
    def test_a_general_folder_keeps_every_other_file(self):
        music = self.at("Music")
        self.config(beats_dir=os.path.join(self.top, "My Beats"))
        self.settings(music)
        put(music, *OURS, *FOREIGN)
        put(os.path.join(self.top, "My Beats"), *OURS)
        left = self.go(beats=True)
        self.assertEqual(left, self.here(music, FOREIGN) | self.here(self.st, MINE + ["logs/calibration.json"]))
        self.assertFalse(os.path.exists(os.path.join(self.top, "My Beats")))
        self.assertIn(music, self.asked[0])                                # the question names each folder in full
        self.assertIn(os.path.join(self.top, "My Beats"), self.asked[0])
        self.assertIn("can't be undone", self.asked[0])

    def test_inside_the_studio(self):
        self.settings(os.path.join(self.st, "work", "beats"))
        put(os.path.join(self.st, "work", "beats"), *OURS)
        os.makedirs(os.path.join(self.st, "work", "beats", "generated"))   # an old empty folder is no reason to stay
        self.assertEqual(self.go(beats=True, taste=True, sounds=True), set())
        self.assertFalse(os.path.exists(self.top))

    def test_inside_the_studio_with_other_files(self):
        self.settings(os.path.join(self.st, "mybeats"))
        put(os.path.join(self.st, "mybeats"), *OURS, *FOREIGN)
        self.assertEqual(self.go(beats=True, taste=True, sounds=True), self.here(os.path.join(self.st, "mybeats"), FOREIGN))

    def test_a_hidden_or_write_protected_beat(self):
        self.settings(self.at("Music"))
        put(self.at("Music"), "song.mp3", *OURS[:2])
        for n in OURS[:2]:
            RUN(["attrib", "+h", "+r", os.path.join(self.at("Music"), n)], check=True)
        self.assertEqual(self.go(beats=True, taste=True, sounds=True), {"Music/song.mp3"})
        self.assertNotIn("still in use", self.out)

    def test_a_beat_that_is_still_open(self):
        self.settings(self.at("Music"))
        put(self.at("Music"), *OURS[:2])
        with open(os.path.join(self.at("Music"), OURS[0])):
            self.assertEqual(self.go(beats=True, taste=True, sounds=True), {"Music/" + OURS[0]})
        self.assertIn("still in use", self.out)

    def test_links_are_never_followed(self):
        import _winapi
        music, far = self.at("Music"), self.at("far")
        put(far, BEAT + ".mp3", "drums.mp3", f"{BEAT}/drums.mp3", "deep/x.txt")
        put(music, *OURS)
        shutil.rmtree(os.path.join(music, "stems"))
        for link in (os.path.join(music, "stems"), os.path.join(self.st, "models", "far"), os.path.join(self.st, "far"),
                     os.path.join(self.st, "beats")):
            _winapi.CreateJunction(far if not link.endswith("beats") else music, link)
        self.settings(music)
        left = self.go(beats=True, taste=True, sounds=True)
        self.assertEqual(left, self.here(far, [BEAT + ".mp3", "drums.mp3", f"{BEAT}/drums.mp3", "deep/x.txt"]))
        self.assertFalse(os.path.lexists(self.top))
        self.assertTrue(os.path.lexists(os.path.join(music, "stems")))     # his own link stays his

    def test_not_asked_about_when_not_ticked(self):
        self.go()
        self.assertNotIn("BEATS", self.asked[0])

    def test_very_many(self):
        names = [f"Trap_{100 + i // 100}BPM_Dm_Hook1@{i % 100}s.mp3" for i in range(3000)]
        put(self.at("Music"), "song.mp3", *names)
        self.settings(self.at("Music"))
        self.assertEqual(self.go(beats=True, taste=True, sounds=True), {"Music/song.mp3"})


class OddNames(Base):
    TOP = "100% %TEMP% & ^co^ ! it's (mine) \u0628\u064a\u062a \u97f3\u697d \u00e9 \U0001f3b9"

    def test_kept(self):
        folder = os.path.join(self.st, "my % & ^ ! beats' \u0625\u064a\u0642\u0627\u0639 \U0001f3b5")
        self.settings(folder)
        put(folder, *OURS, *FOREIGN)
        put(self.st, "%PATH% & more/a^b!c.bin", "\u0645\u0644\u0641 100%.py")
        self.assertEqual(self.go(), self.here(folder, OURS + FOREIGN) | self.here(self.st, MINE + ["logs/calibration.json"]))
        self.assertEqual(self.opened, [folder])

    def test_ticked(self):
        folder = self.at("M\u00fczik % & ^ ! \u0645\u0648\u0633\u064a\u0642\u0649")
        self.settings(folder)
        put(folder, *OURS, *FOREIGN)
        self.assertEqual(self.go(beats=True, taste=True, sounds=True), self.here(folder, FOREIGN))
        self.assertIn(folder, self.asked[0])


class TheChoice(Base):
    """plan() alone: it reads, answers with exact lists and changes nothing."""
    def plan(self, **k):
        with self.clean():
            return U.plan(self.st, self.top, **k)

    def test_it_changes_nothing(self):
        self.settings(self.at("Music"))
        put(self.at("Music"), *OURS, *FOREIGN)
        before = files(self.root)
        with mock.patch.object(subprocess, "Popen", side_effect=AssertionError), mock.patch("os.remove", side_effect=AssertionError), \
                mock.patch("os.makedirs", side_effect=AssertionError):
            a, b = self.plan(beats=True, taste=True, sounds=True), self.plan(beats=True, taste=True, sounds=True)
        self.assertEqual(a, b)
        self.assertEqual(files(self.root), before)
        self.assertEqual({os.path.relpath(p, self.at("Music")).replace("\\", "/") for p in a["made"]}, set(OURS))
        self.assertFalse([p for p in a["dirs"] if p.startswith(self.at("Music"))])     # never a whole folder of his

    def test_the_program_list_knows_the_program(self):
        """With damaged settings only what this list knows is removed, so a new kind of file must not be forgotten in it."""
        for n in os.listdir(_setup.STUDIO):
            if n not in ("beats", "studio_config.json.tmp"):
                self.assertTrue(U._program(os.path.join(_setup.STUDIO, n)), n)

    def test_it_agrees_with_the_studio(self):
        """The same folder studio_paths finds - it is read here again because that file can be damaged or changed by then."""
        for cfg in ({}, {"beats_dir": ""}, {"beats_dir": self.at("A")}):
            for env in ({}, {"BEATS_DIR": self.at("B")}, {"BEATLAB_DATA": self.at("C")}):
                with self.subTest(cfg=cfg, env=env):
                    self.config(**cfg)
                    with self.clean(), mock.patch.dict(os.environ, env):
                        spec = importlib.util.spec_from_file_location("studio_paths_copy", os.path.join(self.st, "studio_paths.py"))
                        m = importlib.util.module_from_spec(spec)
                        spec.loader.exec_module(m)
                        known, logs, sure = U.kept_folders(self.st, self.top)
                    self.assertTrue(sure)
                    self.assertEqual(os.path.normcase(known[0]), os.path.normcase(m.BEATS_DIR))
                    self.assertIn(os.path.normcase(m.LOG_DIR), [os.path.normcase(x) for x in logs])

    def test_a_file_name_the_helper_cannot_write_is_kept(self):
        p = {"files": ["C:\\ok.py", "C:\\\ud800.py"], "links": [], "dirs": [], "empty": [], "show": ""}
        tmp = tempfile.mkdtemp()
        U.write_helper(p, tmp)
        with open(os.path.join(tmp, next(n for n in os.listdir(tmp) if n.endswith(".txt"))), encoding="utf-8") as fh:
            self.assertEqual(fh.read().split("\n"), ["F|C:\\ok.py", ""])


class TwoCopies(unittest.TestCase):
    def test_another_copy_keeps_its_shortcut(self):
        with tempfile.TemporaryDirectory() as d:
            f = os.path.join(d, "x.lnk")
            for mine, there in ((True, "C:\\Beat Lab\\studio\\app\\x.exe"), (True, "c:\\beat lab\\STUDIO\\app\\x.exe"),
                                (False, "D:\\Beat Lab\\studio\\app\\x.exe"), (False, "C:\\Beat Lab\\studio 2\\app\\x.exe")):
                for how in ("utf-16-le", "ascii"):
                    with open(f, "wb") as fh:
                        fh.write(b"L\0\0\0" + there.encode(how) + b"\0\0")
                    self.assertEqual(U._to_us(f, "C:\\Beat Lab\\studio"), mine, there)
        self.assertFalse(U._to_us("Z:\\nothing.lnk"))

    def test_another_copy_keeps_its_entry(self):
        import winreg
        for there, times in ((U.S, 1), ("Q:\\Other\\studio", 0)):
            with mock.patch.object(winreg, "OpenKey", mock.MagicMock()), mock.patch.object(winreg, "QueryValueEx", lambda *a: (there, 1)), \
                    mock.patch.object(winreg, "DeleteKey") as gone:
                U.unregister()
                self.assertEqual(gone.call_count, times)


if __name__ == "__main__":
    unittest.main()
