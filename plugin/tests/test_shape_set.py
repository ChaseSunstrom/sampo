"""T-10628: the gates before a train judge what the train judges. The train's repo-shape run (core.REPO_SHAPE) holds
test_run.ClosureReuse, whose sweep reads the library's source as text, so no import links a changed lib file to it and
`sampo check --affected` never picked it: a builder's new run_command caller passed every gate before the train and
failed the train (2026-12-03). The list is one place (core.REPO_SHAPE, core.repo_shape_cmd), the affected set adds the
sweep class for a change that may reach the library, a lane's clean run must have held the modules (not the old four
classes), and `sampo task new` writes the shape criterion into an M or L plan on a Sampo tree."""
# map-links: plugin/lib/sampo/train.py plugin/lib/sampo/cli.py plugin/lib/sampo/core.py plugin/lib/sampo/lanes.py
import glob
import os
import re
import subprocess
import unittest
from types import SimpleNamespace
from unittest import mock

from helpers import ForemanTestCase, PLUGIN, shape_modules

from sampo import cli
from sampo import core as c
from sampo import lanes as slanes
from sampo import train

SWEEP = "test_run.ClosureReuse"


class OneList(ForemanTestCase):
    def test_the_sweep_class_is_in_the_shape_list_and_one_function_builds_the_command(self):
        self.assertIn(SWEEP, c.REPO_SHAPE)
        self.assertIn(SWEEP, c.repo_shape_classes())
        self.assertEqual(c.repo_shape_cmd(), "python3 plugin/tests/run.py " + " ".join(c.repo_shape_modules()))
        self.assertEqual(c.repo_shape_cmd(["test_x", "test_y.Z"]), "python3 plugin/tests/run.py test_x test_y.Z")

    def test_run_command_names_the_list_every_caller_belongs_to(self):
        doc = c.run_command.__doc__
        self.assertIn("ClosureReuse", doc)
        self.assertIn("origin site", doc)

    def test_the_builders_cheap_run_holds_the_sweep_class(self):
        rules = " ".join(slanes.repo_rules().split())
        self.assertIn(SWEEP, rules)
        self.assertIn("python3 plugin/tests/run.py test_left_out test_docs", rules)

    def test_the_return_precheck_runs_the_sweep_class_too(self):
        # a lane's return judges its merge with trunk: a new run_command caller left out of ClosureReuse is red there
        for n in c.REPO_SWEEP:
            self.assertIn(n, slanes._RETURN_SHAPE)

    def test_no_source_file_types_the_shape_list_by_hand(self):
        lib = os.path.join(PLUGIN, "lib", "sampo")
        # the sweep (core.REPO_SWEEP) is what a subset hand-typed elsewhere left out; lanes._RETURN_SHAPE is a deliberate
        # cheap subset of the classes and stays typed, with the sweep read from core, so only the sweep is held to it
        names = list(c.REPO_SWEEP) + [n.replace(".", "::") for n in c.REPO_SWEEP]
        for path in sorted(glob.glob(os.path.join(lib, "*.py"))):
            if os.path.basename(path) == "core.py":
                continue
            with open(path, encoding="utf-8") as f:
                text = f.read()
            for n in names:
                self.assertFalse(n in text, f"{os.path.basename(path)} types the shape class {n}: read core.repo_shape_classes()")
            self.assertFalse(re.search(r"run\.py test_docs test_left_out test_rename", text),
                             f"{os.path.basename(path)} types the shape modules: build them with core.repo_shape_cmd()")


