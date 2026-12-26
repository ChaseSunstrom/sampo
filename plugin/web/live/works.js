// Sampo live · the works gallery (T-3111). Text only through textContent; every render is an <img> of /works/<id>.<theme>.svg.
// A pick or veto is POST /api/act {action: works_pick, id, label} with the page's token; the list is read again after it.
"use strict";
(function () {
  const $ = id => document.getElementById(id);
  const meta = document.querySelector('meta[name="sampo-act"]');
  const list = $("works-list"), types = $("works-types"), status = $("works-status"), count = $("works-count"), empty = $("works-empty");
  let data = {types: [], works: [], total: 0, flags: []}, shown = "all", busy = false, seq = 0;

  function el(tag, cls, text) {
    const e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text !== undefined) e.textContent = text;
    return e;
  }
  const say = (text, bad) => { status.textContent = text; status.classList.toggle("bad", !!bad); };
  const idOk = s => typeof s === "string" && /^[A-Za-z0-9][A-Za-z0-9_-]{0,47}$/.test(s);

  function tile(w) {
    const t = el("article", "work" + (w.verdict ? " " + w.verdict : ""));
    t.dataset.id = w.id; t.dataset.type = w.type;
    const draws = el("div", "draws");
    for (const theme of ["light", "dark"]) {
      const f = el("figure", "draw " + theme), img = el("img");
      img.src = "/works/" + w.id + "." + theme + ".svg"; img.alt = w.id + " in the " + theme + " theme";
      img.width = 96; img.height = 96; img.loading = "lazy"; img.dataset.theme = theme;
      f.append(img); draws.append(f);
    }
    t.append(draws);
    const row = el("p", "meta");
    row.append(el("span", "wid", w.id), el("span", "rank", String(Math.round(Number(w.rank) || 0))));
    t.append(row);
    const bar = el("div", "verdicts");
    for (const label of ["pick", "veto"]) {
      const b = el("button", "v " + label, label);
      b.type = "button"; b.setAttribute("aria-pressed", w.verdict === label ? "true" : "false");
      // the verdict a work has is taken back by pressing it again (label "clear"); the other is a change
      const verb = w.verdict === label ? "clear" : label;
      b.title = verb === "clear" ? "Take back the " + label + " of " + w.id : (label === "pick" ? "Raise" : "Lower") + " " + w.id + " by 100";
      b.dataset.label = label;
      b.addEventListener("click", () => decide(w.id, verb, b, label));
      bar.append(b);
    }
    const big = el("button", "v zoom", "large");  // a real button: the large view is not only a double-click
    big.type = "button"; big.title = "Open " + w.id + " large";
    big.addEventListener("click", () => zoom(w));
    bar.append(big);
    t.append(bar);
    // a large view of one work, both themes at 4x
    t.addEventListener("dblclick", () => zoom(w));
    return t;
  }

  function zoom(w) {
    let d = $("works-large");
    if (!d) { d = el("dialog"); d.id = "works-large"; document.body.append(d); }
    d.replaceChildren();
    const row = el("div", "big");
    for (const theme of ["light", "dark"]) {
      const f = el("figure", "draw " + theme), img = el("img");
      img.src = "/works/" + w.id + "." + theme + ".svg"; img.alt = w.id + " in the " + theme + " theme";
      img.width = 256; img.height = 256; img.dataset.theme = theme; f.append(img); row.append(f);
    }
    const close = el("button", "v", "close");
    close.type = "button"; close.addEventListener("click", () => d.close());
    d.append(el("p", "wid", w.id + " · " + w.type), row, close);
    if (d.showModal) d.showModal(); else d.setAttribute("open", "");
  }

  function draw() {
    const kinds = ["all"].concat(data.types.map(t => t.type));
    if (!kinds.includes(shown)) shown = "all";
    types.replaceChildren(...kinds.map(k => {
      const b = el("button", "t", k), n = k === "all" ? data.total : (data.types.find(t => t.type === k) || {}).count || 0;
      b.type = "button"; b.dataset.type = k; b.setAttribute("aria-pressed", k === shown ? "true" : "false");
      b.append(" ", el("span", "n", String(n)));
      b.addEventListener("click", () => { shown = k; draw(); });
      return b;
    }));
    const kept = data.works.filter(w => idOk(w.id) && (shown === "all" || w.type === shown));
    const groups = [];
    for (const w of kept) {
      let g = groups.find(x => x.type === w.type);
      if (!g) { g = {type: w.type, works: []}; groups.push(g); }
      g.works.push(w);
    }
    list.replaceChildren(...groups.map(g => {
      const s = el("section", "kind"), h = el("h2", "", g.type + " · " + g.works.length), grid = el("div", "grid");
      grid.append(...g.works.map(tile)); s.append(h, grid);
      return s;
    }));
    empty.hidden = data.total > 0;
    const flagged = Array.isArray(data.flags) ? data.flags.length : 0;
    const left = Math.max(0, Math.floor(Number(data.unreadable) || 0));  // kept works that did not read are not listed, and say so
    count.textContent = data.total + (data.total === 1 ? " work" : " works") + (flagged ? " · " + flagged + " prompt rewrite" + (flagged === 1 ? "" : "s") + " flagged" : "")
      + (left ? " · " + left + " kept " + (left === 1 ? "work" : "works") + " could not be drawn, left out" : "");
  }

  // after a redraw the verdict button just used is a new element: put focus back on the same work's button
  function focusWork(id, label) {
    if (!id) return;
    for (const t of list.querySelectorAll("article.work")) {
      if (t.dataset.id !== id) continue;
      const b = t.querySelector('button[data-label="' + label + '"]');
      if (b) b.focus();
      return;
    }
  }

  // The list comes a page at a time (the server caps a page); the pages join until every work the store has is here.
  // A pick between two reads reorders the list: a page that repeats a work already read starts the read again from the top
  // (at most RETRIES times); the last try keeps each work once.
  const RETRIES = 3;
  function pages(from, got, left) {
    return fetch("/api/works?offset=" + from, {cache: "no-store"})
      .then(r => r.ok ? r.json() : Promise.reject(new Error("HTTP " + r.status)))
      .then(j => {
        if (!j || !Array.isArray(j.works)) throw new Error("no list");
        const seen = new Set(got.map(w => w.id));
        const fresh = j.works.filter(w => !seen.has(w.id));
        if (fresh.length < j.works.length && left > 0) return pages(0, [], left - 1);
        const all = got.concat(fresh);
        return fresh.length && all.length < j.total ? pages(all.length, all, left) : Object.assign(j, {works: all});
      });
  }

  function load(after) {
    const mine = ++seq;
    return pages(0, [], RETRIES)
      .then(j => { if (mine !== seq) return; data = j; draw(); if (after) after(); })
      .catch(e => say("could not load the works: " + e.message, true));
  }

  // label is what the button is (pick or veto) and verb what is posted (the same, or clear when it is pressed again)
  function decide(id, verb, btn, label) {
    if (!meta) { say("this page has no steering token, reload it", true); return; }
    if (busy || !idOk(id)) return;
    label = label || verb;
    let done = false;
    busy = true; btn.disabled = true; say(verb + " " + id + "…");
    fetch("/api/act", {method: "POST", cache: "no-store", headers: {"Content-Type": "application/json", "X-Sampo-Nonce": meta.content},
      body: JSON.stringify({action: "works_pick", id: id, label: verb})})
      .then(r => r.json().catch(() => null).then(j => ({r, j: j && typeof j === "object" ? j : {}})))
      .then(({r, j}) => {
        if (r.ok && j.ok === true) done = true;
        else say(id + ": " + (typeof j.error === "string" ? j.error : r.ok ? "failed (exit " + j.exit + ")" : "refused (" + r.status + ")"), true);
      })
      .catch(() => say(id + ": the server did not answer", true))
      .then(() => {
        busy = false;
        return load(() => {
          focusWork(id, label);
          const w = data.works.find(x => x.id === id);
          if (done) say(id + ": " + (verb === "clear" ? "taken back" : verb + " recorded") + ", rank now " + (w ? Math.round(Number(w.rank) || 0) : "?"));  // role=status, aria-live
        });
      });
  }

  load();
})();
