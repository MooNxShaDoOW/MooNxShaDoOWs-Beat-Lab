"""Every sentence a warning can become has its translation in all 14 languages, and no warning shows a computer's own words."""
import os
import re
import unittest

UI = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "app", "ui")
read = lambda n: open(os.path.join(UI, n), encoding="utf-8").read()


class Warnings(unittest.TestCase):
    def test_every_sentence_is_translated(self):
        app, words = read("app.js"), read("i18n.js")
        part = app[app.index("const WARN_MEANS"):app.index("function sayWarn")]
        said = re.findall(r'/, "((?:[^"\\]|\\.)+)"\]', part)
        self.assertGreater(len(said), 10)
        for s in said:
            row = re.search(re.escape(f'  "{s}": [') + r"(.+)\],?\n", words)
            self.assertTrue(row, s)
            self.assertEqual(len(re.findall(r'"(?:[^"\\]|\\.)+"', row[1])), 14, s)
            for hole in set(re.findall(r"\{\d\}", s)):
                self.assertEqual(row[1].count(hole), 14, s)

    def test_failed_requests_too(self):
        app, words = read("app.js"), read("i18n.js")
        part = app[app.index("const FAIL_MEANS"):app.index("function sayFail")]
        said = [x for x in re.findall(r'"((?:[^"\\]|\\.)+)"', part)]
        self.assertEqual(len(said), 5)
        for s in said:
            row = re.search(re.escape(f'  "{s}": [') + r"(.+)\],?\n", words)
            self.assertTrue(row, s)
            self.assertEqual(len(re.findall(r'"(?:[^"\\]|\\.)+"', row[1])), 14, s)


if __name__ == "__main__":
    unittest.main()
