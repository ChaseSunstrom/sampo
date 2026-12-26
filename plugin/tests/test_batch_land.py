"""T-13445: `sampo lane land-batch ID` does the tail of a lead batch for one finished lane: accept with the brief's audits
(no background land), the adversary review at the tip when the lane is risky or SECURITY, a direct merge retried on the
trunk lock up to --deadline (stopping at once on a hold a retry cannot change), then the laneless close pass once no
other `lane land --merged` runs. A dry run is the default. Every process, clock and git call is an injected fake here."""
# map-links: plugin/lib/sampo/batchland.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/cli.py
import os
import tempfile
import types
import unittest

from helpers import SampoTestCase  # noqa: F401 (puts plugin/lib on sys.path)
from sampo import batchland
from sampo import core as c
from sampo import cli
from sampo import lanes

AUDITS = ("intent | read each member against its brief | the members do what they ask\n"
          "adversary | the gate path and the trust files | nothing new is trusted\n"
          "edge | empty batch; a moved lane | each pinned by a test\n"
          "operator | the dry run prints its plan | visible lines\n"
          "maintainer | each member in its own module | no stray code\n")


class Brief:
    """The few brief fields land-batch reads: id, type, tier, meta and the sections."""

    def __init__(self, ptier=None, type_="FEATURE", tier="M", audits=AUDITS, lane="/tmp/lane-T-1"):
        self.id, self.type, self.tier = "T-1", type_, tier
        self.meta = {"lane": lane, "lane_branch": "foreman/T-1"}
        if ptier:
            self.meta["ptier"] = ptier
        self._sections = {"Audits": audits} if audits is not None else {}

    def section(self, name):
        return self._sections.get(name, "")


class Ops:
    """Fake process, git and clock. `script` maps an argv prefix to a list of (rc, text) replies, one per call."""

    def __init__(self, script=None, on_trunk_after=None, other_lands=0, tips=None, merge_cost=0):
        self.script = dict(script or {})
        self.calls, self.slept, self.stopped, self.notes = [], [], [], []
        self.clock = 0.0
        self.trunk_after = on_trunk_after  # the try number (merge calls) after which the lane is on trunk
        self.merges = 0
        self.merged = False
        self.other_lands = other_lands  # how many polls see another `lane land --merged` running
        self.tips = list(tips or [])  # the lane's tip at each read; "tip0" once they run out
        self.merge_cost = merge_cost  # seconds one merge try takes on the clock

    def tip(self, branch):
        return self.tips.pop(0) if self.tips else "tip0"

    def run(self, argv, timeout):
        self.calls.append(list(argv))
        if argv[:2] == ["lane", "merge"]:
            self.merges += 1
            self.clock += self.merge_cost
            if self.trunk_after is not None and self.merges >= self.trunk_after:
                self.merged = True
        for prefix, replies in self.script.items():
            if list(argv[:len(prefix)]) == list(prefix) and replies:
                return replies.pop(0) if len(replies) > 1 else replies[0]
        if argv[:2] == ["audit", "run"]:  # the review's verdict line when it clears the tip
            return 0, f"{argv[2]}: adversary ok."
        return 0, ""

    def note(self, line):
        self.notes.append(line)

    def sleep(self, s):
        self.slept.append(s)
        self.clock += s

    def now(self):
        return self.clock

    def on_trunk(self, branch):
        return self.merged

    def land_merged_running(self):
        if self.other_lands > 0:
            self.other_lands -= 1
            return True
        return False

    def stop_group(self, pid):
        self.stopped.append(pid)
        return f"stopped auto land {pid}"

    def verbs(self):
        return [a[:2] for a in self.calls]


def proj(lane=None):
    return types.SimpleNamespace(lane=lane, slug="repo", root="/tmp/repo", dir="/tmp/repo/.sampo")


def args(run=False, why="READ: batch of one", deadline=None, audits=None, json=False):
    return types.SimpleNamespace(action="land-batch", id="T-1", run=run, why=why, deadline=deadline, audits=audits,
                                 json=json)


def go(b, ops, **kw):
    return batchland.run(proj(), args(run=True, **kw), "/tmp/repo", b, ops)


