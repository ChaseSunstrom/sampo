"""T-10518 (c13 of T-6407): the Factory page's views, sessions, tasks, lanes, trains, costs, deployments and providers,
in plugin/web/factory/views.js with the chart kit in charts.js. The shell (factory.js, c12) is built beside them, so the
views are hosted here by a stand-in shell under the live page's strict CSP, against a stand-in API that answers with
real-shaped rows (a machine report's sessions, lanes and task counts, usage rollups, deployments with their
environments, providers). Each view renders at 1280 and 390 wide in dark and light with no console error, no sideways
scroll and no text under 11px; a deployment starts and rolls back, and a provider is added and probed, from the page,
its key never shown again."""
import copy
import json
import os
import re
import secrets
import threading
import time
import unittest
import unittest.mock
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, unquote, urlparse

from helpers import PLUGIN, busy_factor, headless_chrome

RUN_READS = ["plugin/web/factory/", "plugin/web/live/", "plugin/lib/sampo/shot.py"]
WEB = os.path.join(PLUGIN, "web", "factory")
LIVE = os.path.join(PLUGIN, "web", "live")
VIEWS = ("members", "projects", "pipeline", "sessions", "floor", "tasks", "queue", "tree", "changes", "lanes", "trains", "claims", "costs", "deployments", "providers", "panels")
# T-10618: what a change page reads beyond the tree: one commit's recorded diff and the notes on the lanes (the hub's change route)
DIFF = ("diff --git a/lib/api.py b/lib/api.py\n--- a/lib/api.py\n+++ b/lib/api.py\n@@ -1,4 +1,5 @@\n import json\n-def route(x):  # old\n"
        "-    return x\n+def route(x, y):  # new\n+    s = \"a b\"\n+    return x + 3\n \n"
        "diff --git a/web/page.js b/web/page.js\n--- a/web/page.js\n+++ b/web/page.js\n@@ -2 +2 @@\n-const a = 1;\n+const a = 2; // two\n")
CHANGE_EXTRA = [
    {"ts": "2026-12-01T09:41:00Z", "kind": "lane.note", "lane": "api-1", "note": "test", "text": "test_api green", "result": "pass"},
    {"ts": "2026-12-01T09:42:00Z", "kind": "lane.note", "lane": "api-1", "note": "finding", "text": "name the helper", "result": "open"},
    {"ts": "2026-12-01T09:43:00Z", "kind": "lane.note", "lane": "api-1", "note": "evidence", "text": "run 4, exit 0", "result": "pass"}]
SIZES = ((1280, 900), (390, 844))
SCHEMES = ("dark", "light")
TYPES = {".css": "text/css; charset=utf-8", ".js": "text/javascript; charset=utf-8", ".woff2": "font/woff2",
         ".svg": "image/svg+xml"}
TOKEN = "test-" + secrets.token_hex(8)
KEY = "fake-provider-key-" + "Zq7" * 10  # a stand-in provider key the page is given once and must never show again


def src(name):
    with open(os.path.join(WEB, name), encoding="utf-8") as f:
        return f.read()


# The org's recorded lane events (what the hub folds into the work tree, T-10619): two tasks, a landed lane with commits and a
# train whose gates passed, a lane still working, and a lane on a train that failed a gate.
PEOPLE = [{"id": "u-ada", "name": "Ada Park", "role": "owner"}, {"id": "u-ravi", "name": "Ravi Menon", "role": "member"}]
PROJECTS = [{"id": "web", "name": "web", "role": "owner", "repos": [{"id": "r-web", "name": "site", "url": "https://git.example.test/acme/site.git"}],
             "roles": [{"member": "u-ravi", "name": "Ravi Menon", "role": "reviewer"}]}]
TEAMS = [{"id": "t-shop", "name": "Shop", "members": [PEOPLE[0]]}]
TREE_EVENTS = [
    {"ts": "2026-12-01T09:00:00Z", "kind": "lane.new", "lane": "api-1", "task": "T-2001", "project": "api", "machine": "studio", "stage": "plan"},
    {"ts": "2026-12-01T09:05:00Z", "kind": "lane.stage", "lane": "api-1", "stage": "build"},
    {"ts": "2026-12-01T09:20:00Z", "kind": "lane.commit", "lane": "api-1", "sha": "a1b2c3d", "subject": "T-2001: the route"},
    {"ts": "2026-12-01T09:40:00Z", "kind": "lane.commit", "lane": "api-1", "sha": "e4f5a6b", "subject": "T-2001: its tests"},
    {"ts": "2026-12-01T09:45:00Z", "kind": "lane.new", "lane": "web-1", "task": "T-2002", "project": "web", "machine": "build-1", "stage": "build"},
    {"ts": "2026-12-01T10:00:00Z", "kind": "lane.stage", "lane": "api-1", "stage": "train", "train": "tr-77"},
    {"ts": "2026-12-01T10:05:00Z", "kind": "train.gate", "train": "tr-77", "gate": "tests", "result": "pass"},
    {"ts": "2026-12-01T10:10:00Z", "kind": "lane.land", "lane": "api-1"},
    {"ts": "2026-12-01T10:30:00Z", "kind": "lane.new", "lane": "web-2", "task": "T-2002", "project": "web", "machine": "build-1", "stage": "train"},
    {"ts": "2026-12-01T10:31:00Z", "kind": "lane.stage", "lane": "web-2", "stage": "train", "train": "tr-78"},
    {"ts": "2026-12-01T10:35:00Z", "kind": "train.gate", "train": "tr-78", "gate": "tests", "result": "fail"}]


def fixture(now):
    """One org's data, shaped as the hub's routes answer: machines (c5: Machines.list, each with its last report's
    sessions, lanes and task counts; a lane in a train names it), usage rollups (c11: by project, provider and
    account), environments and deployments (c8), providers (c10: no key in any answer)."""
    ago = lambda s: now - s
    iso = lambda s: time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(now - s))
    tr42 = {"id": "tr-0042", "state": "running", "round": 2, "started": ago(540), "gates": {"done": 7, "total": 12}}
    tr41 = {"id": "tr-0041", "state": "red", "round": 1, "started": ago(3600), "gates": {"done": 12, "total": 12}}
    machines = [
        {"id": "m3k2p9x7q4ra", "name": "studio", "state": "online", "last_report_at": iso(8),
         "sessions": [
             {"id": "c7d41a90", "project": "shop", "task": "T-218", "model": "claude-opus-5-5", "context_pct": 42,
              "seen": iso(20)},
             {"id": "9b1d0a77", "project": "shop", "task": "T-215", "model": "claude-sonnet-5-5",
              "context_pct": 81, "seen": iso(65)},
             {"id": "ab12cd34", "project": "tools", "task": None, "model": None, "context_pct": None, "seen": iso(900)}],
         "lanes": [
             {"task": "T-218", "title": "Search box on the catalogue page: matches as you type, and arrow keys",
              "project": "shop", "stage": "building", "step": 1, "steps": 3, "model": "opus",
              "branch": "lane/T-218", "started": ago(1200), "train": None},
             {"task": "T-211", "title": "Gift notes on an order: what the packer sees and the receipt hides",
              "project": "shop", "stage": "in train", "step": 3, "steps": 3, "model": "sonnet",
              "branch": "lane/T-211", "started": ago(5400), "train": tr42},
             {"task": "T-212", "title": "Opening hours that the shop can edit in the web page",
              "project": "shop", "stage": "in train", "step": 3, "steps": 3, "model": "haiku",
              "branch": "lane/T-212", "started": ago(4800), "train": tr42}],
         "tasks": {"active": 2, "queued": 14, "blocked": 1, "done_today": 9}, "usage": []},
        {"id": "m7w4c2d9h1sx", "name": "build-4", "state": "online", "last_report_at": iso(3),
         "sessions": [{"id": "5a5a5a5a", "project": "orbit", "task": "T-193", "model": "claude-haiku-5-5",
                       "context_pct": 12, "seen": iso(5)}],
         "lanes": [
             {"task": "T-193", "title": "A refund of zero is no refund", "project": "orbit", "stage": "review",
              "step": 2, "steps": 2, "model": "haiku", "branch": "lane/T-193", "started": ago(700), "train": None},
             {"task": "T-188", "title": "Product images in the size shown", "project": "orbit", "stage": "in train",
              "step": 2, "steps": 2, "model": "sonnet", "branch": "lane/T-188", "started": ago(7200),
              "train": tr41},
             # T-12776: a ready lane no builder has taken (a real hub's: no model, last changed weeks ago)
             {"task": "T-240", "title": "A planned lane waiting for a builder", "project": "orbit", "stage": "ready",
              "step": 0, "steps": 2, "model": "not briefed", "branch": "lane/T-240", "started": ago(3600 * 1271),
              "train": None}],
         "asks": [{"id": "a1", "text": "Sampo, orbit: ask a1: lane land waits at the land stage."},
                  {"id": "absent", "note": True, "text": "Sampo: the stages that ask are paused."}],
         # T-12452: the next tasks this machine's builders take, in run order
         "queue": [{"id": "T-241", "title": "A weekly summary for the owner of the shop", "type": "FEATURE", "tier": "M",
                    "status": "planned", "step": "0/3", "stage": "ready", "project": "shop"},
                   {"id": "T-242", "title": "The clock is an hour late after the change", "type": "FIX", "tier": "S",
                    "status": "queued", "step": "0/1", "stage": "queued", "project": "shop"}],
         "tasks": {"active": 1, "queued": 3, "blocked": 0, "done_today": 4}, "usage": []},
        {"id": "m2n8b5v3k6tz", "name": "build-3", "state": "offline", "last_report_at": iso(5400),
         "sessions": [], "lanes": [], "tasks": {"active": 0, "queued": 2}, "usage": []}]
    usage = [
        {"project": "web", "provider": "anthropic", "account": "work", "cost_usd": 12.4, "tokens_in": 1840000,
         "tokens_out": 212000},
        {"project": "web", "provider": "openrouter", "account": None, "cost_usd": 3.15, "tokens_in": 410000,
         "tokens_out": 52000},
        {"project": "api", "provider": "anthropic", "account": "home", "cost_usd": 6.05, "tokens_in": 902000,
         "tokens_out": 98000},
        {"project": "api", "provider": "ollama", "account": None, "cost_usd": 0.0, "tokens_in": 3100000,
         "tokens_out": 640000},
        {"project": "shop", "provider": "anthropic", "account": "work", "cost_usd": 41.8, "tokens_in": 9900000,
         "tokens_out": 1230000}]
    envs = [{"project": "web", "name": "staging", "target_kind": "docker", "target_ref": "web-staging"},
            {"project": "web", "name": "production", "target_kind": "compose", "target_ref": "/srv/web/compose.yml"},
            {"project": "api", "name": "production", "target_kind": "systemd", "target_ref": "api.service"}]
    deps = [
        {"id": "dep4q2w7e9r1", "project": "web", "env": "production", "ref": "v1.3.9", "status": "rolled_back",
         "gate": "green", "log": "built web:v1.3.9\nlive\nrolled back to v1.3.8", "at": iso(86400)},
        {"id": "dep8t5y2u6i3", "project": "web", "env": "production", "ref": "v1.4.0", "status": "live",
         "gate": "green", "log": "built web:v1.4.0\ncompose up -d\nlive", "at": iso(7200)},
        {"id": "dep1o9p3a5s7", "project": "web", "env": "staging", "ref": "v1.4.1", "status": "building",
         "gate": "green", "log": "building web:v1.4.1", "at": iso(300)},
        {"id": "dep6d2f8g4h0", "project": "api", "env": "production", "ref": "v2.0.1", "status": "failed",
         "gate": "red: test_api.Orders", "log": "gate red: test_api.Orders", "at": iso(3600)}]
    providers = [
        {"id": "pvanth00w0rk", "org_id": "acme", "kind": "anthropic", "name": "anthropic-work", "base_url": None,
         "created_at": iso(604800)},
        {"id": "pvol1ama0loc", "org_id": "acme", "kind": "ollama", "name": "local-ollama",
         "base_url": "http://127.0.0.1:11434", "created_at": iso(86400)},
        {"id": "pvl1te11m0px", "org_id": "acme", "kind": "litellm", "name": "litellm-proxy",
         "base_url": "http://gateway.example.test:4000", "created_at": iso(3600)}]
    return {"machines": machines, "usage": usage, "orders": [], "members": [dict(m) for m in PEOPLE], "org_projects": copy.deepcopy(PROJECTS), "org_teams": copy.deepcopy(TEAMS), "environments": envs, "deployments": deps, "providers": providers,
            "panels": [  # T-3740: one drawn, one whose source is gone
                {"name": "queue-age", "title": "Queue age", "project": "api", "every": 5, "errors": [],
                 "svg": {s: '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 320 120"><rect width="320" height="120" fill="%s"/>'
                            '</svg>' % c for s, c in (("dark", "#123456"), ("light", "#abcdef"))}},
                {"name": "disk", "title": "Disk", "project": "", "every": 60, "errors": ["disk.json: no such file"], "svg": None}],
            "tree_events": TREE_EVENTS,
            "claims": [{"id": "p-api", "name": "api", "error": None, "claims": [
                {"key": "T-2001", "machine": "m1", "name": "studio", "session": "s-91", "at": iso(600),
                 "until": iso(-3600), "expired": False},
                {"key": "T-1990", "machine": "m2", "name": "build-1", "session": None, "at": iso(90000),
                 "until": iso(3600), "expired": True}]},
                {"id": "p-docs", "name": "docs", "error": "the claims remote can't be reached", "claims": []}]}


def pick_look(look):  # the page's one switcher (looks.js): set the select and fire its change, as a viewer does
    return ("(function(){var s=document.getElementById('look-pick'); s.value=%s; s.dispatchEvent(new Event('change'));})()"
            % json.dumps(look))


HOST_HTML = """<!doctype html><html lang="en" data-theme="modern"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Factory views (stand-in shell)</title>
<link rel="stylesheet" href="/live/live.css" nonce="{n}">
<style nonce="{n}">#nav{overflow-x:auto}</style>
<script src="/factory/looks.js" nonce="{n}"></script><script src="/factory/charts.js" nonce="{n}"></script><script src="/factory/views.js" nonce="{n}"></script><script src="/factory/hero.js" nonce="{n}"></script><script src="/factory/floor-looks.js" nonce="{n}"></script>
</head>
<body><select id="look-pick" aria-label="Look"><option value="glass">glass</option><option value="signal-board">signal-board</option><option value="manifest-plate">manifest-plate</option><option value="night-floor">night-floor</option><option value="current">current</option><option value="orrery">orrery</option><option value="flow">flow</option><option value="pneumatic">pneumatic</option><option value="braid">braid</option></select><nav id="nav" aria-label="Views"></nav><h1 id="title"></h1><div id="view"></div><script src="/host.js" nonce="{n}"></script></body></html>"""

