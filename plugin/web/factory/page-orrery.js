/* page-orrery.js: the orrery look's Overview page (T-13761). One ring per stage the hub reports, one bead per lane (a ring draws
   at most RING_CAP beads; its label carries the true count and "+N more"). A bead glides from its old ring to its new one when
   its stage changes, and every bead orbits slowly; counts tween. Every number comes from the state adapt() builds. A field the
   hub does not send is an empty state that names it. Built with createElement and textContent; no style attributes. */
(function () {
  "use strict";
  if (!window.SampoPages || typeof window.SampoPages.register !== "function") return;

  const TAU = Math.PI * 2;
  const GLIDE_MS = 900, FADE_MS = 500, RING_CAP = 420, MAX_LABELLED = 10, MAX_LIST = 6;
  // the rings from the outside in: blocked lanes orbit farthest out, the stages nearest the trunk orbit closest to the focus
  const RANK = { __proto__: null, blocked: 0, parked: 1, deferred: 1, captured: 2, planning: 3, ready: 4, building: 5, executing: 5, verify: 6,
    verifying: 6, review: 7, auditing: 7, documenting: 7, closing: 8, "in train": 9, landing: 10 };
  const rank = k => (k in RANK ? RANK[k] : 5.5);
  const TOKEN = { __proto__: null,
    blocked: "--o-blocked", parked: "--o-muted", deferred: "--o-muted", captured: "--o-muted", planning: "--o-planning",
    building: "--o-executing", executing: "--o-executing", review: "--o-auditing", verify: "--o-verifying", verifying: "--o-verifying",
    auditing: "--o-auditing", documenting: "--o-auditing", closing: "--o-closing", "in train": "--o-train",
    landing: "--o-ready", ready: "--o-ready",
  };
  const SPARE = ["--fx-chart-2", "--fx-area-machines", "--fx-area-costs", "--fx-area-deploy", "--fx-light", "--fx-warning"];
  const PROVIDER = ["--fx-chart-1", "--fx-chart-2", "--fx-area-costs", "--fx-area-lanes", "--fx-area-trains", "--fx-area-machines"];
  const MISSING_NAME = { queue: "queue order", focus: "focus", allowance: "weekly allowance", events: "lane events" };
  const NS = "http://www.w3.org/2000/svg";

  let M = null;  // the one mounted page; the Overview's host mounts, feeds and unmounts it

  const nz = v => (typeof v === "number" && isFinite(v) ? v : 0);
  const hash = s => { let h = 2166136261; for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619); } return (h >>> 0) / 4294967296; };
  const tokenOf = s => TOKEN[s] || SPARE[Math.floor(hash(s) * SPARE.length)];
  const cap1 = s => s.charAt(0).toUpperCase() + s.slice(1);
  const clamp01 = x => Math.max(0, Math.min(1, x));
  const ease = t => (t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2);
  const fmtInt = n => Math.round(n).toLocaleString("en-US");
  const fmtMoney = n => "$" + n.toLocaleString("en-US", { minimumFractionDigits: 2, maximumFractionDigits: 2 });
  const plural = (n, one, many) => fmtInt(n) + " " + (n === 1 ? one : many);
  function nowClock() { return new Date().toISOString().slice(11, 16) + " UTC"; }
  function clockOf(v) { const d = typeof v === "string" ? new Date(v) : null; return d && !isNaN(d) ? d.toISOString().slice(11, 16) + " UTC" : ""; }
  const el = (tag, cls, text) => { const n = document.createElement(tag); if (cls) n.className = cls; if (text !== undefined) n.textContent = text; return n; };
  function svgEl(tag, attrs) { const n = document.createElementNS(NS, tag); for (const k in attrs) n.setAttribute(k, attrs[k]); return n; }
  const empty = text => el("p", "o-empty", text);
  const section = (title, cls) => { const s = el("section", cls || "o-sec"); s.append(el("h3", null, title)); return s; };

  // a tweened number: its target, its shown value, and the elements that show it (rebound on every update)
  function bind(key, value, fmt, nil) {
    let e = M.nums.get(key);
    if (!e) { e = { cur: null, shown: null, els: [], t: null, fmt, nil }; M.nums.set(key, e); }
    e.t = value; e.fmt = fmt; e.nil = nil; e.els = [];
    if (e.cur === null && value !== null) e.cur = value;
    return e;
  }
  const textOf = e => (e.t === null ? e.nil : e.fmt(e.cur === null ? e.t : e.cur));
  function show(e, node) { node.textContent = textOf(e); e.els.push(node); return node; }

  // a colour is read from the look's tokens once the page is in the document (detached, a custom property reads empty);
  // an empty read is not kept, so the next frame reads it again
  function readVar(name) { return getComputedStyle(M.page).getPropertyValue(name).trim(); }
  function cached(k, name) { if (!M.cols[k]) { const v = readVar(name); if (v) M.cols[k] = v; else return "#888888"; } return M.cols[k]; }
  function colourOf(stage) { return cached("s:" + stage, tokenOf(stage)); }
  function coreColour() { return cached("core", "--fx-bronze"); }
  function ringOf(stage) { return M.ringR[stage] !== undefined ? M.ringR[stage] : M.R * 0.5; }

  /* ---- layout: rings from the stage list, labels and core placed in CSS pixels. With the legend on, the ring labels stand in
     a column left of the rings (LEG wide), one row per stage, each joined to its ring's top by a leader: no label sits on a
     ring. Narrow (under 400 px) or with too many stages, the labels are off and the rings take the whole width. ---- */
  const LEG = 170, LEG_STEP = 20;
  const legendOn = (W, n) => W >= 400 && n <= MAX_LABELLED;
  function place() {
    if (!M || !M.W) return;
    const n = M.stages.length, R = M.R;
    M.ringR = { __proto__: null };
    M.stages.forEach((s, i) => { M.ringR[s] = n > 1 ? R * (1 - 0.66 * i / (n - 1)) : R * 0.7; });
    const on = legendOn(M.W, n);
    M.on = on;
    M.rings.classList.toggle("is-off", !on);
    // the legend's column is centred on the band the rings take, outermost stage first
    const mid = M.CY - R * 0.67;
    M.legY = { __proto__: null };
    M.stages.forEach((s, i) => { M.legY[s] = mid + (i - (n - 1) / 2) * LEG_STEP; });
    M.labels.forEach((L, k) => {
      L.el.style.left = (LEG - 8) + "px";
      L.el.style.top = (M.legY[k] !== undefined ? M.legY[k] : M.CY) + "px";
    });
    M.core.style.left = M.CX + "px";
    M.core.style.top = M.CY + "px";
  }

  function layout() {
    if (!M) return;
    const r = M.hero.getBoundingClientRect(), W = r.width, H = r.height;
    if (!W || !H) return;
    const DPR = Math.min(2, window.devicePixelRatio || 1);
    M.W = W; M.H = H; M.CY = H / 2;
    if (legendOn(W, M.stages.length)) {
      M.R = Math.max(70, Math.min(H * 0.46, (W - LEG - 14) / 2 - 4));
      M.CX = W - M.R - 4;
    } else {
      M.R = Math.max(70, Math.min(H * 0.46, W * 0.42));
      M.CX = W / 2;
    }
    M.cv.width = Math.round(W * DPR);
    M.cv.height = Math.round(H * DPR);
    M.g.setTransform(DPR, 0, 0, DPR, 0, 0);
    place();
  }

  /* ---- the ledger rows and ring labels, one per stage, kept across updates so bars and labels can move ---- */
  function syncStages(stages, counts, drawn, total) {
    const keep = new Set(stages);
    M.rows.forEach((r, k) => { if (!keep.has(k)) { r.row.remove(); M.rows.delete(k); M.nums.delete("s:" + k); } });
    M.labels.forEach((L, k) => { if (!keep.has(k)) { L.el.remove(); M.labels.delete(k); M.nums.delete("s:" + k); } });
    stages.forEach(k => {
      const token = "var(" + tokenOf(k) + ")";
      const e = bind("s:" + k, counts[k], fmtInt, "0");
      let r = M.rows.get(k);
      if (!r) {
        const row = el("div", "o-lg"), u = el("u"), em = el("em"), b = el("b");
        em.append(u);
        row.append(el("i"), el("span", null, cap1(k)), b, em);
        r = { row, u, b }; M.rows.set(k, r);
      }
      r.row.style.setProperty("--c", token);
      show(e, r.b);
      r.u.style.width = (total ? counts[k] / total * 100 : 0).toFixed(2) + "%";
      M.ledger.append(r.row);
      let L = M.labels.get(k);
      if (!L) {
        const node = el("div", "o-ring"), b = el("b"), more = el("span", "o-more");
        node.append(el("span", null, cap1(k)), b, more);
        L = { el: node, b, more }; M.labels.set(k, L);
      }
      L.el.style.setProperty("--c", token);
      show(e, L.b);
      const left = counts[k] - (drawn[k] || 0);
      L.more.textContent = left > 0 ? "+" + fmtInt(left) + " more" : "";
      M.rings.append(L.el);
    });
  }

  /* ---- the side and band panels: real fields, or an empty state that names the missing feed ---- */
  const missingOf = (s, key) => {
    const hit = (Array.isArray(s.missing) ? s.missing : []).find(m => String(m).indexOf(key + ":") === 0);
    return hit ? hit.slice(key.length + 1).trim().replace(/^./, c => c.toUpperCase()) + "." : "Not sent by the hub.";
  };
  function sideSections(s) {
    const F = window.SampoPages.fmt, out = [];
    const f = section("In focus");
    const fo = s.focus;
    if (fo) {
      const idl = el("p", "o-fid");
      idl.append(el("b", null, fo.id), " · " + (fo.stage || "no stage"));
      f.append(idl, el("p", "o-ftitle", fo.title));
      const ul = el("ul", "o-crit");
      if (fo.criteriaTotal) {
        const li = el("li", fo.criteriaDone === fo.criteriaTotal ? "ok" : "");
        li.append(el("i"), el("span", null, fo.criteriaDone + " of " + fo.criteriaTotal + " criteria met"));
        ul.append(li);
      }
      if (fo.stepsTotal) ul.append(el("li", "plain", "Step " + Math.min(fo.stepsTotal, (fo.stepsDone || 0) + (fo.stepsDone < fo.stepsTotal ? 1 : 0)) + " of " + fo.stepsTotal));
      f.append(ul);
    } else f.append(empty(missingOf(s, "focus")));
    out.push(f);

    const a = section("Weekly allowance");
    const A = s.allowance, wk = F.week(A);
    M.dial.querySelectorAll(".o-tk").forEach((t, k) => {
      t.classList.toggle("on", !!A && k < Math.round(A.used));
      t.classList.toggle("gone", !!A && A.gone !== null && k === Math.min(99, Math.round(A.gone * 100)));
    });
    M.used.replaceChildren(el("b", null, A ? Math.round(A.used) + "%" : "—"), el("span", null, A ? "used" : "not sent"));
    a.append(M.dialBox);
    if (A) {
      const p1 = el("p", "o-cap");
      if (wk.fullIn > 0) p1.append("At this pace it runs out in ", el("b", null, F.dur(wk.fullIn)), ".");
      else p1.append("At this pace the week lasts to its reset.");
      const p2 = el("p", "o-cap");
      if (A.projected !== null) p2.append("Projected ", el("b", null, Math.round(A.projected) + "%"), " at the reset" + (wk.resetsIn > 0 ? " in " + F.dur(wk.resetsIn) : "") + ".");
      if (A.gone !== null) p2.append(" Gold marks " + Math.round(A.gone * 100) + "% of the week gone.");
      a.append(p1, p2);
    } else a.append(empty(missingOf(s, "allowance")));
    out.push(a);

    const machines = Array.isArray(s.machines) ? s.machines : [];
    const m = section("Machines");
    m.append(el("p", "o-cap", fmtInt(nz(s.onlineCount)) + " of " + fmtInt(nz(s.machineCount)) + " online · " +
      plural(nz(s.sessions), "session", "sessions") + (s.tasks ? " · " + fmtInt(s.tasks.queued) + " queued" : "")));
    if (machines.length) {
      // one row per machine: its name, and a second line with "offline" and its last report when it is not online
      const ul = el("ul", "o-mlist");
      machines.forEach((x) => {
        const li = el("li", x.online ? "is-on" : null);
        li.append(el("i"), el("span", null, x.name || "unnamed machine"),
          el("em", null, plural(nz(x.sessions), "session", "sessions")));
        if (!x.online) li.append(el("small", null, "offline · last seen " + (clockOf(x.seen) || "never")));
        ul.append(li);
      });
      m.append(ul);
    } else m.append(empty("No machine has reported to the hub yet, as of " + nowClock() + "."));
    out.push(m);
    return out;
  }

  const TYPE_TOKEN = { __proto__: null, FIX: "--o-ink", FEATURE: "--o-verifying", SECURITY: "--o-blocked", CLEAN: "--o-ready", PERF: "--o-closing" };
  function bandSections(s) {
    const F = window.SampoPages.fmt, out = [];
    // the queue: run order, left to right; a bead's size is its tier, its colour its type
    const q = section("Queue", "o-bsec");
    const list = Array.isArray(s.queue) ? s.queue.slice(0, 12) : null;
    if (list && list.length) {
      q.append(el("p", "o-cap", "Run order, left to right. Size is tier. " + (s.tasks ? fmtInt(s.tasks.queued) + " queued in all." : "")));
      const W = 360, H = 56, run = svgEl("svg", { class: "o-run", viewBox: "0 0 " + W + " " + H });
      run.append(svgEl("line", { class: "o-run-ax", x1: "8", x2: String(W - 8), y1: "34", y2: "34" }));
      list.forEach((t, i) => {
        const x = 12 + i * ((W - 24) / Math.max(1, list.length - 1)), y = 34 - Math.sin(i * 0.9) * 6;
        const r = t.tier === "L" ? 7.5 : t.tier === "M" ? 6 : 4.5;
        const c = svgEl("circle", { cx: x.toFixed(1), cy: y.toFixed(1), r: String(r), class: "o-run-b" });
        c.style.setProperty("--c", "var(" + (TYPE_TOKEN[t.type] || "--o-ink") + ")");
        const tl = svgEl("text", { x: x.toFixed(1), y: (y - r - 5).toFixed(1), class: "o-run-n", "text-anchor": "middle" });
        tl.textContent = String(i + 1);
        run.append(c, tl);
      });
      const ol = el("ol", "o-qids");
      list.forEach((t, i) => { const li = el("li"); li.append(el("i", null, String(i + 1)), el("span", null, t.id)); ol.append(li); });
      q.append(run, ol);
    } else if (list) {
      // the hub sent an empty queue: say so, with the snapshot time, rather than a blank band
      q.append(el("div", "o-big", fmtInt(s.tasks ? s.tasks.queued : 0)), empty("No task is queued on any machine as of " + nowClock() + "."));
    } else q.append(el("div", "o-big", s.tasks ? fmtInt(s.tasks.queued) : "—"), empty(missingOf(s, "queue")));
    out.push(q);

    // landed in 24 h: a dot per landing on the day's line, the newest four listed
    const tr = section("Landed, 24 h", "o-bsec");
    const L = s.landed;
    if (L) {
      tr.append(el("div", "o-big", fmtInt(L.lanes)), el("p", "o-cap", F.landedLine(L)));
      const W = 360, H = 30, line = svgEl("svg", { class: "o-tl", viewBox: "0 0 " + W + " " + H });
      line.append(svgEl("line", { class: "o-tl-ax", x1: "0", x2: String(W), y1: "18", y2: "18" }));
      window.SampoPages.landingDots(L, L.windowH || 24, Date.now(), 900).forEach(d => {
        line.append(svgEl("circle", { cx: (d.x * (W - 8) + 4).toFixed(1), cy: "18", r: String(Math.min(6, 2.6 + d.n)), class: "o-tl-d" }));
      });
      const ax = el("div", "o-tl-x");
      ax.append(el("span", null, (L.windowH || 24) + " h ago"), el("span", null, "now"));
      const ul = el("ol", "o-lands");
      L.landings.slice(-4).reverse().forEach((x, i) => {
        const li = el("li");
        li.append(el("i", null, String(i + 1)), el("span", null, F.hhmm(x.at) + " UTC"), el("b", null, x.tasks.join(", ")));
        ul.append(li);
      });
      tr.append(line, ax, ul);
    } else tr.append(el("div", "o-big", "—"), empty(missingOf(s, "landed")));
    out.push(tr);

    // spend today against the cap, each hour's dollars as an area
    const sp = section("Spend today", "o-bsec");
    const D = s.spendDay, f = F.spend(D);
    if (D) {
      const cap = el("p", "o-cap");
      cap.append("of ", el("b", null, D.cap ? fmtMoney(D.cap) : "no cap"), " today." + (f.left !== null ? " " + fmtMoney(f.left) + " left." : ""));
      sp.append(el("div", "o-big", fmtMoney(D.usd)), cap);
      const hrs = D.hourly.slice(-16), max = Math.max(0.01, ...hrs), W = 360, H = 70;
      const pts = hrs.map((v, i) => [(i / Math.max(1, hrs.length - 1)) * W, H - 4 - (v / max) * (H - 10)]);
      const d = pts.map((p, i) => (i ? "L" : "M") + p[0].toFixed(1) + " " + p[1].toFixed(1)).join("");
      const area = svgEl("svg", { class: "o-area", viewBox: "0 0 " + W + " " + H, preserveAspectRatio: "none" });
      area.append(svgEl("path", { class: "o-area-f", d: d + "L" + W + " " + H + "L0 " + H + "Z" }), svgEl("path", { class: "o-area-l", d }));
      sp.append(area, el("p", "o-cap", "Each hour, the last 16 hours · peak " + fmtMoney(max) + "/h"));
    } else sp.append(el("div", "o-big", "—"), empty(missingOf(s, "spendday")));
    out.push(sp);
    return out;
  }

  function update(state, prev, ctx) {
    if (!M) return;
    if (ctx) { M.ctx = ctx; M.page.classList.toggle("is-still", !!ctx.reduced); }
    const s = state || {};
    const now = performance.now();
    const cntOf = typeof s.count === "function" ? s.count : () => 0;
    const named = Array.isArray(s.allStages) ? s.allStages : (Array.isArray(s.stages) ? s.stages : []);
    const stages = [...new Set(named)].filter(k => typeof k === "string" && nz(cntOf(k)) > 0)
      .map((k, i) => [k, i]).sort((a, b) => rank(a[0]) - rank(b[0]) || a[1] - b[1]).map(x => x[0]);
    const known = new Set(stages);
    const counts = { __proto__: null }, drawn = { __proto__: null };
    stages.forEach(k => { counts[k] = nz(cntOf(k)); drawn[k] = 0; });
    const total = nz(s.laneTotal);

    // beads: one per lane (at most RING_CAP a ring), spread evenly round its ring; a bead glides when its stage changes
    const want = new Map();
    (Array.isArray(s.allLanes) ? s.allLanes : Array.isArray(s.lanes) ? s.lanes : []).forEach(l => {
      const id = l && typeof l.task === "string" ? (l.project ? l.project + "/" : "") + l.task : "";
      if (!id || want.has(id) || !known.has(l.stage) || drawn[l.stage] >= RING_CAP) return;
      want.set(id, { stage: l.stage, slot: drawn[l.stage]++ });
    });
    want.forEach((w, id) => {
      const stage = w.stage, a0 = (w.slot / Math.max(1, drawn[stage])) * TAU + rank(stage) * 0.7;
      const b = M.beads.get(id);
      if (!b) {
        M.beads.set(id, { id, stage, from: stage, t0: now - GLIDE_MS, born: now, gone: false, goneAt: 0,
          a0, w: 0.035 * (rank(stage) % 2 ? -1 : 1) });
      } else if (b.gone) {
        Object.assign(b, { gone: false, stage, from: stage, t0: now - GLIDE_MS, born: now, a0 });
      } else {
        if (b.stage !== stage) { b.from = b.stage; b.stage = stage; b.t0 = now; }
        b.a0 = a0;
        b.w = 0.035 * (rank(stage) % 2 ? -1 : 1);
      }
    });
    M.beads.forEach((b, id) => { if (!want.has(id) && !b.gone) { b.gone = true; b.goneAt = now; } });

    M.stages = stages;
    M.drawn = drawn;
    syncStages(stages, counts, drawn, total);
    place();

    // numbers that tween
    const eTotal = bind("total", total, fmtInt, "0");
    const eBlocked = bind("blocked", nz(counts.blocked), fmtInt, "0");
    const tasks = s.tasks || null, trains = Array.isArray(s.trains) ? s.trains : [], spend = s.spend || null;
    const E = {
      active: bind("tActive", tasks ? tasks.active : null, fmtInt, "—"),
      queued: bind("tQueued", tasks ? tasks.queued : null, fmtInt, "—"),
      tBlocked: bind("tBlocked", tasks ? tasks.blocked : null, fmtInt, "—"),
      done: bind("tDone", tasks ? tasks.doneToday : null, fmtInt, "—"),
      trains: bind("trains", trains.length, fmtInt, "0"),
      spend: bind("spend", spend ? nz(spend.total) : null, fmtMoney, "—"),
    };

    // headline, sub-line and meta: built from the real counts
    M.head.replaceChildren();
    if (total) M.head.append(show(eBlocked, el("span", "o-hot")), " of ", show(eTotal, el("span")), " lanes are blocked");
    else M.head.append("No lanes reported by the hub yet");
    M.sub.replaceChildren();
    const movers = stages.filter(k => k !== "blocked" && counts[k] > 0).sort((a, b) => counts[b] - counts[a]).slice(0, 4);
    if (total && movers.length) {
      movers.forEach((k, i) => {
        if (i) M.sub.append(i === movers.length - 1 ? " and " : ", ");
        M.sub.append(el("b", null, fmtInt(counts[k])), " " + k);
      });
      M.sub.append(" are past blocked.");
    } else if (total) M.sub.append("Every lane is blocked.");
    const machines = Array.isArray(s.machines) ? s.machines : [];
    const lastSeen = machines.map(m => m.seen).filter(v => typeof v === "string").sort().pop();
    M.meta.textContent = machines.length
      ? fmtInt(nz(s.onlineCount)) + " of " + fmtInt(nz(s.machineCount)) + " machines online · " + plural(nz(s.sessions), "session", "sessions") +
        (lastSeen ? " · last report " + clockOf(lastSeen) : "")
      : "No machine has reported to the hub yet";
    if (s.focus) { M.coreK.textContent = "In focus"; M.coreV.textContent = s.focus.id || "—"; M.coreS.textContent = s.focus.stage || "—"; }
    else { M.coreK.textContent = "All lanes"; show(eTotal, M.coreV); M.coreS.textContent = ""; }

    M.side.replaceChildren(...sideSections(s));
    M.band.replaceChildren(...bandSections(s));

    const notSent = (Array.isArray(s.missing) ? s.missing : []).map(x => String(x).split(":")[0]).filter(k => k !== "events")
      .map(k => MISSING_NAME[k] || k);
    const notes = [];
    if (notSent.length) notes.push("Not sent by the hub yet: " + notSent.join(", "));
    const over = Object.keys(counts).reduce((n, k) => n + Math.max(0, counts[k] - (drawn[k] || 0)), 0);
    if (over > 0) notes.push(fmtInt(over) + " more lanes are counted in the ring labels but not drawn");
    M.foot.textContent = notes.join(". ") + (notes.length ? "." : "");
  }

  /* ---- drawing: the core, the rings, every bead ---- */
  function draw(now, reduced) {
    const g = M.g, W = M.W, H = M.H, CX = M.CX, CY = M.CY, R = M.R;
    if (!W || !H) return;
    g.clearRect(0, 0, W, H);
    const gc = coreColour();
    const hb = (now / 1000 * 0.45) % 1;
    g.fillStyle = gc;
    [[0.34, 0.035], [0.24, 0.045], [0.15, 0.06]].forEach(([f, a]) => { g.globalAlpha = a; g.beginPath(); g.arc(CX, CY, R * f, 0, TAU); g.fill(); });
    g.globalAlpha = (1 - hb) * 0.4; g.strokeStyle = gc; g.lineWidth = 1.2;
    g.beginPath(); g.arc(CX, CY, R * 0.12 * (0.9 + hb * 0.9), 0, TAU); g.stroke();
    g.lineWidth = 1;
    M.stages.forEach(k => { g.globalAlpha = 0.24; g.strokeStyle = colourOf(k); g.beginPath(); g.arc(CX, CY, ringOf(k), 0, TAU); g.stroke(); });
    // the legend's leaders: from each label's right edge to the top of its ring (the label itself never touches a ring).
    // Rings are concentric, so a leader to an inner ring must cross the outer ones: they are dashed hairlines, faint
    // enough that the crossings read as guides, not as the ring field's own lines.
    if (M.on) M.stages.forEach(k => {
      const y0 = M.legY[k], y1 = CY - ringOf(k);
      if (y0 === undefined) return;
      g.globalAlpha = 0.28; g.strokeStyle = colourOf(k); g.lineWidth = 1; g.setLineDash([3, 3]);
      g.beginPath(); g.moveTo(LEG - 4, y0); g.lineTo(CX, y1); g.stroke();
      g.setLineDash([]);
      g.globalAlpha = 0.9; g.fillStyle = colourOf(k); g.beginPath(); g.arc(CX, y1, 2.2, 0, TAU); g.fill();
    });
    g.lineWidth = 1;

    const dot = (r, b, alpha, colour, still) => {
      if (alpha <= 0) return;
      const a = b.a0 + (still ? 0 : now / 1000 * b.w);
      g.globalAlpha = alpha; g.fillStyle = colour;
      const crowd = (M.drawn && M.drawn[b.stage]) || 1, room = (TAU * r) / crowd;
      g.beginPath(); g.arc(CX + Math.cos(a) * r, CY + Math.sin(a) * r, Math.max(2.2, Math.min(3.8, room * 0.5)), 0, TAU); g.fill();
    };
    M.beads.forEach((b, id) => {
      if (b.gone) {
        const a = 1 - (now - b.goneAt) / FADE_MS;
        if (a <= 0) { M.beads.delete(id); return; }
        dot(ringOf(b.stage), b, a * 0.8, colourOf(b.stage), reduced);
        return;
      }
      const lin = clamp01((now - b.t0) / (reduced ? FADE_MS : GLIDE_MS));
      const p = reduced ? lin : ease(lin);
      const base = (b.stage === "deferred" ? 0.5 : 0.92) * clamp01((now - b.born + FADE_MS) / FADE_MS);
      const rf = ringOf(b.from), rt = ringOf(b.stage);
      if (reduced && lin < 1) {
        dot(rf, b, base * (1 - p), colourOf(b.from), true);
        dot(rt, b, base * p, colourOf(b.stage), true);
      } else {
        dot(rf + (rt - rf) * p, b, base, colourOf(b.stage), reduced);
      }
    });
    g.globalAlpha = 1;
  }

  function frame(now) {
    const reduced = !!(M.ctx && M.ctx.reduced);
    M.nums.forEach(e => {
      if (e.t !== null) {
        e.cur = e.cur === null ? e.t : e.cur + (e.t - e.cur) * (reduced ? 1 : 0.18);
        if (Math.abs(e.t - e.cur) < 0.05) e.cur = e.t;
      }
      const txt = textOf(e);
      if (txt !== e.shown) { e.shown = txt; e.els.forEach(n => { n.textContent = txt; }); }
    });
    draw(now, reduced);
  }

  function loop(now) {
    if (!M) return;
    frame(now);
    M.raf = requestAnimationFrame(loop);
  }

  function unmount() {
    if (!M) return;
    cancelAnimationFrame(M.raf);
    if (M.ro) M.ro.disconnect();
    M.root.replaceChildren();
    M = null;
  }

  window.SampoPages.register({
    id: "orrery",
    name: "Orrery",
    blurb: "Stages as rings, every lane a bead that glides when its stage changes",

    mount(root, ctx) {
      if (M) unmount();
      const page = el("div", "pg-orrery");
      page.dataset.theme = ctx && ctx.theme === "light" ? "light" : "dark";
      page.classList.toggle("is-still", !!(ctx && ctx.reduced));

      const head = el("h2", "o-head", "Waiting for the hub's first report");
      const sub = el("p", "o-sub"), meta = el("p", "o-meta"), ledger = el("div", "o-ledger");
      const lead = el("section", "o-lead");
      lead.append(head, sub, meta, ledger);

      const hero = el("section", "o-hero");
      hero.setAttribute("aria-label", "Lanes on one ring per stage");
      const cv = el("canvas", "o-cv");
      cv.setAttribute("aria-hidden", "true");
      const rings = el("div", "o-rings");
      const core = el("div", "o-core");
      const coreV = el("b", "o-core-v"), coreK = el("span", "o-core-k", "All lanes"), coreS = el("span", "o-core-k");
      core.append(coreK, coreV, coreS);
      hero.append(cv, rings, core);

      const side = el("aside", "o-side");
      const dialBox = el("div", "o-dialbox");
      const dial = svgEl("svg", { class: "o-dial", viewBox: "0 0 200 200", "aria-hidden": "true" });
      for (let k = 0; k < 100; k++) {
        const a = k / 100 * TAU - Math.PI / 2;
        dial.append(svgEl("line", { class: "o-tk", x1: (100 + Math.cos(a) * 70).toFixed(2), y1: (100 + Math.sin(a) * 70).toFixed(2),
          x2: (100 + Math.cos(a) * 82).toFixed(2), y2: (100 + Math.sin(a) * 82).toFixed(2) }));
      }
      const used = el("div", "o-used");
      used.append(el("b", null, "—"), el("span", null, "not sent"));
      dialBox.append(dial, used);

      const main = el("div", "o-main");
      main.append(lead, hero, side);
      const band = el("footer", "o-band");
      const foot = el("p", "o-foot");
      page.append(main, band, foot);
      root.replaceChildren(page);

      M = {
        root, ctx: ctx || {}, page, head, sub, meta, ledger, hero, cv, rings, core, coreV, coreK, coreS, side, band, foot, dialBox, dial, used,
        g: cv.getContext("2d"), nums: new Map(), rows: new Map(), labels: new Map(), beads: new Map(), stages: [],
        ringR: { __proto__: null }, cols: { __proto__: null }, W: 0, H: 0, CX: 0, CY: 0, R: 0, raf: 0, ro: null,
      };
      M.ro = typeof ResizeObserver === "function" ? new ResizeObserver(() => layout()) : null;
      if (M.ro) M.ro.observe(hero);
      layout();
      M.raf = requestAnimationFrame(loop);
    },

    update(state, prev, ctx) { update(state, prev, ctx); },

    theme(ctx) {
      if (!M) return;
      M.ctx = ctx || M.ctx;
      M.page.dataset.theme = ctx && ctx.theme === "light" ? "light" : "dark";
      M.cols = { __proto__: null };
    },

    unmount,
  });
})();
