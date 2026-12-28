"""Setup and the studio on a PC without an NVIDIA card: beats work, the smaller PyTorch is used, and slow things are said before they start."""
import contextlib
import io
import json
import os
import re
import subprocess
import sys
import tempfile
import types
import unittest
from unittest import mock

S = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, S)
import graphics as G  # noqa: E402
import install as I  # noqa: E402

RTX = "NVIDIA GeForce RTX 4080, 16376, 621.47\n"
HEAD = "| NVIDIA-SMI 621.47   Driver Version: 621.47   CUDA Version: 13.3 |"
AMD, INTEL = ("AMD Radeon RX 7800 XT", r"PCI\VEN_1002&DEV_747E"), ("Intel(R) UHD Graphics 630", r"PCI\VEN_8086&DEV_3E92")
NVIDIA = r"PCI\VEN_10DE&DEV_2704"


def text(f):
    with open(os.path.join(S, f), encoding="utf-8") as fh:
        return fh.read()


def pc(line="", head="", cards=(), error=None):
    """A pretend PC: what nvidia-smi answers and which cards Windows lists."""
    def smi(cmd, **k):
        if error:
            raise error
        return types.SimpleNamespace(stdout=line if len(cmd) > 1 else head, returncode=0)
    return mock.patch.multiple(G, _run=smi, windows_cards=lambda: list(cards))


NO_SMI = FileNotFoundError("nvidia-smi")


class Finding(unittest.TestCase):
    def test_a_normal_card_is_as_before(self):
        with pc(RTX, HEAD):
            g = G.find()
        self.assertEqual((g["state"], g["torch"], g["driver"], g["vram_gb"]), ("ok", "cu132", "621.47", 16.0))
        for line, head, want in (("NVIDIA GeForce RTX 2060 SUPER, 8192, 621.47", "", "cu126"), ("NVIDIA GeForce GTX 1060, 6144, 581.15", "CUDA Version: 13.0", "cu126"),
                                 ("NVIDIA GeForce RTX 3060, 12288, 566.03", "CUDA Version: 12.7", "cu126")):
            with pc(line, head):
                self.assertEqual(G.find()["torch"], want, line)

    def test_amd_intel_or_nothing_uses_the_processor(self):
        for cards in ([AMD], [INTEL], [AMD, INTEL], []):
            with pc(error=NO_SMI, cards=cards):
                g = G.find()
            self.assertEqual((g["state"], g["torch"]), ("none", "cpu"), cards)
        with pc("No devices were found\n", cards=[AMD]):                      # a leftover of an older driver
            self.assertEqual(G.find()["state"], "none")

    def test_a_card_that_only_needs_a_driver_is_not_made_slow(self):
        for kw in (dict(error=NO_SMI, cards=[("Microsoft Basic Display Adapter", NVIDIA)]), dict(line="NVIDIA GeForce RTX 3060, 12288, 512.15", head="CUDA Version: 11.6")):
            with pc(**kw):
                g = G.find()
            self.assertEqual(g["state"], "driver")
            self.assertIn("nvidia.com/drivers", g["why"])

    def test_a_card_too_old_for_todays_drivers_uses_the_processor(self):
        with pc("NVIDIA GeForce GT 710, 2048, 475.14", "CUDA Version: 11.4"):
            self.assertEqual((G.find()["state"], G.find()["torch"]), ("old", "cpu"))
        for name, old in (("NVIDIA GeForce GTX 660", 1), ("GeForce 210", 1), ("GeForce GTX 750M", 1), ("Quadro K2000", 1), ("NVIDIA GeForce GTX 750 Ti", 0), ("Quadro K2200", 0),
                          ("NVIDIA GeForce GTX 1650", 0), ("NVIDIA GeForce RTX 5070", 0), ("NVIDIA GeForce MX250", 0), ("NVIDIA GeForce GTX 980", 0)):
            self.assertEqual(G.too_old(name), bool(old), name)


