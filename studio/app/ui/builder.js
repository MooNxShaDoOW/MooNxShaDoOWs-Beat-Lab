// MooNxShaDoOW's Beat Lab - THE Create page (19 Dec: "friends got confused by the box - make it only clicking, fool proof").
// Everything is picked by clicking; the only thing ever typed is a YouTube link (with a Paste button). Every choice comes
// from the studio's own catalog (/api/catalog: genres, moods, instruments by family); the panel writes the exact English
// request the studio understands, and shows the person a plain summary of what they'll get instead.
"use strict";
const B = {action: "beat", genres: [], style: "", n: 1, moods: [], instr: [], bpm: 0, key: "", early: false, best: false, follow: false,
           link: "", song: "", changes: [], amt: {}, target: "", checkWhat: "last", fam: "", feel: "", q: "", pickOpen: false, sending: false, len: 0, hooks: null,
           parts: {}, more: false, info: null, infoFor: ""};   // the beat being changed: what its parts get, what it is made of
let CAT = null, MIXCFG = null;   // MIXCFG: the saved Mixer settings, until the Mixer itself was opened
// one line for whoever doesn't know the names (26 Dec): what the genre's and the style's own rules say, in plain words
const SAYS = {
  "trap": "Booming 808 bass, fast rolling hi-hats and a dark melody",
  "drill": "Dark and tense: a sliding 808 bass under drums that seem to stumble",
  "phonk": "A cowbell plays the tune over loud, distorted bass",
  "rage": "Loud and wild: a bright, buzzing synth over distorted bass",
  "plugg": "Airy and bouncy, with sparkling bells and few drums",
  "g-funk": "Laid-back West Coast: a gliding high synth over a rubbery bass",
  "boom bap": "90s East Coast: punchy, swinging drums and dusty old keys",
  "lo-fi": "Slow and relaxed, with jazzy chords and a little vinyl crackle",
  "hip hop": "An easy head-nodding beat around one melody that repeats",
  "r&b": "Slow and warm, with rich chords and lots of room for a singer",
  "pop": "Bright and catchy, with steady drums you can dance to",
  "jersey club": "Five running kicks in every bar, claps and one simple riff",
  "jersey drill": "The Jersey club kick, harder and darker, with drill's sliding 808",
  "detroit": "Fast, with a short dark piano loop and a bouncy 808",
  "milwaukee": "A clap on every beat and a busy, booming low end - made to dance",
  "chicago drill": "Slow and heavy, with a long booming 808, brass and bells",
  "jerk drill": "Jerk's extra snares, slower and darker, over drill's 808",
  "jerk": "The snares lead, under airy high chords",
  "memphis rap": "Dusty 90s tape sound: a cowbell and a short, creepy loop",
  "modern west coast": "Claps, almost no hi-hats, a clean 808 and a riff of a few notes",
  "crunk": "Big claps, a stomping kick and one synth line that keeps coming back",
  "uk drill": "Sliding 808s and a late snare, with strings and choir like in a film",
  "ny drill": "Faster and barer: a simple tune over a hard, sliding 808",
  "drift phonk": "A hard kick on every beat, a cowbell tune and distorted bass",
  "brazilian phonk": "Brazilian funk drums, blown-out bass and a high synth stab",
  "pluggnb": "Plugg drums under smooth, jazzy R&B chords",
  "dark plugg": "Plugg's bounce turned dark: low notes and a lot of empty space",
  "jazz rap": "Swinging drums, an upright bass, jazzy keys and short horn lines",
  "90s g-funk": "The same band with fuller keys and a warmer, thicker sound, like 90s records",
  "jazzhop": "Loose drums, an upright bass, jazz piano and small sax or trumpet lines",
  "new orleans bounce": "A busy dancing kick, snappy claps and short brass or synth hits",
  "neo soul": "A laid-back groove that sounds hand-played, with electric piano and guitar",
  "trap soul": "Slow, moody R&B over trap drums and a deep 808",
  "new jack swing": "Swinging hip hop drums with a cracking snare, synth bass and piano",
  "synth-pop": "A kick on every beat, a pulsing synth bass and wide, warm synths",
  "dance pop": "A club kick on every beat, synth chords and a plucked hook",
  "house": "A kick on every beat, piano and organ, and a bass that bounces around it",
  "deep house": "Warm and unhurried: jazzy electric piano, soft pads and a round bass",
  "tech house": "A short rolling bass is the tune, with tight drums and few chords",
  "afro house": "Congas and shakers over a steady kick, deep pads and a wooden melody",
};
const sayOf = n => SAYS[n] ? t(SAYS[n]) : "";
// House is made as a style of pop, but people look for it by its own name: it stands with the genres, its kinds under it
const tops = () => (CAT && CAT.tops) || {};
const parentOf = g => tops()[g] || g;
const topFamily = n => Object.keys(tops()).find(g => n === g || n.endsWith(" " + g)) || "";
const genreList = () => [...((CAT && CAT.genres) || GENRES).filter(g => !tops()[g]), ...(B.action === "beat" ? Object.keys(tops()) : [])];
const ACTIONS = [
  ["beat", "New beat", "Pick genres, mood and sound", "M12 5v14M5 12h14"],
  ["like", "Beat like a song", "A new beat in the style of a song you pick", "M4 12h4l3-7 4 14 3-7h2"],
  ["remix", "Remix a song", "Keep the vocals, change the genre", "M4 7h12l-3-3M20 17H8l3 3"],
  ["swap", "Swap instruments", "Same song, new instruments", "M7 4v16M17 4v16M4 8h6M14 16h6"],
  ["change", "Change my last beat", "Darker, more bass, bigger hooks…", "M4 20l4-1 11-11-3-3L5 16z"],
  ["check", "Check a song", "Research a song or check your last beat", "M11 4a7 7 0 1 0 0 14 7 7 0 0 0 0-14zM20 20l-4-4"],
];
const EXPERIMENTAL = ["remix", "swap"];   // 19 Dec (MooNxShaDoOW): remixes vary in quality - labelled, honestly, until they're there
const QUICK = [["another take", "Another take"], ["make it better", "Make it better"]];   // a whole new version
const CHANGES = [["darker", "Darker"], ["brighter", "Brighter"], ["more bass", "More bass"], ["less bass", "Less bass"],
  ["bigger hooks", "Bigger hooks"], ["emptier verses", "Emptier verses"], ["punchier drums", "Punchier drums"], ["wider", "Wider"],
  ["louder", "Louder"], ["quieter", "Quieter"]];