class Audits(unittest.TestCase):
    def test_pipe_lines_parse_to_lens_how_result(self):
        rows = batchland.parse_audits(AUDITS, "Audits")
        self.assertEqual(rows[0], ("intent", "read each member against its brief", "the members do what they ask"))
        self.assertEqual(len(rows), 5)

    def test_a_result_may_hold_a_pipe(self):
        rows = batchland.parse_audits("edge | a | ok | with a pipe\n", "Audits")
        self.assertEqual(rows, [("edge", "a", "ok | with a pipe")])

    def test_a_malformed_line_is_named(self):
        with self.assertRaises(cli.UsageError) as cm:
            batchland.parse_audits("intent | ok | fine\nbad line\n", "Audits")
        self.assertIn("line 2", str(cm.exception))

    def test_the_brief_section_is_the_default_source(self):
        self.assertEqual(len(batchland.audit_rows(Brief(), None)), 5)

    def test_a_file_overrides_the_section(self):
        with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False) as f:
            f.write("intent | only | this\n")
        self.addCleanup(os.unlink, f.name)
        self.assertEqual(batchland.audit_rows(Brief(), f.name), [("intent", "only", "this")])

    def test_no_audits_is_refused(self):
        with self.assertRaises(c.PolicyError):
            batchland.audit_rows(Brief(audits=None), None)


class Tiers(unittest.TestCase):
    def test_a_security_task_is_risky(self):
        self.assertTrue(batchland.is_risky(Brief(type_="SECURITY")))

    def test_a_stored_risky_tier_is_risky(self):
        self.assertTrue(batchland.is_risky(Brief(ptier="risky")))

    def test_a_normal_lane_is_not_risky(self):
        self.assertFalse(batchland.is_risky(Brief(ptier="normal")))


class DryRun(unittest.TestCase):
    def test_the_plan_names_every_step_and_runs_nothing(self):
        ops = Ops()
        out = batchland.run(proj(), args(run=False), "/tmp/repo", Brief(), ops)["text"]
        self.assertEqual(ops.calls, [])
        self.assertIn("dry run", out)
        # Both sources of operator guidance must describe what happens on a contradictory report.
        self.assertRegex(out, r"(?i)hold.*background land")
        self.assertRegex(batchland.__doc__, r"(?i)unexpected [^.,;]+hold")
        for want in ("lane accept T-1 --no-land", "lane merge T-1 --now --skip-judge --past-review", "lane land --merged"):
            self.assertIn(want, out)
        self.assertIn("skipped", out)  # a normal lane: no adversary review

    def test_a_risky_plan_includes_the_adversary_review(self):
        out = batchland.run(proj(), args(run=False), "/tmp/repo", Brief(type_="SECURITY"), Ops())["text"]
        self.assertIn("audit run T-1 --lens adversary --timeout 1800", out)


