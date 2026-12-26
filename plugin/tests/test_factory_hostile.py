"""A machine's report is one machine's word, and every member's pages draw it. The browser reading of the Factory (2026-12-22)
found that one report with a wrong shape or size took the pages down for its whole org. Here every field of a report is made
hostile, one at a time and all at once: through the real report route, as a row an older build stored, and past the hub's
filter straight into the page. The hub's answers, the live map and every page stay up, and the good machine's rows are shown."""
# map-links: plugin/lib/sampo/factory/report.py plugin/lib/sampo/factory/machines.py plugin/lib/sampo/factory/livemap.py plugin/web/factory/views.js plugin/web/factory/pages.js plugin/web/factory/hero.js
import copy
import datetime
import json
import os
import re
import time
import unittest
from unittest import mock

from helpers import after
from test_factory_web import WAIT, HubCase

from sampo.factory import livemap, machines, report, security, store as st, usage

AT = "2026-12-22T08:00:00Z"
# one report with every field the hub knows, each with a good value
GOOD = {
    "os": "Linux 7", "version": "1.10", "orders": ["hold", "release"], "held": [{"id": "T-903", "title": "held", "project": "sampo"}],
    "sessions": [{"id": "good-s1", "project": "sampo", "task": "T-901", "model": "opus", "context_pct": 42, "seen": AT}],
    "lanes": [{"task": "T-901", "title": "a good lane", "project": "sampo", "stage": "building", "model": "opus", "started": AT, "step": 2, "steps": 5,
               "head": "a" * 40, "why": "it waits", "train": {"id": "tr-901", "state": "running", "started": 1.7e9, "round": 2, "gates": {"done": 1, "total": 3}}}],
    "trains": [{"id": "tr-901", "state": "running", "started": 1.7e9, "round": 2, "gates": {"done": 1, "total": 3}}],
    "tasks": {"active": 3, "queued": 9, "blocked": 1, "done_today": 14, "done": 20},
    "landed": {"window_h": 24, "lanes": 3, "trains": 1, "left_out": 1, "min_per_lane": 40, "landings": [{"at": AT, "tasks": ["T-801"]}],
               "recent_trains": [{"at": AT, "lanes": 2, "left_out": 1, "seconds": 90, "gate_s": 60}]},
    "spend_day": {"day": "2026-12-22", "usd": 12.5, "assumed": 4.5, "cap": 100.0, "pooled": 2, "hourly": [1.0, 2.0], "hour0": AT},
    "allowance": {"used": 40.0, "gone": 0.5, "projected": 80.0, "resets_at": AT, "full_at": AT, "read_at": AT, "series": [1.0, 40.0]},
    "focus": {"project": "sampo", "id": "T-901", "title": "the focus", "type": "FIX", "tier": "M", "stage": "verifying", "steps_done": 1,
              "steps_total": 4, "step_text": "now", "criteria_done": 1, "criteria_total": 2, "criteria": [{"text": "it holds", "ok": True}]},
    "guard": {"window_s": 3600, "allowed": 100, "refused": 7, "rules": [{"rule": "path", "n": 5}]},
    "queue": [{"id": "T-902", "title": "next one", "type": "FIX", "tier": "S", "status": "planned", "step": "0/2", "stage": "ready", "project": "sampo"}],
    "load": {"cpu": 20, "mem": 30, "disk": 40},
    "tests": {"slots": 8, "used": 2, "private": 1, "green": 30, "failing": ["test_x.Y"], "running": [{"class": "test_a.B", "on": "here"}]},
    "jobs": [{"project": "sampo", "kind": "train", "name": "train", "since": AT, "elapsed": 60, "typical": 90, "ratio": 0.7, "last": "ok",
              "progress": {"done": 1, "total": 2, "eta_s": 60}}],
    "bigs": [{"project": "sampo", "id": "T-950", "title": "a big one", "tier": "L", "done": 1, "total": 3, "wave": 1, "waves": 2,
              "children": [{"id": "T-951", "status": "done"}]}],
    "gates": [{"train": "tr-900", "gate": "suite", "result": "pass"}],
    "runs": [{"task": "T-901", "at": AT, "state": "closed", "steps": 2, "fixes": 1, "refused": 0, "checks": 3, "passed": 3}],
    "asks": [{"id": "A-1", "text": "may I", "expires": 1.9e9, "note": "a note"}],
    "targets": [{"name": "shop-prod", "kind": "docker", "project": "sampo"}],
}
HOSTILE = [{"toString": 1}, [1], [], {}, True, 1e300, -1, 10 ** 400, 10 ** 15, "", " ", ".", "test_", "x" * 5000, "constructor", "__proto__",
           "</script><img src=x onerror=alert(1)>", "a\u200fb\u200ec\u061cd", "a\nb"]


