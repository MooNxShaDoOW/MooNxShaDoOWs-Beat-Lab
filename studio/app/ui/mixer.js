// MooNxShaDoOW's Beat Lab - THE MIXER (v1.0, 18 Dec: "advanced customisation for experts").
// Two tabs: "Genre settings" - the user's own instruments (never / less / normal / more / always), volumes and beat rules
// for every genre (ours stay the default, "Restore our defaults" brings them back) - and "Edit a beat" - re-play one
// beat with other volumes, other instruments or a new melody for one part (saved as a NEW beat, <name>_mix).
"use strict";
const MX = {tab: "genre", genre: "all", pre: null, naming: false, cfg: null, defs: null, ch: null, genres: [], styles: {}, tops: {}, beat: "", info: null, ed: null, q: "", saveT: null, sure: "", pk: "", pkFam: "", pkFeel: "", pkQ: ""};
const MX_ROLES = [["chords", "Chords"], ["lead", "Lead melody"], ["counter", "Counter melody"], ["pad", "Pad"], ["double", "Layer"],
  ["arp", "Arp"], ["bass", "Bass"], ["kit", "Drum kit"], ["808", "808"]];
// 20 Dec: his own drum sounds (made in My sounds) - one row per drum part he has a sound for
const MX_DRUMS = [["kick", "Your kick"], ["snare", "Your snare"], ["clap", "Your clap"], ["hat", "Your hi-hat"], ["ohat", "Your open hat"], ["rim", "Your rim"]];
const MX_DRUM_IDS = MX_DRUMS.map(x => x[0]);
const MX_PARTS = [["chords", "Chords"], ["lead", "Lead melody"], ["counter", "Counter melody"], ["pad", "Pad"], ["double", "Layer"],
  ["arp", "Arp"], ["bass", "Bass"], ["kick", "Kick"], ["snare", "Snare & clap"], ["hats", "Hi-hats"], ["perc", "Percussion"], ["crash", "Cymbals"]];
const MX_W = [[1, "Normal"], [2, "More"], [100, "Always"], [0, "Never"], [0.5, "Less"]];   // a click moves to the next
const ONOFF = [["on", "On"], ["off", "Off"]];
const MX_LVL = [["off", "Off"], ["less", "Less"], ["normal", "Normal"], ["more", "More"]];
// 'Sound & feel' (19 Dec: "more control so anyone can make it his taste") - [key, label, what it does, choices]
const MX_FEEL = [
  ["Producer character", [
    ["character", "Producer character", "Leans the studio's own choices one way, inside what each genre allows: fewer or more parts and notes, harder drums, older sounds. What you set yourself always wins", [["minimal", "Minimal"], ["hard", "Hard"], ["melodic", "Melodic"], ["oldschool", "Old-school"], ["off", "Off"]]]]],
  ["Kind of pop", [
    ["pop_kind", "Kind of pop", "Pop isn't one sound: each kind has its own tempo, drums, bass and instruments. Default = the kinds take turns", [["disco", "Disco"], ["electro", "Electro"], ["band", "Band"], ["piano", "Slow piano"], ["acoustic", "Acoustic"], ["tropical", "Tropical"]]]]],
  ["Harmony & melody", [
    ["scale", "Scale (mood)", "The scale the chords and melodies use - minor is dark, major is bright, phrygian is the darkest", [["minor", "Minor"], ["major", "Major"], ["harmonic", "Harmonic minor"], ["phrygian", "Phrygian (dark)"], ["dorian", "Dorian"]]],
    ["chords", "Chords", "Simple three-note chords, or richer 7th / 9th chords (smoother, jazzier)", [["simple", "Simple"], ["7ths", "7ths"], ["9ths", "9ths"]]],
    ["melody", "Melody", "How many notes the melodies play - sparse leaves room for a voice", [["sparse", "Sparse"], ["normal", "Normal"], ["busy", "Busy"]]],
    ["voice", "Room for a voice", "How much of every phrase the melody leaves empty for a singer or rapper. Off = an instrumental, the melody plays all the way", MX_LVL]]],
  ["Groove & drums", [
    ["swing", "Swing", "Straight 16ths, or a laid-back shuffle (boom bap / lo-fi feel)", [["none", "None"], ["light", "Light"], ["heavy", "Heavy"]]],
    ["drums", "Drum moments", "The fills and switch-ups the producer adds - strict keeps the loop steady", [["strict", "Strict"], ["normal", "Normal"], ["wild", "Wild"]]],
    ["punch", "Drum punch", "How hard the kick and snare hit", [["soft", "Soft"], ["normal", "Normal"], ["hard", "Hard"]]],
    ["player", "Human feel", "How the Session Player plays every instrument: Natural = each genre's own feel (on the grid in drill and trap, laid back in boom bap and lo-fi); Tight = closer to the grid and more even; Loose = more laid back, more human push and pull", [["tight", "Tight"], ["natural", "Natural"], ["loose", "Loose"]]],
    ["drum_variety", "Drum variety", "How different the drums sound: each beat tunes and colours its kit its own way, and no two hits are exactly alike. Same = the kit exactly as it is", [["same", "Same"], ["normal", "Normal"], ["wide", "Wide"]]],
    ["keeper", "Timekeeper", "What keeps the time in every beat: the hi-hat, a shaker, a brush, a soft tambourine or fingers on wood. Default = every beat picks its own", [["hat", "Hi-hat"], ["shaker", "Shaker"], ["brush", "Brush"], ["tamb", "Tambourine"], ["finger", "Fingers"]]],
    ["hat_rolls", "Hi-hat rolls", "Fast hi-hat rolls in some bars (trap / drill)", ONOFF],
    ["skips", "Beat skips", "The drums and 808 cut out for half a bar now and then (plugg style)", ONOFF],
    ["hook_drop", "Drop before the hook", "Drums and bass stop for a moment right before each hook, then it hits", ONOFF],
    ["slides", "808 slides", "How often the 808 glides into the next note", [["none", "None"], ["few", "Few"], ["many", "Many"]]],
    ["drive", "808 drive", "Clean or distorted 808 - dirty reads better on phones", [["clean", "Clean"], ["normal", "Normal"], ["dirty", "Dirty"]]]]],
  ["Sound", [
    ["tone", "Tone", "The colour of every instrument - dark, warm or bright", [["dark", "Dark"], ["warm", "Warm"], ["bright", "Bright"]]],
    ["space", "Space (reverb)", "How much room the instruments sit in", [["dry", "Dry"], ["normal", "Normal"], ["big", "Big"]]],
    ["width", "Stereo width", "How wide the melodies spread left and right (drums and bass stay centred)", [["narrow", "Narrow"], ["normal", "Normal"], ["wide", "Wide"]]],
    ["vinyl", "Vinyl & tape", "Vinyl crackle and tape hiss under the beat", [["off", "Off"], ["light", "Light"], ["heavy", "Heavy"]]],
    ["dj", "DJ touches", "Risers, impacts and builds into the hooks", ONOFF]]],
  // 20 Dec: the extras the studio used to add on its own - each one his choice now (▶ plays an example)
  ["Extras", [
    ["chops", "Vocal chops", "Short chopped 'aah' voice hits in the hooks, used like percussion (Memphis phonk). Off unless you turn them on", MX_LVL],
    ["scratch", "DJ scratches", "A record scratch at the end of some phrases (g-funk, boom bap, phonk)", MX_LVL],
    ["cowbell", "Cowbell ticks", "Small cowbell hits riding with the hi-hats (phonk)", MX_LVL],
    ["groove", "Groove percussion", "Rim and hand-percussion hits answering the kick and snare (trap, r&b, plugg, phonk, g-funk)", MX_LVL]]],
];
// 22 Dec: each melodic instrument's own tone / touch / note length (Default = the studio varies them every beat)
const MX_SND_TONE = [["dark", "Dark"], ["warm", "Warm"], ["soft", "Soft"], ["bright", "Bright"]];
const MX_SND_TOUCH = [["punchy", "Punchy"], ["normal", "Normal"], ["soft", "Soft"]];
const MX_SND_NOTES = [["short", "Short"], ["normal", "Normal"], ["long", "Long"]];
const MX_SND_PARTS = [["chords", "Chords"], ["lead", "Lead melody"], ["counter", "Counter melody"], ["pad", "Pad"]];
MX_SND_PARTS.forEach(([p, l]) => MX_FEEL.push([l, [
  ["tone_" + p, "Tone", "This instrument's colour - dark, warm, soft or bright", MX_SND_TONE],
  ["touch_" + p, "Touch", "How its notes start - punchy hits or soft swells", MX_SND_TOUCH],
  ["notes_" + p, "Note length", "How long its notes ring - short and tight, or long and smooth", MX_SND_NOTES]]]));