class Run(unittest.TestCase):
    def test_steps_run_in_order_with_the_risky_review(self):
        ops = Ops(on_trunk_after=1)
        go(Brief(ptier="risky"), ops)
        self.assertEqual(ops.verbs(), [["lane", "accept"], ["audit", "run"], ["lane", "merge"], ["lane", "land"]])
        accept = ops.calls[0]
        self.assertIn("--no-land", accept)
        self.assertEqual(accept.count("--audit"), 5)
        self.assertEqual(ops.calls[1], ["audit", "run", "T-1", "--lens", "adversary", "--timeout", "1800"])
        self.assertEqual(ops.calls[2], ["lane", "merge", "T-1", "--now", "--skip-judge", "--past-review", "--why",
                                        "READ: batch of one"])
        self.assertEqual(ops.calls[3], ["lane", "land", "--merged"])

    def test_a_normal_lane_skips_the_review(self):
        ops = Ops(on_trunk_after=1)
        go(Brief(ptier="normal"), ops)
        self.assertNotIn(["audit", "run"], ops.verbs())
        self.assertEqual(ops.verbs()[-1], ["lane", "land"])

    def test_an_accept_refusal_stops_before_the_merge(self):
        ops = Ops(script={("lane", "accept"): [(1, "refused: the lane check is red")]}, on_trunk_after=1)
        with self.assertRaises(c.PolicyError) as cm:
            go(Brief(), ops)
        self.assertIn("red", str(cm.exception))
        self.assertNotIn(["lane", "merge"], ops.verbs())
        self.assertNotIn(["lane", "land"], ops.verbs())

    def test_unexpected_background_work_holds_the_batch_without_signalling(self):
        out = "accepted\nland started in the background (pid 4242, log /tmp/x.log); it trains T-1 first.\n"
        ops = Ops(script={("lane", "accept"): [(0, out)]}, on_trunk_after=1)
        with self.assertRaisesRegex(c.PolicyError, "no-land"):
            go(Brief(), ops)
        self.assertEqual(ops.stopped, [])
        self.assertEqual(ops.verbs(), [["lane", "accept"]])

    def test_a_failed_accept_never_acts_on_process_ids_in_its_output(self):
        for rc in (1, 124):
            with self.subTest(rc=rc):
                out = "land started in the background (pid 1234, log x)"
                ops = Ops(script={("lane", "accept"): [(rc, out)]})
                with self.assertRaisesRegex(c.PolicyError, "accept refused"):
                    go(Brief(), ops)
                self.assertEqual(ops.stopped, [])
                self.assertEqual(ops.merges, 0)

    def test_the_merge_retries_on_the_trunk_lock_then_lands(self):
        ops = Ops(script={("lane", "merge"): [(1, "waiting for the trunk lock"), (1, "waiting for the trunk lock"),
                                              (0, "merged")]}, on_trunk_after=3)
        go(Brief(), ops)
        self.assertEqual(ops.merges, 3)
        self.assertEqual(ops.slept, [60, 60])
        self.assertEqual(ops.verbs()[-1], ["lane", "land"])

    def test_a_hold_a_retry_cannot_change_stops_at_once(self):
        ops = Ops(script={("lane", "merge"): [(1, "T-1 is not reviewed at this tip")]}, on_trunk_after=None)
        with self.assertRaises(c.PolicyError) as cm:
            go(Brief(), ops)
        self.assertIn("not reviewed at this tip", str(cm.exception))
        self.assertEqual(ops.merges, 1)
        self.assertEqual(ops.slept, [])
        self.assertNotIn(["lane", "land"], ops.verbs())

    def test_a_land_stage_hold_stops_at_once(self):
        held = "sampo lane merge: held: the land stage asks (user); a person answers yes at a terminal, nothing ran"
        ops = Ops(script={("lane", "merge"): [(1, held)]}, on_trunk_after=None)
        with self.assertRaises(c.PolicyError) as cm:
            go(Brief(), ops)
        self.assertIn("held: the land stage", str(cm.exception))
        self.assertEqual(ops.merges, 1)

    def test_a_lost_names_refusal_stops_after_one_try(self):  # T-13768: 'lost' was in no phrase list, so it retried 3 h
        lost = ("T-1: held (lost): the lane's own diff removes 2 trunk def or class names it does not re-add (a, b); "
                "a removal meant as is is named by a `removes: NAME` line in the brief; nothing was merged\n"
                "(Next: sampo next)")
        ops = Ops(script={("lane", "merge"): [(1, lost)]}, on_trunk_after=None)
        with self.assertRaises(c.PolicyError) as cm:
            go(Brief(), ops)
        self.assertIn("removes 2 trunk def or class names", str(cm.exception))
        self.assertEqual(ops.merges, 1)
        self.assertEqual(ops.slept, [])
        self.assertNotIn(["lane", "land"], ops.verbs())

    def test_a_try_line_quotes_the_refusal_not_the_next_hint(self):  # T-13768: every try printed only the footer
        busy = "T-1: the trunk lock is busy, nothing was merged\n(Next: sampo next)"
        ops = Ops(script={("lane", "merge"): [(1, busy)]}, on_trunk_after=2)
        go(Brief(), ops)
        tries = [n for n in ops.notes if n.startswith("try 1")]
        self.assertEqual(len(tries), 1, ops.notes)
        self.assertIn("the trunk lock is busy", tries[0])
        self.assertNotIn("Next: sampo next", tries[0])

    def test_the_stop_quotes_the_line_that_names_the_hold(self):  # a self-change refusal ends in advice, not the reason
        self_gate = ("T-1: held (self): the self-change gate holds lane:\n  sampo/x.py\n"
                     "Only the user's yes passes it: fm ask T-1 core --why \"...\", then merge again\n(Next: sampo next)")
        ops = Ops(script={("lane", "merge"): [(1, self_gate)]}, on_trunk_after=None)
        with self.assertRaises(c.PolicyError) as cm:
            go(Brief(), ops)
        self.assertIn("the self-change gate holds lane", str(cm.exception))
        self.assertNotIn("(Next", str(cm.exception))

    def test_every_hold_kind_stops_at_once(self):  # T-13768: the marker merge writes is the stop, for every Hold kind
        self.assertIn("blocked", lanes.HOLD_KINDS)
        for kind in (*lanes.HOLD_KINDS, "future_gate"):
            with self.subTest(kind=kind):
                text = f"T-1: held ({kind}): some reason; nothing was merged\n(Next: sampo next)"
                ops = Ops(script={("lane", "merge"): [(1, text)]}, on_trunk_after=None)
                with self.assertRaises(c.PolicyError) as cm:
                    go(Brief(), ops)
                self.assertEqual(ops.merges, 1)
                self.assertEqual(ops.slept, [])
                self.assertIn(f"held ({kind})", str(cm.exception))

    def test_a_refused_past_review_preserves_the_underlying_hold_kind(self):
        from sampo import fastmerge, train
        from unittest import mock
        original = lanes.Hold("this lane is blocked", "blocked")
        with mock.patch.object(fastmerge, "_review_pass", return_value="the review stays"), \
                mock.patch.object(train, "_secret_hold", return_value=""), \
                mock.patch.object(lanes, "land_holds", return_value=original):
            held, = fastmerge._holds(proj(), "/tmp/repo", [(Brief(), "tip")], past_review=True)
        self.assertIn("--past-review refused: the review stays", held)
        self.assertEqual(getattr(held, "kind", None), "blocked")

    def test_a_current_cli_hold_wins_over_earlier_output_and_usage(self):
        text = ("sampo: running the lane's own plugin at /tmp/lane\n"
                "T-2: held (review): stale result\n"
                "sampo: refused: T-1: held (blocked): this brief is blocked; nothing was merged\n"
                "Example: sampo lane merge T-1\nNext: sampo next")
        ops = Ops(script={("lane", "merge"): [(2, text)]})
        with self.assertRaises(c.PolicyError) as cm:
            go(Brief(), ops)
        self.assertIn("held (blocked): this brief is blocked", str(cm.exception))
        self.assertNotIn("stale result", str(cm.exception))
        self.assertNotIn("Next:", str(cm.exception))
        self.assertEqual((ops.merges, ops.slept), (1, []))

    def test_a_hold_for_another_lane_or_a_mention_does_not_stop_a_busy_lock_retry(self):
        text = ("note: held (lost): prior report\nT-2: held (review): not reviewed at this tip\n"
                "sampo: refused: T-1: the trunk lock is busy\nExample: sampo lane merge T-1\n"
                "Next: sampo next --why conflict")
        ops = Ops(script={("lane", "merge"): [(2, text), (0, "merged")]}, on_trunk_after=2)
        go(Brief(), ops)
        self.assertEqual((ops.merges, ops.slept), (2, [60]))
        self.assertIn("the trunk lock is busy", next(n for n in ops.notes if n.startswith("try 1")))

    def test_transient_lock_and_timeout_reasons_win_over_progress(self):
        for reason in ("sampo: lock busy (another sampo or hook is writing; retry)", "(timed out after 3600 s)"):
            with self.subTest(reason=reason):
                ops = Ops(script={("lane", "merge"): [(3, f"progress\n{reason}\nNext: sampo lane merge T-1")]})
                with self.assertRaises(c.PolicyError) as cm:
                    go(Brief(), ops, deadline=0)
                self.assertIn(reason, str(cm.exception))
                self.assertIn(reason, next(n for n in ops.notes if n.startswith("try 1")))

    def test_the_give_up_keeps_the_last_reason_ahead_of_advice(self):
        text = "sampo: refused: T-1: trunk busy\nTry again after the land\nNext: sampo next"
        ops = Ops(script={("lane", "merge"): [(2, text)]})
        with self.assertRaises(c.PolicyError) as cm:
            go(Brief(), ops, deadline=0)
        self.assertIn("trunk busy", str(cm.exception))
        self.assertNotIn("Next:", str(cm.exception))
        self.assertEqual((ops.merges, ops.slept), (1, []))

    def test_a_late_task_hold_from_the_final_recheck_stops_the_batch(self):
        text = f"sampo: refused: nothing was merged: T-1: {lanes.BLOCKED_LANE}\nNext: sampo next"
        ops = Ops(script={("lane", "merge"): [(2, text)]})
        with self.assertRaises(c.PolicyError) as cm:
            go(Brief(), ops)
        self.assertEqual((ops.merges, ops.slept), (1, []))
        self.assertIn(lanes.BLOCKED_LANE, str(cm.exception))

    def test_ancestry_still_decides_whether_the_lane_landed(self):
        ops = Ops(script={("lane", "merge"): [(1, "T-1: held (scan): stale notice")]}, on_trunk_after=1)
        go(Brief(), ops)
        self.assertEqual((ops.merges, ops.slept), (1, []))
        self.assertEqual(ops.verbs()[-1], ["lane", "land"])

    def test_legacy_refusals_and_actual_git_conflicts_still_stop_immediately(self):
        for reason in ("T-1: not accepted", "T-1: merge conflict", "Auto-merging x\nCONFLICT (content): x"):
            with self.subTest(reason=reason):
                ops = Ops(script={("lane", "merge"): [(1, reason)]})
                with self.assertRaises(c.PolicyError):
                    go(Brief(), ops)
                self.assertEqual((ops.merges, ops.slept), (1, []))

    def test_live_output_keeps_the_refusal_on_its_own_line(self):
        from unittest import mock
        held = "sampo: refused: T-1: held (scan): failed while waiting for the project lock"
        result = types.SimpleNamespace(returncode=2, stdout="earlier output",
                                       stderr=f"sampo: waiting for the project lock\n{held}\nNext: sampo next")
        with mock.patch.object(batchland.subprocess, "run", return_value=result):
            _, text = batchland.Live("/x").run(["lane", "merge", "T-1"], 1)
        self.assertEqual(text.splitlines(), ["earlier output", held, "Next: sampo next"])

    def test_a_review_that_does_not_clear_the_tip_stops_before_the_merge(self):  # exit 0 is not a verdict
        ops = Ops(script={("audit", "run"): [(0, "T-1: adversary changes needed: a HIGH")]}, on_trunk_after=1)
        with self.assertRaises(c.PolicyError) as cm:
            go(Brief(ptier="risky"), ops)
        self.assertIn("did not clear", str(cm.exception))
        self.assertNotIn(["lane", "merge"], ops.verbs())

    def test_a_lane_that_moves_after_its_review_is_not_merged(self):
        ops = Ops(tips=["reviewed", "moved"], on_trunk_after=1)
        with self.assertRaises(c.PolicyError) as cm:
            go(Brief(), ops)
        self.assertIn("moved after its audits", str(cm.exception))
        self.assertEqual(ops.merges, 0)

    def test_a_merge_that_runs_past_the_deadline_gives_up_without_a_negative_sleep(self):
        ops = Ops(script={("lane", "merge"): [(1, "waiting for the trunk lock")]}, on_trunk_after=None, merge_cost=120)
        with self.assertRaises(c.PolicyError) as cm:
            go(Brief(), ops, deadline=100)
        self.assertIn("gave up", str(cm.exception))
        self.assertTrue(all(s >= 0 for s in ops.slept), ops.slept)

    def test_a_zero_deadline_still_tries_the_merge_once(self):
        ops = Ops(on_trunk_after=1)
        go(Brief(), ops, deadline=0)
        self.assertEqual(ops.merges, 1)
        self.assertEqual(ops.verbs()[-1], ["lane", "land"])

    def test_three_matching_refusals_stop_without_another_wait_or_close(self):
        for text in ("sampo: refused: T-1: no active receipt", "lock busy", ""):
            with self.subTest(text=text):
                ops = Ops(script={("lane", "merge"): [(1, text)]})
                with self.assertRaises(c.PolicyError) as cm:
                    go(Brief(), ops)
                self.assertEqual((ops.merges, ops.slept), (3, [60, 60]))
                self.assertIn("3 times", str(cm.exception))
                self.assertIn(text or "no output", str(cm.exception))
                self.assertIn("T-1", ops.notes[-1])
                self.assertNotIn(["lane", "land"], ops.verbs())

    def test_distinct_failures_get_their_own_count_and_an_alternating_loop_stops(self):
        a, b = (1, "busy"), (1, "no receipt")
        ops = Ops(script={("lane", "merge"): [a, b, a, b, a]})
        with self.assertRaisesRegex(c.PolicyError, "3 times"):
            go(Brief(), ops)
        self.assertEqual((ops.merges, ops.slept), (5, [60] * 4))
        ops = Ops(script={("lane", "merge"): [a, b, a, b, (0, "merged")]}, on_trunk_after=5)
        go(Brief(), ops)
        self.assertEqual(ops.verbs()[-1], ["lane", "land"])
        self.assertEqual(ops.merges, 5)

    def test_the_deadline_gives_up_and_runs_no_close_pass(self):
        ops = Ops(script={("lane", "merge"): [(1, "lock busy")]}, on_trunk_after=None)
        with self.assertRaises(c.PolicyError) as cm:
            go(Brief(), ops, deadline=180)
        self.assertIn("gave up", str(cm.exception))
        self.assertEqual(ops.merges, 3)  # tries at 0, 60 and 120 s; the deadline is 180 s
        self.assertNotIn(["lane", "land"], ops.verbs())

    def test_the_close_pass_waits_while_another_land_merged_runs(self):
        ops = Ops(on_trunk_after=1, other_lands=2)
        go(Brief(), ops)
        self.assertEqual(ops.slept[-2:], [5, 10])
        self.assertEqual(ops.verbs()[-1], ["lane", "land"])

    def test_close_pass_backs_off(self):
        ops = Ops(on_trunk_after=1, other_lands=5)
        go(Brief(), ops)
        self.assertEqual(ops.slept[-5:], [5, 10, 20, 30, 30])
        self.assertEqual(ops.verbs()[-1], ["lane", "land"])

    def test_the_close_pass_gives_up_after_its_wait(self):
        ops = Ops(on_trunk_after=1, other_lands=10_000)
        with self.assertRaises(c.PolicyError) as cm:
            go(Brief(), ops)
        self.assertIn("did not run", str(cm.exception))
        self.assertNotIn(["lane", "land"], ops.verbs())

    def test_a_lane_already_on_trunk_runs_only_the_close_pass(self):
        ops = Ops(on_trunk_after=1)
        ops.merged = True
        go(Brief(), ops)
        self.assertEqual(ops.verbs(), [["lane", "land"]])

    def test_run_needs_a_reason(self):
        with self.assertRaises(cli.UsageError):
            batchland.run(proj(), args(run=True, why=""), "/tmp/repo", Brief(), Ops())

    def test_a_lane_checkout_is_refused(self):
        with self.assertRaises(c.PolicyError):
            batchland.run(proj(lane="/tmp/lane"), args(run=False), "/tmp/repo", Brief(), Ops())


