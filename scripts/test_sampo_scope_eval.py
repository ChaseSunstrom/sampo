from types import SimpleNamespace as NS
from unittest import TestCase

import sampo_scope_eval as bench


class ScopeEval(TestCase):
    def test_complete_groups_and_dangling_old_headers_are_distinct(self):
        names = ["src/a.py", "tests/test_a.py"]
        visible, dangling = bench.visible("\n".join(names) + "\nAdditional files by directory (truncated)")
        self.assertTrue(dangling)
        self.assertEqual(visible, names)
        paths = [f"root{i%5}/file{i}.py" for i in range(400)]
        grouped = bench.serve._group_files(paths)
        shown, dangling = bench.visible(grouped)
        self.assertFalse(dangling)
        self.assertCountEqual(paths, shown)

    def test_production_listing_never_promises_missing_directory_data(self):
        paths = [f"root{i%5}/module{i}.py" for i in range(1000)]
        listing = bench.serve._group_files(paths)
        for context, expected in ((4096, paths[:24]), (32768, paths)):
            seen, dangling, cap, estimate = bench.window(NS(request="Repair the worker."), listing, context)
            self.assertFalse(dangling)
            self.assertGreaterEqual(cap, 1024)
            self.assertLessEqual(estimate + cap + bench.models.OUTPUT_MARGIN, context)
            self.assertCountEqual(seen, expected)

    def test_small_window_recovers_only_explicit_unambiguous_paths_after_the_prefix(self):
        leading = [f"lib/often{i}.py" for i in range(24)]
        more = ["notes/changes.md", "a/common.py", "b/common.py", "tests/test_queue.py",
                ".sampo/tasks/private.md", "other/changes.md", "vendor/thing.py", "src/unique.ts"]
        paths = leading + more + [f"lib/other{i}.py" for i in range(900)]
        request = ("Fix src/unique.ts and notes/changes.md. Check test_queue.Test.test_pause and common.py, "
                   "absent.py, vendor/thing.py, private.md")
        seen, dangling, cap, estimated = bench.window(NS(request=request), bench.serve._group_files(paths), 4096)
        self.assertEqual(seen[:24], leading)
        self.assertCountEqual(seen[24:], ["src/unique.ts", "notes/changes.md", "tests/test_queue.py"])
        self.assertFalse(dangling)
        self.assertGreaterEqual(cap, 1024)
        self.assertLessEqual(estimated + cap + bench.models.OUTPUT_MARGIN, 4096)

    def test_many_named_paths_are_bounded_and_a_malformed_group_cannot_add_text(self):
        paths = [f"src/module{i}.py" for i in range(900)]
        request = " ".join(paths[24:50])
        listed = bench.serve._group_files(paths)
        seen, _, _, _ = bench.window(NS(request=request), listed, 4096)
        self.assertEqual(paths[:32], seen)
        for bad in ('{"src/":null}', '{"src/":["../module30.py"]}', '{"":['):
            group = listed.rpartition("\n")[0] + "\n" + bad.ljust(30000)
            seen, dangling, _, _ = bench.window(NS(request=request), group, 4096)
            self.assertFalse(dangling)
            self.assertEqual(paths[:24], seen)

    def test_small_window_retains_ranked_files_and_answer_budget(self):
        paths = [f"src/long/subfolder{i%8}/module_{i:04d}.py" for i in range(1100)]
        listing = bench.packed(paths)
        seen, dangling, cap, estimate = bench.window(NS(request="Repair the worker."), listing, 4096)
        self.assertFalse(dangling)
        self.assertGreaterEqual(cap, 1024)
        self.assertLessEqual(estimate + cap + bench.models.OUTPUT_MARGIN, 4096)
        self.assertCountEqual(seen, paths[:120])
