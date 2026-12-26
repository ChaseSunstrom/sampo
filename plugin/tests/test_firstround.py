"""T-10163: the first-round checks (plugin/lib/sampo/firstround.py) a lane passes before its first paid review. Each check
has its own failing lane, one clean lane passes, one lane failing two checks names both, and the replay counts."""
import unittest

from helpers import ForemanTestCase  # noqa: F401 (sets sys.path for sampo)

from sampo import firstround


class FakeBrief:
    """The brief reads firstround makes: meta and the sections by heading."""

    def __init__(self, scope=(), request="", criteria="", close=""):
        self.meta = {"scope": list(scope)}
        self._sections = {"Raw request": request, "Acceptance criteria": criteria, "Close fields": close}

    def section(self, name):
        return self._sections.get(name, "")


CLEAN_NAMES = ["plugin/lib/sampo/firstround.py", "plugin/tests/test_firstround.py", "CHANGELOG.md"]


def clean_brief():
    return FakeBrief(scope=["plugin/lib/sampo/firstround.py", "plugin/tests/test_firstround.py"],
                     request="Add the first-round check.", criteria="- [ ] it passes a clean lane")


class FirstRoundChecks(unittest.TestCase):
    def fails(self, b, names=CLEAN_NAMES, numbers="", msgs="", members=(), raw=b""):
        return [name for name, _ in firstround.check(b, names, raw, numbers, msgs, members)]

    def test_a_clean_lane_passes(self):
        self.assertEqual(firstround.check(clean_brief(), CLEAN_NAMES, b"", "", "", ()), [])

    def test_an_unreadable_diff_checks_nothing(self):
        self.assertEqual(firstround.check(clean_brief(), None, b"", "", "", ()), [],
                         "a diff that cannot be read bounces nothing")

    def test_an_empty_diff_bounces_with_a_fix_line(self):
        out = firstround.check(clean_brief(), [], b"", "", "", ())
        self.assertEqual([name for name, _ in out], ["empty-diff"])
        self.assertIn("the diff is empty", out[0][1])

    def test_no_file_in_scope_touched_bounces(self):
        self.assertEqual(self.fails(clean_brief(), names=["plugin/lib/sampo/other.py", "CHANGELOG.md"]), ["scope"])

    def test_a_file_under_a_scope_folder_counts_as_in_scope(self):
        b = FakeBrief(scope=["plugin/lib/sampo"])
        self.assertEqual(self.fails(b, names=["plugin/lib/sampo/x.py", "CHANGELOG.md"]), [])

    def test_a_plugin_lib_change_without_a_changelog_hunk_bounces(self):
        self.assertEqual(self.fails(clean_brief(), names=["plugin/lib/sampo/firstround.py"]), ["changelog"])

    def test_a_test_only_change_needs_no_changelog_hunk(self):
        b = FakeBrief(scope=["plugin/tests/test_firstround.py"])
        self.assertEqual(self.fails(b, names=["plugin/tests/test_firstround.py"]), [])

    def test_a_measurement_request_with_an_empty_numbers_line_bounces(self):
        b = FakeBrief(scope=["plugin/lib/sampo/firstround.py"], request="Measure the before/after of the bounce.")
        self.assertEqual(self.fails(b, names=CLEAN_NAMES, numbers=""), ["numbers"])

    def test_a_measurement_request_with_numbers_none_bounces(self):
        b = FakeBrief(scope=["plugin/lib/sampo/firstround.py"], criteria="- [ ] timing is recorded")
        self.assertEqual(self.fails(b, names=CLEAN_NAMES, numbers="none: docs only"), ["numbers"])

    def test_a_measurement_request_with_numbers_given_passes(self):
        b = FakeBrief(scope=["plugin/lib/sampo/firstround.py"], request="Measure the before/after.")
        self.assertEqual(self.fails(b, names=CLEAN_NAMES, numbers="rounds: 3.9 → 1.4"), [])

    def test_no_measurement_asked_needs_no_numbers(self):
        self.assertEqual(self.fails(clean_brief(), names=CLEAN_NAMES, numbers=""), [])

    def test_a_batch_member_named_nowhere_bounces(self):
        out = firstround.check(clean_brief(), CLEAN_NAMES, b"", "", "commit about X", ("T-3041",))
        self.assertEqual([name for name, _ in out], ["batch-member"])
        self.assertIn("T-3041", out[0][1])

    def test_a_batch_member_named_in_a_commit_passes(self):
        self.assertEqual(self.fails(clean_brief(), msgs="fold T-3041 in", members=("T-3041",)), [])

    def test_a_batch_member_named_in_the_diff_passes(self):
        self.assertEqual(self.fails(clean_brief(), raw=b"+# T-3041\n", members=("T-3041",)), [])

    def test_a_lane_failing_two_checks_names_both(self):
        b = FakeBrief(scope=["plugin/lib/sampo/firstround.py"], request="Measure it.")
        names = ["plugin/lib/sampo/other.py"]
        self.assertEqual(self.fails(b, names=names, numbers="", msgs=""), ["scope", "changelog", "numbers"])

    def test_scope_uses_sampo_globs_and_criteria_tests(self):
        b = FakeBrief(scope=["./plugin/lib/**/first*.py"])
        self.assertFalse(self.fails(b, names=[CLEAN_NAMES[0], "CHANGELOG.md"]))
        b.verify_cmds = lambda: [(0, "python3 plugin/tests/run.py test_firstround")]
        self.assertFalse(self.fails(b, names=[CLEAN_NAMES[1]]))
        self.assertEqual(self.fails(b, names=["other/test_firstround.py"]), ["scope"])

    def test_changelog_close_line_or_lib_docs_do_not_need_a_second_entry(self):
        self.assertFalse(self.fails(FakeBrief(close="CHANGELOG: Added the first check (T-10163)"),
                                    names=[CLEAN_NAMES[0]]))
        self.assertFalse(self.fails(FakeBrief(), names=["plugin/lib/README.md"]))

    def test_measurement_mentions_negations_or_old_results_do_not_request_new_numbers(self):
        for request in ("Fix the latency label.", "The test measured timing last week.", "Do not measure this.",
                        "No benchmark is needed.", "This is a measurement parser."):
            with self.subTest(request=request):
                self.assertFalse(self.fails(FakeBrief(request=request)))
        self.assertEqual(self.fails(FakeBrief(criteria="Report before and after values."), numbers=" NONE "), ["numbers"])

    def test_batch_ids_must_be_exact_and_evidence_complete(self):
        for words in ("T-30410", "XT-3041"):
            self.assertEqual(self.fails(clean_brief(), msgs=words, members=["T-3041"]), ["batch-member"])
        self.assertFalse(self.fails(clean_brief(), members=["T-3041"], msgs=None))
        self.assertFalse(self.fails(clean_brief(), members="T-3041"))
        self.assertFalse(self.fails(clean_brief(), members=["T-3041"], raw=None))
        self.assertFalse(self.fails(clean_brief(), members=["T-3041"], msgs="fix (t-3041)"))
        self.assertEqual(self.fails(FakeBrief(close="LESSON: T-3041"), members=["T-3041"]), ["batch-member"])
        self.assertFalse(self.fails(FakeBrief(close="CHANGELOG: Added the check (T-3041)"), members=["T-3041"]))

    def test_the_checks_run_in_their_declared_order(self):
        b = FakeBrief(scope=["expected.py"], request="Measure this.")
        empty = self.fails(b, names=[])
        misses = self.fails(b, names=["plugin/lib/other.py"], members=["T-3041"])
        self.assertEqual(len(empty), 1)
        self.assertEqual(len(misses), 4)
        self.assertEqual(tuple(empty + misses), firstround.CHECKS)


