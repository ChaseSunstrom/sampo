"""T-12983: the research note on the four shared plugins and the design skills names each plugin, cites its URL, files its
gap tasks by id, keeps Agent Reach to site terms and official APIs with no bypass wording, and states the login rule once,
in the Agent Reach section."""
import glob
import os
import re
import unittest

from helpers import PLUGIN, read_text

NOTE = os.path.join(os.path.dirname(PLUGIN), "research", "plugins-20261212.md")
PLUGINS = ("ponytail", "unslop", "egm", "agent reach", "kowalski", "impeccable", "taste", "frontend-design",
           "ui-ux-pro-max")
LOGIN_RULE = ("login channels drive only a browser the user is already signed into; no cookie export, no profile copy, "
              "nothing that bypasses logins, paywalls or anti-bot measures")
ID = re.compile(r"T-\d{4,5}")
BYPASS = re.compile(r"(?i)bypass (login|captcha|anti-bot)|evad|circumvent")


def table_rows(text):
    """Yield (header, cells) for each data row of each markdown table in the note."""
    header = None
    for line in text.splitlines():
        if not line.startswith("|"):
            header = None
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if all(re.fullmatch(r":?-{3,}:?", c) for c in cells):
            continue
        if header is None:
            header = cells
            continue
        yield header, cells


def filed_section_ids(text):
    """The task ids listed under '## Filed gap tasks', one '- T-NNNNN:' line each."""
    section = text.split("## Filed gap tasks", 1)[1].split("\n## ", 1)[0]
    return set(re.findall(r"^- (T-\d{4,5})", section, re.M))


def missing_task_files(ids, root):
    """The ids with no brief file under root/.sampo: tasks/ID-*.md, or archive/ (in any month) for a closed task."""
    return sorted(i for i in ids if not (glob.glob(os.path.join(root, ".sampo", "tasks", f"{i}-*.md"))
                                         or glob.glob(os.path.join(root, ".sampo", "archive", "**", f"{i}-*.md"),
                                                      recursive=True)))


class PluginResearchNote(unittest.TestCase):
    def setUp(self):
        self.text = read_text(NOTE)

    def test_note_is_not_empty(self):
        self.assertTrue(self.text.strip())

    def test_note_names_each_plugin(self):
        lower = self.text.lower()
        for name in PLUGINS:
            self.assertIn(name, lower, f"the note names no {name}")

    def test_note_cites_urls(self):
        urls = re.findall(r"https://[^\s|)]+", self.text)
        self.assertGreaterEqual(len(set(urls)), 8, "the note cites too few source URLs")

    def test_note_files_gap_tasks_by_id(self):
        filed = filed_section_ids(self.text)
        self.assertGreaterEqual(len(filed), 6, "the filed-tasks section lists too few task ids")

    def test_every_filed_cell_names_a_listed_id(self):
        filed = filed_section_ids(self.text)
        problems = []
        for header, cells in table_rows(self.text):
            self.assertEqual(len(cells), len(header), f"a table row has {len(cells)} cells under {header}")
            row = " | ".join(cells)
            named = set(ID.findall(cells[header.index("Filed")])) if "Filed" in header else set()
            if "Filed" in header and named and not named <= filed:
                problems.append(f"Filed names an unlisted id: {row}")
            if "Gap" in header and cells[header.index("Gap")].startswith("Gap") and not named:
                problems.append(f"a Gap row files no task: {row}")
            if any("Unverified" in c for c in cells) and not named and "not worth having:" not in row:
                problems.append(f"an Unverified row has neither a task nor 'not worth having:': {row}")
        self.assertEqual(problems, [], "\n".join(problems))

    def test_agent_reach_is_site_terms_or_official_api(self):
        self.assertRegex(self.text, r"(?i)site terms|official API")

    def test_login_rule_is_stated_in_the_agent_reach_section(self):
        section = self.text.split("## Agent Reach", 1)[1].split("\n## ", 1)[0]
        self.assertIn(LOGIN_RULE, section, "the Agent Reach section must state the login rule")

    def test_note_has_no_bypass_wording(self):
        self.assertIsNone(BYPASS.search(self.text), "the note uses bypass, evade or circumvent wording")

    def test_every_filed_gap_task_has_a_task_file(self):
        root = os.path.dirname(PLUGIN)
        ids = filed_section_ids(self.text)
        missing = missing_task_files(ids, root)
        if missing == sorted(ids):  # the public tree keeps an old snapshot of the task files, or none
            self.skipTest("this checkout has none of the note's task files")
        self.assertEqual(missing_task_files(ids, root), [], "a filed id has no task file")

    def test_the_task_file_lookup_reports_a_made_up_id(self):
        self.assertEqual(missing_task_files({"T-99999"}, os.path.dirname(PLUGIN)), ["T-99999"])

    def test_the_bypass_pattern_matches_circumvent(self):
        self.assertIsNotNone(BYPASS.search("the lane would circumvent the login wall"))


if __name__ == "__main__":
    unittest.main()
