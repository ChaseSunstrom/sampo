"""T-4108: the Board's jobs panel shows every registered background job, not only the process list's: a job started by
hand (sampo jobs add) and a long verb's journal entry join live.jobs by pid with their why, a gauge read from the job's
own log ('412/1800 tests', '37 of 90 rows', 'train 3 of 8'), and, with ended=True, the result of a job that ended in the
last day. The panel row draws the why and the result through textContent only."""
import json
import os
import re
import shutil
import subprocess
import sys
import time
import unittest
from unittest import mock

from helpers import PLUGIN, ForemanTestCase

from sampo import core as c
from sampo import hooks, jobprog, jobsreg, live, recover

WEB = os.path.join(PLUGIN, "web", "live")
CHECK = "python3 plugin/bin/sampo check --affected"


class Base(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        live._CACHE.clear()
        jobprog.reset()
        self.boot = os.path.join(self.tmp, "boot_id")
        with open(self.boot, "w") as f:
            f.write("22222222-new-boot\n")
        for patch in (mock.patch.object(hooks, "BOOT_ID", self.boot), mock.patch.object(recover, "btime", lambda: time.time() - 100)):
            patch.start()
            self.addCleanup(patch.stop)

    def log(self, text, name="job.log"):
        path = os.path.join(self.tmp, name)
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)
        return path

    def dead_pid(self):
        proc = subprocess.Popen([sys.executable, "-c", "pass"])
        proc.wait()
        return proc.pid

    def jobs(self, procs=(), ended=False):
        with mock.patch.object(live, "_procs", return_value=list(procs)), mock.patch.object(live, "_started", return_value=time.time() - 90):
            return live.jobs(self.p, ended=ended)

    def tamper(self, e, **fields):
        path = jobsreg._path(self.p, e["id"])
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        with open(path, "w", encoding="utf-8") as f:
            json.dump({**data, **fields}, f)


