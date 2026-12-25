"""Setup's last step: does this copy work? Every part of the program loads, every instrument is there, and every genre writes a beat (half a minute, nothing is saved)."""
import os
import shutil
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    t0, bad = time.time(), []
    tmp = os.environ["BEATLAB_DATA"] = tempfile.mkdtemp(prefix="beatlab_check_")  # (no beats or settings are touched)
    sys.path.insert(0, HERE)

    def part(what, fn):
        try:
            print(f"  {what}: {fn()}", flush=True)
        except Exception as e:
            bad.append(what)
            print(f"  {what}: PROBLEM - {type(e).__name__}: {str(e)[:200]}", flush=True)

    def program():
        import composer, critic, instruments, sample_library, studio_paths   # noqa: F401
        subprocess.run([studio_paths.FFMPEG, "-version"], capture_output=True, check=True, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        return "loads"

    def sounds():
        import get_free_samples as F
        import instruments as I
        import studio_paths as P
        gone = [n for n in [p[0] for p in F.PACKS_LIST] + ["VCSL_More"] if not os.path.isdir(os.path.join(F.PACKS, n))]
        if gone:
            raise RuntimeError("not downloaded: " + ", ".join(gone) + " (run Setup again)")
        have = I.available(os.path.join(HERE, "samples"), P.FFMPEG)
        if len(have) < 40:
            raise RuntimeError(f"only {len(have)} instruments can be played")
        return f"{len(have)} instruments are ready"

    def beats():
        import composer as C
        import instruments as I
        import studio_paths as P
        av = I.available(os.path.join(HERE, "samples"), P.FFMPEG)
        for i, g in enumerate(C.GENRES):
            S = C.compose(g, None, None, i + 1, "", None, 90.0, av, prefs={}, recent=[])
            if not S.drums or not S.notes.get("bass"):
                raise RuntimeError(f"{g} came out empty")
        return f"all {len(C.GENRES)} genres write a beat"

    for what, fn in (("The program", program), ("The instruments", sounds), ("The genres", beats)):
        part(what, fn)
    shutil.rmtree(tmp, ignore_errors=True)
    print(f"  {'everything works' if not bad else 'not right: ' + ', '.join(bad)} ({time.time() - t0:.0f} s)", flush=True)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
