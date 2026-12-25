// MooNxShaDoOW's Beat Lab - THE GUIDE (19 Dec: replaces the developer "Rules" page). How the studio works, how every
// review is calculated, how to get the best out of it, tips and tricks. English and Saudi Arabic; other languages
// read the English. The text is plain data: drawGuide() turns it into the page with a contents bar.
"use strict";
const GUIDE = {
en: [
["start", "Start here", `
<p>MooNxShaDoOW's Beat Lab writes and plays beats on your PC - no AI audio, no internet needed once it's installed
(only for remixes of a YouTube song). Three clicks get you a beat:</p>
<ol><li><b>Create</b> - pick what you want to do (a new beat, a remix…), then the genre and anything else you like.</li>
<li><b>Make it</b> - the beat is written, played, mixed and reviewed (about a minute on a good PC). Busy? It waits in the queue.</li>
<li><b>Listen and rate it</b> - in the Library or Ratings, give it 1-10. Your ratings teach the team your taste.</li></ol>
<p class="g-tip">Nothing to type: the only thing you ever paste is a song link (there's a Paste button). YouTube works best;
if YouTube is blocking downloads for a few hours, paste the same song's Spotify, Apple Music, Deezer or SoundCloud link instead.
A beat that should follow a song is never swapped for a generic genre beat - if the song can't be fetched, nothing is made and you're told why.</p>`],

["make", "What it can make", `
<table class="g-t">
<tr><td><b>New beat</b></td><td>Up to 3 genres at once (one beat each), or up to 3 beats of one genre. Add a mood, up to 3 instruments,
a tempo and key, "Hook early", "Best quality". 11 genres: drill, trap, phonk, rage, plugg, g-funk, boom bap, lo-fi, hip hop, r&b, pop. Pick one genre and its styles appear under it: Jersey club, Detroit, Milwaukee, crunk (trap) - UK, New York, Chicago, Jersey, jerk drill (drill) - drift, Brazilian, Memphis (phonk) - pluggnB, dark plugg, jerk (plugg) - jazz rap (boom bap) - jazzhop (lo-fi) - modern West Coast, New Orleans bounce (hip hop) - neo soul, trap soul, new jack swing (r&b) - synth-pop, dance pop, house, deep house, tech house, afro house (pop).</td></tr>
<tr><td><b>Beat like a song</b></td><td>Paste a song link (YouTube, Spotify, Apple Music, Deezer or SoundCloud): a NEW beat with the song's tempo, key and feel. Turn on <b>Follow it closely</b> and it also plays the song's chords and follows its layout (where the verses and hooks fall). Its melody is never copied. Your Mixer settings are left out - the song decides. If the link can't be used, nothing is made and the app asks for the song another way.</td></tr>
<tr><td><b>Remix a song</b> <em class="b-exp">Experimental</em></td><td>The singer's vocal stays; the studio plays a new genre on the song's own tempo, chords and structure.
Up to 3 genres in one go.</td></tr>
<tr><td><b>Swap instruments</b> <em class="b-exp">Experimental</em></td><td>The song's drums and vocal stay; the instruments you pick replay its chords and melody.</td></tr>
<tr><td><b>Change my last beat</b></td><td>Another take, Make it better, or darker / brighter / more bass / less bass / bigger hooks /
emptier verses / punchier drums / wider / louder / quieter - pick several, and for each one <b>how much</b> (A little, Normal, A lot).
With more than one beat you choose which; the wand on any library beat → <b>More control</b> opens the same panel for that beat.
<b>Open in the Mixer</b> is one click away for volumes, instruments or a new melody. The original is always kept.</td></tr>
<tr><td><b>Check a song</b></td><td>The team reviews your last beat, or researches a YouTube song (genre, tempo, key, structure).</td></tr>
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
and the other parts step aside where the lead sings. The <b>mood</b> you pick changes the playing (touch, timing, colour).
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
<p class="g-tip">Best results: songs with a clear beat, and a genre close to the song's tempo. Want the original groove? Use Swap instruments.</p>`],

["reviews", "How reviews are calculated", `
<p>Every beat gets a <b>verdict</b>, a <b>team</b> of seven and a <b>Head of Quality</b> grade. Read the Head of Quality first - it
matched the creator's own ratings best (r = 0.82).</p>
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
<h4>3. Head of Quality - the one grade</h4>
<p>½ × the critic's score + ½ × the team's average, then: sharp clicky hats -1.5, ticky hats -0.5, and -0.5 for each specialist finding
(a signature instrument missing in most sections, a section that drifts from the reference…). A BAD verdict caps it at 5.
Rounded to ½. It names ONE biggest fix.</p>
<h4>4. Your choices and your ears</h4>
<ul><li><b>Your Mixer settings are never counted against a beat.</b> Narrow width, dark tone, no hooks, no intro, your own tempo or
song length, louder hats, other instruments… show as "your Mixer choice - not counted".</li>
<li><b>Sounds from outside the genre are your choice too.</b> The studio never picks them by itself, so they never cost points. The
review says where they take the beat instead - e.g. "your instruments (oud) move this beat away from trap: it now leans toward pop".</li>
<li><b>Your ratings decide who matters.</b> Every 1-10 you give re-weighs the team: after about 30 ratings, judges who disagree with
you count far less (Insights shows each judge's agreement).</li></ul>`],

["mixer", "The Mixer", `
<h4>Genre settings - your taste, for every new beat</h4>
<ul><li><b>All genres</b> or one genre at a time (a genre's own settings win over "All genres").</li>
<li><b>Instruments</b>: click to cycle Normal → More → Always → Never → Less; + Add opens the picker (families, feel, search) and brings in any sound; × removes it. Hover any
instrument to hear it (the small volume next to it starts at 55%).</li>
<li><b>Volumes</b>: each part louder or quieter, or muted.</li>
<li><b>Song rules</b>: hooks (0-4), verse length, song length (about - the beat lands near it; over 5:00 it plays without hooks), tempo range, key, intro / outro / bridge. Every "Default" shows its value.</li>
<li><b>Sound & feel</b>: scale, chords, melody density, swing, drum moments, punch, hi-hat rolls, beat skips, drop before the hook,
808 slides and drive, tone, space, width, vinyl, DJ touches. Hover the ? for what each does.</li>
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
(or to Studio defaults); <b>Undo load</b> brings back what you had. <b>Share</b> opens the folder - send the file to a friend and he
uses <b>Import</b>. Imported files are checked; a bad one can't break anything.</p>
<h4>Edit a beat</h4>
<p>Pick a beat made with the Mixer: change volumes, mute parts, swap an instrument, the drum kit or the 808, or press New for a new melody
on one part. It's saved as a new beat (<code>…_mix.mp3</code>) - the original stays.</p>
<h4>My sounds</h4>
<p>The Sound editor, your imported instruments, and where each of them plays - see <b>Sounds & instruments</b>.</p>`],

["sounds", "Sounds & instruments", `
<h4>More than 80 instruments, all free to use</h4>
<p>Every sound is either made in code by the studio (nothing recorded from anyone) or a free CC0 / public-domain recording
(VCSL, VSCO 2 CE, Karoryfer - see CREDITS). Beats you make with them are yours.</p>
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
<li><b>Import your own instrument</b>: one recording of a note (played across the keyboard) or a folder of notes (best: one file per note,
named like <code>C4.wav</code>). Each file is checked - its note, silence, clipping, hiss, a click at the start, drums or noise - and you
get a short report. Your files stay on this PC in <code>samples\_mine</code>; they're never uploaded.</li>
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
<li>Remove moves imported files to <code>samples\_mine\_to_delete</code> - nothing is deleted.</li></ul>`],

["pages", "The other pages", `
<table class="g-t">
<tr><td><b>Library</b></td><td>All your beats: play, search ( / ), sort by Head of Quality or your score, albums, open the report, change a beat (the wand), show it in its folder.</td></tr>
<tr><td><b>Ratings</b></td><td>Rate beats 1-10. Your score is the truth - it calibrates the team.</td></tr>
<tr><td><b>Insights</b></td><td>Grades per genre, your ratings vs the team, how well each judge hears like you.</td></tr>
<tr><td><b>Health</b></td><td>The studio's own checks (tools, folders, samples, disk) and a self test. "Check the folder" moves unused files into _to_delete - nothing is deleted unless you type DELETE.</td></tr>
<tr><td><b>Settings</b></td><td>Language (app + Word reports), your nickname and album (MP3 tags), producer tag, beats folder, stems, performance, notifications, theme.</td></tr>
</table>`],

["files", "Your files", `
<ul><li><b>My Beats</b>: 320 kbps MP3s with your name, title, genre, BPM and key in the tags. Remixes are named <code>Song_Genre_Remix.mp3</code>.</li>
<li><b>Reports</b>: every beat has a full report (text + Word, in your language) - open it from the Library.</li>
<li><b>Export for your music program</b>: the export button on a beat (the arrow out of the box), or <b>Export</b> in the Mixer. For FL Studio, Ableton,
Logic and others: one WAV per instrument, the MIDI notes, the finished beat in WAV and the mix before mastering, in <code>My Beats › Pro Exports</code>.
Put everything at bar 1 and set the tempo from <code>Read me.txt</code>. Your beat stays as it is.</li>
<li><b>Stems</b> (Settings, off by default): drums / bass / melody MP3s per beat in <code>My Beats › stems</code>.</li>
<li><b>Mixer Settings</b>: your saved settings, ready to share.</li>
<li><b>Uninstall</b> keeps your beats and taste unless you tick them.</li></ul>`],

["tips", "Tips & tricks", `
<ul>
<li>Rate every beat - even a quick 4 or 8. The team gets noticeably closer to your taste after about 30 ratings.</li>
<li>Make 3 genres at once to find a direction fast, then make 3 beats of the winner.</li>
<li>Hover instruments before picking - you don't need to know their names.</li>
<li>Close but not quite? Change my last beat → Another take keeps the genre and settings with a fresh composition.
"Make it better" is a fresh take in best quality (it auditions more kits and 808s - about twice as long).</li>
<li>For vocals, set the melody to Sparse in Sound & feel, and choose 2 hooks or longer verses in Song rules.</li>
<li>Hats too clicky for you? Lower Hi-hats in Volumes, or turn Hi-hat rolls off.</li>
<li>Want the exact same feel every time? Save it in the Mixer, then switch between your saved settings per project.</li>
<li>Remixes sound best when the genre sits near the song's tempo - the Producer's heads-up tells you which genres fit.</li>
<li>Writing over a song you love? Beat like a song → Follow it closely: same chords and the same song layout, so your
verses and hooks land where you expect - with a brand-new melody.</li>
<li>The file name holds the hook times - start your chorus there.</li>
<li>Busy PC? Settings → Performance → Balanced: the studio uses what's left, your other apps stay smooth.</li>
<li>Shortcuts: Ctrl K commands, Space play, ← → seek, / search, Ctrl 1-4 pages.</li>
</ul>`],

["agents", "Let an AI assistant use it", `
<p>Claude, LM Studio, Bionic and other apps that support <b>MCP</b> can make beats here for you: you ask in the chat, the beat shows up in this window.</p>
<ol><li>In the Beat Lab's folder, open <b>studio</b> and double-click <b>connect_agents.bat</b>. It connects Claude and LM Studio by itself, and shows
what to paste in other apps.</li>
<li>Close that AI app completely (also from the tray) and open it again.</li>
<li>Ask it: <i>"Make me a dark trap beat in Beat Lab, then tell me what the team thinks."</i></li></ol>
<ul><li>It can make beats and remixes, read reports, change a beat (always saved as a new one), export, and wait for the result. It can't delete anything.</li>
<li>Its requests wait in the same queue as yours, and it doesn't stop your own jobs unless you tell it to.</li>
<li>Beat Lab stays on this PC. What the assistant reads (file names, reports) goes to the AI app you use, like anything else in that chat.</li></ul>`],

["help", "If something goes wrong", `
<ul>
<li><b>"Warming up"</b>: the engine is loading (first start builds the synth sounds, a minute or two). Anything you make starts by itself.</li>
<li><b>It's taking long</b>: the bar shows each step; Stop quits at the next step and deletes the unfinished beat.</li>
<li><b>The link isn't accepted</b>: copy it from YouTube's Share button. Private or age-restricted videos can't be downloaded.</li>
<li><b>No sound when hovering</b>: raise the small preview volume next to the instruments.</li>
<li><b>Something's broken</b>: Health → Run health check. Still stuck? Open Setup → Repair: it re-checks every step and downloads only what's missing.</li>
</ul>`],
],

ar: [
["start", "ابدأ من هنا", `
<p>MooNxShaDoOW's Beat Lab يكتب الألحان ويعزفها على جهازك - بدون صوت ذكاء اصطناعي، وما يحتاج إنترنت بعد التثبيت
(إلا لريمكس أغنية من يوتيوب). ثلاث ضغطات وعندك لحن:</p>
<ol><li><b>سوّي</b> - اختر وش تبي تسوي (لحن جديد، ريمكس…)، بعدين النوع وأي شي ثاني تبيه.</li>
<li><b>سوّها</b> - اللحن ينكتب وينعزف وينضبط ويتقيّم (تقريباً دقيقة على جهاز زين). الاستوديو مشغول؟ ينتظر بالطابور.</li>
<li><b>اسمعه وقيّمه</b> - من المكتبة أو التقييمات، عطه من 1 إلى 10. تقييماتك تعلّم الفريق ذوقك.</li></ol>
<p class="g-tip">ما فيه كتابة: الشي الوحيد اللي تلصقه هو رابط أغنية (فيه زر لصق). يوتيوب أفضل شي؛ ولو يوتيوب قافل التحميل كم ساعة،
الصق رابط نفس الأغنية من سبوتيفاي أو Apple Music أو Deezer أو SoundCloud. واللحن اللي لازم يتبع أغنية ما ينبدل أبد بلحن عام من النوع -
لو ما قدرنا نجيب الأغنية، ما يتسوّى شي ونقولك السبب.</p>`],

["make", "وش يقدر يسوي", `
<table class="g-t">
<tr><td><b>لحن جديد</b></td><td>لين 3 أنواع مرة وحدة (لحن لكل نوع)، أو لين 3 ألحان من نوع واحد. تقدر تضيف مود، لين 3 آلات، سرعة ومقام،
"الكورس بدري"، "أعلى جودة". 11 نوع: drill، trap، phonk، rage، plugg، g-funk، boom bap، lo-fi، hip hop، r&b، pop. اختر نوع واحد وتطلع ستايلاته تحته: Jersey club, Detroit, Milwaukee, crunk (trap) - UK, New York, Chicago, Jersey, jerk drill (drill) - drift, Brazilian, Memphis (phonk) - pluggnB, dark plugg, jerk (plugg) - jazz rap (boom bap) - jazzhop (lo-fi) - modern West Coast, New Orleans bounce (hip hop) - neo soul, trap soul, new jack swing (r&b) - synth-pop, dance pop, house, deep house, tech house, afro house (pop).</td></tr>
<tr><td><b>لحن مثل أغنية</b></td><td>الصق رابط الأغنية (يوتيوب، سبوتيفاي، Apple Music، Deezer أو SoundCloud): لحن جديد بسرعة الأغنية ومقامها وإحساسها. شغّل <b>اتبعها بالضبط</b> وبيعزف كمان كوردات الأغنية ويمشي على ترتيبها (وين تجي المقاطع والكورس). الميلودي حقها ما ينسخ أبداً. إعدادات المكسر حقك ما تدخل - الأغنية هي اللي تقرر. وإذا الرابط ما اشتغل، ما يتسوى شي والبرنامج يطلب الأغنية بطريقة ثانية.</td></tr>
<tr><td><b>ريمكس أغنية</b> <em class="b-exp">تجريبي</em></td><td>صوت المغني يبقى؛ والاستوديو يعزف نوع جديد على سرعة الأغنية وكوردها وتركيبتها. لين 3 أنواع مرة وحدة.</td></tr>
<tr><td><b>تبديل الآلات</b> <em class="b-exp">تجريبي</em></td><td>درامز الأغنية وصوتها يبقون؛ والآلات اللي تختارها تعيد عزف الكورد والميلودي.</td></tr>
<tr><td><b>عدّل آخر لحن</b></td><td>نسخة ثانية، خلّه أحسن، أو أغمق / أفتح / باس أكثر / باس أقل / كورس أقوى / فيرس أفضى /
درامز أقوى / أعرض / أعلى / أوطى - اختر أكثر من وحدة، ولكل وحدة <b>كم</b> (شوي، عادي، كثير).
إذا عندك أكثر من لحن تختار أي واحد؛ والعصا على أي لحن في المكتبة ← <b>تحكم أكثر</b> تفتح نفس اللوحة لذاك اللحن.
<b>افتحه في المكسر</b> على بعد ضغطة للأصوات والآلات وميلودي جديد. الأصلي يبقى دايماً.</td></tr>
<tr><td><b>افحص</b></td><td>الفريق يقيّم آخر لحن لك، أو يبحث عن أغنية من يوتيوب (نوعها، سرعتها، مقامها، تركيبتها).</td></tr>
</table>`],

["how", "كيف ينصنع اللحن", `
<ol><li><b>الخطة.</b> الـDNA حق النوع (مدى السرعة، نمط الدرامز، أسلوب الـ808، الكورد، الآلات) مع إعدادات المكسر حقك واللي اخترته.
الاستوديو يتذكر ألحانك الأخيرة، فاللحن الجاي ياخذ شكل وكيت وتسلسل مختلف.</li>
<li><b>الملحّن يكتب</b> الكورد (من كتاب النوع نفسه، وبعيد عن آخر ألحانك)، وميلودي مكتوبة على نفس الكورد، والكاونتر ميلودي، والباس / 808، والدرامز - كل 4 بارات يتغير شي.</li>
<li><b>آلات حقيقية تعزفه</b>: مكتبات سامبل مجانية CC0 (Versilian و Karoryfer) وسنثات الاستوديو نفسه.
<b>العازف</b> في الفريق يعزف كل جزء مثل ما يعزفه الموسيقيين بهالآلة في هالنوع: الوتريات والنفخ متصلة (والنفخ يتنفس)، كوردات الجيتار
بالريشة ونغماته على الدساتين مع الهامر-أون، الكيبورد متدحرج ولمسته خفيفة، وصفّارة الـg-funk تنزلق؛ الدريل والتراب والبوب على الشبكة،
والبوم باب واللوفاي والآر أند بي والـg-funk متأخرة شوي ورا الإيقاع؛ ولكل نوع لونه على آلاته. البيانو يغيّر الدواسة مع تغيّر الهارموني (مع صوت رفع المفتاح الحقيقي)، والوتريات والنفخ والأصوات تنحرف كم سنت مثل العازفين
الحقيقيين، والنغمة الخفيفة أغمق من القوية، والأصوات المسجّلة قبل المصنوعة بالكود. <b>الإحساس البشري</b> في المكسر (الصوت والإحساس) يخليه
أضبط أو أرخى. سطره في التقرير يقول كيف عزف اللحن.
(معرفته من أدلة المنتجين والعازفين أنفسهم - مصادرها محفوظة معها في <code>session_player.py</code>.)
و<b>المنتج</b> يشتغل معه: كل جزء ميلودي ينحط حسب علوّه الحقيقي، وقطع الترددات المنخفضة يخلي القاع للـ808 والبيس،
والأجزاء الثانية توسّع مكان للميلودي الرئيسي. و<b>المود</b> اللي تختاره يغيّر طريقة عزفه (اللمسة، التوقيت، اللون).
والآلات اللي يبنيها الاستوديو بنفسه (رودس، ورليتزر، الأورغ، صندوق الموسيقى، السيليستا، بيانو الألعاب، الكورال، الأكورديون، الهارمونيكا، الستيل بان والهاند بان) مبنية على طريقة صوت الآلة الحقيقية - الرودس ما يخشن إلا إذا انضرب بقوة.
الفريق يكتب 16 مسودة على الورق ويعزف بس اللي يتفق عليها («أفضل جودة» تعزف ثلاث وتاخذ أحلى وحدة). وإذا طلبت أكثر من نوع، اللحن الجاي ينعزف وهذا للحين يتماستر؛ وقبل كل لحن الاستوديو يشيك كم جهازك مشغول وكم حرارة كرت الشاشة، ويهدّي إذا احتاج (الإعدادات - الأداء - خفيف ما يسوي شيئين مع بعض أبداً).</li>
<li><b>درامز خاصة فيه</b>: الهاي هات والشيكر والأوبن هات والرِم والكك والسنير والكلاب تنصنع لهذا اللحن بس - من ضربات حقيقية أو من الصفر -
والاستوديو يختار الأصوات الأبعد عن آخر 40 لحن سويته. والهاي هات تدخل بمكان مختلف كل مرة. (التقرير يقول إيش يضبط الوقت.)</li>
<li><b>المكس والماستر</b>: كل آلة تنضبط وتتعدل لحالها (ما يلمس المكس كامل)، على مستوى تسجيلات النوع الحقيقية،
كل لحن على توازن أغنية حقيقية وحدة عشان الألحان تختلف عن بعض، وبعدين ماستر على نفس مستوى سبوتيفاي ويوتيوب (-14 LUFS، والقمم تحت -2 dB).</li>
<li><b>الفريق يسمع</b> ويكتب التقرير اللي تشوفه (تحت).</li></ol>
<p><b>شكل اللحن:</b> حوالي 3:30، أو قريب من الطول اللي تختاره في المكسر (لين 10:00)، إنترو وفيرسات و<b>كورسين أو ثلاثة</b> (نص الألحان كذا ونصها كذا). الكورس الأول بين 0:30 و 1:00.
اللحن اللي فيه كورسين يخلّي فيرس ثالث طويل ومفتوح للمغني أو الرابر، وطبقاته تتبدل عشان ما يكون ثابت. فيه صوت خاص بالكورس بس، والفيرس يمتلي شوي شوي، وكل كورس له دخلة مختلفة، وآخر كورد يرن للنهاية.
اسم الملف يقولك وين تبدأ تغني: <code>Trap_140BPM_Am_Hook1@45s_Hook2@115s.mp3</code>.</p>`],

["remix", "الريمكس (تجريبي)", `
<p class="g-tip">بصراحة: الريمكس تجريبي. الصوت اللي ينفصل من أغنية جاهزة عمره ما يكون نظيف مثل أكابيلا الاستوديو، والكوردات
الجديدة مو دايم تركب صح تحت المغني - فالنتيجة تختلف من أغنية لأغنية. الألحان الجديدة هي أساس المختبر. وإذا تبي تطوّر
الريمكس، الكود مفتوح (MIT) - شوف README.</p>
<ul><li>الأغنية تنفصل لصوت ودرامز وباس وموسيقى؛ والصوت ينظّف عشان ما يتسرب منه شي من الموسيقى القديمة.</li>
<li>اللحن الجديد ينبني على بيتات الأغنية نفسها: سرعتها تنقاس بدقة 0.005 BPM والشبكة تثبت على الكك والسنير،
عشان الراب يبقى على الإيقاع.</li>
<li>إذا سرعة الأغنية بعيدة عن النوع (أغنية 91 BPM كـ trap)، تتسرّع أو تتبطّأ شوي (بدون ما تتغير الطبقة) إذا ينفع،
والبرودوسر يقولك أي الأنواع تناسب الأغنية أكثر.</li>
<li>كورس الأغنية الأصلي ينعرف (من كلماتها أو من وين يتكرر) وياخذ معاملة الكورس.</li></ul>
<p class="g-tip">أفضل نتيجة: أغاني إيقاعها واضح، ونوع قريب من سرعة الأغنية. تبي الإيقاع الأصلي؟ استخدم تبديل الآلات.</p>`],

["reviews", "كيف ينحسب التقييم", `
<p>كل لحن ياخذ <b>حكم</b>، و<b>فريق</b> من سبعة، ودرجة <b>رئيس الجودة</b>. اقرأ رئيس الجودة أول - هو أقرب واحد لتقييمات صاحب البرنامج (r = 0.82).</p>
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
<h4>3. رئيس الجودة - الدرجة الوحيدة</h4>
<p>½ × درجة الناقد + ½ × متوسط الفريق، وبعدين: هاي هات حادة -1.5، هاي هات مزعجة شوي -0.5، و-0.5 لكل ملاحظة من المتخصصين
(آلة أساسية غايبة في أغلب الأقسام، قسم يبعد عن المرجع…). حكم ضعيف يوقفه عند 5. يتقرّب لأقرب ½. ويذكر إصلاح واحد هو الأهم.</p>
<h4>4. اختياراتك وأذنك</h4>
<ul><li><b>إعدادات المكسر حقتك ما تنحسب ضد اللحن أبداً.</b> عرض ضيق، صوت غامق، بدون كورس، بدون إنترو، سرعتك أو طول اللحن حقك،
هاي هات أعلى، آلات ثانية… تطلع "اختيارك في المكسر - ما ينحسب".</li>
<li><b>الأصوات اللي من برا النوع اختيارك بعد.</b> الاستوديو ما يختارها من نفسه أبد، فما تنقّص من الدرجة. بدالها المراجعة تقولك وين
ودّت اللحن - مثلاً: "آلاتك (oud) بعّدت اللحن عن trap: صار أقرب لـ pop".</li>
<li><b>تقييماتك تحدد مين يهم.</b> كل تقييم من 1 إلى 10 يعيد وزن الفريق: بعد تقريباً 30 تقييم، الحكام اللي يختلفون معك
وزنهم يقل كثير (الإحصائيات تبين قد إيش كل حكم يتفق معك).</li></ul>`],

["mixer", "المكسر", `
<h4>إعدادات الأنواع - ذوقك لكل لحن جديد</h4>
<ul><li><b>كل الأنواع</b> أو نوع نوع (إعدادات النوع نفسه تغلب "كل الأنواع").</li>
<li><b>الآلات</b>: اضغط عشان تتنقل عادي ← أكثر ← دايماً ← أبداً ← أقل؛ + إضافة يفتح الاختيار (فئات، إحساس، بحث) ويجيب أي صوت؛ × يشيله. مرّر الماوس على أي آلة
عشان تسمعها (الصوت الصغير جنبها يبدأ على 55%).</li>
<li><b>الأصوات</b>: كل جزء أعلى أو أوطى، أو مكتوم.</li>
<li><b>قواعد اللحن</b>: الكورسات (0-4)، طول الفيرس، طول اللحن (تقريبي، وفوق 5:00 يكون بدون كورس)، مدى السرعة، المقام، إنترو / أوترو / بريدج. كل "افتراضي" يبين قيمته.</li>
<li><b>الصوت والإحساس</b>: السلم، الكورد، كثافة الميلودي، السوينق، حركات الدرامز، القوة، رولات الهاي هات، قطعات البيت،
الدروب قبل الكورس، سلايدات الـ808 وتشويشه، اللون، المساحة، العرض، الفينيل، لمسات الدي جي. مرّر على ؟ عشان تعرف وش يسوي كل واحد.</li>
<li><b>تنوّع الدرامز</b> (في الصوت والإحساس): كل لحن له درامز خاصة فيه، وما فيه ضربتين متطابقتين.
«نفسها» = الطقم زي ما هو؛ «عريض» = أكثر. وتقرير كل لحن يذكر شخصية الدرامز حقته.</li>
<li><b>مساحة للصوت</b>: قد إيش يترك اللحن فاضي في كل جملة للمغني أو الرابر. مطفي = موسيقى بدون غناء.
<b>ضابط الإيقاع</b>: إيش يضبط الوقت - هاي هات، شيكر، فرشة، دف أو أصابع. الافتراضي = كل لحن يختار حقه.</li>
<li><b>الإضافات</b> (في الصوت والإحساس): تقطيعات الصوت، سكراتش الدي جي، نقرات الكاوبل، وإيقاع الجروف - مطفأ، أقل، عادي أو أكثر، لكل نوع.
تقطيعات الصوت مطفأة إلا إذا شغّلتها. ▶ يشغّل مثال. وفي <b>عدّل لحن</b> تقدر تخلي التقطيعات والسكراتش والكاوبل في لحن جاهز أهدى أو أعلى أو تشيلها.</li>
<li><b>رجّع إعداداتنا</b> يرجّع ذوق الاستوديو الأصلي (موجود داخل البرنامج، ما يضيع).</li></ul>
<h4>الإعدادات المحفوظة - احفظها وشاركها</h4>
<p><b>احفظ باسم…</b> يحفظ إعداداتك باسم في <code>My Beats › Mixer Settings</code>. <b>افتح إعدادات</b> يحوّلك لأي وحدة منها
(أو لإعدادات الاستوديو الأصلية)؛ <b>تراجع</b> يرجّع اللي كان عندك. <b>شارك</b> يفتح المجلد - أرسل الملف لخويك ويستخدم
<b>استيراد</b>. الملفات المستوردة تنفحص؛ الملف الخربان ما يخرّب شي.</p>
<h4>عدّل لحن</h4>
<p>اختر لحن انسوى بالمكسر: غيّر الأصوات، اكتم أجزاء، بدّل آلة أو كيت الدرامز أو الـ808، أو اضغط جديد عشان ميلودي جديد لجزء واحد.
ينحفظ كلحن جديد (<code>…_mix.mp3</code>) - والأصلي يبقى.</p>
<h4>أصواتي</h4>
<p>محرر الصوت، الآلات اللي استوردتها، ووين ينعزف كل واحد منها - شوف <b>الأصوات والآلات</b>.</p>`],

["sounds", "الأصوات والآلات", `
<h4>أكثر من 80 آلة، كلها مجانية الاستخدام</h4>
<p>كل صوت يا إنه مسوّى بالكود من الاستوديو نفسه (ما فيه تسجيل لأحد) يا إنه تسجيل مجاني CC0 / ملكية عامة
(VCSL، VSCO 2 CE، Karoryfer - شوف CREDITS). الألحان اللي تسويها فيها حقتك.</p>
<h4>اختيارها وسماعها (سوّي + المكسر)</h4>
<ul><li><b>الفئات</b>: كيبورد، أجراس ومطارق، وتريات، جيتارات ونقر، نحاسيات ونفخ، سنثات، كورال، آلات من العالم، وحقّتك. <b>لـ trap</b>
(نوعك) يطلع أصوات النوع نفسه أول.</li>
<li><b>الإحساس</b>: غامق، فاتح، دافي، ناعم، قوي، هوائي - ضغطة وحدة تفلتر القائمة. والبحث يلقى أي اسم.</li>
<li><b>مرّر عشان تسمع</b>: داخل نوع معيّن الصوت يعزف جملة قصيرة على سرعة النوع وسلّمه.</li>
<li>الصوت اللي إطاره <b>متقطع</b> من برا النوع: لسا بضغطة وحدة، بس معلّم إنه اختيارك. الاستوديو ما يختاره من نفسه، عشان كل نوع
يحافظ على هويته.</li>
<li>فيه أصوات الاستوديو ما يختارها من نفسه في أي نوع - الأجراس اللي ترن مثل المعدن (الجرس، الأجراس الأنبوبية، أجراس اليد)،
والهاربسيكورد، والوتريات المرتعشة - والجيتار النايلون المصنوع بالكود ينبدل بالجيتار الأكوستك المسجّل. سمّها أو ارفعها في المكسر وتعزف.</li></ul>
<h4>أصواتي (المكسر)</h4>
<ul><li><b>محرر الصوت</b>: ابدأ من أي صوت، حرّك اللون، الهجمة، الطول، الأوكتاف، العرض، التشويش، الصدى، الاهتزاز والمستوى، اضغط
اسمع، وبعدين <b>احفظه كصوت جديد</b>. ينحفظ بس الوصفة - صغيرة، وتنتقل مع الإعدادات اللي تشاركها.</li>
<li><b>استورد آلتك الخاصة</b>: تسجيل نوتة وحدة (تنعزف على كل المفاتيح) أو مجلد نوتات (الأفضل: ملف لكل نوتة باسم مثل
<code>C4.wav</code>). كل ملف ينفحص - النوتة، الصمت، التقطيع، الوشّة، الطقّة بالبداية، الطبول أو التشويش - ويجيك تقرير قصير.
ملفاتك تبقى على جهازك في <code>samples\_mine</code>؛ ما تنرفع أبد.</li>
<li><b>اختيارك ومسؤوليتك</b>: استورد بس الأصوات اللي يحق لك تستخدمها. البيت لاب ما يتحقق من مصدر أي صوت وما يتحمّل أي مسؤولية عنه.</li>
<li><b>الدرامز</b>: في محرر الصوت اختر صوت ← <b>درامز</b> ← كيك، سنير، كلاب، هاي هات، هاي هات مفتوح، ريم أو 808، وبعدين الطقم. للدرامز
سلايدرات خاصة - الطبقة، نزول النغمة، اللون، الجسم، الحضور، الضربة، البداية، الطول، التشويش، الصدى، قص الباص، قص الحدة، اختلاف الضربات،
المستوى - و<b>ادمجه مع</b> يمزج نفس الدرم من طقم ثاني (مزج الطبقة يحدد كمّيته). وزر اسمع يشغّله في إيقاع قصير مع باقي الطقم.
الدرام حقك ينعزف بدال حق الطقم، بالضبط مثل ما سويته.</li>
<li><b>شغّله في … استخدمه</b>: تحت كل صوت اختر النوع (أو كل الأنواع)، الجزء، وكم مرة - <b>دايماً</b> (الأساسي لأصواتك)، أكثر، عادي أو أقل -
وبعدين اضغط <b>استخدمه</b>. لين تضغطه يكتب تحت الصوت "للحين ما هو مستخدم بأي مكان". وين ينعزف يطلع تحته مباشرة، و× يشيله.</li>
<li><b>اسمعه في لحن</b>: يفتح أحدث لحن لك في «عدّل لحن» والصوت حاطه مكانه - اضغط سوّ النسخة الجديدة عشان تسمعه.
وفي «عدّل لحن» تقدر بعد تدخّل أو تطلّع أي درام من أصواتك في لحن واحد.</li>
<li>أصواتك موجودة في <b>سوّي</b> بعد (اختار الآلات ← حقّتك)، وتقدر تكتبها باسمها: "a pop beat with meaow".
كل اسم ما يتكرر - إذا الاسم مأخوذ (أو اسم آلة من آلات الاستوديو) ينضاف له رقم.</li>
<li>مراجعة المنتج تحسب أصواتك اختيارك - ما تنزّل اللحن بسببها أبداً، وتقولك إذا بعّدته عن نوعه.</li>
<li><b>المشاركة</b>: الأصوات المستوردة تنشارك بالاسم بس (صاحبك إذا ما عنده الملف يجيه صوت النوع الأصلي، وينقال له أي صوت ناقص)؛
أصوات المحرر تنتقل كوصفة وتنبني على جهاز صاحبك. تطلع لك ملاحظة قصيرة قبل لا تشارك.</li>
<li>الحذف ينقل الملفات المستوردة لـ <code>samples\_mine\_to_delete</code> - ما ينحذف شي.</li></ul>`],

["pages", "باقي الصفحات", `
<table class="g-t">
<tr><td><b>المكتبة</b></td><td>كل ألحانك: شغّل، ابحث ( / )، رتّب حسب رئيس الجودة أو تقييمك، ألبومات، افتح التقرير، عدّل لحن (العصا)، وريه في مجلده.</td></tr>
<tr><td><b>التقييمات</b></td><td>قيّم الألحان من 1 إلى 10. تقييمك هو الحقيقة - يضبط الفريق.</td></tr>
<tr><td><b>الإحصائيات</b></td><td>الدرجات لكل نوع، تقييماتك مقابل الفريق، قد إيش كل حكم يسمع مثلك.</td></tr>
<tr><td><b>الصحة</b></td><td>فحوصات الاستوديو (الأدوات، المجلدات، السامبلز، المساحة) واختبار ذاتي. "افحص المجلد" ينقل الملفات اللي ما تنستخدم لـ _to_delete - ما ينحذف شي إلا إذا كتبت DELETE.</td></tr>
<tr><td><b>الإعدادات</b></td><td>اللغة (البرنامج + تقارير وورد)، اسمك والألبوم (تاقات MP3)، تاق البرودوسر، مجلد الألحان، الستيمز، الأداء، التنبيهات، الثيم.</td></tr>
</table>`],

["files", "ملفاتك", `
<ul><li><b>My Beats</b>: ملفات MP3 بجودة 320 kbps وفيها اسمك والعنوان والنوع والسرعة والمقام. الريمكسات اسمها <code>Song_Genre_Remix.mp3</code>.</li>
<li><b>التقارير</b>: كل لحن له تقرير كامل (نص + وورد، بلغتك) - افتحه من المكتبة.</li>
<li><b>التصدير لبرنامج الموسيقى حقك</b>: زر التصدير على اللحن (السهم الطالع من الصندوق)، أو <b>صدّر</b> في المكسر. لـ FL Studio و Ableton و Logic وغيرها:
ملف WAV لكل آلة، ونوتات MIDI، واللحن الجاهز WAV، والمكس قبل الماسترينق، كلها في <code>My Beats › Pro Exports</code>.
حط كل شي على أول بار واضبط السرعة من <code>Read me.txt</code>. لحنك يبقى زي ما هو.</li>
<li><b>الستيمز</b> (من الإعدادات، مقفلة افتراضياً): درامز / باس / ميلودي MP3 لكل لحن في <code>My Beats › stems</code>.</li>
<li><b>Mixer Settings</b>: إعداداتك المحفوظة، جاهزة للمشاركة.</li>
<li><b>إلغاء التثبيت</b> يخلي ألحانك وذوقك إلا إذا اخترت تحذفها.</li></ul>`],

["tips", "نصايح وحركات", `
<ul>
<li>قيّم كل لحن - حتى لو 4 أو 8 بسرعة. الفريق يقرب من ذوقك بشكل واضح بعد تقريباً 30 تقييم.</li>
<li>سو 3 أنواع مرة وحدة عشان تلقى الاتجاه بسرعة، بعدين سو 3 ألحان من النوع اللي فاز.</li>
<li>مرّر على الآلات قبل ما تختار - ما تحتاج تعرف أسماءها.</li>
<li>قريب بس مو تمام؟ عدّل آخر لحن ← نسخة ثانية: نفس النوع والإعدادات بتلحين جديد.
"خلّه أحسن" نسخة جديدة بأعلى جودة (يجرب كيتات و808 أكثر - ياخذ تقريباً ضعف الوقت).</li>
<li>للغناء، خل الميلودي "قليل" في الصوت والإحساس، واختر كورسين أو فيرسات أطول في قواعد اللحن.</li>
<li>الهاي هات حادة عليك؟ وطّ الهاي هات في الأصوات، أو اقفل رولات الهاي هات.</li>
<li>تبي نفس الإحساس كل مرة؟ احفظه في المكسر، وبدّل بين إعداداتك المحفوظة حسب المشروع.</li>
<li>الريمكس يطلع أحسن لما يكون النوع قريب من سرعة الأغنية - تنبيه البرودوسر يقولك وش يناسب.</li>
<li>تكتب على أغنية تحبها؟ لحن مثل أغنية ← اتبعها بالضبط: نفس الكوردات ونفس ترتيب الأغنية، فالمقاطع والكورس حقك
تجي وين تتوقع - بميلودي جديد كلياً.</li>
<li>اسم الملف فيه أوقات الكورس - ابدأ الكورس حقك هناك.</li>
<li>جهازك مشغول؟ الإعدادات ← الأداء ← متوازن: الاستوديو ياخذ الباقي وبرامجك الثانية تبقى سلسة.</li>
<li>اختصارات: Ctrl K للأوامر، Space تشغيل، ← → تقديم وترجيع، / بحث، Ctrl 1-4 الصفحات.</li>
</ul>`],

["agents", "خل مساعد ذكي يستخدمه", `
<p>Claude و LM Studio و Bionic وأي تطبيق يدعم <b>MCP</b> يقدر يسوي لك ألحان هنا: تطلب في المحادثة، واللحن يطلع في هذي النافذة.</p>
<ol><li>في مجلد Beat Lab افتح <b>studio</b> واضغط مرتين على <b>connect_agents.bat</b>. يربط Claude و LM Studio لحاله، ويعرض لك وش تلصق في التطبيقات الثانية.</li>
<li>سكّر تطبيق الذكاء بالكامل (حتى من جنب الساعة) وافتحه من جديد.</li>
<li>قل له: <i>"Make me a dark trap beat in Beat Lab, then tell me what the team thinks."</i></li></ol>
<ul><li>يقدر يسوي ألحان وريمكسات، يقرأ التقارير، يغيّر لحن (دايم ينحفظ كلحن جديد)، يصدّر، وينتظر النتيجة. ما يقدر يحذف شي.</li>
<li>طلباته تنتظر في نفس الطابور مع طلباتك، وما يوقف شغلك إلا إذا قلت له.</li>
<li>Beat Lab يبقى على جهازك. اللي يقرأه المساعد (أسماء الملفات، التقارير) يروح لتطبيق الذكاء اللي تستخدمه، مثل أي شي في المحادثة.</li></ul>`],

["help", "إذا صار شي غلط", `
<ul>
<li><b>"يسخّن"</b>: المحرك يتحمّل (أول تشغيل يبني أصوات السنث، دقيقة أو دقيقتين). أي شي تطلبه يبدأ لحاله.</li>
<li><b>طوّل</b>: الشريط يبين كل خطوة؛ إيقاف يوقف عند الخطوة الجاية ويحذف اللحن اللي ما خلص.</li>
<li><b>الرابط ما انقبل</b>: انسخه من زر المشاركة في يوتيوب. الفيديوهات الخاصة أو اللي لها حد عمري ما تنحمّل.</li>
<li><b>ما فيه صوت لما أمرّر</b>: علّ صوت المعاينة الصغير جنب الآلات.</li>
<li><b>شي خربان</b>: الصحة ← شغّل فحص الصحة. لسا عالق؟ افتح Setup ← إصلاح: يعيد فحص كل خطوة ويحمّل بس الناقص.</li>
</ul>`],
],
};
const GUIDE_TITLE = {en: "Guide", ar: "الدليل"};
const GUIDE_SUB = {en: "How the studio works, how every review is calculated, and how to get the best out of it.",
                   ar: "كيف يشتغل الاستوديو، كيف ينحسب كل تقييم، وكيف تطلع منه أحسن نتيجة."};

