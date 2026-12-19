// MooNxShaDoOW's Beat Lab - MY SOUNDS, the Mixer's third tab (19 Dec, MooNxShaDoOW: "change how an instrument sounds and
// save it as an extra" + "let users add their instruments - their choice, their responsibility").
//   Sound editor  start from any studio sound, move the sliders, listen, "Save as" -> a new sound of yours (a recipe)
//   Import        your own audio: one file (played across the keyboard) or a folder of notes - checked, kept on this PC
//   Your sounds   listen, edit, rename, remove, and "Use in" a genre (or all) in a part, as often as you like
// Everything here is the user's: it shows up in Create and the Mixer under "Yours".
"use strict";
const MS = {list: null, sliders: null, base: "", r: {}, editId: "", name: "", pick: false, pkFam: "", pkFeel: "", pkQ: "",
            imp: {name: "", kind: "auto", files: null, busy: "", report: null}, use: {}, sure: "", ren: "", playing: false};
const MS_SL = [   // key, label, left word, right word
  ["tone", "Tone", "Darker", "Brighter"], ["attack", "Attack", "As recorded", "Slow swell"], ["length", "Length", "Shorter", "Longer"],
  ["octave", "Octave", "Lower", "Higher"], ["width", "Width", "Centred", "Wide"], ["drive", "Drive", "Clean", "Gritty"],
  ["room", "Room", "Dry", "Big"], ["vibrato", "Vibrato", "Still", "Wobbly"], ["level", "Level", "Quieter", "Louder"]];
const MS_ROLES = [["chords", "Chords"], ["lead", "Lead melody"], ["counter", "Counter melody"], ["pad", "Pad"], ["double", "Layer"], ["arp", "Arp"]];
const MS_W = [[0.5, "Less"], [1, "Normal"], [2, "More"], [100, "Always"]];
const msLegalOk = () => { try { return localStorage.getItem("mineLegalOk") === "1"; } catch (_) { return false; } };

async function msLoad() {
  const d = await api("/api/mine");
  if (d && d.ok) { MS.list = d.sounds; MS.sliders = d.sliders; }
  else MS.list = [];
}

function msVal(k) {
  const sl = (MS.sliders || {})[k] || [0, 1, 0];
  return MS.r[k] ?? sl[2];
}

function msUses(id) {   // where the Mixer settings use this sound: [{g, role, w}]
  const c = MX.cfg || {}, out = [];
  const scan = (g, T) => Object.entries((T && T.inst) || {}).forEach(([role, w]) => { if (w && id in w) out.push({g, role, w: w[id]}); });
  scan("all", c.all);
  Object.entries(c.genres || {}).forEach(([g, T]) => scan(g, T));
  return out;
}