const MX_EXTRAS = ["chops", "scratch", "cowbell", "groove"];
const MX_EXTRA_EDIT = [["chops", "Vocal chops"], ["scratch", "DJ scratches"], ["cowbell", "Cowbell ticks"]];
const MX_ALL_DEFAULTS = {hooks: [2, 3], verse_bars: [8, 16], length: 210, bpm: null, intro: "on", outro: "on", bridge: "sometimes"};   // 'All genres'
const MX_KEYS = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"].flatMap(k => [k + "m", k]);
const MX_HOOKS_UNTIL = 300, MX_LONG_SAYS = "Over 5:00 a beat plays without hooks - hooks don't work in a beat this long.";   // the same number as HOOKS_UNTIL in story.py
const mxL = (s, ...a) => (window.t ? t(s, ...a) : s.replace(/\{(\d)\}/g, (m, i) => a[i]));
const mxPart = p => (MX_PARTS.find(x => x[0] === p) || [p, p])[1];
const mxKind = role => role === "kit" ? "kit" : role === "808" ? "808" : role === "bass" ? "bass" : MX_DRUM_IDS.includes(role) ? "drum" : "inst";
const mxChoices = role => MX_DRUM_IDS.includes(role) ? (((MX.ch || {}).drums || {})[role] || [])
  : role === "808" ? [...((MX.ch || {})["808"] || []), ...((MX.ch || {}).my808 || [])]
  : (MX.ch || {})[role === "kit" ? "kit" : role === "bass" ? "bass" : "melodic"] || [];
const mxMine = id => String(id).startsWith("my_");
const mxAddW = id => mxMine(id) ? 100 : 2;   // his own sound: Always (he made it to hear it); a studio sound: More
const mxName = (role, id) => (mxChoices(role).find(c => c.id === id) || {name: String(id).replace(/_/g, " ")}).name;
const mxDb = v => (v > 0 ? "+" : "") + (+v).toFixed(v % 1 ? 1 : 0) + " dB";
const mxWLabel = w => (MX_W.find(x => x[0] === w) || [w, w >= 100 ? "Always" : w > 1 ? "More" : w <= 0 ? "Never" : w < 1 ? "Less" : "Normal"])[1];

function mxTarget(g = MX.genre) {   // the settings being edited: "all", one genre or one style (house stands with the styles in the file: older releases know only genres)
  const c = MX.cfg || (MX.cfg = {genres: {}});
  c.genres = c.genres || {};
  if (g === "all") return c.all = c.all || {};
  const box = Object.values(MX.styles || {}).some(l => l.some(s => s.name === g)) ? (c.styles = c.styles || {}) : c.genres;
  return box[g] = box[g] || {};
}
// a style's page: which genre it is made as (deep house: pop), whose page it stands under (house), and that page's styles
const mxParent = g => Object.keys(MX.styles || {}).find(k => MX.styles[k].some(s => s.name === g)) || (g === "all" ? "" : g);
const mxTop = g => Object.keys(MX.tops || {}).find(k => g === k || g.endsWith(" " + k)) || mxParent(g) || "all";
const mxStyles = top => ((MX.styles || {})[mxParent(top)] || []).map(s => s.name).filter(n => n !== top && mxTop(n) === top);
const mxSet = g => Object.keys(((MX.cfg.genres || {})[g]) || ((MX.cfg.styles || {})[g]) || {}).length > 0;   // something is set there
const mxPages = () => ["all", ...[...(MX.genres || []), ...Object.keys(MX.tops || {})].flatMap(g => [g, ...mxStyles(g)])];

function mxOpen(beat) {
  if (beat) { MX.tab = "beat"; MX.beat = beat; MX.info = null; }
  if (typeof show === "function") show("mixer");   // show() loads the Mixer
}
async function mxLoad() {
  await mxFlush();   // a change made a moment ago is saved first: the reload below would replace it
  const g = MX.genre === "all" ? "trap" : MX.genre;
  const d = await api(`/api/mixer/genre?g=${encodeURIComponent(g)}`);
  if (!d.ok) { $("#mx").innerHTML = `<p class="sub">${esc(d.why ? mxL(d.why) : mxL("The studio is still starting - try again in a moment."))}</p>`; setTimeout(() => { if (CUR_VIEW === "mixer") mxLoad(); }, 1500); return; }
  MX.cfg = d.settings || {genres: {}}; MX.defs = d.defaults; MX.ch = d.choices; MX.genres = d.genres || []; MX.styles = d.styles || {}; MX.tops = d.tops || {};
  const pr = await api("/api/mixer/presets");
  MX.pre = pr && pr.ok ? pr : null;
  if (MX.tab === "beat" && MX.beat && !MX.info) await mxLoadBeat(MX.beat);
  mxDraw();
}
async function mxLoadBeat(name) {
  MX.beat = name; MX.info = await api(`/api/mixer/beat?f=${encodeURIComponent(name)}`);
  MX.ed = {volume: {}, mute: null, inst: {}, kit: "", "808": "", reroll: [], drums: {}, extras: {}, sound: {}};
}

// ---------------------------------------------------------------- drawing
function mxDraw() {
  const el = $("#mx"); if (!el) return;
  const tabs = `<div class="mx-tabs">${[["genre", "Genre settings"], ["beat", "Edit a beat"], ["sounds", "My sounds"]].map(([k, l]) =>
    `<button class="chip ${MX.tab === k ? "on" : ""}" data-mxtab="${k}">${mxL(l)}</button>`).join("")}<span class="mx-sp"></span>${window.pvVolHTML ? pvVolHTML() : ""}</div>`;
  if (MX.tab === "sounds" && !MS.list && !MS.loading) { MS.loading = true; msLoad().then(() => { MS.loading = false; mxDraw(); }); }
  el.innerHTML = tabs + (MX.tab === "genre" ? mxGenreHTML() : MX.tab === "sounds" ? msHTML() : mxBeatHTML());
  mxWire(el);
  if (MX.tab === "sounds") msWire(el);
}

// 19 Dec: the categorized picker for + Add (families, feel, search, hover to hear it in this genre). A sound outside the
// genre's own list is marked - it's the user's choice, and the producer's review says how far it moves the beat.
function mxPickHTML(role, left, defs) {
  const own = new Set(defs ? (defs.own || Object.values(defs.inst || {}).flat()) : []);
  const fams = [...new Set(left.map(c => c.fam || "Yours"))];
  const order = window.IP_FAMS || [];
  fams.sort((a, b) => (order.indexOf(a) + 1 || 99) - (order.indexOf(b) + 1 || 99));
  const ownTab = defs && left.some(c => own.has(c.id));
  if (MX.pkFam === "__genre" && !ownTab) MX.pkFam = "";
  const q = MX.pkQ.trim().toLowerCase();
  const items = left.filter(c => (!MX.pkFam || (MX.pkFam === "__genre" ? own.has(c.id) : (c.fam || "Yours") === MX.pkFam))
    && (!MX.pkFeel || String(c.feel || "").split(" ").includes(MX.pkFeel)) && (!q || c.name.toLowerCase().includes(q)));
  const fchip = (v, l, on) => `<button class="chip ${on ? "on" : ""}" data-mxpkfam="${esc(v)}">${l}</button>`;
  const feels = (window.IP_FEELS || []).map(([v, l]) => `<button class="chip ip-feel ${MX.pkFeel === v ? "on" : ""}" data-mxpkfeel="${v}">${mxL(l)}</button>`).join("");
  const g = MX.genre === "all" ? "" : MX.genre;
  return `<div class="pick-panel mx-ipick" data-pv-genre="${esc(mxParent(MX.genre))}">
    <div class="pick-top"><input id="mx-pk-q" placeholder="${esc(mxL("Search instruments…"))}" value="${esc(MX.pkQ)}" spellcheck="false">
      <span class="sub">${esc(mxL("Hover an instrument to hear it (keyboard: P)"))}</span></div>
    <div class="pick-fams">${ownTab ? fchip("__genre", esc(mxL("For {0}", g)), MX.pkFam === "__genre") : ""}${fchip("", esc(mxL("All")), !MX.pkFam)}${fams.map(f => fchip(f, esc(mxL(f)), MX.pkFam === f)).join("")}</div>
    <div class="pick-feels"><span class="sub">${mxL("Feel")}</span>${feels}</div>
    <div class="pick-grid">${items.map(c => {
      const out = defs && !own.has(c.id);
      return `<button class="chip ${out ? "ip-out" : ""}" data-mxpick="${esc(role)}|${esc(c.id)}" data-pv-kind="inst" data-pv-name="${esc(c.id)}" data-no-tr${out ? ` title="${esc(mxL("Outside {0} - your choice", g))}"` : ""}>${esc(c.name)}</button>`;
    }).join("") || `<span class="sub">${mxL("Nothing matches - try another feel or family")}</span>`}</div></div>`;
}

