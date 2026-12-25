# Beat Lab for agents

Beat Lab composes a beat note by note, plays it on recorded instruments, masters it and then has a team of listeners judge it. You ask; the user hears.

## start: the way of working
1. `make_beat(genre="trap")` - the genre is all it needs. Then `wait_for_beats()`, again and again while `state` is "still working" (1-2 minutes a beat).
2. Tell the user in one or two sentences: the file name, the score, the one thing to fix. Beat Lab's own window shows and plays it.
3. The user wants it different: `adjust_beat` for the sound, `change_beat` for what plays, a new `make_beat` for another idea. The original always stays.
- "Beat Lab isn't open" -> `open_beat_lab()`. You can send requests while it warms up.
- Several requests at once are fine: they wait in one queue with the user's own. Up to 3 beats fit in one `make_beat(count=3)`.
- Changed your mind: `cancel_waiting()` for what hasn't started, `stop_job()` for what is running.

## recipes: what the user says -> what you call
| The user says | You call |
|---|---|
| "a sad trap beat to sing on" | `make_beat("trap", moods=["sad"])`, then `adjust_beat(["space for vocals"])` if the Singer scores under 7 |
| "background music for my video, 2 minutes" | `make_beat("lo-fi", moods=["chill"], hooks=0, length_seconds=120, leave_out=["producer tag"])` |
| "an hour of studying, something long in the background" | `make_beat("lo-fi", length_seconds=600)` - 10 minutes is the longest; over 300 seconds a beat plays without hooks |
| "something like Detroit / UK drill / neo soul" | `make_beat("detroit")` - a style works like a genre |
| "short verses, get to the hook fast" | `make_beat("trap", verse_bars=8, hook_early=True)` |
| "no drums, I'll add mine" | `make_beat("boom bap", leave_out=["drums"])`, or `export_beat(what=["stems", "midi"])` of a finished one |
| "a beat like <link>" | `beat_like_song(link)` - its sound and feel, never its melody |
| "I like it but the piano is annoying" | `beat_parts(file)` to see which part the piano is, then `change_beat(file, instruments={"lead": "flute"})` |
| "same beat, other melody" | `change_beat(file, new_part=["lead"])` |
| "hats too loud" | `change_beat(file, volumes_db={"hats": -4})` |
| "make it darker, more bass" | `adjust_beat(["darker", "more bass"], file)` |
| "give me the best one" | `list_beats(sort="best", limit=5)`, or `make_beat(..., best_quality=True)` |
| "for FL Studio / Ableton" | `export_beat(file)` - stems, MIDI, master, mix in one folder |

## improve: getting from good to great
1. `beat_report(file)`: read `biggest_fix`, `problems` and each member's `complains`.
2. Change ONE thing, the one that matters most:
   - muddy, boomy -> `adjust_beat(["less bass"])`; thin, light low end -> `["more bass"]`; dull -> `["brighter"]`; narrow -> `["wider"]`
   - busy under the voice -> `change_beat(mute=["arp"])` or `["counter"]`, or `adjust_beat(["space for vocals"])`
   - soft or muffled -> `adjust_beat(["brighter"])` or `["punchier"]`; the user finds it boring or repetitive -> a new idea, not a mix: `change_beat(new_part=["lead", "drums"])` or another `make_beat`
   - ticky hats -> `change_beat(volumes_db={"hats": -3})`
3. `compare_beats([before, after])`. Better: keep going from the new file. Not better: go back to the old one - it is still there.
4. Stop after two or three rounds and let the user listen. Three different beats teach you more about his taste than ten versions of one.

## scores: what the numbers mean
- `head_of_quality` is the one to quote. 8 and up = ready to use, 7 = fine with a weak spot, 6 and under = make another one.
- `team`: each member hears one job - Producer (arrangement), Singer / Rapper (room for a voice), DJ (tempo, intro), Engineer (level, clipping), Listener (excitement), A&R (does it fit the genre).
- The Listener is always the strictest; 5-6 is normal for instrumentals. Differences under 0.5 mean nothing.
- It can't judge timing, wrong notes or repetition by ear (the notes are checked before the beat is played). Never tell the user a beat is off-time or repetitive because of a score.
- It is a machine's opinion. When the user says it's good, it's good - and `save_users_rating` only with a number he told you.

## genres: choosing well
- `list_choices()` has the genres, the moods and every style with one sentence about it; `list_choices("trap")` adds the instruments that suit trap.
- An instrument the user names always plays, even an unusual one. If he names none, leave it empty: the team picks, and every beat gets another band.
- The same for tempo and key: only set them when the user (or his recorded voice) needs them.

## mistakes: what goes wrong
- Waiting only once: "still working" is not a failure. Call `wait_for_beats` again.
- Sending the request again because it takes long: now there are two.
- Filling in every field: you get your taste instead of the team's variety.
- Reading the whole report aloud: one sentence is enough.
- Changing five things at once: nobody can tell what helped.
- Calling a beat "great" from the score alone, or saving your own opinion as the user's rating.