def leaves(value, path=()):
    """The path of every value in a report, containers too."""
    out = [path] if path else []
    if isinstance(value, dict):
        out += [p for k, v in value.items() for p in leaves(v, path + (k,))]
    elif isinstance(value, list):
        out += [p for i, v in enumerate(value) for p in leaves(v, path + (i,))]
    return out


def with_value(path, value):
    """GOOD with `value` at `path`."""
    out = copy.deepcopy(GOOD)
    at = out
    for k in path[:-1]:
        at = at[k]
    at[path[-1]] = value
    return out


def all_leaves(value, bad):
    """The report with every value that is no container replaced by `bad`."""
    if isinstance(value, dict):
        return {k: all_leaves(v, bad) for k, v in value.items()}
    if isinstance(value, list):
        return [all_leaves(v, bad) for v in value]
    return bad


def wide():
    """The size cases: thousands of lanes that each name a stage of their own, and lists far past their caps."""
    return {"lanes": [{"task": "T-%d" % i, "stage": "s%d" % i} for i in range(9000)],
            "sessions": [{"id": "s%d" % i, "project": "p%d" % i, "model": "m%d" % i} for i in range(3000)],
            "trains": [{"id": "t%d" % i} for i in range(2000)], "queue": [{"id": "q%d" % i} for i in range(2000)],
            "tests": {"failing": ["test_%d" % i for i in range(3000)]}, "landed": {"window_h": 1e8}, "focus": {"id": "T-1", "steps_total": 20_000_000}}


class TheFilter(HubCase):
    def test_the_good_report_covers_every_field_and_loses_none(self):
        self.assertEqual(report.rebuild(GOOD), GOOD)
        listed = set(report._ALL)
        self.assertEqual(set(GOOD), listed, "a new field of the filter needs its good value here")

        def compare(check, value, at):
            """Every field the filter reads, at any depth, has a good value here, and the other way round."""
            holds = getattr(check, "holds", None)
            if isinstance(holds, dict):
                self.assertEqual(set(value), set(holds), at)
                for k in holds:
                    compare(holds[k], value[k], "%s.%s" % (at, k))
            elif holds is not None:
                self.assertTrue(value, at)
                compare(holds, value[0], at + "[]")
        for name, check in report._ALL.items():
            compare(check, GOOD[name], name)

    def plain(self, value, depth=0):
        """Whether a rebuilt report holds only what a page can draw."""
        self.assertLess(depth, report.DEPTH_MAX)
        if isinstance(value, dict):
            for k, v in value.items():
                self.assertRegex(k, r"\A[a-z0-9_]{1,20}\Z")
                self.plain(v, depth + 1)
        elif isinstance(value, list):
            self.assertLessEqual(len(value), 1000)
            for v in value:
                self.plain(v, depth + 1)
        elif isinstance(value, str):
            self.assertLessEqual(len(value), 400)
            self.assertFalse(machines._UNSAFE_TEXT.search(value) or re.search("[\u200e\u200f\u061c\u200b\n]", value), repr(value))
        elif not isinstance(value, bool) and value is not None:
            self.assertLessEqual(abs(value), 10 ** 12)

    def test_any_value_in_any_field_leaves_a_report_a_page_can_draw(self):
        for path in leaves(GOOD):
            for bad in HOSTILE:
                with self.subTest(path=path, bad=str(bad)[:30]):
                    got = report.rebuild(with_value(path, bad))
                    self.plain({k: v for k, v in got.items() if k != "dropped"})
                    self.assertEqual(report.rebuild(got), got, "reading a stored report again changes nothing")
                    json.dumps(got, allow_nan=False)

    def test_what_is_left_out_is_counted_and_named(self):
        cases = ((("lanes", 0, "project"), {"toString": 1}, (1, 0, ["lanes.project"])), (("lanes", 0, "task"), 7, (1, 1, ["lanes.task", "lanes"])),
                 (("landed", "window_h"), 1e300, (1, 0, ["landed.window_h"])), (("focus", "steps_total"), 20_000_000, (1, 0, ["focus.steps_total"])),
                 (("lanes", 0, "stage"), "s1", (1, 0, ["lanes.stage"])), (("tasks", "active"), 10 ** 400, (1, 0, ["tasks.active"])))
        for path, bad, (fields, rows, names) in cases:
            with self.subTest(path=path):
                self.assertEqual(report.rebuild(with_value(path, bad))["dropped"], {"fields": fields, "rows": rows, "names": names})
        self.assertEqual(report.rebuild(with_value(("lanes", 0, "stage"), "s1"))["lanes"][0]["stage"], "other")
        self.assertEqual(report.rebuild({"news": [1], "\x1b[2J": 1, "at": 5})["dropped"], {"fields": 2, "rows": 0, "names": ["news", "?"]})
        got = report.rebuild(wide())
        self.assertEqual([len(got[k]) for k in ("lanes", "sessions", "trains", "queue")], [1000, 300, 60, 120])
        self.assertEqual({lane["stage"] for lane in got["lanes"]}, {"other"})
        self.assertGreater(got["dropped"]["rows"], 11000)


