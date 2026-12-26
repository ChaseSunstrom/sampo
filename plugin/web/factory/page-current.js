/* page-current.js: the Current look's Overview page (T-13761). Stage tanks share one scale: a tank's level is its lane count
   over SCALE. Each drawn lane is a mark in its tank; when its stage changes the mark glides along the channel into the next
   tank. Landing lanes flow into the trunk basin, which ripples when more land. Every number and mark comes from the state
   update() gets. A field the hub does not send shows an empty state that names it (state.missing). DOM nodes only: no
   markup strings, no style attributes; sizes and colours go through element.style and custom properties. */
(function () {
  "use strict";
  const NS = "http://www.w3.org/2000/svg";
  const SCALE = 300;          // one scale for every tank: level = lanes / SCALE, so a stage past SCALE fills and says its count
  const DOT_CAP = 160;        // marks drawn per tank; the rest of its lanes are counted as "+N more"
  const LANDING_CAP = 24;     // marks drawn in the trunk basin
  const QUEUE_CHIPS = 6;      // queue cards drawn; the caption says how many of the queued they are
  const EXIT_MS = 480;        // a mark fades this long before it leaves the page
  const TANK_LAB = 72;        // px at the top of a tank kept free of marks (its label)
  const TRUNK_LAB = 66;
  // one tank per stage in flow order. s is the tank's key; src lists the stage names the hub sends for it (the lane
  // stages in the machines' reports: captured, planning, ready, executing, verifying, closing, blocked, auditing; the
  // older names are kept so a renamed report still counts). Trunk = the lanes landing now.
  const STAGES = [
    { s: "blocked", label: "Blocked", c: "blocked", src: ["blocked"] },
    { s: "plan", label: "Planning", c: "plan", src: ["captured", "planning", "plan"] },
    { s: "ready", label: "Ready", c: "ready", src: ["ready"] },
    { s: "executing", label: "Building", c: "building", src: ["executing", "building", "build"] },
    { s: "verifying", label: "Verifying", c: "verifying", src: ["verifying", "verify"] },
    { s: "auditing", label: "Review", c: "auditing", src: ["auditing", "review"] },
    { s: "closing", label: "Closing", c: "closing", src: ["closing", "train", "in train"] },
    { s: "deferred", label: "Deferred", c: "deferred", src: ["deferred", "parked"] },
  ];
  const TRUNK = { s: "trunk", label: "Landing", src: ["landing", "landed"] };
  const PROV = ["money", "building", "verifying", "auditing"];
  const PAL = { __proto__: null,
    dark: { blocked: "#ff7b6b", plan: "#9ec3c8", ready: "#7dffb0", building: "#4fe3d0", verifying: "#36c4e6",
      auditing: "#a48bff", closing: "#6fd3ff", deferred: "#58717a", trunk: "#64f2b4", money: "#ffc75e",
      chan: "rgba(140,230,225,.42)" },
    light: { blocked: "#d9574a", plan: "#46696f", ready: "#14915f", building: "#0f9e8f", verifying: "#1586aa",
      auditing: "#6a53d6", closing: "#2a7fc4", deferred: "#7b9499", trunk: "#0f8a67", money: "#b7770f",
      chan: "rgba(10,90,100,.42)" },
  };

  const F = {
    int: n => Math.round(n).toLocaleString("en-US"),
    money: n => "$" + n.toFixed(2),
    clock: ms => (Number.isFinite(ms) ? new Date(ms).toISOString().slice(11, 16) + "Z" : ""),
  };
  const ease = t => 1 - Math.pow(1 - t, 3);

  function el(tag, props, ...kids) {
    const node = document.createElement(tag);
    const p = props || {};
    for (const k of Object.keys(p)) {
      const v = p[k];
      if (v === null || v === undefined || v === false) continue;
      if (k === "text") node.textContent = String(v);
      else if (k === "class") node.className = String(v);
      else if (k === "data") for (const d of Object.keys(v)) node.dataset[d] = String(v[d]);
      else node.setAttribute(k, String(v));
    }
    for (const c of kids.flat()) {
      if (c === null || c === undefined || c === false) continue;
      node.append(c instanceof Node ? c : document.createTextNode(String(c)));
    }
    return node;
  }
  function svgEl(tag, attrs, ...kids) {
    const node = document.createElementNS(NS, tag);
    for (const k of Object.keys(attrs || {})) node.setAttribute(k, String(attrs[k]));
    node.append(...kids);
    return node;
  }
  const stat = (v, label) => el("div", {}, el("b", { text: v }), label);
  // replaceChildren() turns null into the text "null": keep only real nodes
  const nn = (...xs) => xs.filter(x => x !== null && x !== undefined && x !== false);
  const countOf = (state, d) => d.src.reduce((n, name) => n + state.count(name), 0);
  const lanesOf = (state, d) => d.src.flatMap(name => (state.ofAll || state.of)(name));
  const missingLine = (state, key) =>
    (state.missing || []).find(m => m.startsWith(key + ":")) || (key + ": not sent by the hub");

  // a liquid surface across the viewBox (0 0 100 18), the body below it; the svg sits above the liquid's top edge
  function wavePath(phase, amp, k) {
    let d = "M0 18";
    for (let x = 0; x <= 100; x += 5) d += ` L${x} ${(9 + amp * Math.sin(phase + x * k * 0.0628)).toFixed(2)}`;
    return d + " L100 18Z";
  }
  function liquid(paths, amp, k) {
    const wave = svgEl("svg", { viewBox: "0 0 100 18", preserveAspectRatio: "none" });
    const path = svgEl("path", {});
    wave.append(path);
    paths.push({ el: path, amp, k });
    return el("div", { class: "cu-liq" }, wave, el("i"));
  }

  let inst = null;  // the one mounted page: its nodes, tweens and marks

  function mount(root, ctx) {
    unmount();
    const I = inst = {
      root, ctx, reduced: false, dead: false, raf: 0, tanks: {}, paths: [], dots: new Map(), tweens: new Map(),
      vals: {}, timers: new Set(), last: null, prev: null, ro: null,
    };
    root.classList.add("pg-current");
    build(I);
    applyPalette(I, ctx.theme);
    setReduced(I, !!ctx.reduced);
    [...root.querySelectorAll(".cu-top, .cu-tank, .cu-card")].forEach((n, i) => {
      n.classList.add("cu-in");
      n.style.animationDelay = (40 * i) + "ms";
    });
    if (typeof ResizeObserver === "function") {
      I.ro = new ResizeObserver(() => layout(I));
      I.ro.observe(root);
    }
    if (ctx.signal) ctx.signal.addEventListener("abort", () => { if (inst === I) unmount(); }, { once: true });
    ensureLoop(I);
  }

  function setReduced(I, v) {
    I.reduced = v;
    I.root.classList.toggle("is-reduced", v);
  }

  function applyPalette(I, theme) {
    const P = PAL[theme === "light" ? "light" : "dark"];
    const st = I.root.style;
    for (const k of Object.keys(P)) {
      if (k === "chan") { st.setProperty("--chan", P.chan); continue; }
      st.setProperty("--c-" + k, P[k]);
      st.setProperty("--c-" + k + "-line", P[k] + "66");
      st.setProperty("--c-" + k + "-soft", P[k] + "22");
    }
  }

  function build(I) {
    // headline and clock
    I.h1n = el("span", { class: "n" }, "0");
    I.h1of = el("span", { class: "o", text: " of " });
    I.h1open = el("span", {}, "0");
    I.h1tail = el("span", { class: "o" });
    I.sub = el("p", { class: "cu-sub" });
    I.clockTxt = document.createTextNode("");
    const head = el("header", { class: "cu-top" },
      el("div", {}, el("h1", {}, I.h1n, I.h1of, I.h1open, I.h1tail), I.sub),
      el("div", { class: "cu-clock" }, I.clockTxt, el("span", { text: "snapshot" })));

    // the stage tanks
    I.tanksWrap = el("div", { class: "cu-tanks" });
    for (const s of STAGES) {
      const liq = liquid(I.paths, 2.4, 1.6);
      const b = el("b", {}, "0");
      const more = el("span", { class: "cu-more" });
      const zero = el("p", { class: "cu-zero" });  // an empty tank says so, with the snapshot time
      const tank = el("div", { class: "cu-tank", data: { s: s.s } }, el("div", { class: "cu-gl" }), liq,
        el("div", { class: "cu-lab" }, b, el("span", { text: s.label }), more), zero);
      tank.style.setProperty("--k", `var(--c-${s.c})`);
      tank.style.setProperty("--line", `var(--c-${s.c}-line)`);
      tank.style.setProperty("--soft", `var(--c-${s.c}-soft)`);
      I.tanksWrap.append(tank);
      I.tanks[s.s] = { def: s, tank, liq, b, more, zero, n: 0 };
    }

    // the trunk basin: the landing stage
    I.trunkN = el("b", {}, "0");
    I.trunkLiq = liquid(I.paths, 3, 1.1);
    I.trunkWhat = el("span", { text: "landing now" });
    I.trunk = el("div", { class: "cu-trunk" }, I.trunkLiq, el("div", { class: "cu-lab cu-lab-t" }, I.trunkN, I.trunkWhat));
    I.trunkStats = el("div", { class: "cu-stat" });
    I.trainTag = el("span", {});
    I.trainBox = el("div", {});
    I.trainCard = el("section", { class: "cu-card" }, el("h2", {}, el("span", { text: "Trains" }), I.trainTag), I.trainBox);
    I.trunkCard = el("section", { class: "cu-card" },
      el("h2", {}, el("span", { text: "Trunk basin" }), el("span", { text: "lanes flow in" })), I.trunk, I.trunkStats);

    // allowance and spend: the ring has no feed (allowance null), the spend tank shows the provider split
    I.capTag = el("span", { text: "not sent" });
    I.allowTxt = el("p", { class: "cu-empty" });
    I.ringPct = el("b", { text: "—" });
    I.ringArc = el("div", { class: "cu-ring-ph", "aria-hidden": "true" });
    const ringBox = el("div", { class: "c" }, I.ringArc, el("div", {}, I.ringPct, el("span", { text: "week used" })));
    I.mStack = el("div", { class: "cu-mtank" });
    I.spendN = el("b", {}, "—");
    I.spendNote = el("p", { class: "cu-note" });
    I.projTxt = el("p", { class: "cu-note" });
    I.provHead = el("p", { class: "cu-note" });
    I.spendRows = el("ul", { class: "cu-list" });
    I.allowCard = el("section", { class: "cu-card cu-acard" },
      el("h2", {}, el("span", { text: "Allowance and spend" }), I.capTag),
      el("div", { class: "cu-ring" }, ringBox, I.allowTxt),
      el("div", { class: "cu-money" }, I.mStack, el("div", {}, I.spendN, I.spendNote, I.projTxt, I.provHead, I.spendRows)));
    I.side = el("div", { class: "cu-side" }, I.trainCard, I.trunkCard, I.allowCard);

    // the bottom row: queue, machines, focus
    I.qTag = el("span", {});
    I.queueBox = el("div", {});
    I.mTag = el("span", {});
    I.mBox = el("div", {});
    I.fTag = el("span", { text: "not sent" });
    I.focusBox = el("div", { class: "cu-focus" });
    I.bottom = el("div", { class: "cu-bottom" },
      el("section", { class: "cu-card" }, el("h2", {}, el("span", { text: "Queue" }), I.qTag), I.queueBox),
      el("section", { class: "cu-card cu-fcard" }, el("h2", {}, el("span", { text: "Focus" }), I.fTag), I.focusBox));
    I.other = el("p", { class: "cu-note" });
    const left = el("div", { class: "cu-left" }, I.tanksWrap, I.other, I.bottom);
    I.main = el("div", { class: "cu-main" }, left, I.side);

    // the foot names every feed the hub does not send
    I.foot = el("footer", { class: "cu-foot" });

    // overlays over the whole page: channels between tanks and the marks that flow along them
    I.chan = svgEl("svg", { class: "cu-chan", "aria-hidden": "true" });
    I.field = el("div", { class: "cu-field", "aria-hidden": "true" });
    I.root.replaceChildren(head, I.main, I.foot, I.chan, I.field);
  }

  /* ---- tweens: one rAF loop moves counts, levels and the ambient waves ---- */
  function tween(I, key, to, dur, apply) {
    const from = key in I.vals ? I.vals[key] : 0;
    if (I.reduced || dur <= 0 || from === to) {
      I.tweens.delete(key);
      I.vals[key] = to;
      apply(to);
      return;
    }
    I.tweens.set(key, { from, to, dur, t0: null, apply });
    ensureLoop(I);
  }
  function ensureLoop(I) {
    if (I.raf || I.dead) return;
    if (I.reduced && I.tweens.size === 0) return;
    I.raf = requestAnimationFrame(now => tick(I, now));
  }
  function tick(I, now) {
    I.raf = 0;
    if (I.dead) return;
    for (const [key, j] of I.tweens) {
      if (j.t0 === null) j.t0 = now;
      const t = Math.min(1, (now - j.t0) / j.dur);
      const v = j.from + (j.to - j.from) * ease(t);
      I.vals[key] = v;
      j.apply(v);
      if (t >= 1) I.tweens.delete(key);
    }
    if (!I.reduced) waves(I, now);
    ensureLoop(I);
  }
  function waves(I, now) {
    const ph = now / 620;
    I.paths.forEach((p, i) => p.el.setAttribute("d", wavePath(ph + i * 0.7, p.amp, p.k)));
  }
  function later(I, ms, fn) {
    const t = setTimeout(() => { I.timers.delete(t); fn(); }, ms);
    I.timers.add(t);
  }

  /* ---- update: the state in, the page moves from prev to it ---- */
  function update(state, prev, ctx) {
    const I = inst;
    if (!I || !state) return;
    I.ctx = ctx;
    setReduced(I, !!ctx.reduced);
    I.last = state;
    const blocked = countOf(state, STAGES[0]);
    const landing = countOf(state, TRUNK);
    const open = Math.max(0, state.laneTotal - landing);
    I.h1n.hidden = !open;
    I.h1of.hidden = !open;
    I.h1open.hidden = !open;
    I.h1tail.textContent = open ? " open lanes are blocked" : "No open lanes reported by the hub";
    tween(I, "h1n", blocked, 1100, v => { I.h1n.textContent = F.int(v); });
    tween(I, "h1open", open, 1100, v => { I.h1open.textContent = F.int(v); });

    const t = state.tasks;
    const machines = `${F.int(state.onlineCount)} of ${F.int(state.machineCount)} machines online · ${F.int(state.sessions)} sessions`;
    I.sub.textContent = t
      ? `${machines} · ${F.int(t.active)} active tasks · ${F.int(t.queued)} queued · ${F.int(t.blocked)} blocked tasks`
      : `${machines} · task counts not sent`;
    const seen = state.machines.map(m => Date.parse(m.seen || "")).filter(Number.isFinite);
    I.clockTxt.textContent = seen.length ? F.clock(seen.reduce((a, b) => Math.max(a, b))) : "no report";

    for (const s of STAGES) {
      const T = I.tanks[s.s];
      const n = countOf(state, s);
      T.n = n;
      tween(I, "n:" + s.s, n, 1100, v => { T.b.textContent = F.int(v); });
      // an empty stage names itself with the snapshot time the page shows, never a bare zero
      T.zero.textContent = n === 0 ? `none ${s.label.toLowerCase()}${I.clockTxt.textContent && I.clockTxt.textContent !== "no report" ? " · as of " + I.clockTxt.textContent : ""}` : "";
      tween(I, "lv:" + s.s, Math.min(1, n / SCALE), 1300, v => { T.liq.style.height = (v * 100).toFixed(2) + "%"; });
    }
    // the trunk basin holds what landed in the last 24 h (the ledger's landings); without that feed, what is landing now
    const landed = state.landed ? state.landed.lanes : landing;
    I.trunkWhat.textContent = state.landed ? "landed in 24 h" : "landing now";
    tween(I, "trunkN", landed, 1100, v => { I.trunkN.textContent = F.int(v); });
    tween(I, "lv:trunk", Math.min(1, Math.max(0.06, landed / 60)), 1400, v => { I.trunkLiq.style.height = (v * 100).toFixed(2) + "%"; });
    if (prev && prev.landed && state.landed && state.landed.lanes > prev.landed.lanes) pulseTrunk(I);
    // lanes in a stage the tanks do not name: counted in the headline, named here
    const named = new Set([...STAGES, TRUNK].flatMap(d => d.src));
    const other = state.stages.filter(x => !named.has(x) && state.count(x) > 0).map(x => `${x} ${F.int(state.count(x))}`);
    const otherN = state.laneTotal - landing - STAGES.reduce((n, s) => n + I.tanks[s.s].n, 0);
    I.other.textContent = otherN > 0 ? `${F.int(otherN)} more lanes in stages with no tank: ${other.join(", ")}` : "";

    renderTrains(I, state);
    renderSpend(I, state);
    renderQueue(I, state);
    renderMachines(I, state);
    renderFocus(I, state);
    const notSent = (state.missing || []).filter(m => m.indexOf("events:") !== 0);
    I.foot.replaceChildren(...(notSent.length ? nn(el("span", { text: "Not sent by the hub:" }), ...notSent.map(m => el("span", { class: "cu-chip", text: m }))) : []));
    layout(I);
    if (I.reduced) waves(I, 0);
    ensureLoop(I);
  }

  function pulseTrunk(I) {
    const cls = I.reduced ? "is-flash" : "is-ripple";
    I.trunk.classList.remove("is-flash", "is-ripple");
    void I.trunk.offsetWidth;
    I.trunk.classList.add(cls);
    later(I, 1200, () => I.trunk.classList.remove(cls));
  }

  function renderTrains(I, state) {
    const trains = state.trains, L = state.landed, P = window.SampoPages.fmt;
    I.trainTag.textContent = trains.length ? "running" : "none running";
    const lands = L ? L.landings.slice(-4).reverse() : [];
    I.trainBox.replaceChildren(...nn(
      el("p", { class: "cu-note", text: L ? P.landedLine(L) : "No machine sent what landed on the trunk." }),
      lands.length ? el("ul", { class: "cu-grid2" }, ...lands.map(x =>
        el("li", {}, el("span", { class: "cu-id", text: x.tasks[0] + (x.tasks.length > 1 ? " +" + (x.tasks.length - 1) : "") }),
          el("em", { text: P.hhmm(x.at) + "Z" })))) : null,
      trains.length ? el("p", { class: "cu-note", text: "Running: " + trains.slice(0, 3).map(t => t.id).join(", ") }) : null));
    const t = state.tasks;
    I.trunkStats.replaceChildren(
      stat(L ? F.int(L.count) : "—", "landings in 24 h"),
      stat(L && L.minPerLane !== null ? F.int(L.minPerLane) + " min" : "—", "per lane"),
      stat(L && L.leftOut !== null ? F.int(L.leftOut) : "—", "left out"),
      stat(t ? F.int(t.doneToday) : "—", "closed today"));
  }

  function renderSpend(I, state) {
    const P = window.SampoPages.fmt, A = state.allowance, D = state.spendDay, wk = P.week(A), sp = P.spend(D);
    // the ring: the week used; the words: the share gone and when it runs out at this pace
    I.ringPct.textContent = A ? Math.round(A.used) + "%" : "—";
    I.ringArc.style.setProperty("--p", String(A ? Math.min(100, A.used) : 0));
    I.allowTxt.className = A ? "cu-note" : "cu-empty";
    I.allowTxt.replaceChildren(...(A ? nn(el("b", { text: "Week: " + Math.round(A.used) + "% used" }),
      A.gone !== null ? " with " + Math.round(A.gone * 100) + "% of the week gone." : ".",
      wk.fullIn > 0 ? " At this pace the allowance runs out in " + P.dur(wk.fullIn) + "." : " At this pace it lasts to the reset.")
      : [missingLine(state, "allowance")]));
    I.capTag.textContent = D && D.cap ? "cap " + F.money(D.cap).replace(/\.00$/, "") + " a day" : "no cap sent";
    // the projection (the hub's own figures) and the day's spend split by provider, the usage rows' rollup
    const pj = [];
    if (A && A.projected !== null) pj.push(Math.round(A.projected) + "% projected by the reset");
    if (wk && wk.resetsIn > 0) pj.push("resets in " + P.dur(wk.resetsIn));
    I.projTxt.textContent = pj.length ? pj.join(" · ") + "." : "";
    const pv = state.spend && Array.isArray(state.spend.byProvider) ? state.spend.byProvider.slice(0, 4) : [];
    const stamp = F.clock(Date.now());
    I.provHead.textContent = pv.length ? "Spend by provider, as of " + stamp + "." : "No provider split in the usage rows, as of " + stamp + ".";
    I.spendRows.replaceChildren(...pv.map((p, i) => el("li", {},
      el("span", { class: "cu-sw", data: { p: String(i) } }), el("span", { class: "cu-name", text: p.name || "unlabelled" }),
      el("em", { text: F.money(p.cost) }))));
    if (!D) {
      I.spendN.textContent = "—";
      I.spendNote.textContent = missingLine(state, "spendday");
      I.mStack.replaceChildren();
      return;
    }
    tween(I, "spend", D.usd, 1200, v => { I.spendN.textContent = F.money(v) + " today"; });
    const fill = el("i", { class: "cu-seg" });
    fill.style.setProperty("--k", "var(--c-money)");
    fill.style.flexGrow = String(Math.max(0.02, Math.min(1, (sp.pct || 0) / 100)));
    const rest = el("i", { class: "cu-seg cu-rest" });
    rest.style.flexGrow = String(Math.max(0, 1 - Math.min(1, (sp.pct || 0) / 100)));
    I.mStack.replaceChildren(rest, fill);
    I.spendNote.textContent = D.cap ? "of " + F.money(D.cap) + (D.pooled > 1 ? ", " + D.pooled + " pooled accounts." : ", one account.") +
      " " + F.money(sp.left) + " left." : "No day cap is set.";
  }

  function renderQueue(I, state) {
    const t = state.tasks, q = Array.isArray(state.queue) ? state.queue : null, foc = state.focus ? state.focus.id : "";
    I.qTag.textContent = t ? `${F.int(t.active)} active` : "";
    // a queue card: its id, its meta on one line ("FIX S · executing"), its title below (two lines at most)
    I.queueBox.replaceChildren(...nn(
      q ? el("ul", { class: "cu-chips" }, ...q.slice(0, QUEUE_CHIPS).map(it => {
        const kind = [it.type, it.tier].filter(Boolean).join(" ").toUpperCase();
        return el("li", { class: it.id === foc ? "is-focus" : "" }, el("b", { text: it.id }),
          el("span", { class: "cu-meta", text: [kind, it.stage || it.status].filter(Boolean).join(" · ") }),
          it.title ? el("span", { class: "cu-qt", text: it.title, title: it.title }) : null);
      })) : null,
      q && t ? el("p", { class: "cu-note", text: `next ${F.int(Math.min(q.length, QUEUE_CHIPS))} of ${F.int(t.queued)} queued` }) : null,
      !q && t ? el("div", { class: "cu-bignum" }, el("b", { text: F.int(t.queued) }), el("span", { text: "queued on the machines" })) : null,
      !q ? el("p", { class: "cu-empty", text: missingLine(state, "queue") }) : null));
  }

  function renderMachines(I, state) {
    const ms = state.machines;
    I.mTag.textContent = `${F.int(state.onlineCount)} of ${F.int(state.machineCount)} online`;
    I.mBox.replaceChildren(...nn(
      ms.length
        ? el("ul", { class: "cu-list cu-machines" }, ...ms.slice(0, 6).map(m => el("li", { class: m.online ? "on" : "" },
          el("i"), el("span", { class: "cu-name", text: m.name || "unnamed" }),
          el("em", { text: `${F.int(m.sessions)} sessions · ${(m.seen && F.clock(Date.parse(m.seen))) || "no report"}` }))))
        : el("p", { class: "cu-empty", text: "No machine has reported to the hub yet." }),
      ms.length > 6 ? el("p", { class: "cu-note", text: `+${F.int(ms.length - 6)} more machines` }) : null));
  }

  function renderFocus(I, state) {
    const fo = state.focus, g = state.guard;
    I.fTag.textContent = fo ? fo.stage || "in focus" : "none";
    // the next queued task (the first queue row that is not the focus task), at the card's foot
    const q = Array.isArray(state.queue) ? state.queue : null;
    const nx = q ? q.find(it => !fo || it.id !== fo.id) || null : null;
    const next = nx
      ? el("div", { class: "cu-next" }, el("span", { class: "cu-k", text: "Next in the queue" }),
        el("div", { class: "cu-nrow" }, el("b", { text: nx.id }),
          el("span", { class: "cu-meta", text: [[nx.type, nx.tier].filter(Boolean).join(" ").toUpperCase(), nx.stage || nx.status].filter(Boolean).join(" · ") })),
        nx.title ? el("p", { class: "cu-qt", text: nx.title, title: nx.title }) : null)
      : el("p", { class: "cu-empty cu-next", text: q ? `No other task queued, as of ${F.clock(Date.now())}.` : missingLine(state, "queue") });
    if (!fo) {
      I.focusBox.replaceChildren(el("p", { class: "cu-empty", text: missingLine(state, "focus") }), next);
      return;
    }
    I.focusBox.replaceChildren(...nn(
      el("p", { class: "cu-ftitle", text: fo.title }),
      el("p", { class: "cu-note", text: `${fo.id} · step ${fo.step} · ${fo.criteriaDone || 0} of ${fo.criteriaTotal || 0} criteria met` }),
      fo.criteria.length ? el("ul", { class: "cu-crit" }, ...fo.criteria.map(c => el("li", { class: c.ok ? "ok" : "" }, el("i"), el("span", { text: c.text })))) : null,
      g ? el("p", { class: "cu-note", text: `guard ${F.int(g.allowed)} allowed · ${F.int(g.refused)} refused in the last hour` }) : null,
      next));
  }

  /* ---- layout: where each mark sits, the channels, the "+N more" counts ---- */
  function placeIn(lanes, key, r, top) {
    const pad = 10, cell = 6, step0 = 8;
    const availW = r.w - pad * 2, availH = r.h - top - pad;
    let st = step0;
    while (st > cell && Math.floor(availW / st) * Math.floor(availH / st) < lanes.length) st--;
    const cols = Math.max(1, Math.floor(availW / st));
    const rows = Math.max(0, Math.floor(availH / st));
    const shown = Math.min(lanes.length, cols * rows);
    const out = [];
    for (let k = 0; k < shown; k++) {
      const c = k % cols, rw = Math.floor(k / cols);
      out.push({ id: lanes[k].task, c: key, x: r.x + pad + c * st, y: r.y + r.h - pad - cell - rw * st });
    }
    return out;
  }

  function layout(I) {
    const state = I.last;
    if (!state || I.dead) return;
    const rb = I.root.getBoundingClientRect();
    const rel = node => {
      const r = node.getBoundingClientRect();
      return { x: r.left - rb.left, y: r.top - rb.top, w: r.width, h: r.height };
    };
    const wanted = new Map();
    for (const s of STAGES) {
      const T = I.tanks[s.s];
      const pts = placeIn(lanesOf(state, s).slice(0, DOT_CAP), s.c, rel(T.tank), TANK_LAB);
      for (const p of pts) if (!wanted.has(p.id)) wanted.set(p.id, p);
      const rest = countOf(state, s) - pts.length;
      T.more.textContent = rest > 0 ? `+${F.int(rest)} more` : "";
    }
    const landedMarks = state.landed ? state.landed.landings.flatMap(x => x.tasks).map(task => ({ task: "landed:" + task })) : lanesOf(state, TRUNK);
    const tp = placeIn(landedMarks.slice(0, LANDING_CAP), "trunk", rel(I.trunk), TRUNK_LAB);
    for (const p of tp) if (!wanted.has(p.id)) wanted.set(p.id, p);

    for (const [id, p] of wanted) {
      let d = I.dots.get(id);
      if (d && I.reduced && d.c !== p.c) { removeDot(I, id, d); d = null; }  // reduced motion: a stage change cross-fades
      if (!d) {
        d = makeDot(I, p.c);
        I.dots.set(id, d);
        setBox(d.el, p.x, p.y);
        d.el.style.opacity = "0";
        requestAnimationFrame(() => { if (!d.leaving) d.el.style.opacity = "1"; });
      } else {
        d.leaving = false;
        if (d.c !== p.c) { d.c = p.c; d.el.style.setProperty("--k", `var(--c-${p.c})`); }
        setBox(d.el, p.x, p.y);
        d.el.style.opacity = "1";
      }
    }
    for (const [id, d] of I.dots) if (!wanted.has(id) && !d.leaving) removeDot(I, id, d);

    // channels: a dashed flow from each tank to the next on the same row, and from the last tank to the trunk
    const C = I.chan;
    C.setAttribute("viewBox", `0 0 ${rb.width} ${rb.height}`);
    C.replaceChildren();
    const rects = STAGES.map(s => rel(I.tanks[s.s].tank));
    const tr = rel(I.trunk);
    const flow = (x1, y1, x2, y2) => {
      const mx = (x1 + x2) / 2;
      C.append(svgEl("path", { class: "cu-flow", d: `M${x1} ${y1} C${mx} ${y1 - 10} ${mx} ${y2 + 10} ${x2} ${y2}` }));
    };
    for (let i = 0; i + 1 < rects.length; i++) {
      const a = rects[i], b = rects[i + 1];
      if (b.x > a.x + a.w + 4 && Math.abs(a.y - b.y) < 4) { const y = a.y + a.h * 0.42; flow(a.x + a.w, y, b.x, y); }
    }
    const last = rects[rects.length - 1];
    if (tr.x > last.x + last.w + 4) flow(last.x + last.w, last.y + last.h * 0.42, tr.x, tr.y + tr.h / 2);
  }

  function makeDot(I, key) {
    const node = el("span", { class: "cu-dot" });
    node.style.setProperty("--k", `var(--c-${key})`);
    I.field.append(node);
    return { el: node, c: key, leaving: false };
  }
  function setBox(node, x, y) {
    node.style.transform = `translate(${x.toFixed(1)}px, ${y.toFixed(1)}px)`;
  }
  function removeDot(I, id, d) {
    d.leaving = true;
    d.el.style.opacity = "0";
    later(I, EXIT_MS, () => {
      if (!d.leaving) return;
      d.el.remove();
      if (I.dots.get(id) === d) I.dots.delete(id);
    });
  }

  function theme(ctx) {
    const I = inst;
    if (!I) return;
    I.ctx = ctx;
    setReduced(I, !!ctx.reduced);
    applyPalette(I, ctx.theme);
    if (I.last) update(I.last, null, ctx);
  }

  function unmount() {
    const I = inst;
    if (!I) return;
    I.dead = true;
    if (I.raf) cancelAnimationFrame(I.raf);
    I.raf = 0;
    for (const t of I.timers) clearTimeout(t);
    I.timers.clear();
    I.tweens.clear();
    if (I.ro) I.ro.disconnect();
    I.dots.clear();
    inst = null;
  }

  window.SampoPages.register({
    id: "current",
    name: "Current",
    blurb: "lanes flow through stage tanks along channels",
    mount,
    update,
    theme,
    unmount,
  });
})();