// 22 Dec (MooNxShaDoOW: "refine / change my last beat - allow for more control"): every change picked gets a strength
const AMTS = [["little", "A little"], ["", "Normal"], ["lot", "A lot"]];
const amtWord = c => ({little: "a little ", lot: "a lot "})[B.amt[c] || ""] || "";
const changeTarget = () => (B.target && BEATS.find(b => b.name === B.target)) || BEATS[0];
// ---- part by part (26 Dec): stay as it is, a new take, another sound - the Mixer's engine and names, by clicks only
const MAIN_PARTS = ["drums", "lead", "chords", "bass"], MORE_PARTS = ["counter", "pad", "double", "arp"], SOUNDS_SHOWN = 5;
const partName = r => r === "drums" ? "Drums" : mxPart(r);
const inBeat = r => B.info && B.info.ok && (r === "drums" || B.info.parts.some(p => p.part === r && p.inst));
function partSounds(r) {   // the beat's own kind of sounds for a part, those on this PC, without the one it has
  const I = B.info, kit = r === "drums", list = (I.choices || {})[kit ? "kit" : r === "bass" ? "bass" : "melodic"] || [];
  const now = kit ? I.kit : (I.parts.find(p => p.part === r) || {}).inst;
  return ((I.own || {})[kit ? "kit" : r] || []).filter(x => x !== now).map(x => list.find(c => c.id === x)).filter(Boolean);
}
const canNew = r => B.info.reroll && r !== "chords";   // (a new take keeps the chords themselves: most often it would sound the same)
async function loadParts() {
  const b = B.action === "change" && hasBeat() && changeTarget(), name = b ? b.name : "";
  if (!name || B.infoFor === name) return;
  Object.assign(B, {infoFor: name, info: null, parts: {}});
  if (!b.mixer) { B.info = {ok: false}; return; }
  const I = await api("/api/mixer/beat?f=" + encodeURIComponent(name));
  if (B.infoFor !== name) return;   // another beat was picked meanwhile
  B.info = I && I.ok ? I : {ok: false, wait: !I || /still starting/.test(I.why || "")};
  if (B.info.wait) setTimeout(() => { if (B.infoFor === name) { B.infoFor = ""; drawBuilder(); } }, 4000);
  drawBuilder();
}
const picked = () => B.info && B.info.ok ? Object.keys(B.parts).filter(inBeat) : [];
function partRow(r) {
  const P = B.parts[r] || {}, off = !(B.info && B.info.ok), kit = r === "drums", list = off ? [] : partSounds(r);
  const c = (how, l, on, dead) => `<button class="chip sm ${on ? "on" : ""}" data-bp="${r}|${how}" ${dead ? "disabled" : ""}>${t(l)}</button>`;
  const sounds = P.how === "other" ? `<div class="chips b-snd" role="group" aria-label="${esc(t(partName(r)) + ": " + t(kit ? "Other kit" : "Other sound"))}" data-pv-genre="${esc(B.info.genre)}">
      <button class="chip sm ${P.id ? "" : "on"}" data-bpid="${r}|">${t("Surprise me")}</button>${list.slice(0, SOUNDS_SHOWN).map(x =>
      `<button class="chip sm ${P.id === x.id ? "on" : ""}" data-bpid="${r}|${esc(x.id)}" data-pv-kind="${kit ? "kit" : mxKind(r)}" data-pv-name="${esc(x.id)}" data-no-tr>${esc(x.name)}</button>`).join("")}</div>` : "";
  return `<div class="b-amt b-part"><span>${t(partName(r))}</span><div class="chips">${c("", "Keep", !P.how, off)}${off || canNew(r) ? c("new", kit ? "New drum pattern" : "New melody", P.how === "new", off) : ""}
    ${off || list.length ? c("other", kit ? "Other kit" : "Other sound", P.how === "other", off) : ""}</div>${sounds}</div>`;
}
function partsField() {
  if (!B.info) return `<div class="b-f"><label>${t("Part by part")}</label><p class="sub">${t("Loading…")}</p></div>`;
  const off = !B.info.ok, can = r => inBeat(r) && (canNew(r) || partSounds(r).length), main = MAIN_PARTS.filter(r => off || can(r)), more = MORE_PARTS.filter(can);
  return `<div class="b-f"><label>${t("Part by part")}</label>${off ? `<p class="sub">${t(B.info.wait ? "The studio is still starting - try again in a moment." : "This beat can't be played again, so its parts stay as they are. The changes below still work.")}</p>` : ""}
    <div class="b-amts ${off ? "off" : ""}">${main.map(partRow).join("")}${B.more ? more.map(partRow).join("") : ""}</div>
    ${more.length ? `<button class="chip sm ${B.more ? "on" : ""}" data-bmore>${t("More parts")}</button>` : ""}</div>`;
}
function partsRequest() {   // -> the Mixer's own request, the quick changes with it: one new file
  const I = B.info, ch = {}, say = [], used = new Set(I.parts.map(p => p.inst).filter(Boolean));
  for (const r of picked()) {
    const P = B.parts[r], what = partName(r).toLowerCase();
    if (P.how === "new") { (ch.reroll = ch.reroll || []).push(r); say.push("new " + what); continue; }
    const all = partSounds(r).map(x => x.id), free = all.filter(x => !used.has(x)), from = free.length ? free : all;
    const id = P.id || from[Math.floor(Math.random() * from.length)];
    if (!id) continue;
    used.add(id);
    if (r === "drums") ch.kit = id; else (ch.inst = ch.inst || {})[r] = id;
    say.push(what + ": other " + (r === "drums" ? "kit" : "sound"));
  }
  if (B.changes.length) { ch.quick = B.changes.map(c => amtWord(c) + c).join(", "); say.push(ch.quick); }
  return "mixer edit " + JSON.stringify({beat: B.infoFor, changes: ch, label: `${B.infoFor.replace(/\.mp3$/, "")} - ${say.join(", ")}`});
}
const NOTES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"];
const LIMITS = {genresBeat: 3, genresRemix: 3, moods: 2, instrBeat: 3, instrRemix: 3, instrSwap: 4};

