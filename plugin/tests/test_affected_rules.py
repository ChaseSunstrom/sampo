"""T-2992: the standing-rule tests (self-docs, model rules, left-out, rename scan) run in every affected set, so a
builder branch that misses a MASTER bullet or an fm shim fails in its own lane, not after the merge."""
import datetime
import json
import os
import shutil
import subprocess
import tempfile
import unittest

from helpers import ForemanTestCase

from sampo import core as c


class AffectedRules(ForemanTestCase):
    def test_readme_selects_readme_shape_without_a_graph_or_a_past_run(self):
        # T-3981: docs.py already links the test by name, so it is no standing rule.
        from helpers import PLUGIN, read_text
        from sampo import cli
        self.fm("init")
        self.fm("check", "affected", "python3 plugin/tests/run.py {names}")
        source = read_text(os.path.join(PLUGIN, "tests", "test_docs.py"))
        self.assertIn("class ReadmeShape(", source)
        test = "plugin/tests/test_docs.py"
        AffectedLaneBase.commit(self, self.repo, {"README.md": "# Intro\n", "plugin/lib/sampo/docs.py": "",
                                                 test: source, "unrelated.md": "Elsewhere\n"}, "seed")
        p = c.find_project(self.repo)
        cmd, tests, _ = cli.affected(p, only=["README.md"], since="HEAD", replay=True)
        self.assertIn(test, tests)
        self.assertIn("test_docs", cmd.split())
        self.assertNotIn(test, cli.affected(p, only=["unrelated.md"], since="HEAD", replay=True)[1])

    def test_a_factory_change_selects_the_security_record_test(self):  # T-11311: its map-links header names the factory source
        from helpers import PLUGIN, read_text
        from sampo import cli
        self.fm("init")
        self.fm("check", "affected", "python3 plugin/tests/run.py {names}")
        source = read_text(os.path.join(PLUGIN, "tests", "test_factory_security.py"))
        self.assertIn("map-links: plugin/lib/sampo/factory/", source)
        test = "plugin/tests/test_factory_security.py"
        AffectedLaneBase.commit(self, self.repo, {"plugin/lib/sampo/factory/api.py": "x = 1\n", test: source,
                                                 "unrelated.md": "Elsewhere\n"}, "seed")
        p = c.find_project(self.repo)
        _, tests, _ = cli.affected(p, only=["plugin/lib/sampo/factory/api.py"], since="HEAD", replay=True)
        self.assertIn(test, tests)
        self.assertNotIn(test, cli.affected(p, only=["unrelated.md"], since="HEAD", replay=True)[1])

    def test_a_lanes_change_selects_the_cargo_disk_test(self):  # T-9432: its map-links header names lanes.py
        from helpers import PLUGIN, read_text
        from sampo import cli
        self.fm("init")
        self.fm("check", "affected", "python3 plugin/tests/run.py {names}")
        source = read_text(os.path.join(PLUGIN, "tests", "test_cargo_disk.py"))
        self.assertIn("map-links: plugin/lib/sampo/lanes.py", source)
        test = "plugin/tests/test_cargo_disk.py"
        AffectedLaneBase.commit(self, self.repo, {"plugin/lib/sampo/lanes.py": "x = 1\n", test: source,
                                                 "unrelated.md": "Elsewhere\n"}, "seed")
        p = c.find_project(self.repo)
        _, tests, _ = cli.affected(p, only=["plugin/lib/sampo/lanes.py"], since="HEAD", replay=True)
        self.assertIn(test, tests)
        self.assertNotIn(test, cli.affected(p, only=["unrelated.md"], since="HEAD", replay=True)[1])

    def test_a_change_of_the_land_lock_selects_the_stale_check_starts(self):  # T-6988: the lane that broke them ran only its own tests
        from helpers import PLUGIN, read_text
        from sampo import cli
        self.fm("init")
        self.fm("check", "affected", "python3 plugin/tests/run.py {names}")
        owner = "plugin/lib/sampo/train.py"  # the file that takes the land's lock and starts a stale lane's check
        code = read_text(os.path.join(PLUGIN, "lib", "sampo", "train.py"))
        self.assertTrue("def _land_lock(" in code and "the land started its check" in code, "both live here: else name their new file")
        source = read_text(os.path.join(PLUGIN, "tests", "test_lane_land.py"))
        self.assertIn("class StaleCheckStart(", source)
        test = "plugin/tests/test_lane_land.py"
        AffectedLaneBase.commit(self, self.repo, {owner: "x = 1\n", test: source, "unrelated.md": "Elsewhere\n"}, "seed")
        p = c.find_project(self.repo)
        cmd, tests, _ = cli.affected(p, only=[owner], since="HEAD", replay=True)
        self.assertIn(test, tests)
        self.assertIn("test_lane_land", cmd.split(), "the whole module runs, so its StaleCheckStart class does")
        self.assertNotIn(test, cli.affected(p, only=["unrelated.md"], since="HEAD", replay=True)[1])

    def test_every_affected_run_carries_the_rule_tests(self):
        from sampo import cli
        self.fm("init")
        self.fm("check", "affected", "python3 -m pytest -q {tests}")
        files = {"plugin/lib/sampo/other.py": "N = 1\n"}
        rules = ("test_doctor", "test_models", "test_left_out", "test_rename_scan", "test_rename_aliases",
                 "test_redefinitions", "test_suite_hygiene")
        files.update({f"plugin/tests/{t}.py": "N = 1\n" for t in rules})
        for rel, body in files.items():
            os.makedirs(os.path.dirname(os.path.join(self.repo, rel)), exist_ok=True)
            with open(os.path.join(self.repo, rel), "w") as f:
                f.write(body)
        for args in (["add", "-A"], ["-c", "user.email=t@t", "-c", "user.name=t", "commit", "-qm", "seed"]):
            subprocess.run(["git", "-C", self.repo, *args], check=True)
        self.fm("task", "new", "note it", "--type", "FIX", "--tier", "S", "--ac", "a :: true", "--step", "s", "--focus")
        p = c.find_project(self.repo, create=False)
        with open(os.path.join(self.repo, "plugin/lib/sampo/other.py"), "w") as f:
            f.write("N = 2\n")
        _, tests, _ = cli.affected(p)
        for t in rules:  # unlinked to any code file, so the map derives them as rule tests
            self.assertIn(f"plugin/tests/{t}.py", tests)


