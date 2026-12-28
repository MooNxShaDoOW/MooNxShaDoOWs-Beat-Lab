"""24 Dec 2026: real songs for the styles (MooNxShaDoOW: "Make 5 first so we make my pc download while you continue").

Measured on 192 beats: UK drill, New York drill, jazz rap, jazzhop, pluggnB and dark plugg had almost the rhythm of their plain genre. What makes them different
has to come from records. Each song is fetched once on his PC, taken apart, measured and thrown away: only numbers are kept, in logs/style_library.json - how fast
it feels, on which steps of two bars its kick, snare and hats tend to fall, its balance, which instruments are heard, how long a chord lasts. A style learns from the
AVERAGE of its songs; no beat gets one song's pattern, and melodies are never read.

The genres' own songs (genre_library.json) stay as they are: this file is about the styles only."""
import json
import os

import numpy as np
from scipy.signal import stft

SR = 44100
# weakest styles first, so they are ready first. Well-known songs; the newest styles' come from Wikipedia, Last.fm, The FADER, NTS and "A Guide to Dark Plugg" (24 Dec).
# 25 Dec (7 to 9 songs that define the style, none twice): topped up with songs that published lists, charts or articles name;
# where none could be confirmed the list stays short.
# Jerk drill has none: two were measured and one could be trusted, three are needed, so it stays built from research.
SONGS = {
    "dark plugg": ["Slimesito - Baliforna", "Glokk40Spaz - Nun 4 No Schmuck", "OsamaSon - CTS-V", "Squillo - Boxing (feat. Smokingskul)", "Fluhkunxhkos - Shots Fired", "Glokk40Spaz - Turbo", "Slimesito - Demon"],
    "pluggnb": ["Autumn! - Still The Same", "Kankan - Wokeup", "Lil Tecca - 500lbs", "Summrs - Back 2 Da Basics", "Summrs - just cant", "Autumn! - Keep Ya Head Up!",
               "Izaya Tiji - Losing My Mind"],
    "jerk": ["xaviersobased - patchmade", "Nettspend - shine n peace", "YT - Black & Tan", "phreshboyswag - inspire", "YhapoJJ - Flock", "Nettspend - impact"],
    "jersey drill": ["Kay Flock - Shake It", "41 - Bent", "Bandmanrill - Real Hips", "Bandmanrill - Jiggy In Jersey", "Sha EK - Who You Touch", "Bandmanrill - Free Nut",
                     "Bandmanrill - Movin Tac", "Bandmanrill - Pistons",
                     "Ice Spice - Deli"],
    "jersey club": ["Drake - Sticky", "Bandmanrill - BOUNCIN", "Ciara - Level Up", "Lil Uzi Vert - What You Saying", "Nicki Minaj - Everybody", "Ice Spice - In Ha Mood",
                    "Unicorn151 - It's Time", "Drake - Currents", "PinkPantheress - Boy's a liar Pt. 2"],
    "milwaukee": ["J.P. - Bad Bitty", "AyooLii - Shmackin Town", "Certified Trapper - Oi (Beat Da Koto Nai)", "J.P. - Juicey Ahhh", "J.P. - Party Mix",
                 "414bigfrank - Eat Her Up",
                  "AyooLii - Same", "SteveDaStoner - Barkin'"],
    "drift phonk": ["Kordhell - Murder In My Mind", "MoonDeity - NEON BLADE", "Kordhell - Live Another Day", "Ghostface Playa - Why Not", "INTERWORLD - METAMORPHOSIS",
                    "Dxrk ダーク - RAVE", "KUTE & RAIZHELL - ANUBIS", "KUTE - AVOID ME", "LXST CXNTURY - ODIUM"],
    "trap soul": ["Bryson Tiller - Don't", "Bryson Tiller - Exchange", "6LACK - PRBLMS", "Summer Walker - Girls Need Love", "Bryson Tiller - Sorry Not Sorry",
                  "6LACK - Pretty Little Fears", "Jeremih - oui", "Mariah the Scientist - Always n Forever", "Tinashe - Company"],
    "synth-pop": ["a-ha - Take On Me", "Depeche Mode - Enjoy the Silence", "The Weeknd - Blinding Lights", "CHVRCHES - The Mother We Share",
                 "Pet Shop Boys - West End Girls", "Eurythmics - Sweet Dreams", "The Human League - Don't You Want Me", "New Order - Blue Monday"],
    "jazzhop": ["Nujabes - Horizon", "Nujabes - Reflection Eternal", "Jinsang - Solitude", "saib. - West Lake", "Kiefer - What A Day", "Nujabes - Feather",
               "Nujabes - Aruarian Dance"],
    "neo soul": ["D'Angelo - Brown Sugar", "Erykah Badu - On & On", "Lauryn Hill - Ex-Factor", "Jill Scott - A Long Walk", "Maxwell - Ascension (Don't Ever Wonder)",
                "Musiq Soulchild - Just Friends (Sunny)",
                 "The Roots - You Got Me"],
    "new orleans bounce": ["Big Freedia - Explode", "DJ Jubilee - Get Ready, Ready!", "Juvenile - Back That Azz Up", "Juvenile - Nolia Clap", "Choppa - Choppa Style",
                          "DJ Jimi - Where They At"],
    "detroit": ["Rio Da Yung OG - Legendary", "Sada Baby - Bloxk Party", "Icewear Vezzo - Up The Scoe", "Babyface Ray - If You Know You Know", "Teejayx6 - Dark Web",
                "Veeze - Law N Order", "Babyface Ray - Paperwork Party", "Tee Grizzley - From The D To The A", "Bfb Da Packman - Free Joe Exotic"],
    "ny drill": ["Pop Smoke - Dior", "Sheff G - No Suburban", "22Gz - Suburban", "Fivio Foreign - Big Drip", "Ice Spice - Munch (Feelin' U)", "Kay Flock - Is Ya Ready",
                "Pop Smoke - Welcome To The Party"],
    "dance pop": ["Dua Lipa - Don't Start Now", "Lady Gaga - Just Dance", "Rihanna - Don't Stop The Music", "Kylie Minogue - Can't Get You Out Of My Head",
                 "Dua Lipa - Physical", "Kylie Minogue - Padam Padam"],
    "uk drill": ["Russ Millions - Body", "Headie One - 18HUNNA", "Unknown T - Homerton B", "Digga D - Woi", "Central Cee - Loading", "Russ Millions - Gun Lean",
                 "Harlem Spartans - Kennington Where It Started", "Loski - Hazards"],
    "jazz rap": ["A Tribe Called Quest - Electric Relaxation", "Digable Planets - Rebirth of Slick (Cool Like Dat)",
                "Pete Rock & CL Smooth - They Reminisce Over You (T.R.O.Y.)", "Guru - Loungin'", "The Pharcyde - Runnin'",
                 "Us3 - Cantaloop", "Gang Starr - Jazz Thing"],
    "memphis rap": ["Three 6 Mafia - Late Nite Tip", "Tommy Wright III - Meet Yo Maker", "Project Pat - Ballers", "Playa Fly - Nobody",
                   "Gangsta Boo - Where Dem Dollas At", "Project Pat - Chickenhead"],
    "modern west coast": ["YG - Who Do You Love?", "Blueface - Thotiana", "Kendrick Lamar - Not Like Us", "Mustard - Ballin'", "Shoreline Mafia - Musty",
                          "Tyga - Rack City", "Kid Ink - Show Me", "Ty Dolla $ign - Paranoid"],
    "new jack swing": ["Bobby Brown - Every Little Step", "Bell Biv DeVoe - Poison", "Guy - Groove Me", "Wreckx-N-Effect - Rump Shaker", "Keith Sweat - I Want Her",
                       "Boyz II Men - Motownphilly", "Michael Jackson - Remember The Time", "Johnny Gill - Rub You The Right Way"],
    "chicago drill": ["Chief Keef - I Don't Like", "Chief Keef - Love Sosa", "Lil Durk - Dis Ain't What U Want", "Lil Reese - Us", "King Von - Crazy Story",
                      "Chief Keef - Faneto", "Lil Herb & Lil Bibby - Kill Shit"],
    "crunk": ["Lil Jon - Get Low", "Crime Mob - Knuck If You Buck", "Trillville - Neva Eva", "Lil Jon - Snap Yo Fingers", "Three 6 Mafia - Tear Da Club Up '97",
              "Usher - Yeah!", "Bone Crusher - Never Scared"],
    "brazilian phonk": ["ATLXS - PASSO BEM SOLTO", "Eternxlkz - SLAY!", "MXZI - MONTAGEM TOMADA", "DJ FNK - Slide da Treme Melodica v2",
                        "Slowboy - BRAZILIAN PHONK MANO",
                        "S3BZS - MONTAGEM - PR FUNK", "ZXKAI & slxughter - NO BATIDÃO", "Nakama, Mc Staff - MENTE MÁ", "Repsaj, ATLXS & Mc Jhey - MONTAGEM BAILÃO"],
    "house": ["Robin S - Show Me Love", "Stardust - Music Sounds Better With You", "CeCe Peniston - Finally", "Marshall Jefferson - Move Your Body",
             "Crystal Waters - Gypsy Woman (She's Homeless)", "Modjo - Lady (Hear Me Tonight)", "Armand Van Helden - You Don't Know Me", "Inner City - Good Life",
              "Frankie Knuckles - Your Love"],
    "deep house": ["Mr. Fingers - Can You Feel It", "Kerri Chandler - Rain", "Mr. White - The Sun Can't Compare", "Duke Dumont - Need U (100%)", "Route 94 - My Love",
                  "Gorgon City - Ready For Your Love", "Disclosure - White Noise",
                   "Frankie Knuckles - The Whistle Song", "Fingers Inc. - Mystery Of Love"],
    "tech house": ["FISHER - Losing It", "Shiba San - OKAY", "Dom Dolla - Take It", "Chris Lake - Turn Off The Lights", "Mau P - Drugs From Amsterdam",
                  "John Summit - Deep End", "Cloonee - Sippin' Yak",
                   "CamelPhat - Cola", "Claude VonStroke - Who's Afraid Of Detroit"],
    "afro house": ["Black Coffee - Drive", "Black Coffee - We Dance Again", "Adam Port - Move", "Caiiro - The Akan", "Francis Mercier - Premier Gaou",
                  "Keinemusik - Muyè", "&ME - The Rapture Pt. III",
                   "Black Coffee - Superman"],
}


