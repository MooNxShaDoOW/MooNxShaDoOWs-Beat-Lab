"""Balanced and Best may use every core of the processor, Light leaves that to Windows; the priority stays what it was."""
import os
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _setup  # noqa: E402,F401
import speed  # noqa: E402
import test_create_page as P  # noqa: E402


class FullSpeed(unittest.TestCase):
    @unittest.skipUnless(os.name == "nt" and sys.getwindowsversion().major >= 10, "Windows 10 and later")
    def test_windows_takes_it_both_ways(self):
        self.assertTrue(speed.full_speed(False))
        self.assertTrue(speed.full_speed())

    def test_other_systems_go_on_without_it(self):
        with mock.patch.object(speed.os, "name", "posix"):
            self.assertFalse(speed.full_speed())

    @unittest.skipUnless(os.name == "nt", "Windows")
    def test_each_performance_setting(self):
        A = P.APP
        for name, on in (("light", False), ("balanced", True), ("best", True)):
            with mock.patch.object(speed, "full_speed") as f, mock.patch("ctypes.windll.kernel32.SetPriorityClass", create=True) as p:
                A._set_priority(name)
            f.assert_called_once_with(on)
            self.assertEqual(p.call_args[0][1], 0x20 if name == "best" else 0x4000)


if __name__ == "__main__":
    unittest.main()
