"""T-5277. Draft diagrams from observed links in each stack, without running project commands."""
import json
from pathlib import Path
from unittest import mock

from helpers import SampoTestCase
import stackrepos
from sampo import core as c, panels, readme


class Draft(SampoTestCase):
    def test_each_stack_loads_cites_and_renders(self):
        for name in stackrepos.FIXTURES:
            with self.subTest(name=name):
                root = Path(stackrepos.build(name, self.tmp))
                plan = readme.draft(root)
                self.assertFalse(plan["reason"])
                panel, parts, _ = panels._arch(readme.scan(root, parts=True))
                facts = panel["data"]
                cites = {n["id"]: p["file"] for n, p in zip(facts["nodes"], parts)}
                for key in ("architecture", "flow"):
                    path = root / readme.DIAGRAMS / (key + ".json")
                    spec = readme.load_spec(path)
                    self.assertEqual(spec, plan[key])
                    self.assertTrue(spec["edges"])
                    self.assertEqual(set(g["id"] for g in spec["groups"]), {n["group"] for n in spec["nodes"]})
                    for n in spec["nodes"]:
                        self.assertEqual(n["file"], cites[n["id"]])
                        self.assertTrue((root / n["file"]).is_file())
                    for e in spec["edges"]:
                        self.assertIn(e, facts["edges"])
                    if key == "flow":
                        for a, b in zip(spec["edges"], spec["edges"][1:]):
                            self.assertEqual(a["to"], b["from"])
                    else:
                        self.assertEqual(spec["edges"], facts["edges"])
                    result = readme.diagram(str(root), str(path))
                    self.assertEqual(len(result["files"]), 2)
                    self.assertTrue(all(Path(f).stat().st_size for f in result["files"]))

    def test_real_command_default_preserves_edits_force_replaces(self):
        root = Path(stackrepos.build("pyapi", self.tmp))
        args = ("readme", "draft", "--root", str(root), "--json")
        made = json.loads(self.fm(*args).stdout)
        self.assertCountEqual(made["written"], ["architecture.json", "flow.json"])
        path = root / readme.DIAGRAMS / "architecture.json"
        path.write_bytes(b'{"hand":true}\r\n')
        stamp = path.stat().st_mtime_ns
        second = json.loads(self.fm(*args).stdout)
        self.assertEqual(second["written"], [])
        self.assertEqual(path.read_bytes(), b'{"hand":true}\r\n')
        self.assertEqual(path.stat().st_mtime_ns, stamp)
        self.fm(*args, "--force")
        self.assertEqual(readme.load_spec(path), made["architecture"])

    def test_empty_private_and_linked_outputs(self):
        empty = Path(self.tmp) / "blank"
        empty.mkdir()
        self.assertTrue(readme.draft(empty)["reason"])
        self.assertFalse(any(empty.iterdir()))
        root = Path(stackrepos.build("nodeq", self.tmp))
        with mock.patch.object(c, "private_terms", return_value=["redis"]):
            with self.assertRaisesRegex(ValueError, "private"):
                readme.draft(root)
        self.assertFalse((root / "docs").exists())
        (root / "docs").symlink_to(empty, target_is_directory=True)
        with self.assertRaises(OSError):
            readme.draft(root, force=True)
        self.assertFalse(any(empty.iterdir()))

    def test_linked_input_is_not_a_citation(self):
        linked = Path(self.tmp) / "linked"
        linked.mkdir()
        (linked / "app.py").symlink_to(Path(stackrepos.build("pyapi", self.tmp)) / "app" / "main.py")
        self.assertTrue(readme.draft(linked)["reason"])
        self.assertFalse((linked / "docs").exists())
