"""T-4097: every feature the README names has a place on the built site, and the multi-machine side is in both.

The user asked whether the site and README show ALL of the features, the multi-machine ones (devices over ssh, Remote
Control, headless runs, projects across a machine, fixes synced through the repo) and anything at the organization level
included. So: the feature names are read out of the README itself (the Features table, the lead-ins under "Where you
see it", the "Every harness" headings); each must have a place here (a features page and a marker that page shows, which
the README's own entry also carries); a new README feature with no place fails by name. The multi-machine and
organization capabilities each have a heading on the one machines page and a mark in the README's feature row, and the
page says plainly what does not exist at the organization level.
"""
import html
import os
import re
import shutil
import subprocess
import tempfile
import unittest

from helpers import read_text
from test_site_hero import ROOT, build_copy

README = os.path.join(ROOT, "README.md")
THIS_FILE = os.path.abspath(__file__)

# README feature name -> (the features page that carries it, a mark the README's entry and that page both show)
PLACE = {
    # the Features table
    "Plans": ("planning", "sampo queue"),
    "Knows your stack": ("cards", "sampo lib"),
    "Verifies": ("proof", "sampo check"),
    "Shows what happened": ("review", "sampo tour"),
    "Runs unattended": ("drive", "sampo night"),
    "Learns a fix once": ("learning", "sampo fix list"),
    "Changes many spots": ("tools", "sampo edit"),
    "Improves itself": ("learning", "/sampo:improve"),
    "Proves migrations, data and releases": ("proof", "sampo prove --migration"),
    "Runs incidents": ("self-running", "sampo capture --incident"),
    "Checks infra files": ("proof", "sampo prove --infra"),
    "Finds problems unasked": ("initiative", "sampo find"),
    "Improves itself, per aspect": ("kalevala", "sampo kalevala status"),
    "Stays light": ("speed", "sampo doctor"),
    "Runs on every machine": ("machines", "sampo projects"),
    # the lead-ins under "Where you see it"
    "In Claude Code": ("panel", "sampo-ui"),
    "In a terminal": ("panel", "sampo smith"),
    "Everywhere else": ("panel", "sampo mcp"),
    "The live page": ("panel", "sampo watch --web"),
    "Other agents": ("panel", "sampo agents install"),
    "MCP": ("panel", "sampo mcp"),
    "Knowledge out": ("tools", "sampo recall --export-rules"),
    "Desktop app": ("machines", "Sampo Desktop"),
    # the headings under "Every harness"
    "Headless on a server": ("drive", "sampo serve"),
    "Smith: any model, Sampo's loop": ("code", "sampo smith"),
    "Model layer: models advise, proof decides": ("model-layer", "models advise"),
}

# the multi-machine and organization capabilities: heading on the machines page -> a mark the page shows under it and
# the README's "Runs on every machine" row also carries
MACHINES = {
    "Devices over ssh": "over ssh",
    "Remote Control on a server": "sampo serve",
    "Headless runs": "sampo run",
    "Every project on a machine": "sampo projects",
    "Fixes that travel with the repo": ".sampo/fixes.md",
    "Claims across machines": "sampo fleet",
    "Lessons shared between projects": "sampo share",
    "Teams and organizations": "no accounts",
}


def readme_section(text, heading, level="##"):
    m = re.search(rf"(?m)^{level} {re.escape(heading)}[^\n]*\n(.*?)(?=^{level} |\Z)", text, re.S)
    return m.group(1) if m else ""


def readme_features(text):
    """{name: the README text of that feature} for the three places the user's question names."""
    found = {}
    for row in re.findall(r"(?m)^\| \*\*(.+?)\*\* \|(.*)$", readme_section(text, "Features")):
        found[row[0]] = row[1]
    seen = readme_section(text, "Where you see it")
    seen = re.sub(r"(?s)<details>\s*<summary><b>The sampo-ui mod in detail</b></summary>.*?</details>", "", seen)
    for name, body in re.findall(r"(?m)^\*\*([^*]+?)[.:]?\*\*[.:]?(.*)$", seen):
        found[name] = body
    harness = readme_section(text, "Every harness: headless, other agents and Smith")
    for name, body in re.findall(r"(?ms)^### (.+?)\n(.*?)(?=^### |\Z)", harness):
        found[name] = f"{name}\n{body}"
    return found


def plain(page):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", page)))


def identity():
    """The git identity of whoever builds this, as lowercase terms that must never show in the page or here: each
    email, each two-word name whole, and its last word. A one-word name (a bot's) is no one's name, so it is left out."""
    out = subprocess.run(["git", "log", "-1", "--format=%an%n%ae%n%cn%n%ce"], capture_output=True, text=True, cwd=ROOT)
    cfg = [subprocess.run(["git", "config", k], capture_output=True, text=True, cwd=ROOT).stdout for k in ("user.name", "user.email")]
    terms = set()
    for line in (s.strip().lower() for s in out.stdout.splitlines() + cfg):
        if "@" in line:
            terms.add(line)
        elif len(line.split()) >= 2:
            terms.update({line, line.split()[-1]})
    return {t for t in terms if len(t) >= 5}


