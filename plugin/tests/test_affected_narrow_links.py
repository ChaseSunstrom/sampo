# map-links: plugin/lib/sampo/cli.py plugin/lib/sampo/map.py
"""T-5101. A map link can go only on complete, current evidence for every class."""
import os
from pathlib import Path
import subprocess
from unittest import mock

from helpers import SampoTestCase
from sampo import cli, core as c

SOURCE = "src/reader.py"
DIR = "plugin/tests/"
OTHER = DIR + "test_reader_other.py"
HIT = DIR + "test_reader_hit.py"
BODY = "def changed():\n    return 1\n\ndef other():\n    return 2\n"
CASE = "import unittest\nclass Case(unittest.TestCase):\n    def test_one(self): pass\n"


class NarrowLinks(SampoTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.fm("check", "affected", "python3 plugin/tests/run.py {names}")
        self.runmod = cli._run_timing()
        self.root = Path(self.repo)
        files = {SOURCE: BODY, DIR + "run.py": Path(self.runmod.__file__).read_text(),
                 DIR + "test_reader.py": CASE, HIT: CASE, OTHER: CASE,
                 DIR + "test_reader_marked.py": f"# map-links: {SOURCE}\n" + CASE,
                 DIR + "test_reader_cold.py": CASE, DIR + "test_reader_whole.py": CASE,
                 DIR + "test_reader_partial.py": CASE + "class New(unittest.TestCase):\n    def test_two(self): pass\n"}
        for path, text in files.items():
            target = self.root / path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(text)
        for args in (["add", "-A"], ["-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "base"]):
            subprocess.run(["git", "-C", self.repo, *args], check=True)
        self.project = c.find_project(self.repo)
        self.enterContext(mock.patch.dict(os.environ, {"XDG_CACHE_HOME": self.tmp + "/isolated"}))
        for key in ("SLOT", "NO_TEST_CACHE", "CACHE_FULL"):
            for prefix in ("SAMPO_", "FOREMAN_"):
                os.environ.pop(prefix + key, None)
        self.enterContext(mock.patch.object(self.runmod, "in_lane", return_value=True))
        with mock.patch.object(self.runmod, "HERE", str(self.root / DIR)):
            repo, blobs, common = self.runmod.tree()
        value = self.runmod.values(repo, blobs)
        records = {}
        for file in files:
            if not file.startswith(DIR + "test") or file.endswith("_cold.py"):
                continue
            keys = [file, SOURCE + "::", SOURCE + ("::changed" if file == HIT else "::other")]
            if file.endswith("_whole.py"):
                keys.append(SOURCE)
            records[Path(file).stem + ".Case"] = [self.runmod.digest(sorted(keys), value), 1, sorted(keys)]
        self.runmod.save_cache(self.runmod.cache_path(common), records, 0)
        (self.root / SOURCE).write_text(BODY.replace("return 1", "return 3"))

    def selected(self, **kwargs):
        self.why = {}
        return set(cli.affected(self.project, since="HEAD", only=[SOURCE], why=self.why, **kwargs)[1])

    def test_only_a_cold_function_link_is_pruned(self):
        expected = {DIR + f.name for f in (self.root / DIR).glob("test*.py")} - {OTHER}
        self.assertEqual(self.selected(), expected)
        self.assertEqual(self.why["narrowed_links"], {OTHER})
        self.assertEqual(self.why["narrowed_source"], SOURCE)
        self.assertIn(OTHER, self.selected(also=[OTHER]))
        with mock.patch("sampo.graph.text_tests", return_value=[OTHER]):
            self.assertIn(OTHER, self.selected())
        with mock.patch.object(self.runmod, "known_red", side_effect=OSError):
            self.assertIn(OTHER, self.selected())

    def test_the_why_report_says_how_many_links_were_dropped_per_file(self):  # T-5101
        import argparse
        import contextlib
        import io
        import json
        real = cli.affected

        def narrowed_run(p, **kwargs):
            return real(p, since="HEAD", only=[SOURCE], **kwargs)
        buf = io.StringIO()
        with mock.patch.object(cli, "affected", side_effect=narrowed_run), contextlib.redirect_stdout(buf):
            cli._affected_why(self.project, argparse.Namespace(json=True))
        self.assertEqual(json.loads(buf.getvalue())["narrowed"], {SOURCE: 1})

    def test_no_narrowing_on_a_stale_record_or_an_unmappable_change(self):
        (self.root / OTHER).write_text(CASE.replace("pass", "self.fail()"))
        self.assertIn(OTHER, self.selected())
        (self.root / OTHER).write_text(CASE)
        (self.root / SOURCE).write_text("print('top level')\n" + BODY)
        self.assertIn(OTHER, self.selected())

    def test_a_known_red_an_uncached_command_and_a_sampled_main_keep_the_link(self):
        with mock.patch.object(self.runmod, "known_red", return_value={"test_reader_other.Case": 1}):
            self.assertIn(OTHER, self.selected())
        with mock.patch.dict(os.environ, {"SAMPO_NO_TEST_CACHE": "1"}):
            self.assertIn(OTHER, self.selected())
        with mock.patch.object(self.runmod, "in_lane", return_value=False):
            self.assertIn(OTHER, self.selected())
