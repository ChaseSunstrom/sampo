"""T-10648: a test that names a plugin/ path as a string constant reads that file as text. Import-following never selects
it (close_one_view.Guard, rename_scan.PluginIds, Unreadable, LeftOut: ~32 why-not-caught answers). graph._build adds a
`text` edge from each such test to the path, sampo graph blast lists them, and sampo check --affected picks them after
every other source, at most TEXT_REACH_CAP per diff, with a why line."""
import json
import os
import subprocess

from helpers import ForemanTestCase

from sampo import core as c

GUARD = "plugin/lib/sampo/guard.py"
OTHER = "plugin/lib/sampo/other.py"
# T-10996: a fixture module declares its scope (a header naming a path the tree lacks), so it is no whole-repo rule test
DECLARED = "# map-links: plugin/lib/sampo/declared.py\n"
NAMES = lambda *paths: DECLARED + "PATHS = %r\n" % (list(paths),)  # noqa: E731  a test whose string constants name these paths


class Fixture(ForemanTestCase):
    FILES = {".gitignore": ".venv/\n", GUARD: "N = 1\n", OTHER: "N = 1\n", "plugin/lib/sampo/third.py": "N = 1\n",
             "plugin/tests/test_reader.py": NAMES(GUARD),
             "plugin/tests/test_unrelated.py": NAMES(OTHER),
             "plugin/tests/test_prose.py": f'{DECLARED}"""Reads {GUARD} in prose."""\n# and {GUARD} in a comment\nN = 1\n',
             "plugin/tests/test_missing.py": NAMES("plugin/lib/sampo/gone.py", "plugin/lib/guard.py")}

    def put(self, files):
        for rel, body in files.items():
            os.makedirs(os.path.dirname(os.path.join(self.repo, rel)) or self.repo, exist_ok=True)
            with open(os.path.join(self.repo, rel), "w") as f:
                f.write(body)

    def commit(self, msg="seed"):
        for args in (["add", "-A"], ["-c", "user.email=t@t", "-c", "user.name=t", "commit", "-qm", msg]):
            subprocess.run(["git", "-C", self.repo, *args], check=True, capture_output=True)

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.fm("check", "affected", "python3 -m pytest -q {tests}")
        self.put(self.FILES)
        self.commit()
        self.fm("task", "new", "edit", "--type", "FIX", "--tier", "S", "--ac", "a :: true", "--step", "s", "--focus")
        self.p = c.find_project(self.repo, create=False)

    def edit(self, rel):
        with open(os.path.join(self.repo, rel), "a") as f:
            f.write("N = 2\n")

    def affected(self, why=None):
        from sampo import cli
        return cli.affected(self.p, why=why)

    def edges(self):
        self.fm("graph", "build")
        import sqlite3
        con = sqlite3.connect(os.path.join(self.p.dir, "graph.sqlite"))
        try:
            return set(con.execute("SELECT src, dst FROM edges WHERE kind='text'").fetchall())
        finally:
            con.close()


class TextEdges(Fixture):
    def test_nested_documentation_and_actual_uses_need_only_one_walk(self):
        import ast
        from unittest import mock
        from sampo import cli
        text = ('"module"\nX = "read"\nclass Used:\n    "class"\n    def f(self):\n        "function"\n'
                '        return "read"\n    async def g(self):\n        "async"\n        return "module"\n')
        with mock.patch.object(ast, "walk", wraps=ast.walk) as walk:
            actual = cli._strings(text, docstrings=False)
        self.assertEqual(actual, ["read", "read", "module"])
        self.assertEqual(walk.call_count, 1)
        self.assertCountEqual(cli._strings(text), ["module", "read", "class", "function", "read", "async", "module"])
        self.assertEqual(cli._strings("def broken(", docstrings=False), [])

    def test_a_test_gets_an_edge_to_each_plugin_path_its_string_constants_name(self):
        got = self.edges()
        self.assertIn(("plugin/tests/test_reader.py", GUARD), got)
        self.assertIn(("plugin/tests/test_unrelated.py", OTHER), got)

    def test_prose_comments_and_paths_the_tree_lacks_are_no_edge(self):
        got = self.edges()
        self.assertFalse([e for e in got if e[0] == "plugin/tests/test_prose.py"], "a docstring and a comment are prose")
        self.assertFalse([e for e in got if e[0] == "plugin/tests/test_missing.py"], "only a path the tree has")
        self.assertNotIn(("plugin/tests/test_reader.py", OTHER), got)

    def test_a_path_inside_a_longer_string_is_named_and_a_test_file_is_never_the_target(self):
        self.put({"plugin/tests/test_cmd.py": f"CMD = 'python3 {GUARD} --flag plugin/tests/test_reader.py'\n"})
        self.commit("more")
        got = self.edges()
        self.assertIn(("plugin/tests/test_cmd.py", GUARD), got)
        self.assertFalse([e for e in got if e[1].startswith("plugin/tests/")])

    def test_blast_lists_the_text_readers_of_a_path_and_not_of_another(self):
        d = json.loads(self.fm("graph", "blast", GUARD, "--json").stdout)
        self.assertEqual(d["text_tests"], ["plugin/tests/test_reader.py"])
        line = [x for x in self.fm("graph", "blast", GUARD).stdout.splitlines() if "read it as text" in x][0]
        self.assertIn("plugin/tests/test_reader.py", line)
        self.assertNotIn("test_unrelated", line)
        d = json.loads(self.fm("graph", "blast", "plugin/lib/sampo/third.py", "--json").stdout)
        self.assertEqual(d["text_tests"], [])


