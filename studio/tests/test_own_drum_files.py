"""Your own drum files: what is taken and what is refused, where a hit starts and how loud it is, strokes that take turns, and that the drum plays
where the genre's drummer hits, in the editor, in the Mixer and in a finished beat. All sounds are made here."""
import copy
import json
import os
import random
import tempfile
import unittest
from unittest import mock

import numpy as np

import _setup
import composer as C
import in_place
import instruments as I
import my_sounds as M
import test_mixer_styles as TM
import test_my_sounds as T
import test_ui_works as W

SR = 44100
AV = sorted(set(I.SPECS) | set(I.SYNTHS))


def hit(f=None, secs=0.3, dies=14.0, level=0.5, before=0.0):
    """One stroke: a tone (or noise) that dies away, with silence before it."""
    t = np.arange(int(secs * SR)) / SR
    y = (np.sin(2 * np.pi * f * t + 1.0) if f else np.random.default_rng(4).uniform(-1, 1, len(t))) * np.exp(-t * dies)
    y = np.concatenate([np.zeros(int(before * SR)), y * level / np.abs(y).max()])
    return np.stack([y, y], 1).astype(np.float32)


def at(y, times, secs):
    """The sound y struck at each of these times."""
    out = np.zeros((int(secs * SR), 2), np.float32)
    for t in times:
        a = int(t * SR)
        out[a:a + len(y)] += y[:len(out) - a]
    return out


def loud(x):
    return in_place.strength(x, C._k_weight)


