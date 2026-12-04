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

from helpers import ForemanTestCase, PLUGIN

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
            if sweep_file:
                files["plugin/tests/test_run.py"] = ""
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
