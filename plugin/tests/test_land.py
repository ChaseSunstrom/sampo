"""T-12456: a land that stops or restarts runs one bounded close pass over its merged-and-open leftovers, oldest first."""
import contextlib
import io
import os
import time
from unittest import mock

from test_lane_land import OLD, LandCase, report

from sampo import core as c
from sampo import train


class ClosePass(LandCase):
    """T-12456: from 2026-12-09 21:10 every land that stopped by its first train (a red base, 'a sampo lane train is
    running', a shape run with no verdict) left its merged-and-open lanes open: a stop closed none of them (the leftovers
    were only queued after a train's merges), and the next land stopped the same way. A stopped land now closes its
    leftovers in one bounded pass before it returns."""

    def setUp(self):
        super().setUp()
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(self.repo)
        self.p = c.find_project(self.repo)

    def run_land(self, fake_train):
        """A land (this process) whose first train is `fake_train(real, ids)`; returns (got, stderr text, closes begun)."""
        closes, err = [], io.StringIO()
        real_close, real_train = train._close, train.train

        def close(p, main, tid, *a, **k):
            closes.append(tid)
            return real_close(p, main, tid, *a, **k)

        def trained(p, main, ids, *a, **k):
            return fake_train(lambda: real_train(p, main, ids, *a, **k), list(ids))
        with self.in_project(), contextlib.redirect_stderr(err), mock.patch.object(train, "_close", close), \
                mock.patch.object(train, "train", trained):
            got = train.land(self.p, self.repo, 1)
        return got, err.getvalue(), closes

    def red_base(self, real, ids):
        raise c.PolicyError("the base is red: a test fails")

    def fix_lane(self, n, why=None, *, reviewed=True):
        name = f"parser{n}.py"
        with open(os.path.join(self.repo, name), "w") as f:
            f.write("rows = None\n")
        self.git("add", name)
        self.git("commit", "-qm", f"initial parser {n}")
        check = f"python3 -B -c 'import parser{n}; assert parser{n}.rows == []'"
        tid = self.lane(n, name, text="rows = []\n", ac=check, when=OLD, tier="M", reviewed=reviewed)
        self.fm("task", "set", tid, "type=FIX")
        text = report(tid, f"Parser {n}") + (f"- **WHY-NOT-CAUGHT:** {why}\n" if why else "")
        text += "CAUSE: rows started as None\nSITES-CHECKED: none: one parser\nCALLERS-TESTED: none: no caller\n"  # T-10710
        self.hook("SubagentStop", {"agent_type": "sampo:builder", "agent_id": f"a1b2c3d{n}",
                                   "last_assistant_message": text})
        return tid

    def test_why_not_caught_close_fields_leave_only_the_real_proof_hold_before_a_train(self):
        answered = self.fix_lane(1, "No test covered an empty row.")
        missing = self.fix_lane(2)
        self.audited(answered, missing)
        # Missing red-to-green proof keeps the pre-train warning visible even for
        # lines the land would otherwise draft. Stop before either fixture merges.
        _, err, _ = self.run_land(self.red_base)
        warnings = [line for line in err.splitlines() if "lands but its close will be refused" in line]
        self.assertEqual(len(warnings), 2, err)
        for tid in (answered, missing):
            line = next(line for line in warnings if tid in line)
            self.assertIn("no red→green proof", line)
            self.assertEqual("why-not-caught missing" in line, tid == missing, line)

    def test_why_not_caught_section_survives_accept_train_and_finish_without_a_draft(self):
        why = "No regression check exercised the parser on an empty input."
        tid = self.fix_lane(1, why, reviewed=False)
        self.assertFalse(self.brief(tid).section("Why not caught").strip())
        self.fm("task", "prove", tid, "--run", dict(self.brief(tid).verify_cmds())[1])
        accepted = self.fm("lane", "accept", tid, "--audit", "intent", "read parser", "matches the brief",
                           "--audit", "edge", "empty input", "no crash", "--no-land")
        self.assertNotIn("why-not-caught missing", accepted.stdout + accepted.stderr)
        self.assertTrue(self.brief(tid).meta.get("accepted_tip"), accepted.stdout)
        self.train(tid)
        with self.in_project():
            refusal, _ = train._close(self.p, self.repo, tid, draft=False)
        self.assertFalse(refusal, refusal)
        closed = self.brief(tid)
        self.assertEqual(closed.status, "done")
        self.assertEqual(closed.section("Why not caught").strip(), why)

    def test_close_pass_a_land_stopped_by_its_first_train_closes_its_leftovers_before_it_returns(self):
        left = self.leftovers(3)
        a = self.lane(9, "nine.txt", when=OLD)
        self.audited(a)
        self.returned(a, "Lane 9")
        with mock.patch.object(train, "CLOSE_WORKERS", 2), \
                mock.patch.object(train, "close_landed", wraps=train.close_landed) as batches:
            got, err, closes = self.run_land(self.red_base)
        self.assertIn("the base is red", got["stopped"], got)
        self.assertEqual([call.args[2] for call in batches.call_args_list], [left[:2], left[2:]])
        self.assertCountEqual(closes[:2], left[:2])  # workers within a round can acquire their claims in either order
        self.assertEqual(closes[2:], left[2:])
        self.assertEqual(got["closed"], left, err)
        self.assertEqual([self.brief(t).status for t in left], ["done"] * 3, err)
        self.assertNotIn("left merged and open for the next land", err, "nothing is left for the next land")

    def test_close_pass_is_bounded_by_its_budget_and_the_rest_is_named_for_the_next_land(self):
        left = self.leftovers(2)
        a = self.lane(9, "nine.txt", when=OLD)
        self.audited(a)
        self.returned(a, "Lane 9")
        with mock.patch.dict(os.environ, {"FOREMAN_CLOSE_PASS_S": "0"}):
            got, err, closes = self.run_land(self.red_base)
        self.assertEqual(closes, [], f"a zero budget closes nothing: {closes}")
        self.assertEqual([self.brief(t).status for t in left], ["active"] * 2, err)
        self.assertIn(f"left merged and open for the next land: {', '.join(left)}", err, err)


