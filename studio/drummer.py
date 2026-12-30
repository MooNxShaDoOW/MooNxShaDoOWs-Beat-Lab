"""The drummer (23 Dec, MooNxShaDoOW, drill 0:11: "it sound uneven bugged" / "make it in a way a human would play on a beat").

What he heard was a rim click: every drill beat had the same lopsided one (a 16th before nothing, then two late ones) in 90% of its bars, and
trap, phonk, plugg, g-funk and r&b had loops like it - no person plays that for three minutes. With the hats resting it stood there alone.

Now the small drums are played by somebody with two hands:
  - one hand keeps time and never just disappears: under a verse it plays less (only the beats, softly), it opens up later
  - the other hand ANSWERS: one short figure, on the same 16ths the hats use, at the end of a phrase - then it rests; the fourth time it's
    turned a little. Many beats have none at all. It never plays where nobody keeps time, never on top of the snare
  - the heavy hits (kick, snare) sit still; only the light ones breathe, a few ms, slowly - a hand drifts, it doesn't jump about
  - the beat is hit harder than what's between the beats; a hand that hits the crash isn't on the hat
Sources: native-instruments.com (drum programming 101), musicradar.com (drums like a real drummer / like a human drummer), toontrack.com."""
import math
import random

#  figures: 16ths of the two real bars a slow-counted bar is made of (trap family) / of one bar (boom bap family). Never next to the backbeat.
TWO = {"drill": ((11, 14), (14,), (19, 22), (22,), (14, 22)), "_": ((14,), (22,), (30,), (11, 14), (27, 30), (20, 22), (14, 30))}
ONE = ((6,), (10,), (14,), (6, 14), (10, 14), (7, 10), (6, 7))
CHANCE = {"drill": 0.6, "trap": 0.55, "phonk": 0.5, "plugg": 0.6, "rage": 0.2, "g-funk": 0.7, "r&b": 0.65, "boom bap": 0.35, "hip hop": 0.45, "lo-fi": 0.35, "pop": 0.35}
HAND = {"r&b": 0.6, "g-funk": 0.6, "plugg": 0.4, "trap": 0.3, "hip hop": 0.5, "boom bap": 0.5, "lo-fi": 0.6, "pop": 0.6}   # how often it is hand percussion, not a rim
LAG_MS = {"boom bap": (5, 12), "lo-fi": (6, 14), "r&b": (5, 12), "g-funk": (4, 10), "hip hop": (3, 9)}
PLACE_SAYS = {"rests": "drops out for a moment at the start of every second phrase", "late": "enters the verses step by step", "hooks": "stays on the beats in the verses and opens up in the hooks",
              "thin": "plays every other phrase of a verse lighter", "trade": "starts every verse on the beats, then opens up"}