class FamilyJoin(unittest.TestCase):
    def test_family_selection_keeps_exact_siblings_and_excludes_similar_prefixes(self):
        # T-4448: a direct match for smith_cards must not hide the family link to smith.
        from sampo import map as smap
        files = ["src/smith.py", "src/smith_cards.py", "src/smithy.py", "src/smith.js",
                 "tests/test_smith_cards.py", "tests/test_smith_cards_daily.py",
                 "tests/test_smithy_cards.py", "tests/test_smith_cards.js"]
        with tempfile.TemporaryDirectory() as root:
            links = smap._test_links(root, files, set(files))
        self.assertCountEqual(links["tests/test_smith_cards.py"], ["src/smith.py", "src/smith_cards.py"])
        expected = ["tests/test_smith_cards.py", "tests/test_smith_cards_daily.py"]
        for source in ("src/smith.py", "src/smith_cards.py"):
            self.assertEqual(smap.tests_for({"tests": links}, [source]), expected)
        self.assertEqual(smap.tests_for({"tests": links}, ["src/smith.js"]), ["tests/test_smith_cards.js"])


class FamilyTestsAreLinked(ForemanTestCase):
    """T-4448: a land's affected gate passed a merge that changed smith.py while test_smith_cards.Harness was red: the
    test is named for the family its module heads (test_smith_cards → smith.py), and that link was never made."""

    def test_a_family_test_is_linked_to_the_module_that_heads_it(self):
        from sampo import map as smap
        sources = ["plugin/lib/sampo/smith.py", "plugin/lib/sampo/smithmod.py", "plugin/lib/sampo/cards.py",
                   "plugin/lib/sampo/ab.py"]
        self.assertEqual(smap._family("plugin/tests/test_smith_cards.py", sources, ".py"), ["plugin/lib/sampo/smith.py"])
        self.assertEqual(smap._family("plugin/tests/test_smithmod.py", sources, ".py"), [])  # no underscore: not a family
        self.assertEqual(smap._family("plugin/tests/test_ab_x.py", sources, ".py"), [], "a 2-letter head is no family")
        self.assertEqual(smap._family("plugin/tests/test_smith_cards.js", sources, ".js"), [], "another language")


class SubprocessTestsAreLinked(ForemanTestCase):
    """T-3963: 2026-11-08's train left out T-3929 (night.py, moonscale.py: test_kalevala asserts the grow exit code by
    running the CLI) and T-3324 (hooks.py: test_breaker runs the hook as a subprocess and counts its log lines). No
    import or name links such a test to the module it drives, so the test names it on a map-links line."""

    def test_a_test_that_drives_a_module_through_a_subprocess_is_linked_to_it(self):
        from helpers import PLUGIN
        from sampo import map as smap
        root = os.path.dirname(PLUGIN)
        for test, mods in (("test_kalevala", ("night", "moonscale")), ("test_breaker", ("hooks",))):
            linked = smap._marked(root, f"plugin/tests/{test}.py")
            for mod in mods:
                self.assertIn(f"plugin/lib/sampo/{mod}.py", linked, f"{test} drives {mod} in a subprocess")

    def test_large_task_scenarios_follow_the_planner_and_their_drivers(self):
        from helpers import PLUGIN
        from sampo import cli
        from sampo import map as smap
        root = os.path.dirname(PLUGIN)
        # A three-letter family name cannot disambiguate unrelated tests such as test_big_read.
        scenarios = {"big_plan": "bigview", "big_run": "lanes", "big_turn": "hooks", "big_giant_wave": "lanes",
                     "big_milestone_close": "train", "big_review": "auditrun", "sampo_big_plan_scope": "cli"}
        rules = set(cli.rule_test_names(root, {"tests": {}}))
        for name, driver in scenarios.items():
            with self.subTest(name=name):
                module = "test_" + name
                path = f"plugin/tests/{module}.py"
                links = smap._marked(root, path)
                self.assertTrue(all(os.path.isfile(os.path.join(root, f)) for f in links))
                for source in ("big", "core", "cli", driver):
                    self.assertIn(path, smap.tests_for({"tests": {path: links}}, [f"plugin/lib/sampo/{source}.py"]))
                self.assertNotIn(module, rules)

    def test_smith_scenarios_follow_the_harness_instead_of_every_unrelated_change(self):
        # T-14043. These run Smith through test_code or a scripted model. Import discovery misses the child process.
        from helpers import PLUGIN
        from sampo import cli
        from sampo import map as smap
        root = os.path.dirname(PLUGIN)
        scenarios = ("test_perf_measure_first", "test_proof_red_on_unfixed", "test_code_loop_break",
                     "test_code_close_scaffold", "test_perf_scenario_step", "test_reason_vote")
        rules = set(cli.rule_test_names(root, {"tests": {}}))
        for name in scenarios:
            with self.subTest(name=name):
                links = smap._marked(root, f"plugin/tests/{name}.py")
                self.assertIn("plugin/lib/sampo/smith.py", links)
                self.assertIn("plugin/lib/sampo/models.py", links)
                self.assertIn("plugin/lib/sampo/cli.py", links)
                self.assertTrue(all(os.path.isfile(os.path.join(root, src)) for src in links))
                self.assertNotIn(name, rules)


