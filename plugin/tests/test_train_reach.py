"""T-6744 (T-4732): reach() in a train does not cache an empty result when the affected query raises: a later call on a sound
tree may know the answer. Weak pin: it checks the text of reach's guard, since the behaviour needs a whole train."""
import os
import re
import unittest

import helpers  # noqa: F401  (puts plugin/lib on the import path)


class ReachCacheException(unittest.TestCase):
    def test_reach_cache_exception(self):
        path = os.path.join(os.path.dirname(os.path.abspath(helpers.__file__)), "..", "lib", "sampo", "train.py")
        with open(path, encoding="utf-8") as f:
            src = f.read()
        start = src.index("    def reach(i):")
        m = re.search(r"\n    (?:def |return )", src[start + 1:])
        seg = src[start:start + 1 + m.start()] if m else src[start:]
        guard = seg[seg.index("except Exception:"):]
        block = guard[:guard.index("return set()")]
        self.assertIn("unreached.add(i)", block)
        self.assertNotIn("reaches[", block, "the failed query's result is not cached")


if __name__ == "__main__":
    unittest.main()
