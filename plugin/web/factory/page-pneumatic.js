/* page-pneumatic.js: the pneumatic look's Overview page (T-13761). Each lane is a capsule shot through a pipe network between
   stage chambers; a dial in each chamber reads its occupancy. A capsule travels its pipe when its lane changes stage, and a
   count tweens when it changes. Every number comes from the state adapt() builds; a field the hub does not send shows the
   state.missing line that names its feed. Nodes only (no markup strings, no style attributes), colours from --fx-* tokens. */
(function () {
  "use strict";
  if (!window.SampoPages) return;

  const NS = "http://www.w3.org/2000/svg";
  const ORDER = ["building", "verify", "review", "closing", "ready", "trunk", "blocked", "deferred"];
  const LABEL = { __proto__: null, building: "Building", verify: "Verifying", review: "Review", closing: "Closing", ready: "Ready",
    trunk: "Trunk", blocked: "Blocked", deferred: "Waiting" };
  // the hub's stage names -> a chamber. A stage not listed has no chamber: its lanes are counted as other.
  const MAP = { __proto__: null, building: "building", executing: "building", verify: "verify", verifying: "verify", review: "review",
    auditing: "review", documenting: "review", "in train": "closing", gating: "closing", closing: "closing", ready: "ready",
    landing: "trunk", landed: "trunk", trunk: "trunk", blocked: "blocked", parked: "deferred", deferred: "deferred",
    planning: "deferred", captured: "deferred" };  // waiting: parked, deferred and the lanes still being planned
  // pipes: [from, to, bow x (fraction of width), bow y (fraction of height)]
  const DESK_PIPES = [["building", "verify", 0, 0], ["verify", "review", 0, 0], ["review", "closing", 0, 0],
    ["closing", "ready", 0, 0], ["ready", "trunk", 0, 0], ["closing", "trunk", 0, -0.5], ["building", "blocked", -0.02, 0.1],
    ["blocked", "building", 0.07, 0.08], ["ready", "deferred", 0.02, 0]];
  const MOB_PIPES = [["building", "verify", 0, 0], ["verify", "review", 0, 0], ["review", "closing", 0, 0],
    ["closing", "ready", 0, 0], ["ready", "trunk", 0, 0], ["building", "blocked", 0, 0], ["blocked", "building", 0.03, 0],
    ["ready", "deferred", 0, 0]];
  const CAP_W = 10, CAP_H = 5, PANEL_KEYS = ["spend", "allow", "trunk", "queue"];

  const h = (tag, cls, text) => {
    const e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text !== undefined && text !== null) e.textContent = String(text);
    return e;
  };
  const sv = (tag, attrs, parent) => {
    const e = document.createElementNS(NS, tag);
    for (const k of Object.keys(attrs || {})) e.setAttribute(k, String(attrs[k]));
    if (parent) parent.appendChild(e);
    return e;
  };
  const int = (n) => Math.round(Number(n) || 0).toLocaleString("en-US");
  const money = (n) => "$" + (Number(n) || 0).toLocaleString("en-US", { minimumFractionDigits: 2, maximumFractionDigits: 2 });
  const pct = (n) => Math.round(Number(n) || 0) + "%";
  const plural = (n, a, b) => (n === 1 ? a : b);
  const missing = (state, key) => (Array.isArray(state.missing) && state.missing.find((m) => m.indexOf(key + ":") === 0)) || (key + ": not sent by the hub");

  // the chamber grid: desktop places five chambers on one line with a trunk vault and two side chambers; the phone stacks rows
  function layout(W, H) {
    const P = { __proto__: null };
    if (W >= 720) {
      const y = H * 0.36, cw = 118, ch = 120;
      const xs = { building: 0.09, verify: 0.265, review: 0.44, closing: 0.615, ready: 0.79 };
      for (const k of Object.keys(xs)) P[k] = { x: W * xs[k], y, w: cw, h: ch };
      P.trunk = { x: W * 0.93, y, w: 120, h: ch + 20 };
      P.blocked = { x: W * 0.3, y: H * 0.8, w: Math.min(W * 0.36, 380), h: 76 };
      P.deferred = { x: W * 0.8, y: H * 0.82, w: 180, h: 56 };
      return { P, pipes: DESK_PIPES };
    }
    const pad = 14, gap = 10, cw = (W - 2 * pad - 2 * gap) / 3, ch = 96;
    const r2 = H * 0.37, r3 = H * 0.64;
    const col = (i) => pad + cw / 2 + i * (cw + gap);
    P.blocked = { x: W / 2, y: H * 0.11, w: W - 2 * pad, h: 84 };
    P.building = { x: col(0), y: r2, w: cw, h: ch };
    P.verify = { x: col(1), y: r2, w: cw, h: ch };
    P.review = { x: col(2), y: r2, w: cw, h: ch };
    P.trunk = { x: col(0), y: r3, w: cw, h: ch };
    P.ready = { x: col(1), y: r3, w: cw, h: ch };
    P.closing = { x: col(2), y: r3, w: cw, h: ch };
    P.deferred = { x: W / 2, y: H * 0.88, w: W * 0.56, h: 56 };
    return { P, pipes: MOB_PIPES };
  }

  function quad(a, c, b, t) {
    const u = 1 - t;
    return { x: u * u * a.x + 2 * u * t * c.x + t * t * b.x, y: u * u * a.y + 2 * u * t * c.y + t * t * b.y };
  }

  // the week so far: used % from the week's start to now (solid), its projection to the reset (dashed), the 100% line, and a
  // line at the share of the week gone; a reading sits at its share of the week so far, the same scale as the meter above
  function weekChart(A) {
    const W = 200, H = 70, gone = A.gone !== null ? Math.max(0, Math.min(1, A.gone)) : 1;
    const ser = A.series.length > 1 ? A.series : [0, A.used];
    const top = Math.max(100, A.used, A.projected || 0, ...ser) * 1.05;
    const y = (v) => H - 3 - (Math.max(0, v) / top) * (H - 6);
    const svg = sv("svg", { viewBox: `0 0 ${W} ${H}`, preserveAspectRatio: "none", class: "pg-wsvg", "aria-hidden": "true" });
    sv("line", { x1: 0, x2: W, y1: y(100).toFixed(1), y2: y(100).toFixed(1), class: "wk-lim" }, svg);
    const pts = ser.map((v, i) => [(ser.length > 1 ? i / (ser.length - 1) : 0) * gone * W, y(v)]);
    const d = pts.map((p, i) => (i ? "L" : "M") + p[0].toFixed(1) + " " + p[1].toFixed(1)).join("");
    const last = pts[pts.length - 1];
    sv("path", { d: d + `L${last[0].toFixed(1)} ${H}L0 ${H}Z`, class: "wk-area" }, svg);
    sv("path", { d, class: "wk-line" }, svg);
    if (A.projected !== null) sv("path", { d: `M${last[0].toFixed(1)} ${last[1].toFixed(1)}L${W} ${y(A.projected).toFixed(1)}`, class: "wk-proj" }, svg);
    sv("line", { x1: (gone * W).toFixed(1), x2: (gone * W).toFixed(1), y1: 0, y2: H, class: "wk-now" }, svg);
    return svg;
  }

  // the capsule slot: fills from the chamber's bottom up; on the phone the top 24 px hold the label and dial
  function slotOf(P, stage, idx, inside) {
    const r = P[stage];
    if (!r) return null;
    const cols = Math.max(1, Math.floor((r.w - 14) / 13));
    const top = inside ? 24 : 0;
    const rows = Math.max(1, Math.floor((r.h - 14 - top) / 8));
    const col = idx % cols, row = Math.floor(idx / cols);
    if (row >= rows) return null;
    return { x: r.x - r.w / 2 + 8 + col * 13, y: r.y + r.h / 2 - 8 - row * 8 };
  }

  // a pipe leaves each chamber's edge on the line between the two centres, bowed by its control offset
  function clipPoint(r, toward) {
    const dx = toward.x - r.x, dy = toward.y - r.y;
    const tx = dx ? (r.w / 2) / Math.abs(dx) : Infinity, ty = dy ? (r.h / 2) / Math.abs(dy) : Infinity;
    const t = Math.min(tx, ty, 1);
    return { x: r.x + dx * t, y: r.y + dy * t };
  }
  function pipeGeom(P, pipes, W, H, from, to) {
    const hit = pipes.find((p) => p[0] === from && p[1] === to) || [from, to, 0, 0];
    const a = clipPoint(P[from], P[to]), b = clipPoint(P[to], P[from]);
    const mid = { x: (a.x + b.x) / 2, y: (a.y + b.y) / 2 };
    return { a, b, c: { x: mid.x + hit[2] * W, y: mid.y + hit[3] * H } };
  }

  function arcPath(rad) {
    const a0 = (-120 - 90) * Math.PI / 180, a1 = (120 - 90) * Math.PI / 180;
    const x0 = rad * Math.cos(a0), y0 = rad * Math.sin(a0), x1 = rad * Math.cos(a1), y1 = rad * Math.sin(a1);
    return `M${x0.toFixed(2)} ${y0.toFixed(2)} A${rad} ${rad} 0 1 1 ${x1.toFixed(2)} ${y1.toFixed(2)}`;
  }

  const page = {
    id: "pneumatic",
    name: "Pneumatic",
    blurb: "Lanes are capsules shot through pipes between pressure chambers; dials read occupancy, the trunk vault stacks landings.",

    mount(root, ctx) {
      this.ctx = ctx;
      this.state = null;
      this.caps = new Map();
      this.holders = new Set();
      this.chambers = { __proto__: null };
      this.kpi = {};
      this.panels = {};
      this.inside = false;

      const top = h("div", "pg-pneumatic");
      this.el = top;

      const head = h("div", "pg-head");
      const brand = h("div", "pg-brand");
      brand.appendChild(h("h1", "pg-title", "Pneumatic line"));
      this.subEl = h("p", "pg-sub");
      this.focusEl = h("p", "pg-focus");
      brand.append(this.subEl, this.focusEl);
      head.appendChild(brand);
      for (const [k, label] of [["flight", "In flight"], ["blocked", "Blocked"], ["closed", "Closed today"],
        ["trunk", "Landed, 24 h"], ["trains", "Landings, 24 h"]]) {
        const dl = h("dl", "pg-kpi");
        const num = h("span", "pg-num", "0");
        const sub = h("small", "pg-subnum", "");
        dl.append(h("dt", "", label), h("dd", "", null));
        dl.lastChild.append(num, sub);
        head.appendChild(dl);
        this.kpi[k] = { num, sub, holder: {} };
      }
      top.appendChild(head);

      this.boardEl = h("div", "pg-board");
      this.svg = sv("svg", { role: "img", "aria-label": "Pipe network: lanes travel between stage chambers", viewBox: "0 0 100 100" });
      this.boardEl.appendChild(this.svg);
      this.layers = { pipes: sv("g", {}, this.svg), chambers: sv("g", {}, this.svg), caps: sv("g", {}, this.svg), labels: sv("g", {}, this.svg) };
      top.appendChild(this.boardEl);

      this.legend = h("div", "pg-legend");
      this.legend.append(h("span", "", "capsule = one lane"),
        h("span", "", "needle = chamber occupancy, against the fullest chamber"),
        h("span", "", "a capsule through a pipe = a lane that changed stage"));
      this.otherEl = h("span", "pg-other", "");
      this.legend.appendChild(this.otherEl);
      top.appendChild(this.legend);

      const machineRow = h("div", "pg-machines");
      this.machinesEl = h("div", "pg-chips");
      machineRow.append(h("span", "pg-lbl", "Machines"), this.machinesEl);
      top.appendChild(machineRow);

      const panels = h("div", "pg-panels");
      const titles = { spend: "Daily spend", allow: "Weekly allowance", trunk: "Landings", queue: "Queue" };
      for (const key of PANEL_KEYS) {
        const sec = h("section", "pg-panel");
        const hd = h("h2", "");
        const right = h("span", "pg-right", "");
        hd.append(h("span", "", titles[key]), right);
        const big = h("div", "pg-big");
        const num = h("span", "", "");
        const sub = h("small", "", "");
        big.append(num, sub);
        const body = h("div", "pg-body");
        sec.append(hd, big, body);
        panels.appendChild(sec);
        this.panels[key] = { right, num, sub, body };
      }
      top.appendChild(panels);
      root.appendChild(top);

      this.buildStatic();
      this.onResize();
      this.ro = new ResizeObserver(() => this.onResize());
      this.ro.observe(this.boardEl);
      this.theme(ctx);
    },

    buildStatic() {
      const L = this.layers;
      for (const k of ORDER) {
        const g = sv("g", { class: "ch st-" + k + (k === "blocked" ? " jam" : "") }, L.chambers);
        const body = sv("rect", { rx: 16, ry: 16, class: "body" }, g);
        const tint = sv("rect", { rx: 16, ry: 16, class: "tint" }, g);
        const glint = sv("rect", { rx: 14, ry: 14, class: "glint" }, g);
        const dial = sv("g", { class: "dial st-" + k }, L.labels);
        const arc = sv("path", { class: "arc" }, dial);
        const needle = sv("line", { x1: 0, y1: 0, x2: 0, y2: -13, class: "needle" }, dial);
        sv("circle", { r: 2.4, class: "hub" }, dial);
        const lab = sv("text", { class: "lab st-" + k }, L.labels);
        lab.textContent = LABEL[k].toUpperCase();
        const cnt = sv("text", { class: "cnt" }, L.labels);
        cnt.textContent = "0";
        const more = sv("text", { class: "more" }, L.labels);
        this.chambers[k] = { g, body, tint, glint, dial, arc, needle, lab, cnt, more, angle: -120, holder: {}, needleHolder: {} };
      }
    },

    onResize() {
      if (!this.boardEl) return;
      const W = Math.max(240, this.boardEl.clientWidth), H = Math.max(300, this.boardEl.clientHeight);
      this.W = W; this.H = H;
      this.inside = W < 720;
      this.el.classList.toggle("vert", this.inside);
      this.svg.setAttribute("viewBox", `0 0 ${W} ${H}`);
      const lay = layout(W, H);
      this.P = lay.P; this.pipes = lay.pipes;
      this.drawPipes();
      this.placeChambers();
      this.caps.forEach((rec) => {
        const s = rec.stage ? slotOf(this.P, rec.stage, rec.idx, this.inside) : null;
        if (s) { rec.target = s; if (!rec.cancel) this.moveCap(rec, s); }
      });
      // a chamber's room changed with the board: the last state is placed again, so it fills what the new size holds
      if (this.state && this.ctx) this.update(this.state, null, this.ctx);
    },

    drawPipes() {
      this.layers.pipes.replaceChildren();
      for (const [from, to] of this.pipes) {
        if (!this.P[from] || !this.P[to]) continue;
        const g = pipeGeom(this.P, this.pipes, this.W, this.H, from, to);
        const d = `M${g.a.x.toFixed(1)} ${g.a.y.toFixed(1)} Q${g.c.x.toFixed(1)} ${g.c.y.toFixed(1)} ${g.b.x.toFixed(1)} ${g.b.y.toFixed(1)}`;
        const grp = sv("g", { class: "pipe" }, this.layers.pipes);
        sv("path", { d, class: "pipe-o" }, grp);
        sv("path", { d, class: "pipe-i" }, grp);
        sv("path", { d, class: "pipe-h" }, grp);
      }
    },

    placeChambers() {
      const vert = this.inside;
      for (const k of ORDER) {
        const r = this.P[k], c = this.chambers[k];
        if (!r || !c) continue;
        const x0 = r.x - r.w / 2, y0 = r.y - r.h / 2;
        for (const s of [c.body, c.tint]) {
          s.setAttribute("x", x0.toFixed(1)); s.setAttribute("y", y0.toFixed(1));
          s.setAttribute("width", r.w); s.setAttribute("height", r.h);
        }
        c.glint.setAttribute("x", (x0 + 2).toFixed(1)); c.glint.setAttribute("y", (y0 + 2).toFixed(1));
        c.glint.setAttribute("width", r.w - 4); c.glint.setAttribute("height", r.h - 4);
        c.lab.setAttribute("x", (vert ? x0 + 8 : x0).toFixed(1));
        c.lab.setAttribute("y", (vert ? y0 + 16 : y0 - 18).toFixed(1));
        const by = r.y + r.h / 2 + (vert ? 22 : 26);
        c.cnt.setAttribute("x", x0.toFixed(1)); c.cnt.setAttribute("y", by.toFixed(1));
        c.more.setAttribute("x", (x0 + r.w).toFixed(1)); c.more.setAttribute("y", by.toFixed(1));
        c.more.setAttribute("text-anchor", "end");
        const dx = r.x + r.w / 2 - 12, dy = vert ? y0 + 18 : y0 - 20, sc = vert ? 0.72 : 1;
        c.dial.setAttribute("transform", `translate(${dx.toFixed(1)} ${dy.toFixed(1)}) scale(${sc})`);
        c.arc.setAttribute("d", arcPath(14));
        this.setNeedle(k, c.angle);
      }
    },

    setNeedle(k, deg) {
      const c = this.chambers[k];
      if (!c) return;
      c.angle = deg;
      const rad = (deg - 90) * Math.PI / 180;
      c.needle.setAttribute("x2", (13 * Math.cos(rad)).toFixed(2));
      c.needle.setAttribute("y2", (13 * Math.sin(rad)).toFixed(2));
    },

    moveCap(rec, p) {
      rec.el.setAttribute("transform", `translate(${(p.x - CAP_W / 2).toFixed(1)} ${(p.y - CAP_H / 2).toFixed(1)})`);
    },

    stopAnim(rec) {
      if (rec.cancel) { rec.cancel(); rec.cancel = null; }
    },

    // a capsule shot down its pipe from the chamber it left to the one it joined (1.1 s)
    travel(rec, from, to) {
      const g = pipeGeom(this.P, this.pipes, this.W, this.H, from, to);
      this.stopAnim(rec);
      let t0 = null, raf = 0, alive = true;
      const step = (now) => {
        if (!alive) return;
        if (t0 === null) t0 = now;
        const k = Math.min(1, (now - t0) / 1100);
        const e = k < 0.5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2;
        this.moveCap(rec, quad(g.a, g.c, g.b, e));
        if (k < 1) raf = requestAnimationFrame(step);
        else { rec.cancel = null; this.moveCap(rec, rec.target); }
      };
      raf = requestAnimationFrame(step);
      rec.cancel = () => { alive = false; cancelAnimationFrame(raf); };
    },

    // reduced motion: the capsule cross-fades into its new chamber instead of travelling
    fade(rec, p) {
      this.stopAnim(rec);
      rec.el.style.transition = "none";
      rec.el.style.opacity = "0";
      this.moveCap(rec, p);
      requestAnimationFrame(() => {
        rec.el.style.transition = "opacity 300ms ease";
        rec.el.style.opacity = "1";
      });
    },

    // a number or needle eases to its value over dur ms; reduced motion sets it at once
    tween(holder, to, dur, onFrame) {
      if (holder._cancel) holder._cancel();
      this.holders.add(holder);
      const from = typeof holder._v === "number" ? holder._v : to;
      if ((this.ctx && this.ctx.reduced) || from === to) { holder._v = to; holder._cancel = null; onFrame(to); return; }
      let t0 = null, raf = 0, alive = true;
      const step = (now) => {
        if (!alive) return;
        if (t0 === null) t0 = now;
        const k = Math.min(1, (now - t0) / dur);
        holder._v = k < 1 ? from + (to - from) * (1 - Math.pow(1 - k, 3)) : to;
        onFrame(holder._v);
        if (k < 1) raf = requestAnimationFrame(step);
        else holder._cancel = null;
      };
      raf = requestAnimationFrame(step);
      holder._cancel = () => { alive = false; cancelAnimationFrame(raf); };
    },

    setKpi(k, to, fmt) {
      const K = this.kpi[k];
      this.tween(K.holder, to, 600, (v) => { K.num.textContent = (fmt || int)(v); });
    },

    update(state, prev, ctx) {
      this.ctx = ctx;
      if (!this.P || !state) return;
      this.state = state;
      const reduced = !!ctx.reduced;

      // chamber counts: the hub's stage totals, mapped to a chamber; the rest are counted as other
      const counts = { __proto__: null }, shown = { __proto__: null };
      ORDER.forEach((k) => { counts[k] = 0; shown[k] = 0; });
      const otherNames = [];
      (state.allStages || state.stages || []).forEach((s) => {
        const k = MAP[s], n = typeof state.count === "function" ? Number(state.count(s)) || 0 : 0;
        if (k) counts[k] += n;
        else if (n) otherNames.push(`${s} ${int(n)}`);
      });
      // the trunk vault holds what landed in the last 24 h (the ledger's landings), a capsule each
      const landedCaps = state.landed ? state.landed.landings.flatMap((x) => x.tasks.map((t) => ({ task: "landed:" + t, stage: "landed" }))) : [];
      const inFlightTrunk = counts.trunk;
      if (state.landed) counts.trunk = state.landed.lanes;
      const mapped = ORDER.reduce((a, k) => a + counts[k], 0) - (state.landed ? counts.trunk - inFlightTrunk : 0);
      const otherN = Math.max(0, (Number(state.laneTotal) || 0) - mapped);
      this.otherEl.textContent = otherN > 0 ? `${int(otherN)} in stages with no chamber${otherNames.length ? ": " + otherNames.join(", ") : ""}` : "";

      // capsules: the drawn lanes (capped by the adapter), placed in their chamber's slots
      const prevStage = new Map();
      if (prev && Array.isArray(prev.allLanes)) prev.allLanes.forEach((l) => { if (l && l.task) prevStage.set(l.task, MAP[l.stage] || null); });
      const seen = new Set();
      (state.allLanes || state.lanes || []).concat(landedCaps).forEach((l) => {
        const k = MAP[l.stage];
        if (!k || !l.task) return;
        const id = (l.project ? l.project + "/" : "") + l.task;  // two projects can each have a T-1
        if (seen.has(id)) return;
        const idx = shown[k];
        const slot = slotOf(this.P, k, idx, this.inside);
        if (!slot) return;
        shown[k]++;
        seen.add(id);
        let rec = this.caps.get(id);
        const fresh = !rec;
        if (fresh) {
          rec = { el: sv("rect", { width: CAP_W, height: CAP_H, rx: 3, class: "cap" }, this.layers.caps), stage: null, idx: 0, cancel: null, target: null };
          this.caps.set(id, rec);
        }
        const from = rec.stage;
        rec.stage = k; rec.idx = idx; rec.target = slot;
        rec.el.setAttribute("class", "cap st-" + k);
        if (fresh) {
          if (prev && !reduced) this.fade(rec, slot); else { this.stopAnim(rec); this.moveCap(rec, slot); }
        } else if (from !== k) {
          if (prev && !reduced && from) this.travel(rec, from, k);
          else this.fade(rec, slot);
        } else if (!rec.cancel) {
          this.moveCap(rec, slot);
        }
      });
      this.caps.forEach((rec, id) => {
        if (!seen.has(id)) { this.stopAnim(rec); rec.el.remove(); this.caps.delete(id); }
      });

      // chambers: count, the "+N more" for capsules not drawn, the needle against the fullest chamber
      const max = Math.max(1, ...ORDER.map((k) => counts[k]));
      for (const k of ORDER) {
        const c = this.chambers[k], n = counts[k];
        this.tween(c.holder, n, 600, (v) => { c.cnt.textContent = int(v); });
        const m = n - shown[k];
        c.more.textContent = m > 0 ? `+${int(m)} more` : "";
        const to = -120 + 240 * Math.min(1, n / max);
        this.tween(c.needleHolder, to, 900, (v) => this.setNeedle(k, v));
      }

      // KPI row: the hub's numbers; a value it does not send reads as a dash with its feed named
      const trunk = counts.trunk, blocked = counts.blocked;
      const flight = Math.max(0, (Number(state.laneTotal) || 0) - inFlightTrunk);  // the landed lanes are no longer in the hub's list
      const trains = Array.isArray(state.trains) ? state.trains : [];
      this.setKpi("flight", flight);
      this.setKpi("blocked", blocked);
      this.kpi.blocked.sub.textContent = flight ? pct((100 * blocked) / flight) + " of in flight" : "";
      if (state.tasks) {
        this.setKpi("closed", Number(state.tasks.doneToday) || 0);
        this.kpi.closed.sub.textContent = "done today, by machine";
      } else {
        this.kpi.closed.num.textContent = "—";
        this.kpi.closed.sub.textContent = "no done count sent";
      }
      const L = state.landed;
      if (L) {
        this.setKpi("trunk", L.lanes);
        this.kpi.trunk.sub.textContent = "lanes";
        this.setKpi("trains", L.count);
        this.kpi.trains.sub.textContent = int(L.trains) + plural(L.trains, " train", " trains");
      } else {
        this.kpi.trunk.num.textContent = "—";
        this.kpi.trunk.sub.textContent = "not sent";
        this.setKpi("trains", trains.length);
        this.kpi.trains.sub.textContent = "running now";
      }

      // the headline: real totals; focus is null in the adapter, so its feed is named
      const total = Number(state.laneTotal) || 0, mc = Number(state.machineCount) || 0;
      this.subEl.textContent = total
        ? `${int(total)} ${plural(total, "lane", "lanes")} on ${int(state.onlineCount)} of ${int(mc)} ${plural(mc, "machine", "machines")} online`
        : mc ? `no lanes on ${int(mc)} ${plural(mc, "machine", "machines")}` : "no machine reporting yet";
      if (state.focus) {
        this.focusEl.textContent = `Focus ${state.focus.id || "-"} · ${window.SampoPages.fmt.focusLine(state.focus)}`;
      } else {
        this.focusEl.textContent = missing(state, "focus");
      }

      this.paintMachines(state);
      this.paintPanels(state, { trunk, trains });
    },

    paintMachines(state) {
      const ms = Array.isArray(state.machines) ? state.machines : [];
      const chips = ms.slice(0, 8).map((m) => {
        const chip = h("span", "pg-chip" + (m.online ? " on" : ""));
        // an offline machine says so, with its last report and the sessions it reported
        chip.append(h("span", "dot", ""), h("span", "nm", m.name || "unnamed"),
          h("span", "", `${int(m.sessions)} ${plural(m.sessions, "session", "sessions")}`));
        if (!m.online) chip.append(h("span", "", "offline · last seen " + (m.seen ? new Date(Date.parse(m.seen)).toISOString().slice(11, 16) + " UTC" : "never")));
        return chip;
      });
      if (ms.length > 8) chips.push(h("span", "pg-chip", `+${int(ms.length - 8)} more`));
      if (!ms.length) chips.push(h("span", "pg-empty", "No machine has reported yet, as of " + new Date().toISOString().slice(11, 16) + " UTC."));
      this.machinesEl.replaceChildren(...chips);
    },

    paintPanels(state, v) {
      const P = this.panels, F = window.SampoPages.fmt;
      const meter = (pctv, mark, cls) => {
        const m = h("div", "pg-meter" + (cls ? " " + cls : ""));
        const i = h("i", "");
        i.style.width = Math.max(0, Math.min(100, pctv || 0)).toFixed(1) + "%";
        m.appendChild(i);
        if (mark !== null && mark !== undefined) {
          const b = h("b", "");
          b.style.left = Math.max(0, Math.min(100, mark)).toFixed(1) + "%";
          m.appendChild(b);
        }
        return m;
      };
      const row = (a, b) => { const r = h("div", "pg-row2"); r.append(h("span", "", a), h("span", "", b)); return r; };

      // daily spend against the day's cap, and its busiest hour
      const D = state.spendDay, sp = F.spend(D);
      P.spend.right.textContent = D && sp.pct !== null ? Math.round(sp.pct) + "% of cap" : "";
      P.spend.num.textContent = D ? money(D.usd) : "—";
      P.spend.sub.textContent = D && D.cap ? " / " + money(D.cap).replace(/\.00$/, "") : "";
      if (!D) P.spend.body.replaceChildren(h("p", "pg-empty", missing(state, "spendday")));
      else {
        const k0 = Math.max(0, D.hourly.length - 16), hrs = D.hourly.slice(k0), max = Math.max(0.01, ...hrs);
        const hr = (i) => (F.hourOf(D, i) ? F.hourOf(D, i) + ":00" : "");
        const bars = h("div", "pg-hbars");
        hrs.forEach((v, i) => {
          const b = h("i", "");
          b.style.height = Math.max(4, (v / max) * 100).toFixed(1) + "%";
          b.title = hr(k0 + i) + " · " + money(v);
          bars.appendChild(b);
        });
        const axis = h("div", "pg-haxis");
        // the first label names the day when the bars run over midnight ("yesterday 14:00" to "05:00")
        const t0 = D.hour0 ? Date.parse(D.hour0) + k0 * 3600e3 : NaN;
        const yest = !isNaN(t0) && new Date(t0).toDateString() !== new Date().toDateString();
        axis.append(h("span", "", yest ? "yesterday " + hr(k0) : hr(k0)), h("span", "", hr(D.hourly.length - 1)));
        P.spend.body.replaceChildren(meter(sp.pct), ...(hrs.length ? [bars, axis]
          : [h("p", "pg-empty", "No hourly spend sent as of " + new Date().toISOString().slice(11, 16) + " UTC.")]),
        row("last 16 h, $ per hour", "peak " + money(Math.max(0, ...hrs)).replace(/\.\d\d$/, "")));
      }

      // the weekly allowance: used, the projection at the reset, the share of the week gone
      const A = state.allowance, wk = F.week(A);
      P.allow.right.textContent = wk && wk.resetsIn > 0 ? "resets in " + F.dur(wk.resetsIn).replace(/ /g, " ") : "";
      P.allow.num.textContent = A ? pct(A.used) : "—";
      P.allow.sub.textContent = A ? " used" : "";
      P.allow.body.replaceChildren(...(A ? [meter(A.used, A.gone !== null ? A.gone * 100 : null, "wk"),
        row(A.projected !== null ? "projected " + Math.round(A.projected) + "%" : "no projection", A.gone !== null ? Math.round(A.gone * 100) + "% of week" : ""),
        h("div", "pg-wbox", null),
        row(wk.fullIn > 0 ? "at this pace, full in " + F.dur(wk.fullIn) : "at this pace, lasts to the reset", "")]
        : [h("p", "pg-empty", missing(state, "allowance"))]));
      if (A) P.allow.body.querySelector(".pg-wbox").appendChild(weekChart(A));

      // the landings of the last day: each landed lane with its id and time, newest first
      const L = state.landed;
      P.trunk.right.textContent = v.trains.length ? "running" : L ? "no train running" : "";
      P.trunk.num.textContent = L ? int(L.lanes) : "—";
      P.trunk.sub.textContent = L ? " lanes, 24 h" : "";
      if (L) {
        const parts = [];
        if (L.minPerLane !== null) parts.push(int(L.minPerLane) + " min per lane");
        parts.push(int(L.count) + plural(L.count, " landing", " landings"));
        const meta = h("p", "pg-meta", parts.join(" · "));
        const rows = L.landings.slice().reverse().flatMap((x) => x.tasks.map((t) => ({ id: t, at: x.at })));
        if (!rows.length) P.trunk.body.replaceChildren(meta, h("p", "pg-empty", "No landing on the trunk in the last 24 hours, as of " + new Date().toISOString().slice(11, 16) + " UTC."));
        else {
          const list = h("ul", "pg-list");
          rows.slice(0, 6).forEach((r) => {
            const li = h("li", "");
            li.append(h("span", "nm", r.id), h("span", "", F.hhmm(r.at) + " UTC"));
            list.appendChild(li);
          });
          P.trunk.body.replaceChildren(meta, list, ...(rows.length > 6 ? [h("p", "pg-meta", "+" + int(rows.length - 6) + " more landed in 24 h")] : []));
        }
      } else P.trunk.body.replaceChildren(h("p", "pg-empty", missing(state, "landed")));

      // the queue: the next tasks in run order
      const t = state.tasks, q = Array.isArray(state.queue) ? state.queue : null;
      P.queue.right.textContent = q ? String(q.length) : "";
      P.queue.num.textContent = "";
      P.queue.sub.textContent = "";
      if (q && !q.length) {
        P.queue.body.replaceChildren(h("p", "pg-empty", "No task is queued on any machine as of " + new Date().toISOString().slice(11, 16) + " UTC."));
      } else if (q) {
        const list = h("ul", "pg-qlist");
        q.slice(0, 3).forEach((it) => {
          // the meta line (kind and tier, id) never wraps; the title sits under it, three lines at most
          const li = h("li", "");
          const meta = h("span", "qm");
          meta.append(h("span", "tg", [it.type, it.tier].filter(Boolean).join(" ")), h("span", "id", it.id));
          li.append(meta, h("span", "tt", it.title));
          list.appendChild(li);
        });
        P.queue.body.replaceChildren(list, ...(q.length > 3 ? [h("p", "pg-meta", "+" + int(q.length - 3) + " more in run order")] : []));
      } else {
        P.queue.num.textContent = t ? int(t.queued) : "—";
        P.queue.sub.textContent = t ? " queued" : "";
        P.queue.body.replaceChildren(h("p", "pg-empty", missing(state, "queue")));
      }
    },

    theme(ctx) {
      this.ctx = ctx;
      if (this.el) this.el.dataset.theme = ctx.theme;
    },

    unmount() {
      if (this.ro) { this.ro.disconnect(); this.ro = null; }
      this.holders.forEach((hd) => { if (hd._cancel) hd._cancel(); });
      this.holders.clear();
      this.caps.forEach((rec) => this.stopAnim(rec));
      this.caps.clear();
      this.state = null;
    },
  };

  window.SampoPages.register(page);
})();
