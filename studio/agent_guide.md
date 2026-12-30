# Beat Lab for agents

Beat Lab composes a beat note by note, plays it on its instruments, masters it and then judges it itself. You ask; the user hears.

## start: the way of working
1. `make_beat(genre="trap")` - the genre is all it needs. Then `wait_for_beats()`, again and again while `state` is "still working" (1-3 minutes a beat; a remix or a beat like a song takes longer, about 5 to 20 minutes on a PC without an NVIDIA graphics card).
2. Tell the user in one or two sentences: the file name, Beat Lab's own opinion with its weakest point, and `why` from `beat_report` if they wonder about a choice. Beat Lab's own window shows and plays it.
3. The user wants it different: `adjust_beat` for the whole sound, `change_beat` for single parts, a new `make_beat` for another idea. The original always stays.
- "Beat Lab isn't open" -> `open_beat_lab()`. You can send requests while it warms up.
- Several requests at once are fine: they wait in one queue with the user's own. Up to 3 beats fit in one `make_beat(count=3)`.
- Changed your mind: `cancel_waiting()` for what hasn't started, `stop_job()` for what is running.

## recipes: what the user says -> what you call
| The user says | You call |
|---|---|
| "a sad trap beat to sing on" | `make_beat("trap", moods=["sad"])`, then `adjust_beat(["space for vocals"])` if the Singer scores under 7 |
| "background music for my video, 2 minutes" | `make_beat("lo-fi", moods=["chill"], hooks=0, length_seconds=120)` |
| "an hour of studying, something long in the background" | `make_beat("lo-fi", length_seconds=600)` - 10 minutes is the longest; over 300 seconds a beat plays without hooks |
| "something like Detroit / UK drill / deep house" | `make_beat("detroit")` - a style works like a genre |
| "g-funk" / "old school 90s g-funk" | `make_beat("g-funk")` is clean and modern; `make_beat("90s g-funk")` is fuller and warmer, like the old records |
| "a house track a DJ can mix" | `ask_studio("make a deep house beat, club mix")` - drums alone at both ends; house styles only |
| "short verses, get to the hook fast" | `make_beat("trap", verse_bars=8, hook_early=True)` |
| "no drums, I'll add mine" | `make_beat("boom bap", leave_out=["drums"])`, or `export_beat(what=["stems", "midi"])` of a finished one |
| "a beat like <link>" | `beat_like_song(link)` - its sound and feel, never its melody |
| "I like it but the piano is annoying" | `beat_parts(file)` to see which part the piano is, then `change_beat(file, instruments={"lead": "flute"})` |
| "same beat, other melody" | `change_beat(file, new_part=["lead"])` |
| "keep the tune, new drums, another bass sound, a bit darker" | one call: `change_beat(file, new_part=["drums"], instruments={"bass": "other"}, make_it=["darker"], how_much="a little")` |
| "other drums, same rhythm" | `change_beat(file, drum_kit="other")` - "other kit" changes the sound, `new_part=["drums"]` the pattern |
| "that last note is wrong", "one octave up there" | `beat_notes("lead", file=file)`, then `change_beat(file, notes=...)` with only the notes that change. A change in one hook goes into every hook |
| "use my kick", "with my guitar" | `beat_parts(file)` lists the user's own sounds: `change_beat(file, own_drums={"kick": "their name for it"})`, `instruments={"lead": "their name for it"}`. In a new beat: `make_beat("trap", instruments=["their name for it"])`. New files are added in the app: Mixer, My sounds |
| "hats too loud" | `change_beat(file, volumes_db={"hats": -4})` |
| "make it darker, more bass" | `adjust_beat(["darker", "more bass"], file)` |
| "give me the best one" | `list_beats(sort="best", limit=5)`, or `make_beat(..., best_quality=True)` |
| "for FL Studio / Ableton" | `export_beat(file)` - one WAV per part, MIDI, master, mix in one folder |
| "only the MIDI" / "to sell it" | `export_beat(file, what=["midi"])` / `export_beat(file, what=["mp3", "notag"], title="...")` |
| "something is broken", "this isn't drill at all" | You can't report it for them. The button is "Report a problem": at the end of a beat's report and of the Guide page. It opens a form in their browser; they send it |

## improve: getting from good to great
1. `beat_report(file)`: `biggest_fix` is the weakest point; then `problems` and each member's `complains`.
2. Start with the weakest point. To learn what helped, change one thing; several at once only when the user asked for them:
   - muddy, boomy -> `adjust_beat(["less bass"])`; thin, light low end -> `["more bass"]`; dull -> `["brighter"]`; narrow -> `["wider"]`
   - busy under the voice -> `change_beat(mute=["arp"])` or `["counter"]`, or `adjust_beat(["space for vocals"])`
   - soft or muffled -> `adjust_beat(["brighter"])` or `["punchier"]`; the user finds it boring or repetitive -> a new idea, not a mix: `change_beat(new_part=["lead", "drums"])` or another `make_beat`
   - ticky hats -> `change_beat(volumes_db={"hats": -3})`