function msHTML() {
  if (!MS.list) return `<p class="sub">${mxL("Loading…")}</p>`;
  const nameOf = id => (mxChoices("lead").find(c => c.id === id) || {name: id}).name;
  // ---- the Sound editor
  const sliders = MS_SL.map(([k, lab, lo, hi]) => {
    const [mn, mx, neutral] = (MS.sliders || {})[k] || [0, 1, 0];
    const v = msVal(k), step = k === "octave" ? 1 : k === "level" ? 0.5 : 0.05;
    const shown = k === "octave" ? (v > 0 ? "+" : "") + v : k === "level" ? (v > 0 ? "+" : "") + (+v).toFixed(1) + " dB"
      : k === "length" ? "×" + (+v).toFixed(2) : Math.round((k === "tone" ? v : v) * 100) + (k === "tone" ? "" : "%");
    return `<div class="ms-sl ${v !== neutral ? "moved" : ""}"><label>${mxL(lab)}</label><small>${mxL(lo)}</small>
      <input type="range" min="${mn}" max="${mx}" step="${step}" value="${v}" data-mssl="${k}" ${MS.base ? "" : "disabled"} dir="ltr">
      <small>${mxL(hi)}</small><b data-no-tr>${v === neutral ? "·" : esc(shown)}</b></div>`;
  }).join("");
  const baseBtn = `<button class="chip ${MS.pick ? "on" : ""}" data-mspick>${MS.base ? esc(nameOf(MS.base)) + " ▾" : "+ " + mxL("Pick a sound to start from")}</button>`;
  const picker = MS.pick ? msPickHTML() : "";
  const editing = MS.editId && (MS.list.find(s => s.id === MS.editId) || {}).name;
  const editor = `<section class="glass mx-card ms-ed"><h3>${mxL("Sound editor")}</h3>
    <p class="sub">${mxL("Start from any of the studio's sounds, shape it, listen, and save it as a sound of your own. The original stays as it is.")}</p>
    <div class="mx-row"><label>${mxL("Start from")}</label><div class="mx-chips">${baseBtn}${editing ? `<span class="sub">${mxL("Editing {0}", esc(editing))}</span>` : ""}</div></div>
    ${picker}
    <div class="ms-sls">${sliders}</div>
    <div class="ms-act">
      <button class="primary sm" data-msplay ${MS.base ? "" : "disabled"}>${MS.playing ? "■ " + mxL("Stop") : "▶ " + mxL("Listen")}</button>
      <button class="ghost sm" data-msreset ${Object.keys(MS.r).length ? "" : "disabled"}>${mxL("Reset sliders")}</button>
      <span class="mx-sp"></span>
      <input class="b-in ms-name" data-msname placeholder="${esc(mxL("Name your sound"))}" value="${esc(MS.name)}" maxlength="40" spellcheck="false">
      ${editing ? `<button class="ghost sm" data-mssave="update" ${MS.base && MS.name.trim() ? "" : "disabled"}>${mxL("Save changes")}</button>` : ""}
      <button class="primary sm" data-mssave="new" ${MS.base && MS.name.trim() ? "" : "disabled"}>${mxL("Save as new sound")}</button>
    </div></section>`;
  // ---- import
  const I = MS.imp;
  const legal = `<div class="ms-legal"><b>${mxL("Before you import")}</b>
      <p>${mxL("Only import sounds you have the right to use. You are responsible for the sounds you import and for what you make with them - the Beat Lab doesn't check where a sound comes from and takes no responsibility for it.")}</p>
      <p>${mxL("Your files stay on this PC. They are never uploaded, and never included when you share your Mixer settings.")}</p>
      <label class="tg"><input type="checkbox" data-mslegal><span></span>${mxL("I understand - these are my choice and my responsibility")}</label></div>`;
  const rep = I.report ? `<div class="ms-rep ${I.report.ok ? "ok" : "bad"}">${I.report.ok
      ? `<b>${mxL("Added: {0}", esc(I.report.name || ""))}</b> · ${mxL(I.report.kind === "sustain" ? "Held notes" : "Rings out")}`
      : `<b>${mxL("Not added")}</b> - ${esc(mxL(I.report.why || ""))}`}
      ${(I.report.warnings || []).map(w => `<p class="mx-warn">${esc(mxL(w))}</p>`).join("")}
      <ul>${(I.report.files || []).map(f => `<li><span data-no-tr>${esc(f.file)}</span>${f.note ? ` → <b data-no-tr>${esc(f.note)}</b>` : ""}${(f.problems || []).length
        ? `<em>${f.problems.map(p => esc(mxL(p))).join(" · ")}</em>` : (f.ok === false ? "" : ` <i class="ok">✓</i>`)}</li>`).join("")}</ul></div>` : "";
  const nFiles = I.files ? I.files.length : 0;
  const imp = `<section class="glass mx-card"><h3>${mxL("Import your own instrument")}</h3>
    <p class="sub">${mxL("One recording of a note (the studio plays it across the keyboard), or a folder of notes (best: one file per note, named like C4.wav). WAV, FLAC, OGG, MP3 or AIFF.")}</p>
    ${msLegalOk() ? `<div class="ms-act">
      <input type="file" id="ms-f1" accept=".wav,.flac,.ogg,.mp3,.aif,.aiff,.m4a,audio/*" hidden>
      <input type="file" id="ms-fN" webkitdirectory multiple hidden>
      <button class="ghost sm" data-msfile="1">${mxL("Choose a file")}</button><button class="ghost sm" data-msfile="N">${mxL("Choose a folder of notes")}</button>
      ${nFiles ? `<span class="sub">${mxL("{0} files", nFiles)}</span>` : ""}</div>
      <div class="ms-act"><input class="b-in ms-name" data-msiname placeholder="${esc(mxL("Name your instrument"))}" value="${esc(I.name)}" maxlength="40" spellcheck="false">
        <div class="mx-seg">${[["auto", "Auto"], ["decay", "Rings out"], ["sustain", "Held notes"]].map(([v, l]) => `<button class="chip ${I.kind === v ? "on" : ""}" data-mskind="${v}">${mxL(l)}</button>`).join("")}</div>
        <button class="primary sm" data-msimport ${nFiles && I.name.trim() && !I.busy ? "" : "disabled"}>${I.busy ? esc(I.busy) : mxL("Import")}</button></div>${rep}`
      : legal}</section>`;
  // ---- your sounds
  const gs = ["all", ...(MX.genres || [])];
  const rows = MS.list.map(s => {
    const u = MS.use[s.id] || (MS.use[s.id] = {g: MX.genre || "all", role: "lead", w: 2});
    const uses = msUses(s.id).map(x => `<span class="ms-use" data-no-tr>${esc(x.g === "all" ? mxL("All genres") : x.g)} · ${esc(mxL(mxPart(x.role)))} · ${esc(mxL(mxWLabel(x.w)))}<i data-msunuse="${esc(s.id)}|${esc(x.g)}|${esc(x.role)}" title="${esc(mxL("Remove"))}">×</i></span>`).join("");
    const what = s.type === "variant" ? mxL("Edited from {0}", s.base_name || s.base) : mxL("Imported · {0} notes", s.files || 1);
    return `<div class="ms-row ${s.plays ? "" : "off"}">
      <div class="ms-h">${MS.ren === s.id ? `<input class="b-in ms-name" data-msrenin="${esc(s.id)}" value="${esc(s.name)}" maxlength="40">`
        : `<b data-no-tr>${esc(s.name)}</b>`}<small>${esc(what)}${s.plays ? "" : " · " + mxL("can't play on this PC")}</small>
        <span class="mx-sp"></span>
        <button class="mx-play" data-pvsound="${esc(s.id)}" title="${esc(mxL("Listen"))}">▶</button>
        ${s.type === "variant" ? `<button class="ghost sm" data-msedit="${esc(s.id)}">${mxL("Edit")}</button>` : ""}
        <button class="ghost sm" data-msren="${esc(s.id)}">${MS.ren === s.id ? mxL("Done") : mxL("Rename")}</button>
        <button class="ghost sm" data-msrm="${esc(s.id)}">${MS.sure === s.id ? mxL("Sure? Click again") : mxL("Remove")}</button></div>
      <div class="ms-u"><span class="sub">${mxL("Use in")}</span>
        <select class="mx-sel" data-msug="${esc(s.id)}">${gs.map(g => `<option value="${esc(g)}" ${u.g === g ? "selected" : ""}>${esc(g === "all" ? mxL("All genres") : g)}</option>`).join("")}</select>
        <select class="mx-sel" data-msur="${esc(s.id)}">${MS_ROLES.map(([r, l]) => `<option value="${r}" ${u.role === r ? "selected" : ""}>${esc(mxL(l))}</option>`).join("")}</select>
        <select class="mx-sel" data-msuw="${esc(s.id)}">${MS_W.map(([w, l]) => `<option value="${w}" ${u.w === w ? "selected" : ""}>${esc(mxL(l))}</option>`).join("")}</select>
        <button class="chip" data-msuse="${esc(s.id)}" ${s.plays ? "" : "disabled"}>+ ${mxL("Add")}</button>${uses}</div></div>`;
  }).join("") || `<p class="sub">${mxL("Nothing yet - save a sound in the editor above, or import one.")}</p>`;
  const mine = `<section class="glass mx-card"><h3>${mxL("Your sounds")}</h3>
    <p class="sub">${mxL("They show up in Create and in the Mixer under Yours. The producer's review treats them as your choice, and tells you if they pull a beat away from its genre.")}</p>${rows}</section>`;
  return editor + imp + mine;
}

