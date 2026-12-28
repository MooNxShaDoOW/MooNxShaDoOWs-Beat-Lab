// MooNxShaDoOW's Beat Lab - MY SOUNDS, the Mixer's third tab (19 Dec, MooNxShaDoOW: "change how an instrument sounds and
// save it as an extra" + "let users add their instruments - their choice, their responsibility").
//   Sound editor  start from any studio sound, move the sliders, listen, "Save as" -> a new sound of yours (a recipe)
//   Import        your own audio: one file (played across the keyboard), a folder of notes, or one of your drums - checked, kept on this PC
//   Your sounds   listen, edit, rename, remove, and "Play it in <genre> as <part> <how often> -> Use it" (as often as he
//                 likes), or hear it in one of his beats right away (Edit a beat)
// 20 Dec (MooNxShaDoOW: "mixer can't edit how drums sound" + "i edited an instrument and couldn't use it"): the editor
// starts from a drum too (any kit's kick / snare / clap / hats / rim, or an 808), and using a sound is one clear sentence
// with its own button - his sounds default to Always, so what he made is what he hears.
// Everything here is the user's: it shows up in Create and the Mixer under "Yours".
"use strict";
const MS = {list: null, sliders: null, byKind: null, kits: [], f808: [], base: "", r: {}, editId: "", name: "", pick: false, pkFam: "", pkFeel: "", pkQ: "",
            src: "inst", dpart: "kick", flash: "",
            imp: {name: "", kind: "auto", part: "", hint: "", files: null, busy: "", report: null}, use: {}, sure: "", ren: "", playing: false};
const MS_SL = [   // key, label, left word, right word
  ["tone", "Tone", "Darker", "Brighter"], ["attack", "Attack", "As recorded", "Slow swell"], ["length", "Length", "Shorter", "Longer"],
  ["octave", "Octave", "Lower", "Higher"], ["width", "Width", "Centred", "Wide"], ["drive", "Drive", "Clean", "Gritty"],
  ["room", "Room", "Dry", "Big"], ["vibrato", "Vibrato", "Still", "Wobbly"], ["level", "Level", "Quieter", "Louder"],
  ["pitch", "Pitch", "Deeper", "Higher"], ["snap", "Snap", "Soft", "Snappy"],
  // 20 Dec pm (MooNxShaDoOW: "allow more modification to their sounds") - the drums' and 808s' extra controls
  ["drop", "Pitch drop", "None", "Big drop"], ["body", "Body", "Thin", "Full"], ["presence", "Presence", "Softer", "Cuts through"],
  ["lowcut", "Low cut", "Full", "No lows"], ["highcut", "High cut", "Open", "Muffled"], ["layer", "Layer mix", "Only this kit", "Mostly the layer"],
  ["vary", "Hit variation", "Every hit the same", "Every hit different"]];
const MS_LAB = Object.fromEntries(MS_SL.map(x => [x[0], x]));
const MS_DRUM_ATTACK = ["attack", "Attack", "As recorded", "Soft start"];   // (a drum's Attack softens the hit)
const MS_ROLES = [["chords", "Chords"], ["lead", "Lead melody"], ["counter", "Counter melody"], ["pad", "Pad"], ["double", "Layer"], ["arp", "Arp"]];
const MS_W = [[100, "Always"], [2, "More"], [1, "Normal"], [0.5, "Less"]];
const MS_DRUMS = [["kick", "Kick"], ["snare", "Snare"], ["clap", "Clap"], ["hat", "Hi-hat"], ["ohat", "Open hat"], ["rim", "Rim"], ["808", "808"]];
const msPartName = p => (MS_DRUMS.find(x => x[0] === p) || [p, p])[1];
const msImpPart = () => MS.imp.part || MS.imp.hint || "inst";   // what the imported files are: his click, else our guess
const msOwnFile = (base = MS.base) => /^drum:\w+:my_/.test(base);   // his own recording of a drum
const msKind = (base = MS.base) => String(base).startsWith("drum:808:") ? "808" : String(base).startsWith("drum:") ? "drum" : "melodic";
const msSliders = () => (MS.byKind && MS.byKind[msKind()]) || MS.sliders || {};
const msBaseName = base => {
  const m = /^drum:(\w+):(.+)$/.exec(String(base || ""));
  if (m && msOwnFile(base)) return ((MS.list || []).find(s => s.id === m[2]) || {name: m[2]}).name;
  if (m) return m[1] === "808" ? "808 " + m[2].replace(/_/g, " ") : m[2].replace(/_/g, " ") + " " + mxL(msPartName(m[1])).toLowerCase();
  return (mxChoices("lead").find(c => c.id === base) || {name: base}).name;
};
const msLegalOk = () => { try { return localStorage.getItem("mineLegalOk") === "1"; } catch (_) { return false; } };

