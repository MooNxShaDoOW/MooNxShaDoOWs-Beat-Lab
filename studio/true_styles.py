"""Jersey club, jersey drill, NY drill and rage, nearer to their records (version 71). Data first: figures, how often each comes, levels. Older beats, remixes and beats
like a song never come here. Places in SNARE, HATS, ROLLS and OPEN are 48ths of one real bar: 12 is beat two, 6 the eighth after beat one, 3 a sixteenth."""
import random

FROM = 71
WHO = ("jersey club", "jersey drill", "ny drill", "rage")

# the backbeat: two and four in most records; guides also teach beat three and the push after it, some with a soft third clap
SNARE = {"jersey club": ((3, ([12, 36], [12, 36])), (1, ([24, 33], [24, 33])), (1, ([24], [24, 33])))}

# jersey club: five kicks a bar carry it, the hat leaves the one alone and sits on two and four
HATS = {"jersey club": ((6, 12, 18, 30, 36, 42), (6, 12, 30, 36), (12, 18, 36, 42), (6, 12, 18, 36, 42), (12, 30, 36, 42), (6, 12, 30, 36, 42))}

# (bar of four, from where, how fast): 3 sixteenths, 2 their triplets, 1.5 thirty-seconds, 4 eighth triplets. Ends of phrases only
ROLLS = {"rage": (((3, 36, 2),), ((3, 42, 1.5),), ((1, 42, 2), (3, 42, 2)), ((3, 36, 4),), ((1, 42, 2), (3, 36, 4))),
         "jersey drill": (((3, 42, 2),), ((3, 36, 4),), ((1, 42, 2), (3, 36, 4)), ((3, 42, 1.5),), ((1, 42, 2), (3, 42, 2)))}

# one open hat: (place, 0 = first bar of two, 1 = second)
OPEN = {"rage": ((18, 1), (18, 1), (18, 0), (42, 1))}

# hats of a verse phrase that is played lighter: the strokes between the beats stay, this soft, in this share of the beats
THIN = {"rage": (.75, .75), "ny drill": (.8, .8)}
# the strokes between the beats next to those on them (the drummer's usual is .86)
BETWEEN = {"rage": 1.15}


def on(variety, who, plan=None, follow=None, feel=None) -> bool:
    return int(variety or 1) >= FROM and who in WHO and not plan and not (follow or {}).get("like") and (feel or {}).get("drums") != "strict"


def snare(D, who, seed):
    """The DNA with this beat's own backbeat."""
    if who not in SNARE:
        return D
    r = random.Random(f"{seed or 1}:{who}:snare71")
    b1, b2 = r.choices([x for _, x in SNARE[who]], [w for w, _ in SNARE[who]])[0]
    return dict(D, snare={"bar1": list(b1), "bar2": list(b2)})


def groove(G, who, seed, feel=None, last=()):
    """The style's hats, rolls and open hat in this beat's groove, away from the last beats' where there is a choice."""
    G, r, F = dict(G), random.Random(f"{seed or 1}:{who}:groove71"), feel or {}
    old = [((x or {}).get("groove") or {}) for x in list(last or ())[:3]]
    flat = lambda x: tuple(flat(y) for y in x) if isinstance(x, (list, tuple)) else x
    new = lambda key, xs: r.choice([x for x in xs if x not in [flat(o.get(key) or ()) for o in old]] or list(xs))
    if who in HATS:
        G.update(hats=new("hats", HATS[who]), way="offs", acc="beat")
    if who == "jersey club":                                                  # one of the five kicks steps back in the verse's second bar, not two
        k = tuple(G["kick"])
        less = r.choice([x for x in (20, 27) if x in k] or [30])
        G["kick_verse"] = G["verse_turn"] = tuple(x for x in k if x != less)
    if who in ROLLS and F.get("hat_rolls") != "off":
        G["rolls"] = [list(x) for x in new("rolls", ROLLS[who])]
    if who in OPEN:
        G["open"] = r.choice(OPEN[who])
    return G


def hand(S) -> dict:
    """What the drummer's time hand does differently in this beat: {"thin": level, "between": level}."""
    R = getattr(S, "replay", None) or {}
    who = R.get("style") or getattr(S, "genre", "")
    if getattr(S, "remix", False) or not on(R.get("variety"), who, None, R.get("follow"), getattr(S, "feel", None)):
        return {}
    out = {"between": BETWEEN[who]} if who in BETWEEN else {}
    if who in THIN and random.Random(f"{getattr(S, 'seed', 0) or 1}:{who}:thin71").random() < THIN[who][1]:
        out["thin"] = THIN[who][0]
    return out