# The stand-in shell: what factory.js (c12) does with the view table, and no more. It calls the API with the bearer
# token, turns the error shape into a thrown Error with status and code, and keeps an event bus the test drives.
HOST_JS = """(() => { "use strict";
  const org = new URLSearchParams(location.search).get("org") || "acme", el = document.getElementById("view");
  const table = () => (window.SampoFactory && window.SampoFactory.views) || {};
  const host = window.__host = {scopes: ["orgs:read", "tokens:admin", "deploy:run", "orgs:write", "projects:write"], renders: 0, cleanups: 0, calls: []}, subs = {};
  function api(method, path, body) {
    host.calls.push(method + " " + path);
    return fetch(path, {method, headers: {"Authorization": "Bearer %s", "Content-Type": "application/json"},
                        body: body == null ? undefined : JSON.stringify(body)})
      .then(r => r.json().then(j => { if (r.ok) return j; const e = new Error((j.error || {}).message || ("HTTP " + r.status));
        e.status = r.status; e.code = (j.error || {}).code; throw e; }));
  }
  function on(type, fn) { (subs[type] = subs[type] || []).push(fn); return () => { subs[type] = subs[type].filter(f => f !== fn); }; }
  window.__emit = (type, data) => (subs[type] || []).slice().forEach(f => f(data));
  window.__subs = () => Object.fromEntries(Object.entries(subs).map(([k, v]) => [k, v.length]));
  let cleanup = null;
  function show() {
    const views = table(), id = location.hash.slice(1).split("?")[0] || "sessions", v = views[id];
    if (cleanup) { cleanup(); host.cleanups++; cleanup = null; }
    el.replaceChildren(); el.dataset.view = id; delete el.dataset.state;
    if (!v) return;
    document.getElementById("title").textContent = v.title;  // the shell's page heading names the view
    const out = v.render({el, org, api, on, scopes: host.scopes});
    cleanup = typeof out === "function" ? out : null;
    host.reread = out && out.reread;  // the shell asks this after a lost stream; false: it draws the view anew
    host.renders++;
  }
  function nav() {
    const n = document.getElementById("nav");
    n.replaceChildren(...Object.values(table()).sort((a, b) => a.order - b.order).map(v => {
      const a = document.createElement("a"); a.href = "#" + v.id; a.textContent = v.title; return a; }));
  }
  document.addEventListener("sampo-factory:views", () => { nav(); show(); });
  addEventListener("hashchange", show);
  nav(); show();
})();""" % TOKEN

# Before any page script: CSP violations and uncaught rejections, which the console may not name as errors.
INIT = """(() => { window.__csp = []; window.__rejects = [];
  document.addEventListener("securitypolicyviolation", e => window.__csp.push(e.violatedDirective + " " + (e.blockedURI || "") + " " + (e.sourceFile || "") + ":" + e.lineNumber));
  window.addEventListener("unhandledrejection", e => window.__rejects.push(String(e.reason && e.reason.message || e.reason)));
})()"""

PROBE = """(() => { const el = document.getElementById("view"), q = s => Array.from(el.querySelectorAll(s));
  const lum = c => { const m = /rgba?\\(([\\d.]+),\\s*([\\d.]+),\\s*([\\d.]+)/.exec(c || ""); if (!m) return -1;
    const f = v => { v = v / 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); };
    return 0.2126 * f(+m[1]) + 0.7152 * f(+m[2]) + 0.0722 * f(+m[3]); };
  const small = [], seen = new Set(), w = document.createTreeWalker(el, NodeFilter.SHOW_TEXT);
  for (let x = w.nextNode(); x; x = w.nextNode()) { const s = x.nodeValue.trim(), p = x.parentElement; if (!s || !p) continue;
    if (p.closest(".vh") || !p.checkVisibility({checkOpacity: true, checkVisibilityCSS: true})) continue;
    let px = parseFloat(getComputedStyle(p).fontSize);
    if (p instanceof SVGElement && p.getScreenCTM) { const m = p.getScreenCTM(); if (m) px *= Math.hypot(m.a, m.b); }
    const key = p.tagName.toLowerCase() + "." + (p.getAttribute("class") || "").split(" ")[0];
    if (px < 10.95 && !seen.has(key)) { seen.add(key); small.push(key + " " + px.toFixed(1) + "px " + s.slice(0, 24)); } }
  const named = e => (e.getAttribute("aria-label") || e.textContent || e.title || "").trim();
  const labelled = e => !!(e.labels && e.labels.length) || !!e.getAttribute("aria-label") || !!e.getAttribute("aria-labelledby");
  const outside = q("*").filter(e => { const b = e.getBoundingClientRect(); return b.width > 0 && (b.right > innerWidth + 1 || b.left < -1)
    && !e.closest("[data-scroll]"); }).slice(0, 5).map(e => e.tagName.toLowerCase() + "." + (e.getAttribute("class") || "") + " " + Math.round(e.getBoundingClientRect().right));
  const head = el.querySelector(".fv-sub");  // the count line under the page heading
  return {view: el.dataset.view || "", state: el.dataset.state || "", text: el.innerText,
    folded: q("details:not([open])").map(d => d.textContent).join(" "),  // innerText leaves a closed group out
    rows: Object.fromEntries(["session", "lane", "train", "member", "deployment", "provider", "account", "machine", "env"].map(k => [k, q("[data-" + k + "]").length])),
    counts: Object.fromEntries(q("[data-count]").map(e => [e.dataset.count, e.textContent.trim()])),
    total: ((el.querySelector("[data-total]") || {}).textContent || "").trim(),
    charts: q("svg[role=img]").map(s => ({label: s.getAttribute("aria-label") || "", bars: s.querySelectorAll(".ch-bar").length,
      w: Math.round(s.getBoundingClientRect().width), title: !!s.querySelector("title")})),
    bars: q("[role=progressbar]").map(b => [b.getAttribute("aria-valuenow"), b.getAttribute("aria-valuemax")]),
    rollbacks: q("button[data-rollback]").map(b => b.dataset.rollback), probes: q("button[data-probe]").length,
    alert: q("[role=alert]").map(e => e.textContent.trim()).filter(Boolean), status: q("[role=status]").map(e => e.textContent.trim()).filter(Boolean),
    tree: {nodes: q(".wt-n").map(e => e.dataset.kind + ":" + e.dataset.id), states: q(".wt-n").map(e => e.getAttribute("class")), edges: q(".wt-e").length, pulses: q(".wt-pulse").length,
      w: (q(".wt-svg")[0] || {getAttribute: () => null}).getAttribute("width"), where: ((q(".wt-where")[0] || {}).textContent || ""), note: ((q(".wt-note")[0] || {}).textContent || "")},
    floor: {look: ((q("[data-look-root]")[0] || {dataset: {}}).dataset || {}).lookRoot || "", beads: q(".lk-bead").length, tanks: q(".lk-tank").length,
      plateRows: q(".lk-plate-row").length, squares: q(".lk-sq").length, ledger: q(".lk-ledger li").length, title: q(".lk-title dd").map(e => e.textContent),
      checked: q("[role=radio][aria-checked=true]").map(b => b.dataset.look), radios: q("[role=radio]").map(b => b.dataset.look),
      tabbable: q("[role=radio]").filter(b => b.tabIndex === 0).length, roots: q("[data-look-root]").length, theme: ((q("[data-look-root]")[0] || {dataset: {}}).dataset || {}).theme || "",
      width: Math.round(((q(".lk-stage")[0] || document.body).getBoundingClientRect() || {}).width), core: ((q(".lk-core-t b")[0] || {}).textContent || ""),
      liquid: q(".lk-liquid").map(e => e.style.height), stored: (() => { try { return localStorage.getItem("sampo-factory-look"); } catch (e) { return "denied"; } })(), hash: location.hash},
    empty: q("[data-empty]").length, wide: document.documentElement.scrollWidth, vw: innerWidth, outside, small,
    unlabeled: q("input, select, textarea").filter(e => e.type !== "hidden" && !labelled(e)).map(e => e.name || e.id || e.type),
    nameless: q("button, a[href]").filter(b => !named(b)).length,
    ink: lum(getComputedStyle(head || el).color), paper: lum(getComputedStyle(document.body).backgroundColor),
    headed: ((document.getElementById("title") || {}).textContent || "").trim(), csp: window.__csp || [], rejects: window.__rejects || [],
    below: head ? Math.round(Math.min(...q("[data-session], [data-lane], [data-train], [data-deployment], [data-provider], [data-account], [data-machine], [data-queue-task], [data-panel], [data-claim], [data-member], [data-project], [data-pipe-machine], [data-empty], .wt-stage, svg[role=img]")
      .map(e => e.getBoundingClientRect().top)) - head.getBoundingClientRect().bottom) : null,
    html: document.documentElement.outerHTML, values: q("input, textarea, select").map(e => e.value).join("\\n"),
    host: window.__host || null, subs: window.__subs ? window.__subs() : {},
    table: window.SampoFactory && window.SampoFactory.views ? Object.values(window.SampoFactory.views).map(v =>
      ({id: v.id, title: v.title, order: v.order, render: typeof v.render, events: Array.isArray(v.events) ? v.events : null})) : null};
})()"""