class InventoryClasses(ForemanTestCase):  # T-13859: a changed library file names each inventory class that scans it
    def test_a_changed_library_file_names_each_inventory_class_and_an_unrelated_file_none(self):
        self.assertEqual(c.inventory_classes(["plugin/lib/sampo/cli.py"]),
                         [n for n, g in c.REPO_INVENTORIES if "plugin/lib/*.py" in g])  # the hook-path ones name hooks only
        self.assertEqual(c.inventory_classes(["docs/readme.md", "plugin/tests/test_x.py"]), [])
        for name, _ in c.REPO_INVENTORIES:
            module, cls = name.split(".")
            with open(os.path.join(PLUGIN, "tests", module + ".py"), encoding="utf-8") as f:
                self.assertRegex(f.read(), rf"(?m)^class {cls}\b", name)

    # an *Inventory class that scans no library source, so no library change can break it: class -> why
    NOT_OF_THE_LIBRARY = {"ReuseInventory": "tests lanepilot's helper list on a scratch repo",
                          "HelperInventory": "tests quality's search for a helper on a scratch repo",
                          "Inventory": "test_no_prose: docs/NO_PROSE.md against the tree"}

    def unlisted(self, folder):
        found = set()
        for path in glob.glob(os.path.join(folder, "test_*.py")):
            with open(path, encoding="utf-8") as f:
                found |= {f"{os.path.basename(path)[:-3]}.{n}" for n in re.findall(r"(?m)^class (\w*Inventory)\(", f.read())
                          if n not in self.NOT_OF_THE_LIBRARY}
        return sorted(found - {n for n, _ in c.REPO_INVENTORIES})

    def test_the_list_of_inventories_is_checked_against_the_test_folder(self):  # T-13859: this list too went stale by hand
        self.assertEqual(self.unlisted(os.path.join(PLUGIN, "tests")), [],
                         "add it to core.REPO_INVENTORIES, or sampo check --affected never runs it before the train")
        with open(os.path.join(self.tmp, "test_new_thing.py"), "w", encoding="utf-8") as f:
            f.write("class NewThingInventory(unittest.TestCase):\n    pass\n")
        self.assertEqual(self.unlisted(self.tmp), ["test_new_thing.NewThingInventory"], "a missing one is named")

    # T-8665: a class that walks the library and is no entry of the list, with why
    LEFT_TO_THE_TRAIN = {"test_claude_gate.ClaudeGate": "26 CPU s", "test_rules_index.PathRules": "23 CPU s",
                         "test_ship_waits_for_ship.Liveness": "19 CPU s",
                         "test_resilience.Prune": "it lists the folder before and after its own run"}
    WALK = re.compile(r"""\b(?:walk|i?glob|listdir|scandir|rglob)\([^\n]*(?:\bLIB\b|PLUGIN, "lib")|\blib_trees\(""")

    def library_walkers(self, folder):
        """{module.Class} of the test classes that walk the library, themselves or through a function of their module."""
        import ast
        out = set()
        for path in sorted(glob.glob(os.path.join(folder, "test_*.py"))):
            with open(path, encoding="utf-8") as f:
                text = f.read()
            lines = {text.count("\n", 0, m.start()) + 1 for m in self.WALK.finditer(text)}
            if not lines:
                continue
            body = ast.parse(text).body
            uses = {n: {x.id for x in ast.walk(n) if isinstance(x, ast.Name)} for n in body
                    if isinstance(n, (ast.FunctionDef, ast.ClassDef))}
            walks = {n for n in uses if any(n.lineno <= i <= n.end_lineno for i in lines)}
            while more := {n for n, names in uses.items() if n not in walks
                           and names & {w.name for w in walks if isinstance(w, ast.FunctionDef)}}:
                walks |= more
            out |= {f"{os.path.basename(path)[:-3]}.{n.name}" for n in walks if isinstance(n, ast.ClassDef)}
        return out

    def unregistered(self, folder):
        known = {n for n, _ in c.REPO_INVENTORIES} | set(c.repo_shape_classes()) | set(self.LEFT_TO_THE_TRAIN)
        gates = {*c.repo_shape_modules(), *train.live_scan_modules()}  # their whole modules run in a gate
        return sorted(n for n in self.library_walkers(folder) - known if n.partition(".")[0] not in gates)

    def test_a_class_that_walks_the_library_is_in_the_list_a_lane_runs(self):  # T-8665
        self.assertEqual(self.unregistered(os.path.join(PLUGIN, "tests")), [],
                         "add it to core.REPO_INVENTORIES, or a lane that breaks it learns so from the train")
        with open(os.path.join(self.tmp, "test_new_thing.py"), "w", encoding="utf-8") as f:
            f.write("import os\n\n\ndef files():\n    return list(os.walk(@))\n\n\ndef again():\n    return files()\n\n\n"
                    "class Direct:\n    def test_a(self):\n        os.listdir(os.path.join(@, 'x'))\n\n\n"
                    "class Through:\n    def test_a(self):\n        again()\n\n\nclass Other:\n    pass\n".replace("@", "LIB"))
        self.assertEqual(self.unregistered(self.tmp), ["test_new_thing.Direct", "test_new_thing.Through"])

    def test_the_shard_and_budget_classes_run_for_the_files_that_break_them(self):  # T-13859: named by its request
        for path, cls in (("docs/map/files.md", "test_docs.MapShards"), ("plugin/lib/sampo/new_module.py", "test_docs.MapShards"),
                          ("plugin/lib/sampo/hooks.py", "test_cost.SessionStartAddonsInBudget"),
                          ("plugin/lib/sampo/core.py", "test_next.NextBudget")):
            self.assertIn(cls, c.inventory_classes([path]), path)

    def test_a_hook_path_change_names_the_hot_path_classes_and_a_docs_change_names_neither(self):  # T-8354
        hot = ["test_bench_hooks.HotPathImports", "test_core.LazyPatterns"]
        self.assertTrue(set(hot) <= set(c.inventory_classes(["plugin/lib/sampo/hooks.py"])))
        self.assertFalse(set(hot) & set(c.inventory_classes(["docs/readme.md"])))


