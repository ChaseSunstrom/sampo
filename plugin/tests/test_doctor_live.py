"""T-4324: adoption provenance is useful even while the local registry is unavailable."""
from unittest import mock

from helpers import ForemanTestCase, recorded_exam
from sampo import core as c, doctor, models


class DoctorLive(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)

    def test_registry_failure_preserves_active_citations_without_private_details(self):
        recorded_exam(self.p, "m20261201-120000001", "s21-013")
        models._set_state(self.p, "live", "capture-place", "exam m20261201-120000001: private decision")
        models._set_state(self.p, "live", "intake-tier", "exam s21-013")
        models._set_state(self.p, "shadow", "intake-tier", "demoted")
        with mock.patch.object(models, "registry", side_effect=OSError("private endpoint")):
            row = doctor.check_model_backends(self.p)
        self.assertEqual(row.status, "PASS")
        self.assertIn("live: capture-place (m20261201-120000001)", row.detail)
        self.assertIn("OSError", row.detail)
        self.assertNotIn("intake-tier", row.detail)
        self.assertNotIn("private", row.detail)

    def test_bad_decisions_are_distinct_from_no_live_uses(self):
        with mock.patch.object(models, "registry", return_value=[]), \
                mock.patch.object(models, "live_decisions", side_effect=ValueError("private decision")):
            detail = doctor.check_model_backends(self.p).detail
        self.assertIn("no backend", detail)
        self.assertIn("live: unavailable (ValueError)", detail)
        self.assertNotIn("private", detail)