class Files(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.d, self.src = os.path.join(tmp.name, "samples"), os.path.join(tmp.name, "src")
        os.makedirs(self.src)

    def take(self, part, *sounds, name="Mine", **k):
        ps = []
        for i, x in enumerate(sounds):
            ps.append(os.path.join(self.src, f"{part}{i}.wav"))
            if isinstance(x, bytes):
                with open(ps[-1], "wb") as fh:
                    fh.write(x)
            else:
                T._write(ps[-1], x)
        return M.import_drum(self.d, ps, name, part, T._read, **k)

    def why(self, part, x):
        r = self.take(part, x)
        self.assertFalse(r["ok"])
        self.assertEqual(M.load(self.d)["sounds"], {}, "nothing half-made stays behind")
        self.assertFalse(os.path.isdir(os.path.join(self.d, M.MINE, "my_mine")))
        return r["files"][0]["problems"][0]


class Import(Files):
    def test_the_hit_starts_on_the_beat(self):
        noise = np.random.default_rng(1).standard_normal((int(.4 * SR), 2)) * .002   # the hiss of the room before the stick lands
        x = np.concatenate([noise.astype(np.float32), hit(200)])
        r = self.take("snare", x)
        self.assertTrue(r["ok"], r)
        y = M._strokes(self.d, r["id"])[0]
        self.assertLess(np.argmax(np.abs(y) > .3 * np.abs(y).max()) / SR, .004)
        self.assertLess(len(y) / SR, .35)

    def test_a_very_short_hit_is_fine_and_a_long_one_fades(self):
        self.assertTrue(self.take("hat", hit(9000, .03, 90))["ok"])
        r = self.take("rim", hit(700, 3.0, 2.0))
        y = M._strokes(self.d, r["id"])[0]
        self.assertAlmostEqual(len(y) / SR, M.RINGS["rim"], places=2)
        self.assertLess(np.abs(y[-20:]).max(), .01)

    def test_the_kits_own_level_and_no_clipping(self):
        kit = hit(level=.6)[:, 0]
        for level in (.02, .3, 1.0):
            r = self.take("snare", hit(level=level), loud=loud, like=[kit, kit * .9, kit * 1.1])
            y = M._strokes(self.d, r["id"])[0]
            self.assertAlmostEqual(loud(y), loud(kit), delta=.03 * loud(kit))
            self.assertLess(np.abs(y).max(), .99)
        r = self.take("snare", hit(3000, .02, 300), loud=loud, like=[hit(level=1.0)[:, 0]])   # a tick can't be that strong: as loud as it gets
        self.assertLessEqual(np.abs(M._strokes(self.d, r["id"])[0]).max(), .981)

    def test_a_dc_offset_and_opposite_sides(self):
        r = self.take("kick", np.clip(hit(60, before=.2) * .8 + .2, -1, 1))
        y = M._strokes(self.d, r["id"])[0]
        self.assertGreater(np.abs(y[: int(.05 * SR)]).max(), .8)
        self.assertLess(abs(float(y[-500:].mean())), .02)
        x = hit(200)
        x[:, 1] *= -1                                                          # silent in mono
        r = self.take("snare", x)
        self.assertGreater(np.abs(M._strokes(self.d, r["id"])[0]).max(), .5)

    def test_what_is_refused(self):
        self.assertEqual(self.why("kick", at(hit(60), (0, .5, 1, 1.5), 2)), M.LOOP)
        self.assertEqual(self.why("hat", at(hit(9000, .05, 60), np.arange(0, 2, .125), 2)), M.LOOP)
        song = at(hit(110, .5, 3), np.arange(0, 20, .25), 20) + at(hit(), np.arange(0, 20, .5), 20)
        self.assertEqual(self.why("kick", song), M.LOOP)
        self.assertEqual(self.why("snare", hit(220, 4, 0.0)), M.HELD)
        for x in (np.zeros((SR, 2), np.float32), np.zeros((0, 2), np.float32)):
            self.assertEqual(self.why("snare", x), "it is silent or too short")
        self.assertEqual(self.why("snare", b"RIFF, but not really"), "it can't be read")
        with mock.patch.object(M, "MAX_FILE_MB", .01):
            self.assertEqual(self.why("snare", hit()), "bigger than 60 MB")
        broken = hit()
        broken[5] = np.nan
        self.assertEqual(M._decoded(__file__, lambda p: broken), (None, "it can't be read"))
        self.assertFalse(M.import_drum(self.d, [__file__], "x", "kick", T._read)["ok"], "only audio files")
        self.assertFalse(self.take("cowbell", hit())["ok"])

    def test_what_is_one_hit(self):
        clap = at(hit(None, .02, 100), (0, .012, .025), .4) + at(hit(None, .3, 18), (.035,), .4)
        for part, x in (("clap", clap), ("kick", hit(45, 1.2, 3.5)), ("ohat", hit(None, 1.4, 3)), ("snare", at(hit(), (0, .04), .5))):
            self.assertTrue(self.take(part, x)["ok"], part)

    def test_a_good_file_next_to_a_bad_one(self):
        r = self.take("snare", hit(), b"nothing", hit(300), name="Two")
        self.assertEqual([f["ok"] for f in r["files"]], [True, False, True])
        self.assertEqual(M.load(self.d)["sounds"][r["id"]]["files"], 2)
        r = self.take("snare", *[hit(200 + 10 * i) for i in range(10)], name="Ten")
        self.assertEqual((M.load(self.d)["sounds"][r["id"]]["files"], len(r["warnings"])), (8, 1))

    def test_the_suggestion(self):
        for fn, part in (("Kick_01.wav", "kick"), ("BD808.wav", "kick"), ("OpenHat3.wav", "ohat"), ("hh_open_vl2.wav", "ohat"), ("HiHat Closed.wav", "hat"), ("CHH.wav", "hat"), ("snare_oh.wav", "snare"), ("OH 3.wav", "ohat"),
                         ("SNR-tight.wav", "snare"), ("Hand Clap.wav", "clap"), ("rimshot snare.wav", "rim"), ("Side Stick.wav", "rim"), ("what a sound.wav", ""), ("chapel.wav", "")):
            self.assertEqual(M.guess_drum(fn), part, fn)
        for x, part in ((hit(55, .5, 9), "kick"), (hit(12000, .05, 90) + hit(9000, .05, 90), "hat"), (hit(440, 1.5, 3), "")):
            self.assertEqual(M.guess_drum("sound.wav", x), part)
        self.assertEqual(M.guess_drum("kick loop.wav", at(hit(60), (0, .5, 1), 2)), "", "a loop is no drum, whatever its name says")


class LikeAnEditedDrum(Files):
    """Once it is in, everything treats it as a drum of his own."""
    def setUp(self):
        super().setUp()
        self.lib = T._FakeLib()
        self.id = self.take("snare", hit(2000), hit(5000))["id"]

    def test_recipe_rename_and_a_copy_of_its_own(self):
        a = M.drum_strokes(self.id, self.d, self.lib)
        self.assertEqual(len(a), 2)
        r = M.save_drum(self.d, "snare", self.id, "Lower", {"pitch": -12}, sid=self.id)
        self.assertEqual((r["ok"], r["id"]), (True, self.id))
        b = M.drum_strokes(self.id, self.d, self.lib)
        self.assertGreater(len(b[1]), 1.9 * len(a[1]))
        self.assertEqual(len(M.drum_hits(self.d, self.lib, "snare", self.id, {"vary": 0})), 1, "every hit the same")
        two = M.save_drum(self.d, "snare", self.id, "Another", {})["id"]
        self.assertNotEqual(two, self.id)
        self.assertTrue(M.remove(self.d, self.id)["ok"])
        self.assertIsNone(M.drum_hit(self.id, self.d, self.lib))
        self.assertEqual(len(M.drum_strokes(two, self.d, self.lib)), 2, "it has its own files")
        self.assertTrue(os.listdir(os.path.join(self.d, M.MINE, "_to_delete")), "moved, not deleted")
        self.assertFalse(M.save_drum(self.d, "kick", two, "x", {})["ok"], "a snare is no kick")
        self.assertFalse(M.save_drum(self.d, "snare", "my_gone", "x", {})["ok"])
        kit = M.save_drum(self.d, "snare", "hard", "Kit", {}, sid=two)["id"]
        self.assertNotEqual(kit, two, "his recording never turns into a kit's drum")

    def test_the_recording_is_played_and_a_layer_fits(self):
        a = M.drum_hit(self.id, self.d, self.lib)
        P = np.abs(np.fft.rfft(a))
        self.assertAlmostEqual(np.argmax(P) * SR / len(a), 2000, delta=20)
        b = M.drum_hits(self.d, self.lib, "snare", self.id, {"layer": .5, "layer_kit": "hard"})[0]
        self.assertFalse(np.allclose(a[:4000], b[:4000]))

    def test_missing_files_are_a_missing_drum(self):
        for f in os.listdir(os.path.join(self.d, M.MINE, self.id)):
            with open(os.path.join(self.d, M.MINE, self.id, f), "wb") as fh:
                fh.write(b"RIFF")
        M.rename(self.d, self.id, "Again")
        self.assertIsNone(M.drum_hit(self.id, self.d, self.lib))


class InABeat(Files):
    def setUp(self):
        super().setUp()
        self.lib = T._FakeLib()
        self.lib.built = self.src                                              # (no cymbals there)

    def beat(self, inst, genre="trap", drums=None):
        S = C.compose(genre, None, None, 5, "", None, 60.0, AV, prefs={"inst": inst} if inst else {}, recent=[])
        if drums:
            S.drums, S.duration, S.notes = drums, 12.0, {p: [] for p in S.notes}   # (these hits alone, a few seconds)
        return S

    def play(self, S):
        random.seed(1)
        with mock.patch.object(I, "get", lambda *a, **k: None):
            return C.render(S, self.d, self.lib, {"kit": "hard", "808": "warm"})

    @staticmethod
    def band(x, t, f, secs=.03):
        s = x[int(t * SR):int((t + secs) * SR)].mean(1)
        return float(np.abs(np.dot(s * np.hanning(len(s)), np.exp(-2j * np.pi * f * np.arange(len(s)) / SR))))

    def test_it_plays_where_the_drummer_hits(self):
        sid = self.take("snare", hit(2900, .12, 40))["id"]
        S, plain = self.beat({"snare": {sid: 100}}), self.beat(None)
        self.assertEqual((S.drums, S.notes), (plain.drums, plain.notes), "the same drummer")
        with_, without = self.play(S), self.play(plain)
        self.assertEqual((S.own_drums, plain.own_drums), ({"snare": sid}, {}))
        self.assertIn("snare: Mine", with_["used"]["your drums"])
        hits = [t for t, p, v in S.drums if p == "snare" and v > .6]
        self.assertGreater(len(hits), 8)
        for t in hits:
            self.assertGreater(self.band(with_["drums"], t, 2900), 3 * self.band(with_["drums"], t - .04, 2900), t)
            self.assertGreater(self.band(with_["drums"], t, 2900), 3 * self.band(without["drums"], t, 2900), t)

    def test_strokes_take_turns(self):
        for part in ("snare", "hat"):
            sid = self.take(part, hit(2000, .1, 40), hit(6000, .1, 40), name=part)["id"]
            times = [1 + .5 * i for i in range(20)]
            out = self.play(self.beat({part: {sid: 100}}, drums=[(t, part, .8) for t in times]))["drums"]
            which = [self.band(out, t, 2000) > self.band(out, t, 6000) for t in times]
            self.assertTrue(all(a != b for a, b in zip(which, which[1:])), (part, which))

    def test_the_closed_hat_shuts_the_open_one(self):
        o = self.take("ohat", hit(7000, 1.0, 3), name="Open")["id"]
        c = self.take("hat", hit(11000, .05, 80), name="Closed")["id"]
        out = self.play(self.beat({"ohat": {o: 100}, "hat": {c: 100}}, drums=[(2.0, "ohat", .9), (2.15, "hat", .9), (6.0, "ohat", .9), (7.0, "hat", .5)]))["drums"]
        self.assertGreater(self.band(out, 6.2, 7000), 10 * self.band(out, 2.2, 7000))

    def test_a_deleted_sound_leaves_the_kit(self):
        sid = self.take("snare", hit(2900))["id"]
        few = [(1.0 + .5 * i, p, .8) for i, p in enumerate(("kick", "snare", "hat", "snare") * 3)]
        S = self.beat({"snare": {sid: 100}}, drums=few)
        S.mix_edit = {"drums": {"snare": sid}}
        old = copy.deepcopy(S)
        a = self.play(S)["drums"]
        np.testing.assert_array_equal(a, self.play(copy.deepcopy(old))["drums"], "a replay is the same beat")
        M.remove(self.d, sid)
        plain = self.beat(None, drums=few)
        self.assertFalse(np.array_equal(a, self.play(copy.deepcopy(plain))["drums"]))
        plain.prefs = old.prefs
        np.testing.assert_array_equal(self.play(old)["drums"], self.play(plain)["drums"])
        self.assertEqual(old.own_drums, {})


class InTheStudio(Files):
    """The way of the window: upload, suggestion, import, preview, list, sharing."""
    def setUp(self):
        super().setUp()
        self.S = _setup.studio()
        self.lib = T._FakeLib()
        self.lib.kick = self.lib.kick * .6
        heard = {}
        for k, v in {"STUDIO_DIR": os.path.dirname(self.d), "_slib": lambda: self.lib, "PREVIEW_DIR": os.path.join(self.src, "previews"),
                     "sf": mock.MagicMock(write=lambda p, x, sr: heard.update({p: x}))}.items():
            q = mock.patch.object(self.S, k, v)
            q.start()
            self.addCleanup(q.stop)
        q = mock.patch.object(I, "_decode", lambda p, f="": T._read(p))
        q.start()
        self.addCleanup(q.stop)
        self.heard = heard

    def send(self, part, *files):
        for fn, x in files:
            self.assertTrue(self.S.mine_upload("abc123", fn, self.raw(x))["ok"])
        return self.S.mine_import("abc123", "Boom", part)

    def raw(self, x):
        p = os.path.join(self.src, "raw.wav")
        T._write(p, x)
        with open(p, "rb") as fh:
            return fh.read()

    def test_from_file_to_sound(self):
        g = self.S.mine_guess("..\\..\\Kick 1.wav", self.raw(hit(60)))
        self.assertEqual(g, {"ok": True, "part": "kick"})
        self.assertEqual(self.S.mine_guess("C4.wav", self.raw(hit(60)))["part"], "")
        self.assertEqual(self.S.mine_guess("kick.wav", b"no sound")["part"], "")
        self.assertFalse(self.S.mine_guess("kick.exe", b"MZ")["ok"])
        r = self.send("kick", ("../../evil.wav", hit(60)), ("b.wav", hit(70)))
        self.assertTrue(r["ok"], r)
        self.assertEqual(sorted(os.listdir(self.d)), [M.MINE], "a file name never leaves the folder")
        self.assertEqual(sorted(os.listdir(os.path.join(self.d, M.MINE, r["id"]))), ["my_boom_1.wav", "my_boom_2.wav"])
        self.assertFalse(os.listdir(os.path.join(self.d, M.MINE, "_incoming")))
        s = self.S.mine_list()["sounds"][0]
        self.assertEqual((s["skind"], s["part"], s["files"], s["plays"], s["kit"]), ("drum", "kick", 2, True, r["id"]))
        self.assertAlmostEqual(loud(M._strokes(self.d, r["id"])[0]), loud(self.lib.kick), delta=.05 * loud(self.lib.kick))

    def test_listen_edit_and_choose(self):
        sid = self.send("kick", ("k.wav", hit(60)))["id"]
        a, b = self.S.mine_preview(f"drum:kick:{sid}", {}), self.S.mine_preview(f"drum:kick:{sid}", {"pitch": 7})
        self.assertTrue(a and b and a != b)
        self.assertFalse(np.array_equal(self.heard[a], self.heard[b]))
        self.assertTrue(self.S.preview_sound("inst", sid))
        self.assertEqual(self.S.mine_preview(f"drum:snare:{sid}", {}), "")
        self.assertEqual(self.S.mine_preview("drum:kick:my_gone", {}), "")
        self.assertEqual(self.S.mine_save(f"drum:kick:{sid}", "Boom", {"pitch": 7}, sid)["id"], sid)
        self.assertEqual(self.S.mine_save("drum:kick:my_gone", "x", {})["ok"], False)
        self.assertIn(sid, [x["id"] for x in self.S.mixer_choices()["drums"]["kick"]])

    def test_only_its_name_is_shared(self):
        sid = self.send("kick", ("k.wav", hit(60)))["id"]
        body = {"genres": {"trap": {"inst": {"kick": {sid: 100}}}}}
        shared = self.S._mx_share_sounds(body)
        self.assertEqual(shared, {sid: {"name": "Boom", "type": "import"}})
        self.assertEqual(self.S._mx_uses_mine(body), [{"name": "Boom", "type": "import"}])
        take = lambda: self.S._mx_take_sounds(json.loads(json.dumps(body)), shared)
        self.assertEqual(take()[1:], ([], []), "a friend with a kick of that name plays it")
        M.remove(self.d, sid)
        self.take("snare", hit(), name="Boom")
        self.assertEqual(take()[1:], ([], ["Boom"]), "a snare of that name isn't it")


@unittest.skipUnless(W.NODE, "Node isn't installed")
class ThePage(unittest.TestCase):
    js = TM.ThePage.js
    PARTS = ["kick", "snare", "clap", "hat", "ohat", "rim"]
    LIST = [{"id": "my_boom", "name": "Boom", "type": "drum", "part": "kick", "kit": "my_boom", "skind": "drum", "files": 2, "recipe": {}, "plays": True}]
    START = """localStorage.getItem = () => "1"; MS.list = %s; MS.byKind = %s; await mxLoad();
const lit = () => [...msHTML().matchAll(/<button class="chip on" data-msipart="(\\w+)"/g)].map(m => m[1]);
""" % (json.dumps(LIST), json.dumps({k: {a: list(b) for a, b in v.items()} for k, v in M.SLIDERS.items()}))

    def test_what_is_it(self):
        r = self.js(self.START + """const h = msHTML(), out = {all: [...h.matchAll(/data-msipart="(\\w+)"/g)].map(m => m[1]), first: lit(), folder: h.includes('data-msfile="N"')};
MS.imp.files = [{name: "a.wav"}]; MS.imp.hint = "snare"; out.hint = lit(); out.says = msHTML().includes("This looks like: Snare"); out.folder2 = msHTML().includes('data-msfile="N"');
MS.imp.part = "rim"; out.click = lit(); out.quiet = !msHTML().includes("This looks like"); out.kinds = msHTML().includes("data-mskind"); console.log(JSON.stringify(out));""")
        self.assertEqual(r, {"all": ["inst"] + self.PARTS, "first": ["inst"], "folder": True, "hint": ["snare"], "says": True, "folder2": False,
                             "click": ["rim"], "quiet": True, "kinds": False})

    def test_the_click_beats_a_late_suggestion(self):
        r = self.js(self.START + """globalThis.fetch = async u => ({json: async () => ({ok: true, part: "kick"})}); const f = {name: "x.wav", size: 10};
MS.imp.files = [f]; MS.imp.name = "x"; const p = msGuess(f), out = [/data-msimport disabled/.test(msHTML())]; MS.imp.part = "clap"; await p; out.push(lit(), /data-msimport disabled/.test(msHTML()));
console.log(JSON.stringify(out));""")
        self.assertEqual(r, [True, ["clap"], False])

    def test_in_the_list_and_the_editor(self):
        r = self.js(self.START + """const h = msHTML(); MS.base = "drum:kick:my_boom"; MS.editId = "my_boom"; const n = msBaseName(MS.base); msSetBase("drum:kick:hard");
console.log(JSON.stringify([h.includes("Imported · 2 strokes"), h.includes('data-msedit="my_boom"'), n, MS.editId]));""")
        self.assertEqual(r, [True, True, "Boom", ""])

    def test_fourteen_languages(self):
        import test_create_page as P
        rows, src = P.rows(), W.ui("mysounds.js") + open(M.__file__, encoding="utf-8").read()
        for text in ("Import your own instrument or drum", "What is it?", "Instrument", "This looks like: {0}. If it isn't, press what it is.", "Choose files", "Imported · {0} strokes",
                     "Or a drum: a recording of one hit. Several files of the same drum take turns, so no two hits in a row are the same.",
                     "only the first 8 files are used: they are the strokes of one drum", M.LOOP, M.HELD):
            self.assertIn(text, src)
            self.assertEqual(len(rows[text]), 14, text)
            for x in rows[text]:
                self.assertEqual("{0}" in x, "{0}" in text, x)


if __name__ == "__main__":
    unittest.main()
