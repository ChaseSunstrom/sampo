"""T-6744 (T-4777): a `uses:` with an empty ref (x@) is a finding, not a pass of the @ check."""
import unittest

import helpers  # noqa: F401  (puts plugin/lib on the import path)
from sampo import workflowlint as wl

WF = """name: t
on: push
jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: {uses}
"""


class EmptyRef(unittest.TestCase):
    def test_empty_ref(self):
        found = wl.lint_text(WF.format(uses="x@"))
        self.assertTrue(any("has an empty ref" in msg for _, msg in found), found)
        self.assertFalse(any("empty" in msg for _, msg in wl.lint_text(WF.format(uses="x@v1"))), "a pinned ref passes")


if __name__ == "__main__":
    unittest.main()
