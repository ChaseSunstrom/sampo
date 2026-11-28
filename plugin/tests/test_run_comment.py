"""T-6744 (T-4765): the run's comment that said the process was reaped "after communicate" is no longer in the Sampo source.
Weak pin: it checks the text of the source, not the run's behaviour."""
import os
import unittest


class CommunicateComment(unittest.TestCase):
    def test_communicate_comment(self):
        lib = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib", "sampo")
        needle = "after communicate " + "reaped it"
        for name in sorted(os.listdir(lib)):
            if not name.endswith(".py"):
                continue
            with open(os.path.join(lib, name), encoding="utf-8", errors="replace") as f:
                self.assertNotIn(needle, f.read(), name)


if __name__ == "__main__":
    unittest.main()