class TimesToCome(HubCase):
    """A machine whose clock is wrong, or that lies, sent times years ahead: those usage rows never aged and always counted as the
    last day's, and its landings pushed out the others' (the last browser reading)."""

    def test_a_time_more_than_a_day_ahead_is_left_out_where_a_time_is_past(self):
        far = ("9999-12-31T23:59:59Z", "9999-12-31T23:59:59-14:00", time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(after(3 * 86400))),
               after(3 * 86400))
        soon = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(after(3600)))
        to_come = {("allowance", "resets_at"), ("allowance", "full_at"), ("asks", 0, "expires")}
        times = [p for p in leaves(GOOD) if p[-1] in ("at", "seen", "started", "hour0", "resets_at", "full_at", "read_at", "since", "expires")]
        self.assertGreater(len(times), 11)
        for path in times:
            for bad in far:
                with self.subTest(path=path, bad=bad):
                    self.assertEqual("dropped" in report.rebuild(with_value(path, bad)), path not in to_come)
            self.assertNotIn("dropped", report.rebuild(with_value(path, soon)), path)

    def test_a_usage_row_from_the_future_is_of_now(self):
        machines.Machines(self.store)  # its tables
        row = {"id": "u", "project": "p", "provider": "x", "tokens_in": 1, "tokens_out": 1, "cost_usd": 1}
        times = ("9999-12-31T23:59:59Z", "9999-12-31T23:59:59-14:00", "99990101T000000", AT, None)
        usage.record_report(self.store, self.acme, "m", [dict(row, id="u%d" % i, at=t) for i, t in enumerate(times)])
        got = [r[0] for r in self.store.query("SELECT at FROM usage_rows ORDER BY id")]
        soon = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(after(3600)))
        self.assertTrue(all(t < soon for t in got), got)
        self.assertEqual(got[3], AT)
        with self.store.tx() as db:  # one that an older build took
            db.execute("UPDATE usage_rows SET at = '9999-01-01T00:00:00Z' WHERE id = 'u3'")
        self.store.prune_rows()
        self.assertLess(self.store.query("SELECT at FROM usage_rows WHERE id = 'u3'")[0][0], soon)

    FORMS = {"20260301T080000Z": "2026-03-01T08:00:00Z", "2026-W10-1": "2026-03-02T00:00:00Z", "2026-03-01T08:00:00.987+02:00": "2026-03-01T06:00:00Z",
             " 2026-03-01 08:00 ": "2026-03-01T08:00:00Z", "2026-03-01": "2026-03-01T00:00:00Z", "0001-01-01T00:00:00+05:00": "0001-01-01T00:00:00Z"}

    def test_a_time_is_kept_as_utc_in_one_format(self):
        machines.Machines(self.store)
        row = {"project": "p", "provider": "x", "tokens_in": 1, "tokens_out": 1, "cost_usd": 1}
        usage.record_report(self.store, self.acme, "m", [dict(row, id=t, at=t) for t in self.FORMS])
        self.assertEqual(dict(self.store.query("SELECT id, at FROM usage_rows")), {t.strip(): at for t, at in self.FORMS.items()})

    def test_the_daily_round_corrects_an_older_builds_times_by_what_they_say(self):
        machines.Machines(self.store)
        with self.store.tx() as db:
            db.executemany("INSERT INTO usage_rows VALUES (?, 'm', ?, 'p', 'x', NULL, 'o', 1, 1, 1, ?)",
                           [(self.acme, t, t) for t in (*self.FORMS, "20200101T000000Z", "99990101T000000Z", "no time", AT)])
        since = (datetime.date.today() - datetime.date(2025, 1, 1)).days
        with mock.patch.object(st, "CORRECT_AT_ONCE", 2), mock.patch.object(st, "USAGE_KEEP_DAYS", since):
            self.store.prune_rows()
        got = dict(self.store.query("SELECT id, at FROM usage_rows"))
        want = {t: at for t, at in self.FORMS.items() if at > "2000"}
        self.assertEqual({t: got.pop(t) for t in want}, want)
        self.assertEqual(got.pop(AT), AT)
        self.assertEqual(sorted(got), ["99990101T000000Z", "no time"], "of 2020 and of the year 1: past their age")
        self.assertTrue(all(at[:10] == time.strftime("%Y-%m-%d", time.gmtime()) for at in got.values()), got)