class Merge(Base):
    def test_a_hand_registered_job_shows_with_its_why_since_elapsed_and_last_line(self):
        e = jobsreg.add(self.p, "cargo build --release", "the release build the next lane needs", pid=os.getpid(),
                        log=self.log("compiling a\ncompiling b\n"))
        (j,) = self.jobs()
        self.assertEqual((j["kind"], j["name"], j["why"], j["pid"], j["id"]),
                         ("manual", "cargo build --release", "the release build the next lane needs", os.getpid(), e["id"]))
        self.assertEqual(j["last"], "compiling b")
        self.assertRegex(j["since"], r"^\d{4}-\d\d-\d\dT")
        self.assertGreaterEqual(j["elapsed"], 0)
        self.assertNotIn("log", j, "the log's path stays on the machine, not in the snapshot")
        self.assertNotIn("ended", j)

    def test_a_job_with_no_pid_runs_until_it_is_ended(self):
        jobsreg.add(self.p, "nightly import", "feeds the board")
        (j,) = self.jobs()
        self.assertEqual((j["name"], j["pid"], j["why"]), ("nightly import", None, "feeds the board"))

    def test_a_registry_pid_that_is_also_in_the_process_list_is_one_row(self):
        jobsreg.add(self.p, "gate", "the full gate", pid=os.getpid(), log=self.log("step 1\nlast gate line\n"))
        rows = self.jobs([(os.getpid(), CHECK)])
        self.assertEqual(len(rows), 1)
        self.assertEqual((rows[0]["kind"], rows[0]["why"], rows[0]["last"]), ("check", "the full gate", "last gate line"))

    def test_a_journal_long_job_lists_once_with_its_kind_and_a_registration_hides_its_twin(self):
        with recover.journal(self.p, "land", ["lane", "land"]):
            (j,) = self.jobs()
            self.assertEqual((j["kind"], j["pid"]), ("land", os.getpid()))
            self.assertIn("lane land", j["name"])
            jobsreg.add(self.p, "sampo lane land", "lands the lanes", pid=os.getpid())
            (j,) = self.jobs()  # the verb registered itself too: the same pid is one row, the registration
            self.assertEqual((j["kind"], j["why"]), ("manual", "lands the lanes"))

    def test_the_hub_report_carries_a_registered_job_with_its_progress_and_never_a_sensitive_projects(self):  # T-11284
        jobsreg.add(self.p, "nightly import", "loads the rows", pid=os.getpid(), log=self.log("row 412/1800 rows\n"))
        self.fm("task", "new", "Rebuild it all", "--type", "FEATURE", "--tier", "XL")
        got = live.feeds(set())
        (job,) = got["jobs"]
        self.assertEqual((job["project"], job["name"], job["progress"]["done"], job["progress"]["total"]),
                         (self.p.slug, "nightly import", 412, 1800))
        now = live._machine_feeds([self.p], set())
        self.assertEqual((type(now["tests"]["used"]), now["tests"]["failing"], now["tests"]["green"]), (int, [], 0))
        self.assertEqual(sorted(now["load"]), ["cpu", "disk", "mem"])
        self.assertEqual([(b["project"], b["title"], b["done"]) for b in got["bigs"]], [(self.p.slug, "Rebuild it all", 0)])
        live._CACHE.clear()
        self.assertEqual(live.feeds({self.p.slug})["jobs"], [])

    def test_the_hub_report_counts_each_code_run_of_a_task_and_quotes_none(self):  # T-2740
        rows = [{"event": "start", "ts": 1795376491.5, "request": "secret words"}, {"event": "step", "step": 1},
                {"event": "action", "result": "refused", "target": "secret words"}, {"event": "verify", "criterion": 1, "label": "before", "exit": 1},
                {"event": "verify", "criterion": 1, "label": "verify", "exit": 1}, {"event": "error"},
                {"event": "start", "ts": 1795379491.5}, {"event": "step", "step": 1}, {"event": "fix", "round": 1},
                {"event": "verify", "criterion": 1, "label": "verify", "exit": 1}, {"event": "verify", "criterion": 1, "label": "verify", "exit": 0},
                {"event": "closed"}]
        os.makedirs(os.path.join(self.p.dir, "code"))
        with open(os.path.join(self.p.dir, "code", "T-0042.events.jsonl"), "w") as f:
            f.write("".join(json.dumps(r) + "\n" for r in rows) + "{torn")
        got = live.feeds(set())["runs"]
        self.assertEqual([(r["task"], r["state"], r["steps"], r["fixes"], r["refused"], r["checks"], r["passed"]) for r in got],
                         [("T-0042", "error", 1, 0, 1, 1, 0), ("T-0042", "closed", 1, 1, 0, 1, 1)])
        self.assertNotIn("secret", json.dumps(got))

    def test_ended_gone_and_dead_pid_rows_are_not_running_rows(self):
        e = jobsreg.add(self.p, "a", "w")
        jobsreg.end(self.p, e["id"], "done")
        jobsreg.add(self.p, "b", "w", pid=self.dead_pid())
        self.assertEqual(self.jobs(), [])

    def test_a_registry_that_cannot_be_read_leaves_the_process_rows(self):
        with mock.patch.object(jobsreg, "rows", side_effect=OSError("boom")):
            (j,) = self.jobs([(os.getpid(), CHECK)])
        self.assertEqual(j["kind"], "check")