TIMEOUT = "not finished: the tests linked to its changes timed out at 600 s (sampo check --affected); its lane is kept"
OTHER = "not finished: a linked test failed: test_x.Y; its lane is kept"


class HandCloseRefusalNotRetried(LandCase):
    def refused(self, tid, ages_min, why, tip="abc1234", code="old"):
        p = c.find_project(self.repo)
        b = c.find_brief(p, tid)
        for age in ages_min:
            b.append_log(f"land: close refused: {why} @ {train._brief_hash(b)} {tip} {code}",
                         ts=c.iso(time.time() - age * 60))
        c.save_brief(p, b)
        return c.find_brief(p, tid)

    def asked(self, b, tip="abc1234", code="new"):
        with mock.patch.object(train, "_code_id", lambda: code):
            return train._refused_before(b, tip)

    def test_a_timeout_holds_at_an_unchanged_tip_through_a_code_change_and_the_backoff(self):
        a = self.lane(1, "a.txt", when=OLD)
        b = self.refused(a, [300], TIMEOUT)  # one refusal, 5 h ago: a code-only change retried it after 10 minutes
        self.assertEqual(self.asked(b), TIMEOUT, "the code changed, the backoff passed: still no retry")
        self.assertEqual(self.asked(b, code="old"), TIMEOUT, "the same code: no retry")

    def test_a_timeout_that_ended_a_sampo_verb_holds_too(self):
        a = self.lane(2, "b.txt", when=OLD)
        why = "timed out: `sampo task finish` was ended after 900s; its lane is kept"
        self.assertEqual(self.asked(self.refused(a, [120], why)), why)

    def test_a_tip_or_brief_change_retries_a_timeout_at_once(self):
        a = self.lane(3, "c.txt", when=OLD)
        b = self.refused(a, [300], TIMEOUT)
        self.assertIsNone(self.asked(b, tip="def5678"), "the lane moved")
        p = c.find_project(self.repo)
        b.set_section("Notes", "a line the builder added")
        c.save_brief(p, b)
        self.assertIsNone(self.asked(c.find_brief(p, a)), "the brief changed")

    def test_a_landed_fix_releases_a_timeout(self):
        a = self.lane(4, "d.txt", when=OLD)
        b = self.refused(a, [300], TIMEOUT)
        p = c.find_project(self.repo)
        b.append_log(f"{train.QUEUED_AGAIN}: T-9000 landed")
        c.save_brief(p, b)
        self.assertIsNone(self.asked(c.find_brief(p, a)))

    def test_another_reason_still_retries_after_a_code_change_and_its_backoff(self):
        a = self.lane(5, "e.txt", when=OLD)
        self.assertIsNone(self.asked(self.refused(a, [300], OTHER)), "only a timeout is held through a code change")

    def test_old_timeouts_expire_even_for_the_same_brief_tip_and_code(self):
        a = self.lane(6, "f.txt", when=OLD)
        b = self.refused(a, [420], TIMEOUT)
        for code in ("old", "new"):
            self.assertIsNone(self.asked(b, code=code))