PII = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+|/home/\w+|/Users/\w+|[A-Za-z]:\\Users|\b\d{1,3}(?:\.\d{1,3}){3}\b|"
                 r"\b[\w-]+\.(?:local|lan|internal|home|corp|ts\.net)\b")


class Places(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp()
        r = build_copy(cls.tmp)
        if r.returncode:
            raise AssertionError(r.stdout + r.stderr)
        cls.out = os.path.join(cls.tmp, "out")
        cls.readme = read_text(README)
        cls.found = readme_features(cls.readme)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def page(self, slug):
        path = os.path.join(self.out, "features", f"{slug}.html")
        self.assertTrue(os.path.isfile(path), f"the built site has no features/{slug}.html")
        return plain(read_text(path))

    def test_every_readme_feature_has_a_place_here(self):
        missing = sorted(set(self.found) - set(PLACE))
        self.assertEqual(missing, [], "a README feature with no place in PLACE: give it a page and a mark, or a page "
                                      "in site/pages.py")
        stale = sorted(set(PLACE) - set(self.found))
        self.assertEqual(stale, [], "PLACE names a feature the README no longer has")

    def test_every_feature_is_on_its_page_and_in_the_readme_with_the_same_mark(self):
        index = read_text(os.path.join(self.out, "features", "index.html"))
        for name, (slug, mark) in sorted(PLACE.items()):
            with self.subTest(feature=name):
                self.assertIn(mark, self.found.get(name, ""), f"the README's entry for {name!r} lacks {mark!r}")
                self.assertIn(mark, self.page(slug), f"features/{slug}.html lacks {mark!r}, the mark of {name!r}")
                self.assertIn(f'href="{slug}.html"', index, f"the features index does not link {slug}")

    def test_the_machines_page_has_a_heading_for_each_capability(self):
        page = read_text(os.path.join(self.out, "features", "machines.html"))
        heads = [html.unescape(h) for h in re.findall(r"<h2>(.*?)</h2>", page)]
        text = plain(page)
        for head, mark in MACHINES.items():
            with self.subTest(capability=head):
                self.assertIn(head, heads)
                self.assertIn(mark, text)

    def test_the_readme_feature_row_names_each_capability(self):
        row = self.found.get("Runs on every machine", "")
        self.assertTrue(row, "the README's Features table has no 'Runs on every machine' row")
        for head, mark in MACHINES.items():
            with self.subTest(capability=head):
                self.assertIn(mark, row)

    def test_the_organization_level_says_plainly_what_does_not_exist(self):
        text = self.page("machines")
        for fact in ("no accounts", "no central server", "git remote"):
            self.assertIn(fact, text)
        self.assertNotRegex(text, r"(?i)enterprise|single sign-on|\bSSO\b", "an organization feature Sampo does not have")

    def test_the_new_text_names_no_person_host_or_home_path(self):
        who = identity()
        row = self.found.get("Runs on every machine", "")
        for label, text in (("machines page", self.page("machines")), ("README row", row),
                            ("this test", read_text(THIS_FILE))):
            with self.subTest(text=label):
                for hit in PII.findall(text):
                    self.fail(f"{label} holds {hit!r}")
                low = text.lower()
                for term in sorted(who):
                    self.assertNotRegex(low, rf"(?<![\w@]){re.escape(term)}(?![\w])", f"{label} names someone")


class Parse(unittest.TestCase):
    def test_the_three_places_are_read_out_of_the_readme(self):
        text = ("## Features\n\n| | a | b |\n|---|---|---|\n| **Plans** | x | `sampo queue` |\n\n## Where you see it\n\n"
                "**In Claude Code**, the mod.\n\n<details>\n<summary><b>The sampo-ui mod in detail</b></summary>\n\n"
                "**The card.** x\n\n</details>\n\n**Other agents:** `sampo agents install`\n\n"
                "## Every harness: headless, other agents and Smith\n\n### Headless on a server\n\nbody\n\n## Next\n")
        self.assertEqual(sorted(readme_features(text)), ["Headless on a server", "In Claude Code", "Other agents", "Plans"])

    def test_the_real_readme_yields_the_names_the_user_asked_about(self):
        found = readme_features(read_text(README))
        self.assertGreaterEqual(len(found), 25, sorted(found))
        for name in ("Plans", "Stays light", "In Claude Code", "Desktop app", "Headless on a server"):
            self.assertIn(name, found)


if __name__ == "__main__":
    unittest.main()
