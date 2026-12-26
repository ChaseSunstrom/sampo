/* The Factory design system's gallery (T-11207): every component in both themes, filled from sample data
   (gallery-data.json) and saying so: a hub serves this page to anyone who can reach it, so no row of a real project is in it.
   An empty part says so. Text from data goes in as text, never as HTML. */
(() => {
  "use strict";
  const G = window.fxGallery = {ready: false, errors: [], data: null, openAll, demo, fill};
  // T-11327: the last 20 errors only, so a page that keeps failing cannot grow its list without bound
  const pushError = (e) => { G.errors.push(e); if (G.errors.length > 20) G.errors.splice(0, G.errors.length - 20); };
  addEventListener("error", (e) => pushError(String(e.message || e)));
  addEventListener("unhandledrejection", (e) => pushError(String(e.reason)));

  const $ = (k) => document.querySelector(`[data-g="${k}"]`);
  const SVGNS = document.createElementNS.bind(document, document.querySelector("svg").namespaceURI);
  const el = (tag, attrs = {}, ...kids) => {
    const n = document.createElement(tag);
    for (const [k, v] of Object.entries(attrs)) n.setAttribute(k, v);
    for (const k of kids) n.append(k);
    return n;
  };
  const svg = (tag, attrs = {}) => { const n = SVGNS(tag); for (const [k, v] of Object.entries(attrs)) n.setAttribute(k, v); return n; };
  const num = (n) => Number(n).toLocaleString("en-US");
  const STATE = {active: "live", planned: "warn", open: "warn", blocked: "error", done: "ok"};
  const sleep = (t) => new Promise((r) => setTimeout(r, t));
  // recorded times are UTC: a time says so (utc), or sits in a column headed UTC (the events table's, hhmm)
  const hhmm = (at) => at.slice(11, 16);
  const utc = (at) => hhmm(at) + " UTC";
  const said = (e) => e.event.replace(/_/g, " ");  // a ledger event as words
  const tone = (e) => (/fail|red|block/.test(e.event) ? "error" : /done|land|close/.test(e.event) ? "ok" : "");
  const chip = (status) => el("span", {class: "fx-chip", "data-state": STATE[status] || "warn"}, status);
  const AREAS = ["tasks", "lanes", "trains", "costs", "deploy", "machines"];

  // ---- theme: the system's scheme, followed live until the viewer picks one here (not remembered: a gallery) ----
  const scheme = matchMedia("(prefers-color-scheme: light)");
  let picked = false;
  const setTheme = (t) => {
    document.documentElement.setAttribute("data-fx-theme", t);
    const b = $("theme");
    b.textContent = t === "dark" ? "Light" : "Dark";  // an action button: its name says what it does, so no pressed state
    b.setAttribute("aria-label", `Switch to the ${t === "dark" ? "light" : "dark"} theme`);
    swatches();
  };
  // each area's colour, as the page reads it now, in the theme on screen
  function swatches() {
    const cs = getComputedStyle(document.documentElement);
    for (const a of AREAS) { const n = $(`sw-${a}`); if (n) n.textContent = cs.getPropertyValue(`--fx-area-${a}`).trim().toUpperCase(); }
  }
  setTheme(scheme.matches ? "light" : "dark");
  scheme.addEventListener("change", () => { if (!picked) setTheme(scheme.matches ? "light" : "dark"); });
  $("theme").addEventListener("click", () => {
    picked = true;
    setTheme(document.documentElement.getAttribute("data-fx-theme") === "dark" ? "light" : "dark");
  });

  // stagger the panes by their place
  document.querySelectorAll(".fx-arrive").forEach((p, i) => p.style.setProperty("--fx-i", String(i)));
  fx.light(document);

  // ---- the parts -----------------------------------------------------------------------------------------------
  function queueRow(t) {
    const done = t.steps[0], total = t.steps[1];
    const tr = el("tr", {tabindex: "0", "data-id": t.id},
      el("td", {class: "fx-id"}, t.id),
      el("td", {title: t.title}, t.title),
      el("td", {class: "g-wide"}, `${t.type} ${t.tier}`),
      el("td", {}, chip(t.status)),
      el("td", {class: "fx-num"}, el("span", {class: "fx-mono"}, `${done}/${total}`), meter(total ? done / total : 0)));
    const open = () => openSheet(t, tr);
    tr.addEventListener("click", open);
    tr.addEventListener("keydown", (e) => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); open(); } });
    return tr;
  }
  function meter(f) {
    const m = el("span", {class: "fx-meter", "aria-hidden": "true"}, el("i"));
    m.firstElementChild.style.setProperty("--fx-p", String(Math.max(0, Math.min(1, f))));
    return m;
  }

  // a ledger event: a point on the line, its time in UTC, its words short
  function eventRow(e) {
    const li = el("li", {"data-state": tone(e)}, el("time", {datetime: e.at}, utc(e.at)), el("span", {class: "fx-tl-text"}, `${e.task} ${said(e)}`));
    return li;
  }

  // A day's number under its point, thinned to what fits (about 28 px a label), counted back from the newest day so the
  // last point is always named; the ends hold the edges. Drawn again whenever the plot's width changes.
  let axisDays = null;
  function axis() {
    const days = axisDays, n = days ? days.length : 0;
    if (n < 2) return;
    const every = Math.max(1, Math.ceil(n / Math.max(2, Math.floor(($("chart-plot").clientWidth || 600) / 28))));
    $("chart-axis").replaceChildren(...days.flatMap((d, i) => {
      if ((n - 1 - i) % every) return [];
      const lab = el("span", {}, String(Number(d[0].slice(8))));
      lab.style.left = `${(i / (n - 1)) * 100}%`;
      if (i === 0) lab.setAttribute("data-edge", "start"); else if (i === n - 1) lab.setAttribute("data-edge", "end");
      return [lab];
    }));
  }
  let axisWidth = 0;
  new ResizeObserver((seen) => {
    const w = Math.round(seen[seen.length - 1].contentRect.width);
    if (w !== axisWidth) { axisWidth = w; axis(); }
  }).observe($("chart-plot"));

  // the points of a day series in a 0..n-1 by 0..100 box (y up is down: 100 is the floor)
  function points(days, max) { return days.map((d, i) => [i, 100 - (d[1] / max) * 92]); }

  function chart(data) {
    const days = data.closes_per_day, n = days.length, max = Math.max(1, ...days.map((d) => d[1]));
    const plot = $("chart-plot");
    plot.classList.remove("fx-skel");
    plot.replaceChildren();
    axisDays = null;
    if (n < 2) {  // an empty state says so: no line drawn from one day or none; the text alternative says the same
      const say = n ? `Only one day recorded: ${days[0][0]}, ${num(days[0][1])} closed.` : "No closes in the recorded ledger tail.";
      plot.setAttribute("aria-label", say);
      plot.append(el("p", {class: "fx-muted"}, say));
      $("chart-axis").replaceChildren();
      $("chart-range").textContent = n ? days[0][0] : "";
      $("chart-text").textContent = say;
      return;
    }
    const s = svg("svg", {viewBox: `0 0 ${n - 1} 100`, preserveAspectRatio: "none", "aria-hidden": "true"});
    const clip = svg("clipPath", {id: "g-clip"});
    clip.append(svg("rect", {x: "-1", y: "-10", width: String(n + 1), height: "120", "data-fx-reveal": ""}));
    const defs = svg("defs"); defs.append(clip); s.append(defs);
    for (const y of [25, 50, 75]) s.append(svg("line", {class: "fx-grid", x1: "0", x2: String(n - 1), y1: String(y), y2: String(y)}));
    const pts = points(days, max);
    const g = svg("g", {"clip-path": "url(#g-clip)"});
    g.append(svg("path", {class: "fx-area", d: `M0,100 L${pts.map((p) => p.join(",")).join(" L")} L${n - 1},100 Z`}));
    g.append(svg("polyline", {class: "fx-line", points: pts.map((p) => p.join(",")).join(" ")}));
    s.append(g);
    plot.append(s);
    const last = pts[n - 1], dot = el("span", {class: "g-dot", "aria-hidden": "true"});
    dot.style.left = `${(last[0] / (n - 1)) * 100}%`; dot.style.top = `${last[1]}%`;
    plot.append(dot, el("span", {class: "g-peak", "aria-hidden": "true"}, `peak ${num(max)}`));
    plot.setAttribute("aria-label", `Tasks closed per day, ${days[0][0]} to ${days[n - 1][0]}: ` + days.map((d) => `${d[0].slice(5)} ${d[1]}`).join(", "));
    axisDays = days;
    axis();
    $("chart-text").textContent = plot.getAttribute("aria-label");
    const fmt = (d) => new Date(`${d}T12:00:00Z`).toLocaleDateString("en-US", {month: "short", day: "numeric", timeZone: "UTC"});
    $("chart-range").textContent = `${fmt(days[0][0])} – ${fmt(days[n - 1][0])}`;
    fx.draw(s);
  }

  // the same series as a sparkline in the closes card: its shape only, the numbers are on the chart
  function spark(days) {
    const box = document.querySelector("[data-g=spark]"), n = days.length;
    box.replaceChildren();
    if (n < 2) return;
    const max = Math.max(1, ...days.map((d) => d[1])), pts = points(days, max);
    const s = svg("svg", {viewBox: `0 0 ${n - 1} 100`, preserveAspectRatio: "none", "aria-hidden": "true"});
    const clip = svg("clipPath", {id: "g-spark-clip"});
    clip.append(svg("rect", {x: "-1", y: "-10", width: String(n + 1), height: "120", "data-fx-reveal": ""}));
    const defs = svg("defs"); defs.append(clip); s.append(defs);
    const g = svg("g", {"clip-path": "url(#g-spark-clip)"});
    g.append(svg("path", {class: "fx-area", d: `M0,100 L${pts.map((p) => p.join(",")).join(" L")} L${n - 1},100 Z`}));
    g.append(svg("polyline", {class: "fx-line", points: pts.map((p) => p.join(",")).join(" ")}));
    s.append(g);
    box.append(s);
    fx.draw(s);
  }

  // the last lane runs as bars: minutes, relative to the longest of them, labelled by task
  function bars(lanes) {
    const box = $("bars"), runs = lanes.slice(-8);
    if (!runs.length) { box.replaceChildren(el("p", {class: "fx-muted"}, "No lane run recorded in the ledger tail.")); $("lanes-range").textContent = ""; return; }
    const max = Math.max(1, ...runs.map((r) => r.minutes));
    box.replaceChildren(...runs.map((r, i) => {
      const b = el("div", {class: "fx-bar", title: `${r.task}: ${r.minutes} min, ${r.parallel} in parallel`},
        el("i", {"aria-hidden": "true"}), el("span", {}, r.task));
      b.style.setProperty("--fx-h", String(Math.max(0.04, r.minutes / max)));
      b.style.setProperty("--fx-i", String(i));
      return b;
    }));
    $("lanes-range").textContent = `${runs.length} newest, longest ${num(max)} min`;
  }


  // ---- the sheet: opens from its row (a shared-element move), holds focus, gives it back -----------------------
  let opener = null;
  const sheet = $("sheet-el"), scrim = $("scrim");
  function openSheet(t, from) {
    opener = from || null;
    const fill = () => {
      $("sheet-id").textContent = t.id;
      $("sheet-title").textContent = t.title;
      $("sheet-facts").replaceChildren(
        el("dt", {}, "Kind"), el("dd", {}, `${t.type}, tier ${t.tier}`),
        el("dt", {}, "Status"), el("dd", {}, chip(t.status)),
        el("dt", {}, "Steps"), el("dd", {}, `${t.steps[0]} of ${t.steps[1]} done`));
      const runs = G.data.lanes.filter((r) => r.task === t.id).map((r) => el("li", {"data-state": "ok"}, el("time", {datetime: r.at}, utc(r.at)), el("span", {class: "fx-tl-text"}, `lane run, ${r.minutes} min beside ${r.parallel - 1} others`)));
      const evs = G.data.events.filter((e) => e.task === t.id).map(eventRow);
      const items = runs.concat(evs);
      $("sheet-events").replaceChildren(...(items.length ? items : [el("li", {"data-state": ""}, el("span", {class: "fx-muted fx-tl-text"}, "No lane run or event for this task in the recorded ledger tail."))]));
      sheet.setAttribute("data-open", "1"); scrim.setAttribute("data-open", "1");
      behind();
      $("sheet-title").focus();
    };
    return fx.share(from, sheet, fill);
  }
  function closeSheet() {
    if (sheet.getAttribute("data-open") !== "1") return;
    sheet.removeAttribute("data-open"); scrim.removeAttribute("data-open");
    behind();
    if (opener && opener.isConnected) opener.focus();
    opener = null;
  }
  $("sheet-close").addEventListener("click", closeSheet);
  scrim.addEventListener("click", closeSheet);
  sheet.addEventListener("keydown", (e) => {  // focus stays inside while it is open, from its heading too (the page is inert)
    if (e.key !== "Tab") return;
    const f = [...sheet.querySelectorAll("button, [href], [tabindex]:not([tabindex='-1'])")];
    if (!f.length) return;
    const at = f.indexOf(document.activeElement), lastAt = f.length - 1;
    if (e.shiftKey && at <= 0) { e.preventDefault(); f[lastAt].focus(); }
    else if (!e.shiftKey && (at === -1 || at === lastAt)) { e.preventDefault(); f[0].focus(); }
  });

  // ---- the command bar ------------------------------------------------------------------------------------------
  const cmd = $("cmd-el"), input = $("cmd-input"), list = $("cmd-list");
  let cmdFrom = null;
  const options = () => [...list.querySelectorAll("[role=option]")].filter((o) => !o.hidden);
  function select(o) {
    for (const x of list.querySelectorAll("[aria-selected=true]")) x.setAttribute("aria-selected", "false");
    if (!o) { input.removeAttribute("aria-activedescendant"); return; }
    o.setAttribute("aria-selected", "true"); input.setAttribute("aria-activedescendant", o.id);
    o.scrollIntoView({block: "nearest"});
  }
  function buildCommands(data) {
    const acts = [
      ["Switch theme", () => $("theme").click()],
      ["Show a toast", () => $("toast").click()],
      ["Run the demo", () => $("demo").click()],
      ...[...document.querySelectorAll(".fx-nav a")].map((a) => [`Go to ${a.textContent.trim()}`, () => { location.hash = a.getAttribute("href"); }]),
    ];
    const rows = data.queue.map((t) => [t.id, t.title, () => { const tr = document.querySelector(`tr[data-id="${CSS.escape(t.id)}"]`); openSheet(t, tr); }]);
    list.replaceChildren(
      ...rows.map(([id, title, run], i) => { const o = el("li", {role: "option", id: `g-o-t${i}`, "aria-selected": "false"}, el("span", {class: "fx-id"}, id), el("span", {}, title)); o.__run = run; return o; }),
      ...acts.map(([label, run], i) => { const o = el("li", {role: "option", id: `g-o-a${i}`, "aria-selected": "false"}, el("span", {}, label)); o.__run = run; return o; }));
  }
  list.addEventListener("click", (e) => { const o = e.target.closest("[role=option]"); if (o) { closeCmd(false); o.__run(); } });
  function filter() {
    const q = input.value.trim().toLowerCase();
    for (const o of list.querySelectorAll("[role=option]")) o.hidden = !!q && !o.textContent.toLowerCase().includes(q);
    const shown = options();
    $("cmd-empty").hidden = shown.length > 0;
    select(shown[0]);
  }
  function openCmd() {
    if (cmd.getAttribute("data-open") === "1") return;
    cmdFrom = document.activeElement;
    cmd.setAttribute("data-open", "1");
    behind();
    const box = cmd.firstElementChild;
    box.removeAttribute("data-fx-enter"); void box.offsetWidth; box.setAttribute("data-fx-enter", "");
    input.value = ""; filter(); input.focus();
  }
  function closeCmd(back = true) {
    cmd.removeAttribute("data-open");
    behind();
    if (back && cmdFrom && cmdFrom.isConnected) cmdFrom.focus();
  }
  input.addEventListener("input", filter);
  input.addEventListener("keydown", (e) => {
    const shown = options(), at = shown.findIndex((o) => o.getAttribute("aria-selected") === "true");
    if (e.key === "ArrowDown") { e.preventDefault(); select(shown[Math.min(shown.length - 1, at + 1)]); }
    else if (e.key === "ArrowUp") { e.preventDefault(); select(shown[Math.max(0, at - 1)]); }
    else if (e.key === "Enter" && shown[at]) { e.preventDefault(); closeCmd(false); shown[at].__run(); }
    else if (e.key === "Tab") e.preventDefault();  // the field is the box's one stop: arrows move through the options
  });
  cmd.addEventListener("click", (e) => { if (e.target === cmd) closeCmd(); });
  document.addEventListener("keydown", (e) => {
    if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "k") { e.preventDefault(); if (cmd.getAttribute("data-open") === "1") closeCmd(); else openCmd(); }
    else if (e.key === "Escape") { if (cmd.getAttribute("data-open") === "1") closeCmd(); else closeSheet(); }
  });
  $("cmd").addEventListener("click", openCmd);

  // While the sheet or the command bar is open, the page behind it is inert: no focus, no clicks, not read out.
  function behind() {
    const open = sheet.getAttribute("data-open") === "1" || cmd.getAttribute("data-open") === "1";
    for (const n of document.querySelectorAll(".fx-nav, main")) n.inert = open;
  }

  // ---- fill from the recorded snapshot -----------------------------------------------------------------------------
  // Every field the page draws, checked before anything is drawn: a snapshot missing one draws nothing, so the lede's
  // "nothing is shown in its place" stays true (the counters keep their dash, not a number).
  const SHAPE = {project: "string", recorded: "string", source: "string", counters: "object", queue_by_type: "object",
                 closes_per_day: "array", queue: "array", events: "array", lanes: "array"};
  function check(data) {
    const kind = (v) => (Array.isArray(v) ? "array" : v === null ? "null" : typeof v);
    if (kind(data) !== "object") throw new Error("the snapshot is not an object");
    for (const [k, want] of Object.entries(SHAPE)) if (kind(data[k]) !== want) throw new Error(`the snapshot has no ${k} (${want})`);
    for (const k of ["queued", "closed_today", "closed_10d", "lanes_run"]) {
      if (!Number.isFinite(data.counters[k])) throw new Error(`the snapshot has no counters.${k}`);
    }
    const rows = {queue: {id: "string", title: "string", type: "string", tier: "string", status: "string", steps: "array"},
                  events: {at: "string", task: "string", event: "string"}, lanes: {at: "string", task: "string", minutes: "number", parallel: "number"}};
    for (const [k, fields] of Object.entries(rows)) {
      data[k].forEach((row, i) => {
        if (kind(row) !== "object") throw new Error(`the snapshot's ${k}[${i}] is not an object`);
        for (const [f, want] of Object.entries(fields)) if (kind(row[f]) !== want) throw new Error(`the snapshot's ${k}[${i}] has no ${f} (${want})`);
      });
    }
    data.queue.forEach((t, i) => { if (t.steps.length !== 2) throw new Error(`the snapshot's queue[${i}] has no steps [done, of]`); });
    data.closes_per_day.forEach((d, i) => {
      if (kind(d) !== "array" || typeof d[0] !== "string" || !Number.isFinite(d[1])) throw new Error(`the snapshot's closes_per_day[${i}] is not [day, count]`);
    });
  }
  function fill(data) {
    check(data);
    G.data = data;
    const c = data.counters, days = data.closes_per_day;
    const when = new Date(data.recorded).toLocaleString("en-US", {dateStyle: "medium", timeStyle: "short", timeZone: "UTC"});
    $("recorded").textContent = `Sample data, invented for this page: the project ${data.project} as of ${when} UTC.`;
    $("source").textContent = data.source;
    fx.counter($("queued"), c.queued);
    fx.counter($("today"), c.closed_today);
    fx.counter($("tenday"), c.closed_10d);
    fx.counter($("lanes"), c.lanes_run);
    $("queued-by").textContent = Object.entries(data.queue_by_type).slice(0, 3).map(([k, v]) => `${num(v)} ${k.toLowerCase()}`).join(" · ");
    const yest = days.length > 1 ? days[days.length - 2][1] : null;
    const todayEl = $("today-vs");
    todayEl.textContent = yest === null ? "" : `${c.closed_today >= yest ? "up" : "down"} from ${num(yest)} yesterday`;
    todayEl.setAttribute("data-dir", yest === null ? "" : c.closed_today >= yest ? "up" : "down");
    $("tenday-avg").textContent = `${num(Math.round(c.closed_10d / Math.max(1, days.length)))} a day`;
    const last = data.lanes[data.lanes.length - 1];
    $("lanes-last").textContent = last ? `last ${last.minutes} min` : "no lane run recorded";
    spark(days);
    chart(data);
    bars(data.lanes);
    const shownRows = data.queue.slice(0, 14);
    $("queue").replaceChildren(...(shownRows.length ? shownRows.map(queueRow)
      : [el("tr", {class: "g-empty"}, el("td", {colspan: "5"}, "The queue was empty when this was recorded."))]));
    $("queue-count").textContent = `first ${shownRows.length} of ${num(c.queued)}`;
    const done = shownRows.reduce((a, t) => a + t.steps[0], 0), of = shownRows.reduce((a, t) => a + t.steps[1], 0);
    const share = of ? done / of : 0, arc = $("ring-arc");
    arc.setAttribute("stroke-dasharray", `${(share * 2 * Math.PI * 50).toFixed(2)} ${(2 * Math.PI * 50).toFixed(2)}`);
    $("ring-value").textContent = `${Math.round(share * 100)}%`;
    $("ring-queue").setAttribute("aria-label", `${done} of ${of} steps done across the first ${shownRows.length} queued tasks`);
    const evs = data.events.slice(-12).reverse();
    $("events").replaceChildren(...(evs.length ? evs.map(eventRow) : [el("li", {"data-state": ""}, el("span", {class: "fx-tl-text fx-muted"}, "No event in the recorded ledger tail."))]));
    if (data.events.length) $("events-range").textContent = `${utc(data.events[0].at)} to ${utc(data.events[data.events.length - 1].at)}`;
    swatches();
    buildCommands(data);
  }

  $("toast").addEventListener("click", () => {
    if (!G.data) return;  // before the snapshot (or without it) there is nothing true to say
    const d = G.data, last = d.events[d.events.length - 1];
    fx.toast(last ? `${last.task}: ${said(last)} at ${utc(last.at)}, the last event recorded.`
                  : "No event in the recorded ledger tail.", last ? "live" : "warn");
  });
  $("sheet").addEventListener("click", () => { if (G.data && G.data.queue.length) openSheet(G.data.queue[0], $("queue").firstElementChild); });
  $("demo").addEventListener("click", () => { demo().catch((e) => pushError(String(e))); });

  /** Open the command bar, a toast and a sheet at once: the test measures them drawn. */
  function openAll() {
    if (!G.data) return;
    if (G.data.queue.length) openSheet(G.data.queue[0], $("queue").firstElementChild);
    $("toast").click();
    openCmd();
  }

  /** The motion, all of it, from the recorded data: counters roll from zero, the last events stream in again, a toast
   *  arrives, a row's sheet opens and closes. The frame-budget test meters this. */
  async function demo() {
    const d = G.data, body = $("events");
    if (!d) return;
    const rolls = [...document.querySelectorAll("[data-fx-component=counter]")].map((c) => {
      c.setAttribute("data-fx-at", "0");
      return fx.counter(c, c.getAttribute("data-fx-to"));
    });
    const streamed = d.events.slice(-8).map((e, i) => sleep(i * 90).then(() => fx.stream(body, eventRow(e), 12)));
    $("toast").click();
    await sleep(250);
    const tr = $("queue").firstElementChild;
    if (d.queue.length) await openSheet(d.queue[0], tr);
    await sleep(350);
    closeSheet();
    await Promise.all(rolls.concat(streamed));
  }

  fetch("gallery-data.json", {cache: "no-store"})
    .then((r) => { if (!r.ok) throw new Error(`gallery-data.json: HTTP ${r.status}`); return r.json(); })
    .then((data) => { fill(data); G.ready = true; if (new URLSearchParams(location.search).get("open") === "all") openAll(); })  // ?open=all: the overlays, for a screenshot
    .catch((e) => {
      G.errors.push(String(e));
      document.querySelectorAll(".fx-skel").forEach((n) => n.classList.remove("fx-skel"));
      $("recorded").textContent = `The sample data did not load (${e.message}): nothing is shown in its place.`;
    });
})();