class DeclaredScopeIsNoRule(ForemanTestCase):
    """T-10996: a test whose map-links header names files declared a scope, so it is no standing rule even when the tree
    holds none of those files yet (test_train_base_recheck's test_aged, map-links: a.txt, a lane's file). Read as a rule,
    it ran on every change and its red on the base filed a capture. A header-less test still is one."""

    def test_a_module_that_names_files_the_tree_lacks_is_no_rule_and_a_bare_one_is(self):
        from sampo import cli
        from sampo import map as smap
        self.fm("init")
        files = {"src/mine.py": "N = 1\n", "src/mine.py,": "N = 2\n",
                 "plugin/tests/test_declared_peer.py": "# map-links: src/mine.py\n",
                 "plugin/tests/test_declared_later.py": "# map-links: src/later.py\nN = 1\n",
                 "plugin/tests/test_declared_comma.py": "# map-links: src/mine.py, src/other.py\nN = 1\n",
                 "plugin/tests/test_declared_empty.py": "# map-links:   \nN = 1\n",
                 "plugin/tests/test_declared_bare.py": "N = 1\n"}
        for rel, body in files.items():
            os.makedirs(os.path.dirname(os.path.join(self.repo, rel)), exist_ok=True)
            with open(os.path.join(self.repo, rel), "w") as f:
                f.write(body)
        for args in (["add", "-A"], ["-c", "user.email=t@t", "-c", "user.name=t", "commit", "-qm", "seed"]):
            subprocess.run(["git", "-C", self.repo, *args], check=True)
        m = smap.build(c.find_project(self.repo, create=False))
        rules = cli.rule_test_names(self.repo, m)
        self.assertNotIn("test_declared_later", rules, "a header naming a file the tree lacks still declares a scope")
        self.assertNotIn("test_declared_comma", rules, "a comma-separated header declares a scope too")
        self.assertIn("plugin/tests/test_declared_comma.py", smap.tests_for(m, ["src/mine.py"]))
        self.assertIn("plugin/tests/test_declared_comma.py", smap.tests_for(m, ["src/mine.py,"]))
        from unittest.mock import patch
        with patch.object(cli, "HUB_WEIGHT", 0):
            picks = cli._hub_tests(c.find_project(self.repo), m, None, ["src/mine.py"],
                                   symbols={"src/mine.py": {"unmentioned"}})
        self.assertIn("plugin/tests/test_declared_comma.py", picks["src/mine.py"])
        self.assertIn("test_declared_empty", rules, "a blank header cannot claim the following source line")
        self.assertIn("test_declared_bare", rules, "a module with no header and no link is still a rule")

    def test_the_projects_own_copy_of_an_install_module_decides_its_scope(self):
        # T-11020: a project's plugin/tests/test_run.py that declares a scope is no rule, though the sampo install has a
        # header-less test_run.py of the same name: the project's own file is the one that is there to be read
        from sampo import cli
        from sampo import map as smap
        self.fm("init")
        files = {"src/mine.py": "N = 1\n",
                 "plugin/tests/test_run.py": "# map-links: src/later.py\nN = 1\n"}
        for rel, body in files.items():
            os.makedirs(os.path.dirname(os.path.join(self.repo, rel)), exist_ok=True)
            with open(os.path.join(self.repo, rel), "w") as f:
                f.write(body)
        for args in (["add", "-A"], ["-c", "user.email=t@t", "-c", "user.name=t", "commit", "-qm", "seed"]):
            subprocess.run(["git", "-C", self.repo, *args], check=True)
        m = smap.build(c.find_project(self.repo, create=False))
        self.assertNotIn("test_run", cli.rule_test_names(self.repo, m), "the project's declared test_run is no rule")


class AffectedLaneBase(ForemanTestCase):
    """T-3696: a lane that merged main's branch answers only for its own changes. From the task's start commit, every
    file main changed since counted as the lane's: T-3603's lane picked 104 test modules where its own 6 files pick 21."""

    def commit(self, root, files, msg):
        for rel, body in files.items():
            os.makedirs(os.path.dirname(os.path.join(root, rel)), exist_ok=True)
            with open(os.path.join(root, rel), "w") as f:
                f.write(body)
        for args in (["add", "-A"], ["-c", "user.email=t@t", "-c", "user.name=t", "commit", "-qm", msg]):
            subprocess.run(["git", "-C", root, *args], check=True, capture_output=True)

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.fm("check", "affected", "python3 -m pytest -q {tests}")
        self.commit(self.repo, {"src/mine.py": "N = 1\n", "src/theirs.py": "N = 1\n",
                                "tests/test_mine.py": "# map-links: src/mine.py\nN = 1\n",
                                "tests/test_theirs.py": "# map-links: src/theirs.py\nN = 1\n"}, "seed")
        self.lane = os.path.join(self.tmp, "lane")
        subprocess.run(["git", "-C", self.repo, "worktree", "add", "-q", "-b", "lane", self.lane], check=True,
                       capture_output=True)
        self.fm("task", "new", "lane work", "--type", "FIX", "--tier", "S", "--ac", "a :: true", "--step", "s",
                "--focus", cwd=self.lane)
        self.commit(self.lane, {"src/mine.py": "N = 2\n"}, "the lane's own change")
        self.commit(self.repo, {"src/theirs.py": "N = 2\n"}, "main moves on: another task's merge")
        tip = c._git(self.repo, "rev-parse", "HEAD").strip()
        subprocess.run(["git", "-C", self.lane, "-c", "user.email=t@t", "-c", "user.name=t", "merge", "-q", "--no-edit",
                        tip], check=True, capture_output=True)

    def test_a_lane_that_merged_main_selects_only_its_own_changes_tests(self):
        from sampo import cli
        _, tests, changed = cli.affected(c.find_project(self.lane, create=False))
        self.assertNotIn("src/theirs.py", changed)
        self.assertNotIn("tests/test_theirs.py", tests)
        self.assertIn("src/mine.py", changed)
        self.assertIn("tests/test_mine.py", tests)

    def test_a_lane_task_with_no_start_commit_answers_from_the_merge_base_with_main(self):
        """T-4908: a hand-made lane's task had no base, so --affected counted from HEAD (nothing changed) and a change to
        fmguard.py passed its lane check on 4 classes"""
        from sampo import cli
        p = c.find_project(self.lane, create=False)
        b = c.active_brief(c.load_briefs(p), p.lane)
        for k in ("base", "base_tree"):
            b.meta.pop(k, None)
        c.save_brief(p, b)
        _, tests, changed = cli.affected(p)
        self.assertIn("src/mine.py", changed)
        self.assertIn("tests/test_mine.py", tests)
        self.assertNotIn("src/theirs.py", changed)

    def test_no_main_worktree_or_the_main_checkout_keeps_the_task_base(self):
        from unittest import mock
        from sampo import cli, foresight
        p = c.find_project(self.lane, create=False)
        branch = c._git(self.repo, "symbolic-ref", "--short", "HEAD").strip()
        self.assertTrue(branch)
        with mock.patch.object(c, "main_worktree", return_value=None):
            # T-11494: the linked lane can still read the default branch without a main checkout.
            with mock.patch.object(foresight, "default_branch", return_value=branch):
                _, tests, changed = cli.affected(p)
            self.assertIn("src/mine.py", changed)
            self.assertIn("tests/test_mine.py", tests)
            self.assertNotIn("src/theirs.py", changed)
            self.assertNotIn("tests/test_theirs.py", tests)
            with mock.patch.object(foresight, "default_branch", return_value="absent-branch"):
                _, tests, changed = cli.affected(p)
        self.assertIn("src/theirs.py", changed)
        self.assertIn("tests/test_theirs.py", tests)
        self.fm("task", "new", "main work", "--type", "FIX", "--tier", "S", "--ac", "a :: true", "--step", "s", "--focus")
        self.commit(self.repo, {"src/theirs.py": "N = 3\n"}, "main's own task commits")
        _, tests, changed = cli.affected(c.find_project(self.repo, create=False))
        self.assertIn("src/theirs.py", changed)
        self.assertIn("tests/test_theirs.py", tests)


