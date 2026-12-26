/* page-metro.js: the metro look's Overview page (T-13761). A transit map of this factory, fed by the hub's real rows through
   SampoPages' adapt(): stages are stations on one trunk line, each lane is a train of one car (the hub sends no step counts),
   the blocked yard and the parked siding branch off the line, and landing lanes run as convoys to the Trunk terminus. A field
   the hub does not send is an empty state that names its feed. The line runs across the page on a wide screen and down it on
   a phone. DOM nodes only: no markup strings, no style attributes. */
(function () {
  "use strict";
  if (!window.SampoPages) return;
  const NS = "http://www.w3.org/2000/svg";
  const YARD = "blocked", SIDING = "parked", LAND = "landing";
  const MODELS = ["haiku", "sonnet", "opus", "local"];
  const NAMES = { __proto__: null, blocked: "Blocked yard", parked: "Parked siding", landing: "Landing", trunk: "Trunk" };
  // a stage's place on the line, from the first station to the last before the Trunk terminus
  const RANK = { __proto__: null, captured: 1, planning: 2, ready: 3, building: 4, executing: 4, verify: 5, verifying: 5, review: 6, auditing: 6,
    documenting: 6, closing: 7, "in train": 8, landing: 9 };
  const rank = k => (k in RANK ? RANK[k] : 4.5);
  const CAR_W = 8, CAR_H = 5, MAX_CARS = 4, MAX_TRAINS = 900;

  const clamp = (v, a, b) => (v < a ? a : v > b ? b : v);
  const lerp = (a, b, t) => a + (b - a) * t;
  const ease = t => (t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2);
  const hash = s => { let h = 2166136261; for (const c of String(s)) { h ^= c.charCodeAt(0); h = Math.imul(h, 16777619); } return (h >>> 0) / 4294967295; };
  const fmt = n => Math.round(n).toLocaleString("en-US");
  const money = n => "$" + Number(n).toFixed(2);
  const compact = n => (n >= 1e6 ? (n / 1e6).toFixed(1) + "M" : n >= 1e3 ? (n / 1e3).toFixed(1) + "k" : String(Math.round(n)));
  const nameOf = k => NAMES[k] || (k.charAt(0).toUpperCase() + k.slice(1));

  function el(tag, cls, text) {
    const e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text !== undefined && text !== null) e.textContent = String(text);
    return e;
  }
  function svg(tag, attrs, cls) {
    const e = document.createElementNS(NS, tag);
    for (const k of Object.keys(attrs || {})) {
      if (k !== "style") { e.setAttribute(k, String(attrs[k])); continue; }
      // a style attribute is blocked by the page's CSP (style-src-attr); its declarations go through CSSOM instead
      for (const decl of String(attrs[k]).split(";")) {
        const i = decl.indexOf(":");
        if (i > 0) e.style.setProperty(decl.slice(0, i).trim(), decl.slice(i + 1).trim());
      }
    }
    if (cls) e.setAttribute("class", cls);
    return e;
  }
  // writes a text node only when its value changes
  function say(node, text) { if (node._t !== text) { node._t = text; node.textContent = text; } }
  // a number that tweens toward its target; a null value shows the empty text and no tween
  function setNum(st, key, node, f, v, empty) {
    if (v === null || v === undefined || !isFinite(v)) { st.nums.delete(key); say(node, empty || "—"); return; }
    const o = st.nums.get(key);
    // the first real figure shows at once; only a change after it tweens
    if (!o || !o.tg) { st.nums.set(key, { node, f, cur: v, tg: v }); say(node, f(v)); return; }
    o.node = node; o.f = f; o.tg = v;
  }

  let S = null;  // the mounted page: the Overview mounts one look at a time

  function build(root, ctx) {
    root.classList.add("pg-metro");
    const th = ctx && ctx.theme === "light" ? "light" : "dark";
    root.dataset.theme = th;
    const st = { root, th, reduced: !!(ctx && ctx.reduced), trains: new Map(), convoys: [], stations: [], count: { __proto__: null }, geo: { __proto__: null },
      lab: { __proto__: null }, nums: new Map(), kpi: {}, el: {}, rows: {}, W: 0, H: 0, small: false, state: null, landPrev: 0, raf: 0, ro: null };

    const wrap = el("div", "pg-wrap");
    // header: the factory's name, the focus, and four headline numbers
    const head = el("header", "pg-head");
    const title = el("div", "pg-title");
    title.appendChild(el("span", "pg-badge", "Factory line"));
    const tt = el("div", "pg-tt");
    tt.appendChild(el("h2", "", "Factory"));
    st.el.focus = el("p", "pg-focus", "");
    st.el.sub = el("p", "pg-sub", "");
    tt.appendChild(st.el.focus);
    tt.appendChild(st.el.sub);
    title.appendChild(tt);
    head.appendChild(title);
    const kpis = el("dl", "pg-kpis");
    [["line", "Lanes on the line"], ["yard", "In the yard"], ["closed", "Landed, 24 h"], ["queued", "Closed today"]].forEach(([k, label]) => {
      const c = el("div", "pg-kpi");
      c.appendChild(el("dt", "", label));
      const dd = el("dd", "");
      const v = el("span", "", "—");
      const sm = el("small", "", "");
      dd.appendChild(v);
      dd.appendChild(sm);
      c.appendChild(dd);
      kpis.appendChild(c);
      st.kpi[k] = { v, sm, dt: c.firstChild };
    });
    head.appendChild(kpis);
    wrap.appendChild(head);

    // the map: one SVG for the line, spurs, cars and convoys; HTML labels over it
    const map = el("section", "pg-map");
    st.el.map = map;
    st.svg = svg("svg", { role: "img", "aria-label": "Factory trunk line: stages as stations, lanes as trains" });
    st.gStatic = svg("g", {});
    st.gConv = svg("g", {});
    st.gTrains = svg("g", {});
    st.svg.appendChild(st.gStatic);
    st.svg.appendChild(st.gConv);
    st.svg.appendChild(st.gTrains);
    map.appendChild(st.svg);
    st.labs = el("div", "pg-labs");
    map.appendChild(st.labs);
    wrap.appendChild(map);
    const key = el("div", "pg-key");
    key.appendChild(el("span", "pg-kk-h", "Car colour = lane model"));
    [["haiku", "haiku"], ["sonnet", "sonnet"], ["opus", "opus"], ["local", "local"], ["none", "other"]].forEach(([m, text]) => {
      const it = el("span", "pg-kk");
      it.appendChild(el("i", "pg-sw m-" + m));
      it.appendChild(el("span", "", text));
      key.appendChild(it);
    });
    key.appendChild(el("span", "pg-kk", "lit car = step done · outline = waiting"));
    wrap.appendChild(key);

    // the platform: the next tasks in run order, then the machines' counts
    const q = el("section", "pg-queue");
    const qh = el("div", "pg-hd");
    qh.appendChild(el("span", "", "Platform · queue"));
    st.el.qn = el("b", "", "—");
    qh.appendChild(st.el.qn);
    q.appendChild(qh);
    st.el.qlist = el("ul", "pg-plat");
    q.appendChild(st.el.qlist);
    wrap.appendChild(q);

    // the three panels: today's spend against the cap, the weekly allowance, the landings of the last day
    const stats = el("section", "pg-stats");
    const cell = (label) => {
      const c = el("div", "pg-cell");
      const k = el("div", "k");
      k.appendChild(el("span", "", label));
      const aside = el("span", "ka", "");
      k.appendChild(aside);
      c.appendChild(k);
      const v = el("div", "v");
      const big = el("span", "", "—");
      const sm = el("small", "", "");
      v.append(big, sm);
      c.appendChild(v);
      stats.appendChild(c);
      return { c, aside, big, sm };
    };
    st.sp = cell("Daily spend");
    st.sp.bar = el("div", "pg-meter");
    st.sp.fill = el("i", "");
    st.sp.bar.appendChild(st.sp.fill);
    st.sp.foot = el("div", "pg-foot");
    // the last 16 hours of spend as bars, so the cell's lower part carries a real chart
    st.sp.hours = el("div", "pg-hbars");
    st.sp.hfoot = el("div", "pg-foot");
    st.sp.c.append(st.sp.bar, st.sp.foot, st.sp.hours, st.sp.hfoot);
    st.wk = cell("Weekly allowance");
    st.wk.bar = el("div", "pg-meter wk");
    st.wk.fill = el("i", "");
    st.wk.bar.appendChild(st.wk.fill);
    st.wk.foot = el("div", "pg-foot");
    st.wk.gone = el("div", "pg-meter thin");
    st.wk.goneFill = el("i", "");
    st.wk.gone.appendChild(st.wk.goneFill);
    st.wk.foot2 = el("div", "pg-foot");
    st.wk.c.append(st.wk.bar, st.wk.foot, st.wk.gone, st.wk.foot2);
    st.ld = cell("Landed, 24 h");
    st.ld.rows = el("dl", "pg-rows");
    st.ld.list = el("ul", "pg-recent");
    st.ld.c.append(st.ld.rows, st.ld.list);
    wrap.appendChild(stats);

    st.el.missing = el("footer", "pg-missing", "");
    wrap.appendChild(st.el.missing);
    root.appendChild(wrap);

    st.ro = new ResizeObserver(() => sizeMap(st));
    st.ro.observe(map);
    return st;
  }

  function sizeMap(st) {
    const W = st.el.map.clientWidth, H = st.el.map.clientHeight;
    if (!W || !H || (W === st.W && H === st.H)) return;
    st.W = W; st.H = H; st.small = W < 720;
    st.svg.setAttribute("viewBox", "0 0 " + W + " " + H);
    if (st.state) relayout(st, performance.now());
  }

  // geometry. Wide: stations run left to right along the line; a station's trains stack above it in a block as wide as its
  // share of the line allows, the blocked yard and the parked siding hang below. Phone: stations run top to bottom down a
  // vertical line; a station's trains stack to its left, its labels sit to its right; the yard and the siding are two grids
  // under the terminus.
  function layout(st) {
    const s = st.small;
    const n = st.stations.length;
    st.geo = { __proto__: null };
    if (!s) {
      st.pa = 30; st.px = 8; st.rw = CAR_W; st.rh = CAR_H;
      const x0 = 40;
      st.x0 = x0;
      st.L = st.W - 2 * x0;
      const at = i => st.L * (0.07 + 0.76 * (n > 1 ? i / (n - 1) : 0.5));
      // the line sits as low as the blocked yard under it allows, so the stations' stacks get the height
      const yc0 = Math.max(4, Math.floor((n > 2 ? at(2) - at(0) : st.L * 0.3) / st.pa));
      const below = 22 + Math.ceil((st.count[YARD] || 0) / yc0) * st.px + 46;
      st.lineY = Math.round(clamp(st.H - below, st.H * 0.5, st.H * 0.78));
      const gap = n > 1 ? st.L * 0.76 / (n - 1) : st.L * 0.4;
      const rowsUp = Math.max(4, Math.floor((st.lineY - 92) / st.px));
      st.stations.forEach((k, i) => {
        const need = Math.ceil((st.count[k] || 0) / rowsUp);
        const cols = clamp(need, 2, Math.max(2, Math.floor((gap * 0.86) / st.pa)));
        st.geo[k] = { kind: "stn", x: x0 + at(i), cols, cap: cols * rowsUp };
      });
      st.geo.trunk = { kind: "trunk", x: x0 + st.L * 0.955 };
      const rowsDown = Math.max(3, Math.floor((st.H - st.lineY - 64) / st.px));
      const yardCols = Math.max(4, Math.floor((n > 2 ? at(2) - at(0) : st.L * 0.3) / st.pa));
      st.geo[YARD] = { kind: "band", ox: x0 + 4, oy: st.lineY + 22, cols: yardCols, cap: yardCols * rowsDown };
      const sideK = st.stations[Math.max(0, n - 2)];
      if (sideK) st.geo[SIDING] = { kind: "band", ox: st.geo[sideK].x - 45, oy: st.lineY + 22, cols: 3, cap: 3 * rowsDown };
    } else {
      st.pa = 11; st.px = 8; st.rw = 5; st.rh = 4;
      st.lineX = 62;
      st.top = 26;
      st.bandY = st.H - 96;
      st.lineEnd = st.bandY - 28;
      const sp = (st.lineEnd - st.top) / Math.max(1, n);
      st.stations.forEach((k, i) => { st.geo[k] = { kind: "stnV", y: st.top + sp * (i + 0.5), cols: 2, cap: 8 }; });
      st.geo.trunk = { kind: "trunk", y: st.lineEnd };
      st.geo[YARD] = { kind: "band", ox: 14, oy: st.bandY, cols: 6, cap: 24 };
      st.geo[SIDING] = { kind: "band", ox: 200, oy: st.bandY, cols: 2, cap: 6 };
    }
  }

  // a block's extent from its rows (rows are known after arrange)
  function placeGeo(st) {
    for (const k of Object.keys(st.geo)) {
      const g = st.geo[k];
      if (g.kind === "trunk") continue;
      g.w = g.cols * st.pa;
      if (g.kind === "stn") { g.left = g.x - g.w / 2; g.top = st.lineY - 14 - g.rows * st.px; }
      else if (g.kind === "stnV") { g.top = g.y - g.w / 2; g.left = st.lineX - 14 - g.rows * st.px; }
      else { g.left = g.ox; g.top = g.oy; }
    }
  }
  function slotXY(st, g, i) {
    const col = i % g.cols, row = Math.floor(i / g.cols);
    if (g.kind === "stn") return { x: g.left + col * st.pa + st.pa / 2, y: st.lineY - 14 - st.px / 2 - row * st.px };
    if (g.kind === "stnV") return { x: st.lineX - 14 - st.px / 2 - row * st.px, y: g.top + col * st.pa + st.pa / 2 };
    return { x: g.left + col * st.pa + st.pa / 2, y: g.top + row * st.px + st.px / 2 };
  }
  // where a hidden train waits: at its block's corner, off the line
  function pointOf(st, g) {
    if (g.kind === "stn") return { x: g.x, y: st.lineY };
    if (g.kind === "stnV") return { x: st.lineX, y: g.y };
    return { x: g.left, y: g.top };
  }
  function termOf(st) { return st.small ? { x: st.lineX, y: st.lineEnd } : { x: st.geo.trunk.x, y: st.lineY }; }

  function aim(st, t, p, vis, now) {
    t.tx = p.x; t.ty = p.y;
    if (t.mv) t.mv.to = { x: p.x, y: p.y };
    if (vis && !t.vis) t.born = now;
    if (vis !== t.vis) t.el.setAttribute("visibility", vis ? "visible" : "hidden");
    t.vis = vis;
  }

  // every train's slot: the first cap trains of a station are drawn, the rest are counted in "+N more"
  function arrange(st, now) {
    const groups = new Map();
    for (const t of st.trains.values()) {
      if (t.leaving) continue;
      if (!groups.has(t.stage)) groups.set(t.stage, []);
      groups.get(t.stage).push(t);
    }
    for (const list of groups.values()) list.sort((a, b) => a.rank - b.rank);
    for (const k of Object.keys(st.geo)) {
      const g = st.geo[k];
      if (g.kind === "trunk") { g.shown = 0; g.rows = 1; continue; }
      g.shown = Math.min(g.cap, (groups.get(k) || []).length);
      g.rows = Math.max(1, Math.ceil(g.shown / g.cols));
    }
    placeGeo(st);
    for (const [k, list] of groups) {
      const g = st.geo[k];
      if (!g || g.kind === "trunk") continue;
      list.forEach((t, i) => {
        const vis = i < g.cap;
        aim(st, t, vis ? slotXY(st, g, i) : pointOf(st, g), vis, now);
      });
    }
    const term = termOf(st);
    for (const t of st.trains.values()) if (t.leaving) aim(st, t, term, true, now);
  }

  function drawStatic(st) {
    const g = st.gStatic;
    g.replaceChildren();
    if (!st.small) {
      const y = st.lineY, x1 = st.x0 + st.L;
      g.appendChild(svg("line", { x1: st.x0 - 10, y1: y, x2: x1 + 10, y2: y, "stroke-width": 7, "stroke-linecap": "round", class: "pg-line" }));
      for (const k of [YARD, SIDING]) {
        const q = st.geo[k];
        if (!q) continue;
        const sx = q.kind === "band" ? q.left + q.w / 2 : q.x;
        g.appendChild(svg("line", { x1: sx, y1: y, x2: sx, y2: y + 18, "stroke-width": 3, class: "pg-spur pg-spur-" + (k === YARD ? "yard" : "siding") }));
      }
      for (const k of st.stations) g.appendChild(svg("circle", { cx: st.geo[k].x, cy: y, r: 7, class: "pg-stn" }));
      g.appendChild(svg("circle", { cx: st.geo.trunk.x, cy: y, r: 8, class: "pg-stn pg-trunk" }));
      // each station pulses, out of step with its neighbours: a ring that grows and fades (CSS; off under reduced motion)
      st.stations.forEach((k, i) => g.appendChild(svg("circle", { cx: st.geo[k].x, cy: y, r: 7, class: "pg-pulse", style: "animation-delay:-" + (i * 0.45).toFixed(2) + "s" })));
      g.appendChild(svg("circle", { cx: st.geo.trunk.x, cy: y, r: 8, class: "pg-pulse", style: "animation-delay:-1.3s" }));
      // the terminus holds a dot per lane landed in the last 24 h (the ledger's landings), stacked above it
      const landed = st.state && st.state.landed ? st.state.landed.lanes : 0, tc = 6;
      for (let i = 0; i < Math.min(landed, 240); i++) {
        g.appendChild(svg("circle", { cx: st.geo.trunk.x - (tc - 1) * 3.5 + (i % tc) * 7, cy: y - 20 - Math.floor(i / tc) * 7, r: 2.1, class: "pg-landed" }));
      }
    } else {
      const x = st.lineX;
      g.appendChild(svg("line", { x1: x, y1: st.top - 12, x2: x, y2: st.lineEnd + 8, "stroke-width": 5, "stroke-linecap": "round", class: "pg-line" }));
      g.appendChild(svg("line", { x1: x, y1: st.lineEnd, x2: x, y2: st.bandY - 4, "stroke-width": 3, class: "pg-spur pg-spur-siding" }));
      for (const k of st.stations) g.appendChild(svg("circle", { cx: x, cy: st.geo[k].y, r: 5, class: "pg-stn" }));
      g.appendChild(svg("circle", { cx: x, cy: st.lineEnd, r: 6, class: "pg-stn pg-trunk" }));
    }
  }

  function ensureLabel(st, k) {
    if (st.lab[k]) return st.lab[k];
    const d = el("div", "pg-lab");
    d.appendChild(el("span", "nm", nameOf(k)));
    const nv = el("span", "nv");
    const n = el("span", "", "0");
    const mo = el("span", "mo", "");
    nv.appendChild(n);
    nv.appendChild(mo);
    d.appendChild(nv);
    st.labs.appendChild(d);
    st.lab[k] = { d, n, mo };
    return st.lab[k];
  }

  function labelAt(st, k, cls, left, top, more) {
    const lab = ensureLabel(st, k);
    lab.d.className = "pg-lab" + (cls ? " " + cls : "") + (st.small ? " v" : "");
    lab.d.style.left = left + "px";
    lab.d.style.top = top + "px";
    say(lab.mo, more > 0 ? "+" + fmt(more) + " more" : "");
    return lab;
  }

  function placeLabels(st) {
    if (!st.small) {
      st.stations.forEach(k => {
        const g = st.geo[k];
        labelAt(st, k, "", g.left, st.lineY - 14 - g.rows * st.px - 46, (st.count[k] || 0) - g.shown);
      });
      const tg = st.geo.trunk, landed = st.state && st.state.landed ? st.state.landed.lanes : 0;
      // the terminus label sits under the line: above it the landed dots and the last stack's trains would meet it
      labelAt(st, "trunk", "rt", tg.x + 22, st.lineY + 12, 0);
    } else {
      st.stations.forEach(k => {
        const g = st.geo[k];
        labelAt(st, k, "", st.lineX + 14, g.y - 13, (st.count[k] || 0) - g.shown);
      });
      labelAt(st, "trunk", "", st.lineX + 14, st.lineEnd - 13, 0);
    }
    for (const k of [YARD, SIDING]) {
      const g = st.geo[k];
      if (!g || !(st.count[k] > 0)) { if (st.lab[k]) st.lab[k].d.hidden = true; continue; }
      const lab = labelAt(st, k, k === YARD ? "yard" : "siding", g.left, g.top + g.rows * st.px + 8, (st.count[k] || 0) - g.shown);
      lab.d.hidden = false;
    }
    say(st.lab.trunk.mo, st.state && st.state.landed ? "landed 24 h" : "landings not sent");
  }

  function relayout(st, now) {
    if (!st.W || !st.H) return;
    layout(st);
    for (const t of st.trains.values()) if (t.cw !== st.rw) consist(st, t, t.cars, t.lit, t.wait);
    arrange(st, now);
    drawStatic(st);
    placeLabels(st);
  }

  function newTrain(st, id, stage, model) {
    const g = svg("g", { visibility: "hidden", opacity: 0 }, "pg-train m-" + model);
    st.gTrains.appendChild(g);
    return { id, stage, model, el: g, cars: 0, lit: -1, rank: hash(id), x: 0, y: 0, tx: 0, ty: 0, vis: false, born: 0, mv: null, leaving: false };
  }
  // a lane of n steps is a train of n cars (at most MAX_CARS); a car is lit for each step done, outlined while it waits
  function consist(st, t, steps, done, wait) {
    const n = clamp(Math.round(steps || 1), 1, MAX_CARS), lit = clamp(Math.round((done || 0) * n / Math.max(1, steps || 1)), 0, n);
    const rw = st.rw || CAR_W, rh = st.rh || CAR_H;
    if (t.cars === n && t.lit === lit && t.wait === wait && t.cw === rw) return;
    t.cars = n; t.lit = lit; t.wait = wait; t.cw = rw;
    t.el.replaceChildren(...Array.from({ length: n }, (_, i) =>
      svg("rect", { x: i * rw, y: 0, width: rw - 1.5, height: rh, rx: 1 }, wait ? "car wait" : i < lit ? "car lit" : "car dim")));
  }

  function spawnConvoy(st, n, now) {
    const from = st.geo[LAND] || st.geo[st.stations[st.stations.length - 1]], to = st.geo.trunk;
    if (!from || !to || !n) return;
    const g = svg("g", {}, "pg-convoy");
    const a0 = st.small ? pointOf(st, from).y : pointOf(st, from).x;
    const a1 = st.small ? to.y : to.x;
    for (let i = 0; i < n; i++) {
      const at = st.small
        ? { x: st.lineX - st.rw / 2, y: -i * (st.rh + 3) - st.rh / 2 }
        : { x: -i * (st.rw + 3) - st.rw / 2, y: st.lineY - st.rh / 2 };
      g.appendChild(svg("rect", { x: at.x, y: at.y, width: st.rw, height: st.rh, rx: 1 }, "car lit"));
    }
    st.gConv.appendChild(g);
    st.convoys.push({ g, t0: now, dur: st.reduced ? 1 : 2600, a0, a1, vert: st.small });
  }

  // the state in: lanes that changed stage depart along the line, new lanes appear, lanes that closed leave at the terminus
  function apply(st, state) {
    const now = performance.now();
    const first = !st.state;
    st.state = state;
    const cnt = typeof state.count === "function" ? state.count : () => 0;
    const named = [...new Set((Array.isArray(state.allStages) ? state.allStages : Array.isArray(state.stages) ? state.stages : [])
      .filter(k => typeof k === "string" && k))];
    st.count = { __proto__: null };
    named.forEach(k => { st.count[k] = Number(cnt(k)) || 0; });
    // the stations are the stages that hold a lane, in their order on the way to the trunk
    st.stations = named.filter(k => k !== YARD && k !== SIDING && st.count[k] > 0).sort((a, b) => rank(a) - rank(b));
    const known = new Set(st.stations.concat([YARD, SIDING]));
    if (st.W && st.H) layout(st);
    const lanes = (Array.isArray(state.allLanes) ? state.allLanes : Array.isArray(state.lanes) ? state.lanes : []).slice(0, MAX_TRAINS);
    const seen = new Set();
    for (const l of lanes) {
      if (!l || typeof l.task !== "string" || !known.has(l.stage)) continue;
      const id = (l.project ? l.project + "/" : "") + l.task;  // two projects can each have a T-1
      if (seen.has(id)) continue;
      seen.add(id);
      const model = MODELS.find(m => String(l.model || "").toLowerCase().includes(m)) || "none";
      let t = st.trains.get(id);
      if (!t) { t = newTrain(st, id, l.stage, model); st.trains.set(id, t); }
      if (t.model !== model) { t.model = model; t.el.setAttribute("class", "pg-train m-" + model); }
      consist(st, t, typeof l.steps === "number" ? l.steps : 1, typeof l.step === "number" ? l.step : 0, l.stage === YARD || l.stage === SIDING);
      t.leaving = false;
      if (t.stage !== l.stage) {
        t.stage = l.stage;
        t.mv = { p0: { x: t.x, y: t.y }, to: null, t0: now + (st.reduced ? 0 : t.rank * 320), dur: st.reduced ? 1 : 1100 + t.rank * 400 };
        if (st.reduced) t.born = now;
      }
    }
    for (const t of st.trains.values()) {
      if (seen.has(t.id) || t.leaving) continue;
      t.leaving = true;
      t.mv = { p0: { x: t.x, y: t.y }, to: null, t0: now, dur: st.reduced ? 1 : 1400 };
    }
    const landNow = state.landed ? state.landed.lanes : 0;
    if (!first && landNow > st.landPrev && st.geo[st.stations[st.stations.length - 1]]) spawnConvoy(st, Math.min(6, landNow - st.landPrev), now);
    st.landPrev = landNow;

    relayout(st, now);
    paintKpis(st, state);
    paintPanels(st, state);
  }

  function paintKpis(st, state) {
    const tasks = state.tasks || null, F = window.SampoPages.fmt;
    const yard = st.count[YARD] || 0;
    const total = Number(state.laneTotal) || 0;
    const L = state.landed;
    st.kpi.line.dt.textContent = "Lanes on the line";
    setNum(st, "k:line", st.kpi.line.v, fmt, st.stations.reduce((n, k) => n + (st.count[k] || 0), 0), "—");
    say(st.kpi.line.sm, total ? "of " + fmt(total) : "");
    setNum(st, "k:yard", st.kpi.yard.v, fmt, yard, "—");
    say(st.kpi.yard.sm, total ? Math.round(100 * yard / total) + "% of lanes" : "");
    setNum(st, "k:closed", st.kpi.closed.v, fmt, L ? L.lanes : null, "—");
    say(st.kpi.closed.sm, L ? fmt(L.count) + " landings" : "not sent");
    setNum(st, "k:queued", st.kpi.queued.v, fmt, tasks ? tasks.doneToday : null, "—");
    say(st.kpi.queued.sm, tasks ? fmt(tasks.queued) + " queued" : "");
    setNum(st, "c:trunk", ensureLabel(st, "trunk").n, fmt, L ? L.lanes : null, "—");
    for (const k of st.stations.concat([YARD, SIDING])) {
      if (!(st.count[k] > 0)) continue;  // an empty yard or siding has no label
      setNum(st, "c:" + k, ensureLabel(st, k).n, fmt, st.count[k] || 0, "0");
    }
    const fo = state.focus;
    say(st.el.focus, fo ? "Focus " + fo.id + " · " + F.focusLine(fo) : "No task in focus");
    say(st.el.sub, state.machineCount ? state.machineCount + (state.machineCount === 1 ? " machine, " : " machines, ") + state.onlineCount + " online · " +
      fmt(total) + " lanes" : "No machine has reported yet");
  }

  // an empty room names the machine that last reported, its state, its last-seen time and its sessions (adapt()'s machines)
  function seenNote(state) {
    const ms = Array.isArray(state.machines) ? state.machines : [];
    if (!ms.length) return "No machine has reported yet.";
    const m = ms.slice().sort((a, b) => String(b.seen || "").localeCompare(String(a.seen || "")))[0];
    const at = window.SampoPages.fmt.hhmm(m.seen);
    return m.name + (m.online ? "" : ", offline") + (at ? ", last seen " + at + " UTC" : "") + ", " +
      m.sessions + (m.sessions === 1 ? " session." : " sessions.");
  }

  function paintPanels(st, state) {
    const F = window.SampoPages.fmt, tasks = state.tasks || null;
    // the platform: the next tasks in run order
    const q = Array.isArray(state.queue) ? state.queue : null;
    say(st.el.qn, tasks ? fmt(tasks.queued) + " queued" : "");
    if (q && q.length) {
      // four tickets across the panel: kind and size, state, id on one line; the title wraps to two lines
      st.el.qlist.replaceChildren(...q.slice(0, 3).map(it => {
        const type = String(it.type || "task").toLowerCase();
        const li = el("li", "pg-pq t-" + type);
        const mt = el("span", "mt");
        mt.append(el("span", "tg t-" + type, [it.type, it.tier].filter(Boolean).join(" ")));
        if (it.status || it.stage) mt.append(el("span", "st", it.status || it.stage));
        mt.append(el("span", "id", it.id));
        li.append(mt, el("span", "tt", it.title || it.id));
        return li;
      }));
    } else if (q) {
      st.el.qlist.replaceChildren(el("li", "pg-pq none", "Nothing is queued on any machine. " + seenNote(state)));
    } else {
      st.el.qlist.replaceChildren(el("li", "pg-pq none", "No machine sent its next tasks (missing: queue). " + seenNote(state)));
    }

    // daily spend against the cap
    const D = state.spendDay, sp = F.spend(D);
    setNum(st, "spend", st.sp.big, money, D ? D.usd : null, "—");
    say(st.sp.sm, D && D.cap ? "/ " + money(D.cap).replace(/\.00$/, "") : "");
    say(st.sp.aside, D && sp.pct !== null ? Math.round(sp.pct) + "% of cap" : "");
    st.sp.fill.style.width = (D && sp.pct !== null ? Math.min(100, sp.pct) : 0).toFixed(1) + "%";
    st.sp.foot.replaceChildren(...(D ? [el("span", "", D.pooled > 1 ? "pooled, " + D.pooled + " accounts" : "one account"),
      el("span", "", "peak " + money(Math.max(0, ...D.hourly)) + "/h")] : [el("span", "", "No machine sent today's spend (missing: spendday). " + seenNote(state))]));
    const hrs = D && Array.isArray(D.hourly) ? D.hourly.slice(-16) : [];
    const hmax = Math.max(0.01, ...hrs);
    st.sp.hours.hidden = !hrs.length;
    st.sp.hfoot.hidden = !hrs.length;
    st.sp.hours.replaceChildren(...hrs.map(v => {
      const b = el("i", v > 0 ? "" : "z");
      b.style.height = (v > 0 ? Math.max(10, (v / hmax) * 100) : 6).toFixed(1) + "%";
      return b;
    }));
    st.sp.hfoot.replaceChildren(el("span", "", "last " + hrs.length + " h"), el("span", "", "$ per hour"));

    // the weekly allowance: used, projected, the week gone
    const A = state.allowance, wk = F.week(A);
    setNum(st, "week", st.wk.big, v => Math.round(v) + "%", A ? A.used : null, "—");
    say(st.wk.sm, A ? "used" : "");
    say(st.wk.aside, wk && wk.resetsIn > 0 ? "resets in " + F.dur(wk.resetsIn) : "");
    st.wk.fill.style.width = (A ? Math.min(100, A.used) : 0).toFixed(1) + "%";
    st.wk.foot.replaceChildren(...(A ? [el("span", "", A.projected !== null ? "projected " + Math.round(A.projected) + "% by the reset" : "no projection"),
      el("span", "", wk.fullIn > 0 ? "full in " + F.dur(wk.fullIn) : "")] : [el("span", "", "No machine sent a weekly reading (missing: allowance).")]));
    st.wk.gone.hidden = !A || A.gone === null;
    st.wk.goneFill.style.width = (A && A.gone !== null ? Math.min(100, A.gone * 100) : 0).toFixed(1) + "%";
    st.wk.foot2.replaceChildren(...(A && A.gone !== null ? [el("span", "", "week elapsed"), el("span", "", Math.round(A.gone * 100) + "% of 7 days")] : []));

    // the landings of the last day
    const L = state.landed;
    setNum(st, "landed", st.ld.big, fmt, L ? L.lanes : null, "—");
    const running = (state.trains || []).length;
    say(st.ld.sm, L ? "lanes · " + fmt(L.trains) + (L.trains === 1 ? " train" : " trains") : "");
    // three facts side by side (the left-out count, the last landing, the trains running), then the last three landed lanes
    const rows = L ? [["Left out", L.leftOut === null ? "no train" : fmt(L.leftOut)],
      ["Last landing", L.landings.length ? F.hhmm(L.landings[L.landings.length - 1].at) + " UTC" : "none"],
      ["Trains running", running ? fmt(running) : "none"]]
      : [["Landings", "not sent"]];
    st.ld.rows.replaceChildren(...rows.map(([k, v]) => {
      const r = el("div", "pg-row");
      r.append(el("dt", "", k), el("dd", "", v));
      return r;
    }));
    if (L && L.landings.length) {
      say(st.ld.aside, "newest first");
      st.ld.list.replaceChildren(...L.landings.slice(-3).reverse().map(x => {
        const li = el("li", "");
        const t = x.tasks;
        li.append(el("b", "", F.hhmm(x.at)), el("span", "", t.length ? t[0] + (t.length > 1 ? " +" + (t.length - 1) : "") : ""));
        return li;
      }));
    } else {
      // no landing in the window (or the feed is missing): the empty line says so with the time it was checked
      const at = F.hhmm(new Date().toISOString());
      say(st.ld.aside, "");
      st.ld.list.replaceChildren(el("li", "pg-recent-none", L ? "No lane has landed on the trunk in the last 24 h, as of " + at + " UTC."
        : "Landings not sent by any machine (missing: landed). " + seenNote(state)));
    }

    const names = (Array.isArray(state.missing) ? state.missing : []).map(x => String(x).split(":")[0].trim()).filter(x => x && x !== "events");
    say(st.el.missing, names.length ? "Not sent by the hub, so not drawn: " + names.join(", ") + "." : "");
  }

  function frame(st, now) {
    if (!st.W) return;
    const gone = [];
    const lineX = st.lineX, lineY = st.lineY;
    for (const t of st.trains.values()) {
      let x = t.tx, y = t.ty;
      if (t.mv && !t.mv.to) t.mv = null;  // a train with no slot to go to (its stage has no block) stays where it is
      if (t.mv) {
        const m = t.mv;
        if (now < m.t0) { x = m.p0.x; y = m.p0.y; }
        else {
          const u = clamp((now - m.t0) / m.dur, 0, 1), e = ease(u), v = 1 - e;
          // the train rides the trunk line between its two slots: a cubic whose controls sit on the line
          const c1 = st.small ? { x: lineX, y: m.p0.y } : { x: m.p0.x, y: lineY };
          const c2 = st.small ? { x: lineX, y: m.to.y } : { x: m.to.x, y: lineY };
          x = v * v * v * m.p0.x + 3 * v * v * e * c1.x + 3 * v * e * e * c2.x + e * e * e * m.to.x;
          y = v * v * v * m.p0.y + 3 * v * v * e * c1.y + 3 * v * e * e * c2.y + e * e * e * m.to.y;
          if (u >= 1) { t.mv = null; x = m.to.x; y = m.to.y; if (t.leaving) gone.push(t); }
        }
      }
      t.x = x; t.y = y;
      const op = t.vis ? clamp((now - t.born) / (st.reduced ? 300 : 450), 0, 1) : 0;
      t.el.setAttribute("transform", "translate(" + (x - (t.cars * st.rw) / 2).toFixed(1) + " " + (y - st.rh / 2).toFixed(1) + ")");
      t.el.setAttribute("opacity", op.toFixed(2));
    }
    for (const t of gone) { t.el.remove(); st.trains.delete(t.id); }
    st.convoys = st.convoys.filter(c => {
      const age = now - c.t0;
      if (age > c.dur + 500) { c.g.remove(); return false; }
      const a = lerp(c.a0, c.a1, ease(clamp(age / c.dur, 0, 1)));
      c.g.setAttribute("transform", c.vert ? "translate(0 " + a.toFixed(1) + ")" : "translate(" + a.toFixed(1) + " 0)");
      c.g.setAttribute("opacity", age <= c.dur ? "1" : (1 - (age - c.dur) / 500).toFixed(2));
      return true;
    });
    // ambient motion driven by the real trains: a car rides landing -> trunk every 1.2 to 5 s, faster with more trains
    // moving (none under reduced motion)
    if (!st.reduced && now >= (st.nextAmb || 0)) {
      spawnConvoy(st, 1, now);
      st.nextAmb = now + clamp(14000 / (1 + st.trains.size), 1200, 5000);
    }
    const k = st.reduced ? 1 : 0.12;
    for (const o of st.nums.values()) {
      const d = o.tg - o.cur;
      o.cur = Math.abs(d) < 0.005 ? o.tg : o.cur + d * k;
      say(o.node, o.f(o.cur));
    }
  }

  function unmount() {
    if (!S) return;
    const st = S;
    S = null;
    cancelAnimationFrame(st.raf);
    if (st.ro) st.ro.disconnect();
    st.root.replaceChildren();
    st.root.classList.remove("pg-metro");
  }

  function mount(root, ctx) {
    unmount();
    const st = build(root, ctx || {});
    S = st;
    sizeMap(st);
    const tick = now => { if (S !== st) return; frame(st, now); st.raf = requestAnimationFrame(tick); };
    st.raf = requestAnimationFrame(tick);
  }

  window.SampoPages.register({
    id: "metro",
    name: "Metro",
    blurb: "A transit map: stages are stations on one trunk line, lanes are trains, landings run as convoys to the Trunk terminus.",
    mount: (root, ctx) => mount(root, ctx),
    update: (state, prev, ctx) => {
      if (!S || !state) return;
      if (ctx) S.reduced = !!ctx.reduced;
      apply(S, state);
    },
    theme: ctx => {
      if (!S || !ctx) return;
      S.th = ctx.theme === "light" ? "light" : "dark";
      S.root.dataset.theme = S.th;
    },
    unmount: () => unmount(),
  });
})();
