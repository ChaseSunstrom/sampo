"""T-10638: `sampo rules PATH...` prints, per path, the repo-shape rules the path touches (read from the shape tests by their
syntax trees); a test fails when a structured rule in a repo-shape module has no index entry."""
import json
import os
import re
import shutil
import tempfile
import unittest

from helpers import PLUGIN, SampoTestCase

from sampo import core as c
from sampo import rules

ROOT = os.path.dirname(PLUGIN)


def ids(hits):
    return {h["id"]: h for h in hits}


class PathRules(SampoTestCase):
    def test_a_lib_file_that_runs_the_suite_names_closure_reuse_with_its_sites(self):
        got = ids(rules.touches("plugin/lib/sampo/fastmerge.py", ROOT))
        hit = got["test_run.ClosureReuse"]
        self.assertEqual(hit["kind"], "origin-sites")
        self.assertEqual(hit["sites"], {"_run": "land", "_run_trunk": "probe", "_shape_at": "probe"})
        self.assertIn("test_run.py", hit["edit"])

    def test_a_file_with_a_new_env_literal_names_envclassified_and_operator_switches(self):
        text = 'import os\nx = os.environ.get("SAMPO_BRAND_NEW_SWITCH")\ny = os.environ.get("SAMPO_LOAD_GATE")\n'
        hit = ids(rules.touches("plugin/lib/sampo/fastmerge.py", ROOT, text=text))["test_run.EnvClassified"]
        self.assertFalse(hit["owed"], "T-12264: a new name is kept from the tests with no entry")
        self.assertEqual(hit["unclassified"], ["BRAND_NEW_SWITCH"])
        self.assertIn("no entry needed", hit["note"])
        self.assertIn("OPERATOR_SWITCHES", hit["edit"])
        self.assertIn("HARNESS_ENV", hit["edit"])
        self.assertFalse(ids(rules.touches("plugin/lib/sampo/fastmerge.py", ROOT, text="x = 1\n")).get("test_run.EnvClassified"))
        fine = ids(rules.touches("plugin/lib/sampo/fastmerge.py", ROOT, text='e("SAMPO_LOAD_GATE")'))["test_run.EnvClassified"]
        self.assertFalse(fine["owed"], "a classified name is listed, not owed")

    def test_a_new_module_names_rename_aliases_and_plugin_files_with_what_it_owes(self):
        got = ids(rules.touches("plugin/lib/sampo/zz_brand_new.py", ROOT, text="x = 1\n"))
        self.assertTrue(got["test_rename_aliases.RenameAliases"]["owed"])
        self.assertEqual(got["test_rename_aliases.RenameAliases"]["shim"], "plugin/lib/fmzz_brand_new.py")
        self.assertTrue(got["test_docs.PluginFiles"]["owed"])
        self.assertIn("MASTER.md", got["test_docs.PluginFiles"]["note"])
        done = ids(rules.touches("plugin/lib/sampo/rules.py", ROOT))
        self.assertFalse(done["test_rename_aliases.RenameAliases"]["owed"], "this module has its shim")
        self.assertFalse(done["test_docs.PluginFiles"]["owed"], "this module has its bullet and its shard line")

    def test_a_renamed_module_needs_only_its_actual_legacy_import(self):
        hit = ids(rules.touches("plugin/lib/sampo/rune.py", ROOT))["test_rename_aliases.RenameAliases"]
        self.assertFalse(hit["owed"])
        self.assertEqual(hit["shim"], "plugin/lib/fmgenesis.py")

    def test_all_public_modules_have_a_linked_entry(self):
        rule = rules._master(lambda name: rules._tree(ROOT, name))
        missing = {}
        for filename in sorted(os.listdir(os.path.join(PLUGIN, "lib", "sampo"))):
            hit = rules._touch_master(rule, rules.LIB + filename, None, ROOT)
            if hit and hit["owed"]:
                missing[filename] = hit["note"]
        self.assertEqual(missing, {})

    def test_only_a_module_bullet_in_the_linked_shard_counts(self):
        from pathlib import Path
        with tempfile.TemporaryDirectory() as root:
            folder = Path(root, "docs", "map")
            folder.mkdir(parents=True)
            Path(root, "MASTER.md").write_text("# Map\n### plugin/lib modules\n"
                "- `sampo/mod.py` [map](docs/map/files-lib-1.md)\n")
            linked = folder / "files-lib-1.md"
            linked.write_text("- `sampo/other.py` mentions `sampo/mod.py`\n")
            (folder / "files-lib-2.md").write_text("- `sampo/mod.py` in the wrong shard\n")
            rule = rules._master(lambda name: rules._tree(ROOT, name))
            def check():
                return rules._touch_master(dict(rule), "plugin/lib/sampo/mod.py", None, root)
            self.assertTrue(check()["owed"])
            linked.write_text("- `sampo/mod.py` the right entry\n")
            self.assertFalse(check()["owed"])
            linked.write_text("- `fmmod` an older entry\n")
            self.assertFalse(check()["owed"])
            Path(root, "MASTER.md").write_text("# Map\n### plugin/lib modules\n- `fmmod`\n")
            self.assertTrue(check()["owed"])

    def test_the_shim_text_is_what_the_alias_test_matches(self):
        import test_rename_aliases as t
        self.assertRegex(rules.SHIM_TEXT.format(n="zzz"), t.SHIM)
        self.assertEqual([k for k, v in t.shims().items() if v is None], [])

    def test_a_cut_list_without_its_count_is_owed(self):
        bad = ids(rules.touches("plugin/lib/sampo/x.py", ROOT, text='print(", ".join(names[:5]))\n'))["test_left_out.LeftOut"]
        self.assertTrue(bad["owed"])
        good = ids(rules.touches("plugin/lib/sampo/x.py", ROOT, text='print(c.joinmore(names, 5), ", ".join(names[:5]))  # len(\n'))
        self.assertFalse(good["test_left_out.LeftOut"]["owed"])

    def test_the_map_files_and_the_mirrored_hook_files_name_their_rules(self):
        size = ids(rules.touches("MASTER.md", ROOT))["test_docs.MapShards"]
        self.assertFalse(size["owed"])
        big = ids(rules.touches("docs/map/files-lib-1.md", ROOT, text="x" * 91000 + "\n"))["test_docs.MapShards"]
        self.assertTrue(big["owed"])
        fast = ids(rules.touches("plugin/lib/sampo/hooks.py", ROOT))["test_fast_equiv.Passthrough"]
        self.assertIn("hooks._run", fast["mirrored"])
        spell = next(h for h in rules.touches("README.md", ROOT, text="run `fm task new`\n") if h["kind"] == "fm-spelling")
        self.assertTrue(spell["owed"])

    def test_a_path_outside_the_repo_touches_nothing_and_reads_nothing(self):
        self.assertEqual(rules.touches("/etc/passwd", ROOT), [])
        self.assertEqual(rules.touches("../../../etc/passwd", ROOT), [])
        self.assertIsNone(rules._text(ROOT, "../x", None))

    def test_a_new_excuse_site_that_ignores_the_lanes_own_tests_is_owed(self):
        """T-10828: test_train.ExcuseSitesKnownRed has an index entry: a lib file in its set with an unplaced excuse site is owed."""
        text = "def forgive_it(x):\n    return x.known_red\n\ndef fine(x):\n    return x.known_red and is_own_test(x)\n"
        hit = ids(rules.touches("plugin/lib/sampo/train.py", ROOT, text=text))["test_train.ExcuseSitesKnownRed"]
        self.assertTrue(hit["owed"])
        self.assertEqual(hit["unplaced"], ["forgive_it"])
        self.assertIn("ALLOW", hit["edit"])
        ok = ids(rules.touches("plugin/lib/sampo/train.py", ROOT, text="def f(x):\n    return 1\n"))["test_train.ExcuseSitesKnownRed"]
        self.assertFalse(ok["owed"])
        self.assertNotIn("test_train.ExcuseSitesKnownRed", ids(rules.touches("plugin/lib/sampo/fastmerge.py", ROOT, text=text)))
        self.assertNotIn("test_train.ExcuseSitesKnownRed", ids(rules.touches("plugin/lib/sampo/train.py", ROOT, text="def (:\n")))

    def test_a_new_path_to_a_trunk_in_no_table_is_owed_and_a_placed_one_is_not(self):
        """T-10828: test_train.EveryPathToTrunkIsReviewed has an index entry: a call site of a merge in no GATED or ALLOWED table is owed."""
        text = "def sneak(p):\n    land_holds(p)\n\ndef _merge_in(p):\n    run(['git', 'merge', '--ff-only', 'x'])\n"
        hit = ids(rules.touches("plugin/lib/sampo/train.py", ROOT, text=text))["test_train.EveryPathToTrunkIsReviewed"]
        self.assertTrue(hit["owed"])
        self.assertEqual(hit["unplaced"], ["sneak"])
        self.assertEqual(hit["sites"], ["_merge_in", "sneak"])
        self.assertIn("GATED", hit["edit"])
        placed = ids(rules.touches("plugin/lib/sampo/train.py", ROOT, text="def _merge_in(p):\n    land_holds(p)\n"))
        self.assertFalse(placed["test_train.EveryPathToTrunkIsReviewed"]["owed"])
        self.assertNotIn("test_train.EveryPathToTrunkIsReviewed", ids(rules.touches("plugin/lib/sampo/zz_none.py", ROOT, text="x = 1\n")))

    def test_an_unrelated_file_touches_no_rule(self):
        self.assertEqual(rules.touches("plugin/tests/helpers.py", ROOT), [])