class Gauge(Base):
    def gauge(self, text, **kw):
        jobsreg.add(self.p, "job", "why", pid=os.getpid(), log=self.log(text))
        (j,) = self.jobs()
        return j["progress"]

    def test_a_count_in_the_logs_tail_is_the_jobs_progress(self):
        for text, want in (("a\n412/1800 tests\n", (412, 1800, "tests")), ("scored 37 of 90 rows\n", (37, 90, "rows")),
                           ("train 3 of 8\n", (3, 8, "train")), ("x\n\x1b[32m 5 / 10 files\x1b[0m\n\n", (5, 10, "files")),
                           ("1/4 shards\n2/4 shards\n", (2, 4, "shards")), ("a\r 10/20 rows\r 11/20 rows", (11, 20, "rows"))):
            with self.subTest(text=text):
                got = self.gauge(text)
                self.assertEqual((got["done"], got["total"], got["unit"]), want)
                jobsreg.end(self.p, jobsreg.rows(self.p)[0]["id"], "x")

    def test_no_count_or_a_count_that_is_no_progress_carries_none(self):
        for text in ("compiling\n", "", "12 tests\n", "9/3 tests\n", "0/0 rows\n", "at 2026/12/03 10:00\n", "see src/12/34 file\n"):
            with self.subTest(text=text):
                self.assertIsNone(self.gauge(text))
                jobsreg.end(self.p, jobsreg.rows(self.p)[0]["id"], "x")

    def test_a_secret_named_or_symlinked_log_is_never_read(self):
        real = self.log("7/9 tests\nthe last line\n", "real.log")
        link = os.path.join(self.tmp, "link.log")
        os.symlink(real, link)
        e = jobsreg.add(self.p, "linked", "why", log=link)  # its target is fine, the link itself is not read
        secret = self.log("5/10 tests\nTOKEN line\n", "token.env")
        f = jobsreg.add(self.p, "secret", "why", pid=os.getpid(), log=real)
        self.tamper(f, log=secret)  # a hand-edited entry naming a credential file
        rows = {j["id"]: j for j in self.jobs()}
        for j in (rows[e["id"]], rows[f["id"]]):
            self.assertIsNone(j["progress"], j["name"])
            self.assertIsNone(j["last"], j["name"])

    def test_a_process_rows_own_progress_is_kept(self):
        jobsreg.add(self.p, "gate", "why", pid=os.getpid(), log=self.log("3/9 tests\n"))
        rec = {"start": 1, "t0": 0, "t": 1, "d0": 0, "done": 5, "total": 10, "unit": "rows"}
        with mock.patch.object(live, "_progress_files", return_value={os.getpid(): rec}), \
                mock.patch.object(live, "_file_progress", return_value={"done": 5, "total": 10, "unit": "rows"}):
            (j,) = self.jobs([(os.getpid(), CHECK)])
        self.assertEqual((j["progress"]["done"], j["progress"]["unit"]), (5, "rows"))


class Ended(Base):
    def test_an_ended_job_comes_with_its_result_when_asked_and_the_default_lists_running_rows_only(self):
        keep = jobsreg.add(self.p, "keeps going", "w")
        e = jobsreg.add(self.p, "build", "the release build", log=self.log("a\nbuilt ok\n"))
        jobsreg.end(self.p, e["id"], "built in 90s")
        self.assertEqual([j["id"] for j in self.jobs()], [keep["id"]])
        rows = self.jobs(ended=True)
        self.assertEqual([j["id"] for j in rows], [keep["id"], e["id"]])
        done = rows[1]
        self.assertEqual((done["result"], done["why"], done["name"], done["last"]), ("built in 90s", "the release build", "build", "built ok"))
        self.assertRegex(done["ended"], r"^\d{4}-\d\d-\d\dT")
        self.assertGreaterEqual(done["elapsed"], 0)
        self.assertNotIn("ended", rows[0])

    def test_a_gone_job_is_gone_and_one_ended_over_a_day_ago_is_not_listed(self):
        gone = jobsreg.add(self.p, "lost", "w", pid=self.dead_pid())
        old = jobsreg.add(self.p, "old", "w")
        jobsreg.end(self.p, old["id"], "done")
        self.tamper(old, end=time.time() - 2 * 86400)
        rows = self.jobs(ended=True)
        self.assertEqual([(j["id"], j["result"]) for j in rows], [(gone["id"], "gone")])

    def test_a_job_seen_running_then_ended_is_one_row_with_the_registry_result(self):
        e = jobsreg.add(self.p, "build", "w", pid=os.getpid())
        self.assertEqual(len(self.jobs()), 1)  # seen alive: jobprog remembers it
        jobsreg.end(self.p, e["id"], "built in 90s")
        rows = self.jobs(ended=True)
        self.assertEqual([(j["id"], j["result"]) for j in rows], [(e["id"], "built in 90s")])

    def test_the_snapshots_jobs_field_stays_running_only(self):
        e = jobsreg.add(self.p, "build", "w")
        jobsreg.end(self.p, e["id"], "done")
        jobsreg.add(self.p, "live one", "w")
        with mock.patch.object(live, "_procs", return_value=[]):
            got = live.snapshot(self.p, fresh=True)["jobs"]
        self.assertEqual([j["name"] for j in got], ["live one"])


