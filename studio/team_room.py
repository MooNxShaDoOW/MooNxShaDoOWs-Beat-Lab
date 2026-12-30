"""The team room (23 Dec, MooNxShaDoOW: "i want team producer head of quality session player to know each genre and instruments in
detail i want them to be experts and perfect in the way they work together to produce high quality genre faithful and varied beats").

Before, one beat was written, played and mastered, and only then judged - nobody could act on what the team said. Writing a beat on
paper takes 0.06 s and playing it 25 s, so now the team writes many DRAFTS, each expert judges every draft on paper, they agree on
one, and only that one is played:

  Producer         the groove and the form: kick, snare, hats, bass, hooks bigger than verses, something new every few bars
  Session Player   the playing: is it playable, do the parts leave each other room, do the chords move smoothly
  Head of Quality  is it really this genre, is the melody worth remembering, is it different from the last beats - and he decides

A draft that breaks one of the genre's MUSTS can't win. Among the drafts that are as good as the best, the dice choose - so the team
never falls into one taste. What each genre needs is EXPERT below: every number is a range (what release beats of the genre do),
from the guides in SOURCES and genre_dna.py. Any number of drafts gives the same beat back from the winner's seed."""
import math
import random
import statistics

import gfunk as GF
import rnbpop as RP

DRAFTS = 16
EXTRA = 12                                                  # g-funk from version 41: so many drafts more while none passes its check (gfunk.py)
FAULT = (30.0, 3.0)                                         # what a failed g-funk check costs, and each one: more than any mark can win back

SOURCES = {
    "drill": ["https://beatstorapon.com/blog/how-to-make-a-drill-beat-bpm-808s-drums/", "https://audio.com/blog/how-to-make-a-drill-beat",
              "https://violetrecording.com/how-to-make-uk-drill-beats/"],
    "trap": ["https://artistrack.com/how-to-make-trap-beats-step-by-step/", "https://flypaper.soundfly.com/produce/10-tips-for-making-your-first-trap-beat/"],
    "phonk": ["https://beatstorapon.com/blog/how-to-make-a-phonk-beat/", "https://melodics.com/blog/producers-guide-to-phonk-music", "https://audio.com/blog/what-is-phonk-music"],
    "rage": ["https://musicproductionwiki.com/articles/how-to-make-rage-beats"],
    "plugg": ["https://www.reasonstudios.com/news/post/how-to-make-plugg-beats", "https://en.wikipedia.org/wiki/Plugg", "https://blog.native-instruments.com/pluggnb-music/"],
    "g-funk": ["https://en.wikipedia.org/wiki/G-funk", "https://www.melodigging.com/genre/g-funk", "https://www.sweetwater.com/insync/?p=232564",
               "https://www.syntorial.com/preset-recipe/dr-dre-nuthin-but-a-g-thang-lead/", "https://www.musicradar.com/tuition/tech/how-to-make-a-dr-dre-gin-juice-style-lead-sound-211693",
               "https://flypaper.soundfly.com/?p=8093", "https://chadkiser.com/2018/10/05/conversations-with-chad-colin-wolfe-talks-making-the-chronic-with-dr-dre-working-with-2pac-mc-breed/",
               "https://www.modernbeats.com/hit-talk/dr-dre-nuthin-but-a-g-thang-learn-mix-production/", "studio/gfunk.py (measured on 9 real songs)"],
    "boom bap": ["https://beatstorapon.com/blog/how-to-make-a-boom-bap-beat/", "https://blog.native-instruments.com/what-is-boom-bap", "https://en.wikipedia.org/wiki/Boom_bap"],
    "lo-fi": ["https://audio.com/blog/how-to-make-lofi-music", "https://splice.com/blog/lo-fi-hip-hop-beat-10-minutes", "https://mixedinkey.com/captain-plugins/wiki/how-to-make-lofi-hip-hop/"],
    "hip hop": ["https://flypaper.soundfly.com/produce/the-importance-of-theme-and-variation-in-hip-hop-beat-making/", "https://blog.soundtrap.com/?p=1604"],
    "r&b": ["https://www.audeobox.com/learn/fl-studio/how-to-make-rnb-beats-in-fl-studio/", "https://output.com/blog/rnb-type-beat", "https://violetrecording.com/how-to-make-rnb-music/"],
    "pop": ["https://www.izotope.com/en/learn/music-production-tips-to-create-contrast-between-verse-and-chorus?page=50", "https://www.masteringthemix.com/blogs/learn/how-to-give-your-chorus-a-bigger-impact"],
}

