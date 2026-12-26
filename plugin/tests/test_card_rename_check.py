"""T-10432: the rename-check calling card. Before or after a rename it counts the old and the new name per file, in each
form (bare, UPPER, snake, kebab, quoted, in paths), lists every leftover old occurrence with its line and enclosing
def, names the file names still holding the old name, flags a file where both names are present, and gives a verdict
line. Read only; the counts are exact even when the leftover list is cut."""
import hashlib
import os
import sys
from unittest import mock

from helpers import SampoTestCase
from test_callcards import confined

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "lib"))
from sampo import callcards  # noqa: E402


class RenameCheck(SampoTestCase):
    def setUp(self):
        super().setUp()
        self.cards_dir = os.path.join(self.tmp, "cards")  # no user's own cards: the shipped one only
        os.makedirs(self.cards_dir)
        env = mock.patch.dict(os.environ, {"SAMPO_CALLCARDS": self.cards_dir, "FOREMAN_NO_LOCAL_MODELS": "1"})
        env.start()
        self.addCleanup(env.stop)

    def write(self, rel, text):
        p = os.path.join(self.repo, rel)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w") as f:
            f.write(text)
        return p

    def digest(self):
        out = {}
        for d, dirs, files in os.walk(self.repo):
            dirs[:] = [x for x in dirs if x != ".git"]
            for n in files:
                p = os.path.join(d, n)
                with open(p, "rb") as f:
                    out[os.path.relpath(p, self.repo)] = hashlib.sha256(f.read()).hexdigest()
        return out

    def check(self, old="fetch_user", new="load_user", **kw):
        return callcards.call("rename-check", {"old": old, "new": new}, self.repo, cache=False, **kw)

    def test_the_card_loads_as_a_read_only_py_card(self):
        found, broken = callcards.cards(self.repo)
        self.assertNotIn("rename-check", broken)
        self.assertIn("rename-check", found, "plugin/cards/rename-check has card.json, gen.py, check.py, tests.json")
        self.assertEqual(found["rename-check"]["kind"], "py")
        self.assertTrue(found["rename-check"]["read"], "it reads; it never changes a file")

    @confined  # runs the card for real: skips where calls cannot be confined (T-3238)
    def test_its_own_test_cases_all_pass(self):
        found, _ = callcards.cards(self.repo)
        res = callcards.run_tests(found["rename-check"])
        self.assertTrue(res, "the card has test cases")
        self.assertEqual([(n, why) for n, why in res if why], [])

    @confined
    def test_a_cap_counts_every_leftover_exactly_and_lists_fewer(self):
        self.write("legacy.txt", "fetch_user\n" * 300)
        r = self.check()
        self.assertEqual(r["status"], "facts", r)
        self.assertEqual(r["facts"]["leftover_count"], 300, "the count is exact past the cap")
        self.assertTrue(r["facts"]["truncated"])
        self.assertLess(len(r["facts"]["leftovers"]), 300, "the list is cut")
        self.assertEqual(r["facts"]["verdict"], "300 left")

    @confined
    def test_git_and_credential_files_are_never_counted(self):
        self.write("app.py", "def load_user(uid):\n    return fetch_user\n")
        self.write("secrets.yaml", "token: fetch_user\n")
        os.makedirs(os.path.join(self.repo, ".git"), exist_ok=True)
        self.write(".git/fetch_user.txt", "fetch_user\n")
        r = self.check()
        self.assertEqual(r["status"], "facts", r)
        seen = {f["file"] for f in r["facts"]["files"]}
        self.assertEqual(seen, {"app.py"}, r["facts"]["files"])
        self.assertEqual(r["facts"]["file_names"], [])
        self.assertNotIn("secrets.yaml", str(r["facts"]))

    @confined
    def test_a_name_absent_both_ways_is_a_clean_zero_zero_count(self):
        self.write("app.py", "def other(x):\n    return x\n")
        r = self.check()
        self.assertEqual(r["status"], "facts", r)
        self.assertEqual(r["facts"]["totals"], {"old": 0, "new": 0})
        self.assertEqual(r["facts"]["verdict"], "clean")

    @confined
    def test_the_check_is_read_only(self):
        self.write("app.py", "def fetch_user(uid):\n    return uid\n")
        before = self.digest()
        self.check()
        self.assertEqual(self.digest(), before, "no file changes, not even a leftover one")

    @confined
    def test_old_and_new_the_same_is_refused_before_anything_is_read(self):
        self.write("app.py", "def fetch_user(uid):\n    return uid\n")
        r = self.check(old="fetch_user", new="fetch_user")
        self.assertNotEqual(r["status"], "facts", r)
        self.assertIn("new name", r["error"] or "", "the error says what is wrong")
