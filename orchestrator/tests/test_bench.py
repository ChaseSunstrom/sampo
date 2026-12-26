import threading
import time
import unittest

from orchestrator.tests.fake_engine import FakeEngine, scripted_bench
from orchestrator import bench


class WorkloadTests(unittest.TestCase):
    def test_workload_is_deterministic_and_shares_one_long_prefix(self):
        a, b = bench.build_workload(agents=4, turns=3, seed=5), bench.build_workload(agents=4, turns=3, seed=5)
        self.assertEqual(a, b)
        self.assertNotEqual(a, bench.build_workload(agents=4, turns=3, seed=6))
        self.assertEqual(len(a), 12)
        self.assertEqual(len({c.messages[0]["content"] for c in a}), 1)  # one shared system prompt
        self.assertGreater(len(a[0].messages[0]["content"]), 1500)
        self.assertEqual(len({c.messages[1]["content"] for c in a}), 4)  # one context block per agent
        self.assertEqual(len({c.id for c in a}), 12)

    def test_turn_major_order_and_growing_history(self):
        cases = bench.build_workload(agents=3, turns=3)
        self.assertEqual([c.turn for c in cases], [0, 0, 0, 1, 1, 1, 2, 2, 2])
        self.assertLess(len(cases[0].messages), len(cases[-1].messages))

    def test_a_third_of_the_requests_ask_for_a_tool_call(self):
        cases = bench.build_workload(agents=6, turns=3)
        tools = [c for c in cases if c.kind == "tool"]
        self.assertEqual(len(tools), 6)
        self.assertTrue(all(bench.TOOL_MARK in c.messages[-1]["content"] for c in tools))

    def test_percentile_nearest_rank_and_none_for_empty(self):
        self.assertEqual(bench.percentile([1, 2, 3, 4], 50), 2)
        self.assertEqual(bench.percentile([1, 2, 3, 4], 95), 4)
        self.assertEqual(bench.percentile([5], 95), 5)
        self.assertIsNone(bench.percentile([], 50))


