# map-links: plugin/lib/sampo/cli.py plugin/lib/sampo/map.py
"""T-1467: a file that co-changes with many tests (CHANGELOG.md, edited by every task) carries no signal: its co-change
pairs ran ~28 test files on every close. A narrow pair (hooks.json and its wiring test) still runs."""
import os
import subprocess

from helpers import ForemanTestCase

from sampo import core as c


class AffectedHubs(ForemanTestCase):
    def commit(self, files, msg):
        for rel, body in files.items():
            os.makedirs(os.path.dirname(os.path.join(self.repo, rel)) or self.repo, exist_ok=True)
            with open(os.path.join(self.repo, rel), "w") as f:
                f.write(body)
        for args in (["add", "-A"], ["-c", "user.email=t@t", "-c", "user.name=t", "commit", "-qm", msg]):
            subprocess.run(["git", "-C", self.repo, *args], check=True)

    def test_a_hub_file_brings_no_paired_tests_and_a_narrow_pair_still_does(self):
        from sampo import cli
        self.fm("init")
        self.fm("check", "affected", "python3 -m pytest -q {tests}")
        for i in range(3):  # every change also touched the changelog, as every task here does
            for n in range(12):
                self.commit({f"tests/test_part{n}.py": f"N = {i}\n", f"src/part{n}.py": f"N = {i}\n",
                             "CHANGELOG.md": f"# {i} {n}\n"}, f"part {n} round {i}")
            self.commit({"hooks/hooks.json": f'{{"n": {i}}}\n', "tests/test_wiring.py": f"N = {i}\n"}, f"wire {i}")
        self.fm("task", "new", "note it", "--type", "FIX", "--tier", "S", "--ac", "a :: true", "--step", "s", "--focus")
        with open(os.path.join(self.repo, "CHANGELOG.md"), "a") as f:
            f.write("- a line\n")
        p = c.find_project(self.repo, create=False)
        _, tests, _ = cli.affected(p)
        self.assertFalse([t for t in tests if "test_part" in t], tests)
        with open(os.path.join(self.repo, "hooks", "hooks.json"), "w") as f:
            f.write('{"n": 9}\n')
        _, tests, _ = cli.affected(p)
        self.assertIn("tests/test_wiring.py", tests)

    def test_a_hook_path_module_brings_test_core_for_its_import_budget(self):
        # T-2307: a new top-level import in fmhooks.py passed the lane and failed only at ship (T-2305)
        from sampo import cli
        self.fm("init")
        self.fm("check", "affected", "python3 -m pytest -q {tests}")
        self.commit({"plugin/lib/sampo/hooks.py": "N = 1\n", "plugin/lib/sampo/other.py": "N = 1\n",
                     "plugin/tests/test_core.py": "# map-links: plugin/lib/sampo/later.py\nN = 1\n"}, "seed")  # T-10996: declared, so no rule
        self.fm("task", "new", "note it", "--type", "FIX", "--tier", "S", "--ac", "a :: true", "--step", "s", "--focus")
        p = c.find_project(self.repo, create=False)
        for rel, want in (("plugin/lib/sampo/other.py", False), ("plugin/lib/sampo/hooks.py", True),
                          ("plugin/lib/sampo/core.py", True)):
            with open(os.path.join(self.repo, rel), "w") as f:
                f.write("N = 2\n")
            _, tests, _ = cli.affected(p)
            self.assertEqual("plugin/tests/test_core.py" in tests, want, (rel, tests))

    def test_a_hub_file_that_once_turned_the_gates_red_brings_the_test_it_broke(self):
        # T-2148: MASTER.md co-changes with every task, so no pair links it, yet an edit to it broke test_docs (T-2147)
        from sampo import cli
        self.fm("init")
        self.fm("check", "affected", "python3 -m pytest -q {tests}")
        for n in range(12):
            self.commit({f"tests/test_part{n}.py": "N = 1\n", f"src/part{n}.py": "N = 1\n", "MASTER.md": f"# {n}\n"},
                        f"part {n}")
        self.commit({"tests/test_docs.py": "def test_count():\n    open('MASTER.md')\n"}, "docs test")
        p = c.find_project(self.repo, create=False)
        cli._baseline(p, [("python3 -m pytest -q", 1, "FAILED tests/test_docs.py::test_count - AssertionError\n"
                             "==== 1 failed in 0.1s ====\n", None)])
        bid = next(b.id for b in c.load_briefs(p) if b.meta.get("baseline"))
        self.commit({"MASTER.md": "# fixed\n", "CHANGELOG.md": "- count\n"}, f"MASTER map table count ({bid})")
        self.commit({"src/count.py": "N = 3\n", "CHANGELOG.md": "- count fixed\n"}, f"count fix ({bid})")
        p = c.find_project(self.repo, create=False)
        for rel in ("MASTER.md", "src/count.py"):  # T-6345: a squash landing is its task's only where its ledger touched it
            c.log_event(p, "touched", task=bid, data={"file": os.path.join(self.repo, rel)})
        self.fm("task", "new", "note it", "--type", "FIX", "--tier", "S", "--ac", "a :: true", "--step", "s", "--focus")
        with open(os.path.join(self.repo, "MASTER.md"), "a") as f:
            f.write("- a line\n")
        _, tests, _ = cli.affected(p)
        self.assertNotIn("tests/test_docs.py", tests)  # the baseline task is still open: nothing learned yet
        cli.mutate(p, bid, lambda x: x.meta.update(status="done"), "test_done")  # its fix shipped
        self.commit({"src/other.py": "N = 2\n"}, "other")  # HEAD moves, so the map is rebuilt
        _, tests, _ = cli.affected(p)
        self.assertIn("tests/test_docs.py", tests)
        self.assertFalse([t for t in tests if "test_part" in t], tests)
        from sampo import map as smap
        broke = smap.load(p)["broke"]  # the code fix links; its changelog line, a record, doesn't
        self.assertEqual(broke.get("src/count.py"), ["tests/test_docs.py"], broke)
        self.assertNotIn("CHANGELOG.md", broke)

    def test_touch_attribution_only_visits_closed_baseline_candidates_under_the_file_limit(self):
        from unittest import mock
        from sampo import cli, map as smap
        self.fm("init")
        self.commit({"tests/test_read.py": "def test_read(): pass\n"}, "test")
        p = c.find_project(self.repo)
        cli._baseline(p, [("pytest", 1, "FAILED tests/test_read.py::test_read - AssertionError\n", None)])
        bid = next(b.id for b in c.load_briefs(p) if b.meta.get("baseline"))
        cli.mutate(p, bid, lambda b: b.meta.update(status="done"), "test_done")
        self.commit({"a.py": "v = 1\n"}, f"repair ({bid})")
        self.commit({"b.py": "v = 2\n"}, "ordinary (T-29999)")
        self.commit({f"part{i}.py": "v = 1\n" for i in range(21)}, f"bulk ({bid})")
        c.log_event(p, "touched", task=bid, data={"file": os.path.join(self.repo, "a.py")})
        with mock.patch.object(c, "squash_touches", wraps=c.squash_touches) as touches, \
                mock.patch.object(smap, "_git", wraps=smap._git) as read:
            report = smap.build(p)
        self.assertEqual(report["broke"], {"a.py": ["tests/test_read.py"]})
        self.assertCountEqual([call.args[2] for call in read.call_args_list if call.args[1] == "log"],
                              ["--since=180.days", "--since=365.days"])
        touches.assert_called_once_with(p, [f"repair ({bid})"])

    def test_a_squash_fix_whose_ledger_never_touched_its_file_brings_no_test(self):
        # T-6345: "count fix (T-ID)" names its task, but that task's ledger never touched src/count.py: not attributed
        from sampo import cli
        self.fm("init")
        self.fm("check", "affected", "python3 -m pytest -q {tests}")
        for n in range(12):
            self.commit({f"tests/test_part{n}.py": "N = 1\n", f"src/part{n}.py": "N = 1\n", "MASTER.md": f"# {n}\n"},
                        f"part {n}")
        self.commit({"tests/test_docs.py": "def test_count():\n    open('MASTER.md')\n"}, "docs test")
        p = c.find_project(self.repo, create=False)
        cli._baseline(p, [("python3 -m pytest -q", 1, "FAILED tests/test_docs.py::test_count - AssertionError\n"
                             "==== 1 failed in 0.1s ====\n", None)])
        bid = next(b.id for b in c.load_briefs(p) if b.meta.get("baseline"))
        self.commit({"MASTER.md": "# fixed\n"}, f"MASTER map table count ({bid})")
        self.commit({"src/count.py": "N = 3\n"}, f"count fix ({bid})")
        c.log_event(p, "touched", task=bid, data={"file": os.path.join(self.repo, "MASTER.md")})  # not src/count.py
        cli.mutate(p, bid, lambda x: x.meta.update(status="done"), "test_done")
        self.commit({"src/other.py": "N = 2\n"}, "other")
        from sampo import map as smap
        self.assertNotIn("src/count.py", smap.load(p)["broke"])

    def test_a_names_runner_gets_only_the_tests_in_its_folder(self):
        # T-2836: "python3 plugin/tests/run.py {names}" was handed plugin/templates/mcp-server/test_server.py by bare
        # name; run.py found no such module and every close touching that template was refused
        from sampo import cli
        self.fm("init")
        self.commit({"tests/run.py": "pass\n", "tests/test_a.py": "N = 0\n", "src/a.py": "N = 0\n",
                     "templates/srv/test_server.py": "N = 0\n", "templates/srv/server.py": "N = 0\n"}, "base")
        self.fm("check", "affected", "python3 tests/run.py {names}")
        self.fm("task", "new", "note it", "--type", "FIX", "--tier", "S", "--ac", "a :: true", "--step", "s", "--focus")
        for rel in ("tests/test_a.py", "templates/srv/test_server.py"):
            with open(os.path.join(self.repo, rel), "a") as f:
                f.write("M = 1\n")
        p = c.find_project(self.repo, create=False)
        cmd, tests, _ = cli.affected(p)
        self.assertEqual(cmd, "python3 tests/run.py test_a")
        self.assertEqual(tests, ["tests/test_a.py"])
        self.fm("check", "affected", "python3 -m pytest -q {tests}")  # a path template can run either: unchanged
        cmd, tests, _ = cli.affected(p)
        self.assertIn("templates/srv/test_server.py", tests)

    def test_path_and_custom_runners_keep_tests_outside_the_default_name_pattern(self):
        from sampo import cli
        self.fm("init")
        self.fm("check", "affected", "python3 -m pytest -q {tests}")
        self.commit({"src/hub.py": "N = 1\n", "tests/custom.py": "pass\n", "tests/run.py": "pass\n",
                     "tests/fixtures/test_live.py": "# map-links: src/hub.py\ndef test_live(): pass\n",
                     "tests/live_test.py": "# map-links: src/hub.py\ndef test_live(): pass\n"}, "seed")
        self.fm("task", "new", "note it", "--type", "FIX", "--tier", "S", "--ac", "a :: true", "--step", "s", "--focus")
        with open(os.path.join(self.repo, "src", "hub.py"), "w") as f:
            f.write("N = 2\n")
        p = c.find_project(self.repo, create=False)
        self.assertIn("tests/fixtures/test_live.py", cli.affected(p)[1])
        self.fm("check", "affected", "python3 tests/custom.py {names}")
        self.assertIn("tests/live_test.py", cli.affected(p)[1])
        self.fm("check", "affected", "python3 tests/run.py -p '*_test.py' {names}")
        self.assertIn("tests/live_test.py", cli.affected(p)[1])

    def test_a_second_runner_never_supplies_names_to_run_py(self):
        from sampo import cli
        self.fm("init")
        self.fm("check", "affected", "python3 tests/run.py {names}")
        self.commit({"src/hub.py": "N = 1\n",
                     "tests/run.py": "import sys\nassert sys.argv[1:] == ['test_alpha'], sys.argv\n",
                     "tests/test_alpha.py": "# map-links: src/hub.py\nN = 1\n",
                     "ui/app.test.tsx": "// map-links: src/hub.py\n",
                     "mods/test_ui/ready": ""}, "fixture")
        p = c.find_project(self.repo)
        c.update_meta(p, affected_by={".tsx": "cd mods/test_ui && test -f ready"})
        with open(os.path.join(self.repo, "src/hub.py"), "w") as f:
            f.write("N = 2\n")
        with open(os.path.join(self.repo, "ui/app.test.tsx"), "a") as f:
            f.write("// changed\n")
        cmd, tests, _ = cli.affected(p, since="HEAD")
        self.assertIn("ui/app.test.tsx", tests)
        self.assertEqual(c.run_command(self.repo, cmd)[0], 0, cmd)
        self.assertEqual(cli._run_py_names(cmd), ("tests", ["test_alpha"]))

    def test_affected_names_a_rejected_selection_without_inventing_a_failed_class(self):
        self.fm("init")
        self.fm("check", "affected", "python3 tests/run.py {names}")
        self.commit({"src/hub.py": "N = 1\n",
                     "tests/run.py": "import sys\nsys.exit('run.py: no test matches test_gone; did you mean -k gone?')\n",
                     "tests/test_gone.py": "# map-links: src/hub.py\n"}, "fixture")
        with open(os.path.join(self.repo, "src/hub.py"), "w") as f:
            f.write("N = 2\n")
        got = self.fm("check", "--affected", "--since", "HEAD", "--json", check=False)
        self.assertNotEqual(got.returncode, 0)
        import json
        rec = json.loads(got.stdout)
        self.assertEqual(rec["failed"], [])
        self.assertEqual(rec["verdict"], "red: no test matches test_gone")

    def test_a_fixture_or_helper_is_never_named_to_a_names_runner(self):
        # T-14537: the affected run named tests/fixtures/train_trusting.py as train_trusting; run.py answered 'no test
        # matches' and exited 1 with no failing class, so every lane whose affected set held the fixture read red
        from sampo import cli
        self.fm("init")
        self.fm("check", "affected", "python3 tests/run.py {names}")
        self.commit({"src/hub.py": "N = 1\n", "tests/run.py": "N = 1\n",
                     "tests/test_alpha.py": "# map-links: src/hub.py\nN = 1\n",
                     "tests/fixtures/helper_fx.py": "# map-links: src/hub.py\nN = 1\n",
                     "tests/helper_util.py": "# map-links: src/hub.py\nN = 1\n"}, "seed")
        self.fm("task", "new", "note it", "--type", "FIX", "--tier", "S", "--ac", "a :: true", "--step", "s", "--focus")
        with open(os.path.join(self.repo, "src", "hub.py"), "w") as f:
            f.write("N = 2\n")
        p = c.find_project(self.repo, create=False)
        cmd, tests, _ = cli.affected(p)
        self.assertIn("test_alpha", cmd, cmd)
        self.assertNotIn("helper_fx", cmd, cmd)
        self.assertNotIn("helper_util", cmd, cmd)
