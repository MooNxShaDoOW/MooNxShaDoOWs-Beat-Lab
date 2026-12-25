// MooNxShaDoOW's Beat Lab - THE Create page (19 Dec: "friends got confused by the box - make it only clicking, fool proof").
// Everything is picked by clicking; the only thing ever typed is a YouTube link (with a Paste button). Every choice comes
// from the studio's own catalog (/api/catalog: genres, moods, instruments by family); the panel writes the exact English
// request the studio understands, and shows the person a plain summary of what they'll get instead.
"use strict";
const B = {action: "beat", genres: [], style: "", n: 1, moods: [], instr: [], bpm: 0, key: "", early: false, best: false, follow: false,
           link: "", changes: [], amt: {}, target: "", checkWhat: "last", fam: "", feel: "", q: "", pickOpen: false, sending: false};
let CAT = null;
const ACTIONS = [
  ["beat", "New beat", "Pick genres, mood and sound", "M12 5v14M5 12h14"],
  ["like", "Beat like a song", "A new beat in the style of a song you link", "M4 12h4l3-7 4 14 3-7h2"],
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
const NOTES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"];
const LIMITS = {genresBeat: 3, genresRemix: 3, moods: 2, instrBeat: 3, instrRemix: 3, instrSwap: 4};

async function loadCatalog() {
  if (CAT && CAT.ready && !CAT.warming) return CAT;   // a warm-up list (no engine yet) is fetched again later
  const c = await api("/api/catalog");
  if (c && c.ready) { CAT = c; if ((c.genres || []).length) GENRES.splice(0, GENRES.length, ...c.genres); }   // Ctrl+K offers the same genres
  return CAT;
}
// a song link the studio can use: YouTube (youtube.com / music.youtube.com / youtu.be / shorts), and since 21 Dec - for when
// YouTube blocks downloads - Spotify, Apple Music and Deezer (found by name on SoundCloud) and SoundCloud itself
const isLink = s => /^(https?:\/\/)?((www|m|music)\.)?(youtube\.com\/(watch\?\S*v=|shorts\/|live\/)[\w-]{6,}|youtu\.be\/[\w-]{6,})\S*$/i.test((s || "").trim())
  || /^(https?:\/\/)?(open\.spotify\.com\/(intl-[\w-]+\/)?track\/[\w]{10,}|music\.apple\.com\/\S+[?&]i=\d+|(www\.)?deezer\.com\/(\w{2}\/)?track\/\d+|(www\.|m\.)?soundcloud\.com\/[\w-]+\/[\w-]+)\S*$/i.test((s || "").trim());
const hasBeat = () => typeof BEATS !== "undefined" && BEATS.length > 0;
const listEn = a => a.length <= 1 ? (a[0] || "") : a.slice(0, -1).join(", ") + " and " + a[a.length - 1];

// ---- the styles inside a genre (23 Dec: Jersey club, Detroit, Chicago drill, jerk ...) - the studio's own list, for one picked genre
const stylesOf = () => (B.action === "beat" && B.genres.length === 1 && CAT && (CAT.styles || {})[B.genres[0]]) || [];
const styleOn = () => stylesOf().some(s => s.name === B.style) ? B.style : "";
function stylesField() {
  const st = stylesOf();
  return st.length ? `<div class="b-f"><label>${t("Style (optional)")}</label><div class="chips small">${st.map(s =>
    `<button class="chip ${B.style === s.name ? "on" : ""}" data-bs="${esc(s.name)}" data-no-tr title="${esc(s.say)}">${esc(s.name)}</button>`).join("")}</div></div>` : "";
}

// ---- the request, in the studio's own English (always what the rules know)
function sentence() {
  const g = B.genres, link = B.link.trim() && !/^https?:/i.test(B.link.trim()) ? "https://" + B.link.trim() : B.link.trim();
  const tail = () => (B.bpm ? `, ${B.bpm} bpm` : "") + (B.key ? `, in ${B.key}` : "") + (B.early ? ", hook early" : "") + (B.best ? ", best quality" : "");
  switch (B.action) {
    case "beat": {
      const mood = B.moods.length ? B.moods.join(" ") + " " : "";
      const withI = B.instr.length ? ` with ${listEn(B.instr)}` : "";
      if (g.length > 1) return `make ${g.length} ${mood}beats: ${g.join(", ")}${withI}${tail()}`;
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
      return B.changes.length ? `make it ${B.changes.map(c => amtWord(c) + c).join(", ")}` : "make it <change>";
    }
    case "check": return B.checkWhat === "link" ? `check ${link || "<link>"}` : "check it";
  }
  return "";
}
function problem() {
  const needLink = ["like", "remix", "swap"].includes(B.action) || (B.action === "check" && B.checkWhat === "link");
  if (needLink && !B.link.trim()) return t("Paste a song link to continue");
  if (needLink && !isLink(B.link)) return t("That isn't a song link - copy it with the Share button on YouTube, Spotify, Apple Music, Deezer or SoundCloud");
  if ((B.action === "change" || (B.action === "check" && B.checkWhat === "last")) && !hasBeat()) return t("Make a beat first - then you can change or check it");
  if (B.action === "beat" && !B.genres.length) return t("Pick a genre");
  if (B.action === "remix" && !B.genres.length) return t("Pick a genre");
  if (B.action === "swap" && !B.instr.length) return t("Pick at least one instrument");
  if (B.action === "change" && !B.changes.length) return t("Pick what to change");
  return "";
}

// ---- what the person will get, in plain words (the studio's own English stays behind the scenes)
function summary() {
  const g = B.genres, bits = [];
  const extras = () => [...B.moods, ...B.instr, B.bpm ? B.bpm + " BPM" : "", B.key, B.early ? t("Hook early") : "", B.best ? t("Best quality") : ""].filter(Boolean);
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
      return q ? t(q[1]) : B.changes.length ? t("Your beat") + ": " + B.changes.map(c => t((CHANGES.find(x => x[0] === c) || [c, c])[1])
        + (B.amt[c] ? " (" + t((AMTS.find(a => a[0] === B.amt[c]) || ["", ""])[1]).toLowerCase() + ")" : "")).join(", ") : "";
    }
    case "check": return B.checkWhat === "link" ? t("The team checks the song") : t("The team checks your last beat");
  }
  return "";
}

