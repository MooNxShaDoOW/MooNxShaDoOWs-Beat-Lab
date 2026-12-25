"""What the window shows and what the studio does belong together: every button has its route, every Mixer choice is one the composer knows and
obeys, and a change is never lost. The small JavaScript checks need Node and are skipped where it isn't installed."""
import json
import os
import re
import shutil
import subprocess
import threading
import unittest

import _setup
import composer as C
import instruments as I
import studio_mcp as M

UI = os.path.join(_setup.STUDIO, "app", "ui")
AV = sorted(set(I.SPECS) | set(I.SYNTHS))
NODE = shutil.which("node")


def ui(name):
    with open(os.path.join(UI, name), encoding="utf-8") as fh:
        return fh.read().replace("\r\n", "\n")


def make(genre, seed, prefs, style="", variety=41):
    return C.compose(genre, None, None, seed, "", None, 170.0, AV, prefs=prefs, recent=[], style=style, variety=variety)


def fast_hats(S):
    t = sorted(d[0] for d in S.drums if d[1] == "hat")
    return sum(1 for a, b in zip(t, t[1:]) if 0.004 < b - a < S.bar_s / 16 * 0.8)


class ButtonsAndRoutes(unittest.TestCase):
    def test_every_call_has_a_route(self):
        with open(os.path.join(_setup.STUDIO, "app", "studio_app.py"), encoding="utf-8") as fh:
            app = fh.read()
        for f in sorted(x for x in os.listdir(UI) if x.endswith(".js")):
            for p in set(re.findall(r"/api/[a-z_]+(?:/[a-z_]+)*", ui(f))):
                known = f'"{p}"' in app or (p.startswith("/api/mine/") and f'"{p.rsplit("/", 1)[-1]}"' in app)
                self.assertTrue(known, f"{f} calls {p}")

    def test_the_mixer_offers_what_the_composer_knows(self):
        js = ui("mixer.js")
        lists = {n: re.findall(r'\["(\w+)", "', b) for n, b in re.findall(r"const (MX_LVL|ONOFF|MX_SND_\w+) = (\[\[.*?\]\]);", js)}
        shown = {}
        for key, rest in re.findall(r'\n    \["(\w+)", "[^"]*", "(?:[^"\\]|\\.)*", (.*)', js):
            own = re.match(r"\[\[.*?\]\]", rest)
            shown[key] = re.findall(r'\["(\w+)", "', own.group(0)) if own else lists.get(re.match(r"\w+", rest).group(0), [])
        self.assertGreater(len(shown), 15)
        for key, values in shown.items():
            self.assertIn(key, C.FEEL_OPTS)
            self.assertEqual(set(values), set(C.FEEL_OPTS[key]), key)

    def test_the_request_is_understood(self):
        S = _setup.studio()
        import genre_instruments as gi
        for g in C.GENRES:
            for i in list(gi.GENRE_INSTRUMENTS.get(g, []))[:6]:
                r = S._route(f"make a dark {g} beat with {i}, 97 bpm, in C#m, hook early, best quality")
                a = r["args"]
                self.assertEqual((r["mode"], a.get("genre"), a.get("bpm"), a.get("musical_key"), a.get("quality")), ("beat", g, 97, "C# minor", "best"), (g, i))
                self.assertIn(i, a["prompt_tags"])


class MixerFile(unittest.TestCase):
    def setUp(self):
        self.S = _setup.studio()
        self.S.mixer_settings(reset="all")
        self.addCleanup(self.S.mixer_settings, reset="all")

    def test_saves_at_the_same_time(self):
        wrong = []

        def one(g, n):
            try:
                self.S.mixer_settings(update={"genre": g, "rules": {"hooks": n}})
            except Exception as e:
                wrong.append(repr(e))
        for n in range(1, 5):
            jobs = [threading.Thread(target=one, args=(g, n)) for g in C.GENRES]
            [j.start() for j in jobs]
            [j.join() for j in jobs]
            with open(C.prefs_file(), encoding="utf-8") as fh:
                d = json.load(fh)
            self.assertEqual({g: d["genres"][g]["rules"]["hooks"] for g in C.GENRES}, {g: n for g in C.GENRES})
        self.assertEqual(wrong, [])

    def test_a_damaged_file_never_blocks_the_mixer(self):
        for text in ("[]", "null", "", '{"genres": [', '{"genres": []}', '{"all": 3, "genres": {"trap": "x", "pop": {"rules": {"hooks": 2}}}}'):
            with open(C.prefs_file(), "w", encoding="utf-8") as fh:
                fh.write(text)
            d = self.S.mixer_settings(update={"genre": "trap", "feel": {"swing": "heavy"}})
            self.assertEqual(d["genres"]["trap"], {"feel": {"swing": "heavy"}}, text)
        self.assertEqual(d["genres"]["pop"], {"rules": {"hooks": 2}})

    def test_only_real_settings_are_saved(self):
        with self.assertRaises(ValueError):
            self.S.mixer_settings(update={"genre": "polka", "rules": {"hooks": 2}})
        d = self.S.mixer_settings(update={"genre": "trap", "feel": "x", "rules": 5, "inst": [], "mute": ["lead"]})
        self.assertEqual(d["genres"]["trap"], {"mute": ["lead"]})


