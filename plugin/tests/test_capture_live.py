"""T-4324: a capture-place adoption needs attributable evidence in its own saved exam."""
import json
from pathlib import Path
from unittest import mock

from helpers import ForemanTestCase, recorded_exam
from sampo import core as c, models, placebench


class CaptureLive(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        self.path = Path(c.bench_path(self.p))
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.run = "m20261109-130000001"
        self.grade = dict(run=self.run, use=placebench.USE, arm="decision", n=models.LIVE_MIN)
        self.right = placebench.Row("sample", "merge", "new", "new", c.now())
        self.wrong = self.right._replace(truth="merge")

    def test_invalid_grades_cannot_promote_or_revoke_a_decision(self):
        rows = [self.grade] + [dict(self.grade, backend=name) for name in
                               (None, [], " ", "rule", "BM25 ", "majority", "orchestrator")]
        rows.extend(dict(self.grade, backend="local-a", n=n) for n in (True, False, 0, "3", -1))
        self.path.write_text("".join(json.dumps(r) + "\n" for r in rows))
        recorded_exam(self.p, "m20261108-130000001")
        with mock.patch.object(placebench, "rows", return_value=[self.right] * models.LIVE_MIN) as read:
            with self.assertRaises(ValueError):
                placebench.adopt(self.p, self.run)
            self.assertFalse(models.live(self.p, placebench.USE))
            models._set_state(self.p, "live", placebench.USE, "exam m20261108-130000001")
            read.return_value = [self.wrong] * models.LIVE_MIN
            with self.assertRaises(ValueError):
                placebench.adopt(self.p, self.run)
            read.assert_not_called()
            self.assertTrue(models.live(self.p, placebench.USE))

    def test_attributed_exam_uses_paired_outcomes_and_preserves_other_uses(self):
        self.path.write_text(json.dumps(dict(self.grade, backend="local-a")) + "\n")
        recorded_exam(self.p, "m20261108-130000001")
        models._set_state(self.p, "live", "intake-type", "exam m20261108-130000001")
        with mock.patch.object(placebench, "rows", return_value=[self.right] * models.LIVE_MIN) as read:
            self.assertEqual(placebench.adopt(self.p, self.run)[0], "live")
            self.assertIn(self.run, models.live_decision(self.p, placebench.USE))
            read.return_value = [self.wrong] * models.LIVE_MIN
            later = "m20261110-130000001"
            c.append_line(str(self.path), json.dumps(dict(self.grade, run=later, backend="local-a")) + "\n")
            self.assertEqual(placebench.adopt(self.p, later)[0], "shadow")
            self.assertTrue(models.live(self.p, "intake-type"))
