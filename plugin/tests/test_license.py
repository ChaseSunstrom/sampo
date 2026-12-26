"""T-6488, T-11510: the repo ships under the PolyForm Noncommercial License 1.0.0 (the user, 2026-12-07: free for
personal and open-source use, companies pay): an unmodified LICENSE, a NOTICE with its Required Notice line,
COMMERCIAL.md saying who needs a paid license and how to ask, a license field in each package's metadata, a README
line, and the ported MIT files keep their own licences (THIRD_PARTY_LICENSES.md)."""
import glob
import json
import os
import re
import unittest

from helpers import PLUGIN, ForemanTestCase

from sampo import lib

ROOT = os.path.dirname(PLUGIN)
THIRD_PARTY = "plugin/THIRD_PARTY_LICENSES.md"
JSON_FILES = ("plugin/.claude-plugin/plugin.json", "mods/sampo-ui/.claude-plugin/plugin.json",
              "plugins/sampo-design/.claude-plugin/plugin.json")
CARGO = "plugin/native/crates/sampo-fast/Cargo.toml"
SPDX = "PolyForm-Noncommercial-1.0.0"


def read(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as fh:
        return fh.read()


class License(ForemanTestCase):
    def test_root_license_is_polyform_noncommercial_unmodified(self):
        text = read("LICENSE")
        head = [l.strip() for l in text.splitlines() if l.strip()][:2]
        self.assertEqual(head, ["# PolyForm Noncommercial License 1.0.0",
                                "<https://polyformproject.org/licenses/noncommercial/1.0.0>"])
        for part in ("## Acceptance", "## Noncommercial Purposes", "## Personal Uses", "## Noncommercial Organizations",
                     "## Patent Defense", "## No Liability", "## Definitions"):
            self.assertIn(part, text)
        self.assertNotIn("Apache License", text)
        self.assertEqual(lib._licence_class(text), "source-available", "not an open licence: companies need a paid one")

    def test_notice_carries_the_required_notice_and_the_third_party_record(self):
        text = read("NOTICE")
        self.assertRegex(text, r"(?m)^Required Notice: Copyright \d{4} the Sampo contributors")
        self.assertIn("PolyForm Noncommercial License 1.0.0", text)
        self.assertIn("COMMERCIAL.md", text)
        self.assertIn(THIRD_PARTY, text)
        self.assertNotIn("Apache", text)
        self.assertTrue(os.path.isfile(os.path.join(ROOT, THIRD_PARTY)))
        self.assertIn("PolyForm Noncommercial License 1.0.0", read(THIRD_PARTY).split("\n\n")[1])

    def test_commercial_page_says_who_pays_and_how_to_ask_with_no_private_contact(self):
        text = read("COMMERCIAL.md")
        self.assertIn("(LICENSE)", text)
        self.assertIn("company", text)
        self.assertIn('"Commercial license"', text)
        self.assertRegex(text, r"https://github\.com/[\w.-]+/[\w.-]+/issues")
        self.assertNotRegex(text, r"[\w.+-]+@[\w-]+\.[\w.]+", "no email address: requests come through the repo")

    def test_metadata_carries_the_license(self):
        for rel in JSON_FILES:
            self.assertEqual(json.loads(read(rel)).get("license"), SPDX, rel)
        self.assertRegex(read(CARGO), rf'(?m)^license = "{re.escape(SPDX)}"$')
        self.assertEqual(len(re.findall(r"(?m)^license\b", read(CARGO))), 1)

    def test_readme_has_one_licence_line_linking_license(self):
        lines = [l for l in read("README.md").splitlines() if re.search(r"\[[^\]]*\]\(LICENSE\)", l)]
        self.assertEqual(len(lines), 1, lines)
        self.assertIn("PolyForm Noncommercial License 1.0.0", lines[0])
        self.assertIn("(plugin/THIRD_PARTY_LICENSES.md)", lines[0])
        self.assertIn("(COMMERCIAL.md)", read("README.md"))
        self.assertNotIn("Apache-2.0", read("README.md").split("## License", 1)[1])

    def test_ported_files_keep_their_own_licence(self):
        third = read(THIRD_PARTY)
        self.assertIn("MIT License", third)
        self.assertIn("Copyright (c) 2026 Affaan Mustafa", third)
        self.assertIn("Copyright (c) 2025 Jesse Vincent", third)
        self.assertIn("keep their own", third)
        for rel, who in (("plugin/skills/playbooks/references", "Affaan Mustafa"),
                         ("plugin/skills/intake/references", "Jesse Vincent")):
            ported = {}
            for f in glob.glob(os.path.join(ROOT, rel, "**", "*.md"), recursive=True):
                with open(f, encoding="utf-8") as fh:
                    first = fh.readline()
                if first.startswith("<!-- Ported from"):  # the header comment on line 1
                    ported[f] = first
            self.assertTrue(ported, rel)
            for f, head in ported.items():
                self.assertIn("MIT License, Copyright", head, f)
                self.assertIn(who, head, f)
                self.assertIn(THIRD_PARTY, head, f)


if __name__ == "__main__":
    unittest.main()