# what each expert knows about each genre, in one line (shown in the report) ...
KNOWS = {
    "drill": ("the snare moves across two bars and the 808 slides into important notes, never all the time", "a cold short motif, cello-low strings and piano; silence is part of it",
              "a trap loop with a darker piano is not drill"),
    "trap": ("half-time drums, hats that change speed, bass and kick as one; take things out of the verse", "a few notes with room around them", "4-8 notes in a 4-bar loop is plenty; busy keys ruin it"),
    "phonk": ("driving drums, distorted bass, crashes", "a short minor or Phrygian motif, repeated; one sound per job", "dark and dirty, not polished"),
    "rage": ("short hard bass, fast hats, loud and dense", "short stabs on synths, never long smooth lines", "a hypnotic synth loop; energy over harmony"),
    "plugg": ("sparse drums, few hats, crashes and rims, space", "lush soft chords under a sparkling simple melody", "dreamy and light; heavy or crowded is wrong"),
    "g-funk": (f"snare and clap on 2 and 4, {GF.KICKS_BAR[0]:g} to {GF.KICKS_BAR[1]:g} kicks a bar, soft eighth hats close to straight, {GF.TEMPO[0]}-{GF.TEMPO[1]} BPM, at most {GF.VERSE_PARTS} parts under a voice",
               "one gliding lead played with one hand, a short bass riff that lets go, few soft Rhodes chords, muted guitar chops",
               "the whistle (around C5-C6), the talk box or the synth lead IS the genre; smooth and roomy, a dark trap mood is wrong"),
    "boom bap": ("kick and snare are the song: swing, ghost notes, 2 and 4", "sampled-sounding jazz and soul chords, a smooth walking bass", "few parts, all rhythm; 808 slides and hat rolls are wrong"),
    "lo-fi": ("a simple, late, swung kit that never asks for attention", "7th and 9th chords close together, a modest melody on top", "warm and small; it may repeat, but something is added or taken away every 8 bars"),
    "hip hop": ("a firm backbeat and one strong loop with small changes", "one instrument owns the theme, the others answer", "small variations matter most in a minimal beat"),
    "r&b": ("soft drums behind the beat, quiet hats, a round bass", "extended chords where each finger moves to the nearest key", "space for a voice; bare triads sound thin here"),
    "pop": ("a clear lift into the chorus: more parts, higher, wider", "a singable melody in small steps", "if the chorus doesn't feel bigger, it isn't one"),
}

# ... and the numbers they measure a draft with: (ideal from, ideal to) - outside it the score falls off over about one more range
#  lead   melody notes per bar you count (hook)      space  share of the hook where the melody is silent
#  hats / kicks / bass   hits per real bar           rest   share of bars where the bass lets go for at least a beat
#  low    different bass notes                       ext    different notes in a chord
#  lift   how much more happens in a hook (dB)       hook / verse   melodic parts sounding at once
EXPERT = {
    "drill":    dict(lead=(2, 5), space=(.35, .75), hats=(4.5, 7), kicks=(1.2, 2.3), bass=(1.5, 3), rest=(.25, .9), low=(3, 7), ext=(3, 3.6), lift=(3, 8), hook=(3, 5), verse=(1, 3), slides=(.6, 3)),
    "trap":     dict(lead=(2, 6), space=(.3, .75), hats=(5.5, 9), kicks=(1.4, 2.6), bass=(1.4, 2.8), rest=(.25, .9), low=(3, 7), ext=(3, 3.6), lift=(3, 8), hook=(3, 5), verse=(1, 3), slides=(.0, 3)),
    "phonk":    dict(lead=(4, 9), space=(.15, .6), hats=(4.5, 8), kicks=(1.4, 3), bass=(1.4, 3), rest=(.2, .9), low=(2, 6), ext=(3, 3.6), lift=(3, 8), hook=(3, 5), verse=(1, 3), slides=(.0, 2)),
    "rage":     dict(lead=(5, 11), space=(.1, .6), hats=(8, 12), kicks=(1.5, 3), bass=(1.5, 3), rest=(.2, .9), low=(1, 5), ext=(3, 3.6), lift=(2.5, 7), hook=(3, 5), verse=(2, 4), slides=(.0, 3)),
    "plugg":    dict(lead=(3, 8), space=(.2, .7), hats=(2, 4.5), kicks=(1, 2), bass=(1, 2.2), rest=(.25, .9), low=(3, 7), ext=(3.4, 5), lift=(2.5, 7), hook=(3, 5), verse=(1, 3), slides=(.0, 2)),
    "g-funk":   dict(lead=(3, 6), space=(.05, .5), hats=(7, 11), kicks=(1.7, 2.8), bass=(2.3, 4.5), rest=(.1, .9), low=(4, 8), ext=(3.6, 5), lift=(3, 8), hook=(4, 6), verse=(2, 4)),
    "boom bap": dict(lead=(2, 5), space=(.15, .65), hats=(5.5, 8), kicks=(1.8, 3), bass=(1.6, 3.6), rest=(.15, .9), low=(4, 8), ext=(3.6, 5), lift=(2.5, 7), hook=(3, 5), verse=(1, 3)),
    "lo-fi":    dict(lead=(2, 5), space=(.15, .65), hats=(5, 7.5), kicks=(1.5, 2.6), bass=(1.4, 3), rest=(.2, .95), low=(4, 8), ext=(3.8, 5.2), lift=(1.5, 5), hook=(3, 5), verse=(1, 3)),
    "hip hop":  dict(lead=(3, 6), space=(.1, .6), hats=(5, 8), kicks=(1.7, 3), bass=(1.5, 3.3), rest=(.15, .9), low=(4, 8), ext=(3, 4.4), lift=(3, 8), hook=(3, 5), verse=(1, 3)),
    "r&b":      dict(lead=(2, 5), space=(.15, .65), hats=(3.5, 6), kicks=(1.4, 2.4), bass=(1.5, 4), rest=(.15, .9), low=(4, 8), ext=(4, 5.5), lift=(1.5, 5), hook=(3, 6), verse=(2, 4)),
    "pop":      dict(lead=(4, 8), space=(.05, .5), hats=(5, 8), kicks=(2, 4), bass=(2, 4.2), rest=(.05, .9), low=(4, 8), ext=(3, 4), lift=(3, 9), hook=(4, 6), verse=(2, 4)),
}
#  variety 24: the kick plays a real line now (grooves.sentence) - what the genre needs, per bar, and the 808 that follows it
KICKS24 = {"trap": (2, 3.6), "drill": (1.8, 3), "phonk": (2, 3.6), "rage": (2, 4), "plugg": (1.5, 2.6), "g-funk": (2.1, 3.6), "boom bap": (2.1, 3.6), "hip hop": (2.1, 3.6), "lo-fi": (1.8, 3),
           "r&b": (1.8, 3), "pop": (2.1, 4.4)}


