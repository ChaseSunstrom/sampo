/* hero.js: the Overview hero. Each look draws its own mechanism from the hub's real lanes, trains and spend (T-12696).
   One adapter turns the hub's machines and usage rows into stages, lanes, trains and spend; nine renderers draw them.
   A field the hub did not send leaves its mark out: nothing is invented. Nodes only (no markup strings), colours from
   CSS classes and the --fx-* tokens, so the page's CSP holds. */
(function () {
  "use strict";
  const NS = "http://www.w3.org/2000/svg";
  const ORDER = ["blocked", "parked", "building", "review", "verify", "in train", "landing"];
  const HOURS = 8 * 3600e3;
  const MAX_LANES = 120;  // a hero past this draws the first ones and says how many it left out
  const CHIPS_PER_STAGE = 8;  // the glass strip names this many lanes per stage, then counts the rest
  const MAX_STAGES = 12;  // the pipes' chambers need a width: past this many stages the rest get no chamber (their lanes still count)
  const str = v => (typeof v === "string" && v.trim() ? v.trim() : "");
  const when = v => (typeof v === "number" ? (v > 1e12 ? v : v * 1000) : Date.parse(str(v)));  // epoch seconds or an ISO stamp, in ms; else NaN
  const num = v => {
    const n = typeof v === "string" && v.trim() !== "" ? Number(v) : v;
    return typeof n === "number" && Number.isFinite(n) ? n : null;
  };
  const slug = s => s.replace(/[^a-z0-9]+/gi, "-").toLowerCase();
  const cap = s => s.replace(/^./, c => c.toUpperCase());
  const money = n => n.toFixed(2);
  const plural = (n, a, b) => (n === 1 ? a : b);

  /* What a machine names a stage is its own word. The page tells MAX_NAMED of them apart, the ones that hold the most lanes,
     and counts the rest as "other": every look costs time for each stage, so a report full of invented ones must not stop it.
     lanesOf(m) gives a machine's lanes; the answer turns a stage into the name it is drawn under. */
  const MAX_NAMED = 24;
  function stageNames(ms, lanesOf) {
    const n = new Map();
    ms.forEach(m => lanesOf(m).forEach(l => {
      const s = l && typeof l === "object" ? str(l.stage).toLowerCase() : "";
      if (s) n.set(s, (n.get(s) || 0) + 1);
    }));
    if (n.size <= MAX_NAMED) return s => s;
    const kept = new Set([...n].sort((a, b) => b[1] - a[1]).slice(0, MAX_NAMED - 1).map(x => x[0]));
    return s => (kept.has(s) ? s : "other");
  }

  /* ---- the adapter: hub payloads in, the one shape every look draws from ---- */
  function adapt(machines, usage) {
    const ms = (Array.isArray(machines) ? machines : []).filter(m => m && typeof m === "object");
    const lanes = [], trains = new Map(), counts = new Map();
    // The hub sends each train once, at the top of the report ({id, state, started}); a lane carries only its train's id.
    // No field carries gates yet, so a train's gate marks stay out (gates: null).
    ms.forEach(m => {
      const tops = Array.isArray(m.trains) ? m.trains : [];
      tops.forEach(t => {
        const id = t && typeof t === "object" ? str(t.id) : "";
        if (id) trains.set(id, { id, state: str(t.state), gates: null });
      });
    });
    const lanesOf = m => (Array.isArray(m.lanes) ? m.lanes : []);
    const named = stageNames(ms, lanesOf);
    ms.forEach(m => {
      lanesOf(m).forEach(l => {
        if (!l || typeof l !== "object") return;
        const task = str(l.task), stage = named(str(l.stage).toLowerCase());
        if (!task || !stage) return;  // no task or no stage: no mark
        const t = l.train && typeof l.train === "object" ? l.train : null, tid = t ? str(t.id) : "";
        lanes.push({ task, stage, step: str(l.step), model: str(l.model), machine: str(m.name), at: when(l.started), train: tid });
        counts.set(stage, (counts.get(stage) || 0) + 1);
        if (tid && !trains.has(tid)) trains.set(tid, { id: tid, state: "", gates: null });
      });
    });
    const stages = ORDER.concat([...counts.keys()].filter(s => !ORDER.includes(s))).slice(0, MAX_STAGES);
    // The counts and the stage totals come from every lane; only the marks drawn are capped at the first MAX_LANES.
    const more = Math.max(0, lanes.length - MAX_LANES);
    const drawn = lanes.slice(0, MAX_LANES);
    drawn.sort((a, b) => stages.indexOf(a.stage) - stages.indexOf(b.stage));
    const rows = (Array.isArray(usage) ? usage : []).map(r => ({ r, c: r && typeof r === "object" ? num(r.cost_usd) : null })).filter(x => x.c !== null);
    let spend = null;
    if (rows.length) {
      const by = new Map();
      // /usage rolls up by project, provider and account: no row has a model, so the breakdown is by provider.
      rows.forEach(({ r, c }) => { const k = str(r.provider) || "unlabelled"; by.set(k, (by.get(k) || 0) + c); });
      const models = [...by].map(([name, cost]) => ({ name, cost })).sort((a, b) => b.cost - a.cost);
      // the hub's rollup has no time column, so there is no series to draw a sparkline from: the total and the split are what it sends.
      spend = { total: rows.reduce((n, x) => n + x.c, 0), models: models.slice(0, 6) };
    }
    const mach = ms.map(m => ({ name: str(m.name), online: !!m.online }));
    return { stages, lanes: drawn, total: lanes.length, more, trains: [...trains.values()], spend, machines: mach,
             count: s => counts.get(s) || 0, of: s => drawn.filter(l => l.stage === s) };
  }

  /* ---- drawing helpers ---- */
  const S = (tag, a, ...kids) => {
    const e = document.createElementNS(NS, tag);
    for (const k in a || {}) {
      let v = a[k];
      if (v === null || v === undefined || v === false) continue;
      if (typeof v === "number" && !Number.isFinite(v)) v = 0;
      e.setAttribute(k, String(v));
    }
    kids.flat().forEach(c => { if (c !== null && c !== undefined && c !== false) e.append(c instanceof Node ? c : document.createTextNode(String(c))); });
    return e;
  };
  const T = (x, y, text, cls, anchor) => S("text", { x, y, class: "hx-t " + (cls || ""), "text-anchor": anchor }, text);
  const colX = (i, n, W, pad) => pad + (i + 0.5) * (W - 2 * pad) / Math.max(1, n);
  const mk = (l, x, y, r, label) => S("g", { class: "hx-mk s-" + slug(l.stage), "data-lane": l.task, transform: `translate(${x} ${y})`, role: "img", "aria-label": `${l.task}, ${l.stage}` },
    S("circle", { r }), label ? T(r + 4, 3.5, l.task, "hx-sm") : null);
  const gatesBar = (t, x, y, w, h) => t.gates && S("g", { class: "hx-gates", "data-gates": `${t.gates.done}/${t.gates.total}`, transform: `translate(${x} ${y})` },
    S("rect", { class: "hx-track", width: w, height: h, rx: h / 2 }),
    S("rect", { class: "hx-fill", width: w * t.gates.done / t.gates.total, height: h, rx: h / 2 }),
    T(w + 6, h, `${t.gates.done}/${t.gates.total}`, "hx-sm"));
  const trainTag = (t, x, y, w) => S("g", { class: "hx-train s-in-train", "data-train": t.id, transform: `translate(${x} ${y})` },
    T(0, 0, t.state ? `${t.id} · ${t.state}` : t.id, "hx-sm"), gatesBar(t, 0, 5, w, 6));
  const trainRow = (D, x, y, maxW, step) => D.trains.slice(0, Math.max(1, Math.floor(maxW / step))).map((t, i) => trainTag(t, x + i * step, y, step - 70));
  const spendMark = (D, x, y, w, h, vert) => {
    if (!D.spend) return null;
    const tot = D.spend.total, g = S("g", { class: "hx-spend", "data-spend": money(tot), transform: `translate(${x} ${y})` },
      S("rect", { class: "hx-track", width: w, height: h, rx: 3 }));
    let o = 0;
    D.spend.models.forEach((m, i) => {
      const len = (vert ? h : w) * (tot > 0 ? Math.max(0, Math.min(1, m.cost / tot)) : 0);
      g.append(S("rect", vert ? { class: "hx-seg c" + (i % 4), x: 0, y: h - o - len, width: w, height: len } : { class: "hx-seg c" + (i % 4), x: o, y: 0, width: len, height: h }));
      o += len;
    });
    g.append(vert ? T(w / 2, h + 14, `$${money(tot)}`, "hx-n", "middle") : T(w + 8, h - 1, `$${money(tot)}`, "hx-n"));
    return g;
  };
  const wide = W => W > 600;

  /* ---- the nine mechanisms: each returns {h, nodes} for a viewBox of width W ---- */
  const DRAW = {};

  // braid: lane threads over the last eight hours; stage is the ladder of bands; trains braid into the trunk line
  DRAW.braid = (D, W) => {
    const ht = wide(W) ? 380 : 420, pad = 24, lx = 84, rx = W - pad, n = D.stages.length, top = 26, bot = ht - 100, ty = ht - 70, out = [];
    const y = i => top + (n > 1 ? i * (bot - top) / (n - 1) : 0);
    const idx = s => D.stages.indexOf(s), bi = Math.max(0, idx("building"));
    D.stages.forEach((s, i) => out.push(S("line", { class: "hx-band", x1: pad, x2: rx, y1: y(i), y2: y(i) }), T(pad, y(i) - 4, `${cap(s)} ${D.count(s)}`, "hx-sm hx-lbl")));
    out.push(S("line", { class: "hx-trunk", x1: pad, x2: rx, y1: ty, y2: ty }), T(rx, ty - 6, "Trunk", "hx-sm", "end"));
    const rank = new Map(), head = new Map(), now = Date.now();
    D.lanes.forEach(l => {
      const k = rank.get(l.stage) || 0;
      rank.set(l.stage, k + 1);
      // ponytail: marks past the left edge stop at the lane label column and overlap there; a stage this crowded (25+ lanes on a phone) needs a wrap or a "+N" chip to be fully legible
      const xh = Math.max(lx, rx - 14 - k * 16), yh = y(idx(l.stage));
      // a lane with no usable start time has no elapsed age to draw: its thread gets no tail, not an invented eight hours
      const x0 = Number.isFinite(l.at) ? Math.min(xh - 24, lx + (1 - Math.min(HOURS, Math.max(0, now - l.at)) / HOURS) * (rx - 40 - lx) * 0.6) : xh - 24, mid = (x0 + xh) / 2;
      head.set(l.task, [xh, yh]);
      out.push(S("path", { class: "hx-thread s-" + slug(l.stage), d: `M${x0} ${y(bi)} C${mid} ${y(bi)} ${mid} ${yh} ${xh} ${yh}` }));
    });
    const tx = new Map(D.trains.map((t, i) => [t.id, lx + i * 150]));
    D.lanes.forEach(l => {
      if (!l.train || !tx.has(l.train)) return;
      const [xh, yh] = head.get(l.task), x1 = tx.get(l.train) + 10;
      out.push(S("path", { class: "hx-thread hx-braid-in s-in-train", d: `M${xh} ${yh} C${xh} ${yh + 40} ${x1} ${ty - 40} ${x1} ${ty}` }));
    });
    D.lanes.forEach(l => out.push(mk(l, head.get(l.task)[0], head.get(l.task)[1], 6)));
    out.push(...trainRow(D, lx, ty + 22, W - lx - pad, wide(W) ? 150 : 124), spendMark(D, pad, ht - 22, 200, 8));
    return { h: ht, nodes: out };
  };

  // current: stage tanks whose level is the lane count, a trunk basin that ripples, spend as a stacked tank
  DRAW.tanks = (D, W) => {
    const ht = wide(W) ? 380 : 420, pad = 24, n = D.stages.length, cw = Math.min(86, (W - 2 * pad) / n - 8), top = 30, th = ht - 150, base = top + th, out = [];
    const mx = Math.max(1, ...D.stages.map(s => D.count(s)));
    D.stages.forEach((s, i) => {
      const cx = colX(i, n, W, pad), c = D.count(s), wl = th * 0.92 * c / mx;
      out.push(S("rect", { class: "hx-tank", x: cx - cw / 2, y: top, width: cw, height: th, rx: 8 }));
      if (wl > 0) out.push(S("rect", { class: "hx-water s-" + slug(s), x: cx - cw / 2 + 2, y: base - wl - 2, width: cw - 4, height: wl, rx: 6 }));
      D.of(s).forEach((l, k) => out.push(mk(l, cx - 14 + (k % 3) * 14, base - 12 - Math.min(Math.floor(k / 3), Math.floor(th / 16) - 1) * 16, 5.5)));
      out.push(T(cx, base + 16, cap(s), "hx-sm", "middle"), T(cx, base + 32, String(c), "hx-n", "middle"));
    });
    out.push(S("rect", { class: "hx-basin", x: pad, y: ht - 78, width: W - 2 * pad, height: 40, rx: 20 }));
    [0.2, 0.5, 0.8].forEach((f, i) => out.push(S("ellipse", { class: "hx-ripple r" + i, cx: pad + f * (W - 2 * pad), cy: ht - 47, rx: 40, ry: 4 })));
    out.push(T(W - pad - 12, ht - 54, "Trunk", "hx-sm", "end"), ...trainRow(D, pad + 14, ht - 62, W - 2 * pad - 80, wide(W) ? 150 : 124), spendMark(D, pad, ht - 24, 220, 9));
    return { h: ht, nodes: out };
  };

  // flow: stage basins of dots joined by ribbons, the landing pouring into the trunk pool
  DRAW.basins = (D, W) => {
    const ht = wide(W) ? 380 : 420, pad = 24, n = D.stages.length, out = [], mx = Math.max(1, ...D.stages.map(s => D.count(s)));
    const rxx = (W - 2 * pad) / n / 2 - 4;
    const P = D.stages.map((s, i) => ({ x: colX(i, n, W, pad), y: 115 + 34 * Math.sin(i * 1.2), ry: 30 + 28 * D.count(s) / mx }));
    D.stages.forEach((s, i) => {
      if (i + 1 < n) {
        const a = P[i], b = P[i + 1], mid = (a.x + b.x) / 2;
        out.push(S("path", { class: "hx-ribbon s-" + slug(s), d: `M${a.x} ${a.y} C${mid} ${a.y} ${mid} ${b.y} ${b.x} ${b.y}`, "stroke-width": 3 + 10 * D.count(s) / mx }));
      }
    });
    const last = P[n - 1];
    const px = last.x + Math.max(rxx * 0.72, 24);  // beside the label under the basin
    out.push(S("path", { class: "hx-ribbon s-landing", d: `M${px} ${last.y + last.ry * 0.68} C${px} ${ht - 130} ${px} ${ht - 110} ${px} ${ht - 86}`, "stroke-width": 7 }));
    D.stages.forEach((s, i) => {
      const p = P[i];
      out.push(S("ellipse", { class: "hx-basin s-" + slug(s), cx: p.x, cy: p.y, rx: rxx, ry: p.ry }));
      D.of(s).forEach((l, k) => {
        const r = Math.min(7 * Math.sqrt(k + 1), rxx - 8);
        out.push(mk(l, p.x + r * Math.cos(k * 2.4), p.y + Math.min(r * 0.7, p.ry - 8) * Math.sin(k * 2.4), 5));
      });
      out.push(T(p.x, p.y + p.ry + 14, cap(s), "hx-sm", "middle"), T(p.x, p.y + p.ry + 28, String(D.count(s)), "hx-n", "middle"));
    });
    out.push(S("rect", { class: "hx-pool", x: pad, y: ht - 84, width: W - 2 * pad, height: 38, rx: 19 }), T(W - pad - 12, ht - 60, "Trunk", "hx-sm", "end"),
             ...trainRow(D, pad + 14, ht - 62, W - 2 * pad - 80, wide(W) ? 150 : 124), spendMark(D, pad, ht - 26, 220, 9));
    return { h: ht, nodes: out };
  };

  // night-floor: a floor plan, rooms are stages, lamp pools grow with lanes, the trunk dock flashes
  DRAW.floor = (D, W) => {
    const pad = 24, gap = 10, cols = 4, n = D.stages.length, rows = Math.ceil(n / cols), rw = (W - 2 * pad - (cols - 1) * gap) / cols, rh = 104, out = [];
    D.stages.forEach((s, i) => {
      const rx = pad + (i % cols) * (rw + gap), ry = 30 + Math.floor(i / cols) * (rh + gap), c = D.count(s), r1 = Math.min(46, 12 + 8 * c);
      out.push(S("rect", { class: "hx-room s-" + slug(s), x: rx, y: ry, width: rw, height: rh, rx: 4 }),
               S("circle", { class: "hx-lamp", cx: rx + rw / 2, cy: ry + rh / 2 + 10, r: c ? r1 : 0 }),
               S("circle", { class: "hx-lamp in", cx: rx + rw / 2, cy: ry + rh / 2 + 10, r: c ? r1 * 0.55 : 0 }),
               T(rx + 8, ry + 16, cap(s), "hx-sm"), T(rx + rw - 8, ry + 16, String(c), "hx-n", "end"));
      const m = Math.max(1, Math.floor((rw - 20) / 18));
      D.of(s).forEach((l, k) => out.push(mk(l, rx + 14 + (k % m) * 18, Math.min(ry + 36 + Math.floor(k / m) * 18, ry + rh - 10), 6)));
    });
    const y0 = 30 + rows * (rh + gap) + 4;
    out.push(S("rect", { class: "hx-dock", x: pad, y: y0, width: W - 2 * pad, height: 56, rx: 4 }), T(pad + 10, y0 + 15, "Trunk dock", "hx-sm"),
             ...trainRow(D, pad + 10, y0 + 36, W - 2 * pad - 20, wide(W) ? 150 : 124), spendMark(D, pad, y0 + 76, 220, 9));
    return { h: y0 + 96, nodes: out };
  };

  // orrery: a ring per stage, a bead per lane, the trunk as the core; the legend carries trains and spend
  DRAW.rings = (D, W) => {
    const R = wide(W) ? 164 : 176, cx = wide(W) ? R + 90 : W / 2, cy = R + 24, core = 32, n = D.stages.length, out = [];
    const rr = i => core + 20 + i * ((R - core - 20) / Math.max(1, n - 1));
    D.stages.forEach((s, i) => out.push(S("circle", { class: "hx-ring s-" + slug(s), cx, cy, r: rr(i) })));
    out.push(S("circle", { class: "hx-core", cx, cy, r: core }), T(cx, cy + 4, "Trunk", "hx-core-t", "middle"));
    D.stages.forEach((s, i) => D.of(s).forEach((l, k, a) => {
      const ang = (k / a.length) * 2 * Math.PI + i * 0.55 - Math.PI / 2;
      out.push(mk(l, cx + rr(i) * Math.cos(ang), cy + rr(i) * Math.sin(ang), 6));
    }));
    const lx = wide(W) ? cx + R + 90 : 24, ly = wide(W) ? cy - n * 9 : 2 * R + 60;
    D.stages.forEach((s, i) => out.push(S("circle", { class: "hx-key s-" + slug(s), cx: lx, cy: ly + i * 18, r: 5 }), T(lx + 12, ly + i * 18 + 4, `${cap(s)} ${D.count(s)}`, "hx-sm")));
    const tx = wide(W) ? lx + 180 : lx;
    let y = wide(W) ? ly + 4 : ly + n * 18 + 18;
    D.trains.forEach((t, i) => out.push(trainTag(t, tx, y + i * 28, 100)));
    y += D.trains.length * 28 + 6;
    out.push(spendMark(D, tx, y, 160, 9));
    return { h: Math.max(2 * R + 60, y + 30), nodes: out };
  };

  // pneumatic: chambers with occupancy dials joined by pipes, capsules for lanes, a jammed blocked chamber, a deferred reservoir, a trunk vault, a spend gauge
  DRAW.pipes = (D, W) => {
    const pad = 24, gap = wide(W) ? 18 : 10, n = D.stages.length, cw = (W - 2 * pad - (n - 1) * gap) / n, top = 62, ch = 180, out = [];
    const total = Math.max(1, D.total);
    D.stages.forEach((s, i) => {
      const x = pad + i * (cw + gap), cx = x + cw / 2, c = D.count(s), cls = s === "blocked" ? " jam" : (s === "parked" ? " reservoir" : "");
      out.push(S("rect", { class: "hx-chamber s-" + slug(s) + cls, x, y: top, width: cw, height: ch, rx: s === "parked" ? Math.min(cw / 2, 22) : 8 }));
      if (i + 1 < n) out.push(S("line", { class: "hx-pipe", x1: x + cw, x2: x + cw + gap, y1: top + ch / 2, y2: top + ch / 2 }));
      out.push(S("circle", { class: "hx-dial-track", cx, cy: top - 26, r: 13 }),
               S("circle", { class: "hx-dial s-" + slug(s), cx, cy: top - 26, r: 13, pathLength: 100, "stroke-dasharray": `${100 * c / total} 100`, transform: `rotate(-90 ${cx} ${top - 26})` }),
               T(cx, top - 22, String(c), "hx-sm", "middle"), T(cx, top + ch + 16, cap(s), "hx-sm", "middle"));
      D.of(s).forEach((l, k) => out.push(S("g", { class: "hx-cap s-" + slug(s), "data-lane": l.task, transform: `translate(${x + 6} ${Math.max(top + 6, top + ch - 22 - k * 18)})`, role: "img", "aria-label": `${l.task}, ${l.stage}` },
        S("rect", { width: cw - 12, height: 14, rx: 7 }), wide(W) ? T((cw - 12) / 2, 10.5, l.task, "hx-cap-t", "middle") : null)));
    });
    const vy = top + ch + 30, vw = W - 2 * pad;
    out.push(S("rect", { class: "hx-vault", x: pad, y: vy, width: vw, height: 50, rx: 8 }), T(pad + 12, vy + 16, "Trunk vault", "hx-sm"),
             ...trainRow(D, pad + 12, vy + 36, vw - 24, wide(W) ? 150 : 124));
    let h = vy + 70;
    if (D.spend) {
      const gx = wide(W) ? W - pad - 56 : W / 2, gy = vy + 106;
      const arc = `M${gx - 40} ${gy} A40 40 0 0 1 ${gx + 40} ${gy}`, tot = D.spend.total;
      let at = 0;
      out.push(S("path", { class: "hx-gauge", d: arc }));
      D.spend.models.forEach((m, i) => {
        const share = tot > 0 ? 100 * Math.max(0, Math.min(1, m.cost / tot)) : 0;
        out.push(S("path", { class: "hx-arc c" + (i % 4), d: arc, pathLength: 100, "stroke-dasharray": `${share} 100`, "stroke-dashoffset": -at }));
        at += share;
      });
      out.push(S("g", { class: "hx-spend", "data-spend": money(D.spend.total) }, T(gx, gy - 4, `$${money(D.spend.total)}`, "hx-n", "middle")));
      h = gy + 14;
    }
    return { h, nodes: out };
  };

  // signal-board: stage bins with lane lamps, a train driving through gates, spend, and the machine slots
  DRAW.bins = (D, W) => {
    const pad = 24, n = D.stages.length, bw = (W - 2 * pad - (n - 1) * 6) / n, top = 34, rowH = 18, rows = Math.min(10, Math.max(3, ...D.stages.map(s => D.count(s)))), bh = rows * rowH + 16, out = [];
    D.stages.forEach((s, i) => {
      const x = pad + i * (bw + 6), list = D.of(s);
      out.push(S("rect", { class: "hx-bin s-" + slug(s), x, y: top, width: bw, height: bh, rx: 4 }), T(x + bw / 2, top - 10, cap(s), "hx-sm", "middle"));
      list.slice(0, rows).forEach((l, k) => out.push(mk(l, x + 12, top + 16 + k * rowH, 5, bw >= 70)));
      if (list.length > rows) out.push(T(x + bw / 2, top + bh - 4, `+${list.length - rows}`, "hx-sm", "middle"));
    });
    const y0 = top + bh + 34, r0 = pad + 104, r1 = W - pad - 56, tr = D.trains.length ? D.trains : [null];
    tr.forEach((t, j) => {
      const y = y0 + j * 34;
      out.push(S("line", { class: "hx-rail", x1: r0, x2: r1, y1: y + 8, y2: y + 8 }));
      if (!t) { out.push(T(pad, y + 12, "Trunk", "hx-sm")); return; }
      const g = S("g", { class: "hx-train s-in-train", "data-train": t.id }, T(pad, y + 12, t.state ? `${t.id} · ${t.state}` : t.id, "hx-sm"));
      let p = 0;
      if (t.gates) {
        const k = Math.min(12, t.gates.total), lit = Math.round(k * t.gates.done / t.gates.total);
        p = t.gates.done / t.gates.total;
        const gg = S("g", { class: "hx-gates", "data-gates": `${t.gates.done}/${t.gates.total}` });
        for (let i = 0; i < k; i++) gg.append(S("line", { class: "hx-gate" + (i < lit ? " lit" : ""), x1: r0 + (i + 1) * (r1 - r0) / (k + 1), x2: r0 + (i + 1) * (r1 - r0) / (k + 1), y1: y, y2: y + 16 }));
        gg.append(T(r1 + 8, y + 12, `${t.gates.done}/${t.gates.total}`, "hx-sm"));
        g.append(gg);
      }
      g.append(S("rect", { class: "hx-loco", x: r0 + p * (r1 - r0 - 34), y: y + 1, width: 34, height: 14, rx: 4 }));
      out.push(g);
    });
    const y1 = y0 + tr.length * 34 + 12;
    out.push(spendMark(D, pad, y1, 200, 9));
    const ms = D.machines.slice(0, 30), mx = wide(W) ? pad + 300 : pad, my = wide(W) ? y1 - 2 : y1 + 30;
    ms.forEach((m, i) => out.push(S("rect", { class: "hx-slot" + (m.online ? " on" : ""), x: mx + i * 16, y: my, width: 12, height: 12, rx: 2 })));
    if (ms.length) out.push(T(mx + ms.length * 16 + 4, my + 10, `${ms.filter(m => m.online).length} of ${D.machines.length} machines`, "hx-sm"));
    return { h: y1 + (wide(W) ? 36 : 66), nodes: out };
  };

  // manifest-plate: ink on paper, numbered figures with a title block: lanes on rows, a train gates strip, a spend bar
  DRAW.plates = (D, W) => {
    const pad = 16, rowH = 22, inW = W - 2 * pad, out = [], wd = wide(W);
    let y = pad;
    const plate = (h, fig, title) => {
      out.push(S("rect", { class: "hx-plate", x: pad, y, width: inW, height: h }), T(pad + 12, y + 20, fig, "hx-n"), T(pad + 70, y + 20, title, "hx-sm"),
               S("line", { class: "hx-rule", x1: pad, x2: pad + inW, y1: y + 30, y2: y + 30 }));
    };
    const hh = 36 + (D.lanes.length + 1) * rowH + 8;
    plate(hh, "FIG. 1", "LANES BY STAGE");
    const cx = wd ? [pad + 14, pad + 120, pad + 250, pad + 420] : [pad + 12, pad + 92, pad + 192, pad + inW];
    ["TASK", "STAGE", "STEP", wd ? "MODEL" : ""].forEach((t, i) => t && out.push(T(cx[i], y + 46, t, "hx-sm")));
    D.lanes.forEach((l, k) => {
      const ry = y + 52 + k * rowH;
      out.push(S("g", { class: "hx-row s-" + slug(l.stage), "data-lane": l.task, transform: `translate(0 ${ry})` }, S("rect", { class: "hx-bar", x: pad + 4, y: 0, width: 4, height: rowH - 4 }),
        T(cx[0], 13, l.task, "hx-t"), T(cx[1], 13, cap(l.stage), "hx-t"), T(cx[2], 13, l.step, "hx-t"), wd ? T(cx[3], 13, l.model, "hx-t") : null));
    });
    if (!D.lanes.length) out.push(T(pad + 14, y + 66, "No lanes reported.", "hx-sm"));
    y += hh + 12;
    const th = 40 + Math.max(1, D.trains.length) * 30;
    plate(th, "FIG. 2", "TRAINS AND THEIR GATES");
    D.trains.forEach((t, i) => out.push(S("g", { class: "hx-train s-in-train", "data-train": t.id, transform: `translate(${pad + 14} ${y + 50 + i * 30})` },
      T(0, 0, t.state ? `${t.id} · ${t.state}` : t.id, "hx-sm"), gatesBar(t, 0, 6, Math.min(260, inW - 120), 8))));
    if (!D.trains.length) out.push(T(pad + 14, y + 54, "No train on the trunk.", "hx-sm"));
    y += th + 12;
    if (D.spend) {
      const ph = 62 + D.spend.models.length * 14;
      plate(ph, "FIG. 3", "SPEND BY PROVIDER");
      out.push(spendMark(D, pad + 14, y + 40, Math.min(300, inW - 110), 10));
      D.spend.models.forEach((m, i) => out.push(T(pad + 14, y + 68 + i * 14, `${m.name} · $${money(m.cost)}`, "hx-sm")));
      y += ph + 12;
    }
    return { h: y + 4, nodes: out };
  };

  /* ---- glass: translucent panels with numbers, a sparkline, and a stage strip of chips (HTML, not SVG) ---- */
  const H = (tag, cls, ...kids) => {
    const e = document.createElement(tag);
    if (cls) e.className = cls;
    kids.flat().forEach(c => { if (c !== null && c !== undefined && c !== false) e.append(c instanceof Node ? c : document.createTextNode(String(c))); });
    return e;
  };
  function glass(D) {
    const cards = H("div", "hx-cards");
    cards.append(H("div", "hx-card", H("span", "hx-k", "Lanes"), H("span", "hx-v", String(D.total))));
    const trn = H("div", "hx-card", H("span", "hx-k", "Trains"), H("span", "hx-v", String(D.trains.length)));
    D.trains.forEach(t => {
      const row = H("div", "hx-trn", H("span", "hx-sm", t.state ? `${t.id} · ${t.state}` : t.id));
      row.dataset.train = t.id;
      if (t.gates) {
        const fill = H("i");
        fill.style.width = `${Math.round(100 * t.gates.done / t.gates.total)}%`;
        const bar = H("span", "hx-bar", fill);
        bar.dataset.gates = `${t.gates.done}/${t.gates.total}`;
        row.append(bar, H("span", "hx-sm", `${t.gates.done}/${t.gates.total}`));
      }
      trn.append(row);
    });
    cards.append(trn);
    if (D.spend) {
      const v = H("span", "hx-v", `$${money(D.spend.total)}`);
      v.dataset.spend = money(D.spend.total);
      const card = H("div", "hx-card", H("span", "hx-k", "Spend"), v);
      cards.append(card);
    }
    const strip = H("div", "hx-strip");
    D.stages.forEach(s => {
      const seg = H("div", "hx-seg s-" + slug(s), H("span", "hx-sm", `${cap(s)} ${D.count(s)}`));
      // a stage names at most CHIPS_PER_STAGE lanes; the rest is one count, so a 481-lane stage stays one row (T-13761)
      const lanes = D.of(s), shown = lanes.slice(0, CHIPS_PER_STAGE);
      shown.forEach(l => {
        const chip = H("span", "hx-chip", l.task);
        chip.dataset.lane = l.task;
        seg.append(chip);
      });
      if (D.count(s) > shown.length) seg.append(H("span", "hx-chip hx-more", `+${D.count(s) - shown.length} more`));
      strip.append(seg);
    });
    return H("div", "hx-panels", cards, strip);
  }

  const RENDER = {
    glass: { html: glass }, braid: { svg: DRAW.braid }, current: { svg: DRAW.tanks },
    flow: { svg: DRAW.basins }, "manifest-plate": { svg: DRAW.plates }, "night-floor": { svg: DRAW.floor },
    orrery: { svg: DRAW.rings }, pneumatic: { svg: DRAW.pipes }, "signal-board": { svg: DRAW.bins },
  };
  // the mechanism is named by the drawer that ran, so data-mech reports what was drawn, not what the table meant
  const mechOf = f => (f === glass ? "panels" : Object.keys(DRAW).find(k => DRAW[k] === f) || "");

  /* ---- the mount: a section the Overview puts above its tiles; draw() takes the hub's machines and usage rows ---- */
  function mount(opts) {
    const signal = opts && opts.signal, el = H("section", "hero");
    el.setAttribute("aria-label", "The fleet at work");
    el.hidden = true;  // shown by the first draw
    let data = null;  // nothing is drawn until the hub's machines reply is drawn: an empty default would read "0 lanes"
    const mq = window.matchMedia ? window.matchMedia("(max-width: 640px)") : null;
    function render() {
      if (!data) return;
      const cur = window.SampoLooks && window.SampoLooks.get ? window.SampoLooks.get() : "glass", look = RENDER[cur] ? cur : "glass", R = RENDER[look];
      const D = adapt(data.machines, data.usage), W = mq && mq.matches ? 420 : 960, online = D.machines.filter(m => m.online).length;
      const sum = [`${D.total} ${plural(D.total, "lane", "lanes")}`, D.trains.length ? `${D.trains.length} ${plural(D.trains.length, "train", "trains")}` : "",
                   D.machines.length ? `${online} of ${D.machines.length} ${plural(D.machines.length, "machine", "machines")} online` : "", D.more ? `${D.more} more not drawn` : ""].filter(Boolean).join(" · ");
      el.hidden = false;
      el.dataset.look = look;
      el.dataset.mech = mechOf(R.html || R.svg);
      let body;
      try {
        if (R.html) body = R.html(D);
        else {
          const r = R.svg(D, W);
          body = S("svg", { class: "hx", viewBox: `0 0 ${W} ${r.h}`, role: "group", "aria-label": "Lanes, trains and spend", preserveAspectRatio: "xMidYMin meet" }, r.nodes);
        }
      } catch (err) {
        body = H("p", "hx-sm", "This look could not be drawn.");
      }
      el.replaceChildren(H("div", "hero-head", H("h2", "", "Fleet at work"), H("span", "hero-sum", sum)), body);
    }
    const o = signal ? { signal } : false;
    document.addEventListener("sampo-look", render, o);
    if (mq && mq.addEventListener) mq.addEventListener("change", render, o);
    return { el, draw(machines, usage) { data = { machines, usage }; render(); } };
  }

  window.SampoHero = { mount, adapt, stageNames, when };
})();
