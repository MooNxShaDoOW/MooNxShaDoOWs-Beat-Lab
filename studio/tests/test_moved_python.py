"""The studio's folder was moved or renamed after Setup: moved.py points everything at the new place, and only what is this copy's."""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

import _setup  # noqa: F401
import moved as M

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class Moved(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.st = os.path.join(t.name, "New place", "studio")
        self.base = os.path.join(self.st, "runtime", "uv_python", "cpython-3.11.9-windows")
        nt = os.path.join(self.base, "Lib", "venv", "scripts", "nt")
        for d in (nt, os.path.join(t.name, "New place", "My Beats"), os.path.join(self.st, ".venv", "Scripts"), os.path.join(self.st, ".sep_venv", "Scripts")):
            os.makedirs(d)
        for n in ("python.exe", "pythonw.exe"):
            for d, what in ((self.base, b"real"), (nt, b"starter " + n.encode()), (os.path.join(self.st, ".venv", "Scripts"), b"old")):
                with open(os.path.join(d, n), "wb") as fh:
                    fh.write(what)

    def cfg(self, name, home):
        with open(os.path.join(self.st, name, "pyvenv.cfg"), "w", encoding="utf-8") as fh:
            fh.write(f"home = {home}\nimplementation = CPython\nversion_info = 3.11\n")

    def read(self, *p):
        with open(os.path.join(self.st, *p), encoding="utf-8") as fh:
            return fh.read()

    def test_everything_points_here(self):
        old = "Q:\\Old place\\studio"
        for v in (".venv", ".sep_venv"):
            self.cfg(v, old + "\\runtime\\uv_python\\cpython-3.11-windows")
        with open(os.path.join(self.st, "studio_config.json"), "w", encoding="utf-8") as fh:
            json.dump({"beats_dir": "Q:\\Old place\\My Beats", "ffmpeg": old + "\\runtime\\none.exe", "other": "R:\\Mine", "n": 3}, fh)
        self.assertEqual(M.fix_python(self.st, self.base), old)
        self.assertIn("home = " + self.base + "\nimplementation = CPython\n", self.read(".sep_venv", "pyvenv.cfg"))
        self.assertEqual(self.read(".venv", "Scripts", "pythonw.exe"), "starter pythonw.exe")
        M.fix_settings(self.st, old)
        c = json.loads(self.read("studio_config.json"))
        self.assertEqual(c, {"beats_dir": os.path.join(os.path.dirname(self.st), "My Beats"), "ffmpeg": old + "\\runtime\\none.exe", "other": "R:\\Mine", "n": 3})
        self.assertEqual(M.fix_python(self.st, self.base), "")                 # a second time: nothing left to do

    def test_a_folder_that_stayed_is_left_alone(self):
        self.cfg(".venv", self.base)
        self.assertEqual(M.fix_python(self.st, self.base), "")
        self.assertEqual(self.read(".venv", "Scripts", "python.exe"), "old")

    def test_only_paths_of_the_old_folder(self):
        for p, want in (("Q:\\A\\studio\\x", "N:\\B\\studio\\x"), ("q:\\a\\My Beats", "N:\\B\\My Beats"), ("Q:\\AB\\My Beats", ""), ("C:\\x", "")):
            self.assertEqual(M.new_place(p, "Q:\\A\\studio", "N:\\B\\studio"), want)

    def test_another_copys_entry_stays(self):
        import winreg
        for there, times in (("Q:\\Old\\studio", 4), ("Q:\\Other\\studio", 0)):
            with mock.patch.object(winreg, "OpenKey", mock.MagicMock()), mock.patch.object(winreg, "QueryValueEx", lambda k, n: (there, 1)), \
                    mock.patch.object(winreg, "SetValueEx") as put, mock.patch.object(M.subprocess, "run"):
                M.fix_windows("N:\\New\\studio", "Q:\\Old\\studio")
                self.assertEqual([c.args[4] for c in put.call_args_list], ["N:\\New\\studio"] * times)

    def test_every_way_in_asks_for_it(self):
        for f in ("Setup.bat", "uninstall.bat", os.path.join("app", "start_app.bat"), os.path.join("app", "launcher", "Launcher.cs")):
            with open(os.path.join(HERE, f), encoding="utf-8") as fh:
                self.assertIn("moved.bat", fh.read(), f)


if __name__ == "__main__":
    unittest.main()
