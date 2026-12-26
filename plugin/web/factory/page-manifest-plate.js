/* page-manifest-plate.js: the manifest-plate look's Overview page (T-13761). An engineering sheet: a title block over six
   FIG panels. FIG 2 draws one hatched bar per hub stage with the lanes tagged beneath it; a lane whose stage changed glides
   from its old tag to its new one, and a count tweens when it changes. Every number comes from the state pages.js adapt()
   builds; a field the hub does not send is named in an empty state, never guessed. DOM only: no markup strings, no style
   attributes (sizes go through element.style, colours through the --fx-* tokens in page-manifest-plate.css). */
(function () {
  "use strict";

  const TAGS_SHOWN = 6;          // lane tags beneath a stage bar before "+N more"
  const TAGS_SHOWN_TRAINS = 12;  // train ids named before "+N more"
  const QUEUE_SHOWN = 8;         // queue rows in FIG 1 (the figure's height is the row's; the rest is the queue count)
  const LANDINGS_SHOWN = 6;      // landings named in FIG 3, newest first
  const GLIDE_MS = 700;
  const TWEEN_MS = 900;
  // a short title for a queue row: the first clause, at most 44 characters; the full title is the row's hover
  function shortTitle(t) {
    const s = String(t || "").trim();
    const cut = s.split(/:\s|\s[—–-]\s|\.\s|\s\(/)[0];
    return cut.length > 44 ? cut.slice(0, 43).trimEnd() + "…" : cut;
  }
  const EASE = "cubic-bezier(.2,.7,.2,1)";
  const KINDS = ["k-a", "k-b", "k-c", "k-d", "k-e"];

  let S = null;  // the one mounted page: {root, ctx, r, last, primed, stageOf, tags, rows}

  const int = n => Math.round(Number(n) || 0).toLocaleString("en-US");
  const money = (n, d) => "$" + (Number(n) || 0).toLocaleString("en-US", { minimumFractionDigits: d, maximumFractionDigits: d });
  const clock = iso => { const t = Date.parse(iso || ""); return isNaN(t) ? "" : new Date(t).toISOString().slice(11, 16) + "Z"; };
  const stamp = ms => new Date(ms).toISOString().slice(0, 16).replace("T", " ") + "Z";
  const cap1 = s => String(s || "").replace(/^./, c => c.toUpperCase());

  function node(tag, cls, text) {
    const n = document.createElement(tag);
    if (cls) n.className = cls;
    if (text !== undefined && text !== null) n.textContent = String(text);
    return n;
  }
  function anim(elx, frames, opts) {
    if (elx && typeof elx.animate === "function") return elx.animate(frames, opts);
    return null;
  }
  // A figure panel: caption (FIG n, title, right-hand tag) over a body.
  function fig(n, title) {
    const tag = node("span", "mp-capr", "");
    const box = node("section", "mp-fig");
    box.setAttribute("aria-label", title);
    const body = node("div", "mp-body");
    box.append(node("div", "mp-cap", null), body);
    box.firstChild.append(node("i", "", n), node("b", "", title), tag);
    return { box, body, tag };
  }
  // An honest empty state: the panel says what it lacks.
  function empty(head, body) {
    const d = node("div", "mp-empty");
    d.append(node("b", "", head), node("span", "", body));
    return d;
  }
  // The state's own sentence for a field the hub does not send ("queue: ..."), or a plain fallback.
  function missingLine(state, key) {
    const list = Array.isArray(state.missing) ? state.missing : [];
    return list.find(x => typeof x === "string" && x.startsWith(key + ":")) || (key + ": the hub does not send this yet");
  }

  // Count up or down to a value; reduced motion cross-fades; the first value is shown as it is.
  function tween(n, to, fmt) {
    const ctx = S && S.ctx;
    const from = n._v === undefined ? to : n._v;
    n._v = to;
    if (n._raf) { cancelAnimationFrame(n._raf); n._raf = 0; }
    if (from === to || !ctx || ctx.reduced || typeof requestAnimationFrame !== "function") {
      n.textContent = fmt(to);
      if (from !== to && ctx && ctx.reduced) anim(n, [{ opacity: 0.35 }, { opacity: 1 }], { duration: 260 });
      return;
    }
    const t0 = performance.now();
    n.textContent = fmt(from);
    const step = now => {
      if (!S) return;
      const k = Math.min(1, (now - t0) / TWEEN_MS);
      n.textContent = fmt(from + (to - from) * (1 - Math.pow(1 - k, 3)));
      n._raf = k < 1 ? requestAnimationFrame(step) : 0;
    };
    n._raf = requestAnimationFrame(step);
  }

  function build(root) {
    const r = {};
    // title block: six cells, filled in update()
    r.tb = {};
    r.tbBox = node("div", "mp-tb");
    for (const [k, label] of [["lanes", "From"], ["mach", "To"], ["sess", "Ref"],
      ["trains", "Date"], ["spend", "Source"], ["seen", "Guard"]]) {
      const v = node("b", "", "-");
      r.tb[k] = v;
      r.tbBox.append(node("div", "", null));
      r.tbBox.lastChild.append(node("small", "", label), v);
    }
    // headline and its line
    r.h1 = node("h1", "", null);
    r.hN1 = node("span", "n", "");
    r.hMid = node("span", "", "");
    r.hN2 = node("span", "n", "");
    r.hEnd = node("span", "", "");
    r.h1.append(r.hN1, r.hMid, r.hN2, r.hEnd);
    r.heroSub = node("p", "", "");
    r.hero = node("div", "mp-hero");
    r.hero.append(r.h1, r.heroSub);

    // FIG 1 queue: the task counts the hub sends, and the two feeds it does not
    const f1 = fig("FIG 1", "Queue");
    r.qTag = f1.tag;
    r.tiles = node("div", "mp-tiles", null);
    r.tileN = {};
    for (const [k, label] of [["active", "Active"], ["queued", "Queued"], ["blocked", "Blocked"], ["doneToday", "Done today"]]) {
      const tile = node("div", "mp-tile", null);
      const num = node("span", "mp-num", "0");
      tile.append(num, node("span", "mp-lbl", label));
      r.tiles.append(tile);
      r.tileN[k] = num;
    }
    r.qNotes = node("div", "", null);
    f1.body.append(r.tiles, r.qNotes);

    // FIG 2 lanes by stage: the mechanism
    const f2 = fig("FIG 2", "Lanes by stage");
    f2.box.classList.add("w2");
    r.laneTag = f2.tag;
    r.lanes = node("div", "mp-lanes", null);
    r.laneNote = node("div", "mp-note", "");
    r.idle = node("div", "mp-idle", "");
    r.focusBox = node("div", "", null);
    f2.body.append(r.lanes, r.laneNote, r.focusBox);

    // FIG 3 trains
    const f3 = fig("FIG 3", "Trains and landings");
    r.trainTag = f3.tag;
    r.trainN = node("div", "mp-big", "0");
    r.trainSub = node("div", "mp-sub", "");
    r.brk = node("div", "", null);
    r.chips = node("div", "mp-tags", null);
    r.trainNote = node("div", "", null);
    f3.body.append(r.trainN, r.trainSub, r.brk, r.chips, r.trainNote);

    // FIG 4 machines
    const f4 = fig("FIG 4", "Machines");
    r.machTag = f4.tag;
    r.machList = node("div", "", null);
    r.machMiss = node("div", "mp-miss-box", null);
    f4.body.append(r.machList, r.machMiss);
    f4.box.classList.add("row-fill");  // stretches to the row's height; the missing-feed box sits at its foot

    // FIG 5 cost and allowance
    const f5 = fig("FIG 5", "Cost and allowance");
    r.costTag = f5.tag;
    r.costN = node("div", "mp-big", "-");
    r.costSub = node("div", "mp-sub", "");
    r.prov = node("div", "", null);
    r.tokens = node("div", "mp-sub", "");
    r.allow = node("div", "", null);
    f5.body.append(r.costN, r.costSub, r.prov, r.tokens, r.allow);

    r.foot = node("div", "mp-foot", null);
    r.grid = node("div", "mp-grid", null);
    r.grid.append(f1.box, f2.box, f3.box, f4.box, f5.box);
    root.append(r.tbBox, r.hero, r.grid, r.foot);
    return r;
  }

  function renderTitle(state) {
    const t = S.r.tb, ms = Array.isArray(state.machines) ? state.machines : [], fo = state.focus, g = state.guard;
    t.lanes.textContent = fo && fo.project ? "project " + fo.project : `${int(state.machineCount)} ${state.machineCount === 1 ? "machine" : "machines"}`;
    t.mach.textContent = "trunk";
    t.sess.textContent = fo ? fo.id : "no focus";
    t.trains.textContent = new Date().toISOString().slice(0, 10);
    let latest = 0;
    for (const m of ms) { const v = Date.parse(m.seen || ""); if (!isNaN(v) && v > latest) latest = v; }
    t.spend.textContent = latest ? "report " + clock(new Date(latest).toISOString()) : "no report";
    t.seen.textContent = g ? `${int(g.allowed)} allowed · ${int(g.refused)} refused` : "not sent";
  }

  function renderHero(state) {
    const r = S.r, total = Number(state.laneTotal) || 0, stages = Array.isArray(state.stages) ? state.stages : [];
    if (!total) {
      r.hN1.textContent = "";
      r.hN2.textContent = "";
      r.hMid.textContent = "No open lanes in the machines' reports";
      r.hEnd.textContent = "";
    } else if (stages.includes("blocked")) {
      tween(r.hN1, state.count("blocked") || 0, int);
      r.hMid.textContent = " of ";
      tween(r.hN2, total, int);
      r.hEnd.textContent = " open lanes are blocked";
    } else {
      tween(r.hN1, total, int);
      r.hMid.textContent = " open lanes across ";
      tween(r.hN2, stages.length, int);
      r.hEnd.textContent = " stages";
    }
    const L = state.landed, parts = [];
    if (L) {
      parts.push(`${int(L.count)} landings in 24 h`, `${int(L.trains)} trains`);
      if (L.leftOut !== null) parts.push(`${int(L.leftOut)} left out of the last train`);
    }
    if (state.tasks) parts.push(`${int(state.tasks.doneToday)} closed today`, `${int(state.tasks.queued)} queued`);
    parts.push(`${int(state.onlineCount)} of ${int(state.machineCount)} machines online`);
    r.heroSub.textContent = parts.join(" · ");
  }

  function renderQueue(state) {
    const r = S.r, t = state.tasks, q = Array.isArray(state.queue) ? state.queue : null, fo = state.focus;
    r.qTag.textContent = (t ? `${int(t.active)} active` : "no task counts") + (fo ? " · focus " + fo.id : "");
    r.tiles.hidden = !!q || !t;
    if (t && !q) {
      tween(r.tileN.active, t.active, int);
      tween(r.tileN.queued, t.queued, int);
      tween(r.tileN.blocked, t.blocked, int);
      tween(r.tileN.doneToday, t.doneToday, int);
    }
    const out = [];
    if (q) {
      const list = node("div", "mp-qlist", null);
      q.slice(0, QUEUE_SHOWN).forEach(it => {
        const row = node("div", "mp-qrow" + (fo && it.id === fo.id ? " is-focus" : ""), null);
        const tt = node("span", "", shortTitle(it.title));
        tt.title = it.title || "";  // the full title on hover
        row.append(node("b", "", it.id), tt, node("em", "", it.tier || ""));
        list.append(row);
      });
      out.push(list);
    } else out.push(empty("Queue list", missingLine(state, "queue").replace(/^queue: /, "")));
    if (q && !q.length) out.push(empty("Queue empty", "No task is queued on any machine as of " + stamp(Date.now()) + "."));
    if (q && q.length > QUEUE_SHOWN) out.push(node("div", "mp-note", `+${int(q.length - QUEUE_SHOWN)} more queued in run order`));
    const focusOut = [];
    if (fo) {
      const f = node("div", "mp-focus", null);
      f.append(node("p", "", fo.title),
        node("small", "", `Stage ${fo.stage || "unknown"} · step ${fo.step} · ${fo.criteriaDone || 0} of ${fo.criteriaTotal || 0} criteria met`));
      focusOut.push(f);
    } else focusOut.push(empty("Focus", missingLine(state, "focus").replace(/^focus: /, "")));
    r.qNotes.replaceChildren(...out);
    r.focusBox.replaceChildren(...focusOut);
  }

  function makeRow() {
    const root = node("div", "mp-lrow", null);
    const head = node("div", "mp-lhead", null);
    const count = node("span", "mp-lcount", "0");
    const name = node("span", "mp-lname", "");
    head.append(count, name);
    const track = node("div", "mp-track", null);
    const bar = node("div", "mp-bar", null);
    const tags = node("div", "mp-tags", null);
    const more = node("span", "mp-more", "");
    track.append(bar, tags);
    root.append(head, track);
    return { root, count, name, bar, tags, more };
  }

  // FIG 2: one row per stage that holds a lane, blocked first, then on the way to the trunk; each lane is a dot (the first
  // DOTS of a stage, then "+N"), and the trunk's row counts what landed in the last 24 h. A count tweens when it changes.
  const DOTS = 320;
  const RANK = { __proto__: null, blocked: 0, parked: 1, deferred: 1, captured: 2, planning: 3, ready: 4, building: 5, executing: 5, verify: 6,
    verifying: 6, review: 7, auditing: 7, documenting: 7, closing: 8, "in train": 9, landing: 10 };
  function dotRow(key, label, c, kind) {
    let row = S.rows.get(key);
    if (!row) { row = makeRow(); S.rows.set(key, row); }
    row.root.className = "mp-lrow " + kind;
    row.name.textContent = label;
    tween(row.count, c, int);
    row.bar.hidden = true;
    const want = Math.min(DOTS, c);
    while (row.tags.childElementCount > want) row.tags.lastChild.remove();
    while (row.tags.childElementCount < want) row.tags.append(node("i", "mp-dot2", null));
    row.more.textContent = c > want ? `+${int(c - want)}` : "";
    if (row.more.textContent) row.tags.append(row.more); else row.more.remove();
    return row.root;
  }
  function renderLanes(state) {
    const r = S.r;
    const named = Array.isArray(state.allStages) ? state.allStages : (Array.isArray(state.stages) ? state.stages : []);
    const total = Number(state.laneTotal) || 0;
    const stages = [...new Set(named)].filter(x => (Number(state.count(x)) || 0) > 0)
      .sort((a, b) => (a in RANK ? RANK[a] : 5.5) - (b in RANK ? RANK[b] : 5.5));
    r.laneTag.textContent = total ? `${int(total)} open` + (state.landed ? ` · ${int(state.landed.lanes)} landed in 24 h` : "") : "no open lanes";
    r.laneNote.hidden = true;
    if (!total) {
      r.lanes.replaceChildren(empty("No open lanes", "The machines report no lane in a stage."));
      S.rows.clear();
      return;
    }
    const rows = stages.map((st, i) => dotRow("s:" + st, cap1(st), Number(state.count(st)) || 0, st === "blocked" ? "k-block" : KINDS[i % KINDS.length]));
    if (state.landed) rows.push(dotRow("trunk", "Trunk, 24 h", state.landed.lanes, "k-trunk"));
    const idle = named.filter(x => !(Number(state.count(x)) > 0));
    r.idle.textContent = idle.length ? "No lane in " + idle.join(", ") + "." : "";
    r.idle.hidden = !idle.length;
    r.lanes.replaceChildren(...rows, r.idle);
  }

  function renderTrains(state) {
    const r = S.r, L = state.landed, trains = Array.isArray(state.trains) ? state.trains : [];
    const P = window.SampoPages.fmt;
    r.trainTag.textContent = trains.length ? "running" : "no train running";
    if (!L) {
      r.trainN.textContent = "-";
      r.trainSub.textContent = "";
      r.brk.replaceChildren();
      r.chips.replaceChildren();
      r.trainNote.replaceChildren(empty("Landings", missingLine(state, "landed").replace(/^landed: /, "")));
      return;
    }
    tween(r.trainN, L.lanes, int);
    r.trainSub.textContent = "landed in 24 h · " + P.landedLine(L);
    const grid = node("div", "mp-lgrid", null);
    L.landings.slice(-LANDINGS_SHOWN).reverse().forEach(x => {
      const c = node("div", "", null);
      c.append(node("b", "", x.tasks[0] + (x.tasks.length > 1 ? " +" + (x.tasks.length - 1) : "")), node("span", "", P.hhmm(x.at) + "Z"));
      grid.append(c);
    });
    if (L.landings.length) r.brk.replaceChildren(node("small", "mp-lbl", `last ${int(Math.min(LANDINGS_SHOWN, L.landings.length))} landings, newest first`), grid);
    else r.brk.replaceChildren(node("small", "mp-lbl", "No landing on the trunk in the last 24 h, as of " + stamp(Date.now()) + "."));
    r.chips.replaceChildren(...(trains.length ? trains.slice(0, TAGS_SHOWN_TRAINS).map(t => node("span", "mp-tag", t.id))
      : [node("span", "mp-sub", "No train is running as of " + stamp(Date.now()) + ".")]));
    r.trainNote.replaceChildren();
  }

  function renderMachines(state) {
    const r = S.r, ms = Array.isArray(state.machines) ? state.machines : [], all = Array.isArray(state.allLanes) ? state.allLanes : [];
    r.machTag.textContent = ms.length ? `${int(state.onlineCount)} of ${int(ms.length)} online` : "none reported";
    const rows = ms.map(m => {
      const row = node("div", "mp-mrow", null);
      row.append(node("span", m.online ? "mp-dot on" : "mp-dot", null));
      row.append(node("b", "", m.name || "unnamed machine"));
      row.append(node("em", "", `${int(m.sessions)} sessions`));
      // the lanes this machine reported, by stage: one strip of hatched segments, then the counts in words
      const lanes = all.filter(l => l.machine === m.name), by = new Map();
      lanes.forEach(l => by.set(l.stage, (by.get(l.stage) || 0) + 1));
      const stages = [...by].sort((a, b) => b[1] - a[1]);
      row.append(node("small", "", (m.online ? "reported " : "offline · last seen ") + (clock(m.seen) || "never") +
        " · " + int(lanes.length) + (lanes.length === 1 ? " lane" : " lanes")));
      const strip = node("div", "mp-mstrip", null);
      stages.forEach(([st, n], i) => {
        const seg = node("i", st === "blocked" ? "k-block" : KINDS[i % KINDS.length], null);
        seg.style.width = (n / lanes.length * 100).toFixed(2) + "%";
        strip.append(seg);
      });
      // the key: each stage's count, two to a row
      const key = node("div", "mp-mkey", null);
      if (stages.length) stages.forEach(([st, n]) => key.append(node("span", "", cap1(st) + " " + int(n))));
      else key.append(node("span", "", "No lane reported by this machine as of " + stamp(Date.now()) + "."));
      row.append(strip, key);
      return row;
    });
    if (!ms.length) rows.push(empty("No machine", "No machine has reported to the hub yet, as of " + stamp(Date.now()) + "."));
    r.machList.replaceChildren(...rows);
    // the feeds the hub does not send, one line each (the page names each); none is a line that says so, with its time
    const miss = (Array.isArray(state.missing) ? state.missing : []).filter(x => typeof x === "string");
    r.machMiss.replaceChildren(node("b", "", miss.length ? "Missing from the feed" : "Feed complete as of " + stamp(Date.now())),
      ...miss.map(x => {
        const cut = x.indexOf(":");
        const line = node("span", "mp-miss-line", null);
        line.append(node("i", "", cut > 0 ? x.slice(0, cut) : "feed"), node("span", "", cut > 0 ? x.slice(cut + 1).trim() : x));
        return line;
      }));
  }

  function renderCost(state) {
    const r = S.r, D = state.spendDay, A = state.allowance, P = window.SampoPages.fmt, sp = P.spend(D), wk = P.week(A);
    r.costTag.textContent = D ? (D.pooled > 1 ? D.pooled + " pooled accounts" : "one account") : "not sent";
    r.costN.hidden = true;
    r.costSub.textContent = D && D.cap ? `Pooled cap ${money(D.cap, 0)}/day · ${money(sp.left, 2)} left today` : D ? "No day cap is set." : missingLine(state, "spendday");
    const tank = (label, frac, big, kind) => {
      const t = node("div", "mp-tank " + kind, null);
      const glass = node("div", "mp-glass", null);
      const fill = node("i", "", null);
      fill.style.height = (Math.max(0, Math.min(1, frac)) * 100).toFixed(1) + "%";
      glass.append(fill);
      t.append(node("b", "", big), glass, node("small", "", label));
      return t;
    };
    const tanks = node("div", "mp-tanks", null);
    if (D) tanks.append(tank("spend today", D.cap ? D.usd / D.cap : 0, `${money(D.usd, 0)} of ${money(D.cap || 0, 0)}`, "t-spend"));
    if (A) tanks.append(tank("week used", A.used / 100, Math.round(A.used) + "% used", "t-week"));
    r.prov.replaceChildren(tanks);
    if (A) {
      const bar = node("div", "mp-wbar", null), fill = node("i", "", null), gone = node("b", "", null);
      fill.style.width = Math.min(100, A.used).toFixed(1) + "%";
      gone.style.left = Math.min(100, (A.gone || 0) * 100).toFixed(1) + "%";
      bar.append(fill, gone);
      const words = [];
      if (A.gone !== null) words.push(Math.round(A.gone * 100) + "% of the week gone");
      if (wk.fullIn > 0) words.push("at this pace the allowance runs out in " + P.dur(wk.fullIn));
      r.tokens.textContent = (words.join("; ") + "." + (A.projected !== null ? " Projected " + Math.round(A.projected) + "% at reset." : "")).replace(/^\./, "");
      r.allow.replaceChildren(bar);
    } else {
      r.tokens.textContent = "";
      r.allow.replaceChildren(empty("Allowance", missingLine(state, "allowance").replace(/^allowance: /, "")));
    }
  }

  function renderFoot(state) {
    const list = (Array.isArray(state.missing) ? state.missing : []).filter(m => m.indexOf("events:") !== 0);
    S.r.foot.hidden = !list.length;
    S.r.foot.replaceChildren(node("b", "", "Not fed by the hub yet"), ...list.map(m => node("span", "mp-miss", m)));
  }

  window.SampoPages.register({
    id: "manifest-plate",
    name: "Manifest plate",
    blurb: "an engineering sheet: a title block, hatched stage bars, lanes tagged beneath",
    mount(root, ctx) {
      if (S) this.unmount();
      root.classList.add("pg-manifest-plate");
      root.classList.toggle("mp-light", ctx.theme === "light");
      S = { root, ctx, r: null, last: null, primed: false, stageOf: new Map(), tags: new Map(), rows: new Map() };
      S.r = build(root);
    },
    update(state, prev, ctx) {
      if (!S || !state) return;
      S.ctx = ctx;
      renderTitle(state);
      renderHero(state);
      renderQueue(state);
      renderLanes(state);
      renderTrains(state);
      renderMachines(state);
      renderCost(state);
      renderFoot(state);
      S.last = state;
      S.primed = true;
    },
    theme(ctx) {
      if (!S) return;
      S.ctx = ctx;
      S.root.classList.toggle("mp-light", ctx.theme === "light");
      if (S.last) this.update(S.last, S.last, ctx);
    },
    unmount() {
      if (!S) return;
      S.root.classList.remove("pg-manifest-plate", "mp-light");
      S.root.replaceChildren();
      S = null;
    },
  });
})();
