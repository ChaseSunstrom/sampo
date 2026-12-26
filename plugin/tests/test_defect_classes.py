"""T-1164, T-5723: fm lane brief lists the defect classes reviewers reported or confirmed in the last 30 days on the brief's own scope
files (a class once, with its count and an example, the class read from the cache of a local-model pass); rejected and older
findings are ignored; with none there is no section. The cached pass itself is test_lanes.DefectClassesCached."""
import contextlib
import json
import os
import tempfile
import time
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

from helpers import ForemanTestCase, read_text

from sampo import core as c
from sampo import lanes


class FindingCache(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.p = SimpleNamespace(dir=folder.name, root=folder.name, slug="sample")

    def test_defect_classes_a_read_failure_cannot_erase_an_existing_cache(self):
        lanes._classes_save(self.p, {"kept": "race"}, 123)
        with mock.patch.object(lanes, "open", side_effect=PermissionError("temporary"), create=True):
            with self.assertRaises(OSError):
                lanes._classes_save(self.p, {"new": "cost"}, 0)
            with mock.patch.object(lanes, "_finding_rows", return_value=[("a.py", "a pending finding in the scope")]), \
                    mock.patch.object(lanes, "classify_spawn") as spawn:
                self.assertEqual(lanes.defect_classes(self.p, ["a.py"]), [])
                spawn.assert_not_called()
        self.assertEqual(lanes._classes_cache(self.p), ({"kept": "race"}, 123))

    def test_defect_classes_a_failed_lock_never_writes_an_unmerged_snapshot(self):
        lanes._classes_save(self.p, {"kept": "race"}, 123)
        with mock.patch.object(c, "lock_hold", return_value=None), mock.patch.object(c, "write_atomic") as write:
            with self.assertRaises(OSError):
                lanes._classes_save(self.p, {"new": "cost"}, 0)
            write.assert_not_called()

    def test_defect_classes_distinct_lone_surrogates_do_not_collide_with_question_marks(self):
        prefix = "untrusted input in request "
        variants = [prefix + x for x in ("?", "\ud800", "\ud801", "\udc80")]
        self.assertEqual(len({lanes._finding_key(t) for t in variants}), len(variants))
        self.assertEqual(lanes._finding_key(prefix.upper()), lanes._finding_key(prefix))
        for text in variants:
            lanes._classify_prompt([text]).encode("utf-8")
            lanes._safe(text).encode("utf-8")

    def test_defect_classes_oversize_indices_do_not_discard_other_valid_answers(self):
        text = "Incorrect assumptions about repeated data"
        reply = "9" * 5000 + ": other\n1: race"
        self.assertEqual(lanes._parse_classes(reply, [text]), {lanes._finding_key(text): "race"})


class FindingClassifier(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.p = SimpleNamespace(dir=folder.name, root=folder.name, slug="sample")
        self.claim = Path(folder.name, lanes.CLASSES_CLAIM)
        Path(folder.name, "meta.json").write_text("{}")
        self.log = Path(folder.name, "finding-classes.err")

    @contextlib.contextmanager
    def spawning(self):
        with mock.patch.dict(os.environ), mock.patch.object(lanes.subprocess, "Popen") as spawn, \
                mock.patch.object(c, "reap_later"):
            os.environ.pop("FOREMAN_NO_BACKGROUND", None)
            spawn.return_value.pid = os.getpid()
            yield spawn

    def test_defect_classes_failed_pid_publication_keeps_an_exclusive_claim_after_parent_exit(self):
        write, attempts = c.write_atomic, []

        def publish(path, value, **kw):
            if path == str(self.claim):
                attempts.append(value)
                if len(attempts) == 2:
                    raise OSError("cannot publish child pid")
            return write(path, value, **kw)

        with self.spawning() as spawn, mock.patch.object(c, "write_atomic", side_effect=publish):
            self.assertTrue(lanes.classify_spawn(self.p, ["a.py"]), "the process started")
            c.reap_later.assert_called_once_with(spawn.return_value)
            with mock.patch.object(c, "_alive", return_value=False):
                self.assertFalse(lanes.classify_spawn(self.p, ["b.py"]))
            self.assertEqual(spawn.call_count, 1)
            self.assertEqual(json.loads(self.claim.read_text())["files"], ["a.py"])
        with mock.patch.object(lanes, "_finding_rows", return_value=[]):
            self.assertEqual(lanes.classify_run(self.p), 0)
        self.assertFalse(self.claim.exists(), "the child adopted and retired the reservation")

    def test_defect_classes_a_reaper_thread_failure_still_publishes_the_child_pid(self):
        with self.spawning() as spawn, mock.patch.object(c, "reap_later", side_effect=RuntimeError("no thread")):
            self.assertTrue(lanes.classify_spawn(self.p, ["a.py"]))
            self.assertEqual(json.loads(self.claim.read_text())["pid"], spawn.return_value.pid)
            self.assertFalse(lanes.classify_spawn(self.p, ["b.py"]))
            self.assertEqual(spawn.call_count, 1)

    def test_defect_classes_a_failed_spawn_releases_its_claim(self):
        with self.spawning() as spawn:
            spawn.side_effect = OSError("no child started")
            self.assertFalse(lanes.classify_spawn(self.p, ["a.py"]))
            self.assertFalse(self.claim.exists())
            spawn.side_effect = None
            self.assertTrue(lanes.classify_spawn(self.p, ["a.py"]))

    def test_defect_classes_a_second_worker_cannot_consume_or_release_a_live_claim(self):
        record = {"pid": os.getpid() + 99, "files": [], "expires": time.time() + 500}
        self.claim.write_text(json.dumps(record))
        with mock.patch.object(c, "_alive", return_value=True), mock.patch.object(lanes, "_finding_rows", return_value=[]) as read:
            self.assertEqual(lanes.classify_run(self.p), 0)
            read.assert_not_called()
        self.assertEqual(json.loads(self.claim.read_text()), record)

    def test_defect_classes_stderr_keeps_one_run_and_never_truncates_a_link_target(self):
        def log_error(*args, **kw):
            kw["stderr"].write(b"this run\n")
            return SimpleNamespace(pid=os.getpid())

        private = Path(self.p.dir, "private")
        private.write_bytes(b"unrelated")
        self.log.symlink_to(private)
        with self.spawning() as spawn:
            spawn.side_effect = log_error
            for _ in range(3):
                self.assertTrue(lanes.classify_spawn(self.p, []))
                self.claim.unlink()
        self.assertEqual(private.read_bytes(), b"unrelated")
        self.assertEqual(self.log.read_bytes(), b"this run\n")

    def test_defect_classes_the_hard_cap_leaves_a_wait_even_if_the_model_never_returns(self):
        from sampo import cli, models, moonscale
        rows = [("a.py", f"finding about a stale read in part {i}") for i in range(lanes.CLASSIFY_BATCH + 1)]
        observed = []
        started = time.time()

        def stop(*args, **kw):
            if not observed:
                observed.append("first")
                return {"text": "\n".join(f"{i+1}: cost" for i in range(lanes.CLASSIFY_BATCH))}
            observed.append(lanes._classes_cache(self.p))
            timer.call_args.args[1]()  # execute the hard-stop callback against a simulated process exit

        with mock.patch.object(cli, "resolve", return_value=self.p), mock.patch.object(c, "main_worktree", return_value=None), \
                mock.patch.object(lanes, "_finding_rows", return_value=rows), mock.patch.object(moonscale, "local_for", return_value={"name": "fixture"}), \
                mock.patch.object(models, "complete", side_effect=stop), mock.patch("threading.Timer") as timer, \
                mock.patch.object(os, "_exit", side_effect=SystemExit(0)), self.assertRaises(SystemExit):
            lanes._cmd_lane(SimpleNamespace(action="classify"))
        known, wait = observed[1]
        self.assertEqual(len(known), lanes.CLASSIFY_BATCH)
        self.assertGreaterEqual(wait, started + lanes.CLASSIFY_CAP_S + lanes.CLASSIFY_WAIT_S)
        with self.spawning() as spawn:
            self.assertFalse(lanes.classify_spawn(self.p, ["a.py"]))
            spawn.assert_not_called()
            with mock.patch.object(time, "time", return_value=wait + 1):
                self.assertTrue(lanes.classify_spawn(self.p, ["a.py"]))

    def test_defect_classes_a_clean_budget_stop_does_not_delay_the_next_pass(self):
        from sampo import models, moonscale
        rows = [("a.py", f"finding about a stale read in part {i}") for i in range(lanes.CLASSIFY_BATCH + 1)]
        clock = [time.time()]

        def answer(*args, **kw):
            clock[0] += lanes.CLASSIFY_S
            return {"text": "\n".join(f"{i + 1}: cost" for i in range(lanes.CLASSIFY_BATCH))}

        with mock.patch.object(time, "time", side_effect=lambda: clock[0]), mock.patch.object(lanes, "_finding_rows", return_value=rows), \
                mock.patch.object(moonscale, "local_for", return_value={"name": "fixture"}), \
                mock.patch.object(models, "complete", side_effect=answer) as complete:
            self.assertEqual(lanes.classify_run(self.p, clock[0] + lanes.CLASSIFY_S + 1), lanes.CLASSIFY_BATCH)
            self.assertEqual(lanes._classes_cache(self.p)[1], 0)
            self.assertEqual(lanes.classify_run(self.p), 1)
            self.assertEqual(complete.call_count, 2)

    def test_defect_classes_cancel_the_cli_timer_on_return(self):
        from sampo import cli
        with mock.patch.object(cli, "resolve", return_value=self.p), mock.patch.object(c, "main_worktree", return_value=None), \
                mock.patch.object(lanes, "classify_run", return_value=0), mock.patch.object(cli, "out"), \
                mock.patch("threading.Timer") as timer:
            lanes._cmd_lane(SimpleNamespace(action="classify"))
        timer.return_value.cancel.assert_called_once_with()


class FindingRetries(unittest.TestCase):
    """T-8031: repeated non-answers are tracked separately from actual classifications."""

    def setUp(self):
        from sampo import models, moonscale
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.p = SimpleNamespace(dir=folder.name, root=folder.name, slug="sample")
        Path(folder.name, "meta.json").write_text("{}")
        self.cache = Path(folder.name, lanes.CLASSES_FILE)
        self.rows = []
        self.now = time.time()
        self.enterContext(mock.patch.object(time, "time", side_effect=lambda: self.now))
        self.enterContext(mock.patch.object(lanes, "_finding_rows", return_value=self.rows))
        self.profile = self.enterContext(mock.patch.object(moonscale, "local_for", return_value={"name": "fixture"}))
        self.complete = self.enterContext(mock.patch.object(models, "complete"))
        self.log = self.enterContext(mock.patch.object(c, "log_event"))

    def attempt(self, reply):
        self.now += lanes.CLASSIFY_WAIT_S + 1
        self.complete.return_value = {"text": reply}
        return lanes.classify_run(self.p)

    def test_defect_classes_three_bad_replies_leave_the_next_batch_reachable_after_restart(self):
        following = "An older finding about the cost of preparing reports"
        bad = [f"unanswered fixture finding number {i}" for i in range(lanes.CLASSIFY_BATCH)]
        self.rows.extend(("a.py", text) for text in [following, *bad])
        for _ in range(3):
            self.assertEqual(self.attempt("1: unknown"), 0)
            self.assertEqual(lanes.classify_run(self.p), 0, "the ordinary failure wait still applies")
        self.assertEqual(self.complete.call_count, 3)
        self.assertEqual(self.attempt("1: cost"), 1)
        prompt = self.complete.call_args.args[1][0]["content"]
        self.assertIn(following, prompt)
        self.assertNotIn("unanswered fixture", prompt)
        self.assertEqual(lanes._classes_cache(self.p), ({lanes._finding_key(following): "cost"}, 0))
        self.assertEqual(json.loads(self.cache.read_text())["misses"], {lanes._finding_key(t): 3 for t in bad})
        with mock.patch.object(lanes, "classify_spawn") as spawn:
            self.assertIn("hot path: 1", lanes.defect_classes(self.p, ["a.py"])[0])
            spawn.assert_not_called()
        self.assertEqual(self.attempt("1: docs"), 0)
        self.assertEqual(self.complete.call_count, 4)
        self.log.assert_called_once_with(self.p, "finding_class_unanswered",
                                         data={"count": len(bad), "attempts": 3}, wait=False)
        self.assertNotIn("unanswered fixture", self.cache.read_text())

    def test_defect_classes_outages_do_not_spend_retries_and_real_other_clears_the_miss(self):
        a = "A cached finding unrelated to the new item"
        b = "A missing label needs a second response"
        self.rows.extend([("a.py", a), ("b.py", b)])
        self.assertEqual(self.attempt("1: docs\n1: test\n2: race"), 1)
        before = {lanes._finding_key(b): 1}
        self.assertEqual(json.loads(self.cache.read_text())["misses"], before)
        self.profile.return_value = None
        self.assertEqual(self.attempt("1: docs"), 0)
        self.assertEqual(self.complete.call_count, 1, "no call when a profile was unavailable")
        self.profile.return_value = {"name": "fixture"}
        self.complete.side_effect = OSError("service down")
        self.assertEqual(self.attempt(""), 0)
        self.complete.side_effect = None
        self.assertEqual(self.attempt("  "), 0)
        self.assertEqual(self.attempt(None), 0)
        self.assertEqual(self.complete.call_count, 4)
        self.assertEqual(json.loads(self.cache.read_text())["misses"], before)
        self.assertEqual(self.attempt("1: other"), 1)
        self.assertFalse(json.loads(self.cache.read_text()).get("misses"))
        self.assertEqual(lanes._classes_cache(self.p), ({lanes._finding_key(a): "race", lanes._finding_key(b): "other"}, 0))
        self.log.assert_not_called()

    def test_defect_classes_a_changed_finding_gets_its_own_attempts_and_the_miss_set_ages_out(self):
        a = "An earlier finding without a useful answer"
        b = a + " with a new detail"
        self.cache.write_text(json.dumps({"classes": {"kept": "docs"}, "misses": {lanes._finding_key(a): 3}}))
        self.rows.append(("x.py", b))
        self.assertEqual(self.attempt("1: input"), 1)
        self.assertEqual(lanes._classes_cache(self.p), ({"kept": "docs", lanes._finding_key(b): "input"}, 0))
        self.assertFalse(json.loads(self.cache.read_text()).get("misses"), "keep misses for the current window only")

    def test_defect_classes_no_escalation_or_lost_rows_when_the_third_write_fails(self):
        text = "A remaining question about a nested path"
        self.rows.append(("x.py", text))
        previous = {lanes._finding_key(text): 2}
        self.cache.write_text(json.dumps({"classes": {"kept": "docs"}, "misses": previous}))
        save = c.write_atomic

        def fail_third(path, value, **kw):
            if path == str(self.cache) and json.loads(value).get("misses", {}).get(lanes._finding_key(text)) == 3:
                raise OSError("cache full")
            return save(path, value, **kw)

        with mock.patch.object(c, "write_atomic", side_effect=fail_third):
            self.assertEqual(self.attempt("1: unknown"), 0)
        self.assertEqual(json.loads(self.cache.read_text())["misses"], previous)
        self.assertEqual(lanes._classes_cache(self.p)[0], {"kept": "docs"})
        self.log.assert_not_called()


class DefectClasses(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)

    def finding(self, text, verdict="confirmed", file="hooks.py"):
        c.log_event(self.p, "finding", task="T-9000", data={"lens": "edge", "verdict": verdict, "text": text, "file": file})

    def brief(self):
        tid = json.loads(self.fm("task", "new", "X", "--type", "FEATURE", "--tier", "M", "--ac", "ok :: true",
                                 "--step", "work in hooks.py", "--scope", "hooks.py", "--interpretation", "Reading 1: a. Reading 2: b.",
                                 "--approach", "1) a; fails if: x 2) use what exists: b; fails if: y 3) do less: c; fails if: z Choice 1 (80%): a",
                                 "--json").stdout)["id"]
        path = json.loads(self.fm("lane", "brief", tid, "--json", env={"MOONS_LOCAL": ""}).stdout)["path"]
        return read_text(path)

    def test_two_confirmed_of_one_class_print_once_with_count(self):
        a = "The new check runs on every hook call, a cost on the hot path"
        b = "Another scan of the whole ledger per prompt, again a hot path cost"
        self.finding(a)
        self.finding(b)
        self.finding("a hot path read, but rejected by the main thread", "rejected")
        lanes._classes_save(self.p, {lanes._finding_key(a): "cost", lanes._finding_key(b): "cost"}, 0)
        text = self.brief()
        self.assertIn("Defects this project keeps shipping", text)
        lines = [ln for ln in text.splitlines() if ln.startswith("- cost at scale on a hot path: 2")]
        self.assertEqual(len(lines), 1, text)
        self.assertIn("Another scan of the whole ledger", lines[0])  # the newest as the example

    def test_defect_section_scope_counts_both_verdicts_without_calling_reports_confirmed(self):
        a = "A lock drops before publication of a new record"
        b = "Stale state survives the second attempt to write"
        other = "A different concern the model left uncategorized"
        self.finding(a)
        self.finding(b, "reported")
        self.finding(other, "reported")
        cached = {lanes._finding_key(a): "race", lanes._finding_key(b): "race", lanes._finding_key(other): "other"}
        lanes._classes_save(self.p, cached, 0)
        section = self.brief().split("## Defects this project keeps shipping", 1)[1].split("\n## ", 1)[0]
        self.assertEqual(lanes._classes_cache(self.p), (cached, 0))
        self.assertIn("race or stale capture: 2", section)
        self.assertNotIn("other:", section)
        self.assertIn("Reviewers reported or confirmed these on your scope files in the last 30 days.", section)

    def test_defect_section_scope_shares_the_30_day_window_without_shortening_audit_ahead(self):
        from sampo import cli, objections
        now = int(time.time())
        cutoff = now - 30 * 86400
        old, boundary = "Records outside the requested time range", "Records right at the beginning of the window"
        with open(os.path.join(self.p.dir, "ledger.jsonl"), "a") as f:
            for ts, text in [(cutoff - 1, old), (cutoff, boundary)]:
                row = {"ts": c.iso(ts), "task": "T-9001", "event": "finding",
                       "data": {"lens": "edge", "verdict": "reported", "file": "hooks.py", "text": text}}
                f.write(json.dumps(row) + "\n")
        lanes._classes_save(self.p, {lanes._finding_key(t): "cost" for t in (old, boundary)}, 0)
        with mock.patch.object(time, "time", return_value=now):
            section = "\n".join(lanes.defect_section(self.p, ["hooks.py"]))
        self.assertEqual([t for _, t, _, _ in cli.past_findings(self.p)], [boundary, old])
        self.assertEqual([r["text"] for r in objections.likely(self.p, ["hooks.py"], "")], [boundary, old])
        self.assertIn("cost at scale on a hot path: 1", section)
        self.assertIn(boundary, section.split("audit ahead", 1)[1])
        self.assertNotIn(old, section)

    def test_rejected_and_old_findings_make_no_class(self):
        self.finding("a hot path cost on every prompt, rejected", "rejected")
        old = {"ts": "2020-01-01T00:00:00+00:00", "task": "T-9001", "event": "finding",
               "data": {"lens": "edge", "verdict": "confirmed", "file": "hooks.py", "text": "an old hot path cost on every prompt"}}
        with open(os.path.join(self.p.dir, "ledger.jsonl"), "a") as f:
            f.write(json.dumps(old) + "\n")
        self.assertEqual(lanes.defect_classes(self.p, ["hooks.py"]), [])
        self.assertEqual(lanes.defect_section(self.p, ["hooks.py"]), [])

    def test_no_findings_no_section(self):
        self.assertNotIn("keeps shipping", self.brief())


if __name__ == "__main__":
    unittest.main()
