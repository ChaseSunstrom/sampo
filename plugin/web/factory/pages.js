/* pages.js: each look's Overview page (T-13761). A look registers one module here; the Overview mounts the page of the look
   the viewer picked (looks.js: html[data-look]) and feeds it the hub's real rows. A look with no page yet keeps the Fleet
   hero (hero.js) so nothing is blank while the ports land. A module is {id, name, blurb, mount(root, ctx), update(state,
   prev, ctx), theme(ctx), unmount()}. The state is adapt()'s shape; a field the hub does not send is null and the page
   says so in an empty state (state.missing names each one). Nothing here writes HTML strings or style attributes. */
(function () {
  "use strict";
  const table = new Map();
  const ORDER = [];

  function register(mod) {
    if (!mod || typeof mod.id !== "string" || !/^[a-z][a-z0-9-]{0,31}$/.test(mod.id) ||
        typeof mod.mount !== "function" || typeof mod.update !== "function") {
      throw new TypeError("a page is {id, name, mount, update, theme, unmount}");
    }
    if (!table.has(mod.id)) ORDER.push(mod.id);
    table.set(mod.id, mod);
  }

  const str = v => (typeof v === "string" && v.trim() ? v.trim() : "");
  const num = v => (typeof v === "number" && isFinite(v) ? v : null);
  // a figure held to the range its look is drawn for: the hub keeps the ranges (report.py), and a page must not hang on one that slipped
  const lim = (v, lo, hi) => { const n = num(v); return n === null ? null : Math.min(hi, Math.max(lo, n)); };

  /* the adapter: the hub's machines and usage rows in; the page shape out. Built on hero.js's adapter, plus the counts the
     machine reports carry. Anything the hub does not send is null, never a guess. */
  function adapt(machines, usage) {
    const base = window.SampoHero && window.SampoHero.adapt ? window.SampoHero.adapt(machines, usage) : null;
    const ms = (Array.isArray(machines) ? machines : []).filter(m => m && typeof m === "object");
    const tasks = { active: 0, queued: 0, blocked: 0, doneToday: 0, reported: 0 };
    const taskTotals = {};  // Glass distinguishes missing counters from a reported zero.
    let sessions = 0;
    ms.forEach(m => {
      const t = m.tasks && typeof m.tasks === "object" ? m.tasks : null;
      if (t) {
        let reported = false;
        for (const field of ["active", "queued", "blocked", "done_today"]) {
          const value = num(t[field]);
          if (value === null) continue;
          const key = field === "done_today" ? "doneToday" : field;
          tasks[key] += value;
          taskTotals[key] = tasks[key];
          reported = true;
        }
        if (reported) tasks.reported++;
      }
      sessions += Array.isArray(m.sessions) ? m.sessions.length : 0;
    });
    const online = ms.filter(m => m.online === true).length;
    const spend = base && base.spend ? base.spend : null;
    const rows = (Array.isArray(usage) ? usage : []).filter(r => r && typeof r === "object");
    const tokensIn = rows.reduce((n, r) => n + (num(r.tokens_in) || 0), 0);
    const tokensOut = rows.reduce((n, r) => n + (num(r.tokens_out) || 0), 0);
    const fed = feeds(ms);
    // every lane (the hero adapter draws only its first lanes): the looks that draw a mark per lane read these
    const all = [], groups = new Map(), lanesOf = m => (Array.isArray(m.lanes) ? m.lanes : []);
    const H = window.SampoHero, named = H && H.stageNames ? H.stageNames(ms, lanesOf) : s => s;
    ms.forEach((m, index) => lanesOf(m).forEach(l => {
      if (!l || typeof l !== "object" || !str(l.task) || !str(l.stage)) return;
      const t = l.train && typeof l.train === "object" ? str(l.train.id) : "";
      const lane = { task: str(l.task), project: str(l.project), stage: named(str(l.stage).toLowerCase()), title: str(l.title), step: num(l.step),
        steps: num(l.steps), stepText: str(l.why) || str(l.step), model: str(l.model), machine: str(m.name), machineIndex: index,
        online: m.online === true, at: H && H.when ? H.when(l.started) : NaN, train: t };
      all.push(lane);
      if (!groups.has(lane.stage)) groups.set(lane.stage, []);
      groups.get(lane.stage).push(lane);
    }));
    const missing = [
      fed.landed ? "" : "landed: no machine sent what landed on the trunk in the last 24 h",
      fed.spendDay ? "" : "spendday: no machine sent today's spend against the day's cap",
      fed.queue ? "" : "queue: no machine sent its next tasks, only counts",
      fed.focus ? "" : "focus: no machine sent a task in focus",
      fed.allowance ? "" : "allowance: no machine sent a weekly allowance reading",
      "events: this page does not read lane events; Work tree and Changes do",
    ].filter(Boolean);
    const fleet = ms.map(m => ({
      name: str(m.name), online: m.online === true, seen: str(m.last_report_at),
      sessions: Array.isArray(m.sessions) ? m.sessions.length : 0,
      load: ["cpu", "mem", "disk"].map(k => lim(m.load?.[k], 0, 100)),
      failing: Array.isArray(m.tests?.failing) ? m.tests.failing.map(str).filter(Boolean) : [],
      asks: Array.isArray(m.asks) ? m.asks.filter(a => a && str(a.id) &&
        !(Date.parse(str(a.expires)) <= Date.now())) : [],
    }));
    return {
      stages: base ? base.stages : [], lanes: base ? base.lanes : [], laneTotal: base ? base.total : 0,
      laneMore: base ? base.more : 0, trains: base ? base.trains : [], count: base ? base.count : () => 0,
      of: base ? base.of : () => [], machines: fleet,
      onlineCount: online, machineCount: ms.length, sessions,
      tasks: tasks.reported ? tasks : null, taskTotals,
      spend: spend ? { total: spend.total, byProvider: spend.models, tokensIn, tokensOut, rows: rows.reduce((n, r) => n + (num(r.rows) || 1), 0) } : null,
      allowance: fed.allowance, queue: fed.queue, focus: fed.focus, events: null,
      landed: fed.landed, spendDay: fed.spendDay, guard: fed.guard,
      projects: window.SampoFactory.kit.reportedProjects(ms),
      allLanes: all, ofAll: s => groups.get(s) || [],
      // every stage a lane is in, the hero's ladder first (its list stops at 12 stages; these go on to stageNames' last)
      allStages: [...new Set((base ? base.stages : []).concat([...groups.keys()]))],
      attention: attention(fleet, all, fed), missing,
    };
  }

  // One finding per actionable issue, ordered by impact. An offline machine's
  // last load, tests and asks describe an old report, not current incidents.
  function attention(fleet, lanes, feeds) {
    const issues = [];
    const add = (priority, icon, title, detail, view, lane) =>
      issues.push({ priority, icon, title, detail, view, lane });
    fleet.forEach(m => {
      const name = m.name || "Unnamed machine";
      if (!m.online) {
        add(5, "machine", name + " offline", m.seen ? "Last report " + window.SampoFactory.fmt.ago(m.seen) : "No report yet", "machines");
        return;
      }
      if (m.asks.length) add(0, "ask", name + " · " + m.asks.length + " pending " + (m.asks.length === 1 ? "decision" : "decisions"),
        str(m.asks[0].text) || str(m.asks[0].id), "queue");
      if (m.failing.length) add(2, "alert", name + " · " + m.failing.length + " failing test " +
        (m.failing.length === 1 ? "class" : "classes"), m.failing[0], "machines");
      const [cpu, mem, disk] = m.load;
      if (mem >= 90 || disk >= 90 || cpu >= 100) {
        const readings = [mem >= 90 && Math.round(mem) + "% memory", disk >= 90 && Math.round(disk) + "% disk",
          cpu >= 100 && "CPU load at capacity"].filter(Boolean);
        add(mem >= 90 || disk >= 90 ? 1 : 4, "pulse", name + " · " + readings.join(", "),
          disk >= 90 ? "Check space before the next build" : "Let heavy jobs finish before starting more", "machines");
      }
    });
    // Old blockers remain available in Lanes without displacing a new decision.
    const blocked = lanes.filter(l => l.online && l.stage === "blocked");
    const recent = blocked.filter(l => !(l.at < Date.now() - 86400e3));
    for (const l of recent) {
      add(2, "alert", l.task + " blocked", [l.project, l.stepText || l.title, l.machine].filter(Boolean).join(" · "), "lanes", l.task);
      issues.at(-1).project = l.project;
    }
    const older = blocked.length - recent.length;
    if (older) add(6, "alert", older + (older === 1 ? " older blocked lane" : " older blocked lanes"),
      "No update in 24 hours · Review backlog", "lanes");
    const { spendDay: d, allowance: a, landed } = feeds;
    if (d?.cap && d.usd + d.assumed >= d.cap)
      add(1, "cost", "Daily cap reached", fmt.spend(d).line, "costs");
    if (a && (a.used >= 100 || a.projected > 100) && !(Date.parse(a.resetsAt) <= Date.now()))
      add(3, "cost", a.used >= 100 ? "Weekly allowance exhausted" : "Weekly allowance at risk", fmt.week(a).line || Math.round(a.used) + "% used", "costs");
    if (landed?.leftOut > 0) add(4, "train", landed.leftOut + (landed.leftOut === 1 ? " lane" : " lanes") + " left out",
      "Review the last merge train", "trains");
    return issues.sort((a, b) => a.priority - b.priority);
  }

  /* a machine's spend_day told apart: what was spent, and what is only assumed, for the runs that told no cost (its own usd holds
     both). The one place that splits them: the Overview's looks and the Machines page read it, and fmt.assumed says it. */
  function dayMoney(d) {
    const at = k => Math.max(0, (d && typeof d === "object" && num(d[k])) || 0), assumed = Math.min(at("usd"), at("assumed"));
    return { usd: at("usd") - assumed, assumed };
  }

  /* T-13761: the overview feeds the machines' reports carry (live.feeds on each machine): what landed on the trunk in
     24 h, today's spend against the day's cap, the weekly allowance, the task in focus, the guard's last hour and the
     queue's next tasks. Several machines: counts add up, lists merge by time, and the allowance and focus come from the
     machine that reported last. A feed no machine sent is null. */
  function feeds(ms) {
    const isObj = v => v && typeof v === "object" && !Array.isArray(v);
    const byNew = ms.slice().sort((a, b) => String(b.last_report_at || "").localeCompare(String(a.last_report_at || "")));
    const of = (key, list) => byNew.map(m => m[key])
      .filter(v => (list ? Array.isArray(v) : isObj(v)));
    const iso = v => (typeof v === "string" && !isNaN(Date.parse(v)) ? v : null);

    // a landing without a task is none, and one with a time to come is its machine's wrong clock: it would push out the others
    const lands = of("landed"), soon = Date.now() + 600e3;
    const landings = lands.flatMap(l => (Array.isArray(l.landings) ? l.landings : []))
      .filter(x => isObj(x) && iso(x.at) && Date.parse(x.at) <= soon && Array.isArray(x.tasks))
      .map(x => ({ at: x.at, tasks: x.tasks.filter(t => typeof t === "string" && t).slice(0, 20) })).filter(x => x.tasks.length)
      .sort((a, b) => Date.parse(a.at) - Date.parse(b.at));
    const landed = lands.length ? {
      windowH: lim(lands[0].window_h, 1, 168) || 24,
      lanes: lands.reduce((n, l) => n + (num(l.lanes) || 0), 0),
      trains: lands.reduce((n, l) => n + (num(l.trains) || 0), 0),
      leftOut: lands.map(l => num(l.left_out)).filter(v => v !== null).reduce((a, b) => Math.max(a, b), -1),
      minPerLane: lands.map(l => num(l.min_per_lane)).find(v => v !== null) ?? null,
      count: landings.length, landings: landings.slice(-240),
    } : null;
    if (landed && landed.leftOut < 0) landed.leftOut = null;

    const reportedDays = of("spend_day").filter(d => num(d.usd) !== null);
    const days = reportedDays.filter(d => str(d.day) === str(reportedDays[0].day));
    let spendDay = null;
    if (days.length) {
      // Reports may straddle an hour boundary. Line bars up by timestamp,
      // keeping the newest machine's window, never by array position alone.
      const anchor = days.find(d => iso(d.hour0) && Array.isArray(d.hourly) && d.hourly.length);
      const start = anchor ? Date.parse(anchor.hour0) : NaN;
      const hourly = anchor ? Array(Math.min(48, anchor.hourly.length)).fill(0) : [];
      for (const d of days) {
        if (!iso(d.hour0) || !Array.isArray(d.hourly)) continue;
        const offset = (Date.parse(d.hour0) - start) / 3600e3;
        if (!Number.isInteger(offset)) continue;
        d.hourly.slice(0, 48).forEach((v, i) => {
          const at = offset + i;
          if (at >= 0 && at < hourly.length) hourly[at] += num(v) || 0;
        });
      }
      const caps = days.map(d => num(d.cap)).filter(v => v !== null);
      const money = days.map(dayMoney), sum = k => money.reduce((n, d) => n + d[k], 0);
      spendDay = {
        usd: sum("usd"), assumed: sum("assumed"),  // usd: spent for certain, so each look's figure is that; the cap counts both (fmt.spend)
        cap: caps.length ? caps.reduce((a, b) => Math.max(a, b)) : null,
        pooled: days.reduce((n, d) => Math.max(n, num(d.pooled) || 1), 1), hourly: hourly.map(v => v || 0), day: str(days[0].day),
        hour0: anchor?.hour0 || null, excludedDays: reportedDays.length - days.length,
      };
    }

    const al = of("allowance").find(a => num(a.used) !== null) || null;
    const allowance = al ? {
      used: lim(al.used, 0, 1000), gone: lim(al.gone, 0, 1), projected: lim(al.projected, 0, 1e5), resetsAt: iso(al.resets_at),
      fullAt: iso(al.full_at), readAt: iso(al.read_at),
      series: (Array.isArray(al.series) ? al.series.slice(-200) : []).map(v => lim(v, 0, 1000)).filter(v => v !== null),
    } : null;

    const fo = byNew.find(m => m.online && str(m.focus?.id))?.focus || of("focus").find(f => str(f.id)) || null;
    const steps = fo ? lim(fo.steps_total, 0, 1000) : null, done = fo ? lim(fo.steps_done, 0, 1000) : null;
    const focus = fo ? {
      id: str(fo.id), title: str(fo.title), stage: str(fo.stage), project: str(fo.project), type: str(fo.type),
      tier: str(fo.tier), stepsDone: done, stepsTotal: steps,
      step: steps !== null ? (done || 0) + "/" + steps : "",
      stepText: str(fo.step_text), criteriaDone: num(fo.criteria_done), criteriaTotal: num(fo.criteria_total),
      criteria: (Array.isArray(fo.criteria) ? fo.criteria.slice(0, 20) : []).filter(isObj).map(c => ({ text: str(c.text), ok: !!c.ok })),
    } : null;

    const gs = of("guard");
    let guard = null;
    if (gs.length) {
      const rules = new Map();
      gs.forEach(g => (Array.isArray(g.rules) ? g.rules : []).forEach(r => {
        if (isObj(r) && str(r.rule)) rules.set(str(r.rule), (rules.get(str(r.rule)) || 0) + (num(r.n) || 0));
      }));
      guard = {
        allowed: gs.reduce((n, g) => n + (num(g.allowed) || 0), 0), refused: gs.reduce((n, g) => n + (num(g.refused) || 0), 0),
        rules: [...rules].sort((a, b) => b[1] - a[1]).slice(0, 12).map(([rule, n]) => ({ rule, n })),
      };
    }

    const qs = of("queue", true);
    const queue = qs.length ? qs.flat().filter(q => isObj(q) && str(q.id)).slice(0, 12).map(q => ({
      id: str(q.id), title: str(q.title), type: str(q.type), tier: str(q.tier), stage: str(q.stage), step: str(q.step),
      status: str(q.status), project: str(q.project),
    })) : null;
    return { landed, spendDay, allowance, focus, guard, queue };
  }

  const scheme = () => {
    const s = document.documentElement.dataset.scheme;
    return s === "light" || s === "dark" ? s : "dark";
  };

  /* the host: the Overview's box. It mounts the picked look's page (or the fallback hero) and follows the look and the scheme
     without a reload. fallback() gives the Fleet hero's {el, draw(machines, usage)} or null. */
  function host(box, ctx, fallback) {
    let cur = null, fb = null, last = null, rows = null, prev = null;
    const ctxOf = () => ({ theme: scheme(), reduced: window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches,
      signal: ctx.signal, org: ctx.org, href: ctx.href });
    // a look that can't draw a report says so on the page: a picture that stands still reads as a machine that does
    const said = (node, e) => {
      node.querySelector(":scope > .page-fault")?.remove();
      if (!e) return;
      console.warn("factory page: " + (e && e.message || e));
      const p = document.createElement("p");
      p.className = "page-fault";
      p.setAttribute("role", "alert");
      p.textContent = "This look could not draw the last report. It tries again with the next one; the other views and looks still work.";
      node.prepend(p);
    };
    // under every look alike: the part of the day's money that nobody knows for certain
    const noted = (node, state) => {
      let p = node.querySelector(":scope > .page-note");
      const line = fmt.assumed(state.spendDay);
      if (!line) { p?.remove(); return; }
      if (!p) {
        p = document.createElement("p");
        p.className = "page-note";
      }
      if (p !== node.lastElementChild) node.append(p);
      if (p.textContent !== line) p.textContent = line;
    };
    // T-13761: html[data-page] names the mounted look page, so the shell can give the Overview to it full width
    const mark = id => { if (id) document.documentElement.dataset.page = id; else delete document.documentElement.dataset.page; };
    function unmountCur() {
      if (!cur) return;
      try { cur.mod.unmount(); } catch (e) { /* a page that threw on the way out is gone */ }
      cur = null;
      mark(null);
    }
    function show() {
      const id = window.SampoLooks ? window.SampoLooks.get() : null;
      const mod = id ? table.get(id) : null;
      if (!mod) {
        unmountCur();
        if (!fb) fb = fallback ? fallback() : null;
        box.replaceChildren(...(fb ? [fb.el] : []));
        if (fb && last) fb.draw(last, rows);
        return;
      }
      unmountCur();
      const node = document.createElement("div");
      node.className = "page-host";
      node.dataset.look = id;
      box.replaceChildren(node);
      cur = { mod, node };
      mark(id);
      try {
        mod.mount(node, ctxOf());
        if (last) {
          const state = adapt(last, rows);
          noted(node, state);
          mod.update(state, null, ctxOf());
          prev = state;
        }
      } catch (e) { said(node, e); }  // the Overview still stands
    }
    show();
    const onLook = () => show();
    const onScheme = () => { if (cur) { try { cur.mod.theme(ctxOf()); } catch (e) { /* kept */ } } };
    document.addEventListener("sampo-look", onLook);
    const mo = new MutationObserver(onScheme);
    mo.observe(document.documentElement, { attributes: true, attributeFilter: ["data-scheme"] });
    return {
      tick() {
        if (cur && prev && cur.mod.tick) cur.mod.tick();
      },
      feed(machines, usage) {
        last = machines; rows = usage;
        if (cur) {
          try {
            const state = adapt(machines, usage);
            noted(cur.node, state);
            cur.mod.update(state, prev, ctxOf());
            prev = state;
            said(cur.node, null);
          } catch (e) { said(cur.node, e); }  // the page keeps what it drew
        } else if (fb) fb.draw(machines, usage);
      },
      close() {
        document.removeEventListener("sampo-look", onLook);
        mo.disconnect();
        unmountCur();
      },
    };
  }

  /* T-13761: the words and figures every look's feed panels share, so ten pages say the same thing the same way */
  const int = v => Math.round(Number(v) || 0).toLocaleString("en-US");
  const usd = (v, dp = 2) => "$" + (Number(v) || 0).toLocaleString("en-US", { minimumFractionDigits: dp, maximumFractionDigits: dp });
  function dur(s) {  // seconds as "6 d 9 h", "13 h 4 min", "42 min"
    s = Math.max(0, Number(s) || 0);
    const d = Math.floor(s / 86400), h = Math.floor((s % 86400) / 3600), m = Math.floor((s % 3600) / 60);
    return d ? d + " d " + h + " h" : h ? h + " h " + m + " min" : m + " min";
  }
  const hhmm = iso => { const t = Date.parse(iso || ""); return isNaN(t) ? "" : new Date(t).toISOString().slice(11, 16); };
  const fmt = {
    int, usd, dur, hhmm,
    // the local hour ("07") a spend bar began: bar i of hourly, given hour0
    hourOf(d, i) {
      const t = d && d.hour0 ? Date.parse(d.hour0) + i * 3600e3 : NaN;
      return isNaN(t) ? "" : String(new Date(t).getHours()).padStart(2, "0");
    },
    // the spend bars' span: {from, to, crosses}, "06:00" and "05:00" as local clock times; crosses when the first bar
    // began on the day before the last one (the bars run over midnight, so the labels need the day)
    hourSpan(d) {
      const n = d && Array.isArray(d.hourly) ? d.hourly.length : 0, t0 = d && d.hour0 ? Date.parse(d.hour0) : NaN;
      if (!n || isNaN(t0)) return null;
      const a = new Date(t0), b = new Date(t0 + (n - 1) * 3600e3), clock = x => String(x.getHours()).padStart(2, "0") + ":00";
      return { from: clock(a), to: clock(b), crosses: a.toDateString() !== b.toDateString() };
    },
    // the landed feed's one line: "18 lanes · 18 landings · 0 trains · 403 min per lane · 2 left out"
    landedLine(l) {
      if (!l) return "";
      const p = [int(l.count) + (l.count === 1 ? " landing" : " landings") + (l.count > l.landings.length ? " (the newest " + int(l.landings.length) + " are drawn)" : ""),
        int(l.trains) + (l.trains === 1 ? " train" : " trains")];
      if (l.minPerLane !== null) p.push(int(l.minPerLane) + " min per lane");
      if (l.leftOut !== null) p.push(int(l.leftOut) + " left out of the last train");
      return p.join(" · ");
    },
    // today's spend against the cap: {pct, left, line}. The cap holds what is assumed too
    spend(d) {
      if (!d) return null;
      const all = d.usd + (d.assumed || 0), pct = d.cap ? (all / d.cap) * 100 : null, left = d.cap ? Math.max(0, d.cap - all) : null;
      const pool = d.pooled > 1 ? " pooled cap (" + d.pooled + " accounts)" : " day cap";
      return { pct, left, line: d.cap ? Math.round(pct) + "% of the " + usd(d.cap) + pool + " · " + usd(left) + " left" : "no day cap set" };
    },
    // dayMoney's two sums in words, "" where nothing is assumed
    assumed(d) {
      return !d || !(d.assumed >= 0.005) ? "" :
        usd(d.usd) + " spent today, and " + usd(d.assumed) + " assumed for runs that told no cost; the day's cap counts both";
    },
    // the weekly allowance: {resetsIn, fullIn, line}
    week(a, now) {
      if (!a) return null;
      now = now || Date.now();
      const rs = a.resetsAt ? (Date.parse(a.resetsAt) - now) / 1000 : null, fl = a.fullAt ? (Date.parse(a.fullAt) - now) / 1000 : null;
      const p = [];
      if (a.projected !== null) p.push(Math.round(a.projected) + "% projected by the reset");
      if (rs !== null && rs > 0) p.push("resets in " + dur(rs));
      if (fl !== null && fl > 0) p.push("full in " + dur(fl));
      return { resetsIn: rs, fullIn: fl, line: p.join(" · ") };
    },
    // the focus task's step words: "verifying · step 2/2 · 0/1 criteria"
    focusLine(f) {
      if (!f) return "";
      const p = [f.stage || "no stage"];
      if (f.stepsTotal !== null) p.push("step " + f.step);
      if (f.criteriaTotal) p.push(f.criteriaDone + "/" + f.criteriaTotal + " criteria");
      return p.join(" · ");
    },
    guardLine(g) {
      if (!g) return "";
      return "guard allowed " + int(g.allowed) + " · refused " + int(g.refused) + (g.rules.length ? " · top rule " + g.rules[0].rule : "") + " (last hour)";
    },
  };
  /* the landings as dots on a window ending now: [{at, x (0..1), n}] grouped when closer than mergeS seconds */
  function landingDots(landed, hours, now, mergeS) {
    if (!landed) return [];
    now = now || Date.now();
    const t0 = now - hours * 3600e3, out = [];
    for (const l of landed.landings) {
      const t = Date.parse(l.at);
      if (!(t >= t0 && t <= now + 60e3)) continue;
      const g = out.find(x => Math.abs(x.t - t) < (mergeS || 600) * 1000);
      if (g) { g.n += l.tasks.length; g.tasks.push(...l.tasks); } else out.push({ t, at: l.at, n: l.tasks.length, tasks: l.tasks.slice() });
    }
    out.forEach(g => { g.x = Math.max(0, Math.min(1, (g.t - t0) / (now - t0))); });
    return out;
  }

  /* the Sampo mark (the shell's #i-mark symbol), for a page's own brand line: never a generic glyph */
  function mark(cls) {
    const NS = "http://www.w3.org/2000/svg";
    const svg = document.createElementNS(NS, "svg");
    svg.setAttribute("class", cls || "pg-mark");
    svg.setAttribute("aria-hidden", "true");
    const use = document.createElementNS(NS, "use");
    use.setAttribute("href", "#i-mark");
    svg.appendChild(use);
    return svg;
  }

  window.SampoPages = {
    register,
    mark,
    get: id => table.get(id) || null,
    list: () => ORDER.slice(),
    adapt,
    host,
    dayMoney,
    fmt,
    landingDots,
  };
})();