#  the eleven main genres (25 Dec): well-known songs, read the same way
GENRES = {
    "g-funk": ["Dr. Dre - Nuthin' But A G Thang", "Warren G - Regulate", "Snoop Dogg - Gin and Juice", "Snoop Dogg - Who Am I (What's My Name)?",
              "Dr. Dre - Let Me Ride", "Ice Cube - It Was A Good Day", "Warren G - This D.J.", "Coolio - Fantastic Voyage", "2Pac - Ambitionz Az A Ridah"],
    "trap": ["Future - Mask Off", "Travis Scott - goosebumps", "Metro Boomin - Superhero (Heroes & Villains)", "Lil Baby - Drip Too Hard", "Migos - Bad and Boujee",
            "Migos - Stir Fry", "Young Thug - Digits", "21 Savage - Bank Account", "Future - March Madness"],
    "drill": ["Pop Smoke - Mood Swings", "Central Cee - Day In The Life", "Pop Smoke - Gatti", "Fivio Foreign - City of Gods", "Tion Wayne - Wow",
             "Digga D - No Diet", "Abra Cadabra - On Deck", "Sleepy Hallow - Deep End Freestyle"],
    "rage": ["Trippie Redd - Miss The Rage", "Playboi Carti - Sky", "Playboi Carti - Stop Breathing", "Ken Carson - Rock N Roll", "Playboi Carti - Vamp Anthem",
            "Destroy Lonely - if looks could kill", "Yeat - Sorry Bout That", "Ken Carson - Yale"],
    "plugg": ["Playboi Carti - Magnolia", "Playboi Carti - Location", "Playboi Carti - Fell In Luv", "Young Nudy - Mister", "Pi'erre Bourne - Poof",
             "Lil Uzi Vert - Sauce It Up", "SoFaygo - Knock Knock", "Playboi Carti - Broke Boi", "Lil Yachty - Minnesota"],
    "phonk": ["PlayaPhonk - PHONKY TOWN", "Kaito Shoma - Scary Garry", "Pharmacist - North Memphis", "DJ Smokey - Creep", "Soudiere - Bounce", "KSLV Noh - Override",
             "Freddie Dredd - Cha Cha", "Kordhell - Scopin"],
    "boom bap": ["Gang Starr - Mass Appeal", "Wu-Tang Clan - C.R.E.A.M.", "Gang Starr - Full Clip", "A Tribe Called Quest - Check The Rhime", "Big L - Put It On",
                "Black Star - Definition", "Mobb Deep - Survival Of The Fittest", "Nas - N.Y. State of Mind", "Mobb Deep - Shook Ones Part II"],
    "hip hop": ["Dr. Dre - The Next Episode", "Kendrick Lamar - HUMBLE.", "J. Cole - MIDDLE CHILD", "50 Cent - In Da Club", "Drake - Nonstop",
               "Kanye West - Gold Digger", "Jay-Z - Dirt Off Your Shoulder", "Eminem - Without Me"],
    "r&b": ["SZA - Kill Bill", "SZA - Snooze", "Usher - U Got It Bad", "Alicia Keys - If I Ain't Got You", "Ne-Yo - So Sick", "Mary J. Blige - Real Love",
           "Aaliyah - Are You That Somebody", "Chris Brown - Under The Influence"],
    "lo-fi": ["Tomppabeats - Monday Loop", "potsu - I'm Closing My Eyes", "J Dilla - Don't Cry", "idealism - controlla", "Jinsang - Affection",
             "Kudasai - The Girl I Haven't Met", "Idealism - Snowfall", "J Dilla - Time: The Donut of the Heart"],
    "pop": ["Dua Lipa - Levitating", "The Weeknd - Save Your Tears", "Harry Styles - As It Was", "Taylor Swift - Shake It Off", "Ed Sheeran - Shape Of You",
           "Billie Eilish - bad guy", "Katy Perry - Roar", "Bruno Mars - Uptown Funk", "Sabrina Carpenter - Espresso"],
}


