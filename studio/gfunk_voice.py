"""The g-funk whistle: one mono synth with one player at it (version 41, 25 Dec 2026).

Every beat has its own whistle: alike, never the same, always inside what g-funk uses, and played by a hand.

THE SYNTH - design() turns the knobs once a beat: the oscillators, how far they are apart, the 24 dB low-pass with its resonance and envelope, attack, release, glide,
vibrato, now and then a quiet octave below. It keeps the draw that is farthest from the last beats' whistles, by what the ear tells apart (heard()), and only draws that
are still the high, smooth, gliding lead (faithful()). Never a bare sine, never shrill.
From the guides (they differ, and all of it is g-funk): two detuned saws through a low-pass that follows the keys (Soundfly); a nearly pure single voice with glide
(Soundfly - here always with some harmonics); a square with a little saw for bite (MusicRadar); one plain saw. All agree on one voice, joined notes, and the glide.
OUR OWN CHOICE, no guide says it: the vibrato, how loud the notes swell, the late feel and the bends. They are kept modest.
THE PLAYER - hand(): a run of joined notes is one breath of one oscillator that never stops. A little late and never on the grid, a finger that sometimes lifts early
(then the note starts anew, else it glides), phrases that swell and relax, the mod wheel different on every held note, now and then a bend into a phrase or a short fall
at its end. The dice go by the note's place in its phrase, so every hook is played the same.
What the genre is, is in gfunk.py; composer.render calls play()."""
import math
import random

import numpy as np

import gfunk

SR = 44100
SAME = 0.03                 # notes that start closer than this start together
JOIN = 0.06                 # a gap shorter than this: the finger hasn't left the keys
HELD = 0.45                 # only a note held longer than this gets vibrato
RELEASE = 0.14
TOP = 11000.0               # nothing is made above this: no aliasing, nothing shrill
CUT_MAX = 4200.0
HOP = 64                    # the slow curves are worked out this often (samples)
SOFT = (0.0, 1.0, 0.16, 0.22, 0.07, 0.08, 0.03, 0.03, 0.01)       # "soft": how much of harmonic 1, 2, 3 ... (nearly pure, with some body)
LATE_MAX = 0.0075           # the hand is never further than this from the written note (the MIDI file)
BLENDS = {                  # what the oscillators play: (saw, triangle, pulse, soft), how often
    "two saws": ((1.0, 0.0, 0.0, 0.0), 24), "one saw": ((1.0, 0.0, 0.0, 0.0), 14), "square and saw": ((0.3, 0.0, 0.8, 0.0), 19),
    "saw and triangle": ((0.45, 0.65, 0.0, 0.0), 14), "triangle": ((0.22, 0.8, 0.0, 0.0), 10), "narrow pulse": ((0.0, 0.25, 0.75, 0.0), 8), "soft": ((0.05, 0.0, 0.0, 1.0), 13)}
BASE = {"name": "two saws", "mix": [1.0, 0.0, 0.0, 0.0], "width": 0.5, "detune": 1.2, "side": 0.4, "sub": 0.0,          # the oscillators
        "cut": 2.9, "track": 0.7, "res": 0.5, "env": 0.25, "decay": 0.09, "open": 0.4,                                     # the filter
        "att": 0.012, "rel": RELEASE, "glide_ms": 70.0, "rate": 5.4, "depth": 12.0, "onset": 0.30,                        # the touch
        "swell": 1.2, "lift": 0.12, "bend": 0.1, "fall": 0.08, "lag": 0.003, "hand": 0}                                    # the player's habits


def _colour(how, h):
    """How strong harmonic h leaves the oscillators."""
    saw, tri, pul, soft = how["mix"]
    w = how["width"]
    return saw / h + (tri / h ** 2 if h % 2 else 0.0) + pul * abs(math.sin(math.pi * h * w)) / (h * math.sin(math.pi * w)) + (soft * SOFT[h] if h < len(SOFT) else 0.0)


def _filter(x, res):
    """What a ladder low-pass leaves at x times its cut-off (four poles, 24 dB an octave)."""
    return (1 + res) / np.abs((1 + 1j * x) ** 4 + res)


