"""T-10515: the factory hub's web page (plugin/web/factory) under the live page's strict CSP. Static checks on its three
files, then a stand-in hub (the Design's /api/v1 routes, bearer tokens, an HttpOnly cookie swap, a server-sent event
stream that drops once) and a real Chromium at 1280 and 390 wide in the dark and light schemes: sign in with a token,
an organization tree, the machine list, an event that reaches the list after a reconnect with Last-Event-ID, no console
error and no CSP violation. The colors are the live page's modern tokens (plugin/web/live/live.css), both schemes."""
import json
import os
import queue
import re
import secrets
import sys
import threading
import time
import unittest
import unittest.mock
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse

from helpers import PLUGIN, headless_chrome

WEB = os.path.join(PLUGIN, "web", "factory")
LIVE_CSS = os.path.join(PLUGIN, "web", "live", "live.css")
FILES = ("index.html", "factory.css", "factory.js", "looks.css", "looks.js", "hero.js", "floor-looks.js")
TYPES = {".html": "text/html; charset=utf-8", ".css": "text/css; charset=utf-8", ".js": "text/javascript; charset=utf-8",
         ".svg": "image/svg+xml", ".woff2": "font/woff2"}
FLAT = r"[A-Za-z0-9_-][A-Za-z0-9._-]*"
SHELL = ("signin", "token", "signin-go", "signin-error", "app", "nav", "org-pick", "scheme-btn", "look-pick", "signout", "view", "link")
WIDE, PHONE = (1280, 800), (390, 844)
# T-12210: the served pages (the sign-in, then each view of the shell) at 1440 and 390 wide in both schemes, committed
# as PNGs under design/shots/served and re-shot by test_the_served_pages_reshoot_to_the_committed_sizes.
SERVED_DIR = os.path.join(WEB, "design", "shots", "served")
# the recorded lane events the stand-in hub folds into the work tree (T-10619)
TREE_STREAM = [{"ts": "2026-12-01T09:00:00Z", "kind": "lane.new", "lane": "api-1", "task": "T-2001", "stage": "build"},
               {"ts": "2026-12-01T09:20:00Z", "kind": "lane.commit", "lane": "api-1", "sha": "a1b2c3d", "subject": "T-2001: the route"},
               {"ts": "2026-12-01T09:45:00Z", "kind": "lane.new", "lane": "web-1", "task": "T-2002", "stage": "review"},
               {"ts": "2026-12-01T10:10:00Z", "kind": "lane.land", "lane": "api-1"}]
SERVED_PAGES = ("signin", "org", "machines", "sessions", "tasks", "lanes", "trains", "claims", "costs", "deployments",
                "providers", "projects", "pipeline", "queue")
SERVED_SIZES = ((1440, 900), (390, 844))
SERVED_SCHEMES = ("dark", "light")
# T-12280: one shot of the Floor per look, scheme and width, committed under design/shots/looks; FACTORY_LOOK_SHOTS=DIR
# re-shoots them (LooksShots) and LooksFiles checks the committed set
LOOK_SHOTS_DIR = os.path.join(WEB, "design", "shots", "looks")
# The hub paths the page calls, with ids as {}: the follow-up that builds them on the hub reads this list.
API = {"/api/v1/me", "/api/v1/session", "/api/v1/orgs", "/api/v1/orgs/{}", "/api/v1/orgs/{}/machines", "/api/v1/orgs/{}/usage", "/api/v1/events"}

OWNER = "sft_" + "q" * 40  # what an issued secret looks like; the stand-in only compares it
NW, TERN = "k3v9q2m8x4za", "p7d2w5n1c6rb"  # 12-character lowercase base32 ids, as store.new_id makes them
LANDING = "#/orgs/-/organization"  # no such org: the page keeps the view and picks the first org (factory.js route())
HOSTILE = "Sam <img src=x id=pwn onerror=alert(1)>"  # a member name the page must show as text


def text(name, folder=WEB):
    with open(os.path.join(folder, name), encoding="utf-8") as f:
        return f.read()


def live_tokens():
    """{scheme: {alias: hex}}: the shell's colour aliases (factory.css, the live page's names) whose value is a design
    token's hex (plugin/web/factory/design/tokens.json, the theme of each scheme). T-12210: the page's colours are the
    design system's now; the names the live page used stay, and each must resolve to the same colour in both schemes."""
    with open(os.path.join(PLUGIN, "web", "factory", "design", "tokens.json"), encoding="utf-8") as f:
        theme = json.load(f)["theme"]
    css, looks = text("factory.css"), text("looks.css")
    out = {}
    for scheme, selector in (("dark", r":root\{"), ("light", r':root\[data-scheme="light"\]\{')):
        block = re.search(selector + r"([^{}]*)\}", css).group(1)
        roles = {k: v["$value"] for k, v in theme[scheme].items() if not k.startswith("$")}
        # T-13761: glass, the look the page starts on, declares its own theme (its concept's green glass on a near-black
        # ground, not the design system's navy), so the live page's colours are the tokens overlaid by that block
        own = re.search(r':root\[data-look="glass"\]\[data-fx-theme="%s"\]\{([^{}]*)\}' % scheme, looks)
        if own:
            roles.update(dict(re.findall(r"--fx-([a-z0-9-]+):(#[0-9A-Fa-f]{3,8})\b", own.group(1))))
        pairs = re.findall(r"(--[\w-]+):var\(--fx-([a-z0-9-]+)\)", block)
        out[scheme] = {name: roles[role] for name, role in pairs if role in roles and roles[role].startswith("#")}
    return out


def norm(value):
    return re.sub(r"\s+", "", value or "").lower()


def machines():
    m = lambda id_, name, online, ago, sess, lanes, q, a, d, os_="Linux 7.3", ver="0.94.2": {
        "id": id_, "name": name, "online": online, "last_report_at": _iso(time.time() - ago), "os": os_, "version": ver,
        "sessions": [{"id": f"s{i}", "title": f"session {i}"} for i in range(sess)],
        "lanes": [{"task": f"T-{100 + i}", "stage": "building"} for i in range(lanes)],
        "tasks": {"queued": q, "active": a, "done_today": d}}
    return {NW: [m("a1b2c3d4e5f6", "studio", True, 4, 3, 5, 12, 3, 140),
                 m("g7h8i9j0k1l2", "build-1", True, 9, 1, 2, 0, 1, 61),
                 m("m3n4o5p6q7r8", "build-2", True, 12, 2, 1, 4, 1, 33),
                 m("s9t0u1v2w3x4", "build-3", False, 7300, 0, 0, 2, 0, 18, "macOS 16.2")],
            TERN: [m("y5z6a7b8c9d0", "ci-1", True, 20, 1, 1, 6, 1, 9)]}


def _iso(t):
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(t))


ORGS = {
    NW: {"org": {"id": NW, "slug": "northwind", "name": "Northwind Labs"},
         "teams": [{"id": "t1t1t1t1t1t1", "name": "Platform", "members": [
                       {"id": "u1u1u1u1u1u1", "name": "Ada Park", "role": "owner"},
                       {"id": "u2u2u2u2u2u2", "name": "Ravi Menon", "role": "maintainer"}]},
                   {"id": "t2t2t2t2t2t2", "name": "Web", "members": [
                       {"id": "u3u3u3u3u3u3", "name": "Lena Ortiz", "role": "member"},
                       {"id": "u4u4u4u4u4u4", "name": HOSTILE, "role": "viewer"}]}],
         "projects": [{"id": "j1j1j1j1j1j1", "name": "sampo", "repos": [
                          {"id": "r1r1r1r1r1r1", "name": "sampo", "url": "git@git.northwind.test:platform/sampo.git",
                           "default_branch": "main"},
                          {"id": "r2r2r2r2r2r2", "name": "sampo-docs", "url": "git@git.northwind.test:platform/docs.git",
                           "default_branch": "main"}]},
                      {"id": "j2j2j2j2j2j2", "name": "atlas", "repos": [
                          {"id": "r3r3r3r3r3r3", "name": "atlas-api", "url": "git@git.northwind.test:web/atlas-api.git",
                           "default_branch": "trunk"}]}]},
    TERN: {"org": {"id": TERN, "slug": "tern", "name": "Tern Robotics"},
           "teams": [{"id": "t3t3t3t3t3t3", "name": "Ops", "members": [{"id": "u5u5u5u5u5u5", "name": "Mia Chen", "role": "admin"}]}],
           "projects": [{"id": "j3j3j3j3j3j3", "name": "rover", "repos": [
               {"id": "r4r4r4r4r4r4", "name": "rover-fw", "url": "git@git.tern.test:rover/fw.git", "default_branch": "main"}]}]},
}
ME = {"member": {"id": "u1u1u1u1u1u1", "name": "Ada Park", "email": "ada@northwind.test"},
      "orgs": [{"id": NW, "slug": "northwind", "name": "Northwind Labs", "role": "owner"},
               {"id": TERN, "slug": "tern", "name": "Tern Robotics", "role": "viewer"}],
      "scopes": ["orgs:read", "orgs:write", "projects:write", "deploy:run", "tokens:admin"]}


class Files(unittest.TestCase):
    """What the CSP and the offline promise need, read from the files themselves."""

    def test_a_failed_browser_or_listener_still_releases_the_hub(self):
        import contextlib
        from unittest import mock
        from sampo import shot
        for failure in ("listener", "open", "close"):
            page = Page()
            page.browser = "fixture"
            with self.subTest(failure=failure), mock.patch.object(sys.modules[__name__], "ThreadingHTTPServer") as server, \
                    mock.patch.object(threading, "Thread") as listener, mock.patch.object(shot, "shared") as shared, \
                    mock.patch.object(shot, "load"):
                srv = server.return_value
                shared.return_value.on = {}
                if failure == "listener":
                    listener.return_value.start.side_effect = OSError(failure)
                elif failure == "open":
                    shared.side_effect = OSError(failure)
                else:
                    shared.return_value.close.side_effect = OSError(failure)
                opened = False
                with self.assertRaisesRegex(OSError, failure), contextlib.ExitStack() as stack:
                    page.addCleanup = stack.callback
                    page.open(PHONE, "dark")
                    opened = True
                self.assertEqual(opened, failure == "close")
                srv.server_close.assert_called_once_with()
                if failure == "listener":
                    srv.shutdown.assert_not_called()  # without a serving thread this would block forever
                    shared.assert_not_called()
                else:
                    self.assertTrue(srv.stop.is_set())
                    srv.shutdown.assert_called_once_with()

    def test_every_tag_that_loads_code_or_style_carries_the_nonce(self):
        page = text("index.html")
        tags = re.findall(r"<(?:script|style)\b[^>]*>|<link\b[^>]*\bstylesheet\b[^>]*>", page, re.I)
        self.assertTrue(tags)
        for tag in tags:
            self.assertIn('nonce="__NONCE__"', tag, tag)
        for tag in re.findall(r"<script\b[^>]*>", page, re.I):
            self.assertRegex(tag, rf'\bsrc="/static/{FLAT}\.js"', "scripts load from /static, never inline")
        for url in re.findall(r'(?:src|href)="(/static/[^"]+)"', page):
            self.assertRegex(url[len("/static/"):], rf"^{FLAT}$", "the hub serves flat names only")
            self.assertTrue(os.path.isfile(os.path.join(WEB, url[len("/static/"):])), url)

    def test_no_inline_handlers_style_attributes_or_script_urls(self):
        page = text("index.html")
        self.assertNotRegex(page, r"(?i)\son[a-z]+\s*=", "an inline handler breaks under the CSP")
        self.assertNotRegex(page, r"(?i)\sstyle\s*=", "a style attribute breaks under the CSP")
        self.assertNotIn("javascript:", page.lower())

    def test_no_external_urls_anywhere(self):
        for name in FILES:
            body = text(name).replace("http://www.w3.org/2000/svg", "")  # a namespace name, never fetched
            for pat in (r"(?i)\bhttps?://", r"(?i)url\(\s*['\"]?//", r"(?i)(?:src|href)\s*=\s*['\"]//", r"(?i)@import"):
                self.assertNotRegex(body, pat, f"{name}: everything works offline")

    def test_the_script_stays_inside_the_csp_and_builds_text_not_markup(self):
        js = text("factory.js")
        for pat in (r"\beval\s*\(", r"\bnew\s+Function\b", r"\.innerHTML\b", r"\.outerHTML\b", r"insertAdjacentHTML",
                    r"document\.write", r"setAttribute\(\s*['\"]style", r"set(?:Timeout|Interval)\(\s*['\"`]",
                    r"\bDOMParser\b", r"createContextualFragment"):
            self.assertNotRegex(js, pat)

    def test_the_sign_in_names_no_command_the_cli_lacks(self):
        self.assertNotIn("sampo factory token", text("index.html"), "the lede must not send a user to a command that does not exist")

    def test_a_request_still_ends_where_abort_signal_timeout_is_missing(self):
        js = text("factory.js")
        self.assertRegex(js, r"if \(AbortSignal\.timeout\) return AbortSignal\.timeout\(ms\);")  # the fast path stays
        self.assertRegex(js, r"setTimeout\(\(\) => c\.abort\(\), ms\)", "the fallback aborts on the same timeout")

    def test_the_token_never_reaches_script_storage(self):
        js = text("factory.js")
        self.assertNotRegex(js, r"document\.cookie\s*=", "the session cookie is the hub's, HttpOnly")
        self.assertNotIn("sessionStorage", js)
        for key in re.findall(r"localStorage\.setItem\(\s*([^,]+),", js):
            self.assertNotIn("token", key.lower(), key)

    def test_the_shell_has_its_elements(self):
        page = text("index.html")
        for el in SHELL:
            self.assertRegex(page, rf'\bid="{el}"', el)
        self.assertRegex(page, r'<input\b[^>]*\bid="token"[^>]*\btype="password"', "the token is typed hidden")
        self.assertRegex(page, r'<input\b[^>]*\bid="token"[^>]*\bautocomplete="off"')
        self.assertRegex(page, r'\bid="signin-error"[^>]*\brole="alert"')
        self.assertRegex(page, r'<html\b[^>]*\blang="en"')
        self.assertRegex(page, r'<meta\b[^>]*name="viewport"')

    def test_the_page_calls_only_the_hub_paths_on_record(self):
        js = text("factory.js")
        paths = set(re.findall(r"""["'`](/api/v1/[^"'`?]*)""", js))
        self.assertTrue(paths)
        shaped = {re.sub(r"\$\{[^}]*\}", "{}", p).rstrip("/") for p in paths}
        self.assertLessEqual(shaped, API, "a path the hub does not serve")

    def test_every_live_color_token_is_declared_for_both_schemes(self):
        # the names either scheme draws from a token (T-12696: light mixes gold and green darker, so it names fewer)
        css, live = text("factory.css"), live_tokens()
        names = live["light"].keys() | live["dark"].keys()
        self.assertIn("--gold", names)
        self.assertGreater(len(names), 20)
        for name in names:
            self.assertGreaterEqual(len(re.findall(rf"{re.escape(name)}\s*:", css)), 2, f"{name}: dark and light")


def _ago(seconds):
    return _iso(time.time() - seconds)


def fixture_machines():
    """A busy org's fleet in the shape the views read (flat fields) and the machine page reads (report): sessions with a
    context fill, lanes on a train, task counts. Fixture data for the screens only; the tests above keep machines()."""
    def sess(i, project, task, model, ctx, seen):
        return {"id": f"s{i}", "title": f"session {i}", "project": project, "task": task, "model": model,
                "context_pct": ctx, "seen": _ago(seen)}

    def lane(task, title, stage, step, model, started, train=None):
        out = {"task": task, "title": title, "stage": stage, "step": step, "model": model, "project": "sampo",
               "started": _ago(started)}
        if train:
            out["train"] = {"id": train["id"]}  # the hub's lane carries its train's id only; the train rides at the report's top
        return out

    tr1 = {"id": "tr-41", "state": "running", "round": 2, "started": _ago(1800), "gates": {"done": 6, "total": 9}}
    tr2 = {"id": "tr-40", "state": "green", "round": 1, "started": _ago(5400), "gates": {"done": 9, "total": 9}}
    tasks = lambda q, a, b, d: {"queued": q, "active": a, "blocked": b, "done_today": d}
    specs = [
        ("a1b2c3d4e5f6", "studio", True, 4, "Linux 7.3", "0.94.2",
         [sess(1, "sampo", "T-131", "claude-opus-5-5", 42, 3), sess(2, "sampo", "T-128", "claude-sonnet-5", 83, 11),
          sess(3, "atlas", "T-143", "claude-opus-5-5", 17, 40)],
         [lane("T-141", "The basket keeps its rows when the page is loaded again", "in train", "landing", "claude-opus-5-5", 900, tr1),
          lane("T-131", "Search box on the catalogue page", "building", "design", "claude-opus-5-5", 300),
          lane("T-128", "A refund of zero is recorded as a refund by mistake", "review", "audit", "claude-sonnet-5", 620),
          lane("T-136", "A weekly summary for the owner of the shop", "parked", "waiting", "claude-sonnet-5", 4000)],
         tasks(12, 3, 1, 9)),
        ("g7h8i9j0k1l2", "build-1", True, 9, "Linux 7.3", "0.94.2",
         [sess(4, "sampo", "T-140", "claude-opus-5-5", 66, 9)],
         [lane("T-140", "Gift notes on an order, seen by the packer alone", "building", "build", "claude-opus-5-5", 240),
          lane("T-138", "Product images in the size they are shown", "in train", "gating", "claude-sonnet-5", 1500, tr1)],
         tasks(2, 1, 0, 4)),
        ("m3n4o5p6q7r8", "build-2", True, 12, "Linux 7.3", "0.94.2",
         [sess(5, "rover", "T-117", "claude-sonnet-5", 24, 12), sess(6, "sampo", "T-119", "claude-sonnet-5", 58, 60)],
         [lane("T-130", "Opening hours that the shop can edit in the web page", "blocked", "needs a decision", "claude-sonnet-5", 2600),
          lane("T-119", "Every order writes a row with its total", "in train", "landed", "claude-opus-5-5", 5000, tr2)],
         tasks(4, 0, 1, 1)),
        ("s9t0u1v2w3x4", "build-3", False, 7300, "macOS 16.2", "0.94.2", [], [], tasks(2, 0, 0, 0)),
    ]
    out = []
    for id_, name, online, ago, os_, ver, sessions, lanes, tk in specs:
        state = "online" if online else "offline"
        out.append({"id": id_, "name": name, "state": state, "online": online, "os": os_, "version": ver,
                    "last_seen": _ago(ago), "last_report_at": _ago(ago), "sessions": sessions, "lanes": lanes, "tasks": tk,
                    "trains": [{"id": t["id"], "state": t["state"], "started": t["started"]} for t in (tr1, tr2)
                               if any((l.get("train") or {}).get("id") == t["id"] for l in lanes)]})
    out[0].update(fixture_feeds())  # T-13761: the newest machine's overview feeds, as web._machines gives them
    return out


# the committed shots draw this fixture: its rows are a made-up shop's, never this project's own ids, titles or machines
SHOP_QUEUE = ("The help page links to a chapter that moved", "The export button stays grey after an export", "A long name covers the price",
              "The clock is an hour late after the change in spring", "The map draws two pins for one shop")