class TextReachCap(Fixture):
    LIGHT = {f"plugin/tests/test_light_{i}.py": NAMES(GUARD) for i in range(3)}
    FAT = {f"plugin/tests/test_fat_{i}.py": NAMES(GUARD, OTHER, "plugin/lib/sampo/third.py") for i in range(5)}
    FILES = {**Fixture.FILES, **LIGHT, **FAT}

    def test_at_most_six_are_added_the_ones_naming_fewest_paths_first(self):
        self.fm("graph", "build")
        self.edit(GUARD)
        why = {}
        self.affected(why)
        picked = why["sources"]["text reach"]
        self.assertEqual(len(picked), 6)
        self.assertTrue(set(self.LIGHT) <= picked, "the specific readers come first")
        self.assertIn("plugin/tests/test_reader.py", picked)


class TextReach(Fixture):
    def test_a_test_reading_the_changed_path_is_selected_and_one_reading_another_is_not(self):
        self.fm("graph", "build")
        self.edit(GUARD)
        why = {}
        _, tests, _ = self.affected(why)
        self.assertIn("plugin/tests/test_reader.py", tests)
        self.assertNotIn("plugin/tests/test_unrelated.py", tests)
        self.assertNotIn("plugin/tests/test_prose.py", tests)
        self.assertEqual(why["sources"]["text reach"], {"plugin/tests/test_reader.py"})

    def test_an_unrelated_change_selects_no_text_reader(self):
        self.fm("graph", "build")
        self.edit("plugin/lib/sampo/third.py")
        _, tests, _ = self.affected()
        for t in ("reader", "unrelated", "prose", "missing"):
            self.assertNotIn(f"plugin/tests/test_{t}.py", tests)

    def test_the_why_view_prints_the_source(self):
        self.fm("graph", "build")
        self.edit(GUARD)
        out = self.fm("check", "--affected", "--why").stdout
        self.assertIn("text reach: 1 (1 only by it)", out)

    def test_a_test_another_source_picked_is_not_counted_as_text_reach(self):
        self.put({"plugin/tests/test_linked.py": f"# map-links: {GUARD}\n" + NAMES(GUARD)})
        self.commit("linked")
        self.fm("graph", "build")
        self.edit(GUARD)
        why = {}
        _, tests, _ = self.affected(why)
        self.assertIn("plugin/tests/test_linked.py", tests)
        self.assertNotIn("plugin/tests/test_linked.py", why["sources"]["text reach"])
        self.assertIn("plugin/tests/test_linked.py", why["sources"]["map link"])

    def test_no_graph_built_means_no_text_reach_and_no_failure(self):
        self.edit(GUARD)
        why = {}
        _, tests, _ = self.affected(why)
        self.assertNotIn("plugin/tests/test_reader.py", tests)
        self.assertFalse(why["sources"]["text reach"])

    def test_a_graph_built_before_the_text_edges_existed_is_no_source_until_rebuilt(self):
        import sqlite3
        self.fm("graph", "build")
        con = sqlite3.connect(os.path.join(self.p.dir, "graph.sqlite"))
        con.execute("DELETE FROM edges WHERE kind='text'")
        con.execute("UPDATE meta SET v=substr(v, 1, instr(v, ':text')-1) WHERE k='stamp'")
        con.commit()
        con.close()
        self.edit(GUARD)
        why = {}
        _, tests, _ = self.affected(why)
        self.assertNotIn("plugin/tests/test_reader.py", tests)

    def test_the_trains_budgeted_gate_takes_no_text_reach(self):
        from sampo import cli
        self.fm("graph", "build")
        self.edit(GUARD)
        dep = {}
        why = {}
        cli.affected(self.p, only=[GUARD], dependent=dep, why=why)
        self.assertFalse(why["sources"]["text reach"], "the train's gate has its own ranked time budget")