def expert(genre, style=""):
    """What the team wants of this genre (and style), as tuned (tuning.py)."""
    import tuning
    X = tuning.over("team", genre, EXPERT.get(genre) or EXPERT["hip hop"])
    if style:
        import styles as STY
        X = {**X, **STY.expert(style)}
    return X


def low_from(S, least):
    """How many different bass notes are enough for this beat. A loop of two chords has two roots: every root and one note more is a bass line,
    not a poor one (the ranges were written when nearly every loop had four chords)."""
    roots = {(S.tonic + sc[d % 7]) % 12 for d, sc in S.chords[:max(1, S.n_bars)]}
    return min(least, len(roots) + 1)


def kicks(genre):
    import tuning
    return tuning.over("team", genre, {"kicks": KICKS24.get(genre)}).get("kicks")


WORDS = {"lead": "melody notes per bar", "space": "silence in the melody", "hats": "hats per bar", "kicks": "kicks per bar", "bass": "bass notes per bar", "rest": "the bass rests",
         "low": "different bass notes", "ext": "notes in a chord", "lift": "hooks bigger than verses", "hook": "parts in a hook", "verse": "parts in a verse", "slides": "bass slides",
         "smooth": "chords move smoothly", "room": "parts leave each other room", "blend": "instruments that belong together", "playable": "playable by real players", "steps": "a singable melody",
         "memory": "a melody worth remembering", "evolve": "something new every 8 bars", "faithful": "the genre's own sounds", "fresh": "different from the last beats", "hats_move": "hats that change speed",
         "backbeat": "the snare where the genre wants it", "kick_bass": "kick and bass together", "twice": "the hook stays the same hook", "voice": "room for a voice in the hook"}
WHO = {"Producer": ("hats", "kicks", "bass", "rest", "slides", "lift", "hook", "verse", "evolve", "twice", "hats_move", "backbeat", "kick_bass"),
       "Session Player": ("space", "voice", "smooth", "room", "blend", "playable", "low", "ext"),
       "Head of Quality": ("lead", "steps", "memory", "faithful", "fresh")}
WEIGHT = {"memory": 2.0, "faithful": 2.0, "fresh": 1.6, "lift": 1.6, "evolve": 1.5, "room": 1.4, "blend": 1.2, "backbeat": 1.5, "space": 1.2, "voice": 1.8}
MUSTS = {"drill": ("backbeat", "slides", "faithful"), "trap": ("backbeat", "hats_move", "faithful"), "phonk": ("backbeat", "faithful"), "rage": ("backbeat", "faithful", "hats"),
         "plugg": ("backbeat", "faithful", "hats"), "g-funk": ("backbeat", "faithful", "ext"), "boom bap": ("backbeat", "faithful", "ext"), "lo-fi": ("backbeat", "faithful", "ext"),
         "hip hop": ("backbeat", "faithful"), "r&b": ("backbeat", "faithful", "ext"), "pop": ("backbeat", "faithful", "lift")}
MEL = ("lead", "counter", "arp", "chords", "double", "pad")


def _in(x, r):
    """1 inside the range, falling to 0 over about one more range outside it."""
    lo, hi = r
    w = max(0.6 * (hi - lo), 0.25 * abs(hi) + 1e-9)
    d = lo - x if x < lo else x - hi if x > hi else 0.0
    return max(0.0, 1.0 - d / w)


