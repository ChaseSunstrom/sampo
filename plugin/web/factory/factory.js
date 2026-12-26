/* Sampo Factory, the hub's page (T-6407 c12): token sign-in, a hash router over a view table, the organization tree,
   the machine list, and the hub's event stream with reconnect. Loaded in <head> without defer, so the color scheme is
   set before the first paint; the rest waits for the DOM.

   Under the hub's strict CSP: no inline code, no markup from strings (every node is built, every text is textContent),
   connect-src 'self'. The token lives only in this closure; POST /api/v1/session swaps it for an HttpOnly cookie, so
   a reload stays signed in without any script ever holding the secret again.

   Later views register through window.Factory.view(id, {title, icon, order, sub, render}): render(el, ctx) fills el;
   ctx.api(path), ctx.on(typePrefix, fn) and ctx.signal end with the view. views.js (T-10518) still registers in
   window.SampoFactory.views (views.js): the shell adopts each one into the nav through the same contract (T-12210). */
(function () {
  "use strict";

  const root = document.documentElement;
  const SCHEME_KEY = "sampo-factory-scheme";
  const light = window.matchMedia ? window.matchMedia("(prefers-color-scheme: light)") : null;

  function pickedScheme() {
    try {
      const v = localStorage.getItem(SCHEME_KEY);
      return v === "light" || v === "dark" ? v : null;
    } catch (e) {
      return null;  // storage refused (a locked-down profile): the system's scheme
    }
  }

  function applyScheme() {
    root.dataset.scheme = pickedScheme() || (light && light.matches ? "light" : "dark");
    root.dataset.fxTheme = root.dataset.scheme;  // the design system's tokens (tokens.css) follow the same scheme
    const btn = document.getElementById("scheme-btn");
    if (btn) {
      const next = root.dataset.scheme === "dark" ? "light" : "dark";
      btn.setAttribute("aria-label", `Switch to the ${next} scheme`);
      btn.title = `Switch to the ${next} scheme`;
      btn.replaceChildren(icon(next === "light" ? "i-sun" : "i-moon"));
    }
  }
  applyScheme();
  if (light && light.addEventListener) light.addEventListener("change", () => { if (!pickedScheme()) applyScheme(); });

  /* ---- the hub's paths: the one place the page names them ---- */
  const enc = encodeURIComponent;
  const API = {
    session: () => "/api/v1/session",
    me: () => "/api/v1/me",
    org: id => `/api/v1/orgs/${enc(id)}`,
    machines: id => `/api/v1/orgs/${enc(id)}/machines`,
    usage: id => `/api/v1/orgs/${enc(id)}/usage`,
    events: () => "/api/v1/events",
  };

  const state = {
    token: null,      // the secret typed at sign-in; null when the cookie carries the session
    me: null,         // GET /api/v1/me: {member, orgs, scopes}
    org: null,        // the org on screen ({id, slug, name, role})
    view: "",
    viewRun: null,    // {ctl: AbortController, timers: []} of the view on screen
    stream: null,     // the event stream's run
    lastId: null,     // the last event id seen: sent as Last-Event-ID on a reconnect
    counts: {},       // view id -> a short count shown beside its nav link
  };
  const SILENCE_MS = 45000;  // a stream this quiet (no event, no keep-alive) is taken as stalled and reopened
  const MAX_LINE = 256 * 1024;  // ponytail: an unterminated line past this cuts the stream; a chunked line rescan stays bounded
  const within = ms => {  // AbortSignal.timeout is missing before Chrome 103, Safari 16, Firefox 100: a request must still end
    if (AbortSignal.timeout) return AbortSignal.timeout(ms);
    const c = new AbortController();
    setTimeout(() => c.abort(), ms);
    return c.signal;
  };
  const views = new Map();
  const listeners = new Set();

  class ApiError extends Error {
    constructor(status, code, message) {
      super(message);
      this.status = status;
      this.code = code;
    }
  }

  /* ---- small DOM helpers: nodes, never markup ---- */
  function h(tag, attrs, ...kids) {
    const el = document.createElement(tag);
    for (const [k, v] of Object.entries(attrs || {})) {
      if (v === null || v === undefined || v === false) continue;
      if (k === "class") el.className = v;
      else if (k === "text") el.textContent = v;
      else if (k === "dataset") Object.assign(el.dataset, v);
      else if (k.startsWith("on") && typeof v === "function") el.addEventListener(k.slice(2), v);
      else el.setAttribute(k, v === true ? "" : String(v));
    }
    for (const kid of kids.flat()) {
      if (kid === null || kid === undefined || kid === false) continue;
      el.append(kid instanceof Node ? kid : document.createTextNode(String(kid)));
    }
    return el;
  }

  function icon(id, cls) {
    const svg = document.createElementNS("http://www.w3.org/2000/svg", "svg");
    svg.setAttribute("aria-hidden", "true");
    if (cls) svg.setAttribute("class", cls);
    const use = document.createElementNS("http://www.w3.org/2000/svg", "use");
    use.setAttribute("href", "#" + id);
    svg.append(use);
    return svg;
  }

  const $ = id => document.getElementById(id);

  function stagger(el, i) {
    el.style.setProperty("--i", String(Math.min(i, 12)));
    return el;
  }

  function plural(n, one, many) {
    return n === 1 ? one : many;
  }

  function count(n, one, many) {
    return [h("b", { text: String(n) }), " " + plural(n, one, many)];
  }

  /* the time wording is views.js's (SampoFactory.fmt, loaded before this file): one implementation, T-12179 */
  function ago(iso) {
    if (!Number.isFinite(Date.parse(iso || ""))) return "never";
    const fmt = window.SampoFactory && window.SampoFactory.fmt;
    return fmt ? fmt.ago(iso) : String(iso);
  }

  const { everyMachine, cutNote } = window.SampoFactory;  // views.js: the hub answers a page of machines at a time
  // how many: a list's length or a whole number of a report, never below 0; anything else counts as none
  function size(x) {
    if (Array.isArray(x)) return x.length;
    return Number.isFinite(x) ? Math.min(Math.max(0, Math.floor(x)), 1e9) : 0;
  }
  const word = x => typeof x === "string" ? x.slice(0, 200) : "";

  // Rebuild a box without losing the focus inside it: the element focused before (by `attr`) is focused again.
  function keepFocus(box, attr, rebuild) {
    const a = document.activeElement, key = a && box.contains(a) ? a.getAttribute(attr) : null;
    rebuild();
    if (key === null) return;
    const again = box.querySelector(`[${attr}="${CSS.escape(key)}"]`);
    if (again) again.focus({ preventScroll: true });
  }

  function announce(text) {
    const el = $("announce");
    if (el) el.textContent = text;
  }

  /* ---- the hub ---- */
  async function request(path, opts) {
    const o = opts || {};
    // the token rides only to this hub: a protocol-relative or absolute path would carry it to another origin
    const url = new URL(path, location.href);
    if (url.origin !== location.origin) throw new TypeError("request: the path must stay on this hub");
    const headers = { Accept: "application/json", "X-Requested-With": "sampo-factory" };
    if (state.token && o.bearer !== false) headers.Authorization = "Bearer " + state.token;
    let body;
    if (o.body !== undefined) {
      headers["Content-Type"] = "application/json";
      body = JSON.stringify(o.body);
    }
    let r;
    try {
      r = await fetch(url.href, { method: o.method || "GET", headers, body, credentials: "same-origin", cache: "no-store",
                              signal: o.signal });
    } catch (e) {
      if (e && e.name === "AbortError") throw e;
      throw new ApiError(0, "unreachable", "the hub did not answer");
    }
    const text = await r.text();
    let json = null;
    try {
      json = text ? JSON.parse(text) : null;
    } catch (e) {
      json = null;  // a proxy's HTML error page: the status speaks
    }
    if (!r.ok) {
      const err = (json && json.error) || {};
      throw new ApiError(r.status, err.code || "http_" + r.status, err.message || `the hub answered ${r.status}`);
    }
    return json;
  }

  /* ---- the event stream: fetch, so the token rides in a header; Last-Event-ID resumes it ---- */
  function setLink(v) {
    root.dataset.link = v;
    const label = $("link-label");
    if (label) label.textContent = v === "live" ? "Live" : v === "reconnecting" ? "Retrying…" : "Offline";
  }

  function startStream() {
    stopStream();
    const run = { stopped: false, ctl: null, wake: null };
    state.stream = run;
    loop(run);
  }

  function stopStream() {
    const run = state.stream;
    state.stream = null;
    if (run) {
      run.stopped = true;
      if (run.ctl) run.ctl.abort();
      if (run.wake) run.wake();
    }
    setLink("off");
  }

  function pause(run, ms) {
    return new Promise(resolve => {
      const t = setTimeout(resolve, ms);
      run.wake = () => { clearTimeout(t); resolve(); };
    });
  }

  async function loop(run) {
    let retry = 1000, fails = 0, oversized = 0, blockedAt;
    while (!run.stopped) {
      const ctl = run.ctl = new AbortController();
      const cursor = state.lastId;
      let quiet = 0;
      const hush = () => { clearTimeout(quiet); quiet = setTimeout(() => ctl.abort(), SILENCE_MS); };
      hush();
      try {
        const headers = { Accept: "text/event-stream", "X-Requested-With": "sampo-factory" };
        if (state.token) headers.Authorization = "Bearer " + state.token;
        if (state.lastId !== null) headers["Last-Event-ID"] = state.lastId;
        const r = await fetch(API.events(), { headers, credentials: "same-origin", cache: "no-store", signal: ctl.signal });
        if (r.status === 401) {
          if (!run.stopped) expire();
          return;
        }
        if (!r.ok || !r.body) throw new ApiError(r.status, "stream", `the event stream answered ${r.status}`);
        if (run.stopped) return;
        setLink("live");
        // Every reconnect reads the view again (T-12159). The cursor alone cannot tell that the hub's store was replaced
        // by one holding more events than it: its ids only count forward, so the page would keep the old store's view.
        if (run.reopened && state.org) readAgain();
        run.reopened = true;
        await readEvents(r.body, dispatch, ms => { retry = ms; }, hush);
      } catch (e) {
        // Replaying the same unreadable frame from the last good cursor cannot advance it.
        if (!run.stopped && e && e.code === "oversize") {
          oversized = blockedAt === state.lastId ? oversized + 1 : 1;
          blockedAt = state.lastId;
          if (oversized >= 3) {
            setLink("off");
            $("link-label").textContent = "Offline · reload";
            announce("Live updates paused after three oversized events. Check the hub and reload.");
            return;
          }
        }
      } finally {
        clearTimeout(quiet);
        ctl.abort();  // release any unread body, including a stream the parser rejected
      }
      if (run.stopped) return;
      setLink("reconnecting");
      fails = state.lastId !== cursor ? 0 : fails + 1;
      const wait = Math.min(15000, Math.max(250, retry) * 2 ** Math.min(fails, 5)) * (0.8 + Math.random() * 0.4);
      await pause(run, wait);
    }
  }

  async function readEvents(body, onEvent, onRetry, onChunk) {
    const reader = body.getReader(), dec = new TextDecoder();
    let buf = "", data = [], size = 0, type = "", id = null;
    for (;;) {
      const { value, done } = await reader.read();
      if (done) return;
      onChunk();
      buf += dec.decode(value, { stream: true });
      for (;;) {
        const m = /\r\n|\r|\n/.exec(buf);
        if (!m || (m[0] === "\r" && m.index === buf.length - 1)) break;  // a lone \r may be half of \r\n
        if (m.index > MAX_LINE) throw new ApiError(0, "oversize", "an event line is too long");
        const line = buf.slice(0, m.index);
        buf = buf.slice(m.index + m[0].length);
        if (line === "") {
          if (id !== null) {
            // an id counting back means the hub restarted its sequence: it replays from the old id, so the view is read again
            if (/^\d+$/.test(id) && /^\d+$/.test(state.lastId || "") && +id < +state.lastId && state.org) readAgain();
            state.lastId = id || null;  // a blank id resets the replay cursor
          }
          if (data.length) onEvent({ type: type || "message", data: data.join("\n"), id: state.lastId });
          data = [];
          size = 0;
          type = "";
          id = null;
          continue;
        }
        if (line[0] === ":") continue;  // a comment: the hub's keep-alive
        const c = line.indexOf(":");
        const field = c < 0 ? line : line.slice(0, c);
        let val = c < 0 ? "" : line.slice(c + 1);
        if (val[0] === " ") val = val.slice(1);
        if (field === "data") {
          size += val.length + (data.length ? 1 : 0);  // count separators even for empty data fields
          if (size > MAX_LINE) throw new ApiError(0, "oversize", "an event is too long");
          data.push(val);
        }
        else if (field === "event") type = val;
        else if (field === "id" && /^[\x01-\x7e]*$/.test(val)) id = val;  // ASCII: fetch sends it as a header, Latin-1 at most
        else if (field === "retry" && /^\d+$/.test(val)) onRetry(+val);
      }
      if (buf.length > MAX_LINE) throw new ApiError(0, "oversize", "an event line is too long");
    }
  }

  function dispatch(ev) {
    let data = null;
    try {
      data = JSON.parse(ev.data);
    } catch (e) {
      data = { text: ev.data };
    }
    for (const l of [...listeners]) {
      if (!l.match(ev.type)) continue;
      try {
        l.fn(data || {}, ev.type, ev.id);
      } catch (e) {
        // one view's handler failing never stops the stream for the others
      }
    }
  }

  function subscribe(prefixes, fn, signal) {
    const list = [].concat(prefixes);
    const l = { match: t => list.some(p => p === "*" || t === p || (p.endsWith(".") && t.startsWith(p))), fn };
    listeners.add(l);
    if (signal) signal.addEventListener("abort", () => listeners.delete(l), { once: true });
    return () => listeners.delete(l);
  }

  /* ---- sign-in and sign-out ---- */
  function showSignin(message) {
    root.dataset.auth = "out";
    root.dataset.view = "";
    $("app").hidden = true;
    $("signin").hidden = false;
    signinError(message || "");
    const input = $("token");
    if (input && document.activeElement !== input) input.focus({ preventScroll: true });
  }

  function signinError(message) {
    const el = $("signin-error"), input = $("token");
    el.textContent = message;
    el.hidden = !message;
    if (input) input.setAttribute("aria-invalid", message ? "true" : "false");
  }

  async function onSignin(e) {
    e.preventDefault();
    const input = $("token"), go = $("signin-go");
    const token = input.value.trim();
    if (!token) {
      signinError("Paste your API token first.");
      input.focus();
      return;
    }
    if (go.getAttribute("aria-busy") === "true") return;  // a second press while the first is out
    go.setAttribute("aria-busy", "true");
    state.token = token;
    try {
      state.me = await request(API.me(), { signal: within(15000) });
    } catch (err) {
      state.token = null;
      signinError(err.status === 401 || err.status === 403
        ? "The hub refused that token: it is wrong, expired or revoked. Ask an owner for a new one."
        : "Could not reach the hub. Check that it is running, then try again.");
      input.focus();
      input.select();
      return;
    } finally {
      go.removeAttribute("aria-busy");
    }
    input.value = "";
    input.type = "password";
    $("token-show").setAttribute("aria-pressed", "false");
    signinError("");
    try {
      await request(API.session(), { method: "POST", signal: within(8000) });  // the HttpOnly cookie: a reload keeps the session
    } catch (err) {
      // a hub without the swap still works: the session lasts as long as this tab
    }
    enterApp(true);
  }

  function enterApp(typed) {
    root.dataset.auth = "in";
    $("signin").hidden = true;
    $("app").hidden = false;
    const m = state.me.member || {};
    $("who").replaceChildren(h("b", { text: m.name || "Signed in" }), h("span", { text: m.email || "" }));
    fillOrgPick();
    startStream();
    route(typed);  // a typed sign-in hid the focused form: the focus moves to the view's heading
    announce(`Signed in as ${m.name || "a member"}`);
  }

  function leaveApp() {
    stopStream();
    endView();
    state.me = null;
    state.org = null;
    state.lastId = null;
    state.counts = {};
    $("view").replaceChildren();
    $("nav").replaceChildren();
    $("org-pick").replaceChildren();
    $("who").replaceChildren();
    $("title").textContent = "";
    $("sub").textContent = "";
    $("crumbs").replaceChildren();
  }

  async function signOut() {
    const btn = $("signout");
    btn.disabled = true;
    let ended = true;
    try {
      // no bearer: a revoked token must not stop the cookie session from ending; the cookie alone identifies it
      await request(API.session(), { method: "DELETE", bearer: false, signal: within(10000) });
    } catch (e) {
      ended = e.status === 404;  // a hub without sessions: nothing outlives this tab
    } finally {
      btn.disabled = false;
    }
    state.token = null;
    leaveApp();
    history.replaceState(null, "", location.pathname + location.search);
    showSignin(ended ? "" : "Signed out here, but the hub did not confirm it: its session may last until it expires. "
                            + "Sign in and out again once the hub answers.");
    announce("Signed out");
  }

  function expire() {
    state.token = null;
    leaveApp();
    // the bearer is refused, but the hub's HttpOnly session may still live: end it, sent without the bearer
    request(API.session(), { method: "DELETE", signal: within(8000) }).catch(() => {});
    showSignin("Your session ended. Sign in again to carry on.");
  }

  /* ---- the router and the view table ---- */
  function href(orgId, view) {
    return `#/orgs/${enc(orgId)}` + (view && view !== "org" ? `/${enc(view)}` : "");
  }

  function parse(hash) {
    const m = /^#\/orgs\/([^/?#]+)(?:\/([^/?#]+))?\/?(?:\?[^#]*)?$/.exec(hash || "");  // a ?query after the view (the Floor keeps its look there) is the view's own
    if (!m) return null;
    try {
      return { org: decodeURIComponent(m[1]), view: m[2] ? decodeURIComponent(m[2]) : "org" };
    } catch (e) {
      return null;
    }
  }

  function route(byUser) {
    if (!state.me) return;
    const orgs = state.me.orgs || [];
    if (!orgs.length) {
      state.org = null;
      endView();
      renderNav();
      header([], "No organization yet", "An owner adds you to an organization; it shows here once they do.");
      $("view").replaceChildren(empty("Nothing to show", "You are not a member of any organization on this hub."));
      return;
    }
    let r = parse(location.hash);
    if (!r || !orgs.some(o => o.id === r.org)) {
      r = { org: orgs[0].id, view: r ? r.view : "org" };
      history.replaceState(null, "", href(r.org, r.view));
    }
    show(orgs.find(o => o.id === r.org), r.view, byUser);
  }

  function header(crumbs, title, sub) {
    $("crumbs").replaceChildren(...crumbs.map(c => h("span", { text: c })));
    $("title").textContent = title;
    $("sub").textContent = sub || "";
    document.title = title ? `${title} · Sampo Factory` : "Sampo Factory";
  }

  function endView() {
    closeFinder();
    const run = state.viewRun;
    state.viewRun = null;
    if (run) {
      run.ctl.abort();
      run.timers.forEach(clearInterval);
    }
  }

  function show(org, viewId, byUser) {
    if (!state.org || state.org.id !== org.id) state.counts = {};
    state.org = org;
    state.view = viewId;
    root.dataset.view = viewId;
    $("org-pick").value = org.id;
    renderNav();
    const nav = $("nav"), here = nav.querySelector("[aria-current=page]");
    if (here && nav.scrollHeight > nav.clientHeight) nav.scrollTop = here.offsetTop - (nav.clientHeight - here.offsetHeight) / 2;
    endView();
    const def = views.get(viewId);
    const el = $("view");
    el.replaceChildren();
    if (!def) {
      header([org.name], "Not here", "");
      el.append(empty("This view is not here", "The link names a view this hub does not have.",
                      h("a", { class: "btn", href: href(org.id, "org"), text: "Back to the overview" })));
      return;
    }
    header([org.name, def.title], viewId === "org" ? org.name : def.title, def.sub || "");
    const run = { ctl: new AbortController(), timers: [] };
    state.viewRun = run;
    const ctx = {
      org, orgs: state.me.orgs, me: state.me.member, scopes: state.me.scopes || [], signal: run.ctl.signal, el,
      api: (path, opts) => request(path, Object.assign({}, opts, { signal: (opts && opts.signal) || run.ctl.signal })).catch(err => {
        if (err && err.status === 401 && state.me) expire();
        throw err;
      }),
      on: (prefixes, fn) => subscribe(prefixes, (data, type, id) => {
        const evOrg = data.org_id !== undefined ? data.org_id : data.org;  // the hub's envelope names org_id (events.py)
        if (!evOrg || evOrg === org.id) fn(data, type, id);
      }, run.ctl.signal),
      every: (ms, fn) => run.timers.push(setInterval(fn, ms)),
      count: (id, text) => {
        if (state.counts[id] === text) return;
        state.counts[id] = text;
        const count = $("nav").querySelector(`[data-view="${CSS.escape(id)}"] .nav-count`);
        if (count) count.textContent = text;
      },
      reports: list => {
        run.search = Array.isArray(list) ? window.SampoFactory.kit.reportSearch(org.id, list) : null;
      },
      href: view => href(org.id, view),
      refresh: () => show(org, viewId),
      reread: fn => { run.reread = fn; },  // fn reads the view again in place, or answers false: it is then drawn anew
    };
    try {
      const out = def.render(el, ctx);
      if (out && typeof out.catch === "function") out.catch(err => failed(el, err, run));
    } catch (err) {
      failed(el, err, run);
    }
    if (window.fx) el.querySelectorAll("[data-fx-roll]").forEach(n => window.fx.counter(n, n.getAttribute("data-fx-roll")));
    if (byUser) {
      window.scrollTo(0, 0);
      $("title").focus({ preventScroll: true });
    }
  }

  function readAgain() {  // after a lost stream: a view that holds a form of the user's reads in place, so what is typed and the last answer stay
    const run = state.viewRun;
    if (!(run && run.reread && run.reread())) show(state.org, state.view);
  }

  function failed(el, err, run) {
    if (run.ctl.signal.aborted || (err && err.name === "AbortError")) return;
    el.replaceChildren(problem(err));
  }

  // Keep navigation short. The selected secondary view gets a visible place
  // beside the common destinations. All links remain real, bookmarkable routes.
  const compactNav = matchMedia("(max-width:899px)");
  const sections = [
    ["Work", ["tasks", "sessions", "queue", "lanes", "pipeline", "trains"]],
    ["History & usage", ["changes", "tree", "claims", "costs"]],
    ["Workspace", ["organization", "members", "settings", "providers", "deployments", "console"]],
    ["Visualizations", ["floor", "panels"]],
  ];
  const descriptions = {
    tasks: "Task totals and project detail", sessions: "Live agents and their context", queue: "Next tasks and pending decisions",
    lanes: "Work in separate checkouts", pipeline: "Stages and controls", trains: "Groups of lanes merged together",
    changes: "Recorded commits and checks", tree: "How work fits together", claims: "Who holds each task",
    costs: "Usage by provider and project", organization: "Registered teams and repositories",
    members: "People and access", settings: "Organization preferences", providers: "Model connections",
    deployments: "Releases and environments", console: "Requests from agents", floor: "Animated view of the work",
    panels: "Custom local charts",
  };
  compactNav.addEventListener("change", () => renderNav());
  function renderNav() {
    const nav = $("nav");
    if (!state.me || !state.org) { nav.replaceChildren(); return; }
    const small = compactNav.matches;
    const primary = small ? ["org", "projects", "tasks", "machines"] : ["org", "projects", "tasks", "sessions", "machines", "costs"];
    if (views.has(state.view) && !primary.includes(state.view)) {
      if (small) primary[2] = state.view;
      else primary.push(state.view);
    }
    const link = (id, detail = false) => {
      const v = views.get(id);
      const short = {organization: "Org", deployments: "Deploy", console: "Requests", providers: "Models", tree: "Tree"};
      const label = small && !detail && short[id] || v.title;
      return h("a", { href: href(state.org.id, id), dataset: { view: id }, title: v.title,
        "aria-current": id === state.view ? "page" : null },
        icon(v.icon || "i-view", "line-icon"), h("span", {class: "nav-label"}, label,
          detail && descriptions[id] ? h("small", {text: descriptions[id]}) : null),
        h("span", { class: "nav-count", text: state.counts[id] || "" }));
    };
    const more = h("dialog", {id:"more-views", "aria-label":"More views"});
    const close = h("button", {type:"button", class:"btn", text:"Close", onclick: () => more.close()});
    more.append(h("header", {}, h("h2", {text:"More views"}), close));
    const grid = h("div", {class:"more-grid"});
    const extra = new Set([...views.keys()].filter(id => !primary.includes(id)));
    for (const [label, ids] of [...sections, ["Other", [...extra]]]) {
      const group = h("section", {}, h("h3", {text:label}));
      for (const id of ids) if (extra.delete(id)) group.append(link(id, true));
      if (label === "Visualizations") group.append(h("a", {
        id: "nav-map", href: "/api/v1/orgs/" + enc(state.org.id) + "/map", target: "_blank", rel: "noopener",
      }, icon("i-view", "line-icon"), h("span", {class:"nav-label"}, "Live map ↗", h("small", {text:"Opens in a new tab"}))));
      if (group.childElementCount > 1) grid.append(group);
    }
    more.append(grid);
    more.addEventListener("click", e => { if (e.target.closest("a")) more.close(); });
    const button = h("button", {id:"more-btn", type:"button", "aria-haspopup":"dialog", "aria-controls":more.id,
      onclick: () => more.showModal()}, icon("i-more", "line-icon"), h("span", {text:small ? "More" : "More views"}));
    keepFocus(nav, "data-view", () => nav.replaceChildren(...primary.filter(id => views.has(id)).map(id => link(id)), button, more));
  }

  // Only the mounted view can contribute work. No extra requests or retained
  // task titles when switching organizations or signing out.
  function closeFinder() {
    if ($("finder").open) $("finder").close();
    $("find-query").value = "";
    $("find-results").replaceChildren();
    $("find-total").textContent = "";
  }

  function setupFinder() {
    const dialog = $("finder"), query = $("find-query"), results = $("find-results");
    const render = () => {
      const terms = query.value.trim().toLowerCase().split(/\s+/);
      const links = [...views.values()].map(v => ({ title: v.title, key: descriptions[v.id], detail: "View", href: href(state.org.id, v.id) }));
      const matches = [];
      let count = 0;
      const collect = item => {
        const words = [item.title, item.detail, item.key].join(" ").toLowerCase();
        if (!terms.every(t => words.includes(t))) return;
        count++;
        if (matches.length < 30) matches.push(item);
      };
      links.forEach(collect);
      if (query.value.trim()) state.viewRun?.search?.(collect);
      $("find-total").textContent = count ? (count > 30 ? "First 30 of " : "") + count + (count === 1 ? " result" : " results") :
        "No matches. Try a shorter name or task ID.";
      results.replaceChildren(...matches.map(item => h("a", { href: item.href },
        h("span", { text: item.title }), h("small", { text: item.detail }))));
      results.scrollTop = 0;
    };
    const open = () => {
      if (!state.org || dialog.open) return;
      query.placeholder = state.viewRun?.search ? "Find a project, task or view…" : "Find a view…";
      render();
      dialog.showModal();
    };
    $("jump").addEventListener("click", open);
    $("find-close").addEventListener("click", closeFinder);
    dialog.addEventListener("cancel", closeFinder);
    dialog.addEventListener("close", () => { if (!dialog.open) closeFinder(); });
    query.addEventListener("input", render);
    results.addEventListener("click", e => { if (e.target.closest("a")) dialog.close(); });
    document.addEventListener("keydown", e => {
      if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === "k" && state.org && !document.querySelector("dialog[open]")) {
        e.preventDefault();
        open();
      }
    });
    dialog.addEventListener("keydown", e => {
      if (e.key === "Enter" && e.target === query) {
        e.preventDefault();
        results.firstElementChild?.click();
      }
      if (e.key === "ArrowDown" || e.key === "ArrowUp") {
        e.preventDefault();
        const row = e.target.closest("a");
        if (e.key === "ArrowDown") (row?.nextElementSibling || results.firstElementChild)?.focus();
        else (row ? row.previousElementSibling || query : results.lastElementChild)?.focus();
      }
    });
  }

  function fillOrgPick() {
    const pick = $("org-pick");
    pick.replaceChildren(...(state.me.orgs || []).map(o => h("option", { value: o.id, text: o.name })));
  }

  function registerView(id, def) {
    if (typeof id !== "string" || !/^[a-z][a-z0-9-]{0,31}$/.test(id) || !def || typeof def.render !== "function") {
      throw new TypeError("Factory.view(id, {title, render}): id is lowercase letters, digits and dashes");
    }
    views.set(id, Object.assign({ title: id, order: 50 }, def, { id }));
    if (state.me && state.org) {
      renderNav();
      if (state.view === id) show(state.org, id);
    }
  }

  /* ---- shared pieces of views ---- */
  function empty(title, text, action) {
    return h("div", { class: "panel state" }, h("h3", { text: title }), h("p", { text }), action || null);
  }

  function problem(err) {
    const msg = err && err.status === 403
      ? "Your token does not carry the scope this view needs. Ask an owner for one that does."
      : err && err.status === 0 ? "The hub did not answer. It retries when you come back to this view."
        : `The hub answered: ${(err && err.message) || "an error"}.`;
    return h("div", { class: "panel state err", role: "alert" }, h("h3", { text: "Could not load this" }), h("p", { text: msg }));
  }

  function skeleton(rows) {
    return h("div", { class: "panel skel", "aria-busy": "true", "aria-label": "Loading" },
             Array.from({ length: rows || 4 }, () => h("i")));
  }

  function online(list) {
    return list.filter(m => m.online).length;
  }

  /* ---- the overview: tiles, the org tree, machines at a glance ---- */
  async function renderFleet(el, ctx, mode) {  // mode: "overview" (the look's page, pages.js) or "organization" (tiles, structure, machines)
    const orgMode = mode === "organization";
    if (orgMode) el.append(skeleton(3), skeleton(6));
    else el.append(skeleton(2));
    // Initial loads and refreshes both release the connection on timeout or navigation.
    const read = async path => {
      const ac = new AbortController(), stop = () => ac.abort();
      if (ctx.signal.aborted) stop();
      else ctx.signal.addEventListener("abort", stop, { once: true });
      const timer = setTimeout(stop, 20000);
      try {
        return await ctx.api(path, { signal: ac.signal });
      } catch (err) {
        if (ac.signal.aborted && !ctx.signal.aborted) throw new ApiError(0, "timeout", "the hub did not answer");
        throw err;
      } finally {
        clearTimeout(timer);
        ctx.signal.removeEventListener("abort", stop);
      }
    };
    const usageRows = r => (r && Array.isArray(r.usage) ? r.usage : []);
    let seq = 0;
    const first = ++seq;
    const usageP = read(API.usage(ctx.org.id)).then(usageRows, () => null);  // not awaited: the hero draws without spend until it lands
    const [detail, machines] = await Promise.all([
      orgMode ? read(API.org(ctx.org.id)) : Promise.resolve({}),
      everyMachine(read, API.machines(ctx.org.id)).catch(err => err),
    ]);
    if (ctx.signal.aborted) return;
    let usage = [];
    const teams = detail.teams || [], projects = detail.projects || [];
    const people = new Map();
    (detail.members || []).forEach(m => people.set(m.id || m.name, m));  // the org's members, owner included
    teams.forEach(t => (t.members || []).forEach(m => people.set(m.id || m.name, m)));
    const repos = projects.reduce((n, p) => n + (p.repos || []).length, 0);
    const name = (detail.org && detail.org.name) || ctx.org.name;
    // Project keys in reports can differ from repository names. Count these
    // independently without inferring which projects have been registered.
    const tiles = h("div", { class: "tiles", role: "list", "aria-label": "At a glance" });
    const glance = h("div", { class: "panel" });
    const tile = (k, v, foot, color, i, meter) => {
      const t = stagger(h("div", { class: "tile", role: "listitem" }, h("span", { class: "tile-k", text: k }),
                          h("span", { class: "tile-v" }, ...[].concat(v)), foot ? h("span", { class: "tile-f", text: foot }) : null), i);
      t.style.setProperty("--c", color);
      if (meter !== undefined) {
        const fill = h("i");
        fill.style.width = `${Math.round(meter * 100)}%`;
        t.append(h("span", { class: "meter", "aria-hidden": "true" }, fill));
      }
      return t;
    };
    const drawTiles = list => {
      const ok = Array.isArray(list);
      tiles.replaceChildren(
        tile("Members", String(people.size), `${teams.length} ${plural(teams.length, "team", "teams")}`, "var(--violet)", 0),
        tile("Projects", ok ? String(window.SampoFactory.kit.reportedProjects(list).length) : "–",
             `reported · ${projects.length} registered · ${repos} ${plural(repos, "repo", "repos")}`, "var(--gold)", 1),
        ok ? tile("Machines online", [String(online(list)), h("small", { text: `of ${list.length}` })],
                  list.length ? `${list.length - online(list)} offline${list.cut ? `. ${cutNote(list)}` : ""}` : "none enrolled yet", "var(--green)", 2,
                  list.length ? online(list) / list.length : 0)
           : tile("Machines online", "–", "could not load", "var(--red)", 2),
        tile("Your role", (ctx.org.role || "member").replace(/^./, c => c.toUpperCase()), `${ctx.scopes.length} scopes`, "var(--blue)", 3));
      if (ok) ctx.count("machines", `${online(list)}/${list.length}`);
    };
    let last = machines;
    const glanceBody = h("div", { class: "panel-body" });
    glance.append(h("div", { class: "panel-head" }, h("h2", { text: "Machines" }),
                        h("a", { class: "aside", href: ctx.href("machines"), text: "All machines" })), glanceBody);
    const drawGlance = list => {
      last = list;
      const body = Array.isArray(list)
        ? (list.length
          ? h("ul", { class: "glance", id: "machines-glance" }, list.slice(0, 8).map(m => h("li", { class: m.online ? "st-online" : "st-offline" },
              h("span", { class: "dot", "aria-hidden": "true" }), h("span", { class: "g-name", text: m.name }),
              h("span", { class: "sr-only", text: m.online ? "online" : "offline" }),
              h("span", { class: "g-seen", text: m.online ? ago(m.last_report_at) : `offline · ${ago(m.last_report_at)}` }))))
          : h("p", { class: "state", text: "No machine has enrolled yet." }))
        : problem(list);
      glanceBody.replaceChildren(body);  // the head and its link stay: a focused link keeps the focus
    };

    const tree = orgTree(name, ctx.org, teams, projects);
    const structure = h("div", { class: "panel" },
      h("div", { class: "panel-head" }, h("h2", { text: "Structure" }),
        h("span", { class: "aside", text: `${teams.length} ${plural(teams.length, "team", "teams")} · ${projects.length} ${plural(projects.length, "project", "projects")}` })),
      h("div", { class: "panel-body" }, tree));
    const drawFleet = list => {
      last = list;
      ctx.reports(list);
      if (orgMode) { drawTiles(list); drawGlance(list); }
      else if (Array.isArray(list)) ctx.count("machines", `${online(list)}/${list.length}`);
    };
    drawFleet(machines);
    // The overview's body is the picked look's page, or the Fleet hero until that look has one (pages.js). A machines reply
    // that failed (last is the error) draws nothing: an empty list would read "0 lanes" beside the "could not load" message.
    const body = h("div", { class: "overview-body" });
    const note = h("div", { class: "overview-note" });  // T-13761: the machines tile moved to Organization; the Overview says it itself
    const page = orgMode ? null : window.SampoPages.host(body, ctx, () => (window.SampoHero ? window.SampoHero.mount({ signal: ctx.signal }) : null));
    if (page) ctx.signal.addEventListener("abort", () => page.close(), { once: true });
    let stale = false, usageFailed = false;
    const drawHero = () => {
      if (!page) return;
      const retry = h("button", { type: "button", class: "btn", text: "Retry", onclick: () => {
        if (usageFailed) spend();
        if (stale || !Array.isArray(last)) wake();
      } });
      if (!Array.isArray(last)) {
        const err = problem(last);
        err.append(retry);
        note.replaceChildren(err);
        body.hidden = true;
        return;
      }
      const warnings = [];
      if (stale) warnings.push("Machine refresh failed. Showing the last report.");
      if (usageFailed) warnings.push("The usage history could not be refreshed.");
      if (last.cut) warnings.push(cutNote(last));
      body.hidden = false;
      note.replaceChildren(...(warnings.length ? [h("div", { class: "feed-warning", role: "status" },
        h("span", { text: warnings.join(" ") }), stale || usageFailed ? retry : null)] : []));
      page.feed(last, usage);
    };
    drawHero();
    // A reply is drawn only when it is newer than what the page already shows (seenM, seenU: the stamp of the last one drawn).
    let seenM = first, seenU = 0;
    const landed = (n, list, rows) => {
      if (ctx.signal.aborted) return;
      if (list !== null && n > seenM) {
        seenM = n;
        stale = !Array.isArray(list);
        if (!stale || !Array.isArray(last) || orgMode) drawFleet(list);
      }
      if (rows !== null && n > seenU) {
        seenU = n;
        usageFailed = !Array.isArray(rows);
        if (!usageFailed) usage = rows;
      }
      drawHero();
    };
    if (orgMode) el.replaceChildren(stagger(tiles, 0), stagger(h("div", { class: "grid-2" }, structure, glance), 1));
    else el.replaceChildren(note, stagger(body, 0));

    // Spend arrives on its own: a /usage that is slow or hangs never holds the tiles, the tree or the hero back.
    usageP.then(rows => landed(first, null, rows || false));

    // The hub's machine events refetch machines (lanes and trains ride on them): one refetch at a time, a burst of events is
    // one refetch, drawn within 200 ms of the event, and an older reply never overwrites a newer one. A reply that never
    // comes gives up after 20 s, so it cannot hold the next refetch back.
    let timer = 0, inflight = false, dirty = false;
    const reload = () => {
      timer = 0;
      if (ctx.signal.aborted) return;
      inflight = true;
      const n = ++seq;
      everyMachine(read, API.machines(ctx.org.id)).catch(err => err)
        .then(list => landed(n, list, null)).catch(() => {}).then(() => {
        inflight = false;
        if (dirty) { dirty = false; wake(); }  // an event came while this was out: one more
      });
    };
    const wake = () => {
      if (timer) return;
      if (inflight) { dirty = true; return; }
      timer = setTimeout(reload, 200);
    };
    ctx.on(["machine."], wake);
    ctx.signal.addEventListener("abort", () => clearTimeout(timer), { once: true });
    ctx.on(["org.", "team.", "member.", "project.", "repo."], () => ctx.refresh());
    // Spend re-aggregates every usage row, so it is read on a 60 s tick, never per event. The tick reads /usage alone:
    // machines stay on the hub's events, so an idle Overview asks for one request a minute, not two. A hidden tab reads
    // no spend: the first tick it runs in view reads it.
    const spend = () => {
      if (document.hidden) return;
      const n = ++seq;
      read(API.usage(ctx.org.id)).then(usageRows, () => false).then(rows => landed(n, null, rows)).catch(() => {});
    };
    // A stream reconnect must reread the hub, but tearing down the overview
    // would close a find dialog mid-keystroke and reset the user's filters.
    if (page) ctx.reread(() => { wake(); spend(); return true; });
    ctx.every(60000, spend);
    // The "4 s ago" texts age on the 15 s tick; it redraws what the page has and asks the hub for nothing.
    ctx.every(15000, () => {
      if (!Array.isArray(last) || document.hidden) return;
      if (orgMode) drawGlance(last);
      else page.tick();
    });
  }

  function orgTree(name, org, teams, projects) {
    // A big org opens folded to its teams and projects: past ~80 rows an all-open tree is a wall to scroll through.
    const rows = teams.reduce((n, t) => n + 1 + (t.members || []).length, 0) +
                 projects.reduce((n, p) => n + 1 + (p.repos || []).length, 0);
    const folded = kind => rows > 80 && (kind === "team" || kind === "project");
    const item = (kind, id, label, ico, meta, kids) => {
      const li = h("li", { role: "treeitem", tabindex: "-1", dataset: { kind, id: id || "" },
                           class: kids && kids.length ? null : "leaf",
                           "aria-expanded": kids && kids.length ? String(!folded(kind)) : null },
        h("div", { class: "row" }, h("span", { class: "tw" }, icon("i-chev")), icon(ico, "ic"),
          h("span", { class: "label", text: label }), meta && meta.length ? h("span", { class: "meta" }, meta) : null),
        kids && kids.length ? h("ul", { role: "group" }, kids) : null);
      return li;
    };
    const badge = (text, cls) => h("span", { class: "badge" + (cls ? " " + cls : ""), text, title: text });  // a long branch is cut with …
    const teamItems = teams.map(t => item("team", t.id, t.name, "i-team",
      [`${(t.members || []).length} ${plural((t.members || []).length, "member", "members")}`],
      (t.members || []).map(m => item("member", m.id, m.name, "i-member", [badge(m.role || "member", "r-" + (m.role || "member"))]))));
    // T-10617: a project shows the caller's own role on it, and under it who holds which role (the roles given on the
    // project; everyone else holds the default of their org role). The role says who can file, approve, merge, deploy
    // and change settings: its badge's title lists them.
    const can = { viewer: "read only", developer: "file", reviewer: "file, approve", maintainer: "file, approve, merge, deploy",
                  owner: "file, approve, merge, deploy, change settings" };
    const roleBadge = (role, who) => h("span", { class: "badge r-" + role, text: role, title: `${who}: ${can[role] || role}` });
    const projectItems = projects.map(p => item("project", p.id, p.name, "i-project",
      [`${(p.repos || []).length} ${plural((p.repos || []).length, "repo", "repos")}`,
       p.role ? roleBadge(p.role, "you can") : null].filter(Boolean),
      [...(p.roles || []).map(r => item("member", r.member, r.name, "i-member", [roleBadge(r.role, r.name + " can")])),
       ...(p.repos || []).map(r => item("repo", r.id, r.name, "i-repo",
         [r.url ? h("span", { class: "url", text: r.url, title: r.url }) : null, r.default_branch ? badge(r.default_branch) : null].filter(Boolean)))]));
    const top = item("org", org.id, name, "i-org", [badge(org.role || "member", "r-" + (org.role || "member"))], [
      item("group", "teams", "Teams", "i-group", [], teamItems),
      item("group", "projects", "Projects", "i-group", [], projectItems),
    ]);
    const tree = h("ul", { class: "tree", id: "org-tree", role: "tree", "aria-label": `${name}: teams and projects` }, top);
    top.tabIndex = 0;
    top.setAttribute("aria-selected", "true");
    tree.addEventListener("keydown", treeKeys);
    tree.addEventListener("click", e => {
      const it = e.target.closest("[role=treeitem]");
      if (!it || !tree.contains(it)) return;
      focusItem(tree, it);
      if (e.target.closest(".row") && it.hasAttribute("aria-expanded")) toggle(it);
    });
    return tree;
  }

  function visibleItems(tree) {
    return [...tree.querySelectorAll("[role=treeitem]")].filter(it => !it.parentElement.closest("[aria-expanded=false]"));
  }

  function focusItem(tree, it) {
    tree.querySelectorAll("[role=treeitem]").forEach(x => {
      x.tabIndex = x === it ? 0 : -1;
      x.setAttribute("aria-selected", x === it ? "true" : "false");
    });
    it.focus();
  }

  function toggle(it, open) {
    const now = it.getAttribute("aria-expanded") === "true";
    it.setAttribute("aria-expanded", String(open === undefined ? !now : open));
  }

  function treeKeys(e) {
    const tree = e.currentTarget, it = e.target.closest("[role=treeitem]");
    if (!it) return;
    const list = visibleItems(tree), i = list.indexOf(it), kids = it.hasAttribute("aria-expanded");
    const open = it.getAttribute("aria-expanded") === "true";
    let next = null;
    switch (e.key) {
      case "ArrowDown": next = list[i + 1]; break;
      case "ArrowUp": next = list[i - 1]; break;
      case "Home": next = list[0]; break;
      case "End": next = list[list.length - 1]; break;
      case "ArrowRight":
        if (kids && !open) toggle(it, true);
        else if (kids) next = it.querySelector("[role=treeitem]");
        break;
      case "ArrowLeft":
        if (kids && open) toggle(it, false);
        else next = it.parentElement.closest("[role=treeitem]");
        break;
      case "Enter": case " ":
        if (kids) toggle(it);
        break;
      default: return;
    }
    e.preventDefault();
    if (next) focusItem(tree, next);
  }

  /* ---- machines ---- */
  let filter = "all";

  async function renderMachines(el, ctx) {
    el.append(skeleton(5));
    const bar = h("div", { class: "bar" });
    const panel = h("div", { class: "panel" });
    const said = h("p", { class: "m-said", role: "status" }), once = h("div", { class: "m-once" });
    const may = ctx.scopes.includes("tokens:admin");  // the scope the hub asks for: nobody else sees a button it would refuse
    let list = [], seen = new Map(), changed = new Set();

    // A machine's token is ended or replaced here (T-11170). A new one is shown once: the hub keeps no more than its hash.
    let posting = 0;
    const post = (m, verb, failed, then) => async () => {
      said.textContent = "";
      posting++;
      try {
        await then(await ctx.api(`${API.machines(ctx.org.id)}/${encodeURIComponent(m.id)}/${verb}`, { method: "POST", body: {} }));
      } catch (err) {
        if (!ctx.signal.aborted) said.textContent = `${failed} ${m.name}: ${(err && err.message) || err}`;
      } finally {
        posting--;
      }
    };
    const showToken = (m, token) => {
      once.replaceChildren(h("h3", { text: `New token of ${m.name}, shown this once` }), h("code", { class: "m-token", text: token }),
        h("p", {}, "On that machine, put it in the ", h("code", { text: "token" }), " field of ", h("code", { text: "factory-agent.json" }),
          " in Sampo's state folder, then run ", h("code", { text: "systemctl --user restart sampo-factory-agent" }), "."),
        h("button", { type: "button", class: "btn", dataset: { done: "" }, onclick: () => once.replaceChildren() }, "Done"));
      once.scrollIntoView({ block: "nearest" });
    };
    const manage = m => {
      const button = (act, label, title, what, go) => h("button", { type: "button", class: "btn", dataset: { act: `${act}:${m.id}` },
        "aria-label": `${label}: ${m.name}`, onclick: () => window.SampoFactory.kit.ask(el, act, title,
          [["Machine", m.name], ["Id", m.id], ["What happens", what]], label, go) }, label);
      return h("div", { class: "m-acts" },
        button("renew", "Renew token", "Renew this machine's token?",
          "its present token stops at once, and it reports again when the new one is in place there",
          post(m, "rotate", "Could not renew the token of", r => showToken(m, r.token))),
        button("revoke", "Revoke", "Revoke this machine?",
          "its token stops at once and it leaves this list; it comes back only with a new enrollment token",
          post(m, "revoke", "Could not revoke", () => { said.textContent = `${m.name} is revoked.`; return load(); })));
    };

    const draw = () => {
      const on = online(list);
      const seg = (id, label, n) => h("button", { type: "button", "aria-pressed": String(filter === id), dataset: { filter: id },
        onclick: () => { filter = id; draw(); } }, label, h("b", { text: String(n) }));
      keepFocus(bar, "data-filter", () => bar.replaceChildren(h("div", { class: "seg", role: "group", "aria-label": "Show" },
        seg("all", "All", list.length), seg("online", "Online", on), seg("offline", "Offline", list.length - on)),
        h("span", { class: "aside", text: ["A machine silent for 90 s reads offline.", cutNote(list)].filter(Boolean).join(" ") })));
      const shown = list.filter(m => filter === "all" || (filter === "online") === !!m.online);
      const rows = shown.map((m, i) => {
        const row = machineRow(m, i, changed.has(m.id));
        if (may) row.append(manage(m));
        return row;
      });
      const body = !list.length
        ? h("div", { class: "state", id: "machines-list" }, h("h3", { text: "No machine has enrolled yet" }),
            h("p", {}, "On each machine, run ", h("code", { text: "sampo factory agent" }),
              " with an enrollment token from an owner; it shows here once it reports."))
        : !shown.length
          ? h("div", { class: "state", id: "machines-list" },
              h("p", { text: filter === "online" ? "No machine is online right now." : "Every machine is online." }))
          : h("ul", { class: "mlist", id: "machines-list", "aria-label": "Machines" }, rows);
      keepFocus(panel, "data-act", () => panel.replaceChildren(
        h("div", { class: "mhead", "aria-hidden": "true" }, h("span", { text: "Machine" }), h("span", { text: "System" }),
          h("span", { text: "Sessions" }), h("span", { text: "Lanes" }), h("span", { text: "Tasks" }), h("span", { class: "m-seen", text: "Last report" })),
        body));
      ctx.count("machines", `${on}/${list.length}`);
      changed = new Set();
    };

    const load = async () => {
      list = (await everyMachine(ctx.api, API.machines(ctx.org.id))).sort((a, b) => (b.online - a.online) || String(a.name).localeCompare(b.name));
      ctx.reports(list);
      for (const m of list) {
        const was = seen.get(m.id);
        if (was !== undefined && was !== !!m.online) {
          changed.add(m.id);
          announce(`${m.name} went ${m.online ? "online" : "offline"}`);
        }
        seen.set(m.id, !!m.online);
      }
      draw();
    };

    await load();
    el.replaceChildren(stagger(bar, 0), said, once, stagger(panel, 1));
    // After a lost stream only the list is read again while a token is on its way or shown, an answer stands or a question
    // is open: drawn anew, the page would lose a token that the hub cannot show a second time.
    ctx.reread(() => !!(posting || once.firstChild || said.textContent || el.querySelector("dialog")) && (load().catch(() => {}), true));
    let pending = 0;
    ctx.on("machine.", () => {
      clearTimeout(pending);
      pending = setTimeout(() => load().catch(() => {}), 150);
    });
    ctx.every(15000, () => panel.querySelectorAll("[data-ago]").forEach(t => { t.textContent = ago(t.dataset.ago); }));
  }

  // a day's spend with money that nobody knows for certain in it: a run that told no cost counts at what the caps assume for it
  function assumedNote(d) {
    const P = window.SampoPages, line = P.fmt.assumed(P.dayMoney(d));  // the same words as under the Overview's looks
    return line ? h("span", { class: "m-assumed", text: line }) : null;
  }

  // what of the machine's last report the hub did not take (report.py): a field or row it does not know, or one out of its range
  function droppedNote(d) {
    const n = d && typeof d === "object" ? [[d.fields, "field"], [d.rows, "row"]].filter(x => size(x[0]) > 0) : [];
    if (!n.length) return null;
    const names = (Array.isArray(d.names) ? d.names : []).filter(x => typeof x === "string").join(", ");
    return h("span", { class: "m-dropped", title: names || null,
      text: n.map(([k, w]) => `${k} ${plural(k, w, w + "s")}`).join(" and ") + " of its report left out" + (names ? `: ${names}` : "") });
  }

  function machineRow(m, i, flash) {
    const tasks = m.tasks || {}, sessions = size(m.sessions), lanes = size(m.lanes);
    const cell = (cls, label, ...value) => h("div", { class: "m-cell " + cls }, h("span", { class: "k", text: label }), " ",
                                               h("span", { class: "v" }, ...value));
    const st = m.online ? "online" : "offline";
    const row = h("li", { class: `mrow st-${st}` + (flash ? " changed" : ""), dataset: { machine: m.id, state: st } },
      h("div", { class: "m-id" }, h("span", { class: "st" }, icon("i-machine"), h("span", { class: "stb", "aria-hidden": "true" })),
        h("div", { class: "m-who" }, h("span", { class: "m-name", text: m.name, title: m.name }),
          h("span", { class: "m-state", text: m.online ? "Online" : "Offline" }), droppedNote(m.dropped), assumedNote(m.spend_day))),
      cell("m-sys", "System", word(m.os) || "unknown", word(m.version) ? h("small", { text: `sampo ${word(m.version)}` }) : null),
      cell("m-num m-sessions", "Sessions", ...count(sessions, "session", "sessions")),
      cell("m-num m-lanes", "Lanes", ...count(lanes, "lane", "lanes")),
      h("div", { class: "m-cell m-tasks" }, h("span", { class: "k", text: "Tasks" }), " ",
        h("span", { class: "q" }, h("b", { text: String(size(tasks.queued)) }), " queued"), " ",
        h("span", { class: "a" }, h("b", { text: String(size(tasks.active)) }), " active"), " ",
        h("span", { class: "d" }, h("b", { text: String(size(tasks.done_today ?? tasks.done)) }), " done")),
      h("div", { class: "m-cell m-seen" }, h("span", { class: "k", text: "Last report" }), " ",
        h("time", { datetime: m.last_report_at || null, dataset: { ago: m.last_report_at || "" }, text: ago(m.last_report_at) })));
    return stagger(row, i);
  }

  registerView("org", { title: "Overview", icon: "i-overview", order: 0, render: (el, ctx) => renderFleet(el, ctx, "overview"),
                        sub: "Lanes, trains and spend across the machines reporting in." });
  registerView("organization", { title: "Organization", icon: "i-team", order: 1, render: (el, ctx) => renderFleet(el, ctx, "organization"),
                                 sub: "Teams, members, projects and repos, and the machines reporting in." });
  registerView("machines", { title: "Machines", icon: "i-machine", order: 10, render: renderMachines,
                             sub: "Each machine's agent reports its sessions, lanes and tasks." });

  /* the views views.js registers in window.SampoFactory.views (T-10518) join the nav through this same contract: their
     render(ctx) gets the element, the org id, the shell's api (method, path, body) and its event subscriptions */
  const VIEW_ICONS = { members: "i-member", projects: "i-project", pipeline: "i-pulse", sessions: "i-machine",
    floor: "i-floor", tasks: "i-check", queue: "i-queue", tree: "i-repo", changes: "i-changes", lanes: "i-lanes",
    trains: "i-train", claims: "i-member", costs: "i-cost", deployments: "i-out", providers: "i-key", panels: "i-overview" };
  for (const v of Object.values((window.SampoFactory && window.SampoFactory.views) || {})) {
    registerView(v.id, {
      title: v.title, order: v.order, icon: VIEW_ICONS[v.id] || "i-view", sub: "",
      render(el, ctx) {
        const stop = v.render({
          el, org: ctx.org.id,
          api: (method, path, body) => ctx.api(path, { method, body }),
          on: ctx.on, scopes: ctx.scopes, reports: ctx.reports,
        });
        if (stop && stop.reread) ctx.reread(stop.reread);
        ctx.signal.addEventListener("abort", () => { if (typeof stop === "function") stop(); }, { once: true });
      },
    });
  }

  window.Factory = Object.freeze({
    view: registerView,
    api: (path, opts) => request(path, opts),
  });

  /* ---- start ---- */
  async function boot() {
    applyScheme();
    setupFinder();
    if (window.fx) window.fx.light(document);  // the forge light follows focus over every .fx-panel (design/motion.js)
    $("signin-form").addEventListener("submit", onSignin);
    $("token").addEventListener("input", () => { if (!$("signin-error").hidden) signinError(""); });
    $("token-show").addEventListener("click", e => {
      const input = $("token"), btn = e.currentTarget, shown = input.type === "password";
      input.type = shown ? "text" : "password";
      btn.setAttribute("aria-pressed", String(shown));
      btn.setAttribute("aria-label", shown ? "Hide the token" : "Show the token");
    });
    $("signout").addEventListener("click", signOut);
    $("scheme-btn").addEventListener("click", () => {
      const next = root.dataset.scheme === "dark" ? "light" : "dark";
      try {
        localStorage.setItem(SCHEME_KEY, next);
      } catch (e) {
        // not kept: the pick lasts for this page
      }
      root.dataset.scheme = next;
      applyScheme();
    });
    $("org-pick").addEventListener("change", e => { location.hash = href(e.target.value, state.view || "org"); });
    window.addEventListener("hashchange", () => route(true));
    setLink("off");
    let active = false;
    try {
      const s = await request(API.session(), { signal: within(8000) });
      active = !!(s && s.active);
    } catch (e) {
      active = false;  // no hub session (or no swap on this hub): sign in with a token
    }
    if (active) {
      try {
        state.me = await request(API.me(), { signal: within(8000) });
        enterApp(false);
        return;
      } catch (e) {
        state.me = null;
      }
    }
    showSignin("");
  }

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", boot, { once: true });
  else boot();
})();