SHIPPED = os.path.join(os.path.dirname(os.path.abspath(__file__)), "style_songs.json")   # what was measured already comes with the studio: numbers, no audio


def _read(path):
    try:
        with open(path, encoding="utf-8") as fh:
            d = json.load(fh)
        return d if isinstance(d, dict) else {}
    except Exception:
        return {}


def pack(emb):
    """A sound fingerprint, small enough to come with the studio (half precision, as text)."""
    import base64
    import numpy as np
    return base64.b64encode(np.asarray(emb, dtype="<f2").tobytes()).decode("ascii")


def unpack(text):
    import base64
    import numpy as np
    try:
        return [float(x) for x in np.frombuffer(base64.b64decode(text), dtype="<f2")]
    except Exception:
        return []


def load(path):
    """Every song known: what this studio measured itself (path) first, then the ones that came with it."""
    lib = {}
    for src in (_read(path), _read(SHIPPED)):
        for st, v in src.items():
            to = lib.setdefault(st, {"refs": [], "failed": dict(v.get("failed") or {})})
            have = {r.get("q") for r in to["refs"]}
            to["refs"] += [{**{k: x for k, x in r.items() if k != "ear"}, "emb": unpack(r["ear"])} if r.get("ear") and not r.get("emb") else r
                           for r in v.get("refs") or [] if r.get("q") not in have]
    return lib