def measure(S):
    """What a draft is, in numbers (from its notes alone)."""
    import genre_dna as GD
    import instrument_book as IB
    g, bar = S.genre, S.bar_s
    pf = max(1, int(round(S.bpm / S.felt)))
    fb = pf * bar
    n = max(1, S.n_bars)
    secs = [(nm.rstrip("0123456789"), nm, b0, nb) for nm, b0, nb in S.sections]
    at = lambda kind: [(b0 * bar, (b0 + nb) * bar) for k, _, b0, nb in secs if k == kind and nb]
    hooks = at("hook") or at("bridge") or at("verse")
    verses = at("verse") or hooks
    plan = getattr(S, "form_plan", None) or {}
    club = plan.get("kind") == "club"                                         # version 48: a form for DJs is read as it was meant (club_form.py)
    if club:
        hooks = [(b0 * bar, (b0 + nb) * bar) for b0, nb in plan["drops"]] or hooks
        verses = [(b0 * bar, (b0 + nb) * bar) for b0, nb in plan["grooves"]] or hooks
    if plan.get("kind") == "no hook":                                         # version 49: its verses are the song, not the short breaks between them (genre_ways.py)
        hooks = verses
    inside = lambda t, sp: any(a - 0.03 <= t < b - 0.03 for a, b in sp)
    dur = lambda sp: sum(b - a for a, b in sp) or 1.0
    M = {}
    count = lambda p: sum(1 for _, q, _v in S.drums if q == p)
    play = max(1.0, n - sum(nb for k, _, _b, nb in secs if k in ("intro", "outro")))
    v16 = ((getattr(S, "replay", None) or {}).get("variety") or 1) >= 16
    cym = ("hat", "ohat") if "on_beat" in ((getattr(S, "design", None) or {}).get("house") or {}) or RP.counts(S) else ("hat",)   # version 41: in house the open hat keeps the time. Bars
    #  with only open hats count too, or a beat with two closed hats in all reads as 80 hats a bar (its open hats were in the sum, their bars were not)
    hb = len({int(t / bar + 0.02) for t, q, _ in S.drums if q in cym}) if v16 else play   # (the timekeeper rests now: counted where it plays)
    M["hats"], M["kicks"] = (count("hat") + (count("ohat") if getattr(S, "drummer", None) else 0)) / max(1.0, hb), count("kick") / play
    if club:                                                                  # (its intro and outro are drums and its breakdown has no kick: counted where the kick is meant to play)
        on_ = hooks + ([] if verses is hooks else verses)
        M["kicks"] = sum(1 for t, q, _ in S.drums if q == "kick" and inside(t, on_)) / max(1.0, dur(on_) / bar)
    # the lead (or whoever carries the tune)
    tune = next((p for p in ("lead", "counter", "arp") if S.notes.get(p)), "chords")
    L = sorted(x for x in S.notes.get(tune) or [] if inside(x[0], hooks))
    if (getattr(S, "design", None) or {}).get("hook_grows"):                  # the tune itself, not its quiet double an octave up
        by_ = {}
        for x in L:
            k = round(x[0], 2)
            if k not in by_ or x[3] > by_[k][3]:
                by_[k] = x
        L = sorted(by_.values())
    M["lead"] = len({round(x[0], 2) for x in L}) / (dur(hooks) / fb)
    cov, end = 0.0, -1.0
    for x in L:
        a, b = max(end, x[0]), x[0] + min(x[2], 1.5 * bar / 4)
        if b > a:
            cov, end = cov + b - a, b
    M["space"] = max(0.0, 1.0 - cov / dur(hooks))
    if v16 and L:
        M["voice"] = min(1.0, M["space"] / 0.5)                               # half of every hook is the singer's
        if plan.get("riff"):                                                  # version 49: drift phonk's cowbell IS the hook; the singer has the verses (genre_ways.py)
            import genre_ways as GW
            M["voice"] = GW.voice_room(S)
    iv = [abs(b[1] - a[1]) for a, b in zip(L, L[1:]) if b[0] - a[0] < bar]
    M["steps"] = 1.0 - abs((sum(i <= 4 for i in iv) / len(iv) if iv else 0.5) - 0.72) / 0.5
    # memory: a phrase comes back (rhythm), but not every time as an exact copy
    ph = {}
    for x in L:
        ph.setdefault(int(x[0] / fb + 0.02), []).append((round((x[0] % fb) / fb * 16), x[1]))
    rh = [tuple(sorted({q[0] for q in v})) for v in ph.values()]
    ex = [tuple(sorted(v)) for v in ph.values()]
    near = lambda a, b: len(set(a) & set(b)) / max(1, len(set(a) | set(b)))
    if len(rh) >= 4:
        back = statistics.mean(max(near(r, o) for j, o in enumerate(rh) if j != i) for i, r in enumerate(rh))
        shapes = len(set(ex)) / len(ex)
        M["memory"] = (0.35 + 0.65 * _in(back, (0.6, 0.93))) * (0.4 + 0.6 * _in(shapes, (0.22, 0.55)))
    else:
        M["memory"] = 0.3
    # bass
    B = sorted(S.notes.get("bass") or [])
    bars = {}
    for x in B:
        b = int(x[0] / bar + 0.01)
        bars[b] = bars.get(b, 0.0) + x[2]
    M["bass"], M["low"] = len(B) / max(1, len(bars)), len({x[1] % 12 for x in B})
    M["rest"] = sum(v < 0.76 * bar for v in bars.values()) / max(1, len(bars))
    M["slides"] = sum(1 for x in B if len(x) > 4 and x[4] is not None) / max(1, len(bars)) * 8
    kt = [t for t, p, _ in S.drums if p == "kick"]
    M["kick_bass"] = sum(any(abs(x[0] - k) < 0.04 for k in kt) for x in B[:200]) / max(1, len(B[:200]))
    # chords
    ch = {}
    for x in S.notes.get("chords") or []:
        ch.setdefault(int(x[0] / bar + 0.03), set()).add(x[1])
    if (getattr(S, "design", None) or {}).get("keys") and ch:                 # version 41: the root the bass has belongs to the chord, whoever plays it
        rt = {b: (S.tonic + S.chords[b][1][S.chords[b][0] % 7]) % 12 for b in ch if 0 <= b < len(S.chords)}
        has = {int(x[0] / bar + 0.03) for x in B}
        full = {b: {m % 12 for m in v} | ({rt[b]} if b in has and b in rt else set()) for b, v in ch.items()}
        beds = [(int(x[0] / bar + .03), int((x[0] + x[2]) / bar - .1), x[1] % 12) for p in ("pad", "double") for x in S.notes.get(p) or []]
        for b, v in full.items():                                             # one or two notes in a hand are meant: the harmony is what the band plays together
            if len(v) < 3:
                v.update(q for a, z, q in beds if a <= b <= z)
        M["ext"] = min(5.0, statistics.mean(max(3, len(v)) if S.design["keys"]["way"] in ("line", "eighths") else len(v) for v in full.values()))
    else:
        M["ext"] = statistics.mean(len({m % 12 for m in v}) for v in ch.values()) if ch else 3.0
    seq = [sorted(ch[b]) for b in sorted(ch)]
    mv = [statistics.mean(min(abs(m - o) for o in a) for m in b) for a, b in zip(seq, seq[1:]) if a != b]
    M["smooth"] = _in(statistics.mean(mv), (0, 2.6)) if mv else 0.8
    if ((getattr(S, "design", None) or {}).get("keys") or {}).get("way") == "line":
        M["smooth"] = max(M["smooth"], .9)                                    # (a line steps and leaps: it is no voicing)
    # who plays where
    early = .03 if ((getattr(S, "replay", None) or {}).get("variety") or 1) >= 41 else 0.0   # (a hand comes in a hair early: its note belongs to the bar it opens)
    on = lambda a, b: {p for p in MEL if any(a - early <= x[0] < b - early for x in S.notes.get(p) or [])}
    if ((getattr(S, "replay", None) or {}).get("variety") or 1) >= 71:        # a phrase may end on the first note of the next section (joins.py): that is an ending, not one more part
        def on(a, b):
            out = set()
            for p in MEL:
                ns = [x for x in S.notes.get(p) or [] if a - early <= x[0] < b - early]
                last = ns and all(x[0] < a + bar / 4 and x[0] + x[2] <= a + 1.1 * bar for x in ns) and any(a - bar <= x[0] < a - early for x in S.notes[p])
                if ns and not last:
                    out.add(p)
            return out
    step = (8 if pf > 1 else 4) * bar                                         # counted 8 bars at a time: parts take turns
    cut = lambda sp: [(a + i * step, min(b, a + (i + 1) * step)) for a, b in sp for i in range(max(1, round((b - a) / step)))]
    M["hook"], M["verse"] = statistics.mean(len(on(*s)) for s in cut(hooks)), statistics.mean(len(on(*s)) for s in cut(verses))
    if plan.get("bare"):                                                      # version 49: a part without chords on purpose is not a thin one: counted where the band plays
        off_ = [(b0 * bar, (b0 + nb) * bar) for b0, nb in plan["bare"]]
        full = lambda sp: [s for s in cut(sp) if not inside((s[0] + s[1]) / 2, off_)] or cut(sp)
        M["hook"], M["verse"] = statistics.mean(len(on(*s)) for s in full(hooks)), statistics.mean(len(on(*s)) for s in full(verses))
    if club and plan.get("bass_leads"):                                       # the bass is the tune of this drop
        M["hook"] = statistics.mean(len(on(*s)) + any(s[0] - .03 <= x[0] < s[1] - .03 for x in B) for s in cut(hooks))

    def power(sp):
        e = sum(x[3] ** 2 * min(x[2], bar) for p in MEL for x in S.notes.get(p) or [] if inside(x[0], sp)) + sum(1.6 * x[3] ** 2 * min(x[2], bar) for x in B if inside(x[0], sp))
        return (e + sum(0.12 * v * v for t, _, v in S.drums if inside(t, sp))) / dur(sp) + 1e-9
    # (+ what the mixer always does: verses sit about 2.5 dB lower, 1.2 in the smooth genres)
    M["lift"] = 10 * math.log10(power(hooks) / power(verses)) + (1.2 if g in ("r&b", "lo-fi") else 2.5) if at("hook") else sum(expert(g)["lift"]) / 2
    if v16:                                                                   # fuller, not louder: the mix keeps hooks 1.5 dB over the verses
        M["lift"] = sum(expert(g)["lift"]) / 2 if M["hook"] >= M["verse"] else 1.0
    # every 8 bars something is added, taken away or changed
    step = 8 if pf > 1 or club else 4                                         # (a club form turns every 8 real bars)
    blk = []
    even_ = ((getattr(S, "replay", None) or {}).get("variety") or 1) >= 41 and (getattr(S, "design", None) or {}).get("style") in ("jersey club", "milwaukee", "detroit", "crunk")   # their hats keep one speed: the other parts carry the change
    for a in range(0, n, step):
        t0, t1 = a * bar, min(n, a + step) * bar
        blk.append((on(t0, t1), tuple(sum(1 for t, q, _ in S.drums if q == p and t0 <= t < t1) for p in ("kick", "snare", "hat", "perc", "crash", "ohat")),
                    sum(1 for p in MEL for x in S.notes.get(p) or [] if t0 <= x[0] < t1)))
    ch_ = [min(1.0, 0.45 * len(a[0] ^ b[0]) + 0.12 * sum(abs(p - q) > 1 for p, q in zip(a[1], b[1])) + 0.5 * abs(a[2] - b[2]) / max(4, a[2], b[2])) for a, b in zip(blk, blk[1:])]
    M["evolve"] = min(1.0, (0.6 * statistics.mean(ch_) + 0.4 * min(ch_)) / (0.72 if even_ else 0.85)) if ch_ else 0.5
    if len(at("hook")) >= 2:
        h1, h2 = at("hook")[0], at("hook")[-1]
        c = lambda s: [sum(1 for x in S.notes.get(p) or [] if s[0] <= x[0] < s[1]) / (s[1] - s[0]) for p in MEL]
        a, b = c(h1), c(h2)
        M["twice"] = 1.0 if v16 and getattr(S, "hooks_same", 0) else min(1.0, 0.35 + 0.35 * len(on(*h1) ^ on(*h2)) + sum(abs(x - y) for x, y in zip(a, b)) / (sum(a) + 0.1) * 1.5)
    else:
        M["twice"] = 1.0 if plan.get("kind") == "no hook" else 0.7            # (no hook on purpose: nothing has to come back the same)
    # hats that change speed; the snare
    H = sorted(t for t, p, _ in S.drums if p == "hat")
    gaps = {round((b - a) / bar * 48) for a, b in zip(H, H[1:]) if b - a < bar / 2}
    M["hats_move"] = min(1.0, len(gaps) / 5.0) if g in ("trap", "drill", "rage", "phonk", "plugg") else 0.8
    import drillphonk as DP
    if DP.mine(S) and (S.replay or {}).get("style") == "drift phonk":          # version 41: one steady stroke between the kicks IS its hat
        M["hats_move"] = 0.9
    dna = getattr(S, "dna", None) or GD.dna(g) or {}
    want = {b: [s / 48 for s in (dna.get("snare") or {}).get(b, [12, 36])] for b in ("bar1", "bar2")}
    hit = tot = 0
    sn = {}
    for t, p, v in S.drums:
        if p in ("snare", "clap") and v > 0.5:
            sn.setdefault(int(t / bar + 0.02), []).append(((t + 0.02 * bar) % bar) / bar - 0.02)
    for k, _, b0, nb in secs:
        if k in ("hook", "verse"):
            for b in range(b0, b0 + nb):
                w = want["bar1" if (b - b0) % 2 == 0 else "bar2"]
                tot += len(w)
                hit += sum(any(abs(x - y) < 0.045 for x in sn.get(b, [])) for y in w)
    M["backbeat"] = min(1.0, hit / max(1, tot) / 0.85)
    # room: parts sounding together sit on different floors, and nothing muddies the bass
    med = {p: statistics.median(x[1] for x in S.notes[p]) for p in MEL if S.notes.get(p)}
    oct_ = (getattr(S, "design", None) or {}).get("oct") or {}
    med = {p: v + (oct_.get(p, 0) if p in ("lead", "counter") else 0) for p, v in med.items()}
    turns_ = GF.counts(S) and GF.wider(S) and bool((getattr(S, "design", None) or {}).get("second"))   # version 48: two leads that take turns never meet
    near_ = [abs(med[a] - med[b]) for a, b in (() if turns_ else (("lead", "counter"),)) + (("lead", "arp"), ("counter", "arp"), ("lead", "chords")) if a in med and b in med]
    mud = [x for p in MEL for x in S.notes.get(p) or []]
    M["room"] = (statistics.mean(min(1.0, d / 6.0) for d in near_) if near_ else 0.8) * (1.0 - min(0.6, 3.0 * sum(x[1] < 45 for x in mud) / max(1, len(mud))))
    # instruments
    inst = {p: S.inst.get(p) for p in MEL if S.notes.get(p) and S.inst.get(p)}
    ids = list(dict.fromkeys(inst.values()))
    pairs = sum(IB.blends(a, [b for b in ids if b != a]) for a in ids)
    fam = {}
    import genre_instruments as GI
    for x in ids:
        fam[GI.family_of(x)] = fam.get(GI.family_of(x), 0) + 1
    crowd = max(fam.values(), default=1) / max(1, len(ids)) if len(ids) > 2 else 0.3
    M["blend"] = min(1.0, 0.35 + 0.65 * pairs / max(1, 0.6 * len(ids))) * (1.0 - max(0.0, crowd - 0.6))
    ok = tot2 = 0
    for p, x in inst.items():
        e = IB.entry(x)
        if e:
            for q in S.notes[p][:150]:
                m = q[1] + (oct_.get(p, 0) if p in ("lead", "counter") else 0)
                tot2, ok = tot2 + 1, ok + (e["lo"] - 2 <= m <= e["hi"] + 2)
    M["playable"] = ok / max(1, tot2)
    core = _core(g, (getattr(S, "design", None) or {}).get("style") or "")
    jobs = {"lead": 2.0, "chords": 2.0, "counter": 1.0, "arp": 0.7, "double": 0.6, "pad": 0.7}
    w = sum(jobs[p] for p in inst) or 1.0
    if GF.counts(S) and GF.wider(S):                                          # version 48: its wider circle of sounds (gfunk.py)
        core = {**core, **GF.CORE48}
    if RP.counts(S):                                                          # version 49: the kinds of plain pop (rnbpop.py)
        core = {**core, **RP.CORE}
    M["faithful"] = min(1.0, sum(jobs[p] * core.get(x, 0.0) for p, x in inst.items()) / w / 0.94)
    return M


