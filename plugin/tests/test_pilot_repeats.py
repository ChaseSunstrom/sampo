"""T-8328: the repeat check (core.repeat_check) raised an urgent andon for three pilot outcomes in a row with one reason,
though most of those reasons are the pilot's verdicts, not its failures: a changes-needed review, a close gate's refusal,
a budget hold. The pilot now marks its verdicts (pilot_done verdict=True) and a verdict ends a streak and raises nothing.
The text is never matched: a defect can share a verdict's wording (an unparsed reviewer reply inside a changes-needed
reason), so it stays a defect (verdict=False) and still raises. One test per batch member, named for it: T-6878, T-7127,
T-7165, T-7543, T-7584, T-7687, T-8191, T-8236."""
import os
import subprocess
import unittest
from unittest import mock

from test_lanepilot import PilotCase

from sampo import core as c
from sampo import lanepilot
from sampo import pilotsig


def accept_proc(stdout, returncode):
    """The accept's process as trunk's _accept runs it: a Popen whose communicate() gives its output."""
    proc = mock.Mock(returncode=returncode)
    proc.communicate.return_value = (stdout, "")
    return mock.patch.object(subprocess, "Popen", return_value=proc)


class RepeatTrips(PilotCase):

    def seed(self, why, verdict=False, outcome="exception", code=None, tip=None):
        data = {"outcome": outcome, "rounds": 0, "why": why, "seconds": 1.0, "verdict": verdict}
        if code:
            data["code"] = code  # T-8617: the waiting and rounds-spent states name their cause here
        if tip:
            data["tip"] = tip  # T-8617: a real defect counts once per tip it was seen at
        c.log_event(c.find_project(self.repo), "pilot_done", task=self.tid, data=data)

    def streak(self, reasons, verdict=False):
        for why in reasons:
            self.seed(why, verdict)
            c.repeat_check(c.find_project(self.repo), "pilot")

    def polls(self, n, why, code, tip=None):  # T-8617: a waiting state polled n times files nothing
        for _ in range(n):
            self.seed(why, outcome="waiting", code=code, tip=tip)
            c.repeat_check(c.find_project(self.repo), "pilot")

    def andon_lines(self):
        return [ln for ln in self.fm("next").stdout.splitlines() if "urgent andon" in ln]

    def repeats(self):
        return [b for b in c.load_briefs(c.find_project(self.repo)) if b.title.startswith("Repeated exception")]

    def assertNoAndon(self, reasons):
        self.streak(reasons, verdict=True)
        self.assertEqual(self.andon_lines(), [])
        self.assertEqual(self.repeats(), [])

    def assertAndon(self, reasons, needle):
        self.streak(reasons)
        lines = self.andon_lines()
        self.assertEqual(len(lines), 1, lines)
        self.assertIn(needle, lines[0])
        self.assertEqual(len(self.repeats()), 1)

    def test_changes_needed_2026_11_26(self):  # T-6878
        self.assertNoAndon(["changes needed: intent, adversary, edge after 1 fix round (1 fix round spent); marked "
                            "changes_asked, not accepted: sampo next names the relay"] * 3)

    def test_changes_needed_2026_11_27(self):  # T-7165
        self.assertNoAndon(["reviewed at 06a9e57269f0, changes needed: waiting for the builder's next commit",
                            "reviewed at 9b074bd257d8, changes needed: waiting for the builder's next commit",
                            "reviewed at b685421bf9af, changes needed: waiting for the builder's next commit"])

    def test_changes_needed_2026_11_28(self):  # T-7543
        self.assertNoAndon(["changes needed: intent after 1 fix round (1 fix round spent); marked changes_asked",
                            "changes needed: adversary, edge, maintainer with no fix round run (the lane holds "
                            "uncommitted work)",
                            "changes needed: intent, adversary, edge, operator, maintainer after 1 fix round"])

    def test_changes_needed_2026_11_29(self):  # T-8236
        self.assertNoAndon(["reviewed at aa3a1669b42b, changes needed: waiting for the builder's next commit",
                            "changes needed: intent, adversary, edge after 1 fix round (sampo: refused: T-8428 not "
                            "accepted, nothing recorded: the close would refuse this lane: an open andon in the lane's "
                            "ANDON.md)",
                            "reviewed at ce2d7fd8e31c, changes needed: waiting for the builder's next commit"])

    def test_budget_exception(self):  # T-7584
        self.assertNoAndon(["budget: audit would spend about $0.14; today $104.50 of $100.00 is spent; or raise it: "
                            "fm budget set --day N --because \"<why>\""] * 3)

    def test_sampo_exception(self):  # T-8191: the close gate's refusal of the accept is a verdict
        why = ("sampo: refused: T-6713 not accepted, nothing recorded: the close would refuse this lane: "
               "an open andon in the lane's ANDON.md")
        self.assertTrue(lanepilot._gate_refusal(why))
        self.assertNoAndon([why] * 3)

    def test_a_dirty_lane_refusal_is_a_verdict_and_holds_nothing_new(self):  # T-1720
        why = ("sampo: refused: T-0089 not accepted, nothing recorded: the lane has uncommitted or ignored changes "
               "(target/os/vps.sh), so its criteria would not run at its tip. Commit tracked changes; delete ignored "
               "output (git clean -fX -- PATH), then accept again")
        self.assertTrue(lanepilot._dirty_refusal(why))
        self.assertFalse(lanepilot._gate_refusal(why), "the lane-holding predicate stays as it was")
        self.assertNoAndon([why] * 3)  # three in a row: a verdict on the lane, no repeated-exception alarm
        self.assertFalse(lanepilot._dirty_refusal("sampo: refused: T-9085 has no lane to accept"))

    def test_fm_audit_run_exception(self):  # T-7687: a real defect (no verdict from the audit), so it still raises
        self.assertAndon([("fm audit run: no verdict for intent (exit 1: Unable to connect: EAI_AGAIN) "
                           "(refused: its 1 call was denied again, so it has no verdict)")] * 3, "fm audit run")

    def test_next_reason_exception(self):  # T-7127: the footer 'Next: sampo next' is no longer an accept's reason (T-7377)
        out = ("sampo: refused: T-9085 not accepted, nothing recorded: the close would refuse this "
               "lane: speed: a sleep in a lane module\nNext: sampo next\n")
        with accept_proc(out, 1):
            code, line = lanepilot._accept(self.tid, self.repo)
        self.assertEqual(code, 1)
        self.assertTrue(line.startswith("sampo: refused: T-9085 not accepted"), line)
        self.assertNoAndon([line] * 3)

    def test_a_refusal_with_no_lane_is_a_defect(self):  # reviewer: a lane whose folder is gone is not a close-gate verdict
        why = "sampo: refused: T-9085 has no lane to accept (fm lane brief T-9085 starts a builder)"
        self.assertFalse(lanepilot._gate_refusal(why))
        self.assertAndon([why] * 3, "exception: sampo (")  # the andon names the reason's first clause, not its body

    def test_verdicts_never_raise_whatever_their_count(self):
        self.assertNoAndon(["budget: audit would spend about $0.20; today $104.50 of $100.00 is spent",
                            "changes needed: intent after 1 fix round"] * 2)
        self.assertNoAndon(["changes needed: intent after 1 fix round"] * 4)

    def test_a_defanged_defect_still_counts_with_its_plain_twin(self):  # the DEFANGED marker is not part of the streak key
        plain = "fm audit run: no verdict for intent (exit 1)"
        self.streak([plain, plain, c.DEFANGED + plain])
        self.assertEqual(len(self.andon_lines()), 1, self.andon_lines())

    def test_reply_unparsed_inside_changes_needed_is_a_defect(self):  # reviewer HIGH: the cause is a defect, not a verdict
        self.assertAndon(["changes needed: intent after 1 fix round (reply unparsed: intent); marked changes_asked, "
                          "not accepted: sampo next names the relay"] * 3, "exception: changes needed (")

    def test_refusal_the_lead_reads_inside_changes_needed_is_a_defect(self):  # reviewer HIGH: an exc refusal
        self.assertAndon(["changes needed: adversary, edge with no fix round run (the lane's git config, hooks and links "
                          "could not be read before the session); marked changes_asked, not accepted: sampo next names "
                          "the relay"] * 3, "exception: changes needed (")

    def test_not_awaiting_a_merge_is_a_wait_and_files_nothing(self):  # T-8617: the waiting outcome, not a defect
        self.polls(3, "not awaiting a merge (still running, parked, or its last merge failed)", "not-awaiting-merge")
        self.assertEqual(self.andon_lines(), [])
        self.assertEqual(self.repeats(), [])

    def test_ten_waiting_polls_file_nothing(self):  # T-8617: a builder still running is polled for hours, never a defect
        self.polls(10, "waiting for the builder's next commit", "builder-running", tip="acdba7bbeb6a")
        self.assertEqual(self.andon_lines(), [])
        self.assertEqual(self.repeats(), [])

    def test_three_real_exceptions_at_one_tip_file_nothing(self):  # T-8617: one tip is one sighting, not three
        for _ in range(3):
            self.seed("fm audit run: no verdict for intent (exit 1)", tip="acdba7bbeb6a")
            c.repeat_check(c.find_project(self.repo), "pilot")
        self.assertEqual(self.andon_lines(), [])
        self.assertEqual(self.repeats(), [])

    def test_three_real_exceptions_at_three_tips_file_one(self):  # T-8617: the same defect at three tips is a repeat
        why = "fm audit run: no verdict for intent (exit 1)"
        for tip in ("acdba7bbeb6a", "8daf71013000", "eb3cee121742"):
            self.seed(why, tip=tip)
            c.repeat_check(c.find_project(self.repo), "pilot")
        lines = self.andon_lines()
        self.assertEqual(len(lines), 1, lines)
        self.assertIn("fm audit run", lines[0])
        self.assertEqual(len(self.repeats()), 1)

    def test_repeated_observations_of_the_middle_tip_do_not_hide_a_third_distinct_tip(self):
        p = c.find_project(self.repo)
        for tip in ("acdba7bbeb6a", "8daf71013000", "8daf71013000", "eb3cee121742", "eb3cee121742"):
            self.seed("fm audit run: no verdict for intent", tip=tip)
            c.repeat_check(p, "pilot")
        self.assertEqual(len(c.repeat_andons(p)), 1)
        self.assertEqual(len(self.repeats()), 1)

    def test_an_explicitly_unreadable_tip_cannot_supply_a_third_sighting(self):
        p = c.find_project(self.repo)
        for tip in ("acdba7bbeb6a", "8daf71013000", ""):
            c.log_event(p, "pilot_done", task=self.tid, data={"outcome": "exception", "tip": tip, "why": "audit failed"})
        self.assertFalse(c.repeat_check(p, "pilot"))
        self.assertEqual(self.repeats(), [])

    def test_shared_exception_prefix_does_not_merge_distinct_codes_or_retry_signatures(self):
        p = c.find_project(self.repo)
        for field in ("code", "sig"):
            for tip, why in (("acdba7bbeb6a", "missing lens"), ("8daf71013000", "timeout"), ("eb3cee121742", "timeout")):
                data = {"outcome": "exception", "tip": tip, "why": "pilot failed: " + why, field: pilotsig.exception_key(why)}
                c.log_event(p, "pilot_done", task=self.tid, data=data)
            self.assertFalse(c.repeat_check(p, "pilot"), field)
            self.seed("a builder still runs", outcome="waiting", code="builder-running")
        self.assertEqual(self.repeats(), [])

    def test_a_wait_still_breaks_a_streak_that_includes_duplicate_tips(self):
        p = c.find_project(self.repo)
        self.seed("audit failed", tip="acdba7bbeb6a")
        self.seed("waiting for a commit", outcome="waiting", code="builder-running")
        for tip in ("8daf71013000", "8daf71013000", "eb3cee121742"):
            self.seed("audit failed", tip=tip)
        self.assertFalse(c.repeat_check(p, "pilot"))
        self.assertEqual(self.repeats(), [])

    def test_two_repeated_causes_with_the_same_headline_each_file_once(self):
        p = c.find_project(self.repo)
        for code in ("lock_unopened", "missing_ref"):
            for tip in ("acdba7bbeb6a", "8daf71013000", "eb3cee121742", "eb3cee121742"):
                self.seed("pilot failed: review unavailable", code=code, tip=tip)
                c.repeat_check(p, "pilot")
        self.assertEqual(len(c.repeat_andons(p)), 2)
        self.assertEqual(len(self.repeats()), 2)

    def test_rounds_spent_escalates_once_per_task_not_per_poll(self):  # T-8617: ten polls of one spent task, one escalation
        for _ in range(10):
            self.seed("changes needed: intent after 2 fix rounds (2 fix rounds spent)", outcome="rounds-spent",
                      code="rounds-spent", tip="acdba7bbeb6a")
            c.repeat_check(c.find_project(self.repo), "pilot")
        self.assertEqual(len(self.andon_lines()), 1, self.andon_lines())

    def test_a_defanged_verdict_still_ends_the_streak(self):  # the verdict is the flag; the marker on the text is no matter
        marked = c.DEFANGED + "changes needed: intent after 1 fix round (the diff edits the system prompt)"
        self.assertNoAndon([marked] * 3)

    def test_settle_writes_the_verdict_on_the_pilot_done_event(self):  # the flag travels from the pilot to the ledger
        p = c.find_project(self.repo)
        res = {"outcome": "exception", "rounds": 1, "why": "changes needed: intent after 1 fix round", "seconds": 1.0,
               "verdict": True}
        pilotsig._settle(p, self.tid, res, None)
        last = c.ledger_tail(p, 5, kinds=("pilot_done",))[-1]
        self.assertIs((last.get("data") or {}).get("verdict"), True)

    def test_a_footer_only_accept_gives_no_reason(self):  # T-8328 review: 'Next: sampo next' is never the accept's reason
        with accept_proc("Next: sampo next\n[Sampo: 1 line]\n", 1):
            code, line = lanepilot._accept(self.tid, self.repo)
        # trunk's default line when no reason is said (T-8560): the footer is never the reason
        self.assertEqual(code, 1)
        self.assertTrue(line.startswith("sampo lane accept exited 1"), line)
        self.assertNotIn("Next:", line)


