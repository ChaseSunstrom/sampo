/* page-flow.js: the flow look's Overview page (T-13761). Lanes as a river: each hub stage is a basin of dots, the channels
   are the moves this page has seen since it opened, and a lane that leaves the list pours into the off-the-floor pool.
   Fed by pages.js adapt(); a field the hub does not send is an empty state that names it. The DOM is built with
   createElement and sizes go through CSSOM only: no markup strings, no style attributes. */
(function () {
  "use strict";
  if (!window.SampoPages) return;

  const CAP = 100, CAP_BLOCKED = 360;  // dots drawn per basin; the number beside each basin is the true count
  const KEYS = ["executing", "verifying", "auditing", "closing", "ready", "blocked", "deferred", "trunk"];
  const FLOW = ["executing", "verifying", "auditing", "closing", "ready", "trunk"];
  // the hub's stage names -> the basin each fills; a stage not listed here is counted in a caption, not drawn
  const BASIN_OF = { __proto__: null, building: "executing", build: "executing", executing: "executing", verify: "verifying", verifying: "verifying",
    review: "auditing", auditing: "auditing", documenting: "auditing", "in train": "closing", closing: "closing", gating: "closing",
    landing: "ready", ready: "ready", blocked: "blocked", parked: "deferred", deferred: "deferred", planning: "deferred",
    captured: "deferred" };
  const NAME = { __proto__: null, executing: "executing", verifying: "verifying", auditing: "auditing", closing: "closing", ready: "ready",
    blocked: "blocked", deferred: "planning", trunk: "trunk" };
  const TOKEN = { __proto__: null, executing: "--fx-area-tasks", verifying: "--fx-area-lanes", auditing: "--fx-area-trains", closing: "--fx-area-costs",
    ready: "--fx-area-deploy", blocked: "--fx-ember", deferred: "--fx-area-machines", trunk: "--fx-light" };
  // channel anchors on the desktop layout: key -> [fromNode, fromSide, fromFrac, toNode, toSide, toFrac]; other pairs get a generic route
  const RIB_H = { __proto__: null,
    "executing>verifying": ["executing", "r", .5, "verifying", "l", .5],
    "verifying>auditing": ["verifying", "r", .5, "auditing", "l", .5],
    "auditing>closing": ["auditing", "r", .5, "closing", "l", .5],
    "closing>ready": ["closing", "r", .5, "ready", "l", .5],
    "ready>trunk": ["ready", "r", .5, "trunk", "l", .5],
    "closing>trunk": ["closing", "t", .93, "trunk", "t", .5],
    "executing>blocked": ["executing", "b", .28, "blocked", "t", .3],
    "blocked>executing": ["blocked", "t", .72, "executing", "b", .72],
  };
  const NRM = { l: [-1, 0], r: [1, 0], t: [0, -1], b: [0, 1] };
  const TAU = Math.PI * 2;
  const clamp = (v, a, b) => (v < a ? a : v > b ? b : v);
  const ease = t => (t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2);
  const hash = s => { let h = 2166136261; for (const c of String(s)) { h ^= c.charCodeAt(0); h = Math.imul(h, 16777619); } return (h >>> 0) / 4294967295; };
  const fmt = n => Math.round(n).toLocaleString("en-US");
  const cap = s => String(s).replace(/^./, c => c.toUpperCase());
  // an empty room names the machine that last reported: its state, last-seen time and sessions (adapt()'s machines)
  function seenNote(state) {
    const ms = Array.isArray(state.machines) ? state.machines : [];
    if (!ms.length) return "No machine has reported yet.";
    const m = ms.slice().sort((a, b) => String(b.seen || "").localeCompare(String(a.seen || "")))[0];
    const at = window.SampoPages.fmt.hhmm(m.seen);
    return m.name + (m.online ? "" : " offline") + (at ? ", last seen " + at + " UTC" : "") + ", " +
      (Number(m.sessions) || 0) + (m.sessions === 1 ? " session." : " sessions.");
  }
  const money = n => "$" + Number(n).toLocaleString("en-US", { minimumFractionDigits: 2, maximumFractionDigits: 2 });
  const tokens = n => (n >= 1e6 ? (n / 1e6).toFixed(1) + "M" : n >= 1e3 ? (n / 1e3).toFixed(1) + "k" : String(Math.round(n)));
  const el = (tag, cls, text) => { const n = document.createElement(tag); if (cls) n.className = cls; if (text != null) n.textContent = text; return n; };
  function rgbOf(c) {
    const s = String(c).trim();
    if (s[0] === "#") {
      let h = s.slice(1); if (h.length === 3) h = h.split("").map(x => x + x).join("");
      return [parseInt(h.slice(0, 2), 16) || 0, parseInt(h.slice(2, 4), 16) || 0, parseInt(h.slice(4, 6), 16) || 0];
    }
    const m = s.match(/[\d.]+/g) || [];
    return [Number(m[0]) || 0, Number(m[1]) || 0, Number(m[2]) || 0];
  }
  const rgba = (c, a) => { const v = rgbOf(c); return "rgba(" + v[0] + "," + v[1] + "," + v[2] + "," + clamp(a, 0, 1).toFixed(3) + ")"; };
  function cubic(a, b, c, d, u) {
    const v = 1 - u, p = v * v * v, q = 3 * v * v * u, r = 3 * v * u * u, s = u * u * u;
    return { x: p * a.x + q * b.x + r * c.x + s * d.x, y: p * a.y + q * b.y + r * c.y + s * d.y };
  }
  function roundRect(g, x, y, w, h, r) {
    g.moveTo(x + r, y); g.arcTo(x + w, y, x + w, y + h, r); g.arcTo(x + w, y + h, x, y + h, r);
    g.arcTo(x, y + h, x, y, r); g.arcTo(x, y, x + w, y, r); g.closePath();
  }

  function build(page) {
    const R = { kpi: {}, labels: {}, pills: {} };
    // header: the brand line, the focus and machine line, five real counts
    const head = el("header", "pf-head");
    const brand = el("div", "pf-brand");
    brand.appendChild(window.SampoPages.mark("pf-mark"));
    const bt = el("div", "pf-brand-text");
    bt.appendChild(el("h1", null, "Factory"));
    const sub = el("p", "pf-sub");
    R.live = el("span", "pf-live");
    R.subTxt = el("span", null, "");
    sub.appendChild(R.live); sub.appendChild(R.subTxt);
    bt.appendChild(sub);
    brand.appendChild(bt);
    head.appendChild(brand);
    const kpis = el("dl", "pf-kpis");
    [["flight", "In flight"], ["blocked", "Blocked"], ["closed", "Closed today"], ["queued", "Landed, 24 h"], ["trains", "Landings, 24 h"]]
      .forEach(([k, label]) => {
        const box = el("div", "pf-kpi"); box.dataset.k = k;
        const dd = el("dd");
        const n = el("span", "n", "-"), sh = el("small", "sh");
        dd.appendChild(n); dd.appendChild(sh);
        box.appendChild(el("dt", null, label)); box.appendChild(dd);
        kpis.appendChild(box);
        R.kpi[k] = { n, sh };
      });
    head.appendChild(kpis);
    page.appendChild(head);

    // body: the queue panel (counts, machines) beside the river
    const body = el("section", "pf-body");
    const aside = el("aside", "pf-queue");
    const qh = el("div", "pf-h");
    qh.appendChild(el("span", null, "Queue"));
    R.qn = el("b", null, "-");
    qh.appendChild(R.qn);
    aside.appendChild(qh);
    R.qList = el("ol", "pf-qlist");
    aside.appendChild(R.qList);
    const qEmpty = el("div", "pf-empty");
    R.qEmpty = qEmpty;
    R.qB = el("b", null, "Task list not sent.");
    R.qT = el("span", null, "");
    qEmpty.appendChild(R.qB); qEmpty.appendChild(R.qT);
    aside.appendChild(qEmpty);
    const mh = el("div", "pf-h");
    mh.appendChild(el("span", null, "Machines"));
    R.mOn = el("b", null, "-");
    mh.appendChild(R.mOn);
    aside.appendChild(mh);
    R.mList = el("ul", "pf-machines");
    aside.appendChild(R.mList);
    R.qNote = el("p", "pf-note", "");
    aside.appendChild(R.qNote);

    const wrap = el("div", "pf-stagewrap");
    const stage = el("div", "pf-stage");
    R.stage = stage;
    R.canvas = el("canvas");
    stage.appendChild(R.canvas);
    R.labs = el("div", "pf-labels");
    stage.appendChild(R.labs);
    R.none = el("p", "pf-stage-empty", "No lanes reported by any machine yet.");
    stage.appendChild(R.none);
    for (const k of KEYS) {
      const box = el("div", "pf-lab");
      box.appendChild(el("span", "nm", NAME[k]));
      const nv = el("span", "nv", "-");
      box.appendChild(nv);
      R.labs.appendChild(box);
      R.labels[k] = { box, nv };
    }
    wrap.appendChild(stage);
    const legend = el("div", "pf-legend");
    const item = (cls, text) => { const s = el("span"); s.appendChild(el("i", cls)); s.appendChild(document.createTextNode(text)); return s; };
    legend.appendChild(item("", "waiting: blocked or parked"));
    legend.appendChild(item("f", "running"));
    legend.appendChild(el("span", null, "channel = moves seen since open"));
    legend.appendChild(el("span", null, "off the floor = left the list since open"));
    R.other = el("span", "pf-other", "");
    legend.appendChild(R.other);
    wrap.appendChild(legend);
    body.appendChild(aside);
    body.appendChild(wrap);
    page.appendChild(body);

    // footer: spend (real totals and providers), allowance (not sent), trains and landings (what the hub sends)
    const foot = el("footer", "pf-spend");
    const cell = (title, tag) => {
      const box = el("div", "pf-cell");
      const k = el("div", "pf-k");
      k.appendChild(el("span", null, title));
      const t = el("span", null, tag || "");
      k.appendChild(t);
      box.appendChild(k);
      return { box, tag: t };
    };
    const cSpend = cell("Daily spend", "");
    const amtV = el("div", "pf-v");
    R.amt = el("span", null, "-");
    R.amtOf = el("small", null, "");
    amtV.appendChild(R.amt);
    amtV.appendChild(R.amtOf);
    R.spBar = el("div", "pf-meter");
    R.spFill = el("i");
    R.spBar.appendChild(R.spFill);
    R.hours = el("div", "pf-hours");
    R.tok = el("div", "pf-row2");
    cSpend.box.append(amtV, R.spBar, R.hours, R.tok);
    R.provs = el("div");

    const cAllow = cell("Weekly allowance", "");
    const allowV = el("div", "pf-v");
    R.allow = el("span", null, "-");
    allowV.appendChild(R.allow);
    allowV.appendChild(el("small", null, "used"));
    cAllow.box.appendChild(allowV);
    R.wkBar = el("div", "pf-meter wk");
    R.wkFill = el("i");
    R.wkMark = el("b");
    R.wkBar.append(R.wkFill, R.wkMark);
    R.wkRow = el("div", "pf-row2");
    R.goneBar = el("div", "pf-meter thin");
    R.goneFill = el("i");
    R.goneBar.appendChild(R.goneFill);
    R.goneRow = el("div", "pf-row2");
    cAllow.box.append(R.wkBar, R.wkRow, R.goneBar, R.goneRow);
    const allowBox = el("div", "pf-empty");
    R.allowBox = allowBox;
    R.allowB = el("b", null, "Allowance not sent.");
    R.allowT = el("span", null, "");
    allowBox.appendChild(R.allowB); allowBox.appendChild(R.allowT);
    cAllow.box.appendChild(allowBox);

    const cTr = cell("Landings", "");
    const trV = el("div", "pf-v");
    R.trNum = el("span", null, "-");
    trV.appendChild(R.trNum);
    trV.appendChild(el("small", null, "lanes, 24 h"));
    cTr.box.appendChild(trV);
    R.trList = el("div", "pf-grid2");
    cTr.box.appendChild(R.trList);
    R.offV = el("b");
    R.allowTag = cAllow.tag;
    R.trTag = cTr.tag;

    foot.appendChild(cSpend.box); foot.appendChild(cAllow.box); foot.appendChild(cTr.box);
    R.spendTag = cSpend.tag;
    page.appendChild(foot);
    return R;
  }

  function createFlow(host, ctx) {
    const S = { th: ctx && ctx.theme === "light" ? "light" : "dark", reduced: !!(ctx && ctx.reduced), palDirty: false,
      alive: true, raf: 0, last: performance.now(), W: 200, H: 300, dpr: 1, vert: false, sp: 15, pad: 12, stageH: 0 };
    const page = el("div", "pg-flow");
    host.appendChild(page);
    const R = build(page);
    const g = R.canvas.getContext("2d");
    const col = { __proto__: null };
    const nodes = { __proto__: null }, tgt = { __proto__: null };
    const dots = new Map();   // task -> dot
    const prevB = new Map();  // task -> basin (or "other") at the last feed
    const spawn = new Map();  // task -> basin it moved from, for a lane not drawn yet
    const obs = { __proto__: null };           // "from>to" -> moves seen since open (exits count as "x>trunk")
    const flash = { __proto__: null };
    const nums = new Map();   // element -> {cur, to, f}
    let cnt = { __proto__: null }, exits = 0, lastMore = 0, seq = 0, lastOther = { __proto__: null };
    let ro = null;

    // ---- palette from the look's tokens (re-read on a theme change, next frame) ----
    function readPalette() {
      const cs = getComputedStyle(page);
      const get = (name, fb) => cs.getPropertyValue(name).trim() || fb;
      KEYS.forEach(k => {
        col[k] = get(TOKEN[k], "#8E98AC");
        if (R.labels[k]) R.labels[k].box.style.setProperty("--c", col[k]);
      });
      col.mute = get("--fx-text-muted", "#9AA5BA");
    }

    // ---- layout: basins sized by their true count; drawn dots capped per basin ----
    function sz(key, w) {
      const n = cnt[key] || 0, cap = key === "blocked" ? CAP_BLOCKED : CAP;
      const cols = Math.max(1, Math.floor((w - 2 * S.pad) / S.sp));
      const rows = Math.max(1, Math.ceil(Math.min(n, cap) / cols));
      const maxN = Math.max(1, ...KEYS.map(k => cnt[k] || 0));
      const scale = Math.sqrt(n / maxN);
      const rowsH = rows * S.sp + 2 * S.pad;
      return { w, h: S.vert ? Math.max(rowsH, 40 + 30 * scale) : Math.max(rowsH, 60 + 50 * scale) };
    }
    function layout() {
      const W = S.W, H = S.H, T = {};
      if (!S.vert) {
        S.sp = 10; S.pad = 9;
        const bw = clamp(W * 0.1, 84, 128), cy = H * 0.36;
        const fx = { executing: 0.115, verifying: 0.27, auditing: 0.43, closing: 0.59, ready: 0.745, trunk: 0.9 };
        FLOW.forEach(k => {
          const s = sz(k, bw);
          T[k] = { x: clamp(W * fx[k] - s.w / 2, 4, W - s.w - 4), y: cy - s.h / 2, w: s.w, h: s.h };
        });
        // the lower row sits on the canvas floor: its basin labels (two lines, LAB px) end 12 px above the bottom edge
        const LAB = 44;
        const bl = sz("blocked", Math.min(300, W * 0.28));
        T.blocked = { x: clamp(W * 0.22, 4, W - bl.w - 4), y: H - 12 - LAB - 10 - bl.h, w: bl.w, h: bl.h };
        const dfr = sz("deferred", bw * 1.15), rd = T.ready;
        T.deferred = { x: clamp(rd.x + rd.w / 2 - dfr.w / 2, 4, W - dfr.w - 4), y: H - 12 - LAB - 24 - dfr.h, w: dfr.w, h: dfr.h };
        S.stageH = 0;
      } else {
        S.sp = 13; S.pad = 9;
        const cw = clamp(W * 0.36, 120, 150);
        let y = 16;
        FLOW.forEach(k => { const s = sz(k, cw); T[k] = { x: 14, y, w: cw, h: s.h }; y += s.h + 30; });
        const bw = Math.floor((W - 28) * 0.6) - 7, bl = sz("blocked", bw);
        T.blocked = { x: 14, y: y + 70, w: bw, h: bl.h };
        const dw = W - 28 - bw - 14, dfr = sz("deferred", dw);
        T.deferred = { x: 14 + bw + 14, y: y + 70, w: dw, h: dfr.h };
        S.stageH = Math.max(y + 70 + bl.h, y + 70 + dfr.h) + 18;
      }
      KEYS.forEach(k => {
        if (!T[k]) return;
        tgt[k] = T[k];
        if (!nodes[k]) nodes[k] = Object.assign({}, T[k]);
      });
      R.stage.style.height = S.vert ? S.stageH + "px" : "";
    }
    function onResize() {
      S.dpr = Math.min(2, window.devicePixelRatio || 1);
      S.W = Math.max(200, R.stage.clientWidth || 0);
      S.vert = S.W < 720;
      if (!S.vert) R.stage.style.height = "";
      S.H = Math.max(200, R.stage.getBoundingClientRect().height || 0);
      layout();
      R.canvas.width = Math.round(S.W * S.dpr);
      R.canvas.height = Math.round(S.H * S.dpr);
    }
    function nodePt(k, side, f) {
      const r = nodes[k]; if (!r) return { x: 0, y: 0 };
      if (side === "l") return { x: r.x, y: r.y + r.h * f };
      if (side === "r") return { x: r.x + r.w, y: r.y + r.h * f };
      if (side === "t") return { x: r.x + r.w * f, y: r.y };
      return { x: r.x + r.w * f, y: r.y + r.h * f };
    }
    // a channel's curve: the designed anchors when there are some, else a route from the facing sides
    function curve(key) {
      const parts = key.split(">"), a = parts[0], b = parts[1];
      if (!nodes[a] || !nodes[b]) return null;
      let A, B, na, nb;
      const spec = !S.vert ? RIB_H[key] : null;
      if (spec) {
        A = nodePt(spec[0], spec[1], spec[2]); B = nodePt(spec[3], spec[4], spec[5]);
        na = NRM[spec[1]]; nb = NRM[spec[4]];
      } else {
        const ca = { x: nodes[a].x + nodes[a].w / 2, y: nodes[a].y + nodes[a].h / 2 };
        const cb = { x: nodes[b].x + nodes[b].w / 2, y: nodes[b].y + nodes[b].h / 2 };
        const dx = cb.x - ca.x, dy = cb.y - ca.y;
        let sa, sb;
        if (Math.abs(dx) >= Math.abs(dy)) { sa = dx >= 0 ? "r" : "l"; sb = dx >= 0 ? "l" : "r"; }
        else { sa = dy >= 0 ? "b" : "t"; sb = dy >= 0 ? "t" : "b"; }
        A = nodePt(a, sa, 0.5); B = nodePt(b, sb, 0.5); na = NRM[sa]; nb = NRM[sb];
      }
      const d = Math.hypot(B.x - A.x, B.y - A.y), L = Math.min(170, d * 0.5 + 22);
      return { A, B, c1: { x: A.x + na[0] * L, y: A.y + na[1] * L }, c2: { x: B.x + nb[0] * L, y: B.y + nb[1] * L } };
    }
    function slot(key, i) {
      const r = nodes[key], t = tgt[key] || r;
      const cols = Math.max(1, Math.floor((t.w - 2 * S.pad) / S.sp));
      const c = i % cols, row = Math.floor(i / cols);
      const up = key === "blocked" || key === "trunk";
      return {
        x: r.x + S.pad + S.sp / 2 + c * S.sp,
        y: up ? r.y + r.h - S.pad - S.sp / 2 - row * S.sp : r.y + S.pad + S.sp / 2 + row * S.sp,
      };
    }

    // ---- motion: a dot rides its channel when its lane changes stage ----
    function startMove(d, to, key) {
      d.dead = false;
      d.b = to;
      if (S.reduced) { d.mv = null; d.a = 0; return; }  // reduced motion: the dot cross-fades in at its new slot
      d.mv = { p0: { x: d.x, y: d.y }, t0: performance.now() + Math.random() * 220, dur: 900 + Math.random() * 500, key };
      if (!d.init) d.init = true;
    }
    function noteMove(id, p, b) {
      const key = p + ">" + b;
      obs[key] = (obs[key] || 0) + 1;
      if (!S.reduced) flash[key] = 1;
      const d = dots.get(id);
      if (d) startMove(d, b, key); else spawn.set(id, p);
    }
    function noteExit(id, p) {
      exits++;
      const key = p + ">trunk";
      obs[key] = (obs[key] || 0) + 1;
      if (!S.reduced) flash[key] = 1;
      const d = dots.get(id);
      if (d && !d.dead) { d.pour = true; d.seq = ++seq; startMove(d, "trunk", key); }
    }
    function step(d, now, kp) {
      if (d.mv) {
        const m = d.mv;
        if (now < m.t0) return;
        const u = clamp((now - m.t0) / m.dur, 0, 1);
        if (u >= 1) { d.mv = null; d.x = d.tx; d.y = d.ty; d.init = true; return; }
        const rc = curve(m.key), e = ease(u);
        if (rc) { const p = cubic(m.p0, rc.c1, rc.c2, { x: d.tx, y: d.ty }, e); d.x = p.x; d.y = p.y; }
        else { d.x = m.p0.x + (d.tx - m.p0.x) * e; d.y = m.p0.y + (d.ty - m.p0.y) * e; }
        return;
      }
      if (!d.init) { d.x = d.tx; d.y = d.ty; d.init = true; return; }
      d.x += (d.tx - d.x) * kp; d.y += (d.ty - d.y) * kp;
    }

    // ---- the feed: counts, moves, exits, dots ----
    function sync(state) {
      const names = Array.isArray(state.allStages) ? state.allStages : (Array.isArray(state.stages) ? state.stages : []);
      const ofAll = state.ofAll || state.of;
      const key = l => (l.project ? l.project + "/" : "") + l.task;  // two projects can each have a T-1
      const c = { __proto__: null }, other = { __proto__: null }, drawn = { __proto__: null };
      names.forEach(n => {
        const k = state.count(n) || 0;
        if (!k) return;
        const b = BASIN_OF[n];
        if (!b) { other[n] = k; return; }
        c[b] = (c[b] || 0) + k;
        (ofAll(n) || []).forEach(l => { (drawn[b] = drawn[b] || []).push(key(l)); });
      });
      // the trunk: what landed in the last 24 h (the ledger's landings); without that feed, what left the floor since open
      c.trunk = state.landed ? state.landed.lanes : exits;
      cnt = c; lastOther = other;
      const laneMore = 0;
      const now = new Map();
      (state.allLanes || state.lanes || []).forEach(l => { if (!now.has(key(l))) now.set(key(l), BASIN_OF[l.stage] || "other"); });
      const shown = new Set();
      KEYS.forEach(k => { if (k !== "trunk") (drawn[k] || []).slice(0, k === "blocked" ? CAP_BLOCKED : CAP).forEach(id => shown.add(id)); });
      // moves: a lane whose stage changed since the last feed (both stages drawn)
      now.forEach((b, id) => {
        const p = prevB.get(id);
        if (p && p !== b && p !== "other" && b !== "other") noteMove(id, p, b);
      });
      // exits: a lane gone from the list (only when the feed drew every lane, so none was cut off)
      if (prevB.size && !laneMore && !lastMore) {
        prevB.forEach((p, id) => { if (!now.has(id) && p !== "other") noteExit(id, p); });
      }
      // dots: one per drawn lane in a basin; the rest stay as counts
      now.forEach((b, id) => {
        let d = dots.get(id);
        const from = spawn.get(id);
        spawn.delete(id);
        if (b === "other") { if (d && !d.pour) d.dead = true; return; }
        if (!shown.has(id)) { if (d && !d.pour) d.dead = true; return; }
        if (!d) {
          d = { id, b, x: 0, y: 0, tx: 0, ty: 0, mv: null, init: false, a: S.reduced ? 1 : 0, dead: false, pour: false,
            ph: hash(id) * TAU, rank: hash(id), wait: false, seq: 0 };
          dots.set(id, d);
          if (from && from !== "other" && from !== b && nodes[from]) {
            const r = nodes[from];
            d.x = r.x + r.w / 2; d.y = r.y + r.h / 2; d.init = true;
            startMove(d, b, from + ">" + b);
          } else d.b = b;
        } else {
          d.dead = false;
          if (!d.mv && !d.pour) d.b = b;
        }
        d.wait = b === "blocked" || b === "deferred";
      });
      // a dot per lane landed in 24 h, in the trunk's pool (the landings, newest last)
      const landedIds = state.landed ? state.landed.landings.flatMap(x => x.tasks.map(t => "landed:" + t)).slice(-CAP) : [];
      landedIds.forEach((id, i) => {
        let d = dots.get(id);
        if (!d) {
          d = { id, b: "trunk", x: 0, y: 0, tx: 0, ty: 0, mv: null, init: false, a: S.reduced ? 1 : 0, dead: false, pour: false,
            ph: hash(id) * TAU, rank: hash(id), wait: false, seq: i };
          dots.set(id, d);
        }
        d.dead = false; d.seq = i;
        now.set(id, "trunk");
      });
      dots.forEach((d, id) => { if (!now.has(id) && !d.pour) d.dead = true; });
      landedIds.forEach(id => now.delete(id));
      prevB.clear();
      now.forEach((b, id) => prevB.set(id, b));
      lastMore = laneMore;
      S.palDirty = true;  // the page may have been mounted before the Overview joined the document: read the look's colours again
      layout();
      renderText(state);
    }

    // ---- text: real counts, tweened; empty states name the feed the hub does not send ----
    function setNum(elm, v, f) {
      if (v == null || !isFinite(v)) { nums.delete(elm); elm.textContent = "-"; return; }
      const t = nums.get(elm);
      if (!t) { nums.set(elm, { cur: v, to: v, f }); elm.textContent = f(v); }
      else { t.to = v; t.f = f; }
    }
    function missing(key) {
      const m = (lastState && Array.isArray(lastState.missing) ? lastState.missing : []).find(s => String(s).indexOf(key + ":") === 0);
      return m ? String(m).slice(key.length + 1).trim() : "";
    }
    let lastState = null;
    function renderText(state) {
      lastState = state;
      const T = state.tasks, lanes = Number(state.laneTotal) || 0;
      const on = Number(state.onlineCount) || 0, total = Number(state.machineCount) || 0;
      const focus = state.focus && typeof state.focus === "object" ? String(state.focus.task || state.focus.id || "") : "";
      R.subTxt.textContent = lanes + " lanes on " + on + "/" + total + " machines online · " + (Number(state.sessions) || 0) +
        " sessions · " + (focus ? "focus " + focus : "focus not sent");
      R.live.classList.toggle("on", on > 0);
      R.none.classList.toggle("show", lanes === 0);
      if (lanes === 0) R.none.textContent = "No lanes reported by any machine yet. " + seenNote(state);
      setNum(R.kpi.flight.n, lanes, fmt);
      const blocked = cnt.blocked || 0;
      setNum(R.kpi.blocked.n, blocked, fmt);
      R.kpi.blocked.sh.textContent = lanes ? Math.round(100 * blocked / lanes) + "% of lanes" : "";
      setNum(R.kpi.closed.n, T ? T.doneToday : null, fmt);
      const P = window.SampoPages.fmt, L = state.landed;
      setNum(R.kpi.queued.n, L ? L.lanes : null, fmt);
      R.kpi.queued.sh.textContent = L ? "" : "not sent";
      setNum(R.kpi.trains.n, L ? L.count : null, fmt);
      R.kpi.trains.sh.textContent = L ? L.trains + (L.trains === 1 ? " train" : " trains") : "";
      const trains = Array.isArray(state.trains) ? state.trains : [];
      KEYS.forEach(k => setNum(R.labels[k].nv, cnt[k] || 0, fmt));
      // the queue: the next tasks in run order, a type tag and a two-line title each
      setNum(R.qn, T ? T.queued : null, fmt);
      const q = Array.isArray(state.queue) ? state.queue : null;
      // a queue sent with no tasks is a real empty room: it says so with the last report's time
      R.qEmpty.hidden = !!q && q.length > 0;
      R.qB.textContent = q ? "Nothing queued." : "Task list not sent.";
      R.qT.textContent = q ? seenNote(state) : cap(missing("queue") || "no machine sent its next tasks") + ". " + seenNote(state);
      R.qList.replaceChildren(...(q || []).slice(0, 5).map(it => {
        const li = el("li", "t-" + String(it.type || "task").toLowerCase());
        const top = el("div", "pf-qtop");
        // the meta is one line: kind and size, then the state (nowrap, ellipsis); the id sits at the right
        const meta = el("span", "pf-meta");
        meta.append(el("span", "pf-tag", [it.type, it.tier].filter(Boolean).join(" ")));
        const state2 = it.status || it.stage;
        if (state2) meta.append(el("span", "pf-state", state2));
        top.append(meta, el("span", "pf-qid", it.id));
        li.append(top, el("p", "pf-qtt", it.title || it.id));
        return li;
      }));
      // the queue's note: how many of the sent tasks the panel shows, in run order
      R.qNote.textContent = q && q.length ? "Showing the next " + Math.min(5, q.length) + " of " + q.length + " sent, in run order." : "";
      const ms = Array.isArray(state.machines) ? state.machines : [];
      R.mOn.textContent = on + "/" + total;
      R.mList.replaceChildren(...ms.map(m => {
        const li = el("li", m.online ? "on" : "off");
        const sessions = (Number(m.sessions) || 0) + (m.sessions === 1 ? " session" : " sessions");
        const at = P.hhmm(m.seen);
        li.appendChild(el("i"));
        li.appendChild(el("span", null, m.name || "machine"));
        li.appendChild(el("em", null, sessions));
        // an offline machine says so, with its last-seen time (adapt()'s seen), on a line of its own
        li.appendChild(el("em", "mt", m.online ? "online" : "offline" + (at ? " · last seen " + at + " UTC" : "")));
        return li;
      }));
      // daily spend against the cap, each hour's bar
      const D = state.spendDay, sp = P.spend(D);
      R.spendTag.textContent = D && sp.pct !== null ? Math.round(sp.pct) + "% of cap" : "";
      if (D) {
        setNum(R.amt, D.usd, money);
        R.amtOf.textContent = D.cap ? "/ " + money(D.cap).replace(/\.00$/, "") : "";
        R.spFill.style.width = clamp(sp.pct || 0, 0, 100).toFixed(1) + "%";
        const hrs = D.hourly.slice(-16), max = Math.max(0.01, ...hrs);
        R.hours.replaceChildren(...hrs.map(v => { const i = el("i"); i.style.height = Math.max(4, 100 * v / max).toFixed(1) + "%"; return i; }));
        R.tok.replaceChildren(el("span", null, "last 16 h, $ per hour"), el("span", null, "peak " + money(max).replace(/\.\d\d$/, "")));
      } else {
        nums.delete(R.amt); R.amt.textContent = "-";
        R.amtOf.textContent = "";
        R.hours.replaceChildren();
        R.tok.replaceChildren(el("span", null, cap(missing("spendday") || "no machine sent today's spend") + "."));
      }
      // the weekly allowance: used, the projection at the reset, the week gone
      const A = state.allowance, wk = P.week(A);
      R.allowTag.textContent = wk && wk.resetsIn > 0 ? "resets in " + P.dur(wk.resetsIn) : "";
      R.allowBox.hidden = !!A;
      [R.wkBar, R.wkRow, R.goneBar, R.goneRow].forEach(n => { n.hidden = !A; });
      if (A) {
        setNum(R.allow, A.used, v => Math.round(v) + "%");
        R.wkFill.style.width = clamp(A.used, 0, 100).toFixed(1) + "%";
        R.wkMark.style.left = clamp(A.projected !== null ? A.projected : A.used, 0, 100).toFixed(1) + "%";
        R.wkRow.replaceChildren(el("span", null, A.projected !== null ? "projected " + Math.round(A.projected) + "% by reset" : "no projection"),
          el("span", null, wk.fullIn > 0 ? "full in " + P.dur(wk.fullIn) : ""));
        R.goneFill.style.width = clamp((A.gone || 0) * 100, 0, 100).toFixed(1) + "%";
        R.goneRow.replaceChildren(el("span", null, "week elapsed"), el("span", null, A.gone !== null ? Math.round(A.gone * 100) + "% of 7 days" : ""));
      } else {
        nums.delete(R.allow); R.allow.textContent = "-";
        R.allowT.textContent = cap(missing("allowance") || "no machine sent a weekly reading") + ".";
      }
      // landings: the lanes landed in 24 h, with the trains, the left out, the last landing and the minutes per lane
      R.trTag.textContent = trains.length ? "running" : "";
      setNum(R.trNum, L ? L.lanes : null, fmt);
      const cell2 = (k, v) => { const d = el("div"); d.append(el("span", null, k), el("b", null, v)); return d; };
      R.trList.replaceChildren(...(L ? [cell2("Trains", fmt(L.trains)), cell2("Left out", L.leftOut === null ? "no train" : fmt(L.leftOut)),
        cell2("Last landing", L.landings.length ? P.hhmm(L.landings[L.landings.length - 1].at) + " UTC" : "none"),
        cell2("Minutes per lane", L.minPerLane === null ? "unknown" : fmt(L.minPerLane) + " min")]
        : [cell2("Landed, 24 h", "not sent")]));
      // the stage's caption for stages it does not draw
      const oth = Object.keys(lastOther).map(n => n + " " + lastOther[n]);
      R.other.textContent = oth.length ? "Stages not drawn: " + oth.join(", ") + "." : "";
    }

    // ---- channels, basins, dots, labels ----
    function pillFor(key) {
      if (!R.pills[key]) { const p = el("div", "pf-pill"); R.labs.appendChild(p); R.pills[key] = p; }
      return R.pills[key];
    }
    function draw(now) {
      const W = S.W, H = S.H;
      g.setTransform(S.dpr, 0, 0, S.dpr, 0, 0);
      g.clearRect(0, 0, W, H);
      // the line itself: every route a lane can take, drawn faint, so the basins read as one pipeline before any move is seen
      Object.keys(RIB_H).forEach(key => {
        if (obs[key] || S.vert) return;
        const parts = key.split(">"), a = parts[0], b = parts[1];
        if (!nodes[a] || !nodes[b] || !col[a] || !col[b] || !(cnt[a] || cnt[b])) return;
        const rc = curve(key); if (!rc) return;
        const grad = g.createLinearGradient(rc.A.x, rc.A.y, rc.B.x, rc.B.y);
        grad.addColorStop(0, rgba(col[a], 0.16)); grad.addColorStop(1, rgba(col[b], 0.16));
        g.beginPath(); g.moveTo(rc.A.x, rc.A.y);
        g.bezierCurveTo(rc.c1.x, rc.c1.y, rc.c2.x, rc.c2.y, rc.B.x, rc.B.y);
        g.lineWidth = 10; g.lineCap = "butt"; g.strokeStyle = grad; g.stroke();
      });
      Object.keys(obs).forEach(key => {
        const parts = key.split(">"), a = parts[0], b = parts[1];
        if (!nodes[a] || !nodes[b] || !col[a] || !col[b]) return;
        const rc = curve(key); if (!rc) return;
        const n = obs[key], fl = flash[key] || 0;
        const w = Math.min(40, 3 + 4.6 * Math.sqrt(n));
        const grad = g.createLinearGradient(rc.A.x, rc.A.y, rc.B.x, rc.B.y);
        const aa = 0.2 + fl * 0.3;
        grad.addColorStop(0, rgba(col[a], aa)); grad.addColorStop(1, rgba(col[b], aa));
        g.beginPath(); g.moveTo(rc.A.x, rc.A.y);
        g.bezierCurveTo(rc.c1.x, rc.c1.y, rc.c2.x, rc.c2.y, rc.B.x, rc.B.y);
        g.lineWidth = w; g.lineCap = "butt"; g.strokeStyle = grad; g.stroke();
        g.lineWidth = 1; g.strokeStyle = rgba(col[b], 0.6); g.stroke();
        const mid = cubic(rc.A, rc.c1, rc.c2, rc.B, 0.5);
        const p = pillFor(key);
        const px = S.vert ? mid.x + 52 : mid.x;
        p.style.transform = "translate(" + px.toFixed(1) + "px," + mid.y.toFixed(1) + "px) translate(-50%,-50%)";
        p.style.color = col[b];
        p.textContent = fmt(n);
        p.style.opacity = "1";
      });
      KEYS.forEach(k => {
        const r = nodes[k]; if (!r || !col[k]) return;
        g.beginPath(); roundRect(g, r.x - 5, r.y - 5, r.w + 10, r.h + 10, 15);
        g.fillStyle = rgba(col[k], S.th === "dark" ? 0.08 : 0.07); g.fill();
        g.lineWidth = 1; g.strokeStyle = rgba(col[k], 0.38); g.stroke();
      });
      // the parked lanes sit on a siding: a rail with sleepers and a bumper, a connector from landing
      const dfr = nodes.deferred, rd = nodes.ready;
      if (dfr && rd && !S.vert && col.deferred) {
        const ry = dfr.y + dfr.h + 9, x0 = dfr.x - 14, x1 = dfr.x + dfr.w + 14;
        g.strokeStyle = rgba(col.deferred, 0.55); g.lineWidth = 1.4;
        g.beginPath(); g.moveTo(x0, ry); g.lineTo(x1, ry); g.moveTo(x0, ry + 3.5); g.lineTo(x1, ry + 3.5); g.stroke();
        g.lineWidth = 1; g.strokeStyle = rgba(col.deferred, 0.3); g.beginPath();
        for (let x = x0 + 4; x < x1 - 6; x += 8) { g.moveTo(x, ry - 2); g.lineTo(x, ry + 5.5); }
        g.stroke();
        g.fillStyle = rgba(col.deferred, 0.7); g.fillRect(x1 - 2, ry - 7, 3, 16);
        g.strokeStyle = rgba(col.deferred, 0.35); g.lineWidth = 1; g.beginPath();
        g.moveTo(rd.x + rd.w / 2, rd.y + rd.h + 5); g.lineTo(rd.x + rd.w / 2, dfr.y - 5); g.stroke();
      }
      const rad = S.vert ? 3 : 3.1;
      dots.forEach(d => {
        if (d.a <= 0.01) return;
        let x = d.x, y = d.y;
        if (!d.mv && !S.reduced) { x += Math.sin(now * 0.0009 + d.ph) * 0.6; y += Math.cos(now * 0.0011 + d.ph) * 0.6; }
        const c = d.pour ? col.trunk : (col[d.b] || col.executing);
        if (!c) return;
        const a = clamp(d.a, 0, 1);
        if (d.wait && !d.dead) {
          g.beginPath(); g.arc(x, y, rad + 0.8, 0, TAU); g.lineWidth = 1.2; g.strokeStyle = rgba(c, 0.95 * a); g.stroke();
          g.beginPath(); g.arc(x, y, rad * 0.36, 0, TAU); g.fillStyle = rgba(c, 0.9 * a); g.fill();
        } else {
          g.beginPath(); g.arc(x, y, rad, 0, TAU); g.fillStyle = rgba(c, 0.95 * a); g.fill();
        }
      });
    }
    function placeLabels() {
      KEYS.forEach(k => {
        const r = nodes[k], lab = R.labels[k]; if (!r || !lab) return;
        let lx = r.x, ly = r.y - 50;
        if (!S.vert) {
          if (k === "blocked") ly = r.y + r.h + 10;
          if (k === "deferred") { lx = r.x - 14; ly = r.y + r.h + 24; }
        } else {
          if (k === "blocked" || k === "deferred") ly = r.y - 50;
          else { lx = r.x + r.w + 12; ly = r.y + r.h / 2 - 22; }
        }
        lab.box.style.transform = "translate(" + lx.toFixed(1) + "px," + ly.toFixed(1) + "px)";
      });
    }

    // ---- the frame loop ----
    function frame(now) {
      if (!S.alive) return;
      const dt = clamp((now - S.last) / 1000, 0, 0.05);
      S.last = now;
      if (S.palDirty) { S.palDirty = false; readPalette(); }
      const kr = 1 - Math.exp(-dt * 6), kp = 1 - Math.exp(-dt * 7), fade = 1 - Math.exp(-dt * (S.reduced ? 14 : 6));
      KEYS.forEach(k => {
        const n = nodes[k], t = tgt[k]; if (!n || !t) return;
        n.x += (t.x - n.x) * kr; n.y += (t.y - n.y) * kr; n.w += (t.w - n.w) * kr; n.h += (t.h - n.h) * kr;
      });
      const bucket = { __proto__: null };
      KEYS.forEach(k => { bucket[k] = []; });
      dots.forEach(d => { if (!d.dead && bucket[d.b]) bucket[d.b].push(d); });
      KEYS.forEach(k => {
        const list = bucket[k];
        if (k === "trunk") list.sort((a, b) => (a.seq || 0) - (b.seq || 0));
        else list.sort((a, b) => a.rank - b.rank);
        if (k === "trunk") list.slice(CAP).forEach(d => { d.dead = true; });  // the pool shows the first few; the count is exact
        list.forEach((d, i) => { const s = slot(k, i); d.tx = s.x; d.ty = s.y; });
      });
      dots.forEach((d, id) => {
        step(d, now, kp);
        d.a += ((d.dead ? 0 : 1) - d.a) * fade;
        if (d.dead && d.a < 0.02) dots.delete(id);
      });
      Object.keys(flash).forEach(k => { flash[k] *= Math.exp(-dt * 1.4); if (flash[k] < 0.01) delete flash[k]; });
      draw(now);
      placeLabels();
      nums.forEach((t, elm) => {
        if (S.reduced || Math.abs(t.to - t.cur) < 0.5) t.cur = t.to;
        else t.cur += (t.to - t.cur) * (1 - Math.exp(-dt * 7));
        const s = t.f(t.cur);
        if (elm.textContent !== s) elm.textContent = s;
      });
      S.raf = requestAnimationFrame(frame);
    }

    readPalette();
    ro = new ResizeObserver(() => { if (S.alive) onResize(); });
    onResize();
    ro.observe(R.stage);
    S.raf = requestAnimationFrame(frame);

    return {
      update(state) { if (S.alive && state) sync(state); },
      theme(ctx) {
        S.th = ctx && ctx.theme === "light" ? "light" : "dark";
        S.reduced = !!(ctx && ctx.reduced);
        S.palDirty = true;
      },
      destroy() {
        S.alive = false;
        cancelAnimationFrame(S.raf);
        if (ro) ro.disconnect();
        page.remove();
        dots.clear(); nums.clear();
      },
    };
  }

  let inst = null;
  window.SampoPages.register({
    id: "flow",
    name: "Flow",
    blurb: "Lanes as a river: each stage is a basin of dots, the moves seen are channels, and lanes that leave the list pour into the off-the-floor pool.",
    mount(root, ctx) {
      if (inst) { inst.destroy(); inst = null; }
      inst = createFlow(root, ctx || {});
    },
    update(state, prev, ctx) {
      if (inst) inst.update(state);
    },
    theme(ctx) {
      if (inst) inst.theme(ctx || {});
    },
    unmount() {
      if (inst) inst.destroy();
      inst = null;
    },
  });
})();
