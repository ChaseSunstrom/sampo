"""Real stack ticks resume a pending round exactly once across a crash."""
from unittest import mock

from test_kalevala_inputs import GenerationCase
from sampo import core as c, kalevala as k, kalevala_journal as journal, kalevala_stack as stack


class Rounds(GenerationCase):
    def test_real_ticks_and_resume_before_advancing_round(self):
        k.start(self.p, depth=3)
        for _ in range(2):
            k.step(self.p, k=1, runner=lambda *a: 0)
        with mock.patch.object(stack, "tick", side_effect=OSError("crash")):
            with self.assertRaises(OSError):
                k.step(self.p, k=1, runner=lambda *a: 0)
        m = k.load(self.p)
        self.assertEqual(m["rounds"], 3)
        self.assertEqual(m["pending_depth"]["round"], 3)
        self.assertFalse(stack.journal(self.p))
        with mock.patch.object(c, "session_id", return_value="resuming"):
            result = k.step(self.p, k=1, runner=lambda *a: 0)
        self.assertEqual(result["rounds"], 4)
        self.assertNotIn("pending_depth", k.load(self.p))
        self.assertEqual(journal.resume_point(self.p), {1: 4, 2: 3})
        rows = stack.journal(self.p)
        self.assertEqual(len(rows), 1)
        self.assertEqual((rows[0]["level"], rows[0]["round"]), (2, 3))
        self.assertLessEqual(rows[0]["spend"], rows[0]["budget"])
        self.assertEqual(rows[0]["session"], "resuming")
        self.assertEqual(stack.tick(self.p, 3), [])
