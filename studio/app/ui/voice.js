// MooNxShaDoOW's Beat Lab - record your voice over a beat (the microphone button on a library row).
// The sound stays on this PC: it goes to the Beat Lab's own server on 127.0.0.1, which keeps it beside the beats (app/voice.py).
"use strict";
(() => {
  const E = s => esc(t(s)), clamp = (v, a, b) => Math.min(b, Math.max(a, v));
  const TAP = `registerProcessor("tap",class extends AudioWorkletProcessor{process(i){const c=i[0]&&i[0][0];if(c)this.port.postMessage([currentFrame,c.slice()]);return true}})`;
  const mem = {get: k => { try { return localStorage.getItem("voice." + k); } catch (e) { return null; } }, set: (k, v) => { try { localStorage.setItem("voice." + k, v); } catch (e) {} }};
  let V = null;                                                               // the open window: {name, ctx, beat, takes, cur, ...}
  const open = v => V === v && !!$("#vo") && !$("#modal").classList.contains("hidden");
  const say = (s, bad) => { const e = $("#vo-say"); if (e) { e.textContent = s; e.classList.toggle("bad", !!bad); } };

  window.recordVoice = async name => {
    shut();
    const v = V = {name, takes: [], cur: 0, buf: {}, state: ""};
    audio.pause(); if (window.pvStop) pvStop();
    $("#modal-body").innerHTML = `<h2>${E("Record your voice")}</h2><div id="vo"><div class="skel" style="height:120px"></div></div>`;
    $("#modal").classList.remove("hidden");
    const [r, l] = await Promise.all([api("/api/voice?f=" + encodeURIComponent(name)), api("/api/lyrics?f=" + encodeURIComponent(name))]);
    if (!open(v)) return;
    if (!r.ok) { $("#vo").innerHTML = `<p class="sub" role="alert">${esc(t(r.why || "Couldn't start"))}</p>`; return; }
    v.takes = r.takes; v.cur = v.takes.length ? v.takes[v.takes.length - 1].n : 0;
    v.secs = (l && l.sections) || []; v.bpm = (l && l.bpm) || (BEATS.find(b => b.name === name) || {}).bpm || 0;
    v.words = v.secs.map((s, i) => [s[0], ((l.parts || {})[i] || "").trim()]).filter(x => x[1]);
    draw();
    watch(v);
  };
  function watch(v) { if (V !== v) return; if (!open(v)) return shut(); meter(v); setTimeout(watch, 80, v); }
  function shut() {                                                          // closed: the microphone and the sound are off
    const v = V; V = null;
    if (!v) return;
    halt(v); mic(v, null);
    if (v.ctx) v.ctx.close();
  }
  function mic(v, s) { if (v.stream) v.stream.getTracks().forEach(x => x.stop()); v.stream = s; }

  function draw() {
    const v = V, b = BEATS.find(x => x.name === v.name) || {name: v.name};
    $("#vo").innerHTML = `<p class="sub"><span data-no-tr>${esc(niceName(b, v.name))}</span> · ${E("Put headphones on, so the microphone doesn't hear the beat. Your voice stays on this PC.")}</p>
      <div class="vo-top">
        <button class="go vo-rec" id="vo-rec">${E("Record")}</button>
        <label class="vo-f"><span>${E("Record from")}</span><select class="mx-sel" id="vo-from"><option value="0">${E("The beginning")}</option>${v.secs.filter(s => s[1] > 0).map(s => `<option value="${s[1]}">${esc(secLabel(s[0]))} · ${mmss(s[1])}</option>`).join("")}</select></label>
        <label class="vo-f hidden" id="vo-dev-f"><span>${E("Microphone")}</span><select class="mx-sel" id="vo-dev" data-no-tr></select></label>
        <label class="vo-ch"><input type="checkbox" id="vo-count" ${mem.get("count") === "0" ? "" : "checked"}> ${E("Count-in")}</label>
      </div>
      <div class="vo-meter" aria-hidden="true"><i id="vo-lvl"></i></div>
      <p class="vo-say" id="vo-say" role="status"></p>
      ${v.words.length ? `<details class="vo-words" ${v.open ? "open" : ""}><summary>${E("Your lyrics")}</summary>${v.words.map(([n, x]) => `<h4>${esc(secLabel(n))}</h4><p data-no-tr>${esc(x).replace(/\n/g, "<br>")}</p>`).join("")}</details>` : ""}
      <div id="vo-takes"></div>`;
    $("#vo-rec").onclick = () => v.state === "save" ? 0 : v.state ? stop(v) : record(v);
    $("#vo-count").onchange = e => mem.set("count", e.target.checked ? "1" : "0");
    if (v.from) $("#vo-from").value = v.from;
    $("#vo-from").onchange = e => v.from = e.target.value;
    devices(v); drawTakes();
  }
  async function devices(v) {
    if (!v.stream) return;
    const all = (await navigator.mediaDevices.enumerateDevices()).filter(d => d.kind === "audioinput" && d.label), s = $("#vo-dev");
    if (!open(v) || !s || all.length < 2) return;
    const now = v.stream.getAudioTracks()[0].getSettings().deviceId || "";
    s.innerHTML = all.map(d => `<option value="${esc(d.deviceId)}" ${d.deviceId === now ? "selected" : ""}>${esc(d.label)}</option>`).join("");
    $("#vo-dev-f").classList.remove("hidden");
    s.onchange = () => { mem.set("dev", s.value); mic(v, null); };
  }

  // ---------------------------------------------------------------- the takes
  const take = v => v.takes.find(x => x.n === v.cur);
  function drawTakes() {
    const v = V, T = take(v), el = $("#vo-takes");
    if (!v.takes.length) { el.innerHTML = ""; return; }
    const sl = (k, label, min, max, step, val) => `<label class="vo-sl"><span>${E(label)}</span><input type="range" id="vo-${k}" min="${min}" max="${max}" step="${step}" value="${val}" aria-valuetext="${esc(told(k, val))}"><output id="vo-${k}-o" data-no-tr>${esc(told(k, val))}</output></label>`;
    el.innerHTML = `<h3>${E("Your takes")}</h3>
      <div class="chips vo-list" role="group" aria-label="${E("Your takes")}">${v.takes.map(x => `<button class="chip${x.n === v.cur ? " on" : ""}" data-take="${x.n}">${esc(t("Take {0}", x.n))} · ${mmss(x.secs)}</button>`).join("")}</div>
      ${T ? `<div class="vo-one">
        <div class="vo-play"><button class="ghost sm" id="vo-play">${E(v.playing ? "Stop" : "Play together")}</button>
          <input type="range" id="vo-pos" min="0" max="1000" value="0" aria-label="${E("Place in the beat")}"><output id="vo-pos-o" data-no-tr>0:00</output></div>
        ${sl("shift", "Voice timing", -500, 500, 5, T.shift)}
        <p class="sub vo-hint">${E("Voice too late? Move it to the left. Too early? To the right.")}</p>
        ${sl("volume", "Voice volume", -24, 24, 0.5, T.volume)}
        <div class="vo-opts"><label class="vo-ch"><input type="checkbox" id="vo-lowcut" ${T.lowcut ? "checked" : ""}> ${E("Cut the rumble")}</label>
          <label class="vo-ch"><input type="checkbox" id="vo-even" ${T.even ? "checked" : ""}> ${E("Even out loud and quiet")}</label></div>
        <div class="vo-save"><button class="go sm" data-vosave="mix_mp3">${E("Save the song (MP3)")}</button><button class="ghost sm" data-vosave="mix_wav">${E("Save the song (WAV)")}</button><button class="ghost sm" data-vosave="voice">${E("Save only the voice (WAV)")}</button></div>
        <div class="vo-save"><button class="ghost sm" id="vo-folder">${E("Open the folder")}</button><button class="ghost sm" id="vo-rm">${E("Remove this take")}</button></div></div>` : ""}`;
    $$("#vo-takes [data-take]").forEach(b => b.onclick = () => { halt(v); v.cur = +b.dataset.take; drawTakes(); $(`#vo-takes [data-take="${v.cur}"]`).focus(); });
    if (!T) return;
    ["shift", "volume"].forEach(k => {
      const i = $("#vo-" + k);
      i.oninput = () => { T[k] = +i.value; const s = told(k, T[k]); $(`#vo-${k}-o`).textContent = s; i.setAttribute("aria-valuetext", s); if (k === "shift") mem.set("shift", T.shift); tune(v); keep(v, T); };
    });
    ["lowcut", "even"].forEach(k => $("#vo-" + k).onchange = e => { T[k] = e.target.checked; mem.set(k, T[k] ? "1" : "0"); if (v.want) listen(v, now(v)); keep(v, T); });
    $("#vo-play").onclick = () => v.want ? halt(v) : listen(v, v.pos != null ? v.pos : Math.max(0, T.start));
    $("#vo-pos").oninput = e => { const p = e.target.value / 1000 * (v.beat ? v.beat.duration : 0); v.pos = p; $("#vo-pos-o").textContent = mmss(p); if (v.want) listen(v, p); };
    $$("#vo-takes [data-vosave]").forEach(b => b.onclick = () => save(v, T, b));
    $("#vo-folder").onclick = () => api("/api/voice", {f: v.name, folder: true});
    $("#vo-rm").onclick = async () => {
      halt(v);
      const r = await api("/api/voice", {f: v.name, n: T.n, remove: true});
      if (!open(v)) return;
      if (!r.ok) return say(t(r.why || "Couldn't start"), true);
      v.takes = v.takes.filter(x => x !== T); v.cur = v.takes.length ? v.takes[v.takes.length - 1].n : 0;
      drawTakes(); say(t("Take {0} is out of the list. The recording is still in the folder, under Removed.", T.n)); $("#vo-rec").focus();
    };
  }
  const told = (k, x) => k === "shift" ? (x > 0 ? "+" : "") + x + " ms" : (x > 0 ? "+" : "") + (+x).toFixed(1) + " dB";
  let saving = null;
  function keep(v, T) { clearTimeout(saving); saving = setTimeout(() => api("/api/voice", {f: v.name, ...T}), 500); }
  async function save(v, T, btn) {
    clearTimeout(saving);
    $$("#vo-takes [data-vosave]").forEach(b => b.disabled = true);
    say(t("Saving…"));
    const r = await api("/api/voice", {f: v.name, ...T, save: [btn.dataset.vosave]});
    if (!open(v)) return;
    $$("#vo-takes [data-vosave]").forEach(b => b.disabled = false);
    say(r.ok ? t("Saved: {0}", r.files.join(", ")) : t(r.why || "Couldn't save"), !r.ok);
  }

  // ---------------------------------------------------------------- listening: the beat and the voice as Save will mix them
  async function sound(v) {
    if (!v.ctx) v.ctx = new AudioContext({latencyHint: "interactive"});
    if (v.ctx.state === "suspended") await v.ctx.resume();
    if (!v.beat) {
      const r = await fetch("/api/audio?f=" + encodeURIComponent(v.name));
      if (!r.ok) throw Error("beat");
      v.beat = await v.ctx.decodeAudioData(await r.arrayBuffer());
    }
  }
  async function voiceBuf(v, T) {
    if (!v.buf[T.n]) {
      const r = await fetch(`/api/voice/take?f=${encodeURIComponent(v.name)}&n=${T.n}`);
      if (!r.ok) throw Error("take");
      v.buf = {[T.n]: await v.ctx.decodeAudioData(await r.arrayBuffer())};    // (one at a time: they are big)
    }
    return v.buf[T.n];
  }
  const now = v => v.playing ? clamp(v.playing.at + v.ctx.currentTime - v.playing.t0, 0, v.beat.duration) : v.pos || 0;
  function halt(v) {
    const p = v.playing; v.playing = null; v.want = null;
    if (p) { v.pos = clamp(p.at + v.ctx.currentTime - p.t0, 0, v.beat.duration); p.nodes.forEach(n => { n.onended = null; try { n.stop(); } catch (e) {} n.disconnect(); }); p.out.disconnect(); }
    if ($("#vo-play")) $("#vo-play").textContent = t("Play together");
  }
  async function listen(v, at) {
    const T = take(v);
    halt(v);
    v.pos = at;
    const me = v.want = {};
    let buf;
    try { await sound(v); buf = await voiceBuf(v, T); } catch (e) { if (v.want === me) v.want = null; say(t("That sound couldn't be played. Try again."), true); return; }
    if (v.want !== me || !open(v) || v.state) return;
    if (at >= v.beat.duration - .2) at = 0;
    const c = v.ctx, out = c.createDynamicsCompressor(), t0 = c.currentTime + .08, B = c.createBufferSource(), bg = c.createGain(), vg = c.createGain();
    out.threshold.value = -1; out.knee.value = 0; out.ratio.value = 20; out.attack.value = .001; out.release.value = .1; out.connect(c.destination);
    B.buffer = v.beat; bg.gain.value = .708; B.connect(bg).connect(out); B.start(t0, at);
    B.onended = () => { if (v.playing) { halt(v); v.pos = null; } };
    let head = vg;
    if (T.even) { const k = c.createDynamicsCompressor(); k.threshold.value = -24; k.knee.value = 12; k.ratio.value = 3; k.attack.value = .01; k.release.value = .2; k.connect(head); head = k; }
    if (T.lowcut) { const h = c.createBiquadFilter(); h.type = "highpass"; h.frequency.value = 90; h.Q.value = -3; h.connect(head); head = h; }
    vg.connect(out);
    v.playing = {at, t0, out, nodes: [B], vg, head, buf, T};
    tune(v);
    $("#vo-play").textContent = t("Stop");
  }
  function tune(v) {                                                         // the sliders while it plays
    const p = v.playing; if (!p) return;
    const c = v.ctx, t1 = Math.max(p.t0, c.currentTime + .02), off = p.at + (t1 - p.t0) - (p.T.start + p.T.shift / 1000);   // where in the recording we are
    p.vg.gain.value = .708 * Math.pow(10, p.T.volume / 20);
    if (p.shift === p.T.shift) return;
    p.shift = p.T.shift;
    p.nodes.splice(1).forEach(n => { try { n.stop(); } catch (e) {} n.disconnect(); });
    if (off >= p.buf.duration) return;
    const s = c.createBufferSource(); s.buffer = p.buf; s.connect(p.head);
    s.start(off >= 0 ? t1 : t1 - off, Math.max(0, off));
    p.nodes.push(s);
  }

  // ---------------------------------------------------------------- recording
  const WHY = {NotAllowedError: "Beat Lab isn't allowed to use the microphone. Turn it on in Windows: Settings › Privacy › Microphone, also for desktop apps. Then try again.",
    NotFoundError: "No microphone found. Plug one in, then try again.", OverconstrainedError: "No microphone found. Plug one in, then try again.",
    NotReadableError: "The microphone is busy. Close other programs that use it, then try again."};
  async function getMic(v) {
    if (v.stream && v.stream.getAudioTracks()[0].readyState === "live") return;
    if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) throw {name: "NotFoundError"};
    const want = {channelCount: 1, echoCancellation: false, noiseSuppression: false, autoGainControl: false}, dev = mem.get("dev");
    let s;
    try { s = await navigator.mediaDevices.getUserMedia({audio: dev ? {...want, deviceId: {exact: dev}} : want}); }
    catch (e) { if (!dev || e.name === "NotAllowedError") throw e; mem.set("dev", ""); s = await navigator.mediaDevices.getUserMedia({audio: want}); }   // that one is gone: any other
    if (!open(v)) { s.getTracks().forEach(x => x.stop()); throw {name: "closed"}; }
    mic(v, s);
  }
  async function record(v) {
    halt(v);
    v.state = "wait"; busy(true);
    say(t("Getting the microphone…"));
    try { await getMic(v); await sound(v); if (!v.tap) { v.tap = true; await v.ctx.audioWorklet.addModule(URL.createObjectURL(new Blob([TAP], {type: "text/javascript"}))); } }
    catch (e) { v.state = ""; if (open(v)) { busy(false); say(t(WHY[e && e.name] || "The microphone couldn't be started. Try again."), true); } return; }
    if (!open(v) || v.state !== "wait") return;
    devices(v);
    const c = v.ctx, from = Math.min(+$("#vo-from").value || 0, v.beat.duration - 1), one = 60 / clamp(v.bpm || 100, 50, 200), count = $("#vo-count").checked ? 4 : 0;
    const t0 = c.currentTime + .25 + count * one, lead = count ? one : 0;     // one beat before the start is kept too: words often begin early
    const src = c.createMediaStreamSource(v.stream), tap = new AudioWorkletNode(c, "tap", {numberOfOutputs: 1, channelCount: 1, channelCountMode: "explicit"}), mute = c.createGain(), nodes = [];
    mute.gain.value = 0; src.connect(tap).connect(mute).connect(c.destination);
    const R = v.rec = {t0, from, lead, blocks: [], src, tap, mute, nodes, first: Math.round((t0 - lead) * c.sampleRate), got: 0, peak: 0, timers: []};
    tap.port.onmessage = m => {
      const [f, x] = m.data; let p = 0;
      for (let i = 0; i < x.length; i++) p = Math.max(p, Math.abs(x[i]));
      v.level = Math.max(p, v.level || 0);
      const skip = Math.max(0, R.first - f);
      if (skip >= x.length || R.done) return;
      if (!R.blocks.length) R.at = f + skip;                                  // the exact place of the first sample
      R.blocks.push(skip ? x.slice(skip) : x); R.got += x.length - skip; R.peak = Math.max(R.peak, p);
      if (R.got > c.sampleRate * 655) stop(v);
    };
    for (let i = 0; i < count; i++) {
      const o = c.createOscillator(), g = c.createGain(), at = t0 - (count - i) * one;
      o.frequency.value = i ? 880 : 1320; g.gain.setValueAtTime(.25, at); g.gain.exponentialRampToValueAtTime(.001, at + .07);
      o.connect(g).connect(c.destination); o.start(at); o.stop(at + .08); nodes.push(o);
      R.timers.push(setTimeout(() => { if (v.rec === R) say(String(count - i)); }, (at - c.currentTime) * 1000));
    }
    const B = c.createBufferSource(); B.buffer = v.beat; B.connect(c.destination); B.start(t0, from); nodes.push(B);
    B.onended = () => R.timers.push(setTimeout(() => { if (v.rec === R) stop(v); }, 500));
    R.timers.push(setTimeout(() => { if (v.rec === R) say(t("Recording. Press Stop when you're done.")); }, (t0 - c.currentTime) * 1000));
    v.stream.getAudioTracks()[0].onended = () => { if (v.rec === R) { R.lost = true; stop(v); } };
    v.state = "rec";
    $("#modal").classList.add("locked");
  }
  function busy(on) {
    const b = $("#vo-rec"); b.textContent = t(on ? "Stop" : "Record"); b.classList.toggle("rec", on);
    $$("#vo select,#vo-takes button,#vo-takes input,#vo-count").forEach(x => x.disabled = on);
    if (!on) $("#modal").classList.remove("locked");
  }
  async function stop(v) {
    const R = v.rec, c = v.ctx; v.rec = null;
    if (!R) { v.state = ""; busy(false); say(""); return; }                    // still waiting for the microphone
    v.state = "save";
    await new Promise(r => setTimeout(r, 120));                               // the last blocks are on their way
    R.done = true; R.timers.forEach(clearTimeout);
    R.nodes.forEach(n => { n.onended = null; try { n.stop(); } catch (e) {} n.disconnect(); });
    [R.src, R.tap, R.mute].forEach(n => n.disconnect());
    const lat = Math.round(((c.outputLatency || c.baseLatency || 0) + (v.stream.getAudioTracks()[0].getSettings().latency || .01)) * 1000);
    if (!R.blocks.length || c.currentTime < R.t0) { v.state = ""; busy(false); say(""); return; }   // stopped in the count-in
    say(t("Saving…"));
    const x = new Float32Array(R.got); let o = 0; R.blocks.forEach(b => { x.set(b, o); o += b.length; }); R.blocks = [];
    const own = mem.get("shift"), q = new URLSearchParams({f: v.name, start: (R.from - R.t0 + R.at / c.sampleRate).toFixed(5),
      shift: own !== null && own !== "" ? own : -5 * Math.round(clamp(lat, 0, 300) / 5), volume: level(x, v.beat, c.sampleRate)});
    let r;
    try { r = await (await fetch("/api/voice/take?" + q, {method: "POST", body: wav(x, c.sampleRate)})).json(); } catch (e) { r = {ok: false}; }
    if (!open(v)) return;
    v.state = ""; busy(false);
    if (!r.ok) return say(t(r.why || "Couldn't save"), true);
    const T = r.take; T.lowcut = mem.get("lowcut") === "1"; T.even = mem.get("even") === "1";
    if (T.lowcut || T.even) keep(v, T);
    v.takes.push(T); v.cur = T.n; v.pos = null; drawTakes();
    say(t(R.lost ? "The microphone was unplugged. What you recorded is saved." : R.peak >= .99 ? "Saved. It was too loud in places: turn the microphone down a little or step back."
      : R.peak < .02 ? "Saved, but it's very quiet. Turn the microphone up or go closer." : "Saved. Play it together with the beat."), R.lost || R.peak >= .99 || R.peak < .02);
    $("#vo-play").focus();
  }
  // a first volume that sits well with the beat: the loud parts of both, compared
  function loud(x, sr) {
    const n = Math.round(sr * .05), a = [];
    for (let i = 0; i + n <= x.length; i += n) { let s = 0; for (let j = i; j < i + n; j += 4) s += x[j] * x[j]; a.push(Math.sqrt(s * 4 / n)); }
    a.sort((p, q) => p - q);
    return a[Math.floor(a.length * .9)] || 0;
  }
  function level(x, beat, sr) {
    const a = loud(x, sr), b = loud(beat.getChannelData(0), beat.sampleRate);
    return a > 1e-5 && b > 1e-5 ? clamp(Math.round(40 * Math.log10(b / a)) / 2 - 1, -24, 24) : 0;
  }
  function wav(x, sr) {                                                      // 24 bit, one channel
    const n = x.length, d = new DataView(new ArrayBuffer(44 + n * 3)), u = new Uint8Array(d.buffer), w = (o, s) => [...s].forEach((c, i) => d.setUint8(o + i, c.charCodeAt(0)));
    w(0, "RIFF"); d.setUint32(4, 36 + n * 3, true); w(8, "WAVEfmt "); d.setUint32(16, 16, true); d.setUint16(20, 1, true); d.setUint16(22, 1, true);
    d.setUint32(24, sr, true); d.setUint32(28, sr * 3, true); d.setUint16(32, 3, true); d.setUint16(34, 24, true); w(36, "data"); d.setUint32(40, n * 3, true);
    for (let i = 0, o = 44; i < n; i++, o += 3) { const s = Math.round(clamp(x[i], -1, 1) * 8388607); u[o] = s; u[o + 1] = s >> 8; u[o + 2] = s >> 16; }
    return d.buffer;
  }
  function meter(v) {
    const l = $("#vo-lvl"); if (!l) return;
    const db = v.level > 0 ? 20 * Math.log10(v.level) : -60; v.level = (v.level || 0) * .6;
    l.style.width = (v.state === "rec" ? clamp((db + 60) / 60, 0, 1) * 100 : 0) + "%"; l.classList.toggle("hot", db > -1);
    if (v.playing) { const p = now(v), i = $("#vo-pos"); if (i && document.activeElement !== i) i.value = p / v.beat.duration * 1000; if ($("#vo-pos-o")) $("#vo-pos-o").textContent = mmss(p); }
  }
})();
