"""Version 46: the guitar of a pop record is played twice, one take in each ear.

A guitar recorded with one microphone has no sides, and a pop beat built on one stayed half as wide as its records. Producers record the part a second
time and set the takes left and right (double tracking: Reverb, Sweetwater, Sound on Sound); the bass, the kick and the voice keep the middle.
The second take is the same part by the same player: every strum a few milliseconds off, a little softer or harder, a hair out of tune with the first.
The verses sit closer together than the hooks, and every hook is played alike. A pad or a piano recorded in stereo needs none of this."""
import random

GUITARS = ("guitar", "guitar_acoustic", "guitar_hollow", "guitar_rock")
STYLES = ("", "dance pop", "synth-pop")          # house is filed under pop, but it is a club record: narrow
VERSE, HOOK = 0.62, 0.9                          # how far out the takes sit (1 = one ear only)


LEVEL = -18.0                                    # dB (the middle of the mix) that the master is given


def pop_record(S):
    return int(((getattr(S, "replay", None) or {}).get("variety")) or 1) >= 46 and not getattr(S, "remix", False) and S.genre == "pop" \
        and (getattr(S, "style", "") or "") in STYLES


FORWARD = 3.0                                    # dB at most


def wide_aim(S):
    """The width the finished pop record is brought toward, or 0 (its own record's; never more than most of them have)."""
    if not pop_record(S) or (getattr(S, "feel", None) or {}).get("width") or getattr(S, "mix_used", None):
        return 0.0                                                            # (volumes or a width set by hand stay as set)
    return round(min(0.35, float((getattr(S, "own_aim", None) or {}).get("width") or 0.24)), 3)


def even_db(S, mix):
    """How much a quiet pop mix is lifted before the master. The master's drum compressor works at one fixed level: a mix that came 3 dB quieter
    got its drums 3 dB louder against everything else, and as drums stand in the middle it also came out narrower (0.17 where its record has 0.24)."""
    if not pop_record(S):
        return 0.0
    import numpy as np
    return round(float(np.clip(LEVEL - 10 * np.log10(np.mean(mix.mean(1) ** 2) + 1e-12), 0.0, 8.0)), 2)


def part(S):
    """The part that is played twice in this beat, or ""."""
    return "chords" if pop_record(S) and S.inst.get("chords") in GUITARS else ""


def takes(S, notes):
    """For each note of the part: ((pan, seconds off, strength, cents) of the first take, the same of the second)."""
    out, at, last = [], None, None
    for t, m, d, v in notes:
        bar = int((t + 0.02) // S.bar_s)
        sec = next(((n, bar - b) for n, b, k in S.sections if b <= bar < b + k), ("", bar))
        hook = sec[0].startswith("hook")
        if at is None or abs(t - at) > 0.05:                                  # one strum: its strings stay together
            at = t
            r = random.Random(f"{S.seed or 1}:twice:{'hook' if hook else sec[0]}:{sec[1]}:{round((t - bar * S.bar_s) / S.bar_s * 48)}")
            off = max(-0.018, min(0.018, r.gauss(0.0, 0.007)))
            off = off if abs(off) >= 0.003 else (0.003 if off >= 0 else -0.003)
            last = (off, 1.0 + max(-0.12, min(0.12, r.gauss(0.0, 0.05))), r.uniform(3.0, 6.0) * r.choice((-1, 1)))
        far = HOOK if hook else VERSE
        out.append(((-far, 0.0, 1.0, 0.0), (far,) + last))
    return out