class AffectedFixture(ForemanTestCase):
    """A project with two source files and a test each, a focused task, and the commit helper."""
    commit = AffectedLaneBase.commit

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.fm("check", "affected", "python3 -m pytest -q {tests}")
        self.commit(self.repo, {".gitignore": ".venv/\n", "src/mine.py": "N = 1\n", "src/other.py": "N = 1\n",
                                "tests/test_old.py": "# map-links: src/other.py\nN = 1\n",
                                "tests/test_moved.py": "# map-links: src/other.py\nN = 1\n" * 3,
                                "tests/test_mine.py": "# map-links: src/mine.py\nN = 1\n"}, "seed")
        self.fm("task", "new", "edit", "--type", "FIX", "--tier", "S", "--ac", "a :: true", "--step", "s", "--focus")
        self.p = c.find_project(self.repo, create=False)


class AffectedDeletedTests(AffectedFixture):
    """T-4149: a test file the diff deleted is no test to run (pytest exits 4 on a path that isn't there, and the
    affected run could never pass); a renamed one is run under its new name."""

    def test_a_deleted_test_file_is_not_listed_and_the_rest_still_run(self):
        from sampo import cli
        os.remove(os.path.join(self.repo, "tests", "test_old.py"))
        with open(os.path.join(self.repo, "src", "mine.py"), "w") as f:
            f.write("N = 2\n")
        _, tests, changed = cli.affected(self.p)
        self.assertIn("tests/test_old.py", changed, "the deletion is a change")
        self.assertNotIn("tests/test_old.py", tests)
        self.assertEqual(tests, ["tests/test_mine.py"])

    def test_a_linked_test_on_neither_disk_nor_base_is_left_out(self):  # T-3215: added and reverted inside the window
        from sampo import cli
        from sampo import map as smap
        from unittest import mock
        with open(os.path.join(self.repo, "src", "mine.py"), "w") as f:
            f.write("N = 2\n")
        real = smap.tests_for
        with mock.patch.object(smap, "tests_for", side_effect=lambda m, files: sorted(set(real(m, files)) | {"tests/test_gone.py"})):
            _, tests, _ = cli.affected(self.p)
        self.assertNotIn("tests/test_gone.py", tests, "a path that is on no disk can't run: pytest exits 4")
        self.assertEqual(tests, ["tests/test_mine.py"])

    def test_a_deleted_test_alone_leaves_nothing_to_run_not_a_failing_command(self):
        from sampo import cli
        os.remove(os.path.join(self.repo, "tests", "test_old.py"))
        cmd, tests, _ = cli.affected(self.p)
        self.assertEqual(tests, [])
        self.assertIsNone(cmd)

    def test_deleted_old_name_of_a_renamed_test_file_is_dropped_and_the_new_one_runs(self):
        from sampo import cli
        os.rename(os.path.join(self.repo, "tests", "test_moved.py"), os.path.join(self.repo, "tests", "test_renamed.py"))
        cmd, tests, _ = cli.affected(self.p)
        self.assertEqual(tests, ["tests/test_renamed.py"])
        self.assertNotIn("test_moved", cmd)

    def test_a_committed_deleted_test_and_rename_are_followed_too(self):
        from sampo import cli
        subprocess.run(["git", "-C", self.repo, "rm", "-q", "tests/test_old.py"], check=True)
        subprocess.run(["git", "-C", self.repo, "mv", "tests/test_moved.py", "tests/test_renamed.py"], check=True)
        subprocess.run(["git", "-C", self.repo, "-c", "user.email=t@t", "-c", "user.name=t", "commit", "-qm", "tidy"],
                       check=True, capture_output=True)
        _, tests, _ = cli.affected(self.p)
        self.assertEqual(tests, ["tests/test_renamed.py"])

    def test_a_deleted_test_is_named_as_left_out_not_as_one_the_runner_cant_run(self):
        # T-4155: the old note called it "can't run … run their own suite", the wrong reason
        os.remove(os.path.join(self.repo, "tests", "test_old.py"))
        with open(os.path.join(self.repo, "src", "mine.py"), "w") as f:
            f.write("N = 2\n")
        r = self.fm("check", "--affected", "--json", check=False)
        d = json.loads(r.stdout)
        self.assertEqual(d["deleted_tests"], ["tests/test_old.py"])
        self.assertEqual(d["unrunnable"], [])
        text = self.fm("check", "--affected", check=False).stdout
        self.assertIn("1 deleted test file(s) left out of the command: tests/test_old.py", text)
        self.assertNotIn("can't run", text)

    def test_the_lock_counts_and_slices_only_the_test_files_that_exist(self):
        # T-4155: a deleted file took a LOCK_MODULES slot and was counted as linked
        from sampo import cli
        os.remove(os.path.join(self.repo, "tests", "test_old.py"))
        info = {}
        old, cli.LOCK_MODULES = cli.LOCK_MODULES, 1
        try:
            _, tests, _ = cli.affected(self.p, only=["src/other.py"], lock=info)
        finally:
            cli.LOCK_MODULES = old
        self.assertEqual(tests, ["tests/test_moved.py"], "the one slot goes to a file that exists")
        self.assertEqual(info["linked"], 1)

    def test_the_affected_run_of_a_deleted_test_passes(self):
        self.fm("check", "affected", "true {tests}")  # a runner that passes whatever file it is handed, if it exists
        os.remove(os.path.join(self.repo, "tests", "test_old.py"))
        with open(os.path.join(self.repo, "src", "mine.py"), "w") as f:
            f.write("N = 2\n")
        r = self.fm("check", "--affected", "--json", check=False)
        self.assertEqual(json.loads(r.stdout)["tests"], ["tests/test_mine.py"], r.stdout)