NODE = r"""
const fs = require("fs");
const src = fs.readFileSync(process.argv[1], "utf8");
const at = src.indexOf("function renderJobs"), end = src.indexOf("\nfunction stepsOf", at);
if (at < 0 || end < 0) { console.error("renderJobs not found"); process.exit(2); }
const body = src.slice(at, end);
class El {
  constructor(tag) { this.tag = tag; this.children = []; this.className = ""; this.textContent = ""; this.hidden = false; this.style = {setProperty() {}}; this.dataset = {}; }
  set innerHTML(v) { throw new Error("innerHTML used"); }
  append(...xs) { this.children.push(...xs); }
  replaceChildren(...xs) { this.children = xs; }
}
const h = (tag, cls, text) => { const e = new El(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; };
const els = {"jobs-list": new El("ul"), "jobs-empty": new El("p"), "jobs-sub": new El("span")};
const run = new Function("$", "arr", "obj", "str", "num", "clamp", "kv", "JOBC", "h", "sync", "setText", "since", "span", "modern", "window",
  body + "\nreturn renderJobs;");
const arr = x => Array.isArray(x) ? x : [];
const obj = x => x && typeof x === "object" && !Array.isArray(x) ? x : {};
const str = x => x == null ? "" : String(x).slice(0, 400);
const num = x => (typeof x === "number" || (typeof x === "string" && x.trim() !== "")) && Number.isFinite(+x) ? +x : null;
const sync = (list, items, key, build) => { list.children = items.map(it => { const el = new El("li"); build(el, it); return el; }); };
const render = run(id => els[id], arr, obj, str, num, (v, a, b) => Math.min(b, Math.max(a, v)), x => x, {manual: "#fff"}, h, sync,
  (el, v) => { el.textContent = v; }, () => "2m", ms => ms / 1000 + " s", true, {});
const out = [];
for (const jobs of JSON.parse(process.argv[2])) {
  render({at: "now", jobs}, true);
  out.push(els["jobs-list"].children.map(li => li.children.map(e => [e.className, e.textContent])));
}
console.log(JSON.stringify(out));
"""


class Page(unittest.TestCase):
    def text(self):
        with open(os.path.join(WEB, "live.js"), encoding="utf-8") as f:
            return f.read()

    def render(self, cases):
        node = shutil.which("node")
        if not node:
            self.skipTest("no node to run the page's row")
        out = subprocess.run([node, "-e", NODE, os.path.join(WEB, "live.js"), json.dumps(cases)], capture_output=True, text=True, timeout=60)
        self.assertEqual(out.returncode, 0, out.stderr[-2000:])
        return json.loads(out.stdout)

    def test_the_row_draws_the_why_under_the_name_and_an_ended_rows_result(self):
        run = {"name": "cargo build", "kind": "manual", "pid": 5, "why": "the release build", "since": "2026-12-03T10:00:00Z"}
        done = {"name": "cargo build", "kind": "manual", "pid": 5, "why": "the release build", "result": "built in 90s",
                "ended": "2026-12-03T10:05:00Z"}
        (a, b) = self.render([[run], [done]])
        cls = lambda row: [x[0] for x in row]
        self.assertEqual(a[0][1], ["jn", "cargo build"])
        self.assertIn(["jw", "the release build"], a[0])
        self.assertLess(cls(a[0]).index("jn"), cls(a[0]).index("jw"))
        self.assertNotIn("jr", cls(a[0]))
        self.assertIn(["jr", "built in 90s"], b[0])

    def test_the_page_still_renders_with_no_why_or_result_and_markup_stays_text(self):
        plain = {"name": "funnel", "kind": "funnel", "pid": 7}
        evil = {"name": "<b>x</b>", "kind": "manual", "pid": 8, "why": "<img src=x onerror=alert(1)>", "result": "<script>1</script>"}
        (a, b) = self.render([[plain, {"name": "n"}], [evil]])
        self.assertEqual(len(a), 2)
        self.assertFalse([x for row in a for x in row if x[0] in ("jw", "jr")])
        self.assertIn(["jw", "<img src=x onerror=alert(1)>"], b[0])  # drawn as text, never parsed

    def test_the_rows_code_never_uses_markup_sinks(self):
        js = self.text()
        body = js[js.index("function renderJobs"):js.index("\nfunction stepsOf")]
        self.assertNotRegex(body, r"innerHTML|insertAdjacentHTML|outerHTML|document\.write")
        self.assertIn("j.why", body)
        self.assertIn("j.result", body)
        self.assertRegex(open(os.path.join(WEB, "live.css"), encoding="utf-8").read(), r"\.jw\b")


if __name__ == "__main__":
    unittest.main()