// ---- pieces
const chip = (val, label, on, attr) => `<button class="chip ${on ? "on" : ""}" ${attr}="${esc(val)}" data-no-tr>${esc(label)}</button>`;
function genresField(max) {
  const gs = (CAT && CAT.genres) || GENRES;
  const lab = max > 1 ? t("Genres - up to {0} (one beat each)", max) : t("Genre");
  return `<div class="b-f"><label>${lab}</label><div class="chips">${gs.map(g => chip(g, g, B.genres.includes(g), "data-bg")).join("")}</div></div>`;
}
function moodsField(lbl) {
  const ms = (CAT && CAT.moods) || [];
  return ms.length ? `<div class="b-f"><label>${lbl || t("Mood (optional)")}</label><div class="chips small">${ms.map(m => chip(m, m, B.moods.includes(m), "data-bm")).join("")}</div></div>` : "";
}
function instrField(max, required) {
  const sel = B.instr.map(i => `<span class="pick-pill" data-no-tr>${esc(i)}<button data-rm="${esc(i)}" title="×">×</button></span>`).join("");
  let panel = "";
  if (B.pickOpen && CAT) {
    const fams = CAT.instruments;
    const q = B.q.trim().toLowerCase();
    // the chosen genre(s) first: their own instruments (genre_instruments.py)
    const forG = [...new Set(B.genres.flatMap(g => (CAT.by_genre || {})[g] || []))];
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
    panel = `<div class="pick-panel" data-pv-genre="${esc(B.genres[0] || "")}">
      <div class="pick-top"><input id="b-q" placeholder="${esc(t("Search instruments…"))}" value="${esc(B.q)}" spellcheck="false">
        <span class="sub">${t("Pick up to {0}", max)} · ${B.instr.length}/${max}</span></div>
      <div class="pick-listen"><span class="pick-hint">${t("Hover an instrument to hear it")}</span>${window.pvVolHTML ? pvVolHTML() : ""}</div>
      <div class="pick-fams">${genreTab}${chip("", t("All"), !B.fam, "data-fam")}${fams.map(f => chip(f.family, t(f.family), B.fam === f.family, "data-fam")).join("")}</div>
      <div class="pick-feels"><span class="sub">${t("Feel")}</span>${feels}</div>
      <div class="pick-grid">${items.map(([, i]) => iChip(i)).join("") || `<span class="sub">${t("Nothing matches - try another feel or family")}</span>`}</div>
    </div>`;
  }
  return `<div class="b-f"><label>${required ? t("Instruments") : t("Instruments (optional)")}</label>
    <div class="pick-row">${sel}<button class="ghost sm" id="b-pick">${B.pickOpen ? t("Done") : "+ " + t("Choose instruments")}</button></div>${panel}</div>`;
}
const linkField = () => {
  const st = !B.link.trim() ? "" : isLink(B.link) ? "ok" : "bad";
  return `<div class="b-f"><label>${t("Song link (YouTube, Spotify, Apple Music, Deezer or SoundCloud)")}</label>
  <div class="b-link ${st}"><input id="b-link" class="b-in" placeholder="${esc(t("Paste a song link"))}" value="${esc(B.link)}" spellcheck="false" dir="ltr" autocomplete="off">
    <button class="ghost sm" id="b-paste">${t("Paste")}</button>${B.link ? `<button class="ghost sm" id="b-clear" title="${esc(t("Clear"))}">×</button>` : ""}
    <i class="b-link-st">${st === "ok" ? "✓" : st === "bad" ? "!" : ""}</i></div></div>`;
};
const toggle = (k, label) => `<label class="tg"><input type="checkbox" data-bt="${k}" ${B[k] ? "checked" : ""}><span></span>${t(label)}</label>`;
function tempoKeyField() {
  return `<div class="b-f two">
    <div><label>${t("Tempo")}</label><div class="tempo"><button class="chip ${B.bpm ? "" : "on"}" id="b-bpm-auto">${t("Auto")}</button>
      <input type="range" id="b-bpm" min="60" max="180" step="1" value="${B.bpm || 140}" dir="ltr" ${B.bpm ? "" : "class='off'"}><b data-no-tr>${B.bpm ? B.bpm + " BPM" : ""}</b></div></div>
    <div><label>${t("Key")}</label><select id="b-key" class="b-in" data-no-tr><option value="">${esc(t("Auto"))}</option>
      ${NOTES.flatMap(n => [n + "m", n]).map(k => `<option ${k === B.key ? "selected" : ""}>${k}</option>`).join("")}</select></div></div>`;
}

