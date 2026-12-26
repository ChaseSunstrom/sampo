"""T-5217: models.quant_variant makes BASE at a quantisation level with `ollama create --quantize` from an f16 or bf16
source only, reuses a variant /api/tags already lists, records it in FOREMAN_HOME/models-variants.json, and resolve finds
it by name while profiles() and configured() never list it. A fake Ollama server and a fake `ollama` binary on PATH."""
import http.server
import json
import os
import stat
import sys
import tempfile
import threading
import unittest
from unittest import mock

import helpers  # noqa: F401  (puts plugin/lib on sys.path)
from sampo import models as m

BIN = """#!{py}
import os, sys
d = {d!r}
open(os.path.join(d, "endpoint"), "w").write(os.environ.get("OLLAMA_HOST", ""))
open(os.path.join(d, "calls"), "a").write(" ".join(sys.argv[1:]) + "\\n")
if os.path.exists(os.path.join(d, "fail")):
    sys.stderr.write("boom\\n")
    sys.exit(1)
open(os.path.join(d, sys.argv[2] + ".precision"), "w").write(sys.argv[sys.argv.index("--quantize") + 1].upper())
open(os.path.join(d, sys.argv[2] + ".made"), "w").write(open(sys.argv[sys.argv.index("-f") + 1]).read())
"""


class Fake:
    """Tags, ps and show over loopback (show answers each model's quantisation from `quants`), and the fake binary."""

    def __init__(self, quants=None, with_binary=True):
        self.dir = tempfile.mkdtemp()
        self.bin = os.path.join(self.dir, "bin")
        os.mkdir(self.bin)
        self.quants, d = dict(quants or {"q:4b": "F16"}), self.dir
        if with_binary:
            path = os.path.join(self.bin, "ollama")
            with open(path, "w") as f:
                f.write(BIN.format(py=sys.executable, d=d))
            os.chmod(path, os.stat(path).st_mode | stat.S_IXUSR)
        outer = self

        class H(http.server.BaseHTTPRequestHandler):
            def log_message(self, *a):
                pass

            def reply(self, body):
                data = json.dumps(body).encode()
                self.send_response(200)
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)

            def do_GET(self):
                if self.path == "/api/tags":
                    made = [f[:-5] for f in os.listdir(d) if f.endswith(".made")]
                    return self.reply({"models": [{"name": n} for n in list(outer.quants) + made]})
                self.reply({"models": []})

            def do_POST(self):
                body = json.loads(self.rfile.read(int(self.headers.get("Content-Length") or 0)))
                q = outer.quants.get(body.get("model"))
                if not q and os.path.isfile(os.path.join(d, body["model"] + ".precision")):
                    with open(os.path.join(d, body["model"] + ".precision")) as src:
                        q = src.read()
                self.reply({"details": {"quantization_level": q}} if q else {"details": {}})

        self.srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H)
        self.root = f"http://127.0.0.1:{self.srv.server_address[1]}"
        threading.Thread(target=self.srv.serve_forever, args=(0.02,), daemon=True).start()

    def profile(self, **kw):
        return dict({"name": "gpu", "kind": "openai", "base_url": self.root + "/v1", "model": "q:4b", "key_env": None,
                     "context": 8192, "tools": True}, **kw)

    def calls(self):
        try:
            with open(os.path.join(self.dir, "calls")) as f:
                return f.read().splitlines()
        except OSError:
            return []

    def close(self):
        self.srv.shutdown()
        self.srv.server_close()


