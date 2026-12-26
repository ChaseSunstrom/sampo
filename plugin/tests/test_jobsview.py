"""T-5271. A read-only pane snapshot of owned jobs and the two lane queues."""
import json
import os
from pathlib import Path
import time
from types import SimpleNamespace
from unittest import mock

from test_live_jobs_registry import Base
from sampo import core as c, jobsreg, jobsview, live, train


class Jobs(Base):
    def test_owned_progress_and_registry_dedup(self):
        manual = jobsreg.add(self.p, "report", "verification")
        ended = jobsreg.add(self.p, "finish", "release")
        jobsreg.end(self.p, ended["id"], "passed")
        now = time.time()
        journal = dict(pid=9001, source="journal", id="twin", state="running", kind="check", name="argv-secret",
                       start=now - 30, log=None)
        real = jobsreg.rows(self.p)
        procs = [(9001, f"sampo check --project {self.p.slug} argv-secret"), (9002, "sampo check --project elsewhere")]
        with mock.patch.object(live, "_procs", return_value=procs), \
                mock.patch.object(live, "_progress_files", side_effect=AssertionError), \
                mock.patch.object(live, "_progress_record", return_value={"x": 1}) as read, \
                mock.patch.object(live, "_started", return_value=now - 30), \
                mock.patch.object(live, "_file_progress", return_value=dict(done=4, total=12, unit="checks")), \
                mock.patch.object(live.jobprog, "typical", return_value=120), \
                mock.patch.object(live.jobprog, "log_path", return_value=None), \
                mock.patch.object(live.jobprog, "last_line", return_value="ok /home/alice/tmp"), \
                mock.patch.object(jobsreg, "rows", return_value=real + [journal]) as registry:
            data = jobsview.rows(self.p, now)
        registry.assert_called_once()
        read.assert_called_once()
        self.assertTrue(read.call_args[0][0].endswith("/9001.json"))
        self.assertEqual(len(data["rows"]), 3)
        by_name = {r["name"]: r for r in data["rows"]}
        self.assertEqual(by_name["finish"]["result"], "passed")
        self.assertEqual(by_name["report"]["why"], manual["why"])
        check = by_name["check"]
        self.assertEqual(check["progress"], dict(done=4, total=12, unit="checks"))
        self.assertEqual(check["typical"], 120)
        self.assertGreaterEqual(check["elapsed"], 29)
        self.assertIn("ok", check["last"])
        self.assertNotRegex(json.dumps(data), r"argv-secret|/home|alice|elsewhere")

    def test_queue_is_observational_and_readable_by_cli(self):
        path = Path(self.p.dir, "land-first", "ids")
        path.parent.mkdir(exist_ok=True)
        path.write_text("T-0004 T-0002 T-0004 junk")
        before = path.stat()
        checks = [SimpleNamespace(id=f"T-{i:04}", meta=dict(lane="work", check_queued="1", check_state="running",
                                                            check_pid=i, check_first=i)) for i in (3, 1, 5)]
        with mock.patch.object(train, "first_ids", side_effect=AssertionError), \
                mock.patch.object(live, "_briefs", return_value=checks), \
                mock.patch.object(train, "_check_alive", side_effect=lambda m: m["check_pid"] != 5), \
                mock.patch.object(live, "_procs", return_value=[]), mock.patch.dict(os.environ, FOREMAN_NO_BACKGROUND=""):
            jobsview.refresh(self.p)
        self.assertEqual((before.st_ino, before.st_mtime_ns), (path.stat().st_ino, path.stat().st_mtime_ns))
        self.assertEqual(path.read_text(), "T-0004 T-0002 T-0004 junk")
        jobs = json.loads(self.fm("ui", "--json").stdout)["jobs"]
        self.assertEqual({(r["kind"], r["name"]): r["place"] for r in jobs["rows"] if r["state"] == "queued"},
                         {("check", "T-0001"): 1, ("check", "T-0003"): 2, ("land", "T-0004"): 1, ("land", "T-0002"): 2})
        with mock.patch.object(c, "read_meta", return_value={"sensitive": True}):
            self.assertIsNone(jobsview.cached(self.p))
        with mock.patch.object(c, "private_terms", return_value=["new"]):
            self.assertIsNone(jobsview.cached(self.p))

    def test_newest_and_overflow(self):
        rows = [dict(kind="train", since=c.iso(1700000000 + i), elapsed=i, typical=90) for i in range(60)]
        with mock.patch.object(live, "jobs", return_value=rows):
            result = jobsview.rows(self.p, time.time())
        self.assertEqual(result["more"], 36)
        self.assertEqual([r["elapsed"] for r in result["rows"]], list(range(59, 35, -1)))
        with mock.patch.dict(os.environ, FOREMAN_NO_BACKGROUND="1"), mock.patch.object(jobsview, "rows") as collect:
            jobsview.refresh(self.p)
            collect.assert_not_called()
