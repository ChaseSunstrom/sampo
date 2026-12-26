"""T-3005: fm code --reason state --vote N. A turn whose state confidence is under LOW_CONFIDENCE draws N-1 more cheap
(thinking off) samples of the action, runs the majority action (tool and target; the first when none holds a majority) and
journals one vote record; a confident turn, a failed-check turn, a loop-break turn and a run without --vote draw none; the
flag is refused without --reason state and out of range. The fake model answers each request with its next scripted reply."""
# map-links: plugin/lib/sampo/smith.py plugin/lib/sampo/models.py plugin/lib/sampo/cli.py plugin/lib/sampo/core.py
# map-links: plugin/lib/sampo/edit.py plugin/lib/sampo/killsafe.py plugin/lib/sampo/prove.py plugin/lib/sampo/budget.py
# map-links: plugin/lib/sampo/serve.py plugin/lib/sampo/smallcards.py plugin/lib/sampo/vsearch.py plugin/bin/fm plugin/bin/sampo
import json
import os
import types

from test_code import CLOSE, FIX, M_PLAN, CodeCase, call, journal_text, plan
from test_code_reason import READ, think, with_state

from sampo import smith

EDIT = call("edit", file="calc.py", old="a - b", new="a + b")
LOOK = call("read", path="test_calc.py")


def votes(case):
    out = []
    for x in journal_text(case).splitlines():
        try:
            j = json.loads(x)
        except ValueError:
            continue
        if j.get("kind") == "vote":
            out.append(j)
    return out