async function msLoad() {
  const d = await api("/api/mine");
  if (d && d.ok) { MS.list = d.sounds; MS.sliders = d.sliders; MS.byKind = d.sliders_by_kind || null; MS.kits = d.kits || []; MS.f808 = d.flavours808 || []; }
  else MS.list = [];
}

function msVal(k) {
  const sl = msSliders()[k] || [0, 1, 0];
  return MS.r[k] ?? sl[2];
}
function msShown(k, v) {
  return k === "octave" ? (v > 0 ? "+" : "") + v : k === "level" ? (v > 0 ? "+" : "") + (+v).toFixed(1) + " dB"
    : k === "pitch" ? (v > 0 ? "+" : "") + (+v) + " st" : k === "length" ? "×" + (+v).toFixed(2)
    : (k === "body" || k === "presence") ? (v > 0 ? "+" : "") + Math.round(v * 100) : Math.round(v * 100) + (k === "tone" ? "" : "%");
}
function msSetBase(b) {   // a new starting sound: sliders that the new kind doesn't have are dropped
  if (MS.editId && (msKind(b) !== msKind(MS.base) || (b !== MS.base && msOwnFile()))) { MS.editId = ""; MS.name = ""; }   // a clarinet can't become a clap: a NEW sound
  MS.base = b;
  const keep = msSliders();
  Object.keys(MS.r).forEach(k => { if (!(k in keep) && !(k === "layer_kit" && "layer" in keep)) delete MS.r[k]; });
  if (MS.r.layer_kit && msLayerKits().indexOf(MS.r.layer_kit) < 0) { delete MS.r.layer_kit; delete MS.r.layer; }
}

function msLayerKits() {   // the kits (or 808 flavours) a drum can be layered with: all but its own
  const m = /^drum:(\w+):(.+)$/.exec(String(MS.base || ""));
  if (!m) return [];
  return (m[1] === "808" ? MS.f808 : MS.kits).filter(k => k !== m[2]);
}

function msUses(id) {   // where the Mixer settings use this sound: [{g, role, w}]
  const c = MX.cfg || {}, out = [];
  const scan = (g, T) => Object.entries((T && T.inst) || {}).forEach(([role, w]) => { if (w && id in w) out.push({g, role, w: w[id]}); });
  scan("all", c.all);
  Object.entries({...c.genres, ...c.styles}).forEach(([g, T]) => scan(g, T));
  return out;
}

