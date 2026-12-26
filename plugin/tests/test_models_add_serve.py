"""T-3758: sampo adds a models.json profile through Sampo (purposes, card sampling, endpoint) instead of a hand edit, and
serves a GGUF with llama-server on the GPU: GGML_BACKEND_PATH set to the CUDA backend (without it the server silently
ran on CPU at 2.6 tokens/s vs 130). A missing backend or model is refused before anything starts; the server's own log
says how many layers went to the GPU. No test starts a server or reaches a live endpoint."""
import json
import os
import tempfile
import unittest
from unittest import mock

import helpers  # noqa: F401  (puts plugin/lib on sys.path)
from sampo import models as m


class AddProfile(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.home = os.path.join(self._tmp.name, "home")
        os.makedirs(self.home)
        env = mock.patch.dict(os.environ, {"FOREMAN_HOME": self.home})
        env.start()
        self.addCleanup(env.stop)

    def cfg(self):
        with open(os.path.join(self.home, "models.json"), encoding="utf-8") as f:
            return json.load(f)

    def test_words_parse_to_a_profile_with_its_card_sampling(self):
        name, d = m.profile_words(["coder3d", "base_url=http://127.0.0.1:8081/v1", "model=qwen3.5-4b-3d-coder",
                                   "purposes=3d-scenes", "temperature=0.7", "top_p=0.95", "top_k=30", "context=8192"])
        self.assertEqual(name, "coder3d")
        self.assertEqual(d["purposes"], ["3d-scenes"])
        self.assertEqual(d["body"], {"temperature": 0.7, "top_p": 0.95, "top_k": 30})
        self.assertEqual(d["context"], 8192)

    def test_add_writes_a_profile_that_loads_back_with_its_purpose(self):
        name, d = m.profile_words(["coder3d", "base_url=http://127.0.0.1:8081/v1", "model=qwen3.5-4b-3d-coder",
                                   "purposes=3d-scenes", "temperature=0.7", "top_p=0.95", "top_k=30"])
        m.add_profile(name, d)
        self.assertEqual(self.cfg()["profiles"]["coder3d"]["purposes"], ["3d-scenes"])
        _, conf = m.configured()
        self.assertEqual(conf["coder3d"]["purposes"], ["3d-scenes"])
        self.assertEqual(conf["coder3d"]["body"]["top_k"], 30)
        self.assertEqual([p["name"] for p in m.for_purpose(list(conf.values()), "3d-scenes")], ["coder3d"])

    def test_add_keeps_the_profiles_already_there(self):
        with open(os.path.join(self.home, "models.json"), "w", encoding="utf-8") as f:
            json.dump({"default": "mine", "profiles": {"mine": {"kind": "openai", "base_url": "http://h/v1",
                                                               "model": "x"}}}, f)
        m.add_profile("coder3d", m.profile_words(["coder3d", "base_url=http://127.0.0.1:8081/v1", "model=q"])[1])
        self.assertEqual(set(self.cfg()["profiles"]), {"mine", "coder3d"})
        self.assertEqual(self.cfg()["default"], "mine")

    def test_add_refuses_an_existing_name_unless_replaced(self):
        d = m.profile_words(["p", "base_url=http://127.0.0.1:8081/v1", "model=q"])[1]
        m.add_profile("p", d)
        with self.assertRaises(m.ModelError):
            m.add_profile("p", d)
        m.add_profile("p", dict(d, model="q2"), replace=True)
        self.assertEqual(self.cfg()["profiles"]["p"]["model"], "q2")

    def test_add_refuses_a_bad_field_with_the_profile_validator_message(self):
        with self.assertRaisesRegex(m.ModelError, "purposes must be a non-empty list"):
            m.add_profile("p", m.profile_words(["p", "base_url=http://h/v1", "model=q", "purposes="])[1])
        self.assertFalse(os.path.exists(os.path.join(self.home, "models.json")))

    def test_unknown_word_is_refused(self):
        with self.assertRaises(m.ModelError):
            m.profile_words(["p", "base_url=http://h/v1", "model=q", "tempature=0.7"])

    def test_add_holds_a_lock_over_the_read_and_the_replace(self):
        from sampo import core, modelup
        d = m.profile_words(["p", "base_url=http://127.0.0.1:8081/v1", "model=q"])[1]
        def locked(fn):
            def observe(*args, **kw):
                with self.assertRaises(core.LockTimeout), modelup.config_lock():
                    pass
                return fn(*args, **kw)
            return observe
        with mock.patch.object(m, "_settings", side_effect=locked(m._settings)) as read, \
                mock.patch.object(core, "write_atomic", side_effect=locked(core.write_atomic)) as write:
            m.add_profile("p", d)
        read.assert_called_once()
        write.assert_called_once()
        self.assertEqual(os.stat(os.path.join(self.home, "models.json")).st_mode & 0o777, 0o600)

    def test_operator_settings_and_other_profiles_survive_concurrent_writers(self):
        import concurrent.futures
        from sampo import modelup
        d = {"base_url": "http://127.0.0.1:8081/v1", "model": "q"}
        with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
            jobs = [pool.submit(m.add_profile, name, d) for name in ("one", "two")]
            jobs.append(pool.submit(modelup.set_pin, "mine"))
            for job in jobs:
                job.result(timeout=10)
        self.assertEqual(self.cfg(), {"pin": "mine", "profiles": {"one": d, "two": d}})

    def test_add_refuses_links_and_invalid_existing_settings(self):
        target = os.path.join(self.home, "target")
        path = os.path.join(self.home, "models.json")
        with open(target, "w") as f:
            f.write("{}")
        os.symlink(target, path)
        with self.assertRaises(m.ModelError):
            m.add_profile("p", {"model": "q", "base_url": "http://127.0.0.1/v1"})
        self.assertTrue(os.path.islink(path))
        self.assertEqual(self.cfg(), {})
        os.unlink(path)
        with open(path, "w") as f:
            f.write("{")
        with self.assertRaises(m.ModelError):
            m.add_profile("p", {"model": "q", "base_url": "http://127.0.0.1/v1"})
        with open(path) as f:
            self.assertEqual(f.read(), "{")

    def test_add_cannot_create_remote_keyed_or_priced_routes(self):
        for changes in ({"base_url": "https://remote.example/v1"}, {"base_url": "http://user:pass@127.0.0.1/v1"},
                        {"base_url": "http://127.0.0.1/v1?key=secret"}, {"key_env": "API_KEY"},
                        {"price": {"in": 2}}, {"model": "q:cloud"}, {"kind": "cli"}, {"model": ""}):
            with self.subTest(changes=changes), self.assertRaises(m.ModelError):
                m.add_profile("p", {"model": "q", "base_url": "http://127.0.0.1/v1", **changes})
        self.assertFalse(os.path.exists(os.path.join(self.home, "models.json")))

    def test_add_refuses_a_changed_settings_location(self):
        other = os.path.join(self._tmp.name, "other.json")
        with mock.patch.object(m, "_settings", return_value=(other, {})), self.assertRaises(m.ModelError):
            m.add_profile("p", {"model": "q", "base_url": "http://127.0.0.1/v1"})
        self.assertFalse(os.path.exists(other))
        self.assertFalse(os.path.exists(os.path.join(self.home, "models.json")))

    def test_replace_preserves_exclusions_and_sampling_fields(self):
        d = {"model": "q", "base_url": "http://127.0.0.1/v1", "avoid": ["code"], "body": {"top_k": 30}}
        m.add_profile("p", d)
        m.add_profile("p", {"model": "q2", "body": {"temperature": 0.7}}, replace=True)
        self.assertEqual(self.cfg()["profiles"]["p"],
                         {**d, "model": "q2", "body": {"top_k": 30, "temperature": 0.7}})

    def test_non_finite_sampling_is_refused(self):
        for bad in ("temperature=nan", "top_p=inf"):
            with self.assertRaisesRegex(m.ModelError, "finite"):
                m.profile_words(["p", "base_url=http://h/v1", "model=q", bad])

    def test_profiles_that_are_not_an_object_are_refused_not_a_traceback(self):
        with open(os.path.join(self.home, "models.json"), "w", encoding="utf-8") as f:
            json.dump({"profiles": []}, f)
        with self.assertRaisesRegex(m.ModelError, "profiles must be an object"):
            m.add_profile("p", m.profile_words(["p", "base_url=http://h/v1", "model=q"])[1])


class Serve(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.gguf = os.path.join(self._tmp.name, "coder.gguf")
        self.server = os.path.join(self._tmp.name, "llama-server")
        self.backend = os.path.join(self._tmp.name, "libggml-cuda.so")
        for p in (self.gguf, self.server, self.backend):
            open(p, "w").close()
        with open(self.gguf, "wb") as f:
            f.write(b"GGUF")
        os.chmod(self.server, 0o755)  # a real llama-server is executable; serve_check refuses one that isn't

    def test_env_points_the_server_at_the_cuda_backend(self):
        env = m.serve_env(backend=self.backend, base={"PATH": "/bin"})
        self.assertEqual(env["GGML_BACKEND_PATH"], self.backend)
        self.assertEqual(env["PATH"], "/bin")

    def test_argv_offloads_every_layer_and_binds_loopback(self):
        argv = m.serve_argv(self.gguf, 8081, server=self.server, parallel=2)
        self.assertEqual(argv[0], self.server)
        self.assertEqual(argv[argv.index("-m") + 1], self.gguf)
        self.assertEqual(argv[argv.index("--port") + 1], "8081")
        self.assertEqual(argv[argv.index("--host") + 1], "127.0.0.1")
        self.assertEqual(argv[argv.index("-ngl") + 1], "999")
        self.assertEqual(argv[argv.index("--parallel") + 1], "2")

    def test_check_refuses_a_missing_cuda_backend(self):
        with self.assertRaisesRegex(m.ModelError, "GGML_BACKEND_PATH"):
            m.serve_check(self.gguf, server=self.server, backend=os.path.join(self._tmp.name, "nope.so"))

    def test_check_refuses_a_missing_model_or_server(self):
        with self.assertRaisesRegex(m.ModelError, "no such model"):
            m.serve_check(os.path.join(self._tmp.name, "nope.gguf"), server=self.server, backend=self.backend)
        with self.assertRaisesRegex(m.ModelError, "no llama-server"):
            m.serve_check(self.gguf, server=os.path.join(self._tmp.name, "nope"), backend=self.backend)

    def test_check_passes_with_all_three_present(self):
        m.serve_check(self.gguf, server=self.server, backend=self.backend)

    def test_log_says_how_many_layers_went_to_the_gpu(self):
        log = ("load_tensors: offloaded 37/37 layers to GPU\n"
               "load_tensors:        CUDA0 model buffer size = 2400.00 MiB\n")
        self.assertEqual(m.gpu_offload(log), (37, 37))
        self.assertEqual(m.gpu_offload("load_tensors: offloaded 0/37 layers to GPU\n"), (0, 37))
        self.assertIsNone(m.gpu_offload("no offload line yet\n"))


    def test_serve_env_drops_endpoint_overrides_and_credentials(self):
        env = m.serve_env(base={"CUDA_VISIBLE_DEVICES": "0", "LLAMA_ARG_HOST": "0.0.0.0",
                                "HTTPS_PROXY": "http://unused.invalid", "API_KEY": "fixture"})
        self.assertEqual(env, {"CUDA_VISIBLE_DEVICES": "0", "GGML_BACKEND_PATH": m.GPU_BACKEND})

    def test_options_are_bounded_before_start(self):
        for bad in ({"port": 65536}, {"port": 0}, {"parallel": 0}, {"parallel": 99}, {"ctx": 1},
                    {"ctx": 200000000}, {"ctx": 512, "parallel": 2}):
            with self.subTest(bad=bad), self.assertRaises(m.ModelError):
                m.serve_argv(self.gguf, **{"port": 8081, **bad})

    def test_require_real_gguf_magic(self):
        with open(self.gguf, "w") as f:
            f.write("wrong")
        with self.assertRaisesRegex(m.ModelError, "GGUF"):
            m.serve_check(self.gguf, server=self.server, backend=self.backend)


class Foreground(unittest.TestCase):
    """Synthetic Popen, hardware readings and launch policy. No models, network, external processes or devices."""
    def setUp(self):
        from sampo import core, live
        self.dir = self.enterContext(tempfile.TemporaryDirectory())
        self.enterContext(mock.patch.dict(os.environ, FOREMAN_HOME=self.dir))
        self.gguf = os.path.join(self.dir, "q.gguf")
        with open(self.gguf, "wb") as f:
            f.write(b"GGUF")
        def patch(module, name, result=None):
            return self.enterContext(mock.patch.object(module, name, return_value=result))
        self.gpu = patch(live, "gpu", {"util_pct": 1, "used_mb": 400, "total_mb": 16384})
        self.ram = patch(core, "_mem_available_mb", 16000)
        patch(core, "_mem_floor_default", 6144)
        self.strain = patch(core, "host_strain")
        patch(core, "launch_target")
        self.paused = patch(core, "launch_paused", False)
        self.off = patch(m, "local_off", False)
        patch(m, "serve_check")
        self.take = patch(m, "_gpu_take", ("slot", False))
        self.give = patch(m, "_gpu_give")
        self.proc = mock.Mock(pid=123)
        self.proc.poll.return_value = None
        self.popen = patch(m.subprocess, "Popen", self.proc)
        self.read = patch(m, "_server_chunk", b"")
        self.report = mock.Mock()

    def start(self):
        return m.serve_start(self.gguf, 8081, parallel=2, announce=self.report)

    def test_off_pause_local_only_and_unattended_refuse_before_the_gpu(self):
        for flag in (self.off, self.paused):
            flag.return_value = True
            with self.assertRaises(m.ModelError):
                self.start()
            flag.return_value = False
        for option in ("FOREMAN_UNATTENDED", "FOREMAN_WORKER_OF", "SAMPO_LOCAL_ONLY"):
            with mock.patch.dict(os.environ, {option: "1"}), self.assertRaises(m.ModelError):
                self.start()
        self.take.assert_not_called()
        self.popen.assert_not_called()

    def test_no_parallel_start_when_another_operator_owns_the_server(self):
        from sampo import core
        with core.lock(os.path.join(m.state_dir(), "models", "server")), self.assertRaises(core.LockTimeout):
            self.start()
        self.take.assert_not_called()
        self.popen.assert_not_called()

    def test_contention_and_unknown_or_insufficient_resources_refuse(self):
        self.take.side_effect = m.ModelError("GPU busy")
        with self.assertRaisesRegex(m.ModelError, "GPU busy"):
            self.start()
        self.give.assert_not_called()
        self.take.side_effect = None
        for field, value in ((self.strain, "load"), (self.ram, 50), (self.gpu, None),
                             (self.gpu, {"util_pct": 1, "used_mb": 15800, "total_mb": 16384}),
                             (self.gpu, {"util_pct": 95, "used_mb": 0, "total_mb": 16384})):
            old, field.return_value = field.return_value, value
            with self.assertRaises(m.ModelError):
                self.start()
            field.return_value = old
        self.assertEqual(self.give.call_count, 5)
        self.popen.assert_not_called()

    def test_a_stale_log_or_no_offload_or_partial_offload_never_reports_success(self):
        with open(os.path.join(self.dir, "llama-server-8081.log"), "w") as f:
            f.write("offloaded 33/33 layers to GPU\n")
        for line in (b"", b"offloaded 0/33 layers to GPU", b"offloaded 32/33 layers to GPU"):
            self.read.side_effect = [line + b"\nserver is listening on http://127.0.0.1:8081\n", b""]
            with self.assertRaises(m.ModelError):
                self.start()
        self.assertEqual(self.give.call_count, 3)
        self.assertEqual(self.proc.terminate.call_count, 3)
        self.report.assert_not_called()

    def test_startup_deadline_terminates_and_reaps_the_own_child(self):
        self.proc.wait.side_effect = [m.subprocess.TimeoutExpired("fixture", 5), 0]
        with mock.patch.object(m.time, "monotonic", side_effect=[0, 91]), self.assertRaisesRegex(m.ModelError, "90"):
            m._serve_foreground([], 8081, None, self.report)
        self.proc.terminate.assert_called_once()
        self.proc.kill.assert_called_once()
        self.assertEqual(self.proc.wait.call_count, 2)
        self.report.assert_not_called()

    def test_early_exit_and_exec_failure_both_release_the_startup_turn(self):
        self.proc.poll.return_value = 1
        with self.assertRaises(m.ModelError):
            self.start()
        self.popen.side_effect = OSError("missing")
        with self.assertRaises(OSError):
            self.start()
        self.assertEqual(self.give.call_count, 2)
        self.report.assert_not_called()

    def test_full_offload_and_matching_loopback_report_then_local_off_stops_the_child(self):
        self.read.side_effect = [b"load_tensors: offloaded 33/", b"33 layers to GPU\n",
                                 b"server is listening on http://127.0.0.1:8081", b"0\n",
                                 b"server is listening on http://127.0.0.1:8081\n"]
        def stop(pid, layers):
            self.give.assert_called_once()
            self.off.return_value = True
        self.report.side_effect = stop
        with self.assertRaisesRegex(m.ModelError, "off"):
            self.start()
        self.assertEqual(self.read.call_count, 5)
        self.assertTrue(self.take.call_args.kwargs["exclusive"])
        self.give.assert_called_once()
        self.report.assert_called_once_with(self.proc.pid, (33, 33))
        self.proc.terminate.assert_called_once()
        self.proc.wait.assert_called_once()
        self.assertEqual(self.popen.call_args.kwargs["env"]["GGML_BACKEND_PATH"], m.GPU_BACKEND)


class Verbs(unittest.TestCase):
    """The sampo code models add|serve verbs over the helpers: the words in, the models.json written or refused."""
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.home = os.path.join(self._tmp.name, "home")
        os.makedirs(self.home)
        env = mock.patch.dict(os.environ, {"FOREMAN_HOME": self.home})
        env.start()
        self.addCleanup(env.stop)
        from sampo import cli, smith
        self.cli, self.smith = cli, smith
        out = mock.patch.object(cli, "out")
        self.out = out.start()
        self.addCleanup(out.stop)

    def test_add_verb_writes_the_profile_and_reports_it(self):
        self.assertEqual(self.smith._models_add(mock.Mock(json=False), self.cli,
                                                ["coder3d", "base_url=http://127.0.0.1:8081/v1", "model=q",
                                                 "purposes=3d-scenes"]), 0)
        with open(os.path.join(self.home, "models.json"), encoding="utf-8") as f:
            self.assertEqual(json.load(f)["profiles"]["coder3d"]["purposes"], ["3d-scenes"])
        self.assertEqual(self.out.call_args[0][1]["name"], "coder3d")

    def test_add_verb_refuses_an_unknown_word_as_a_usage_error(self):
        with self.assertRaises(self.cli.UsageError):
            self.smith._models_add(mock.Mock(json=False), self.cli,
                                   ["p", "base_url=http://h/v1", "model=q", "tempature=0.7"])
        self.assertFalse(os.path.exists(os.path.join(self.home, "models.json")))

    def test_cli_dispatch_adds_offline_without_enabling_or_resolving_a_model(self):
        from types import SimpleNamespace
        with open(m.local_flag(), "w") as f:
            f.write("off")
        args = SimpleNamespace(request=["models", "add", "mine", "model=q", "base_url=http://127.0.0.1:8081/v1"],
                               resume=None, json=True)
        with mock.patch.object(self.smith.signal, "signal"), mock.patch.object(m, "resolve") as resolve:
            self.assertEqual(self.smith.cmd_code(args), 0)
        resolve.assert_not_called()
        self.assertTrue(os.path.exists(m.local_flag()))
        self.assertEqual(self.out.call_args[0][1]["name"], "mine")

    def test_serve_verb_refuses_an_unknown_option_or_a_bare_word(self):
        for words in ([os.path.join(self.home, "x.gguf"), "prot=8082"], [os.path.join(self.home, "x.gguf"), "port"]):
            with self.assertRaisesRegex(self.cli.UsageError, "key=value"):
                self.smith._models_serve(mock.Mock(json=False), self.cli, words)

    def test_serve_verb_refuses_a_missing_model_before_starting_anything(self):
        with mock.patch("sampo.models.subprocess.Popen") as popen:
            with self.assertRaisesRegex(self.cli.UsageError, "no such model"):
                self.smith._models_serve(mock.Mock(json=False), self.cli, [os.path.join(self.home, "nope.gguf")])
        popen.assert_not_called()

    def test_serve_dispatch_passes_explicit_options_and_rejects_dry_plans(self):
        from types import SimpleNamespace
        args = SimpleNamespace(request=["models", "serve", "file.gguf", "port=8082", "parallel=2", "ctx=4096"],
                               resume=None, json=True)
        with mock.patch.object(self.smith.signal, "signal"), mock.patch.object(m, "serve_start") as run:
            self.assertEqual(self.smith.cmd_code(args), 0)
            self.assertEqual(run.call_args.args, (os.path.abspath("file.gguf"), 8082))
            self.assertEqual(run.call_args.kwargs["parallel"], 2)
            self.assertEqual(run.call_args.kwargs["ctx"], 4096)
            for option in ({"dry_plan": True}, {"ask": True}, {"task": "T-1"}, {"resume": ""}):
                with mock.patch.dict(vars(args), option), self.assertRaises(self.cli.UsageError):
                    self.smith.cmd_code(args)
            run.assert_called_once()


if __name__ == "__main__":
    unittest.main()
