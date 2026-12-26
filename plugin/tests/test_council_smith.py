"""T-5209. The two endpoints are loopback fixtures. The real Smith process owns all proof."""
# map-links: plugin/lib/sampo/smith.py plugin/lib/sampo/council.py plugin/lib/sampo/cli.py
import json
from pathlib import Path
from unittest import TestCase, mock

from helpers import FM, LIB
from test_code import FIX, CodeCase, call, journal_text, plan
from test_council import reply
from sampo import core, council, smith

MARK = "Review the proposed action against the request"


class Pressure(TestCase):
    def test_a_rejected_profile_cannot_replace_a_local_reviewer_with_the_same_name(self):
        run = object.__new__(smith.Run)
        run.no_council = run.worker = run.read_only = run.council_name = False
        author = {"name": "first", "model": "author", "base_url": "http://127.0.0.1:9181"}
        run.planner = dict(author, name="second", model="peer")
        run.escalate = dict(run.planner, model="different", price={"in": 1, "out": 1})
        with mock.patch.object(smith.m, "route", return_value=True), \
                mock.patch.object(smith.m, "profile_local", return_value=True):
            run.start_council(object(), author)
        self.assertIs(run.reviewers["second"], run.planner)

    def test_low_ram_before_or_during_a_check_pauses_extra_calls_without_triggering_replanning(self):
        run = object.__new__(smith.Run)
        run.review_pair, run.reviewers = ("a", "b"), {"a": {}, "b": {}}
        run.review_project, run.review_id, run.review_tie = object(), "r", None
        run.tid, run.secret_envs = "T-1234", set()
        for point, result in (("plan", "skip"), ("done", "skip"), ("step", "refuse")):
            for already in (0, 1):
                readings = [17000]*already + [7650]
                with mock.patch.object(core, "_mem_available_mb", side_effect=readings), \
                        mock.patch.object(core, "_memory_stall", return_value=0), \
                        mock.patch.object(smith, "_ask", return_value={"text": reply(False)}) as call, \
                        mock.patch.object(council, "log") as log:
                    d = run.opinion(point, {"name":"a"}, "proposal")
                    self.assertEqual(d["decision"], result)
                    self.assertEqual(d["decider"], "memory")
                    self.assertEqual(call.call_count, already)
                    log.assert_called_once()