class Vote(CodeCase):
    def run_vote(self, *script, vote="3", reason="state"):
        f = self.serve("openai", plan(M_PLAN), *script, CLOSE, name="small")
        path = os.path.join(self.home, "models.json")
        with open(path) as h:
            conf = json.load(h)
        conf["profiles"]["small"]["context"] = 131072
        with open(path, "w") as h:
            json.dump(conf, h)
        extra = (["--reason", reason] if reason else []) + (["--vote", vote] if vote is not None else [])
        r = self.code("fix add", "--model", "small", *extra, check=False)
        return r, f

    def test_a_low_confidence_turn_draws_two_more_samples_with_thinking_off_and_runs_the_majority(self):
        # turn 2 is the low-confidence turn: its deliberate reply is a read, the two cheap samples agree on the edit
        r, f = self.run_vote(with_state(READ, confidence=0.3), with_state(READ), with_state(EDIT), with_state(EDIT),
                             with_state(call("done", summary="fixed")))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIs(think(f.seen[2]), True, "the first sample is the deliberate turn")
        self.assertIs(think(f.seen[3]), False)
        self.assertIs(think(f.seen[4]), False)
        self.assertLessEqual(f.seen[3]["max_tokens"], smith.MAX_TOKENS, "the extra samples are cheap")
        self.assertIn("a + b", self.calc(), "the majority action (the edit) ran")
        got = votes(self)
        self.assertEqual(len(got), 1, got)
        self.assertEqual((got[0]["n"], got[0]["drawn"], got[0]["agreed"]), (3, 3, True))
        self.assertEqual(got[0]["picked"], 1, "the winner is the second sample: not the deliberate one")
        self.assertEqual(sorted(got[0]["counts"].values()), [1, 2])

    def test_no_majority_runs_the_first_sample(self):
        r, f = self.run_vote(with_state(READ, confidence=0.3), with_state(EDIT), with_state(READ), with_state(LOOK),
                             with_state(call("done", summary="fixed")))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("a + b", self.calc(), "the first sample (the edit) ran")
        got = votes(self)
        self.assertEqual(len(got), 1, got)
        self.assertEqual((got[0]["picked"], got[0]["agreed"]), (0, False))

    def test_the_same_tool_on_another_target_is_another_action(self):
        key = smith.vote_key
        self.assertEqual(key({"tool_calls": [{"name": "read", "args": {"path": "a.py"}}], "text": ""}),
                         key({"tool_calls": [{"name": "read", "args": {"file_path": "a.py"}}], "text": ""}))
        self.assertNotEqual(key({"tool_calls": [{"name": "read", "args": {"path": "a.py"}}], "text": ""}),
                            key({"tool_calls": [{"name": "read", "args": {"path": "b.py"}}], "text": ""}))
        self.assertNotEqual(key({"tool_calls": [{"name": "read", "args": {"path": "a.py"}}], "text": ""}),
                            key({"tool_calls": [{"name": "search", "args": {"pattern": "a.py"}}], "text": ""}))
        self.assertEqual(key({"tool_calls": [{"name": "run", "args": {"cmd": "pytest   -x"}}], "text": ""}),
                         key({"tool_calls": [], "text": '{"action": "run", "cmd": "pytest -x"}'}), "spacing and wire shape")
        self.assertIsNone(key({"tool_calls": [], "text": "no action here"}))

    def test_a_confident_turn_draws_no_extra_sample(self):
        r, f = self.run_vote(with_state(READ), *FIX)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(votes(self), [])
        self.assertEqual(len(f.seen), 5, "plan, read, edit, done, close notes: one request a turn")

    def test_a_failed_check_turn_draws_no_extra_sample_even_at_low_confidence(self):
        run = with_state(call("run", cmd="python3 test_calc.py"), confidence=0.2)
        r, f = self.run_vote(run, with_state(READ), *FIX)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIs(think(f.seen[2]), True, "the failed check made it a deliberate turn")
        self.assertEqual(votes(self), [])
        self.assertEqual(len(f.seen), 6, "plan, run, read, edit, done, close notes")

    def test_a_run_without_vote_draws_no_extra_sample(self):
        r, f = self.run_vote(with_state(READ, confidence=0.3), with_state(FIX[0]), FIX[1], vote=None)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(votes(self), [])
        self.assertEqual(len(f.seen), 5)

    def test_extra_samples_that_hold_no_action_leave_the_first_sample_to_run(self):
        # the script ends after the edit: one extra draw gets the close notes (no action), the other a 400
        r, f = self.run_vote(with_state(READ, confidence=0.3), with_state(EDIT))
        self.assertIn("a + b", self.calc(), "the deliberate reply ran, whatever the extra draws did")
        got = votes(self)
        self.assertEqual(len(got), 1, got)
        self.assertEqual((got[0]["picked"], got[0]["agreed"]), (0, False))

    def test_the_flag_needs_reason_state_and_a_sane_count(self):
        for reason, vote in (("off", "3"), (None, "3"), ("state", "0x"), ("state", "-1"), ("state", "99")):
            with self.subTest(reason=reason, vote=vote):
                self.serve("openai", plan(M_PLAN), name="small")
                r = self.code("fix add", "--model", "small", *(["--reason", reason] if reason else []), "--vote", vote,
                              check=False)
                self.assertNotEqual(r.returncode, 0, r.stdout)

    def test_the_tally_picks_the_majority_and_falls_back_to_the_first(self):
        pick = smith.vote_pick
        self.assertEqual(pick(["a", "b", "b"]), (1, True, {"a": 1, "b": 2}))
        self.assertEqual(pick(["a", "b", "c"])[:2], (0, False))
        self.assertEqual(pick(["a", "b"])[:2], (0, False), "two samples that differ are no majority")
        self.assertEqual(pick(["a", "a"])[:2], (0, True))
        self.assertEqual(pick([None, "b", "b"])[:2], (1, True), "a sample with no action never wins a vote it didn't earn")
        self.assertEqual(pick([None, None, "b"])[:2], (0, False))

    def test_the_vote_is_asked_only_for_a_low_confidence_turn(self):
        me = types.SimpleNamespace(reason="state", state={"confidence": 0.3}, broke=False, bad_run=False,
                                   log=lambda **k: None)
        smith.Run.reason_kw(me, "step:1", None)
        self.assertEqual(me.reason_why, "low confidence")
        me.state, me.bad_run = {"confidence": 0.3}, True
        smith.Run.reason_kw(me, "step:1", None)
        self.assertEqual(me.reason_why, "failed check")
        me.state = {"confidence": 0.9}
        smith.Run.reason_kw(me, "step:1", None)
        self.assertIsNone(me.reason_why)