async function loadCatalog() {
  if (CAT && CAT.ready && !CAT.warming) return CAT;   // a warm-up list (no engine yet) is fetched again later
  const c = await api("/api/catalog");
  if (c && c.ready) { CAT = c; if ((c.genres || []).length) GENRES.splice(0, GENRES.length, ...c.genres, ...Object.keys(c.tops || {})); }   // Ctrl+K offers the same genres
  return CAT;
}
// a song link the studio can use: YouTube (youtube.com / music.youtube.com / youtu.be / shorts), and since 21 Dec - for when
// YouTube blocks downloads - Spotify, Apple Music and Deezer (found by name on SoundCloud) and SoundCloud itself
const isLink = s => /^https:\/\/song\.invalid\/[0-9a-f]{12}$/.test((s || "").trim()) || /^(https?:\/\/)?((www|m|music)\.)?(youtube\.com\/(watch\?\S*v=|shorts\/|live\/)[\w-]{6,}|youtu\.be\/[\w-]{6,})\S*$/i.test((s || "").trim())
  || /^(https?:\/\/)?(open\.spotify\.com\/(intl-[\w-]+\/)?track\/[\w]{10,}|music\.apple\.com\/\S+[?&]i=\d+|(www\.)?deezer\.com\/(\w{2}\/)?track\/\d+|(www\.|m\.)?soundcloud\.com\/[\w-]+\/[\w-]+)\S*$/i.test((s || "").trim());
const hasBeat = () => typeof BEATS !== "undefined" && BEATS.length > 0;
const listEn = a => a.length <= 1 ? (a[0] || "") : a.slice(0, -1).join(", ") + " and " + a[a.length - 1];

// ---- the styles inside a genre (23 Dec: Jersey club, Detroit, Chicago drill, jerk ...) - the studio's own list, for one picked genre
const stylesOf = () => ((B.action === "beat" && B.genres.length === 1 && CAT && (CAT.styles || {})[parentOf(B.genres[0])]) || [])
  .filter(s => !tops()[s.name] && topFamily(s.name) === (tops()[B.genres[0]] ? B.genres[0] : ""));
const styleOn = () => stylesOf().some(s => s.name === B.style) ? B.style : "";
function stylesField() {
  const st = stylesOf();
  return st.length ? `<div class="b-f"><label>${t("Style (optional)")}</label><div class="chips small">${st.map(s =>
    `<button class="chip ${B.style === s.name ? "on" : ""}" data-bs="${esc(s.name)}" data-no-tr title="${esc(sayOf(s.name) || s.say)}">${esc(s.name)}</button>`).join("")}</div>${styleOn() ? sayLine([styleOn()]) : ""}</div>` : "";
}

const sayLine = names => names.map(n => sayOf(n) ? `<p class="sub b-say">${names.length > 1 ? `<b data-no-tr>${esc(n)}</b> - ` : ""}${esc(sayOf(n))}</p>` : "").join("");

// ---- length and hooks (26 Dec): Auto = what the Mixer says for the style, else its genre (house is one), else "All genres"; nothing set there: the genre's own
function mixerLength() {
  const c = (window.MX && window.MX.cfg) || MIXCFG || {}, len = T => ((T || {}).rules || {}).length || 0;
  return Math.max(0, ...B.genres.map(g => len((c.styles || {})[styleOn()]) || len(((tops()[g] ? c.styles : c.genres) || {})[g]) || len(c.all)));
}
const tooLong = () => (B.len || mixerLength()) > MX_HOOKS_UNTIL;   // the Mixer's rule: a beat this long has no hooks

// ---- the request, in the studio's own English (always what the rules know)
function sentence() {
  const g = B.genres, link = B.link.trim() && !/^https?:/i.test(B.link.trim()) ? "https://" + B.link.trim() : B.link.trim();
  const none = B.action === "beat" && ((B.len || B.genres.length) && tooLong() || B.hooks === 0);
  const form = () => (B.hooks === null || tooLong() ? "" : B.hooks ? `, ${B.hooks} hook${B.hooks > 1 ? "s" : ""}` : ", no hooks") + (B.len ? `, ${mmss(B.len)} long` : "");
  const tail = () => (B.bpm ? `, ${B.bpm} bpm` : "") + (B.key ? `, in ${B.key}` : "") + form() + (B.early && !none ? ", hook early" : "") + (B.best ? ", best quality" : "");
  switch (B.action) {
    case "beat": {
      const mood = B.moods.length ? B.moods.join(" ") + " " : "";
      const withI = B.instr.length ? ` with ${listEn(B.instr)}` : "";
      if (g.length > 1) return `make ${g.length} ${mood}beats${withI}${tail()}: ${g.join(", ")}`;   // the names last: a style among them is only read there
      const n = B.n > 1 ? B.n : 0, g0 = styleOn() || g[0];                    // a style's name stands for its genre ("a detroit beat")
      return `make ${n ? n + " " : art(mood || g0 || "beat") + " "}${mood}${g0 ? g0 + " " : ""}beat${n ? "s" : ""}${withI}${tail()}`;
    }
    case "like": return `make ${art(g[0] || "beat")} ${g[0] ? g[0] + " " : ""}beat like ${link || "<link>"}${B.follow ? ", follow it closely" : ""}${B.best ? ", best quality" : ""}`;
    case "remix":
      if (g.length > 1) return `remix ${link || "<link>"} in ${g.length} genres: ${g.join(", ")}`;
      return `remix ${link || "<link>"} ${g[0] || "<genre>"}${B.instr.length ? " with " + listEn(B.instr) : ""}`;
    case "swap": return `swap the instruments of ${link || "<link>"} with ${[...B.instr, ...B.moods].join(", ") || "<instruments>"}`;
    case "change": {
      const q = QUICK.find(([v]) => B.changes.includes(v));
      if (q) return q[0];
      if (picked().length) return partsRequest();
      return B.changes.length ? `make it ${B.changes.map(c => amtWord(c) + c).join(", ")}` : "make it <change>";
    }
    case "check": return B.checkWhat === "link" ? `check ${link || "<link>"}` : "check it";
  }
  return "";
}
function problem() {
  const needLink = ["like", "remix", "swap"].includes(B.action) || (B.action === "check" && B.checkWhat === "link");
  if (needLink && songBusy) return t("Reading the song…");
  if (needLink && !B.link.trim()) return t("Paste a song link or pick a song file to continue");
  if (needLink && !isLink(B.link)) return t("That isn't a song link - copy it with the Share button on YouTube, Spotify, Apple Music, Deezer or SoundCloud");
  if ((B.action === "change" || (B.action === "check" && B.checkWhat === "last")) && !hasBeat()) return t("Make a beat first - then you can change or check it");
  if (B.action === "beat" && !B.genres.length) return t("Pick a genre");
  if (B.action === "remix" && !B.genres.length) return t("Pick a genre");
  if (B.action === "swap" && !B.instr.length) return t("Pick at least one instrument");
  if (B.action === "change" && !B.changes.length && !picked().length) return t("Everything stays as it is - pick what to change");
  return "";
}

