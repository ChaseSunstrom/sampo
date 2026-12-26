import json
import os
import unittest

from orchestrator.tests.fake_engine import FakeEngine
from orchestrator import engines

VLLM_HELP = """usage: vllm serve [model_tag] [options]
  --max-num-seqs MAX_NUM_SEQS
  --max-num-batched-tokens MAX_NUM_BATCHED_TOKENS
  --gpu-memory-utilization GPU_MEMORY_UTILIZATION
  --enable-prefix-caching, --no-enable-prefix-caching
  --enable-chunked-prefill, --no-enable-chunked-prefill
  --speculative-config SPECULATIVE_CONFIG
  --kv-cache-dtype {auto,fp8}
"""
SGLANG_HELP = """usage: launch_server.py [-h] --model-path MODEL_PATH
  --max-running-requests MAX_RUNNING_REQUESTS
  --mem-fraction-static MEM_FRACTION_STATIC
  --chunked-prefill-size CHUNKED_PREFILL_SIZE
  --disable-radix-cache
  --speculative-algorithm {EAGLE,NGRAM}
  --speculative-num-steps N
  --kv-cache-dtype {auto,fp8_e5m2}
"""
LLAMA_HELP = """----- common params -----
-b,    --batch-size N        logical maximum batch size (default: 2048)
-ub,   --ubatch-size N       physical maximum batch size (default: 512)
-np,   --parallel N          number of parallel sequences to decode
-fa,   --flash-attn [on|off|auto]
--cache-prompt, --no-cache-prompt
--cache-reuse N
-ctk,  --cache-type-k TYPE
-ctv,  --cache-type-v TYPE
--spec-draft-n-max N
"""
# an older llama.cpp build: the draft flag has its old name and there is no --cache-reuse
LLAMA_OLD_HELP = LLAMA_HELP.replace("--spec-draft-n-max N", "--draft-max N").replace("--cache-reuse N", "")


def helper(text, rc=0):
    return lambda argv, timeout=15: (rc, text, "")


class ProbeTests(unittest.TestCase):
    def test_vllm_probe_reads_the_help_text(self):
        p = engines.VLLM().probe(helper(VLLM_HELP))
        self.assertEqual(p["source"], "help")
        self.assertTrue(all(p["knobs"][k]["supported"] for k in ("max_seqs", "prefix_caching", "spec_k", "kv_dtype", "gpu_mem")))
        self.assertEqual(p["knobs"]["prefix_caching"]["off_flag"], "--no-enable-prefix-caching")
        self.assertFalse(p["knobs"]["kv_dtype"]["lossless"])

    def test_a_flag_missing_from_help_is_unsupported(self):
        p = engines.LlamaServer().probe(helper(LLAMA_OLD_HELP))
        self.assertFalse(p["knobs"]["cache_reuse"]["supported"])
        self.assertEqual(p["knobs"]["spec_k"]["flag"], "--draft-max")  # the older alternative is found and used

    def test_flag_matching_is_whole_word(self):
        # "-b" must not match inside "--no-b..." or "-bar"; "--parallel" must not match "--parallel-foo"
        p = engines.LlamaServer().probe(helper("--cache-prompt\n--parallel-foo N\n  --batch-size-x\n-bar" + " " * 40))
        self.assertFalse(p["knobs"]["max_seqs"]["supported"])
        self.assertFalse(p["knobs"]["max_batched_tokens"]["supported"])

    def test_unreadable_help_falls_back_to_pinned_and_says_so(self):
        p = engines.VLLM().probe(helper("", rc=127))
        self.assertEqual(p["source"], "pinned")
        self.assertTrue(p["knobs"]["max_seqs"]["supported"])
        self.assertTrue(any("pinned" in n for n in p["notes"]), p["notes"])

    def test_help_that_names_no_known_flag_is_pinned_too(self):
        p = engines.SGLang().probe(helper("usage: something else entirely " * 3))
        self.assertEqual(p["source"], "pinned")

    def test_sglang_prefix_caching_maps_to_the_disable_flag(self):
        a = engines.SGLang()
        p = a.probe(helper(SGLANG_HELP))
        self.assertTrue(p["knobs"]["prefix_caching"]["supported"])
        on = a.command("m", "127.0.0.1", 9, {"prefix_caching": True}, p)
        off = a.command("m", "127.0.0.1", 9, {"prefix_caching": False}, p)
        self.assertNotIn("--disable-radix-cache", on)
        self.assertIn("--disable-radix-cache", off)

    def test_basalt_without_a_table_proposes_nothing_and_cannot_launch(self):
        a = engines.get_adapter("basalt")
        p = a.probe(helper(""))
        self.assertEqual(p["knobs"], {})
        self.assertEqual(a.candidates(p), [])
        with self.assertRaises(engines.ConfigError):
            a.command("m", "127.0.0.1", 1, {}, p)

    def test_basalt_with_an_engine_file_takes_its_knobs_and_template(self):
        import tempfile
        spec = {"engine": "basalt", "cmd_template": ["basalt", "--model", "{model}", "--port", "{port}"],
                "knobs": [{"name": "max_seqs", "flags": ["--slots"], "kind": "int", "lossless": True, "candidates": [4, 8]}]}
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "basalt.json")
            with open(path, "w") as f:
                json.dump(spec, f)
            a = engines.parse_engine_file(path)
        p = a.probe(helper("--slots N usage text long enough to count as help output"))
        self.assertEqual(a.candidates(p), [("max_seqs", [4, 8])])
        self.assertEqual(a.command("/m", "h", 7, {"max_seqs": 8}, p), ["basalt", "--model", "/m", "--port", "7", "--slots", "8"])

    def test_unknown_engine_and_bad_knob_rows_raise(self):
        with self.assertRaises(engines.ConfigError):
            engines.get_adapter("tgi")
        with self.assertRaises(engines.ConfigError):
            engines.knobs_from_json([{"name": "x", "flags": [], "kind": "int"}])