function msPickHTML() {   // the same categorized picker as + Add, choosing the sound to start from
  const left = mxChoices("lead").filter(c => !String(c.id).startsWith("my_"));
  const fams = [...new Set(left.map(c => c.fam || "Yours"))];
  const order = window.IP_FAMS || [];
  fams.sort((a, b) => (order.indexOf(a) + 1 || 99) - (order.indexOf(b) + 1 || 99));
  const q = MS.pkQ.trim().toLowerCase();
  const items = left.filter(c => (!MS.pkFam || (c.fam || "Yours") === MS.pkFam) && (!MS.pkFeel || String(c.feel || "").split(" ").includes(MS.pkFeel))
    && (!q || c.name.toLowerCase().includes(q)));
  const fchip = (v, l, on) => `<button class="chip ${on ? "on" : ""}" data-mspkfam="${esc(v)}">${l}</button>`;
  return `<div class="pick-panel mx-ipick" data-pv-genre="${esc(MX.genre === "all" ? "" : MX.genre)}">
    <div class="pick-top"><input id="ms-pk-q" placeholder="${esc(mxL("Search instruments…"))}" value="${esc(MS.pkQ)}" spellcheck="false">
      <span class="sub">${esc(mxL("Hover an instrument to hear it"))}</span></div>
    <div class="pick-fams">${fchip("", esc(mxL("All")), !MS.pkFam)}${fams.map(f => fchip(f, esc(mxL(f)), MS.pkFam === f)).join("")}</div>
    <div class="pick-feels"><span class="sub">${mxL("Feel")}</span>${(window.IP_FEELS || []).map(([v, l]) => `<button class="chip ip-feel ${MS.pkFeel === v ? "on" : ""}" data-mspkfeel="${v}">${mxL(l)}</button>`).join("")}</div>
    <div class="pick-grid">${items.map(c => `<button class="chip ${MS.base === c.id ? "on" : ""}" data-msbase="${esc(c.id)}" data-pv-kind="inst" data-pv-name="${esc(c.id)}" data-no-tr>${esc(c.name)}</button>`).join("")
      || `<span class="sub">${mxL("Nothing matches - try another feel or family")}</span>`}</div></div>`;
}

