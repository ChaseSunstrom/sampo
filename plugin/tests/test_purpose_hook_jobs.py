"""T-5139. Record each job at the completion boundary, with no model or container."""
# map-links: plugin/lib/sampo/hooks.py plugin/lib/sampo/selfaware.py plugin/lib/sampo/bench_swe.py plugin/lib/sampo/benchtb.py
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest import mock

import helpers  # noqa: F401
from sampo import bench_swe, benchtb, hooks, models, moonscale, selfaware


class Jobs(unittest.TestCase):
    def setUp(self):
        self.local = dict(name="labels", kind="openai", purposes=["structured"], model="labeler")
        self.coder = dict(name="coder", kind="openai", tools=True, model="writer", context=8192)
        self.p = SimpleNamespace(dir=self.enterContext(TemporaryDirectory()))
        self.pool = [dict(name="unsuitable", avoid=["structured"]), dict(self.coder, purposes=["code"]), self.local]
        self.enterContext(mock.patch.object(moonscale.c, "read_meta", return_value={"sensitive": True}))
        self.enterContext(mock.patch.object(moonscale, "_generative", return_value=self.pool))
        self.enterContext(mock.patch.object(moonscale, "_usable", side_effect=lambda p, sensitive: p if sensitive else None))
        self.enterContext(mock.patch.dict(moonscale.os.environ))
        moonscale.os.environ.pop("MOONS_LOCAL", None)
        answer = dict(text='{"pick": null}', tool_calls=[], usage={}, stop="end")
        self.send = self.enterContext(mock.patch.object(models, "complete", return_value=answer))

    def booked(self):
        return [(x.args[0]["name"], x.kwargs["purpose"]) for x in self.send.call_args_list]

    def test_hooks_and_miss_evidence_use_the_structured_picker(self):
        selfaware.local_ask(self.p)("classify")
        hooks.veto_ask(self.p)("classify", "message")
        selfaware._judge(self.local, "ask", [{"kind": "row", "shown": "data"}], {}, models)
        self.assertEqual(self.booked(), [("labels", "structured")] * 3)
        self.pool.remove(self.local)
        self.assertIsNone(selfaware.local_ask(self.p))
        self.assertIsNone(hooks.veto_ask(self.p))
        self.assertEqual(self.send.call_count, 3)

    def test_both_arms_of_each_benchmark_use_the_code_job(self):
        box = SimpleNamespace(workdir="/app")
        task = dict(agent_sec=30, instruction="fix")
        for arm in (benchtb.bare_agent, benchtb.agent):
            arm(self.coder, task, box, mock.Mock(), max_steps=1)
        for arm in (bench_swe.agent_bare, bench_swe.agent):
            arm(box, {"problem_statement": "fix"}, self.coder, 1, 30)
        self.assertEqual(self.booked(), [("coder", "code")] * 4)

    def test_explicit_bench_profiles_must_not_avoid_code(self):
        bad = dict(self.coder, purposes=["text"], avoid=["code"])
        with mock.patch.object(models, "_config", return_value=(None, {"coder": bad})), \
                mock.patch.object(benchtb.dockershim, "unavailable", return_value=None), \
                mock.patch.object(benchtb, "_check_room"):
            with self.assertRaisesRegex(models.ModelError, "code"):
                bench_swe.profile_for("coder")
            with self.assertRaisesRegex(models.ModelError, "code"):
                benchtb.run_bench("coder", self.p.dir, self.p.dir)
        self.send.assert_not_called()