class FirstRoundReplay(unittest.TestCase):  # the replay's counts: caught changes-needed lanes, wrong bounces of clean ones
    def test_an_unassessed_member_cannot_count_as_clean_review_evidence(self):
        out = firstround.replay([{"changes": False, "clean": True, "fails": [], "unassessed": ["batch-member"]}])
        self.assertEqual((out["unknown"], out["assessed"]), (1, 0))

    def test_replay_counts_caught_and_wrongly_bounced_lanes(self):
        rows = [
            {"task": "T-1", "fails": ["changelog"], "changes": True, "clean": False},
            {"task": "T-2", "fails": ["scope"], "changes": True, "clean": False},
            {"task": "T-3", "fails": ["numbers"], "changes": False, "clean": True},
            {"task": "T-4", "fails": [], "changes": True, "clean": False},
        ]
        out = firstround.replay(rows)
        self.assertEqual(out["rows"], 3)
        self.assertEqual(out["caught"], 2)
        self.assertEqual(out["wrong"], 1)
        self.assertEqual(out["by_check"]["changelog"], 1)
        self.assertEqual(out["by_check"]["numbers"], 1)

    def test_replay_over_a_sample_with_no_wrong_bounce(self):
        out = firstround.replay([{"task": "T-1", "fails": ["changelog"], "changes": True, "clean": False}])
        self.assertEqual(out["wrong"], 0, "wrong bounces at zero in the sample: the criterion's bar")

    def test_replay_with_no_rows_is_empty(self):
        self.assertEqual(firstround.replay([])["rows"], 0)

    def test_replay_separates_unknown_verdicts_from_explicit_clean_controls(self):
        out = firstround.replay([
            {"task": "T-1111", "fails": [], "changes": False, "clean": True},
            {"task": "T-2222", "fails": ["numbers", "numbers"], "changes": False, "clean": True},
            {"task": "T-3333", "fails": ["scope"], "changes": False, "clean": False},
            {"task": "T-4444", "fails": ["scope"], "changes": True, "clean": True},
            {"task": "T-5555", "fails": None, "changes": True, "clean": False},
        ])
        self.assertEqual((out["assessed"], out["unknown"], out["rows"]), (2, 3, 1))
        self.assertEqual((out["caught"], out["wrong"]), (0, 1))
        self.assertEqual(out["by_check"]["numbers"], 1)
        self.assertEqual(out["wrong_by_check"]["numbers"], 1)