function mxGenreHTML() {
  const T = mxTarget(), inst = T.inst || {}, vol = T.volume || {}, mute = T.mute || [], R = T.rules || {};
  const defs = MX.genre === "all" ? null : MX.defs;
  // two rows: the genres (house is one of them), then the open genre's styles - its first chip is the genre itself
  const top = mxTop(MX.genre), kids = mxStyles(top), isStyle = top !== MX.genre;
  const chip = (g, on, dot) => `<button class="chip ${on ? "on" : ""}" data-mxg="${esc(g)}" data-no-tr>${g === "all" ? mxL("All genres") : esc(g)}${dot ? '<i class="mx-dot" title="changed"></i>' : ""}</button>`;
  const pop = MX.tops[MX.genre];   // what house followed before it had a page of its own
  const gsel = `<div class="mx-genres">${["all", ...MX.genres, ...Object.keys(MX.tops)].map(g => chip(g, top === g, g !== "all" && [g, ...mxStyles(g)].some(mxSet))).join("")}</div>
    ${kids.length ? `<div class="mx-genres mx-styles" role="group" aria-label="${esc(mxL("Style (optional)"))}">${[top, ...kids].map(g => chip(g, MX.genre === g, mxSet(g)).replace("data-mxg", "data-mxst data-mxg")).join("")}</div>` : ""}
    <p class="sub mx-lead">${MX.genre === "all" ? mxL("These apply to every genre. A genre's own settings win over them.") : isStyle ? mxL("Your settings for {0}. What you don't change here follows {1}.", MX.genre, top) : mxL("Your settings for {0}. Anything you don't change stays the studio's default.", MX.genre)}</p>
    ${pop && mxSet(pop) && !mxSet(MX.genre) ? `<p class="sub mx-lead">${mxL("House has its own page now: your {0} settings no longer reach it.", pop)} <button class="ghost sm" data-mxcopy="${esc(pop)}">${mxL("Copy them here")}</button></p>` : ""}`;
  // instruments
  const myDrums = (MX.ch || {}).drums || {};
  const roles = [...MX_ROLES, ...MX_DRUMS.filter(([r]) => (myDrums[r] || []).length || Object.keys(inst[r] || {}).length)];
  const rows = roles.map(([role, label]) => {
    const w = inst[role] || {};
    const mine = Object.keys(w);
    const ours = defs ? ((defs.inst || {})[role] || []) : [];
    const ids = [...new Set([...ours, ...mine])].filter(id => mxChoices(role).some(c => c.id === id) || mine.includes(id));
    const chips = ids.map(id => {
      const wt = w[id] ?? 1, lab = mxWLabel(wt);
      const x_ = mine.includes(id), un = esc(mxL(ours.includes(id) ? "Back to default" : "Remove"));   // the x is a button of its own, lying on the chip
      return `<span class="mx-icw"><button class="chip mx-ic w${String(wt).replace(".", "_")} ${x_ ? "has-x" : ""}" data-mxi="${esc(role)}|${esc(id)}" data-pv-kind="${mxKind(role)}" data-pv-name="${esc(id)}" title="${esc(mxL("Click: Normal → More → Always → Never → Less"))}" data-no-tr>
        ${esc(mxName(role, id))}${ours.includes(id) ? "" : '<i class="mx-add-mark">+</i>'}${wt !== 1 ? `<em>${esc(mxL(lab))}</em>` : ""}</button>${x_ ? `<button class="mx-x" data-mxx="${esc(role)}|${esc(id)}" title="${un}" aria-label="${un} - ${esc(mxName(role, id))}">×</button>` : ""}</span>`;
    }).join("");
    const left = mxChoices(role).filter(c => !ids.includes(c.id));
    const melodic = mxKind(role) === "inst";
    const add = !left.length ? "" : melodic
      ? `<button class="chip mx-addbtn ${MX.pk === role ? "on" : ""}" data-mxpk="${esc(role)}">${MX.pk === role ? mxL("Done") : "+ " + esc(mxL("Add"))}</button>`
      : `<select class="mx-sel" data-mxadd="${esc(role)}"><option value="">+ ${esc(mxL("Add"))}…</option>${left.map(c => `<option value="${esc(c.id)}">${esc(c.name)}${c.mine ? " · " + esc(mxL("yours")) : ""}</option>`).join("")}</select>`;
    const none_ = mxKind(role) === "drum" ? mxL("The kit's own") : mxL("The genre's own sounds");
    return `<div class="mx-row"><label>${mxL(label)}</label><div class="mx-chips">${chips || `<span class="sub">${none_}</span>`}${add}</div></div>`
      + (melodic && MX.pk === role && left.length ? mxPickHTML(role, left, defs) : "");
  }).join("");
  // volumes
  const vols = MX_PARTS.map(([p, l]) => mxVolRow(p, l, vol[p] ?? 0, mute.includes(p), "g")).join("")
    + (MX_PARTS.filter(([p]) => !mute.includes(p)).length <= 2 ? `<p class="sub mx-warn" role="status">⚠ ${mxL("Nearly everything is muted: new beats will be almost empty.")}</p>` : "");
  // beat rules - every 'Default' says what it is (the studio's built-in taste, the same for everyone)
  const over = isStyle ? [MX.cfg.all || {}, ((MX.cfg.genres || {})[top]) || ((MX.cfg.styles || {})[top]) || {}] : [];   // on a style's page 'Default' is what it follows
  const D = {...((defs && defs.rules) || MX_ALL_DEFAULTS)};
  over.forEach(o => Object.entries(o.rules || {}).forEach(([k, v]) => { D[k] = v === true ? "on" : v === false ? "off" : k === "bpm" && !Array.isArray(v) ? [v, v] : v; }));
  const rng = v => Array.isArray(v) ? (v[0] === v[1] ? `${v[0]}` : `${v[0]}–${v[1]}`) : String(v);
  const dTxt = {
    hooks: rng(D.hooks || [2, 3]),
    verse_bars: mxL("{0} bars", rng(D.verse_bars || [8, 16])),
    intro: mxL(D.intro === "on" ? "On" : "Off"), outro: mxL(D.outro === "on" ? "On" : "Off"),
    bridge: mxL(D.bridge === "sometimes" ? "Sometimes" : D.bridge === "on" ? "On" : "Off"),
  };
  const dflBtn = (k, on, extra) => `<button class="chip mx-dfl ${on ? "on" : ""}" data-mxr="${k}|">${mxL("Default")}<small>${esc(extra)}</small></button>`;
  const seg = (k, opts) => `<div class="mx-seg">${dflBtn(k, R[k] === undefined, dTxt[k])}${opts.map(([v, l]) =>
    `<button class="chip ${String(R[k] ?? "") === String(v) ? "on" : ""}" data-mxr="${k}|${v}">${mxL(l)}</button>`).join("")}</div>`;
  const len = R.length || D.length || 210;
  const bpm = Array.isArray(R.bpm) ? R.bpm : (R.bpm ? [R.bpm, R.bpm] : null);
  const dBpm = D.bpm ? rng(D.bpm) : mxL("each genre's own");
  const noHooks = len > MX_HOOKS_UNTIL;   // a long beat: hooks are off, whatever was picked (the pick comes back under 5:00)
  const hookSeg = noHooks ? `<div class="mx-seg">${[[0, "No hook"], [1, "1"], [2, "2"], [3, "3"], [4, "4"]].map(([v, l]) => `<button class="chip ${v ? "" : "on"}" disabled>${mxL(l)}</button>`).join("")}</div>`
    : seg("hooks", [[0, "No hook"], [1, "1"], [2, "2"], [3, "3"], [4, "4"]]);
  const rules = `
    <div class="mx-row"><label>${mxL("Hooks")}</label>${hookSeg}</div>
    <div class="mx-row"><label>${mxL("Verse length")}</label>${seg("verse_bars", [[8, "8 bars"], [12, "12 bars"], [16, "16 bars"], [24, "24 bars"]])}</div>
    <div class="mx-row"><label>${mxL("Beat length")}</label><div class="mx-seg">${dflBtn("length", !R.length, "~" + mmss(D.length || 210))}
      <input type="range" min="120" max="600" step="15" value="${len}" data-mxlen><b class="mx-val ${R.length ? "" : "dim"}">~${mmss(len)}</b></div></div>
    ${noHooks ? `<div class="mx-row"><label></label><span class="sub mx-warn" role="status">⚠ ${mxL(MX_LONG_SAYS)}</span></div>` : ""}
    <div class="mx-row"><label>${mxL("Tempo (BPM)")}</label><div class="mx-seg">${dflBtn("bpm", !bpm, dBpm)}
      <input type="number" min="50" max="200" class="mx-num" data-mxbpm="0" value="${bpm ? bpm[0] : ""}" placeholder="${D.bpm ? D.bpm[0] : mxL("from")}"><span class="sub">-</span>
      <input type="number" min="50" max="200" class="mx-num" data-mxbpm="1" value="${bpm ? bpm[1] : ""}" placeholder="${D.bpm ? D.bpm[1] : mxL("to")}"></div></div>
    <div class="mx-row"><label>${mxL("Key")}</label><div class="mx-seg"><select class="mx-sel" data-mxkey><option value="">${isStyle && D.key !== "changes" ? `${mxL("Default")} - ${esc(D.key)}` : mxL("Default - changes every beat")}</option>${MX_KEYS.map(k => `<option ${R.key === k ? "selected" : ""}>${k}</option>`).join("")}</select></div></div>
    ${["intro", "outro", "bridge"].map(k => `<div class="mx-row"><label>${mxL(k[0].toUpperCase() + k.slice(1))}</label>${seg(k, [[true, "On"], [false, "Off"]])}</div>`).join("")}`;
  // sound & feel
  const F = T.feel || {}, FD = defs && defs.feel ? Object.assign({}, defs.feel, ...over.map(o => o.feel || {})) : null;
  const valLabel = (opts, v) => v === "varies" ? mxL("Varies") : String(v).split(" / ").map(x => mxL((opts.find(o => o[0] === x) || [x, x])[1])).join(" / ");
  const noChar = (defs && defs.character) || {};   // the characters this genre has nothing to offer for, and why (character.py)
  const wideChar = MX.genre === "all" ? "off" : [(MX.cfg || {}).all, ...over].reduce((v, o) => ((o || {}).feel || {}).character || v, "off");   // what a wider page set: followed here, or Off
  const charOff = (k, v) => k === "character" && noChar[v];
  const charWhy = MX_FEEL[0][1][0][3].filter(([v]) => noChar[v]).map(([v, l]) => `${mxL(l)}: ${mxL(noChar[v])}`).join(" · ");
  const feel = MX_FEEL.filter(([, rows]) => rows[0][0] !== "pop_kind" || MX.genre === "pop").map(([grp, rows]) => `<div class="mx-sub">${mxL(grp)}</div>` + rows.map(([k, lab, tip, opts]) =>
    `<div class="mx-row"><label title="${esc(mxL(tip))}">${mxL(lab)}<button class="mx-q" title="${esc(mxL(tip))}" data-mxtip>?</button></label><div class="mx-seg">`
    + `<button class="chip mx-dfl ${F[k] === undefined ? "on" : ""}" data-mxf="${k}|">${mxL("Default")}<small>${esc(k === "character" ? valLabel(opts, wideChar) : FD ? valLabel(opts, FD[k]) : mxL("each genre's own"))}</small></button>`
    + opts.filter(([v]) => k !== "character" || v !== "off" || wideChar !== "off" || F[k] === "off").map(([v, l]) => `<button class="chip ${F[k] === v ? "on" : ""}" data-mxf="${k}|${v}" ${charOff(k, v) ? `disabled title="${esc(mxL(noChar[v]))}"` : ""}>${mxL(l)}</button>`).join("")
    + (k === "character" && charWhy ? `<span class="sub" id="mx-char-why">${esc(charWhy)}</span>` : "")
    + (MX_EXTRAS.includes(k) ? `<button class="mx-play" data-mxex="${k}|${F[k] || (FD && FD[k]) || "normal"}" title="${esc(mxL("Hear an example"))}">▶</button>` : "")
    + `</div></div>`).join("")).join("");
  const isMine = Object.keys(T).length > 0;
  return mxPresetHTML() + gsel + `
    <section class="glass mx-card"><h3>${mxL("Instruments")}</h3><p class="sub">${mxL("Click an instrument to change how often it plays. Hover it to listen. + Add brings in a sound the genre doesn't usually use.")}</p>${rows}</section>
    <section class="glass mx-card"><h3>${mxL("Volumes")}</h3><p class="sub">${mxL("Louder or quieter than the studio's own mix, for every new beat.")}</p><div class="mx-vols">${vols}</div></section>
    <section class="glass mx-card"><h3>${mxL("Beat rules")}</h3>${rules}</section>
    <section class="glass mx-card"><h3>${mxL("Sound & feel")}</h3><p class="sub">${mxL("How every new beat feels and sounds. Hover a ? to see what it does.")}</p>${feel}</section>
    <div class="mx-foot">${isMine ? `<button class="ghost sm" data-mxreset="${esc(MX.genre)}">${MX.sure === MX.genre ? mxL("Sure? Click again") : (MX.genre === "all" ? mxL("Restore our defaults (all genres)") : isStyle ? mxL("Reset only {0}", MX.genre) : mxL("Restore our defaults for {0}", MX.genre))}</button>` : `<span class="sub">${isStyle ? mxL("Follows {0}", top) : mxL("Using the studio's defaults")}</span>`}
      ${MX.cfg && (MX.cfg.all || Object.keys(MX.cfg.genres || {}).length || Object.keys(MX.cfg.styles || {}).length) && MX.genre !== "all" ? `<button class="ghost sm" data-mxreset="all">${MX.sure === "all" ? mxL("Sure? Click again") : mxL("Restore everything")}</button>` : ""}</div>`;
}

