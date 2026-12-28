"""Real instruments under the names people type, and the nearest sound the studio has. It is said on screen every time: a viola is not a violin section."""
import re

NEAREST = {
    "organ": ("hammond b3", "hammond", "b3 organ", "vox organ", "farfisa"),
    "strings": ("viola", "string quartet", "orchestral strings", "solina", "fiddle"),
    "staccato strings": ("spiccato",),
    "brass": ("horn section", "bass trombone"),
    "horn": ("french horn",),
    "sax": ("alto sax", "alto saxophone"),
    "trumpet": ("cornet", "flugelhorn", "mariachi trumpet"),
    "flute": ("alto flute", "piccolo", "recorder"),
    "analog pad": ("juno", "jupiter", "prophet", "oberheim", "cs80"),
    "synth lead": ("ms20", "sh101"),
    "fm piano": ("dx7", "fm synth"),
    "piano": ("felt piano", "cp70"),
    "upright piano": ("honky tonk",),
    "pluck": ("pluck synth", "arpeggio", "arp"),
    "guitar": ("clean guitar", "stratocaster", "telecaster", "jazzmaster", "rickenbacker"),
    "jazz guitar": ("hollowbody",),
    "rock guitar": ("distortion guitar", "distorted guitar", "overdrive guitar", "metal guitar", "les paul", "sg guitar"),
    "acoustic guitar": ("12-string guitar",),
    "bass guitar": ("fretless bass", "picked bass", "precision bass", "hofner bass"),
    "upright bass": ("contrabass",),
    "talk box": ("vocoder",),
    "chimes": ("wind chimes",),
}
_OF = sorted(((n, to) for to, names in NEAREST.items() for n in names), key=lambda x: -len(x[0]))
#  a song's own title is never touched: links, remixes, "like <song>", "Artist - Title", anything in quotes
_TITLE = re.compile(r"(?i)https?://|\bremix|\brestyle|\bswap\b|\blike\b|\s[-\u2013\u2014]\s|[\"\u201c\u201d]")


#  ("no arp" is understood already: the moving figure stays silent)
def nearest(text):
    """-> (the request with names the studio knows, what to tell the user)"""
    t, said = str(text or ""), []
    if _TITLE.search(t) or t.startswith(("mixer edit {", "pro export {")):
        return t, said
    for name, to in _OF:
        rx = re.compile(r"(?i)(?<![\w-])" + (r"(?<!no )(?<!without )(?<!mute the )" if name.startswith("arp") else "") + r"\s+".join(map(re.escape, name.split())) + r"(?![\w-])")
        if rx.search(t):
            t = rx.sub(to, t)
            said.append(f"Beat Lab has no {name} of its own - this beat uses its closest sound: {to}")
    return t, said