class PyTorch(unittest.TestCase):
    def test_the_processor_one_is_the_same_version_with_its_own_fingerprints(self):
        plain = lambda rows: [p.split("+")[0] for p, _h in rows]
        self.assertEqual(plain(I.TORCH["cpu"]), plain(I.TORCH["cu132"]))
        self.assertTrue(all(p.endswith("+cpu") and re.fullmatch("[0-9a-f]{64}", h) for p, h in I.TORCH["cpu"]))
        prints = [h for rows in I.TORCH.values() for _p, h in rows]
        self.assertEqual(len(prints), len(set(prints)))

    def test_every_environment_gets_it_from_pytorch_with_the_fingerprints(self):
        for cu, card, answer in (("cpu", False, "False"), ("cu132", True, "True")):
            with tempfile.TemporaryDirectory() as d:
                ran = []
                with mock.patch.multiple(I, RT=d, run=lambda cmd, log=None, **k: ran.append(cmd) or 0), contextlib.redirect_stdout(io.StringIO()), \
                        mock.patch.object(I.subprocess, "run", return_value=types.SimpleNamespace(stdout=answer, stderr="")):
                    for name in I.LOCKS:
                        I.venv(name, cu, "log", card)
                got = [c for c in ran if f"https://download.pytorch.org/whl/{cu}" in c]
                self.assertEqual(len(got), len(I.LOCKS))
                self.assertTrue(all("--require-hashes" in c and "--no-deps" in c for c in got))
                with open(os.path.join(d, f"torch_{cu}.txt"), encoding="utf-8") as fh:
                    self.assertEqual(fh.read().count("--hash=sha256:"), 2)

    def test_a_pytorch_that_cannot_see_an_nvidia_card_still_stops_setup(self):
        with tempfile.TemporaryDirectory() as d, mock.patch.multiple(I, RT=d, run=lambda *a, **k: 0), contextlib.redirect_stdout(io.StringIO()), \
                mock.patch.object(I.subprocess, "run", return_value=types.SimpleNamespace(stdout="False", stderr="")):
            with self.assertRaises(SystemExit):
                I.venv(".venv", "cu132", "log", True)


class Choosing(unittest.TestCase):
    def choose(self, before, **kw):
        out = io.StringIO()
        with pc(**kw), contextlib.redirect_stdout(out):
            g = I.pick_torch(I.check_gpu(), before)
        return g, out.getvalue()

    def test_without_a_card_setup_goes_on_and_says_what_is_slow(self):
        g, said = self.choose({}, error=NO_SMI, cards=[AMD])
        self.assertEqual((g["torch"], g["card"]), ("cpu", False))
        for w in ("3 minutes or more", "about 5 to 20 minutes", "AMD Radeon RX 7800 XT"):
            self.assertIn(w, said)

    def test_repair_never_takes_the_nvidia_version_away(self):
        g, said = self.choose({"venv.venv": "cu132"}, error=NO_SMI)
        self.assertEqual((g["torch"], g["card"]), ("cu132", False))
        self.assertIn("stays", said)

    def test_a_card_added_later_gets_its_version(self):
        self.assertEqual(self.choose({"venv.venv": "cpu"}, line=RTX, head=HEAD)[0]["torch"], "cu132")

    def test_a_missing_driver_still_stops(self):
        with self.assertRaises(SystemExit):
            self.choose({}, error=NO_SMI, cards=[("Microsoft Basic Display Adapter", NVIDIA)])


class Separator(unittest.TestCase):
    def test_beats_do_not_wait_for_it_without_a_card(self):
        for card, code, want in ((True, 0, True), (False, 0, True), (False, 1, False)):
            out = io.StringIO()
            with mock.patch.object(I, "run", return_value=code), contextlib.redirect_stdout(out):
                self.assertEqual(I.separator(card), want)
            self.assertEqual("Repair" in out.getvalue(), not want)
        with mock.patch.object(I, "run", return_value=1), contextlib.redirect_stdout(io.StringIO()), self.assertRaises(SystemExit):
            I.separator(True)                                                 # with a card: as before