class Verb(SampoTestCase):
    def test_the_verb_prints_per_path_and_json_gives_the_same(self):
        path = os.path.join(ROOT, "plugin", "lib", "sampo", "fastmerge.py")
        r = self.fm("rules", path)
        self.assertEqual(r.returncode, 0)
        self.assertIn("test_run.ClosureReuse", r.stdout)
        self.assertIn("_run (land)", r.stdout)
        data = json.loads(self.fm("rules", path, "--json").stdout)
        (key,) = data
        self.assertTrue(key.endswith("fastmerge.py") or key == "plugin/lib/sampo/fastmerge.py")
        self.assertEqual({h["id"] for h in data[key]}, {"test_run.ClosureReuse", "test_rename_aliases.RenameAliases",
                                                         "test_docs.PluginFiles", "test_train.EveryPathToTrunkIsReviewed"})

    def test_a_new_module_path_that_is_not_there_yet_counts(self):
        r = self.fm("rules", os.path.join(ROOT, "plugin", "lib", "sampo", "zz_brand_new.py"))
        self.assertEqual(r.returncode, 0)
        for want in ("test_rename_aliases.RenameAliases", "test_docs.PluginFiles", "OWED"):
            self.assertIn(want, r.stdout)

    def test_a_path_with_no_rule_says_so_and_no_path_is_a_usage_error(self):
        r = self.fm("rules", os.path.join(ROOT, "plugin", "tests", "helpers.py"))
        self.assertIn("touches no shape rule", r.stdout)
        self.assertNotEqual(self.fm("rules", check=False).returncode, 0)


