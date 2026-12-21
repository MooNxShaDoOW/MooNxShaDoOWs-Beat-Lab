"""The router: whatever the user types - loose English, typos, 14 other languages, long instrument lists - the
studio picks the right job (beat / remix / swap / again / rate ...) with the right genre and instruments."""
import random
import unittest

import _setup

S = _setup.studio()
import composer as C            # noqa: E402
import genre_instruments as GI  # noqa: E402

L = "https://youtu.be/AbCdEfGhIjK"   # any song link (not opened - routing works offline)

PHRASES = [  # (message, job, genre or instrument it must carry, the link must be the source)
    (f"remix {L} drill", "restyle", "drill", True), (f"{L} make it boom bap", "restyle", "boom bap", True),
    (f"{L} in drill", "restyle", "drill", True), (f"{L} drill remix", "restyle", "drill", True),
    (f"remix {L} with oud and darbuka", "swap", "oud", True), (f"swap instruments {L} with oud", "swap", "oud", True),
    (f"mode 2b {L} drill", "restyle", "drill", True), (f"keep my vocals from {L} change the beat to drill", "restyle", "drill", True),
    (f"remix {L}", "multiremix", "", True), (f"3 remixes of {L}", "multiremix", "", True),
    (f"make a beat like {L}", "beat", "", True), (f"what genre is {L}", "analyze", "", None),
    ("make a trap beat", "beat", "trap", None), ("trap beat", "beat", "trap", None), ("mode 1 drill", "beat", "drill", None),
    ("mode1 trap 140", "beat", "trap", None), ("give me hard drill beat", "beat", "drill", None),
    ("cook a boombap beat", "beat", "boom bap", None), ("lofi beat pls", "beat", "lo-fi", None),
    ("gfunk beat", "beat", "g-funk", None), ("rnb beat", "beat", "r&b", None), ("trapp beat", "beat", "trap", None),
    ("make a phone call beat", "beat", "", None), ("make a beat called waiting", "beat", "", None),
    ("again", "again", "", None), ("another one", "again", "", None), ("one more", "again", "", None),
    ("again but drill", "again", "drill", None), ("same but rage", "again", "rage", None),
    ("make it drill", "again", "drill", None), ("do it again in phonk", "again", "phonk", None), ("remix it", "again", "", None),
    ("is everything ok", "doctor", "", None), ("check the last one", "check", "", None),
    ("this is fire", "rate", "", None), ("i dont like it", "rate", "", None),
]
LANGS = [
    ("bikinin beat trap", "beat", "trap"), ("bikin 3 beat: drill, phonk dan r&b", "beat", "drill,phonk,r&b"),
    ("bikin beat lo-fi, hook dari awal", "beat", "lo-fi"), (f"remix {L} boom bap", "restyle", "boom bap"),
    ("lebih gelap", "revise", None), ("versi lain", "again", None),
    ("trapのビートを作って", "beat", "trap"), ("ビートを3つ作って：drill、phonkとr&b", "beat", "drill,phonk,r&b"),
    ("lo-fiのビートを作って、フック早め", "beat", "lo-fi"), (f"リミックス {L} boom bap", "restyle", "boom bap"),
    ("もっとダークに", "revise", None), ("別テイク", "again", None), ("トラップのビートを2つ作って", "beat", "trap"),
    ("trap 비트 만들어줘", "beat", "trap"), ("비트 3개 만들어줘: drill, phonk 그리고 r&b", "beat", "drill,phonk,r&b"),
    ("lo-fi 비트 만들어줘, 훅 빨리", "beat", "lo-fi"), (f"리믹스 {L} boom bap", "restyle", "boom bap"),
    ("더 어둡게", "revise", None), ("다른 테이크", "again", None), ("트랩 비트 두 개 만들어줘, 최고 품질", "beat", "trap"),
    ("mach mir einen trap beat", "beat", "trap"), ("mach 3 beats: drill, phonk und r&b", "beat", "drill,phonk,r&b"),
    ("mach einen lo-fi beat, hook früh", "beat", "lo-fi"), (f"remix {L} boom bap", "restyle", "boom bap"),
    ("dunkler", "revise", None), ("noch ein take", "again", None), ("mach 2 trap beats, beste qualität", "beat", "trap"),
]


def _genre_of(a):
    return (",".join(a["genres"]) if a.get("genres") else "") or ",".join(x.lower() for x in (a.get("take_genres") or [])) \
        or a.get("target_genre_tags") or a.get("genre") or a.get("new_instruments") or ""