class Words(unittest.TestCase):
    def test_setup_bat_no_longer_refuses(self):
        self.assertNotRegex(text("Setup.bat").lower(), "nvidia|nvsmi")
        with open(os.path.join(S, "Setup.bat"), "rb") as fh:
            b = fh.read()
        self.assertEqual(b.count(b"\n"), b.count(b"\r\n"))
        self.assertTrue(b.isascii())
        self.assertNotIn(b"powershell", b.lower())

    def test_the_window_shows_the_right_sizes_for_each_pc(self):
        try:
            import setup_gui as W
        except ImportError:
            self.skipTest("tkinter is not installed")
        with pc(RTX, HEAD):
            card = " ".join(t for _i, t, _c in W.needs(G.find(), 100))
        with pc(error=NO_SMI, cards=[INTEL]):
            none = " ".join(t for _i, t, _c in W.needs(G.find(), 100))
        for a, b in (("18 GB", "16 GB"), ("8.5 GB", "6 GB"), ("9 GB of downloads", "7 GB of downloads")):
            self.assertIn(a, card)
            self.assertIn(b, none)
        self.assertIn("about 5 to 20 minutes", none)
        self.assertNotIn("about 5 to 20 minutes", card)

    def test_the_window_counts_the_three_environments_on_every_pc(self):
        for f in ("install.py", "setup_gui.py"):
            self.assertNotIn("for your GPU", text(f))
        try:
            import setup_gui as W
        except ImportError:
            self.skipTest("tkinter is not installed")
        for line in ("  .venv: ready (GPU OK)", "  .venv: ready (runs on the processor)", "  .venv: already installed"):
            self.assertTrue(W.ENV_READY.search(line), line)
        self.assertFalse(W.ENV_READY.search("  Node.js: ready"))

    def test_the_readme_says_the_same(self):
        with open(os.path.join(S, "..", "README.md"), encoding="utf-8") as fh:
            part = re.search(r"## Requirements(.*?)\n## ", fh.read(), re.S).group(1)
        for w in [f"{x} GB" for z in G.SIZE.values() for x in (z["need"], z["after"], z["load"])] + ["AMD", "3 minutes or more", "about 5 to 20 minutes"]:
            self.assertIn(w, part)


class Studio(unittest.TestCase):
    def setUp(self):
        G._KNOWN.clear()
        self.addCleanup(G._KNOWN.clear)

    def test_a_processor_pytorch_or_a_hidden_card_counts_as_none(self):
        with pc(RTX, HEAD):
            with mock.patch.object(G, "torch_build", return_value="cpu"):
                self.assertFalse(G.has_card())
            G._KNOWN.clear()
            with mock.patch.object(G, "torch_build", return_value="cuda"), mock.patch.dict(os.environ, CUDA_VISIBLE_DEVICES="-1"):
                self.assertFalse(G.has_card())

    def test_a_card_that_is_too_busy_to_answer_is_still_a_card(self):
        with mock.patch.object(G, "torch_build", return_value="cuda"), pc(error=subprocess.TimeoutExpired("nvidia-smi", 5)), mock.patch.dict(os.environ):
            os.environ.pop("CUDA_VISIBLE_DEVICES", None)
            self.assertTrue(G.has_card())

    def test_which_pytorch_is_installed_is_read_without_loading_it(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(G.torch_build(d), "")
            p = os.path.join(d, ".sep_venv", "Lib", "site-packages", "torch")
            os.makedirs(p)
            for line, want in (("cuda: Optional[str] = None", "cpu"), ("cuda: Optional[str] = '13.2'", "cuda")):
                with open(os.path.join(p, "version.py"), "w", encoding="utf-8") as fh:
                    fh.write("__version__ = '2.15.0'\n" + line + "\n")
                self.assertEqual(G.torch_build(d), want)


if __name__ == "__main__":
    unittest.main()
