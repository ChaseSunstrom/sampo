"""T-12954 / T-14079. No live model calls. Exercise paid admission at the actual Moons entry."""
# map-links: plugin/lib/sampo/moonscale.py plugin/lib/sampo/budget.py
import concurrent.futures
import os
import threading
from unittest import mock

from test_moons_scale import _Moons


class Group(_Moons):
    def setUp(self):
        super().setUp()
        from sampo import budget, ideas
        self.b = budget
        self.child = self.enterContext(mock.patch.object(ideas, "run_child", return_value="ok"))
        self.estimate = self.enterContext(mock.patch.object(budget, "estimate", return_value=0.05))

    def call(self):
        return self.ms._ask(self.p, "sys", "prompt", writer="haiku")

    def test_zero_cap_forbids_paid_calls_including_a_rounded_zero_estimate(self):
        self.b.set_spend(self.ms.FEATURE, 0)
        for price in (0.05, 0.0):
            self.estimate.return_value = price
            with self.assertRaisesRegex(self.b.BudgetError, "moons-grow"):
                self.call()
        self.child.assert_not_called()

    def test_existing_record_and_other_projects(self):
        self.b.set_spend(self.ms.FEATURE, 0.1, project=self.p.slug)
        self.b.record(self.ms.FEATURE, 1.0, project="other")
        self.assertEqual(self.call(), ("ok", "haiku"))
        self.b.record(self.ms.FEATURE, 0.06, project=self.p.slug)
        with self.assertRaisesRegex(self.b.BudgetError, "moons-grow"):
            self.call()
        self.assertEqual(self.child.call_count, 1)

    def test_one_paid_slot_across_threads_then_release_on_model_failure(self):
        self.b.set_spend(self.ms.FEATURE, 0.05)
        ready, leave = threading.Event(), threading.Event()

        def slow(*args, **kwargs):
            ready.set()
            leave.wait(3)
            raise ValueError("offline")

        self.child.side_effect = slow
        with concurrent.futures.ThreadPoolExecutor(1) as pool:
            worker = pool.submit(self.call)
            try:
                self.assertTrue(ready.wait(3))
                with self.assertRaisesRegex(self.b.BudgetError, "moons-grow"):
                    self.call()
            finally:
                leave.set()
            with self.assertRaisesRegex(ValueError, "offline"):
                worker.result()
        self.child.side_effect = None
        self.assertEqual(self.call(), ("ok", "haiku"))
        self.assertEqual(self.child.call_count, 2)

    def test_a_zero_paid_cap_still_allows_a_local_reply(self):
        self.b.set_spend(self.ms.FEATURE, 0)
        with mock.patch.object(self.ms, "_locals", return_value=[{"name": "local"}]), \
                mock.patch.object(self.ms.models, "complete", return_value={"text": "yes"}):
            self.assertEqual(self.ms._ask(self.p, "sys", "prompt"), ("yes", "local"))
        self.child.assert_not_called()

    def test_another_project_process_observes_shared_capacity_and_recovers_after_a_crash(self):
        import subprocess
        import sys
        self.b.set_spend(self.ms.FEATURE, 0.10)
        script = """from sampo import budget
import os
with budget.reserve_group("moons-grow", "another", 0.06):
    print("ready", flush=True)
    input()
    os._exit(0)
"""
        env = dict(os.environ, PYTHONPATH=os.path.dirname(os.path.dirname(self.b.__file__)))
        with subprocess.Popen([sys.executable, "-c", script], env=env, stdin=subprocess.PIPE,
                              stdout=subprocess.PIPE, text=True) as pr:
            try:
                self.assertEqual(pr.stdout.readline(), "ready\n")
                with self.assertRaisesRegex(self.b.BudgetError, "reserved"):
                    self.call()
                self.estimate.return_value = 0.04
                self.assertEqual(self.call(), ("ok", "haiku"))
            finally:
                pr.communicate("\n", timeout=10)
        self.assertEqual(pr.returncode, 0)
        self.estimate.return_value = 0.05
        self.assertEqual(self.call(), ("ok", "haiku"))
        self.assertEqual(self.child.call_count, 2)

    def test_parent_accounting_does_not_hide_a_charge_from_the_original_cap(self):
        self.b.set_spend(self.ms.FEATURE, 0.10, project=self.p.slug)
        with mock.patch.dict(os.environ, {"FOREMAN_SPEND_AS": "kalevala"}):
            self.b.record(self.ms.FEATURE, 0.06, project=self.p.slug)
        self.assertEqual(self.b.spent_in("kalevala", self.p.slug, "day"), 0.06)
        self.assertEqual(self.b.spent_in(self.ms.FEATURE, self.p.slug, "day"), 0.06)
        self.assertEqual(self.b.spent()[0], 0.06)
        with self.assertRaisesRegex(self.b.BudgetError, "moons-grow"):
            self.call()
        self.child.assert_not_called()
