"""fm task prove --hunks (T-0271): each code hunk of a task's diff is reverted alone and the check run; a hunk whose
removal still passes is unproven — the check doesn't test it."""
import itertools
import json
import os
import shutil
import subprocess
import time
import unittest
from unittest import mock

from helpers import ForemanTestCase, read_text

HERE = os.path.dirname(os.path.abspath(__file__))
BEFORE = "def f():\n    return 1\n\n\nX = 0\n\n\ndef g():\n    return 1\n"
AFTER = "def f():\n    return 2\n\n\nX = 0\n\n\ndef g():\n    return 2\n"
CHECK = "python3 -c 'import calc; assert calc.f() == 2'"  # tests f only


class DeferredProbes(unittest.TestCase):
    def test_class_selection_still_runs_the_pinned_control_and_refuses_survivors(self):
        from types import SimpleNamespace
        from unittest.mock import patch
        from sampo import cli
        root = os.path.dirname(os.path.dirname(HERE))
        cmd = "python3 plugin/tests/run.py test_cli test_extra"
        paths = ["plugin/tests/test_cli.py", "plugin/lib/sampo/core.py"]
        ac = SimpleNamespace(checked=True, text="import check — verify with `python3 plugin/tests/run.py test_cli -k import_only`")
        b = SimpleNamespace(id="T-0001", tier="M", acceptance=lambda: [ac])
        args = SimpleNamespace(timeout=30, json=True, _deferred_proof=(b.id, cmd))
        pinned = ("old", "new", paths)
        seen = []

        def prove(p, b, a, *, snapshot):
            seen.append((a.run, snapshot, a.stop_on_unproven))
            a.hunks_result = dict(total=2, proven=0, not_run=1, unproven=[dict(file="calc.py", at="1", text="x")])

        with patch.object(cli, "_proof_snapshot", return_value=pinned), patch.object(cli, "_code_changed", return_value=True), \
                patch.object(cli, "affected", return_value=(cmd, paths, None)), patch.object(cli, "guard_stored"), \
                patch.object(cli, "task_prove_hunks", side_effect=prove):
            cli._ablate(SimpleNamespace(root=root), b, args)
            self.assertEqual(args.ablation.get("stopped"), "first unproven hunk")
            self.assertEqual(seen, [("python3 plugin/tests/run.py test_cli.VerifyFreshLane", pinned, True)])
            args._deferred_proof = ("T-0002", cmd)
            cli._ablate(SimpleNamespace(root=root), b, args)
            self.assertEqual(seen[-1], (cmd, pinned, True))

    def ablate(self, verdicts, limit=(0, ""), fixture=(HERE, "new"), json=True, started=None, **marks):
        """Run _ablate on a change linked to three modules, one of them edited. Returns the commands it proved with."""
        from types import SimpleNamespace
        from unittest.mock import patch
        from sampo import cli
        cmd = "python3 plugin/tests/run.py test_edited test_extra test_other"
        paths = ["plugin/lib/sampo/core.py", "plugin/tests/test_edited.py"]
        b = SimpleNamespace(id="T-0001", tier="M", acceptance=lambda: [])
        args = SimpleNamespace(timeout=30, json=json, t_start=started, **{k: (b.id, cmd, *v) for k, v in marks.items()})
        results, seen = list(verdicts), []

        def prove(p, b, a, *, snapshot):
            seen.append((a.run, a.deadline))
            verdict = results.pop(0)
            if isinstance(verdict, Exception):
                raise verdict
            a.hunks_result = verdict

        with patch.object(cli, "_proof_snapshot", return_value=("old", fixture[1], paths)), \
                patch.object(cli, "_code_changed", return_value=True), patch.object(cli, "guard_stored"), \
                patch.object(cli, "affected", return_value=(cmd, [*paths, "plugin/tests/test_other.py"], None)), \
                patch.object(cli, "_close_limit", return_value=limit), \
                patch.object(cli, "task_prove_hunks", side_effect=prove):
            cli._ablate(SimpleNamespace(root=fixture[0]), b, args)
        return cmd, seen, args.ablation

    def test_the_edited_tests_prove_the_hunks_of_any_close_before_the_whole_linked_set(self):  # T-14701
        _, seen, res = self.ablate([dict(total=2, proven=2, unproven=[])])
        self.assertEqual([run for run, _ in seen], ["python3 plugin/tests/run.py test_edited"])
        self.assertEqual(res["focused"], ["test_edited"])

    def test_a_hunk_the_edited_tests_miss_goes_to_the_whole_linked_set_with_a_budget_of_its_own(self):  # T-14701
        held = dict(total=2, proven=2, unproven=[])
        missed = dict(total=2, proven=1, unproven=[dict(file="core.py", at="1", text="x")])
        for first in (missed, dict(total=2, proven=1, unproven=[], skipped=["core.py 1: the test run didn't finish"]),
                      dict(total=2, proven=1, unproven=[], not_run=1)):
            cmd, seen, res = self.ablate([dict(first), dict(held)])
            self.assertEqual([run for run, _ in seen], ["python3 plugin/tests/run.py test_edited", cmd])
            self.assertGreater(seen[1][1], seen[0][1])
            self.assertEqual((res["proven"], res["unproven"], res.get("focused")), (2, [], None))
        _, seen, res = self.ablate([dict(missed), dict(missed)])
        self.assertEqual((len(seen), len(res["unproven"])), (2, 1), "what every linked test misses stays unproven")

    def test_driven_close_shares_the_remaining_worker_time_and_reserves_cleanup(self):
        from sampo import cli
        clock = mock.Mock(wraps=time)
        clock.monotonic.return_value = 1400
        clock.time.return_value = 2000
        missed = dict(total=1, proven=0, unproven=[dict(file="core.py", at="1", text="x")])
        with mock.patch.dict(os.environ, FOREMAN_DRIVE_TASK="T-0001", FOREMAN_HARNESS=""), mock.patch.object(cli, "time", clock):
            os.environ.pop("FM_ABLATE_BUDGET", None)
            for limit, end in ((None, 2140), ("40", 2040)):
                if limit:
                    os.environ["FM_ABLATE_BUDGET"] = limit
                _, seen, res = self.ablate([dict(missed), dict(missed)], started=1000)
                self.assertEqual([deadline for _, deadline in seen], [end, end])
                self.assertEqual(res["unproven"], missed["unproven"])
            _, seen, res = self.ablate([], started=850)
            self.assertFalse(seen)
            self.assertIn("baseline unfinished", " ".join(cli._ablation_gaps(res)))
            # The Smith subprocess has its own 900-second timeout. It can keep going
            # after 550 seconds have passed, but cannot get a fresh window on retry.
            with mock.patch.dict(os.environ, FOREMAN_HARNESS="fm-code"):
                os.environ.pop("FM_ABLATE_BUDGET", None)
                _, seen, res = self.ablate([dict(missed), dict(missed)], started=850)
                self.assertEqual([deadline for _, deadline in seen], [2290, 2290])
                self.assertEqual(res["unproven"], missed["unproven"])

    def test_a_linked_set_too_big_for_a_close_is_not_tried_and_the_missed_hunk_is_named(self):  # T-14704
        missed = dict(total=2, proven=1, unproven=[dict(file="core.py", at="1", text="x")])
        _, seen, res = self.ablate([dict(missed)], limit=(None, "22,595 s recorded"))
        self.assertEqual((len(seen), res["unproven"]), (1, missed["unproven"]))

    def test_an_incomplete_supplement_keeps_focused_proof_and_its_refusal(self):
        from sampo import cli
        missed = dict(total=2, proven=1, not_run=1, unproven=[dict(file="core.py", at="2", text="x")])
        for incomplete in (dict(not_run=3, skipped=[]), dict(not_run=0, skipped=["timed out"])):
            with self.subTest(incomplete=incomplete), mock.patch.object(cli, "_linked_callers", return_value=["test_other.Guest"]):
                _, seen, res = self.ablate([dict(missed), dict(total=0, proven=0, unproven=[], **incomplete)],
                                           _deferred_proof=())
                self.assertEqual([row[1] for row in seen], [seen[0][1]] * 2)
                self.assertEqual({k: res.get(k) for k in missed}, missed)
                self.assertNotIn("supplement", res)
                self.assertIn("test_other.Guest", res["supplement_error"])
                self.assertIn("timed out" if incomplete["skipped"] else "3 hunk(s) not run", res["supplement_error"])
                self.assertEqual(res["stopped"], "first unproven hunk")

    def test_a_supplement_cannot_turn_one_flaky_reversal_into_proof(self):
        from sampo import cli
        first = dict(total=2, proven=1, unproven=[dict(file="demo/chart.svg", at="2", text="y")])
        held = dict(total=2, proven=2, unproven=[])
        for second in (first, cli.UsageError("confirmation control failed"),
                       dict(held, total=1, proven=1), dict(held, skipped=["timeout"]), dict(held, not_run=1)):
            with self.subTest(second=second), mock.patch.object(cli, "_linked_callers", return_value=["test_other.Guest"]):
                _, seen, res = self.ablate([dict(first), dict(held), second], _deferred_proof=())
                self.assertEqual(len(seen), 3)
                self.assertEqual(seen[1], seen[2])
                self.assertEqual(seen[0][1], seen[2][1])
                self.assertEqual({k: res[k] for k in first}, first)
                self.assertNotIn("supplement", res)
                self.assertIn("test_other.Guest", res["supplement_error"])

    def test_a_red_supplement_keeps_the_focused_proof_and_refusal(self):  # T-12707
        import contextlib
        import io
        from sampo import cli
        missed = dict(total=3, proven=1, not_run=1, unproven=[dict(file="core.py", at="2", text="x")])
        extra = ["test_other.Guest"]
        for js in (True, False):
            output = io.StringIO()
            with mock.patch.object(cli, "_linked_callers", return_value=extra), contextlib.redirect_stdout(output):
                _, seen, res = self.ablate([dict(missed), cli.UsageError("control failed")],
                                           _deferred_proof=(), json=js)
            self.assertEqual(len(seen), 2)
            self.assertEqual(seen[0][1], seen[1][1])
            self.assertEqual({k: res.get(k) for k in missed}, missed)
            self.assertEqual(res["stopped"], "first unproven hunk")
            self.assertEqual(res["focused"], ["test_edited"])
            self.assertNotIn("supplement", res)
            self.assertIn("test_other.Guest", res["supplement_error"])
            self.assertIn("control failed", res["supplement_error"])
            if js:
                self.assertEqual(output.getvalue(), "")
            else:
                self.assertIn("1/3 hunks proven", output.getvalue())
                self.assertIn(res["supplement_error"], output.getvalue())

    def test_an_oversized_fallback_adds_direct_callers_from_the_pinned_linked_tests_once(self):
        import tempfile
        from pathlib import Path
        from sampo import cli
        missed = dict(total=2, proven=1, unproven=[dict(file="plugin/lib/sampo/core.py",
                      at="@@ -2089,6 +2921,4 @@ def conflict_guest_range(root, b, tip=None):", text="x")])
        held = dict(total=2, proven=2, unproven=[])
        with tempfile.TemporaryDirectory() as root:
            tests = Path(root, "plugin", "tests")
            tests.mkdir(parents=True)
            other = tests / "test_other.py"
            code = ("from sampo import core as c\n"
                    "class Guest(Base):\n    def test_merge(self):\n        c.conflict_guest_range(root, b)\n"
                    "class Other(Base):\n    def test_unrelated(self):\n        handle.conflict_guest_range()\n"
                    "class Mention(Base):\n    def test_something(self):\n        print('conflict_guest_range')\n")
            other.write_text(code)
            (tests / "test_extra.py").write_text(code)  # in the command only
            (tests / "test_edited.py").write_text(code)  # already being run
            (tests / "test_stray.py").write_text(code)  # outside the suite
            subprocess.run(["git", "init", "-q", root], check=True)
            subprocess.run(["git", "-C", root, "add", "plugin"], check=True)
            tree = subprocess.check_output(["git", "-C", root, "write-tree"], text=True).strip()
            other.write_text("class Moved: pass\n")  # live files are never a selector for an older tree
            kwargs = dict(limit=(None, "too large"), fixture=(root, tree))
            for second in (held, missed):
                tries = 2 if second == held else 1
                _, seen, res = self.ablate([dict(missed)] + [dict(second) for _ in range(tries)], **kwargs)
                self.assertEqual([run.split()[2:] for run, _ in seen],
                                 [["test_edited"]] + [["test_edited", "test_other.Guest"]] * tries)
                self.assertEqual(seen[0][1], seen[1][1], "the additional proof shares the original deadline")
                self.assertEqual(res["unproven"], second["unproven"])
                if second == held:
                    self.assertEqual(res["supplement"], ["test_other.Guest"])
                else:
                    self.assertNotIn("supplement", res)
                    self.assertIn("unproven", res["supplement_error"])
                    self.assertIn("plugin/lib/sampo/core.py", res["supplement_error"])
            for first in (dict(missed, skipped=["timeout"]), dict(missed, unproven=[]),
                          dict(missed, unproven=[dict(file="oops.py", at="@@ -2 +3 @@ # comment", text="x")])):
                _, seen, res = self.ablate([first], **kwargs)
                self.assertEqual(len(seen), 1)
                self.assertNotIn("supplement", res)
            self.assertFalse(cli._linked_callers(root, tree, "python3 plugin/tests/run.py test_other",
                                                 [], [], missed["unproven"]))

    def test_asset_supplement_prefers_the_class_reading_the_file_or_copying_its_directory(self):
        from types import SimpleNamespace
        from sampo import cli
        tree = "a" * 40
        cmd = "python3 plugin/tests/run.py test_figures"
        ac = SimpleNamespace(checked=True, text=f"figures — verify with `{cmd}`")
        source = "demo/figures/model-scene-dark.svg"
        paths = ["plugin/tests/test_figures.py"]

        def selected(text):
            blob = subprocess.CompletedProcess([], 0, "blob")
            with mock.patch.object(cli.c, "_git", return_value=blob), mock.patch.object(cli, "_pinned_test", return_value=text):
                return cli._linked_callers(HERE, tree, cmd, paths, [], [{"file": source}],
                                           project=SimpleNamespace(root=HERE), criteria=[ac])

        pre = ('FIGS = os.path.join(REPO, "demo", "figures")\n'
               'class Calendar:\n    def test_day(self): return date.today()\n'
               'class Other:\n    def test_copy(self): shutil.copytree(OTHER, dest)\n')
        self.assertEqual(selected(pre + 'class Check:\n    def copy(self): shutil.copytree(FIGS, target)\n'
                                       '    def test_picture(self): self.copy()\n'), ["test_figures.Check"])
        self.assertEqual(selected(pre + f'class Direct:\n    def test_file(self): open("{source}")\n'),
                         ["test_figures.Direct"])
        self.assertEqual(selected(pre + 'class Noise:\n    def test_a(self): print("demo")\n'), ["test_figures"])

    def test_absent_asset_is_not_a_broken_lookup_and_cannot_add_proof(self):
        from sampo import cli
        target = "a" * 40 + ":gone.svg"
        with mock.patch.object(cli.c, "_git", return_value=subprocess.CompletedProcess([], 128, "")):
            self.assertEqual(cli._witness_git(HERE, "cat-file", "-t", target, deadline=None), "")
            with self.assertRaisesRegex(cli.UsageError, "cat-file"):
                cli._witness_git(HERE, "cat-file", "blob", "b" * 40, deadline=None)
        for rc in (124, 127):
            with mock.patch.object(cli.c, "_git", return_value=subprocess.CompletedProcess([], rc, "")):
                with self.assertRaisesRegex(cli.UsageError, "cat-file"):
                    cli._witness_git(HERE, "cat-file", "-t", target, deadline=None)

    def test_an_empty_success_at_the_lookup_deadline_cannot_supply_a_witness(self):
        from sampo import cli
        for args in (("grep", "symbol"), ("ls-tree", "-lz", "tree"), ("cat-file", "blob", "b" * 40)):
            with self.subTest(args=args), mock.patch.object(cli.time, "time", side_effect=[100, 101]), \
                    mock.patch.object(cli.c, "_git", return_value=subprocess.CompletedProcess([], 0, "")):
                self.assertEqual(cli._witness_git(HERE, *args, deadline=100.25), "")
        for code in (124, 127):
            with self.subTest(code=code), mock.patch.object(cli.time, "time", side_effect=[100, 101]), \
                    mock.patch.object(cli.c, "_git", return_value=subprocess.CompletedProcess([], code, "")):
                with self.assertRaises(cli.UsageError):
                    cli._witness_git(HERE, "grep", "symbol", deadline=100.25)

    def test_no_supplement_is_not_an_expired_retry(self):
        from sampo import cli
        first = dict(total=1, proven=0, unproven=[dict(file="missing.svg", at="1", text="x")])
        for found in ([], ["test_other.C"]):
            clock = mock.Mock(wraps=time)
            clock.time.return_value = 2000

            def search(*args, deadline, **kwargs):
                clock.time.return_value = deadline
                return found

            with self.subTest(found=found), mock.patch.object(cli, "time", clock), \
                    mock.patch.object(cli, "_linked_callers", side_effect=search) as lookup:
                _, seen, res = self.ablate([dict(first)], _deferred_proof=())
                lookup.assert_called_once()
                self.assertEqual(len(seen), 1)
                self.assertEqual(res["unproven"], first["unproven"])
                self.assertNotIn("supplement", res)
                self.assertEqual("supplement_error" in res, bool(found))

    def test_linked_search_cannot_outlive_the_original_deadline(self):
        from sampo import cli
        tree = "a" * 40
        path = "plugin/tests/test_other.py"
        h = dict(file="plugin/lib/sampo/wired.py", at="@@ -1 +1 @@ def close(x):")
        cmd = "python3 plugin/tests/run.py test_other"
        with mock.patch.object(cli.time, "time", return_value=100) as clock, mock.patch.object(cli.c, "_git") as git:
            with self.assertRaisesRegex(cli.UsageError, "budget"):
                cli._linked_callers(HERE, tree, cmd, [path], [], [h], deadline=100)
            git.assert_not_called()

            def search(*args, **kwargs):
                clock.return_value = 101
                return subprocess.CompletedProcess([], 0, tree + ":" + path)

            git.side_effect = search
            with self.assertRaisesRegex(cli.UsageError, "budget"):
                cli._linked_callers(HERE, tree, cmd, [path], [], [h], deadline=100.25)
            self.assertEqual(git.call_count, 1)
            self.assertEqual(git.call_args.kwargs["timeout"], .25)

    def test_companion_lookup_failures_keep_the_original_proof_and_record_the_reason(self):
        from sampo import cli
        tree, path = "a" * 40, "plugin/tests/test_other.py"
        missed = dict(file="plugin/lib/sampo/core.py", at="@@ -1 +1 @@ def close(x):", text="x")
        first = dict(total=2, proven=1, unproven=[missed])
        hits = subprocess.CompletedProcess([], 0, tree + ":" + path)
        header = subprocess.CompletedProcess([], 0, "100644 blob " + "b" * 40 + " 7\t" + path + "\0")
        for prior, rc, reason in (([], 1, ""), ([], 124, "timed out"), ([hits], 124, "ls-tree"),
                                  ([hits, header], 124, "cat-file"), ([hits, header], 128, "cat-file")):
            responses = [*prior, subprocess.CompletedProcess([], rc, "")]
            with self.subTest(prior=len(prior), rc=rc), mock.patch.object(cli.c, "_git", side_effect=responses):
                _, seen, res = self.ablate([dict(first)], fixture=(HERE, tree), _deferred_proof=())
                self.assertEqual(len(seen), 1)
                self.assertEqual({k: res[k] for k in first}, first)
                self.assertNotIn("supplement", res)
                if reason:
                    self.assertIn(reason, res["supplement_error"])
                else:
                    self.assertNotIn("supplement_error", res)

    def test_helpers_outside_plugin_lib_can_be_imported_from_a_search_path(self):
        import ast
        from sampo import cli
        test = ast.parse("def test_one():\n    from helpers import close as f\n    f()").body[0]
        for path in ("helpers.py", "plugin/tests/helpers.py", "support/helpers/__init__.py"):
            self.assertTrue(cli._calls_imported(test, {}, path, "close"), path)
        for path in ("nothelpers.py", "tests/nothelpers/__init__.py", "plugin/lib/sampo/helpers.py"):
            self.assertFalse(cli._calls_imported(test, {}, path, "close"), path)

    def test_a_suffix_import_and_an_indented_method_are_not_direct_callers(self):
        from sampo import cli
        tree, path = "c" * 40, "plugin/tests/test_other.py"
        source = ("import wired\nfrom sampo import wired as w\n"
                  "class Wrong:\n    def test_a(self): wired.close()\n"
                  "class Right:\n    def test_b(self): w.close()\n")
        hits = subprocess.CompletedProcess([], 0, tree + ":" + path)
        with mock.patch.object(cli.c, "_git", return_value=hits), \
                mock.patch.object(cli, "_pinned_test", return_value=source):
            for space, expected in [(" ", ["test_other.Right"]), ("     ", [])]:
                h = dict(file="plugin/lib/sampo/wired.py", at="@@ -1 +1 @@" + space + "def close(x):")
                self.assertEqual(cli._linked_callers(HERE, tree, "python3 plugin/tests/run.py test_other",
                                                     [path], [], [h]), expected)

    def test_a_matching_method_name_on_an_unrelated_receiver_is_not_a_linked_caller(self):
        from sampo import cli
        root, tree = HERE, "d" * 40
        path = "plugin/tests/test_other.py"
        suite = "python3 plugin/tests/run.py test_other"
        h = dict(file="plugin/lib/sampo/wired.py", at="@@ -1 +1 @@ def close(x):")
        source = ("from sampo import wired as w\n"
                  "class Direct:\n    def test_receive(self):\n        w.close(self)\n"
                  "class Local:\n    def test_alias(self):\n        from sampo.wired import close as f\n        f(self)\n"
                  "class Other:\n    def test_no(self):\n        handle.close()\n"
                  "class Shadowed:\n    def test_name(self):\n        w = handle\n        w.close()\n"
                  "class Bare:\n    def test_bare(self):\n        from another import close\n        close()\n")
        hits = subprocess.CompletedProcess([], 0, tree + ":" + path)
        with mock.patch.object(cli.c, "_git", return_value=hits), \
                mock.patch.object(cli, "_pinned_test", return_value=source):
            self.assertEqual(cli._linked_callers(root, tree, suite, [path], [], [h]),
                             ["test_other.Direct", "test_other.Local"])

    def test_a_deferred_or_batch_close_still_stops_at_the_edited_tests(self):  # T-14701
        missed = dict(total=2, proven=1, unproven=[dict(file="core.py", at="1", text="x")])
        for marks in ({"_deferred_proof": ()}, {"_batch_witness": ("new",)}):
            _, seen, res = self.ablate([dict(missed)], **marks)
            self.assertEqual((len(seen), len(res["unproven"])), (1, 1))

    def test_combined_filters_and_deadlines_only_supply_literal_reversal_preferences(self):
        from types import SimpleNamespace
        from sampo import cli, core as c
        suite = c.repo_shape_cmd(["test_lanepilot_fix", "test_run_cache", "test_other"])
        cmd = c.repo_shape_cmd(["test_lanepilot_fix"]) + " -k DriverNames test_run_cache -k Recorder --deadline 850"
        commands = [cmd, cmd, c.repo_shape_cmd(["test_other.Foo"]) + " -j 2 --timeout 90"]
        b = SimpleNamespace(verify_cmds=lambda: list(enumerate(commands)))
        # run.py accepts any of the names and any of the filters, irrespective of argument order.
        self.assertEqual(cli._proof_first(b, suite).split(),
                         ["test_lanepilot_fix:DriverNames", "test_lanepilot_fix:Recorder",
                          "test_run_cache:DriverNames", "test_run_cache:Recorder", "test_other.Foo"])
        for invalid in ("-k", "-p test*py", "--deadline 0", "--deadline", "--deadline 40 foo", "-k 'wild*'",
                        "--timeout 2 && echo text", "--timeout x", "-j 0", "-k A -k --deadline", "--unknown option"):
            commands[:] = [cmd + " " + invalid]
            self.assertEqual(cli._proof_first(b, suite), "", invalid)

    def test_filter_only_acceptance_can_prefer_a_witness_without_selecting_any_module(self):
        from types import SimpleNamespace
        from sampo import cli, core as c
        runner = "python3 plugin/tests/run.py "
        suite = c.repo_shape_cmd(["test_lane_train", "test_accept_check"])
        checks = [runner + "-k lane_merge_flake", runner + "-k check_affected_tail -j 1",
                  runner + "-k lane_merge_flake", runner + "-k bad.*", runner + "-k bad && false"]
        b = SimpleNamespace(verify_cmds=lambda: list(enumerate(checks)))
        self.assertEqual(cli._proof_first(b, suite), ":lane_merge_flake :check_affected_tail")
        self.assertEqual(cli._proof_first(b, suite + " && false"), "")
        checks.append(runner + "test_lane_train.CriterionRetry")
        self.assertEqual(cli._proof_first(b, suite), "test_lane_train.CriterionRetry")
        checks[:] = [runner + "-k a" + str(i) for i in range(18)]
        self.assertEqual(cli._proof_first(b, suite).split(), [f":a{i}" for i in range(16)])

    def test_extended_reversal_preferences_never_evict_existing_priorities(self):
        from types import SimpleNamespace
        from sampo import cli, core as c
        suite = c.repo_shape_cmd(["test_a", "test_b"])
        extended = " ".join("-k Key" + str(i) for i in range(30))
        commands = [suite + " " + extended, c.repo_shape_cmd(["test_b.Foo", "test_a.Bar"])]
        b = SimpleNamespace(verify_cmds=lambda: list(enumerate(commands)))
        priority = cli._proof_first(b, suite).split()
        self.assertEqual(len(priority), 16)
        self.assertEqual(priority[:2], ["test_b.Foo", "test_a.Bar"])
        self.assertTrue(all(x.startswith("test_a:Key") for x in priority[2:]))

    def test_literal_criteria_select_whole_classes_for_each_changed_module_or_keep_them_all(self):
        from types import SimpleNamespace
        from unittest.mock import patch
        from sampo import cli, core as c
        modules = ["test_cli", "test_hunks"]

        def ac(s, checked=True):
            return SimpleNamespace(checked=checked, text=f"check — verify with `python3 plugin/tests/run.py {s}`")

        first = ac("test_hunks -k import_only_module")
        second = ac("test_cli -k import_only")
        root = os.path.dirname(os.path.dirname(HERE))
        selected = ["test_cli.VerifyFreshLane", "test_hunks.Hunks"]
        self.assertEqual(cli._witness_classes(root, modules, [first, ac("test_canary"), second, second]), selected)
        for other in ([], [ac("test_cli -k import_only", False)], [ac("test_cli -k missing_criteria_xyz")],
                      [second, ac("test_cli")], [ac("test_cli -k import_only && true")],
                      [second, ac("test_cli -k import_only -k ignored")]):
            self.assertEqual(cli._witness_classes(root, modules, [first, *other]), modules)
        with patch.object(c, "_test_ids", return_value=()):
            self.assertEqual(cli._witness_classes(root, modules, [first, second]), modules)

    def test_pinned_test_reads_a_spaced_path_from_the_exact_tree_and_refuses_nonregular_files(self):
        import tempfile
        from pathlib import Path
        from sampo import cli
        with tempfile.TemporaryDirectory() as root:
            folder = Path(root, "tests with spaces")
            folder.mkdir()
            source = folder / "test example.py"
            original = "def test_pinned(): pass\n"
            source.write_text(original)
            (folder / "large test.py").write_bytes(b"x" * (512 * 1024 + 1))
            (folder / "test link.py").symlink_to(source.name)
            subprocess.run(["git", "init", "-q", root], check=True)
            subprocess.run(["git", "-C", root, "add", "."], check=True)
            tree = subprocess.check_output(["git", "-C", root, "write-tree"], text=True).strip()
            source.write_text("different checkout contents\n")
            self.assertEqual(cli._pinned_test(root, tree, "tests with spaces/test example.py"), original)
            for name in ("test link.py", "large test.py", "absent test.py"):
                self.assertIsNone(cli._pinned_test(root, tree, "tests with spaces/" + name))
            self.assertIsNone(cli._pinned_test(root, tree, "tests with spaces"))

    def test_asset_retry_uses_only_checked_linked_modules_and_keeps_a_survivor(self):
        import tempfile
        from pathlib import Path
        from types import SimpleNamespace
        from sampo import cli, map as smap
        prefix = "python3 plugin/tests/run.py "
        cmd = prefix + "test_edited test_art test_other test_absent"
        source = "demo/figures/theme.svg"
        paths = ["plugin/tests/test_edited.py", source]
        linked = [f"plugin/tests/{m}.py" for m in cmd.split()[2:]]
        ac = SimpleNamespace(checked=True, text=f"figures — verify with `{cmd}`")
        b = SimpleNamespace(id="T-0001", tier="M", acceptance=lambda: [ac])
        missed = dict(file=source, at="@@ -1 +1 @@", text="SVG")
        seen = []

        def prove(p, brief, a, *, snapshot):
            seen.append((a.run, snapshot, a.deadline))
            a.hunks_result = dict(total=1, proven=0, unproven=[missed])

        with tempfile.TemporaryDirectory() as root:
            tests = Path(root, "plugin", "tests")
            tests.mkdir(parents=True)
            for path in linked[:-1]:
                Path(root, path).write_text("class Check: pass\n")
            Path(root, source).parent.mkdir(parents=True)
            Path(root, source).write_text("<svg/>")
            Path(root, linked[1]).write_text('FIG = join("demo", "figures")\n')
            subprocess.run(["git", "init", "-q", root], check=True)
            subprocess.run(["git", "-C", root, "add", "plugin", "demo"], check=True)
            tree = subprocess.check_output(["git", "-C", root, "write-tree"], text=True).strip()
            for path in linked[2:]:
                Path(root, path).write_text(f"# map-links: {source}\n")  # added later
            subprocess.run(["git", "-C", root, "add", "plugin"], check=True)
            later = subprocess.check_output(["git", "-C", root, "write-tree"], text=True).strip()
            Path(root, linked[1]).write_text("class Moved: pass\n")
            pinned = ("old", tree, paths)
            with mock.patch.object(cli, "_proof_snapshot", return_value=pinned), mock.patch.object(cli, "guard_stored"), \
                    mock.patch.object(cli, "affected", return_value=(cmd, linked, None)), \
                    mock.patch.object(smap, "load", side_effect=AssertionError("read the live map")), \
                    mock.patch.object(cli, "task_prove_hunks", side_effect=prove):
                for checked, declaration, expected in ((True, cmd, ["test_art"]), (False, cmd, []),
                                                        (True, cmd + " && true", []), (True, prefix + "test_other", [])):
                    ac.checked, ac.text = checked, f"figures — verify with `{declaration}`"
                    args = SimpleNamespace(timeout=30, json=True, _deferred_proof=(b.id, cmd))
                    seen.clear()
                    cli._ablate(SimpleNamespace(root=root), b, args)
                    self.assertEqual(args.ablation["unproven"], [missed])
                    self.assertNotIn("supplement", args.ablation)
                    if expected:
                        self.assertIn("test_art", args.ablation["supplement_error"])
                    else:
                        self.assertNotIn("supplement_error", args.ablation)
                    self.assertEqual([s[0] for s in seen], [prefix + "test_edited"] +
                                     ([prefix + "test_edited test_art"] if expected else []))
                    self.assertTrue(all(s[1:] == (pinned, seen[0][2]) for s in seen))
                ac.text = f"figures — verify with `{cmd}`"
                args.json = False
                with mock.patch("builtins.print") as printed:
                    cli._ablate(SimpleNamespace(root=root), b, args)
                self.assertIn("additional linked tests (test_art) failed", str(printed.call_args_list))
                self.assertNotIn("repeated hunk proof", str(printed.call_args_list))
                # Three checked modules linked to this file exceed the cap. Never pick an arbitrary pair.
                self.assertFalse(cli._linked_callers(root, later, cmd, linked, ["test_edited"], [missed],
                                                     project=SimpleNamespace(root=root), criteria=[ac]))

    def test_explicit_asset_check_can_still_leave_a_reversal_unproven(self):
        from types import SimpleNamespace
        from sampo import cli
        prefix = "python3 plugin/tests/run.py "
        cmd = prefix + "test_edited test_readme_figures"
        paths = ["plugin/tests/test_edited.py", "demo/figures/model-scene-dark.svg"]
        linked = [paths[0], "plugin/tests/test_readme_figures.py"]
        ac = SimpleNamespace(checked=True, text=f"figures — verify with `{cmd}`")
        b = SimpleNamespace(id="T-0001", tier="M", acceptance=lambda: [ac])
        args = SimpleNamespace(timeout=30, json=True, run=prefix + "test_readme_figures.Check")
        seen = []

        def prove(p, brief, a, *, snapshot):
            seen.append((a.run, snapshot))
            a.hunks_result = dict(total=1, proven=0, unproven=[dict(file=paths[1], at="@@ -1 +1 @@", text="SVG")])

        pinned = ("old", "new", paths)
        with mock.patch.object(cli, "_proof_snapshot", return_value=pinned), mock.patch.object(cli, "guard_stored"), \
                mock.patch.object(cli, "affected", return_value=(cmd, linked, None)), \
                mock.patch.object(cli, "_close_limit", return_value=(None, "large")), \
                mock.patch.object(cli, "task_prove_hunks", side_effect=prove):
            for deferred in (None, (b.id, cmd)):
                args._deferred_proof = deferred
                cli._ablate(SimpleNamespace(root=os.path.dirname(os.path.dirname(HERE))), b, args)
        self.assertEqual(seen, [(prefix + "test_edited test_readme_figures.Check", pinned)] * 2)
        self.assertEqual(args.ablation["proven"], 0)
        self.assertEqual([h["file"] for h in args.ablation["unproven"]], [paths[1]])

    def test_a_final_test_in_another_checked_linked_module_is_strictly_additive(self):
        # T-10830: the edited tests covered the code. Only a separate check of generated figures noticed stale SVGs.
        from types import SimpleNamespace
        from sampo import cli
        prefix = "python3 plugin/tests/run.py "
        name = "test_readme_figures.Check"
        method = name + ".test_check_passes_when_current_and_names_stale_figures"
        cmd = prefix + "test_edited test_readme_figures"
        paths = ["plugin/tests/test_edited.py", "demo/figures/model-scene-dark.svg"]
        linked = [paths[0], "plugin/tests/test_readme_figures.py"]

        def select(run, checked=True, declared="test_edited test_readme_figures", links=linked, suite=cmd):
            ac = SimpleNamespace(checked=checked, text="figures — verify with `" + prefix + declared + "`")
            return cli._deferred_probes(suite, paths, links, prefix + run, root=os.path.dirname(os.path.dirname(HERE)), criteria=[ac])

        self.assertEqual(select(name, links=linked[1:]), [])
        for run in (name, method):
            self.assertEqual(select(run), ["test_edited", name])
        for wrong in ("test_readme_figures", name + ".test_missing", name + " -k stale", name + " && true",
                      name + " test_edited.Other", "test_readme_figures.Missing"):
            self.assertEqual(select(wrong), ["test_edited"], wrong)
        for kw in (dict(links=linked[:1]), dict(checked=False), dict(suite=prefix + "test_edited"),
                   dict(declared="test_edited"), dict(declared="test_readme_figures -k unrelated"),
                   dict(declared="test_readme_figures && true")):
            self.assertEqual(select(name, **kw), ["test_edited"], kw)

    def test_an_explicit_class_run_can_cover_the_changed_modules_of_a_deferred_suite(self):
        from sampo import cli
        cmd = "python3 plugin/tests/run.py test_a test_b test_extra"
        paths = ["plugin/tests/test_a.py", "plugin/tests/test_b.py"]
        selected = "python3 plugin/tests/run.py test_a.First test_a.Second test_b.Example"
        self.assertEqual(cli._deferred_probes(cmd, paths, paths, selected),
                         ["test_a.First", "test_a.Second", "test_b.Example"])
        for wrong in (selected.split(" test_b")[0], selected + " test_extra.More", selected + " && true",
                      selected + " -k short", selected.replace("test_a.First", "test_a.Thing.method")):
            self.assertEqual(cli._deferred_probes(cmd, paths, paths, wrong), ["test_a", "test_b"])

    def test_literal_methods_widen_to_their_whole_classes_on_deferred_reversals(self):
        from sampo import cli
        root = os.path.dirname(os.path.dirname(HERE))
        cmd = "python3 plugin/tests/run.py test_hunks test_ui test_extra"
        paths = ["plugin/tests/test_hunks.py", "plugin/tests/test_ui.py"]
        run = ("python3 plugin/tests/run.py test_ui.StationHistory.test_live_gauges_without_observation_records_are_not_history "
               "test_hunks.DeferredProbes test_ui.StationHistory.test_warm_and_cold_history_agree_at_both_second_boundaries")
        self.assertEqual(cli._deferred_probes(cmd, paths, paths, run, root=root),
                         ["test_ui.StationHistory", "test_hunks.DeferredProbes"])
        for wrong in (run.replace("test_live_gauges", "test_missing"), run + " -k short", run + " && true",
                      run.replace(" test_hunks.DeferredProbes", ""), run + " test_extra.Other.test_more"):
            self.assertEqual(cli._deferred_probes(cmd, paths, paths, wrong, root=root), ["test_hunks", "test_ui"])
        self.assertEqual(cli._deferred_probes(cmd, paths, paths, run), ["test_hunks", "test_ui"])

    def test_only_changed_whole_linked_modules_of_literal_suite_commands(self):
        from sampo import cli
        paths = ["plugin/tests/test_local.py", "plugin/tests/test_unlinked.py", "plugin/tests/test_partial.py"]
        linked = [paths[0], paths[2], "plugin/tests/test_other.py"]
        cmd = "python3 plugin/tests/run.py test_local test_partial::Case test_other test_unlinked"
        mod = "cd mods/foreman-ui && ~/.local/bin/claude plugin test ."
        for suffix in ("", " && " + mod, " && (" + mod + ") && python3 plugin/tests/run.py test_run.ClosureReuse"):
            self.assertEqual(cli._deferred_probes(cmd + suffix, paths, linked), ["test_local"])
        for other in (cmd + " && echo hi", "echo " + cmd, cmd.replace("test_local", "test_local::Class")):
            self.assertEqual(cli._deferred_probes(other, paths, linked), [])
        self.assertEqual(cli._deferred_probes(cmd, [], linked), [])


