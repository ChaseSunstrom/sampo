"""T-3670: the big-file Read refusal is a short note (Claude Code prints it as an error block) and allow_large goes ahead."""
import os
import unittest

from helpers import ForemanTestCase

from sampo import hooks


class OutlineFirst(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")

    def read(self, n_defs, **extra):
        path = os.path.join(self.tmp, f"big{n_defs}.py")
        with open(path, "w") as f:
            for i in range(n_defs):
                f.write(f"def function_number_{i}():\n    return {i}\n\n\n" + "# pad\n" * 3)
            f.write("# x\n" * 600)
        return hooks._non_source_outline({"session_id": "s1", "tool_input": {"file_path": path, **extra}})

    def test_denial_is_at_most_eight_short_lines(self):
        for n in (3, 200):
            msg = self.read(n)
            self.assertTrue(msg)
            lines = msg.splitlines()
            self.assertLessEqual(len(lines), 8, msg)
            self.assertTrue(all(len(x) <= 160 for x in lines), msg)
            self.assertIn("function_number_0", msg)
        self.assertIn("more", msg)

    def test_allow_large_goes_ahead(self):
        self.assertIsNone(self.read(5, allow_large=True))

    def budget(self, path, **extra):
        return hooks._context_budget({"session_id": "s1", "cwd": self.tmp, "tool_input": {"file_path": path, **extra}})

    def big(self, name):
        path = os.path.join(self.tmp, name)
        with open(path, "w") as f:
            f.write("x = 1\n" * 700)
        return path

    def test_symlink_to_big_source_is_refused(self):
        # T-6182: the gate reads the file the name resolves to, not the name as typed
        target = self.big("huge.py")
        link = os.path.join(self.tmp, "notes.txt")
        os.symlink(target, link)
        self.assertIsNotNone(self.budget(link), "a symlink named notes.txt must not dodge the source gate")

    def test_relative_path_resolves_under_the_call_cwd(self):
        self.big("rel.py")
        self.assertIsNotNone(self.budget("rel.py"), "a relative path is read under the call's cwd")

    def test_home_path_is_expanded(self):
        from unittest import mock
        self.big("home.py")
        with mock.patch.dict(os.environ, {"HOME": self.tmp}):
            self.assertIsNotNone(self.budget("~/home.py"), "~ is expanded before the file is read")

    def test_extension_missing_from_the_old_list_is_refused(self):
        for name in ("huge.zig", "huge.dart", "huge.vue", "huge.svelte", "huge.sql", "huge.hh"):
            self.assertIsNotNone(self.budget(self.big(name)), name)


if __name__ == "__main__":
    unittest.main()
