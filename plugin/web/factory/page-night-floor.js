/* page-night-floor.js: the night-floor look's Overview page (T-13761). A floor plan at night: a room per stage, every lane a
   numbered square that walks from its old room to its new one, and a ledger of the hub's real numbers beside the plan.
   Fed by SampoPages.adapt(): a field the hub does not send is an empty state that names it (state.missing), never a guess.
   Colours and fonts come from the look's --fx-* tokens (looks.css), so theme() flips a class and the page re-colours.
   Nodes only: no markup strings, no style attributes; sizes and positions go through element.style (CSSOM). */
(function () {
  "use strict";

  // a short title for a roster or queue row: the first clause of the task's title, at most 44 characters (the full title is
  // the row's hover); task prose is for the detail, not the floor
  function shortTitle(t) {
    const s = String(t || "").trim();
    const cut = s.split(/:\s|\s[—–-]\s|\.\s|\s\(/)[0];
    return cut.length > 44 ? cut.slice(0, 43).trimEnd() + "…" : cut;
  }
  const SQ = 7;           // a lane square, px
  const STEP = 9;         // square pitch inside a room, px
  const PAD = 10;         // room inner padding, px
  const TOP = 58;         // room label band (count and name) above the squares, px
  const CHIP = 22;        // strip kept at a room's foot for "+N more", px
  const MAX_SQ = 480;     // squares drawn per room; the rest are counted, not drawn
  const SQ_SHARE = 0.45;  // the squares take at most this share of a room's height; the roster takes the rest
  const ROW_H = 64;       // one roster row in a room: the lane's id over its title (three lines at most), px
  const MORE_H = 20;      // foot kept free for the "+N more" line, px
  const QUEUE_ROWS = 3;   // queue rows in the ledger (each two lines: id and meta, then title); the caption counts the rest
  const LANDED_ROWS = 3;  // newest landings listed in the ledger's trains card
  const LIST = 6;         // ledger lists show a screenful, then say how many they leave out
  const GAP = 8;
  const PHONE = 620;      // plan width under which the rooms stack
  const PREF = ['blocked', 'building', 'verify', 'review', 'in train', 'landing', 'parked'];
  const NAMES = { __proto__: null,
    blocked: 'Blocked yard', building: 'Building', verify: 'Verifying', review: 'Review',
    'in train': 'In train', landing: 'Landing', parked: 'Parked', trunk: 'Trunk dock',
  };
  // a room's place on the floor: the blocked yard first, then the stages on the way to the trunk, the trunk dock last
  const RANK = { __proto__: null, blocked: 0, parked: 1, deferred: 1, captured: 2, planning: 3, ready: 4, building: 5, executing: 5, verify: 6,
    verifying: 6, review: 7, auditing: 7, documenting: 7, closing: 8, 'in train': 9, landing: 10, trunk: 11 };
  const MODELS = ['opus', 'sonnet', 'haiku', 'local'];
  const TITLES = { trains: 'Landed, 24 h', cost: 'Cost and allowance', queue: 'Queue', machines: 'Machines', events: 'Latest events' };

  let st = null;

  const slug = (s) => String(s).replace(/[^a-z0-9]+/gi, '-').toLowerCase().replace(/^-+|-+$/g, '') || 'x';
  const nameOf = (s) => NAMES[s] || s.charAt(0).toUpperCase() + s.slice(1);
  const pad2 = (n) => String(n).padStart(2, '0');
  const fInt = (n) => Math.round(Number(n) || 0).toLocaleString('en-US');
  const fMoney = (n) => '$' + (Number(n) || 0).toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
  const fClock = (iso) => {
    const d = iso ? new Date(iso) : null;
    return d && !isNaN(d) ? pad2(d.getUTCHours()) + ':' + pad2(d.getUTCMinutes()) + 'Z' : '';
  };
  const nowClock = () => {
    const d = new Date();
    return pad2(d.getHours()) + ':' + pad2(d.getMinutes()) + ':' + pad2(d.getSeconds());
  };
  // the adapter's own sentence for a missing feed, e.g. "queue: the hub sends counts ..."
  const miss = (state, key) => (state.missing || []).find((m) => m.indexOf(key + ':') === 0) || '';

  function el(tag, cls, ...kids) {
    const n = document.createElement(tag);
    if (cls) n.className = cls;
    for (const k of kids) if (k !== null && k !== undefined && k !== false) n.append(k);
    return n;
  }

  // replaceChildren with the empty kids dropped (a null argument would print as the text "null")
  const fill = (node, ...kids) => node.replaceChildren(...kids.filter((k) => k !== null && k !== undefined && k !== false));

  // Show a number in node, tweening from the value it showed last time. Reduced motion: a short cross-fade.
  function count(node, to, ctx, fmt) {
    const f = fmt || fInt;
    const was = typeof node._v === 'number' ? node._v : to;
    node._v = to;
    node._tok = (node._tok || 0) + 1;
    const tok = node._tok;
    if (!ctx || ctx.reduced || was === to) {
      node.textContent = f(to);
      if (ctx && ctx.reduced && was !== to && node.animate) node.animate([{ opacity: 0.35 }, { opacity: 1 }], { duration: 260 });
      return;
    }
    let t0 = 0;
    const step = (now) => {
      if (node._tok !== tok || !node.isConnected) return;
      if (!t0) t0 = now;
      const k = Math.min(1, (now - t0) / 900), e = 1 - Math.pow(1 - k, 3);
      node.textContent = f(was + (to - was) * e);
      if (k < 1) requestAnimationFrame(step);
    };
    requestAnimationFrame(step);
  }

  // Add a class for one second (a landing's flash or a hop), then take it off. Reduced motion skips the flash.
  function flash(s, node, cls) {
    node.classList.remove(cls);
    void node.offsetWidth;
    node.classList.add(cls);
    const t = setTimeout(() => { s.timers.delete(t); node.classList.remove(cls); }, 1000);
    s.timers.add(t);
  }

  // Stage order for the plan: the known stages in flow order, then any others the hub sends.
  function order(stages) {
    return stages.slice().sort((a, b) => (a in RANK ? RANK[a] : 5.5) - (b in RANK ? RANK[b] : 5.5));
  }

  // Room rectangles in plan pixels. Wide: the blocked yard on the left, the other rooms in a grid to its right.
  // Narrow (phone): the yard across the top, the other rooms in two columns below.
  function geometry(stages, W, H) {
    const list = order(stages);
    const out = {};
    const hasB = list.includes('blocked');
    const others = list.filter((x) => x !== 'blocked');
    if (W < PHONE) {
      let y = 0;
      if (hasB) { const h = Math.round(H * 0.3); out.blocked = { x: 0, y: 0, w: W, h }; y = h + GAP; }
      const cols = 2, rowsN = Math.ceil(others.length / cols);
      const rowH = rowsN ? Math.floor((H - y - GAP * (rowsN - 1)) / rowsN) : 0;
      const w = (W - GAP) / cols;
      others.forEach((s, i) => {
        out[s] = { x: (i % cols) * (w + GAP), y: y + Math.floor(i / cols) * (rowH + GAP), w, h: rowH };
      });
      return out;
    }
    const m = 14;
    const iw = W - 2 * m, ih = H - 2 * m;
    let gx = m;
    if (hasB) {
      const bw = Math.round(iw * 0.27);
      out.blocked = { x: m, y: m, w: bw, h: ih };
      gx = m + bw + GAP * 2;
    }
    const n = others.length;
    if (n) {
      const gw = W - m - gx;
      const cols = n <= 3 ? n : n <= 6 ? 3 : 4, rowsN = Math.ceil(n / cols);
      const cw = (gw - GAP * (cols - 1)) / cols, ch = (ih - GAP * (rowsN - 1)) / rowsN;
      others.forEach((s, i) => {
        out[s] = { x: gx + (i % cols) * (cw + GAP), y: m + Math.floor(i / cols) * (ch + GAP), w: cw, h: ch };
      });
    }
    return out;
  }

  function roomOf(stage) {
    const count = el('b', 'nf-n', '0');
    const more = el('div', 'nf-more');
    const roster = el('div', 'nf-roster');
    const box = el('div', 'nf-room nf-r-' + slug(stage) + (stage === 'trunk' ? ' nf-dock' : ''),
      el('i', 'nf-lamp'),
      el('div', 'nf-lab', count, el('span', 'nf-rn', nameOf(stage))),
      roster, more);
    return { box, count, more, roster };
  }

  // one roster row: the lane's id over its title (the landed marks carry no title)
  function rosterRow(lane) {
    const id = String(lane.task).replace(/^landed:/, '');
    const row = el('div', 'nf-rr', el('b', '', id), el('span', '', shortTitle(lane.title)));
    row.title = id + (lane.title ? ' · ' + lane.title : '');
    return row;
  }

  function build(root, ctx) {
    root.classList.add('pg-night-floor');
    const s = {
      root, ctx, rooms: new Map(), sq: new Map(), timers: new Set(), raf: 0, ro: null, alive: true, last: null,
      big: { trains: el('div', 'nf-big', '0'), cost: el('div', 'nf-big', '$0.00') },
    };
    const hBlk = el('span', 'nf-hn', '0'), hAll = el('span', 'nf-hn', '0');
    s.hBlk = hBlk; s.hAll = hAll;
    s.sub = el('p', 'nf-sub', '');
    s.clock = el('span', '', '');
    const top = el('div', 'nf-top',
      el('div', '', el('h1', '', hBlk, el('span', 'nf-o', ' of '), hAll, el('span', 'nf-o', ' lanes are blocked')), s.sub),
      el('div', 'nf-clock', s.clock));

    s.sqs = el('div', 'nf-sqs');
    s.plan = el('div', 'nf-plan');
    s.plan.setAttribute('aria-label', 'Factory floor plan');
    s.plan.append(s.sqs);

    s.c = { __proto__: null };
    for (const k of Object.keys(TITLES)) {
      const tag = el('span', '');
      const body = el('div', '');
      const sec = el('section', 'nf-card', el('h2', '', el('span', '', TITLES[k]), tag), body);
      s.c[k] = { sec, tag, body };
    }
    s.ledger = el('aside', 'nf-ledger', s.c.trains.sec, s.c.cost.sec, s.c.queue.sec, s.c.machines.sec, s.c.events.sec);
    const main = el('div', 'nf-main', s.plan, s.ledger);
    const note = el('p', 'nf-note', 'Lanes walk between rooms as they change stage.');
    note.title = 'Lanes walk between rooms as they change stage. Lamps grow with the lanes waiting in each room.';
    root.replaceChildren(top, main, note);

    s.ro = new ResizeObserver(() => {
      if (s.raf || !s.alive) return;
      s.raf = requestAnimationFrame(() => { s.raf = 0; if (s.alive && s.last) layout(s, s.last, null); });
    });
    s.ro.observe(s.plan);
    root.classList.toggle('nf-light', ctx.theme === 'light');
    root.classList.toggle('nf-still', !!ctx.reduced);
    if (!ctx.reduced && s.plan.animate) s.plan.animate([{ opacity: 0 }, { opacity: 1 }], { duration: 480 });
    return s;
  }

  function header(s, state) {
    count(s.hBlk, state.count('blocked'), s.ctx);
    count(s.hAll, state.laneTotal, s.ctx);
    const L = state.landed;
    const parts = [L ? fInt(L.lanes) + ' landed in 24 h' : state.trains.length + ' trains reported', fInt(state.trains.length) + ' trains running'];
    parts.push(state.tasks ? fInt(state.tasks.doneToday) + ' closed today' : 'closed today not sent');
    parts.push(state.machineCount ? state.onlineCount + ' of ' + state.machineCount + ' machines online' : 'no machines reported');
    s.sub.textContent = parts.join(' · ');
    s.clock.textContent = 'updated ' + nowClock();
  }

  // The plan: room rectangles, room counts and lamps, and the lane squares (walking when their stage changes).
  function layout(s, state, prev) {
    const W = s.plan.clientWidth, H = s.plan.clientHeight;
    if (!W || !H) return;
    // the rooms: every stage that holds a lane, and the trunk dock for what landed in 24 h (the ledger's landings)
    const named = [...new Set(Array.isArray(state.allStages) ? state.allStages : state.stages)];
    const L = state.landed;
    const landedLanes = L ? L.landings.flatMap((x) => x.tasks.map((t) => ({ task: 'landed:' + t, stage: 'trunk', model: '' }))) : [];
    const countOf = (x) => (x === 'trunk' ? (L ? L.lanes : 0) : state.count(x));
    const lanesOf = (x) => (x === 'trunk' ? landedLanes : (state.ofAll || state.of)(x));
    const stages = order(named.filter((x) => state.count(x) > 0).concat(L ? ['trunk'] : []));
    const geo = geometry(stages, W, H);
    for (const [stage, r] of s.rooms) if (!geo[stage]) { r.box.remove(); s.rooms.delete(stage); }
    for (const stage of stages) {
      let r = s.rooms.get(stage);
      if (!r) { r = roomOf(stage); s.rooms.set(stage, r); s.plan.insertBefore(r.box, s.sqs); }
      const g = geo[stage], b = r.box.style;
      b.left = g.x + 'px'; b.top = g.y + 'px'; b.width = g.w + 'px'; b.height = g.h + 'px';
    }

    const want = new Map();
    for (const stage of stages) {
      const r = s.rooms.get(stage), g = geo[stage], n = countOf(stage);
      count(r.count, n, s.ctx);
      r.box.style.setProperty('--a', Math.min(0.34, (n / 120) * 0.34).toFixed(3));
      // the squares take a share of the room; the roster lists the lanes under them in the height that is left,
      // so a tall room (the blocked yard) or a short one (9 captured) is full of real rows, not dead space
      const cols = Math.max(1, Math.floor((g.w - 2 * PAD + STEP - SQ) / STEP));
      const sqRows = Math.max(1, Math.floor((g.h * SQ_SHARE - TOP + STEP - SQ) / STEP));
      const all = lanesOf(stage);
      const lanes = all.slice(0, Math.min(MAX_SQ, cols * sqRows));
      lanes.forEach((lane, i) => {
        const id = (lane.project ? lane.project + '/' : '') + lane.task;
        if (want.has(id)) return;
        want.set(id, {
          lane, stage,
          x: g.x + PAD + (i % cols) * STEP,
          y: g.y + TOP + Math.floor(i / cols) * STEP,
        });
      });
      const rosterTop = TOP + Math.ceil(lanes.length / cols) * STEP + 8;
      const rowsR = Math.max(0, Math.floor((g.h - rosterTop - PAD - MORE_H) / ROW_H));
      const listed = all.slice(0, rowsR);
      r.roster.replaceChildren(...listed.map(rosterRow));
      r.roster.style.top = rosterTop + 'px';
      r.roster.style.height = rowsR * ROW_H + 'px';
      // "+N more" counts the lanes the room does not list as rows (or, with no roster room, the squares it does not draw)
      const more = n - (listed.length ? listed.length : lanes.length);
      r.more.textContent = more > 0 ? '+' + fInt(more) + ' more' : '';
      r.more.classList.toggle('nf-on', more > 0);
    }

    // Walk: a square keeps its node; a new position glides (CSS transition), a new stage recolours it and hops.
    // Reduced motion: no glide, a cross-fade. prev gives each lane's last stage; without it, the squares' own record.
    const prevStage = prev && Array.isArray(prev.allLanes) ? new Map(prev.allLanes.map((l) => [(l.project ? l.project + '/' : '') + l.task, l.stage])) : null;
    let landed = false;
    for (const [task, t] of want) {
      let rec = s.sq.get(task);
      if (!rec) {
        const node = el('i', 'nf-sq');
        node.title = String(task).replace(/^landed:/, '');
        s.sqs.append(node);
        node.style.transform = `translate3d(${t.x}px,${t.y}px,0)`;
        rec = { node, stage: null, x: t.x, y: t.y };
        s.sq.set(task, rec);
        if (!s.ctx.reduced && node.animate) node.animate([{ opacity: 0 }, { opacity: 1 }], { duration: 320, fill: 'backwards' });
      }
      const was = prevStage ? prevStage.get(task) : rec.stage;
      const moved = rec.stage !== null && was !== undefined && was !== t.stage;
      const model = MODELS.find((m) => String(t.lane.model || '').toLowerCase().includes(m));
      const cls = 'nf-sq nf-s-' + slug(t.stage) + (model ? ' nf-m-' + model : '');
      if (rec.node.className !== cls) rec.node.className = cls;
      if (rec.x !== t.x || rec.y !== t.y) {
        rec.x = t.x; rec.y = t.y;
        rec.node.style.transform = `translate3d(${t.x}px,${t.y}px,0)`;
      }
      if (moved && s.ctx.reduced && rec.node.animate) rec.node.animate([{ opacity: 0.3 }, { opacity: 1 }], { duration: 260 });
      if (moved && !s.ctx.reduced) flash(s, rec.node, 'nf-hop');
      if (moved && t.stage === 'landing') landed = true;
      rec.stage = t.stage;
    }
    for (const [task, rec] of s.sq) {
      if (want.has(task)) continue;
      s.sq.delete(task);
      const n = rec.node;
      if (n.animate) { const a = n.animate([{ opacity: 1 }, { opacity: 0 }], { duration: 300, fill: 'forwards' }); a.onfinish = () => n.remove(); }
      else n.remove();
    }
    if (landed && !s.ctx.reduced) { const r = s.rooms.get('trunk'); if (r) flash(s, r.box, 'nf-flash'); }
  }

  function trains(s, state) {
    const c = s.c.trains, L = state.landed, P = window.SampoPages.fmt;
    c.tag.textContent = state.trains.length ? 'running' : 'none running';
    if (!L) {
      s.big.trains.textContent = '—';
      fill(c.body, s.big.trains, el('div', 'nf-empty', miss(state, 'landed') || 'landed: not sent by the hub'));
      return;
    }
    count(s.big.trains, L.lanes, s.ctx);
    const rows = L.landings.slice(-LANDED_ROWS).reverse().map((x) => el('div', 'nf-row', el('span', 'nf-id', x.tasks[0] + (x.tasks.length > 1 ? ' +' + (x.tasks.length - 1) : '')),
      el('em', '', fClock(x.at))));
    fill(c.body, s.big.trains, el('div', 'nf-sub', P.landedLine(L)), el('div', 'nf-rows', ...rows));
  }

  function cost(s, state) {
    const c = s.c.cost, D = state.spendDay, A = state.allowance, P = window.SampoPages.fmt, sp = P.spend(D), wk = P.week(A);
    c.tag.textContent = D && D.cap ? 'cap ' + fMoney(D.cap).replace(/\.00$/, '') + (D.pooled > 1 ? ' · ' + D.pooled + ' pooled accounts' : '') : '';
    // the spend today, by hour, as bars (the feed's hourly bars, the last one the current hour); no hourly feed, no box
    const hr = D && Array.isArray(D.hourly) ? D.hourly : [], hmax = Math.max(1e-9, ...hr);
    const spark = hr.length ? el('div', 'nf-spark') : null;
    if (spark) hr.forEach(v => { const b = el('i', ''); b.style.height = Math.max(4, 100 * (v || 0) / hmax).toFixed(1) + '%'; spark.append(b); });
    const ring = el('div', 'nf-ring');
    ring.style.setProperty('--p', String(A ? Math.min(100, A.used) : 0));
    ring.append(el('b', '', A ? Math.round(A.used) + '%' : '—'), el('span', '', 'of week'));
    const left = el('div', 'nf-cv', spark, el('b', '', D ? fMoney(D.usd) : '—'), el('span', '', 'spend today'));
    const right = el('div', 'nf-cv', ring, el('b', '', A ? Math.round(A.used) + '% used' : 'not sent'), el('span', '', 'weekly allowance'));
    const words = [];
    if (D && sp.left !== null) words.push(fMoney(sp.left) + ' left today.');
    if (A && A.gone !== null) words.push(Math.round(A.gone * 100) + '% of the week gone' + (wk.fullIn > 0 ? '; full in ' + P.dur(wk.fullIn) + ' at this pace.' : '.'));
    fill(c.body, el('div', 'nf-pair', left, right), words.length ? el('div', 'nf-sub', words.join(' ')) : null,
      !D ? el('div', 'nf-empty', miss(state, 'spendday') || 'spend: not sent by the hub') : null,
      !A ? el('div', 'nf-empty', miss(state, 'allowance') || 'allowance: not sent by the hub') : null);
  }

  function queue(s, state) {
    const c = s.c.queue, t = state.tasks, q = Array.isArray(state.queue) ? state.queue : null, fo = state.focus;
    c.tag.textContent = t ? fInt(t.active) + ' active' : '';
    if (q) {
      // a row: the id and its meta on one line ("FIX S · executing"), the title below (two lines at most)
      const rows = q.slice(0, QUEUE_ROWS).map((it) => {
        const kind = [it.type, it.tier].filter(Boolean).join(' ').toUpperCase();
        return el('div', 'nf-qrow' + (fo && fo.id === it.id ? ' nf-focus' : ''),
          el('div', 'nf-qh', el('i', 'nf-qd nf-s-' + slug(it.stage || 'x')), el('span', 'nf-id', it.id),
            el('em', '', [kind, it.stage || it.status].filter(Boolean).join(' · '))),
          it.title ? el('span', 'nf-qt', shortTitle(it.title)) : null);
      });
      const shown = Math.min(q.length, QUEUE_ROWS);
      fill(c.body, el('div', 'nf-rows', ...rows), t && t.queued > shown ? el('div', 'nf-sub', 'next ' + fInt(shown) + ' of ' + fInt(t.queued) + ' queued') : null);
    } else {
      fill(c.body, el('div', 'nf-empty', miss(state, 'queue') || 'queue: not sent by the hub'));
    }
  }

  function machines(s, state) {
    const c = s.c.machines, ms = state.machines;
    c.tag.textContent = state.machineCount ? state.onlineCount + ' of ' + state.machineCount + ' online' : '';
    const shown = ms.slice(0, LIST);
    const rows = shown.map((m) => el('div', 'nf-row',
      el('span', '', el('i', m.online ? 'nf-dot on' : 'nf-dot'), m.name || 'unnamed'),
      el('em', '', fInt(m.sessions) + ' sessions · ' + (m.seen ? fClock(m.seen) : 'no report'))));
    fill(c.body, rows.length ? el('div', 'nf-rows', ...rows) : el('div', 'nf-empty', 'No machine has reported to the hub yet.'));
  }

  function events(s, state) {
    s.c.events.sec.hidden = true;  // lane events are on Work tree and Changes (T-13767): this page leaves the card out
  }

  function update(state, prev, ctx) {
    const s = st;
    if (!s || !s.alive || !state) return;
    s.ctx = ctx || s.ctx;
    s.last = state;
    s.root.classList.toggle('nf-light', s.ctx.theme === 'light');
    s.root.classList.toggle('nf-still', !!s.ctx.reduced);
    header(s, state);
    layout(s, state, prev);
    trains(s, state);
    cost(s, state);
    queue(s, state);
    machines(s, state);
    events(s, state);
  }

  window.SampoPages.register({
    id: 'night-floor',
    name: 'Night floor',
    blurb: 'a factory floor plan at night: a room per stage, each lane a square that walks between them',
    mount(root, ctx) {
      if (st) unmount();
      st = build(root, ctx);
    },
    update,
    theme(ctx) {
      const s = st;
      if (!s) return;
      s.ctx = ctx;
      s.root.classList.toggle('nf-light', ctx.theme === 'light');
      s.root.classList.toggle('nf-still', !!ctx.reduced);
    },
    unmount,
  });

  function unmount() {
    const s = st;
    if (!s) return;
    s.alive = false;
    if (s.ro) s.ro.disconnect();
    if (s.raf) cancelAnimationFrame(s.raf);
    for (const t of s.timers) clearTimeout(t);
    s.timers.clear();
    st = null;
  }
})();