class _Case(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.write("calc.py", BEFORE)
        subprocess.run(["git", "-C", self.repo, "add", "-A"], check=True)
        subprocess.run(["git", "-C", self.repo, "commit", "-qm", "calc"], check=True)
        self.tid = json.loads(self.fm("task", "new", "Return 2", "--type", "FIX", "--tier", "S", "--ac", "x :: true",
                                      "--step", "change it", "--json").stdout)["id"]
        self.fm("focus", self.tid)

    def write(self, rel, text):
        with open(os.path.join(self.repo, rel), "w") as f:
            f.write(text)


class _LandingFixture(_Case):
    paired = False

    def setUp(self):
        super().setUp()
        from unittest.mock import patch
        from sampo import core as c, lanes
        git = self.git
        self.original = "a = 0\nb = 1\nc = 2\nd = 3\ne = 4\nf = 5\ng = 6\nh = 7\ni = 8\n"
        self.write("calc.py", self.original)
        if self.paired:
            self.write("rules.py", "x = 0\n")
            git("add", "rules.py")
        git("commit", "-qam", "start")
        parent = git("rev-parse", "HEAD")
        trunk = git("branch", "--show-current")
        branch = "foreman/" + self.tid
        git("checkout", "-qb", branch)
        self.patch = self.original.replace("b = 1", "b = 21  # also used by T-4711").replace("e = 4\n", "")
        self.write("calc.py", self.patch)
        if self.paired:
            self.write("rules.py", "x = 1\n")
        git("commit", "-qam", "fix both")
        git("checkout", "-q", trunk)
        if self.paired:
            self.write("unrelated.py", "before = True\n")
            git("add", "unrelated.py")
            git("commit", "-qm", "independent landing")
        git("merge", "--no-ff", "-qm", f"Merge {self.tid}: both changes", branch)
        self.merge = git("rev-parse", "HEAD")
        path = self.repo + ".lane"
        git("worktree", "add", "-q", path, branch)
        self.later = self.patch.replace("i = 8", "i = 90")
        self.change(self.later)
        self.p = c.find_project(self.repo)
        self.b = c.find_brief(self.p, self.tid)
        self.b.detached = True
        self.start = git("rev-parse", parent + "^{tree}")
        self.b.meta.update(status="verifying", lane=path, lane_branch=branch, base=parent, base_tree=self.start)
        if self.paired:
            tip = git("rev-parse", branch)
            self.b.meta.update(lane_verified=self.merge, accepted_tip=tip, reviewed_tip=tip)
        self.write(os.path.join(self.p.dir, "run.integration-branch"), trunk + "\n")
        self.record = dict(task=self.tid, state="green")
        mock = patch.object(lanes, "_pm_rec", side_effect=lambda p, sha: self.record if sha == self.merge else None)
        mock.start()
        self.addCleanup(mock.stop)
        self.assertEqual(lanes.landing_wait(self.p, self.b), "")

    def git(self, *args):
        return subprocess.check_output(["git", "-C", self.repo, *args], text=True).strip()

    def change(self, content, title="unrelated changes"):
        self.write("calc.py", content)
        self.git("commit", "-qam", title)

    def snapshot(self):
        from sampo import cli
        return cli._proof_snapshot(self.p, self.b)


class ParallelLanding(_LandingFixture):
    paired = True

    def test_keep_both_changes_but_exclude_independent_trunk_edits(self):
        base, tree, paths = self.snapshot()
        self.assertEqual(set(paths), {"rules.py", "calc.py"})
        self.assertEqual(self.git("show", base + ":calc.py"), self.original.replace("i = 8", "i = 90").strip())
        self.assertEqual(self.git("show", base + ":rules.py"), "x = 0")
        self.assertEqual(self.git("show", tree + ":rules.py"), "x = 1")
        self.assertEqual(self.git("show", base + ":unrelated.py"), "before = True")
        self.assertEqual(self.git("status", "--porcelain"), "")

    def test_another_writer_recreating_the_companion_forbids_narrowing(self):
        for value in (3, 1):
            self.write("rules.py", f"x = {value}\n")
            self.git("commit", "-qam", "another writer")
            self.assertEqual(self.snapshot()[0], self.start)

    def test_missing_or_nonregular_companion_keeps_the_full_range(self):
        from unittest.mock import patch
        from sampo import core as c
        real = c._git

        def lookup(root, *args, **kwargs):
            if "ls-tree" in args and "rules.py" in args:
                return listing
            return real(root, *args, **kwargs)

        with patch.object(c, "_git", side_effect=lookup):
            for listing in (None, "", "120000 blob " + "a" * 40 + "       4\trules.py\0"):
                with self.subTest(listing=listing):
                    self.assertEqual(self.snapshot()[0], self.start)

    def test_pending_receipt_reviews_and_local_changes_each_keep_the_full_range(self):
        from unittest.mock import patch
        for change in ({"reviewed_tip": ""}, {"accepted_tip": self.merge}, {"lane_verified": ""}, {"status": "active"}):
            with patch.dict(self.b.meta, change):
                self.assertEqual(self.snapshot()[0], self.start)
        with patch.dict(self.record, state="pending"):
            self.assertEqual(self.snapshot()[0], self.start)
        self.write("calc.py", self.later + "z = 12\n")
        self.assertEqual(self.snapshot()[0], self.start)


class VerifiedMerge(_LandingFixture):
    def test_preserves_later_edits_and_still_reverses_both_original_hunks(self):
        base, tree, paths = self.snapshot()
        self.assertEqual(paths, ["calc.py"])
        self.assertEqual(self.git("show", base + ":calc.py"), self.original.replace("i = 8", "i = 90").strip())
        self.assertEqual(self.git("show", tree + ":calc.py"), self.later.strip())
        self.assertEqual(self.git("status", "--porcelain"), "")

    def test_reintroduced_deletion_is_not_proof(self):
        self.change(self.later.replace("f = 5", "e = 4\nf = 5"))
        self.change(self.later)
        self.assertEqual(self.snapshot()[0], self.start)

    def test_duplicate_body_keeps_full_interval(self):
        self.change(self.later + self.later)
        self.assertEqual(self.snapshot()[0], self.start)

    def test_later_ownership_keeps_full_interval(self):
        self.change(self.later.replace("i = 90", "i = 94"), f"also repair {self.tid}")
        # Explicit credits can return the first parent instead of its tree.
        self.assertEqual(self.git("rev-parse", self.snapshot()[0] + "^{tree}"), self.start)

    def test_full_probe_can_cover_a_retained_green_lane_only_while_it_stays_settled(self):
        from unittest.mock import patch
        from sampo import core as c, ledger, train
        self.b.meta.update(status="done", verified="strong")
        head = self.git("rev-parse", "HEAD")
        event = dict(event="close_affected", task=self.tid, prev="b" * 16,
                     data=dict(deferred=ledger.DEFERRED_TO_FULL, linked=["test_calc"]))
        rec = dict(origin="verify", ok=True, whole=True, run_id="d" * 16, ran=1, classes=1, cached=0,
                   joined=0, n_not_run=0, n_failed=0, n_admission_stop=0)

        def freeze():
            return ledger.linked_snapshot(self.p, self.repo, head)

        with patch.object(c, "find_brief", return_value=self.b), patch.object(ledger, "_window", return_value=[event]):
            snap = freeze()
            self.assertIsNotNone(snap)
            self.assertEqual(snap["deferrals"], [self.tid + "/" + event["prev"]])
            with patch.dict(self.b.meta, status="verifying"):
                self.assertIsNone(freeze())
            with patch.dict(self.b.meta, unproven=["meaning"]):
                self.assertIsNone(freeze())
            with patch.object(train, "_commit_pending", return_value=True):
                self.assertIsNone(freeze())
            with patch.dict(self.record, state="red"):
                self.assertIsNone(freeze())
            with patch.object(c, "log_event") as log:
                ledger.record_linked_pass(self.p, self.repo, snap, rec, ["python3 plugin/tests/run.py"])
                self.assertEqual(log.call_count, 1)
                self.write(os.path.join(self.b.meta["lane"], "pending.py"), "pending = True\n")
                self.assertIsNone(freeze())
                ledger.record_linked_pass(self.p, self.repo, snap, rec, ["python3 plugin/tests/run.py"])
                self.assertEqual(log.call_count, 1)
            os.unlink(os.path.join(self.b.meta["lane"], "pending.py"))
            self.git("-C", self.b.meta["lane"], "commit", "-qm", "new tip", "--allow-empty")
            self.assertIsNone(freeze())

    def test_missing_context_keeps_full_interval(self):
        self.change(self.later.replace("c = 2", "c = 11"))
        self.assertEqual(self.snapshot()[0], self.start)

    def test_waiting_wrong_base_wrong_tip_and_pending_edits_keep_full_interval(self):
        from unittest.mock import patch
        from sampo import core as c
        with patch.dict(self.record, state="pending"):
            self.assertEqual(self.snapshot()[0], self.start)
        with patch.dict(self.b.meta, status="active"):
            self.assertEqual(self.snapshot()[0], self.start)
        with patch.dict(self.b.meta, base_tree=self.git("rev-parse", self.merge + "^{tree}")):
            self.assertEqual(self.snapshot()[0], self.b.meta["base_tree"])
        with patch.object(c, "task_touches", return_value=["calc.py"]):
            self.assertEqual(self.snapshot()[0], self.start)
        self.write("calc.py", self.later + "j = 11\n")
        self.assertEqual(self.snapshot()[0], self.start)
        self.git("restore", "calc.py")
        self.git("-C", self.b.meta["lane"], "commit", "-qm", "unmerged", "--allow-empty")
        self.assertEqual(self.snapshot()[0], self.start)


class Hunks(_Case):
    def _late_side_repair(self, *, resolved=False, another_tip=False, deletion=False, adjacent=False, old_edit=False):
        """The recorded parent is on a side branch. Main independently edits the same source before and after."""
        from sampo import core as c

        def git(*args):
            return subprocess.check_output(["git", "-C", self.repo, *args], text=True).strip()

        old = "first = 0\na = 1\nb = 2\nc = 3\nd = 4\ne = 5\nf = 6\ng = 7\nh = 8\nlast = 9\n"
        self.write("calc.py", old)
        git("commit", "-qam", "common")
        trunk = git("branch", "--show-current")
        git("checkout", "-qb", "repair")
        if old_edit:
            self.write("calc.py", old.replace("e = 5", "e = 50"))
            git("commit", "-qam", "earlier work in the same file")
            self.write("calc.py", old)
            git("commit", "-qam", "restore old bytes")
        git("commit", "--allow-empty", "-qm", "prior work on repair branch")
        start = git("rev-parse", "HEAD")
        anchor = "e = 5" if adjacent else "g = 7"
        after = old.replace("c = 3\n", "" if deletion else "c = 13\n").replace(anchor, "extra = 10\n" + anchor)
        self.write("calc.py", after)
        git("commit", "-qam", f"{self.tid} correct both")
        if another_tip:
            git("commit", "--allow-empty", "-qm", "another tip")
        git("checkout", "-q", trunk)
        self.write("calc.py", "prefix = 1\n" + old)
        git("commit", "-qam", "independent changes on main")
        git("merge", "-q", "--no-ff", "--no-commit", "repair")
        if resolved:
            self.write("calc.py", "prefix = 2\n" + after)
            git("add", "calc.py")
        git("commit", "-qm", "integrate independently")
        prefix = "prefix = 2\n" if resolved else "prefix = 1\n"
        current = prefix + after + "post = 1\n"
        self.write("calc.py", current)
        git("commit", "-qam", "subsequent edits")
        p = c.find_project(self.repo)
        b = c.find_brief(p, self.tid)
        b.detached = True
        b.meta.update(base=start, created="2001-01-01T00:00:00Z")
        b.meta.pop("base_tree", None)
        b.set_section("Log", "")
        b.append_log(f"start point recorded late (no focus had kept one): its diff starts at {start[:7]}")
        return p, b, git, start, prefix + old + "post = 1\n", current

    def test_late_side_repair_keeps_both_hunks_and_both_independent_edits(self):
        from sampo import cli
        p, b, git, start, expected, current = self._late_side_repair()
        base, tree, paths = cli._proof_snapshot(p, b)
        self.assertEqual(paths, ["calc.py"])
        self.assertEqual(git("show", base + ":calc.py"), expected.strip())
        self.assertEqual(git("show", tree + ":calc.py"), current.strip())
        self.assertEqual(len(cli._hunks(git("diff", "-U0", base, tree))), 2)
        self.assertEqual(git("status", "--porcelain"), "")
        b.append_log("focused")
        self.assertEqual(cli._proof_snapshot(p, b)[0], start)

    def test_late_side_repair_rejects_merge_only_edits(self):
        from sampo import cli
        p, b, _, start, _, _ = self._late_side_repair(resolved=True)
        self.assertEqual(cli._proof_snapshot(p, b)[0], start)

    def test_late_side_repair_requires_the_actual_second_parent(self):
        from sampo import cli
        p, b, _, start, _, _ = self._late_side_repair(another_tip=True)
        self.assertEqual(cli._proof_snapshot(p, b)[0], start)

    def test_late_side_repair_requires_both_git_origins(self):
        from unittest.mock import patch
        from sampo import cli
        p, b, git, start, expected, _ = self._late_side_repair()
        real = subprocess.run

        def missing_origin(cmd, *args, **kwargs):
            result = real(cmd, *args, **kwargs)
            # The earlier --incremental blame establishes credit. Only the two --porcelain reads prove line origins.
            if "blame" in cmd and "--porcelain" in cmd and ("--first-parent" in cmd) == first_parent:
                self.assertTrue(result.stdout)
                result.stdout = b""
                missing.append(first_parent)
            return result

        for first_parent in (False, True):
            missing = []
            with self.subTest(first_parent=first_parent), patch("subprocess.run", side_effect=missing_origin):
                self.assertEqual(cli._proof_snapshot(p, b)[0], start)
                self.assertEqual(missing, [first_parent])

        base, _, _ = cli._proof_snapshot(p, b)
        self.assertEqual(git("show", base + ":calc.py"), expected.strip())

    def test_late_side_repair_requires_incremental_credit_before_checking_line_origins(self):
        from unittest.mock import patch
        from sampo import cli
        p, b, git, start, expected, _ = self._late_side_repair()
        real, blames = subprocess.run, []

        def missing_credit(cmd, *args, **kwargs):
            result = real(cmd, *args, **kwargs)
            if "blame" in cmd:
                blames.append("--incremental" in cmd)
                if "--incremental" in cmd:
                    self.assertTrue(result.stdout)
                    result.stdout = result.stdout[:0]
            return result

        with patch("subprocess.run", side_effect=missing_credit):
            # An incomplete attribution cannot establish the file set, even for the ordinary base.
            with self.assertRaisesRegex(cli.UsageError, "cannot read the changed files for hunk proof"):
                cli._proof_snapshot(p, b)
        self.assertEqual(blames, [True], "missing credit must stop before either origin probe")
        base, _, _ = cli._proof_snapshot(p, b)
        self.assertNotEqual(base, start)
        self.assertEqual(git("show", base + ":calc.py"), expected.strip())

    def test_late_side_repair_preserves_a_start_that_predates_the_repair(self):
        from sampo import cli
        p, b, _, start, _, _ = self._late_side_repair()
        b.set_section("Log", "")
        b.append_log(f"start point recorded late (no focus had kept one): its diff starts at {start[:7]}",
                     ts="2001-01-01T00:00:01Z")
        self.assertEqual(cli._proof_snapshot(p, b)[0], start)

    def test_late_side_repair_rejects_a_deletion_without_surviving_evidence(self):
        from sampo import cli
        p, b, _, start, _, _ = self._late_side_repair(deletion=True)
        self.assertEqual(cli._proof_snapshot(p, b)[0], start)

    def test_late_side_repair_rejects_deletion_sharing_context_with_an_insertion(self):
        from sampo import cli
        p, b, _, start, _, _ = self._late_side_repair(deletion=True, adjacent=True)
        self.assertEqual(cli._proof_snapshot(p, b)[0], start)

    def test_late_side_repair_rejects_hidden_edits_prior_to_the_credited_parent(self):
        from sampo import cli
        p, b, _, start, _, _ = self._late_side_repair(old_edit=True)
        self.assertEqual(cli._proof_snapshot(p, b)[0], start)

    def test_late_side_repair_refuses_wrong_owner_even_when_the_bytes_match(self):
        from sampo import cli
        p, b, git, start, _, current = self._late_side_repair()
        self.write("calc.py", current.replace("c = 13", "c = 19"))
        git("commit", "-qam", "replace one line")
        self.write("calc.py", current)
        git("commit", "-qam", "someone else restores it")
        self.assertEqual(cli._proof_snapshot(p, b)[0], start)

    def test_late_side_repair_refuses_pending_and_mixed_changes(self):
        from sampo import cli
        p, b, git, start, _, current = self._late_side_repair()
        self.write("calc.py", current + "late = 1\n")
        self.assertEqual(cli._proof_snapshot(p, b)[0], start)
        git("commit", "-qam", f"T-9999 and {self.tid} both responsible")
        self.assertEqual(cli._proof_snapshot(p, b)[0], start)

    def _integrated_repair(self, *, extra=False, side_subject="other work"):
        from sampo import core as c

        def git(*args):
            return subprocess.check_output(["git", "-C", self.repo, *args], text=True).strip()

        old = "a = 1\nb = 2\nc = 3\nd = 4\nX = 0  # T-9910\ne = 5\nf = 6\ng = 7\nh = 8\n"
        self.write("calc.py", old)
        git("commit", "-qam", "start on integration")
        start = git("rev-parse", "HEAD")
        trunk = git("branch", "--show-current")
        git("checkout", "-qb", "early")
        before = old.replace("a = 1", "a = 9")
        self.write("calc.py", before)
        git("commit", "-qam", "before")
        git("checkout", "-q", trunk)
        git("merge", "-q", "--no-ff", "-m", "integrate early", "early")
        after = before.replace("X = 0  # T-9910", "X = 11")
        self.write("calc.py", after)
        git("commit", "-qam", f"{self.tid} correct X")
        p = c.find_project(self.repo)
        b = c.find_brief(p, self.tid)
        b.detached = True  # model the late start without the fixture's real focus log
        b.meta.update(base=start, created="2001-01-01T00:00:00Z")
        b.meta.pop("base_tree", None)
        b.set_section("Log", "")
        b.append_log(f"start point recorded late (no focus had kept one): its diff starts at {start[:7]}")
        git("checkout", "-qb", "other")
        latest = after.replace("h = 8", "h = 10")
        self.write("calc.py", latest)
        git("commit", "-qam", side_subject)
        git("checkout", "-q", trunk)
        git("merge", "-q", "--no-ff", "--no-commit", "other")
        if extra:
            self.write("calc.py", latest.replace("d = 4", "d = 42"))
            git("add", "calc.py")
        git("commit", "-qm", "integrate other")
        return p, b, git, start, before.replace("h = 8", "h = 10"), latest

    def test_integrated_repair_preserves_the_independent_merges_on_both_sides(self):
        from sampo import cli
        p, b, git, start, expected, latest = self._integrated_repair()
        base, tree, paths = cli._proof_snapshot(p, b)
        self.assertEqual(paths, ["calc.py"])
        self.assertEqual(git("show", f"{base}:calc.py"), expected.strip())
        self.assertEqual(git("show", f"{tree}:calc.py"), latest.strip())
        self.assertEqual(git("status", "--porcelain"), "")
        original = b.section("Log")
        b.append_log("focused")
        self.assertEqual(cli._proof_snapshot(p, b)[0], start, "a focus must keep the full interval")
        b.set_section("Log", original)
        self.write("calc.py", latest + "pending = 1\n")
        self.assertEqual(cli._proof_snapshot(p, b)[0], start)
        git("commit", "-qam", "unattributed additional work")
        self.assertEqual(cli._proof_snapshot(p, b)[0], start)

    def test_integrated_repair_refuses_a_merge_with_extra_changes(self):
        from sampo import cli
        p, b, _, start, _, _ = self._integrated_repair(extra=True)
        self.assertEqual(cli._proof_snapshot(p, b)[0], start)

    def test_integrated_repair_refuses_an_independent_branch_naming_the_same_task(self):
        from sampo import cli
        p, b, _, start, _, _ = self._integrated_repair(side_subject=f"{self.tid} and T-2222 follow-up")
        self.assertEqual(cli._proof_snapshot(p, b)[0], start)


    def _late_move(self, note=""):
        """A guard moved across several lines, then both ends of the file changed independently."""
        from sampo import core as c

        def git(*args):
            return subprocess.check_output(["git", "-C", self.repo, *args], text=True).strip()

        guard = "guard = 1" + note + "\n"
        middle = "start = 0\nitem = 2\nother = 3\nend = 4\n"
        head, tail = "old = 2\nhead = 1\n", "tail = 2\nlast = 3\n"
        before, after = head + middle + guard + tail, head + guard + middle + tail
        self.write("calc.py", before)
        git("commit", "-qam", "prior version")
        parent = git("rev-parse", "HEAD")
        self.write("calc.py", after)
        git("commit", "-qam", f"{self.tid} move the guard")

        def current(text):
            return "unrelated = 8\n" + text.replace("old = 2", "old = 3").replace("last = 3", "last = 5")

        self.write("calc.py", current(after))
        git("commit", "-qam", "unrelated work near both ends")
        p = c.find_project(self.repo)
        b = c.find_brief(p, self.tid)
        b.detached = True
        b.set_section("Log", "")  # a real late start has no preceding focus
        b.meta.update(base=parent, created="2001-01-01T00:00:00Z")
        b.meta.pop("base_tree", None)
        b.append_log(f"start point recorded late (no focus had kept one): its diff starts at {parent[:7]}")
        return p, b, git, parent, current(before), current(after)

    def test_late_start_at_exact_parent_keeps_both_halves_of_a_move(self):
        from types import SimpleNamespace
        from sampo import cli
        p, b, git, parent, expected, latest = self._late_move()
        snapshot = cli._proof_snapshot(p, b)
        self.assertEqual(git("show", snapshot[0] + ":calc.py"), expected.strip())
        self.assertEqual(git("show", snapshot[1] + ":calc.py"), latest.strip())
        check = """python3 -c 's=open("calc.py").read(); assert s.count("guard = 1") == 1 and s.index("guard") < s.index("start")'"""
        args = SimpleNamespace(quiet=True, run=check, timeout=30, max=10)
        self.assertEqual(cli.task_prove_hunks(p, b, args, snapshot=snapshot), 0)
        self.assertEqual((args.hunks_result["total"], args.hunks_result["proven"]), (2, 2))
        timing = args.hunks_result["timing"]  # T-14741: the control's seconds and one per reversal run
        self.assertIsNotNone(timing["control_s"])
        self.assertEqual(len(timing["hunks"]), 2)
        self.assertTrue(all(isinstance(s, float) and s >= 0 for _, _, s in timing["hunks"]), timing)
        self.assertEqual(git("status", "--porcelain"), "")
        b.set_section("Log", "")
        self.assertEqual(cli._proof_snapshot(p, b)[0], parent, "a normal active task keeps its entire range")

    def test_late_parent_cannot_borrow_a_reintroduced_move_or_ambiguous_context(self):
        from sampo import cli
        p, b, git, parent, before, latest = self._late_move()
        self.write("calc.py", latest + "head = 1\nguard = 1\nstart = 0\n")
        git("commit", "-qam", "a second matching placement")
        self.assertEqual(cli._proof_snapshot(p, b)[0], parent)
        self.write("calc.py", before)
        git("commit", "-qam", "undo the move")
        self.assertEqual(cli._proof_snapshot(p, b)[0], parent)
        self.write("calc.py", latest)
        git("commit", "-qam", "another owner restores the same bytes")
        self.assertEqual(cli._proof_snapshot(p, b)[0], parent)

    def test_late_parent_rejects_mixed_hunks_and_changed_inputs(self):
        from sampo import cli
        p, b, _, parent, _, _ = self._late_move("  # T-7777 shares this guard")
        self.assertEqual(cli._proof_snapshot(p, b)[0], parent)

    def test_late_parent_cannot_mask_live_or_post_start_work(self):
        from sampo import cli
        p, b, git, parent, _, latest = self._late_move()
        self.write("calc.py", latest + "newer = 6\n")
        self.assertEqual(cli._proof_snapshot(p, b)[0], parent)
        git("commit", "-qam", "post-start work")
        b.set_section("Log", "")
        b.append_log(f"start point recorded late (no focus had kept one): its diff starts at {parent[:7]}",
                     ts="2001-01-01T00:00:01Z")
        self.assertEqual(cli._proof_snapshot(p, b)[0], parent)

    def test_late_parent_requires_unambiguous_unfocused_history(self):
        from sampo import cli, core as c
        p, b, git, parent, _, latest = self._late_move()
        original = b.section("Log")
        for marker in ("focused", "start point recorded late (no focus had kept one): its diff starts at abcdef0"):
            b.set_section("Log", original)
            b.append_log(marker)
            self.assertEqual(cli._proof_snapshot(p, b)[0], parent)
        b.set_section("Log", original)
        with c.close_credit(self.repo, b.id, (git("rev-parse", "HEAD^"),)):
            self.assertEqual(cli._proof_snapshot(p, b)[0], parent, "a manually selected revision is not enough")
        self.write("calc.py", latest + "extra = 9\n")
        git("commit", "-qam", f"{self.tid} and T-9999 share the rest")
        self.assertEqual(cli._proof_snapshot(p, b)[0], parent, "a mixed follow-up may belong to this task")

    def _shared_changes(self, note=""):
        """Like T-5151, a historical repair spans several commits in a file other tasks still edit."""
        from sampo import core as c

        def git(*args):
            return subprocess.check_output(["git", "-C", self.repo, *args], text=True).strip()

        pads = "".join(f"padding_{i} = {i}\n" for i in range(20))
        before = BEFORE.replace("X = 0", pads + "X = 0\n" + pads)
        self.write("calc.py", before)
        git("commit", "-qam", "original functions")
        parent = git("rev-parse", "HEAD")
        first = before.replace("return 1", "return 2" + note, 1)
        self.write("calc.py", first)
        git("commit", "-qam", f"{self.tid} fix f")
        self.write("calc.py", first.replace("X = 0", "X = 7"))
        git("commit", "-qam", "work by another task")
        latest = first.replace("X = 0", "X = 7").replace("return 1", "return 3")
        self.write("calc.py", latest)
        git("commit", "-qam", f"{self.tid} fix g")
        p = c.find_project(self.repo)
        b = c.find_brief(p, self.tid)
        b.meta.update(base=git("rev-parse", "HEAD"), created="2001-01-01T00:00:00Z")
        b.meta.pop("base_tree", None)
        return p, b, git, parent, before.replace("X = 0", "X = 7"), latest

    def test_independent_commits_keep_intervening_work_and_untested_changes_still_fail(self):
        from types import SimpleNamespace
        from sampo import cli
        p, b, git, _, expected, latest = self._shared_changes()
        snapshot = cli._proof_snapshot(p, b)
        self.assertEqual(git("show", f"{snapshot[0]}:calc.py"), expected.strip())
        self.assertEqual(git("show", f"{snapshot[1]}:calc.py"), latest.strip())
        args = SimpleNamespace(quiet=True, run=CHECK, timeout=30, max=10)
        self.assertEqual(cli.task_prove_hunks(p, b, args, snapshot=snapshot), 1)
        proof = args.hunks_result
        self.assertEqual((proof["total"], proof["proven"]), (2, 1))
        self.assertIn("return 3", proof["unproven"][0]["text"])
        self.assertEqual(git("status", "--porcelain"), "")

    def test_mixed_task_hunks_in_a_named_commit_keep_the_whole_range(self):
        from sampo import cli
        p, b, _, parent, _, _ = self._shared_changes("  # T-5152: another panel")
        self.assertEqual(cli._proof_snapshot(p, b)[0], parent)

    def test_rewritten_ambiguous_or_reverted_edits_keep_the_whole_range(self):
        from sampo import cli
        p, b, git, parent, _, latest = self._shared_changes()

        def new_version(value, subject):
            self.write("calc.py", value)
            git("commit", "-qam", subject)
            b.meta["base"] = git("rev-parse", "HEAD")

        self.write("calc.py", latest + "newer = 4\n")
        self.assertEqual(cli._proof_snapshot(p, b)[0], parent, "uncommitted edits")
        git("commit", "-qam", "extra work after focus")
        self.assertEqual(cli._proof_snapshot(p, b)[0], parent, "changes after focus")
        new_version(latest + "def h():\n    return 2\n", "another copy")
        self.assertEqual(cli._proof_snapshot(p, b)[0], parent, "duplicate")
        new_version(latest.replace("return 2", "return 1"), "revert the first repair")
        self.assertEqual(cli._proof_snapshot(p, b)[0], parent, "reversion")
        new_version(latest, "another task adds the same text")
        self.assertEqual(cli._proof_snapshot(p, b)[0], parent, "the same bytes now have another owner")

    def test_overlapping_named_commits_are_not_independent(self):
        from sampo import cli
        p, b, git, parent, _, latest = self._shared_changes()
        self.write("calc.py", latest.replace("return 3", "return 4"))
        git("commit", "-qam", f"{self.tid} change g again")
        b.meta["base"] = git("rev-parse", "HEAD")
        self.assertEqual(cli._proof_snapshot(p, b)[0], parent)

    def test_reverted_side_branch_cannot_supply_a_credited_edit(self):
        from sampo import cli
        p, b, git, parent, _, _ = self._shared_changes()
        branch = git("branch", "--show-current")
        git("checkout", "-qb", "experiment")
        self.write("extra.py", "flag = 3\n")
        git("add", "extra.py")
        git("commit", "-qm", f"{self.tid} add an experiment")
        git("checkout", "-q", branch)
        git("merge", "--no-ff", "-qm", "take the experiment", "experiment")
        git("revert", "--no-edit", "-m", "1", "HEAD")
        b.meta["base"] = git("rev-parse", "HEAD")
        self.assertEqual(cli._proof_snapshot(p, b)[0], parent)

    def test_same_bytes_reintroduced_after_focus_are_not_the_old_change(self):
        from sampo import cli
        p, b, git, parent, _, latest = self._shared_changes()
        self.write("calc.py", latest.replace("return 2", "return 1"))
        git("commit", "-qam", "another task reverts f")
        self.write("calc.py", latest)
        git("commit", "-qam", "another task reintroduces f after focus")
        self.assertEqual(git("rev-parse", "HEAD^{tree}"), git("rev-parse", b.meta["base"] + "^{tree}"))
        self.assertEqual(cli._proof_snapshot(p, b)[0], parent)

    def test_all_files_must_reverse_including_a_new_file_and_a_mode_change(self):
        from sampo import cli
        p, b, git, parent, expected, _ = self._shared_changes()
        self.write("settings.toml", "workers = 4\n")
        git("add", "settings.toml")
        git("commit", "-qm", f"{self.tid} add a setting")
        b.meta["base"] = git("rev-parse", "HEAD")
        base, _, paths = cli._proof_snapshot(p, b)
        self.assertEqual(paths, ["calc.py", "settings.toml"])
        self.assertEqual(git("show", f"{base}:calc.py"), expected.strip())
        self.assertEqual(git("ls-tree", base, "--", "settings.toml"), "")
        os.chmod(os.path.join(self.repo, "calc.py"), 0o755)
        git("commit", "-qam", f"{self.tid} make the program executable")
        b.meta["base"] = git("rev-parse", "HEAD")
        self.assertEqual(cli._proof_snapshot(p, b)[0], parent, "no text hunk can establish mode ownership")

    def test_a_single_early_repair_reintroduced_after_focus_requires_full_proof(self):
        from sampo import cli, core as c

        def git(*args):
            return subprocess.check_output(["git", "-C", self.repo, *args], text=True).strip()

        p = c.find_project(self.repo)
        b = c.find_brief(p, self.tid)
        parent = git("rev-parse", "HEAD")
        repaired = BEFORE + "feature = 4\n"
        self.write("calc.py", repaired)
        git("commit", "-qam", f"{self.tid} add a feature")
        later = "separate = 2\n"
        self.write("calc.py", repaired + later)
        git("commit", "-qam", "separate work before focus")
        b.meta.update(base=git("rev-parse", "HEAD"), created="2001-01-01T00:00:00Z")
        b.meta.pop("base_tree", None)
        self.assertEqual(git("show", cli._proof_snapshot(p, b)[0] + ":calc.py"), (BEFORE + later).strip())
        self.write("calc.py", BEFORE + later)
        git("commit", "-qam", "undo the feature")
        self.write("calc.py", repaired + later)
        git("commit", "-qam", "a different task restores identical lines")
        self.assertEqual(cli._proof_snapshot(p, b)[0], parent)

    def test_late_start_excludes_intervening_edits_without_losing_later_work(self):
        from sampo import cli, core as c

        def git(*args):
            return subprocess.check_output(["git", "-C", self.repo, *args], text=True).strip()

        p = c.find_project(self.repo)
        b = c.find_brief(p, self.tid)
        parent = git("rev-parse", "HEAD")
        insertion = "added = 2\nreturn_value = added\n"
        self.write("calc.py", BEFORE + insertion)
        git("commit", "-qam", f"{self.tid} add a calculation")
        later = "unrelated = 3\n"
        self.write("calc.py", BEFORE + insertion.replace("return_value", later + "return_value"))
        git("commit", "-qam", "add unrelated work")
        start = git("rev-parse", "HEAD")
        b.meta.update(base=start, created="2001-01-01T00:00:00Z")
        b.meta.pop("base_tree", None)
        base, tree, files = cli._proof_snapshot(p, b)
        self.assertEqual(git("show", f"{base}:calc.py"), (BEFORE + later).strip())
        self.assertEqual(files, ["calc.py"])
        self.assertEqual(tree, git("rev-parse", "HEAD^{tree}"))
        self.assertEqual(git("status", "--porcelain"), "")

        self.write("calc.py", BEFORE + insertion + "newer = 4\n")
        self.assertEqual(cli._proof_snapshot(p, b)[0], parent, "uncommitted work needs the full range")
        git("commit", "-qam", "change after focus")
        self.assertEqual(cli._proof_snapshot(p, b)[0], parent, "changes after focus must not disappear")
        for changed in (insertion * 2, insertion.replace("2", "5"), ""):
            with self.subTest(changed=changed):
                self.write("calc.py", BEFORE + later + changed)
                git("commit", "-qam", "intervening edit")
                b.meta["base"] = git("rev-parse", "HEAD")
                self.assertEqual(cli._proof_snapshot(p, b)[0], parent, "ambiguous or lost lines require full proof")

    def test_old_credited_patch_isolated_from_a_later_merge_in_the_same_file(self):
        from types import SimpleNamespace
        from sampo import cli, core as c
        def git(*args):
            return subprocess.check_output(["git", "-C", self.repo, *args], text=True).strip()
        p = c.find_project(self.repo)
        b = c.find_brief(p, self.tid)
        tail = "padding = 0\n" * 10
        self.write("calc.py", BEFORE + tail)
        git("commit", "-qm", "preexisting tail", "--", "calc.py")
        parent = git("rev-parse", "HEAD")
        self.write("calc.py", AFTER + tail)
        git("commit", "-qm", f"early repair ({self.tid})", "--", "calc.py")
        start = git("rev-parse", "HEAD")
        b.meta.update(base=start, created="2001-01-01T00:00:00Z")
        b.meta.pop("base_tree", None)
        later = tail + "def later(): return 3\n"
        self.write("calc.py", AFTER + later)
        git("commit", "-qm", "Merge T-0999: later work", "--", "calc.py")
        self.assertEqual(cli._proof_snapshot(p, b)[0], parent, "historical narrowing needs explicit credit")
        with c.close_credit(self.repo, b.id, (start,)):
            snap = cli._proof_snapshot(p, b)
            self.assertEqual(git("show", f"{snap[0]}:calc.py"), (BEFORE + later).strip())
            args = SimpleNamespace(quiet=True, run=CHECK, timeout=30, max=10)
            self.assertEqual(cli.task_prove_hunks(p, b, args, snapshot=snap), 1)
            self.assertEqual((args.hunks_result["total"], args.hunks_result["proven"]), (2, 1))
            self.assertEqual(git("status", "--porcelain"), "")
            self.write("calc.py", AFTER + later + "edit = 3\n")
            self.assertEqual(cli._proof_snapshot(p, b)[0], parent, "dirty files require the full range")
            self.write("calc.py", AFTER.replace("return 2", "return 3") + later)
            git("commit", "-qam", "Merge T-0998: overlapping work")
            self.assertEqual(cli._proof_snapshot(p, b)[0], parent, "overlap requires the full range")

    def test_credit_before_start_reverses_the_actual_change_and_catches_an_untested_part(self):
        from types import SimpleNamespace
        from sampo import cli, core as c
        p = c.find_project(self.repo)
        b = c.find_brief(p, self.tid)
        parent = c._git(self.repo, "rev-parse", "HEAD").strip()
        self.write("calc.py", AFTER)
        subprocess.run(["git", "-C", self.repo, "commit", "-qm", "early repair", "--", "calc.py"], check=True)
        start = c._git(self.repo, "rev-parse", "HEAD").strip()
        b.meta.update(base=start, created="2001-01-01T00:00:00Z")
        b.meta.pop("base_tree", None)
        with c.close_credit(self.repo, b.id, (start,)):
            snap = cli._proof_snapshot(p, b)
        self.assertEqual(snap[0], parent)
        args = SimpleNamespace(quiet=True, run=CHECK, timeout=30, max=10)
        self.assertEqual(cli.task_prove_hunks(p, b, args, snapshot=snap), 1)
        self.assertEqual((args.hunks_result["total"], args.hunks_result["proven"]), (2, 1))
        self.assertEqual(cli._proof_snapshot(p, b)[0], start, "an unrelated change before focus stays out")

    def test_git_display_settings_cannot_merge_or_hide_an_untested_change(self):
        self.write("calc.py", AFTER)
        self.write(".git/info/attributes", "calc.py diff=display\n")
        git = ["git", "-C", self.repo, "config", "--local"]
        for key, value in (("diff.interHunkContext", "20"), ("diff.display.textconv", "true"),
                           ("diff.noprefix", "true")):
            with self.subTest(key=key):
                subprocess.run([*git, key, value], check=True)
                try:
                    p = self.fm("task", "prove", self.tid, "--hunks", "--run", CHECK, "--json", check=False)
                    proof = json.loads(p.stdout)
                    self.assertEqual((proof["total"], proof["proven"], len(proof["unproven"])), (2, 1, 1))
                    self.assertNotEqual(p.returncode, 0)
                finally:
                    subprocess.run([*git, "--unset", key], check=True)

    def test_the_untested_hunk_is_named(self):
        self.write("calc.py", AFTER)
        self.write("test_calc.py", "import calc\nassert calc.f() == 2\n")  # tests aren't mutated
        p = self.fm("task", "prove", self.tid, "--hunks", "--run", CHECK, "--json", check=False)
        res = json.loads(p.stdout)
        self.assertEqual((res["total"], res["proven"]), (2, 1))
        self.assertEqual([h["file"] for h in res["unproven"]], ["calc.py"])
        self.assertIn("return 2", res["unproven"][0]["text"])
        self.assertIn("def g", read_text(os.path.join(self.repo, "calc.py")))  # the working tree is untouched
        self.assertEqual(read_text(os.path.join(self.repo, "calc.py")), AFTER)
        self.assertNotEqual(p.returncode, 0)

    def test_an_extensionless_hook_is_actually_mutated(self):
        os.makedirs(os.path.join(self.repo, "plugin/hooks"))
        self.write("plugin/hooks/hook", "#!/bin/sh\necho changed\n")
        result = self.fm("task", "prove", self.tid, "--hunks", "--run", "true", "--json", check=False)
        proof = json.loads(result.stdout)
        self.assertEqual([u["file"] for u in proof["unproven"]], ["plugin/hooks/hook"])
        self.assertNotEqual(result.returncode, 0)

    def test_a_config_and_a_build_file_are_checked_even_alongside_a_proven_source_file(self):
        self.write("calc.py", "X = 2\n")
        self.write("Dockerfile", "FROM scratch\n")
        self.write("settings.toml", "workers = 2\n")
        self.write("notes.md", "Explain the setting\n")
        self.write("test_calc.py", "import calc\nassert calc.X == 2\n")
        result = self.fm("task", "prove", self.tid, "--hunks", "--run", "python3 -B test_calc.py",
                         "--json", check=False)
        proof = json.loads(result.stdout)
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertEqual(sorted({h["file"] for h in proof["unproven"]}), ["Dockerfile", "settings.toml"])

    def test_a_failed_launch_or_empty_suite_never_proves_a_hunk(self):
        self.write("calc.py", "X = 2\n")
        for check in ("exit 127", "exit 137", "echo 'Ran 0 tests in 0.1s'"):
            with self.subTest(check=check):
                cmd = f"if ! grep -q 'X = 2' calc.py; then {check}; fi"
                result = self.fm("task", "prove", self.tid, "--hunks", "--run", cmd, "--json", check=False)
                proof = json.loads(result.stdout)
                self.assertNotEqual(result.returncode, 0, result.stdout)
                self.assertEqual((proof["total"], proof["proven"]), (0, 0))
                self.assertTrue(proof["skipped"])

    def test_a_hunk_is_never_put_back_through_a_link(self):
        """T-15131: the change makes a file, or the folder above it, a link that leads out of the scratch worktree."""
        for link, rel in (("calc.py", "calc.py"), ("pkg", "pkg/calc.py")):
            with self.subTest(link=link):
                if os.path.islink(os.path.join(self.repo, "calc.py")):  # the case before failed
                    os.unlink(os.path.join(self.repo, "calc.py"))
                self.write("calc.py", BEFORE)
                os.makedirs(os.path.join(self.repo, "pkg"), exist_ok=True)
                self.write("pkg/calc.py", BEFORE)
                subprocess.run(["git", "-C", self.repo, "add", "-A"], check=True)
                subprocess.run(["git", "-C", self.repo, "commit", "--allow-empty", "-qm", "files"], check=True)
                tid = json.loads(self.fm("task", "new", "Link " + link, "--type", "FIX", "--tier", "S", "--ac", "x :: true",
                                         "--step", "change it", "--json").stdout)["id"]
                outside = os.path.join(self.tmp, "outside-" + link)
                target = outside if link == rel else os.path.join(outside, "calc.py")
                os.makedirs(os.path.dirname(target), exist_ok=True)
                with open(target, "w", encoding="utf-8") as f:
                    f.write(AFTER)
                os.utime(target, (1_000_000_000, 1_000_000_000))
                os.remove(os.path.join(self.repo, rel))
                if link != rel:
                    os.rmdir(os.path.join(self.repo, link))
                os.symlink(outside, os.path.join(self.repo, link))
                p = self.fm("task", "prove", tid, "--hunks", "--run", "true", "--json", check=False)
                self.assertEqual((read_text(target), os.stat(target).st_mtime), (AFTER, 1_000_000_000))
                self.assertTrue(p.returncode and p.stdout, p.stdout + p.stderr)
                proof = json.loads(p.stdout)
                self.assertEqual(proof["proven"], 0, proof)
                self.assertTrue([x for x in proof["skipped"] if x.startswith(rel) and f"({link} is a link)" in x], proof)
                os.unlink(os.path.join(self.repo, link))

    def test_a_mode_only_change_and_an_empty_new_file_cannot_pass_untested(self):
        os.chmod(os.path.join(self.repo, "calc.py"), 0o755)
        self.write("empty.py", "")
        result = self.fm("task", "prove", self.tid, "--hunks", "--run", "true", "--json", check=False)
        self.assertNotEqual(result.returncode, 0, result.stdout)
        proof = json.loads(result.stdout)
        self.assertEqual(proof["proven"], 0)
        self.assertEqual({h["file"] for h in proof["unproven"]}, {"calc.py", "empty.py"})
        cmd = "test -x calc.py && test -e empty.py"
        result = self.fm("task", "prove", self.tid, "--hunks", "--run", cmd, "--json")
        self.assertEqual(json.loads(result.stdout)["proven"], 2)

    def test_deferred_suite_uses_owned_linked_tests_and_still_rejects_a_surviving_hunk(self):
        from types import SimpleNamespace
        from unittest import mock
        from sampo import cli, core as c
        os.makedirs(os.path.join(self.repo, "plugin/tests"))
        self.write("calc.py", AFTER)
        own = "plugin/tests/test_calc.py"
        self.write(own, "import calc\nassert calc.f() == 2\n")
        self.write("plugin/tests/run.py", "import sys, runpy\nsys.path.insert(0, '.')\n"
                   "assert sys.argv[1:] == ['test_calc']\nrunpy.run_path('plugin/tests/test_calc.py')\n")
        p = c.find_project(self.repo)
        b = c.find_brief(p, self.tid)
        args = SimpleNamespace(json=True, timeout=60)
        cmd = "python3 plugin/tests/run.py test_calc test_unrelated"
        linked = [own, "plugin/tests/test_unrelated.py"]
        snapshot = cli._proof_snapshot(p, b)
        snap = (*snapshot[:2], ["calc.py", own])
        with mock.patch.object(c, "run_command", return_value=(0, "")):
            self.assertTrue(cli._shape_run_stands_in(p, b, cmd, "too large", {}, 60, args, linked))
        with mock.patch.object(cli, "affected", return_value=(cmd, linked, set(snap[2]))), \
                mock.patch.object(cli, "_proof_snapshot", return_value=snap):
            cli._ablate(p, b, args)
        self.assertEqual(args.ablation.get("total"), 2, args.ablation)
        self.assertEqual(args.ablation["proven"], 1)
        self.assertEqual(len(args.ablation["unproven"]), 1)
        self.assertEqual(args.ablation["focused"], ["test_calc"])

    def test_two_asset_readers_get_separate_reversals_after_the_first_focused_miss(self):
        from types import SimpleNamespace
        from sampo import cli, core as c
        os.makedirs(os.path.join(self.repo, "plugin/tests"))
        os.makedirs(os.path.join(self.repo, "demo"))
        assets = ["demo/dark.svg", "demo/light.svg"]
        own, art = "plugin/tests/test_edited.py", "plugin/tests/test_art.py"
        self.write(own, "pass\n")
        for path in assets:
            self.write(path, "current")
        self.write(art, "# map-links: demo/dark.svg demo/light.svg\n"
                   "class Dark:\n    def test_dark(self): assert open('demo/dark.svg').read() == 'current'\n"
                   "class Light:\n    def test_light(self): assert open('demo/light.svg').read() == 'current'\n")
        self.write("plugin/tests/run.py", "import sys, runpy\nchecks = runpy.run_path('plugin/tests/test_art.py')\n"
                   "if 'test_art.Dark' in sys.argv: checks['Dark']().test_dark()\n"
                   "if 'test_art.Light' in sys.argv: checks['Light']().test_light()\n")
        p = c.find_project(self.repo)
        b = c.find_brief(p, self.tid)
        b.meta["tier"] = "M"
        cmd = "python3 plugin/tests/run.py test_edited test_art"
        ac = SimpleNamespace(n=1, checked=True, text=f"figures — verify with `{cmd}`")
        snap = (*cli._proof_snapshot(p, b)[:2], [*assets, own])
        args = SimpleNamespace(json=True, timeout=60, _deferred_proof=(b.id, cmd))
        with mock.patch.object(cli, "affected", return_value=(cmd, [own, art], set(snap[2]))), \
                mock.patch.object(cli, "_proof_snapshot", return_value=snap), \
                mock.patch.object(b, "acceptance", return_value=[ac]), \
                mock.patch.object(c, "run_command", wraps=c.run_command) as run:
            cli._ablate(p, b, args)
        self.assertEqual(args.ablation.get("proven"), 2, args.ablation)
        self.assertFalse(args.ablation["unproven"])
        self.assertEqual([r.args[1].split()[2:] for r in run.call_args_list],
                         [["test_edited"]] * 2 + [["test_edited", "test_art.Dark", "test_art.Light"]] * 6)
        self.assertNotEqual(run.call_args_list[2].args[0], run.call_args_list[5].args[0])

    def test_deferred_and_batch_proofs_can_add_a_caller_without_running_the_whole_suite(self):
        from types import SimpleNamespace
        from sampo import cli, core as c
        os.makedirs(os.path.join(self.repo, "plugin/tests"))
        self.write("calc.py", AFTER)
        own = "plugin/tests/test_calc.py"
        self.write(own, "import calc\nassert calc.f() == 2\n")
        self.write("plugin/tests/test_more.py", "import calc\nclass Values:\n    def test_g(self): assert calc.g() == 2\n")
        self.write("plugin/tests/run.py", "import sys, runpy\nsys.path.insert(0, '.')\n"
                   "if sys.argv[1:] not in (['test_calc'], ['test_calc', 'test_more.Values']): sys.exit(127)\n"
                   "runpy.run_path('plugin/tests/test_calc.py')\n"
                   "if len(sys.argv) > 2: runpy.run_path('plugin/tests/test_more.py')['Values']().test_g()\n")
        p = c.find_project(self.repo)
        b = c.find_brief(p, self.tid)
        b.meta["tier"] = "M"
        cmd = "python3 plugin/tests/run.py test_calc test_more test_unrelated"
        linked = [own, "plugin/tests/test_more.py", "plugin/tests/test_unrelated.py"]
        snap = (*cli._proof_snapshot(p, b)[:2], ["calc.py", own])
        for mark, hint in (("_deferred_proof", (b.id, cmd)), ("_batch_witness", (b.id, cmd, snap[1]))):
            args = SimpleNamespace(json=True, timeout=60, **{mark: hint})
            with self.subTest(mark=mark), mock.patch.object(cli, "affected", return_value=(cmd, linked, set(snap[2]))), \
                    mock.patch.object(cli, "_proof_snapshot", return_value=snap), \
                    mock.patch.object(c, "run_command", wraps=c.run_command) as run, mock.patch.object(cli, "_close_limit") as size:
                cli._ablate(p, b, args)
                self.assertEqual(args.ablation.get("proven"), 2, args.ablation)
                self.assertEqual(args.ablation["supplement"], ["test_more.Values"])
                self.assertEqual([r.args[1].split()[2:] for r in run.call_args_list],
                                 [["test_calc"]] * 3 + [["test_calc", "test_more.Values"]] * 6)
                self.assertNotEqual(run.call_args_list[3].args[0], run.call_args_list[6].args[0],
                                    "confirmation gets its own clean checkout and green control")
                self.assertEqual(getattr(args, mark), hint)
                size.assert_not_called()

    def test_automatic_close_stops_after_a_definitive_refusal_but_audit_checks_all(self):
        from types import SimpleNamespace
        from unittest import mock
        from sampo import cli, core as c

        self.write("calc.py", AFTER)
        p = c.find_project(self.repo)
        b = c.find_brief(p, self.tid)
        b.meta["tier"] = "M"
        for explicit in (False, True):
            with self.subTest(explicit=explicit):
                args = SimpleNamespace(json=True, timeout=60, ablate=explicit)
                with mock.patch.object(cli, "affected", return_value=(CHECK, [], [])), \
                        mock.patch.object(c, "run_command", return_value=(0, "ok")) as run:
                    cli._ablate(p, b, args)
                res = args.ablation
                expected = 2 if explicit else 1
                self.assertEqual(run.call_count, 1 + expected, res)  # control and reversals
                self.assertEqual((res["total"], res["proven"], len(res["unproven"])), (expected, 0, expected))
                self.assertEqual(res["not_run"], 2 - expected)
                if not explicit:
                    self.assertIn("first unproven", " ".join(cli._ablation_gaps(res)))

    def test_automatic_close_bounds_each_reversal_and_stops_on_an_incomplete_check(self):
        import time
        from types import SimpleNamespace
        from unittest import mock
        from sampo import cli, core as c

        self.write("calc.py", AFTER)
        p = c.find_project(self.repo)
        b = c.find_brief(p, self.tid)
        b.meta["tier"] = "M"
        for elapsed, timeout, expected, failure in (
            (2, 600, 60, (124, "timed out")),
            (24, 600, 96, (1, "INCOMPLETE (stopped at its deadline)")),
            (1, 17, 17, (124, "timed out")),
        ):
            args = SimpleNamespace(json=True, timeout=timeout)
            clock = mock.Mock(wraps=time)
            clock.monotonic.side_effect = itertools.chain([10], itertools.repeat(10 + elapsed))
            with (self.subTest(seconds=elapsed), mock.patch.object(cli, "time", clock),
                  mock.patch.object(cli, "affected", return_value=(CHECK, [], [])),
                  mock.patch.object(c, "run_command", side_effect=[(0, "OK"), failure, (1, "FAIL")]) as run):
                cli._ablate(p, b, args)
                self.assertEqual(run.call_count, 2, args.ablation)
                self.assertEqual(run.call_args.args[2], expected)
                self.assertEqual((args.ablation["proven"], args.ablation["not_run"]), (0, 1))
                self.assertIn("incomplete", " ".join(cli._ablation_gaps(args.ablation)))
                self.assertEqual(len(args.ablation["skipped"]), 1)

    def test_invalid_ablation_deadlines_never_start_a_control(self):
        from types import SimpleNamespace
        from unittest import mock
        from sampo import cli, core as c
        self.write("calc.py", AFTER)
        p = c.find_project(self.repo)
        b = c.find_brief(p, self.tid)
        for budget in ("inf", "nan", "86401"):
            args = SimpleNamespace(json=True, timeout=60)
            with (self.subTest(budget=budget), mock.patch.dict(os.environ, FM_ABLATE_BUDGET=budget),
                  mock.patch.object(cli, "affected", return_value=(CHECK, [], [])),
                  mock.patch.object(c, "run_command", return_value=(0, "")) as run):
                cli._ablate(p, b, args)
                run.assert_not_called()
                self.assertIn("finite", args.ablation["skipped"])
                self.assertTrue(cli._ablation_gaps(args.ablation))

    def test_expiry_at_the_control_or_during_a_reversal_leaves_every_hunk_due(self):
        from types import SimpleNamespace
        from unittest import mock
        from sampo import cli, core as c
        self.write("calc.py", AFTER)
        p = c.find_project(self.repo)
        b = c.find_brief(p, self.tid)
        snapshot = cli._proof_snapshot(p, b)
        reverse = cli._revert_hunk
        for at_control in (True, False):
            args = SimpleNamespace(quiet=True, run=CHECK, timeout=600, max=10, deadline=160)
            clock = mock.Mock(wraps=time)
            clock.time.return_value = 100

            def control(root, cmd, limit, **kw):
                if at_control:
                    clock.time.return_value = args.deadline
                return 0, ""

            def edit(*a):
                result = reverse(*a)
                clock.time.return_value = args.deadline
                return result

            with (self.subTest(at_control=at_control), mock.patch.object(cli, "time", clock),
                  mock.patch.object(c, "run_command", side_effect=control) as run,
                  mock.patch.object(cli, "_revert_hunk", side_effect=edit) as reverting):
                self.assertEqual(cli.task_prove_hunks(p, b, args, snapshot=snapshot), 1)
                run.assert_called_once()
                self.assertEqual(run.call_args.args[2], 30)
                self.assertEqual(reverting.call_count, 0 if at_control else 1)
                self.assertEqual(args.hunks_result["not_run"], 2)
                self.assertEqual(args.hunks_result["proven"], 0)

    def test_expired_budget_never_starts_the_scratch_baseline(self):
        from types import SimpleNamespace
        from unittest import mock
        from sampo import cli, core as c
        self.write("calc.py", AFTER)
        p = c.find_project(self.repo)
        b = c.find_brief(p, self.tid)
        args = SimpleNamespace(quiet=True, run=CHECK, timeout=600, max=10, deadline=time.time() - 1)
        with mock.patch.object(c, "run_command", return_value=(0, "")) as run:
            self.assertEqual(cli.task_prove_hunks(p, b, args, snapshot=cli._proof_snapshot(p, b)), 1)
        run.assert_not_called()
        self.assertEqual(args.hunks_result["not_run"], 2)

    def test_scratch_baseline_leaves_budget_for_mutations_and_honors_a_shorter_timeout(self):
        from types import SimpleNamespace
        from unittest import mock
        from sampo import cli, core as c
        self.write("calc.py", AFTER)
        p = c.find_project(self.repo)
        b = c.find_brief(p, self.tid)
        snapshot = cli._proof_snapshot(p, b)
        for requested, limit in ((0, 60), (600, 60), (3, 3)):
            with self.subTest(timeout=requested):
                args = SimpleNamespace(quiet=True, run=CHECK, timeout=requested, max=10, deadline=time.time() + 120)
                with mock.patch.object(c, "run_command", return_value=(124, "timed out")) as run:
                    with self.assertRaisesRegex(cli.UsageError, "timed out"):
                        cli.task_prove_hunks(p, b, args, snapshot=snapshot)
                run.assert_called_once()
                timeout = run.call_args.args[2]
                self.assertGreater(timeout, 0)
                self.assertLessEqual(timeout, limit)
                self.assertFalse(hasattr(args, "hunks_result"))

    def test_general_shape_checks_do_not_fill_the_reversal_priority_list(self):
        from types import SimpleNamespace
        from sampo import cli, core as c
        shape = c.repo_shape_classes()
        cmd = c.repo_shape_cmd(["test_calc", "test_docs", "test_left_out"])
        checks = [c.repo_shape_cmd(shape[:7]), c.repo_shape_cmd(shape), c.repo_shape_cmd([*shape, "test_calc.Result"]),
                  c.repo_shape_cmd([shape[0]]) + " -k test_guest", c.repo_shape_cmd([shape[1] + ".test_one"])]
        b = SimpleNamespace(verify_cmds=lambda: list(enumerate(checks)))
        self.assertEqual(cli._proof_first(b, cmd), f"test_calc.Result {shape[0]}:test_guest {shape[1]}.test_one")
        checks[:] = [c.repo_shape_cmd(shape)]
        self.assertEqual(cli._proof_first(b, cmd), "")
        checks[:] = [c.repo_shape_cmd([f"test_calc.Class{i}" for i in range(20)])]
        self.assertEqual(cli._proof_first(b, cmd).split(), [f"test_calc.Class{i}" for i in range(16)])

    def test_only_automatic_reversals_ask_to_run_literal_criteria_first(self):
        from types import SimpleNamespace
        from unittest import mock
        from sampo import cli, core as c
        self.write("calc.py", AFTER)
        p = c.find_project(self.repo)
        b = c.find_brief(p, self.tid)
        snap = cli._proof_snapshot(p, b)
        runner = "python3 plugin/tests/run.py "
        suite = runner + "test_calc test_other test_one"
        checks = [None, suite, runner + "test_calc -k test_guest", runner + "test_other.Check test_one.A.test_b",
                  runner + "test_calc -k test_guest", runner + "test_calc.Bad && echo secret",
                  runner + "test_other.X -k 'wild*'", runner + "test_other." + "X" * 300]
        for automatic, command, expected in (
                (True, suite, "test_calc:test_guest test_other.Check test_one.A.test_b"),
                (False, suite, None), (True, CHECK, None)):
            args = SimpleNamespace(quiet=True, run=command, timeout=10, max=10, stop_on_unproven=automatic)
            with mock.patch.object(b, "verify_cmds", return_value=list(enumerate(checks))), \
                    mock.patch.object(c, "run_command", side_effect=[(0, "OK"), (1, "red"), (1, "red")]) as run:
                self.assertEqual(cli.task_prove_hunks(p, b, args, snapshot=snap), 0)
            self.assertEqual([call.args[1] for call in run.call_args_list], [command] * 3)
            self.assertEqual([(call.kwargs.get("env") or {}).get("FM_RUN_PROOF_FIRST") for call in run.call_args_list],
                             [None, expected, expected])
            self.assertEqual([(call.kwargs.get("env") or {}).get("FM_RUN_PROOF_UNIT") for call in run.call_args_list],
                             [None, "calc.py::f", "calc.py::g"] if expected else [None] * 3)

    def test_killed_classes_prove_no_hunks_even_when_the_runner_exits_one(self):
        from types import SimpleNamespace
        from unittest import mock
        from sampo import cli, core as c
        self.write("calc.py", AFTER)
        p = c.find_project(self.repo)
        b = c.find_brief(p, self.tid)
        snap = cli._proof_snapshot(p, b)
        args = SimpleNamespace(quiet=True, run=CHECK, timeout=10, max=10)
        killed = (1, "run.py: test_calc.Slow still running after 480s: killed (T-1808)\n"
                     "  failed class: test_calc.Slow\nFAILED (1 classes: test_calc.Slow)\n")
        with mock.patch.object(c, "run_command", side_effect=[(0, "OK"), killed, killed]):
            self.assertEqual(cli.task_prove_hunks(p, b, args, snapshot=snap), 1)
        self.assertEqual(args.hunks_result["proven"], 0)
        self.assertEqual(len(args.hunks_result["skipped"]), 2)
        # T-14728: 121 classes failed on one reversal of T-9589, then the run met its time limit: that is noticed
        cut = (143, "run.py: test_calc.Slow still running when the run was ended from outside (SIGTERM): killed (T-4399)\n"
                    "  failed class: test_calc.Calc\nFAILED (1 classes: test_calc.Calc)\n  not run class: test_calc.Slow\n")
        with mock.patch.object(c, "run_command", side_effect=[(0, "OK"), cut, cut]) as run:
            self.assertEqual(cli.task_prove_hunks(p, b, args, snapshot=snap), 0, args.hunks_result)
        self.assertEqual((args.hunks_result["proven"], args.hunks_result["skipped"]), (2, []))
        asked = [(call.kwargs.get("env") or {}).get("FM_RUN_STOP_ON_RED") for call in run.call_args_list]
        self.assertEqual(asked, [None, "1", "1"], "the run on the whole change is never cut short")
        # A killed class can have printed a failure first: the runner names no class as failed, so nothing finished red.
        streamed = (143, "FAIL: test_slow (test_calc.Slow.test_slow)\n"
                         "run.py: test_calc.Slow still running when the run was ended from outside (SIGTERM): killed (T-4399)\n"
                         "  not run class: test_calc.Slow\n")
        with mock.patch.object(c, "run_command", side_effect=[(0, "OK"), streamed, streamed]):
            self.assertEqual(cli.task_prove_hunks(p, b, args, snapshot=snap), 1)
        self.assertEqual((args.hunks_result["proven"], len(args.hunks_result["skipped"])), (0, 2), args.hunks_result)
        with mock.patch.object(c, "run_command", return_value=killed) as run:
            with self.assertRaisesRegex(cli.UsageError, "didn't finish"):
                cli.task_prove_hunks(p, b, args, snapshot=snap)
            run.assert_called_once()

    def test_an_empty_successful_baseline_never_starts_mutations(self):
        from types import SimpleNamespace
        from unittest import mock
        from sampo import cli, core as c
        self.write("calc.py", AFTER)
        p = c.find_project(self.repo)
        b = c.find_brief(p, self.tid)
        args = SimpleNamespace(quiet=True, run=CHECK, timeout=10, max=10)
        with mock.patch.object(c, "run_command", return_value=(0, "Ran 0 tests in 0.001s\nOK")) as run:
            with self.assertRaisesRegex(cli.UsageError, "no tests ran"):
                cli.task_prove_hunks(p, b, args, snapshot=cli._proof_snapshot(p, b))
            run.assert_called_once()

    def test_failed_scratch_restore_does_not_credit_unreached_changes(self):
        from types import SimpleNamespace
        from unittest import mock
        from sampo import cli, core as c
        self.write("calc.py", AFTER)
        p = c.find_project(self.repo)
        args = SimpleNamespace(quiet=True, run=CHECK, timeout=10, max=10)
        git = c._git

        def interrupted(root, *cmd, **kwargs):
            return None if cmd[0] == "read-tree" else git(root, *cmd, **kwargs)

        b = c.find_brief(p, self.tid)
        snap = cli._proof_snapshot(p, b)
        with mock.patch.object(c, "_git", interrupted):
            self.assertEqual(cli.task_prove_hunks(p, b, args, snapshot=snap), 1)
        self.assertEqual((args.hunks_result["proven"], args.hunks_result["not_run"]), (0, 1))
        self.assertEqual(len(args.hunks_result["skipped"]), 1)

    def test_an_unreadable_code_patch_is_not_a_zero_hunk_pass(self):
        self.write("calc.py", "binary\0content")
        result = self.fm("task", "prove", self.tid, "--hunks", "--run", "true", check=False)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("binary", (result.stdout + result.stderr).lower())

    def test_the_scratch_tree_has_the_ignored_env_dirs(self):
        # T-13187: the proof's scratch worktree is a checkout of tracked files, so a check that needs an ignored env dir
        # (.venv, node_modules) failed on the unchanged tree and every M close refused; the dirs are linked in
        with open(os.path.join(self.repo, ".git", "info", "exclude"), "a") as f:
            f.write(".venv/\nnode_modules/\n")
        for d in (".venv", "web/node_modules"):
            os.makedirs(os.path.join(self.repo, d), exist_ok=True)
            self.write(os.path.join(d, "marker"), "x")
        self.write("calc.py", AFTER)
        check = ("python3 -c 'import os, calc; assert os.path.exists(\".venv/marker\") and "
                 "os.path.exists(\"web/node_modules/marker\"); assert calc.f() == 2 and calc.g() == 2'")
        p = self.fm("task", "prove", self.tid, "--hunks", "--run", check, "--json", check=False)
        res = json.loads(p.stdout)
        self.assertEqual((res["total"], res["proven"]), (2, 2), p.stderr)
        self.assertTrue(os.path.exists(os.path.join(self.repo, ".venv", "marker")))  # the real dirs survive the cleanup
        self.assertTrue(os.path.exists(os.path.join(self.repo, "web", "node_modules", "marker")))

    def test_hunk_and_red_proofs_hold_and_release_project_scratch(self):
        import shlex
        self.write("calc.py", AFTER)
        self.write("test_calc.py", "import calc\nassert calc.f() == 2 and calc.g() == 2\n")
        for flag, prefix in ((["--hunks"], "fm-hunks-"), ([], "fm-prove-")):
            record = os.path.join(self.tmp, prefix + "calls")
            probe = ("from pathlib import Path; p = Path.cwd().parent; "
                     f"open({record!r}, 'a').write(str(p) + ' ' + str(Path(str(p)+'.lock').exists()) + chr(10))")
            command = "python3 -c " + shlex.quote(probe) + " && python3 test_calc.py"
            result = self.fm("task", "prove", self.tid, *flag, "--run", command, check=False)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            with open(record) as calls:
                tree, locked = calls.readline().rstrip().rsplit(" ", 1)
            self.assertEqual(os.path.dirname(os.path.dirname(tree)), os.path.join(self.tmp, "scratch"))
            self.assertTrue(os.path.basename(tree).startswith(prefix))
            self.assertEqual(locked, "True")
            self.assertFalse(os.path.exists(tree))
            self.assertFalse(os.path.exists(tree + ".lock"))

    def test_a_check_failing_anyway_proves_nothing(self):
        self.write("calc.py", AFTER)
        p = self.fm("task", "prove", self.tid, "--hunks", "--run", "false", check=False)
        self.assertNotEqual(p.returncode, 0)
        self.assertIn("unchanged tree", p.stderr)

    def test_an_import_only_module_runs_the_classes_it_imports(self):
        # T-14269: plugin/tests/test_canary.py only imports the repo-shape class; run.py test_canary found no test in the
        # scratch tree (the ids are the imported class's own module's), so every close's ablation stopped on the check
        os.makedirs(os.path.join(self.repo, "tests"))
        shutil.copy(os.path.join(HERE, "run.py"), os.path.join(self.repo, "tests", "run.py"))
        self.write("calc.py", AFTER)
        self.write("tests/test_lane.py", "import os, sys, unittest\n"
                   "sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))\n"
                   "import calc\n\n\nclass Lane(unittest.TestCase):\n"
                   "    def test_f(self):\n        self.assertEqual(calc.f(), 2)\n"
                   "    def test_g(self):\n        self.assertEqual(calc.g(), 2)\n")
        self.write("tests/test_canary.py", "import unittest\n\nfrom test_lane import Lane  # noqa: F401\n\n\n"
                   "if __name__ == '__main__':\n    unittest.main()\n")
        p = self.fm("task", "prove", self.tid, "--hunks", "--run", "python3 tests/run.py test_canary", "--json",
                    check=False)
        self.assertNotIn("unchanged tree", p.stderr)
        res = json.loads(p.stdout)
        self.assertEqual((res["total"], res["proven"]), (2, 2), p.stderr)

    def test_init_package_tests(self):
        # T-14287: a package's __init__.py links every tests/<pkg>/__init__.py by name (the stem is __init__ on both
        # sides); that test is no module run.py can name, so its folder's test modules run instead
        os.makedirs(os.path.join(self.repo, "pkg"))
        os.makedirs(os.path.join(self.repo, "tests", "pkg"))
        self.write("pkg/__init__.py", "X = 1\n")
        self.write("tests/pkg/__init__.py", "")
        self.write("tests/pkg/test_a.py", "import pkg\nassert pkg.X == 1\n")
        subprocess.run(["git", "-C", self.repo, "add", "-A"], check=True)
        subprocess.run(["git", "-C", self.repo, "commit", "-qm", "pkg tests"], check=True)
        self.fm("task", "drop", self.tid, "restart", "--force")  # the fixtures are the base now, not this task's diff
        self.tid = json.loads(self.fm("task", "new", "Init", "--type", "FIX", "--tier", "S", "--ac", "x :: true",
                                      "--step", "change it", "--json").stdout)["id"]
        self.fm("focus", self.tid)
        self.write("pkg/__init__.py", "X = 2\n")
        self.fm("check", "affected", "python3 {tests}")
        p = self.fm("check", "--affected", check=False)
        self.assertIn("test_a.py", p.stdout + p.stderr)
        self.assertNotIn("__init__", p.stdout + p.stderr)

    def test_spaces_and_deleted_files(self):
        self.write("my calc.py", "def h():\n    return 3\n")
        subprocess.run(["git", "-C", self.repo, "add", "-A"], check=True)
        subprocess.run(["git", "-C", self.repo, "commit", "-qm", "more"], check=True)
        self.fm("task", "drop", self.tid, "restart", "--force")
        tid = json.loads(self.fm("task", "new", "Again", "--type", "FIX", "--tier", "S", "--ac", "x :: true",
                                 "--step", "x", "--json").stdout)["id"]
        self.fm("focus", tid)
        self.write("my calc.py", "def h():\n    return 4\n")
        os.remove(os.path.join(self.repo, "calc.py"))
        res = json.loads(self.fm("task", "prove", tid, "--hunks", "--run",
                                 "python3 -c 'import importlib.util as u, sys; sys.exit(0)'", "--json", check=False).stdout)
        self.assertEqual(sorted(h["file"] for h in res["unproven"]), ["calc.py", "my calc.py"])
        self.assertEqual(res["skipped"], [])

    def test_missing_or_ambiguous_lane_fork_never_attributes_the_raw_start_to_the_lane(self):
        from types import SimpleNamespace
        from sampo import cli, core as c
        p = SimpleNamespace(lane="work", root=self.repo)
        start, snapshot = "1" * 40, "2" * 40
        b = SimpleNamespace(id=self.tid, meta={"base": start, "base_tree": snapshot})
        with mock.patch.object(c, "main_worktree", return_value=self.repo), \
                mock.patch.object(c, "lane_base", return_value=snapshot):
            for answer in ("", "3" * 40 + "\n" + "4" * 40 + "\n"):
                with self.subTest(answer=answer), mock.patch.object(c, "_git", return_value=answer):
                    with self.assertRaisesRegex(cli.UsageError, "unique branch point"):
                        cli._hunk_base(p, b)
            with mock.patch.object(c, "_git", return_value=start + "\n"):
                self.assertEqual(cli._hunk_base(p, b), snapshot)

    def test_lane_proof_excludes_trunk_changes_from_a_start_ahead_of_the_fork(self):
        from types import SimpleNamespace
        from sampo import cli, core as c
        main = c.find_project(self.repo)
        b = c.find_brief(main, self.tid)
        lane = os.path.join(self.tmp, "lane")

        def git(*args):
            return subprocess.check_output(["git", "-C", self.repo, *args], text=True).strip()

        fork = git("rev-parse", "HEAD")
        git("worktree", "add", "-qb", "patch", lane)
        p = c.Project(main.slug, lane, main.dir, self.tid)
        self.write("other.py", "unrelated = True\n")
        self.write("calc.py", BEFORE.replace("def g():\n    return 1", "def g():\n    return 30"))
        git("add", ".")
        git("commit", "-qm", "trunk advanced before the lane was assigned")
        b.meta.update(lane=lane, base=git("rev-parse", "HEAD"), base_tree=git("rev-parse", "HEAD^{tree}"))
        # An automatic close can require proof of every hunk even when the lane
        # has none. Explicit proof still refuses an empty range.
        args = SimpleNamespace(json=True, timeout=30)
        with mock.patch.object(cli, "affected", side_effect=AssertionError("unexpected proof check")):
            cli._ablate(p, b, args)
        self.assertEqual(args.ablation, {"total": 0, "proven": 0, "unproven": []})
        self.assertEqual(cli._ablation_gaps(args.ablation), [])
        self.assertEqual(cli._proof_snapshot(p, b)[2], [])
        with self.assertRaisesRegex(cli.UsageError, "no change"):
            cli.task_prove_hunks(p, b, SimpleNamespace(quiet=True, run=CHECK, timeout=30, max=10))
        with open(os.path.join(lane, "calc.py"), "w") as changed:
            changed.write(BEFORE.replace("return 1", "return 2", 1))
        for state in ("pending", "committed", "merged", "main"):
            if state == "committed":
                git("-C", lane, "commit", "-qam", self.tid + " edit only f")
            elif state == "merged":
                git("merge", "-q", "--no-ff", "-m", f"Merge {self.tid}: edit f", "patch")
            elif state == "main":
                p = main
            for automatic in (False, True):
                with self.subTest(state=state, automatic=automatic):
                    snapshot = cli._proof_snapshot(p, b) if automatic else None
                    if automatic:
                        self.assertEqual(snapshot[2], ["calc.py"])
                        if state != "main":
                            self.assertEqual(snapshot[0], fork)
                    args = SimpleNamespace(quiet=True, run=CHECK, timeout=30, max=10)
                    rc = cli.task_prove_hunks(p, b, args, snapshot=snapshot)
                    self.assertEqual(rc, 0, args.hunks_result)
                    self.assertEqual((args.hunks_result["total"], args.hunks_result["proven"]), (1, 1))

    def test_nothing_to_prove(self):
        p = self.fm("task", "prove", self.tid, "--hunks", "--run", CHECK, check=False)
        self.assertIn("no code hunks", p.stdout + p.stderr)


class Evidence(_Case):
    def test_all_proven_passes_and_unproven_is_inconclusive(self):
        self.write("calc.py", BEFORE.replace("return 1\n\n\nX", "return 2\n\n\nX"))  # only f changes
        self.fm("task", "prove", self.tid, "--hunks", "--run", CHECK, "--step", "1")
        brief = self.fm("task", "show", self.tid).stdout
        self.assertIn("1/1 hunks proven", brief)
        self.write("calc.py", AFTER)
        self.fm("task", "prove", self.tid, "--hunks", "--run", CHECK, "--step", "1", check=False)
        brief = self.fm("task", "show", self.tid).stdout
        self.assertIn("1/2 hunks proven", brief)
        self.assertIn("[inconclusive]", brief)
        self.fm("task", "prove", self.tid, "--hunks", "--run", CHECK, "--step", "1", "--max", "1", check=False)
        last = [x for x in self.fm("task", "show", self.tid).stdout.splitlines() if "--max" in x][-1]
        self.assertIn("[inconclusive]", last)  # a cut-short run is never a pass


    def test_a_file_edited_during_the_run_makes_the_proof_inconclusive_on_the_start_tree(self):  # T-13855
        from sampo import core as c
        self.write("calc.py", BEFORE.replace("return 1\n\n\nX", "return 2\n\n\nX"))
        start = c.worktree_id(self.repo)
        alias = os.path.join(self.tmp, "alias")  # the proof reads the repo's own path as its scratch checkout
        os.symlink(self.repo, alias)
        r = self.fm("task", "prove", self.tid, "--hunks", "--run", f"echo late >> {alias}/notes.txt && {CHECK}", "--step", "1",
                    check=False)
        self.assertNotEqual(c.worktree_id(self.repo), start, r.stdout + r.stderr)
        last = [x for x in self.fm("task", "show", self.tid).stdout.splitlines() if "prove --hunks" in x][-1]
        self.assertIn("1/1 hunks proven · files changed during the run", last)
        self.assertIn("[inconclusive]", last)
        self.assertIn(f"[tree {start}]", last)


class BinaryFixtures(ForemanTestCase):
    data = "crates/store/fixtures/format-5/log.redb"
    new = b"\x00new"

    def git(self, *args):
        return subprocess.check_output(["git", "-C", self.repo, *args], text=True).strip()

    def put(self, rel, data):
        from pathlib import Path
        path = Path(self.repo, rel)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        self.git("add", rel)
        return path

    def prove(self, base, command, **kw):
        from sampo import cli, core
        from types import SimpleNamespace
        tree = self.git("write-tree")
        args = SimpleNamespace(run=command, timeout=60, quiet=True, max=kw.pop("max", 10), **kw)
        with mock.patch.object(cli, "_hunk_base", return_value=base), mock.patch.object(core, "worktree_tree", return_value=tree), \
                mock.patch.object(cli, "guard_stored"):  # this project is a stand-in; JudgedWhereItRuns has the guard's part
            code = cli.task_prove_hunks(SimpleNamespace(root=self.repo, lane=False), SimpleNamespace(id="T-1"), args)
        self.assertEqual(code == 0, not cli._ablation_gaps(args.hunks_result) and not args.hunks_result["unproven"])
        return args.hunks_result

    def check(self, expr):
        return f"""python3 -c 'from pathlib import Path; p = Path("{self.data}"); {expr}'"""

    def test_modified_fixture_needs_the_changed_bytes_and_keeps_both_ids(self):
        self.put(self.data, b"\x00old")
        base = self.git("write-tree")
        path = self.put(self.data, self.new)
        got = self.prove(base, self.check('assert p.read_bytes()[1:] == b"new"'))
        self.assertEqual(got["proven"], 1, got)
        row = got["fixtures"][self.data]
        self.assertEqual(row["before"], self.git("rev-parse", f"{base}:{self.data}"))
        self.assertEqual(row["after"], self.git("hash-object", self.data))
        self.assertEqual(path.read_bytes(), self.new)
        missed = self.prove(base, self.check('assert len(p.read_bytes()) > 0'))
        self.assertEqual(missed["proven"], 0, missed)
        self.assertTrue(missed["unproven"])

    def test_a_path_check_alone_cannot_prove_the_fixture(self):
        base = self.git("write-tree")
        self.put(self.data, self.new)
        got = self.prove(base, self.check("assert p.exists()"))
        self.assertFalse(got["proven"], got)
        self.assertIn("read", str(got["skipped"]))

    def test_a_green_check_that_writes_the_fixture_is_refused(self):
        from sampo import cli
        base = self.git("write-tree")
        path = self.put(self.data, self.new)
        with self.assertRaisesRegex(cli.UsageError, "fixture.*changed"):
            self.prove(base, self.check('p.read_bytes(); p.write_bytes(b"replacement")'))
        self.assertEqual(path.read_bytes(), self.new)

    def test_one_fixture_never_exempts_other_binaries_or_executable_files(self):
        from sampo import cli
        base = self.git("write-tree")
        path = self.put(self.data, self.new)
        for file in ("src/fixtures/read.bin", "fixtures/tool.py", "crates/store/src/other.bin", "fixtures/other.so"):
            with self.subTest(file=file):
                self.put(file, self.new)
                with self.assertRaisesRegex(cli.UsageError, "binary"):
                    self.prove(base, "true")
                self.git("rm", "-qf", file)
        path.chmod(0o755)
        self.git("add", "--chmod=+x", self.data)
        with self.assertRaisesRegex(cli.UsageError, "binary"):
            self.prove(base, "true")

    def test_the_fixture_counts_toward_the_limit_with_ordinary_code(self):
        base = self.git("write-tree")
        self.put(self.data, self.new)
        self.put("calc.py", b"n = 7\n")
        got = self.prove(base, self.check('assert p.read_bytes()'), max=1)
        self.assertEqual(got["not_run"], 1, got)
        self.assertEqual(got["proven"], 0, got)

    def test_without_a_test_link_binary_proof_is_still_due(self):
        from sampo import cli, core
        from types import SimpleNamespace
        self.fm("init")
        tid = self.fm_json("task", "new", "Update the stored fixture", "--type", "FEATURE", "--tier", "S",
                           "--ac", "read the fixture :: true", "--step", "update the fixture", "--focus")["id"]
        p = core.find_project(self.repo)
        b = core.find_brief(p, tid)
        self.put(self.data, self.new)
        with self.assertRaises(cli.NoAffectedRunner):
            cli.affected(p, b, inline={})
        args = SimpleNamespace(json=True)
        cli._ablate(p, b, args)
        self.assertIn("binary", str(cli._ablation_gaps(args.ablation)))
        self.assertNotIn("not_applicable", args.ablation)

    def test_an_unread_replacement_and_incomplete_checks_never_count(self):
        base = self.git("write-tree")
        self.put(self.data, self.new)
        for expr in ('import sys; sys.exit(124 if not p.exists() else int(not p.read_bytes()))',
                     'p.read_bytes() if p.exists() else __import__("sys").exit(127)'):
            with self.subTest(expr=expr):
                got = self.prove(base, self.check(expr))
                self.assertEqual(got["proven"], 0, got)
                self.assertTrue(got["skipped"], got)

    def test_a_linked_cargo_unit_test_reads_the_new_fixture(self):
        from sampo import cli
        if not shutil.which("cargo") or not shutil.which("rustc"):
            self.skipTest("no Rust toolchain")
        self.put("crates/store/Cargo.toml", b'[package]\nname = "sample_store"\nversion = "0.1.0"\nedition = "2021"\n[workspace]\n')
        src = "crates/store/src/lib.rs"
        self.put(src, b'#[cfg(test)]\nmod tests {\n    #[test] fn reads() {\n'
                 b'        assert_eq!(std::fs::read("fixtures/format-5/log.redb").unwrap(), b"\\0new");\n    }\n}\n')
        base = self.git("write-tree")
        self.put(self.data, self.new)
        cmd = "cargo test --offline --lib"
        link = cli._inline_cargo(self.repo, src, [cmd], None)
        self.assertIsNotNone(link)
        got = self.prove(base, link["run"], inline=link)
        self.assertEqual(got["proven"], 1, got)
        row = got["fixtures"][self.data]
        self.assertIsNone(row["before"])
        self.assertIn("tests::reads", row["tests"])


class CodeHunks(unittest.TestCase):  # T-14707: seven closes in a row were refused over a comment or a docstring
    OLD = ('#!/usr/bin/env python3\n"""Old words."""\nX = 1  # one\n\n\ndef f(a):\n    """Say\n    it."""\n'
           '    # why\n    text = """a\n    b"""\n    if a:\n        text += "!"\n        return text\n    return None\n')

    def left(self, new, old=None):
        """The hunks of old to new that still need a proof, as the lines they add or remove."""
        import tempfile
        from sampo import cli
        with tempfile.TemporaryDirectory() as root:
            def git(*args):
                return subprocess.run(["git", "-C", root, "-c", "user.name=t", "-c", "user.email=t@t", *args], check=True,
                                      capture_output=True, text=True).stdout
            git("init", "-q")
            for text in (old or self.OLD, new):
                with open(os.path.join(root, "m.py"), "w") as f:
                    f.write(text)
                git("add", "-A")
                git("commit", "-qm", "x")
            hunks = [(f, h.split("\n", 1)[0], "", (head, h)) for f, head, h in cli._hunks(git("diff", "-U0", "HEAD~1", "HEAD"))]
            self.assertTrue(hunks, "the two texts differ")
            return [h[3][1] for h in cli._code_hunks(root, "HEAD~1", "HEAD", hunks)]

    def test_words_alone_need_no_proof(self):
        for old, new in (("# why", "# because"), ("  # one", "  # the first"), ("    # why\n", ""), ("Old words", "New words"),
                         ("Say\n    it.", "Say it\n    twice.\n\n    Really."), ("X = 1  # one\n", "# a new line\n\nX = 1  # one\n")):
            with self.subTest(new=new):
                self.assertEqual(self.left(self.OLD.replace(old, new)), [])

    def test_anything_python_reads_stays(self):
        for old, new in (("X = 1", "X = 2"), ("a\n    b", "a\n    # b"), ("a\n    b", "a\n    b\n    # c"),
                         ("        return text", "    return text"), ("#!/usr/bin/env python3", "#!/usr/bin/python3"),
                         ("    # why\n", "    a = not a  # why\n"), ('"!"', '"#"'), ("    return None\n", "")):
            with self.subTest(new=new):
                self.assertEqual(len(self.left(self.OLD.replace(old, new))), 1)

    def test_code_on_a_docstrings_own_line_stays(self):
        old = ('def f():\n    """Café"""; x = "hello"\n    return x\n\n\ndef g():\n    """Doc"""; y = """a\n    b"""\n'
               '    return y\n')
        for was, now in (('"hello"', '"bye"'), ("\n    b", "\n    c"), ("; x", "; z")):
            with self.subTest(now=now):
                self.assertEqual(len(self.left(old.replace(was, now), old)), 1)
        self.assertEqual(self.left(old.replace("Café", "Tea"), old), [])

    def test_a_comment_sampo_reads_and_a_lost_byte_stay(self):
        from sampo import cli
        old = "# map-links: plugin/lib/a.py\nX = 1\n"
        self.assertEqual(len(self.left(old.replace("a.py", "b.py"), old)), 1)
        self.assertIsNone(cli._code_by_line("# coding: latin-1\ns = '\ufffd'\n"))

    def test_a_docstring_the_module_reads_stays(self):
        old = self.OLD + "\n\nprint(__doc__)\n"
        self.assertEqual(len(self.left(old.replace("Old words", "New words"), old)), 1)
        self.assertEqual(self.left(old.replace("# why", "# because"), old), [])

    def test_a_mention_in_a_comment_docstring_or_search_pattern_is_not_a_read(self):
        # The proof checks its own module too. Its search for reads used to count as a read.
        old = self.OLD + '''
def reads(src):
    """Find __doc__ in Python source."""
    # getdoc also counts
    return re.search(r"__doc__|getdoc", src)
'''
        self.assertEqual(self.left(old.replace("Say", "Explain"), old), [])
        self.assertEqual(len(self.left(old.replace("getdoc\", src", "other\", src"), old)), 1)

    def test_direct_indirect_and_formatted_docstring_reads_stay(self):
        for read in ("f.__doc__", "inspect.getdoc(f)", "getattr(f, '__doc__')", "from inspect import getdoc as doc",
                     "eval('f.__doc__')", "'{0.__doc__}'.format(f)", "__import__('doctest').testmod()", "import doctest"):
            with self.subTest(read=read):
                old = self.OLD + "\n" + read + "\n"
                self.assertEqual(len(self.left(old.replace("Say", "Explain"), old)), 1)

    def test_a_file_that_does_not_parse_and_another_language_keep_every_hunk(self):
        self.assertEqual(len(self.left("def f(:\n    # new\n", "def f(:\n    # old\n")), 1)
        from sampo import cli
        hunk = ("run.sh", "@@", "", ("head", "@@ -1 +1 @@\n-# old\n+# new\n"))
        self.assertEqual(cli._code_hunks(HERE, "HEAD", "HEAD", [hunk]), [hunk])


class OwnHunks(_Case):  # T-14704: T-12527's close was asked to prove 1,224 hunks, 14 of them its own
    def commit(self, text, subject, rel="calc.py", at=None, landed=None):
        self.write(rel, text)
        env = dict(os.environ, **({"GIT_AUTHOR_DATE": at, "GIT_COMMITTER_DATE": landed or at} if at else {}))
        subprocess.run(["git", "-C", self.repo, "add", "-A"], check=True)
        subprocess.run(["git", "-C", self.repo, "commit", "-qm", subject], check=True, env=env)

    def prove(self, run=CHECK, start=None, *, focus=None):
        from types import SimpleNamespace
        from sampo import cli, core as c
        self.p = c.find_project(self.repo)
        b = c.find_brief(self.p, self.tid)
        if start:
            b.meta.update(base=start, base_tree=None)
        if focus:
            b.meta["base_tree"] = focus
        args = SimpleNamespace(quiet=True, run=run, timeout=30, max=50)
        cli.task_prove_hunks(self.p, b, args, snapshot=cli._proof_snapshot(self.p, b))
        return args.hunks_result

    def touched(self, rel="calc.py", at=None):
        from sampo import core as c
        p = c.find_project(self.repo)
        c.log_event(p, "touched", task=self.tid, data={"file": os.path.join(self.repo, rel), **({"at": at} if at else {})})

    def ago(self, hours):
        import datetime
        return (datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(hours=hours)).strftime("%Y-%m-%dT%H:%M:%SZ")

    MINE = BEFORE.replace("return 1", "return 2", 1)

    def test_another_tasks_change_to_the_same_file_is_left_to_its_own_close(self):
        self.commit(self.MINE, f"Return 2 ({self.tid})")
        self.commit(AFTER, "T-9999 Return 2 from g too")
        res = self.prove()
        self.assertEqual((res["total"], res["proven"], res["unproven"], res["others"]), (1, 1, [], 1))

    def retry_history(self, between=lambda: None, *, other="T-9999 Return 2 from g too"):
        from types import SimpleNamespace
        from sampo import cli, core as c
        self.commit(self.MINE, f"Return 2 ({self.tid})")
        self.commit(AFTER, other)
        os.makedirs(os.path.join(self.repo, "plugin/tests"))
        changed = "plugin/tests/test_calc.py"
        self.write(changed, "# this test misses the change\n")
        self.write("plugin/tests/run.py", "import sys\nsys.path.insert(0, '.')\nimport calc\n"
                   "if 'test_extra' in sys.argv:\n    assert calc.f() == 2\n")
        p = c.find_project(self.repo)
        b = c.find_brief(p, self.tid)
        args = SimpleNamespace(json=True, timeout=30)
        cmd = "python3 plugin/tests/run.py test_calc test_extra"
        linked = [changed, "plugin/tests/test_extra.py"]
        snap = (*cli._proof_snapshot(p, b)[:2], ["calc.py", changed])
        def wider(*a):
            between()
            return 0, ""
        with mock.patch.object(cli, "_proof_snapshot", return_value=snap), \
                mock.patch.object(cli, "affected", return_value=(cmd, linked, set(snap[2]))), \
                mock.patch.object(cli, "_close_limit", side_effect=wider), \
                mock.patch.object(c, "_git", wraps=c._git) as git, \
                mock.patch.object(c, "run_command", wraps=c.run_command) as runs:
            cli._ablate(p, b, args)
        scans = [call.args for call in git.call_args_list if "blame" in call.args and "--porcelain" in call.args]
        self.assertEqual(args.ablation.get("proven"), 1, args.ablation)
        self.assertEqual([call.args[1] for call in runs.call_args_list[:4]], [cmd.rsplit(" ", 1)[0]] * 2 + [cmd] * 2)
        return scans, args.ablation

    def test_wider_proof_reuses_history_but_repeats_control_and_reversal(self):
        scans, result = self.retry_history()
        self.assertEqual((result["total"], result["others"]), (1, 1))
        self.assertEqual(len(scans), 4)
        self.assertEqual({("--reverse" in a, "-M" in a) for a in scans},
                         {(False, False), (True, False), (False, True), (True, True)})

    def test_wider_proof_reads_new_history_even_for_an_identical_tree(self):
        def move():
            subprocess.run(["git", "-C", self.repo, "commit", "-qm", "new tip", "--allow-empty"], check=True)
        scans, result = self.retry_history(move)
        self.assertEqual((result["total"], len(scans)), (1, 8))

    def test_same_history_does_not_hide_new_task_evidence_on_a_wider_proof(self):
        scans, result = self.retry_history(self.touched, other="Update the second function")
        self.assertEqual((result["total"], len(result["unproven"])), (2, 1))
        self.assertEqual(len(scans), 4)

    def test_lane_touch_filter_preserves_unmatched_late_and_unknown_evidence(self):
        from sampo import core as c
        p = c.find_project(self.repo)
        folder = os.path.join(self.repo, ".claude", "worktrees", "lane")
        def event(kind, ts, **data):
            return dict(task=self.tid, event=kind, ts=ts, data=data)
        def touch(ts, name="calc.py"):
            return event("touched", ts, file=os.path.join(folder, name))
        earlier, later = self.ago(3), self.ago(1)
        rows = [touch(earlier), event("lane_start", earlier, lane=folder),
                touch(earlier), touch(earlier, "other.py"), touch("bad clock"),
                touch(later), event("lane_rm", later, path=folder), touch(earlier)]
        with mock.patch.object(c, "ledger_events", return_value=rows):
            before = c.edited_files(p, self.tid)
            after = c.edited_files(p, self.tid, settled={"calc.py": c.parse_ts(self.ago(2)).timestamp()})
        self.assertEqual(before["other.py"], after["other.py"])
        self.assertEqual(len(before["calc.py"]), 5)
        self.assertEqual(after["calc.py"], before["calc.py"][:1] + before["calc.py"][2:])

    def test_a_verified_lane_edit_is_not_evidence_for_another_trunk_commit(self):
        from sampo import core as c

        def git(*args):
            return subprocess.check_output(["git", "-C", self.repo, *args], text=True).strip()

        p = c.find_project(self.repo)
        trunk = git("branch", "--show-current")
        origin = git("rev-parse", "HEAD")
        lane = ".claude/worktrees/wf-example"
        c.log_event(p, "lane_start", task=self.tid, data={"lane": os.path.join(self.repo, lane)})
        git("checkout", "-qb", "reviewed")
        self.touched(lane + "/calc.py")
        self.commit(self.MINE, f"Return 2 ({self.tid})")
        tip = git("rev-parse", "HEAD")
        git("checkout", "-q", trunk)
        git("merge", "--no-ff", "-qm", f"Merge {self.tid}: approved work", "reviewed")
        landing = git("rev-parse", "HEAD")
        accepted = int(git("show", "-s", "--format=%ct", landing))
        self.commit(AFTER, "Another developer changes g")
        for reviewed, approved, verified, at, want in (
                (tip, tip, landing, accepted, 1),
                (origin, tip, landing, accepted, 2),
                (origin, origin, landing, accepted, 2),
                (tip, tip, tip, accepted, 2),
                (tip, tip, landing, accepted - 3600, 2)):
            with self.subTest(reviewed=reviewed, approved=approved, verified=verified, at=at):
                b = c.find_brief(p, self.tid)
                b.meta.update(reviewed_tip=reviewed, accepted_tip=approved, lane_verified=verified, accepted_at=at)
                c.save_brief(p, b)
                res = self.prove()
                self.assertEqual((res["total"], res["proven"]), (want, 1), res)
        b.meta.update(accepted_at=accepted)
        c.save_brief(p, b)
        self.touched()
        self.assertEqual(self.prove()["total"], 2)  # a real trunk edit still counts

    def test_an_unnamed_commit_is_left_out_unless_this_task_edited_the_file(self):
        self.commit(self.MINE, f"Return 2 ({self.tid})")
        self.commit(AFTER, "Return 2 from g too")
        self.assertEqual(self.prove()["total"], 1)
        self.touched()
        res = self.prove()
        self.assertEqual((res["total"], len(res["unproven"])), (2, 1), "it could be this task's own commit, left unnamed")

    def test_an_unnamed_commit_is_judged_by_when_this_task_edited_the_file(self):
        """T-14721: T-9589's close was asked to prove 1,026 changes, from unnamed commits made days after its work in those
        files had landed."""
        self.commit(self.MINE, f"Return 2 ({self.tid})", at=self.ago(100))
        self.commit(AFTER, "Return 2 from g too", at=self.ago(50))
        for hours, total, why in ((200, 1, "the named commit took that edit in"),
                                  (10, 1, "an edit after the unnamed commit says nothing about it"),
                                  (110, 2, "a part left out of a named commit may come in unnamed later"),
                                  (51, 2, "an edit after the named commit may be the unnamed one")):
            with self.subTest(why):
                self.touched(at=self.ago(hours))
                self.assertEqual(self.prove()["total"], total, why)

    def test_an_unnamed_commit_rebased_with_a_named_one_stays(self):
        """T-14721, review: a rebase or a fast-forward gives both the landing's committer time, days after the edits."""
        self.commit(self.MINE, f"Return 2 ({self.tid})", at=self.ago(100), landed=self.ago(20))
        self.touched(at=self.ago(99))
        self.commit(AFTER, "Return 2 from g too", at=self.ago(98), landed=self.ago(20))
        self.assertEqual(self.prove()["total"], 2)

    def test_an_author_time_past_the_commit_itself_counts_as_the_commits(self):  # T-14721, review
        self.touched(at=self.ago(100))
        self.commit(AFTER, "Return 2 from both", at=self.ago(1), landed=self.ago(99))
        self.commit(AFTER.replace("X = 0", "X = 3"), f"X is 3 ({self.tid})", at=self.ago(20))
        self.assertEqual(self.prove()["total"], 3)

    def test_a_subject_with_a_page_break_is_still_one_commit(self):  # T-14721, review
        self.commit(self.MINE, f"Return 2 ({self.tid})")
        self.commit(AFTER, "T-9999 Return 2\x0cfrom g too")
        self.assertEqual(self.prove()["total"], 1)

    def test_a_page_break_in_a_merged_side_commit_does_not_give_us_its_change(self):
        def git(*args):
            subprocess.run(["git", "-C", self.repo, *args], check=True, capture_output=True)
        self.commit(self.MINE, f"Return 2 ({self.tid})")
        git("checkout", "-qb", "side")
        self.commit(AFTER, "T-9999 Return 2\x0cfrom g too")
        git("checkout", "-q", "-")
        git("merge", "--no-ff", "-qm", "Merge T-9999: g", "side")
        res = self.prove()
        self.assertEqual((res["total"], res["proven"], res["others"]), (1, 1, 1), res)

    def test_deleting_a_line_present_at_start_needs_one_reversal_after_an_intervening_commit(self):
        start = BEFORE + "\nZ = 12\n"
        self.commit(start, "T-9999 Add Z")
        origin = subprocess.check_output(["git", "-C", self.repo, "rev-parse", "HEAD"], text=True).strip()
        self.commit(start.replace("return 1", "return 2", 1), "T-9999 Return 2")
        self.commit(self.MINE + "\n", f"Drop Z ({self.tid})")
        res = self.prove("python3 -c 'import calc; assert not hasattr(calc, \"Z\")'", start=origin)
        self.assertEqual((res["total"], res["proven"], res["others"]), (1, 1, 1), res)

    def test_an_unreadable_record_of_edits_keeps_every_hunk(self):  # T-14721, review
        from sampo import core as c
        self.commit(self.MINE, f"Return 2 ({self.tid})")
        self.commit(AFTER, "T-9999 Return 2 from g too")
        with mock.patch.object(c, "edited_files", side_effect=OSError("unreadable")):
            self.assertEqual(self.prove()["total"], 2)

    def test_an_unnamed_commit_stays_when_the_named_one_did_not_hold_the_file(self):  # T-14721
        self.commit("z = 1\n", f"Add z ({self.tid})", "z.py", at=self.ago(20))
        self.touched(at=self.ago(200))
        self.commit(AFTER, "Return 2 from both", at=self.ago(10))
        self.assertEqual(self.prove("python3 -c 'import calc, z'")["total"], 3)

    def test_a_sync_tip_needs_the_same_named_owner_on_its_actual_merge(self):
        # The T-9589 proof reversed T-6747's plan gate after treating its sync as anonymous.
        def git(*args):
            return subprocess.check_output(["git", "-C", self.repo, *args], text=True).strip()
        self.commit(self.MINE, f"Return 2 ({self.tid})")
        self.touched()
        trunk = git("branch", "--show-current")
        git("checkout", "-qb", "resolution")
        self.commit("lane = 1\n", "T-9999 Lane start", "lane.txt")
        git("checkout", "-q", trunk)
        self.commit("base = 1\n", "T-8888 Another change", "other.txt")
        git("checkout", "-q", "resolution")
        git("merge", "--no-ff", "-q", "--no-commit", trunk)
        self.commit(AFTER, "WIP: merge foreman/build into T-9999 (conflicts resolved in calc.py)")
        git("checkout", "-q", trunk)
        start = git("rev-parse", "HEAD")
        for name, want in (("T-9999", 1), ("T-8888", 2)):
            with self.subTest(owner=name):
                git("checkout", "-qb", f"landing-{name}", start)
                git("merge", "--no-ff", "-qm", f"Merge {name}: resolve changes", "resolution")
                res = self.prove()
                self.assertEqual((res["total"], res["proven"]), (want, 1), res)

    def test_a_lane_sync_before_the_tip_needs_the_matching_landing_and_a_trunk_parent(self):
        # T-6673: T-9133's resolution was ten first-parent steps behind
        # its landing. The intervening edits must not transfer ownership.
        def git(*args):
            return subprocess.check_output(["git", "-C", self.repo, *args], text=True).strip()
        self.commit(self.MINE, f"Return 2 ({self.tid})")
        self.touched()
        trunk = git("branch", "--show-current")
        git("checkout", "-qb", "lane")
        self.commit("lane = 1\n", "T-9999 Start", "lane.txt")
        git("checkout", "-q", trunk)
        self.commit("base = 1\n", "T-8888 Change", "other.txt")
        start = git("rev-parse", "HEAD")
        git("checkout", "-qb", "sibling")
        self.commit("third = 1\n", "T-8888 Side edit", "third.txt")
        for i, (parent, title, want) in enumerate((
            (trunk, "Merge T-9999: resolution", 1),
            (trunk, "Merge T-9999 (foreman/T-9999): resolution", 1),
            (trunk, "Merge T-8888: wrong lane", 2),
            (trunk, "Merge T-9999 (foreman/T-8888): conflicting names", 2),
            ("sibling", "Merge T-9999: another side", 2),
            (None, "Merge T-9999: a title alone", 2),
        )):
            with self.subTest(parent=parent, title=title):
                git("checkout", "-qb", f"resolution-{i}", "lane")
                if parent:
                    git("merge", "--no-ff", "-q", "--no-commit", parent)
                self.commit(AFTER, "Merge foreman/build into T-9999 lane")
                self.commit("lane = 2\n", "T-9999 Review", "lane.txt")
                git("checkout", "-qb", f"landing-{i}", start)
                git("merge", "--no-ff", "-qm", title, f"resolution-{i}")
                res = self.prove()
                self.assertEqual((res["total"], res["proven"]), (want, 1), res)

    def test_other_trunk_commits_need_no_range_walk_and_a_merge_needs_only_one(self):
        from sampo import core as c
        def git(*args):
            return subprocess.check_output(["git", "-C", self.repo, *args], text=True).strip()
        self.commit(BEFORE, "Another file", "extra.py")
        start = git("rev-parse", "HEAD")
        self.commit(self.MINE, f"{self.tid} Change f")
        self.commit(self.MINE, f"{self.tid} Change the other f", "extra.py")
        prior = git("rev-parse", "HEAD")
        self.commit(AFTER, "T-9999 Change g")
        before = git("rev-parse", "HEAD")
        git("checkout", "-qb", "other")
        self.commit(AFTER.replace("X = 0\n", ""), "T-9998 Drop X")
        self.commit(self.MINE.replace("X = 0\n", ""), "T-9998 Drop the other X", "extra.py")
        git("checkout", "-q", "-")
        git("merge", "--no-ff", "-qm", "Merge T-9998: drop both", "other")
        merge = git("rev-parse", "HEAD")
        with mock.patch.object(c, "_git", wraps=c._git) as read:
            res = self.prove("python3 -c 'import calc, extra; assert calc.f() == extra.f() == 2'", start=start)
        self.assertEqual((res["total"], res["proven"], res["others"]), (2, 2, 3), res)
        walks = [call.args[-1] for call in read.call_args_list if "rev-list" in call.args]
        self.assertEqual((walks.count(f"{prior}..{before}"), walks.count(f"{before}..{merge}")), (0, 1))

    def test_a_shared_merge_charges_each_deletion_to_its_own_task(self):
        # T-14677/8/9 landed together. The first two were each asked to prove
        # twelve of the same replacements, including those made by the third.
        def git(*args):
            return subprocess.check_output(["git", "-C", self.repo, *args], text=True).strip()
        self.touched()
        trunk = git("branch", "--show-current")
        git("checkout", "-qb", "batch")
        self.commit(self.MINE, f"{self.tid} Return 2 from f")
        self.commit(AFTER, "T-9999 Return 2 from g")
        self.commit(AFTER.replace("X = 0\n", ""), "T-9998 Drop X")
        git("checkout", "-q", trunk)
        self.commit("z = 1\n", "T-9997 Another file", "z.py")
        before = git("rev-parse", "HEAD")
        git("merge", "--no-ff", "-qm", "Land three changes", "batch")
        for start in (None, before):
            with self.subTest(start=start):
                res = self.prove(start=start)
                self.assertEqual((res["total"], res["proven"], res["others"]), (1, 1, 2), res)

    def batch_move(self, owner):
        def git(*args):
            return subprocess.check_output(["git", "-C", self.repo, *args], text=True).strip()

        # The helper body moves intact. Plain reverse blame stops at the cut,
        # -M follows it all the way to the tip. The task also has its own real edit.
        block = "    another_long_variable_name_for_a_moved_block = 3\n    return another_long_variable_name_for_a_moved_block\n"
        tail = "\n\n" + "".join(f"anchor_{i} = {i}\n" for i in range(12))
        old = BEFORE.rsplit("    return 1", 1)[0] + block + tail
        self.commit(old, "T-9998 Add original calculation")
        start = git("rev-parse", "HEAD")
        self.touched()
        git("checkout", "-qb", "move")
        changed = old.replace("return 1", "return 2", 1)
        self.commit(changed, f"{self.tid} Return 2 from f")
        self.commit(changed.replace(block, "    return helper()\n") + "\n\ndef helper():\n" + block,
                    f"{owner} Extract helper".strip())
        git("checkout", "-q", "-")
        git("merge", "--no-ff", "-qm", "Land extraction batch", "move")
        return self.prove(start=start)

    def test_a_named_siblings_extraction_is_left_to_its_own_close(self):
        result = self.batch_move("T-9999")
        self.assertEqual((result["total"], result["proven"]), (1, 1), result)

    def test_a_move_attributed_to_this_task_still_needs_its_own_proof(self):
        result = self.batch_move(self.tid)
        self.assertGreater(result["total"], 1, result)

    def test_a_move_with_no_named_owner_stays_in_the_proof(self):
        result = self.batch_move("")
        self.assertGreater(result["total"], 1, result)

    def test_the_batch_keeps_an_earlier_cut_and_an_unnamed_edit(self):
        def git(*args):
            subprocess.run(["git", "-C", self.repo, *args], check=True, capture_output=True)
        self.touched()
        git("checkout", "-qb", "batch")
        # Keep an independent edit to credit the original commit after f is rewritten.
        extra = "Y = 5\n\n\n"
        self.commit(extra + self.MINE, f"{self.tid} Return 2 from f")
        self.commit(extra + AFTER.replace("return 2", "return 3", 1), "T-9999 Rewrite f and g")
        self.commit(extra + AFTER.replace("return 2", "return 3", 1).replace("X = 0\n", ""), "Drop X")
        git("checkout", "-q", "-")
        git("merge", "--no-ff", "-qm", "Land both", "batch")
        res = self.prove("python3 -c 'import calc; assert calc.f() == 3 and calc.Y == 5'")
        self.assertEqual((res["total"], res["proven"], res["others"]), (3, 2, 1), res)
        self.assertIn("X = 0", res["unproven"][0]["text"])

    def test_the_merge_cannot_hide_a_rewritten_line_or_a_resolution(self):
        def git(*args):
            subprocess.run(["git", "-C", self.repo, *args], check=True, capture_output=True)
        self.touched()
        git("checkout", "-qb", "batch")
        self.commit(self.MINE, f"{self.tid} Return 2 from f")
        self.commit(AFTER.replace("return 2", "return 3", 1), "T-9999 Rewrite f and g")
        git("checkout", "-q", "-")
        git("merge", "--no-ff", "-q", "--no-commit", "batch")
        self.commit(AFTER.replace("return 2", "return 3", 1).replace("X = 0\n", ""), "Land both and drop X")
        res = self.prove("python3 -c 'import calc; assert calc.f() == 3'")
        self.assertEqual((res["total"], res["proven"]), (3, 1), res)

    def test_another_id_credits_a_commit_only_where_it_names_the_owner(self):
        self.commit(self.MINE, f"Return 2 ({self.tid})")
        self.touched()
        for subject, kept in ((f"Return 2 from g after T-9999\n\nSampo-Task: {self.tid}", True),
                              (f"T-9999 Return 2 from g\n\nSampo-Task: {self.tid}", True),
                              ("Return 2 from g, a regression of T-9999", True),
                              ("Return 2 from g (a follow-up of T-9999)", True),
                              ("Return 2 from g (T-9999)", False), ("T-9999: Return 2 from g", False),
                              ("Fix review finding (T-9999): return 2 from g", False),  # T-14721: and these two forms
                              ("SECURITY T-9999: return 2 from g", False), ("WIP: T-9999 kept", False),
                              ("Return 2 from g\n\nSampo-Task: T-9999", False),
                              ("Return 2 from g\n\nForeman-Task: T-9999", False)):
            with self.subTest(subject=subject):
                self.commit(AFTER, subject)
                self.assertEqual(self.prove()["total"], 2 if kept else 1)
                subprocess.run(["git", "-C", self.repo, "reset", "-q", "--hard", "HEAD~1"], check=True)

    def test_own_lines_that_another_task_indented_or_moved_stay(self):
        mine = "def h(flag):\n    total = 40\n    total += 2\n    return total\n"
        self.commit(BEFORE + "\n\n" + mine, f"Add h ({self.tid})")
        wrapped = mine.replace("    total = 40\n    total += 2\n", "    if flag:\n        total = 40\n        total += 2\n")
        for text in (BEFORE + "\n\n" + wrapped, mine + "\n\n" + BEFORE):
            with self.subTest(text=text):
                self.commit(text, "T-9999 Reshape h")
                res = self.prove("python3 -c 'import calc'")
                self.assertTrue(any("total = 40" in u["text"] for u in res["unproven"]), res)
                subprocess.run(["git", "-C", self.repo, "reset", "-q", "--hard", "HEAD~1"], check=True)

    def test_a_deletion_of_a_line_that_came_in_after_the_start_is_put_back_on_its_own(self):
        """T-14721: no hunk of the range shows it. It kept the whole file instead: 530 changes for T-9589, none of them
        the deletion."""
        self.commit(BEFORE.replace("X = 0", "X = 0\nLATER = 1"), "T-9999 Add LATER")
        self.commit(self.MINE.replace("X = 0", "X = 0\nLATER = 1"), f"Return 2 ({self.tid})")
        self.commit(self.MINE, f"Drop LATER ({self.tid})")
        self.commit("A = 1\nB = 2\n\n\n" + AFTER, "T-9999 Return 2 from g too, A and B")
        res = self.prove()
        self.assertEqual((res["total"], res["proven"], res["others"]), (2, 1, 2), res)
        self.assertEqual(res["unproven"][0]["text"], "LATER = 1")
        self.assertIn("after line 9", res["unproven"][0]["at"], "after X = 0, four lines further down by now")
        res = self.prove("python3 -c 'import calc; assert calc.f() == 2 and not hasattr(calc, \"LATER\")'")
        self.assertEqual((res["total"], res["proven"]), (2, 2), res)

    def test_a_deletion_at_the_top_of_the_file_is_put_back_there(self):  # T-14721
        self.commit("TOP = 1\n" + BEFORE, "T-9999 Add TOP")
        self.commit(self.MINE, f"Return 2, drop TOP ({self.tid})")
        self.commit(AFTER, "T-9999 Return 2 from g too")
        res = self.prove("python3 -c 'import calc; assert calc.f() == 2 and not hasattr(calc, \"TOP\")'")
        self.assertEqual((res["total"], res["proven"], res["others"]), (2, 2, 1), res)

    def test_a_deleted_line_counts_though_the_same_text_stands_elsewhere(self):  # T-14721, review
        self.commit(BEFORE + "X = 0\n", "T-9999 Set X again")
        self.commit(self.MINE, f"Return 2, set X once ({self.tid})")
        self.commit(AFTER, "T-9999 Return 2 from g too")
        res = self.prove()
        self.assertEqual((res["total"], res["proven"], res["others"]), (2, 1, 1), res)
        self.assertEqual(res["unproven"][0]["text"], "X = 0")

    def test_lines_this_task_moved_or_that_came_back_are_not_put_back(self):  # T-14721, review
        later = "def later():\n    return 'came in after the start'\n\n\n"
        self.commit(later + BEFORE, "T-9999 Add later")
        self.commit(self.MINE + "\n\n" + later.rstrip("\n") + "\n", f"Return 2, later goes last ({self.tid})")
        self.commit(self.MINE.replace("X = 0", "X = 4") + "\n\n" + later.rstrip("\n") + "\n", "T-9999 X is 4")
        res = self.prove("python3 -c 'import calc; assert calc.f() == 2 and calc.later()'")
        self.assertEqual((res["total"], res["proven"], res["others"]), (2, 2, 1), res)

    def test_a_line_copied_to_another_function_still_counts_as_deleted_from_the_first(self):  # T-14721, review
        guard = "    if n < 0:\n        raise ValueError('a negative count came in')\n"
        later = "\n\ndef later(n):\n{}    return n\n"
        self.commit(BEFORE + later.format(guard), "T-9999 Add later")
        self.commit("def mine(n):\n" + guard + "    return -n\n\n\n" + self.MINE + later.format(""),
                    f"Return 2, guard mine in place of later ({self.tid})")
        self.commit("def mine(n):\n" + guard + "    return -n\n\n\n" + self.MINE.replace("X = 0", "X = 4") + later.format(""), "T-9999 X is 4")
        res = self.prove()
        self.assertTrue(any("after line" in u["at"] and "negative count" in u["text"] for u in res["unproven"]), res)

    def test_a_deletion_that_others_took_back_is_not_put_back(self):  # T-14721, review
        later = BEFORE.replace("X = 0", "X = 0\nLATER = 1")
        self.commit(later, "T-9999 Add LATER")
        self.commit(self.MINE, f"Return 2, drop LATER ({self.tid})")
        self.commit(self.MINE.replace("X = 0", "X = 0\nLATER = 1"), "T-9999 LATER is needed")
        res = self.prove()
        self.assertEqual((res["total"], res["proven"], res["others"]), (1, 1, 1), res)

    def test_a_deleted_comment_that_came_in_after_the_start_is_nothing_to_prove(self):  # T-14721
        self.commit(BEFORE.replace("X = 0", "X = 0\n# a later note"), "T-9999 Add a note")
        self.commit(self.MINE, f"Return 2, drop the note ({self.tid})")
        self.commit(AFTER, "T-9999 Return 2 from g too")
        self.assertEqual(self.prove()["total"], 1)

    def test_a_deletion_whose_place_was_rewritten_since_keeps_the_new_lines_there(self):  # T-14721
        later = BEFORE.replace("X = 0\n", "X = 0\nLATER = 1\nY = 0\n")
        self.commit(later, "T-9999 Add LATER and Y")
        self.commit(later.replace("LATER = 1\n", "").replace("return 1", "return 2", 1), f"Return 2, drop LATER ({self.tid})")
        self.commit(AFTER.replace("X = 0\n", "X = 5\nY = 5\n"), "T-9999 X and Y are 5, return 2 from g too")
        res = self.prove()
        self.assertEqual((res["total"], res["proven"], res["others"]), (2, 1, 1), res)
        self.assertIn("X = 5", res["unproven"][0]["text"])

    def test_a_pending_edit_at_focus_does_not_charge_a_later_independent_change(self):
        from sampo import core as c
        # T-6710 had one pre-existing edit in one of six files. The close
        # asked it to prove all 2,041 code hunks in the entire range.
        self.write("calc.py", "NOTE = 4\n\n" + BEFORE)
        snapshot = c.worktree_tree(self.repo)
        self.commit(self.MINE, f"{self.tid} Return 2 and remove NOTE")
        self.commit(AFTER, "T-9999 Change g")
        res = self.prove(focus=snapshot)
        self.assertEqual((res["total"], res["proven"], res["others"]), (2, 1, 1), res)
        self.assertIn("NOTE = 4", res["unproven"][0]["text"])

    def test_a_replacement_of_the_snapshot_only_value_needs_proof(self):
        from sampo import core as c
        self.write("calc.py", BEFORE.replace("X = 0", "X = 7"))
        snapshot = c.worktree_tree(self.repo)
        self.commit(self.MINE, f"{self.tid} Return 2 from f")
        self.commit(AFTER.replace("X = 0", "X = 9"), "T-9999 Change X and g")
        res = self.prove(focus=snapshot)
        self.assertEqual((res["total"], res["proven"], res["others"]), (2, 1, 1), res)
        self.assertIn("X = 7", res["unproven"][0]["text"])

    def test_a_shift_at_focus_keeps_our_first_cut_after_a_rewrite(self):
        from sampo import core as c
        prefix = "NOTE = 4\n\n"
        self.write("calc.py", prefix + BEFORE)
        snapshot = c.worktree_tree(self.repo)
        self.commit(prefix + self.MINE, f"{self.tid} Return 2 from f")
        self.commit(prefix + AFTER.replace("return 2", "return 3", 1), "T-9999 Rewrite f and g")
        res = self.prove("python3 -c 'import calc; assert calc.f() == 3'", focus=snapshot)
        self.assertEqual((res["total"], res["proven"], res["others"]), (1, 1, 1), res)

    def test_an_insertion_at_a_deletion_in_the_focus_tree_stays_in_scope(self):
        from sampo import core as c
        self.write("calc.py", BEFORE.replace("X = 0\n", ""))
        snapshot = c.worktree_tree(self.repo)
        self.commit(self.MINE, f"{self.tid} Return 2 from f")
        self.commit(AFTER, "T-9999 Change g")
        res = self.prove(focus=snapshot)
        self.assertEqual((res["total"], res["proven"], res["others"]), (2, 1, 1), res)
        self.assertIn("X = 0", res["unproven"][0]["text"])

    def test_a_start_off_the_trunks_own_line_still_keeps_this_tasks_deletion(self):
        def git(*args):
            subprocess.run(["git", "-C", self.repo, *args], check=True, capture_output=True)
        start = BEFORE.replace("X = 0", "FIRST = 1")
        git("checkout", "-qb", "side")
        self.commit(start, "T-9999 Rename X")
        side = subprocess.run(["git", "-C", self.repo, "rev-parse", "HEAD"], check=True, capture_output=True, text=True).stdout.strip()
        gone = start.replace("FIRST = 1\n\n\n", "")
        self.commit(gone, f"{self.tid} Drop FIRST")
        git("checkout", "-q", "-")
        self.commit("z = 1\n", "T-9999 Another file", "z.py")
        git("merge", "--no-ff", "-qm", "Merge T-8888: batch 3", "side")
        self.commit("return 2".join(gone.rsplit("return 1", 1)), "T-9999 Return 2 from g")
        res = self.prove("python3 -c 'import calc; assert not hasattr(calc, \"FIRST\")'", start=side)
        self.assertEqual((res["total"], res["proven"], res["others"]), (1, 1, 1), res)

    def test_a_short_line_this_task_removed_beside_another_tasks_removal_stays(self):
        def git(*args):
            subprocess.run(["git", "-C", self.repo, *args], check=True, capture_output=True)
        start = BEFORE.replace("X = 0\n", "X=0\nother = f()\n")
        git("checkout", "-qb", "side")
        self.commit(start, "T-9999 Call f")
        side = subprocess.run(["git", "-C", self.repo, "rev-parse", "HEAD"], check=True, capture_output=True, text=True).stdout.strip()
        self.commit(start.replace("X=0\n", "").replace("return 1", "return 2", 1), f"{self.tid} Drop X and return 2")
        git("checkout", "-q", "-")
        self.commit("z = 1\n", "T-9999 Another file", "z.py")
        git("merge", "--no-ff", "-qm", "Merge T-8888: batch 3", "side")
        self.commit(start.replace("X=0\nother = f()\n", "").replace("return 1", "return 2", 1), "T-9999 Drop the call")
        res = self.prove(start=side)
        self.assertIn("X=0", str(res["unproven"]), res)
        self.assertEqual((res["total"], res["proven"], res["others"]), (2, 1, 0))

    def test_own_lines_that_another_task_moved_between_this_tasks_files_stay(self):
        body = "def h():\n    total = 40\n    total += 2\n    return total\n"
        self.write("util.py", "U = 1\n")
        self.commit(BEFORE + "\n\n" + body, f"Add h and util ({self.tid})")
        self.write("util.py", "U = 1\n\n\n" + body)
        self.commit(BEFORE, "T-9999 Move h to util")
        res = self.prove("python3 -c 'import calc, util'")
        self.assertTrue(any("total = 40" in u["text"] for u in res["unproven"]), res)

    def test_uncommitted_edits_keep_every_hunk_of_the_file(self):
        self.commit(self.MINE, f"Return 2 ({self.tid})")
        self.commit(AFTER, "T-9999 Return 2 from g too")
        self.write("calc.py", AFTER.replace("X = 0", "X = 3"))
        res = self.prove()
        self.assertEqual((res["total"], res["proven"]), (3, 1))

    def test_another_tasks_addition_cannot_prove_either_side_of_it(self):
        # T-14725: a single insertion in the combined diff, with two runs of our lines.
        left = BEFORE.replace("X = 0", "X = 0\nFIRST = 1\nLAST = 2")
        self.commit(left, f"Add FIRST and LAST ({self.tid})")
        self.commit(left.replace("FIRST = 1", "FIRST = 1\nOTHER = 3"), "T-9999 Add OTHER")
        res = self.prove("python3 -c 'import calc; assert calc.OTHER == 3'")
        self.assertEqual((res["total"], res["proven"], res["others"]), (1, 0, 0), res)
        self.assertEqual(res["unproven"][0]["text"], "FIRST = 1 LAST = 2")
        for name in ("FIRST", "LAST"):
            res = self.prove(f"python3 -c 'import calc; assert hasattr(calc, \"{name}\")'")
            self.assertEqual((res["total"], res["proven"]), (1, 1), res)

    def test_a_mixed_replacement_still_restores_the_original_block(self):
        mine = BEFORE.replace("X = 0", "FIRST = 1")
        self.commit(mine, f"Replace X ({self.tid})")
        self.commit(mine.replace("FIRST = 1", "FIRST = 1\nOTHER = 3"), "T-9999 Add OTHER")
        res = self.prove("python3 -c 'import calc; assert not hasattr(calc, \"X\") or hasattr(calc, \"OTHER\")'")
        self.assertEqual((res["total"], res["proven"]), (1, 1), res)

    def test_a_note_does_not_claim_the_code_added_next_to_it(self):
        mine = self.MINE.replace("X = 0", "X = 0\n# note")
        self.commit(mine, f"Return 2 and note X ({self.tid})")
        self.commit(mine.replace("# note", "# note\nOTHER = 3"), "T-9999 Add OTHER")
        res = self.prove()
        self.assertEqual((res["total"], res["proven"], res["words"]), (1, 1, 1), res)

    def test_a_change_in_another_tasks_new_function_does_not_erase_the_function(self):
        self.commit("def helper():\n    return 7\n", "T-9999 Add helper", "fresh.py")
        self.commit("def helper():\n    noise = 3\n    return 7\n", f"Add noise ({self.tid})", "fresh.py")
        res = self.prove("python3 -c 'import fresh; assert fresh.helper() == 7'")
        self.assertEqual((res["total"], res["proven"]), (1, 0), res)
        self.assertEqual(res["unproven"][0]["text"], "noise = 3")

    def test_a_broken_split_checks_the_whole_insertion_and_reports_the_neighbour(self):
        # Cutting the condition alone leaves an unexpected indent. An import
        # must still pass, a check for FIRST must fail with the block removed.
        mine = BEFORE.replace("X = 0\n", "X = 0\nif not X:\n    FIRST = 1\n")
        self.commit(mine, f"Add a condition ({self.tid})")
        self.commit(mine.replace("if not X:\n", "if not X:\n    OTHER = 3\n"), "T-9999 Add a body")
        for check, proven in (("import calc", 0), ("import calc; assert calc.FIRST == 1", 1)):
            with self.subTest(check=check):
                res = self.prove(f"python3 -c '{check}'")
                self.assertEqual((res["total"], res["proven"], res["not_run"]), (1, proven, 0), res)
                self.assertEqual(len(res["unproven"]), 1 - proven)
                row, = res["shared"]
                self.assertEqual((row["file"], row["neighbours"]), ("calc.py", 1))
                self.assertIn("+6,3", row["at"])

    def test_invalid_loop_reversals_use_the_tasks_edits_together_and_keep_other_owners(self):
        # T-14668: putting the continue into the function or the return into the loop proves nothing by itself.
        old = "for x in (1,):\n    if x:\n        continue\n\nX = 0\nY = 4\n"
        self.commit(old, "Start with a loop")
        start = subprocess.check_output(["git", "-C", self.repo, "rev-parse", "HEAD"], text=True).strip()
        now = "def apply(x):\n    if x:\n        return\n\nX = 2\nY = 4\n"
        self.commit(now, f"{self.tid} Use a helper and set X")
        self.commit(now + "\nOTHER = 3\n", "T-9999 Another task owns this value")
        for check, proven in (("assert calc.OTHER == 3", 0), ("assert hasattr(calc, \"apply\")", 2)):
            with self.subTest(check=check):
                log = os.path.join(self.tmp, "calls")
                res = self.prove(f"echo x >> {log}; python3 -c 'import calc; {check}'", start=start)
                self.assertEqual((res["total"], res["proven"], res["skipped"]), (3, proven, []), res)
                self.assertEqual(len(res["unproven"]), 3 - proven)
                self.assertTrue(any("X = 2" in u["text"] for u in res["unproven"]))
                self.assertEqual([r["pieces"] for r in res["joint"]], [3, 3])
                self.assertEqual({r["file"] for r in res["joint"]}, {"calc.py"})
                self.assertEqual(len(read_text(log).splitlines()), 3)  # control, one joint run and one valid single
                os.unlink(log)

    def test_joint_failure_does_not_prove_independent_pieces_before_or_after_the_pair(self):
        self.commit("A = 1\n\nfor x in (1,):\n    if x:\n        continue\n\nB = 1\n", "Start with a loop")
        start = subprocess.check_output(["git", "-C", self.repo, "rev-parse", "HEAD"], text=True).strip()
        self.commit("A = 2\n\ndef apply(x):\n    if x:\n        return\n\nB = 2\n", f"{self.tid} Extract a helper")
        res = self.prove("python3 -c 'import calc; assert hasattr(calc, \"apply\")'", start=start)
        self.assertEqual((res["total"], res["proven"], res["skipped"]), (4, 2, []), res)
        self.assertEqual(len(res["joint"]), 2)
        self.assertEqual(len(res["unproven"]), 2)
        for value in ("A = 2", "B = 2"):
            self.assertTrue(any(value in u["text"] for u in res["unproven"]), res)
        self.assertFalse({r["at"] for r in res["joint"]} & {u["at"] for u in res["unproven"]})

    def test_uncompilable_partial_reversal_handles_all_compiler_failures(self):
        from sampo import cli
        self.write("calc.py", "x = 2\n")
        for error in (ValueError, RecursionError):
            with self.subTest(error=error), mock.patch.object(cli, "compile", side_effect=error, create=True), \
                    mock.patch.object(cli.c, "_git", side_effect=["before", "different"]):
                self.assertTrue(cli._invalid_python_reversal(self.repo, "start", "calc.py"))

    def test_even_a_joint_reversal_cannot_discard_a_later_owners_loop_change(self):
        self.commit("for x in (1,):\n    if x:\n        continue\n\nX = 0\n", "Start with a loop")
        start = subprocess.check_output(["git", "-C", self.repo, "rev-parse", "HEAD"], text=True).strip()
        self.commit("for x in (1,):\n    if x:\n        pass\n\nX = 2\n", f"{self.tid} No continue and set X")
        self.commit("def apply(x):\n    if x:\n        pass\n\nX = 2\n", "T-9999 Extract a helper")
        res = self.prove("python3 -c 'import calc; assert calc.X == 2'", start=start)
        self.assertEqual((res["total"], res["proven"], len(res["skipped"])), (1, 1, 1), res)
        self.assertIn("syntax", res["skipped"][0])
        self.assertFalse(res.get("joint"))

    def test_an_exact_reversal_of_an_actual_syntax_fix_still_runs_the_check(self):
        self.commit("def f()\n    return 1\n", "Start with a missing colon")
        start = subprocess.check_output(["git", "-C", self.repo, "rev-parse", "HEAD"], text=True).strip()
        self.commit("def f():\n    return 1\n", f"{self.tid} Add the colon")
        res = self.prove("python3 -c 'import calc'", start=start)
        self.assertEqual((res["total"], res["proven"], res["skipped"]), (1, 1, []), res)

    def test_a_joint_reversal_preserves_the_other_lines_of_a_mixed_insertion(self):
        from sampo import cli
        path = os.path.join(self.repo, "calc.py")
        self.write("calc.py", "def f(x):\n    if x:\n        return\nOTHER = 3\nMINE = 1\n")
        group = [("", "@@ -1 +1 @@\n-for x in (1,):\n+def f(x):\n"),
                 ("", "@@ -3 +3 @@\n-        continue\n+        return\n"),
                 ("", "@@ -3,0 +4,2 @@\n+OTHER = 3\n+MINE = 1\n", {4})]
        self.assertIsNone(cli._reverse_python_group(path, group))
        self.assertEqual(read_text(path), "for x in (1,):\n    if x:\n        continue\nOTHER = 3\n")

    def test_a_capped_audit_does_not_reverse_hunks_beyond_the_limit(self):
        from types import SimpleNamespace
        from sampo import cli, core as c
        self.commit("for x in (1,):\n    if x:\n        continue\n", "Start with a loop")
        start = subprocess.check_output(["git", "-C", self.repo, "rev-parse", "HEAD"], text=True).strip()
        self.commit("def apply(x):\n    if x:\n        return\n", f"{self.tid} Use a helper")
        p = c.find_project(self.repo)
        b = c.find_brief(p, self.tid)
        b.meta.update(base=start, base_tree=None)
        args = SimpleNamespace(run="python3 -c 'import calc'", quiet=True, max=1, timeout=30)
        self.assertEqual(cli.task_prove_hunks(p, b, args, snapshot=cli._proof_snapshot(p, b)), 1)
        self.assertEqual((args.hunks_result["total"], args.hunks_result["not_run"]), (0, 1))
        self.assertIn("--max", args.hunks_result["skipped"][0])

    def test_a_compile_limit_does_not_retry_or_write_a_split_insertion(self):
        from sampo import cli
        path = os.path.join(self.repo, "calc.py")
        text = "if True:\n    if True:\n        OTHER = 3\n"
        self.write("calc.py", text)
        for failure in (ValueError, RecursionError):
            with self.subTest(failure=failure), mock.patch.object(cli, "compile", side_effect=failure, create=True) as check:
                why = cli._revert_hunk(path, "", "@@ -1,0 +2,2 @@\n+    if True:\n+        OTHER = 3\n", {2})
                self.assertIn("could not check Python syntax", why)
                check.assert_called_once()
                self.assertEqual(read_text(path), text)

    def test_when_even_the_whole_insertion_breaks_python_it_is_not_run(self):
        from sampo import cli
        path = os.path.join(self.repo, "calc.py")
        text = "if True:\n    if True:\n        OTHER = 3\n"
        self.write("calc.py", text)
        why = cli._revert_hunk(path, "", "@@ -1,0 +2,2 @@\n+    if True:\n+        OTHER = 3\n", {2})
        self.assertIn("syntax", why)
        with open(path, encoding="utf-8") as fh:
            self.assertEqual(fh.read(), text)

    def test_a_hunk_that_mixes_owners_and_a_commit_that_names_both_stay(self):
        self.commit(self.MINE.replace("X = 0", "X = 0\nY = 1"), f"Return 2 ({self.tid})")
        self.commit(AFTER.replace("X = 0", "X = 0\nY = 1\nZ = 2"), f"{self.tid} T-9999 Return 2 from g too")
        self.commit(AFTER.replace("X = 0", "W = 5\nX = 0\nY = 1\nZ = 2"), "T-9999 Add W")
        res = self.prove()
        self.assertEqual((res["total"], res["proven"], res["others"]), (3, 1, 1), res)
        self.assertNotIn("W = 5", str(res["unproven"]))

    def test_a_deletion_stays_with_the_task_that_made_it(self):
        start = BEFORE.replace("X = 0", "X = 0\n\n\nFIRST = 1\n\n\nSECOND = 2")
        self.commit(start, "T-9999 Two more names")
        subprocess.run(["git", "-C", self.repo, "commit", "--allow-empty", "-qm", "start"], check=True)
        self.fm("task", "drop", self.tid, "restart", check=False)
        self.tid = json.loads(self.fm("task", "new", "Drop FIRST", "--type", "FIX", "--tier", "S", "--ac", "x :: true",
                                      "--step", "change it", "--json").stdout)["id"]
        self.fm("focus", self.tid)
        self.commit(start.replace("FIRST = 1\n", ""), f"Drop FIRST ({self.tid})")
        self.commit(start.replace("FIRST = 1\n", "").replace("SECOND = 2", "").replace("return 1", "return 2"),
                    "T-9999 Drop SECOND and change f and g")
        res = self.prove("python3 -c 'import calc; assert not hasattr(calc, \"FIRST\")'")
        self.assertEqual((res["total"], res["proven"]), (1, 1), res)
        self.assertEqual(res["others"], 3)

    def test_when_nothing_is_left_of_its_own_work_every_hunk_stays_and_nothing_passes_by_default(self):
        self.commit(BEFORE.replace("X = 0", "X = 0\nNEW = 1"), f"Add NEW ({self.tid})")
        self.commit(AFTER, "T-9999 Drop NEW and return 2 from both")
        res = self.prove()
        self.assertEqual((res["total"], len(res["unproven"]), res["others"]), (2, 1, 0))

    def test_a_line_this_task_replaced_stays_its_own_after_another_task_rewrote_it(self):
        self.commit(self.MINE, f"Return 2 ({self.tid})")
        self.commit(BEFORE.replace("return 1", "return 3"), "T-9999 Return 3 from both")
        res = self.prove("python3 -c 'import calc; assert calc.f() == 3'")
        self.assertEqual((res["total"], res["proven"], res["others"]), (1, 1, 1))

    def test_work_that_came_in_with_a_batch_merge_that_does_not_name_the_task_stays(self):
        def git(*args):
            subprocess.run(["git", "-C", self.repo, *args], check=True, capture_output=True)
        git("checkout", "-qb", "batch")
        self.commit(self.MINE.replace("X = 0\n", ""), f"{self.tid} Return 2 and drop X")
        git("checkout", "-q", "-")
        self.commit("z = 1\n", "T-9999 Another file", "z.py")
        git("merge", "--no-ff", "-qm", "Merge T-8888: batch 3", "batch")
        self.commit(AFTER.replace("X = 0\n", ""), "T-9999 Return 2 from g too")
        res = self.prove("python3 -c 'import calc; assert calc.f() == 2 and not hasattr(calc, \"X\")'")
        self.assertEqual((res["total"], res["proven"]), (2, 2), res)
        self.assertEqual(res["others"], 1)

    def test_another_tasks_function_in_this_tasks_new_file_is_left_out(self):
        self.commit("def a():\n    return 1\n", f"Add a ({self.tid})", "fresh.py")
        self.commit("def a():\n    return 1\n\n\ndef z():\n    return 9\n", "T-9999 Add z", "fresh.py")
        res = self.prove("python3 -c 'import fresh; assert fresh.a() == 1'")
        self.assertEqual((res["total"], res["proven"], res["others"]), (1, 1, 1), res)

    def test_an_explicit_audit_still_reads_the_whole_range(self):
        from types import SimpleNamespace
        from sampo import cli, core as c
        self.commit(self.MINE, f"Return 2 ({self.tid})")
        self.commit(AFTER, "T-9999 Return 2 from g too")
        p = c.find_project(self.repo)
        args = SimpleNamespace(quiet=True, run=CHECK, timeout=30, max=50)
        cli.task_prove_hunks(p, c.find_brief(p, self.tid), args)
        self.assertEqual((args.hunks_result["total"], args.hunks_result["proven"]), (2, 1))


class Fallback(ForemanTestCase):
    """T-0297: in Foreman's own checkout, a mutation that crashes the hook falls back to HEAD's code — which in the
    proof worktree must be the task's base, not the unmutated tree, or the crash is masked."""

    def test_only_an_abandoned_registered_hunk_checkout_is_reaped(self):
        from sampo import cli, core as c, lanes
        self.fm("init")
        stamp = int(time.time() - 3600)
        for name, text in ((".gitignore", "personal-cache\n"), ("keep.txt", "original")):
            with open(os.path.join(self.repo, name), "w") as f:
                f.write(text)
        subprocess.run(["git", "-C", self.repo, "add", ".gitignore", "keep.txt"], check=True)
        tree = c._git(self.repo, "write-tree").strip()
        sha = c._git(self.repo, "-c", "user.name=Sampo", "-c", "user.email=foreman@localhost",
                     "commit-tree", "--no-gpg-sign", tree, "-m", "sampo prove --hunks base").strip()

        def checkout(commit=sha, owner=90000001, when=stamp, prefix="fm-hunks-", repo=self.repo):
            folder = c.scratch_tree(prefix, repo)
            c.scratch_release(folder)
            wt = os.path.join(folder, "wt")
            subprocess.run(["git", "-C", self.repo, "worktree", "add", "-q", "--detach", wt, commit], check=True)
            with open(folder + ".lock", "w") as fh:
                fh.write(f"{owner} {when}\n")
            os.utime(folder, (when, when))
            return folder

        young = checkout(when=int(time.time()))
        with mock.patch.object(c, "_git", side_effect=AssertionError("git for fresh scratch")), \
                mock.patch.object(os, "open", side_effect=AssertionError("opened a fresh lease")):
            cli._reap_hunk_checkout(self.repo)
        malformed = checkout(owner=10 ** 40)
        with mock.patch.object(c, "_alive", side_effect=OverflowError("invalid pid")) as alive:
            cli._reap_hunk_checkout(self.repo)
            alive.assert_not_called()
        dead = checkout()
        held = checkout()
        lease = c.lock_hold(held + ".lock")
        self.addCleanup(lease.close)
        locked = checkout()
        subprocess.run(["git", "-C", self.repo, "worktree", "lock", os.path.join(locked, "wt")], check=True)
        keep = [held, locked, malformed, young, checkout("HEAD"), checkout(owner=os.getpid()),
                checkout(prefix="fm-prove-"), checkout(repo=os.path.join(self.tmp, "different-project"))]
        with mock.patch.object(c, "_alive", side_effect=lambda pid: pid != 90000001):
            for cwds in (None, [os.path.join(dead, "wt", "active")]):
                with mock.patch.object(lanes, "_cwds", return_value=cwds):
                    cli._reap_hunk_checkout(self.repo)
                    self.assertTrue(os.path.isdir(dead))
            with mock.patch.object(lanes, "_cwds", return_value=[]):
                cli._reap_hunk_checkout(self.repo)
        listing = c._git(self.repo, "worktree", "list", "--porcelain", fresh=True)
        self.assertNotIn(dead, listing)
        self.assertFalse(os.path.lexists(dead) or os.path.lexists(dead + ".lock"))
        for folder in keep:
            self.assertIn(folder, listing)
            self.assertTrue(os.path.isdir(os.path.join(folder, "wt")) and os.path.isfile(folder + ".lock"))
        for name in ("untracked.txt", "personal-cache", "keep.txt"):
            folder = checkout()
            path = os.path.join(folder, "wt", name)
            with open(path, "w") as f:
                f.write("interrupted experiment")
            with (mock.patch.object(c, "_alive", side_effect=lambda pid: pid != 90000001),
                  mock.patch.object(lanes, "_cwds", return_value=[])):
                cli._reap_hunk_checkout(self.repo)
            self.assertEqual(read_text(path), "interrupted experiment")
            self.assertIn(folder, c._git(self.repo, "worktree", "list", "--porcelain", fresh=True))

    def test_a_stop_while_linking_environments_unregisters_the_exact_checkout(self):
        from types import SimpleNamespace
        from sampo import cli, core as c
        self.fm("init")
        p = c.find_project(self.repo)
        with open(os.path.join(self.repo, "calc.py"), "w") as f:
            f.write(AFTER)
        b = SimpleNamespace(id="T-1", meta={})
        args = SimpleNamespace(quiet=True, run=CHECK, timeout=30, max=10)
        snap = (c.git_head(p.root), c.worktree_tree(p.root), ["calc.py"])
        before = c._git(p.root, "worktree", "list", "--porcelain", fresh=True)
        with mock.patch.object(cli, "_link_env_dirs", side_effect=SystemExit(143)) as setup:
            with self.assertRaises(SystemExit):
                cli.task_prove_hunks(p, b, args, snapshot=snap)
        scratch = os.path.dirname(setup.call_args.args[1])
        self.assertFalse(os.path.exists(scratch))
        self.assertFalse(os.path.exists(scratch + ".lock"))
        self.assertEqual(c._git(p.root, "worktree", "list", "--porcelain", fresh=True), before)

    def test_head_is_the_tasks_base_while_checks_run(self):
        self.fm("init")
        os.makedirs(os.path.join(self.repo, "plugin", "hooks"))
        with open(os.path.join(self.repo, "plugin", "hooks", "hook"), "w") as f:
            f.write("# Foreman's hook: def committed_library(): ...\n")
        with open(os.path.join(self.repo, "calc.py"), "w") as f:
            f.write(BEFORE)
        subprocess.run(["git", "-C", self.repo, "add", "-A"], check=True)
        subprocess.run(["git", "-C", self.repo, "commit", "-qm", "calc"], check=True)
        tid = json.loads(self.fm("task", "new", "Return 2", "--type", "FIX", "--tier", "S", "--ac", "x :: true",
                                 "--step", "change it", "--json").stdout)["id"]
        self.fm("focus", tid)
        with open(os.path.join(self.repo, "calc.py"), "w") as f:
            f.write(AFTER)
        log = os.path.join(self.tmp, "heads.log")
        check = (f"git rev-parse 'HEAD^{{tree}}' >> {log} && python3 -c 'import calc; "
                 f"assert calc.f() == 2 and calc.g() == 2'")
        res = json.loads(self.fm("task", "prove", tid, "--hunks", "--run", check, "--json", check=False).stdout)
        self.assertEqual((res["total"], res["proven"]), (2, 2))  # restores between hunks still work
        meta = json.loads(self.fm("task", "show", tid, "--json").stdout)["meta"]
        base_tree = subprocess.run(["git", "-C", self.repo, "rev-parse", f"{meta.get('base_tree') or meta['base']}^{{tree}}"],
                                   capture_output=True, text=True, check=True).stdout.strip()
        heads = set(read_text(log).split())
        self.assertEqual(heads, {base_tree})  # every check, baseline included, ran with HEAD at the base


class BrokenBeforeTheBody(_Case):
    """T-14724: the same tests passed on the whole change a moment before, so a set-up or an import that only the reversal
    breaks has noticed it. The rule against such runs is for the start tree of a repair (d32a2ba844)."""
    def proved(self, test, body=AFTER.replace("return 1", "return 2")):
        from types import SimpleNamespace
        from sampo import cli, core as c
        self.write("calc.py", body)
        self.write("test_calc.py", "import unittest\n" + test)
        p = c.find_project(self.repo)
        args = SimpleNamespace(quiet=True, run="python3 -m unittest test_calc", timeout=60, max=50)
        cli.task_prove_hunks(p, c.find_brief(p, self.tid), args)
        return args.hunks_result

    def test_a_set_up_that_only_the_reversal_breaks_has_noticed_it(self):
        res = self.proved("import calc\n\n\nclass T(unittest.TestCase):\n    def setUp(self):\n"
                          "        self.made = calc.made()\n\n    def test_made(self):\n        self.assertEqual(self.made, 3)\n",
                          BEFORE + "\n\ndef made():\n    return 3\n")
        self.assertEqual((res["total"], res["proven"], res["skipped"]), (1, 1, []), res)

    def test_a_test_module_that_can_no_longer_import_the_name_has_noticed_it(self):
        res = self.proved("from calc import made\n\n\nclass T(unittest.TestCase):\n    def test_made(self):\n"
                          "        self.assertEqual(made(), 3)\n", BEFORE + "\n\ndef made():\n    return 3\n")
        self.assertEqual((res["total"], res["proven"], res["skipped"]), (1, 1, []), res)

    def test_a_set_up_that_breaks_once_by_itself_proves_nothing(self):  # T-14724, review: a full disk, a port in use
        count = os.path.join(self.tmp, "runs")
        res = self.proved("import calc, os\n\n\nclass T(unittest.TestCase):\n    def setUp(self):\n"
                          f"        with open({count!r}, 'a+') as f:\n            f.write('x')\n            f.seek(0)\n"
                          "            if len(f.read()) == 2:\n                raise OSError('no space left on device')\n\n"
                          "    def test_f(self):\n        self.assertEqual(calc.f(), 1)\n", BEFORE + "\n\ndef dead():\n    return 3\n")
        self.assertEqual((res["total"], res["proven"], len(res["unproven"])), (1, 0, 1), res)

    def test_a_set_up_that_breaks_on_the_whole_change_still_proves_nothing(self):
        from sampo import cli
        with self.assertRaisesRegex(cli.UsageError, "test fixture"):
            self.proved("import calc\n\n\nclass T(unittest.TestCase):\n    def setUp(self):\n        calc.missing()\n\n"
                        "    def test_f(self):\n        self.assertEqual(calc.f(), 2)\n")


class CargoIntegration(ForemanTestCase):
    """T-14772: a Cargo integration target belongs to exactly one package."""

    source = "crates/amber/src/main.rs"
    target = "crates/amber/tests/cli.rs"
    command = "cargo test -q -p amber-cli --test cli routes_new_flag"

    def setUp(self):
        super().setUp()
        from pathlib import Path
        from sampo import core as c
        self.fm("init")
        self.root = Path(self.repo)
        self.p = c.find_project(self.repo)
        (self.root / ".gitignore").write_text("/target/\n/Cargo.lock\n")
        (self.root / "Cargo.toml").write_text('[workspace]\nmembers=["crates/amber", "crates/slate"]\nresolver="2"\n')
        for name in ("amber", "slate"):
            crate = self.root / "crates" / name
            (crate / "src").mkdir(parents=True)
            (crate / "tests").mkdir()
            (crate / "Cargo.toml").write_text(f'[package]\nname="{name}-cli"\nversion="0.1.0"\nedition="2021"\n')
            (crate / "src/main.rs").write_text('fn main() { println!("old"); }\n')
            (crate / "tests/cli.rs").write_text(
                '#[test]\nfn routes_new_flag() {\n'
                f'    let run = std::process::Command::new(env!("CARGO_BIN_EXE_{name}-cli")).output().unwrap();\n'
                '    assert_eq!(run.stdout, b"new\\n");\n}\n'
                '#[test] fn other() { assert!(true); }\n')
        subprocess.run(["git", "-C", self.repo, "add", "-A"], check=True)
        subprocess.run(["git", "-C", self.repo, "commit", "-qm", "workspace"], check=True)

    def change(self, command=None, source=None, after='fn main() { println!("new"); }\n'):
        from sampo import core as c
        tid = json.loads(self.fm("task", "new", "Route flag", "--type", "FIX", "--tier", "M",
                                 "--ac", "dispatch :: " + (command or self.command), "--step", "work in notes.md", "--json").stdout)["id"]
        self.brief = c.find_brief(self.p, tid)
        self.brief.meta["scope"] = [source or self.source, self.target]
        (self.root / (source or self.source)).write_text(after)

    def prove(self):
        from types import SimpleNamespace
        from sampo import cli
        if not shutil.which("cargo") or not shutil.which("rustc"):
            self.skipTest("no Rust toolchain")
        args = SimpleNamespace(timeout=60, json=True, run=None)
        with mock.patch.dict(os.environ, {"CARGO_NET_OFFLINE": "true"}):
            cli._ablate(self.p, self.brief, args)
        return args.ablation

    def test_inline_unit_can_prove_a_hunk_when_the_integration_survives(self):
        from sampo import cli
        source = "crates/amber/src/lib.rs"
        old = ("pub fn count() -> i32 { 1 }\n\n#[cfg(test)]\nmod tests {\n"
               "    #[test]\n    fn counts() { assert_eq!(super::count(), 2); }\n}\n")
        (self.root / source).write_text(old)
        subprocess.run(["git", "-C", self.repo, "add", source], check=True)
        subprocess.run(["git", "-C", self.repo, "commit", "-qm", "inline witness"], check=True)
        self.change("cargo test --offline -p amber-cli --lib", source, old.replace("{ 1 }", "{ 2 }"))
        self.brief.add_ac("integration", self.command.replace("routes_new_flag", "other"))
        detail = {}
        cmd, tests, _ = cli.affected(self.p, self.brief, inline=detail)
        self.assertCountEqual(tests, [self.target, source + "::tests::counts"])
        self.assertIn("--lib", cmd)
        self.assertIn("--test cli other", cmd)
        self.assertEqual(cmd.count("--offline"), 2)
        passed = "running 1 test\ntest other ... ok\ntest result: ok. 1 passed; 0 failed;\n"
        unit = passed.replace("other", "tests::counts")
        self.assertTrue(cli._cargo_passed(passed + unit, detail))
        self.assertFalse(cli._cargo_passed(passed + passed, detail))
        self.assertFalse(cli._cargo_passed("running 0 tests\n" + unit, detail))
        got = self.prove()
        self.assertEqual((got.get("proven"), got.get("total")), (1, 1), got)

    def test_T14744_each_changed_rust_source_owns_its_inline_test_and_a_weakened_one_stays_unproven(self):
        from sampo import cli
        amber, slate = "crates/amber/src/lib.rs", "crates/slate/src/lib.rs"

        def body(name, value):
            return (f"pub fn count() -> i32 {{ {value} }}\n#[cfg(test)]\nmod tests {{\n    #[test]\n"
                    f"    fn {name}() {{ assert_eq!(super::count(), {value}); }}\n}}\n")
        for path, name in ((amber, "counts_amber"), (slate, "counts_slate")):
            (self.root / path).write_text(body(name, 1))
        subprocess.run(["git", "-C", self.repo, "add", "-A"], check=True)
        subprocess.run(["git", "-C", self.repo, "commit", "-qm", "inline witnesses"], check=True)
        self.change("cargo test --offline -p amber-cli --lib", amber, body("counts_amber", 2))
        (self.root / slate).write_text(body("counts_slate", 2))
        self.brief.add_ac("inline", "cargo test --lib")  # one unit command, read for each changed source's own package
        detail, why = {}, {}
        cmd, tests, _ = cli._inline_selection(self.repo, self.brief, [amber, slate], detail, why)
        labels = [amber + "::tests::counts_amber", slate + "::tests::counts_slate"]
        self.assertTrue(set(labels) <= set(tests), tests)
        self.assertEqual(sorted(why["sources"]["inline Rust unit test"]), labels)
        links = [t for t in detail["integrations"] if t.get("cargo")]
        self.assertEqual(sorted(t["path"] for t in links), [amber, slate])
        self.assertIn("--manifest-path crates/amber/Cargo.toml", cmd)
        self.assertIn("--manifest-path crates/slate/Cargo.toml", cmd)
        ok = "running 1 test\ntest tests::counts_amber ... ok\ntest result: ok. 1 passed; 0 failed;\n"
        ok += "running 1 test\ntest tests::counts_slate ... ok\ntest result: ok. 1 passed; 0 failed;\n"
        self.assertTrue(cli._cargo_passed(ok, {"integrations": links}))
        weak = ok.replace("test tests::counts_slate ... ok", "test tests::counts_slate ... FAILED")
        self.assertFalse(cli._cargo_passed(weak, {"integrations": links}), "one weakened test leaves its source unproven")

    def test_a_module_path_filter_selects_the_target_that_holds_the_module(self):
        # T-14772: `parser::empty` names fn empty in mod parser: no fn is ever spelled with `::`
        from sampo import cli
        (self.root / self.target).write_text(
            "mod parser {\n    #[test]\n    fn empty_input() {}\n}\nmod lexer {\n    #[test]\n    fn is_blank() {}\n}\n")
        self.change("cargo test --offline -p amber-cli parser::empty")
        self.brief.meta["scope"] = [self.source, self.target]
        paths = [self.source, self.target]
        checks = cli._cargo_integrations(self.repo, self.brief, paths)
        self.assertEqual([t["path"] for t in checks], [self.target])
        self.assertIn("--test cli", checks[0]["run"])
        self.assertIn("parser::empty", checks[0]["run"])
        # libtest matches the whole path: another module, a name the filter starts midway or an inexact one is no match
        for name in ("writer::empty", "lexer::blank", "parser::empty -- --exact"):
            with self.subTest(name=name):
                self.brief.verify_cmds = lambda name=name: [("x", f"cargo test --offline -p amber-cli {name}")]
                self.assertEqual(cli._cargo_integrations(self.repo, self.brief, paths), [])

    def test_inline_owner_is_independent_of_integration_order_and_presence(self):
        from sampo import cli
        source = "crates/slate/src/lib.rs"
        body = "pub fn count() -> i32 { 2 }\n#[cfg(test)] mod tests { #[test] fn counts() { assert_eq!(super::count(), 2); } }\n"
        self.change("cargo test -p amber-cli --lib", source, body)
        self.brief.add_ac("inline", "cargo test --lib")
        for name in ("amber", "slate"):
            self.brief.add_ac(name, self.command.replace("amber-cli", name + "-cli").replace("routes_new_flag", "other"))
        (self.root / "Cargo.lock").touch()
        checks = cli._cargo_integrations(self.repo, self.brief, [self.source, source])
        self.assertEqual([t["package_name"] for t in checks], ["amber-cli", "slate-cli"])
        # Supply real workspace targets in both orders and with only the sibling's integration test.
        for targets in (checks, checks[::-1], checks[:1]):
            with self.subTest(targets=[t["path"] for t in targets]), mock.patch.object(
                    cli, "_cargo_integrations", return_value=targets.copy()):
                detail, why = {}, {}
                cmd, tests, _ = cli._inline_selection(self.repo, self.brief, [source], detail, why)
                label = source + "::tests::counts"
                self.assertEqual(tests, sorted(t["path"] for t in targets) + [label])
                self.assertEqual(why["sources"]["inline Rust unit test"], [label])
                self.assertEqual(why["sources"]["Cargo integration test"], sorted(t["path"] for t in targets))
                unit = cmd.split(" && ")[-1]
                self.assertIn("--manifest-path crates/slate/Cargo.toml", unit)
                self.assertIn("-p slate-cli", unit)
                self.assertNotIn("amber", unit)
                self.assertIn("--locked", unit)
                self.assertIn("--offline", unit)
                self.assertEqual(detail["integrations"][-1]["cargo"], ["tests::counts"])

    def test_inline_without_an_integration_target_is_bound_to_its_own_manifest(self):
        from sampo import cli
        from types import SimpleNamespace
        source = "crates/slate/src/lib.rs"
        old = ("pub fn count() -> i32 { 1 }\n\n#[cfg(test)]\nmod tests {\n"
               "    #[test]\n    fn counts() { assert_eq!(super::count(), 2); }\n}\n")
        (self.root / source).write_text(old)
        (self.root / "crates/slate/tests/cli.rs").unlink()
        (self.root / "crates/amber/src/lib.rs").write_text("#[cfg(test)] mod tests { #[test] fn counts() {} }\n")
        with (self.root / "Cargo.toml").open("a") as f:
            f.write('default-members=["crates/amber"]\n')
        subprocess.run(["git", "-C", self.repo, "add", "-A"], check=True)
        subprocess.run(["git", "-C", self.repo, "commit", "-qm", "duplicate unit test names"], check=True)
        self.change("cargo test --lib", source, old.replace("{ 1 }", "{ 2 }"))
        detail = {}
        cmd, tests, _ = cli.affected(self.p, self.brief, inline=detail)
        self.assertEqual(tests, [source + "::tests::counts"])
        self.assertIn("--manifest-path crates/slate/Cargo.toml", cmd)
        self.assertIn("-p slate-cli", cmd)
        self.assertIn("--offline", cmd)
        self.assertNotIn("--locked", cmd)
        wrong = SimpleNamespace(verify_cmds=lambda: [(1, "cargo test --lib -p amber-cli")])
        self.assertIsNone(cli._inline_selection(self.repo, wrong, [source], {}, None))
        manifest = self.root / "crates/slate/Cargo.toml"
        text = manifest.read_text()
        for invalid in ('[workspace]', '[package]\nname="not a package"', 'bad TOML'):
            manifest.write_text(invalid)
            with self.assertRaisesRegex(cli.UsageError, "changed the Cargo inline target"):
                cli._check_inline_after(self.repo, detail)
            self.assertIsNone(cli._inline_selection(self.repo, self.brief, [source], {}, None))
        manifest.write_text(text)
        got = self.prove()
        self.assertEqual((got.get("proven"), got.get("total")), (1, 1), got)

    def test_root_target_cannot_borrow_the_workspace_default_members_harness(self):
        from sampo import cli
        from types import SimpleNamespace
        import shlex
        (self.root / "Cargo.toml").write_text(
            '[package]\nname="top"\nversion="0.1.0"\nedition="2021"\n'
            '[workspace]\nmembers=["crates/amber","crates/slate"]\ndefault-members=["crates/slate"]\n')
        (self.root / "tests").mkdir()
        (self.root / "src").mkdir()
        (self.root / "src/lib.rs").write_text("pub fn top() {}\n")
        (self.root / "tests/cli.rs").write_text("#[test] fn other() { panic!(\"root\"); }\n")
        subprocess.run(["git", "-C", self.repo, "add", "Cargo.toml", "tests", "src"], check=True)
        if not shutil.which("cargo") or not shutil.which("rustc"):
            self.skipTest("no Rust toolchain")
        subprocess.run(["cargo", "generate-lockfile", "--offline"], cwd=self.repo, check=True)
        lock = (self.root / "Cargo.lock").read_bytes()
        brief = SimpleNamespace(verify_cmds=lambda: [(1, "cargo test --test cli other -- --exact")])
        cmd, tests, _ = cli._inline_selection(self.repo, brief, ["src/lib.rs"], {}, None)
        self.assertEqual(tests, ["tests/cli.rs"])
        result = subprocess.run(shlex.split(cmd), cwd=self.repo, capture_output=True, text=True)
        self.assertIn("test other ... FAILED", result.stdout, (cmd, result.stderr))
        self.assertIn("-p top", cmd)
        self.assertIn("--locked", cmd)
        self.assertEqual((self.root / "Cargo.lock").read_bytes(), lock)

    def test_same_named_targets_are_scoped_to_the_package_of_each_source(self):
        from sampo import cli
        self.change()
        detail = {}
        cmd, tests, _ = cli.affected(self.p, self.brief, inline=detail)
        self.assertEqual(tests, [self.target])
        self.assertIn("--test cli", cmd)
        self.assertIn("--offline", cmd)
        self.assertNotIn(" -q", cmd)
        for name in ("amber", "slate"):
            path = f"crates/{name}/src/main.rs"
            data = json.loads(self.fm("impact", path, "--json").stdout)
            self.assertEqual(data["candidates"]["cargo_tests"], [f"crates/{name}/tests/cli.rs"])

    def test_sibling_target_with_a_matching_stem_is_not_a_direct_map_link(self):
        from sampo import map as smap
        source = "crates/slate/src/cli.rs"
        (self.root / source).write_text("pub fn f() {}\n")
        subprocess.run(["git", "-C", self.repo, "add", source], check=True)
        m = smap.load(self.p, rebuild=True)
        self.assertEqual(smap.tests_for(m, [source]), ["crates/slate/tests/cli.rs"])

    def test_symlinks_nested_crates_and_custom_harnesses_are_not_integration_witnesses(self):
        from sampo import map as smap
        package = self.root / "crates/amber"
        nested = package / "src/embedded"
        (nested / "src").mkdir(parents=True)
        (nested / "src/lib.rs").write_text("pub fn f() {}\n")
        (nested / "Cargo.toml").write_text('[package]\nname="embedded"\n')
        subprocess.run(["git", "-C", self.repo, "add", "crates"], check=True)
        self.assertFalse(smap.cargo_integrations(self.repo, ["crates/amber/src/embedded/src/lib.rs"]))
        manifest = package / "Cargo.toml"
        original = manifest.read_text()
        for setting in ('autotests=false\n', '[[test]]\nname="cli"\npath="other.rs"\n', '[[test]]\nname="cli"\nharness=false\n'):
            manifest.write_text(original + setting)
            self.assertFalse(smap.cargo_integrations(self.repo, [self.source]), setting)
        manifest.write_text(original)
        (self.root / self.target).unlink()
        (self.root / self.target).symlink_to(self.root / "crates/slate/tests/cli.rs")
        self.assertFalse(smap.cargo_integrations(self.repo, [self.source]))

    def test_quiet_filter_that_selects_no_test_is_not_a_green_control(self):
        self.change(self.command.replace("routes_new_flag", "absent"))
        got = self.prove()
        self.assertIn("did not run a linked Rust test by name", str(got.get("skipped")), got)

    def test_a_scoped_target_works_without_a_literal_criterion(self):
        self.change("true")
        got = self.prove()
        self.assertEqual(got.get("proven"), 1, got)

    def test_a_name_filter_without_test_selects_the_scoped_target(self):  # T-14772: kith's `-p kith-cli <name>`
        self.change("cargo test -q -p amber-cli routes_new_flag")
        got = self.prove()
        self.assertEqual(got.get("proven"), 1, got)

    def test_rewriting_the_integration_test_during_the_reversal_cannot_prove_it(self):
        (self.root / self.source).write_text(
            'fn main() { std::fs::write("tests/cli.rs", "").unwrap(); println!("old"); }\n')
        subprocess.run(["git", "-C", self.repo, "commit", "-qam", "reversal edits its own check"], check=True)
        self.change()
        got = self.prove()
        self.assertIn("changed the Cargo integration target", str(got.get("skipped")), got)

    def test_a_mixed_change_cannot_claim_a_sibling_even_when_the_test_reads_it(self):
        self.change()
        sibling = "crates/slate/src/main.rs"
        (self.root / sibling).write_text('fn main() { println!("new"); }\n')
        file = self.root / self.target
        file.write_text(file.read_text().replace("    let run", '    assert!(include_str!("../../slate/src/main.rs").contains("new"));\n    let run'))
        got = self.prove()
        self.assertEqual((got.get("proven"), got.get("total")), (1, 2), got)
        self.assertEqual([h["file"] for h in got["unproven"]], [sibling])

    def test_two_packages_need_both_controls_and_each_can_prove_only_its_own_source(self):
        from sampo import cli
        self.change()
        (self.root / "crates/slate/src/main.rs").write_text('fn main() { println!("new"); }\n')
        self.brief.add_ac("second package", self.command.replace("amber-cli", "slate-cli"))
        cmd, tests, _ = cli.affected(self.p, self.brief, inline={})
        self.assertCountEqual(tests, [self.target, "crates/slate/tests/cli.rs"])
        self.assertEqual(cmd.count("--offline"), 2)
        got = self.prove()
        self.assertEqual((got.get("proven"), got.get("total")), (2, 2), got)
        self.brief.add_ac("missing test", self.command.replace("routes_new_flag", "nonexistent"))
        got = self.prove()
        self.assertFalse(got.get("proven"), got)
        self.assertIn("did not run a linked Rust test", str(got.get("skipped")), got)

    def test_without_a_matching_task_target_neither_commands_nor_paths_can_supply_one(self):
        from types import SimpleNamespace
        from sampo import cli
        for command in (self.command + " && true", self.command + " --no-run", self.command.replace("cli routes", "../cli routes"),
                        self.command.replace("amber-cli", "slate-cli"), "cargo test --workspace --test cli"):
            brief = SimpleNamespace(verify_cmds=lambda: [(1, command)])
            self.assertIsNone(cli._inline_selection(self.repo, brief, [self.source], {}, None), command)

    def test_affected_runs_the_named_target_and_rejects_an_empty_second_filter(self):
        if not shutil.which("cargo") or not shutil.which("rustc"):
            self.skipTest("no Rust toolchain")
        for second in ("routes_new_flag", "absent"):
            with self.subTest(second=second):
                for name in ("amber", "slate"):
                    (self.root / f"crates/{name}/src/main.rs").write_text('fn main() { println!("old"); }\n')
                command = f"cargo test --quiet -p slate-cli --test cli {second}"
                tid = json.loads(self.fm("task", "new", "Run targets " + second, "--type", "FIX", "--tier", "S",
                                         "--ac", "first :: " + self.command, "--ac", "second :: " + command,
                                         "--step", "route", "--json").stdout)["id"]
                self.fm("focus", tid)
                for name in ("amber", "slate"):
                    (self.root / f"crates/{name}/src/main.rs").write_text('fn main() { println!("new"); }\n')
                result = self.fm("check", "--affected", "--json", check=False, env={"CARGO_NET_OFFLINE": "true"})
                if second == "absent":
                    self.assertNotEqual(result.returncode, 0)
                    self.assertIn("did not run a linked Rust test", result.stdout + result.stderr)
                else:
                    self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                    self.assertCountEqual(json.loads(result.stdout)["tests"], [self.target, "crates/slate/tests/cli.rs"])

    def test_a_configured_cargo_filter_cannot_turn_a_compile_error_into_proof(self):
        self.fm("check", "affected", "cargo test --offline -p amber-cli {names}")
        (self.root / self.source).write_text('fn main() { missing(); }\n')
        (self.root / "crates/amber/tests/main.rs").write_text("#[test] fn main_filter() {}\n")
        subprocess.run(["git", "-C", self.repo, "add", "crates"], check=True)
        subprocess.run(["git", "-C", self.repo, "commit", "-qm", "broken start"], check=True)
        self.change()
        got = self.prove()
        self.assertFalse(got.get("proven"), got)
        self.assertIn("no linked Rust test failed by name", str(got.get("skipped")), got)

    def test_quiet_package_filter_proves_the_dispatch_hunk(self):
        self.change()
        got = self.prove()
        self.assertEqual((got.get("total"), got.get("proven")), (1, 1), got)

    def test_an_existing_green_link_does_not_hide_the_integration_witness(self):
        self.fm("check", "affected", "true {tests}")
        (self.root / "tests").mkdir()
        (self.root / "tests/test_other.py").write_text("# map-links: " + self.source + "\n")
        subprocess.run(["git", "-C", self.repo, "add", "tests"], check=True)
        subprocess.run(["git", "-C", self.repo, "commit", "-qm", "existing link"], check=True)
        self.change()
        got = self.prove()
        self.assertEqual(got.get("proven"), 1, got)

    def test_a_sibling_source_cannot_borrow_the_declared_target(self):
        from sampo import cli
        self.change(source="crates/slate/src/main.rs")
        with self.assertRaisesRegex(cli.UsageError, "no linked tests: a changed Rust source"):
            cli.affected(self.p, self.brief, inline={})

    def test_a_surviving_reversal_remains_unproven(self):
        self.change(self.command.replace("routes_new_flag", "other"))
        got = self.prove()
        self.assertEqual(got.get("proven"), 0, got)
        self.assertEqual(len(got["unproven"]), 1)

    def test_compile_error_instead_of_a_named_test_failure_is_no_proof(self):
        (self.root / self.source).write_text('fn main() { missing(); }\n')
        subprocess.run(["git", "-C", self.repo, "commit", "-qam", "broken start"], check=True)
        self.change()
        got = self.prove()
        self.assertFalse(got.get("proven"), got)
        self.assertIn("no linked Rust test failed by name", str(got.get("skipped")), got)


class InlineRustProve(ForemanTestCase):
    """`task prove` with a Rust source's inline test: the start tree gets the change's test section over its own code, so
    the test must fail there by name and pass on the current tree (no 'no linked tests' for a prove that ran zero)."""

    OLD = "pub fn count() -> i32 { 1 }\n\n#[cfg(test)]\nmod tests {\n    #[test]\n    fn counts() { assert_eq!(super::count(), 1); }\n}\n"
    NEW = "pub fn count() -> i32 { 2 }\n\n#[cfg(test)]\nmod tests {\n    #[test]\n    fn counts() { assert_eq!(super::count(), 2); }\n}\n"
    RUN = "cargo test -q --offline --lib counts"

    def setUp(self):
        super().setUp()
        from pathlib import Path
        self.fm("init")
        self.root = Path(self.repo)
        (self.root / ".gitignore").write_text("/target/\n/Cargo.lock\n")
        (self.root / "Cargo.toml").write_text('[package]\nname="amber"\nversion="0.1.0"\nedition="2021"\n')
        (self.root / "src").mkdir()
        (self.root / "src/lib.rs").write_text(self.OLD)
        subprocess.run(["git", "-C", self.repo, "add", "-A"], check=True)
        subprocess.run(["git", "-C", self.repo, "commit", "-qm", "start"], check=True)

    def cargo_on_path(self):
        cargo_bin = os.path.join(self.tool_home or "", ".cargo", "bin")
        if not os.path.isfile(os.path.join(cargo_bin, "cargo")):
            self.skipTest("no Rust toolchain under the real home")
        patcher = mock.patch.dict(os.environ, {"PATH": cargo_bin + os.pathsep + os.environ.get("PATH", ""),
                                               "CARGO_NET_OFFLINE": "true"})
        patcher.start()
        self.addCleanup(patcher.stop)

    def task(self, tier="S"):
        return json.loads(self.fm("task", "new", "Count two", "--type", "FIX", "--tier", tier,
                                  "--ac", "counts :: " + self.RUN, "--step", "change count", "--json").stdout)["id"]

    def proved(self):
        tid = self.task()
        yield
        proc = self.fm("task", "prove", tid, "--run", self.RUN, check=False)
        out = proc.stdout + proc.stderr
        self.assertNotIn("no linked", out, out)
        self.assertEqual(proc.returncode, 0, out)
        self.assertRegex(out, r"failing on the start tree: .*\b(?:test_)?counts\b")

    def test_a_changed_inline_test_is_red_on_the_start_code_and_green_on_the_change(self):
        self.cargo_on_path()
        for _ in self.proved():
            (self.root / "src/lib.rs").write_text(self.NEW)

    # T-15131: the same tests in the module's own file, src/tests.rs, named by `#[cfg(test)] mod tests;`
    MOD = "\n#[cfg(test)]\nmod tests;\n"
    FILE = "use super::*;\n\n#[test]\nfn counts() { assert_eq!(count(), 2); }\n"

    def commit(self, **files):
        for name, text in files.items():
            (self.root / "src" / (name + ".rs")).write_text(text)
        subprocess.run(["git", "-C", self.repo, "add", "-A"], check=True)
        subprocess.run(["git", "-C", self.repo, "commit", "-qm", "files"], check=True)

    def test_a_changed_tests_file_is_red_on_the_start_code_and_green_on_the_change(self):
        self.cargo_on_path()
        # The declaration sits above the code: the code below it must stay the start tree's.
        self.commit(lib="#[cfg(test)]\nmod tests;\n\npub fn count() -> i32 { 1 }\n", tests=self.FILE.replace("2", "1"))
        for _ in self.proved():
            (self.root / "src/lib.rs").write_text("#[cfg(test)]\nmod tests;\n\npub fn count() -> i32 { 2 }\n")
            (self.root / "src/tests.rs").write_text(self.FILE)

    def test_a_first_tests_file_is_declared_in_the_start_tree_too(self):
        self.cargo_on_path()
        self.commit(lib="pub fn count() -> i32 { 1 }\n")
        for _ in self.proved():
            (self.root / "src/lib.rs").write_text("pub fn count() -> i32 { 2 }\n" + self.MOD)
            (self.root / "src/tests.rs").write_text(self.FILE)

    def test_a_repair_of_the_tests_file_alone_is_proved_by_the_start_trees_own_red(self):
        self.cargo_on_path()
        self.commit(lib="pub fn count() -> i32 { 2 }\n" + self.MOD, tests=self.FILE.replace("2", "1"))
        for _ in self.proved():
            (self.root / "src/tests.rs").write_text(self.FILE)

    def test_a_tests_file_that_does_not_compile_on_the_start_tree_is_no_red(self):
        self.cargo_on_path()
        self.commit(lib="pub fn count() -> i32 { 1 }\n" + self.MOD, tests=self.FILE.replace("2", "1"))
        tid = self.task()
        (self.root / "src/lib.rs").write_text("pub fn count() -> i32 { 1 }\npub fn twice() -> i32 { 2 }\n" + self.MOD)
        (self.root / "src/tests.rs").write_text(self.FILE.replace("count(), 2", "twice(), 2"))
        proc = self.fm("task", "prove", tid, "--run", self.RUN, check=False)
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        self.assertIn("not proved: the start tree could not use src/tests.rs", proc.stdout + proc.stderr)

    def test_an_inline_test_that_does_not_compile_on_the_start_tree_is_no_red(self):
        self.cargo_on_path()
        tid = self.task()
        (self.root / "src/lib.rs").write_text("pub fn twice() -> i32 { 2 }\n" + self.OLD.replace("count(), 1", "twice(), 2"))
        proc = self.fm("task", "prove", tid, "--run", self.RUN, check=False)
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        self.assertIn("not proved: the start tree could not use src/lib.rs", proc.stdout + proc.stderr)

    def test_inline_tests_moved_to_a_tests_file_still_prove_a_fix(self):
        self.cargo_on_path()  # setUp's start holds them inline; code after them must stay in the start tree
        self.commit(lib=self.OLD.replace("{ 1 }", "{ one() }") + "\nfn one() -> i32 { 1 }\n")
        for _ in self.proved():
            (self.root / "src/lib.rs").write_text("pub fn count() -> i32 { 2 }\n" + self.MOD)
            (self.root / "src/tests.rs").write_text(self.FILE)

    def test_a_start_tree_that_declares_the_tests_file_in_another_form_is_left_as_it_is(self):
        self.cargo_on_path()
        self.commit(lib="pub fn count() -> i32 { 1 }\n\n#[cfg(test)]\n#[allow(unused)]\nmod tests;\n", tests=self.FILE.replace("2", "1"))
        for _ in self.proved():
            (self.root / "src/lib.rs").write_text("pub fn count() -> i32 { 2 }\n" + self.MOD)
            (self.root / "src/tests.rs").write_text(self.FILE)

    def test_a_prove_never_writes_through_a_link_of_the_start_tree(self):
        # The start commit tracks `link` as a link out of the repository; the change has a real file there.
        self.cargo_on_path()
        (self.root / "src/lib.rs").unlink()  # setUp's; each case makes its own
        code, fixed = "pub fn count() -> i32 { 1 }\n", "pub fn count() -> i32 { 2 }\n"
        cases = {  # name: (the link, its text outside, the start's other files, the change)
            "declared": ("src/lib.rs", code, {}, {"src/lib.rs": fixed + self.MOD, "src/tests.rs": self.FILE}),
            "inline": ("src/lib.rs", self.OLD, {}, {"src/lib.rs": self.NEW}),
            "copied": ("src/tests.rs", self.FILE.replace("2", "1"), {"src/lib.rs": code + self.MOD},
                       {"src/lib.rs": fixed + self.MOD, "src/tests.rs": self.FILE})}
        for name, (link, text, start, change) in cases.items():
            with self.subTest(name=name):
                outside = os.path.join(self.tmp, name + ".rs")
                with open(outside, "w", encoding="utf-8") as f:
                    f.write(text)
                for rel in ("src/lib.rs", "src/tests.rs"):
                    (self.root / rel).unlink(missing_ok=True)
                for rel, body in start.items():
                    (self.root / rel).write_text(body)
                (self.root / link).symlink_to(outside)
                self.commit()
                for _ in self.proved():
                    (self.root / link).unlink()
                    for rel, body in change.items():
                        (self.root / rel).write_text(body)
                self.assertEqual(read_text(outside), text)

    def test_a_prove_never_writes_into_a_linked_folder_of_the_start_tree(self):
        outside = os.path.join(self.tmp, "shared")
        os.makedirs(outside)
        (self.root / "calc.py").write_text("def one():\n    return 0\n")
        (self.root / "tests").symlink_to(outside)
        self.commit()
        for _ in self.proved():
            self.RUN = "python3 -m unittest tests.test_counts"  # once the task exists: the test is the change's own
            (self.root / "tests").unlink()
            (self.root / "tests").mkdir()
            (self.root / "calc.py").write_text("def one():\n    return 1\n")
            (self.root / "tests/test_counts.py").write_text(
                "import unittest\nimport calc\n\n\nclass T(unittest.TestCase):\n    def test_counts(self):\n"
                "        self.assertEqual(calc.one(), 1)\n")
        self.assertEqual(os.listdir(outside), [])

    def test_only_a_packages_own_tests_target_is_run_by_its_file_name(self):
        self.commit(lib="pub fn count() -> i32 { 1 }\n")
        tid = self.task("M")
        for rel, cmd in (("tests/suite/tests.rs", None), ("src/tests/tests.rs", None), ("tests/tests.rs", "cargo test --test tests")):
            with self.subTest(rel=rel):
                path = self.root / rel
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text("#[test]\nfn counts() {}\n")
                self.assertEqual(self.linked(tid, "cargo test --test {names}")[0], cmd)
                path.unlink()

    def linked(self, tid, template=None):
        from sampo import cli
        from sampo import core as c
        p, inline = c.find_project(self.repo), {}
        with mock.patch.object(cli, "affected_template", return_value=template):
            cmd, tests, _ = cli.affected(p, c.find_brief(p, tid), inline=inline)
        return cmd, tests, inline

    def test_the_close_links_a_source_to_its_tests_file(self):
        self.commit(lib="pub fn count() -> i32 { 1 }\n" + self.MOD, tests=self.FILE.replace("2", "1"))
        tid = self.task("M")
        (self.root / "src/lib.rs").write_text("pub fn count() -> i32 { 2 }\n" + self.MOD)
        (self.root / "src/tests.rs").write_text(self.FILE + "#[tokio::test(start_paused = true)]\nasync fn waits_counts() {}\n")
        # A runner that takes no Rust module must never stand in for these tests.
        for template in (None, "cargo test -q --test cluster", "cargo test --test {names}"):
            with self.subTest(template=template):
                cmd, tests, _ = self.linked(tid, template)
                self.assertEqual(tests, ["src/lib.rs::tests::counts", "src/lib.rs::tests::waits_counts"])
                self.assertTrue(cmd.startswith("cargo test --manifest-path Cargo.toml -p amber"), cmd)
                self.assertNotIn("--test", cmd)

    def test_a_helper_changed_with_the_crates_tests_file_is_linked_to_it(self):
        inline = "pub fn a() {}\n#[cfg(test)]\nmod tests {\n    #[test]\n    fn counts_a() {}\n}\n"
        self.commit(lib="mod aa;\nmod log;\npub use log::count;\n" + self.MOD, log="pub fn count() -> i32 { 1 }\n",
                    aa=inline, tests=self.FILE.replace("2", "1"))
        tid = self.task("M")
        (self.root / "src/log.rs").write_text("pub fn count() -> i32 { 2 }\n")
        (self.root / "src/tests.rs").write_text(self.FILE)
        _, tests, inline = self.linked(tid)
        self.assertEqual(tests, ["src/lib.rs::tests::counts"], "the changed tests go before another module's")
        self.assertEqual(inline["sources"], {"src/log.rs"})

    def test_the_affected_run_says_a_tests_file_ran_only_when_its_source_is_named(self):
        self.cargo_on_path()
        self.commit(lib="pub fn count() -> i32 { 1 }\n" + self.MOD, tests=self.FILE.replace("2", "1"))
        self.fm("focus", self.task())
        (self.root / "src/tests.rs").write_text(self.FILE.replace("2", "1") + "// more\n")
        self.fm("check", "affected", "cargo test --test {names}")
        cannot = "1 changed test file(s) this affected command can't run: src/tests.rs"
        proc = self.fm("check", "--affected", check=False)
        self.assertIn(cannot, proc.stdout + proc.stderr)
        (self.root / "src/lib.rs").write_text("pub fn count() -> i32 { 2 }\n" + self.MOD)
        (self.root / "src/tests.rs").write_text(self.FILE)
        proc = self.fm("check", "--affected", check=False)
        self.assertNotIn("can't run", proc.stdout + proc.stderr)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)

    def test_each_reverted_hunk_fails_a_test_of_the_tests_file(self):
        from types import SimpleNamespace
        from sampo import cli
        from sampo import core as c
        self.cargo_on_path()
        self.commit(lib="pub fn count() -> i32 { 1 }\n" + self.MOD, tests=self.FILE.replace("2", "1"))
        tid = self.task("M")
        (self.root / "src/lib.rs").write_text("pub fn count() -> i32 { 2 }\n" + self.MOD)
        (self.root / "src/tests.rs").write_text(self.FILE)
        p, args = c.find_project(self.repo), SimpleNamespace(timeout=300, json=True, run=None)
        cli._ablate(p, c.find_brief(p, tid), args)
        self.assertEqual((args.ablation["total"], args.ablation["proven"], args.ablation["unproven"]), (1, 1, []), args.ablation)


