import contextlib
import io
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest import mock

import sampo_publish_check as check

BRIEF = "---\nid: {}\ntype: {}\nstatus: {}\n---\n# {}\n## Raw request\n{}\n"


class PublishCheck(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix="sampo-publish-")
        self.addCleanup(tmp.cleanup)
        self.root, self.notes = Path(tmp.name, "repo"), Path(tmp.name, "notes")
        self.root.mkdir()
        self.notes.mkdir()
        (self.notes / "words.txt").write_text("# words\n!wombat-home\nnewhost\n~otherapp\n")
        self.git("init", "-q", "-b", "main")
        self.commit({"README.md": "# App\n[guide](docs/guide.md)\n", "docs/guide.md": "seen at 10.1.2.3, by newhost\n"})
        self.git("branch", "public")
        for name in ("find_project", "private_list"):  # never this machine's own records or terms
            p = mock.patch.object(check.c, name, return_value=None)
            p.start()
            self.addCleanup(p.stop)
        self.terms = mock.patch.object(check, "terms", return_value=[])
        self.terms.start()
        self.addCleanup(mock.patch.stopall)

    def git(self, *args):
        subprocess.run(["git", "-C", self.root, "-c", "user.name=T", "-c", "user.email=t@example.com", *args], check=True)

    def commit(self, files):
        for rel, data in files.items():
            path = self.root / rel
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data if isinstance(data, bytes) else data.encode())
        self.git("add", "-A")
        self.git("commit", "-qm", "x")

    def run_check(self, *args):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = check.main(["HEAD", "--base", "public", "--root", str(self.root), "--notes", str(self.notes), *args])
        return code, out.getvalue()

    def test_a_tree_with_nothing_new_is_fit(self):
        code, out = self.run_check()
        self.assertEqual(code, 0, out)
        self.assertIn("publish check: FIT", out)

    def test_each_kind_of_finding_fails_and_its_value_is_masked(self):
        for kind, files, value in (
                ("path", {"shots/a.txt": "x\n"}, ""),
                ("path", {"state.sqlite": b"\0"}, ""),
                ("word", {"a.md": "the box is wombat-home\n"}, "wombat-home"),
                ("word", {"docs/data.bin": b"\0\0 wombat-home \0"}, "wombat-home"),
                ("word", {"a.md": "otherapp ships on Monday\n"}, "ships on Monday"),
                ("secret", {"a.py": "password = '" + "staple-tango-9" + "931'\n"}, "staple"),
                ("value", {"a.md": "ssh to 10.9." + "8.7\n"}, "10.9.8"),
                ("value", {"a.md": "the line's own 93.184." + "216.34\n"}, "93.184"),
                ("link", {"A.md": "[x](gone.md)\n", "docs/a.md": "[x](gone.md)\n"}, ""),
                ("value", {"a.md": "write to jo@" + "somewhere.org\n"}, "somewhere.org"),
                ("value", {"a.md": "in /home/" + "josephine/app\n"}, "josephine"),
                ("money", {"a.md": "the cap is $" + "77 a day\n"}, "77"),
                ("picture", {"a.png": b"\x89PNG\0"}, ""),
                ("link", {"docs/guide.md": "seen at 10.1.2.3\n[gone](nowhere.md)\n"}, "")):
            with self.subTest(kind=kind, files=list(files)):
                self.commit(files)
                code, out = self.run_check()
                self.assertEqual(code, 1, out)
                self.assertRegex(out, rf"(?m)^{kind}: \d")
                if value:
                    self.assertNotIn(value, out)
                self.git("reset", "-q", "--hard", "public")

    def test_what_the_public_branch_shows_is_not_news_except_a_word_that_may_never_show(self):
        self.commit({"b.md": "10.1.2.3 again, on newhost\n"})
        self.assertEqual(self.run_check()[0], 0)
        self.commit({"docs/old.md": "wombat-home\n"})
        self.git("branch", "-f", "public")
        code, out = self.run_check()
        self.assertEqual(code, 1, "public already, and still not to be shown")
        self.assertIn("docs/old.md:1", out)

    def test_what_somebody_looked_at_is_accepted_until_it_changes(self):
        self.commit({"a.png": b"\x89PNG\0one", "a.md": "wombat-home\n"})
        self.run_check("--accept", "picture", "--accept", "word")
        code, out = self.run_check()
        self.assertNotIn("picture:", out)
        self.assertIn("word: 1", out, "a !word can't be accepted")
        self.assertEqual(code, 1)
        self.commit({"a.png": b"\x89PNG\0two"})
        self.assertIn("picture: 1", self.run_check()[1])
        self.assertEqual((self.notes / "seen.json").stat().st_mode & 0o77, 0)

    def test_the_mirror_still_holding_what_the_repo_withholds_fails(self):
        self.commit({".sampo-leave-out": "open-security\n",
                     ".sampo/tasks/T-0007-hole.md": BRIEF.format("T-0007", "SECURITY", "captured", "A hole", "how to get in"),
                     ".sampo/tasks/T-0008-shut.md": BRIEF.format("T-0008", "SECURITY", "done", "Shut", "x"),
                     ".sampo/decisions.md": "| T-0007 | wait |\n| T-0008 | ok |\n",
                     ".sampo/fixes.md": "- T-0009 is out already\n"})
        self.assertEqual(self.run_check()[0], 2, "no records here: which weaknesses are withheld is unknown")
        check.c.find_project.return_value = "p"
        with mock.patch.object(check.sync, "_held", return_value={"T-0009"}):
            code, out = self.run_check("--accept", "left")
        self.assertEqual(code, 1)
        self.assertIn("left: 3", out)
        self.assertIn(".sampo/tasks/T-0007-hole.md", out)
        self.assertIn(".sampo/decisions.md:1", out)
        self.assertNotIn("T-0008", out)

    def test_a_check_that_cannot_run_is_never_a_pass(self):
        (self.notes / "words.txt").unlink()
        code, out = self.run_check()
        self.assertEqual(code, 2)
        self.assertIn("nothing is cleared", out)
        self.assertEqual(self.run_check("--base", "no-such-branch")[0], 2)
        (self.notes / "words.txt").write_text("!wombat-home\n")
        for wrong in (b"T-007\n", b"\xff\xfe\n"):
            self.commit({".sampo-leave-out": wrong})
            self.assertEqual(self.run_check()[0], 2, wrong)

    def test_no_private_terms_on_this_machine_is_no_pass_either(self):
        self.terms.stop()
        with mock.patch.object(check.release, "_private_hits", return_value=([], [])), \
                mock.patch.object(check.release, "private_lines", return_value={}), \
                mock.patch.object(check.c, "private_list", return_value=([], "none")):
            self.assertEqual(self.run_check()[0], 2)


if __name__ == "__main__":
    unittest.main()