class HeldShape(ForemanTestCase):
    def test_a_run_that_held_only_the_old_four_classes_does_not_hold_the_shape(self):
        old = ("test_docs.PluginFiles", "test_left_out.LeftOut", "test_rename_aliases.RenameAliases", "test_run.EnvClassified")
        line = "`python3 plugin/tests/run.py " + " ".join(old) + "` → 4 passed"
        self.assertFalse(train._held_shape(line))

    def test_the_modules_run_holds_it_and_a_narrowed_one_does_not(self):
        mods = c.repo_shape_cmd()
        self.assertTrue(train._held_shape(f"`{mods}` → 6 passed"))
        self.assertTrue(train._held_shape(f"`python3 plugin/tests/run.py test_x {' '.join(c.repo_shape_modules())}` → ok"))
        self.assertFalse(train._held_shape(f"`{mods} -k Nothing` → ok"), "a -k run held a part of the modules")
        self.assertFalse(train._held_shape("`python3 plugin/tests/run.py test_docs test_left_out` → ok"))
        self.assertFalse(train._held_shape(f"`{c.repo_shape_cmd(c.repo_shape_classes())}` → ok"),
                         "classes name a part of a module: only the whole module holds the shape")


class AffectedSweep(ForemanTestCase):
    def tree(self, sampo=True, sweep_file=True):
        self.fm("init")
        self.fm("check", "affected", "python3 plugin/tests/run.py {names}")
        files = {"plugin/lib/sampo/zz.py": "N = 1\n", "docs/map/a.md": "a\n", "CHANGELOG.md": "x\n", "README.md": "r\n"}
        if sampo:
            files["plugin/tests/run.py"] = ""
            if sweep_file:  # T-10996: a header-less module here is a standing rule, so `whole` would drop the sweep class
                files["plugin/tests/test_run.py"] = "# map-links: plugin/lib/sampo/sweep_later.py\n"
        for rel, body in files.items():
            os.makedirs(os.path.dirname(os.path.join(self.repo, rel)), exist_ok=True)
            with open(os.path.join(self.repo, rel), "w") as f:
                f.write(body)
        for args in (["add", "-A"], ["-c", "user.email=t@t", "-c", "user.name=t", "commit", "-qm", "seed"]):
            subprocess.run(["git", "-C", self.repo, *args], check=True)
        self.fm("task", "new", "note it", "--type", "FIX", "--tier", "S", "--ac", "a :: true", "--step", "s", "--focus")
        return c.find_project(self.repo, create=False)

    def affected(self, p, files):
        from sampo import cli
        for rel in files:
            with open(os.path.join(self.repo, rel), "a") as f:
                f.write("# edit\n")
        return cli.affected(p, only=list(files))

    def test_a_changed_library_file_selects_the_sweep_class(self):
        p = self.tree()
        cmd, tests, _ = self.affected(p, ["plugin/lib/sampo/zz.py"])
        self.assertIsNotNone(cmd)
        self.assertIn(SWEEP, cmd)
        self.assertIn("plugin/tests/test_run.py", tests)

    def test_model_proposal_must_reach_more_than_the_repository_sweep(self):
        import time
        from unittest import mock
        p = self.tree()
        path = "plugin/lib/sampo/zz.py"

        def git(*args):
            return subprocess.check_output(["git", "-C", self.repo, *args], text=True).strip()

        before = git("rev-parse", "HEAD")
        with open(os.path.join(self.repo, path), "a") as f:
            f.write("N = 2\n")
        git("-c", "user.email=t@t", "-c", "user.name=t", "commit", "-qam", "lane")
        tip = git("rev-parse", "HEAD")

        def prove():
            return train._model_tests(p, self.repo, before, tip, [path], time.monotonic() + 60)

        with mock.patch.object(train, "cpu_env", return_value={}), mock.patch.object(c, "wait_for_load"), \
                mock.patch.object(c, "run_command", return_value=(0, "Ran 2 tests in 0.1s\nOK")) as run:
            self.assertFalse(prove())
            run.assert_not_called()
            with open(os.path.join(self.repo, "plugin/tests/test_check.py"), "w") as f:
                f.write("# map-links: " + path + "\n")
            git("add", "plugin/tests/test_check.py")
            git("-c", "user.email=t@t", "-c", "user.name=t", "commit", "-qm", "linked check")
            self.assertTrue(prove())
            names = run.call_args.args[1].split()
            self.assertIn(SWEEP, names)
            self.assertNotIn("test_run", names)
            self.assertIn("test_check", names)

    def test_a_docs_only_change_does_not(self):
        p = self.tree()
        cmd, _, _ = self.affected(p, ["docs/map/a.md", "CHANGELOG.md"])
        self.assertTrue(cmd is None or SWEEP not in cmd, cmd)

    def test_a_runner_tree_without_the_sweep_module_names_no_class_of_it(self):
        p = self.tree(sweep_file=False)
        cmd, _, _ = self.affected(p, ["plugin/lib/sampo/zz.py"])
        self.assertTrue(cmd is None or SWEEP not in cmd, cmd)

    def test_a_tree_without_the_runner_adds_nothing(self):
        p = self.tree(sampo=False)
        cmd, _, _ = self.affected(p, ["plugin/lib/sampo/zz.py"])
        self.assertTrue(cmd is None or SWEEP not in cmd, cmd)


