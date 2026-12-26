"""T-5102: retain the first linked or sentinel failure before a retry replaces its record."""
import contextlib
import io
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

from helpers import ForemanTestCase
from sampo import cli, core as c

CMD = "python3 plugin/tests/run.py test_calc"
FIRST = "test_calc.C.test_first: AssertionError: early"


class CloseFirstFailure(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        self.args = SimpleNamespace(timeout=30, last=1, max=1)
        self.b = SimpleNamespace(id="T-0001", meta={}, status="done", ASSUMPTIONS="", section=lambda _: "",
                                 verify_cmds=lambda: [], evidence=lambda: [f"- (ac 1) `{CMD}` → exit 0 {c._RAN_MARK}"])

    def runner(self, second=1, record=True, message="clipped", later="FAIL: test_later (test_calc.C.test_later)"):
        script = Path(self.repo, "plugin/tests/run.py")
        script.parent.mkdir(parents=True)
        script.write_text(f"""
import json, os, sys
from pathlib import Path
stamp = Path({self.tmp!r}, "stamp")
if "--last" in sys.argv:
    if {record!r} and stamp.read_text() == sys.argv[sys.argv.index("--run-id") + 1]:
        print(json.dumps(dict(run_id=stamp.read_text(), ok=False, failed=[{{"class":"test_calc.C","test":"test_first","first":"AssertionError: early"}},
                                               {{"class":"test_calc.D","test":"test_next","first":"ValueError: next"}}])))
    sys.exit()
retry = stamp.exists()
stamp.write_text(os.getenv("SAMPO_TEST_RUN_ID", ""))
print({later!r} if retry and {second} else "ok" if retry else {message!r})
sys.exit({second} if retry else 1)
""")

    def close(self, green=False):
        out = io.StringIO()
        with mock.patch.object(cli, "affected", return_value=(CMD, ["plugin/tests/test_calc.py"], ["calc.py"])), \
                contextlib.redirect_stdout(out):
            if green:
                cli._close_affected(self.p, self.b, {}, self.args)
                text = out.getvalue()
            else:
                with self.assertRaises(c.PolicyError) as err:
                    cli._close_affected(self.p, self.b, {}, self.args)
                text = str(err.exception)
        data = c.ledger_events(self.p, ("close_affected",))[-1]["data"]
        self.assertEqual(data["attempts"], 2)
        return text, data

    def test_refusal_keeps_first_and_second(self):
        self.runner()
        text, data = self.close()
        self.assertIn("test_calc.C.test_later", text)
        for line in (FIRST, "test_calc.D.test_next: ValueError: next"):
            self.assertIn(line, text)
            self.assertIn(line, data["first_failures"])

    def test_stamped_failure_is_not_an_environment_excuse(self):
        self.runner(message="ModuleNotFoundError: No module named 'yaml'", later="Permission denied")
        with mock.patch.object(cli, "failure_class", return_value="missing dependency"):
            text, data = self.close()
        self.assertIn(FIRST, text)
        self.assertIn(FIRST, data["first_failures"])

    def test_flake_says_what_failed(self):
        self.runner(second=0)
        text, data = self.close(green=True)
        self.assertIn("flaky", text)
        self.assertIn(FIRST, text)
        self.assertIn(FIRST, data["first_failures"])
        self.assertEqual(data["exit"], 0)

    def test_missing_record_falls_back_to_output_blocks(self):
        self.runner(record=False, message="FAIL: test_first (test_calc.C.test_first)\nAssertionError: early")
        text, data = self.close()
        self.assertIn(FIRST, data["first_failures"])
        self.assertIn(FIRST, text)

    def test_sentinel_first_record_survives_retry(self):
        self.runner()
        with mock.patch.object(cli, "resolve", return_value=self.p), mock.patch.object(c, "load_briefs", return_value=[self.b]), \
                mock.patch.object(cli, "out") as out:
            self.assertEqual(cli.cmd_sentinel(self.args), 1)
        _, data, text = out.call_args.args
        self.assertIn(FIRST, text)
        self.assertIn(FIRST, data["results"][0]["first_failures"])
