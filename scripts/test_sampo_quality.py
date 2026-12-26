import unittest

from sampo_quality import CASES, calibrated


class Calibration(unittest.TestCase):
    def test_rejects_empty_skipped_import_errors_unrelated_red_and_false_green(self):
        check = dict(ran=2, failed=["intended"], errors=[], skipped=0, passed=["adjacent"])
        fixed = dict(check, failed=[], passed=["intended", "adjacent"])
        self.assertTrue(calibrated(check, fixed))
        for bad in (dict(check, ran=0), dict(check, errors=["intended"]), dict(check, skipped=1),
                    dict(check, failed=["adjacent"]), dict(check, passed=[]), fixed):
            self.assertFalse(calibrated(bad, fixed))
        self.assertFalse(calibrated(check, check))
        self.assertFalse(calibrated(check, dict(fixed, passed=["intended"])))

    def test_each_case_has_a_distinct_parent_and_a_neighbor(self):
        self.assertGreaterEqual(len(CASES), 24)
        self.assertEqual(len(CASES), len({c.revision for c in CASES.values()}))
        for case in CASES.values():
            self.assertRegex(case.revision, r"^[a-f0-9]{40}$")
            self.assertNotEqual(case.intended, case.adjacent)
            self.assertNotIn("test_", case.request)