async function msSaveScope(g) {   // the Mixer settings of one genre (or all), saved right away
  const c = MX.cfg || (MX.cfg = {genres: {}});
  const T = g === "all" ? (c.all = c.all || {}) : ((c.genres = c.genres || {})[g] = c.genres[g] || {});
  const r = await api("/api/mixer/save", {genre: g, inst: T.inst || {}, volume: T.volume || {}, mute: T.mute || [], rules: T.rules || {}, feel: T.feel || {}});
  if (r.ok) { MX.cfg = r.settings; toast(mxL("Saved - your next {0} beats use it", g === "all" ? mxL("beats") : g)); }
  else toast(mxL("Couldn't save") + (r.why ? ": " + r.why : ""));
}

function msWire(el) {
  const on = (sel, ev, fn) => el.querySelectorAll(sel).forEach(x => x.addEventListener(ev, fn));
  const redraw = () => mxDraw();
  on("[data-mspick]", "click", () => { MS.pick = !MS.pick; redraw(); });
  on("[data-mspkfam]", "click", e => { MS.pkFam = e.currentTarget.dataset.mspkfam; redraw(); });
  on("[data-mspkfeel]", "click", e => { const v = e.currentTarget.dataset.mspkfeel; MS.pkFeel = MS.pkFeel === v ? "" : v; redraw(); });
  const pq = el.querySelector("#ms-pk-q");
  if (pq) pq.oninput = () => { MS.pkQ = pq.value; const p = pq.selectionStart; redraw(); const q2 = $("#ms-pk-q"); if (q2) { q2.focus(); q2.setSelectionRange(p, p); } };
  on("[data-msbase]", "click", e => { MS.base = e.currentTarget.dataset.msbase; MS.pick = false; if (!MS.editId) MS.name = ""; redraw(); });
  on("[data-mssl]", "input", e => {
    const k = e.currentTarget.dataset.mssl, v = +e.currentTarget.value, neutral = ((MS.sliders || {})[k] || [0, 1, 0])[2];
    if (v === neutral) delete MS.r[k]; else MS.r[k] = v;
    const row = e.currentTarget.closest(".ms-sl"), b = row.querySelector("b");
    row.classList.toggle("moved", v !== neutral);
    b.textContent = v === neutral ? "·" : k === "octave" ? (v > 0 ? "+" : "") + v : k === "level" ? (v > 0 ? "+" : "") + v.toFixed(1) + " dB"
      : k === "length" ? "×" + v.toFixed(2) : Math.round(v * 100) + (k === "tone" ? "" : "%");
  });
  on("[data-mssl]", "change", () => { if (MS.playing) msListen(true); const rs = $("[data-msreset]"); if (rs) rs.disabled = !Object.keys(MS.r).length; });
  on("[data-msplay]", "click", () => msListen(false));
  on("[data-msreset]", "click", () => { MS.r = {}; redraw(); });
  on("[data-msname]", "input", e => { MS.name = e.currentTarget.value; el.querySelectorAll("[data-mssave]").forEach(b => b.disabled = !(MS.base && MS.name.trim())); });
  on("[data-mssave]", "click", async e => {
    const upd = e.currentTarget.dataset.mssave === "update";
    const r = await api("/api/mine/save", {base: MS.base, name: MS.name, recipe: MS.r, id: upd ? MS.editId : ""});
    if (!r.ok) return toast(mxL("Couldn't save") + (r.why ? ": " + mxL(r.why) : ""));
    toast(mxL("Saved: {0} - it's in Yours now", MS.name));
    MS.editId = r.id;
    await msLoad(); await mxLoad();
  });
  on("[data-msedit]", "click", e => {
    const s = MS.list.find(x => x.id === e.currentTarget.dataset.msedit); if (!s) return;
    MS.base = s.base; MS.r = {...(s.recipe || {})}; MS.editId = s.id; MS.name = s.name; MS.pick = false;
    redraw(); const ed = $(".ms-ed"); if (ed) ed.scrollIntoView({behavior: "smooth", block: "start"});
  });
  on("[data-pvsound]", "click", e => { if (window.pvPlay) pvPlay("inst", e.currentTarget.dataset.pvsound, MX.genre === "all" ? "" : MX.genre); });
  on("[data-msren]", "click", async e => {
    const id = e.currentTarget.dataset.msren;
    if (MS.ren === id) {
      const inp = el.querySelector(`[data-msrenin="${CSS.escape(id)}"]`);
      if (inp && inp.value.trim()) { await api("/api/mine/rename", {id, name: inp.value}); await msLoad(); await mxLoad(); }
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
        const c = MX.cfg, T = x.g === "all" ? c.all : c.genres[x.g];
        delete T.inst[x.role][id]; if (!Object.keys(T.inst[x.role]).length) delete T.inst[x.role];
        await msSaveScope(x.g);
      }
      if (MS.editId === id) { MS.editId = ""; }
      toast(mxL("Removed - imported files were moved to the _to_delete folder, not deleted"));
    }
    await msLoad(); await mxLoad();
  });
  on("[data-msug]", "change", e => { MS.use[e.currentTarget.dataset.msug].g = e.currentTarget.value; });
  on("[data-msur]", "change", e => { MS.use[e.currentTarget.dataset.msur].role = e.currentTarget.value; });
  on("[data-msuw]", "change", e => { MS.use[e.currentTarget.dataset.msuw].w = +e.currentTarget.value; });
  on("[data-msuse]", "click", async e => {
    const id = e.currentTarget.dataset.msuse, u = MS.use[id];
    const c = MX.cfg || (MX.cfg = {genres: {}});
    const T = u.g === "all" ? (c.all = c.all || {}) : ((c.genres = c.genres || {})[u.g] = c.genres[u.g] || {});
    T.inst = T.inst || {}; (T.inst[u.role] = T.inst[u.role] || {})[id] = u.w;
    await msSaveScope(u.g); redraw();
  });
  on("[data-msunuse]", "click", async e => {
    const [id, g, role] = e.currentTarget.dataset.msunuse.split("|");
    const c = MX.cfg, T = g === "all" ? c.all : c.genres[g];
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
    redraw();
  }; });
  on("[data-msiname]", "input", e => { MS.imp.name = e.currentTarget.value; const b = $("[data-msimport]"); if (b) b.disabled = !(MS.imp.files && MS.imp.files.length && MS.imp.name.trim()); });
  on("[data-mskind]", "click", e => { MS.imp.kind = e.currentTarget.dataset.mskind; redraw(); });
  on("[data-msimport]", "click", async () => {
    const I = MS.imp, fs = (I.files || []).slice(0, 128);
    const tok = Math.random().toString(36).slice(2, 12) + Date.now().toString(36);
    let n = 0;
    for (const f of fs) {
      I.busy = mxL("Sending {0}/{1}…", ++n, fs.length); redraw();
      if (f.size > 60 * 1024 * 1024) continue;
      try { await fetch(`/api/mine/upload?tok=${tok}&fn=${encodeURIComponent(f.name)}`, {method: "POST", body: f}); } catch (_) {}
    }
    I.busy = mxL("Checking the sounds…"); redraw();
    const r = await api("/api/mine/import", {tok, name: I.name, kind: I.kind});
    I.busy = ""; I.report = {...r, name: I.name};
    if (r.ok) { I.files = null; I.name = ""; await msLoad(); await mxLoad(); } else redraw();
  });
}

function msListen(restart) {
  if (MS.playing && !restart) { if (window.pvStop) pvStop(); MS.playing = false; return mxDraw(); }
  if (!MS.base || !window.pvPlayUrl) return;
  const g = MX.genre === "all" ? "" : MX.genre;
  const url = `/api/mine/preview?base=${encodeURIComponent(MS.base)}&r=${encodeURIComponent(JSON.stringify(MS.r))}&genre=${encodeURIComponent(g)}`;
  if (window.pvStop) pvStop();
  MS.playing = true;
  pvPlayUrl(url, () => { MS.playing = false; const b = $("[data-msplay]"); if (b) b.textContent = "▶ " + mxL("Listen"); });
  const b = $("[data-msplay]"); if (b) b.textContent = "■ " + mxL("Stop");
}