function drawGuide() {
  const el = $("#guide"); if (!el) return;
  const L = (typeof LANG_NOW !== "undefined" && GUIDE[LANG_NOW]) ? LANG_NOW : "en";
  const G = GUIDE[L];
  const h = $("#guide-h1"); if (h) h.textContent = GUIDE_TITLE[L];
  const sub = $("#guide-sub"); if (sub) sub.textContent = GUIDE_SUB[L];
  const num = i => String(i + 1).padStart(2, "0");
  el.innerHTML = `<nav class="g-toc">${G.map(([id, title], i) => `<button class="chip ${i ? "" : "on"}" data-gto="${id}"><i>${num(i)}</i>${esc(title)}</button>`).join("")}</nav>`
    + G.map(([id, title, html], i) => `<section class="glass g-sec" id="g-${id}"><h2><span class="g-num">${num(i)}</span>${esc(title)}</h2>${html}</section>`).join("");
  const chips = [...el.querySelectorAll("[data-gto]")];
  const light = id => chips.forEach(c => {
    const on = c.dataset.gto === id;
    c.classList.toggle("on", on);
  });
  // a click goes to the chapter, just under the bar however many rows it has (24 Dec: lighting up a chip stopped the page halfway, and the bar covered the title)
  const main = document.querySelector("main"), bar = el.querySelector(".g-toc");
  let going = 0;
  chips.forEach(b => b.onclick = () => {
    const s = $("#g-" + b.dataset.gto); if (!s) return;
    going = Date.now() + 900;
    main.scrollTo({top: main.scrollTop + s.getBoundingClientRect().top - main.getBoundingClientRect().top - bar.offsetHeight - 18, behavior: "smooth"});
    light(b.dataset.gto);
  });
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