_CORE = {}


def _core(g, style=""):
    """How much each instrument belongs to a genre: 1 = its signature / first choices, 0.7 = its palette, 0 = foreign."""
    if (g, style) not in _CORE:
        import composer as C
        import genre_dna as GD
        import styles as STY
        import instrument_book as IB
        D, P, c = (STY.dna(g, style) if style else GD.dna(g)) or {}, C.GENRES.get(g, {}), {}
        for x in C.genre_own(g):
            c[x] = 0.6
        for x in IB.ALSO.get(g, ()):
            c[x] = 0.7
        for l in (P.get("chords"), P.get("lead"), P.get("counter"), P.get("pad"), D.get("double_pref"), D.get("arp_pref")):
            for x in l or ():
                c[x] = max(c.get(x, 0), 0.85)
        for x in list(D.get("lead_pref") or ()) + list(D.get("chords_pref") or ()) + [D.get("lead_force")]:
            if x:
                c[x] = 1.0
        for a, b in C.REAL_FOR.items():
            c[b] = max(c.get(b, 0), c.get(a, 0))
        for x in D.get("not_inst") or ():
            c[x] = 0.0
        import choirs as CH_
        import tuning as TN_
        if TN_.now() >= 43 and (style or g) in CH_.WHERE:                     # a choir belongs here (choirs.py)
            c.update({x: max(c.get(x, 0), 0.85) for x in CH_.VOICES})
        _CORE[(g, style)] = c
    return _CORE[(g, style)]