function msHTML() {
  if (!MS.list) return `<p class="sub">${mxL("Loading…")}</p>`;
  // ---- the Sound editor
  const isDrum = msKind() !== "melodic";
  const sliders = Object.keys(msSliders()).filter(k => k !== "layer" || MS.r.layer_kit).map(k => {
    const [, lab, lo, hi] = (isDrum && k === "attack" ? MS_DRUM_ATTACK : MS_LAB[k]) || [k, k, "", ""];
    const [mn, mx, neutral] = msSliders()[k] || [0, 1, 0];
    const v = msVal(k), step = k === "octave" ? 1 : (k === "level" || k === "pitch") ? 0.5 : 0.05;
    const shown = msShown(k, v);
    return `<div class="ms-sl ${v !== neutral ? "moved" : ""}"><label>${mxL(lab)}</label><small>${mxL(lo)}</small>
      <input type="range" min="${mn}" max="${mx}" step="${step}" value="${v}" data-mssl="${k}" ${MS.base ? "" : "disabled"} dir="ltr">
      <small>${mxL(hi)}</small><b data-no-tr>${v === neutral ? "·" : esc(shown)}</b></div>`;
  }).join("");
  const baseBtn = `<button class="chip ${MS.pick ? "on" : ""}" data-mspick data-no-tr>${MS.base ? esc(msBaseName(MS.base)) + " ▾" : "+ " + esc(mxL("Pick a sound to start from"))}</button>`;
  const picker = MS.pick ? msPickHTML() : "";
  const editing = MS.editId && (MS.list.find(s => s.id === MS.editId) || {}).name;
  const editor = `<section class="glass mx-card ms-ed"><h3>${mxL("Sound editor")}</h3>
    <p class="sub">${mxL("Start from any of the studio's sounds, shape it, listen, and save it as a sound of your own. The original stays as it is.")}
      ${mxL("Drums too: start from any kit's kick, snare, clap, hats or rim, or an 808.")}</p>
    <div class="mx-row"><label>${mxL("Start from")}</label><div class="mx-chips">${baseBtn}${editing ? `<span class="sub">${mxL("Editing {0}", esc(editing))}</span>` : ""}</div></div>
    ${picker}
    ${isDrum && MS.base && msLayerKits().length ? `<div class="mx-row"><label title="${esc(mxL("Blend in the same drum from a second kit, for a thicker or more unique sound"))}">${mxL("Layer with")}</label>
      <div class="mx-chips"><select class="mx-sel" data-mslayer><option value="">${mxL("No layer")}</option>${msLayerKits().map(k =>
        `<option value="${esc(k)}" ${MS.r.layer_kit === k ? "selected" : ""} data-no-tr>${esc(k.replace(/_/g, " "))}</option>`).join("")}</select></div></div>` : ""}
    <div class="ms-sls">${sliders}</div>
    <div class="ms-act">
      <button class="go small" data-msplay ${MS.base ? "" : "disabled"}>${MS.playing ? "■ " + mxL("Stop") : "▶ " + mxL("Listen")}</button>
      <button class="ghost sm" data-msreset ${Object.keys(MS.r).length ? "" : "disabled"}>${mxL("Reset sliders")}</button>
      <span class="mx-sp"></span>
      <input class="b-in ms-name" data-msname placeholder="${esc(mxL("Name your sound"))}" value="${esc(MS.name)}" maxlength="40" spellcheck="false">
      ${editing ? `<button class="ghost sm" data-mssave="update" ${MS.base && MS.name.trim() ? "" : "disabled"}>${mxL("Save changes")}</button>` : ""}
      <button class="go small" data-mssave="new" ${MS.base && MS.name.trim() ? "" : "disabled"}>${mxL("Save as new sound")}</button>
    </div></section>`;
  // ---- import
  const I = MS.imp;
  const legal = `<div class="ms-legal"><b>${mxL("Before you import")}</b>
      <p>${mxL("Only import sounds you have the right to use. You are responsible for the sounds you import and for what you make with them - the Beat Lab doesn't check where a sound comes from and takes no responsibility for it.")}</p>
      <p>${mxL("Your files stay on this PC. They are never uploaded, and never included when you share your Mixer settings.")}</p>
      <label class="tg"><input type="checkbox" data-mslegal><span></span>${mxL("I understand - these are my choice and my responsibility")}</label></div>`;
  const rep = I.report ? `<div class="ms-rep ${I.report.ok ? "ok" : "bad"}">${I.report.ok
      ? `<b>${mxL("Added: {0}", esc(I.report.name || ""))}</b> · ${mxL(I.report.part ? msPartName(I.report.part) : I.report.kind === "sustain" ? "Held notes" : "Rings out")}`
      : `<b>${mxL("Not added")}</b> - ${esc(mxL(I.report.why || ""))}`}
      ${(I.report.warnings || []).map(w => `<p class="mx-warn">${esc(mxL(w))}</p>`).join("")}
      <ul>${(I.report.files || []).map(f => `<li><span data-no-tr>${esc(f.file)}</span>${f.note ? ` → <b data-no-tr>${esc(f.note)}</b>` : ""}${(f.problems || []).length
        ? `<em>${f.problems.map(p => esc(mxL(p))).join(" · ")}</em>` : (f.ok === false ? "" : ` <i class="ok">✓</i>`)}</li>`).join("")}</ul></div>` : "";
  const nFiles = I.files ? I.files.length : 0, ip = msImpPart(), isInst = ip === "inst";
  const whatIs = [["inst", "Instrument"], ...MS_DRUMS.filter(([p]) => p !== "808")];
  const imp = `<section class="glass mx-card"><h3>${mxL("Import your own instrument or drum")}</h3>
    <p class="sub">${mxL("One recording of a note (the studio plays it across the keyboard), or a folder of notes (best: one file per note, named like C4.wav). WAV, FLAC, OGG, MP3 or AIFF.")}
      ${mxL("Or a drum: a recording of one hit. Several files of the same drum take turns, so no two hits in a row are the same.")}</p>
    ${msLegalOk() ? `<p class="sub">${mxL("Your files stay on this PC. They are never uploaded, and never included when you share your Mixer settings.")}</p>
      <div class="mx-row"><label>${mxL("What is it?")}</label><div class="mx-seg">${whatIs.map(([p, l]) => `<button class="chip ${ip === p ? "on" : ""}" data-msipart="${p}">${mxL(l)}</button>`).join("")}</div></div>
      ${I.hint && !I.part ? `<p class="sub">${mxL("This looks like: {0}. If it isn't, press what it is.", mxL(msPartName(I.hint)))}</p>` : ""}
      <div class="ms-act">
      <input type="file" id="ms-f1" accept=".wav,.flac,.ogg,.mp3,.aif,.aiff,.m4a,audio/*" multiple hidden>
      <input type="file" id="ms-fN" webkitdirectory multiple hidden>
      <button class="ghost sm" data-msfile="1">${mxL("Choose files")}</button>${isInst ? `<button class="ghost sm" data-msfile="N">${mxL("Choose a folder of notes")}</button>` : ""}
      ${nFiles ? `<span class="sub">${mxL(nFiles === 1 ? "1 file" : "{0} files", nFiles)}</span>` : ""}</div>
      <div class="ms-act"><input class="b-in ms-name" data-msiname placeholder="${esc(mxL(isInst ? "Name your instrument" : "Name your sound"))}" value="${esc(I.name)}" maxlength="40" spellcheck="false">
        ${isInst ? `<div class="mx-seg">${[["auto", "Auto"], ["decay", "Rings out"], ["sustain", "Held notes"]].map(([v, l]) => `<button class="chip ${I.kind === v ? "on" : ""}" data-mskind="${v}">${mxL(l)}</button>`).join("")}</div>` : ""}
        <button class="go small" data-msimport ${nFiles && I.name.trim() && !I.busy && !I.guessing ? "" : "disabled"}>${I.busy ? esc(I.busy) : mxL("Import")}</button></div>${rep}`
      : legal}</section>`;
  // ---- your sounds
  const gs = mxPages();   // all genres, then every genre with its styles
  const rows = MS.list.map(s => {
    const drumPart = s.skind === "drum" ? s.part : s.skind === "808" ? "808" : "";
    const u = MS.use[s.id] || (MS.use[s.id] = {g: MX.genre || "all", role: drumPart || "lead", w: 100});
    if (drumPart) u.role = drumPart;
    const used = msUses(s.id);
    const uses = used.map(x => `<span class="ms-use" data-no-tr>${esc(x.g === "all" ? mxL("All genres") : x.g)} · ${esc(mxL(drumPart ? msPartName(x.role) : mxPart(x.role)))} · ${esc(mxL(mxWLabel(x.w)))}<button data-msunuse="${esc(s.id)}|${esc(x.g)}|${esc(x.role)}" title="${esc(mxL("Remove"))}">×</button></span>`).join("");
    const what = s.type === "drum" && s.files ? mxL(s.files === 1 ? "Imported · 1 stroke" : "Imported · {0} strokes", s.files) : s.type === "drum" || s.type === "variant" ? mxL("Edited from {0}", s.base_name || s.base) : mxL((s.files || 1) === 1 ? "Imported · 1 note" : "Imported · {0} notes", s.files);
    const roleSel = drumPart ? `<b class="ms-fixed">${esc(mxL(msPartName(drumPart)))}</b>`
      : `<select class="mx-sel" data-msur="${esc(s.id)}" aria-label="${esc(mxL("as"))}">${MS_ROLES.map(([r, l]) => `<option value="${r}" ${u.role === r ? "selected" : ""}>${esc(mxL(l))}</option>`).join("")}</select>`;
    return `<div class="ms-row ${s.plays ? "" : "off"} ${MS.flash === s.id ? "flash" : ""}" data-msrow="${esc(s.id)}">
      <div class="ms-h">${MS.ren === s.id ? `<input class="b-in ms-name" data-msrenin="${esc(s.id)}" value="${esc(s.name)}" maxlength="40">`
        : `<b data-no-tr>${esc(s.name)}</b>`}<small>${esc(what)}${s.plays ? "" : " · " + mxL("can't play on this PC")}</small>
        <span class="mx-sp"></span>
        <button class="mx-play" data-pvsound="${esc(s.id)}" title="${esc(mxL("Listen"))}">▶</button>
        ${s.type === "variant" || s.type === "drum" ? `<button class="ghost sm" data-msedit="${esc(s.id)}">${mxL("Edit")}</button>` : ""}
        <button class="ghost sm" data-msren="${esc(s.id)}">${MS.ren === s.id ? mxL("Done") : mxL("Rename")}</button>
        <button class="ghost sm" data-msrm="${esc(s.id)}">${MS.sure === s.id ? mxL("Sure? Click again") : mxL("Remove")}</button></div>
      <div class="ms-u"><span class="sub">${mxL("Play it in")}</span>
        <select class="mx-sel" data-msug="${esc(s.id)}" aria-label="${esc(mxL("Play it in"))}">${gs.map(g => `<option value="${esc(g)}" ${u.g === g ? "selected" : ""}>${esc(g === "all" ? mxL("All genres") : g)}</option>`).join("")}</select>
        <span class="sub">${mxL("as")}</span>${roleSel}
        <select class="mx-sel" data-msuw="${esc(s.id)}" aria-label="${esc(mxL("How often"))}">${MS_W.map(([w, l]) => `<option value="${w}" ${u.w === w ? "selected" : ""}>${esc(mxL(l))}</option>`).join("")}</select>
        <button class="go small ms-go" data-msuse="${esc(s.id)}" ${s.plays ? "" : "disabled"}>${mxL("Use it")}</button>
        <button class="ghost sm" data-mstry="${esc(s.id)}" ${s.plays ? "" : "disabled"} title="${esc(mxL("Opens your newest beat in Edit a beat with this sound in place - press Make the new version to hear it"))}">${mxL("Hear it in a beat")}</button></div>
      <div class="ms-uses">${used.length ? `<span class="sub">${mxL("Used in:")}</span>${uses}`
        : `<span class="ms-unused">${mxL("Not used anywhere yet - choose where it plays and press Use it")}</span>`}</div></div>`;
  }).join("") || `<p class="sub">${mxL("Nothing yet - save a sound in the editor above, or import one.")}</p>`;
  const mine = `<section class="glass mx-card"><h3>${mxL("Your sounds")}</h3>
    <p class="sub">${mxL("They show up in Create and in the Mixer under Yours. The producer's review treats them as your choice, and tells you if they pull a beat away from its genre.")}</p>${rows}</section>`;
  return editor + imp + mine;
}

