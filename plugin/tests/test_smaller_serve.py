"""T-5218. A serving measurement must own the GPU before sending one short, local request."""
# map-links: plugin/lib/sampo/models.py, plugin/lib/sampo/smaller.py
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest import mock

import helpers  # noqa: F401
from sampo import models as m


class Lease(unittest.TestCase):
    url = "http://127.0.0.1:1/api/chat"

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name, "gpu.json")
        patch = mock.patch.object(m, "_gpu_file", return_value=str(self.path))
        patch.start()
        self.addCleanup(patch.stop)

    def test_busy_same_model_refuses_without_queuing_or_timeout_bypass(self):
        token, _ = m._gpu_take(self.url, "local")
        with self.assertRaisesRegex(m.ModelError, "busy"):
            m._gpu_take(self.url, "local", exclusive=True)
        data = json.loads(self.path.read_text())
        self.assertEqual(list(data["calls"]), [token])
        self.assertFalse(data["wait"])
        m._gpu_give(token, "local", self.url)
        me, _ = m._gpu_take(self.url, "local", exclusive=True)
        self.assertTrue(json.loads(self.path.read_text())["calls"][me]["exclusive"])
        with mock.patch.object(m, "GPU_POLL", 0.002):
            with self.assertRaisesRegex(m.ModelError, "busy"):
                m._gpu_take(self.url, "local", timeout=0.001)
        m._gpu_give(me, "local", self.url)
        self.assertFalse(json.loads(self.path.read_text())["calls"])

    def test_unavailable_or_damaged_ledger_cannot_grant_a_probe(self):
        with mock.patch.object(m, "_gpu_file", return_value=os.path.dirname(self.path)):
            with self.assertRaises(m.ModelError):
                m._gpu_take(self.url, "local", exclusive=True)
        for data in ('{"calls":', '[]', '{"calls": "wrong"}', '{"calls":{"a":{}}}'):
            with self.subTest(data=data):
                self.path.write_text(data)
                with self.assertRaises(m.ModelError):
                    m._gpu_take(self.url, "local", exclusive=True)
                self.assertEqual(self.path.read_text(), data)

    def test_contended_file_lock_skips_instead_of_waiting(self):
        import fcntl
        with self.path.open("a+") as fp:
            fcntl.flock(fp, fcntl.LOCK_EX)
            with self.assertRaisesRegex(m.ModelError, "busy"):
                m._gpu_take(self.url, "local", exclusive=True)

    def test_an_existing_hold_takes_priority(self):
        import time
        self.path.write_text(json.dumps({"last": {"other": {"pid": os.getpid() + 1, "t": time.time()}}}))
        with self.assertRaisesRegex(m.ModelError, "busy"):
            m._gpu_take(self.url, "local", exclusive=True)


class Serving(unittest.TestCase):
    def setUp(self):
        from sampo import smaller
        self.measure = smaller.probe
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.file = Path(self.tmp.name, "gpu.json")
        for patch in (mock.patch.object(m, "_gpu_file", return_value=str(self.file)),
                      mock.patch.object(m, "local_off", return_value=False),
                      mock.patch.object(m, "refuse_here"), mock.patch.object(smaller, "_capacity", return_value=10000)):
            patch.start()
            self.addCleanup(patch.stop)
        m._tags.cache_clear()

    def endpoint(self, *replies):
        import test_models
        self.server = test_models.Fake([(200, item, None) for item in replies])
        self.addCleanup(self.server.close)
        return {"name": "small", "model": "tiny", "kind": "openai", "base_url": self.server.url}

    def test_ollama_server_counters_and_only_one_call_under_lease(self):
        p = self.endpoint({"models": []}, {"models": [{"name": "tiny:latest", "size": 1000}]},
                          {"message": {"content": "ok"}, "prompt_eval_count": 35, "prompt_eval_duration": 500000000,
                           "load_duration": 1500000000, "eval_count": 40, "eval_duration": 2000000000},
                          {"models": [{"name": "tiny", "size": 1200, "size_vram": 900}]})
        send = m._send

        def check(*a):
            self.assertEqual(len(json.loads(self.file.read_text())["calls"]), 1)
            return send(*a)
        with mock.patch.object(m, "_send", side_effect=check):
            row = self.measure(p)
        self.assertEqual(row["status"], "served", row)
        self.assertEqual((row["source"], row["load_s"], row["prompt_tps"], row["generation_tps"]),
                         ("ollama", 1.5, 70, 20))
        self.assertEqual((row["size"], row["vram_share"]), (1200, .75))
        self.assertEqual([r[1] for r in self.server.seen if r[0] == "POST"], ["/api/chat"])
        self.assertFalse(json.loads(self.file.read_text())["calls"])

    def test_llama_cpp_timings_and_metadata(self):
        p = self.endpoint({}, {"data": [{"id": "tiny", "meta": {"size": 1500}}]},
                          {"timings": {"prompt_per_second": 99, "predicted_n": 15, "predicted_ms": 500},
                           "choices": [{"message": {"content": "ok"}}]})
        row = self.measure(p)
        self.assertEqual((row["source"], row["prompt_tps"], row["generation_tps"]), ("llama.cpp", 99, 30))
        self.assertIsNone(row["load_s"])
        self.assertEqual(self.server.seen[-1][1], "/v1/chat/completions")

    def test_wall_is_labeled_and_no_invented_speeds(self):
        p = self.endpoint({}, {"data": [{"id": "tiny", "size": 800}]},
                          {"choices": [{"message": {"content": "ok"}}], "usage": {"completion_tokens": 10}})
        row = self.measure(p)
        self.assertEqual(row["source"], "wall")
        self.assertGreater(row["generation_tps"], 0)
        self.assertIsNone(row["prompt_tps"])
        self.assertIsNone(row["load_s"])

    def test_too_large_unknown_or_absent_never_loads_or_pulls(self):
        for tag in ({"name": "tiny", "size": 10001}, {"name": "tiny"}, {"name": "other", "size": 10}):
            with self.subTest(tag=tag):
                p = self.endpoint({"models": []}, {"models": [tag]})
                self.assertEqual(self.measure(p)["status"], "cannot-serve")
                self.assertFalse(any(r[0] == "POST" for r in self.server.seen))

    def test_no_calls_to_remote_or_disabled_models_or_during_a_lease(self):
        p = self.endpoint({"models": []})
        with mock.patch.object(m, "local_off", return_value=True):
            self.assertEqual(self.measure(p)["status"], "skipped")
        self.assertEqual(self.measure(dict(p, base_url="https://example.invalid/v1"))["status"], "skipped")
        self.assertEqual(self.measure(dict(p, avoid=["text"]))["status"], "skipped")
        token, _ = m._gpu_take(self.server.url, "tiny")
        result = self.measure(p)
        self.assertEqual(result["status"], "skipped")
        self.assertIn("busy", result["reason"])
        self.assertFalse(self.server.seen)
        m._gpu_give(token, "tiny", self.server.url)

    def test_error_is_not_a_speed_and_releases_lease_without_retry(self):
        p = self.endpoint({"models": []}, {"models": [{"name": "tiny", "size": 400}]},
                          {"error": "incomplete", "eval_count": 4, "eval_duration": 900})
        self.assertEqual(self.measure(p)["status"], "error")
        self.assertFalse(json.loads(self.file.read_text())["calls"])
        self.assertEqual(sum(r[0] == "POST" for r in self.server.seen), 1)


