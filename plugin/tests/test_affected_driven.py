# map-links: plugin/lib/sampo/map.py plugin/lib/sampo/cli.py
"""T-13506: a change runs the test modules that import it at any depth, not only the ones the map names. A test that
imports a changed module inside its method (test_lane_land's HandCloseSelfUnits imports handclose there) or at the top
(test_triggers imports eco) was left out of the affected set, and the trunk went red. A hub module's importers run when
they name a changed symbol, so a change to train.py does not run every test that imports it."""
import os
import subprocess

from helpers import ForemanTestCase

from sampo import map as smap

LAZY = "plugin/tests/test_lazy_import.py"
TOP = "plugin/tests/test_top_import.py"
PLAIN = "plugin/tests/test_plain.py"
HANDCLOSE = "plugin/lib/sampo/handclose.py"
ECO = "plugin/lib/sampo/eco.py"
HUB = "plugin/lib/sampo/hub.py"
# T-13506 replay: the commits whose trunk reds this widening answers, each with the module of a class it broke
REPLAY = {
    "3c8c3f067c": ("plugin/tests/test_lane_land.py", HANDCLOSE),  # Land, HandCloseSelfUnits: a lazy import in a method
    "ef8162fbd6": ("plugin/tests/test_triggers.py", ECO),  # TriggerTable, UnlimitedBudget: a top-level import
}


class ReadmeFiguresLinked(ForemanTestCase):  # T-13886: the committed README figures' test runs when the scene they draw changes
    def test_scene_py_selects_the_committed_figure_check(self):
        rel = "plugin/tests/test_readme_figures.py"
        with open(os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), rel),
                  encoding="utf-8") as f:
            m = {"tests": {rel: smap._marked_paths(f.read())}}
        self.assertIn(rel, smap.tests_for(m, ["plugin/lib/sampo/scene.py"]))


