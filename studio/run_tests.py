"""The studio's tests, side by side: every group in a process and a temp folder of its own (run_tests.bat; GitHub runs it on every push).

One after the other they had grown to a quarter of an hour; like this they take a few minutes. Exit code 0 when all of them passed.
    python run_tests.py              everything
    python run_tests.py test_drummer only this file (or several)
Tests that were left out because this PC lacks something are counted at the end, with the reason: left out is not passed."""
import ast
import glob
import os
import re
import subprocess
import sys
import tempfile
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed

HERE = os.path.dirname(os.path.abspath(__file__))
TESTS = os.path.join(HERE, "tests")
SLOW = {"test_mixer", "test_mixer_styles", "test_team_room", "test_gfunk_voice", "test_details", "test_drummer", "test_oneoff", "test_part_by_part"}   # (split test by test)


def groups(name):
    """A test file by its classes, a slow file test by test."""
    with open(os.path.join(TESTS, name + ".py"), encoding="utf-8-sig") as fh:
        body = ast.parse(fh.read()).body
    out = []
    for k in body:
        f = [x.name for x in k.body if isinstance(x, ast.FunctionDef)] if isinstance(k, ast.ClassDef) else []
        t = [x for x in f if x.startswith("test")]
        if t:
            out += [f"{name}.{k.name}.{x}" for x in t] if name in SLOW and "setUpClass" not in f else [f"{name}.{k.name}"]
    return out or [name]


def free_gb():
    """The memory that is free now (a group can take 1 to 2 GB)."""
    try:
        import ctypes

        class M(ctypes.Structure):
            _fields_ = [("n", ctypes.c_ulong), ("load", ctypes.c_ulong)] + [(k, ctypes.c_ulonglong) for k in ("total", "free", "a", "b", "c", "d", "e")]
        m = M()
        m.n = ctypes.sizeof(M)
        ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
        return m.free / 1024 ** 3
    except Exception:
        return 8.0


def one(job):
    with tempfile.TemporaryDirectory(prefix="beatlab_test_", ignore_cleanup_errors=True) as d:
        os.makedirs(os.path.join(d, "data"))
        env = dict(os.environ, TEMP=d, TMP=d, BEATLAB_DATA=os.path.join(d, "data"), PYTHONPATH=TESTS + os.pathsep + HERE, OPENBLAS_NUM_THREADS="1",
                   PYTHONUTF8="1", PYTHONFAULTHANDLER="1")
        r = subprocess.run([sys.executable, "-W", "ignore", "-m", "unittest", "-v", job], cwd=HERE, env=env, stdin=subprocess.DEVNULL, capture_output=True, text=True,
                           encoding="utf-8", errors="replace")                              # (normal priority: a low one took up to 14 times as long on a PC that was not even busy)
    left = [m[1] for m in re.findall(r"\.\.\. skipped (['\"])(.*)\1", r.stderr)]
    if not r.returncode and re.search(r"(?m)^Ran 0 tests", r.stderr):       # nothing ran: that is not passed
        return job, 1, "Error: no test in this file was run (tests are classes, or the file has load_tests)", left
    return job, r.returncode, (r.stdout + r.stderr)[-4000:], left


def main(names):
    unknown = [n for n in names if not os.path.isfile(os.path.join(TESTS, n + ".py"))]
    if unknown:
        print("No such test file: " + ", ".join(unknown) + ". The names are the files in tests/, for example test_drummer.")
        return 1
    jobs = [g for n in names or sorted(os.path.basename(p)[:-3] for p in glob.glob(os.path.join(TESTS, "test_*.py"))) for g in groups(n)]
    many = max(1, min(8, (os.cpu_count() or 2) // 2, int(free_gb() / 2)))
    print(f"{len(jobs)} groups of tests, {many} at a time...", flush=True)
    t0, bad, last, left = time.time(), [], 0, Counter()
    with ThreadPoolExecutor(many) as ex:
        for i, f in enumerate(as_completed([ex.submit(one, j) for j in jobs]), 1):
            job, code, text, skipped = f.result()
            left.update(skipped)
            if code:
                bad.append(job)
                print(f"\nFAILED: {job} (exit code {code})\n{text}", flush=True)
            if i * 10 // len(jobs) > last:
                last = i * 10 // len(jobs)
                print(f"  {i} of {len(jobs)} done", flush=True)
    print(f"\n{len(jobs) - len(bad)} of {len(jobs)} groups passed in {(time.time() - t0) / 60:.1f} minutes." + ("" if not bad else " Failed: " + ", ".join(bad)), flush=True)
    for why, n in left.most_common():
        print(f"  left out: {n} ({why})", flush=True)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))