class Wiring(unittest.TestCase):
    def test_the_lane_verb_takes_land_batch_and_its_flags(self):
        ns = cli.build_parser().parse_args(["lane", "land-batch", "T-1", "--run", "--why", "READ", "--deadline", "60",
                                            "--audits", "/tmp/a.txt"])
        self.assertEqual(ns.action, "land-batch")
        self.assertTrue(ns.run)
        self.assertEqual(ns.deadline, 60)
        self.assertEqual(ns.audits, "/tmp/a.txt")

    def test_batch_landing_has_no_process_termination_interface(self):
        # The batch may refuse a merge. Only the supervisor owns process lifetimes.
        import signal
        self.assertNotIn(signal, vars(batchland).values())
        self.assertFalse(hasattr(batchland.Live, "stop_group"))
        self.assertFalse(hasattr(batchland, "_is_background_land"))

    def test_live_accept_output_never_signals_any_group(self):
        from unittest import mock
        for pid in ("0", str(os.getpid()), "9" * 5000):
            with self.subTest(length=len(pid)):
                ops = batchland.Live("/x", quiet=True)
                out = f"land started in the background (pid {pid}, log x)"
                with mock.patch.object(ops, "on_trunk", return_value=False), \
                        mock.patch.object(ops, "tip", side_effect=AssertionError("advanced past acceptance")), \
                        mock.patch.object(ops, "run", return_value=(0, out)) as run, \
                        mock.patch.object(batchland.os, "killpg") as killpg:
                    with self.assertRaises(c.PolicyError):
                        go(Brief(), ops)
                    killpg.assert_not_called()
                    run.assert_called_once()

    def test_a_running_close_pass_is_the_landers_own_lock(self):  # T-13572: no second /proc scan
        from unittest import mock
        from sampo import train
        with tempfile.TemporaryDirectory() as d, mock.patch.object(c, "find_project", return_value=types.SimpleNamespace(dir=d)):
            ops = batchland.Live("/x")
            self.assertFalse(ops.land_merged_running())
            with c.lock(os.path.join(d, train.MERGED_LOCK), timeout=1):
                self.assertTrue(ops.land_merged_running())


if __name__ == "__main__":
    unittest.main()
