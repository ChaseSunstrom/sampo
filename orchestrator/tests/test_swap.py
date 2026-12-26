import json
import os
import tempfile
import unittest

from orchestrator import engines, swap


class SwapTests(unittest.TestCase):
    def test_render_uses_the_adapter_command_and_llama_swaps_port_macro(self):
        a = engines.get_adapter("llama")
        e = swap.entry("coder", a, "/models/q.gguf", {"max_seqs": 4, "prefix_caching": True}, ttl=300, aliases=["claude-sonnet"])
        text = swap.render([e], health_timeout=120)
        self.assertIn("healthCheckTimeout: 120", text)
        self.assertIn('  "coder":', text)
        self.assertIn("${PORT}", text)
        self.assertNotIn(swap.PORT_MARK, text)
        self.assertIn("ttl: 300", text)
        self.assertIn('aliases: ["claude-sonnet"]', text)
        cmd = json.loads(next(l for l in text.splitlines() if l.strip().startswith("cmd:")).split("cmd:", 1)[1])
        self.assertIn("-np 4", cmd)
        self.assertIn("--port ${PORT}", cmd)

    def test_awkward_strings_stay_inside_their_scalars(self):
        e = {"name": 'we"ird: #name', "argv": ["srv", "--arg", 'a "b" #c'], "ttl": 1}
        text = swap.render([e])
        self.assertEqual(json.loads(text.splitlines()[3].strip().rstrip(":")), 'we"ird: #name')
        cmd = json.loads(text.splitlines()[4].split("cmd:", 1)[1])
        self.assertIn('a "b" #c', cmd)

    def test_refusals(self):
        ok = {"name": "a", "argv": ["x"]}
        for bad in ([], [{"name": "", "argv": ["x"]}], [{"name": "a\nb", "argv": ["x"]}], [{"name": "a"}], [ok, ok]):
            with self.assertRaises(swap.SwapError, msg=bad):
                swap.render(bad)

    def test_an_inexpressible_knob_is_not_written_silently(self):
        with self.assertRaises(engines.ConfigError):
            swap.entry("x", engines.get_adapter("llama"), "m.gguf", {"no_such_knob": 1})

    def test_write_is_atomic_and_leaves_no_temp_file(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "swap.yaml")
            swap.write(p, "a: 1\n")
            swap.write(p, "a: 2\n")
            with open(p) as f:
                self.assertEqual(f.read(), "a: 2\n")
            self.assertEqual(os.listdir(d), ["swap.yaml"])


if __name__ == "__main__":
    unittest.main()