// saved settings (19 Dec): named files in My Beats › Mixer Settings - load, save, import a shared one, show it to share
function mxPresetHTML() {
  const P = MX.pre; if (!P) return "";
  const cur = P.active ? (P.changed ? mxL("{0} (changed)", P.active) : P.active) : (P.custom ? mxL("Your own settings (not saved)") : mxL("Studio defaults"));
  const opts = `<option value="">${mxL("Load settings")}…</option><option value="__default">${mxL("Studio defaults")}</option>`
    + P.presets.map(x => `<option value="${esc(x.name)}" ${x.name === P.active ? "disabled" : ""}>${esc(x.name)}${x.by ? " · " + esc(x.by) : ""}</option>`).join("");
  const save = MX.naming
    ? `<input class="mx-name" data-mxpname maxlength="40" placeholder="${esc(mxL("Name these settings"))}" value="${esc(P.active || "")}"><button class="go sm" data-mxpsave>${mxL("Save")}</button><button class="ghost sm" data-mxpcancel>${mxL("Cancel")}</button>`
    : `<button class="ghost sm" data-mxpnew ${P.custom ? "" : "disabled"}>${mxL("Save as…")}</button>`;
  return `<div class="glass mx-pre"><span class="mx-pre-l">${mxL("Settings")}</span><b class="mx-pre-n" data-no-tr>${esc(cur)}</b>
    <select class="mx-sel" data-mxpload aria-label="${esc(mxL("Load settings"))}">${opts}</select>${save}
    <label class="ghost sm mx-imp">${mxL("Import")}<input type="file" accept=".json,application/json" data-mxpimp></label>
    <button class="ghost sm" data-mxpshow title="${esc(mxL("Open the folder - send the file to a friend, he imports it in his Mixer"))}">${mxL("Share")}</button>
    ${P.undo ? `<button class="ghost sm" data-mxpundo>${mxL("Undo load")}</button>` : ""}</div>`;
}
async function mxPreset(action, name, text) {
  await mxFlush();
  const r = await api("/api/mixer/preset", {action, name: name || "", text: text || ""});
  if (!r.ok) { toast(mxL("Couldn't do that") + (r.why ? ": " + mxL(r.why) : "")); return null; }
  MX.pre = r; MX.cfg = r.settings || MX.cfg; MX.naming = false; MX.sure = "";
  mxDraw(); return r;
}