class Complete(unittest.TestCase):
    def test_one_read_per_module_including_completeness_and_no_stale_trees(self):
        from unittest import mock
        root = self._copy()
        with mock.patch.object(rules, "_tree", wraps=rules._tree) as read:
            self.assertEqual(rules.unindexed(root), [])
            looked = [call.args[1] for call in read.call_args_list]
        self.assertEqual(sorted(looked), sorted(set(looked)))
        self.assertTrue({"test_hooks", "test_train", "test_docs", "test_canary"} <= set(looked))
        with open(os.path.join(root, "plugin", "tests", "test_docs.py"), "a") as f:
            f.write("\nEXTRA_SCAN_LIST = ('x.py', 'y.py')\n")
        self.assertTrue(any("test_docs.EXTRA_SCAN_LIST" in row for row in rules.unindexed(root)))

    def test_every_structured_rule_in_a_repo_shape_module_has_an_index_entry(self):
        self.assertEqual(rules.unindexed(), [])

    def test_every_repo_shape_entry_has_a_rule(self):
        got = {(r["module"], r["class"]) for r in rules.index()}
        for name in c.REPO_SHAPE:
            mod, _, cls = name.partition(".")
            self.assertTrue(any(m == mod and (not cls or k == cls) for m, k in got), name)

    def _copy(self, edit=None):
        """A tree of the shape tests (and run.py) under tmp, `edit(module, text)` giving each file's text."""
        tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, tmp, True)
        os.makedirs(os.path.join(tmp, "plugin", "tests"))
        for mod in sorted(set(c.repo_shape_modules()) | {n.partition(".")[0] for n in c.repo_shape_classes()} | {"run", "test_lane_train"}):  # T-10828: test_train's two classes
            with open(os.path.join(PLUGIN, "tests", mod + ".py"), encoding="utf-8") as f:
                text = f.read()
            with open(os.path.join(tmp, "plugin", "tests", mod + ".py"), "w", encoding="utf-8") as f:
                f.write(edit(mod, text) if edit else text)
        return tmp

    def test_accept_scans_follow_canary_exports_without_pulling_whole_modules(self):
        scans = {"test_core.LazyPatterns": "plugin/lib/sampo/core.py",
                 "test_hooks.StageClock": "plugin/lib/sampo/hooks.py",
                 "test_playbook_check.Repo": "plugin/skills/playbooks/references/build/foo.md"}
        index = rules.index()
        for name, path in scans.items():
            module, case = name.split(".")
            self.assertNotIn(module, c.repo_shape_modules())
            self.assertIn(name, c.repo_shape_classes())
            self.assertIn(name, ids(rules.touches(path, ROOT, index)))
            self.assertNotIn(name, ids(rules.touches("plugin/lib/sampo/eta.py", ROOT, index)))
        root = self._copy(lambda m, t: t.replace("StageClock", "LostClock") if m == "test_canary" else t)
        self.assertTrue(any("test_hooks.StageClock" in x for x in rules.unindexed(root)))

    def test_the_pipeline_canary_depends_on_its_export_and_its_tests(self):
        hit = ids(rules.touches("plugin/lib/sampo/train.py", ROOT))["test_canary.PipelineCanary"]
        self.assertIn("test_canary", hit["edit"])
        self.assertIn("review", hit["requirement"])
        self.assertTrue(hit["test"].startswith("test_canary_"))
        self.assertNotIn("test_canary.PipelineCanary", ids(rules.touches("plugin/lib/sampo/eta.py", ROOT)))
        for changed in ("test_canary", "test_lane_train"):
            with self.subTest(changed=changed):
                root = self._copy(lambda m, t: t.replace("PipelineCanary", "Missing") if m == changed else t)
                self.assertTrue(any("test_canary" in x for x in rules.unindexed(root)))

    def test_a_copy_of_the_tests_is_complete_and_a_new_table_of_names_is_named(self):
        self.assertEqual(rules.unindexed(self._copy()), [])
        added = rules.unindexed(self._copy(lambda m, t: t + '\nNEW_RULE_LIST = ("a.py", "b.py")\n' if m == "test_docs" else t))
        self.assertEqual(len(added), 1, added)
        self.assertIn("test_docs.NEW_RULE_LIST", added[0])

    def test_a_rule_whose_list_moved_is_named_not_dropped_silently(self):
        moved = rules.unindexed(self._copy(lambda m, t: t.replace("WATCHED", "WATCHING") if m == "test_fast_equiv" else t))
        self.assertTrue(any("fast" in line for line in moved), moved)
        gone = rules.unindexed(self._copy(lambda m, t: t.replace("class EnvClassified", "class EnvChecked") if m == "test_run" else t))
        self.assertTrue(any("test_run.EnvClassified" in line for line in gone), gone)

    def test_a_not_a_rule_entry_for_a_table_that_is_gone_is_named(self):
        got = rules.unindexed(self._copy(lambda m, t: t.replace("OWN_REFERENCES", "OWN_REFS") if m == "test_docs" else t))
        self.assertTrue(any("OWN_REFERENCES" in line and "gone" in line for line in got), got)

    def test_the_extractors_read_the_trees_and_run_no_test_module(self):
        import sys
        before = {m for m in ("test_fast_equiv", "test_rename_scan") if m in sys.modules}
        rules.index()
        self.assertEqual({m for m in ("test_fast_equiv", "test_rename_scan") if m in sys.modules}, before)

    def test_the_index_keeps_the_env_literal_pattern_the_test_holds(self):
        env = next(r for r in rules.index() if r["kind"] == "env-switch")
        self.assertTrue(re.search(env["pattern"], '"SAMPO_X"'))
        self.assertEqual(env["dirs"], ["lib", "hooks", "bin"])


if __name__ == "__main__":
    unittest.main()
