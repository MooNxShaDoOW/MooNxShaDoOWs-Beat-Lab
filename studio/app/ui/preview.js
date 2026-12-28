// Hover to listen (19 Dec - Gk7o's idea: "I don't know the instruments - let me hear one when I hover it").
// Hover any instrument chip (the builder's picker, the Mixer) and a small play button floats over its corner - an overlay,
// so nothing in the layout moves. Clicking the chip still picks it; the play button only plays ~1.5 s of the sound.
// One preview volume for the whole app, 55% by default (a first listen never blasts), remembered on this PC.
// the picker's feel filter (genre_instruments.FEEL words) - Create and the Mixer
window.IP_FAMS = ["Keys", "Bells & mallets", "Strings", "Guitars & plucks", "Brass & winds", "Synths", "Choir", "World", "Yours"];
window.IP_FEELS = [["dark", "Dark"], ["bright", "Bright"], ["warm", "Warm"], ["soft", "Soft"], ["hard", "Hard"], ["airy", "Airy"]];
(function () {
  const KEY = "pvVol";
  const SEL = "[data-bi],[data-pv-name]";
  const PLAY = '<svg viewBox="0 0 24 24"><path d="M8 5.5v13l11-6.5z" fill="currentColor" stroke="none"/></svg>';
  const STOP = '<svg viewBox="0 0 24 24"><rect x="7" y="7" width="10" height="10" rx="1.5" fill="currentColor" stroke="none"/></svg>';
  const vol = () => { try { const v = parseFloat(localStorage.getItem(KEY)); return isFinite(v) ? Math.min(1, Math.max(0, v)) : 0.55; } catch (_) { return 0.55; } };
  let btn = null, cur = null, showT = null, hideT = null, audio = null, playing = "";

  // 19 Dec: inside a picker that knows its genre (data-pv-genre), an instrument plays a short phrase in that genre's
  // tempo and scale instead of a plain chord - you hear how it would sit in your beat
  const genreOf = el => { const g = el.closest && el.closest("[data-pv-genre]"); return g ? g.dataset.pvGenre || "" : ""; };
  const info = el => el.dataset.bi ? { kind: "inst", name: el.dataset.bi, genre: genreOf(el) }
    : (el.dataset.pvName ? { kind: el.dataset.pvKind || "inst", name: el.dataset.pvName, genre: genreOf(el) } : null);
  const keyOf = i => i ? i.kind + ":" + i.name + ":" + (i.genre || "") : "";

  function make() {
    btn = document.createElement("button");
    btn.type = "button";
    btn.tabIndex = -1;
    btn.className = "pv-btn";
    btn.innerHTML = PLAY;
    btn.addEventListener("mouseenter", () => clearTimeout(hideT));
    btn.addEventListener("mouseleave", hideSoon);
    btn.addEventListener("mousedown", e => e.preventDefault());       // keeps focus (and the search box) where it was
    btn.addEventListener("click", e => { e.preventDefault(); e.stopPropagation(); toggle(); });
    document.body.appendChild(btn);
  }
  function place(el) {
    const r = el.getBoundingClientRect();
    if (!r.width) return hide();
    const rtl = getComputedStyle(el).direction === "rtl";
    btn.style.left = Math.round((rtl ? r.left - 9 : r.right - 13)) + "px";
    btn.style.top = Math.round(r.top - 10) + "px";
    btn.title = (window.t ? t("Listen") : "Listen") + " - " + (info(el) || {}).name;
    btn.classList.add("show");
    icon();
  }
  function icon() {
    if (!btn) return;
    const on = audio && playing && playing === keyOf(cur && info(cur));
    btn.innerHTML = on ? STOP : PLAY;
    btn.classList.toggle("on", !!on);
  }
  function hideSoon() { clearTimeout(hideT); hideT = setTimeout(hide, 280); }
  function hide() { if (btn) btn.classList.remove("show"); cur = null; }
  function stop() { if (audio) { audio.pause(); audio = null; } playing = ""; if (btn) btn.classList.remove("busy"); icon(); }
  function play(kind, name, genre, url, onDone) {
    const g = kind === "inst" || kind === "extra" ? (genre || "") : "";   // (an extra plays in the genre too)
    const k = url || (kind + ":" + name + ":" + g);
    if (audio && playing === k) { stop(); return; }
    stop();
    audio = new Audio(url || (`/api/preview?kind=${encodeURIComponent(kind)}&name=${encodeURIComponent(name)}` + (g ? `&genre=${encodeURIComponent(g)}` : "")));
    if (onDone) { audio.addEventListener("ended", onDone); audio.addEventListener("error", onDone); }
    audio.volume = vol();
    playing = k;
    if (btn) btn.classList.add("busy");                                // the first play builds the sound (a moment)
    audio.onplaying = () => { if (btn) btn.classList.remove("busy"); icon(); };
    audio.onended = () => { playing = ""; audio = null; icon(); };
    audio.onerror = () => {
      playing = ""; audio = null;
      if (btn) { btn.classList.remove("busy"); btn.classList.add("err"); setTimeout(() => btn && btn.classList.remove("err"), 900); }
      icon();
    };
    audio.play().catch(() => {});
    icon();
  }
  function toggle() { const i = cur && info(cur); if (i) play(i.kind, i.name, i.genre); }

  document.addEventListener("mouseover", e => {
    const el = e.target.closest && e.target.closest(SEL);
    if (!el) return;
    clearTimeout(hideT);
    if (el === cur) return;
    clearTimeout(showT);
    showT = setTimeout(() => { if (!btn) make(); cur = el; place(el); }, 220);
  });
  document.addEventListener("mouseout", e => {
    const el = e.target.closest && e.target.closest(SEL);
    if (!el) return;
    const to = e.relatedTarget;
    if (to && (el.contains(to) || (btn && (to === btn || btn.contains(to))))) return;
    clearTimeout(showT);
    hideSoon();
  });
  // by keyboard: the button shows on the focused instrument, P plays it
  document.addEventListener("focusin", e => {
    const el = e.target.closest && e.target.closest(SEL);
    if (!el || !(window.A11Y && A11Y.ring())) { if (btn && cur && !cur.matches(":hover")) hide(); return; }
    clearTimeout(hideT); if (!btn) make(); cur = el; place(el);
  });
  document.addEventListener("keydown", e => {
    const el = document.activeElement && document.activeElement.closest(SEL);
    if (!el || e.key.toLowerCase() !== "p" || e.ctrlKey || e.metaKey || e.altKey) return;
    e.preventDefault(); if (!btn) make(); cur = el; place(el); toggle();
  });
  window.addEventListener("scroll", () => { clearTimeout(showT); hide(); }, true);
  window.addEventListener("resize", hide);

  // the preview volume: one slider anywhere (pvVolHTML), every copy stays in step
  window.pvVolHTML = () => {
    const v = Math.round(vol() * 100);
    return `<span class="pv-vol" title="${window.t ? t("Preview volume") : "Preview volume"}"><svg viewBox="0 0 24 24"><path d="M4 9.5h3.5L12 5.5v13l-4.5-4H4z"/><path d="M15.5 9a4 4 0 0 1 0 6M18 6.5a7.5 7.5 0 0 1 0 11"/></svg>`
      + `<input type="range" min="0" max="100" step="5" value="${v}" data-pvvol aria-label="${window.t ? t("Preview volume") : "Preview volume"}"><b>${v}%</b></span>`;
  };
  document.addEventListener("input", e => {
    if (!e.target.matches || !e.target.matches("[data-pvvol]")) return;
    const v = +e.target.value / 100;
    try { localStorage.setItem(KEY, String(v)); } catch (_) {}
    if (audio) audio.volume = v;
    document.querySelectorAll("[data-pvvol]").forEach(x => {
      if (x !== e.target) x.value = e.target.value;
      const b = x.parentElement && x.parentElement.querySelector("b");
      if (b) b.textContent = Math.round(v * 100) + "%";
    });
  });
  window.pvPlay = play;     // the Mixer's own play buttons
  window.pvPlayUrl = (url, onDone) => play("url", "", "", url, onDone);   // the Sound editor's live preview
  window.pvStop = stop;
})();