class TaskNewShapeCriterion(ForemanTestCase):
    def new(self, tier, *acs, sampo=True):
        self.fm("init")
        if sampo:
            os.makedirs(os.path.join(self.repo, "plugin", "tests"), exist_ok=True)
            with open(os.path.join(self.repo, "plugin", "tests", "run.py"), "w") as f:
                f.write("")
            shape_modules(self.repo)  # T-8612: a criterion that names the classes names tests the repo holds
            for args in (["add", "-A"], ["-c", "user.email=t@t", "-c", "user.name=t", "commit", "-qm", "seed"]):
                subprocess.run(["git", "-C", self.repo, *args], check=True)
        args = ["task", "new", "shape it", "--type", "FIX", "--tier", tier, "--step", "s"]
        for a in acs or ("a :: true",):
            args += ["--ac", a]
        self.fm(*args)
        p = c.find_project(self.repo, create=False)
        b = c.load_briefs(p)[-1]
        return [v for _, v in b.verify_cmds() if v]

    def test_tier_m_gets_the_shape_criterion_from_the_one_list(self):
        self.assertIn(c.repo_shape_cmd(c.repo_shape_classes()), self.new("M"))

    def test_tier_l_gets_it_too(self):
        self.assertIn(c.repo_shape_cmd(c.repo_shape_classes()), self.new("L"))

    def test_tier_s_gets_none(self):
        self.assertNotIn(c.repo_shape_cmd(c.repo_shape_classes()), self.new("S"))

    def test_an_ac_that_already_runs_the_classes_gets_no_second(self):
        own = f"the shape holds :: {c.repo_shape_cmd(c.repo_shape_classes())}"
        cmds = self.new("M", own)
        self.assertEqual(cmds.count(c.repo_shape_cmd(c.repo_shape_classes())), 1)
        self.assertEqual(len(cmds), 1)

    def test_a_tree_without_the_runner_gets_none(self):
        self.assertNotIn(c.repo_shape_cmd(c.repo_shape_classes()), self.new("M", sampo=False))


class ReachedClose(unittest.TestCase):  # T-13860, T-13861: a reached module a close waives or defers needs a pass for its classes
    MOD = "plugin/tests/test_shape_set.py"
    REACHED = {MOD: ["test_shape_set::ClassA", "test_shape_set::ClassB"]}

    def require(self, recorded, defer=False):
        b = SimpleNamespace(id="T-0001", passed_here=lambda cmd, tree, world: True)
        p = SimpleNamespace(root="/nowhere", dir="/nowhere")
        with mock.patch.object(c, "worktree_id", return_value="tree"), mock.patch.object(c, "world", return_value=("w",)), \
                mock.patch.object(cli, "_recorded_checks", return_value=(recorded, {})), \
                mock.patch.object(cli, "_gates_cover", return_value=None), mock.patch.object(cli, "_residual", return_value=None):
            return cli._require_reached(p, b, self.REACHED, [self.MOD], {self.MOD}, defer=defer)

    def test_T13860_a_k_check_on_one_class_is_refused_naming_the_other_class(self):
        with self.assertRaises(c.PolicyError) as cm:
            self.require(["python3 plugin/tests/run.py test_shape_set.ClassA -k foo"])
        self.assertIn("ClassB", str(cm.exception))
        self.assertIn("ClassA", str(cm.exception), "a -k run of ClassA ran only some of its tests: it is still owed")

    def test_T13860_a_bare_module_under_a_k_filter_covers_no_class(self):
        with self.assertRaises(c.PolicyError) as cm:
            self.require(["python3 plugin/tests/run.py test_shape_set -k foo"])
        self.assertIn("ClassA", str(cm.exception))
        self.assertIn("ClassB", str(cm.exception))

    def test_T13860_a_whole_module_pass_lets_the_close_finish(self):
        self.assertEqual(self.require(["python3 plugin/tests/run.py test_shape_set.ClassA -k foo",
                                       "python3 plugin/tests/run.py test_shape_set"]), [])

    def test_T13861_a_deferred_close_records_the_unrun_classes_instead_of_refusing(self):
        self.assertEqual(self.require([], defer=True), ["test_shape_set::ClassA", "test_shape_set::ClassB"])
