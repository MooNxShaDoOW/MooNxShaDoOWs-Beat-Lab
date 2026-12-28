// MooNxShaDoOW's Beat Lab - the Update button. It asks first; the work is done by updater.py. Nothing here starts by itself.
"use strict";
(() => {
  const box = (title, html) => { $("#modal-body").innerHTML = `<h2>${esc(title)}</h2>${html}`; $("#modal").classList.remove("hidden"); };
  const lock = on => $("#modal").classList.toggle("locked", on);
  const shut = () => { lock(false); $("#modal").classList.add("hidden"); };
  const failed = why => { lock(false); box(t("The update didn't work"), `<p class="sub" role="alert">${esc(t(why || "Couldn't start"))}</p><div class="px-foot"><span></span><button class="go sm" id="upd-ok">${esc(t("Close"))}</button></div>`);
    $("#upd-ok").onclick = () => { api("/api/update", {seen: true}); shut(); }; };
  let watching = null, version = "", page = "";

  async function ask() {
    box(t("Update available"), `<p class="sub" role="status">${esc(t("Looking at GitHub…"))}</p>`);
    const r = await api("/api/update", {look: true});
    if ($("#modal").classList.contains("hidden")) return;
    if (!r.ok) return failed(r.why);
    if (!r.checked) return failed("GitHub has no fingerprint for this file, so it can't be checked. Nothing was installed.");
    version = r.version;
    box(t("Version {0} is out", version), `<p class="sub">${esc(t("Size: {0} MB", Math.max(1, Math.round(r.size / 1048576))))}</p>
      ${r.notes ? `<h3>${esc(t("What's new"))}</h3><pre class="mono upd-notes" data-no-tr>${esc(r.notes)}</pre>` : ""}
      <p>${esc(t("Beat Lab closes for a moment and opens again by itself. Your beats, sounds and settings stay as they are, and the old version is kept."))}</p>
      <div class="px-foot"><button class="ghost sm" id="upd-no">${esc(t("Cancel"))}</button><button class="go sm" id="upd-yes">${esc(t("Update now"))}</button></div>`);
    $("#upd-no").onclick = shut;
    $("#upd-yes").onclick = () => start(false);
    $("#upd-yes").focus();
  }
  async function start(go) {
    const r = await api("/api/update", {install: version, go});
    if (!r.ok) return failed(r.why);
    lock(true);
    box(t("Version {0} is out", version), `<p class="sub" id="upd-step" role="status"></p><div class="progress"><div id="upd-bar"></div></div>
      <div class="px-foot"><span></span><button class="ghost sm" id="upd-stop">${esc(t("Cancel"))}</button></div>`);
    $("#upd-stop").onclick = async () => { clearTimeout(watching); await api("/api/update", {cancel: true}); shut(); };
    watch();
  }
  let quiet = 0;
  async function watch() {
    clearTimeout(watching);
    const u = await api("/api/update"), i = u && u.install, line = $("#upd-step");
    if (!i) {                                                                 // it is closed: the new one answers in a moment
      if (++quiet > 600) return failed("Couldn't start");
    } else if (i.result && !i.result.ok) { return failed(i.result.why); }    // (a new version loads the page again by itself: newVersion)
    else if (i.step === "failed") return failed(i.why);
    else if (i.step === "ask") {
      box(t("Version {0} is out", version), `<p>${esc(t("This version also needs Setup once. After the restart, open Setup and press Repair. Until then beats may not work."))}</p>
        <div class="px-foot"><button class="ghost sm" id="upd-stop">${esc(t("Cancel"))}</button><button class="go sm" id="upd-go">${esc(t("Go on"))}</button></div>`);
      $("#upd-stop").onclick = async () => { await api("/api/update", {cancel: true}); shut(); };
      $("#upd-go").onclick = () => start(true);
      return;
    }
    if (line) {
      const step = i ? i.step : "restart", s = step === "getting" ? t("Downloading… {0}%", i.pct) : step === "checking" ? t("Checking the download…") : t("Restarting. This window comes back by itself.");
      if (line.textContent !== s) line.textContent = s;
      $("#upd-bar").style.width = (step === "getting" ? i.pct * .9 : 95) + "%";
      if (step !== "getting") $("#upd-stop").classList.add("hidden");
    }
    watching = setTimeout(watch, 500);
  }
  // another version answers than the one this page belongs to: the page of the new one
  window.newVersion = v => { if (!v) return false; if (!page) page = v; if (v === page) return false; location.reload(); return true; };
  let told = false;
  window.updateNews = u => {
    const r = u.install && u.install.result;
    if (u.install && u.install.pending) return void setTimeout(drawUpdate, 2000);   // the new version is still being watched
    if (!r || told || watching) return;
    if (!$("#modal").classList.contains("hidden")) return void setTimeout(() => updateNews(u), 2000);
    told = true;
    if (!r.ok) return failed(r.why);
    box(t("Updated to version {0}", r.to), `${r.repair ? `<p>${esc(t("One more step: close Beat Lab, open Setup and press Repair."))}</p>` : `<p class="sub">${esc(t("Everything of yours is still here."))}</p>`}
      <div class="px-foot"><span></span><button class="go sm" id="upd-ok">${esc(t("Close"))}</button></div>`);
    $("#upd-ok").onclick = shut;
    api("/api/update", {seen: true});
  };
  $("#upd-now").onclick = ask;
})();