class NamedRedRefusal(unittest.TestCase):
    """T-14840: a refusal on a red run names the failing test, or says that its output names none."""

    def test_a_cargo_failure_block_names_a_test_whose_result_line_was_cut(self):
        from sampo import core as c
        out = "running 2 tests\ntest vm::ok ... ok\n\nfailures:\n\n---- vm::tests::fails stdout ----\nboom\n\nfailures:\n"
        self.assertEqual(c.failing_tests(out), ["vm::tests::fails"])

    def test_a_red_baseline_with_no_name_says_so(self):
        from sampo import cli
        msg = cli._unchanged_red(1, "cluster: pod pending, exit 1", 60, None)
        self.assertIn("no failing test named in its output", msg)
        named = cli._unchanged_red(1, "test vm::tests::fails ... FAILED\n", 60, None)
        self.assertIn("failing: vm::tests::fails", named)
        self.assertNotIn("no failing test named", named)

    def test_a_red_verdict_with_no_name_says_so(self):
        from sampo import cli
        self.assertIn("no failing test named in its output", cli._affected_verdict(1, [], False, None, False, "boom"))
        self.assertEqual(cli._affected_verdict(0, [], False, None, False, ""), "green")


# The acceptance test's text is the same before and after the change (the gate pins the test section of the file it
# links, so a change inside that test cannot be proven). Its two assertions run code changed in vm.rs and controller.rs,
# so reverting either change makes the named test fail on an assertion. A compile error is not proof.
VMD_VM_TESTS = """#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn vm_with_pci_has_no_note() { assert_eq!(pci(&["0000:01:00.0".into()]).len(), 1); }
    #[test]
    fn vm_claim_without_pci_says_so() {
        assert!(pci(&["0000:1".into()]).is_empty());
        assert_eq!(crate::controller::run().len(), 1);
    }
}
"""
VMD_VM = ("pub fn pci(devices: &[String]) -> Vec<String> {\n"
           "    devices.iter().filter(|d| d.starts_with(\"0000:\")).cloned().collect()\n}\n\n" + VMD_VM_TESTS)
