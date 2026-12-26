"""T-5298. Every tracked path that still says foreman is a link to its Sampo twin, listed here with the reason it stays."""
from pathlib import Path
import json
import subprocess
import unittest


ROOT = Path(__file__).resolve().parents[2]
LINKS = {
    "mods/foreman-ui": "sampo-ui",
    "plugin/rules/foreman.md": "sampo.md",
    "plugins/foreman-design": "sampo-design",  # an install made before the rename names this folder (T-5294)
    "site/assets/foreman.svg": "../../design/sampo/logo/icon-16.svg",  # published URL
}


def old_paths():
    """Git's index also includes files outside a sparse checkout."""
    def git(*args):
        return subprocess.check_output(["git", *args], cwd=ROOT).decode("utf-8", "surrogateescape")

    out = {}
    for line in git("ls-files", "--stage", "-z", "--", ".", ":(exclude).sampo").split("\0"):
        if not line:
            continue
        meta, name = line.split("\t", 1)
        if "foreman" not in name.casefold():
            continue
        mode, blob, stage = meta.split()
        if stage != "0":
            raise AssertionError(f"unmerged path {name}")
        out[name] = git("cat-file", "blob", blob) if mode == "120000" else None
    return out


def violations(paths):
    return sorted(name for name in paths.keys() | LINKS.keys()
                  if name not in paths or name not in LINKS or paths[name] != LINKS[name])


class Layout(unittest.TestCase):
    def test_no_unreviewed_old_path_or_changed_link(self):
        self.assertEqual(violations(old_paths()), [])
        self.assertTrue((ROOT / "mods/sampo-ui/tests/sampo-ui.test.tsx").is_file())

    def test_the_design_plugin_the_style_and_the_theme_are_there_under_their_new_names(self):  # T-5294, T-5295
        design = ROOT / "plugins/sampo-design"
        self.assertFalse(design.is_symlink())
        self.assertEqual(json.loads((design / ".claude-plugin/plugin.json").read_text())["name"], "sampo-design")
        for name in ("design-extract", "directions", "ui-design"):
            self.assertTrue((design / "skills" / name / "SKILL.md").is_file(), name)
        self.assertTrue((ROOT / "plugins/foreman-design/skills/ui-design/SKILL.md").is_file())
        self.assertEqual(json.loads((ROOT / "plugin/themes/sampo.json").read_text())["name"], "Sampo")
        self.assertTrue((ROOT / "plugin/output-styles/sampo.md").is_file())

    def test_new_file_copy_and_retargeted_alias_are_all_detected(self):
        paths = {**LINKS, "extra/Foreman.txt": None, "mods/foreman-ui": None,
                 "plugin/rules/foreman.md": "different.md"}
        self.assertEqual(violations(paths), ["extra/Foreman.txt", "mods/foreman-ui", "plugin/rules/foreman.md"])