def _cut(how, f, open_=1.0, env=0.0):
    return np.minimum(CUT_MAX, how["cut"] * 523.25 * (f / 523.25) ** how["track"] * (1 + how["open"] * open_ + how["env"] * env))


def spectrum(how, f=698.5, open_=0.6, env=0.0, top=16):
    """The strength of harmonics 1.. as they are heard on a note of f Hz (worked out, not rendered)."""
    c = float(_cut(how, f, open_, env))
    return np.array([_colour(how, h) * float(_filter(h * f / c, how["res"])) for h in range(1, min(top, int(TOP / f)) + 1)])


def _centre(w, f):
    return float((w ** 2 * np.arange(1, len(w) + 1)).sum() / (w ** 2).sum() * f)


def heard(how) -> np.ndarray:
    """What the ear gets from these knobs, each in steps of about one 'just noticeable' (a small step counts 1): the harmonics, the brightness, how a note opens,
    the octave below, the attack and release, the glide and the vibrato."""
    how = dict(BASE, **how)
    w, a = spectrum(how), spectrum(how, open_=0.0, env=1.0)
    db = lambda x: 20 * math.log10(max(x, 0.01))
    late, early = _centre(w, 698.5), _centre(a, 698.5)
    return np.array([db(w[h] / w[0]) / 4.0 for h in range(1, 6)]
                    + [math.log2(late) / 0.12, math.log2(early / late) / 0.15, 20 * math.log10(max(how["sub"], 0.06)) / 8.0, math.log2(how["att"]) / 0.8, math.log2(how["rel"]) / 0.8,
                       how["glide_ms"] / 20.0, how["depth"] / 4.0, how["rate"] / 0.4, how["onset"] / 0.12])


def distance(a, b) -> float:
    return float(np.sqrt(((heard(a) - heard(b)) ** 2).sum()))


def faithful(how) -> bool:
    """Is it still the g-funk whistle? The note itself is the strongest, there is body over it (never a bare sine), and high notes stay smooth."""
    w, hi = spectrum(how), spectrum(how, 1174.7, 1.0, 1.0)
    over = 10 * math.log10((w[1:] ** 2).sum() / w[0] ** 2)
    top = 10 * math.log10((hi[int(6000 / 1174.7):] ** 2).sum() / (hi ** 2).sum() + 1e-12)
    return -14.5 <= over <= -2.5 and w[1:].max() < 0.72 * w[0] and hi[1:].max() < 0.8 * hi[0] and _centre(hi, 1174.7) < 1950.0 and top < -27.0


def _draw(r, name=None) -> dict:
    """One way to set the knobs."""
    name = name or r.choices(list(BLENDS), [x[1] for x in BLENDS.values()])[0]
    u = lambda a, b, n=3: round(r.uniform(a, b), n)
    wide = r.random() < 0.15                                                  # now and then a light unison: further apart, but quiet
    return {"name": name, "mix": list(BLENDS[name][0]), "width": u(0.22, 0.31) if name == "narrow pulse" else u(0.44, 0.5),
            "detune": u(2.6, 3.8, 2) if wide else u(0.7, 1.8, 2), "side": 0.0 if name in ("one saw", "soft") and not wide else u(0.12, 0.2) if wide else u(0.2, 0.5),
            "sub": u(0.08, 0.17) if r.random() < 0.18 else 0.0,
            "cut": u(1.7, 4.0, 2), "track": u(0.55, 0.85, 2), "res": u(0.0, 1.3, 2), "env": u(0.0, 0.8, 2), "decay": u(0.05, 0.3), "open": u(0.15, 0.6, 2),
            "att": u(0.008, 0.045), "rel": u(0.08, 0.22), "glide_ms": u(*gfunk.GLIDE_MS, 1),
            "rate": u(4.9, 5.9, 2), "depth": u(7.0, 15.0, 1), "onset": u(0.25, 0.45),   # (vibrato in cents either side: our own choice)
            "swell": u(0.8, 2.2, 2), "lift": u(0.06, 0.2), "bend": u(0.06, 0.18), "fall": u(0.04, 0.14), "lag": u(0.0015, 0.0045, 4), "hand": r.randrange(10 ** 6)}


