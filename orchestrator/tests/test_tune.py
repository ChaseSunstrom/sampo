import os
import sys
import tempfile
import unittest
from unittest import mock

from orchestrator.tests.fake_engine import FakeLauncher, scripted_bench
from orchestrator import bench, engines, gate, tune

HERE = os.path.dirname(__file__)

CASES = bench.build_workload(agents=6, turns=3)
FAST = dict(token_delay=0.0005, prefill_delay=0.004)
SEARCH = ["max_seqs", "spec_k", "prefix_caching"]
_scripted = scripted_bench()


def setUpModule():
    # every tok/s the tuner compares comes from the fake engine's scripted delays, never from the clock, so a loaded box
    # cannot change which config wins
    _scripted.__enter__()


def tearDownModule():
    _scripted.__exit__(None, None, None)


def probe_for(name):
    a = engines.get_adapter(name)
    return a, a.probe(help_text=" ".join(f for k in a.knobs for f in list(k.flags) + list(k.off_flags)))


class TuneEachEngine(unittest.TestCase):
    def test_every_engine_gets_a_faster_config_that_passes_the_gate(self):
        for name in ("vllm", "sglang", "llama"):
            with self.subTest(engine=name):
                a, probe = probe_for(name)
                launcher = FakeLauncher(**FAST)
                r = tune.tune(a, "/models/m", {"max_seqs": 2}, launcher, probe, CASES, 6, knobs=SEARCH)
                self.assertTrue(r["improved"], r["notes"])
                self.assertGreater(r["tok_s"], r["baseline"]["tok_s"] * 1.05)
                self.assertGreater(r["config"]["max_seqs"], 2)
                self.assertTrue(r["gate"]["passed"])
                self.assertEqual(r["concurrency"], 6)
                # the proposed config is one the engine can be started with: its argv is built, flags and all
                argv = a.command("/models/m", "127.0.0.1", 8000, r["config"], probe)
                self.assertEqual(r["argv"], argv)
                self.assertIn(a.knob("max_seqs").flags[0], argv)

    def test_basalt_style_engine_from_an_engine_file(self):
        a = engines.OpenAICompat(launch=["basalt"], cmd_template=["basalt", "serve", "{model}", "--port", "{port}"],
                                 extra_knobs=engines.knobs_from_json([{"name": "max_seqs", "flags": ["--slots"], "kind": "int", "lossless": True, "candidates": [2, 6]}]))
        probe = a.probe(help_text="usage: basalt serve --slots N --port P --host H")
        r = tune.tune(a, "m", {"max_seqs": 2}, FakeLauncher(**FAST), probe, CASES, 6)
        self.assertTrue(r["improved"], r)
        self.assertEqual(r["config"]["max_seqs"], 6)
        self.assertEqual(r["argv"], ["basalt", "serve", "m", "--port", "8000", "--slots", "6"])

    def test_an_engine_file_without_a_launch_key_still_gets_its_argv(self):
        a = engines.OpenAICompat(cmd_template=["basalt", "serve", "{model}", "--port", "{port}"],
                                 extra_knobs=engines.knobs_from_json([{"name": "max_seqs", "flags": ["--slots"], "kind": "int", "lossless": True, "candidates": [2, 6]}]))
        probe = a.probe(help_text="usage: basalt serve --slots N --port P --host H")
        r = tune.tune(a, "m", {"max_seqs": 2}, FakeLauncher(**FAST), probe, CASES, 6, knobs=["max_seqs"])
        self.assertIsNotNone(r["argv"], r["notes"])
        self.assertEqual(r["argv"][:5], ["basalt", "serve", "m", "--port", "8000"])


class TuneRefusals(unittest.TestCase):
    def setUp(self):
        self.a, self.probe = probe_for("vllm")

    def test_a_lossy_fp8_config_is_faster_but_the_gate_refuses_it(self):
        r = tune.tune(self.a, "m", {"max_seqs": 6}, FakeLauncher(**FAST), self.probe, CASES, 6, allow_lossy=True, knobs=["kv_dtype"])
        t = next(t for t in r["trials"] if t["value"] == "fp8")
        self.assertEqual(t["status"], "gate_failed", t)
        self.assertTrue(t["reasons"])
        self.assertFalse(r["improved"])
        self.assertNotIn("kv_dtype", r["config"])

    def test_lossy_knobs_are_not_even_tried_by_default(self):
        launcher = FakeLauncher(**FAST)
        r = tune.tune(self.a, "m", {"max_seqs": 6}, launcher, self.probe, CASES, 6, knobs=["kv_dtype", "spec_k"])
        self.assertTrue(all(t["knob"] != "kv_dtype" for t in r["trials"]))
        self.assertTrue(all("kv_dtype" not in c for c in launcher.launched))

    def test_a_launch_failure_is_recorded_and_the_search_goes_on(self):
        self.probe["knobs"]["gpu_mem"]["candidates"] = [0.9, 0.97]
        r = tune.tune(self.a, "m", {"max_seqs": 6}, FakeLauncher(**FAST), self.probe, CASES, 6, knobs=["gpu_mem"])
        failed = [t for t in r["trials"] if t["status"] == "launch_failed"]
        self.assertEqual([t["value"] for t in failed], [0.97])
        self.assertIn("out of memory", failed[0]["error"])
        self.assertTrue(any(t["value"] == 0.9 for t in r["trials"]))

    def test_nothing_faster_keeps_the_current_config(self):
        # slots beyond the 6 agents buy nothing (tok/s comes from the scripted delays, so no jitter passes for a win)
        r = tune.tune(self.a, "m", {"max_seqs": 16}, FakeLauncher(**FAST), self.probe, CASES, 6, knobs=["max_seqs"])
        self.assertFalse(r["improved"])
        self.assertEqual(r["config"], {"max_seqs": 16})
        self.assertEqual(r["gain"], 1.0)

    def test_a_broken_baseline_stops_the_run_instead_of_tuning_against_nothing(self):
        with self.assertRaises(tune.LaunchError):
            tune.tune(self.a, "m", {"max_seqs": 6}, lambda cfg: _Down(), self.probe, CASES, 6)

    def test_the_trial_budget_is_honoured(self):
        r = tune.tune(self.a, "m", {"max_seqs": 2}, FakeLauncher(**FAST), self.probe, CASES, 6, knobs=SEARCH, max_trials=1)
        self.assertEqual(len(r["trials"]), 1)
        self.assertTrue(any("budget" in n for n in r["notes"]))


