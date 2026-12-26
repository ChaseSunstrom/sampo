/* T-3111: the works page. Reads works/index.json (build.py export_works: the types, each work's id, type, rank and the
   user's verdict, and each render's hash) and draws every kept work by type with its render in both themes, a type filter
   and a large view. A work is model output: it is shown only as an <img> of its own file, and every word on the page is set
   with textContent, never parsed. */
(function () {
  "use strict";
  var WAIT = 15000, READ = 30000, ID = /^[A-Za-z0-9][A-Za-z0-9_-]{0,47}$/;
  var root = document.getElementById("works");
  if (!root) return;
  var $ = function (id) { return document.getElementById(id); };
  var typesEl = $("works-types"), status = $("works-status"), list = $("works-list"), empty = $("works-empty");
  var unreadable = 0;  // the index's count of kept works that did not read (build.py export_works)
  var src = root.getAttribute("data-index"), at = src.indexOf("?");
  var base = (at < 0 ? src : src.slice(0, at)).replace(/[^/]*$/, "");
  var bare = function (o) { return Object.assign(Object.create(null), o); };  // keyed by work data: no prototype
  var shown = "all", works = [], files = bare(), items = [];

  function el(tag, cls, text) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text != null) e.textContent = text;
    return e;
  }
  function say(text, bad) {
    status.textContent = text;
    root.classList.toggle("failed", !!bad);
  }
  // a stalled request ends in a message: WAIT for the answer to start, READ for the rest of it
  function get(u) {
    var ctl = new AbortController(), t = setTimeout(function () { ctl.abort(); }, WAIT);
    return fetch(u, { signal: ctl.signal }).then(function (r) {
      clearTimeout(t);
      if (!r.ok) throw new Error("HTTP " + r.status);
      t = setTimeout(function () { ctl.abort(); }, READ);
      return r.json();
    }).then(function (v) { clearTimeout(t); return v; }, function (e) {
      clearTimeout(t);
      throw new Error(e && e.name === "AbortError" ? "it took too long" : (e && e.message) || "it failed");
    });
  }
  function url(id, theme) {  // a render's own version, so a browser keeps every one that didn't change
    var v = files[id + "." + theme];
    return base + id + "." + theme + ".svg" + (typeof v === "string" && /^[0-9a-f]{1,16}$/.test(v) ? "?v=" + v : "");
  }
  function picture(w, theme, size) {
    var f = el("span", "work-draw " + theme), img = document.createElement("img");
    img.src = url(w.id, theme);
    img.alt = w.id + " in the " + theme + " theme";
    img.width = size; img.height = size; img.decoding = "async"; img.setAttribute("data-theme", theme);
    if (size < 200) img.loading = "lazy";
    f.appendChild(img);
    return f;
  }
  function large(w) {
    var d = $("works-large");
    if (!d) { d = el("dialog"); d.id = "works-large"; d.setAttribute("aria-label", "A work, large"); document.body.appendChild(d); }
    while (d.firstChild) d.removeChild(d.firstChild);
    var row = el("div", "work-big"), close = el("button", "works-type", "Close");
    close.type = "button";
    close.addEventListener("click", function () { if (d.close) d.close(); else d.removeAttribute("open"); });
    row.appendChild(picture(w, "light", 256)); row.appendChild(picture(w, "dark", 256));
    d.appendChild(el("p", "work-id", w.id + " · " + w.type + " · rank " + w.rank));
    d.appendChild(row); d.appendChild(close);
    if (d.showModal) d.showModal(); else d.setAttribute("open", "");
  }
  function tile(w) {
    var t = el("article", "work" + (w.verdict ? " " + w.verdict : "")), open = el("button", "work-open");
    t.setAttribute("data-id", w.id); t.setAttribute("data-type", w.type);
    open.type = "button"; open.setAttribute("aria-label", "View " + w.id + " large");
    open.appendChild(picture(w, "light", 96)); open.appendChild(picture(w, "dark", 96));
    open.addEventListener("click", function () { large(w); });
    t.appendChild(open);
    var row = el("p", "work-meta");
    row.appendChild(el("span", "work-id", w.id));
    row.appendChild(el("span", "work-rank", String(w.rank)));
    t.appendChild(row);
    if (w.verdict) t.appendChild(el("p", "work-verdict", w.verdict === "pick" ? "picked" : "vetoed"));
    return t;
  }
  function counts() {
    var by = bare();
    works.forEach(function (w) { by[w.type] = (by[w.type] || 0) + 1; });
    return by;
  }
  function filter() {
    items.forEach(function (it) { it.el.hidden = shown !== "all" && it.type !== shown; });
    Array.prototype.forEach.call(list.querySelectorAll(".work-kind"), function (s) {
      var any = Array.prototype.some.call(s.querySelectorAll(".work"), function (e) { return !e.hidden; });
      s.hidden = !any;
    });
    Array.prototype.forEach.call(typesEl.querySelectorAll("[data-type]"), function (b) {
      b.setAttribute("aria-pressed", b.getAttribute("data-type") === shown ? "true" : "false");
    });
    var n = items.filter(function (it) { return !it.el.hidden; }).length;
    say(n + (n === 1 ? " work" : " works") + (shown === "all" ? "" : " of the type " + shown) + missing());
  }
  function missing() {  // a kept work whose render did not read is left out, and the page says so
    return unreadable ? "; " + unreadable + (unreadable === 1 ? " kept work" : " kept works") + " could not be drawn and " +
      (unreadable === 1 ? "is" : "are") + " left out" : "";
  }
  function draw(man) {
    var rows = Array.isArray(man.works) ? man.works : [], by;
    works = rows.filter(function (w) {
      return w && typeof w === "object" && ID.test(String(w.id)) && typeof w.type === "string" && /^[a-z]{1,20}$/.test(w.type);
    }).map(function (w) { return { id: String(w.id), type: w.type, rank: Math.round(Number(w.rank) || 0), verdict: w.verdict === "pick" || w.verdict === "veto" ? w.verdict : null }; });
    files = bare(man.files && typeof man.files === "object" ? man.files : {});
    unreadable = Math.max(0, Math.floor(Number(man.unreadable) || 0));
    by = counts();
    var kinds = ["all"].concat(Object.keys(by));
    while (typesEl.firstChild) typesEl.removeChild(typesEl.firstChild);
    kinds.forEach(function (k) {
      var b = el("button", "works-type", k.charAt(0).toUpperCase() + k.slice(1) + " ");
      b.type = "button"; b.setAttribute("data-type", k);
      b.appendChild(el("span", "n", String(k === "all" ? works.length : by[k])));
      b.addEventListener("click", function () { shown = k; filter(); });
      typesEl.appendChild(b);
    });
    while (list.firstChild) list.removeChild(list.firstChild);
    items = [];
    Object.keys(by).forEach(function (k) {
      var s = el("section", "work-kind"), grid = el("div", "work-grid");
      s.appendChild(el("h2", "", k.charAt(0).toUpperCase() + k.slice(1) + " · " + by[k]));
      works.forEach(function (w) {
        if (w.type !== k) return;
        var t = tile(w);
        items.push({ type: k, el: t });
        grid.appendChild(t);
      });
      s.appendChild(grid); list.appendChild(s);
    });
    empty.hidden = works.length > 0;
    empty.textContent = works.length ? "" : "No works have been kept yet.";
    root.classList.toggle("bare", !works.length);
    if (works.length) filter(); else say("No works yet" + missing());
  }
  get(src).then(draw, function (e) { say("The works could not be loaded: " + e.message, true); });
})();