class TheMixerWins(unittest.TestCase):
    def test_hat_rolls_on_where_the_genre_or_style_has_none(self):
        on = {"feel": {"hat_rolls": "on"}}
        for g, st in (("pop", ""), ("trap", "detroit"), ("trap", "jersey club")):
            with_, without = (sum(fast_hats(make(g, s, p, st)) for s in range(1, 6)) for p in (on, {}))
            self.assertGreater(with_, without + 40, (g, st))
        self.assertLess(fast_hats(make("pop", 3, on, variety=40)), 10)       # (an older beat stays the way it was made)

    def test_always_means_always(self):
        for g, role, inst in (("drill", "lead", "piano"), ("drill", "arp", "strings"), ("lo-fi", "lead", "strings"), ("hip hop", "pad", "piano"), ("pop", "counter", "strings")):
            for s in range(1, 9):
                self.assertEqual(make(g, s, {"inst": {role: {inst: 100}}}).inst.get(role), inst, (g, role, s))


class TheDrive(unittest.TestCase):
    def test_a_dirty_808_has_more_overtones(self):
        import maker_808 as M8
        import numpy as np

        def overtones(d):
            y = M8.note(d, 31, 1.0)[13230:]                                      # a 49 Hz note, after its pitch drop
            x, f = np.abs(np.fft.rfft(y)) ** 2, np.fft.rfftfreq(len(y), 1 / 44100)
            return 10 * np.log10(x[f > 85].sum() / x[(f > 25) & (f < 65)].sum())
        for g in ("trap", "drill", "phonk", "plugg"):
            for seed in range(5):
                d = M8.design(g, seed)
                c, n, h = (overtones(M8.driven(d, k)) for k in ("clean", "normal", "dirty"))
                self.assertLess(c, n + 0.2, (g, d["name"]))                    # (a round one is clean already)
                self.assertLess(n + 0.7, h, (g, d["name"]))

    def test_older_beats_keep_theirs(self):
        for v in (40, 41):
            a, b = (make("trap", 77, {"feel": {"drive": k}}, variety=v).design["bass808"] for k in ("clean", "dirty"))
            self.assertEqual(a == b, v == 40)


class NoRoomToSave(unittest.TestCase):
    """A write-protected beats folder or a full disk is said at once, in plain words, before any work."""

    def refused(self, why):
        from unittest import mock
        with mock.patch.object(M, "_composed_beat_run", side_effect=AssertionError("it started anyway")):
            for out in (M.generate_Instrumental_Track(genre="trap"), M._vocal_remix_core("song.mp3", "whistle lead, talk box", "", 1, "swap")):
                self.assertIn("ERROR: Nothing was made", out)
                self.assertIn(why, out)
                self.assertNotIn("Traceback", out)

    def test_a_folder_that_refuses_files(self):
        from unittest import mock
        with mock.patch.object(M, "open", create=True, side_effect=PermissionError(13, "denied")):
            self.refused("can't save in the beats folder")

    @unittest.skipUnless(os.name == "nt", "Windows folder rights")
    def test_a_folder_windows_really_protects(self):
        import time
        from unittest import mock
        d = os.path.join(_setup._TMP, "protected")
        os.makedirs(d, exist_ok=True)
        if subprocess.run(["icacls", d, "/deny", "*S-1-1-0:(WD,AD)"], capture_output=True).returncode:
            self.skipTest("the rights can't be set here")
        try:
            with mock.patch.object(M, "BEATS_DIR", d):
                t0 = time.time()
                self.refused("can't save in the beats folder")
                self.assertLess(time.time() - t0, 10)
        finally:
            subprocess.run(["icacls", d, "/remove:d", "*S-1-1-0"], capture_output=True)

    def test_a_full_disk(self):
        import types
        from unittest import mock
        with mock.patch.object(M.shutil, "disk_usage", return_value=types.SimpleNamespace(free=2e8)):
            self.refused("the disk is almost full")

    def test_a_good_folder_is_left_clean(self):
        before = set(os.listdir(M.BEATS_DIR)) if os.path.isdir(M.BEATS_DIR) else set()
        self.assertEqual(M._folder_trouble(), "")
        self.assertEqual(set(os.listdir(M.BEATS_DIR)), before)

    def test_a_stop_is_not_called_done(self):
        # the window looks for the word at the start of any line: the studio's own first line stands above it
        self.assertNotIn("/^STOPPED/.test", ui("app.js"))
        self.assertEqual(ui("app.js").count("/^STOPPED/m.test"), 2)

    def test_the_card_knows_it_is_an_error(self):
        # the first line says what the studio understood, the error comes after it
        import sys
        from unittest import mock
        with mock.patch.object(sys, "path", [os.path.join(_setup.STUDIO, "app")] + sys.path):
            import studio_app as APP
        self.assertTrue(APP.parse_result("studio understood: beat\nERROR: Nothing was made")["error"])
        self.assertFalse(APP.parse_result("studio understood: beat\nSTOPPED: the beat was stopped")["error"])