class _Down:
    def __enter__(self):
        raise tune.LaunchError("cannot start")

    def __exit__(self, *a):
        pass


class ProcessLauncherTests(unittest.TestCase):
    def argv(self, config, host, port):
        return [sys.executable, os.path.join(HERE, "fake_engine.py"), "--port", str(port), "--slots", str(config.get("max_seqs", 2))]

    def test_starts_a_real_process_serves_and_stops_it(self):
        launcher = tune.ProcessLauncher(self.argv, ready_timeout=120)
        with launcher({"max_seqs": 3}) as endpoint:
            self.assertTrue(engines.health(endpoint)["ok"])
            res = bench.run_bench(endpoint, "fake-model", bench.build_workload(agents=2, turns=1), 2)
            self.assertEqual(res["errors"], 0)
        self.assertFalse(engines.health(endpoint, timeout=1)["ok"])

    def test_a_process_that_dies_before_it_is_ready_is_a_launch_error_with_its_log(self):
        bad = tune.ProcessLauncher(lambda c, h, p: [sys.executable, "-c", "import sys; print('CUDA out of memory'); sys.exit(3)"], ready_timeout=120)
        with self.assertRaises(tune.LaunchError) as cm:
            bad({}).__enter__()
        self.assertIn("rc=3", str(cm.exception))
        self.assertIn("out of memory", str(cm.exception))

    def test_a_missing_binary_and_an_unexpressible_config_are_launch_errors(self):
        with self.assertRaises(tune.LaunchError):
            tune.ProcessLauncher(lambda c, h, p: ["/no/such/engine-binary"]).__call__({}).__enter__()

        def refuse(c, h, p):
            raise engines.ConfigError("knob not supported")
        with self.assertRaises(tune.LaunchError):
            tune.ProcessLauncher(refuse)({}).__enter__()

    def test_a_symlink_pre_placed_at_the_log_path_is_refused_not_followed(self):
        with tempfile.TemporaryDirectory() as d:
            victim = os.path.join(d, "victim")
            with open(victim, "w") as f:
                f.write("keep")
            with mock.patch.object(tune, "free_port", return_value=45678):
                os.symlink(victim, os.path.join(d, f"orchestrator-engine-{os.getpid()}-45678.log"))
                with self.assertRaises(tune.LaunchError) as cm:
                    tune.ProcessLauncher(self.argv, log_dir=d)({}).__enter__()
            self.assertIn("engine log", str(cm.exception))
            with open(victim) as f:
                self.assertEqual(f.read(), "keep")

    def test_the_default_log_dir_is_private_and_logs_are_0600(self):
        launcher = tune.ProcessLauncher(self.argv, ready_timeout=120)
        self.assertEqual(os.stat(launcher.log_dir).st_mode & 0o777, 0o700)
        with launcher({"max_seqs": 2}):
            logs = [os.path.join(launcher.log_dir, n) for n in os.listdir(launcher.log_dir)]
            self.assertEqual(len(logs), 1)
            self.assertEqual(os.stat(logs[0]).st_mode & 0o777, 0o600)

    def test_a_process_that_never_becomes_ready_is_stopped(self):
        slow = tune.ProcessLauncher(lambda c, h, p: [sys.executable, "-c", "import time; time.sleep(60)"], ready_timeout=1)
        ctx = slow({})
        with self.assertRaises(tune.LaunchError):
            ctx.__enter__()
        self.assertIsNotNone(ctx.proc.poll())

    def test_a_leader_that_exits_first_still_takes_its_workers_down(self):
        def alive(pid):  # a zombie is dead: its parent or init has only to reap it
            try:
                with open(f"/proc/{pid}/stat") as f:
                    return f.read().rsplit(") ", 1)[1][0] != "Z"
            except OSError:
                return False

        with tempfile.TemporaryDirectory() as d:
            pidfile = os.path.join(d, "worker.pid")
            worker = f"import os, time\nwith open({pidfile + '.tmp'!r}, 'w') as f: f.write(str(os.getpid()))\n" \
                     f"os.replace({pidfile + '.tmp'!r}, {pidfile!r})\ntime.sleep(60)"
            leader = "\n".join([
                "import os, subprocess, sys, time",
                f"subprocess.Popen([sys.executable, '-c', {worker!r}])",
                f"while not os.path.exists({pidfile!r}): time.sleep(0.05)",
                "sys.exit(3)",
            ])
            launcher = tune.ProcessLauncher(lambda c, h, p: [sys.executable, "-c", leader], ready_timeout=120)
            with self.assertRaises(tune.LaunchError) as cm:
                launcher({}).__enter__()
            self.assertIn("rc=3", str(cm.exception))
            with open(pidfile) as f:
                self.assertFalse(alive(int(f.read())), "the worker outlived the engine's leader")


if __name__ == "__main__":
    unittest.main()
