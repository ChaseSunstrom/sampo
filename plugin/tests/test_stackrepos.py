"""T-5275 (child repos of T-4330): the four fixture repos every test of a project it does not own is built from. Each is
made in a temp folder from nothing, holds no Sampo file, and is read by the README scan, palette and plan for the parts,
colours and start command it promises."""
import os
import tempfile
import unittest

import stackrepos
from helpers import SampoTestCase  # noqa: F401  (puts the sampo lib on the path)
from sampo import panels, readme

NAMES = ("pyapi", "nodeq", "gocli", "webapp")


def tree(root):
    return sorted(os.path.relpath(os.path.join(d, f), root) for d, _, fs in os.walk(root) for f in fs)


class Fixtures(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="stackrepos-")

    def tearDown(self):
        import shutil
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_there_are_four_and_each_builds_in_its_own_folder(self):
        self.assertEqual(tuple(stackrepos.FIXTURES), NAMES)
        for name in NAMES:
            root = stackrepos.build(name, self.tmp)
            self.assertEqual(root, os.path.join(self.tmp, name))
            self.assertTrue(tree(root), name)

    def test_none_holds_a_sampo_file(self):
        for name in NAMES:
            for rel in tree(stackrepos.build(name, self.tmp)):
                low = rel.lower()
                self.assertNotIn("sampo", low, f"{name}: {rel}")
                self.assertNotIn("foreman", low, f"{name}: {rel}")
                with open(os.path.join(self.tmp, name, rel), encoding="utf-8") as fh:
                    text = fh.read().lower()
                self.assertNotIn("sampo", text, f"{name}: {rel}")
                self.assertNotRegex(text, r"\bt-\d{3,}\b", f"{name}: {rel} names a task id")

    def test_a_second_build_in_the_same_folder_is_refused_not_overwritten(self):
        stackrepos.build("pyapi", self.tmp)
        with self.assertRaises(FileExistsError):
            stackrepos.build("pyapi", self.tmp)


class Scan(unittest.TestCase):
    """readme.scan(root, parts=True) finds the parts each repo promises."""

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="stackrepos-")

    def tearDown(self):
        import shutil
        shutil.rmtree(self.tmp, ignore_errors=True)

    def parts(self, name):
        return readme.scan(stackrepos.build(name, self.tmp), parts=True)

    def test_the_python_api_has_routes_tasks_stores_pipelines_and_tests(self):
        got = self.parts("pyapi")
        self.assertIn("/orders", got["pages"] + got["api"])
        self.assertTrue(got["queues"] or got["jobs"], got)
        self.assertTrue(got["stores"] and got["pipelines"] and got["tests"], got)

    def test_the_node_queue_has_a_queue_cron_jobs_and_a_start_command(self):
        got = self.parts("nodeq")
        self.assertTrue(got["queues"] and got["jobs"], got)
        self.assertIn("start", got["start"])

    def test_the_go_cli_has_its_commands(self):
        got = self.parts("gocli")
        self.assertTrue(got["commands"], got)

    def test_the_web_app_has_its_pages(self):
        got = self.parts("webapp")
        self.assertEqual(sorted(got["pages"]), ["/", "/cart", "/orders"])
        self.assertIn(readme._page_file(got["route_file"]), got["pages"])
        panel, parts, _ = panels._arch(got)
        self.assertIn({"from": "app", "to": "routes", "label": "serves"}, panel["data"]["edges"])
        self.assertIn(got["route_file"], [p["file"] for p in parts])
        self.assertTrue(got["tests"], got)


class WebApp(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="stackrepos-")
        self.root = stackrepos.build("webapp", self.tmp)

    def tearDown(self):
        import shutil
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_the_palette_reads_its_own_design_md(self):
        pal = readme.palette(self.root)
        self.assertEqual(pal["source"], "DESIGN.md")
        self.assertEqual(pal["dark"]["bg"].lower(), "#16120f")
        self.assertEqual(pal["light"]["bg"].lower(), "#fbf7f0")
        self.assertIn("#ff8a5b", [a.lower() for a in pal["dark"]["accents"]])

    def test_the_other_three_have_no_design_md_and_get_the_board_look(self):
        for name in ("pyapi", "nodeq", "gocli"):
            pal = readme.palette(stackrepos.build(name, self.tmp))
            self.assertEqual(pal["source"], "the Board look", name)

    def test_the_plan_finds_its_start_command_and_pages(self):
        got = readme.plan(self.root)
        self.assertEqual(got["start"], "npm run dev")
        self.assertIn('--cmd "npm run dev"', " ".join(got["next"]))
        self.assertIn("/cart", got["pages"])


if __name__ == "__main__":
    unittest.main()