3. `compare_beats([before, after])`. Better: keep going from the new file. Not better: go back to the old one - it is still there.
4. Stop after two or three rounds and let the user listen. Three different beats teach you more about their taste than ten versions of one.

## scores: what the numbers mean
- `head_of_quality` is the one to quote. Call it "Beat Lab's own opinion" and always name the weakest point (`biggest_fix`) with it. 8 and up = ready to use, 7 = fine with a weak spot, 6 and under = make another one.
- `team`: each member hears one job - Producer (arrangement), Singer / Rapper (room for a voice), DJ (tempo, intro), Engineer (level, clipping), Listener (excitement), A&R (does it fit the genre).
- The Listener is always the strictest; 5-6 is normal for instrumentals. Differences under 0.5 mean nothing.
- It can't judge timing, wrong notes or repetition by ear (the notes are checked before the beat is played). Never tell the user a beat is off-time or repetitive because of a score.
- `why` says why the beat is this way (tempo, form, tune), from what was really used. No `why` = nothing certain to say; don't make one up.
- It is a machine's opinion. When the user says it's good, it's good - and `save_users_rating` only with a number they told you. It matters: after five clear ones in a genre (8 to 10, or 1 to 4), new beats there lean a little toward what they liked. They can switch that off in Settings, Your ratings.

## genres: choosing well
- `list_choices()` has the genres, the moods and every style with one sentence about it; `list_choices("trap")` adds the instruments that suit trap. House and its styles are listed under pop and are asked for by name.
- G-funk comes in two sounds. Plain g-funk: a clear lead that carries most hooks, light keys that sit high, a bass that flows. "90s g-funk": fuller, lower keys, a thicker sound and more room for a voice in the hooks. Both follow the user's Mixer, and each has a page of its own there. To rap or sing over the hook of a plain one: `adjust_beat(["space for vocals"], file)`, or the user sets it in the app: Mixer, G-funk, Room for a voice.
- Plain pop has six kinds that take turns: disco, electro, band, slow piano, acoustic, tropical. `bpm` picks among them (70-90 slow piano, 114-128 electro ...). To always get one kind, the user sets it in the app: Mixer, Pop, Kind of pop.
- "Make them all more minimal / harder / more melodic / old-school": that is the producer character. You can't set it; the user does, in the app: Mixer, the genre, Sound & feel, Producer character. For one beat use what you have: `change_beat(mute=[...])`, `adjust_beat(["punchier"])`.
- An instrument the user names always plays, even an unusual one. If they name none, leave it empty: the team picks, and every beat gets another band.
- Beat Lab remembers the ideas of the last 120 beats of each genre and keeps away from them by itself. For another idea just make another beat; no trick words are needed.
- The same for tempo and key: only set them when the user (or their recorded voice) needs them.

## moods: what is possible, and how to explain it
- A mood changes key, chords, speed, the height and density of the tune, and the instruments. The genre stays: a happy g-funk is a sunnier g-funk, still in minor, with its own bass and backbeat.
- Up to two moods. The first one leads (key and speed), the second fills in the rest. `["dark", "melodic"]` and `["melodic", "dark"]` are not quite the same beat.
- Go well together: dark + melodic, sad + smooth, happy + bouncy, epic + dark. Nearly the same thing: sad + emotional, chill + smooth, aggressive + hard: one of them is enough.
- Happy + sad is real: a bittersweet beat. Happy first = a light step under minor chords; sad first = a slow step under warm chords.
- Can't be done in one beat: chill or smooth with aggressive, hard, energetic or hype; romantic with aggressive or hard. They need the opposite speed and touch. Beat Lab keeps the first one and says so in `good_to_know`: tell the user, and offer two beats.
- Not every mood lives in every genre. Then the nearest honest one is made (a "happy" phonk stays dark, an "epic" g-funk becomes a dark one with weight). Say that instead of promising more, or suggest a genre where the mood is at home.
- What the user set wins over the mood: bpm, key, instruments and their Mixer. "Sad" at 170 BPM stays at 170 and gets sad through its chords and tune. If the mood matters most, leave bpm and key empty.
- The report has a line "the mood (...): 4 of 5 signs there" with what is missing. It reads the notes; it can't feel. The user's ears decide.

## mistakes: what goes wrong
- Waiting only once: "still working" is not a failure. Call `wait_for_beats` again.
- Mixing up results: every result carries its own `request`. Match by that, not by the order you asked in.
- Leaving out nearly everything: with one kind of part left a beat is nearly empty and scores low. Two or three things left out is plenty.
- Sending the request again because it takes long: now there are two.
- Filling in every field: you get your taste instead of the team's variety.
- Reading the whole report aloud: one sentence is enough.
- Making three versions for three changes: one `change_beat` does them together.
- Calling a beat "great" from the score alone, or saving your own opinion as the user's rating.