def design(seed, alt=0, recent=None) -> dict:
    """This beat's whistle, chosen once and kept in S.design["whistle"] with everything play() needs. recent: the last beats, newest first (S.replay["recent"]):
    of several faithful draws the one farthest from their whistles is taken - the very last beat counts most."""
    r = random.Random(f"{(seed or 0) * 10 + int(alt or 0)}:gfunk-whistle")
    past = [w for w in ((x.get("design") or {}).get("whistle") for x in recent or [] if isinstance(x, dict)) if isinstance(w, dict) and w.get("mix")][:6]
    if not past:
        return next((d for d in (_draw(r) for _ in range(400)) if faithful(d)), dict(BASE))
    # the sounds take turns, as all instruments do: the last two rest, the ones before are less likely (always the farthest of all gave a narrow pulse every
    # fourth beat and never a soft one). One saw and two saws are one family to the ear
    names, ears = [w.get("name") for w in past], [heard(w) for w in past]
    kin = lambda x: "saw" if x in ("one saw", "two saws") else x
    late = {x: 0.0 if kin(x) in [kin(q) for q in names[:2]] else 0.35 if x in names[2:4] else 0.7 if x in names else 1.0 for x in BLENDS}
    low = any(w.get("sub") for w in past[:3])                                 # the octave below is a rare guest
    tone = lambda me: 4.0 * float(np.sqrt(np.mean((me[:4] - ears[0][:4]) ** 2)))   # how far the colour itself is from the last beat's (dB, harmonics 2-5)

    def near(d):
        me = heard(d)
        return min(float(np.sqrt(((me - e) ** 2).sum())) * (1 + 0.2 * i) for i, e in enumerate(ears)) - (3.0 if d["sub"] and low else 0.0) - 3.0 * max(0.0, 4.0 - tone(me))
    best = None
    for _ in range(4):                                                        # (a sound that can't get away from the last beat's gives its turn to another)
        name = r.choices(list(BLENDS), [x[1] * late[k] for k, x in BLENDS.items()])[0]
        good = [d for d in (_draw(r, name) for _ in range(60)) if faithful(d)][:14]
        me = max(good, key=near, default=None)
        if me and (best is None or near(me) > near(best)):
            best = me
        if best and tone(heard(best)) >= 3.5:
            break
    return best or dict(BASE)


def say(how) -> str:
    """The knobs in plain words (for the report)."""
    how = dict(BASE, **how)
    c = _centre(spectrum(how), 698.5) / 698.5
    return ", ".join([how["name"], "bright" if c > 1.5 else "warm" if c > 1.2 else "round", f"glide {how['glide_ms']:.0f} ms", "a slow start" if how["att"] > 0.03 else "a quick start"]
                     + (["a quiet octave below"] if how["sub"] else []))


def lines(notes) -> list:
    """[the tune, a second line or nothing]. One synth plays one note: of notes that start together the strongest is the tune, the next is a second line
    with a voice of its own (hook_grows doubles the melody quietly an octave up) - one voice jumping between the two would yodel."""
    one, two, at = [], [], None
    for n in sorted((tuple(n[:4]) for n in notes), key=lambda n: n[0]):
        if at is None or n[0] - at >= SAME:
            at = n[0]
            one.append([n])
        else:
            one[-1].append(n)
    for i, g in enumerate(one):
        g = sorted(g, key=lambda n: (-n[3], -n[1]))
        one[i], two = g[0], two + g[1:2]
    return [one, two] if two else [one]


def octave(notes, start=0) -> int:
    """-> the shift (semitones, whole octaves from `start`) for the WHOLE part: moving single notes would break the tune."""
    lo, hi = gfunk.WHISTLE_RANGE
    tune = lines(notes)[0]                                                    # (a quiet doubling an octave up doesn't count)
    out = lambda o: sum(not lo <= n[1] + o <= hi for n in tune)
    if out(start) <= 0.15 * len(tune):                                        # it lies right: the writing decides where the tune is, not the synth
        return start
    return min((start + 12 * k for k in (0, -1, 1, -2, 2, -3, 3)), key=lambda o: (out(o), abs(o - start)))


