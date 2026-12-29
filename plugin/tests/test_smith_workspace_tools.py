"""Exercise the tool transport without starting a model or using private inputs."""
# map-links: bench/smith_workspace_tools.py bench/smith_workspace_tools_plan.json
# map-links: bench/smith_workspace_results.json bench/smith_workspace_tools_results.json
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

from helpers import PLUGIN
from test_smith_workspace import PY, JS, PATCH, TESTS, JS_PATCH, JS_TESTS, confined, node

sys.path.insert(0, str(Path(PLUGIN).parent / "bench"))
import smith_workspace_tools as tools  # noqa: E402

host = tools.host
CODE = dict(kind="code", prompt="current code", system=host.worker.CODE)


def call(name, **arguments):
    return dict(function=dict(name=name, arguments=arguments))


def wire(*calls, content="", reason="stop"):
    return dict(message=dict(content=content, tool_calls=list(calls)), input_tokens=90, output_tokens=15, reason=reason)


class WorkspaceTools(unittest.TestCase):
    def test_published_costs_and_outcomes_follow_the_frozen_runs(self):
        for plan, name in [(host.PLAN, "smith_workspace_results.json"),
                           (tools.PLAN, "smith_workspace_tools_results.json")]:
            with self.subTest(report=name):
                report = host.read(plan.with_name(name))
                rows, totals = report["attempts"], report["totals"]
                self.assertEqual(report["plan"], tools.digest(host.read(plan)))
                self.assertRegex(report["seal"], "^[0-9a-f]{64}$")
                self.assertEqual([r["case"] for r in rows], list(range(1, 7)))
                self.assertEqual([r["language"] for r in rows], ["python"] * 3 + ["javascript"] * 3)
                for row in rows:
                    self.assertEqual(row["accepted"], row["terminal"] == "verified")
                    self.assertEqual(row["passed"], row["accepted"] and row["independent"])
                    if row["independent"] or row["accepted"]:
                        self.assertTrue(row["submitted"])
                    self.assertEqual(row["calls"], sum(row["stages"].values()))
                    self.assertLessEqual(row["unmetered"], row["calls"])
                    self.assertLessEqual(row["read_bytes"] or 0, host.worker.READ_BYTES)
                self.assertEqual(totals["cases"], len(rows))
                for field in ("submitted", "accepted", "independent", "passed", "calls",
                              "input_tokens", "output_tokens", "unmetered", "seconds"):
                    self.assertAlmostEqual(totals[field], sum(r[field] for r in rows), places=3)
                self.assertEqual(totals["false_accepts"], totals["accepted"] - totals["passed"])
                self.assertEqual(totals["false_rejections"], totals["independent"] - totals["passed"])
                if plan == tools.PLAN:
                    self.assertEqual(sum(report["replies"].values()), totals["calls"] - totals["unmetered"])

    def test_frozen_worker_and_transport_have_separate_plans(self):
        self.assertEqual(host.settings(), host.read(host.PLAN))
        self.assertEqual(tools.settings(), host.read(tools.PLAN))
        self.assertEqual(tools.settings()["parent"], tools.digest(host.settings()))

    def test_no_inference_without_opt_in(self):
        with patch.object(sys, "argv", ["tools", "--run", "unused"]), patch("sys.stderr"), \
                patch.object(tools, "run") as run, self.assertRaises(SystemExit):
            tools.main()
        run.assert_not_called()

    def test_only_one_offered_call_and_no_extra_keys(self):
        body = tools.packet(CODE, 0, "")
        good = call("apply_patch", patch=PATCH)
        self.assertEqual(tools.decode(body, wire(good)["message"], "code"), (PATCH, "apply_patch"))
        encoded = wire({"function": {"name": "apply_patch", "arguments": json.dumps({"patch": PATCH})}})
        self.assertEqual(tools.decode(body, encoded["message"], "code"), (PATCH, "apply_patch"))
        for invalid in (wire(good, good), wire(call("bash", command="date"), content=PATCH),
                        wire(call("apply_patch", patch=PATCH, path="other")), wire(call("submit_tests", source=TESTS)),
                        wire({"function": None}), wire({"function": {"name": "apply_patch", "arguments": PATCH}})):
            self.assertEqual(tools.decode(body, invalid["message"], "code")[0], "")

    def test_partial_reply_is_never_applied_or_repeated_verbatim(self):
        answers = iter([wire(call("apply_patch", patch=PATCH), reason="length"), wire(),
                        wire(call("container.exec")), wire(content=PATCH)])
        bodies = []
        def send(body, _seconds):
            bodies.append(body)
            return next(answers)

        transport = tools.Transport(send)
        for n in range(4):
            answer = transport(dict(CODE, kind="repair" if n else "code"), 5)
            self.assertEqual(answer["reply"], PATCH if n == 3 else "")
        self.assertEqual([b["options"]["seed"] for b in bodies], [42, 43, 44, 45])
        self.assertEqual(len(set(map(tools.digest, bodies))), 4)
        for b, msg in zip(bodies[1:], ["output limit", "was empty", "does not exist"]):
            self.assertIn(msg, b["messages"][0]["content"])
        self.assertEqual(transport.counts, dict(length=1, empty=1, unavailable=1, text=1))

    def test_bounded_reads_still_use_the_original_worker(self):
        files = [dict(path="calc/sums.py", first=1, last=1), dict(path="../other")]
        selected = wire(call("read_files", files=files))["message"]
        first = tools.packet(dict(CODE, kind="select"), 0, "")
        reply, _ = tools.decode(first, selected, "select")
        visible, errors = host.worker.selections(PY["base"], json.loads(reply))
        self.assertEqual(visible, {"calc/sums.py": [(0, 1)]})
        self.assertTrue(errors)
        self.assertEqual(tools.decode(tools.packet(CODE, 0, ""), selected, "code")[0], "READ\n" + reply)
        closed = tools.packet(dict(CODE, prompt="No further READ calls."), 1, "")
        self.assertEqual(tools.decode(closed, selected, "repair"), ("", "unavailable"))

    def test_request_stays_local_and_saves_only_evidence_for_the_visible_reply(self):
        entries = [call("apply_patch", patch=PATCH)]
        with patch.object(host.tasks, "local_id", return_value=host.MODEL["local_id"]), \
                patch.object(tools.http.client, "HTTPConnection") as conn:
            response = conn.return_value.getresponse.return_value
            response.status = 200
            response.read.return_value = json.dumps(dict(model=host.MODEL["model"], done=True, done_reason="stop",
                message=dict(content="", tool_calls=entries, other="ignore"), prompt_eval_count=15, eval_count=4))
            result = tools.Transport(tools.query)(CODE, 10)
            self.assertEqual(result["reply"], PATCH)
            self.assertNotIn("other", result["wire"]["message"])
            conn.assert_called_once_with("127.0.0.1", 11434, timeout=10)
            conn.return_value.close.assert_called_once()
            response.status = 500
            with self.assertRaisesRegex(ValueError, "HTTP 500"):
                tools.Transport(tools.query)(CODE, 10)

    @confined
    @node
    def test_mixed_six_case_batch_replays_without_model_and_detects_changed_tool_call(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        folder = root / "run"
        cases = [dict(c, name=str(i)) for i, c in enumerate([PY, JS] * 3)]
        public = root / "public.json"
        host.save(public, cases)
        replies = []
        for case in cases:
            python = case["language"] == "python"
            replies.extend([wire(call("read_files", files=[dict(path=p) for p in list(case["base"])[:2]])),
                            wire(call("apply_patch", patch=PATCH if python else JS_PATCH)),
                            wire(call("submit_tests", source=TESTS if python else JS_TESTS))])
        with patch.object(host, "PUBLIC", tools.digest(cases)), patch.object(host, "PLAN", root / "parent.json"), \
                patch.object(tools, "PLAN", root / "plan.json"), patch("builtins.print"), \
                patch.object(host.tasks, "local_id", return_value=host.MODEL["local_id"]), \
                patch.object(tools, "query", side_effect=replies) as model:
            host.save(host.PLAN, host.settings())
            host.save(tools.PLAN, tools.settings())
            tools.prepare(folder, public)
            tools.run(folder, stop_at=1)
            model.assert_not_called()
            tools.run(folder)
            self.assertEqual(model.call_count, 18)
            with self.assertRaisesRegex(ValueError, "already sealed"):
                tools.run(folder)
            self.assertEqual(tools.replay(folder), dict(read_files=6, apply_patch=6, submit_tests=6))
            host.export(folder)
            self.assertEqual(model.call_count, 18)
            self.assertTrue(all(r["accepted"] for r in host.read(folder / "audit.json")["attempts"]))
            path = folder / "records" / "01.json"
            record = host.read(path)
            record["history"][1]["response"]["wire"]["message"]["tool_calls"] = []
            host.save(path, record)
            with self.assertRaisesRegex(ValueError, "seal mismatch"):
                tools.replay(folder)
            seal = host.read(folder / "seal.json")
            seal["answers"][0] = tools.digest(record)
            host.save(folder / "seal.json", seal)
            with self.assertRaisesRegex(ValueError, "tool response changed"):
                tools.replay(folder)