class Routing(unittest.TestCase):
    def test_english(self):
        bad = []
        for q, mode, want, linked in PHRASES:
            r = S._route(q)
            a = r["args"]
            src = a.get("song") or a.get("song_query_or_file") or a.get("reference_audio_path") or ""
            ok = r["mode"] == mode and want.lower() in str(_genre_of(a)).lower() and (linked is None or ("AbCdEfGhIjK" in src) == linked)
            if not ok:
                bad.append((q, r["mode"], _genre_of(a), src))
        self.assertEqual(bad, [])

    def test_other_languages(self):
        bad = []
        for q, mode, want in LANGS:
            r = S._route(q)
            a = r["args"]
            got = ",".join(x.lower() for x in (a.get("take_genres") or [])) or a.get("target_genre_tags") or a.get("genre") or ""
            if r["mode"] != mode or (want and want not in str(got)):
                bad.append((q, r["mode"], got))
        self.assertEqual(bad, [])

    def test_instruments_reach_the_composer(self):
        """Every instrument name, alone and in random combos with moods and several genres, through every job."""
        rnd = random.Random(1)
        names = sorted(set(GI.NAMES.values()))
        known = list(GI.NAMES.keys())
        moods = list(S._MOODS)[:12]
        genres = list(C.GENRES)

        def art(w):
            return "an" if w[:1].lower() in "aeiou" else "a"

        def listed(a):
            return a[0] if len(a) <= 1 else ", ".join(a[:-1]) + " and " + a[-1]
        bad = []

        def check(q, mode, field, want):
            r = S._route(q)
            got = [x.strip() for x in S._instruments_in_text(str(r["args"].get(field, "")))]
            miss = [i for i in want if i not in got]
            unknown = [i for i in want if not C.asked_instruments(i, known)]
            if r["mode"] != mode or miss or unknown:
                bad.append((q, r["mode"], miss, unknown))
        for i in names:
            g = rnd.choice(genres)
            check(f"make {art(g)} {g} beat with {i}", "beat", "prompt_tags", [i])
            check(f"remix {L} {g} with {i}", "restyle", "target_genre_tags", [i])
            check(f"swap the instruments of {L} with {i}", "swap", "new_instruments", [i])
        for _ in range(150):
            ins = rnd.sample(names, rnd.randint(1, 3))
            ms = rnd.sample(moods, rnd.randint(0, 2))
            gs = rnd.sample(genres, rnd.randint(1, 3))
            mood = " ".join(ms) + " " if ms else ""
            q = f"make {len(gs)} {mood}beats: {', '.join(gs)} with {listed(ins)}" if len(gs) > 1 \
                else f"make {art(mood or gs[0])} {mood}{gs[0]} beat with {listed(ins)}"
            check(q, "beat", "prompt_tags", ins)
            a = S._route(q)["args"]
            got = [x.lower() for x in (a.get("take_genres") or [])] if len(gs) > 1 else [str(a.get("genre", "")).lower()]
            if [g.lower() for g in gs] != got:
                bad.append((q, "genres", got))
            check(f"remix {L} {gs[0]} with {listed(ins)}", "restyle", "target_genre_tags", ins)
            sw = rnd.sample(names, rnd.randint(1, 4))
            check(f"swap the instruments of {L} with {', '.join(sw + ms)}", "swap", "new_instruments", sw)
        self.assertEqual(bad[:10], [])


class SelfTest(unittest.TestCase):
    def test_studio_selftest(self):
        """The studio's own self-test (the one Health runs): every example message understood."""
        out = S._selftest()
        line = out.splitlines()[0]
        ok, total = line.split(":")[1].split("messages")[0].strip().split("/")
        self.assertEqual(ok, total, out[:2000])


if __name__ == "__main__":
    unittest.main()


class RefineControl(unittest.TestCase):
    """22 Dec (MooNxShaDoOW: "refine / change my last beat - allow for more control"): the Change panel writes
    'make it a little darker, a lot more bass <file>' - every change, at every strength, reaches the revise job."""
    CH = ["darker", "brighter", "more bass", "less bass", "bigger hooks", "emptier verses", "punchier drums", "wider", "louder", "quieter"]
    F = "Drill_138BPM_Em_Hook1@56s_Hook2@167s.mp3"

    def test_every_change_and_amount_routes_to_revise(self):
        bad = []
        for c in self.CH:
            for a in ("", "a little ", "a lot "):
                r = S._route(f"make it {a}{c} {self.F}")
                if r["mode"] != "revise" or self.F.replace(".mp3", "") not in str(r["args"].get("file")):
                    bad.append((a + c, r["mode"], r["args"].get("file")))
        self.assertEqual(bad, [])

    def test_amounts_are_read_per_change(self):
        A = S._amounts("make it a little darker, a lot more bass, punchier drums and a lot wider")
        self.assertEqual(A, {"dark": 0.5, "bass_up": 2.0, "punch": 1.0, "wide": 2.0})
        self.assertEqual(S._amounts("make it darker"), {"dark": 1.0})
        self.assertEqual(S._amounts("make it a little louder"), {"louder": 0.5})
