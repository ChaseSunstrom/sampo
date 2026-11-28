"""T-6744 (T-4769): a restart carries the set-aside run's claims counter (T-4292), so --restart does not reset waive_tries.
Weak pin: the counter helper is checked on journal lines, and the restart seeding line by its text."""
import json
import os
import unittest

import helpers  # noqa: F401  (puts plugin/lib on the import path)
from sampo import smith


class RestartWaiveTries(unittest.TestCase):
    def test_restart_waive_tries(self):
        lines = [json.dumps({"kind": "waive"}), json.dumps({"kind": "waive_refused"}),
                 json.dumps({"kind": "note", "text": "waive"}), "waive, not json"]
        self.assertEqual(smith._claims_in(lines), 2)
        with open(smith.__file__, encoding="utf-8") as f:
            src = f.read()
        self.assertIn('if getattr(run.args, "restart", False):', src)
        self.assertIn("run.waive_tries = min(_claims_in(lines), WAIVE_TRIES)", src)


if __name__ == "__main__":
    unittest.main()
