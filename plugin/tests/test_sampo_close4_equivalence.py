"""T-7289: `sampo close4` makes the same sampo calls as the claude-ops close_4*.sh scripts it replaces, for three real
versions: close_4358.sh (T-4358), close_4764.sh (T-4764) and close_4445_4457.sh (T-4445, then T-4457). The prove
command, its --timeout and the finish flags are copied from those scripts; the audit text is shortened here, and the
$R the 4445 script uses is spelled out."""
import unittest

import helpers  # noqa: F401 (puts plugin/lib on sys.path)
from sampo import close4

VERSIONS = {
    "close_4358.sh": [("T-4358", "python3 plugin/tests/run.py test_smith_think", None,
                       ["--audit", "self: lane audit read the three commits (shortened)"])],
    "close_4764.sh": [("T-4764", "python3 plugin/tests/run.py test_cargo_lanes", None,
                       ["--audit", "one reviewer over three passes (shortened)"])],
    "close_4445_4457.sh": [
        ("T-4445", "python3 plugin/tests/run.py test_smith_survey -k wrap -k excerpts -k tests_line_red", 1500,
         ["--audit", "survey tests (shortened)"]),
        ("T-4457", "python3 plugin/tests/run.py test_smith_survey -k spec", 1500,
         ["--audit", "spec tests (shortened)"]),
    ],
}


class SameCallsAsTheScripts(unittest.TestCase):
    def test_each_version_makes_the_scripts_calls_in_their_order(self):
        for script, closes in VERSIONS.items():
            for tid, run, timeout, flags in closes:
                with self.subTest(script=script, task=tid):
                    calls = []

                    def runner(argv):
                        calls.append(argv)
                        return 0

                    rc, failed = close4.run_chain(close4.chain(tid, run, flags, timeout=timeout), runner)
                    self.assertEqual(rc, 0)
                    self.assertIsNone(failed)
                    prove = ["task", "prove", tid, "--run", run] + (["--timeout", str(timeout)] if timeout else [])
                    finish = ["task", "finish", tid, *flags]
                    self.assertEqual(calls[0], ["focus", tid])
                    self.assertIn(prove, calls)
                    self.assertIn(finish, calls)
                    self.assertLess(calls.index(prove), calls.index(finish))
                    self.assertEqual(calls.count(finish), 1)


if __name__ == "__main__":
    unittest.main()
