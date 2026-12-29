"""File discovery in Smith's planner and grep, using local Git and scripted prompts only."""
# map-links: plugin/lib/sampo/smith.py plugin/lib/sampo/smith_context.py
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

import helpers  # noqa: F401
from sampo import smith


class Discovery(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.git("init", "-q")
        self.run = smith.Run.__new__(smith.Run)
        self.run.root = str(self.root)
        self.run.request = "Fix rounding in dispatchPrice and its callers in checkout."
        self.run.nonce = "1" * 12

    def git(self, *args):
        subprocess.run(["git", *args], cwd=self.root, check=True, capture_output=True)

    def write(self, path, text):
        target = self.root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text)

    def test_one_file_cannot_hide_other_callers_or_the_implementation(self):
        self.write(".sampo/archive/old.md", "dispatchPrice history\n" * 120)
        self.write("examples/a.py", "dispatchPrice(0)\n" * 100)
        self.write("src/checkout.py", "from dispatch_price import dispatchPrice\ndispatchPrice(1)\n")
        self.write("src/dispatch_price.py", "def dispatchPrice(x):\n    return x\n")
        self.write("tests/test_checkout.py", "assert dispatchPrice(1) == 1\n")
        self.git("add", ".")
        rows = self.run.search("dispatchPrice", "").splitlines()
        self.assertEqual(len(rows), 81)
        self.assertEqual(rows[-1], "… 144 more matches")
        self.assertEqual({r.split(":")[0] for r in rows[:4]}, {
            "examples/a.py", "src/checkout.py", "src/dispatch_price.py", "tests/test_checkout.py"})
        self.assertNotIn(".sampo/archive", "\n".join(rows[:4]))
        self.assertEqual(rows.count("src/checkout.py:2:dispatchPrice(1)"), 1)
        self.assertIn("src/dispatch_price.py:1:def dispatchPrice(x):", rows)

    def test_short_search_keeps_file_and_line_order(self):
        self.write("a.py", "price(11)\nprice(12)\n")
        self.write("z.py", "price(99)\n")
        self.git("add", ".")
        self.assertEqual(self.run.search("price", ""), "a.py:1:price(11)\na.py:2:price(12)\nz.py:1:price(99)")
        self.assertEqual(self.run.search("nothing", ""), "no match")

    def test_hidden_matches_never_displace_other_files_or_count_towards_overflow(self):
        self.write("a.txt", "name hidden\n" * 300)
        self.write("z.py", "name visible\n")
        self.git("add", ".")
        with patch.object(self.run, "hidden", side_effect=lambda path: path.endswith("a.txt")):
            self.assertEqual(self.run.search("name", ""), "z.py:1:name visible")

    def test_newline_in_git_path_is_part_of_the_hidden_check(self):
        self.write("folder\nname.py", "result = 2\n")
        self.write("carriage\rreturn.py", "result = 4\n")
        self.write("ordinary.py", "result = 3\n")
        self.git("add", ".")
        self.assertIn("carriage\rreturn.py", smith._names(self.run.root))
        hidden = {str(self.root / "folder\nname.py"), str(self.root / "carriage\rreturn.py")}
        with patch.object(self.run, "hidden", side_effect=hidden.__contains__):
            self.assertEqual(self.run.search("result", ""), "ordinary.py:1:result = 3")

    def test_the_same_filename_across_a_large_tree_does_not_hide_a_named_caller(self):
        noisy = [(f"examples/{i}.js", f"other {i}") for i in range(200)]
        result, omitted = smith.smith_context.search_hits(iter(noisy + [("client/cart.js", "target")]),
                                                        "Fix the cart in client/cart.js")
        self.assertEqual(result[0], "target")
        self.assertEqual(omitted, 121)

    def test_named_paths_symbols_and_related_tests_survive_a_short_list(self):
        names = ([f".sampo/archive/old/T-{i:04d}-checkout.md" for i in range(350)]
                 + [f"examples/{i}/tests.json" for i in range(300)]
                 + ["web/cart/dispatchPrice.js", "src/dispatch_price.py", "tests/test_checkout.py"])
        original = names.copy()
        with patch.object(smith.core, "_git", return_value=None) as lookup:
            self.run.request += " Update tests."
            listing = smith._files(self.run, names, n=20)
            self.assertEqual(set(listing.splitlines()[:3]), set(names[-3:]))
            self.assertTrue(listing.endswith("… 633 more"))
            self.run.request = "Fix T-0300"
            self.assertEqual(smith._files(self.run, names, n=1).splitlines()[0], names[300])
            self.run.request = "Read " + names[133]
            self.assertEqual(smith._files(self.run, names, n=1).splitlines()[0], names[133])
            self.assertEqual(names, original)
            lookup.assert_called_once()

    def test_paths_are_literal_and_a_missing_listing_stays_unknown(self):
        names = [f"other{i}" for i in range(30)] + ["src/a file.py", "else/a file.py", "other/README.md"]
        with patch.object(smith.core, "_git") as lookup:
            self.run.request = 'Open "src/a file.py"'
            self.assertEqual(smith._files(self.run, names).splitlines()[0], "src/a file.py")
            self.run.request = "Update README.md."
            self.assertEqual(smith._files(self.run, names).splitlines()[0], "other/README.md")
            self.run.request = ""
            self.assertEqual(smith._files(self.run, names), "\n".join(names))
            self.assertEqual(smith._files(self.run, None), "(unknown)")
            lookup.assert_not_called()

    def test_recent_files_share_space_with_matches_but_never_add_an_untracked_path(self):
        tracked = [f"doc/{i}.txt" for i in range(240)] + ["src/z.py", ".sampo/tasks/T-9999.md", "img.png"]
        recent = ["removed", "img.png", ".sampo/tasks/T-9999.md", "doc/1.txt", "src/z.py", "src/z.py"]
        result = smith.smith_context.ordered(tracked, "Fix doc/10.txt and doc/100.txt", recent)
        self.assertEqual(result[:5], ["doc/10.txt", "doc/100.txt", "doc/0.txt", "src/z.py", "doc/1.txt"])
        self.assertCountEqual(result, tracked)
        self.assertEqual(result[-1], ".sampo/tasks/T-9999.md")
        self.assertEqual(smith.smith_context.ordered(tracked, "", recent), tracked)

    def test_real_log_includes_recent_paths_once_and_fit_can_find_the_same_block(self):
        for i in range(210):
            self.write(f"lib/{i}.py", "v = 1\n")
        self.git("add", ".")
        args = ("-c", "user.name=Test", "-c", "user.email=test@example.org", "commit", "-qm")
        self.git(*args, "first")
        self.write("web/a file.py", "v = 2\n")
        self.git("add", ".")
        self.git(*args, "second")
        names = smith._names(self.run.root)
        self.run.request = "Fix it"
        with patch.object(smith.core, "_git", wraps=smith.core._git) as lookup:
            listing = smith._files(self.run, names)
            self.assertEqual(listing.splitlines()[1], "web/a file.py")
            self.assertEqual(smith._files(self.run, names), listing)
            content = self.run.fence(listing)
            ranked, block, positions = smith._listing_in_prompt(self.run, [{"role": "system", "content": content}])
            self.assertEqual(block, content)
            self.assertEqual(positions, [0])
            self.assertEqual(ranked[1], "web/a file.py")
            lookup.assert_called_once()