class AffectedVenv(AffectedFixture):
    """T-4150: the linked tests run with the project's own interpreter: its .venv's bin first on PATH, so a module only
    the venv has is found (12 refusals: 'a module is missing' while the project's venv held it)."""

    def stub(self, root):
        """A .venv whose python3 and pytest only leave a mark, so the test sees which interpreter the run used."""
        mark = os.path.join(self.tmp, "venv-mark")
        for name in ("python3", "python", "pytest"):
            path = os.path.join(root, ".venv", "bin", name)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w") as f:
                f.write(f'#!/bin/sh\necho "{name} $VIRTUAL_ENV" >> {mark}\nexit 0\n')
            os.chmod(path, 0o755)
        return mark

    def edit(self, root):
        with open(os.path.join(root, "tests", "test_mine.py"), "a") as f:
            f.write("N = 2\n")

    def test_the_linked_tests_run_with_the_projects_venv(self):
        mark = self.stub(self.repo)
        self.edit(self.repo)
        r = self.fm("check", "--affected", "--json", check=False)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        with open(mark) as f:
            self.assertIn(os.path.join(self.repo, ".venv"), f.read(), "the run used the venv's python3")
        self.assertEqual(json.loads(r.stdout)["venv"], ".venv")

    def test_no_venv_keeps_the_interpreter_on_path(self):
        from sampo import cli
        self.assertEqual(cli._venv_env(self.repo, {"PATH": "/usr/bin"}), ({"PATH": "/usr/bin"}, None))

    def test_a_venv_already_active_is_left_alone(self):
        from sampo import cli
        self.stub(self.repo)
        env = {"PATH": os.path.join(self.repo, ".venv", "bin") + os.pathsep + "/usr/bin",
               "VIRTUAL_ENV": os.path.join(self.repo, ".venv")}
        self.assertEqual(cli._venv_env(self.repo, env), (env, None))

    def test_a_lane_without_its_own_venv_uses_the_main_checkouts(self):
        """A lane is a worktree: untracked folders (.venv) are not copied there, so its tests found no module."""
        mark = self.stub(self.repo)
        lane = os.path.join(self.tmp, "lane")
        subprocess.run(["git", "-C", self.repo, "worktree", "add", "-q", "-b", "lane", lane], check=True,
                       capture_output=True)
        self.fm("task", "new", "lane work", "--type", "FIX", "--tier", "S", "--ac", "a :: true", "--step", "s",
                "--focus", cwd=lane)
        self.edit(lane)
        r = self.fm("check", "--affected", "--json", cwd=lane, check=False)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        with open(mark) as f:
            self.assertIn(os.path.join(self.repo, ".venv"), f.read())
        self.assertEqual(json.loads(r.stdout)["venv"], "the main checkout's .venv")  # T-4155: named, not "the project's"
        self.assertIn("the main checkout's .venv", self.fm("check", "--affected", cwd=lane, check=False).stdout)

    def lane(self, name="lane"):
        lane = os.path.join(self.tmp, name)
        subprocess.run(["git", "-C", self.repo, "worktree", "add", "-q", "-b", name, lane], check=True,
                       capture_output=True)
        self.fm("task", "new", "lane work", "--type", "FIX", "--tier", "S", "--ac", "a :: true", "--step", "s",
                "--focus", cwd=lane)
        return lane

    def test_a_lanes_edit_is_what_the_main_checkouts_editable_venv_imports(self):
        """T-4155: an editable install in the main checkout's venv points at the main checkout's src; the lane's own
        edit must still be what the linked tests import (before the fix the lane's break passed unseen)."""
        import sys
        self.fm("check", "affected", "python3 {tests}")
        self.commit(self.repo, {"src/pkg/mod.py": "VALUE = 1\n",
                                "tests/test_pkg.py": ("# map-links: src/pkg/mod.py\nimport sys\nimport pkg.mod\n"
                                                      "sys.exit(0 if pkg.mod.VALUE == 2 else 3)\n")}, "pkg")
        for name in ("python3", "python"):  # the editable install: main's src comes last on the path, as a .pth adds it
            path = os.path.join(self.repo, ".venv", "bin", name)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w") as f:
                f.write(f'#!/bin/sh\nexport PYTHONPATH="$PYTHONPATH:{self.repo}/src"\nexec {sys.executable} "$@"\n')
            os.chmod(path, 0o755)
        lane = self.lane()
        with open(os.path.join(lane, "src", "pkg", "mod.py"), "w") as f:
            f.write("VALUE = 2\n")
        r = self.fm("check", "--affected", "--json", cwd=lane, check=False)
        self.assertEqual(r.returncode, 0, "the lane's VALUE = 2 is what the test imported: " + r.stdout + r.stderr)
        self.assertEqual(json.loads(r.stdout)["venv"], "the main checkout's .venv")
        with open(os.path.join(lane, "src", "pkg", "mod.py"), "w") as f:
            f.write("VALUE = 3\n")  # the lane breaks it: the test must see that, not main's VALUE = 1
        self.assertEqual(self.fm("check", "--affected", cwd=lane, check=False).returncode, 1)

    def test_a_sampo_trees_own_stdlib_runner_ignores_any_venv(self):
        """T-4155: plugin/tests/run.py is Sampo testing itself: a .venv beside it must not change which python runs it."""
        from sampo import cli
        self.stub(self.repo)
        os.makedirs(os.path.join(self.repo, "plugin", "lib", "sampo"))  # the marker of a Sampo tree
        env = {"PATH": "/usr/bin"}
        self.assertEqual(cli._venv_env(self.repo, env, "python3 plugin/tests/run.py test_mine"), (env, None))
        got, which = cli._venv_env(self.repo, env, "python3 -m pytest -q tests/test_mine.py")
        self.assertEqual(which, ".venv", "a pytest template in that tree still takes the venv")
        self.assertEqual(cli._venv_env(self.repo, env, None)[1], ".venv")

    def test_the_close_runs_the_linked_tests_with_the_projects_venv(self):
        """T-4155: the refusal 'the linked tests couldn't run here (a module is missing)' was the close's own run, which
        ran under the PATH python; it takes the venv too."""
        mark = self.stub(self.repo)
        self.edit(self.repo)
        import types
        from sampo import cli
        args = types.SimpleNamespace(timeout=0, json=True, skip_affected=None, timings=[])
        cli._close_affected(self.p, c.active_brief(c.load_briefs(self.p), self.p.lane), {}, args)
        self.assertTrue(args.timings, "the close ran the linked tests")
        with open(mark) as f:
            self.assertIn(os.path.join(self.repo, ".venv"), f.read())