function msPickHTML() {   // the same categorized picker as + Add, choosing the sound to start from - or a drum (20 Dec)
  const tabs = `<div class="mx-seg ms-src">${[["inst", "Instruments"], ["drum", "Drums"]].map(([v, l]) => `<button class="chip ${MS.src === v ? "on" : ""}" data-mssrc="${v}">${mxL(l)}</button>`).join("")}</div>`;
  if (MS.src === "drum") {
    const kits = MS.dpart === "808" ? MS.f808 : MS.kits;
    return `<div class="pick-panel mx-ipick">${tabs}
      <div class="pick-fams">${MS_DRUMS.map(([p, l]) => `<button class="chip ${MS.dpart === p ? "on" : ""}" data-msdpart="${p}">${mxL(l)}</button>`).join("")}</div>
      <p class="sub">${mxL(MS.dpart === "808" ? "Pick the 808 to start from" : "Pick the kit to start from")}</p>
      <div class="pick-grid">${kits.map(k => { const b = `drum:${MS.dpart}:${k}`; return `<button class="chip ${MS.base === b ? "on" : ""}" data-msbase="${esc(b)}" data-no-tr>${esc(k.replace(/_/g, " "))}</button>`; }).join("")
        || `<span class="sub">${mxL("No drum kits on this PC yet")}</span>`}</div></div>`;
  }
  const left = mxChoices("lead").filter(c => !String(c.id).startsWith("my_"));
  const fams = [...new Set(left.map(c => c.fam || "Yours"))];
  const order = window.IP_FAMS || [];
  fams.sort((a, b) => (order.indexOf(a) + 1 || 99) - (order.indexOf(b) + 1 || 99));
  const q = MS.pkQ.trim().toLowerCase();
  const items = left.filter(c => (!MS.pkFam || (c.fam || "Yours") === MS.pkFam) && (!MS.pkFeel || String(c.feel || "").split(" ").includes(MS.pkFeel))
    && (!q || c.name.toLowerCase().includes(q)));
  const fchip = (v, l, on) => `<button class="chip ${on ? "on" : ""}" data-mspkfam="${esc(v)}">${l}</button>`;
  return `<div class="pick-panel mx-ipick" data-pv-genre="${esc(mxParent(MX.genre))}">${tabs}
    <div class="pick-top"><input id="ms-pk-q" placeholder="${esc(mxL("Search instruments…"))}" value="${esc(MS.pkQ)}" spellcheck="false">
      <span class="sub">${esc(mxL("Hover an instrument to hear it (keyboard: P)"))}</span></div>
    <div class="pick-fams">${fchip("", esc(mxL("All")), !MS.pkFam)}${fams.map(f => fchip(f, esc(mxL(f)), MS.pkFam === f)).join("")}</div>
    <div class="pick-feels"><span class="sub">${mxL("Feel")}</span>${(window.IP_FEELS || []).map(([v, l]) => `<button class="chip ip-feel ${MS.pkFeel === v ? "on" : ""}" data-mspkfeel="${v}">${mxL(l)}</button>`).join("")}</div>
    <div class="pick-grid">${items.map(c => `<button class="chip ${MS.base === c.id ? "on" : ""}" data-msbase="${esc(c.id)}" data-pv-kind="inst" data-pv-name="${esc(c.id)}" data-no-tr>${esc(c.name)}</button>`).join("")
      || `<span class="sub">${mxL("Nothing matches - try another feel or family")}</span>`}</div></div>`;
}