// ---- what the person will get, in plain words (the studio's own English stays behind the scenes)
function summary() {
  const g = B.genres, bits = [];
  const extras = () => [...B.moods, ...B.instr, B.bpm ? B.bpm + " BPM" : "", B.key, B.len ? mmss(B.len) : "",
    B.hooks === null && !(B.len && tooLong()) ? "" : B.hooks && !tooLong() ? t("Hooks") + ": " + B.hooks : t("No hook"), B.early && B.hooks !== 0 && !tooLong() ? t("Hook early") : "", B.best ? t("Best quality") : ""].filter(Boolean);
  switch (B.action) {
    case "beat":
      if (!g.length) return "";
      bits.push(g.length > 1 ? t("{0} beats", g.length) + ": " + g.join(", ") : (B.n > 1 ? t("{0} beats", B.n) + ": " : t("1 beat") + ": ") + (styleOn() ? `${styleOn()} (${g[0]})` : g[0]));
      return [...bits, ...extras()].join(" · ");
    case "like": return t("A new beat in the style of the song") + (g[0] ? " · " + g[0] : "") + (B.follow ? " · " + t("Follow it closely") : "")
      + (B.best ? " · " + t("Best quality") : "");
    case "remix": return g.length ? t("The song's vocals on a new beat") + " · " + g.join(", ") + (g.length < 2 && B.instr.length ? " · " + B.instr.join(", ") : "") : "";
    case "swap": return B.instr.length ? t("Same song, new instruments") + " · " + B.instr.join(", ") : "";
    case "change": {
      const q = QUICK.find(([v]) => B.changes.includes(v));
      const small = () => B.changes.map(c => t((CHANGES.find(x => x[0] === c) || [c, c])[1])
        + (B.amt[c] ? " (" + t((AMTS.find(a => a[0] === B.amt[c]) || ["", ""])[1]).toLowerCase() + ")" : "")).join(", ");
      const P = picked(), names = l => l.map(r => t(partName(r))).join(", ");
      if (q) return t(q[1]);
      if (!P.length) return B.changes.length ? t("Your beat") + ": " + small() : "";
      const how = h => P.filter(r => B.parts[r].how === h), stay = MAIN_PARTS.filter(r => inBeat(r) && !P.includes(r));
      const snd = how("other").map(r => t(partName(r)) + (B.parts[r].id ? ` (${(partSounds(r).find(x => x.id === B.parts[r].id) || {}).name})` : "")).join(", ");
      return [stay.length && t("Stays: {0}", names(stay)), how("new").length && t("New: {0}", names(how("new"))), snd && t("Other sound: {0}", snd), small()].filter(Boolean).join(" · ");
    }
    case "check": return B.checkWhat === "link" ? t("The team checks the song") : t("The team checks your last beat");
  }
  return "";
}

