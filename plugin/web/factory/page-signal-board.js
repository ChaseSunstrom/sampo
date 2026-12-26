/* page-signal-board.js: the signal-board look's Overview page (T-13761). Numbered panels of working mechanisms, fed only by
   adapt()'s real state: stage bins with lane lamps (a lamp travels from its old bin to its new one), a train that drives the
   gates when done-today rises, queue counts, machine slots, spend bars, and an events panel that says what the hub does not
   send yet. Nodes only: no markup strings, no style attributes, no inline handlers. */
(function () {
  "use strict";

  const LAMP_CAP = 320;      // lamps drawn per stage bin; the rest is counted as "+N more"
  // a bin's place on the board: blocked first, then the stages on the way to the trunk, the trunk last
  const RANK = { __proto__: null, blocked: 0, parked: 1, deferred: 1, captured: 2, planning: 3, ready: 4, building: 5, executing: 5, verify: 6,
    verifying: 6, review: 7, auditing: 7, documenting: 7, closing: 8, "in train": 9, landing: 10, trunk: 11 };
  const MACHINE_CAP = 12;
  const TRAIN_CAP = 10;
  const QUEUE_TILES = 6;     // queue chips drawn; the caption says how many of the queued are shown
  const LANDING_CHIPS = 10;  // newest landings listed under the gates (five rows of two): the row keeps to the frame's height
  const TWEEN_MS = 700;
  const MOVE_MS = 700;
  const TRUNK = /^(landing|landed|trunk)$/;

  let S = null;  // the live instance: root, refs, bins, lamps, running animations; null when unmounted

  const node = (tag, cls, text) => {
    const n = document.createElement(tag);
    if (cls) n.className = cls;
    if (text !== undefined && text !== null) n.textContent = String(text);
    return n;
  };
  const fmt = {
    int: n => Math.round(n).toLocaleString("en-US"),
    money: n => "$" + n.toFixed(2),
    tok: n => (n >= 1e6 ? (n / 1e6).toFixed(1) + "M" : n >= 1e3 ? (n / 1e3).toFixed(1) + "k" : String(Math.round(n))),
  };
  const utcClock = iso => {
    const t = typeof iso === "string" ? Date.parse(iso) : NaN;
    return isNaN(t) ? "" : new Date(t).toISOString().slice(11, 16) + "Z";
  };
  const label = s => s.replace(/[-_]+/g, " ").replace(/^./, c => c.toUpperCase());
  const laneKey = l => (l.machine || "") + "\u0001" + (l.project || "") + "\u0001" + l.task;
  const reduced = () => !!(S && S.reduced);

  // The hub's gaps, as adapt() names them ("queue: the hub sends ..."). A field the hub does not send says so.
  function notSent(state, key, fallback) {
    const hit = (state.missing || []).find(m => typeof m === "string" && m.indexOf(key + ":") === 0);
    return "Not sent: " + (hit ? hit.slice(key.length + 1).trim() : fallback) + " As of " + utcClock(new Date().toISOString()) + ".";
  }

  function panel(no, title, extra) {
    const section = node("section", "sb-panel " + extra);
    section.setAttribute("aria-label", title);
    const head = node("div", "sb-head");
    const tag = node("span", "sb-tag");
    head.append(node("span", "sb-no", no), node("span", "sb-title", title), tag);
    const body = node("div", "sb-body");
    section.append(head, body);
    return { section, tag, body };
  }

  /* ---- motion: counts tween on rAF; lamps and the car run on the compositor; reduced motion cross-fades ---- */
  function tween(n, to, show) {
    const f = show || fmt.int;
    const from = S.vals.get(n);
    S.vals.set(n, to);
    const old = S.raf.get(n);
    if (old !== undefined) { cancelAnimationFrame(old); S.raf.delete(n); }
    if (from === undefined || from === to || reduced()) { n.textContent = f(to); return; }
    const t0 = performance.now();
    const step = now => {
      const p = Math.min(1, (now - t0) / TWEEN_MS);
      const e = 1 - Math.pow(1 - p, 3);
      n.textContent = f(from + (to - from) * e);
      if (p < 1) S.raf.set(n, requestAnimationFrame(step));
      else S.raf.delete(n);
    };
    S.raf.set(n, requestAnimationFrame(step));
  }
  // a count the hub does not send reads as a dash, never as zero
  function count(n, v, show) {
    if (v === null || v === undefined) { n.textContent = "—"; return; }
    tween(n, v, show);
  }
  function track(anim) {
    S.anims.add(anim);
    anim.onfinish = () => S.anims.delete(anim);
    anim.oncancel = () => S.anims.delete(anim);
  }
  function enterLamp(el) {
    track(el.animate(reduced() ? [{ opacity: 0 }, { opacity: 1 }] : [{ opacity: 0, transform: "scale(.3)" }, { opacity: 1, transform: "scale(1)" }],
      { duration: reduced() ? 200 : 360, easing: "ease-out" }));
  }
  function moveLamp(el, from, to) {
    if (!from || !to || (from.width === 0 && from.height === 0)) return;
    if (reduced()) { track(el.animate([{ opacity: 0.2 }, { opacity: 1 }], { duration: 260 })); return; }
    const dx = from.left - to.left, dy = from.top - to.top;
    if (Math.abs(dx) < 1 && Math.abs(dy) < 1) return;
    track(el.animate([{ transform: `translate(${dx}px, ${dy}px)` }, { transform: "translate(0, 0)" }],
      { duration: MOVE_MS, easing: "cubic-bezier(.2,.7,.2,1)" }));
  }
  function flash(el) {
    track(el.animate([{ boxShadow: "0 0 0 2px var(--fx-success)" }, { boxShadow: "0 0 0 0 transparent" }],
      { duration: reduced() ? 300 : 1000, easing: "ease-out" }));
  }

  /* ---- the stage bins and their lamps ---- */
  function binFor(s) {
    const have = S.bins.get(s);
    if (have) return have;
    const bin = node("div", "sb-bin" + (TRUNK.test(s) ? " trunk" : s === "blocked" ? " blocked" : ""));
    bin.dataset.stage = s;
    const count = node("b", "sb-bin-n", "0");
    const top = node("div", "sb-bin-top", null);
    top.append(count, node("span", "sb-bin-name", label(s)));
    const lamps = node("div", "sb-lamps");
    const more = node("div", "sb-more");
    bin.append(top, lamps, more);
    S.refs.bins.append(bin);
    const b = { bin, count, lamps, more };
    S.bins.set(s, b);
    return b;
  }
  function lampClass(l, s) {
    if (s === "blocked") return "sb-lamp bad";
    if (TRUNK.test(s)) return "sb-lamp ok";
    const m = String(l.model || "").toLowerCase();
    if (m.includes("opus")) return "sb-lamp m-opus";
    if (m.includes("sonnet")) return "sb-lamp m-sonnet";
    if (m.includes("haiku")) return "sb-lamp m-haiku";
    return "sb-lamp";
  }
  function updateBins(state, prev) {
    const live = new Set();
    // the bins: each stage that holds a lane, in its order on the way to the trunk; the trunk's bin holds what landed in 24 h
    const L = state.landed;
    const named = [...new Set(Array.isArray(state.allStages) ? state.allStages : (state.stages || []))].filter(x => state.count(x) > 0);
    const order = named.concat(L ? ["trunk"] : []).sort((a, b) => (a in RANK ? RANK[a] : 5.5) - (b in RANK ? RANK[b] : 5.5));
    for (const [st, b] of S.bins) if (!order.includes(st)) { b.bin.remove(); S.bins.delete(st); }
    for (const s of order) {
      const b = binFor(s);
      S.refs.bins.append(b.bin);
      const n = s === "trunk" ? L.lanes : state.count(s);
      const shown = (s === "trunk" ? L.landings.flatMap(x => x.tasks.map(t => ({ task: "landed:" + t, model: "" })))
        : (state.ofAll || state.of)(s)).slice(0, LAMP_CAP);
      tween(b.count, n);
      b.more.textContent = n > shown.length ? `+${fmt.int(n - shown.length)} more` : "";
      // a bin is as wide as its lamps' columns need (18 lamps a column), so a crowded stage reads as a wall of lamps
      b.bin.style.flexGrow = String(Math.max(1, (Math.ceil(shown.length / 18) * 11 + 16) / 84).toFixed(2));
      for (const l of shown) {
        const key = laneKey(l);
        live.add(key);
        const rec = S.lamps.get(key);
        if (!rec) {
          const el = node("i", lampClass(l, s));
          el.title = `${l.task.replace(/^landed:/, "")} · ${label(s)}${l.machine ? " · " + l.machine : ""}`;
          S.lamps.set(key, { el, stage: s });
          b.lamps.append(el);
          if (prev) enterLamp(el);
        } else if (rec.stage !== s) {
          // the lane's stage changed: its lamp travels from the old bin to the new one (FLIP on the bin's layout)
          const from = rec.el.getBoundingClientRect();
          rec.el.className = lampClass(l, s);
          b.lamps.append(rec.el);
          rec.stage = s;
          moveLamp(rec.el, from, rec.el.getBoundingClientRect());
          if (TRUNK.test(s) || s === "blocked") flash(b.bin);
        } else {
          rec.el.className = lampClass(l, s);
        }
      }
    }
    // lamps not in view: finished, past the cap, or their stage left the state
    for (const [key, rec] of S.lamps) {
      if (!live.has(key)) { S.lamps.delete(key); rec.el.remove(); }
    }
  }

  /* ---- the train: a car drives the gates into the trunk when done-today rises ---- */
  function runTrain(state, prev) {
    const now = state.tasks ? state.tasks.doneToday : null;
    const before = prev && prev.tasks ? prev.tasks.doneToday : null;
    if (now === null || before === null || now <= before) return;
    const R = S.refs;
    if (reduced()) { track(R.trunk.animate([{ opacity: 0.5 }, { opacity: 1 }], { duration: 300 })); return; }
    const dur = 1600;
    const end = Math.max(0, R.trunk.offsetLeft - 6 - R.car.offsetWidth - R.car.offsetLeft);
    track(R.car.animate([
      { transform: "translateX(0px)", opacity: 0 }, { transform: "translateX(0px)", opacity: 1, offset: 0.08 },
      { transform: `translateX(${end}px)`, opacity: 1, offset: 0.9 }, { transform: `translateX(${end}px)`, opacity: 0 },
    ], { duration: dur, easing: "cubic-bezier(.4,0,.2,1)" }));
    track(R.trunk.animate([{ boxShadow: "0 0 0 0 transparent" }, { boxShadow: "0 0 0 3px var(--fx-success)" },
      { boxShadow: "0 0 0 0 transparent" }], { duration: 1100, delay: dur * 0.85 }));
  }

  /* ---- builders for the rows that are rebuilt each update ---- */
  function chip(t) {
    const c = node("span", "sb-chip");
    c.append(node("b", "", t.id));
    if (t.state) c.append(node("span", "", t.state));
    return c;
  }
  // a machine's lanes as its last report had them: blocked, landing, and the rest, as one bar with its models
  function slot(m, mix) {
    const s = node("div", "sb-slot" + (m.online ? " on" : ""));
    const body = node("div", "sb-slot-body");
    const seen = m.seen ? "last seen " + utcClock(m.seen) : "no report time";
    body.append(node("b", "sb-slot-name", m.name || "unnamed machine"),
      node("span", "sb-slot-sub", `${fmt.int(m.sessions)} ${m.sessions === 1 ? "session" : "sessions"} · ${seen}`));
    if (mix && mix.n) {
      const bar = node("div", "sb-mix"), bad = node("i", "bad"), landing = node("i", "ok"), rest = node("i", "fl");
      bad.style.flexGrow = String(mix.blocked);
      landing.style.flexGrow = String(mix.landing);
      rest.style.flexGrow = String(mix.n - mix.blocked - mix.landing);
      bar.append(bad, landing, rest);
      const models = [...mix.models].sort((a, b) => b[1] - a[1]).slice(0, 3).map(([k, v]) => `${k} ${fmt.int(v)}`);
      body.append(bar, node("span", "sb-slot-sub", `${fmt.int(mix.n)} lanes at its last report · ${fmt.int(mix.blocked)} blocked` + (models.length ? " · " + models.join(" · ") : "")));
    }
    s.append(node("i", "sb-dot"), body, node("span", "sb-slot-state", m.online ? "online" : "offline"));
    return s;
  }
  function barRow(p, total) {
    const pct = total > 0 ? Math.max(0, Math.min(100, (p.cost / total) * 100)) : 0;
    const fill = node("i");
    fill.style.width = pct.toFixed(1) + "%";
    const bar = node("div", "sb-bar");
    bar.append(fill);
    const row = node("div", "sb-bar-row");
    row.append(node("span", "", p.name || "unlabelled"), bar, node("span", "", fmt.money(p.cost)));
    return row;
  }

  // the guard's share bar (allowed against refused, widths by count) and its sentence, as of the read time
  function guardHead(g, now) {
    const tot = g.allowed + g.refused, ok = node("i", "ok"), no = node("i", "no");
    ok.style.flexGrow = String(Math.max(0, g.allowed));
    no.style.flexGrow = String(Math.max(0, g.refused));
    const share = node("div", "sb-share");
    share.append(ok, no);
    const pct = tot > 0 ? (100 * g.refused) / tot : 0;
    const out = [share, node("p", "sb-note", pct.toFixed(1) + "% of the calls at the gate were refused in the last hour, as of " + utcClock(now.toISOString()) + ".")];
    if (g.rules.length) out.push(node("p", "sb-note", "Refused most, by rule:"));
    return out;
  }

  /* ---- the page ---- */
  const page = {
    id: "signal-board",
    name: "Signal board",
    blurb: "numbered panels of working mechanisms: stage bins with lane lamps, a train through the gates, spend, machine slots",

    mount(root, ctx) {
      if (S) page.unmount();
      S = { root, ctx, reduced: !!ctx.reduced, refs: null, bins: new Map(), lamps: new Map(), anims: new Set(), raf: new Map(), vals: new WeakMap() };
      root.classList.add("pg-signal-board");
      root.classList.toggle("is-light", ctx.theme === "light");
      build();
    },

    update(state, prev, ctx) {
      if (!S || !S.refs) return;
      S.ctx = ctx;
      S.reduced = !!ctx.reduced;
      const R = S.refs;
      const total = state.laneTotal || 0;
      const blocked = state.count("blocked") || 0;
      const T = state.tasks;
      const trains = Array.isArray(state.trains) ? state.trains : [];

      // band
      R.hl.classList.toggle("is-empty", total === 0);
      R.hWords.textContent = total ? " lanes are blocked" : "No lanes reported yet";
      tween(R.hBad, blocked);
      tween(R.hTot, total);
      count(R.sDone, T ? T.doneToday : null);
      tween(R.sTrains, trains.length);
      tween(R.sOn, state.onlineCount || 0);
      tween(R.sMach, state.machineCount || 0);
      R.clockB.textContent = utcClock(new Date().toISOString());

      // 01 lanes by stage
      updateBins(state, prev);
      R.laneTag.textContent = total ? `${fmt.int(total)} lanes` : "none reported";
      R.laneTag.textContent = total ? `${fmt.int(total)} open` + (state.landed ? ` · ${fmt.int(state.landed.lanes)} landed in 24 h` : "") : "none reported";
      R.laneNote.textContent = total ? "" : (state.machineCount ? "No machine reports a lane yet." : "No machine has reported to the hub yet.");

      // 02 queue: the next tasks as tiles (the focus task lit), the focus line and its step pills
      const P = window.SampoPages.fmt, q = Array.isArray(state.queue) ? state.queue : null, fo = state.focus;
      R.counts.hidden = !!q;
      count(R.qVals.active, T ? T.active : null);
      count(R.qVals.queued, T ? T.queued : null);
      count(R.qVals.blocked, T ? T.blocked : null);
      count(R.qVals.done, T ? T.doneToday : null);
      R.qTag.textContent = T ? `${fmt.int(T.active)} active · ${fmt.int(T.queued)} queued` : "no counts sent";
      // a chip: id, then its meta on one line ("FIX S · executing"), then the title (two lines at most)
      R.tiles.replaceChildren(...(q || []).slice(0, QUEUE_TILES).map(it => {
        const t = node("div", "sb-qt" + (fo && fo.id === it.id ? " is-focus" : ""));
        const meta = node("span", "sb-qm");
        const kind = [it.type, it.tier].filter(Boolean).join(" ").toUpperCase();
        const where = it.stage || it.status;
        meta.append(node("i", "sb-qd t-" + String(it.type || "task").toLowerCase()), node("span", "sb-qk", [kind, where].filter(Boolean).join(" · ")));
        t.append(node("b", "", it.id), meta);
        if (it.title) { const ti = node("span", "sb-qs", it.title); ti.title = it.title; t.append(ti); }
        return t;
      }));
      R.qMore.textContent = q && T && T.queued > q.length ? `next ${fmt.int(Math.min(q.length, QUEUE_TILES))} of ${fmt.int(T.queued)} queued` : (q && q.length ? `${fmt.int(q.length)} next in the queue` : "");
      R.qNote.hidden = !!q;
      R.qNote.textContent = notSent(state, "queue", "no machine sent its next tasks.");
      if (fo) {
        R.fNote.className = "sb-focus";
        R.fNote.replaceChildren(node("span", "k", "Focus"), node("span", "", fo.id + " · " + fo.title));
        const steps = ["build", "verify", "review", "close"], at = /clos|train|land/.test(fo.stage) ? 3 : /review|audit|document/.test(fo.stage) ? 2 : /verif/.test(fo.stage) ? 1 : 0;
        R.pills.replaceChildren(...steps.map((x, i) => node("span", "sb-pill" + (i === at ? " on" : i < at ? " done" : ""), x)),
          node("span", "sb-pill-t", "step " + fo.step + " · " + (fo.criteriaDone || 0) + "/" + (fo.criteriaTotal || 0) + " criteria"));
      } else {
        R.fNote.className = "sb-empty";
        R.fNote.textContent = notSent(state, "focus", "no machine sent a task in focus.");
        R.pills.replaceChildren();
      }

      // 03 trains and gates: what landed in 24 h, the gates' path, the newest landings
      const L = state.landed;
      R.trTag.textContent = trains.length ? "running" : "no train running";
      tween(R.trBig, L ? L.lanes : trains.length);
      R.trWhat.textContent = L ? "landed in 24 h" : "trains reported";
      R.trLine.textContent = L ? P.landedLine(L) : notSent(state, "landed", "no machine sent what landed.");
      R.chips.replaceChildren(...(L ? L.landings.slice(-LANDING_CHIPS).reverse().map(x => {
        const c = node("span", "sb-chip");
        c.append(node("b", "", x.tasks[0]), node("span", "", P.hhmm(x.at) + "Z" + (x.tasks.length > 1 ? " · " + fmt.int(x.tasks.length) + " lanes" : "")));
        return c;
      }) : trains.slice(0, TRAIN_CAP).map(chip)));
      count(R.trN, L ? L.lanes : (T ? T.doneToday : null));
      runTrain(state, prev);

      // 04 machines
      const ms = Array.isArray(state.machines) ? state.machines : [];
      R.mTag.textContent = state.machineCount ? `${fmt.int(state.onlineCount)} of ${fmt.int(state.machineCount)} online` : "none reported";
      // each machine's lanes, counted from the lanes it reported (by stage and by model)
      const mixes = new Map();
      (state.allLanes || []).forEach(l => {
        const r = mixes.get(l.machine) || { n: 0, blocked: 0, landing: 0, models: new Map() };
        r.n++;
        if (l.stage === "blocked") r.blocked++;
        else if (TRUNK.test(l.stage)) r.landing++;
        if (l.model) r.models.set(l.model.toLowerCase(), (r.models.get(l.model.toLowerCase()) || 0) + 1);
        mixes.set(l.machine, r);
      });
      R.slots.replaceChildren(...ms.slice(0, MACHINE_CAP).map(m => slot(m, mixes.get(m.name))));
      if (ms.length > MACHINE_CAP) R.slots.append(node("div", "sb-empty", `+${fmt.int(ms.length - MACHINE_CAP)} more machines`));
      if (!ms.length) R.slots.append(node("div", "sb-empty", "No machine has reported to the hub yet."));
      R.mNote.textContent = state.machineCount ? `${fmt.int(state.sessions)} ${state.sessions === 1 ? "session" : "sessions"} across ${fmt.int(state.machineCount)} ${state.machineCount === 1 ? "machine" : "machines"}` : "";
      // what the hub does not send yet, each feed by its name, with the time it was read
      const gaps = (state.missing || []).filter(m => typeof m === "string" && m);
      const stamp = utcClock(new Date().toISOString());
      // the feeds the machines do send (by what the state holds), then the gaps, each by its name
      const sentNow = [["landed 24 h", state.landed], ["spend today", state.spendDay], ["next tasks", state.queue],
        ["focus", state.focus], ["week allowance", state.allowance], ["guard", state.guard]].filter(f => f[1]).map(f => f[0]);
      R.mMiss.replaceChildren(
        Object.assign(node("p", "sb-note", "Sent as of " + stamp + " · " + sentNow.length + " of 6 feeds"),
          { title: "Sent, as of " + stamp + ": " + (sentNow.length ? sentNow.join(", ") + "." : "nothing yet.") }),
        ...(gaps.length ? [node("p", "sb-note", "Not sent yet:"),
          ...gaps.map(m => {
            const i = m.indexOf(":"), row = node("div", "sb-miss");
            row.append(node("b", "", i > 0 ? m.slice(0, i) : "feed"), node("span", "", i > 0 ? m.slice(i + 1).trim() : m));
            return row;
          })] : []));

      // 05 cost and allowance: today's spend against the cap and the week used, as two tanks and a ring
      const D = state.spendDay, A = state.allowance, sp = P.spend(D), wk = P.week(A);
      R.cTag.textContent = D && D.cap ? "cap " + fmt.money(D.cap).replace(/\.00$/, "") + " a day" : "no cap sent";
      R.tSpend.style.height = (D && sp.pct !== null ? Math.min(100, sp.pct) : 0).toFixed(1) + "%";
      R.tWeek.style.height = (A ? Math.min(100, A.used) : 0).toFixed(1) + "%";
      R.tSpendV.textContent = D ? fmt.money(D.usd) : "—";
      R.tWeekV.textContent = A ? Math.round(A.used) + "%" : "—";
      R.ring.style.setProperty("--p", String(A ? Math.min(100, A.used) : 0));
      R.ringV.textContent = A ? Math.round(A.used) + "%" : "—";
      const words = [];
      if (D) words.push(fmt.money(D.usd) + " today of " + (D.cap ? fmt.money(D.cap) + " cap" : "no cap") + (sp.left !== null ? ", " + fmt.money(sp.left) + " left" : "") + ".");
      if (A) words.push(Math.round(A.used) + "% of the week used" + (A.gone !== null ? " with " + Math.round(A.gone * 100) + "% gone" : "") + (wk.fullIn > 0 ? "; full in " + P.dur(wk.fullIn) : "") + ".");
      R.spSub.textContent = words.join(" ");
      // the day's spend split by provider (the usage rows' rollup), each bar its share of the total
      const sv = state.spend, pvs = sv && Array.isArray(sv.byProvider) ? sv.byProvider.slice(0, 4) : [];
      R.pvNote.textContent = pvs.length ? "Spend by provider, of " + fmt.money(sv.total) + " in the usage rows, as of " + utcClock(new Date().toISOString()) + ":"
        : "No provider split in the usage rows, as of " + utcClock(new Date().toISOString()) + ".";
      R.pv.replaceChildren(...pvs.map(p => barRow(p, sv.total)));
      // today's spend by hour (the hub's hourly bars, the last one the current hour), each bar scaled to the busiest hour
      const hr = D && Array.isArray(D.hourly) ? D.hourly : [], hmax = Math.max(1e-9, ...hr);
      const span = hr.length ? P.hourSpan(D) : null;
      R.hoursNote.textContent = span ? (span.crosses
        ? "Spend by hour, " + span.from + " yesterday to " + span.to + " today, of " + fmt.money(D.usd) + " today:"
        : "Spend by hour today, " + span.from + " to " + span.to + ", of " + fmt.money(D.usd) + ":") : "";
      R.hours.replaceChildren(...hr.map((v, i) => {
        const b = node("i", "");
        b.style.height = (100 * (v || 0) / hmax).toFixed(1) + "%";
        b.title = (P.hourOf(D, i) ? P.hourOf(D, i) + ":00 · " : "") + fmt.money(v || 0);
        return b;
      }));
      R.aNote.hidden = !!(D && A);
      R.aNote.textContent = !A ? notSent(state, "allowance", "no machine sent a weekly reading.") : !D ? notSent(state, "spendday", "no machine sent today's spend.") : "";

      // 06 guard: the last hour at the gate, calls let through and refused, the rules that refused most
      const g = state.guard;
      R.eTag.textContent = g ? "last hour" : "not sent";
      if (g) {
        R.eNote.className = "sb-gd";
        const max = Math.max(1, ...g.rules.map(r => r.n));
        // each rule: its label on a full-width line, then its bar and count beneath (never a label beside a narrow bar)
        R.eNote.replaceChildren(node("div", "sb-gd-n", null), ...guardHead(g, new Date()), ...g.rules.map(r => {
          const row = node("div", "sb-gr");
          const bar = node("div", "sb-bar"), fill = node("i");
          fill.style.width = (100 * r.n / max).toFixed(1) + "%";
          bar.append(fill);
          const lab = node("span", "sb-gr-l", r.rule);
          lab.title = r.rule;
          const line = node("div", "sb-gr-b");
          line.append(bar, node("span", "sb-gr-n", fmt.int(r.n)));
          row.append(lab, line);
          return row;
        }));
        const stat = (b, word) => { const c = node("span", "sb-gd-c"); c.append(b, node("span", "", word)); return c; };
        R.eNote.firstChild.append(stat(node("b", "", fmt.int(g.allowed)), "allowed"), stat(node("b", "bad", fmt.int(g.refused)), "refused"));
      } else {
        R.eNote.className = "sb-empty";
        R.eNote.textContent = "No machine sent the guard's counts.";
      }
    },

    theme(ctx) {
      if (!S) return;
      S.ctx = ctx;
      S.root.classList.toggle("is-light", ctx.theme === "light");
    },

    unmount() {
      if (!S) return;
      for (const id of S.raf.values()) cancelAnimationFrame(id);
      for (const a of S.anims) { try { a.cancel(); } catch (e) { /* already done */ } }
      S.root.classList.remove("pg-signal-board", "is-light");
      S = null;
    },
  };

  function build() {
    const R = (S.refs = {});
    R.band = node("header", "sb-band");
    const brand = node("div", "sb-brand");
    brand.append(node("b", "", "Factory"), node("span", "", "Overview · signal board"));

    const hwrap = node("div", "sb-hwrap");
    R.hl = node("h2", "sb-headline");
    R.hBad = node("b", "n bad", "0");
    R.hTot = node("b", "n", "0");
    R.hWords = node("span", "", " lanes are blocked");
    R.hl.append(R.hBad, node("span", "of", " of "), R.hTot, R.hWords);
    R.sub = node("p", "sb-sub");
    R.sDone = node("b", "", "0");
    R.sTrains = node("b", "", "0");
    R.sOn = node("b", "", "0");
    R.sMach = node("b", "", "0");
    R.sub.append(R.sDone, " done today · ", R.sTrains, " trains · ", R.sOn, " of ", R.sMach, " machines online");
    hwrap.append(R.hl, R.sub);

    const clock = node("div", "sb-clock");
    R.clockB = node("b", "", "--:--Z");
    clock.append(R.clockB, node("span", "", "last update"));
    R.band.append(brand, hwrap, clock);

    // row 1: lanes by stage (wide) and the queue counts
    R.r1 = node("div", "sb-r1");
    const lp = panel("01", "Lanes by stage", "sb-lanes-panel");
    R.laneTag = lp.tag;
    R.bins = node("div", "sb-bins");
    R.laneNote = node("p", "sb-note");
    lp.body.append(R.bins, R.laneNote);

    const qp = panel("02", "Queue", "sb-queue-panel");
    R.qTag = qp.tag;
    R.qVals = {};
    const counts = node("div", "sb-counts");
    [["active", "Active"], ["queued", "Queued"], ["blocked", "Blocked"], ["done", "Done today"]].forEach(([k, l]) => {
      const v = node("b", "", "—");
      R.qVals[k] = v;
      const cell = node("div", "sb-cell");
      cell.append(v, node("span", "", l));
      counts.append(cell);
    });
    R.counts = counts;
    R.tiles = node("div", "sb-tiles");
    R.qMore = node("p", "sb-note", "");
    R.qNote = node("p", "sb-empty", "");
    R.fNote = node("p", "sb-empty", "");
    R.pills = node("div", "sb-pills");
    qp.body.append(counts, R.tiles, R.qMore, R.qNote, R.fNote, R.pills);
    R.r1.append(lp.section, qp.section);

    // row 2: trains and gates, machines, cost, events
    R.r2 = node("div", "sb-r2");
    const tp = panel("03", "Trains and gates", "sb-trains-panel");
    R.trTag = tp.tag;
    const big = node("div", "sb-big");
    R.trBig = node("b", "", "0");
    R.trWhat = node("span", "", "trains reported");
    big.append(R.trBig, R.trWhat);
    R.trLine = node("p", "sb-note", "");
    R.track = node("div", "sb-track");
    R.rail = node("div", "sb-rail");
    R.gates = ["Check", "Suite", "Land"].map((g, i) => {
      const gate = node("div", "sb-gate g" + (i + 1));
      gate.append(node("span", "sb-gate-lab", g));
      return gate;
    });
    R.car = node("div", "sb-car");
    R.trunk = node("div", "sb-trunk");
    R.trN = node("b", "", "—");
    R.trunk.append(node("span", "", "Trunk"), R.trN);
    R.track.append(R.rail, ...R.gates, R.car, R.trunk);
    R.chips = node("div", "sb-chips");
    tp.body.append(big, R.trLine, R.track, R.chips);

    const mp = panel("04", "Machines", "sb-machines-panel");
    R.mTag = mp.tag;
    R.slots = node("div", "sb-slots");
    R.mNote = node("p", "sb-note", "");
    R.mMiss = node("div", "sb-miss-list");
    mp.body.append(R.slots, R.mNote, R.mMiss);

    const cp = panel("05", "Cost and allowance", "sb-cost-panel");
    R.cTag = cp.tag;
    const tank = (label) => {
      const t = node("div", "sb-tank");
      const glass = node("div", "sb-glass"), fill = node("i"), v = node("b", "", "—");
      glass.append(fill);
      t.append(glass, v, node("span", "", label));
      return { t, fill, v };
    };
    const ts = tank("of the daily cap"), tw = tank("of the week");
    R.tSpend = ts.fill; R.tSpendV = ts.v; R.tWeek = tw.fill; R.tWeekV = tw.v;
    R.ring = node("div", "sb-ring");
    R.ringV = node("b", "", "—");
    R.ring.append(R.ringV, node("span", "", "used"));
    const row = node("div", "sb-cost");
    row.append(ts.t, tw.t, R.ring);
    R.spSub = node("p", "sb-note", "");
    R.aNote = node("p", "sb-empty", "");
    R.pvNote = node("p", "sb-note", "");
    R.pv = node("div", "sb-bars");
    R.hoursNote = node("p", "sb-note", "");
    R.hours = node("div", "sb-hours");
    cp.body.append(row, R.spSub, R.pvNote, R.pv, R.hoursNote, R.hours, R.aNote);

    const ep = panel("06", "Guard", "sb-events-panel");
    R.eTag = ep.tag;
    R.eNote = node("p", "sb-empty", "");
    ep.body.append(R.eNote);

    R.r2.append(tp.section, mp.section, cp.section, ep.section);
    S.root.append(R.band, R.r1, R.r2);
  }

  window.SampoPages.register(page);
})();