VMD_VM_NEW = ("pub fn pci(devices: &[String]) -> Vec<String> {\n"
               "    devices.iter().filter(|d| d.starts_with(\"0000:\") && d.len() == 12).cloned().collect()\n}\n\n"
               + VMD_VM_TESTS)
VMD_CTRL_OLD = "pub fn run() -> Vec<String> {\n    Vec::new()\n}\n"
VMD_CTRL_NEW = ("pub fn run() -> Vec<String> {\n    let mut notes = Vec::new();\n"
                 "    if crate::vm::pci(&[]).is_empty() {\n        notes.push(\"no PCI address\".to_string());\n    }\n"
                 "    notes\n}\n")
VMD_GEN = '''"""Writes docs/guide/*.html from the markdown; --check exits 1 when a page is not what the markdown makes now."""
import html, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent


def render(md):
    body = "\\n".join(f"<p>{html.escape(line)}</p>" for line in md.splitlines() if line.strip())
    return "<!doctype html>\\n<html><body>\\n" + body + "\\n</body></html>\\n"


def main():
    stale = []
    for md in sorted((ROOT / "docs/guide").glob("*.md")):
        page, text = md.with_suffix(".html"), render(md.read_text())
        if "--check" not in sys.argv:
            page.write_text(text)
        elif not page.is_file() or page.read_text() != text:
            stale.append(page.name)
    if stale:
        print("not what the markdown makes now: " + " ".join(stale))
        return 1
    print("docs pages current")
    return 0


if __name__ == "__main__":
    sys.exit(main())
'''


