"""Offline coverage of the T-12980 research note. No executable, host or website is probed."""
from pathlib import Path
import re
import sys
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
NOTE = ROOT / "docs/ORCHESTRATOR_REUSE.md"
with patch.object(sys, "path", [str(ROOT), *sys.path]):
    from orchestrator import engines


class OrchestratorReuse(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.note = NOTE.read_text(encoding="utf-8")
        cls.sections = dict(re.findall(r"^### ([^\n]+)\n(.*?)(?=^##|\Z)", cls.note, re.M | re.S))

    def row(self, name):
        rows = [line for line in self.note.splitlines() if line.startswith(f"| {name} |")]
        self.assertEqual(len(rows), 1, name)
        return [field.strip() for field in rows[0].strip("|").split("|")]

    def test_each_requested_component_has_its_own_decision_and_primary_source(self):
        sources = {
            "llm-d": "github.com/llm-d/llm-d",
            "vLLM production-stack router": "github.com/vllm-project/production-stack",
            "SGLang router": "docs.sglang.io/docs/advanced_features/dp_dpa_router_guide",
            "SGLang HiCache": "docs.sglang.io/docs/advanced_features/hicache_best_practices",
            "NVIDIA Dynamo": "github.com/ai-dynamo/dynamo",
            "LMCache": "docs.lmcache.ai/",
            "AIBrix": "github.com/vllm-project/aibrix",
            "LiteLLM": "docs.litellm.ai/docs/proxy/",
            "GPUStack": "github.com/gpustack/gpustack",
            "llama-swap": "github.com/mostlygeek/llama-swap",
        }
        for name, url in sources.items():
            with self.subTest(component=name):
                _, verdict, reason = self.row(name)
                self.assertIn(verdict, ("Reuse", "Skip"))
                self.assertIn("](https://" + url, reason)

    def test_reference_builds_cover_every_builtin_adapter_control(self):
        for adapter, section, citation in (
                (engines.VLLM(), "vLLM v0.12.0", "docs.vllm.ai/en/v0.12.0/cli/serve/"),
                (engines.SGLang(), "SGLang v0.5.9", "github.com/sgl-project/sglang/blob/v0.5.9/python/sglang/srt/server_args.py"),
                (engines.LlamaServer(), "llama.cpp b9000", "github.com/ggml-org/llama.cpp/blob/b9000/tools/server/README.md")):
            with self.subTest(engine=adapter.name):
                body = self.sections[section]
                self.assertIn("](https://" + citation + ")", body)
                # Only parse flags printed in the note. probe() could invoke the binary or use fallback data.
                flags = re.findall(r"`(-[a-zA-Z0-9-]+)`", body)
                controls = adapter.probe_text(" ".join(flags))
                self.assertTrue(controls)
                self.assertEqual([key for key, info in controls.items() if not info["supported"]], [])
                for knob in adapter.knobs:
                    if knob.kind == "bool":
                        self.assertTrue(set(knob.off_flags) <= set(flags), knob.name)
                        if knob.flags:
                            self.assertTrue(controls[knob.name]["flag"], knob.name)

    def test_host_inventory_distinguishes_observed_settings_from_versioned_examples(self):
        self.assertIn("| Engine | This box now | JARVIS now |", self.note)
        for engine in ("vLLM", "SGLang", "llama.cpp", "Basalt"):
            _, local, other, source = self.row(engine)
            for status in (local, other):
                if status != "Unknown":
                    self.assertRegex(status, r"\d")
                    self.assertIn("](", status)  # a future installed pin needs its own evidence
            self.assertTrue(source)
        historical = self.sections["Basalt 0.7.3 historical run"]
        self.assertIn("](LOCAL_EVAL.md", historical)
        self.assertIn("](../orchestrator/engines.py", historical)
        self.assertIn("Basalt 0.7.3", (NOTE.parent / "LOCAL_EVAL.md").read_text(encoding="utf-8"))
        for path in re.findall(r"\]\(([^)]+)\)", self.note):
            if not path.startswith("https://"):
                self.assertTrue((NOTE.parent / path.split("#")[0]).is_file(), path)


if __name__ == "__main__":
    unittest.main()