class ServeStore(unittest.TestCase):
    def test_serve_restricts_endpoints_deduplicates_and_does_not_persist_profile_secrets(self):
        from types import SimpleNamespace
        from sampo import smaller
        conf = {"a": {"name": "a", "kind": "openai", "base_url": "http://127.0.0.1/v1", "key_env": "NOT_STORED"},
                "b": {"name": "b", "kind": "openai", "base_url": "https://example.invalid/v1"}}
        with tempfile.TemporaryDirectory() as root, mock.patch.object(m, "configured", return_value=(None, conf)), \
                mock.patch.object(smaller, "probe", return_value={"profile": "a", "status": "served"}) as ask:
            p = SimpleNamespace(root=root, dir=root)
            with self.assertRaises(ValueError):
                smaller.serve(p, ["a", "b"])
            ask.assert_not_called()
            rows = smaller.serve(p, ["a", "a"])
            ask.assert_called_once_with(conf["a"])
            saved = Path(root, "research/models/serve.jsonl")
            self.assertEqual([json.loads(saved.read_text())], rows)
            self.assertNotIn("NOT_STORED", saved.read_text())

    def test_no_append_through_redirected_paths_or_hard_links(self):
        from types import SimpleNamespace
        from sampo import smaller
        with tempfile.TemporaryDirectory() as root, tempfile.TemporaryDirectory() as outside:
            p = SimpleNamespace(root=root, dir=root)
            research = Path(root, "research")
            research.symlink_to(outside, target_is_directory=True)
            with self.assertRaises(OSError):
                smaller._append(p, "serve.jsonl", {})
            self.assertFalse(list(Path(outside).iterdir()))
            research.unlink()
            folder = research / "models"
            folder.mkdir(parents=True)
            original = Path(outside, "original")
            original.write_text("saved")
            (folder / "serve.jsonl").hardlink_to(original)
            with self.assertRaises(ValueError):
                smaller._append(p, "serve.jsonl", {})
            self.assertEqual(original.read_text(), "saved")


class ServeCommand(helpers.ForemanTestCase):
    def test_missing_profile_reports_usage_and_leaves_no_measurement(self):
        self.fm("init")
        r = self.fm("smaller", "serve", "--profile", "no-such-profile", check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("loopback", r.stderr)
        self.assertNotIn("Traceback", r.stderr)
        self.assertFalse(Path(self.repo, "research/models/serve.jsonl").exists())


class Capacity(unittest.TestCase):
    def test_free_device_memory_and_host_reserves_bound_new_loads(self):
        from types import SimpleNamespace
        from sampo import smaller
        with mock.patch.object(smaller.c, "_mem_floor_default", return_value=6000), \
                mock.patch.object(smaller.c, "_mem_available_mb", side_effect=[8000, 5900, 8000]), \
                mock.patch.object(smaller.subprocess, "run", side_effect=[
                    SimpleNamespace(returncode=0, stdout="1000\n2000\n"), FileNotFoundError()]) as smi:
            self.assertEqual(smaller._capacity(), int(4000 * m.GPU_FILL * 2**20))
            self.assertEqual(smaller._capacity(), 0)
            self.assertEqual(smaller._capacity(), int(2000 * m.GPU_FILL * 2**20))
            self.assertIn("--query-gpu=memory.free", smi.call_args.args[0])