async function msSaveScope(g) {   // the Mixer settings of one genre or style (or all), saved right away
  const T = mxTarget(g);
  await mxFlush();   // a Mixer change still on its way goes first
  const r = await api("/api/mixer/save", {genre: g, inst: T.inst || {}, volume: T.volume || {}, mute: T.mute || [], rules: T.rules || {}, feel: T.feel || {}});
  if (r.ok) { MX.cfg = r.settings; toast(mxL("Saved - your next {0} beats use it", g === "all" ? mxL("beats") : g)); }
  else toast(mxL("Couldn't save") + (r.why ? ": " + mxL(r.why) : ""));
  return !!r.ok;
}

function msWire(el) {
  const on = (sel, ev, fn) => el.querySelectorAll(sel).forEach(x => x.addEventListener(ev, fn));
  const redraw = () => mxDraw();
  on("[data-mspick]", "click", () => { MS.pick = !MS.pick; redraw(); });
  on("[data-mspkfam]", "click", e => { MS.pkFam = e.currentTarget.dataset.mspkfam; redraw(); });
  on("[data-mspkfeel]", "click", e => { const v = e.currentTarget.dataset.mspkfeel; MS.pkFeel = MS.pkFeel === v ? "" : v; redraw(); });
  const pq = el.querySelector("#ms-pk-q");
  if (pq) pq.oninput = () => { MS.pkQ = pq.value; const p = pq.selectionStart; redraw(); const q2 = $("#ms-pk-q"); if (q2) { q2.focus(); q2.setSelectionRange(p, p); } };
  on("[data-msbase]", "click", e => { msSetBase(e.currentTarget.dataset.msbase); MS.pick = false; if (!MS.editId) MS.name = ""; redraw(); });
  on("[data-mssrc]", "click", e => { MS.src = e.currentTarget.dataset.mssrc; redraw(); });
  on("[data-msdpart]", "click", e => { MS.dpart = e.currentTarget.dataset.msdpart; redraw(); });
  on("[data-mssl]", "input", e => {
    const k = e.currentTarget.dataset.mssl, v = +e.currentTarget.value, neutral = (msSliders()[k] || [0, 1, 0])[2];
    if (v === neutral) delete MS.r[k]; else MS.r[k] = v;
    const row = e.currentTarget.closest(".ms-sl"), b = row.querySelector("b");
    row.classList.toggle("moved", v !== neutral);
    b.textContent = v === neutral ? "·" : msShown(k, v);
  });
  on("[data-mssl]", "change", () => { if (MS.playing) msListen(true); const rs = $("[data-msreset]"); if (rs) rs.disabled = !Object.keys(MS.r).length; });
  on("[data-mslayer]", "change", e => {
    const v = e.currentTarget.value;
    if (v) { MS.r.layer_kit = v; if (!MS.r.layer) MS.r.layer = 0.5; } else { delete MS.r.layer_kit; delete MS.r.layer; }
    redraw(); if (MS.playing) msListen(true);
  });
  on("[data-msplay]", "click", () => msListen(false));
  on("[data-msreset]", "click", () => { MS.r = {}; redraw(); });
  on("[data-msname]", "input", e => { MS.name = e.currentTarget.value; el.querySelectorAll("[data-mssave]").forEach(b => b.disabled = !(MS.base && MS.name.trim())); });
  on("[data-mssave]", "click", async e => {
    const upd = e.currentTarget.dataset.mssave === "update";
    const r = await api("/api/mine/save", {base: MS.base, name: MS.name, recipe: MS.r, id: upd ? MS.editId : ""});
    if (!r.ok) return toast(mxL("Couldn't save") + (r.why ? ": " + mxL(r.why) : ""));
    const isNew = !upd;
    if (r.name) MS.name = r.name;                                            // (renamed if he already had that name)
    toast(isNew ? mxL("Saved: {0} - now choose where it plays (below)", MS.name) : mxL("Saved: {0}", MS.name), 4200);
    if (msOwnFile()) MS.base = MS.base.replace(/my_.*$/, r.id);               // (the new sound has its own copy of the recording)
    MS.editId = r.id; MS.flash = r.id;
    await msLoad(); await mxLoad();
    const row = document.querySelector(`[data-msrow="${CSS.escape(r.id)}"]`); if (row) row.scrollIntoView({behavior: "smooth", block: "center"});
  });
  on("[data-msedit]", "click", e => {
    const s = MS.list.find(x => x.id === e.currentTarget.dataset.msedit); if (!s) return;
    MS.base = s.type === "drum" ? `drum:${s.part}:${s.kit}` : s.base; MS.r = {...(s.recipe || {})}; MS.editId = s.id; MS.name = s.name; MS.pick = false;
    if (s.type === "drum") { MS.src = "drum"; MS.dpart = s.part; }
    redraw(); const ed = $(".ms-ed"); if (ed) ed.scrollIntoView({behavior: "smooth", block: "start"});
  });
  on("[data-pvsound]", "click", e => { if (window.pvPlay) pvPlay("inst", e.currentTarget.dataset.pvsound, mxParent(MX.genre)); });
  on("[data-msren]", "click", async e => {
    const id = e.currentTarget.dataset.msren;
    if (MS.ren === id) {
      const inp = el.querySelector(`[data-msrenin="${CSS.escape(id)}"]`);
      if (inp && inp.value.trim()) {
        const r = await api("/api/mine/rename", {id, name: inp.value});
        if (!r.ok) toast(mxL("Couldn't save") + (r.why ? ": " + mxL(r.why) : ""));
        await msLoad(); await mxLoad();
      }
      MS.ren = ""; return redraw();
    }
    MS.ren = id; redraw(); const inp = el.querySelector(`[data-msrenin="${CSS.escape(id)}"]`); if (inp) inp.focus();
  });
  on("[data-msrm]", "click", async e => {
    const id = e.currentTarget.dataset.msrm;
    if (MS.sure !== id) { MS.sure = id; return redraw(); }
    MS.sure = "";
    const r = await api("/api/mine/remove", {id});
    if (r.ok) {
      for (const x of msUses(id)) {   // and out of the Mixer settings that used it
        const T = mxTarget(x.g);
        delete T.inst[x.role][id]; if (!Object.keys(T.inst[x.role]).length) delete T.inst[x.role];
        await msSaveScope(x.g);
      }
      if (MS.editId === id) { MS.editId = ""; }
      if (msOwnFile() && MS.base.endsWith(":" + id)) { MS.base = ""; MS.r = {}; }
      toast(mxL("Removed - imported files were moved to the _to_delete folder, not deleted"));
    } else toast(mxL("Couldn't do that") + (r.why ? ": " + mxL(r.why) : ""));
    await msLoad(); await mxLoad();
  });
  on("[data-msug]", "change", e => { MS.use[e.currentTarget.dataset.msug].g = e.currentTarget.value; });
  on("[data-msur]", "change", e => { MS.use[e.currentTarget.dataset.msur].role = e.currentTarget.value; });
  on("[data-msuw]", "change", e => { MS.use[e.currentTarget.dataset.msuw].w = +e.currentTarget.value; });
  on("[data-msuse]", "click", async e => {
    const id = e.currentTarget.dataset.msuse, u = MS.use[id], s = MS.list.find(x => x.id === id) || {};
    const T = mxTarget(u.g);
    T.inst = T.inst || {}; (T.inst[u.role] = T.inst[u.role] || {})[id] = u.w;
    if (!await msSaveScope(u.g)) return mxLoad();   // not saved: show what the studio really has
    MS.flash = "";
    const part = s.skind && s.skind !== "melodic" ? msPartName(u.role) : mxPart(u.role);
    toast(mxL("{0} now plays as the {1} in {2} ({3})", s.name || id, mxL(part).toLowerCase(), u.g === "all" ? mxL("every beat") : u.g, mxL(mxWLabel(u.w)).toLowerCase()), 5200);
    redraw();
  });
  on("[data-mstry]", "click", async e => {   // straight into Edit a beat: his newest beat with this sound in place
    const id = e.currentTarget.dataset.mstry, u = MS.use[id] || {}, s = MS.list.find(x => x.id === id) || {};
    const beats = (typeof BEATS !== "undefined" ? BEATS : []).filter(b => b.mixer);
    const pickB = (u.g && u.g !== "all" && beats.find(b => String(b.genre || "").toLowerCase() === mxParent(u.g))) || beats[0];
    if (!pickB) return toast(mxL("No beats to try it on yet - make a beat first"));
    MX.tab = "beat"; MX.info = null; mxDraw();
    await mxLoadBeat(pickB.name);
    const I = MX.info || {};
    if (!I.ok) return mxDraw();
    if (s.skind === "drum" || s.skind === "808") {
      if (s.skind === "808" && !I.parts.some(p => p.inst === "808")) toast(mxL("This beat has no 808 - pick another beat"));
      else MX.ed.drums[s.skind === "808" ? "808" : s.part] = id;
    } else {
      const parts = I.parts.filter(p => p.inst && p.part !== "bass").map(p => p.part);
      const role = parts.includes(u.role) ? u.role : parts.includes("lead") ? "lead" : parts[0];
      if (role) MX.ed.inst[role] = id;
    }
    mxDraw();
    toast(mxL("Press Make the new version to hear {0} in this beat", s.name || id), 5200);
  });
  on("[data-msunuse]", "click", async e => {
    const [id, g, role] = e.currentTarget.dataset.msunuse.split("|");
    const T = mxTarget(g);
    if (T && T.inst && T.inst[role]) { delete T.inst[role][id]; if (!Object.keys(T.inst[role]).length) delete T.inst[role]; }
    await msSaveScope(g); redraw();
  });
  // ---- import
  on("[data-mslegal]", "change", e => { if (e.currentTarget.checked) { try { localStorage.setItem("mineLegalOk", "1"); } catch (_) {} redraw(); } });
  on("[data-msfile]", "click", e => { const i = $(e.currentTarget.dataset.msfile === "1" ? "#ms-f1" : "#ms-fN"); if (i) i.click(); });
  ["#ms-f1", "#ms-fN"].forEach(sel => { const i = el.querySelector(sel); if (i) i.onchange = () => {
    const fs = [...i.files].filter(f => /\.(wav|flac|ogg|mp3|aiff?|m4a)$/i.test(f.name));
    MS.imp.files = fs; MS.imp.report = null;
    if (!MS.imp.name && fs.length) MS.imp.name = (sel === "#ms-fN" && fs[0].webkitRelativePath ? fs[0].webkitRelativePath.split("/")[0] : fs[0].name.replace(/\.[^.]+$/, "")).slice(0, 40);
    if (!fs.length) toast(mxL("No audio files there (WAV, FLAC, OGG, MP3, AIFF)"));
    MS.imp.hint = ""; MS.imp.guessing = null;
    if (sel === "#ms-f1" && fs.length) msGuess(fs[0]);
    redraw();
  }; });
  on("[data-msipart]", "click", e => { MS.imp.part = e.currentTarget.dataset.msipart; redraw(); });
  on("[data-msiname]", "input", e => { MS.imp.name = e.currentTarget.value; const b = $("[data-msimport]"); if (b) b.disabled = !(MS.imp.files && MS.imp.files.length && MS.imp.name.trim()) || !!MS.imp.guessing; });
  on("[data-mskind]", "click", e => { MS.imp.kind = e.currentTarget.dataset.mskind; redraw(); });
  on("[data-msimport]", "click", async () => {
    const I = MS.imp, part = msImpPart(), fs = (I.files || []).slice(0, part === "inst" ? 128 : 9);   // (a drum has 8 strokes at most: with a ninth the studio says so)
    const tok = Math.random().toString(36).slice(2, 12) + Date.now().toString(36);
    let n = 0;
    for (const f of fs) {
      I.busy = mxL("Sending {0}/{1}…", ++n, fs.length); redraw();
      if (f.size > 60 * 1024 * 1024) continue;
      try { await fetch(`/api/mine/upload?tok=${tok}&fn=${encodeURIComponent(f.name)}`, {method: "POST", body: f}); } catch (_) {}
    }
    I.busy = mxL("Checking the sounds…"); redraw();
    const r = await api("/api/mine/import", {tok, name: I.name, kind: part === "inst" ? I.kind : part});
    I.busy = ""; I.report = {...r, name: I.name};
    if (r.ok) { I.files = null; I.name = I.part = I.hint = ""; await msLoad(); await mxLoad(); } else redraw();
  });
}

