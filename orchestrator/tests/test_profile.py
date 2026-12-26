import json
import os
import tempfile
import unittest

from orchestrator import profile

SMI = "0, NVIDIA GeForce RTX 5080, 16303, 1210, 575.51.03, 12.0\n1, NVIDIA RTX A2000, 12282, 4, 575.51.03, 8.6\n"
MEMINFO = "MemTotal:       65843200 kB\nMemFree:         1000 kB\nMemAvailable:   40000000 kB\n"


def fake_runner(rc=0, out=SMI, err=""):
    calls = []

    def run(argv, timeout=15):
        calls.append(argv)
        return rc, out, err
    run.calls = calls
    return run


class ProfileTests(unittest.TestCase):
    def test_collects_gpus_ram_and_engines(self):
        which = {"vllm": "/usr/bin/vllm", "llama-server": "/opt/llama-server"}.get
        p = profile.collect(fake_runner(), meminfo=MEMINFO, which=which, cpus=16)
        self.assertEqual([g["name"] for g in p["gpus"]], ["NVIDIA GeForce RTX 5080", "NVIDIA RTX A2000"])
        self.assertEqual(p["gpu_mem_total_mb"], 16303 + 12282)
        self.assertEqual(p["ram_total_mb"], 65843200 // 1024)
        self.assertEqual(p["cpus"], 16)
        self.assertEqual(p["engines"], {"vllm": "/usr/bin/vllm", "sglang": None, "llama": "/opt/llama-server", "basalt": None})
        self.assertEqual(p["errors"], [])
        self.assertEqual(json.loads(json.dumps(p))["schema"], profile.SCHEMA)

    def test_no_gpu_tool_is_an_error_not_zero_gpus_silently(self):
        p = profile.collect(fake_runner(127, "", "nvidia-smi: not found"), meminfo=MEMINFO, which=lambda n: None, cpus=4)
        self.assertEqual(p["gpus"], [])
        self.assertTrue(any(e.startswith("gpu:") and "127" in e for e in p["errors"]), p["errors"])

    def test_bad_rows_are_named_and_missing_ram_is_absent(self):
        p = profile.collect(fake_runner(out="0, A, notanumber, 1, d, c\n" + SMI), meminfo="", which=lambda n: None, cpus=1)
        self.assertEqual(len(p["gpus"]), 2)
        self.assertTrue(any("unparsed row" in e for e in p["errors"]))
        self.assertNotIn("ram_total_mb", p)
        self.assertTrue(any(e.startswith("ram:") for e in p["errors"]))

    def test_real_runner_reports_a_missing_binary(self):
        rc, out, err = profile.run_cmd(["definitely-not-a-binary-xyz"])
        self.assertEqual(rc, 127)
        self.assertIn("not found", err)

    def test_save_load_round_trip_and_schema_check(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "hw.json")
            p = profile.collect(fake_runner(), meminfo=MEMINFO, which=lambda n: None, cpus=2)
            profile.save(p, path)
            self.assertEqual(profile.load(path), p)
            with open(path, "w") as f:
                json.dump({"schema": 99}, f)
            with self.assertRaises(ValueError):
                profile.load(path)


if __name__ == "__main__":
    unittest.main()