def as_known(lib, version):
    """The library as a beat of that version knew it: a song that came later (since) must not change how an older beat sounds."""
    return {st: dict(v, refs=[r for r in v.get("refs") or [] if r.get("since", 0) <= version]) for st, v in lib.items()}


def ship(path):
    """Writes the songs of a library into the file that comes with the studio (the sound fingerprints packed: judged_as.py listens with them). -> how many"""
    out = {st: {"refs": [{**{k: x for k, x in r.items() if k not in ("emb", "t")}, **({"ear": pack(r["emb"])} if r.get("emb") else {})} for r in v["refs"] if r.get("q") in (SONGS.get(st) or GENRES.get(st) or ())]} for st, v in sorted(_read(path).items())
           if v.get("refs")}
    with open(SHIPPED + ".tmp", "w", encoding="utf-8", newline="\n") as fh:
        json.dump(out, fh, ensure_ascii=False, separators=(",", ":"))
    os.replace(SHIPPED + ".tmp", SHIPPED)
    return sum(len(v["refs"]) for v in out.values())


LISTEN_LOW = ("dark plugg", "pluggnb", "jerk", "trap soul", "jersey drill", *GENRES)                         # their kick is often in the bass track


def of(name):
    """-> (its genre, what the studio knows of it): for a style and for a main genre."""
    import composer as C
    import styles as S
    d = S.STYLES.get(name)
    return (d["parent"], S.dna(d["parent"], name), name) if d else (name, C.GD.dna(name), "")


def gap(lib, name):
    """How badly a style needs its songs, 0 = the most (25 Dec): 0 a style with nothing stored,
    1 a style with too few good songs to learn from, 2 a main genre with too few (its sound is known from genre_library.json, its drums aren't), 3 it has enough."""
    refs = (lib.get(name) or {}).get("refs") or []
    if name in GENRES:
        return 2 if len(trusted(refs, name)) < 5 else 3
    return 0 if not refs else 1 if len(trusted(refs, name)) < 3 else 3