def fresh(S, recent):
    """0-1: how different this draft is from the genre's last beats (the newest counts most)."""
    if not recent:
        return 0.8
    inst = {S.inst.get(p) for p in MEL if S.notes.get(p)} - {None}
    d = getattr(S, "design", None) or {}
    out, wsum = 0.0, 0.0
    for i, r in enumerate(recent[:6]):
        o, rd = set((r.get("inst") or {}).values()) - {None}, r.get("design") or {}
        same = 0.42 * len(inst & o) / max(1, min(len(inst), len(o))) + 0.12 * (r.get("bass") == S.inst.get("bass") and rd.get("bass_kind") == d.get("bass_kind")) \
            + 0.1 * (rd.get("bass_line") == d.get("bass_line")) + 0.08 * (rd.get("chords") == d.get("chords")) + 0.1 * (r.get("shape") == getattr(S, "form", None)) \
            + 0.08 * (r.get("prog") == getattr(S, "prog", None)) + 0.05 * (abs((r.get("bpm") or 0) - S.bpm) < 3) + 0.05 * (r.get("key") == S.key)
        w = 0.7 ** i
        out, wsum = out + w * (1.0 - same), wsum + w
    return max(0.0, min(1.0, (out / wsum - 0.35) / 0.5))


def judge(S, recent=()):
    """Every expert's mark for a draft: {"Producer": 0-10, ..., "total": 0-10, "marks": {thing: 0-1}, "broken": [musts]}"""
    g = S.genre
    X = expert(g)
    st_ = (getattr(S, "design", None) or {}).get("style")
    if st_:                                                                   # a style has its own ranges (styles.py)
        import styles as STY
        X = {**X, **STY.expert(st_)}
    if ((getattr(S, "replay", None) or {}).get("variety") or 1) >= 24 and g in KICKS24:
        k_ = kicks(g)
        if st_ and "kicks" in STY.expert(st_):              # the style's own number of kicks stands; its fourth bar has one more
            k_ = (X["kicks"][0], X["kicks"][1] + .3)
        X = dict(X, kicks=k_, bass=(X["bass"][0], max(X["bass"][1], k_[1])))
    M = measure(S)
    if ((getattr(S, "replay", None) or {}).get("variety") or 1) >= 42 and "low" in X:
        X = dict(X, low=(low_from(S, X["low"][0]), X["low"][1]))
    if GF.counts(S):
        import gfunk_play as GP
        X = GP.marks(S, X)
    if RP.counts(S):
        X = RP.marks(S, X)
    marks = {k: _in(M[k], r) for k, r in X.items()}
    for k in ("steps", "memory", "smooth", "evolve", "twice", "hats_move", "backbeat", "room", "blend", "playable", "faithful"):
        marks[k] = max(0.0, min(1.0, M[k]))
    if "voice" in M:
        marks["voice"] = M["voice"]
        marks["space"] = max(marks["space"], M["voice"])
        if M["lead"] <= X["lead"][1]:                                         # fewer melody notes: he asked for the room
            marks["lead"] = max(marks["lead"], 0.8)
    if (getattr(S, "form_plan", None) or {}).get("kind") == "no hook":
        marks["hook"] = marks["verse"]
    marks["kick_bass"] = _in(M["kick_bass"], (0.45, 1.0)) if g not in ("g-funk", "lo-fi", "boom bap", "r&b", "pop", "hip hop") else 0.8
    marks["fresh"] = fresh(S, list(recent or ()))
    F = getattr(S, "feel", None) or {}                                        # what he set himself is never a fault
    for k, own in (("hats", "hats"), ("slides", "slides"), ("lead", "melody"), ("space", "melody"), ("ext", "chords"), ("hook", "density"), ("verse", "density")):
        if F.get(own) and F.get(own) != "normal":
            marks[k] = max(marks.get(k, 0.8), 0.8)
    if getattr(S, "character", ""):                                           # version 49: a minimal beat isn't an empty one (character.py)
        import character as CH
        marks = CH.excused(S, marks, M, X)
    pi = (getattr(S, "prefs", None) or {}).get("inst") or {}
    if any(pi.get(r) for r in MEL) or S.replay and (S.replay.get("words") or "") and _named(S):
        for k in ("faithful", "blend", "fresh"):
            marks[k] = max(marks[k], 0.8)
    if S.inst.get("bass") != "808" and "slides" in marks and g != "drill":
        marks["slides"] = max(marks["slides"], 0.8)
    out = {}
    for who, things in WHO.items():
        t = [(WEIGHT.get(k, 1.0), marks[k]) for k in things if k in marks]
        out[who] = round(10 * (sum(a * b for a, b in t) / sum(a for a, _ in t)) ** 1.8, 2)   # strict: "fine" everywhere is a 7, not a 9
    broken = [k for k in MUSTS.get(g, ()) if (not st_ or k in ("backbeat", "faithful")) and marks.get(k, 1.0) < 0.5]
    # a failed line of the G-funk check costs once: below, not here too
    bad = sum(not ok for ok, t in getattr(S, "checks", []) or [] if GF.SAYS not in t and RP.SAYS not in t)   # the composer's own checks
    out["total"] = round((out["Producer"] + out["Session Player"] + 1.3 * out["Head of Quality"]) / 3.3 - 1.5 * len(broken) - 0.8 * bad, 3)
    out["marks"], out["broken"], out["measured"] = {k: round(v, 2) for k, v in marks.items()}, broken, M
    own_ = held_to(S)
    if own_:                                                                  # version 41: what isn't g-funk can't win against what is (gfunk.py)
        out["paper"], out["faults"] = out["total"], [k for ok, k, _ in own_.check(S) if not ok]
        out["total"] = round(out["total"] - (FAULT[0] + FAULT[1] * len(out["faults"]) if out["faults"] else 0.0), 3)
    return out


