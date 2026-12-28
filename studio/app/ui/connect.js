// MooNxShaDoOW's Beat Lab - Settings > Connect to an AI app: one row per app on this PC, one button. connect_agents.py does the work.
"use strict";
(() => {
  const SAYS = {on: "Connected", off: "Not connected", old: "Connected to an older Beat Lab folder", unreadable: "Its settings can't be read, so Beat Lab leaves them alone."};
  const said = {};                                                            // app -> what to do next, until the page is loaded again

  window.drawConnect = async () => {
    const r = await api("/api/connect"), box = $("#ai-apps"), all = r.apps || [], gone = all.filter(a => !a.state).map(a => a.app);
    box.innerHTML = all.filter(a => a.state).map(({app, state}) => {
      const word = state === "on" ? "Disconnect" : "Connect";
      return `<div class="sr"><div class="sr-t"><b><span data-no-tr>${esc(app)}</span></b><small>${esc(t(SAYS[state]))}${said[app] ? "<br>" + esc(t(said[app], app)) : ""}</small></div>
        <div class="sr-c">${state === "unreadable" ? "" : `<button class="ghost sm" data-ai="${esc(app)}" data-do="${word}" aria-label="${esc(t(word) + ": " + app)}">${esc(t(word))}</button>`}</div></div>`;
    }).join("") + (gone.length ? `<p class="sub">${esc(t("Not found on this PC: {0}", gone.join(", ")))}</p>` : "") + (r.apps ? "" : `<p class="sub">${esc(t("Couldn't start"))}</p>`);
    box.querySelectorAll("[data-ai]").forEach(b => b.onclick = () => b.dataset.do === "Connect" ? ask(b.dataset.ai) : change(b.dataset.ai, false));
  };
  function ask(app) {
    $("#modal-body").innerHTML = `<h2>${esc(t("Connect") + ": " + app)}</h2>
      <p>${esc(t("Beat Lab adds one entry, called beat-lab, to the settings of {0}. Everything else there stays as it is, and a copy is kept.", app))}</p>
      <p class="sub">${esc(t("What the app reads here, such as file names and reports, is handled like anything else in its chat."))}</p>
      <div class="px-foot"><button class="ghost sm" id="ai-no">${esc(t("Cancel"))}</button><button class="go sm" id="ai-yes">${esc(t("Connect"))}</button></div>`;
    $("#modal").classList.remove("hidden");
    const shut = () => $("#modal").classList.add("hidden");
    $("#ai-no").onclick = shut;
    $("#ai-yes").onclick = () => { shut(); change(app, true); };
    $("#ai-yes").focus();
  }
  async function change(app, on) {
    const r = await api("/api/connect", {app, on});
    said[app] = r.ok ? "Close {0} completely, also from the icons next to the clock, and open it again." : "";
    toast(r.ok ? t(on ? "Connected" : "Not connected") + ". " + t(said[app], app) : t(r.why || "Couldn't save"), 6000);
    await window.drawConnect();
    const b = [...document.querySelectorAll("[data-ai]")].find(x => x.dataset.ai === app);
    if (b) b.focus();
  }
})();