class MultiSourceCargo(ForemanTestCase):
    """A change across several Rust sources and a generated page: one selected Cargo check that runs a
    named test in the crate links the crate's changed sources; the page is covered by its generator's own check."""

    check = "cargo test -q -p vmd --bin vmd vm_claim_without_pci_says_so"
    site = "python3 ci/site_docs.py --check"

    def setUp(self):
        super().setUp()
        from pathlib import Path
        from sampo import core as c
        self.fm("init")
        self.root = Path(self.repo)
        self.p = c.find_project(self.repo)
        (self.root / ".gitignore").write_text("/target/\n/Cargo.lock\n")
        (self.root / "Cargo.toml").write_text('[workspace]\nmembers=["crates/vmd", "crates/other"]\nresolver="2"\n')
        crate = self.root / "crates/vmd"
        (crate / "src").mkdir(parents=True)
        (crate / "Cargo.toml").write_text('[package]\nname="vmd"\nversion="0.1.0"\nedition="2021"\n')
        (crate / "src/main.rs").write_text("mod vm;\nmod controller;\nfn main() { println!(\"{:?}\", controller::run()); }\n")
        (crate / "src/vm.rs").write_text(VMD_VM)
        (crate / "src/controller.rs").write_text("pub fn run() -> Vec<String> {\n    Vec::new()\n}\n")
        other = self.root / "crates/other"
        (other / "src").mkdir(parents=True)
        (other / "Cargo.toml").write_text('[package]\nname="other"\nversion="0.1.0"\nedition="2021"\n')
        (other / "src/lib.rs").write_text("pub fn one() -> i32 { 1 }\n")
        (self.root / "ci").mkdir()
        (self.root / "ci/site_docs.py").write_text(VMD_GEN)
        (self.root / "docs/guide").mkdir(parents=True)
        (self.root / "docs/guide/hardware.md").write_text("# Hardware\n\nOld text.\n")
        (self.root / "docs/guide/hardware.html").write_text(self.render("# Hardware\n\nOld text.\n"))
        subprocess.run(["git", "-C", self.repo, "add", "-A"], check=True)
        subprocess.run(["git", "-C", self.repo, "commit", "-qm", "base"], check=True)

    def render(self, md):
        ns = {"__file__": os.path.join(self.repo, "ci", "site_docs.py")}
        exec(compile(VMD_GEN.split("\n\ndef main")[0], "site_docs", "exec"), ns)
        return ns["render"](md)

    def change(self, checks, *, vm=True, ctrl=True, page=True, extra=()):
        from sampo import core as c
        args = []
        for i, cmd in enumerate(checks):
            args += ["--ac", f"check {i} :: {cmd}"]
        tid = json.loads(self.fm("task", "new", "Vm note", "--type", "FIX", "--tier", "M", *args,
                                 "--step", "work in notes.md", "--json").stdout)["id"]
        b = c.find_brief(self.p, tid)
        if vm:
            (self.root / "crates/vmd/src/vm.rs").write_text(VMD_VM_NEW)
        if ctrl:
            (self.root / "crates/vmd/src/controller.rs").write_text(VMD_CTRL_NEW)
        if page:
            (self.root / "docs/guide/hardware.md").write_text("# Hardware\n\nNew text.\n")
            (self.root / "docs/guide/hardware.html").write_text(self.render("# Hardware\n\nNew text.\n"))
        for path, text in extra:
            (self.root / path).parent.mkdir(parents=True, exist_ok=True)
            (self.root / path).write_text(text)
        return b

    def cargo_on_path(self):
        cargo_bin = os.path.join(self.tool_home or "", ".cargo", "bin")
        if not os.path.isfile(os.path.join(cargo_bin, "cargo")) or not shutil.which("rustc", path=cargo_bin):
            self.skipTest("no Rust toolchain under the real home")
        patcher = mock.patch.dict(os.environ, {"PATH": cargo_bin + os.pathsep + os.environ.get("PATH", "")})
        patcher.start()
        self.addCleanup(patcher.stop)

    def affected(self, b):
        """The command and tests the close and its dry run select; no repo template, so only a brief's own check counts."""
        from sampo import cli
        try:
            cmd, tests, _ = cli.affected(self.p, b, inline={})
        except cli.UsageError:  # no template and no selected check: the refusal the close gives
            return None, [], {}
        return cmd, tests, {}

    def test_every_changed_source_and_the_page_is_proven_by_its_check(self):
        from types import SimpleNamespace
        from sampo import cli
        self.cargo_on_path()
        b = self.change([self.check, self.site])
        cmd, tests, _ = self.affected(b)
        self.assertTrue(cmd.startswith("cargo test --manifest-path crates/vmd/Cargo.toml "), cmd)
        self.assertIn("vm_claim_without_pci_says_so", cmd)
        self.assertTrue(cmd.endswith("&& " + self.site), cmd)
        self.assertEqual(tests, ["crates/vmd/src/vm.rs::vm::tests::vm_claim_without_pci_says_so"])
        from sampo import core as c
        preview = cli.affected(self.p, b, preview_tree=c.worktree_id(self.root), inline={})[0]  # the dry run's selection
        self.assertEqual(preview, cmd)
        args = SimpleNamespace(timeout=300, json=True, run=None)
        with mock.patch.dict(os.environ, {"CARGO_NET_OFFLINE": "true"}):
            cli._ablate(self.p, b, args)  # each hunk of vm.rs and of the page is reverted alone and must go red
        ablation = args.ablation
        self.assertFalse(ablation["skipped"], ablation)
        self.assertFalse(ablation["unproven"], ablation)
        self.assertEqual(ablation["total"], 3, ablation)  # controller.rs, vm.rs and the generated page
        self.assertEqual(ablation["proven"], 3, ablation)

    # A changed file that no check owns is not claimed: the selection names only what is tested, and the close refuses
    # the rest as unproven at the hunk gate (B-18's partial rule, kept).
    def test_a_check_that_names_no_test_claims_no_rust_source(self):
        b = self.change([self.check.replace("vm_claim_without_pci_says_so", "no_such_test_here"), self.site])
        cmd, tests, _ = self.affected(b)
        self.assertNotIn("cargo test", cmd or "")
        self.assertEqual(tests, [])

    def test_a_page_without_its_generators_check_is_not_claimed(self):
        b = self.change([self.check])
        cmd, tests, _ = self.affected(b)
        self.assertIn("vm_claim_without_pci_says_so", cmd)
        self.assertNotIn("site_docs", cmd)

    def test_a_changed_source_outside_the_checked_crate_is_not_claimed(self):
        b = self.change([self.check, self.site], extra=[("crates/other/src/lib.rs", "pub fn one() -> i32 { 2 }\n")])
        cmd, tests, _ = self.affected(b)
        self.assertNotIn("crates/other", cmd)
        self.assertEqual(tests, ["crates/vmd/src/vm.rs::vm::tests::vm_claim_without_pci_says_so"])

    def test_an_uncovered_python_change_is_not_claimed(self):
        b = self.change([self.check, self.site], extra=[("tools/helper.py", "print(1)\n")])
        cmd, tests, _ = self.affected(b)
        self.assertNotIn("helper", cmd)
        self.assertIn("vm_claim_without_pci_says_so", cmd)