def phrases(notes, breaks=()) -> list:
    """Joined runs of one line: [[(t, midi, length, velocity)]]. One voice: a new note ends the one before. breaks: times where a new phrase always starts
    (a hook begins with a fresh breath, so it doesn't matter what was played before it)."""
    new_ = lambda a, b: any(a < x <= b for x in breaks)
    ns, out = sorted(notes, key=lambda n: n[0]), []
    for i, (t, m, d, v) in enumerate(ns):
        d = max(0.03, d)
        if i + 1 < len(ns):
            d = min(d, ns[i + 1][0] - t)
        if out and t - (out[-1][-1][0] + out[-1][-1][2]) < JOIN and not new_(out[-1][-1][0], t):
            out[-1].append((t, m, d, v))
        else:
            out.append([(t, m, d, v)])
    return out


def _gain(v):
    return (0.25 + 0.75 * min(1.0, max(0.05, v))) ** 1.6                      # (as instruments._Synth)


def _slow(steps, tau):
    """A value that jumps, taken there smoothly (one pole: it never goes past the new value)."""
    from scipy.signal import lfilter
    a = math.exp(-1.0 / (tau * SR))
    return lfilter([1 - a], [1, -a], steps, zi=[a * steps[0]])[0]


def hand(ns, how, room=9.0, twin=None) -> dict:
    """How the player plays this phrase (ns: t from its start). The dice go by the shape of the phrase and how strongly it starts, never by the clock: a hook that
    returns gets the same hand, a verse line that returns a little stronger another one. room: seconds until the next phrase. twin: the velocity to go by (a doubled line
    moves with its tune)."""
    key = f"{how['hand']}:{','.join(str(int(round(x[1] - ns[0][1]))) for x in ns)}:{round(ns[0][3] if twin is None else twin, 3)}"
    r, n = random.Random(f"{key}:gfunk-hand"), len(ns)
    end = ns[-1][0] + ns[-1][2]
    late, x = [], r.uniform(-0.001, 0.001)
    for i in range(n):                                                        # he sits a little behind, and wanders
        x = 0.7 * x + r.gauss(0.0, 0.0011)
        late.append(min(LATE_MAX, max(-0.0015, how["lag"] + x)))
    lift, glide, vib = [0.0], [1.0], []
    for i in range(1, n):
        step, hold = abs(ns[i][1] - ns[i - 1][1]), ns[i][0] - ns[i - 1][0]
        p = how["lift"] * (1.8 if step > 7 else 0.7 if step <= 2 else 1.0) * (1.5 if ns[i][3] > ns[i - 1][3] + 0.06 else 1.0)
        lift.append(r.uniform(0.022, 0.042) if r.random() < p and hold > 0.14 else 0.0)   # the finger leaves early: no glide, the note starts anew (never in a quick flick)
        glide.append(r.uniform(0.9, 1.1) * (1 + 0.35 * min(1.0, max(0.0, step - 3) / 9)))   # further to go takes a little longer
    for i in range(n):
        hold = (ns[i + 1][0] if i + 1 < n else end) - ns[i][0]
        on = max(0.2, how["onset"] * r.uniform(0.8, 1.25))
        deep, rate, slow, skip = r.uniform(0.6, 1.2), r.uniform(-0.25, 0.25), r.uniform(0.18, 0.4), r.random() < 0.12
        vib.append((min(17.0, how["depth"] * deep) / 100.0, how["rate"] + rate, on, slow) if hold > HELD and not (skip and hold < 1.2) else None)
    bend = (r.choice((0.5, 1.0, 1.0, 2.0)), r.uniform(0.05, 0.1)) if r.random() < how["bend"] and (ns[1][0] if n > 1 else end) > 0.22 else None
    fall = (r.uniform(1.0, 3.0), r.uniform(0.12, 0.2)) if r.random() < how["fall"] and ns[-1][2] > 0.35 and room > end + 0.22 else None
    if bend and fall and n < 6:
        fall = None                                                           # one gesture is enough
    return {"late": late, "lift": lift, "glide": glide, "vib": vib, "bend": bend, "fall": fall, "last": r.uniform(0.93, 1.04), "swell": how["swell"] * r.uniform(0.7, 1.2),
            "peak": r.uniform(0.45, 0.7)}