def todo(lib):
    """[(style, song)] still to fetch, the biggest gaps first; a song that failed twice is left alone."""
    out = []
    for st, songs in [*GENRES.items(), *SONGS.items()]:
        v = lib.get(st) or {}
        have = {r.get("q") for r in v.get("refs") or [] if (r.get("rhythm") or {}).get("v", 1) >= 2 and (r["rhythm"].get("again", 1) >= .5 or r["rhythm"].get("look", 0) >= 1)
                and ("low" in r["rhythm"]["bands"] or st not in LISTEN_LOW)}   # (read again since the tempo is proven by the song itself)
        out += [(st, q) for q in songs if q not in have and (v.get("failed") or {}).get(q, {}).get("n", 0) < 2]
    return sorted(out, key=lambda x: gap(lib, x[0]))                          # (sorted keeps the lists' own order inside a gap)


def felt_range(style):
    """How fast the style is counted (BPM as a listener nods)."""
    import composer as C
    g, d, _s = of(style)
    lo, hi = d.get("bpm") or C.GENRES[g]["bpm"]
    k = 2 if C.GENRES[g].get("half") else 1
    return lo / k * .88, hi / k * 1.12


def backbeat(style):
    """Where the style's main snare or clap falls, in 32 steps of two counted bars."""
    import composer as C
    g, d, _s = of(style)
    main = d.get("snare") or {}
    main = {b: main.get(b) or [12, 36] for b in ("bar1", "bar2")}
    k = 2 if C.GENRES[g].get("half") else 1
    return sorted({int(round((x / 48 + b) / (2 * k) * 32)) for b in range(2 * k) for x in main["bar2" if b % 2 else "bar1"]})


BANDS = {"kick": (35, 115), "body": (150, 420), "snare": (1400, 5000), "hats": (7500, 15000)}
FINE = 192                                                                    # two bars are kept this fine; every reading of them can be made again later without the song


def _bands(x, hop=256):
    f, t, Z = stft(x, SR, nperseg=1024, noverlap=1024 - hop, padded=False, boundary=None)
    P = np.abs(Z)
    out = {}
    for k, (a, b) in BANDS.items():
        e = P[(f >= a) & (f < b)].sum(0)
        out[k] = np.maximum(0, np.diff(e, prepend=e[0]))                      # as loud as it is: with a logarithm every hat that leaks into the snare's band counted like a snare
    return out, hop / SR


def _turn(E, t, bpm):
    """Every sound laid over two counted bars of that tempo: {band: how much starts in each of 192 slots}"""
    i = np.floor((t / (480.0 / bpm) % 1) * FINE).astype(int)
    n = np.maximum(1, np.bincount(i, minlength=FINE))
    return {k: np.bincount(i, v, FINE)[:FINE] / n for k, v in E.items()}


def songs(lib, name):
    """The songs a style or genre may learn from: on its list, and believed."""
    mine = (SONGS.get(name) or GENRES.get(name) or ())
    return trusted([r for r in (lib.get(name) or {}).get("refs") or [] if r.get("q") in mine], name)


def snare_heard(m, style):
    """Is this rhythm map really the snare's? The style's own backbeat has to stand out in it (in every style read well by .3 and more)."""
    if not m:
        return False
    main = set(backbeat(style))
    on, off = [x for i, x in enumerate(m) if i in main], [x for i, x in enumerate(m) if i not in main]
    return sum(on) / max(1, len(on)) - sum(off) / max(1, len(off)) > .15


def speeds(lib, name, used):
    """Some styles are made at two speeds (drift phonk: 118 and 185). The ones beside the songs in use, [(from, to)]: proven songs only, and at least two at it."""
    mine, have = SONGS.get(name) or GENRES.get(name) or (), {r["q"] for r in used}
    left, out = [r for r in (lib.get(name) or {}).get("refs") or [] if r.get("q") in mine and r["q"] not in have], []
    while left:
        g = trusted(left, name)
        g = g if len(g) == 2 and abs(g[0]["rhythm"]["bpm"] / g[1]["rhythm"]["bpm"] - 1) < .16 or len(g) > 2 else []
        if not g:
            return out
        b = [float(r["rhythm"]["bpm"]) for r in g]
        out.append((min(b) * .97, max(b) * 1.03))
        left = [r for r in left if r["q"] not in {x["q"] for x in g}]
    return out