class SelfDocsAffected(ForemanTestCase):
    """T-4279: `sampo check --affected` runs the doctor's tree-only self docs check on the checked tree, so a docs/map
    line over 2000 characters fails in the lane, not 15 minutes later at the train's doctor gate. A docs-only edit with
    no linked test is checked too."""

    def setUp(self):
        super().setUp()
        from sampo import doctor
        self.fm("init")
        self.fm("check", "affected", "python3 -m pytest -q {tests}")
        real = os.path.dirname(os.path.abspath(doctor.PLUGIN))  # the running Sampo tree: its docs pass the check
        for name in ("MASTER.md", "README.md", "install.sh"):
            shutil.copyfile(os.path.join(real, name), os.path.join(self.repo, name))
        shutil.copytree(os.path.join(real, "docs", "map"), os.path.join(self.repo, "docs", "map"))
        for folder in ("rules", "agents"):
            shutil.copytree(os.path.join(real, "plugin", folder), os.path.join(self.repo, "plugin", folder))
        shutil.copytree(os.path.join(real, "plugin", "skills"), os.path.join(self.repo, "plugin", "skills"),
                        ignore=shutil.ignore_patterns("playbooks", "__pycache__"))
        os.makedirs(os.path.join(self.repo, "plugin", "lib", "sampo"), exist_ok=True)  # the marker of a Sampo tree
        for rel, body in (("src/mine.py", "N = 1\n"), ("tests/test_mine.py", "# map-links: src/mine.py\nN = 1\n")):
            os.makedirs(os.path.join(self.repo, os.path.dirname(rel)), exist_ok=True)
            with open(os.path.join(self.repo, rel), "w", encoding="utf-8") as f:
                f.write(body)
        for args in (["add", "-A"], ["-c", "user.email=t@t", "-c", "user.name=t", "commit", "-qm", "seed"]):
            subprocess.run(["git", "-C", self.repo, *args], check=True, capture_output=True)
        self.fm("task", "new", "docs edit", "--type", "FIX", "--tier", "S", "--ac", "a :: true", "--step", "s", "--focus")
        self.shard = os.path.join(self.repo, "docs", "map", "files-1.md")
        with open(self.shard, encoding="utf-8") as f:
            self.original = f.read()

    def write_shard(self, text):
        with open(self.shard, "w", encoding="utf-8") as f:
            f.write(text)

    def test_self_docs_fails_a_docs_only_edit_with_a_map_line_over_2000_characters(self):
        self.write_shard(self.original + "- " + "x" * 2100 + "\n")
        line = self.original.count("\n") + 1  # the appended line's number
        r = self.fm("check", "--affected", check=False)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn(f"✗ self docs: docs/map/files-1.md:{line} is over 2000 characters", r.stdout)

    def test_self_docs_is_green_and_silent_once_the_line_is_fixed(self):
        self.write_shard(self.original + "- " + "x" * 2100 + "\n")
        self.assertEqual(self.fm("check", "--affected", check=False).returncode, 1)
        self.write_shard(self.original + "- short line\n")
        r = self.fm("check", "--affected", check=False)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertNotIn("self docs", r.stdout)

    def test_self_docs_fails_a_code_change_whose_linked_tests_pass(self):
        """The case that parked three lanes: code and a map line changed together, the linked tests green."""
        self.fm("check", "affected", "true {tests}")
        with open(os.path.join(self.repo, "src", "mine.py"), "w", encoding="utf-8") as f:
            f.write("N = 2\n")
        self.write_shard(self.original + "- " + "x" * 2100 + "\n")
        r = self.fm("check", "--affected", "--evidence", "T-0001", check=False)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("tests/test_mine.py", r.stdout)
        self.assertIn("✗ self docs: docs/map/files-1.md:", r.stdout)
        shown = self.fm("task", "show", "T-0001").stdout
        recorded = [l for l in shown.splitlines() if "self docs: docs/map/files-1.md:" in l]
        self.assertEqual(len(recorded), 1, shown)  # the evidence names the line and is a failed run
        self.assertIn("exit 1", recorded[0])
        self.write_shard(self.original)
        r = self.fm("check", "--affected", "--json", check=False)
        self.assertEqual((json.loads(r.stdout)["exit"], r.returncode), (0, 0), r.stdout + r.stderr)

    def test_self_docs_is_a_json_field_on_the_affected_check(self):
        self.write_shard(self.original + "- " + "x" * 2100 + "\n")
        r = self.fm("check", "--affected", "--json", check=False)
        self.assertEqual(json.loads(r.stdout)["self_docs"]["status"], "FAIL", r.stdout)
        self.write_shard(self.original)
        r = self.fm("check", "--affected", "--json", check=False)
        self.assertEqual(json.loads(r.stdout)["self_docs"]["status"], "PASS", r.stdout)