class QuantVariant(unittest.TestCase):
    def setUp(self):
        self.home = tempfile.TemporaryDirectory()
        self.addCleanup(self.home.cleanup)
        for patch in (mock.patch.dict(os.environ, {"FOREMAN_HOME": self.home.name}), mock.patch.object(m, "LOCAL", [])):
            patch.start()
            self.addCleanup(patch.stop)
        m._tags.cache_clear()
        self.addCleanup(m._tags.cache_clear)

    def fake(self, **kw):
        f = Fake(**kw)
        self.addCleanup(f.close)
        patch = mock.patch.dict(os.environ, {"PATH": f.bin})
        patch.start()
        self.addCleanup(patch.stop)
        return f

    def test_an_f16_source_is_made_at_the_level_and_recorded(self):
        f = self.fake()
        p, note = m.quant_variant(f.profile(), "q4_K_M")
        self.assertEqual((p["name"], p["model"], p["quant"], p["variant_of"]), ("gpu-q4_k_m", "q-4b-q4_k_m", "q4_K_M", "q:4b"))
        self.assertEqual(f.calls(), ["create q-4b-q4_k_m --quantize q4_K_M -f " + f.calls()[0].split("-f ")[1]])
        self.assertIn("made", note)
        with open(os.path.join(f.dir, "q-4b-q4_k_m.made")) as fh:
            self.assertEqual(fh.read(), "FROM q:4b\n")
        with open(os.path.join(self.home.name, "models-variants.json")) as fh:
            self.assertEqual(json.load(fh)["gpu-q4_k_m"]["model"], "q-4b-q4_k_m")

    def test_create_uses_the_same_loopback_server_as_the_source_check(self):
        f = self.fake()
        with mock.patch.dict(os.environ, {"OLLAMA_HOST": "https://other.invalid"}):
            m.quant_variant(f.profile(), "q4_K_M")
        with open(os.path.join(f.dir, "endpoint")) as stream:
            self.assertEqual(stream.read(), f.root)

    def test_preexisting_name_does_not_turn_a_wrong_precision_into_a_valid_comparison(self):
        f = self.fake(quants={"q:4b": "F16", "q-4b-q4_k_m": "Q2_K"})
        with self.assertRaises(m.ModelError):
            m.quant_variant(f.profile(), "q4_K_M")
        self.assertEqual(f.calls(), [])
        self.assertFalse(m.variants())

    def test_create_success_with_wrong_result_does_not_register_the_variant(self):
        f = self.fake()
        with mock.patch.object(m, "_show_quant", side_effect=["F16", "Q2_K"]):
            with self.assertRaises(m.ModelError):
                m.quant_variant(f.profile(), "q4_K_M")
        self.assertEqual(len(f.calls()), 1)
        self.assertFalse(m.variants())

    def test_damaged_variant_catalog_is_preserved_and_no_link_is_followed(self):
        f = self.fake(quants={"q:4b": "F16", "q-4b-q4_k_m": "Q4_K_M"})
        path = os.path.join(self.home.name, "models-variants.json")
        with open(path, "w") as out:
            out.write("{")
        with self.assertRaises(m.ModelError):
            m.quant_variant(f.profile())
        with open(path) as inp:
            self.assertEqual(inp.read(), "{")
        os.rename(path, path + ".other")
        os.symlink(path + ".other", path)
        with self.assertRaises(m.ModelError):
            m.quant_variant(f.profile())
        self.assertTrue(os.path.islink(path))

    def test_a_bf16_source_is_made_too(self):
        f = self.fake(quants={"q:4b": "BF16"})
        self.assertEqual(m.quant_variant(f.profile(), "q8_0")[0]["model"], "q-4b-q8_0")

    def test_an_already_quantised_source_is_refused_and_named(self):
        f = self.fake(quants={"q:4b": "Q4_K_M"})
        with self.assertRaises(m.ModelError) as cm:
            m.quant_variant(f.profile(), "q8_0")
        self.assertIn("Q4_K_M", str(cm.exception))
        self.assertEqual(f.calls(), [])
        self.assertEqual(m.variants(), {})

    def test_a_source_with_no_stated_quantisation_is_refused(self):
        f = self.fake(quants={"q:4b": None})
        with self.assertRaises(m.ModelError):
            m.quant_variant(f.profile(), "q4_K_M")
        self.assertEqual(f.calls(), [])

    def test_a_variant_the_server_already_lists_is_reused(self):
        f = self.fake(quants={"q:4b": "F16", "q-4b-q4_k_m": "Q4_K_M"})
        p, note = m.quant_variant(f.profile(), "q4_K_M")
        self.assertEqual(p["model"], "q-4b-q4_k_m")
        self.assertIn("reusing", note)
        self.assertEqual(f.calls(), [], "nothing is created for a variant that is listed")
        self.assertIn("gpu-q4_k_m", m.variants())

    def test_a_bad_level_or_model_name_is_refused_before_anything_runs(self):
        f = self.fake()
        for bad in ("q4; rm -rf /", "fast", "", "q4"):
            with self.subTest(level=bad), self.assertRaises(m.ModelError):
                m.quant_variant(f.profile(), bad)
        with self.assertRaises(m.ModelError):
            m.quant_variant(f.profile(model="a b;c"), "q4_K_M")
        self.assertEqual(f.calls(), [])

    def test_a_failed_create_names_the_manual_command(self):
        f = self.fake()
        open(os.path.join(f.dir, "fail"), "w").close()
        with self.assertRaises(m.ModelError) as cm:
            m.quant_variant(f.profile(), "q4_K_M")
        self.assertIn("ollama create q-4b-q4_k_m --quantize q4_K_M", str(cm.exception))
        self.assertEqual(m.variants(), {}, "a failed make records nothing")

    def test_a_missing_ollama_binary_names_the_manual_command(self):
        f = self.fake(with_binary=False)
        with self.assertRaises(m.ModelError) as cm:
            m.quant_variant(f.profile(), "q4_K_M")
        self.assertIn("not on PATH", str(cm.exception))

    def test_resolve_finds_the_variant_by_name_and_listings_never_do(self):
        f = self.fake()
        m.quant_variant(f.profile(), "q4_K_M")
        got = m.resolve("gpu-q4_k_m")
        self.assertEqual((got["model"], got["base_url"]), ("q-4b-q4_k_m", f.root + "/v1"))
        self.assertNotIn("gpu-q4_k_m", [p["name"] for p in m.profiles()])
        self.assertNotIn("gpu-q4_k_m", m.configured()[1])

    def test_a_models_json_profile_of_the_same_name_wins(self):
        f = self.fake()
        m.quant_variant(f.profile(), "q4_K_M")
        with open(os.path.join(self.home.name, "models.json"), "w") as fh:
            json.dump({"profiles": {"gpu-q4_k_m": {"kind": "openai", "base_url": "http://127.0.0.1:9/v1", "model": "mine"}}}, fh)
        self.assertEqual(m.resolve("gpu-q4_k_m")["model"], "mine")


if __name__ == "__main__":
    unittest.main()