def _parts(E, t, bpm, parts=6):
    """The song in six pieces, each laid over two bars -> (their patterns, one row a piece; the pieces' slots)"""
    cut = np.array_split(np.arange(len(t)), parts)
    M, T = [], []
    for c in cut:
        B = _turn({k: v[c] for k, v in E.items()}, t[c], bpm)
        row = []
        for v in B.values():
            v = np.convolve(np.r_[v[-2:], v, v[:2]], (.5, 1, 1, 1, .5), "valid")
            row.append((v - v.mean()) / (v.std() + 1e-9))
        M.append(np.array(row))
        T.append(B)
    return M, T


def in_step(E, t, bpm):
    """A music video with a pause or a cut has the right beat but starts counting anew: every piece is turned until it lies on the others. -> (does it come back then, the pattern)
    Only for a tempo that is already found: turned freely, a wrong one fits a little better too."""
    M, T = _parts(E, t, bpm)
    keep = [i for i in range(len(M)) if np.isfinite(M[i]).all() and sum(v.sum() for v in T[i].values()) > 0]
    if len(keep) < 4:
        return 0.0, None
    turn = lambda a, s: np.roll(a, -s, axis=-1)
    fit = lambda a, b: np.array([float((a * turn(b, s)).mean()) for s in range(0, FINE, 2)])
    best = None
    for i in keep:                                                            # the piece the others agree with most is the guide
        F = {j: fit(M[i], M[j]) for j in keep if j != i}
        sc = float(np.median([f.max() for f in F.values()]))
        if best is None or sc > best[0]:
            best = (sc, i, {j: 2 * int(np.argmax(f)) for j, f in F.items()})
    _sc, i, S = best
    S[i] = 0
    R = [turn(M[j], S[j]).ravel() for j in keep]
    C = np.corrcoef(np.array(R))
    B = {k: sum(np.roll(T[j][k], -S[j]) for j in keep) / len(keep) for k in E}
    return float(np.median(C[np.triu_indices(len(R), 1)])), B


def comes_back(E, t, bpm, parts=6):
    """Does the drum pattern come back on the same places all through the song? 0-1. At the right tempo two bars in the first minute lie exactly over two bars in the last;
    at three quarters of it (how Take On Me was read) they smear. It asks the song itself, not a list of tempos - those make the same mistakes (24 Dec)."""
    M = np.array([m.ravel() for m in _parts(E, t, bpm, parts)[0] if np.isfinite(m).all()])
    C = np.corrcoef(M)
    return float(np.median(C[np.triu_indices(len(M), 1)]))


def fold(x, lo, hi, low=None):
    """x: the drums alone (mono, 44.1 kHz). -> {"bpm", "sure", "again", "bands": {band: how much starts in each of 192 slots of two bars}}. Where the bar begins is found later.
    Tempos of a whole octave around the style's are tried; the pulse proposes, the pattern that comes back decides."""
    x = np.asarray(x, np.float32)
    E, dt = _bands(x)
    E = {k: np.minimum(v, np.percentile(v, 99.7)) for k, v in E.items()}      # one crash is not a pattern
    tot = sum(np.sqrt(v) / (np.sqrt(v).std() + 1e-9) for v in E.values())
    t = np.arange(len(tot)) * dt
    z = tot - tot.mean()
    power = lambda bpm: sum(w * abs(np.dot(z, np.exp(-2j * np.pi * t * bpm / 60 * m))) for m, w in ((1, 1.0), (2, 1.0), (4, .8), (.5, .5)))
    mid = (lo * hi) ** .5
    T = np.arange(min(lo, mid / 1.41), max(hi, mid * 1.41), .1)
    p = np.array([power(b) for b in T])
    top = [i for i in range(1, len(T) - 1) if p[i] >= p[i - 1] and p[i] >= p[i + 1]]
    top = sorted(top, key=lambda i: -p[i])
    peaks = []
    for i in top:                                                             # the ten clearest pulses that aren't each other's edge
        if all(abs(T[i] / T[k] - 1) > .015 for k in peaks):
            peaks.append(i)
        if len(peaks) == 10:
            break
    got = []
    for i in peaks:
        b0 = float(T[i])
        fine = np.arange(b0 - .12, b0 + .12, .01)
        bpm = float(fine[int(np.argmax([power(b) for b in fine]))])
        a = comes_back(E, t, bpm)
        far = max(0.0, abs(np.log2(bpm / mid)) - np.log2(hi / mid))           # outside the style's own range: only when it is clearly better
        got.append((a + .15 * float(p[i] / p.max()) - .2 * far, bpm, a, float(p[i])))
    got.sort(reverse=True)
    _s, bpm, again, pw = got[0]
    B, cut = _turn(E, t, bpm), False
    if low is not None:                                                       # what starts in the bass track: in trap the 808 is the kick, and the drums alone show only the clap's thump
        L = _bands(np.asarray(low, np.float32)[:len(x)])[0]["kick"]
        L = np.minimum(L, np.percentile(L, 99.7))[:len(t)]
        E = {**E, "low": np.pad(L, (0, len(t) - len(L)))}
        B = _turn(E, t, bpm)
    if again < .75:                                                           # nothing comes back: is the song cut somewhere?
        tries = sorted(((*in_step(E, t, g[1]), g[1], g[3]) for g in got[:5]), key=lambda x: -x[0])
        if tries[0][0] > max(.6, again + .1) and tries[0][0] > tries[1][0] + .08:
            again, B, bpm, pw = tries[0]
            got = [(0, bpm, again, pw)] + [(0, x[2], x[0], x[3]) for x in tries[1:]]
            cut = True
    B = {k: [round(float(y), 3) for y in q / (q.max() + 1e-9)] for k, q in B.items()}
    return {"bpm": round(bpm, 2), "sure": round(pw / (float(np.median(p)) + 1e-9), 1), "again": round(again, 2),
            "next": [[round(g[1], 1), round(g[2], 2)] for g in got[1:4]], "bands": B, "v": 2, "look": 1, **({"cut": True} if cut else {})}