class Reviews(CodeCase):
    def code(self, *args, low_before_edit=False, **kwargs):
        # Smith runs in a child, where its 8192 MB reserve intentionally ignores FOREMAN_HOST.
        # Supply both sensors there, leaving the actual memory gate, CLI, calls and proof intact.
        runner = Path(self.tmp, "council_host.py")
        runner.write_text(
            "import runpy, sys\n"
            "from pathlib import Path\n"
            f"sys.path.insert(0, {LIB!r})\n"
            "from sampo import core\n"
            f"calc = Path({self.repo!r}, 'calc.py')\n"
            f"core._mem_available_mb = lambda: 8191 if {low_before_edit!r} and 'a - b' in calc.read_text() else 8192\n"
            "core._memory_stall = lambda: 0\n"
            f"runpy.run_path({FM!r}, run_name='__main__')\n")
        with mock.patch("test_code.FM", str(runner)):
            return super().code(*args, **kwargs)

    def checks(self):
        return [e["data"] for e in core.ledger_events(core.find_project(self.repo), ("council",))]

    def test_checker_first_then_steps_then_peer_on_done(self):
        small = self.serve("openai", *FIX, name="small")
        big = self.serve("openai", plan(), name="big")
        self.code("fix add", "--model", "small", "--planner", "big")
        rows = self.checks()
        self.assertEqual([(d["point"], d["author"], d["checker"]) for d in rows],
                         [("plan", "big", "small"), ("done", "small", "big")])
        self.assertEqual([d["decision"] for d in rows], ["agree", "agree"])
        self.assertEqual(len(set(d["run"] for d in rows)), 1)
        self.assertEqual(self.task()["status"], "done")
        self.assertIn("calc.add", str(small.asked[MARK][0]))
        self.assertIn("fixed", str(big.asked[MARK][0]))

    def test_split_plan_goes_back_once_with_the_objection_then_proof_settles_done(self):
        small = self.serve("openai", *FIX, name="small")
        big = self.serve("openai", plan(), plan(), name="big")
        small.asides[MARK] = [reply(False, "state the sign"), reply(False), reply(True)]
        big.asides[MARK] = [reply(True), reply(False, "missing sign"), reply(False)]
        self.code("fix add", "--model", "small", "--planner", "big")
        self.assertIn("state the sign", big.said(1))
        self.assertEqual(len(big.seen), 2)
        self.assertEqual([r["decision"] for r in self.checks()], ["revise", "proof"])
        self.assertIn("missing sign", journal_text(self))
        self.assertEqual(self.task()["status"], "done")

    def test_withdrawn_done_goes_back_once_then_proof_owns_the_close(self):
        small = self.serve("openai", *FIX, call("done", summary="rechecked"), name="small")
        big = self.serve("openai", plan(), name="big")
        small.asides[MARK] = [reply(True), reply(False)]
        big.asides[MARK] = [reply(False, "explain the fix")]
        self.code("fix add", "--model", "small", "--planner", "big")
        self.assertIn("explain the fix", small.said(2))
        self.assertEqual(len(big.asked[MARK]), 1)
        self.assertEqual(self.task()["status"], "done")

    def test_opt_out_persisted_and_no_unrequested_calls(self):
        small = self.serve("openai", *FIX, name="small")
        big = self.serve("openai", plan(), name="big")
        self.code("fix add", "--model", "small", "--planner", "big", "--no-council")
        self.assertFalse(self.checks() or small.asked[MARK] or big.asked[MARK])
        self.assertTrue(json.loads(journal_text(self).splitlines()[0])["options"]["no_council"])

    def test_one_profile_logs_off_and_never_asks(self):
        small = self.serve("openai", plan(), *FIX)
        self.code("fix add", "--model", "fake")
        self.assertFalse(small.asked[MARK] or self.checks())
        self.assertEqual(journal_text(self).count('"kind": "council_off"'), 1)

    def test_explicit_peer_on_solo_run(self):
        self.serve("openai", plan(), *FIX)
        peer = self.serve("openai", name="peer")
        self.code("fix add", "--model", "fake", "--council", "peer")
        self.assertEqual(len(peer.asked[MARK]), 2)

    def test_one_mb_below_reserve_skips_the_plan_review_only_then_recovers_for_done(self):
        author = self.serve("openai", plan(), *FIX)
        peer = self.serve("openai", name="peer")
        self.code("fix add", "--model", "fake", "--council", "peer", low_before_edit=True)
        self.assertEqual([(d["point"], d["decision"], d["decider"]) for d in self.checks()],
                         [("plan", "skip", "memory"), ("done", "agree", "peer")])
        self.assertEqual(len(peer.asked[MARK]), 1)
        self.assertIn("fixed", str(peer.asked[MARK][0]))
        self.assertEqual(len(author.seen), 3, "plan, edit, done without replanning")
        self.assertEqual(self.task()["status"], "done")
        self.assertIn("a + b", self.calc())

    def test_no_automatic_spend_on_priced_planner(self):
        small = self.serve("openai", *FIX, name="small")
        big = self.serve("openai", plan(), name="big")
        path = Path(self.home, "models.json")
        conf = json.loads(path.read_text())
        conf["profiles"]["big"]["price"] = {"in": 1, "out": 1}
        path.write_text(json.dumps(conf))
        self.code("fix add", "--model", "small", "--planner", "big")
        self.assertFalse(small.asked[MARK] or big.asked[MARK] or self.checks())
