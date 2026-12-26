"""T-2935: a local Ollama serves 4096 tokens unless a num_ctx variant is used, whatever models.json says. served_context
reads what the server really serves (api/ps while loaded, else api/show); fm code corrects the profile to it and stops
before the first model call when the plan prompt cannot fit. Fake servers only."""
import http.server
import json
import os
import threading
import unittest

import helpers  # noqa: F401  (puts plugin/lib on sys.path)
from sampo import models as m
from test_code import CodeCase
from test_code_truncation import LONG


class Ollama:
    """A fake Ollama: GET /api/ps lists `loaded`, POST /api/show answers `show`; chat requests are recorded in .chat."""

    def __init__(self, loaded=(), show=None, ps=True, props=None):
        self.loaded, self.show, self.chat, self.ps_hits = list(loaded), show or {}, [], 0
        self.props = props  # T-4518: a llama.cpp server's GET /props body, when it serves one
        o = self

        class H(http.server.BaseHTTPRequestHandler):
            def log_message(self, *a):
                pass

            def reply(self, code, body):
                data = json.dumps(body).encode()
                self.send_response(code)
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)

            def do_GET(self):
                o.ps_hits += self.path == "/api/ps"
                if o.props is not None and self.path == "/props":
                    return self.reply(200, o.props)
                self.reply(200, {"models": o.loaded}) if ps and self.path == "/api/ps" else self.reply(404, {})

            def do_POST(self):
                raw = self.rfile.read(int(self.headers.get("Content-Length") or 0))
                if self.path == "/api/show":
                    return self.reply(200, o.show)
                o.chat.append(raw)
                self.reply(400, {"error": "no chat expected"})

        self.srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H)
        self.root = f"http://127.0.0.1:{self.srv.server_address[1]}"
        threading.Thread(target=self.srv.serve_forever, args=(0.02,), daemon=True).start()

    def profile(self, **kw):
        return dict({"name": "gpu", "kind": "openai", "base_url": self.root + "/v1", "model": "q:4b", "context": 32768}, **kw)

    def close(self):
        self.srv.shutdown()
        self.srv.server_close()


class ServedContext(unittest.TestCase):
    def serve(self, **kw):
        o = Ollama(**kw)
        self.addCleanup(o.close)
        return o

    def test_a_loaded_model_reports_its_ps_context(self):
        o = self.serve(loaded=[{"name": "q:4b", "context_length": 4096}], show={"parameters": "num_ctx 8192"})
        self.assertEqual(m.served_context(o.profile()), 4096)

    def test_an_unloaded_model_falls_back_to_show_then_unknown(self):
        o = self.serve(show={"parameters": "num_ctx 8192"})
        self.assertEqual(m.served_context(o.profile()), 8192)
        o = self.serve(show={"parameters": ""})  # T-2947: OLLAMA_CONTEXT_LENGTH is invisible here: unknown, not 4096
        self.assertIsNone(m.served_context(o.profile()))

    def test_a_non_ollama_or_non_loopback_profile_is_none(self):
        o = self.serve(ps=False)
        self.assertIsNone(m.served_context(o.profile()))
        self.assertIsNone(m.served_context(o.profile(base_url="https://api.example.com/v1")))
        self.assertIsNone(m.served_context(o.profile(kind="anthropic")))


class LlamaCppProps(unittest.TestCase):
    """T-4518: sampo code budgets against the context a llama.cpp server really serves (GET /props, n_ctx of its
    default slot), asked once per run, not the profile's context (24,576 in the profile this was seen with)."""

    def test_sampo_code_prompt_budget_reads_the_props_context_of_a_llamacpp_server(self):
        o = Ollama(ps=False, props={"default_generation_settings": {"n_ctx": 8192}, "n_ctx": 8192})
        self.addCleanup(o.close)
        self.assertEqual(m.served_context(o.profile(context=24576)), 8192)

    def test_sampo_code_prompt_budget_unknown_props_is_none_not_the_profile(self):
        o = Ollama(ps=False, props={"default_generation_settings": {}})
        self.addCleanup(o.close)
        self.assertIsNone(m.served_context(o.profile(context=24576)))
        o = Ollama(ps=False, props={"default_generation_settings": {"n_ctx": 3}})  # under 512: no answer
        self.addCleanup(o.close)
        self.assertIsNone(m.served_context(o.profile(context=24576)))

    def test_sampo_code_prompt_budget_a_remote_props_host_is_never_asked(self):
        o = Ollama(ps=False, props={"default_generation_settings": {"n_ctx": 8192}})
        self.addCleanup(o.close)
        self.assertIsNone(m.served_context(o.profile(context=24576, base_url="https://api.example.com/v1")))
        self.assertEqual(o.ps_hits, 0)

    def test_sampo_code_prompt_budget_a_base_url_with_a_trailing_slash_reads_the_props(self):  # T-7692
        o = Ollama(ps=False, props={"default_generation_settings": {"n_ctx": 8192}, "n_ctx": 8192})
        self.addCleanup(o.close)
        self.assertEqual(m.served_context(o.profile(context=24576, base_url=o.root + "/v1/")), 8192)


class Smith(CodeCase):
    def run_code(self, o):
        path = os.path.join(self.home, "models.json")
        with open(path, "w") as f:
            json.dump({"profiles": {"gpu": {"kind": "openai", "base_url": o.root + "/v1", "model": "q:4b",
                                            "context": 32768, "tools": True}}}, f)
        return self.code(LONG, "--model", "gpu", "--dry-plan", check=False)

    def test_a_profile_above_the_served_context_is_corrected_and_a_long_prompt_stops_before_any_call(self):
        o = Ollama(loaded=[{"name": "q:4b", "context_length": 1024}])
        self.addCleanup(o.close)
        r = self.run_code(o)
        out = r.stdout + r.stderr
        self.assertEqual(r.returncode, 1, out)
        self.assertIn("profile says 32768", out)
        self.assertIn("serves 1024", out)
        self.assertIn("num_ctx", out)  # the variant to use
        self.assertEqual(o.chat, [])  # stopped before the first model call

    def test_sampo_code_prompt_budget_a_llamacpp_props_context_below_the_profile_shrinks_it(self):
        o = Ollama(ps=False, props={"default_generation_settings": {"n_ctx": 1024}})
        self.addCleanup(o.close)
        r = self.run_code(o)
        out = r.stdout + r.stderr
        self.assertIn("profile says 32768", out)
        self.assertIn("serves 1024", out)
        self.assertEqual(o.chat, [])

    def test_sampo_code_prompt_budget_a_llamacpp_props_context_above_the_profile_is_the_budget(self):
        o = Ollama(ps=False, props={"default_generation_settings": {"n_ctx": 65536}})
        self.addCleanup(o.close)
        r = self.run_code(o)
        out = r.stdout + r.stderr
        self.assertIn("serves 65536", out)  # the real context, not the profile's 32768, is what the run budgets against
        self.assertNotIn("Traceback", out)

    def test_an_unknown_served_context_neither_shrinks_the_profile_nor_refuses_and_is_probed_once(self):
        o = Ollama()  # empty /api/ps, no num_ctx in /api/show
        self.addCleanup(o.close)
        r = self.run_code(o)
        out = r.stdout + r.stderr
        self.assertNotIn("profile says", out)
        self.assertNotIn("serves", out)
        self.assertEqual(o.ps_hits, 1)  # one probe per run, with ctx_variant off or on


if __name__ == "__main__":
    unittest.main()