// ---- pieces
const chip = (val, label, on, attr) => `<button class="chip ${on ? "on" : ""}" ${attr}="${esc(val)}" data-no-tr>${esc(label)}</button>`;
function genresField(max) {
  const gs = genreList(), beat = B.action === "beat";
  const lab = max > 1 ? t("Genres - up to {0} (one beat each)", max) : t("Genre");
  return `<div class="b-f"><div class="b-lab"><label>${lab}</label>${beat ? `<button class="ghost sm b-sur" id="b-surprise" title="${esc(t("Picks a genre your last beats didn't have and makes the beat"))}">
      <svg viewBox="0 0 24 24"><rect x="4" y="4" width="16" height="16" rx="4"/><path d="M9 9h.01M15 9h.01M12 12h.01M9 15h.01M15 15h.01"/></svg>${t("Surprise me")}</button>` : ""}</div>
    <div class="chips">${gs.map(g => `<button class="chip ${B.genres.includes(g) ? "on" : ""}" data-bg="${esc(g)}" data-no-tr title="${esc(sayOf(g))}">${esc(g)}</button>`).join("")}</div>${sayLine(B.genres)}</div>`;
}
// a picked mood that this one would cancel (chill and aggressive); happy and sad may meet: bittersweet
const moodAgainst = m => B.moods.find(x => x !== m && ((CAT && CAT.moods_apart && CAT.moods_apart[x]) || []).includes(m));
// one quiet line under the moods: what they do together, and what a genre makes of them
function moodSay() {
  if (B.action !== "beat") return "";
  const [a, b] = B.moods, g = styleOn() || (B.genres.length === 1 ? B.genres[0] : ""), guest = B.moods.find(m => ((CAT && CAT.moods_guest && CAT.moods_guest[g]) || []).includes(m));
  const up = ["happy", "uplifting"], low = ["sad", "emotional"], both = (up.includes(a) && low.includes(b)) || (low.includes(a) && up.includes(b));
  return guest ? t("{0} isn't quite at home in {1}, so you get the closest mood that is", guest, g) : both ? t("{0} and {1} together make a bittersweet beat", a, b)
    : t("Up to {0} moods. The first one leads, and the beat stays true to its genre", LIMITS.moods);
}
function moodsField(lbl) {
  const ms = (CAT && CAT.moods) || [];
  return ms.length ? `<div class="b-f"><label>${lbl || t("Mood (optional)")}</label><div class="chips small">${ms.map(m => { const x = moodAgainst(m), c = chip(m, m, B.moods.includes(m), "data-bm");
    return x ? c.replace("<button ", `<button style="opacity:.4" title="${esc(t("{0} and {1} pull a beat in opposite directions. For both, make two beats", x, m))}" `) : c; }).join("")}</div>${moodSay() ? `<p class="sub b-say">${esc(moodSay())}</p>` : ""}</div>` : "";
}
function instrField(max, required) {
  const sel = B.instr.map(i => `<span class="pick-pill" data-no-tr>${esc(i)}<button data-rm="${esc(i)}" title="${esc(t("Remove"))} - ${esc(i)}">×</button></span>`).join("");
  let panel = "";
  if (B.pickOpen && CAT) {
    const fams = CAT.instruments;
    const q = B.q.trim().toLowerCase();
    // the chosen genre(s) first: their own instruments (genre_instruments.py)
    const forG = [...new Set(B.genres.flatMap(g => (CAT.by_genre || {})[parentOf(g)] || []))];
    if (B.fam === "__genre" && !forG.length) B.fam = "";
    const feelOf = i => ((CAT.feel || {})[i] || "").split(" ");
    const items = (B.fam === "__genre" ? forG.map(i => ["", i]) : fams.filter(f => !B.fam || f.family === B.fam).flatMap(f => f.items.map(i => [f.family, i])))
      .filter(([, i]) => (!q || i.includes(q)) && (!B.feel || feelOf(i).includes(B.feel)));
    const genreTab = forG.length ? chip("__genre", t("For {0}", B.genres.join(" + ")), B.fam === "__genre", "data-fam") : "";
    const outside = i => B.genres.length && forG.length && !forG.includes(i);   // not this genre's own sound: shown, marked, his choice
    const iChip = i => outside(i)
      ? `<button class="chip ip-out ${B.instr.includes(i) ? "on" : ""}" data-bi="${esc(i)}" data-no-tr title="${esc(t("Outside {0} - your choice", B.genres.join(" + ")))}">${esc(i)}</button>`
      : chip(i, i, B.instr.includes(i), "data-bi");
    const feels = (window.IP_FEELS || []).map(([v, l]) => `<button class="chip ip-feel ${B.feel === v ? "on" : ""}" data-bfeel="${v}">${t(l)}</button>`).join("");
    panel = `<div class="pick-panel" data-pv-genre="${esc(parentOf(B.genres[0] || ""))}">
      <div class="pick-top"><input id="b-q" placeholder="${esc(t("Search instruments…"))}" value="${esc(B.q)}" spellcheck="false">
        <span class="sub">${t("Pick up to {0}", max)} · ${B.instr.length}/${max}</span></div>
      <div class="pick-listen"><span class="pick-hint">${t("Hover an instrument to hear it (keyboard: P)")}</span>${window.pvVolHTML ? pvVolHTML() : ""}</div>
      <div class="pick-fams">${genreTab}${chip("", t("All"), !B.fam, "data-fam")}${fams.map(f => chip(f.family, t(f.family), B.fam === f.family, "data-fam")).join("")}</div>
      <div class="pick-feels"><span class="sub">${t("Feel")}</span>${feels}</div>
      <div class="pick-grid">${items.map(([, i]) => iChip(i)).join("") || `<span class="sub">${t("Nothing matches - try another feel or family")}</span>`}</div>
    </div>`;
  }
  return `<div class="b-f"><label>${required ? t("Instruments") : t("Instruments (optional)")}</label>
    <div class="b-picks">${sel}<button class="ghost sm" id="b-pick" aria-expanded="${B.pickOpen}">${B.pickOpen ? t("Done") : "+ " + t("Choose instruments")}</button></div>${panel}</div>`;
}
// a song from this PC instead of a link (song_file.py): the app keeps a copy and gives it a link of its own
const SONG_EXT = [".mp3", ".wav", ".flac", ".m4a", ".ogg", ".aif", ".aiff"];
let songBusy = 0;                                                             // which upload is running (0 = none): only the newest one may answer
async function pickSong(f) {
  if (!f) return;
  if (!SONG_EXT.some(x => f.name.toLowerCase().endsWith(x))) return toast(t("That isn't a song file. Pick an MP3, WAV, FLAC, M4A, OGG or AIFF."));
  if (f.size > 200 * 1024 * 1024) return toast(t("That file is over 200 MB. Pick a smaller one."));
  const me = songBusy = Date.now() + Math.random();
  drawBuilder();
  let r = {};
  try { r = await (await fetch("/api/song/upload?fn=" + encodeURIComponent(f.name), {method: "POST", body: f})).json(); }
  catch (_) { r = {why: "No answer from Beat Lab. Try again."}; }
  if (songBusy !== me) return;
  songBusy = 0;
  if (r.ok) { B.link = r.link; B.song = r.title; } else toast(t(r.why || "No answer from Beat Lab. Try again."), 5200);
  drawBuilder();
  const go = document.querySelector(r.ok ? "#b-clear" : "#b-song");
  if (go) go.focus();
}
const linkField = () => {
  if (B.song || songBusy) return `<div class="b-f"><label>${t("Song")}</label>
  <div class="b-link ok b-songline" role="status"><span class="b-in b-songname" dir="auto" data-no-tr>${B.song && !songBusy ? "♪ " + esc(B.song) : esc(t("Reading the song…"))}</span>
    ${songBusy ? "" : `<button class="ghost sm" id="b-clear" title="${esc(t("Clear"))}" aria-label="${esc(t("Clear"))}">×</button><i class="b-link-st">✓</i>`}</div>
  <small class="sub">${t("The song stays on this PC. Only its name is looked up online, to find its genre.")}</small></div>`;
  const st = !B.link.trim() ? "" : isLink(B.link) ? "ok" : "bad";
  return `<div class="b-f"><label>${t("Song link (YouTube, Spotify, Apple Music, Deezer or SoundCloud)")}</label>
  <div class="b-link ${st}"><input id="b-link" class="b-in" aria-invalid="${st === "bad"}" placeholder="${esc(t("Paste a song link"))}" value="${esc(B.link)}" spellcheck="false" dir="ltr" autocomplete="off">
    <button class="ghost sm" id="b-paste">${t("Paste")}</button>${B.link ? `<button class="ghost sm" id="b-clear" title="${esc(t("Clear"))}">×</button>` : ""}
    <button class="ghost sm" id="b-song">${t("Use a song file")}</button><input type="file" id="b-songfile" class="hidden" accept="${SONG_EXT.join(",")},audio/*" aria-label="${esc(t("Use a song file"))}" tabindex="-1">
    <i class="b-link-st">${st === "ok" ? "✓" : st === "bad" ? "!" : ""}</i></div></div>`;
};
const toggle = (k, label, off) => `<label class="tg ${off ? "off" : ""}"><input type="checkbox" data-bt="${k}" ${B[k] && !off ? "checked" : ""} ${off ? "disabled" : ""}><span></span>${t(label)}</label>`;
function tempoKeyField() {
  return `<div class="b-f two">
    <div><label>${t("Tempo")}</label><div class="tempo"><button class="chip ${B.bpm ? "" : "on"}" id="b-bpm-auto">${t("Auto")}</button>
      <input type="range" id="b-bpm" min="60" max="180" step="1" value="${B.bpm || 140}" dir="ltr" ${B.bpm ? "" : "class='off'"}><b data-no-tr>${B.bpm ? B.bpm + " BPM" : ""}</b></div></div>
    <div><label>${t("Key")}</label><select id="b-key" class="b-in" data-no-tr><option value="">${esc(t("Auto"))}</option>
      ${NOTES.flatMap(n => [n + "m", n]).map(k => `<option ${k === B.key ? "selected" : ""}>${k}</option>`).join("")}</select></div></div>`;
}