def fixture_feeds():
    """T-13761: the overview feeds a machine row carries (live.feeds through machines.FEEDS): landings, spend, the week,
    the focus task, the guard and the queue."""
    hour = int(time.time() // 3600) * 3600
    return {
        "landed": {"window_h": 24, "lanes": 5, "trains": 2, "left_out": 1, "min_per_lane": 96,
                   "recent_trains": [{"at": _ago(3900), "lanes": 1, "left_out": 1, "seconds": 1260, "gate_s": 840},
                                     {"at": _ago(18300), "lanes": 4, "left_out": 0, "seconds": 2040, "gate_s": 1500}],
                   "landings": [{"at": _ago(3600 * h + 300), "tasks": [t]} for h, t in
                                ((20, "T-102"), (14, "T-107"), (9, "T-112"), (5, "T-121"), (1, "T-125"))]},
        "spend_day": {"day": time.strftime("%Y-%m-%d"), "usd": 42.71, "cap": 100.0, "pooled": 2,
                      "hourly": [round(0.4 + (i % 5) * 0.9, 2) for i in range(24)], "hour0": _iso(hour - 23 * 3600)},
        "allowance": {"used": 38.0, "gone": 0.41, "projected": 92.7, "resets_at": _iso(time.time() + 4 * 86400),
                      "full_at": None, "read_at": _ago(120), "series": [float(i * 2) for i in range(20)]},
        "focus": {"project": "sampo", "id": "T-131", "title": "Search box on the catalogue page", "type": "FEATURE",
                  "tier": "M", "stage": "building", "steps_done": 2, "steps_total": 4, "step_text": "The arrow keys move the pick",
                  "criteria_done": 1, "criteria_total": 3,
                  "criteria": [{"text": "it matches as you type", "ok": True},
                               {"text": "it works with the keyboard alone", "ok": False}]},
        "guard": {"window_s": 3600, "allowed": 1259, "refused": 17, "rules": [{"rule": "brief:path-py", "n": 9}]},
        "queue": [{"id": "T-%d" % (150 + i), "title": SHOP_QUEUE[i], "type": "FIX", "tier": "S", "status": "active",
                   "step": "0/2", "stage": "ready", "project": "sampo"} for i in range(5)],
    }


def fixture_views(org):
    """The org's usage, deployments, environments and providers, as the views read them."""
    now = time.time()
    usage = [{"at": _ago(now % 997 + i * 3600 * (1 + i % 5)), "project": p, "provider": pr, "account": a, "model": m,
              "cost_usd": c, "tokens_in": ti, "tokens_out": to, "rows": 1}
             for i, (p, pr, a, m, c, ti, to) in enumerate([
                 ("sampo", "anthropic", "work", "claude-opus-5-5", 18.42, 1_240_000, 96_000),
                 ("sampo", "anthropic", "work", "claude-sonnet-5", 6.05, 2_900_000, 180_000),
                 ("atlas", "anthropic", "personal", "claude-sonnet-5", 3.7, 880_000, 64_000),
                 ("rover", "openai", "work", "gpt-5", 2.18, 410_000, 22_000),
                 ("sampo", "openrouter", "work", "qwen-3", 0.46, 1_900_000, 40_000),
                 ("atlas", "anthropic", "work", "claude-opus-5-5", 11.9, 780_000, 61_000)])]
    deps = [{"id": f"d{i}", "project": p, "env": e, "ref": r, "status": s, "target": {"target_kind": k, "target_ref": f"{p}-{e}-01"}, "at": _ago(a),
             "gate": (f"{g} of 4 gates passed" if g else None), "log": lg}
            for i, (p, e, r, s, k, a, g, lg) in enumerate([
                ("sampo", "prod", "v0.94.2", "live", "docker", 3600, 4, ["pulled sampo:0.94.2", "health ok on studio"]),
                ("sampo", "staging", "v0.94.3", "gating", "compose", 900, 2, ["gate: tests 2 of 4"]),
                ("atlas", "edge", "a41f9c2", "building", "systemd", 120, 1, ["building the unit"]),
                ("rover", "prod", "v1.3.0", "failed", "docker", 7200, 3, ["health check failed at step 3"]),
                ("sampo", "prod", "v0.94.1", "rolled_back", "docker", 90000, 4, ["rolled back to v0.94.0"]),
                ("sampo", "staging", "v0.94.4", "queued", "compose", 30, 0, [])])]
    envs = [{"project": "sampo", "name": "prod", "target_kind": "docker", "target_ref": "sampo-prod-01"},
            {"project": "sampo", "name": "staging", "target_kind": "compose", "target_ref": "sampo-staging-01"},
            {"project": "atlas", "name": "edge", "target_kind": "systemd", "target_ref": "atlas-edge-01"},
            {"project": "rover", "name": "prod", "target_kind": "docker", "target_ref": "rover-prod-01"}]
    provs = [{"id": "p1", "kind": "anthropic", "name": "Anthropic, team", "base_url": "https://api.anthropic.com",
              "created_at": _ago(86400 * 30), "models": ["claude-opus-5-5", "claude-sonnet-5"], "latency_ms": 412, "ok": True},
             {"id": "p2", "kind": "openrouter", "name": "OpenRouter, spare", "base_url": "https://openrouter.ai/api",
              "created_at": _ago(86400 * 9), "models": ["qwen-3"], "latency_ms": 1180, "ok": True},
             {"id": "p3", "kind": "ollama", "name": "Ollama, build-2", "base_url": "http://198.51.100.21:11434",
              "created_at": _ago(3600 * 5), "models": [], "latency_ms": None, "ok": False}]
    return {"usage": usage, "deployments": deps, "environments": envs, "providers": provs}


class Hub(BaseHTTPRequestHandler):
    """The hub as the page meets it: / with a fresh nonce under live.py's CSP, /static, and the /api/v1 routes the
    page reads, each behind a bearer token or the session cookie POST /api/v1/session swaps it for."""

    def log_message(self, *a):
        pass

    def send(self, code, body, ctype, headers=()):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("X-Sampo-Api", "1")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Cache-Control", "no-store")
        for k, v in headers:
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(body)

    def json(self, code, obj, headers=()):
        self.send(code, json.dumps(obj).encode(), "application/json", headers)

    def error(self, code, kind, message):
        self.json(code, {"error": {"code": kind, "message": message}})

    def member(self):
        """The signed-in member's id: the bearer token when one is sent (a wrong one is refused even beside a good
        cookie), else the session cookie."""
        auth = self.headers.get("Authorization", "")
        if auth:
            return self.server.tokens.get(auth[len("Bearer "):]) if auth.startswith("Bearer ") else None
        jar = dict(p.strip().split("=", 1) for p in (self.headers.get("Cookie") or "").split(";") if "=" in p)
        return self.server.sessions.get(jar.get("sampo_factory", ""))

    def do_GET(self):
        self.route("GET")

    def do_POST(self):
        self.route("POST")

    def do_DELETE(self):
        self.route("DELETE")

    def route(self, method):
        srv, path = self.server, urlparse(self.path).path
        auth = self.headers.get("Authorization", "")
        with srv.lock:
            srv.log.append((method, path, "bearer" if auth.startswith("Bearer ") else
                            "cookie" if "sampo_factory=" in (self.headers.get("Cookie") or "") else "none"))
        if method == "GET" and path == "/":
            nonce = secrets.token_urlsafe(16)
            body = text("index.html").replace("__NONCE__", nonce).encode()
            csp = (f"default-src 'none'; script-src 'self' 'nonce-{nonce}'; style-src 'self' 'nonce-{nonce}'; "
                   "img-src 'self' data:; font-src 'self'; connect-src 'self'; base-uri 'none'; form-action 'none'; "
                   "frame-ancestors 'none'")
            return self.send(200, body, TYPES[".html"], [("Content-Security-Policy", csp)])
        if method == "GET" and path.startswith("/static/"):
            name = path[len("/static/"):]
            ext = os.path.splitext(name)[1]
            if re.fullmatch(FLAT, name) and ext in TYPES and os.path.isfile(os.path.join(WEB, name)):
                if getattr(srv, "no_pages", False) and re.fullmatch(r"page-[a-z-]+\.js", name):
                    return self.send(200, b"/* T-13761: no look page here: the Overview keeps the Fleet hero */", TYPES[ext])
                with open(os.path.join(WEB, name), "rb") as f:
                    return self.send(200, f.read(), TYPES[ext])
            return self.send(404, b"", "text/plain")
        if path == "/favicon.ico":
            return self.send(204, b"", "text/plain")
        if path == "/api/v1/session":
            return self.session(method)
        who = self.member()
        if not who:
            return self.error(401, "token_invalid", "the token is missing, wrong or expired")
        parts = path.strip("/").split("/")
        if method == "POST" and getattr(self.server, "no_runner", False) and len(parts) >= 5 and parts[4] == "deployments":
            return self.error(503, "no_runner", "this hub has no deploy runner")  # T-13537: a hub with no runner wired
        if method == "POST" and len(parts) == 5 and parts[4] == "environments":  # T-13537: the add form's write
            with srv.lock:
                srv.envs = getattr(srv, "envs", []) + [json.loads(self.rfile.read(int(self.headers.get("Content-Length") or 0)))]
            return self.json(201, {"name": srv.envs[-1]["name"], "target_kind": srv.envs[-1]["target_kind"]})
        if method == "POST" and len(parts) == 7 and parts[4] == "machines" and parts[6] in ("rotate", "revoke"):  # T-11170
            self.rfile.read(int(self.headers.get("Content-Length") or 0))
            with srv.lock:
                srv.acts = getattr(srv, "acts", []) + [(parts[6], parts[5])]
                if parts[6] == "revoke":
                    srv.machines[parts[3]] = [m for m in srv.machines[parts[3]] if m["id"] != parts[5]]
            if parts[6] == "rotate" and getattr(srv, "rotate_go", None):
                srv.rotate_go.wait(60)  # the answer stays on its way until the test lets it go
            return self.json(200, {"machine_id": parts[5], "token": "new-machine-token"} if parts[6] == "rotate" else {"revoked": parts[5]})
        if method != "GET":
            return self.error(405, "method", "read-only stand-in")
        if path == "/api/v1/me":
            return self.json(200, ME)
        if path == "/api/v1/orgs":
            return self.json(200, {"orgs": ME["orgs"]})
        if len(parts) == 4 and parts[:3] == ["api", "v1", "orgs"] and parts[3] in ORGS:
            body = ORGS[parts[3]]
            if getattr(srv, "empty_registry", False):
                body = dict(body, projects=[], teams=[])
            if srv.big and parts[3] == TERN:  # a big org: 90 members in one team
                body = json.loads(json.dumps(body))
                body["teams"][0]["members"] = [{"id": f"b{i:011d}", "name": f"Member {i}", "role": "member"} for i in range(90)]
            if getattr(srv, "showcase", False) and parts[3] == NW:  # the screens: the escape test's member stays out of the shots
                body = json.loads(json.dumps(body))
                for t in body["teams"]:
                    t["members"] = [m for m in t["members"] if m["name"] != HOSTILE]
            return self.json(200, body)
        if len(parts) == 5 and parts[:3] == ["api", "v1", "orgs"] and parts[3] in ORGS and parts[4] == "machines":
            if getattr(srv, "fail_machines", False):  # T-12696: a machines reply that fails, for the hero's no-draw path
                return self.json(500, {"error": {"code": "unavailable", "message": "the machines are down"}})
            if getattr(srv, "hang_machines", None) is not None and srv.hang_machines.is_set():
                if srv.stop.wait(40):  # an aborted connection is closed before teardown
                    return
            with srv.lock:
                rows = json.loads(json.dumps(srv.machines[parts[3]]))
            if getattr(srv, "showcase", False):  # T-12761: the Pipeline page with its buttons
                rows = [dict(m, orders=["raise", "lower", "hold", "release", "merge", "pause", "resume"], held=[{"id": "T-250", "title": "Gift wrap", "project": "atlas"}]) for m in rows]
            return self.json(200, {"machines": rows, "next": getattr(srv, "next", None)})
        if len(parts) == 5 and parts[:3] == ["api", "v1", "orgs"] and parts[3] in ORGS and parts[4] in ("members", "orders"):
            who = [{"id": "u-ada", "name": "Ada Park", "role": "owner"}, {"id": "u-ravi", "name": "Ravi Menon", "role": "viewer"}]
            given = [{"id": "o%d" % i, "machine": "m1", "machine_name": "build-1", "action": "hold", "task": "T-133", "by": "Ada Park", "at": _ago(60), "state": state,
                      "output": "T-133 is held"} for i, state in enumerate(("waiting", "sent", "started", "done", "failed", "not taken", "no answer", "withdrawn"))]
            return self.json(200, {"members": who} if parts[4] == "members" else {"orders": given})
        if len(parts) == 5 and parts[:3] == ["api", "v1", "orgs"] and parts[3] in ORGS and parts[4] == "claims":
            held = [{"key": "T-133", "name": "studio", "at": _ago(900), "expired": False}]  # the Claims view's one read
            return self.json(200, {"projects": [{"id": "p1", "name": "atlas", "claims": held, "error": None}]
                                   if getattr(srv, "fixtures", False) else []})
        if len(parts) == 5 and parts[:3] == ["api", "v1", "orgs"] and parts[3] in ORGS and parts[4] in ("usage", "deployments",
                                                                                                    "environments", "providers"):
            if parts[4] == "usage" and getattr(srv, "hang_usage", None) is not None and srv.hang_usage.is_set():
                if srv.stop.wait(40):
                    return
            if getattr(srv, "fixtures", False):  # the screens' fleet: the other views have rows to show
                return self.json(200, {parts[4]: fixture_views(parts[3])[parts[4]]})
            if parts[4] == "usage":  # T-12696: the overview hero reads the spend; no rows is a real answer
                return self.json(200, {"usage": []})
            return self.error(404, "not_found", path)
        if len(parts) in (5, 6) and parts[:3] == ["api", "v1", "orgs"] and parts[3] in ORGS and parts[4] == "tree":
            from sampo.factory import livemap  # the hub's tree route: lane events folded, after the first n when asked
            stream = TREE_STREAM
            upto = len(stream) if len(parts) == 5 else min(int(parts[5]), len(stream))
            return self.json(200, {"tree": livemap.tree(livemap.at(stream, upto)), "total": len(stream), "upto": upto,
                                   "at": stream[upto - 1]["ts"] if upto else None})
        if path == "/api/v1/events":
            return self.events()
        return self.error(404, "not_found", path)

    def session(self, method):
        srv = self.server
        if method == "GET":
            if srv.slow:
                time.sleep(srv.slow)  # a slow hub: the page says it is checking the session
            who = self.member()
            return self.json(200, {"active": bool(who), **({"member": ME["member"]} if who else {})})
        if method == "POST":
            if not self.headers.get("Authorization", "").startswith("Bearer ") or not self.member():
                return self.error(401, "token_invalid", "the token is missing, wrong or expired")
            sid = secrets.token_hex(16)
            with srv.lock:
                srv.sessions[sid] = self.member()
            return self.json(200, {"active": True}, [("Set-Cookie", f"sampo_factory={sid}; Path=/; HttpOnly; SameSite=Strict")])
        if method == "DELETE":
            if self.headers.get("Authorization", "").startswith("Bearer ") and not self.member():
                return self.error(401, "token_invalid", "the token is missing, wrong or expired")  # a revoked bearer ends nothing
            with srv.lock:
                srv.sessions.clear()
                srv.signouts += 1
            return self.json(200, {"active": False}, [("Set-Cookie", "sampo_factory=; Path=/; HttpOnly; SameSite=Strict; Max-Age=0")])
        return self.error(405, "method", method)

    def events(self):
        """The first stream sends event 1 and drops; the next one, asked with Last-Event-ID: 1, holds the line open
        with comments and, once the test sets srv.go, takes build-2 offline and sends that as event 2."""
        srv = self.server
        with srv.lock:
            srv.streams += 1
            nth = srv.streams
            srv.last_ids.append(self.headers.get("Last-Event-ID"))
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Sampo-Api", "1")
        self.end_headers()
        put = lambda b: (self.wfile.write(b), self.wfile.flush())
        try:
            put(b"retry: 300\n\n")
            if nth == 1:
                put(srv.first)
                if not srv.hold_first:
                    time.sleep(0.6)
                    return  # HTTP/1.0: returning closes the stream, and the page reconnects
            while not srv.stop.wait(0.2):
                if srv.drop.is_set():
                    return  # the hub closes this stream: the page reconnects and meets the hub as it is now
                if srv.restart.is_set() and not srv.sent_restart:
                    with srv.lock:
                        srv.sent_restart = True
                    put(b"id: 1\nevent: machine.online\ndata: " + json.dumps({"org": NW, "machine": "a1b2c3d4e5f6"}).encode() + b"\n\n")
                elif srv.go.is_set() and self.headers.get("Last-Event-ID") == "1" and not srv.sent_offline:
                    with srv.lock:
                        srv.sent_offline = True
                        for m in srv.machines[NW]:
                            m["online"] = m["online"] and m["name"] != "build-2"
                    put(b"id: 2\nevent: machine.offline\ndata: " + json.dumps({"org": NW, "machine": "m3n4o5p6q7r8"}).encode() + b"\n\n")
                elif not srv.push.empty():
                    # T-12696: a test publishes events of these types, ids from 10 up; T-13761: all that are queued go in one
                    # write, so a burst the test put together reaches the page as one (one per 0.2 s tick was a trickle).
                    # A queued tuple is several events of one burst.
                    out = b""
                    while not srv.push.empty():
                        item = srv.push.get_nowait()
                        for kind in item if isinstance(item, tuple) else (item,):
                            with srv.lock:
                                srv.next_id += 1
                                n = srv.next_id
                            out += f"id: {n}\nevent: {kind}\ndata: ".encode() + json.dumps({"org": NW, "machine": "a1b2c3d4e5f6"}).encode() + b"\n\n"
                    put(out)
                else:
                    put(b": ping\n\n")
        except OSError:
            pass


FIRST = b"id: 1\nevent: machine.online\ndata: " + json.dumps({"org": NW, "machine": "a1b2c3d4e5f6"}).encode() + b"\n\n"


def serve(first=FIRST, hold=False, slow=0.0):
    """first: the first event stream's first bytes; hold: that stream stays open; slow: seconds GET /session takes."""
    srv = ThreadingHTTPServer(("127.0.0.1", 0), Hub)
    srv.daemon_threads = True
    srv.lock, srv.stop, srv.go = threading.Lock(), threading.Event(), threading.Event()
    srv.tokens, srv.sessions, srv.machines = {OWNER: "u1u1u1u1u1u1"}, {}, machines()
    srv.log, srv.last_ids, srv.streams, srv.sent_offline, srv.signouts, srv.big = [], [], 0, False, 0, False
    srv.first, srv.hold_first, srv.slow = first, hold, slow
    srv.drop, srv.restart, srv.sent_restart = threading.Event(), threading.Event(), False
    srv.push, srv.next_id, srv.hang_usage = queue.Queue(), 9, threading.Event()
    srv.hang_machines = threading.Event()
    try:
        threading.Thread(target=srv.serve_forever, args=(0.05,), daemon=True).start()
    except BaseException:
        srv.server_close()  # shutdown() would wait forever for a thread that never started
        raise
    return srv


# Before the page: every CSP violation, and data-link as it changes (live -> reconnecting -> live) without trusting
# the page's own word for it.
WATCH = """(() => { window.__csp = []; window.__links = [];
  document.addEventListener("securitypolicyviolation", e => window.__csp.push(e.violatedDirective + " " + e.blockedURI));
  new MutationObserver(() => { const v = document.documentElement && document.documentElement.getAttribute("data-link");
    if (v && window.__links[window.__links.length - 1] !== v) window.__links.push(v); })
  .observe(document, {attributes: true, subtree: true, attributeFilter: ["data-link"]}); })()"""

PROBE = """(() => { const d = document, h = d.documentElement, q = s => d.querySelector(s), qa = s => [...d.querySelectorAll(s)];
  const shown = el => !!el && !el.hidden && el.getClientRects().length > 0 && getComputedStyle(el).visibility !== "hidden";
  const cs = getComputedStyle(h), label = n => ((n.querySelector(".label") || n).textContent || "").trim();
  return { auth: h.dataset.auth || "", link: h.dataset.link || "", scheme: h.dataset.scheme || "", view: h.dataset.view || "",
    signin: shown(q("#signin")), app: shown(q("#app")), error: shown(q("#signin-error")) ? q("#signin-error").textContent.trim() : "",
    tree: qa("#org-tree [role=treeitem]").map(n => [n.dataset.kind, label(n)]),
    treeShown: shown(q("#org-tree")),
    machines: qa("#machines-list [data-machine]").map(r => { const t = s => ((r.querySelector(s) || {}).textContent || "").trim();
      return { id: r.dataset.machine, state: r.dataset.state, name: t(".m-name"), sessions: t(".m-sessions"),
               lanes: t(".m-lanes"), tasks: t(".m-tasks"), text: r.textContent.replace(/\\s+/g, " ").trim(), shown: shown(r) }; }),
    nav: qa("#nav a[data-view]").map(a => [a.dataset.view, a.getAttribute("aria-current") || "", shown(a)]),
    orgs: qa("#org-pick option").map(o => [o.value, o.textContent.trim(), o.selected]),
    pwn: !!q("#pwn"), csp: window.__csp || [], links: window.__links || [],
    focus: d.activeElement ? d.activeElement.id || d.activeElement.dataset.filter || d.activeElement.tagName : "",
    navBox: q("#nav") ? (r => [r.top, r.bottom])(q("#nav").getBoundingClientRect()) : null, vh: innerHeight,
    pickFree: (() => { const s = q("#org-pick"); if (!shown(s)) return false; const r = s.getBoundingClientRect();
      const e = d.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2); return !!e && (e === s || s.contains(e)); })(),
    wide: Math.max(h.scrollWidth, d.body ? d.body.scrollWidth : 0), inner: innerWidth,
    stored: JSON.stringify(Object.assign({}, localStorage)) + JSON.stringify(Object.assign({}, sessionStorage)) + d.cookie,
    tokens: Object.fromEntries(__TOKENS__.map(t => [t, cs.getPropertyValue(t).trim()])),
    viewText: shown(q("#view")) ? q("#view").textContent.replace(/\\s+/g, " ").trim().slice(0, 2000) : "",
    hash: location.hash };
})()"""

NETWORK = re.compile(r"^log: Failed to load resource: the server responded with a status of 401")


def evaluated(test, reply):
    """The value of a Runtime.evaluate reply. A throw in the page fails the test with its text (T-14790), where a
    bare read of result.value would hand back None and let a missing element pass as a null."""
    if "exceptionDetails" in reply:
        d = reply["exceptionDetails"]
        test.fail("the page threw: " + ((d.get("exception") or {}).get("description") or d.get("text", "")))
    return reply["result"].get("value")


class EvaluatedTest(unittest.TestCase):
    """Page.ev fails on a throw in the page and still returns a legitimate null (T-14790). No browser: the reply is canned."""

    class Browser:
        sid = "s"

        def __init__(self, reply):
            self.reply = reply

        def call(self, method, sid, **params):
            return self.reply

    def test_ev_on_a_click_of_a_missing_selector_fails_with_the_page_error(self):
        reply = {"result": {"type": "undefined"}, "exceptionDetails": {"text": "Uncaught", "exception": {
            "description": "TypeError: Cannot read properties of null (reading 'click')"}}}
        with self.assertRaises(self.failureException) as cm:
            Page.ev(self, self.Browser(reply), "document.querySelector('#missing').click()")
        self.assertIn("reading 'click'", str(cm.exception))

    def test_ev_still_returns_a_legitimate_null(self):
        reply = {"result": {"type": "object", "subtype": "null", "value": None}}
        self.assertIsNone(Page.ev(self, self.Browser(reply), "null"))


class Page(unittest.TestCase):
    """The page in a real Chromium. Where there is none, the test fails: a run must not pass with the page unchecked.
    FOREMAN_CHROME=none is the explicit opt-out."""

    def setUp(self):
        self.browser = headless_chrome()
        if not self.browser:
            if os.environ.get("FOREMAN_CHROME") == "none":
                self.skipTest("FOREMAN_CHROME=none: the browser checks are off by choice")
            self.fail("no headless Chromium (FOREMAN_CHROME, chrome-headless-shell or Playwright's download): "
                      "install one, or set FOREMAN_CHROME=none to leave the browser checks off")
        sys.path.insert(0, os.path.join(PLUGIN, "lib"))
        self.live = live_tokens()
        self.probe = PROBE.replace("__TOKENS__", json.dumps(sorted(self.live["light"].keys() | self.live["dark"].keys())))

    def open(self, size, scheme, hash=LANDING, first=FIRST, hold=False, slow=0.0, pages=True):
        """A fresh browser context on a fresh stand-in hub, the page loaded: (b, srv, errs). close() ends both. The default
        hash lands on the first org's Organization view (T-13761: its tiles, tree and machines left the Overview, which is
        the look's page now); hash="" lands where a bare URL does. pages=False serves no look page, so the Overview
        draws the Fleet hero (the fallback the hero tests cover)."""
        from sampo import shot
        srv, errs = serve(first, hold, slow), []
        # Register each resource as soon as we own it. Unittest runs every cleanup even if another fails.
        self.addCleanup(srv.server_close)
        self.addCleanup(srv.shutdown)
        self.addCleanup(srv.stop.set)
        srv.no_pages = not pages
        b = shot.shared(self.browser, size, reduced=True)
        self.addCleanup(b.close)
        b.on["Runtime.exceptionThrown"] = lambda p: errs.append("exception: " + json.dumps(p.get("exceptionDetails"))[:400])
        b.on["Runtime.consoleAPICalled"] = lambda p: p.get("type") in ("error", "assert", "warning") and errs.append(
            "console: " + json.dumps(p.get("args"))[:400])
        b.on["Log.entryAdded"] = lambda p: p["entry"].get("level") in ("error", "warning") and errs.append(
            "log: " + p["entry"].get("text", "") + " " + p["entry"].get("url", ""))
        b.call("Runtime.enable", b.sid)
        b.call("Log.enable", b.sid)
        b.call("Page.addScriptToEvaluateOnNewDocument", b.sid, source=WATCH)
        b.emulate(size, 1, scheme=scheme, reduced=True)
        shot.load(b, f"http://127.0.0.1:{srv.server_address[1]}/" + hash)
        return b, srv, errs

    def look(self, b):
        return evaluated(self, b.call("Runtime.evaluate", b.sid, expression=self.probe, returnByValue=True)) or {}

    def ev(self, b, expr):
        return evaluated(self, b.call("Runtime.evaluate", b.sid, expression=expr, returnByValue=True))

    def until(self, b, done, within=30, what=""):
        """Poll the page until done(got) holds; the last look either way, failing with it when time ran out."""
        deadline = time.monotonic() + within
        while True:
            got = self.look(b)
            if done(got):
                return got
            if time.monotonic() > deadline:
                self.fail(f"{what or 'the page'} did not come within {within} s; last look: {json.dumps(got)[:1500]}")
            b.wait("factory-test.never", 0.25)

    def sign_in(self, b, token=OWNER):
        self.until(b, lambda g: g.get("signin") and g.get("auth") == "out", what="the sign-in form")
        self.ev(b, "document.getElementById('token').focus()")
        b.call("Input.insertText", b.sid, text=token)
        self.ev(b, "document.getElementById('signin-go').click()")

    def test_signs_in_and_shows_the_org_tree_and_machines_at_both_widths_in_both_schemes(self):
        for size in (WIDE, PHONE):
            for scheme in ("dark", "light"):
                where = f"at {size[0]} wide, {scheme}"
                with self.subTest(where):
                    b, srv, errs = self.open(size, scheme)
                    first = self.until(b, lambda g: g.get("signin"), what="the sign-in form")
                    self.assertEqual(first["auth"], "out", where)
                    self.assertFalse(first["app"], f"the shell waits for a sign-in {where}")
                    self.sign_in(b)
                    got = self.until(b, lambda g: g.get("auth") == "in" and len(g.get("tree") or []) >= 12,
                                     what=f"the org tree {where}")
                    self.assertFalse(got["signin"], where)
                    self.assertEqual(got["focus"], "title", "the hidden form's focus moves to the view's heading")
                    kinds = [k for k, _ in got["tree"]]
                    self.assertEqual(kinds.count("org"), 1, got["tree"])
                    self.assertEqual(kinds.count("team"), 2, got["tree"])
                    self.assertEqual(kinds.count("member"), 4, got["tree"])
                    self.assertEqual(kinds.count("project"), 2, got["tree"])
                    self.assertEqual(kinds.count("repo"), 3, got["tree"])
                    labels = [lab for _, lab in got["tree"]]
                    for name in ("Northwind Labs", "Platform", "Web", "Ada Park", "Lena Ortiz", "sampo", "atlas", "atlas-api"):
                        self.assertTrue(any(name in lab for lab in labels), f"{name} in the tree {where}")
                    self.assertTrue(any(HOSTILE in lab for lab in labels), "a name with markup shows as text")
                    self.assertFalse(got["pwn"], "a name's markup never becomes an element")
                    self.assertTrue(got["treeShown"], where)
                    covered = self.ev(b, """[...document.querySelectorAll('#view .tree .row')].filter(r => {
                        const l = r.querySelector('.label').getBoundingClientRect(), end = r.getBoundingClientRect().right - 6;
                        return [...r.querySelectorAll('.meta > *')].some(c => { const m = c.getBoundingClientRect();
                          return m.width && (m.right > end || m.left < l.right - .5 && m.right > l.left && m.top < l.bottom && m.bottom > l.top); });
                      }).map(r => r.textContent)""")
                    self.assertEqual(covered, [], f"no badge or address lies over a name or past its row {where}")
                    self.assertTrue(got["pickFree"], f"nothing covers the org picker {where}")
                    if size == PHONE:  # the tab bar is the viewport's bottom edge, not the top bar's
                        self.assertGreaterEqual(got["navBox"][1], got["vh"] - 1, got["navBox"])
                        self.assertGreater(got["navBox"][0], got["vh"] / 2, got["navBox"])
                    self.assertEqual([o[0] for o in got["orgs"]], [NW, TERN], "the org switcher lists the member's orgs")
                    self.assertTrue([o for o in got["orgs"] if o[0] == NW and o[2]], "the first org is picked")
                    self.assertEqual(got["scheme"], scheme, where)
                    for name, want in self.live[scheme].items():
                        self.assertEqual(norm(got["tokens"].get(name)), norm(want), f"{name} {where}: the live page's token")
                    self.assertNotIn(OWNER, got["stored"], "the token stays out of script-readable storage")
                    nav = dict((v, (cur, shown)) for v, cur, shown in got["nav"])
                    self.assertIn("org", nav)
                    self.assertIn("machines", nav)
                    self.assertTrue(nav["machines"][1], f"the machines link is reachable {where}")
                    self.assertEqual(nav["organization"][0], "page", "the current view (the tree's) is marked")
                    self.ev(b, "document.querySelector('#nav a[data-view=machines]').click()")
                    build2 = lambda g, state: any(m["name"] == "build-2" and m["state"] == state for m in g.get("machines") or [])
                    got = self.until(b, lambda g: g.get("view") == "machines" and len(g.get("machines") or []) == 4
                                     and build2(g, "online") and g.get("link") == "live" and "reconnecting" in g["links"],
                                     what=f"the machine list, the stream back {where}")
                    self.ev(b, "document.querySelector('#view [data-filter=all]').focus()")
                    srv.go.set()  # the hub now takes build-2 offline and says so as event 2, while the list is on screen
                    got = self.until(b, lambda g: build2(g, "offline"), what=f"event 2 reaching the list {where}")
                    self.assertEqual(got["focus"], "all", "the redraw an event brings keeps the focus where it was")
                    rows = {m["name"]: m for m in got["machines"]}
                    self.assertEqual(set(rows), {"studio", "build-1", "build-2", "build-3"}, got["machines"])
                    self.assertEqual(rows["studio"]["state"], "online")
                    self.assertEqual(rows["build-3"]["state"], "offline")
                    self.assertTrue(all(m["shown"] for m in got["machines"]), where)
                    self.assertRegex(rows["studio"]["sessions"], r"\b3\b", "sessions are counted")
                    self.assertRegex(rows["studio"]["lanes"], r"\b5\b", "lanes are counted")
                    self.assertRegex(rows["studio"]["tasks"], r"\b12\b", "queued tasks are shown")
                    self.assertRegex(rows["studio"]["tasks"], r"\b140 done", "T-12776: done is the report's done_today")
                    self.assertEqual(dict((v, c) for v, c, _ in got["nav"])["machines"], "page")
                    self.assertTrue(got["hash"].startswith(f"#/orgs/{NW}/machines"), got["hash"])
                    for choice in ("online", "offline", "all"):
                        self.ev(b, f"document.querySelector('#view [data-filter={choice}]').click()")
                        expected = {name for name, row in rows.items() if choice == "all" or row["state"] == choice}
                        got = self.look(b)
                        self.assertEqual({m["name"] for m in got["machines"]}, expected, (where, choice))
                        self.assertEqual(self.ev(b, "document.querySelector('#view [data-filter][aria-pressed=true]')"
                                                    ".dataset.filter"), choice)
                    self.assertIn("reconnecting", got["links"], "a dropped stream is shown")
                    self.assertEqual(got["links"][-1], "live", got["links"])
                    self.assertEqual(srv.last_ids[:2], [None, "1"], "the stream resumes from the last event it saw")
                    api = [r for r in srv.log if r[1].startswith("/api/v1/") and r[1] != "/api/v1/session"]
                    self.assertTrue(api)
                    self.assertEqual({r[2] for r in api}, {"bearer"}, "API calls carry the token from memory")
                    self.assertLessEqual(got["wide"], size[0], f"no sideways scroll {where}")
                    self.assertEqual(got["csp"], [], where)
                    self.assertEqual(errs, [], f"console {where}")
                self.doCleanups()  # the shared browser holds one lease at a time, a failed subtest's too

    def test_the_page_response_carries_the_strict_csp_and_the_nonce_its_scripts_use(self):
        b, srv, errs = self.open(WIDE, "dark")
        with urllib.request.urlopen(f"http://127.0.0.1:{srv.server_address[1]}/") as r:
            csp, html = r.headers["Content-Security-Policy"], r.read().decode("utf-8")
        nonce = re.search(r"'nonce-([^']+)'", csp)
        self.assertIsNotNone(nonce, "the header the server sent names a nonce")
        self.assertIn("default-src 'none'", csp)
        self.assertNotIn("unsafe", csp)
        self.assertIn(f'nonce="{nonce[1]}"', html, "the nonce on the page's own tags is the one the header allows")
        self.assertNotIn("__NONCE__", html)

    def test_a_reload_keeps_the_session_through_the_cookie_and_sign_out_ends_it(self):
        b, srv, errs = self.open(WIDE, "dark")
        self.sign_in(b)
        self.until(b, lambda g: g.get("auth") == "in" and g.get("tree"), what="signed in")
        self.assertIn(("POST", "/api/v1/session", "bearer"), srv.log, "the token is swapped for the HttpOnly cookie")
        from sampo import shot
        shot.load(b, f"http://127.0.0.1:{srv.server_address[1]}/" + LANDING)
        got = self.until(b, lambda g: g.get("auth") == "in" and g.get("tree"), what="signed in after a reload")
        self.assertNotIn(OWNER, got["stored"])
        self.assertFalse(got["signin"])
        self.ev(b, "document.getElementById('signout').click()")
        got = self.until(b, lambda g: g.get("auth") == "out" and g.get("signin"), what="signed out")
        self.assertEqual(srv.signouts, 1, "sign-out ends the hub's session")
        self.assertFalse(got["app"])
        shot.load(b, f"http://127.0.0.1:{srv.server_address[1]}/")
        got = self.until(b, lambda g: g.get("signin") and g.get("auth") == "out", what="still out after a reload")
        self.assertEqual(got["csp"], [])
        self.assertEqual(errs, [])

    def test_an_owner_renews_and_revokes_a_machine_on_its_page(self):  # T-11170
        b, srv, errs = self.open(PHONE, "light", hash=f"#/orgs/{NW}/machines")
        self.sign_in(b)
        self.until(b, lambda g: len(g.get("machines") or []) == 4, what="signed in")
        mid, name = srv.machines[NW][0]["id"], srv.machines[NW][0]["name"]
        click = lambda sel: self.ev(b, f"document.querySelector({json.dumps(sel)}).click()")
        text = lambda sel: self.ev(b, f"(document.querySelector({json.dumps(sel)}) || {{textContent: ''}}).textContent")
        click(f"[data-act='renew:{mid}']")
        asked = text("[data-dialog=renew]")
        self.assertIn(name, asked)
        self.assertIn(mid, asked)
        click("[data-dialog=renew] [data-cancel]")
        self.until(b, lambda g: not text("[data-dialog]"), what="the question is gone")
        self.assertEqual(getattr(srv, "acts", []), [], "cancel sends nothing")
        click(f"[data-act='renew:{mid}']")
        click("[data-dialog=renew] [data-confirm]")
        self.until(b, lambda g: text(".m-token") == "new-machine-token", what="the new token, once")
        self.assertLessEqual(self.ev(b, "document.documentElement.scrollWidth"), 390)
        click(".m-once [data-done]")
        self.assertEqual(text(".m-once"), "")
        click(f"[data-act='revoke:{mid}']")
        click("[data-dialog=revoke] [data-confirm]")
        self.until(b, lambda g: len(g.get("machines") or []) == 3, what="the revoked machine leaves the list")
        self.assertEqual(text(".m-said"), f"{name} is revoked.")
        self.assertEqual(srv.acts, [("rotate", mid), ("revoke", mid)])
        self.assertEqual(errs, [])

    def test_a_lost_stream_never_takes_the_new_token_of_a_machine_from_the_page(self):
        """The hub shows a renewed token once. A stream that comes back reads the view again: drawn anew, the page dropped
        the token on its way, or shown, and the machine was locked out with a token nobody had seen."""
        b, srv, errs = self.open(WIDE, "dark", hash=f"#/orgs/{NW}/machines", hold=True)
        self.sign_in(b)
        self.until(b, lambda g: g.get("link") == "live" and len(g.get("machines") or []) == 4, what="signed in")
        mid, token = srv.machines[NW][0]["id"], "(document.querySelector('.m-token') || {textContent: ''}).textContent"

        def lose_the_stream():
            streams, reads = srv.streams, api_reads(srv, "machines")
            srv.drop.set()
            self.until(b, lambda g: g.get("link") == "reconnecting", what="the lost stream")
            srv.drop.clear()
            self.until(b, lambda g: srv.streams > streams and g.get("link") == "live" and api_reads(srv, "machines") > reads,
                       what="the machines read again after the reconnect")

        srv.rotate_go = threading.Event()
        self.addCleanup(srv.rotate_go.set)
        self.ev(b, f"document.querySelector(\"[data-act='renew:{mid}']\").click()")
        self.ev(b, "document.querySelector('[data-dialog=renew] [data-confirm]').click()")
        self.until(b, lambda g: getattr(srv, "acts", []) == [("rotate", mid)], what="the hub has the order")
        lose_the_stream()
        srv.rotate_go.set()
        self.until(b, lambda g: self.ev(b, token) == "new-machine-token", what="the token that was on its way")
        lose_the_stream()
        self.assertEqual(self.ev(b, token), "new-machine-token", "the token that was shown stays")
        self.assertEqual(srv.acts, [("rotate", mid)])
        self.assertEqual(errs, [])

    def test_who_may_not_manage_machines_sees_no_button(self):  # T-11170
        with unittest.mock.patch.dict(ME, scopes=["orgs:read", "orgs:write"]):
            b, srv, errs = self.open(WIDE, "dark", hash=f"#/orgs/{NW}/machines")
            self.sign_in(b)
            self.until(b, lambda g: len(g.get("machines") or []) == 4, what="signed in")
            self.assertEqual(self.ev(b, "document.querySelectorAll('.m-acts').length"), 0)

    def test_a_token_revoked_while_the_page_is_open_ends_the_session_with_a_message(self):
        b, srv, errs = self.open(WIDE, "dark", hash=f"#/orgs/{NW}/machines")
        self.sign_in(b)
        self.until(b, lambda g: g.get("auth") == "in" and len(g.get("machines") or []) == 4, what="signed in")
        with srv.lock:
            srv.tokens.clear()  # the bearer is revoked; the HttpOnly cookie session still lives on the hub
        self.ev(b, "document.querySelector('#nav a[data-view=org]').click()")  # the next call is refused: 401 -> expire()
        got = self.until(b, lambda g: g.get("auth") == "out" and g.get("signin") and g.get("error"), what="the session ended")
        self.assertEqual(got["error"], "Your session ended. Sign in again to carry on.")
        self.assertFalse(got["app"])
        self.assertEqual(got["csp"], [])
        self.until(b, lambda g: srv.signouts == 1, what="the page ends the hub's cookie session too")
        self.assertFalse(srv.sessions, "the cookie session is gone, not only the bearer")
        self.assertEqual([e for e in errs if not NETWORK.match(e)], [], "only the refused request is logged")

    def test_a_revoked_bearer_met_by_the_event_stream_ends_the_session_too(self):
        b, srv, errs = self.open(WIDE, "dark", hash=f"#/orgs/{NW}/machines", hold=True)
        self.sign_in(b)
        self.until(b, lambda g: g.get("auth") == "in" and len(g.get("machines") or []) == 4, what="signed in")
        with srv.lock:
            srv.tokens.clear()  # no view call follows: the stream alone meets the refusal
        srv.drop.set()  # the hub closes the stream; the page's reconnect is refused: 401 -> expire()
        got = self.until(b, lambda g: g.get("auth") == "out" and g.get("signin") and g.get("error"), what="the session ended")
        self.assertEqual(got["error"], "Your session ended. Sign in again to carry on.")
        self.until(b, lambda g: srv.signouts == 1, what="the page ends the hub's cookie session too")
        self.assertFalse(srv.sessions, "the cookie session is gone")
        self.assertEqual([e for e in errs if not NETWORK.match(e)], [], "only the refused request is logged")

    def test_a_last_event_id_outside_ascii_is_ignored_and_the_stream_still_resumes(self):
        b, srv, errs = self.open(WIDE, "dark", first="id: €1\ndata: {}\n\n".encode())
        self.sign_in(b)
        self.until(b, lambda g: g.get("auth") == "in" and g.get("tree"), what="signed in")
        self.until(b, lambda g: g.get("link") == "live" and "reconnecting" in g["links"] and srv.streams >= 2,
                   what="the stream resumed after its drop")
        self.assertIsNone(srv.last_ids[1], "an id that is not ASCII is not sent back")
        self.assertEqual([e for e in errs if not NETWORK.match(e)], [], "no TypeError from the header")

    def test_repeated_oversize_replays_release_the_stream_back_off_and_stop(self):
        self.assert_replay_stops("data: " + "x" * (300 * 1024))

    def test_oversize_after_a_replayed_event_at_the_same_cursor_still_stops(self):
        # A valid event repeated at the same id cannot make the unreadable line go away.
        self.assert_replay_stops("id: 1\ndata: {}\n\nevent: " + "x" * (300 * 1024) + "\n")

    def assert_replay_stops(self, stream):
        b, _, _ = self.open(WIDE, "dark")
        self.ev(b, """(() => {
          const fetch = window.fetch, timer = window.setTimeout;
          window.testReplay = __BODY__;
          window.streamSignals = [];
          window.retryDelays = [];
          window.fetch = (url, opts) => {
            if (new URL(url, location.href).pathname !== "/api/v1/events") return fetch(url, opts);
            streamSignals.push(opts.signal);
            return Promise.resolve(new Response(window.testReplay));
          };
          window.setTimeout = (f, ms, ...args) => {
            if (document.documentElement.dataset.link === "reconnecting" && ms > 750 && ms < 5000) {
              retryDelays.push(ms);
              return timer(f, 10, ...args);
            }
            return timer(f, ms, ...args);
          };
        })()""".replace("__BODY__", json.dumps(stream)))
        self.sign_in(b)
        self.until(b, lambda g: g.get("link") == "off" and self.ev(b, "streamSignals.length") >= 3,
                   what="a repeating oversize frame paused live updates")
        self.assertEqual(self.ev(b, "streamSignals.map(s => s.aborted)"), [True, True, True])
        first, second = self.ev(b, "retryDelays")
        self.assertGreater(second, first)
        self.assertIn("reload", self.ev(b, "document.getElementById('link-label').textContent"))

    def test_an_event_of_many_data_lines_is_cut_and_the_stream_reopened(self):
        # 300 KB of data: lines with no blank line after them, so the event never ends; each line is short, the event is not
        flood = b"id: 1\n" + b"".join(b"data: " + b"x" * 1000 + b"\n" for _ in range(300))
        b, srv, errs = self.open(WIDE, "dark", first=flood, hold=True)
        self.sign_in(b)
        self.until(b, lambda g: g.get("auth") == "in" and g.get("tree"), what="signed in")
        self.until(b, lambda g: srv.streams >= 2, what="the page cut the unending event and reopened the stream")
        self.assertEqual([e for e in errs if not NETWORK.match(e)], [], "no console error")

    def test_an_event_line_with_no_newline_is_cut_and_the_stream_reopened(self):
        b, srv, errs = self.open(WIDE, "dark", first=b"data: " + b"x" * (300 * 1024), hold=True)
        self.sign_in(b)
        self.until(b, lambda g: g.get("auth") == "in" and g.get("tree"), what="signed in")
        self.until(b, lambda g: srv.streams >= 2, what="the stream reopened after a line past the cap")
        self.until(b, lambda g: g.get("link") == "live", what="the reopened stream is live")
        self.assertEqual([e for e in errs if not NETWORK.match(e)], [], "no console error")

    def test_a_lower_event_id_means_the_hub_restarted_and_the_view_is_read_again(self):
        b, srv, errs = self.open(WIDE, "dark", hash=f"#/orgs/{NW}/machines", first=b"id: 5\ndata: {}\n\n", hold=True)
        self.sign_in(b)
        self.until(b, lambda g: g.get("auth") == "in" and len(g.get("machines") or []) == 4, what="signed in")
        reads = lambda: api_reads(srv, "machines")
        before = reads()
        srv.restart.set()  # the hub's next event counts from 1, below the 5 this tab holds
        self.until(b, lambda g: reads() > before, what="the machine list read again after the restart")
        self.assertEqual([e for e in errs if not NETWORK.match(e)], [], "no console error")

    def test_every_reconnect_reads_the_view_again_even_when_the_event_id_does_not_count_back(self):
        # T-12159: a hub store replaced by one holding more events than this tab's cursor sends ids above it, so the
        # id never counts back; the stream was lost, so the view is read again on each reconnect.
        b, srv, errs = self.open(WIDE, "dark", hash=f"#/orgs/{NW}/machines", first=b"id: 5\ndata: {}\n\n")
        self.sign_in(b)
        self.until(b, lambda g: g.get("auth") == "in" and len(g.get("machines") or []) == 4, what="signed in")
        reads = lambda: sum(1 for r in srv.log if r[1] == f"/api/v1/orgs/{NW}/machines")
        self.until(b, lambda g: srv.streams >= 2 and g.get("link") == "live", what="the stream reconnected")
        self.assertEqual(srv.last_ids[:2], [None, "5"], "the cursor only went forward")
        self.until(b, lambda g: reads() >= 2, what="the machine list read again after the reconnect")
        self.assertEqual([e for e in errs if not NETWORK.match(e)], [], "no console error")

    def test_on_a_phone_every_view_has_a_tab_and_the_open_views_tab_is_in_sight(self):  # T-14063
        b, _, _ = self.open(PHONE, "dark", hash=f"#/orgs/{NW}/providers")
        self.sign_in(b)
        self.until(b, lambda g: g.get("view") == "providers", what="the providers view")
        tabs = self.ev(b, """(n => { const box = n.getBoundingClientRect(); return [...n.querySelectorAll('a[data-view]')].map(a => {
            const r = a.getBoundingClientRect(); return [a.dataset.view, a.getAttribute('aria-current') || '',
              r.left >= box.left - 1 && r.right <= box.right + 1]; }); })(document.getElementById('nav'))""")
        self.assertLessEqual({"org", "machines", "sessions", "tasks", "lanes", "trains", "costs", "deployments", "providers"},
                             {t[0] for t in tabs})
        self.assertEqual([t for t in tabs if t[1]], [["providers", "page", True]], "the open view's tab is on the screen")
        self.assertEqual(self.ev(b, "getComputedStyle(document.getElementById('nav')).overflowX"), "auto", "the rest scroll in")

    def test_the_page_api_refuses_a_path_that_leaves_the_hub_before_the_token_goes(self):
        b, srv, errs = self.open(WIDE, "dark")
        self.sign_in(b)
        self.until(b, lambda g: g.get("auth") == "in" and g.get("tree"), what="signed in")
        self.ev(b, "window.Factory.api('//127.0.0.1.invalid/api/v1/me').catch(e => { window.__apiErr = e.name; })")
        self.until(b, lambda g: self.ev(b, "window.__apiErr || ''") == "TypeError", what="the refusal")
        self.assertEqual(self.look(b)["csp"], [], "no request left the page")

    def test_the_page_says_it_is_checking_the_session_while_it_waits(self):
        b, srv, errs = self.open(WIDE, "dark", slow=2.0)
        got = self.look(b)
        self.assertEqual(got["auth"], "checking", "the page is still reading the session")
        self.assertNotEqual(self.ev(b, "getComputedStyle(document.getElementById('checking')).display"), "none")
        self.until(b, lambda g: g.get("signin"), what="the sign-in form once the session is read")
        self.assertEqual(self.ev(b, "getComputedStyle(document.getElementById('checking')).display"), "none")

    def test_a_sign_out_with_a_revoked_bearer_still_ends_the_cookie_session(self):
        b, srv, errs = self.open(WIDE, "dark")
        self.sign_in(b)
        self.until(b, lambda g: g.get("auth") == "in" and g.get("tree"), what="signed in")
        with srv.lock:
            srv.tokens.clear()  # the bearer is revoked; the HttpOnly cookie session still lives on the hub
        self.ev(b, "document.getElementById('signout').click()")
        got = self.until(b, lambda g: g.get("auth") == "out" and g.get("signin"), what="signed out")
        self.assertFalse(got["error"], "the cookie session ended, so there is nothing to warn about")
        self.until(b, lambda g: srv.signouts == 1, what="the hub ended the cookie session")
        self.assertFalse(srv.sessions, "sign-out sends no bearer, so the cookie alone ends the session")
        self.assertEqual([e for e in errs if not NETWORK.match(e)], [], "only the refused request is logged")

    def test_a_wrong_token_is_refused_and_said_and_a_deep_link_waits_for_the_sign_in(self):
        b, srv, errs = self.open(PHONE, "light", hash=f"#/orgs/{TERN}/machines")
        self.sign_in(b, "sft_wrong")
        got = self.until(b, lambda g: g.get("error"), what="the refusal")
        self.assertEqual(got["auth"], "out")
        self.assertRegex(got["error"].lower(), r"token|refused|expired")
        self.assertTrue(got["signin"])
        self.ev(b, "document.getElementById('token').value = ''")
        self.sign_in(b)
        got = self.until(b, lambda g: g.get("view") == "machines" and len(g.get("machines") or []) == 1,
                         what="the deep-linked view after the sign-in")
        self.assertIn("ci-1", got["machines"][0]["text"])
        self.assertTrue([o for o in got["orgs"] if o[0] == TERN and o[2]], "the linked org is picked")
        self.assertEqual(got["error"], "", "the refusal clears on a good sign-in")
        self.assertEqual(got["csp"], [])
        self.assertEqual([e for e in errs if not NETWORK.match(e)], [], "only the refused request is logged")

    def test_the_org_switcher_and_a_view_registered_later_route_by_hash(self):
        b, srv, errs = self.open(WIDE, "dark")
        self.sign_in(b)
        self.until(b, lambda g: g.get("auth") == "in" and g.get("tree"), what="signed in")
        self.ev(b, f"(() => {{ const s = document.getElementById('org-pick'); s.value = '{TERN}'; "
                   f"s.dispatchEvent(new Event('change', {{bubbles: true}})); }})()")
        got = self.until(b, lambda g: any(lab == "Tern Robotics" or "Tern Robotics" in lab for _, lab in g.get("tree") or [])
                         and g["hash"].startswith(f"#/orgs/{TERN}"), what="the other org's tree")
        self.assertEqual([lab for k, lab in got["tree"] if k == "member"], ["Mia Chen"], "a label is the name; the role sits beside it")
        self.assertTrue(self.ev(b, "typeof window.Factory === 'object' && typeof window.Factory.view === 'function'"),
                        "factory.js offers its view table to views.js (T-6407 c13)")
        self.ev(b, "window.Factory.view('probe', { title: 'Probe', render(el, ctx) { "
                   "const p = document.createElement('p'); p.id = 'probe-out'; p.textContent = 'probe for ' + ctx.org.name; "
                   "el.append(p); } })")
        got = self.until(b, lambda g: "probe" in [v for v, _, _ in g.get("nav") or []], what="the new view's link")
        self.ev(b, "document.querySelector('#nav a[data-view=probe]').click()")
        got = self.until(b, lambda g: g.get("view") == "probe", what="the new view")
        self.assertIn("probe for Tern Robotics", got["viewText"])
        self.assertTrue(got["hash"].startswith(f"#/orgs/{TERN}/probe"), got["hash"])
        self.ev(b, "history.back()")
        got = self.until(b, lambda g: g.get("view") == "organization", what="back to the tree")
        self.assertEqual(got["csp"], [])
        self.assertEqual(errs, [])

    def test_projects_counts_the_repositories_that_run_lanes_without_being_registered(self):
        """T-12776: a hub showed "0 projects" while its machine reported lanes in several repositories."""
        b, srv, errs = self.open(WIDE, "dark")
        for i, x in enumerate(("atlas", "kith", "volt", "volt", "")):
            srv.machines[NW][0].setdefault("lanes", []).append({"task": f"T-90{i}", "stage": "executing", "project": x})
        srv.machines[NW][0]["sessions"][0]["project"] = "new-123abc"
        self.sign_in(b)
        self.until(b, lambda g: len(g.get("tree") or []) >= 12, what="the org tree")
        foot = "[...document.querySelectorAll('.tile')].map(t => t.textContent).find(t => t.startsWith('Projects'))"
        self.assertIn("4reported · 2 registered", self.ev(b, foot))
        self.assertEqual([e for e in errs if not e.startswith("log: Failed to load resource")], [])

    def test_the_tree_answers_the_arrow_keys_and_a_big_org_opens_folded(self):
        b, srv, errs = self.open(WIDE, "dark", hash=f"#/orgs/{TERN}/organization")
        srv.big = True
        self.sign_in(b)
        got = self.until(b, lambda g: [k for k, _ in g.get("tree") or []].count("member") == 90, what="the big org's tree")
        state = "(() => { const a = document.activeElement, t = [...document.querySelectorAll('#org-tree [data-kind=team]')]; " \
                "return { kind: a && a.dataset ? a.dataset.kind || '' : '', label: a && a.querySelector ? " \
                "(a.querySelector('.label') || a).textContent : '', team: t.map(x => x.getAttribute('aria-expanded')), " \
                "shown: [...document.querySelectorAll('#org-tree [data-kind=member]')].filter(m => m.getClientRects().length).length }; })()"
        now = self.ev(b, state)
        self.assertEqual(now["team"], ["false"], "past 80 rows the teams open folded")
        self.assertEqual(now["shown"], 0)

        def key(k, vk):
            for t in ("keyDown", "keyUp"):
                b.call("Input.dispatchKeyEvent", b.sid, type=t, key=k, code=k, windowsVirtualKeyCode=vk)
            return self.ev(b, state)

        self.ev(b, "document.querySelector('#org-tree [data-kind=org]').focus()")
        self.assertEqual(key("ArrowDown", 40)["label"], "Teams")
        self.assertEqual(key("ArrowDown", 40)["label"], "Ops")
        self.assertEqual(key("ArrowRight", 39)["team"], ["true"], "Right opens a folded item")
        now = key("ArrowRight", 39)
        self.assertEqual((now["kind"], now["label"]), ("member", "Member 0"), "Right again enters it")
        self.assertEqual(now["shown"], 90)
        self.assertEqual(key("End", 35)["label"], "rover", "End is the last item shown: the project is folded too")
        self.assertEqual(key("Home", 36)["kind"], "org")
        self.assertEqual(key("ArrowDown", 40)["label"], "Teams")
        self.assertEqual(key("ArrowDown", 40)["label"], "Ops")
        self.assertEqual(key("ArrowLeft", 37)["team"], ["false"], "Left folds an open item")
        self.assertEqual(key("ArrowLeft", 37)["label"], "Teams", "Left again goes to the parent")
        self.assertEqual(self.look(b)["csp"], [], "no CSP violation after the key sequence")  # a fresh look, not the 677 one
        self.assertEqual(errs, [])

    def test_deploy_without_runner_is_a_note(self):
        """T-13537: a hub with no deploy runner answers 503 no_runner. The page says so in a note; the alert stays for
        other errors, and the page reports no console error for the refused write."""
        b, srv, errs = self.open(WIDE, "dark")
        srv.fixtures = True
        srv.no_runner = True
        self.sign_in(b)
        self.until(b, lambda g: g.get("auth") == "in" and g.get("tree"), what="signed in")
        self.ev(b, f"location.hash = '#/orgs/{NW}/deployments'")
        self.until(b, lambda g: g.get("view") == "deployments", what="the deployments view")
        ready = "(() => { const f = document.querySelector('form[data-form=deploy]'); " \
                "return !!f && f.elements.env.options.length > 0 && f.elements.project.options.length > 0; })()"
        for _ in range(120):
            if self.ev(b, ready):
                break
            b.wait("factory-test.never", 0.25)
        else:
            self.fail("the deploy form never offered an environment")
        self.ev(b, "(() => { const f = document.querySelector('form[data-form=deploy]'); f.elements.ref.value = 'v1'; "
                   "f.querySelector('button[type=submit]').click(); })()")
        # the ones with words in them: each card of the page has its own empty note and alert, hidden until it speaks
        notes = "[...document.querySelectorAll('.fv-note:not(:empty)')].map(n => n.textContent).join('|')"
        alerts = "[...document.querySelectorAll('.fv-alert:not(:empty)')].map(n => n.textContent).join('|')"
        for _ in range(120):
            if "No deploy runner is wired" in (self.ev(b, notes) or ""):
                break
            b.wait("factory-test.never", 0.25)
        else:
            self.fail("the refused deploy was not shown as a note: notes=%r alerts=%r" % (self.ev(b, notes), self.ev(b, alerts)))
        self.assertEqual(self.ev(b, alerts), "", "a no-runner answer is a note, not an alert")
        # a lost stream has the view read again (T-12159), in place: it drew the page anew, and the answer and the typed ref went
        self.until(b, lambda g: srv.streams >= 2 and g.get("link") == "live", what="the first stream's own reconnect")
        streams, reads = srv.streams, api_reads(srv, "deployments")
        srv.drop.set()
        self.until(b, lambda g: g.get("link") == "reconnecting", what="the lost stream")
        srv.drop.clear()
        self.until(b, lambda g: srv.streams > streams and g.get("link") == "live" and api_reads(srv, "deployments") > reads,
                   what="the view read again after the reconnect")
        b.wait("factory-test.never", 0.5)
        self.assertIn("No deploy runner is wired", self.ev(b, notes), "the answer stays")
        self.assertEqual(self.ev(b, "document.querySelector('form[data-form=deploy]').elements.ref.value"), "v1", "and what was typed")
        # the browser logs the refused request itself; nothing else may be an error
        self.assertEqual([e for e in errs if not e.startswith("log: Failed to load resource")], [])

    def test_the_deployments_view_adds_an_environment(self):
        """T-13537 (audit B16): the view told the user to add an environment and had no way to. Its form posts one."""
        b, srv, errs = self.open(WIDE, "dark")
        srv.fixtures = True
        self.sign_in(b)
        self.until(b, lambda g: g.get("auth") == "in" and g.get("tree"), what="signed in")
        self.ev(b, f"location.hash = '#/orgs/{NW}/deployments'")
        self.until(b, lambda g: g.get("view") == "deployments", what="the deployments view")
        self.assertEqual(self.ev(b, "document.querySelector('#nav-map').getAttribute('href')"), f"/api/v1/orgs/{NW}/map")

        def wait(js, what):
            for _ in range(120):
                if got := self.ev(b, js):
                    return got
                b.wait("factory-test.never", 0.25)
            self.fail(what)
        find = "const f = document.querySelector('form[data-form=environment]')"
        send = "f.querySelector('button[type=submit]').click()"
        wait(f"(() => {{ {find}; return !!f && f.elements.project.options.length > 0; }})()", "the form never offered a project")
        said = "[...document.querySelectorAll('.fv-alert, .fv-note')].map(n => n.textContent).join('|')"
        self.ev(b, f"(() => {{ {find}; {send}; }})()")
        self.assertIn("Give the environment a name", self.ev(b, said))
        self.assertFalse(getattr(srv, "envs", []), "an empty form sends nothing")
        self.ev(b, f"(() => {{ {find}; f.elements.project.value = 'sampo'; f.elements.name.value = 'prod'; "
                   f"f.elements.target_kind.value = 'systemd'; f.elements.target_ref.value = 'sampo.service'; {send}; }})()")
        wait(f"{said}.includes('Added prod to sampo.')", "the answer was not shown")
        self.assertEqual(srv.envs, [{"project": "sampo", "name": "prod", "target_kind": "systemd", "target_ref": "sampo.service"}])
        self.assertEqual(self.look(b)["csp"], [])
        self.assertEqual(errs, [])

    def test_lanes_at_work_come_first_and_a_lane_idle_over_a_day_folds_into_a_counted_group(self):
        """T-13760: the Lanes view lists the lanes at work first; a lane idle over a day sits in a counted group, not the list."""
        b, srv, errs = self.open(WIDE, "dark")
        self.sign_in(b)
        self.until(b, lambda g: g.get("auth") == "in" and g.get("tree"), what="signed in")
        with srv.lock:
            srv.machines[NW][0].setdefault("lanes", []).extend([
                {"task": "T-OLD", "title": "Left ready", "stage": "ready", "project": "sampo", "started": _ago(3 * 86400)},
                {"task": "T-NOW", "title": "At work", "stage": "building", "step": "tests", "model": "claude-opus-5-5",
                 "project": "sampo", "started": _ago(60)}])
        self.visit(b, "lanes")
        listed = ("[...document.querySelectorAll('#view [data-lane]')].filter(e => !e.closest('details.fv-stale'))"
                  ".map(e => e.dataset.lane).join(',')")
        folded = ("(() => { const d = document.querySelector('#view details.fv-stale'); return d ? "
                  "[d.dataset.stale, d.querySelector('summary').textContent, [...d.querySelectorAll('[data-lane]')].map(e => e.dataset.lane).join(',')]"
                  ".join('|') : ''; })()")
        self.assertIn("T-NOW", self.ev(b, listed).split(","), "the lane at work is listed")
        self.assertNotIn("T-OLD", self.ev(b, listed).split(","), "the lane idle over a day is not in the list")
        self.assertEqual(self.ev(b, folded), "1|1 lane idle over a day|T-OLD", "the idle lane is in the counted group")
        self.assertIn("sampo lane prune", self.ev(b, "document.querySelector('#view details.fv-stale [data-cleanup]').textContent"),
                      "the group says how to clean it up")
        self.assertEqual([e for e in errs if not e.startswith("log: Failed to load resource")], [])

    def test_the_trains_page_lists_the_trains_that_ended_also_when_none_runs(self):
        """T-12605: between two trains the page was one empty line; it lists the last day's trains, newest first."""
        b, srv, errs = self.open(WIDE, "dark")
        self.sign_in(b)
        self.until(b, lambda g: g.get("auth") == "in" and g.get("tree"), what="signed in")
        with srv.lock:
            for m in srv.machines[NW]:
                m["lanes"], m["trains"] = [], []
            srv.machines[NW][0]["landed"] = {"recent_trains": [
                {"at": _ago(600), "lanes": 0, "left_out": 2, "seconds": 45, "gate_s": None},
                {"at": _ago(7200), "lanes": 3, "left_out": 0, "seconds": 1260, "gate_s": 840}]}
        self.visit(b, "trains")
        said = self.ev(b, "[...document.querySelectorAll('#view [data-past-train]')].map(e => e.textContent).join('|')").split("|")
        self.assertEqual(len(said), 2, said)
        self.assertIn("0 lanes", said[0])
        self.assertIn("45 s", said[0])
        self.assertIn("3 lanes", said[1])
        self.assertIn("21 min", said[1])
        self.assertIn("14 min", said[1])
        self.assertIn("No train is running", self.ev(b, "document.getElementById('view').textContent"))
        shot = os.environ.get("FACTORY_SHOTS")
        if shot:
            with open(os.path.join(shot, "trains-between.png"), "wb") as f:
                f.write(b.full()[0])
        self.assertEqual([e for e in errs if not e.startswith("log: Failed to load resource")], [])

    def test_a_running_train_shows_its_state_and_start_from_the_shape_a_machine_reports(self):
        """T-11463: live.report() names a lane's train by id alone and sends the state and start once, in `trains`: the
        card said "unknown", with no start, and the page counted 0 running."""
        b, srv, errs = self.open(WIDE, "dark")
        self.sign_in(b)
        self.until(b, lambda g: g.get("auth") == "in" and g.get("tree"), what="signed in")
        with srv.lock:
            for m in srv.machines[NW]:
                m["lanes"], m["trains"] = [], []
            srv.machines[NW][0].update(trains=[{"id": "p1-1797", "state": "running", "started": time.time() - 600}], lanes=[
                {"task": "T-RIDE", "title": "Rides", "stage": "in train", "project": "p1", "started": _ago(9000), "train": {"id": "p1-1797"}}])
        self.visit(b, "trains")
        said = self.ev(b, "document.querySelector('#view [data-train=\"p1-1797\"]').textContent")
        self.assertIn("running", said.lower())
        self.assertIn("started 10 min ago", said)
        self.assertIn("T-RIDE", said)
        self.assertIn("1 train, 1 running", self.ev(b, "document.getElementById('view').textContent"))
        self.assertEqual([e for e in errs if not e.startswith("log: Failed to load resource")], [])

    def test_screens_for_review(self):
        """FACTORY_SHOTS=dir (or SAMPO_FACTORY_SHOTS) saves each screen at both widths in both schemes for a look
        (default .fm-scratch/factory-shots, git-ignored): the sign-in, a refused token, the overview and the machines
        after event 2."""
        out = os.environ.get("SAMPO_FACTORY_SHOTS") or os.environ.get("FACTORY_SHOTS") or os.path.join(
            PLUGIN, "..", ".fm-scratch", "factory-shots")  # a Claude Code shell strips SAMPO_*
        os.makedirs(out, exist_ok=True)

        def save(b, name, full=True):
            with open(os.path.join(out, name + ".png"), "wb") as f:
                f.write(b.full()[0] if full else b.png())

        for size in (WIDE, PHONE):
            for scheme in ("dark", "light"):
                tag = f"{size[0]}-{scheme}"
                b, srv, _ = self.open(size, scheme)
                self.until(b, lambda g: g.get("signin") and g.get("auth") == "out")
                save(b, tag + "-1-signin", full=False)
                self.sign_in(b, "sft_wrong")
                self.until(b, lambda g: g.get("error"))
                save(b, tag + "-2-refused", full=False)
                self.ev(b, "document.getElementById('token').value = ''")
                self.sign_in(b)
                self.until(b, lambda g: len(g.get("tree") or []) >= 12)
                self.ev(b, "document.querySelector('#nav a[data-view=org]').click()")
                self.until(b, lambda g: g.get("view") == "org", what="the Overview")
                b.wait("factory-test.never", 1.0)
                save(b, tag + "-3-overview")
                self.ev(b, "document.querySelector('#nav a[data-view=machines]').click()")
                self.until(b, lambda g: len(g.get("machines") or []) == 4 and g.get("link") == "live")
                srv.go.set()
                self.until(b, lambda g: any(m["name"] == "build-2" and m["state"] == "offline" for m in g["machines"]))
                save(b, tag + "-4-machines")
                save(b, tag + "-5-machines-fold", full=False)
                self.doCleanups()

    def test_the_scheme_button_flips_the_tokens_and_is_remembered(self):
        b, srv, errs = self.open(PHONE, "dark")
        self.sign_in(b)
        self.until(b, lambda g: g.get("auth") == "in" and g.get("tree"), what="signed in")
        self.ev(b, "document.getElementById('scheme-btn').click()")
        got = self.until(b, lambda g: g.get("scheme") == "light", what="the light scheme")
        self.assertEqual(norm(got["tokens"]["--night"]), norm(self.live["light"]["--night"]))
        from sampo import shot
        shot.load(b, f"http://127.0.0.1:{srv.server_address[1]}/")
        got = self.until(b, lambda g: g.get("auth") == "in", what="after a reload")
        self.assertEqual(got["scheme"], "light", "the viewer's pick outlives a reload")
        self.assertEqual(got["csp"], [])
        self.assertEqual(errs, [])

    VIEWS = ("org", "members", "projects", "machines", "pipeline", "sessions", "tasks", "lanes", "trains", "claims", "costs", "deployments", "providers")

    def test_the_work_tree_keeps_its_own_size_under_the_shells_icon_rule(self):
        # the shell sizes every svg to 18 px (:where(svg:not(.ch-svg))); the tree's drawing sets its size itself, so it is
        # as wide as its zoom says and not an 18 px dot in a 20 px stage (seen in the 2026-12-13 shots)
        sys.path.insert(0, os.path.join(PLUGIN, "lib"))
        b, srv, errs = self.open(WIDE, "dark")
        self.sign_in(b)
        self.until(b, lambda g: g.get("auth") == "in" and len(g.get("tree") or []) >= 1, what="signed in")
        self.ev(b, "document.querySelector('#nav a[data-view=tree]').click()")
        for _ in range(60):
            if self.ev(b, "document.querySelectorAll('.wt-n').length") >= 5:
                break
            b.wait("factory-test.never", 0.25)
        box = self.ev(b, "(() => { const r = document.querySelector('.wt-svg').getBoundingClientRect(); "
                         "return [Math.round(r.width), Math.round(r.height), document.querySelector('.wt-svg').getAttribute('width')]; })()")
        self.assertGreater(box[0], 600, f"the drawing is as wide as its layout: {box}")
        self.assertEqual(str(box[0]), box[2], "the rendered width is the width the zoom set")
        self.assertGreater(box[1], 60, box)
        self.assertEqual(errs, [])


    def visit(self, b, view, *, expected="ready"):
        self.ev(b, f"document.querySelector('#nav a[data-view={view}]').click()")
        ready = READY.replace("__VIEW__", json.dumps(view))
        result = b.call("Runtime.evaluate", b.sid, expression=ready, awaitPromise=True, returnByValue=True, _within=32)
        outcome = result["result"].get("value")
        if outcome != expected:
            seen = self.ev(b, "(function(){var v=document.getElementById('view');return document.documentElement.dataset.view+'|'+((v.querySelector('.fv')||{dataset:{}}).dataset.state)+'|'+(v.querySelector('.skel,[aria-busy=true],.fv-loading')||{outerHTML:'-'}).outerHTML.slice(0,160)+'|'+v.innerHTML.slice(0,200)})()")
            self.fail(f"the {view} view expected {expected}, observed {outcome}: {seen}")

    def test_task_comparison_bars_fit_the_served_shell(self):
        # The shell gives ordinary SVG icons an 18px square. The chart track must match the fill.
        for size in (WIDE, PHONE):
            with self.subTest(size=size):
                b, srv, errors = self.open(size, "light")
                srv.fixtures = srv.showcase = True
                srv.machines[NW] = fixture_machines()
                self.sign_in(b)
                self.until(b, lambda g: len(g.get("tree") or []) >= 12)
                self.visit(b, "tasks")
                bars = self.ev(b, """Array.from(document.querySelectorAll("#view [data-task-count] svg"), s => {
                  const r = s.getBoundingClientRect(), f = s.querySelector("rect").getBoundingClientRect();
                  return [Number(s.parentNode.querySelector(".fv-mono").textContent), r.width, r.height, f.width, f.height, r.right];
                })""")
                self.assertIn(0, [bar[0] for bar in bars], "the fixture has a machine with none")
                thick = max(high for _, _, _, _, high, _ in bars)
                self.assertGreater(thick, 0, bars)
                for n, width, track, long, high, right in bars:
                    self.assertGreater(width, 50)
                    # A zero fills nothing. Its rect has no width, and Chromium may give such a box no height either (T-15708)
                    self.assertAlmostEqual(track, high if n else thick, delta=0.5, msg=f"the bar of {n}")
                    self.assertEqual(long > 0, n > 0, f"the bar of {n} is filled {long} px")
                    self.assertLessEqual(right, size[0])
                self.assertEqual(errors, [])
                self.doCleanups()

    def test_every_view_screens_for_review(self):
        """FACTORY_SHOTS=dir saves each view (overview, machines, sessions, tasks, lanes, trains, costs, deployments,
        providers) and the sign-in, at both widths in both schemes, on the fixture fleet, for a look. Skipped without it."""
        out = os.environ.get("SAMPO_FACTORY_SHOTS") or os.environ.get("FACTORY_SHOTS")  # a Claude Code shell strips SAMPO_*
        if not out:
            self.skipTest("FACTORY_SHOTS=dir saves every view for review")
        os.makedirs(out, exist_ok=True)

        def save(b, name):
            with open(os.path.join(out, name + ".png"), "wb") as f:
                f.write(b.full()[0])

        for size in (WIDE, PHONE):
            for scheme in ("dark", "light"):
                tag = f"{size[0]}-{scheme}"
                b, srv, errs = self.open(size, scheme)
                self.until(b, lambda g: g.get("signin") and g.get("auth") == "out", what="the sign-in form")
                save(b, f"{tag}-signin")
                srv.fixtures = srv.showcase = True
                srv.machines[NW] = fixture_machines()
                self.sign_in(b)
                self.until(b, lambda g: len(g.get("tree") or []) >= 12, what="signed in")
                for view in self.VIEWS:
                    self.visit(b, view)
                    b.wait("factory-test.never", 1.0)  # the rows' arrival, the rings' settle
                    save(b, f"{tag}-{view}")
                self.assertEqual(errs, [], f"{tag}: no console error on any view")
                self.doCleanups()

    def shoot_served(self, out, sizes=SERVED_SIZES, schemes=SERVED_SCHEMES, pages=SERVED_PAGES):
        """The served pages (the sign-in, then each view of the shell) at each of sizes in each of schemes, a full page
        each, named page-width-scheme.png in out, on the fixture fleet; no console error on any of them."""
        os.makedirs(out, exist_ok=True)
        for size in sizes:
            for scheme in schemes:
                tag = f"{size[0]}-{scheme}"
                b, srv, errs = self.open(size, scheme)

                def save(page):
                    with open(os.path.join(out, f"{page}-{size[0]}-{scheme}.png"), "wb") as f:
                        f.write(b.full()[0])

                self.until(b, lambda g: g.get("signin") and g.get("auth") == "out", what="the sign-in form")
                if "signin" in pages:
                    save("signin")
                srv.fixtures = srv.showcase = True
                srv.machines[NW] = fixture_machines()
                self.sign_in(b)
                self.until(b, lambda g: len(g.get("tree") or []) >= 12, what="signed in")
                for page in pages:
                    if page == "signin":
                        continue
                    self.visit(b, page)
                    b.wait("factory-test.never", 1.0)  # the rows' arrival, the rings' settle
                    save(page)
                self.assertEqual(errs, [], f"{tag}: no console error on a served page")
                self.doCleanups()

    def test_the_served_pages_are_committed_shots_of_both_schemes_and_widths(self):
        """T-12210: design/shots/served holds every served page at 1440 and 390 wide, dark and light: a PNG of that width,
        a full page and not a stub, and dark not the same file as light."""
        from sampo import img
        for size in SERVED_SIZES:
            for page in SERVED_PAGES:
                data = {}
                for scheme in SERVED_SCHEMES:
                    path = os.path.join(SERVED_DIR, f"{page}-{size[0]}-{scheme}.png")
                    self.assertTrue(os.path.isfile(path), f"{path} is committed")
                    with open(path, "rb") as f:
                        data[scheme] = f.read()
                    self.assertEqual(data[scheme][:8], b"\x89PNG\r\n\x1a\n", f"{path} is a PNG")
                    info = img.info(path)
                    self.assertEqual(info["width"], size[0], f"{path} is {size[0]} px wide")
                    self.assertGreaterEqual(info["height"], 200, f"{path} is a full page, not a stub")
                self.assertNotEqual(data["dark"], data["light"], f"{page} at {size[0]}: dark and light differ")

    def test_the_served_pages_reshoot_to_the_committed_sizes(self):
        """A browser re-shoots the sign-in and the overview at 1440 dark and at 390 light: each width matches its committed
        shot and each height is within 3%. The shots go to a temp folder. FACTORY_SERVED_SHOTS=DIR shoots the whole set
        into DIR and keeps it, a page with no committed shot yet too: that is how the set is made. It then still names a
        page that has outgrown its committed shot."""
        import shutil
        import tempfile
        from sampo import img
        out = os.environ.get("SAMPO_FACTORY_SERVED_SHOTS") or os.environ.get("FACTORY_SERVED_SHOTS")  # a Claude Code shell strips SAMPO_*
        tmp = None if out else tempfile.mkdtemp(prefix="served-shots-")
        pages = SERVED_PAGES if out else ("signin", "org")
        combos = [(z, s) for z in SERVED_SIZES for s in SERVED_SCHEMES] if out else (((1440, 900), "dark"), ((390, 844), "light"))
        committed = {}
        for size, scheme in combos:
            for page in pages:
                name = f"{page}-{size[0]}-{scheme}.png"
                if not out or os.path.isfile(os.path.join(SERVED_DIR, name)):
                    committed[name] = img.info(os.path.join(SERVED_DIR, name))
        out = out or tmp
        try:
            for size, scheme in combos:
                self.shoot_served(out, sizes=(size,), schemes=(scheme,), pages=pages)
            for name, old in committed.items():
                new = img.info(os.path.join(out, name))
                self.assertEqual(new["width"], old["width"], f"{name}: the width")
                self.assertLessEqual(abs(new["height"] - old["height"]), max(12, old["height"] * 0.03),
                                     f"{name}: height {new['height']} against the committed {old['height']}")
        finally:
            if tmp:
                shutil.rmtree(tmp, True)


# T-12696: every finished prototype look is a selectable theme on every view.
LOOKS = ("glass", "signal-board", "manifest-plate", "night-floor", "current", "orrery", "flow", "pneumatic", "braid", "metro")
HERO_LOOKS = LOOKS[:9]  # the Fleet hero's mechanisms (hero.js); metro came with its Overview page (T-13761)
LOOK_KEY = "sampo-factory-look"

# the first panel-like thing on a view, so a signature reads what the look gave the app
SIGNATURE = """(function(){
  var cs=function(e){return e?getComputedStyle(e):null};
  var v=document.getElementById('view'), t=document.getElementById('title');
  var p=v&&v.querySelector('.panel,.tile,.fv-card-s,.fv-kpis');
  var r=document.documentElement, rs=getComputedStyle(r), b=cs(document.body), ps=cs(p), ts=cs(t);
  return JSON.stringify([rs.getPropertyValue('--fx-ground').trim(), rs.getPropertyValue('--fx-accent').trim(),
    b.backgroundColor, ts&&ts.fontFamily, ts&&ts.color, ps&&ps.borderRadius, ps&&ps.backgroundColor,
    rs.getPropertyValue('--fx-font-display').trim()]);
})()"""

# every visible text against the layers behind it (WCAG 2: 4.5, large text 3)
CONTRAST_LIB = """
  function num(s){return parseFloat(s)}
  function parse(c){
    if(!c) return null; c=c.trim();
    var m=c.match(/^#([0-9a-f]{6})$/i);
    if(m) return [parseInt(m[1].slice(0,2),16),parseInt(m[1].slice(2,4),16),parseInt(m[1].slice(4,6),16),1];
    m=c.match(/^color\\(srgb ([^)]*)\\)$/);  // what color-mix() computes to
    if(m){var q=m[1].split(/[ \\/]+/).filter(Boolean).map(num);
      if(q.length<3||q.some(isNaN)) return null;
      return [q[0]*255,q[1]*255,q[2]*255,q.length>3?q[3]:1]}
    m=c.match(/^rgba?\\(([^)]*)\\)$/);
    if(!m) return null;
    var p=m[1].split(/[ ,\\/]+/).filter(Boolean).map(num);
    if(p.length<3||p.some(isNaN)) return null;
    return [p[0],p[1],p[2],p.length>3?p[3]:1];
  }
  function over(top,bot){var a=top[3];return [top[0]*a+bot[0]*(1-a),top[1]*a+bot[1]*(1-a),top[2]*a+bot[2]*(1-a),1]}
  function lum(c){var f=function(v){v/=255;return v<=0.03928?v/12.92:Math.pow((v+0.055)/1.055,2.4)};return 0.2126*f(c[0])+0.7152*f(c[1])+0.0722*f(c[2])}
  function ratio(a,b){var x=lum(a),y=lum(b);return (Math.max(x,y)+0.05)/(Math.min(x,y)+0.05)}
  var root=document.documentElement;
  var base=parse(getComputedStyle(root).getPropertyValue('--fx-ground'))||parse(getComputedStyle(document.body).backgroundColor)||[255,255,255,1];
  function backdrop(el){
    var layers=[];
    for(var e=el;e;e=e.parentElement){
      var c=parse(getComputedStyle(e).backgroundColor);
      if(c&&c[3]>0){layers.push(c); if(c[3]>=1) break;}
    }
    var out=base.slice(); out[3]=1;
    for(var i=layers.length-1;i>=0;i--) out=over(layers[i],out);
    // An SVG label may sit directly on a painted shape. Only use a circle that covers the full label.
    var shape=el.previousElementSibling;
    if(el instanceof SVGTextElement && shape instanceof SVGCircleElement){
      var style=getComputedStyle(shape), fill=parse(style.fill), m=shape.getScreenCTM();
      if(fill && m && style.visibility==='visible' && style.display!=='none'){
        var inv=m.inverse(), box=el.getBoundingClientRect();
        if([box.left,box.right].every(x=>[box.top,box.bottom].every(y=>
            shape.isPointInFill(new DOMPoint(x,y).matrixTransform(inv))))){
          fill[3]*=num(style.fillOpacity)*opacity(shape);
          out=over(fill,out);
        }
      }
    }
    return out;
  }
  function opacity(el){var o=1;for(var e=el;e;e=e.parentElement){o*=num(getComputedStyle(e).opacity)}return o}
"""
CONTRAST = "(function(){" + CONTRAST_LIB + """
  var bad=[], n=0, seen=new Set();
  var w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);
  while(w.nextNode()){
    var tn=w.currentNode, el=tn.parentElement;
    if(!el||!tn.nodeValue.trim()) continue;
    if(/^(SCRIPT|STYLE|OPTION|NOSCRIPT|TITLE)$/i.test(el.tagName)) continue;
    if(seen.has(el)) continue; seen.add(el);
    var cs=getComputedStyle(el);
    if(cs.visibility==='hidden'||cs.display==='none') continue;
    if(el.matches(':disabled')||el.closest('[aria-hidden=true]')) continue;
    var rc=el.getClientRects(); if(!rc.length||rc[0].width<2||rc[0].height<2) continue;
    var op=opacity(el); if(op<0.05) continue;
    var fg=parse(el instanceof SVGElement?cs.fill:cs.color); if(!fg) continue;
    var bg=backdrop(el);
    fg[3]=fg[3]*op; var f=over(fg,bg);
    var size=num(cs.fontSize), wt=num(cs.fontWeight)||400;
    var need=(size>=24||(size>=18.66&&wt>=700))?3:4.5;
    var r=ratio(f,bg); n++;
    if(r<need) bad.push({text:tn.nodeValue.trim().slice(0,30),tag:el.tagName+'.'+(el.getAttribute('class')||''),fg:cs.color,bg:'rgb('+bg.slice(0,3).map(Math.round)+')',ratio:Math.round(r*100)/100,need:need});
  }
  return JSON.stringify({bad:bad.slice(0,8),nbad:bad.length,n:n,hscroll:root.scrollWidth>window.innerWidth+1});
})()"""

# the gold text (reconnecting status, owner badge, Tasks count) and the Look select, measured where they sit
PROBES = "(function(){" + CONTRAST_LIB + """
  var r=document.documentElement, was=r.dataset.link; r.dataset.link='reconnecting';
  var host=document.createElement('div'); host.className='panel';
  host.innerHTML='<span class="badge r-owner">owner</span><div class="m-tasks"><span class="q"><b>3</b> tasks</span></div>';
  document.getElementById('view').appendChild(host);
  function text(name,el){
    var fg=parse(getComputedStyle(el).color), bg=backdrop(el), f=over(fg,bg);
    return {name:name,ratio:Math.round(ratio(f,bg)*100)/100,fg:getComputedStyle(el).color,bg:'rgb('+bg.slice(0,3).map(Math.round)+')'};
  }
  var out={gold:[text('link',document.getElementById('link')),text('owner',host.querySelector('.badge')),text('tasks',host.querySelector('b'))]};
  host.remove(); if(was===undefined) delete r.dataset.link; else r.dataset.link=was;
  var s=document.getElementById('look-pick'), cs=getComputedStyle(s), bg=backdrop(s.parentElement);
  var bc=parse(cs.borderTopColor), line=bc?over(bc,bg):bg;
  out.border={ratio:Math.round(ratio(line,bg)*100)/100,width:cs.borderTopWidth,colour:cs.borderTopColor};
  s.focus(); var fs=getComputedStyle(s), oc=parse(fs.outlineColor), ol=oc?over(oc,bg):bg;
  out.focus={visible:s.matches(':focus-visible'),style:fs.outlineStyle,width:fs.outlineWidth,ratio:Math.round(ratio(ol,bg)*100)/100};
  s.blur();
  return JSON.stringify(out);
})()"""

# A failed view also has readable text. Wait for the requested content, then let fonts,
# finite transitions and two consecutive frames settle before taking measurements.
READY = """new Promise(resolve => {
  const name = __VIEW__, limit = performance.now() + 30000;
  function state(){
    const v = document.getElementById('view');
    if(!v || document.documentElement.dataset.view !== name ||
       v.querySelector('.skel,[aria-busy=true],.fv-loading')) return;
    const f = v.querySelector('.fv');
    if(f && f.dataset.fv === name && v.dataset.state === 'error') return 'error';
    // T-13761: "org" is the Overview now. It has no frame and no tiles (they moved to "organization"): its body holds the
    // look's page, or the Fleet hero, once drawn, and a failed machines reply puts the "Could not load this" panel beside it,
    // which is an error, never a ready view.
    if(!f && name === 'org' && v.querySelector('.state.err')) return 'error';
    const content = name === 'org' ? v.querySelector('.overview-body > *') :
                    name === 'organization' ? v.querySelector('.tiles') :
                    name === 'machines' ? v.querySelector('#machines-list') :
                    f && f.dataset.fv === name && v.dataset.state === 'ready';
    if(!content || document.fonts.status !== 'loaded') return;
    if(v.getAnimations({subtree:true}).some(a => a.playState === 'running' &&
         Number.isFinite(a.effect.getComputedTiming().endTime))) return;
    return 'ready';
  }
  let frames = 0;
  function check(){
    const status = state();
    frames = status === 'ready' ? frames + 1 : 0;
    if(status === 'error' || frames === 2) resolve(status);
    else if(performance.now() >= limit) resolve('timeout');
    else requestAnimationFrame(check);
  }
  requestAnimationFrame(check);
})"""


class LooksFiles(unittest.TestCase):
    """The shell loads the looks and the stylesheet declares both schemes of every one."""

    def test_the_shots_draw_a_made_up_shop_and_no_task_of_this_project(self):
        rows = json.dumps([fixture_machines(), fixture_feeds()])
        ids = set(re.findall(r"T-\d+", rows))
        self.assertGreater(len(ids), 15)
        self.assertEqual([i for i in ids if not re.fullmatch(r"T-1\d\d", i)], [], "a sample id has three digits")

    def test_every_look_has_a_committed_shot_in_both_schemes_and_widths(self):  # T-12280
        """design/shots/looks holds a PNG of the Floor for each look, at 1440 and 390 wide, dark and light: the width is
        right, the page is not a stub, and dark is not the same file as light."""
        from sampo import img
        for look in LOOKS:
            for size in SERVED_SIZES:
                data = {}
                for scheme in SERVED_SCHEMES:
                    path = os.path.join(LOOK_SHOTS_DIR, f"{look}-{size[0]}-{scheme}.png")
                    self.assertTrue(os.path.isfile(path), f"{path} is committed")
                    with open(path, "rb") as f:
                        data[scheme] = f.read()
                    self.assertEqual(data[scheme][:8], b"\x89PNG\r\n\x1a\n", f"{path} is a PNG")
                    info = img.info(path)
                    self.assertEqual(info["width"], size[0], f"{path} is {size[0]} px wide")
                    self.assertGreaterEqual(info["height"], 200, f"{path} is a page, not a stub")
                self.assertNotEqual(data["dark"], data["light"], f"{look} at {size[0]}: dark and light differ")

    def test_served_index_has_looks_and_a_picture_of_each(self):  # T-15708
        """The page as the hub serves it offers every look by name, and design/shots/looks holds pictures of those looks and
        no others: a look added to or dropped from the page changes the set."""
        from sampo.factory import web
        status, raw = web._page(None, {}, None)
        self.assertEqual(status, 200)
        page = raw.body.decode("utf-8")
        pick = re.search(r'<select id="look-pick"[^>]*>(.*?)</select>', page, re.S)
        self.assertIsNotNone(pick, "the served page has the look switcher")
        options = re.findall(r'<option value="([^"]+)">([^<]+)</option>', pick.group(1))
        self.assertEqual([v for v, _ in options], list(LOOKS))
        self.assertEqual([v for v, name in options if not name.strip()], [], "every look has a name to pick it by")
        self.assertEqual(sorted(os.listdir(LOOK_SHOTS_DIR)),
                         sorted(f"{v}-{size[0]}-{scheme}.png" for v, _ in options for size in SERVED_SIZES for scheme in SERVED_SCHEMES))

    def test_the_shell_loads_the_looks_and_carries_the_switcher(self):
        page = text("index.html")
        self.assertRegex(page, r'<link[^>]*href="/static/looks\.css"[^>]*nonce="__NONCE__"')
        self.assertRegex(page, r'<script[^>]*src="/static/looks\.js"[^>]*nonce="__NONCE__"')
        self.assertIn('id="look-pick"', page)
        self.assertLess(page.index("/static/looks.js"), page.index("/static/factory.js"),
                        "the look is applied before the app paints")

    def test_every_look_but_the_default_declares_a_dark_and_a_light_theme(self):
        css = text("looks.css")
        for look in LOOKS[1:]:
            for scheme in ("dark", "light"):
                self.assertIn(f'[data-look="{look}"][data-fx-theme="{scheme}"]', css, f"{look} {scheme}")

    def test_the_registry_names_every_look_once(self):
        js = text("looks.js")
        for look in LOOKS:
            self.assertEqual(js.count(f'id: "{look}"'), 1, f"{look} is registered once")

    def test_every_look_names_its_floor_mechanism_and_has_a_design_pass(self):  # T-12280
        """A look missing from FLOOR_MECH silently wore the Orrery (metro did); the committed shots carry a design review."""
        mech = re.search(r"const FLOOR_MECH = \{(.*?)\};", text("floor-looks.js"), re.S).group(1)
        review = text("DESIGN.md", os.path.join(WEB, "design")).partition("## Floor looks: design pass")[2]
        rows = re.findall(r"^\| ([a-z-]+) \| (pass|fix)", review, re.M)
        for look in LOOKS:
            self.assertRegex(mech, r'(?:^|[\s,{])"?%s"?: "' % re.escape(look), f"{look} names the mechanism its Floor draws")
        self.assertEqual(sorted(rows), sorted((look, "pass") for look in LOOKS), "every look was reviewed and none is left to fix")


class LooksBase(unittest.TestCase):
    setUp = Page.setUp
    open = Page.open
    look = Page.look
    ev = Page.ev
    until = Page.until
    sign_in = Page.sign_in

    PAGES = True  # False: no look page registers, so the Overview draws the Fleet hero (pages.js host()'s fallback)

    def boot(self, size, scheme, **kw):
        kw.setdefault("pages", self.PAGES)
        b, srv, errs = self.open(size, scheme, **kw)
        srv.fixtures = srv.showcase = True
        srv.machines[NW] = fixture_machines()
        self.sign_in(b)
        self.until(b, lambda g: g.get("auth") == "in" and len(g.get("tree") or []) >= 12, what="signed in")
        return b, srv, errs

    def pick(self, b, look):
        got = self.ev(b, "(function(){var s=document.getElementById('look-pick');s.value=%s;"
                         "s.dispatchEvent(new Event('change',{bubbles:true}));"
                         "return document.documentElement.dataset.look})()" % json.dumps(look))
        self.assertEqual(got, look, f"picking {look}")

    visit = Page.visit

    def hero(self, b):  # a look's own script draws it a moment after the pick
        for _ in range(80):
            if (got := self.ev(b, HERO)) != "null":
                break
            b.wait("factory-test.never", 0.25)
        self.assertNotEqual(got, "null", "the Overview has a hero")
        return json.loads(got)

    def signature(self, b):
        return self.ev(b, SIGNATURE)

    def floors(self, b, looks):
        """(look, png) of the Floor under each look: how the pictures in design/shots/looks are taken."""
        from sampo import shot
        slow = unittest.mock.patch.object(shot, "CALL_S", 150)  # a loaded machine paints glass's blur in over 30 s
        slow.start()
        self.addCleanup(slow.stop)
        # the stand-in hub drops its first stream: a picture taken meanwhile says "Retrying…" where a hub at work says "Live"
        self.until(b, lambda g: "reconnecting" in g["links"] and g.get("link") == "live", what="the reopened stream")
        for look in looks:
            self.pick(b, look)
            self.visit(b, "floor")
            b.wait("factory-test.never", 0.8)
            yield look, b.full()[0]


# T-15708: how far picture b is from picture a, in percent of 8 px cells whose mean colour moved by more than 24 of 255. The
# browser decodes and averages them, so a letter's edge drawn by another build of the browser is no difference; a page that
# grew or shrank counts the rows only one picture has.
DRIFT = """(async (a, b) => {
  const bitmap = s => createImageBitmap(new Blob([Uint8Array.from(atob(s), c => c.charCodeAt(0))], {type: "image/png"}));
  const x = await bitmap(a), y = await bitmap(b);
  const w = Math.ceil(Math.max(x.width, y.width) / 8), h = Math.ceil(Math.max(x.height, y.height) / 8);
  const cells = i => {
    const g = new OffscreenCanvas(w, h).getContext("2d");
    g.imageSmoothingQuality = "high";
    g.drawImage(i, 0, 0, i.width / 8, i.height / 8);
    return g.getImageData(0, 0, w, h).data;
  };
  const p = cells(x), q = cells(y);
  let moved = 0;
  for (let i = 0; i < p.length; i += 4) if ([0, 1, 2, 3].some(k => Math.abs(p[i + k] - q[i + k]) > 24)) moved++;
  return 100 * moved / (w * h);
})(%s, %s)"""


class LooksPictures(LooksBase):
    """design/shots/looks is where a person sees what each look is like without a hub of their own, so it must show the page
    as it is now. The shell changed on 2026-12-26 and the pictures kept the old one: nothing compared the two (T-15708)."""
    # Measured: two runs of one page are 0 to 0.1 apart and text drawn a little heavier 0.05 to 0.25; one link gone from the
    # sidebar or another accent is 0.66 to 1.33, and the pictures from before that change were 9.7 to 21.
    MOST = 0.5

    def drift(self, b, old, new):
        import base64
        arg = lambda png: json.dumps(base64.b64encode(png).decode("ascii"))
        return evaluated(self, b.call("Runtime.evaluate", b.sid, expression=DRIFT % (arg(old), arg(new)),
                                      awaitPromise=True, returnByValue=True))

    def compare(self, size, scheme, looks):
        b, srv, errs = self.boot(size, scheme)
        far = {}
        for look, png in self.floors(b, looks):
            name = f"{look}-{size[0]}-{scheme}.png"
            with open(os.path.join(LOOK_SHOTS_DIR, name), "rb") as f:
                got = self.drift(b, f.read(), png)
            if got > self.MOST:
                far[name] = round(got, 2)
        # the smallest change of the shell worth a new picture, one sidebar link gone, is over the limit
        self.ev(b, "document.querySelectorAll('#nav a[data-view]')[2].style.display = 'none'")
        self.assertGreater(self.drift(b, png, b.full()[0]), self.MOST, f"{name}: a page with a link less is told apart")
        self.assertEqual(errs, [])
        self.assertEqual(far, {}, "percent of each picture that no longer shows the page. Take them again with "
                         "FACTORY_LOOK_SHOTS=plugin/web/factory/design/shots/looks python3 plugin/tests/run.py "
                         "test_factory_ui.LooksShots, and look at them")

    def test_factory_surface_regression_wide(self):  # every look once over the two tests: half here, half on the phone
        self.compare((1440, 900), "dark", LOOKS[::2])

    def test_factory_surface_regression_phone(self):
        self.compare(PHONE, "light", LOOKS[1::2])


class Looks(LooksBase):
    def test_the_switcher_lists_every_look_and_starts_on_glass(self):
        b, srv, errs = self.boot(WIDE, "dark")
        got = self.ev(b, "JSON.stringify([Array.from(document.getElementById('look-pick').options).map(function(o){return o.value}),"
                         "document.documentElement.dataset.look,document.getElementById('look-pick').value])")
        self.assertEqual(json.loads(got), [list(LOOKS), "glass", "glass"])
        self.assertEqual(errs, [])

    def test_every_look_gives_the_app_its_own_tokens_in_both_schemes(self):
        for scheme in ("dark", "light"):
            b, srv, errs = self.boot(WIDE, scheme)
            sigs = {}
            for look in LOOKS:
                self.pick(b, look)
                b.wait("factory-test.never", 0.2)
                sigs[look] = self.signature(b)
            self.assertEqual(len(set(sigs.values())), len(LOOKS), f"{scheme}: each look has its own signature: {sigs}")
            self.assertEqual(errs, [])
            self.doCleanups()

    def test_picking_a_look_restyles_all_nine_views_without_a_reload(self):
        b, srv, errs = self.boot(WIDE, "dark")
        self.ev(b, "window.__marker='kept'")
        seen = {}
        for view in Page.VIEWS:
            self.visit(b, view)
            for look in LOOKS:
                self.pick(b, look)
                b.wait("factory-test.never", 0.15)
                seen.setdefault(view, {})[look] = self.signature(b)
            self.assertEqual(len(set(seen[view].values())), len(LOOKS), f"{view}: every look restyles it: {seen[view]}")
        self.assertEqual(self.ev(b, "window.__marker"), "kept", "no reload")
        self.assertEqual(self.look(b)["csp"], [])
        self.assertEqual(errs, [])

    def test_the_floor_says_each_trains_state_as_the_report_sends_it(self):  # T-12280 design pass
        """The report carries a train's state at its top and a lane only the train's id, so every train read "unknown"."""
        b, srv, errs = self.boot(WIDE, "dark")
        self.pick(b, "metro")
        self.visit(b, "floor")
        got = json.loads(self.ev(b, "JSON.stringify([document.querySelector('[data-look-root]').dataset.lookRoot,"
                                    "Array.prototype.map.call(document.querySelectorAll('.lk-trains li'),function(e){return e.innerText.replace(/\\s+/g,' ').trim()}).sort()])"))
        self.assertEqual(got, ["night-floor", ["tr-40 green", "tr-41 running"]])
        self.assertEqual(errs, [])

    def test_the_pick_outlives_a_reload_in_this_browser(self):
        from sampo import shot
        b, srv, errs = self.boot(PHONE, "dark")
        self.pick(b, "orrery")
        self.assertEqual(json.loads(self.ev(b, "JSON.stringify(localStorage.getItem(%s))" % json.dumps(LOOK_KEY))), "orrery")
        shot.load(b, f"http://127.0.0.1:{srv.server_address[1]}/")
        self.until(b, lambda g: g.get("auth") == "in", what="after a reload")
        self.assertEqual(self.ev(b, "document.documentElement.dataset.look"), "orrery")
        self.assertEqual(self.ev(b, "document.getElementById('look-pick').value"), "orrery")
        self.assertEqual(self.look(b)["csp"], [])
        self.assertEqual(errs, [])

    def test_a_refused_store_still_switches_and_never_throws(self):
        from sampo import shot
        b, srv, errs = self.open(WIDE, "dark")
        b.call("Page.addScriptToEvaluateOnNewDocument", b.sid, source=(
            "Storage.prototype.getItem=function(){throw new Error('refused')};"
            "Storage.prototype.setItem=function(){throw new Error('refused')};"))
        shot.load(b, f"http://127.0.0.1:{srv.server_address[1]}/" + LANDING)
        self.sign_in(b)
        self.until(b, lambda g: g.get("auth") == "in" and g.get("tree"), what="signed in with storage refused")
        self.assertEqual(self.ev(b, "document.documentElement.dataset.look"), "glass", "the default when nothing can be read")
        self.pick(b, "braid")
        self.assertEqual(self.ev(b, "document.documentElement.dataset.look"), "braid")
        self.assertEqual([e for e in errs if "refused" in e], [], "the refusal is caught, never surfaced")

    def test_an_unknown_stored_look_falls_back_to_glass(self):
        from sampo import shot
        b, srv, errs = self.boot(WIDE, "dark")
        self.ev(b, "localStorage.setItem(%s,%s)" % (json.dumps(LOOK_KEY), json.dumps("<script>alert(1)</script>")))
        shot.load(b, f"http://127.0.0.1:{srv.server_address[1]}/")
        self.until(b, lambda g: g.get("auth") == "in", what="after a reload")
        self.assertEqual(self.ev(b, "document.documentElement.dataset.look"), "glass")
        self.assertEqual(self.ev(b, "document.getElementById('look-pick').value"), "glass")
        self.assertEqual(errs, [])

    def test_a_pick_in_another_tab_restyles_this_tab_and_is_not_stored_again(self):
        b, srv, errs = self.boot(WIDE, "dark")
        self.visit(b, "org")
        self.ev(b, "window.dispatchEvent(new StorageEvent('storage',{key:%s,newValue:%s}))" % (json.dumps(LOOK_KEY), json.dumps("orrery")))
        self.assertEqual(self.ev(b, "document.documentElement.dataset.look"), "orrery", "this tab follows the other tab's pick")
        self.assertEqual(self.ev(b, "document.getElementById('look-pick').value"), "orrery")
        self.assertEqual(self.ev(b, "(document.querySelector('#view .page-host')||{dataset:{}}).dataset.look"), "orrery",
                         "the Overview's page follows too")
        self.assertIsNone(self.ev(b, "localStorage.getItem(%s)" % json.dumps(LOOK_KEY)), "the other tab already stored it")
        self.ev(b, "window.dispatchEvent(new StorageEvent('storage',{key:null,newValue:null}))")
        self.assertEqual(self.ev(b, "document.documentElement.dataset.look"), "glass", "a cleared store is the default")
        self.assertEqual(errs, [])


class LooksContrast(LooksBase):
    """Each look, light and dark, reads on every view at the wide and the phone width."""

    def test_visit_rejects_an_error_screen_instead_of_measuring_its_text(self):
        b, srv, errs = self.boot(PHONE, "dark")
        self.visit(b, "tasks")
        # Hold the same route at its error state. Even a failed view has enough text to pass a contrast check.
        self.ev(b, """window.addEventListener('click', e => {e.preventDefault(); e.stopImmediatePropagation()},
                     {once:true, capture:true});
                     document.getElementById('view').dataset.state='error'""")
        with self.assertRaisesRegex(self.failureException, "tasks.*error"):
            self.visit(b, "tasks")
        self.assertEqual(errs, [])

    def test_svg_label_contrast_uses_the_painted_circle_and_catches_invisible_ink(self):
        b, srv, errs = self.boot(PHONE, "dark")
        self.visit(b, "org")
        self.pick(b, "orrery")
        b.wait("factory-test.never", 0.3)
        self.assertEqual(json.loads(self.ev(b, CONTRAST))["bad"], [])
        # The orrery's core is an HTML label over the canvas (page-orrery.js), not an SVG hub: ink set to the ground must be caught.
        # Fresh data draws the label anew, so it is inked and measured in one turn of the page: nothing can redraw it in between.
        core = "document.querySelector('.pg-orrery .o-core-k')"
        for _ in range(50):
            if self.ev(b, f"!!{core}"):
                break
            b.wait("factory-test.never", 0.2)
        bad = json.loads(self.ev(b, f"({core}.style.color = getComputedStyle(document.documentElement).getPropertyValue('--fx-ground'), {CONTRAST})"))["bad"]
        self.assertTrue(any(row["tag"] == "SPAN.o-core-k" and row["ratio"] == 1 for row in bad), bad)
        # The painted-circle path itself: an SVG label in ink equal to the circle under it is invisible, even though the page ground differs.
        self.ev(b, f"(k => k && (k.style.color = ''))({core})")
        # built with CSSOM (style.fill), not style attributes: the page's CSP blocks inline style attributes
        self.ev(b, """(function(){var ns='http://www.w3.org/2000/svg', s=document.createElementNS(ns,'svg'), c=document.createElementNS(ns,'circle'), t=document.createElementNS(ns,'text');
                   s.setAttribute('width','120');s.setAttribute('height','120');s.setAttribute('id','contrast-probe');
                   c.setAttribute('cx','60');c.setAttribute('cy','60');c.setAttribute('r','40');c.style.fill='var(--fx-accent)';
                   t.setAttribute('x','60');t.setAttribute('y','64');t.setAttribute('text-anchor','middle');t.style.fill='var(--fx-accent)';t.textContent='Hub';
                   s.append(c,t);document.getElementById('view').appendChild(s)})()""")
        bad = json.loads(self.ev(b, CONTRAST))["bad"]
        self.assertTrue(any(row["text"] == "Hub" and row["ratio"] == 1 for row in bad), bad)
        self.assertEqual(errs, [])

    def contrast_run(self, size, scheme):
        b, srv, errs = self.boot(size, scheme)
        offenders = []
        for look in LOOKS:
            self.pick(b, look)
            for view in Page.VIEWS:
                self.visit(b, view)
                got = json.loads(self.ev(b, CONTRAST))
                self.assertGreater(got["n"], 3, f"{look}/{view}: the checker saw text")
                if got["bad"] or got["hscroll"]:
                    offenders.append((look, view, got["nbad"], got["bad"][:3], "hscroll" if got["hscroll"] else ""))
        seen = sorted({f"{o[0]}/{o[1]} {x['tag']} {x['fg']} on {x['bg']} {x['ratio']}<{x['need']}" for o in offenders for x in o[3]})
        self.assertEqual(offenders, [], f"{scheme} {size}: text under contrast or a sideways scroll\n" + "\n".join(seen) +
                         "\nhscroll: " + ", ".join(f"{o[0]}/{o[1]}" for o in offenders if o[4]))
        self.assertEqual(errs, [])

    def test_wide_dark(self):
        self.contrast_run((1440, 900), "dark")

    def test_wide_light(self):
        self.contrast_run((1440, 900), "light")

    def test_phone_dark(self):
        self.contrast_run(PHONE, "dark")

    def test_phone_light(self):
        self.contrast_run(PHONE, "light")

    def probe_run(self, scheme):
        self.maxDiff = None
        b, srv, errs = self.boot((1440, 900), scheme)
        weak = []
        for look in LOOKS:
            self.pick(b, look)
            self.visit(b, "org")
            got = json.loads(self.ev(b, PROBES))
            weak += [f"{look} {scheme} {g['name']} {g['fg']} on {g['bg']} {g['ratio']}<4.5" for g in got["gold"] if g["ratio"] < 4.5]
            if got["border"]["ratio"] < 3:
                weak.append(f"{look} {scheme} select border {got['border']}")
            f = got["focus"]
            if f["style"] == "none" or not float(f["width"].rstrip("px") or 0) or f["ratio"] < 3:
                weak.append(f"{look} {scheme} select focus {f}")
        self.assertEqual(weak, [], f"{scheme}: gold text under 4.5:1, a select border under 3:1 or no focus ring")
        self.assertEqual(errs, [])

    def test_gold_text_and_the_look_select_dark(self):
        self.probe_run("dark")

    def test_gold_text_and_the_look_select_light(self):
        self.probe_run("light")


class LooksShots(LooksBase):
    """FACTORY_SHOTS=dir saves every view of each look, wide and phone, dark and light. Skipped without it."""

    def shoot(self, size, scheme):
        out = os.environ.get("SAMPO_FACTORY_SHOTS") or os.environ.get("FACTORY_SHOTS")
        if not out:
            self.skipTest("FACTORY_SHOTS=dir saves each look for review")
        os.makedirs(out, exist_ok=True)
        b, srv, errs = self.boot(size, scheme)
        for look in LOOKS:
            self.pick(b, look)
            for view in Page.VIEWS:
                self.visit(b, view)
                b.wait("factory-test.never", 0.8)
                with open(os.path.join(out, f"{look}-{size[0]}-{scheme}-{view}.png"), "wb") as f:
                    f.write(b.full()[0])
        self.assertEqual(errs, [])

    def test_wide_dark(self):
        self.shoot((1440, 900), "dark")

    def test_wide_light(self):
        self.shoot((1440, 900), "light")

    def test_phone_dark(self):
        self.shoot(PHONE, "dark")

    def test_phone_light(self):
        self.shoot(PHONE, "light")

    def shoot_looks(self, size, scheme):  # T-12280: the committed set, one Floor per look
        out = os.environ.get("SAMPO_FACTORY_LOOK_SHOTS") or os.environ.get("FACTORY_LOOK_SHOTS")
        if not out:
            self.skipTest("FACTORY_LOOK_SHOTS=design/shots/looks re-shoots the committed look shots")
        out = os.path.join(os.path.dirname(PLUGIN), out)  # run.py starts a class in plugin/tests: a relative folder is the repo's
        os.makedirs(out, exist_ok=True)
        b, srv, errs = self.boot(size, scheme)
        for look, png in self.floors(b, LOOKS):
            with open(os.path.join(out, f"{look}-{size[0]}-{scheme}.png"), "wb") as f:
                f.write(png)
        self.assertEqual(errs, [])

    def test_looks_wide_dark(self):
        self.shoot_looks((1440, 900), "dark")

    def test_looks_wide_light(self):
        self.shoot_looks((1440, 900), "light")

    def test_looks_phone_dark(self):
        self.shoot_looks(PHONE, "dark")

    def test_looks_phone_light(self):
        self.shoot_looks(PHONE, "light")


HERO = """(function(){var r=document.querySelector('#view .hero');if(!r)return 'null';
 var q=function(s){return Array.prototype.slice.call(r.querySelectorAll(s))};
 var uniq=function(v,i,a){return a.indexOf(v)===i};
 var b=r.getBoundingClientRect(), d=document.documentElement;
 return JSON.stringify({look:r.dataset.look,mech:r.dataset.mech,
  lanes:q('[data-lane]').map(function(e){return e.dataset.lane}).filter(uniq).sort(),
  trains:q('[data-train]').map(function(e){return e.dataset.train}).filter(uniq).sort(),
  gates:q('[data-gates]').length,
  spend:q('[data-spend]').map(function(e){return e.dataset.spend}).filter(uniq),
  text:r.textContent, w:Math.round(b.width), h:Math.round(b.height), over:d.scrollWidth>d.clientWidth+1})})()"""
MECH = {"glass": "panels", "braid": "braid", "current": "tanks", "flow": "basins", "manifest-plate": "plates",
        "night-floor": "floor", "orrery": "rings", "pneumatic": "pipes", "signal-board": "bins"}
REAL_LANES = sorted(["T-141", "T-131", "T-128", "T-136", "T-140", "T-138", "T-130", "T-119"])


class LooksHero(LooksBase):
    """The Overview hero draws each look's own mechanism from the hub's real lanes, trains and spend (T-12696). Since
    T-13761 each look has its own Overview page (LooksPages); the hero is the fallback for a look whose page does not
    register, so these run with no page served."""
    PAGES = False

    def test_every_look_draws_its_own_mechanism_from_the_real_lanes(self):
        for size, scheme in ((WIDE, "dark"), (PHONE, "light")):
            b, srv, errs = self.boot(size, scheme)
            self.visit(b, "org")
            for look in HERO_LOOKS:
                self.pick(b, look)
                b.wait("factory-test.never", 0.3)
                got = self.hero(b)
                self.assertEqual((got["look"], got["mech"]), (look, MECH[look]), f"{look} draws its own mechanism")
                self.assertEqual(got["lanes"], REAL_LANES, f"{look}: one mark per real lane, none invented")
                self.assertEqual(got["trains"], ["tr-40", "tr-41"], f"{look}: the trains from the lanes")
                self.assertIn("42.71", got["spend"], f"{look}: the spend is the usage rows' total")
                self.assertEqual(got["gates"], 0, f"{look}: the hub sends no gates, so none are drawn")
                self.assertGreater(got["h"], 120, f"{look}: the hero has a body")
                self.assertFalse(got["over"], f"{look} at {size}: the hero fits the page")
                self.assertNotRegex(got["text"], r"NaN|undefined|null|\[object", look)
            self.assertEqual(errs, [])
            self.doCleanups()  # the shared browser holds one lease at a time

    def test_hero_labels_read_and_the_phone_header_keeps_the_brand(self):
        """What the shots showed: an svg label inheriting its mark's stroke is unreadable (the contrast check reads fill
        only), a legend key must wear its stage's colour, and the look picker must not cut the brand on a phone."""
        b, srv, errs = self.boot(PHONE, "dark")
        self.visit(b, "org")
        for look in HERO_LOOKS:
            self.pick(b, look)
            b.wait("factory-test.never", 0.3)
            got = json.loads(self.ev(b, "(function(){var q=function(s){return Array.prototype.slice.call(document.querySelectorAll('#view .hero '+s))};"
                                        "var fill=function(e){return getComputedStyle(e).fill};var w=document.querySelector('.side .brand .word');"
                                        "document.getElementById('link-label').textContent='Live';  /* the usual pill, not the fixture's retry */"
                                        "var sizes=q('svg text').map(e=>{var m=e.getScreenCTM();"
                                        "return parseFloat(getComputedStyle(e).fontSize)*Math.hypot(m.a,m.b)});"
                                        "return JSON.stringify({sizes,stroked:q('svg text').filter(function(e){return getComputedStyle(e).stroke!=='none'}).map(function(e){return e.textContent}),"
                                        "keys:q('circle.hx-key').map(fill).filter(function(v,i,a){return a.indexOf(v)===i}).length,"
                                        "cut:w.scrollWidth>w.clientWidth,dbg:w.scrollWidth+'/'+w.clientWidth})})()"))
            if look != "glass":
                self.assertTrue(got["sizes"], look)
                self.assertGreaterEqual(min(got["sizes"]), 10, f"{look}: font size after SVG scaling")
            self.assertEqual(got["stroked"], [], f"{look}: no hero label is painted over by a stroke")
            self.assertFalse(got["cut"], f"{look}: the brand is whole on a phone " + got.get("dbg", ""))
            if look == "orrery":
                self.assertGreater(got["keys"], 3, "each legend key wears its stage's colour")
        self.assertEqual(errs, [])

    def test_phone_hero_labels_stay_at_nine_px(self):
        """T-12790: a hero label reads at 9 px or more on a phone, at 390 wide and at 360 (the narrowest common phone).
        The check names the look and the label, so a miss says where it is."""
        for size in (PHONE, (360, 780)):
            b, srv, errs = self.boot(size, "dark")
            self.visit(b, "org")
            for look in HERO_LOOKS:
                if look == "glass":
                    continue
                self.pick(b, look)
                sizes = "(function(){return JSON.stringify(Array.prototype.slice.call(document.querySelectorAll('#view .hero svg text')).map(function(e){" \
                        "var m=e.getScreenCTM();return [e.textContent, parseFloat(getComputedStyle(e).fontSize)*Math.hypot(m.a,m.b)]}))})()"
                for _ in range(40):  # the hero draws after its look is picked: wait for its labels, up to 10 s
                    got = json.loads(self.ev(b, sizes))
                    if got:
                        break
                    b.wait("factory-test.never", 0.25)
                self.assertTrue(got, f"{look} at {size[0]} wide: the hero draws no label")
                label, px = min(got, key=lambda x: x[1])
                self.assertGreaterEqual(px, 9, f"{look} at {size[0]} wide: label {label!r} is {px:.1f} px, under 9")
            self.assertEqual(errs, [])
            self.doCleanups()  # the shared browser holds one lease at a time

    def test_a_crowded_braid_stage_keeps_every_mark_on_the_canvas(self):
        b, srv, errs = self.boot(PHONE, "dark")
        self.visit(b, "org")
        self.pick(b, "braid")
        with srv.lock:
            srv.machines[NW][0]["lanes"].extend({"task": f"T-9{i:04d}", "title": "A crowded lane", "stage": "building", "step": "tests",
                                                 "model": "claude-opus-5-5", "project": "sampo", "started": _ago(30)} for i in range(25))
        srv.push.put("machine.online")
        probe = ("(function(){var s=document.querySelector('#view .hero svg.hx');if(!s)return '{\"n\":-1,\"clipped\":-1}';"
                 "var c=s.getBoundingClientRect(), marks=Array.prototype.slice.call(s.querySelectorAll('[data-lane]'));"
                 "return JSON.stringify({n:marks.length,clipped:marks.filter(function(e){return e.getBoundingClientRect().left < c.left - 1}).length})})()")
        got = {"n": -1, "clipped": -1}
        for _ in range(120):  # the hero draws its marks on its own timer: read them once all 25 are drawn, not after a fixed wait
            got = json.loads(self.ev(b, probe))
            if got["n"] >= 25:
                break
            b.wait("factory-test.never", 0.25)
        self.assertGreaterEqual(got["n"], 25, "every lane is drawn as a mark")
        self.assertEqual(got["clipped"], 0, "no mark sits past the left edge, where overflow hides it")
        self.assertEqual(errs, [])

    def test_a_hero_redraws_when_the_hub_reports_a_new_lane(self):
        b, srv, errs = self.boot(WIDE, "dark")
        self.visit(b, "org")
        self.pick(b, "orrery")
        for _ in range(60):
            if srv.streams >= 2:
                break  # the second stream holds the line open: it carries the event below
            b.wait("factory-test.never", 0.25)
        with srv.lock:
            srv.machines[NW][0]["lanes"].append({"task": "T-99001", "title": "A fresh lane", "stage": "verify", "step": "tests",
                                                 "model": "claude-opus-5-5", "project": "sampo", "started": _ago(30)})
        srv.push.put("machine.online")  # the 15 s tick only redraws what it has: the hub's event is what refetches
        for _ in range(100):
            if "T-99001" in self.hero(b)["lanes"]:
                break
            b.wait("factory-test.never", 0.25)
        else:
            self.fail("the new lane never got a mark")
        self.assertEqual(errs, [])

    def test_a_fleet_past_the_drawn_cap_counts_every_lane_and_says_how_many_it_left_out(self):
        b, srv, errs = self.boot(WIDE, "dark")
        self.visit(b, "org")
        self.pick(b, "orrery")
        for _ in range(60):
            if srv.streams >= 2:
                break
            b.wait("factory-test.never", 0.25)
        with srv.lock:
            srv.machines[NW][0]["lanes"].extend(
                {"task": f"T-9{i:04d}", "title": "Bulk lane", "stage": "building", "step": "tests",
                 "model": "claude-opus-5-5", "project": "sampo", "started": _ago(30)} for i in range(152))
        srv.push.put("machine.online")
        for _ in range(100):
            if "160 lanes" in self.hero(b)["text"]:
                break
            b.wait("factory-test.never", 0.25)
        got = self.hero(b)
        self.assertIn("160 lanes", got["text"], "the hero counts the whole fleet, not the first 120 it draws")
        self.assertIn("40 more not drawn", got["text"])
        self.assertEqual(len(got["lanes"]), 120, "the hero draws the first 120 marks and no more")
        self.assertEqual(errs, [])

    def test_missing_fields_leave_the_mark_out_and_invent_nothing(self):
        b, srv, errs = self.boot(WIDE, "dark")
        odd = [{"id": "o1", "name": "odd-1", "online": True, "last_report_at": _ago(5), "sessions": [], "tasks": {},
                "lanes": [{"task": "T-1", "title": "fine", "stage": "building"},
                          {"task": "T-2", "title": "no stage"},
                          {"stage": "review", "title": "no task"},
                          {"task": "T-3", "stage": "in train", "train": {"id": "tr-9", "state": "running"}},
                          {"task": "T-4", "stage": "in train", "train": {"state": "running"}},
                          "not a lane", None]},
               {"id": "o2", "name": "odd-2", "online": False, "last_report_at": _ago(5000)}]
        with srv.lock:
            srv.machines[NW] = odd
        for phase in ("usage", "no usage"):
            if phase == "no usage":
                srv.fixtures = False
            self.visit(b, "machines")
            self.visit(b, "org")
            for look in HERO_LOOKS:
                self.pick(b, look)
                b.wait("factory-test.never", 0.25)
                got = self.hero(b)
                self.assertEqual(got["lanes"], ["T-1", "T-3", "T-4"], f"{look}/{phase}: a lane without a task or a stage has no mark")
                self.assertEqual(got["trains"], ["tr-9"], f"{look}/{phase}: a train without an id is not drawn")
                self.assertEqual(got["gates"], 0, f"{look}/{phase}: no gates were reported, none are drawn")
                self.assertNotRegex(got["text"], r"NaN|undefined|null|\[object", f"{look}/{phase}")
                if phase == "no usage":
                    self.assertEqual(got["spend"], [], f"{look}: no usage rows, no spend mark")
                    self.assertNotIn("$", got["text"], f"{look}: no spend figure is made up")
        self.assertEqual(errs, [])

    def test_an_empty_fleet_draws_the_mechanism_with_no_marks(self):
        b, srv, errs = self.boot(WIDE, "dark")
        with srv.lock:
            srv.machines[NW] = []
        srv.fixtures = False
        self.visit(b, "machines")
        self.visit(b, "org")
        for look in HERO_LOOKS:
            self.pick(b, look)
            b.wait("factory-test.never", 0.2)
            got = self.hero(b)
            self.assertEqual((got["lanes"], got["trains"], got["spend"]), ([], [], []), look)
            self.assertEqual(got["mech"], MECH[look])
        self.assertEqual(errs, [])


def api_reads(srv, what):
    """How many times the hub's log shows a read of the org's `what` (machines, usage)."""
    with srv.lock:
        return sum(1 for r in srv.log if r[1] == f"/api/v1/orgs/{NW}/{what}")


PAGE = """(function(){var r=document.querySelector('#view .page-host');if(!r)return 'null';
 var b=r.getBoundingClientRect(), d=document.documentElement, hd=document.querySelector('.main .head');
 return JSON.stringify({look:r.dataset.look, page:d.dataset.page||'', text:r.textContent, h:Math.round(b.height),
  w:Math.round(b.width), over:d.scrollWidth>d.clientWidth+1, kids:r.querySelectorAll('*').length,
  head:hd ? getComputedStyle(hd).position : ''})})()"""
NEW_LANE = "T-99001"


class LooksPages(LooksBase):
    """T-13761: the Overview is the picked look's own page (pages.js), drawn from the hub's machines and the overview feeds
    (landed, spend_day, allowance, focus, guard, queue); a feed the hub does not send leaves its panel empty, never a guess."""

    def page(self, b, look):
        self.pick(b, look)
        got = None
        for _ in range(40):  # a page draws on its next frame
            raw = self.ev(b, PAGE)
            got = json.loads(raw) if raw != "null" else None
            if got and got["kids"] > 20:
                break
            b.wait("factory-test.never", 0.1)
        self.assertIsNotNone(got, f"{look}: the Overview mounts the look's page")
        return got

    def test_a_live_project_without_a_registered_repo_or_lane_survives_a_large_old_backlog(self):
        b, srv, errs = self.boot(PHONE, "dark", hold=True)
        key = "workshop-123abc"
        with srv.lock:
            srv.empty_registry = True
            m = srv.machines[NW][0]
            srv.machines[NW] = [m]
            m.update(sessions=[{"project": key, "task": "T-700", "id": "live", "seen": _ago(5)},
                               {"project": None, "id": "quiet"}],
                     focus={"project": key, "id": "T-700", "title": "Review shipping", "stage": "executing"},
                     landed={"lanes": 0}, tasks={"blocked": 133, "queued": 705, "active": 0},
                     lanes=[{"project": "other", "task": f"T-{700 + i}", "stage": "blocked", "started": _ago(3 * 86400)}
                            for i in range(133)])
        self.visit(b, "org")
        self.assertFalse(self.page(b, "glass")["over"])
        self.assertEqual(self.ev(b, "document.querySelectorAll('#nav > a').length"), 4)
        self.assertIn("Review shipping", self.ev(b, "document.querySelector('.pg-work').innerText"))
        self.assertIn("133 older blocked lanes", self.ev(b, "document.querySelector('.pg-attention').innerText"))
        self.assertIn("No lane edits in 24h", self.ev(b, "document.querySelector('.pg-lanes').innerText"))
        self.assertEqual(self.ev(b, "document.querySelector('.pg-landed').offsetHeight"), 0)
        self.ev(b, "document.querySelector('.pg-project-row').click()")
        self.until(b, lambda _: self.ev(b, "!!document.querySelector('[data-fv=tasks] .fv-project-link')"), what="project detail")
        detail = self.ev(b, "document.querySelector('#view').innerText")
        self.assertIn("Review shipping", detail)
        self.assertIn("Sessions", detail)
        self.assertNotIn("quiet", detail)
        self.assertNotIn("other", detail)
        self.visit(b, "projects")
        self.assertIn("3 reported · 0 registered", self.ev(b, "document.querySelector('#view').innerText"))
        self.assertEqual(self.ev(b, "document.querySelector('[data-reported-project]').dataset.reportedProject"), key)
        self.assertFalse(self.ev(b, "document.querySelector('.fv-setup').open"))
        self.ev(b, "document.querySelector('.fv-setup summary').click()")
        self.assertTrue(self.ev(b, "!!document.querySelector('[data-form=project]').offsetHeight"))
        self.ev(b, "document.querySelector('#more-btn').click()")
        self.assertTrue(self.ev(b, "document.querySelector('#more-views').open"))
        self.assertIn("Next tasks", self.ev(b, "document.querySelector('#more-views a[data-view=queue]').innerText"))
        self.visit(b, "queue")
        self.assertFalse(self.ev(b, "document.querySelector('#more-views').open"))
        self.assertIn("705 queued · 5 in the machine preview", self.ev(b, "document.querySelector('#view').innerText"))
        matches = self.ev(b, """(() => {
          document.querySelector('#jump').click();
          const input = document.querySelector('#find-query');
          input.value = 'T-700';
          input.dispatchEvent(new Event('input'));
          return [...document.querySelectorAll('#find-results a')].map(a => a.hash);
        })()""")
        self.assertEqual(matches, [f"#/orgs/{NW}/tasks?project={key}", f"#/orgs/{NW}/lanes?task=T-700&project=other"])
        self.assertEqual(errs, [])

    def test_glass_filter_cost_cursor_and_keyboard_find(self):
        b, srv, errs = self.boot((320, 844), "light", hold=True)
        self.visit(b, "org")
        self.assertFalse(self.page(b, "glass")["over"])
        got = self.ev(b, """(() => {
          const q = s => document.querySelector(s);
          q('.pg-filters [data-filter=held]').click();
          const chart = q('.pg-bars');
          chart.dispatchEvent(new KeyboardEvent('keydown', {key:'Home'}));
          chart.dispatchEvent(new KeyboardEvent('keydown', {key:'ArrowRight'}));
          q('.pg-focus summary').click();
          return [Array.from(document.querySelectorAll('.pg-plot .pg-row .pg-id'), el => el.textContent),
            chart.getAttribute('aria-valuenow'), q('.pg-focus details').open,
            [...document.querySelectorAll('.pg-short')].every(n => n.clientWidth && n.scrollWidth <= n.clientWidth)];
        })()""")
        self.assertEqual(got, [["T-130", "T-136"], "1", True, True])
        got = self.ev(b, """(() => {
          document.dispatchEvent(new KeyboardEvent('keydown', {ctrlKey:true,key:'k'}));
          const input = document.querySelector('#find-query');
          input.value = 'T-130';
          input.dispatchEvent(new Event('input'));
          input.dispatchEvent(new KeyboardEvent('keydown', {key:'ArrowDown',bubbles:true}));
          return [document.querySelector('#finder').open, document.activeElement.getAttribute('href')];
        })()""")
        self.assertEqual(got, [True, f"#/orgs/{NW}/lanes?task=T-130&project=sampo"])
        reads = api_reads(srv, "machines")
        srv.drop.set()
        self.until(b, lambda g: g.get("link") == "reconnecting", what="disconnected")
        srv.drop.clear()
        self.until(b, lambda g: g.get("link") == "live" and api_reads(srv, "machines") > reads, what="report after reconnect")
        self.assertEqual(self.ev(b, "document.querySelector('#find-query').value"), "T-130")
        self.assertTrue(self.ev(b, "document.querySelector('#finder').open"))
        self.assertEqual(self.ev(b, "document.querySelector('.pg-filters [aria-pressed=true]').dataset.filter"), "held")
        self.ev(b, """(() => {
          const input = document.querySelector('#find-query');
          input.dispatchEvent(new KeyboardEvent('keydown', {key:'Enter',bubbles:true}));
        })()""")
        self.until(b, lambda _: self.ev(b, "!!document.querySelector('[data-lane=T-130]')"), what="opened the selected lane")
        self.assertEqual(self.ev(b, "document.querySelectorAll('[data-lane]').length"), 1)
        self.ev(b, "document.querySelector('[data-selection] a').click()")
        self.until(b, lambda _: self.ev(b, "document.querySelectorAll('[data-lane]').length") == len(REAL_LANES),
                   what="back to all lanes")
        self.assertFalse(self.ev(b, "document.querySelector('#finder').open"))
        self.visit(b, "org")
        self.until(b, lambda _: self.ev(b, "!!document.querySelector('.pg-job')"), what="queue preview")
        self.ev(b, "document.querySelector('.pg-job').click()")
        self.until(b, lambda _: self.ev(b, "!!document.querySelector('[data-queue-task=T-150]')"), what="selected queue item")
        self.assertEqual(self.ev(b, "document.querySelectorAll('[data-queue-task]').length"), 1)
        self.assertEqual(errs, [])

    def test_overview_ranks_live_issues_and_pairs_hourly_spend_by_time(self):
        b, srv, errs = self.boot(WIDE, "dark")
        got = self.ev(b, """(() => {
          const a = {day:'2026-01-01', hourly:[1,2], hour0:'2026-01-01T01:00Z', usd:3};
          const s = SampoPages.adapt([
            {name:'A', online:true, tasks:{blocked:0}, asks:[{id:'old',expires:'2000-01-01'}, {id:'now',text:'choose'}],
              load:{mem:94}, spend_day:a, tests:{failing:['test_foo']}, last_report_at:'2026-01-01T02:02Z'},
            {name:'B', online:true, spend_day:{...a, hourly:[3,4], hour0:'2026-01-01T00:00Z', usd:7},
              last_report_at:'2026-01-01T01:59Z', allowance:{used:90, projected:120}},
            {name:'C', online:false, load:{cpu:100}, asks:[{id:'stale'}], tests:{failing:['old']},
              spend_day:{...a,day:'2025-12-31'}, lanes:[{stage:'blocked', task:'T-1'}]}], []);
          return [s.attention.map(i => i.title), s.spendDay.usd, s.spendDay.hourly, s.spendDay.excludedDays,
            s.taskTotals, SampoPages.adapt([{tasks:{}}], []).tasks,
            SampoFactory.kit.span(Date.now()-7199000)];
        })()""")
        self.assertEqual(got, [["A · 1 pending decision", "A · 94% memory", "A · 1 failing test class",
                                "Weekly allowance at risk", "C offline"], 10, [5, 2], 1, {"blocked": 0}, None, "2 h"])
        self.assertEqual(errs, [])

    def test_failed_refresh_keeps_the_last_report_and_retry_preserves_filter(self):
        b, srv, errs = self.boot(WIDE, "dark")
        self.visit(b, "org")
        LooksRefresh.wait_stream(self, b, srv)
        self.page(b, "glass")
        self.ev(b, "document.querySelector('.pg-filters [data-filter=held]').click()")
        srv.fail_machines = True
        srv.push.put("machine.report")
        self.until(b, lambda _: self.ev(b, "!!document.querySelector('.feed-warning button')"), within=8, what="retry")
        self.assertIn("T-130", self.ev(b, "document.querySelector('.pg-plot').textContent"))
        srv.fail_machines = False
        with srv.lock:
            srv.machines[NW][0]["lanes"].append({"task": NEW_LANE, "stage": "blocked", "title": "New blocker"})
        self.ev(b, "document.querySelector('.feed-warning button').click()")
        self.until(b, lambda _: self.ev(b, f"document.querySelector('.pg-plot')?.textContent.includes('{NEW_LANE}')"),
                   within=8, what="new report")
        self.assertEqual(self.ev(b, "document.querySelector('.pg-filters [aria-pressed=true]').dataset.filter"), "held")
        self.assertFalse(self.ev(b, "!!document.querySelector('.feed-warning')"))
        self.assertTrue(all("500 (Internal Server Error)" in e and e.endswith("/machines") for e in errs), errs)

    def test_every_look_draws_its_page_from_the_fleet_and_the_feeds(self):
        for size, scheme in ((WIDE, "dark"), (PHONE, "light")):
            b, srv, errs = self.boot(size, scheme)
            self.visit(b, "org")
            for look in LOOKS:
                got = self.page(b, look)
                where = f"{look} at {size[0]} {scheme}"
                self.assertEqual((got["look"], got["page"]), (look, look), f"{where}: html[data-page] names the page")
                self.assertGreater(got["h"], 300, f"{where}: the page has a body")
                self.assertFalse(got["over"], f"{where}: the page fits the width")
                self.assertNotRegex(got["text"], r"NaN|undefined|\[object|Infinity", where)
                self.assertRegex(got["text"], r"42\.71|\$43", f"{where}: today's spend is the spend_day feed")
                ids = {"T-131", "T-102", "T-107", "T-112", "T-121", "T-125"} | {f"T-{150 + i}" for i in range(5)}
                self.assertTrue(any(i in got["text"] for i in ids), f"{where}: the focus, the queue or a landing is named")
                self.assertEqual(got["head"], "absolute", f"{where}: the generic header steps aside (kept for readers)")
            self.assertEqual(errs, [])
            self.doCleanups()  # the shared browser holds one lease at a time

    def test_every_look_counts_assumed_money_apart_from_what_was_spent(self):
        b, srv, errs = self.boot(WIDE, "dark")
        (day,) = [m["spend_day"] for m in srv.machines[NW] if m.get("spend_day")]
        day["usd"], day["assumed"] = 47.71, 17.71  # its own sum: the usage rows' total is 42.71, and glass shows that too
        self.visit(b, "machines")
        self.visit(b, "org")
        said = "$30.00 spent today, and $17.71 assumed for runs that told no cost; the day's cap counts both"
        for look in LOOKS:
            text = self.page(b, look)["text"]
            self.assertEqual(text.count(said), 1, look)
            self.assertRegex(text.replace(said, ""), r"\$30(\.00)?(?!\d)", f"{look}: its own figure is what was spent")
            self.assertNotIn("47.71", text, f"{look}: never the two as one")
        self.assertEqual(json.loads(self.ev(b, """(() => { const P = window.SampoPages, d = P.dayMoney({usd: 42.71, assumed: 12.71});
          const all = P.fmt.spend({usd: 42.71, cap: 100, pooled: 1}), two = P.fmt.spend({...d, cap: 100, pooled: 1});
          return JSON.stringify([all.line === two.line, P.fmt.assumed(P.dayMoney({usd: 5})), P.fmt.assumed(P.dayMoney(null)),
            P.dayMoney({usd: 5, assumed: 9})]); })()""")), [True, "", "", {"usd": 0, "assumed": 5}],
            "the cap counts both, and no more is assumed than the whole")
        from sampo.factory import livemap  # the map is drawn by the hub, so it splits the day itself: by the same rule, in the same words
        cases = [{"usd": 13, "assumed": 8}, {"usd": 5}, {"usd": 5, "assumed": 9}, {"usd": -1, "assumed": 2}, {"usd": 5, "assumed": "x"}, {}]
        both = json.loads(self.ev(b, "JSON.stringify(%s.map(d => { const m = window.SampoPages.dayMoney(d); return [m.usd, m.assumed]; }))"
                                  % json.dumps(cases)))
        self.assertEqual(both, [list(livemap.day_money(d)) for d in cases])
        foot = [x["foot"] for x in livemap.panels(livemap.now(livemap.empty(), [{"machine": "m", "spend_day": day}])) if x["title"] == "USAGE"]
        self.assertEqual(len(foot), 1)
        self.assertIn(foot[0], said)
        self.assertEqual(errs, [])

    def test_a_hub_without_the_feeds_still_draws_every_page_and_invents_none(self):
        b, srv, errs = self.boot(WIDE, "dark")
        for m in srv.machines[NW]:
            for k in ("landed", "spend_day", "allowance", "focus", "guard", "queue"):
                m.pop(k, None)
        srv.fixtures = False  # no usage rows either
        self.visit(b, "machines")
        self.visit(b, "org")
        for look in LOOKS:
            got = self.page(b, look)
            self.assertEqual(got["page"], look)
            self.assertGreater(got["h"], 300, f"{look}: the page still has a body")
            self.assertNotRegex(got["text"], r"NaN|undefined|\[object|Infinity|42\.71", f"{look}: nothing invented")
        self.assertEqual(errs, [])

    def test_a_page_redraws_when_the_hub_reports_a_new_lane(self):
        b, srv, errs = self.boot(WIDE, "dark")
        self.visit(b, "org")
        n = len(REAL_LANES)
        self.assertIn(f"of {n} lanes", self.page(b, "glass")["text"], "the glass hero counts every lane")
        with srv.lock:
            srv.machines[NW][0]["lanes"].append({"task": NEW_LANE, "title": "A lane that just started", "stage": "building",
                                                 "step": "build", "model": "claude-sonnet-5", "project": "sampo",
                                                 "started": _ago(5)})
        srv.push.put("machine.report")
        for _ in range(60):
            if f"of {n + 1} lanes" in (json.loads(self.ev(b, PAGE)) or {}).get("text", ""):
                break
            b.wait("factory-test.never", 0.25)
        else:
            self.fail("the page never drew the new lane: " + (json.loads(self.ev(b, PAGE)) or {}).get("text", "")[:300])
        self.assertEqual(errs, [])


class LooksRefresh(LooksBase):
    """The Overview refetches machines on the hub's machine events, a burst as one refetch, within 200 ms of the event; spend
    is read on a 60 s tick, and the 15 s tick only redraws (T-12696). The hero is the witness of a draw here (no look page
    served); the pages ride the same feed (pages.js host().feed), which LooksPages checks."""
    PAGES = False

    def reads(self, srv, what):
        return api_reads(srv, what)

    def wait_stream(self, b, srv):
        for _ in range(60):
            if srv.streams >= 2:
                return
            b.wait("factory-test.never", 0.25)
        self.fail("the page never held a second event stream")

    def test_a_burst_of_machine_events_is_one_refetch_and_a_later_one_follows_within_a_second(self):
        b, srv, errs = self.boot(WIDE, "dark")
        self.visit(b, "org")
        self.wait_stream(b, srv)
        b.wait("factory-test.never", 1.5)  # the page's first refetch is over before the burst is counted
        m0, u0 = self.reads(srv, "machines"), self.reads(srv, "usage")
        srv.push.put(("machine.online",) * 4)
        b.wait("factory-test.never", 1.5)
        self.assertEqual((self.reads(srv, "machines") - m0, self.reads(srv, "usage") - u0), (1, 0),
                         "four machine events in a burst make one refetch of machines; spend waits for its 60 s tick")
        srv.push.put("machine.offline")
        b.wait("factory-test.never", 1.0)
        self.assertEqual(self.reads(srv, "machines") - m0, 2,
                         "an event 1.5 s after a refetch is read within a second (the 200 ms debounce), not held back")
        self.assertEqual(errs, [])

    def test_the_fifteen_second_tick_alone_makes_no_request(self):
        b, srv, errs = self.boot(WIDE, "dark")
        self.visit(b, "org")
        self.wait_stream(b, srv)
        b.wait("factory-test.never", 2.0)
        with srv.lock:
            n0 = len(srv.log)
        b.wait("factory-test.never", 17.0)  # a tick at 15 s has come and gone
        with srv.lock:
            api = [r[1] for r in srv.log[n0:] if r[1].startswith("/api/v1/") and r[1] != "/api/v1/events"]
        self.assertEqual(api, [], "the tick redraws the ages from what the page has; it asks the hub for nothing")
        self.assertEqual(errs, [])

    def test_initial_machines_and_usage_time_out_without_stranding_the_overview(self):
        b, srv, errs = self.boot(WIDE, "dark")
        self.visit(b, "machines")
        self.wait_stream(b, srv)
        # Accelerate just the 20s request deadline and observe the actual fetch signals.
        self.ev(b, """(() => {
          const timer = window.setTimeout, fetch = window.fetch;
          window.setTimeout = (f, ms, ...rest) => timer(f, ms === 20000 ? 700 : ms, ...rest);
          window.expired = [];
          window.fetch = (url, opts) => {
            const part = new URL(url, location.href).pathname.split('/').pop();
            if (['machines','usage'].includes(part)) opts.signal.addEventListener('abort', () => expired.push(part));
            return fetch(url, opts);
          };
        })()""")
        srv.hang_machines.set()
        srv.hang_usage.set()
        self.ev(b, "document.querySelector('#nav a[data-view=org]').click()")
        self.until(b, lambda _: self.ev(b, "window.expired.length") >= 2, within=5, what="initial requests aborted")
        self.assertEqual(sorted(self.ev(b, "window.expired")), ["machines", "usage"])
        self.assertIn("could not load", self.ev(b, "document.getElementById('view').textContent").lower())
        srv.hang_machines.clear()
        srv.push.put("machine.online")
        self.until(b, lambda _: self.ev(b, "!!document.querySelector('#view .hero:not([hidden])')"),
                   within=5, what="fresh machine data")
        self.assertEqual(json.loads(self.ev(b, HERO))["lanes"], REAL_LANES)
        srv.stop.set()
        self.assertEqual(errs, [])

    def test_a_usage_fetch_that_never_answers_still_draws_the_overview(self):
        b, srv, errs = self.boot(WIDE, "dark")
        self.visit(b, "machines")
        srv.hang_usage.set()
        probe = ("(function(){var v=document.getElementById('view');return v.querySelectorAll('.tile').length+'|'+"
                 "v.querySelectorAll('.skel').length+'|'+(v.querySelector('.hero')?1:0)+'|'+v.querySelectorAll('.tree li, .tree [role=treeitem]').length})()")
        self.ev(b, "document.querySelector('#nav a[data-view=org]').click()")
        for _ in range(40):
            got = self.ev(b, probe)
            if got.split("|")[2] == "1":
                break
            b.wait("factory-test.never", 0.25)
        _, skel, hero, _ = got.split("|")
        self.assertEqual((skel, hero), ("0", "1"), "the Overview's hero is drawn while /usage is still out")
        # T-13761: the tiles and the tree are the Organization view's now; it reads /usage too, and does not wait for it
        self.ev(b, "document.querySelector('#nav a[data-view=organization]').click()")
        for _ in range(40):
            got = self.ev(b, probe)
            if got.split("|")[0] == "4":
                break
            b.wait("factory-test.never", 0.25)
        tiles, skel, _, tree = got.split("|")
        self.assertEqual((tiles, skel), ("4", "0"), "the tiles are drawn while /usage is still out")
        self.assertGreater(int(tree), 0, "and the tree")
        srv.stop.set()
        self.assertEqual(errs, [])

    def test_the_sixty_second_tick_reads_spend_and_not_machines(self):
        b, srv, errs = self.boot(WIDE, "dark")
        self.visit(b, "org")
        self.wait_stream(b, srv)
        b.wait("factory-test.never", 2.0)
        m0, u0 = self.reads(srv, "machines"), self.reads(srv, "usage")
        b.wait("factory-test.never", 61.0)  # the 60 s tick has come and gone, with no machine event
        self.assertEqual(self.reads(srv, "machines") - m0, 0,
                         "the 60 s tick re-reads spend only: an idle Overview asks for no machines")
        # a 61 s window holds one tick at 60 s, or two when the phase lands near its start; a 5 s tick would read about twelve
        self.assertIn(self.reads(srv, "usage") - u0, (1, 2), "the spend tick is one read a minute, not one every few seconds")
        self.assertEqual(errs, [])

    def test_a_list_of_machines_that_is_cut_says_so_on_the_shells_pages(self):
        b, srv, errs = self.boot(WIDE, "dark")
        text = "document.getElementById('view').innerText"
        self.ev(b, "SampoFactory.MACHINES_MOST = 2")
        srv.next = "more"
        for page in ("machines", "organization", "org"):
            with self.subTest(page=page):
                self.visit(b, page)
                for _ in range(40):
                    if "the list is cut there" in self.ev(b, text):
                        break
                    b.wait("factory-test.never", 0.25)
                self.assertIn(f"Only the first {len(srv.machines[NW])} machines are read: the list is cut there.", self.ev(b, text))
        self.assertEqual(errs, [])

    def test_a_failed_machines_reply_draws_no_hero_and_the_next_good_one_does(self):
        b, srv, errs = self.boot(WIDE, "dark")
        self.visit(b, "sessions")  # a click on the current hash does not fetch a fresh Overview
        srv.fail_machines = True
        self.visit(b, "org", expected="error")
        note = "(function(){var n=document.querySelector('#view .overview-note');return n?n.textContent:''})()"
        for _ in range(40):
            said = self.ev(b, note)
            if "Could not load" in said:
                break
            b.wait("factory-test.never", 0.25)
        self.assertIn("Could not load", said, "the Overview says the machines could not load")
        hero = self.ev(b, "(function(){var x=document.querySelector('#view .hero');return x?(x.hidden?'hidden':'shown'):'none'})()")
        self.assertIn(hero, ("hidden", "none"), "a failed machines reply draws no hero: no '0 lanes' beside the error")
        srv.fail_machines = False
        self.wait_stream(b, srv)
        srv.push.put("machine.online")
        b.wait("factory-test.never", 1.5)
        self.assertEqual(json.loads(self.ev(b, HERO))["lanes"], REAL_LANES, "the next machines reply that lands draws the hero")
        self.assertEqual(self.ev(b, note), "", "and the note goes")
        srv.stop.set()
        expected = ("log: Failed to load resource: the server responded with a status of 500 "
                    f"(Internal Server Error) http://127.0.0.1:{srv.server_address[1]}/api/v1/orgs/{NW}/machines")
        # The Overview reads its view again after every reconnect (T-12159, test_every_reconnect_reads_the_view_again...): the
        # first mount and the one after the stream reopened both met the injected 500, so it can reach the console twice.
        # Anything else is still a failure.
        self.assertTrue(errs and all(e == expected for e in errs), errs)

    def test_a_machines_refetch_that_never_answers_gives_up_and_the_next_event_refetches(self):
        b, srv, errs = self.boot(WIDE, "dark")
        self.visit(b, "org")
        self.wait_stream(b, srv)
        b.wait("factory-test.never", 5.5)  # the refetch the first event asked for is over
        srv.hang_machines.set()
        m0 = self.reads(srv, "machines")
        srv.push.put("machine.online")
        b.wait("factory-test.never", 22.0)  # the 20 s give-up has come, so the refetch is no longer in flight
        srv.hang_machines.clear()
        srv.push.put("machine.offline")
        b.wait("factory-test.never", 1.5)
        self.assertEqual(self.reads(srv, "machines") - m0, 2,
                         "a reply that never comes gives up after 20 s, and the next event still refetches machines")
        srv.stop.set()
        self.assertEqual(errs, [])


if __name__ == "__main__":
    unittest.main()
