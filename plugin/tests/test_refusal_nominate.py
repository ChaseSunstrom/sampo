"""T-5287: a rule with 3 false refusals in 7 days files one FIX in the Sampo project itself: the pass that records the
third (forgive, after its guard_false_refusal event) counts the rule with the ledger kinds index, and at 3 with the rule
absent from the project risk folder's nominated marker it marks the rule and starts the capture detached (announce's
pattern, so no hook path loads briefs). The child files through eco.capture_once into the foreman home project, keyed by
the rule, source self, confirm set, naming the rule and its counts, never a command. None at 2, none twice however many
passes and sessions follow, and a capture that could not start leaves the rule unmarked."""
import json
import os
import subprocess
import sys
from unittest import mock

from test_hooks import HookCase

from sampo import core as c
from sampo import risk


class RefusalNominate(HookCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.task()
        self.p = self.project()
        self.spawns = []

    def one(self, j, rule="r-nom", cat="rm-outside", sid="s1"):
        """One false refusal: a block the session rewrote and passed (T-4742's matching). -> forgive's answer."""
        # the detail names the blocked path (home), not the rewrite's (repo): a pass naming the block's own
        # target is no rewrite (T-4742's _names), so the fixture must not make the two the same path
        risk.note_block(self.p, sid, "Bash", f"rm -rf ~/zzz-n{j}", cat, rule,
                        f"recursive delete of {self.home}/zzz-n{j}")
        return risk.forgive(self.p, sid, "Bash", f"rm -rf ./zzz-n{j}")

    def refuse(self, k, rule="r-nom", cat="rm-outside", sid="s1"):
        """k false refusals of one rule, each a block the session rewrote and passed (T-4742's matching)."""
        for j in range(k):
            self.assertTrue(self.one(j, rule, cat, sid))

    def events(self, kind="guard_false_refusal"):
        return [e.get("data") or {} for e in c.ledger_events(self.p, kinds=[kind], since="2000-01-01T00:00:00Z")]

    def spawning(self, ok=True):
        return mock.patch.object(risk, "_spawn_nominate",
                                 side_effect=lambda r, n, marker="": self.spawns.append((r, n)) or ok)

    def test_the_third_false_refusal_of_one_rule_in_7_days_starts_the_capture_once(self):
        with self.spawning():
            self.refuse(3)
        self.assertEqual(self.spawns, [("r-nom", 3)])
        self.assertEqual(risk._nominated(self.p), ["r-nom"])
        self.assertEqual(len(self.events()), 3)
        self.assertEqual(self.events()[0], {"category": "rm-outside", "rule": "r-nom"})
        self.assertEqual(len(self.events("guard_forgiven")), 3)  # T-4742's refund is unchanged
        risk._MEMO.clear()
        s = risk.status(self.p)
        self.assertEqual((s["spent"], s["excused"]), (0, 3))  # the new event spends no point

    def test_two_false_refusals_file_nothing(self):
        with self.spawning():
            self.refuse(2)
        self.assertEqual(self.spawns, [])
        self.assertEqual(risk._nominated(self.p), [])

    def test_once_per_rule_however_many_passes_follow(self):
        with self.spawning(), mock.patch.object(risk, "cap", return_value=50):  # past the day's refund cap the passes still run
            self.refuse(5)
        self.assertEqual(self.spawns, [("r-nom", 3)])  # the 4th and 5th refusals find the rule marked
        self.assertEqual(risk._nominated(self.p), ["r-nom"])

    def test_the_count_spans_sessions_of_one_week(self):
        with self.spawning():
            self.refuse(2, sid="s1")
            self.refuse(1, sid="s2")  # another session of the same project: the rule is already at 3
        self.assertEqual(self.spawns, [("r-nom", 3)])

    def test_past_the_refund_cap_the_refusal_is_still_recorded_and_counts(self):
        # T-4332's decision: the event is written before the half-cap that limits the refund, so the count is uncapped,
        # and one pass settles one block whether or not its point comes back (cap 4 -> 2 refunds in a day)
        with self.spawning(), mock.patch.object(risk, "cap", return_value=4):
            for j in range(2):
                self.assertTrue(self.one(j))
            self.assertFalse(self.one(2))  # settled and recorded; the point does not come back
        self.assertEqual(len(self.events()), 3)  # every refusal recorded, past the cap or not
        self.assertEqual(len(self.events("guard_forgiven")), 2)  # the cap limits the refund, not the count
        self.assertEqual(self.spawns, [("r-nom", 3)])
        self.assertEqual(risk._nominated(self.p), ["r-nom"])

    def test_a_nomination_bug_leaves_a_trace_and_never_costs_the_forgive(self):
        # review LOW: the swallow must not be silent — a systematic bug would kill every nomination with no trace
        with self.spawning(), mock.patch.object(risk, "_false_refusals", side_effect=ValueError("bad index")):
            for j in range(3):
                self.assertTrue(self.one(j))  # the forgive rides on whatever the nomination does
        evs = [e.get("data") or {}
               for e in c.ledger_events(self.p, kinds=["guard_nominate_failed"], since="2000-01-01T00:00:00Z")]
        self.assertEqual(len(evs), 3)  # one trace per pass, not silence
        self.assertEqual(risk._nominated(self.p), [])

    def test_a_child_that_could_not_file_unmarks_the_rule_and_leaves_a_trace(self):
        # review MEDIUM: a child that dies after the mark would leave the rule marked forever, the FIX never filed
        path = os.path.join(risk._dir(self.p), risk.NOMINATED)
        c.write_atomic(path, json.dumps(["r-file"]))
        with mock.patch("sampo.eco.capture_once", side_effect=OSError("ledger unreadable")):
            b = risk.nominate("r-file", 3, path)
        self.assertIsNone(b)
        self.assertEqual(risk._nominated(self.p), [])  # unmarked: a later pass tries again
        home = c.foreman_home()
        sp = c.find_project(home, create=True) or c.init_project(home)
        evs = [e.get("data") or {}
               for e in c.ledger_events(sp, kinds=["guard_nominate_failed"], since="2000-01-01T00:00:00Z")]
        self.assertEqual(len(evs), 1)
        self.assertEqual(evs[0].get("rule"), "r-file")

    def test_a_child_that_fails_before_filing_starts_unmarks_the_rule_too(self):
        # review LOW: a failure ahead of the filing (here the count's parse) must not leave the rule marked forever
        path = os.path.join(risk._dir(self.p), risk.NOMINATED)
        c.write_atomic(path, json.dumps(["r-early"]))
        self.assertIsNone(risk.nominate("r-early", "not-a-count", path))
        self.assertEqual(risk._nominated(self.p), [])

    def test_the_hook_path_loads_no_briefs(self):
        with mock.patch.object(c, "load_briefs", side_effect=AssertionError("the hook path loaded briefs")):
            with self.spawning():
                self.refuse(3)
        self.assertEqual(self.spawns, [("r-nom", 3)])

    def test_a_capture_that_could_not_start_leaves_the_rule_unmarked(self):
        with self.spawning(ok=False):
            self.refuse(3)
        self.assertEqual(self.spawns, [("r-nom", 3)])  # tried...
        self.assertEqual(risk._nominated(self.p), [])  # ...and restored: a later pass tries again

    def test_the_spawn_is_a_detached_child_of_the_isolated_interpreter(self):
        # the marker path travels with the child: it unmarks the rule there when the filing fails (review MEDIUM)
        marker = os.path.join(self.home, "risk", "nominated.json")
        self.assertFalse(risk._spawn_nominate("r-detach", 3, marker))  # the test's home sets FOREMAN_NO_BACKGROUND: nothing starts
        env = {k: v for k, v in os.environ.items() if k != "FOREMAN_NO_BACKGROUND"}
        with mock.patch.dict(os.environ, env, clear=True), mock.patch.object(subprocess, "Popen") as pop:
            self.assertTrue(risk._spawn_nominate("r-detach", 3, marker))
        args, kw = pop.call_args
        self.assertEqual(args[0][0], sys.executable)
        self.assertIn("-I", args[0])
        self.assertIn(risk._NOMINATE, args[0])
        self.assertEqual(args[0][-3:], ["r-detach", "3", marker])
        self.assertTrue(kw["start_new_session"])
        self.assertEqual(kw["cwd"], os.sep)

    def test_the_detached_capture_files_one_confirm_fix_naming_the_rule_and_its_counts(self):
        b = risk.nominate("r-file", 4)
        self.assertTrue(b.meta.get("confirm"))
        self.assertIn("r-file", b.title)
        self.assertIn("4", b.title)
        raw = b.section("Raw request")
        self.assertIn("CONTEXT: guard false refusals r-file, ", raw)
        self.assertNotIn("rm -rf", raw)  # never a command
        home = c.foreman_home()
        sp = c.find_project(home, create=True) or c.init_project(home)
        self.assertEqual(len([x for x in c.load_briefs(sp, include_archive=True) if x.id == b.id]), 1)
        b2 = risk.nominate("r-file", 4)  # the same rule again: the one brief it filed, not a second
        self.assertEqual(b2.id, b.id)

    def test_the_event_and_the_filed_fix_hold_never_the_command(self):
        # a dummy PAT (ghp_ + 24: c.redact masks it, as a real one): the "-" keeps the per-j commands distinct, so none
        # is marked a retry of another, and the masked block still reads alike to the rewrite's basename
        secret = "ghp_a1B2c3D4a1B2c3D4e5F6g7H8"  # pragma: allowlist secret
        for j in range(3):
            risk.note_block(self.p, "s1", "Bash", f"rm -rf ~/zzz-i-{secret}-{j}", "rm-outside", "r-sec",
                            f"recursive delete of {self.home}/zzz-i-{secret}-{j}")
            self.assertTrue(risk.forgive(self.p, "s1", "Bash", f"rm -rf ./zzz-i{j}"))
        self.assertEqual(len(self.events()), 3)
        self.assertNotIn(secret, json.dumps(self.events()))
        with self.spawning():
            b = risk.nominate("r-sec", 3)
        self.assertNotIn(secret, b.title + b.section("Raw request"))