function formField() {   // 26 Dec: what only the Mixer had - for this request alone
  const long_ = tooLong(), auto = mixerLength(), v = B.len || auto;
  return `<div class="b-f two b-form">
    <div><label>${t("Beat length")}</label><div class="tempo"><button class="chip ${B.len ? "" : "on"}" id="b-len-auto">${t("Auto")}</button>
      <input type="range" id="b-len" min="120" max="600" step="15" value="${v || 210}" dir="ltr" ${B.len ? "" : "class='off'"}><b data-no-tr>${v ? mmss(v) : ""}</b></div></div>
    <div><label>${t("Hooks")}</label><div class="chips">${[["", "Auto"], [0, "No hook"], [1, "1"], [2, "2"], [3, "3"], [4, "4"]].map(([h, l]) =>
      `<button class="chip ${(long_ ? h === 0 : h === (B.hooks ?? "")) ? "on" : ""}" data-bh="${h}" ${long_ ? "disabled" : ""}>${t(l)}</button>`).join("")}</div></div>
    ${long_ ? `<p class="sub mx-warn" role="status">⚠ ${t(MX_LONG_SAYS)}</p>` : ""}</div>`;
}

function drawBuilder() {
  const el = $("#builder"); if (!el) return;
  if (B.action === "change") loadParts();   // (first: the rows of the beat before are gone at once)
  let body = "";
  if (B.action === "beat") body = genresField(LIMITS.genresBeat) + stylesField()
      + (B.genres.length <= 1 ? `<div class="b-f"><label>${t("How many")}</label><div class="chips">${[1, 2, 3].map(n => chip(n, n, B.n === n, "data-bn")).join("")}</div></div>` : "")
      + moodsField() + instrField(LIMITS.instrBeat, false) + tempoKeyField() + formField()
      + `<div class="b-f toggles">${toggle("early", "Hook early", B.hooks === 0 || tooLong())}${toggle("best", "Best quality")}</div>`;
  if (B.action === "like") body = linkField() + genresField(1) + `<div class="b-f toggles">${toggle("follow", "Follow it closely")}${toggle("best", "Best quality")}</div>`
      + `<p class="sub b-tip">${t(B.follow ? "Follow it closely: the beat plays the song's chords and follows where its verses and hooks fall - the melody is always the studio's own"
                                          : "Uses the song's tempo, key and feel. Turn on Follow it closely to also use its chords and song layout")}</p>`;
  if (B.action === "remix") body = linkField() + genresField(LIMITS.genresRemix) + (B.genres.length <= 1 ? instrField(LIMITS.instrRemix, false) : "");
  if (B.action === "swap") body = linkField() + instrField(LIMITS.instrSwap, true) + moodsField();
  if (B.action === "change") body = !hasBeat() ? `<div class="b-f"><p class="sub">${t("Make a beat first - then you can change it here.")}</p></div>`
    : `<p class="sub b-tip b-which">${t("For")}: <b data-no-tr>${esc(niceName(changeTarget(), changeTarget().name))}</b>${changeTarget() === BEATS[0] ? ` <span>(${t("Your last beat")})</span>` : ""}
         ${BEATS.length > 1 ? `<button class="ghost sm" id="b-other">${t("Pick another beat")}</button>` : ""}</p>
       <div class="b-f"><label>${t("A new version")}</label><div class="chips">${QUICK.map(([v, l]) => `<button class="chip ${B.changes.includes(v) ? "on" : ""}" data-bc="${v}">${t(l)}</button>`).join("")}</div></div>
       ${partsField()}
       <div class="b-f"><label>${t("Or change something")}</label><div class="chips">${CHANGES.map(([v, l]) => `<button class="chip ${B.changes.includes(v) ? "on" : ""}" data-bc="${v}">${t(l)}</button>`).join("")}</div></div>
       ${B.changes.some(c => CHANGES.some(x => x[0] === c)) ? `<div class="b-f"><label>${t("How much?")}</label><div class="b-amts">${B.changes.filter(c => CHANGES.some(x => x[0] === c)).map(c =>
         `<div class="b-amt"><span>${t(CHANGES.find(x => x[0] === c)[1])}</span><div class="chips">${AMTS.map(([v, l]) => `<button class="chip sm ${(B.amt[c] || "") === v ? "on" : ""}" data-bamt="${esc(c)}|${v}">${t(l)}</button>`).join("")}</div></div>`).join("")}</div></div>` : ""}
       <div class="b-tip b-mx"><span class="sub">${t("Want exact control (volumes, instruments, a new melody)? Use the Mixer.")}</span>${changeTarget() && changeTarget().mixer ? `<button class="ghost sm" id="b-mx">${t("Open in the Mixer")}</button>` : ""}</div>`;
  if (B.action === "check") body = `<div class="b-f"><div class="chips">${[["last", "My last beat"], ["link", "A song"]].map(([v, l]) => `<button class="chip ${B.checkWhat === v ? "on" : ""}" data-bw="${v}">${t(l)}</button>`).join("")}</div></div>` + (B.checkWhat === "link" ? linkField() : "");
  const why = problem(), sum = summary();
  el.innerHTML = `<div class="b-head"><b>${t("What do you want to do?")}</b><span class="sub">${t("Pick it step by step - nothing to type")}</span><button class="link" id="b-words">${t("What the words mean")}</button></div>
    <div class="b-acts">${ACTIONS.map(([k, title, sub, ic]) => `<button class="b-act ${B.action === k ? "on" : ""}" data-ba="${k}">
      <svg viewBox="0 0 24 24"><path d="${ic}"/></svg><b>${t(title)}</b><small>${t(sub)}</small>${EXPERIMENTAL.includes(k) ? `<em class="b-exp">${t("Experimental")}</em>` : ""}</button>`).join("")}</div>
    ${EXPERIMENTAL.includes(B.action) ? `<p class="b-exp-note">${t("Experimental: results vary from song to song - new beats are the main event. Songs near the genre's tempo work best.")} ${t("The vocals and the song belong to their owners - ask them before you publish or sell it.")}</p>` : ""}
    ${CAT && CAT.card === false && ["like", "remix", "swap"].includes(B.action) ? `<p class="b-exp-note">${t("This PC has no NVIDIA card the Beat Lab can use, so taking the song apart takes longer: about 5 to 20 minutes in all. New beats don't need the card.")}</p>` : ""}
    <div class="b-body">${body}</div>
    <div class="b-foot"><div class="b-preview">${why ? `<span class="b-why">${esc(why)}</span>` : `<small>${t("You'll get")}</small><span class="b-sum" data-no-tr>${esc(sum)}</span>`}</div>
      <button class="go b-next" id="b-go" ${why || B.sending ? "disabled" : ""}><span>${t(BUSY ? "Queue it" : "Make it")}</span><svg viewBox="0 0 24 24"><path d="M5 12h13M13 6l6 6-6 6"/></svg></button></div>`;
  wireBuilder(el);
}

