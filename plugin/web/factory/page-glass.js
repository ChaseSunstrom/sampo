/* Factory overview. Keep filters, keyboard focus and the chart cursor across
   reports. Time comes from the machine report, never from a usage refresh. */
(function () {
  "use strict";
  const P = window.SampoPages, F = P.fmt, kit = window.SampoFactory.kit;
  const NS = "http://www.w3.org/2000/svg";
  const STAGE = new Map([
    ["blocked", "error"], ["parked", "muted"], ["deferred", "muted"], ["in train", "train"],
    ["review", "cost"], ["auditing", "cost"], ["verify", "task"], ["verifying", "task"],
  ]);
  const oldLane = (l, now) => l.at > 0 && now - l.at > 86400e3;
  const moving = (l, now) => l.online && kit.atWork(l.stage) && !oldLane(l, now);
  const num = n => n == null ? "—" : F.int(n);
  const count = (n, one, many = one + "s") => num(n) + " " + (n === 1 ? one : many);
  const el = (tag, cls, text) => {
    const node = document.createElement(tag);
    if (cls) node.className = cls;
    if (text != null) node.textContent = text;
    return node;
  };
  const label = text => el("span", "", text);
  const muted = text => el("span", "pg-muted", text);
  const empty = text => el("p", "pg-empty", text);
  const id = text => el("span", "pg-id", text);
  const icon = name => {
    const svg = document.createElementNS(NS, "svg"), use = document.createElementNS(NS, "use");
    svg.setAttribute("class", "line-icon");
    svg.setAttribute("aria-hidden", "true");
    use.setAttribute("href", "#i-" + name);
    svg.append(use);
    return svg;
  };
  const link = (href, cls, text) => {
    const a = el("a", cls, text);
    a.href = href;
    return a;
  };
  const button = (text, action) => {
    const b = el("button", "", text);
    b.type = "button";
    b.addEventListener("click", action);
    return b;
  };
  const meter = (fraction, tone) => {
    const track = el("span", "pg-track " + tone), fill = el("i");
    track.setAttribute("aria-hidden", "true");
    fill.style.width = 100 * Math.max(0, Math.min(1, fraction)) + "%";
    track.append(fill);
    return track;
  };

  // The axis stays proportional to wall time, including gaps between jobs.
  // A stopped or unreachable lane is still a report, never a running builder.
  function lanePlot(s, ui, now) {
    const { plot, filter, report } = ui;
    const lanes = ui.ordered.filter(l => filter === "all" || (filter === "moving" ? moving(l, now) :
      filter === "older" ? oldLane(l, now) : !oldLane(l, now) && !moving(l, now)));
    const hasOlder = ui.ordered.some(l => oldLane(l, now));
    const onlyOlder = hasOlder && ui.ordered.every(l => oldLane(l, now));
    for (const b of ui.filters.children) {
      b.hidden = (b.dataset.filter === "older" && !hasOlder) || onlyOlder;
    }
    ui.filters.hidden = onlyOlder || !s.allLanes.length;
    ui.laneTitle.textContent = onlyOlder ? "Last lane updates" : "Lane activity";
    const rows = lanes.slice(0, onlyOlder ? 3 : 5);
    const elapsed = l => l.at > 0 && l.at <= now ? now - l.at : null;
    const max = Math.max(0, ...rows.map(l => l.online && elapsed(l) || 0));
    const minutes = Math.ceil(max / 60000);
    const range = ([5, 15, 30, 60, 90, 120, 180, 360, 720, 1440].find(n => n >= minutes) ||
      Math.ceil(minutes / 1440) * 1440) * 60000;
    const axis = el("div", "pg-lane pg-axis"), marks = el("span", "pg-marks");
    const ago = ms => ms >= 86400000 ? ms / 86400000 + "d" : ms >= 3600000 ? ms / 3600000 + "h" : ms / 60000 + "m";
    marks.append(label(max ? "−" + ago(range) : ""), label(max ? "−" + ago(range / 2) : ""), label("Now"));
    axis.append(label("Task"), label("Stage"), marks, label("Age"));
    const items = rows.map(l => {
      const age = elapsed(l);
      const tone = !l.online || oldLane(l, now) ? "muted" : STAGE.get(l.stage) || "live";
      const row = link(report("lanes", l.task, l.project), "pg-lane pg-row pg-" + tone);
      const name = el("span", "pg-name"), details = [l.project, l.title, l.stepText, l.machine, l.model].filter(Boolean);
      row.title = [l.task, ...details].join(" · ");
      const title = label(l.title || l.stepText || l.project || l.machine);
      name.append(id(l.task), title);
      if (l.project) name.append(el("small", "", kit.projectLabel(l.project)));
      const stage = el("span", "pg-stage", l.online ? l.stage : "offline");
      const track = el("span", "pg-timebar");
      if (age != null && l.online) {
        const bar = el("i");
        bar.style.width = (age * 100 / range).toFixed(3) + "%";
        track.append(bar);
      }
      row.append(name, stage, track, el("span", "pg-time", age == null || !l.online ? "—" : age >= 86400e3 ? Math.floor(age / 86400e3) + " d" : kit.span(l.at)));
      return row;
    });
    plot.replaceChildren(...(rows.length ? [axis, ...items] : [empty(s.machineCount ?
      (filter === "all" ? "No lanes reported." : "No lanes match this filter.") : "Enroll a machine to see its lanes.")]));
    ui.laneFoot.textContent = rows.length + " of " + count(lanes.length, "lane") +
      (onlyOlder ? " · No lane edits in 24h" : " · Last update");
    ui.filters.querySelectorAll("button").forEach(b => b.setAttribute("aria-pressed", String(b.dataset.filter === filter)));
  }

  function findings(s, ui) {
    const { attention, machines, tasks } = s;
    const items = attention.slice();
    if (tasks?.blocked && !items.some(x => x.view === "lanes")) {
      items.push({ priority: 2, icon: "alert", title: count(tasks.blocked, "blocked task"), detail: "Check the task list for blockers", view: "tasks" });
    }
    items.sort((a, b) => a.priority - b.priority);
    ui.issueCount.textContent = num(items.length);
    ui.issueCount.hidden = !items.length;
    const visible = items.slice(0, ui.expanded ? 50 : 3);
    const rows = visible.map(item => {
      const href = item.lane ? ui.report("lanes", item.lane, item.project) : ui.href(item.view) + (item.view === "lanes" ? "?status=blocked" : "");
      const row = link(href, "pg-issue pg-row " + (item.priority <= 2 ? "pg-error" : "pg-cost"));
      const text = el("span");
      text.append(el("strong", "", item.title), muted(item.detail));
      row.title = item.title + " · " + item.detail;
      row.append(icon(item.icon), text, icon("chev"));
      return row;
    });
    ui.issues.replaceChildren(...(rows.length ? rows : [empty(machines.length ?
      "No alerts in the latest reports." : "Waiting for a machine report.")]));
    ui.more.hidden = items.length <= 3;
    ui.more.textContent = ui.expanded ? "Show fewer" : items.length > 50 ? "Show first 50" : "Show all " + items.length;
    ui.more.setAttribute("aria-expanded", String(ui.expanded));
  }

  function focus(s, ui) {
    const f = s.focus, g = s.guard, box = ui.focus;
    box.replaceChildren();
    if (f) {
      const href = f.project ? ui.project(f.project) : ui.change("task", f.id);
      if (f.project) box.append(el("div", "pg-project-tag", kit.projectLabel(f.project)));
      const task = link(href, "pg-focus-link");
      task.append(id(f.id), el("strong", "", f.title || f.project || "Open task"));
      box.append(task);
      if (f.stepText) box.append(el("p", "pg-next", f.stepText));
      const steps = el("div", "pg-between");
      steps.append(muted(f.stage || f.type || "Task"), label(f.stepsTotal && f.stepsDone != null ?
        num(f.stepsDone) + " of " + num(f.stepsTotal) + " steps" : "No step count"));
      box.append(steps);
      if (f.stepsTotal && f.stepsDone != null) box.append(meter(f.stepsDone / f.stepsTotal, "pg-live"));
      if (f.criteria.length) {
        const details = el("details");
        details.open = ui.criteriaOpen;
        details.append(el("summary", "", "Acceptance criteria" + (f.criteriaTotal && f.criteriaDone != null ?
          " · " + num(f.criteriaDone) + "/" + num(f.criteriaTotal) : "")));
        for (const c of f.criteria) details.append(el("p", "", (c.ok ? "Met · " : "Open · ") + c.text));
        details.addEventListener("toggle", () => { if (details.isConnected) ui.criteriaOpen = details.open; });
        box.append(details);
      }
    } else box.append(empty("No task in focus."));
    if (g) {
      const guard = el("details", "pg-guard");
      guard.open = ui.guardOpen;
      guard.append(el("summary", "", "Guard · " + num(g.allowed) + " allowed · " + num(g.refused) + " refused"));
      guard.append(el("p", "", "Last hour" + (g.rules.length ? " · " + g.rules.map(r => r.rule + " × " + num(r.n)).join(", ") : "")));
      guard.addEventListener("toggle", () => { if (guard.isConnected) ui.guardOpen = guard.open; });
      box.append(guard);
    }
  }

  // The readout and arrow keys share a cursor. Bar height is scaled to the
  // largest reported hour. Zero dollars occupies zero height.
  function spend(s, ui) {
    const d = s.spendDay, box = ui.spend;
    box.replaceChildren();
    if (!d) { box.append(empty("No daily spend reported.")); return; }
    const sp = F.spend(d), row = el("div", "pg-between");
    row.append(el("strong", "pg-number", F.usd(d.usd)), muted(d.cap ? F.usd(sp.left) + " left" : "No daily cap"));
    box.append(row);
    if (d.cap) {
      box.append(meter(sp.pct / 100, "pg-cost"));
      box.append(muted(Math.round(sp.pct) + "% of " + F.usd(d.cap) + (d.pooled > 1 ? " pooled cap" : " daily cap")));
    }
    const n = d.hourly.length;
    if (n) {
      const bars = el("div", "pg-bars"), high = Math.max(0.01, ...d.hourly);
      const legend = el("div", "pg-between pg-muted");
      const hour = i => F.hourOf(d, i) + ":00";
      const reading = label("");
      const select = i => {
        ui.hour = i;
        Array.from(bars.children).forEach((b, j) => b.classList.toggle("selected", i === j));
        reading.textContent = hour(i) + " · " + F.usd(d.hourly[i]);
        bars.setAttribute("aria-valuenow", String(i));
        bars.setAttribute("aria-valuetext", reading.textContent);
      };
      bars.tabIndex = 0;
      bars.setAttribute("role", "slider");
      bars.setAttribute("aria-label", "Hourly cost in local time, including assumed costs");
      bars.setAttribute("aria-valuemin", "0");
      bars.setAttribute("aria-valuemax", String(n - 1));
      d.hourly.forEach((v, i) => {
        const bar = el("span"), fill = el("i");
        fill.style.height = v / high * 100 + "%";
        bar.append(fill);
        bar.addEventListener("pointerenter", () => select(i));
        bar.addEventListener("click", () => select(i));
        bars.append(bar);
      });
      bars.addEventListener("keydown", e => {
        const index = {ArrowLeft: ui.hour - 1, ArrowRight: ui.hour + 1, ArrowUp: ui.hour + 1,
          ArrowDown: ui.hour - 1, Home: 0, End: n - 1}[e.key];
        if (typeof index !== "number") return;
        e.preventDefault();
        select(Math.max(0, Math.min(n - 1, index)));
      });
      select(ui.hour0 === d.hour0 ? Math.min(ui.hour ?? n - 1, n - 1) : n - 1);
      ui.hour0 = d.hour0;
      legend.append(label("Last " + count(n, "hour")), reading);
      box.append(bars, legend);
    }
    if (d.excludedDays) box.append(muted(count(d.excludedDays, "report") + " from a different day excluded"));
  }

  function week(s, ui) {
    const a = s.allowance, box = ui.week;
    box.replaceChildren();
    if (!a) { box.append(empty("No weekly reading reported.")); return; }
    const row = el("div", "pg-between");
    row.append(el("strong", "pg-number", num(a.used) + "%"), muted(a.projected == null ?
      "Used" : num(a.projected) + "% projected"));
    box.append(row, meter(a.used / 100, "pg-train"));
    const w = F.week(a);
    box.append(muted(w.resetsIn == null ? "Reset time unavailable" : w.resetsIn > 0 ?
      "Resets in " + F.dur(w.resetsIn) : "Awaiting a new reading"));
    // A lone sample is a reading, not evidence of a climb from zero.
    const series = a.series;
    if (series.length > 1) {
      const svg = document.createElementNS(NS, "svg");
      svg.setAttribute("class", "pg-history");
      svg.setAttribute("viewBox", "0 0 200 48");
      svg.setAttribute("preserveAspectRatio", "none");
      svg.setAttribute("role", "img");
      svg.setAttribute("aria-label", "Weekly readings from " + num(series[0]) + "% to " + num(series.at(-1)) + "%");
      const peak = Math.max(...series), high = Math.max(1, peak);
      const path = series.map((v, i) => (i ? "L" : "M") + (i * 200 / (series.length - 1)) + " " + (46 - 43 * v / high)).join(" ");
      for (const d of [path + " L200 48 L0 48 Z", path]) {
        const shape = document.createElementNS(NS, "path");
        shape.setAttribute("d", d);
        svg.append(shape);
      }
      const caption = el("div", "pg-between pg-muted");
      caption.append(label(count(series.length, "reading")), label("Peak " + num(peak) + "%"));
      box.append(svg, caption);
    }
  }

  function landings(s, ui) {
    const l = s.landed, box = ui.landed;
    box.replaceChildren();
    if (!l) { box.append(empty("No landing report yet.")); return; }
    const row = el("div", "pg-between");
    row.append(el("strong", "pg-number", count(l.lanes, "lane")), muted("Last " + l.windowH + " h"));
    box.append(row, muted(count(l.trains, "train") + (l.minPerLane == null ? "" : " · " + num(l.minPerLane) + " min per lane")));
    const rail = el("div", "pg-rail");
    rail.setAttribute("role", "img");
    rail.setAttribute("aria-label", F.landedLine(l));
    P.landingDots(l, l.windowH).forEach(d => {
      const dot = el("i");
      dot.style.left = d.x * 100 + "%";
      dot.title = F.hhmm(d.at) + " UTC · " + d.tasks.join(", ");
      rail.append(dot);
    });
    box.append(rail);
    const last = l.landings.slice(-2).reverse();
    last.forEach(x => {
      const line = el("div", "pg-between");
      line.append(link(ui.change("task", x.tasks[0]), "pg-id", x.tasks[0] + (x.tasks.length > 1 ? " +" + (x.tasks.length - 1) : "")),
        muted(F.hhmm(x.at) + " UTC"));
      box.append(line);
    });
    if (!last.length) box.append(muted("No landing times reported"));
  }

  function queueAndFleet(s, ui) {
    const q = s.queue || [], box = ui.queue;
    box.replaceChildren();
    for (const task of q.slice(0, 5)) {
      const row = link(ui.report("queue", task.id, task.project), "pg-job pg-row");
      row.append(id(task.id), label(task.title || task.project), muted(task.project ? kit.projectLabel(task.project) : task.type),
        el("span", "pg-stage", task.stage || task.status));
      row.title = [task.title, task.project, task.step].filter(Boolean).join(" · ");
      box.append(row);
    }
    if (!q.length) box.append(empty("The machine reported a total without a preview. Open Queue for pending decisions."));
    else if (q.length > 5 || s.tasks?.queued > q.length) {
      const foot = el("div", "pg-between pg-foot");
      foot.append(muted("Preview · " + count(Math.min(q.length, 5), "task")), link(ui.href("queue"), "pg-link", "Open queue →"));
      box.append(foot);
    }
    const fleet = ui.fleet;
    fleet.replaceChildren();
    const seen = s.machines.slice(0, 6);
    const totals = new Map();
    for (const l of s.allLanes) totals.set(l.machineIndex, 1 + (totals.get(l.machineIndex) || 0));
    seen.forEach((m, index) => {
      const row = el("div", "pg-machine");
      const status = el("span", "pg-stage " + (m.online ? "pg-live" : "pg-muted"), m.online ? "Online" : "Offline");
      const labels = ["CPU", "RAM", "Disk"];
      const load = m.load.map((n, i) => n == null ? "" : labels[i] + " " + num(n) + "%").filter(Boolean);
      const single = seen.length === 1 && m.online;
      row.append(el("strong", "", m.name || "Unnamed machine"), status,
        muted(!single && m.online && load.length ? load.join(" · ") : m.online ? count(totals.get(index) || 0, "lane") + " · " +
          count(m.sessions, "session") : kit.ago(m.seen)));
      fleet.append(row);
      if (single) m.load.forEach((n, i) => {
        if (n == null) return;
        const line = el("div", "pg-between");
        line.append(muted(i === 0 ? "CPU load" : labels[i]), label(num(n) + "%"));
        fleet.append(line, meter(n / 100, n >= (i === 0 ? 100 : 90) ? "pg-error" : "pg-live"));
      });
    });
    if (!seen.length) fleet.append(empty("No machines enrolled."));
    if (seen.length < s.machines.length) fleet.append(link(ui.href("machines"), "pg-link", "All " + num(s.machines.length) + " machines"));
  }

  // Sessions describe work in the main checkout too. A task never needs a
  // separate lane or a recorded commit to appear in this list.
  function projectRows(s, ui) {
    const current = s.projects.filter(p => p.live || p.running || p.current);
    const show = current.length ? current : s.projects;
    ui.workTitle.textContent = current.length ? "Current work" : "Reported projects";
    const rows = show.slice(0, 4).map(p => {
      const row = link(ui.project(p.key), "pg-project-row pg-row");
      const live = p.sessions.find(x => x.online), session = live?.item, job = p.jobs.find(x => x.online)?.item;
      const detail = p.current ? [p.current.id, p.current.title].filter(Boolean).join(" · ") :
        job ? job.name || job.kind : session ? [session.task, session.model && kit.model(session.model)].filter(Boolean).join(" · ") :
        !p.online ? "Offline" : p.queue.length ? count(p.queue.length, "queued task") + " in preview" :
        p.lanes.length ? count(p.lanes.length, "lane") + " reported" : count(p.bigs.length, "large task");
      const title = el("span");
      title.append(el("strong", "", p.label), muted(detail || "Session in progress"));
      const activity = p.live ? count(p.live, "session") : p.running ? count(p.running, "job") :
        p.current ? "In focus" : p.latest ? kit.ago(p.latest) : "View";
      row.title = p.key + " · " + detail;
      row.append(title, el("span", p.live || p.running ? "pg-stage pg-live" : "pg-muted", activity), icon("chev"));
      if (show.length === 1 && session) {
        const info = el("span", "pg-session-info");
        const facts = [live.machine, session.model && kit.model(session.model),
          kit.fin(session.context_pct) && num(session.context_pct) + "% context",
          live.at && "Seen " + kit.ago(live.at)].filter(Boolean);
        info.append(muted(facts.join(" · ")));
        if (kit.fin(session.context_pct)) info.append(meter(session.context_pct / 100,
          session.context_pct >= 80 ? "pg-cost" : "pg-task"));
        row.append(info);
      }
      return row;
    });
    if (!rows.length) rows.push(empty(s.machineCount ?
      "Waiting for a project name in a session, task or lane report." : "Connect a machine to see its work here."));
    ui.work.replaceChildren(...rows);
    const foot = el("div", "pg-between pg-foot");
    foot.append(muted(count(s.projects.length, "project") + " reported"), link(ui.href("projects"), "pg-link", "All projects →"));
    ui.work.append(foot);
  }

  let active;
  function mount(root, ctx) {
    const ui = active = { href: ctx.href, project: key => kit.projectHref(ctx.org.id, key),
      report: (view, key, project) => kit.reportHref(ctx.org.id, view, key, project),
      change: (kind, key) => kit.changeHref(ctx.org.id, kind, key), filter: "all" };
    const wrap = ui.wrap = el("div", "pg-glass");
    const top = el("div", "pg-top");
    ui.reportTime = el("span", "pg-muted");
    top.append(el("h2", "", "Overview"), ui.reportTime);
    const summary = el("div", "pg-summary pg-pane");
    ui.figures = [
      ["pulse", "Sessions", "live", "sessions"], ["project", "Projects", "task", "projects"],
      ["queue", "Queued", "train", "queue"], ["alert", "Blocked lanes", "error", "lanes"],
      ["check", "Done today", "live", "tasks"],
    ].map(([symbol, title, tone, view]) => {
      const cell = link(ctx.href(view) + (symbol === "alert" ? "?status=blocked" : ""), "pg-figure pg-" + tone);
      const name = el("span"), value = el("strong", "pg-number");
      const full = label(title), short = label(title.split(" ")[0]);
      full.className = "pg-full";
      short.className = "pg-short";
      name.append(icon(symbol), full, short);
      cell.append(name, value);
      summary.append(cell);
      return { cell, title, value };
    });
    const grid = el("div", "pg-grid");
    const panel = (name, title, view, symbol) => {
      const section = el("section", "pg-pane pg-" + name);
      const head = el("div", "pg-head"), h = el("h3"), box = el("div", "pg-content");
      h.append(icon(symbol), label(title));
      head.append(h);
      if (view) {
        const go = link(ctx.href(view), "pg-go");
        go.setAttribute("aria-label", "Open " + view);
        go.title = "Open " + view;
        go.append(icon("chev"));
        head.append(go);
      }
      section.append(head, box);
      grid.append(section);
      ui[name] = box;
      return head;
    };
    ui.workTitle = panel("work", "Current work", "projects", "project").querySelector("h3 span");
    const lanes = panel("lanes", "Lane activity", "lanes", "lanes");
    ui.laneTitle = lanes.querySelector("h3 span");
    ui.filters = el("div", "pg-filters");
    ui.filters.setAttribute("role", "group");
    ui.filters.setAttribute("aria-label", "Filter lanes");
    for (const [key, title] of [["all", "All"], ["moving", "Moving"], ["held", "Held"], ["older", "Older"]]) {
      const b = button(title, () => { ui.filter = key; lanePlot(ui.state, ui, Date.now()); });
      b.dataset.filter = key;
      ui.filters.append(b);
    }
    lanes.insertBefore(ui.filters, lanes.lastChild);
    ui.plot = el("div", "pg-plot");
    ui.laneFoot = muted("");
    const foot = el("div", "pg-between pg-foot");
    foot.append(ui.laneFoot, link(ctx.href("lanes"), "pg-link", "All lanes →"));
    ui.lanes.append(ui.plot, foot);
    const issues = panel("attention", "Needs attention", null, "alert");
    ui.issueCount = el("span", "pg-badge");
    issues.append(ui.issueCount);
    ui.issues = el("div");
    ui.more = button("Show all", () => { ui.expanded = !ui.expanded; findings(ui.state, ui); });
    ui.more.className = "pg-link";
    ui.attention.append(ui.issues, ui.more);
    panel("focus", "In focus", "tasks", "focus");
    panel("landed", "Landings", "trains", "repo");
    panel("spend", "Spend today", "costs", "cost");
    panel("week", "Weekly allowance", "costs", "pulse");
    panel("queue", "Up next", "queue", "queue");
    panel("fleet", "Machines", "machines", "machine");
    for (const names of [["work", "focus"], ["lanes", "attention"], ["landed", "spend", "week"], ["queue", "fleet"]]) {
      const band = el("div", "pg-band");
      for (const name of names) band.append(ui[name].parentElement);
      grid.append(band);
    }
    wrap.append(top, summary, grid);
    root.replaceChildren(wrap);
  }

  function update(s) {
    const ui = active, now = Date.now();
    const old = document.activeElement;
    const selected = ui.wrap.contains(old) ? old : null;
    const key = selected?.closest("a")?.getAttribute("href");
    const panel = selected?.closest(".pg-content");
    ui.state = s;
    const latest = s.machines.reduce((t, m) => Math.max(t, Date.parse(m.seen) || 0), 0);
    ui.reportTime.textContent = num(s.onlineCount) + "/" + num(s.machineCount) + " online" +
      (latest ? " · Last report " + F.hhmm(new Date(latest).toISOString()) + " UTC" : " · No reports yet");
    const t = s.taskTotals;
    ui.ordered = s.allLanes.slice().sort((a,b) => b.online - a.online || (b.at || 0) - (a.at || 0));
    const live = s.machines.reduce((n, m) => n + (m.online ? m.sessions : 0), 0);
    const values = [live, s.projects.length, t.queued, t.blocked, t.doneToday];
    const older = s.allLanes.filter(l => oldLane(l, now)).length;
    if (older === s.allLanes.length || (!older && ui.filter === "older")) ui.filter = "all";
    ui.figures[1].cell.title = "Projects seen in machine reports";
    ui.figures.forEach(({ cell, title, value }, i) => {
      const n = values[i];
      if (value.textContent && n != null && window.fx && value.textContent !== "—") window.fx.counter(value, n);
      else value.textContent = num(n);
      cell.setAttribute("aria-label", title + " · " + num(n));
    });
    projectRows(s, ui);
    lanePlot(s, ui, now);
    findings(s, ui);
    // Missing feeds do not need a wall of separate empty panels.
    const shown = {work:true, attention:s.machineCount, lanes:s.laneTotal, focus:s.focus || s.guard,
      landed:s.landed?.lanes, spend:s.spendDay, week:s.allowance, queue:s.queue?.length || t.queued, fleet:s.machineCount};
    for (const [key, present] of Object.entries(shown)) ui[key].parentElement.hidden = !present;
    focus(s, ui);
    spend(s, ui);
    week(s, ui);
    landings(s, ui);
    queueAndFleet(s, ui);
    // A report can arrive while keyboard users are exploring the lanes.
    if (selected && !selected.isConnected && panel) {
      const next = key ? [...panel.querySelectorAll("a")].find(a => a.getAttribute("href") === key) :
        old.matches(".pg-bars") ? ui.spend.querySelector(".pg-bars") :
          panel.querySelector(old.parentElement?.classList.contains("pg-guard") ? ".pg-guard summary" : "summary");
      (next || panel.parentElement.querySelector("a,button"))?.focus({ preventScroll: true });
    }
  }

  P.register({
    id: "glass", name: "Glass", blurb: "Live lane timeline, decisions, capacity and spending",
    mount, update, theme() {},
    tick() {
      if (!active?.state) return;
      const { plot } = active;
      if (!plot.contains(document.activeElement)) lanePlot(active.state, active, Date.now());
    },
    unmount() { active = null; },
  });
})();