def _bars(S, place):
    """-> (bars where the time hand is out, bars where it only plays the beats)"""
    pf = max(1, int(round(S.bpm / S.felt)))
    ph, out, thin = 4 * pf, set(), set()
    for name, b0, nb in S.sections:
        k = name.rstrip("0123456789")
        for b in range(b0, b0 + nb):
            i = b - b0
            if k == "bridge" and i < nb - pf or k == "outro" and i >= nb // 2:
                out.add(b)
            elif k == "verse":
                first = i % (2 * ph) < 2 * pf if place == "rests" else i < 2 * pf and place == "late"
                if first and not (name == "verse1" and i < 2 * pf):           # the intro leads straight into verse 1: no hole there
                    out.add(b)
                elif first or place == "late" and i < ph or place == "trade" and i < ph or place == "thin" and (i // ph) % 2 == 0 \
                        or place == "hooks" and i % ph < ph - pf:
                    thin.add(b)
    return out, thin


def play(S, seed, d, groove=None, bell=None):
    """d: this beat's timekeeper (timekeeper.py). groove / bell: his Mixer choices for the groove layer and the
    cowbell (None = the genre's way)."""
    r = random.Random(f"{seed or 1}:drummer")
    g, bar = S.genre, S.bar_s
    pf = max(1, int(round(S.bpm / S.felt)))
    ph = 4 * pf
    out, thin = _bars(S, d["place"])
    hat = ("hat", "ohat")
    before = sum(p in hat for _, p, _v in S.drums)
    lag = r.uniform(*LAG_MS.get(g, (0, 3))) / 1000.0
    p1, p2 = r.uniform(0, 6.28), r.uniform(0, 6.28)
    drift = lambda t: 0.0016 * math.sin(2 * math.pi * t / (7.3 * bar) + p1) + 0.0010 * math.sin(2 * math.pi * t / (2.6 * bar) + p2)
    sw = float(getattr(S, "swing", 0.0) or 0.0)
    crash = sorted(t for t, p, _ in S.drums if p == "crash")
    opens = sorted(t for t, p, _ in S.drums if p == "ohat")
    near = lambda ts, t, w: any(abs(t - x) < w for x in ts)
    acc = ((getattr(S, "design", None) or {}).get("groove") or {}).get("acc")
    keys = [(b0, b0 + nb) for n, b0, nb in S.sections if n.startswith("hook")]
    import true_styles
    own = true_styles.hand(S)                                                 # version 71: rage and ny drill keep their figure in a light phrase
    ring = r.random() < 0.55                                                  # phonk's cowbell ran under everything, the same three hits: now in
    ways = r.choice(((0, 18, 33), (0, 24), (0, 18, 30), (12, 30)))            # the hooks of every second beat, each beat its own figure
    new = []
    if bell is None and any(p == "cowbell" for _, p, _v in S.drums):
        S.drums = [n for n in S.drums if n[1] != "cowbell"]
        if ring:
            new += [((b + st / 48) * bar + drift(b * bar), "cowbell", 0.35 if st == ways[0] else 0.26) for a, e in keys for b in range(a, e) for st in ways if b % 2 or st != ways[-1]]
    for t, p, v in S.drums:
        b = int(t / bar + 0.02)
        x = (t - b * bar) / bar * 48
        q = round(x)
        if p in hat:
            on = q % 12 == 0
            if b in out or (b in thin and (not on or abs(x - q) > 0.4) and not (own.get("thin") and p == "hat" and q % 3 == 0 and abs(x - q) <= 0.4)):
                continue
            if b in thin and not on:
                v = v * own["thin"]
            if p == "hat" and (near(crash, t, 0.03) or near(opens, t, 0.03)):  # that hand is somewhere else
                continue
            off = x - q - (sw * 1.5 if q % 6 == 3 else 0.0)
            if abs(off) * bar / 48 < 0.0065 and q % 3 == 0:                    # an ordinary stroke (a roll keeps its own shape)
                t = b * bar + (q + (sw * 1.5 if q % 6 == 3 else 0.0)) * bar / 48 + lag * 0.5 + drift(t)
                v = v * ((1.0 if acc == "off" else 1.06) if on else (1.02 if acc == "off" else own.get("between", 0.86)) if q % 6 == 0 else 0.72) * (0.8 if b in thin else 1.0) * (1.0 + 0.05 * math.sin(2 * math.pi * (b % ph + x / 48) / ph + p2))
        new.append((max(0.0, t), p, v))
    # the other hand
    want = {"off": 0.0, "less": 0.35, "normal": max(0.75, CHANCE.get(g, 0.4)), "more": 1.0}.get(groove, CHANCE.get(g, 0.4))
    said = None
    if r.random() < want:
        figs = TWO.get(g, TWO["_"]) if pf > 1 else ONE
        fig = r.choice(figs)
        part = "perc" if r.random() < HAND.get(g, 0.0) else "rim"
        every = r.choice((2, 2, 4))                                           # answers every 2nd or every 4th bar he counts
        turn = r.choice([f for f in figs if f != fig and len(set(f) ^ set(fig)) <= 2] or [fig])
        where = "both" if groove == "more" else r.choice(("hook", "both", "both"))
        full = {int(t / bar + 0.02) for t, p, _ in new if p in hat} - thin
        snare = sorted(t for t, p, v in new if p in ("snare", "clap"))
        busy = sorted(t for t, p, _ in new if p in ("rim", "perc", "scratch", "chop", "cowbell"))
        hits = []
        for name, b0, nb in S.sections:
            k = name.rstrip("0123456789")
            if k not in ("hook", "verse") or (k == "verse" and where == "hook"):
                continue
            for f0 in range(0, nb // pf):                                     # f0 = the bar he counts
                if (f0 + 1) % every or (k == "verse" and (f0 // 4) % 2 == 0 and groove != "more"):
                    continue
                last = (f0 + 1) % 8 == 0
                for i, s in enumerate(turn if last else fig):
                    b = b0 + f0 * pf + s // 16
                    if b not in full:
                        continue
                    st = (s % 16) * 3
                    t = b * bar + (st + (sw * 1.5 if st % 6 == 3 else 0.0)) * bar / 48 + lag + drift(b * bar)
                    if near(snare, t, 0.09) or near(busy, t, 0.09):
                        continue
                    hits.append((t, part, (0.42 if i == len(turn if last else fig) - 1 else 0.3) * (1.0 if k == "hook" else 0.85)))
        if hits:
            new += hits
            said = f"{'hand percussion' if part == 'perc' else 'a rim'} answers with {len(fig)} soft hit{'s' if len(fig) > 1 else ''} every {every} bars" \
                + (" in the hooks" if where == "hook" else "")
    S.drums = sorted(new, key=lambda n: n[0])
    left = {int(t / bar + 0.02) for t, p, _ in S.drums if p in hat}
    S.drummer = said or ("the hand drums carry the groove, nothing on top of them" if any(p == "perc" for _, p, _v in S.drums) else "no extra percussion in this beat")
    return {"hits": [before, sum(p in hat for _, p, _v in S.drums)], "bars": round(len(left) / max(1, S.n_bars), 2)}
