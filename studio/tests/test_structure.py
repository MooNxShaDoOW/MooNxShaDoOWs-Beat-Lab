"""The code itself: all of studio_mcp's parts load, the two tools are there, no name is used that isn't defined,
the .bat files follow the studio's rules, and the creator's old account name appears nowhere."""
import ast
import builtins
import glob
import hashlib
import os
import re
import unittest

import _setup

ROOT = _setup.STUDIO
OLD_NAME_SHA1 = "ca50099976a66951cdd2605b5b3bc05f20afbb2a"   # the creator's old Windows account name, as a hash only (never written out)


def _read(p):
    with open(p, encoding="utf-8-sig", errors="ignore") as fh:
        return fh.read()


def _py_files():
    out = [p for p in glob.glob(os.path.join(ROOT, "*.py"))]
    out += glob.glob(os.path.join(ROOT, "app", "*.py"))
    out += glob.glob(os.path.join(ROOT, "tests", "*.py"))
    return sorted(out)


def _undefined(sources):
    """Names read somewhere but never defined, imported or built in (the parts of studio_mcp count as one file)."""
    trees = [ast.parse(s) for s in sources]
    defined = set(dir(builtins)) | {"__file__", "__name__"}
    for t in trees:
        for n in ast.walk(t):
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                defined.add(n.name)
            elif isinstance(n, ast.Name) and isinstance(n.ctx, (ast.Store, ast.Del)):
                defined.add(n.id)
            elif isinstance(n, ast.arg):
                defined.add(n.arg)
            elif isinstance(n, (ast.Import, ast.ImportFrom)):
                for a in n.names:
                    defined.add((a.asname or a.name).split(".")[0])
            elif isinstance(n, ast.ExceptHandler) and n.name:
                defined.add(n.name)
            elif isinstance(n, ast.Global):
                defined.update(n.names)
    bad = {}
    for t in trees:
        for n in ast.walk(t):
            if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load) and n.id not in defined:
                bad.setdefault(n.id, n.lineno)
    return bad


class Structure(unittest.TestCase):
    def test_parts_load_and_tools(self):
        S = _setup.studio()
        parts = glob.glob(os.path.join(ROOT, "studio_parts", "[0-9][0-9]_*.py"))
        self.assertEqual(sorted(os.path.basename(p) for p in parts), list(S.STUDIO_PARTS))   # every file is loaded, in the order of its number
        self.assertEqual(sorted(S.mcp.tools), ["studio", "studio_doctor"])   # the chat model sees exactly these two

    def test_no_undefined_names(self):
        main = [os.path.join(ROOT, "studio_mcp.py")] + sorted(glob.glob(os.path.join(ROOT, "studio_parts", "*.py")))
        self.assertEqual(_undefined([_read(p) for p in main]), {}, "studio_mcp + parts")
        for p in _py_files():
            if os.path.basename(p) == "studio_mcp.py":
                continue
            with self.subTest(file=os.path.relpath(p, ROOT)):
                self.assertEqual(_undefined([_read(p)]), {})

    def test_bat_files(self):
        """Every .bat: Windows line endings (CRLF) and no PowerShell - double-click tools only."""
        for p in glob.glob(os.path.join(ROOT, "*.bat")) + glob.glob(os.path.join(ROOT, "app", "*.bat")):
            with self.subTest(bat=os.path.basename(p)):
                with open(p, "rb") as fh:
                    b = fh.read()
                self.assertNotIn(b"\n", b.replace(b"\r\n", b""), "line endings must be CRLF")
                runs = [ln for ln in b.decode("utf-8", "ignore").lower().splitlines()
                        if "powershell" in ln and not ln.strip().startswith(("rem ", "::", "echo "))]
                self.assertEqual(runs, [], "no PowerShell")

    def test_no_old_account_name(self):
        for p in _py_files() + glob.glob(os.path.join(ROOT, "**", "*.js"), recursive=True) \
                + glob.glob(os.path.join(ROOT, "app", "**", "*.html"), recursive=True):
            if "node_modules" in p:
                continue
            words = set(re.findall(r"[A-Za-z0-9_]{3,}", _read(p).lower()))
            hit = [w for w in words if hashlib.sha1(w.encode()).hexdigest() == OLD_NAME_SHA1]
            self.assertEqual(hit, [], os.path.relpath(p, ROOT))


if __name__ == "__main__":
    unittest.main()