// 19 Dec - shown only when the settings use his own sounds: what a friend gets, and whose responsibility the sounds are
function mxShareWarn(mine, go) {
  const old = $(".mx-modal"); if (old) old.remove();
  const imp = mine.filter(m => m.type === "import").map(m => m.name), rec = mine.filter(m => m.type === "variant" || m.type === "drum").map(m => m.name);   // drums travel as recipes too (20 Dec)
  const box = document.createElement("div");
  box.className = "mx-modal";
  box.innerHTML = `<div class="mx-modal-card glass" role="dialog" aria-modal="true"><h3>${mxL("Sharing settings that use your own sounds")}</h3>
    ${imp.length ? `<p>${mxL("Imported sounds ({0}): only their NAMES go in the file - never the audio. A friend who doesn't have the same sound gets the genre's own sound in those parts, and the Beat Lab tells them which sound was missing.", `<b data-no-tr>${esc(imp.join(", "))}</b>`)}</p>` : ""}
    ${rec.length ? `<p>${mxL("Sounds from the Sound editor ({0}) travel as their recipe (slider settings, no audio) - your friend's studio rebuilds them from its own sounds.", `<b data-no-tr>${esc(rec.join(", "))}</b>`)}</p>` : ""}
    <p class="sub">${mxL("Sounds you import are your responsibility - share only what you have the right to share.")}</p>
    <div class="ms-act"><span class="mx-sp"></span><button class="ghost sm" data-mmno>${mxL("Cancel")}</button><button class="primary sm" data-mmok>${mxL("Got it - share")}</button></div></div>`;
  document.body.appendChild(box);
  const close = () => box.remove();
  box.querySelector("[data-mmno]").onclick = close;
  box.querySelector("[data-mmok]").onclick = () => { close(); go(); };
  box.addEventListener("click", e => { if (e.target === box) close(); });
  box.querySelector("[data-mmok]").focus();
}

function mxVolRow(p, label, db, muted, scope) {
  return `<div class="mx-vol ${muted ? "muted" : ""}"><span class="mx-vl">${mxL(label)}</span>
    <input type="range" min="-12" max="12" step="1" value="${db}" data-mxvol="${scope}|${p}" ${muted ? "disabled" : ""}>
    <b class="mx-val">${muted ? mxL("Muted") : (db ? mxDb(db) : "0 dB")}</b>
    <button class="mx-mute ${muted ? "on" : ""}" data-mxmute="${scope}|${p}" title="${esc(mxL(muted ? "Unmute" : "Mute"))}">${muted ? "🔇" : "🔈"}</button></div>`;
}