def held_to(S):
    """The genre's own check this beat is held against, if it has one: gfunk.py (from version 41) or rnbpop.py (plain pop from version 49)."""
    return next((m for m in (GF, RP) if m.counts(S)), None)


def _named(S):
    try:
        import composer as C
        return bool(C.asked_instruments(S.replay.get("words") or ""))
    except Exception:
        return False


def _note_bad(seed, e):
    """Where a draft broke, for the developer (logs/generation_log.txt)."""
    try:
        import os
        import time
        import traceback
        import studio_paths as sp
        tb = traceback.extract_tb(e.__traceback__)[-3:]
        with open(os.path.join(sp.LOG_DIR, "generation_log.txt"), "a", encoding="utf-8") as f:
            f.write(f"{time.strftime('%Y-%m-%d %H:%M:%S')} team draft {seed} skipped: {type(e).__name__}: {e} at "
                    + " < ".join(f"{os.path.basename(x.filename)}:{x.lineno} {x.name}" for x in reversed(tb)) + "\n")
    except Exception:
        pass


def meeting(make, recent=(), drafts=DRAFTS, keep=1, new_seed=None, memory=True):
    """make(seed) -> a draft. Writes `drafts` of them, lets the experts judge, returns the best `keep` [(S, seed, verdict)], different
    from each other. S.team = what was said (for the report).
    G-funk from version 41: while too few drafts pass its check (gfunk.py), up to EXTRA more are written; then the best one plays and the report says what is missing."""
    new_seed = new_seed or (lambda: random.randint(1, 2147483647))
    pool, bad = [], None

    def write():
        nonlocal bad
        seed = new_seed()
        try:
            S = make(seed)
            rec = ((getattr(S, "replay", None) or {}).get("recent")) or recent
            pool.append((S, seed, judge(S, rec)))
        except Exception as e:                                                # one draft that can't be written is thrown away, not the meeting
            bad = e
            _note_bad(seed, e)
    for _ in range(max(1, int(drafts))):
        write()
    if not pool:
        raise bad
    more = 0
    if any("faults" in v for _, _, v in pool):
        while more < EXTRA and sum(not v.get("faults") for _, _, v in pool) < max(1, keep):
            write()
            more += 1
    if memory:                                                                # the ideas of many earlier beats (idea_memory.py)
        import idea_memory as IM
        IM.weigh(pool, pool[0][0].genre)
        import rating_push as RT
        RT.push(pool)
    if any(getattr(t[0], "mood_is", None) for t in pool):                     # the mood that was asked for has a voice too: a draft that doesn't carry it falls behind
        import mood as MOOD
        for S, _, v in pool:
            v["total"] -= 2.0 * (1 - MOOD.heard(S)[0])
    pool.sort(key=lambda t: -t[2]["total"])
    picked = []
    while pool and len(picked) < max(1, keep):
        top = [t for t in pool if t[2]["total"] >= pool[0][2]["total"] - 0.25 and len(t[2]["broken"]) == len(pool[0][2]["broken"])][:4]
        t = random.Random(top[0][1]).choice(top)                              # as good as each other: not always the same taste
        pool.remove(t)
        picked.append(t)
        for q in pool:                                                        # a second take to compare should be another idea
            if q[0].inst.get("lead") == t[0].inst.get("lead"):
                q[2]["total"] -= 0.3
        pool.sort(key=lambda t: -t[2]["total"])
    al = sorted([t[2].get("paper", t[2]["total"]) for t in picked + pool])
    for S, _, v in picked:
        say(S, v, int(drafts) + more, al, more)
    return picked