class TheMapSheet(HubCase):
    """livemap.py under a report the filter did not see: a label left blank by its own shortening kept the whole sheet from being drawn."""

    def titles(self, state):
        sheet = livemap.spec(state, "org")
        self.assertEqual(livemap._kit.check_spec(sheet), [])
        return {p["title"]: p for p in sheet["panels"]}

    def test_a_blank_label_is_a_question_mark(self):
        self.assertEqual([livemap._lab(v, 5) for v in ("", "  ", "abcdefg", 7)], ["?", "?", "abcde", "7"])

    def test_a_panel_the_kit_refuses_costs_itself_alone(self):
        whole = self.titles(livemap.empty())
        real = livemap.panels
        with mock.patch.object(livemap, "panels", lambda *a: [dict(p, stat=[1]) if i == 0 else p for i, p in enumerate(real(*a))]):
            got = self.titles(livemap.empty())
        self.assertEqual(list(got), list(whole))
        first, *rest = got.values()
        self.assertEqual(first["empty"], "a report could not be drawn")
        self.assertEqual(rest, list(whole.values())[1:])


class ThroughTheHub(HubCase):
    """Every hostile report goes in through the report route; the answers every page is drawn from stay whole."""
    plain = TheFilter.plain

    def setUp(self):
        super().setUp()
        self.enterContext(mock.patch.object(machines, "_report_limit", security.RateLimiter(10 ** 6, 60)))
        self.srv.anonymous_limit = security.RateLimiter(10 ** 6, 60)
        self.good, self.bad = self.enroll("a-good"), self.enroll("box-bad")
        self.assertEqual(self.post(self.good, dict(GOOD, usage=[self.usage("good-u1")])), 200)

    def usage(self, rid):
        return {"id": rid, "project": "sampo", "provider": "anthropic", "account": "work", "model": "opus", "tokens_in": 5, "tokens_out": 5, "cost_usd": 0.5}

    def test_each_field_of_a_usage_row(self):
        """Usage rows go another way than the rest of a report (usage.py): refused whole when one is wrong, and summed by name."""
        whole = dict(self.usage("u"), at=AT)
        self.assertEqual(set(whole), {"id", "at", *(c for c in ("project", "provider", "account", "model", "tokens_in", "tokens_out", "cost_usd"))})
        n = 0
        for field in whole:
            for bad in HOSTILE:
                with self.subTest(field=field, bad=str(bad)[:30]):
                    n += 1
                    self.assertIn(self.post(self.bad, {"tasks": {}, "usage": [dict(whole, **{"id": "u%d" % n, field: bad})]}), (200, 400))
        with self.store.tx() as db:  # what an older build took in is cleaned when it is read
            db.executemany("INSERT INTO usage_rows VALUES (?, ?, ?, ?, ?, ?, '', 1, 1, 0.5, ?)",
                           [(self.acme, self.bad["machine_id"], "old%d" % i, t, t, t, AT) for i, t in enumerate(x for x in HOSTILE if isinstance(x, str))])
        rows = self.json_of(self.get("usage"))["usage"]
        self.assertGreater(len(rows), 10)
        for r in rows:
            self.plain(r)
            for name in "project provider account".split():  # each is a short text or nothing: a number or a list is neither
                said = "" if r[name] is None else r[name]
                self.assertIsInstance(said, str, name)
                self.assertLessEqual(len(said), report.NAME_MAX, name)
            self.assertLessEqual(max(len(v) for v in r.values() if isinstance(v, str)), report.NAME_MAX)
        self.assertEqual([(r["cost_usd"] >= 0.5, r["account"]) for r in rows if r["project"] == "sampo" and r["provider"] == "anthropic" and r["account"] == "work"],
                         [(True, "work")])
        self.assert_up()

    def enroll(self, name):
        token = machines.Machines(self.store).issue_enrollment(self.acme)
        return self.json_of(self.call("POST", "/api/v1/enroll", body={"enrollment_token": token, "name": name})[2])

    def post(self, box, body):
        return self.call("POST", "/api/v1/machines/%s/report" % box["machine_id"], token=box["token"], body=body)[0]

    def get(self, path):
        status, _, raw = self.call("GET", "/api/v1/orgs/%s/%s" % (self.acme, path), token=self.acme_token)
        self.assertEqual(status, 200, (path, raw[:300]))
        return raw

    def assert_up(self):
        boxes = {m["name"]: m for m in self.json_of(self.get("machines"))["machines"]}
        good = {k: v for k, v in boxes["a-good"].items() if k in GOOD}
        self.assertEqual(good, GOOD, "the good machine's rows are whole")
        for query in ("", "&zoom=machine&focus=" + self.bad["machine_id"], "&zoom=machine&focus=" + self.good["machine_id"]):
            self.assertIn(b"<svg", self.get("map.svg?scheme=dark" + query))
        return boxes["box-bad"]

    def test_each_field_in_turn(self):
        paths = leaves(GOOD)
        self.assertGreater(len(paths), 150)
        for i, path in enumerate(paths):
            bad = HOSTILE[i % len(HOSTILE)]
            with self.subTest(path=path, bad=str(bad)[:30]):
                self.assertIn(self.post(self.bad, with_value(path, bad)), (200, 400))
                self.assert_up()

    def test_every_field_at_once_with_each_value_and_the_size_cases(self):
        for bad in HOSTILE + [None]:
            with self.subTest(bad=str(bad)[:30]):
                body = all_leaves(GOOD, bad)
                body["tasks"] = {"active": 1}
                self.assertIn(self.post(self.bad, body), (200, 400))
                self.assert_up()
        self.assertEqual(self.post(self.bad, wide()), 200)
        started = time.monotonic()
        box = self.assert_up()
        self.assertGreater(box["dropped"]["rows"], 11000)
        self.assertLess(time.monotonic() - started, 60)

    def test_a_deep_report_is_refused_and_a_deep_stored_one_reads_as_what_it_can(self):
        deep = "x"
        for _ in range(900):
            deep = [deep]
        self.assertEqual(self.post(self.bad, dict(GOOD, sessions=[{"id": "s", "deep": deep}])), 400)
        self.assert_up()
        with self.store.tx() as db:
            db.execute("UPDATE machines SET report = ?, last_seen = ? WHERE id = ?",
                       (json.dumps(dict(GOOD, sessions=[{"id": "s", "deep": deep}])), time.time(), self.bad["machine_id"]))
        self.assertEqual([s["id"] for s in self.assert_up()["sessions"]], ["s"])

    def test_what_an_older_build_stored_is_judged_by_the_same_rule(self):
        for bad in HOSTILE:
            with self.subTest(bad=str(bad)[:30]):
                with self.store.tx() as db:
                    db.execute("UPDATE machines SET report = ?, last_seen = ?, presence = 'online' WHERE id = ?",
                               (json.dumps(all_leaves(GOOD, bad)), time.time(), self.bad["machine_id"]))
                self.assert_up()
                self.assertEqual(self.post(self.bad, GOOD), 200, "and the next good report goes in over it")