function mxBeatHTML() {
  const list = (typeof BEATS !== "undefined" ? BEATS : []).filter(b => b.mixer);
  const q = MX.q.trim();
  const pick = `<div class="mx-pick"><input class="b-in" data-mxq placeholder="${esc(mxL("Search your beats…"))}" value="${esc(MX.q)}" spellcheck="false">
    <div class="mx-list">${list.filter(b => beatMatch(b, q)).slice(0, 40)
      .map(b => `<button class="mx-bt ${b.name === MX.beat ? "on" : ""}" data-mxbeat="${esc(b.name)}" data-no-tr><b>${esc(typeof niceName === "function" ? niceName(b, b.name) : b.name)}</b><small>${esc(b.name.replace(/\.mp3$/, ""))} · ${esc(b.when || "")}</small></button>`).join("")
      || `<p class="sub">${mxL("No beats to edit yet. Beats made from now on can be opened here.")}</p>`}</div></div>`;
  if (!MX.beat) return `<p class="sub mx-lead">${mxL("Pick a beat. Your original stays as it is - the edit is saved as a new beat.")}</p>` + pick;
  const I = MX.info;
  if (!I) return pick + `<p class="sub">${mxL("Loading…")}</p>`;
  if (!I.ok) return pick + `<p class="sub mx-warn">${esc(I.why ? mxL(I.why) : "")}</p>`;
  const E = MX.ed;
  const o1 = (c, cur) => `<option value="${esc(c.id)}" ${c.id === cur ? "selected" : ""}>${esc(c.name)}</option>`;
  const opt = (role, cur) => {   // melodic sounds grouped by family (19 Dec), the rest a plain list
    const cs = mxChoices(role);
    if (mxKind(role) !== "inst" || !cs.some(c => c.fam)) return cs.map(c => o1(c, cur)).join("");
    const order = window.IP_FAMS || [], fams = [...new Set(cs.map(c => c.fam || "Yours"))].sort((a, b) => (order.indexOf(a) + 1 || 99) - (order.indexOf(b) + 1 || 99));
    return fams.map(f => `<optgroup label="${esc(mxL(f))}">${cs.filter(c => (c.fam || "Yours") === f).map(c => o1(c, cur)).join("")}</optgroup>`).join("");
  };
  const rows = I.parts.map(p => {
    const role = p.part, melodic = !!p.inst;
    const db = E.volume[role] ?? (p.db ?? 0);
    const muted = E.mute ? E.mute.includes(role) : p.db === null;
    const cur = E.inst[role] || p.inst;
    const re_ = E.reroll.includes(role);
    return `<div class="mx-prow ${muted ? "muted" : ""}"><span class="mx-vl">${mxL(mxPart(role))}</span>
      ${melodic ? `<span class="mx-inst"><select class="mx-sel" data-mxpi="${role}">${opt(role, cur)}</select>
        <button class="mx-play" data-mxplay="${mxKind(role)}|${esc(cur)}" title="${esc(mxL("Listen"))}">▶</button></span>` : `<span class="mx-inst"></span>`}
      <span class="mx-two">${melodic && (I.own || {})[role] && (I.own[role] || []).length > 1 ? `<button class="mx-play" data-mxshuf="${role}" title="${esc(mxL("Another sound for just this part, from the genre's own sounds"))}">🎲</button>` : ""}
      ${melodic && p.new && I.reroll ? `<button class="chip sm ${re_ ? "on" : ""}" data-mxre="${role}" title="${esc(mxL("A new melody for this part - the chords, form and other parts stay"))}">${mxL(re_ ? "New ✓" : "New melody")}</button>` : ""}
      ${melodic ? `<button class="chip sm ${(E.notes || {})[role] && !re_ ? "on" : ""}" data-mxnotes="${role}" title="${esc(mxL("See this part's notes and change them"))}">${mxL("Notes")}</button>` : ""}</span>
      <input type="range" min="-12" max="12" step="1" value="${db}" data-mxvol="b|${role}" ${muted ? "disabled" : ""}>
      <b class="mx-val">${muted ? mxL("Muted") : (db ? mxDb(db) : "0 dB")}</b>
      <button class="mx-mute ${muted ? "on" : ""}" data-mxmute="b|${role}" title="${esc(mxL(muted ? "Unmute" : "Mute"))}">${muted ? "🔇" : "🔈"}</button></div>`
      + (melodic && MX_SND_PARTS.some(([x]) => x === role) && !muted ? mxSoundRow(role) : "");
  }).join("");
  const kit = E.kit || I.kit, b8 = E["808"] || I["808"];
  const sounds = `<div class="mx-row"><label>${mxL("Drum kit")}</label><span class="mx-inst"><select class="mx-sel" data-mxkit="kit">${opt("kit", kit)}</select>
      <button class="mx-play" data-mxplay="kit|${esc(kit || "")}" title="${esc(mxL("Listen"))}">▶</button></span>
      ${I.reroll ? `<button class="chip sm ${E.reroll.includes("drums") ? "on" : ""}" data-mxre="drums">${mxL(E.reroll.includes("drums") ? "New ✓" : "New drum pattern")}</button>` : ""}</div>
    ${I.parts.some(p => p.inst === "808") ? `<div class="mx-row"><label>808</label><span class="mx-inst"><select class="mx-sel" data-mxkit="808">${I.has_made_808 ? `<option value="made" ${b8 === "made" ? "selected" : ""}>${mxL("The beat's 808")}</option>` : ""}${opt("808", b8)}</select>
      ${b8 === "made" ? "" : `<button class="mx-play" data-mxplay="808|${esc(b8 || "")}" title="${esc(mxL("Listen"))}">▶</button>`}</span></div>` : ""}`;
  const ownD = I.own_drums || {}, chD = I.choices || MX.ch || {};
  const dOpts = p => p === "808" ? (chD.my808 || []) : ((chD.drums || {})[p] || []);
  const dParts = [...MX_DRUMS.map(([p, l]) => [p, l]), ["808", "Your 808"]].filter(([p]) => dOpts(p).length && (p !== "808" || I.parts.some(x => x.inst === "808")));
  const myDrums = dParts.map(([p, l]) => {
    const cur = E.drums[p] !== undefined ? E.drums[p] : (ownD[p] || "");
    return `<div class="mx-row"><label>${mxL(l)}</label><span class="mx-inst"><select class="mx-sel" data-mxdrum="${p}">
      <option value="" ${cur ? "" : "selected"}>${mxL(p === "808" ? "The beat's 808" : "The kit's own")}</option>${dOpts(p).map(c => o1(c, cur)).join("")}</select>
      ${cur ? `<button class="mx-play" data-mxplay="inst|${esc(cur)}" title="${esc(mxL("Listen"))}">▶</button>` : ""}</span></div>`;
  }).join("");
  const exI = I.extras || {};
  const EXO = [["", "As made"], ["quieter", "Quieter"], ["louder", "Louder"], ["off", "Off"]];
  const extras = MX_EXTRA_EDIT.filter(([k]) => exI[k]).map(([k, l]) => {
    const cur = (E.extras || {})[k] || "";
    return `<div class="mx-row"><label>${mxL(l)} <small class="sub">(${exI[k]})</small></label><span class="mx-inst"><select class="mx-sel" data-mxexed="${k}">
      ${EXO.map(([v, t_]) => `<option value="${v}" ${v === cur ? "selected" : ""}>${mxL(t_)}</option>`).join("")}</select>
      <button class="mx-play" data-mxex="${k}|normal" title="${esc(mxL("Hear an example"))}">▶</button></span></div>`;
  }).join("");
  const n = mxChanges().n;
  return pick + `<section class="glass mx-card"><h3 data-no-tr>${esc(typeof niceName === "function" ? niceName((BEATS || []).find(b => b.name === MX.beat) || {}, MX.beat) : MX.beat)}</h3>
      <p class="sub">${esc(I.genre)} · ${I.bpm} BPM · ${esc(I.key)} · ${I.sections.length} ${mxL("sections")}</p>
      ${(I.quick || []).length ? `<p class="sub">${esc(mxL("Quick changes kept: {0}", I.quick.map(([k, v]) => mxL(k) + (v < 1 ? ` (${mxL("A little").toLowerCase()})` : v > 1 ? ` (${mxL("A lot").toLowerCase()})` : "")).join(" · ")))}</p>` : ""}
      <div class="mx-parts">${rows}</div>${sounds}${myDrums}${extras}</section>
    <div class="mx-foot"><span class="sub">${mxL("Your original stays as it is - the edit is saved as a new beat.")}</span>
      <button class="ghost sm" data-mxexport ${n ? "disabled" : ""} title="${esc(mxL(n ? "Make the new version first, then export that one" : "Export for your music program"))}">${mxL("Export")}</button>
      <button class="ghost sm" data-mxundo ${n ? "" : "disabled"}>${mxL("Undo changes")}</button>
      <button class="go" data-mxapply ${n ? "" : "disabled"}>${mxL("Make the new version")}${n ? ` (${n})` : ""}</button></div>`;
}

function mxSoundRow(role) {   // 22 Dec: this part's tone / touch / note length in THIS beat
  const cur = (MX.ed.sound || {})[role] || {};
  const sel = (k, lab, opts) => `<label class="mx-snd-f"><span>${mxL(lab)}</span><select class="mx-sel" data-mxsnd="${role}|${k}">
    <option value="">${mxL("As made")}</option>${opts.map(([v, l]) => `<option value="${v}" ${cur[k] === v ? "selected" : ""}>${mxL(l)}</option>`).join("")}</select></label>`;
  return `<div class="mx-snd">${sel("tone", "Tone", MX_SND_TONE)}${sel("touch", "Touch", MX_SND_TOUCH)}${sel("notes", "Note length", MX_SND_NOTES)}</div>`;
}

// ---------------------------------------------------------------- the per-beat changes
function mxChanges() {
  const I = MX.info, E = MX.ed, out = {}, lab = [];
  if (!I || !I.ok || !E) return {n: 0};
  const vol = {};
  I.parts.forEach(p => { if (E.volume[p.part] !== undefined && E.volume[p.part] !== (p.db ?? 0)) { vol[p.part] = E.volume[p.part]; lab.push(`${mxPart(p.part)} ${mxDb(E.volume[p.part])}`); } });
  if (Object.keys(vol).length) out.volume = vol;
  if (E.mute) {
    const was = I.parts.filter(p => p.db === null).map(p => p.part).sort().join(","), now = [...E.mute].sort().join(",");
    if (was !== now) { out.mute = E.mute; lab.push(E.mute.length ? "mute " + E.mute.map(mxPart).join(", ") : "unmute"); }
  }
  const inst = {};
  Object.entries(E.inst).forEach(([r, v]) => { const p = I.parts.find(x => x.part === r); if (p && v && v !== p.inst) { inst[r] = v; lab.push(`${mxPart(r)} → ${mxName(r, v)}`); } });
  if (Object.keys(inst).length) out.inst = inst;
  ["kit", "808"].forEach(k => { if (E[k] && E[k] !== I[k]) { out[k] = E[k]; lab.push(`${k} → ${E[k]}`); } });
  const dr = {};
  Object.entries(E.drums || {}).forEach(([p, v]) => { if ((v || "") !== ((I.own_drums || {})[p] || "")) { dr[p] = v || ""; lab.push(`${p} → ${v ? mxName(p === "808" ? "808" : p, v) : "kit"}`); } });
  if (Object.keys(dr).length) out.drums = dr;
  const ex = {};
  Object.entries(E.extras || {}).forEach(([k, v]) => { if (v) { ex[k] = v; lab.push(`${(MX_EXTRA_EDIT.find(x => x[0] === k) || [k, k])[1].toLowerCase()} ${v}`); } });
  if (Object.keys(ex).length) out.extras = ex;
  const snd = {};
  Object.entries(E.sound || {}).forEach(([p, c]) => { const c2 = Object.fromEntries(Object.entries(c || {}).filter(([, v]) => v)); if (Object.keys(c2).length) { snd[p] = c2; lab.push(`${mxPart(p)}: ${Object.values(c2).join(", ")}`); } });
  if (Object.keys(snd).length) out.sound = snd;
  const nt = window.noteOps ? noteOps() : {};
  if (Object.keys(nt).length) { out.notes = nt; lab.push("notes: " + Object.keys(nt).map(mxPart).join(", ")); }
  if (E.reroll.length) { out.reroll = E.reroll; lab.push("new " + E.reroll.map(r => r === "drums" ? "drums" : mxPart(r)).join(", ")); }
  return {n: lab.length, changes: out, label: lab.join(", ")};
}

// ---------------------------------------------------------------- events
function mxSave() {   // the genre settings save themselves a moment after the last change
  const T = mxTarget();
  clearTimeout(MX.saveT);   // what changed and where is noted now: by the time it is sent another genre may be open
  MX.toSave = {genre: MX.genre, inst: T.inst || {}, volume: T.volume || {}, mute: T.mute || [], rules: T.rules || {}, feel: T.feel || {}};
  MX.saveT = setTimeout(mxFlush, 450);
}
function mxFlush() {   // sends the waiting change, one save after the other; done when all of them are written
  clearTimeout(MX.saveT);
  const d = MX.toSave; MX.toSave = null;
  if (d) MX.saving = (MX.saving || Promise.resolve()).then(async () => {
    const r = await api("/api/mixer/save", d);
    if (r.ok) { if (!MX.toSave) MX.cfg = r.settings; if (MX.pre) { MX.pre.custom = true; if (MX.pre.active) MX.pre.changed = true; const b = $(".mx-pre-n"); if (b) b.textContent = MX.pre.active ? mxL("{0} (changed)", MX.pre.active) : mxL("Your own settings (not saved)"); const sv = $("[data-mxpnew]"); if (sv) sv.disabled = false; } toast(mxL("Saved - your next {0} beats use it", d.genre === "all" ? mxL("beats") : d.genre)); }
    else toast(mxL("Couldn't save") + (r.why ? ": " + mxL(r.why) : ""));
  });
  return MX.saving || Promise.resolve();
}
function mxWire(el) {
  const on = (sel, ev, fn) => el.querySelectorAll(sel).forEach(x => x.addEventListener(ev, fn));
  on("[data-mxtab]", "click", e => { MX.tab = e.currentTarget.dataset.mxtab; MX.sure = ""; mxDraw(); });
  on("[data-mxg]", "click", async e => { MX.genre = e.currentTarget.dataset.mxg; MX.sure = ""; MX.pk = ""; await mxLoad(); });
  on("[data-mxcopy]", "click", e => { Object.assign(mxTarget(), JSON.parse(JSON.stringify(mxTarget(e.currentTarget.dataset.mxcopy)))); mxDraw(); mxSave(); });
  on("[data-mxi]", "click", e => {
    const [role, id] = e.currentTarget.dataset.mxi.split("|");
    const T = mxTarget(); T.inst = T.inst || {}; const w = T.inst[role] = T.inst[role] || {};
    const i = MX_W.findIndex(x => x[0] === (w[id] ?? 1));
    const nx = MX_W[(i + 1) % MX_W.length][0];
    const ours = MX.genre !== "all" && ((MX.defs.inst || {})[role] || []).includes(id);
    if (nx === 1 && ours) delete w[id]; else w[id] = nx;
    if (!Object.keys(w).length) delete T.inst[role];
    mxDraw(); mxSave();
  });
  on("[data-mxx]", "click", e => {   // the × on a chip: an added sound goes, a changed one is back to normal
    e.stopPropagation(); e.preventDefault();
    const [role, id] = e.currentTarget.dataset.mxx.split("|");
    const T = mxTarget(), w = (T.inst || {})[role];
    if (w) { delete w[id]; if (!Object.keys(w).length) delete T.inst[role]; }
    if (T.inst && !Object.keys(T.inst).length) delete T.inst;
    mxDraw(); mxSave();
  });
  on("[data-mxtip]", "click", e => { e.preventDefault(); toast(e.currentTarget.title, 7000); });   // the same words for fingers and keyboards
  on("[data-mxpk]", "click", e => { const r = e.currentTarget.dataset.mxpk; MX.pk = MX.pk === r ? "" : r; MX.pkFam = MX.genre === "all" ? "" : "__genre"; MX.pkFeel = ""; MX.pkQ = ""; mxDraw(); });
  on("[data-mxpkfam]", "click", e => { MX.pkFam = e.currentTarget.dataset.mxpkfam; mxDraw(); });
  on("[data-mxpkfeel]", "click", e => { const v = e.currentTarget.dataset.mxpkfeel; MX.pkFeel = MX.pkFeel === v ? "" : v; mxDraw(); });
  on("[data-mxpick]", "click", e => {
    const [role, id] = e.currentTarget.dataset.mxpick.split("|");
    const T = mxTarget(); T.inst = T.inst || {}; (T.inst[role] = T.inst[role] || {})[id] = mxAddW(id);   // added = 'More' (his own: 'Always'), so it's heard
    mxDraw(); mxSave();
  });
  const pq = el.querySelector("#mx-pk-q");
  if (pq) pq.oninput = () => { MX.pkQ = pq.value; const pos = pq.selectionStart; mxDraw(); const q2 = $("#mx-pk-q"); if (q2) { q2.focus(); q2.setSelectionRange(pos, pos); } };
  on("[data-mxadd]", "change", e => {
    const role = e.currentTarget.dataset.mxadd, id = e.currentTarget.value; if (!id) return;
    const T = mxTarget(); T.inst = T.inst || {}; (T.inst[role] = T.inst[role] || {})[id] = mxAddW(id);   // added = 'More' (his own: 'Always'), so it's heard
    mxDraw(); mxSave();
  });
  on("[data-mxvol]", "input", e => {
    const [scope, p] = e.currentTarget.dataset.mxvol.split("|"), v = +e.currentTarget.value;
    e.currentTarget.parentElement.querySelector(".mx-val").textContent = v ? mxDb(v) : "0 dB";
    if (scope === "g") { const T = mxTarget(); T.volume = T.volume || {}; if (v) T.volume[p] = v; else delete T.volume[p]; mxSave(); }
    else MX.ed.volume[p] = v;
  });
  on("[data-mxvol]", "change", () => { if (MX.tab === "beat") mxDraw(); });
  on("[data-mxmute]", "click", e => {
    const [scope, p] = e.currentTarget.dataset.mxmute.split("|");
    if (scope === "g") {
      const T = mxTarget(); const m = new Set(T.mute || []); m.has(p) ? m.delete(p) : m.add(p); T.mute = [...m]; mxSave();
    } else {
      const cur = MX.ed.mute || MX.info.parts.filter(x => x.db === null).map(x => x.part);
      const m = new Set(cur); m.has(p) ? m.delete(p) : m.add(p); MX.ed.mute = [...m];
    }
    mxDraw();
  });
  on("[data-mxr]", "click", e => {
    const [k, v] = e.currentTarget.dataset.mxr.split("|");
    const T = mxTarget(); T.rules = T.rules || {};
    if (v === "") delete T.rules[k];
    else T.rules[k] = v === "true" ? true : v === "false" ? false : +v;
    mxDraw(); mxSave();
  });
  on("[data-mxf]", "click", e => {
    const [k, v] = e.currentTarget.dataset.mxf.split("|");
    const T = mxTarget(); T.feel = T.feel || {};
    if (v === "" || T.feel[k] === v) delete T.feel[k]; else T.feel[k] = v;   // clicking the chosen one again = Default
    if (!Object.keys(T.feel).length) delete T.feel;
    mxDraw(); mxSave();
  });
  on("[data-mxlen]", "input", e => { e.currentTarget.parentElement.querySelector(".mx-val").textContent = "~" + mmss(+e.currentTarget.value); });
  on("[data-mxlen]", "change", e => { const T = mxTarget(); T.rules = T.rules || {}; const was = T.rules.length || 0; T.rules.length = +e.currentTarget.value; if (T.rules.length > MX_HOOKS_UNTIL && was <= MX_HOOKS_UNTIL) toast(mxL(MX_LONG_SAYS), 5000); mxDraw(); mxSave(); });
  on("[data-mxbpm]", "change", () => {
    const a = +el.querySelector('[data-mxbpm="0"]').value, b = +el.querySelector('[data-mxbpm="1"]').value;
    const T = mxTarget(); T.rules = T.rules || {};
    const ok = [a, b].filter(x => x >= 50 && x <= 200);   // one box is enough, either one
    if ([a, b].some(x => x && !ok.includes(x))) toast(mxL("A tempo is between 50 and 200 BPM"));
    if (ok.length) T.rules.bpm = ok.length > 1 && a !== b ? [Math.min(a, b), Math.max(a, b)] : ok[0]; else delete T.rules.bpm;
    mxDraw(); mxSave();
  });
  on("[data-mxkey]", "change", e => { const T = mxTarget(); T.rules = T.rules || {}; if (e.currentTarget.value) T.rules.key = e.currentTarget.value; else delete T.rules.key; mxDraw(); mxSave(); });
  on("[data-mxreset]", "click", async e => {
    const g = e.currentTarget.dataset.mxreset;
    if (MX.sure !== g) { MX.sure = g; mxDraw(); return; }
    MX.sure = "";
    await mxFlush();
    const r = await api("/api/mixer/reset", {genre: g});
    if (r.ok) { MX.cfg = r.settings; toast(g !== "all" && mxTop(g) !== g ? mxL("{0} follows {1} again", g, mxTop(g)) : mxL("Back to the studio's defaults")); const pr = await api("/api/mixer/presets"); MX.pre = pr && pr.ok ? pr : MX.pre; }
    mxDraw();
  });
  // saved settings
  on("[data-mxpload]", "change", async e => {
    const v = e.currentTarget.value; if (!v) return;
    const r = await mxPreset(v === "__default" ? "default" : "load", v);
    if (r) toast(v === "__default" ? mxL("Back to the studio's defaults - Undo load brings yours back") : mxL("Loaded {0} - your next beats use it", v), 3800);
  });
  on("[data-mxpnew]", "click", () => { MX.naming = true; mxDraw(); const i = $("[data-mxpname]"); if (i) { i.focus(); i.select(); } });
  on("[data-mxpcancel]", "click", () => { MX.naming = false; mxDraw(); });
  const saveName = async () => { const i = $("[data-mxpname]"); const n = (i && i.value || "").trim(); if (!n) return;
    const r = await mxPreset("save", n); if (r) toast(mxL("Saved as {0} - in My Beats › Mixer Settings", r.active)); };
  on("[data-mxpsave]", "click", saveName);
  on("[data-mxpname]", "keydown", e => { if (e.key === "Enter") saveName(); if (e.key === "Escape") { MX.naming = false; mxDraw(); } });
  on("[data-mxpimp]", "change", async e => {
    const f = e.currentTarget.files && e.currentTarget.files[0]; if (!f) return;
    if (f.size > 300000) { toast(mxL("That file is too big to be Mixer settings")); return; }
    const r = await mxPreset("import", f.name.replace(/\.json$/i, ""), await f.text());
    if (r) {
      toast(mxL("Imported {0} - pick it in Load settings", r.picked), 3800);
      if ((r.rebuilt || []).length) setTimeout(() => toast(mxL("Rebuilt from its recipe: {0} - it's in My sounds now", r.rebuilt.join(", ")), 5200), 3900);
      if ((r.missing || []).length) setTimeout(() => toast(mxL("Not on this PC: {0} - those parts play the genre's own sound", r.missing.join(", ")), 6500), (r.rebuilt || []).length ? 9200 : 3900);
    }
  });
  on("[data-mxpshow]", "click", () => {
    const mine = (MX.pre && MX.pre.uses_mine) || [];
    if (!mine.length) return mxPreset("reveal", MX.pre && MX.pre.active);
    mxShareWarn(mine, () => mxPreset("reveal", MX.pre && MX.pre.active));   // 19 Dec: his own sounds - say what travels
  });
  on("[data-mxpundo]", "click", async () => { if (await mxPreset("undo")) toast(mxL("Your previous settings are back")); });
  // the beat tab
  on("[data-mxq]", "input", e => { MX.q = e.currentTarget.value; const p = e.currentTarget.selectionStart; mxDraw(); const i = $("[data-mxq]"); if (i) { i.focus(); i.setSelectionRange(p, p); } });
  on("[data-mxbeat]", "click", async e => { MX.info = null; MX.beat = e.currentTarget.dataset.mxbeat; mxDraw(); await mxLoadBeat(MX.beat); mxDraw(); });
  on("[data-mxpi]", "change", e => { MX.ed.inst[e.currentTarget.dataset.mxpi] = e.currentTarget.value; mxDraw(); });
  on("[data-mxkit]", "change", e => { MX.ed[e.currentTarget.dataset.mxkit] = e.currentTarget.value; mxDraw(); });
  on("[data-mxdrum]", "change", e => { MX.ed.drums[e.currentTarget.dataset.mxdrum] = e.currentTarget.value; mxDraw(); });
  on("[data-mxexed]", "change", e => { MX.ed.extras = MX.ed.extras || {}; MX.ed.extras[e.currentTarget.dataset.mxexed] = e.currentTarget.value; mxDraw(); });
  on("[data-mxex]", "click", e => {   // an extra's example, in this beat's genre or the genre being set up
    const [k, lv] = e.currentTarget.dataset.mxex.split("|");
    const g = (MX.tab === "beat" && MX.info && MX.info.genre) || mxParent(MX.genre);
    if (window.pvPlay) pvPlay("extra", `${k}-${lv === "off" ? "normal" : lv}`, g);
  });
  on("[data-mxplay]", "click", e => { const [k, n] = e.currentTarget.dataset.mxplay.split("|"); if (n && window.pvPlay) pvPlay(k, n, (MX.info && MX.info.genre) || ""); });
  on("[data-mxsnd]", "change", e => { const [r, k] = e.currentTarget.dataset.mxsnd.split("|"); MX.ed.sound = MX.ed.sound || {}; MX.ed.sound[r] = {...(MX.ed.sound[r] || {}), [k]: e.currentTarget.value}; mxDraw(); });
  on("[data-mxshuf]", "click", e => {   // a different sound from the genre's own, for this part only
    const r = e.currentTarget.dataset.mxshuf, I = MX.info, have = new Set(mxChoices(r).map(c => c.id));
    const cur = MX.ed.inst[r] || (I.parts.find(x => x.part === r) || {}).inst;
    const used = new Set(I.parts.map(x => MX.ed.inst[x.part] || x.inst));
    const pool = ((I.own || {})[r] || []).filter(x => have.has(x) && x !== cur && !used.has(x));
    const pool2 = pool.length ? pool : ((I.own || {})[r] || []).filter(x => have.has(x) && x !== cur);
    if (pool2.length) { MX.ed.inst[r] = pool2[Math.floor(Math.random() * pool2.length)]; mxDraw(); }
  });
  on("[data-mxre]", "click", e => { const r = e.currentTarget.dataset.mxre, s = new Set(MX.ed.reroll); s.has(r) ? s.delete(r) : s.add(r); MX.ed.reroll = [...s]; mxDraw(); });
  on("[data-mxnotes]", "click", e => editNotes(e.currentTarget.dataset.mxnotes));
  on("[data-mxexport]", "click", () => { if (window.exportBeat) exportBeat(MX.beat); });
  on("[data-mxundo]", "click", () => { MX.ed = {volume: {}, mute: null, inst: {}, kit: "", "808": "", reroll: [], drums: {}, extras: {}, sound: {}}; mxDraw(); });
  on("[data-mxapply]", "click", async () => {
    const c = mxChanges(); if (!c.n) return;
    const text = "mixer edit " + JSON.stringify({beat: MX.beat, changes: c.changes, label: `${MX.beat.replace(/\.mp3$/, "")} - ${c.label}`});
    const r = await api("/api/run", {text, queue: true});
    if (r.ok) {
      toast(r.queued ? mxL("Queued - the new version will appear in your library") : mxL("Making the new version - it will appear in your library"), 4200);
      MX.ed = {volume: {}, mute: null, inst: {}, kit: "", "808": "", reroll: [], drums: {}, extras: {}, sound: {}};
      if (typeof show === "function") show("create");
    } else toast(mxL("Couldn't start") + (r.why ? ": " + mxL(r.why) : ""));
  });
}
window.mxOpen = mxOpen;
window.mxLoad = mxLoad;
window.mxDraw = mxDraw;
window.MX = MX;
