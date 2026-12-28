"""Setup's last step: does this copy work? Every part of the program loads, every instrument is there, every genre writes a beat, and one short beat is made the whole way:
played, mixed, mastered, judged and read back as an MP3 (a few minutes, nothing is saved)."""
import os
import shutil
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))


def one_beat():
    """In a process of its own: the same request the window sends. Its files go into the folder of this check."""
    import asyncio
    sys.path.insert(0, HERE)
    import studio_mcp as M
    print(asyncio.run(getattr(M.studio, "fn", M.studio)("make a lo-fi beat, 2 minutes long")), flush=True)
    sys.stdout.flush()
    os._exit(0)


def sound_of(mp3, ffmpeg):
    """(seconds, loudest point 0-1, average level dB, is it more than silence all the way) of a finished file, read back with ffmpeg."""
    import numpy as np
    # (both sides as they are: ffmpeg folds them into one 3 dB too loud)
    raw = subprocess.run([ffmpeg, "-v", "error", "-i", mp3, "-ac", "2", "-ar", "44100", "-f", "f32le", "-"], capture_output=True, check=True,
                         creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0)).stdout
    x = np.frombuffer(raw, np.float32)
    if not len(x) or not np.isfinite(x).all():
        return 0.0, 0.0, -99.0, False
    parts = [float(np.sqrt(np.mean(p ** 2))) for p in np.array_split(x[: int(len(x) * .9)], 8)]
    return len(x) / 2 / 44100, float(np.abs(x).max()), float(20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-9)), min(parts) > .003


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

    def card():
        import graphics
        g = graphics.find(10)
        return g["name"] if g["state"] == "ok" else f"no NVIDIA card in use - {graphics.NO_CARD}"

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
        ways = [(g, "") for g in C.GENRES] + [("pop", "house")]                # (house: a style inside, a genre on the page)
        for i, (g, style) in enumerate(ways):
            S = C.compose(g, None, None, i + 1, "", None, 90.0, av, prefs={}, recent=[], style=style)
            if not S.drums or not S.notes.get("bass"):
                raise RuntimeError(f"{style or g} came out empty")
        return f"all {len(ways)} genres write a beat"

    def whole():
        import studio_paths as P
        print("  making one short beat the whole way, to be sure (a few minutes)...", flush=True)
        r = subprocess.run([sys.executable, "-W", "ignore", os.path.abspath(__file__), "beat"], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=2400,
                           env=dict(os.environ, PYTHONUTF8="1"), creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        made = [os.path.join(d, f) for d, _s, fs in os.walk(os.path.join(tmp, "beats")) for f in fs if f.endswith(".mp3")]
        if not made:
            raise RuntimeError("no beat came out: " + ((r.stderr or r.stdout or "").strip().splitlines() or ["it said nothing"])[-1][-160:])
        sec, top, level, all_the_way = sound_of(made[0], P.FFMPEG)
        if sec < 60 or not .1 < top <= 1.0 or not -35 < level < -6 or not all_the_way:
            raise RuntimeError(f"the beat doesn't sound right ({sec:.0f} s, loudest {top:.2f}, level {level:.0f} dB)")
        return f"played, mixed, mastered and read back ({int(sec // 60)}:{int(sec % 60):02d} of sound)"

    for what, fn in (("The program", program), ("The graphics card", card), ("The instruments", sounds), ("The genres", beats), ("A whole beat", whole)):
        if what == "A whole beat" and bad:                                    # (what is missing is already said)
            break
        part(what, fn)
    shutil.rmtree(tmp, ignore_errors=True)
    print(f"  {'everything works' if not bad else 'not right: ' + ', '.join(bad)} ({time.time() - t0:.0f} s)", flush=True)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(one_beat() if sys.argv[1:] == ["beat"] else main())