async function msGuess(f) {   // lights the button of the drum the file probably is; a click on another one wins
  if (f.size > 8 * 1024 * 1024) return;   // (no single hit is that big)
  const I = MS.imp;
  let r = {};
  I.guessing = f;                         // (Import waits: he sees what is lit before he presses it)
  try { r = await (await fetch(`/api/mine/guess?fn=${encodeURIComponent(f.name)}`, {method: "POST", body: f})).json(); } catch (_) {}
  if (I.guessing !== f) return;           // he picked something else meanwhile
  I.guessing = null; I.hint = r.part || "";
  mxDraw();
}

function msListen(restart) {
  if (MS.playing && !restart) { if (window.pvStop) pvStop(); MS.playing = false; return mxDraw(); }
  if (!MS.base || !window.pvPlayUrl) return;
  const g = mxParent(MX.genre);
  const url = `/api/mine/preview?base=${encodeURIComponent(MS.base)}&r=${encodeURIComponent(JSON.stringify(MS.r))}&genre=${encodeURIComponent(g)}`;
  if (window.pvStop) pvStop();
  MS.playing = true;
  pvPlayUrl(url, () => { MS.playing = false; const b = $("[data-msplay]"); if (b) b.textContent = "▶ " + mxL("Listen"); });
  const b = $("[data-msplay]"); if (b) b.textContent = "■ " + mxL("Stop");
}
