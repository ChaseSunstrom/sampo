"""fm map / fm impact (T-0044): a small, current map of the project for grounding, rebuilt only when HEAD moves."""
import json
import os
import subprocess
import tempfile
from unittest import mock

from helpers import ForemanTestCase

from sampo import core as c


class Map(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.enterContext(mock.patch.object(c, "_no_pytest", lambda env=None: False))  # T-8613: the pytest gate, on any machine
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

    def test_map_rebuilds_in_two_lanes_preserve_trunk_and_each_others_scope(self):
        from pathlib import Path
        from unittest import mock
        from sampo import map as smap
        p = c.find_project(self.repo)
        smap.load(p)
        main_path = Path(p.dir, "map.json")
        original = main_path.read_bytes()
        roots = []
        for name in ("a", "b"):
            lane = str(Path(self.tmp, name))
            subprocess.run(["git", "-C", self.repo, "worktree", "add", "-q", "-b", name, lane], check=True)
            Path(lane, "tests", f"test_{name}.py").write_text("# map-links: src/report.py\n")
            subprocess.run(["git", "-C", lane, "add", "tests"], check=True)
            subprocess.run(["git", "-C", lane, "commit", "-qm", name], check=True)
            sibling = c.find_project(lane)
            self.assertEqual(sibling.dir, p.dir)
            self.assertTrue(sibling.lane)
            smap.load(sibling)
            roots.append(sibling)
        self.assertEqual(main_path.read_bytes(), original)
        b = c.Brief({"scope": ["src/report.py"]}, [], "", [], os.path.join(p.dir, "tasks", "T-1.md"))
        with mock.patch.object(smap, "build", side_effect=AssertionError("unexpected rebuild")):
            for name, sibling in zip(("a", "b"), roots):
                self.assertEqual(smap.load(sibling)["root"], sibling.root)
                self.assertNotIn("older HEAD", smap.compact(sibling))
                with mock.patch.object(c, "_caller_dir", return_value=sibling.root):
                    self.assertTrue(c.in_scope(b, f"tests/test_{name}.py"))
                    self.assertFalse(c.in_scope(b, "tests/test_b.py" if name == "a" else "tests/test_a.py"))
            self.assertEqual(smap.load(p)["root"], self.repo)
        # Even matching HEAD cannot make a different lane's entry in the same slot authoritative.
        slot = Path(c.lane_map_file(p.dir, roots[0].root))
        with mock.patch.object(c, "_caller_dir", return_value=roots[0].root):
            other = json.loads(slot.read_text())
            other["root"] = roots[1].root
            slot.write_text(json.dumps(other))
            self.assertFalse(c.in_scope(b, "tests/test_a.py"))
            self.assertEqual(smap.load(roots[0])["root"], roots[0].root)
            self.assertTrue(c.in_scope(b, "tests/test_a.py"))
        with mock.patch.object(c, "_caller_dir", return_value=roots[0].root):
            subprocess.run(["git", "-C", roots[0].root, "commit", "--allow-empty", "-qm", "move"], check=True)
            self.assertFalse(c.in_scope(b, "tests/test_a.py"))

    def test_a_close_checks_only_test_links_and_never_publishes_a_partial_map(self):
        from pathlib import Path
        from unittest import mock
        from sampo import cli, map as smap
        p = c.find_project(self.repo)
        path = Path(p.dir, "map.json")
        old = smap.load(p)
        saved = path.read_bytes()
        with mock.patch.object(smap, "build", side_effect=AssertionError("must use the current map")):
            self.assertEqual(smap.load(p, links_only=True)["tests"], old["tests"])
        for name, content in (("test_more.py", "# map-links: src/report.py"),
                              ("test_parser_detail.py", "import src.parser")):
            Path(self.repo, "tests", name).write_text(content + "\n")
        self.commit("new test links")
        full = smap.build(p)
        self.assertNotEqual(full["tests"], old["tests"])
        with mock.patch.object(smap, "_broke", side_effect=AssertionError("read the ledger")), \
                mock.patch.object(smap, "_lib", side_effect=AssertionError("read stack cards")), \
                mock.patch.object(smap, "_co_change", side_effect=AssertionError("read unrelated history")):
            self.assertEqual(smap.load(p, links_only=True), {"tests": full["tests"]})
            with mock.patch.object(c, "green_run_cmds", return_value=["python3 plugin/tests/run.py test_more"]):
                self.assertEqual(cli._tests_linked(p, object(), ["src/report.py"]), {"src/report.py": ["tests/test_more.py"]})
        self.assertEqual(path.read_bytes(), saved)
        self.assertEqual(smap.load(p)["tests"], full["tests"])
        self.assertIn("broke", json.loads(path.read_text()))

    def test_empty_change_or_no_passing_command_needs_no_map(self):
        from unittest import mock
        from sampo import cli, map as smap
        p = c.find_project(self.repo)
        with mock.patch.object(c, "green_run_cmds", return_value=[]), mock.patch.object(smap, "load") as load:
            self.assertEqual(cli._tests_linked(p, object(), []), {})
            self.assertEqual(cli._tests_linked(p, object(), ["src/report.py"]), {"src/report.py": []})
            load.assert_not_called()

    def test_shared_history_keeps_windows_separate_and_a_subject_is_never_a_file(self):
        from unittest import mock
        from sampo import map as smap
        p = c.find_project(self.repo)
        git = smap._git

        def history(root, verb, *args, **kwargs):
            if verb != "log":
                return git(root, verb, *args, **kwargs)
            if "--since=180.days" in args:
                return "\x01fix parser\0\nsrc/parser.py\0" * 3 + "\x01src/report.py\0"  # git log -z (T-14145)
            return "\x01src/report.py\0\nsrc/parser.py\0src/cli.py\0" * 3

        with mock.patch.object(smap, "_git", side_effect=history):
            full = smap.build(p)
        self.assertEqual(full["hot"], ["src/parser.py"])
        self.assertEqual(full["fixy"], {"src/parser.py": 3})
        self.assertEqual(full["pairs"], {"src/parser.py": ["src/cli.py"], "src/cli.py": ["src/parser.py"]})

    def test_inline_rust_candidates_are_visible_but_never_script_or_source_credit(self):
        # T-14744: Cargo labels are hints, not executable file paths or evidence of a run.
        from pathlib import Path
        from unittest import mock
        from sampo import cli, map as smap
        source = "src/parse.rs"
        Path(self.repo, source).write_text("""
pub fn parse() -> usize { 1 }
#[cfg(test)]
mod tests {
    use super::*;
    #[test] fn reads() { assert_eq!(parse(), 1); }
    #[test]
    fn closes() { let s = "}"; assert_eq!(s, "}"); }
    #[test] #[ignore] fn waiting() {}
    fn helper() {}
}
""")
        Path(self.repo, "tests/parse.rs").write_text("#[test] fn integration() {}\n")
        self.commit("inline and standalone Rust tests")
        p = c.find_project(self.repo)
        m = smap.load(p)
        expected = {source: ["tests::reads", "tests::closes"]}
        self.assertEqual(m.get("inline_tests"), expected)
        self.assertEqual(smap.tests_for(m, [source]), ["tests/parse.rs"])
        self.assertNotIn(source, m["tests"])
        impact = json.loads(self.fm("impact", source, "--json").stdout)
        self.assertEqual(impact["candidates"]["inline_tests"], expected)
        self.assertEqual(impact["tests"], ["tests/parse.rs"])
        self.assertIn("tests::closes", self.fm("impact", source).stdout)
        self.assertIn("tests::reads", smap.render(m))
        brief = mock.Mock(id="T-1")
        brief.evidence.return_value = []
        for cmd in ("cargo test", "cargo test tests::reads", "python3 -m unittest test_other"):
            with mock.patch.object(c, "green_run_cmds", return_value=[cmd]):
                self.assertEqual(cli._tests_linked(p, brief, [source]), {source: []})
        self.assertIn(source, cli._not_verified(p, brief, [source]))

    def test_a_rust_tests_file_is_linked_to_its_module_and_to_no_name_alike(self):
        # T-15131: src/tests.rs is the test of src/lib.rs; its name says nothing about contests.rs or another crate.
        from pathlib import Path
        from sampo import map as smap
        for rel in ("a/src/lib.rs", "a/src/contests.rs", "a/src/tests.rs", "a/src/crypt/lock.rs", "a/src/crypt/lock/tests.rs",
                    "a/src/deep/mod.rs", "a/src/deep/tests.rs", "b/src/main.rs"):
            Path(self.repo, rel).parent.mkdir(parents=True, exist_ok=True)
            Path(self.repo, rel).write_text("")
        self.commit("tests beside their modules")
        links = smap.load(c.find_project(self.repo))["tests"]
        self.assertEqual({t: srcs for t, srcs in links.items() if t.endswith(".rs")},
                         {"a/src/tests.rs": ["a/src/lib.rs"], "a/src/crypt/lock/tests.rs": ["a/src/crypt/lock.rs"],
                          "a/src/deep/tests.rs": ["a/src/deep/mod.rs"]})

    def test_a_tokio_test_is_a_named_rust_test(self):
        from sampo import map as smap
        body = ("#[cfg(test)] mod tests { #[tokio::test] async fn plain() {} "
                '#[tokio::test(flavor = "multi_thread", worker_threads = 2)] async fn two() {} #[test] fn old() {} '
                "#[tokio::main] async fn main() {} async fn helper() {} #[tokio::test] #[ignore] async fn waits() {} }")
        self.assertEqual(smap._rust_tests(body), ["tests::plain", "tests::two", "tests::old"])
        # A leading #![...] belongs to the file: it hides neither the declaration nor the first test.
        from pathlib import Path
        Path(self.repo, "src/tests.rs").write_text("#![allow(dead_code)]\n#[test]\nfn first() {}\n")
        Path(self.repo, "src/lib.rs").write_text("#![forbid(unsafe_code)]\n#[cfg(test)]\nmod tests;\n")
        self.assertEqual(smap._rust_tests(smap.rust_test_section(self.repo, "src/lib.rs")), ["tests::first"])
        from sampo import checkrun  # a written check: the run's own value goes into the name of every test it holds
        self.assertEqual(checkrun._RUST_TEST.sub(r"\1\2_7", "#[tokio::test]\nasync fn a() {}\n#[test]\nfn b() {}\nfn c() {}\n"),
                         "#[tokio::test]\nasync fn a_7() {}\n#[test]\nfn b_7() {}\nfn c() {}\n")

    def test_rust_candidates_skip_inert_text_non_tests_and_links_outside_the_checkout(self):
        from pathlib import Path
        from sampo import map as smap
        block = "#[cfg(test)] mod tests { #[test] fn actual() {} }"
        for bad in ("// " + block, "/* /* nested */ " + block + " */", 'const S: &str = "' + block + '";',
                    'const S: &str = br##"raw " ' + block + '"##;', 'macro_rules! demo { () => {' + block + '} }',
                    "#[cfg(test)] mod tests;", "#[cfg(test)] mod tests { fn helper() {} }",
                    "#[cfg(test)] mod tests { #[ignore] #[test] fn disabled() {} }",
                    "#[cfg(test)] mod tests { #[test] fn cut() {}", "mod tests { #[test] fn other() {} }"):
            with self.subTest(bad=bad):
                self.assertEqual(smap._rust_tests(bad), [])
        self.assertEqual(smap._rust_tests("/* " + block + " */\n" + block), ["tests::actual"])
        outside = Path(self.tmp, "outside.rs")
        outside.write_text(block)
        Path(self.repo, "src/linked.rs").symlink_to(outside)
        self.commit("linked file")
        self.assertFalse(smap.load(c.find_project(self.repo)).get("inline_tests"))
        Path(self.repo, "src/inert.rs").write_text(block)
        self.commit("an inline module has no standalone test")
        from unittest import mock
        from sampo import cli
        with mock.patch.object(c, "green_run_cmds", return_value=["cargo test inert", "python3 -m unittest inert"]):
            self.assertEqual(cli._tests_linked(c.find_project(self.repo), object(), ["src/inert.rs"]), {"src/inert.rs": []})

    def test_generated_html_candidates_follow_only_direct_edges_without_extending_scope_or_proof(self):
        from pathlib import Path
        from unittest import mock
        from sampo import cli, map as smap
        root = Path(self.repo)
        (root / "site").mkdir()
        page, source = "site/summary.html", "src/report.py"
        (root / page).write_text("<!DOCTYPE html>\n<!-- Generated by src/report.py. Do not edit. -->\n")
        (root / "site/chart.html").write_text('<!-- generated from "src/chart view.rs" -->\n' + "x" * 300_000)
        (root / "src/chart view.rs").write_text("#[cfg(test)] mod tests { #[test] fn chart() {} }")
        (root / "tests/test_report.py").write_text("def test_report(): pass\n")
        (root / "tests/test_layout.py").write_text("# map-links: site/summary.html\n")
        (root / "tests/test_directory.py").write_text('folder = "site"\n')
        self.commit("declare the page generators")
        p = c.find_project(self.repo)
        m = smap.load(p)
        self.assertEqual(m.get("generated_from"), {page: source, "site/chart.html": "src/chart view.rs"})
        self.assertEqual(smap.tests_for(m, [source]), ["tests/test_report.py"])
        data = json.loads(self.fm("impact", source, "--json").stdout)
        self.assertEqual(data["candidates"], {"generated_from": {page: source}, "related_tests": ["tests/test_layout.py"]})
        data = json.loads(self.fm("impact", page, "--json").stdout)
        self.assertEqual(data["candidates"]["related_tests"], ["tests/test_report.py"])
        self.assertIn("tests/test_layout.py", data["tests"])
        self.assertIn("tests::chart", self.fm("impact", "site/chart.html").stdout)
        brief = c.Brief({"scope": [source]}, [], "", [], os.path.join(p.dir, "tasks", "T-1.md"))
        with mock.patch.object(c, "_caller_dir", return_value=self.repo):
            self.assertFalse(c.in_scope(brief, "tests/test_layout.py"))
            self.assertTrue(c.in_scope(brief, "tests/test_report.py"))
        with mock.patch.object(c, "green_run_cmds", return_value=["python3 -m unittest test_layout"]):
            self.assertEqual(cli._tests_linked(p, brief, [source]), {source: []})

    def test_affected_follows_one_generated_html_edge_only_to_runnable_tests(self):
        from pathlib import Path
        from unittest import mock
        from sampo import cli, map as smap
        root = Path(self.repo)
        page, source, test = "summary.html", "src/report.py", "tests/test_report.py"
        for name in (page, "details.htm"):
            (root / name).write_text(f"<!-- Generated by {source} -->\n")
        (root / test).write_text("def test_report(): pass\n")
        (root / "tests/test_layout.py").write_text("# map-links: details.htm\ndef test_layout(): pass\n")
        (root / "tests/test_folder.py").write_text('folder = "src"\n')
        (root / "tests/helpers.py").write_text(f"# map-links: {source}\n")
        (root / "tests/test_report_link.py").symlink_to(root / test)
        self.commit("page, generator, and their independent tests")
        p = c.find_project(self.repo)
        m, why = smap.load(p), {}
        self.assertFalse(smap.tests_for(m, [page]))
        self.assertEqual(cli.affected(p, only=[page], why=why), (f"python3 -m pytest -q {test}", [test], {page}))
        self.assertEqual(why["sources"]["generated HTML"], {test})
        self.assertIn("tests/test_layout.py", cli.affected(p, only=[source])[1])
        self.assertEqual(smap.generated_tests(self.repo, {"tests": m["tests"]}, {source}), {"tests/test_layout.py"})
        self.assertEqual(cli.affected(p, only=[page], lock={})[:2], (None, []))
        self.assertEqual(cli.affected(p, only=[page], among={"tests/test_layout.py"})[:2], (None, []))

        def skip(project, brief, commands, red):
            red.add(test)
            return {"test_report": "T-1"}

        with mock.patch.object(cli, "red_first_tests", side_effect=skip):
            self.assertEqual(cli.affected(p, only=[page])[:2], (None, []))
        c.update_meta(p, affected="node {tests}")
        self.assertEqual(cli.affected(p, only=[page])[:2], (None, []))
        c.update_meta(p, affected_by={".py": "pytest {tests}"})
        self.assertEqual(cli.affected(p, only=[page])[:2], (f"pytest {test}", [test]))
        (root / test).unlink()
        self.assertEqual(cli.affected(p, only=[page])[:2], (None, []))

    def test_generated_html_selection_rechecks_changed_headers_without_running_or_writing_in_preview(self):
        from pathlib import Path
        from unittest import mock
        from sampo import cli, map as smap
        page = Path(self.repo, "index.html")
        page.write_text("<!-- Generated from src/cli.py -->\n")
        self.commit("page with no generator test")
        p = c.find_project(self.repo)
        smap.load(p)
        page.write_text("<!-- Generated from src/parser.py -->\n")
        tree = c.worktree_tree(p.root)
        with mock.patch.object(c, "run_command") as run, mock.patch.object(c, "write_atomic") as write:
            self.assertEqual(cli.affected(p, since="HEAD", preview_tree=tree)[1], [])
            run.assert_not_called()
            write.assert_not_called()
        smap.load(p, rebuild=True)
        page.write_text("<p>Generated from src/parser.py</p>\n")
        self.assertEqual(cli.affected(p, only=[page.name])[:2], (None, []))

    def test_an_edit_cannot_declare_its_own_link_to_unrelated_tests(self):
        from pathlib import Path
        from sampo import cli, map as smap
        page = Path(self.repo, "orphan.html")
        page.write_text("<p>static</p>\n")
        self.commit("page without generator")
        p = c.find_project(self.repo)
        old = c._git(self.repo, "rev-parse", "HEAD").strip()
        page.write_text("<!-- Generated from src/parser.py -->\n")
        subprocess.run(["git", "-C", self.repo, "add", page.name], check=True)
        m = smap.load(p, rebuild=True)
        self.assertNotIn(page.name, m["generated_from"])
        stale = {**m, "generated_from": {page.name: "src/parser.py"},
                 "tests": {"tests/test_parser.py": ["src/parser.py", page.name]}}
        for changed in ({page.name}, {"src/parser.py"}):
            self.assertFalse(smap.generated_tests(self.repo, stale, changed))
        self.assertEqual(cli.affected(p, only=[page.name])[:2], (None, []))
        self.commit("new notice")
        self.assertEqual(cli.affected(p, since=old)[1], [])
        page.write_text("<!-- Generated from src/parser.py -->\n<p>updated</p>\n")
        self.assertIn("tests/test_parser.py", cli.affected(p, only=[page.name])[1])

    def test_generated_page_markers_require_a_tracked_regular_source_and_header(self):
        from pathlib import Path
        from sampo import map as smap
        root = Path(self.repo)
        (root / "src/link.py").symlink_to(root / "src/report.py")
        (root / "linked.html").symlink_to(root / "real.html")
        for i, name in enumerate(("report.py", "../src/report.py", "src/../src/report.py", "src/link.py",
                                  "tests/test_parser.py", "src/missing.py", "src/untracked.py", "src/*.py")):
            (root / f"page{i}.html").write_text(f"<!-- generated by {name} -->")
        (root / "report.html").write_text("<script>const x = '<!-- generated by src/report.py -->';</script>")
        (root / "real.html").write_text("<!-- @generated by src/cli.py -->")
        self.commit("unrelated and generated pages")
        (root / "src/untracked.py").write_text("pass\n")
        m = smap.load(c.find_project(self.repo))
        self.assertEqual(m.get("generated_from"), {"real.html": "src/cli.py"})
        self.assertIn("real.html", smap.render(m))

    def test_optional_discovery_never_pushes_direct_scope_links_past_the_hook_limit(self):
        from pathlib import Path
        from unittest import mock
        from sampo import map as smap
        Path(self.repo, "src/sample.rs").write_text("#[cfg(test)] mod tests { #[test] fn available() {} }")
        Path(self.repo, "view.html").write_text("<!-- generated by src/sample.rs -->")
        self.commit("candidate metadata exceeds the remaining space")
        p = c.find_project(self.repo)
        complete = json.loads(json.dumps(smap.build(p)))
        base = {k: v for k, v in complete.items() if k not in ("inline_tests", "generated_from")}
        cap = len(json.dumps(base).encode())
        brief = c.Brief({"scope": ["src/parser.py"]}, [], "", [], os.path.join(p.dir, "tasks", "T-1.md"))
        with mock.patch.object(c, "_MAP_MAX_BYTES", cap), mock.patch.object(c, "_caller_dir", return_value=self.repo):
            with mock.patch.object(smap, "build", return_value=complete):
                smap.load(p, rebuild=True)
            self.assertTrue(c.in_scope(brief, "tests/test_parser.py"))
            self.assertEqual(smap.load(p), base)
        saved = Path(p.dir, "map.json").read_bytes()
        self.assertEqual(len(saved), cap)
        self.assertIn("tests::available", self.fm("impact", "view.html").stdout)
        self.assertEqual(json.loads(self.fm("map", "--json").stdout), complete)
        self.assertEqual(Path(p.dir, "map.json").read_bytes(), saved)

    def test_the_map_names_gates_layout_hot_files_and_test_links(self):
        out = self.fm("map").stdout
        for needle in ("gates: python3 -m ", "src/ (3", "src/parser.py", "tests/test_parser.py → src/parser.py"):  # which gate: T-8613's tests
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

    def test_quoted_map_links_keep_spaces_and_do_not_link_unrelated_parts(self):
        from sampo import map as smap
        marker = """# map-links: "src/two report.py", 'src/one two.py' src/cli.py\n"""
        for name in ["src/two report.py", "src/one two.py", "report.py", "two.py", "tests/test_count.py"]:
            with open(os.path.join(self.repo, name), "w") as f:
                f.write(marker if name.startswith("tests/") else "x = 1\n")
        self.commit("quoted map links")
        from unittest import mock
        p = c.find_project(self.repo)
        with mock.patch.object(smap, "VERSION", 18), mock.patch.object(smap, "_marked_paths", return_value=["src/cli.py"]):
            old = smap.load(p, rebuild=True)
        self.assertEqual(old["tests"]["tests/test_count.py"], ["src/cli.py"])
        for links_only in (True, False):
            m = smap.load(p, links_only=links_only)
            self.assertCountEqual(m["tests"]["tests/test_count.py"], ["src/one two.py", "src/two report.py", "src/cli.py"])
        self.assertEqual(smap._marked_paths('# map-links: "src/a,", src/b'), ["src/a,", "src/b"])
        self.assertEqual(smap._marked_paths("# map-links: src/a, src/b"), ["src/a,", "src/b", "src/a"])
        self.assertIn("src/cli.py", smap._marked_paths('# map-links: "broken src/cli.py'))

    def test_source_stems_are_built_once_per_map_with_stable_link_order(self):
        from unittest import mock
        from sampo import map as smap
        for path in ("src/fmparser.py", "src/parser_fast.py", "tests/test_parser_fast.py", "tests/test_cli.py"):
            with open(os.path.join(self.repo, path), "w") as f:
                f.write("x = 1\n")
        self.commit("linked test families")
        with mock.patch.object(smap, "_name_stem", wraps=smap._name_stem) as stem:
            links = smap.build(c.find_project(self.repo, create=False))["tests"]
        self.assertEqual(links["tests/test_parser.py"], ["src/fmparser.py", "src/parser.py"])
        self.assertEqual(links["tests/test_parser_fast.py"], ["src/parser_fast.py", "src/parser.py"])
        self.assertEqual([x.args[0] for x in stem.call_args_list].count("src/parser.py"), 1)

    def test_a_pre_family_map_at_the_same_head_cannot_skip_the_family_on_close(self):
        # T-6673: v14 predates the family link. An upgrade of Sampo
        # alone leaves the project's HEAD and the caller's files intact.
        from pathlib import Path
        from unittest import mock
        from sampo import map as smap
        test = "tests/test_parser_quotes.py"
        Path(self.repo, test).write_text("def test_quotes(): pass\n")
        self.commit("add a parser family test")
        p = c.find_project(self.repo)
        with mock.patch.object(smap, "VERSION", 14), mock.patch.object(smap, "_family", return_value=[]):
            old = smap.load(p, rebuild=True)
        self.assertNotIn(test, smap.tests_for(old, ["src/parser.py"]))
        for links_only in (True, False):
            with self.subTest(links_only=links_only):
                current = smap.load(p, links_only=links_only)
                self.assertIn(test, smap.tests_for(current, ["src/parser.py"]))
                self.assertNotIn(test, smap.tests_for(current, ["src/report.py"]))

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
        with open(path, encoding="utf-8") as stream:
            built = json.load(stream)["head"]
        mtime = os.path.getmtime(path)
        self.fm("map")
        self.assertEqual(os.path.getmtime(path), mtime)
        subprocess.run(["git", "-C", self.repo, "-c", "user.email=t@t", "-c", "user.name=t", "commit", "-q",
                        "--allow-empty", "-m", "move"], check=True)
        self.fm("map")
        with open(path, encoding="utf-8") as stream:
            self.assertNotEqual(json.load(stream)["head"], built)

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


class PreviewGates(ForemanTestCase):
    def test_a_preview_without_tracked_tests_keeps_git_names_intact(self):
        from pathlib import Path
        from sampo import map as smap
        self.fm("init")
        p = c.find_project(self.repo)
        root = Path(self.repo)
        (root / "notes\nCargo.toml").write_text("ordinary file\n")
        (root / "go.mod").write_text("module example\n")
        subprocess.run(["git", "-C", self.repo, "add", "--", "go.mod", "notes\nCargo.toml"], check=True)
        subprocess.run(["git", "-C", self.repo, "commit", "-qm", "manifests"], check=True)
        preview = smap.load(p, preview=True)
        self.assertIn("go test ./...", preview["gates"])
        self.assertNotIn("cargo test", preview["gates"])
        self.assertEqual(preview["tests"], {})
        self.assertFalse(os.path.exists(smap._map_path(p)))


class NestedGates(ForemanTestCase):  # T-6010: a subfolder's own manifest gives its gates when the root has none
    def test_nested_manifests_give_their_gates_and_a_root_manifest_is_unchanged(self):
        from sampo import map as smap
        root = os.path.join(self.tmp, "repo")
        files = {"web/package.json": json.dumps({"scripts": {"test": "jest", "build": "vite"}}),
                 "my app/package.json": json.dumps({"scripts": {"lint": "eslint ."}}),
                 "crates/x/Cargo.toml": "[package]\n", "svc/go.mod": "module svc\n",
                 "tools/Makefile": "test:\n\techo ok\n",
                 "vendor/lib/package.json": json.dumps({"scripts": {"test": "x"}}),
                 "fixtures/app/package.json": json.dumps({"scripts": {"test": "y"}})}
        for rel, text in files.items():
            os.makedirs(os.path.join(root, os.path.dirname(rel)), exist_ok=True)
            with open(os.path.join(root, rel), "w") as f:
                f.write(text)
        got = smap._gates(root, list(files), [])
        self.assertEqual(got, ["npm --prefix 'my app' run lint", "npm --prefix web run test", "npm --prefix web run build",
                               "cargo test --manifest-path crates/x/Cargo.toml", "go -C svc test ./...",
                               "make -C tools test"], got)
        self.assertEqual(smap._gates(root, ["Cargo.toml", "crates/x/Cargo.toml"], []), ["cargo test"],
                         "a root manifest that can't be read is taken to cover its folders")

    def gates(self, files):
        from sampo import map as smap
        root = tempfile.mkdtemp(dir=self.tmp)
        for rel, text in files.items():
            os.makedirs(os.path.join(root, os.path.dirname(rel)), exist_ok=True)
            with open(os.path.join(root, rel), "w") as f:
                f.write(text)
        return smap._gates(root, list(files), [])

    def test_a_nested_manifest_beside_a_root_one_gives_what_the_root_does_not_run(self):
        pkg = lambda *names: json.dumps({"scripts": {n: "x" for n in names}})
        self.assertEqual(self.gates({"package.json": pkg("lint"), "web/package.json": pkg("test", "lint")}),
                         ["npm run lint", "npm --prefix web run test"], "the root's lint is taken to cover the repo")
        self.assertEqual(self.gates({"Makefile": "test:\n\tx\n", "svc/Makefile": "test:\n\tx\nlint:\n\tx\n"}),
                         ["make test", "make -C svc lint"])
        self.assertEqual(self.gates({"go.mod": "module a\n", "svc/go.mod": "module b\n", "testdata/x/go.mod": "module c\n"}),
                         ["go test ./...", "go -C svc test ./..."], "go never crosses into a nested module by itself")
        crate, nested = "[package]\nname = 'a'\n", {"tools/x/Cargo.toml": "[package]\nname = 'x'\n"}
        self.assertEqual(self.gates({"Cargo.toml": crate, **nested}),
                         ["cargo test", "cargo test --manifest-path tools/x/Cargo.toml"], "no workspace joins them")
        self.assertEqual(self.gates({"Cargo.toml": crate + "[workspace]\nmembers = ['tools/*']\n", **nested}),
                         ["cargo test --workspace"], "plain cargo test there runs the root package only")
        self.assertEqual(self.gates({"Cargo.toml": "[workspace]\nmembers = ['tools/*']\n", **nested}), ["cargo test"])


class PytestGate(ForemanTestCase):  # T-8613: pytest is the gate only with no runner of the repo's and pytest installed
    def repo_with(self, files):
        root = os.path.join(self.tmp, "repo")
        for rel, text in files.items():
            os.makedirs(os.path.join(root, os.path.dirname(rel)), exist_ok=True)
            with open(os.path.join(root, rel), "w") as f:
                f.write(text)
        return root

    def test_an_example_is_kept_when_git_cannot_list_the_files(self):
        from sampo import map as smap
        with mock.patch.object(c, "find_project", return_value=mock.Mock(root=self.tmp)), \
                mock.patch.object(smap, "_map_path", return_value=os.path.join(self.tmp, "none.json")), \
                mock.patch.object(smap, "_gates", return_value=["python3 tests/run.py"]) as gates, \
                mock.patch.object(smap, "_git", return_value="tests/run.py\0") as git:
            text = "try python3 -m pytest -q"
            self.assertEqual(smap.example_test(text, probe=True), "try python3 tests/run.py test_x")
            git.return_value = None
            self.assertEqual(smap.example_test(text, probe=True), text)
            self.assertEqual(gates.call_count, 1, "gates were guessed from a list that was not read")

    def test_a_repo_runner_is_the_gate_and_pytest_is_not_added_beside_it(self):
        from unittest import mock
        from sampo import map as smap
        files = {"tests/run.py": "print('ok')\n", "tests/test_a.py": "def test_a():\n    pass\n",
                 "pyproject.toml": "[tool.pytest.ini_options]\n"}
        root = self.repo_with(files)
        with mock.patch.object(smap, "_pytest_importable", return_value=True):
            got = smap._gates(root, list(files), [])
        self.assertIn("python3 tests/run.py", got)
        self.assertNotIn("python3 -m pytest -q", got, got)

    def test_pytest_is_the_gate_only_when_it_is_installed_and_the_repo_has_no_runner(self):
        from unittest import mock
        from sampo import map as smap
        files = {"tests/test_a.py": "def test_a():\n    pass\n", "pyproject.toml": "[tool.pytest.ini_options]\n"}
        root = self.repo_with(files)
        with mock.patch.object(smap, "_pytest_importable", return_value=False):
            got = smap._gates(root, list(files), [])
        self.assertNotIn("python3 -m pytest -q", got, got)
        self.assertIn("python3 -m unittest discover -s tests -q", got, "a test command still runs the tests")
        with mock.patch.object(smap, "_pytest_importable", return_value=True):
            self.assertIn("python3 -m pytest -q", smap._gates(root, list(files), []))

    def test_a_usage_example_names_the_repos_own_runner_and_keeps_pytest_where_it_is_the_gate(self):
        from sampo import core as c
        from sampo import hooks
        from sampo import map as smap
        self.fm("init")
        os.makedirs(os.path.join(self.repo, "tests"))
        for rel, text in (("tests/run.py", "print('ok')\n"), ("conftest.py", ""), ("tests/test_a.py", "")):
            with open(os.path.join(self.repo, rel), "w") as f:
                f.write(text)
        subprocess.run(["git", "-C", self.repo, "add", "-A"], check=True)
        for verb in (["task", "ac"], ["task", "prove"], ["task", "auto"]):
            err = self.fm(*verb, check=False).stderr
            self.assertIn("python3 tests/run.py test_x", err, verb)
            self.assertNotIn("pytest", err, verb)
        p, was = c.find_project(self.repo), os.getcwd()
        self.addCleanup(os.chdir, was)
        os.chdir(self.repo)
        with open(smap._map_path(p), "w") as f:
            json.dump({"version": smap.VERSION, "gates": ["ruff check", "cargo test"]}, f)
        self.assertIn('--run "cargo test"', hooks._finish_hint("T-1"))
        self.assertIn('passes :: cargo test"', hooks._lane_hint(self.repo, "b", []))
        with open(smap._map_path(p), "w") as f:
            json.dump({"version": smap.VERSION, "gates": ["python3 -m pytest -q"]}, f)
        self.assertIn("python3 -m pytest -q tests/test_parser.py", hooks._finish_hint("T-1"))

    def test_a_pytest_miss_is_moot_when_the_cached_map_has_no_pytest_gate(self):  # T-8613: MissMoot
        from sampo import core as c
        from sampo import map as smap
        from sampo import miss
        self.fm("init")
        p = c.find_project(self.repo)
        path = smap._map_path(p)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w") as f:
            json.dump({"version": smap.VERSION, "gates": ["npm test"]}, f)
        self.assertFalse(miss._gates_run_pytest(p))
        with open(path, "w") as f:
            json.dump({"version": smap.VERSION, "gates": ["python3 -m pytest -q"]}, f)
        self.assertTrue(miss._gates_run_pytest(p))
        os.remove(path)
        self.assertTrue(miss._gates_run_pytest(p), "no cached map: no miss is dropped")