def _plain(ns, how) -> dict:
    """The same phrase from a machine: no late notes, no lifted fingers, no bends."""
    n, end = len(ns), ns[-1][0] + ns[-1][2]
    hold = lambda i: (ns[i + 1][0] if i + 1 < n else end) - ns[i][0]
    return {"late": [0.0] * n, "lift": [0.0] * n, "glide": [1.0] * n, "vib": [(how["depth"] / 100.0, how["rate"], how["onset"], 0.25) if hold(i) > HELD else None for i in range(n)],
            "bend": None, "fall": None, "last": 1.0, "swell": 0.0, "peak": 0.5}


def pitch_curve(ns, how, n, P=None):
    """Midi pitch for every sample of a phrase (ns: notes with t from the phrase's start; P: hand()). -> (pitch, where each note starts)"""
    P = P or _plain(ns, how)
    at = [min(n - 1, int(round(x[0] * SR))) for x in ns] + [n]
    at[0] = 0
    p, cur = np.empty(n), float(ns[0][1]) - (P["bend"][0] if P["bend"] else 0.0)
    for i, x in enumerate(ns):
        k = np.arange(at[i + 1] - at[i]) / SR
        if i == 0:
            tau = P["bend"][1] / 3.0 if P["bend"] else 1e-4
        elif P["lift"][i]:
            tau = 0.0015
        else:                                                                 # 95 % of the way after the glide time, never past the note; a quick flick
            tau = min(how["glide_ms"] / 1000.0 * P["glide"][i], 0.6 * len(k) / SR) / 3.0   # (one key tapped against a held one) still gets there
        p[at[i]:at[i + 1]] = x[1] + (cur - x[1]) * np.exp(-k / max(tau, 1e-4))
        cur = p[at[i + 1] - 1] if at[i + 1] > at[i] else cur
    for i, x in enumerate(ns):
        if not P["vib"][i]:
            continue
        depth, rate, on, slow = P["vib"][i]
        last = i + 1 == len(ns)
        hold = x[2] if last else ns[i + 1][0] - x[0]
        k = np.arange(at[i + 1] - at[i]) / SR
        w = np.clip((k - on) / slow, 0.0, 1.0)
        if not last:
            w = np.minimum(w, np.clip((hold - k) / 0.08, 0.0, 1.0))          # the hand is still again before the next note
        w = w * w * (3 - 2 * w) * (0.8 + 0.2 * np.clip((k - on) / 1.2, 0.0, 1.0))   # and the wheel goes on a little while it is held
        p[at[i]:at[i + 1]] += depth * w * np.sin(2 * np.pi * rate * (k - on))
    if P["fall"]:
        k = np.arange(n) / SR - (ns[-1][0] + ns[-1][2] - 0.05)
        p -= P["fall"][0] * np.clip(k / P["fall"][1], 0.0, 1.2) ** 1.6
    return p, at


