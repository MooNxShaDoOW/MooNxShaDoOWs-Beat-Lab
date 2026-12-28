// MooNxShaDoOW's Beat Lab - the note editor (Mixer > Edit a beat > Notes): a small piano roll for one part of a beat.
// The changes wait in MX.ed.notes with the Mixer's other changes; "Make the new version" sends them (noteOps) and note_edit.py puts them in.
"use strict";
(() => {
  const NAMES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"], ROW = 16, SHOW = 64;   // SHOW: 16ths on screen
  const pn = m => NAMES[(m % 12 + 12) % 12] + (Math.floor(m / 12) - 1), clamp = (v, a, b) => Math.min(b, Math.max(a, v)), E = s => esc(t(s));
  let N = null;                                                               // the open editor

  // what the Mixer sends for a part: only sections and notes that changed
  window.noteOps = () => {
    const out = {};
    Object.entries((MX.ed && MX.ed.notes) || {}).forEach(([part, secs]) => {
      if (MX.ed.reroll.includes(part)) return;                                // "New melody" replaces the part anyway
      const p = {};
      Object.entries(secs).forEach(([i, s]) => { const o = ops(s); if (o) p[i] = o; });
      if (Object.keys(p).length) out[part] = p;
    });
    return out;
  };
  function ops(s) {
    const have = new Set(s.now.map(n => n.i)), o = {sum: s.sum, set: [], del: s.was.map((_, i) => i).filter(i => !have.has(i)), add: []};
    s.now.forEach(n => {
      if (n.i < 0) return o.add.push([n.t, n.m, n.d]);
      const w = s.was[n.i];
      if (w[0] !== n.t || w[1] !== n.m || w[2] !== n.d) o.set.push([n.i, n.t, n.m, n.d]);
    });
    return o.set.length || o.del.length || o.add.length ? o : null;
  }

  window.editNotes = async part => {
    const beat = MX.beat, me = N = {part, beat, page: 0, k: 0, sel: -1, inkey: true, undo: [], redo: [], len: 2};
    $("#modal-body").innerHTML = `<h2>${E("Change the notes")}</h2><div id="nr"><div class="skel" style="height:220px"></div></div>`;
    $("#modal").classList.remove("hidden");
    const r = await api(`/api/mixer/notes?f=${encodeURIComponent(beat)}&part=${part}`);
    if (N !== me || !$("#nr") || MX.beat !== beat) return;
    if (!r.ok) { $("#nr").innerHTML = `<p class="sub" role="alert">${esc(t(r.why || "Couldn't start"))}</p>`; return; }
    Object.assign(N, r);
    N.step = r.bar / 16; N.per = 16 * r.felt;                                 // 16ths in a bar as it is counted
    MX.ed.notes = MX.ed.notes || {};
    const kept = MX.ed.notes[part] || {};
    MX.ed.reroll = MX.ed.reroll.filter(x => x !== part);
    N.secs = r.sections.map(s => kept[s.i] && kept[s.i].sum === s.sum ? {...s, ...kept[s.i]} : {...s, was: s.notes, now: s.notes.map((n, i) => ({i, t: n[0], m: n[1], d: n[2]}))});
    N.k = Math.max(0, N.secs.findIndex(s => s.name.startsWith("hook") && s.now.length)); if (!N.secs[N.k].now.length) N.k = Math.max(0, N.secs.findIndex(s => s.now.length));
    draw(); watch(me);
  };
  function watch(me) {
    if (N !== me) return;
    if (!$("#nr") || $("#modal").classList.contains("hidden")) { hush(); N = null; if (MX.tab === "beat") mxDraw(); return; }
    setTimeout(watch, 250, me);
  }
  const sec = () => N.secs[N.k], steps = () => sec().bars * 16;
  const secName = s => (s.name.startsWith("hook") && s.hooks > 1 ? t("Hook (all {0})", s.hooks) : secLabel(s.name));
  const inKey = (m, tm) => { const s = sec(), b = clamp(Math.floor((tm + N.step / 2) / N.bar), 0, s.keys.length - 1); return s.keys[b].includes((m % 12 + 12) % 12); };
  function place(tm) {                                                        // where a note is, in words
    const st = Math.max(0, Math.round(tm / N.step)), beat = (st % N.per) / (N.per / 4) + 1;
    return t("bar {0}, beat {1}", Math.floor(st / N.per) + 1, +beat.toFixed(2));
  }
  const length = d => t("{0} beats long", +(d / N.step / (N.per / 4)).toFixed(2));

  function draw() {
    const s = sec(), inst = N.name;
    $("#nr").innerHTML = `<p class="sub"><b>${E(mxPart(N.part))}</b> · <span data-no-tr>${esc(inst)}</span> · <span data-no-tr>${esc(N.key)}</span></p>
      <div class="nr-top">
        <label class="vo-f"><span>${E("Section")}</span><select class="mx-sel" id="nr-sec">${N.secs.map((x, i) => `<option value="${i}" ${i === N.k ? "selected" : ""}>${esc(secName(x))}${ops(x) ? " *" : ""}</option>`).join("")}</select></label>
        <span class="nr-page"><button class="icon-btn" id="nr-prev" title="${E("Earlier bars")}">‹</button><span id="nr-bars" role="status"></span><button class="icon-btn" id="nr-next" title="${E("Later bars")}">›</button></span>
        <button class="ghost sm" id="nr-play">${E("Listen")}</button>
        <label class="vo-ch"><input type="checkbox" id="nr-key" ${N.inkey ? "checked" : ""}> ${E("Only notes in the key")}</label></div>
      ${s.hooks > 1 ? `<p class="nr-hook">${E("The hooks are always the same: a change here goes into every hook.")}</p>` : ""}
      <div class="nr-wrap" id="nr-wrap"><div class="nr-keys" id="nr-keys" aria-hidden="true"></div><div class="nr-grid" id="nr-grid" role="group" aria-label="${E("The notes")}"></div></div>
      <p class="sub nr-say" id="nr-say" role="status"></p>
      <div class="nr-tools"><button class="ghost sm" id="nr-add">${E("Add a note")}</button><button class="ghost sm" id="nr-del">${E("Remove the note")}</button>
        <button class="ghost sm" id="nr-shorter">${E("Shorter")}</button><button class="ghost sm" id="nr-longer">${E("Longer")}</button>
        <button class="ghost sm" id="nr-undo">${E("Undo")}</button><button class="ghost sm" id="nr-redo">${E("Redo")}</button><button class="ghost sm" id="nr-back">${E("Put this section back")}</button></div>
      <details class="nr-help"><summary>${E("How it works")}</summary><p>${E("Mouse: click an empty place to add a note, drag a note to move it, drag its right end to change its length, right-click to remove it.")}</p>
        <p>${E("Keys: arrows move the note, Shift with left or right changes its length, Shift with up or down moves it an octave, Delete removes it, Enter plays it, Ctrl+Z undoes.")}</p></details>
      <div class="px-foot"><span class="sub">${E("Then press Make the new version in the Mixer. Your original stays as it is.")}</span><button class="go sm" id="nr-done">${E("Done")}</button></div>`;
    $("#nr-sec").onchange = e => { hush(); N.k = +e.target.value; N.page = 0; N.sel = -1; draw(); $("#nr-sec").focus(); };
    $("#nr-prev").onclick = () => page(-1); $("#nr-next").onclick = () => page(1);
    $("#nr-play").onclick = listen;
    $("#nr-key").onchange = e => { N.inkey = e.target.checked; };
    $("#nr-add").onclick = addKey; $("#nr-del").onclick = () => drop(N.sel);
    $("#nr-shorter").onclick = () => size(-1); $("#nr-longer").onclick = () => size(1);
    $("#nr-undo").onclick = () => back(N.undo, N.redo); $("#nr-redo").onclick = () => back(N.redo, N.undo);
    $("#nr-back").onclick = () => { if (!ops(sec())) return; keep(); sec().now = sec().was.map((n, i) => ({i, t: n[0], m: n[1], d: n[2]})); N.sel = -1; done(); };
    $("#nr-done").onclick = () => $("#modal").classList.add("hidden");
    // the rows: the instrument's own range
    $("#nr-keys").innerHTML = rows().map(m => `<span class="${m % 12 === 0 ? "c" : ""}" style="height:${ROW}px" data-no-tr>${m % 12 === 0 || N.hi - N.lo < 20 ? pn(m) : ""}</span>`).join("");
    const g = $("#nr-grid");
    g.style.height = rows().length * ROW + "px";
    g.onpointerdown = down; g.oncontextmenu = e => { e.preventDefault(); const b = e.target.closest(".nr-n"); if (b) drop(+b.dataset.n); };
    g.onkeydown = key;
    grid(); middle();
  }
  const rows = () => Array.from({length: N.hi - N.lo + 1}, (_, i) => N.hi - i);
  function middle() {
    const ms = sec().now.map(n => n.m).sort((a, b) => a - b), m = ms.length ? ms[ms.length >> 1] : (N.lo + N.hi) / 2, w = $("#nr-wrap");
    w.scrollTop = (N.hi - m) * ROW - w.clientHeight / 2;
  }
  const from = () => N.page * SHOW;
  function grid() {
    const s = sec(), g = $("#nr-grid"), a = from(), n = Math.min(SHOW, steps() - a), W = 100 / n;
    let h = "";
    rows().forEach((m, r) => {                                                 // out of the key: darker, bar by bar
      for (let b = 0; b < n / 16; b++) if (!s.keys[Math.min(s.keys.length - 1, a / 16 + b)].includes((m % 12 + 12) % 12)) h += `<i class="nr-off" style="top:${r * ROW}px;height:${ROW}px;left:${b * 16 * W}%;width:${16 * W}%"></i>`;
      if (m % 12 === 0) h += `<i class="nr-c" style="top:${(r + 1) * ROW}px"></i>`;
    });
    for (let i = 1; i < n; i++) if ((a + i) % (N.per / 16) === 0) h += `<i class="nr-v${(a + i) % N.per === 0 ? " bar" : (a + i) % (N.per / 4) === 0 ? " beat" : ""}" style="left:${i * W}%"></i>`;
    s.now.map((x, i) => [x, i]).filter(([x]) => x.t + x.d > (a + .01) * N.step - N.step / 2 && x.t < (a + n) * N.step - N.step / 2).sort((p, q) => p[0].t - q[0].t || p[0].m - q[0].m).forEach(([x, i]) => {
      const st = x.t / N.step - a, l = clamp(st, 0, n), w = Math.max(.35, Math.min(x.d / N.step, n - l) - (l - st));
      const old = x.i >= 0 && s.was[x.i][0] === x.t && s.was[x.i][1] === x.m && s.was[x.i][2] === x.d;
      h += `<button class="nr-n${old ? "" : " new"}${i === N.sel ? " sel" : ""}" data-n="${i}" style="top:${(N.hi - x.m) * ROW + 1}px;left:${l * W}%;width:${w * W}%;height:${ROW - 2}px" aria-pressed="${i === N.sel}" aria-label="${esc(`${pn(x.m)}, ${place(x.t)}, ${length(x.d)}`)}" data-no-tr><b></b></button>`;
    });
    h += `<i class="nr-head hidden" id="nr-head"></i>`;
    const at = document.activeElement && document.activeElement.closest && document.activeElement.closest(".nr-n");
    g.innerHTML = h;
    if (at && N.sel >= 0) focus();
    const b0 = Math.floor(a / N.per) + 1, b1 = Math.ceil((a + n) / N.per);
    $("#nr-bars").textContent = t("Bars {0}-{1} of {2}", b0, b1, Math.ceil(steps() / N.per));
    $("#nr-prev").disabled = !N.page; $("#nr-next").disabled = a + SHOW >= steps();
    $("#nr-undo").disabled = !N.undo.length; $("#nr-redo").disabled = !N.redo.length; $("#nr-back").disabled = !ops(s);
    ["del", "shorter", "longer"].forEach(x => $("#nr-" + x).disabled = N.sel < 0);
    const x = s.now[N.sel];
    $("#nr-say").textContent = x ? `${pn(x.m)} · ${place(x.t)} · ${length(x.d)}` : s.now.length ? t("Pick a note, or click an empty place to add one.") : t("This part is silent here. Click a place to add a note.");
  }
  function focus() { const b = $(`#nr-grid [data-n="${N.sel}"]`); if (b) { b.focus({preventScroll: true}); const w = $("#nr-wrap"), y = b.offsetTop; if (y < w.scrollTop) w.scrollTop = y - 20; else if (y > w.scrollTop + w.clientHeight - 30) w.scrollTop = y - w.clientHeight + 40; } }
  function page(d) { hush(); N.page = clamp(N.page + d, 0, Math.ceil(steps() / SHOW) - 1); N.sel = -1; grid(); }

  // ---------------------------------------------------------------- one change, with undo
  const snap = () => JSON.stringify([N.k, N.page, sec().now]);
  function keep() { N.undo.push(snap()); if (N.undo.length > 200) N.undo.shift(); N.redo = []; }
  function back(a, b) {
    if (!a.length) return;
    const [k, p, now] = JSON.parse(a.pop()), other = k !== N.k;
    N.k = k; b.push(snap()); N.page = p; sec().now = now; N.sel = -1;
    save(); if (other) draw(); else grid();
  }
  function save() {
    const s = sec(), P = MX.ed.notes[N.part] = MX.ed.notes[N.part] || {};
    if (ops(s)) P[s.i] = {sum: s.sum, was: s.was, now: s.now}; else delete P[s.i];
    if (!Object.keys(P).length) delete MX.ed.notes[N.part];
    const o = $("#nr-sec").options[N.k]; o.textContent = secName(s) + (ops(s) ? " *" : "");
  }
  function done() { hush(); settle(); save(); grid(); }
  function settle() {                                                         // an instrument with one voice: the changed note wins, the one before lets go
    const s = sec(), x = s.now[N.sel];
    if (!x || !N.mono) return;
    s.now = s.now.filter(n => n === x || Math.abs(n.t - x.t) >= .03);
    s.now.forEach(n => { if (n === x) return; if (n.t < x.t && n.t + n.d > x.t) n.d = Math.max(.03, x.t - n.t); else if (n.t > x.t && n.t < x.t + x.d) x.d = n.t - x.t; });
    N.sel = s.now.indexOf(x);
  }
  function up(m, tm, dir) {                                                   // the next pitch in that direction (in the key, if he wants)
    for (let q = m + dir; q >= N.lo && q <= N.hi; q += dir) if (!N.inkey || inKey(q, tm)) return q;
    return m;
  }
  function near(m, tm) { m = clamp(m, N.lo, N.hi); if (!N.inkey || inKey(m, tm)) return m; for (let d = 1; d < 7; d++) for (const q of [m - d, m + d]) if (q >= N.lo && q <= N.hi && inKey(q, tm)) return q; return m; }
  const at = st => st * N.step + (st % 2 ? N.swing * N.step * .5 : 0);        // a new note sits in the beat's swing
  function add(st, m) {
    const s = sec();
    keep();
    const tm = at(st);
    s.now.push({i: -1, t: tm, m: near(m, tm), d: Math.min(N.len * N.step, steps() * N.step - tm)});
    N.sel = s.now.length - 1; done(); blip(s.now[N.sel].m);
  }
  function drop(i) {
    if (i < 0 || !sec().now[i]) return;
    const had = document.activeElement && document.activeElement.closest(".nr-n"), tm = sec().now[i].t;
    keep(); sec().now.splice(i, 1);
    N.sel = -1;
    if (had) { let best = 1e9; sec().now.forEach((n, j) => { if (Math.abs(n.t - tm) < best) { best = Math.abs(n.t - tm); N.sel = j; } }); }   // by keyboard: on to the nearest
    done(); if (had) { show(); focus(); }
  }
  function size(k) {
    const x = sec().now[N.sel]; if (!x) return;
    const d = clamp(Math.round(x.d / N.step + k) * N.step, N.step / 2, steps() * N.step - x.t);
    if (d <= 0) return;
    keep(); x.d = d; N.len = clamp(Math.round(d / N.step), 1, 64); done();
  }
  function show() { const x = sec().now[N.sel]; if (!x) return; const p = clamp(Math.floor((x.t / N.step + .5) / SHOW), 0, Math.ceil(steps() / SHOW) - 1); if (p !== N.page) { N.page = p; grid(); } }
  function addKey() {
    const x = sec().now[N.sel], ms = sec().now.map(n => n.m).sort((a, b) => a - b);
    let st = x ? Math.round((x.t + x.d) / N.step) : from();
    const taken = q => sec().now.some(n => n.t < (q + 1) * N.step - .01 && n.t + n.d > q * N.step + .01);
    for (let i = 0, q = st; i < steps(); i++, q++) if (!taken(q % steps())) { st = q % steps(); break; }   // the first empty place from here
    if (st >= steps()) st = from();
    add(st, x ? x.m : ms.length ? ms[ms.length >> 1] : Math.round((N.lo + N.hi) / 2)); show(); grid(); focus();
  }
  function key(e) {
    const b = e.target.closest(".nr-n"); if (!b) return;
    const i = +b.dataset.n, x = sec().now[i], dir = {ArrowUp: 1, ArrowDown: -1, ArrowRight: 1, ArrowLeft: -1}[e.key];
    if (e.ctrlKey || e.metaKey || e.altKey) return;
    if (e.key === "Delete" || e.key === "Backspace") { e.preventDefault(); N.sel = i; drop(i); return; }
    if (e.key === "Enter" || e.key === " ") { e.preventDefault(); N.sel = i; grid(); focus(); blip(x.m); return; }
    if (!dir) return;
    e.preventDefault(); e.stopPropagation(); N.sel = i;
    if (e.key === "ArrowLeft" || e.key === "ArrowRight") {
      if (e.shiftKey) { size(dir); focus(); return; }
      const tm = x.t + dir * N.step;
      if (tm < -N.step / 2 || tm > steps() * N.step - N.step / 2) return;
      keep(); x.t = Math.max(0, tm); x.d = Math.min(x.d, steps() * N.step - x.t);
    } else {
      const m = e.shiftKey ? x.m + 12 * dir : up(x.m, x.t, dir);
      if (m < N.lo || m > N.hi || m === x.m) return;
      keep(); x.m = m; blip(m);
    }
    done(); show(); focus();
  }
  document.addEventListener("keydown", e => {
    if (!N || !$("#nr-grid") || !(e.ctrlKey || e.metaKey) || e.target.matches("input:not([type=checkbox]),textarea")) return;
    const k = e.key.toLowerCase();
    if (k === "z" && !e.shiftKey) { e.preventDefault(); back(N.undo, N.redo); } else if (k === "y" || (k === "z" && e.shiftKey)) { e.preventDefault(); back(N.redo, N.undo); }
  });

  // ---------------------------------------------------------------- the mouse (and a finger)
  function down(e) {
    if (e.button) return;
    const g = $("#nr-grid"), r = g.getBoundingClientRect(), n = Math.min(SHOW, steps() - from()), px = r.width / n;
    const b = e.target.closest(".nr-n");
    if (!b) {
      const st = from() + clamp(Math.floor((e.clientX - r.left) / px), 0, n - 1), m = N.hi - Math.floor((e.clientY - r.top) / ROW);
      e.preventDefault(); add(st, clamp(m, N.lo, N.hi)); focus(); return;
    }
    const x = sec().now[+b.dataset.n], q = b.getBoundingClientRect(), tail = e.clientX > q.right - Math.min(9, q.width / 3), was = {...x}, x0 = e.clientX, y0 = e.clientY;
    e.preventDefault(); N.sel = +b.dataset.n; grid(); focus(); blip(x.m);
    let moved = false, first = null;
    const mv = ev => {
      const ds = Math.round((ev.clientX - x0) / px), dm = -Math.round((ev.clientY - y0) / ROW);
      if (!moved && !ds && !dm) return;
      if (!moved) { moved = true; first = snap(); }
      const m = x.m;
      if (tail) x.d = clamp(ds ? Math.round(was.d / N.step + ds) * N.step : was.d, N.step / 2, steps() * N.step - was.t);
      else {
        x.t = ds ? clamp(was.t + ds * N.step, 0, (steps() - 1) * N.step) : was.t; x.d = Math.min(was.d, Math.max(N.step / 2, steps() * N.step - x.t));
        x.m = dm ? near(was.m + dm, x.t) : was.m;
        if (x.m !== m) blip(x.m);
      }
      grid();
    };
    const end = () => {
      removeEventListener("pointermove", mv); removeEventListener("pointerup", end); removeEventListener("pointercancel", end);
      if (!moved || !N) return;
      if (x.t === was.t && x.m === was.m && x.d === was.d) return grid();
      N.undo.push(first); N.redo = []; if (tail) N.len = clamp(Math.round(x.d / N.step), 1, 64);
      done(); focus();
    };
    addEventListener("pointermove", mv); addEventListener("pointerup", end); addEventListener("pointercancel", end);
  }

  // ---------------------------------------------------------------- hearing it
  let AC = null;
  function blip(m) {                                                          // the pitch at once, as a plain tone; Listen plays the real instrument
    try {
      AC = AC || new AudioContext(); if (AC.state === "suspended") AC.resume();
      const o = AC.createOscillator(), g = AC.createGain(), a = AC.currentTime;
      o.type = "triangle"; o.frequency.value = 440 * Math.pow(2, ((m < 45 ? m + 12 : m) - 69) / 12);
      g.gain.setValueAtTime(.0001, a); g.gain.exponentialRampToValueAtTime(.16, a + .01); g.gain.exponentialRampToValueAtTime(.0001, a + .28);
      o.connect(g).connect(AC.destination); o.start(a); o.stop(a + .3);
    } catch (e) {}
  }
  let on = null;
  function hush() { if (on) { clearInterval(on.tick); on = null; pvStop(); } if ($("#nr-play")) $("#nr-play").textContent = t("Listen"); if ($("#nr-head")) $("#nr-head").classList.add("hidden"); }
  async function listen() {
    if (on) return hush();
    const s = sec(), me = on = {tick: 0}, a = from(), n = Math.min(SHOW, steps() - a), secs = n * N.step;
    $("#nr-play").textContent = t("Stop");
    const r = await api("/api/mixer/notes", {f: N.beat, part: N.part, section: s.i, changes: ops(s) ? {[s.i]: ops(s)} : {}, start: a * N.step, secs});
    if (on !== me || !$("#nr-play")) return;
    if (!r.ok) { hush(); $("#nr-say").textContent = t(r.why || "Couldn't start"); return; }
    pvPlayUrl("/api/mixer/notes?k=" + r.k, () => { if (on === me) hush(); });
    let t0 = 0;
    me.tick = setInterval(() => {
      const h = $("#nr-head"); if (!h || on !== me) return;
      t0 = t0 || performance.now();
      const p = ((performance.now() - t0) / 1000 - .05) / secs;
      h.classList.toggle("hidden", p < 0 || p > 1); h.style.left = clamp(p, 0, 1) * 100 + "%";
      if (p > 1 + 1.4 / secs) hush();
    }, 40);
  }
})();
