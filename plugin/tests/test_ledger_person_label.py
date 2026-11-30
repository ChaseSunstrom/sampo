"""T-8221 (T-2983 step 2): the ledger surprise label is a person's revert only, and its bar sits above the base rate.

The library is research/models/person_label.py. The old label counted any FIX task that touched a shared file within 14 days
(file overlap) plus Sampo's own automatic reverts; these tests pin the person-only label that replaces it.
"""
import os
import sys
import unittest

sys.path.insert(0, os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "research", "models")))
import person_label as p  # noqa: E402


class PersonOnlyLabel(unittest.TestCase):
    def test_person_only_label_drops_sampo_automatic_reverts(self):
        """A revert of a sha Sampo's postmerge loop reverted is not a person's revert."""
        ledger = [
            {"event": "lane_reopened_by_revert", "task": "T-3538", "data": {"sha": "6f2cefc41e", "why": "red after merge: test_guard.KnownVars"}},
            {"event": "postmerge_revert_waiting", "task": "T-3279", "data": {"sha": "0e503eee"}},
            {"event": "task_done", "task": "T-1111", "data": {}},
        ]
        commits = [
            {"subject": 'Revert "Merge T-3538: Interpreter code"', "body": "This reverts commit 6f2cefc41e..."},
            {"subject": 'Revert "Merge T-4000: a human revert"', "body": "This reverts commit 9999aaaa..."},
            {"subject": "Revert T-5000: lane wording", "body": "This reverts commit 0e503eee1..."},
        ]
        human = p.human_reverted_tasks(commits, p.automatic_revert_shas(ledger))
        self.assertEqual(human, {"T-4000"})

    def test_person_only_label_keeps_a_hand_revert_that_the_postmerge_check_logged(self):
        """A merge a person reverted is logged as lane_reopened_by_revert too; only Sampo's 'red after merge' reopen is automatic."""
        ledger = [
            {"event": "lane_reopened_by_revert", "task": "T-4000", "data": {"sha": "9999aaaa1", "why": "reverted by hand"}},
            {"event": "lane_reopened_by_revert", "task": "T-3538", "data": {"sha": "6f2cefc41e", "why": "red after merge: test_guard.KnownVars"}},
        ]
        commits = [
            {"subject": 'Revert "Merge T-4000: a human revert"', "body": "This reverts commit 9999aaaa1..."},
            {"subject": 'Revert "Merge T-3538: Interpreter code"', "body": "This reverts commit 6f2cefc41e..."},
        ]
        human = p.human_reverted_tasks(commits, p.automatic_revert_shas(ledger))
        self.assertEqual(human, {"T-4000"})

    def test_person_only_label_takes_the_task_named_in_the_revert_subject(self):
        commits = [{"subject": 'Revert "Merge T-6614: Batch: Put the capability"', "body": "This reverts commit abc123..."}]
        self.assertEqual(p.human_reverted_tasks(commits, set()), {"T-6614"})

    def test_person_only_label_ignores_commits_that_are_not_reverts(self):
        commits = [{"subject": "Merge T-7000: FIX: a thing", "body": "reverts nothing"}]
        self.assertEqual(p.human_reverted_tasks(commits, set()), set())

    def test_person_only_bar_needs_half_and_twenty_points_over_base(self):
        self.assertEqual(p.person_only_verdict(precision=0.6, base=0.1, test_positives=12), "PASS")
        self.assertEqual(p.person_only_verdict(precision=0.6, base=0.45, test_positives=12), "NOT-YET")
        self.assertEqual(p.person_only_verdict(precision=0.4, base=0.1, test_positives=12), "NOT-YET")

    def test_person_only_verdict_is_not_decided_on_too_few_positives(self):
        self.assertEqual(p.person_only_verdict(precision=0.9, base=0.1, test_positives=3), "NOT-YET (underpowered)")
        self.assertEqual(p.person_only_verdict(precision=None, base=0.1, test_positives=0), "NOT-YET (underpowered)")


if __name__ == "__main__":
    unittest.main()
