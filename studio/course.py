"""Version 68 - every beat has a course of its own: when the drums come, how often the hats and the kick rest, how it ends.

Measured on real instrumentals, bar by bar (song_courses.json, only counts, no songs and no names in it), and on our own beats. Records differ widely: drums from the first second
or after half a minute, a kick that never leaves or one that is gone for a third of the song. Ours all lay in one narrow band: drums after 7-14 seconds, hats missing in 23% of the
bars where records miss them in 5%, and 14 seconds without drums at the end where records have 3. Each habit was right by itself; every beat having the same ones was not.

So a beat takes the habits of one record of its genre - those of a kindred genre now and then - and not the ones the last beats had. The hooks are not touched here."""
import json
import os
import random

E = .03
KIN = [("trap", "dark trap", "trap soul", "detroit", "milwaukee", "jerk", "memphis rap", "crunk"), ("drill", "chicago drill", "uk drill", "ny drill", "jersey drill", "jerk drill"), ("rage", "plugg", "dark plugg", "pluggnb"),
       ("phonk", "drift phonk", "brazilian phonk", "memphis rap"), ("boom bap", "jazz rap", "hip hop", "lo-fi", "jazzhop"), ("g-funk", "modern west coast", "hip hop", "new orleans bounce"),
       ("r&b", "neo soul", "trap soul", "new jack swing"), ("pop", "dance pop", "synth-pop"), ("house", "deep house", "tech house", "afro house", "jersey club")]
_table = {}


def table():
    if not _table:
        try:
            with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "song_courses.json"), encoding="utf-8") as fh:
                _table.update(json.load(fh)["courses"])
        except Exception:
            return {}
    return _table


def choose(genre, style, seed, last=()):
    """One record's habits: {"in": first kick (s), "tail": seconds after the last one, "hats" / "kick": % of the bars without, "breaks": kick away for four bars or more, "bass": bars it waits}"""
    t, me = table(), style if style in table() else genre
    r = random.Random(f"{seed or 1}:course")
    kin = {k for f in KIN if me in f for k in f if k != me}
    rows = [(x, 3.0) for x in t.get(me, ())] + [(x, 3.0 / max(1, sum(len(t.get(k, ())) for k in kin)) * max(1, 5 - len(t.get(me, ())))) for k in sorted(kin) for x in t.get(k, ())]
    if not rows:
        return None
    far = lambda x: min((abs(x["in"] - q["in"]) / 8 + abs(x["tail"] - q["tail"]) / 8 + abs(x["hats"] - q["hats"]) / 10 + abs(x["kick"] - q["kick"]) / 10 for q in last if q), default=9)
    return dict(r.choices([x for x, _ in rows], [w * (.15 if far(x) < 1 else 1) for x, w in rows])[0])


def form(secs, genre, style, seed, last=(), gf=False, bar=0.0):
    """The same sections, the same length: a record that stops with its last hook gives its goodbye to the opening (the first hook still comes within a minute)."""
    C = choose(genre, style, seed, last)
    if not C or gf or C["tail"] > 5 or len(secs) < 4 or not secs[0][0].startswith("intro") or not secs[-1][0].startswith("outro") or not secs[-2][0].startswith("hook"):
        return secs
    n = secs[0][1] + secs[-1][1]
    if n > 8 or bar * n > 16 or (secs[1][0].startswith("hook") and n > 4) or bar * (n + sum(x[1] for x in secs[1:next((i for i, x in enumerate(secs) if x[0].startswith("hook")), 1)])) > 58 or random.Random(f"{seed or 1}:last word").random() >= .5:
        return secs
    return [(secs[0][0], n)] + [tuple(x) for x in secs[1:-1]]


def _at(ns, a, b):
    return [n for n in ns or [] if a - E <= n[0] < b - E]


class _Bars:
    """The beat in the bars people count."""

    def __init__(self, S):
        self.S, self.pf = S, max(1, int(round(S.bpm / S.felt)))
        self.T, self.n = S.bar_s * self.pf, S.n_bars // self.pf
        self.sec = [next((s for s in S.sections if s[1] <= i * self.pf < s[1] + s[2]), S.sections[-1]) for i in range(self.n)]
        self.hook = [s[0].startswith("hook") for s in self.sec]

    def of(self, i, *who):
        return [d for d in _at(self.S.drums, i * self.T, (i + 1) * self.T) if d[1] in who]

    def count(self, *who):
        return [len(self.of(i, *who)) for i in range(self.n)]

    def cut(self, i, *who):
        a, b = i * self.T - E, (i + 1) * self.T - E
        self.S.drums = [d for d in self.S.drums if not (d[1] in who and a <= d[0] < b)]

    def lay(self, i, src, *who, soft=1.0):
        """Bar i gets these players from bar src."""
        self.cut(i, *who)
        self.S.drums = sorted(self.S.drums + [(max(0.0, d[0] + (i - src) * self.T), d[1], d[2] * soft) + tuple(d[3:]) for d in self.of(src, *who)], key=lambda d: d[0])

    def leads(self, i):
        """The bar right before a hook: it has its own way of leading in."""
        return i + 1 < self.n and self.hook[i + 1] and not self.hook[i]


    def spare(self, kicks, usual, more):
        """May the kick stay away for so many bars more? It carries the verses: a quarter of them at most without it."""
        v = [i for i in range(self.n) if self.sec[i][0].startswith("verse")]
        left = (sum(kicks[i] for i in v) - more * usual) / max(1, len(v) * self.pf)
        T = self.S.bar_s                                                      # (counted in the short bars too: one kick in half a bar is nearly none)
        few = [b for s in self.S.sections if s[0].startswith("verse") for b in range(s[1], s[1] + s[2]) if sum(d[1] == "kick" for d in _at(self.S.drums, b * T, (b + 1) * T)) <= 1]
        return len(few) + more * self.pf < .25 * max(1, len(v) * self.pf) and left >= (1.55 if self.S.genre == "pop" else 1.75)