class VerdictsFromThePilot(PilotCase):
    """T-8328 review: the verdict a pilot run returns is set where the run stops, not guessed from its text. Each test
    drives pilot() on a lane whose stub reviewer finds changes needed (a MEDIUM edge finding), with one stop mocked."""
    tier = "M"

    def setUp(self):
        super().setUp()
        for k, v in (("STUB_BAD_LENS", "edge"), ("STUB_BAD_SEV", "MEDIUM")):
            os.environ[k] = v
            self.addCleanup(os.environ.pop, k, None)

    def pilot_with(self, **stops):  # each named lanepilot function returns its value for this run
        for name, value in stops.items():
            patch = mock.patch.object(lanepilot, name, return_value=value)
            patch.start()
            self.addCleanup(patch.stop)
        return self.pilot()

    def test_a_failed_fix_session_is_a_defect_not_a_verdict(self):
        r = self.pilot_with(fix_round="fix session exited 1: boom")
        self.assertEqual(r["outcome"], "exception", r)
        self.assertIn("fix session exited 1", r["reason"])
        self.assertIs(r["verdict"], False, r)

    def test_uncommitted_work_before_the_fix_is_a_verdict(self):
        r = self.pilot_with(_dirty_before="the lane holds uncommitted work before the fix session (?? junk.py): "
                                          "the fix commit would take it")
        self.assertIs(r["verdict"], True, r)

    def test_a_budget_hold_on_the_fix_is_a_changes_line_not_a_failure(self):
        # no fix round runs under a hold, so the lane is handed back as the legacy changes line: never an exception
        r = self.pilot_with(_fix_refusal="budget: fix would spend about $0.14; today $104.50 of $100.00 is spent")
        self.assertEqual(r["outcome"], "changes", r)


class LensFailureCause(unittest.TestCase):  # T-7687: the alarm names each lens failure's cause, so it says what to fix
    def test_each_cause_has_its_own_name(self):
        from sampo import auditrun
        cases = {
            "timeout": "lens timed out after 600 s",
            "wrong model for the route": "claude exit 1: unrecognized_model qwen4-35b",
            "network": "exit 1: Unable to connect: EAI_AGAIN",
            "refused read or missing tool": "refused: its 1 call was denied again, so it has no verdict",
            "other": "exit 2: something new",
        }
        for cause, reason in cases.items():
            with self.subTest(cause=cause):
                self.assertEqual(auditrun._cause(reason), cause)