class RunTests(unittest.TestCase):
    def test_late_answer_cannot_win_the_benchmark(self):
        from unittest.mock import Mock, patch
        conn = Mock()
        response = conn.getresponse.return_value
        response.status = 200
        response.readline.side_effect = [b'data: {"choices":[{"delta":{"content":"ok"}}]}\n', b'data: [DONE]\n']
        case = bench.build_workload(agents=1, turns=1)[0]
        with patch.object(bench._http, "connect", return_value=(conn, "")), \
                patch.object(bench.time, "monotonic", side_effect=[0, 1, 1, 11, 11]):
            rec = bench._one("http://127.0.0.1", "m", case, None, 10)
        self.assertFalse(rec["ok"])
        self.assertIn("deadline", rec["error"])
        self.assertEqual(rec["lat"], 11)
        conn.close.assert_called_once()

    def test_rejects_oversized_streams_before_accepting_a_plausible_answer(self):
        from unittest.mock import Mock, patch
        good = b'data: {"choices":[{"delta":{"content":"ok"}}]}\n'
        case = bench.build_workload(agents=1, turns=1)[0]
        for prefix in ([b":" * 65], [b":" * 53 + b"\n"] * 3):
            conn = Mock()
            response = conn.getresponse.return_value
            response.status = 200
            response.readline.side_effect = prefix + [good, b'data: [DONE]\n']
            with self.subTest(lines=len(prefix)), patch.object(bench._http, "connect", return_value=(conn, "")), \
                    patch.object(bench, "MAX_EVENT_BYTES", 64, create=True), patch.object(bench, "MAX_STREAM_BYTES", 128, create=True):
                rec = bench._one("http://127.0.0.1", "m", case, None, 10)
                self.assertFalse(rec["ok"])
                self.assertIn("limit", rec["error"])
                self.assertEqual(response.readline.call_args_list[0].args, (65,))
                conn.close.assert_called_once()

    def test_a_500_does_not_copy_the_upstream_body_into_the_report(self):
        from unittest.mock import Mock, patch
        conn = Mock()
        response = conn.getresponse.return_value
        response.status, response.read.return_value = 500, b"private prompt"
        with patch.object(bench._http, "connect", return_value=(conn, "")):
            result = bench.run_bench("http://127.0.0.1", "m", bench.build_workload(agents=1, turns=1), 1)
        self.assertEqual(result["error_samples"], ["status 500"])
        response.read.assert_not_called()

    def test_malformed_streams_count_as_errors_without_losing_later_cases(self):
        from unittest.mock import Mock, patch
        good = b'data: {"choices":[{"delta":{"content":"ok"}}]}\n'
        done = b'data: [DONE]\n'
        cases = bench.build_workload(agents=2, turns=1)
        for bad in (b'[]', b'{"choices":[null]}', b'{"choices":[{"delta":"bad"}]}',
                    b'{"choices":[{"delta":{"content":[1]}}]}', b'{"usage":"bad"}',
                    b'{"usage":{"completion_tokens":false}}', b'{"error":{"message":"hidden"}}'):
            conn = Mock()
            conn.getresponse.return_value.status = 200
            conn.getresponse.return_value.readline.side_effect = [good, b'data: ' + bad, good, done]
            with self.subTest(bad=bad), patch.object(bench._http, "connect", return_value=(conn, "")):
                result = bench.run_bench("http://127.0.0.1", "m", cases, 1)
                self.assertEqual((result["n"], result["errors"]), (2, 1))
                self.assertFalse(result["cases"][cases[0].id]["ok"])
                self.assertEqual(result["cases"][cases[1].id]["text"], "ok")
                self.assertEqual(conn.close.call_count, 2)

    def test_duplicate_case_ids_are_refused_before_the_first_request(self):
        from unittest.mock import patch
        case, = bench.build_workload(agents=1, turns=1)
        with patch.object(bench, "_one") as request, self.assertRaisesRegex(ValueError, "unique"):
            bench.run_bench("http://127.0.0.1", "m", [case, case], 1)
        request.assert_not_called()

    def test_run_measures_tokens_ttft_and_keeps_every_answer(self):
        cases = bench.build_workload(agents=4, turns=2)
        with FakeEngine({"max_seqs": 4}) as e:
            r = bench.run_bench(e.endpoint, "fake-model", cases, concurrency=4)
        self.assertEqual((r["n"], r["errors"]), (8, 0))
        self.assertEqual(r["tokens_source"], "usage")
        self.assertGreater(r["tok_s"], 0)
        self.assertGreater(r["completion_tokens"], 8 * 10)
        self.assertLessEqual(r["ttft_p50"], r["ttft_p95"])
        self.assertLess(r["ttft_p95"], r["lat_p95"] + 1e-9)
        self.assertEqual(set(r["cases"]), {c.id for c in cases})
        self.assertTrue(all(v["text"] for v in r["cases"].values()))
        self.assertNotIn("cases", bench.summary(r))

    def test_concurrency_is_respected_on_the_engine(self):
        cases = bench.build_workload(agents=6, turns=2)
        gate = threading.Event()  # every request waits inside the engine until three are in at once
        with FakeEngine({"max_seqs": 64}, inside=gate) as e:
            t = threading.Thread(target=lambda: bench.run_bench(e.endpoint, "m", cases, concurrency=3))
            t.start()
            end = time.time() + 120
            while e.inflight < 3 and time.time() < end:  # a condition, not a duration: slow boxes only wait longer
                time.sleep(0.01)
            self.assertEqual(e.inflight, 3)
            gate.set()
            t.join(120)
            self.assertEqual(e.peak, 3)  # all three at once, never a fourth, whatever the box's speed
            self.assertEqual(e.served, 12)

    def test_errors_are_counted_and_named_not_dropped(self):
        cases = bench.build_workload(agents=2, turns=2)
        with FakeEngine(status=500) as e:
            r = bench.run_bench(e.endpoint, "m", cases, concurrency=2)
        self.assertEqual((r["n"], r["errors"], r["tok_s"]), (4, 4, 0))
        self.assertIn("status 500", r["error_samples"][0])
        self.assertIsNone(r["ttft_p50"])

    def test_a_dead_endpoint_is_all_errors(self):
        with FakeEngine() as e:
            url = e.endpoint
        r = bench.run_bench(url, "m", bench.build_workload(agents=2, turns=1), concurrency=2, timeout=2)
        self.assertEqual(r["errors"], 2)

    def test_the_key_is_sent_as_given(self):
        with FakeEngine() as e:
            bench.run_bench(e.endpoint, "m", bench.build_workload(agents=1, turns=1), 1, api_key="k-test")
            headers = e.log[0][1]
        self.assertEqual(headers.get("authorization"), "Bearer k-test")

    def test_higher_speculative_k_up_to_three_raises_tok_s(self):
        cases = bench.build_workload(agents=4, turns=2)
        out = {}
        for k in (0, 3):
            with FakeEngine({"max_seqs": 4, "spec_k": k}) as e, scripted_bench():  # tok/s from the scripted delays, not the clock
                out[k] = bench.run_bench(e.endpoint, "m", cases, concurrency=4)["tok_s"]
        self.assertGreater(out[3], out[0] * 1.3)


class KneeTests(unittest.TestCase):
    def test_only_a_level_with_measured_output_and_no_errors_can_set_the_cap(self):
        from unittest.mock import patch
        good = dict(tok_s=10, ttft_p95=0.25, errors=0)
        for bad in ({**good, "errors": 1}, {**good, "tok_s": 0}):
            with self.subTest(bad=bad), patch.object(bench, "run_bench", side_effect=[bad, good, bad]):
                failed = bench.find_knee("unused", "m", [], levels=(4, 8))
                self.assertIsNone(failed["knee"])
                self.assertEqual(len(failed["table"]), 1)
                self.assertEqual(bench.find_knee("unused", "m", [], levels=(4, 8))["knee"], 4)

    def test_knee_is_where_more_concurrency_stops_paying(self):
        cases = bench.build_workload(agents=8, turns=2)
        with FakeEngine({"max_seqs": 4}, prefill_delay=0.005) as e, scripted_bench():
            k = bench.find_knee(e.endpoint, "m", cases, levels=(1, 2, 4, 8, 16))
        self.assertEqual(k["knee"], 4, k)
        self.assertLess(len(k["table"]), 5)  # it stopped once 8 added nothing
        self.assertIn("gained under", k["reason"])


if __name__ == "__main__":
    unittest.main()