class InlineChecks(_Case):
    """T-14744: an explicit same-file check still owes a real baseline and a red reversal."""

    def check_change(self, path, command, before, after):
        from types import SimpleNamespace
        from sampo import cli, core as c
        self.write(path, before)
        subprocess.run(["git", "-C", self.repo, "add", path], check=True)
        subprocess.run(["git", "-C", self.repo, "commit", "-qm", "self test"], check=True)
        tid = json.loads(self.fm("task", "new", "Exercise a single implementation", "--type", "FIX", "--tier", "M",
                                 "--ac", "result :: " + command, "--step", "work in notes.md", "--json").stdout)["id"]
        self.write(path, after)
        p = c.find_project(self.repo)
        b = c.find_brief(p, tid)
        args = SimpleNamespace(timeout=90, json=True, run=None)
        cli._ablate(p, b, args)
        return args.ablation

    def test_python_script_runs_its_own_criterion_on_both_trees(self):
        src = ('import sys\ndef f():\n    return 1\n\n'
               'if "--self-test" in sys.argv:\n    assert f() == 2\n')
        got = self.check_change("calc.py", "python3 calc.py --self-test", src, src.replace("return 1", "return 2"))
        self.assertEqual(got.get("proven"), 1, got)

    def test_shell_script_runs_its_own_criterion_on_both_trees(self):
        src = ('value=1\n\nif [ "$1" = "--self-test" ]; then\n    test "$value" = 2\nfi\n')
        got = self.check_change("calc.sh", "sh calc.sh --self-test", src, src.replace("value=1", "value=2"))
        self.assertEqual(got.get("proven"), 1, got)

    def test_passing_reversal_is_still_unproven(self):
        src = ('import sys\ndef f():\n    return 1\n\n'
               'if "--self-test" in sys.argv:\n    assert f() > 0\n')
        got = self.check_change("calc.py", "python3 calc.py --self-test", src, src.replace("return 1", "return 2"))
        self.assertEqual(got.get("proven"), 0, got)
        self.assertEqual(len(got["unproven"]), 1)

    def rewrite_own_check(self, when):
        src = ('import sys\nfrom pathlib import Path\ndef f():\n    return 1\n\n'
               'if "--self-test" in sys.argv:\n'
               f'    if f() == {when}:\n'
               '        Path(__file__).write_text("# test removed")\n'
               '    assert f() == 2\n')
        got = self.check_change("calc.py", "python3 calc.py --self-test", src, src.replace("return 1", "return 2"))
        self.assertFalse(got.get("proven"), got)
        self.assertIn("run changed the inline check", str(got), got)

    def test_baseline_cannot_change_its_own_check(self):
        self.rewrite_own_check(2)

    def test_reversal_cannot_change_its_own_check(self):
        self.rewrite_own_check(1)

    def test_changing_the_assertion_cannot_prove_itself(self):
        src = 'import sys\nif "--self-test" in sys.argv:\n    assert False\n'
        got = self.check_change("calc.py", "python3 calc.py --self-test", src, src.replace("False", "True"))
        self.assertFalse(got.get("proven"), got)
        self.assertIn("reversal changed the inline check", str(got.get("skipped")), got)

    def test_cargo_affected_requires_the_linked_test_to_run(self):
        if not shutil.which("cargo") or not shutil.which("rustc"):
            self.skipTest("no Rust toolchain")
        os.makedirs(os.path.join(self.repo, "src"))
        self.write("Cargo.toml", '[package]\nname = "absent_case"\nversion = "0.1.0"\nedition = "2021"\n[workspace]\n')
        self.write("src/lib.rs", "// orphan is not built\n")
        self.write(".gitignore", "/target/\n/Cargo.lock\n")
        src = ("pub fn value() -> u32 { 1 }\n\n#[cfg(test)]\nmod tests {\n"
               "    #[test] fn reads() { assert_eq!(super::value(), 2); }\n}\n")
        self.write("src/orphan.rs", src)
        subprocess.run(["git", "-C", self.repo, "add", "Cargo.toml", ".gitignore", "src"], check=True)
        subprocess.run(["git", "-C", self.repo, "commit", "-qm", "orphan"], check=True)
        tid = json.loads(self.fm("task", "new", "Change the orphan", "--type", "FIX", "--tier", "S",
                                 "--ac", "x :: true", "--step", "change it", "--json").stdout)["id"]
        self.fm("focus", tid)
        self.fm("check", "affected", "cargo test --offline --lib {names}")
        self.write("src/orphan.rs", src.replace("{ 1 }", "{ 2 }"))
        got = self.fm("check", "--affected", check=False)
        self.assertIn("did not run a linked Rust test", got.stdout + got.stderr)
        self.assertNotEqual(got.returncode, 0)

    def test_cargo_inline_links_do_not_count_a_compile_error_or_another_test_as_a_red(self):
        from sampo import cli
        check = {"path": "src/lib.rs", "passed": {"tests::reads"}}
        self.assertIsNone(cli._inline_failure(check, 101, "test tests::reads ... FAILED\ntest result: FAILED. 0 passed; 1 failed;"))
        for output in ("error: could not compile", "test tests::other ... FAILED\ntest result: FAILED. 0 passed; 1 failed;",
                       "test tests::reads ... ok", "test tests::reads ... FAILED"):
            self.assertTrue(cli._inline_failure(check, 101, output), output)

    def test_cargo_real_inline_failure_proves_a_change(self):
        if not shutil.which("cargo") or not shutil.which("rustc"):
            self.skipTest("no Rust toolchain")
        os.makedirs(os.path.join(self.repo, "src"))
        self.write("Cargo.toml", '[package]\nname = "inline_case"\nversion = "0.1.0"\nedition = "2021"\n[workspace]\n')
        self.write(".gitignore", "/target/\n/Cargo.lock\n")
        subprocess.run(["git", "-C", self.repo, "add", "Cargo.toml", ".gitignore"], check=True)
        src = ("pub fn value() -> u32 { 1 }\n\n#[cfg(test)]\nmod tests {\n"
               "    #[test] fn reads() { assert_eq!(super::value(), 2); }\n}\n")
        got = self.check_change("src/lib.rs", "cargo test --offline --lib", src, src.replace("{ 1 }", "{ 2 }"))
        self.assertEqual(got.get("proven"), 1, got)

    def test_execution_error_cannot_be_substituted_for_a_failed_assertion(self):
        src = ('import sys\ndef f():\n    raise RuntimeError("unavailable")\n\n'
               'if "--self-test" in sys.argv:\n    assert f() == 2\n')
        got = self.check_change("calc.py", "python3 calc.py --self-test", src,
                                src.replace('raise RuntimeError("unavailable")', "return 2"))
        self.assertFalse(got.get("proven"), got)
        self.assertIn("assertion", str(got["skipped"]))

    def test_other_sources_and_command_chains_do_not_supply_an_inline_check(self):
        from types import SimpleNamespace
        from sampo import cli
        self.write("calc.py", 'import sys\nif "--self-test" in sys.argv:\n    assert True\n')
        for cmd in ("python3 other.py --self-test", "sh calc.py --self-test", "python3 calc.py",
                    "python3 calc.py --self-test && true", "python3 calc.py --test"):
            b = SimpleNamespace(verify_cmds=lambda: [(1, cmd)])
            self.assertIsNone(cli._inline_selection(self.repo, b, ["calc.py"], {}, None), cmd)
        b = SimpleNamespace(verify_cmds=lambda: [(1, "python3 calc.py --self-test")])
        self.assertIsNone(cli._inline_selection(self.repo, b, ["calc.py", "other.py"], {}, None))
        self.assertIsNone(cli._inline_selection(self.repo, b, ["calc.py"], None, None))