KICK, HATS, BACK = ("kick",), ("hat", "ohat"), ("snare", "clap", "rim")


def _usual(c):
    on = sorted(x for x in c if x)
    return on[len(on) // 2] if on else 0


def _src(B, i, full, *who):
    """A bar of the same place in its four, with these players in it: from the same section first."""
    can = [q for q in range(B.n) if full[q] and not B.leads(q) and q != i]
    return min(can, key=lambda q: ((q - i) % 4 != 0, B.sec[q] is not B.sec[i], B.hook[q], (q - i) % 2 != 0, abs(q - i)), default=None)


def play(S, seed, last=(), style="", strict=False, named=()):
    """strict: the drums play straight through (the Mixer): nothing is taken away then. -> what was done, in words"""
    C = choose(S.genre, style, seed, last)
    if not C or S.n_bars < 16:
        return ""
    r, B, said = random.Random(f"{seed or 1}:course2"), _Bars(S), []
    S.design["course"], was = C, list(S.drums)
    T, pf = B.T, B.pf
    kicks = B.count(*KICK)
    uk = _usual(kicks)
    if not uk:
        return ""
    full = [k >= .5 * uk for k in kicks]
    first = next((i for i, x in enumerate(full) if x), 0)
    # 1. how it starts
    intro = S.sections[0] if S.sections[0][0].startswith("intro") else None
    if intro and C["in"] <= 3 and not strict:
        i1 = intro[2] // pf
        src = [_src(B, i, full, *KICK) for i in range(i1)]
        if all(q is not None for q in src):
            for i, q in enumerate(src):
                if not B.of(i, *KICK):
                    B.lay(i, q, *KICK, *BACK, *HATS, soft=.94)
            if C["bass"] < 2 and not getattr(S, "gf", False):
                _bass_on(S, intro[1], intro[1] + intro[2])
            said.append("the drums are there from the first bar")
            first = 0
    elif C["in"] >= 16 and not strict and first * T < C["in"] - 6 and not B.hook[first] and B.sec[first][2] // pf >= 8 and B.spare(kicks, uk, 4):
        both, low = r.random() < .8, r.random() < 0.61                            # of 56 records with a late kick the snare waited too in 44; the hats were often there before
        for i in range(first, first + 4):
            B.cut(i, *(KICK + BACK if both else KICK))
        if both and low and not getattr(S, "gf", False):                      # ... and the bass in 34
            S.notes["bass"] = [n for n in S.notes.get("bass") or [] if not first * T - E <= n[0] < (first + 4) * T - E]
        said.append("the drums wait for four bars more" if both else "the kick waits for four bars more")
        first += 4
    # 2. the bass that waits
    if C["bass"] >= 2 and not strict and first < B.n and B.sec[first][0].startswith("verse") and B.sec[first][2] // pf >= 8:
        a = B.sec[first][1] // pf
        S.notes["bass"] = [n for n in S.notes.get("bass") or [] if not a * T - E <= n[0] < (a + 4) * T - E]
        said.append("the bass comes in after four bars")
    # 3. how it ends
    end = S.sections[-1]
    if C["tail"] <= 5 and end[0].startswith("outro"):
        a, z = end[1] // pf, (end[1] + end[2]) // pf
        done = 0
        for i in range(a, min(z, B.n)):
            if B.count(*KICK)[i] < .5 * uk:
                q = _src(B, i, full, *KICK)
                if q is not None:
                    B.lay(i, q, *KICK, *BACK, *HATS, soft=.95)
                    done += 1
        if done:
            _bass_on(S, a * pf, min(z * pf, S.n_bars))
            said.append("the drums play to the end")
    # 4. the kick: played through, or away for a while
    _rest(S, B, r, C, "kick", KICK, C["kick"], first, said, strict)
    # 5. the hats
    _rest(S, B, r, C, "hats", HATS, C["hats"], first, said, strict)
    _tidy(S, was)
    return "this beat's course: " + ", ".join(said) if said else ""


def _tidy(S, was):
    """What the moved bars may have broken: a section still ends with its turn, and a drummer has two hands."""
    T, who = S.bar_s, KICK + HATS + BACK + ("perc",)
    see = lambda ds, b: {(d[1], round((d[0] - b * T) / T * 32)) for d in _at(ds, b * T, (b + 1) * T) if d[1] in who}
    for name, b, n in S.sections:
        z = b + n - 1
        if name.startswith(("verse", "hook")) and n >= 4 and see(S.drums, z) == see(S.drums, z - 2) and see(was, z) not in (see(was, z - 2), see(S.drums, z - 2)):
            S.drums = sorted([d for d in S.drums if not z * T - E <= d[0] < (z + 1) * T - E] + _at(was, z * T, (z + 1) * T), key=lambda d: d[0])
        if name.startswith(("verse", "hook")) and n >= 4 and see(S.drums, z) == see(S.drums, z - 2) and see(was, z) != see(was, z - 2):   # (the bar it differed from is a full one now: the hats let go of the last beat)
            S.drums = [d for d in S.drums if not (d[1] in HATS and (z + .75) * T - E <= d[0] < (z + 1) * T - E)]
    out, D = [], sorted(S.drums, key=lambda d: d[0])
    stick = {"snare": "snare", "clap": "snare", "hat": "hat", "ohat": "ohat", "rim": "rim", "perc": "perc", "crash": "crash"}
    for d in D:
        near = [x for x in out[-8:] if d[0] - x[0] < .015]
        if d[1] in stick and len({stick[x[1]] for x in near if x[1] in stick} | {stick[d[1]]}) > 2:
            less = next((x for x in near + [d] if x[1] in ("hat", "ohat")), next((x for x in near + [d] if x[1] in ("perc", "rim")), d))
            if less is d:
                continue
            out.remove(less)
        out.append(d)
    S.drums = out


def _bass_on(S, a, z):
    """The bass goes on under drums that go on: a bar it already played over the same chord."""
    import movement as MV
    have = MV._bars_of(S, "bass")
    for b in range(a, z):
        if not _at(S.notes.get("bass"), b * S.bar_s, (b + 1) * S.bar_s) and have.get(str(S.chords[b])):
            MV._lay(S, "bass", b, b + 1, have, .95)


def _rest(S, B, r, C, name, who, want, first, said, strict):
    c = B.count(*who)
    u = _usual(c)
    if not u:
        return
    low = .5 if name == "kick" else .3
    span = [i for i in range(first, B.n) if i < (S.sections[-1][1] // B.pf if S.sections[-1][0].startswith("outro") else B.n) or c[i]]
    gone = [i for i in span if c[i] < low * u]
    share = lambda g: 100.0 * len(g) / max(1, len(span))
    want = min(want, 30 if name == "kick" else 45)
    if share(gone) > want + 2:                                                # more rests than this record would have: some of them are played
        holes = [i for i in gone if not B.hook[i] and not B.leads(i) and (name == "kick" or B.of(i, *BACK, *KICK))]
        runs = []
        for i in holes:
            if runs and runs[-1][-1] == i - 1:
                runs[-1].append(i)
            else:
                runs.append([i])
        r.shuffle(runs)
        full, n = [x >= low * u for x in c], 0
        for run in runs:
            if share(gone) <= want + 1:
                break
            a, z = run[0], run[-1]
            on = B.count(*who)
            while a > 0 and on[a - 1]:
                a -= 1
            while z + 1 < B.n and on[z + 1]:
                z += 1
            if name == "hats" and (z - a + 1) * B.T > 72:                      # (a breath now and then: nobody plays for minutes without one)
                continue
            for i in run:
                q = _src(B, i, full, *who)
                if q is not None:
                    B.lay(i, q, *who, soft=.97)
                    gone.remove(i)
                    n += 1
        if n:
            said.append(f"the {name} play on" if name == "hats" else "the kick plays on")
    elif share(gone) < want - 6 and not strict:                               # fewer: four bars without, late in the beat first, never two in a row
        spots = []
        for s in S.sections[::-1]:
            a, n = s[1] // B.pf, s[2] // B.pf
            if s[0].startswith(("verse", "bridge")) and n >= 8 and a >= first:
                spots += [q for q in ([a, a + 4] if name == "hats" else [a + 4 if n >= 12 else a]) if q + 4 <= a + n]
        most, took = (3 if want > 25 else 2 if want > 14 else 1), []
        for q in spots:
            if len(took) >= most or share(gone) >= want - 3:
                break
            if any(abs(q - x) < 8 for x in took) or any(i in gone for i in range(q - 1, q + 5)) or name == "kick" and not B.spare(B.count(*who), u, 4):
                continue
            near = lambda x: not 0 <= x < S.n_bars or any(d[1] in who for d in _at(S.drums, x * S.bar_s, (x + 1) * S.bar_s))
            if not (near(q * B.pf - 1) and near((q + 4) * B.pf)):               # (half a bar is missing right beside it already)
                continue
            keep = 1 if B.leads(q + 3) else 0
            for i in range(q, q + 4 - keep):
                B.cut(i, *who)
                gone.append(i)
            took.append(q)
        if took:
            said.append(f"{len(took)} time{'s' if len(took) > 1 else ''} four bars without {'hats' if name == 'hats' else 'the kick'}")


def say(S):
    return ""