class RuleTestsReadTheRunCache(ForemanTestCase):
    """T-11011: the standing-rule tests a repo gets are its own (a fake repo names no install-only module), and a header-less
    module whose newest recorded class reads a code file is linked to it, so it is no rule; one with no record still is."""

    def write_repo(self, files):
        for rel, body in files.items():
            os.makedirs(os.path.dirname(os.path.join(self.repo, rel)), exist_ok=True)
            with open(os.path.join(self.repo, rel), "w") as f:
                f.write(body)
        for args in (["add", "-A"], ["-c", "user.email=t@t", "-c", "user.name=t", "commit", "-qm", "seed"]):
            subprocess.run(["git", "-C", self.repo, *args], check=True, capture_output=True)

    def test_a_fake_repo_names_no_install_only_rule_and_a_recorded_read_is_no_rule(self):
        import hashlib
        from unittest import mock
        from sampo import cli
        self.fm("init")
        self.write_repo({"src/mine.py": "N = 1\n",
                         "plugin/tests/test_recorded.py": "N = 1\n",
                         "plugin/tests/test_unrecorded.py": "N = 1\n"})
        common = subprocess.run(["git", "-C", self.repo, "rev-parse", "--path-format=absolute", "--git-common-dir"],
                                check=True, capture_output=True, text=True).stdout.strip()
        cache_dir = os.path.join(self.tmp, "xdg", "sampo", "run-cache")
        os.makedirs(cache_dir)
        key = hashlib.sha1(os.fsencode(os.path.realpath(common))).hexdigest()[:16]
        with open(os.path.join(cache_dir, key + ".json"), "w") as f:  # run.py's layout 1: one JSON object
            json.dump({"paths": ["src/mine.py"], "classes": {"test_recorded.Check": [["d", [], [0]]]}}, f)
        m = {"tests": {}}
        with mock.patch.dict(os.environ, {"XDG_CACHE_HOME": os.path.join(self.tmp, "xdg")}):
            got = cli.rule_test_names(self.repo, m)
        self.assertIn("test_unrecorded", got, got)
        self.assertNotIn("test_recorded", got, got)
        self.assertNotIn("test_doctor", got, "an install-only module is no rule in a fake repo")


class AffectedOnlyRowsAreNoStop(AffectedFixture):
    """T-14043: a passing affected-only row does not end a gate's skip search; the last whole pass still lets it skip, while
    a change under its paths, or a failing affected row, runs it."""
    CMD = "python3 -m pytest -q src/other.py"

    def history(self, *runs):  # (rows, tree) pairs, newest first: each one a gate-history entry
        from unittest import mock
        import datetime
        now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        entries = [{"ts": now, "data": {"env": "E", "tree": tree, "results": rows}} for rows, tree in runs]
        return mock.patch.object(c, "env_id", return_value="E"), mock.patch.object(c, "gate_history", return_value=entries)

    def test_a_skip_reads_past_a_passing_affected_row_to_the_whole_pass(self):
        from sampo import cli
        base = c._git(self.repo, "rev-parse", "HEAD").strip()
        self.commit(self.repo, {"tests/test_new.py": "N = 1\n"}, "a test change outside the gate's paths")
        tree = c._git(self.repo, "rev-parse", "HEAD").strip()
        now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        whole = {"cmd": self.CMD, "exit": 0, "since": now, "tree": base}
        part = {"cmd": self.CMD, "exit": 0, "since": now, "tree": tree, "affected": []}
        env, hist = self.history(([part], tree), ([whole], base))
        with env, hist:
            why = cli._paths_unchanged(self.p, self.CMD, ("src/other.py",), tree)
        self.assertTrue(why and why[0].startswith("skipped: nothing under src/other.py changed"), why)
        self.assertEqual(why[2], base, "the diff is taken from the whole pass, not the affected row")

    def test_a_change_under_the_paths_since_the_whole_pass_still_runs_the_gate(self):
        from sampo import cli
        base = c._git(self.repo, "rev-parse", "HEAD").strip()
        self.commit(self.repo, {"src/other.py": "N = 3\n"}, "a change under the gate's paths")
        tree = c._git(self.repo, "rev-parse", "HEAD").strip()
        now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        whole = {"cmd": self.CMD, "exit": 0, "since": now, "tree": base}
        part = {"cmd": self.CMD, "exit": 0, "since": now, "tree": tree, "affected": []}
        env, hist = self.history(([part], tree), ([whole], base))
        with env, hist:
            self.assertIsNone(cli._paths_unchanged(self.p, self.CMD, ("src/other.py",), tree))

    def test_a_failing_affected_row_still_runs_the_gate(self):
        from sampo import cli
        base = c._git(self.repo, "rev-parse", "HEAD").strip()
        self.commit(self.repo, {"tests/test_new.py": "N = 1\n"}, "a test change outside the gate's paths")
        tree = c._git(self.repo, "rev-parse", "HEAD").strip()
        now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        whole = {"cmd": self.CMD, "exit": 0, "since": now, "tree": base}
        part = {"cmd": self.CMD, "exit": 1, "since": now, "tree": tree, "affected": []}
        env, hist = self.history(([part], tree), ([whole], base))
        with env, hist:
            self.assertIsNone(cli._paths_unchanged(self.p, self.CMD, ("src/other.py",), tree))


class PartialAmong(AffectedFixture):
    """T-14086: a partly held probe runs only the linked test files that do not hold; affected(among=) keeps just those."""

    def test_among_keeps_only_the_named_test_files_of_the_linked_set(self):
        from sampo import cli
        with open(os.path.join(self.repo, "src", "other.py"), "w") as f:
            f.write("N = 2\n")
        _, tests, _ = cli.affected(self.p)
        self.assertEqual(sorted(tests), ["tests/test_moved.py", "tests/test_old.py"])
        cmd, rest, _ = cli.affected(self.p, among={"tests/test_moved.py"})
        self.assertEqual(rest, ["tests/test_moved.py"], "the held class does not run")
        self.assertIn("test_moved.py", cmd)
        self.assertNotIn("test_old.py", cmd)