def phrase(ns, how, att=0.0, rel=None, P=None):
    """One joined run as one continuous voice -> mono float64. ns: [(t from the phrase's start, midi, length, velocity)]; P: how it is played (hand())."""
    how = dict(BASE, **how)
    P = P or _plain(ns, how)
    att, rel = max(att, how["att"]), how["rel"] if rel is None else rel
    end = ns[-1][0] + ns[-1][2]
    n = int((end + rel) * SR)
    t = np.arange(n) / SR
    pitch, at = pitch_curve(ns, how, n, P)
    f = 440.0 * 2 ** ((pitch - 69) / 12.0)
    # ---- how loud: the phrase's own level; a harder note lifts it a little; it swells and relaxes
    g = [_gain(x[3]) for x in ns]
    mid = float(np.average(g, weights=[max(0.03, x[2]) for x in ns]))
    lift = _slow(np.repeat([min(1.19, max(0.84, math.sqrt(x / mid))) for x in g], np.diff(at)), 0.025)
    if P["swell"] and end > 0.5:
        turns = max(1, int(round(end / 3.8)))
        x, pk = (np.clip(t / end, 0.0, 0.9999) * turns) % 1.0, P["peak"]
        arc = np.where(x < pk, 0.5 - 0.5 * np.cos(np.pi * x / pk), 0.5 + 0.5 * np.cos(np.pi * (x - pk) / (1 - pk)))
        lift = lift * 10 ** (P["swell"] * (arc - 0.5) / 20.0)
    level = lift.copy()
    dips = [(i, P["lift"][i] or (0.024 if ns[i][1] == ns[i - 1][1] else 0.0)) for i in range(1, len(ns))]
    for i, gap in dips:                                                       # the finger lifts (the same key again always does): heard, but the voice goes on
        if gap:
            level *= 1 - (0.6 if P["lift"][i] else 0.45) * np.exp(-((t - ns[i][0] + 0.006) / (0.6 * gap)) ** 2)
    k = min(n, max(2, int(att * SR)))
    level[:k] *= 0.5 - 0.5 * np.cos(np.pi * np.arange(k) / k)
    level *= 0.5 + 0.5 * np.cos(np.pi * np.clip((t - end) / rel, 0.0, 1.0))
    # ---- the filter: opens slowly over the phrase, follows the keys part of the way
    nb = -(-n // HOP)
    N, idx = nb * HOP, np.minimum(np.arange(nb + 1) * HOP, n - 1)
    fc_, ti = f[idx], t[idx]
    env = np.exp(-ti / how["decay"])
    for i, gap in dips:
        if P["lift"][i]:
            env = np.maximum(env, np.where(ti >= ns[i][0], 0.6 * np.exp(-np.maximum(0.0, ti - ns[i][0]) / how["decay"]), 0.0))
    if len(env) > 9:
        env = np.convolve(np.pad(env, 2, "edge"), np.ones(5) / 5, "valid")
    cut = np.minimum(CUT_MAX, _cut(how, fc_, 1 - np.exp(-ti / 0.9), env) * lift[idx] ** 1.5)
    side, det = how["side"], how["detune"]
    fp = np.concatenate((f, np.full(N - n, f[-1])))
    base = 2 * np.pi * np.cumsum(fp) / SR
    up, dn = 2 ** (det / 1200.0), 2 ** (-det / 1200.0)
    if not side:
        up = dn = 1.0
    off = 0.5 + 0.1 * (int(ns[0][1]) % 5)
    z1, z2 = np.exp(1j * base * up), np.exp(1j * (base * dn - off))
    phi = (base * (up - dn))[idx] + off                                       # how far the two oscillators are apart
    ramp = (np.arange(HOP) / HOP)[None, :]
    y, power = np.zeros((nb, HOP)), np.zeros(nb + 1)
    a, b = np.ones(N, np.complex128), np.ones(N, np.complex128)
    for h in range(1, int(TOP / f.min()) + 1):
        a *= z1
        if side:
            b *= z2
        own = _colour(how, h)
        w = own * _filter(h * fc_ / cut, how["res"]) * np.clip((TOP - h * fc_) / 2000.0, 0.0, 1.0)
        if w.max() < 1e-5:
            if own > 1e-5:
                break
            continue
        power += w ** 2 * (1 + side ** 2 + 2 * side * np.cos(h * phi)) / 2
        y += (w[:-1, None] + (w[1:] - w[:-1])[:, None] * ramp) * (a.imag + side * b.imag if side else a.imag).reshape(nb, HOP)
    if how["sub"]:                                                            # an octave below, round and quiet
        y += how["sub"] * (np.sin(base / 2) + 0.12 * np.sin(1.5 * base)).reshape(nb, HOP)
        power += how["sub"] ** 2 * 0.507
    even = 1 / np.sqrt(power + 1e-12)                                         # the two oscillators drift in colour, never in level
    y = ((even[:-1, None] + (even[1:] - even[:-1])[:, None] * ramp) * y).reshape(-1)[:n] * level
    want = sum(0.0625 * q ** 2 * (x[2] + 0.16) for q, x in zip(g, ns)) * SR   # as much sound as the same notes gave one by one: the mix stays
    return y * math.sqrt(want / (float(np.sum(y ** 2)) + 1e-12))


def play(notes, how, shift=0, att=0.0, length=1.0, breaks=()):
    """Yields (start, stereo float32) for every phrase of the part. att / length: this beat's own touch (S.design["shape"]); breaks: where the hooks start and end."""
    how = dict(BASE, **how)
    if length < 1:                                                            # only his Mixer asks for short notes here: then they are short
        notes = [(n[0], n[1], n[2] * length, n[3]) for n in notes]
    two = lines(notes)
    for line in two:
        yield from _line(line, how, shift, att, length, breaks, two[0] if line is not two[0] else None)


def _played(notes, how, shift, length, breaks, tune):
    """Every phrase as the hand plays it: (its start, notes, release, how late the first one is, the hand)."""
    runs = phrases(notes, breaks)
    for i, run in enumerate(runs):
        t0 = run[0][0]
        room = runs[i + 1][0][0] - t0 if i + 1 < len(runs) else 1e9
        ns = [(x[0] - t0, x[1] + shift, x[2], x[3]) for x in run]
        P = hand(ns, how, room, None if tune is None else min(tune, key=lambda x: abs(x[0] - t0))[3])
        t, m, d, v = ns[-1]
        d = max(d, min(d * length, room - t - JOIN)) if length > 1 else d
        d = max(0.03, min(d * P["last"], room - t - 0.03))                    # he lets go a little early or late, and always before he starts again
        ns[-1] = (t, m, d, v)
        rel = round(max(0.02, min(max(how["rel"], 0.16 if P["fall"] else 0.0), room - t - d - 0.004)), 3)   # one voice: it is silent before it starts again
        t1 = P["late"][0]
        ns = [(0.0 if j == 0 else x[0] + P["late"][j] - t1, x[1], x[2], x[3]) for j, x in enumerate(ns)]
        yield t0 + t1, tuple(tuple(round(q, 3) for q in x) for x in ns), rel, t1, P


def pitches(notes, how, shift=0, length=1.0, breaks=()):
    """The tune's pitch as it is played, glides and vibrato in it, for the MIDI export: (start, [(t, midi, length, velocity)], midi pitch per sample, where each note starts)"""
    how = dict(BASE, **how)
    if length < 1:
        notes = [(n[0], n[1], n[2] * length, n[3]) for n in notes]
    for t, ns, rel, _t1, P in _played(lines(notes)[0], how, shift, length, breaks, None):
        yield (t, ns) + pitch_curve(ns, how, int((ns[-1][0] + ns[-1][2] + rel) * SR), P)


def _line(notes, how, shift, att, length, breaks, tune):
    done = {}
    for t, ns, rel, t1, P in _played(notes, how, shift, length, breaks, tune):
        key = (ns, rel, t1)
        if key not in done:                                                   # (hooks repeat)
            y = phrase([tuple(x) for x in key[0]], how, att, rel, P).astype(np.float32)
            done[key] = np.stack([y, y], 1)
        yield t, done[key]


# 4/4  Rm91ciBub3RlcywgZm91ciBmaWxlcywgb25lIGJhci4gWW91IGZvbGxvd2VkIHRoZSBncm9vdmUgYWxsIHRoZSB3YXkgZG93bi
#      4gVGhlIGRvb3IgeW91IHdhbnQgaXMgaW4gc3R1ZGlvX21jcC5weTogaXQgc2F5cyB0aGVyZSBpcyBub3RoaW5nIHRvIHNlZS4=
#      (one line, no space. it is not a sample, it cleared itself.)