class DrivenByImport(ForemanTestCase):
    def top(self):
        top = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        return top

    def driven(self, changed, symbols, tests, root=None):
        root = root or self.tmp
        return smap.driven_by_import(root, changed, symbols, smap.import_index(root, tests))

    def put(self, rel, body):
        path = os.path.join(self.tmp, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w") as f:
            f.write(body)
        return rel

    def test_an_import_scoped_to_test_classes_keeps_all_readers_and_the_ordinary_fallback(self):
        from sampo import cli
        header = "# map-class-imports: handclose\n"
        body = ("import unittest\n"
                "class One(unittest.TestCase):\n"
                "    def test_x(self):\n"
                "        from sampo import handclose as hc\n"
                "        hc.run()\n"
                "class Two(unittest.TestCase):\n"
                "    def test_y(self):\n"
                "        self.assertIn('handclose.py', self.paths)\n"
                "class Other(unittest.TestCase):\n"
                "    def test_z(self): pass\n")

        def picked(text, paths=(HANDCLOSE,)):
            self.put(LAZY, text)
            return cli._scoped_import_classes(self.tmp, set(paths), {LAZY})

        self.assertEqual(picked(header + body), {LAZY: ["One", "Two"]})
        self.assertEqual(picked(header + body, (HANDCLOSE, "CHANGELOG.md")), {LAZY: ["One", "Two"]})
        self.assertEqual(picked(header + body, (HANDCLOSE, ECO)), {})
        self.assertEqual(picked(header + body, (ECO,)), {})
        borrow = "class Borrow(unittest.TestCase):\n    def test_other(self): One().test_x()\n"
        self.assertEqual(picked(header + body + borrow), {LAZY: ["Borrow", "One", "Two"]})
        self.assertEqual(picked(header + body + "external = One\n"), {})
        for case in (body, header + "from sampo import handclose\n" + body, header + body + "!!!",
                     header + body + "class Sub(One): pass\n", header + body + "def load_tests(): pass\n",
                     header + body + "def helper(): return 'handclose'\n",
                     header + body.replace("def test_x", "def fixture"),
                     header + body.replace("from sampo import handclose as hc", "pass")):
            with self.subTest(case=case[-60:]):
                self.assertEqual(picked(case), {})

    def test_the_fastmerge_import_follows_its_known_classes_in_the_large_suites(self):
        from sampo import cli
        root = self.top()
        lanes = "plugin/tests/test_lanes.py"
        train = "plugin/tests/test_train.py"
        got = cli._scoped_import_classes(root, {"plugin/lib/sampo/fastmerge.py"}, {lanes, train})
        self.assertEqual(got, {lanes: ["BatchMergeHold", "LeftoverReadableFactsListed", "QuickMergeShape"],
                               train: ["EveryPathToTrunkIsReviewed", "InsertionUnionLib", "RedUnionProofCache",
                                       "SecretGate"]})

    def test_local_import_only_narrows_on_a_capable_runner_without_an_independent_edge(self):
        from sampo import cli, core
        self.fm("init")
        self.fm("check", "affected", "python3 plugin/tests/run.py {names}")
        files = {HANDCLOSE: "def close(): pass\n", ECO: "def select(): pass\n",
                 "plugin/tests/run.py": "CLASS_IDS = True\n",
                 LAZY: ("# map-class-imports: handclose\n# map-links: plugin/lib/sampo/eco.py\n"
                        "import unittest\nclass Driver(unittest.TestCase):\n"
                        "    def test_close(self):\n        from sampo import handclose\n        handclose.close()\n"
                        "class Other(unittest.TestCase):\n    def test_beta(self): pass\n")}
        for rel, body in files.items():
            path = os.path.join(self.repo, rel)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8") as f:
                f.write(body)
        for args in (["add", "-A"], ["-c", "user.email=t@t", "-c", "user.name=t", "commit", "-qm", "seed"]):
            subprocess.run(["git", "-C", self.repo, *args], capture_output=True, check=True)
        p = core.find_project(self.repo, create=False)

        def select(*files, **kwargs):
            command, tests, _ = cli.affected(p, since="HEAD", only=files, **kwargs)
            self.assertIn(LAZY, tests)
            return command.split()

        self.assertIn("test_lazy_import::Driver", select(HANDCLOSE))
        self.assertIn("test_lazy_import", select(HANDCLOSE, also=[LAZY]))
        self.assertIn("test_lazy_import", select(HANDCLOSE, ECO))
        self.assertIn("test_lazy_import", select(HANDCLOSE, LAZY))
        with open(os.path.join(self.repo, "plugin/tests/run.py"), "w", encoding="utf-8") as runner:
            runner.write("# no class support\n")
        self.assertIn("test_lazy_import", select(HANDCLOSE))

    def test_a_test_that_imports_a_changed_module_inside_a_method_is_picked(self):
        self.put(HANDCLOSE, "def _fill():\n    return 1\n")
        self.put(LAZY, "import unittest\n\n\nclass T(unittest.TestCase):\n    def test_x(self):\n"
                       "        from sampo import handclose\n        handclose._fill()\n")
        self.put(PLAIN, "import unittest\n\n\nclass T(unittest.TestCase):\n    def test_x(self):\n        pass\n")
        got = self.driven([HANDCLOSE], {HANDCLOSE: {"_fill"}}, [LAZY, PLAIN])
        self.assertEqual(got, [LAZY])

    def test_a_test_that_imports_the_module_at_the_top_is_picked_by_its_module(self):
        self.put(ECO, "def capture_once():\n    return 1\n")
        self.put(TOP, "from sampo import eco\n\n\ndef test_x():\n    eco.capture_once()\n")
        got = self.driven([ECO], {ECO: {"capture_once"}}, [TOP, PLAIN])
        self.assertEqual(got, [TOP])

    def test_a_module_with_few_importers_runs_all_of_them_whatever_they_name(self):
        self.put(HUB, "def big():\n    return 1\n")
        few = [f"plugin/tests/test_few_{i}.py" for i in range(3)]
        for rel in few:
            self.put(rel, "from sampo import hub\n\n\ndef test_x():\n    pass\n")
        self.assertEqual(self.driven([HUB], {HUB: {"big"}}, few), few)

    def test_a_hub_runs_only_the_importers_that_name_a_changed_symbol(self):
        self.put(HUB, "def big():\n    return 1\n\n\ndef small():\n    return 2\n")
        many = [f"plugin/tests/test_hub_{i:02d}.py" for i in range(smap.IMPORT_ALL + 3)]
        for rel in many:
            self.put(rel, "from sampo import hub\n\n\ndef test_x():\n    pass\n")
        self.put(many[0], "from sampo import hub\n\n\ndef test_x():\n    hub.big()\n")
        self.assertEqual(self.driven([HUB], {HUB: {"big"}}, many), [many[0]])

    def test_a_change_whose_importers_still_exceed_the_cap_runs_the_first_cap_and_counts_the_rest(self):
        """cli.py's 209 importers narrow by its 30 changed names to ~200 modules (generic names match most texts): past
        DRIVEN_CAP the change runs the DRIVEN_CAP that call them most (by path when even) and reports how many it left out (T-13506)."""
        self.put(HUB, "def big():\n    return 1\n")
        many = [f"plugin/tests/test_cap_{i:02d}.py" for i in range(smap.DRIVEN_CAP + 3)]
        for rel in many:
            self.put(rel, "from sampo import hub\n\n\ndef test_x():\n    hub.big()\n")
        left = {}
        got = smap.driven_by_import(self.tmp, [HUB], {HUB: {"big"}}, smap.import_index(self.tmp, many), left)
        self.assertEqual(got, sorted(many)[:smap.DRIVEN_CAP])
        self.assertEqual(left, {HUB: 3})
        # the test that calls the changed function most is never the one the cap cuts, whatever its name
        self.put(many[-1], "from sampo import hub\n\n\ndef test_x():\n    hub.big()\n    hub.big()\n")
        self.assertIn(many[-1], smap.driven_by_import(self.tmp, [HUB], {HUB: {"big"}}, smap.import_index(self.tmp, many)))

    def test_the_why_report_prints_the_import_picks_the_cap_left_out(self):  # T-13506: the count shows in the report
        from sampo import cli
        line = cli._import_cap_line({HUB: 3})
        self.assertIn(f"the {smap.DRIVEN_CAP} that call the changed functions most", line)
        self.assertIn(f"{HUB} (3 left out)", line)
        self.assertIsNone(cli._import_cap_line({}))

    def test_a_hub_whose_changed_names_cannot_be_told_adds_none_of_its_importers(self):
        """The cost bound: cli.py, core.py and train.py change at module level, their names can't be told, and every
        importer of them is a test (671 modules for one commit). Such a hub adds none; its other edges stand."""
        self.put(HUB, "def big():\n    return 1\n")
        many = [f"plugin/tests/test_hub_{i:02d}.py" for i in range(smap.IMPORT_ALL + 3)]
        for rel in many:
            self.put(rel, "from sampo import hub\n\n\ndef test_x():\n    pass\n")
        self.assertEqual(self.driven([HUB], {HUB: None}, many), [])

    def test_a_module_with_unknown_names_and_few_importers_still_runs_them(self):
        self.put(HUB, "def big():\n    return 1\n")
        few = [f"plugin/tests/test_few_{i}.py" for i in range(2)]
        for rel in few:
            self.put(rel, "from sampo import hub\n\n\ndef test_x():\n    pass\n")
        self.assertEqual(self.driven([HUB], {HUB: None}, few), few)

    def test_inline_notes_do_not_hide_modules_or_create_imports(self):
        text = "from sampo import handclose  # noqa: E402, eco\n"
        self.put(LAZY, text)
        self.assertEqual(smap._sampo_imports(text), {"handclose"})
        self.assertEqual(self.driven([HANDCLOSE], {}, [LAZY]), [LAZY])

    def test_wrapped_imports_keep_aliases_comments_and_following_statements_separate(self):
        text = ("def work():\n    from sampo import (\n        handclose as hc,  # eco\n"
                "        hub,\n    )\n    from sampo import eco, \\\n        cli as client\n"
                "    import sampo.bus as bus, sampo.ledger\n    from sampo.core import log_event\n")
        self.assertEqual(smap._sampo_imports(text), {"handclose", "hub", "eco", "cli", "bus", "ledger", "core"})

    def test_a_string_or_comment_naming_the_module_is_no_import(self):
        self.put(HANDCLOSE, "def _fill():\n    return 1\n")
        self.put(PLAIN, "# from sampo import handclose\nX = 'from sampo import handclose'\n")
        self.assertEqual(self.driven([HANDCLOSE], {HANDCLOSE: {"_fill"}}, [PLAIN]), [])

    def test_replay_the_commits_whose_trunk_reds_it_answers(self):
        """Each of the commits' changed modules selects the test module that imports it and was red: read from the
        clone's history (skipped where the clone lacks the commit)."""
        top = self.top()
        for sha, (test, source) in REPLAY.items():
            if subprocess.run(["git", "-C", top, "cat-file", "-e", sha + "^{commit}"], capture_output=True).returncode:
                self.skipTest(f"commit {sha} isn't in this clone")
            files = subprocess.run(["git", "-C", top, "diff", "--name-only", "--no-renames", sha + "^1", sha],
                                   capture_output=True, text=True, check=True).stdout.split()
            changed = [f for f in files if f.startswith("plugin/lib/sampo/") and f.endswith(".py")]
            self.assertIn(source, changed, sha)
            tests = subprocess.run(["git", "-C", top, "ls-files", "plugin/tests"], capture_output=True, text=True,
                                   check=True).stdout.split()
            tests = [t for t in tests if t.endswith(".py") and os.path.basename(t).startswith("test_")]
            symbols = smap.changed_symbols(top, sha + "^1", sha, changed)
            got = self.driven(changed, symbols, tests, root=top)
            self.assertIn(test, got, f"{sha} broke {test} and the set must run it")
