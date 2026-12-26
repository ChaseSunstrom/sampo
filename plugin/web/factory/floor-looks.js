// Sampo Factory · the Floor and its mechanisms (T-12280, T-13761): one data model and one fetch loop (views.js's machines
// read), drawn by the mechanism the page's look maps to (FLOOR_MECH; looks.js owns the one switcher and its store). A
// mechanism is a module in the LOOKS table: {id, name, blurb, mount(root, ctx), update(state, prev, ctx), theme(ctx), unmount()}.
// A switch needs no reload: the outgoing mechanism fades while the incoming one enters.
// Every mark reads a field of a machine's report (a lane's stage, step, train and start time): nothing is invented, and a
// look draws nothing the state lacks. Nothing here writes HTML strings or style attributes (the page's strict CSP).
(function () {
"use strict";
const F = window.SampoFactory;
const K = F && F.kit;
if (!K) return;  // views.js did not load: there is no table to join
const C = window.SampoCharts;
const {h, sv, empty, card, plural, human, secs, span, fin, reduced, ease, STAGE_TONE} = K;
const STAGE_ORDER = ["building", "review", "verify", "in train", "landing", "parked", "blocked"];

const CSS = `
.lk-stage{position:relative;min-height:320px;border:1px solid var(--hair);border-radius:18px;overflow:hidden;
  background:radial-gradient(90% 70% at 50% 0%,color-mix(in srgb,var(--fx-accent,var(--blue)) 9%,transparent),transparent 70%),var(--glass)}
.lk{position:relative;display:block;padding:14px}
.lk.leaving{position:absolute;inset:0;opacity:0;transition:opacity .32s ease;pointer-events:none}
.lk.entering{animation:lk-in .5s cubic-bezier(.2,.7,.2,1) both}
@keyframes lk-in{from{opacity:0;transform:translateY(6px)}to{opacity:1;transform:none}}
@media (prefers-reduced-motion:reduce){.lk.entering{animation:none}.lk.leaving{transition:none}}
.lk-key{display:flex;flex-wrap:wrap;gap:8px;margin:12px 0 0;padding:0;list-style:none}
.lk-key li{display:inline-flex;align-items:center;gap:7px;padding:4px 11px;border-radius:999px;font-size:13px;color:var(--ash);
  background:var(--hover);border:1px solid var(--hair)}
.lk-key li::before{content:"";width:9px;height:9px;border-radius:50%;background:var(--tone)}
.lk-key b{font-weight:640;color:var(--ink);font-variant-numeric:tabular-nums}
.lk-key li.lk-more::before{background:var(--muted)}
/* Orrery: a ring per stage, a bead per lane, the beads travelling round and moving ring to ring when a lane changes stage */
.lk-orrery svg{display:block;margin:0 auto;width:min(100%,560px);height:auto;max-height:70vh}
.lk-orrery{position:relative}
.lk-ring{fill:none;stroke:color-mix(in srgb,var(--tone) 38%,var(--hair));stroke-width:1.5}
.lk-core{fill:color-mix(in srgb,var(--fx-accent,var(--blue)) 22%,transparent);stroke:var(--fx-accent,var(--blue));stroke-width:1.5}
.lk-core-t{position:absolute;left:50%;top:50%;transform:translate(-50%,-50%);display:grid;justify-items:center;line-height:1.1;pointer-events:none}
.lk-core-t b{font:640 clamp(20px,6vw,30px) var(--fx-font-display,system-ui,sans-serif);color:var(--ink);font-variant-numeric:tabular-nums}
.lk-core-t span{font-size:12px;font-weight:600;color:var(--muted)}
.lk-bead{fill:var(--tone);stroke:var(--fx-solid-1,#0A0E2A);stroke-width:1.2}
.lk-bead.trained{stroke:var(--ink);stroke-width:1.6}
.lk-pulse{fill:none;stroke:var(--tone);stroke-width:2}
.lk[data-theme="light"] .lk-bead{stroke:#fff;fill-opacity:.92}
.lk[data-theme="light"] .lk-ring{stroke:color-mix(in srgb,var(--ink) 18%,transparent)}
/* Current: a tank per stage on one scale, the liquid as high as the share of the busiest stage */
.lk-tanks{display:grid;grid-template-columns:repeat(auto-fit,minmax(104px,1fr));gap:14px;align-items:start}
.lk-tank{display:grid;gap:8px;min-width:0;justify-items:center}
.lk-tank-n{font:640 30px/1 var(--fx-font-display,system-ui,sans-serif);color:var(--ink);font-variant-numeric:tabular-nums}
.lk-tank-l{font-size:13px;font-weight:600;color:var(--ash);text-align:center}
.lk-vessel{position:relative;width:100%;max-width:120px;height:200px;overflow:hidden;border-radius:14px 14px 20px 20px;
  border:1.5px solid color-mix(in srgb,var(--tone) 55%,var(--hair));background:color-mix(in srgb,var(--tone) 6%,transparent)}
.lk-liquid{position:absolute;left:0;right:0;bottom:0;height:0;background:linear-gradient(180deg,color-mix(in srgb,var(--tone) 80%,transparent),var(--tone));
  transition:height .7s cubic-bezier(.2,.7,.2,1)}
.lk-liquid::before{content:"";position:absolute;left:-50%;top:-9px;width:200%;height:18px;border-radius:50%;background:color-mix(in srgb,var(--tone) 85%,transparent);
  animation:lk-wave 5s linear infinite}
@keyframes lk-wave{from{transform:translateX(0)}to{transform:translateX(25%)}}
@media (prefers-reduced-motion:reduce){.lk-liquid{transition:none}.lk-liquid::before{animation:none}}
.lk-tank-t{display:flex;flex-wrap:wrap;justify-content:center;gap:4px;margin:0;padding:0;list-style:none;font-size:12px;color:var(--muted)}
.lk-tank-t li{font-family:var(--fx-font-mono,ui-monospace,monospace)}
.lk[data-theme="light"] .lk-vessel{background:color-mix(in srgb,var(--tone) 10%,#fff)}
.lk-trains{display:flex;flex-wrap:wrap;gap:10px;margin:14px 0 0;padding:0;list-style:none}
.lk-trains li{display:flex;align-items:center;gap:10px;padding:8px 12px;border-radius:12px;border:1px solid var(--hair);background:var(--hover);font-size:13px;color:var(--ash)}
/* Manifest plate: ink on paper by day, white line on blueprint blue by night */
.lk-plate{display:grid;gap:14px;padding:16px;border:1.5px solid var(--ink);border-radius:4px;color:var(--ink);
  background:repeating-linear-gradient(0deg,transparent 0 23px,color-mix(in srgb,var(--ink) 6%,transparent) 23px 24px)}
.lk[data-theme="dark"] .lk-plate{background-color:#0B1A3D;border-color:#9FC0FF;color:#E6EEFF}
.lk[data-theme="light"] .lk-plate{background-color:#FBF7EC}
.lk-title{display:grid;grid-template-columns:repeat(auto-fit,minmax(130px,1fr));margin:0;border:1.5px solid currentColor;border-right:0;border-bottom:0}
.lk-title div{padding:8px 12px;border-right:1.5px solid currentColor;border-bottom:1.5px solid currentColor;min-width:0}
.lk-title dt{font-size:12px;font-weight:600;text-transform:uppercase;letter-spacing:.06em;opacity:.75}
.lk-title dd{margin:2px 0 0;font:640 24px/1.1 var(--fx-font-mono,ui-monospace,monospace)}
.lk-plate-row{display:grid;grid-template-columns:34px minmax(70px,120px) 1fr 40px;gap:4px 12px;align-items:center;padding:8px 0;border-top:1px solid color-mix(in srgb,currentColor 40%,transparent)}
.lk-plate-n{font:600 13px var(--fx-font-mono,ui-monospace,monospace);opacity:.7}
.lk-plate-l{font-weight:640;font-size:15px}
.lk-track{height:22px;border:1.5px solid currentColor;min-width:0}
.lk-hatch{height:100%;width:0;transition:width .7s cubic-bezier(.2,.7,.2,1);
  background:repeating-linear-gradient(135deg,currentColor 0 2px,transparent 2px 7px)}
.lk-plate-row b{font:640 18px var(--fx-font-mono,ui-monospace,monospace);text-align:right;font-variant-numeric:tabular-nums}
.lk-tags{grid-column:2 / -1;display:flex;flex-wrap:wrap;gap:6px;margin:0;padding:0;list-style:none}
.lk-tags li{padding:1px 7px;border:1px solid currentColor;font:500 12px var(--fx-font-mono,ui-monospace,monospace)}
@media (prefers-reduced-motion:reduce){.lk-hatch{transition:none}}
/* Night floor: rooms on a dark plan, a numbered ledger beside it */
.lk-plan{display:grid;grid-template-columns:minmax(0,1fr) minmax(190px,260px);gap:18px;align-items:start}
.lk-rooms{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:14px;min-width:0}
.lk-room{min-width:0;padding:10px 12px 14px;border:1.5px solid color-mix(in srgb,var(--tone) 60%,transparent);border-radius:10px;
  background:repeating-linear-gradient(0deg,transparent 0 17px,color-mix(in srgb,var(--tone) 7%,transparent) 17px 18px),color-mix(in srgb,var(--tone) 5%,transparent)}
.lk-room h4{margin:0 0 10px;font:620 14px var(--fx-font-text,system-ui,sans-serif);color:var(--tone);text-transform:capitalize}
.lk-cells{display:flex;flex-wrap:wrap;gap:7px;min-height:34px}
.lk-sq{display:inline-grid;place-items:center;width:32px;height:32px;border-radius:7px;font:640 13px var(--fx-font-mono,ui-monospace,monospace);font-variant-numeric:tabular-nums;
  color:var(--fx-solid-1,#0A0E2A);background:var(--tone);box-shadow:0 0 12px color-mix(in srgb,var(--tone) 45%,transparent)}
.lk-sq.trained{outline:2px solid var(--ink);outline-offset:1px}
.lk-ledger{margin:0;padding:0 0 0 26px;font-size:13px;color:var(--ash);max-height:420px;overflow:auto}
.lk-ledger li{padding:3px 0;border-bottom:1px solid var(--hair)}
.lk-ledger li::marker{font:600 12px var(--fx-font-mono,ui-monospace,monospace);color:var(--muted)}
.lk-led-s{color:var(--muted)}
.lk[data-theme="light"] .lk-room{background:color-mix(in srgb,var(--tone) 8%,#fff)}
.lk[data-theme="light"] .lk-room h4{color:color-mix(in srgb,var(--tone) 70%,#000)}
@container (max-width:520px){.lk{padding:10px}.lk-vessel{height:150px}.lk-plan{grid-template-columns:minmax(0,1fr)}.lk-ledger{max-height:none}
  .lk-plate-row{grid-template-columns:28px 1fr 34px}.lk-plate-row .lk-track{grid-column:1 / -1;grid-row:2}.lk-tags{grid-column:1 / -1}}
`;

// ---- the state: the machines' lanes by stage, and the trains they name (the same read every look draws from) ----
function stateOf(ms) {
  const lanes = [], named = new Map(), trains = new Map(), groups = new Map(), text = v => (typeof v === "string" ? v : "");
  const lanesOf = m => (Array.isArray(m.lanes) ? m.lanes : []), stageOf = window.SampoHero.stageNames(ms, lanesOf);
  for (const m of ms) {  // the hub sends each train once, at the top of the report ({id, state, started}); a lane carries only its id
    for (const t of Array.isArray(m.trains) ? m.trains : []) if (t && t.id) named.set(t.id, t);
  }
  for (const m of ms) {
    lanesOf(m).forEach((l, i) => {
      if (!l || typeof l !== "object") return;
      const lane = {id: `${m.id}/${text(l.task) || i}`, task: text(l.task) || "—", stage: stageOf(text(l.stage).trim().toLowerCase()) || "unknown",
                    machine: m.name || m.id, train: l.train && text(l.train.id) || null, started: secs(l.started), project: text(l.project), title: text(l.title)};
      lanes.push(lane);
      if (!groups.has(lane.stage)) groups.set(lane.stage, []);
      groups.get(lane.stage).push(lane);
      if (lane.train && !trains.has(lane.train)) trains.set(l.train.id, {...named.get(l.train.id), ...l.train});
    });
  }
  const names = [...groups.keys()].sort((a, b) => ((STAGE_ORDER.indexOf(a) + 1) || 99) - ((STAGE_ORDER.indexOf(b) + 1) || 99) || a.localeCompare(b));
  const stages = names.map(name => ({name, tone: STAGE_TONE[name] || "other", lanes: groups.get(name)}));
  return {lanes, stages, trains: [...trains.values()], online: ms.filter(m => m.state === "online").length, machines: ms.length};
}

function tween(from, to, ms, step, done) {  // a number eased from -> to; returns a stop
  if (reduced() || from === to) { step(to); if (done) done(); return () => {}; }
  let raf = 0, t0 = null, dead = false;
  const tick = now => {
    if (dead) return;
    if (t0 === null) t0 = now;
    const t = Math.min(1, (now - t0) / ms);
    step(from + (to - from) * ease(t));
    if (t < 1) raf = requestAnimationFrame(tick); else if (done) done();
  };
  raf = requestAnimationFrame(tick);
  return () => { dead = true; cancelAnimationFrame(raf); };
}

const key = (state) => h("ul", {class: "lk-key", "aria-label": "Stages"}, state.stages.map(s =>
  h("li", {class: "t-" + s.tone}, h("b", {text: String(s.lanes.length)}), human(s.name))));

// ---- Orrery: stage rings, lanes as beads ----
const BEADS = 400;  // the most beads drawn; the count in the middle still counts every lane
const hashOf = s => { let x = 2166136261; for (let i = 0; i < s.length; i++) x = Math.imul(x ^ s.charCodeAt(i), 16777619); return (x >>> 0) / 4294967296; };
const orrery = {
  id: "orrery", name: "Orrery", blurb: "a ring for each stage, inner to outer; every lane is a bead that travels its ring and moves out or in when its stage changes",
  mount(root, ctx) {
    const svg = sv("svg", {viewBox: "0 0 640 640", role: "img", "aria-label": "Stage rings with a bead for each lane", focusable: "false"});
    const rings = sv("g", {}), beads = sv("g", {}), core = sv("g", {});
    svg.append(rings, core, beads);
    const num = h("b", {text: "0"}), word = h("span", {text: "lanes"});
    root.append(h("div", {class: "lk-orrery"}, svg, h("div", {class: "lk-core-t"}, num, word)), h("div", {class: "lk-key-slot"}));
    Object.assign(this, {svg, rings, beads, core, root, num, word, marks: new Map(), spin: new Map(), t0: null, raf: 0});
    const loop = now => {  // each ring turns as one group: one transform a frame per ring, not one per bead
      if (this.t0 === null) this.t0 = now;
      if (!reduced()) for (const g of this.spin.values()) { g._deg = ((now - this.t0) / 1000 * g.dataset.rate) % 360; g.setAttribute("transform", `rotate(${g._deg} 320 320)`); }
      this.raf = requestAnimationFrame(loop);
    };
    this.raf = requestAnimationFrame(loop);
  },
  update(state, prev, ctx) {
    const n = state.stages.length;
    const radius = i => n <= 1 ? 190 : 100 + i * (210 / (n - 1));
    const at = new Map(state.stages.map((s, i) => [s.name, {r: radius(i), tone: s.tone, i}]));
    this.rings.replaceChildren();
    const gs = new Map();
    state.stages.forEach((s, i) => {
      const r = radius(i);
      this.rings.append(sv("circle", {class: `lk-ring t-${s.tone}`, cx: 320, cy: 320, r}));
      let g = this.spin.get(s.name);
      if (!g) { g = sv("g", {"data-rate": String((i % 2 ? -1 : 1) * (5 + 9 / (i + 1)))}); this.spin.set(s.name, g); }
      gs.set(s.name, g);
    });
    for (const [name] of [...this.spin]) if (!gs.has(name)) this.spin.delete(name);
    this.beads.replaceChildren(...gs.values());
    this.core.replaceChildren(sv("circle", {class: "lk-core", cx: 320, cy: 320, r: 58}));
    this.num.textContent = String(state.lanes.length);
    this.word.textContent = state.lanes.length === 1 ? "lane" : "lanes";
    const seen = new Set(), drawn = state.lanes.slice().sort((a, b) => b.started - a.started || 0).slice(0, BEADS);
    for (const l of drawn) {
      const to = at.get(l.stage), g = gs.get(l.stage);
      let m = this.marks.get(l.id);
      seen.add(l.id);
      if (!m) {
        const c = sv("circle", {class: "lk-bead", r: drawn.length > 150 ? 4 : 6}, sv("title"));
        m = {c, r: to.r, stage: l.stage, a: hashOf(l.id) * Math.PI * 2, g};
        this.marks.set(l.id, m);
        const born = m;
        if (prev && !reduced()) born.stop = tween(0, to.r, 700, v => place(c, born.a, v));  // a new lane comes out of the middle
        else place(c, m.a, to.r);
      } else if (m.stage !== l.stage) {  // a stage change: the bead travels to the new ring and the ring pulses
        const from = m.r, keep = m;
        m.a += ((m.g._deg || 0) - (g._deg || 0)) * Math.PI / 180;  // the new ring turns differently: keep the bead where it is
        m.stage = l.stage;
        m.r = to.r;
        m.g = g;
        if (keep.stop) keep.stop();
        keep.stop = tween(from, to.r, 700, v => place(keep.c, keep.a, v));
        if (!reduced()) {
          const p = sv("circle", {class: `lk-pulse t-${to.tone}`, cx: 320, cy: 320, r: to.r});
          this.rings.append(p);
          tween(0, 1, 900, t => { p.setAttribute("r", String(to.r + t * 14)); p.setAttribute("opacity", String(1 - t)); }, () => p.remove());
        }
      }
      m.c.setAttribute("class", `lk-bead t-${to.tone}${l.train ? " trained" : ""}`);
      m.c.firstChild.textContent = `${l.task} · ${human(l.stage)}${l.train ? " · train " + l.train : ""} · ${l.machine}`;
      g.append(m.c);
    }
    for (const [id, m] of [...this.marks]) if (!seen.has(id)) { if (m.stop) m.stop(); m.c.remove(); this.marks.delete(id); }
    this.root.querySelector(".lk-key-slot").replaceWith(Object.assign(key(state), {}));
    this.root.querySelector(".lk-key").classList.add("lk-key-slot");
    if (state.lanes.length > drawn.length) this.root.querySelector(".lk-key").append(h("li", {class: "lk-more", text: `${plural(state.lanes.length - drawn.length, "older lane")} not drawn`}));
  },
  theme() {},
  unmount() { cancelAnimationFrame(this.raf); for (const m of this.marks.values()) if (m.stop) m.stop(); },
};
function place(c, a, r) {
  c.setAttribute("cx", (320 + Math.cos(a) * r).toFixed(1));
  c.setAttribute("cy", (320 + Math.sin(a) * r).toFixed(1));
}

// ---- Current: lanes as liquid in tanks, all tanks on one scale ----
const current = {
  id: "current", name: "Current", blurb: "a tank for each stage on one scale: the fuller the tank, the more lanes sit in that stage",
  mount(root) {
    this.root = root;
    this.box = h("div", {class: "lk-tanks"});
    this.tanks = new Map();
    root.append(this.box, h("div", {class: "lk-key-slot"}));
  },
  update(state) {
    const max = Math.max(1, ...state.stages.map(s => s.lanes.length));
    const gone = new Set(this.tanks.keys());
    state.stages.forEach((s, i) => {
      gone.delete(s.name);
      let t = this.tanks.get(s.name);
      if (!t) {
        t = {n: h("span", {class: "lk-tank-n", text: "0"}), liquid: h("div", {class: "lk-liquid"}), list: h("ul", {class: "lk-tank-t"}), shown: 0};
        t.el = h("div", {class: `lk-tank t-${s.tone}`, "data-stage": s.name}, t.n,
          h("div", {class: "lk-vessel", role: "progressbar", "aria-label": `${human(s.name)}: lanes on one scale`, "aria-valuemin": "0", "aria-valuemax": String(max)}, t.liquid),
          h("span", {class: "lk-tank-l", text: human(s.name)}), t.list);
        this.tanks.set(s.name, t);
      }
      t.el.className = `lk-tank t-${s.tone}`;
      const vessel = t.el.querySelector(".lk-vessel");
      vessel.setAttribute("aria-valuemax", String(max));
      vessel.setAttribute("aria-valuenow", String(s.lanes.length));
      t.liquid.style.height = (s.lanes.length ? Math.max(5, s.lanes.length / max * 100) : 0) + "%";
      const from = t.shown;
      t.shown = s.lanes.length;
      if (t.stop) t.stop();
      t.stop = tween(from, s.lanes.length, 600, v => { t.n.textContent = String(Math.round(v)); });
      const names = s.lanes.slice(0, 5).map(l => h("li", {text: l.task}));
      if (s.lanes.length > 5) names.push(h("li", {text: `+${s.lanes.length - 5}`}));
      t.list.replaceChildren(...names);
      if (this.box.children[i] !== t.el) this.box.insertBefore(t.el, this.box.children[i] || null);
    });
    for (const name of gone) { const t = this.tanks.get(name); if (t.stop) t.stop(); t.el.remove(); this.tanks.delete(name); }
    this.root.querySelector(".lk-key-slot").replaceWith(Object.assign(key(state), {}));
    this.root.querySelector(".lk-key").classList.add("lk-key-slot");
  },
  theme() {},
  unmount() { for (const t of this.tanks.values()) if (t.stop) t.stop(); },
};

// ---- Manifest plate: an engineering sheet, a title block over a hatched bar for each stage ----
const plate = {
  id: "manifest-plate", name: "Manifest plate", blurb: "an engineering sheet: a title block, then a hatched bar for each stage with its lanes tagged beneath",
  mount(root) {
    this.root = root;
    this.sheet = h("div", {class: "lk-plate"});
    root.append(this.sheet);
    this.bars = new Map();
  },
  update(state) {
    const max = Math.max(1, ...state.stages.map(s => s.lanes.length));
    const block = h("dl", {class: "lk-title"},
      ...[["Lanes", String(state.lanes.length)], ["Stages", String(state.stages.length)], ["Machines online", `${state.online}/${state.machines}`], ["Trains", String(state.trains.length)]]
        .map(([k, v]) => h("div", {}, h("dt", {text: k}), h("dd", {text: v}))));
    const rows = state.stages.map((s, i) => {
      let r = this.bars.get(s.name);
      if (!r) {
        r = {bar: h("div", {class: "lk-hatch"}), n: h("b", {text: "0"}), tags: h("ul", {class: "lk-tags"})};
        r.el = h("div", {class: "lk-plate-row", "data-stage": s.name}, h("span", {class: "lk-plate-n", text: String(i + 1).padStart(2, "0")}), h("span", {class: "lk-plate-l"}),
          h("div", {class: "lk-track", role: "img"}, r.bar), r.n, r.tags);
        this.bars.set(s.name, r);
      }
      r.el.className = `lk-plate-row t-${s.tone}`;
      r.el.querySelector(".lk-plate-l").textContent = human(s.name);
      r.el.querySelector(".lk-track").setAttribute("aria-label", `${human(s.name)}: ${s.lanes.length} of ${max} on one scale`);
      r.bar.style.width = (s.lanes.length / max * 100) + "%";
      r.n.textContent = String(s.lanes.length);
      r.tags.replaceChildren(...s.lanes.slice(0, 12).map(l => h("li", {text: l.task, title: `${l.task} on ${l.machine}`})), ...(s.lanes.length > 12 ? [h("li", {text: `+${s.lanes.length - 12}`})] : []));
      return r.el;
    });
    for (const name of [...this.bars.keys()]) if (!state.stages.some(s => s.name === name)) this.bars.delete(name);
    this.sheet.replaceChildren(block, ...rows);
  },
  theme() {},
  unmount() {},
};

// ---- Night floor: a floor plan, a room for each stage, lanes as numbered squares that walk between rooms, and a numbered ledger ----
const floorplan = {
  id: "night-floor", name: "Night floor", blurb: "a floor plan at night: a room for each stage, each lane a numbered square, and the ledger of numbers beside it",
  mount(root) {
    this.root = root;
    this.rooms = h("div", {class: "lk-rooms"});
    this.ledger = h("ol", {class: "lk-ledger", "aria-label": "Lane ledger"});
    root.append(h("div", {class: "lk-plan"}, this.rooms, this.ledger));
    this.sq = new Map();
    this.room = new Map();
  },
  update(state, prev) {
    const order = state.lanes.slice().sort((a, b) => ((STAGE_ORDER.indexOf(a.stage) + 1) || 99) - ((STAGE_ORDER.indexOf(b.stage) + 1) || 99) || a.started - b.started || 0);
    const num = new Map(order.map((l, i) => [l.id, i + 1]));
    const first = new Map();  // where each square was, to walk it to where it is now
    for (const [id, q] of this.sq) first.set(id, q.getBoundingClientRect());
    const rooms = state.stages.map(s => {
      let r = this.room.get(s.name);
      if (!r) { r = h("section", {class: "lk-room", "data-stage": s.name}, h("h4", {}), h("div", {class: "lk-cells"})); this.room.set(s.name, r); }
      r.className = `lk-room t-${s.tone}`;
      r.querySelector("h4").textContent = `${human(s.name)} · ${s.lanes.length}`;
      const cells = r.querySelector(".lk-cells");
      const keep = [];
      for (const l of s.lanes) {
        let q = this.sq.get(l.id);
        if (!q) { q = h("span", {class: "lk-sq"}); this.sq.set(l.id, q); }
        q.textContent = String(num.get(l.id));
        q.title = `${l.task} · ${human(l.stage)}${l.train ? " · train " + l.train : ""} · ${l.machine}`;
        q.classList.toggle("trained", !!l.train);
        keep.push(q);
      }
      cells.replaceChildren(...keep);
      return r;
    });
    for (const name of [...this.room.keys()]) if (!state.stages.some(s => s.name === name)) this.room.delete(name);
    const live = new Set(state.lanes.map(l => l.id));
    for (const id of [...this.sq.keys()]) if (!live.has(id)) this.sq.delete(id);
    this.rooms.replaceChildren(...rooms);
    this.ledger.replaceChildren(...order.map(l => h("li", {value: num.get(l.id)}, h("span", {class: "fv-mono", text: l.task}), h("span", {class: "lk-led-s", text: ` ${human(l.stage)} · ${l.machine}`}))));
    if (prev && !reduced()) {  // a lane whose room changed walks from the old place to the new one (FLIP)
      for (const [id, q] of this.sq) {
        const was = first.get(id), now = q.getBoundingClientRect();
        if (was && (Math.abs(was.left - now.left) > 1 || Math.abs(was.top - now.top) > 1) && q.animate)
          q.animate([{transform: `translate(${was.left - now.left}px,${was.top - now.top}px)`}, {transform: "none"}], {duration: 600, easing: "cubic-bezier(.2,.7,.2,1)"});
      }
    }
  },
  theme() {},
  unmount() {},
};

const LOOKS = [orrery, current, plate, floorplan];
F.looks = {table: LOOKS, register(look) {  // another look joins the switcher: a module with the same five members
  if (!look || !/^[a-z][a-z0-9-]{0,31}$/.test(look.id) || typeof look.mount !== "function" || typeof look.update !== "function") throw new TypeError("a look is {id, name, mount, update, theme, unmount}");
  const at = LOOKS.findIndex(l => l.id === look.id);
  if (at >= 0) LOOKS[at] = look; else LOOKS.push(look);
}};

// ---- the choice is the page's one look (looks.js: html[data-look], one switcher in the sidebar, kept in localStorage):
// the Floor draws the mechanism that look maps to. A look without a Floor mechanism of its own draws the nearest one,
// so the Floor has no switcher of its own and no second store. ----
const FLOOR_MECH = {glass: "orrery", orrery: "orrery", current: "current", braid: "current", flow: "current", pneumatic: "current",
  "manifest-plate": "manifest-plate", "signal-board": "manifest-plate", "night-floor": "night-floor", metro: "night-floor"};
function chosen() {
  const page = window.SampoLooks && window.SampoLooks.get ? window.SampoLooks.get() : null;
  return FLOOR_MECH[page] ? LOOKS.find(l => l.id === FLOOR_MECH[page]) : LOOKS[0];
}
const schemeOf = () => {
  const s = document.documentElement.dataset.scheme;
  return s === "light" || s === "dark" ? s : (window.matchMedia && window.matchMedia("(prefers-color-scheme: light)").matches ? "light" : "dark");
};

function floor(v) {  // built once per render of the view: the stage and the mechanism in it survive each re-read
  K.sheet(CSS);
  const f = {state: null, prev: null, look: null, inst: null, node: null};
  const stage = h("div", {class: "lk-stage", "data-floor": ""});
  f.root = h("div", {}, stage);
  function pick(def) {
    if (def.id === f.look) return;
    const out = f.node, old = f.inst;
    f.look = def.id;
    // a look's own state lives on a fresh object made from the definition: two floors never share one
    const inst = Object.create(def);
    const node = h("div", {class: "lk lk-look-" + def.id + " entering", "data-look-root": def.id, "data-theme": schemeOf()});
    stage.append(node);
    inst.mount(node, {theme: schemeOf(), reduced: reduced(), kit: K});
    f.inst = inst;
    f.node = node;
    if (out) {
      out.classList.add("leaving");
      setTimeout(() => { try { old.unmount(); } catch (e) { /* gone */ } out.remove(); }, reduced() ? 0 : 340);
    }
    if (f.state) inst.update(f.state, null, {theme: schemeOf(), reduced: reduced(), kit: K});
  }
  f.feed = state => {
    f.prev = f.state;
    f.state = state;
    const want = chosen();
    if (!f.look || want.id !== f.look) pick(want);
    else f.inst.update(state, f.prev, {theme: schemeOf(), reduced: reduced(), kit: K});
  };
  // the page's look changed (the sidebar switcher, or another tab): the Floor follows without a reload
  const onLook = () => { if (f.state) f.feed(f.state); };
  document.addEventListener("sampo-look", onLook);
  const flip = () => {
    const t = schemeOf();
    if (f.node) f.node.dataset.theme = t;
    if (f.inst) f.inst.theme({theme: t, reduced: reduced(), kit: K});
  };
  const mo = new MutationObserver(flip);
  mo.observe(document.documentElement, {attributes: true, attributeFilter: ["data-scheme", "data-theme"]});
  const mq = window.matchMedia && window.matchMedia("(prefers-color-scheme: light)");
  if (mq && mq.addEventListener) mq.addEventListener("change", flip);
  f.close = () => {
    mo.disconnect();
    if (mq && mq.removeEventListener) mq.removeEventListener("change", flip);
    document.removeEventListener("sampo-look", onLook);
    if (f.inst) { try { f.inst.unmount(); } catch (e) { /* gone */ } }
  };
  return f;
}

const GAP = 3000;  // a report comes every 15 s from each machine
const MACHINE_EVENTS = ["machine.online", "machine.offline", "machine.report"];
const view = K.view("floor", "Floor", 12, MACHINE_EVENTS, K.machines, (ms, v) => {
  const s = stateOf(ms);
  v.sub.textContent = ms.length ? `${plural(s.lanes.length, "lane")} in ${plural(s.stages.length, "stage")} on ${plural(ms.length, "machine")}, ${s.online} online` : "no machine yet";
  if (!s.lanes.length) {
    if (v.memo.floor) { v.memo.floor.close(); v.memo.floor = null; }
    return empty("No lane is running", "A lane appears on the floor when a machine's builder starts a task.");
  }
  if (!v.memo.floor) { v.memo.floor = floor(v); v.end(() => v.memo.floor && v.memo.floor.close()); }
  v.memo.floor.feed(s);
  const trains = s.trains.map(t => h("li", {"data-train": t.id}, h("span", {class: "fv-mono fv-main", text: t.id}), t.state ? K.pill(human(t.state), t.state === "red" ? "red" : t.state === "green" ? "green" : "blue", t.state === "running") : null,
    t.gates && fin(t.gates.total) && t.gates.total > 0 ? C.meter(t.gates.done || 0, t.gates.total, `Gates of ${t.id}`, "violet") : null,
    t.gates && fin(t.gates.total) ? h("span", {text: `${t.gates.done || 0}/${t.gates.total} gates`}) : null));
  return [v.memo.floor.root, trains.length ? h("ul", {class: "lk-trains", "aria-label": "Trains"}, trains) : null];
}, GAP);

F.views = F.views || {};
F.views[view.id] = view;
document.dispatchEvent(new CustomEvent("sampo-factory:views", {detail: {ids: Object.keys(F.views)}}));
})();
