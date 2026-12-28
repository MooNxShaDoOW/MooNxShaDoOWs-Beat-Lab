// MooNxShaDoOW's Beat Lab - the interface. Talks only to the local studio (127.0.0.1).
"use strict";
const $ = s => document.querySelector(s), $$ = s => [...document.querySelectorAll(s)];
const api = async (p, body) => {
  try {
    const r = await fetch(p, body === undefined ? {} : {method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify(body)});
    return await r.json();
  } catch (e) { return {}; }
};
const toast = (t, ms = 2600) => { const e = $("#toast"); e.textContent = t; e.classList.add("on"); clearTimeout(e._t); e._t = setTimeout(() => e.classList.remove("on"), ms); };
const esc = s => String(s ?? "").replace(/[&<>"]/g, c => ({"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;"}[c]));
const mmss = s => { s = Math.max(0, Math.round(s || 0)); return `${Math.floor(s / 60)}:${String(s % 60).padStart(2, "0")}`; };
const toSec = t => { const m = String(t || "").match(/(\d+):(\d+)/); return m ? +m[1] * 60 + +m[2] : null; };
const gradeCls = g => g == null ? "" : g >= 7 ? "g1" : g >= 5 ? "g2" : "g3";
const gradeCol = g => g == null ? "var(--dim)" : g >= 7 ? "var(--good)" : g >= 5 ? "var(--mid)" : "var(--bad)";
const cssv = n => getComputedStyle(document.body).getPropertyValue(n).trim();
const fileName = p => String(p || "").split(/[\\/]/).pop();
const art = g => /^[aeiou]|^r&b/.test(g) ? "an" : "a";

const GENRES = ["trap", "drill", "rage", "plugg", "phonk", "g-funk", "boom bap", "lo-fi", "hip hop", "r&b", "pop"];   // the composer's 11
// ---------------------------------------------------------------- navigation
const VIEWS = ["create", "library", "mixer", "insights", "ratings", "health", "settings", "guide"];
// page history, like Explorer and browsers: mouse Back/Forward (buttons 4/5) and Alt+Left/Right
let CUR_VIEW = "create";
const VIEW_BACK = [], VIEW_FWD = [];
function goBack() {
  if (!$("#modal").classList.contains("hidden")) { if (!$("#modal").classList.contains("locked")) $("#modal").classList.add("hidden"); return; }
  if (!$("#palette").classList.contains("hidden")) { closePalette(); return; }
  if (VIEW_BACK.length) { VIEW_FWD.push(CUR_VIEW); show(VIEW_BACK.pop(), true); }
}
function goForward() { if (VIEW_FWD.length) { VIEW_BACK.push(CUR_VIEW); show(VIEW_FWD.pop(), true); } }
["mousedown", "mouseup", "auxclick"].forEach(ev => window.addEventListener(ev, e => {
  if (e.button !== 3 && e.button !== 4) return;
  e.preventDefault(); e.stopPropagation();   // never the browser's own history (that would leave the studio)
  if (ev === "mouseup") (e.button === 3 ? goBack : goForward)();
}, true));
window.addEventListener("keydown", e => {
  if (e.altKey && (e.key === "ArrowLeft" || e.key === "ArrowRight")) { e.preventDefault(); e.stopPropagation(); (e.key === "ArrowLeft" ? goBack : goForward)(); }
  if (e.key === "BrowserBack") { e.preventDefault(); goBack(); }
  if (e.key === "BrowserForward") { e.preventDefault(); goForward(); }
}, true);
function show(v, fromHistory) {
  if (!fromHistory && v !== CUR_VIEW) { VIEW_BACK.push(CUR_VIEW); VIEW_FWD.length = 0; if (VIEW_BACK.length > 50) VIEW_BACK.shift(); }
  CUR_VIEW = v;
  $$(".nav").forEach(b => b.classList.toggle("on", b.dataset.view === v));
  $$(".view").forEach(s => s.classList.toggle("on", s.id === "v-" + v));
  if (v === "library" || v === "ratings") loadBeats();
  if (v === "create" && window.drawBuilder) drawBuilder();   // the Mixer's length may have changed
  if (v === "insights") loadInsights();
  if (v === "guide" && window.drawGuide) drawGuide();
  if (v === "mixer" && window.mxLoad) { mxLoad(); loadBeats().then(() => { if (CUR_VIEW === "mixer" && window.MX && MX.tab === "beat") mxDraw(); }); }
  if (v === "health" && !$("#fc-body").innerHTML) loadFolder();
  if (v === "settings" && window.drawConnect) drawConnect();
  $("main").scrollTop = 0;
  const tv = $("#tb-view"); if (tv) tv.textContent = t(v[0].toUpperCase() + v.slice(1));
}
$$(".nav").forEach(b => b.onclick = () => show(b.dataset.view));
$$("[data-goto]").forEach(b => b.onclick = () => show(b.dataset.goto));
function greet() {
  // the name in its own direction (19 Dec: in Arabic the '?' after a Latin name jumped to the wrong side: '?MooNxShaDoOW')
  const rtl = document.documentElement.dir === "rtl";
  const h = new Date().getHours(), n = `<bdi>${esc((SET && SET.nickname) || t("producer"))}</bdi>`;
  const [a, b] = h < 5 ? [t("Late session,"), `${n}${rtl ? "؟" : "?"}`] : h < 12 ? [`${t("Morning,")} ${n}.`, t("Let's cook.")] : h < 18 ? [`${t("Afternoon,")} ${n}.`, t("What are we making?")] : [`${t("Evening,")} ${n}.`, t("What are we making?")];
  $("#greet").innerHTML = `${a}<span class="grad"> ${b}</span>`;
}

// ---------------------------------------------------------------- the request (19 Dec: no typing box - everything is clicked,
// in the builder (builder.js), the next-step chips, the library and the Mixer; this only sends it)
let origin = "create", BUSY = false;
async function run(text, from = "create") {
  text = String(text || "").trim();
  if (!text) { toast("Pick what to make first"); return false; }
  if (/<link>|<genre>|<instruments>|<change>/.test(text)) { toast("Paste the YouTube link first"); return false; }
  const r = await api("/api/run", {text, queue: from === "create" || from === "mod"});
  if (!r.ok) { toast(r.why === "busy" ? "The studio is busy - try again when it's done" : (r.why ? t(r.why) : "Couldn't start"), r.why && r.why !== "busy" ? 6000 : 2600); return false; }
  origin = from === "mod" ? "create" : from;   // a change from the chooser / library: shown and queued like a new request (refused = the running job keeps its place)
  if (r.waiting) toast("Got it - it starts by itself as soon as the engine is ready");
  else if (r.queued) toast(t("Queued #{0} - it starts right after the current job", r.queued));
  else if (from === "create" || from === "mod") { $("#results").innerHTML = ""; $("#next").classList.add("hidden"); }
  poll();
  return true;   // sent (the Create page then starts fresh - 19 Dec)
}
$("#stop").onclick = async () => { await api("/api/stop", {}); toast("Stopping at the next step…"); };
$("#q-clear").onclick = async () => { await api("/api/queue", {clear: true}); poll(); };
$("#wave").innerHTML = Array.from({length: 26}, (_, i) => `<b style="animation-delay:${(i * 0.07) % 1.1}s"></b>`).join("");

// ---------------------------------------------------------------- status loop (fast while working, slow when idle or hidden)
let shownN = 0, wasLoading = true, gotFirst = false, SET = {}, PROFILES = {}, wasRunning = false, pollT = null;
async function poll() {
  clearTimeout(pollT);
  const s = await api("/api/status");
  if (s && s.loading !== undefined) { if (window.newVersion && newVersion(s.version)) return; render(s); } else offline();
  pollT = setTimeout(poll, document.hidden ? 5000 : (s && (s.running || s.loading) ? 1000 : 3000));
}
function offline() { const st = $("#status"); st.className = "status err"; st.querySelector("span").textContent = "offline"; }
document.addEventListener("visibilitychange", () => { if (!document.hidden) poll(); });
function render(s) {
  const st = $("#status");
  BUSY = !!s.running; document.body.classList.toggle("working", BUSY);
  st.className = "status " + (s.load_error ? "err" : s.loading ? "" : s.running ? "busy" : "ready");
  st.querySelector("span").textContent = s.load_error ? "error" : s.loading ? "warming up" : s.running ? "working" : "ready";
  $("#warm").classList.toggle("hidden", !s.loading || !!s.load_error);
  if (BUSY !== !!render._busy && window.drawBuilder) drawBuilder();   // 'Make it' <-> 'Queue it'
  render._busy = BUSY;
  if (s.load_error && wasLoading) $("#results").innerHTML = `<div class="glass msg err">${esc(t("The studio didn't start:"))}\n${esc(t(s.load_error))}</div>`;
  if (!gotFirst) { gotFirst = true; SET = s.settings || {}; PROFILES = s.profiles || {}; applySettings(); loadBeats(); }   // no engine needed
  if (wasLoading && !s.loading) { wasLoading = false; if (s.queue && s.queue.length === 0 && s.running) toast("The engine is ready - starting your request"); }
  $("#working").classList.toggle("hidden", !(s.running && origin === "create"));
  document.title = s.running ? `● ${mmss(s.elapsed)} · MooNxShaDoOW's Beat Lab` : "MooNxShaDoOW's Beat Lab";
  titleJob(s);
  if (s.running) {
    $("#wk-title").textContent = sayReq(s.text);
    $("#wk-stage").textContent = t(s.stopping ? "stopping…" : (s.stage || "working"));
    $("#wk-time").textContent = mmss(s.elapsed);
    const pr = $(".progress");
    if (s.eta) {
      pr.classList.remove("indet");
      $("#wk-bar").style.width = Math.min(97, s.elapsed / s.eta * 100) + "%";
      const left = s.eta - s.elapsed;
      $("#wk-eta").textContent = " · " + (left > 5 ? t("about {0} left", mmss(left)) : t("almost done"));
    } else { pr.classList.add("indet"); $("#wk-eta").textContent = " · " + t("learning how long this takes"); }
    $("#wk-steps").innerHTML = (s.timeline || []).map(([l, at]) => `<li>${esc(t(l))}<b>${mmss(at)}</b></li>`).join("");
    if (origin === "health") $("#health-out").textContent = `${t("Working…")} ${mmss(s.elapsed)}`;
  }
  const q = s.queue || [];
  $("#queue").classList.toggle("hidden", !q.length);
  $("#q-list").innerHTML = q.map((x, i) => `<li><span dir="auto">${esc(sayReq(x))}</span><button data-qi="${i}" title="Remove from the queue">×</button></li>`).join("");
  $$("#q-list [data-qi]").forEach(b => b.onclick = async () => { await api("/api/queue", {remove_text: q[+b.dataset.qi]}); poll(); });   // by its words: the line may have moved on
  // the newest FINISHED job - also when a queued request already started right after it
  const fin = (s.last && s.last.n > shownN && s.last.card) ? s.last
            : (!s.running && s.card && s.n > shownN ? {n: s.n, card: s.card, removed: s.removed} : null);
  if (fin) {
    shownN = fin.n;
    if (origin === "health") $("#health-out").textContent = fin.card.text;
    else { renderResult(fin.card); suggestNext(fin.card); }
    const rm = fin.removed || [], stoppedJob = /^STOPPED/m.test((fin.card && fin.card.text) || "") || rm.length;
    if (wasRunning && stoppedJob) toast(rm.length ? t("Stopped - the unfinished beat was deleted") + (rm.length > 1 ? ` (${rm.length})` : "") : "Stopped");
    else if (wasRunning) { done(fin.card); if (s.running && !fin.card.error) toast(t("Done - now making: {0}", sayReq(s.text))); }
    loadBeats();
  }
  wasRunning = !!s.running;
  if (s.calib) st.title = t("Learning the genres: {0}/{1}", s.calib.done, s.calib.total);
}
setTimeout(poll, 50);

// a job finished: soft chime + a Windows notification when the window is in the background
function chime() {
  try {
    const a = new (window.AudioContext || window.webkitAudioContext)(), t = a.currentTime;
    [[659.3, 0], [987.8, .12]].forEach(([f, d]) => {
      const o = a.createOscillator(), g = a.createGain();
      o.type = "sine"; o.frequency.value = f; o.connect(g); g.connect(a.destination);
      g.gain.setValueAtTime(0, t + d); g.gain.linearRampToValueAtTime(.1, t + d + .02); g.gain.exponentialRampToValueAtTime(.0001, t + d + .9);
      o.start(t + d); o.stop(t + d + 1);
    });
  } catch (e) {}
}
function done(card) {
  const tk = (card.takes || [])[0], msg = card.error ? t("Couldn't do that") : card.export ? t("Export is ready") : tk ? [fileName(tk.file) || t("Done"), opinionOf(tk)].filter(Boolean).join(" · ") : t("Done");
  if (SET.chime !== "off" && !card.error) chime();
  if (SET.notify !== "off" && document.hidden && "Notification" in window) {
    const go = () => new Notification("MooNxShaDoOW's Beat Lab", {body: msg, icon: "/ui/icon.png", silent: true});
    if (Notification.permission === "granted") go(); else if (Notification.permission !== "denied") Notification.requestPermission().then(p => p === "granted" && go());
  }
  toast(msg, 4000);
}

// ---------------------------------------------------------------- results
// the score is Beat Lab's own opinion, and its weakest point always stands next to it (b: a beat of the library or a take)
const weakOf = b => b.hoq == null ? "" : b.fix ? t("Weakest point: {0}", trFix(b.fix)) : t("No important weak point");
const opinionOf = b => b.hoq == null ? "" : `${t("Beat Lab's own opinion")}: ${b.hoq}/10 · ${weakOf(b)}`;
const IC = {
  album: '<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="8.5"/><circle cx="12" cy="12" r="2.5"/></svg>',
  pen: '<svg viewBox="0 0 24 24"><path d="M4 20h4L19 9l-4-4L4 16z"/><path d="M13.5 6.5l4 4"/></svg>',
  play: '<svg viewBox="0 0 24 24"><path d="M7 5l12 7-12 7z"/></svg>',
  mic: '<svg viewBox="0 0 24 24"><rect x="9" y="3" width="6" height="11" rx="3"/><path d="M5.5 11.5a6.5 6.5 0 0 0 13 0M12 18v3"/></svg>',
  doc: '<svg viewBox="0 0 24 24"><path d="M6 3h9l3 3v15H6z M9 10h6M9 14h6M9 18h4"/></svg>',
  word: '<svg viewBox="0 0 24 24"><path d="M5 4h14v16H5z M8 8l1.5 8 2.5-6 2.5 6L16 8"/></svg>',
  eye: '<svg viewBox="0 0 24 24"><path d="M2 12s4-7 10-7 10 7 10 7-4 7-10 7S2 12 2 12z"/><circle cx="12" cy="12" r="3"/></svg>',
  wand: '<svg viewBox="0 0 24 24"><path d="M4 20 15 9"/><path d="m14 4 1 2.5L17.5 7 15 8l-1 2.5L13 8l-2.5-1L13 6z"/><path d="M19 13l.6 1.4L21 15l-1.4.6L19 17l-.6-1.4L17 15l1.4-.6z"/></svg>',
  export: '<svg viewBox="0 0 24 24"><path d="M12 15V4M8 7.5 12 3.5l4 4"/><path d="M5 12v7.5h14V12"/></svg>',
  folder: '<svg viewBox="0 0 24 24"><path d="M3 6.5A1.5 1.5 0 0 1 4.5 5h4l2 2.2h9A1.5 1.5 0 0 1 21 8.7v9.8a1.5 1.5 0 0 1-1.5 1.5h-15A1.5 1.5 0 0 1 3 18.5z"/></svg>',
  list: '<svg viewBox="0 0 24 24"><path d="M4 6h16M4 12h16M4 18h16"/></svg>',
  grid: '<svg viewBox="0 0 24 24"><path d="M4 4h7v7H4zM13 4h7v7h-7zM4 13h7v7H4zM13 13h7v7h-7z"/></svg>'};
// 21 Dec (MooNxShaDoOW: on a 2:30 beat the coloured hook parts of the card's wave started earlier and were shorter than the
// Hook bars under it): both now use the beat's real length and each hook's real start and end ([start, end] pairs from
// the report; a lone start still means ~27 s)
function hookPairs(hks) {
  return (hks || []).map(h => Array.isArray(h) ? [+h[0], +h[1]] : [+h, +h + 27])
    .filter(([a, b]) => !isNaN(a) && !isNaN(b) && b > a);
}
function timeline(hks, len = 210) {   // every hook the studio found (a remix keeps all of the song's choruses: 3 or more)
  const hp = hookPairs(hks);
  if (!hp.length) return "";
  const pc = x => Math.max(0, Math.min(100, x / len * 100));
  return `<div class="timeline">${hp.map(([a, b], i) =>
    `<div class="hk" style="left:${pc(a)}%;width:${Math.max(0, Math.min(pc(b), 100) - pc(a))}%"></div><div class="lbl" style="left:${pc(a)}%">${t("Hook {0}", i + 1)} · ${mmss(a)}</div>`).join("")}</div>`;
}
function renderResult(card) {
  const box = $("#results");
  if (card.export) {   // 23 Dec: a finished export - what it holds and its folder, nothing else
    const x = card.export, b = BEATS.find(y => y.name === x.beat + ".mp3");
    const w = (card.warn || []).length ? `<div class="glass msg err">${esc([...new Set(card.warn.map(sayWarn))].join("\n"))}</div>` : "";
    box.innerHTML = w + `<div class="glass px-done">${IC.export}<div><b>${esc(t("Export is ready"))}</b><small data-no-tr>${esc(niceName(b, x.beat))}${x.stems ? " · " + esc(t("{0} instruments", x.stems)) : ""} · ${x.mb || 1} MB</small></div>
      <button class="go sm" data-open="${esc(x.folder)}">${esc(t("Open the folder"))}</button></div>`;
    wire(box); return;
  }
  if (!card.takes || !card.takes.length) {   // plain answers (research, health…): without the studio's internal routing line
    const txt = String(card.text || "").split("\n").filter(l => !/^studio understood:/i.test(l)).join("\n").trim();
    box.innerHTML = `<div class="glass msg ${card.error ? "err" : ""}">${esc(card.error ? sayFail(txt || card.text) : txt || card.text)}</div>`; return;
  }
  const warn = (card.warn || []).length ? `<div class="glass msg err">${esc([...new Set(card.warn.map(sayWarn))].join("\n"))}</div>` : "";   // 21 Dec: warnings on screen
  box.innerHTML = warn + card.takes.map((t, i) => {
    const name = fileName(t.file), g = t.hoq, len = toSec(t.length) || 210, lib = BEATS.find(x => x.name === name);
    const hooks = hookPairs(t.hook_secs && t.hook_secs.length ? t.hook_secs : (lib && lib.hk && lib.hk.length ? lib.hk : (t.hooks || []).map(toSec)));
    return `<div class="card glass" style="animation-delay:${i * 80}ms">
      <div class="ring" title="${esc(opinionOf(t))}" style="--v:${(g || 0) * 10};--c:${gradeCol(g)}"><div><div><b>${g ?? "-"}</b><small>Beat Lab</small></div></div></div>
      <div class="c-main">
        <div class="c-title">${esc(name || "result")}</div>
        <div class="c-fix">${esc(opinionOf(t) || t.hoq_line || "")}</div>
        <div class="c-meta">${t.length ? `<span>${T_("Length")} <b>${esc(t.length)}</b></span>` : ""}${t.team ? `<span>${T_("Team")} <b>${esc(t.team.split(" - ")[0])}</b></span>` : ""}${t.verdict ? `<span>${T_("Verdict")} <b>${esc(t.verdict.replace(/^[A-Z]+\b/, x => T_(x)))}</b></span>` : ""}${t.similarity ? `<span>${esc(t.similarity)}</span>` : ""}</div>
        ${name ? `<div class="c-wave" data-wave="${esc(name)}" data-hooks="${hooks.map(h => h.join("-")).join(",")}" data-len="${len}" title="Click to play from here"><canvas></canvas></div>` : ""}
        ${timeline(hooks, len)}
      </div>
      <div class="c-act">
        <div class="row">
          <button class="icon-btn play" title="Play" data-play="${esc(name)}">${IC.play}</button>
          <button class="icon-btn" title="Show in folder" data-reveal="${esc(name)}">${IC.folder}</button>
          <button class="icon-btn" title="Read the team report" data-read="${esc(name)}">${IC.eye}</button>
          ${t.report ? `<button class="icon-btn" title="Open the TXT report" data-open="${esc(t.report.path)}">${IC.doc}</button>` : ""}
          ${t.word ? `<button class="icon-btn" title="Open the Word report" data-open="${esc(t.word.path)}">${IC.word}</button>` : ""}
          ${name ? `<button class="icon-btn" title="Export for your music program" data-export="${esc(name)}">${IC.export}</button>` : ""}
        </div>
        ${rateBox(name)}
      </div></div>`;
  }).join("");
  wire(box);
  box.querySelectorAll("[data-wave]").forEach(drawCardWave);
}
function suggestNext(card) {
  const t = (card.takes || [])[0];
  if (!t || !t.file) { $("#next").classList.add("hidden"); return; }
  const fx = (t.fix || "").toLowerCase(), out = [["Another take", "another take"], ["Make it better", "make it better"]];
  if (/drum|punch/.test(fx)) out.push(["Punchier drums", "give it punchier drums"]);
  if (/muddy|too much bass|boomy/.test(fx)) out.push(["Less bass", "give it less bass"]);
  else if (/bass|low end/.test(fx)) out.push(["More bass", "give it more bass"]);
  if (/hook/.test(fx)) out.push(["Bigger hooks", "give it bigger hooks"]);
  if (/busy|empty|space/.test(fx)) out.push(["Emptier verses", "give it emptier verses"]);
  out.push(["Darker", "make it darker"], ["Check it", "check it"]);
  $("#next-chips").innerHTML = out.map(([l, q]) => `<button class="chip" data-q="${esc(q)}">${l}</button>`).join("");
  $$("#next-chips .chip").forEach(c => c.onclick = () => whichBeat(c.textContent, c.dataset.q, fileName(t.file)));
  $("#next").classList.remove("hidden");
}
// a request in the person's own words: the studio's English stays behind the scenes (what isn't known here is shown as it is)
const REQ_SAID = {};
const SAID_BY_BUTTONS = [[/^make .*?\bbeat like (.+?)(?:, .*)?$/, "Beat like a song"], [/^remix (.+)$/, "Remix a song"], [/^swap the instruments of (.+)$/, "Swap instruments"],
  [/^check (.{4,})$/, "Check a song"], [/^make \d+ .*?beats.*: (.+)$/, "New beat"], [/^make (?:an? |\d+ )(.*?) ?beats?\b/, "New beat"]];
function sayReq(s) {
  s = String(s || "");
  if (LANG_NOW === "en") return s;
  if (REQ_SAID[s]) return REQ_SAID[s];
  const m = MODS.find(x => s === x[1] || s.startsWith(x[1] + " "));   // "make it darker <beat>"
  if (m) { const f = s.slice(m[1].length).trim(); return t(m[0]) + (f ? ": " + niceName(BEATS.find(b => b.name === f), f) : ""); }
  for (const [rx, k] of SAID_BY_BUTTONS) { const q = s.match(rx); if (q) return t(k) + (q[1] ? ": " + q[1] : ""); }
  return s === "is everything ok?" ? t("Run health check") : s === "self test" ? t("Self test")
    : s.replace(/^(Mixer|Export)(?=: )/, x => t(x));
}
// the studio's warnings: plain sentences in every language. What ends in a computer's own words (in brackets) is said as what it means for the beat; the details stay in the report
const WARN_SAYS = ["The song's genre couldn't be found - made it as hip hop. Ask again with the genre in it to change it.", "this beat has no hook, so 'bigger hooks' was left out",
  "3 beats at a time is the most - made the first 3, ask again for the rest", "a new melody needs a beat made with the Mixer - kept the old one",
  "no new take was found for {0} - kept as before", "{0} has no style of its own in Beat Lab yet - this is a {1} beat, its closest relative"];
const WARN_MEANS = [
  [/^made this beat about (\S+) long - (\S+) needs more free memory/, "Made it about {0} long: {1} needs more free memory than this PC has right now. Closing other programs helps."],
  [/^The song's genre couldn't be confirmed online .*picked by ear: (.+?)\. Wrong\?/, "The song's genre couldn't be confirmed online, so it was picked by ear: {0}. Wrong? Choose the genre yourself and make it again."],
  [/GPU was full|ran on CPU/, "The graphics card was busy, so this ran on the processor. It took longer, the result is fine."],
  [/^(?:source|song) is \d+s, .*first (\d+)s/, "Only the first {0} seconds of the song are used."],
  [/ isn't installed - .+ kept$/, "One of the sounds you picked isn't installed, so that part kept its old sound."],
  [/^your mix: /, "Your mix is far from the usual levels. That's your choice and doesn't count in the score."],
  [/^a beat like a song keeps /, "A beat like a song keeps the song's own form and sounds. Only the parts you left out and the tag setting were used."],
  [/^none of the instruments asked for /, "None of the instruments you asked for are in the studio's kit."],
  [/^stems not saved \(/, "The stems couldn't be saved. The beat itself is fine."],
  [/^the Mixer can't edit this beat later \(/, "This beat can't be opened in the Mixer later. The beat itself is fine."],
  [/(?:failed|couldn't \S.*|not found|used)\b.*\(.*\).*(?:used|built|made|kept|played|cutting)\b/, "One step was done in a simpler way this time. The result is complete."],
  [/(?:skipped|after the mix|couldn't run|couldn't adjust the file|not written|has no title tag|not passed to the judge|couldn't be compared[^(]*|for the comparison|is played couldn't be measured|made it the normal way|weren't read|couldn't list the original's instruments|genre of the song not found) \(|^critic skipped /, "One extra step didn't run this time. The result is complete."]];
const WARN_OWN = /^your mix: | isn't installed - /;                         // in English these say more than their translation
function sayWarn(s) {
  return [...new Set(String(s || "").split("; ").map(x => {
    for (const [rx, k] of WARN_MEANS) { const m = LANG_NOW === "en" && WARN_OWN.test(x) ? null : x.match(rx); if (m) return T_(k, ...m.slice(1)); }
    for (const k of WARN_SAYS) { const m = x.match(new RegExp("^" + k.replace(/[.*+?^$()|[\]\\]/g, "\\$&").replace(/\{\d\}/g, "(.+?)") + "$")); if (m) return T_(k, ...m.slice(1)); }
    return x;
  }))].join("; ");
}
// nothing was made: what happened and what to do now, in the person's language. The computer's own reason stays below it, for a report
const FAIL_MEANS = [
  [/the song you linked couldn't be downloaded/, "The song from your link couldn't be downloaded, so nothing was made: the beat has to follow that song.", "Try the same song another way: a Spotify, Apple Music, Deezer or SoundCloud link, or the song file from your PC."],
  [/the song you linked couldn't be measured/, "The song couldn't be measured, so nothing was made. Try again, or use the song file from your PC."],
  [/the disk is almost full/, "The disk is almost full, so nothing was made. Free some space, then try again."],
  [/can't save in the beats folder/, "Beat Lab can't save in your beats folder, so nothing was made. Choose another folder in Settings, or allow this one in Windows Security."]];
function sayFail(s) {
  s = String(s || "").replace(/^ERROR:\s*/, "");
  const m = LANG_NOW === "en" ? null : FAIL_MEANS.find(x => x[0].test(s));
  if (!m) return t(s);
  const why = s.match(/^Why: .*$/m);
  return m.slice(1).map(k => T_(k)).join("\n") + (why ? "\n\n" + why[0] : "");
}
function rateBox(name, val) {
  return `<div class="rate" title="Your score - the truth the team learns from"><input type="range" min="1" max="10" step="0.5" value="${val ?? 6}" data-r="${esc(name)}" aria-label="${esc(T_("Your score"))}"><output aria-hidden="true">${val ?? "-"}</output><button class="ghost sm" data-rate="${esc(name)}">Rate</button></div>`;
}
function wire(root) {
  root.querySelectorAll("[data-play]").forEach(b => b.onclick = e => { e.stopPropagation(); play(b.dataset.play); });
  root.querySelectorAll("[data-open]").forEach(b => b.onclick = async e => { e.stopPropagation(); const r = await api("/api/open", {path: b.dataset.open}); if (!r.ok) toast("Couldn't open it"); });
  root.querySelectorAll("[data-album]").forEach(b => b.onclick = e => { e.stopPropagation(); const x = BEATS.find(y => y.name === b.dataset.album); albumPicker([b.dataset.album], x && x.album); });
  root.querySelectorAll("[data-read]").forEach(b => b.onclick = e => { e.stopPropagation(); readReport(b.dataset.read); });
  root.querySelectorAll("[data-mod]").forEach(b => b.onclick = e => { e.stopPropagation(); changeBeat(b.dataset.mod); });
  root.querySelectorAll("[data-export]").forEach(b => b.onclick = e => { e.stopPropagation(); exportBeat(b.dataset.export); });
  root.querySelectorAll("[data-write]").forEach(b => b.onclick = e => { e.stopPropagation(); writePad(b.dataset.write); });
  root.querySelectorAll("[data-voice]").forEach(b => b.onclick = e => { e.stopPropagation(); recordVoice(b.dataset.voice); });
  root.querySelectorAll("[data-reveal]").forEach(b => b.onclick = async e => { e.stopPropagation(); const r = await api("/api/reveal", {name: b.dataset.reveal}); if (!r.ok) toast("Couldn't find that file"); });
  root.querySelectorAll("input[data-r]").forEach(i => { i.onclick = e => e.stopPropagation(); i.oninput = () => i.nextElementSibling.textContent = i.value;
    i.onkeydown = e => { if (e.key === "Enter") i.parentElement.querySelector("[data-rate]").click(); }; });
  root.querySelectorAll("[data-rateopen]").forEach(c => c.onclick = e => {   // library row: your score opens the slider
    e.stopPropagation();
    const row = c.closest(".row-item"); if (!row) return;
    $$(".row-item.rating").forEach(r => r !== row && r.classList.remove("rating"));
    row.classList.toggle("rating"); c.setAttribute("aria-expanded", row.classList.contains("rating"));
    const i = row.querySelector(".rate input"); if (i && row.classList.contains("rating")) i.focus();
  });
  root.querySelectorAll("[data-rate]").forEach(b => b.onclick = async e => {
    e.stopPropagation();
    const i = b.parentElement.querySelector("input"), r = await api("/api/rate", {file: b.dataset.rate, score: +i.value});
    if (r.ok) { toast(t("Saved {0}/10 - {1} ratings now teach the team", i.value, r.ratings)); b.textContent = "Saved"; b.classList.add("ok");
      const row = b.closest(".row-item"); if (row && row.classList.contains("rating")) { row.classList.remove("rating"); row.querySelector("[data-rateopen]").focus({preventScroll: true}); } }
    else toast(window.t("Couldn't save") + (r.why ? ": " + window.t(r.why) : ""), 6000);
    loadBeats();
  });
}
async function readReport(name) {
  $("#modal-body").innerHTML = `<h2>${esc(name)}</h2><div class="skel" style="margin-top:14px"></div>`;
  $("#modal").classList.remove("hidden");
  const r = await api("/api/report?f=" + encodeURIComponent(name));
  const lib = BEATS.find(x => x.name === name) || {}, text = r.text || "", own = text.match(/Head of Quality: ([\d.]+)\/10(?: - biggest fix: (.+))?/), why = text.match(/^why: (.+)$/m);
  const it = own ? {hoq: +own[1], fix: (own[2] || "").trim()} : {};
  // what the top shows isn't repeated below it; a score further down has the same name
  const rest = text.replace(/^Head of Quality: .*\n/m, "").replace(/^why: .*\n/m, "").replace(/Head of Quality: ([\d.]+\/10)( - biggest fix:)?/g, (_, n, fx) => `Beat Lab's own opinion: ${n}${fx ? " - weakest point:" : ""}`);
  $("#modal-body").innerHTML = `<h2>${esc(name)}</h2>
    ${text ? `<div class="rp-top">${own ? `<div class="rp-own"><b>${esc(t("Beat Lab's own opinion"))}: <span class="${gradeCls(it.hoq)}">${it.hoq}/10</span></b><p>${esc(weakOf(it))}</p></div>` : ""}
      <div class="rp-you"><b>${esc(t("Your score"))}: ${lib.mine != null ? lib.mine + "/10" : "–"}</b>${lib.mine == null ? `<p>${esc(t("You haven't rated it yet"))}</p>` : ""}</div>
      ${why ? `<div class="rp-why"><b>${esc(t("Why it is this way"))}</b><p>${esc(trWhy(why[1].trim()))}</p></div>` : ""}</div>` : ""}
    <pre class="mono">${esc(rest || t("No report found for this file."))}</pre>${problemRow(lib.genre)}`;
  wireProblem($("#modal-body"));
}
// "Report a problem": GitHub's own form in the browser. Only the app's version and the genre are filled in; the person sees it all and sends it
function problemRow(genre = "") {
  const b = (kind, text) => `<button class="ghost sm" data-problem="${kind}" data-genre="${esc(genre)}">${esc(t(text))}</button>`;
  return `<div class="pb" role="group" aria-label="${esc(t("Report a problem"))}"><span><b>${esc(t("Report a problem"))}</b><small>${esc(t("A form opens on GitHub in your browser, with the app's version and the genre filled in. You see everything and send it yourself."))}</small></span>${b("broken", "Something is broken")}${b("genre", "Doesn't sound like the genre")}</div>`;
}
function wireProblem(root) {
  root.querySelectorAll("[data-problem]").forEach(b => b.onclick = async () => {
    const r = await api("/api/problem", {kind: b.dataset.problem, genre: b.dataset.genre});
    toast(t(r.ok ? "The form is open in your browser. Nothing is sent until you send it." : "Couldn't open it"), 5000);
  });
}
$("#modal-x").onclick = () => { if (!$("#modal").classList.contains("locked")) $("#modal").classList.add("hidden"); };
$("#modal").onclick = e => { if (e.target.id === "modal" && !$("#modal").classList.contains("locked")) $("#modal").classList.add("hidden"); };

// ---------------------------------------------------------------- waveforms (computed once on the PC, cached)
const PEAKS = {};
function getPeaks(name) {
  if (!PEAKS[name]) PEAKS[name] = api("/api/peaks?f=" + encodeURIComponent(name)).then(r => r.peaks || []);
  return PEAKS[name];
}
function drawWave(cv, pk, prog = 0, hooks = [], dur = 210) {
  const r = cv.getBoundingClientRect(), dpr = window.devicePixelRatio || 1;
  if (!r.width) return;
  cv.width = r.width * dpr; cv.height = r.height * dpr;
  const c = cv.getContext("2d"), W = cv.width, H = cv.height, n = pk.length || 1, bw = W / n;
  c.clearRect(0, 0, W, H);
  const g = c.createLinearGradient(0, 0, W, 0); g.addColorStop(0, cssv("--a1")); g.addColorStop(1, cssv("--a2"));
  // 19 Dec: the hooks are the sound wave itself in the theme's accent - the whole hook section, start to end (a hook is
  // [start, end] from the report, or a start with ~27 s); played = the full accent gradient, the rest of the song grey
  const hk = hookPairs(hooks);
  const acc = cssv("--a2") || "#8a5cff";
  for (let i = 0; i < n; i++) {
    const h = Math.max(1.5 * dpr, pk[i] * H * .92), x = i * bw, t_ = (i + 0.5) / n * dur;
    const inHook = hk.some(([a, b]) => t_ >= a && t_ < b);
    if (i / n <= prog) { c.globalAlpha = 1; c.fillStyle = g; }
    else if (inHook) { c.globalAlpha = .55; c.fillStyle = acc; }
    else { c.globalAlpha = 1; c.fillStyle = "rgba(255,255,255,.17)"; }
    c.fillRect(x + bw * .15, (H - h) / 2, Math.max(1, bw * .7), h);
  }
  c.globalAlpha = 1;
}
async function drawCardWave(el) {
  const pk = await getPeaks(el.dataset.wave);
  if (!pk.length) { el.remove(); return; }
  const hs = (el.dataset.hooks || "").split(",").filter(Boolean).map(x => x.split("-").map(Number));
  drawWave(el.querySelector("canvas"), pk, 0, hs.map(h => h.length > 1 ? h : h[0]), +el.dataset.len || 210);
  el.onclick = e => { const r = el.getBoundingClientRect(); play(el.dataset.wave, (e.clientX - r.left) / r.width); };
}

// ---------------------------------------------------------------- library
let BEATS = [], filt = "all", sub = "";   // filt: a genre with all its styles, sub: one style of it (or the plain genre)
// search: "g-funk", "g funk" and "GFunk" are the same word, so are "r&b" and "RnB", "lo-fi" and "lofi"
const plainWord = s => String(s || "").toLowerCase().replace(/r ?(?:&|n|and) ?b(?![a-z])/g, "rnb").replace(/ ?& ?| and /g, "n").replace(/[\s\-_.'’]+/g, "");
function beatMatch(b, q) {
  const w = plainWord(q);
  if (!w) return true;
  if (b.find == null) b.find = [b.name, b.genre === "r&b" ? "rnb " + b.name.replace(/^RB_/, "") : "", b.genre, b.parent, b.album, b.fix, niceName(b)].map(plainWord).join("|");
  if (b.find.includes(w)) return true;
  const ws = String(q).trim().split(/\s+/).map(plainWord).filter(Boolean);     // several words, in any order: "trap 140"
  return ws.length > 1 && ws.every(x => (x.length > 2 || /\d/.test(x)) && b.find.includes(x));
}
async function loadBeats() {
  const had = BEATS.length > 0;
  const r = await api("/api/beats"); BEATS = r.beats || []; drawLib(); drawRecent(); drawRatings();
  if (had !== BEATS.length > 0 && window.drawBuilder) drawBuilder();   // 'Change my last beat' opens up after the first beat
}
function niceName(b, name) {
  b = b || {}; name = name || b.name || "";
  return b.bpm && b.key ? `${(b.genre || "beat").replace(/\b(uk|ny|\w)/g, c => c.toUpperCase()).replace(/nb$/, "nB")} · ${b.key}` : name.replace(/\.mp3$/, "").replace(/_/g, " ");
}
function tile(b) {
  const nice = niceName(b);
  return `<div class="tile glass" role="button" tabindex="0" data-play="${esc(b.name)}" title="${esc(b.name)}">
    <div class="g">${esc(b.genre || b.kind)}${b.bpm ? ` · ${b.bpm} BPM` : ""}</div><div class="n">${esc(nice)}</div>
    ${b.h1 != null ? `<div class="hk-line">${t("Hooks")} ${(b.hk && b.hk.length ? b.hk.map(h => h[0]) : [b.h1, b.h2].filter(h => h != null)).map(mmss).join(" · ")}</div>` : ""}
    <div class="m">${b.hoq != null ? `<span class="pill ${gradeCls(b.hoq)}" title="${esc(t("Beat Lab's own opinion"))}">Beat Lab ${b.hoq}</span>` : ""}${b.mine != null ? `<span class="pill you" title="${esc(t("Your score"))}">${t("You")} ${b.mine}</span>` : ""}<span>${esc(when(b))}</span></div>
    ${b.hoq != null ? `<div class="wk" title="${esc(weakOf(b))}">${esc(weakOf(b))}</div>` : ""}
    <div class="tile-play">${IC.play}</div></div>`;
}
function drawRecent() { const g = $("#recent"); g.innerHTML = BEATS.slice(0, 6).map(tile).join("") || `<div class="empty glass">No beats yet - make your first one above.</div>`; wire(g); }
function row(b) {
  return `<div class="row-item glass" role="group" aria-label="${esc(niceName(b))}">
    <button class="icon-btn play" data-play="${esc(b.name)}" title="Play">${IC.play}</button>
    <div><div class="t" title="${esc(b.name)}">${esc(niceName(b))}${b.bpm ? `<small>${esc(b.name.replace(/\.mp3$/, ""))}</small>` : ""}</div><div class="s">${b.album ? `<span class="pill alb">${esc(b.album)}</span> · ` : ""}${esc(when(b))}${b.bpm ? ` · ${b.bpm} BPM · ${esc(b.key)}` : ""}</div></div>
    <div class="scores">
      <div class="st hoq ${b.hoq != null ? gradeCls(b.hoq) : ""}" title="${esc(opinionOf(b) || t("Beat Lab's own opinion"))}"><b>${b.hoq != null ? b.hoq : "–"}</b><i>Beat Lab</i></div>
      <button class="st you${b.mine != null ? " on" : ""}" title="${esc(t("Your score - click to rate"))}" aria-label="${esc(t("Your score - click to rate"))}${b.mine != null ? ": " + b.mine : ""}" aria-expanded="false" data-rateopen="1"><b>${b.mine != null ? b.mine : "–"}</b><i>${t("You")}</i></button>
      <div class="st" title="${t("Team")}"><b>${b.team != null ? b.team : "–"}</b><i>${t("Team")}</i></div></div>
    <div class="fx" title="${esc(weakOf(b))}">${esc(b.fix || !b.shape ? weakOf(b) : [weakOf(b), t(b.shape.split(" -> ")[0])].filter(Boolean).join(" · "))}</div>
    <div class="acts"><button class="icon-btn" title="Change this beat" data-mod="${esc(b.name)}">${IC.wand}</button><button class="icon-btn" title="Show in folder" data-reveal="${esc(b.name)}">${IC.folder}</button><button class="icon-btn" title="Album" data-album="${esc(b.name)}">${IC.album}</button><button class="icon-btn" title="Write lyrics" data-write="${esc(b.name)}">${IC.pen}</button><button class="icon-btn" title="Record your voice" data-voice="${esc(b.name)}">${IC.mic}</button>${b.report ? `<button class="icon-btn" title="Read the report" data-read="${esc(b.name)}">${IC.eye}</button>` : ""}${b.word ? `<button class="icon-btn" title="Word report" data-open="${esc(b.word)}">${IC.word}</button>` : ""}${b.mixer || b.kind !== "other" ? `<button class="icon-btn" title="Export for your music program" data-export="${esc(b.name)}">${IC.export}</button>` : ""}${rateBox(b.name, b.mine)}</div></div>`;
}
const PAGE = 60; let shown = PAGE, alb = "all", LAST = [];
function drawLib() {
  // 24 Dec: 27 chips in four rows -> the genres; a picked genre opens its styles in a second, smaller row
  const own = b => (b.genre || b.kind).toLowerCase(), top = b => (b.parent || own(b)).toLowerCase(), count = f => BEATS.filter(f).length, many = {};
  BEATS.forEach(b => { const k = top(b); many[k] = (many[k] || 0) + 1; });
  const kinds = Object.keys(many).sort((x, y) => many[y] - many[x]);
  if (filt !== "all" && !kinds.includes(filt)) { filt = "all"; sub = ""; }
  const styles = filt === "all" ? [] : [...new Set(BEATS.filter(b => top(b) === filt).map(own))].sort((x, y) => (y === filt) - (x === filt) || x.localeCompare(y));
  if (sub && !styles.includes(sub)) sub = "";
  const chip = (k, on, label, n, at) => `<button class="chip ${on ? "on" : ""}" ${at}="${esc(k)}">${esc(label)}<small>${n}</small></button>`;
  $("#lib-filter").innerHTML = chip("all", filt === "all", t("all"), BEATS.length, "data-f") + kinds.map(k => chip(k, k === filt, k, many[k], "data-f")).join("")
    + (styles.length > 1 ? `<div class="lib-styles">${chip("", !sub, t("all"), count(b => top(b) === filt), "data-sf")}${styles.map(k => chip(k, k === sub, k, count(b => own(b) === k), "data-sf")).join("")}</div>` : "");
  $$("#lib-filter [data-f]").forEach(c => c.onclick = () => { filt = c.dataset.f; sub = ""; shown = PAGE; drawLib(); });
  $$("#lib-filter [data-sf]").forEach(c => c.onclick = () => { sub = c.dataset.sf; shown = PAGE; drawLib(); });
  const names = [...new Set(BEATS.map(b => b.album).filter(Boolean))].sort((x, y) => x.localeCompare(y));
  if (alb !== "all" && alb !== "" && !names.includes(alb)) alb = "all";
  const none = BEATS.filter(b => !b.album).length;
  $("#lib-albums").innerHTML = names.length ? [["all", "All albums", BEATS.length], ...names.map(n => [n, n, BEATS.filter(b => b.album === n).length]), ...(none ? [["", "No album", none]] : [])]
    .map(([k, l, c]) => `<button class="chip ${k === alb ? "on" : ""}" data-al="${esc(k)}">${k === "all" ? "" : IC.album}${esc(l)}<small>${c}</small></button>`).join("") : "";
  $$("#lib-albums .chip").forEach(c => c.onclick = () => { alb = c.dataset.al; shown = PAGE; drawLib(); });
  $("#album-list").innerHTML = names.map(n => `<option value="${esc(n)}">`).join("");
  const q = ($("#lib-search").value || "").trim(), sort = $("#lib-sort").value, grid = SET.libview === "grid";
  let L = BEATS.filter(b => (alb === "all" || (b.album || "") === alb) && (filt === "all" || (top(b) === filt && (!sub || own(b) === sub))) && beatMatch(b, q));
  const by = {hoq: b => -(b.hoq ?? -1), mine: b => -(b.mine ?? -1), bpm: b => b.bpm ?? 999, new: b => -b.mtime}[sort];
  L = [...L].sort((a, b) => by(a) - by(b)); LAST = L;
  const el = $("#lib-list");
  el.className = grid ? "grid" : "list";
  el.innerHTML = L.slice(0, shown).map(grid ? tile : row).join("") || `<div class="empty glass">${q ? t('Nothing here for "{0}".', esc(q)) : t("Nothing here.")}</div>`;
  wire(el);
  libMore(el, L, grid ? tile : row);
  $$("#lib-view button").forEach(b => b.classList.toggle("on", b.dataset.v === (SET.libview || "list")));
}
// the rest of a long list comes in pieces, by itself on the way down (or with the button): what is there stays as it is
let moreEye = null;
function libMore(el, L, draw) {
  if (moreEye) { moreEye.disconnect(); moreEye = null; }
  if (L.length <= shown) return;
  const m = document.createElement("button");
  m.className = "ghost more"; m.id = "more";
  const say = () => m.textContent = t("Show {0} more", Math.min(PAGE, L.length - shown));
  const add = () => {
    const box = document.createElement("div");
    box.innerHTML = L.slice(shown, shown + PAGE).map(draw).join(""); wire(box);
    const first = box.firstElementChild; shown += PAGE;
    m.before(...box.children);
    if (L.length > shown) say(); else { if (moreEye) moreEye.disconnect(); m.remove(); }
    return first;
  };
  m.onclick = () => { const first = add(), f = first && (first.matches("button,[tabindex]") ? first : first.querySelector("button")); if (f) f.focus({preventScroll: true}); };
  say(); el.appendChild(m);
  if (window.IntersectionObserver) { moreEye = new IntersectionObserver(e => { if (e.some(x => x.isIntersecting) && document.activeElement !== m) add(); }, {root: m.closest("main"), rootMargin: "600px"}); moreEye.observe(m); }
}
$("#lib-search").oninput = () => { shown = PAGE; drawLib(); };
$("#lib-sort").onchange = drawLib;
// ---------------------------------------------------------------- change a beat: the last one or any in the library
// (MooNxShaDoOW 18 Dec: 'another take / make it better / darker ... - ask: the last beat or one from the library')
const MODS = [["Another take", "another take"], ["Make it better", "make it better"], ["Bigger hooks", "give it bigger hooks"],
  ["More bass", "give it more bass"], ["Punchier drums", "give it punchier drums"], ["Emptier verses", "give it emptier verses"],
  ["Darker", "make it darker"], ["Check it", "check it"]];
function modText(q, b) {            // the request for THIS beat (b: a library item)
  if (/^(another take|make it better)$/.test(q)) {   // a fresh take of what this beat was made from
    const base = b.request || (b.genre ? `make a ${b.genre} beat at ${b.bpm} BPM in ${b.key}` : "");
    if (!base) return null;
    return q === "make it better" && !/best|quality|hq/i.test(base) ? base + ", best quality" : base;
  }
  return `${q} ${b.name}`;           // changes and checks name the file - the studio works on that beat
}
function runMod(label, q, b) {
  const txt = modText(q, b);
  if (!txt) {   // stay in the window and say why (a toast was easy to miss)
    $("#modal").classList.remove("hidden");
    $("#modal-body").innerHTML = `<h2>${esc(niceName(b, b.name))}</h2><p class="sub" style="margin-top:10px">${t("This beat can't be remade - it was made outside the app, so its request wasn't saved. You can still change it:")}</p>
      <div class="alb-pick">${MODS.filter(m => !/^(another take|make it better)$/.test(m[1])).map(([l, mq]) => `<button class="chip" data-mq="${esc(mq)}">${t(l)}</button>`).join("")}</div>`;
    $$("#modal-body [data-mq]").forEach(c => c.onclick = () => runMod(MODS.find(m => m[1] === c.dataset.mq)[0], c.dataset.mq, b));
    return;
  }
  $("#modal").classList.add("hidden");
  toast(`${t(label)}: ${niceName(b, b.name)}`);
  run(txt, "mod");
}
function whichBeat(label, q, lastName, onSent, onPick) {   // onPick: only which one, nothing is sent
  const last = BEATS.find(b => b.name === lastName);
  if (!onPick && (!last || BEATS.length < 2)) return run(q, "mod").then(ok => { if (ok !== false && onSent) onSent(); return ok; });   // nothing to choose from: the last beat
  const go = b => { if (onPick) { $("#modal").classList.add("hidden"); return onPick(b); } runMod(label, q, b); if (onSent) onSent(); };   // picked = sent (the Create page then starts fresh); closed = nothing lost
  $("#modal-body").innerHTML = `<h2>${esc(t(label))}</h2><p class="sub">${t("Which beat?")}</p>
    <button class="pick-last" id="pk-last">${IC.play}<span><b>${t("Your last beat")}</b><small>${esc(niceName(last, last.name))} · ${esc(when(last))}</small></span></button>
    <div class="pick-or">${t("or pick one from your library")}</div>
    <input id="pk-q" class="pick-q" aria-label="${esc(t("Search"))}" placeholder="Search beats…" spellcheck="false">
    <div class="pick-list" id="pk-list"></div>`;
  $("#modal").classList.remove("hidden");
  $("#pk-last").onclick = () => go(last);   // always THIS beat (not 'my last request' - 18 Dec)
  const draw = () => {
    const w = $("#pk-q").value;
    const list = BEATS.filter(b => b.name !== lastName && beatMatch(b, w)).slice(0, 60);
    $("#pk-list").innerHTML = list.map(b => `<button class="pick-row" data-pk="${esc(b.name)}"><span><b>${esc(niceName(b, b.name))}</b><small>${esc(b.name.replace(/\.mp3$/i, ""))}</small>${b.hoq != null ? `<small title="${esc(weakOf(b))}">${esc(weakOf(b))}</small>` : ""}</span><i>${esc(when(b))}</i><em class="${b.hoq != null ? gradeCls(b.hoq) : ""}" title="${esc(t("Beat Lab's own opinion"))}">${b.hoq != null ? "Beat Lab " + b.hoq : ""}</em></button>`).join("")
      || `<div class="sub">${t("No beats match")}</div>`;
    $$("#pk-list [data-pk]").forEach(x => x.onclick = () => go(BEATS.find(b => b.name === x.dataset.pk)));
  };
  $("#pk-q").oninput = draw; draw(); $("#pk-q").focus();
}
function changeBeat(name) {        // the wand on a library row: what should change in THIS beat
  const b = BEATS.find(x => x.name === name); if (!b) return;
  $("#modal-body").innerHTML = `<h2>${esc(niceName(b, b.name))}</h2><p class="sub">${t("What should change?")}</p>
    <div class="alb-pick">${MODS.map(([l, q]) => `<button class="chip" data-mq="${esc(q)}">${t(l)}</button>`).join("")}</div>
    <div class="mx-open-row"><span class="sub">${t("Want to pick several changes and how much of each?")}</span><button class="ghost sm" id="mod-more">${t("More control")}</button></div>
    ${b.mixer ? `<div class="mx-open-row"><span class="sub">${t("Or change it yourself: volumes, instruments, a new melody")}</span><button class="go sm" id="mx-open">${t("Open in the Mixer")}</button></div>` : ""}`;
  $("#modal").classList.remove("hidden");
  $$("#modal-body [data-mq]").forEach(c => c.onclick = () => runMod(MODS.find(m => m[1] === c.dataset.mq)[0], c.dataset.mq, b));
  $("#mod-more").onclick = () => {   // 22 Dec: the Create page's Change panel, aimed at THIS beat
    $("#modal").classList.add("hidden");
    if (typeof B === "undefined") return;
    Object.assign(B, {action: "change", changes: [], amt: {}, target: b.name});
    show("create"); if (window.drawBuilder) drawBuilder(); window.scrollTo(0, 0);
  };
  const mo = $("#mx-open");
  if (mo) mo.onclick = () => { $("#modal").classList.add("hidden"); if (window.mxOpen) mxOpen(b.name); };
}

// ---------------------------------------------------------------- export for a music program (23 Dec, MooNxShaDoOW: "works best
// for pros and make it easy for them to find but keep it simple and not confusing for normal users"): one window, everything
// already ticked, one button
const PX = [["stems", "Separate instruments", "One WAV per instrument (stems) - they line up by themselves"],
  ["midi", "MIDI notes", "Play the parts with your own sounds"],
  ["master", "Finished beat in WAV", "The master, in full quality"],
  ["mix", "Before mastering", "The plain mix, for your own mixing"]];
// ... and to sell or send it: his own title and cover, without the producer tag, louder. Nothing here is ticked before he asks for it
const PX_SEND = [["mp3", "MP3 with your title", "The finished beat, with your own title and cover"],
  ["notag", "Copy without the producer tag", "MP3 and WAV, for whoever buys the beat"],
  ["loud", "Louder copy", "An extra. The normal beat stays the better master"]];
async function exportBeat(name) {
  const b = BEATS.find(x => x.name === name) || {name}, on = new Set(b.mixer === false ? ["mp3"] : PX.map(p => p[0]));
  const item = ([k, l, d]) => `<label class="px-it"><input type="checkbox" data-px="${k}" ${on.has(k) ? "checked" : ""}><span><b>${esc(t(l))}</b><small>${esc(t(d))}</small></span></label>`;
  $("#modal-body").innerHTML = `<h2>${esc(t("Export for your music program"))}</h2><p class="sub"><span data-no-tr>${esc(niceName(b, name))}</span> · ${esc(t("For FL Studio, Ableton, Logic and others. Your beat stays as it is."))}</p>
    <div class="px-list">${PX.map(item).join("")}</div>
    <h3 class="px-h">${esc(t("To sell or send"))}</h3>
    <div class="px-list px-send">${PX_SEND.map(item).join("")}</div>
    <div class="px-own"><label class="field"><span>${esc(t("Your title"))}</span><input id="px-title" maxlength="100" placeholder="${esc(niceName(b, name))}" spellcheck="false"></label>
      <div class="px-cover"><img id="px-pic" class="hidden" alt="${esc(t("Your cover"))}"><button class="ghost sm" id="px-pick" title="${esc(t("JPG or PNG, up to 10 MB"))}">${esc(t("Add a cover"))}</button>
        <button class="ghost sm hidden" id="px-nopic">${esc(t("Remove"))}</button><input type="file" id="px-file" class="hidden" accept="image/jpeg,image/png" aria-label="${esc(t("Add a cover"))}" tabindex="-1"></div></div>
    <div class="px-foot"><span class="sub" id="px-size" role="status"></span><button class="go sm" id="px-go">${esc(t("Export"))}</button></div>`;
  $("#modal").classList.remove("hidden");
  let I = null, cover = "", busy = false;
  const size = () => {
    $("#px-go").disabled = !on.size || busy;
    if (!I || !I.ok || !I.secs) return;
    const one = I.secs * 44100 * 6 / 1048576, mp3 = I.secs * .04;
    const n = (on.has("stems") ? I.parts.filter(p => p.db !== null).length : 0) + ["master", "mix", "notag"].filter(k => on.has(k)).length;
    $("#px-size").textContent = t("About {0} MB", Math.max(1, Math.round((one * n + mp3 * PX_SEND.filter(p => on.has(p[0])).length) / 10) * 10 || 1));
  };
  const box = k => $(`#modal-body [data-px="${k}"]`);
  const tick = (k, yes) => { yes ? on.add(k) : on.delete(k); box(k).checked = yes; };
  const mine = () => { if (!PX_SEND.some(p => on.has(p[0]))) tick("mp3", true); size(); };   // a title or cover is for one of these
  $$("#modal-body [data-px]").forEach(c => c.onchange = () => { c.checked ? on.add(c.dataset.px) : on.delete(c.dataset.px); size(); });
  $("#px-title").oninput = e => { if (e.target.value.trim()) mine(); };
  $("#px-pick").onclick = () => $("#px-file").click();
  const noPic = () => { cover = ""; const i = $("#px-pic"); if (i.src) URL.revokeObjectURL(i.src); i.removeAttribute("src"); i.classList.add("hidden"); $("#px-nopic").classList.add("hidden"); };
  $("#px-nopic").onclick = () => { noPic(); $("#px-pick").focus(); };
  $("#px-file").onchange = async e => {
    const f = e.target.files[0]; e.target.value = "";
    if (!f) return;
    if (f.size > 10 * 1024 * 1024) return toast(t("That picture is over 10 MB. Pick a smaller one."), 6000);
    busy = true; size();
    let r = null;
    try { r = await (await fetch("/api/cover/upload", {method: "POST", body: f})).json(); } catch (_) {}
    if (!$("#px-pic")) return;                                                // closed meanwhile
    busy = false;
    if (!r || !r.ok) { size(); return toast(t((r && r.why) || "That picture can't be opened. Pick another file."), 6000); }
    noPic(); cover = r.cover;
    $("#px-pic").src = URL.createObjectURL(f); $("#px-pic").classList.remove("hidden"); $("#px-nopic").classList.remove("hidden");
    mine();
  };
  $("#px-go").onclick = async () => {
    $("#px-go").disabled = true;
    const ask = {beat: name, what: [...PX, ...PX_SEND].map(p => p[0]).filter(k => on.has(k))}, title = $("#px-title").value.trim();
    if (title) ask.title = title;
    if (cover) ask.cover = cover;
    const r = await api("/api/run", {text: "pro export " + JSON.stringify(ask), queue: true});
    if (!r.ok) { toast(t("Couldn't start") + (r.why ? ": " + t(r.why) : ""), 6000); size(); return; }
    $("#modal").classList.add("hidden");
    toast(t(r.queued ? "Queued - it starts when the current job is done" : "Exporting - it shows here when it's ready"), 4200);
    show("create"); window.scrollTo(0, 0);
  };
  size();
  I = b.mixer === false ? {ok: false} : await api("/api/mixer/beat?f=" + encodeURIComponent(name));
  if (!$("#px-size")) return;                                                 // closed meanwhile
  if (!I.ok) {   // it can't be played again: what is left is its MP3
    [...PX.map(p => p[0]), "notag"].forEach(k => { tick(k, false); box(k).disabled = true; box(k).closest(".px-it").classList.add("off"); });
    if (!on.size) tick("mp3", true);
    $("#px-size").textContent = t("This beat can't be played again, so only its MP3 can be exported.");
  }
  size();
}
window.exportBeat = exportBeat;

// ---------------------------------------------------------------- albums
function albumPicker(files, cur) {
  const names = [...new Set(BEATS.map(b => b.album).filter(Boolean))].sort((x, y) => x.localeCompare(y));
  const one = files.length === 1, what = `<b>${one ? esc(niceName(BEATS.find(b => b.name === files[0]), files[0])) : files.length}</b>`;
  $("#modal-body").innerHTML = `<h2>${t("Album")}</h2><p class="sub">${t(one ? "Put {0} in an album." : "Put the {0} beats shown in the library into one album.", what)} ${t("The album is written into the MP3 tags, so players group them too.")}</p>
    <div class="alb-pick">${names.map(n => `<button class="chip ${n === cur ? "on" : ""}" data-n="${esc(n)}">${IC.album}${esc(n)}</button>`).join("")}</div>
    <div class="alb-new"><input id="alb-in" maxlength="60" placeholder="New album name…" value="${esc(cur || "")}" spellcheck="false"><button class="go sm" id="alb-ok">Save</button></div>
    ${cur || !one ? `<button class="ghost sm" id="alb-rm">${t(one ? "Take it out of the album" : "Take them out of their album")}</button>` : ""}`;
  $("#modal").classList.remove("hidden");
  const inp = $("#alb-in"); inp.focus(); inp.select();
  const save = async name => {
    $("#alb-ok").disabled = true;
    const r = await api("/api/album", {files, album: name});
    $("#modal").classList.add("hidden");
    toast(r.ok ? (name ? t('{0} in "{1}"', r.done === 1 ? t("1 beat") : t("{0} beats", r.done), name) : t("Taken out of the album")) + (r.done < r.of ? ` (${t("{0} couldn't be changed", r.of - r.done)})` : "") : "Couldn't change the album");
    loadBeats();
  };
  $$("#modal-body .alb-pick .chip").forEach(c => c.onclick = () => save(c.dataset.n));
  $("#alb-ok").onclick = () => { const v = inp.value.trim(); if (v) save(v); else inp.focus(); };
  inp.onkeydown = e => { if (e.key === "Enter") $("#alb-ok").click(); };
  const rm = $("#alb-rm"); if (rm) rm.onclick = () => save("");
}
$("#lib-album-bulk").onclick = () => { if (!LAST.length) return toast("No beats shown"); albumPicker(LAST.map(b => b.name), alb !== "all" ? alb : ""); };
$("#open-folder").onclick = () => api("/api/open", {what: "beats"});
$("#lib-view").innerHTML = `<button data-v="list" title="List view">${IC.list}</button><button data-v="grid" title="Grid view">${IC.grid}</button>`;
$$("#lib-view button").forEach(b => b.onclick = () => { SET.libview = b.dataset.v; api("/api/settings", {libview: b.dataset.v}); drawLib(); });
// 22 Dec: dates in the app's language ("Dec 21, 06:36 AM" stayed English in every language)
const DATE_LOC = {en: "en-US", ar: "ar-SA-u-ca-gregory-nu-latn", zh: "zh-CN", hi: "hi-IN", es: "es-MX", fr: "fr-FR", bn: "bn-IN",
  pt: "pt-BR", ru: "ru-RU", ur: "ur-PK-u-nu-latn", tr: "tr-TR", id: "id-ID", ja: "ja-JP", ko: "ko-KR", de: "de-DE"};
function when(b) {
  if (!b || !b.ts) return (b && b.when) || "";
  try { return new Date(b.ts * 1000).toLocaleString(DATE_LOC[LANG_NOW] || "en-US", {month: "short", day: "numeric", hour: "numeric", minute: "2-digit"}); }
  catch (e) { return b.when || ""; }
}
function drawRatings() {
  const un = BEATS.filter(b => b.mine == null && b.report).slice(0, 20);
  const el = $("#unrated"); el.innerHTML = un.map(row).join("") || `<div class="empty glass">${t(BEATS.length ? "Everything is rated. Nice." : "No beats shown")}</div>`; wire(el);
  const rated = BEATS.filter(b => b.mine != null), pct = BEATS.length ? Math.round(rated.length / BEATS.length * 100) : 0;
  $("#cal-box").innerHTML = `<div class="cal"><div class="cal-ring" style="--v:${pct}"><b>${rated.length}</b><small>${t("rated")}</small></div>
    <div><b>${t("{0} of the {1} beats", rated.length, BEATS.length)}</b> ${t("here carry your score.")}<div class="sub">${t("Rate as you listen - the team's weights update with every score. It gets steady at about 30.")}</div></div></div>`;
}

// ---------------------------------------------------------------- insights
async function loadInsights() {
  const s = await api("/api/stats");
  $("#ins-sum").textContent = s.total != null ? t("{0} beats · {1} rated by you", s.total, s.rated) : "";
  $("#ins-genres").innerHTML = (s.genres || []).map(g => `<div class="hb"><span>${esc(g.genre)} <small class="sub">×${g.n}</small></span>
      <div class="tr"><i style="width:${(g.hoq || 0) * 10}%"></i>${g.mine != null ? `<i class="you" style="width:${g.mine * 10}%"></i>` : ""}</div><b>${g.hoq ?? "-"}</b></div>`).join("")
    + `<div class="legend"><span><i style="background:linear-gradient(90deg,var(--a1),var(--a2))"></i>${t("Beat Lab's own opinion")}</span><span><i style="background:var(--good)"></i>${t("You")}</span></div>`;
  const ag = (s.calibration || {}).agreement || {}, J = {...(ag.judges || {}), ...(ag.roles || {})};
  const name = k => ({hoq: t("Beat Lab's own opinion"), team: "Team verdict", critic: "Critic"}[k] || t(k));
  $("#ins-judges").innerHTML = Object.entries(J).filter(([, v]) => v != null).sort((a, b) => b[1] - a[1]).map(([k, v]) =>
    `<div class="hb"><span>${esc(name(k))}</span><div class="tr"><i style="width:${Math.max(0, v) * 100}%;${v < .2 ? "background:var(--bad)" : ""}"></i></div><b>${v.toFixed(2)}</b></div>`).join("")
    || `<div class="sub">Rate a few beats to see this.</div>`;
  const tr = s.trend || [];
  $("#ins-trend").innerHTML = tr.map(v => `<i title="${v}/10" style="height:${v * 10}%;background:${gradeCol(v)}"></i>`).join("") || `<div class="sub">No graded beats yet.</div>`;
}

// ---------------------------------------------------------------- player
const audio = $("#audio"), pcv = $("#p-canvas");
let CUR = null;
async function play(name, at) {
  const b = BEATS.find(x => x.name === name) || {};
  if (!CUR || CUR.name !== name) { audio.src = "/api/audio?f=" + encodeURIComponent(name); CUR = {name, b, pk: []}; }
  $("#player").classList.remove("hidden"); document.body.classList.add("has-player");
  $("#p-title").textContent = niceName(b, name); $("#p-title").title = name;
  $("#p-sub").textContent = [b.genre, b.bpm && b.bpm + " BPM", b.key].filter(Boolean).join(" · ") + (b.hoq != null ? `\nBeat Lab ${b.hoq} · ${weakOf(b)}` : ""); $("#p-sub").title = opinionOf(b);
  $("#p-hook").classList.toggle("hidden", b.h1 == null);
  drawHookBoxes();
  const go = () => { if (at != null) audio.currentTime = at * (audio.duration || 0); audio.play(); };
  if (audio.readyState >= 1) go(); else audio.onloadedmetadata = go;
  CUR.pk = await getPeaks(name); drawPlayer();
}
// 19 Dec: every hook of the beat (2, 3 or more - from its report; the file name only carries the first two)
function hookList(b) {
  if (b && b.hk && b.hk.length) return hookPairs(b.hk);
  return hookPairs([b && b.h1, b && b.h2].filter(h => h != null));
}
function drawHookBoxes() {
  const box = $("#p-hooks"); if (!box || !CUR) return;
  const d = audio.duration || 210, now = audio.currentTime || 0, hs = hookList(CUR.b);
  box.innerHTML = "";   // (the hooks are drawn in the wave itself)
  const btn = $("#p-hook"), nx = nextHook(hs, now);
  if (btn && hs.length) { btn.textContent = "H" + (nx + 1); btn.title = t("Jump to Hook {0}", nx + 1) + " (" + mmss(hs[nx][0]) + ")"; }
}
function nextHook(hs, now) {   // the hook after the one playing now (wraps to Hook 1 after the last)
  const i = hs.findIndex(([a]) => a > now + 0.5);
  return i < 0 ? 0 : i;
}
function sayPlace() {   // the wave as a slider: where the beat is
  const w = $("#p-wave"), now = Math.round(audio.currentTime || 0), all = Math.round(audio.duration || 0);
  if (w.getAttribute("aria-valuenow") === String(now) && w.getAttribute("aria-valuemax") === String(all)) return;
  w.setAttribute("aria-valuemax", all); w.setAttribute("aria-valuenow", now); w.setAttribute("aria-valuetext", `${mmss(now)} / ${mmss(all)}`);
}
function drawPlayer() { if (CUR) sayPlace(); if (CUR) { drawWave(pcv, CUR.pk, audio.currentTime / (audio.duration || 1), hookList(CUR.b), audio.duration || 210); drawHookBoxes(); } }
let lastDraw = 0;
audio.ontimeupdate = () => { $("#p-time").textContent = `${mmss(audio.currentTime)} / ${mmss(audio.duration)}`; const n = performance.now(); if (n - lastDraw > 120) { lastDraw = n; drawPlayer(); } };
audio.onplay = () => { $("#pp-ic").innerHTML = '<path d="M7 5h4v14H7zM13 5h4v14h-4z"/>'; $("#player").classList.add("playing"); };
audio.onpause = () => { $("#pp-ic").innerHTML = '<path d="M7 5l12 7-12 7z"/>'; $("#player").classList.remove("playing"); };
$("#pp").onclick = () => audio.paused ? audio.play() : audio.pause();
$("#p-wave").onclick = e => { const r = e.currentTarget.getBoundingClientRect(); audio.currentTime = (e.clientX - r.left) / r.width * (audio.duration || 0); drawPlayer(); };
$("#p-hook").onclick = () => {   // jumps to the next hook: H1 -> H2 -> H3 ... -> back to H1
  if (!CUR || CUR.b.h1 == null) return;
  const hs = hookList(CUR.b); if (!hs.length) return;
  audio.currentTime = hs[nextHook(hs, audio.currentTime || 0)][0]; audio.play(); drawPlayer();
};

// volume: remembered between sessions, perceptual curve, mute with M, up/down arrows
let GAIN = null, VOL = 0.85, MUTED = false;
try { const v = parseFloat(localStorage.getItem("vol")); if (v >= 0 && v <= 1) VOL = v; MUTED = localStorage.getItem("muted") === "1"; } catch (e) {}
function setVol(v, quiet) {
  VOL = Math.max(0, Math.min(1, v));
  if (VOL > 0 && !quiet) MUTED = false;
  const g = MUTED ? 0 : VOL * VOL;
  if (GAIN) { audio.volume = 1; GAIN.gain.setTargetAtTime(g, GAIN.context.currentTime, 0.015); } else audio.volume = g;
  const s = $("#vol"); s.value = VOL; s.style.backgroundSize = (MUTED ? 0 : VOL * 100) + "% 100%";
  const lvl = MUTED || VOL === 0 ? 0 : VOL < .4 ? 1 : 2;
  $("#vol-ic").innerHTML = '<path d="M4 9h3l5-4v14l-5-4H4z"/>' + (lvl === 0 ? '<path d="M16 9l5 6M21 9l-5 6"/>' : lvl === 1 ? '<path d="M16 9.5a3.5 3.5 0 0 1 0 5"/>' : '<path d="M16 9.5a3.5 3.5 0 0 1 0 5"/><path d="M18.5 7a7 7 0 0 1 0 10"/>');
  $("#vol-btn").classList.toggle("muted", lvl === 0);
  $("#vol-btn").title = MUTED ? "Unmute (M)" : "Mute (M)";
  try { localStorage.setItem("vol", VOL); localStorage.setItem("muted", MUTED ? "1" : "0"); } catch (e) {}
}
$("#vol").oninput = e => setVol(parseFloat(e.target.value));
$("#vol-btn").onclick = () => { MUTED = !MUTED; if (!MUTED && VOL === 0) VOL = 0.5; setVol(VOL, true); };
$("#p-vol").addEventListener("wheel", e => { e.preventDefault(); setVol(VOL + (e.deltaY < 0 ? .05 : -.05)); }, {passive: false});
setVol(VOL, true);
let rz; window.addEventListener("resize", () => { clearTimeout(rz); rz = setTimeout(() => { drawPlayer(); $$("[data-wave]").forEach(drawCardWave); }, 150); });

// ---------------------------------------------------------------- keyboard + command palette
const typing = () => /TEXTAREA|INPUT|SELECT/.test(document.activeElement.tagName);
const PAL_KIND = {page: "Pages", make: "Create", team: "Team", tools: "Health", files: "Folder", job: "Stop", view: "View", settings: "Settings"};
const two = (a, b) => `${t(a)}: ${t(b)}`;
const CMDS = () => [
  ...VIEWS.map(v => ({l: t("Go to {0}", t(v[0].toUpperCase() + v.slice(1))), k: "page", en: "go to " + v, f: () => show(v)})),
  ...GENRES.map(g => ({l: LANG_NOW === "en" ? `Make ${art(g)} ${g} beat` : `${t("New beat")}: ${g}`, k: "make", en: `make ${art(g)} ${g} beat`, f: () => run(`make ${art(g)} ${g} beat`)})),
  {l: t("Another take"), en: "another take", k: "make", f: () => run("another take")}, {l: t("Make it better"), en: "make it better", k: "make", f: () => run("make it better")},
  {l: two("Check it", "Your last beat"), en: "check the last beat", k: "team", f: () => run("check it")}, {l: t("Run health check"), en: "health check", k: "tools", f: () => { show("health"); run("is everything ok?", "health"); }},
  {l: t("Open the beats folder"), en: "open the beats folder", k: "files", f: () => api("/api/open", {what: "beats"})},
  {l: t("Stop the current job"), en: "stop the current job", k: "job", f: () => $("#stop").click()},
  {l: two("Library", "List view"), en: "library: list view", k: "view", f: () => { SET.libview = "list"; api("/api/settings", {libview: "list"}); show("library"); }},
  {l: two("Library", "Grid view"), en: "library: grid view", k: "view", f: () => { SET.libview = "grid"; api("/api/settings", {libview: "grid"}); show("library"); }},
  {l: two("Density", "Comfortable"), en: "density: comfortable", k: "view", f: () => setSetting({density: "comfortable"})}, {l: two("Density", "Compact"), en: "density: compact", k: "view", f: () => setSetting({density: "compact"})},
  {l: two("Theme", "Midnight"), en: "theme: midnight", k: "view", f: () => setSetting({theme: "midnight"})}, {l: two("Theme", "OLED black"), en: "theme: oled black", k: "view", f: () => setSetting({theme: "oled"})},
  ...Object.entries(PROFILES).map(([k, l]) => ({l: `${t("Performance")}: ${t(l)}`, en: "performance " + l, k: "settings", f: () => setSetting({profile: k})})),
];
let palSel = 0, palItems = [];
function openPalette() { if ($("#modal").classList.contains("locked")) return; $("#palette").classList.remove("hidden"); $("#pal-in").value = ""; palFilter(); $("#pal-in").focus(); }
function closePalette() { $("#palette").classList.add("hidden"); }
function palFilter() {
  const q = $("#pal-in").value.toLowerCase().trim();
  palItems = CMDS().filter(c => !q || q.split(/\s+/).every(w => (c.l + " " + c.en).toLowerCase().includes(w))).slice(0, 12);
  palSel = 0; palDraw();
}
function palDraw() {
  $("#pal-list").innerHTML = palItems.map((c, i) => `<div class="pal-it ${i === palSel ? "on" : ""}" role="option" id="pal-${i}" aria-selected="${i === palSel}" data-i="${i}">${esc(c.l)}<small>${esc(LANG_NOW === "en" ? c.k : t(PAL_KIND[c.k]))}</small></div>`).join("");
  palItems[palSel] ? $("#pal-in").setAttribute("aria-activedescendant", "pal-" + palSel) : $("#pal-in").removeAttribute("aria-activedescendant");
  $$("#pal-list .pal-it").forEach(d => d.onclick = () => { closePalette(); palItems[+d.dataset.i].f(); });
}
$("#pal-in").addEventListener("input", palFilter);
$("#pal-in").addEventListener("keydown", e => {
  if (e.key === "ArrowDown" || e.key === "ArrowUp") { e.preventDefault(); palSel = (palSel + (e.key === "ArrowDown" ? 1 : -1) + palItems.length) % palItems.length; palDraw(); }
  if (e.key === "Enter" && palItems[palSel]) { e.preventDefault(); closePalette(); palItems[palSel].f(); }
});
$("#palette").onclick = e => { if (e.target.id === "palette") closePalette(); };
$("#open-palette").onclick = openPalette;
document.addEventListener("keydown", e => {
  if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "k") { e.preventDefault(); openPalette(); return; }
  if (e.key === "Escape") {   // the window on top closes, one at a time
    if (!$("#palette").classList.contains("hidden")) closePalette(); else if (!$("#modal").classList.contains("locked")) $("#modal").classList.add("hidden");
    return;
  }
  if ((e.ctrlKey || e.metaKey) && /^[1-4]$/.test(e.key)) { e.preventDefault(); show(VIEWS[+e.key - 1]); return; }
  if (e.code === "Space" && audio.src && A11Y.space()) { e.preventDefault(); $("#pp").click(); return; }   // a button reached with the keyboard is pressed instead
  if (typing()) return;
  if (e.key === "/" && !A11Y.busy()) { e.preventDefault(); show("library"); $("#lib-search").focus(); }
  if ((e.key === "ArrowRight" || e.key === "ArrowLeft") && audio.src) { audio.currentTime += e.key === "ArrowRight" ? 5 : -5; drawPlayer(); }
  if ((e.key === "ArrowUp" || e.key === "ArrowDown") && audio.src) { e.preventDefault(); setVol(VOL + (e.key === "ArrowUp" ? .05 : -.05)); }
  if (e.key.toLowerCase() === "m" && !e.ctrlKey && !e.metaKey) $("#vol-btn").click();
});

// ---------------------------------------------------------------- health, settings, rules
$("#run-health").onclick = () => run("is everything ok?", "health");
$("#run-selftest").onclick = () => run("self test", "health");
const ACCENTS = {violet: ["#8b5cf6", "#22d3ee"], sunset: ["#f97316", "#ec4899"], lime: ["#84cc16", "#22d3ee"], ice: ["#60a5fa", "#a78bfa"], gold: ["#f59e0b", "#fde68a"]};
async function setSetting(d) {
  const r = await api("/api/settings", d);
  if (r.ok === false) { toast(t(!r.why ? "Couldn't save" : /folder/.test(r.why) ? "That folder couldn't be used" : r.why)); applySettings(); return false; }
  SET = r.settings || {...SET, ...d}; applySettings(); toast(t("Saved")); return true;
}
function seg(id, opts, key) {
  $(id).innerHTML = opts.map(([k, l]) => `<button class="${k === (SET[key] || opts[0][0]) ? "on" : ""}" data-k="${k}">${esc(l)}</button>`).join("");
  $$(`${id} button`).forEach(b => b.onclick = () => setSetting({[key]: b.dataset.k}));
}
function applySettings() {
  setUiLang(SET.report_lang || "en");
  document.body.dataset.accent = SET.accent || "violet";
  document.body.dataset.theme = SET.theme || "midnight";
  document.body.dataset.density = SET.density || "comfortable";
  seg("#seg-profile", Object.entries(PROFILES), "profile");
  seg("#seg-theme", [["midnight", "Midnight"], ["oled", "OLED black"]], "theme");
  seg("#seg-density", [["comfortable", "Comfortable"], ["compact", "Compact"]], "density");
  $("#swatches").innerHTML = Object.entries(ACCENTS).map(([k, [a, b]]) => `<button class="sw ${k === (SET.accent || "violet") ? "on" : ""}" data-a="${k}" title="${esc(t(k))}" style="background:linear-gradient(135deg,${a},${b})"></button>`).join("");
  $$("#swatches .sw").forEach(b => b.onclick = () => { setSetting({accent: b.dataset.a}); setTimeout(drawPlayer, 60); });
  if ($("#set-tag")) { $("#set-tag").checked = SET.tag !== "off"; $("#set-tagfile").value = SET.tag_file || ""; }
  $("#set-chime").checked = SET.chime !== "off"; if ($("#set-stems")) $("#set-stems").checked = SET.stems === "on"; $("#set-learn").checked = SET.learn !== "off"; $("#set-notify").checked = SET.notify !== "off";
  if (document.activeElement !== $("#set-nick")) $("#set-nick").value = SET.nickname || "";
  if (document.activeElement !== $("#set-album")) $("#set-album").value = SET.album || "";
  $("#set-album").placeholder = `${SET.nickname || SET.nick || "Your"}'s Beats`;
  greet();
  $("#lang-grid").innerHTML = langCards(SET.report_lang || "");
  $$("#lang-grid .lang").forEach(b => b.onclick = () => setSetting({report_lang: b.dataset.l}));
  if (document.activeElement !== $("#set-beats")) $("#set-beats").value = SET.beats_dir || SET.beats_dir_now || "";
  $("#default-beats").disabled = !SET.beats_dir;
  if ((!SET.nickname || !SET.report_lang) && !$("#modal").dataset.asked) askName();
  drawLib();
}
$("#set-nick").onchange = e => { const v = e.target.value.trim(); if (v) setSetting({nickname: v}); else e.target.value = SET.nickname || ""; };
$("#set-album").onchange = e => setSetting({album: e.target.value.trim()});
$("#retag-all").onclick = async () => {
  const b = $("#retag-all"); b.disabled = true; $("#retag-out").textContent = "Updating the tags…";
  const r = await api("/api/retag", {});
  b.disabled = false; $("#retag-out").textContent = r.ok ? t("Done - {0} of {1} beats updated.", r.done, r.of) : "Couldn't update the tags.";
  loadBeats();
};
// language cards: a letter of the script, the name in its own language, and the English name under it
const LANG_META = {en: ["Aa", "English", "English"], ar: ["ع", "العربية", "Arabic · Saudi"], zh: ["文", "中文", "Chinese · Simplified"],
  hi: ["अ", "हिन्दी", "Hindi"], es: ["Ñ", "Español", "Spanish · Mexico"], fr: ["É", "Français", "French"], bn: ["অ", "বাংলা", "Bengali"],
  pt: ["Ç", "Português", "Portuguese · Brazil"], ru: ["Я", "Русский", "Russian"], ur: ["ے", "اردو", "Urdu"], tr: ["Ş", "Türkçe", "Turkish"],
  id: ["Ng", "Bahasa Indonesia", "Indonesian"], ja: ["あ", "日本語", "Japanese"], ko: ["한", "한국어", "Korean"], de: ["Ä", "Deutsch", "German"]};
function langCards(on) {
  return UI_LANGS.map(c => { const [g, n, e] = LANG_META[c] || ["?", UI_LANG_NAMES[c], c];
    return `<button class="lang ${c === on ? "on" : ""}" data-l="${c}" data-no-tr title="${esc(e)}"><span class="lg">${g}</span>` +
      `<span class="ln"><b>${n}</b><small>${esc(e)}</small></span><span class="ck"><svg viewBox="0 0 24 24"><path d="M5 12l5 5 9-10"/></svg></span></button>`; }).join("");
}
// settings side menu: click = scroll to the section, the menu follows what's on screen
$$("#set-nav button").forEach(a => a.onclick = () => { const s = $("#" + a.dataset.s); s.scrollIntoView({behavior: "smooth", block: "start"}); if (A11Y.ring()) s.focus({preventScroll: true}); });
(() => {
  const marks = () => { const nav = $$("#set-nav button"); if (!nav.length || !$("#v-settings").offsetParent) return;
    let cur = nav[0].dataset.s;
    for (const a of nav) { const r = $("#" + a.dataset.s).getBoundingClientRect(); if (r.top < 160) cur = a.dataset.s; }
    nav.forEach(a => a.classList.toggle("on", a.dataset.s === cur)); };
  document.addEventListener("scroll", marks, true); setTimeout(marks, 300);
})();
function askName() {   // first start: language + name - both required, the window can't be closed without them
  const m = $("#modal");
  m.dataset.asked = "1"; m.classList.add("locked");
  let pick = SET.report_lang || "";
  const draw = () => {
    setUiLang(pick || "en");
    $("#modal-body").innerHTML = `<h2>${t("Welcome to MooNxShaDoOW's Beat Lab")}</h2><p class="sub">${t("Pick your language and your name - both are needed to start.")}</p>
      <div class="lang-grid first">${langCards(pick)}</div>
      <p class="sub">${t("Your name goes on every beat you make, as the artist.")}</p>
      <div class="alb-new"><input id="nick-in" maxlength="60" placeholder="${esc(t("Your producer name"))}" spellcheck="false" value="${esc(SET.nickname || "")}"><button class="go sm" id="nick-ok" ${pick ? "" : "disabled"}>${t("Let's go")}</button></div>`;
    $$("#modal-body .lang").forEach(b => b.onclick = () => { const v = $("#nick-in").value; pick = b.dataset.l; draw(); $("#nick-in").value = v; $("#nick-in").oninput(); $("#nick-in").focus(); });
    const i = $("#nick-in");
    i.oninput = () => $("#nick-ok").disabled = !pick || !i.value.trim();
    i.oninput();
    i.onkeydown = e => { if (e.key === "Enter") $("#nick-ok").click(); };
    $("#nick-ok").onclick = async () => {
      const v = i.value.trim(); if (!v || !pick) return i.focus();
      if (await setSetting({nickname: v, report_lang: pick})) { m.classList.remove("locked"); m.classList.add("hidden"); }
    };
  };
  draw(); m.classList.remove("hidden"); setTimeout(() => $("#nick-in").focus(), 60);
}
// ---------------------------------------------------------------- folder: keep it free of junk (tidy_studio.py)
const fsz = n => n >= 1e8 ? (n / 1e9).toFixed(2) + " GB" : (n / 1e6).toFixed(1) + " MB";
async function loadFolder() {
  const body = $("#fc-body"); body.innerHTML = `<div class="skel" style="height:60px"></div>`; $("#fc-total").textContent = "";
  const r = await api("/api/tidy");
  if (!r.ok) { body.innerHTML = `<p class="sub">${esc(t("Couldn't start"))}</p>`; return; }
  $("#fc-total").textContent = fsz(r.total);
  const max = Math.max(1, ...r.biggest.map(b => b[1]));
  const big = r.biggest.map(([n, s, d]) => `<div class="fc-row"><span data-no-tr>${esc(n)}${d ? "\\" : ""}</span><i><b style="width:${Math.max(2, s / max * 100)}%"></b></i><em>${fsz(s)}</em></div>`).join("");
  const junk = r.junk.length ? `<h4>${t("Junk the program no longer uses")} · ${fsz(r.junk_total)}</h4>` + r.junk.map(([p, why, s]) =>
      `<div class="fc-junk"><span data-no-tr>${esc(p)}</span><small>${esc(why)}</small><em>${fsz(s)}</em></div>`).join("")
      + `<button class="go sm" id="fc-move">${t("Move the junk to _to_delete")}</button>` : `<p class="fc-ok">✓ ${t("No junk - the folder is clean.")}</p>`;
  const bin = r.bin ? `<div class="fc-bin"><span>${t("_to_delete holds {0}", fsz(r.bin))}</span>
      <input id="fc-confirm" placeholder="${esc(t("Type DELETE"))}" spellcheck="false" dir="ltr"><button class="ghost sm danger" id="fc-empty">${t("Delete for good")}</button></div>` : "";
  body.innerHTML = `<div class="fc-big">${big}</div>${junk}${bin}`;
  const mv = $("#fc-move");
  if (mv) mv.onclick = async () => { mv.disabled = true; const m = await api("/api/tidy", {action: "move"});
    toast(m.ok ? t("Moved {0} item(s), {1}", m.moved.length, fsz(m.bytes)) + (m.failed.length ? " · " + t("some were in use") : "") : t("Couldn't start")); loadFolder(); };
  const em = $("#fc-empty");
  if (em) em.onclick = async () => { const c = $("#fc-confirm").value; if (c.trim().toUpperCase() !== "DELETE") { $("#fc-confirm").focus(); return toast(t("Type DELETE")); }
    em.disabled = true; const e = await api("/api/tidy", {action: "empty", confirm: c}); toast(e.ok ? t("Deleted for good: {0}", fsz(e.bytes)) : t("Couldn't start")); loadFolder(); };
}
$("#fc-scan").onclick = loadFolder;
$("#remake-word").onclick = async () => {
  const b = $("#remake-word"); b.disabled = true; $("#remake-out").textContent = t("Remaking the Word reports…");
  const r = await api("/api/remake_word", {});
  b.disabled = false; $("#remake-out").textContent = r.ok ? `✓ ${r.done}` : t("Couldn't start");
};
$("#set-beats").onchange = e => setSetting({beats_dir: e.target.value.trim()}).then(ok => ok && loadBeats());
$("#default-beats").onclick = () => setSetting({beats_dir: ""}).then(ok => ok && loadBeats());
$("#pick-beats").onclick = () => {
  if (HOST) host("pickfolder:" + ($("#set-beats").value || ""));
  else { $("#set-beats").focus(); $("#set-beats").select(); }
};
$("#set-chime").onchange = e => setSetting({chime: e.target.checked ? "on" : "off"});
if ($("#set-tag")) {   // producer tag: off at first; MooNxShaDoOW's (a credit to the studio's creator) or the user's own
  $("#set-tag").onchange = e => setSetting({tag: e.target.checked ? "on" : "off"});
  $("#set-tagfile").onchange = e => setSetting({tag_file: e.target.value.trim()});
  $("#default-tag").onclick = () => { $("#set-tagfile").value = ""; setSetting({tag_file: ""}); };
  $("#pick-tag").onclick = () => { if (HOST) host("pickfile:tag"); else { $("#set-tagfile").focus(); $("#set-tagfile").select(); } };
}
if ($("#set-stems")) $("#set-stems").onchange = e => setSetting({stems: e.target.checked ? "on" : "off"});
$("#set-learn").onchange = e => setSetting({learn: e.target.checked ? "on" : "off"});
$("#learn-forget").onclick = () => setSetting({learn_forget: true});
$("#set-notify").onchange = e => { setSetting({notify: e.target.checked ? "on" : "off"}); if (e.target.checked && "Notification" in window && Notification.permission === "default") Notification.requestPermission(); };
addEventListener("DOMContentLoaded", () => { if (VIEWS.includes(location.hash.slice(1))) show(location.hash.slice(1)); });   // (once every page's own file is there)

// ---------------------------------------------------------------- the app listens: light that moves with the music
// (Web Audio analyser on the player - runs only while a beat plays)
let AN = null, ANbuf = null, raf = 0;
function ensureAnalyser() {
  if (AN) return;
  try {
    const ctx = new (window.AudioContext || window.webkitAudioContext)();
    const src = ctx.createMediaElementSource(audio);
    AN = ctx.createAnalyser(); AN.fftSize = 512; AN.smoothingTimeConstant = .78;
    src.connect(AN); GAIN = ctx.createGain(); AN.connect(GAIN); GAIN.connect(ctx.destination); setVol(VOL, true);
    ANbuf = new Uint8Array(AN.frequencyBinCount);
    audio.addEventListener("play", () => { ctx.resume(); loop(); });
  } catch (e) { AN = null; }
}
// light on the PC: ~25 updates a second (not 60), the values go only to the few elements that glow (not the whole page),
// and while the studio is making a beat the big background lights stay still - the render gets the CPU
const GLOW_EL = () => [document.querySelector(".bg"), $("#player"), document.querySelector(".brand")].filter(Boolean);
let lastGlow = 0, glowOn = false;
function setGlow(p, g, all) {
  GLOW_EL().forEach((el, i) => { if (i === 0 && !all) { el.style.setProperty("--pulse", 0); el.style.setProperty("--glow", 0); return; }
    el.style.setProperty("--pulse", p); el.style.setProperty("--glow", g); });
}
function loop() {
  cancelAnimationFrame(raf);
  if (!AN || audio.paused || document.hidden) { if (glowOn) { setGlow(0, 0, true); glowOn = false; } return; }
  raf = requestAnimationFrame(loop);
  const now = performance.now();
  if (now - lastGlow < 40) return;
  lastGlow = now;
  AN.getByteFrequencyData(ANbuf);
  let lo = 0, mid = 0;
  for (let i = 1; i < 6; i++) lo += ANbuf[i];          // ~40-250 Hz: kick + 808
  for (let i = 12; i < 60; i++) mid += ANbuf[i];       // the music above it
  lo = lo / 5 / 255; mid = mid / 48 / 255;
  setGlow(Math.pow(lo, 2.2).toFixed(3), mid.toFixed(3), !BUSY);
  glowOn = true;
}
document.addEventListener("visibilitychange", loop);
audio.addEventListener("play", () => { ensureAnalyser(); loop(); }, {once: false});
audio.addEventListener("pause", loop);


// ---------------------------------------------------------------- the app window (custom title bar, taskbar progress)
const HOST = window.chrome && window.chrome.webview;
const host = m => { try { HOST && HOST.postMessage(m); } catch (e) {} };
let lastBusy = null, lastProg = "";
function titleJob(s) {
  const run = !!s.running;
  if (run !== lastBusy) { host("busy:" + (run ? 1 : 0)); if (lastBusy && !run && !/^STOPPED/m.test((s.card && s.card.text) || "")) host("done"); lastBusy = run; }
  const chip = $("#tb-job"); if (!chip) return;
  chip.classList.toggle("hidden", !run);
  let prog = "off";
  if (run) {
    const pct = s.eta ? Math.min(97, Math.round(s.elapsed / s.eta * 100)) : null;
    $("#tb-job-t").textContent = (s.stopping ? t("Stopping") : (sayReq(s.text) || t("Working…"))).slice(0, 40) + " · " + mmss(s.elapsed) + (pct != null ? " · " + pct + "%" : "");
    chip.classList.toggle("indet", pct == null);
    if (pct != null) $("#tb-job-bar").style.width = pct + "%";
    prog = pct == null ? "-1" : String(pct);
  }
  if (prog !== lastProg) { host("prog:" + prog); lastProg = prog; }
}
function titleNP() {
  const np = $("#tb-np"); if (!np) return;
  np.classList.toggle("hidden", !CUR);
  if (!CUR) return;
  $("#tb-np-t").textContent = $("#p-title").textContent;
  $("#tb-np-ic").innerHTML = audio.paused ? '<path d="M7 5l12 7-12 7z"/>' : '<path d="M7 5h4v14H7zM13 5h4v14h-4z"/>';
  np.classList.toggle("on", !audio.paused);
}
audio.addEventListener("play", titleNP); audio.addEventListener("pause", titleNP); audio.addEventListener("loadedmetadata", titleNP);
if (HOST) {
  document.body.classList.add("native");
  HOST.addEventListener("message", e => {
    const d = String(e.data || "");
    if (d.startsWith("tagfile:")) { const p = d.slice(8); if (p) { $("#set-tagfile").value = p; setSetting({tag_file: p}); } return; }
    if (d.startsWith("folder:")) { const p = d.slice(7); if (p) { $("#set-beats").value = p; setSetting({beats_dir: p}).then(ok => ok && loadBeats()); } return; }
    if (!d.startsWith("state:")) return;
    const [mx, pin, full, act] = d.slice(6).split(",").map(Number);
    document.body.classList.toggle("full", !!full);
    document.body.classList.toggle("inactive", !act);
    $("#tb-pin").classList.toggle("on", !!pin); $("#tb-pin").title = pin ? "Stop keeping on top" : "Keep on top";
    $("#tb-full").classList.toggle("on", !!full);
    $("#tb-max").title = mx ? "Restore" : "Maximise";
    $("#tb-max-ic").innerHTML = mx ? '<rect x="5" y="8" width="11" height="11" rx="1.5"/><path d="M8 8V6.5A1.5 1.5 0 0 1 9.5 5H17.5A1.5 1.5 0 0 1 19 6.5V14.5A1.5 1.5 0 0 1 17.5 16H16"/>' : '<rect x="6" y="6" width="12" height="12" rx="1.5"/>';
  });
  $("#tb-min").onclick = () => host("min");
  $("#tb-max").onclick = () => host("max");
  $("#tb-close").onclick = () => host("close");
  $("#tb-pin").onclick = () => host("pin");

  $("#tb-full").onclick = () => host("full");
  $("#tb-job").onclick = () => show("create");
  $("#tb-np").onclick = () => $("#pp").click();
  // drag / double-click to maximise (used only where the WebView2 runtime can't do it from the CSS app-region itself)
  $("#tbar").addEventListener("mousedown", e => { if (e.button === 0 && !e.target.closest("button") && e.detail === 1) host("drag"); });
  $("#tbar").addEventListener("dblclick", e => { if (!e.target.closest("button")) host("max"); });
  document.addEventListener("keydown", e => {
    if (e.key === "F11") { e.preventDefault(); host("full"); }
    else if (e.key === "Escape" && document.body.classList.contains("full")) host("unfull");
  });
  host("hello");
}

// pictures cut off while the engine is still loading (the window asks for everything at once): try again, a few times
document.querySelectorAll("img").forEach(im => {
  let n = 0;
  im.addEventListener("error", () => { if (n++ < 6) setTimeout(() => { im.src = im.src.split("?")[0] + "?r=" + n; }, 800 * n); });
  if (im.complete && !im.naturalWidth && im.getAttribute("src")) im.dispatchEvent(new Event("error"));
});
window.__appReady = true;   // the self-repair in index.html stops here
try { sessionStorage.removeItem("sd_reload"); } catch (e) {}

document.addEventListener("click", e => { if (!e.target.closest(".row-item.rating .rate")) $$(".row-item.rating").forEach(r => r.classList.remove("rating")); });
document.addEventListener("keydown", e => { if (e.key === "Escape") $$(".row-item.rating").forEach(r => {
  const back = r.contains(document.activeElement); r.classList.remove("rating"); const y = r.querySelector("[data-rateopen]");
  y.setAttribute("aria-expanded", "false"); if (back) y.focus({preventScroll: true}); }); });

// ---------------------------------------------------------------- 'works better online' (19 Dec)
// Shown beside the pin only while the internet is gone (at launch or mid-session); gone again as soon as it's back.
// Two misses in a row before it shows (a blip doesn't flash it); checked every 30 s online, every 8 s offline.
(() => {
  const chip = $("#tb-net"); if (!chip) return;
  let misses = 0, timer = null, shown = false;
  const show = on => {
    if (on === shown) return;
    shown = on;
    if (on) { chip.classList.remove("hidden"); chip.classList.add("fade"); requestAnimationFrame(() => chip.classList.remove("fade")); }
    else { chip.classList.add("fade"); setTimeout(() => { if (!shown) chip.classList.add("hidden"); }, 360); }
  };
  const check = async () => {
    clearTimeout(timer);
    let ok = navigator.onLine;
    if (ok) { try { const r = await fetch("/api/net", {cache: "no-store"}); ok = (await r.json()).online !== false; } catch (e) { ok = true; } }   // the app itself not answering isn't 'offline'
    misses = ok ? 0 : misses + 1;
    if (ok) show(false); else if (misses >= 2 || !navigator.onLine) show(true);
    timer = setTimeout(check, shown || misses ? 8000 : 30000);
  };
  addEventListener("offline", () => { misses = 1; check(); });
  addEventListener("online", () => { misses = 0; check(); });
  setTimeout(check, 1500);
})();


// ---------------------------------------------------------------- update notice (22 Dec, like the Mic Lab): GitHub once a day
async function drawUpdate(u) {
  try { u = u || await api("/api/update"); } catch (e) { return; }
  if (!u) return;
  $("#upd").classList.toggle("hidden", !u.available);
  $("#upd-v").textContent = u.available ? "v" + u.version : "";
  if (window.updateNews) updateNews(u);
  const c = $("#set-updates"); if (c) c.checked = u.on !== false;
}
$("#upd-get").onclick = async () => drawUpdate(await api("/api/update", {open: true}));
$("#upd-later").onclick = async () => drawUpdate(await api("/api/update", {later: true}));
$("#set-updates").onchange = async e => drawUpdate(await api("/api/update", {on: e.target.checked}));
drawUpdate(); setInterval(drawUpdate, 30 * 60 * 1000);


// ---------------------------------------------------------------- 22 Dec: the rap writing pad
// The beat's sections in the bars a rapper counts, one box per section (one line per bar), the section that's playing
// lit up, click a section's name to play from there. Saved by itself into <beats>/Lyrics/<beat>.json.
const SEC_NAMES = {intro: "Intro", verse: "Verse", hook: "Hook", bridge: "Bridge", outro: "Outro", breakdown: "Breakdown"};
function secLabel(n) { const m = String(n).match(/^([a-z]+)(\d*)$/); return m ? T_(SEC_NAMES[m[1]] || m[1]) + (m[2] ? " " + m[2] : "") : n; }
let PAD = null;
async function copyText(s) {
  try { await navigator.clipboard.writeText(s); return true; } catch (e) {}   // (not allowed in every window: the old way then)
  const a = document.createElement("textarea"), was = document.activeElement;
  a.value = s; a.style.cssText = "position:fixed;opacity:0"; ($("#modal-body") || document.body).appendChild(a); a.select();
  let ok = false; try { ok = document.execCommand("copy"); } catch (e) {}
  a.remove(); if (was && was.focus) was.focus({preventScroll: true});
  return ok;
}
async function writePad(name) {
  const b = BEATS.find(x => x.name === name) || {name};
  $("#modal-body").innerHTML = `<h2>${esc(niceName(b, name))}</h2><div class="skel" style="margin-top:14px"></div>`;
  $("#modal").classList.remove("hidden");
  const r = await api("/api/lyrics?f=" + encodeURIComponent(name));
  if (!r || !r.ok) { $("#modal-body").innerHTML += `<p class="sub">${T_("Couldn't start")}</p>`; return; }
  PAD = {name, parts: {...(r.parts || {})}, secs: r.sections || []};
  const secs = PAD.secs.length ? PAD.secs : [["verse1", 0, 0, 16]];
  $("#modal-body").innerHTML = `<h2>${esc(niceName(b, name))}</h2>
    <p class="sub">${T_("One line per bar. Click a section's name to hear it - the part that's playing lights up. Saved as you type.")}${r.bpm ? ` · ${r.bpm} BPM` : ""}</p>
    <div class="pad">${secs.map(([n, st, len, bars], i) => {
      const lines = (PAD.parts[i] || "").split("\n").filter(x => x.trim()).length;
      return `<div class="pad-sec ${n.startsWith("hook") ? "hook" : ""}" data-padsec="${i}" data-st="${st}" data-en="${st + len}">
        <button class="pad-h" data-padplay="${st}"><b>${esc(secLabel(n))}</b><small>${T_("{0} bars", bars)} · ${mmss(st)}</small><em data-padcount="${i}">${lines}/${bars}</em></button>
        <textarea class="pad-t" data-padt="${i}" rows="${Math.min(Math.max(bars, 2), 16)}" spellcheck="false" placeholder="${esc(T_(n.startsWith("hook") ? "The hook - the line everyone remembers" : "Your bars"))}">${esc(PAD.parts[i] || "")}</textarea></div>`;
    }).join("")}</div><div class="px-foot"><span class="sub" id="pad-saved" role="status"></span><button class="ghost sm" id="pad-copy">${T_("Copy all")}</button></div>`;
  $("#pad-copy").onclick = async () => {   // every section with its name, ready for a message or a notes app
    const all = secs.map(([n], i) => [n, (PAD.parts[i] || "").trim()]).filter(x => x[1]).map(([n, x]) => `[${secLabel(n)}]\n${x}`).join("\n\n");
    if (!all) return toast(T_("Nothing written yet"));
    toast(await copyText(all) ? T_("Copied") : T_("Couldn't copy. Select the text and press Ctrl+C."));
  };
  let tm = null;
  $$("#modal-body [data-padt]").forEach(ta => ta.oninput = () => {
    const i = ta.dataset.padt, bars = PAD.secs[i] ? PAD.secs[i][3] : 16;
    PAD.parts[i] = ta.value;
    $(`[data-padcount="${i}"]`).textContent = `${ta.value.split("\n").filter(x => x.trim()).length}/${bars}`;
    clearTimeout(tm); tm = setTimeout(async () => { const s = await api("/api/lyrics", {f: name, parts: PAD.parts}); $("#pad-saved").textContent = s.ok ? T_("Saved") : T_("Couldn't save"); }, 600);
  });
  $$("#modal-body [data-padplay]").forEach(h => h.onclick = async () => {
    const st = +h.dataset.padplay;
    if (!CUR || CUR.name !== name) await play(name);
    const go = () => { audio.currentTime = st; audio.play(); };
    if (audio.readyState >= 1) go(); else audio.addEventListener("loadedmetadata", go, {once: true});
  });
}
setInterval(() => {   // the section that's playing
  if (!PAD || $("#modal").classList.contains("hidden") || !CUR || CUR.name !== PAD.name) return;
  const t_ = audio.currentTime;
  $$("#modal-body [data-padsec]").forEach(d => d.classList.toggle("now", !audio.paused && t_ >= +d.dataset.st && t_ < +d.dataset.en));
}, 250);
