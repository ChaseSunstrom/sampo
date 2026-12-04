"""T-6488: the repo ships under Apache-2.0: an unmodified LICENSE and a NOTICE at the root, a license field in each
package's metadata, a README line, and the ported MIT files keep their own licences (THIRD_PARTY_LICENSES.md)."""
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
              "plugins/foreman-design/.claude-plugin/plugin.json")
CARGO = "plugin/native/crates/sampo-fast/Cargo.toml"


def read(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as fh:
        return fh.read()


class License(ForemanTestCase):
    def test_root_license_is_apache_2_open_class(self):
        text = read("LICENSE")
        head = [l.strip() for l in text.splitlines() if l.strip()][:2]
        self.assertEqual(head, ["Apache License", "Version 2.0, January 2004"])
        self.assertEqual(lib._licence_class(text), "open")
        self.assertIn("END OF TERMS AND CONDITIONS", text)
        self.assertNotIn("Permission is hereby granted, free of charge", text)  # no MIT text as the root licence

    def test_license_carries_the_patent_grant(self):
        text = re.sub(r"\s+", " ", read("LICENSE"))
        self.assertIn("3. Grant of Patent License. Subject to the terms and conditions of this License, each "
                      "Contributor hereby grants to You a perpetual, worldwide, non-exclusive, no-charge, "
                      "royalty-free, irrevocable", text)
        self.assertIn("4. Redistribution.", text)
        self.assertIn("NOTICE text file", text)

    def test_notice_names_the_project_and_the_third_party_record(self):
        text = read("NOTICE")
        self.assertIn("Sampo", text)
        self.assertIn("Copyright", text)
        self.assertIn("Sampo contributors", text)
        self.assertIn(THIRD_PARTY, text)
        self.assertTrue(os.path.isfile(os.path.join(ROOT, THIRD_PARTY)))

    def test_metadata_carries_the_license(self):
        for rel in JSON_FILES:
            self.assertEqual(json.loads(read(rel)).get("license"), "Apache-2.0", rel)
        self.assertRegex(read(CARGO), r'(?m)^license = "Apache-2\.0"$')
        self.assertEqual(len(re.findall(r"(?m)^license\b", read(CARGO))), 1)

    def test_readme_has_one_licence_line_linking_license(self):
        lines = [l for l in read("README.md").splitlines() if re.search(r"\[[^\]]*\]\(LICENSE\)", l)]
        self.assertEqual(len(lines), 1, lines)
        self.assertIn("Apache-2.0", lines[0])
        self.assertIn("(plugin/THIRD_PARTY_LICENSES.md)", lines[0])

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