function drawBuilder() {
  const el = $("#builder"); if (!el) return;
  let body = "";
  if (B.action === "beat") body = genresField(LIMITS.genresBeat) + stylesField()
      + (B.genres.length <= 1 ? `<div class="b-f"><label>${t("How many")}</label><div class="chips">${[1, 2, 3].map(n => chip(n, n, B.n === n, "data-bn")).join("")}</div></div>` : "")
      + moodsField() + instrField(LIMITS.instrBeat, false) + tempoKeyField()
      + `<div class="b-f toggles">${toggle("early", "Hook early")}${toggle("best", "Best quality")}</div>`;
  if (B.action === "like") body = linkField() + genresField(1) + `<div class="b-f toggles">${toggle("follow", "Follow it closely")}${toggle("best", "Best quality")}</div>`
      + `<p class="sub b-tip">${t(B.follow ? "Follow it closely: the beat plays the song's chords and follows where its verses and hooks fall - the melody is always the studio's own"
                                          : "Uses the song's tempo, key and feel. Turn on Follow it closely to also use its chords and song layout")}</p>`;
  if (B.action === "remix") body = linkField() + genresField(LIMITS.genresRemix) + (B.genres.length <= 1 ? instrField(LIMITS.instrRemix, false) : "");
  if (B.action === "swap") body = linkField() + instrField(LIMITS.instrSwap, true) + moodsField();
  if (B.action === "change") body = !hasBeat() ? `<div class="b-f"><p class="sub">${t("Make a beat first - then you can change it here.")}</p></div>`
    : `<div class="b-f"><label>${t("A new version")}</label><div class="chips">${QUICK.map(([v, l]) => `<button class="chip ${B.changes.includes(v) ? "on" : ""}" data-bc="${v}">${t(l)}</button>`).join("")}</div></div>
       <div class="b-f"><label>${t("Or change something")}</label><div class="chips">${CHANGES.map(([v, l]) => `<button class="chip ${B.changes.includes(v) ? "on" : ""}" data-bc="${v}">${t(l)}</button>`).join("")}</div></div>
       ${B.changes.some(c => CHANGES.some(x => x[0] === c)) ? `<div class="b-f"><label>${t("How much?")}</label><div class="b-amts">${B.changes.filter(c => CHANGES.some(x => x[0] === c)).map(c =>
         `<div class="b-amt"><span>${t(CHANGES.find(x => x[0] === c)[1])}</span><div class="chips">${AMTS.map(([v, l]) => `<button class="chip sm ${(B.amt[c] || "") === v ? "on" : ""}" data-bamt="${esc(c)}|${v}">${t(l)}</button>`).join("")}</div></div>`).join("")}</div></div>` : ""}
       ${B.target && BEATS.some(b => b.name === B.target) ? `<p class="sub b-tip">${t("For")}: <b>${esc(niceName(changeTarget(), B.target))}</b> <button class="ghost sm" id="b-untarget">${t("Pick another beat")}</button></p>` : ""}
       <div class="b-tip b-mx"><span class="sub">${t("Want exact control (volumes, instruments, a new melody)? Use the Mixer.")}</span>${changeTarget() && changeTarget().mixer ? `<button class="ghost sm" id="b-mx">${t("Open in the Mixer")}</button>` : ""}</div>`;
  if (B.action === "check") body = `<div class="b-f"><div class="chips">${[["last", "My last beat"], ["link", "A song (link)"]].map(([v, l]) => `<button class="chip ${B.checkWhat === v ? "on" : ""}" data-bw="${v}">${t(l)}</button>`).join("")}</div></div>` + (B.checkWhat === "link" ? linkField() : "");
  const why = problem(), sum = summary();
  el.innerHTML = `<div class="b-head"><b>${t("What do you want to do?")}</b><span class="sub">${t("Pick it step by step - nothing to type")}</span></div>
    <div class="b-acts">${ACTIONS.map(([k, title, sub, ic]) => `<button class="b-act ${B.action === k ? "on" : ""}" data-ba="${k}">
      <svg viewBox="0 0 24 24"><path d="${ic}"/></svg><b>${t(title)}</b><small>${t(sub)}</small>${EXPERIMENTAL.includes(k) ? `<em class="b-exp">${t("Experimental")}</em>` : ""}</button>`).join("")}</div>
    ${EXPERIMENTAL.includes(B.action) ? `<p class="b-exp-note">${t("Experimental: results vary from song to song - new beats are the main event. Songs near the genre's tempo work best.")}</p>` : ""}
    <div class="b-body">${body}</div>
    <div class="b-foot"><div class="b-preview">${why ? `<span class="b-why">${esc(why)}</span>` : `<small>${t("You'll get")}</small><span class="b-sum" data-no-tr>${esc(sum)}</span>`}</div>
      <button class="go b-next" id="b-go" ${why || B.sending ? "disabled" : ""}><span>${t(BUSY ? "Queue it" : "Make it")}</span><svg viewBox="0 0 24 24"><path d="M5 12h13M13 6l6 6-6 6"/></svg></button></div>`;
  wireBuilder(el);
}