class Ablate(_Case):
    """T-1067: fm task finish --ablate runs the hunk ablation after the real checks; it never fails the close."""
    def setUp(self):
        super().setUp()
        self.fm("task", "set", self.tid, "--section", "Regression test", "--text", "none: scratch repo")

    def finish(self, *extra, tmpl=True, env=None):
        if tmpl:
            self.fm("check", "affected", "python3 {tests}")
        return self.fm("task", "finish", self.tid, "--audit", "self", "--docs", "none: test", "--lesson", "x",
                       "--ablate", "--run", "true", *extra, check=False,
                       env=dict(env or {}, PYTHONDONTWRITEBYTECODE="1"))  # a .pyc would change the audited tree

    def case(self):
        self.write("calc.py", AFTER)
        self.write("test_calc.py", "import calc\nassert calc.f() == 2\n")

    def test_names_the_untested_hunk(self):
        self.case()
        p = self.finish()
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertIn("1/2 hunks proven", p.stdout)
        self.assertRegex(p.stdout, r"Close steps .*\bproof \d+\.\d s")
        self.assertIn("unproven: calc.py", p.stdout)
        self.assertNotIn("hunks proven", self.fm("task", "show", self.tid).stdout)  # no permanent evidence line

    def test_a_build_newer_than_the_start_of_the_proof_is_made_again_for_a_reversal(self):
        """As cargo and make do: a build is kept while its source is no newer. The control's build ends seconds after the
        proof began, and the reversal must still count as the newer source."""
        self.write("calc.py", AFTER)
        with open(os.path.join(self.repo, ".git", "info", "exclude"), "a") as f:  # a build folder: it outlives the reset between two
            f.write("built_calc.py\n")
        self.write("test_calc.py", "import os, shutil, time\n"
                   "if not os.path.exists('built_calc.py'):\n    time.sleep(6)\n    shutil.copyfile('calc.py', 'built_calc.py')\n"
                   "elif os.path.getmtime('calc.py') > os.path.getmtime('built_calc.py'):\n    shutil.copyfile('calc.py', 'built_calc.py')\n"
                   "import built_calc\nassert built_calc.f() == 2\n")
        p = self.finish()
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertIn("1/2 hunks proven", p.stdout)

    def test_the_printed_proof_says_what_it_left_out(self):  # T-14704, T-14707
        import contextlib
        import io
        from types import SimpleNamespace
        from unittest import mock
        from sampo import cli, core as c
        self.case()
        self.fm("check", "affected", "python3 {tests}")
        p = c.find_project(self.repo)

        def proved(p, b, a, *, snapshot):
            a.hunks_result = {"total": 2, "proven": 2, "unproven": [], "others": 5, "words": 3}
            a.hunks_result["shared"] = [{"file": "calc.py", "at": "@@ example", "neighbours": 1}]
            a.hunks_result["joint"] = [{"file": "calc.py", "at": "@@ loop", "pieces": 2}]

        out = io.StringIO()
        with mock.patch.object(cli, "task_prove_hunks", proved), contextlib.redirect_stdout(out):
            cli._ablate(p, c.find_brief(p, self.tid), SimpleNamespace(json=False, timeout=60))
        self.assertIn("2/2 hunks proven (5 by other tasks left to their own closes) (3 in comments or docstrings)", out.getvalue())
        self.assertIn("calc.py @@ example reversed with neighbouring lines", out.getvalue())
        self.assertIn("calc.py @@ loop reversed jointly with all 2 selected hunks", out.getvalue())

    def test_no_linked_tests_is_one_line_not_a_failure(self):
        self.write("calc.py", AFTER)
        p = self.finish()
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertIn("ablation skipped: no linked tests", p.stdout)

    def test_no_affected_template_skips(self):
        self.case()
        p = self.finish(tmpl=False)
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertIn("ablation not applicable", p.stdout)  # T-14119: the missing template is recorded, not a skip

    def test_red_baseline_skips(self):
        with open(os.path.join(self.repo, ".gitignore"), "w") as f:
            f.write("data.txt\n")
        self.write("data.txt", "x")  # ignored: not in the scratch worktree
        self.write("calc.py", AFTER)
        self.write("test_calc.py", "import calc\nassert calc.f() == 2\nassert open('data.txt')\n")
        p = self.finish()
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertIn("ablation skipped", p.stdout)

    def test_deadline_reports_not_run(self):
        self.case()
        p = self.finish(env={"FM_ABLATE_BUDGET": "-1"})
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertIn("0/0 hunks proven, 2 not run", p.stdout)

    def m_task(self):  # T-10455: an M task the close gates accept but for the hunk proof (the setUp task keeps focus)
        self.tid = json.loads(self.fm("task", "new", "Return 2 again", "--type", "FIX", "--tier", "M", "--ac", "x :: true",
                                      "--step", "work in notes.md", "--json").stdout)["id"]
        self.fm("task", "set", self.tid, "--section", "Regression test", "--text", "none: scratch repo")

    def m_finish(self, *extra, env=None, tmpl=True):
        lenses = [x for n in ("intent", "edge", "adversary", "operator", "maintainer") for x in ("--lens", f"{n}: ok")]
        return self.finish(*lenses, "--why-not-caught", "none: a scratch repo", "--cause", "none: a scratch repo",
                           "--sites-checked", "none: a scratch repo", "--callers-tested", "none: a scratch repo",
                           *extra, env=env, tmpl=tmpl)

    def test_dry_warns_before_a_passing_inline_check_leaves_no_hunk_witness(self):  # T-14744
        from sampo import core as c
        self.m_task()
        self.fm("check", "affected", "python3 {tests}")
        p = c.find_project(self.repo)
        marker = os.path.join(self.tmp, "checked")
        self.write("calc.py", AFTER + f"\nif __name__ == '__main__':\n    assert f() == 2\n    open({marker!r}, 'w').close()\n")
        args = ("--run", "python3 calc.py")
        cache = os.path.join(p.dir, "map.json")
        if os.path.isfile(cache):
            os.remove(cache)
        before = c.ledger_tail(p, 100000)
        dry = self.m_finish(*args, "--dry", "--json", tmpl=False)
        self.assertEqual(dry.returncode, 0, dry.stdout + dry.stderr)
        self.assertEqual(json.loads(dry.stdout), [])
        self.assertFalse(os.path.exists(marker))
        self.assertFalse(os.path.exists(cache))
        self.assertEqual(c.ledger_tail(p, 100000), before)
        real = self.m_finish(*args, tmpl=False)
        self.assertTrue(os.path.isfile(marker), real.stdout + real.stderr)
        self.assertNotEqual(real.returncode, 0)
        self.assertIn("no linked tests", real.stderr)
        self.assertNotEqual(c.find_brief(p, self.tid).status, "done")
        self.assertIn("no linked tests", dry.stderr)
        self.assertIn("sampo check --affected --why", dry.stderr)

    def test_m_close_and_explanation_use_the_stored_self_test_without_expanding_test_scope(self):
        from sampo import core as c, map as smap
        src = ('import sys\ndef f():\n    return 1\n\n'
               'if "--self-test" in sys.argv:\n    assert f() == 2\n')
        self.write("calc.py", src)
        subprocess.run(["git", "-C", self.repo, "commit", "-qam", "self test"], check=True)
        self.tid = json.loads(self.fm("task", "new", "Run the stored check", "--type", "FIX", "--tier", "M",
                                      "--ac", "x :: python3 calc.py --self-test", "--step", "work in notes.md", "--json").stdout)["id"]
        self.fm("task", "set", self.tid, "--section", "Regression test", "--text", "none: scratch repo")
        self.fm("task", "set", self.tid, "--section", "Interpretation", "--text",
                "Reading 1: change the result. Reading 2: edit the test (ruled out because the result is wrong).")
        self.fm("task", "set", self.tid, "--section", "Approach", "--text",
                "1) correct the return value, fails if a caller overrides it. "
                "2) use what exists, likely outcome: keep returning one. "
                "3) do less, fails if callers need two. Choice 1 (90%): directly fixes the result.")
        self.fm("focus", self.tid)
        self.fm("check", "affected", "python3 {tests}")
        self.write("calc.py", src.replace("return 1", "return 2"))
        p = c.find_project(self.repo)
        self.assertEqual(smap.tests_for(smap.load(p), ["calc.py"]), [])
        self.assertIn("inline acceptance test", self.fm("check", "--affected", "--why").stdout)
        self.assertIn("calc.py::--self-test", self.fm("check", "--affected", "--json").stdout)
        dry = self.m_finish("--dry", tmpl=False)
        self.assertEqual(dry.returncode, 0, dry.stderr)
        self.assertNotIn("no linked tests", dry.stderr)
        real = self.m_finish(tmpl=False)
        self.assertEqual(real.returncode, 0, real.stdout + real.stderr)
        self.assertIn("1/1 hunks proven", real.stdout)

    def test_dry_only_warns_on_required_proof_without_a_selected_command(self):
        self.write("calc.py", AFTER)
        optional = self.finish("--dry")
        self.assertEqual(optional.returncode, 0, optional.stdout + optional.stderr)
        self.assertNotIn("no linked tests", optional.stderr)
        self.m_task()
        self.write("calc.py", BEFORE)
        self.write("NOTES.md", "notes\n")
        docs = self.m_finish("--dry")
        self.assertEqual(docs.returncode, 0, docs.stdout + docs.stderr)
        self.assertNotIn("no linked tests", docs.stderr)
        self.write("calc.py", AFTER)
        waived = self.m_finish("--dry", "--skip-ablate")
        self.assertEqual(waived.returncode, 0, waived.stdout + waived.stderr)
        self.assertNotIn("no linked tests", waived.stderr)
        missing = self.m_finish("--dry")
        self.assertEqual(missing.returncode, 0, missing.stdout + missing.stderr)
        self.assertIn("no linked tests", missing.stderr)
        self.write("test_calc.py", "import calc\nassert calc.f() == 2\n")
        linked = self.m_finish("--dry")
        self.assertEqual(linked.returncode, 0, linked.stdout + linked.stderr)
        self.assertNotIn("no linked tests", linked.stderr)

    def test_inline_candidates_do_not_run_profiles_refresh_indexes_or_hide_other_links(self):
        import contextlib
        import io
        from types import SimpleNamespace
        from sampo import automations, cli, core as c, graph, map as smap
        p = c.find_project(self.repo)
        b = c.find_brief(p, self.tid)
        b.meta["tier"] = "M"
        meta = c.read_meta(p)
        self.write("counts.rs", "#[cfg(test)] mod tests { #[test] fn counts() {} }\n")
        self.write("count.sh", "if [ \"$1\" = --test ]; then test 1 = 1; fi\n")
        subprocess.run(["git", "-C", self.repo, "add", "counts.rs", "count.sh"], check=True)
        m = smap.load(p, rebuild=True)
        self.assertEqual(m["inline_tests"], {"counts.rs": ["tests::counts"]})
        self.assertFalse(smap.tests_for(m, ["counts.rs", "count.sh"]))

        def preview():
            tree = c.worktree_id(p.root)
            stream = io.StringIO()
            with contextlib.redirect_stderr(stream), mock.patch.object(c, "worktree_tree") as snapshot, \
                    mock.patch.object(graph, "_build_in_background") as refresh, mock.patch.object(c, "write_atomic") as write, \
                    mock.patch.object(cli, "_profile_resolve") as profile:
                cli._dry_proof_advice(p, b, SimpleNamespace(), tree)
                for action in (snapshot, refresh, write, profile):
                    action.assert_not_called()
            return stream.getvalue()

        meta["affected"] = "cargo test {names}"
        c.write_meta(p, meta)
        self.assertIn("no linked tests", preview())
        self.write("test_other.py", "raise AssertionError('must not run')\n")
        self.assertIn("no linked tests", preview(), "cargo cannot run a Python test")
        meta["affected_by"] = {".py": "python3 {tests}"}
        c.write_meta(p, meta)
        self.assertNotIn("no linked tests", preview(), "the extension runner has a command")
        os.remove(os.path.join(self.repo, "test_other.py"))
        meta.pop("affected")
        c.write_meta(p, meta)
        profile = os.path.join(self.repo, automations.PATH_REL)
        os.makedirs(os.path.dirname(profile), exist_ok=True)
        self.write(automations.PATH_REL, "# resolving a profile could run its probe\n")
        self.assertNotIn("no linked tests", preview())

    def test_an_m_close_refuses_a_proof_that_never_ran(self):  # T-10455: no verdict on a hunk is no proof
        self.m_task()
        self.case()
        p = self.m_finish(env={"FM_ABLATE_BUDGET": "-1"})
        self.assertNotEqual(p.returncode, 0)
        self.assertIn("not finished", p.stdout + p.stderr)
        self.assertIn("not run", p.stdout + p.stderr)

    def test_an_m_close_without_an_affected_template_finishes_and_records_why(self):  # T-14119
        self.m_task()
        self.case()
        p = self.m_finish(tmpl=False)
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertIn("ablation not applicable: no affected-tests command", p.stdout + p.stderr)

    def test_an_m_close_of_a_rust_source_with_no_linked_test_is_refused_not_excused(self):  # F5 (T-14119)
        self.m_task()
        self.write("lib.rs", "pub fn f() -> i32 {\n    2\n}\n")  # a Rust source has its own witness: no template is no excuse
        p = self.m_finish(tmpl=False)
        self.assertNotEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertIn("no linked tests", p.stdout + p.stderr)

    def test_an_m_close_after_the_template_was_cleared_is_refused_not_excused(self):  # F5 (T-14119): a clear is not a repo with none
        self.m_task()
        self.case()
        self.fm("check", "affected", "python3 {tests}")
        self.fm("check", "affected", "--clear")
        p = self.m_finish(tmpl=False)
        self.assertNotEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertIn("no linked tests", p.stdout + p.stderr)

    def test_an_m_close_with_a_template_and_an_unrun_hunk_still_refuses(self):  # T-14119: only the missing template is excused
        from sampo import cli
        self.assertEqual(cli._ablation_gaps({"total": 2, "proven": 1, "not_run": 1, "unproven": []}),
                         ["1 hunk(s) not run (the budget ran out)"])
        self.assertEqual(cli._ablation_gaps({"skipped": "red baseline"}), ["red baseline"])
        self.assertEqual(cli._ablation_gaps({"not_applicable": "no affected-tests command"}), [])

    def test_an_m_close_with_no_linked_tests_is_refused(self):  # T-10455: an ablation that raised proves nothing
        self.m_task()
        self.write("calc.py", AFTER)
        p = self.m_finish()
        self.assertNotEqual(p.returncode, 0)
        self.assertIn("not finished", p.stdout + p.stderr)
        self.assertIn("no linked tests", p.stdout + p.stderr)

    def test_an_m_close_with_no_code_change_has_no_hunk_to_refuse(self):  # T-13472: no code hunk, so no linked test is no gap
        self.m_task()
        self.write("NOTES.md", "a note\n")
        p = self.m_finish()
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertIn("no code hunks to prove", p.stdout + p.stderr)

    def test_an_m_close_refuses_an_unproven_hunk(self):  # T-10455: an M close names each hunk no check notices
        self.m_task()
        self.case()
        p = self.m_finish()
        self.assertNotEqual(p.returncode, 0)
        self.assertIn("no check notices", p.stdout + p.stderr)
        self.assertIn("calc.py", p.stdout + p.stderr)
        from sampo import core as c, outcomes
        project = c.find_project(self.repo)
        data = c.ledger_events(project, ("close_steps",))[-1]["data"]
        self.assertIn("proof", data["steps"])
        self.assertEqual(data["tokens"]["proof"], 0)
        self.assertAlmostEqual(sum(data["steps"].values()), data["s"], delta=0.5)
        proof, = [r for r in outcomes.gate_report(project)["rows"] if r["gate"] == "proof"]
        self.assertEqual((proof["runs"], proof["seconds"]), (1, data["steps"]["proof"]))
        self.assertIsNone(proof["catches"])

    def test_json_carries_the_ablation(self):
        self.case()
        p = self.finish("--json", "--why-not-caught", "none: test")
        res, end = json.JSONDecoder().raw_decode(p.stdout)
        self.assertEqual(p.stdout[end:].strip(), "", p.stdout[end:])
        self.assertEqual((res["ablation"]["total"], res["ablation"]["proven"]), (2, 1))

    def test_a_slow_run_is_cut_at_the_deadline(self):
        self.write("calc.py", AFTER)  # the reverted f() sleeps; the baseline is fast
        self.write("test_calc.py", "import calc, time\nif calc.f() != 2:\n    time.sleep(60)\nassert calc.f() == 2\n")
        t = time.time()
        p = self.finish(env={"FM_ABLATE_BUDGET": "1"})
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertRegex(p.stdout, r"not run|timed out")
        # T-3253: uncapped, the 60 s sleep alone exceeds the bar; capped, a finish under load (2026-11-05: over 5 s at
        # load 60 on 16 CPUs) stays far below it, so the bar shows the cut without timing the rest of the close
        self.assertLess(time.time() - t, 30)