def say(S, v, n, totals, more=0):
    """The meeting in the report's words, put with the producer's checks."""
    k = KNOWS.get(S.genre) or KNOWS["hip hop"]
    if GF.counts(S) and GF.wider(S):
        k = GF.knows(k)
    if RP.counts(S):
        k = RP.knows(k)
    m = v["marks"]
    lines = []
    for (who, things), knows in zip(WHO.items(), k):
        t = sorted((x for x in things if x in m), key=lambda x: -m[x] * WEIGHT.get(x, 1.0))
        weak = [x for x in things if m.get(x, 1) < 0.55]
        lines.append((True, f"{who} {v[who]:.1f}/10 ({S.genre}: {knows}) - best: {', '.join(WORDS[x] for x in t[:3])}"
                            + (f"; could be better: {', '.join(WORDS[x] for x in weak[:3])}" if weak else "")))
    lines.append((True, f"the team wrote {n} drafts and played the one they agreed on ({v.get('paper', v['total']):.1f}/10 on paper; the drafts ran from {totals[0]:.1f} to {totals[-1]:.1f})"))
    if getattr(S, "mood_is", None):
        import mood as MOOD
        there, words = MOOD.heard(S)
        lines.append((there >= .6, words))
    if "faults" in v:
        import session_player as SP
        own_ = held_to(S) or GF
        lines[-1] = (True, lines[-1][1] + (f"; {more} of them extra, to find one that passes the {own_.SAYS[:-2]}" if more else "")
                     + (f"; none is right in everything, this one still misses: {', '.join(own_.NAMES[x] for x in v['faults'])}" if v["faults"] else ""))
        lines.append((True, "how g-funk is played: " + "; ".join(SP.gfunk_way(S))) if own_ is GF else (True, "how this pop is played: " + "; ".join(RP.way(S))))
        if not any(own_.SAYS in t for _, t in getattr(S, "checks", []) or []):    # (producer_review put it there when the draft was written)
            S.checks = list(getattr(S, "checks", []) or []) + own_.report(S)
    if "alike" in v:
        import idea_memory as IM
        lines.append((True, IM.says(v)))
    if "liked" in v:
        import rating_push as RT
        lines.append((True, RT.says(v)))
    for x in v["broken"]:
        lines.append((False, f"genre DNA - {WORDS[x]}"))
    S.team = {"drafts": n, "verdict": {a: b for a, b in v.items() if a != "measured"}, "range": [totals[0], totals[-1]]}
    S.checks = list(getattr(S, "checks", []) or []) + lines