def _kick_band(F, eight):
    """How strongly a kick starts in each slot, 0-1. Where the 808 is the kick (eight) it is heard in the bass track too."""
    out = None
    for b in ("kick", "low") if eight and "low" in F["bands"] else ("kick",):
        v = np.asarray(F["bands"][b], float)
        v = np.convolve(np.r_[v[-1:], v, v[:1]], (.4, 1, .4), "valid")
        v = np.clip((v - np.percentile(v, 40)) / (np.percentile(v, 98) - np.percentile(v, 40) + 1e-9), 0, 1)
        if b == "low" and np.corrcoef(out, _soft(F["bands"]["snare"]))[0, 1] > .75 and v.max() > 0:
            out = v                                                           # the drums' low end falls where the claps fall: it is their thump, the kick is the 808
        else:
            out = v if out is None else np.maximum(out, .9 * v)
    return out


def _soft(v):
    v = np.asarray(v, float)
    v = np.convolve(np.r_[v[-1:], v, v[:1]], (.4, 1, .4), "valid")
    return np.clip((v - np.percentile(v, 40)) / (v.max() - np.percentile(v, 40) + 1e-9), 0, 1)


def eight(name):
    """Is the 808 this genre's kick? (Not in drill: there it is a line of its own.)"""
    return of(name)[0] in ("trap", "rage", "plugg", "phonk")