class UnreadableDiff(ForemanTestCase):
    """A git diff that fails (fail=None) is unreadable: the change is asked for, never passed with zero hunks."""

    def test_an_extensionless_hook_is_code_to_prove(self):  # an M change to plugin/hooks/hook must not close unproven
        from unittest import mock
        from sampo import cli, core
        p, b = mock.Mock(root=self.repo, lane=None), mock.Mock(id="T-1")
        with mock.patch.object(core, "task_base", return_value="a" * 40), \
                mock.patch.object(core, "worktree_tree", return_value="b" * 40), \
                mock.patch.object(core, "_git", return_value="plugin/hooks/hook\0"):
            self.assertTrue(cli._code_changed(p, b))
        with mock.patch.object(core, "task_base", return_value="a" * 40), \
                mock.patch.object(core, "worktree_tree", return_value="b" * 40), \
                mock.patch.object(core, "_git", return_value="NOTES.md\0plugin/tests/test_x.py\0"):
            self.assertFalse(cli._code_changed(p, b))

    def test_only_diagnostic_bisect_can_skip_quoted_and_binary_files(self):
        from sampo import cli
        quoted = 'diff --git "a/a\\"b" "b/a\\"b"\n--- "a/a\\"b"\n+++ "b/a\\"b"\n@@ -1 +1 @@\n-x\n+y\n'
        binary = "diff --git a/blob b/blob\nBinary files a/blob and b/blob differ\n"
        plain = "diff --git a/c b/c\n--- a/c\n+++ b/c\n@@ -1 +1 @@\n-x\n+z\n"
        for extra in (quoted, binary):
            with self.assertRaises(cli.UsageError):
                cli._hunks(extra + plain)
            self.assertEqual(cli._hunks(extra + plain, diagnostic=True), cli._hunks(plain))
        with self.assertRaises(cli.UsageError):
            cli._hunks("bad header\n@@ -1 +1 @@\n-x\n+y\n", diagnostic=True)

    def test_a_failed_patch_read_is_not_a_zero_hunk_pass(self):
        from unittest import mock
        from sampo import cli, core
        p, b = mock.Mock(root=self.repo, lane=None), mock.Mock(id="T-1")
        with mock.patch.object(core, "_git", return_value=None):
            with self.assertRaisesRegex(cli.UsageError, "patch"):
                cli.task_prove_hunks(p, b, mock.Mock(json=False), snapshot=("base", "tree", ["a.py"]))

    def test_a_failed_diff_counts_as_a_code_change_and_refuses_the_prove(self):
        from unittest import mock
        from sampo import cli, core
        p, b = mock.Mock(root=self.repo, lane=None), mock.Mock(id="T-1")
        with mock.patch.object(core, "task_base", return_value="a" * 40), \
                mock.patch.object(core, "worktree_tree", return_value="b" * 40), \
                mock.patch.object(core, "_git", return_value=None):
            self.assertTrue(cli._code_changed(p, b))
            with self.assertRaises(cli.UsageError):
                cli.task_prove_hunks(p, b, mock.Mock(json=False))


class JudgedWhereItRuns(ForemanTestCase):
    """T-15737 (SECURITY): the guard judges a proof's command in the scratch tree it runs in: there a script it names can be the
    one of before the change."""

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.marker, self.keep = os.path.join(self.tmp, "old-ran"), os.path.join(self.home, "keep")
        os.makedirs(self.keep)
        self.write("calc.py", BEFORE)
        self.write("probe.sh", f"touch {self.marker}\nrm -rf ~/keep\n")  # ~ is this test's own home
        subprocess.run(["git", "-C", self.repo, "add", "-A"], check=True)
        subprocess.run(["git", "-C", self.repo, "commit", "-qm", "calc"], check=True)
        self.tid = json.loads(self.fm("task", "new", "Return 2", "--type", "FIX", "--tier", "S", "--ac", "x :: true",
                                      "--step", "change it", "--json").stdout)["id"]
        self.fm("focus", self.tid)
        self.write("calc.py", AFTER)
        self.write("probe.sh", CHECK + "\n")

    def write(self, rel, text):
        with open(os.path.join(self.repo, rel), "w") as f:
            f.write(text)

    def unharmed(self, res):
        self.assertFalse(os.path.exists(self.marker), "the older script ran: " + res.stdout + res.stderr)
        self.assertTrue(os.path.isdir(self.keep))

    def test_a_reversed_script_the_guard_refuses_is_not_run_and_the_other_hunks_are(self):
        res = self.fm("task", "prove", self.tid, "--hunks", "--run", "sh probe.sh", check=False, timeout=120)
        self.unharmed(res)
        self.assertIn("not run (the guard refuses the check with this put back)", res.stdout + res.stderr)
        self.assertIn("1/2 hunks proven, 1 not tested", res.stdout + res.stderr)  # f is proven, g is not

    def test_the_benchs_start_tree_side_is_judged_there(self):
        res = self.fm("task", "evidence", self.tid, "--bench", "sh probe.sh", "--repeat", "1", check=False, timeout=120)
        self.unharmed(res)
        self.assertEqual(res.returncode, 2, res.stdout + res.stderr)
        self.assertIn("won't run the stored command", res.stdout + res.stderr)


class ProveHunksMembers(_Case):  # T-15461 and T-15512: the two members of one batch, each with its failure case
    def test_hunks_without_run_is_a_usage_error_naming_run(self):  # T-15461: args.run None reached run_command as a TypeError
        self.write("calc.py", AFTER)
        res = self.fm("task", "prove", self.tid, "--hunks", check=False)
        text = res.stdout + res.stderr
        self.assertNotEqual(res.returncode, 0)
        self.assertIn("--run", text)
        self.assertNotIn("TypeError", text)
        self.assertNotIn("Traceback", text)

    def test_the_close_hint_names_the_command_with_its_run(self):  # T-15461: the hint must not send the reader into the refusal
        from types import SimpleNamespace
        from sampo import cli
        p = SimpleNamespace(root=self.repo, dir=self.repo, lane=None)
        b = SimpleNamespace(id=self.tid, meta={}, evidence=list)
        with unittest.mock.patch("sampo.map.load", return_value={}), unittest.mock.patch("sampo.map.tests_for", return_value=[]), \
                unittest.mock.patch("sampo.core.read_meta", return_value={}):
            self.assertIn(f"sampo task prove {self.tid} --hunks --run CMD", cli._not_verified(p, b, ["calc.py"]))

    def test_a_docs_only_change_proves_no_hunks_without_run(self):  # T-15461: the no-code-hunks exit comes before the --run refusal
        self.write("notes.md", "docs only\n")
        res = self.fm("task", "prove", self.tid, "--hunks", check=False)
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertIn("no code hunks to prove", res.stdout + res.stderr)
        self.assertNotIn("--run", res.stdout + res.stderr)

    def test_a_failed_task_diff_read_is_refused_not_a_clean_proof(self):  # T-15512: a failed diff proved zero hunks
        from types import SimpleNamespace
        from unittest import mock
        from sampo import cli, core
        self.write("calc.py", AFTER)
        subprocess.run(["git", "-C", self.repo, "commit", "-qam", "after"], check=True)
        base = subprocess.check_output(["git", "-C", self.repo, "rev-parse", "HEAD~1"], text=True).strip()
        tree = subprocess.check_output(["git", "-C", self.repo, "rev-parse", "HEAD^{tree}"], text=True).strip()
        real = core._git

        for read in ("--name-only", "--full-index"):  # the file list, then the patch
            def failing(root, *args, _read=read, **kw):
                if "diff" in args and _read in args:  # git exits non-zero here: _git answers with the caller's fail value
                    return real(root, "rev-parse", "--verify", "--quiet", "refs/heads/no-such-branch", **kw)
                return real(root, *args, **kw)
            with self.subTest(read=read), mock.patch.object(core, "task_base", return_value=base), \
                    mock.patch.object(core, "worktree_tree", return_value=tree), \
                    mock.patch.object(core, "_git", side_effect=failing):
                p = SimpleNamespace(root=self.repo, dir=self.repo, lane=None)
                b = SimpleNamespace(id=self.tid, meta={"base": base})
                args = SimpleNamespace(run=CHECK, timeout=30, max=20, json=False)
                with self.assertRaises(cli.UsageError):
                    cli.task_prove_hunks(p, b, args)
                self.assertFalse(hasattr(args, "hunks_result"))  # no proof was recorded


class InterruptedBaseline(unittest.TestCase):
    def test_failure_alongside_a_kill_names_only_the_genuine_red(self):
        from sampo import cli
        out = ("run.py: test_calc.Slow still running after 480s: killed (T-1808)\n"
               "  failed class: test_calc.Calc\n  failed class: test_calc.Slow\n")
        msg = cli._unchanged_red(1, out, 600)
        self.assertIn("fails on the unchanged tree", msg)
        self.assertIn("failing: test_calc.Calc", msg)
        self.assertNotIn("test_calc.Slow", msg.split("failing:")[-1])

    def test_scratch_failure_discloses_every_omitted_class(self):
        from sampo import cli
        text = "".join(f"  failed class: test_calc.Case{i}\n" for i in range(11))
        summary = cli._unchanged_red(1, text, 600).split("failing:")[-1]
        self.assertIn("3 left out", summary)
        self.assertEqual(summary.count("test_calc."), 8)

    def test_outer_timeout_and_deadline_are_inconclusive(self):
        from sampo import cli
        for code, text in ((124, "  failed class: test_calc.Calc\n"),
                           (1, "INCOMPLETE (stopped at its deadline)\n"),
                           (1, "  not run class: test_calc.Missed\n"),
                           (1, "run.py: test_calc.Slow still running at the run's deadline (12s in): killed\n")):
            with self.subTest(text=text):
                self.assertIn("didn't finish", cli._unchanged_red(code, text, 600))