function setAction(a) {   // another task: only what it can use stays
  B.action = a; B.pickOpen = false;
  if (a !== "beat") B.genres = B.genres.filter(g => !tops()[g]);
  if (a === "like" && B.genres.length > 1) B.genres = B.genres.slice(0, 1);
  if (a === "swap") B.genres = [];
  B.instr = B.instr.slice(0, a === "swap" ? LIMITS.instrSwap : a === "remix" ? LIMITS.instrRemix : LIMITS.instrBeat);
}

// ---- 'Surprise me' (26 Dec): one click picks a genre the last beats didn't have and makes the beat (mood, sound, length: as picked)
const SENT_KEY = "lastGenres";   // asked for a moment ago: not in the library yet
function lastGenres() {
  let sent = []; try { sent = JSON.parse(localStorage.getItem(SENT_KEY)) || []; } catch (e) {}
  const made = BEATS.filter(b => b.genre).slice(0, 4).map(b => topFamily(b.genre) || b.parent || b.genre);
  return [...new Set([...sent, ...made])];
}
function noteSent(genres) { try { localStorage.setItem(SENT_KEY, JSON.stringify([...genres, ...(JSON.parse(localStorage.getItem(SENT_KEY)) || [])].slice(0, 4))); } catch (e) {} }
function surprisePick(pool, last, rnd = Math.random) {
  const fresh = pool.filter(g => !last.includes(g)), from = fresh.length ? fresh : pool.filter(g => g !== last[0]), list = from.length ? from : pool;
  return list[Math.floor(rnd() * list.length)];
}
async function surprise() {
  if (B.sending) return;
  B.sending = true;   // one click = one beat
  const g = surprisePick(genreList(), lastGenres());
  try {
    Object.assign(B, {genres: [g], style: "", n: 1});
    REQ_SAID[sentence()] = summary();
    if ((await run(sentence())) !== false) { noteSent([g]); resetBuilder(); toast(t("Your surprise: {0}", g), 4200); }
  } finally { drawBuilder(); setTimeout(() => { B.sending = false; drawBuilder(); }, 1500); }
}

