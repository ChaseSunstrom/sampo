import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest import mock

import sampo_queue_checks as q


class QueueChecks(unittest.TestCase):
    a, b, c = "test_x.Real.test_a", "test_x.Real.test_b", "test_y.Real.test_b"
    prefix = "python3 plugin/tests/run.py "

    def plan(self, requests):
        parts = {"test_x.Real": [self.a, self.b], "test_y.Real": [self.c]}
        with mock.patch.object(q.run, "_imported_classes", return_value={"test_stub": ["test_y.Real."]}):
            return q.select(requests, parts)

    def test_pytest_keyword_is_only_a_local_named_diagnostic(self):
        prefix = "PYTHONPATH=plugin/lib python -m pytest plugin/tests/test_x.py -q -k "
        commands = [prefix + "TEST_A", "python3 -m pytest -q plugin/tests/test_x.py -k test_a",
                    self.prefix + "test_x -k TEST_A", self.prefix + self.a, prefix + "test_gone",
                    prefix.replace("test_x.py", "test_stub.py") + "test_b"]
        report, args = self.plan({"T-12380": commands})
        rows = report["tasks"]["T-12380"]
        self.assertTrue(report["diagnostic"])
        self.assertEqual(args, [self.a])
        self.assertEqual([r["status"] for r in rows], ["selected", "selected", "unresolved", "selected",
                                                      "unresolved", "unresolved"])
        self.assertEqual([r.get("origin") for r in rows], ["pytest", "pytest", None, None, "pytest", "pytest"])
        self.assertEqual((report["unique"], report["matches"]), (1, 3))

    def test_pytest_expressions_or_setup_options_stay_unsupported(self):
        cmd = "python3 -m pytest plugin/tests/test_x.py -q -k "
        for tail in ("", "not", "and", "or", "a or b", "test_a; true", "test_a --setup-only", "'test_a'"):
            self.assertIsNone(q.parse(cmd + tail), tail)
        for other in (cmd.replace("test_x.py", "../test_x.py"), cmd.replace("test_x.py", "*.py"),
                      "PYTHONPATH=other " + cmd, cmd.replace("-q", "-p plugin")):
            self.assertIsNone(q.parse(other + "test_a"))

    def test_named_unittest_checks_share_rediscovered_methods_but_keep_their_origin(self):
        prefix = "cd plugin/tests && python3 -m unittest "
        rows = [prefix + "test_x.Real", prefix + self.a + " " + self.c, self.prefix + self.c]
        saved, args = self.plan({"T-14437": rows})
        self.assertEqual(saved["coverage"]["all_named"], 1)
        self.assertEqual((saved["matches"], saved["unique"]), (5, 3))
        self.assertEqual(args, ["test_x.Real", "test_y.Real"])
        checks = saved["tasks"]["T-14437"]
        self.assertEqual([row.get("origin") for row in checks], ["unittest", "unittest", None])
        self.assertEqual(checks[1]["ids"], [self.a, self.c])
        self.assertNotIn("cd plugin", json.dumps(saved))
        self.assertTrue(saved["diagnostic"])
        saved, args = self.plan({"T-14437": [prefix + self.a + " test_y.Real.test_gone"]})
        self.assertEqual(saved["tasks"]["T-14437"][0]["status"], "unresolved")
        self.assertEqual(args, [])

    def test_unittest_diagnostic_does_not_guess_modules_or_execute_cli_expressions(self):
        prefix = "cd plugin/tests && python3 -m unittest "
        for tail in ("test_x", "test_x test_x.Real", "-v test_x.Real", "test_x.Real -k a",
                     "test_x.Real; exit", "test_x.Real && pwd", "test_x.Real\ntrue", "test_x.Real.test_a.extra"):
            self.assertIsNone(q.parse(prefix + tail), tail)
        for bad in ("cd elsewhere && ", "cd plugin/tests; ", "env ", ""):
            self.assertIsNone(q.parse(bad + "python3 -m unittest test_x.Real"))

    def test_untrusted_text_never_becomes_shell_or_argv(self):
        for tail in ("", "-k Real", "test_x && true", "test_x; exit", "test_x > out", "test_x\npwd",
                     "test_x --last", "test_x --deadline 0", "test_x -k", "test_x -k *",
                     "test_x --deadline 20 --deadline 25", "test_x --deadline 01", "test_x $(echo hi)"):
            self.assertIsNone(q.parse(self.prefix + tail), tail)
        self.assertIsNone(q.parse(None))
        self.assertIsNone(q.parse("python3 -c 'print(1)'"))
        saved, args = self.plan({"T-0001": [None, "do not print private request"]})
        self.assertNotIn("private request", json.dumps(saved))
        self.assertEqual(args, [])

    def test_low_priority_checks_share_one_low_priority_launch(self):
        import io
        import sys
        from contextlib import redirect_stdout
        cmd = self.prefix + self.a
        for bad in ("nice -n -1 ", "nice -n 10 env ", "nice -n 10; ", "nice -n 10 nice -n 10 "):
            self.assertIsNone(q.parse(bad + cmd))
        report, selectors = self.plan({"T-0001": [cmd, "nice -n 10 " + cmd]})
        self.assertEqual(report["coverage"]["all_named"], 1)
        self.assertEqual((report["matches"], report["unique"]), (2, 1))
        with mock.patch.object(q, "requests", return_value={}), \
                mock.patch.object(q, "discover", return_value=(report, selectors)), \
                mock.patch.object(q.subprocess, "run") as launch, redirect_stdout(io.StringIO()), \
                mock.patch.object(sys, "argv", ["checks", "/snapshot", "--require-all", "--run"]):
            launch.return_value.returncode = 0
            self.assertEqual(q.main(), 0)
            launch.assert_called_once_with(
                ["nice", "-n", "10", sys.executable, "plugin/tests/run.py", "-j", "2",
                 "--deadline", "5400", self.a], cwd=q.ROOT, stdout=sys.stderr)

    def test_overlaps_preserve_filters_and_compact_only_whole_classes(self):
        saved, args = self.plan({"T-0001": [self.prefix + "test_x -k test_a", self.prefix + "test_stub"],
                                 "T-0002": [self.prefix + self.a + " --deadline 550"]})
        self.assertEqual(args, [self.a, "test_y.Real"])
        self.assertEqual((saved["matches"], saved["unique"], saved["duplicate_matches"]), (3, 2, 1))
        self.assertEqual(saved["tasks"]["T-0002"][0]["deadline"], 550)
        self.assertEqual(saved["tasks"]["T-0001"][1]["ids"], [self.c])
        saved, args = self.plan({"T-0001": [self.prefix + "test_x -k test_a -k test_b"]})
        self.assertEqual(args, ["test_x.Real"])
        self.assertEqual(saved["matches"], 2)

    def test_one_missing_selector_excludes_its_entire_request(self):
        bad = self.prefix + "test_x test_y -k test_a"
        saved, args = self.plan({"T-0001": [bad, self.prefix + "test_x -k test_a -k never",
                                           self.prefix + "test_stub", self.prefix + "test_missing"]})
        self.assertEqual(args, ["test_y.Real"])
        self.assertEqual([r["status"] for r in saved["tasks"]["T-0001"]],
                         ["unresolved", "unresolved", "selected", "unresolved"])
        self.assertEqual(saved["matches"], 1)

    def test_round_trip_checks_missing_extra_and_unmatched_even_if_the_count_is_equal(self):
        def fake(*_, names, hit, parts):
            parts["test_x.Real"] = [self.b]
            hit.update(names)
        with mock.patch.object(q.run, "classes", side_effect=fake):
            with self.assertRaises(ValueError):
                q.check([self.a], {self.a})
            q.check([self.b], {self.b})
        with mock.patch.object(q.run, "classes"):
            with self.assertRaises(ValueError):
                q.check([self.a], set())

    def test_cycle_roots_selects_only_the_outside_work_and_keeps_host_criteria_separate(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp)
            folder = project / "tasks"
            folder.mkdir()
            a, b, root, other = [q.c.Brief.new(f"T-{n:04d}", "hidden title", "FIX", "S", status="planned")
                                 for n in range(1, 5)]
            a.meta["depends_on"] = [b.id, root.id]
            b.meta["depends_on"] = [a.id, root.id]
            for task in (a, b, root, other):
                task.add_ac("criterion", self.prefix + self.a)
                (folder / (task.id + "-task.md")).write_text(task.render())
            self.assertEqual(q.requests(project, "cycle-roots"), {root.id: [self.prefix + self.a]})
            with self.assertRaises(ValueError):
                q.requests(project, "cycle-roots", [other.id])
            (folder / (root.id + "-task.md")).rename(folder / "T-9999-task.md")
            with self.assertRaises(ValueError):
                q.requests(project, "cycle-roots")

    def test_snapshot_reads_the_merged_cohort_without_mutating_any_brief(self):
        with tempfile.TemporaryDirectory() as tmp:
            tasks = Path(tmp, "tasks")
            tasks.mkdir()
            b = q.c.Brief.new("T-0001", "title", "FIX", "S", status="planned")
            b.meta["lane_stop"] = "merged on the build"
            body = b.render()
            path = tasks / "T-0001-test.md"
            path.write_text(body)
            before = list(tasks.iterdir())
            self.assertEqual(set(q.requests(Path(tmp), "landed")), {"T-0001"})
            self.assertEqual(before, list(tasks.iterdir()))
            self.assertEqual(path.read_text(), body)
            (tasks / "T-0001-new.md").write_text(body)
            with self.assertRaises(ValueError):
                q.requests(Path(tmp), "landed")

    def test_all_discovers_queue_and_inbox_once_even_with_duplicate_and_closed_ids(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp)
            tasks = project / "tasks"
            tasks.mkdir()
            for tid, status in (("T-0001", "planned"), ("T-0002", "captured"), ("T-0003", "done")):
                b = q.c.Brief.new(tid, "title", "FIX", "S", status=status)
                b.set_section("Acceptance criteria", "- [ ] checked — verify with `" + self.prefix + self.a + "`")
                (tasks / f"{tid}-test.md").write_text(b.render())
            (project / "INBOX.md").write_text("- T-0001 both\n- T-0002 one\n- T-0002 two\n- T-0003 done\n")
            with mock.patch.object(q.c.Brief, "parse", wraps=q.c.Brief.parse) as parse:
                requests = q.requests(project, "all")
            self.assertEqual(parse.call_count, 3)
            self.assertEqual(set(requests), {"T-0001", "T-0002"})
            saved, selectors = self.plan(requests)
            self.assertEqual(selectors, [self.a])
            self.assertEqual((saved["matches"], saved["unique"]), (2, 1))
            self.assertEqual(saved["coverage"], {"all_named": 2, "some_named": 0, "none_named": 0, "empty": 0})

    def test_open_includes_held_batches_and_stranded_briefs_without_releasing_a_lane(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp)
            tasks = project / "tasks"
            tasks.mkdir()
            for idx, status in enumerate(("planned", "active", "captured", "deferred", "blocked", "done", "dropped"), 1):
                tid = f"T-{idx:04d}"
                b = q.c.Brief.new(tid, "review", "FIX", "S", status=status)
                if idx == 1:
                    b.meta.update(lane="/lanes/held", lane_branch="foreman/" + tid, batch=["T-0002"])
                if idx == 2:
                    b.meta.update(batched_in="T-0001")
                b.set_section("Acceptance criteria", "- [ ] checked — verify with `" + self.prefix + self.a + "`")
                (tasks / f"{tid}-test.md").write_text(b.render())
            before = {p: p.read_bytes() for p in tasks.iterdir()}
            self.assertNotIn("T-0001", q.requests(project, "queue"))
            opened = q.requests(project, "open")
            self.assertEqual(set(opened), {f"T-{i:04d}" for i in range(1, 6)})
            self.assertEqual(self.plan(opened)[0]["unique"], 1)
            self.assertEqual(before, {p: p.read_bytes() for p in tasks.iterdir()})

    def test_child_checks_exclude_inherited_only_briefs_before_discovery(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp)
            tasks = project / "tasks"
            tasks.mkdir()
            first, second = [q.c.Brief.new(f"T-{i:04}", "private title", "FIX", "S") for i in (1, 2)]
            for item, outcome in ((first, self.a), (second, self.b)):
                item.meta.update(parent="T-0020")
                item.add_ac("the parent's check 1 still passes", self.prefix + self.a)
                item.add_ac("private work", self.prefix + outcome)
                (tasks / f"{item.id}-test.md").write_text(item.render())
            self.assertEqual(set(q.requests(project, "open")), {first.id, second.id})
            marker = project / "run.require-proof"
            with self.assertRaisesRegex(ValueError, "run.require-proof"):
                q.requests(project, "open", child_gaps={})
            marker.symlink_to(tasks / f"{first.id}-test.md")
            with self.assertRaisesRegex(ValueError, "run.require-proof"):
                q.requests(project, "open", child_gaps={})
            marker.unlink()
            marker.touch()
            gaps = {}
            with mock.patch.object(q.c.Brief, "parse", wraps=q.c.Brief.parse) as parse:
                commands = q.requests(project, "open", child_gaps=gaps)
            self.assertEqual(parse.call_count, 2)
            self.assertEqual(gaps, {first.id: [first.id]})
            self.assertEqual(set(commands), {second.id})
            self.assertEqual(self.plan(commands)[1], ["test_x.Real"])
            self.assertEqual(set(q.requests(project, "open")), {first.id, second.id})
            self.assertEqual(q.requests(project, "open", [first.id], child_gaps={}), {})

            def disappear(*args, **kwargs):
                marker.unlink()
                return ""

            with mock.patch.object(q.c, "split_outcome_gap", side_effect=disappear), self.assertRaisesRegex(
                    ValueError, "run.require-proof"):
                q.requests(project, "open", [first.id], child_gaps={})

    def test_missing_child_check_excludes_the_whole_batch_and_require_all_refuses_a_partial_run(self):
        import io
        from contextlib import redirect_stdout, redirect_stderr

        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp)
            (project / "run.require-proof").touch()
            tasks = project / "tasks"
            tasks.mkdir()
            host, child, peer = [q.c.Brief.new(f"T-{i:04}", "private title", "FIX", "S") for i in range(1, 4)]
            host.meta.update(batch=[child.id])
            child.meta.update(batched_in=host.id, parent="T-0020")
            host.add_ac("private goal", self.prefix + self.c)
            child.add_ac("the parent's check 1 still passes", self.prefix + self.b)
            peer.add_ac("independent goal", self.prefix + self.a)
            for item in (host, child, peer):
                (tasks / f"{item.id}-test.md").write_text(item.render())
            # API callers may want the gaps alone. Every member is still required.
            gaps = {}
            self.assertEqual(q.requests(project, "batch-groups", [host.id], child_gaps=gaps), {})
            self.assertEqual(gaps, {host.id: [child.id]})
            child.add_ac("prove this child changed", self.prefix + self.a)
            child_file = tasks / f"{child.id}-test.md"
            before = child_file.read_text()
            child_file.write_text(child.render())
            gaps.clear()
            self.assertIn(host.id, q.requests(project, "batch-groups", [host.id], child_gaps=gaps))
            self.assertEqual(gaps, {})
            child_file.write_text(before)
            gaps, origins = {}, {}
            self.assertEqual(q.requests(project, "batch-groups", [host.id], origins=origins, child_gaps=gaps), {})
            self.assertEqual(gaps, {host.id: [child.id]})
            self.assertEqual([o["task"] for o in origins[host.id]], [host.id, child.id])
            output = io.StringIO()
            with (mock.patch.object(q.sys, "argv", ["checks", tmp, "--scope", "open", "--require-child-check",
                                                    "--require-all", "--batch-methods", "10", "--run"]),
                  mock.patch.object(q, "discover", side_effect=self.plan),
                  mock.patch.object(q, "check"), mock.patch.object(q.subprocess, "run") as launch,
                  redirect_stdout(output), redirect_stderr(io.StringIO()), self.assertRaises(SystemExit)):
                q.main()
            launch.assert_not_called()
            report = json.loads(output.getvalue())
            self.assertEqual(report["missing_child_checks"], {child.id: [child.id]})
            self.assertEqual(set(report["batch"]["tasks"]), {host.id, peer.id})
            self.assertNotIn("private", output.getvalue())

    def test_batch_groups_pack_all_checks_once_and_expose_empty_members(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp)
            tasks = project / "tasks"
            tasks.mkdir()
            host, a, b, closed = [q.c.Brief.new(f"T-{i:04}", "private title", "FIX", "S") for i in range(4)]
            host.meta.update(batch=[a.id, b.id, closed.id], lane="reserved")
            for item in (a, b, closed):
                item.meta["batched_in"] = host.id
            b.meta["status"], closed.meta["status"] = "blocked", "done"
            for item in (host, a):
                item.add_ac("private goal", self.prefix + self.a)
            for item in (host, a, b, closed):
                (tasks / f"{item.id}-test.md").write_text(item.render())
            origins = {}
            with mock.patch.object(q.c.Brief, "parse", wraps=q.c.Brief.parse) as parse:
                commands = q.requests(project, "batch-groups", [host.id], origins=origins)
            self.assertEqual(parse.call_count, 4)
            self.assertEqual(origins, {host.id: [dict(task=host.id, criterion=1), dict(task=a.id, criterion=1),
                                                 dict(task=b.id, criterion=None)]})
            report, selectors = self.plan(commands)
            self.assertEqual((report["unique"], report["matches"]), (1, 2))
            self.assertEqual(report["tasks"][host.id][-1], dict(status="unsupported"))
            self.assertEqual(q.whole_briefs(report, selectors, 10), [])
            self.assertNotIn("private", json.dumps([origins, report]))
            b.add_ac("private goal", self.prefix + self.b)
            (tasks / f"{b.id}-test.md").write_text(b.render())
            report, selectors = self.plan(q.requests(project, "batch-groups"))
            self.assertEqual(q.whole_briefs(report, selectors, 1), [])
            self.assertEqual(q.whole_briefs(report, selectors, 2), ["test_x.Real"])
            self.assertEqual(report["batch"]["tasks"], [host.id])

    def test_batch_groups_reject_wrong_owner_partial_snapshots_and_member_selection(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp)
            tasks = project / "tasks"
            tasks.mkdir()
            host, member = [q.c.Brief.new(f"T-{i:04}", "title", "FIX", "S") for i in range(2)]
            host.meta["batch"] = [member.id]
            (tasks / f"{host.id}-test.md").write_text(host.render())
            with self.assertRaises(ValueError):
                q.requests(project, "batch-groups")
            path = tasks / f"{member.id}-test.md"
            member.meta["batched_in"] = "T-8888"
            path.write_text(member.render())
            with self.assertRaises(ValueError):
                q.requests(project, "batch-groups")
            member.meta["batched_in"] = host.id
            path.write_text(member.render())
            with self.assertRaises(ValueError):
                q.requests(project, "batch-groups", [member.id])

    def test_coverage_never_counts_empty_partial_or_unsupported_checks_as_full(self):
        saved, _ = self.plan({"T-0001": [self.prefix + self.a, None], "T-0002": [],
                              "T-0003": [self.prefix + "test_missing"], "T-0004": [None]})
        self.assertEqual(saved["coverage"], {"all_named": 0, "some_named": 1, "none_named": 2, "empty": 1})

    def test_cli_runs_only_the_discovered_ids_and_propagates_failure(self):
        import io
        import sys
        from contextlib import redirect_stdout
        with mock.patch.object(q, "requests", return_value={}), \
                mock.patch.object(q, "discover", return_value=({"diagnostic": True}, [self.a])), \
                mock.patch.object(q.subprocess, "run") as launch, redirect_stdout(io.StringIO()):
            launch.return_value.returncode = 1
            with mock.patch.object(sys, "argv", ["checks", "/snapshot"]):
                self.assertEqual(q.main(), 0)
                launch.assert_not_called()
            with mock.patch.object(sys, "argv", ["checks", "/snapshot", "--run", "-j", "1"]):
                self.assertEqual(q.main(), 1)
                launch.assert_called_once_with(
                    [sys.executable, "plugin/tests/run.py", "-j", "1", "--deadline", "5400", self.a],
                    cwd=q.ROOT, stdout=sys.stderr)

    def test_diagnostic_scans_whole_named_modules_then_rechecks_only_requested_methods(self):
        seen = []

        def discover(patterns, filters, *, parts, names=(), hit=None):
            seen.append(list(names))
            if hit is None:
                # A discovery filtered to test_a would make a partial class look complete.
                parts["test_x.Real"] = [self.a, self.b]
                parts["test_y.Real"] = [self.c]
            else:
                parts["test_x.Real"] = [self.a]
                parts["test_y.Real"] = [self.c]
                hit.update(names)

        with (mock.patch.object(q.run, "classes", side_effect=discover),
              mock.patch.object(q.run, "_imported_classes", return_value={"test_stub": ["test_y.Real."]})):
            report, args = q.discover({"T-1": [self.prefix + self.a, self.prefix + "test_x -k test_a",
                                               self.prefix + "test_stub", "unsupported test_unknown"]})
        self.assertEqual(seen, [["test_stub", "test_x"], [self.a, "test_y.Real"]])
        self.assertEqual(args, [self.a, "test_y.Real"])
        self.assertEqual((report["matches"], report["unique"]), (3, 2))
        self.assertEqual(report["coverage"]["some_named"], 1)

    def test_unsupported_checks_need_no_test_imports(self):
        with mock.patch.object(q.run, "classes") as walk:
            report, args = q.discover({"T-1": [None, "unsupported test_x"], "T-2": []})
        walk.assert_not_called()
        self.assertEqual(args, [])
        self.assertEqual(report["coverage"]["empty"], 1)
        self.assertEqual(report["coverage"]["none_named"], 1)

    def test_skips_refuse_discovery(self):
        with mock.patch.dict(os.environ, FOREMAN_SKIP_TESTS="test_x"), mock.patch.object(q.run, "classes") as walk:
            with self.assertRaises(ValueError):
                q.discover({})
            walk.assert_not_called()

    def test_only_requested_open_briefs_are_parsed_once_and_cannot_escape_scope(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            tasks = root / "tasks"
            tasks.mkdir()
            for n in range(1, 6):
                tid = f"T-{n:04d}"
                b = q.c.Brief.new(tid, "title", "FIX", "S", status="planned" if n != 3 else "done")
                b.set_section("Acceptance criteria", "- [ ] goal — verify with `" + self.prefix + self.a + "`")
                (tasks / (tid + "-fixture.md")).write_text(b.render())
            with mock.patch.object(q.c.Brief, "parse", wraps=q.c.Brief.parse) as parse:
                subset = q.requests(root, "open", ["T-0002", "T-0001", "T-0001"])
            self.assertEqual(parse.call_count, 2)
            self.assertEqual(set(subset), {"T-0001", "T-0002"})
            self.assertEqual(self.plan(subset)[1], [self.a])
            for value in ("T-0003", "T-0008", "T-000?", "../T-0001", "T-1\n"):
                with self.subTest(value=value), self.assertRaises(ValueError):
                    q.requests(root, "open", ["T-0001", value])
            (root / "INBOX.md").write_text("- T-0001 one\n")
            with self.assertRaises(ValueError):
                q.requests(root, "inbox", ["T-0002"])
            (tasks / "T-0001-fixture.md").write_text((tasks / "T-0004-fixture.md").read_text())
            with self.assertRaises(ValueError):
                q.requests(root, "open", ["T-0001"])

    def test_explicit_complete_selection_rejects_unresolved_rows_before_running_any_test(self):
        import io
        import sys
        from contextlib import redirect_stdout, redirect_stderr
        incomplete, _ = self.plan({"T-0001": [self.prefix + self.a, self.prefix + "test_absent"]})
        with mock.patch.object(q, "requests", return_value={}) as selected, \
                mock.patch.object(q, "discover", return_value=(incomplete, [self.a])), \
                mock.patch.object(q.subprocess, "run") as launch, redirect_stdout(io.StringIO()), \
                redirect_stderr(io.StringIO()) as errors, mock.patch.object(sys, "argv", [
                    "checks", "/snapshot", "--scope", "open", "--task", "T-0001", "--require-all", "--run"]):
            with self.assertRaises(SystemExit):
                q.main()
            selected.assert_called_once_with(Path("/snapshot"), "open", ["T-0001"])
            self.assertIn("T-0001", errors.getvalue())
            launch.assert_not_called()

    @staticmethod
    def failed(*names):
        classes = len({tuple(x.split(".")[:2]) for x in names})
        said = ", ".join(names[:5]) + (f", +{len(names)-5} more" if len(names) > 5 else "")
        return "".join(f"  failed class: {n}\n" for n in names) + (
            f"\nRan 25 tests in 4.1s (9 jobs, 2 at a time; slowest: Real 1s)\n\nFAILED ({classes} classes: {said})\n")

    def test_retry_intersects_whole_classes_and_split_failures_with_prior_filters(self):
        # A failing class with a narrowly requested method must stay narrow in the retry.
        report, selectors = self.plan({"T-1": [self.prefix + "test_x -k test_a", self.prefix + "test_y"],
                                       "T-2": [self.prefix + self.a], "T-3": [self.prefix + "test_y"]})
        retry = q.retry_selection(report, selectors, ["test_x.Real"])
        self.assertEqual([self.a], retry)
        self.assertEqual(report["unique"], 2)
        self.assertEqual(report["retry"], {"tasks": ["T-1", "T-2"], "ids": [self.a], "unique": 1, "matches": 2})
        full, selectors = self.plan({"T-1": [self.prefix + "test_x test_y"]})
        self.assertEqual(q.retry_selection(full, selectors, [self.b]), [self.b])
        self.assertEqual(q.retry_selection(full, selectors, [self.b, self.a]), [self.a, self.b])
        for misses in (["test_y.Real", "test_absent.Test"], [self.b], ["test_x.Other.test_bad"]):
            with self.assertRaises(ValueError):
                q.retry_selection(report, retry, misses)

    def test_only_one_complete_runner_log_with_exact_failure_summary_can_narrow_a_run(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "result"
            good = self.failed(self.a, self.b)
            path.write_text("Ran 2 tests in 0.123s\nFAILED (failures=1)\n" + good)
            self.assertEqual(q.failed_jobs(path), [self.a, self.b])
            six = [f"test_mod.C{i}" for i in range(6)]
            path.write_text(self.failed(*six))
            self.assertEqual(q.failed_jobs(path), six)
            link = path.with_suffix(".link")
            link.symlink_to(path)
            fifo = Path(tmp) / "pipe"
            os.mkfifo(fifo)
            for bad in (link, fifo, Path(tmp), path.with_suffix(".missing")):
                with self.assertRaises(ValueError):
                    q.failed_jobs(bad)
            for bad in ("", good + good, good + "not run (deadline): 1\n", good + "  not run class: test_x.Real\n",
                        good.replace("1 classes", "2 classes"), good.replace(self.a, self.c, 1),
                        good.split("FAILED")[0], self.failed(self.a, self.a), self.failed("test_x"),
                        self.failed("test_x.Real;whoami"), self.failed("test_x.Real", self.b),
                        "x" * 100000 + "\n" + good, "Ran 22 tests in 4.1s (9 jobs, 2 at a time)\nOK\n" + good):
                path.write_text(bad)
                with self.assertRaises(ValueError):
                    q.failed_jobs(path)
            path.write_text(good)
            with mock.patch.object(q, "LOG_LIMIT", 20), self.assertRaises(ValueError):
                q.failed_jobs(path)

    def test_current_split_footer_names_owners_but_retry_preserves_the_exact_methods(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "log"
            jobs = [self.a, self.b] + [f"test_extra.X{i}" for i in range(5)]
            body = self.failed(*jobs).rsplit("FAILED (", 1)[0]
            # run.py collapses split jobs by owner only in the summary, in first-seen order.
            end = "FAILED (6 classes: test_x.Real, test_extra.X0, test_extra.X1, test_extra.X2, test_extra.X3, +1 more)\n"
            path.write_text(body + end)
            self.assertEqual(q.failed_jobs(path), jobs)
            path.write_text(self.failed(self.a, self.b).rsplit("FAILED (", 1)[0] + "FAILED (1 classes: test_x.Real)\n")
            self.assertEqual(q.failed_jobs(path), [self.a, self.b])
            for bad in (end.replace("+1", "+2"), end.replace("test_x.Real", self.a), end.replace("6 classes", "7 classes")):
                path.write_text(body + bad)
                with self.assertRaises(ValueError):
                    q.failed_jobs(path)

    def test_retry_from_an_indexed_record_uses_jobs_never_truncated_detail(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "record.json"
            r = dict(ok=False, n_failed=2, classes_failed=1, n_not_run=0, not_run=[],
                     failed_jobs=[self.a, self.b], failed=[{"class": "test_x.Real"}], failed_truncated=True)
            path.write_text(json.dumps(r))
            jobs = q.failed_jobs(path)
            self.assertEqual(jobs, [self.a, self.b])
            report, selectors = self.plan({"T-1": [self.prefix + "test_x -k test_a"]})
            with self.assertRaises(ValueError):
                q.retry_selection(report, selectors, jobs)
            for override in ({"ok": True}, {"failed_jobs": []}, {"n_failed": 1}, {"classes_failed": True},
                             {"n_not_run": 1}, {"not_run": [self.c]}, {"failed_jobs": [self.a, self.a]},
                             {"failed_jobs": ["test_x.Real", self.a]}, {"failed_jobs": [self.a, "--help"]},
                             {"failed": [{"class": "test_other.Unrelated"}]}):
                path.write_text(json.dumps({**r, **override}))
                with self.assertRaises(ValueError):
                    q.failed_jobs(path)
            for invalid in (json.dumps(r) + json.dumps(r), '{"ok":false,' + json.dumps(r)[1:]):
                path.write_text(invalid)
                with self.assertRaises(ValueError):
                    q.failed_jobs(path)

    def test_partial_index_identifies_affected_briefs_and_keeps_the_current_filter(self):
        import io
        import sys
        from contextlib import redirect_stdout, redirect_stderr
        rec = dict(ok=True, partial=True, n_partial=1, partial_jobs=["test_x.Real"], n_failed=0,
                   n_not_run=0, not_run=[], n_admission_stop=0, ran=10)
        with tempfile.TemporaryDirectory() as tmp, mock.patch.object(q, "requests", return_value={}), \
                mock.patch.object(q, "check") as confirm, mock.patch.object(q.subprocess, "run") as launch, \
                redirect_stderr(io.StringIO()):
            path = Path(tmp) / "result.json"
            path.write_text(json.dumps(rec))
            args = ["checks", tmp, "--partial-record", str(path), "--require-all", "--run"]
            requests = {"T-1": [self.prefix + "test_x -k test_a"], "T-2": [self.prefix + "test_y"]}
            launch.return_value.returncode = 0
            out = io.StringIO()
            with mock.patch.object(q, "discover", return_value=self.plan(requests)), \
                    mock.patch.object(sys, "argv", args), redirect_stdout(out):
                self.assertEqual(q.main(), 0)
                confirm.assert_called_once_with([self.a], {self.a})
                self.assertEqual(launch.call_args.args[0][6:], [self.a])
            info = json.loads(out.getvalue())
            self.assertEqual(info["partial_retry"]["tasks"], ["T-1"])
            self.assertTrue(info["diagnostic"])
            launch.reset_mock()
            for extra in (["--new-only", "--compare-plan", str(path)], ["--failed-log", str(path)],
                          ["--batch-methods", "10"], []):
                bad = {**requests, "T-3": []} if not extra else requests
                with mock.patch.object(q, "discover", return_value=self.plan(bad)), \
                        mock.patch.object(sys, "argv", args + extra), redirect_stdout(io.StringIO()), \
                        self.assertRaises(SystemExit):
                    q.main()
            launch.assert_not_called()

    def test_partial_index_requires_a_finished_run_and_distinct_safe_jobs(self):
        rec = dict(ok=True, partial=True, n_partial=1, partial_jobs=[self.b], n_failed=0,
                   n_not_run=0, not_run=[], n_admission_stop=0, ran=2)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "record"
            path.write_text(json.dumps(rec))
            self.assertEqual(q.partial_jobs(path), [self.b])
            for change in (dict(partial=False), dict(ok=False), dict(n_partial=True), dict(ran=0), dict(n_failed=1),
                           dict(not_run=[self.c]), dict(n_not_run=1), dict(n_admission_stop=True),
                           dict(partial_jobs=[]), dict(partial_jobs=["--help"]), dict(partial_jobs=[self.a, self.b]),
                           dict(n_partial=2, partial_jobs=[self.a, self.a]), dict(n_partial=2, partial_jobs=[self.a, "test_x.Real"])):
                path.write_text(json.dumps({**rec, **change}))
                with self.assertRaises(ValueError):
                    q.partial_jobs(path)
            for raw in ('{"ok":true,' + json.dumps(rec)[1:], 'OK (skipped=1)', '[]'):
                path.write_text(raw)
                with self.assertRaises(ValueError):
                    q.partial_jobs(path)

    def test_failed_log_preserves_strict_coverage_and_rechecks_exact_runner_ids(self):
        import io
        import sys
        from contextlib import redirect_stdout, redirect_stderr
        with tempfile.TemporaryDirectory() as tmp, mock.patch.object(q, "requests", return_value={}), \
                mock.patch.object(q, "check") as confirm, mock.patch.object(q.subprocess, "run") as launch, \
                redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            path = Path(tmp) / "log"
            path.write_text(self.failed(self.b))
            for partial in (True, False):
                planned = self.plan({"T-1": [self.prefix + "test_x test_y"] + (["unhandled"] if partial else [])})
                with mock.patch.object(q, "discover", return_value=planned), mock.patch.object(sys, "argv", [
                        "checks", tmp, "--failed-log", str(path), "--require-all", "--run"]):
                    if partial:
                        with self.assertRaises(SystemExit):
                            q.main()
                        launch.assert_not_called()
                    else:
                        launch.return_value.returncode = 0
                        self.assertEqual(q.main(), 0)
                        confirm.assert_called_with([self.b], {self.b})
                        self.assertEqual(launch.call_args.args[0][6:], [self.b])

    def test_compare_tracks_per_task_changes_even_when_union_is_unchanged(self):
        old, _ = self.plan({"T-1": [self.prefix + self.a], "T-2": [self.prefix + self.b], "T-3": ["unhandled"]})
        new, _ = self.plan({"T-1": [self.prefix + self.b], "T-2": [self.prefix + self.a], "T-4": []})
        self.assertEqual(q.compare(new, old["tasks"]), set())
        self.assertEqual(new["drift"], {"added": 0, "removed": 0, "changed_tasks": ["T-1", "T-2"],
                                        "new_tasks": ["T-4"], "dropped_tasks": ["T-3"]})

    def test_new_only_does_not_expand_a_class_or_execute_an_old_selector(self):
        import io
        import sys
        from contextlib import redirect_stdout
        old, _ = self.plan({"T-1": [self.prefix + self.a], "T-2": [self.prefix + self.c]})
        new = self.plan({"T-1": [self.prefix + "test_x"], "T-2": [self.prefix + self.b]})
        with tempfile.TemporaryDirectory() as tmp, mock.patch.object(q, "requests", return_value={}), \
                mock.patch.object(q, "check") as confirm, mock.patch.object(q.subprocess, "run") as launch, \
                mock.patch.object(q, "discover", return_value=new), redirect_stdout(io.StringIO()) as buf:
            path = Path(tmp) / "old"
            path.write_text(json.dumps(old))
            launch.return_value.returncode = 0
            with mock.patch.object(sys, "argv", ["checks", tmp, "--compare-plan", str(path), "--new-only",
                                                 "--require-all", "--run"]):
                self.assertEqual(q.main(), 0)
            report = json.loads(buf.getvalue())
            self.assertEqual((report["drift"]["added"], report["drift"]["removed"]), (1, 1))
            self.assertEqual(report["new_only"], {"ids": [self.b], "unique": 1, "matches": 2, "tasks": ["T-1", "T-2"]})
            confirm.assert_called_once_with([self.b], {self.b})
            self.assertEqual(launch.call_args.args[0][6:], [self.b])

    def test_batch_cpu_charges_a_class_once_and_defers_untimed_or_unpriced_work(self):
        p = self.prefix
        plan = {"T-1": [p + self.c], "T-2": [p + self.a], "T-3": [p + self.b],
                "T-4": [p + self.a + " --deadline 30"], "T-5": [p + self.a, None]}
        saved, ids = self.plan(plan)
        self.assertEqual(q.whole_briefs(saved, ids, 2, costs={"test_x.Real": 12}, cpu_ms=12), ["test_x.Real"])
        self.assertEqual(saved["batch"]["tasks"], ["T-2", "T-3"])
        self.assertEqual(saved["batch"]["timed"], ["T-4"])
        self.assertEqual(saved["batch"]["cost"], dict(estimated_ms=12, limit_ms=12, unpriced=["T-1"]))
        self.assertEqual(q.whole_briefs(saved, ids, 2, costs={"test_x.Real": 12}, cpu_ms=11), [])
        costs = {"test_y.Real": 130, "test_x.Real": 12}
        self.assertEqual(q.whole_briefs(saved, ids, 1, costs=costs, cpu_ms=150), [self.a])
        self.assertEqual(q.whole_briefs(saved, ids, 2, costs=costs, cpu_ms=150), ["test_x.Real"])

    def test_batch_cpu_reads_only_measured_local_classes_and_rounds_up(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "run.json.classes"
            good = ["bypass", 0.0092, 2, 0, 0]
            for bad in (["cold", 1, 2, 1, 0], ["changed", 2, 1, 0, 1], ["hit", 2, 1, 0, 0],
                        ["bypass", 0, 1, 0, 0], ["forced", True, 1, 0, 0], ["cold", 1, 0, 0, 0]):
                path.write_text(json.dumps({"classes": {"test_x.Real": good, "test_y.Real": bad}}))
                self.assertEqual(q.read_class_costs(path), {"test_x.Real": 10})
            for bad in ('{"classes":{},"classes":{}}', 'null', '{"classes":[]}', '{"classes":{"x":[0]}}'):
                path.write_text(bad)
                with self.assertRaises(ValueError):
                    q.read_class_costs(path)

    def test_batch_cpu_is_explicit_and_never_invents_a_selector_from_history(self):
        import io
        import sys
        from contextlib import redirect_stdout, redirect_stderr
        plan = self.plan({"T-1": [self.prefix + self.a], "T-2": [self.prefix + self.c]})
        with (tempfile.TemporaryDirectory() as tmp, mock.patch.object(q, "requests", return_value={}),
              mock.patch.object(q, "discover", return_value=plan), mock.patch.object(q, "check") as check,
              mock.patch.object(q.subprocess, "run") as start, redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO())):
            costs = Path(tmp) / "profile"
            row = ["bypass", 0.2, 1, 0, 0]
            costs.write_text(json.dumps({"classes": {"test_y.Real": row, "test_unrelated.Other": row}}))
            args = ["checks", tmp, "--run"]
            price = ["--class-costs", str(costs)]
            cap = ["--batch-cpu", "1"]
            methods = ["--batch-methods", "8"]
            for flags in (cap + price, methods + price, methods + cap, methods + price + ["--batch-cpu", "0"]):
                with mock.patch.object(sys, "argv", args + flags), self.assertRaises(SystemExit):
                    q.main()
            start.assert_not_called()
            start.return_value.returncode = 0
            with mock.patch.object(sys, "argv", args + methods + cap + price):
                self.assertEqual(q.main(), 0)
            check.assert_called_once_with(["test_y.Real"], {self.c})
            self.assertEqual(start.call_args.args[0][6:], ["test_y.Real"])

    def test_whole_briefs_share_the_budget_without_borrowing_partial_or_timed_checks(self):
        p = self.prefix
        report, selectors = self.plan({"T-1": [p + self.a, p + self.b], "T-2": [p + self.a],
                                       "T-3": [p + self.a, p + self.a], "T-4": [p + self.a, None],
                                       "T-5": [p + self.a + " --deadline 30"], "T-6": [], "T-7": [p + self.c]})
        self.assertEqual(q.whole_briefs(report, selectors, 1), [self.a])
        got = report["batch"]
        self.assertEqual(got["tasks"], ["T-2", "T-3"])
        self.assertEqual((got["matches"], got["unique"], got["timed"]), (3, 1, ["T-5"]))
        self.assertEqual(got["deferred"], ["T-1", "T-7"])
        self.assertEqual(q.whole_briefs(report, selectors, 3), ["test_x.Real", "test_y.Real"])
        self.assertEqual(report["batch"]["tasks"], ["T-1", "T-2", "T-3", "T-7"])

    def test_newly_covered_includes_all_current_checks_and_free_complete_subsets(self):
        p = self.prefix
        old, _ = self.plan({"T-1": [p + self.a, p + "test_missing"], "T-2": [p + self.c],
                            "T-3": [p + self.b], "T-4": [p + self.b + " --deadline 30"]})
        report, selectors = self.plan({"T-1": [p + self.a, p + self.b], "T-2": [p + self.c],
                                       "T-3": [p + self.b], "T-4": [p + self.b + " --deadline 30"]})
        self.assertEqual(q.whole_briefs(report, selectors, 2, old["tasks"]), ["test_x.Real"])
        self.assertEqual(report["batch"]["tasks"], ["T-1", "T-3"])
        self.assertEqual(report["batch"]["ids"], [self.a, self.b])
        self.assertEqual(q.whole_briefs(report, selectors, 1, old["tasks"]), [])
        self.assertEqual(report["batch"]["deferred"], ["T-1"])
        self.assertEqual(q.whole_briefs(report, selectors, 3, report["tasks"]), [])

    def test_budgeted_launch_checks_current_subset_once_and_refuses_ambiguous_options(self):
        import io
        import sys
        from contextlib import redirect_stderr, redirect_stdout
        plan = self.plan({"T-1": [self.prefix + self.a], "T-2": [self.prefix + self.b, None]})
        argv = ["checks", "/snapshot", "--batch-methods", "1", "--run"]
        with mock.patch.object(q, "requests", return_value={}), mock.patch.object(q, "discover", return_value=plan), \
                mock.patch.object(q, "check") as confirm, mock.patch.object(q.subprocess, "run") as launch, \
                redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            for flags in (["--newly-covered"], ["--new-only"], ["--failed-log", "old"], ["--batch-methods", "0"],
                          ["--require-all"]):
                with mock.patch.object(sys, "argv", argv + flags), self.assertRaises(SystemExit):
                    q.main()
            launch.assert_not_called()
            confirm.reset_mock()
            with mock.patch.object(sys, "argv", argv):
                launch.return_value.returncode = 0
                self.assertEqual(q.main(), 0)
            confirm.assert_called_once_with([self.a], {self.a})
            self.assertEqual(launch.call_args.args[0][6:], [self.a])

    def test_reject_invalid_previous_reports_and_incompatible_subsets(self):
        import io
        import sys
        from contextlib import redirect_stderr
        with tempfile.TemporaryDirectory() as tmp, mock.patch.object(q.subprocess, "run") as launch, redirect_stderr(io.StringIO()):
            path = Path(tmp) / "plan"
            old, _ = self.plan({"T-1": [self.prefix + self.a]})
            for raw in ("[]", "{}", "{", '{"diagnostic":true,"tasks":{"T-1":[],"T-1":[]}}',
                        json.dumps(old).replace(self.a, "test_x.Real;whoami"),
                        json.dumps(old).replace("selected", "completed"), json.dumps(old).replace("T-1", "wrong")):
                path.write_text(raw)
                with self.assertRaises(ValueError):
                    q.read_plan(path)
            path.write_text(json.dumps(old))
            with mock.patch.object(q, "PLAN_LIMIT", 32), self.assertRaises(ValueError):
                q.read_plan(path)
            for extra in ([], ["--compare-plan", str(path), "--failed-log", str(path)]):
                with mock.patch.object(sys, "argv", ["checks", tmp, "--run", "--new-only", *extra]), self.assertRaises(SystemExit):
                    q.main()
            launch.assert_not_called()

    def test_empty_delta_is_not_a_successful_test_run(self):
        import io
        import sys
        from contextlib import redirect_stdout, redirect_stderr
        plan = self.plan({"T-1": [self.prefix + self.a]})
        with tempfile.TemporaryDirectory() as tmp, mock.patch.object(q, "requests", return_value={}), \
                mock.patch.object(q, "discover", return_value=plan), mock.patch.object(q.subprocess, "run") as launch, \
                redirect_stdout(io.StringIO()) as output, redirect_stderr(io.StringIO()):
            path = Path(tmp) / "old"
            path.write_text(json.dumps(plan[0]))
            args = ["checks", tmp, "--compare-plan", str(path), "--new-only", "--require-all"]
            with mock.patch.object(sys, "argv", args):
                self.assertEqual(q.main(), 0)
                self.assertEqual(json.loads(output.getvalue())["new_only"]["unique"], 0)
            with mock.patch.object(sys, "argv", args + ["--run"]), self.assertRaises(SystemExit):
                q.main()
            launch.assert_not_called()