def read(F, main=(4, 12, 20, 28), eight=False):
    """What fold() kept -> {"kick": 32 steps, "snare": 32, "hats": 96 (triplets fit)}: how strongly each step of two bars is hit, 0-1."""
    n = {}
    for k, v in F["bands"].items():
        v = np.asarray(v, float)
        v = np.convolve(np.r_[v[-1:], v, v[:1]], (.4, 1, .4), "valid")
        n[k] = np.clip((v - np.percentile(v, 40)) / (v.max() - np.percentile(v, 40) + 1e-9), 0, 1)
    n["snare"] = np.sqrt(n["snare"] * np.maximum(n["body"], .25 * n["snare"]))   # a snare has a body and a crack; a hat only hisses
    n["snare"] /= n["snare"].max() + 1e-9
    if eight and "low" in F["bands"]:
        n["kick"] = _kick_band(F, True)
    st = FINE // 32
    best = max(range(FINE), key=lambda s: 5.6 / len(main) * sum(n["snare"][(s + st * j) % FINE] for j in main) + 1.2 * n["kick"][s] + .7 * n["kick"][(s + 16 * st) % FINE]
               + .15 * sum(n["hats"][(s + 2 * st * j) % FINE] for j in range(16)) - .5 * sum(n["snare"][(s + st * j) % FINE] for j in (0, 16) if j not in main))

    def steps(v, m):
        w = FINE // m
        r = np.array([max(v[(best + w * j + d) % FINE] for d in range(-(w // 3), w // 3 + 1)) for j in range(m)])
        return [round(float(q), 2) for q in r / (r.max() + 1e-9)]
    return {"kick": steps(n["kick"], 32), "snare": steps(n["snare"], 32), "hats": steps(n["hats"], 96)}


def rhythm(x, lo, hi, main=(4, 12, 20, 28), low=None, eight=False):
    F = fold(x, lo, hi, low)
    return dict(F, **read(F, main, eight))


def proven(r):
    """Its drums came back on the same places through the whole song, and at no other tempo nearly as well."""
    F = r["rhythm"]
    return F.get("again", 0) >= .5 and all(n[1] < F["again"] - .05 for n in F.get("next") or [])


def same_tempo(r):
    """Do the two readings of its tempo fit together? The song as a whole was timed too (r["bpm"]): half, double or the same is one tempo; that reading's habit of
    hearing rap a third too fast (96 as 129) is known. Anything else next to a beat that wasn't found clearly is a misreading: Take On Me came out as 126 (it is 169),
    Blinding Lights as 107 (171), Physical as 110 (147) - the style's own tempo range had no room for the real one."""
    a, b = float(r["rhythm"]["bpm"]), float(r.get("bpm") or 0)
    if not b or r["rhythm"].get("sure", 0) >= 20:
        return True
    return any(abs(a / (b * k) - 1) < .04 for k in (.5, 1, 2, .75))


def trusted(refs, style):
    """The songs that can be believed: the right upload (its title says so), a beat that was found clearly, a tempo two readings agree on and that isn't alone."""
    import re
    w = lambda x: set(re.findall(r"[a-z0-9]+", str(x).lower().replace("'", ""))) - {"the", "a", "feat", "ft", "official", "audio", "video"}
    ok = [r for r in refs if (r.get("rhythm") or {}).get("bands") and (proven(r) if r["rhythm"].get("v", 1) >= 2 else r["rhythm"].get("sure", 0) >= 9 and same_tempo(r))
          and len(w(r["q"].split(" - ")[-1]) & w(r.get("title"))) >= .5 * max(1, len(w(r["q"].split(" - ")[-1])))]
    if len(ok) < 3:
        return ok
    B = [float(r["rhythm"]["bpm"]) for r in ok]
    near = lambda m: [r for r, b in zip(ok, B) if abs(b / m - 1) < .16]
    if all(r["rhythm"].get("v", 1) >= 2 for r in ok):                         # some styles have two speeds (drift phonk: 118 and 185): the bigger camp, not the empty middle
        return max((near(b) for b in B), key=lambda g: (len(g), -np.std([x["rhythm"]["bpm"] for x in g])))
    return near(float(np.median(B)))


def line_map(refs, style):
    """Each song's kicks the way kick lines are written (styles.py "kick": 32 steps of two REAL bars): one row a song, 0-1, all facing the same way."""
    import composer as C
    half = bool(C.GENRES[of(style)[0]].get("half"))
    v = []
    for r in refs:
        F = r["rhythm"]
        k = _kick_band(F, eight(style))
        got = np.asarray(F["kick"], float)                                    # where read() put the bar's beginning
        turn = max(range(FINE), key=lambda s: sum(got[j] * k[(s + 6 * j) % FINE] for j in range(32)))
        k = np.roll(k, -turn)
        if half:
            k = np.maximum(k[:FINE // 2], k[FINE // 2:])                      # two real bars are one counted bar
        w = len(k) // 32
        v.append([max(k[(w * j + d) % len(k)] for d in range(-(w // 3), w // 3 + 1)) for j in range(32)])
    way = [0]
    for i, x in enumerate(v[1:], 1):                                          # all songs turned the way the others face
        mid = np.mean([np.roll(a, q) for a, q in zip(v, way)], axis=0)
        way.append(max((0, 16), key=lambda q: float(np.dot(np.roll(x, q), mid))))
    return np.array([np.roll(x, q) for x, q in zip(v, way)])


def middle(refs, part):
    """The style's own rhythm: the middle of its songs."""
    v = [r["rhythm"][part] for r in refs if (r.get("rhythm") or {}).get(part)]
    if len(v) >= 3:                                                           # two bars can be read from either half: all songs turned the way the others face
        keys = [np.r_[r["rhythm"]["kick"], r["rhythm"]["snare"]] for r in refs if (r.get("rhythm") or {}).get(part)]
        turn = lambda k, q: np.r_[np.roll(k[:32], q), np.roll(k[32:], q)]
        way = [0]
        for k in keys[1:]:
            mid = np.mean([turn(a, q) for a, q in zip(keys, way)], axis=0)
            way.append(max((0, 8, 16, 24), key=lambda q: float(np.dot(turn(k, q), mid))))
        v = [np.roll(x, q * len(x) // 32) for x, q in zip(v, way)]
    return [round(float(x), 2) for x in np.median(np.array(v), axis=0)] if len(v) >= 3 else None
