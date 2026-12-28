// MooNxShaDoOW's Beat Lab - keyboard and screen readers (26 Dec). One place for all pages: what is selected is marked, what only
// has an icon gets a name, the focus stays where it was when a part of the page is drawn again, windows take and give it back.
"use strict";
// Space plays the beat only when nothing is focused; a focused button is pressed. ring: it was reached with the keyboard.
// (A button that was only clicked with the mouse has no ring: there Space keeps playing and pausing, as it always did.)
function spacePlays(el, ring) {
  if (!el) return true;
  const tag = el.tagName;
  if (tag === "TEXTAREA" || tag === "SELECT") return false;
  if (tag === "INPUT" && el.type === "range") return true;
  if (tag === "INPUT" && el.type !== "checkbox" && el.type !== "file") return false;
  const pressable = tag === "BUTTON" || tag === "A" || tag === "INPUT" || ["button", "option"].includes(el.getAttribute("role"));
  return !(pressable && ring);
}

(() => {
  const one = s => document.querySelector(s);
  const FOC = 'button:not([disabled]),a[href],input:not([disabled]):not([hidden]),select:not([disabled]),textarea:not([disabled]),[tabindex]:not([tabindex="-1"])';
  const DIALOGS = ".mx-modal,#palette:not(.hidden),#modal:not(.hidden)";   // the one on top first
  const seen = e => !!(e && e.isConnected && e.getClientRects().length);
  const at = () => document.activeElement && document.activeElement !== document.body ? document.activeElement : null;

  // ---------------------------------------------------------------- names and marks
  const TOGGLE = ".chip,.b-act,.seg button,.vt button,.sw,.lang,.mx-bt,#tb-pin,#tb-full";
  const DOES = "[data-q],[data-mq],[data-mxi],[data-mxpick]";              // these do something, they aren't on or off
  const OPENS = "[data-mxpk],[data-mspick],[data-bmore]", HERE = ".g-toc .chip,.set-nav button";
  const words = l => [...l.childNodes].filter(n => n.nodeType === 3).map(n => n.nodeValue).join(" ").trim();
  const rowName = e => {
    const r = e.closest(".mx-vol,.mx-prow,.ms-sl,.mx-row,.b-amt,.b-f.two>div,.b-f,.sr,.ms-row"); if (!r) return "";
    const l = r.querySelector(".mx-vl,label:not(.tg),.sr-t b,.b-amt>span,.ms-h b");
    return l ? words(l) || l.textContent.trim() : "";
  };
  const set = (e, k, v) => { if (e.getAttribute(k) !== v) e.setAttribute(k, v); };
  function mark(e) {
    const on = e.classList.contains("on");
    if (e.matches(".nav")) { on ? set(e, "aria-current", "page") : e.removeAttribute("aria-current"); }
    else if (e.matches(HERE)) { on ? set(e, "aria-current", "true") : e.removeAttribute("aria-current"); }
    else if (e.matches(OPENS)) set(e, "aria-expanded", String(on));
    else if (e.matches(TOGGLE) && !e.matches(DOES)) set(e, "aria-pressed", String(on));
    if (e.matches(".tg input[type=checkbox]")) set(e, "role", "switch");
    if (e.matches("#modal-body h2")) e.id = "modal-h";
    if (e.matches("#modal-body pre,#health-out")) e.tabIndex = 0;            // long text: the arrow keys scroll it
    const mine = "al" in e.dataset;                                          // a name given here is kept up to date
    if (e.hasAttribute("aria-label") && !mine) return;
    let name = "";
    if (e.matches("button") && e.title && !/[\p{L}\p{N}]/u.test(e.textContent)) {
      const r = e.matches(".mx-mute,.mx-play") ? rowName(e) : "";
      name = e.title + (r ? " - " + r : "");
    } else if (e.matches("input:not([type=hidden]),select,textarea") && !e.closest("label")) name = rowName(e) || e.placeholder || "";
    else if (e.matches(".b-f,.b-f.two>div,.mx-row,.b-amt") && !e.matches(".two,.toggles")) {
      const l = e.querySelector(":scope>label:not(.tg),:scope>.b-lab>label,:scope>span");
      if (l) { name = words(l); if (name) set(e, "role", "group"); }
    }
    if (name) { e.dataset.al = "1"; set(e, "aria-label", name); }
  }
  const MARKED = "button,input,select,textarea,.b-f,.b-f.two>div,.mx-row,.b-amt,#modal-body h2,pre";
  const markAll = r => { if (r.matches && r.matches(MARKED)) mark(r); if (r.querySelectorAll) r.querySelectorAll(MARKED).forEach(mark); };

  // ---------------------------------------------------------------- the focus stays
  let hand = "mouse", ring = false, last = null, open = null, early = false;   // early: a window opened before its content was there, only its x could take the focus
  const was = new Map();   // where the focus was last, in the page (null) and in each window
  const BOX = "#modal-body,#builder,#mx,#lib-list,#unrated,#recent,#results,.view";
  function keyOf(e) {   // how to find it again after it was drawn anew
    const own = [...e.attributes].filter(a => /^data-/.test(a.name) && !/^data-(en(title|placeholder|arialabel)$|al$|no-tr|pv-)/.test(a.name));
    const tag = e.tagName.toLowerCase(), cls = [...e.classList].filter(c => !/^(on|ok|open)$/.test(c)).map(c => "." + CSS.escape(c)).join("");
    const sel = e.id ? "#" + CSS.escape(e.id) : tag + (own.length ? own.map(a => `[${a.name}="${CSS.escape(a.value)}"]`).join("") : cls);
    const kind = own.length ? tag + own.map(a => `[${a.name}]`).join("") : sel, box = e.closest(BOX);
    const nth = s => [...document.querySelectorAll(s)].filter(seen).indexOf(e);
    return {el: e, sel, kind, n: nth(sel), k: nth(kind), box: box ? (box.id ? "#" + box.id : "") : ""};
  }
  const usable = e => seen(e) && !e.disabled;
  function find(k) {
    const all = s => [...document.querySelectorAll(s)].filter(seen);
    const same = all(k.sel), a = same[Math.min(Math.max(k.n, 0), same.length - 1)];
    if (a && usable(a)) return a;
    const box = k.box && one(k.box);
    const like = all(k.kind).filter(e => usable(e) && (!box || box.contains(e))), b = like[Math.min(Math.max(k.k, 0), like.length - 1)];   // it is gone: its neighbour
    if (b) return b;
    if (!seen(box)) return null;
    const rest = [...box.querySelectorAll(FOC)].filter(usable);
    return rest.find(e => e.classList.contains("on")) || rest[0] || null;
  }
  const go = e => { if (e) e.focus({preventScroll: true}); return !!e; };
  document.addEventListener("pointerdown", e => { hand = "mouse"; if (!e.target.closest(FOC)) last = null; }, true);
  document.addEventListener("keydown", () => { hand = "keys"; early = false; }, true);
  document.addEventListener("focusin", e => {
    ring = hand === "keys"; last = keyOf(e.target);
    was.set(e.target.closest(".mx-modal,#palette,#modal"), last);
  });

  // ---------------------------------------------------------------- windows
  const inside = d => [...d.querySelectorAll(FOC)].filter(seen);
  function windows() {
    const top = one(DIALOGS);
    if (early && top && top === open && at() && at().matches(".x")) {
      const f = inside(top).find(e => !e.matches(".x"));
      if (f) { early = false; go(f); }
    }
    if (top === open) return;
    if (open && !(top && top.contains(open)) && !seen(open)) was.delete(open);
    open = top;
    if (top) {
      const back = !top.contains(at()) && was.get(top) && find(was.get(top));   // back in it after the one above closed
      if (!top.contains(at())) go(back && top.contains(back) ? back : inside(top).find(e => !e.matches(".x")) || inside(top)[0]);
      early = !!at() && at().matches(".x");
      return;
    }
    if (at() && seen(at()) && !at().closest(".modal,.palette")) return;      // whoever closed it has moved on already
    const back = was.get(null) && find(was.get(null));
    go(seen(back) ? back : one(".nav.on"));
  }
  document.addEventListener("keydown", e => {
    const d = one(DIALOGS);
    if (e.key === "Tab" && d) {
      const f = inside(d), i = f.indexOf(at());
      if (!f.length) return e.preventDefault();
      if (i < 0 || (e.shiftKey ? i === 0 : i === f.length - 1)) { e.preventDefault(); f[e.shiftKey ? f.length - 1 : 0].focus(); }
    }
    if (e.key === "Escape" && d && d.matches(".mx-modal")) { e.stopPropagation(); d.querySelector("[data-mmno]").click(); }
    if ((e.key === "Enter" || e.key === " ") && !e.repeat && e.target.matches && e.target.matches('[role="button"]:not(button)')) { e.preventDefault(); e.stopPropagation(); e.target.click(); }
  }, true);

  new MutationObserver(ms => {
    for (const m of ms) {
      if (m.type === "attributes") { if (m.target.matches(MARKED)) mark(m.target); }
      else for (const n of m.addedNodes) if (n.nodeType === 1) markAll(n);
    }
    windows();
    if (last && !last.el.isConnected && !at()) { const k = last; last = null; go(find(k)); }
  }).observe(document.body, {childList: true, subtree: true, attributes: true, attributeFilter: ["class", "title"]});
  markAll(document.body);

  window.A11Y = {space: () => spacePlays(at(), ring), ring: () => ring && !!at(), busy: () => !!one(DIALOGS)};
})();