@unittest.skipIf(os.environ.get("GITHUB_ACTIONS") == "true" and os.environ.get("FOREMAN_CHROME") == "none",
                 "InTheBrowser runs in the required Chrome job")
class InTheBrowser(ThroughTheHub):
    """Every view, every look and the live map, drawn in a real browser from a hub that holds hostile reports."""
    VIEWS = ("organization", "members", "projects", "machines", "pipeline", "sessions", "tasks", "queue", "lanes", "trains", "costs", "tree", "changes", "deployments", "providers")
    # where the good machine must be seen: its name or a row of its own
    SHOWN = {"machines": "a-good", "sessions": "good-s1", "tasks": "a-good", "queue": "T-902", "lanes": "T-901", "pipeline": "T-901", "trains": "tr-901", "costs": "smaller groups counted as other",
             "organization": "a-good"}
    test_each_field_of_a_usage_row = test_each_field_in_turn = test_every_field_at_once_with_each_value_and_the_size_cases = None
    test_a_deep_report_is_refused_and_a_deep_stored_one_reads_as_what_it_can = test_what_an_older_build_stored_is_judged_by_the_same_rule = None

    def setUp(self):
        super().setUp()
        from helpers import headless_chrome
        from sampo import shot
        browser = headless_chrome()
        self.assertTrue(browser, "no headless Chromium runs here: the pages can't be drawn")
        for i, bad in enumerate(HOSTILE):
            box = self.enroll("bad-%d" % i)
            body = all_leaves(GOOD, bad)
            body["tasks"] = {"active": 1}
            self.post(box, body)
        self.shot, self.url = shot, "http://127.0.0.1:%d/" % self.port
        self.b = shot.Browser(browser, (1280, 900), reduced=True)
        self.addCleanup(self.b.close)

    def ev(self, expression):
        reply = self.b.call("Runtime.evaluate", self.b.sid, expression=expression, returnByValue=True, timeout=20000)
        self.assertNotIn("exceptionDetails", reply, expression)
        return reply["result"].get("value")

    def until(self, expression, what):
        end = time.monotonic() + WAIT
        while time.monotonic() < end:
            if self.ev(expression) is True:
                return
            time.sleep(0.05)
        self.fail("%s: %s" % (what, self.ev("document.body.innerText.slice(0, 1500)")))

    def sign_in(self):
        self.assertFalse(self.shot.load(self.b, self.url))
        self.until("document.documentElement.dataset.auth === 'out'", "the sign-in form")
        self.ev("document.getElementById('token').value = %s; document.getElementById('signin-go').click()" % json.dumps(self.acme_token))
        self.until("document.documentElement.dataset.auth === 'in' && !document.getElementById('app').hidden", "signed in")

    def draw_all(self):
        """Each look's Overview, each view and the map."""
        self.sign_in()
        self.ev("window.__errors = []; addEventListener('error', e => __errors.push(String(e.message))); "
                "addEventListener('unhandledrejection', e => __errors.push('rejection ' + (e.reason && e.reason.message)))")
        looks = self.ev("window.SampoLooks.list.map(l => l.id)")
        self.assertGreater(len(looks), 9)
        for look in looks:
            self.ev("location.hash = '#/orgs/-/machines'")
            self.until("!!document.getElementById('machines-list')", "the machines list")
            self.ev("window.SampoLooks.set(%s); location.hash = '#/orgs/-/org'" % json.dumps(look))
            self.until("!!document.querySelector('.page-host[data-look=\"%s\"]') && document.querySelector('.page-host').innerText.length > 40" % look, look)
            self.assertFalse(self.ev("!!document.querySelector('.page-fault')"), look)
        with self.store.tx() as db:
            db.executemany("INSERT OR IGNORE INTO usage_rows VALUES (?, 'm', ?, ?, 'anthropic', NULL, '', 1, 1, 0.01, ?)",
                           [(self.acme, "g%d" % i, "g%d" % i, AT) for i in range(3000)])
        for name in self.VIEWS:
            self.ev("location.hash = '#/orgs/-/%s'" % name)
            seen = self.SHOWN.get(name)
            self.until("!document.querySelector('#view .fv-skel') && !/Could not (show|load)/.test(document.getElementById('view').innerText)"
                       + (" && document.getElementById('view').innerText.includes(%s)" % json.dumps(seen) if seen else ""), name)
        benign = "ResizeObserver loop completed with undelivered notifications."  # Chrome's note that a layout took a second frame
        self.assertEqual([e for e in self.ev("window.__errors") if e != benign], [])
        self.assertFalse(self.shot.load(self.b, self.url + "api/v1/orgs/%s/map" % self.acme))
        self.until("!!document.querySelector('svg')", "the live map")
        self.assertFalse(self.ev("!!document.querySelector('img[src=\"x\"]')"), "a machine's text became markup")

    def test_every_page_is_drawn_and_the_good_machine_is_on_it(self):
        self.assertEqual(self.post(self.bad, wide()), 200)
        self.draw_all()
        self.assertFalse(self.shot.load(self.b, self.url + "#/orgs/-/machines"))
        self.until("/left out/.test(document.querySelector('[data-machine=\"%s\"]')?.innerText || '')" % self.bad["machine_id"],
                   "the machine's page says what the hub left out of its report")
        self.assertFalse(self.ev("/left out/.test(document.querySelector('[data-machine=\"%s\"]').innerText)" % self.good["machine_id"]))
        self.assertIn("$8.00 spent today, and $4.50 assumed for runs that told no cost",
                      self.ev("document.querySelector('[data-machine=\"%s\"]').innerText" % self.good["machine_id"]))

    def test_landings_to_come_and_landings_of_no_task_are_not_drawn_and_a_cut_list_says_so(self):
        self.sign_in()
        got = json.loads(self.ev("""(() => {
          const at = ms => new Date(Date.now() + ms).toISOString(), land = (n, ms, tasks) => Array.from({length: n}, (_, i) => ({at: at(ms - i * 1000), tasks}));
          const ask = landings => window.SampoPages.adapt([{id: "m", name: "m", online: true, landed: {window_h: 24, landings}}], []).landed;
          const few = ask([...land(300, 9e6, ["T-9"]), ...land(2, -1e6, []), ...land(3, -2e6, ["T-1"])]), many = ask(land(300, -1000, ["T-1"]));
          const focus = window.SampoPages.adapt([{id: "m", name: "m", online: true, focus: {id: "T-1", steps_total: 900, steps_done: 400}}], []).focus;
          const rows = window.SampoPages.adapt([], [{provider: "x", cost_usd: 1, rows: 40}, {provider: "other", cost_usd: 1, rows: 900, groups: 30}]).spend.rows;
          return JSON.stringify([few.count, few.landings.map(x => x.tasks[0]), many.count, many.landings.length, window.SampoPages.fmt.landedLine(many), focus.step, rows]);
        })()"""))
        self.assertEqual(got[:4] + got[5:], [3, ["T-1"] * 3, 300, 240, "400/900", 940])
        self.assertIn("300 landings (the newest 240 are drawn)", got[4])

    def test_the_pages_hold_without_the_hubs_filter(self):
        """The second line: the hub hands the page the reports as they were sent."""
        raw = [dict(all_leaves(GOOD, bad), tasks={"active": 1}) for bad in HOSTILE if bad != 10 ** 400] + [wide()]
        ids = [r[0] for r in self.store.query("SELECT id FROM machines WHERE name LIKE 'ba%' ORDER BY enrolled_at")][:len(raw)]
        with self.store.tx() as db:
            for mid, body in zip(ids, raw):
                db.execute("UPDATE machines SET report = ?, last_seen = ?, presence = 'online' WHERE id = ?", (json.dumps(body), time.time(), mid))
        with mock.patch.object(machines, "_stored_report", lambda text: json.loads(text or "{}")):
            self.draw_all()

    def test_a_look_or_a_view_that_cannot_draw_says_so_and_offers_another_try(self):
        self.sign_in()
        self.ev("""window.SampoPages.register({id: "glass", name: "Glass", mount() {}, theme() {}, unmount() {},
                     update() { if (!window.__mended) throw new Error("no"); }}); window.SampoLooks.set("braid"); window.SampoLooks.set("glass")""")
        self.until("/could not draw the last report/.test(document.querySelector('.page-host[data-look=\"glass\"] [role=alert]')?.textContent || '')", "said")
        self.ev("window.__read = SampoFactory.everyMachine; SampoFactory.everyMachine = async () => [{id: 'x', name: {toString() { throw new Error('no'); }}}]; location.hash = '#/orgs/-/sessions'")
        self.until("/Could not show sessions/.test(document.querySelector('#view [role=alert]')?.textContent || '')", "the view says it")
        self.ev("SampoFactory.everyMachine = window.__read; document.querySelector('#view [data-retry]').click()")
        self.until("document.getElementById('view').innerText.includes('good-s1')", "and the next try draws it")
