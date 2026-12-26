"""T-7928, T-8591: an Edit whose old_string occurs twice or more, with replace_all off, is refused before Claude Code tries it,
with the count. A file outside the project (also through a link inside it) is never counted: the count is an oracle."""
import os
import shutil
import tempfile
import unittest

import helpers  # noqa: F401 — puts the library on the path


class EditCountDeny(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = os.path.realpath(self.tmp.name)
        self.outside = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.outside, True)

    def pl(self, old, fp="a.txt", **extra):
        ti = {"file_path": fp, "old_string": old}
        ti.update(extra)
        return {"tool_name": "Edit", "cwd": self.root, "tool_input": ti}

    def write(self, text, name="a.txt"):
        with open(os.path.join(self.root, name), "w", encoding="utf-8") as f:
            f.write(text)

    def test_a_repeated_old_string_is_refused_with_its_count(self):
        from sampo import hooks
        self.write("x\nx\n")
        msg = hooks._edit_count_deny(self.pl("x"))
        self.assertIn("matches 2 places in a.txt", msg)
        self.assertIn("replace_all", msg)

    def test_a_unique_old_string_or_replace_all_is_let_through(self):
        from sampo import hooks
        self.write("x\ny\n")
        self.assertIsNone(hooks._edit_count_deny(self.pl("x\n")), "one match: Claude Code makes the edit")
        self.write("x\nx\n")
        self.assertIsNone(hooks._edit_count_deny(self.pl("x", replace_all=True)), "replace_all says every match is wanted")

    def test_a_file_outside_the_project_is_never_counted_even_through_a_link(self):
        from sampo import hooks
        outside = os.path.join(self.outside, "secret.txt")
        with open(outside, "w", encoding="utf-8") as f:
            f.write("x x x\n")
        self.assertIsNone(hooks._edit_count_deny(self.pl("x", fp=outside)))
        os.symlink(outside, os.path.join(self.root, "link.txt"))
        self.assertIsNone(hooks._edit_count_deny(self.pl("x", fp="link.txt")), "a link out of the project counts nothing")


if __name__ == "__main__":
    unittest.main()
