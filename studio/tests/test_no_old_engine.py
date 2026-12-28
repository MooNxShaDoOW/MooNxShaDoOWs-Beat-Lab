"""Every beat is composed: what happens when the composer can't be loaded, and that nothing is left over in studio_parts."""
import ast
import glob
import json
import os
import re
import subprocess
import sys
import unittest

import _setup

STUDIO = _setup.STUDIO

WITHOUT = r"""
import json, sys
import _setup
sys.modules["composer"] = None                      # the import fails, as it does with a missing or damaged file
S = _setup.studio()
went_on = []
def no(name):
    def f(*a, **k):
        went_on.append(name)
        raise OSError("tests stop here")
    return f
for n in ("_web_json", "_download_yt_audio", "_research_song", "_research_style", "_resolve_song"):   # nothing is looked up for a beat that can't be made
    setattr(S, n, no(n))
def ask(f, *a, **k):
    try:
        return f(*a, **k)
    except Exception as e:
        return "RAISED " + type(e).__name__ + ": " + str(e)
said = {m: ask(S._studio_sync, m) for m in json.loads(sys.argv[1])}
went_on_ = list(went_on)                            # (the health check below may look at the internet)
said.update({m: ask(S._studio_sync, m) for m in json.loads(sys.argv[2])})
said["direct"] = ask(S.generate_Instrumental_Track, genre="trap", quality="best")
said["mixer_info"] = ask(S.mixer_info, "x")
said["mixer_settings"] = ask(S.mixer_settings)
said["mixer_presets"] = ask(S.mixer_presets)
print("ANSWERS" + json.dumps({"said": said, "went_on": went_on_}))
"""
ASKED = ["make a trap beat", "make 3 beats: trap, drill, phonk", "make a detroit beat", "make a beat with piano, best quality",
         "make a beat like https://youtu.be/dQw4w9WgXcQ", "make a trap beat, AI version", "remix https://youtu.be/dQw4w9WgXcQ to drill",
         "swap the instruments of https://youtu.be/dQw4w9WgXcQ with piano", "another take",
         'mixer edit {"beat": "x", "changes": {}}', 'pro export {"beat": "x"}']
STILL = ["is everything ok?", "hello"]


class TestComposerMissing(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        env = dict(os.environ, PYTHONPATH=os.path.join(STUDIO, "tests") + os.pathsep + STUDIO, PYTHONUTF8="1")
        r = subprocess.run([sys.executable, "-W", "ignore", "-c", WITHOUT, json.dumps(ASKED), json.dumps(STILL)], cwd=STUDIO, env=env,
                           capture_output=True, text=True, encoding="utf-8", errors="replace", stdin=subprocess.DEVNULL)
        line = next((x for x in r.stdout.splitlines() if x.startswith("ANSWERS")), None)
        assert line, r.stdout[-1500:] + r.stderr[-3000:]
        got = json.loads(line[len("ANSWERS"):])
        cls.said, cls.went_on = got["said"], got["went_on"]

    def test_says_so_with_one_thing_to_do(self):
        for m in ASKED + ["direct"]:
            with self.subTest(m):
                t = self.said[m]
                self.assertRegex(t, r"(?m)^ERROR: Nothing was made - the composer")
                self.assertEqual(t.count("What you can do:"), 1)
                self.assertIn("Setup -> Repair", t)
                self.assertNotRegex(t, r"(?i)ACE|\.bat|\.py\b|Traceback|NoneType|AI engine")

    def test_nothing_is_started(self):
        self.assertEqual(self.went_on, [])

    def test_the_mixer_says_it_too(self):
        self.assertFalse(self.said["mixer_info"]["ok"])
        for t in (self.said["mixer_info"]["why"], self.said["mixer_settings"], self.said["mixer_presets"]):
            self.assertIn("composer", t)
            self.assertIn("Setup -> Repair", t)

    def test_the_rest_still_works(self):
        self.assertRegex(self.said["is everything ok?"], r"WARN composer not loaded.*Setup -> Repair")
        self.assertIn("I can:", self.said["hello"])


WORD = re.compile(r"[A-Za-z_]\w*")
KEPT = set()   # functions that may stay without a user, each with its reason


def names_in(tree):
    """Every name some code mentions, words inside texts too (getattr, globals, code built from text). Descriptions don't count."""
    out, doc = set(), set()
    for n in ast.walk(tree):
        if isinstance(n, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and ast.get_docstring(n, clean=False) is not None:
            doc.add(id(n.body[0].value))
        if isinstance(n, ast.Name):
            out.add(n.id)
        elif isinstance(n, ast.Attribute):
            out.add(n.attr)
        elif isinstance(n, ast.alias):
            out.add(n.name)
        elif isinstance(n, ast.Constant) and isinstance(n.value, str) and id(n) not in doc:
            out |= set(WORD.findall(n.value))
    return out


def tree_of(path):
    with open(path, encoding="utf-8-sig") as fh:
        return ast.parse(fh.read())


class TestNothingLeftOver(unittest.TestCase):
    def test_every_function_of_the_parts_has_a_user(self):
        """From what runs by itself (the tools, the app, the other files, code outside functions) to everything it reaches.
        A name counts wherever it stands, so this never accuses a function that is used; it can miss one that isn't."""
        parts, used, needs = {}, set(), {}
        for f in glob.glob(os.path.join(STUDIO, "studio_parts", "*.py")):
            for n in tree_of(f).body:
                if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                    parts[n.name] = f"{os.path.basename(f)}:{n.lineno} {n.name}"
                    needs[n.name] = needs.get(n.name, set()) | names_in(n)
                    if any("mcp.tool" in ast.unparse(d) for d in n.decorator_list):
                        used.add(n.name)
                else:
                    used |= names_in(n)
        others = glob.glob(os.path.join(STUDIO, "*.py")) + glob.glob(os.path.join(STUDIO, "app", "*.py")) + glob.glob(os.path.join(STUDIO, "app", "launcher", "*.py"))
        for f in others:
            used |= names_in(tree_of(f))
        self.assertGreater(len(parts), 200)   # (it did read them)
        todo, seen = [n for n in parts if n in used or n in KEPT], set()
        while todo:
            n = todo.pop()
            if n not in seen:
                seen.add(n)
                todo += [x for x in needs[n] if x in parts and x not in seen]
        left = sorted(parts[n] for n in parts if n not in seen)
        self.assertEqual(left, [], "nothing uses these any more: remove them")
        self.assertLessEqual(KEPT, set(parts), "the list of exceptions names a function that is gone")

    def test_the_old_engine_is_gone(self):
        for f in glob.glob(os.path.join(STUDIO, "studio_parts", "*.py")) + [os.path.join(STUDIO, "studio_mcp.py")]:
            with open(f, encoding="utf-8-sig") as fh:
                src = fh.read()
            self.assertEqual(re.findall(r"(?i)\w*_ace15_\w*|acestep-\w*|ACE15_(?!DIR)\w+|_generate_checked", src), [], os.path.basename(f))


if __name__ == "__main__":
    unittest.main()