class CommandTests(unittest.TestCase):
    def test_vllm_command(self):
        a = engines.VLLM()
        p = a.probe(helper(VLLM_HELP))
        argv = a.command("Qwen/x", "127.0.0.1", 8000, {"max_seqs": 64, "prefix_caching": True, "spec_k": 3, "kv_dtype": "fp8",
                                                      "served_name": "m", "extra_args": ["--max-model-len", "32768"]}, p)
        self.assertEqual(argv[:6], ["vllm", "serve", "Qwen/x", "--host", "127.0.0.1", "--port"])
        self.assertIn("--max-num-seqs", argv)
        self.assertEqual(argv[argv.index("--max-num-seqs") + 1], "64")
        self.assertEqual(json.loads(argv[argv.index("--speculative-config") + 1]), {"method": "ngram", "num_speculative_tokens": 3})
        self.assertEqual(argv[-2:], ["--max-model-len", "32768"])
        self.assertIn("--served-model-name", argv)

    def test_llama_command_uses_each_cache_type_flag_and_the_probed_spec_flag(self):
        a = engines.LlamaServer()
        p = a.probe(helper(LLAMA_OLD_HELP))
        argv = a.command("/g.gguf", "127.0.0.1", 8080, {"max_seqs": 4, "kv_dtype": "q8_0", "spec_k": 2, "flash_attn": "on"}, p)
        self.assertEqual(argv[:2], ["llama-server", "-m"])
        self.assertEqual(argv[argv.index("-ctk") + 1], "q8_0")
        self.assertEqual(argv[argv.index("-ctv") + 1], "q8_0")
        self.assertEqual(argv[argv.index("--draft-max") + 1], "2")
        self.assertEqual(argv[argv.index("-np") + 1], "4")

    def test_sglang_command(self):
        a = engines.SGLang()
        p = a.probe(helper(SGLANG_HELP))
        argv = a.command("/m", "0.0.0.0", 30000, {"max_seqs": 32, "spec_k": 2, "gpu_mem": 0.88}, p)
        self.assertEqual(argv[:3], ["python3", "-m", "sglang.launch_server"])
        self.assertEqual(argv[argv.index("--speculative-algorithm") + 1], "NGRAM")
        self.assertEqual(argv[argv.index("--speculative-num-steps") + 1], "2")
        self.assertEqual(argv[argv.index("--mem-fraction-static") + 1], "0.88")

    def test_an_unsupported_or_unknown_knob_raises_never_drops(self):
        a = engines.LlamaServer()
        p = a.probe(helper(LLAMA_OLD_HELP))
        with self.assertRaises(engines.ConfigError):
            a.command("m", "h", 1, {"cache_reuse": 256}, p)
        with self.assertRaises(engines.ConfigError):
            a.command("m", "h", 1, {"no_such_knob": 1}, p)
        v = engines.VLLM()
        pv = v.probe(helper(VLLM_HELP.replace("--no-enable-prefix-caching", "")))
        self.assertEqual(v.expressible("prefix_caching", False, pv["knobs"]["prefix_caching"]), False)
        with self.assertRaises(engines.ConfigError):
            v.command("m", "h", 1, {"prefix_caching": False}, pv)

    def test_candidates_are_lossless_first(self):
        a = engines.VLLM()
        p = a.probe(helper(VLLM_HELP))
        names = [n for n, _ in a.candidates(p)]
        self.assertIn("max_seqs", names)
        self.assertNotIn("kv_dtype", names)
        self.assertIn("kv_dtype", [n for n, _ in a.candidates(p, lossless_only=False)])


class HealthTests(unittest.TestCase):
    def test_health_and_capabilities_against_a_fake_engine(self):
        with FakeEngine(models=("m1", "m2")) as e:
            h = engines.health(e.endpoint)
            self.assertTrue(h["ok"])
            self.assertEqual(h["models"], ["m1", "m2"])
            c = engines.capabilities(e.endpoint, "m1")
            self.assertTrue(c["chat"] and c["stream"] and c["usage_in_stream"], c)

    def test_health_names_a_dead_endpoint_and_a_bad_answer(self):
        with FakeEngine() as e:
            url = e.endpoint
        h = engines.health(url, timeout=1)
        self.assertFalse(h["ok"])
        self.assertTrue(h["error"])
        with FakeEngine(status=500) as e:
            self.assertFalse(engines.capabilities(e.endpoint, "m")["chat"])
        self.assertFalse(engines.health("not-a-url")["ok"])

    def test_probe_with_endpoint_includes_health(self):
        with FakeEngine() as e:
            p = engines.VLLM().probe(helper(VLLM_HELP), endpoint=e.endpoint)
        self.assertTrue(p["health"]["ok"])


if __name__ == "__main__":
    unittest.main()