function wireBuilder(el) {
  const redraw = () => drawBuilder();
  el.querySelectorAll("[data-ba]").forEach(b => b.onclick = () => {
    const a = b.dataset.ba; if (a === B.action) return;
    B.action = a; B.pickOpen = false;
    if (a === "like" && B.genres.length > 1) B.genres = B.genres.slice(0, 1);
    if (a === "swap") B.genres = [];
    B.instr = B.instr.slice(0, a === "swap" ? LIMITS.instrSwap : a === "remix" ? LIMITS.instrRemix : LIMITS.instrBeat);
    redraw();
  });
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
    redraw();
  });
  el.querySelectorAll("[data-bamt]").forEach(b => b.onclick = () => {   // how much of one change (22 Dec: was data-bm - it took over the Mood chips' clicks)
    const [c, v] = b.dataset.bamt.split("|"); if (v) B.amt[c] = v; else delete B.amt[c]; redraw();
  });
  const unt = el.querySelector("#b-untarget"); if (unt) unt.onclick = () => { B.target = ""; redraw(); };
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
  if (clr) clr.onclick = () => { B.link = ""; redraw(); };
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
      if (B.action === "change" && B.target && BEATS.some(b => b.name === B.target) && typeof runMod === "function") {   // came from that beat's wand
        runMod(summary(), txt, BEATS.find(b => b.name === B.target)); sent = true;
      } else if (B.action === "change" && typeof whichBeat === "function")   // which beat? (last, or pick one) - cleared once one is picked
        whichBeat(summary(), txt, BEATS[0].name, () => { resetBuilder(); drawBuilder(); });
      else sent = (await run(txt)) !== false;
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
                    link: "", changes: [], amt: {}, target: "", checkWhat: "last", fam: "", feel: "", q: "", pickOpen: false});
}

// the builder IS the Create page: always open (19 Dec - the typing box is gone)
async function openBuilder(action) {
  if (action) { B.action = action; B.pickOpen = action === "swap"; }
  drawBuilder();             // drawn at once with the built-in genre list...
  await loadCatalog();       // ...then again with the studio's catalog (moods, instruments)
  drawBuilder();
}
window.openBuilder = openBuilder;
window.drawBuilder = drawBuilder;
openBuilder();