function wireBuilder(el) {
  const redraw = () => drawBuilder();
  el.querySelectorAll("[data-ba]").forEach(b => b.onclick = () => {
    if (b.dataset.ba === B.action) return;
    setAction(b.dataset.ba); redraw();
  });
  const sur = el.querySelector("#b-surprise"); if (sur) sur.onclick = surprise;
  el.querySelector("#b-words").onclick = () => { show("guide"); if (window.guideTo) guideTo("words"); };
  el.querySelectorAll("[data-bh]").forEach(b => b.onclick = () => { B.hooks = b.dataset.bh === "" ? null : +b.dataset.bh; redraw(); });
  const len = el.querySelector("#b-len"), lenAuto = el.querySelector("#b-len-auto");
  if (len) {
    len.oninput = () => { B.len = +len.value; len.parentElement.querySelector("b").textContent = mmss(B.len); len.classList.remove("off"); lenAuto.classList.remove("on"); };
    len.onchange = redraw;   // let go: past 5:00 the hooks go, and the page says why
    lenAuto.onclick = () => { B.len = 0; redraw(); };
  }
  el.querySelectorAll("[data-bg]").forEach(b => b.onclick = () => {
    const g = b.dataset.bg, max = B.action === "like" ? 1 : B.action === "remix" ? LIMITS.genresRemix : LIMITS.genresBeat;
    if (B.genres.includes(g)) B.genres = B.genres.filter(x => x !== g);
    else if (max === 1) B.genres = [g];
    else if (B.genres.length >= max) return toast(t("You can pick up to {0}", max));
    else B.genres.push(g);
    if (B.genres.length > 1) B.n = 1;
    redraw();
  });
  el.querySelectorAll("[data-bs]").forEach(b => b.onclick = () => { B.style = B.style === b.dataset.bs ? "" : b.dataset.bs; redraw(); });
  el.querySelectorAll("[data-bn]").forEach(b => b.onclick = () => { B.n = +b.dataset.bn; redraw(); });
  el.querySelectorAll("[data-bm]").forEach(b => b.onclick = () => {
    const m = b.dataset.bm;
    if (B.moods.includes(m)) B.moods = B.moods.filter(x => x !== m);
    else if (moodAgainst(m)) return toast(t("{0} and {1} pull a beat in opposite directions. For both, make two beats", moodAgainst(m), m));
    else if (B.moods.length >= LIMITS.moods) return toast(t("You can pick up to {0}", LIMITS.moods));
    else B.moods.push(m);
    redraw();
  });
  const maxI = B.action === "swap" ? LIMITS.instrSwap : B.action === "remix" ? LIMITS.instrRemix : LIMITS.instrBeat;
  el.querySelectorAll("[data-bi]").forEach(b => b.onclick = () => {
    const i = b.dataset.bi;
    if (B.instr.includes(i)) B.instr = B.instr.filter(x => x !== i);
    else if (B.instr.length >= maxI) return toast(t("You can pick up to {0}", maxI));
    else B.instr.push(i);
    redraw();
  });
  el.querySelectorAll("[data-rm]").forEach(b => b.onclick = () => { B.instr = B.instr.filter(x => x !== b.dataset.rm); redraw(); });
  el.querySelectorAll("[data-fam]").forEach(b => b.onclick = () => { B.fam = b.dataset.fam; redraw(); });
  el.querySelectorAll("[data-bfeel]").forEach(b => b.onclick = () => { B.feel = B.feel === b.dataset.bfeel ? "" : b.dataset.bfeel; redraw(); });
  el.querySelectorAll("[data-bc]").forEach(b => b.onclick = () => {
    const c = b.dataset.bc, opp = {darker: "brighter", brighter: "darker", "more bass": "less bass", "less bass": "more bass", louder: "quieter", quieter: "louder"}[c];
    const quick = QUICK.some(([v]) => v === c);   // a new version and small changes don't mix
    B.changes = B.changes.includes(c) ? B.changes.filter(x => x !== c)
      : quick ? [c] : [...B.changes.filter(x => x !== opp && !QUICK.some(([v]) => v === x)), c];
    if (!B.changes.includes(c)) delete B.amt[c];
    if (opp) delete B.amt[opp];
    if (quick) B.parts = {};
    redraw();
  });
  el.querySelectorAll("[data-bp]").forEach(b => b.onclick = () => {
    const [r, how] = b.dataset.bp.split("|");
    if (how) B.parts[r] = {how, id: ""}; else delete B.parts[r];
    B.changes = B.changes.filter(c => !QUICK.some(([v]) => v === c));   // (another take is a whole new beat)
    redraw();
  });
  el.querySelectorAll("[data-bpid]").forEach(b => b.onclick = () => { const [r, id] = b.dataset.bpid.split("|"); B.parts[r] = {how: "other", id}; redraw(); });
  const more = el.querySelector("[data-bmore]"); if (more) more.onclick = () => { B.more = !B.more; if (!B.more) MORE_PARTS.forEach(r => delete B.parts[r]); redraw(); };
  el.querySelectorAll("[data-bamt]").forEach(b => b.onclick = () => {   // how much of one change (22 Dec: was data-bm - it took over the Mood chips' clicks)
    const [c, v] = b.dataset.bamt.split("|"); if (v) B.amt[c] = v; else delete B.amt[c]; redraw();
  });
  const oth = el.querySelector("#b-other"); if (oth) oth.onclick = () => whichBeat(t("Change my last beat"), "", BEATS[0].name, null, b => { B.target = b.name; drawBuilder(); const o = $("#b-other"); if (o) o.focus(); });
  const bmx = el.querySelector("#b-mx"); if (bmx) bmx.onclick = () => { const b_ = changeTarget(); if (b_ && window.mxOpen) mxOpen(b_.name); };
  el.querySelectorAll("[data-bw]").forEach(b => b.onclick = () => { B.checkWhat = b.dataset.bw; redraw(); });
  el.querySelectorAll("[data-bt]").forEach(i => i.onchange = () => { B[i.dataset.bt] = i.checked; redraw(); });
  const pick = el.querySelector("#b-pick");
  if (pick) pick.onclick = async () => { B.pickOpen = !B.pickOpen; if (B.pickOpen) { await loadCatalog(); B.fam = B.genres.length ? "__genre" : ""; } redraw(); if (B.pickOpen) { const q = $("#b-q"); if (q) q.focus(); } };
  const q = el.querySelector("#b-q");
  if (q) q.oninput = () => { B.q = q.value; const pos = q.selectionStart; redraw(); const q2 = $("#b-q"); q2.focus(); q2.setSelectionRange(pos, pos); };
  const link = el.querySelector("#b-link");
  if (link) link.oninput = () => { B.link = link.value; const pos = link.selectionStart; redraw(); const l2 = $("#b-link"); l2.focus(); l2.setSelectionRange(pos, pos); };
  const paste = el.querySelector("#b-paste");
  if (paste) paste.onclick = async () => {
    try { const v = (await navigator.clipboard.readText() || "").trim(); if (!v) return toast(t("Nothing copied yet - copy the song's link first")); B.link = v; redraw(); }
    catch (e) { const l2 = $("#b-link"); if (l2) l2.focus(); toast(t("Press Ctrl+V to paste the link")); }
  };
  const clr = el.querySelector("#b-clear");
  if (clr) clr.onclick = () => { B.link = ""; B.song = ""; redraw(); };
  const sb = el.querySelector("#b-song"), sf = el.querySelector("#b-songfile");
  if (sb && sf) { sb.onclick = () => sf.click(); sf.onchange = () => pickSong(sf.files[0]); }
  const drop = el.querySelector(".b-link");
  if (drop) {
    drop.ondragover = e => { e.preventDefault(); drop.classList.add("drag"); };
    drop.ondragleave = () => drop.classList.remove("drag");
    drop.ondrop = e => { e.preventDefault(); drop.classList.remove("drag"); pickSong(e.dataTransfer.files[0]); };
  }
  const bpm = el.querySelector("#b-bpm");
  if (bpm) bpm.oninput = () => { B.bpm = +bpm.value; el.querySelector(".tempo b").textContent = B.bpm + " BPM"; bpm.classList.remove("off");
    el.querySelector("#b-bpm-auto").classList.remove("on");
    const sum_ = el.querySelector(".b-sum"); if (sum_) sum_.textContent = summary(); };   // 19 Dec: was '.b-preview code' (gone) - a JS error on every move
  const auto = el.querySelector("#b-bpm-auto");
  if (auto) auto.onclick = () => { B.bpm = 0; redraw(); };
  const key = el.querySelector("#b-key");
  if (key) key.onchange = () => { B.key = key.value; redraw(); };
  el.querySelector("#b-go").onclick = async () => {
    if (problem() || B.sending) return;
    B.sending = true; redraw();   // one click = one request (a double click never makes two)
    let sent = false;
    try {
      const txt = sentence();
      REQ_SAID[txt] = summary();   // what the queue and the progress card show for it
      if (B.action === "change" && txt.startsWith("mixer edit ")) {
        sent = (await run(txt, "mod")) !== false;
        if (sent) toast(t("Making the new version - it will appear in your library"), 4200);
      } else if (B.action === "change") { runMod(summary(), txt, changeTarget()); sent = true; }   // the beat named above
      else { sent = (await run(txt)) !== false; if (sent && B.action === "beat") noteSent(B.genres); }
    } finally {
      if (sent) { resetBuilder(); drawBuilder(); }   // MooNxShaDoOW 19 Dec: once it's made / queued, the choices and the link go back to blank
      setTimeout(() => { B.sending = false; drawBuilder(); }, 1500);
    }
  };
}

// a fresh page for the next request (MooNxShaDoOW 19 Dec): EVERYTHING back to its default - the mode too - so the next
// one is just 'pick a mode, pick a genre, queue it'
function resetBuilder() {
  Object.assign(B, {action: "beat", genres: [], style: "", n: 1, moods: [], instr: [], bpm: 0, key: "", early: false, best: false, follow: false,
                    link: "", song: "", changes: [], amt: {}, target: "", checkWhat: "last", fam: "", feel: "", q: "", pickOpen: false, len: 0, hooks: null,
                    parts: {}, more: false, info: null, infoFor: ""});
}

// the builder IS the Create page: always open (19 Dec - the typing box is gone)
async function openBuilder(action) {
  if (action) { B.action = action; B.pickOpen = action === "swap"; }
  drawBuilder();             // drawn at once with the built-in genre list...
  await loadCatalog();       // ...then again with the studio's catalog (moods, instruments)
  if (!MIXCFG) { const d = await api("/api/mixer/genre?g=trap"); if (d && d.ok) MIXCFG = d.settings; }   // a length set there: Auto follows it
  drawBuilder();
}
window.openBuilder = openBuilder;
window.drawBuilder = drawBuilder;
document.addEventListener("DOMContentLoaded", () => openBuilder());   // once every file is there: the 5:00 rule is the Mixer's
