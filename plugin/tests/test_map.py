"""fm map / fm impact (T-0044): a small, current map of the project for grounding, rebuilt only when HEAD moves."""
import json
import os
import subprocess

from helpers import ForemanTestCase

from sampo import core as c


class Map(ForemanTestCase):
    def setUp(self):
        super().setUp()
        files = {"src/parser.py": "def parse(): pass\n", "src/cli.py": "from src import parser\n",
                 "src/report.py": "x = 1\n", "tests/test_parser.py": "import src.parser\n",
                 "pyproject.toml": "[tool.pytest.ini_options]\n"}
        for rel, text in files.items():
            os.makedirs(os.path.join(self.repo, os.path.dirname(rel)), exist_ok=True)
            with open(os.path.join(self.repo, rel), "w") as f:
                f.write(text)
        self.commit("add")
        for i in range(3):
            with open(os.path.join(self.repo, "src/parser.py"), "a") as f:
                f.write(f"# change {i}\n")
            self.commit(f"parser {i}")
        self.fm("init")

    def commit(self, msg):
        for args in (["add", "-A"], ["-c", "user.email=t@t", "-c", "user.name=t", "commit", "-qm", msg]):
            subprocess.run(["git", "-C", self.repo, *args], check=True, capture_output=True)

    def test_the_map_names_gates_layout_hot_files_and_test_links(self):
        out = self.fm("map").stdout
        for needle in ("pytest", "src/ (3", "src/parser.py", "tests/test_parser.py → src/parser.py"):
            self.assertIn(needle, out)
        self.assertLessEqual(len(out), 1600)

    def test_impact_lists_likely_tests_and_dependents(self):
        out = self.fm("impact", "src/parser.py").stdout
        self.assertIn("tests/test_parser.py", out)
        self.assertIn("src/cli.py", out)
        self.assertNotIn("src/report.py", out)

    def test_a_test_naming_a_top_level_folder_runs_when_a_file_under_it_changes(self):
        # T-2086: test_design_lint lints all of site/, linked to nothing by name, so a site/genesis/genesis.css
        # change ran no linked test at close; a folder the test lives in (tests/) links nothing
        files = {"site/genesis/look.css": "a{}\n", "tests/test_lint.py": 'SITE = os.path.join(ROOT, "site")\n',
                 "tests/test_walk.py": 'for d in ("tests", "src"): pass\n'}
        for rel, text in files.items():
            os.makedirs(os.path.join(self.repo, os.path.dirname(rel)), exist_ok=True)
            with open(os.path.join(self.repo, rel), "w") as f:
                f.write(text)
        self.commit("lint")
        out = self.fm("impact", "site/genesis/look.css").stdout
        self.assertIn("tests/test_lint.py", out)
        self.assertNotIn("tests/test_walk.py", out)
        out = self.fm("impact", "tests/test_parser.py").stdout
        self.assertNotIn("tests/test_walk.py", out, "a test's own folder links nothing")
        self.assertIn("tests/test_walk.py", self.fm("impact", "src/report.py").stdout)

    def test_a_map_links_marker_links_a_test_to_the_files_it_names(self):
        # T-2838: test_core counts sandbox_env calls in louhi.py and long.py by reading their text; no name links them,
        # so a close that edited them never ran it. A '# map-links:' line names them by hand
        files = {"tests/test_count.py": "# map-links: src/report.py src/gone.py\nx = 1\n"}
        for rel, text in files.items():
            with open(os.path.join(self.repo, rel), "w") as f:
                f.write(text)
        self.commit("count")
        from sampo import map as smap
        m = smap.load(c.find_project(self.repo, create=False), rebuild=True)
        self.assertEqual(m["tests"].get("tests/test_count.py"), ["src/report.py"])  # src/gone.py is untracked: no link
        self.assertIn("tests/test_count.py", smap.tests_for(m, ["src/report.py"]))
        self.assertNotIn("tests/test_count.py", smap.tests_for(m, ["src/cli.py"]))

    def test_a_family_test_is_linked_by_the_built_map_to_the_module_that_heads_it(self):
        """T-4448 (T-6673 review): a smith.py change selects every test_smith_* module, through build() itself (not only
        the _family helper): a land's affected gate passed a smith.py merge while test_smith_cards was red."""
        files = {"src/smith.py": "x = 1\n", "tests/test_smith_cards.py": "y = 1\n", "tests/test_smith_hooks.py": "z = 1\n"}
        for rel, text in files.items():
            os.makedirs(os.path.join(self.repo, os.path.dirname(rel)), exist_ok=True)
            with open(os.path.join(self.repo, rel), "w") as f:
                f.write(text)
        self.commit("smith")
        from sampo import map as smap
        m = smap.load(c.find_project(self.repo, create=False), rebuild=True)
        picked = smap.tests_for(m, ["src/smith.py"])
        self.assertIn("tests/test_smith_cards.py", picked)
        self.assertIn("tests/test_smith_hooks.py", picked)
        self.assertNotIn("tests/test_smith_cards.py", smap.tests_for(m, ["src/report.py"]), "only the head's own change selects")

    def test_a_test_naming_a_mostly_non_code_folder_beside_its_own_runs_when_a_file_in_it_changes(self):
        # T-2267: here every folder sits under plugin/, so test_doctor naming "rules" linked nothing and a rules edit
        # ran no budget test at close; a mostly-code sibling (lib) still links by file name only
        files = {"plugin/rules/r.md": "x\n", "plugin/lib/fmx.py": "x = 1\n", "plugin/lib/fmy.py": "y = 1\n",
                 "plugin/tests/test_budget.py": 'R = os.path.join(PLUGIN, "rules")\nL = os.path.join(PLUGIN, "lib")\n'}
        for rel, text in files.items():
            os.makedirs(os.path.join(self.repo, os.path.dirname(rel)), exist_ok=True)
            with open(os.path.join(self.repo, rel), "w") as f:
                f.write(text)
        self.commit("budget")
        self.assertIn("plugin/tests/test_budget.py", self.fm("impact", "plugin/rules/r.md").stdout)
        self.assertNotIn("plugin/tests/test_budget.py", self.fm("impact", "plugin/lib/fmx.py").stdout)

    def test_the_map_is_rebuilt_only_when_head_moves(self):
        self.fm("map")
        path = os.path.join(c.find_project(self.repo).dir, "map.json")
        built = json.load(open(path))["head"]
        mtime = os.path.getmtime(path)
        self.fm("map")
        self.assertEqual(os.path.getmtime(path), mtime)
        subprocess.run(["git", "-C", self.repo, "-c", "user.email=t@t", "-c", "user.name=t", "commit", "-q",
                        "--allow-empty", "-m", "move"], check=True)
        self.fm("map")
        self.assertNotEqual(json.load(open(path))["head"], built)

    def test_files_fixed_again_and_again_are_hotspots_in_the_map_and_focus(self):
        for name, n in (("fixy.py", 3), ("calm.py", 1)):
            for i in range(n):
                with open(os.path.join(self.repo, name), "a") as f:
                    f.write(f"# {i}\n")
                self.commit(f"fix: {name} again {i}")
        for i in range(3):  # not fix commits: a fixture, and a 25-file sweep
            with open(os.path.join(self.repo, "calm.py"), "a") as f:
                f.write(f"# f{i}\n")
            self.commit("Add fixture")
        for i in range(3):
            for j in range(25):
                with open(os.path.join(self.repo, f"sweep{j}.py"), "a") as f:
                    f.write(f"# {i}\n")
            self.commit("fix: lint")
        with open(os.path.join(self.repo, "fixy.py"), "a") as f:
            f.write("# more\n")
        self.commit("fix: once more")
        self.assertEqual(list(json.loads(self.fm("map", "--json").stdout)["fixy"].items()), [("fixy.py", 4)])
        tid = json.loads(self.fm("task", "new", "Touch fixy", "--type", "FIX", "--tier", "S", "--scope", "fixy.py",
                                 "--ac", "ok", "--step", "do", "--json").stdout)["id"]
        self.assertIn("Hotspot: fixy.py", self.fm("focus", tid).stdout)

    def test_focus_names_the_likely_tests_for_the_scope(self):
        tid = json.loads(self.fm("task", "new", "Speed up parse", "--type", "PERF", "--tier", "S", "--scope",
                                 "src/parser.py", "--ac", "faster", "--step", "do", "--json").stdout)["id"]
        self.assertIn("tests/test_parser.py", self.fm("focus", tid).stdout)

    def test_odd_bytes_and_names_dont_break_the_map_or_focus(self):
        # final review: a Latin-1 Makefile crashed fm map (and so fm focus); spaced names were split apart
        with open(os.path.join(self.repo, "Makefile"), "wb") as f:
            f.write(b"# Jos\xe9\ntest:\n\tpytest\n")
        with open(os.path.join(self.repo, "src", "my parser.py"), "w") as f:
            f.write("x = 1\n")
        self.commit("odd")
        self.assertIn("make test", self.fm("map").stdout)
        with open(os.path.join(self.repo, "src", "my parser.py"), "a") as f:
            f.write("y = 2\n")
        self.fm("check", "affected", "echo {tests}")
        res = json.loads(self.fm("check", "--affected", "--json").stdout)
        self.assertIn("src/my parser.py", res["changed"])
