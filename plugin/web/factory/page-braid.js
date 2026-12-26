/* page-braid.js: the braid look's Overview page (T-13761). Each lane is a thread drawn from its start time. Its stage is the
   band it sits in (the hub's ladder, blocked at the bottom). A thread bends where a frame saw its stage change. Lanes in a
   train braid into the trunk, the top band, at the present edge. Nothing is invented: a field the hub does not send is an
   empty state that names it. Nodes only (no markup strings, no style attributes); colours come from the --fx-* tokens. */
(function () {
  "use strict";
  if (!window.SampoPages) return;

  const NS = "http://www.w3.org/2000/svg";
  const HOUR = 3600e3;
  const MIN_SPAN = 2 * HOUR;   // the river never shows less than two hours
  const MAX_SPAN = 8 * HOUR;   // nor more than 8 hours back (the concept's window): older lanes start at the left edge
  const EDGE_W = 40;           // px a stage change bends before the frame that saw it
  const TWEEN = 900;           // ms a thread takes to move to its new band
  const NARROW = 700;          // px below which the time axis turns and the bands become columns
  const DESK_LABEL = 150, DESK_PAD = 36, DESK_AXIS = 30, DESK_STRIP = 74, TRUNK_H = 74, BAND_MIN = 44;
  const LAND_LEAD = 24 * 60e3;  // a landing thread leaves its band this long before the trunk merge (a drawn convention)
  const MAX_THREADS = 900;      // threads drawn; the band counts cover every lane
  const MOB_LABEL = 44, MOB_TOP = 124, MOB_PAD = 6;
  const LEGEND = "Each thread holds a lane at its current stage, drawn level from its start (the left edge if older) and bent " +
    "where a frame saw its stage change. A landing (the ledger's landing time) leaves the band below the trunk 24 min before " +
    "its merge: a drawn convention. Lanes in a train braid into the trunk at the present edge. Bands show the stages that " +
    "hold a lane; the bars under the axis count the lanes landed each hour. The river shows the last 2 to 8 hours.";

  const LEGEND_SHORT = "Threads: lanes at their stage. Bars under the axis: landings per hour.";

  const STAGE_CLASS = { __proto__: null,
    blocked: "s-blocked", parked: "s-parked", building: "s-building", review: "s-review", verify: "s-verify",
    "in train": "s-in-train", landing: "s-landing",
  };

  // a stage's place on the way to the trunk: the bands stack it from blocked (bottom) to the band under the trunk
  const RANK = { __proto__: null, blocked: 0, parked: 1, deferred: 1, captured: 2, planning: 3, ready: 4, building: 5, executing: 5, verify: 6,
    verifying: 6, review: 7, auditing: 7, documenting: 7, closing: 8, "in train": 9, landing: 10 };
  const rank = s => (s in RANK ? RANK[s] : 5.5);

  let inst = null;

  const str = v => (typeof v === "string" ? v.trim() : "");
  const isNum = v => typeof v === "number" && Number.isFinite(v);
  const clamp = (v, lo, hi) => Math.min(hi, Math.max(lo, v));
  const lerp = (a, b, k) => a + (b - a) * k;
  const ease = p => 1 - Math.pow(1 - p, 3);
  const plural = (n, a, b) => (n === 1 ? a : b);
  const cap = s => s.replace(/^./, c => c.toUpperCase());
  const slug = s => String(s).toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-+|-+$/g, "") || "x";
  const pad2 = n => String(n).padStart(2, "0");
  const hm = ms => { const d = new Date(ms); return pad2(d.getUTCHours()) + ":" + pad2(d.getUTCMinutes()); };
  const fmtInt = n => Math.round(n).toLocaleString("en-US");
  const usd = n => "$" + n.toLocaleString("en-US", { minimumFractionDigits: 2, maximumFractionDigits: 2 });
  const now = () => (typeof performance !== "undefined" ? performance.now() : Date.now());
  const hash = s => { let h = 2166136261; for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619); } return (h >>> 0) % 1000; };
  const frac = id => 0.14 + 0.72 * (hash(id) / 1000);

  function el(tag, cls, text) {
    const e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text !== undefined) e.textContent = text;
    return e;
  }
  function sv(tag, attrs, text) {
    const e = document.createElementNS(NS, tag);
    for (const k in attrs) e.setAttribute(k, String(attrs[k]));
    if (text !== undefined) e.textContent = text;
    return e;
  }
  function missingFor(state, key) {
    const hit = (state.missing || []).find(m => typeof m === "string" && m.indexOf(key + ":") === 0);
    return hit ? hit.slice(key.length + 1).trim() : "the hub does not send this field";
  }
  function setEmpty(p, text) {
    p.hidden = !text;
    p.replaceChildren(el("strong", "", text ? "Not sent" : ""), document.createTextNode(text ? " " + text : ""));
  }
  function emptyNote(lead, text) {
    const p = el("p", "empty");
    p.hidden = !text;
    p.replaceChildren(el("strong", "", lead), document.createTextNode(" " + (text || "")));
    return p;
  }

  /* ---- animation: one rAF loop, keyed runs so a newer run replaces an older one on the same key ---- */
  function run(R, dur, step, key) {
    if (R.reduced && dur > 400) dur = 400;
    R.anims.set(key, { t0: now(), dur, step });
    kick(R);
  }
  function kick(R) {
    if (!R.raf && !R.dead) R.raf = requestAnimationFrame(() => frame(R));
  }
  function frame(R) {
    R.raf = 0;
    if (R.dead) return;
    const tn = now();
    for (const [key, a] of [...R.anims]) {
      const p = Math.min(1, (tn - a.t0) / a.dur);
      a.step(ease(p));
      if (p >= 1) R.anims.delete(key);
    }
    if (R.S) paint(R);
    if (R.anims.size) kick(R);
  }
  function setNum(R, key, node, to, fmt) {
    const rec = R.nums.get(key) || { v: null };
    R.nums.set(key, rec);
    const from = rec.v;
    rec.v = to;
    R.anims.delete("n:" + key);
    if (to === null) { node.textContent = "—"; return; }
    if (from === null || from === to || R.reduced) { node.textContent = fmt(to); return; }
    run(R, 700, k => { node.textContent = fmt(lerp(from, to, k)); }, "n:" + key);
  }

  /* ---- geometry: desk = time runs left to right, bands stack top to bottom; mobile = time runs down, bands are columns ---- */
  function makeLayout(R, W, H, narrow) {
    const stages = R.stages;
    const desk = !narrow;
    const order = desk
      ? [{ key: "trunk", stage: null }].concat(stages.slice().reverse().map(s => ({ key: "stage:" + s, stage: s })))
      : stages.map(s => ({ key: "stage:" + s, stage: s })).concat([{ key: "trunk", stage: null }]);
    const n = Math.max(1, order.length);
    const bands = new Map();
    const span = () => Math.max(1, R.T1 - R.T0);
    const L = { desk, W, H, order, bands };
    if (desk) {
      // a band's height follows the square root of its lanes (blocked's hundreds stay readable beside ready's few)
      const cnt = R.S && typeof R.S.count === "function" ? R.S.count : () => 0;
      const room = Math.max(n * BAND_MIN, H - DESK_AXIS - DESK_STRIP - TRUNK_H);
      const ws = order.slice(1).map(b => Math.sqrt(Math.max(1, cnt(b.stage))));
      const sum = ws.reduce((a, b) => a + b, 0) || 1, free = Math.max(0, room - (n - 1) * BAND_MIN);
      let y = 0;
      order.forEach((b, i) => {
        const size = i === 0 ? TRUNK_H : BAND_MIN + free * (ws[i - 1] / sum);
        bands.set(b.key, { lo: y, size, stage: b.stage });
        y += size;
      });
      L.axisY = y;
      L.stripY = y + DESK_AXIS;
      L.timeOf = t => DESK_LABEL + ((clamp(t, R.T0, R.T1) - R.T0) / span()) * (W - DESK_LABEL - DESK_PAD);
      L.P = (u, v) => [u, v];
      L.G = DESK_LABEL;
    } else {
      const bw = Math.max(1, (W - MOB_LABEL - MOB_PAD) / n);
      order.forEach((b, i) => bands.set(b.key, { lo: MOB_LABEL + i * bw, size: bw, stage: b.stage }));
      L.G = MOB_LABEL;
      L.timeOf = t => MOB_TOP + ((clamp(t, R.T0, R.T1) - R.T0) / span()) * (H - MOB_TOP - MOB_PAD);
      L.P = (u, v) => [v, u];
    }
    L.crossOf = (key, f) => {
      const b = bands.get(key) || bands.get(order[0].key);
      if (b.stage === null) return b.lo + b.size * (desk ? 0.42 : 0.5);
      const pad = desk ? 12 : 3;
      return b.lo + pad + f * (b.size - 2 * pad);
    };
    return L;
  }
  function setLayout(R) {
    const narrow = R.root.clientWidth < NARROW;
    R.root.classList.toggle("col", narrow);
    const W = Math.max(1, Math.round(R.river.clientWidth)), H = Math.max(1, Math.round(R.river.clientHeight));
    R.svg.setAttribute("viewBox", "0 0 " + W + " " + H);
    R.L = makeLayout(R, W, H, narrow);
  }

  /* a thread: horizontal in its band; a stage change bends it over EDGE_W px before the frame that saw it */
  function at(L, p) { const xy = L.P(p.u, p.v); return xy[0].toFixed(1) + " " + xy[1].toFixed(1); }
  function seg(L, a, b) {
    if (Math.abs(a.v - b.v) < 0.5) return "L" + at(L, b);
    const w = Math.max(0, Math.min(EDGE_W, (b.u - a.u) / 2)), s0 = b.u - w;
    // level until the bend, then an S over its last EDGE_W px (a cubic from the thread's start bowed across the river)
    return "L" + at(L, { u: s0, v: a.v }) + "C" + at(L, { u: s0 + w / 2, v: a.v }) + " " + at(L, { u: s0 + w / 2, v: b.v }) + " " + at(L, b);
  }
  function threadD(R, L, th) {
    const hist = th.hist, n = hist.length;
    const pts = hist.map((h, i) => {
      const u = L.timeOf(h.t);
      const moving = i === n - 1 && n > 1 && th.k < 1;
      const v = moving
        ? lerp(L.crossOf(hist[i - 1].key, th.f), L.crossOf(h.key, th.f), th.k)
        : L.crossOf(h.key, th.f);
      return { u, v };
    });
    const E = L.timeOf(R.T1), vT = L.crossOf("trunk", 0.5);
    let d = "M" + at(L, pts[0]);
    for (let i = 1; i < n; i++) d += seg(L, pts[i - 1], pts[i]);
    const last = pts[n - 1];
    if (th.train) d += seg(L, last, { u: E, v: vT });
    else if (E > last.u) d += "L" + at(L, { u: E, v: last.v });
    return d;
  }

  /* ---- painting: bands, axis, trunk and edge are rebuilt; thread paths persist and only change their d ---- */
  function paint(R) {
    const L = R.L, S = R.S;
    if (!L || !S || L.W < 40) return;
    const E = L.timeOf(R.T1), T0u = L.timeOf(R.T0), vT = L.crossOf("trunk", 0.5);
    const cnt = typeof S.count === "function" ? S.count : () => 0;
    const landed = S.landed;
    const bands = R.gBands, labels = R.gLabels, lands = R.gLands;
    bands.replaceChildren();
    labels.replaceChildren();
    lands.replaceChildren();

    L.order.forEach((b, i) => {
      const band = L.bands.get(b.key);
      const name = b.stage === null ? "Trunk" : b.stage;
      const c = b.stage === null ? (landed ? landed.lanes : null) : cnt(b.stage);
      const cText = c === null ? "—" : fmtInt(c);
      const cls = "band" + (i % 2 ? " alt" : "") + (b.stage === null ? " tk" : " " + (STAGE_CLASS[b.stage] || "s-" + slug(b.stage)));
      if (L.desk) {
        bands.append(sv("rect", { x: 0, y: band.lo, width: L.W, height: band.size, class: cls }));
        if (i > 0) bands.append(sv("line", { x1: 0, x2: L.W, y1: band.lo, y2: band.lo, class: "sep" }));
        const dot = sv("circle", { cx: 16, cy: band.lo + 15, r: 3.5, class: "ldot " + (b.stage === null ? "tk" : STAGE_CLASS[b.stage] || "s-" + slug(b.stage)) });
        labels.append(dot, sv("text", { x: 26, y: band.lo + 19, class: "nm" }, name.toUpperCase()));
        labels.append(sv("text", { x: 12, y: band.lo + 42, class: "ct" }, cText));
        if (b.stage === null && band.size > 58) labels.append(sv("text", { x: 12, y: band.lo + 60, class: "sb" }, landed ? "landed 24 h" : "landings not sent"));
      } else {
        bands.append(sv("rect", { x: band.lo, y: 0, width: band.size, height: L.H, class: cls }));
        if (i > 0) bands.append(sv("line", { x1: band.lo, x2: band.lo, y1: 0, y2: L.H, class: "sep" }));
        labels.append(sv("text", { x: band.lo + band.size / 2, y: 24, class: "ct2", "text-anchor": "middle" }, cText));
        const g = sv("g", { transform: "translate(" + (band.lo + band.size / 2 + 4) + " " + (MOB_TOP - 10) + ") rotate(-90)" });
        g.append(sv("text", { x: 0, y: 0, class: "nm", "text-anchor": "start" }, name.toUpperCase()));
        labels.append(g);
      }
    });

    // axis: hour ticks, the present edge and its pill
    const pxPerHour = L.desk ? (L.W - DESK_LABEL - DESK_PAD) / Math.max(1, (R.T1 - R.T0) / HOUR) : (L.H - MOB_TOP) / Math.max(1, (R.T1 - R.T0) / HOUR);
    const every = pxPerHour >= 64 ? 1 : pxPerHour >= 32 ? 2 : 3;
    const hrs = [];
    for (let h = Math.ceil(R.T0 / HOUR) * HOUR; h <= R.T1; h += HOUR) {
      if (Math.round(h / HOUR) % every === 0) hrs.push(h);
    }
    hrs.forEach(h => {
      const p = L.timeOf(h);
      if (L.desk) {
        if (Math.abs(p - E) < 40) return;
        bands.append(sv("line", { x1: p, x2: p, y1: L.axisY, y2: L.axisY + 4, class: "axis" }));
        labels.append(sv("text", { x: p, y: L.axisY + 17, "text-anchor": "middle", class: "hr" }, hm(h)));
      } else {
        if (Math.abs(p - E) < 16) return;
        labels.append(sv("text", { x: L.G - 6, y: p + 4, "text-anchor": "end", class: "hr" }, hm(h)));
      }
    });
    if (L.desk) {
      bands.append(sv("line", { x1: T0u, x2: E, y1: L.axisY, y2: L.axisY, class: "axis" }));
      bands.append(sv("path", { d: "M" + at(L, { u: E, v: 0 }) + "L" + at(L, { u: E, v: L.axisY }), class: "edge" }));
      bands.append(sv("rect", { x: E - 26, y: L.axisY + 3, width: 52, height: 18, rx: 9, class: "pill" }));
      labels.append(sv("text", { x: E, y: L.axisY + 16, "text-anchor": "middle", class: "pilltxt" }, hm(R.T1)));
      paintStrip(R, L, labels, bands);
    } else {
      bands.append(sv("path", { d: "M" + at(L, { u: L.G, v: E }) + "L" + at(L, { u: L.W - MOB_PAD, v: E }), class: "edge" }));
    }
    const trunkD = "M" + at(L, { u: T0u, v: vT }) + "L" + at(L, { u: E, v: vT });
    bands.append(sv("path", { d: trunkD, class: "trunk-glow" }));
    bands.append(sv("path", { d: trunkD, class: "trunk" }));

    // landings: each leaves the band below the trunk LAND_LEAD before its merge and joins the trunk at its landing time
    if (landed && L.order.length > 1) {
      const from = L.order[1].key, fromCls = L.order[1].stage ? STAGE_CLASS[L.order[1].stage] || "s-" + slug(L.order[1].stage) : "";
      landed.landings.forEach(x => {
        const t = Date.parse(x.at);
        if (!(t >= R.T0 && t <= R.T1 + 60e3)) return;
        x.tasks.forEach((task, j) => {
          const f = frac(task + ":" + j), u1 = L.timeOf(t), u0 = Math.max(T0u, L.timeOf(t - LAND_LEAD)), v0 = L.crossOf(from, Math.min(0.35, f * 0.4));
          const w = (u1 - u0) * 0.55;
          const d = "M" + at(L, { u: Math.max(T0u, u0 - 60), v: v0 }) + "L" + at(L, { u: u0, v: v0 }) +
            "C" + at(L, { u: u0 + w, v: v0 }) + " " + at(L, { u: u1 - w * 0.4, v: vT }) + " " + at(L, { u: u1, v: vT });
          lands.append(sv("path", { d, class: "land " + fromCls }));
        });
        const xy = L.P(L.timeOf(t), vT);
        lands.append(sv("circle", { cx: xy[0], cy: xy[1], r: 3.6, class: "junc" }));
        lands.lastChild.append(sv("title", {}, hm(t) + " Z · " + x.tasks.join(", ")));
      });
    }
    if (S.trains.length) bands.append(sv("circle", { cx: L.P(E, vT)[0], cy: L.P(E, vT)[1], r: 4.5, class: "junc now" }));

    // threads: persistent paths, moved by their d; a crowded band draws finer threads so it reads as a weave
    const per = new Map();
    for (const th of R.threads.values()) per.set(th.stage, (per.get(th.stage) || 0) + 1);
    for (const th of R.threads.values()) {
      if (!th.el) { th.el = sv("path", { class: "th", fill: "none" }); R.gThreads.append(th.el); }
      const band = L.bands.get("stage:" + th.stage);
      const gap = band ? (band.size - 24) / Math.max(1, per.get(th.stage) || 1) : 2;
      th.el.setAttribute("stroke-width", clamp(gap * 0.8, 0.55, 1.5).toFixed(2));
      th.el.setAttribute("d", threadD(R, L, th));
      th.el.setAttribute("class", "th " + (STAGE_CLASS[th.stage] || "s-" + slug(th.stage)));
      th.el.setAttribute("opacity", String(th.fade == null ? 1 : th.fade));
    }
  }

  /* the strip under the axis: the lanes landed in each hour of the river's span, from the ledger's landing times */
  function paintStrip(R, L, labels, bands) {
    const top = L.stripY, h = L.H - top - 8;
    if (h < 24) return;
    labels.append(sv("text", { x: 12, y: top + 16, class: "nm" }, "LANDED / HOUR"));
    const landed = R.S.landed;
    if (!landed) {
      labels.append(sv("text", { x: 12, y: top + 34, class: "sb" }, "landings not sent"));
      return;
    }
    const per = new Map();
    landed.landings.forEach(x => {
      const t = Date.parse(x.at);
      if (t >= R.T0 && t <= R.T1 + 60e3) per.set(Math.floor(t / HOUR), (per.get(Math.floor(t / HOUR)) || 0) + x.tasks.length);
    });
    const max = Math.max(1, ...per.values());
    labels.append(sv("text", { x: 12, y: top + 34, class: "sb" }, fmtInt(landed.lanes) + " in 24 h · peak " + fmtInt(max) + "/h"));
    bands.append(sv("line", { x1: L.timeOf(R.T0), x2: L.timeOf(R.T1), y1: top + h, y2: top + h, class: "axis" }));
    // no landing inside the river's span: say so, with the last landing, instead of a row of empty hour ticks
    if (!per.size) {
      const last = landed.landings.length ? landed.landings[landed.landings.length - 1] : null;
      const hrs = Math.max(1, Math.round((R.T1 - R.T0) / HOUR));
      labels.append(sv("text", { x: L.timeOf(R.T0), y: top + h - 10, class: "sb" },
        "no lane landed in the last " + hrs + " h" + (last ? " · last landing " + window.SampoPages.fmt.hhmm(last.at) + " UTC" : "")));
      return;
    }
    for (let hr = Math.floor(R.T0 / HOUR); hr * HOUR <= R.T1; hr++) {
      const n = per.get(hr) || 0;
      const x0 = L.timeOf(Math.max(R.T0, hr * HOUR)), x1 = L.timeOf(Math.min(R.T1, (hr + 1) * HOUR));
      if (x1 - x0 < 2) continue;
      // the peak hour fills the strip under its value; every bar carries its count above it
      const bh = n ? Math.max(3, (n / max) * (h - 22)) : 1;
      bands.append(sv("rect", { x: x0 + 1, y: top + h - bh, width: Math.max(1, x1 - x0 - 2), height: bh, rx: 1.5, class: n ? "hbar" : "hbar z" }));
      if (n) labels.append(sv("text", { x: (x0 + x1) / 2, y: top + h - bh - 5, class: "sb", "text-anchor": "middle" }, fmtInt(n)));
    }
  }

  /* ---- the rail: landed, spend against the cap, the week, the focus task; a feed no machine sent says so ---- */
  function buildRail(R) {
    const n = (R.n = {});
    const rail = el("aside", "pg-rail");
    const panel = (title, cls) => { const s = el("section", "pan " + cls); s.append(el("h3", "", title)); rail.append(s); return s; };

    let s = panel("Landed, 24 h", "p-land");
    n.landed = el("div", "big");
    n.landedSub = el("p", "sub");
    n.lands = el("ol", "rows");
    s.append(n.landed, n.landedSub, n.lands);

    s = panel("Spend today", "p-spend");
    const sh = el("div", "bigline");
    n.spend = el("span", "big");
    n.spendOf = el("span", "of");
    sh.append(n.spend, n.spendOf);
    n.hours = el("div", "hbars");
    n.spendSub = el("p", "sub");
    s.append(sh, n.hours, n.spendSub);

    s = panel("Week allowance", "p-allow");
    n.allow = el("div", "big", "—");
    n.meter = el("div", "meter");
    n.meterFill = el("i");
    n.meterMark = el("b");
    n.meter.append(n.meterFill, n.meterMark);
    n.allowSub = el("p", "sub");
    s.append(n.allow, n.meter, n.allowSub);

    s = panel("In focus", "p-focus");
    n.focusId = el("p", "fid", "—");
    n.focusTitle = el("p", "ftitle");
    n.focusSub = el("p", "sub");
    s.append(n.focusId, n.focusTitle, n.focusSub);

    n.missing = el("p", "legend-missing");
    rail.append(n.missing);
    return rail;
  }

  function railUpdate(R, S) {
    const n = R.n, F = window.SampoPages.fmt;
    const L = S.landed;
    setNum(R, "landed", n.landed, L ? L.lanes : null, fmtInt);
    n.landedSub.textContent = L ? F.landedLine(L) : missingFor(S, "landed");
    const lastRows = L ? L.landings.slice(-3).reverse().map(x => {
      const li = el("li");
      li.append(el("time", "", F.hhmm(x.at)), el("span", "", x.tasks[0] + (x.tasks.length > 1 ? " +" + (x.tasks.length - 1) : "")));
      return li;
    }) : [];
    // no landing in the window is a real empty room: it names the snapshot time the clock shows
    if (L && !L.landings.length) lastRows.push(el("li", "none", "No lane landed in the last 24 h, as of " + hm(R.T1) + " Z."));
    n.lands.replaceChildren(...lastRows);

    const D = S.spendDay, sp = F.spend(D);
    setNum(R, "spend", n.spend, D ? D.usd : null, usd);
    n.spendOf.textContent = D && D.cap ? "of " + usd(D.cap).replace(/\.00$/, "") : "";
    if (D) {
      const k0 = Math.max(0, D.hourly.length - 16), hrs = D.hourly.slice(k0), max = Math.max(0.01, ...hrs);
      n.hours.replaceChildren(...hrs.map((v, i) => {
        const b = el("i");
        b.style.height = Math.max(4, (v / max) * 100).toFixed(1) + "%";
        b.title = (F.hourOf(D, k0 + i) ? F.hourOf(D, k0 + i) + ":00 · " : "") + usd(v);
        return b;
      }));
      n.spendSub.textContent = "Hourly, last 16 h · " + sp.line;
    } else {
      n.hours.replaceChildren();
      n.spendSub.textContent = missingFor(S, "spendday");
    }

    const A = S.allowance, wk = F.week(A);
    setNum(R, "allow", n.allow, A ? A.used : null, v => Math.round(v) + "%");
    n.meter.hidden = !A;
    if (A) {
      n.meterFill.style.width = Math.min(100, A.used).toFixed(1) + "%";
      n.meterMark.style.left = (A.gone !== null ? Math.min(100, A.gone * 100) : 0).toFixed(1) + "%";
      n.meterMark.title = "share of the week gone";
      n.allowSub.textContent = wk.line;
    } else n.allowSub.textContent = missingFor(S, "allowance");

    const fo = S.focus;
    n.focusId.textContent = fo ? fo.id : "—";
    n.focusTitle.textContent = fo ? fo.title : "";
    n.focusTitle.hidden = !fo;
    const g = S.guard;
    n.focusSub.textContent = fo ? cap(F.focusLine(fo)) + (g ? " · guard " + fmtInt(g.allowed) + " allowed, " + fmtInt(g.refused) + " refused" : "")
      : missingFor(S, "focus");

    const miss = (S.missing || []).map(m => m.split(":")[0]).filter(k => k !== "events").join(", ");
    n.missing.textContent = miss ? "Not sent by the hub: " + miss + "." : "";
    n.missing.hidden = !miss;
  }

  /* ---- lifecycle ---- */
  function mount(root, ctx) {
    if (inst) unmount();
    const R = {
      root, cx: ctx || {}, reduced: !!(ctx && ctx.reduced), dead: false, raf: 0, anims: new Map(), threads: new Map(),
      nums: new Map(), S: null, L: null, T0: 0, T1: Date.now(), stages: [], seeded: false, timer: 0, ro: null,
    };
    inst = R;
    root.classList.add("pg-braid");
    const head = el("header", "pg-head");
    const titles = el("div", "pg-titles");
    R.h2 = el("h2", "", "No lanes reported");
    R.sub = el("p", "pg-sub");
    titles.append(R.h2, R.sub);
    R.clock = el("p", "pg-clock", hm(R.T1) + " Z");
    head.append(titles, R.clock);
    const body = el("div", "pg-body");
    R.river = el("div", "pg-river");
    R.svg = sv("svg", { class: "pg-rv", role: "img", "aria-label": "Lanes as threads over the last hours, by stage, with the trunk on top" });
    R.gBands = sv("g", { class: "g-bands" });
    R.gThreads = sv("g", { class: "g-threads" });
    R.gLands = sv("g", { class: "g-lands" });
    R.gLabels = sv("g", { class: "g-labels" });
    R.svg.append(R.gBands, R.gThreads, R.gLands, R.gLabels);
    R.river.append(R.svg);
    body.append(R.river, buildRail(R));
    R.legend = el("p", "pg-legend", LEGEND_SHORT);
    R.legend.title = LEGEND;  // the full reading is a hover; the caption stays one line
    root.replaceChildren(head, body, R.legend);
    if (typeof ResizeObserver !== "undefined") {
      R.ro = new ResizeObserver(() => { if (R.S && !R.dead) { setLayout(R); paint(R); } });
      R.ro.observe(R.river);
    }
    R.timer = setInterval(() => {
      if (R.dead) return;
      R.T1 = Date.now();
      R.clock.textContent = hm(R.T1) + " Z";
      if (R.S) paint(R);
    }, 30000);
  }

  function update(state, prev, cx) {
    const R = inst;
    if (!R || R.dead || !state) return;
    R.cx = cx || R.cx;
    R.reduced = !!(cx && cx.reduced);
    const first = !R.seeded;
    R.seeded = true;
    R.S = {
      ...state,
      trains: Array.isArray(state.trains) ? state.trains : [],
      machines: Array.isArray(state.machines) ? state.machines : [],
      missing: Array.isArray(state.missing) ? state.missing : [],
    };
    const S = R.S;
    // the bands are the stages that hold a lane, in the hub's ladder order
    const cntOf = typeof state.count === "function" ? state.count : () => 0;
    // every stage a lane is in (the hero's list stops at 12, so a lane in a 13th would have no band)
    const named = (Array.isArray(state.stages) ? state.stages : []).concat((Array.isArray(state.allLanes) ? state.allLanes : []).map(l => l.stage));
    R.stages = [...new Set(named)].filter(s => typeof s === "string" && s && cntOf(s) > 0)
      .map((s, i) => [s, i]).sort((a, b) => rank(a[0]) - rank(b[0]) || a[1] - b[1]).map(x => x[0]);
    const t = Date.now();
    R.T1 = t;
    const src = Array.isArray(state.allLanes) ? state.allLanes : (Array.isArray(state.lanes) ? state.lanes : []);
    const lanes = src.filter(l => l && typeof l === "object" && str(l.task) && str(l.stage)).slice(0, MAX_THREADS);
    R.notDrawn = Math.max(0, src.length - lanes.length);
    const ats = lanes.filter(l => isNum(l.at)).map(l => l.at);
    R.T0 = Math.max(t - MAX_SPAN, Math.min(t - MIN_SPAN, ...ats));

    // threads: a new lane starts at its start time; a lane whose stage moved gets a new step where this frame saw it
    const seen = new Set();
    for (const l of lanes) {
      // two projects can each have a T-1: a thread is a project's lane, and a lane listed twice is drawn once
      const id = (str(l.project) ? str(l.project) + "/" : "") + str(l.task), stage = str(l.stage).toLowerCase(), key = "stage:" + stage;
      if (seen.has(id)) continue;
      seen.add(id);
      let th = R.threads.get(id);
      if (!th) {
        const start = isNum(l.at) ? Math.min(l.at, t) : R.T0;
        th = { id, f: frac(id), hist: [{ t: start, key }], k: 1, fade: first ? 1 : 0, stage, train: !!l.train, el: null };
        R.threads.set(id, th);
        if (!first) run(R, R.reduced ? 300 : 600, k => { th.fade = k; }, "f:" + id);
      } else {
        const last = th.hist[th.hist.length - 1];
        if (last.key !== key) {
          th.hist.push({ t, key });
          th.k = 0;
          if (R.reduced) th.k = 1;
          else run(R, TWEEN, k => { th.k = k; }, "th:" + id);
        }
        th.stage = stage;
        th.train = !!l.train;
      }
    }
    for (const [id, th] of R.threads) {
      if (seen.has(id)) continue;
      if (th.el) th.el.remove();
      R.threads.delete(id);
      R.anims.delete("th:" + id);
      R.anims.delete("f:" + id);
    }

    // each stage's threads sit evenly across its band, oldest on top, so a band reads as a weave, not a scatter
    const byStage = new Map();
    for (const th of R.threads.values()) {
      if (!byStage.has(th.stage)) byStage.set(th.stage, []);
      byStage.get(th.stage).push(th);
    }
    for (const list of byStage.values()) {
      list.sort((a, b) => a.hist[0].t - b.hist[0].t || (a.id < b.id ? -1 : 1));
      list.forEach((th, i) => { th.f = (i + 0.5) / list.length; });
    }

    setLayout(R);
    const total = fmtInt(S.laneTotal || 0);
    R.h2.textContent = S.laneTotal
      ? "Lanes braid into the trunk"
      : "No lanes reported";
    const hours = Math.round((R.T1 - R.T0) / HOUR);
    R.sub.textContent = "Last " + hours + " " + plural(hours, "hour", "hours") + " · " + total + " lanes" +
      (S.landed ? " · " + fmtInt(S.landed.count) + " landings in 24 h" : "") +
      " · " + (S.machineCount ? fmtInt(S.onlineCount) + " of " + fmtInt(S.machineCount) + " " + plural(S.machineCount, "machine", "machines") + " online" : "no machine reported") +
      (R.notDrawn ? " · " + fmtInt(R.notDrawn) + " lanes not drawn" : "");
    R.clock.textContent = hm(t) + " Z";
    railUpdate(R, S);
    R.legend.textContent = LEGEND_SHORT;
    R.legend.title = LEGEND;
    paint(R);
  }

  function theme(ctx) {
    if (inst) inst.cx = ctx || inst.cx;
  }

  function unmount() {
    const R = inst;
    if (!R) return;
    R.dead = true;
    if (R.raf) cancelAnimationFrame(R.raf);
    R.raf = 0;
    clearInterval(R.timer);
    if (R.ro) R.ro.disconnect();
    R.anims.clear();
    R.threads.clear();
    R.root.classList.remove("pg-braid", "col");
    R.root.replaceChildren();
    inst = null;
  }

  window.SampoPages.register({
    id: "braid",
    name: "Braid",
    blurb: "Lanes braid into the trunk: stage bands, threads from their start, trains into the trunk, spend and machines.",
    mount, update, theme, unmount,
  });
})();