class FirstStart(unittest.TestCase):
    def test_new_sounds_are_heard_without_a_restart(self):
        import sample_library
        import types
        from unittest import mock
        d = os.path.join(_setup._TMP, "first_start")
        lib = sample_library.Library(d)
        pack = types.SimpleNamespace(zones=[{"file": os.path.join(d, "_packs", "a_C4.wav")}])
        half = types.SimpleNamespace(zones=[{"file": os.path.join(d, "studio_built", "synth_bell", "b_C4.wav")}])
        with mock.patch.dict(I._POOL, {("bell", d): half, ("choir", d): None, ("guitar", d): pack}):
            with mock.patch("studio_synth.build", return_value=0):
                lib.ensure_built()
            self.assertIn(("choir", d), I._POOL)
            with mock.patch("studio_synth.build", return_value=3):
                lib.ensure_built()
            self.assertEqual([k for k in I._POOL if k[1] == d], [("guitar", d)])


@unittest.skipUnless(NODE, "Node isn't installed")
class TheWindow(unittest.TestCase):
    def run_js(self, code):
        r = subprocess.run([NODE, "-e", code], capture_output=True, text=True, encoding="utf-8", timeout=60)
        self.assertEqual(r.returncode, 0, r.stderr[-800:])
        return json.loads(r.stdout)

    def part(self, name, a, b):
        t = ui(name)
        return t[t.index(a):t.index(b, t.index(a))]

    def test_a_change_survives_switching_the_genre(self):
        code = """const sent = [], $ = () => null, toast = () => {}, mxL = s => s, mxDraw = () => {}, mxLoadBeat = () => {}; let file = {genres: {}};
const MX = {genre: "trap", cfg: {genres: {}}, tab: "genre"};
const api = async (p, d) => { await new Promise(r => setTimeout(r, 20));
  if (p.endsWith("/save")) { sent.push(d.genre); file.genres[d.genre] = {feel: d.feel}; }
  return {ok: true, settings: JSON.parse(JSON.stringify(file))}; };
""" + self.part("mixer.js", "function mxTarget()", "\n}\n") + "\n}\n" + self.part("mixer.js", "async function mxLoad()", "async function mxLoadBeat") \
            + self.part("mixer.js", "function mxSave()", "function mxWire") + """
(async () => { mxTarget().feel = {swing: "heavy"}; mxSave(); MX.genre = "drill"; await mxLoad();
  mxTarget().feel = {tone: "dark"}; mxSave(); const p = mxFlush(); mxTarget().feel = {tone: "dark", space: "big"}; mxSave(); await p; await mxFlush();
  console.log(JSON.stringify({sent, file, shown: MX.cfg})); })();"""
        r = self.run_js(code)
        want = {"trap": {"feel": {"swing": "heavy"}}, "drill": {"feel": {"tone": "dark", "space": "big"}}}
        self.assertEqual(r["file"]["genres"], want)
        self.assertEqual(r["shown"]["genres"], want)
        self.assertEqual(r["sent"], ["trap", "drill", "drill"])

    def test_a_refused_request_leaves_the_running_job_on_screen(self):
        code = "let origin; const toast = () => {}, poll = () => {}, $ = () => ({classList: {add() {}}}); let ok = false; const api = async () => ({ok, why: 'busy'});\n" \
            + self.part("app.js", 'let origin = "create"', "$(\"#stop\")").replace('let origin = "create", BUSY = false;', 'origin = "create";') \
            + "\n(async () => { await run('is everything ok?', 'health'); const a = origin; ok = true; await run('is everything ok?', 'health'); console.log(JSON.stringify([a, origin])); })();"
        self.assertEqual(self.run_js(code), ["create", "health"])


class SmallThings(unittest.TestCase):
    def test_the_first_window_cannot_be_clicked_away(self):
        line = next(x for x in ui("app.js").split("\n") if x.startswith('$("#modal").onclick'))
        self.assertIn('contains("locked")', line)

    def test_the_queue_removes_the_request_that_was_clicked(self):
        self.assertIn("remove_text: q[+b.dataset.qi]", ui("app.js"))

    def test_switching_the_task_keeps_its_own_limit(self):
        self.assertRegex(ui("builder.js"), r'B\.instr = B\.instr\.slice\(0, a === "swap" \? LIMITS\.instrSwap')


if __name__ == "__main__":
    unittest.main()
