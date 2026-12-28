"""25 Dec 2026: every download of the installer is one exact version and is checked before anything in it runs."""
import os
import re
import sys
import tempfile
import unittest

S = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, S)
import install as I  # noqa: E402


def text(f):
    with open(os.path.join(S, f), encoding="utf-8") as fh:
        return fh.read()


class Downloads(unittest.TestCase):
    def test_nothing_floats(self):
        for f in ("install.py", "Setup.bat"):
            for u in re.findall(r"https://[^\s\"')]+", text(f)):
                self.assertNotIn("latest", u, f)
        self.assertNotIn("unsafe-best-match", text("install.py"))
        for v, url, sha in (I.FFMPEG, I.NODE):
            self.assertTrue(v in url and re.fullmatch("[0-9a-f]{64}", sha), url)
        for rows in I.TORCH.values():
            self.assertTrue(rows and all(re.fullmatch(r"[\w]+==[\d.]+\+(cu\d+|cpu)", p) and re.fullmatch("[0-9a-f]{64}", h) for p, h in rows))

    def test_every_package_has_a_version_and_a_fingerprint(self):
        for f in I.LOCKS.values():
            rows = re.split(r"\n(?=[a-zA-Z0-9])", re.sub(r"^#.*\n", "", text(os.path.join("locks", f)), flags=re.M).strip())
            self.assertGreater(len(rows), 30, f)
            for r in rows:
                self.assertRegex(r, r"^[\w.\-]+(\[[\w,]+\])?==[^\s]+", f)
                self.assertIn("--hash=sha256:", r, f)
            self.assertFalse(any(re.match(r"torch(audio)?==", r) for r in rows), f)    # PyTorch comes from pytorch.org only

    def test_setup_checks_its_own_tool_first(self):
        s = text("Setup.bat")
        self.assertRegex(s, r"certutil\.exe\" -hashfile .* SHA256 .*[0-9a-f]{64}")
        self.assertLess(s.index("-hashfile"), s.index("tar.exe\" -m -xf"))             # checked before it is unpacked

    def test_a_wrong_file_is_thrown_away(self):
        d = tempfile.mkdtemp()
        src, dst = os.path.join(d, "a"), os.path.join(d, "b")
        with open(src, "wb") as fh:
            fh.write(b"not what was promised")
        real, I.fetch = I.fetch, lambda url, out, label, hook=None: __import__("shutil").copy(src, out)
        try:
            with self.assertRaises(RuntimeError):
                I.fetch_checked("x", dst, "test", "0" * 64)
            self.assertFalse(os.path.exists(dst))
            I.fetch_checked("x", dst, "test", I.sha256(src))
            self.assertTrue(os.path.exists(dst))
        finally:
            I.fetch = real


if __name__ == "__main__":
    unittest.main()
