"""T-5290. Explicit export paths are public copies, including SVG text and regex graders."""
import json
import os
import re
import xml.etree.ElementTree as ET

from helpers import ForemanTestCase, read_text
from sampo import core as c


class PublicOutputs(ForemanTestCase):
    term = "zebra.project"
    account = "/home/example-person"
    check = "test -f zebra.project"

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.terms = os.path.join(self.home, "state", c.PRIVATE_TERMS)
        with open(self.terms, "w") as stream:
            json.dump([self.term, "elk&pine"], stream)
        title = f"Fix {self.term} elk&pine at {self.account}/proj"
        self.fm("task", "new", title, "--type", "FIX", "--tier", "S", "--ac", f"works :: {self.check}",
                "--step", f"write {self.term} for {self.account}/proj")
        self.fm("focus", "T-0001")
        self.fm("task", "evidence", "T-0001", "--step", "1", "--run", self.check, check=False)
        with open(os.path.join(self.repo, self.term), "w") as stream:
            stream.write("ok\n")
        self.fm("task", "evidence", "T-0001", "--step", "1", "--run", self.check)
        self.fm("task", "block", "T-0001", f"needs {self.term} from {self.account}/keys")
        self.out = os.path.join(self.tmp, "out")
        os.makedirs(self.out)

    def exports(self):
        for pair, name in ((("task", "packet"), "h.md"), (("task", "card"), "card.svg"), (("evals", "add"), "case")):
            yield (*pair, "T-0001", "--out", os.path.join(self.out, name))

    def test_public_file_content_paths_and_escaped_fields_are_redacted(self):
        for args in self.exports():
            self.fm(*args)
        files = {os.path.relpath(os.path.join(d, n), self.out): read_text(os.path.join(d, n))
                 for d, _, names in os.walk(self.out) for n in names}
        self.assertIn("## Steps", files["h.md"])
        card = ET.fromstring(files["card.svg"])
        self.assertIn("Fix", card.attrib["aria-label"])
        self.assertNotIn("elk&pine", card.attrib["aria-label"])
        self.assertTrue(any(name.endswith("graders/ran-checks.md") for name in files))
        for name, text in files.items():
            with self.subTest(name=name):
                self.assertNotIn(self.account, text)
                self.assertNotIn(self.term, text)
                self.assertNotIn(re.escape(self.term), text)
                self.assertNotIn("zebra-project", name)
                self.assertNotIn("example-person", name)

    def test_unreadable_private_terms_refuse_before_creating_any_file_or_folder(self):
        with open(self.terms, "w") as stream:
            stream.write("[")
        for args in self.exports():
            result = self.fm(*args, check=False)
            self.assertNotEqual(result.returncode, 0, args)
            self.assertIn("private-term", result.stderr + result.stdout)
            self.assertEqual(os.listdir(self.out), [])