class Stand(BaseHTTPRequestHandler):
    """The stand-in hub: the host page under the live page's CSP, the two view files, the live tokens, and the API."""

    def log_message(self, *a):
        pass

    def _send(self, code, body, ctype="application/json", csp=None):
        data = body if isinstance(body, bytes) else (json.dumps(body) if ctype == "application/json" else body).encode()
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        if ctype == "application/json":
            self.send_header("X-Sampo-Api", "1")
        if csp:
            self.send_header("Content-Security-Policy", csp)
        self.end_headers()
        self.wfile.write(data)

    def _error(self, code, kind, message):
        self._send(code, {"error": {"code": kind, "message": message}})

    def _file(self, folder, name):
        if not re.match(r"^[A-Za-z0-9_-][A-Za-z0-9._-]*$", name) or not os.path.isfile(os.path.join(folder, name)):
            return self._error(404, "not_found", name)
        with open(os.path.join(folder, name), "rb") as f:
            self._send(200, f.read(), TYPES.get(os.path.splitext(name)[1], "application/octet-stream"))

    def do_GET(self):
        self._route("GET")

    def do_POST(self):
        self._route("POST")

    def do_DELETE(self):
        self._route("DELETE")

    def do_PATCH(self):
        self._route("PATCH")

    def do_PUT(self):
        self._route("PUT")

    def _route(self, method):
        srv, url = self.server, urlparse(self.path)
        path = url.path
        if method == "GET" and path == "/":
            n = secrets.token_urlsafe(12)
            return self._send(200, HOST_HTML.replace("{n}", n), "text/html; charset=utf-8", csp=(
                f"default-src 'none'; script-src 'self' 'nonce-{n}'; style-src 'self' 'nonce-{n}'; img-src 'self' data:; "
                "font-src 'self'; connect-src 'self'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'"))
        if method == "GET" and path == "/host.js":
            return self._send(200, HOST_JS, TYPES[".js"])
        if method == "GET" and path == "/favicon.ico":
            return self._send(204, b"", "image/x-icon")
        if method == "GET" and path.startswith("/factory/"):
            return self._file(WEB, path[len("/factory/"):])
        if method == "GET" and path.startswith("/live/"):
            return self._file(LIVE, path[len("/live/"):])
        if not path.startswith("/api/v1/"):
            return self._error(404, "not_found", path)
        size = int(self.headers.get("Content-Length") or 0)
        body = json.loads(self.rfile.read(size) or b"null") if size else None
        with srv.lock:
            srv.log.append((method, path, body, self.headers.get("Authorization")))
        if self.headers.get("Authorization") != "Bearer " + TOKEN:
            return self._error(401, "token_missing", "a bearer token is required")
        t = re.match(r"^/api/v1/orgs/([^/]+)/tree(?:/(\d+))?$", path)
        if method == "GET" and t:  # the hub's tree route: the org's lane events folded, after the first n of them
            from sampo.factory import livemap
            stream = (srv.data.get(t.group(1)) or {}).get("tree_events", [])
            upto = len(stream) if t.group(2) is None else min(int(t.group(2)), len(stream))
            return self._send(200, {"tree": livemap.tree(livemap.at(stream, upto)), "total": len(stream), "upto": upto,
                                    "at": stream[upto - 1]["ts"] if upto else None})
        c = re.match(r"^/api/v1/orgs/([^/]+)/changes/([a-z]+)/([^/]+)$", path)
        if method == "GET" and c:  # the hub's change route: one change's page, with the diff the commit event recorded
            from sampo.factory import livemap
            stream = [dict(e, diff=DIFF) if e.get("sha") == "a1b2c3d" else e
                      for e in (srv.data.get(c.group(1)) or {}).get("tree_events", [])] + CHANGE_EXTRA
            page = livemap.change(stream, c.group(2), unquote(c.group(3)))
            if page and c.group(2) == "task":  # T-2740: the hub adds the runs the task's machines reported
                page["runs"] = [{"task": page["id"], "at": "2026-12-01T10:20:00Z", "state": "closed", "steps": 2, "fixes": 1, "refused": 3,
                                 "checks": 4, "passed": 4, "machine": "box-a"}]
            return self._send(200, {"change": page}) if page else self._error(404, "not_found", "no such change")
        o = re.match(r"^/api/v1/orgs/([^/]+)$", path)
        if method == "GET" and o:  # T-13537: the org's projects, whatever holds them (environments or deployments)
            if "registry" in srv.fail:
                return self._error(500, "internal", "registry unavailable")
            held = srv.data.get(o.group(1)) or {}
            rows = [*held.get("environments", []), *held.get("deployments", [])]
            own = held.get("org_projects", [])
            names = sorted({r["project"] for r in rows if r.get("project")} - {p[k] for p in own for k in ("id", "name")})
            return self._send(200, {"org": {"id": o.group(1), "name": o.group(1)}, "members": held.get("members", []), "teams": held.get("org_teams", []),
                                    "projects": own + [{"id": n, "name": n, "repos": [], "roles": [], "role": "owner"} for n in names]})
        part = re.match(r"^/api/v1/orgs/([^/]+)/(projects|teams)(?:/([^/]+)(?:/(repos|roles|members)(?:/([^/]+))?)?)?$", path)
        if part and method != "GET":  # T-6407: the Projects and teams page
            return self._org_part(method, srv.data[part.group(1)], *part.groups()[1:], body or {})
        who = re.match(r"^/api/v1/orgs/([^/]+)/(members|tokens)(?:/([^/]+))?$", path)
        if who and method != "GET":  # T-6407: the Members page
            people, mid = srv.data[who.group(1)]["members"], who.group(3)
            if who.group(2) == "tokens":
                return self._send(201, {"token": "new-sign-in-token", "member": body["member"], "scopes": [], "ttl": body["ttl"]})
            if method == "POST":
                people.append({"id": "u-new", **body})
                return self._send(201, people[-1])
            if method == "PATCH" and mid == "u-ada":
                return self._error(409, "last_owner", "an org keeps at least one owner")
            for m in people:
                if m["id"] == mid and method == "PATCH":
                    m["role"] = body["role"]
            if method == "DELETE":
                people[:] = [m for m in people if m["id"] != mid]
            return self._send(200, {"id": mid})
        m = re.match(r"^/api/v1/orgs/([^/]+)/([a-z]+)(?:/([^/]+)/([a-z]+))?$", path)
        if not m:
            return self._error(404, "not_found", path)
        org, kind, rid, verb = m.groups()
        for key, secs in srv.delay.items():
            if kind == key:
                time.sleep(secs)
        if kind in srv.fail:
            return self._error(500, "internal", "the stand-in failed " + kind + " on purpose")
        if kind in srv.html:  # a 200 that is not JSON: a login page after the session expired
            return self._send(200, b"<!doctype html><p>Sign in</p>", "text/html; charset=utf-8")
        data = srv.data.get(org) or {"machines": [], "usage": [], "orders": [], "members": [], "environments": [], "deployments": [], "providers": [], "claims": [], "panels": []}
        with srv.lock:
            if method == "GET" and not rid and kind in data:
                answer = {"projects" if kind == "claims" else kind: data[kind]}
                if data.get("next") and kind == "machines":
                    answer["next"] = data["next"]
                return self._send(200, dict(answer, revoked=data.get("revoked", [])) if kind == "usage" else answer)
            if method == "POST" and kind == "machines" and verb == "orders":  # T-12761
                if body.get("task") == "T-242":
                    return self._error(404, "not_found", "this machine's last report has no such task")
                order = {"id": "o%d" % len(data["orders"]), "machine": rid, "machine_name": "studio", "action": body["action"], "project": body.get("project"),
                         "task": body.get("task"), "by": "Sam", "at": data["machines"][0]["last_report_at"], "state": "waiting", "output": None, "done_at": None}
                data["orders"].insert(0, order)
                return self._send(201, {"order": order})
            if method == "DELETE" and kind == "machines" and verb == "usage":
                data["revoked"] = [m for m in data["revoked"] if m["id"] != rid]
                return self._send(200, {"machine": rid, "rows": 12})
            if method == "POST" and kind == "deployments" and not rid:
                return self._deploy(data, body or {})
            if method == "POST" and kind == "deployments" and verb == "rollback":
                return self._rollback(data, rid)
            if method == "POST" and kind == "providers" and not rid:
                return self._provider(data, org, body or {})
            if method == "POST" and kind == "providers" and verb == "probe":
                if not any(p["id"] == rid for p in data["providers"]):
                    return self._error(404, "not_found", rid)
                return self._send(200, {"ok": True, "latency_ms": 118, "models": 6})
        return self._error(404, "not_found", path)

    def _org_part(self, method, data, kind, one, what, sub, body):
        rows = data["org_" + kind]
        if method == "POST" and not one:
            if any(r["name"] == body["name"] for r in rows):
                return self._error(409, "name_taken", "a %s named %s exists" % (kind[:-1], body["name"]))
            rows.append({"id": "new-" + kind, "name": body["name"], "repos": [], "roles": [], "members": [], "role": "owner"})
            return self._send(201, rows[-1])
        row = next((r for r in rows if r["id"] == one), None)
        if row is None:
            return self._error(404, "not_found", "no such " + kind[:-1])
        if not what:
            if method == "DELETE" and any(e["project"] == row["name"] for e in data["environments"]):
                return self._error(409, "in_use", "this project has environments or deployments: remove them first")
            if method == "DELETE":
                rows.remove(row)
            else:
                row["name"] = body["name"]
        elif method == "DELETE":
            row[what] = [x for x in row[what] if x.get("member", x.get("id")) != sub]
        elif what == "repos":
            row[what].append({"id": "r-new", **body})
        else:  # a role of a member on the project, or a member of a team
            who = next(m for m in data["members"] if m["id"] == (sub or body["member"]))
            row[what] = [x for x in row[what] if x.get("member") != who["id"]]
            row[what].append({"member": who["id"], "name": who["name"], "role": body["role"]} if what == "roles" else dict(who))
        return self._send(200, {"id": one})

    def _deploy(self, data, body):
        env = [e for e in data["environments"] if e["project"] == body.get("project") and e["name"] == body.get("env")]
        if not env or not str(body.get("ref") or "").strip():
            return self._error(400, "bad_request", "a project, one of its environments and a ref are required")
        dep = {"id": "dep" + secrets.token_hex(5)[:9], "project": body["project"], "env": body["env"],
               "ref": body["ref"].strip(), "status": "queued", "gate": None, "log": "", "at": time.strftime(
                   "%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
        data["deployments"].append(dep)
        self._send(201, dep)

    def _rollback(self, data, rid):
        dep = next((d for d in data["deployments"] if d["id"] == rid), None)
        if not dep:
            return self._error(404, "not_found", rid)
        if dep["status"] != "live":
            return self._error(409, "not_live", "only a live deployment rolls back")
        dep["status"] = "rolled_back"
        self._send(200, dep)

    def _provider(self, data, org, body):
        kinds = ("anthropic", "openai", "openrouter", "litellm", "ollama", "llamacpp", "vllm", "compatible")
        if body.get("kind") not in kinds or not str(body.get("name") or "").strip():
            return self._error(400, "bad_request", "a kind and a name are required")
        if any(p["name"] == body["name"] for p in data["providers"]):
            return self._error(409, "name_taken", f"a provider named {body['name']} exists in this org")
        row = {"id": "pv" + secrets.token_hex(5), "org_id": org, "kind": body["kind"], "name": body["name"],
               "base_url": body.get("base_url") or None, "created_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
        data["providers"].append(row)
        self._send(201, row)


class Refresh(unittest.TestCase):
    """Run the shipped views with a deterministic clock and deferred hub answers (T-14786)."""

    def check_view(self, view, script):
        import shutil
        import subprocess
        node = shutil.which("node") or self.skipTest("node runs the views against a synthetic page")
        driver = r"""
const assert = require("node:assert/strict");
const elements = [], listeners = new Map(), frames = new Map(), timers = new Map(), calls = [];
let now = 0, next = 0;
Date.now = () => now;
global.setTimeout = (fn, delay) => { timers.set(++next, {fn, at: now + delay}); return next; };
global.clearTimeout = id => timers.delete(id);
global.requestAnimationFrame = fn => { frames.set(++next, fn); return next; };
global.cancelAnimationFrame = id => frames.delete(id);
const flush = () => new Promise(resolve => setImmediate(resolve));
async function advance(ms) {
  const end = now + ms;
  await flush();
  for (;;) {
    const first = [...timers].sort((a, b) => a[1].at - b[1].at)[0];
    if (!first || first[1].at > end) break;
    timers.delete(first[0]); now = first[1].at; first[1].fn(); await flush();
  }
  now = end;
}
global.Node = class extends EventTarget {
  constructor() { super(); this.dataset = {}; this.style = {}; this.childNodes = []; elements.push(this); }
  setAttribute(k, v) { this[k] = v; }
  append(...kids) { for (const k of kids) { k.parent = this; this.childNodes.push(k); } }
  replaceChildren(...kids) { this.childNodes = []; this.append(...kids); }
  remove() { this.parent.childNodes = this.parent.childNodes.filter(x => x !== this); }
  insertBefore(k) { this.append(k); }
  querySelector() { return null; }  // no form and no token on these pages
  get firstChild() { return this.childNodes[0]; }
  get lastChild() { return this.childNodes.at(-1); }
};
global.document = Object.assign(new EventTarget(), {
  createElement: () => new Node(), createElementNS: () => new Node(), createTextNode: () => new Node()
});
global.CustomEvent = Event;
global.window = {SampoCharts: {sheet() {}, fin: Number.isFinite}};
global.location = {hash: "#/orgs/a/changes?kind=lane&id=one"};
require(process.argv[1]);
const v = window.SampoFactory.views[process.argv[2]], el = new Node();
const stop = v.render({el, org: "a",
  on(type, fn) { listeners.set(type, fn); return () => listeners.delete(type); },
  api(method, path) { return new Promise((resolve, reject) => calls.push({path, resolve, reject})); }
});
const burst = () => { for (let n = 0; n < 50; n++) for (const fn of listeners.values()) fn(); };
const reads = suffix => calls.filter(c => c.path === "/api/v1/orgs/a/" + suffix);
const trees = () => reads("tree"), detail = () => reads("changes/lane/one");
const snapshot = (total, upto = total) => ({total, upto, tree: {
  counts: {tasks: 1, lanes: 0, commits: 0, trains: 0}, root: {kind: "request", id: "all", label: "all", children: []},
  trunk: {kind: "trunk", id: "main", label: "main"}
}});
(async () => {
  await flush();
"""
        result = subprocess.run([node, "-e", driver + script + "\n})();", os.path.join(WEB, "views.js"), view],
                                capture_output=True, text=True, timeout=30)
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_slow_tree_paints_during_bursts_and_reads_once_more(self):
        self.check_view("tree", """
  burst(); await advance(1500); burst(); await advance(3000);
  assert.equal(trees().length, 1, "a slow first read is still outstanding");
  trees()[0].resolve(snapshot(4)); await advance(250);
  assert.equal(el.dataset.state, "ready");
  assert.equal(trees().length, 2, "one trailing read");
  const scrub = elements.find(e => e.id === "wt-scrub");
  assert.equal(scrub.value, "4");
  trees()[1].resolve(snapshot(6)); await flush();
  assert.equal(scrub.value, "6");
  burst(); await advance(1249); assert.equal(trees().length, 2);
  burst(); await advance(251); assert.equal(trees().length, 3);
  burst(); await advance(3000); stop(); trees()[2].resolve(snapshot(8)); await advance(3000);
  assert.equal(scrub.value, "6"); assert.equal(trees().length, 3);
  assert.equal(listeners.size + frames.size + timers.size, 0);
""")

    def test_change_reads_stay_paired_when_one_fails_early(self):
        self.check_view("changes", """
  detail()[0].reject(new Error("unavailable"));
  burst(); await advance(3000); burst(); await advance(3000);
  assert.equal(trees().length, 1, "the first tree read is not finished");
  assert.equal(detail().length, 1);
  trees()[0].resolve(snapshot(3)); await advance(250);
  assert.equal(el.dataset.state, "error");
  assert.equal(trees().length, 2); assert.equal(detail().length, 2);
  detail()[1].reject({status: 404}); trees()[1].resolve(snapshot(5)); await flush();
  assert.equal(el.dataset.state, "ready");
  burst(); stop(); await advance(3000);
  assert.equal(calls.length, 4); assert.equal(listeners.size + timers.size, 0);
""")

    def test_a_scrub_holds_its_cut_and_the_newest_extent(self):
        self.check_view("tree", """
  trees()[0].resolve(snapshot(5)); await flush();
  const scrub = elements.find(e => e.id === "wt-scrub");
  scrub.value = "2"; scrub.dispatchEvent(new Event("input"));
  burst(); await advance(1500);
  trees()[1].resolve(snapshot(8)); await flush();
  reads("tree/2")[0].resolve(snapshot(5, 2)); await flush();
  assert.equal(scrub.value, "2"); assert.equal(scrub.max, "8");
  elements.find(e => e["data-live"] === "").dispatchEvent(new Event("click"));
  await flush(); trees()[2].resolve(snapshot(9)); await flush();
  assert.equal(scrub.value, "9");
  stop(); assert.equal(frames.size, 0);
""")

    def test_live_shares_the_refresh_and_discards_a_late_cut(self):
        self.check_view("tree", """
  trees()[0].resolve(snapshot(4)); await flush();
  const scrub = elements.find(e => e.id === "wt-scrub");
  scrub.value = "2"; scrub.dispatchEvent(new Event("input"));
  burst(); await advance(1500);
  elements.find(e => e["data-live"] === "").dispatchEvent(new Event("click"));
  burst(); await advance(3000); assert.equal(trees().length, 2);
  trees()[1].resolve(snapshot(5)); await flush();
  assert.equal(trees().length, 3);
  trees()[2].resolve(snapshot(7)); await flush();
  reads("tree/2")[0].resolve(snapshot(4, 2)); await flush();
  assert.equal(scrub.value, "7");
  elements.find(e => e["data-play"] === "").dispatchEvent(new Event("click"));
  stop(); assert.equal(frames.size, 0);
  assert.equal(require("node:events").getEventListeners(document, "visibilitychange").length, 0);
""")

    def test_replay_finishing_during_an_event_refresh_returns_to_live(self):
        self.check_view("tree", """
  trees()[0].resolve(snapshot(1)); await flush();
  const scrub = elements.find(e => e.id === "wt-scrub");
  elements.find(e => e["data-play"] === "").dispatchEvent(new Event("click"));
  for (const [id, fn] of [...frames]) { frames.delete(id); fn(600); }
  burst(); await advance(1500);
  trees()[1].resolve(snapshot(4)); await flush();
  reads("tree/1")[0].resolve(snapshot(1)); await flush();
  if (trees()[2]) { trees()[2].resolve(snapshot(4)); await flush(); }
  assert.equal(scrub.value, "4", "the last replay frame must not strand Live on an old cut");
  stop();
""")


class Static(unittest.TestCase):
    """The two files stay inside the strict CSP and the Design: no HTML strings, no eval, nothing from off the box."""

    def test_both_files_exist(self):
        for name in ("views.js", "charts.js"):
            self.assertTrue(os.path.isfile(os.path.join(WEB, name)), name)

    def test_a_lanes_machine_name_stays_on_one_line(self):  # T-12776: the hostname wrapped onto two lines in the Machine column
        code = src("views.js")
        self.assertIn("class: \"fv-mach\", text: l.machine", code, "the Machine cell carries its own class")
        rule = re.search(r"\.fv-mach\{([^}]*)\}", code)
        self.assertIsNotNone(rule, "the Machine cell has a CSS rule")
        for decl in ("white-space:nowrap", "overflow:hidden", "text-overflow:ellipsis"):
            self.assertIn(decl, rule.group(1), decl)

    def test_the_served_shell_runs_the_design_motion(self):  # T-12210 review: window.fx was loaded but never called
        shell = src("factory.js")
        self.assertIn("window.fx.light(", shell, "the forge light must follow focus on the served page")
        self.assertIn("window.fx.counter(", shell, "the KPI figures must roll to their value")
        self.assertIn("data-fx-roll", src("views.js"), "a whole-number KPI figure marks itself to roll")

    def test_no_html_strings_eval_or_inline_style(self):
        for name in ("views.js", "charts.js", "hero.js", "floor-looks.js", "looks.js"):
            code = src(name)
            for bad in (r"\.innerHTML\b", r"\.outerHTML\s*=", r"insertAdjacentHTML", r"\beval\(", r"new Function\(",
                        r"document\.write", r"setAttribute\(\s*['\"]style['\"]", r"setAttribute\(\s*['\"]on[a-z]+['\"]",
                        r"\bsetTimeout\(\s*['\"]", r"javascript:"):
                self.assertNotRegex(code, bad, f"{name}: {bad}")

    def test_no_external_urls(self):
        for name in ("views.js", "charts.js", "hero.js", "floor-looks.js", "looks.js"):
            self.assertNotRegex(src(name), r"https?://(?!www\.w3\.org/2000/svg)", name)

    def test_every_route_sits_in_one_paths_table(self):  # T-10520 aligns the routes in one place, not seven
        code = src("views.js")
        table = re.search(r"const PATHS = F\.PATHS = Object\.assign\(\{(.*?)\n\}, F\.PATHS \|\| \{\}\);", code, re.S)
        self.assertIsNotNone(table, "the PATHS table, which a shell may predefine entries of")
        self.assertGreater(len(re.findall(r"/api/v1/", table[1])), 0)
        self.assertEqual(len(re.findall(r"/api/v1/", code)), len(re.findall(r"/api/v1/", table[1])),
                         "a route outside the PATHS table")

    def test_the_shell_borrows_the_views_time_wording_not_a_second_copy(self):  # T-12179
        self.assertIn("F.fmt = Object.assign(F.fmt || {}, {ago, span, secs})", src("views.js"))
        shell = src("factory.js")
        self.assertIn("window.SampoFactory.fmt", shell)
        self.assertNotIn("Math.round(s / 3600)", shell, "the shell kept its own hours arithmetic")

    def test_the_shell_when_present_loads_the_views_before_itself(self):  # the contract with c12 (T-10515)
        index = os.path.join(WEB, "index.html")
        if not os.path.exists(index):
            self.skipTest("the shell (c12, T-10515) is not on this branch yet")
        with open(index, encoding="utf-8") as f:
            page = f.read()
        at = {n: page.find(n) for n in ("charts.js", "views.js", "hero.js", "floor-looks.js", "factory.js")}
        self.assertTrue(all(v >= 0 for v in at.values()), at)
        self.assertLess(at["charts.js"], at["views.js"])
        self.assertLess(at["views.js"], at["floor-looks.js"], "the Floor's mechanisms join the view table views.js made")
        self.assertLess(at["hero.js"], at["floor-looks.js"], "the Overview hero is drawn before the Floor joins the table")
        self.assertLess(at["floor-looks.js"], at["factory.js"], "the shell adopts the table once every view is in it")


class Page(unittest.TestCase):
    """The views in a real Chromium; skipped where there is none."""

    def setUp(self):
        import sys
        self.browser = headless_chrome()
        if not self.browser:
            # FOREMAN_REQUIRE_CHROME=1 (CI, the gate box) turns the skip into a failure: the user-visible checks never vanish silently.
            if os.environ.get("FOREMAN_REQUIRE_CHROME"):
                self.fail("FOREMAN_REQUIRE_CHROME is set and no headless Chromium was found")
            self.skipTest("no headless Chromium (FOREMAN_CHROME, chrome-headless-shell or Playwright's download)")
        sys.path.insert(0, os.path.join(PLUGIN, "lib"))
        self.srv = ThreadingHTTPServer(("127.0.0.1", 0), Stand)
        self.srv.daemon_threads = True
        self.srv.lock, self.srv.log, self.srv.delay, self.srv.fail = threading.Lock(), [], {}, set()
        self.srv.html = set()
        self.now = time.time()
        self.srv.data = {"acme": fixture(self.now)}
        threading.Thread(target=self.srv.serve_forever, daemon=True).start()
        self.addCleanup(self.srv.server_close)
        self.addCleanup(self.srv.shutdown)
        self.base = f"http://127.0.0.1:{self.srv.server_address[1]}/"
        self.addCleanup(self.shut)

    def open(self, size, scheme="dark", query="", reduced=True):
        """A page on the stand-in shell; its console, exceptions and failed loads gather in self.found."""
        from sampo import shot
        self.shut()
        b = self.b = shot.shared(self.browser, size, reduced=reduced)  # one lease at a time in the shared browser
        b.emulate(size, 1, scheme=scheme, reduced=reduced)
        self.found = {"errors": {}, "more": 0}
        shot._log_errors(b, self.found)
        b.call("Page.addScriptToEvaluateOnNewDocument", b.sid, source=INIT)
        shot.load(b, self.base + query)
        return b

    def shut(self):
        if getattr(self, "b", None) is not None:
            self.b.close()
            self.b = None

    def eval(self, expr):
        return self.b.call("Runtime.evaluate", self.b.sid, expression=expr, returnByValue=True,
                           awaitPromise=True)["result"].get("value")

    def until(self, test, within=20, expr=PROBE):
        """PROBE until test(got) holds or `within` s (stretched on a loaded machine); the last reading either way."""
        end = time.monotonic() + within * busy_factor()
        while True:
            got = self.eval(expr) or {}
            if test(got) or time.monotonic() > end:
                return got
            self.b.wait("factory-views.never", 0.15)  # console and log events are read meanwhile

    def go(self, view, within=20):
        self.eval(f"location.hash = '#{view}'")
        return self.until(lambda g: g.get("view") == view and g.get("state") in ("ready", "error"), within)

    def errors(self, allow=()):
        return [e for e in self.found["errors"].values() if not any(a in (e.get("text") or "") for a in allow)]

    def clean(self, got, where, allow=()):
        self.assertEqual(self.errors(allow), [], f"console at {where}")
        self.assertEqual(got["csp"], [], f"CSP at {where}")
        self.assertEqual(got["rejects"], [], f"unhandled rejections at {where}")

    def fill(self, form, values):
        """Set a form's fields as a person would (input and change events), then submit it through its button."""
        return self.eval("""(() => { const f = document.querySelector('#view form[data-form="%s"]'); if (!f) return "no form";
          const v = %s; for (const k in v) { const e = f.elements[k]; if (!e) return "no field " + k;
            e.value = v[k]; e.dispatchEvent(new Event("input", {bubbles: true})); e.dispatchEvent(new Event("change", {bubbles: true})); }
          const b = f.querySelector("button[type=submit], button:not([type])"); if (!b) return "no submit"; b.click(); return "sent"; })()"""
                         % (form, json.dumps(values)))

    def posts(self, prefix):
        with self.srv.lock:
            return [(p, body) for m, p, body, _a in self.srv.log if m == "POST" and p.startswith(prefix)]

    # --- the view table ---

    def test_all_the_views_register_in_the_view_table_in_order(self):
        self.open(SIZES[0])
        got = self.until(lambda g: g.get("table"))
        self.assertIsNotNone(got["table"], "window.SampoFactory.views is the shell's view table")
        table = {v["id"]: v for v in got["table"]}
        self.assertEqual(sorted(table), sorted(VIEWS))
        self.assertEqual([v["id"] for v in sorted(got["table"], key=lambda v: v["order"])], list(VIEWS))
        for v in table.values():
            self.assertEqual(v["render"], "function", v["id"])
            self.assertTrue(v["title"], v["id"])
            self.assertIsInstance(v["events"], list, v["id"])
        self.assertIn("deploy.finished", table["deployments"]["events"])
        self.assertIn("machine.online", table["sessions"]["events"])

    # --- each view, both widths, both schemes ---

    def test_each_view_renders_real_shaped_data_at_both_widths_in_both_schemes(self):
        data = self.srv.data["acme"]
        sessions = [s for m in data["machines"] for s in m["sessions"]]
        lanes = [ln for m in data["machines"] for ln in m["lanes"]]
        trains = {ln["train"]["id"] for ln in lanes if ln.get("train")}
        for size in SIZES:
            for scheme in SCHEMES:
                where = f"{size[0]} wide, {scheme}"
                self.open(size, scheme)
                inks = {}
                for view in VIEWS:
                    got = self.go(view)
                    at = f"{view} at {where}"
                    self.assertEqual(got.get("state"), "ready", f"{at}: {got.get('alert')}")
                    self.assertTrue(got["headed"], f"{at}: the page heading names the view")
                    self.assertGreaterEqual(got["below"], 0, f"{at}: the heading sits above every row")
                    self.assertLessEqual(got["wide"], size[0], f"{at}: sideways scroll {got['outside']}")
                    self.assertEqual(got["small"], [], f"{at}: text under 11px")
                    self.assertEqual(got["unlabeled"], [], f"{at}: a field without a label")
                    self.assertEqual(got["nameless"], 0, f"{at}: a button or link without a name")
                    self.assertTrue(all(c["title"] and c["label"] for c in got["charts"]), f"{at}: a chart without its text")
                    self.assertTrue(all(c["w"] <= size[0] for c in got["charts"]), f"{at}: a chart wider than the page")
                    inks[view] = got["ink"]
                    if view == "members":
                        for word in ("Ada Park", "Ravi Menon", "Add a member"):
                            self.assertIn(word, got["text"], at)
                    elif view == "pipeline":  # T-12761: each lane under its stage, the trains, the queue in order
                        for ident in [ln["task"] for ln in lanes] + ["T-241", "T-242", "tr-0042", "Trains", "Next up", "none takes orders from here yet"]:
                            self.assertIn(ident, got["text"], at)
                    elif view == "sessions":
                        self.assertEqual(got["rows"]["session"], len(sessions), at)
                        for s in sessions:
                            self.assertIn(s["id"], got["text"], at)
                        self.assertIn("studio", got["text"], at)
                        self.assertIn(["42", "100"], got["bars"], f"{at}: context as a progress bar")
                        self.assertRegex(got["text"], r"(?i)offline|no sessions", f"{at}: an offline machine is named")
                        self.assertNotIn("last report —", got["text"], f"{at}: T-12776, read from last_report_at")
                        self.assertRegex(got["text"], r"last report (just now|\d+ (s|min) ago)", at)
                    elif view == "floor":
                        self.assertEqual(got["floor"]["look"], "orrery", f"{at}: the page's default look draws its Floor mechanism")
                        self.assertEqual(got["floor"]["radios"], [], f"{at}: the Floor has no switcher of its own")
                        self.assertEqual(got["floor"]["beads"], len(lanes), f"{at}: a bead for each lane, none invented")
                        self.assertEqual(got["floor"]["core"], str(len(lanes)), at)
                        self.assertEqual(got["floor"]["roots"], 1, at)
                        self.assertEqual(got["floor"]["theme"], scheme, f"{at}: the look wears the page's scheme")
                        self.assertEqual(got["rows"]["train"], len(trains), f"{at}: a chip for each train")
                    elif view == "tasks":
                        self.assertEqual(got["counts"].get("active"), "3", at)
                        self.assertEqual(got["counts"].get("queued"), "19", at)
                        self.assertEqual(got["counts"].get("blocked"), "1", at)
                        self.assertEqual(got["counts"].get("done_today"), "13", at)
                        self.assertGreaterEqual(got["rows"]["machine"], 3, f"{at}: a row per machine")
                        self.assertTrue(got["charts"], f"{at}: the counts as a chart")
                    elif view == "tree":
                        kinds = sorted({n.split(":")[0] for n in got["tree"]["nodes"]})
                        self.assertEqual(kinds, ["commit", "lane", "request", "task", "train", "trunk"], f"{at}: every level is drawn")
                        self.assertEqual(sum(1 for n in got["tree"]["nodes"] if n.startswith("lane:")), 3, at)
                        self.assertEqual(sum(1 for n in got["tree"]["nodes"] if n.startswith("commit:")), 2, at)
                    elif view == "changes":
                        for ident in ("T-2001", "api-1", "web-1", "tr-77", "tr-78"):
                            self.assertIn(ident, got["text"], f"{at}: a list entry for {ident}")
                        self.assertIn("Pick a change", got["text"], at)
                    elif view == "queue":  # T-12452: the queue view draws each queued task, its id and its title
                        for ident in ("T-241", "T-242", "A weekly summary for the owner of the shop"):
                            self.assertIn(ident, got["text"], f"{at}: a row for {ident}")
                        self.assertIn("Next up", got["text"], at)
                    elif view == "lanes":
                        self.assertEqual(got["rows"]["lane"], len(lanes), at)
                        self.assertIn("T-211", got["text"], at)
                        self.assertIn(["1", "3"], got["bars"], f"{at}: a lane's step as a progress bar")
                        # T-12776: a ready lane is idle, not running for its age; a lane without a model says so
                        # T-14063: idle over a day, it sits in a counted group that is closed at first
                        self.assertIn("1 lane idle over a day", got["text"], at)
                        self.assertNotIn("T-240", got["text"], f"{at}: folded away")
                        self.assertRegex(got["folded"], r"T-240.*idle \d+ h", f"{at}: the ready lane reads idle")
                        self.assertNotRegex(got["text"] + got["folded"], r"(?<!idle )\b1271 h", f"{at}: no ready lane 'runs' 1271 h")
                        self.assertIn("not briefed", got["folded"], at)
                        self.eval("document.querySelectorAll('#view details').forEach(d => { d.open = true; })")
                        got = self.until(lambda g: "not briefed" in g.get("text", ""))
                        self.assertRegex(got["text"], r"idle \d+ h", f"{at}: the ready lane reads idle")
                        self.assertNotRegex(got["text"], r"(?<!idle )\b1271 h", f"{at}: no ready lane 'runs' 1271 h")
                        self.assertIn("not briefed", got["text"], at)
                    elif view == "trains":
                        self.assertEqual(got["rows"]["train"], len(trains), at)
                        self.assertEqual(got["rows"]["member"], sum(1 for ln in lanes if ln.get("train")), at)
                        self.assertIn("tr-0042", got["text"], at)
                        self.assertIn(["7", "12"], got["bars"], f"{at}: a train's gates as a progress bar")
                    elif view == "costs":
                        self.assertEqual(got["total"], "$63.40", at)
                        self.assertTrue(got["charts"], f"{at}: the cost chart")
                        self.assertEqual(got["charts"][0]["bars"], sum(1 for u in data["usage"] if u["cost_usd"] > 0),
                                         f"{at}: one bar segment per project and provider that cost something")
                        self.assertIn("shop", got["charts"][0]["label"], at)
                        self.assertEqual(got["rows"]["account"], 3, f"{at}: work, home and no account (T-6403)")
                    elif view == "deployments":
                        self.assertEqual(got["rows"]["deployment"], len(data["deployments"]), at)
                        self.assertEqual(got["rollbacks"], ["dep8t5y2u6i3"], f"{at}: only the live one rolls back")
                        self.assertRegex(got["text"], r"(?i)rolled back", at)
                        self.assertIn("test_api.Orders", got["text"], f"{at}: a red gate is named")
                    elif view == "providers":
                        self.assertEqual(got["rows"]["provider"], len(data["providers"]), at)
                        self.assertEqual(got["probes"], len(data["providers"]), at)
                        self.assertIn("local-ollama", got["text"], at)
                    self.clean(got, at)
                light = scheme == "light"
                for view, ink in inks.items():  # the views paint with the tokens: dark ink on light paper, and back
                    self.assertTrue(ink >= 0 and (ink < 0.2 if light else ink > 0.5), f"{view} ink {ink} at {where}")

    def test_the_floor_follows_the_page_look_without_a_reload_and_keeps_one_store(self):  # T-12280, T-13761: one switcher
        lanes = [ln for m in self.srv.data["acme"]["machines"] for ln in m["lanes"]]
        stages = {ln["stage"] for ln in lanes}
        self.open(SIZES[0])
        got = self.go("floor")
        self.assertEqual(got["floor"]["look"], "orrery", "the page's default look (glass) draws the Orrery on the Floor")
        renders = got["host"]["renders"]
        self.eval(pick_look("current"))
        got = self.until(lambda g: g["floor"]["look"] == "current" and g["floor"]["roots"] == 1)
        self.assertEqual(got["host"]["renders"], renders, "a switch is not a re-render of the view")
        self.assertEqual(got["floor"]["tanks"], len(stages), "a tank for each stage the lanes are in")
        self.assertEqual(got["floor"]["beads"], 0, "the outgoing look is gone")
        self.assertNotRegex(got["text"], r"\bnull\b|undefined|NaN", "a tank lists lanes, never a stray value")
        self.assertEqual(self.eval("document.querySelector('.lk-tanks').getBoundingClientRect().width > 0.9 * document.querySelector('.lk-stage').getBoundingClientRect().width"),
                         True, "the tanks lay out across the stage, not in a corner")
        self.assertEqual(got["floor"]["stored"], "current", "the choice is kept in the page's one store")
        self.assertEqual(self.eval("document.querySelectorAll('.lk-seg, [role=radiogroup]').length"), 0, "no second switcher on the Floor")
        self.assertTrue(all(h.endswith("%") for h in got["floor"]["liquid"]), got["floor"]["liquid"])
        top = max(int(float(h[:-1])) for h in got["floor"]["liquid"])
        self.assertEqual(top, 100, "one scale: the fullest stage fills its tank")
        self.clean(got, "floor switch")

    def test_the_plate_and_the_night_floor_draw_the_same_lanes_from_the_same_read(self):  # T-12280: one data model, every look
        lanes = [ln for m in self.srv.data["acme"]["machines"] for ln in m["lanes"]]
        stages = {ln["stage"] for ln in lanes}
        for size, scheme in ((SIZES[0], "dark"), (SIZES[1], "light")):
            where = f"{size[0]} wide, {scheme}"
            self.open(size, scheme)
            self.go("floor")
            self.eval(pick_look("manifest-plate"))
            got = self.until(lambda g: g["floor"]["look"] == "manifest-plate" and g["floor"]["roots"] == 1)
            self.assertEqual(got["floor"]["plateRows"], len(stages), f"{where}: a bar for each stage")
            self.assertEqual(got["floor"]["title"][0], str(len(lanes)), f"{where}: the title block counts every lane")
            self.assertLessEqual(got["wide"], size[0], f"{where}: sideways scroll")
            self.assertEqual(got["small"], [], f"{where}: text under 11px")
            self.clean(got, "plate " + where)
            self.eval(pick_look("night-floor"))
            got = self.until(lambda g: g["floor"]["look"] == "night-floor" and g["floor"]["roots"] == 1)
            self.assertEqual(got["floor"]["squares"], len(lanes), f"{where}: a square for each lane")
            self.assertEqual(got["floor"]["ledger"], len(lanes), f"{where}: a ledger line for each square")
            self.assertLessEqual(got["wide"], size[0], f"{where}: sideways scroll")
            self.assertEqual(got["small"], [], f"{where}: text under 11px")
            self.assertNotRegex(got["text"], r"\bnull\b|undefined|NaN")
            self.clean(got, "night floor " + where)

    def test_an_unreadable_store_still_lets_the_floor_follow_a_look(self):  # edge: localStorage refused (a private window)
        self.open(SIZES[0])
        self.eval("Storage.prototype.getItem = () => { throw new Error('denied'); }; Storage.prototype.setItem = () => { throw new Error('denied'); }")
        got = self.go("floor")
        self.assertEqual(got["floor"]["look"], "orrery")
        self.eval(pick_look("current"))
        got = self.until(lambda g: g["floor"]["look"] == "current")
        self.assertEqual(got["floor"]["look"], "current")
        self.clean(got, "floor without storage")

    def test_a_lane_changing_stage_moves_its_bead_and_the_count_stays_right(self):  # T-12280: motion has meaning
        self.open(SIZES[0], reduced=False)
        self.go("floor")
        before = self.eval("document.querySelector('.lk-bead title').textContent")
        self.assertIn("building", before)
        self.srv.data["acme"]["machines"][0]["lanes"][0]["stage"] = "review"
        self.eval("window.__emit && window.__emit('machine.report', {})")
        titles = "[...document.querySelectorAll('.lk-bead title')].map(t => t.textContent).join('|')"
        got = self.until(lambda g: "review" in (self.eval(titles) or ""), within=20)
        self.assertIn("review", self.eval(titles), "the lane's bead now reads its new stage")
        self.assertEqual(got["floor"]["beads"], sum(len(m["lanes"]) for m in self.srv.data["acme"]["machines"]), "no bead added or lost")
        self.clean(got, "floor stage move")

    def test_a_custom_panel_is_drawn_in_the_pages_scheme_and_read_again_at_its_cadence(self):  # T-3740
        self.open(SIZES[0])
        self.go("panels")
        read = """(() => { const q = n => document.querySelector('[data-panel="' + n + '"]'), i = q("queue-age").querySelector("img");
          return {alt: i.alt, wide: i.naturalWidth, dark: i.src.includes("123456"), light: i.src.includes("abcdef"),
                  gone: q("disk").innerText, whose: q("queue-age").innerText}; })()"""
        got = self.until(lambda g: g.get("wide"), expr=read)
        self.assertEqual((got["alt"], got["dark"], got["light"]), ("Queue age", True, False), got)
        self.assertIn("api", got["whose"])
        self.assertIn("disk.json: no such file", got["gone"], "a panel that can't be read says why")
        self.eval("document.documentElement.dataset.scheme = 'light'")
        self.assertTrue(self.until(lambda g: g.get("light"), expr=read)["light"], "the page's switch redraws it")
        with self.srv.lock:
            self.srv.data["acme"]["panels"][0]["title"] = "Queue age, new"
        self.assertEqual(self.until(lambda g: g.get("alt") == "Queue age, new", expr=read)["alt"], "Queue age, new",
                         "read again after its cadence, with no click")

    def test_the_claims_view_names_who_holds_what_and_which_project_cannot_be_read(self):  # T-11261
        for size in SIZES:
            for scheme in SCHEMES:
                at = f"claims at {size[0]} wide, {scheme}"
                self.open(size, scheme)
                got = self.go("claims")
                self.assertEqual(got.get("state"), "ready", f"{at}: {got.get('alert')}")
                self.assertRegex(got["text"], r"(?s)1 task claimed in 2 linked projects.*T-2001.*api.*studio.*10 min ago.*"
                                              r"held.*T-1990.*expired", at)
                self.assertIn("docs: the claims remote can't be reached", got["text"], f"{at}: the others still show")
                self.assertLessEqual(got["wide"], size[0], f"{at}: sideways scroll {got['outside']}")
                self.assertEqual((got["small"], got["nameless"]), ([], 0), at)
                self.clean(got, at)

    def test_an_empty_org_shows_each_view_empty_not_blank(self):
        self.open(SIZES[1], query="?org=newco")
        for view in VIEWS:
            got = self.go(view)
            self.assertEqual(got.get("state"), "ready", view)
            self.assertGreaterEqual(got["empty"], 1, f"{view}: an empty state says so")
            self.clean(got, view)

    def test_a_failed_load_shows_an_alert_and_a_retry_that_works(self):
        self.srv.fail.add("machines")
        self.open(SIZES[0])
        got = self.go("sessions")
        self.assertEqual(got["state"], "error")
        self.assertTrue(got["alert"], "the failure is shown in the view")
        self.srv.fail.clear()
        self.eval("document.querySelector('#view button[data-retry]').click()")
        got = self.until(lambda g: g.get("state") == "ready")
        self.assertEqual(got["state"], "ready")
        self.assertEqual(got["rows"]["session"], sum(len(m["sessions"]) for m in self.srv.data["acme"]["machines"]))
        self.clean(got, "retry", allow=("500",))

    def test_a_late_answer_never_paints_over_the_next_view(self):
        self.srv.delay["usage"] = 1.5
        self.open(SIZES[0])
        self.go("sessions")
        self.eval("location.hash = '#costs'")
        got = self.go("providers")
        self.b.wait("factory-views.never", 2.5)
        got = self.until(lambda g: g.get("state") == "ready")
        self.assertEqual(got["view"], "providers")
        self.assertEqual(got["charts"], [], "the cost chart came late and must not land in the providers view")
        self.assertNotIn("$63.40", got["text"])
        self.assertEqual(got["host"]["cleanups"], got["host"]["renders"] - 1, "each view left is cleaned up")
        self.clean(got, "late answer")

    def test_a_burst_of_machine_reports_makes_one_re_read_not_one_each(self):  # operator: N machines report every 15 s
        self.open(SIZES[0])
        self.go("sessions")
        reads = "window.__host.calls.filter(c => c === 'GET /api/v1/orgs/acme/machines').length"
        before = self.eval(reads)
        # ten machines' reports, 300 ms apart (a debounce alone re-reads on each one)
        self.eval("(() => { let i = 0; const t = setInterval(() => { window.__emit('machine.report', {id: 'm' + i});"
                  " if (++i === 10) clearInterval(t); }, 300); })()")
        self.b.wait("factory-views.never", 7.0)
        got = self.eval(reads) - before
        self.assertGreaterEqual(got, 1, "the reports were read")
        self.assertLessEqual(got, 2, "ten reports over 3 s are read at most twice, not ten times")

    def test_costs_show_output_only_activity_without_guessing_which_models_are_local(self):
        self.srv.data["acme"]["usage"] = [
            dict(project="web", provider="openai", model="shared", account=None, tokens_in=0, tokens_out=81, cost_usd=0, rows=2),
            dict(project="api", provider="ollama", model="shared", account="team", tokens_in=5, tokens_out=0, cost_usd=0, rows=1),
            dict(project="api", provider="unknown", model=None, account=None, tokens_in=2, tokens_out=0, cost_usd=0, rows=2)]
        for size in SIZES:
            with self.subTest(size=size):
                self.open(size)
                got = self.go("costs")
                self.assertEqual(got["state"], "ready")
                self.assertNotIn("local", got["text"].lower())
                self.assertNotIn("Free tokens", got["text"])
                self.assertIn("3 of 5 entries", got["text"])
                self.assertIn("Unreported", got["text"])
                self.assertEqual(got["charts"][0]["bars"], 3)
                self.assertIn("Tokens by project", got["charts"][0]["label"])
                self.assertIn("web 81", got["charts"][0]["label"])
                self.assertIn("api 7", got["charts"][0]["label"])
                self.assertEqual(self.eval("document.querySelectorAll('[data-usage-model]').length"), 3)
                self.assertLessEqual(got["wide"], size[0])
                self.clean(got, "unpriced")

    def test_costs_switch_metrics_and_filter_model_breakdown_locally(self):
        rows = self.srv.data["acme"]["usage"]
        for r, name in zip(rows, ["sonnet", "unspecified", "sonnet", "qwen", "sonnet"]):
            r.update(model=name, rows=1)
        self.open(SIZES[0])
        got = self.go("costs")
        self.assertEqual(got["total"], "$63.40")
        self.assertIn("Cost by project", got["charts"][0]["label"])
        self.assertNotIn("no bill", got["text"])
        self.assertTrue(self.eval("performance.getEntriesByType('resource').some(r => r.name.endsWith('/usage?models=1'))"))
        reads = lambda: sum(m == "GET" and path.endswith("/usage") for m, path, *_ in self.srv.log)
        before = reads()
        self.eval("document.querySelector('[data-usage-metric=tokens]').click()")
        got = self.eval(PROBE)
        self.assertIn("Tokens by project", got["charts"][0]["label"])
        self.assertEqual(got["charts"][0]["bars"], 5)
        self.assertEqual(self.eval("document.querySelector('[data-usage-metric=tokens]').getAttribute('aria-pressed')"), "true")
        choose = """(() => { const s = document.querySelector('[data-model-project]'); s.value = 'api';
          s.dispatchEvent(new Event('change')); return s.value; })()"""
        self.assertEqual(self.eval(choose), "api")
        models = "Array.from(document.querySelectorAll('[data-usage-model]'), r => r.innerText).join(' ')"
        text = self.eval(models)
        self.assertIn("qwen", text)
        self.assertIn("$6.05", text)
        self.assertNotIn("unspecified", text)
        self.assertEqual(reads(), before)
        rows[2]["cost_usd"] = 7
        self.eval("document.querySelector('.fv-head button').click()")
        got = self.until(lambda g: g.get("total") == "$64.35")
        self.assertEqual(got["total"], "$64.35")
        self.assertEqual(self.eval("document.querySelector('[data-model-project]').value"), "api")
        self.assertIn("$7.00", self.eval(models))
        self.assertIn("Tokens by project", got["charts"][0]["label"])
        self.clean(got, "model filter")

    def test_model_table_pages_locally_and_distinguishes_folded_usage_from_a_real_other(self):
        label = "<b>Model</b>" + "x" * 52
        data = [dict(project="other", provider="other", account="other", model="other", cost_usd=0.003, tokens_out=6, rows=1),
                dict(project="p" * 64, provider="a" * 64, model=label, tokens_in=8, rows=1),
                dict(project="other", provider="other", account="other", model="other", cost_usd=0, rows=5, groups=4)]
        data.extend(dict(project="other", provider="api", model="model-" + str(i), tokens_in=1, rows=1) for i in range(100))
        self.srv.data["acme"]["usage"] = data
        self.open((320, 700))
        got = self.go("costs")
        self.assertEqual(got["total"], "<$0.01")
        self.assertIn("4 smaller groups counted as other", got["text"])
        self.assertIn("Visible groups only", got["text"])
        self.assertIn("other <$0.01", got["charts"][0]["label"])
        self.assertIn("Other projects", got["charts"][0]["label"])
        self.assertIn("Other accounts", got["text"])
        self.assertIn(label, got["text"])
        self.assertFalse(self.eval("!!document.querySelector('[data-usage-model] b')"))
        self.assertLessEqual(got["wide"], 320)
        self.assertGreater(self.eval("new Set([...document.querySelectorAll('.ch-tick')].map(n => n.textContent)).size"), 1)
        models = "document.querySelectorAll('[data-usage-model]').length"
        self.assertEqual(self.eval(models), 100)
        reads = lambda: sum(m == "GET" and path.endswith("/usage") for m, path, *_ in self.srv.log)
        before = reads()
        self.eval("document.querySelector('.fv-usage-models [data-more]').click()")
        self.assertEqual(self.eval(models), 103)
        self.assertIn("Other groups", self.eval(PROBE)["text"])
        self.assertEqual(reads(), before)
        self.clean(self.eval(PROBE), "paged model table")

    def test_old_hub_and_rows_with_no_amounts_are_not_silently_empty(self):
        self.srv.data["acme"]["usage"] = [
            dict(project="web", provider="unknown", tokens_in=0, tokens_out=0, cost_usd=0, rows=7)]
        self.open(SIZES[1])
        got = self.go("costs")
        self.assertEqual(got["state"], "ready")
        self.assertIn("No model names", got["text"])
        self.assertIn("Unreported", got["text"])
        self.assertIn("Usage entries by project", got["charts"][0]["label"])
        self.assertIn("web 7", got["charts"][0]["label"])
        self.assertNotIn("none local", got["text"])
        self.clean(got, "entries only")

    def test_usage_without_a_provider_or_account_still_draws_its_cost(self):  # edge: a null provider, a null project
        self.srv.data["odd"] = {"machines": [], "environments": [], "deployments": [], "providers": [], "usage": [
            {"project": "web", "provider": None, "account": None, "cost_usd": 2.0, "tokens_in": 10, "tokens_out": 5},
            {"project": None, "provider": "anthropic", "account": "work", "cost_usd": 1.0, "tokens_in": 10, "tokens_out": 5}]}
        self.open(SIZES[1], query="?org=odd")
        got = self.go("costs")
        self.assertEqual(got["state"], "ready")
        self.assertEqual(got["total"], "$3.00")
        self.assertEqual(got["charts"][0]["bars"], 2, "each row's cost is a bar segment, a null provider's too")
        self.assertEqual(got["rows"]["account"], 2)
        self.clean(got, "odd usage")

    def test_an_event_refreshes_the_view_that_asked_for_it_and_cleanup_unsubscribes(self):
        self.open(SIZES[0])
        got = self.go("deployments")
        with self.srv.lock:
            self.srv.data["acme"]["deployments"][2]["status"] = "live"  # v1.4.1 on staging went live
        self.eval("window.__emit('deploy.finished', {id: 'dep1o9p3a5s7', status: 'live'})")
        got = self.until(lambda g: "dep1o9p3a5s7" in g.get("rollbacks", []))
        self.assertIn("dep1o9p3a5s7", got["rollbacks"], "the view re-read the deployments on the event")
        self.assertGreaterEqual(got["subs"].get("deploy.finished", 0), 1)
        got = self.go("providers")
        self.assertEqual(got["subs"].get("deploy.finished", 0), 0, "leaving the view drops its subscription")
        self.clean(got, "events")

    # --- the work tree (T-10619) ---

    def test_the_work_tree_colours_by_state_zooms_scrubs_and_replays_without_a_console_error(self):
        self.open(SIZES[0], reduced=False)  # motion on: the pulses along working lanes run
        got = self.go("tree")
        tree = got["tree"]
        self.assertEqual(got["state"], "ready", got.get("alert"))
        states = dict(zip(tree["nodes"], tree["states"]))
        self.assertIn("state-landed", states["lane:api-1"])
        self.assertIn("state-running", states["lane:web-1"])
        self.assertIn("state-failed", states["train:tr-78"], "a train that failed a gate is red")
        self.assertIn("state-landed", states["train:tr-77"])
        self.assertIn("state-landed", states["trunk:trunk"])
        self.assertGreaterEqual(tree["edges"], 8, "every node but the request hangs from a parent, landed lanes from the trunk")
        self.assertEqual(tree["where"], f"event {len(TREE_EVENTS)} of {len(TREE_EVENTS)} · 2026-12-01 10:35:00 UTC")
        self.assertIn("2 tasks, 3 lanes, 2 commits, 2 trains", tree["note"])
        self.assertGreaterEqual(tree["pulses"], 1, "a lane that is working has a pulse running along its edge")
        # zoom: the drawing grows with the control
        width = int(tree["w"])
        self.eval("(() => { const z = document.getElementById('wt-zoom'); z.value = '200'; z.dispatchEvent(new Event('input', {bubbles: true})); })()")
        got = self.until(lambda g: g["tree"]["w"] and int(g["tree"]["w"]) == width * 2)
        # the scrubber: an early cut shows the lane not yet landed and asks the hub for that cut
        self.eval("(() => { const s = document.getElementById('wt-scrub'); s.value = '5'; s.dispatchEvent(new Event('input', {bubbles: true})); })()")
        got = self.until(lambda g: g["tree"]["where"].startswith("event 5 of"))
        states = dict(zip(got["tree"]["nodes"], got["tree"]["states"]))
        self.assertNotIn("state-landed", states["lane:api-1"], "before the land event the lane is not landed")
        self.assertNotIn("lane:web-2", states, "a lane that had not started yet is not drawn")
        self.assertIn(("GET", "/api/v1/orgs/acme/tree/5"), [(m, p) for m, p, _b, _a in self.srv.log])
        # a refresh while an earlier cut is held leaves that cut on screen
        self.eval("window.__emit('lane.stage', {lane: 'web-1'})")
        self.b.wait("factory-views.never", 2.0)
        self.assertTrue(self.until(lambda g: True)["tree"]["where"].startswith("event 5 of"))
        # Live goes back to the whole stream; Replay steps from the start and ends on it
        self.eval("document.querySelector('[data-live]').click()")
        got = self.until(lambda g: g["tree"]["where"].startswith(f"event {len(TREE_EVENTS)} of"))
        self.eval("document.querySelector('[data-play]').click()")
        asked = lambda: {p for m, p, _b, _a in self.srv.log if m == "GET" and p.startswith("/api/v1/orgs/acme/tree/")}
        got = self.until(lambda g: len(asked()) >= 11 and g["tree"]["where"].startswith(f"event {len(TREE_EVENTS)} of"), within=60)
        self.assertLessEqual({f"/api/v1/orgs/acme/tree/{i}" for i in range(1, len(TREE_EVENTS) + 1)} - asked(), set(),
                             "the replay asked for each cut in turn")
        self.clean(got, "work tree")

    def test_task_statuses_compare_machines_without_counting_missing_reports_as_zero(self):
        self.open(SIZES[1], "light")
        got = self.go("tasks")
        self.assertEqual(got["counts"], {"active": "3", "queued": "19", "blocked": "1", "done_today": "13"})
        self.assertIn("2/3 reporting", got["text"])
        self.assertIn("A dash means no report", got["text"])
        self.assertEqual(len(got["charts"]), 10)  # 12 possible readings, two missing
        self.assertIn("build-4 · Blocked · 0", [c["label"] for c in got["charts"]])
        self.assertNotIn("build-3 · Blocked · 0", [c["label"] for c in got["charts"]])
        missing = """[...document.querySelectorAll('[data-machine="m2n8b5v3k6tz"] [data-task-count]')]
          .filter(e => !e.querySelector("svg")).map(e => [e.dataset.taskCount, e.innerText.trim()])"""
        self.assertEqual(self.eval(missing), [["blocked", "—"], ["done_today", "—"]])
        with self.srv.lock:
            self.srv.data["acme"]["machines"][2]["tasks"].update(blocked=3, done_today=0)
        self.eval("window.__emit('machine.report', {})")
        got = self.until(lambda g: g["counts"].get("blocked") == "4")
        self.assertEqual(got["counts"]["blocked"], "4")
        self.assertNotIn("2/3 reporting", got["text"])
        self.assertEqual(self.eval(missing), [])
        self.assertEqual(len(got["charts"]), 12)
        self.assertLessEqual(got["wide"], SIZES[1][0])
        self.clean(got, "task reports")

    def test_queue_and_pipeline_do_not_drop_work_on_machines_without_previews(self):
        ms = self.srv.data["acme"]["machines"]
        ms[0]["tasks"]["queued"] = 14
        ms[0]["queue"] = None
        ms[1]["tasks"].pop("queued")  # preview of two, no total
        ms[2]["tasks"]["queued"] = 0
        self.open(SIZES[1], "light")
        for view in ("queue", "pipeline"):
            got = self.go(view)
            self.assertIn("At least 16 queued", got["text"])
            self.assertIn("2 in the machine preview", got["text"])
            self.assertIn("14 more tasks outside the preview", got["text"])
            self.assertEqual(self.eval("document.querySelector('.fv-queue-note a').hash"), "#/orgs/acme/tasks")
            self.assertIn("T-241", got["text"])
            self.assertNotIn("nothing queued", got["text"].lower())
            self.assertLessEqual(got["wide"], SIZES[1][0])
            self.clean(got, view)
        with self.srv.lock:
            ms[1]["tasks"]["queued"] = 5
            ms[1]["queue"] = []
        self.eval("window.__emit('machine.report', {})")
        got = self.until(lambda g: "19 queued" in g["text"])
        self.assertNotIn("nothing queued", got["text"].lower())
        for view in ("queue", "pipeline"):
            got = self.go(view)
            self.assertIn("19 queued", got["text"])
            self.assertIn("No task details", got["text"])
            self.assertIn("See counts by machine", got["text"])
            self.assertNotIn("nothing queued", got["text"].lower())
            self.assertNotIn("T-241", got["text"])
            self.clean(got, view)

    def test_queue_and_pipeline_distinguish_missing_and_empty_reports(self):
        ms = self.srv.data["acme"]["machines"]
        for m, value in zip(ms, [None, "0", -1]):
            m["queue"] = None
            m["tasks"] = {"queued": value}
        self.open(SIZES[0])
        for view in ("queue", "pipeline"):
            got = self.go(view)
            self.assertIn("Queue data unavailable", got["text"])
            self.assertNotIn("nothing queued", got["text"].lower())
        with self.srv.lock:
            ms[0].update(queue=[], tasks={"queued": 0})
        for view in ("queue", "pipeline"):
            got = self.go(view)
            self.assertIn("Queue total unavailable", got["text"])
            self.assertNotIn("nothing queued", got["text"].lower())
        with self.srv.lock:
            for m in ms:
                m["tasks"]["queued"] = 0
        for view in ("queue", "pipeline"):
            got = self.go(view)
            self.assertIn("Nothing queued", got["text"])
            self.assertNotIn("unavailable", got["text"].lower())
            self.clean(got, view)

    def test_tasks_keep_projects_when_machine_counters_are_missing(self):
        for m in self.srv.data["acme"]["machines"]:
            m["tasks"] = {"queued": None, "active": -1, "blocked": "0", "done": False}
        self.open(SIZES[0])
        got = self.go("tasks")
        self.assertFalse(got["counts"])
        self.assertIn("Reported projects", got["text"])
        self.assertIn("shop", got["text"])
        self.assertIn("without task counts", got["text"])
        self.assertFalse(got["empty"])
        self.clean(got, "projects without counters")

    def test_machine_comparisons_page_rows_but_keep_every_reading_in_the_scale(self):
        fleet = [{"id": f"build-{i:03}", "state": "online", "tasks": {"active": 1}} for i in range(100)]
        fleet.append({"id": "last", "state": "offline", "tasks": {"active": 10, "done": 5}})
        self.srv.data["acme"]["machines"] = fleet
        self.open(SIZES[0])
        got = self.go("tasks")
        self.assertEqual(got["rows"]["machine"], 100)
        self.assertIn("100 of 101", got["text"])
        self.assertEqual(got["counts"], {"active": "110", "done": "5"})
        self.assertEqual(self.eval("""document.querySelector('[data-task-count="active"] rect').getAttribute('width')"""), "10%")
        self.eval("document.querySelector('#view [data-more]').click()")
        got = self.until(lambda g: g["rows"]["machine"] == 101)
        self.assertEqual(got["rows"]["machine"], 101)
        self.assertEqual(got["counts"]["active"], "110")
        self.assertIn("last · Active · 10", [c["label"] for c in got["charts"]])
        self.clean(got, "paged tasks")

    def test_the_lanes_list_draws_a_page_of_rows_not_all_of_them_and_shows_more_on_request(self):
        # audit B15 (sibling of T-11214): 627 lanes (here 250 and the other machines' fixture lanes) were 15,046 DOM nodes at once; the table draws 100 and asks for more
        many = [{"task": f"T-{9000 + i}", "title": f"lane {i}", "project": "api", "stage": "building", "step": 1, "steps": 3,
                 "model": "sonnet", "started": self.now - 60 - i} for i in range(250)]
        self.srv.data["acme"]["machines"][0]["lanes"] = many
        total = sum(len(m.get("lanes") or []) for m in self.srv.data["acme"]["machines"])  # 250 and the fixture's others
        self.open(SIZES[0])
        got = self.go("lanes")
        self.assertEqual(got["rows"]["lane"], 101, "a page of rows, and the one lane idle over a day in its closed group (T-14063)")
        self.assertIn(f"100 of {total - 1}", got["text"], "the view says it shows part of them")
        self.assertIn(f"{total} lanes", got["text"], "the count line still counts them all")
        self.eval("document.querySelector('#view [data-more]').click()")
        got = self.until(lambda g: g["rows"]["lane"] == 201)
        self.eval("document.querySelector('#view [data-more]').click()")
        got = self.until(lambda g: g["rows"]["lane"] == total)
        self.assertEqual(got["rows"]["lane"], total)
        self.assertEqual(self.eval("document.querySelectorAll('#view [data-more]').length"), 0, "nothing left to ask for")
        self.clean(got, "lanes paged")

    # --- the change page (T-10618) ---

    CHANGE_PROBE = """(() => { const el = document.getElementById("view"), q = s => Array.from(el.querySelectorAll(s));
      return {state: el.dataset.state, text: el.innerText, crumbs: q(".ch-crumbs a").map(a => a.textContent),
        files: q(".ch-file > summary").map(s => s.textContent), adds: q(".ch-code .ch-line.add").length, dels: q(".ch-code .ch-line.del").length,
        split: q(".ch-code.ch-split").length, halves: q(".ch-half").length, pressed: q("[data-mode][aria-pressed=true]").map(b => b.dataset.mode),
        tokens: q(".ch-code [class^=tk-]").map(s => s.className + ":" + s.textContent), commits: q("[data-commit]").map(s => s.dataset.commit),
        nodiff: q("[data-nodiff]").length, runs: q("[data-runs] li").map(li => li.textContent), notes: q("[data-notes] li").map(li => li.textContent), gates: q("[data-gates] .fv-chip").map(c => c.textContent),
        lanes: q("[data-lanes] a").map(a => a.getAttribute("href")), list: q("[data-list] a").map(a => a.dataset.kind + ":" + a.dataset.id),
        current: q("[data-list] a[aria-current=page]").map(a => a.dataset.id), scrolls: q(".ch-code").every(c => c.scrollWidth >= c.clientWidth)}; })()"""

    def change(self, query, ready, within=20):
        self.eval(f"location.hash = '#changes?{query}'")
        end = time.monotonic() + within * busy_factor()
        while True:
            got = self.eval(self.CHANGE_PROBE) or {}
            if (got.get("state") == "ready" and ready(got)) or time.monotonic() > end:
                return got
            self.b.wait("factory-views.never", 0.15)

    def test_a_change_page_draws_the_commits_diff_unified_and_split_with_its_notes(self):
        self.open(SIZES[0])
        got = self.change("kind=commit&id=a1b2c3d", lambda g: g["files"])
        self.assertEqual(got["crumbs"], ["task T-2001", "lane api-1"], "a commit sits under its lane under its task")
        self.assertEqual([f.replace("\n", "") for f in got["files"]], ["lib/api.py+3-2", "web/page.js+1-1"])
        self.assertEqual((got["adds"], got["dels"], got["split"]), (4, 3, 0), "unified by default: one row per changed line")
        for tok in ("tk-k:def", "tk-k:return", 'tk-s:"a b"', "tk-n:3", "tk-c:# new", "tk-k:const", "tk-c:// two"):
            self.assertIn(tok, got["tokens"], "syntax highlight: " + tok)
        self.assertEqual(sorted(n.replace("\n", "") for n in got["notes"]),
                         ["openname the helperapi-1", "passrun 4, exit 0api-1", "passtest_api greenapi-1"], "evidence, finding and test, each with its result")
        self.assertEqual(got["current"], ["T-2001", "api-1"], "the commit's task and lane are marked in the list")
        self.eval("document.querySelector('[data-mode=split]').click()")
        got = self.until(lambda g: True, expr=self.CHANGE_PROBE)
        self.assertEqual((got["split"], got["pressed"]), (2, ["split"]), "a switch to side by side, no reload")
        self.assertGreaterEqual(got["halves"], 8)
        self.assertEqual(got["adds"] + got["dels"], 0, "split rows are not unified rows")
        self.assertIn("tk-k:def", got["tokens"])
        self.assertEqual(self.eval("localStorage.getItem('sampo-factory-diff')"), "split")  # the choice is kept for this viewer
        got = self.change("kind=lane&id=api-1", lambda g: g["files"])
        self.assertEqual(got["pressed"], ["split"])
        self.clean(self.eval(PROBE), "the commit page")

    def test_a_lane_task_and_train_page_name_what_the_hub_recorded_and_no_more(self):
        self.open(SIZES[1])
        got = self.change("kind=lane&id=api-1", lambda g: g["commits"])
        self.assertEqual(got["commits"], ["a1b2c3d", "e4f5a6b"])
        self.assertEqual(got["nodiff"], 1, "a commit with no recorded diff says so and draws none")
        self.assertEqual(len(got["notes"]), 3)
        self.assertTrue(got["scrolls"])
        got = self.change("kind=task&id=T-2001", lambda g: g["lanes"])
        self.assertEqual(got["lanes"], ["#/orgs/acme/changes?kind=lane&id=api-1", "#/orgs/acme/changes?kind=train&id=tr-77"], "a lane and the train it rode")
        self.assertEqual(got["files"], [], "a task page lists its commits: the diff is on the commit's own page")
        self.assertEqual(len(got["runs"]), 1)
        self.assertIn("2 steps · 1 fix round · 3 refused · 4 of 4 checks passed · box-a", got["runs"][0])
        got = self.change("kind=train&id=tr-77", lambda g: g["gates"])
        self.assertEqual(got["gates"], ["tests · pass"])
        self.assertIn("api-1", got["lanes"][0])
        got = self.change("kind=lane&id=nope", lambda g: "No such change" in g["text"])
        self.assertIn("No such change", got["text"])
        got = self.change("kind=bogus&id=x", lambda g: "Pick a change" in g["text"])
        self.assertIn("Pick a change", got["text"], "a kind the page does not know is no selection")
        self.assertEqual(got["list"][:3], ["task:T-2001", "lane:api-1", "train:tr-77"])
        self.clean(self.eval(PROBE), "the change pages", allow=("404",))  # the one deliberate 404: a change the hub does not know

    def test_the_work_tree_says_when_no_commit_was_recorded_and_draws_none(self):
        self.srv.data["acme"]["tree_events"] = [e for e in TREE_EVENTS if e["kind"] != "lane.commit"]
        self.open(SIZES[1])
        got = self.go("tree")
        self.assertFalse([n for n in got["tree"]["nodes"] if n.startswith("commit:")], "no commit event, no commit node")
        self.assertIn("no commit event recorded yet", got["tree"]["note"])
        self.clean(got, "work tree without commits")

    # --- the actions ---

    def test_a_deployment_starts_and_rolls_back_from_the_page_at_both_widths(self):
        for size in SIZES:
            where = f"{size[0]} wide"
            self.setUp_data()
            with self.srv.lock:  # the deployment the live one replaced: it keeps the word live, and only the newest rolls back
                self.srv.data["acme"]["deployments"].append({"id": "dep0before", "project": "web", "env": "production", "ref": "v1.3.8",
                                                             "status": "live", "gate": "green", "log": "", "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(self.now - 172800))})
            self.open(size)
            got = self.go("deployments")
            self.assertEqual(self.fill("deploy", {"project": "web", "env": "staging", "ref": "v1.4.2"}), "sent", where)
            got = self.until(lambda g: g.get("rows", {}).get("deployment") == 6 and g.get("status"))  # the row, not the note
            self.assertEqual([b for _p, b in self.posts("/api/v1/orgs/acme/deployments")],
                             [{"project": "web", "env": "staging", "ref": "v1.4.2"}], where)
            self.assertIn("v1.4.2", got["text"], f"{where}: the new deployment is listed")
            self.assertEqual(got["rows"]["deployment"], 6, where)
            self.assertTrue(any("v1.4.2" in s for s in got["status"]), f"{where}: the start is confirmed {got['status']}")
            self.assertEqual(self.eval(PROBE)["rollbacks"], ["dep8t5y2u6i3"], where)
            ask = "document.querySelector('#view button[data-rollback=\"dep8t5y2u6i3\"]').click(); " \
                  "document.querySelector('[data-dialog=\"rollback\"]')"
            asked = self.eval(ask + ".innerText")
            for word in ("web", "production", "v1.4.0", "v1.3.8"):  # what is live, and where it goes back to
                self.assertIn(word, asked, where)
            self.eval("document.querySelector('[data-dialog=\"rollback\"] [data-cancel]').click()")
            self.assertFalse(self.eval("!!document.querySelector('[data-dialog=\"rollback\"][open]')"), where)
            self.assertEqual(self.posts("/api/v1/orgs/acme/deployments/"), [], f"{where}: cancel sends nothing")
            self.eval(ask + ".querySelector('[data-confirm]').click()")
            got = self.until(lambda g: "dep8t5y2u6i3" not in g.get("rollbacks", ["dep8t5y2u6i3"]))
            self.assertEqual([p for p, _b in self.posts("/api/v1/orgs/acme/deployments/")],
                             ["/api/v1/orgs/acme/deployments/dep8t5y2u6i3/rollback"], where)
            self.assertEqual(got["rollbacks"], ["dep0before"], f"{where}: the rolled-back one offers no second rollback")
            self.assertTrue(any("v1.4.0" in s for s in got["status"]), f"{where}: the rollback is confirmed")
            self.clean(got, where)

    def setUp_data(self):
        with self.srv.lock:
            self.srv.data = {"acme": fixture(self.now)}
            self.srv.log.clear()

    def test_an_environment_can_belong_to_a_target_that_a_machine_lists(self):  # T-12211
        self.srv.data["acme"]["machines"][0]["targets"] = [{"name": "web-prod", "kind": "compose", "project": "web"}, {"name": "api-prod", "kind": "systemd", "project": "api"}]
        self.srv.data["acme"]["environments"][1].update(machine="m3k2p9x7q4ra", machine_name="studio", target_ref="web-prod")
        answer = lambda hub, data, rid: hub._send(201, {"id": "depnew", "project": "web", "env": "production", "ref": "v1.3.8", "status": "queued"})
        self.enterContext(unittest.mock.patch.object(Stand, "_rollback", answer))
        self.open(SIZES[1])
        got = self.go("deployments")
        self.assertIn("compose · web-prod · on studio", got["text"])
        form = "document.querySelector('[data-form=environment]')"
        self.assertEqual(self.eval(form + ".elements.target_kind.selectedOptions[0].textContent"), "web-prod on studio (compose)", "the machines' own targets come first")
        shown = form + ".elements.target_ref.checkVisibility()"
        self.assertFalse(self.eval(shown), "such a target needs no path from the reader")
        pick = "((f, p) => { f.elements.project.value = p; f.elements.project.dispatchEvent(new Event('change')); return f.elements.target_kind.options[0].textContent; })(%s, '%s')"
        self.assertEqual([self.eval(pick % (form, p)) for p in ("api", "web")], ["api-prod on studio (systemd)", "web-prod on studio (compose)"], "each project sees its own")
        self.assertNotIn("api-prod", self.eval(form + ".elements.target_kind.textContent"))
        self.eval("(f => { f.elements.name.value = 'next'; f.requestSubmit(); })(%s)" % form)
        self.until(lambda _g: any(p == "/api/v1/orgs/acme/environments" for _m, p, _b, _a in self.srv.log if _m == "POST"))
        self.assertEqual([b for m, p, b, _a in self.srv.log if m == "POST" and p.endswith("/environments")],
                         [{"project": "web", "name": "next", "machine": "m3k2p9x7q4ra", "target_ref": "web-prod"}])
        self.eval("(s => { s.value = 'docker'; s.dispatchEvent(new Event('change')); })(%s.elements.target_kind)" % form)
        self.assertTrue(self.eval(shown))
        self.eval("window.__emit('deploy.updated', {})")  # a re-read keeps the choice
        self.until(lambda _g: self.eval("window.__host.calls.filter(c => c.endsWith('/machines')).length") > 1, within=8)
        self.assertEqual(self.eval(form + ".elements.target_kind.value"), "docker")
        self.eval("document.querySelector('#view button[data-rollback]').click(); document.querySelector('[data-dialog=\"rollback\"] [data-confirm]').click()")
        self.until(lambda g: any("waits for its machine" in s for s in g.get("status", [])))

    def test_a_refused_deployment_shows_why_and_keeps_the_form(self):
        self.open(SIZES[1])
        self.go("deployments")
        self.assertEqual(self.fill("deploy", {"project": "web", "env": "staging", "ref": "  "}), "sent")
        got = self.until(lambda g: g.get("alert"), within=8)
        self.assertEqual(self.posts("/api/v1/orgs/acme/deployments"), [], "a blank ref is refused in the page, never sent")
        self.assertTrue(any("ref" in a for a in got["alert"]), got["alert"])
        self.assertEqual(got["rows"]["deployment"], 4)
        self.clean(got, "refused deployment")

    def test_a_roll_back_that_failed_is_not_called_done(self):
        """The hub answers with the deployment it started (deploy.py): one that failed at its step means the old one still serves."""
        answer = lambda hub, data, rid: hub._send(201, {"id": "depnew", "project": "web", "env": "production", "ref": "v1.3.8", "status": "failed"})
        self.enterContext(unittest.mock.patch.object(Stand, "_rollback", answer))
        self.open(SIZES[0])
        self.go("deployments")
        self.eval("document.querySelector('#view button[data-rollback]').click(); document.querySelector('[data-dialog=\"rollback\"] [data-confirm]').click()")
        got = self.until(lambda g: g.get("alert"), within=8)
        self.assertIn("The roll back of web production failed: v1.4.0 still serves", " ".join(got["alert"]))
        self.assertFalse(any("Rolled back" in s for s in got["status"]), got["status"])

    def test_members_are_added_changed_and_removed_on_their_page(self):  # T-6407: the page manages an org, not only shows it
        self.open(SIZES[1])
        self.go("members")
        say = lambda words: self.until(lambda g: any(words in s for s in g.get("status", [])))
        gone = lambda: self.until(lambda _g: self.eval("!document.querySelector('[data-dialog]')"))
        self.eval("(f => { f.elements.name.value = 'Lena Ortiz'; f.elements.role.value = 'maintainer'; f.requestSubmit(); })(document.querySelector('[data-form=member]'))")
        say("Added Lena Ortiz")
        self.until(lambda _g: self.eval("!!document.querySelector('[data-member=u-new]')"))
        pick = "(s => { s.value = '%s'; s.dispatchEvent(new Event('change')); })(document.querySelector('[data-role=%s]'))"
        self.eval(pick % ("admin", "u-ravi"))
        self.assertEqual(self.eval("document.querySelector('[data-role=u-ravi]').value"), "member", "it changes when the hub has changed it")
        self.eval("document.querySelector('[data-dialog=role] [data-confirm]').click()")
        say("Ravi Menon is admin now")
        gone()
        self.eval(pick % ("viewer", "u-ada") + "; document.querySelector('[data-dialog=role] [data-confirm]').click()")
        self.assertIn("at least one owner", " ".join(self.until(lambda g: g.get("alert"))["alert"]))
        self.eval("document.querySelector('[data-token=u-new]').click()")
        self.until(lambda _g: self.eval("(document.querySelector('[data-secret]') || {}).textContent") == "new-sign-in-token")
        self.eval("document.querySelector('[data-once] [data-done]').click()")
        self.assertFalse(self.eval("!!document.querySelector('[data-secret]')"))
        self.eval("document.querySelector('[data-remove=u-new]').click(); document.querySelector('[data-dialog=remove] [data-confirm]').click()")
        say("Lena Ortiz is removed")
        self.until(lambda _g: self.eval("!document.querySelector('[data-member=u-new]')"))
        # one who makes tokens and adds nobody has no form here: a lost stream must not take the token shown once either
        self.eval("window.__host.scopes = ['orgs:read', 'tokens:admin']")
        self.go("queue")
        self.go("members")
        self.assertEqual(self.eval("document.querySelectorAll('#view form').length"), 0)
        self.eval("document.querySelector('[data-token=u-ravi]').click()")
        self.until(lambda _g: self.eval("(document.querySelector('[data-secret]') || {}).textContent") == "new-sign-in-token")
        self.assertIs(self.eval("window.__host.reread()"), True, "the shell reads this view again in place")
        secret = "(document.querySelector('[data-secret]') || {}).textContent"
        self.eval("window.__fetch = window.fetch; window.fetch = () => Promise.reject(new Error('the hub is away'))")
        for lost in ("that read fails", "and so does the one after the next lost stream"):
            self.assertIs(self.eval("window.__host.reread()"), True, lost)
            self.until(lambda _g: self.eval("!!document.querySelector('#view [data-retry]') && !document.querySelector('#view [aria-busy=true]')"))
            self.assertEqual(self.eval(secret), "new-sign-in-token", lost)
        self.eval("document.querySelector('#view [data-retry]').click()")
        self.assertEqual(self.eval(secret), "new-sign-in-token", "while it tries again")
        self.until(lambda _g: self.eval("!!document.querySelector('#view [data-retry]')"))
        self.assertEqual(self.eval(secret), "new-sign-in-token", "and that fails too")
        self.eval("window.fetch = window.__fetch; document.querySelector('#view [data-retry]').click()")
        self.until(lambda _g: self.eval("!!document.querySelector('[data-member=u-ravi]')"))
        self.assertEqual(self.eval(secret), "new-sign-in-token", "until its owner says Done")
        self.eval("window.__host.scopes = ['orgs:read']")
        self.go("queue")
        self.go("members")
        self.assertEqual(self.eval("document.querySelectorAll('#view select, #view form, #view [data-token], #view [data-remove]').length"), 0)

    def test_projects_keeps_the_available_source_if_either_read_fails(self):
        self.srv.fail.add("registry")
        self.open(SIZES[1])
        got = self.go("projects")
        self.assertEqual(got["state"], "ready")
        self.assertIn("Registration details unavailable", got["text"])
        self.assertIn("Reported projects", got["text"])
        self.assertFalse(self.eval("!!document.querySelector('[data-form=project]')"))
        self.srv.fail.clear()
        self.go("tasks")
        self.srv.fail.add("machines")
        got = self.go("projects")
        self.assertEqual(got["state"], "ready")
        self.assertIn("Machine reports unavailable", got["text"])
        self.assertIn("Registered projects", got["text"])
        self.assertTrue(self.eval("!!document.querySelector('[data-project=web]')"))

    def test_projects_and_teams_are_managed_on_their_page(self):  # T-6407
        self.open(SIZES[1])
        self.go("projects")
        say = lambda words: self.until(lambda g: any(words in s for s in g.get("status", [])))
        there = lambda sel: self.until(lambda _g: self.eval("!!document.querySelector('#view %s')" % sel))
        away = lambda sel: self.until(lambda _g: self.eval("!document.querySelector('#view %s')" % sel))
        fill = lambda form, **kw: self.eval("(f => { %s f.requestSubmit(); })(document.querySelector('[data-form=%s]'))" % (
            " ".join("f.elements.%s.value = %s;" % (k, json.dumps(v)) for k, v in kw.items()), form))
        click = lambda sel: self.eval("document.querySelector('#view %s').click()" % sel)
        yes = lambda which: self.eval("document.querySelector('[data-dialog=%s] [data-confirm]').click()" % which)
        fill("project", name="orders")
        say("Added orders")
        there("[data-project=new-projects]")
        fill("project", name="orders")
        self.assertIn("a project named orders exists", " ".join(self.until(lambda g: g.get("alert"))["alert"]))
        click("[data-open=web]")
        there("[data-repo=r-web]")
        self.assertEqual(self.eval("document.querySelector('[data-project-role=u-ravi]').value"), "reviewer")
        self.assertFalse(self.eval("!!document.querySelector('[data-project-role=u-ada]')"), "an owner of the org owns every project: nothing to set")
        fill("repo", name="docs", url="https://git.example.test/acme/docs.git")
        say("Added docs")
        there("[data-repo=r-new]")
        click("[data-repo-remove=r-web]")
        yes("repo")
        away("[data-repo=r-web]")
        pick = "(s => { s.value = '%s'; s.dispatchEvent(new Event('change')); })(document.querySelector('[data-project-role=u-ravi]'))"
        self.eval(pick % "maintainer")
        say("Ravi Menon is maintainer on web now")
        self.eval(pick % "")
        say("Ravi Menon has the role of the organization on web again")
        self.assertEqual([(m, p, b) for m, p, b, _a in self.srv.log if "/roles/" in p],
                         [("PUT", "/api/v1/orgs/acme/projects/web/roles/u-ravi", {"role": "maintainer"}), ("DELETE", "/api/v1/orgs/acme/projects/web/roles/u-ravi", None)])
        self.eval("document.querySelector('[data-form=repo]').elements.name.value = 'half typed'")
        fill("rename", name="shopfront")
        say("web is called shopfront now")
        there('[data-form=repo][aria-label="Add a repo to shopfront"]')
        self.assertEqual(self.eval("document.querySelector('[data-form=repo]').elements.name.value"), "half typed")
        self.eval("window.__emit('team.created', {})")
        self.until(lambda _g: self.eval("window.__host.calls.filter(c => c === 'GET /api/v1/orgs/acme').length") > 8, within=8)
        self.assertEqual(self.eval("document.querySelector('[data-form=repo]').elements.name.value"), "half typed", "a re-read keeps what is typed")
        click("[data-delete=new-projects]")
        yes("project")
        away("[data-project=new-projects]")
        fill("team", name="Night crew")
        there("[data-team=new-teams]")
        self.eval("(s => { s.value = 'u-ravi'; s.dispatchEvent(new Event('change')); })(document.querySelector('[data-join=new-teams]'))")
        say("Ravi Menon is on Night crew now")
        there("[data-team=new-teams] [data-leave=u-ravi]")
        click("[data-team=new-teams] [data-leave=u-ravi]")
        away("[data-team=new-teams] [data-leave=u-ravi]")
        click("[data-disband=new-teams]")
        yes("team")
        away("[data-team=new-teams]")
        # who may only read sees it all and changes nothing; a scope to write projects does not offer a project one doesn't own
        self.eval("window.__host.scopes = ['orgs:read']")
        self.go("queue")
        self.go("projects")
        self.assertEqual(self.eval("document.querySelectorAll('#view select, #view form, #view [data-delete], #view [data-disband], #view [data-leave]').length"), 0)
        self.srv.data["acme"]["org_projects"][0]["role"] = "maintainer"
        self.eval("window.__host.scopes = ['orgs:read', 'projects:write']")
        self.go("queue")
        self.go("projects")
        click("[data-open=web]")
        there("[data-repo=r-new]")
        self.assertEqual(self.eval("document.querySelectorAll('#view [data-delete=web], #view [data-project-role], #view [data-form=repo], #view [data-form=rename]').length"), 0)

    def test_the_pipeline_is_steered_from_its_page_where_a_machine_takes_orders(self):  # T-12761
        ms = self.srv.data["acme"]["machines"]
        ms[0]["orders"], ms[0]["queue"] = ["raise", "hold", "release", "merge", "pause"], next(m.pop("queue") for m in ms if m.get("queue"))
        ms[0]["lanes"][0].update(stage="blocked", why="waits for the owner's word on the price")
        ms[0]["lanes"][1].update(stage="review", train=None)
        ms[0]["held"] = [{"id": "T-250", "title": "Gift wrap", "project": "shop"}, {"id": ms[0]["lanes"][0]["task"], "title": "it has a lane", "project": ms[0]["lanes"][0]["project"]}]
        first, blocked, built = ms[0]["queue"][0], ms[0]["lanes"][0]["task"], ms[0]["lanes"][1]["task"]
        started = {"machine": "m9", "machine_name": "loft", "action": "merge", "project": "shop", "task": "T-7", "by": "Sam", "at": ms[0]["last_report_at"], "state": "started", "output": None}
        self.srv.data["acme"]["orders"] = [dict(started, id="up", machine_state="online"), dict(started, id="away", machine_state="offline")]
        self.open(SIZES[1])
        self.go("pipeline")
        names = lambda sel: self.eval("[...document.querySelectorAll('#view %s [data-order]')].map(b => b.dataset.order)" % sel)
        self.assertEqual(names(f'[data-pipe-lane="{blocked}"]'), ["release"], "nothing to merge there yet")
        self.assertEqual(names(f'[data-pipe-lane="{built}"]'), ["hold", "merge"])
        self.assertIn("waits for the owner's word", self.eval("document.querySelector('[data-why]').textContent"))
        self.assertEqual(names(f'[data-pipe-next="{first["id"]}"]'), ["raise", "hold"], "lower is not on this machine's list")
        self.assertEqual(names('[data-pipe-machine]:nth-child(2)'), [], "a machine that takes none")
        self.assertEqual(self.eval("[...document.querySelectorAll('[data-pipe-held]')].map(e => e.dataset.pipeHeld)"), ["T-250"], "the other one is a lane above")
        self.assertEqual(names('[data-pipe-held="T-250"]'), ["release"], "a held task with no lane was gone from the page")
        self.assertEqual(self.eval("['up', 'away'].map(i => document.querySelector(`[data-given=${i}]`).firstElementChild.textContent.trim())"),
                         ["started", "started, the machine is offline"])
        posts = lambda: [(p, b) for p, b in self.posts("/api/v1/orgs/acme/machines/") if p.endswith("/orders")]
        path = "/api/v1/orgs/acme/machines/%s/orders" % ms[0]["id"]
        self.eval(f"document.querySelector('[data-pipe-next=\"{first['id']}\"] [data-order=raise]').click()")
        got = self.until(lambda g: any("Move up was sent to studio" in s for s in g.get("status", [])))
        self.assertEqual(posts(), [(path, {"action": "raise", "project": first["project"], "task": first["id"]})])
        self.until(lambda _g: self.eval("document.querySelectorAll('[data-given]').length === 3"))
        self.eval(f"document.querySelector('[data-pipe-lane=\"{built}\"] [data-order=merge]').click()")
        self.assertIn(built, self.eval("document.querySelector('[data-dialog=order]').innerText"))
        self.eval("document.querySelector('[data-dialog=order] [data-cancel]').click()")
        self.assertEqual(len(posts()), 1, "cancel sends nothing")
        self.eval("document.querySelector('[data-pipe-next=\"T-242\"] [data-order=hold]').click()")
        got = self.until(lambda g: g.get("alert"))
        self.assertIn("has no such task", " ".join(got["alert"]))
        self.eval("window.__host.scopes = ['orgs:read', 'deploy:run']")
        self.go("queue")
        self.go("pipeline")
        self.assertNotIn("merge", names(""), "an order this member may not give is not offered")
        self.eval("window.__host.scopes = ['orgs:read']")
        self.go("queue")
        self.go("pipeline")
        self.assertEqual(names(""), [])

    def test_long_lists_are_drawn_a_page_at_a_time(self):
        """A full fleet has 150,000 sessions and 60,000 queued tasks: drawn at once they stopped the page."""
        ms = self.srv.data["acme"]["machines"]
        ms[0]["sessions"] = [{"id": "s%d" % i, "project": "p", "context_pct": i % 90} for i in range(130)]
        ms[1]["sessions"] = [{"id": "z%d" % i, "project": "p"} for i in range(40)]
        ms[0]["queue"] = [{"id": "T-9%d" % i, "title": "t"} for i in range(230)]
        ms[0]["lanes"] = [{"task": "L-%d" % i, "stage": "in train", "train": {"id": "tr-%d" % (i % 120 if i > 150 else 0)}} for i in range(400)]
        ms[0]["trains"] = []
        self.open(SIZES[1])
        for name, row, total, more in (("sessions", "[data-session]", 170, 70), ("queue", "[data-queue-task]", None, 100), ("trains", "[data-train]", None, 21)):
            with self.subTest(view=name):
                self.go(name)
                count = "document.querySelectorAll('#view %s').length" % row
                first = self.eval(count)
                self.assertEqual(first, 100)
                self.assertIn("Show %d more" % more, self.eval("document.querySelector('#view [data-more]').textContent"))
                self.eval("document.querySelector('#view [data-more]').click()")
                self.until(lambda _g: self.eval(count) == first + more)
        self.assertEqual(self.eval("Math.max(...[...document.querySelectorAll('#view .fv-members')].map(u => u.children.length))"), 100)
        self.go("sessions")
        self.assertIn("40 sessions further down the list", self.eval("document.getElementById('view').innerText"))

    def test_a_revoked_machines_usage_is_removed_from_the_costs_page(self):
        # two that share a name: only the id says which one goes, and it goes for good
        self.srv.data["acme"]["revoked"] = [{"id": "mgone", "name": "old-box", "rows": 1204}, {"id": "mtwin", "name": "old-box", "rows": 1},
                                            {"id": "mlong", "name": "W" * 64, "rows": 1}]
        self.open(SIZES[1])
        self.go("costs")
        whole = "e => e.textContent === e.closest('li').dataset.gone && e.scrollWidth <= e.clientWidth + 1 && e.getBoundingClientRect().right <= innerWidth"
        self.assertEqual(self.eval(f"[...document.querySelectorAll('[data-gone] [data-id]')].map({whole})"),
                         [True] * 3, "the id is never cut, on a phone and after a long name")
        self.eval("document.querySelector('[data-forget=mtwin]').click()")
        self.assertIn("1 usage row,", self.eval("document.querySelector('[data-dialog=forget]').innerText"))
        self.eval("document.querySelector('[data-dialog=forget] [data-cancel]').click()")
        self.until(lambda _g: self.eval("!document.querySelector('[data-dialog]')"))
        self.eval("document.querySelector('[data-forget=mgone]').click()")
        asked_of = self.eval("document.querySelector('[data-dialog=forget]').innerText")
        for part in ("old-box", "mgone", "1,204 usage rows"):
            self.assertIn(part, asked_of)
        self.eval("document.querySelector('[data-dialog=forget] [data-cancel]').click()")
        asked = lambda: [p for m, p, *_ in self.srv.log if m == "DELETE"]
        self.assertEqual(asked(), [], "cancel sends nothing")
        self.eval("document.querySelector('[data-forget=mgone]').click(); document.querySelector('[data-dialog=forget] [data-confirm]').click()")
        got = self.until(lambda g: any("Removed 12 usage rows of old-box" in s for s in g.get("status", [])))
        self.assertEqual(asked(), ["/api/v1/orgs/acme/machines/mgone/usage"])
        self.until(lambda _g: self.eval("!document.querySelector('[data-gone=mgone]')"))
        self.clean(got, "costs after a removal")

    def test_only_who_may_remove_a_machines_usage_sees_the_button(self):
        self.srv.data["acme"]["revoked"] = [{"id": "m%03d" % i, "name": "box-%d" % i, "rows": 3} for i in range(130)]
        self.open(SIZES[0])
        for scopes, buttons in ((["orgs:read"], 0), (None, 0), (["orgs:read", "tokens:admin"], 100)):
            with self.subTest(scopes=scopes):
                self.eval(f"window.__host.scopes = {json.dumps(scopes)}; location.hash = '#sessions'")
                self.go("sessions")
                self.go("costs")
                self.assertEqual(self.eval("[document.querySelectorAll('[data-gone]').length, document.querySelectorAll('[data-forget]').length]"),
                                 [100, buttons])
        self.assertIn("showing 100 of 130", self.eval("document.getElementById('view').innerText"))
        self.eval("document.querySelector('#view [data-more]').click()")
        self.until(lambda _g: self.eval("document.querySelectorAll('[data-gone]').length") == 130)

    def test_asks_past_a_hundred_are_said_and_can_be_shown(self):
        ms = self.srv.data["acme"]["machines"]
        for m, n in zip(ms, (60, 60)):
            m["asks"] = [{"id": "%s-%d" % (m["id"], i), "text": "yes?"} for i in range(n)]
        self.open(SIZES[0])
        self.go("queue")
        count = "document.querySelectorAll('#view [data-ask]').length"
        self.assertEqual(self.eval(count), 100)
        self.assertIn("showing 100 of 120", self.eval("document.getElementById('view').innerText"))
        self.assertEqual(self.eval("document.querySelector('#view [data-more]').textContent"), "Show 20 more")
        self.eval("document.querySelector('#view [data-more]').click()")
        self.until(lambda _g: self.eval(count) == 120)

    def test_a_machine_named_anew_between_two_pages_is_one_machine(self):
        self.open(SIZES[0])
        got = self.eval("""SampoFactory.everyMachine(async p => p.includes("after") ? {machines: [{id: "a", name: "zed"}, {id: "c"}]}
            : {machines: [{id: "a", name: "abe"}, {id: "b"}], next: "b"}, "/x").then(ms => [ms.map(m => m.id + (m.name || "")), !!ms.cut])""")
        self.assertEqual(got, [["b", "azed", "c"], False])

    def test_a_list_of_machines_that_is_cut_says_so(self):
        self.open(SIZES[0])
        said = "[...document.querySelectorAll('#view [data-cut]')].filter(e => !e.hidden).map(e => e.textContent)"
        self.go("sessions")
        self.assertEqual(self.eval(said), [])
        self.eval("SampoFactory.MACHINES_MOST = 2")
        self.srv.data["acme"]["next"] = "more"
        n = len(self.srv.data["acme"]["machines"])
        for name in ("lanes", "floor"):
            with self.subTest(view=name):
                self.go(name)
                self.assertEqual(self.eval(said), [f"Only the first {n} machines are read: the list is cut there."])

    def test_a_session_list_with_a_bad_field_still_renders(self):
        self.srv.data["acme"]["machines"][0]["sessions"] = "oops"  # a non-array field from one machine's report
        self.open(SIZES[0])
        got = self.go("sessions")
        self.assertEqual(got.get("state"), "ready", got.get("alert"))
        self.clean(got, "sessions with a bad field")

    def test_a_non_json_answer_is_an_error_not_an_empty_view(self):
        self.srv.html.add("machines")  # the hub answers 200 with a login page
        self.open(SIZES[0])
        got = self.go("sessions")
        self.assertEqual(got.get("state"), "error", got)
        self.assertNotIn("No machine has reported yet", got["text"])

    def test_an_ask_is_listed_on_the_queue_page_with_no_way_to_answer_there(self):  # T-10555
        self.open(SIZES[1])
        self.eval("location.hash = '#queue'")
        ask = "document.querySelector('[data-ask=a1]')"
        self.until(lambda _g: self.eval(f"!!{ask}"))
        self.assertIn("lane land waits at the land stage", self.eval(f"{ask}.innerText"))
        self.assertEqual(self.eval(f"{ask}.querySelectorAll('button, a, input, form').length"), 0)

    def test_a_provider_is_added_and_probed_from_the_page_and_its_key_never_shows(self):
        for size in SIZES:
            where = f"{size[0]} wide"
            self.setUp_data()
            self.open(size)
            self.go("providers")
            kinds = self.eval("Array.from(document.querySelectorAll('#view form[data-form=\"provider\"] select[name=kind] option')).map(o => o.value)")
            self.assertEqual(sorted(kinds), sorted(["anthropic", "openai", "openrouter", "litellm", "ollama", "llamacpp",
                                                    "vllm", "compatible"]), where)
            field = self.eval("(() => { const k = document.querySelector('#view form[data-form=\"provider\"] [name=key]'); "
                              "return k ? [k.type, k.autocomplete] : null; })()")
            self.assertEqual(field, ["password", "off"], f"{where}: the key field hides what is typed")
            self.assertEqual(self.fill("provider", {"kind": "openrouter", "name": "router", "key": KEY}), "sent", where)
            got = self.until(lambda g: g.get("rows", {}).get("provider") == 4)
            sent = [b for _p, b in self.posts("/api/v1/orgs/acme/providers")]
            self.assertEqual(len(sent), 1, where)
            self.assertEqual((sent[0]["kind"], sent[0]["name"], sent[0]["key"]), ("openrouter", "router", KEY), where)
            self.assertIn("router", got["text"], where)
            self.assertNotIn(KEY, got["html"], f"{where}: the key is in the page after it was sent")
            self.assertNotIn(KEY, got["values"], f"{where}: the key field still holds the key")
            self.assertTrue(any("router" in s for s in got["status"]), f"{where}: the add is confirmed")
            self.eval("document.querySelector('#view button[data-probe]').click()")
            got = self.until(lambda g: "118" in g.get("text", ""))
            self.assertIn("118", got["text"], f"{where}: the probe's latency is shown")
            self.assertTrue(self.posts("/api/v1/orgs/acme/providers/pvanth00w0rk/probe"), where)
            self.clean(got, where)

    def test_a_taken_provider_name_shows_the_hubs_reason_and_drops_the_key(self):
        self.open(SIZES[0])
        self.go("providers")
        self.fill("provider", {"kind": "anthropic", "name": "anthropic-work", "key": KEY})
        got = self.until(lambda g: g.get("alert"))
        self.assertTrue(any("anthropic-work" in a for a in got["alert"]), got["alert"])
        self.assertEqual(got["rows"]["provider"], 3)
        self.assertNotIn(KEY, got["html"])
        self.assertNotIn(KEY, got["values"], "a refused add clears the key too: it is typed again, never kept")
        self.clean(got, "taken name", allow=("409",))


if __name__ == "__main__":
    unittest.main()