class BuilderHubLock(AffectedFixture):
    """T-3939: a builder's bounded lock on a hub file runs at most LOCK_MODULES of the test modules linked to it, plus the
    changed test files, never a module that links another file; the train's dependent call still runs every linked module.
    This pins what holds today. A builder's own check on a hub edit, with no lock, still runs whole modules: narrowing it
    to the classes that reach the change is the open part of T-3939."""

    def test_a_hub_lock_runs_at_most_its_module_cap(self):
        from sampo import cli
        readers = {f"tests/test_hub_{i}.py": "# map-links: src/hub.py\nN = 1\n" for i in range(15)}
        self.commit(self.repo, {"src/hub.py": "N = 1\n", **readers}, "a hub and fifteen readers")
        with open(os.path.join(self.repo, "src", "hub.py"), "w") as f:
            f.write("N = 2\n")
        lock, dependents = {}, {}
        _, tests, changed = cli.affected(self.p, only=["src/hub.py"], lock=lock)
        self.assertIn("src/hub.py", changed)
        self.assertEqual(lock.get("linked"), 15, lock)
        self.assertLessEqual(len(tests), cli.LOCK_MODULES, tests)
        self.assertTrue(tests and set(tests) <= set(readers), tests)
        self.assertNotIn("tests/test_old.py", tests)
        _, whole, _ = cli.affected(self.p, only=["src/hub.py"], dependent=dependents)
        self.assertEqual(set(readers) - set(whole), set(), "the cap is the lock's alone")
        self.assertFalse(dependents["skipped"], "the map was read")


class AffectedMapRules(AffectedFixture):
    """T-10682: a trusted [[map]] rule's tests join the affected run. They obey `among` (the tests no passing gate
    covered) and the bounded lock's cap, as the linked tests do."""

    def _map(self, body):
        from sampo import automations as au
        os.makedirs(os.path.join(self.repo, ".sampo"), exist_ok=True)
        with open(os.path.join(self.repo, au.PATH_REL), "w") as f:
            f.write(body)
        au.trust(self.repo, au._text(self.repo))

    def _touch(self, rel):
        os.makedirs(os.path.dirname(os.path.join(self.repo, rel)), exist_ok=True)
        with open(os.path.join(self.repo, rel), "w") as f:
            f.write("N = 1\n")

    def test_a_mapped_test_outside_among_is_not_run_again(self):
        from sampo import cli
        self._touch("tests/test_extra.py")
        self._map('[[map]]\nglob = "src/*.py"\ntests = ["tests/test_extra.py"]\n')
        with open(os.path.join(self.repo, "src/mine.py"), "w") as f:
            f.write("N = 2\n")
        _, tests, _ = cli.affected(self.p)
        self.assertIn("tests/test_extra.py", tests)
        _, tests, _ = cli.affected(self.p, among={"tests/test_mine.py"})
        self.assertNotIn("tests/test_extra.py", tests, "among is the set a gate left to run: a mapped test it ran is not re-run")

    def test_the_bounded_lock_keeps_its_cap_with_mapped_tests(self):
        from sampo import cli
        names = [f"tests/test_extra{i:02d}.py" for i in range(cli.LOCK_MODULES + 3)]
        for rel in names:
            self._touch(rel)
        self._map('[[map]]\nglob = "src/*.py"\ntests = [' + ", ".join(f'"{n}"' for n in names) + ']\n')
        with open(os.path.join(self.repo, "src/mine.py"), "w") as f:
            f.write("N = 2\n")
        lock = {}
        _, tests, _ = cli.affected(self.p, lock=lock)
        self.assertLessEqual(len(tests), cli.LOCK_MODULES, tests)


class AffectedGuardHookTests(ForemanTestCase):
    """T-6942: LazyPatterns (test_core) and HotPathImports (test_bench_hooks) guard the hook path, so a lane that touches
    fmguard.py or hooks.py runs them; before, only a trunk run caught a compiled-at-import pattern or a signal import."""
    commit = AffectedLaneBase.commit

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.fm("check", "affected", "python3 -m pytest -q {tests}")
        # the two guards link a parked file, so they are no standing rule: only a hook-path edit pulls them in
        self.commit(self.repo, {"plugin/lib/fmguard.py": "N = 1\n", "plugin/lib/sampo/hooks.py": "N = 1\n",
                                "plugin/lib/sampo/other.py": "N = 1\n", "plugin/lib/sampo/parked.py": "N = 1\n",
                                "plugin/tests/test_core.py": "# map-links: plugin/lib/sampo/parked.py\nclass LazyPatterns:\n    pass\n",
                                "plugin/tests/test_bench_hooks.py": "# map-links: plugin/lib/sampo/parked.py\nclass HotPathImports:\n    pass\n",
                                "plugin/tests/test_other.py": "# map-links: plugin/lib/sampo/other.py\nN = 1\n"},
                    "seed")
        self.fm("task", "new", "edit", "--type", "FIX", "--tier", "S", "--ac", "a :: true", "--step", "s", "--focus")
        self.p = c.find_project(self.repo, create=False)

    def affected_after_editing(self, rel):
        from sampo import cli
        with open(os.path.join(self.repo, rel), "w") as f:
            f.write("N = 2\n")
        _, tests, _ = cli.affected(self.p)
        return tests

    def test_a_lane_that_touches_fmguard_runs_the_lazy_pattern_and_hot_path_guards(self):
        tests = self.affected_after_editing("plugin/lib/fmguard.py")
        self.assertIn("plugin/tests/test_core.py", tests)
        self.assertIn("plugin/tests/test_bench_hooks.py", tests)

    def test_a_lane_that_touches_hooks_runs_the_lazy_pattern_and_hot_path_guards(self):
        tests = self.affected_after_editing("plugin/lib/sampo/hooks.py")
        self.assertIn("plugin/tests/test_core.py", tests)
        self.assertIn("plugin/tests/test_bench_hooks.py", tests)

    def test_a_lane_that_touches_neither_does_not_pull_them_in(self):
        tests = self.affected_after_editing("plugin/lib/sampo/other.py")
        self.assertNotIn("plugin/tests/test_bench_hooks.py", tests)
