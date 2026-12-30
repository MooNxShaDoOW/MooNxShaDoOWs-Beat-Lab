// MooNxShaDoOW's Beat Lab - THE GUIDE (19 Dec: replaces the developer "Rules" page). How the studio works, how every
// review is calculated, how to get the best out of it, tips and tricks. Every section is here in all
// 15 languages. The text is plain data: drawGuide() turns it into the page with a contents bar. {{Make it}} in a text is that button's own name in the
// person's language (i18n.js), so the guide never calls a button by another name; {{For {0}|trap}} fills its gap, {{~Light (older or busy PC)}} leaves the brackets out.
"use strict";
const GUIDE = {
en: [
["start", "Start here", `
<p>MooNxShaDoOW's Beat Lab writes beats and plays them on instruments, right on your PC - the audio is played, not generated. New beats need no internet once it's installed;
song links, remixes and looking up a song do. Three clicks get you a beat:</p>
<ol><li><b>Create</b> - pick what you want to do (a new beat, a remix…), then the genre and anything else you like.</li>
<li><b>Make it</b> - or <b>Surprise me</b>, if you don't know what to pick: it takes a genre your last beats didn't have. The beat is written, played, mixed and reviewed (a few minutes, longer without an NVIDIA graphics card). Busy? It waits in the queue.</li>
<li><b>Listen and rate it</b> - in the Library or Ratings, give it 1-10. Your ratings teach the team your taste.</li></ol>
<p class="g-tip">Nothing to type: the only thing you ever paste is a song link (there's a Paste button). YouTube works best;
if YouTube is blocking downloads for a few hours, paste the same song's Spotify, Apple Music, Deezer or SoundCloud link instead.
A beat that should follow a song is never swapped for a generic genre beat - if the song can't be fetched, nothing is made and you're told why.</p>`],

["make", "What it can make", `
<table class="g-t">
<tr><td><b>New beat</b></td><td>Up to 3 genres at once (one beat each), or up to 3 beats of one genre. Add a mood, up to 3 instruments,
a tempo and key, the beat length (2:00 to 10:00) and the number of hooks (over 5:00 a beat plays without hooks), "Hook early", "Best quality". 12 genres: drill, trap, phonk, rage, plugg, g-funk, boom bap, lo-fi, hip hop, r&b, pop, house. A line under the genre says what it sounds like. Pick one genre and its styles appear under it: Jersey club, Detroit, Milwaukee, crunk (trap) - UK, New York, Chicago, Jersey, jerk drill (drill) - drift, Brazilian, Memphis (phonk) - pluggnB, dark plugg, jerk (plugg) - 90s g-funk (g-funk) - jazz rap (boom bap) - jazzhop (lo-fi) - modern West Coast, New Orleans bounce (hip hop) - neo soul, trap soul, new jack swing (r&b) - synth-pop, dance pop (pop) - deep, tech, afro house (house). In the Library house beats are filed under pop.</td></tr>
<tr><td><b>Beat like a song</b></td><td>Paste a song link (YouTube, Spotify, Apple Music, Deezer or SoundCloud) or press <b>Use a song file</b> and pick a song on this PC: a NEW beat with the song's tempo, key and feel. Turn on <b>Follow it closely</b> and it also plays the song's chords and follows its layout (where the verses and hooks fall). Its melody is never copied. Your Mixer settings are left out - the song decides. If the link can't be used, nothing is made and the app asks for the song another way.</td></tr>
<tr><td><b>Remix a song</b> <em class="b-exp">Experimental</em></td><td>The singer's vocal stays; the studio plays a new genre on the song's own tempo, chords and structure.
Up to 3 genres in one go.</td></tr>
<tr><td><b>Swap instruments</b> <em class="b-exp">Experimental</em></td><td>The song's drums and vocal stay; the instruments you pick replay its chords and melody.</td></tr>
<tr><td><b>Change my last beat</b></td><td>Another take, Make it better, or darker / brighter / more bass / less bass / bigger hooks /
emptier verses / punchier drums / wider / louder / quieter - pick several, and for each one <b>how much</b> (A little, Normal, A lot).
With more than one beat you choose which; the wand on any library beat → <b>More control</b> opens the same panel for that beat.
<b>Open in the Mixer</b> is one click away for volumes, instruments or a new melody. The original is always kept.
<b>Part by part</b> changes several things at once: keep the drums, get a new melody, give the bass another sound (hover a sound to hear it) and add a quick change - all in one new version, and what you keep is played exactly as before.
The change stays with the beat: open it in the Mixer or export it and it is still darker, with every hook as big as you made it.</td></tr>
<tr><td><b>Check a song</b></td><td>The team reviews your last beat, or researches a YouTube song (genre, tempo, key, structure).</td></tr>
</table>`],

["words", "What the words mean", `
<table class="g-t">
<tr><td><b>Hook</b></td><td>The part everyone remembers and sings along to (the chorus). It comes back 2 or 3 times in most beats.</td></tr>
<tr><td><b>Verse</b></td><td>The longer part between the hooks, with room to rap or sing.</td></tr>
<tr><td><b>808</b></td><td>The deep, long bass of trap and drill, named after an old drum machine. You feel it more than you hear it - small phone speakers hardly play it.</td></tr>
<tr><td><b>BPM</b></td><td>Beats per minute: how fast the beat is. 75 is slow, 140 is fast.</td></tr>
<tr><td><b>Key</b></td><td>The home note and mood of the melody, for example Am. The small m means minor, which often sounds darker; without it, it's major. Singers use it to find a beat that fits their voice.</td></tr>
<tr><td><b>Stems</b></td><td>The beat in separate files - drums, bass, melody - so you or an engineer can mix them yourselves.</td></tr>
<tr><td><b>Master</b></td><td>The finished file: the last step evens out the sound and brings it to the loudness Spotify and YouTube play at.</td></tr>
</table>`],

["how", "How a beat is made", `
<ol><li><b>The plan.</b> The genre's DNA (its tempo range, drum pattern, 808 style, chords, instruments) plus your Mixer settings and
what you picked. Your recent beats are remembered, so the next one uses a different shape, kit and progression.</li>
<li><b>The composer writes</b> chords (from the genre's own book of loops, away from your last beats), a melody made for those chords, a counter-melody, bass / 808 and drums - every 4 bars something changes.</li>
<li><b>Real instruments play it</b>: free CC0 sample libraries (Versilian, Karoryfer) and the studio's own synths.
The team's <b>Session Player</b> plays every part the way musicians play that instrument in that genre: strings and winds legato
(winds breathe), guitar chords strummed and its lines fretted with hammer-ons, keys rolled and touched lightly, the g-funk whistle gliding;
drill, trap and pop on the grid, boom bap, lo-fi, r&b and g-funk laid back behind it; each genre's colour on its instruments.
The piano is re-pedalled as the harmony moves (with the real key-release sound), strings, winds and voices sit a
few cents off like real players, a soft note on a one-layer sound is darker than a hard one, and recorded sounds come before
modelled ones. <b>Human feel</b> in the Mixer (Sound & feel) makes the playing tighter or looser. The Session Player's line in the report says how the beat was played. (The knowledge comes from producers' and players' own guides - the sources are
kept in <code>session_player.py</code>.)
The <b>Producer</b> works alongside: each melodic part is placed by how loud it really sounds, a low cut leaves the low end to the 808 and bass,
and the other parts step aside where the lead sings. The <b>mood</b> you pick changes the music itself: key, chords, speed, tune and instruments, always inside the genre.
The studio's own modelled instruments (Rhodes, Wurlitzer, organ, music box, celesta, toy piano, choir, accordion, harmonica, steelpan, handpan) are built from how the real ones make their sound - a Rhodes only barks when it's hit hard.
The team writes 16 drafts on paper and plays only the one it agrees on (Best quality plays three and keeps the one that sounds best). When you ask for several genres, the next beat is already being played while this one is mastered; before every beat the studio checks how busy your PC is and how hot the graphics card is, and slows down when it needs to (Settings - Performance - Light never does two things at once).</li>
<li><b>Its own drums</b>: hats, shaker, open hat, rim, kick, snare and clap are made for this one beat - from real strokes or from nothing - and the studio
keeps the ones that sound least like your last 40 beats. The hats come in at a different place each time. (The report says what keeps the time.)</li>
<li><b>The mix and master</b>: each instrument is balanced and EQ'd on its own (never the whole mix), aimed at the genre's
real records - each beat at one real song's balance, so beats differ the way records do - then mastered to the level Spotify and YouTube play at (-14 LUFS, peaks under -2 dB).</li>
<li><b>The team listens</b> and writes the report you see (below).</li></ol>
<p><b>The song shape:</b> around 3:30, or near the length you set in the Mixer (up to 10:00; over 5:00 without hooks), always with natural sections, intro, verses and <b>2 or 3 hooks</b> (half the beats each). Hook 1 lands between 0:30 and 1:00.
A 2-hook beat leaves a long, open verse 3 for a singer or rapper, and its layers keep rotating so it never sits still. One sound belongs to the hooks alone, verses fill up as they go, every hook is
reached another way, and the last chord rings out.
The file name tells you where to start singing: <code>Trap_140BPM_Am_Hook1@45s_Hook2@115s.mp3</code>.</p>`],

["remix", "Remixes (experimental)", `
<p class="g-tip">Honestly: remixes are experimental. A vocal split out of a finished song is never as clean as a studio
acapella, and the new chords don't always sit perfectly under the singer - so results vary from song to song. New beats
are the Beat Lab's main event. If you want to improve remixes, the code is open (MIT) - see the README.</p>
<ul><li>The song is split into vocal, drums, bass and music; the vocal is cleaned so no old music leaks through.</li>
<li>The new beat is built on the song's own beats: its tempo is measured to 0.005 BPM and the grid locks on the kick and snare,
so the rap stays in the pocket.</li>
<li>If the song's tempo is far from the genre (a 91 BPM song as trap), it's gently sped up or slowed (pitch unchanged) when it can,
and the Producer tells you which genres fit the song better.</li>
<li>The song's own chorus is found (from its lyrics or where it repeats) and gets the hook treatment.</li></ul>
<p class="g-tip">Best results: songs with a clear beat, and a genre close to the song's tempo. Want the original groove? Use Swap instruments.</p>
<p>The vocals and the song still belong to their owners: ask them before you publish or sell a remix or a swap.</p>`],

["reviews", "How reviews are calculated", `
<p>Every beat gets a <b>verdict</b>, a <b>team</b> of seven and one grade: <b>Beat Lab's own opinion</b>. It is a program's opinion, always shown with the beat's
weakest point; your own score stands apart from it, and your ears decide. Read it first - it matched the creator's own ratings best (r = 0.82).</p>
<h4>1. The critic's verdict (GOOD / WEAK / BAD)</h4>
<p>It measures the beat - loudness, peaks, clicks, phase, stereo width, low end and top end against the genre's real records,
how much the hooks lift, how steady the groove is - and listens with an AI listening model: does it sound like the genre you asked for
(compared with that genre's reference songs and your own examples)? Each problem has a weight:</p>
<table class="g-t"><tr><td>2</td><td>wrong genre ("NOT TRAP YET"), muddy or thin low end</td></tr>
<tr><td>1</td><td>clicks or glitches, sharp clicky hats, phase, loudness, hooks that don't lift, like your rejects</td></tr>
<tr><td>½</td><td>small notes: narrow, soft or muffled, mix differs from the references</td></tr></table>
<p><b>GOOD</b> = under 1 · <b>WEAK</b> = 1 to 2.5 · <b>BAD</b> = 3 or more, or a genre problem plus anything else.
The critic's score /10 = 10 - 1.5 × the weight, kept inside its verdict (GOOD 8-10, WEAK 5-7, BAD 1-5).</p>
<p class="g-tip">The listening model rates sampled instruments as "not clean" whatever they sound like, and its "groove" can't hear timing (we played
the band out of time on purpose and the number went up) - so for new beats its clarity, drum-punch and groove numbers are shown but never counted.
Timing and wrong notes are checked on the notes themselves, before the beat is played. For remixes they still count (real AI smear can happen there).</p>
<h4>2. The team (seven judges, 1-10 each)</h4>
<p>Producer (arrangement, genre DNA) · Listener (does it hit, does it move) · Singer (room for a voice) · Rapper (pocket, flow tempo,
bars before the hook) · DJ (intro, outro, drops, tempo range) · Engineer (the master) · A&R (would it work out there).
The <b>Team verdict</b> averages them, weighted by how well each judge hears like you.</p>
<h4>3. Beat Lab's own opinion - the one grade</h4>
<p>½ × the critic's score + ½ × the team's average, then: sharp clicky hats -1.5, ticky hats -0.5, and -0.5 for each specialist finding
(a signature instrument missing in most sections, a section that drifts from the reference…). A BAD verdict caps it at 5.
Rounded to ½. It always names ONE weakest point (or says there is no important one).</p>
<h4>4. Your choices and your ears</h4>
<ul><li><b>Your Mixer settings are never counted against a beat.</b> Narrow width, dark tone, no hooks, no intro, your own tempo or
beat length, louder hats, other instruments… show as "your Mixer choice - not counted".</li>
<li><b>Sounds from outside the genre are your choice too.</b> The studio never picks them by itself, so they never cost points. The
review says where they take the beat instead - e.g. "your instruments (oud) move this beat away from trap: it now leans toward pop".</li>
<li><b>Your ratings decide who matters.</b> Every 1-10 you give re-weighs the team: after about 30 ratings, judges who disagree with
you count far less (Insights shows each judge's agreement).</li></ul>`],

["mixer", "The Mixer", `
<h4>Genre settings - your taste, for every new beat</h4>
<ul><li><b>All genres</b>, one genre, or one of its styles (second row). The narrower one wins: style over genre over "All genres".
House has a page of its own; Pop's settings don't reach it. A dot marks what you changed.</li>
<li><b>Instruments</b>: click to cycle Normal → More → Always → Never → Less; + Add opens the picker (families, feel, search) and brings in any sound; × removes it. Hover any
instrument to hear it (the small volume next to it starts at 55%).</li>
<li><b>Volumes</b>: each part louder or quieter, or muted.</li>
<li><b>Beat rules</b>: hooks (0-4), verse length, beat length (about - the beat lands near it; over 5:00 it plays without hooks), tempo range, key, intro / outro / bridge. Every "Default" shows its value.</li>
<li><b>Sound & feel</b>: scale, chords, melody density, swing, drum moments, punch, hi-hat rolls, beat skips, drop before the hook,
808 slides and drive, tone, space, width, vinyl, DJ touches. Hover the ? for what each does.</li>
<li><b>Producer character</b> (in Sound & feel): Minimal, Hard, Melodic or Old-school. It leans the studio's own choices one way, inside what the genre allows.
Off = the genre as it is. A greyed one doesn't suit this genre; the line under the buttons says why. What you set yourself always wins.</li>
<li><b>Drum variety</b> (in Sound & feel): each beat gets drums of its own, and no two hits are exactly alike.
Same = the kit exactly as it is; Wide = more. Each beat's report names its drum character.</li>
<li><b>Room for a voice</b>: how much of every phrase the melody leaves to a singer or rapper. Off = an instrumental.
<b>Timekeeper</b>: what keeps the time - hi-hat, shaker, brush, tambourine or fingers. Default = every beat picks its own.</li>
<li><b>Extras</b> (in Sound & feel): vocal chops, DJ scratches, cowbell ticks and groove percussion - Off, Less, Normal or More, per genre.
Vocal chops are Off unless you turn them on. ▶ plays an example. In <b>Edit a beat</b>, a finished beat's chops, scratches and cowbell
can be made quieter, louder or taken out.</li>
<li><b>Restore our defaults</b> brings back the studio's own taste (built in, it can't be lost).</li></ul>
<h4>Saved settings - keep and share them</h4>
<p><b>Save as…</b> stores your settings under a name in <code>My Beats › Mixer Settings</code>. <b>Load settings</b> switches to any of them
(or to Studio defaults); <b>Undo load</b> brings back what you had. <b>Share</b> opens the folder - send the file to a friend, who
uses <b>Import</b>. Imported files are checked; a bad one can't break anything.</p>
<h4>Edit a beat</h4>
<p>Pick a beat made with the Mixer: change volumes, mute parts, swap an instrument, the drum kit or the 808, or press New melody
on one part. <b>Notes</b> shows a part's notes: click to add one, drag to move it or change its length, and press Listen to hear it. A change in one hook goes into every hook. It's saved as a new beat (<code>…_mix.mp3</code>) - the original stays.</p>
<h4>My sounds</h4>
<p>The Sound editor, your imported instruments, and where each of them plays - see <b>Sounds & instruments</b>.</p>`],

["sounds", "Sounds & instruments", `
<h4>More than 80 instruments, all free to use</h4>
<p>Every sound is either made in code by the studio (nothing recorded from anyone) or a free CC0 / public-domain recording
(VCSL, VSCO 2 CE, Karoryfer - see CREDITS). These licences let you use the sounds in anything you make, also for money.</p>
<p>YouTube may still flag a beat by mistake (<b>Content ID</b>), because other producers use the same free recordings. You can answer such a claim:
the sounds are CC0.</p>
<h4>Picking and hearing them (Create + Mixer)</h4>
<ul><li><b>Families</b>: Keys, Bells & mallets, Strings, Guitars & plucks, Brass & winds, Synths, Choir, World, and Yours. <b>For trap</b>
(your genre) shows that genre's own sounds first.</li>
<li><b>Feel</b>: Dark, Bright, Warm, Soft, Hard, Airy - one click filters the list. Search finds any name.</li>
<li><b>Hover to hear</b>: inside a genre the sound plays a short phrase at that genre's tempo and in its scale.</li>
<li>A <b>dashed</b> sound is from outside the genre: still one click away, it's just marked as your choice. The studio never picks those
by itself, so every genre keeps its own identity.</li>
<li>A few sounds are never the studio's own pick in any genre - the metal-ringing bells (bell, tubular bells, hand chimes), the
harpsichord and tremolo strings - and the modelled nylon guitar is swapped for the recorded acoustic one. Name them or turn them up
in the Mixer and they play.</li></ul>
<h4>My sounds (Mixer)</h4>
<ul><li><b>Sound editor</b>: start from any sound, move Tone, Attack, Length, Octave, Width, Drive, Room, Vibrato and Level, press
Listen, then <b>Save as new sound</b>. Only the recipe is saved - small, and it travels in shared settings.</li>
<li><b>Import your own instrument or drum</b>: one recording of a note (played across the keyboard) or a folder of notes (best: one file per note,
named like <code>C4.wav</code>). Each file is checked - its note, silence, clipping, hiss, a click at the start, drums or noise - and you
get a short report. Your files stay on this PC in <code>samples\\_mine</code>; they're never uploaded.</li>
<li><b>Your own drum files</b>: choose the file, check which drum is lit (kick, snare, clap, hi-hat, open hat or rim) and press Import. One file =
one hit; up to 8 files of the same drum take turns. The silence before the hit is cut and it gets the level of the studio's own drums. A loop or
a song is refused. After that it works like any other drum of yours: sliders, <b>Use it</b>, and Edit a beat.</li>
<li><b>Your choice, your responsibility</b>: import only sounds you have the right to use. The Beat Lab doesn't check where a sound
comes from and takes no responsibility for it.</li>
<li><b>Drums</b>: in the Sound editor, Pick a sound → <b>Drums</b> → kick, snare, clap, hi-hat, open hat, rim or 808, then a kit. Drums
have their own sliders - Pitch, Pitch drop, Tone, Body, Presence, Snap, Attack, Length, Drive, Room, Low cut, High cut, Hit variation,
Level - and <b>Layer with</b> blends in the same drum from a second kit (Layer mix sets how much). Listen plays it in a little groove with
the rest of the kit. Your drum plays in place of the kit's own, exactly as you made it.</li>
<li><b>Play it in … Use it</b>: under each sound, choose the genre (or all genres), the part and how often - <b>Always</b> (the default for
your own sounds), More, Normal or Less - then press <b>Use it</b>. Until you do, the sound says "Not used anywhere yet". Where it plays shows
right under it; × takes it out again.</li>
<li><b>Hear it in a beat</b>: opens your newest beat in Edit a beat with the sound already in place - press Make the new version to hear it.
In Edit a beat you can also switch any of your drums in or out of one beat.</li>
<li>Your sounds are in <b>Create</b> too (Choose instruments → Yours), and you can type them by name: "a pop beat with meaow".
Every name is unique - if a name is taken (or is one of the studio's instruments) it gets a number.</li>
<li>The producer's review counts your sounds as your choice - it never marks a beat down for them, and tells you if they move it away from its genre.</li>
<li><b>Sharing</b>: imported sounds are shared by NAME only (a friend without the file gets the genre's own sound, and is told which
one was missing); editor sounds travel as their recipe and are rebuilt on your friend's PC. A short note shows before you share.</li>
<li>Remove moves imported files to <code>samples\\_mine\\_to_delete</code> - nothing is deleted.</li></ul>`],

["pages", "The other pages", `
<table class="g-t">
<tr><td><b>Library</b></td><td>All your beats: play, search ( / ) by name, genre, style or album ("g-funk", "gfunk" and "G Funk" all work), sort by Beat Lab's own opinion or your score, albums, open the report, change a beat (the wand), show it in its folder.
<b>Write lyrics</b> (the pen): a new version of a beat opens with the lyrics you already wrote, and <b>Copy all</b> takes everything with you.
<b>Record your voice</b> (the microphone): put headphones on, press Record and rap or sing over the beat. Then line it up with the timing slider and save the song. It all lands in <code>My Beats › My Voice</code>; the beat itself stays as it is.</td></tr>
<tr><td><b>Ratings</b></td><td>Rate beats 1-10. Your score is the truth - it calibrates the team.</td></tr>
<tr><td><b>Insights</b></td><td>Grades per genre, your ratings vs the team, how well each judge hears like you.</td></tr>
<tr><td><b>Health</b></td><td>The studio's own checks (tools, folders, samples, disk) and a self test. "Check the folder" moves unused files into _to_delete - nothing is deleted unless you type DELETE.</td></tr>
<tr><td><b>Settings</b></td><td>Language (app + Word reports), your nickname and album (MP3 tags), producer tag, beats folder, stems, performance, notifications, theme, connecting an AI app. When a new version is out, Create shows it: <b>Update now</b> tells you what's new and asks first. Your beats, sounds and settings stay as they are.</td></tr>
</table>`],

["files", "Your files", `
<ul><li><b>My Beats</b>: 320 kbps MP3s with your name, title, genre, BPM and key in the tags. Remixes are named <code>Song_Genre_Remix.mp3</code>.</li>
<li><b>Reports</b>: every beat has a full report (text + Word, in your language) - open it from the Library.</li>
<li><b>Export for your music program</b>: the export button on a beat (the arrow out of the box), or <b>Export</b> in the Mixer. For FL Studio, Ableton,
Logic and others: one WAV per instrument, the MIDI notes, the finished beat in WAV and the mix before mastering, in <code>My Beats › Pro Exports</code>.
Put everything at bar 1 and set the tempo from <code>Read me.txt</code>. Your beat stays as it is.
The MIDI has the slides as pitch bends (bend range 24), the percussion on its own notes and the scratches on their own track.</li>
<li><b>To sell or send</b> (same window): an MP3 with your own title and cover, a copy without the producer tag (MP3 and WAV) for whoever buys the beat, and a louder copy as an extra.
The normal beat (-14 LUFS) stays the better master: Spotify and YouTube turn loud songs down anyway.</li>
<li><b>Stems</b> (Settings, off by default): drums / bass / melody MP3s per beat in <code>My Beats › stems</code>.</li>
<li><b>Mixer Settings</b>: your saved settings, ready to share.</li>
<li><b>Uninstall</b> keeps your beats, your own sounds and your taste unless you tick them.</li></ul>`],

["tips", "Tips & tricks", `
<ul>
<li>After five clear ratings in a genre (8 to 10, or 1 to 4), new beats there lean a little toward what you liked. Between drafts that are equally good, the one
closer to your taste is played. Settings, <b>Your ratings</b>, switches it off or makes it forget.</li>
<li>Rate every beat - even a quick 4 or 8. The team gets noticeably closer to your taste after about 30 ratings.</li>
<li>Make 3 genres at once to find a direction fast, then make 3 beats of the winner.</li>
<li>Hover instruments before picking - you don't need to know their names.</li>
<li>Close but not quite? Change my last beat → Another take keeps the genre and settings with a fresh composition.
"Make it better" is a fresh take in best quality (the team plays three of its drafts and keeps the best one, so it takes longer).</li>
<li>For vocals, set the melody to Sparse in Sound & feel, and choose 2 hooks or longer verses in Beat rules.</li>
<li>Hats too clicky for you? Lower Hi-hats in Volumes, or turn Hi-hat rolls off.</li>
<li>Want the exact same feel every time? Save it in the Mixer, then switch between your saved settings per project.</li>
<li>Remixes sound best when the genre sits near the song's tempo - the Producer's heads-up tells you which genres fit.</li>
<li>Writing over a song you love? Beat like a song → Follow it closely: same chords and the same song layout, so your
verses and hooks land where you expect - with a brand-new melody.</li>
<li>The file name holds the hook times - start your chorus there.</li>
<li>Busy PC? Settings → Performance → Balanced: the studio uses what's left, your other apps stay smooth.</li>
<li>Shortcuts: Ctrl K commands, Space play (or press the button you're on), Tab from one to the next, ← → seek, / search, Ctrl 1-4 pages.</li>
</ul>`],

["agents", "Let an AI assistant use it", `
<p>You ask in the chat of an AI app on this PC, and the beat shows up in this window. This is optional: Beat Lab works fully without it.</p>
<ol><li>Open <b>Settings → Connect to an AI app</b>. It shows Claude and LM Studio if they are on this PC. Press <b>Connect</b>; it tells you first what changes, and <b>Disconnect</b> takes it back.</li>
<li>Close that AI app completely (also from the icons next to the clock) and open it again.</li>
<li>Ask it: <i>"Make me a dark trap beat in Beat Lab, then tell me what the team thinks."</i></li></ol>
<ul><li>It can make beats and remixes, read reports, change one part, several parts or single notes (always saved as a new beat), use your own sounds and export. It can't delete anything.</li>
<li>Its requests wait in the same queue as yours, and it doesn't stop your own jobs unless you tell it to.</li>
<li>Beat Lab stays on this PC. What the assistant reads (file names, reports) goes to the AI app you use, like anything else in that chat.</li>
<li>ChatGPT's website isn't in the list: a website can't reach a program on your PC directly.</li>
<li>Another app that supports <b>MCP</b> (Bionic, Cursor…)? <b>connect_agents.bat</b> in Beat Lab's <b>studio</b> folder shows what to enter there.</li></ul>`],

["help", "If something goes wrong", `
<ul>
<li><b>"Warming up"</b>: the engine is loading (first start builds the synth sounds, a minute or two). Anything you make starts by itself.</li>
<li><b>It's taking long</b>: the bar shows each step; Stop quits at the next step and deletes the unfinished beat.</li>
<li><b>The link isn't accepted</b>: copy it from YouTube's Share button. Private or age-restricted videos can't be downloaded.</li>
<li><b>No sound when hovering</b>: raise the small preview volume next to the instruments.</li>
<li><b>Discord friends can't hear it</b>: when you share only Beat Lab's window, Discord leaves its sound out, because Windows plays it in a separate program. Share your <b>whole screen</b> with sound turned on instead.</li>
<li><b>Something's broken</b>: Health → Run health check. Still stuck? Open Setup → Repair: it re-checks every step and downloads only what's missing.</li>
</ul>`],
],

ar: [
["start", "ابدأ من هنا", `
<p>MooNxShaDoOW's Beat Lab يكتب الألحان ويعزفها بالآلات على جهازك - الصوت معزوف، مو مولّد. الألحان الجديدة ما تحتاج إنترنت بعد التثبيت؛
بس روابط الأغاني والريمكس والبحث عن أغنية يحتاجونه. ثلاث ضغطات وعندك لحن:</p>
<ol><li><b>سوّي</b> - اختر وش تبي تسوي (لحن جديد، ريمكس…)، بعدين النوع وأي شي ثاني تبيه.</li>
<li><b>سوّها</b> - أو <b>فاجئني</b> إذا ما تدري وش تختار: ياخذ نوع ما كان في ألحانك الأخيرة. اللحن ينكتب وينعزف وينضبط ويتقيّم (كم دقيقة، وأطول بدون كرت NVIDIA). الاستوديو مشغول؟ ينتظر بالطابور.</li>
<li><b>اسمعه وقيّمه</b> - من المكتبة أو {{Ratings}}، عطه من 1 إلى 10. تقييماتك تعلّم الفريق ذوقك.</li></ol>
<p class="g-tip">ما فيه كتابة: الشي الوحيد اللي تلصقه هو رابط أغنية (فيه زر لصق). يوتيوب أفضل شي؛ ولو يوتيوب قافل التحميل كم ساعة،
الصق رابط نفس الأغنية من سبوتيفاي أو Apple Music أو Deezer أو SoundCloud. واللحن اللي لازم يتبع أغنية ما ينبدل أبد بلحن عام من النوع -
لو ما قدرنا نجيب الأغنية، ما يتسوّى شي ونقولك السبب.</p>`],

["make", "وش يقدر يسوي", `
<table class="g-t">
<tr><td><b>{{New beat}}</b></td><td>لين 3 أنواع مرة وحدة (لحن لكل نوع)، أو لين 3 ألحان من نوع واحد. تقدر تضيف مود، لين 3 آلات، سرعة ومقام،
طول اللحن (من 2:00 إلى 10:00) وكم كورس (اللحن الأطول من 5:00 بدون كورس)، "{{Hook early}}"، "{{Best quality}}". 12 نوع: drill، trap، phonk، rage، plugg، g-funk، boom bap، lo-fi، hip hop، r&b، pop، house. تحت النوع سطر يقول كيف صوته. اختر نوع واحد وتطلع ستايلاته تحته: Jersey club, Detroit, Milwaukee, crunk (trap) - UK, New York, Chicago, Jersey, jerk drill (drill) - drift, Brazilian, Memphis (phonk) - pluggnB, dark plugg, jerk (plugg) - 90s g-funk (g-funk) - jazz rap (boom bap) - jazzhop (lo-fi) - modern West Coast, New Orleans bounce (hip hop) - neo soul, trap soul, new jack swing (r&b) - synth-pop, dance pop (pop) - deep, tech, afro house (house). في المكتبة تلقى ألحان house تحت pop.</td></tr>
<tr><td><b>{{Beat like a song}}</b></td><td>الصق رابط الأغنية (يوتيوب، سبوتيفاي، Apple Music، Deezer أو SoundCloud) أو اضغط <b>{{Use a song file}}</b> واختر أغنية من جهازك: لحن جديد بسرعة الأغنية ومقامها وإحساسها. شغّل <b>{{Follow it closely}}</b> وبيعزف كمان كوردات الأغنية ويمشي على ترتيبها (وين تجي المقاطع والكورس). الميلودي حقها ما ينسخ أبداً. إعدادات المكسر حقك ما تدخل - الأغنية هي اللي تقرر. وإذا الرابط ما اشتغل، ما يتسوى شي والبرنامج يطلب الأغنية بطريقة ثانية.</td></tr>
<tr><td><b>{{Remix a song}}</b> <em class="b-exp">تجريبي</em></td><td>صوت المغني يبقى؛ والاستوديو يعزف نوع جديد على سرعة الأغنية وكوردها وتركيبتها. لين 3 أنواع مرة وحدة.</td></tr>
<tr><td><b>{{Swap instruments}}</b> <em class="b-exp">تجريبي</em></td><td>درامز الأغنية وصوتها يبقون؛ والآلات اللي تختارها تعيد عزف الكورد والميلودي.</td></tr>
<tr><td><b>{{Change my last beat}}</b></td><td>{{Another take}}، {{Make it better}}، أو أغمق / أفتح / باس أكثر / باس أقل / كورس أقوى / فيرس أفضى /
درامز أقوى / أعرض / أعلى / أوطى - اختر أكثر من وحدة، ولكل وحدة <b>كم</b> (شوي، عادي، كثير).
إذا عندك أكثر من لحن تختار أي واحد؛ والعصا على أي لحن في المكتبة ← <b>{{More control}}</b> تفتح نفس اللوحة لذاك اللحن.
<b>{{Open in the Mixer}}</b> على بعد ضغطة للأصوات والآلات وميلودي جديد. الأصلي يبقى دايماً.
<b>{{Part by part}}</b> يغيّر أكثر من شي مرة وحدة: خلّ الدرامز، خذ ميلودي جديد، غيّر صوت الباس (مرّر الماوس على الصوت وتسمعه) وزد تعديل سريع - كلها في نسخة جديدة وحدة، واللي تخليه ينعزف زي ما كان بالضبط.
والتعديل يبقى مع اللحن: افتحه في المكسر أو صدّره ويطلع أغمق زي ما خليته، وكل كورس فيه بنفس القوة اللي اخترتها.</td></tr>
<tr><td><b>{{Check a song}}</b></td><td>الفريق يقيّم آخر لحن لك، أو يبحث عن أغنية من يوتيوب (نوعها، سرعتها، مقامها، تركيبتها).</td></tr>
</table>`],

["words", "وش معنى الكلمات", `
<table class="g-t">
<tr><td><b>Hook</b> (الكورس)</td><td>الجزء اللي الكل يحفظه ويردده. يرجع مرتين أو ثلاث في أغلب الألحان.</td></tr>
<tr><td><b>Verse</b> (الفيرس)</td><td>الجزء الأطول بين الكورسات، وفيه مساحة للراب أو الغناء.</td></tr>
<tr><td><b>808</b></td><td>الباس العميق الطويل في التراب والدريل، اسمه من آلة درامز قديمة. تحس فيه أكثر مما تسمعه - سماعة الجوال الصغيرة بالكاد تطلّعه.</td></tr>
<tr><td><b>BPM</b></td><td>عدد الضربات في الدقيقة: يعني سرعة اللحن. 75 بطيء، و140 سريع.</td></tr>
<tr><td><b>Key</b> (المقام)</td><td>النغمة الأساسية للميلودي وجوّها، مثل Am. حرف m الصغير يعني ماينور وغالباً يكون أغمق؛ وبدونه يعني ميجور. المغني يستفيد منه عشان يلقى لحن يناسب صوته.</td></tr>
<tr><td><b>Stems</b></td><td>اللحن بملفات منفصلة - درامز، باس، ميلودي - عشان تمكسها بنفسك أو يمكسها مهندس صوت.</td></tr>
<tr><td><b>Master</b></td><td>الملف النهائي: آخر خطوة توزن الصوت وتوصله لمستوى العلو اللي يشغّل فيه سبوتيفاي ويوتيوب.</td></tr>
</table>`],

["how", "كيف ينصنع اللحن", `
<ol><li><b>الخطة.</b> الـDNA حق النوع (مدى السرعة، نمط الدرامز، أسلوب الـ808، الكورد، الآلات) مع إعدادات المكسر حقك واللي اخترته.
الاستوديو يتذكر ألحانك الأخيرة، فاللحن الجاي ياخذ شكل وكيت وتسلسل مختلف.</li>
<li><b>الملحّن يكتب</b> الكورد (من كتاب النوع نفسه، وبعيد عن آخر ألحانك)، وميلودي مكتوبة على نفس الكورد، والكاونتر ميلودي، والباس / 808، والدرامز - كل 4 بارات يتغير شي.</li>
<li><b>آلات حقيقية تعزفه</b>: مكتبات سامبل مجانية CC0 (Versilian و Karoryfer) وسنثات الاستوديو نفسه.
<b>العازف</b> في الفريق يعزف كل جزء مثل ما يعزفه الموسيقيين بهالآلة في هالنوع: الوتريات والنفخ متصلة (والنفخ يتنفس)، كوردات الجيتار
بالريشة ونغماته على الدساتين مع الهامر-أون، الكيبورد متدحرج ولمسته خفيفة، وصفّارة الـg-funk تنزلق؛ الدريل والتراب والبوب على الشبكة،
والبوم باب واللوفاي والآر أند بي والـg-funk متأخرة شوي ورا الإيقاع؛ ولكل نوع لونه على آلاته. البيانو يغيّر الدواسة مع تغيّر الهارموني (مع صوت رفع المفتاح الحقيقي)، والوتريات والنفخ والأصوات تنحرف كم سنت مثل العازفين
الحقيقيين، والنغمة الخفيفة أغمق من القوية، والأصوات المسجّلة قبل المصنوعة بالكود. <b>{{Human feel}}</b> في المكسر ({{Sound & feel}}) يخليه
أضبط أو أرخى. سطره في التقرير يقول كيف عزف اللحن.
(معرفته من أدلة المنتجين والعازفين أنفسهم - مصادرها محفوظة معها في <code>session_player.py</code>.)
و<b>المنتج</b> يشتغل معه: كل جزء ميلودي ينحط حسب علوّه الحقيقي، وقطع الترددات المنخفضة يخلي القاع للـ808 والبيس،
والأجزاء الثانية توسّع مكان للميلودي الرئيسي. و<b>المود</b> اللي تختاره يغيّر الموسيقى نفسها: المقام والكوردات والسرعة واللحن والآلات، ودايم داخل النوع.
والآلات اللي يبنيها الاستوديو بنفسه (رودس، ورليتزر، الأورغ، صندوق الموسيقى، السيليستا، بيانو الألعاب، الكورال، الأكورديون، الهارمونيكا، الستيل بان والهاند بان) مبنية على طريقة صوت الآلة الحقيقية - الرودس ما يخشن إلا إذا انضرب بقوة.
الفريق يكتب 16 مسودة على الورق ويعزف بس اللي يتفق عليها («{{Best quality}}» تعزف ثلاث وتاخذ أحلى وحدة). وإذا طلبت أكثر من نوع، اللحن الجاي ينعزف وهذا للحين يتماستر؛ وقبل كل لحن الاستوديو يشيك كم جهازك مشغول وكم حرارة كرت الشاشة، ويهدّي إذا احتاج (الإعدادات - {{Performance}} - {{~Light (older or busy PC)}} ما يسوي شيئين مع بعض أبداً).</li>
<li><b>درامز خاصة فيه</b>: الهاي هات والشيكر والأوبن هات والرِم والكك والسنير والكلاب تنصنع لهذا اللحن بس - من ضربات حقيقية أو من الصفر -
والاستوديو يختار الأصوات الأبعد عن آخر 40 لحن سويته. والهاي هات تدخل بمكان مختلف كل مرة. (التقرير يقول إيش يضبط الوقت.)</li>
<li><b>المكس والماستر</b>: كل آلة تنضبط وتتعدل لحالها (ما يلمس المكس كامل)، على مستوى تسجيلات النوع الحقيقية،
كل لحن على توازن أغنية حقيقية وحدة عشان الألحان تختلف عن بعض، وبعدين ماستر على نفس مستوى سبوتيفاي ويوتيوب (-14 LUFS، والقمم تحت -2 dB).</li>
<li><b>الفريق يسمع</b> ويكتب التقرير اللي تشوفه (تحت).</li></ol>
<p><b>شكل اللحن:</b> حوالي 3:30، أو قريب من الطول اللي تختاره في المكسر (لين 10:00؛ وفوق 5:00 بدون كورس)، إنترو وفيرسات و<b>كورسين أو ثلاثة</b> (نص الألحان كذا ونصها كذا). الكورس الأول بين 0:30 و 1:00.
اللحن اللي فيه كورسين يخلّي فيرس ثالث طويل ومفتوح للمغني أو الرابر، وطبقاته تتبدل عشان ما يكون ثابت. فيه صوت خاص بالكورس بس، والفيرس يمتلي شوي شوي، وكل كورس له دخلة مختلفة، وآخر كورد يرن للنهاية.
اسم الملف يقولك وين تبدأ تغني: <code>Trap_140BPM_Am_Hook1@45s_Hook2@115s.mp3</code>.</p>`],

["remix", "الريمكس (تجريبي)", `
<p class="g-tip">بصراحة: الريمكس تجريبي. الصوت اللي ينفصل من أغنية جاهزة عمره ما يكون نظيف مثل أكابيلا الاستوديو، والكوردات
الجديدة مو دايم تركب صح تحت المغني - فالنتيجة تختلف من أغنية لأغنية. الألحان الجديدة هي أساس Beat Lab. وإذا تبي تطوّر
الريمكس، الكود مفتوح (MIT) - شوف README.</p>
<ul><li>الأغنية تنفصل لصوت ودرامز وباس وموسيقى؛ والصوت ينظّف عشان ما يتسرب منه شي من الموسيقى القديمة.</li>
<li>اللحن الجديد ينبني على بيتات الأغنية نفسها: سرعتها تنقاس بدقة 0.005 BPM والشبكة تثبت على الكك والسنير،
عشان الراب يبقى على الإيقاع.</li>
<li>إذا سرعة الأغنية بعيدة عن النوع (أغنية 91 BPM كـ trap)، تتسرّع أو تتبطّأ شوي (بدون ما تتغير الطبقة) إذا ينفع،
والبرودوسر يقولك أي الأنواع تناسب الأغنية أكثر.</li>
<li>كورس الأغنية الأصلي ينعرف (من كلماتها أو من وين يتكرر) وياخذ معاملة الكورس.</li></ul>
<p class="g-tip">أفضل نتيجة: أغاني إيقاعها واضح، ونوع قريب من سرعة الأغنية. تبي الإيقاع الأصلي؟ استخدم {{Swap instruments}}.</p>
<p>صوت المغني والأغنية يبقون لأصحابهم: استأذنهم قبل ما تنشر أو تبيع ريمكس أو تبديل آلات.</p>`],

["reviews", "كيف ينحسب التقييم", `
<p>كل لحن ياخذ <b>حكم</b>، و<b>فريق</b> من سبعة، ودرجة وحدة: <b>رأي Beat Lab نفسه</b>. هذا رأي برنامج، ودايم معه أضعف نقطة في اللحن؛ تقييمك أنت منفصل عنه، وأذنك هي اللي تقرر. اقرأه أول - هو الأقرب لتقييمات صاحب البرنامج (r = 0.82).</p>
<h4>1. حكم الناقد (جيد / متوسط / ضعيف)</h4>
<p>يقيس اللحن - الارتفاع، القمم، الطقطقات، الفيز، عرض الستيريو، الباس والأعالي مقارنة بتسجيلات النوع الحقيقية،
قد إيش الكورس يرتفع، وثبات الإيقاع - ويسمع بنموذج استماع ذكي: هل يبين مثل النوع اللي طلبته
(مقارنة بأغاني المرجع حق النوع وأمثلتك أنت)؟ كل مشكلة لها وزن:</p>
<table class="g-t"><tr><td>2</td><td>نوع غلط ("NOT TRAP YET")، باس معكّر أو خفيف</td></tr>
<tr><td>1</td><td>طقطقات أو أعطال، هاي هات حادة، فيز، الارتفاع، كورس ما يرتفع، يشبه اللي رفضته</td></tr>
<tr><td>½</td><td>ملاحظات صغيرة: ضيق، صوت هادي أو مكتوم، المكس يختلف عن المراجع</td></tr></table>
<p><b>جيد</b> = أقل من 1 · <b>متوسط</b> = من 1 إلى 2.5 · <b>ضعيف</b> = 3 أو أكثر، أو مشكلة نوع مع أي شي ثاني.
درجة الناقد من 10 = 10 - 1.5 × الوزن، وتبقى داخل حكمها (جيد 8-10، متوسط 5-7، ضعيف 1-5).</p>
<p class="g-tip">نموذج الاستماع يعطي الآلات المسجلة "مو نظيفة" مهما كان صوتها، ورقم "القروف" حقه ما يسمع التوقيت (خربنا التوقيت بالعمد والرقم زاد!)
فللألحان الجديدة أرقام الوضوح وقوة الدرامز والقروف تنعرض بس ما تنحسب. التوقيت والنغمات الغلط تنفحص على النوتات نفسها قبل ما ينعزف اللحن. في الريمكس تنحسب (لأن ممكن يصير تلطيخ حقيقي هناك).</p>
<h4>2. الفريق (سبعة حكام، كل واحد من 10)</h4>
<p>البرودوسر (الترتيب، DNA النوع) · المستمع (هل يضرب، هل يتحرك) · المغني (مكان للصوت) · الرابر (الإيقاع، سرعة الفلو،
البارات قبل الكورس) · الدي جي (الإنترو، الأوترو، الدروبات، مدى السرعة) · المهندس (الماستر) · A&R (هل ينجح برا).
<b>حكم الفريق</b> متوسطهم، وكل واحد وزنه حسب قد إيش يسمع مثلك.</p>
<h4>3. رأي Beat Lab نفسه - الدرجة الوحيدة</h4>
<p>½ × درجة الناقد + ½ × متوسط الفريق، وبعدين: هاي هات حادة -1.5، هاي هات مزعجة شوي -0.5، و-0.5 لكل ملاحظة من المتخصصين
(آلة أساسية غايبة في أغلب الأقسام، قسم يبعد عن المرجع…). حكم ضعيف يوقفه عند 5. يتقرّب لأقرب ½. ودايم يذكر أضعف نقطة وحدة (أو يقول ما فيه نقطة مهمة).</p>
<h4>4. اختياراتك وأذنك</h4>
<ul><li><b>إعدادات المكسر حقتك ما تنحسب ضد اللحن أبداً.</b> عرض ضيق، صوت غامق، بدون كورس، بدون إنترو، سرعتك أو طول اللحن حقك،
هاي هات أعلى، آلات ثانية… تطلع "اختيارك في المكسر - ما ينحسب".</li>
<li><b>الأصوات اللي من برا النوع اختيارك بعد.</b> الاستوديو ما يختارها من نفسه أبد، فما تنقّص من الدرجة. بدالها المراجعة تقولك وين
ودّت اللحن - مثلاً: "آلاتك (oud) بعّدت اللحن عن trap: صار أقرب لـ pop".</li>
<li><b>تقييماتك تحدد مين يهم.</b> كل تقييم من 1 إلى 10 يعيد وزن الفريق: بعد تقريباً 30 تقييم، الحكام اللي يختلفون معك
وزنهم يقل كثير (الإحصائيات تبين قد إيش كل حكم يتفق معك).</li></ul>`],

["mixer", "المكسر", `
<h4>إعدادات الأنواع - ذوقك لكل لحن جديد</h4>
<ul><li><b>{{All genres}}</b>، أو نوع واحد، أو ستايل من ستايلاته (الصف الثاني). الأخص يغلب: الستايل يغلب النوع، والنوع يغلب "{{All genres}}".
الهاوس له صفحة خاصة، وإعدادات الـpop ما توصله. النقطة تعلّم على اللي غيرته.</li>
<li><b>{{Instruments}}</b>: اضغط عشان تتنقل {{Normal}} ← {{More}} ← {{Always}} ← {{Never}} ← {{Less}}؛ + {{Add}} يفتح الاختيار (فئات، إحساس، بحث) ويجيب أي صوت؛ × يشيله. مرّر الماوس على أي آلة
عشان تسمعها (الصوت الصغير جنبها يبدأ على 55%).</li>
<li><b>{{Volumes}}</b>: كل جزء أعلى أو أوطى، أو مكتوم.</li>
<li><b>{{Beat rules}}</b>: الكورسات (0-4)، طول الفيرس، طول اللحن (تقريبي، وفوق 5:00 يكون بدون كورس)، مدى السرعة، المقام، إنترو / أوترو / بريدج. كل "{{Default}}" يبين قيمته.</li>
<li><b>{{Sound & feel}}</b>: السلم، الكورد، كثافة الميلودي، السوينق، حركات الدرامز، القوة، رولات الهاي هات، قطعات البيت،
الدروب قبل الكورس، سلايدات الـ808 وتشويشه، اللون، المساحة، العرض، الفينيل، لمسات الدي جي. مرّر على ؟ عشان تعرف وش يسوي كل واحد.</li>
<li><b>{{Producer character}}</b> (في {{Sound & feel}}): {{Minimal}}، {{Hard}}، {{Melodic}} أو {{Old-school}}. تميّل اختيارات الاستوديو لجهة وحدة، داخل حدود النوع.
{{Off}} = النوع زي ما هو. الزر الرمادي ما يناسب هذا النوع، والسطر تحت الأزرار يقول ليش. واللي تختاره بنفسك دايماً يغلب.</li>
<li><b>{{Drum variety}}</b> (في {{Sound & feel}}): كل لحن له درامز خاصة فيه، وما فيه ضربتين متطابقتين.
«{{Same}}» = الطقم زي ما هو؛ «{{Wide}}» = أكثر. وتقرير كل لحن يذكر شخصية الدرامز حقته.</li>
<li><b>{{Room for a voice}}</b>: قد إيش يترك اللحن فاضي في كل جملة للمغني أو الرابر. {{Off}} = موسيقى بدون غناء.
<b>{{Timekeeper}}</b>: إيش يضبط الوقت - هاي هات، شيكر، فرشة، دف أو أصابع. {{Default}} = كل لحن يختار حقه.</li>
<li><b>{{Extras}}</b> (في {{Sound & feel}}): تقطيعات الصوت، سكراتش الدي جي، نقرات الكاوبل، وإيقاع الجروف - {{Off}}، {{Less}}، {{Normal}} أو {{More}}، لكل نوع.
تقطيعات الصوت مطفأة إلا إذا شغّلتها. ▶ يشغّل مثال. وفي <b>{{Edit a beat}}</b> تقدر تخلي التقطيعات والسكراتش والكاوبل في لحن جاهز أهدى أو أعلى أو تشيلها.</li>
<li><b>{{~Restore our defaults (all genres)}}</b> يرجّع ذوق الاستوديو الأصلي (موجود داخل البرنامج، ما يضيع).</li></ul>
<h4>الإعدادات المحفوظة - احفظها وشاركها</h4>
<p><b>{{Save as…}}</b> يحفظ إعداداتك باسم في <code>My Beats › Mixer Settings</code>. <b>{{Load settings}}</b> يحوّلك لأي وحدة منها
(أو {{Studio defaults}})؛ <b>{{Undo load}}</b> يرجّع اللي كان عندك. <b>{{Share}}</b> يفتح المجلد - أرسل الملف لخويك ويستخدم
<b>{{Import}}</b>. الملفات المستوردة تنفحص؛ الملف الخربان ما يخرّب شي.</p>
<h4>{{Edit a beat}}</h4>
<p>اختر لحن انسوى بالمكسر: غيّر الأصوات، اكتم أجزاء، بدّل آلة أو كيت الدرامز أو الـ808، أو اضغط {{New melody}} لجزء واحد.
<b>{{Notes}}</b> توريك نوتات الجزء: اضغط عشان تضيف، اسحب عشان تحرّك أو تغيّر الطول، واضغط {{Listen}} عشان تسمعه. أي تعديل بكورس ينزل على كل الكورسات.
ينحفظ كلحن جديد (<code>…_mix.mp3</code>) - والأصلي يبقى.</p>
<h4>أصواتي</h4>
<p>محرر الصوت، الآلات اللي استوردتها، ووين ينعزف كل واحد منها - شوف <b>الأصوات والآلات</b>.</p>`],

["sounds", "الأصوات والآلات", `
<h4>أكثر من 80 آلة، كلها مجانية الاستخدام</h4>
<p>كل صوت يا إنه مسوّى بالكود من الاستوديو نفسه (ما فيه تسجيل لأحد) يا إنه تسجيل مجاني CC0 / ملكية عامة
(VCSL، VSCO 2 CE، Karoryfer - شوف CREDITS). هالرخص تخليك تستخدم الأصوات في أي شي تسويه، حتى للبيع.</p>
<p>يوتيوب ممكن يعلّم على لحن بالغلط (<b>Content ID</b>)، لأن منتجين غيرك يستخدمون نفس التسجيلات المجانية. تقدر ترد على المطالبة: الأصوات CC0.</p>
<h4>اختيارها وسماعها (سوّي + المكسر)</h4>
<ul><li><b>الفئات</b>: كيبورد، أجراس ومطارق، وتريات، جيتارات ونقر، نحاسيات ونفخ، سنثات، كورال، آلات من العالم، وحقّتك. <b>{{For {0}|trap}}</b>
(نوعك) يطلع أصوات النوع نفسه أول.</li>
<li><b>الإحساس</b>: غامق، فاتح، دافي، ناعم، قوي، هوائي - ضغطة وحدة تفلتر القائمة. والبحث يلقى أي اسم.</li>
<li><b>مرّر عشان تسمع</b>: داخل نوع معيّن الصوت يعزف جملة قصيرة على سرعة النوع وسلّمه.</li>
<li>الصوت اللي إطاره <b>متقطع</b> من برا النوع: لسا بضغطة وحدة، بس معلّم إنه اختيارك. الاستوديو ما يختاره من نفسه، عشان كل نوع
يحافظ على هويته.</li>
<li>فيه أصوات الاستوديو ما يختارها من نفسه في أي نوع - الأجراس اللي ترن مثل المعدن (الجرس، الأجراس الأنبوبية، أجراس اليد)،
والهاربسيكورد، والوتريات المرتعشة - والجيتار النايلون المصنوع بالكود ينبدل بالجيتار الأكوستك المسجّل. سمّها أو ارفعها في المكسر وتعزف.</li></ul>
<h4>أصواتي (المكسر)</h4>
<ul><li><b>محرر الصوت</b>: ابدأ من أي صوت، حرّك {{Tone}}، {{Attack}}، {{Length}}، {{Octave}}، {{Width}}، {{Drive}}، {{Room}}، {{Vibrato}} و{{Level}}، اضغط
{{Listen}}، وبعدين <b>{{Save as new sound}}</b>. ينحفظ بس الوصفة - صغيرة، وتنتقل مع الإعدادات اللي تشاركها.</li>
<li><b>{{Import your own instrument or drum}}</b>: تسجيل نوتة وحدة (تنعزف على كل المفاتيح) أو مجلد نوتات (الأفضل: ملف لكل نوتة باسم مثل
<code>C4.wav</code>). كل ملف ينفحص - النوتة، الصمت، التقطيع، الوشّة، الطقّة بالبداية، الطبول أو التشويش - ويجيك تقرير قصير.
ملفاتك تبقى على جهازك في <code>samples\\_mine</code>؛ ما تنرفع أبد.</li>
<li><b>ملفات الدرامز حقتك</b>: اختر الملف، تأكد أي درام مضوّي (كيك، سنير، كلاب، هاي هات، هاي هات مفتوح أو ريم) واضغط {{Import}}. كل ملف = ضربة
وحدة، ولين 8 ملفات لنفس الدرام يتبدلون بالدور. الصمت اللي قبل الضربة ينقص، ومستواها يصير مثل درامز الاستوديو. اللوب أو الأغنية ما تنقبل.
وبعدها تشتغل مثل أي درام ثاني من أصواتك: السلايدرات، و<b>{{Use it}}</b>، و{{Edit a beat}}.</li>
<li><b>اختيارك ومسؤوليتك</b>: استورد بس الأصوات اللي يحق لك تستخدمها. Beat Lab ما يتحقق من مصدر أي صوت وما يتحمّل أي مسؤولية عنه.</li>
<li><b>الدرامز</b>: في محرر الصوت اختر صوت ← <b>درامز</b> ← كيك، سنير، كلاب، هاي هات، هاي هات مفتوح، ريم أو 808، وبعدين الطقم. للدرامز
سلايدرات خاصة - {{Pitch}}، {{Pitch drop}}، {{Tone}}، {{Body}}، {{Presence}}، {{Snap}}، {{Attack}}، {{Length}}، {{Drive}}، {{Room}}، {{Low cut}}، {{High cut}}، {{Hit variation}}،
{{Level}} - و<b>{{Layer with}}</b> يمزج نفس الدرم من طقم ثاني ({{Layer mix}} يحدد كمّيته). وزر {{Listen}} يشغّله في إيقاع قصير مع باقي الطقم.
الدرام حقك ينعزف بدال حق الطقم، بالضبط مثل ما سويته.</li>
<li><b>{{Play it in}} … {{Use it}}</b>: تحت كل صوت اختر النوع (أو كل الأنواع)، الجزء، وكم مرة - <b>{{Always}}</b> (الأساسي لأصواتك)، {{More}}، {{Normal}} أو {{Less}} -
وبعدين اضغط <b>{{Use it}}</b>. لين تضغطه يكتب تحت الصوت "للحين ما هو مستخدم بأي مكان". وين ينعزف يطلع تحته مباشرة، و× يشيله.</li>
<li><b>{{Hear it in a beat}}</b>: يفتح أحدث لحن لك في «عدّل لحن» والصوت حاطه مكانه - اضغط {{Make the new version}} عشان تسمعه.
وفي «عدّل لحن» تقدر بعد تدخّل أو تطلّع أي درام من أصواتك في لحن واحد.</li>
<li>أصواتك موجودة في <b>سوّي</b> بعد ({{Choose instruments}} ← {{Yours}})، وتقدر تكتبها باسمها: "a pop beat with meaow".
كل اسم ما يتكرر - إذا الاسم مأخوذ (أو اسم آلة من آلات الاستوديو) ينضاف له رقم.</li>
<li>مراجعة المنتج تحسب أصواتك اختيارك - ما تنزّل اللحن بسببها أبداً، وتقولك إذا بعّدته عن نوعه.</li>
<li><b>المشاركة</b>: الأصوات المستوردة تنشارك بالاسم بس (صاحبك إذا ما عنده الملف يجيه صوت النوع الأصلي، وينقال له أي صوت ناقص)؛
أصوات المحرر تنتقل كوصفة وتنبني على جهاز صاحبك. تطلع لك ملاحظة قصيرة قبل لا تشارك.</li>
<li>الحذف ينقل الملفات المستوردة لـ <code>samples\\_mine\\_to_delete</code> - ما ينحذف شي.</li></ul>`],

["pages", "باقي الصفحات", `
<table class="g-t">
<tr><td><b>المكتبة</b></td><td>كل ألحانك: شغّل، ابحث ( / ) بالاسم أو النوع أو الستايل أو الألبوم ("g-funk" و"gfunk" و"G Funk" كلها تمشي)، رتّب حسب رأي Beat Lab نفسه أو تقييمك، ألبومات، افتح التقرير، عدّل لحن (العصا)، وريه في مجلده.
<b>{{Write lyrics}}</b> (القلم): النسخة الجديدة من اللحن تفتح بالكلمات اللي كتبتها قبل، و<b>{{Copy all}}</b> ياخذها كلها معك.
<b>{{Record your voice}}</b> (المايك): البس سماعات، اضغط {{Record}} وغنّ أو راب فوق اللحن. بعدها اضبط التوقيت واحفظ الأغنية. كله ينحفظ في <code>My Beats › My Voice</code>، واللحن نفسه يبقى مثل ما هو.</td></tr>
<tr><td><b>{{Ratings}}</b></td><td>قيّم الألحان من 1 إلى 10. تقييمك هو الحقيقة - يضبط الفريق.</td></tr>
<tr><td><b>{{Insights}}</b></td><td>الدرجات لكل نوع، تقييماتك مقابل الفريق، قد إيش كل حكم يسمع مثلك.</td></tr>
<tr><td><b>الصحة</b></td><td>فحوصات الاستوديو (الأدوات، المجلدات، السامبلز، المساحة) واختبار ذاتي. "{{Check the folder}}" ينقل الملفات اللي ما تنستخدم لـ _to_delete - ما ينحذف شي إلا إذا كتبت DELETE.</td></tr>
<tr><td><b>الإعدادات</b></td><td>اللغة (البرنامج + تقارير وورد)، اسمك والألبوم (تاقات MP3)، تاق البرودوسر، مجلد الألحان، الستيمز، الأداء، التنبيهات، الثيم، وربط تطبيق ذكاء اصطناعي. إذا نزلت نسخة جديدة تطلع لك بصفحة «سوّي»: <b>{{Update now}}</b> يقول لك وش الجديد ويسألك أول. ألحانك وأصواتك وإعداداتك تبقى مثل ما هي.</td></tr>
</table>`],

["files", "ملفاتك", `
<ul><li><b>My Beats</b>: ملفات MP3 بجودة 320 kbps وفيها اسمك والعنوان والنوع والسرعة والمقام. الريمكسات اسمها <code>Song_Genre_Remix.mp3</code>.</li>
<li><b>التقارير</b>: كل لحن له تقرير كامل (نص + وورد، بلغتك) - افتحه من المكتبة.</li>
<li><b>{{Export for your music program}}</b>: زر التصدير على اللحن (السهم الطالع من الصندوق)، أو <b>{{Export}}</b> في المكسر. لـ FL Studio و Ableton و Logic وغيرها:
ملف WAV لكل آلة، ونوتات MIDI، واللحن الجاهز WAV، والمكس قبل الماسترينق، كلها في <code>My Beats › Pro Exports</code>.
حط كل شي على أول بار واضبط السرعة من <code>Read me.txt</code>. لحنك يبقى زي ما هو.
ملفات MIDI فيها السلايدات كـ pitch bend (المدى 24)، وكل إيقاع على نوتته الصحيحة، والسكراتش على تراك لحاله.</li>
<li><b>{{To sell or send}}</b> (نفس النافذة): MP3 بعنوانك وغلافك، ونسخة بدون تاق البرودوسر (MP3 و WAV) للي يشتري اللحن، ونسخة أعلى صوتاً كإضافة.
اللحن العادي (-14 LUFS) يبقى الماستر الأفضل: سبوتيفاي ويوتيوب ينزّلون صوت الأغاني العالية على أي حال.</li>
<li><b>الستيمز</b> (من الإعدادات، مقفلة افتراضياً): درامز / باس / ميلودي MP3 لكل لحن في <code>My Beats › stems</code>.</li>
<li><b>Mixer Settings</b>: إعداداتك المحفوظة، جاهزة للمشاركة.</li>
<li><b>إلغاء التثبيت</b> يخلي ألحانك وأصواتك الخاصة وذوقك إلا إذا اخترت تحذفها.</li></ul>`],

["tips", "نصايح وحركات", `
<ul>
<li>بعد خمس تقييمات واضحة في نوع (8 إلى 10، أو 1 إلى 4)، الألحان الجديدة فيه تميل شوي للي عجبك. إذا كانت مسودتين بنفس الجودة، يختار
الأقرب لذوقك. تطفيه أو تخليه ينسى من الإعدادات، <b>تقييماتك</b>.</li>
<li>قيّم كل لحن - حتى لو 4 أو 8 بسرعة. الفريق يقرب من ذوقك بشكل واضح بعد تقريباً 30 تقييم.</li>
<li>سو 3 أنواع مرة وحدة عشان تلقى الاتجاه بسرعة، بعدين سو 3 ألحان من النوع اللي فاز.</li>
<li>مرّر على الآلات قبل ما تختار - ما تحتاج تعرف أسماءها.</li>
<li>قريب بس مو تمام؟ {{Change my last beat}} ← {{Another take}}: نفس النوع والإعدادات بتلحين جديد.
"{{Make it better}}" نسخة جديدة بأعلى جودة (الفريق يعزف ثلاث مسودات ويخلي أحسنها، فياخذ وقت أطول).</li>
<li>للغناء، خل الميلودي "{{Sparse}}" في {{Sound & feel}}، واختر كورسين أو فيرسات أطول في {{Beat rules}}.</li>
<li>الهاي هات حادة عليك؟ وطّ {{Hi-hats}} في {{Volumes}}، أو اقفل {{Hi-hat rolls}}.</li>
<li>تبي نفس الإحساس كل مرة؟ احفظه في المكسر، وبدّل بين إعداداتك المحفوظة حسب المشروع.</li>
<li>الريمكس يطلع أحسن لما يكون النوع قريب من سرعة الأغنية - تنبيه البرودوسر يقولك وش يناسب.</li>
<li>تكتب على أغنية تحبها؟ {{Beat like a song}} ← {{Follow it closely}}: نفس الكوردات ونفس ترتيب الأغنية، فالمقاطع والكورس حقك
تجي وين تتوقع - بميلودي جديد كلياً.</li>
<li>اسم الملف فيه أوقات الكورس - ابدأ الكورس حقك هناك.</li>
<li>جهازك مشغول؟ الإعدادات ← {{Performance}} ← {{~Balanced (mid-range PC)}}: الاستوديو ياخذ الباقي وبرامجك الثانية تبقى سلسة.</li>
<li>اختصارات: Ctrl K للأوامر، Space تشغيل (أو يضغط الزر اللي واقف عليه)، Tab ينقلك للي بعده، ← → تقديم وترجيع، / بحث، Ctrl 1-4 الصفحات.</li>
</ul>`],

["agents", "خل مساعد ذكي يستخدمه", `
<p>تطلب في محادثة تطبيق ذكاء اصطناعي على جهازك، واللحن يطلع في هذي النافذة. هذا اختياري: Beat Lab يشتغل كامل بدونه.</p>
<ol><li>افتح <b>الإعدادات ← {{Connect to an AI app}}</b>. يطلع لك Claude و LM Studio إذا كانوا على جهازك. اضغط <b>{{Connect}}</b>؛ يقول لك أول وش بيتغيّر، و<b>{{Disconnect}}</b> يرجّع كل شي.</li>
<li>سكّر تطبيق الذكاء بالكامل (حتى من الأيقونات جنب الساعة) وافتحه من جديد.</li>
<li>قل له: <i>"Make me a dark trap beat in Beat Lab, then tell me what the team thinks."</i></li></ol>
<ul><li>يقدر يسوي ألحان وريمكسات، يقرأ التقارير، يغيّر جزء أو أكثر أو نوتات معينة (دايم ينحفظ كلحن جديد)، يستخدم أصواتك أنت، ويصدّر. ما يقدر يحذف شي.</li>
<li>طلباته تنتظر في نفس الطابور مع طلباتك، وما يوقف شغلك إلا إذا قلت له.</li>
<li>Beat Lab يبقى على جهازك. اللي يقرأه المساعد (أسماء الملفات، التقارير) يروح لتطبيق الذكاء اللي تستخدمه، مثل أي شي في المحادثة.</li>
<li>موقع ChatGPT مو في القائمة: الموقع ما يقدر يوصل مباشرة لبرنامج على جهازك.</li>
<li>عندك تطبيق ثاني يدعم <b>MCP</b> (Bionic، Cursor…)؟ ملف <b>connect_agents.bat</b> في مجلد <b>studio</b> يعرض لك وش تكتب فيه.</li></ul>`],

["help", "إذا صار شي غلط", `
<ul>
<li><b>"يسخّن"</b>: المحرك يتحمّل (أول تشغيل يبني أصوات السنث، دقيقة أو دقيقتين). أي شي تطلبه يبدأ لحاله.</li>
<li><b>طوّل</b>: الشريط يبين كل خطوة؛ {{Stop}} يوقف عند الخطوة الجاية ويحذف اللحن اللي ما خلص.</li>
<li><b>الرابط ما انقبل</b>: انسخه من زر المشاركة في يوتيوب. الفيديوهات الخاصة أو اللي لها حد عمري ما تنحمّل.</li>
<li><b>ما فيه صوت لما أمرّر</b>: علّ صوت المعاينة الصغير جنب الآلات.</li>
<li><b>أصحابك بالديسكورد ما يسمعون</b>: لو شاركت نافذة Beat Lab بس، ديسكورد ما ينقل صوتها، لأن ويندوز يشغّله ببرنامج منفصل. شارك <b>الشاشة كاملة</b> مع تشغيل الصوت.</li>
<li><b>شي خربان</b>: الصحة ← {{Run health check}}. لسا عالق؟ افتح Setup ← Repair: يعيد فحص كل خطوة ويحمّل بس الناقص.</li>
</ul>`],
],
zh: [
["start", "从这里开始", `
<p>MooNxShaDoOW's Beat Lab 在你的电脑上写 beat，再用乐器演奏出来——声音是演奏的，不是生成的。装好以后，做新 beat 不需要联网；
歌曲链接、remix 和查找歌曲才需要。点三下就有一首 beat：</p>
<ol><li><b>创作</b> - 选你想做什么（新 beat、remix……），再选风格和其他你喜欢的。</li>
<li><b>开做</b> - 不知道选什么就点<b>给我惊喜</b>：它会挑一个你最近的 beat 没用过的风格。beat 会写好、演奏、混音并评审（几分钟，没有 NVIDIA 显卡会更久）。正忙着？它会在队列里等。</li>
<li><b>试听并打分</b> - 在“作品库”或“评分”里给它打 1-10 分。你的评分会让团队学会你的口味。</li></ol>
<p class="g-tip">不用打字：唯一要粘贴的就是歌曲链接（有“粘贴”按钮）。YouTube 效果最好；
如果 YouTube 有几个小时不让下载，就改贴同一首歌的 Spotify、Apple Music、Deezer 或 SoundCloud 链接。
要跟着某首歌做的 beat，绝不会被换成普通的风格 beat——如果歌曲获取不到，就什么都不做，并告诉你原因。</p>`],

["make", "它能做什么", `
<table class="g-t">
<tr><td><b>{{New beat}}</b></td><td>一次最多 3 种风格（每种一首 beat），或者同一种风格最多 3 首。可以再加情绪、最多 3 种乐器、速度和调、长度（2:00 到 10:00）和副歌数量（超过 5:00 的 beat 不带副歌），还有“{{Hook early}}”、“{{Best quality}}”。12 种风格：drill, trap, phonk, rage, plugg, g-funk, boom bap, lo-fi, hip hop, r&b, pop, house。风格下面有一行字说明它听起来是什么样。只选一种风格时，下面会出现它的子风格：Jersey club, Detroit, Milwaukee, crunk (trap) - UK, New York, Chicago, Jersey, jerk drill (drill) - drift, Brazilian, Memphis (phonk) - pluggnB, dark plugg, jerk (plugg) - 90s g-funk (g-funk) - jazz rap (boom bap) - jazzhop (lo-fi) - modern West Coast, New Orleans bounce (hip hop) - neo soul, trap soul, new jack swing (r&b) - synth-pop, dance pop (pop) - deep, tech, afro house (house)。在作品库里，house 的 beat 归在 pop 下面。</td></tr>
<tr><td><b>{{Beat like a song}}</b></td><td>粘贴歌曲链接（YouTube、Spotify、Apple Music、Deezer 或 SoundCloud），或者点<b>{{Use a song file}}</b>选一首这台电脑上的歌：做出一首全新的 beat，用这首歌的速度、调和感觉。打开<b>{{Follow it closely}}</b>，它还会弹这首歌的和弦，并跟着它的结构走（主歌和副歌在哪里）。旋律绝不会照抄。你的混音台设置不参与，由歌曲决定。链接用不了的话，什么都不会做，应用会换个方式问你要这首歌。</td></tr>
<tr><td><b>{{Remix a song}}</b> <em class="b-exp">{{Experimental}}</em></td><td>歌手的人声保留；工作室按歌曲自己的速度、和弦和结构，演奏一种新风格。一次最多 3 种风格。</td></tr>
<tr><td><b>{{Swap instruments}}</b> <em class="b-exp">{{Experimental}}</em></td><td>歌曲的鼓和人声保留；你选的乐器会重新演奏它的和弦和旋律。</td></tr>
<tr><td><b>{{Change my last beat}}</b></td><td>{{Another take}}、{{Make it better}}，或者更暗 / 更亮 / 低音更多 / 低音更少 / 副歌更大 / 主歌更空 / 鼓更有冲击力 / 更宽 / 更响 / 更轻 - 可以多选，每一项还能选<b>多少</b>（{{A little}}、{{Normal}}、{{A lot}}）。有不止一首 beat 时，你来选改哪首；作品库里任何一首 beat 上的魔棒 → <b>{{More control}}</b>会为它打开同样的面板。<b>{{Open in the Mixer}}</b>只要点一下，就能改音量、乐器或换新旋律。原版永远保留。<b>{{Part by part}}</b>可以一次改好几样：鼓不动、换新旋律、给贝斯换个声音（鼠标停在声音上就能听），再加一个快速修改 - 全在一个新版本里，你保留的部分和之前弹得一模一样。改动会跟着这首 beat：在混音台打开或导出，它还是更暗，每段副歌也还是你做的那么大。</td></tr>
<tr><td><b>{{Check a song}}</b></td><td>团队会评审你的上一首 beat，或者研究一首 YouTube 歌曲（风格、速度、调、结构）。</td></tr>
</table>`],

["words", "这些词是什么意思", `
<table class="g-t">
<tr><td><b>{{Hook}}</b></td><td>大家都记得住、会跟着唱的部分（hook）。大多数 beat 里会出现 2 到 3 次。</td></tr>
<tr><td><b>{{Verse}}</b></td><td>副歌之间更长的部分，留给说唱或演唱。</td></tr>
<tr><td><b>808</b></td><td>trap 和 drill 里又深又长的低音，名字来自一台老鼓机。它更多是“感觉”到的，手机小喇叭几乎放不出来。</td></tr>
<tr><td><b>BPM</b></td><td>每分钟拍数：beat 有多快。75 算慢，140 算快。</td></tr>
<tr><td><b>{{Key}}</b></td><td>旋律的主音和气氛，比如 Am。小写的 m 表示小调，通常听起来更暗；没有 m 就是大调。歌手靠它找适合自己嗓音的 beat。</td></tr>
<tr><td><b>Stems</b></td><td>把 beat 分成单独的文件 - 鼓、贝斯、旋律 - 方便你或混音师自己混。</td></tr>
<tr><td><b>Master</b></td><td>最终成品：最后一步把声音调匀，并做到 Spotify 和 YouTube 播放时的响度。</td></tr>
</table>`],

["how", "一首 beat 是怎么做出来的", `
<ol><li><b>计划。</b>风格的 DNA（速度范围、鼓型、808 的弹法、和弦、乐器），加上你的混音台设置和你选的内容。工作室记得你最近的 beat，所以下一首会用不同的结构、鼓组和和弦走向。</li>
<li><b>作曲者写出</b>和弦（来自这个风格自己的和弦库，避开你最近的 beat）、专门配这些和弦的旋律、副旋律、贝斯 / 808 和鼓 - 每 4 小节都有变化。</li>
<li><b>真实乐器来演奏</b>：免费的 CC0 采样库（Versilian、Karoryfer）和工作室自己的合成器。团队里的<b>Session Player</b>会按乐手在这种风格里的弹法来演奏每个声部：弦乐和管乐连奏（管乐会换气），吉他和弦用扫弦、旋律带击弦，键盘滚奏、触键很轻，g-funk 的哨音会滑动；drill、trap 和 pop 踩在格子上，boom bap、lo-fi、r&b 和 g-funk 稍微靠后；每种风格的乐器还有自己的音色。钢琴随和声换踏板（带真实的松键声），弦乐、管乐和人声像真人一样偏几个音分，单层音色里轻的音也比重的音暗，录制的声音优先于建模的声音。混音台里的<b>{{Human feel}}</b>（{{Sound & feel}}）可以让演奏更紧或更松。报告里 Session Player 那一行会说明这首 beat 是怎么弹的。（这些知识来自制作人和乐手自己写的教程 - 出处记在 <code>session_player.py</code> 里。）<b>{{Producer}}</b>也一起工作：每个旋律声部按真正听起来有多响来摆放，低切把低频留给 808 和贝斯，主旋律唱的时候其他声部让开。你选的<b>情绪</b>会改变音乐本身：调、和弦、速度、旋律和乐器，但始终不离开曲风。工作室自己建模的乐器（Rhodes、Wurlitzer、管风琴、八音盒、钢片琴、玩具钢琴、合唱、手风琴、口琴、钢鼓、手碟）是按真乐器的发声方式做的 - Rhodes 只有用力敲才会“吼”。团队在纸上写 16 份草稿，只演奏大家都同意的那一份（{{Best quality}}会演奏三份，留下最好听的）。你要了好几种风格时，这首在做母带，下一首已经开始演奏；每首 beat 之前，工作室会看电脑有多忙、显卡有多热，需要时就放慢（{{Settings}} - {{Performance}} - {{~Light (older or busy PC)}}从不同时做两件事）。</li>
<li><b>专属的鼓</b>：踩镲、沙锤、开镲、鼓边、底鼓、军鼓和拍手都是为这一首 beat 单独做的 - 来自真实敲击或从零合成 - 工作室会留下和你最近 40 首 beat 最不像的。踩镲每次进来的位置也不同。（报告会写是什么在打拍子。）</li>
<li><b>混音和母带</b>：每件乐器单独平衡、单独做 EQ（从不动整个混音），以这种风格的真实唱片为目标 - 每首 beat 参照一首真实歌曲的平衡，这样 beat 之间会像唱片一样各不相同 - 再做母带到 Spotify 和 YouTube 的播放响度（-14 LUFS，峰值低于 -2 dB）。</li>
<li><b>团队试听</b>，写出你看到的报告（见下文）。</li></ol>
<p><b>歌曲结构：</b>大约 3:30，或接近你在混音台设的长度（最长 10:00；超过 5:00 不带副歌），始终有自然的段落、前奏、主歌和<b>2 到 3 段副歌</b>（各占一半的 beat）。第一段副歌在 0:30 到 1:00 之间出现。两段副歌的 beat 会留一段又长又空的第三主歌给歌手或说唱歌手，层次一直轮换，不会停在原地。有一个声音只属于副歌，主歌会越来越满，每段副歌的进法都不一样，最后一个和弦会一直响到消失。文件名会告诉你从哪里开始唱：<code>Trap_140BPM_Am_Hook1@45s_Hook2@115s.mp3</code>。</p>`],

["remix", "Remix（实验性）", `
<p class="g-tip">说实话：remix 是实验性的。从成品歌里分离出来的人声，永远比不上录音棚的清唱那么干净，新和弦也不一定总能完美地垫在歌手下面 - 所以每首歌的效果都不一样。Beat Lab 的重点是新 beat。想改进 remix 的话，代码是开源的（MIT）- 见 README。</p>
<ul><li>歌曲会被拆成人声、鼓、贝斯和音乐；人声会清理干净，不让旧音乐漏进来。</li>
<li>新 beat 建立在歌曲自己的拍子上：速度测到 0.005 BPM，格子对准底鼓和军鼓，所以说唱一直在点上。</li>
<li>如果歌曲速度离风格太远（比如把 91 BPM 的歌做成 trap），能调时会稍微加快或放慢（音高不变），制作人还会告诉你哪些风格更合适。</li>
<li>会找出歌曲自己的副歌（根据歌词或重复的地方），并按副歌来处理。</li></ul>
<p class="g-tip">效果最好的是：拍子清楚的歌，加上接近它速度的风格。想要原来的律动？用{{Swap instruments}}。</p>
<p>人声和歌曲仍然属于它们的主人：发布或出售 remix 或换乐器的版本之前，先征得他们同意。</p>`],

["reviews", "评审是怎么算出来的", `
<p>每首 beat 都有一个<b>结论</b>、一个七人<b>团队</b>和一个总分：<b>{{Beat Lab's own opinion}}</b>。这是程序的看法，总会和 beat 最弱的一点一起显示；你自己的分数单独列出，最后由你的耳朵决定。先看这个分数 - 它和作者自己的打分最接近（r = 0.82）。</p>
<h4>1. 评论员的结论（{{GOOD}} / {{WEAK}} / {{BAD}}）</h4>
<p>它会测量 beat - 响度、峰值、爆音、相位、立体声宽度，低频和高频与这种风格真实唱片的对比，副歌抬升多少，律动稳不稳 - 再用一个 AI 听音模型来听：像不像你要的风格（和这种风格的参考歌曲以及你自己的例子对比）？每个问题都有权重：</p>
<table class="g-t"><tr><td>2</td><td>风格不对（“NOT TRAP YET”），低频浑浊或单薄</td></tr>
<tr><td>1</td><td>爆音或卡顿、踩镲尖锐刺耳、相位、响度、副歌没有抬升、像你否掉的 beat</td></tr>
<tr><td>½</td><td>小问题：太窄、太软或发闷、混音和参考不同</td></tr></table>
<p><b>{{GOOD}}</b> = 小于 1 · <b>{{WEAK}}</b> = 1 到 2.5 · <b>{{BAD}}</b> = 3 或以上，或者风格问题再加任何别的问题。评论员的分数（满分 10）= 10 - 1.5 × 权重，并保持在结论的范围内（{{GOOD}} 8-10，{{WEAK}} 5-7，{{BAD}} 1-5）。</p>
<p class="g-tip">听音模型不管采样乐器听起来怎样都说“不干净”，它的“律动”也听不出节奏准不准（我们故意让乐队弹得不在拍上，数字反而涨了）- 所以新 beat 的清晰度、鼓的冲击力和律动数字只显示，从不计分。节奏和错音会在演奏之前直接在音符上检查。对 remix 这些数字仍然计分（那里可能真有 AI 造成的模糊）。</p>
<h4>2. 团队（七位评委，每人 1-10 分）</h4>
<p>{{Producer}}（编曲、风格 DNA）· {{Listener}}（够不够劲，会不会动起来）· {{Singer}}（给人声的空间）· {{Rapper}}（节拍感、flow 的速度、副歌前的小节数）· DJ（前奏、尾奏、drop、速度范围）· {{Engineer}}（母带）· A&R（放到外面行不行）。<b>{{Team verdict}}</b>是他们的平均分，谁听得越像你，谁的分量就越重。</p>
<h4>3. {{Beat Lab's own opinion}} - 唯一的总分</h4>
<p>½ × 评论员的分数 + ½ × 团队平均分，然后：踩镲尖锐刺耳 -1.5，踩镲有点哒哒声 -0.5，专家每发现一个问题 -0.5（大多数段落缺少标志性乐器、某个段落偏离参考……）。结论是{{BAD}}时最高 5 分。四舍五入到 ½。它总会说出一个最弱的地方（或者说没有重要的问题）。</p>
<h4>4. 你的选择和你的耳朵</h4>
<ul><li><b>你的混音台设置绝不会让 beat 扣分。</b>声场窄、音色暗、没有副歌、没有前奏、你自己的速度或长度、踩镲更响、换了乐器……都会标为你在混音台里的选择，不计分。</li>
<li><b>风格之外的声音也是你的选择。</b>工作室自己从不选它们，所以不扣分。评审会改为告诉你它们把 beat 带向哪里 - 比如你的乌德琴让它离开 trap、更靠近 pop。</li>
<li><b>你的评分决定谁说了算。</b>你每打一次 1-10 分，都会重新调整团队的权重：大约 30 次评分之后，和你意见不同的评委分量会小很多（{{Insights}}会显示每位评委和你有多一致）。</li></ul>`],

["mixer", "混音台", `
<h4>风格设置 - 你的口味，用在每首新 beat 上</h4>
<ul><li><b>{{All genres}}</b>、某一种风格，或它的某个子风格（第二排）。范围小的优先：子风格高于风格，风格高于“{{All genres}}”。House 有自己的页面，pop 的设置管不到它。圆点表示你改过的地方。</li>
<li><b>{{Instruments}}</b>：点一下依次切换 {{Normal}} → {{More}} → {{Always}} → {{Never}} → {{Less}}；+ {{Add}} 打开选择器（类别、感觉、搜索），可以加进任何声音；× 把它去掉。鼠标停在乐器上就能听（旁边的小音量一开始是 55%）。</li>
<li><b>{{Volumes}}</b>：每个声部更响、更轻或静音。</li>
<li><b>{{Beat rules}}</b>：副歌（0-4）、主歌长度、beat 长度（大约 - 会落在附近；超过 5:00 不带副歌）、速度范围、调、前奏 / 尾奏 / 桥段。每个“{{Default}}”都会显示它的值。</li>
<li><b>{{Sound & feel}}</b>：音阶、和弦、旋律密度、摇摆、鼓的花样、冲击力、踩镲滚奏、节拍停顿、副歌前的停顿、808 滑音和失真、音色、空间、宽度、黑胶、DJ 点缀。鼠标停在 ? 上可以看每一项的作用。</li>
<li><b>{{Producer character}}</b>（在{{Sound & feel}}里）：{{Minimal}}、{{Hard}}、{{Melodic}}或{{Old-school}}。它让工作室自己的选择偏向一边，但不超出风格允许的范围。{{Off}} = 风格原样。灰色的表示不适合这种风格，按钮下面那行字会说明原因。你自己设的永远优先。</li>
<li><b>{{Drum variety}}</b>（在{{Sound & feel}}里）：每首 beat 都有自己的鼓，没有两下完全一样。{{Same}} = 鼓组原样；{{Wide}} = 差别更大。每首 beat 的报告会写出它的鼓的性格。</li>
<li><b>{{Room for a voice}}</b>：旋律在每一句里给歌手或说唱歌手留多少空间。{{Off}} = 纯伴奏。<b>{{Timekeeper}}</b>：用什么打拍子 - 踩镲、沙锤、鼓刷、铃鼓或响指。{{Default}} = 每首 beat 自己选。</li>
<li><b>{{Extras}}</b>（在{{Sound & feel}}里）：人声切片、DJ 搓碟、牛铃和律动打击乐 - 每种风格可选{{Off}}、{{Less}}、{{Normal}}或{{More}}。人声切片默认关闭，要你自己打开。▶ 播放示例。在<b>{{Edit a beat}}</b>里，可以把成品 beat 的人声切片、搓碟和牛铃调轻、调响或去掉。</li>
<li><b>{{~Restore our defaults (all genres)}}</b>会恢复工作室自己的口味（内置的，丢不了）。</li></ul>
<h4>已保存的设置 - 留着用，也可以分享</h4>
<p><b>{{Save as…}}</b>把你的设置起个名字存到 <code>My Beats › Mixer Settings</code>。<b>{{Load settings}}</b>可以切换到其中任何一个（或{{Studio defaults}}）；<b>{{Undo load}}</b>恢复之前的设置。<b>{{Share}}</b>会打开文件夹 - 把文件发给朋友，对方用<b>{{Import}}</b>。导入的文件会先检查，坏文件弄不坏任何东西。</p>
<h4>{{Edit a beat}}</h4>
<p>选一首用混音台做的 beat：改音量、让某些声部静音、换乐器、鼓组或 808，或者给某个声部点{{New melody}}。<b>{{Notes}}</b>会显示一个声部的音符：点一下加音符，拖动可以移动或改长度，点{{Listen}}试听。改了一段副歌，所有副歌都会跟着改。会存成新的 beat（<code>…_mix.mp3</code>）- 原版保留。</p>
<h4>{{My sounds}}</h4>
<p>音色编辑器、你导入的乐器，以及它们各自用在哪里 - 见<b>音色和乐器</b>。</p>`],

["sounds", "音色和乐器", `
<h4>80 多种乐器，全部可以自由使用</h4>
<p>每个声音要么是工作室用代码做的（没有录任何人的东西），要么是免费的 CC0 / 公有领域录音（VCSL、VSCO 2 CE、Karoryfer - 见 CREDITS）。这些许可允许你把这些声音用在你做的任何东西里，包括赚钱。</p>
<p>YouTube 仍可能误标一首 beat（<b>Content ID</b>），因为别的制作人也在用同样的免费录音。遇到这种申诉可以回应：这些声音是 CC0。</p>
<h4>挑选和试听（{{Create}} + {{Mixer}}）</h4>
<ul><li><b>类别</b>：{{Keys}}、{{Bells & mallets}}、{{Strings}}、{{Guitars & plucks}}、{{Brass & winds}}、{{Synths}}、{{Choir}}、{{World}}和{{Yours}}。<b>{{For {0}|trap}}</b>（你的风格）会先列出这种风格自己的声音。</li>
<li><b>感觉</b>：{{Dark}}、{{Bright}}、{{Warm}}、{{Soft}}、{{Hard}}、{{Airy}} - 点一下就能筛选。搜索可以找到任何名字。</li>
<li><b>鼠标停上去试听</b>：在某种风格里，声音会按这种风格的速度和音阶弹一小句。</li>
<li><b>虚线</b>框的声音来自风格之外：一样点一下就能用，只是标成你的选择。工作室自己从不选它们，这样每种风格都保持自己的特色。</li>
<li>有几种声音，工作室在任何风格里都不会自己选 - 有金属余音的钟（钟、管钟、手摇铃）、羽管键琴和颤音弦乐 - 建模的尼龙吉他也会换成录制的木吉他。点名要它们，或在混音台里调高，它们就会响起。</li></ul>
<h4>{{My sounds}} ({{Mixer}})</h4>
<ul><li><b>{{Sound editor}}</b>：从任意声音开始，调{{Tone}}、{{Attack}}、{{Length}}、{{Octave}}、{{Width}}、{{Drive}}、{{Room}}、{{Vibrato}}和{{Level}}，点{{Listen}}，再点<b>{{Save as new sound}}</b>。保存的只是配方 - 很小，会跟着分享的设置一起走。</li>
<li><b>{{Import your own instrument or drum}}</b>：一个音的录音（会铺满整个键盘），或一个装着多个音的文件夹（最好每个音一个文件，名字像 <code>C4.wav</code>）。每个文件都会检查 - 音高、静音、削波、嘶声、开头的咔哒声、是鼓还是噪音 - 并给你一份简短报告。你的文件留在这台电脑的 <code>samples\\_mine</code> 里，绝不会上传。</li>
<li><b>你自己的鼓文件</b>：选文件，看哪个鼓亮着（底鼓、军鼓、拍手、踩镲、开镲或鼓边），再点{{Import}}。一个文件 = 一下；同一种鼓最多 8 个文件轮流用。敲击前的静音会剪掉，音量会调到和工作室的鼓一样。循环或整首歌不会被接受。之后就和你其他的鼓一样用：滑块、<b>{{Use it}}</b>和{{Edit a beat}}。</li>
<li><b>你的选择，你的责任</b>：只导入你有权使用的声音。Beat Lab 不检查声音的来源，也不为此负责。</li>
<li><b>{{Drums}}</b>：在音色编辑器里选声音时 → <b>{{Drums}}</b> → 底鼓、军鼓、拍手、踩镲、开镲、鼓边或 808，再选鼓组。鼓有自己的滑块 - {{Pitch}}、{{Pitch drop}}、{{Tone}}、{{Body}}、{{Presence}}、{{Snap}}、{{Attack}}、{{Length}}、{{Drive}}、{{Room}}、{{Low cut}}、{{High cut}}、{{Hit variation}}、{{Level}} - <b>{{Layer with}}</b>会混入第二套鼓组里同样的鼓（{{Layer mix}}决定混多少）。{{Listen}}会把它和鼓组其他部分一起放进一小段律动里播放。你的鼓会代替鼓组里原来的那个，和你做的完全一样。</li>
<li><b>{{Play it in}} … {{Use it}}</b>：在每个声音下面选风格（或所有风格）、声部和频率 - <b>{{Always}}</b>（你自己的声音默认这样）、{{More}}、{{Normal}}或{{Less}} - 然后点<b>{{Use it}}</b>。在那之前，会写着这个声音还没在任何地方使用。用在哪里会直接显示在下面；× 可以去掉。</li>
<li><b>{{Hear it in a beat}}</b>：在{{Edit a beat}}里打开你最新的 beat，声音已经放好 - 点{{Make the new version}}就能听到。在{{Edit a beat}}里，你也可以把自己的任何鼓放进或拿出某一首 beat。</li>
<li>你的声音在<b>{{Create}}</b>里也有（{{Choose instruments}} → {{Yours}}），也可以直接叫它的名字："a pop beat with meaow"。每个名字都是唯一的 - 如果已经有了（或是工作室乐器的名字），会加上编号。</li>
<li>制作人点评会把你的声音算作你的选择 - 从不因此扣分，如果它们让 beat 偏离风格，会告诉你。</li>
<li><b>分享</b>：导入的声音只分享名字（没有这个文件的朋友会听到这种风格自己的声音，并被告知缺了哪个）；编辑器做的声音以配方的形式传过去，在朋友的电脑上重新生成。分享前会显示一条简短说明。</li>
<li>{{Remove}}会把导入的文件移到 <code>samples\\_mine\\_to_delete</code> - 不会真的删除。</li></ul>`],

["pages", "其他页面", `
<table class="g-t">
<tr><td><b>{{Library}}</b></td><td>你所有的 beat：播放、搜索（ / ）名字、风格、子风格或专辑（“g-funk”“gfunk”“G Funk”都行），按{{Beat Lab's own opinion}}或你的分数排序，专辑，打开报告，修改 beat（魔棒），在文件夹里显示。<b>{{Write lyrics}}</b>（笔）：beat 的新版本打开时会带着你写过的歌词，<b>{{Copy all}}</b>一次全部带走。<b>{{Record your voice}}</b>（麦克风）：戴上耳机，点{{Record}}，跟着 beat 说唱或唱歌。然后用时间滑块对齐，保存歌曲。全部存在 <code>My Beats › My Voice</code>；beat 本身不变。</td></tr>
<tr><td><b>{{Ratings}}</b></td><td>给 beat 打 1-10 分。你的分数才是标准 - 团队按它来校准。</td></tr>
<tr><td><b>{{Insights}}</b></td><td>每种风格的分数、你和团队的评分对比，以及每位评委听得有多像你。</td></tr>
<tr><td><b>{{Health}}</b></td><td>工作室自己的检查（工具、文件夹、采样、硬盘）和自测。“{{Check the folder}}”会把没用的文件移到 _to_delete - 除非你输入 DELETE，否则什么都不会删除。</td></tr>
<tr><td><b>{{Settings}}</b></td><td>语言（应用 + Word 报告）、你的昵称和专辑（MP3 标签）、制作人标签、beat 文件夹、分轨、性能、通知、主题、连接 AI 应用。有新版本时，“创作”页会显示：<b>{{Update now}}</b>先告诉你有什么新内容，再问你要不要更新。你的 beat、声音和设置都保持不变。</td></tr>
</table>`],

["files", "你的文件", `
<ul><li><b>My Beats</b>：320 kbps 的 MP3，标签里有你的名字、标题、风格、BPM 和调。Remix 的文件名是 <code>Song_Genre_Remix.mp3</code>。</li>
<li><b>Reports</b>：每首 beat 都有完整报告（文本 + Word，用你的语言）- 从作品库打开。</li>
<li><b>{{Export for your music program}}</b>：beat 上的导出按钮（从盒子里出来的箭头），或混音台里的<b>{{Export}}</b>。适用于 FL Studio、Ableton、Logic 等：每件乐器一个 WAV、MIDI 音符、成品 beat 的 WAV 和母带前的混音，放在 <code>My Beats › Pro Exports</code>。把所有文件放在第 1 小节，速度按 <code>Read me.txt</code> 设置。你的 beat 保持不变。MIDI 里滑音用弯音表示（弯音范围 24），打击乐在各自的音符上，搓碟在单独的音轨上。</li>
<li><b>{{To sell or send}}</b>（同一个窗口）：带你自己标题和封面的 MP3、给买家的无制作人标签版本（MP3 和 WAV），外加一个更响的版本。普通版本（-14 LUFS）仍是更好的母带：Spotify 和 YouTube 反正会把太响的歌调低。</li>
<li><b>Stems</b>（{{Settings}}，默认关闭）：每首 beat 的鼓 / 贝斯 / 旋律 MP3，放在 <code>My Beats › stems</code>。</li>
<li><b>Mixer Settings</b>：你保存的设置，随时可以分享。</li>
<li><b>卸载</b>时会保留你的 beat、自己的声音和口味，除非你勾选它们。</li></ul>`],

["tips", "技巧和窍门", `
<ul>
<li>在一种风格里有了五个明确的评分（8 到 10，或 1 到 4）之后，这种风格的新 beat 会稍微偏向你喜欢的。几份草稿一样好时，会演奏更接近你口味的那份。在{{Settings}}的<b>{{Your ratings}}</b>里可以关掉它，或让它忘掉。</li>
<li>每首 beat 都打个分 - 随手给个 4 或 8 也行。大约 30 次评分之后，团队会明显更懂你的口味。</li>
<li>想快点找到方向，就一次做 3 种风格，再用胜出的那种做 3 首。</li>
<li>选之前先把鼠标停在乐器上听听 - 不用认识它们的名字。</li>
<li>差一点点？{{Change my last beat}} → {{Another take}}会保留风格和设置，重新作曲。“{{Make it better}}”是最佳质量的新版本（团队会演奏三份草稿，留下最好的，所以更久）。</li>
<li>要给人声用，就在{{Sound & feel}}里把旋律设成{{Sparse}}，再在{{Beat rules}}里选 2 段副歌或更长的主歌。</li>
<li>踩镲太刺耳？在{{Volumes}}里调低{{Hi-hats}}，或关掉{{Hi-hat rolls}}。</li>
<li>想每次都是完全一样的感觉？在混音台里存下来，再按项目切换你保存的设置。</li>
<li>风格接近歌曲速度时，remix 最好听 - 制作人的提示会告诉你哪些风格合适。</li>
<li>想在喜欢的歌上写词？{{Beat like a song}} → {{Follow it closely}}：和弦一样，结构也一样，你的主歌和副歌会落在你预期的位置 - 旋律则是全新的。</li>
<li>文件名里有副歌的时间 - 从那里开始唱你的副歌。</li>
<li>电脑很忙？{{Settings}} → {{Performance}} → {{~Balanced (mid-range PC)}}：工作室只用剩下的资源，其他应用照样流畅。</li>
<li>快捷键：Ctrl K 命令，空格播放（或按下你所在的按钮），Tab 到下一个，← → 快退快进，/ 搜索，Ctrl 1-4 切换页面。</li>
</ul>`],

["agents", "让 AI 助手来用它", `
<p>你在这台电脑上的 AI 应用里聊天提要求，beat 就会出现在这个窗口。这是可选的：不用它，Beat Lab 也完全能用。</p>
<ol><li>打开<b>{{Settings}} → {{Connect to an AI app}}</b>。如果这台电脑上有 Claude 和 LM Studio，就会显示出来。点<b>{{Connect}}</b>；它会先告诉你会改什么，<b>{{Disconnect}}</b>可以撤销。</li>
<li>把那个 AI 应用完全关掉（包括时钟旁边的图标），再重新打开。</li>
<li>对它说： <i>“在 Beat Lab 里给我做一首暗黑的 trap beat，然后告诉我团队怎么看。”</i></li></ol>
<ul><li>它可以做 beat 和 remix、读报告、改一个声部、几个声部或单个音符（总是存成新的 beat）、用你自己的声音，还能导出。它不能删除任何东西。</li>
<li>它的请求和你的在同一个队列里等，除非你让它停，它不会停掉你的任务。</li>
<li>Beat Lab 留在这台电脑上。助手读到的内容（文件名、报告）会进入你用的 AI 应用，和那个聊天里的其他内容一样。</li>
<li>列表里没有 ChatGPT 网站：网站不能直接连到你电脑上的程序。</li>
<li>想用别的支持 <b>MCP</b> 的应用（Bionic、Cursor……）？Beat Lab 的 <b>studio</b> 文件夹里的 <b>connect_agents.bat</b> 会告诉你要填什么。</li></ul>`],

["help", "出问题了怎么办", `
<ul>
<li><b>“预热中”</b>：引擎正在加载（第一次启动要生成合成器音色，一两分钟）。你要做的东西会自动开始。</li>
<li><b>等了很久</b>：进度条会显示每一步；点“停止”会在下一步停下，并删除没做完的 beat。</li>
<li><b>链接不被接受</b>：用 YouTube 的“分享”按钮复制链接。私享或有年龄限制的视频无法下载。</li>
<li><b>鼠标停上去没声音</b>：把乐器旁边的小试听音量调大。</li>
<li><b>Discord 里的朋友听不到声音</b>: 如果只共享 Beat Lab 的窗口，Discord 不会传出它的声音，因为 Windows 是在另一个程序里播放的。请改为共享<b>整个屏幕</b>并打开声音。</li>
<li><b>有东西坏了</b>：体检 → 运行体检。还是不行？打开 Setup → Repair：它会重新检查每一步，只下载缺少的部分。</li>
</ul>`],
],
hi: [
["start", "यहाँ से शुरू करो", `
<p>MooNxShaDoOW's Beat Lab तुम्हारे PC पर ही बीट्स लिखता है और उन्हें इंस्ट्रूमेंट्स पर बजाता है - ऑडियो बजाया जाता है, जनरेट नहीं होता। इंस्टॉल होने के बाद नई बीट्स के लिए इंटरनेट नहीं चाहिए;
गाने के लिंक, रीमिक्स और गाना ढूँढने के लिए चाहिए। तीन क्लिक में बीट तैयार:</p>
<ol><li><b>बनाओ</b> - चुनो कि क्या करना है (नई बीट, रीमिक्स…), फिर जॉनर और बाकी जो पसंद हो।</li>
<li><b>बनाओ</b> बटन दबाओ - या <b>सरप्राइज़ दो</b>, अगर समझ न आए कि क्या चुनें: ये ऐसा जॉनर लेता है जो तुम्हारी पिछली बीट्स में नहीं था। बीट लिखी, बजाई, मिक्स और रिव्यू की जाती है (कुछ मिनट, NVIDIA ग्राफ़िक्स कार्ड के बिना ज़्यादा)। अभी बिज़ी है? बीट लाइन में इंतज़ार करती है।</li>
<li><b>सुनो और रेट करो</b> - लाइब्रेरी या रेटिंग में इसे 1-10 दो। तुम्हारी रेटिंग से टीम तुम्हारी पसंद सीखती है।</li></ol>
<p class="g-tip">कुछ टाइप नहीं करना: पेस्ट सिर्फ़ गाने का लिंक करना होता है (उसके लिए पेस्ट बटन है)। YouTube सबसे अच्छा चलता है;
अगर YouTube कुछ घंटों के लिए डाउनलोड रोक रहा हो, तो उसी गाने का Spotify, Apple Music, Deezer या SoundCloud लिंक पेस्ट करो।
जो बीट किसी गाने पर चलनी है, उसकी जगह कभी जॉनर की कोई आम बीट नहीं दी जाती - गाना न मिल पाए तो कुछ नहीं बनता और तुम्हें वजह बताई जाती है।</p>`],

["make", "यह क्या-क्या बना सकता है", `
<table class="g-t">
<tr><td><b>{{New beat}}</b></td><td>एक साथ 3 जॉनर तक (हर एक की एक बीट), या एक ही जॉनर की 3 बीट्स तक। साथ में मूड, 3 इंस्ट्रूमेंट तक, टेम्पो और की, लंबाई (2:00 से 10:00) और हुक की गिनती चुनो (5:00 से लंबी बीट बिना हुक के बजती है), "{{Hook early}}", "{{Best quality}}"। 12 जॉनर: drill, trap, phonk, rage, plugg, g-funk, boom bap, lo-fi, hip hop, r&b, pop, house। जॉनर के नीचे की लाइन बताती है कि वह कैसा सुनाई देता है। एक ही जॉनर चुनो तो नीचे उसके स्टाइल आ जाते हैं: Jersey club, Detroit, Milwaukee, crunk (trap) - UK, New York, Chicago, Jersey, jerk drill (drill) - drift, Brazilian, Memphis (phonk) - pluggnB, dark plugg, jerk (plugg) - 90s g-funk (g-funk) - jazz rap (boom bap) - jazzhop (lo-fi) - modern West Coast, New Orleans bounce (hip hop) - neo soul, trap soul, new jack swing (r&b) - synth-pop, dance pop (pop) - deep, tech, afro house (house)। लाइब्रेरी में house की बीट्स pop के अंदर मिलती हैं।</td></tr>
<tr><td><b>{{Beat like a song}}</b></td><td>गाने का लिंक पेस्ट करो (YouTube, Spotify, Apple Music, Deezer या SoundCloud) या <b>{{Use a song file}}</b> दबाकर इस PC का कोई गाना चुनो: गाने के टेम्पो, की और फील वाली एक नई बीट। <b>{{Follow it closely}}</b> चालू करो तो वह गाने के कॉर्ड भी बजाती है और उसका ढांचा भी पकड़ती है (वर्स और हुक कहाँ आते हैं)। उसकी धुन कभी कॉपी नहीं होती। तुम्हारी मिक्सर सेटिंग्स नहीं लगतीं - फैसला गाना करता है। लिंक काम न करे तो कुछ नहीं बनता और ऐप गाना दूसरे तरीके से माँगता है।</td></tr>
<tr><td><b>{{Remix a song}}</b> <em class="b-exp">{{Experimental}}</em></td><td>गायक की आवाज़ वही रहती है; स्टूडियो गाने के अपने टेम्पो, कॉर्ड और ढांचे पर नया जॉनर बजाता है। एक बार में 3 जॉनर तक।</td></tr>
<tr><td><b>{{Swap instruments}}</b> <em class="b-exp">{{Experimental}}</em></td><td>गाने के ड्रम और आवाज़ वही रहते हैं; तुम्हारे चुने इंस्ट्रूमेंट उसके कॉर्ड और धुन दोबारा बजाते हैं।</td></tr>
<tr><td><b>{{Change my last beat}}</b></td><td>{{Another take}}, {{Make it better}}, या ज़्यादा डार्क / ज़्यादा ब्राइट / ज़्यादा बेस / कम बेस / बड़े हुक / खाली वर्स / दमदार ड्रम / चौड़ा / तेज़ / धीमा - कई एक साथ चुनो, और हर एक के लिए <b>कितना</b> ({{A little}}, {{Normal}}, {{A lot}})। एक से ज़्यादा बीट हो तो तुम चुनते हो कौन सी; लाइब्रेरी की किसी भी बीट पर जादू की छड़ी → <b>{{More control}}</b> उसी बीट के लिए यही पैनल खोलती है। <b>{{Open in the Mixer}}</b> बस एक क्लिक दूर है: वॉल्यूम, इंस्ट्रूमेंट या नई धुन। असली बीट हमेशा रखी जाती है। <b>{{Part by part}}</b> एक साथ कई चीज़ें बदलता है: ड्रम वही रखो, नई धुन लो, बेस को दूसरी आवाज़ दो (सुनने के लिए आवाज़ पर माउस ले जाओ) और एक झटपट बदलाव जोड़ो - सब एक ही नए वर्शन में, और जो रखा वह बिल्कुल पहले जैसा बजता है। बदलाव बीट के साथ रहता है: मिक्सर में खोलो या एक्सपोर्ट करो, वह अब भी उतनी ही डार्क है और हर हुक उतना ही बड़ा जितना तुमने बनाया।</td></tr>
<tr><td><b>{{Check a song}}</b></td><td>टीम तुम्हारी पिछली बीट का रिव्यू करती है, या YouTube के किसी गाने की जाँच करती है (जॉनर, टेम्पो, की, ढांचा)।</td></tr>
</table>`],

["words", "शब्दों का मतलब", `
<table class="g-t">
<tr><td><b>{{Hook}}</b></td><td>वह हिस्सा जो सबको याद रहता है और सब साथ गाते हैं। ज़्यादातर बीट्स में 2 या 3 बार आता है।</td></tr>
<tr><td><b>{{Verse}}</b></td><td>हुक के बीच का लंबा हिस्सा, जिसमें रैप या गाने की जगह होती है।</td></tr>
<tr><td><b>808</b></td><td>ट्रैप और ड्रिल का गहरा, लंबा बेस, जिसका नाम एक पुरानी ड्रम मशीन से आया। सुनने से ज़्यादा महसूस होता है - फ़ोन के छोटे स्पीकर इसे मुश्किल से बजा पाते हैं।</td></tr>
<tr><td><b>BPM</b></td><td>एक मिनट में कितनी बीट: यानी बीट कितनी तेज़ है। 75 धीमी है, 140 तेज़।</td></tr>
<tr><td><b>{{Key}}</b></td><td>धुन का मुख्य सुर और मिज़ाज, जैसे Am। छोटा m मतलब माइनर, जो अक्सर ज़्यादा डार्क लगता है; m न हो तो मेजर। गायक इसी से अपनी आवाज़ के हिसाब की बीट ढूँढते हैं।</td></tr>
<tr><td><b>Stems</b></td><td>बीट अलग-अलग फ़ाइलों में - ड्रम, बेस, धुन - ताकि तुम या कोई इंजीनियर खुद मिक्स कर सके।</td></tr>
<tr><td><b>Master</b></td><td>तैयार फ़ाइल: आखिरी कदम आवाज़ को बराबर करता है और उसे उस लाउडनेस पर लाता है जिस पर Spotify और YouTube बजाते हैं।</td></tr>
</table>`],

["how", "बीट कैसे बनती है", `
<ol><li><b>प्लान।</b> जॉनर का DNA (टेम्पो की रेंज, ड्रम पैटर्न, 808 का स्टाइल, कॉर्ड, इंस्ट्रूमेंट) और साथ में तुम्हारी मिक्सर सेटिंग्स और तुम्हारी पसंद। तुम्हारी पिछली बीट्स याद रहती हैं, इसलिए अगली में ढांचा, किट और कॉर्ड का सिलसिला अलग होता है।</li>
<li><b>कंपोज़र लिखता है</b>: कॉर्ड (जॉनर के अपने भंडार से, तुम्हारी पिछली बीट्स से अलग), उन्हीं कॉर्ड के लिए एक धुन, एक काउंटर धुन, बेस / 808 और ड्रम - हर 4 बार में कुछ बदलता है।</li>
<li><b>असली इंस्ट्रूमेंट इसे बजाते हैं</b>: मुफ़्त CC0 सैंपल लाइब्रेरी (Versilian, Karoryfer) और स्टूडियो के अपने सिंथ। टीम का <b>Session Player</b> हर हिस्सा वैसे बजाता है जैसे उस जॉनर में संगीतकार वह इंस्ट्रूमेंट बजाते हैं: स्ट्रिंग्स और फूँक वाले साज़ जुड़े हुए सुरों में (फूँक वाले साँस भी लेते हैं), गिटार के कॉर्ड स्ट्रम होते हैं और उसकी लाइनें हैमर-ऑन के साथ, कीज़ हल्के हाथ से लहराती हुई, g-funk की सीटी फिसलती हुई; ड्रिल, ट्रैप और पॉप ठीक ग्रिड पर, बूम बैप, लो-फाई, r&b और g-funk थोड़ा पीछे आराम से; और हर जॉनर का रंग उसके इंस्ट्रूमेंट पर। पियानो हार्मनी बदलते ही पैडल बदलता है (की छोड़ने की असली आवाज़ के साथ), स्ट्रिंग्स, फूँक वाले साज़ और आवाज़ें असली वादकों की तरह कुछ सेंट इधर-उधर रहती हैं, एक लेयर वाली आवाज़ में भी धीमा सुर तेज़ सुर से गहरा होता है, और रिकॉर्ड की हुई आवाज़ें मॉडल की हुई आवाज़ों से पहले आती हैं। मिक्सर में <b>{{Human feel}}</b> ({{Sound & feel}}) बजाने को ज़्यादा कसा या ज़्यादा ढीला करता है। रिपोर्ट में Session Player की लाइन बताती है कि बीट कैसे बजी। (यह जानकारी प्रोड्यूसरों और वादकों की अपनी गाइड से है - सोर्स <code>session_player.py</code> में रखे हैं।) <b>{{Producer}}</b> साथ-साथ काम करता है: धुन का हर हिस्सा उतना रखा जाता है जितना वह सच में सुनाई देता है, लो कट नीचे की जगह 808 और बेस के लिए छोड़ता है, और जहाँ मुख्य धुन गाती है वहाँ बाकी हिस्से हट जाते हैं। तुम्हारा चुना <b>मूड</b> संगीत को ही बदलता है: की, कॉर्ड, रफ़्तार, धुन और इंस्ट्रूमेंट, हमेशा जॉनर के अंदर। स्टूडियो के अपने मॉडल किए इंस्ट्रूमेंट (Rhodes, Wurlitzer, ऑर्गन, म्यूज़िक बॉक्स, सेलेस्टा, टॉय पियानो, क्वायर, अकॉर्डियन, हारमोनिका, स्टीलपैन, हैंडपैन) असली साज़ों के आवाज़ निकालने के तरीके से बने हैं - Rhodes तभी गुर्राता है जब ज़ोर से मारो। टीम कागज़ पर 16 ड्राफ्ट लिखती है और सिर्फ़ वही बजाती है जिस पर सब राज़ी हों ({{Best quality}} तीन बजाता है और सबसे अच्छा रखता है)। कई जॉनर माँगो तो इस बीट की मास्टरिंग के दौरान ही अगली बजने लगती है; हर बीट से पहले स्टूडियो देखता है कि PC कितना व्यस्त और ग्राफ़िक्स कार्ड कितना गर्म है, और ज़रूरत हो तो धीमा हो जाता है ({{Settings}} - {{Performance}} - {{~Light (older or busy PC)}} कभी दो काम साथ नहीं करता)।</li>
<li><b>अपने ड्रम</b>: हैट, शेकर, ओपन हैट, रिम, किक, स्नेयर और क्लैप सिर्फ़ इसी बीट के लिए बनते हैं - असली स्ट्रोक से या शुरू से - और स्टूडियो वही रखता है जो तुम्हारी पिछली 40 बीट्स से सबसे अलग हों। हैट हर बार अलग जगह से शुरू होते हैं। (रिपोर्ट बताती है कि ताल कौन रख रहा है।)</li>
<li><b>मिक्स और मास्टर</b>: हर इंस्ट्रूमेंट अलग से बैलेंस और EQ होता है (पूरा मिक्स कभी नहीं), निशाना जॉनर के असली रिकॉर्ड होते हैं - हर बीट एक असली गाने के बैलेंस पर, ताकि बीट्स रिकॉर्ड की तरह एक-दूसरे से अलग हों - फिर उस लेवल पर मास्टर होता है जिस पर Spotify और YouTube बजाते हैं (-14 LUFS, पीक -2 dB से नीचे)।</li>
<li><b>टीम सुनती है</b> और वह रिपोर्ट लिखती है जो तुम देखते हो (नीचे)।</li></ol>
<p><b>गाने का ढांचा:</b> करीब 3:30, या मिक्सर में सेट की लंबाई के आसपास (10:00 तक; 5:00 से ऊपर बिना हुक), हमेशा कुदरती हिस्सों के साथ, इंट्रो, वर्स और <b>2 या 3 हुक</b> (आधी-आधी बीट्स में)। पहला हुक 0:30 और 1:00 के बीच आता है। 2 हुक वाली बीट गायक या रैपर के लिए लंबा, खुला तीसरा वर्स छोड़ती है, और उसकी लेयर बदलती रहती हैं ताकि वह कभी रुकी न लगे। एक आवाज़ सिर्फ़ हुक की होती है, वर्स धीरे-धीरे भरते हैं, हर हुक तक अलग रास्ते से पहुँचा जाता है, और आखिरी कॉर्ड गूँजकर खत्म होता है। गाना कहाँ से शुरू करना है, यह फ़ाइल का नाम बताता है: <code>Trap_140BPM_Am_Hook1@45s_Hook2@115s.mp3</code>।</p>`],

["remix", "रीमिक्स (प्रायोगिक)", `
<p class="g-tip">सच कहें तो रीमिक्स प्रायोगिक हैं। तैयार गाने से निकाली आवाज़ कभी स्टूडियो की अकापेला जितनी साफ़ नहीं होती, और नए कॉर्ड हमेशा गायक के नीचे बिल्कुल सही नहीं बैठते - इसलिए नतीजा हर गाने में अलग होता है। Beat Lab का असली काम नई बीट्स हैं। रीमिक्स बेहतर करना चाहो तो कोड खुला है (MIT) - README देखो।</p>
<ul><li>गाना आवाज़, ड्रम, बेस और म्यूज़िक में बँटता है; आवाज़ साफ़ की जाती है ताकि पुराना म्यूज़िक न रिसे।</li>
<li>नई बीट गाने की अपनी ताल पर बनती है: टेम्पो 0.005 BPM तक नापा जाता है और ग्रिड किक और स्नेयर पर टिकता है, इसलिए रैप ताल में रहता है।</li>
<li>गाने का टेम्पो जॉनर से दूर हो (91 BPM का गाना ट्रैप में), तो जहाँ हो सके उसे हल्का तेज़ या धीमा किया जाता है (सुर वही रहता है), और प्रोड्यूसर बताता है कि कौन से जॉनर ज़्यादा जँचेंगे।</li>
<li>गाने का अपना कोरस ढूँढा जाता है (बोल से या जहाँ वह दोहराता है) और उसे हुक की तरह रखा जाता है।</li></ul>
<p class="g-tip">सबसे अच्छे नतीजे: साफ़ ताल वाले गाने, और गाने के टेम्पो के पास का जॉनर। असली ग्रूव चाहिए? {{Swap instruments}} इस्तेमाल करो।</p>
<p>आवाज़ और गाना अब भी उनके मालिकों के हैं: रीमिक्स या बदले इंस्ट्रूमेंट वाला गाना डालने या बेचने से पहले उनसे पूछो।</p>`],

["reviews", "रिव्यू कैसे निकलते हैं", `
<p>हर बीट को एक <b>फ़ैसला</b>, सात लोगों की एक <b>टीम</b> और एक ही नंबर मिलता है: <b>{{Beat Lab's own opinion}}</b>। यह एक प्रोग्राम की राय है, जो हमेशा बीट की सबसे कमज़ोर बात के साथ दिखती है; तुम्हारा स्कोर उससे अलग है, और फ़ैसला तुम्हारे कान करते हैं। पहले इसे पढ़ो - यह बनाने वाले की अपनी रेटिंग से सबसे ज़्यादा मिला (r = 0.82)।</p>
<h4>1. क्रिटिक का फ़ैसला ({{GOOD}} / {{WEAK}} / {{BAD}})</h4>
<p>वह बीट को नापता है - लाउडनेस, पीक, क्लिक, फेज़, स्टीरियो चौड़ाई, जॉनर के असली रिकॉर्ड के मुकाबले नीचे और ऊपर की आवाज़, हुक कितना उठता है, ग्रूव कितना टिका है - और एक AI सुनने वाले मॉडल से सुनता है: क्या यह तुम्हारे माँगे जॉनर जैसा लगता है (उस जॉनर के रेफ़रेंस गानों और तुम्हारे अपने उदाहरणों से मिलाकर)? हर कमी का एक वज़न है:</p>
<table class="g-t"><tr><td>2</td><td>गलत जॉनर ("NOT TRAP YET"), गंदला या पतला लो एंड</td></tr>
<tr><td>1</td><td>क्लिक या अटकन, तीखे टिक-टिक करते हैट, फेज़, लाउडनेस, न उठने वाले हुक, तुम्हारी ठुकराई बीट्स जैसा</td></tr>
<tr><td>½</td><td>छोटी बातें: तंग, ढीला या दबा हुआ, मिक्स रेफ़रेंस से अलग</td></tr></table>
<p><b>{{GOOD}}</b> = 1 से कम · <b>{{WEAK}}</b> = 1 से 2.5 · <b>{{BAD}}</b> = 3 या ज़्यादा, या जॉनर की गड़बड़ी के साथ कुछ और भी। क्रिटिक का स्कोर /10 = 10 - 1.5 × वज़न, अपने फ़ैसले की हद में ({{GOOD}} 8-10, {{WEAK}} 5-7, {{BAD}} 1-5)।</p>
<p class="g-tip">सुनने वाला मॉडल सैंपल वाले इंस्ट्रूमेंट को हर हाल में "साफ़ नहीं" कहता है, और उसका "ग्रूव" टाइमिंग नहीं सुन सकता (हमने जानबूझकर बैंड को ताल से बाहर बजाया और नंबर बढ़ गया) - इसलिए नई बीट्स में उसकी सफ़ाई, ड्रम पंच और ग्रूव के नंबर दिखते हैं पर कभी गिने नहीं जाते। टाइमिंग और गलत सुर बीट बजने से पहले सीधे नोट्स पर जाँचे जाते हैं। रीमिक्स में वे अब भी गिने जाते हैं (वहाँ सच में AI का धुंधलापन आ सकता है)।</p>
<h4>2. टीम (सात जज, हर एक 1-10)</h4>
<p>{{Producer}} (अरेंजमेंट, जॉनर का DNA) · {{Listener}} (असर है या नहीं, झुमाता है या नहीं) · {{Singer}} (आवाज़ की जगह) · {{Rapper}} (पॉकेट, फ़्लो का टेम्पो, हुक से पहले के बार) · DJ (इंट्रो, आउट्रो, ड्रॉप, टेम्पो की रेंज) · {{Engineer}} (मास्टर) · A&R (क्या बाहर चलेगी)। <b>{{Team verdict}}</b> इनका औसत है, और जो जज तुम्हारी तरह सुनता है उसका वज़न ज़्यादा है।</p>
<h4>3. {{Beat Lab's own opinion}} - बस एक नंबर</h4>
<p>½ × क्रिटिक का स्कोर + ½ × टीम का औसत, फिर: तीखे टिक-टिक करते हैट -1.5, हल्के टिक वाले हैट -0.5, और एक्सपर्ट की हर कमी पर -0.5 (ज़्यादातर हिस्सों में जॉनर का खास इंस्ट्रूमेंट नहीं, कोई हिस्सा रेफ़रेंस से भटकता है…)। {{BAD}} फ़ैसले पर ज़्यादा से ज़्यादा 5। ½ तक गोल किया जाता है। यह हमेशा एक सबसे कमज़ोर बात बताता है (या कहता है कि कोई बड़ी बात नहीं)।</p>
<h4>4. तुम्हारी पसंद और तुम्हारे कान</h4>
<ul><li><b>तुम्हारी मिक्सर सेटिंग्स कभी बीट के खिलाफ़ नहीं गिनी जातीं।</b> कम चौड़ाई, डार्क टोन, बिना हुक, बिना इंट्रो, अपना टेम्पो या लंबाई, तेज़ हैट, दूसरे इंस्ट्रूमेंट… मिक्सर में तुम्हारी पसंद के तौर पर दिखते हैं, गिने नहीं जाते।</li>
<li><b>जॉनर से बाहर की आवाज़ें भी तुम्हारी पसंद हैं।</b> स्टूडियो खुद उन्हें कभी नहीं चुनता, इसलिए उनसे नंबर नहीं कटते। रिव्यू इसकी जगह बताता है कि वे बीट को कहाँ ले जाती हैं - जैसे तुम्हारा ऊद बीट को ट्रैप से हटाकर पॉप की तरफ़ ले जाता है।</li>
<li><b>किसकी बात चलेगी, यह तुम्हारी रेटिंग तय करती है।</b> तुम्हारा हर 1-10 टीम का वज़न फिर से तय करता है: करीब 30 रेटिंग के बाद तुमसे अलग सोचने वाले जज बहुत कम गिने जाते हैं ({{Insights}} दिखाता है कि हर जज कितना मेल खाता है)।</li></ul>`],

["mixer", "मिक्सर", `
<h4>जॉनर सेटिंग्स - हर नई बीट के लिए तुम्हारी पसंद</h4>
<ul><li><b>{{All genres}}</b>, एक जॉनर, या उसका कोई स्टाइल (दूसरी लाइन)। जो ज़्यादा खास है वही चलता है: स्टाइल जॉनर से ऊपर, जॉनर "{{All genres}}" से ऊपर। House का अपना पेज है; pop की सेटिंग्स वहाँ नहीं पहुँचतीं। बिंदी बताती है कि तुमने क्या बदला।</li>
<li><b>{{Instruments}}</b>: क्लिक करने पर {{Normal}} → {{More}} → {{Always}} → {{Never}} → {{Less}} बदलता है; + {{Add}} चुनने की विंडो खोलता है (परिवार, फील, खोज) और कोई भी आवाज़ जोड़ता है; × हटाता है। सुनने के लिए इंस्ट्रूमेंट पर माउस ले जाओ (पास का छोटा वॉल्यूम 55% से शुरू होता है)।</li>
<li><b>{{Volumes}}</b>: हर हिस्सा तेज़, धीमा या म्यूट।</li>
<li><b>{{Beat rules}}</b>: हुक (0-4), वर्स की लंबाई, बीट की लंबाई (करीब - बीट उसी के पास रहती है; 5:00 से ऊपर बिना हुक), टेम्पो की रेंज, की, इंट्रो / आउट्रो / ब्रिज। हर "{{Default}}" अपनी वैल्यू दिखाता है।</li>
<li><b>{{Sound & feel}}</b>: स्केल, कॉर्ड, धुन कितनी घनी, स्विंग, ड्रम मोमेंट्स, पंच, हाई-हैट रोल, बीट स्किप, हुक से पहले का ठहराव, 808 की स्लाइड और ड्राइव, टोन, स्पेस, चौड़ाई, विनाइल, DJ टच। कौन क्या करता है, यह देखने के लिए ? पर माउस ले जाओ।</li>
<li><b>{{Producer character}}</b> ({{Sound & feel}} में): {{Minimal}}, {{Hard}}, {{Melodic}} या {{Old-school}}। यह स्टूडियो की पसंद को जॉनर की हद में एक तरफ़ झुकाता है। {{Off}} = जॉनर जैसा है वैसा। जो ग्रे है वह इस जॉनर पर नहीं जँचता; बटनों के नीचे की लाइन वजह बताती है। जो तुम खुद सेट करो वही हमेशा चलता है।</li>
<li><b>{{Drum variety}}</b> ({{Sound & feel}} में): हर बीट को अपने ड्रम मिलते हैं, और कोई दो हिट एक जैसे नहीं। {{Same}} = किट जैसी है वैसी; {{Wide}} = ज़्यादा फ़र्क। हर बीट की रिपोर्ट उसके ड्रम का मिज़ाज बताती है।</li>
<li><b>{{Room for a voice}}</b>: हर फ्रेज़ में धुन गायक या रैपर के लिए कितनी जगह छोड़े। {{Off}} = इंस्ट्रूमेंटल। <b>{{Timekeeper}}</b>: ताल कौन रखे - हाई-हैट, शेकर, ब्रश, टैम्बरीन या चुटकी। {{Default}} = हर बीट खुद चुनती है।</li>
<li><b>{{Extras}}</b> ({{Sound & feel}} में): वोकल चॉप्स, DJ स्क्रैच, काउबेल और ग्रूव परकशन - हर जॉनर के लिए {{Off}}, {{Less}}, {{Normal}} या {{More}}। वोकल चॉप्स तब तक बंद हैं जब तक तुम चालू न करो। ▶ नमूना बजाता है। <b>{{Edit a beat}}</b> में तैयार बीट के चॉप्स, स्क्रैच और काउबेल धीमे, तेज़ या बाहर किए जा सकते हैं।</li>
<li><b>{{~Restore our defaults (all genres)}}</b> स्टूडियो की अपनी पसंद वापस लाता है (यह अंदर ही बनी है, खो नहीं सकती)।</li></ul>
<h4>सेव की हुई सेटिंग्स - रखो और शेयर करो</h4>
<p><b>{{Save as…}}</b> तुम्हारी सेटिंग्स को नाम देकर <code>My Beats › Mixer Settings</code> में रखता है। <b>{{Load settings}}</b> उनमें से किसी पर भी ले जाता है (या {{Studio defaults}} पर); <b>{{Undo load}}</b> पहले वाली वापस लाता है। <b>{{Share}}</b> फ़ोल्डर खोलता है - फ़ाइल दोस्त को भेजो, वह <b>{{Import}}</b> दबाए। इंपोर्ट की हुई फ़ाइलें जाँची जाती हैं; खराब फ़ाइल कुछ बिगाड़ नहीं सकती।</p>
<h4>{{Edit a beat}}</h4>
<p>मिक्सर से बनी कोई बीट चुनो: वॉल्यूम बदलो, हिस्से म्यूट करो, इंस्ट्रूमेंट, ड्रम किट या 808 बदलो, या किसी एक हिस्से पर {{New melody}} दबाओ। <b>{{Notes}}</b> उस हिस्से के नोट दिखाता है: क्लिक से नोट जोड़ो, खींचकर हिलाओ या लंबाई बदलो, और सुनने के लिए {{Listen}} दबाओ। एक हुक में किया बदलाव सब हुक में जाता है। यह नई बीट के तौर पर सेव होता है (<code>…_mix.mp3</code>) - असली वैसी ही रहती है।</p>
<h4>{{My sounds}}</h4>
<p>साउंड एडिटर, तुम्हारे इंपोर्ट किए इंस्ट्रूमेंट, और कौन कहाँ बजता है - <b>आवाज़ें और इंस्ट्रूमेंट</b> देखो।</p>`],

["sounds", "आवाज़ें और इंस्ट्रूमेंट", `
<h4>80 से ज़्यादा इंस्ट्रूमेंट, सब इस्तेमाल के लिए मुफ़्त</h4>
<p>हर आवाज़ या तो स्टूडियो ने कोड से बनाई है (किसी की रिकॉर्डिंग नहीं), या मुफ़्त CC0 / पब्लिक डोमेन रिकॉर्डिंग है (VCSL, VSCO 2 CE, Karoryfer - CREDITS देखो)। ये लाइसेंस तुम्हें अपनी बनाई किसी भी चीज़ में ये आवाज़ें इस्तेमाल करने देते हैं, पैसे कमाने के लिए भी।</p>
<p>YouTube फिर भी गलती से बीट पर निशान लगा सकता है (<b>Content ID</b>), क्योंकि दूसरे प्रोड्यूसर भी यही मुफ़्त रिकॉर्डिंग इस्तेमाल करते हैं। ऐसे दावे का जवाब दे सकते हो: आवाज़ें CC0 हैं।</p>
<h4>चुनना और सुनना ({{Create}} + {{Mixer}})</h4>
<ul><li><b>परिवार</b>: {{Keys}}, {{Bells & mallets}}, {{Strings}}, {{Guitars & plucks}}, {{Brass & winds}}, {{Synths}}, {{Choir}}, {{World}} और {{Yours}}। <b>{{For {0}|trap}}</b> (तुम्हारा जॉनर) पहले उसी जॉनर की अपनी आवाज़ें दिखाता है।</li>
<li><b>फील</b>: {{Dark}}, {{Bright}}, {{Warm}}, {{Soft}}, {{Hard}}, {{Airy}} - एक क्लिक लिस्ट छाँट देता है। खोज से कोई भी नाम मिल जाता है।</li>
<li><b>माउस ले जाकर सुनो</b>: जॉनर के अंदर आवाज़ उसी जॉनर के टेम्पो और स्केल में छोटा सा फ्रेज़ बजाती है।</li>
<li><b>कटी लाइन</b> वाली आवाज़ जॉनर के बाहर की है: अब भी एक क्लिक दूर, बस उस पर तुम्हारी पसंद का निशान है। स्टूडियो इन्हें खुद कभी नहीं चुनता, इसलिए हर जॉनर की पहचान बनी रहती है।</li>
<li>कुछ आवाज़ें स्टूडियो किसी भी जॉनर में खुद नहीं चुनता - धातु जैसी गूँज वाली घंटियाँ (घंटी, ट्यूबलर बेल्स, हैंड चाइम्स), हार्पसीकॉर्ड और ट्रेमोलो स्ट्रिंग्स - और मॉडल किए नायलॉन गिटार की जगह रिकॉर्ड किया अकूस्टिक गिटार आता है। उनका नाम लो या मिक्सर में बढ़ाओ, तो वे बजेंगी।</li></ul>
<h4>{{My sounds}} ({{Mixer}})</h4>
<ul><li><b>{{Sound editor}}</b>: किसी भी आवाज़ से शुरू करो, {{Tone}}, {{Attack}}, {{Length}}, {{Octave}}, {{Width}}, {{Drive}}, {{Room}}, {{Vibrato}} और {{Level}} हिलाओ, {{Listen}} दबाओ, फिर <b>{{Save as new sound}}</b>। सिर्फ़ रेसिपी सेव होती है - छोटी सी, और शेयर की सेटिंग्स के साथ जाती है।</li>
<li><b>{{Import your own instrument or drum}}</b>: एक सुर की एक रिकॉर्डिंग (पूरे कीबोर्ड पर बजती है) या सुरों का एक फ़ोल्डर (सबसे अच्छा: हर सुर की एक फ़ाइल, नाम जैसे <code>C4.wav</code>)। हर फ़ाइल जाँची जाती है - उसका सुर, खामोशी, क्लिपिंग, सरसराहट, शुरू का क्लिक, ड्रम या शोर - और तुम्हें छोटी रिपोर्ट मिलती है। तुम्हारी फ़ाइलें इसी PC पर <code>samples\\_mine</code> में रहती हैं; कभी अपलोड नहीं होतीं।</li>
<li><b>तुम्हारी अपनी ड्रम फ़ाइलें</b>: फ़ाइल चुनो, देखो कौन सा ड्रम जला है (किक, स्नेयर, क्लैप, हाई-हैट, ओपन हैट या रिम) और {{Import}} दबाओ। एक फ़ाइल = एक हिट; एक ही ड्रम की 8 फ़ाइलें तक बारी-बारी बजती हैं। हिट से पहले की खामोशी काट दी जाती है और उसका लेवल स्टूडियो के ड्रम जितना होता है। लूप या गाना नहीं लिया जाता। इसके बाद यह तुम्हारे बाकी ड्रम जैसा ही चलता है: स्लाइडर, <b>{{Use it}}</b> और {{Edit a beat}}।</li>
<li><b>तुम्हारी पसंद, तुम्हारी ज़िम्मेदारी</b>: सिर्फ़ वही आवाज़ें लाओ जिन्हें इस्तेमाल करने का हक तुम्हें है। Beat Lab नहीं जाँचता कि आवाज़ कहाँ से आई, और उसकी ज़िम्मेदारी नहीं लेता।</li>
<li><b>{{Drums}}</b>: साउंड एडिटर में आवाज़ चुनते समय → <b>{{Drums}}</b> → किक, स्नेयर, क्लैप, हाई-हैट, ओपन हैट, रिम या 808, फिर एक किट। ड्रम के अपने स्लाइडर हैं - {{Pitch}}, {{Pitch drop}}, {{Tone}}, {{Body}}, {{Presence}}, {{Snap}}, {{Attack}}, {{Length}}, {{Drive}}, {{Room}}, {{Low cut}}, {{High cut}}, {{Hit variation}}, {{Level}} - और <b>{{Layer with}}</b> दूसरी किट का वही ड्रम मिलाता है (कितना, यह {{Layer mix}} तय करता है)। {{Listen}} इसे बाकी किट के साथ छोटे ग्रूव में बजाता है। तुम्हारा ड्रम किट वाले की जगह बजता है, बिल्कुल वैसा जैसा तुमने बनाया।</li>
<li><b>{{Play it in}} … {{Use it}}</b>: हर आवाज़ के नीचे जॉनर (या सारे), हिस्सा और कितनी बार चुनो - <b>{{Always}}</b> (तुम्हारी आवाज़ों का डिफ़ॉल्ट), {{More}}, {{Normal}} या {{Less}} - फिर <b>{{Use it}}</b> दबाओ। तब तक वहाँ लिखा रहता है कि आवाज़ अभी कहीं इस्तेमाल नहीं हो रही। कहाँ बजती है, यह ठीक नीचे दिखता है; × उसे वापस हटाता है।</li>
<li><b>{{Hear it in a beat}}</b>: तुम्हारी सबसे नई बीट को {{Edit a beat}} में खोलता है, आवाज़ पहले से लगी होती है - सुनने के लिए {{Make the new version}} दबाओ। {{Edit a beat}} में अपना कोई भी ड्रम किसी एक बीट में डाल या निकाल भी सकते हो।</li>
<li>तुम्हारी आवाज़ें <b>{{Create}}</b> में भी हैं ({{Choose instruments}} → {{Yours}}), और नाम से भी बुला सकते हो: "a pop beat with meaow"। हर नाम अलग होता है - नाम पहले से हो (या स्टूडियो के किसी इंस्ट्रूमेंट का हो) तो नंबर जुड़ जाता है।</li>
<li>प्रोड्यूसर का रिव्यू तुम्हारी आवाज़ों को तुम्हारी पसंद मानता है - उनकी वजह से कभी नंबर नहीं काटता, और बताता है अगर वे बीट को जॉनर से दूर ले जाएँ।</li>
<li><b>शेयर करना</b>: इंपोर्ट की आवाज़ें सिर्फ़ नाम से शेयर होती हैं (जिस दोस्त के पास फ़ाइल नहीं, उसे जॉनर की अपनी आवाज़ मिलती है और बताया जाता है कि कौन सी नहीं थी); एडिटर की आवाज़ें रेसिपी बनकर जाती हैं और दोस्त के PC पर फिर से बनती हैं। शेयर करने से पहले एक छोटा नोट दिखता है।</li>
<li>{{Remove}} इंपोर्ट की फ़ाइलों को <code>samples\\_mine\\_to_delete</code> में ले जाता है - कुछ डिलीट नहीं होता।</li></ul>`],

["pages", "बाकी पेज", `
<table class="g-t">
<tr><td><b>{{Library}}</b></td><td>तुम्हारी सारी बीट्स: चलाओ, नाम, जॉनर, स्टाइल या एल्बम से खोजो ( / ) ("g-funk", "gfunk" और "G Funk" सब चलते हैं), {{Beat Lab's own opinion}} या अपने स्कोर से क्रम लगाओ, एल्बम, रिपोर्ट खोलो, बीट बदलो (जादू की छड़ी), उसके फ़ोल्डर में देखो। <b>{{Write lyrics}}</b> (कलम): बीट का नया वर्शन तुम्हारे पहले लिखे बोलों के साथ खुलता है, और <b>{{Copy all}}</b> सब साथ ले जाता है। <b>{{Record your voice}}</b> (माइक): हेडफ़ोन लगाओ, {{Record}} दबाओ और बीट पर रैप करो या गाओ। फिर टाइमिंग वाले स्लाइडर से मिलाओ और गाना सेव करो। सब <code>My Beats › My Voice</code> में जाता है; बीट वैसी ही रहती है।</td></tr>
<tr><td><b>{{Ratings}}</b></td><td>बीट्स को 1-10 दो। तुम्हारा स्कोर ही सच है - टीम उसी से सधती है।</td></tr>
<tr><td><b>{{Insights}}</b></td><td>हर जॉनर के नंबर, टीम के मुकाबले तुम्हारी रेटिंग, और कौन सा जज कितना तुम्हारी तरह सुनता है।</td></tr>
<tr><td><b>{{Health}}</b></td><td>स्टूडियो की अपनी जाँचें (टूल, फ़ोल्डर, सैंपल, डिस्क) और एक सेल्फ़ टेस्ट। "{{Check the folder}}" बेकार पड़ी फ़ाइलें _to_delete में ले जाता है - जब तक तुम DELETE न लिखो, कुछ डिलीट नहीं होता।</td></tr>
<tr><td><b>{{Settings}}</b></td><td>भाषा (ऐप + Word रिपोर्ट), तुम्हारा निकनेम और एल्बम (MP3 टैग), प्रोड्यूसर टैग, बीट्स फ़ोल्डर, स्टेम्स, परफ़ॉर्मेंस, नोटिफ़िकेशन, थीम, AI ऐप जोड़ना। नया वर्शन आए तो "बनाओ" पेज पर दिखता है: <b>{{Update now}}</b> बताता है कि नया क्या है और पहले पूछता है। तुम्हारी बीट्स, आवाज़ें और सेटिंग्स वैसी ही रहती हैं।</td></tr>
</table>`],

["files", "तुम्हारी फ़ाइलें", `
<ul><li><b>My Beats</b>: 320 kbps की MP3, टैग में तुम्हारा नाम, टाइटल, जॉनर, BPM और की। रीमिक्स का नाम <code>Song_Genre_Remix.mp3</code> होता है।</li>
<li><b>Reports</b>: हर बीट की पूरी रिपोर्ट होती है (टेक्स्ट + Word, तुम्हारी भाषा में) - लाइब्रेरी से खोलो।</li>
<li><b>{{Export for your music program}}</b>: बीट पर एक्सपोर्ट बटन (बॉक्स से निकलता तीर), या मिक्सर में <b>{{Export}}</b>। FL Studio, Ableton, Logic और बाकी के लिए: हर इंस्ट्रूमेंट की एक WAV, MIDI नोट, तैयार बीट WAV में और मास्टरिंग से पहले का मिक्स, <code>My Beats › Pro Exports</code> में। सब कुछ बार 1 पर रखो और टेम्पो <code>Read me.txt</code> से लो। तुम्हारी बीट वैसी ही रहती है। MIDI में स्लाइड पिच बेंड में हैं (बेंड रेंज 24), परकशन अपने-अपने नोट पर और स्क्रैच अपने अलग ट्रैक पर।</li>
<li><b>{{To sell or send}}</b> (वही विंडो): तुम्हारे अपने टाइटल और कवर वाली MP3, बीट खरीदने वाले के लिए बिना प्रोड्यूसर टैग की कॉपी (MP3 और WAV), और साथ में एक ज़्यादा लाउड कॉपी। आम बीट (-14 LUFS) ही बेहतर मास्टर है: Spotify और YouTube लाउड गानों को वैसे भी धीमा कर देते हैं।</li>
<li><b>Stems</b> ({{Settings}}, शुरू में बंद): हर बीट की ड्रम / बेस / धुन वाली MP3 <code>My Beats › stems</code> में।</li>
<li><b>Mixer Settings</b>: तुम्हारी सेव की सेटिंग्स, शेयर के लिए तैयार।</li>
<li><b>अनइंस्टॉल</b> करने पर तुम्हारी बीट्स, अपनी आवाज़ें और पसंद बनी रहती हैं, जब तक तुम उन पर टिक न लगाओ।</li></ul>`],

["tips", "टिप्स और ट्रिक्स", `
<ul>
<li>किसी जॉनर में पाँच साफ़ रेटिंग (8 से 10, या 1 से 4) के बाद वहाँ की नई बीट्स थोड़ी उस तरफ़ झुकती हैं जो तुम्हें पसंद आया। बराबर अच्छे ड्राफ्ट में से वही बजता है जो तुम्हारी पसंद के पास हो। {{Settings}} में <b>{{Your ratings}}</b> से इसे बंद कर सकते हो या भुलवा सकते हो।</li>
<li>हर बीट को रेट करो - झटपट 4 या 8 भी चलेगा। करीब 30 रेटिंग के बाद टीम साफ़ तौर पर तुम्हारी पसंद के पास आ जाती है।</li>
<li>दिशा जल्दी पाने के लिए 3 जॉनर एक साथ बनाओ, फिर जो जीते उसकी 3 बीट्स।</li>
<li>चुनने से पहले इंस्ट्रूमेंट पर माउस ले जाओ - उनके नाम जानने की ज़रूरत नहीं।</li>
<li>लगभग सही, पर पूरी तरह नहीं? {{Change my last beat}} → {{Another take}} जॉनर और सेटिंग्स रखकर नई कंपोज़िशन बनाता है। "{{Make it better}}" सबसे अच्छी क्वालिटी का नया टेक है (टीम तीन ड्राफ्ट बजाकर सबसे अच्छा रखती है, इसलिए समय ज़्यादा लगता है)।</li>
<li>गाने या रैप के लिए {{Sound & feel}} में धुन को {{Sparse}} करो, और {{Beat rules}} में 2 हुक या लंबे वर्स चुनो।</li>
<li>हैट ज़्यादा टिक-टिक करते हैं? {{Volumes}} में {{Hi-hats}} कम करो, या {{Hi-hat rolls}} बंद करो।</li>
<li>हर बार बिल्कुल वही फील चाहिए? मिक्सर में सेव करो, फिर हर प्रोजेक्ट के लिए अपनी सेव की सेटिंग्स बदलते रहो।</li>
<li>रीमिक्स सबसे अच्छे तब लगते हैं जब जॉनर गाने के टेम्पो के पास हो - प्रोड्यूसर पहले ही बता देता है कि कौन से जॉनर जँचेंगे।</li>
<li>किसी पसंदीदा गाने पर लिख रहे हो? {{Beat like a song}} → {{Follow it closely}}: वही कॉर्ड, वही ढांचा, तो तुम्हारे वर्स और हुक वहीं आते हैं जहाँ तुम सोचते हो - बिल्कुल नई धुन के साथ।</li>
<li>फ़ाइल के नाम में हुक का समय है - अपना कोरस वहीं से शुरू करो।</li>
<li>PC व्यस्त है? {{Settings}} → {{Performance}} → {{~Balanced (mid-range PC)}}: स्टूडियो बची हुई ताकत लेता है, बाकी ऐप आराम से चलते हैं।</li>
<li>शॉर्टकट: Ctrl K कमांड, Space चलाओ (या जिस बटन पर हो उसे दबाओ), Tab अगले पर, ← → आगे-पीछे, / खोज, Ctrl 1-4 पेज।</li>
</ul>`],

["agents", "AI असिस्टेंट से चलवाओ", `
<p>इस PC पर किसी AI ऐप की चैट में माँगो, और बीट इस विंडो में आ जाती है। यह ज़रूरी नहीं: Beat Lab इसके बिना भी पूरा चलता है।</p>
<ol><li><b>{{Settings}} → {{Connect to an AI app}}</b> खोलो। Claude और LM Studio इस PC पर हों तो दिखते हैं। <b>{{Connect}}</b> दबाओ; पहले बताया जाता है कि क्या बदलेगा, और <b>{{Disconnect}}</b> सब वापस कर देता है।</li>
<li>उस AI ऐप को पूरी तरह बंद करो (घड़ी के पास वाले आइकन से भी) और फिर खोलो।</li>
<li>उससे कहो: <i>"Beat Lab में मेरे लिए एक डार्क ट्रैप बीट बनाओ, फिर बताओ टीम क्या सोचती है।"</i></li></ol>
<ul><li>वह बीट्स और रीमिक्स बना सकता है, रिपोर्ट पढ़ सकता है, एक हिस्सा, कई हिस्से या अकेले नोट बदल सकता है (हमेशा नई बीट के तौर पर सेव), तुम्हारी आवाज़ें इस्तेमाल कर सकता है और एक्सपोर्ट कर सकता है। वह कुछ डिलीट नहीं कर सकता।</li>
<li>उसकी रिक्वेस्ट तुम्हारी वाली लाइन में ही इंतज़ार करती हैं, और वह तुम्हारे काम तब तक नहीं रोकता जब तक तुम न कहो।</li>
<li>Beat Lab इसी PC पर रहता है। असिस्टेंट जो पढ़ता है (फ़ाइलों के नाम, रिपोर्ट), वह उस चैट की बाकी चीज़ों की तरह तुम्हारे AI ऐप को जाता है।</li>
<li>ChatGPT की वेबसाइट लिस्ट में नहीं है: कोई वेबसाइट तुम्हारे PC के प्रोग्राम तक सीधे नहीं पहुँच सकती।</li>
<li><b>MCP</b> वाला कोई और ऐप (Bionic, Cursor…)? Beat Lab के <b>studio</b> फ़ोल्डर में <b>connect_agents.bat</b> दिखाता है कि वहाँ क्या लिखना है।</li></ul>`],

["help", "अगर कुछ गड़बड़ हो जाए", `
<ul>
<li><b>"तैयार हो रहा है"</b>: इंजन लोड हो रहा है (पहली बार चालू होने पर सिंथ की आवाज़ें बनती हैं, एक-दो मिनट)। तुम जो भी बनाओगे, अपने आप शुरू हो जाएगा।</li>
<li><b>बहुत समय लग रहा है</b>: बार हर स्टेप दिखाता है; "रोको" अगले स्टेप पर काम रोककर अधूरी बीट मिटा देता है।</li>
<li><b>लिंक नहीं लिया जा रहा</b>: उसे YouTube के शेयर बटन से कॉपी करो। प्राइवेट या उम्र की पाबंदी वाले वीडियो डाउनलोड नहीं हो सकते।</li>
<li><b>माउस ले जाने पर आवाज़ नहीं आती</b>: इंस्ट्रूमेंट्स के पास वाला छोटा प्रीव्यू वॉल्यूम बढ़ाओ।</li>
<li><b>Discord पर दोस्तों को आवाज़ नहीं आती</b>: सिर्फ़ Beat Lab की विंडो शेयर करने पर Discord उसकी आवाज़ छोड़ देता है, क्योंकि Windows उसे एक अलग प्रोग्राम में चलाता है। इसकी जगह <b>पूरी स्क्रीन</b> आवाज़ के साथ शेयर करो।</li>
<li><b>कुछ खराब है</b>: हेल्थ → हेल्थ चेक चलाओ। फिर भी अटका है? Setup → Repair खोलो: ये हर स्टेप दोबारा जाँचता है और सिर्फ़ वही डाउनलोड करता है जो कम है।</li>
</ul>`],
],
es: [
["start", "Empieza aquí", `
<p>MooNxShaDoOW's Beat Lab escribe beats y los toca con instrumentos en tu PC: el audio se toca, no se genera. Una vez instalado, los beats nuevos no necesitan internet;
los links de canciones, los remixes y buscar una canción, sí. Con tres clics tienes un beat:</p>
<ol><li><b>Crear</b> - elige qué quieres hacer (un beat nuevo, un remix…), luego el género y lo demás que quieras.</li>
<li><b>Hazlo</b> - o <b>Sorpréndeme</b>, si no sabes qué elegir: toma un género que no salió en tus últimos beats. El beat se escribe, se toca, se mezcla y se revisa (unos minutos, más si no tienes tarjeta gráfica NVIDIA). ¿Está ocupado? Espera en la cola.</li>
<li><b>Escuchar y calificar</b> - en Biblioteca o Calificaciones, ponle del 1 al 10. Tus calificaciones le enseñan tu gusto al equipo.</li></ol>
<p class="g-tip">No hay que escribir nada: lo único que pegas es el link de una canción (hay un botón Pegar). YouTube es lo que mejor funciona;
si YouTube bloquea las descargas por unas horas, pega el link de esa misma canción en Spotify, Apple Music, Deezer o SoundCloud.
Un beat que debe seguir una canción nunca se cambia por un beat genérico del género: si no se puede obtener la canción, no se hace nada y te decimos por qué.</p>`],

["make", "Qué puede hacer", `
<table class="g-t">
<tr><td><b>{{New beat}}</b></td><td>Hasta 3 géneros a la vez (un beat de cada uno) o hasta 3 beats de un solo género. Agrega un mood, hasta 3 instrumentos, tempo y tonalidad, la duración (2:00 a 10:00) y cuántos coros (con más de 5:00 el beat va sin coros), "{{Hook early}}", "{{Best quality}}". 12 géneros: drill, trap, phonk, rage, plugg, g-funk, boom bap, lo-fi, hip hop, r&b, pop, house. Una línea debajo del género dice cómo suena. Elige un solo género y debajo salen sus estilos: Jersey club, Detroit, Milwaukee, crunk (trap) - UK, New York, Chicago, Jersey, jerk drill (drill) - drift, Brazilian, Memphis (phonk) - pluggnB, dark plugg, jerk (plugg) - 90s g-funk (g-funk) - jazz rap (boom bap) - jazzhop (lo-fi) - modern West Coast, New Orleans bounce (hip hop) - neo soul, trap soul, new jack swing (r&b) - synth-pop, dance pop (pop) - deep, tech, afro house (house). En la biblioteca, los beats de house están dentro de pop.</td></tr>
<tr><td><b>{{Beat like a song}}</b></td><td>Pega el link de una canción (YouTube, Spotify, Apple Music, Deezer o SoundCloud) o pulsa <b>{{Use a song file}}</b> y elige una canción de esta PC: un beat NUEVO con el tempo, la tonalidad y el feeling de la canción. Activa <b>{{Follow it closely}}</b> y también toca los acordes de la canción y sigue su estructura (dónde caen los versos y los coros). La melodía nunca se copia. Tus ajustes del mezclador quedan fuera: manda la canción. Si el link no sirve, no se hace nada y la app te pide la canción de otra forma.</td></tr>
<tr><td><b>{{Remix a song}}</b> <em class="b-exp">{{Experimental}}</em></td><td>La voz del cantante se queda; el estudio toca un género nuevo sobre el tempo, los acordes y la estructura de la canción. Hasta 3 géneros de una vez.</td></tr>
<tr><td><b>{{Swap instruments}}</b> <em class="b-exp">{{Experimental}}</em></td><td>Se quedan la batería y la voz de la canción; los instrumentos que elijas vuelven a tocar sus acordes y su melodía.</td></tr>
<tr><td><b>{{Change my last beat}}</b></td><td>{{Another take}}, {{Make it better}}, o más oscuro / más brillante / más bajo / menos bajo / coros más grandes / versos más vacíos / batería con más pegada / más ancho / más fuerte / más bajito: elige varios, y para cada uno <b>cuánto</b> ({{A little}}, {{Normal}}, {{A lot}}). Si tienes más de un beat, eliges cuál; la varita en cualquier beat de la biblioteca → <b>{{More control}}</b> abre el mismo panel para ese beat. <b>{{Open in the Mixer}}</b> está a un clic para volúmenes, instrumentos o una melodía nueva. El original siempre se guarda. <b>{{Part by part}}</b> cambia varias cosas a la vez: deja la batería, pide otra melodía, dale otro sonido al bajo (pasa el mouse por un sonido para oírlo) y suma un cambio rápido, todo en una sola versión nueva; lo que dejas se toca igual que antes. El cambio se queda con el beat: ábrelo en el mezclador o expórtalo y sigue más oscuro, con cada coro tan grande como lo hiciste.</td></tr>
<tr><td><b>{{Check a song}}</b></td><td>El equipo revisa tu último beat o investiga una canción de YouTube (género, tempo, tonalidad, estructura).</td></tr>
</table>`],

["words", "Qué significan las palabras", `
<table class="g-t">
<tr><td><b>{{Hook}}</b></td><td>La parte que todos recuerdan y cantan (el "hook"). Vuelve 2 o 3 veces en la mayoría de los beats.</td></tr>
<tr><td><b>{{Verse}}</b></td><td>La parte más larga entre los coros, con espacio para rapear o cantar.</td></tr>
<tr><td><b>808</b></td><td>El bajo profundo y largo del trap y el drill, con el nombre de una vieja caja de ritmos. Se siente más de lo que se oye: las bocinas pequeñas del celular casi no lo reproducen.</td></tr>
<tr><td><b>BPM</b></td><td>Pulsos por minuto: qué tan rápido va el beat. 75 es lento, 140 es rápido.</td></tr>
<tr><td><b>{{Key}}</b></td><td>La nota base y el ánimo de la melodía, por ejemplo Am. La m pequeña significa menor, que suele sonar más oscuro; sin ella, es mayor. Los cantantes la usan para encontrar un beat que le quede a su voz.</td></tr>
<tr><td><b>Stems</b></td><td>El beat en archivos separados (batería, bajo, melodía) para que tú o un ingeniero los mezclen.</td></tr>
<tr><td><b>Master</b></td><td>El archivo final: el último paso empareja el sonido y lo lleva al volumen con el que suenan Spotify y YouTube.</td></tr>
</table>`],

["how", "Cómo se hace un beat", `
<ol><li><b>El plan.</b> El ADN del género (su rango de tempo, patrón de batería, estilo del 808, acordes, instrumentos) más tus ajustes del mezclador y lo que elegiste. El estudio recuerda tus últimos beats, así que el siguiente usa otra forma, otro kit y otra progresión.</li>
<li><b>El compositor escribe</b> los acordes (del repertorio del género, lejos de tus últimos beats), una melodía hecha para esos acordes, una contramelodía, el bajo / 808 y la batería; cada 4 compases algo cambia.</li>
<li><b>Lo tocan instrumentos de verdad</b>: bibliotecas de samples gratis CC0 (Versilian, Karoryfer) y los sintetizadores del propio estudio. El <b>Session Player</b> del equipo toca cada parte como los músicos tocan ese instrumento en ese género: cuerdas y vientos ligados (los vientos respiran), acordes de guitarra rasgueados y líneas con hammer-ons, teclas arpegiadas con toque suave, el silbido g-funk deslizándose; drill, trap y pop justo en la cuadrícula, boom bap, lo-fi, r&b y g-funk un poco atrás; y el color de cada género en sus instrumentos. El piano cambia el pedal con la armonía (con el sonido real al soltar las teclas), cuerdas, vientos y voces se desvían unos cents como músicos reales, una nota suave es más oscura que una fuerte aunque el sonido tenga una sola capa, y los sonidos grabados van antes que los modelados. <b>{{Human feel}}</b> en el mezclador ({{Sound & feel}}) hace la ejecución más justa o más suelta. La línea del Session Player en el reporte dice cómo se tocó el beat. (Lo que sabe viene de guías de productores y músicos; las fuentes están en <code>session_player.py</code>.) El <b>{{Producer}}</b> trabaja a la par: cada parte melódica se coloca según qué tan fuerte suena de verdad, un corte de graves deja el fondo al 808 y al bajo, y las demás partes se apartan donde canta la melodía principal. El <b>mood</b> que eliges cambia la música misma: tonalidad, acordes, velocidad, melodía e instrumentos, siempre dentro del género. Los instrumentos modelados del estudio (Rhodes, Wurlitzer, órgano, caja de música, celesta, piano de juguete, coro, acordeón, armónica, steelpan, handpan) se construyen según cómo suenan los reales: un Rhodes solo gruñe si le pegas fuerte. El equipo escribe 16 borradores en papel y toca solo el que acuerdan ({{Best quality}} toca tres y se queda con el que mejor suena). Si pides varios géneros, el siguiente beat ya se está tocando mientras este se masteriza; antes de cada beat el estudio revisa qué tan ocupada está tu PC y qué tan caliente la tarjeta gráfica, y baja el ritmo si hace falta ({{Settings}} - {{Performance}} - {{~Light (older or busy PC)}} nunca hace dos cosas a la vez).</li>
<li><b>Su propia batería</b>: hi-hats, shaker, hi-hat abierto, aro, bombo, caja y palmada se hacen solo para este beat, de golpes reales o desde cero, y el estudio se queda con los que menos se parecen a tus últimos 40 beats. Los hi-hats entran cada vez en otro lugar. (El reporte dice qué lleva el pulso.)</li>
<li><b>La mezcla y el máster</b>: cada instrumento se nivela y ecualiza por separado (nunca la mezcla entera), apuntando a discos reales del género; cada beat sigue el balance de una sola canción real, para que los beats sean distintos entre sí como los discos. Luego se masteriza al nivel de Spotify y YouTube (-14 LUFS, picos por debajo de -2 dB).</li>
<li><b>El equipo escucha</b> y escribe el reporte que ves (más abajo).</li></ol>
<p><b>La forma de la canción:</b> unos 3:30, o cerca de la duración que pongas en el mezclador (hasta 10:00; con más de 5:00, sin coros), siempre con secciones naturales, intro, versos y <b>2 o 3 coros</b> (la mitad de los beats cada uno). El coro 1 cae entre 0:30 y 1:00. Un beat de 2 coros deja un verso 3 largo y abierto para cantar o rapear, y sus capas van rotando para que nunca se quede quieto. Un sonido es solo de los coros, los versos se van llenando, a cada coro se llega de otra forma y el último acorde se queda sonando. El nombre del archivo te dice dónde empezar a cantar: <code>Trap_140BPM_Am_Hook1@45s_Hook2@115s.mp3</code>.</p>`],

["remix", "Remixes (experimental)", `
<p class="g-tip">La verdad: los remixes son experimentales. Una voz separada de una canción terminada nunca queda tan limpia como un acapella de estudio, y los acordes nuevos no siempre encajan perfecto con el cantante, así que el resultado cambia de canción a canción. Lo principal del Beat Lab son los beats nuevos. Si quieres mejorar los remixes, el código es abierto (MIT): mira el README.</p>
<ul><li>La canción se separa en voz, batería, bajo y música; la voz se limpia para que no se cuele música vieja.</li>
<li>El beat nuevo se arma sobre los pulsos de la canción: su tempo se mide con precisión de 0.005 BPM y la cuadrícula se ajusta al bombo y la caja, así el rap sigue en su sitio.</li>
<li>Si el tempo de la canción está lejos del género (una canción de 91 BPM en trap), se acelera o frena un poco cuando se puede (sin cambiar el tono), y el productor te dice qué géneros le quedan mejor.</li>
<li>Se encuentra el coro de la canción (por la letra o por dónde se repite) y recibe el trato de coro.</li></ul>
<p class="g-tip">Mejores resultados: canciones con un ritmo claro y un género cercano a su tempo. ¿Quieres el groove original? Usa {{Swap instruments}}.</p>
<p>La voz y la canción siguen siendo de sus dueños: pregúntales antes de publicar o vender un remix o un cambio de instrumentos.</p>`],

["reviews", "Cómo se calculan las revisiones", `
<p>Cada beat recibe un <b>veredicto</b>, un <b>equipo</b> de siete y una sola nota: <b>{{Beat Lab's own opinion}}</b>. Es la opinión de un programa, siempre junto al punto más débil del beat; tu calificación va aparte, y deciden tus oídos. Léela primero: fue la que más coincidió con las calificaciones del creador (r = 0.82).</p>
<h4>1. El veredicto del crítico ({{GOOD}} / {{WEAK}} / {{BAD}})</h4>
<p>Mide el beat (volumen, picos, clics, fase, ancho estéreo, graves y agudos frente a discos reales del género, cuánto suben los coros, qué tan firme es el groove) y lo escucha con un modelo de escucha de IA: ¿suena al género que pediste (comparado con las canciones de referencia del género y tus propios ejemplos)? Cada problema tiene un peso:</p>
<table class="g-t"><tr><td>2</td><td>género equivocado ("NOT TRAP YET"), graves turbios o flacos</td></tr>
<tr><td>1</td><td>clics o fallas, hi-hats filosos que chasquean, fase, volumen, coros que no suben, parecido a los que rechazaste</td></tr>
<tr><td>½</td><td>notas pequeñas: estrecho, blando o apagado, mezcla distinta a las referencias</td></tr></table>
<p><b>{{GOOD}}</b> = menos de 1 · <b>{{WEAK}}</b> = 1 a 2.5 · <b>{{BAD}}</b> = 3 o más, o un problema de género más cualquier otro. La nota del crítico sobre 10 = 10 - 1.5 × el peso, dentro de su veredicto ({{GOOD}} 8-10, {{WEAK}} 5-7, {{BAD}} 1-5).</p>
<p class="g-tip">El modelo de escucha dice que los instrumentos sampleados "no están limpios" suenen como suenen, y su "groove" no oye el tiempo (tocamos la banda fuera de tiempo a propósito y el número subió), así que en beats nuevos sus números de claridad, pegada y groove se muestran pero nunca cuentan. El tiempo y las notas equivocadas se revisan en las propias notas, antes de tocar el beat. En los remixes sí cuentan (ahí puede haber manchas reales de IA).</p>
<h4>2. El equipo (siete jueces, 1-10 cada uno)</h4>
<p>{{Producer}} (arreglo, ADN del género) · {{Listener}} (si pega, si mueve) · {{Singer}} (espacio para una voz) · {{Rapper}} (pocket, tempo para el flow, compases antes del coro) · DJ (intro, outro, drops, rango de tempo) · {{Engineer}} (el máster) · A&R (si funcionaría allá afuera). El <b>{{Team verdict}}</b> es su promedio, con más peso para el juez que oye como tú.</p>
<h4>3. {{Beat Lab's own opinion}}: la única nota</h4>
<p>½ × la nota del crítico + ½ × el promedio del equipo, y luego: hi-hats filosos que chasquean -1.5, hi-hats con un leve clic -0.5, y -0.5 por cada hallazgo de los especialistas (falta un instrumento típico en casi todas las secciones, una sección se aleja de la referencia…). Un veredicto {{BAD}} la limita a 5. Se redondea a ½. Siempre nombra UN punto más débil (o dice que no hay ninguno importante).</p>
<h4>4. Tus elecciones y tus oídos</h4>
<ul><li><b>Tus ajustes del mezclador nunca cuentan en contra de un beat.</b> Estéreo estrecho, tono oscuro, sin coros, sin intro, tu propio tempo o duración, hi-hats más fuertes, otros instrumentos… aparecen como tu elección en el mezclador, sin contar.</li>
<li><b>Los sonidos de fuera del género también son tu elección.</b> El estudio nunca los elige solo, así que no quitan puntos. La revisión dice hacia dónde llevan el beat: por ejemplo, que tu oud lo aleja del trap y lo acerca al pop.</li>
<li><b>Tus calificaciones deciden quién importa.</b> Cada 1-10 que das vuelve a pesar al equipo: después de unas 30 calificaciones, los jueces que no coinciden contigo cuentan mucho menos ({{Insights}} muestra cuánto coincide cada uno).</li></ul>`],

["mixer", "El mezclador", `
<h4>Ajustes por género: tu gusto, para cada beat nuevo</h4>
<ul><li><b>{{All genres}}</b>, un género o uno de sus estilos (segunda fila). Gana lo más específico: estilo sobre género sobre "{{All genres}}". House tiene su propia página; los ajustes de pop no le llegan. Un punto marca lo que cambiaste.</li>
<li><b>{{Instruments}}</b>: haz clic para pasar por {{Normal}} → {{More}} → {{Always}} → {{Never}} → {{Less}}; + {{Add}} abre el selector (familias, feeling, búsqueda) y trae cualquier sonido; × lo quita. Pasa el mouse por un instrumento para oírlo (el volumen pequeño de al lado empieza en 55%).</li>
<li><b>{{Volumes}}</b>: cada parte más fuerte, más baja o en silencio.</li>
<li><b>{{Beat rules}}</b>: coros (0-4), duración de los versos, duración del beat (aproximada: el beat queda cerca; con más de 5:00 va sin coros), rango de tempo, tonalidad, intro / outro / puente. Cada "{{Default}}" muestra su valor.</li>
<li><b>{{Sound & feel}}</b>: escala, acordes, densidad de la melodía, swing, momentos de batería, pegada, redobles de hi-hat, cortes del beat, pausa antes del coro, slides y saturación del 808, tono, espacio, ancho, vinilo, toques de DJ. Pasa el mouse por el ? para ver qué hace cada uno.</li>
<li><b>{{Producer character}}</b> (en {{Sound & feel}}): {{Minimal}}, {{Hard}}, {{Melodic}} u {{Old-school}}. Inclina las decisiones del estudio hacia un lado, dentro de lo que permite el género. {{Off}} = el género tal cual. Si uno sale en gris, no le va a este género; la línea debajo de los botones dice por qué. Lo que tú pongas siempre gana.</li>
<li><b>{{Drum variety}}</b> (en {{Sound & feel}}): cada beat recibe su propia batería y no hay dos golpes iguales. {{Same}} = el kit tal como es; {{Wide}} = más diferencia. El reporte de cada beat dice su carácter de batería.</li>
<li><b>{{Room for a voice}}</b>: cuánto de cada frase deja libre la melodía para cantar o rapear. {{Off}} = un instrumental. <b>{{Timekeeper}}</b>: qué lleva el pulso: hi-hat, shaker, escobilla, pandereta o dedos. {{Default}} = cada beat elige el suyo.</li>
<li><b>{{Extras}}</b> (en {{Sound & feel}}): vocal chops, scratches de DJ, toques de cencerro y percusión de groove: {{Off}}, {{Less}}, {{Normal}} o {{More}}, por género. Los vocal chops están apagados hasta que los enciendas. ▶ toca un ejemplo. En <b>{{Edit a beat}}</b> puedes bajar, subir o quitar los chops, scratches y cencerro de un beat terminado.</li>
<li><b>{{~Restore our defaults (all genres)}}</b> trae de vuelta el gusto del estudio (viene integrado, no se puede perder).</li></ul>
<h4>Ajustes guardados: consérvalos y compártelos</h4>
<p><b>{{Save as…}}</b> guarda tus ajustes con un nombre en <code>My Beats › Mixer Settings</code>. <b>{{Load settings}}</b> cambia a cualquiera de ellos (o a {{Studio defaults}}); <b>{{Undo load}}</b> recupera lo que tenías. <b>{{Share}}</b> abre la carpeta: mándale el archivo a un amigo, que usa <b>{{Import}}</b>. Los archivos importados se revisan; uno malo no puede romper nada.</p>
<h4>{{Edit a beat}}</h4>
<p>Elige un beat hecho con el mezclador: cambia volúmenes, silencia partes, cambia un instrumento, la batería o el 808, o pulsa {{New melody}} en una parte. <b>{{Notes}}</b> muestra las notas de una parte: haz clic para agregar una, arrástrala para moverla o cambiar su duración, y pulsa {{Listen}} para oírla. Un cambio en un coro va a todos los coros. Se guarda como beat nuevo (<code>…_mix.mp3</code>); el original se queda.</p>
<h4>{{My sounds}}</h4>
<p>El editor de sonido, tus instrumentos importados y dónde toca cada uno: mira <b>Sonidos e instrumentos</b>.</p>`],

["sounds", "Sonidos e instrumentos", `
<h4>Más de 80 instrumentos, todos de uso libre</h4>
<p>Cada sonido lo hace el estudio con código (sin grabar a nadie) o es una grabación libre CC0 / de dominio público (VCSL, VSCO 2 CE, Karoryfer: mira CREDITS). Esas licencias te dejan usar los sonidos en todo lo que hagas, también por dinero.</p>
<p>YouTube puede marcar un beat por error (<b>Content ID</b>), porque otros productores usan las mismas grabaciones libres. Puedes responder a ese reclamo: los sonidos son CC0.</p>
<h4>Elegirlos y oírlos ({{Create}} + {{Mixer}})</h4>
<ul><li><b>Familias</b>: {{Keys}}, {{Bells & mallets}}, {{Strings}}, {{Guitars & plucks}}, {{Brass & winds}}, {{Synths}}, {{Choir}}, {{World}} y {{Yours}}. <b>{{For {0}|trap}}</b> (tu género) muestra primero los sonidos propios de ese género.</li>
<li><b>Feeling</b>: {{Dark}}, {{Bright}}, {{Warm}}, {{Soft}}, {{Hard}}, {{Airy}}: un clic filtra la lista. La búsqueda encuentra cualquier nombre.</li>
<li><b>Pasa el mouse para oír</b>: dentro de un género, el sonido toca una frase corta al tempo y en la escala de ese género.</li>
<li>Un sonido con borde <b>punteado</b> es de fuera del género: sigue a un clic, solo queda marcado como tu elección. El estudio nunca los elige solo, así cada género conserva su identidad.</li>
<li>Hay sonidos que el estudio nunca elige solo en ningún género: las campanas de timbre metálico (campana, campanas tubulares, campanillas de mano), el clavecín y las cuerdas en trémolo; y la guitarra de nailon modelada se cambia por la acústica grabada. Nómbralos o súbelos en el mezclador y suenan.</li></ul>
<h4>{{My sounds}} ({{Mixer}})</h4>
<ul><li><b>{{Sound editor}}</b>: parte de cualquier sonido, mueve {{Tone}}, {{Attack}}, {{Length}}, {{Octave}}, {{Width}}, {{Drive}}, {{Room}}, {{Vibrato}} y {{Level}}, pulsa {{Listen}} y luego <b>{{Save as new sound}}</b>. Solo se guarda la receta: es pequeña y viaja en los ajustes compartidos.</li>
<li><b>{{Import your own instrument or drum}}</b>: una grabación de una nota (se toca en todo el teclado) o una carpeta de notas (mejor: un archivo por nota, con nombre como <code>C4.wav</code>). Cada archivo se revisa (su nota, silencio, saturación, siseo, un clic al inicio, batería o ruido) y recibes un reporte corto. Tus archivos se quedan en esta PC en <code>samples\\_mine</code>; nunca se suben.</li>
<li><b>Tus propios archivos de batería</b>: elige el archivo, mira qué pieza está encendida (bombo, caja, palmada, hi-hat, hi-hat abierto o aro) y pulsa {{Import}}. Un archivo = un golpe; hasta 8 archivos de la misma pieza se turnan. Se corta el silencio antes del golpe y toma el nivel de la batería del estudio. Un loop o una canción se rechaza. Después funciona como cualquier otra pieza tuya: controles, <b>{{Use it}}</b> y {{Edit a beat}}.</li>
<li><b>Tu elección, tu responsabilidad</b>: importa solo sonidos que tengas derecho a usar. El Beat Lab no revisa de dónde viene un sonido ni se hace responsable de él.</li>
<li><b>{{Drums}}</b>: en el editor de sonido, al elegir un sonido → <b>{{Drums}}</b> → bombo, caja, palmada, hi-hat, hi-hat abierto, aro u 808, y luego un kit. La batería tiene sus propios controles ({{Pitch}}, {{Pitch drop}}, {{Tone}}, {{Body}}, {{Presence}}, {{Snap}}, {{Attack}}, {{Length}}, {{Drive}}, {{Room}}, {{Low cut}}, {{High cut}}, {{Hit variation}}, {{Level}}) y <b>{{Layer with}}</b> mezcla la misma pieza de un segundo kit ({{Layer mix}} decide cuánto). {{Listen}} la toca en un groove corto con el resto del kit. Tu pieza suena en lugar de la del kit, tal como la hiciste.</li>
<li><b>{{Play it in}} … {{Use it}}</b>: debajo de cada sonido elige el género (o todos), la parte y qué tan seguido: <b>{{Always}}</b> (lo normal para tus sonidos), {{More}}, {{Normal}} o {{Less}}; luego pulsa <b>{{Use it}}</b>. Hasta entonces dice que el sonido aún no se usa en ningún lado. Dónde suena se ve justo debajo; × lo quita.</li>
<li><b>{{Hear it in a beat}}</b>: abre tu beat más nuevo en {{Edit a beat}} con el sonido ya puesto; pulsa {{Make the new version}} para oírlo. En {{Edit a beat}} también puedes meter o sacar cualquiera de tus piezas de batería en un solo beat.</li>
<li>Tus sonidos también están en <b>{{Create}}</b> ({{Choose instruments}} → {{Yours}}), y puedes llamarlos por su nombre: "a pop beat with meaow". Cada nombre es único: si ya existe (o es un instrumento del estudio), recibe un número.</li>
<li>La revisión del productor cuenta tus sonidos como tu elección: nunca baja la nota por ellos y te avisa si alejan el beat de su género.</li>
<li><b>Compartir</b>: los sonidos importados se comparten solo por NOMBRE (un amigo sin el archivo recibe el sonido propio del género y se le dice cuál faltó); los del editor viajan como receta y se rearman en la PC de tu amigo. Antes de compartir sale una nota corta.</li>
<li>{{Remove}} mueve los archivos importados a <code>samples\\_mine\\_to_delete</code>; no se borra nada.</li></ul>`],

["pages", "Las demás páginas", `
<table class="g-t">
<tr><td><b>{{Library}}</b></td><td>Todos tus beats: reproduce, busca ( / ) por nombre, género, estilo o álbum ("g-funk", "gfunk" y "G Funk" funcionan), ordena por {{Beat Lab's own opinion}} o por tu calificación, álbumes, abre el reporte, cambia un beat (la varita), muéstralo en su carpeta. <b>{{Write lyrics}}</b> (el lápiz): una versión nueva de un beat se abre con la letra que ya escribiste, y <b>{{Copy all}}</b> se lleva todo. <b>{{Record your voice}}</b> (el micrófono): ponte audífonos, pulsa {{Record}} y rapea o canta sobre el beat. Luego ajústala con el control de tiempo y guarda la canción. Todo queda en <code>My Beats › My Voice</code>; el beat no cambia.</td></tr>
<tr><td><b>{{Ratings}}</b></td><td>Califica beats del 1 al 10. Tu calificación es la verdad: con ella se calibra el equipo.</td></tr>
<tr><td><b>{{Insights}}</b></td><td>Notas por género, tus calificaciones frente al equipo y qué tanto oye cada juez como tú.</td></tr>
<tr><td><b>{{Health}}</b></td><td>Las revisiones del estudio (herramientas, carpetas, samples, disco) y una autoprueba. "{{Check the folder}}" mueve los archivos sin uso a _to_delete; no se borra nada a menos que escribas DELETE.</td></tr>
<tr><td><b>{{Settings}}</b></td><td>Idioma (app + reportes de Word), tu apodo y álbum (etiquetas MP3), tag de productor, carpeta de beats, stems, rendimiento, notificaciones, tema, conectar una app de IA. Cuando sale una versión nueva, Crear la muestra: <b>{{Update now}}</b> te dice qué hay de nuevo y pregunta primero. Tus beats, sonidos y ajustes se quedan como están.</td></tr>
</table>`],

["files", "Tus archivos", `
<ul><li><b>My Beats</b>: MP3 de 320 kbps con tu nombre, título, género, BPM y tonalidad en las etiquetas. Los remixes se llaman <code>Song_Genre_Remix.mp3</code>.</li>
<li><b>Reports</b>: cada beat tiene un reporte completo (texto + Word, en tu idioma); ábrelo desde la biblioteca.</li>
<li><b>{{Export for your music program}}</b>: el botón de exportar en un beat (la flecha que sale de la caja), o <b>{{Export}}</b> en el mezclador. Para FL Studio, Ableton, Logic y otros: un WAV por instrumento, las notas MIDI, el beat terminado en WAV y la mezcla antes del mastering, en <code>My Beats › Pro Exports</code>. Pon todo en el compás 1 y ajusta el tempo que dice <code>Read me.txt</code>. Tu beat queda como está. El MIDI trae los slides como pitch bend (rango 24), la percusión en sus propias notas y los scratches en su propia pista.</li>
<li><b>{{To sell or send}}</b> (misma ventana): un MP3 con tu propio título y portada, una copia sin el tag de productor (MP3 y WAV) para quien compre el beat, y una copia más fuerte como extra. El beat normal (-14 LUFS) sigue siendo el mejor máster: Spotify y YouTube bajan las canciones fuertes de todos modos.</li>
<li><b>Stems</b> ({{Settings}}, apagado al inicio): MP3 de batería / bajo / melodía por beat en <code>My Beats › stems</code>.</li>
<li><b>Mixer Settings</b>: tus ajustes guardados, listos para compartir.</li>
<li><b>Desinstalar</b> conserva tus beats, tus sonidos y tu gusto, a menos que los marques.</li></ul>`],

["tips", "Trucos y consejos", `
<ul>
<li>Después de cinco calificaciones claras en un género (8 a 10, o 1 a 4), los beats nuevos de ese género se inclinan un poco hacia lo que te gustó. Entre borradores igual de buenos se toca el más cercano a tu gusto. En {{Settings}}, <b>{{Your ratings}}</b>, lo apagas o haces que lo olvide.</li>
<li>Califica todos los beats, aunque sea un 4 o un 8 rápido. El equipo se acerca bastante a tu gusto después de unas 30 calificaciones.</li>
<li>Haz 3 géneros a la vez para encontrar rápido una dirección, y luego 3 beats del que gane.</li>
<li>Pasa el mouse por los instrumentos antes de elegir: no hace falta saber sus nombres.</li>
<li>¿Casi, pero no? {{Change my last beat}} → {{Another take}} mantiene el género y los ajustes con una composición nueva. "{{Make it better}}" es una toma nueva en la mejor calidad (el equipo toca tres borradores y se queda con el mejor, por eso tarda más).</li>
<li>Para voces, pon la melodía en {{Sparse}} en {{Sound & feel}}, y elige 2 coros o versos más largos en {{Beat rules}}.</li>
<li>¿Los hi-hats chasquean mucho? Baja {{Hi-hats}} en {{Volumes}}, o apaga {{Hi-hat rolls}}.</li>
<li>¿Quieres exactamente el mismo feeling siempre? Guárdalo en el mezclador y cambia entre tus ajustes guardados según el proyecto.</li>
<li>Los remixes suenan mejor cuando el género está cerca del tempo de la canción; el aviso del productor te dice cuáles quedan bien.</li>
<li>¿Escribes sobre una canción que te encanta? {{Beat like a song}} → {{Follow it closely}}: los mismos acordes y la misma estructura, así tus versos y coros caen donde esperas, con una melodía totalmente nueva.</li>
<li>El nombre del archivo trae los tiempos de los coros: empieza ahí tu coro.</li>
<li>¿PC ocupada? {{Settings}} → {{Performance}} → {{~Balanced (mid-range PC)}}: el estudio usa lo que sobra y tus otras apps siguen fluidas.</li>
<li>Atajos: Ctrl K comandos, Espacio reproducir (o pulsar el botón donde estás), Tab al siguiente, ← → avanzar o retroceder, / buscar, Ctrl 1-4 páginas.</li>
</ul>`],

["agents", "Deja que lo use un asistente de IA", `
<p>Lo pides en el chat de una app de IA en esta PC y el beat aparece en esta ventana. Es opcional: el Beat Lab funciona completo sin eso.</p>
<ol><li>Abre <b>{{Settings}} → {{Connect to an AI app}}</b>. Muestra Claude y LM Studio si están en esta PC. Pulsa <b>{{Connect}}</b>; primero te dice qué cambia, y <b>{{Disconnect}}</b> lo deshace.</li>
<li>Cierra esa app de IA por completo (también en los iconos junto al reloj) y ábrela otra vez.</li>
<li>Pídele: <i>"Hazme un beat de trap oscuro en Beat Lab y luego dime qué opina el equipo."</i></li></ol>
<ul><li>Puede hacer beats y remixes, leer reportes, cambiar una parte, varias partes o notas sueltas (siempre guardado como beat nuevo), usar tus sonidos y exportar. No puede borrar nada.</li>
<li>Sus pedidos esperan en la misma cola que los tuyos, y no detiene tus trabajos a menos que se lo digas.</li>
<li>El Beat Lab se queda en esta PC. Lo que lee el asistente (nombres de archivos, reportes) va a la app de IA que usas, como todo lo demás en ese chat.</li>
<li>El sitio web de ChatGPT no está en la lista: un sitio web no puede llegar directamente a un programa en tu PC.</li>
<li>¿Otra app que use <b>MCP</b> (Bionic, Cursor…)? <b>connect_agents.bat</b> en la carpeta <b>studio</b> del Beat Lab muestra qué poner ahí.</li></ul>`],

["help", "Si algo sale mal", `
<ul>
<li><b>"Calentando"</b>: el motor está cargando (la primera vez crea los sonidos de sintetizador, uno o dos minutos). Lo que pidas arranca solo.</li>
<li><b>Está tardando mucho</b>: la barra muestra cada paso; Parar lo detiene en el siguiente paso y borra el beat sin terminar.</li>
<li><b>No acepta el link</b>: cópialo con el botón Compartir de YouTube. Los videos privados o con restricción de edad no se pueden descargar.</li>
<li><b>No suena al pasar el mouse</b>: sube el pequeño volumen de prueba que está junto a los instrumentos.</li>
<li><b>Tus amigos en Discord no lo oyen</b>: si compartes solo la ventana de Beat Lab, Discord deja fuera su sonido, porque Windows lo reproduce en un programa aparte. Comparte <b>toda la pantalla</b> con el sonido activado.</li>
<li><b>Algo no funciona</b>: Salud → Hacer revisión. ¿Sigue igual? Abre Setup → Repair: vuelve a revisar cada paso y descarga solo lo que falta.</li>
</ul>`],
],
fr: [
["start", "Commence ici", `
<p>MooNxShaDoOW's Beat Lab écrit des beats et les joue avec des instruments, sur ton PC : le son est joué, pas généré. Une fois installé, pas besoin d'internet pour les nouveaux beats ;
il en faut pour les liens de morceaux, les remixes et la recherche d'un morceau. Trois clics et tu as un beat :</p>
<ol><li><b>Créer</b> - choisis ce que tu veux faire (un nouveau beat, un remix…), puis le genre et tout ce qui te plaît d'autre.</li>
<li><b>C'est parti</b> - ou <b>Surprends-moi</b>, si tu ne sais pas quoi choisir : ça prend un genre absent de tes derniers beats. Le beat est écrit, joué, mixé et vérifié (quelques minutes, plus sans carte graphique NVIDIA). Déjà occupé ? Il attend dans la file.</li>
<li><b>Écouter et noter</b> - dans Bibliothèque ou Notes, mets-lui une note de 1 à 10. Tes notes apprennent tes goûts à l'équipe.</li></ol>
<p class="g-tip">Rien à taper : la seule chose que tu colles, c'est un lien de morceau (il y a un bouton Coller). YouTube marche le mieux ;
si YouTube bloque les téléchargements pendant quelques heures, colle plutôt le lien Spotify, Apple Music, Deezer ou SoundCloud du même morceau.
Un beat censé suivre un morceau n'est jamais remplacé par un beat générique du genre : si le morceau est impossible à récupérer, rien n'est créé et on te dit pourquoi.</p>`],

["make", "Ce que ça sait faire", `
<table class="g-t">
<tr><td><b>{{New beat}}</b></td><td>Jusqu'à 3 genres à la fois (un beat chacun), ou jusqu'à 3 beats d'un seul genre. Ajoute une ambiance, jusqu'à 3 instruments, un tempo et une tonalité, la durée (2:00 à 10:00) et le nombre de refrains (au-delà de 5:00, un beat se joue sans refrain), « {{Hook early}} », « {{Best quality}} ». 12 genres : drill, trap, phonk, rage, plugg, g-funk, boom bap, lo-fi, hip hop, r&b, pop, house. Une ligne sous le genre dit à quoi il ressemble. Choisis un seul genre et ses styles apparaissent dessous : Jersey club, Detroit, Milwaukee, crunk (trap) - UK, New York, Chicago, Jersey, jerk drill (drill) - drift, Brazilian, Memphis (phonk) - pluggnB, dark plugg, jerk (plugg) - 90s g-funk (g-funk) - jazz rap (boom bap) - jazzhop (lo-fi) - modern West Coast, New Orleans bounce (hip hop) - neo soul, trap soul, new jack swing (r&b) - synth-pop, dance pop (pop) - deep, tech, afro house (house). Dans la bibliothèque, les beats house sont rangés sous pop.</td></tr>
<tr><td><b>{{Beat like a song}}</b></td><td>Colle un lien de morceau (YouTube, Spotify, Apple Music, Deezer ou SoundCloud) ou clique sur <b>{{Use a song file}}</b> et choisis un morceau sur ce PC : un NOUVEAU beat avec le tempo, la tonalité et le feeling du morceau. Active <b>{{Follow it closely}}</b> et il joue aussi les accords du morceau et suit sa structure (où tombent les couplets et les refrains). Sa mélodie n'est jamais copiée. Tes réglages du mixeur sont laissés de côté - c'est le morceau qui décide. Si le lien ne marche pas, rien n'est créé et l'appli te demande le morceau autrement.</td></tr>
<tr><td><b>{{Remix a song}}</b> <em class="b-exp">{{Experimental}}</em></td><td>La voix du chanteur reste ; le studio joue un nouveau genre sur le tempo, les accords et la structure du morceau. Jusqu'à 3 genres d'un coup.</td></tr>
<tr><td><b>{{Swap instruments}}</b> <em class="b-exp">{{Experimental}}</em></td><td>La batterie et la voix du morceau restent ; les instruments que tu choisis rejouent ses accords et sa mélodie.</td></tr>
<tr><td><b>{{Change my last beat}}</b></td><td>{{Another take}}, {{Make it better}}, ou plus sombre / plus clair / plus de basses / moins de basses / refrains plus gros / couplets plus vides / batterie plus percutante / plus large / plus fort / moins fort - prends-en plusieurs, et pour chacun <b>à quel point</b> ({{A little}}, {{Normal}}, {{A lot}}). Avec plusieurs beats, tu choisis lequel ; la baguette sur n'importe quel beat de la bibliothèque → <b>{{More control}}</b> ouvre le même panneau pour ce beat. <b>{{Open in the Mixer}}</b> est à un clic, pour les volumes, les instruments ou une nouvelle mélodie. L'original est toujours gardé. <b>{{Part by part}}</b> change plusieurs choses à la fois : garde la batterie, prends une nouvelle mélodie, donne un autre son à la basse (survole un son pour l'entendre) et ajoute un changement rapide - tout dans une seule nouvelle version, et ce que tu gardes est joué exactement comme avant. Le changement reste avec le beat : ouvre-le dans le mixeur ou exporte-le, il est toujours plus sombre, avec chaque refrain aussi gros que tu l'as voulu.</td></tr>
<tr><td><b>{{Check a song}}</b></td><td>L'équipe donne son avis sur ton dernier beat, ou analyse un morceau YouTube (genre, tempo, tonalité, structure).</td></tr>
</table>`],

["words", "Ce que veulent dire les mots", `
<table class="g-t">
<tr><td><b>{{Hook}}</b></td><td>La partie que tout le monde retient et chante (le « hook »). Elle revient 2 ou 3 fois dans la plupart des beats.</td></tr>
<tr><td><b>{{Verse}}</b></td><td>La partie plus longue entre les refrains, avec de la place pour rapper ou chanter.</td></tr>
<tr><td><b>808</b></td><td>La basse profonde et longue de la trap et de la drill, qui porte le nom d'une vieille boîte à rythmes. On la sent plus qu'on ne l'entend - les petits haut-parleurs de téléphone la rendent à peine.</td></tr>
<tr><td><b>BPM</b></td><td>Battements par minute : la vitesse du beat. 75, c'est lent ; 140, c'est rapide.</td></tr>
<tr><td><b>{{Key}}</b></td><td>La note de base et l'humeur de la mélodie, par exemple Am. Le petit m veut dire mineur, souvent plus sombre ; sans lui, c'est majeur. Les chanteurs s'en servent pour trouver un beat adapté à leur voix.</td></tr>
<tr><td><b>Stems</b></td><td>Le beat en fichiers séparés - batterie, basse, mélodie - pour que toi ou un ingénieur du son puissiez les mixer.</td></tr>
<tr><td><b>Master</b></td><td>Le fichier fini : la dernière étape équilibre le son et l'amène au volume auquel Spotify et YouTube diffusent.</td></tr>
</table>`],

["how", "Comment un beat est fait", `
<ol><li><b>Le plan.</b> L'ADN du genre (sa plage de tempo, son rythme de batterie, son style de 808, ses accords, ses instruments), plus tes réglages du mixeur et ce que tu as choisi. Tes derniers beats sont gardés en mémoire : le suivant prend donc une autre forme, un autre kit et une autre suite d'accords.</li>
<li><b>Le compositeur écrit</b> les accords (tirés du répertoire du genre, loin de tes derniers beats), une mélodie faite pour ces accords, une contre-mélodie, la basse / 808 et la batterie - toutes les 4 mesures, quelque chose change.</li>
<li><b>De vrais instruments le jouent</b> : des banques de sons libres CC0 (Versilian, Karoryfer) et les synthés du studio. Le <b>Session Player</b> de l'équipe joue chaque partie comme les musiciens jouent cet instrument dans ce genre : cordes et vents legato (les vents respirent), accords de guitare grattés et lignes avec hammer-ons, claviers roulés au toucher léger, sifflet g-funk qui glisse ; drill, trap et pop pile sur la grille, boom bap, lo-fi, r&b et g-funk un peu en arrière ; et la couleur du genre sur ses instruments. Le piano change de pédale avec l'harmonie (avec le vrai bruit de relâchement des touches), les cordes, vents et voix sont décalés de quelques cents comme de vrais musiciens, une note douce est plus sombre qu'une note forte même sur un son à une seule couche, et les sons enregistrés passent avant les sons modélisés. <b>{{Human feel}}</b> dans le mixeur ({{Sound & feel}}) rend le jeu plus serré ou plus relâché. La ligne du Session Player dans le rapport dit comment le beat a été joué. (Ces connaissances viennent de guides de producteurs et de musiciens - les sources sont dans <code>session_player.py</code>.) Le <b>{{Producer}}</b> travaille à côté : chaque partie mélodique est placée selon le volume qu'on perçoit vraiment, un coupe-bas laisse le grave à la 808 et à la basse, et les autres parties s'écartent là où la mélodie principale chante. L'<b>ambiance</b> que tu choisis change la musique elle-même : tonalité, accords, vitesse, mélodie et instruments, toujours dans le genre. Les instruments modélisés du studio (Rhodes, Wurlitzer, orgue, boîte à musique, célesta, toy piano, chœur, accordéon, harmonica, steelpan, handpan) sont construits d'après la façon dont les vrais produisent leur son - un Rhodes ne grogne que si on le frappe fort. L'équipe écrit 16 brouillons sur papier et ne joue que celui sur lequel elle s'accorde ({{Best quality}} en joue trois et garde celui qui sonne le mieux). Si tu demandes plusieurs genres, le beat suivant se joue déjà pendant que celui-ci est masterisé ; avant chaque beat, le studio regarde si ton PC est occupé et si la carte graphique chauffe, et ralentit s'il le faut ({{Settings}} - {{Performance}} - {{~Light (older or busy PC)}} ne fait jamais deux choses à la fois).</li>
<li><b>Sa propre batterie</b> : charley, shaker, charley ouvert, rim, grosse caisse, caisse claire et clap sont faits pour ce seul beat - à partir de vrais coups ou de zéro - et le studio garde ceux qui ressemblent le moins à tes 40 derniers beats. Le charley entre chaque fois à un autre endroit. (Le rapport dit ce qui tient le rythme.)</li>
<li><b>Le mix et le master</b> : chaque instrument est équilibré et égalisé séparément (jamais le mix entier), en visant de vrais disques du genre - chaque beat suit l'équilibre d'un seul vrai morceau, pour que les beats diffèrent comme des disques - puis masterisé au niveau de Spotify et YouTube (-14 LUFS, crêtes sous -2 dB).</li>
<li><b>L'équipe écoute</b> et écrit le rapport que tu vois (plus bas).</li></ol>
<p><b>La forme du morceau :</b> environ 3:30, ou près de la durée réglée dans le mixeur (jusqu'à 10:00 ; sans refrain au-delà de 5:00), toujours avec des sections naturelles, une intro, des couplets et <b>2 ou 3 refrains</b> (la moitié des beats chacun). Le refrain 1 tombe entre 0:30 et 1:00. Un beat à 2 refrains laisse un long couplet 3 ouvert pour chanter ou rapper, et ses couches tournent pour qu'il ne reste jamais figé. Un son est réservé aux refrains, les couplets se remplissent peu à peu, chaque refrain est amené autrement, et le dernier accord résonne jusqu'au bout. Le nom du fichier te dit où commencer à chanter : <code>Trap_140BPM_Am_Hook1@45s_Hook2@115s.mp3</code>.</p>`],

["remix", "Remixes (expérimental)", `
<p class="g-tip">Franchement : les remixes sont expérimentaux. Une voix extraite d'un morceau fini n'est jamais aussi propre qu'une a cappella de studio, et les nouveaux accords ne tombent pas toujours parfaitement sous le chant - le résultat change donc d'un morceau à l'autre. Le cœur du Beat Lab, ce sont les nouveaux beats. Si tu veux améliorer les remixes, le code est ouvert (MIT) - voir le README.</p>
<ul><li>Le morceau est séparé en voix, batterie, basse et musique ; la voix est nettoyée pour que l'ancienne musique ne passe pas.</li>
<li>Le nouveau beat est construit sur les temps du morceau : son tempo est mesuré à 0,005 BPM près et la grille se cale sur la grosse caisse et la caisse claire, pour que le rap reste en place.</li>
<li>Si le tempo du morceau est loin du genre (un morceau à 91 BPM en trap), il est un peu accéléré ou ralenti (même hauteur) quand c'est possible, et le producteur te dit quels genres iraient mieux.</li>
<li>Le refrain du morceau est repéré (grâce aux paroles ou à ses répétitions) et traité comme un refrain.</li></ul>
<p class="g-tip">Le mieux : des morceaux au rythme clair, et un genre proche de leur tempo. Tu veux le groove d'origine ? Prends {{Swap instruments}}.</p>
<p>La voix et le morceau appartiennent toujours à leurs propriétaires : demande-leur avant de publier ou de vendre un remix ou un échange d'instruments.</p>`],

["reviews", "Comment les avis sont calculés", `
<p>Chaque beat reçoit un <b>verdict</b>, une <b>équipe</b> de sept et une seule note : <b>{{Beat Lab's own opinion}}</b>. C'est l'avis d'un programme, toujours affiché avec le point le plus faible du beat ; ta note à toi est à part, et ce sont tes oreilles qui décident. Lis-la en premier - c'est elle qui collait le mieux aux notes du créateur (r = 0,82).</p>
<h4>1. Le verdict du critique ({{GOOD}} / {{WEAK}} / {{BAD}})</h4>
<p>Il mesure le beat - volume, crêtes, clics, phase, largeur stéréo, grave et aigu comparés à de vrais disques du genre, à quel point les refrains montent, la stabilité du groove - et l'écoute avec un modèle d'écoute IA : est-ce que ça sonne comme le genre demandé (comparé aux morceaux de référence du genre et à tes propres exemples) ? Chaque problème a un poids :</p>
<table class="g-t"><tr><td>2</td><td>mauvais genre (« NOT TRAP YET »), grave brouillon ou maigre</td></tr>
<tr><td>1</td><td>clics ou accrocs, charley sec et cliquant, phase, volume, refrains qui ne montent pas, ressemblance avec tes beats rejetés</td></tr>
<tr><td>½</td><td>petites remarques : étroit, mou ou étouffé, mix différent des références</td></tr></table>
<p><b>{{GOOD}}</b> = moins de 1 · <b>{{WEAK}}</b> = 1 à 2,5 · <b>{{BAD}}</b> = 3 ou plus, ou un problème de genre plus autre chose. La note du critique sur 10 = 10 - 1,5 × le poids, dans les limites de son verdict ({{GOOD}} 8-10, {{WEAK}} 5-7, {{BAD}} 1-5).</p>
<p class="g-tip">Le modèle d'écoute juge les instruments samplés « pas propres » quel que soit leur son, et son « groove » n'entend pas le placement rythmique (on a fait jouer le groupe exprès à côté du temps, et le chiffre a monté) - pour les nouveaux beats, ses chiffres de clarté, de punch et de groove sont donc affichés mais jamais comptés. Le rythme et les fausses notes sont vérifiés sur les notes elles-mêmes, avant que le beat soit joué. Pour les remixes, ils comptent encore (l'IA peut vraiment y baver).</p>
<h4>2. L'équipe (sept juges, de 1 à 10 chacun)</h4>
<p>{{Producer}} (arrangement, ADN du genre) · {{Listener}} (est-ce que ça tape, est-ce que ça bouge) · {{Singer}} (place pour une voix) · {{Rapper}} (pocket, tempo du flow, mesures avant le refrain) · DJ (intro, outro, drops, plage de tempo) · {{Engineer}} (le master) · A&R (est-ce que ça marcherait dehors). <b>{{Team verdict}}</b> est leur moyenne, pondérée selon à quel point chaque juge entend comme toi.</p>
<h4>3. {{Beat Lab's own opinion}} - la seule note</h4>
<p>½ × la note du critique + ½ × la moyenne de l'équipe, puis : charley sec et cliquant -1,5, charley un peu cliquant -0,5, et -0,5 pour chaque remarque des spécialistes (un instrument typique absent de la plupart des sections, une section qui s'éloigne de la référence…). Un verdict {{BAD}} la plafonne à 5. Arrondi à ½. Elle cite toujours UN point le plus faible (ou dit qu'il n'y en a pas d'important).</p>
<h4>4. Tes choix et tes oreilles</h4>
<ul><li><b>Tes réglages du mixeur ne comptent jamais contre un beat.</b> Stéréo étroite, son sombre, sans refrain, sans intro, ton propre tempo ou ta durée, charley plus fort, autres instruments… sont affichés comme ton choix dans le mixeur, et pas comptés.</li>
<li><b>Les sons hors du genre sont aussi ton choix.</b> Le studio ne les prend jamais tout seul, donc ils ne coûtent aucun point. L'avis dit plutôt où ils emmènent le beat - par exemple que ton oud l'éloigne de la trap et le rapproche de la pop.</li>
<li><b>Tes notes décident de qui compte.</b> Chaque 1-10 que tu donnes repondère l'équipe : après une trentaine de notes, les juges en désaccord avec toi comptent bien moins ({{Insights}} montre l'accord de chaque juge).</li></ul>`],

["mixer", "Le mixeur", `
<h4>Réglages par genre - tes goûts, pour chaque nouveau beat</h4>
<ul><li><b>{{All genres}}</b>, un genre, ou un de ses styles (deuxième rangée). Le plus précis gagne : le style avant le genre avant « {{All genres}} ». House a sa propre page ; les réglages de pop ne s'y appliquent pas. Un point marque ce que tu as changé.</li>
<li><b>{{Instruments}}</b> : clique pour passer de {{Normal}} → {{More}} → {{Always}} → {{Never}} → {{Less}} ; + {{Add}} ouvre le choix (familles, feeling, recherche) et ajoute n'importe quel son ; × l'enlève. Survole un instrument pour l'entendre (le petit volume à côté commence à 55 %).</li>
<li><b>{{Volumes}}</b> : chaque partie plus forte, moins forte ou coupée.</li>
<li><b>{{Beat rules}}</b> : refrains (0-4), longueur des couplets, durée du beat (environ - il tombe tout près ; au-delà de 5:00, sans refrain), plage de tempo, tonalité, intro / outro / pont. Chaque « {{Default}} » montre sa valeur.</li>
<li><b>{{Sound & feel}}</b> : gamme, accords, densité de la mélodie, swing, moments de batterie, punch, roulements de charley, coupures du beat, silence avant le refrain, glissés et saturation de la 808, couleur, espace, largeur, vinyle, touches DJ. Survole le ? pour savoir ce que fait chacun.</li>
<li><b>{{Producer character}}</b> (dans {{Sound & feel}}) : {{Minimal}}, {{Hard}}, {{Melodic}} ou {{Old-school}}. Il oriente les choix du studio dans un sens, dans les limites du genre. {{Off}} = le genre tel quel. S'il est grisé, il ne va pas avec ce genre ; la ligne sous les boutons dit pourquoi. Ce que tu règles toi-même gagne toujours.</li>
<li><b>{{Drum variety}}</b> (dans {{Sound & feel}}) : chaque beat a sa propre batterie, et aucun coup n'est tout à fait pareil. {{Same}} = le kit exactement tel quel ; {{Wide}} = plus de différence. Le rapport de chaque beat donne son caractère de batterie.</li>
<li><b>{{Room for a voice}}</b> : la part de chaque phrase que la mélodie laisse à un chanteur ou un rappeur. {{Off}} = un instrumental. <b>{{Timekeeper}}</b> : ce qui tient le rythme - charley, shaker, balai, tambourin ou doigts. {{Default}} = chaque beat choisit le sien.</li>
<li><b>{{Extras}}</b> (dans {{Sound & feel}}) : vocal chops, scratchs DJ, petites cloches cowbell et percussions de groove - {{Off}}, {{Less}}, {{Normal}} ou {{More}}, par genre. Les vocal chops sont coupés tant que tu ne les actives pas. ▶ joue un exemple. Dans <b>{{Edit a beat}}</b>, tu peux baisser, monter ou enlever les chops, les scratchs et la cowbell d'un beat fini.</li>
<li><b>{{~Restore our defaults (all genres)}}</b> ramène les goûts du studio (intégrés, impossible de les perdre).</li></ul>
<h4>Réglages enregistrés - garde-les et partage-les</h4>
<p><b>{{Save as…}}</b> enregistre tes réglages sous un nom dans <code>My Beats › Mixer Settings</code>. <b>{{Load settings}}</b> passe à n'importe lequel d'entre eux (ou à {{Studio defaults}}) ; <b>{{Undo load}}</b> ramène ce que tu avais. <b>{{Share}}</b> ouvre le dossier - envoie le fichier à un ami, qui utilise <b>{{Import}}</b>. Les fichiers importés sont vérifiés ; un mauvais fichier ne peut rien casser.</p>
<h4>{{Edit a beat}}</h4>
<p>Choisis un beat fait avec le mixeur : change les volumes, coupe des parties, remplace un instrument, le kit ou la 808, ou clique sur {{New melody}} pour une partie. <b>{{Notes}}</b> montre les notes d'une partie : clique pour en ajouter une, glisse pour la déplacer ou changer sa longueur, et {{Listen}} pour l'entendre. Un changement dans un refrain vaut pour tous les refrains. C'est enregistré comme un nouveau beat (<code>…_mix.mp3</code>) - l'original reste.</p>
<h4>{{My sounds}}</h4>
<p>L'éditeur de son, tes instruments importés et où chacun joue - voir <b>Sons et instruments</b>.</p>`],

["sounds", "Sons et instruments", `
<h4>Plus de 80 instruments, tous libres d'utilisation</h4>
<p>Chaque son est soit fait par le studio avec du code (rien d'enregistré chez quelqu'un), soit un enregistrement libre CC0 / domaine public (VCSL, VSCO 2 CE, Karoryfer - voir CREDITS). Ces licences te laissent utiliser les sons dans tout ce que tu fais, même pour de l'argent.</p>
<p>YouTube peut quand même signaler un beat par erreur (<b>Content ID</b>), parce que d'autres producteurs utilisent les mêmes enregistrements libres. Tu peux répondre à ce genre de réclamation : les sons sont CC0.</p>
<h4>Les choisir et les écouter ({{Create}} + {{Mixer}})</h4>
<ul><li><b>Familles</b> : {{Keys}}, {{Bells & mallets}}, {{Strings}}, {{Guitars & plucks}}, {{Brass & winds}}, {{Synths}}, {{Choir}}, {{World}} et {{Yours}}. <b>{{For {0}|trap}}</b> (ton genre) montre d'abord les sons de ce genre.</li>
<li><b>Feeling</b> : {{Dark}}, {{Bright}}, {{Warm}}, {{Soft}}, {{Hard}}, {{Airy}} - un clic filtre la liste. La recherche trouve n'importe quel nom.</li>
<li><b>Survole pour écouter</b> : dans un genre, le son joue une courte phrase au tempo et dans la gamme de ce genre.</li>
<li>Un son en <b>pointillés</b> vient d'un autre genre : toujours à un clic, juste marqué comme ton choix. Le studio ne prend jamais ceux-là tout seul, comme ça chaque genre garde son identité.</li>
<li>Quelques sons ne sont jamais choisis par le studio, dans aucun genre - les cloches au son métallique (cloche, cloches tubulaires, carillons à main), le clavecin et les cordes en trémolo - et la guitare nylon modélisée est remplacée par la guitare acoustique enregistrée. Nomme-les ou monte-les dans le mixeur, et ils jouent.</li></ul>
<h4>{{My sounds}} ({{Mixer}})</h4>
<ul><li><b>{{Sound editor}}</b> : pars de n'importe quel son, bouge {{Tone}}, {{Attack}}, {{Length}}, {{Octave}}, {{Width}}, {{Drive}}, {{Room}}, {{Vibrato}} et {{Level}}, clique sur {{Listen}}, puis <b>{{Save as new sound}}</b>. Seule la recette est enregistrée - c'est petit, et ça voyage avec les réglages partagés.</li>
<li><b>{{Import your own instrument or drum}}</b> : l'enregistrement d'une note (jouée sur tout le clavier) ou un dossier de notes (le mieux : un fichier par note, nommé comme <code>C4.wav</code>). Chaque fichier est vérifié - sa note, le silence, la saturation, le souffle, un clic au début, batterie ou bruit - et tu reçois un court rapport. Tes fichiers restent sur ce PC dans <code>samples\\_mine</code> ; ils ne sont jamais envoyés en ligne.</li>
<li><b>Tes propres fichiers de batterie</b> : choisis le fichier, regarde quel élément est allumé (grosse caisse, caisse claire, clap, charley, charley ouvert ou rim) et clique sur {{Import}}. Un fichier = un coup ; jusqu'à 8 fichiers du même élément se relaient. Le silence avant le coup est coupé et il prend le niveau de la batterie du studio. Une boucle ou un morceau est refusé. Ensuite, ça marche comme tes autres éléments : curseurs, <b>{{Use it}}</b> et {{Edit a beat}}.</li>
<li><b>Ton choix, ta responsabilité</b> : n'importe que des sons que tu as le droit d'utiliser. Le Beat Lab ne vérifie pas d'où vient un son et n'en est pas responsable.</li>
<li><b>{{Drums}}</b> : dans l'éditeur de son, au choix du son → <b>{{Drums}}</b> → grosse caisse, caisse claire, clap, charley, charley ouvert, rim ou 808, puis un kit. La batterie a ses propres curseurs - {{Pitch}}, {{Pitch drop}}, {{Tone}}, {{Body}}, {{Presence}}, {{Snap}}, {{Attack}}, {{Length}}, {{Drive}}, {{Room}}, {{Low cut}}, {{High cut}}, {{Hit variation}}, {{Level}} - et <b>{{Layer with}}</b> ajoute le même élément d'un deuxième kit ({{Layer mix}} règle la dose). {{Listen}} le joue dans un petit groove avec le reste du kit. Ton élément joue à la place de celui du kit, exactement comme tu l'as fait.</li>
<li><b>{{Play it in}} … {{Use it}}</b> : sous chaque son, choisis le genre (ou tous), la partie et la fréquence - <b>{{Always}}</b> (par défaut pour tes propres sons), {{More}}, {{Normal}} ou {{Less}} - puis clique sur <b>{{Use it}}</b>. D'ici là, il est écrit que le son n'est pas encore utilisé. Où il joue s'affiche juste en dessous ; × l'enlève.</li>
<li><b>{{Hear it in a beat}}</b> : ouvre ton beat le plus récent dans {{Edit a beat}} avec le son déjà en place - clique sur {{Make the new version}} pour l'entendre. Dans {{Edit a beat}}, tu peux aussi mettre ou enlever n'importe lequel de tes éléments de batterie dans un seul beat.</li>
<li>Tes sons sont aussi dans <b>{{Create}}</b> ({{Choose instruments}} → {{Yours}}), et tu peux les appeler par leur nom : "a pop beat with meaow". Chaque nom est unique - s'il est pris (ou si c'est un instrument du studio), il reçoit un numéro.</li>
<li>L'avis du producteur compte tes sons comme ton choix - il ne baisse jamais la note pour eux, et te dit s'ils éloignent le beat de son genre.</li>
<li><b>Partage</b> : les sons importés sont partagés par leur NOM seulement (un ami sans le fichier entend le son du genre, et on lui dit lequel manquait) ; les sons de l'éditeur voyagent sous forme de recette et sont reconstruits sur son PC. Une petite note s'affiche avant de partager.</li>
<li>{{Remove}} déplace les fichiers importés vers <code>samples\\_mine\\_to_delete</code> - rien n'est supprimé.</li></ul>`],

["pages", "Les autres pages", `
<table class="g-t">
<tr><td><b>{{Library}}</b></td><td>Tous tes beats : lis, cherche ( / ) par nom, genre, style ou album (« g-funk », « gfunk » et « G Funk » marchent tous), trie par {{Beat Lab's own opinion}} ou par ta note, albums, ouvre le rapport, change un beat (la baguette), montre-le dans son dossier. <b>{{Write lyrics}}</b> (le stylo) : une nouvelle version d'un beat s'ouvre avec les paroles que tu as déjà écrites, et <b>{{Copy all}}</b> prend tout. <b>{{Record your voice}}</b> (le micro) : mets un casque, clique sur {{Record}} et rappe ou chante sur le beat. Ensuite, cale ta voix avec le curseur de décalage et enregistre le morceau. Tout arrive dans <code>My Beats › My Voice</code> ; le beat lui-même ne change pas.</td></tr>
<tr><td><b>{{Ratings}}</b></td><td>Note les beats de 1 à 10. Ta note est la vérité - c'est elle qui règle l'équipe.</td></tr>
<tr><td><b>{{Insights}}</b></td><td>Les notes par genre, tes notes face à l'équipe, et à quel point chaque juge entend comme toi.</td></tr>
<tr><td><b>{{Health}}</b></td><td>Les contrôles du studio (outils, dossiers, samples, disque) et un auto-test. « {{Check the folder}} » déplace les fichiers inutilisés dans _to_delete - rien n'est supprimé sauf si tu tapes DELETE.</td></tr>
<tr><td><b>{{Settings}}</b></td><td>La langue (appli + rapports Word), ton pseudo et ton album (tags MP3), le tag de producteur, le dossier des beats, les stems, les performances, les notifications, le thème, la connexion à une appli d'IA. Quand une nouvelle version sort, Créer l'affiche : <b>{{Update now}}</b> te dit ce qu'il y a de neuf et demande d'abord. Tes beats, tes sons et tes réglages ne bougent pas.</td></tr>
</table>`],

["files", "Tes fichiers", `
<ul><li><b>My Beats</b> : des MP3 à 320 kbps avec ton nom, le titre, le genre, le BPM et la tonalité dans les tags. Les remixes s'appellent <code>Song_Genre_Remix.mp3</code>.</li>
<li><b>Reports</b> : chaque beat a un rapport complet (texte + Word, dans ta langue) - ouvre-le depuis la bibliothèque.</li>
<li><b>{{Export for your music program}}</b> : le bouton d'export sur un beat (la flèche qui sort de la boîte), ou <b>{{Export}}</b> dans le mixeur. Pour FL Studio, Ableton, Logic et d'autres : un WAV par instrument, les notes MIDI, le beat fini en WAV et le mix avant mastering, dans <code>My Beats › Pro Exports</code>. Place tout à la mesure 1 et règle le tempo indiqué dans <code>Read me.txt</code>. Ton beat reste tel quel. Le MIDI contient les glissés en pitch bend (plage 24), les percussions sur leurs propres notes et les scratchs sur leur propre piste.</li>
<li><b>{{To sell or send}}</b> (même fenêtre) : un MP3 avec ton titre et ta pochette, une copie sans le tag de producteur (MP3 et WAV) pour la personne qui achète le beat, et une copie plus forte en bonus. Le beat normal (-14 LUFS) reste le meilleur master : Spotify et YouTube baissent de toute façon les morceaux trop forts.</li>
<li><b>Stems</b> ({{Settings}}, désactivé au départ) : des MP3 batterie / basse / mélodie par beat dans <code>My Beats › stems</code>.</li>
<li><b>Mixer Settings</b> : tes réglages enregistrés, prêts à partager.</li>
<li><b>La désinstallation</b> garde tes beats, tes sons et tes goûts, sauf si tu les coches.</li></ul>`],

["tips", "Trucs et astuces", `
<ul>
<li>Après cinq notes claires dans un genre (8 à 10, ou 1 à 4), les nouveaux beats y penchent un peu vers ce que tu as aimé. Entre des brouillons aussi bons, c'est le plus proche de tes goûts qui est joué. {{Settings}}, <b>{{Your ratings}}</b>, pour l'éteindre ou lui faire oublier.</li>
<li>Note chaque beat - même un 4 ou un 8 vite fait. L'équipe se rapproche nettement de tes goûts après une trentaine de notes.</li>
<li>Fais 3 genres à la fois pour trouver vite une direction, puis 3 beats du gagnant.</li>
<li>Survole les instruments avant de choisir - pas besoin de connaître leurs noms.</li>
<li>Presque, mais pas tout à fait ? {{Change my last beat}} → {{Another take}} garde le genre et les réglages avec une nouvelle composition. « {{Make it better}} » est une nouvelle prise en qualité maximale (l'équipe joue trois brouillons et garde le meilleur, donc c'est plus long).</li>
<li>Pour une voix, mets la mélodie sur {{Sparse}} dans {{Sound & feel}}, et choisis 2 refrains ou des couplets plus longs dans {{Beat rules}}.</li>
<li>Le charley clique trop ? Baisse {{Hi-hats}} dans {{Volumes}}, ou coupe {{Hi-hat rolls}}.</li>
<li>Tu veux exactement le même feeling à chaque fois ? Enregistre-le dans le mixeur, puis passe d'un réglage à l'autre selon le projet.</li>
<li>Les remixes sonnent mieux quand le genre est proche du tempo du morceau - l'avertissement du producteur te dit quels genres conviennent.</li>
<li>Tu écris sur un morceau que tu adores ? {{Beat like a song}} → {{Follow it closely}} : mêmes accords, même structure, donc tes couplets et tes refrains tombent où tu les attends - avec une mélodie toute neuve.</li>
<li>Le nom du fichier contient les moments des refrains - commence ton refrain là.</li>
<li>PC occupé ? {{Settings}} → {{Performance}} → {{~Balanced (mid-range PC)}} : le studio prend ce qui reste, tes autres applis restent fluides.</li>
<li>Raccourcis : Ctrl K commandes, Espace lecture (ou le bouton où tu es), Tab pour passer au suivant, ← → avancer/reculer, / recherche, Ctrl 1-4 pages.</li>
</ul>`],

["agents", "Laisse un assistant IA s'en servir", `
<p>Tu demandes dans le chat d'une appli d'IA sur ce PC, et le beat apparaît dans cette fenêtre. C'est facultatif : le Beat Lab marche entièrement sans.</p>
<ol><li>Ouvre <b>{{Settings}} → {{Connect to an AI app}}</b>. Claude et LM Studio s'y affichent s'ils sont sur ce PC. Clique sur <b>{{Connect}}</b> ; on te dit d'abord ce qui change, et <b>{{Disconnect}}</b> annule tout.</li>
<li>Ferme complètement cette appli d'IA (aussi depuis les icônes près de l'horloge) et rouvre-la.</li>
<li>Demande-lui : <i>« Fais-moi un beat trap sombre dans Beat Lab, puis dis-moi ce qu'en pense l'équipe. »</i></li></ol>
<ul><li>Il peut faire des beats et des remixes, lire les rapports, changer une partie, plusieurs parties ou des notes précises (toujours enregistré comme un nouveau beat), utiliser tes sons et exporter. Il ne peut rien supprimer.</li>
<li>Ses demandes attendent dans la même file que les tiennes, et il n'arrête pas tes tâches sauf si tu le lui dis.</li>
<li>Le Beat Lab reste sur ce PC. Ce que l'assistant lit (noms de fichiers, rapports) va à l'appli d'IA que tu utilises, comme tout le reste de ce chat.</li>
<li>Le site de ChatGPT n'est pas dans la liste : un site web ne peut pas atteindre directement un programme sur ton PC.</li>
<li>Une autre appli qui gère <b>MCP</b> (Bionic, Cursor…) ? <b>connect_agents.bat</b> dans le dossier <b>studio</b> du Beat Lab montre quoi y saisir.</li></ul>`],

["help", "Si quelque chose ne va pas", `
<ul>
<li><b>« Préchauffage »</b> : le moteur se charge (le premier démarrage crée les sons de synthé, une minute ou deux). Ce que tu demandes démarre tout seul.</li>
<li><b>C'est long</b> : la barre montre chaque étape ; Stop arrête tout à l'étape suivante et supprime le beat pas fini.</li>
<li><b>Le lien n'est pas accepté</b> : copie-le avec le bouton Partager de YouTube. Les vidéos privées ou avec limite d'âge ne peuvent pas être téléchargées.</li>
<li><b>Pas de son au survol</b> : monte le petit volume de l'aperçu à côté des instruments.</li>
<li><b>Tes amis sur Discord n'entendent rien</b>: si tu partages seulement la fenêtre de Beat Lab, Discord laisse son audio de côté, car Windows le joue dans un programme séparé. Partage plutôt <b>tout l'écran</b> avec le son activé.</li>
<li><b>Quelque chose ne marche plus</b> : Santé → Lancer le check. Toujours bloqué ? Ouvre Setup → Repair : ça revérifie chaque étape et ne télécharge que ce qui manque.</li>
</ul>`],
],
bn: [
["start", "এখান থেকে শুরু করো", `
<p>MooNxShaDoOW's Beat Lab তোমার পিসিতেই বিট লেখে আর ইনস্ট্রুমেন্টে বাজায় - অডিও বাজানো হয়, জেনারেট করা হয় না। একবার ইনস্টল হয়ে গেলে নতুন বিটের জন্য ইন্টারনেট লাগে না;
গানের লিংক, রিমিক্স আর গান খোঁজার জন্য লাগে। তিন ক্লিকেই বিট:</p>
<ol><li><b>বানাও</b> - কী করতে চাও বাছো (নতুন বিট, রিমিক্স…), তারপর জনরা আর যা যা তোমার ভালো লাগে।</li>
<li><b>বানাও</b> বাটনে চাপো - কী বাছবে বুঝতে না পারলে <b>চমকে দাও</b>: এটা এমন একটা জনরা নেয় যা তোমার শেষ বিটগুলোতে ছিল না। বিট লেখা, বাজানো, মিক্স আর যাচাই করা হয় (কয়েক মিনিট, NVIDIA গ্রাফিক্স কার্ড না থাকলে আরও বেশি)। এখন ব্যস্ত? তাহলে বিটটা লাইনে অপেক্ষা করবে।</li>
<li><b>শোনো আর রেটিং দাও</b> - লাইব্রেরি বা রেটিং পেজে 1-10 দাও। তোমার রেটিং থেকেই টিম তোমার পছন্দ শেখে।</li></ol>
<p class="g-tip">কিছু টাইপ করতে হয় না: পেস্ট করতে হয় শুধু গানের লিংক (পেস্ট বাটন আছে)। YouTube সবচেয়ে ভালো কাজ করে;
YouTube কয়েক ঘণ্টার জন্য ডাউনলোড আটকে দিলে একই গানের Spotify, Apple Music, Deezer বা SoundCloud লিংক পেস্ট করো।
যে বিট কোনো গান ধরে বানানোর কথা, তার বদলে কখনও জনরার সাধারণ বিট দেওয়া হয় না - গানটা আনা না গেলে কিছুই বানানো হয় না, আর কারণটা তোমাকে জানানো হয়।</p>`],

["make", "এটা কী কী বানাতে পারে", `
<table class="g-t">
<tr><td><b>{{New beat}}</b></td><td>একসাথে ৩টা পর্যন্ত জনরা (প্রতিটার একটা বিট), বা এক জনরার ৩টা পর্যন্ত বিট। সাথে মুড, ৩টা পর্যন্ত ইনস্ট্রুমেন্ট, টেম্পো আর কি, দৈর্ঘ্য (2:00 থেকে 10:00) আর হুকের সংখ্যা বাছো (5:00-এর বেশি লম্বা বিট হুক ছাড়া বাজে), "{{Hook early}}", "{{Best quality}}"। 12টা জনরা: drill, trap, phonk, rage, plugg, g-funk, boom bap, lo-fi, hip hop, r&b, pop, house। জনরার নিচের লাইনটা বলে সেটা শুনতে কেমন। একটাই জনরা বাছলে নিচে তার স্টাইলগুলো আসে: Jersey club, Detroit, Milwaukee, crunk (trap) - UK, New York, Chicago, Jersey, jerk drill (drill) - drift, Brazilian, Memphis (phonk) - pluggnB, dark plugg, jerk (plugg) - 90s g-funk (g-funk) - jazz rap (boom bap) - jazzhop (lo-fi) - modern West Coast, New Orleans bounce (hip hop) - neo soul, trap soul, new jack swing (r&b) - synth-pop, dance pop (pop) - deep, tech, afro house (house)। লাইব্রেরিতে house বিটগুলো pop-এর মধ্যে থাকে।</td></tr>
<tr><td><b>{{Beat like a song}}</b></td><td>গানের লিংক পেস্ট করো (YouTube, Spotify, Apple Music, Deezer বা SoundCloud) বা <b>{{Use a song file}}</b> চেপে এই PC-র একটা গান বাছো: গানটার টেম্পো, কি আর ফিল নিয়ে একটা নতুন বিট। <b>{{Follow it closely}}</b> চালু করলে গানের কর্ডও বাজায় আর গঠনও মেনে চলে (ভার্স আর হুক কোথায় আসে)। সুর কখনও কপি হয় না। তোমার মিক্সারের সেটিংস লাগে না - গানটাই ঠিক করে। লিংক কাজ না করলে কিছুই বানানো হয় না, অ্যাপ অন্যভাবে গানটা চায়।</td></tr>
<tr><td><b>{{Remix a song}}</b> <em class="b-exp">{{Experimental}}</em></td><td>গায়কের গলা থেকে যায়; স্টুডিও গানটার নিজের টেম্পো, কর্ড আর গঠনের উপর নতুন জনরা বাজায়। একবারে ৩টা পর্যন্ত জনরা।</td></tr>
<tr><td><b>{{Swap instruments}}</b> <em class="b-exp">{{Experimental}}</em></td><td>গানের ড্রাম আর গলা থেকে যায়; তোমার বাছা ইনস্ট্রুমেন্ট তার কর্ড আর সুর আবার বাজায়।</td></tr>
<tr><td><b>{{Change my last beat}}</b></td><td>{{Another take}}, {{Make it better}}, বা আরও ডার্ক / আরও ব্রাইট / বেশি বেস / কম বেস / বড় হুক / ফাঁকা ভার্স / জোরালো ড্রাম / চওড়া / জোরে / আস্তে - একসাথে কয়েকটা বাছো, আর প্রতিটার জন্য <b>কতটা</b> ({{A little}}, {{Normal}}, {{A lot}})। একাধিক বিট থাকলে কোনটা, তুমি বাছো; লাইব্রেরির যেকোনো বিটে জাদুর কাঠি → <b>{{More control}}</b> সেই বিটের জন্য একই প্যানেল খোলে। <b>{{Open in the Mixer}}</b> এক ক্লিক দূরে: ভলিউম, ইনস্ট্রুমেন্ট বা নতুন সুর। আসলটা সবসময় রাখা হয়। <b>{{Part by part}}</b> একসাথে কয়েকটা জিনিস বদলায়: ড্রাম রাখো, নতুন সুর নাও, বেসে অন্য সাউন্ড দাও (শুনতে সাউন্ডের উপর মাউস রাখো), আর একটা চটজলদি বদল যোগ করো - সব একটাই নতুন ভার্সনে, আর যা রাখলে তা হুবহু আগের মতো বাজে। বদলটা বিটের সাথেই থাকে: মিক্সারে খোলো বা এক্সপোর্ট করো, তখনও ততটাই ডার্ক, আর প্রতিটা হুক ততটাই বড় যতটা তুমি করেছ।</td></tr>
<tr><td><b>{{Check a song}}</b></td><td>টিম তোমার শেষ বিটের রিভিউ করে, বা YouTube-এর কোনো গান খুঁটিয়ে দেখে (জনরা, টেম্পো, কি, গঠন)।</td></tr>
</table>`],

["words", "শব্দগুলোর মানে", `
<table class="g-t">
<tr><td><b>{{Hook}}</b></td><td>যে অংশটা সবার মনে থাকে আর সবাই একসাথে গায়। বেশিরভাগ বিটে ২ বা ৩ বার আসে।</td></tr>
<tr><td><b>{{Verse}}</b></td><td>হুকগুলোর মাঝের লম্বা অংশ, যেখানে র‍্যাপ বা গানের জায়গা থাকে।</td></tr>
<tr><td><b>808</b></td><td>ট্র্যাপ আর ড্রিলের গভীর, লম্বা বেস, নামটা এসেছে একটা পুরোনো ড্রাম মেশিন থেকে। শোনার চেয়ে বেশি টের পাওয়া যায় - ফোনের ছোট স্পিকার এটা প্রায় বাজাতেই পারে না।</td></tr>
<tr><td><b>BPM</b></td><td>মিনিটে কত বিট: মানে বিটটা কত দ্রুত। 75 ধীর, 140 দ্রুত।</td></tr>
<tr><td><b>{{Key}}</b></td><td>সুরের মূল নোট আর মেজাজ, যেমন Am। ছোট m মানে মাইনর, যা প্রায়ই বেশি ডার্ক শোনায়; m না থাকলে মেজর। গায়করা এটা দিয়ে নিজের গলার সাথে মানানসই বিট খোঁজে।</td></tr>
<tr><td><b>Stems</b></td><td>বিটটা আলাদা আলাদা ফাইলে - ড্রাম, বেস, সুর - যাতে তুমি বা কোনো ইঞ্জিনিয়ার নিজে মিক্স করতে পারো।</td></tr>
<tr><td><b>Master</b></td><td>তৈরি ফাইল: শেষ ধাপটা সাউন্ড সমান করে আর Spotify ও YouTube যে জোরে বাজায় সেখানে নিয়ে যায়।</td></tr>
</table>`],

["how", "একটা বিট কীভাবে তৈরি হয়", `
<ol><li><b>প্ল্যান।</b> জনরার DNA (টেম্পোর সীমা, ড্রাম প্যাটার্ন, 808-এর স্টাইল, কর্ড, ইনস্ট্রুমেন্ট), সাথে তোমার মিক্সারের সেটিংস আর যা বেছেছ। তোমার শেষ বিটগুলো মনে রাখা হয়, তাই পরেরটায় গঠন, কিট আর কর্ডের ধারা আলাদা হয়।</li>
<li><b>কম্পোজার লেখে</b>: কর্ড (জনরার নিজের ভাণ্ডার থেকে, তোমার শেষ বিটগুলোর চেয়ে আলাদা), সেই কর্ডের জন্যই একটা সুর, একটা কাউন্টার সুর, বেস / 808 আর ড্রাম - প্রতি ৪ বারে কিছু একটা বদলায়।</li>
<li><b>আসল ইনস্ট্রুমেন্ট এটা বাজায়</b>: ফ্রি CC0 স্যাম্পল লাইব্রেরি (Versilian, Karoryfer) আর স্টুডিওর নিজের সিন্থ। টিমের <b>Session Player</b> প্রতিটা অংশ সেভাবে বাজায় যেভাবে সেই জনরায় শিল্পীরা সেই ইনস্ট্রুমেন্ট বাজায়: স্ট্রিংস আর ফুঁ-দেওয়া বাজনা টানা সুরে (ফুঁ-দেওয়াগুলো শ্বাসও নেয়), গিটারের কর্ড স্ট্রাম করে আর লাইনগুলো হ্যামার-অন দিয়ে, কি হালকা হাতে গড়িয়ে, g-funk-এর শিস পিছলে; ড্রিল, ট্র্যাপ আর পপ একদম গ্রিডে, বুম ব্যাপ, লো-ফাই, r&b আর g-funk একটু পিছনে আয়েশ করে; আর প্রতিটা জনরার রং তার ইনস্ট্রুমেন্টে। পিয়ানো হারমনি বদলালে প্যাডেল বদলায় (কি ছাড়ার আসল শব্দসহ), স্ট্রিংস, ফুঁ-দেওয়া বাজনা আর গলা আসল শিল্পীদের মতো কয়েক সেন্ট এদিক-ওদিক থাকে, এক লেয়ারের সাউন্ডেও আস্তে নোট জোরে নোটের চেয়ে গাঢ়, আর রেকর্ড করা সাউন্ড মডেল করা সাউন্ডের আগে আসে। মিক্সারের <b>{{Human feel}}</b> ({{Sound & feel}}) বাজানোটা আরও আঁটসাঁট বা ঢিলে করে। রিপোর্টে Session Player-এর লাইনটা বলে বিটটা কীভাবে বাজানো হলো। (এই জ্ঞান প্রডিউসার আর শিল্পীদের নিজেদের গাইড থেকে - উৎসগুলো <code>session_player.py</code>-তে রাখা আছে।) <b>{{Producer}}</b> পাশাপাশি কাজ করে: সুরের প্রতিটা অংশ বসানো হয় সেটা আসলে কত জোরে শোনায় তা দেখে, লো কাট নিচের জায়গাটা 808 আর বেসের জন্য ছাড়ে, আর মূল সুর যেখানে গায় সেখানে বাকিরা সরে দাঁড়ায়। তোমার বাছা <b>মুড</b> সঙ্গীতটাই বদলায়: কি, কর্ড, গতি, সুর আর ইনস্ট্রুমেন্ট, সবসময় জনরার ভেতরে। স্টুডিওর নিজের মডেল করা ইনস্ট্রুমেন্ট (Rhodes, Wurlitzer, অর্গান, মিউজিক বক্স, সেলেস্তা, টয় পিয়ানো, কয়্যার, অ্যাকর্ডিয়ন, হারমোনিকা, স্টিলপ্যান, হ্যান্ডপ্যান) আসলগুলো যেভাবে শব্দ করে সেভাবে তৈরি - Rhodes গর্জায় শুধু জোরে মারলে। টিম কাগজে ১৬টা ড্রাফট লেখে আর শুধু যেটায় সবাই একমত সেটাই বাজায় ({{Best quality}} তিনটা বাজিয়ে সবচেয়ে ভালোটা রাখে)। কয়েকটা জনরা চাইলে এই বিটের মাস্টারিং চলতে চলতেই পরেরটা বাজানো শুরু হয়; প্রতিটা বিটের আগে স্টুডিও দেখে PC কতটা ব্যস্ত আর গ্রাফিক্স কার্ড কতটা গরম, আর দরকার হলে ধীর হয় ({{Settings}} - {{Performance}} - {{~Light (older or busy PC)}} কখনও দুটো কাজ একসাথে করে না)।</li>
<li><b>নিজস্ব ড্রাম</b>: হ্যাট, শেকার, ওপেন হ্যাট, রিম, কিক, স্নেয়ার আর ক্ল্যাপ শুধু এই একটা বিটের জন্য বানানো - আসল আঘাত থেকে বা একদম শূন্য থেকে - আর স্টুডিও সেগুলোই রাখে যেগুলো তোমার শেষ ৪০টা বিটের সাথে সবচেয়ে কম মেলে। হ্যাট প্রতিবার আলাদা জায়গায় ঢোকে। (তাল কে রাখছে তা রিপোর্টে লেখা থাকে।)</li>
<li><b>মিক্স আর মাস্টার</b>: প্রতিটা ইনস্ট্রুমেন্ট আলাদা করে ব্যালান্স আর EQ করা হয় (পুরো মিক্স কখনও না), লক্ষ্য জনরার আসল রেকর্ড - প্রতিটা বিট একটা আসল গানের ব্যালান্সে, যাতে বিটগুলো রেকর্ডের মতোই একে অন্যের চেয়ে আলাদা হয় - তারপর Spotify আর YouTube-এর লেভেলে মাস্টার (-14 LUFS, পিক -2 dB-এর নিচে)।</li>
<li><b>টিম শোনে</b> আর তুমি যে রিপোর্ট দেখো সেটা লেখে (নিচে)।</li></ol>
<p><b>গানের গঠন:</b> প্রায় 3:30, বা মিক্সারে দেওয়া দৈর্ঘ্যের কাছাকাছি (10:00 পর্যন্ত; 5:00-এর বেশি হলে হুক ছাড়া), সবসময় স্বাভাবিক ভাগ নিয়ে, ইন্ট্রো, ভার্স আর <b>২ বা ৩টা হুক</b> (অর্ধেক বিটে এটা, অর্ধেকে ওটা)। প্রথম হুক আসে 0:30 আর 1:00-এর মাঝে। ২ হুকের বিটে গায়ক বা র‍্যাপারের জন্য লম্বা, খোলা একটা তৃতীয় ভার্স থাকে, আর লেয়ারগুলো ঘুরতে থাকে যাতে কখনও থেমে আছে মনে না হয়। একটা সাউন্ড শুধু হুকের, ভার্স ধীরে ধীরে ভরে ওঠে, প্রতিটা হুকে অন্য পথে পৌঁছানো হয়, আর শেষ কর্ডটা বাজতে বাজতে মিলিয়ে যায়। কোথা থেকে গাওয়া শুরু করবে তা ফাইলের নামেই আছে: <code>Trap_140BPM_Am_Hook1@45s_Hook2@115s.mp3</code>।</p>`],

["remix", "রিমিক্স (পরীক্ষামূলক)", `
<p class="g-tip">সত্যি বলতে, রিমিক্স পরীক্ষামূলক। তৈরি গান থেকে আলাদা করা গলা কখনও স্টুডিওর আকাপেলার মতো পরিষ্কার হয় না, আর নতুন কর্ড সবসময় গায়কের নিচে ঠিকঠাক বসে না - তাই একেক গানে একেক রকম হয়। Beat Lab-এর আসল কাজ নতুন বিট। রিমিক্স আরও ভালো করতে চাইলে কোড খোলা আছে (MIT) - README দেখো।</p>
<ul><li>গানটা গলা, ড্রাম, বেস আর মিউজিকে ভাগ হয়; গলাটা পরিষ্কার করা হয় যাতে পুরোনো মিউজিক না ঢোকে।</li>
<li>নতুন বিটটা গানের নিজের তালের উপর তৈরি: টেম্পো 0.005 BPM পর্যন্ত মাপা হয় আর গ্রিড কিক ও স্নেয়ারে আটকায়, তাই র‍্যাপ তালেই থাকে।</li>
<li>গানের টেম্পো জনরা থেকে দূরে হলে (91 BPM-এর গান ট্র্যাপে), সম্ভব হলে সেটা একটু দ্রুত বা ধীর করা হয় (সুরের উচ্চতা একই থাকে), আর প্রডিউসার বলে দেয় কোন জনরা বেশি মানায়।</li>
<li>গানের নিজের কোরাস খুঁজে নেওয়া হয় (লিরিক্স থেকে বা যেখানে ফিরে আসে) আর সেটাকে হুকের মতো রাখা হয়।</li></ul>
<p class="g-tip">সবচেয়ে ভালো ফল: স্পষ্ট তালের গান, আর গানের টেম্পোর কাছাকাছি জনরা। আসল গ্রুভ চাও? {{Swap instruments}} ব্যবহার করো।</p>
<p>গলা আর গান এখনও তাদের মালিকের: রিমিক্স বা ইনস্ট্রুমেন্ট বদলানো গান প্রকাশ বা বিক্রির আগে তাদের জিজ্ঞেস করো।</p>`],

["reviews", "রিভিউ কীভাবে হিসাব হয়", `
<p>প্রতিটা বিট পায় একটা <b>রায়</b>, সাতজনের একটা <b>টিম</b> আর একটাই নম্বর: <b>{{Beat Lab's own opinion}}</b>। এটা একটা প্রোগ্রামের মতামত, সবসময় বিটের সবচেয়ে দুর্বল দিকটার সাথে দেখানো হয়; তোমার নিজের স্কোর এর থেকে আলাদা, আর সিদ্ধান্ত তোমার কানের। আগে এটা পড়ো - নির্মাতার নিজের রেটিংয়ের সাথে এটাই সবচেয়ে বেশি মিলেছে (r = 0.82)।</p>
<h4>1. ক্রিটিকের রায় ({{GOOD}} / {{WEAK}} / {{BAD}})</h4>
<p>সে বিটটা মাপে - লাউডনেস, পিক, ক্লিক, ফেজ, স্টেরিও চওড়া, জনরার আসল রেকর্ডের তুলনায় নিচের আর উপরের দিক, হুক কতটা ওঠে, গ্রুভ কতটা স্থির - আর একটা AI শোনার মডেল দিয়ে শোনে: তুমি যে জনরা চেয়েছ সেরকম শোনায় কি (সেই জনরার রেফারেন্স গান আর তোমার নিজের উদাহরণের সাথে মিলিয়ে)? প্রতিটা সমস্যার একটা ওজন আছে:</p>
<table class="g-t"><tr><td>2</td><td>ভুল জনরা ("NOT TRAP YET"), ঘোলা বা পাতলা লো এন্ড</td></tr>
<tr><td>1</td><td>ক্লিক বা আটকে যাওয়া, ধারালো টিকটিক করা হ্যাট, ফেজ, লাউডনেস, না-ওঠা হুক, তোমার বাতিল করা বিটের মতো</td></tr>
<tr><td>½</td><td>ছোট নোট: সরু, নরম বা চাপা, মিক্স রেফারেন্সের চেয়ে আলাদা</td></tr></table>
<p><b>{{GOOD}}</b> = 1-এর কম · <b>{{WEAK}}</b> = 1 থেকে 2.5 · <b>{{BAD}}</b> = 3 বা বেশি, বা জনরার সমস্যার সাথে আর কিছু। ক্রিটিকের স্কোর /10 = 10 - 1.5 × ওজন, নিজের রায়ের সীমার মধ্যে ({{GOOD}} 8-10, {{WEAK}} 5-7, {{BAD}} 1-5)।</p>
<p class="g-tip">শোনার মডেলটা স্যাম্পল করা ইনস্ট্রুমেন্টকে যেমনই শোনাক "পরিষ্কার না" বলে, আর তার "গ্রুভ" টাইমিং শুনতে পায় না (আমরা ইচ্ছা করে ব্যান্ডকে তালের বাইরে বাজিয়েছি, নম্বর বেড়ে গেছে) - তাই নতুন বিটে তার পরিষ্কার-ভাব, ড্রাম পাঞ্চ আর গ্রুভের নম্বর দেখানো হয় কিন্তু কখনও গোনা হয় না। টাইমিং আর ভুল নোট বিট বাজানোর আগে সরাসরি নোটেই চেক করা হয়। রিমিক্সে এগুলো এখনও গোনা হয় (সেখানে সত্যিকারের AI ঝাপসা ভাব আসতে পারে)।</p>
<h4>2. টিম (সাতজন বিচারক, প্রত্যেকে 1-10)</h4>
<p>{{Producer}} (অ্যারেঞ্জমেন্ট, জনরার DNA) · {{Listener}} (লাগে কি, দোলায় কি) · {{Singer}} (গলার জায়গা) · {{Rapper}} (পকেট, ফ্লোর টেম্পো, হুকের আগের বার) · DJ (ইন্ট্রো, আউট্রো, ড্রপ, টেম্পোর সীমা) · {{Engineer}} (মাস্টার) · A&R (বাইরে চলবে কি)। <b>{{Team verdict}}</b> এদের গড়, আর যে বিচারক তোমার মতো শোনে তার ওজন বেশি।</p>
<h4>3. {{Beat Lab's own opinion}} - একটাই নম্বর</h4>
<p>½ × ক্রিটিকের স্কোর + ½ × টিমের গড়, তারপর: ধারালো টিকটিক করা হ্যাট -1.5, হালকা টিকটিক হ্যাট -0.5, আর বিশেষজ্ঞদের প্রতিটা খুঁতে -0.5 (বেশিরভাগ অংশে জনরার চেনা ইনস্ট্রুমেন্ট নেই, কোনো অংশ রেফারেন্স থেকে সরে যাচ্ছে…)। রায় {{BAD}} হলে সর্বোচ্চ 5। ½ পর্যন্ত রাউন্ড করা হয়। এটা সবসময় একটাই সবচেয়ে দুর্বল দিক বলে (বা বলে যে বড় কিছু নেই)।</p>
<h4>4. তোমার পছন্দ আর তোমার কান</h4>
<ul><li><b>তোমার মিক্সারের সেটিংস কখনও বিটের বিরুদ্ধে গোনা হয় না।</b> সরু স্টেরিও, ডার্ক টোন, হুক ছাড়া, ইন্ট্রো ছাড়া, নিজের টেম্পো বা দৈর্ঘ্য, জোরালো হ্যাট, অন্য ইনস্ট্রুমেন্ট… মিক্সারে তোমার পছন্দ হিসেবে দেখানো হয়, গোনা হয় না।</li>
<li><b>জনরার বাইরের সাউন্ডও তোমার পছন্দ।</b> স্টুডিও নিজে থেকে এগুলো কখনও নেয় না, তাই নম্বর কাটে না। রিভিউ বরং বলে এগুলো বিটকে কোথায় নিয়ে যায় - যেমন তোমার উদ বিটটাকে ট্র্যাপ থেকে সরিয়ে পপের দিকে নেয়।</li>
<li><b>কার কথা চলবে তা তোমার রেটিং ঠিক করে।</b> তোমার প্রতিটা 1-10 টিমের ওজন নতুন করে ঠিক করে: প্রায় ৩০টা রেটিংয়ের পর যে বিচারকরা তোমার সাথে একমত না, তারা অনেক কম গোনা হয় (কার সাথে কতটা মেলে তা {{Insights}} দেখায়)।</li></ul>`],

["mixer", "মিক্সার", `
<h4>জনরার সেটিংস - প্রতিটা নতুন বিটে তোমার পছন্দ</h4>
<ul><li><b>{{All genres}}</b>, একটা জনরা, বা তার কোনো স্টাইল (দ্বিতীয় সারি)। যেটা বেশি নির্দিষ্ট সেটাই চলে: জনরার উপরে স্টাইল, "{{All genres}}"-এর উপরে জনরা। House-এর নিজের পেজ আছে; pop-এর সেটিংস সেখানে যায় না। ফোঁটা দেখায় তুমি কী বদলেছ।</li>
<li><b>{{Instruments}}</b>: ক্লিক করলে {{Normal}} → {{More}} → {{Always}} → {{Never}} → {{Less}} ঘুরতে থাকে; + {{Add}} বাছাইয়ের জানালা খোলে (পরিবার, ফিল, খোঁজ) আর যেকোনো সাউন্ড আনে; × সরায়। শুনতে ইনস্ট্রুমেন্টের উপর মাউস রাখো (পাশের ছোট ভলিউমটা 55% থেকে শুরু)।</li>
<li><b>{{Volumes}}</b>: প্রতিটা অংশ জোরে, আস্তে বা মিউট।</li>
<li><b>{{Beat rules}}</b>: হুক (0-4), ভার্সের দৈর্ঘ্য, বিটের দৈর্ঘ্য (প্রায় - বিটটা তার কাছাকাছি হয়; 5:00-এর বেশি হলে হুক ছাড়া), টেম্পোর সীমা, কি, ইন্ট্রো / আউট্রো / ব্রিজ। প্রতিটা "{{Default}}" নিজের মান দেখায়।</li>
<li><b>{{Sound & feel}}</b>: স্কেল, কর্ড, সুরের ঘনত্ব, সুইং, ড্রাম মোমেন্ট, পাঞ্চ, হাই-হ্যাট রোল, বিট স্কিপ, হুকের আগের থামা, 808-এর স্লাইড আর ড্রাইভ, টোন, স্পেস, চওড়া, ভিনাইল, DJ টাচ। কোনটা কী করে দেখতে ?-এর উপর মাউস রাখো।</li>
<li><b>{{Producer character}}</b> ({{Sound & feel}}-এ): {{Minimal}}, {{Hard}}, {{Melodic}} বা {{Old-school}}। এটা স্টুডিওর পছন্দকে জনরার সীমার মধ্যে একদিকে ঝোঁকায়। {{Off}} = জনরা যেমন আছে তেমন। ধূসরটা এই জনরায় মানায় না; বাটনের নিচের লাইনে কারণ লেখা। তুমি নিজে যা ঠিক করো সেটাই সবসময় চলে।</li>
<li><b>{{Drum variety}}</b> ({{Sound & feel}}-এ): প্রতিটা বিট নিজস্ব ড্রাম পায়, দুটো হিট কখনও হুবহু এক না। {{Same}} = কিট যেমন আছে তেমন; {{Wide}} = আরও তফাত। প্রতিটা বিটের রিপোর্টে তার ড্রামের মেজাজ লেখা থাকে।</li>
<li><b>{{Room for a voice}}</b>: প্রতিটা ফ্রেজে সুর গায়ক বা র‍্যাপারের জন্য কতটা জায়গা ছাড়ে। {{Off}} = ইনস্ট্রুমেন্টাল। <b>{{Timekeeper}}</b>: তাল কে রাখে - হাই-হ্যাট, শেকার, ব্রাশ, ট্যাম্বুরিন বা তুড়ি। {{Default}} = প্রতিটা বিট নিজেরটা বাছে।</li>
<li><b>{{Extras}}</b> ({{Sound & feel}}-এ): ভোকাল চপ, DJ স্ক্র্যাচ, কাউবেল আর গ্রুভ পারকাশন - প্রতিটা জনরার জন্য {{Off}}, {{Less}}, {{Normal}} বা {{More}}। তুমি চালু না করলে ভোকাল চপ বন্ধ থাকে। ▶ একটা উদাহরণ বাজায়। <b>{{Edit a beat}}</b>-এ তৈরি বিটের চপ, স্ক্র্যাচ আর কাউবেল আস্তে, জোরে বা বাদ দেওয়া যায়।</li>
<li><b>{{~Restore our defaults (all genres)}}</b> স্টুডিওর নিজের পছন্দ ফিরিয়ে আনে (ভেতরেই আছে, হারায় না)।</li></ul>
<h4>সেভ করা সেটিংস - রাখো আর শেয়ার করো</h4>
<p><b>{{Save as…}}</b> তোমার সেটিংস একটা নাম দিয়ে <code>My Beats › Mixer Settings</code>-এ রাখে। <b>{{Load settings}}</b> তার যেকোনোটায় নিয়ে যায় (বা {{Studio defaults}}-এ); <b>{{Undo load}}</b> আগেরটা ফিরিয়ে আনে। <b>{{Share}}</b> ফোল্ডারটা খোলে - ফাইলটা বন্ধুকে পাঠাও, সে <b>{{Import}}</b> চাপবে। ইম্পোর্ট করা ফাইল চেক করা হয়; খারাপ ফাইল কিছু নষ্ট করতে পারে না।</p>
<h4>{{Edit a beat}}</h4>
<p>মিক্সার দিয়ে বানানো একটা বিট বাছো: ভলিউম বদলাও, অংশ মিউট করো, ইনস্ট্রুমেন্ট, ড্রাম কিট বা 808 বদলাও, বা কোনো একটা অংশে {{New melody}} চাপো। <b>{{Notes}}</b> একটা অংশের নোট দেখায়: ক্লিক করে নোট যোগ করো, টেনে সরাও বা দৈর্ঘ্য বদলাও, আর শুনতে {{Listen}} চাপো। একটা হুকে করা বদল সব হুকে যায়। নতুন বিট হিসেবে সেভ হয় (<code>…_mix.mp3</code>) - আসলটা থেকে যায়।</p>
<h4>{{My sounds}}</h4>
<p>সাউন্ড এডিটর, তোমার ইম্পোর্ট করা ইনস্ট্রুমেন্ট, আর কোনটা কোথায় বাজে - <b>সাউন্ড আর ইনস্ট্রুমেন্ট</b> দেখো।</p>`],

["sounds", "সাউন্ড আর ইনস্ট্রুমেন্ট", `
<h4>80টার বেশি ইনস্ট্রুমেন্ট, সব ব্যবহারের জন্য ফ্রি</h4>
<p>প্রতিটা সাউন্ড হয় স্টুডিও কোড দিয়ে বানিয়েছে (কারও রেকর্ডিং না), নয়তো ফ্রি CC0 / পাবলিক ডোমেইন রেকর্ডিং (VCSL, VSCO 2 CE, Karoryfer - CREDITS দেখো)। এই লাইসেন্সে তুমি যা বানাও তাতেই সাউন্ডগুলো ব্যবহার করতে পারো, টাকার জন্যও।</p>
<p>তবু YouTube ভুল করে কোনো বিট চিহ্নিত করতে পারে (<b>Content ID</b>), কারণ অন্য প্রডিউসাররাও একই ফ্রি রেকর্ডিং ব্যবহার করে। এমন দাবির উত্তর দেওয়া যায়: সাউন্ডগুলো CC0।</p>
<h4>বাছা আর শোনা ({{Create}} + {{Mixer}})</h4>
<ul><li><b>পরিবার</b>: {{Keys}}, {{Bells & mallets}}, {{Strings}}, {{Guitars & plucks}}, {{Brass & winds}}, {{Synths}}, {{Choir}}, {{World}} আর {{Yours}}। <b>{{For {0}|trap}}</b> (তোমার জনরা) আগে সেই জনরার নিজের সাউন্ড দেখায়।</li>
<li><b>ফিল</b>: {{Dark}}, {{Bright}}, {{Warm}}, {{Soft}}, {{Hard}}, {{Airy}} - এক ক্লিকে তালিকা ছেঁকে নাও। খোঁজে যেকোনো নাম পাওয়া যায়।</li>
<li><b>মাউস রেখে শোনো</b>: জনরার ভেতরে সাউন্ডটা সেই জনরার টেম্পো আর স্কেলে ছোট একটা ফ্রেজ বাজায়।</li>
<li><b>কাটা দাগের</b> সাউন্ড জনরার বাইরের: তবু এক ক্লিক দূরে, শুধু তোমার পছন্দ বলে চিহ্ন দেওয়া। স্টুডিও নিজে থেকে এগুলো কখনও নেয় না, তাই প্রতিটা জনরার নিজের পরিচয় থাকে।</li>
<li>কিছু সাউন্ড স্টুডিও কোনো জনরাতেই নিজে থেকে বাছে না - ধাতুর মতো বাজা ঘণ্টা (বেল, টিউবুলার বেল, হ্যান্ড চাইম), হার্পসিকর্ড আর ট্রেমোলো স্ট্রিংস - আর মডেল করা নাইলন গিটারের জায়গায় রেকর্ড করা অ্যাকুস্টিক গিটার আসে। নাম ধরে চাও বা মিক্সারে বাড়াও, তাহলেই বাজবে।</li></ul>
<h4>{{My sounds}} ({{Mixer}})</h4>
<ul><li><b>{{Sound editor}}</b>: যেকোনো সাউন্ড থেকে শুরু করো, {{Tone}}, {{Attack}}, {{Length}}, {{Octave}}, {{Width}}, {{Drive}}, {{Room}}, {{Vibrato}} আর {{Level}} নাড়াও, {{Listen}} চাপো, তারপর <b>{{Save as new sound}}</b>। শুধু রেসিপিটা সেভ হয় - ছোট্ট, আর শেয়ার করা সেটিংসের সাথে যায়।</li>
<li><b>{{Import your own instrument or drum}}</b>: একটা নোটের একটা রেকর্ডিং (পুরো কিবোর্ডে বাজে) বা নোটের একটা ফোল্ডার (সবচেয়ে ভালো: প্রতি নোটে একটা ফাইল, নাম <code>C4.wav</code>-এর মতো)। প্রতিটা ফাইল চেক হয় - নোট, নীরবতা, ক্লিপিং, হিস, শুরুর ক্লিক, ড্রাম না গোলমাল - আর তুমি ছোট একটা রিপোর্ট পাও। তোমার ফাইল এই PC-তেই <code>samples\\_mine</code>-এ থাকে; কখনও আপলোড হয় না।</li>
<li><b>তোমার নিজের ড্রাম ফাইল</b>: ফাইল বাছো, দেখো কোন ড্রামটা জ্বলছে (কিক, স্নেয়ার, ক্ল্যাপ, হাই-হ্যাট, ওপেন হ্যাট বা রিম), তারপর {{Import}} চাপো। একটা ফাইল = একটা হিট; একই ড্রামের ৮টা পর্যন্ত ফাইল পালা করে বাজে। হিটের আগের নীরবতা কেটে দেওয়া হয় আর লেভেল স্টুডিওর ড্রামের সমান করা হয়। লুপ বা গান নেওয়া হয় না। এরপর এটা তোমার অন্য ড্রামের মতোই চলে: স্লাইডার, <b>{{Use it}}</b> আর {{Edit a beat}}।</li>
<li><b>তোমার পছন্দ, তোমার দায়িত্ব</b>: শুধু সেই সাউন্ড আনো যা ব্যবহারের অধিকার তোমার আছে। সাউন্ড কোথা থেকে এসেছে Beat Lab তা দেখে না, আর তার দায়ও নেয় না।</li>
<li><b>{{Drums}}</b>: সাউন্ড এডিটরে সাউন্ড বাছার সময় → <b>{{Drums}}</b> → কিক, স্নেয়ার, ক্ল্যাপ, হাই-হ্যাট, ওপেন হ্যাট, রিম বা 808, তারপর একটা কিট। ড্রামের নিজের স্লাইডার আছে - {{Pitch}}, {{Pitch drop}}, {{Tone}}, {{Body}}, {{Presence}}, {{Snap}}, {{Attack}}, {{Length}}, {{Drive}}, {{Room}}, {{Low cut}}, {{High cut}}, {{Hit variation}}, {{Level}} - আর <b>{{Layer with}}</b> দ্বিতীয় একটা কিটের একই ড্রাম মেশায় (কতটা, তা {{Layer mix}} ঠিক করে)। {{Listen}} এটা বাকি কিটের সাথে ছোট একটা গ্রুভে বাজায়। তোমার ড্রাম কিটেরটার জায়গায় বাজে, ঠিক যেমন বানিয়েছ।</li>
<li><b>{{Play it in}} … {{Use it}}</b>: প্রতিটা সাউন্ডের নিচে জনরা (বা সব), অংশ আর কতবার বাছো - <b>{{Always}}</b> (তোমার নিজের সাউন্ডের ডিফল্ট), {{More}}, {{Normal}} বা {{Less}} - তারপর <b>{{Use it}}</b> চাপো। ততক্ষণ সেখানে লেখা থাকে যে সাউন্ডটা এখনও কোথাও ব্যবহার হয়নি। কোথায় বাজে তা ঠিক নিচেই দেখা যায়; × আবার সরিয়ে দেয়।</li>
<li><b>{{Hear it in a beat}}</b>: তোমার সবচেয়ে নতুন বিটটা {{Edit a beat}}-এ খোলে, সাউন্ডটা আগে থেকেই বসানো - শুনতে {{Make the new version}} চাপো। {{Edit a beat}}-এ তোমার যেকোনো ড্রাম একটা বিটে ঢোকাতে বা বের করতেও পারো।</li>
<li>তোমার সাউন্ড <b>{{Create}}</b>-এও আছে ({{Choose instruments}} → {{Yours}}), আর নাম ধরেও চাইতে পারো: "a pop beat with meaow"। প্রতিটা নাম আলাদা - নামটা নেওয়া থাকলে (বা স্টুডিওর কোনো ইনস্ট্রুমেন্টের হলে) একটা নম্বর জোড়ে।</li>
<li>প্রডিউসারের রিভিউ তোমার সাউন্ডকে তোমার পছন্দ হিসেবে ধরে - এর জন্য কখনও নম্বর কাটে না, আর বিটকে জনরা থেকে সরিয়ে নিলে জানিয়ে দেয়।</li>
<li><b>শেয়ার করা</b>: ইম্পোর্ট করা সাউন্ড শুধু নামে শেয়ার হয় (যে বন্ধুর কাছে ফাইল নেই সে জনরার নিজের সাউন্ড পায়, আর কোনটা ছিল না তা জানানো হয়); এডিটরের সাউন্ড রেসিপি হয়ে যায় আর বন্ধুর PC-তে আবার তৈরি হয়। শেয়ার করার আগে ছোট একটা নোট দেখায়।</li>
<li>{{Remove}} ইম্পোর্ট করা ফাইল <code>samples\\_mine\\_to_delete</code>-এ সরায় - কিছুই মুছে যায় না।</li></ul>`],

["pages", "বাকি পেজগুলো", `
<table class="g-t">
<tr><td><b>{{Library}}</b></td><td>তোমার সব বিট: চালাও, নাম, জনরা, স্টাইল বা অ্যালবাম দিয়ে খোঁজো ( / ) ("g-funk", "gfunk" আর "G Funk" সবই চলে), {{Beat Lab's own opinion}} বা তোমার স্কোর দিয়ে সাজাও, অ্যালবাম, রিপোর্ট খোলো, বিট বদলাও (জাদুর কাঠি), ফোল্ডারে দেখাও। <b>{{Write lyrics}}</b> (কলম): বিটের নতুন ভার্সন তোমার আগে লেখা লিরিক্স নিয়েই খোলে, আর <b>{{Copy all}}</b> সব সাথে নেয়। <b>{{Record your voice}}</b> (মাইক): হেডফোন পরো, {{Record}} চাপো আর বিটের উপর র‍্যাপ করো বা গাও। তারপর টাইমিংয়ের স্লাইডার দিয়ে মেলাও আর গানটা সেভ করো। সব <code>My Beats › My Voice</code>-এ যায়; বিটটা যেমন ছিল তেমনই থাকে।</td></tr>
<tr><td><b>{{Ratings}}</b></td><td>বিটকে 1-10 দাও। তোমার স্কোরটাই সত্যি - টিম সেটা দেখেই নিজেকে মেলায়।</td></tr>
<tr><td><b>{{Insights}}</b></td><td>প্রতি জনরার নম্বর, টিমের পাশে তোমার রেটিং, আর কোন বিচারক কতটা তোমার মতো শোনে।</td></tr>
<tr><td><b>{{Health}}</b></td><td>স্টুডিওর নিজের চেক (টুল, ফোল্ডার, স্যাম্পল, ডিস্ক) আর একটা সেলফ টেস্ট। "{{Check the folder}}" অব্যবহৃত ফাইল _to_delete-এ সরায় - তুমি DELETE না লিখলে কিছুই মোছে না।</td></tr>
<tr><td><b>{{Settings}}</b></td><td>ভাষা (অ্যাপ + Word রিপোর্ট), তোমার নিকনেম আর অ্যালবাম (MP3 ট্যাগ), প্রডিউসার ট্যাগ, বিটের ফোল্ডার, স্টেম, পারফরম্যান্স, নোটিফিকেশন, থিম, AI অ্যাপ জোড়া। নতুন ভার্সন এলে "বানাও" পেজে দেখা যায়: <b>{{Update now}}</b> বলে কী নতুন আর আগে জিজ্ঞেস করে। তোমার বিট, সাউন্ড আর সেটিংস যেমন আছে তেমনই থাকে।</td></tr>
</table>`],

["files", "তোমার ফাইল", `
<ul><li><b>My Beats</b>: 320 kbps MP3, ট্যাগে তোমার নাম, টাইটেল, জনরা, BPM আর কি। রিমিক্সের নাম <code>Song_Genre_Remix.mp3</code>।</li>
<li><b>Reports</b>: প্রতিটা বিটের পুরো একটা রিপোর্ট আছে (টেক্সট + Word, তোমার ভাষায়) - লাইব্রেরি থেকে খোলো।</li>
<li><b>{{Export for your music program}}</b>: বিটের এক্সপোর্ট বাটন (বাক্স থেকে বেরোনো তীর), বা মিক্সারে <b>{{Export}}</b>। FL Studio, Ableton, Logic আর অন্যদের জন্য: প্রতি ইনস্ট্রুমেন্টে একটা WAV, MIDI নোট, তৈরি বিট WAV-এ আর মাস্টারিংয়ের আগের মিক্স, <code>My Beats › Pro Exports</code>-এ। সব বার 1-এ রাখো আর টেম্পো নাও <code>Read me.txt</code> থেকে। তোমার বিট যেমন আছে তেমনই থাকে। MIDI-তে স্লাইড আছে পিচ বেন্ড হিসেবে (রেঞ্জ 24), পারকাশন নিজের নিজের নোটে আর স্ক্র্যাচ আলাদা ট্র্যাকে।</li>
<li><b>{{To sell or send}}</b> (একই জানালা): তোমার নিজের টাইটেল আর কভারসহ MP3, যে বিট কেনে তার জন্য প্রডিউসার ট্যাগ ছাড়া কপি (MP3 আর WAV), আর বাড়তি হিসেবে আরও জোরের একটা কপি। সাধারণ বিটটাই (-14 LUFS) ভালো মাস্টার: Spotify আর YouTube জোরালো গান এমনিতেই কমিয়ে দেয়।</li>
<li><b>Stems</b> ({{Settings}}, শুরুতে বন্ধ): প্রতি বিটের ড্রাম / বেস / সুরের MP3 <code>My Beats › stems</code>-এ।</li>
<li><b>Mixer Settings</b>: তোমার সেভ করা সেটিংস, শেয়ারের জন্য তৈরি।</li>
<li><b>আনইনস্টল</b> করলেও তোমার বিট, নিজের সাউন্ড আর পছন্দ থেকে যায়, যদি না তুমি সেগুলোয় টিক দাও।</li></ul>`],

["tips", "টিপস আর ট্রিকস", `
<ul>
<li>কোনো জনরায় পাঁচটা স্পষ্ট রেটিংয়ের পর (8 থেকে 10, বা 1 থেকে 4) সেখানকার নতুন বিট একটু তোমার পছন্দের দিকে ঝোঁকে। সমান ভালো ড্রাফটের মধ্যে তোমার পছন্দের কাছেরটা বাজে। {{Settings}}-এ <b>{{Your ratings}}</b> থেকে এটা বন্ধ করা বা ভুলিয়ে দেওয়া যায়।</li>
<li>প্রতিটা বিটে রেটিং দাও - চট করে একটা 4 বা 8 হলেও চলবে। প্রায় ৩০টা রেটিংয়ের পর টিম স্পষ্টভাবে তোমার পছন্দের কাছে আসে।</li>
<li>তাড়াতাড়ি দিক খুঁজতে একসাথে ৩টা জনরা বানাও, তারপর যেটা জেতে তার ৩টা বিট।</li>
<li>বাছার আগে ইনস্ট্রুমেন্টের উপর মাউস রাখো - নাম জানার দরকার নেই।</li>
<li>প্রায় ঠিক, কিন্তু পুরোটা না? {{Change my last beat}} → {{Another take}} জনরা আর সেটিংস রেখে নতুন করে কম্পোজ করে। "{{Make it better}}" সেরা মানের নতুন টেক (টিম তিনটা ড্রাফট বাজিয়ে সেরাটা রাখে, তাই বেশি সময় লাগে)।</li>
<li>গলার জন্য {{Sound & feel}}-এ সুর {{Sparse}} করো, আর {{Beat rules}}-এ ২টা হুক বা লম্বা ভার্স বাছো।</li>
<li>হ্যাট বেশি টিকটিক করছে? {{Volumes}}-এ {{Hi-hats}} কমাও, বা {{Hi-hat rolls}} বন্ধ করো।</li>
<li>প্রতিবার হুবহু একই ফিল চাও? মিক্সারে সেভ করো, তারপর প্রজেক্ট অনুযায়ী তোমার সেভ করা সেটিংস বদলাও।</li>
<li>জনরা গানের টেম্পোর কাছাকাছি হলে রিমিক্স সবচেয়ে ভালো শোনায় - কোন জনরা মানায় প্রডিউসার আগেই জানিয়ে দেয়।</li>
<li>পছন্দের কোনো গানের উপর লিখছ? {{Beat like a song}} → {{Follow it closely}}: একই কর্ড, একই গঠন, তাই তোমার ভার্স আর হুক ঠিক যেখানে ভাবো সেখানেই আসে - একদম নতুন সুর নিয়ে।</li>
<li>ফাইলের নামে হুকের সময় আছে - তোমার কোরাস সেখান থেকে শুরু করো।</li>
<li>PC ব্যস্ত? {{Settings}} → {{Performance}} → {{~Balanced (mid-range PC)}}: স্টুডিও যা বাকি থাকে তা নেয়, তোমার অন্য অ্যাপ মসৃণ চলে।</li>
<li>শর্টকাট: Ctrl K কমান্ড, Space চালাও (বা যে বাটনে আছো সেটা চাপো), Tab পরেরটায়, ← → আগে-পিছে, / খোঁজ, Ctrl 1-4 পেজ।</li>
</ul>`],

["agents", "AI সহকারীকে দিয়ে চালাও", `
<p>এই PC-র কোনো AI অ্যাপের চ্যাটে বলো, আর বিটটা এই জানালায় চলে আসে। এটা ঐচ্ছিক: এটা ছাড়াও Beat Lab পুরোপুরি চলে।</p>
<ol><li><b>{{Settings}} → {{Connect to an AI app}}</b> খোলো। Claude আর LM Studio এই PC-তে থাকলে দেখা যায়। <b>{{Connect}}</b> চাপো; আগে বলা হয় কী বদলাবে, আর <b>{{Disconnect}}</b> সব ফিরিয়ে দেয়।</li>
<li>ওই AI অ্যাপটা পুরোপুরি বন্ধ করো (ঘড়ির পাশের আইকন থেকেও), তারপর আবার খোলো।</li>
<li>ওকে বলো: <i>"Beat Lab-এ আমার জন্য একটা ডার্ক ট্র্যাপ বিট বানাও, তারপর বলো টিম কী ভাবে।"</i></li></ol>
<ul><li>এটা বিট আর রিমিক্স বানাতে, রিপোর্ট পড়তে, একটা অংশ, কয়েকটা অংশ বা একেকটা নোট বদলাতে (সবসময় নতুন বিট হিসেবে সেভ), তোমার নিজের সাউন্ড ব্যবহার করতে আর এক্সপোর্ট করতে পারে। কিছু মুছতে পারে না।</li>
<li>ওর অনুরোধ তোমারগুলোর সাথে একই লাইনে অপেক্ষা করে, আর তুমি না বললে তোমার কাজ থামায় না।</li>
<li>Beat Lab এই PC-তেই থাকে। সহকারী যা পড়ে (ফাইলের নাম, রিপোর্ট), তা ওই চ্যাটের বাকি সবকিছুর মতোই তোমার AI অ্যাপের কাছে যায়।</li>
<li>ChatGPT-র ওয়েবসাইট তালিকায় নেই: ওয়েবসাইট সরাসরি তোমার PC-র কোনো প্রোগ্রামে পৌঁছাতে পারে না।</li>
<li><b>MCP</b> চলে এমন অন্য অ্যাপ (Bionic, Cursor…)? Beat Lab-এর <b>studio</b> ফোল্ডারের <b>connect_agents.bat</b> দেখায় সেখানে কী লিখতে হবে।</li></ul>`],

["help", "কোনো সমস্যা হলে", `
<ul>
<li><b>"গরম হচ্ছে"</b>: ইঞ্জিন লোড হচ্ছে (প্রথমবার চালু হলে সিন্থের সাউন্ড তৈরি হয়, এক-দুই মিনিট লাগে)। যা বানাতে বলবে, নিজে থেকেই শুরু হবে।</li>
<li><b>অনেক সময় লাগছে</b>: বারে প্রতিটা ধাপ দেখা যায়; থামাও চাপলে পরের ধাপে থেমে যায় আর অসমাপ্ত বিটটা মুছে যায়।</li>
<li><b>লিংক নিচ্ছে না</b>: YouTube-এর শেয়ার বাটন থেকে কপি করো। প্রাইভেট বা বয়স-সীমা দেওয়া ভিডিও ডাউনলোড করা যায় না।</li>
<li><b>মাউস রাখলে সাউন্ড আসে না</b>: ইনস্ট্রুমেন্টের পাশের ছোট প্রিভিউ ভলিউমটা বাড়াও।</li>
<li><b>Discord-এ বন্ধুরা শুনতে পায় না</b>: শুধু Beat Lab-এর উইন্ডো শেয়ার করলে Discord তার সাউন্ড বাদ দেয়, কারণ Windows সেটা আলাদা প্রোগ্রামে বাজায়। তার বদলে সাউন্ড চালু রেখে <b>পুরো স্ক্রিন</b> শেয়ার করো।</li>
<li><b>কিছু একটা নষ্ট</b>: হেলথ → হেলথ চেক চালাও। তাও ঠিক হচ্ছে না? Setup → Repair খোলো: এটা প্রতিটা ধাপ আবার চেক করে আর শুধু যা নেই সেটাই ডাউনলোড করে।</li>
</ul>`],
],
pt: [
["start", "Comece aqui", `
<p>O MooNxShaDoOW's Beat Lab escreve beats e toca com instrumentos, direto no seu PC: o áudio é tocado, não gerado. Depois de instalado, beats novos não precisam de internet;
links de músicas, remixes e pesquisar uma música precisam. Com três cliques você tem um beat:</p>
<ol><li><b>Criar</b> - escolha o que quer fazer (um beat novo, um remix…), depois o gênero e o que mais quiser.</li>
<li><b>Faz aí</b> - ou <b>Me surpreenda</b>, se não souber o que escolher: ele pega um gênero que não apareceu nos seus últimos beats. O beat é escrito, tocado, mixado e avaliado (alguns minutos, mais sem uma placa de vídeo NVIDIA). Ocupado? Ele espera na fila.</li>
<li><b>Ouvir e dar nota</b> - em Biblioteca ou Notas, dê de 1 a 10. Suas notas ensinam seu gosto pra equipe.</li></ol>
<p class="g-tip">Não precisa digitar nada: a única coisa que você cola é o link de uma música (tem um botão Colar). O YouTube funciona melhor;
se o YouTube bloquear os downloads por algumas horas, cole o link da mesma música no Spotify, Apple Music, Deezer ou SoundCloud.
Um beat que deve seguir uma música nunca é trocado por um beat genérico do gênero: se não der pra pegar a música, nada é feito e a gente te diz por quê.</p>`],

["make", "O que ele faz", `
<table class="g-t">
<tr><td><b>{{New beat}}</b></td><td>Até 3 gêneros de uma vez (um beat de cada) ou até 3 beats de um gênero só. Dá pra juntar um clima, até 3 instrumentos, andamento e tom, a duração (2:00 a 10:00) e quantos refrões (acima de 5:00 o beat vai sem refrão), "{{Hook early}}", "{{Best quality}}". 12 gêneros: drill, trap, phonk, rage, plugg, g-funk, boom bap, lo-fi, hip hop, r&b, pop, house. Uma linha embaixo do gênero diz como ele soa. Escolha um gênero só e os estilos dele aparecem embaixo: Jersey club, Detroit, Milwaukee, crunk (trap) - UK, New York, Chicago, Jersey, jerk drill (drill) - drift, Brazilian, Memphis (phonk) - pluggnB, dark plugg, jerk (plugg) - 90s g-funk (g-funk) - jazz rap (boom bap) - jazzhop (lo-fi) - modern West Coast, New Orleans bounce (hip hop) - neo soul, trap soul, new jack swing (r&b) - synth-pop, dance pop (pop) - deep, tech, afro house (house). Na biblioteca, os beats de house ficam em pop.</td></tr>
<tr><td><b>{{Beat like a song}}</b></td><td>Cole o link de uma música (YouTube, Spotify, Apple Music, Deezer ou SoundCloud) ou clique em <b>{{Use a song file}}</b> e escolha uma música deste PC: um beat NOVO com o andamento, o tom e o feeling da música. Ligue <b>{{Follow it closely}}</b> e ele também toca os acordes da música e segue a estrutura dela (onde caem os versos e refrões). A melodia nunca é copiada. Seus ajustes do Mixer ficam de fora: quem manda é a música. Se o link não servir, nada é feito e o app pede a música de outro jeito.</td></tr>
<tr><td><b>{{Remix a song}}</b> <em class="b-exp">{{Experimental}}</em></td><td>A voz do cantor fica; o estúdio toca um gênero novo em cima do andamento, dos acordes e da estrutura da música. Até 3 gêneros de uma vez.</td></tr>
<tr><td><b>{{Swap instruments}}</b> <em class="b-exp">{{Experimental}}</em></td><td>A bateria e a voz da música ficam; os instrumentos que você escolher tocam de novo os acordes e a melodia.</td></tr>
<tr><td><b>{{Change my last beat}}</b></td><td>{{Another take}}, {{Make it better}}, ou mais escuro / mais claro / mais grave / menos grave / refrões maiores / versos mais vazios / bateria com mais pegada / mais aberto / mais alto / mais baixo: escolha vários, e pra cada um <b>quanto</b> ({{A little}}, {{Normal}}, {{A lot}}). Com mais de um beat, você escolhe qual; a varinha em qualquer beat da biblioteca → <b>{{More control}}</b> abre o mesmo painel pra esse beat. <b>{{Open in the Mixer}}</b> está a um clique pra volumes, instrumentos ou uma melodia nova. O original sempre fica guardado. <b>{{Part by part}}</b> muda várias coisas de uma vez: mantenha a bateria, pegue outra melodia, dê outro som pro grave (passe o mouse num som pra ouvir) e some uma mudança rápida, tudo numa versão nova só; o que você mantém é tocado igualzinho a antes. A mudança fica com o beat: abra no Mixer ou exporte e ele continua mais escuro, com cada refrão do tamanho que você fez.</td></tr>
<tr><td><b>{{Check a song}}</b></td><td>A equipe avalia seu último beat ou pesquisa uma música do YouTube (gênero, andamento, tom, estrutura).</td></tr>
</table>`],

["words", "O que as palavras querem dizer", `
<table class="g-t">
<tr><td><b>{{Hook}}</b></td><td>A parte que todo mundo lembra e canta junto (o "hook"). Volta 2 ou 3 vezes na maioria dos beats.</td></tr>
<tr><td><b>{{Verse}}</b></td><td>A parte mais longa entre os refrões, com espaço pra rimar ou cantar.</td></tr>
<tr><td><b>808</b></td><td>O grave fundo e longo do trap e do drill, com o nome de uma bateria eletrônica antiga. Você sente mais do que ouve: caixinhas de celular quase não reproduzem.</td></tr>
<tr><td><b>BPM</b></td><td>Batidas por minuto: a velocidade do beat. 75 é lento, 140 é rápido.</td></tr>
<tr><td><b>{{Key}}</b></td><td>A nota de base e o clima da melodia, por exemplo Am. O m pequeno quer dizer menor, que costuma soar mais escuro; sem ele, é maior. Cantores usam isso pra achar um beat que combine com a voz.</td></tr>
<tr><td><b>Stems</b></td><td>O beat em arquivos separados (bateria, grave, melodia) pra você ou um engenheiro mixar.</td></tr>
<tr><td><b>Master</b></td><td>O arquivo final: o último passo equilibra o som e leva ao volume em que o Spotify e o YouTube tocam.</td></tr>
</table>`],

["how", "Como um beat é feito", `
<ol><li><b>O plano.</b> O DNA do gênero (faixa de andamento, padrão de bateria, estilo do 808, acordes, instrumentos) mais seus ajustes do Mixer e o que você escolheu. Seus beats recentes ficam na memória, então o próximo usa outra forma, outro kit e outra progressão.</li>
<li><b>O compositor escreve</b> os acordes (do repertório do gênero, longe dos seus últimos beats), uma melodia feita pra esses acordes, uma contramelodia, o grave / 808 e a bateria; a cada 4 compassos alguma coisa muda.</li>
<li><b>Instrumentos de verdade tocam</b>: bibliotecas de samples livres CC0 (Versilian, Karoryfer) e os sintetizadores do próprio estúdio. O <b>Session Player</b> da equipe toca cada parte do jeito que músicos tocam aquele instrumento naquele gênero: cordas e sopros ligados (os sopros respiram), acordes de violão batidos e linhas com hammer-ons, teclas arpejadas com toque leve, o assobio do g-funk deslizando; drill, trap e pop em cima da grade, boom bap, lo-fi, r&b e g-funk um pouco atrás; e a cor de cada gênero nos instrumentos. O piano troca o pedal com a harmonia (com o som real de soltar as teclas), cordas, sopros e vozes ficam alguns cents fora como músicos reais, uma nota suave é mais escura que uma forte mesmo num som de uma camada só, e sons gravados vêm antes dos modelados. <b>{{Human feel}}</b> no Mixer ({{Sound & feel}}) deixa a execução mais justa ou mais solta. A linha do Session Player no relatório diz como o beat foi tocado. (O que ele sabe vem de guias de produtores e músicos; as fontes estão em <code>session_player.py</code>.) O <b>{{Producer}}</b> trabalha junto: cada parte melódica é colocada pelo volume que ela realmente parece ter, um corte de graves deixa o fundo pro 808 e pro baixo, e as outras partes abrem espaço onde a melodia principal canta. O <b>clima</b> que você escolhe muda a própria música: tom, acordes, velocidade, melodia e instrumentos, sempre dentro do gênero. Os instrumentos modelados do estúdio (Rhodes, Wurlitzer, órgão, caixinha de música, celesta, piano de brinquedo, coral, acordeão, gaita, steelpan, handpan) são feitos a partir de como os reais produzem som: um Rhodes só ronca quando é tocado com força. A equipe escreve 16 rascunhos no papel e toca só o que todos aprovam ({{Best quality}} toca três e fica com o que soa melhor). Quando você pede vários gêneros, o próximo beat já está sendo tocado enquanto este é masterizado; antes de cada beat o estúdio vê o quanto seu PC está ocupado e a placa de vídeo está quente, e diminui o ritmo se precisar ({{Settings}} - {{Performance}} - {{~Light (older or busy PC)}} nunca faz duas coisas ao mesmo tempo).</li>
<li><b>Bateria própria</b>: chimbal, shaker, chimbal aberto, aro, bumbo, caixa e palma são feitos só pra este beat, de batidas reais ou do zero, e o estúdio fica com os que menos parecem com seus últimos 40 beats. O chimbal entra cada vez num lugar diferente. (O relatório diz o que marca o tempo.)</li>
<li><b>A mix e a master</b>: cada instrumento é equilibrado e equalizado sozinho (nunca a mix inteira), mirando discos reais do gênero; cada beat segue o equilíbrio de uma música real, pra que os beats sejam diferentes como os discos são. Depois é masterizado no nível do Spotify e do YouTube (-14 LUFS, picos abaixo de -2 dB).</li>
<li><b>A equipe ouve</b> e escreve o relatório que você vê (mais abaixo).</li></ol>
<p><b>A forma da música:</b> uns 3:30, ou perto da duração que você colocar no Mixer (até 10:00; acima de 5:00 sem refrão), sempre com seções naturais, intro, versos e <b>2 ou 3 refrões</b> (metade dos beats cada). O refrão 1 cai entre 0:30 e 1:00. Um beat de 2 refrões deixa um verso 3 longo e aberto pra cantar ou rimar, e as camadas vão se revezando pra ele nunca ficar parado. Um som é só dos refrões, os versos vão enchendo, cada refrão chega de um jeito, e o último acorde fica soando. O nome do arquivo diz onde começar a cantar: <code>Trap_140BPM_Am_Hook1@45s_Hook2@115s.mp3</code>.</p>`],

["remix", "Remixes (experimental)", `
<p class="g-tip">Sendo sincero: remixes são experimentais. Uma voz separada de uma música pronta nunca fica tão limpa quanto uma acapella de estúdio, e os acordes novos nem sempre encaixam perfeitamente embaixo do cantor, então o resultado muda de música pra música. O principal do Beat Lab são os beats novos. Se quiser melhorar os remixes, o código é aberto (MIT): veja o README.</p>
<ul><li>A música é separada em voz, bateria, grave e música; a voz é limpa pra não vazar nada da música antiga.</li>
<li>O beat novo é montado em cima das batidas da própria música: o andamento é medido com precisão de 0,005 BPM e a grade trava no bumbo e na caixa, então a rima continua no lugar.</li>
<li>Se o andamento está longe do gênero (uma música de 91 BPM em trap), ela é levemente acelerada ou desacelerada quando dá (sem mudar a altura), e o produtor diz quais gêneros combinam mais.</li>
<li>O refrão da música é encontrado (pela letra ou por onde se repete) e recebe o tratamento de refrão.</li></ul>
<p class="g-tip">Melhores resultados: músicas com ritmo claro e um gênero perto do andamento delas. Quer o groove original? Use {{Swap instruments}}.</p>
<p>A voz e a música continuam sendo dos donos: pergunte a eles antes de publicar ou vender um remix ou uma troca de instrumentos.</p>`],

["reviews", "Como as avaliações são calculadas", `
<p>Todo beat recebe um <b>veredito</b>, uma <b>equipe</b> de sete e uma nota só: <b>{{Beat Lab's own opinion}}</b>. É a opinião de um programa, sempre mostrada com o ponto mais fraco do beat; a sua nota fica separada, e quem decide são seus ouvidos. Leia essa primeiro: foi a que mais bateu com as notas do criador (r = 0,82).</p>
<h4>1. O veredito do crítico ({{GOOD}} / {{WEAK}} / {{BAD}})</h4>
<p>Ele mede o beat (volume, picos, estalos, fase, abertura estéreo, graves e agudos comparados com discos reais do gênero, o quanto os refrões crescem, a firmeza do groove) e ouve com um modelo de escuta de IA: soa como o gênero que você pediu (comparado com as músicas de referência do gênero e seus próprios exemplos)? Cada problema tem um peso:</p>
<table class="g-t"><tr><td>2</td><td>gênero errado ("NOT TRAP YET"), graves embolados ou magros</td></tr>
<tr><td>1</td><td>estalos ou falhas, chimbal agudo que estala, fase, volume, refrões que não crescem, parecido com os que você rejeitou</td></tr>
<tr><td>½</td><td>notas pequenas: estreito, mole ou abafado, mix diferente das referências</td></tr></table>
<p><b>{{GOOD}}</b> = abaixo de 1 · <b>{{WEAK}}</b> = 1 a 2,5 · <b>{{BAD}}</b> = 3 ou mais, ou um problema de gênero mais qualquer outro. A nota do crítico até 10 = 10 - 1,5 × o peso, dentro do veredito ({{GOOD}} 8-10, {{WEAK}} 5-7, {{BAD}} 1-5).</p>
<p class="g-tip">O modelo de escuta diz que instrumentos sampleados "não estão limpos" soem como soarem, e o "groove" dele não ouve o tempo (tocamos a banda fora do tempo de propósito e o número subiu), então em beats novos os números de clareza, pegada e groove aparecem mas nunca contam. Tempo e notas erradas são conferidos nas próprias notas, antes de o beat ser tocado. Em remixes eles ainda contam (ali pode haver borrão de IA de verdade).</p>
<h4>2. A equipe (sete jurados, 1-10 cada)</h4>
<p>{{Producer}} (arranjo, DNA do gênero) · {{Listener}} (se bate, se mexe) · {{Singer}} (espaço pra uma voz) · {{Rapper}} (pocket, andamento pro flow, compassos antes do refrão) · DJ (intro, outro, drops, faixa de andamento) · {{Engineer}} (a master) · A&R (se funcionaria lá fora). O <b>{{Team verdict}}</b> é a média deles, com mais peso pra quem ouve como você.</p>
<h4>3. {{Beat Lab's own opinion}}: a nota única</h4>
<p>½ × a nota do crítico + ½ × a média da equipe, e depois: chimbal agudo que estala -1,5, chimbal com leve estalo -0,5, e -0,5 pra cada achado dos especialistas (falta um instrumento típico na maioria das seções, uma seção se afasta da referência…). Um veredito {{BAD}} limita a 5. Arredondado pra ½. Sempre cita UM ponto mais fraco (ou diz que não há nenhum importante).</p>
<h4>4. Suas escolhas e seus ouvidos</h4>
<ul><li><b>Seus ajustes do Mixer nunca contam contra um beat.</b> Estéreo estreito, som escuro, sem refrão, sem intro, seu próprio andamento ou duração, chimbal mais alto, outros instrumentos… aparecem como sua escolha no Mixer, sem contar.</li>
<li><b>Sons de fora do gênero também são escolha sua.</b> O estúdio nunca escolhe esses sozinho, então eles não tiram pontos. A avaliação diz pra onde levam o beat: por exemplo, que seu oud afasta o beat do trap e puxa pro pop.</li>
<li><b>Suas notas decidem quem importa.</b> Cada 1-10 que você dá refaz o peso da equipe: depois de umas 30 notas, jurados que discordam de você contam bem menos ({{Insights}} mostra o quanto cada um concorda).</li></ul>`],

["mixer", "O Mixer", `
<h4>Ajustes por gênero: seu gosto, em todo beat novo</h4>
<ul><li><b>{{All genres}}</b>, um gênero ou um dos estilos dele (segunda linha). O mais específico ganha: estilo acima de gênero acima de "{{All genres}}". House tem página própria; os ajustes de pop não chegam lá. Um ponto marca o que você mudou.</li>
<li><b>{{Instruments}}</b>: clique pra alternar {{Normal}} → {{More}} → {{Always}} → {{Never}} → {{Less}}; + {{Add}} abre o seletor (famílias, feeling, busca) e traz qualquer som; × tira. Passe o mouse num instrumento pra ouvir (o volume pequeno ao lado começa em 55%).</li>
<li><b>{{Volumes}}</b>: cada parte mais alta, mais baixa ou muda.</li>
<li><b>{{Beat rules}}</b>: refrões (0-4), tamanho dos versos, duração do beat (aproximada: o beat fica perto; acima de 5:00 vai sem refrão), faixa de andamento, tom, intro / outro / ponte. Cada "{{Default}}" mostra seu valor.</li>
<li><b>{{Sound & feel}}</b>: escala, acordes, densidade da melodia, swing, momentos da bateria, pegada, rolos de chimbal, pausas no beat, parada antes do refrão, slides e saturação do 808, som, espaço, abertura, vinil, toques de DJ. Passe o mouse no ? pra ver o que cada um faz.</li>
<li><b>{{Producer character}}</b> (em {{Sound & feel}}): {{Minimal}}, {{Hard}}, {{Melodic}} ou {{Old-school}}. Puxa as escolhas do estúdio pra um lado, dentro do que o gênero permite. {{Off}} = o gênero como ele é. Se um está cinza, não combina com este gênero; a linha embaixo dos botões diz por quê. O que você mesmo ajusta sempre ganha.</li>
<li><b>{{Drum variety}}</b> (em {{Sound & feel}}): cada beat ganha uma bateria própria, e nenhuma batida é igual à outra. {{Same}} = o kit exatamente como é; {{Wide}} = mais diferença. O relatório de cada beat diz o caráter da bateria.</li>
<li><b>{{Room for a voice}}</b>: quanto de cada frase a melodia deixa livre pra cantar ou rimar. {{Off}} = um instrumental. <b>{{Timekeeper}}</b>: o que marca o tempo: chimbal, shaker, vassourinha, pandeiro ou dedos. {{Default}} = cada beat escolhe o seu.</li>
<li><b>{{Extras}}</b> (em {{Sound & feel}}): vocal chops, scratches de DJ, toques de cowbell e percussão de groove: {{Off}}, {{Less}}, {{Normal}} ou {{More}}, por gênero. Vocal chops ficam desligados até você ligar. ▶ toca um exemplo. Em <b>{{Edit a beat}}</b> dá pra baixar, aumentar ou tirar os chops, scratches e cowbell de um beat pronto.</li>
<li><b>{{~Restore our defaults (all genres)}}</b> traz de volta o gosto do estúdio (vem embutido, não tem como perder).</li></ul>
<h4>Ajustes salvos: guarde e compartilhe</h4>
<p><b>{{Save as…}}</b> guarda seus ajustes com um nome em <code>My Beats › Mixer Settings</code>. <b>{{Load settings}}</b> troca pra qualquer um deles (ou pra {{Studio defaults}}); <b>{{Undo load}}</b> traz de volta o que você tinha. <b>{{Share}}</b> abre a pasta: mande o arquivo pra alguém, que usa <b>{{Import}}</b>. Arquivos importados são conferidos; um ruim não estraga nada.</p>
<h4>{{Edit a beat}}</h4>
<p>Escolha um beat feito com o Mixer: mude volumes, silencie partes, troque um instrumento, o kit de bateria ou o 808, ou clique em {{New melody}} numa parte. <b>{{Notes}}</b> mostra as notas de uma parte: clique pra adicionar uma, arraste pra mover ou mudar a duração, e clique em {{Listen}} pra ouvir. Uma mudança num refrão vai pra todos os refrões. É salvo como beat novo (<code>…_mix.mp3</code>); o original fica.</p>
<h4>{{My sounds}}</h4>
<p>O editor de som, seus instrumentos importados e onde cada um toca: veja <b>Sons e instrumentos</b>.</p>`],

["sounds", "Sons e instrumentos", `
<h4>Mais de 80 instrumentos, todos de uso livre</h4>
<p>Cada som é feito em código pelo estúdio (nada gravado de ninguém) ou é uma gravação livre CC0 / de domínio público (VCSL, VSCO 2 CE, Karoryfer: veja CREDITS). Essas licenças deixam você usar os sons em tudo que fizer, também por dinheiro.</p>
<p>O YouTube ainda pode marcar um beat por engano (<b>Content ID</b>), porque outros produtores usam as mesmas gravações livres. Dá pra responder a essa reivindicação: os sons são CC0.</p>
<h4>Escolher e ouvir ({{Create}} + {{Mixer}})</h4>
<ul><li><b>Famílias</b>: {{Keys}}, {{Bells & mallets}}, {{Strings}}, {{Guitars & plucks}}, {{Brass & winds}}, {{Synths}}, {{Choir}}, {{World}} e {{Yours}}. <b>{{For {0}|trap}}</b> (seu gênero) mostra primeiro os sons próprios desse gênero.</li>
<li><b>Feeling</b>: {{Dark}}, {{Bright}}, {{Warm}}, {{Soft}}, {{Hard}}, {{Airy}}: um clique filtra a lista. A busca acha qualquer nome.</li>
<li><b>Passe o mouse pra ouvir</b>: dentro de um gênero, o som toca uma frase curta no andamento e na escala desse gênero.</li>
<li>Um som com borda <b>tracejada</b> é de fora do gênero: continua a um clique, só fica marcado como escolha sua. O estúdio nunca escolhe esses sozinho, então cada gênero mantém a própria identidade.</li>
<li>Alguns sons o estúdio nunca escolhe sozinho em gênero nenhum: os sinos de som metálico (sino, sinos tubulares, sinetas de mão), o cravo e as cordas em trêmolo; e o violão de nylon modelado é trocado pelo violão acústico gravado. Cite o nome ou aumente no Mixer e eles tocam.</li></ul>
<h4>{{My sounds}} ({{Mixer}})</h4>
<ul><li><b>{{Sound editor}}</b>: comece de qualquer som, mexa em {{Tone}}, {{Attack}}, {{Length}}, {{Octave}}, {{Width}}, {{Drive}}, {{Room}}, {{Vibrato}} e {{Level}}, clique em {{Listen}} e depois em <b>{{Save as new sound}}</b>. Só a receita é salva: é pequena e viaja nos ajustes compartilhados.</li>
<li><b>{{Import your own instrument or drum}}</b>: uma gravação de uma nota (tocada pelo teclado todo) ou uma pasta de notas (melhor: um arquivo por nota, com nome tipo <code>C4.wav</code>). Cada arquivo é conferido (a nota, silêncio, distorção, chiado, um estalo no começo, bateria ou ruído) e você recebe um relatório curto. Seus arquivos ficam neste PC em <code>samples\\_mine</code>; nunca são enviados.</li>
<li><b>Seus próprios arquivos de bateria</b>: escolha o arquivo, veja qual peça está acesa (bumbo, caixa, palma, chimbal, chimbal aberto ou aro) e clique em {{Import}}. Um arquivo = uma batida; até 8 arquivos da mesma peça se revezam. O silêncio antes da batida é cortado e ela ganha o nível da bateria do estúdio. Um loop ou uma música é recusado. Depois funciona como qualquer outra peça sua: controles, <b>{{Use it}}</b> e {{Edit a beat}}.</li>
<li><b>Sua escolha, sua responsabilidade</b>: importe só sons que você tem direito de usar. O Beat Lab não verifica de onde vem um som e não se responsabiliza por ele.</li>
<li><b>{{Drums}}</b>: no editor de som, ao escolher um som → <b>{{Drums}}</b> → bumbo, caixa, palma, chimbal, chimbal aberto, aro ou 808, e depois um kit. A bateria tem controles próprios ({{Pitch}}, {{Pitch drop}}, {{Tone}}, {{Body}}, {{Presence}}, {{Snap}}, {{Attack}}, {{Length}}, {{Drive}}, {{Room}}, {{Low cut}}, {{High cut}}, {{Hit variation}}, {{Level}}) e <b>{{Layer with}}</b> mistura a mesma peça de um segundo kit ({{Layer mix}} define quanto). {{Listen}} toca num groove curto com o resto do kit. Sua peça toca no lugar da do kit, exatamente como você fez.</li>
<li><b>{{Play it in}} … {{Use it}}</b>: embaixo de cada som, escolha o gênero (ou todos), a parte e a frequência: <b>{{Always}}</b> (o padrão pros seus sons), {{More}}, {{Normal}} ou {{Less}}; depois clique em <b>{{Use it}}</b>. Até lá, aparece que o som ainda não é usado em lugar nenhum. Onde ele toca aparece logo embaixo; × tira de novo.</li>
<li><b>{{Hear it in a beat}}</b>: abre seu beat mais novo em {{Edit a beat}} com o som já no lugar; clique em {{Make the new version}} pra ouvir. Em {{Edit a beat}} você também pode pôr ou tirar qualquer peça sua de um beat só.</li>
<li>Seus sons também estão em <b>{{Create}}</b> ({{Choose instruments}} → {{Yours}}), e dá pra chamar pelo nome: "a pop beat with meaow". Todo nome é único: se já existe (ou é um instrumento do estúdio), ganha um número.</li>
<li>A avaliação do produtor conta seus sons como escolha sua: nunca tira nota por eles e avisa se afastam o beat do gênero.</li>
<li><b>Compartilhar</b>: sons importados são compartilhados só pelo NOME (quem não tem o arquivo recebe o som próprio do gênero e fica sabendo qual faltou); sons do editor viajam como receita e são refeitos no outro PC. Uma nota curta aparece antes de compartilhar.</li>
<li>{{Remove}} move os arquivos importados pra <code>samples\\_mine\\_to_delete</code>; nada é apagado.</li></ul>`],

["pages", "As outras páginas", `
<table class="g-t">
<tr><td><b>{{Library}}</b></td><td>Todos os seus beats: toque, busque ( / ) por nome, gênero, estilo ou álbum ("g-funk", "gfunk" e "G Funk" funcionam), ordene por {{Beat Lab's own opinion}} ou pela sua nota, álbuns, abra o relatório, mude um beat (a varinha), mostre na pasta. <b>{{Write lyrics}}</b> (a caneta): uma versão nova de um beat abre com a letra que você já escreveu, e <b>{{Copy all}}</b> leva tudo. <b>{{Record your voice}}</b> (o microfone): ponha fones, clique em {{Record}} e rime ou cante em cima do beat. Depois alinhe com o controle de tempo e salve a música. Tudo fica em <code>My Beats › My Voice</code>; o beat não muda.</td></tr>
<tr><td><b>{{Ratings}}</b></td><td>Dê nota aos beats de 1 a 10. Sua nota é a verdade: é ela que calibra a equipe.</td></tr>
<tr><td><b>{{Insights}}</b></td><td>Notas por gênero, suas notas contra as da equipe e o quanto cada jurado ouve como você.</td></tr>
<tr><td><b>{{Health}}</b></td><td>As checagens do próprio estúdio (ferramentas, pastas, samples, disco) e um autoteste. "{{Check the folder}}" move arquivos sem uso pra _to_delete; nada é apagado a não ser que você digite DELETE.</td></tr>
<tr><td><b>{{Settings}}</b></td><td>Idioma (app + relatórios Word), seu apelido e álbum (tags MP3), tag de produtor, pasta dos beats, stems, desempenho, notificações, tema, conectar um app de IA. Quando sai uma versão nova, Criar mostra: <b>{{Update now}}</b> diz o que há de novo e pergunta antes. Seus beats, sons e ajustes ficam como estão.</td></tr>
</table>`],

["files", "Seus arquivos", `
<ul><li><b>My Beats</b>: MP3s de 320 kbps com seu nome, título, gênero, BPM e tom nas tags. Remixes se chamam <code>Song_Genre_Remix.mp3</code>.</li>
<li><b>Reports</b>: todo beat tem um relatório completo (texto + Word, no seu idioma); abra pela biblioteca.</li>
<li><b>{{Export for your music program}}</b>: o botão de exportar num beat (a seta saindo da caixa), ou <b>{{Export}}</b> no Mixer. Pra FL Studio, Ableton, Logic e outros: um WAV por instrumento, as notas MIDI, o beat pronto em WAV e a mix antes da masterização, em <code>My Beats › Pro Exports</code>. Ponha tudo no compasso 1 e use o andamento que está em <code>Read me.txt</code>. Seu beat fica como está. O MIDI traz os slides como pitch bend (alcance 24), a percussão nas notas próprias e os scratches numa faixa só deles.</li>
<li><b>{{To sell or send}}</b> (mesma janela): um MP3 com seu título e capa, uma cópia sem a tag de produtor (MP3 e WAV) pra quem comprar o beat, e uma cópia mais alta como extra. O beat normal (-14 LUFS) continua sendo a melhor master: o Spotify e o YouTube abaixam músicas altas de qualquer jeito.</li>
<li><b>Stems</b> ({{Settings}}, desligado no início): MP3s de bateria / grave / melodia por beat em <code>My Beats › stems</code>.</li>
<li><b>Mixer Settings</b>: seus ajustes salvos, prontos pra compartilhar.</li>
<li><b>Desinstalar</b> mantém seus beats, seus sons e seu gosto, a não ser que você marque pra apagar.</li></ul>`],

["tips", "Dicas e truques", `
<ul>
<li>Depois de cinco notas claras num gênero (8 a 10, ou 1 a 4), os beats novos dele puxam um pouco pro que você curtiu. Entre rascunhos igualmente bons, toca o mais perto do seu gosto. Em {{Settings}}, <b>{{Your ratings}}</b>, dá pra desligar ou fazer esquecer.</li>
<li>Dê nota a todo beat, nem que seja um 4 ou 8 rápido. A equipe chega bem mais perto do seu gosto depois de umas 30 notas.</li>
<li>Faça 3 gêneros de uma vez pra achar um caminho rápido, depois 3 beats do vencedor.</li>
<li>Passe o mouse nos instrumentos antes de escolher: não precisa saber os nomes.</li>
<li>Quase, mas não é isso? {{Change my last beat}} → {{Another take}} mantém o gênero e os ajustes com uma composição nova. "{{Make it better}}" é um take novo na melhor qualidade (a equipe toca três rascunhos e fica com o melhor, por isso demora mais).</li>
<li>Pra voz, ponha a melodia em {{Sparse}} em {{Sound & feel}} e escolha 2 refrões ou versos mais longos em {{Beat rules}}.</li>
<li>Chimbal estalando demais? Abaixe {{Hi-hats}} em {{Volumes}}, ou desligue {{Hi-hat rolls}}.</li>
<li>Quer exatamente o mesmo feeling toda vez? Salve no Mixer e troque entre seus ajustes salvos conforme o projeto.</li>
<li>Remixes soam melhor quando o gênero fica perto do andamento da música; o aviso do produtor diz quais combinam.</li>
<li>Escrevendo em cima de uma música que você ama? {{Beat like a song}} → {{Follow it closely}}: os mesmos acordes e a mesma estrutura, então seus versos e refrões caem onde você espera, com uma melodia novinha.</li>
<li>O nome do arquivo traz os tempos dos refrões: comece seu refrão ali.</li>
<li>PC ocupado? {{Settings}} → {{Performance}} → {{~Balanced (mid-range PC)}}: o estúdio usa o que sobra e seus outros apps continuam lisos.</li>
<li>Atalhos: Ctrl K comandos, Espaço toca (ou aperta o botão onde você está), Tab vai pro próximo, ← → avança e volta, / busca, Ctrl 1-4 páginas.</li>
</ul>`],

["agents", "Deixe um assistente de IA usar", `
<p>Você pede no chat de um app de IA neste PC e o beat aparece nesta janela. É opcional: o Beat Lab funciona inteiro sem isso.</p>
<ol><li>Abra <b>{{Settings}} → {{Connect to an AI app}}</b>. Ele mostra o Claude e o LM Studio se estiverem neste PC. Clique em <b>{{Connect}}</b>; ele diz antes o que muda, e <b>{{Disconnect}}</b> desfaz.</li>
<li>Feche esse app de IA por completo (também nos ícones perto do relógio) e abra de novo.</li>
<li>Peça a ele: <i>"Faça um beat de trap escuro no Beat Lab e depois me diga o que a equipe achou."</i></li></ol>
<ul><li>Ele pode fazer beats e remixes, ler relatórios, mudar uma parte, várias partes ou notas avulsas (sempre salvo como beat novo), usar seus sons e exportar. Não pode apagar nada.</li>
<li>Os pedidos dele esperam na mesma fila que os seus, e ele não para seus trabalhos a não ser que você mande.</li>
<li>O Beat Lab fica neste PC. O que o assistente lê (nomes de arquivos, relatórios) vai pro app de IA que você usa, como tudo naquele chat.</li>
<li>O site do ChatGPT não está na lista: um site não consegue acessar direto um programa no seu PC.</li>
<li>Outro app que aceita <b>MCP</b> (Bionic, Cursor…)? <b>connect_agents.bat</b> na pasta <b>studio</b> do Beat Lab mostra o que colocar lá.</li></ul>`],

["help", "Se algo der errado", `
<ul>
<li><b>"Aquecendo"</b>: o motor está carregando (na primeira vez ele cria os sons de sintetizador, um ou dois minutos). O que você pedir começa sozinho.</li>
<li><b>Está demorando</b>: a barra mostra cada etapa; Parar interrompe na próxima etapa e apaga o beat inacabado.</li>
<li><b>O link não é aceito</b>: copie pelo botão Compartilhar do YouTube. Vídeos privados ou com restrição de idade não podem ser baixados.</li>
<li><b>Sem som ao passar o mouse</b>: aumente o pequeno volume da prévia ao lado dos instrumentos.</li>
<li><b>Seus amigos no Discord não ouvem</b>: se você compartilha só a janela do Beat Lab, o Discord deixa o som de fora, porque o Windows o toca em um programa separado. Compartilhe a <b>tela inteira</b> com o som ligado.</li>
<li><b>Algo quebrou</b>: Saúde → Rodar checagem. Não resolveu? Abra Setup → Repair: ele confere cada etapa de novo e baixa só o que falta.</li>
</ul>`],
],
ru: [
["start", "Начни отсюда", `
<p>MooNxShaDoOW's Beat Lab пишет биты и играет их на инструментах прямо на твоём ПК - звук сыгран, а не сгенерирован. После установки новым битам интернет не нужен;
он нужен для ссылок на песни, ремиксов и поиска песни. Бит - за три клика:</p>
<ol><li><b>Создать</b> - выбери, что хочешь сделать (новый бит, ремикс…), потом жанр и всё остальное, что нравится.</li>
<li><b>Сделать</b> - или <b>Удиви меня</b>, если не знаешь, что выбрать: возьмётся жанр, которого не было в твоих последних битах. Бит напишут, сыграют, сведут и проверят (несколько минут, без видеокарты NVIDIA дольше). Студия занята? Бит подождёт в очереди.</li>
<li><b>Послушать и оценить</b> - в разделе «Библиотека» или «Оценки» поставь от 1 до 10. По твоим оценкам команда учится твоему вкусу.</li></ol>
<p class="g-tip">Печатать ничего не надо: вставлять нужно только ссылку на песню (есть кнопка «Вставить»). Лучше всего работает YouTube;
если YouTube на несколько часов блокирует загрузки, вставь ссылку на ту же песню из Spotify, Apple Music, Deezer или SoundCloud.
Бит, который должен быть по песне, никогда не подменяется обычным битом в жанре - если песню не удалось получить, ничего не делается, и тебе скажут почему.</p>`],

["make", "Что здесь можно сделать", `
<table class="g-t">
<tr><td><b>{{New beat}}</b></td><td>До 3 жанров сразу (по одному биту) или до 3 битов в одном жанре. Добавь настроение, до 3 инструментов, темп и тональность, длину (от 2:00 до 10:00) и число припевов (дольше 5:00 бит играет без припевов), «{{Hook early}}», «{{Best quality}}». 12 жанров: drill, trap, phonk, rage, plugg, g-funk, boom bap, lo-fi, hip hop, r&b, pop, house. Строка под жанром говорит, как он звучит. Выбери один жанр, и под ним появятся его стили: Jersey club, Detroit, Milwaukee, crunk (trap) - UK, New York, Chicago, Jersey, jerk drill (drill) - drift, Brazilian, Memphis (phonk) - pluggnB, dark plugg, jerk (plugg) - 90s g-funk (g-funk) - jazz rap (boom bap) - jazzhop (lo-fi) - modern West Coast, New Orleans bounce (hip hop) - neo soul, trap soul, new jack swing (r&b) - synth-pop, dance pop (pop) - deep, tech, afro house (house). В библиотеке биты house лежат в pop.</td></tr>
<tr><td><b>{{Beat like a song}}</b></td><td>Вставь ссылку на песню (YouTube, Spotify, Apple Music, Deezer или SoundCloud) или нажми <b>{{Use a song file}}</b> и выбери песню на этом ПК: получится НОВЫЙ бит с темпом, тональностью и ощущением песни. Включи <b>{{Follow it closely}}</b>, и он сыграет ещё и аккорды песни и повторит её строение (где идут куплеты и припевы). Мелодия никогда не копируется. Твои настройки микшера не участвуют - решает песня. Если ссылка не подходит, ничего не делается, и приложение попросит песню другим способом.</td></tr>
<tr><td><b>{{Remix a song}}</b> <em class="b-exp">{{Experimental}}</em></td><td>Вокал остаётся; студия играет новый жанр в темпе, на аккордах и по структуре самой песни. До 3 жанров за раз.</td></tr>
<tr><td><b>{{Swap instruments}}</b> <em class="b-exp">{{Experimental}}</em></td><td>Барабаны и вокал песни остаются; выбранные тобой инструменты заново играют её аккорды и мелодию.</td></tr>
<tr><td><b>{{Change my last beat}}</b></td><td>{{Another take}}, {{Make it better}} или темнее / ярче / больше баса / меньше баса / припевы мощнее / куплеты свободнее / барабаны плотнее / шире / громче / тише - можно несколько сразу, и для каждого <b>насколько</b> ({{A little}}, {{Normal}}, {{A lot}}). Если битов больше одного, выбираешь какой; палочка у любого бита в библиотеке → <b>{{More control}}</b> открывает ту же панель для него. <b>{{Open in the Mixer}}</b> - в одном клике: громкость, инструменты или новая мелодия. Оригинал всегда сохраняется. <b>{{Part by part}}</b> меняет несколько вещей сразу: оставь барабаны, возьми новую мелодию, дай басу другой звук (наведи мышь на звук, чтобы услышать) и добавь быструю правку - всё в одной новой версии, а то, что оставлено, играет точно как раньше. Изменение остаётся с битом: открой его в микшере или экспортируй - он по-прежнему темнее, и каждый припев такой мощный, каким ты его сделал.</td></tr>
<tr><td><b>{{Check a song}}</b></td><td>Команда оценит твой последний бит или изучит песню с YouTube (жанр, темп, тональность, структуру).</td></tr>
</table>`],

["words", "Что значат слова", `
<table class="g-t">
<tr><td><b>{{Hook}}</b></td><td>Часть, которую все запоминают и подпевают (припев). В большинстве битов она звучит 2 или 3 раза.</td></tr>
<tr><td><b>{{Verse}}</b></td><td>Более длинная часть между припевами, где есть место для рэпа или пения.</td></tr>
<tr><td><b>808</b></td><td>Глубокий длинный бас трэпа и дрилла, назван в честь старой драм-машины. Его больше чувствуешь, чем слышишь - маленькие динамики телефона его почти не играют.</td></tr>
<tr><td><b>BPM</b></td><td>Удары в минуту: насколько бит быстрый. 75 - медленно, 140 - быстро.</td></tr>
<tr><td><b>{{Key}}</b></td><td>Главная нота и настроение мелодии, например Am. Маленькая m значит минор, он часто звучит темнее; без неё - мажор. По тональности певцы находят бит под свой голос.</td></tr>
<tr><td><b>Stems</b></td><td>Бит отдельными файлами - барабаны, бас, мелодия, - чтобы ты или звукорежиссёр могли свести их сами.</td></tr>
<tr><td><b>Master</b></td><td>Готовый файл: последний шаг выравнивает звук и доводит его до громкости, с которой играют Spotify и YouTube.</td></tr>
</table>`],

["how", "Как делается бит", `
<ol><li><b>План.</b> ДНК жанра (диапазон темпа, рисунок барабанов, стиль 808, аккорды, инструменты) плюс твои настройки микшера и то, что ты выбрал. Последние биты студия помнит, поэтому следующий берёт другую форму, другой набор барабанов и другую последовательность аккордов.</li>
<li><b>Композитор пишет</b> аккорды (из запаса самого жанра, непохожие на твои последние биты), мелодию под эти аккорды, подголосок, бас / 808 и барабаны - каждые 4 такта что-то меняется.</li>
<li><b>Играют настоящие инструменты</b>: свободные библиотеки сэмплов CC0 (Versilian, Karoryfer) и собственные синтезаторы студии. <b>Session Player</b> из команды играет каждую партию так, как музыканты играют на этом инструменте в этом жанре: струнные и духовые легато (духовые дышат), гитарные аккорды боем, а линии с хаммер-онами, клавиши мягко и с раскатом, свист g-funk скользит; дрилл, трэп и поп точно по сетке, бум-бэп, лоу-фай, r&b и g-funk чуть позади; и у инструментов каждого жанра своя окраска. Пианино меняет педаль вместе с гармонией (с настоящим звуком отпускания клавиш), струнные, духовые и голоса чуть расходятся на несколько центов, как у живых музыкантов, тихая нота темнее громкой даже у звука с одним слоем, а записанные звуки идут раньше смоделированных. <b>{{Human feel}}</b> в микшере ({{Sound & feel}}) делает игру собраннее или свободнее. Строка Session Player в отчёте говорит, как бит сыгран. (Знания взяты из руководств продюсеров и музыкантов - источники лежат в <code>session_player.py</code>.) <b>{{Producer}}</b> работает рядом: каждая мелодическая партия ставится по тому, насколько громко она звучит на самом деле, срез низов оставляет низ для 808 и баса, а остальные партии уступают место там, где поёт главная мелодия. <b>Настроение</b>, которое ты выбрал, меняет саму музыку: тональность, аккорды, скорость, мелодию и инструменты, но всегда в рамках жанра. Смоделированные инструменты студии (Rhodes, Wurlitzer, орган, музыкальная шкатулка, челеста, игрушечное пианино, хор, аккордеон, гармоника, стилпан, хэндпан) построены по тому, как звучат настоящие, - Rhodes рычит, только если ударить сильно. Команда пишет на бумаге 16 черновиков и играет только тот, на котором сошлась ({{Best quality}} играет три и оставляет лучший по звуку). Если жанров несколько, следующий бит уже играется, пока этот проходит мастеринг; перед каждым битом студия смотрит, насколько занят ПК и как горяча видеокарта, и притормаживает, когда нужно ({{Settings}} - {{Performance}} - {{~Light (older or busy PC)}} никогда не делает два дела сразу).</li>
<li><b>Свои барабаны</b>: хай-хэты, шейкер, открытый хэт, римшот, бочка, малый и хлопок делаются только для этого бита - из настоящих ударов или с нуля, - и студия оставляет те, что меньше всего похожи на твои последние 40 битов. Хэты каждый раз вступают в другом месте. (В отчёте написано, что держит ритм.)</li>
<li><b>Сведение и мастер</b>: каждый инструмент балансируется и эквализируется отдельно (никогда не весь микс), с прицелом на настоящие записи жанра - каждый бит по балансу одной реальной песни, чтобы биты отличались друг от друга, как пластинки, - а потом мастеринг до уровня Spotify и YouTube (-14 LUFS, пики ниже -2 дБ).</li>
<li><b>Команда слушает</b> и пишет отчёт, который ты видишь (ниже).</li></ol>
<p><b>Форма песни:</b> около 3:30 или близко к длине из микшера (до 10:00; дольше 5:00 без припевов), всегда с естественными частями: интро, куплеты и <b>2 или 3 припева</b> (в половине битов так, в половине так). Первый припев начинается между 0:30 и 1:00. Бит с 2 припевами оставляет длинный свободный третий куплет для пения или рэпа, а его слои сменяют друг друга, чтобы он не стоял на месте. Один звук есть только у припевов, куплеты постепенно наполняются, к каждому припеву бит подходит по-своему, а последний аккорд дозвучивает до конца. Имя файла подскажет, где вступать: <code>Trap_140BPM_Am_Hook1@45s_Hook2@115s.mp3</code>.</p>`],

["remix", "Ремиксы (экспериментально)", `
<p class="g-tip">Честно: ремиксы экспериментальные. Вокал, вынутый из готовой песни, никогда не бывает таким чистым, как студийная акапелла, а новые аккорды не всегда идеально ложатся под певца - поэтому от песни к песне выходит по-разному. Главное в Beat Lab - новые биты. Хочешь улучшить ремиксы - код открыт (MIT), смотри README.</p>
<ul><li>Песня делится на вокал, барабаны, бас и музыку; вокал чистится, чтобы старая музыка не просачивалась.</li>
<li>Новый бит строится на ударах самой песни: её темп измеряется с точностью 0,005 BPM, а сетка цепляется за бочку и малый, так что рэп остаётся в ритме.</li>
<li>Если темп песни далёк от жанра (песня 91 BPM как трэп), её, когда можно, слегка ускоряют или замедляют (высота не меняется), а продюсер подскажет, какие жанры подходят больше.</li>
<li>Припев самой песни находится (по тексту или по повторам) и звучит как припев.</li></ul>
<p class="g-tip">Лучше всего: песни с чётким битом и жанр близко к темпу песни. Нужен исходный грув? Возьми {{Swap instruments}}.</p>
<p>Вокал и песня по-прежнему принадлежат владельцам: спроси их, прежде чем публиковать или продавать ремикс или замену.</p>`],

["reviews", "Как считаются оценки", `
<p>Каждый бит получает <b>вердикт</b>, <b>команду</b> из семи и одну оценку: <b>{{Beat Lab's own opinion}}</b>. Это мнение программы, и рядом всегда самое слабое место бита; твоя оценка стоит отдельно, и решают твои уши. Смотри сначала сюда - эта оценка точнее всего совпала с оценками автора (r = 0,82).</p>
<h4>1. Вердикт критика ({{GOOD}} / {{WEAK}} / {{BAD}})</h4>
<p>Он измеряет бит - громкость, пики, щелчки, фазу, ширину стерео, низ и верх по сравнению с настоящими записями жанра, насколько поднимаются припевы, насколько ровный грув - и слушает его ИИ-моделью: похоже ли это на жанр, который ты просил (по сравнению с эталонными песнями жанра и твоими примерами)? У каждой проблемы свой вес:</p>
<table class="g-t"><tr><td>2</td><td>не тот жанр («NOT TRAP YET»), мутный или тонкий низ</td></tr>
<tr><td>1</td><td>щелчки или сбои, резкие щёлкающие хэты, фаза, громкость, припевы без подъёма, похоже на то, что ты забраковал</td></tr>
<tr><td>½</td><td>мелочи: узко, вяло или глухо, микс отличается от эталонов</td></tr></table>
<p><b>{{GOOD}}</b> = меньше 1 · <b>{{WEAK}}</b> = от 1 до 2,5 · <b>{{BAD}}</b> = 3 и больше, или проблема с жанром плюс что угодно ещё. Оценка критика из 10 = 10 - 1,5 × вес, в пределах вердикта ({{GOOD}} 8-10, {{WEAK}} 5-7, {{BAD}} 1-5).</p>
<p class="g-tip">Модель считает сэмплированные инструменты «нечистыми», как бы они ни звучали, а её «грув» не слышит время (мы нарочно сыграли мимо ритма, и число выросло) - поэтому для новых битов её цифры чистоты, удара и грува показываются, но никогда не считаются. Ритм и фальшивые ноты проверяются по самим нотам, ещё до игры. Для ремиксов эти цифры считаются (там бывает настоящая ИИ-смазанность).</p>
<h4>2. Команда (семь судей, от 1 до 10)</h4>
<p>{{Producer}} (аранжировка, ДНК жанра) · {{Listener}} (качает ли, движется ли) · {{Singer}} (место для голоса) · {{Rapper}} (ритм, темп для флоу, такты до припева) · DJ (интро, аутро, дропы, диапазон темпа) · {{Engineer}} (мастер) · A&R (зайдёт ли это людям). <b>{{Team verdict}}</b> - их среднее, где больше весит тот, кто слышит как ты.</p>
<h4>3. {{Beat Lab's own opinion}} - одна главная оценка</h4>
<p>½ × оценка критика + ½ × среднее команды, потом: резкие щёлкающие хэты -1,5, тикающие хэты -0,5 и -0,5 за каждую находку специалистов (в большинстве частей нет характерного инструмента, часть уходит от эталона…). Вердикт {{BAD}} не даёт подняться выше 5. Округляется до ½. Всегда называется ОДНО самое слабое место (или сказано, что важных нет).</p>
<h4>4. Твой выбор и твои уши</h4>
<ul><li><b>Твои настройки микшера никогда не считаются против бита.</b> Узкое стерео, тёмный тон, без припевов, без интро, свой темп или длина, хэты погромче, другие инструменты… отмечены как твой выбор в микшере и не считаются.</li>
<li><b>Звуки не из жанра - тоже твой выбор.</b> Сама студия их никогда не берёт, поэтому баллы за них не снимаются. Оценка просто скажет, куда они уводят бит - например, что твой уд уводит его от трэпа в сторону попа.</li>
<li><b>Твои оценки решают, кто важен.</b> Каждая оценка от 1 до 10 меняет вес судей: примерно после 30 оценок те, кто с тобой не согласен, значат намного меньше ({{Insights}} показывает, насколько каждый с тобой совпадает).</li></ul>`],

["mixer", "Микшер", `
<h4>Настройки жанров - твой вкус для каждого нового бита</h4>
<ul><li><b>{{All genres}}</b>, один жанр или один из его стилей (второй ряд). Побеждает более узкое: стиль важнее жанра, жанр важнее «{{All genres}}». У house своя страница; настройки pop на неё не действуют. Точка отмечает то, что ты изменил.</li>
<li><b>{{Instruments}}</b>: клик переключает {{Normal}} → {{More}} → {{Always}} → {{Never}} → {{Less}}; + {{Add}} открывает выбор (семейства, ощущение, поиск) и добавляет любой звук; × убирает его. Наведи мышь на инструмент, чтобы услышать (маленькая громкость рядом сначала стоит на 55%).</li>
<li><b>{{Volumes}}</b>: каждая партия громче, тише или без звука.</li>
<li><b>{{Beat rules}}</b>: припевы (0-4), длина куплета, длина бита (примерно - бит выйдет близко к ней; дольше 5:00 без припевов), диапазон темпа, тональность, интро / аутро / бридж. Каждое «{{Default}}» показывает своё значение.</li>
<li><b>{{Sound & feel}}</b>: лад, аккорды, плотность мелодии, свинг, ударные моменты, удар, дроби хай-хэтов, пропуски бита, пауза перед припевом, слайды и перегруз 808, тон, пространство, ширина, винил, диджейские штрихи. Наведи на ?, чтобы узнать, что делает каждое.</li>
<li><b>{{Producer character}}</b> (в «{{Sound & feel}}»): {{Minimal}}, {{Hard}}, {{Melodic}} или {{Old-school}}. Склоняет выбор студии в одну сторону в рамках жанра. {{Off}} = жанр как есть. Серый не подходит этому жанру; строка под кнопками говорит почему. То, что ты поставил сам, всегда побеждает.</li>
<li><b>{{Drum variety}}</b> (в «{{Sound & feel}}»): у каждого бита свои барабаны, и нет двух одинаковых ударов. {{Same}} = набор точно как есть; {{Wide}} = больше разницы. В отчёте каждого бита назван характер его барабанов.</li>
<li><b>{{Room for a voice}}</b>: сколько места мелодия оставляет певцу или рэперу в каждой фразе. {{Off}} = инструментал. <b>{{Timekeeper}}</b>: что держит ритм - хай-хэт, шейкер, щётка, бубен или пальцы. {{Default}} = каждый бит выбирает сам.</li>
<li><b>{{Extras}}</b> (в «{{Sound & feel}}»): вокальные чопы, DJ-скретчи, ковбелл и грув-перкуссия - {{Off}}, {{Less}}, {{Normal}} или {{More}}, для каждого жанра. Вокальные чопы выключены, пока ты их не включишь. ▶ играет пример. В разделе <b>{{Edit a beat}}</b> чопы, скретчи и ковбелл готового бита можно сделать тише, громче или убрать.</li>
<li><b>{{~Restore our defaults (all genres)}}</b> возвращает вкус самой студии (он встроен, потерять его нельзя).</li></ul>
<h4>Сохранённые настройки - храни их и делись ими</h4>
<p><b>{{Save as…}}</b> сохраняет твои настройки под именем в <code>My Beats › Mixer Settings</code>. <b>{{Load settings}}</b> переключает на любые из них (или на «{{Studio defaults}}»); <b>{{Undo load}}</b> возвращает то, что было. <b>{{Share}}</b> открывает папку - отправь файл другу, а он нажмёт <b>{{Import}}</b>. Импортированные файлы проверяются; плохой ничего не сломает.</p>
<h4>{{Edit a beat}}</h4>
<p>Выбери бит, сделанный с микшером: меняй громкость, глуши партии, замени инструмент, барабаны или 808, или нажми «{{New melody}}» для одной партии. <b>{{Notes}}</b> показывает ноты партии: клик добавляет ноту, перетаскивание двигает её или меняет длину, а «{{Listen}}» даёт послушать. Изменение в одном припеве попадает во все припевы. Сохраняется новый бит (<code>…_mix.mp3</code>) - оригинал остаётся.</p>
<h4>{{My sounds}}</h4>
<p>Редактор звука, твои импортированные инструменты и где каждый играет - смотри <b>Звуки и инструменты</b>.</p>`],

["sounds", "Звуки и инструменты", `
<h4>Больше 80 инструментов, все можно использовать свободно</h4>
<p>Каждый звук либо сделан студией в коде (ни у кого не записан), либо это свободная запись CC0 / общественное достояние (VCSL, VSCO 2 CE, Karoryfer - смотри CREDITS). Эти лицензии разрешают использовать звуки в чём угодно, в том числе за деньги.</p>
<p>YouTube всё равно может по ошибке пометить бит (<b>Content ID</b>), потому что другие продюсеры берут те же свободные записи. На такую претензию можно ответить: звуки под CC0.</p>
<h4>Как выбирать и слушать ({{Create}} + {{Mixer}})</h4>
<ul><li><b>Семейства</b>: {{Keys}}, {{Bells & mallets}}, {{Strings}}, {{Guitars & plucks}}, {{Brass & winds}}, {{Synths}}, {{Choir}}, {{World}} и {{Yours}}. <b>{{For {0}|trap}}</b> (твой жанр) сначала показывает звуки самого жанра.</li>
<li><b>Ощущение</b>: {{Dark}}, {{Bright}}, {{Warm}}, {{Soft}}, {{Hard}}, {{Airy}} - один клик фильтрует список. Поиск найдёт любое имя.</li>
<li><b>Наведи и слушай</b>: внутри жанра звук играет короткую фразу в его темпе и ладу.</li>
<li>Звук в <b>пунктирной</b> рамке не из этого жанра: он всё так же в одном клике, просто отмечен как твой выбор. Сама студия такие не берёт, поэтому у каждого жанра остаётся своё лицо.</li>
<li>Некоторые звуки студия сама не берёт ни в одном жанре - металлически звенящие колокола (колокол, трубчатые колокола, ручные колокольчики), клавесин и тремоло струнных, - а вместо смоделированной нейлоновой гитары звучит записанная акустическая. Назови их или прибавь в микшере, и они сыграют.</li></ul>
<h4>{{My sounds}} ({{Mixer}})</h4>
<ul><li><b>{{Sound editor}}</b>: начни с любого звука, подвигай {{Tone}}, {{Attack}}, {{Length}}, {{Octave}}, {{Width}}, {{Drive}}, {{Room}}, {{Vibrato}} и {{Level}}, нажми «{{Listen}}», потом <b>{{Save as new sound}}</b>. Сохраняется только рецепт - он маленький и передаётся вместе с настройками.</li>
<li><b>{{Import your own instrument or drum}}</b>: запись одной ноты (она растянется на всю клавиатуру) или папка с нотами (лучше: по файлу на ноту, с именем вроде <code>C4.wav</code>). Каждый файл проверяется - нота, тишина, перегруз, шипение, щелчок в начале, барабан или шум, - и ты получаешь короткий отчёт. Файлы остаются на этом ПК в <code>samples\\_mine</code>; они никогда не выгружаются.</li>
<li><b>Свои файлы ударных</b>: выбери файл, посмотри, какой барабан подсвечен (бочка, малый, хлопок, хай-хэт, открытый хэт или римшот), и нажми «{{Import}}». Один файл = один удар; до 8 файлов одного барабана чередуются. Тишина перед ударом обрезается, а громкость становится как у барабанов студии. Луп или песня не подойдут. Дальше всё как с другими твоими барабанами: ползунки, <b>{{Use it}}</b> и «{{Edit a beat}}».</li>
<li><b>Твой выбор, твоя ответственность</b>: импортируй только те звуки, которые имеешь право использовать. Beat Lab не проверяет, откуда звук, и не отвечает за него.</li>
<li><b>{{Drums}}</b>: в редакторе звука при выборе звука → <b>{{Drums}}</b> → бочка, малый, хлопок, хай-хэт, открытый хэт, римшот или 808, потом набор. У барабанов свои ползунки - {{Pitch}}, {{Pitch drop}}, {{Tone}}, {{Body}}, {{Presence}}, {{Snap}}, {{Attack}}, {{Length}}, {{Drive}}, {{Room}}, {{Low cut}}, {{High cut}}, {{Hit variation}}, {{Level}}, - а <b>{{Layer with}}</b> подмешивает тот же барабан из второго набора ({{Layer mix}} задаёт сколько). «{{Listen}}» играет его в коротком груве с остальным набором. Твой барабан играет вместо барабана набора, точно таким, каким ты его сделал.</li>
<li><b>{{Play it in}} … {{Use it}}</b>: под каждым звуком выбери жанр (или все), партию и как часто - <b>{{Always}}</b> (так по умолчанию для твоих звуков), {{More}}, {{Normal}} или {{Less}}, - и нажми <b>{{Use it}}</b>. До этого там написано, что звук пока нигде не используется. Где он играет, видно прямо под ним; × убирает.</li>
<li><b>{{Hear it in a beat}}</b>: открывает твой самый новый бит в разделе «{{Edit a beat}}», звук уже на месте - нажми «{{Make the new version}}», чтобы услышать. В «{{Edit a beat}}» можно ещё включить или убрать любой свой барабан в одном бите.</li>
<li>Твои звуки есть и в <b>{{Create}}</b> ({{Choose instruments}} → {{Yours}}), и их можно назвать по имени: "a pop beat with meaow". Каждое имя уникально - если занято (или так зовут инструмент студии), добавится номер.</li>
<li>Отзыв продюсера считает твои звуки твоим выбором - он никогда не снижает за них оценку и скажет, если они уводят бит от жанра.</li>
<li><b>Обмен</b>: импортированные звуки передаются только по ИМЕНИ (друг без файла получит звук самого жанра и узнает, какого не хватило); звуки из редактора едут рецептом и собираются заново на его ПК. Перед отправкой появится короткая подсказка.</li>
<li>«{{Remove}}» переносит импортированные файлы в <code>samples\\_mine\\_to_delete</code> - ничего не удаляется.</li></ul>`],

["pages", "Остальные страницы", `
<table class="g-t">
<tr><td><b>{{Library}}</b></td><td>Все твои биты: слушай, ищи ( / ) по имени, жанру, стилю или альбому («g-funk», «gfunk» и «G Funk» - всё подойдёт), сортируй по «{{Beat Lab's own opinion}}» или по своей оценке, альбомы, открывай отчёт, меняй бит (палочка), показывай в папке. <b>{{Write lyrics}}</b> (ручка): новая версия бита открывается с текстом, который ты уже написал, а <b>{{Copy all}}</b> забирает всё. <b>{{Record your voice}}</b> (микрофон): надень наушники, нажми «{{Record}}» и читай или пой под бит. Потом подгони ползунком по времени и сохрани песню. Всё попадает в <code>My Beats › My Voice</code>; сам бит не меняется.</td></tr>
<tr><td><b>{{Ratings}}</b></td><td>Ставь битам от 1 до 10. Твоя оценка - правда, по ней настраивается команда.</td></tr>
<tr><td><b>{{Insights}}</b></td><td>Оценки по жанрам, твои оценки против команды и насколько каждый судья слышит как ты.</td></tr>
<tr><td><b>{{Health}}</b></td><td>Проверки самой студии (инструменты, папки, сэмплы, диск) и самотест. «{{Check the folder}}» переносит ненужные файлы в _to_delete - удалится что-то, только если ты напечатаешь DELETE.</td></tr>
<tr><td><b>{{Settings}}</b></td><td>Язык (приложение + отчёты Word), твой ник и альбом (теги MP3), тег продюсера, папка битов, стемы, производительность, уведомления, тема, подключение ИИ-приложения. Когда выходит новая версия, её покажет страница «Создать»: <b>{{Update now}}</b> расскажет, что нового, и сначала спросит. Твои биты, звуки и настройки останутся как есть.</td></tr>
</table>`],

["files", "Твои файлы", `
<ul><li><b>My Beats</b>: MP3 320 кбит/с с твоим именем, названием, жанром, BPM и тональностью в тегах. Ремиксы называются <code>Song_Genre_Remix.mp3</code>.</li>
<li><b>Reports</b>: у каждого бита есть полный отчёт (текст + Word, на твоём языке) - открой его из библиотеки.</li>
<li><b>{{Export for your music program}}</b>: кнопка экспорта у бита (стрелка из коробки) или <b>{{Export}}</b> в микшере. Для FL Studio, Ableton, Logic и других: по WAV на инструмент, MIDI-ноты, готовый бит в WAV и микс до мастеринга, в <code>My Beats › Pro Exports</code>. Поставь всё на такт 1 и выстави темп из <code>Read me.txt</code>. Сам бит не меняется. В MIDI слайды записаны как pitch bend (диапазон 24), перкуссия на своих нотах, а скретчи на отдельной дорожке.</li>
<li><b>{{To sell or send}}</b> (то же окно): MP3 с твоим названием и обложкой, копия без тега продюсера (MP3 и WAV) для того, кто покупает бит, и копия погромче в придачу. Обычный бит (-14 LUFS) остаётся лучшим мастером: Spotify и YouTube всё равно приглушают громкие песни.</li>
<li><b>Stems</b> ({{Settings}}, сначала выключено): MP3 барабанов / баса / мелодии для каждого бита в <code>My Beats › stems</code>.</li>
<li><b>Mixer Settings</b>: твои сохранённые настройки, готовые к отправке.</li>
<li><b>Удаление программы</b> оставляет твои биты, твои звуки и твой вкус, если ты сам их не отметишь.</li></ul>`],

["tips", "Советы и хитрости", `
<ul>
<li>После пяти чётких оценок в жанре (от 8 до 10 или от 1 до 4) новые биты в нём чуть склоняются к тому, что тебе понравилось. Из одинаково хороших черновиков играется тот, что ближе к твоему вкусу. {{Settings}}, <b>{{Your ratings}}</b> - там это выключается или забывается.</li>
<li>Оценивай каждый бит - хоть быстрой четвёркой или восьмёркой. Примерно после 30 оценок команда заметно ближе к твоему вкусу.</li>
<li>Сделай сразу 3 жанра, чтобы быстро найти направление, а потом 3 бита в том, что победил.</li>
<li>Наводи мышь на инструменты перед выбором - названия знать не нужно.</li>
<li>Почти, но не то? {{Change my last beat}} → {{Another take}} сохраняет жанр и настройки, а музыка новая. «{{Make it better}}» - новый вариант в лучшем качестве (команда играет три черновика и оставляет лучший, поэтому это дольше).</li>
<li>Для вокала поставь мелодию на «{{Sparse}}» в «{{Sound & feel}}» и выбери 2 припева или куплеты подлиннее в «{{Beat rules}}».</li>
<li>Хэты слишком щёлкают? Убавь «{{Hi-hats}}» в «{{Volumes}}» или выключи «{{Hi-hat rolls}}».</li>
<li>Нужно каждый раз точно то же ощущение? Сохрани его в микшере и переключайся между своими настройками под каждый проект.</li>
<li>Ремиксы звучат лучше, когда жанр близок к темпу песни - продюсер подскажет, какие подходят.</li>
<li>Пишешь на песню, которую любишь? {{Beat like a song}} → {{Follow it closely}}: те же аккорды и то же строение, так что куплеты и припевы встанут там, где ты ждёшь, - с совершенно новой мелодией.</li>
<li>В имени файла есть время припевов - начинай припев там.</li>
<li>ПК занят? {{Settings}} → {{Performance}} → {{~Balanced (mid-range PC)}}: студия берёт то, что осталось, а другие программы не тормозят.</li>
<li>Клавиши: Ctrl K команды, Пробел воспроизведение (или нажать кнопку, на которой ты стоишь), Tab к следующей, ← → перемотка, / поиск, Ctrl 1-4 страницы.</li>
</ul>`],

["agents", "Пусть этим пользуется ИИ-помощник", `
<p>Ты просишь в чате ИИ-приложения на этом ПК, и бит появляется в этом окне. Это по желанию: Beat Lab полностью работает и без него.</p>
<ol><li>Открой <b>{{Settings}} → {{Connect to an AI app}}</b>. Там видны Claude и LM Studio, если они есть на этом ПК. Нажми <b>{{Connect}}</b>; сначала будет сказано, что изменится, а <b>{{Disconnect}}</b> всё вернёт.</li>
<li>Закрой это ИИ-приложение полностью (и среди значков у часов тоже) и открой снова.</li>
<li>Попроси его: <i>«Сделай мне тёмный трэп-бит в Beat Lab, а потом скажи, что думает команда.»</i></li></ol>
<ul><li>Он умеет делать биты и ремиксы, читать отчёты, менять одну партию, несколько партий или отдельные ноты (всегда сохраняется новый бит), брать твои звуки и экспортировать. Удалить он ничего не может.</li>
<li>Его задачи ждут в той же очереди, что и твои, и твою работу он не остановит, пока ты сам не скажешь.</li>
<li>Beat Lab остаётся на этом ПК. То, что помощник читает (имена файлов, отчёты), уходит в ИИ-приложение, которым ты пользуешься, как и всё в том чате.</li>
<li>Сайта ChatGPT в списке нет: сайт не может напрямую достучаться до программы на твоём ПК.</li>
<li>Другое приложение с поддержкой <b>MCP</b> (Bionic, Cursor…)? <b>connect_agents.bat</b> в папке <b>studio</b> у Beat Lab покажет, что туда вписать.</li></ul>`],

["help", "Если что-то пошло не так", `
<ul>
<li><b>«разогрев»</b>: движок загружается (при первом запуске создаются звуки синтезатора, это минута-две). Всё, что попросишь, начнётся само.</li>
<li><b>Долго делается</b>: на полосе виден каждый шаг; «Стоп» остановит работу на следующем шаге и удалит недоделанный бит.</li>
<li><b>Ссылка не принимается</b>: скопируй её через кнопку «Поделиться» на YouTube. Приватные видео и видео с возрастным ограничением скачать нельзя.</li>
<li><b>Нет звука при наведении</b>: прибавь маленькую громкость прослушки рядом с инструментами.</li>
<li><b>Друзья в Discord не слышат звук</b>: если показывать только окно Beat Lab, Discord не передаёт его звук: Windows проигрывает его в отдельной программе. Показывай <b>весь экран</b> с включённым звуком.</li>
<li><b>Что-то сломалось</b>: Состояние → Запустить проверку. Не помогло? Открой Setup → Repair: он заново проверит каждый шаг и скачает только то, чего не хватает.</li>
</ul>`],
],
ur: [
["start", "یہاں سے شروع کرو", `
<p>MooNxShaDoOW's Beat Lab تمہارے پی سی پر ہی بیٹس لکھتا ہے اور انہیں انسٹرومنٹس پر بجاتا ہے - آڈیو بجائی جاتی ہے، جنریٹ نہیں ہوتی۔ ایک بار انسٹال ہو جائے تو نئی بیٹس کے لیے انٹرنیٹ نہیں چاہیے؛
گانے کے لنک، ریمکس اور گانا ڈھونڈنے کے لیے چاہیے۔ تین کلک میں بیٹ:</p>
<ol><li><b>بناؤ</b> - چنو کیا کرنا ہے (نئی بیٹ، ریمکس…)، پھر ژانر اور جو کچھ تمہیں پسند ہو۔</li>
<li><b>بناؤ</b> کا بٹن دباؤ - یا <b>سرپرائز دو</b>، اگر سمجھ نہ آئے کہ کیا چنیں: یہ ایسا ژانر لیتا ہے جو تمہاری پچھلی بیٹس میں نہیں تھا۔ بیٹ لکھی، بجائی، مکس اور چیک کی جاتی ہے (چند منٹ، NVIDIA گرافکس کارڈ کے بغیر زیادہ)۔ ابھی مصروف ہے؟ تو بیٹ قطار میں انتظار کرتی ہے۔</li>
<li><b>سنو اور ریٹنگ دو</b> - لائبریری یا ریٹنگز میں اسے 1-10 دو۔ تمہاری ریٹنگز سے ٹیم تمہاری پسند سیکھتی ہے۔</li></ol>
<p class="g-tip">کچھ ٹائپ نہیں کرنا: پیسٹ صرف گانے کا لنک کرنا ہوتا ہے (پیسٹ کا بٹن موجود ہے)۔ YouTube سب سے اچھا چلتا ہے؛
اگر YouTube چند گھنٹوں کے لیے ڈاؤن لوڈ روک دے تو اسی گانے کا Spotify، Apple Music، Deezer یا SoundCloud لنک پیسٹ کرو۔
جو بیٹ کسی گانے کے مطابق بننی ہو، اس کی جگہ کبھی ژانر کی عام بیٹ نہیں دی جاتی - گانا نہ مل سکے تو کچھ نہیں بنتا اور تمہیں وجہ بتائی جاتی ہے۔</p>`],

["make", "یہ کیا کیا بنا سکتا ہے", `
<table class="g-t">
<tr><td><b>{{New beat}}</b></td><td>ایک ساتھ 3 ژانر تک (ہر ایک کی ایک بیٹ)، یا ایک ہی ژانر کی 3 بیٹس تک۔ ساتھ میں موڈ، 3 انسٹرومنٹ تک، ٹیمپو اور کی، لمبائی (2:00 سے 10:00) اور ہُک کی گنتی چنو (5:00 سے لمبی بیٹ بغیر ہُک کے بجتی ہے)، "{{Hook early}}"، "{{Best quality}}"۔ 12 ژانر: drill, trap, phonk, rage, plugg, g-funk, boom bap, lo-fi, hip hop, r&b, pop, house۔ ژانر کے نیچے کی لائن بتاتی ہے کہ وہ کیسا سنائی دیتا ہے۔ ایک ہی ژانر چنو تو نیچے اس کے اسٹائل آ جاتے ہیں: Jersey club, Detroit, Milwaukee, crunk (trap) - UK, New York, Chicago, Jersey, jerk drill (drill) - drift, Brazilian, Memphis (phonk) - pluggnB, dark plugg, jerk (plugg) - 90s g-funk (g-funk) - jazz rap (boom bap) - jazzhop (lo-fi) - modern West Coast, New Orleans bounce (hip hop) - neo soul, trap soul, new jack swing (r&b) - synth-pop, dance pop (pop) - deep, tech, afro house (house)۔ لائبریری میں house کی بیٹس pop کے اندر ملتی ہیں۔</td></tr>
<tr><td><b>{{Beat like a song}}</b></td><td>گانے کا لنک پیسٹ کرو (YouTube، Spotify، Apple Music، Deezer یا SoundCloud) یا <b>{{Use a song file}}</b> دبا کر اس PC کا کوئی گانا چنو: گانے کے ٹیمپو، کی اور فیل والی ایک نئی بیٹ۔ <b>{{Follow it closely}}</b> آن کرو تو وہ گانے کے کارڈز بھی بجاتی ہے اور اس کا ڈھانچہ بھی پکڑتی ہے (ورس اور ہُک کہاں آتے ہیں)۔ اس کی دُھن کبھی کاپی نہیں ہوتی۔ تمہاری مکسر سیٹنگز نہیں لگتیں - فیصلہ گانا کرتا ہے۔ لنک کام نہ کرے تو کچھ نہیں بنتا اور ایپ گانا کسی اور طریقے سے مانگتی ہے۔</td></tr>
<tr><td><b>{{Remix a song}}</b> <em class="b-exp">{{Experimental}}</em></td><td>گلوکار کی آواز وہی رہتی ہے؛ اسٹوڈیو گانے کے اپنے ٹیمپو، کارڈز اور ڈھانچے پر نیا ژانر بجاتا ہے۔ ایک بار میں 3 ژانر تک۔</td></tr>
<tr><td><b>{{Swap instruments}}</b> <em class="b-exp">{{Experimental}}</em></td><td>گانے کے ڈرمز اور آواز وہی رہتے ہیں؛ تمہارے چنے انسٹرومنٹ اس کے کارڈز اور دُھن دوبارہ بجاتے ہیں۔</td></tr>
<tr><td><b>{{Change my last beat}}</b></td><td>{{Another take}}، {{Make it better}}، یا زیادہ ڈارک / زیادہ برائٹ / زیادہ بیس / کم بیس / بڑے ہُک / خالی ورس / زوردار ڈرمز / چوڑا / اونچا / دھیما - کئی ایک ساتھ چنو، اور ہر ایک کے لیے <b>کتنا</b> ({{A little}}، {{Normal}}، {{A lot}})۔ ایک سے زیادہ بیٹ ہو تو تم چنتے ہو کون سی؛ لائبریری کی کسی بھی بیٹ پر جادو کی چھڑی ← <b>{{More control}}</b> اسی بیٹ کے لیے یہی پینل کھولتی ہے۔ <b>{{Open in the Mixer}}</b> بس ایک کلک دور ہے: والیوم، انسٹرومنٹ یا نئی دُھن۔ اصل بیٹ ہمیشہ رکھی جاتی ہے۔ <b>{{Part by part}}</b> ایک ساتھ کئی چیزیں بدلتا ہے: ڈرمز وہی رکھو، نئی دُھن لو، بیس کو دوسری آواز دو (سننے کے لیے آواز پر ماؤس لے جاؤ) اور ایک فوری تبدیلی جوڑو - سب ایک ہی نئے ورژن میں، اور جو رکھا وہ بالکل پہلے جیسا بجتا ہے۔ تبدیلی بیٹ کے ساتھ رہتی ہے: مکسر میں کھولو یا ایکسپورٹ کرو، وہ اب بھی اتنی ہی ڈارک ہے اور ہر ہُک اتنا ہی بڑا جتنا تم نے بنایا۔</td></tr>
<tr><td><b>{{Check a song}}</b></td><td>ٹیم تمہاری پچھلی بیٹ کا ریویو کرتی ہے، یا YouTube کے کسی گانے کی جانچ کرتی ہے (ژانر، ٹیمپو، کی، ڈھانچہ)۔</td></tr>
</table>`],

["words", "لفظوں کا مطلب", `
<table class="g-t">
<tr><td><b>{{Hook}}</b></td><td>وہ حصہ جو سب کو یاد رہتا ہے اور سب ساتھ گاتے ہیں۔ زیادہ تر بیٹس میں 2 یا 3 بار آتا ہے۔</td></tr>
<tr><td><b>{{Verse}}</b></td><td>ہُک کے بیچ کا لمبا حصہ، جس میں ریپ یا گانے کی جگہ ہوتی ہے۔</td></tr>
<tr><td><b>808</b></td><td>ٹریپ اور ڈرل کا گہرا، لمبا بیس، جس کا نام ایک پرانی ڈرم مشین سے آیا۔ سننے سے زیادہ محسوس ہوتا ہے - فون کے چھوٹے اسپیکر اسے مشکل سے بجا پاتے ہیں۔</td></tr>
<tr><td><b>BPM</b></td><td>ایک منٹ میں کتنی بیٹ: یعنی بیٹ کتنی تیز ہے۔ 75 آہستہ ہے، 140 تیز۔</td></tr>
<tr><td><b>{{Key}}</b></td><td>دُھن کا بنیادی سُر اور مزاج، جیسے Am۔ چھوٹا m مطلب مائنر، جو اکثر زیادہ ڈارک لگتا ہے؛ m نہ ہو تو میجر۔ گلوکار اسی سے اپنی آواز کے مطابق بیٹ ڈھونڈتے ہیں۔</td></tr>
<tr><td><b>Stems</b></td><td>بیٹ الگ الگ فائلوں میں - ڈرمز، بیس، دُھن - تاکہ تم یا کوئی انجینئر خود مکس کر سکے۔</td></tr>
<tr><td><b>Master</b></td><td>تیار فائل: آخری قدم آواز کو برابر کرتا ہے اور اسے اس اونچائی پر لاتا ہے جس پر Spotify اور YouTube بجاتے ہیں۔</td></tr>
</table>`],

["how", "بیٹ کیسے بنتی ہے", `
<ol><li><b>پلان۔</b> ژانر کا DNA (ٹیمپو کی رینج، ڈرم پیٹرن، 808 کا اسٹائل، کارڈز، انسٹرومنٹ) اور ساتھ میں تمہاری مکسر سیٹنگز اور تمہاری پسند۔ تمہاری پچھلی بیٹس یاد رہتی ہیں، اس لیے اگلی میں ڈھانچہ، کِٹ اور کارڈز کا سلسلہ الگ ہوتا ہے۔</li>
<li><b>کمپوزر لکھتا ہے</b>: کارڈز (ژانر کے اپنے ذخیرے سے، تمہاری پچھلی بیٹس سے الگ)، انہی کارڈز کے لیے ایک دُھن، ایک کاؤنٹر دُھن، بیس / 808 اور ڈرمز - ہر 4 بار میں کچھ بدلتا ہے۔</li>
<li><b>اصلی انسٹرومنٹ اسے بجاتے ہیں</b>: مفت CC0 سیمپل لائبریریاں (Versilian، Karoryfer) اور اسٹوڈیو کے اپنے سنتھ۔ ٹیم کا <b>Session Player</b> ہر حصہ ویسے بجاتا ہے جیسے اس ژانر میں موسیقار وہ انسٹرومنٹ بجاتے ہیں: سٹرنگز اور پھونک والے ساز جڑے ہوئے سُروں میں (پھونک والے سانس بھی لیتے ہیں)، گٹار کے کارڈز اسٹرم ہوتے ہیں اور اس کی لائنیں ہیمر آن کے ساتھ، کیز ہلکے ہاتھ سے لہراتی ہوئی، g-funk کی سیٹی پھسلتی ہوئی؛ ڈرل، ٹریپ اور پاپ ٹھیک گرڈ پر، بوم بیپ، لو فائی، r&b اور g-funk تھوڑا پیچھے آرام سے؛ اور ہر ژانر کا رنگ اس کے انسٹرومنٹ پر۔ پیانو ہارمنی بدلتے ہی پیڈل بدلتا ہے (کی چھوڑنے کی اصلی آواز کے ساتھ)، سٹرنگز، پھونک والے ساز اور آوازیں اصلی سازندوں کی طرح چند سینٹ ادھر ادھر رہتی ہیں، ایک لیئر والی آواز میں بھی دھیما سُر زوردار سُر سے گہرا ہوتا ہے، اور ریکارڈ کی ہوئی آوازیں ماڈل کی ہوئی آوازوں سے پہلے آتی ہیں۔ مکسر میں <b>{{Human feel}}</b> ({{Sound & feel}}) بجانے کو زیادہ کسا ہوا یا زیادہ ڈھیلا کرتا ہے۔ رپورٹ میں Session Player کی لائن بتاتی ہے کہ بیٹ کیسے بجی۔ (یہ علم پروڈیوسروں اور سازندوں کی اپنی گائیڈز سے ہے - ذرائع <code>session_player.py</code> میں رکھے ہیں۔) <b>{{Producer}}</b> ساتھ ساتھ کام کرتا ہے: دُھن کا ہر حصہ اتنا رکھا جاتا ہے جتنا وہ سچ میں سنائی دیتا ہے، لو کٹ نیچے کی جگہ 808 اور بیس کے لیے چھوڑتا ہے، اور جہاں مرکزی دُھن گاتی ہے وہاں باقی حصے ہٹ جاتے ہیں۔ تمہارا چنا <b>موڈ</b> موسیقی ہی بدل دیتا ہے: کی، کورڈ، رفتار، دھن اور انسٹرومنٹ، ہمیشہ ژانر کے اندر۔ اسٹوڈیو کے اپنے ماڈل کیے انسٹرومنٹ (Rhodes، Wurlitzer، آرگن، میوزک باکس، سیلسٹا، ٹوائے پیانو، کوائر، اکارڈین، ہارمونیکا، اسٹیل پین، ہینڈ پین) اصلی سازوں کے آواز نکالنے کے طریقے سے بنے ہیں - Rhodes تبھی غراتا ہے جب زور سے مارو۔ ٹیم کاغذ پر 16 ڈرافٹ لکھتی ہے اور صرف وہی بجاتی ہے جس پر سب راضی ہوں ({{Best quality}} تین بجاتا ہے اور سب سے اچھا رکھتا ہے)۔ کئی ژانر مانگو تو اس بیٹ کی ماسٹرنگ کے دوران ہی اگلی بجنے لگتی ہے؛ ہر بیٹ سے پہلے اسٹوڈیو دیکھتا ہے کہ PC کتنا مصروف اور گرافکس کارڈ کتنا گرم ہے، اور ضرورت ہو تو آہستہ ہو جاتا ہے ({{Settings}} - {{Performance}} - {{~Light (older or busy PC)}} کبھی دو کام ساتھ نہیں کرتا)۔</li>
<li><b>اپنے ڈرمز</b>: ہیٹ، شیکر، اوپن ہیٹ، رم، کِک، سنیئر اور کلیپ صرف اسی بیٹ کے لیے بنتے ہیں - اصلی ضربوں سے یا بالکل شروع سے - اور اسٹوڈیو وہی رکھتا ہے جو تمہاری پچھلی 40 بیٹس سے سب سے الگ ہوں۔ ہیٹ ہر بار الگ جگہ سے شروع ہوتے ہیں۔ (رپورٹ بتاتی ہے کہ تال کون رکھ رہا ہے۔)</li>
<li><b>مکس اور ماسٹر</b>: ہر انسٹرومنٹ الگ سے بیلنس اور EQ ہوتا ہے (پورا مکس کبھی نہیں)، نشانہ ژانر کے اصلی ریکارڈز ہوتے ہیں - ہر بیٹ ایک اصلی گانے کے بیلنس پر، تاکہ بیٹس ریکارڈز کی طرح ایک دوسرے سے الگ ہوں - پھر اس لیول پر ماسٹر ہوتا ہے جس پر Spotify اور YouTube بجاتے ہیں (-14 LUFS، پیک -2 dB سے نیچے)۔</li>
<li><b>ٹیم سنتی ہے</b> اور وہ رپورٹ لکھتی ہے جو تم دیکھتے ہو (نیچے)۔</li></ol>
<p><b>گانے کا ڈھانچہ:</b> تقریباً 3:30، یا مکسر میں سیٹ کی لمبائی کے آس پاس (10:00 تک؛ 5:00 سے اوپر بغیر ہُک)، ہمیشہ قدرتی حصوں کے ساتھ، انٹرو، ورس اور <b>2 یا 3 ہُک</b> (آدھی آدھی بیٹس میں)۔ پہلا ہُک 0:30 اور 1:00 کے بیچ آتا ہے۔ 2 ہُک والی بیٹ گلوکار یا ریپر کے لیے لمبا، کھلا تیسرا ورس چھوڑتی ہے، اور اس کی لیئرز بدلتی رہتی ہیں تاکہ وہ کبھی رکی نہ لگے۔ ایک آواز صرف ہُک کی ہوتی ہے، ورس آہستہ آہستہ بھرتے ہیں، ہر ہُک تک الگ راستے سے پہنچا جاتا ہے، اور آخری کارڈ گونج کر ختم ہوتا ہے۔ گانا کہاں سے شروع کرنا ہے، یہ فائل کا نام بتاتا ہے: <code>Trap_140BPM_Am_Hook1@45s_Hook2@115s.mp3</code>۔</p>`],

["remix", "ریمکس (تجرباتی)", `
<p class="g-tip">سچ کہیں تو ریمکس تجرباتی ہیں۔ تیار گانے سے نکالی آواز کبھی اسٹوڈیو کی اکاپیلا جتنی صاف نہیں ہوتی، اور نئے کارڈز ہمیشہ گلوکار کے نیچے بالکل ٹھیک نہیں بیٹھتے - اس لیے نتیجہ ہر گانے میں الگ ہوتا ہے۔ Beat Lab کا اصل کام نئی بیٹس ہیں۔ ریمکس بہتر کرنا چاہو تو کوڈ کھلا ہے (MIT) - README دیکھو۔</p>
<ul><li>گانا آواز، ڈرمز، بیس اور میوزک میں بٹتا ہے؛ آواز صاف کی جاتی ہے تاکہ پرانا میوزک نہ رِسے۔</li>
<li>نئی بیٹ گانے کی اپنی تال پر بنتی ہے: ٹیمپو 0.005 BPM تک ناپا جاتا ہے اور گرڈ کِک اور سنیئر پر ٹکتا ہے، اس لیے ریپ تال میں رہتا ہے۔</li>
<li>گانے کا ٹیمپو ژانر سے دور ہو (91 BPM کا گانا ٹریپ میں)، تو جہاں ہو سکے اسے ہلکا تیز یا آہستہ کیا جاتا ہے (سُر وہی رہتا ہے)، اور پروڈیوسر بتاتا ہے کہ کون سے ژانر زیادہ جچیں گے۔</li>
<li>گانے کا اپنا کورس ڈھونڈا جاتا ہے (بولوں سے یا جہاں وہ دہراتا ہے) اور اسے ہُک کی طرح رکھا جاتا ہے۔</li></ul>
<p class="g-tip">سب سے اچھے نتیجے: صاف تال والے گانے، اور گانے کے ٹیمپو کے پاس کا ژانر۔ اصل گروو چاہیے؟ {{Swap instruments}} استعمال کرو۔</p>
<p>آواز اور گانا اب بھی ان کے مالکوں کے ہیں: ریمکس یا بدلے انسٹرومنٹ والا گانا ڈالنے یا بیچنے سے پہلے ان سے پوچھو۔</p>`],

["reviews", "ریویو کیسے نکلتے ہیں", `
<p>ہر بیٹ کو ایک <b>فیصلہ</b>، سات لوگوں کی ایک <b>ٹیم</b> اور ایک ہی نمبر ملتا ہے: <b>{{Beat Lab's own opinion}}</b>۔ یہ ایک پروگرام کی رائے ہے، جو ہمیشہ بیٹ کی سب سے کمزور بات کے ساتھ دکھتی ہے؛ تمہارا اسکور اس سے الگ ہے، اور فیصلہ تمہارے کان کرتے ہیں۔ پہلے اسے پڑھو - یہ بنانے والے کی اپنی ریٹنگز سے سب سے زیادہ ملا (r = 0.82)۔</p>
<h4>1. کریٹک کا فیصلہ ({{GOOD}} / {{WEAK}} / {{BAD}})</h4>
<p>وہ بیٹ کو ناپتا ہے - اونچائی، پیک، کلک، فیز، اسٹیریو چوڑائی، ژانر کے اصلی ریکارڈز کے مقابلے نیچے اور اوپر کی آواز، ہُک کتنا اٹھتا ہے، گروو کتنا ٹِکا ہے - اور ایک AI سننے والے ماڈل سے سنتا ہے: کیا یہ تمہارے مانگے ژانر جیسا لگتا ہے (اس ژانر کے ریفرنس گانوں اور تمہاری اپنی مثالوں سے ملا کر)؟ ہر خامی کا ایک وزن ہے:</p>
<table class="g-t"><tr><td>2</td><td>غلط ژانر ("NOT TRAP YET")، گدلا یا پتلا لو اینڈ</td></tr>
<tr><td>1</td><td>کلک یا اٹکن، تیز ٹِک ٹِک کرتے ہیٹ، فیز، اونچائی، نہ اٹھنے والے ہُک، تمہاری ٹھکرائی بیٹس جیسا</td></tr>
<tr><td>½</td><td>چھوٹی باتیں: تنگ، ڈھیلا یا دبا ہوا، مکس ریفرنس سے الگ</td></tr></table>
<p><b>{{GOOD}}</b> = 1 سے کم · <b>{{WEAK}}</b> = 1 سے 2.5 · <b>{{BAD}}</b> = 3 یا زیادہ، یا ژانر کی گڑبڑ کے ساتھ کچھ اور بھی۔ کریٹک کا اسکور /10 = 10 - 1.5 × وزن، اپنے فیصلے کی حد میں ({{GOOD}} 8-10، {{WEAK}} 5-7، {{BAD}} 1-5)۔</p>
<p class="g-tip">سننے والا ماڈل سیمپل والے انسٹرومنٹ کو ہر حال میں "صاف نہیں" کہتا ہے، اور اس کا "گروو" ٹائمنگ نہیں سن سکتا (ہم نے جان بوجھ کر بینڈ کو تال سے باہر بجایا اور نمبر بڑھ گیا) - اس لیے نئی بیٹس میں اس کے صفائی، ڈرم پنچ اور گروو کے نمبر دکھتے ہیں مگر کبھی گنے نہیں جاتے۔ ٹائمنگ اور غلط سُر بیٹ بجنے سے پہلے سیدھے نوٹس پر چیک ہوتے ہیں۔ ریمکس میں وہ اب بھی گنے جاتے ہیں (وہاں سچ میں AI کا دھندلاپن آ سکتا ہے)۔</p>
<h4>2. ٹیم (سات جج، ہر ایک 1-10)</h4>
<p>{{Producer}} (ارینجمنٹ، ژانر کا DNA) · {{Listener}} (اثر ہے یا نہیں، جھماتا ہے یا نہیں) · {{Singer}} (آواز کی جگہ) · {{Rapper}} (پاکٹ، فلو کا ٹیمپو، ہُک سے پہلے کے بار) · DJ (انٹرو، آؤٹرو، ڈراپ، ٹیمپو کی رینج) · {{Engineer}} (ماسٹر) · A&R (کیا باہر چلے گی)۔ <b>{{Team verdict}}</b> ان کا اوسط ہے، اور جو جج تمہاری طرح سنتا ہے اس کا وزن زیادہ ہے۔</p>
<h4>3. {{Beat Lab's own opinion}} - بس ایک نمبر</h4>
<p>½ × کریٹک کا اسکور + ½ × ٹیم کا اوسط، پھر: تیز ٹِک ٹِک کرتے ہیٹ -1.5، ہلکی ٹِک والے ہیٹ -0.5، اور ماہرین کی ہر خامی پر -0.5 (زیادہ تر حصوں میں ژانر کا خاص انسٹرومنٹ نہیں، کوئی حصہ ریفرنس سے بھٹکتا ہے…)۔ {{BAD}} فیصلے پر زیادہ سے زیادہ 5۔ ½ تک گول کیا جاتا ہے۔ یہ ہمیشہ ایک سب سے کمزور بات بتاتا ہے (یا کہتا ہے کہ کوئی بڑی بات نہیں)۔</p>
<h4>4. تمہاری پسند اور تمہارے کان</h4>
<ul><li><b>تمہاری مکسر سیٹنگز کبھی بیٹ کے خلاف نہیں گنی جاتیں۔</b> کم چوڑائی، ڈارک ٹون، بغیر ہُک، بغیر انٹرو، اپنا ٹیمپو یا لمبائی، اونچے ہیٹ، دوسرے انسٹرومنٹ… مکسر میں تمہاری پسند کے طور پر دکھتے ہیں، گنے نہیں جاتے۔</li>
<li><b>ژانر سے باہر کی آوازیں بھی تمہاری پسند ہیں۔</b> اسٹوڈیو خود انہیں کبھی نہیں چنتا، اس لیے ان سے نمبر نہیں کٹتے۔ ریویو اس کی جگہ بتاتا ہے کہ وہ بیٹ کو کہاں لے جاتی ہیں - جیسے تمہارا عود بیٹ کو ٹریپ سے ہٹا کر پاپ کی طرف لے جاتا ہے۔</li>
<li><b>کس کی بات چلے گی، یہ تمہاری ریٹنگز طے کرتی ہیں۔</b> تمہارا ہر 1-10 ٹیم کا وزن پھر سے طے کرتا ہے: تقریباً 30 ریٹنگز کے بعد تم سے الگ سوچنے والے جج بہت کم گنے جاتے ہیں ({{Insights}} دکھاتا ہے کہ ہر جج کتنا ملتا ہے)۔</li></ul>`],

["mixer", "مکسر", `
<h4>ژانر سیٹنگز - ہر نئی بیٹ کے لیے تمہاری پسند</h4>
<ul><li><b>{{All genres}}</b>، ایک ژانر، یا اس کا کوئی اسٹائل (دوسری لائن)۔ جو زیادہ خاص ہے وہی چلتا ہے: اسٹائل ژانر سے اوپر، ژانر "{{All genres}}" سے اوپر۔ House کا اپنا صفحہ ہے؛ pop کی سیٹنگز وہاں نہیں پہنچتیں۔ نقطہ بتاتا ہے کہ تم نے کیا بدلا۔</li>
<li><b>{{Instruments}}</b>: کلک کرنے پر {{Normal}} ← {{More}} ← {{Always}} ← {{Never}} ← {{Less}} بدلتا ہے؛ + {{Add}} چننے کی ونڈو کھولتا ہے (خاندان، فیل، تلاش) اور کوئی بھی آواز جوڑتا ہے؛ × ہٹاتا ہے۔ سننے کے لیے انسٹرومنٹ پر ماؤس لے جاؤ (ساتھ کا چھوٹا والیوم 55% سے شروع ہوتا ہے)۔</li>
<li><b>{{Volumes}}</b>: ہر حصہ اونچا، دھیما یا میوٹ۔</li>
<li><b>{{Beat rules}}</b>: ہُک (0-4)، ورس کی لمبائی، بیٹ کی لمبائی (تقریباً - بیٹ اسی کے پاس رہتی ہے؛ 5:00 سے اوپر بغیر ہُک)، ٹیمپو کی رینج، کی، انٹرو / آؤٹرو / برج۔ ہر "{{Default}}" اپنی ویلیو دکھاتا ہے۔</li>
<li><b>{{Sound & feel}}</b>: اسکیل، کارڈز، دُھن کتنی گھنی، سوئنگ، ڈرم مومنٹس، پنچ، ہائی ہیٹ رولز، بیٹ اسکپس، ہُک سے پہلے کا ٹھہراؤ، 808 کی سلائیڈ اور ڈرائیو، ٹون، اسپیس، چوڑائی، ونائل، DJ ٹچ۔ کون کیا کرتا ہے، یہ دیکھنے کے لیے ? پر ماؤس لے جاؤ۔</li>
<li><b>{{Producer character}}</b> ({{Sound & feel}} میں): {{Minimal}}، {{Hard}}، {{Melodic}} یا {{Old-school}}۔ یہ اسٹوڈیو کی پسند کو ژانر کی حد میں ایک طرف جھکاتا ہے۔ {{Off}} = ژانر جیسا ہے ویسا۔ جو گرے ہے وہ اس ژانر پر نہیں جچتا؛ بٹنوں کے نیچے کی لائن وجہ بتاتی ہے۔ جو تم خود سیٹ کرو وہی ہمیشہ چلتا ہے۔</li>
<li><b>{{Drum variety}}</b> ({{Sound & feel}} میں): ہر بیٹ کو اپنے ڈرمز ملتے ہیں، اور کوئی دو ہٹ ایک جیسے نہیں۔ {{Same}} = کِٹ جیسی ہے ویسی؛ {{Wide}} = زیادہ فرق۔ ہر بیٹ کی رپورٹ اس کے ڈرمز کا مزاج بتاتی ہے۔</li>
<li><b>{{Room for a voice}}</b>: ہر فریز میں دُھن گلوکار یا ریپر کے لیے کتنی جگہ چھوڑے۔ {{Off}} = انسٹرومنٹل۔ <b>{{Timekeeper}}</b>: تال کون رکھے - ہائی ہیٹ، شیکر، برش، ٹیمبرین یا چٹکی۔ {{Default}} = ہر بیٹ خود چنتی ہے۔</li>
<li><b>{{Extras}}</b> ({{Sound & feel}} میں): ووکل چاپس، DJ اسکریچ، کاؤبیل اور گروو پرکشن - ہر ژانر کے لیے {{Off}}، {{Less}}، {{Normal}} یا {{More}}۔ ووکل چاپس تب تک بند ہیں جب تک تم آن نہ کرو۔ ▶ نمونہ بجاتا ہے۔ <b>{{Edit a beat}}</b> میں تیار بیٹ کے چاپس، اسکریچ اور کاؤبیل دھیمے، اونچے یا باہر کیے جا سکتے ہیں۔</li>
<li><b>{{~Restore our defaults (all genres)}}</b> اسٹوڈیو کی اپنی پسند واپس لاتا ہے (یہ اندر ہی بنی ہے، کھو نہیں سکتی)۔</li></ul>
<h4>سیو کی ہوئی سیٹنگز - رکھو اور شیئر کرو</h4>
<p><b>{{Save as…}}</b> تمہاری سیٹنگز کو نام دے کر <code>My Beats › Mixer Settings</code> میں رکھتا ہے۔ <b>{{Load settings}}</b> ان میں سے کسی پر بھی لے جاتا ہے (یا {{Studio defaults}} پر)؛ <b>{{Undo load}}</b> پہلے والی واپس لاتا ہے۔ <b>{{Share}}</b> فولڈر کھولتا ہے - فائل دوست کو بھیجو، وہ <b>{{Import}}</b> دبائے۔ امپورٹ کی ہوئی فائلیں چیک ہوتی ہیں؛ خراب فائل کچھ بگاڑ نہیں سکتی۔</p>
<h4>{{Edit a beat}}</h4>
<p>مکسر سے بنی کوئی بیٹ چنو: والیوم بدلو، حصے میوٹ کرو، انسٹرومنٹ، ڈرم کِٹ یا 808 بدلو، یا کسی ایک حصے پر {{New melody}} دباؤ۔ <b>{{Notes}}</b> اس حصے کے نوٹ دکھاتا ہے: کلک سے نوٹ جوڑو، کھینچ کر ہلاؤ یا لمبائی بدلو، اور سننے کے لیے {{Listen}} دباؤ۔ ایک ہُک میں کی گئی تبدیلی سب ہُک میں جاتی ہے۔ یہ نئی بیٹ کے طور پر سیو ہوتا ہے (<code>…_mix.mp3</code>) - اصل ویسی ہی رہتی ہے۔</p>
<h4>{{My sounds}}</h4>
<p>ساؤنڈ ایڈیٹر، تمہارے امپورٹ کیے انسٹرومنٹ، اور کون کہاں بجتا ہے - <b>آوازیں اور انسٹرومنٹ</b> دیکھو۔</p>`],

["sounds", "آوازیں اور انسٹرومنٹ", `
<h4>80 سے زیادہ انسٹرومنٹ، سب استعمال کے لیے مفت</h4>
<p>ہر آواز یا تو اسٹوڈیو نے کوڈ سے بنائی ہے (کسی کی ریکارڈنگ نہیں)، یا مفت CC0 / پبلک ڈومین ریکارڈنگ ہے (VCSL، VSCO 2 CE، Karoryfer‏ - ‏CREDITS دیکھو)۔ یہ لائسنس تمہیں اپنی بنائی کسی بھی چیز میں یہ آوازیں استعمال کرنے دیتے ہیں، پیسے کمانے کے لیے بھی۔</p>
<p>YouTube پھر بھی غلطی سے بیٹ پر نشان لگا سکتا ہے (<b>Content ID</b>)، کیونکہ دوسرے پروڈیوسر بھی یہی مفت ریکارڈنگز استعمال کرتے ہیں۔ ایسے دعوے کا جواب دے سکتے ہو: آوازیں CC0 ہیں۔</p>
<h4>چننا اور سننا ({{Create}} + {{Mixer}})</h4>
<ul><li><b>خاندان</b>: {{Keys}}، {{Bells & mallets}}، {{Strings}}، {{Guitars & plucks}}، {{Brass & winds}}، {{Synths}}، {{Choir}}، {{World}} اور {{Yours}}۔ <b>{{For {0}|trap}}</b> (تمہارا ژانر) پہلے اسی ژانر کی اپنی آوازیں دکھاتا ہے۔</li>
<li><b>فیل</b>: {{Dark}}، {{Bright}}، {{Warm}}، {{Soft}}، {{Hard}}، {{Airy}} - ایک کلک لسٹ چھانٹ دیتا ہے۔ تلاش سے کوئی بھی نام مل جاتا ہے۔</li>
<li><b>ماؤس لے جا کر سنو</b>: ژانر کے اندر آواز اسی ژانر کے ٹیمپو اور اسکیل میں چھوٹا سا فریز بجاتی ہے۔</li>
<li><b>کٹی لائن</b> والی آواز ژانر کے باہر کی ہے: اب بھی ایک کلک دور، بس اس پر تمہاری پسند کا نشان ہے۔ اسٹوڈیو انہیں خود کبھی نہیں چنتا، اس لیے ہر ژانر کی پہچان بنی رہتی ہے۔</li>
<li>کچھ آوازیں اسٹوڈیو کسی بھی ژانر میں خود نہیں چنتا - دھات جیسی گونج والی گھنٹیاں (گھنٹی، ٹیوبلر بیلز، ہینڈ چائمز)، ہارپسی کورڈ اور ٹریمولو سٹرنگز - اور ماڈل کیے نائلون گٹار کی جگہ ریکارڈ کیا اکوسٹک گٹار آتا ہے۔ ان کا نام لو یا مکسر میں بڑھاؤ، تو وہ بجیں گی۔</li></ul>
<h4>{{My sounds}} ({{Mixer}})</h4>
<ul><li><b>{{Sound editor}}</b>: کسی بھی آواز سے شروع کرو، {{Tone}}، {{Attack}}، {{Length}}، {{Octave}}، {{Width}}، {{Drive}}، {{Room}}، {{Vibrato}} اور {{Level}} ہلاؤ، {{Listen}} دباؤ، پھر <b>{{Save as new sound}}</b>۔ صرف ریسیپی سیو ہوتی ہے - چھوٹی سی، اور شیئر کی سیٹنگز کے ساتھ جاتی ہے۔</li>
<li><b>{{Import your own instrument or drum}}</b>: ایک سُر کی ایک ریکارڈنگ (پورے کی بورڈ پر بجتی ہے) یا سُروں کا ایک فولڈر (سب سے اچھا: ہر سُر کی ایک فائل، نام جیسے <code>C4.wav</code>)۔ ہر فائل چیک ہوتی ہے - اس کا سُر، خاموشی، کلپنگ، سرسراہٹ، شروع کا کلک، ڈرم یا شور - اور تمہیں چھوٹی رپورٹ ملتی ہے۔ تمہاری فائلیں اسی PC پر <code>samples\\_mine</code> میں رہتی ہیں؛ کبھی اپ لوڈ نہیں ہوتیں۔</li>
<li><b>تمہاری اپنی ڈرم فائلیں</b>: فائل چنو، دیکھو کون سا ڈرم روشن ہے (کِک، سنیئر، کلیپ، ہائی ہیٹ، اوپن ہیٹ یا رم) اور {{Import}} دباؤ۔ ایک فائل = ایک ہٹ؛ ایک ہی ڈرم کی 8 فائلیں تک باری باری بجتی ہیں۔ ہٹ سے پہلے کی خاموشی کاٹ دی جاتی ہے اور اس کا لیول اسٹوڈیو کے ڈرمز جتنا ہوتا ہے۔ لوپ یا گانا نہیں لیا جاتا۔ اس کے بعد یہ تمہارے باقی ڈرمز جیسا ہی چلتا ہے: سلائیڈر، <b>{{Use it}}</b> اور {{Edit a beat}}۔</li>
<li><b>تمہاری پسند، تمہاری ذمہ داری</b>: صرف وہی آوازیں لاؤ جنہیں استعمال کرنے کا حق تمہیں ہے۔ Beat Lab نہیں جانچتا کہ آواز کہاں سے آئی، اور اس کی ذمہ داری نہیں لیتا۔</li>
<li><b>{{Drums}}</b>: ساؤنڈ ایڈیٹر میں آواز چنتے وقت ← <b>{{Drums}}</b> ← کِک، سنیئر، کلیپ، ہائی ہیٹ، اوپن ہیٹ، رم یا 808، پھر ایک کِٹ۔ ڈرمز کے اپنے سلائیڈر ہیں - {{Pitch}}، {{Pitch drop}}، {{Tone}}، {{Body}}، {{Presence}}، {{Snap}}، {{Attack}}، {{Length}}، {{Drive}}، {{Room}}، {{Low cut}}، {{High cut}}، {{Hit variation}}، {{Level}} - اور <b>{{Layer with}}</b> دوسری کِٹ کا وہی ڈرم ملاتا ہے (کتنا، یہ {{Layer mix}} طے کرتا ہے)۔ {{Listen}} اسے باقی کِٹ کے ساتھ چھوٹے گروو میں بجاتا ہے۔ تمہارا ڈرم کِٹ والے کی جگہ بجتا ہے، بالکل ویسا جیسا تم نے بنایا۔</li>
<li><b>{{Play it in}} … {{Use it}}</b>: ہر آواز کے نیچے ژانر (یا سارے)، حصہ اور کتنی بار چنو - <b>{{Always}}</b> (تمہاری آوازوں کا ڈیفالٹ)، {{More}}، {{Normal}} یا {{Less}} - پھر <b>{{Use it}}</b> دباؤ۔ تب تک وہاں لکھا رہتا ہے کہ آواز ابھی کہیں استعمال نہیں ہو رہی۔ کہاں بجتی ہے، یہ ٹھیک نیچے دکھتا ہے؛ × اسے واپس ہٹاتا ہے۔</li>
<li><b>{{Hear it in a beat}}</b>: تمہاری سب سے نئی بیٹ کو {{Edit a beat}} میں کھولتا ہے، آواز پہلے سے لگی ہوتی ہے - سننے کے لیے {{Make the new version}} دباؤ۔ {{Edit a beat}} میں اپنا کوئی بھی ڈرم کسی ایک بیٹ میں ڈال یا نکال بھی سکتے ہو۔</li>
<li>تمہاری آوازیں <b>{{Create}}</b> میں بھی ہیں ({{Choose instruments}} ← {{Yours}})، اور نام سے بھی بلا سکتے ہو: "a pop beat with meaow"۔ ہر نام الگ ہوتا ہے - نام پہلے سے ہو (یا اسٹوڈیو کے کسی انسٹرومنٹ کا ہو) تو نمبر جڑ جاتا ہے۔</li>
<li>پروڈیوسر کا ریویو تمہاری آوازوں کو تمہاری پسند مانتا ہے - ان کی وجہ سے کبھی نمبر نہیں کاٹتا، اور بتاتا ہے اگر وہ بیٹ کو ژانر سے دور لے جائیں۔</li>
<li><b>شیئر کرنا</b>: امپورٹ کی آوازیں صرف نام سے شیئر ہوتی ہیں (جس دوست کے پاس فائل نہیں، اسے ژانر کی اپنی آواز ملتی ہے اور بتایا جاتا ہے کہ کون سی نہیں تھی)؛ ایڈیٹر کی آوازیں ریسیپی بن کر جاتی ہیں اور دوست کے PC پر پھر سے بنتی ہیں۔ شیئر کرنے سے پہلے ایک چھوٹا نوٹ دکھتا ہے۔</li>
<li>{{Remove}} امپورٹ کی فائلوں کو <code>samples\\_mine\\_to_delete</code> میں لے جاتا ہے - کچھ ڈیلیٹ نہیں ہوتا۔</li></ul>`],

["pages", "باقی صفحے", `
<table class="g-t">
<tr><td><b>{{Library}}</b></td><td>تمہاری ساری بیٹس: چلاؤ، نام، ژانر، اسٹائل یا البم سے تلاش کرو ( / ) ("g-funk"، "gfunk" اور "G Funk" سب چلتے ہیں)، {{Beat Lab's own opinion}} یا اپنے اسکور سے ترتیب دو، البم، رپورٹ کھولو، بیٹ بدلو (جادو کی چھڑی)، اس کے فولڈر میں دیکھو۔ <b>{{Write lyrics}}</b> (قلم): بیٹ کا نیا ورژن تمہارے پہلے لکھے بولوں کے ساتھ کھلتا ہے، اور <b>{{Copy all}}</b> سب ساتھ لے جاتا ہے۔ <b>{{Record your voice}}</b> (مائیک): ہیڈفون لگاؤ، {{Record}} دباؤ اور بیٹ پر ریپ کرو یا گاؤ۔ پھر ٹائمنگ والے سلائیڈر سے ملاؤ اور گانا سیو کرو۔ سب <code>My Beats › My Voice</code> میں جاتا ہے؛ بیٹ ویسی ہی رہتی ہے۔</td></tr>
<tr><td><b>{{Ratings}}</b></td><td>بیٹس کو 1-10 دو۔ تمہارا اسکور ہی سچ ہے - ٹیم اسی سے سدھتی ہے۔</td></tr>
<tr><td><b>{{Insights}}</b></td><td>ہر ژانر کے نمبر، ٹیم کے مقابلے تمہاری ریٹنگز، اور کون سا جج کتنا تمہاری طرح سنتا ہے۔</td></tr>
<tr><td><b>{{Health}}</b></td><td>اسٹوڈیو کی اپنی جانچیں (ٹولز، فولڈر، سیمپل، ڈسک) اور ایک سیلف ٹیسٹ۔ "{{Check the folder}}" بیکار پڑی فائلیں _to_delete میں لے جاتا ہے - جب تک تم DELETE نہ لکھو، کچھ ڈیلیٹ نہیں ہوتا۔</td></tr>
<tr><td><b>{{Settings}}</b></td><td>زبان (ایپ + Word رپورٹس)، تمہارا نک نیم اور البم (MP3 ٹیگ)، پروڈیوسر ٹیگ، بیٹس فولڈر، اسٹیمز، پرفارمنس، نوٹیفکیشن، تھیم، AI ایپ جوڑنا۔ نیا ورژن آئے تو "بناؤ" صفحے پر دکھتا ہے: <b>{{Update now}}</b> بتاتا ہے کہ نیا کیا ہے اور پہلے پوچھتا ہے۔ تمہاری بیٹس، آوازیں اور سیٹنگز ویسی ہی رہتی ہیں۔</td></tr>
</table>`],

["files", "تمہاری فائلیں", `
<ul><li><b>My Beats</b>: 320 kbps کی MP3، ٹیگ میں تمہارا نام، ٹائٹل، ژانر، BPM اور کی۔ ریمکس کا نام <code>Song_Genre_Remix.mp3</code> ہوتا ہے۔</li>
<li><b>Reports</b>: ہر بیٹ کی پوری رپورٹ ہوتی ہے (ٹیکسٹ + Word، تمہاری زبان میں) - لائبریری سے کھولو۔</li>
<li><b>{{Export for your music program}}</b>: بیٹ پر ایکسپورٹ کا بٹن (باکس سے نکلتا تیر)، یا مکسر میں <b>{{Export}}</b>۔ FL Studio، Ableton، Logic اور باقی کے لیے: ہر انسٹرومنٹ کی ایک WAV، MIDI نوٹ، تیار بیٹ WAV میں اور ماسٹرنگ سے پہلے کا مکس، <code>My Beats › Pro Exports</code> میں۔ سب کچھ بار 1 پر رکھو اور ٹیمپو <code>Read me.txt</code> سے لو۔ تمہاری بیٹ ویسی ہی رہتی ہے۔ MIDI میں سلائیڈز پچ بینڈ میں ہیں (بینڈ رینج 24)، پرکشن اپنے اپنے نوٹ پر اور اسکریچ اپنے الگ ٹریک پر۔</li>
<li><b>{{To sell or send}}</b> (وہی ونڈو): تمہارے اپنے ٹائٹل اور کور والی MP3، بیٹ خریدنے والے کے لیے بغیر پروڈیوسر ٹیگ کی کاپی (MP3 اور WAV)، اور ساتھ میں ایک زیادہ اونچی کاپی۔ عام بیٹ (-14 LUFS) ہی بہتر ماسٹر ہے: Spotify اور YouTube اونچے گانوں کو ویسے بھی دھیما کر دیتے ہیں۔</li>
<li><b>Stems</b> ({{Settings}}، شروع میں بند): ہر بیٹ کی ڈرمز / بیس / دُھن والی MP3 <code>My Beats › stems</code> میں۔</li>
<li><b>Mixer Settings</b>: تمہاری سیو کی سیٹنگز، شیئر کے لیے تیار۔</li>
<li><b>اَن انسٹال</b> کرنے پر تمہاری بیٹس، اپنی آوازیں اور پسند بنی رہتی ہیں، جب تک تم ان پر ٹِک نہ لگاؤ۔</li></ul>`],

["tips", "ٹپس اور ٹرکس", `
<ul>
<li>کسی ژانر میں پانچ واضح ریٹنگز (8 سے 10، یا 1 سے 4) کے بعد وہاں کی نئی بیٹس تھوڑی اس طرف جھکتی ہیں جو تمہیں پسند آیا۔ برابر اچھے ڈرافٹس میں سے وہی بجتا ہے جو تمہاری پسند کے پاس ہو۔ {{Settings}} میں <b>{{Your ratings}}</b> سے اسے بند کر سکتے ہو یا بھلوا سکتے ہو۔</li>
<li>ہر بیٹ کو ریٹ کرو - جلدی سے 4 یا 8 بھی چلے گا۔ تقریباً 30 ریٹنگز کے بعد ٹیم واضح طور پر تمہاری پسند کے پاس آ جاتی ہے۔</li>
<li>سمت جلدی پانے کے لیے 3 ژانر ایک ساتھ بناؤ، پھر جو جیتے اس کی 3 بیٹس۔</li>
<li>چننے سے پہلے انسٹرومنٹ پر ماؤس لے جاؤ - ان کے نام جاننے کی ضرورت نہیں۔</li>
<li>تقریباً ٹھیک، مگر پوری طرح نہیں؟ {{Change my last beat}} ← {{Another take}} ژانر اور سیٹنگز رکھ کر نئی کمپوزیشن بناتا ہے۔ "{{Make it better}}" بہترین کوالٹی کا نیا ٹیک ہے (ٹیم تین ڈرافٹ بجا کر سب سے اچھا رکھتی ہے، اس لیے وقت زیادہ لگتا ہے)۔</li>
<li>گانے یا ریپ کے لیے {{Sound & feel}} میں دُھن کو {{Sparse}} کرو، اور {{Beat rules}} میں 2 ہُک یا لمبے ورس چنو۔</li>
<li>ہیٹ زیادہ ٹِک ٹِک کرتے ہیں؟ {{Volumes}} میں {{Hi-hats}} کم کرو، یا {{Hi-hat rolls}} بند کرو۔</li>
<li>ہر بار بالکل وہی فیل چاہیے؟ مکسر میں سیو کرو، پھر ہر پروجیکٹ کے لیے اپنی سیو کی سیٹنگز بدلتے رہو۔</li>
<li>ریمکس سب سے اچھے تب لگتے ہیں جب ژانر گانے کے ٹیمپو کے پاس ہو - پروڈیوسر پہلے ہی بتا دیتا ہے کہ کون سے ژانر جچیں گے۔</li>
<li>کسی پسندیدہ گانے پر لکھ رہے ہو؟ {{Beat like a song}} ← {{Follow it closely}}: وہی کارڈز، وہی ڈھانچہ، تو تمہارے ورس اور ہُک وہیں آتے ہیں جہاں تم سوچتے ہو - بالکل نئی دُھن کے ساتھ۔</li>
<li>فائل کے نام میں ہُک کا وقت ہے - اپنا کورس وہیں سے شروع کرو۔</li>
<li>PC مصروف ہے؟ {{Settings}} ← {{Performance}} ← {{~Balanced (mid-range PC)}}: اسٹوڈیو بچی ہوئی طاقت لیتا ہے، باقی ایپس آرام سے چلتی ہیں۔</li>
<li>شارٹ کٹ: Ctrl K کمانڈز، Space چلاؤ (یا جس بٹن پر ہو اسے دباؤ)، Tab اگلے پر، بائیں/دائیں تیر آگے پیچھے، / تلاش، Ctrl 1-4 صفحے۔</li>
</ul>`],

["agents", "AI اسسٹنٹ سے چلواؤ", `
<p>اس PC پر کسی AI ایپ کی چیٹ میں مانگو، اور بیٹ اس ونڈو میں آ جاتی ہے۔ یہ ضروری نہیں: Beat Lab اس کے بغیر بھی پورا چلتا ہے۔</p>
<ol><li><b>{{Settings}} ← {{Connect to an AI app}}</b> کھولو۔ Claude اور LM Studio اس PC پر ہوں تو دکھتے ہیں۔ <b>{{Connect}}</b> دباؤ؛ پہلے بتایا جاتا ہے کہ کیا بدلے گا، اور <b>{{Disconnect}}</b> سب واپس کر دیتا ہے۔</li>
<li>اس AI ایپ کو پوری طرح بند کرو (گھڑی کے پاس والے آئیکن سے بھی) اور پھر کھولو۔</li>
<li>اس سے کہو: <i>"Beat Lab میں میرے لیے ایک ڈارک ٹریپ بیٹ بناؤ، پھر بتاؤ ٹیم کیا سوچتی ہے۔"</i></li></ol>
<ul><li>وہ بیٹس اور ریمکس بنا سکتا ہے، رپورٹس پڑھ سکتا ہے، ایک حصہ، کئی حصے یا اکیلے نوٹ بدل سکتا ہے (ہمیشہ نئی بیٹ کے طور پر سیو)، تمہاری آوازیں استعمال کر سکتا ہے اور ایکسپورٹ کر سکتا ہے۔ وہ کچھ ڈیلیٹ نہیں کر سکتا۔</li>
<li>اس کی درخواستیں تمہاری والی قطار میں ہی انتظار کرتی ہیں، اور وہ تمہارے کام تب تک نہیں روکتا جب تک تم نہ کہو۔</li>
<li>Beat Lab اسی PC پر رہتا ہے۔ اسسٹنٹ جو پڑھتا ہے (فائلوں کے نام، رپورٹس)، وہ اس چیٹ کی باقی چیزوں کی طرح تمہاری AI ایپ کو جاتا ہے۔</li>
<li>ChatGPT کی ویب سائٹ لسٹ میں نہیں ہے: کوئی ویب سائٹ تمہارے PC کے پروگرام تک سیدھے نہیں پہنچ سکتی۔</li>
<li><b>MCP</b> والی کوئی اور ایپ (Bionic، Cursor…)؟ Beat Lab کے <b>studio</b> فولڈر میں <b>connect_agents.bat</b> دکھاتا ہے کہ وہاں کیا لکھنا ہے۔</li></ul>`],

["help", "اگر کچھ گڑبڑ ہو جائے", `
<ul>
<li><b>"تیار ہو رہا ہے"</b>: انجن لوڈ ہو رہا ہے (پہلی بار چلنے پر سنتھ کی آوازیں بنتی ہیں، ایک دو منٹ لگتے ہیں)۔ جو بھی بناؤ گے، خود شروع ہو جائے گا۔</li>
<li><b>بہت دیر لگ رہی ہے</b>: بار پر ہر قدم نظر آتا ہے؛ "روکو" اگلے قدم پر کام روک دیتا ہے اور ادھوری بیٹ ڈیلیٹ کر دیتا ہے۔</li>
<li><b>لنک قبول نہیں ہو رہا</b>: اسے YouTube کے شیئر بٹن سے کاپی کرو۔ پرائیویٹ یا عمر کی پابندی والی ویڈیوز ڈاؤن لوڈ نہیں ہو سکتیں۔</li>
<li><b>ماؤس اوپر لانے پر آواز نہیں آتی</b>: انسٹرومنٹس کے ساتھ والا چھوٹا پری ویو والیوم بڑھاؤ۔</li>
<li><b>Discord پر دوستوں کو آواز نہیں آتی</b>: صرف Beat Lab کی ونڈو شیئر کرنے پر Discord اس کی آواز چھوڑ دیتا ہے، کیونکہ Windows اسے الگ پروگرام میں چلاتا ہے۔ اس کی جگہ آواز کے ساتھ <b>پوری اسکرین</b> شیئر کرو۔</li>
<li><b>کچھ خراب ہے</b>: ہیلتھ ← ہیلتھ چیک چلاؤ۔ پھر بھی ٹھیک نہیں ہوا؟ Setup ← Repair کھولو: یہ ہر قدم دوبارہ چیک کرتا ہے اور صرف وہی ڈاؤن لوڈ کرتا ہے جو موجود نہیں۔</li>
</ul>`],
],
tr: [
["start", "Buradan başla", `
<p>MooNxShaDoOW's Beat Lab beat'leri kendi bilgisayarında yazar ve enstrümanlarla çalar - ses çalınır, üretilmez. Bir kez kurulunca yeni beat'ler için internet gerekmez;
şarkı linkleri, remiksler ve şarkı aramak için gerekir. Üç tıkla beat'in hazır:</p>
<ol><li><b>Oluştur</b> - ne yapmak istediğini seç (yeni beat, remiks…), sonra türü ve hoşuna giden diğer şeyleri.</li>
<li><b>Yap</b> - ya da ne seçeceğini bilmiyorsan <b>Şaşırt beni</b>: son beat'lerinde olmayan bir tür seçer. Beat yazılır, çalınır, mikslenir ve incelenir (birkaç dakika, NVIDIA ekran kartı yoksa daha uzun). Stüdyo meşgul mü? Beat sırada bekler.</li>
<li><b>Dinle ve puanla</b> - Kitaplık veya Puanlar sayfasında 1-10 arası puan ver. Ekip senin zevkini puanlarından öğrenir.</li></ol>
<p class="g-tip">Yazman gereken bir şey yok: yapıştıracağın tek şey bir şarkı linki (Yapıştır düğmesi var). En iyi YouTube çalışır;
YouTube birkaç saatliğine indirmeleri engellerse aynı şarkının Spotify, Apple Music, Deezer veya SoundCloud linkini yapıştır.
Bir şarkıya göre yapılacak beat'in yerine asla o türden sıradan bir beat konmaz - şarkı alınamazsa hiçbir şey yapılmaz ve nedeni sana söylenir.</p>`],

["make", "Neler yapabilir", `
<table class="g-t">
<tr><td><b>{{New beat}}</b></td><td>Aynı anda 3 türe kadar (her birinden bir beat) ya da tek türde 3 beat'e kadar. Bir mod, 3 enstrümana kadar, tempo ve ton, uzunluk (2:00 - 10:00) ve nakarat sayısı ekle (5:00'ı geçen beat nakaratsız çalar), "{{Hook early}}", "{{Best quality}}". 12 tür: drill, trap, phonk, rage, plugg, g-funk, boom bap, lo-fi, hip hop, r&b, pop, house. Türün altındaki satır nasıl duyulduğunu söyler. Tek tür seçersen altında stilleri çıkar: Jersey club, Detroit, Milwaukee, crunk (trap) - UK, New York, Chicago, Jersey, jerk drill (drill) - drift, Brazilian, Memphis (phonk) - pluggnB, dark plugg, jerk (plugg) - 90s g-funk (g-funk) - jazz rap (boom bap) - jazzhop (lo-fi) - modern West Coast, New Orleans bounce (hip hop) - neo soul, trap soul, new jack swing (r&b) - synth-pop, dance pop (pop) - deep, tech, afro house (house). Kitaplıkta house beat'leri pop altında durur.</td></tr>
<tr><td><b>{{Beat like a song}}</b></td><td>Bir şarkı linki yapıştır (YouTube, Spotify, Apple Music, Deezer veya SoundCloud) ya da <b>{{Use a song file}}</b> düğmesine bas ve bu bilgisayardan bir şarkı seç: şarkının temposu, tonu ve hissiyle YENİ bir beat. <b>{{Follow it closely}}</b> açıksa şarkının akorlarını da çalar ve yapısını izler (verse ve nakaratların yeri). Melodisi asla kopyalanmaz. Mikser ayarların kullanılmaz - kararı şarkı verir. Link işe yaramazsa hiçbir şey yapılmaz ve uygulama şarkıyı başka yoldan ister.</td></tr>
<tr><td><b>{{Remix a song}}</b> <em class="b-exp">{{Experimental}}</em></td><td>Şarkıcının sesi kalır; stüdyo şarkının kendi temposu, akorları ve yapısı üzerine yeni bir tür çalar. Tek seferde 3 türe kadar.</td></tr>
<tr><td><b>{{Swap instruments}}</b> <em class="b-exp">{{Experimental}}</em></td><td>Şarkının davulları ve vokali kalır; seçtiğin enstrümanlar akorlarını ve melodisini yeniden çalar.</td></tr>
<tr><td><b>{{Change my last beat}}</b></td><td>{{Another take}}, {{Make it better}} ya da daha karanlık / daha parlak / daha çok bas / daha az bas / daha büyük nakaratlar / daha boş verse'ler / daha vurucu davullar / daha geniş / daha yüksek / daha kısık - birkaçını birden seç, her biri için de <b>ne kadar</b> ({{A little}}, {{Normal}}, {{A lot}}). Birden fazla beat'in varsa hangisi olduğunu seçersin; kitaplıktaki herhangi bir beat'in sihirli değneği → <b>{{More control}}</b> aynı paneli o beat için açar. <b>{{Open in the Mixer}}</b> bir tık uzakta: ses seviyeleri, enstrümanlar ya da yeni bir melodi. Orijinal hep saklanır. <b>{{Part by part}}</b> birkaç şeyi aynı anda değiştirir: davulları tut, yeni melodi al, basa başka bir ses ver (duymak için sesin üstüne gel) ve hızlı bir değişiklik ekle - hepsi tek yeni sürümde, tuttukların da aynen eskisi gibi çalınır. Değişiklik beat'te kalır: Mikserde aç ya da dışa aktar, hâlâ daha karanlıktır ve her nakarat yaptığın kadar büyüktür.</td></tr>
<tr><td><b>{{Check a song}}</b></td><td>Ekip son beat'ini değerlendirir ya da bir YouTube şarkısını araştırır (tür, tempo, ton, yapı).</td></tr>
</table>`],

["words", "Kelimeler ne demek", `
<table class="g-t">
<tr><td><b>{{Hook}}</b></td><td>Herkesin aklında kalan ve eşlik ettiği bölüm. Çoğu beat'te 2 ya da 3 kez gelir.</td></tr>
<tr><td><b>{{Verse}}</b></td><td>Nakaratların arasındaki daha uzun bölüm; rap yapmaya ya da şarkı söylemeye yer vardır.</td></tr>
<tr><td><b>808</b></td><td>Trap ve drill'in derin, uzun bası; adını eski bir davul makinesinden alır. Duymaktan çok hissedersin - küçük telefon hoparlörleri neredeyse hiç çalamaz.</td></tr>
<tr><td><b>BPM</b></td><td>Dakikadaki vuruş sayısı: beat'in hızı. 75 yavaş, 140 hızlıdır.</td></tr>
<tr><td><b>{{Key}}</b></td><td>Melodinin ana notası ve havası, örneğin Am. Küçük m minör demektir ve genelde daha karanlık duyulur; yoksa majördür. Şarkıcılar sesine uyan beat'i bununla bulur.</td></tr>
<tr><td><b>Stems</b></td><td>Beat'in ayrı dosyaları - davul, bas, melodi - sen ya da bir ses mühendisi kendiniz miksleyin diye.</td></tr>
<tr><td><b>Master</b></td><td>Bitmiş dosya: son adım sesi dengeler ve Spotify ile YouTube'un çaldığı ses düzeyine getirir.</td></tr>
</table>`],

["how", "Bir beat nasıl yapılır", `
<ol><li><b>Plan.</b> Türün DNA'sı (tempo aralığı, davul kalıbı, 808 stili, akorlar, enstrümanlar), Mikser ayarların ve seçtiklerin. Son beat'lerin hatırlanır, o yüzden sıradaki başka bir yapı, başka bir set ve başka bir akor dizisi kullanır.</li>
<li><b>Besteci yazar</b>: akorları (türün kendi dağarcığından, son beat'lerinden uzak), o akorlara göre bir melodiyi, bir karşı melodiyi, bas / 808'i ve davulları - her 4 ölçüde bir şey değişir.</li>
<li><b>Gerçek enstrümanlar çalar</b>: ücretsiz CC0 sample kütüphaneleri (Versilian, Karoryfer) ve stüdyonun kendi synth'leri. Ekibin <b>Session Player</b>'ı her partiyi müzisyenlerin o türde o enstrümanı çaldığı gibi çalar: yaylılar ve üflemeliler legato (üflemeliler nefes alır), gitar akorları tıngırdatılır, çizgileri hammer-on'larla gelir, tuşlar yumuşak ve kırık basılır, g-funk ıslığı kayar; drill, trap ve pop tam ızgarada, boom bap, lo-fi, r&b ve g-funk biraz geriden; her türün rengi de enstrümanlarında. Piyano, armoni değiştikçe pedalını yeniler (gerçek tuş bırakma sesiyle), yaylılar, üflemeliler ve sesler gerçek müzisyenler gibi birkaç sent oynar, tek katmanlı bir seste bile hafif nota sert notadan daha koyudur ve kaydedilmiş sesler modellenmişlerden önce gelir. Mikserdeki <b>{{Human feel}}</b> ({{Sound & feel}}) çalışı daha sıkı ya da daha gevşek yapar. Rapordaki Session Player satırı beat'in nasıl çalındığını söyler. (Bilgisi prodüktörlerin ve müzisyenlerin kendi rehberlerinden gelir - kaynaklar <code>session_player.py</code> içinde.) <b>{{Producer}}</b> onunla birlikte çalışır: her melodik parti gerçekte ne kadar yüksek duyulduğuna göre yerleşir, alt kesim derinliği 808'e ve basa bırakır, ana melodi söylerken diğerleri kenara çekilir. Seçtiğin <b>mod</b> müziğin kendisini değiştirir: ton, akorlar, hız, melodi ve enstrümanlar, hep türün içinde kalarak. Stüdyonun modellenmiş enstrümanları (Rhodes, Wurlitzer, org, müzik kutusu, çelesta, oyuncak piyano, koro, akordeon, mızıka, steelpan, handpan) gerçeklerinin ses çıkarma şekline göre kurulur - Rhodes ancak sert vurunca hırlar. Ekip kâğıt üstünde 16 taslak yazar ve yalnızca anlaştığını çalar ({{Best quality}} üçünü çalar ve en iyi duyulanı tutar). Birkaç tür istersen bu beat master'lanırken sıradaki çalınmaya başlamıştır bile; her beat'ten önce stüdyo bilgisayarının ne kadar meşgul, ekran kartının ne kadar sıcak olduğuna bakar ve gerekirse yavaşlar ({{Settings}} - {{Performance}} - {{~Light (older or busy PC)}} asla iki işi birden yapmaz).</li>
<li><b>Kendi davulları</b>: hi-hat, shaker, açık hi-hat, rim, kick, snare ve clap yalnızca bu beat için yapılır - gerçek vuruşlardan ya da sıfırdan - ve stüdyo son 40 beat'ine en az benzeyenleri tutar. Hi-hat'ler her seferinde başka bir yerde girer. (Rapor zamanı neyin tuttuğunu yazar.)</li>
<li><b>Miks ve master</b>: her enstrüman tek başına dengelenir ve EQ'lanır (asla miksin tamamı değil), hedef türün gerçek kayıtlarıdır - her beat gerçek bir şarkının dengesini izler, böylece beat'ler plaklar gibi birbirinden farklı olur. Sonra Spotify ve YouTube'un çaldığı düzeye master'lanır (-14 LUFS, tepeler -2 dB altında).</li>
<li><b>Ekip dinler</b> ve gördüğün raporu yazar (aşağıda).</li></ol>
<p><b>Şarkının yapısı:</b> yaklaşık 3:30 ya da Mikserde ayarladığın uzunluğa yakın (10:00'a kadar; 5:00 üstü nakaratsız), her zaman doğal bölümlerle: intro, verse'ler ve <b>2 ya da 3 nakarat</b> (beat'lerin yarısı öyle, yarısı böyle). İlk nakarat 0:30 ile 1:00 arasında gelir. 2 nakaratlı beat, şarkıcı ya da rapçi için uzun ve açık bir 3. verse bırakır; katmanları dönüp durur, hiç yerinde saymaz. Bir ses yalnızca nakaratlara aittir, verse'ler gittikçe dolar, her nakarata başka bir yoldan varılır ve son akor çınlayarak biter. Dosya adı nerede söylemeye başlayacağını söyler: <code>Trap_140BPM_Am_Hook1@45s_Hook2@115s.mp3</code>.</p>`],

["remix", "Remiksler (deneysel)", `
<p class="g-tip">Dürüst olalım: remiksler deneysel. Bitmiş bir şarkıdan ayrılan vokal asla stüdyo acapella'sı kadar temiz olmaz ve yeni akorlar şarkıcının altına her zaman tam oturmaz - yani sonuç şarkıdan şarkıya değişir. Beat Lab'in asıl işi yeni beat'ler. Remiksleri geliştirmek istersen kod açık (MIT) - README'ye bak.</p>
<ul><li>Şarkı vokal, davul, bas ve müzik olarak ayrılır; vokal temizlenir ki eski müzik sızmasın.</li>
<li>Yeni beat şarkının kendi vuruşları üzerine kurulur: temposu 0,005 BPM hassasiyetle ölçülür ve ızgara kick ile snare'e kilitlenir, böylece rap ritimde kalır.</li>
<li>Şarkının temposu türden uzaksa (trap olarak 91 BPM bir şarkı), mümkünse hafifçe hızlandırılır ya da yavaşlatılır (perde değişmez), prodüktör de hangi türlerin daha çok yakıştığını söyler.</li>
<li>Şarkının kendi nakaratı bulunur (sözlerinden ya da tekrar ettiği yerden) ve nakarat muamelesi görür.</li></ul>
<p class="g-tip">En iyi sonuç: ritmi net şarkılar ve şarkının temposuna yakın bir tür. Orijinal groove'u mu istiyorsun? {{Swap instruments}} seçeneğini kullan.</p>
<p>Vokal de şarkı da hâlâ sahiplerinin: remiksi ya da değişimi yayımlamadan veya satmadan önce onlara sor.</p>`],

["reviews", "Değerlendirmeler nasıl hesaplanır", `
<p>Her beat bir <b>karar</b>, yedi kişilik bir <b>ekip</b> ve tek bir not alır: <b>{{Beat Lab's own opinion}}</b>. Bu bir programın görüşüdür, hep beat'in en zayıf noktasıyla birlikte gösterilir; senin puanın ondan ayrıdır ve kararı kulakların verir. Önce onu oku - geliştiricinin kendi puanlarına en çok o uydu (r = 0,82).</p>
<h4>1. Eleştirmenin kararı ({{GOOD}} / {{WEAK}} / {{BAD}})</h4>
<p>Beat'i ölçer - ses düzeyi, tepeler, çıtırtılar, faz, stereo genişliği, türün gerçek kayıtlarına göre alt ve üst frekanslar, nakaratların ne kadar yükseldiği, groove'un ne kadar sağlam olduğu - ve bir yapay zekâ dinleme modeliyle dinler: istediğin tür gibi duyuluyor mu (türün referans şarkıları ve senin örneklerinle karşılaştırılarak)? Her sorunun bir ağırlığı var:</p>
<table class="g-t"><tr><td>2</td><td>yanlış tür ("NOT TRAP YET"), bulanık ya da cılız altlar</td></tr>
<tr><td>1</td><td>çıtırtı ya da takılma, keskin tıkırdayan hi-hat'ler, faz, ses düzeyi, yükselmeyen nakaratlar, beğenmediklerine benzemesi</td></tr>
<tr><td>½</td><td>küçük notlar: dar, yumuşak ya da boğuk, miks referanslardan farklı</td></tr></table>
<p><b>{{GOOD}}</b> = 1'in altı · <b>{{WEAK}}</b> = 1 ile 2,5 arası · <b>{{BAD}}</b> = 3 veya fazlası ya da tür sorunu artı başka bir şey. Eleştirmenin 10 üzerinden puanı = 10 - 1,5 × ağırlık, kararının sınırları içinde ({{GOOD}} 8-10, {{WEAK}} 5-7, {{BAD}} 1-5).</p>
<p class="g-tip">Dinleme modeli sample'lı enstrümanlara nasıl duyulursa duyulsun "temiz değil" der, "groove" sayısı da zamanlamayı duyamaz (grubu bilerek ritim dışı çaldırdık ve sayı yükseldi) - bu yüzden yeni beat'lerde netlik, davul vuruşu ve groove sayıları gösterilir ama hiç sayılmaz. Zamanlama ve yanlış notalar, beat çalınmadan önce notaların kendisinde kontrol edilir. Remikslerde hâlâ sayılırlar (orada gerçek yapay zekâ bulanıklığı olabilir).</p>
<h4>2. Ekip (yedi jüri, her biri 1-10)</h4>
<p>{{Producer}} (düzenleme, tür DNA'sı) · {{Listener}} (vuruyor mu, oynatıyor mu) · {{Singer}} (sese yer) · {{Rapper}} (pocket, flow temposu, nakarattan önceki ölçüler) · DJ (intro, outro, drop'lar, tempo aralığı) · {{Engineer}} (master) · A&R (dışarıda tutar mı). <b>{{Team verdict}}</b> bunların ortalamasıdır; senin gibi duyanın ağırlığı daha fazladır.</p>
<h4>3. {{Beat Lab's own opinion}} - tek not</h4>
<p>½ × eleştirmenin puanı + ½ × ekibin ortalaması, sonra: keskin tıkırdayan hi-hat'ler -1,5, hafif tıkırtılı hi-hat'ler -0,5 ve uzmanların her bulgusu için -0,5 (çoğu bölümde türün imza enstrümanı eksik, referanstan uzaklaşan bir bölüm…). {{BAD}} kararında en fazla 5 olur. ½'ye yuvarlanır. Her zaman TEK bir en zayıf noktayı söyler (ya da önemlisi olmadığını).</p>
<h4>4. Senin seçimlerin ve kulakların</h4>
<ul><li><b>Mikser ayarların asla beat'in aleyhine sayılmaz.</b> Dar stereo, koyu ton, nakaratsız, introsuz, kendi tempon ya da uzunluğun, daha yüksek hi-hat'ler, başka enstrümanlar… Mikser'deki seçimin olarak gösterilir, sayılmaz.</li>
<li><b>Tür dışından sesler de senin seçimin.</b> Stüdyo onları asla kendisi seçmez, o yüzden puan kaybettirmezler. Değerlendirme bunun yerine beat'i nereye götürdüklerini söyler - örneğin udunun beat'i trap'ten uzaklaştırıp pop'a yaklaştırdığını.</li>
<li><b>Kimin sözünün geçtiğine puanların karar verir.</b> Verdiğin her 1-10, ekibin ağırlıklarını yeniden ayarlar: yaklaşık 30 puandan sonra seninle aynı fikirde olmayan jüriler çok daha az sayılır ({{Insights}} her birinin sana ne kadar uyduğunu gösterir).</li></ul>`],

["mixer", "Mikser", `
<h4>Tür ayarları - her yeni beat için senin zevkin</h4>
<ul><li><b>{{All genres}}</b>, tek bir tür ya da onun stillerinden biri (ikinci sıra). Daha dar olan kazanır: stil türü, tür de "{{All genres}}" ayarını geçer. House'un kendi sayfası var; pop ayarları ona ulaşmaz. Nokta, değiştirdiğin yeri gösterir.</li>
<li><b>{{Instruments}}</b>: tıkladıkça {{Normal}} → {{More}} → {{Always}} → {{Never}} → {{Less}} diye döner; + {{Add}} seçiciyi açar (aileler, his, arama) ve istediğin sesi ekler; × çıkarır. Duymak için enstrümanın üstüne gel (yanındaki küçük ses düzeyi %55'ten başlar).</li>
<li><b>{{Volumes}}</b>: her parti daha yüksek, daha kısık ya da sessiz.</li>
<li><b>{{Beat rules}}</b>: nakaratlar (0-4), verse uzunluğu, beat uzunluğu (yaklaşık - beat ona yakın biter; 5:00 üstü nakaratsız çalar), tempo aralığı, ton, intro / outro / köprü. Her "{{Default}}" kendi değerini gösterir.</li>
<li><b>{{Sound & feel}}</b>: gam, akorlar, melodi yoğunluğu, swing, davul anları, vuruculuk, hi-hat rulolar, beat boşlukları, nakarattan önce susma, 808 kaydırmaları ve sürüşü, ton, mekân, genişlik, plak, DJ dokunuşları. Her birinin ne yaptığını görmek için ? işaretinin üstüne gel.</li>
<li><b>{{Producer character}}</b> ({{Sound & feel}} içinde): {{Minimal}}, {{Hard}}, {{Melodic}} ya da {{Old-school}}. Stüdyonun seçimlerini, türün izin verdiği kadar bir yöne çeker. {{Off}} = tür olduğu gibi. Gri olan bu türe uymaz; düğmelerin altındaki satır nedenini söyler. Senin ayarladığın her zaman kazanır.</li>
<li><b>{{Drum variety}}</b> ({{Sound & feel}} içinde): her beat kendi davullarını alır, iki vuruş asla tıpatıp aynı olmaz. {{Same}} = set olduğu gibi; {{Wide}} = daha çok fark. Her beat'in raporu davul karakterini yazar.</li>
<li><b>{{Room for a voice}}</b>: melodinin her cümlede şarkıcıya ya da rapçiye ne kadar yer bıraktığı. {{Off}} = enstrümantal. <b>{{Timekeeper}}</b>: zamanı ne tutuyor - hi-hat, shaker, fırça, tef ya da parmak şıklatma. {{Default}} = her beat kendisininkini seçer.</li>
<li><b>{{Extras}}</b> ({{Sound & feel}} içinde): vokal chop'lar, DJ scratch'leri, cowbell tıkırtıları ve groove perküsyonu - türe göre {{Off}}, {{Less}}, {{Normal}} ya da {{More}}. Vokal chop'lar sen açana kadar kapalıdır. ▶ örnek çalar. <b>{{Edit a beat}}</b> içinde bitmiş bir beat'in chop'larını, scratch'lerini ve cowbell'ini kısabilir, açabilir ya da çıkarabilirsin.</li>
<li><b>{{~Restore our defaults (all genres)}}</b> stüdyonun kendi zevkini geri getirir (programın içinde durur, kaybolmaz).</li></ul>
<h4>Kayıtlı ayarlar - sakla ve paylaş</h4>
<p><b>{{Save as…}}</b> ayarlarını bir adla <code>My Beats › Mixer Settings</code> içine kaydeder. <b>{{Load settings}}</b> onlardan herhangi birine (ya da {{Studio defaults}} seçeneğine) geçer; <b>{{Undo load}}</b> önceki halini geri getirir. <b>{{Share}}</b> klasörü açar - dosyayı bir arkadaşına yolla, o da <b>{{Import}}</b> kullansın. İçe aktarılan dosyalar kontrol edilir; bozuk bir dosya hiçbir şeyi bozamaz.</p>
<h4>{{Edit a beat}}</h4>
<p>Mikserle yapılmış bir beat seç: ses seviyelerini değiştir, partileri sustur, bir enstrümanı, davul setini ya da 808'i değiştir veya bir parti için {{New melody}} düğmesine bas. <b>{{Notes}}</b> bir partinin notalarını gösterir: tıklayınca nota eklenir, sürükleyince yeri ya da uzunluğu değişir, {{Listen}} ile duyarsın. Bir nakarattaki değişiklik bütün nakaratlara geçer. Yeni bir beat olarak kaydedilir (<code>…_mix.mp3</code>) - orijinal kalır.</p>
<h4>{{My sounds}}</h4>
<p>Ses düzenleyici, içe aktardığın enstrümanlar ve her birinin nerede çaldığı - <b>Sesler ve enstrümanlar</b> bölümüne bak.</p>`],

["sounds", "Sesler ve enstrümanlar", `
<h4>80'den fazla enstrüman, hepsi serbestçe kullanılabilir</h4>
<p>Her ses ya stüdyo tarafından kodla yapılmıştır (kimseden kaydedilmedi) ya da ücretsiz bir CC0 / kamu malı kayıttır (VCSL, VSCO 2 CE, Karoryfer - CREDITS'e bak). Bu lisanslar sesleri yaptığın her şeyde, para karşılığında da kullanmana izin verir.</p>
<p>YouTube yine de bir beat'i yanlışlıkla işaretleyebilir (<b>Content ID</b>), çünkü başka prodüktörler de aynı ücretsiz kayıtları kullanır. Böyle bir talebe cevap verebilirsin: sesler CC0.</p>
<h4>Seçme ve dinleme ({{Create}} + {{Mixer}})</h4>
<ul><li><b>Aileler</b>: {{Keys}}, {{Bells & mallets}}, {{Strings}}, {{Guitars & plucks}}, {{Brass & winds}}, {{Synths}}, {{Choir}}, {{World}} ve {{Yours}}. <b>{{For {0}|trap}}</b> (senin türün) önce o türün kendi seslerini gösterir.</li>
<li><b>His</b>: {{Dark}}, {{Bright}}, {{Warm}}, {{Soft}}, {{Hard}}, {{Airy}} - tek tık listeyi süzer. Arama her adı bulur.</li>
<li><b>Duymak için üstüne gel</b>: bir tür içindeyken ses, o türün temposunda ve gamında kısa bir cümle çalar.</li>
<li><b>Kesik çizgili</b> ses tür dışındandır: yine bir tık uzakta, sadece senin seçimin diye işaretlidir. Stüdyo bunları asla kendisi seçmez, böylece her tür kendi kimliğini korur.</li>
<li>Bazı sesleri stüdyo hiçbir türde kendisi seçmez - metal gibi çınlayan çanlar (çan, boru çanlar, el çanları), klavsen ve tremolo yaylılar - ve modellenmiş naylon telli gitarın yerine kaydedilmiş akustik gitar gelir. Adını söyle ya da Mikserde aç, çalarlar.</li></ul>
<h4>{{My sounds}} ({{Mixer}})</h4>
<ul><li><b>{{Sound editor}}</b>: herhangi bir sesten başla, {{Tone}}, {{Attack}}, {{Length}}, {{Octave}}, {{Width}}, {{Drive}}, {{Room}}, {{Vibrato}} ve {{Level}} ayarlarını oynat, {{Listen}} düğmesine, sonra <b>{{Save as new sound}}</b> düğmesine bas. Yalnızca tarifi kaydedilir - küçüktür ve paylaşılan ayarlarla birlikte gider.</li>
<li><b>{{Import your own instrument or drum}}</b>: tek bir notanın kaydı (bütün klavyeye yayılır) ya da bir nota klasörü (en iyisi: nota başına bir dosya, <code>C4.wav</code> gibi adlarla). Her dosya kontrol edilir - notası, sessizlik, kırpılma, hışırtı, baştaki tık, davul mu gürültü mü - ve kısa bir rapor alırsın. Dosyaların bu bilgisayarda <code>samples\\_mine</code> içinde kalır; asla yüklenmez.</li>
<li><b>Kendi davul dosyaların</b>: dosyayı seç, hangi davulun yandığına bak (kick, snare, clap, hi-hat, açık hi-hat ya da rim) ve {{Import}} düğmesine bas. Bir dosya = bir vuruş; aynı davulun 8 dosyası sırayla çalabilir. Vuruştan önceki sessizlik kesilir, düzeyi stüdyonun davullarına getirilir. Loop ya da şarkı kabul edilmez. Sonrası diğer davulların gibidir: sürgüler, <b>{{Use it}}</b> ve {{Edit a beat}}.</li>
<li><b>Senin seçimin, senin sorumluluğun</b>: yalnızca kullanma hakkın olan sesleri içe aktar. Beat Lab bir sesin nereden geldiğini kontrol etmez ve sorumluluğunu almaz.</li>
<li><b>{{Drums}}</b>: ses düzenleyicide ses seçerken → <b>{{Drums}}</b> → kick, snare, clap, hi-hat, açık hi-hat, rim ya da 808, sonra bir set. Davulların kendi sürgüleri var - {{Pitch}}, {{Pitch drop}}, {{Tone}}, {{Body}}, {{Presence}}, {{Snap}}, {{Attack}}, {{Length}}, {{Drive}}, {{Room}}, {{Low cut}}, {{High cut}}, {{Hit variation}}, {{Level}} - ve <b>{{Layer with}}</b> aynı davulu ikinci bir setten karıştırır (ne kadar olacağını {{Layer mix}} belirler). {{Listen}} onu setin geri kalanıyla küçük bir groove içinde çalar. Davulun, setinkinin yerine, tam yaptığın gibi çalar.</li>
<li><b>{{Play it in}} … {{Use it}}</b>: her sesin altında türü (ya da hepsini), partiyi ve ne sıklıkta olacağını seç - <b>{{Always}}</b> (kendi seslerinde varsayılan), {{More}}, {{Normal}} ya da {{Less}} - sonra <b>{{Use it}}</b> düğmesine bas. O zamana kadar sesin henüz hiçbir yerde kullanılmadığı yazar. Nerede çaldığı hemen altında görünür; × onu geri çıkarır.</li>
<li><b>{{Hear it in a beat}}</b>: en yeni beat'ini {{Edit a beat}} içinde, ses yerleştirilmiş halde açar - duymak için {{Make the new version}} düğmesine bas. {{Edit a beat}} içinde davullarından herhangi birini tek bir beat'e sokup çıkarabilirsin de.</li>
<li>Seslerin <b>{{Create}}</b> sayfasında da var ({{Choose instruments}} → {{Yours}}) ve adıyla da çağırabilirsin: "a pop beat with meaow". Her ad tektir - alınmışsa (ya da bir stüdyo enstrümanının adıysa) numara eklenir.</li>
<li>Prodüktörün değerlendirmesi seslerini senin seçimin sayar - onlar yüzünden asla puan kırmaz, beat'i türünden uzaklaştırırlarsa söyler.</li>
<li><b>Paylaşma</b>: içe aktarılan sesler yalnızca ADIYLA paylaşılır (dosyası olmayan arkadaşın türün kendi sesini alır ve hangisinin eksik olduğu ona söylenir); düzenleyici sesleri tarif olarak gider ve arkadaşının bilgisayarında yeniden kurulur. Paylaşmadan önce kısa bir not çıkar.</li>
<li>{{Remove}} içe aktarılan dosyaları <code>samples\\_mine\\_to_delete</code> klasörüne taşır - hiçbir şey silinmez.</li></ul>`],

["pages", "Diğer sayfalar", `
<table class="g-t">
<tr><td><b>{{Library}}</b></td><td>Bütün beat'lerin: çal, ada, türe, stile ya da albüme göre ara ( / ) ("g-funk", "gfunk" ve "G Funk" hepsi olur), {{Beat Lab's own opinion}} ya da kendi puanına göre sırala, albümler, raporu aç, beat'i değiştir (sihirli değnek), klasöründe göster. <b>{{Write lyrics}}</b> (kalem): beat'in yeni sürümü daha önce yazdığın sözlerle açılır, <b>{{Copy all}}</b> hepsini yanında götürür. <b>{{Record your voice}}</b> (mikrofon): kulaklık tak, {{Record}} düğmesine bas ve beat'in üstüne rap yap ya da şarkı söyle. Sonra zamanlama sürgüsüyle hizala ve şarkıyı kaydet. Hepsi <code>My Beats › My Voice</code> içine düşer; beat olduğu gibi kalır.</td></tr>
<tr><td><b>{{Ratings}}</b></td><td>Beat'lere 1-10 puan ver. Doğru olan senin puanındır - ekip ona göre ayarlanır.</td></tr>
<tr><td><b>{{Insights}}</b></td><td>Türe göre notlar, ekibe karşı senin puanların ve her jürinin ne kadar senin gibi duyduğu.</td></tr>
<tr><td><b>{{Health}}</b></td><td>Stüdyonun kendi kontrolleri (araçlar, klasörler, sample'lar, disk) ve bir kendi testi. "{{Check the folder}}" kullanılmayan dosyaları _to_delete içine taşır - sen DELETE yazmadıkça hiçbir şey silinmez.</td></tr>
<tr><td><b>{{Settings}}</b></td><td>Dil (uygulama + Word raporları), takma adın ve albümün (MP3 etiketleri), prodüktör tag'i, beat klasörü, stem'ler, performans, bildirimler, tema, bir yapay zekâ uygulaması bağlama. Yeni sürüm çıkınca Oluştur sayfası gösterir: <b>{{Update now}}</b> neyin yeni olduğunu söyler ve önce sorar. Beat'lerin, seslerin ve ayarların olduğu gibi kalır.</td></tr>
</table>`],

["files", "Dosyaların", `
<ul><li><b>My Beats</b>: etiketlerinde adın, başlık, tür, BPM ve ton olan 320 kbps MP3'ler. Remikslerin adı <code>Song_Genre_Remix.mp3</code>.</li>
<li><b>Reports</b>: her beat'in tam bir raporu var (metin + Word, senin dilinde) - kitaplıktan aç.</li>
<li><b>{{Export for your music program}}</b>: beat'in üstündeki dışa aktarma düğmesi (kutudan çıkan ok) ya da Mikserde <b>{{Export}}</b>. FL Studio, Ableton, Logic ve diğerleri için: enstrüman başına bir WAV, MIDI notaları, bitmiş beat'in WAV'ı ve master öncesi miks, <code>My Beats › Pro Exports</code> içinde. Her şeyi 1. ölçüye koy ve tempoyu <code>Read me.txt</code> dosyasından al. Beat'in olduğu gibi kalır. MIDI'de kaydırmalar pitch bend olarak (aralık 24), perküsyon kendi notalarında, scratch'ler kendi kanalında durur.</li>
<li><b>{{To sell or send}}</b> (aynı pencere): kendi başlığın ve kapağınla bir MP3, beat'i satın alan için prodüktör tag'i olmayan bir kopya (MP3 ve WAV) ve ekstra olarak daha yüksek sesli bir kopya. Normal beat (-14 LUFS) yine daha iyi master'dır: Spotify ve YouTube yüksek şarkıları zaten kısar.</li>
<li><b>Stems</b> ({{Settings}}, başta kapalı): beat başına davul / bas / melodi MP3'leri, <code>My Beats › stems</code> içinde.</li>
<li><b>Mixer Settings</b>: kayıtlı ayarların, paylaşmaya hazır.</li>
<li><b>Kaldırma</b> işlemi, sen işaretlemedikçe beat'lerini, kendi seslerini ve zevkini korur.</li></ul>`],

["tips", "İpuçları", `
<ul>
<li>Bir türde beş net puandan sonra (8-10 ya da 1-4), o türdeki yeni beat'ler sevdiklerine biraz yaklaşır. Aynı derecede iyi taslaklardan zevkine yakın olan çalınır. {{Settings}}, <b>{{Your ratings}}</b> bunu kapatır ya da unutturur.</li>
<li>Her beat'e puan ver - hızlı bir 4 ya da 8 bile olur. Yaklaşık 30 puandan sonra ekip zevkine belirgin şekilde yaklaşır.</li>
<li>Hızlıca bir yön bulmak için aynı anda 3 tür yap, sonra kazanandan 3 beat yap.</li>
<li>Seçmeden önce enstrümanların üstüne gel - adlarını bilmen gerekmez.</li>
<li>Yakın ama tam değil mi? {{Change my last beat}} → {{Another take}} türü ve ayarları tutar, besteyi yeniler. "{{Make it better}}" en iyi kalitede yeni bir take'tir (ekip üç taslak çalar ve en iyisini tutar, o yüzden daha uzun sürer).</li>
<li>Vokal için {{Sound & feel}} içinde melodiyi {{Sparse}} yap, {{Beat rules}} içinde de 2 nakarat ya da daha uzun verse seç.</li>
<li>Hi-hat'ler fazla mı tıkırdıyor? {{Volumes}} içinde {{Hi-hats}} seviyesini kıs ya da {{Hi-hat rolls}} ayarını kapat.</li>
<li>Her seferinde tam aynı hissi mi istiyorsun? Mikserde kaydet, sonra projeye göre kayıtlı ayarların arasında geç.</li>
<li>Remiksler, tür şarkının temposuna yakınken en iyi duyulur - prodüktörün uyarısı hangi türlerin uyduğunu söyler.</li>
<li>Sevdiğin bir şarkının üstüne mi yazıyorsun? {{Beat like a song}} → {{Follow it closely}}: aynı akorlar, aynı yapı; verse'lerin ve nakaratların beklediğin yere düşer - yepyeni bir melodiyle.</li>
<li>Dosya adında nakarat zamanları yazar - nakaratına orada başla.</li>
<li>Bilgisayar meşgul mü? {{Settings}} → {{Performance}} → {{~Balanced (mid-range PC)}}: stüdyo kalanı kullanır, diğer uygulamaların akıcı kalır.</li>
<li>Kısayollar: Ctrl K komutlar, Boşluk çal (ya da üstünde olduğun düğmeye basar), Tab sonrakine geçer, ← → ileri-geri sar, / ara, Ctrl 1-4 sayfalar.</li>
</ul>`],

["agents", "Bir yapay zekâ asistanı kullansın", `
<p>Bu bilgisayardaki bir yapay zekâ uygulamasının sohbetinde istersin, beat bu pencerede belirir. İsteğe bağlıdır: Beat Lab onsuz da tam çalışır.</p>
<ol><li><b>{{Settings}} → {{Connect to an AI app}}</b> bölümünü aç. Bu bilgisayarda varsa Claude ve LM Studio görünür. <b>{{Connect}}</b> düğmesine bas; önce neyin değişeceğini söyler, <b>{{Disconnect}}</b> de geri alır.</li>
<li>O yapay zekâ uygulamasını tamamen kapat (saatin yanındaki simgelerden de) ve yeniden aç.</li>
<li>Ona sor: <i>"Beat Lab'de bana karanlık bir trap beat yap, sonra ekibin ne düşündüğünü söyle."</i></li></ol>
<ul><li>Beat ve remiks yapabilir, raporları okuyabilir, bir partiyi, birkaç partiyi ya da tek tek notaları değiştirebilir (hep yeni beat olarak kaydedilir), kendi seslerini kullanabilir ve dışa aktarabilir. Hiçbir şey silemez.</li>
<li>İstekleri seninkilerle aynı sırada bekler ve sen söylemedikçe senin işlerini durdurmaz.</li>
<li>Beat Lab bu bilgisayarda kalır. Asistanın okudukları (dosya adları, raporlar), o sohbetteki her şey gibi kullandığın yapay zekâ uygulamasına gider.</li>
<li>ChatGPT'nin web sitesi listede yok: bir web sitesi bilgisayarındaki bir programa doğrudan ulaşamaz.</li>
<li><b>MCP</b> destekleyen başka bir uygulama mı (Bionic, Cursor…)? Beat Lab'in <b>studio</b> klasöründeki <b>connect_agents.bat</b> oraya ne yazacağını gösterir.</li></ul>`],

["help", "Bir şey ters giderse", `
<ul>
<li><b>"ısınıyor"</b>: motor yükleniyor (ilk açılışta synth sesleri hazırlanır, bir iki dakika sürer). Ne istersen kendiliğinden başlar.</li>
<li><b>Uzun sürüyor</b>: çubuk her adımı gösterir; Durdur bir sonraki adımda işi bırakır ve yarım kalan beat'i siler.</li>
<li><b>Link kabul edilmiyor</b>: YouTube'daki Paylaş düğmesinden kopyala. Gizli veya yaş sınırlı videolar indirilemez.</li>
<li><b>Üzerine gelince ses yok</b>: enstrümanların yanındaki küçük önizleme sesini aç.</li>
<li><b>Discord'daki arkadaşların duymuyor</b>: yalnızca Beat Lab penceresini paylaşırsan Discord sesini almaz, çünkü Windows onu ayrı bir programda çalar. Bunun yerine ses açıkken <b>tüm ekranı</b> paylaş.</li>
<li><b>Bir şey bozuk</b>: Sağlık → Kontrolü çalıştır. Hâlâ düzelmedi mi? Setup → Repair'i aç: her adımı yeniden kontrol eder ve sadece eksik olanı indirir.</li>
</ul>`],
],
id: [
["start", "Mulai dari sini", `
<p>MooNxShaDoOW's Beat Lab menulis beat dan memainkannya dengan instrumen langsung di PC kamu - audionya dimainkan, bukan di-generate. Setelah terpasang, beat baru nggak butuh internet;
yang butuh cuma link lagu, remix, dan mencari lagu. Tiga klik, beat jadi:</p>
<ol><li><b>Bikin</b> - pilih mau ngapain (beat baru, remix…), lalu genre dan apa pun yang kamu suka.</li>
<li>Klik tombol <b>Bikin</b> - atau <b>Kejutkan aku</b>, kalau bingung mau pilih apa: yang diambil genre yang nggak ada di beat-beat terakhirmu. Beat ditulis, dimainkan, di-mix, dan dicek (beberapa menit, lebih lama tanpa kartu grafis NVIDIA). Lagi sibuk? Beat-nya nunggu di antrean.</li>
<li><b>Dengar dan kasih nilai</b> - di Koleksi atau Rating, kasih 1-10. Dari rating kamu, tim belajar seleramu.</li></ol>
<p class="g-tip">Nggak perlu ngetik: yang perlu ditempel cuma link lagu (ada tombol Tempel). YouTube paling lancar;
kalau YouTube lagi memblokir unduhan selama beberapa jam, tempel link Spotify, Apple Music, Deezer, atau SoundCloud dari lagu yang sama.
Beat yang harusnya mengikuti sebuah lagu nggak pernah diganti dengan beat genre biasa - kalau lagunya nggak bisa diambil, nggak ada yang dibuat dan kamu dikasih tahu alasannya.</p>`],

["make", "Apa saja yang bisa dibuat", `
<table class="g-t">
<tr><td><b>{{New beat}}</b></td><td>Sampai 3 genre sekaligus (masing-masing satu beat), atau sampai 3 beat dari satu genre. Tambah mood, sampai 3 instrumen, tempo dan key, durasi (2:00 sampai 10:00), dan jumlah hook (di atas 5:00 beat main tanpa hook), "{{Hook early}}", "{{Best quality}}". 12 genre: drill, trap, phonk, rage, plugg, g-funk, boom bap, lo-fi, hip hop, r&b, pop, house. Baris di bawah genre bilang kayak apa bunyinya. Pilih satu genre saja dan gayanya muncul di bawahnya: Jersey club, Detroit, Milwaukee, crunk (trap) - UK, New York, Chicago, Jersey, jerk drill (drill) - drift, Brazilian, Memphis (phonk) - pluggnB, dark plugg, jerk (plugg) - 90s g-funk (g-funk) - jazz rap (boom bap) - jazzhop (lo-fi) - modern West Coast, New Orleans bounce (hip hop) - neo soul, trap soul, new jack swing (r&b) - synth-pop, dance pop (pop) - deep, tech, afro house (house). Di Koleksi, beat house masuk ke pop.</td></tr>
<tr><td><b>{{Beat like a song}}</b></td><td>Tempel link lagu (YouTube, Spotify, Apple Music, Deezer, atau SoundCloud) atau klik <b>{{Use a song file}}</b> dan pilih lagu di PC ini: jadi beat BARU dengan tempo, key, dan rasa lagunya. Nyalakan <b>{{Follow it closely}}</b> dan dia juga memainkan chord lagunya dan mengikuti susunannya (di mana verse dan hook jatuh). Melodinya nggak pernah disalin. Pengaturan Mixer kamu nggak dipakai - lagunya yang menentukan. Kalau link-nya nggak bisa dipakai, nggak ada yang dibuat dan aplikasinya minta lagunya dengan cara lain.</td></tr>
<tr><td><b>{{Remix a song}}</b> <em class="b-exp">{{Experimental}}</em></td><td>Vokal penyanyinya tetap; studio memainkan genre baru di atas tempo, chord, dan struktur lagunya sendiri. Sampai 3 genre sekali jalan.</td></tr>
<tr><td><b>{{Swap instruments}}</b> <em class="b-exp">{{Experimental}}</em></td><td>Drum dan vokal lagunya tetap; instrumen yang kamu pilih memainkan ulang chord dan melodinya.</td></tr>
<tr><td><b>{{Change my last beat}}</b></td><td>{{Another take}}, {{Make it better}}, atau lebih gelap / lebih cerah / bass lebih banyak / bass lebih sedikit / hook lebih besar / verse lebih kosong / drum lebih nendang / lebih lebar / lebih keras / lebih pelan - pilih beberapa sekaligus, dan tiap pilihan bisa diatur <b>seberapa</b> ({{A little}}, {{Normal}}, {{A lot}}). Kalau beat-nya lebih dari satu, kamu pilih yang mana; tongkat ajaib di beat mana pun di Koleksi → <b>{{More control}}</b> membuka panel yang sama untuk beat itu. <b>{{Open in the Mixer}}</b> cuma satu klik, buat volume, instrumen, atau melodi baru. Yang asli selalu disimpan. <b>{{Part by part}}</b> mengubah beberapa hal sekaligus: drum tetap, melodi baru, bass dikasih suara lain (arahkan kursor ke suara buat dengar), plus satu perubahan cepat - semua dalam satu versi baru, dan yang kamu pertahankan dimainkan persis seperti sebelumnya. Perubahannya melekat di beat: buka di Mixer atau ekspor, tetap lebih gelap, dan tiap hook sebesar yang kamu bikin.</td></tr>
<tr><td><b>{{Check a song}}</b></td><td>Tim menilai beat terakhirmu, atau meriset lagu YouTube (genre, tempo, key, struktur).</td></tr>
</table>`],

["words", "Arti istilahnya", `
<table class="g-t">
<tr><td><b>{{Hook}}</b></td><td>Bagian yang diingat dan dinyanyikan semua orang (reff). Muncul 2 atau 3 kali di kebanyakan beat.</td></tr>
<tr><td><b>{{Verse}}</b></td><td>Bagian yang lebih panjang di antara hook, ada ruang buat nge-rap atau nyanyi.</td></tr>
<tr><td><b>808</b></td><td>Bass trap dan drill yang dalam dan panjang, namanya dari mesin drum lama. Lebih terasa daripada terdengar - speaker HP yang kecil hampir nggak bisa memutarnya.</td></tr>
<tr><td><b>BPM</b></td><td>Ketukan per menit: seberapa cepat beat-nya. 75 itu pelan, 140 itu cepat.</td></tr>
<tr><td><b>{{Key}}</b></td><td>Nada dasar dan suasana melodinya, misalnya Am. Huruf m kecil artinya minor, biasanya terdengar lebih gelap; tanpa m berarti mayor. Penyanyi memakainya buat cari beat yang cocok sama suaranya.</td></tr>
<tr><td><b>Stems</b></td><td>Beat dalam file terpisah - drum, bass, melodi - biar kamu atau sound engineer bisa mix sendiri.</td></tr>
<tr><td><b>Master</b></td><td>File jadinya: langkah terakhir meratakan suara dan membawanya ke kerasnya Spotify dan YouTube.</td></tr>
</table>`],

["how", "Cara sebuah beat dibuat", `
<ol><li><b>Rencananya.</b> DNA genre-nya (rentang tempo, pola drum, gaya 808, chord, instrumen) ditambah pengaturan Mixer kamu dan yang kamu pilih. Beat terakhirmu diingat, jadi yang berikutnya pakai bentuk, kit, dan progresi yang beda.</li>
<li><b>Komposer menulis</b> chord (dari perbendaharaan genre itu, jauh dari beat terakhirmu), melodi yang dibuat untuk chord itu, melodi pendamping, bass / 808, dan drum - tiap 4 bar ada yang berubah.</li>
<li><b>Instrumen asli memainkannya</b>: pustaka sampel CC0 gratis (Versilian, Karoryfer) dan synth buatan studio sendiri. <b>Session Player</b> di tim memainkan tiap bagian seperti musisi memainkan instrumen itu di genre itu: strings dan tiup legato (yang tiup ambil napas), chord gitar digenjreng dan melodinya pakai hammer-on, keys diurai dengan sentuhan ringan, siulan g-funk meluncur; drill, trap, dan pop pas di grid, boom bap, lo-fi, r&b, dan g-funk santai sedikit di belakang; plus warna tiap genre di instrumennya. Piano ganti pedal mengikuti harmoni (lengkap dengan bunyi asli saat tuts dilepas), strings, tiup, dan vokal meleset beberapa sen seperti pemain sungguhan, nada pelan lebih gelap dari nada keras bahkan di suara satu lapis, dan suara rekaman didahulukan dari suara model. <b>{{Human feel}}</b> di Mixer ({{Sound & feel}}) bikin permainannya lebih rapat atau lebih longgar. Baris Session Player di laporan menjelaskan cara beat itu dimainkan. (Pengetahuannya dari panduan para produser dan pemain - sumbernya ada di <code>session_player.py</code>.) <b>{{Producer}}</b> bekerja bareng: tiap bagian melodi ditaruh sesuai kerasnya yang benar-benar terdengar, low cut menyisakan bagian bawah buat 808 dan bass, dan bagian lain minggir saat melodi utama bernyanyi. <b>Mood</b> yang kamu pilih mengubah musiknya sendiri: kunci, chord, kecepatan, melodi, dan instrumen, selalu di dalam genrenya. Instrumen model buatan studio (Rhodes, Wurlitzer, organ, kotak musik, celesta, piano mainan, paduan suara, akordeon, harmonika, steelpan, handpan) dibangun dari cara yang asli menghasilkan bunyi - Rhodes cuma menggeram kalau dipukul keras. Tim menulis 16 draf di atas kertas dan cuma memainkan yang disepakati ({{Best quality}} memainkan tiga dan menyimpan yang terdengar paling bagus). Kalau kamu minta beberapa genre, beat berikutnya sudah dimainkan saat yang ini di-mastering; sebelum tiap beat, studio mengecek seberapa sibuk PC kamu dan seberapa panas kartu grafisnya, lalu melambat kalau perlu ({{Settings}} - {{Performance}} - {{~Light (older or busy PC)}} nggak pernah mengerjakan dua hal sekaligus).</li>
<li><b>Drum sendiri</b>: hi-hat, shaker, open hat, rim, kick, snare, dan clap dibuat khusus buat beat ini - dari pukulan asli atau dari nol - dan studio menyimpan yang paling nggak mirip dengan 40 beat terakhirmu. Hi-hat masuk di tempat yang beda tiap kali. (Laporannya bilang apa yang menjaga tempo.)</li>
<li><b>Mix dan master</b>: tiap instrumen diseimbangkan dan di-EQ sendiri-sendiri (nggak pernah seluruh mix), dengan sasaran rekaman asli genre itu - tiap beat mengikuti keseimbangan satu lagu asli, jadi beat-nya beda-beda seperti rekaman - lalu di-master ke level Spotify dan YouTube (-14 LUFS, puncak di bawah -2 dB).</li>
<li><b>Tim mendengarkan</b> dan menulis laporan yang kamu lihat (di bawah).</li></ol>
<p><b>Bentuk lagunya:</b> sekitar 3:30, atau dekat dengan durasi yang kamu atur di Mixer (sampai 10:00; di atas 5:00 tanpa hook), selalu dengan bagian yang wajar, intro, verse, dan <b>2 atau 3 hook</b> (masing-masing separuh beat). Hook 1 jatuh antara 0:30 dan 1:00. Beat dengan 2 hook menyisakan verse 3 yang panjang dan lega buat penyanyi atau rapper, dan lapisannya terus bergantian jadi nggak pernah diam. Satu suara khusus milik hook, verse makin lama makin penuh, tiap hook dicapai dengan cara lain, dan chord terakhir dibiarkan bergema. Nama file-nya kasih tahu di mana mulai nyanyi: <code>Trap_140BPM_Am_Hook1@45s_Hook2@115s.mp3</code>.</p>`],

["remix", "Remix (eksperimental)", `
<p class="g-tip">Jujur saja: remix itu eksperimental. Vokal yang dipisah dari lagu jadi nggak pernah sebersih acapella studio, dan chord barunya nggak selalu pas di bawah penyanyinya - jadi hasilnya beda-beda tiap lagu. Yang utama di Beat Lab adalah beat baru. Kalau mau memperbaiki remix, kodenya terbuka (MIT) - lihat README.</p>
<ul><li>Lagunya dipisah jadi vokal, drum, bass, dan musik; vokalnya dibersihkan biar musik lama nggak bocor.</li>
<li>Beat baru dibangun di atas ketukan lagunya sendiri: temponya diukur sampai 0,005 BPM dan grid-nya mengunci ke kick dan snare, jadi rap-nya tetap pas.</li>
<li>Kalau tempo lagunya jauh dari genre-nya (lagu 91 BPM jadi trap), lagunya dipercepat atau diperlambat sedikit kalau bisa (nadanya tetap), dan produser bilang genre mana yang lebih cocok.</li>
<li>Reff asli lagunya dicari (dari liriknya atau dari bagian yang berulang) dan diperlakukan sebagai hook.</li></ul>
<p class="g-tip">Hasil terbaik: lagu dengan ketukan jelas, dan genre yang dekat dengan tempo lagunya. Mau groove aslinya? Pakai {{Swap instruments}}.</p>
<p>Vokal dan lagunya tetap milik pemiliknya: tanya mereka dulu sebelum merilis atau menjual remix atau hasil ganti instrumen.</p>`],

["reviews", "Cara ulasan dihitung", `
<p>Tiap beat dapat <b>putusan</b>, <b>tim</b> tujuh juri, dan satu nilai: <b>{{Beat Lab's own opinion}}</b>. Itu pendapat sebuah program, selalu ditampilkan bareng titik terlemah beat-nya; nilaimu sendiri terpisah, dan telingamu yang memutuskan. Baca ini dulu - ini yang paling cocok dengan rating pembuatnya (r = 0,82).</p>
<h4>1. Putusan kritikus ({{GOOD}} / {{WEAK}} / {{BAD}})</h4>
<p>Dia mengukur beat-nya - kerasnya, puncak, bunyi klik, fase, lebar stereo, bagian bawah dan atas dibanding rekaman asli genre-nya, seberapa hook-nya naik, seberapa stabil groove-nya - dan mendengarkan dengan model pendengar AI: bunyinya seperti genre yang kamu minta nggak (dibanding lagu acuan genre itu dan contohmu sendiri)? Tiap masalah punya bobot:</p>
<table class="g-t"><tr><td>2</td><td>genre salah ("NOT TRAP YET"), bagian bawah keruh atau tipis</td></tr>
<tr><td>1</td><td>bunyi klik atau rusak, hi-hat tajam yang ngeklik, fase, kerasnya, hook yang nggak naik, mirip yang kamu tolak</td></tr>
<tr><td>½</td><td>catatan kecil: sempit, lembek, atau redup, mix beda dari acuan</td></tr></table>
<p><b>{{GOOD}}</b> = di bawah 1 · <b>{{WEAK}}</b> = 1 sampai 2,5 · <b>{{BAD}}</b> = 3 atau lebih, atau masalah genre plus apa pun yang lain. Nilai kritikus /10 = 10 - 1,5 × bobotnya, tetap di dalam putusannya ({{GOOD}} 8-10, {{WEAK}} 5-7, {{BAD}} 1-5).</p>
<p class="g-tip">Model pendengarnya menyebut instrumen sampel "nggak bersih" kayak apa pun bunyinya, dan "groove"-nya nggak bisa dengar timing (kami sengaja main di luar tempo dan angkanya malah naik) - jadi buat beat baru, angka kejernihan, hentakan drum, dan groove-nya ditampilkan tapi nggak pernah dihitung. Timing dan nada salah dicek di notnya langsung, sebelum beat dimainkan. Buat remix angkanya tetap dihitung (di sana bisa ada suara AI yang benar-benar kabur).</p>
<h4>2. Tim (tujuh juri, masing-masing 1-10)</h4>
<p>{{Producer}} (aransemen, DNA genre) · {{Listener}} (nendang nggak, bikin gerak nggak) · {{Singer}} (ruang buat vokal) · {{Rapper}} (pocket, tempo flow, bar sebelum hook) · DJ (intro, outro, drop, rentang tempo) · {{Engineer}} (master-nya) · A&R (bakal jalan nggak di luar sana). <b>{{Team verdict}}</b> adalah rata-ratanya, juri yang telinganya mirip kamu bobotnya lebih besar.</p>
<h4>3. {{Beat Lab's own opinion}} - satu nilai utama</h4>
<p>½ × nilai kritikus + ½ × rata-rata tim, lalu: hi-hat tajam yang ngeklik -1,5, hi-hat agak ngeklik -0,5, dan -0,5 buat tiap temuan spesialis (instrumen khas hilang di kebanyakan bagian, ada bagian yang menjauh dari acuan…). Putusan {{BAD}} membatasinya di 5. Dibulatkan ke ½. Selalu menyebut SATU titik terlemah (atau bilang nggak ada yang penting).</p>
<h4>4. Pilihanmu dan telingamu</h4>
<ul><li><b>Pengaturan Mixer kamu nggak pernah dihitung melawan beat.</b> Stereo sempit, nada gelap, tanpa hook, tanpa intro, tempo atau durasimu sendiri, hi-hat lebih keras, instrumen lain… ditulis sebagai pilihanmu di Mixer dan nggak dihitung.</li>
<li><b>Suara dari luar genre juga pilihanmu.</b> Studio nggak pernah memilihnya sendiri, jadi nggak mengurangi nilai. Ulasannya malah bilang ke mana suara itu membawa beat-nya - misalnya oud kamu menjauhkan beat dari trap dan mendekat ke pop.</li>
<li><b>Rating kamu menentukan siapa yang penting.</b> Tiap 1-10 dari kamu mengatur ulang bobot tim: setelah kira-kira 30 rating, juri yang nggak sependapat jauh lebih kecil bobotnya ({{Insights}} menunjukkan seberapa cocok tiap juri).</li></ul>`],

["mixer", "Mixer", `
<h4>Pengaturan genre - seleramu, buat tiap beat baru</h4>
<ul><li><b>{{All genres}}</b>, satu genre, atau salah satu gayanya (baris kedua). Yang lebih sempit menang: gaya di atas genre, genre di atas "{{All genres}}". House punya halaman sendiri; pengaturan pop nggak sampai ke sana. Titik menandai yang kamu ubah.</li>
<li><b>{{Instruments}}</b>: klik buat ganti {{Normal}} → {{More}} → {{Always}} → {{Never}} → {{Less}}; + {{Add}} membuka pemilih (keluarga, rasa, pencarian) dan memasukkan suara apa pun; × mengeluarkannya. Arahkan kursor ke instrumen buat dengar (volume kecil di sebelahnya mulai dari 55%).</li>
<li><b>{{Volumes}}</b>: tiap bagian lebih keras, lebih pelan, atau senyap.</li>
<li><b>{{Beat rules}}</b>: hook (0-4), panjang verse, durasi beat (kira-kira - beat-nya jatuh di dekat situ; di atas 5:00 main tanpa hook), rentang tempo, key, intro / outro / bridge. Tiap "{{Default}}" menampilkan nilainya.</li>
<li><b>{{Sound & feel}}</b>: tangga nada, chord, kepadatan melodi, swing, momen drum, hentakan, roll hi-hat, beat skip, jeda sebelum hook, slide dan drive 808, nada, ruang, lebar, vinyl, sentuhan DJ. Arahkan kursor ke ? buat tahu fungsinya masing-masing.</li>
<li><b>{{Producer character}}</b> (di {{Sound & feel}}): {{Minimal}}, {{Hard}}, {{Melodic}}, atau {{Old-school}}. Ini mencondongkan pilihan studio ke satu arah, di dalam batas genre-nya. {{Off}} = genre apa adanya. Yang abu-abu nggak cocok buat genre ini; baris di bawah tombol menjelaskan kenapa. Yang kamu atur sendiri selalu menang.</li>
<li><b>{{Drum variety}}</b> (di {{Sound & feel}}): tiap beat dapat drum sendiri, dan nggak ada dua pukulan yang persis sama. {{Same}} = kit persis apa adanya; {{Wide}} = lebih beda. Laporan tiap beat menyebut karakter drum-nya.</li>
<li><b>{{Room for a voice}}</b>: seberapa banyak tiap frasa yang disisakan melodi buat penyanyi atau rapper. {{Off}} = instrumental. <b>{{Timekeeper}}</b>: yang menjaga tempo - hi-hat, shaker, sikat, tamborin, atau jentikan jari. {{Default}} = tiap beat memilih sendiri.</li>
<li><b>{{Extras}}</b> (di {{Sound & feel}}): vocal chop, scratch DJ, ketukan cowbell, dan perkusi groove - {{Off}}, {{Less}}, {{Normal}}, atau {{More}}, per genre. Vocal chop mati sampai kamu nyalakan. ▶ memutar contohnya. Di <b>{{Edit a beat}}</b>, chop, scratch, dan cowbell di beat jadi bisa dipelankan, dikeraskan, atau dikeluarkan.</li>
<li><b>{{~Restore our defaults (all genres)}}</b> mengembalikan selera studio (sudah tertanam, nggak bisa hilang).</li></ul>
<h4>Pengaturan tersimpan - simpan dan bagikan</h4>
<p><b>{{Save as…}}</b> menyimpan pengaturanmu dengan nama di <code>My Beats › Mixer Settings</code>. <b>{{Load settings}}</b> beralih ke salah satunya (atau ke {{Studio defaults}}); <b>{{Undo load}}</b> mengembalikan yang tadi. <b>{{Share}}</b> membuka foldernya - kirim file-nya ke teman, lalu dia pakai <b>{{Import}}</b>. File yang diimpor dicek dulu; file yang rusak nggak bisa merusak apa-apa.</p>
<h4>{{Edit a beat}}</h4>
<p>Pilih beat yang dibuat dengan Mixer: ubah volume, senyapkan bagian, ganti instrumen, kit drum, atau 808, atau klik {{New melody}} di satu bagian. <b>{{Notes}}</b> menampilkan not sebuah bagian: klik buat menambah, seret buat memindahkan atau mengubah panjangnya, dan {{Listen}} buat dengar. Perubahan di satu hook masuk ke semua hook. Disimpan sebagai beat baru (<code>…_mix.mp3</code>) - yang asli tetap ada.</p>
<h4>{{My sounds}}</h4>
<p>Editor suara, instrumen yang kamu impor, dan di mana masing-masing main - lihat <b>Suara & instrumen</b>.</p>`],

["sounds", "Suara & instrumen", `
<h4>Lebih dari 80 instrumen, semuanya bebas dipakai</h4>
<p>Tiap suara dibuat studio lewat kode (nggak merekam siapa pun) atau rekaman gratis CC0 / domain publik (VCSL, VSCO 2 CE, Karoryfer - lihat CREDITS). Lisensi ini mengizinkan suaranya dipakai di apa pun yang kamu buat, termasuk buat cari uang.</p>
<p>YouTube masih bisa salah menandai beat (<b>Content ID</b>), karena produser lain memakai rekaman gratis yang sama. Klaim seperti itu bisa kamu jawab: suaranya CC0.</p>
<h4>Memilih dan mendengarnya ({{Create}} + {{Mixer}})</h4>
<ul><li><b>Keluarga</b>: {{Keys}}, {{Bells & mallets}}, {{Strings}}, {{Guitars & plucks}}, {{Brass & winds}}, {{Synths}}, {{Choir}}, {{World}}, dan {{Yours}}. <b>{{For {0}|trap}}</b> (genre-mu) menampilkan suara khas genre itu dulu.</li>
<li><b>Rasa</b>: {{Dark}}, {{Bright}}, {{Warm}}, {{Soft}}, {{Hard}}, {{Airy}} - satu klik menyaring daftarnya. Pencarian menemukan nama apa pun.</li>
<li><b>Arahkan kursor buat dengar</b>: di dalam satu genre, suaranya memainkan frasa pendek di tempo dan tangga nada genre itu.</li>
<li>Suara bergaris <b>putus-putus</b> berasal dari luar genre: tetap cuma satu klik, hanya ditandai sebagai pilihanmu. Studio nggak pernah memilihnya sendiri, jadi tiap genre tetap punya ciri khas.</li>
<li>Ada beberapa suara yang nggak pernah dipilih studio sendiri di genre mana pun - lonceng yang berdenting logam (lonceng, tubular bells, lonceng tangan), harpsichord, dan strings tremolo - dan gitar nilon model diganti gitar akustik rekaman. Sebut namanya atau naikkan di Mixer, nanti dia main.</li></ul>
<h4>{{My sounds}} ({{Mixer}})</h4>
<ul><li><b>{{Sound editor}}</b>: mulai dari suara apa pun, geser {{Tone}}, {{Attack}}, {{Length}}, {{Octave}}, {{Width}}, {{Drive}}, {{Room}}, {{Vibrato}}, dan {{Level}}, klik {{Listen}}, lalu <b>{{Save as new sound}}</b>. Yang disimpan cuma resepnya - kecil, dan ikut terbawa di pengaturan yang dibagikan.</li>
<li><b>{{Import your own instrument or drum}}</b>: satu rekaman satu nada (dimainkan ke seluruh keyboard) atau satu folder berisi nada (paling bagus: satu file per nada, dinamai seperti <code>C4.wav</code>). Tiap file dicek - nadanya, hening, pecah, desis, klik di awal, drum atau derau - dan kamu dapat laporan singkat. File kamu tetap di PC ini di <code>samples\\_mine</code>; nggak pernah diunggah.</li>
<li><b>File drum kamu sendiri</b>: pilih file-nya, lihat drum mana yang menyala (kick, snare, clap, hi-hat, open hat, atau rim), lalu klik {{Import}}. Satu file = satu pukulan; sampai 8 file drum yang sama bergantian. Hening sebelum pukulan dipotong dan kerasnya disamakan dengan drum studio. Loop atau lagu ditolak. Setelah itu cara pakainya sama seperti drum kamu yang lain: slider, <b>{{Use it}}</b>, dan {{Edit a beat}}.</li>
<li><b>Pilihanmu, tanggung jawabmu</b>: impor hanya suara yang berhak kamu pakai. Beat Lab nggak mengecek asal suara dan nggak bertanggung jawab atasnya.</li>
<li><b>{{Drums}}</b>: di editor suara, saat memilih suara → <b>{{Drums}}</b> → kick, snare, clap, hi-hat, open hat, rim, atau 808, lalu pilih kit. Drum punya slider sendiri - {{Pitch}}, {{Pitch drop}}, {{Tone}}, {{Body}}, {{Presence}}, {{Snap}}, {{Attack}}, {{Length}}, {{Drive}}, {{Room}}, {{Low cut}}, {{High cut}}, {{Hit variation}}, {{Level}} - dan <b>{{Layer with}}</b> mencampur drum yang sama dari kit kedua ({{Layer mix}} mengatur banyaknya). {{Listen}} memutarnya dalam groove kecil bareng sisa kit. Drum kamu main menggantikan drum kit-nya, persis seperti yang kamu buat.</li>
<li><b>{{Play it in}} … {{Use it}}</b>: di bawah tiap suara, pilih genre (atau semua genre), bagiannya, dan seberapa sering - <b>{{Always}}</b> (bawaan buat suaramu sendiri), {{More}}, {{Normal}}, atau {{Less}} - lalu klik <b>{{Use it}}</b>. Sebelum itu tertulis suaranya belum dipakai di mana-mana. Tempat mainnya tampil tepat di bawahnya; × mengeluarkannya lagi.</li>
<li><b>{{Hear it in a beat}}</b>: membuka beat terbarumu di {{Edit a beat}} dengan suaranya sudah terpasang - klik {{Make the new version}} buat dengar. Di {{Edit a beat}} kamu juga bisa memasang atau melepas drum kamu di satu beat.</li>
<li>Suaramu juga ada di <b>{{Create}}</b> ({{Choose instruments}} → {{Yours}}), dan bisa disebut namanya: "a pop beat with meaow". Tiap nama unik - kalau sudah dipakai (atau nama instrumen studio), ditambah nomor.</li>
<li>Ulasan produser menghitung suaramu sebagai pilihanmu - nilainya nggak pernah turun karena itu, dan kamu dikasih tahu kalau suara itu menjauhkan beat dari genre-nya.</li>
<li><b>Berbagi</b>: suara impor dibagikan lewat NAMA saja (teman yang nggak punya file-nya dapat suara khas genre itu, dan dikasih tahu mana yang kurang); suara dari editor dikirim sebagai resep dan dibangun ulang di PC temanmu. Ada catatan singkat sebelum kamu berbagi.</li>
<li>{{Remove}} memindahkan file impor ke <code>samples\\_mine\\_to_delete</code> - nggak ada yang dihapus.</li></ul>`],

["pages", "Halaman lainnya", `
<table class="g-t">
<tr><td><b>{{Library}}</b></td><td>Semua beat kamu: putar, cari ( / ) lewat nama, genre, gaya, atau album ("g-funk", "gfunk", dan "G Funk" semuanya bisa), urutkan menurut {{Beat Lab's own opinion}} atau nilaimu, album, buka laporan, ubah beat (tongkat ajaib), tampilkan di foldernya. <b>{{Write lyrics}}</b> (pena): versi baru sebuah beat terbuka dengan lirik yang sudah kamu tulis, dan <b>{{Copy all}}</b> membawa semuanya. <b>{{Record your voice}}</b> (mikrofon): pakai headphone, klik {{Record}}, lalu nge-rap atau nyanyi di atas beat. Setelah itu paskan dengan slider timing dan simpan lagunya. Semuanya masuk ke <code>My Beats › My Voice</code>; beat-nya sendiri nggak berubah.</td></tr>
<tr><td><b>{{Ratings}}</b></td><td>Kasih beat nilai 1-10. Nilaimu adalah kebenarannya - itu yang menyetel tim.</td></tr>
<tr><td><b>{{Insights}}</b></td><td>Nilai per genre, rating kamu lawan tim, dan seberapa mirip telinga tiap juri dengan telingamu.</td></tr>
<tr><td><b>{{Health}}</b></td><td>Pengecekan studio sendiri (alat, folder, sampel, disk) dan tes mandiri. "{{Check the folder}}" memindahkan file yang nggak terpakai ke _to_delete - nggak ada yang dihapus kecuali kamu ketik DELETE.</td></tr>
<tr><td><b>{{Settings}}</b></td><td>Bahasa (aplikasi + laporan Word), nama panggilan dan albummu (tag MP3), tag produser, folder beat, stem, performa, notifikasi, tema, menghubungkan aplikasi AI. Kalau ada versi baru, halaman Bikin menampilkannya: <b>{{Update now}}</b> bilang apa yang baru dan tanya dulu. Beat, suara, dan pengaturanmu tetap seperti semula.</td></tr>
</table>`],

["files", "File kamu", `
<ul><li><b>My Beats</b>: MP3 320 kbps dengan namamu, judul, genre, BPM, dan key di tag-nya. Remix dinamai <code>Song_Genre_Remix.mp3</code>.</li>
<li><b>Reports</b>: tiap beat punya laporan lengkap (teks + Word, dalam bahasamu) - buka dari Koleksi.</li>
<li><b>{{Export for your music program}}</b>: tombol ekspor di beat (panah keluar dari kotak), atau <b>{{Export}}</b> di Mixer. Buat FL Studio, Ableton, Logic, dan lainnya: satu WAV per instrumen, not MIDI, beat jadi dalam WAV, dan mix sebelum mastering, di <code>My Beats › Pro Exports</code>. Taruh semuanya di bar 1 dan atur tempo dari <code>Read me.txt</code>. Beat kamu tetap seperti semula. MIDI-nya berisi slide sebagai pitch bend (rentang 24), perkusi di not masing-masing, dan scratch di track sendiri.</li>
<li><b>{{To sell or send}}</b> (jendela yang sama): MP3 dengan judul dan sampulmu sendiri, salinan tanpa tag produser (MP3 dan WAV) buat pembeli beat, dan salinan lebih keras sebagai tambahan. Beat normal (-14 LUFS) tetap master yang lebih bagus: Spotify dan YouTube toh mengecilkan lagu yang keras.</li>
<li><b>Stems</b> ({{Settings}}, awalnya mati): MP3 drum / bass / melodi per beat di <code>My Beats › stems</code>.</li>
<li><b>Mixer Settings</b>: pengaturan tersimpanmu, siap dibagikan.</li>
<li><b>Copot pemasangan</b> tetap menyimpan beat, suara, dan seleramu, kecuali kamu centang.</li></ul>`],

["tips", "Tips & trik", `
<ul>
<li>Setelah lima rating jelas di satu genre (8 sampai 10, atau 1 sampai 4), beat baru di situ sedikit condong ke yang kamu suka. Di antara draf yang sama bagusnya, yang lebih dekat ke seleramu yang dimainkan. {{Settings}}, <b>{{Your ratings}}</b>, bisa mematikannya atau bikin lupa.</li>
<li>Nilai semua beat - 4 atau 8 yang cepat pun nggak apa-apa. Tim jadi jauh lebih dekat ke seleramu setelah kira-kira 30 rating.</li>
<li>Bikin 3 genre sekaligus biar cepat ketemu arah, lalu bikin 3 beat dari pemenangnya.</li>
<li>Arahkan kursor ke instrumen sebelum memilih - nggak perlu tahu namanya.</li>
<li>Hampir pas tapi belum? {{Change my last beat}} → {{Another take}} mempertahankan genre dan pengaturan dengan komposisi baru. "{{Make it better}}" adalah take baru dengan kualitas terbaik (tim memainkan tiga draf dan menyimpan yang terbaik, jadi lebih lama).</li>
<li>Buat vokal, setel melodi ke {{Sparse}} di {{Sound & feel}}, dan pilih 2 hook atau verse lebih panjang di {{Beat rules}}.</li>
<li>Hi-hat terlalu ngeklik? Turunkan {{Hi-hats}} di {{Volumes}}, atau matikan {{Hi-hat rolls}}.</li>
<li>Mau rasa yang persis sama tiap kali? Simpan di Mixer, lalu ganti-ganti pengaturan tersimpan sesuai proyek.</li>
<li>Remix paling enak kalau genre-nya dekat dengan tempo lagunya - peringatan dari produser bilang genre mana yang cocok.</li>
<li>Nulis di atas lagu yang kamu suka? {{Beat like a song}} → {{Follow it closely}}: chord dan susunannya sama, jadi verse dan hook kamu jatuh di tempat yang kamu harapkan - dengan melodi yang benar-benar baru.</li>
<li>Nama file-nya memuat waktu hook - mulai reff kamu di situ.</li>
<li>PC lagi sibuk? {{Settings}} → {{Performance}} → {{~Balanced (mid-range PC)}}: studio memakai yang tersisa, aplikasi lain tetap lancar.</li>
<li>Pintasan: Ctrl K perintah, Spasi putar (atau menekan tombol tempat kamu berada), Tab ke berikutnya, ← → maju mundur, / cari, Ctrl 1-4 halaman.</li>
</ul>`],

["agents", "Biarkan asisten AI memakainya", `
<p>Kamu minta di chat aplikasi AI di PC ini, dan beat-nya muncul di jendela ini. Ini opsional: Beat Lab jalan penuh tanpanya.</p>
<ol><li>Buka <b>{{Settings}} → {{Connect to an AI app}}</b>. Claude dan LM Studio tampil kalau ada di PC ini. Klik <b>{{Connect}}</b>; kamu dikasih tahu dulu apa yang berubah, dan <b>{{Disconnect}}</b> mengembalikannya.</li>
<li>Tutup aplikasi AI itu sepenuhnya (juga dari ikon di sebelah jam) dan buka lagi.</li>
<li>Minta ke dia: <i>"Bikinin aku beat trap gelap di Beat Lab, terus kasih tahu apa kata timnya."</i></li></ol>
<ul><li>Dia bisa bikin beat dan remix, baca laporan, mengubah satu bagian, beberapa bagian, atau not satu-satu (selalu disimpan sebagai beat baru), memakai suaramu sendiri, dan mengekspor. Dia nggak bisa menghapus apa pun.</li>
<li>Permintaannya antre di antrean yang sama dengan punyamu, dan dia nggak menghentikan tugasmu kecuali kamu suruh.</li>
<li>Beat Lab tetap di PC ini. Yang dibaca asistennya (nama file, laporan) masuk ke aplikasi AI yang kamu pakai, sama seperti hal lain di chat itu.</li>
<li>Situs web ChatGPT nggak ada di daftar: situs web nggak bisa menjangkau program di PC kamu secara langsung.</li>
<li>Aplikasi lain yang mendukung <b>MCP</b> (Bionic, Cursor…)? <b>connect_agents.bat</b> di folder <b>studio</b> Beat Lab menunjukkan apa yang harus diisi di sana.</li></ul>`],

["help", "Kalau ada masalah", `
<ul>
<li><b>"lagi pemanasan"</b>: mesinnya lagi dimuat (waktu pertama kali dibuka, suara synth dibuat dulu, satu-dua menit). Apa pun yang kamu minta langsung jalan sendiri.</li>
<li><b>Kok lama</b>: bar-nya menunjukkan tiap langkah; Stop berhenti di langkah berikutnya dan menghapus beat yang belum jadi.</li>
<li><b>Link-nya ditolak</b>: salin dari tombol Bagikan di YouTube. Video privat atau yang dibatasi umur nggak bisa diunduh.</li>
<li><b>Nggak ada suara pas kursor diarahkan</b>: naikkan volume pratinjau kecil di sebelah instrumen.</li>
<li><b>Teman di Discord tidak mendengar</b>: kalau kamu hanya membagikan jendela Beat Lab, Discord tidak ikut mengirim suaranya, karena Windows memutarnya di program terpisah. Bagikan <b>seluruh layar</b> dengan suara aktif.</li>
<li><b>Ada yang rusak</b>: Kesehatan → Cek kesehatan. Masih mentok? Buka Setup → Repair: tiap langkah dicek ulang dan yang diunduh cuma yang kurang.</li>
</ul>`],
],
ja: [
["start", "まずはここから", `
<p>MooNxShaDoOW's Beat Lab は、あなたのPCでビートを作曲して、楽器で演奏します - 音は生成ではなく演奏です。インストールが済めば、新しいビートにネットは不要です。
曲のリンク、リミックス、曲の検索には必要です。3クリックでビートができます：</p>
<ol><li><b>作る</b> - やりたいこと（新しいビート、リミックス…）を選んで、ジャンルやほかの好みを選びます。</li>
<li>もう一度<b>作る</b> - 迷ったら<b>おまかせで作る</b>：最近のビートで使っていないジャンルを選んでくれます。ビートは作曲、演奏、ミックス、レビューまで進みます（数分。NVIDIAのグラフィックカードがないともっとかかります）。作業中なら、順番待ちに入ります。</li>
<li><b>聴いて評価する</b> - 「ライブラリ」か「評価」で1〜10をつけてね。あなたの評価からチームが好みを学びます。</li></ol>
<p class="g-tip">文字入力はいりません：貼り付けるのは曲のリンクだけ（「貼り付け」ボタンがあります）。YouTubeがいちばん確実です。
YouTubeが数時間ダウンロードをブロックしているときは、同じ曲のSpotify、Apple Music、Deezer、SoundCloudのリンクを貼ってね。
曲に合わせるビートが、ありきたりなジャンルのビートにすり替わることはありません - 曲を取得できなければ何も作らず、理由をお知らせします。</p>`],

["make", "できること", `
<table class="g-t">
<tr><td><b>{{New beat}}</b></td><td>一度に3ジャンルまで（1曲ずつ）、または1つのジャンルで3曲まで。ムード、楽器3つまで、テンポとキー、長さ（2:00〜10:00）、フックの数（5:00を超えるとフックなし）、「{{Hook early}}」「{{Best quality}}」も選べます。12ジャンル：drill, trap, phonk, rage, plugg, g-funk, boom bap, lo-fi, hip hop, r&b, pop, house。ジャンルの下の1行で、どんな音かわかります。ジャンルを1つだけ選ぶと、その下にスタイルが出ます：Jersey club, Detroit, Milwaukee, crunk (trap) - UK, New York, Chicago, Jersey, jerk drill (drill) - drift, Brazilian, Memphis (phonk) - pluggnB, dark plugg, jerk (plugg) - 90s g-funk (g-funk) - jazz rap (boom bap) - jazzhop (lo-fi) - modern West Coast, New Orleans bounce (hip hop) - neo soul, trap soul, new jack swing (r&b) - synth-pop, dance pop (pop) - deep, tech, afro house (house)。ライブラリでは、house のビートは pop に入っています。</td></tr>
<tr><td><b>{{Beat like a song}}</b></td><td>曲のリンク（YouTube、Spotify、Apple Music、Deezer、SoundCloud）を貼るか、<b>{{Use a song file}}</b>を押してこのPCの曲を選びます。その曲のテンポ、キー、ノリで新しいビートができます。<b>{{Follow it closely}}</b>をオンにすると、曲のコードも弾いて、構成（バースとフックの位置）もなぞります。メロディをコピーすることはありません。ミキサーの設定は使わず、曲に合わせます。リンクが使えないときは何も作らず、別の方法で曲をたずねます。</td></tr>
<tr><td><b>{{Remix a song}}</b> <em class="b-exp">{{Experimental}}</em></td><td>歌声はそのまま。曲のテンポ、コード、構成に合わせて、スタジオが新しいジャンルを演奏します。一度に3ジャンルまで。</td></tr>
<tr><td><b>{{Swap instruments}}</b> <em class="b-exp">{{Experimental}}</em></td><td>曲のドラムと歌声はそのまま。選んだ楽器がコードとメロディを弾き直します。</td></tr>
<tr><td><b>{{Change my last beat}}</b></td><td>{{Another take}}、{{Make it better}}、または 暗く / 明るく / ベース多め / ベース少なめ / フックを大きく / バースをすっきり / ドラムを力強く / 広く / 大きく / 静かに - いくつでも選べて、それぞれ<b>どのくらい</b>か決められます（{{A little}}、{{Normal}}、{{A lot}}）。ビートが2曲以上あるときは、どれを変えるか選びます。ライブラリのビートにある魔法の杖 → <b>{{More control}}</b>で、そのビートの同じパネルが開きます。<b>{{Open in the Mixer}}</b>なら1クリックで、音量、楽器、新しいメロディを変えられます。元のビートは必ず残ります。<b>{{Part by part}}</b>は一度にいくつも変えられます：ドラムは残す、新しいメロディにする、ベースの音を変える（音にマウスを乗せると聴けます）、さらに簡単な変更も足す - 全部が1つの新しいバージョンになり、残したパートは前とまったく同じに演奏されます。変更はビートに残ります：ミキサーで開いても書き出しても、暗いままで、フックの大きさもそのままです。</td></tr>
<tr><td><b>{{Check a song}}</b></td><td>最後のビートをチームがレビューするか、YouTubeの曲を調べます（ジャンル、テンポ、キー、構成）。</td></tr>
</table>`],

["words", "言葉の意味", `
<table class="g-t">
<tr><td><b>{{Hook}}</b></td><td>みんなが覚えて口ずさむところ（サビ）。ほとんどのビートで2〜3回出てきます。</td></tr>
<tr><td><b>{{Verse}}</b></td><td>フックとフックの間の長めの部分。ラップや歌を入れる場所です。</td></tr>
<tr><td><b>808</b></td><td>トラップやドリルの深くて長いベース。名前は昔のドラムマシンから。耳より体で感じる音で、スマホの小さなスピーカーではほとんど鳴りません。</td></tr>
<tr><td><b>BPM</b></td><td>1分あたりの拍数、つまりビートの速さ。75は遅く、140は速いです。</td></tr>
<tr><td><b>{{Key}}</b></td><td>メロディの中心の音と雰囲気。たとえば Am。小さい m はマイナーで、暗めに聞こえることが多いです。m がなければメジャー。シンガーは自分の声に合うビートを探すのに使います。</td></tr>
<tr><td><b>Stems</b></td><td>ビートを別々のファイルにしたもの（ドラム、ベース、メロディ）。あなたやエンジニアが自分でミックスできます。</td></tr>
<tr><td><b>Master</b></td><td>完成したファイル。最後の仕上げで音を整え、SpotifyやYouTubeの再生音量に合わせます。</td></tr>
</table>`],

["how", "ビートができるまで", `
<ol><li><b>計画。</b>ジャンルのDNA（テンポの範囲、ドラムパターン、808のスタイル、コード、楽器）に、あなたのミキサー設定と選んだ内容を合わせます。最近のビートは覚えているので、次は構成もキットもコード進行も変わります。</li>
<li><b>作曲担当が書くのは</b>、コード（そのジャンルの引き出しから、最近のビートと違うもの）、そのコードのためのメロディ、カウンターメロディ、ベース / 808、ドラム。4小節ごとに何かが変わります。</li>
<li><b>本物の楽器が演奏します</b>：無料のCC0サンプル集（Versilian、Karoryfer）とスタジオ自身のシンセです。チームの<b>Session Player</b>は、そのジャンルでミュージシャンがその楽器を弾くように各パートを演奏します：弦と管はレガート（管は息つぎもします）、ギターはコードをストロークして、フレーズにはハンマリング、鍵盤は軽いタッチで転がし、g-funkの笛はすべるように。ドリル、トラップ、ポップはグリッドぴったり、ブーンバップ、ローファイ、R&B、g-funkは少し後ろにゆったり。楽器の音色もジャンルごとに変わります。ピアノは和音が動くたびにペダルを踏みかえ（鍵盤を離す本物の音つき）、弦や管や声は本物の奏者のように数セントずれ、1層だけの音でも弱い音は強い音より暗くなり、録音された音がモデリングの音より優先されます。ミキサーの<b>{{Human feel}}</b>（{{Sound & feel}}）で、演奏をタイトにもルーズにもできます。レポートの Session Player の行に、どう弾いたかが書かれます。（知識はプロデューサーや演奏者のガイドから。出典は <code>session_player.py</code> にあります。）<b>{{Producer}}</b>も一緒に働きます：メロディのパートは実際に聞こえる大きさで配置し、ローカットで低音は808とベースにゆずり、主役のメロディが歌うところではほかのパートがよけます。選んだ<b>ムード</b>で音楽そのものが変わります：キー、コード、速さ、メロディ、楽器。ジャンルらしさはそのままです。スタジオがモデリングした楽器（Rhodes、Wurlitzer、オルガン、オルゴール、チェレスタ、トイピアノ、合唱、アコーディオン、ハーモニカ、スティールパン、ハンドパン）は、本物が音を出す仕組みから作られています。Rhodesがうなるのは強く叩いたときだけです。チームは紙の上で16の下書きを書き、全員が納得した1つだけを演奏します（{{Best quality}}では3つ演奏して、いちばん良い音のものを残します）。複数のジャンルを頼むと、この曲のマスタリング中に次の曲の演奏が始まります。ビートを作る前には、PCの忙しさとグラフィックカードの温度を確認し、必要ならペースを落とします（{{Settings}} - {{Performance}} - {{~Light (older or busy PC)}}は、2つのことを同時にしません）。</li>
<li><b>専用のドラム</b>：ハット、シェイカー、オープンハット、リム、キック、スネア、クラップは、この1曲のために作られます。本物の打音から、またはゼロから。その中で、最近の40曲といちばん似ていないものを残します。ハットが入る場所も毎回変わります。（何がリズムを刻んでいるかはレポートに書かれます。）</li>
<li><b>ミックスとマスター</b>：楽器ごとにバランスとEQを整えます（ミックス全体には触りません）。目標はそのジャンルの本物のレコードで、1曲ごとに実在の1曲のバランスに合わせるので、レコードのようにビートごとに違いが出ます。最後に、SpotifyやYouTubeの再生音量に仕上げます（-14 LUFS、ピークは-2 dB以下）。</li>
<li><b>チームが聴いて</b>、レポートを書きます（くわしくは下で）。</li></ol>
<p><b>曲の形：</b>約3:30、またはミキサーで決めた長さの近く（最長10:00、5:00を超えるとフックなし）。イントロ、バース、<b>2〜3回のフック</b>（半々の割合）が自然に並びます。最初のフックは0:30〜1:00に来ます。フックが2回のビートは、3番のバースが長く空いていて歌やラップを入れやすく、音の層が入れかわり続けるので止まって聞こえません。フックだけで鳴る音が1つあり、バースはだんだん厚くなり、フックへの入り方は毎回違い、最後のコードは響いて消えます。どこから歌うかはファイル名でわかります：<code>Trap_140BPM_Am_Hook1@45s_Hook2@115s.mp3</code>。</p>`],

["remix", "リミックス（試験的）", `
<p class="g-tip">正直に言うと、リミックスは試験的です。完成した曲から抜き出した歌声は、スタジオのアカペラほどきれいにはならず、新しいコードがいつも歌にぴったり合うとも限りません。だから仕上がりは曲によって変わります。Beat Lab の主役は新しいビートです。リミックスを良くしたい人へ：コードは公開されています（MIT）。READMEを見てね。</p>
<ul><li>曲を歌声、ドラム、ベース、音楽に分けます。歌声は、元の音楽がもれないようにきれいにします。</li>
<li>新しいビートは曲そのものの拍の上に作られます。テンポは0.005 BPMまで測り、グリッドはキックとスネアに合わせるので、ラップがずれません。</li>
<li>曲のテンポがジャンルから遠いとき（91 BPMの曲をトラップにするなど）は、できる範囲で少し速く、または遅くします（音の高さはそのまま）。もっと合うジャンルはプロデューサーが教えます。</li>
<li>曲のサビを見つけて（歌詞や、くり返す場所から）、フックとして扱います。</li></ul>
<p class="g-tip">うまくいくコツ：ビートがはっきりした曲と、曲のテンポに近いジャンル。元のグルーヴがいいなら{{Swap instruments}}を使ってね。</p>
<p>歌声と曲の権利は持ち主のままです。リミックスや楽器の入れ替えを公開したり売ったりする前に、許可をもらってね。</p>`],

["reviews", "レビューの計算方法", `
<p>どのビートにも<b>判定</b>、7人の<b>チーム</b>、そして1つの点数がつきます：<b>{{Beat Lab's own opinion}}</b>。これはプログラムの意見で、いつもビートのいちばん弱いところと一緒に表示されます。あなたの点数は別で、決めるのはあなたの耳です。まずこれを見てね。作者自身の評価にいちばん近かった点数です（r = 0.82）。</p>
<h4>1. 批評家の判定（{{GOOD}} / {{WEAK}} / {{BAD}}）</h4>
<p>ビートを測ります（音量、ピーク、クリック音、位相、ステレオの広さ、ジャンルの本物のレコードと比べた低音と高音、フックの盛り上がり、グルーヴの安定）。さらにAIのリスニングモデルで聴きます：頼んだジャンルらしく聞こえるか（そのジャンルの参考曲やあなたの例と比較）。問題ごとに重みがあります：</p>
<table class="g-t"><tr><td>2</td><td>ジャンルが違う（「NOT TRAP YET」）、低音がこもる、または薄い</td></tr>
<tr><td>1</td><td>クリック音や乱れ、鋭くカチカチしたハット、位相、音量、盛り上がらないフック、あなたが却下したものに似ている</td></tr>
<tr><td>½</td><td>小さな注意：狭い、弱い、こもっている、参考曲とミックスが違う</td></tr></table>
<p><b>{{GOOD}}</b> = 1未満 · <b>{{WEAK}}</b> = 1〜2.5 · <b>{{BAD}}</b> = 3以上、またはジャンルの問題とほかの何か。批評家の点数（10点満点）= 10 - 1.5 × 重み。判定の範囲に収まります（{{GOOD}} 8〜10、{{WEAK}} 5〜7、{{BAD}} 1〜5）。</p>
<p class="g-tip">リスニングモデルは、サンプル楽器をどんな音でも「きれいじゃない」と言い、「グルーヴ」の数字はタイミングを聴き取れません（わざとリズムをずらして演奏したら、数字が上がりました）。だから新しいビートでは、明瞭さ、ドラムの力強さ、グルーヴの数字は表示だけで、点数には入りません。タイミングと音の間違いは、演奏の前に音符そのもので確認します。リミックスでは点数に入ります（AIによる本当のにじみが起こりうるため）。</p>
<h4>2. チーム（審査員7人、それぞれ1〜10）</h4>
<p>{{Producer}}（アレンジ、ジャンルのDNA）· {{Listener}}（ガツンとくるか、体が動くか）· {{Singer}}（声の入る余地）· {{Rapper}}（ポケット、フローに合うテンポ、フックまでの小節数）· DJ（イントロ、アウトロ、ドロップ、テンポの範囲）· {{Engineer}}（マスター）· A&R（世に出して通用するか）。<b>{{Team verdict}}</b>はその平均で、あなたと耳が近い審査員ほど重くなります。</p>
<h4>3. {{Beat Lab's own opinion}} - たった1つの点数</h4>
<p>½ × 批評家の点数 + ½ × チームの平均。そこから、鋭くカチカチしたハット -1.5、少しカチカチするハット -0.5、専門家の指摘1つごとに -0.5（代表的な楽器がほとんどの部分にない、参考から離れていく部分がある…）。{{BAD}}の判定なら最高5点。½単位に丸めます。いちばん弱いところを必ず1つ挙げます（大事な問題がなければ、そう言います）。</p>
<h4>4. あなたの選択とあなたの耳</h4>
<ul><li><b>ミキサーの設定で点が下がることはありません。</b>狭いステレオ、暗い音、フックなし、イントロなし、自分で決めたテンポや長さ、大きめのハット、別の楽器…は、ミキサーでのあなたの選択として表示され、点数には入りません。</li>
<li><b>ジャンルの外の音も、あなたの選択です。</b>スタジオが自分で選ぶことはないので、減点もありません。代わりに、ビートがどちらへ動いたかをレビューが伝えます。たとえば、ウードでトラップから離れてポップ寄りになった、というふうに。</li>
<li><b>だれの意見が重いかは、あなたの評価で決まります。</b>1〜10をつけるたびにチームの重みが変わり、30件ほどたつと、あなたと合わない審査員はずっと軽くなります（どのくらい合うかは{{Insights}}で見られます）。</li></ul>`],

["mixer", "ミキサー", `
<h4>ジャンルの設定 - あなたの好みを、新しいビートすべてに</h4>
<ul><li><b>{{All genres}}</b>、1つのジャンル、またはそのスタイル（2段目）。範囲が狭いほうが優先です：スタイル、ジャンル、「{{All genres}}」の順。House には専用ページがあり、pop の設定は届きません。変えたところには点がつきます。</li>
<li><b>{{Instruments}}</b>：クリックで {{Normal}} → {{More}} → {{Always}} → {{Never}} → {{Less}} と切り替わります。+ {{Add}} で選択画面（種類、感じ、検索）が開き、どんな音でも足せます。× で外します。楽器にマウスを乗せると聴けます（横の小さな音量は最初55%）。</li>
<li><b>{{Volumes}}</b>：パートごとに大きく、小さく、またはミュート。</li>
<li><b>{{Beat rules}}</b>：フック（0〜4）、バースの長さ、ビートの長さ（目安。その近くになります。5:00を超えるとフックなし）、テンポの範囲、キー、イントロ / アウトロ / ブリッジ。「{{Default}}」にはそれぞれの値が出ます。</li>
<li><b>{{Sound & feel}}</b>：スケール、コード、メロディの密度、スウィング、ドラムの見せ場、パンチ、ハイハットロール、ビートスキップ、フック前の抜き、808のスライドとドライブ、音色、空間、広さ、レコード、DJの味つけ。? にマウスを乗せると、それぞれの働きがわかります。</li>
<li><b>{{Producer character}}</b>（{{Sound & feel}}の中）：{{Minimal}}、{{Hard}}、{{Melodic}}、{{Old-school}}。ジャンルの範囲の中で、スタジオの選び方を一方向に寄せます。{{Off}} = ジャンルそのまま。灰色のものはこのジャンルに合いません。理由はボタンの下の行に出ます。自分で決めた設定がいつも優先です。</li>
<li><b>{{Drum variety}}</b>（{{Sound & feel}}の中）：ビートごとに専用のドラムになり、まったく同じ打音はありません。{{Same}} = キットそのまま、{{Wide}} = 違いを大きく。レポートにドラムの性格が書かれます。</li>
<li><b>{{Room for a voice}}</b>：フレーズごとに、歌やラップのためにメロディがどれだけ空けるか。{{Off}} = インスト。<b>{{Timekeeper}}</b>：リズムを刻むもの - ハイハット、シェイカー、ブラシ、タンバリン、指パッチン。{{Default}} = ビートごとにおまかせ。</li>
<li><b>{{Extras}}</b>（{{Sound & feel}}の中）：ボーカルチョップ、DJスクラッチ、カウベル、グルーヴのパーカッション - ジャンルごとに{{Off}}、{{Less}}、{{Normal}}、{{More}}。ボーカルチョップは、オンにするまで鳴りません。▶ で例を聴けます。<b>{{Edit a beat}}</b>では、できあがったビートのチョップ、スクラッチ、カウベルを小さく、大きく、または外せます。</li>
<li><b>{{~Restore our defaults (all genres)}}</b>で、スタジオ本来の好みに戻ります（内蔵なので消えることはありません）。</li></ul>
<h4>保存した設定 - 残して、分け合う</h4>
<p><b>{{Save as…}}</b>で、設定に名前をつけて <code>My Beats › Mixer Settings</code> に保存します。<b>{{Load settings}}</b>でどれにでも切り替えられます（{{Studio defaults}}も）。<b>{{Undo load}}</b>で前の設定に戻ります。<b>{{Share}}</b>でフォルダが開くので、ファイルを友だちに送って、<b>{{Import}}</b>してもらってね。読み込んだファイルは確認されるので、壊れたファイルでも何も壊れません。</p>
<h4>{{Edit a beat}}</h4>
<p>ミキサーで作ったビートを選びます。音量を変える、パートをミュートする、楽器やドラムキットや808を入れ替える、1つのパートで{{New melody}}を押す、など。<b>{{Notes}}</b>ではパートの音符が見られます：クリックで追加、ドラッグで移動や長さの変更、{{Listen}}で試聴。1つのフックを変えると、すべてのフックに反映されます。新しいビート（<code>…_mix.mp3</code>）として保存され、元のビートは残ります。</p>
<h4>{{My sounds}}</h4>
<p>サウンドエディター、読み込んだ楽器、それぞれがどこで鳴るか - <b>音と楽器</b>を見てね。</p>`],

["sounds", "音と楽器", `
<h4>80種類以上の楽器、どれも自由に使えます</h4>
<p>音はどれも、スタジオがコードで作ったもの（だれの録音でもありません）か、無料のCC0 / パブリックドメインの録音です（VCSL、VSCO 2 CE、Karoryfer - CREDITSを見てね）。これらのライセンスなら、作ったものすべてに音を使えます。お金をもらう場合も大丈夫です。</p>
<p>それでもYouTubeがビートを間違って検出することがあります（<b>Content ID</b>）。ほかのプロデューサーも同じ無料の録音を使っているからです。その申し立てには返答できます：音はCC0です。</p>
<h4>選び方と試聴（{{Create}} + {{Mixer}}）</h4>
<ul><li><b>種類</b>：{{Keys}}、{{Bells & mallets}}、{{Strings}}、{{Guitars & plucks}}、{{Brass & winds}}、{{Synths}}、{{Choir}}、{{World}}、そして{{Yours}}。<b>{{For {0}|trap}}</b>（あなたのジャンル）は、そのジャンルの音を先に見せます。</li>
<li><b>感じ</b>：{{Dark}}、{{Bright}}、{{Warm}}、{{Soft}}、{{Hard}}、{{Airy}} - 1クリックでしぼりこめます。検索ならどの名前も見つかります。</li>
<li><b>マウスを乗せて試聴</b>：ジャンルの中では、そのジャンルのテンポとスケールで短いフレーズが鳴ります。</li>
<li><b>点線</b>の音はジャンルの外のもの。同じく1クリックで選べて、あなたの選択だと印がつくだけです。スタジオが自分で選ぶことはないので、ジャンルらしさが保たれます。</li>
<li>どのジャンルでもスタジオが自分では選ばない音があります：金属的に響くベル（ベル、チューブラーベル、ハンドチャイム）、チェンバロ、トレモロの弦。モデリングのナイロンギターは、録音されたアコースティックギターに替わります。名前を言うか、ミキサーで上げれば鳴ります。</li></ul>
<h4>{{My sounds}} ({{Mixer}})</h4>
<ul><li><b>{{Sound editor}}</b>：好きな音から始めて、{{Tone}}、{{Attack}}、{{Length}}、{{Octave}}、{{Width}}、{{Drive}}、{{Room}}、{{Vibrato}}、{{Level}}を動かし、{{Listen}}を押してから<b>{{Save as new sound}}</b>。保存されるのはレシピだけなので小さく、設定を共有するときも一緒についていきます。</li>
<li><b>{{Import your own instrument or drum}}</b>：1つの音の録音（鍵盤全体で鳴らします）か、音のフォルダ（おすすめは1音1ファイル、名前は <code>C4.wav</code> のように）。ファイルごとに、音の高さ、無音、音割れ、ノイズ、最初のクリック音、ドラムか雑音かを調べて、短いレポートを出します。ファイルはこのPCの <code>samples\\_mine</code> に残り、アップロードされることはありません。</li>
<li><b>自分のドラムファイル</b>：ファイルを選び、どのドラムが光っているか見て（キック、スネア、クラップ、ハイハット、オープンハット、リム）、{{Import}}を押します。1ファイル = 1打。同じドラムなら8ファイルまで順番に鳴ります。打音の前の無音は切り、音量はスタジオのドラムにそろえます。ループや曲は受け付けません。あとはほかの自分のドラムと同じです：スライダー、<b>{{Use it}}</b>、{{Edit a beat}}。</li>
<li><b>あなたの選択、あなたの責任</b>：使う権利がある音だけを読み込んでね。Beat Lab は音の出どころを調べず、責任も負いません。</li>
<li><b>{{Drums}}</b>：サウンドエディターで音を選ぶとき → <b>{{Drums}}</b> → キック、スネア、クラップ、ハイハット、オープンハット、リム、808、それからキット。ドラムには専用のスライダーがあります：{{Pitch}}、{{Pitch drop}}、{{Tone}}、{{Body}}、{{Presence}}、{{Snap}}、{{Attack}}、{{Length}}、{{Drive}}、{{Room}}、{{Low cut}}、{{High cut}}、{{Hit variation}}、{{Level}}。<b>{{Layer with}}</b>では、別のキットの同じドラムを重ねられます（量は{{Layer mix}}で）。{{Listen}}を押すと、キットの残りと一緒に短いグルーヴで鳴ります。あなたのドラムは、作ったとおりのまま、キットのドラムの代わりに鳴ります。</li>
<li><b>{{Play it in}} … {{Use it}}</b>：音の下で、ジャンル（または全部）、パート、頻度を選びます - <b>{{Always}}</b>（自分の音の初期設定）、{{More}}、{{Normal}}、{{Less}}。そして<b>{{Use it}}</b>を押します。それまでは、まだどこでも使われていないと表示されます。鳴る場所はすぐ下に出て、× で外せます。</li>
<li><b>{{Hear it in a beat}}</b>：いちばん新しいビートが、その音を入れた状態で{{Edit a beat}}に開きます。{{Make the new version}}を押すと聴けます。{{Edit a beat}}では、自分のドラムを1曲だけに入れたり外したりもできます。</li>
<li>自分の音は<b>{{Create}}</b>にもあります（{{Choose instruments}} → {{Yours}}）。名前でも頼めます："a pop beat with meaow"。名前は重なりません。もう使われている名前（スタジオの楽器の名前も）なら番号がつきます。</li>
<li>プロデューサーのレビューは、自分の音をあなたの選択として数えます。それで点を下げることはなく、ジャンルから離れるときは教えてくれます。</li>
<li><b>共有</b>：読み込んだ音は名前だけが共有されます（ファイルを持っていない友だちには、そのジャンルの音が鳴り、足りない音が伝えられます）。エディターの音はレシピとして送られ、友だちのPCで作り直されます。共有の前に短いメモが出ます。</li>
<li>{{Remove}}は、読み込んだファイルを <code>samples\\_mine\\_to_delete</code> に移します。削除はされません。</li></ul>`],

["pages", "ほかのページ", `
<table class="g-t">
<tr><td><b>{{Library}}</b></td><td>あなたのビート全部：再生、名前、ジャンル、スタイル、アルバムで検索（ / ）（"g-funk"、"gfunk"、"G Funk" のどれでも見つかります）、{{Beat Lab's own opinion}}や自分の点数で並べ替え、アルバム、レポートを開く、ビートを変える（魔法の杖）、フォルダで表示。<b>{{Write lyrics}}</b>（ペン）：ビートの新しいバージョンは、前に書いた歌詞つきで開きます。<b>{{Copy all}}</b>で全部まとめてコピー。<b>{{Record your voice}}</b>（マイク）：ヘッドホンをつけて{{Record}}を押し、ビートに合わせてラップや歌を録ります。タイミングのスライダーで合わせて、曲を保存。全部 <code>My Beats › My Voice</code> に入ります。ビートはそのままです。</td></tr>
<tr><td><b>{{Ratings}}</b></td><td>ビートに1〜10をつけます。あなたの点数が正解で、チームはそれに合わせて調整されます。</td></tr>
<tr><td><b>{{Insights}}</b></td><td>ジャンルごとの点数、あなたとチームの評価の比較、審査員の耳がどれだけあなたに近いか。</td></tr>
<tr><td><b>{{Health}}</b></td><td>スタジオ自身のチェック（ツール、フォルダ、サンプル、ディスク）とセルフテスト。「{{Check the folder}}」は、使っていないファイルを _to_delete に移します。DELETE と入力しないかぎり、何も削除されません。</td></tr>
<tr><td><b>{{Settings}}</b></td><td>言語（アプリ + Wordレポート）、ニックネームとアルバム（MP3タグ）、プロデューサータグ、ビートのフォルダ、ステム、パフォーマンス、通知、テーマ、AIアプリの接続。新しいバージョンが出ると「作る」に表示されます：<b>{{Update now}}</b>は、何が新しいかを見せてから確認します。ビート、音、設定はそのままです。</td></tr>
</table>`],

["files", "あなたのファイル", `
<ul><li><b>My Beats</b>：320 kbpsのMP3。タグには名前、タイトル、ジャンル、BPM、キーが入ります。リミックスの名前は <code>Song_Genre_Remix.mp3</code>。</li>
<li><b>Reports</b>：どのビートにもくわしいレポートがあります（テキスト + Word、あなたの言語で）。ライブラリから開いてね。</li>
<li><b>{{Export for your music program}}</b>：ビートの書き出しボタン（箱から出る矢印）か、ミキサーの<b>{{Export}}</b>。FL Studio、Ableton、Logic などに：楽器ごとのWAV、MIDIの音符、完成したビートのWAV、マスタリング前のミックスが <code>My Beats › Pro Exports</code> に入ります。全部を1小節目に置いて、テンポは <code>Read me.txt</code> のとおりに。ビートはそのままです。MIDIでは、スライドはピッチベンド（範囲24）、パーカッションはそれぞれの音、スクラッチは専用トラックに入っています。</li>
<li><b>{{To sell or send}}</b>（同じ画面）：自分のタイトルとカバーをつけたMP3、買う人に渡すプロデューサータグなしのコピー（MP3とWAV）、おまけの大きめ音量のコピー。マスターとしては普通のビート（-14 LUFS）のほうが上です。大きすぎる曲は、SpotifyもYouTubeも下げるからです。</li>
<li><b>Stems</b>（{{Settings}}、最初はオフ）：ビートごとのドラム / ベース / メロディのMP3が <code>My Beats › stems</code> に入ります。</li>
<li><b>Mixer Settings</b>：保存した設定。いつでも共有できます。</li>
<li><b>アンインストール</b>しても、チェックを入れないかぎり、ビートも自分の音も好みも残ります。</li></ul>`],

["tips", "コツと裏ワザ", `
<ul>
<li>1つのジャンルで、はっきりした評価（8〜10か1〜4）が5件たまると、そのジャンルの新しいビートが少しあなたの好みに寄ります。同じくらい良い下書きなら、好みに近いほうを演奏します。{{Settings}}の<b>{{Your ratings}}</b>で、オフにしたり忘れさせたりできます。</li>
<li>どのビートも評価してね。ぱっと4や8でも大丈夫。30件ほどで、チームはぐっとあなたの好みに近づきます。</li>
<li>早く方向を決めたいなら、まず3ジャンルを同時に。それから勝ったジャンルで3曲。</li>
<li>楽器は選ぶ前にマウスを乗せて聴いてみてね。名前を知らなくても大丈夫。</li>
<li>惜しいけど違う？ {{Change my last beat}} → {{Another take}}なら、ジャンルと設定はそのままで曲を作り直します。「{{Make it better}}」は最高品質の新しいテイク（チームが下書きを3つ演奏して、いちばん良いものを残すので、時間がかかります）。</li>
<li>歌を入れるなら、{{Sound & feel}}でメロディを{{Sparse}}にして、{{Beat rules}}でフック2回か長めのバースを選んでね。</li>
<li>ハットがカチカチしすぎ？ {{Volumes}}で{{Hi-hats}}を下げるか、{{Hi-hat rolls}}をオフに。</li>
<li>毎回まったく同じ感じにしたい？ ミキサーで保存して、プロジェクトごとに設定を切り替えてね。</li>
<li>リミックスは、ジャンルが曲のテンポに近いほど良くなります。合うジャンルはプロデューサーが教えます。</li>
<li>好きな曲に合わせて書くなら、{{Beat like a song}} → {{Follow it closely}}：コードも構成も同じなので、バースとフックが思ったところに来ます。メロディはまったく新しいものです。</li>
<li>ファイル名にフックの時間が入っています。サビはそこから始めてね。</li>
<li>PCが忙しい？ {{Settings}} → {{Performance}} → {{~Balanced (mid-range PC)}}：スタジオは余った分だけを使うので、ほかのアプリもなめらかです。</li>
<li>ショートカット：Ctrl K コマンド、スペース 再生（または今いるボタンを押す）、Tab 次へ、← → 早戻し・早送り、/ 検索、Ctrl 1〜4 ページ。</li>
</ul>`],

["agents", "AIアシスタントに使ってもらう", `
<p>このPCのAIアプリのチャットで頼むと、このウィンドウにビートが出てきます。使うかどうかは自由です。なくても Beat Lab は全部使えます。</p>
<ol><li><b>{{Settings}} → {{Connect to an AI app}}</b>を開きます。このPCに Claude や LM Studio があれば表示されます。<b>{{Connect}}</b>を押すと、まず何が変わるかを教えます。<b>{{Disconnect}}</b>で元に戻せます。</li>
<li>そのAIアプリを完全に閉じて（時計の横のアイコンからも）、もう一度開きます。</li>
<li>こう頼んでみてね： <i>「Beat Lab で暗いトラップビートを作って、チームの感想を教えて」</i></li></ol>
<ul><li>ビートやリミックスを作る、レポートを読む、1つのパート、複数のパート、または音符を1つずつ変える（いつも新しいビートとして保存）、自分の音を使う、書き出す、ができます。何かを削除することはできません。</li>
<li>頼まれたことは、あなたのものと同じ順番待ちに並びます。あなたが言わないかぎり、あなたの作業を止めることはありません。</li>
<li>Beat Lab はこのPCの中だけで動きます。アシスタントが読んだもの（ファイル名、レポート）は、チャットのほかの内容と同じように、使っているAIアプリに渡ります。</li>
<li>ChatGPTのウェブサイトは一覧にありません。ウェブサイトからPCのプログラムに直接つなぐことはできないからです。</li>
<li><b>MCP</b>に対応したほかのアプリ（Bionic、Cursor…）を使うなら、Beat Lab の<b>studio</b>フォルダにある<b>connect_agents.bat</b>が、入力する内容を教えてくれます。</li></ul>`],

["help", "困ったときは", `
<ul>
<li><b>「ウォームアップ中」</b>：エンジンを読み込んでいます（初回はシンセの音を作るので1〜2分）。作りたいものは自動で始まります。</li>
<li><b>時間がかかる</b>：バーに各ステップが出ます。「停止」を押すと次のステップで止まり、作りかけのビートは削除されます。</li>
<li><b>リンクが受け付けられない</b>：YouTubeの「共有」ボタンからコピーしてね。非公開や年齢制限のある動画はダウンロードできません。</li>
<li><b>マウスを乗せても音が出ない</b>：楽器の横にある小さな試聴の音量を上げてね。</li>
<li><b>Discordの友だちに音が聞こえない</b>: Beat Labのウィンドウだけを共有すると、Discordはその音を送りません。Windowsが別のプログラムで再生しているためです。代わりに、音をオンにして<b>画面全体</b>を共有してください。</li>
<li><b>何かがおかしい</b>：ヘルス → ヘルスチェック実行。まだダメなら Setup → Repair を開いてね：全ステップを確認し直して、足りないものだけダウンロードします。</li>
</ul>`],
],
ko: [
["start", "여기서 시작해요", `
<p>MooNxShaDoOW's Beat Lab은 내 PC에서 비트를 쓰고 악기로 연주해요 - 소리는 생성이 아니라 연주예요. 설치만 끝나면 새 비트에는 인터넷이 필요 없어요.
노래 링크, 리믹스, 노래 찾기에는 필요해요. 클릭 세 번이면 비트가 나와요:</p>
<ol><li><b>만들기</b> - 하고 싶은 걸 고르고(새 비트, 리믹스…), 장르와 그 밖에 원하는 걸 골라요.</li>
<li>다시 <b>만들기</b> - 뭘 고를지 모르겠으면 <b>깜짝 비트</b>: 최근 비트에 없던 장르를 골라줘요. 비트를 쓰고, 연주하고, 믹싱하고, 검토까지 해요(몇 분, NVIDIA 그래픽카드가 없으면 더 걸려요). 작업 중이면 대기열에서 기다려요.</li>
<li><b>듣고 평가하기</b> - 라이브러리나 평가에서 1-10점을 줘요. 내 평가로 팀이 내 취향을 배워요.</li></ol>
<p class="g-tip">타이핑할 건 없어요: 붙여넣는 건 노래 링크뿐이에요(붙여넣기 버튼이 있어요). YouTube가 제일 잘 돼요.
YouTube가 몇 시간 동안 다운로드를 막으면, 같은 노래의 Spotify, Apple Music, Deezer, SoundCloud 링크를 대신 붙여넣어요.
노래를 따라가야 하는 비트가 흔한 장르 비트로 바뀌는 일은 절대 없어요 - 노래를 못 가져오면 아무것도 만들지 않고 이유를 알려줘요.</p>`],

["make", "무엇을 만들 수 있나요", `
<table class="g-t">
<tr><td><b>{{New beat}}</b></td><td>한 번에 장르 3개까지(하나씩), 또는 한 장르로 비트 3개까지. 분위기, 악기 3개까지, 템포와 키, 길이(2:00~10:00), 훅 개수(5:00가 넘으면 훅 없이 연주돼요), "{{Hook early}}", "{{Best quality}}"도 고를 수 있어요. 장르 12개: drill, trap, phonk, rage, plugg, g-funk, boom bap, lo-fi, hip hop, r&b, pop, house. 장르 아래 한 줄이 어떤 소리인지 알려줘요. 장르를 하나만 고르면 아래에 스타일이 나와요: Jersey club, Detroit, Milwaukee, crunk (trap) - UK, New York, Chicago, Jersey, jerk drill (drill) - drift, Brazilian, Memphis (phonk) - pluggnB, dark plugg, jerk (plugg) - 90s g-funk (g-funk) - jazz rap (boom bap) - jazzhop (lo-fi) - modern West Coast, New Orleans bounce (hip hop) - neo soul, trap soul, new jack swing (r&b) - synth-pop, dance pop (pop) - deep, tech, afro house (house). 라이브러리에서 house 비트는 pop 아래에 있어요.</td></tr>
<tr><td><b>{{Beat like a song}}</b></td><td>노래 링크(YouTube, Spotify, Apple Music, Deezer, SoundCloud)를 붙여넣거나 <b>{{Use a song file}}</b>를 눌러 이 PC의 노래를 골라요: 그 노래의 템포, 키, 느낌으로 새 비트가 나와요. <b>{{Follow it closely}}</b>를 켜면 노래의 코드도 연주하고 구성(벌스와 훅의 위치)도 따라가요. 멜로디는 절대 베끼지 않아요. 믹서 설정은 빠지고 노래가 결정해요. 링크를 쓸 수 없으면 아무것도 만들지 않고, 앱이 다른 방법으로 노래를 물어봐요.</td></tr>
<tr><td><b>{{Remix a song}}</b> <em class="b-exp">{{Experimental}}</em></td><td>가수의 목소리는 그대로 두고, 스튜디오가 노래의 템포, 코드, 구성 위에 새 장르를 연주해요. 한 번에 장르 3개까지.</td></tr>
<tr><td><b>{{Swap instruments}}</b> <em class="b-exp">{{Experimental}}</em></td><td>노래의 드럼과 목소리는 그대로 두고, 고른 악기가 코드와 멜로디를 다시 연주해요.</td></tr>
<tr><td><b>{{Change my last beat}}</b></td><td>{{Another take}}, {{Make it better}}, 또는 더 어둡게 / 더 밝게 / 베이스 많이 / 베이스 적게 / 훅 더 크게 / 벌스 더 비우기 / 드럼 더 세게 / 더 넓게 / 더 크게 / 더 작게 - 여러 개를 골라도 되고, 각각 <b>얼마나</b> 바꿀지 정해요({{A little}}, {{Normal}}, {{A lot}}). 비트가 여러 개면 어떤 걸 바꿀지 골라요. 라이브러리 비트의 마법봉 → <b>{{More control}}</b>를 누르면 그 비트로 같은 창이 열려요. <b>{{Open in the Mixer}}</b>는 클릭 한 번이면 돼요: 볼륨, 악기, 새 멜로디. 원본은 항상 남아요. <b>{{Part by part}}</b>는 여러 가지를 한꺼번에 바꿔요: 드럼은 그대로, 멜로디는 새로, 베이스는 다른 소리로(소리에 마우스를 올리면 들려요), 거기에 빠른 변경까지 - 전부 새 버전 하나에 담기고, 그대로 둔 건 전과 똑같이 연주돼요. 바꾼 건 비트에 남아요: 믹서에서 열거나 내보내도 여전히 더 어둡고, 훅도 만든 크기 그대로예요.</td></tr>
<tr><td><b>{{Check a song}}</b></td><td>팀이 마지막 비트를 평가하거나, YouTube 노래를 조사해요(장르, 템포, 키, 구성).</td></tr>
</table>`],

["words", "용어 뜻", `
<table class="g-t">
<tr><td><b>{{Hook}}</b></td><td>모두가 기억하고 따라 부르는 부분(후렴). 대부분의 비트에서 2~3번 나와요.</td></tr>
<tr><td><b>{{Verse}}</b></td><td>훅 사이의 더 긴 부분으로, 랩이나 노래를 넣을 자리예요.</td></tr>
<tr><td><b>808</b></td><td>트랩과 드릴의 깊고 긴 베이스로, 옛날 드럼 머신에서 온 이름이에요. 듣기보다 몸으로 느끼는 소리라 휴대폰의 작은 스피커로는 거의 안 들려요.</td></tr>
<tr><td><b>BPM</b></td><td>1분당 박자 수, 그러니까 비트의 빠르기예요. 75는 느리고 140은 빨라요.</td></tr>
<tr><td><b>{{Key}}</b></td><td>멜로디의 으뜸음과 분위기예요. 예를 들면 Am. 작은 m은 마이너로, 보통 더 어둡게 들려요. 없으면 메이저예요. 가수는 이걸로 목소리에 맞는 비트를 찾아요.</td></tr>
<tr><td><b>Stems</b></td><td>비트를 드럼, 베이스, 멜로디로 나눈 파일이에요. 직접 하거나 엔지니어가 믹싱할 수 있어요.</td></tr>
<tr><td><b>Master</b></td><td>완성 파일이에요: 마지막 단계에서 소리를 고르게 하고 Spotify와 YouTube가 재생하는 음량에 맞춰요.</td></tr>
</table>`],

["how", "비트가 만들어지는 과정", `
<ol><li><b>계획.</b> 장르의 DNA(템포 범위, 드럼 패턴, 808 스타일, 코드, 악기)에 내 믹서 설정과 고른 것을 더해요. 최근 비트를 기억하고 있어서, 다음 비트는 구성도 킷도 코드 진행도 달라져요.</li>
<li><b>작곡가가 쓰는 것</b>: 코드(그 장르의 코드 모음에서, 최근 비트와 다르게), 그 코드에 맞춘 멜로디, 카운터 멜로디, 베이스 / 808, 드럼 - 4마디마다 뭔가 바뀌어요.</li>
<li><b>진짜 악기가 연주해요</b>: 무료 CC0 샘플 라이브러리(Versilian, Karoryfer)와 스튜디오의 자체 신스예요. 팀의 <b>Session Player</b>는 그 장르의 연주자가 그 악기를 다루듯 파트마다 연주해요: 현악기와 관악기는 레가토로(관악기는 숨도 쉬어요), 기타 코드는 스트로크로, 기타 선율은 해머온으로, 건반은 가볍게 굴리듯, g-funk 휘슬은 미끄러지듯이. 드릴, 트랩, 팝은 그리드에 딱 맞게, 붐뱁, 로파이, r&b, g-funk는 살짝 뒤로 느긋하게. 악기 음색도 장르마다 달라요. 피아노는 화음이 바뀔 때마다 페달을 바꾸고(건반을 떼는 진짜 소리까지), 현악기, 관악기, 목소리는 진짜 연주자처럼 몇 센트씩 어긋나고, 레이어가 하나인 소리도 여린 음은 센 음보다 어둡고, 녹음된 소리가 모델링된 소리보다 먼저예요. 믹서의 <b>{{Human feel}}</b>({{Sound & feel}})로 연주를 더 타이트하게 또는 더 느슨하게 할 수 있어요. 보고서의 Session Player 줄에 어떻게 연주했는지 나와요. (이 지식은 프로듀서와 연주자들의 가이드에서 왔고, 출처는 <code>session_player.py</code>에 있어요.) <b>{{Producer}}</b>도 함께 일해요: 멜로디 파트는 실제로 들리는 크기에 맞춰 놓고, 로우컷으로 저음은 808과 베이스에게 남기고, 주 멜로디가 노래할 땐 다른 파트가 비켜줘요. 고른 <b>분위기</b>에 따라 음악 자체가 달라져요: 키, 코드, 속도, 멜로디, 악기까지, 장르는 그대로예요. 스튜디오가 모델링한 악기(Rhodes, Wurlitzer, 오르간, 뮤직박스, 첼레스타, 토이 피아노, 합창, 아코디언, 하모니카, 스틸팬, 핸드팬)는 진짜 악기가 소리 내는 방식대로 만들었어요 - Rhodes는 세게 칠 때만 으르렁거려요. 팀은 종이 위에 초안 16개를 쓰고 모두 동의한 하나만 연주해요({{Best quality}}는 세 개를 연주하고 제일 좋은 소리를 남겨요). 장르를 여러 개 요청하면 이 비트를 마스터링하는 동안 다음 비트를 벌써 연주해요. 비트를 만들기 전마다 PC가 얼마나 바쁜지, 그래픽카드가 얼마나 뜨거운지 보고 필요하면 속도를 늦춰요({{Settings}} - {{Performance}} - {{~Light (older or busy PC)}}는 절대 두 가지를 동시에 하지 않아요).</li>
<li><b>전용 드럼</b>: 하이햇, 셰이커, 오픈 햇, 림, 킥, 스네어, 클랩은 이 비트 하나만을 위해 만들어요 - 진짜 타격에서 또는 처음부터 - 그리고 최근 비트 40개와 가장 다르게 들리는 걸 남겨요. 하이햇이 들어오는 자리도 매번 달라요. (무엇이 박자를 지키는지는 보고서에 나와요.)</li>
<li><b>믹스와 마스터</b>: 악기마다 따로 밸런스와 EQ를 잡아요(전체 믹스는 건드리지 않아요). 목표는 그 장르의 진짜 음반이고, 비트마다 실제 노래 한 곡의 밸런스를 따르기 때문에 음반처럼 비트마다 달라요. 그다음 Spotify와 YouTube의 재생 음량으로 마스터링해요(-14 LUFS, 피크는 -2 dB 아래).</li>
<li><b>팀이 듣고</b> 지금 보는 보고서를 써요(아래에서 설명해요).</li></ol>
<p><b>노래 구성:</b> 약 3:30, 또는 믹서에서 정한 길이에 가깝게(최대 10:00, 5:00가 넘으면 훅 없이). 인트로, 벌스, <b>훅 2~3번</b>(반반)이 자연스럽게 이어져요. 첫 훅은 0:30~1:00 사이에 나와요. 훅이 2번인 비트는 3번째 벌스를 길게 비워 가수나 래퍼에게 자리를 주고, 레이어가 계속 돌아가서 멈춰 있지 않아요. 훅에만 나오는 소리가 하나 있고, 벌스는 점점 채워지고, 훅마다 들어가는 방식이 다르고, 마지막 코드는 울리며 끝나요. 어디서 노래를 시작할지는 파일 이름에 있어요: <code>Trap_140BPM_Am_Hook1@45s_Hook2@115s.mp3</code>.</p>`],

["remix", "리믹스 (실험적)", `
<p class="g-tip">솔직히 말하면 리믹스는 실험적이에요. 완성된 노래에서 떼어낸 목소리는 스튜디오 아카펠라만큼 깨끗하지 않고, 새 코드가 가수 밑에 늘 딱 맞는 것도 아니라서 결과가 노래마다 달라요. Beat Lab의 주인공은 새 비트예요. 리믹스를 더 좋게 만들고 싶다면 코드가 공개되어 있어요(MIT) - README를 봐요.</p>
<ul><li>노래를 목소리, 드럼, 베이스, 음악으로 나누고, 원래 음악이 새지 않게 목소리를 정리해요.</li>
<li>새 비트는 노래의 박자 위에 만들어요: 템포를 0.005 BPM까지 재고 그리드를 킥과 스네어에 맞춰서 랩이 박자를 벗어나지 않아요.</li>
<li>노래 템포가 장르와 멀면(91 BPM 노래를 트랩으로) 가능한 만큼 살짝 빠르게 또는 느리게 하고(음높이는 그대로), 프로듀서가 더 잘 맞는 장르를 알려줘요.</li>
<li>노래의 후렴을 찾아서(가사나 반복되는 곳으로) 훅으로 다뤄요.</li></ul>
<p class="g-tip">제일 잘 되는 경우: 박자가 또렷한 노래와 그 템포에 가까운 장르. 원래 그루브를 원하면 {{Swap instruments}}를 써요.</p>
<p>목소리와 노래는 여전히 주인의 것이에요: 리믹스나 악기를 바꾼 곡을 공개하거나 팔기 전에 먼저 허락을 받아요.</p>`],

["reviews", "평가는 어떻게 계산되나요", `
<p>비트마다 <b>판정</b>, 일곱 명의 <b>팀</b>, 그리고 점수 하나가 나와요: <b>{{Beat Lab's own opinion}}</b>. 프로그램의 의견이고, 항상 비트의 가장 약한 점과 함께 보여줘요. 내 점수는 따로 있고, 결정은 내 귀가 해요. 이 점수를 먼저 봐요 - 만든 사람의 평가와 가장 잘 맞았어요(r = 0.82).</p>
<h4>1. 평론가의 판정 ({{GOOD}} / {{WEAK}} / {{BAD}})</h4>
<p>비트를 재요 - 음량, 피크, 클릭음, 위상, 스테레오 폭, 장르의 진짜 음반과 비교한 저음과 고음, 훅이 얼마나 올라가는지, 그루브가 얼마나 안정적인지. 그리고 AI 청취 모델로 들어요: 요청한 장르처럼 들리나요(그 장르의 참고곡과 내 예시와 비교)? 문제마다 무게가 있어요:</p>
<table class="g-t"><tr><td>2</td><td>장르가 다름("NOT TRAP YET"), 탁하거나 얇은 저음</td></tr>
<tr><td>1</td><td>클릭음이나 끊김, 날카롭게 딱딱거리는 하이햇, 위상, 음량, 안 올라가는 훅, 내가 거절한 비트와 비슷함</td></tr>
<tr><td>½</td><td>작은 지적: 좁음, 약하거나 답답함, 믹스가 참고곡과 다름</td></tr></table>
<p><b>{{GOOD}}</b> = 1 미만 · <b>{{WEAK}}</b> = 1~2.5 · <b>{{BAD}}</b> = 3 이상, 또는 장르 문제에 다른 문제까지. 평론가 점수(10점 만점) = 10 - 1.5 × 무게, 판정 범위 안에서({{GOOD}} 8-10, {{WEAK}} 5-7, {{BAD}} 1-5).</p>
<p class="g-tip">청취 모델은 샘플 악기를 어떤 소리든 "깨끗하지 않다"고 하고, "그루브" 숫자는 타이밍을 못 들어요(일부러 박자를 어긋나게 연주했더니 숫자가 올라갔어요). 그래서 새 비트에서는 선명도, 드럼 펀치, 그루브 숫자를 보여주기만 하고 계산에는 안 넣어요. 타이밍과 틀린 음은 연주하기 전에 음표에서 직접 확인해요. 리믹스에서는 계산에 들어가요(거기선 진짜 AI 번짐이 생길 수 있어요).</p>
<h4>2. 팀 (심사위원 일곱 명, 각자 1-10점)</h4>
<p>{{Producer}}(편곡, 장르 DNA) · {{Listener}}(꽂히나, 몸이 움직이나) · {{Singer}}(목소리 자리) · {{Rapper}}(포켓, 플로우 템포, 훅 전 마디 수) · DJ(인트로, 아웃트로, 드롭, 템포 범위) · {{Engineer}}(마스터) · A&R(밖에서 통할까). <b>{{Team verdict}}</b>는 이들의 평균이고, 나와 비슷하게 듣는 심사위원일수록 비중이 커요.</p>
<h4>3. {{Beat Lab's own opinion}} - 단 하나의 점수</h4>
<p>½ × 평론가 점수 + ½ × 팀 평균, 그다음: 날카롭게 딱딱거리는 하이햇 -1.5, 살짝 딱딱거리는 하이햇 -0.5, 전문가 지적 하나마다 -0.5(대부분의 구간에 대표 악기가 없음, 참고곡에서 멀어지는 구간…). {{BAD}} 판정이면 최대 5점이에요. ½ 단위로 반올림해요. 항상 가장 약한 점 하나를 말해요(중요한 게 없으면 없다고 해요).</p>
<h4>4. 내 선택과 내 귀</h4>
<ul><li><b>내 믹서 설정은 절대 감점되지 않아요.</b> 좁은 폭, 어두운 톤, 훅 없음, 인트로 없음, 직접 정한 템포나 길이, 더 큰 하이햇, 다른 악기…는 믹서에서 내가 고른 것으로 표시되고 계산에 안 들어가요.</li>
<li><b>장르 밖의 소리도 내 선택이에요.</b> 스튜디오가 스스로 고르는 일이 없어서 점수를 깎지 않아요. 대신 그 소리가 비트를 어디로 데려가는지 알려줘요 - 예를 들면 우드 때문에 트랩에서 멀어지고 팝에 가까워졌다고요.</li>
<li><b>누구 말이 중요한지는 내 평가가 정해요.</b> 1-10점을 줄 때마다 팀의 비중이 바뀌어요: 평가가 30개쯤 되면 나와 의견이 다른 심사위원은 비중이 훨씬 작아져요(각자 얼마나 맞는지는 {{Insights}}에 나와요).</li></ul>`],

["mixer", "믹서", `
<h4>장르 설정 - 모든 새 비트에 들어가는 내 취향</h4>
<ul><li><b>{{All genres}}</b>, 장르 하나, 또는 그 장르의 스타일(둘째 줄). 더 좁은 쪽이 이겨요: 스타일, 장르, "{{All genres}}" 순서예요. House는 페이지가 따로 있어서 pop 설정이 안 닿아요. 점은 내가 바꾼 곳이에요.</li>
<li><b>{{Instruments}}</b>: 클릭하면 {{Normal}} → {{More}} → {{Always}} → {{Never}} → {{Less}} 순으로 바뀌어요. + {{Add}}를 누르면 선택 창(종류, 느낌, 검색)이 열리고 어떤 소리든 넣을 수 있어요. ×는 빼기예요. 악기에 마우스를 올리면 들려요(옆의 작은 볼륨은 55%로 시작해요).</li>
<li><b>{{Volumes}}</b>: 파트마다 더 크게, 더 작게, 또는 음소거.</li>
<li><b>{{Beat rules}}</b>: 훅(0-4), 벌스 길이, 비트 길이(대략 - 그 근처로 나와요. 5:00가 넘으면 훅 없이), 템포 범위, 키, 인트로 / 아웃트로 / 브리지. "{{Default}}"마다 값이 보여요.</li>
<li><b>{{Sound & feel}}</b>: 스케일, 코드, 멜로디 밀도, 스윙, 드럼 포인트, 펀치, 하이햇 롤, 비트 스킵, 훅 전 멈춤, 808 슬라이드와 드라이브, 톤, 공간, 폭, 바이닐, DJ 터치. ?에 마우스를 올리면 각각 뭘 하는지 나와요.</li>
<li><b>{{Producer character}}</b>({{Sound & feel}} 안): {{Minimal}}, {{Hard}}, {{Melodic}}, {{Old-school}}. 장르가 허락하는 범위 안에서 스튜디오의 선택을 한쪽으로 기울여요. {{Off}} = 장르 그대로. 회색은 이 장르에 안 맞는다는 뜻이고, 이유는 버튼 아래 줄에 나와요. 내가 직접 정한 게 항상 이겨요.</li>
<li><b>{{Drum variety}}</b>({{Sound & feel}} 안): 비트마다 전용 드럼이 생기고, 완전히 똑같은 타격은 없어요. {{Same}} = 킷 그대로, {{Wide}} = 더 다르게. 비트 보고서에 드럼의 성격이 나와요.</li>
<li><b>{{Room for a voice}}</b>: 멜로디가 프레이즈마다 가수나 래퍼에게 얼마나 비워주는지. {{Off}} = 연주곡. <b>{{Timekeeper}}</b>: 박자를 지키는 소리 - 하이햇, 셰이커, 브러시, 탬버린, 핑거 스냅. {{Default}} = 비트마다 알아서 골라요.</li>
<li><b>{{Extras}}</b>({{Sound & feel}} 안): 보컬 찹, DJ 스크래치, 카우벨, 그루브 퍼커션 - 장르마다 {{Off}}, {{Less}}, {{Normal}}, {{More}}. 보컬 찹은 켜기 전엔 꺼져 있어요. ▶를 누르면 예시가 나와요. <b>{{Edit a beat}}</b>에서는 완성된 비트의 찹, 스크래치, 카우벨을 줄이거나 키우거나 뺄 수 있어요.</li>
<li><b>{{~Restore our defaults (all genres)}}</b>를 누르면 스튜디오의 원래 취향으로 돌아가요(내장되어 있어서 사라지지 않아요).</li></ul>
<h4>저장한 설정 - 보관하고 공유하기</h4>
<p><b>{{Save as…}}</b>는 설정에 이름을 붙여 <code>My Beats › Mixer Settings</code>에 저장해요. <b>{{Load settings}}</b>로 그중 아무거나(또는 {{Studio defaults}}로) 바꿀 수 있고, <b>{{Undo load}}</b>는 전에 쓰던 걸 되돌려요. <b>{{Share}}</b>는 폴더를 열어요 - 파일을 친구에게 보내면 친구가 <b>{{Import}}</b>로 불러와요. 가져온 파일은 검사하고, 잘못된 파일이 뭔가를 망가뜨릴 수는 없어요.</p>
<h4>{{Edit a beat}}</h4>
<p>믹서로 만든 비트를 골라요: 볼륨을 바꾸고, 파트를 음소거하고, 악기나 드럼 킷이나 808을 바꾸거나, 파트 하나에서 {{New melody}}를 눌러요. <b>{{Notes}}</b>는 파트의 음표를 보여줘요: 클릭하면 추가, 끌면 이동하거나 길이가 바뀌고, {{Listen}}을 누르면 들려요. 훅 하나를 바꾸면 모든 훅에 들어가요. 새 비트(<code>…_mix.mp3</code>)로 저장되고 원본은 남아요.</p>
<h4>{{My sounds}}</h4>
<p>사운드 편집기, 가져온 악기, 그리고 각각 어디서 나오는지 - <b>사운드와 악기</b>를 봐요.</p>`],

["sounds", "사운드와 악기", `
<h4>80개가 넘는 악기, 전부 자유롭게 쓸 수 있어요</h4>
<p>모든 소리는 스튜디오가 코드로 만든 것(누구의 것도 녹음하지 않았어요)이거나 무료 CC0 / 퍼블릭 도메인 녹음이에요(VCSL, VSCO 2 CE, Karoryfer - CREDITS를 봐요). 이 라이선스는 내가 만드는 모든 것에 소리를 쓰게 해줘요. 돈을 받는 일에도요.</p>
<p>그래도 YouTube가 비트를 실수로 표시할 수 있어요(<b>Content ID</b>). 다른 프로듀서도 같은 무료 녹음을 쓰기 때문이에요. 그런 신고에는 답할 수 있어요: 소리는 CC0예요.</p>
<h4>고르고 듣기 ({{Create}} + {{Mixer}})</h4>
<ul><li><b>종류</b>: {{Keys}}, {{Bells & mallets}}, {{Strings}}, {{Guitars & plucks}}, {{Brass & winds}}, {{Synths}}, {{Choir}}, {{World}}, {{Yours}}. <b>{{For {0}|trap}}</b>(내 장르)는 그 장르의 소리를 먼저 보여줘요.</li>
<li><b>느낌</b>: {{Dark}}, {{Bright}}, {{Warm}}, {{Soft}}, {{Hard}}, {{Airy}} - 클릭 한 번으로 목록을 걸러요. 검색은 어떤 이름이든 찾아요.</li>
<li><b>마우스를 올려 듣기</b>: 장르 안에서는 그 장르의 템포와 스케일로 짧은 프레이즈가 나와요.</li>
<li><b>점선</b> 소리는 장르 밖의 것이에요: 똑같이 클릭 한 번이면 되고, 내 선택이라고 표시만 돼요. 스튜디오가 스스로 고르지 않아서 장르마다 색깔이 유지돼요.</li>
<li>어떤 장르에서도 스튜디오가 스스로 고르지 않는 소리가 있어요 - 쇳소리가 울리는 벨(벨, 튜블러 벨, 핸드 차임), 하프시코드, 트레몰로 현악기 - 그리고 모델링한 나일론 기타 대신 녹음한 어쿠스틱 기타가 나와요. 이름을 말하거나 믹서에서 올리면 연주돼요.</li></ul>
<h4>{{My sounds}} ({{Mixer}})</h4>
<ul><li><b>{{Sound editor}}</b>: 아무 소리에서나 시작해서 {{Tone}}, {{Attack}}, {{Length}}, {{Octave}}, {{Width}}, {{Drive}}, {{Room}}, {{Vibrato}}, {{Level}}을 움직이고, {{Listen}}을 누른 다음 <b>{{Save as new sound}}</b>를 눌러요. 저장되는 건 레시피뿐이라 작고, 공유한 설정과 함께 가요.</li>
<li><b>{{Import your own instrument or drum}}</b>: 음 하나의 녹음(건반 전체로 연주돼요) 또는 음이 든 폴더(제일 좋은 건 음마다 파일 하나, 이름은 <code>C4.wav</code>처럼). 파일마다 음높이, 무음, 클리핑, 잡음, 시작 클릭음, 드럼인지 소음인지 검사하고 짧은 보고서를 줘요. 파일은 이 PC의 <code>samples\\_mine</code>에 남고, 절대 업로드되지 않아요.</li>
<li><b>내 드럼 파일</b>: 파일을 고르고, 어떤 드럼이 켜져 있는지 보고(킥, 스네어, 클랩, 하이햇, 오픈 햇, 림), {{Import}}를 눌러요. 파일 하나 = 한 번 치기. 같은 드럼 파일은 8개까지 번갈아 나와요. 타격 전 무음은 잘라내고 음량은 스튜디오 드럼에 맞춰요. 루프나 노래는 안 받아요. 그다음은 내 다른 드럼과 똑같아요: 슬라이더, <b>{{Use it}}</b>, {{Edit a beat}}.</li>
<li><b>내 선택, 내 책임</b>: 쓸 권리가 있는 소리만 가져와요. Beat Lab은 소리가 어디서 왔는지 확인하지 않고 책임도 지지 않아요.</li>
<li><b>{{Drums}}</b>: 사운드 편집기에서 소리를 고를 때 → <b>{{Drums}}</b> → 킥, 스네어, 클랩, 하이햇, 오픈 햇, 림, 808, 그다음 킷. 드럼에는 전용 슬라이더가 있어요 - {{Pitch}}, {{Pitch drop}}, {{Tone}}, {{Body}}, {{Presence}}, {{Snap}}, {{Attack}}, {{Length}}, {{Drive}}, {{Room}}, {{Low cut}}, {{High cut}}, {{Hit variation}}, {{Level}} - <b>{{Layer with}}</b>는 다른 킷의 같은 드럼을 섞어요(양은 {{Layer mix}}로). {{Listen}}을 누르면 나머지 킷과 함께 짧은 그루브로 들려줘요. 내 드럼은 만든 그대로, 킷의 드럼 대신 연주돼요.</li>
<li><b>{{Play it in}} … {{Use it}}</b>: 소리 아래에서 장르(또는 전체), 파트, 얼마나 자주 나올지 골라요 - <b>{{Always}}</b>(내 소리의 기본값), {{More}}, {{Normal}}, {{Less}} - 그리고 <b>{{Use it}}</b>를 눌러요. 그전까지는 아직 아무 데도 안 쓰인다고 나와요. 어디서 연주되는지는 바로 아래에 보이고, ×로 빼요.</li>
<li><b>{{Hear it in a beat}}</b>: 최신 비트를 그 소리가 들어간 채로 {{Edit a beat}}에서 열어요 - {{Make the new version}}을 누르면 들을 수 있어요. {{Edit a beat}}에서는 내 드럼을 비트 하나에만 넣거나 뺄 수도 있어요.</li>
<li>내 소리는 <b>{{Create}}</b>에도 있고({{Choose instruments}} → {{Yours}}), 이름으로 부를 수도 있어요: "a pop beat with meaow". 이름은 겹치지 않아요 - 이미 있거나 스튜디오 악기 이름이면 번호가 붙어요.</li>
<li>프로듀서 평가는 내 소리를 내 선택으로 봐요 - 그걸로 점수를 깎지 않고, 비트가 장르에서 멀어지면 알려줘요.</li>
<li><b>공유</b>: 가져온 소리는 이름만 공유돼요(파일이 없는 친구에게는 그 장르의 소리가 나오고, 뭐가 빠졌는지 알려줘요). 편집기 소리는 레시피로 가서 친구 PC에서 다시 만들어져요. 공유하기 전에 짧은 안내가 나와요.</li>
<li>{{Remove}}는 가져온 파일을 <code>samples\\_mine\\_to_delete</code>로 옮겨요 - 아무것도 삭제되지 않아요.</li></ul>`],

["pages", "다른 페이지들", `
<table class="g-t">
<tr><td><b>{{Library}}</b></td><td>내 비트 전부: 재생, 이름, 장르, 스타일, 앨범으로 검색( / )("g-funk", "gfunk", "G Funk" 다 돼요), {{Beat Lab's own opinion}}이나 내 점수로 정렬, 앨범, 보고서 열기, 비트 바꾸기(마법봉), 폴더에서 보기. <b>{{Write lyrics}}</b>(펜): 비트의 새 버전을 열면 전에 쓴 가사가 그대로 있고, <b>{{Copy all}}</b>은 전부 복사해요. <b>{{Record your voice}}</b>(마이크): 헤드폰을 쓰고 {{Record}}를 누른 다음 비트에 맞춰 랩하거나 노래해요. 타이밍 슬라이더로 맞추고 노래를 저장해요. 모두 <code>My Beats › My Voice</code>에 들어가고, 비트는 그대로예요.</td></tr>
<tr><td><b>{{Ratings}}</b></td><td>비트에 1-10점을 줘요. 내 점수가 정답이에요 - 팀이 거기에 맞춰져요.</td></tr>
<tr><td><b>{{Insights}}</b></td><td>장르별 점수, 내 평가와 팀 평가 비교, 심사위원마다 나와 얼마나 비슷하게 듣는지.</td></tr>
<tr><td><b>{{Health}}</b></td><td>스튜디오 자체 점검(도구, 폴더, 샘플, 디스크)과 자체 테스트. "{{Check the folder}}"는 안 쓰는 파일을 _to_delete로 옮겨요 - DELETE라고 입력하지 않으면 아무것도 삭제되지 않아요.</td></tr>
<tr><td><b>{{Settings}}</b></td><td>언어(앱 + Word 보고서), 닉네임과 앨범(MP3 태그), 프로듀서 태그, 비트 폴더, 스템, 성능, 알림, 테마, AI 앱 연결. 새 버전이 나오면 만들기 페이지에 보여요: <b>{{Update now}}</b>는 뭐가 새로운지 알려주고 먼저 물어봐요. 비트, 소리, 설정은 그대로예요.</td></tr>
</table>`],

["files", "내 파일", `
<ul><li><b>My Beats</b>: 320 kbps MP3예요. 태그에 이름, 제목, 장르, BPM, 키가 들어가요. 리믹스 이름은 <code>Song_Genre_Remix.mp3</code>예요.</li>
<li><b>Reports</b>: 비트마다 전체 보고서가 있어요(텍스트 + Word, 내 언어로) - 라이브러리에서 열어요.</li>
<li><b>{{Export for your music program}}</b>: 비트의 내보내기 버튼(상자에서 나오는 화살표) 또는 믹서의 <b>{{Export}}</b>. FL Studio, Ableton, Logic 등에서 쓸 수 있게 악기마다 WAV 하나, MIDI 음표, 완성된 비트 WAV, 마스터링 전 믹스가 <code>My Beats › Pro Exports</code>에 들어가요. 전부 1마디에 놓고 템포는 <code>Read me.txt</code>대로 맞춰요. 비트는 그대로예요. MIDI에는 슬라이드가 피치 벤드(범위 24)로, 퍼커션이 각자의 음에, 스크래치가 별도 트랙에 있어요.</li>
<li><b>{{To sell or send}}</b>(같은 창): 내 제목과 커버를 넣은 MP3, 비트를 사는 사람을 위한 프로듀서 태그 없는 사본(MP3와 WAV), 덤으로 더 큰 소리 사본. 보통 비트(-14 LUFS)가 더 좋은 마스터예요: Spotify와 YouTube는 큰 노래를 어차피 줄여요.</li>
<li><b>Stems</b>({{Settings}}, 처음엔 꺼짐): 비트마다 드럼 / 베이스 / 멜로디 MP3가 <code>My Beats › stems</code>에 들어가요.</li>
<li><b>Mixer Settings</b>: 저장한 설정이에요. 바로 공유할 수 있어요.</li>
<li><b>프로그램 제거</b>를 해도 체크하지 않으면 비트, 내 소리, 취향은 남아요.</li></ul>`],

["tips", "팁과 요령", `
<ul>
<li>한 장르에 확실한 평가(8~10점 또는 1~4점)가 5개 모이면, 그 장르의 새 비트가 좋아한 쪽으로 살짝 기울어요. 똑같이 좋은 초안 중에서는 내 취향에 가까운 걸 연주해요. {{Settings}}의 <b>{{Your ratings}}</b>에서 끄거나 잊게 할 수 있어요.</li>
<li>비트마다 평가해요 - 대충 4나 8이라도 괜찮아요. 평가가 30개쯤 되면 팀이 내 취향에 눈에 띄게 가까워져요.</li>
<li>방향을 빨리 찾으려면 장르 3개를 한꺼번에 만들고, 이긴 장르로 비트 3개를 만들어요.</li>
<li>고르기 전에 악기에 마우스를 올려봐요 - 이름은 몰라도 돼요.</li>
<li>거의 맞는데 아쉬워요? {{Change my last beat}} → {{Another take}}는 장르와 설정은 두고 새로 작곡해요. "{{Make it better}}"는 최고 품질의 새 테이크예요(팀이 초안 셋을 연주하고 제일 좋은 걸 남겨서 더 오래 걸려요).</li>
<li>보컬을 넣을 거면 {{Sound & feel}}에서 멜로디를 {{Sparse}}로 하고, {{Beat rules}}에서 훅 2번이나 더 긴 벌스를 골라요.</li>
<li>하이햇이 너무 딱딱거려요? {{Volumes}}에서 {{Hi-hats}}를 낮추거나 {{Hi-hat rolls}}를 꺼요.</li>
<li>매번 똑같은 느낌을 원해요? 믹서에 저장하고 프로젝트마다 저장한 설정을 바꿔 써요.</li>
<li>리믹스는 장르가 노래 템포에 가까울 때 제일 좋아요 - 어떤 장르가 맞는지 프로듀서가 알려줘요.</li>
<li>좋아하는 노래에 맞춰 쓰고 있어요? {{Beat like a song}} → {{Follow it closely}}: 코드도 구성도 같아서 벌스와 훅이 예상한 곳에 와요 - 멜로디는 완전히 새것이에요.</li>
<li>파일 이름에 훅 시간이 있어요 - 거기서 후렴을 시작해요.</li>
<li>PC가 바빠요? {{Settings}} → {{Performance}} → {{~Balanced (mid-range PC)}}: 스튜디오는 남는 만큼만 쓰고 다른 앱은 계속 부드러워요.</li>
<li>단축키: Ctrl K 명령, 스페이스 재생(또는 지금 있는 버튼 누르기), Tab 다음으로, ← → 앞뒤로 이동, / 검색, Ctrl 1-4 페이지.</li>
</ul>`],

["agents", "AI 비서에게 맡기기", `
<p>이 PC의 AI 앱 채팅에서 부탁하면 비트가 이 창에 나타나요. 선택 사항이에요: 없어도 Beat Lab은 전부 작동해요.</p>
<ol><li><b>{{Settings}} → {{Connect to an AI app}}</b>를 열어요. 이 PC에 Claude와 LM Studio가 있으면 보여요. <b>{{Connect}}</b>를 누르면 뭐가 바뀌는지 먼저 알려주고, <b>{{Disconnect}}</b>를 누르면 되돌려요.</li>
<li>그 AI 앱을 완전히 닫고(시계 옆 아이콘에서도) 다시 열어요.</li>
<li>이렇게 부탁해요: <i>"Beat Lab에서 어두운 트랩 비트 만들고, 팀이 어떻게 생각하는지 알려줘."</i></li></ol>
<ul><li>비트와 리믹스를 만들고, 보고서를 읽고, 파트 하나나 여러 개 또는 음표 하나하나를 바꾸고(항상 새 비트로 저장돼요), 내 소리를 쓰고, 내보낼 수 있어요. 아무것도 삭제할 수 없어요.</li>
<li>비서의 요청은 내 요청과 같은 대기열에서 기다리고, 시키지 않는 한 내 작업을 멈추지 않아요.</li>
<li>Beat Lab은 이 PC에만 있어요. 비서가 읽는 것(파일 이름, 보고서)은 그 채팅의 다른 내용처럼 지금 쓰는 AI 앱으로 가요.</li>
<li>ChatGPT 웹사이트는 목록에 없어요: 웹사이트는 PC의 프로그램에 직접 닿을 수 없어요.</li>
<li><b>MCP</b>를 지원하는 다른 앱(Bionic, Cursor…)이 있나요? Beat Lab의 <b>studio</b> 폴더에 있는 <b>connect_agents.bat</b>이 거기에 뭘 넣을지 보여줘요.</li></ul>`],

["help", "문제가 생겼을 때", `
<ul>
<li><b>"준비 중"</b>: 엔진을 불러오는 중이에요(처음 시작할 땐 신스 소리를 만드느라 1~2분 걸려요). 만들려는 건 알아서 시작돼요.</li>
<li><b>오래 걸려요</b>: 막대에 단계가 하나씩 보여요. 정지를 누르면 다음 단계에서 멈추고 덜 만든 비트는 지워져요.</li>
<li><b>링크가 안 먹혀요</b>: YouTube의 공유 버튼으로 복사해요. 비공개나 연령 제한 영상은 다운로드할 수 없어요.</li>
<li><b>마우스를 올려도 소리가 안 나요</b>: 악기 옆에 있는 작은 미리듣기 볼륨을 올려요.</li>
<li><b>Discord 친구들에게 소리가 안 들려요</b>: Beat Lab 창만 공유하면 Discord가 그 소리를 보내지 않아요. Windows가 별도의 프로그램에서 재생하기 때문이에요. 대신 소리를 켜고 <b>전체 화면</b>을 공유하세요.</li>
<li><b>뭔가 고장 났어요</b>: 상태 → 상태 점검 실행. 그래도 안 되면 Setup → Repair를 열어요: 모든 단계를 다시 확인하고 빠진 것만 다운로드해요.</li>
</ul>`],
],
de: [
["start", "Hier geht's los", `
<p>MooNxShaDoOW's Beat Lab schreibt Beats und spielt sie auf Instrumenten, direkt auf deinem PC - der Ton wird gespielt, nicht generiert. Ist es einmal installiert, brauchen neue Beats kein Internet;
Song-Links, Remixe und die Suche nach einem Song schon. Mit drei Klicks hast du einen Beat:</p>
<ol><li><b>Erstellen</b> - wähl aus, was du machen willst (einen neuen Beat, einen Remix…), dann das Genre und was du sonst noch magst.</li>
<li><b>Los geht's</b> - oder <b>Überrasch mich</b>, wenn du nicht weißt, was du nehmen sollst: Dann kommt ein Genre dran, das deine letzten Beats nicht hatten. Der Beat wird geschrieben, gespielt, gemischt und geprüft (ein paar Minuten, ohne NVIDIA-Grafikkarte länger). Gerade beschäftigt? Dann wartet er in der Warteschlange.</li>
<li><b>Anhören und bewerten</b> - gib ihm unter Bibliothek oder Bewertungen 1-10. Deine Bewertungen bringen dem Team deinen Geschmack bei.</li></ol>
<p class="g-tip">Du musst nichts tippen: Das Einzige, was du je einfügst, ist ein Song-Link (dafür gibt's den Button Einfügen). YouTube klappt am besten;
wenn YouTube mal ein paar Stunden lang Downloads blockiert, nimm stattdessen den Link zum selben Song von Spotify, Apple Music, Deezer oder SoundCloud.
Ein Beat, der einem Song folgen soll, wird nie durch einen beliebigen Genre-Beat ersetzt - wenn sich der Song nicht laden lässt, wird nichts gemacht und du erfährst, warum.</p>`],

["make", "Was es machen kann", `
<table class="g-t">
<tr><td><b>{{New beat}}</b></td><td>Bis zu 3 Genres auf einmal (je ein Beat) oder bis zu 3 Beats in einem Genre. Dazu eine Stimmung, bis zu 3 Instrumente, Tempo und Tonart, die Länge (2:00 bis 10:00) und die Zahl der Hooks (über 5:00 spielt ein Beat ohne Hooks), „{{Hook early}}“, „{{Best quality}}“. 12 Genres: drill, trap, phonk, rage, plugg, g-funk, boom bap, lo-fi, hip hop, r&b, pop, house. Eine Zeile unter dem Genre sagt, wie es klingt. Wählst du genau ein Genre, erscheinen darunter seine Stile: Jersey club, Detroit, Milwaukee, crunk (trap) - UK, New York, Chicago, Jersey, jerk drill (drill) - drift, Brazilian, Memphis (phonk) - pluggnB, dark plugg, jerk (plugg) - 90s g-funk (g-funk) - jazz rap (boom bap) - jazzhop (lo-fi) - modern West Coast, New Orleans bounce (hip hop) - neo soul, trap soul, new jack swing (r&b) - synth-pop, dance pop (pop) - deep, tech, afro house (house). In der Bibliothek stehen House-Beats unter pop.</td></tr>
<tr><td><b>{{Beat like a song}}</b></td><td>Füg einen Song-Link ein (YouTube, Spotify, Apple Music, Deezer oder SoundCloud) oder klick auf <b>{{Use a song file}}</b> und wähl einen Song auf diesem PC: Du bekommst einen NEUEN Beat mit Tempo, Tonart und Feeling des Songs. Mit <b>{{Follow it closely}}</b> spielt er auch die Akkorde des Songs und folgt seinem Aufbau (wo Strophen und Hooks liegen). Die Melodie wird nie kopiert. Deine Mixer-Einstellungen bleiben außen vor - der Song entscheidet. Lässt sich der Link nicht nutzen, wird nichts gemacht und die App fragt anders nach dem Song.</td></tr>
<tr><td><b>{{Remix a song}}</b> <em class="b-exp">{{Experimental}}</em></td><td>Der Gesang bleibt; das Studio spielt dazu ein neues Genre, mit Tempo, Akkorden und Aufbau des Songs. Bis zu 3 Genres auf einmal.</td></tr>
<tr><td><b>{{Swap instruments}}</b> <em class="b-exp">{{Experimental}}</em></td><td>Drums und Gesang des Songs bleiben; die Instrumente, die du wählst, spielen seine Akkorde und seine Melodie neu.</td></tr>
<tr><td><b>{{Change my last beat}}</b></td><td>{{Another take}}, {{Make it better}} oder dunkler / heller / mehr Bass / weniger Bass / größere Hooks / leerere Strophen / knackigere Drums / breiter / lauter / leiser - auch mehreres zusammen, und für jedes <b>wie viel</b> ({{A little}}, {{Normal}}, {{A lot}}). Bei mehr als einem Beat suchst du aus, welcher; der Zauberstab an jedem Beat in der Bibliothek → <b>{{More control}}</b> öffnet dasselbe Feld für diesen Beat. <b>{{Open in the Mixer}}</b> ist nur einen Klick entfernt, für Lautstärken, Instrumente oder eine neue Melodie. Das Original bleibt immer erhalten. <b>{{Part by part}}</b> ändert mehreres auf einmal: Drums behalten, neue Melodie holen, dem Bass einen anderen Sound geben (zum Anhören mit der Maus drüberfahren) und eine schnelle Änderung dazu - alles in einer neuen Version, und was du behältst, wird genau wie vorher gespielt. Die Änderung bleibt beim Beat: Öffne ihn im Mixer oder exportier ihn, und er ist immer noch dunkler und jede Hook so groß, wie du sie gemacht hast.</td></tr>
<tr><td><b>{{Check a song}}</b></td><td>Das Team bewertet deinen letzten Beat oder untersucht einen YouTube-Song (Genre, Tempo, Tonart, Aufbau).</td></tr>
</table>`],

["words", "Was die Wörter bedeuten", `
<table class="g-t">
<tr><td><b>{{Hook}}</b></td><td>Der Teil, den sich alle merken und mitsingen (der Refrain). In den meisten Beats kommt er 2- oder 3-mal.</td></tr>
<tr><td><b>{{Verse}}</b></td><td>Der längere Teil zwischen den Hooks, mit Platz zum Rappen oder Singen.</td></tr>
<tr><td><b>808</b></td><td>Der tiefe, lange Bass aus Trap und Drill, benannt nach einem alten Drumcomputer. Man spürt ihn mehr, als man ihn hört - kleine Handylautsprecher geben ihn kaum wieder.</td></tr>
<tr><td><b>BPM</b></td><td>Schläge pro Minute: wie schnell der Beat ist. 75 ist langsam, 140 ist schnell.</td></tr>
<tr><td><b>{{Key}}</b></td><td>Grundton und Stimmung der Melodie, zum Beispiel Am. Das kleine m heißt Moll und klingt oft dunkler; ohne m ist es Dur. Sänger finden damit einen Beat, der zu ihrer Stimme passt.</td></tr>
<tr><td><b>Stems</b></td><td>Der Beat in einzelnen Dateien - Drums, Bass, Melodie -, damit du oder ein Toningenieur sie selbst mischen kann.</td></tr>
<tr><td><b>Master</b></td><td>Die fertige Datei: Der letzte Schritt gleicht den Klang aus und bringt ihn auf die Lautheit, mit der Spotify und YouTube abspielen.</td></tr>
</table>`],

["how", "Wie ein Beat entsteht", `
<ol><li><b>Der Plan.</b> Die DNA des Genres (Tempobereich, Drum-Muster, 808-Stil, Akkorde, Instrumente) plus deine Mixer-Einstellungen und was du gewählt hast. Deine letzten Beats sind gemerkt, deshalb nimmt der nächste einen anderen Aufbau, ein anderes Kit und andere Akkordfolgen.</li>
<li><b>Der Komponist schreibt</b> Akkorde (aus der Sammlung des Genres, anders als in deinen letzten Beats), eine Melodie genau für diese Akkorde, eine Gegenmelodie, Bass / 808 und Drums - alle 4 Takte ändert sich etwas.</li>
<li><b>Echte Instrumente spielen ihn</b>: freie CC0-Sample-Bibliotheken (Versilian, Karoryfer) und die eigenen Synths des Studios. Der <b>Session Player</b> im Team spielt jeden Part so, wie Musiker dieses Instrument in diesem Genre spielen: Streicher und Bläser legato (Bläser atmen), Gitarrenakkorde angeschlagen und Läufe mit Hammer-ons, Tasten gerollt und sanft berührt, die G-Funk-Pfeife gleitend; Drill, Trap und Pop genau auf dem Raster, Boom Bap, Lo-Fi, R&B und G-Funk entspannt dahinter; dazu die Klangfarbe des Genres auf jedem Instrument. Das Klavier wechselt das Pedal mit den Harmonien (samt echtem Geräusch beim Loslassen der Tasten), Streicher, Bläser und Stimmen liegen ein paar Cent daneben wie bei echten Spielern, ein leiser Ton ist auch bei Sounds mit nur einer Ebene dunkler als ein harter, und aufgenommene Sounds gehen vor nachgebauten. <b>{{Human feel}}</b> im Mixer ({{Sound & feel}}) macht das Spiel straffer oder lockerer. Im Bericht steht beim Session Player, wie der Beat gespielt wurde. (Das Wissen stammt aus Anleitungen von Produzenten und Musikern - die Quellen stehen in <code>session_player.py</code>.) Der <b>{{Producer}}</b> arbeitet mit: Jeder Melodie-Part wird danach eingestellt, wie laut er wirklich wirkt, ein Low Cut lässt 808 und Bass den Tiefbass, und die anderen Parts machen Platz, wo die Hauptmelodie singt. Die <b>Stimmung</b>, die du wählst, ändert die Musik selbst: Tonart, Akkorde, Tempo, Melodie und Instrumente, immer im Rahmen des Genres. Die nachgebauten Instrumente des Studios (Rhodes, Wurlitzer, Orgel, Spieluhr, Celesta, Toy Piano, Chor, Akkordeon, Mundharmonika, Steelpan, Handpan) entstehen so, wie die echten ihren Klang erzeugen - ein Rhodes knurrt nur, wenn man fest anschlägt. Das Team schreibt 16 Entwürfe auf Papier und spielt nur den, auf den es sich einigt ({{Best quality}} spielt drei und behält den, der am besten klingt). Bei mehreren Genres wird der nächste Beat schon gespielt, während dieser gemastert wird; vor jedem Beat prüft das Studio, wie beschäftigt dein PC und wie heiß die Grafikkarte ist, und macht langsamer, wenn es nötig ist ({{Settings}} - {{Performance}} - {{~Light (older or busy PC)}} macht nie zwei Dinge zugleich).</li>
<li><b>Eigene Drums</b>: Hi-Hats, Shaker, offene Hi-Hat, Rim, Kick, Snare und Clap entstehen nur für diesen einen Beat - aus echten Schlägen oder ganz neu -, und das Studio behält die, die deinen letzten 40 Beats am wenigsten ähneln. Die Hi-Hats setzen jedes Mal an einer anderen Stelle ein. (Im Bericht steht, was den Takt hält.)</li>
<li><b>Mix und Master</b>: Jedes Instrument wird einzeln ausbalanciert und mit EQ bearbeitet (nie der ganze Mix), mit echten Platten des Genres als Ziel - jeder Beat nach der Balance eines echten Songs, damit sich Beats so unterscheiden wie Platten. Dann wird er auf den Pegel gemastert, mit dem Spotify und YouTube abspielen (-14 LUFS, Spitzen unter -2 dB).</li>
<li><b>Das Team hört zu</b> und schreibt den Bericht, den du siehst (weiter unten).</li></ol>
<p><b>Der Aufbau:</b> rund 3:30 oder nahe an der Länge, die du im Mixer einstellst (bis 10:00; über 5:00 ohne Hooks), immer mit natürlichen Abschnitten, Intro, Strophen und <b>2 oder 3 Hooks</b> (je die Hälfte der Beats). Hook 1 kommt zwischen 0:30 und 1:00. Ein Beat mit 2 Hooks lässt eine lange, offene Strophe 3 zum Singen oder Rappen, und seine Ebenen wechseln ständig, damit er nie stillsteht. Ein Sound gehört nur den Hooks, Strophen füllen sich nach und nach, jede Hook wird anders vorbereitet, und der letzte Akkord klingt aus. Der Dateiname verrät dir, wo du einsetzt: <code>Trap_140BPM_Am_Hook1@45s_Hook2@115s.mp3</code>.</p>`],

["remix", "Remixe (experimentell)", `
<p class="g-tip">Ganz ehrlich: Remixe sind experimentell. Gesang, der aus einem fertigen Song herausgelöst wird, ist nie so sauber wie ein Studio-Acapella, und die neuen Akkorde sitzen nicht immer perfekt unter der Stimme - das Ergebnis ist also von Song zu Song anders. Neue Beats sind die Hauptsache im Beat Lab. Willst du Remixe verbessern: Der Code ist offen (MIT) - siehe README.</p>
<ul><li>Der Song wird in Gesang, Drums, Bass und Musik getrennt; der Gesang wird gesäubert, damit keine alte Musik durchkommt.</li>
<li>Der neue Beat baut auf den Schlägen des Songs auf: Das Tempo wird auf 0,005 BPM genau gemessen und das Raster rastet auf Kick und Snare ein, so bleibt der Rap im Takt.</li>
<li>Ist das Tempo weit weg vom Genre (ein Song mit 91 BPM als Trap), wird der Song wenn möglich sanft schneller oder langsamer gemacht (gleiche Tonhöhe), und der Produzent sagt dir, welche Genres besser passen.</li>
<li>Der Refrain des Songs wird gefunden (am Text oder daran, wo er sich wiederholt) und wie eine Hook behandelt.</li></ul>
<p class="g-tip">Am besten klappt's mit Songs, die einen klaren Beat haben, und einem Genre nah am Tempo des Songs. Du willst den Original-Groove? Nimm {{Swap instruments}}.</p>
<p>Gesang und Song gehören weiter ihren Eigentümern: Frag sie, bevor du einen Remix oder Tausch veröffentlichst oder verkaufst.</p>`],

["reviews", "Wie die Bewertungen berechnet werden", `
<p>Jeder Beat bekommt ein <b>Urteil</b>, ein <b>Team</b> aus sieben und eine Note: <b>{{Beat Lab's own opinion}}</b>. Das ist die Meinung eines Programms, immer zusammen mit dem schwächsten Punkt des Beats; deine eigene Note steht getrennt davon, und deine Ohren entscheiden. Lies sie zuerst - sie lag am nächsten an den Noten des Entwicklers (r = 0,82).</p>
<h4>1. Das Urteil des Kritikers ({{GOOD}} / {{WEAK}} / {{BAD}})</h4>
<p>Er misst den Beat - Lautheit, Spitzen, Knackser, Phase, Stereobreite, Tiefen und Höhen im Vergleich zu echten Platten des Genres, wie stark die Hooks abheben, wie stabil der Groove ist - und hört mit einem KI-Hörmodell zu: Klingt er nach dem Genre, das du wolltest (verglichen mit Referenzsongs des Genres und deinen eigenen Beispielen)? Jedes Problem hat ein Gewicht:</p>
<table class="g-t"><tr><td>2</td><td>falsches Genre („NOT TRAP YET“), matschige oder dünne Tiefen</td></tr>
<tr><td>1</td><td>Knackser oder Aussetzer, scharf klickende Hi-Hats, Phase, Lautheit, Hooks, die nicht abheben, Ähnlichkeit mit Beats, die du abgelehnt hast</td></tr>
<tr><td>½</td><td>kleine Hinweise: schmal, weich oder dumpf, Mix weicht von den Referenzen ab</td></tr></table>
<p><b>{{GOOD}}</b> = unter 1 · <b>{{WEAK}}</b> = 1 bis 2,5 · <b>{{BAD}}</b> = 3 oder mehr, oder ein Genre-Problem plus irgendetwas anderes. Note des Kritikers /10 = 10 - 1,5 × Gewicht, innerhalb seines Urteils ({{GOOD}} 8-10, {{WEAK}} 5-7, {{BAD}} 1-5).</p>
<p class="g-tip">Das Hörmodell nennt gesampelte Instrumente „nicht sauber“, egal wie sie klingen, und sein „Groove“ hört kein Timing (wir haben die Band absichtlich neben dem Takt spielen lassen und die Zahl ging hoch) - bei neuen Beats siehst du deshalb seine Zahlen für Klarheit, Drum-Punch und Groove, gezählt werden sie nie. Timing und falsche Töne werden an den Noten selbst geprüft, bevor der Beat gespielt wird. Bei Remixen zählen die Zahlen weiter (dort kann es echtes KI-Verschmieren geben).</p>
<h4>2. Das Team (sieben Juroren, je 1-10)</h4>
<p>{{Producer}} (Arrangement, Genre-DNA) · {{Listener}} (knallt es, bewegt es) · {{Singer}} (Platz für eine Stimme) · {{Rapper}} (Pocket, Flow-Tempo, Takte vor der Hook) · DJ (Intro, Outro, Drops, Tempobereich) · {{Engineer}} (der Master) · A&R (würde es da draußen funktionieren). Das <b>{{Team verdict}}</b> ist ihr Durchschnitt, gewichtet danach, wie sehr jeder so hört wie du.</p>
<h4>3. {{Beat Lab's own opinion}} - die eine Note</h4>
<p>½ × Note des Kritikers + ½ × Durchschnitt des Teams, dann: scharf klickende Hi-Hats -1,5, tickende Hi-Hats -0,5 und -0,5 für jeden Fund der Spezialisten (ein typisches Instrument fehlt in den meisten Abschnitten, ein Abschnitt driftet von der Referenz weg…). Beim Urteil {{BAD}} ist bei 5 Schluss. Gerundet auf ½. Es nennt immer EINEN schwächsten Punkt (oder sagt, dass es keinen wichtigen gibt).</p>
<h4>4. Deine Entscheidungen und deine Ohren</h4>
<ul><li><b>Deine Mixer-Einstellungen zählen nie gegen einen Beat.</b> Schmale Breite, dunkler Klang, keine Hooks, kein Intro, eigenes Tempo oder eigene Länge, lautere Hi-Hats, andere Instrumente… stehen dort als deine Wahl im Mixer und werden nicht gewertet.</li>
<li><b>Sounds von außerhalb des Genres sind auch deine Wahl.</b> Das Studio nimmt sie nie von selbst, deshalb kosten sie keine Punkte. Die Bewertung sagt stattdessen, wohin sie den Beat ziehen - z. B. dass deine Oud den Beat von Trap weg in Richtung Pop bewegt.</li>
<li><b>Deine Bewertungen entscheiden, wer zählt.</b> Jede 1-10 von dir gewichtet das Team neu: Nach rund 30 Bewertungen zählen Juroren, die anders hören als du, viel weniger ({{Insights}} zeigt, wie einig jeder mit dir ist).</li></ul>`],

["mixer", "Der Mixer", `
<h4>Genre-Einstellungen - dein Geschmack, für jeden neuen Beat</h4>
<ul><li><b>{{All genres}}</b>, ein Genre oder einer seiner Stile (zweite Reihe). Das Engere gewinnt: Stil vor Genre vor „{{All genres}}“. House hat eine eigene Seite; die Pop-Einstellungen gelten dort nicht. Ein Punkt markiert, was du geändert hast.</li>
<li><b>{{Instruments}}</b>: Klick wechselt {{Normal}} → {{More}} → {{Always}} → {{Never}} → {{Less}}; + {{Add}} öffnet die Auswahl (Familien, Feeling, Suche) und holt jeden Sound dazu; × nimmt ihn raus. Fahr über ein Instrument, um es zu hören (die kleine Lautstärke daneben steht am Anfang auf 55 %).</li>
<li><b>{{Volumes}}</b>: jeden Part lauter, leiser oder stumm.</li>
<li><b>{{Beat rules}}</b>: Hooks (0-4), Strophenlänge, Beat-Länge (ungefähr - der Beat landet in der Nähe; über 5:00 spielt er ohne Hooks), Tempobereich, Tonart, Intro / Outro / Bridge. Jedes „{{Default}}“ zeigt seinen Wert.</li>
<li><b>{{Sound & feel}}</b>: Tonleiter, Akkorde, Dichte der Melodie, Swing, Drum-Momente, Punch, Hi-Hat-Rolls, Beat-Aussetzer, Pause vor der Hook, 808-Slides und -Drive, Klang, Raum, Breite, Vinyl, DJ-Effekte. Fahr über das ?, um zu lesen, was jedes macht.</li>
<li><b>{{Producer character}}</b> (in {{Sound & feel}}): {{Minimal}}, {{Hard}}, {{Melodic}} oder {{Old-school}}. Er lenkt die Entscheidungen des Studios in eine Richtung, soweit das Genre es zulässt. {{Off}} = das Genre, wie es ist. Ein ausgegrauter passt nicht zu diesem Genre; die Zeile unter den Buttons sagt, warum. Was du selbst einstellst, gewinnt immer.</li>
<li><b>{{Drum variety}}</b> (in {{Sound & feel}}): Jeder Beat bekommt eigene Drums, und kein Schlag gleicht dem anderen. {{Same}} = das Kit genau so, wie es ist; {{Wide}} = mehr Unterschied. Im Bericht jedes Beats steht sein Drum-Charakter.</li>
<li><b>{{Room for a voice}}</b>: wie viel von jeder Phrase die Melodie zum Singen oder Rappen frei lässt. {{Off}} = ein Instrumental. <b>{{Timekeeper}}</b>: was den Takt hält - Hi-Hat, Shaker, Besen, Tamburin oder Fingerschnipsen. {{Default}} = jeder Beat sucht sich selbst eins aus.</li>
<li><b>{{Extras}}</b> (in {{Sound & feel}}): Vocal Chops, DJ-Scratches, Cowbell-Ticks und Groove-Percussion - {{Off}}, {{Less}}, {{Normal}} oder {{More}}, pro Genre. Vocal Chops sind aus, bis du sie einschaltest. ▶ spielt ein Beispiel. Unter <b>{{Edit a beat}}</b> kannst du Chops, Scratches und Cowbell in einem fertigen Beat leiser oder lauter machen oder rausnehmen.</li>
<li><b>{{~Restore our defaults (all genres)}}</b> holt den Geschmack des Studios zurück (fest eingebaut, er geht nie verloren).</li></ul>
<h4>Gespeicherte Einstellungen - behalten und teilen</h4>
<p><b>{{Save as…}}</b> speichert deine Einstellungen unter einem Namen in <code>My Beats › Mixer Settings</code>. <b>{{Load settings}}</b> wechselt zu jeder davon (oder zu {{Studio defaults}}); <b>{{Undo load}}</b> bringt zurück, was du vorher hattest. <b>{{Share}}</b> öffnet den Ordner - schick die Datei jemandem, der dann <b>{{Import}}</b> nutzt. Importierte Dateien werden geprüft; eine kaputte kann nichts beschädigen.</p>
<h4>{{Edit a beat}}</h4>
<p>Wähl einen Beat, der mit dem Mixer gemacht wurde: Lautstärken ändern, Parts stummschalten, ein Instrument, das Drumkit oder die 808 tauschen, oder {{New melody}} für einen Part klicken. <b>{{Notes}}</b> zeigt die Noten eines Parts: Klick fügt eine hinzu, Ziehen verschiebt sie oder ändert ihre Länge, und mit {{Listen}} hörst du es. Eine Änderung in einer Hook gilt für alle Hooks. Gespeichert wird ein neuer Beat (<code>…_mix.mp3</code>) - das Original bleibt.</p>
<h4>{{My sounds}}</h4>
<p>Der Sound-Editor, deine importierten Instrumente und wo jedes davon spielt - siehe <b>Sounds & Instrumente</b>.</p>`],

["sounds", "Sounds & Instrumente", `
<h4>Mehr als 80 Instrumente, alle frei nutzbar</h4>
<p>Jeder Sound ist entweder vom Studio selbst per Code gemacht (von niemandem aufgenommen) oder eine freie CC0- / gemeinfreie Aufnahme (VCSL, VSCO 2 CE, Karoryfer - siehe CREDITS). Diese Lizenzen erlauben dir, die Sounds in allem zu verwenden, was du machst, auch für Geld.</p>
<p>YouTube kann einen Beat trotzdem mal aus Versehen melden (<b>Content ID</b>), weil andere Produzenten dieselben freien Aufnahmen nutzen. Auf so einen Anspruch kannst du antworten: Die Sounds sind CC0.</p>
<h4>Aussuchen und anhören ({{Create}} + {{Mixer}})</h4>
<ul><li><b>Familien</b>: {{Keys}}, {{Bells & mallets}}, {{Strings}}, {{Guitars & plucks}}, {{Brass & winds}}, {{Synths}}, {{Choir}}, {{World}} und {{Yours}}. <b>{{For {0}|trap}}</b> (dein Genre) zeigt zuerst die eigenen Sounds dieses Genres.</li>
<li><b>Feeling</b>: {{Dark}}, {{Bright}}, {{Warm}}, {{Soft}}, {{Hard}}, {{Airy}} - ein Klick filtert die Liste. Die Suche findet jeden Namen.</li>
<li><b>Drüberfahren zum Hören</b>: In einem Genre spielt der Sound eine kurze Phrase im Tempo und in der Tonleiter dieses Genres.</li>
<li>Ein <b>gestrichelter</b> Sound kommt von außerhalb des Genres: immer noch einen Klick entfernt, nur als deine Wahl markiert. Das Studio nimmt solche nie von selbst, so behält jedes Genre seinen eigenen Charakter.</li>
<li>Ein paar Sounds wählt das Studio in keinem Genre selbst - die metallisch klingenden Glocken (Glocke, Röhrenglocken, Handglocken), das Cembalo und Tremolo-Streicher -, und statt der nachgebauten Nylongitarre nimmt es die aufgenommene Akustikgitarre. Nenn sie oder dreh sie im Mixer auf, dann spielen sie.</li></ul>
<h4>{{My sounds}} ({{Mixer}})</h4>
<ul><li><b>{{Sound editor}}</b>: Fang mit irgendeinem Sound an, beweg {{Tone}}, {{Attack}}, {{Length}}, {{Octave}}, {{Width}}, {{Drive}}, {{Room}}, {{Vibrato}} und {{Level}}, klick auf {{Listen}}, dann auf <b>{{Save as new sound}}</b>. Gespeichert wird nur das Rezept - klein, und es reist in geteilten Einstellungen mit.</li>
<li><b>{{Import your own instrument or drum}}</b>: eine Aufnahme eines Tons (wird über die Tastatur gespielt) oder ein Ordner mit Tönen (am besten eine Datei pro Ton, benannt wie <code>C4.wav</code>). Jede Datei wird geprüft - Ton, Stille, Übersteuerung, Rauschen, ein Klick am Anfang, Drums oder Geräusch -, und du bekommst einen kurzen Bericht. Deine Dateien bleiben auf diesem PC in <code>samples\\_mine</code>; sie werden nie hochgeladen.</li>
<li><b>Eigene Drum-Dateien</b>: Wähl die Datei, schau, welche Drum leuchtet (Kick, Snare, Clap, Hi-Hat, offene Hi-Hat oder Rim), und klick auf {{Import}}. Eine Datei = ein Schlag; bis zu 8 Dateien derselben Drum wechseln sich ab. Die Stille vor dem Schlag wird weggeschnitten und er bekommt den Pegel der Studio-Drums. Ein Loop oder ein Song wird abgelehnt. Danach geht alles wie bei deinen anderen Drums: Regler, <b>{{Use it}}</b> und {{Edit a beat}}.</li>
<li><b>Deine Wahl, deine Verantwortung</b>: Importier nur Sounds, die du verwenden darfst. Das Beat Lab prüft nicht, woher ein Sound kommt, und übernimmt dafür keine Verantwortung.</li>
<li><b>{{Drums}}</b>: Im Sound-Editor beim Aussuchen → <b>{{Drums}}</b> → Kick, Snare, Clap, Hi-Hat, offene Hi-Hat, Rim oder 808, dann ein Kit. Drums haben eigene Regler - {{Pitch}}, {{Pitch drop}}, {{Tone}}, {{Body}}, {{Presence}}, {{Snap}}, {{Attack}}, {{Length}}, {{Drive}}, {{Room}}, {{Low cut}}, {{High cut}}, {{Hit variation}}, {{Level}} -, und <b>{{Layer with}}</b> mischt dieselbe Drum aus einem zweiten Kit dazu ({{Layer mix}} bestimmt, wie viel). {{Listen}} spielt sie in einem kleinen Groove mit dem Rest des Kits. Deine Drum spielt statt der des Kits, genau so, wie du sie gemacht hast.</li>
<li><b>{{Play it in}} … {{Use it}}</b>: Wähl unter jedem Sound das Genre (oder alle), den Part und wie oft - <b>{{Always}}</b> (Standard bei deinen eigenen Sounds), {{More}}, {{Normal}} oder {{Less}} - und klick auf <b>{{Use it}}</b>. Bis dahin steht dort, dass der Sound noch nirgends verwendet wird. Wo er spielt, steht direkt darunter; × nimmt ihn wieder raus.</li>
<li><b>{{Hear it in a beat}}</b>: öffnet deinen neuesten Beat unter {{Edit a beat}}, der Sound ist schon drin - klick auf {{Make the new version}}, um ihn zu hören. Unter {{Edit a beat}} kannst du auch jede deiner Drums für einen einzelnen Beat ein- oder auswechseln.</li>
<li>Deine Sounds sind auch unter <b>{{Create}}</b> ({{Choose instruments}} → {{Yours}}), und du kannst sie beim Namen nennen: "a pop beat with meaow". Jeder Name ist einmalig - ist er vergeben (oder heißt ein Studio-Instrument so), bekommt er eine Nummer.</li>
<li>Das Produzenten-Feedback zählt deine Sounds als deine Wahl - es zieht dafür nie Punkte ab und sagt dir, wenn sie den Beat vom Genre wegziehen.</li>
<li><b>Teilen</b>: Importierte Sounds werden nur mit NAMEN geteilt (wer die Datei nicht hat, bekommt den Sound des Genres und erfährt, welcher gefehlt hat); Sounds aus dem Editor reisen als Rezept und werden auf dem anderen PC neu gebaut. Vor dem Teilen kommt ein kurzer Hinweis.</li>
<li>{{Remove}} verschiebt importierte Dateien nach <code>samples\\_mine\\_to_delete</code> - gelöscht wird nichts.</li></ul>`],

["pages", "Die anderen Seiten", `
<table class="g-t">
<tr><td><b>{{Library}}</b></td><td>Alle deine Beats: abspielen, suchen ( / ) nach Name, Genre, Stil oder Album („g-funk“, „gfunk“ und „G Funk“ gehen alle), sortieren nach {{Beat Lab's own opinion}} oder deiner Note, Alben, Bericht öffnen, Beat ändern (der Zauberstab), im Ordner zeigen. <b>{{Write lyrics}}</b> (der Stift): Eine neue Version eines Beats öffnet mit dem Text, den du schon geschrieben hast, und <b>{{Copy all}}</b> nimmt alles mit. <b>{{Record your voice}}</b> (das Mikrofon): Kopfhörer auf, {{Record}} klicken und über den Beat rappen oder singen. Dann mit dem Timing-Regler passend schieben und den Song speichern. Alles landet in <code>My Beats › My Voice</code>; der Beat selbst bleibt, wie er ist.</td></tr>
<tr><td><b>{{Ratings}}</b></td><td>Bewerte Beats mit 1-10. Deine Note ist die Wahrheit - nach ihr richtet sich das Team.</td></tr>
<tr><td><b>{{Insights}}</b></td><td>Noten pro Genre, deine Bewertungen gegen das Team, und wie sehr jeder Juror so hört wie du.</td></tr>
<tr><td><b>{{Health}}</b></td><td>Die eigenen Checks des Studios (Werkzeuge, Ordner, Samples, Festplatte) und ein Selbsttest. „{{Check the folder}}“ verschiebt unbenutzte Dateien nach _to_delete - gelöscht wird nur, wenn du DELETE tippst.</td></tr>
<tr><td><b>{{Settings}}</b></td><td>Sprache (App + Word-Berichte), dein Nickname und Album (MP3-Tags), Producer-Tag, Beat-Ordner, Stems, Leistung, Benachrichtigungen, Design, Verbindung mit einer KI-App. Gibt es eine neue Version, zeigt Erstellen sie an: <b>{{Update now}}</b> sagt dir, was neu ist, und fragt erst. Deine Beats, Sounds und Einstellungen bleiben, wie sie sind.</td></tr>
</table>`],

["files", "Deine Dateien", `
<ul><li><b>My Beats</b>: MP3s mit 320 kbps, mit deinem Namen, Titel, Genre, BPM und Tonart in den Tags. Remixe heißen <code>Song_Genre_Remix.mp3</code>.</li>
<li><b>Reports</b>: Jeder Beat hat einen vollen Bericht (Text + Word, in deiner Sprache) - öffne ihn aus der Bibliothek.</li>
<li><b>{{Export for your music program}}</b>: der Export-Button an einem Beat (der Pfeil aus dem Kasten) oder <b>{{Export}}</b> im Mixer. Für FL Studio, Ableton, Logic und andere: eine WAV pro Instrument, die MIDI-Noten, der fertige Beat als WAV und der Mix vor dem Mastering, in <code>My Beats › Pro Exports</code>. Leg alles auf Takt 1 und stell das Tempo aus <code>Read me.txt</code> ein. Dein Beat bleibt, wie er ist. Im MIDI stecken die Slides als Pitch Bends (Bend-Bereich 24), die Percussion auf eigenen Noten und die Scratches auf einer eigenen Spur.</li>
<li><b>{{To sell or send}}</b> (gleiches Fenster): eine MP3 mit eigenem Titel und Cover, eine Kopie ohne Producer-Tag (MP3 und WAV) für alle, die den Beat kaufen, und eine lautere Kopie als Extra. Der normale Beat (-14 LUFS) bleibt der bessere Master: Spotify und YouTube regeln laute Songs sowieso runter.</li>
<li><b>Stems</b> ({{Settings}}, anfangs aus): MP3s mit Drums / Bass / Melodie pro Beat in <code>My Beats › stems</code>.</li>
<li><b>Mixer Settings</b>: deine gespeicherten Einstellungen, bereit zum Teilen.</li>
<li><b>Deinstallieren</b> behält deine Beats, deine eigenen Sounds und deinen Geschmack, außer du hakst sie an.</li></ul>`],

["tips", "Tipps & Tricks", `
<ul>
<li>Nach fünf klaren Bewertungen in einem Genre (8 bis 10 oder 1 bis 4) lehnen sich neue Beats dort ein wenig an das an, was dir gefallen hat. Von gleich guten Entwürfen wird der gespielt, der näher an deinem Geschmack ist. {{Settings}}, <b>{{Your ratings}}</b> schaltet das ab oder lässt es vergessen.</li>
<li>Bewerte jeden Beat - auch mal schnell mit 4 oder 8. Nach rund 30 Bewertungen kommt das Team deinem Geschmack deutlich näher.</li>
<li>Mach 3 Genres auf einmal, um schnell eine Richtung zu finden, und dann 3 Beats vom Gewinner.</li>
<li>Fahr vor dem Auswählen über die Instrumente - du musst ihre Namen nicht kennen.</li>
<li>Fast, aber nicht ganz? {{Change my last beat}} → {{Another take}} behält Genre und Einstellungen und komponiert neu. „{{Make it better}}“ ist ein neuer Take in bester Qualität (das Team spielt drei seiner Entwürfe und behält den besten, deshalb dauert es länger).</li>
<li>Für Gesang: Stell die Melodie unter {{Sound & feel}} auf {{Sparse}} und wähl unter {{Beat rules}} 2 Hooks oder längere Strophen.</li>
<li>Hi-Hats zu klickig? Mach {{Hi-hats}} unter {{Volumes}} leiser oder schalte {{Hi-hat rolls}} aus.</li>
<li>Du willst jedes Mal genau dasselbe Feeling? Speicher es im Mixer und wechsle je nach Projekt zwischen deinen gespeicherten Einstellungen.</li>
<li>Remixe klingen am besten, wenn das Genre nah am Tempo des Songs liegt - der Hinweis des Produzenten sagt dir, welche Genres passen.</li>
<li>Du schreibst auf einen Song, den du liebst? {{Beat like a song}} → {{Follow it closely}}: gleiche Akkorde, gleicher Aufbau, deine Strophen und Hooks landen also, wo du sie erwartest - mit einer ganz neuen Melodie.</li>
<li>Im Dateinamen stehen die Hook-Zeiten - fang dort mit deinem Refrain an.</li>
<li>PC beschäftigt? {{Settings}} → {{Performance}} → {{~Balanced (mid-range PC)}}: Das Studio nimmt, was übrig ist, deine anderen Apps laufen flüssig weiter.</li>
<li>Tastenkürzel: Strg K Befehle, Leertaste Abspielen (oder den Button drücken, auf dem du bist), Tab zum nächsten, ← → springen, / Suche, Strg 1-4 Seiten.</li>
</ul>`],

["agents", "Lass einen KI-Assistenten ran", `
<p>Du fragst im Chat einer KI-App auf diesem PC, und der Beat taucht in diesem Fenster auf. Das ist freiwillig: Das Beat Lab funktioniert auch ohne komplett.</p>
<ol><li>Öffne <b>{{Settings}} → {{Connect to an AI app}}</b>. Dort stehen Claude und LM Studio, wenn sie auf diesem PC sind. Klick auf <b>{{Connect}}</b>; es sagt dir vorher, was sich ändert, und <b>{{Disconnect}}</b> macht es rückgängig.</li>
<li>Schließ die KI-App ganz (auch über die Symbole neben der Uhr) und öffne sie wieder.</li>
<li>Frag sie: <i>„Mach mir im Beat Lab einen dunklen Trap-Beat und sag mir dann, was das Team davon hält.“</i></li></ol>
<ul><li>Sie kann Beats und Remixe machen, Berichte lesen, einen Part, mehrere Parts oder einzelne Noten ändern (immer als neuer Beat gespeichert), deine eigenen Sounds nutzen und exportieren. Löschen kann sie nichts.</li>
<li>Ihre Aufträge warten in derselben Warteschlange wie deine, und sie stoppt deine eigenen Aufträge nur, wenn du es ihr sagst.</li>
<li>Das Beat Lab bleibt auf diesem PC. Was der Assistent liest (Dateinamen, Berichte), geht an die KI-App, die du nutzt, wie alles andere in dem Chat.</li>
<li>Die Website von ChatGPT steht nicht in der Liste: Eine Website kommt an ein Programm auf deinem PC nicht direkt heran.</li>
<li>Eine andere App, die <b>MCP</b> kann (Bionic, Cursor…)? <b>connect_agents.bat</b> im Ordner <b>studio</b> von Beat Lab zeigt, was du dort eintragen musst.</li></ul>`],

["help", "Wenn was schiefgeht", `
<ul>
<li><b>„Wärmt auf“</b>: Die Engine lädt (beim ersten Start werden die Synth-Sounds erstellt, ein bis zwei Minuten). Alles, was du anforderst, startet von selbst.</li>
<li><b>Es dauert lange</b>: Der Balken zeigt jeden Schritt; Stopp bricht beim nächsten Schritt ab und löscht den unfertigen Beat.</li>
<li><b>Der Link wird nicht angenommen</b>: Kopier ihn über den Teilen-Button von YouTube. Private Videos oder solche mit Altersbeschränkung lassen sich nicht herunterladen.</li>
<li><b>Kein Ton beim Drüberfahren</b>: Dreh die kleine Vorhör-Lautstärke neben den Instrumenten auf.</li>
<li><b>Freunde auf Discord hören nichts</b>: teilst du nur das Fenster von Beat Lab, lässt Discord den Ton weg, weil Windows ihn in einem eigenen Programm abspielt. Teile stattdessen den <b>ganzen Bildschirm</b> mit Ton.</li>
<li><b>Irgendwas ist kaputt</b>: Zustand → Check starten. Hilft nicht? Öffne Setup → Repair: Das prüft jeden Schritt noch mal und lädt nur, was fehlt.</li>
</ul>`],
],
};

const GUIDE_SUB = "How the studio works, how every review is calculated, and how to get the best out of it.";

// the names of buttons and pages, as the person sees them
function guideText(html) {
  return html.replace(/\{\{(~?)(.+?)\}\}(?!\})/g, (m, bare, key) => {
    const [k, ...a] = key.split("|"), s = t(k, ...a);
    return esc(bare ? s.replace(/\s*[(（][^)）]*[)）]\s*$/, "") : s);
  }).replace(/(^|[\s(（])(-\d[\d.]*(?: (?:LUFS|dB))?)/g, '$1<bdi dir="ltr">$2</bdi>').replace(/<code>/g, '<code dir="ltr">');   // in Arabic and Urdu "-14 LUFS" would read "LUFS 14-"
}

function drawGuide() {
  const el = $("#guide"); if (!el) return;
  const G = (typeof LANG_NOW !== "undefined" && GUIDE[LANG_NOW] || GUIDE.en).map(([id, title, html]) => [id, title, guideText(html)]);
  const h = $("#guide-h1"); if (h) h.textContent = t("Guide");
  const sub = $("#guide-sub"); if (sub) sub.textContent = t(GUIDE_SUB);
  const num = i => String(i + 1).padStart(2, "0");
  el.innerHTML = `<nav class="g-toc">${G.map(([id, title], i) => `<button class="chip ${i ? "" : "on"}" data-gto="${id}"><i>${num(i)}</i>${esc(title)}</button>`).join("")}</nav>`
    + G.map(([id, title, html], i) => `<section class="glass g-sec" id="g-${id}" tabindex="-1"><h2><span class="g-num">${num(i)}</span>${esc(title)}</h2>${html}${id === "help" ? problemRow() : ""}</section>`).join("");
  wireProblem(el);
  const chips = [...el.querySelectorAll("[data-gto]")];
  const light = id => chips.forEach(c => {
    const on = c.dataset.gto === id;
    c.classList.toggle("on", on);
  });
  // a click goes to the chapter, just under the bar however many rows it has (24 Dec: lighting up a chip stopped the page halfway, and the bar covered the title)
  const main = document.querySelector("main"), bar = el.querySelector(".g-toc");
  let going = 0;
  const to = (id, quick) => {
    const s = $("#g-" + id); if (!s) return;
    going = Date.now() + 900;
    main.scrollTo({top: main.scrollTop + s.getBoundingClientRect().top - main.getBoundingClientRect().top - bar.offsetHeight - 18, behavior: quick ? "auto" : "smooth"});
    light(id);
    if (A11Y.ring()) s.focus({preventScroll: true});   // by keyboard: reading goes on in the chapter
  };
  chips.forEach(b => b.onclick = () => to(b.dataset.gto));
  window.guideTo = id => to(id, true);   // from another page: there at once
  // the section being read lights up in the bar
  if (drawGuide._obs) drawGuide._obs.disconnect();
  if ("IntersectionObserver" in window) {
    const seen = {};
    drawGuide._obs = new IntersectionObserver(es => {
      es.forEach(e => { seen[e.target.id] = e.isIntersecting ? e.intersectionRatio : 0; });
      const best = G.map(([id]) => "g-" + id).find(id => seen[id] > 0);
      if (best && Date.now() > going) light(best.slice(2));
    }, {root: main, rootMargin: `-${bar.offsetHeight + 30}px 0px -50% 0px`, threshold: [0, 0.01]});
    el.querySelectorAll(".g-sec").forEach(s => drawGuide._obs.observe(s));
  }
}
window.drawGuide = drawGuide;
