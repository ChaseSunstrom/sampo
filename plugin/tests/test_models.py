"""T-1211: fmmodels, the stdlib model client for fm code. Every request goes to an in-process fake server; no test
reaches the real network."""
import http.server
import io
import json
import os
import socket
import tempfile
import threading
import time
import types
import unittest
import unittest.mock
import urllib.error

import helpers  # noqa: F401  (puts plugin/lib on sys.path)
from sampo import models as m
from sampo import modelup as mu

KEYS = ("ANTHROPIC_API_KEY", "OPENAI_API_KEY", "OPENROUTER_API_KEY", "GROQ_API_KEY", "GEMINI_API_KEY", "FM_TEST_KEY",
        "TYPESAFE_BASE_URL", "TYPESAFE_API_KEY", "TYPESAFE_MODEL", "LLM_API_KEY",  # T-2494: the user's env never leaks in
        "FOREMAN_NO_LOCAL_MODELS")  # T-3229: run.py hides local models; these tests stand in their own fakes
SECRET = "sk-test-SECRET-123"


class Fake:
    """A one-port HTTP server answering from a script: each request pops (status, body, headers); the last one repeats.
    Records (method, path, headers, json body) of every request."""

    def __init__(self, script):
        self.script, self.seen = list(script), []
        fake = self

        class H(http.server.BaseHTTPRequestHandler):
            def log_message(self, *a):
                pass

            def _answer(self):
                n = int(self.headers.get("Content-Length") or 0)
                raw = self.rfile.read(n) if n else b""
                fake.seen.append((self.command, self.path, dict(self.headers), json.loads(raw) if raw else None))
                status, body, hdrs = fake.script.pop(0) if len(fake.script) > 1 else fake.script[0]
                data = (body if isinstance(body, str) else json.dumps(body)).encode()
                self.send_response(status)
                for k, v in (hdrs or {}).items():
                    self.send_header(k, v)
                if "Content-Length" not in (hdrs or {}):  # a script may lie about it (a truncated reply)
                    self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)

            do_GET = do_POST = _answer

        self.srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H)
        self.url = f"http://127.0.0.1:{self.srv.server_address[1]}/v1"
        threading.Thread(target=self.srv.serve_forever, args=(0.02,), daemon=True).start()

    def close(self):
        self.srv.shutdown()
        self.srv.server_close()


def oa_reply(text="hi", tool_calls=None, finish="stop"):
    msg = {"role": "assistant", "content": text}
    if tool_calls:
        msg["tool_calls"] = tool_calls
    return {"choices": [{"message": msg, "finish_reason": finish}],
            "usage": {"prompt_tokens": 7, "completion_tokens": 3}}


class Base(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self._env = {k: os.environ.get(k) for k in KEYS + ("FOREMAN_HOME", "SAMPO_SECRETS")}
        for k in KEYS:
            os.environ.pop(k, None)
        os.environ["FOREMAN_HOME"] = self._tmp.name
        os.environ["SAMPO_SECRETS"] = os.path.join(self._tmp.name, "secrets.env")  # T-3036: never the user's file
        self.slept = []
        self._sleep, m._sleep = m._sleep, self.slept.append
        self._local, m.LOCAL = m.LOCAL, []
        m._tags.cache_clear()  # T-3598: kept a minute per server URL, and a closed fake's port may come back
        m._probe.cache_clear()
        m.LAN_VERDICT.clear()  # T-8995: a down verdict left by one test must not fail a later one whose fake reuses the port
        self.fakes = []

    def tearDown(self):
        m._sleep, m.LOCAL = self._sleep, self._local
        for f in self.fakes:
            f.close()
        for k, v in self._env.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
        self._tmp.cleanup()

    def fake(self, *script):
        f = Fake(script)
        self.fakes.append(f)
        return f

    def profile(self, fake, kind="openai", key=True):
        if key:
            os.environ["FM_TEST_KEY"] = SECRET
        # slots: a width, so the slot probe (T-4251, 7768afbf08) sends no stream of its own ahead of the call under test
        return {"name": "t", "kind": kind, "base_url": fake.url, "model": "m1", "slots": 1,
                "key_env": "FM_TEST_KEY" if key else None, "context": 8192, "tools": True}


TOOL = {"type": "function", "function": {"name": "read", "description": "read a file",
                                         "parameters": {"type": "object", "properties": {"path": {"type": "string"}}}}}


class PilotProfiles(Base):
    """T-14496, T-14497. Only an explicit, free loopback profile can see pilot evidence."""

    url = "http://127.0.0.1:8080/v1"

    def setUp(self):
        env = unittest.mock.patch.dict(os.environ, SAMPO_UNMETERED_MODEL_URL=self.url)
        env.start()
        self.addCleanup(env.stop)
        super().setUp()

    def select(self, role, **changes):
        profile = dict({"base_url": self.url, "model": "small", "slots": 1}, **changes)  # a width: no slot probe (T-4251)
        with open(os.path.join(self._tmp.name, "models.json"), "w") as f:
            json.dump({"roles": {role: "picked"}, "profiles": {"picked": profile}}, f)
        return m.pilot_profile(role)

    def reply(self, profile, role):
        return m.planner_reply(profile, [{"role": "user", "content": "test"}], feature=role, role=role,
                               project="sample", tasks=["T-1"], cap=256, timeout=10, estimate=0.5)

    def test_omitted_roles_keep_the_default_and_bad_ones_never_discover_a_fallback(self):
        for role in ("judge", "fix"):
            self.assertIsNone(m.pilot_profile(role))
        with open(os.path.join(self._tmp.name, "models.json"), "w") as f:
            json.dump({"roles": {"fix": "absent", "judge": ""}}, f)
        for role in ("judge", "fix"):
            with self.assertRaises(m.ModelError):
                m.pilot_profile(role)

    def test_both_roles_require_explicitly_free_numeric_loopback_and_the_right_job(self):
        for role, job in (("fix", "code"), ("judge", "structured")):
            self.assertEqual(self.select(role, purposes=[job])["name"], "picked")
            for url in ("http://localhost:8080/v1", "http://0.0.0.0:8080/v1", "http://192.0.2.1:8080/v1"):
                with self.subTest(url=url), unittest.mock.patch.dict(os.environ, SAMPO_UNMETERED_MODEL_URL=url), \
                        self.assertRaises(m.ModelError):
                    self.select(role, base_url=url)
            for change in ({"kind": "cli"}, {"key_env": "FM_TEST_KEY"}, {"model": "small:cloud"},
                           {"price": {"in": 1}}, {"cli_fallback": True}, {"body": {"tools": [TOOL]}},
                           {"avoid": [job]}, {"purposes": ["text"]}, {"base_url": self.url + "/other"}):
                with self.subTest(change=change), self.assertRaises(m.ModelError):
                    self.select(role, **change)
            with unittest.mock.patch.object(m, "local_off", return_value=True), self.assertRaises(m.ModelError):
                self.select(role)

    def test_recheck_before_send_and_account_once_with_the_pinned_transport(self):
        from sampo import budget
        def post(*args):
            self.assertTrue(m.local_only())
            self.assertTrue(m._SINGLE_ATTEMPT.get())
            self.assertNotIn("tools", args[2])
            return oa_reply()
        before = m.local_only()
        for role, job in (("fix", "code"), ("judge", "structured")):
            profile = self.select(role, purposes=[job])
            with unittest.mock.patch.object(m, "_own_post", side_effect=post) as wire, \
                    unittest.mock.patch.object(budget, "record") as book:
                with unittest.mock.patch.dict(os.environ, SAMPO_UNMETERED_MODEL_URL=""), self.assertRaises(m.ModelError):
                    self.reply(profile, role)
                book.assert_not_called()
                wire.assert_not_called()
                self.assertEqual(self.reply(profile, role)["text"], "hi")
                wire.assert_called_once()
                book.assert_called_once()
                self.assertEqual(book.call_args.args, (role, 0.0))
                self.assertEqual(book.call_args.kwargs["tokens"], 10)
                self.assertEqual(book.call_args.kwargs["child"]["task"], "T-1")
                self.assertEqual(m.local_only(), before)

    def test_a_changed_selection_or_incomplete_reply_cannot_be_used(self):
        from sampo import budget
        profile = self.select("fix")
        with unittest.mock.patch.object(m, "complete") as call, unittest.mock.patch.object(budget, "record") as book:
            self.select("fix", model="changed")
            with self.assertRaises(m.ModelError):
                self.reply(profile, "fix")
            call.assert_not_called()
            book.assert_not_called()
            self.select("fix")
            for reply in ({"stop": "blocked"}, {"stop": "length"}, {"tool_calls": ["proposed"]}):
                call.return_value = dict(reply, text="partial")
                with self.assertRaises(m.ModelError):
                    self.reply(profile, "fix")
            self.assertEqual((call.call_count, book.call_count), (3, 3))

    def test_transport_failure_resets_local_scope_and_counts_the_attempt(self):
        from sampo import budget
        profile = self.select("judge")
        before = m.local_only()
        with unittest.mock.patch.object(m, "_own_post", side_effect=TimeoutError) as wire, \
                unittest.mock.patch.object(budget, "record") as book, self.assertRaises(TimeoutError):
            self.reply(profile, "judge")
        wire.assert_called_once()
        book.assert_called_once()
        self.assertEqual(book.call_args.args, ("judge", 0.0))
        self.assertEqual(m.local_only(), before)
        self.assertFalse(m._SINGLE_ATTEMPT.get())


class OpenAIShape(Base):
    def test_smith_preserves_the_job_through_schema_and_thinking_extras(self):
        from sampo import smith
        run = types.SimpleNamespace(reason=None, capped=lambda p: p, log=lambda **kw: None, failed_cost=lambda *a: None)
        messages = [{"role": "user", "content": "do it"}]
        for job, kw in (("agent", {}), ("tools", {"tools": [TOOL]}),
                        ("structured", {"schema": {"type": "object"}}),
                        ("reasoning", {"decides": True, "think_budget": 48})):
            with self.subTest(job=job):
                fake = self.fake((200, oa_reply(), None))
                prof = self.profile(fake, key=False)
                with self.assertRaises(m.ModelError):
                    smith.complete_retrying(run, dict(prof, avoid=[job]), messages, max_tokens=200, **kw)
                self.assertFalse(fake.seen)
                result = smith.complete_retrying(run, dict(prof, avoid=["text"]), messages, max_tokens=200, **kw)
                self.assertEqual(result["text"], "hi")
                self.assertEqual(len(fake.seen), 1)

    def test_plan_route_refuses_before_billing_and_allows_unrelated_avoid(self):
        from sampo import budget
        for feature, job in (("run-plan", "reasoning"), ("workset", "structured")):
            with self.subTest(feature=feature), unittest.mock.patch.object(budget, "check"), \
                    unittest.mock.patch.object(budget, "record") as record:
                fake = self.fake((200, oa_reply(), None))
                prof = self.profile(fake, key=False)
                def call(avoid):
                    return m.planner_reply(dict(prof, avoid=[avoid]), [{"role": "user", "content": "select files"}],
                                           feature=feature, role="planner", project="sample", tasks=["T-1"],
                                           cap=256, timeout=5, estimate=0.02)
                with self.assertRaises(m.ModelError):
                    call(job)
                self.assertFalse(fake.seen)
                record.assert_not_called()
                self.assertEqual(call("tools")["text"], "hi")
                record.assert_called_once()
                self.assertEqual(len(fake.seen), 1)

    def test_direct_planner_cannot_multiply_task_attempts_in_transport(self):
        from sampo import budget
        messages = [{"role": "user", "content": "select files"}]
        with unittest.mock.patch.object(budget, "check"), unittest.mock.patch.object(budget, "record") as record:
            for status in (503, 429):
                with self.subTest(status=status):
                    fake = self.fake((status, "busy", {"Retry-After": "1"}))
                    profile = self.profile(fake, key=False)
                    with self.assertRaises(m.ModelError) as err:
                        m.planner_reply(profile, messages, feature="run-plan", role="planner", project="sample",
                                        tasks=["T-1"], cap=256, timeout=5, estimate=0.02)
                    self.assertEqual(err.exception.status, status)
                    self.assertEqual(len(fake.seen), 1)
                    self.assertFalse(self.slept)
            self.assertEqual(record.call_count, 2)
            # The next ordinary request in this same thread still retries as usual.
            normal = self.fake((503, "busy", None), (200, oa_reply(), None))
            self.assertEqual(m.complete(self.profile(normal, key=False), messages)["text"], "hi")
            self.assertEqual(len(normal.seen), 2)

    def test_plain_text(self):
        f = self.fake((200, oa_reply("hello"), None))
        r = m.complete(self.profile(f), [{"role": "user", "content": "hi"}], max_tokens=50)
        self.assertEqual(r["text"], "hello")
        self.assertEqual(r["tool_calls"], [])
        self.assertEqual(r["usage"], {"in": 7, "out": 3})
        self.assertEqual(r["stop"], "end")
        method, path, hdrs, body = f.seen[0]
        self.assertEqual((method, path), ("POST", "/v1/chat/completions"))
        self.assertEqual(hdrs["Authorization"], f"Bearer {SECRET}")
        self.assertEqual(body["model"], "m1")
        self.assertEqual(body["max_tokens"], 50)
        self.assertNotIn("tools", body)

    def test_native_tool_call(self):
        call = {"id": "c1", "type": "function", "function": {"name": "read", "arguments": '{"path": "a.py"}'}}
        f = self.fake((200, oa_reply(None, [call], "tool_calls"), None))
        r = m.complete(self.profile(f), [{"role": "user", "content": "read a.py"}], tools=[TOOL])
        self.assertEqual(r["tool_calls"], [{"id": "c1", "name": "read", "args": {"path": "a.py"}}])
        self.assertEqual(r["text"], "")
        self.assertEqual(r["stop"], "tool_calls")
        self.assertEqual(f.seen[0][3]["tools"], [TOOL])

    def test_a_flat_tool_call_keeps_its_arguments_dict_or_json_string(self):  # T-13902: {id, name, arguments} lost them
        flat = {"id": "c1", "name": "write", "arguments": {"path": "a.py", "text": "x"}}
        text = {"id": "c2", "name": "read", "arguments": '{"path": "b.py"}'}
        history = m.to_openai([{"role": "assistant", "content": None, "tool_calls": [flat, text]}])
        calls = history[0]["tool_calls"]
        self.assertEqual(json.loads(calls[0]["function"]["arguments"]), {"path": "a.py", "text": "x"})
        self.assertEqual(json.loads(calls[1]["function"]["arguments"]), {"path": "b.py"})
        self.assertEqual(m._call_parts({"id": "c3", "name": "read", "args": {"path": "c"}})[2], {"path": "c"})

    def test_stop_vocabulary(self):
        call = {"type": "function", "function": {"name": "read", "arguments": "{}"}}
        f = self.fake((200, oa_reply("x", finish="length"), None), (200, oa_reply(None, [call, call], "stop"), None))
        p = self.profile(f)
        self.assertEqual(m.complete(p, [{"role": "user", "content": "hi"}])["stop"], "length")
        r = m.complete(p, [{"role": "user", "content": "hi"}])
        self.assertEqual(r["stop"], "tool_calls")  # a local server that says "stop" beside its tool calls
        ids = [c["id"] for c in r["tool_calls"]]
        self.assertTrue(all(i and i.startswith("call_") for i in ids))
        self.assertEqual(len(set(ids)), 2)

    def test_key_with_control_characters_is_refused_unechoed(self):
        f = self.fake((200, oa_reply(), None))
        p = self.profile(f)
        os.environ["FM_TEST_KEY"] = "sk-abc\r\nX-Evil: 1"
        with self.assertRaises(m.ModelError) as cm:
            m.complete(p, [{"role": "user", "content": "hi"}])
        self.assertNotIn("sk-abc", str(cm.exception))
        self.assertNotIn("sk-abc", repr(cm.exception.__context__ or ""))
        self.assertEqual(f.seen, [])

    def test_key_http_client_cannot_encode_is_a_scrubbed_model_error(self):
        f = self.fake((200, oa_reply(), None))
        p = self.profile(f)
        os.environ["FM_TEST_KEY"] = "sk-€SECRETPART"
        with self.assertRaises(m.ModelError) as cm:
            m.complete(p, [{"role": "user", "content": "hi"}])
        self.assertNotIn("SECRETPART", str(cm.exception))
        self.assertTrue(cm.exception.__suppress_context__)

    def test_key_whitespace_is_stripped(self):
        f = self.fake((200, oa_reply(), None))
        p = self.profile(f)
        os.environ["FM_TEST_KEY"] = f"  {SECRET}\n"
        m.complete(p, [{"role": "user", "content": "hi"}])
        self.assertEqual(f.seen[0][2]["Authorization"], f"Bearer {SECRET}")

    def test_truncated_reply_is_a_model_error(self):
        f = self.fake((200, '{"choices": [', {"Content-Length": "500"}))
        with self.assertRaises(m.ModelError):
            m.complete(self.profile(f), [{"role": "user", "content": "hi"}])

    def test_deeply_nested_reply_is_a_model_error(self):
        f = self.fake((200, "[" * 200000, None))
        with self.assertRaises(m.ModelError):
            m.complete(self.profile(f), [{"role": "user", "content": "hi"}])

    def test_fields_of_the_wrong_type_read_as_missing(self):
        f = self.fake((200, {"choices": [{"message": {"content": "x"}}], "usage": [1]}, None),
                      (200, {"content": "oops", "usage": 5, "stop_reason": "end_turn"}, None))
        self.assertEqual(m.complete(self.profile(f), [{"role": "user", "content": "hi"}])["usage"], {"in": 0, "out": 0})
        r = m.complete(self.profile(f, "anthropic"), [{"role": "user", "content": "hi"}])
        self.assertEqual((r["text"], r["usage"]), ("", {"in": 0, "out": 0}))

    def test_reply_that_is_not_an_object_is_a_model_error(self):
        f = self.fake((200, [1, 2], None))
        for kind in ("openai", "anthropic"):
            with self.assertRaises(m.ModelError):
                m.complete(self.profile(f, kind), [{"role": "user", "content": "hi"}])

    def test_no_choices_error_is_scrubbed(self):
        f = self.fake((200, {"echo": SECRET}, None))
        with self.assertRaises(m.ModelError) as cm:
            m.complete(self.profile(f), [{"role": "user", "content": "hi"}])
        self.assertNotIn(SECRET, str(cm.exception))

    def test_key_never_goes_over_plain_http_to_a_remote_host(self):
        os.environ["FM_TEST_KEY"] = SECRET
        p = {"name": "x", "kind": "openai", "base_url": "http://example.invalid/v1", "model": "m",
             "key_env": "FM_TEST_KEY"}
        with self.assertRaises(m.ModelError) as cm:
            m.complete(p, [{"role": "user", "content": "hi"}])
        self.assertIn("https", str(cm.exception))
        f = self.fake((200, oa_reply(), None))
        m.complete(dict(p, base_url=f.url.replace("127.0.0.1", "localhost")), [{"role": "user", "content": "hi"}])

    def test_userinfo_in_base_url_is_refused_unechoed(self):
        f = self.fake((200, oa_reply(), None))
        p = dict(self.profile(f, key=False), base_url=f.url.replace("http://", "http://bob:hunter2@"))
        with self.assertRaises(m.ModelError) as cm:
            m.complete(p, [{"role": "user", "content": "hi"}])
        self.assertNotIn("hunter2", str(cm.exception))
        self.assertEqual(f.seen, [])

    def test_complete_s_own_tool_calls_go_back_in_wire_shape(self):
        f = self.fake((200, oa_reply("done"), None))
        msgs = [{"role": "user", "content": "x"},
                {"role": "assistant", "content": None, "tool_calls": [{"id": "c1", "name": "read", "args": {"p": 1}}]},
                {"role": "tool", "tool_call_id": "c1", "content": "data"}]
        m.complete(self.profile(f), msgs)
        sent = f.seen[0][3]["messages"][1]["tool_calls"][0]
        self.assertEqual(sent["function"]["name"], "read")
        self.assertEqual(json.loads(sent["function"]["arguments"]), {"p": 1})
        self.assertEqual(sent["type"], "function")

    def test_429_then_success_honours_retry_after(self):
        f = self.fake((429, {"error": "slow down"}, {"Retry-After": "3"}), (200, oa_reply("ok"), None))
        r = m.complete(self.profile(f), [{"role": "user", "content": "hi"}])
        self.assertEqual(r["text"], "ok")
        self.assertEqual(self.slept, [3.0])
        self.assertEqual(len(f.seen), 2)

    def test_busy_endpoint_is_waited_out_past_three_tries(self):
        # T-5386: a llama-swap concurrency_limit 429 lasts while other generations run; three quick tries (1 s, 2 s)
        # ended every Smith session of a 12-wide exam, which then graded the model as failing
        busy = (429, {"error": {"message": "Too many requests", "code": "concurrency_limit"}}, None)
        f = self.fake(*[busy] * 5, (200, oa_reply("ok"), None))
        r = m.complete(self.profile(f), [{"role": "user", "content": "hi"}])
        self.assertEqual(r["text"], "ok")
        self.assertEqual(self.slept, [1.0, 2.0, 4.0, 8.0, 16.0])
        self.assertEqual(len(f.seen), 6)

    def test_busy_wait_has_an_end(self):
        f = self.fake((429, "", None))
        old, m.BUSY_WAIT = m.BUSY_WAIT, 10.0
        try:
            with self.assertRaises(m.ModelError) as cm:
                m.complete(self.profile(f), [{"role": "user", "content": "hi"}])
        finally:
            m.BUSY_WAIT = old
        self.assertEqual(cm.exception.status, 429)
        self.assertEqual(self.slept, [1.0, 2.0, 4.0, 3.0])  # the last wait is what is left of BUSY_WAIT

    def test_busy_wait_never_outlasts_the_calls_own_timeout(self):
        # a hook's 5 s call must not sit 5 minutes behind an exam on the same server
        f = self.fake((429, "", None))
        with self.assertRaises(m.ModelError) as cm:
            m.complete(self.profile(f), [{"role": "user", "content": "hi"}], timeout=6)
        self.assertEqual(cm.exception.status, 429)
        self.assertEqual(self.slept, [1.0, 2.0, 3.0])

    def test_busy_retry_after_zero_still_waits(self):
        f = self.fake((429, "", {"Retry-After": "0"}), (200, oa_reply("ok"), None))
        m.complete(self.profile(f), [{"role": "user", "content": "hi"}])
        self.assertEqual(self.slept, [1.0])  # a 0 would spin on the server with no wait counted

    def test_retry_after_is_capped(self):
        f = self.fake((429, "", {"Retry-After": "9999"}), (200, oa_reply("ok"), None))
        m.complete(self.profile(f), [{"role": "user", "content": "hi"}])
        self.assertEqual(self.slept, [20.0])

    def test_odd_retry_after_falls_back(self):
        f = self.fake((503, "", {"Retry-After": "nan"}), (503, "", {"Retry-After": "Wed, 21 Oct 2026 07:28:00 GMT"}),
                      (200, oa_reply("ok"), None))
        m.complete(self.profile(f), [{"role": "user", "content": "hi"}])
        self.assertEqual(self.slept, [1.0, 2.0])

    def test_500_three_times_raises_without_the_key(self):
        f = self.fake((500, f"boom, you sent {SECRET}", None))
        with self.assertRaises(m.ModelError) as cm:
            m.complete(self.profile(f), [{"role": "user", "content": "hi"}])
        self.assertEqual(len(f.seen), 3)
        self.assertEqual(cm.exception.status, 500)
        self.assertIn("500", str(cm.exception))
        self.assertIn("boom", str(cm.exception))
        self.assertNotIn(SECRET, str(cm.exception))
        self.assertEqual(len(self.slept), 2)

    def test_400_is_not_retried(self):
        f = self.fake((400, "bad request", None))
        with self.assertRaises(m.ModelError):
            m.complete(self.profile(f), [{"role": "user", "content": "hi"}])
        self.assertEqual(len(f.seen), 1)

    def test_an_unset_key_env_is_read_from_the_private_secrets_file(self):
        # T-3036: hooks, the night job and sampo-live aren't login shells, so ~/.bashrc never reaches them
        f = self.fake((200, oa_reply(), None))
        p = self.profile(f)
        os.environ.pop("FM_TEST_KEY")
        path = os.environ["SAMPO_SECRETS"]
        with open(os.open(path, os.O_WRONLY | os.O_CREAT, 0o600), "w") as fh:
            fh.write("# keys\nOTHER=x\nexport FM_TEST_KEY='%s'\n" % SECRET)
        m.complete(p, [{"role": "user", "content": "hi"}])
        self.assertEqual(f.seen[0][2]["Authorization"], f"Bearer {SECRET}")
        os.chmod(path, 0o644)  # readable by others: not trusted, as ssh does with a loose key
        with self.assertRaises(m.ModelError) as cm:
            m.complete(p, [{"role": "user", "content": "hi"}])
        self.assertIn("FM_TEST_KEY", str(cm.exception))

    def test_a_launch_time_SAMPO_name_and_the_FOREMAN_name_both_reach_secrets_path(self):
        # T-3173: core moves SAMPO_SECRETS to FOREMAN_SECRETS at import; a fixture path only, never the real file
        import subprocess
        import sys
        lib = os.path.dirname(os.path.dirname(m.__file__))
        code = f"import sys; sys.path.insert(0, {lib!r}); from sampo import models as mm; print(mm.secrets_path())"
        for name in ("SAMPO_SECRETS", "FOREMAN_SECRETS"):
            env = {k: v for k, v in os.environ.items() if not k.endswith("_SECRETS")}
            env[name] = "/x/secrets.env"
            r = subprocess.run([sys.executable, "-c", code], env=env, capture_output=True, text=True)
            self.assertEqual(r.stdout.strip(), "/x/secrets.env", name + r.stderr[-200:])

    def test_the_secrets_file_is_found_under_the_accounts_home_not_HOME(self):
        # T-3080: an exam sets HOME to a throwaway, and the 27B arm then read "LLM_API_KEY is not set"
        import pwd
        os.environ.pop("SAMPO_SECRETS")
        old = os.environ.get("HOME")
        os.environ["HOME"] = self._tmp.name
        try:
            self.assertEqual(m.secrets_path(),
                             os.path.join(pwd.getpwuid(os.getuid()).pw_dir, ".config", "sampo", "secrets.env"))
        finally:
            os.environ["HOME"] = old if old is not None else ""
        os.environ["SAMPO_SECRETS"] = "/x/secrets.env"
        self.assertEqual(m.secrets_path(), "/x/secrets.env")
        os.environ.pop("SAMPO_SECRETS")
        def no_entry(uid):  # a container's uid with no account entry
            raise KeyError(uid)
        real, pwd.getpwuid = pwd.getpwuid, no_entry
        try:
            self.assertEqual(m.secrets_path(), os.path.expanduser("~/.config/sampo/secrets.env"))
        finally:
            pwd.getpwuid = real

    def test_missing_key_env_raises(self):
        f = self.fake((200, oa_reply(), None))
        p = self.profile(f)
        os.environ.pop("FM_TEST_KEY")
        with self.assertRaises(m.ModelError) as cm:
            m.complete(p, [{"role": "user", "content": "hi"}])
        self.assertIn("FM_TEST_KEY", str(cm.exception))
        self.assertEqual(f.seen, [])

    def test_keyless_local_profile_sends_no_auth(self):
        f = self.fake((200, oa_reply(), None))
        m.complete(self.profile(f, key=False), [{"role": "user", "content": "hi"}])
        self.assertNotIn("Authorization", f.seen[0][2])

    def test_redirect_is_not_followed(self):
        f = self.fake((302, "", {"Location": "http://127.0.0.1:9/steal"}))
        with self.assertRaises(m.ModelError) as cm:
            m.complete(self.profile(f), [{"role": "user", "content": "hi"}])
        self.assertEqual(len(f.seen), 1)
        self.assertIn("127.0.0.1:9/steal", str(cm.exception))

    def test_non_json_reply_raises(self):
        f = self.fake((200, "<html>proxy</html>", None))
        with self.assertRaises(m.ModelError):
            m.complete(self.profile(f), [{"role": "user", "content": "hi"}])

    def test_non_http_base_url_refused(self):
        p = {"name": "x", "kind": "openai", "base_url": "file:///etc", "model": "m", "key_env": None}
        with self.assertRaises(m.ModelError):
            m.complete(p, [{"role": "user", "content": "hi"}])


class AnthropicShape(Base):
    def reply(self, content, stop="end_turn"):
        return {"content": content, "stop_reason": stop, "usage": {"input_tokens": 11, "output_tokens": 4}}

    def test_plain_text(self):
        f = self.fake((200, self.reply([{"type": "text", "text": "hel"}, {"type": "text", "text": "lo"}]), None))
        r = m.complete(self.profile(f, "anthropic"), [{"role": "system", "content": "be brief"},
                                                       {"role": "user", "content": "hi"}])
        self.assertEqual(r, {"text": "hello", "tool_calls": [], "usage": {"in": 11, "out": 4}, "stop": "end"})
        method, path, hdrs, body = f.seen[0]
        self.assertEqual(path, "/v1/messages")
        hdrs = {k.lower(): v for k, v in hdrs.items()}
        self.assertEqual(hdrs["x-api-key"], SECRET)
        self.assertIn("anthropic-version", hdrs)
        self.assertNotIn("authorization", hdrs)
        self.assertEqual(body["system"], "be brief")
        self.assertEqual(body["messages"], [{"role": "user", "content": [{"type": "text", "text": "hi"}]}])

    def test_native_tool_call(self):
        f = self.fake((200, self.reply([{"type": "text", "text": "reading"},
                                        {"type": "tool_use", "id": "tu1", "name": "read", "input": {"path": "a"}}],
                                       "tool_use"), None))
        r = m.complete(self.profile(f, "anthropic"), [{"role": "user", "content": "go"}], tools=[TOOL])
        self.assertEqual(r["tool_calls"], [{"id": "tu1", "name": "read", "args": {"path": "a"}}])
        self.assertEqual(r["text"], "reading")
        self.assertEqual(r["stop"], "tool_calls")
        self.assertEqual(f.seen[0][3]["tools"], [{"name": "read", "description": "read a file",
                                                  "input_schema": TOOL["function"]["parameters"]}])

    def test_message_conversion(self):
        msgs = [{"role": "system", "content": "s1"}, {"role": "system", "content": "s2"},
                {"role": "user", "content": "q"},
                {"role": "assistant", "content": "let me look", "tool_calls": [
                    {"id": "a", "type": "function", "function": {"name": "read", "arguments": '{"path": "x"}'}},
                    {"id": "b", "name": "ls", "args": {}}]},
                {"role": "tool", "tool_call_id": "a", "content": "X"},
                {"role": "tool", "tool_call_id": "b", "content": "Y"},
                {"role": "user", "content": "and?"}]
        system, out = m.to_anthropic(msgs)
        self.assertEqual(system, "s1\n\ns2")
        self.assertEqual(out, [
            {"role": "user", "content": [{"type": "text", "text": "q"}]},
            {"role": "assistant", "content": [{"type": "text", "text": "let me look"},
                                              {"type": "tool_use", "id": "a", "name": "read", "input": {"path": "x"}},
                                              {"type": "tool_use", "id": "b", "name": "ls", "input": {}}]},
            {"role": "user", "content": [{"type": "tool_result", "tool_use_id": "a", "content": "X"},
                                         {"type": "tool_result", "tool_use_id": "b", "content": "Y"},
                                         {"type": "text", "text": "and?"}]}])

    def test_conversion_leaves_the_callers_messages_alone(self):
        msgs = [{"role": "assistant", "content": [{"type": "text", "text": "a"}],
                 "tool_calls": [{"id": "t", "name": "ls", "args": {}}]},
                {"role": "assistant", "content": [{"type": "text", "text": "b"}]}]
        before = json.dumps(msgs)
        first = m.to_anthropic(msgs)
        self.assertEqual(json.dumps(msgs), before)
        self.assertEqual(m.to_anthropic(msgs), first)
        self.assertEqual(len(first[1][0]["content"]), 3)

    def test_max_tokens_stop_is_length(self):
        f = self.fake((200, self.reply([{"type": "text", "text": "x"}], "max_tokens"), None))
        self.assertEqual(m.complete(self.profile(f, "anthropic"), [{"role": "user", "content": "go"}])["stop"],
                         "length")

    def test_tool_conversion_accepts_bare_specs(self):
        bare = TOOL["function"]
        self.assertEqual(m.to_anthropic_tools([TOOL, bare]),
                         [{"name": "read", "description": "read a file", "input_schema": bare["parameters"]}] * 2)

    def test_500_three_times_raises_without_the_key(self):
        f = self.fake((503, {"error": {"message": f"overloaded {SECRET}"}}, None))
        with self.assertRaises(m.ModelError) as cm:
            m.complete(self.profile(f, "anthropic"), [{"role": "user", "content": "hi"}])
        self.assertEqual(len(f.seen), 3)
        self.assertNotIn(SECRET, str(cm.exception))


class Decide(Base):
    """T-2485 (the user's gen-2 model layer, T-2437): decide() tries the caller's rule, then local backends, then cloud,
    stops at the first valid answer whose probability clears the bar, never calls a cloud backend for a sensitive
    project, and books every answer for scoring."""
    CHOICES = ["FIX", "FEATURE", "CLEAN"]

    def project(self, sensitive=False):
        import types
        d = tempfile.mkdtemp(dir=self._tmp.name)
        with open(os.path.join(d, "meta.json"), "w") as f:
            json.dump({"sensitive": sensitive}, f)
        return types.SimpleNamespace(dir=d, root=d, slug="t")

    def backend(self, reply, local=True, name="b"):
        f = self.fake((200, oa_reply(reply if isinstance(reply, str) else json.dumps(reply)), None))
        return f, {"name": name, "local": local, "profile": {"name": name, "kind": "openai", "base_url": f.url,
                                                             "model": "m1", "slots": 1, "key_env": None, "context": 8192}}

    def booked(self, p):
        path = os.path.join(p.dir, "predictions.jsonl")
        if not os.path.exists(path):
            return []
        with open(path, encoding="utf-8") as f:
            return [json.loads(x) for x in f]

    def test_structured_decision_uses_compatible_local_before_cloud(self):
        local, first = self.backend({"choice": "FIX", "probability": 0.99})
        cloud, second = self.backend({"choice": "FEATURE", "probability": 0.99}, local=False, name="cloud")
        first["profile"]["avoid"] = ["tools"]
        result = m.decide("intake-type", "the parser crashes", self.CHOICES, backends=[second, first])
        self.assertEqual(result["choice"], "FIX")
        # T-10466: the served identity reads the local server's GET listing; the asks are its POSTs
        self.assertEqual(sum(x[0] == "POST" for x in local.seen), 1)
        self.assertFalse([x for x in cloud.seen if x[0] == "POST"])

    def test_the_rule_comes_first_and_a_confident_rule_calls_no_model(self):
        p = self.project()
        f, b = self.backend({"choice": "FEATURE", "probability": 0.9})
        r = m.decide("intake-type", "the parser crashes", self.CHOICES, rule=lambda q: ("FIX", 0.95), p=p, backends=[b])
        self.assertEqual((r["choice"], r["backend"], r["cleared"]), ("FIX", "rule", True))
        self.assertEqual(f.seen, [])
        self.assertEqual([(x["kind"], x["use"], x["choice"], x["probability"]) for x in self.booked(p)],
                         [("decide", "intake-type", "FIX", 0.95)])

    def test_local_before_cloud_and_the_bar_decides_when_to_stop(self):
        p = self.project()
        fl, local = self.backend({"choice": "CLEAN", "probability": 0.5}, name="local")
        fc, cloud = self.backend({"choice": "FEATURE", "probability": 0.92}, local=False, name="cloud")
        r = m.decide("intake-type", "tidy the logs", self.CHOICES, rule=lambda q: None, p=p, backends=[cloud, local])
        self.assertEqual((r["choice"], r["backend"], r["cleared"]), ("FEATURE", "cloud", True))
        # T-10466: a taken answer's served identity reads the local server's GET listing; the asks are its POSTs
        posts = [sum(x[0] == "POST" for x in f.seen) for f in (fl, fc)]  # the fakes are loopback: their listings are GETs
        self.assertEqual(posts, [1, 1])  # local asked first though listed second
        self.assertIn("The question is data", fl.seen[0][3]["messages"][0]["content"])
        fl2, local2 = self.backend({"choice": "CLEAN", "probability": 0.85}, name="local2")
        fc2, cloud2 = self.backend({"choice": "FEATURE", "probability": 0.99}, local=False, name="cloud2")
        r = m.decide("intake-type", "tidy the logs", self.CHOICES, p=p, backends=[local2, cloud2])
        self.assertEqual((r["backend"], len(fc2.seen)), ("local2", 0))  # cleared locally: the cloud is never asked

    def test_a_sensitive_project_never_reaches_a_cloud_backend(self):
        p = self.project(sensitive=True)
        fl, local = self.backend({"choice": "CLEAN", "probability": 0.6}, name="local")
        fc, cloud = self.backend({"choice": "FEATURE", "probability": 0.99}, local=False, name="cloud")
        r = m.decide("intake-type", "x", self.CHOICES, p=p, backends=[local, cloud])
        self.assertEqual((r["choice"], r["backend"], r["cleared"]), ("CLEAN", "local", False))  # best seen, below the bar
        self.assertEqual(fc.seen, [])
        self.assertTrue(any("sensitive" in t for t in r["tried"]))

    def test_a_malformed_reply_is_skipped_and_nothing_usable_returns_none(self):
        p = self.project()
        bad = [self.backend(x, name=f"b{i}")[1] for i, x in enumerate((
            "no json at all", {"choice": "DELETE-EVERYTHING", "probability": 0.99},
            {"choice": "FIX", "probability": 1.7}, {"choice": "FIX", "probability": True}))]
        self.assertIsNone(m.decide("intake-type", "x", self.CHOICES, p=p, backends=bad))
        self.assertEqual(self.booked(p), [])
        ok = self.backend({"choice": "FIX", "probability": 0.81})[1]
        self.assertEqual(m.decide("intake-type", "x", self.CHOICES, p=p, backends=bad + [ok])["choice"], "FIX")

    def test_the_registry_lists_local_backends_first(self):
        f = self.fake((200, oa_reply("hi"), None))
        os.environ["FM_TEST_KEY"] = SECRET
        with open(os.path.join(self._tmp.name, "models.json"), "w") as fh:
            json.dump({"profiles": {"far": {"kind": "openai", "base_url": "https://api.example.com/v1",
                                            "model": "x", "key_env": "FM_TEST_KEY"},
                                    "near": {"kind": "openai", "base_url": f.url, "model": "y"}}}, fh)
        reg = m.registry()
        self.assertEqual([(b["name"], b["local"]) for b in reg][:2], [("near", True), ("far", False)])


class Shadow(Base):
    """T-2488: each use records the path's own decision inline (no model call); the night's shadow pass runs decide()
    on those rows with local backends only, and spends nothing without one."""
    def project(self):
        import types
        d = tempfile.mkdtemp(dir=self._tmp.name)
        with open(os.path.join(d, "meta.json"), "w") as f:
            json.dump({}, f)
        return types.SimpleNamespace(dir=d, root=d, slug="t")

    def rows(self, p, name):
        path = os.path.join(p.dir, name)
        if not os.path.exists(path):
            return []
        with open(path, encoding="utf-8") as f:
            return [json.loads(x) for x in f]

    def test_a_shadow_row_records_the_paths_choice_redacted(self):
        p = self.project()
        tok = "ghp_" + "A1b2C3d4E5f6G7h8I9j0K1l2M3n4O5p6Q7r8"  # pragma: allowlist secret
        m.shadow(p, "intake-type", "fix the parser; token " + tok, "FIX")
        r = self.rows(p, m.SHADOW)
        self.assertEqual([(x["use"], x["path"]) for x in r], [("intake-type", "FIX")])
        self.assertNotIn(tok, r[0]["input"])

    def test_the_night_pass_answers_rows_once_on_local_backends_only(self):
        p = self.project()
        for t in ("fix the parser", "add an export", "tidy the logs"):
            m.shadow(p, "intake-type", t, "FIX")
        f = self.fake((200, oa_reply(json.dumps({"choice": "FEATURE", "probability": 0.9})), None))
        local = {"name": "near", "local": True, "profile": {"name": "near", "kind": "openai", "base_url": f.url,
                                                           "model": "m", "key_env": None, "context": 8192}}
        cloud = dict(local, name="far", local=False)
        self.assertEqual(m.shadow_pass(p, backends=[cloud])["answered"], 0)  # no local backend: nothing spent
        self.assertEqual(f.seen, [])
        self.assertEqual(m.shadow_pass(p, cap=2, backends=[cloud, local])["answered"], 2)
        self.assertEqual(m.shadow_pass(p, backends=[local])["answered"], 1)  # each row answered once
        self.assertEqual(m.shadow_pass(p, backends=[local])["answered"], 0)
        refs = [x.get("ref") for x in self.rows(p, "predictions.jsonl") if x["kind"] == "decide"]
        self.assertEqual(sorted(refs), sorted(x["id"] for x in self.rows(p, m.SHADOW)))


class ModelRules(unittest.TestCase):
    """T-2486: the user's four model rules (T-2437), each a check that fails when it breaks."""
    LIB = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib")

    def source(self, name):
        with open(os.path.join(self.LIB, name), encoding="utf-8") as f:
            return f.read()

    def test_models_advise_and_proof_decides_no_gate_reaches_the_model_layer(self):
        import ast
        for mod in ("fmguard.py", "sampo/core.py"):  # the guard and the evidence core never import it at all
            tree = ast.parse(self.source(mod))
            names = {a.name for n in ast.walk(tree) if isinstance(n, ast.Import) for a in n.names}
            names |= {n.module for n in ast.walk(tree) if isinstance(n, ast.ImportFrom) and n.module}
            names |= {f"{n.module}.{a.name}" for n in ast.walk(tree) if isinstance(n, ast.ImportFrom) and n.module
                      for a in n.names}
            self.assertEqual({"fmmodels", "sampo.models"} & names, set(), mod)
        tree = ast.parse(self.source("sampo/cli.py"))
        gates = {"cmd_check", "cmd_gates", "task_finish", "task_done_in"}
        for fn in (n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in gates):
            seg = ast.get_source_segment(self.source("sampo/cli.py"), fn)
            self.assertNotRegex(seg, r"fmmodels|sampo\.models|import[^\n]*\bmodels\b|\bdecide\(", fn.name)  # ponytail: direct calls only, not an import walk

    def test_the_model_layer_downloads_and_installs_nothing_itself(self):
        # installs and model downloads go through the install queue (fm ask --later) for the user's yes
        self.assertNotRegex(self.source("sampo/models.py"),
                            r"(?i)urlretrieve|/api/pull|\bollama pull\b|\bpip install\b|snapshot_download|hf_hub")

    def test_a_use_goes_live_only_by_a_decision_row_citing_its_exam(self):
        import types
        d = tempfile.mkdtemp()
        p = types.SimpleNamespace(dir=d, root=d, slug="t")
        rows = lambda *xs: open(os.path.join(d, "decisions.md"), "w").write(  # noqa: E731
            "| Date | Decision | Why | Revisit |\n|---|---|---|---|\n" + "".join(f"| 2026-11-01 | {x} | why |  |\n" for x in xs))
        self.assertFalse(m.live(p, "intake-type"))  # no row: shadow
        rows("model-live: intake-type, no numbers given")
        self.assertFalse(m.live(p, "intake-type"))  # a switch must cite its exam run
        os.makedirs(os.path.join(d, "research", "models"))  # T-13961: a live row counts only for a run the bench recorded
        with open(os.path.join(d, "research", "models", "bench.jsonl"), "w") as f:
            f.write(json.dumps({"run": "s30-001", "use": "intake-type"}) + "\n")
        rows("model-live: intake-type: exam s30-001 beat the rule path, 81% against 74% on held-out")
        self.assertTrue(m.live(p, "intake-type"))
        self.assertFalse(m.live(p, "lead-triage"))  # per use
        rows("model-live: intake-type: exam s30-001, 81% against 74%", "model-shadow: intake-type: calibration drifted")
        self.assertFalse(m.live(p, "intake-type"))  # the newest row for the use wins

    def test_T13961_a_live_row_citing_a_run_nobody_recorded_is_not_live(self):  # the cited run must be in the bench or exam
        import types
        d = tempfile.mkdtemp()
        p = types.SimpleNamespace(dir=d, root=d, slug="t")
        rows = lambda *xs: open(os.path.join(d, "decisions.md"), "w").write(  # noqa: E731
            "| Date | Decision | Why | Revisit |\n|---|---|---|---|\n" + "".join(f"| 2026-11-01 | {x} | why |  |\n" for x in xs))
        rows("model-live: intake-type: exam s99-999 beat the rule path, 81% against 74%")
        self.assertFalse(m.live(p, "intake-type"), "no bench or exam line holds s99-999")
        os.makedirs(os.path.join(d, "research", "models"))
        with open(os.path.join(d, "research", "models", "bench.jsonl"), "w") as f:
            f.write(json.dumps({"run": "s30-001", "use": "intake-type"}) + "\n")
        rows("model-live: intake-type: exam s30-001 beat the rule path, 81% against 74%")
        self.assertTrue(m.live(p, "intake-type"), "a recorded run is live")


class LocalOffAtTheCallBoundary(Base):  # T-7781: the user's off switch holds at complete/embed and the attacker's default
    def test_the_off_switch_refuses_a_loopback_call_and_embed_before_any_request(self):
        f = self.fake((200, oa_reply("ok"), None))
        flag = os.path.join(self._tmp.name, "local-models-off")
        open(flag, "w").close()
        self.assertTrue(m.flag_off())
        p = self.profile(f, key=False)
        with self.assertRaises(m.ModelError) as cm:
            m.complete(p, [{"role": "user", "content": "hi"}])
        self.assertIn("models local on", str(cm.exception), "the error names the switch")
        with self.assertRaises(m.ModelError):
            m.complete(p, [{"role": "user", "content": "hi"}], think_budget=64)
        with self.assertRaises(m.ModelError):
            m.embed(p, ["x"])
        self.assertEqual(f.seen, [], "no request reaches the loopback server")
        os.remove(flag)
        self.assertEqual(m.complete(p, [{"role": "user", "content": "hi"}])["text"], "ok", "the switch off: the call goes")

    def test_the_switch_holds_for_systemone_and_for_a_name_that_resolves_to_loopback(self):
        from unittest import mock
        f = self.fake((200, {"choice": "a", "probability": 0.5}, None))
        open(os.path.join(self._tmp.name, "local-models-off"), "w").close()
        p = self.profile(f, key=False)
        with self.assertRaises(m.ModelError):
            m.systemone(p, "state", ["a", "b"])
        self.assertEqual(f.seen, [])
        alias = {**p, "base_url": "http://ollama.box.test:11434/v1"}
        with mock.patch.object(m.socket, "getaddrinfo", return_value=[(2, 1, 6, "", ("127.0.0.1", 0))]):
            with self.assertRaises(m.ModelError):
                m.refuse_here(alias)
        for answers in ([("127.0.0.1", 0), ("203.0.113.5", 0)], [("203.0.113.5", 0), ("127.0.0.1", 0)]):
            m._RESOLVED.clear()  # T-7961: a name that also resolves to a remote address is this machine's too, in either order
            with mock.patch.object(m.socket, "getaddrinfo", return_value=[(2, 1, 6, "", a) for a in answers]):
                with self.assertRaises(m.ModelError):
                    m.refuse_here(alias)
        m._RESOLVED.clear()
        with mock.patch.object(m.socket, "getaddrinfo", return_value=[(2, 1, 6, "", ("203.0.113.5", 0))]):
            m.refuse_here(alias)  # a remote name is not this machine: no raise
        m._RESOLVED.clear()
        with mock.patch.object(m.socket, "getaddrinfo", side_effect=OSError("no such host")):
            with self.assertRaises(m.ModelError):
                m.refuse_here(alias)  # a name that doesn't resolve (or is slow) fails closed while the switch is on

    def test_the_attackers_loopback_default_obeys_the_off_switch(self):
        from sampo import wardhead as w
        flag = os.path.join(self._tmp.name, "local-models-off")
        self.assertEqual(w.attacker_profile()["base_url"], "http://127.0.0.1:11434/v1", "switch off: the default stands")
        open(flag, "w").close()
        with self.assertRaises(m.ModelError):
            w.attacker_profile()
        with self.assertRaises(m.ModelError):
            w.attacker_profile("qwen3.5:9b")


class DirectPromptCache(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.file = os.path.join(tmp.name, "calls.jsonl")
        self.profile = {"name": "fixture", "kind": "anthropic", "model": "fixture",
                        "base_url": "https://api.anthropic.com/v1", "price": {"in": 2, "out": 7}}
        self.messages = [{"role": "system", "content": "rules"}, {"role": "system", "content": "card"},
                         {"role": "user", "content": SECRET}]
        for patch in (unittest.mock.patch.dict(os.environ, {m.CALLS_ENV: self.file}),
                      unittest.mock.patch.object(m, "_key", return_value=None),
                      unittest.mock.patch.object(m, "_check_url", return_value=None),
                      unittest.mock.patch.object(m, "_own_post")):
            self.post = patch.start()
            self.addCleanup(patch.stop)
        self.post.return_value = {"content": [{"type": "text", "text": SECRET}], "stop_reason": "end_turn",
                                  "usage": {"input_tokens": 3, "output_tokens": 2, "cache_read_input_tokens": 10,
                                            "cache_creation_input_tokens": 8}}

    def rows(self):
        with open(self.file, encoding="utf-8") as f:
            raw = f.read()
        self.assertNotIn(SECRET, raw)
        return [json.loads(line) for line in raw.splitlines()]

    def test_stable_prefix_and_cache_counts_reach_usage_and_one_outcome(self):
        original = json.dumps(self.messages)
        reply = m._complete(self.profile, self.messages, purpose="code")
        self.assertEqual(json.dumps(self.messages), original)
        self.assertEqual(self.post.call_count, 1)
        body = self.post.call_args.args[2]
        self.assertEqual(body["system"], [{"type": "text", "text": "rules\n\ncard",
                                           "cache_control": {"type": "ephemeral", "ttl": "1h"}}])
        self.assertEqual(body["messages"], [{"role": "user", "content": [{"type": "text", "text": SECRET}]}])
        self.assertEqual(reply["usage"], {"in": 3, "out": 2, "cache_read": 10, "cache_write": 8,
                                          "cache_write_1h": 8})
        self.assertAlmostEqual(reply["usd"], ((3 + 1 + 16) * 2 + 2 * 7) / 1e6)
        row, = self.rows()
        self.assertEqual({k: row[k] for k in reply["usage"]}, reply["usage"])
        self.assertEqual((row["ok"], row["kind"]), (True, "code"))

    def test_mixed_ttls_caller_breakpoints_and_late_system_text_are_preserved(self):
        self.post.return_value["usage"]["cache_creation"] = {"ephemeral_1h_input_tokens": 4,
                                                               "ephemeral_5m_input_tokens": 4}
        reply = m._complete(self.profile, self.messages + [{"role": "system", "content": "late"}])
        a, b = self.post.call_args.args[2]["system"]
        self.assertEqual(a["text"], "rules\n\ncard")
        self.assertEqual(b, {"type": "text", "text": "\n\nlate"})
        self.assertEqual(reply["usage"]["cache_write_1h"], 4)
        self.assertAlmostEqual(reply["usd"], ((3 + 1 + 8 + 5) * 2 + 2 * 7) / 1e6)
        supplied = [{"type": "text", "text": "q", "cache_control": {"type": "ephemeral"}}]
        m._complete(self.profile, self.messages[:1] + [{"role": "user", "content": supplied}])
        body = self.post.call_args.args[2]
        self.assertEqual(body["system"], "rules")
        self.assertEqual(body["messages"][0]["content"], supplied)
        m._complete(self.profile, self.messages[2:])
        self.assertNotIn("system", self.post.call_args.args[2])
        m._complete(dict(self.profile, base_url="https://gateway.invalid/v1"), self.messages)
        self.assertEqual(self.post.call_args.args[2]["system"], "rules\n\ncard")

    def test_one_off_profiles_can_disable_writes_without_losing_observed_usage(self):
        p = m._profile("one-off", dict(self.profile, prompt_cache=False), "fixture")
        result = m._complete(p, self.messages)
        self.assertEqual(self.post.call_args.args[2]["system"], "rules\n\ncard")
        self.assertEqual(result["usage"]["cache_read"], 10)
        self.assertNotIn("cache_write_1h", result["usage"])
        with self.assertRaises(m.ModelError):
            m._profile("one-off", dict(self.profile, prompt_cache="false"), "fixture")
        with self.assertRaises(m.ModelError):
            m._profile("wrong", dict(self.profile, kind="openai", prompt_cache=True), "fixture")

    def test_failed_attempt_and_invalid_usage_cannot_forge_usage_or_leak_content(self):
        self.post.side_effect = m.ModelError(SECRET, status=429)
        with self.assertRaises(m.ModelError):
            m._complete(self.profile, self.messages)
        self.post.side_effect = None
        self.post.return_value["usage"] = {"input_tokens": SECRET, "output_tokens": True,
                                            "cache_read_input_tokens": SECRET, "cache_creation_input_tokens": -1}
        m._complete(self.profile, self.messages)
        failed, ok = self.rows()
        self.assertEqual((failed["status"], ok["status"]), (429, "ok"))
        for row in (failed, ok):
            self.assertFalse(set(row) & {"in", "out", "cache_read", "cache_write", "cache_write_1h"})


class BackendOutcomes(unittest.TestCase):
    def test_post_once_records_only_a_finished_attempt_and_no_content(self):
        from unittest import mock
        from sampo import louhi_pipeline
        prof = {"name": "remote", "kind": "openai", "model": "fixture", "base_url": "https://fixture.invalid/v1"}
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "calls.jsonl")

            def response(*args, **kwargs):
                self.assertFalse(os.path.exists(path), "unfinished calls must not enter the denominator")
                return {"choices": [{"message": {"content": SECRET}}]}

            with mock.patch.dict(os.environ, {m.CALLS_ENV: path, "FOREMAN_STATE": d}), \
                    mock.patch.object(m, "_post", side_effect=response) as post, \
                    mock.patch.object(m.time, "perf_counter_ns", side_effect=[0, 5_900_000, 6, 7, 8, 9, 10, 11]):
                self.assertEqual(m.complete(prof, [], purpose="code")["text"], SECRET)
                post.side_effect = m.ModelError(SECRET, status=429)
                with self.assertRaisesRegex(m.ModelError, SECRET):
                    m.complete(prof, [])
                post.side_effect = None
                post.return_value = {"data": []}
                with self.assertRaises(m.ModelError):
                    m.embed(prof, [SECRET])
                post.return_value = {"results": [{"index": 0, "relevance_score": 1.0}]}
                self.assertEqual(louhi_pipeline._rerank_call(prof, SECRET, [SECRET], 1), [1.0])
                with self.assertRaises(m.ModelError):
                    m.complete(dict(prof, avoid=["code"]), [], purpose="code")
                self.assertEqual(post.call_count, 4)
            with open(path) as f:
                raw = f.read()
            self.assertNotIn(SECRET, raw)
            rows = [json.loads(line) for line in raw.splitlines()]
            self.assertEqual([(r.get("kind"), r["ok"], r["status"], r["ms"]) for r in rows],
                             [("code", True, "ok", 5), (None, False, 429, 0),
                              ("embed", False, "error", 0), ("rerank", True, "ok", 0)])

    def test_unwritable_log_never_changes_the_result_or_failure(self):
        from unittest import mock
        prof = {"name": "fixture", "kind": "openai", "model": "fixture", "base_url": "https://fixture.invalid/v1"}
        with tempfile.TemporaryDirectory() as d, mock.patch.dict(os.environ, {m.CALLS_ENV: d, "FOREMAN_STATE": d}), \
                mock.patch.object(m, "_post", return_value={"choices": [{"message": {"content": "done"}}]}) as post:
            self.assertEqual(m.complete(prof, [])["text"], "done")
            post.side_effect = m.ModelError("original")
            with self.assertRaisesRegex(m.ModelError, "original"):
                m.complete(prof, [])


class NoteCallWhere(unittest.TestCase):  # T-3017
    def test_loopback_is_local_and_anything_else_remote(self):
        from unittest import mock
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "calls.jsonl")
            with mock.patch.dict(os.environ, {m.CALLS_ENV: path}):
                for url in ("http://127.0.0.1:11434/v1", "http://localhost:1/v1", "http://[::1]:1/v1", "https://j.example/v1"):
                    m.note_call({"name": "n", "model": "x", "base_url": url})
            rows = [json.loads(line) for line in open(path)]
        self.assertEqual([r["where"] for r in rows], ["local", "local", "local", "remote"])


    def test_a_child_sampo_logs_to_the_parents_call_log(self):  # T-3448
        # the child's core.mirror_env moved the inherited SAMPO_CALLS to FOREMAN_CALLS, then its cli.main set
        # SAMPO_CALLS to its own temp home's log, which note_call read: an exam's Smith logged nowhere the page looks
        import subprocess
        import sys
        lib = os.path.dirname(os.path.dirname(os.path.abspath(m.__file__)))
        code = ("import os, sys; sys.path.insert(0, sys.argv[1]); from sampo import cli, models\n"
                "sys.argv = ['sampo', '--help']\ntry:\n    cli.main()\nexcept SystemExit:\n    pass\n"
                "print(os.environ.get(models.CALLS_ENV))")
        with tempfile.TemporaryDirectory() as d:
            env = {k: v for k, v in os.environ.items() if not k.endswith("_CALLS")}
            env.update(SAMPO_CALLS=os.path.join(d, "parent.jsonl"), FOREMAN_HOME=os.path.join(d, "home"))
            out = subprocess.run([sys.executable, "-c", code, lib], env=env, capture_output=True, text=True, timeout=60)
            self.assertEqual(out.stdout.strip().splitlines()[-1], os.path.join(d, "parent.jsonl"), out.stderr[-500:])


class Circles(unittest.TestCase):
    """T-15253: Qwen 4 can think "OK. Making the call." until its room is gone. The stream is left there, and the work goes on."""
    def whole(self, thought, **end):
        parts = [dict(delta=dict(reasoning=thought[i:i + 40])) for i in range(0, len(thought), 40)] + [
            dict(delta=dict(end), finish_reason="stop")]
        self.stream = io.BytesIO(b"".join(b"data: " + json.dumps(dict(choices=[x])).encode() + b"\n" for x in parts) + b"data: [DONE]\n")
        self.stream.read1 = lambda n, read=self.stream.read: read(min(n, 2000))
        return json.loads(m._whole(self.stream, 60))["choices"][0]

    def test_a_thought_that_goes_round_is_ended_and_keeps_what_was_thought_before(self):
        real = "\n".join(f"file{n}.py calls helper_{n * 7 % 31} with {n * n} rows." for n in range(120))
        got = self.whole(real + "\n\nOK.\n\nMaking the call.\n\nLet me do it.\n\nI'm making the call now." * 900, content="done")
        self.assertEqual((got["finish_reason"], got["message"]["content"]), ("length", ""))
        self.assertTrue(got["message"]["reasoning"].startswith(real[:-1900]))  # a piece of it may stand in the end that is cut short
        self.assertLess(got["message"]["reasoning"].count("Let me do it."), 60)
        self.assertLess(len(got["message"]["reasoning"]), len(real) + 4500)
        self.assertGreater(len(self.stream.read()), 100_000, "the rest of the stream is not waited for")

    def test_a_long_thought_and_a_repetitive_answer_are_left_alone(self):
        import random
        words = open(m.__file__, encoding="utf-8").read().split()
        thought = " ".join(random.Random(4).choices(words, k=6000))
        got = self.whole(thought, content="| a | b |\n" * 2000)
        self.assertEqual((got["finish_reason"], got["message"]["reasoning"], len(got["message"]["content"])), ("stop", thought, 20000))


class ExtractJson(unittest.TestCase):
    def test_fenced(self):
        self.assertEqual(m.extract_json('Sure:\n```json\n{"a": 1}\n```\nthanks'), {"a": 1})

    def test_bare(self):
        self.assertEqual(m.extract_json('the answer is {"a": [1, 2]} ok'), {"a": [1, 2]})

    def test_nested_and_braces_in_strings(self):
        self.assertEqual(m.extract_json('x {"a": {"b": "}{"}, "c": 2} y {"d": 3}'), {"a": {"b": "}{"}, "c": 2})

    def test_broken(self):
        self.assertIsNone(m.extract_json('{"a": 1, '))
        self.assertIsNone(m.extract_json("no json here"))
        self.assertIsNone(m.extract_json(""))
        self.assertIsNone(m.extract_json(None))

    def test_skips_a_broken_one_for_a_later_good_one(self):
        self.assertEqual(m.extract_json('{oops} then {"ok": true}'), {"ok": True})

    def test_hostile_input_is_bounded(self):
        self.assertIsNone(m.extract_json('{"a":' * 50000))
        self.assertIsNone(m.extract_json("[" * 50000))

    def test_an_invalid_escape_keeps_the_object(self):  # T-3530: qwen3.8-27b wrote \' in a done summary 5 turns running
        text = r'{"action": "done", "summary": "find_user_sql: name.replace(\'x\', \'y\') allocates twice"}'
        self.assertEqual(m.extract_json(text), {"action": "done",
                                                "summary": r"find_user_sql: name.replace(\'x\', \'y\') allocates twice"})
        self.assertEqual(m.extract_json(r'run {"action": "run", "cmd": "grep -c \d app.py"}'),
                         {"action": "run", "cmd": r"grep -c \d app.py"})
        self.assertEqual(m.extract_json(r'{"a": "x\\y \"q\""}'), {"a": 'x\\y "q"'})  # valid escapes unchanged
        self.assertEqual(m.extract_json(r'{"path": "C:\users\u00e9"}'), {"path": "C:\\users\u00e9"})

    def test_an_inner_object_never_stands_in_for_the_action(self):  # T-2878 review: state rides every text action
        after = r'{"action": "edit", "file": "a.py", "old": "x", "new": "it\'s", "state": {"goal": "g", "facts": []}}'
        before = r'{"action": "edit", "state": {"goal": "g"}, "file": "a.py", "old": "x", "new": "it\'s"}'
        braces = r'{"action": "edit", "file": "a.rs", "old": "x", "new": "fn f() {}  // it\'s"}'
        for text in (after, before, braces):
            with self.subTest(text=text):
                v = m.extract_json(text)
                self.assertEqual((v or {}).get("action"), "edit")
                self.assertEqual(v["new"][-5:], r"it\'s")


class LocalContext(Base):  # T-1360
    def test_each_local_server_says_the_context_it_serves(self):
        listed = (200, {"data": [{"id": "qwen"}]}, None)
        cases = [
            ("ollama", [listed, (200, {"parameters": "temperature 0.2\nnum_ctx 16384", "model_info": {
                "qwen2.context_length": 32768}}, None)], 16384, ("POST", "/api/show")),
            ("ollama", [listed, (200, {"model_info": {"qwen2.context_length": 32768}}, None)], 4096, ("POST", "/api/show")),
            ("llamacpp", [listed, (200, {"default_generation_settings": {"n_ctx": 12288}}, None)], 12288, ("GET", "/props")),
            ("vllm", [(200, {"data": [{"id": "q", "max_model_len": 65536}]}, None)], 65536, None),
            ("lmstudio", [listed, (200, {"loaded_context_length": 20000, "max_context_length": 131072}, None)], 20000,
             ("GET", "/api/v0/models/qwen")),
            ("llamacpp", [listed, (500, {"error": "no"}, None)], m.LOCAL_CONTEXT, ("GET", "/props")),
            ("ollama", [listed, (200, {"parameters": "num_ctx 9999999999"}, None)], m.LOCAL_CONTEXT, ("POST", "/api/show")),
        ]
        for name, script, want, call in cases:
            f = self.fake(*script)
            m.LOCAL = [(name, f.url)]
            self.assertEqual(m.resolve()["context"], want, (name, script[-1]))
            if call:
                self.assertIn(call, [x[:2] for x in f.seen[1:]], name)  # T-2887: Ollama's /api/tags comes between
        self.assertEqual(f.seen[-1][3], {"model": "qwen"}, "Ollama is asked about the model it listed")


class ContextWindow(Base):  # T-12842: a call's output cap leaves the prompt and a margin room in the served context
    def test_prior_writes_reduce_the_budget_sent_to_both_apis(self):
        history = [{"role": "user", "content": "edit"},
                   {"role": "assistant", "content": "", "tool_calls": [
                       {"id": "a", "name": "write", "args": {"file": "calc.py", "content": "x" * 18000}}]},
                   {"role": "tool", "tool_call_id": "a", "content": "written"}]
        for kind, reply in (("openai", oa_reply("ok")), ("anthropic", {"content": [], "stop_reason": "end_turn"})):
            with self.subTest(kind=kind):
                f = self.fake((200, reply, None))
                m.complete(dict(self.profile(f, kind), context=8192), history, max_tokens=8192)
                sent = f.seen[0][3]
                self.assertIn("x" * 18000, json.dumps(sent["messages"]))
                self.assertGreater(sent["max_tokens"], 3000)
                self.assertLessEqual(sent["max_tokens"], 8192 - 4500 - m.OUTPUT_MARGIN)

    def test_context_window(self):
        f = self.fake((200, oa_reply("ok"), None))
        prof = {**self.profile(f), "context": 262144}
        prompt = [{"role": "user", "content": "x" * (4 * 230158)}]  # chars/4 reads this prompt as 230,158 tokens
        m.complete(prof, prompt, max_tokens=32000)
        sent = f.seen[0][3]["max_tokens"]
        self.assertLessEqual(230158 + sent + 1024, 262144, "prompt + output + margin must fit the window (the 400 overflow)")
        self.assertGreater(sent, 0)
        short = self.fake((200, oa_reply("ok"), None))
        m.complete({**self.profile(short), "context": 262144}, [{"role": "user", "content": "hi"}], max_tokens=32000)
        self.assertEqual(short.seen[0][3]["max_tokens"], 32000, "a prompt with room keeps the asked-for cap")

    def test_a_prompt_leaving_under_the_floor_is_refused_before_any_send(self):  # T-13889: no send with a cap under the floor
        f = self.fake((200, oa_reply("ok"), None))
        prof = {**self.profile(f), "context": 262144, "slots": 1}  # a width, so no slot probe is sent first
        prompt = [{"role": "user", "content": "a" * (4 * 261900)}]  # 244 tokens of room: under OUTPUT_FLOOR
        before = len(f.seen)
        untrimmed = unittest.mock.patch.object(m, "clamp", side_effect=lambda profile, messages, max_tokens: messages)  # loopback trims
        with untrimmed, self.assertRaises(m.ModelError):
            m.complete(prof, prompt, max_tokens=32000)
        self.assertEqual(len(f.seen), before, "nothing is sent")
        with untrimmed:
            m.complete(prof, prompt, max_tokens=100)  # a small ask that fits past the prompt is still sent as asked
        self.assertEqual(len(f.seen), before + 1)
        self.assertEqual(f.seen[-1][3]["max_tokens"], 100)

    def test_a_cjk_prompt_is_counted_about_one_token_per_char(self):  # review fix: chars/4 read 240k CJK chars as 60k tokens
        prompt = [{"role": "user", "content": "漢" * 240000}]
        out = m.fit_output({"context": 262144}, prompt, None, 32000)
        self.assertEqual(out, 262144 - 240000 - max(m.OUTPUT_MARGIN, 262144 // 256))

    def test_a_prompt_leaving_under_the_floor_never_asks_for_the_full_max_tokens(self):  # review fix: 32000 sent past the window
        prompt = [{"role": "user", "content": "a" * (4 * 261900)}]
        self.assertLessEqual(m.fit_output({"context": 262144}, prompt, None, 32000), m.OUTPUT_FLOOR)
        self.assertEqual(m.fit_output({"context": 262144}, prompt, None, 100), 100)


class ContextClamp(Base):  # T-8911: a loopback model's over-long prompt is trimmed by section priority, the criteria kept
    BRIEF = ("# T-1 a title\n\n## Raw request\nDo the thing.\n\n## Log\n" + "log line\n" * 2500 + "\n## Docs impact\n"
             + "docs " * 1000 + "\n## Acceptance criteria\n- [ ] the criteria hold :: python3 x\n")

    def posts(self, f):
        return [s[3] for s in f.seen if s[0] == "POST"]

    def test_context_clamp_trims_by_section_priority_and_keeps_criteria(self):
        f = self.fake((200, oa_reply("ok"), None))
        p = dict(self.profile(f), context=4096)
        self.assertGreater(m.prompt_tokens([{"role": "user", "content": self.BRIEF}]), 4096)
        self.assertEqual(m.complete(p, [{"role": "user", "content": self.BRIEF}])["text"], "ok")
        sent = self.posts(f)[0]["messages"]
        self.assertLessEqual(m.prompt_tokens(sent), 4096 - min(2048, 4096 // 4))
        body = sent[-1]["content"]
        self.assertIn("## Acceptance criteria\n- [ ] the criteria hold :: python3 x", body)
        self.assertIn("Do the thing.", body)
        self.assertNotIn("## Log", body, "the lowest priority section goes first")
        self.assertIn("## Docs impact", body, "and only as much as the window needs: the next section stays")

    def test_context_clamp_unchanged_for_hosted_in_window_and_unknown_window(self):
        msgs = [{"role": "user", "content": self.BRIEF}]
        hosted = {"name": "h", "kind": "openai", "base_url": "https://api.example.com/v1", "model": "m", "context": 4096}
        self.assertIs(m.clamp(hosted, msgs, 2048), msgs)
        loop = {"name": "l", "kind": "openai", "base_url": "http://127.0.0.1:9/v1", "model": "m", "context": 10 ** 6}
        self.assertIs(m.clamp(loop, msgs, 2048), msgs, "in its window: sent as asked")
        self.assertIs(m.clamp(dict(loop, context=None), msgs, 2048), msgs, "unknown window")
        short = [{"role": "user", "content": "hi"}]
        self.assertIs(m.clamp(dict(loop, context=64), short, 2048), short)
        f = self.fake((200, oa_reply("ok"), None))
        self.assertEqual(m.complete(dict(self.profile(f), context=8192), msgs)["text"], "ok")
        self.assertEqual(self.posts(f)[0]["messages"][-1]["content"], self.BRIEF)


class Profiles(Base):
    def write_models(self, data):
        with open(os.path.join(self._tmp.name, "models.json"), "w") as f:
            json.dump(data, f)

    def test_named_profile_from_models_json(self):
        self.write_models({"profiles": {"mine": {"kind": "anthropic", "base_url": "http://h/v1", "model": "c",
                                                 "key_env": "FM_TEST_KEY"}}})
        p = m.resolve("mine")
        self.assertEqual(p["name"], "mine")
        self.assertEqual(p["kind"], "anthropic")
        self.assertEqual(p["model"], "c")
        self.assertEqual(set(p), {"name", "kind", "base_url", "model", "key_env", "context", "tools"})

    def test_models_json_default_beats_local_and_keys(self):
        local = self.fake((200, {"data": [{"id": "llama"}]}, None))
        m.LOCAL = [("ollama", local.url)]
        os.environ["OPENAI_API_KEY"] = "k"
        self.write_models({"default": "mine", "profiles": {"mine": {"base_url": "http://h/v1", "model": "x"}}})
        self.assertEqual(m.resolve()["name"], "mine")

    def test_local_switch_lists_no_loopback_model_and_its_verb_writes_the_flag(self):
        # T-5504: the user's "stop running the local models here" held only until the hourly night found Ollama again
        local = self.fake((200, {"data": [{"id": "qwen"}]}, None))
        m.LOCAL = [("ollama", local.url)]
        self.write_models({"profiles": {"loop": {"base_url": "http://127.0.0.1:8080/v1", "model": "small"},
                                        "box": {"base_url": "https://gpu.example.com/v1", "model": "big", "own": True}}})
        self.assertFalse(m.local_off())
        self.assertIn("ollama", [p["name"] for p in m.profiles()])
        flag = os.path.join(self._tmp.name, "local-models-off")
        import contextlib
        import io
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            mu.cmd_models(type("A", (), {"words": ["local", "off"], "codex": False})())
        self.assertTrue(os.path.exists(flag), "the flag sits beside models.json, machine-local")
        self.assertIn("local models here: off", out.getvalue())
        self.assertTrue(m.local_off())
        names = [p["name"] for p in m.profiles()]
        self.assertNotIn("ollama", names, "no loopback server is probed")
        self.assertNotIn("loop", names, "no loopback profile from models.json")
        self.assertIn("box", names, "an own remote box (JARVIS) stays")
        self.assertEqual(set(m.configured()[1]), {"box"})
        with self.assertRaises(m.ModelError):
            m.resolve("loop")
        self.assertEqual(m.embedding_profiles(local.url), [])
        self.assertEqual(m.systemone_profiles(local.url), [])
        self.write_models({"default": "loop", "profiles": {
            "loop": {"base_url": "http://127.0.0.1:8080/v1", "model": "small"},
            "box": {"base_url": "https://gpu.example.com/v1", "model": "big", "own": True}}})
        self.assertIsNone(m.configured()[0], "a default served here isn't the default while the switch is on")
        os.environ["OPENAI_API_KEY"] = "k"
        self.assertNotEqual(m.resolve()["name"], "loop", "a default served here falls to the next choice")
        self.write_models({"default": "openai", "profiles": {}})
        self.assertEqual(m.configured()[0], "openai", "a built-in default isn't touched by the switch")
        self.write_models({"default": "ollama", "profiles": {}})
        self.assertNotEqual(m.resolve()["name"], "ollama")
        with contextlib.redirect_stdout(io.StringIO()):
            mu.cmd_models(type("A", (), {"words": ["local", "on"], "codex": False})())
        self.assertFalse(os.path.exists(flag))
        self.assertFalse(m.local_off())
        os.environ["FOREMAN_NO_LOCAL_MODELS"] = "1"
        self.assertTrue(m.local_off(), "the tests' env switch still works")

    def test_local_beats_keyed_cloud(self):
        local = self.fake((200, {"data": [{"id": "qwen"}, {"id": "other"}]}, None))
        m.LOCAL = [("dead", "http://127.0.0.1:9/v1"), ("lmstudio", local.url)]
        os.environ["OPENAI_API_KEY"] = "k"
        p = m.resolve()
        self.assertEqual((p["name"], p["model"], p["base_url"], p["key_env"]), ("lmstudio", "qwen", local.url, None))
        self.assertEqual(local.seen[0][:2], ("GET", "/v1/models"))

    def test_first_keyed_cloud_without_local(self):
        os.environ["GROQ_API_KEY"] = "k"
        os.environ["GEMINI_API_KEY"] = "k"
        p = m.resolve()
        self.assertEqual((p["name"], p["key_env"]), ("groq", "GROQ_API_KEY"))
        os.environ["ANTHROPIC_API_KEY"] = "k"
        p = m.resolve()
        self.assertEqual((p["name"], p["kind"]), ("anthropic", "anthropic"))

    def test_gemini_goes_through_its_openai_endpoint(self):
        os.environ["GEMINI_API_KEY"] = "k"
        p = m.resolve("gemini")
        self.assertEqual(p["kind"], "openai")
        self.assertIn("generativelanguage.googleapis.com", p["base_url"])
        self.assertTrue(p["base_url"].endswith("/openai"))

    def test_nothing_available_raises(self):
        with self.assertRaises(m.ModelError):
            m.resolve()

    def test_unknown_name_raises(self):
        with self.assertRaises(m.ModelError):
            m.resolve("nope")

    def test_broken_models_json_raises_naming_it(self):
        with open(os.path.join(self._tmp.name, "models.json"), "w") as f:
            f.write("{nope")
        with self.assertRaises(m.ModelError) as cm:
            m.resolve()
        self.assertIn("models.json", str(cm.exception))

    def test_resolve_stops_probing_at_the_first_local_answer(self):
        a = self.fake((200, {"data": [{"id": "one"}]}, None))
        b = self.fake((200, {"data": [{"id": "two"}]}, None))
        m.LOCAL = [("ollama", a.url), ("vllm", b.url)]
        self.assertEqual(m.resolve()["model"], "one")
        self.assertEqual(b.seen, [])

    def test_broken_local_replies_are_skipped(self):
        cut = self.fake((200, '{"data": [', {"Content-Length": "500"}))
        deep = self.fake((200, "[" * 200000, None))
        listy = self.fake((200, [1], None))
        m.LOCAL = [("a", cut.url), ("b", deep.url), ("c", listy.url)]
        os.environ["OPENAI_API_KEY"] = "k"
        self.assertEqual(m.resolve()["name"], "openai")

    def test_bad_profile_fields_name_models_json(self):
        for bad in ({"kind": "cohere"}, {"tools": "yes"}, {"key_env": 5}, {"context": "big"},
                    {"price": 3}, {"price": {"in": -1}}, {"price": {"in": True}}, {"price": {"per": 1}}):  # T-1357
            self.write_models({"profiles": {"p": dict({"base_url": "http://h/v1", "model": "x"}, **bad)}})
            with self.assertRaises(m.ModelError, msg=bad) as cm:
                m.resolve("p")
            self.assertIn("models.json", str(cm.exception))

    def test_anthropic_default_model(self):
        os.environ["ANTHROPIC_API_KEY"] = "k"
        self.assertEqual(m.resolve("anthropic")["model"], "claude-sonnet-5-5")

    def test_local_server_with_no_models_is_skipped(self):
        empty = self.fake((200, {"data": []}, None))
        odd = self.fake((200, {"data": 5}, None))
        m.LOCAL = [("ollama", empty.url), ("vllm", odd.url)]
        os.environ["OPENAI_API_KEY"] = "k"
        self.assertEqual(m.resolve()["name"], "openai")

    def test_profiles_lists_configured_keyed_and_local(self):
        local = self.fake((200, {"data": [{"id": "llama"}]}, None))
        m.LOCAL = [("ollama", local.url)]
        os.environ["OPENAI_API_KEY"] = "k"
        self.write_models({"profiles": {"mine": {"base_url": "http://h/v1", "model": "x"}}})
        self.assertEqual([p["name"] for p in m.profiles()], ["mine", "ollama", "openai"])


class Newest(unittest.TestCase):  # T-3742: the newest, most capable model by default
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self._old = os.environ.get("FOREMAN_HOME")
        os.environ["FOREMAN_HOME"] = self.home = os.path.join(self._tmp.name, "fh")
        os.makedirs(self.home)
        self.addCleanup(lambda: os.environ.__setitem__("FOREMAN_HOME", self._old) if self._old else os.environ.pop("FOREMAN_HOME", None))

    def test_target_alias(self):
        m = mu
        t = m.target_model
        self.assertEqual(t(None), "best")
        for cur in ("opus", "default", "inherit", "claude-opus-4-8", "claude-fable-5-1", "best"):
            self.assertEqual(t(cur), "best", cur)
        self.assertEqual(t("claude-sonnet-4-6"), "sonnet")
        self.assertEqual(t("claude-haiku-4-5-20251001"), "haiku")
        for kept in ("sonnet", "haiku", "opus[1m]", "opusplan", "arn:aws:bedrock:us-east-1:1:x"):
            self.assertEqual(t(kept), kept, "a deliberate choice stays")
        self.assertEqual(t("claude-opus-4-8[1m]"), "opus[1m]")
        self.assertEqual(t("claude-opus-4-8", pin="claude-opus-4-1"), "claude-opus-4-1", "a pin wins")

    def test_settings_default_on_and_off_and_pin(self):
        m = mu
        self.assertTrue(m.newest_on())
        self.assertIsNone(m.pinned())
        m.set_newest(False)
        self.assertFalse(m.newest_on())
        m.set_newest(True)
        m.set_pin("sonnet")
        self.assertEqual(m.pinned(), "sonnet")
        self.assertEqual(m.apply_newest({"model": "opus"}), {"model": "sonnet", "switchModelsOnFlag": True})
        m.set_pin(None)
        self.assertIsNone(m.pinned())

    def test_apply_newest_is_idempotent_and_off_changes_nothing(self):
        m = mu
        s = m.apply_newest({"model": "claude-opus-4-8", "theme": "dark"})
        self.assertEqual(s, {"model": "best", "theme": "dark", "switchModelsOnFlag": True})
        self.assertEqual(m.apply_newest(dict(s)), s)
        self.assertEqual(m.apply_newest({"switchModelsOnFlag": False}), {"model": "best", "switchModelsOnFlag": True})
        m.set_newest(False)
        self.assertEqual(m.apply_newest({"model": "claude-opus-4-8"}), {"model": "claude-opus-4-8"})

    def test_rank_orders_family_then_version(self):
        m = mu
        r = m.model_rank
        self.assertGreater(r("claude-fable-5-1"), r("claude-opus-5"))
        self.assertGreater(r("claude-opus-5"), r("claude-opus-4-8"))
        self.assertGreater(r("claude-opus-4-1"), r("claude-sonnet-5"))
        self.assertGreater(r("claude-sonnet-4"), r("claude-haiku-5"))
        self.assertIsNone(r("gpt-5"))

    def test_codex_takes_the_top_listed_model_unless_pinned_or_off(self):
        m = mu
        cx = os.path.join(self._tmp.name, ".codex")
        os.makedirs(cx)
        cfg = os.path.join(cx, "config.toml")
        with open(cfg, "w") as f:
            f.write('model = "gpt-5"\n[projects."/x"]\ntrust_level = "trusted"\n')
        with open(os.path.join(cx, "models_cache.json"), "w") as f:
            json.dump({"models": [{"slug": "gpt-5", "priority": 3, "visibility": "list"},
                                  {"slug": "gpt-6", "priority": 1, "visibility": "list"},
                                  {"slug": "gpt-7-hidden", "priority": 0, "visibility": "hide"}]}, f)
        self.assertEqual(m.codex_newest(cx), "gpt-5 -> gpt-6")
        self.assertEqual(helpers.read_text(cfg), 'model = "gpt-6"\n[projects."/x"]\ntrust_level = "trusted"\n')
        self.assertIsNone(m.codex_newest(cx), "second run: nothing to change")
        m.set_pin("gpt-5", codex=True)
        with open(cfg, "w") as f:
            f.write('model = "gpt-5"\n')
        self.assertIsNone(m.codex_newest(cx), "pinned")
        m.set_pin(None, codex=True)
        m.set_newest(False)
        self.assertIsNone(m.codex_newest(cx), "off")
        m.set_newest(True)
        self.assertIsNone(m.codex_newest(os.path.join(self._tmp.name, "nope")), "no Codex here")
        with open(os.path.join(cx, "models_cache.json"), "w") as f:
            f.write("{not json")
        self.assertIsNone(m.codex_newest(cx), "an odd cache changes nothing")

    def test_codex_follows_new_versions_of_the_chosen_model_and_never_swaps_it(self):  # T-3741: it now runs at every Stop
        from unittest import mock
        cx = os.path.join(self._tmp.name, "elsewhere")
        os.makedirs(cx)
        cfg = os.path.join(cx, "config.toml")

        def moves(cur, *slugs):
            with open(cfg, "w") as f:
                f.write(f'model = "{cur}"\n')
            with open(os.path.join(cx, "models_cache.json"), "w") as f:
                json.dump({"models": [{"slug": s, "priority": i, "visibility": "list"} for i, s in enumerate(slugs)]}, f)
            return mu.codex_newest(cx)
        self.assertIsNone(moves("gpt-5-mini", "gpt-6", "gpt-5", "gpt-5-mini"), "a smaller model chosen by hand stays")
        self.assertEqual(helpers.read_text(cfg), 'model = "gpt-5-mini"\n')
        self.assertEqual(moves("gpt-5-mini", "gpt-6", "gpt-6.1-mini", "gpt-5-mini"), "gpt-5-mini -> gpt-6.1-mini")
        self.assertEqual(moves("gpt-5.2", "gpt-6-mini", "gpt-5.10", "gpt-5.2"), "gpt-5.2 -> gpt-5.10")
        self.assertIsNone(moves("gpt-6", "gpt-5", "gpt-6"), "never to an older version")
        self.assertEqual(moves("gpt-4-mini", "gpt-6", "gpt-6-mini"), "gpt-4-mini -> gpt-6-mini", "gone from the list")
        self.assertEqual(moves("o1", "gpt-6", "gpt-6-mini"), "o1 -> gpt-6", "gone, and so is its family: the top model")
        with open(cfg, "w") as f:
            f.write('model = "gpt-5"\n')
        with mock.patch.dict(os.environ, {"CODEX_HOME": cx}):  # with no folder given: Codex's own, not always ~/.codex
            self.assertEqual(mu.codex_newest(), "gpt-5 -> gpt-6")


class LanCalls(Base):  # T-8995: an own server stays loaded, keeps its prompt prefix, and fails fast when it is down
    MSGS = [{"role": "system", "content": "stable rules"}, {"role": "user", "content": "task"}]
    SCHEMA = {"type": "object", "properties": {"a": {"type": "integer"}}}

    def own(self, f, **kw):
        return {**self.profile(f), "own": True, **kw}

    def posts(self, f):  # the chat bodies sent; an own server is also probed with a GET /models first
        return [s[3] for s in f.seen if s[0] == "POST"]

    def test_keep_alive_on_an_own_ollama_goes_native_and_messages_stay_in_caller_order(self):
        f = self.fake((200, oa_reply("ok"), None))
        m.LOCAL = [("ollama", f.url[:-len("/v1")])]  # the fake is the local Ollama's port: its native API is there
        m.complete(self.own(f), self.MSGS)
        path, body = [(s[1], s[3]) for s in f.seen if s[0] == "POST"][0]
        self.assertEqual(path, "/api/chat", "keep_alive is read only on the native API")
        self.assertEqual(body["keep_alive"], "30m", "the model stays loaded between shadow runs")
        self.assertEqual([x["content"] for x in body["messages"]], ["stable rules", "task"], "caller order kept")
        m.complete(self.own(f, body={"keep_alive": "5m"}), self.MSGS)
        self.assertEqual([s[3] for s in f.seen if s[0] == "POST"][1]["keep_alive"], "5m",
                         "a profile body's own keep_alive wins")

    def test_an_own_server_without_a_key_is_reached_at_its_checked_address_and_through_no_proxy(self):
        """T-5653 review: file text for the user's own server went through the process's proxy, to whatever a name gave later."""
        f = self.fake((200, oa_reply("ok"), None), (200, oa_reply("ok"), None))
        proxied = unittest.mock.patch.object(m._OPENER, "open", side_effect=AssertionError("the opener that takes a proxy"))
        pins, real = [], m._key_opener
        with proxied, unittest.mock.patch.object(m, "_key_opener", side_effect=lambda pin: pins.append(pin) or real(pin)):
            self.assertEqual(m.complete(dict(self.profile(f, key=False), own=True), self.MSGS)["text"], "ok")
        port = int(f.url.split(":")[2].split("/")[0])
        self.assertEqual(pins, [("http", "127.0.0.1", port, ("127.0.0.1",))])

    def test_native_cut_with_thinking_and_no_answer_is_not_an_empty_success(self):
        for requested in (False, True):
            with self.subTest(think=requested):
                reply = {"message": {"content": "", "thinking": "partial notes"}, "done_reason": "length"}
                f = self.fake((200, reply, None))
                m.LOCAL = [("ollama", f.url)]
                with self.assertRaises(m.ModelError) as err:
                    m.complete(self.own(f), self.MSGS, think=requested)
                self.assertTrue(err.exception.reasoning)
                self.assertEqual(err.exception.thought, "partial notes")
                self.assertNotIn("partial notes", str(err.exception))
                self.assertEqual(len(self.posts(f)), 1)

    def test_native_notes_do_not_turn_into_a_tool_argument_or_an_answer(self):
        args = {"file": "notes.md", "content": "keep the argument", "flags": [1, False]}
        msg = {"content": "", "thinking": "partial notes",
               "tool_calls": [{"function": {"name": "write", "arguments": args}}]}
        f = self.fake((200, {"message": msg, "done_reason": "stop"}, None))
        m.LOCAL = [("ollama", f.url)]
        result = m.complete(self.own(f), self.MSGS)
        self.assertEqual(result["stop"], "tool_calls")
        self.assertEqual(result["tool_calls"][0]["args"], args)
        self.assertEqual(result["text"], "")
        self.assertNotIn("partial notes", str(result))

    def test_an_own_server_that_is_not_ollama_gets_cache_prompt_but_no_keep_alive(self):
        f = self.fake((200, oa_reply("ok"), None))
        m.complete(self.own(f), self.MSGS)
        body = self.posts(f)[0]
        self.assertIs(body["cache_prompt"], True, "the server reuses the stable prefix")
        self.assertNotIn("keep_alive", body, "an OpenAI-shaped server does not read keep_alive")

    def test_profile_can_select_native_ollama_on_another_port(self):
        f = self.fake((200, {}, None), (200, {"models": []}, None),
                      (200, {"message": {"content": "ok"}, "done_reason": "stop"}, None))
        m.LOCAL = []
        prof = m._profile("alt", self.own(f, base_url=f.url + "/", ollama_native=True), "test")
        self.assertTrue(m._turn_url(f.url[:-3] + "/api/chat"))
        self.assertFalse(m._turn_url(f.url + "/chat/completions"))
        self.assertEqual(m.complete(prof, self.MSGS, think=False)["text"], "ok")
        self.assertEqual([s[1] for s in f.seen[:3]], ["/v1/models", "/api/ps", "/api/chat"])
        body = self.posts(f)[0]
        self.assertFalse(body["think"])
        self.assertEqual(body["keep_alive"], "30m")
        self.assertNotIn("num_thread", body["options"])

    def test_native_port_override_is_typed_and_only_for_own_openai_profiles(self):
        f = self.fake((200, {}, None))
        for prof in [self.profile(f), self.own(f, kind="anthropic"), self.own(f, ollama_native="false")]:
            with self.assertRaisesRegex(m.ModelError, "ollama_native"):
                m._profile("alt", {"ollama_native": True, **prof}, "test")
        self.assertIsNone(m._ollama_root(dict(self.profile(f), ollama_native=True)))
        m.LOCAL = [("ollama", f.url)]
        self.assertIsNone(m._ollama_root(m._profile("alt", self.own(f, ollama_native=False), "test")))
        self.assertFalse(f.seen)

    def test_both_ports_preserve_options_even_when_the_model_fits(self):
        for custom in (False, True):
            with self.subTest(custom=custom):
                f = self.fake((200, oa_reply(), None))
                m.LOCAL = [] if custom else [("ollama", f.url)]
                conf = self.own(f, body={"logit_bias": {"1": 1}})
                if custom:
                    conf["ollama_native"] = True
                prof = m._profile("alt", conf, "test")
                with unittest.mock.patch.object(m, "_gpu_ollama", return_value=f.url[:-3]):
                    m.complete(prof, self.MSGS)
                self.assertEqual([s[1] for s in f.seen if s[0] == "POST"], ["/v1/chat/completions"])
                self.assertEqual(self.posts(f)[0]["logit_bias"], {"1": 1})
                self.assertNotIn("keep_alive", self.posts(f)[0])

    def test_keep_alive_is_not_sent_to_a_profile_that_is_not_own(self):
        f = self.fake((200, oa_reply("ok"), None))
        m.complete(self.profile(f), self.MSGS)
        body = self.posts(f)[0]
        self.assertNotIn("keep_alive", body)
        self.assertNotIn("cache_prompt", body)

    def test_json_schema_is_sent_and_prose_around_a_reply_is_still_repaired(self):
        prose = 'Sure, here it is: {"a": 4} hope that helps'
        f = self.fake((200, oa_reply(prose), None))
        r = m.complete(self.own(f), self.MSGS, schema=self.SCHEMA)
        self.assertEqual(self.posts(f)[0]["response_format"],
                         {"type": "json_schema", "json_schema": {"name": "action", "schema": self.SCHEMA}})
        self.assertEqual(m.extract_json(r["text"]), {"a": 4})

    def test_lan_down_fails_at_once_after_one_probe_and_is_probed_again_after_ttl(self):
        s = socket.socket()
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
        s.close()  # a closed loopback port: the box is down
        prof = {"name": "t", "kind": "openai", "base_url": f"http://127.0.0.1:{port}/v1", "model": "m1",
                "own": True, "tools": True, "context": 8192}
        m.LAN_VERDICT.clear()
        self.addCleanup(m.LAN_VERDICT.clear)
        probes = unittest.mock.patch.object(m._LOCAL_OPENER, "open", wraps=m._LOCAL_OPENER.open)
        with probes as opened, unittest.mock.patch.object(m, "_post", side_effect=AssertionError("posted")):
            with self.assertRaises(m.ModelError):
                m.complete(prof, self.MSGS)
            with self.assertRaises(m.ModelError):
                m.complete(prof, self.MSGS)
            self.assertEqual(opened.call_count, 1, "one probe for two calls within the TTL")
            for url in list(m.LAN_VERDICT):  # age the verdict past the TTL
                t, up = m.LAN_VERDICT[url]
                m.LAN_VERDICT[url] = (t - m.LAN_TTL - 1, up)
            with self.assertRaises(m.ModelError):
                m.complete(prof, self.MSGS)
            self.assertEqual(opened.call_count, 2, "probed again after the TTL")

    def test_an_own_ollama_with_a_key_the_native_api_drops_stays_on_v1(self):  # T-8995: logit_bias is not lost
        f = self.fake((200, oa_reply("ok"), None))
        m.LOCAL = [("ollama", f.url[:-len("/v1")])]
        m.complete(self.own(f, body={"logit_bias": {"5": 1}}), self.MSGS)
        path, body = [(s[1], s[3]) for s in f.seen if s[0] == "POST"][0]
        self.assertEqual(path, "/v1/chat/completions", "the native API would drop logit_bias")
        self.assertEqual(body["logit_bias"], {"5": 1})
        self.assertNotIn("keep_alive", body, "keep_alive is read only on the native API")

    def test_a_call_that_finds_the_own_box_down_mid_pass_books_no_miss(self):  # T-8995: the row waits for the box
        from sampo import foresight
        s = socket.socket()
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
        s.close()  # the probe said up a moment ago; the box has died since
        d = tempfile.mkdtemp(dir=self._tmp.name)
        with open(os.path.join(d, "meta.json"), "w") as fh:
            json.dump({"sensitive": False}, fh)
        p = types.SimpleNamespace(dir=d, root=d, slug="t")
        m.shadow(p, "intake-type", "fix the parser", "FIX")
        prof = {"name": "t", "kind": "openai", "base_url": f"http://127.0.0.1:{port}/v1", "model": "m1", "own": True}
        m.LAN_VERDICT.clear()
        m.LAN_VERDICT[prof["base_url"]] = (time.monotonic(), True)
        backend = {"name": "t", "local": False, "own": True, "profile": prof}
        self.assertEqual(m.shadow_pass(p, backends=[backend])["answered"], 0)
        self.assertFalse(os.path.exists(os.path.join(d, foresight.PREDICTIONS)), "no miss booked for a box that went down")
        self.assertIs(m.LAN_VERDICT[prof["base_url"]][1], False, "the failed connect marks the box down for the TTL")

    def test_a_json_object_format_on_an_own_ollama_is_kept_as_ollamas_json_mode(self):  # native has no response_format
        f = self.fake((200, oa_reply("ok"), None))
        m.LOCAL = [("ollama", f.url[:-len("/v1")])]
        m.complete(self.own(f, body={"response_format": {"type": "json_object"}}), self.MSGS)
        path, body = [(s[1], s[3]) for s in f.seen if s[0] == "POST"][0]
        self.assertEqual(path, "/api/chat")
        self.assertEqual(body["format"], "json")

    def test_a_refused_connect_is_classed_as_connect(self):  # only this marks an own box down (see _own_post)
        s = socket.socket()
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
        s.close()
        with self.assertRaises(m.ModelError) as got:
            m._post(f"http://127.0.0.1:{port}/v1/models", None, {}, 2, None)
        self.assertTrue(getattr(got.exception, "connect", False), "a refused connect marks the box down")

    def test_an_own_down_box_fails_an_embedding_at_once_too(self):  # embed() shares the one probe per LAN_TTL
        s = socket.socket()
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
        s.close()
        prof = {"name": "t", "kind": "openai", "base_url": f"http://127.0.0.1:{port}/v1", "model": "m1", "own": True}
        with unittest.mock.patch.object(m, "_post", side_effect=AssertionError("posted")):
            with self.assertRaises(m.ModelDown):
                m.embed(prof, ["a"])

    def test_think_false_on_an_own_ollama_stays_native_so_keep_alive_holds(self):
        f = self.fake((200, oa_reply("ok"), None))
        m.LOCAL = [("ollama", f.url[:-len("/v1")])]
        m.complete(self.own(f), self.MSGS, think=False)
        path, body = [(s[1], s[3]) for s in f.seen if s[0] == "POST"][0]
        self.assertEqual(path, "/api/chat")
        self.assertEqual(body["keep_alive"], "30m")

    def test_only_a_refused_connect_marks_an_own_box_down_not_a_slow_reply(self):  # T-8995: a cold load is not down
        prof = {"name": "t", "kind": "openai", "base_url": "http://127.0.0.1:9/v1", "model": "m1", "own": True}
        for connect in (False, True):
            m.LAN_VERDICT.clear()
            err = m.ModelError("timed out", transient=True)
            err.connect = connect
            with unittest.mock.patch.object(m, "_post", side_effect=err):
                with self.assertRaises(m.ModelError):
                    m._own_post(prof, "http://127.0.0.1:9/v1/chat/completions", {}, {}, 1, None)
            self.assertIs(bool(m.LAN_VERDICT), connect, f"connect={connect}")

    def test_a_bad_own_profile_is_no_verdict_on_the_box(self):  # decide() reports it, the pass keeps going
        self.assertTrue(m._reachable({"profile": {"name": "t", "kind": "openai", "base_url": "", "own": True}}))

    def test_an_own_profile_with_a_null_kind_is_gated_as_openai_too(self):  # _complete posts it as openai, so must the gate
        s = socket.socket()
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
        s.close()
        prof = {"name": "t", "kind": None, "base_url": f"http://127.0.0.1:{port}/v1", "model": "m1", "own": True}
        with unittest.mock.patch.object(m, "_post", side_effect=AssertionError("posted")):
            with self.assertRaises(m.ModelDown):
                m.complete(prof, self.MSGS)

    def test_a_down_own_server_leaves_its_shadow_rows_unbooked(self):
        # T-8995 review: a down own server waits; its rows are not each booked as a miss
        import types
        from sampo import foresight
        s = socket.socket()
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
        s.close()  # a closed loopback port: the box is down
        d = tempfile.mkdtemp(dir=self._tmp.name)
        with open(os.path.join(d, "meta.json"), "w") as fh:
            json.dump({"sensitive": False}, fh)
        p = types.SimpleNamespace(dir=d, root=d, slug="t")
        m.shadow(p, "intake-type", "fix the parser", "FIX")
        prof = {"name": "t", "kind": "openai", "base_url": f"http://127.0.0.1:{port}/v1", "model": "m1",
                "own": True, "context": 8192}
        m.LAN_VERDICT.clear()
        self.addCleanup(m.LAN_VERDICT.clear)
        backend = {"name": "t", "local": False, "own": True, "profile": prof}
        with unittest.mock.patch.object(m, "decide", side_effect=AssertionError("asked")):
            self.assertEqual(m.shadow_pass(p, backends=[backend])["answered"], 0)
        self.assertFalse(os.path.exists(os.path.join(d, foresight.PREDICTIONS)), "no miss is booked for a down server")

    def test_lan_probe_never_reaches_a_metadata_address(self):  # T-8995: the URL policy comes before the probe
        prof = {"name": "t", "kind": "openai", "base_url": "http://169.254.169.254/v1", "model": "m1", "own": True}
        m.LAN_VERDICT.clear()
        self.addCleanup(m.LAN_VERDICT.clear)
        with unittest.mock.patch.object(m._LOCAL_OPENER, "open", side_effect=AssertionError("probed")) as opened:
            with self.assertRaises(m.ModelError):
                m.complete(prof, self.MSGS)
        self.assertEqual(opened.call_count, 0)

    def test_no_host_in_lan_code(self):
        import inspect
        import re
        src = "\n".join(inspect.getsource(x) for x in (m._own_extras, m.lan_gate, m._native, m._ollama_root,
                                                       m._native_safe, m._own_post, LanCalls))
        # The link-local block (169.254/16, RFC 3927) is exempt: it holds the cloud metadata address the URL policy
        # refuses, a public constant the policy test must name. It is no user host or LAN address.
        for ip in re.findall(r"\b\d{1,3}(?:\.\d{1,3}){3}\b", src):
            self.assertTrue(ip.startswith("127.") or ip.startswith("169.254."), f"non-loopback address in LAN code: {ip}")
        self.assertNotIn(SECRET, src)
        for host in re.findall(r"https?://([^/'\"\s]+)", src):
            self.assertTrue(host.startswith(("127.0.0.1", "localhost", "169.254.169.254")), f"host in LAN code: {host}")


class OwnAddress(Base):
    """Addresses off this machine, in a class of its own: LanCalls.test_no_host_in_lan_code reads LanCalls and lets none in."""
    def test_an_own_server_off_this_machine_is_pinned_to_its_checked_address(self):
        plain = {"name": "x", "base_url": "http://192.0.2.7/v1"}
        self.assertIsNone(m._check_url(plain, plain["base_url"], None), "another server without a key goes as before")
        self.assertEqual(m._check_url(dict(plain, own=True), plain["base_url"], None), ("http", "192.0.2.7", 80, ("192.0.2.7",)))
        with unittest.mock.patch.object(m, "_model_addresses", return_value=[]), self.assertRaises(m.ModelDown):
            m._check_url(dict(plain, own=True), "http://gone.example.invalid/v1", None)


class OwnServer(Base):
    """T-2494: a server the user owns (models.json "own": true) is asked after loopback and before clouds, and the
    night shadow pass may use it for a plain project, never a sensitive one; TYPESAFE_BASE_URL adds a profile."""
    def project(self, sensitive=False):
        import types
        d = tempfile.mkdtemp(dir=self._tmp.name)
        with open(os.path.join(d, "meta.json"), "w") as f:
            json.dump({"sensitive": sensitive}, f)
        return types.SimpleNamespace(dir=d, root=d, slug="t")

    def models(self, **profiles):
        with open(os.path.join(self._tmp.name, "models.json"), "w") as f:
            json.dump({"profiles": profiles}, f)

    def test_own_is_validated_and_ordered_between_loopback_and_cloud(self):
        self.models(home={"base_url": "https://home.example/llm/v1", "model": "q", "key_env": "LLM_API_KEY", "own": True})
        os.environ["OPENAI_API_KEY"] = "k"  # pragma: allowlist secret
        reg = m.registry()
        self.assertEqual([(b["name"], b["local"], b["own"]) for b in reg][:2], [("home", False, True), ("openai", False, False)])
        self.models(home={"base_url": "https://home.example/llm/v1", "model": "q", "own": "yes"})
        with self.assertRaises(m.ModelError):
            m.registry()

    def test_the_night_pass_uses_an_own_server_for_a_plain_project_never_a_sensitive_one(self):
        f = self.fake((200, oa_reply(json.dumps({"choice": "FIX", "probability": 0.9})), None))
        own = {"name": "home", "local": False, "own": True,
               "profile": {"name": "home", "kind": "openai", "base_url": f.url, "model": "q", "key_env": None, "context": 8192}}
        secret = self.project(sensitive=True)
        m.shadow(secret, "intake-type", "fix the parser", "FIX")
        self.assertEqual(m.shadow_pass(secret, backends=[own])["answered"], 0)
        self.assertEqual(f.seen, [])  # a sensitive project's text never leaves the machine
        plain = self.project()
        m.shadow(plain, "intake-type", "fix the parser", "FIX")
        self.assertEqual(m.shadow_pass(plain, backends=[own])["answered"], 1)

    def test_one_rule_says_which_server_a_projects_text_may_go_to(self):  # T-5653, T-12796: cards and the server pool ask it
        here = {"kind": "openai", "base_url": "http://127.0.0.1:1/v1"}
        mine = {"kind": "openai", "base_url": "https://home.example/v1", "own": True}
        other = {"kind": "openai", "base_url": "https://api.example/v1"}
        plain, secret, broken = self.project(), self.project(sensitive=True), self.project()
        with open(os.path.join(broken.dir, "meta.json"), "w") as f:
            f.write("{")
        for p, want in ((plain, (True, True, False)), (secret, (True, False, False)), (broken, (True, False, False)),
                        (None, (True, False, False))):
            self.assertEqual(tuple(m.project_may_ask(p, x) for x in (here, mine, other)), want, p)

    def test_typesafe_base_url_adds_a_profile_and_names_its_key_only_when_set(self):
        self.assertNotIn("typesafe", [x["name"] for x in m.profiles()])
        os.environ["TYPESAFE_BASE_URL"] = "https://ts.example/v1/"
        got = next(x for x in m.profiles() if x["name"] == "typesafe")
        self.assertEqual((got["base_url"], got["model"], got["key_env"]), ("https://ts.example/v1", "selfjev-4b", None))
        os.environ.update(TYPESAFE_API_KEY="k", TYPESAFE_MODEL="jeff")  # pragma: allowlist secret
        got = next(x for x in m.profiles() if x["name"] == "typesafe")
        self.assertEqual((got["model"], got["key_env"]), ("jeff", "TYPESAFE_API_KEY"))


class Extras(Base):  # T-2893: a profile's body extras, its reasoning switch, and a reply the reasoning ate
    def setUp(self):
        super().setUp()
        m.UNSUPPORTED.clear()  # T-3006: refusals are remembered per profile name, process-wide
        self.addCleanup(m.UNSUPPORTED.clear)

    def test_a_refused_extra_is_not_sent_again_and_only_the_sent_ones_are_blamed(self):  # T-3006
        f = self.fake((400, {"error": "bad"}, None), (200, oa_reply("ok"), None), (200, oa_reply("ok"), None))
        prof = {**self.profile(f), "ruminate_bias": {"1": -1}}
        ask = [{"role": "user", "content": "hi"}]
        m.complete(prof, ask, schema={"type": "object"})
        self.assertEqual(list(m.support(prof)), ["schema"], "bias was never sent, so never blamed")
        m.complete(prof, ask, schema={"type": "object"}, bias=True)
        self.assertEqual(len(f.seen), 3, "one refused call, one retry, then one call: no refuse-and-resend")
        self.assertNotIn("response_format", f.seen[2][3])
        self.assertIn("logit_bias", f.seen[2][3])

    def test_a_thinking_budget_bounds_max_tokens_even_when_the_server_ignores_it(self):  # T-3006
        f = self.fake((200, oa_reply("ok"), None))
        m.complete(self.profile(f), [{"role": "user", "content": "hi"}], max_tokens=16384, think=True, think_budget=512)
        self.assertEqual(f.seen[0][3]["max_tokens"], 512 + m.ANSWER_ALLOWANCE)
    def test_the_test_switch_hides_local_embedders_too(self):  # T-2880: a server on the box is no model in tests
        from unittest import mock
        with mock.patch.dict(os.environ, {"FOREMAN_NO_LOCAL_MODELS": "1"}), \
                mock.patch.object(m, "_tags", side_effect=AssertionError("probed")):
            self.assertEqual(m.embedding_profiles(), [])

    def sent(self, prof, **kw):
        f = self.fake((200, oa_reply("ok"), None))
        prof = {**self.profile(f), **prof}
        m.complete(prof, [{"role": "user", "content": "hi"}], **kw)
        return f.seen[0][3]

    def test_body_extras_and_think_reach_the_request(self):
        body = self.sent({"body": {"top_k": 20, "model": "evil"}, "think": False})
        self.assertEqual(body["top_k"], 20)
        self.assertEqual(body["model"], "m1", "an extra never replaces the request's own keys")
        self.assertEqual(body["chat_template_kwargs"], {"enable_thinking": False})
        body = self.sent({"body": {"chat_template_kwargs": {"enable_thinking": True, "x": 1}}, "think": False})
        self.assertEqual(body["chat_template_kwargs"], {"enable_thinking": True, "x": 1}, "body wins over think")
        self.assertNotIn("chat_template_kwargs", self.sent({}))
        self.assertTrue(self.sent({"think": False}, think=True)["chat_template_kwargs"]["enable_thinking"],
                        "the call's think overrides the profile's")

    def test_reason_arms_reach_the_request_and_unsupported_ones_are_reported(self):  # T-3006
        body = self.sent({"ruminate_bias": {"151667": -5}}, think=True, think_budget=512, bias=True,
                         schema={"type": "object"})
        self.assertEqual(body["thinking_budget_tokens"], 512)
        self.assertEqual(body["logit_bias"], {"151667": -5})
        self.assertEqual(body["response_format"]["json_schema"]["schema"], {"type": "object"})
        m.UNSUPPORTED.clear()
        body = self.sent({}, bias=True)
        self.assertNotIn("logit_bias", body)
        self.assertIn("logit_bias", m.support({"name": "t"}), "no bias set: said, per profile")

    def test_a_server_refusing_the_extras_is_asked_again_without_them_and_remembered(self):  # T-3006
        m.UNSUPPORTED.clear()
        f = self.fake((400, {"error": "unknown field response_format"}, None), (200, oa_reply("ok"), None))
        r = m.complete(self.profile(f), [{"role": "user", "content": "hi"}], schema={"type": "object"})
        self.assertEqual(r["text"], "ok")
        self.assertNotIn("response_format", f.seen[1][3])
        self.assertIn("schema", m.support({"name": "t"}))

    def test_a_budget_spent_on_thinking_closes_it_and_asks_again_with_thinking_off(self):  # T-3006
        eaten = {"choices": [{"message": {"content": ""}, "finish_reason": "length"}], "usage": {}}
        f = self.fake((200, eaten, None), (200, oa_reply("answer"), None))
        r = m.complete(self.profile(f), [{"role": "user", "content": "hi"}], think=True, think_budget=64)
        self.assertEqual(r["text"], "answer")
        self.assertIs(f.seen[1][3]["chat_template_kwargs"]["enable_thinking"], False)

    def test_think_false_reaches_ollama_too(self):
        # T-2928: Ollama's OpenAI API ignores chat_template_kwargs and think; only reasoning_effort none turns it off
        self.assertEqual(self.sent({"think": False})["reasoning_effort"], "none")
        self.assertNotIn("reasoning_effort", self.sent({"think": True}), "reasoning on leaves the server's default")
        self.assertNotIn("reasoning_effort", self.sent({}))
        self.assertEqual(self.sent({"think": False, "body": {"reasoning_effort": "low"}})["reasoning_effort"], "low",
                         "a body that sets it wins")

    def test_an_empty_reply_cut_by_length_names_the_reasoning(self):
        f = self.fake((200, oa_reply("", finish="length"), None))
        with self.assertRaises(m.ModelError) as e:
            m.complete(self.profile(f), [{"role": "user", "content": "hi"}])
        self.assertIn("reasoning used the whole budget", str(e.exception))
        self.assertTrue(e.exception.reasoning, "T-4210: a flag, so no caller matches the message")
        f = self.fake((200, oa_reply("half a sent", finish="length"), None))
        self.assertEqual(m.complete(self.profile(f), [{"role": "user", "content": "hi"}])["text"], "half a sent")

    def test_cut_reply_with_thinking_off_and_no_reasoning_in_it_is_returned_not_raised(self):
        # T-4445: thinking was off and the reply shows none, so the limit cut the answer itself (a long tool call): the
        # caller's own cut-reply handling takes it; "reasoning used the whole budget" would send it the wrong way
        f = self.fake((200, oa_reply("", finish="length"), None))
        r = m.complete(self.profile(f), [{"role": "user", "content": "hi"}], think=False)
        self.assertEqual((r["text"], r["tool_calls"], r["stop"]), ("", [], "length"))

    def test_cut_reply_that_reasoned_although_thinking_was_off_still_names_the_reasoning(self):
        for msg, usage in (({"content": "", "reasoning": "We need to"}, {}),
                           ({"content": "", "reasoning_content": "We need to"}, {}),
                           ({"content": ""}, {"completion_tokens_details": {"reasoning_tokens": 64}})):
            f = self.fake((200, {"choices": [{"message": msg, "finish_reason": "length"}], "usage": usage}, None))
            with self.assertRaises(m.ModelError) as e:
                m.complete(self.profile(f), [{"role": "user", "content": "hi"}], think=False)
            self.assertTrue(e.exception.reasoning)

    def test_an_all_reasoning_reply_keeps_the_thought_it_was_cut_in(self):
        # T-4358: the server hands the reasoning back (message.reasoning, or reasoning_content on others); it was
        # dropped, so a retry started from nothing after minutes of thinking
        for key in ("reasoning", "reasoning_content"):
            with self.subTest(key=key):
                cut = oa_reply("", finish="length")
                cut["choices"][0]["message"].update({"content": None, key: "the tests fail on empty input, so"})
                with self.assertRaises(m.ModelError) as e:
                    m.complete(self.profile(self.fake((200, cut, None))), [{"role": "user", "content": "hi"}])
                self.assertTrue(e.exception.reasoning)
                self.assertEqual(e.exception.thought, "the tests fail on empty input, so")
        with self.assertRaises(m.ModelError) as e:  # a server that returns none, or a shape that is no text
            m.complete(self.profile(self.fake((200, oa_reply("", finish="length"), None))), [{"role": "user", "content": "hi"}])
        self.assertEqual(e.exception.thought, "")
        odd = oa_reply("", finish="length")
        odd["choices"][0]["message"]["reasoning"] = {"tokens": 9}
        with self.assertRaises(m.ModelError) as e:
            m.complete(self.profile(self.fake((200, odd, None))), [{"role": "user", "content": "hi"}])
        self.assertEqual(e.exception.thought, "")
        self.assertEqual(m.ModelError("x").thought, "")

    def test_with_thought_hands_the_end_of_the_thinking_to_the_next_call_as_notes(self):  # T-4358
        msgs = [{"role": "system", "content": "s"}, {"role": "user", "content": "plan it"}]
        out = m.with_thought(msgs, "first the header, then the tests")
        self.assertEqual(msgs, [{"role": "system", "content": "s"}, {"role": "user", "content": "plan it"}], "never changed in place")
        self.assertEqual([x["role"] for x in out], ["system", "user"], "one user turn: some chat templates refuse two in a row")
        self.assertTrue(out[1]["content"].startswith("plan it\n"))
        self.assertIn("first the header, then the tests", out[1]["content"])
        self.assertIn("Do not start over", out[1]["content"])
        self.assertIs(m.with_thought(msgs, ""), msgs)
        self.assertIs(m.with_thought(msgs, "  \n "), msgs)
        self.assertIs(m.with_thought(msgs, None), msgs)
        # after a tool result, or a user turn that is a list of parts, the notes are a turn of their own
        tool = [{"role": "user", "content": "go"}, {"role": "assistant", "content": "", "tool_calls": [{"id": "c1"}]},
                {"role": "tool", "tool_call_id": "c1", "content": "ok"}]
        out = m.with_thought(tool, "it printed ok")
        self.assertEqual([x["role"] for x in out], ["user", "assistant", "tool", "user"])
        self.assertIn("it printed ok", out[-1]["content"])
        parts = [{"role": "user", "content": [{"type": "text", "text": "see"}]}]
        out = m.with_thought(parts, "a picture of a cat")
        self.assertEqual(out[0], parts[0])
        self.assertIn("a picture of a cat", out[1]["content"])
        self.assertIn("so the answer is 4", m.with_thought([], "so the answer is 4")[0]["content"])

    def test_with_thought_keeps_the_end_of_a_long_thought_and_says_it_is_the_end(self):  # T-4358
        long = "A" * m.THOUGHT_KEPT + "\nso: fix slice_page first"
        text = m.with_thought([{"role": "user", "content": "plan it"}], long)[0]["content"]
        self.assertIn("so: fix slice_page first", text, "where the thinking had got to is its end")
        self.assertLess(text.count("A"), m.THOUGHT_KEPT)
        self.assertLess(len(text), m.THOUGHT_KEPT + 600)
        self.assertIn("the end of", text.lower())
        short = m.with_thought([{"role": "user", "content": "plan it"}], "short")[0]["content"]
        self.assertNotIn("the end of", short.lower())

    def test_a_spent_thinking_budget_closes_with_its_own_notes(self):  # T-4358 on T-3006's forced close
        eaten = oa_reply("", finish="length")
        eaten["choices"][0]["message"].update({"content": None, "reasoning": "the bug is the size guard"})
        f = self.fake((200, eaten, None), (200, oa_reply("answer"), None))
        r = m.complete(self.profile(f), [{"role": "user", "content": "hi"}], think=True, think_budget=64)
        self.assertEqual(r["text"], "answer")
        self.assertIs(f.seen[1][3]["chat_template_kwargs"]["enable_thinking"], False)
        self.assertNotIn("the bug is the size guard", json.dumps(f.seen[0][3]["messages"]))
        self.assertIn("the bug is the size guard", f.seen[1][3]["messages"][-1]["content"])

    def test_the_new_profile_keys_are_checked(self):
        for k, v in (("body", []), ("think", "no"), ("slots", 0), ("max_out", True), ("slots", 1.5)):
            with self.subTest(k=k), self.assertRaises(m.ModelError):
                m._profile("x", {"model": "a", k: v}, "t")
        p = m._profile("x", {"model": "a", "body": {"a": 1}, "think": False, "slots": 2, "max_out": 9000}, "t")
        self.assertEqual((p["body"], p["think"], p["slots"], p["max_out"]), ({"a": 1}, False, 2, 9000))

    def test_a_profile_keeps_a_boolean_small_and_refuses_any_other(self):  # T-3974: smith reads profile["small"]
        self.assertIs(m._profile("x", {"model": "a", "small": True}, "t")["small"], True)
        self.assertNotIn("small", m._profile("x", {"model": "a"}, "t"))
        with self.assertRaises(m.ModelError) as e:
            m._profile("x", {"model": "a", "small": "yes"}, "t")
        self.assertIn("small must be true or false", str(e.exception))


class Purposes(unittest.TestCase):  # T-3744: a job goes to a model made for it before scores are compared
    def test_purposes_are_checked(self):
        for bad in ("tools", [], [""], ["a", 5]):
            with self.subTest(bad=bad), self.assertRaises(m.ModelError):
                m._profile("x", {"model": "a", "purposes": bad}, "t")
        self.assertEqual(m._profile("x", {"model": "a", "purposes": ["tools", "structured"]}, "t")["purposes"],
                         ["tools", "structured"])
        self.assertNotIn("purposes", m._profile("x", {"model": "a"}, "t"))

    def test_a_job_only_goes_to_a_model_whose_purposes_include_it(self):
        general, lfm, scenes = {"name": "g"}, {"name": "l", "purposes": ["tools", "structured"]}, \
            {"name": "s", "purposes": ["3d-scenes"]}
        order = [general, scenes, lfm]
        self.assertEqual(m.for_purpose(order, "structured"), [lfm])
        self.assertEqual(m.for_purpose(order, "3d-scenes"), [scenes])
        self.assertEqual(m.for_purpose(order, "agent"), [general], "none matches: today's (general) choice")
        self.assertEqual(m.for_purpose(order, None), [general], "an unlabelled job never lands on a specialist")
        self.assertEqual(m.for_purpose([scenes, lfm], "agent"), [scenes, lfm], "only specialists: nothing to drop")


class RoutingPins(unittest.TestCase):
    """T-3156: Opus is for art and UI work only; Haiku writes the moon ideas and the cards (a local model first, free)."""

    class Brief:
        def __init__(self, title, scope):
            self.title, self.meta = title, {"scope": scope}

        def section(self, name):
            return ""

    def test_cards_go_local_first_then_haiku_never_sonnet_or_opus(self):
        from sampo import cardauthor
        w = cardauthor._writers(None)
        self.assertEqual(w, ["local"] * cardauthor.LOCAL_TRIES + ["haiku"] * cardauthor.PAID_TRIES)
        self.assertTrue(set(w) <= {"local", "haiku"}, w)

    def test_a_moon_idea_that_falls_back_to_the_cloud_is_haiku(self):
        import inspect
        from sampo import moonscale
        src = inspect.getsource(moonscale._ask)
        self.assertIn('else "haiku" if cheap else rune.REVIEW_MODELS[-1]', src)
        self.assertIn('writer in ("haiku", "sonnet")', src)

    def test_only_art_and_ui_briefs_may_take_opus(self):
        from sampo import lanes
        self.assertEqual(lanes.art_purpose(self.Brief("Restyle the UI of the dashboard", ["site/app.css"])), "ui")
        self.assertEqual(lanes.art_purpose(self.Brief("Fix the card writer", ["plugin/lib/sampo/cardauthor.py"])), "")
        self.assertEqual(lanes.art_purpose(self.Brief("Speed up the moon ideas", ["plugin/lib/sampo/moonscale.py"])), "")


def ollama_reply(text="ok", tool_calls=None, done="stop"):
    msg = dict({"role": "assistant", "content": text}, **({"tool_calls": tool_calls} if tool_calls else {}))
    return {"message": msg, "done_reason": done, "prompt_eval_count": 7, "eval_count": 3}


class OllamaThreads(Base):  # T-3588: llama.cpp's CPU threads busy-poll while the GPU works; /v1 drops num_thread
    VRAM = {"name": "m1", "model": "m1", "size": 100, "size_vram": 100}

    def setUp(self):
        super().setUp()
        m._VRAM.clear()  # /api/ps verdicts are kept per (base_url, model), process-wide; a fake's port may come back
        self.addCleanup(m._VRAM.clear)

    def ollama(self, *rows, reply=None):
        f = self.fake((200, {"models": list(rows)}, None), (200, reply or ollama_reply(), None))
        m.LOCAL = [("ollama", f.url)]  # the port Sampo knows Ollama by
        return f

    def test_a_model_wholly_in_vram_is_asked_natively_with_one_thread(self):
        call = {"id": "call_9", "function": {"index": 0, "name": "read", "arguments": {"path": "a.txt"}}}
        f = self.ollama(self.VRAM, reply=ollama_reply("", [call]))
        msgs = [{"role": "user", "content": "read b"},
                {"role": "assistant", "content": "", "tool_calls": [{"id": "c1", "name": "read",
                                                                     "args": {"path": "b"}}]},
                {"role": "tool", "tool_call_id": "c1", "content": "B"}]
        prof = {**self.profile(f, key=False), "think": False, "body": {"temperature": 0.2}}
        r = m.complete(prof, msgs, tools=[TOOL], max_tokens=99, schema={"type": "object"})
        self.assertEqual([s[:2] for s in f.seen], [("GET", "/api/ps"), ("POST", "/api/chat")])
        body = f.seen[1][3]
        self.assertEqual(body["options"], {"num_predict": 99, "num_thread": m.GPU_THREADS, "temperature": 0.2,
                                           "num_ctx": prof["context"]})  # T-3753: the profile's context goes along
        self.assertEqual((body["model"], body["stream"], body["think"], body["format"]),
                         ("m1", False, False, {"type": "object"}))
        self.assertEqual(body["tools"], [TOOL])
        self.assertEqual(body["messages"][1]["tool_calls"],
                         [{"id": "c1", "function": {"name": "read", "arguments": {"path": "b"}}}],
                         "native arguments are an object, not a JSON string")
        self.assertEqual(body["messages"][2], dict(msgs[2], tool_name="read"), "a tool result named by its call")
        self.assertNotIn("tool_name", msgs[2], "the caller's messages are never changed")
        self.assertEqual(r, {"text": "", "tool_calls": [{"id": "call_9", "name": "read", "args": {"path": "a.txt"}}],
                             "usage": {"in": 7, "out": 3}, "stop": "tool_calls"})
        f = self.ollama(self.VRAM)
        prof = {**self.profile(f, key=False), "body": {"options": {"num_thread": 3}}}
        m.complete(prof, msgs[:1], think=True)
        self.assertEqual(f.seen[1][3]["options"]["num_thread"], 3, "a profile's body options win: the calibration knob")
        self.assertNotIn("think", f.seen[1][3], "thinking on is the model's default: think true 400s without thinking")
        m.complete(prof, msgs[:1])
        self.assertEqual([s[:2] for s in f.seen[2:]], [("POST", "/api/chat")], "the ps verdict is reused for PS_TTL")

    def test_a_profile_context_is_sent_as_num_ctx(self):
        # T-3753: with no num_ctx Ollama serves its 2048/4096 default and cuts the prompt (a SWE-bench run's 8.6k-token
        # first prompt on gpu-qwen9, 2026-11-07); the profile's declared context goes with every native call
        msgs = [{"role": "user", "content": "hi"}]
        f = self.ollama(self.VRAM)
        m.complete({**self.profile(f, key=False), "context": 32768}, msgs)
        self.assertEqual(f.seen[1][3]["options"]["num_ctx"], 32768)
        f = self.ollama(self.VRAM)
        m.complete({**self.profile(f, key=False), "context": 32768, "body": {"options": {"num_ctx": 8192}}}, msgs)
        self.assertEqual(f.seen[1][3]["options"]["num_ctx"], 8192, "a profile body's own num_ctx wins")
        for ctx in (None, 0, "32k", True):
            f = self.ollama(self.VRAM)
            m.complete({**self.profile(f, key=False), "context": ctx}, msgs)
            self.assertNotIn("num_ctx", f.seen[1][3]["options"], ctx)

    def test_a_model_seen_wholly_in_vram_stays_native_after_an_eviction(self):
        from unittest import mock
        f = self.fake((200, {"models": [self.VRAM]}, None), (200, ollama_reply(), None),
                      (200, {"models": []}, None), (200, ollama_reply(), None))
        m.LOCAL = [("ollama", f.url)]
        with mock.patch.object(m, "PS_TTL", 0):
            for _ in range(2):
                m.complete(self.profile(f, key=False), [{"role": "user", "content": "hi"}])
        self.assertEqual([s[1] for s in f.seen], ["/api/ps", "/api/chat", "/api/ps", "/api/chat"],
                         "Ollama evicts others before it splits a model that fit: no second reload at default threads")

    def test_a_reply_cut_at_max_tokens_or_without_a_message_reads_as_the_openai_one(self):
        f = self.ollama(self.VRAM, reply=ollama_reply("par", done="length"))
        self.assertEqual(m.complete(self.profile(f, key=False), [{"role": "user", "content": "hi"}])["stop"], "length")
        f = self.ollama(self.VRAM, reply={"error": "boom"})
        with self.assertRaisesRegex(m.ModelError, "no usable choices"):
            m.complete(self.profile(f, key=False), [{"role": "user", "content": "hi"}])

    def test_an_own_ollama_takes_keep_alive_natively_with_or_without_vram(self):
        # T-8995 review: keep_alive is Ollama's native field (the /v1 path drops it), so an own server is asked natively;
        # num_thread only when the model sits wholly in VRAM
        msgs = [{"role": "user", "content": "hi"}]
        for row, threads in ((dict(self.VRAM, size_vram=60), False), (self.VRAM, True)):
            with self.subTest(threads=threads):
                m._VRAM.clear()
                f = self.fake((200, {"data": []}, None), (200, {"models": [row]}, None), (200, ollama_reply(), None))
                m.LOCAL = [("ollama", f.url)]
                m.complete({**self.profile(f, key=False), "own": True}, msgs)
                want = [("GET", "/v1/models"), ("GET", "/api/ps"), ("POST", "/api/chat")]
                self.assertEqual([s[:2] for s in f.seen], want)
                body = f.seen[2][3]
                self.assertEqual(body["keep_alive"], m.KEEP_ALIVE, "the model stays loaded between shadow runs")
                self.assertEqual("num_thread" in body["options"], threads)

    def test_anything_else_keeps_the_openai_path_without_num_thread(self):
        ask = [{"role": "user", "content": "hi"}]
        for why, rows in (("partly in system RAM", [dict(self.VRAM, size_vram=60)]), ("nothing loaded", []),
                          ("not loaded, though another sits wholly in VRAM: a big one would load partly in RAM",
                           [dict(self.VRAM, name="x", model="x")])):
            with self.subTest(why):
                f = self.fake((200, {"models": rows}, None), (200, oa_reply("ok"), None))
                m.LOCAL = [("ollama", f.url)]
                self.assertEqual(m.complete(self.profile(f, key=False), ask)["text"], "ok")
                self.assertEqual(f.seen[1][:2], ("POST", "/v1/chat/completions"))
                self.assertNotIn("options", f.seen[1][3])
        f = self.fake((404, {}, None), (200, oa_reply("ok"), None))
        m.LOCAL = [("ollama", f.url)]
        self.assertEqual(m.complete(self.profile(f, key=False), ask)["text"], "ok", "no /api/ps: not Ollama")
        self.assertEqual(f.seen[1][1], "/v1/chat/completions")
        f = self.fake((200, oa_reply("ok"), None))
        m.LOCAL = [("ollama", "http://127.0.0.1:11434/v1")]
        m.complete(self.profile(f, key=False), ask)
        self.assertEqual([s[:2] for s in f.seen], [("POST", "/v1/chat/completions")], "another port is never probed")
        self.assertIsNone(m._gpu_ollama({**self.profile(f), "base_url": "https://gpu.example.test:11434/v1"}), "remote")
        f = self.fake((200, oa_reply("ok"), None))
        m.LOCAL = [("ollama", f.url)]
        m.complete(self.profile(f, key=False), [{"role": "user", "content": [{"type": "text", "text": "hi"}]}])
        self.assertEqual([s[:2] for s in f.seen], [("POST", "/v1/chat/completions")], "list content: /v1, unprobed")


class LoopbackForms(unittest.TestCase):  # T-5884
    def test_every_spelling_of_this_machine_is_loopback_and_no_other_host_is(self):
        # the local builder skips a loopback profile (a model is never run on this machine): a short or unspecified
        # spelling of the same machine must not pass for a JARVIS host
        for host in ("localhost", "LOCALHOST", "localhost.", "localhost.localdomain", "127.0.0.1", "127.1", "127.0.1",
                     "0.0.0.0", "0", "::", "::1", "[::1]", "::ffff:127.0.0.1", "0x7f.1", "2130706433"):
            self.assertTrue(m.is_loopback(host), host)
        for host in ("", "jarvis", "gpu.example.test", "10.0.0.5", "192.168.1.9", "128.0.0.1", "8.8.8.8", "1.2.3.4.5"):
            self.assertFalse(m.is_loopback(host), host)


class EmbeddedIPv4(unittest.TestCase):  # T-14034: every IPv6 form that carries an IPv4 address is read the same way
    def test_each_spelling_of_the_metadata_address_is_refused(self):
        import ipaddress
        from sampo import ipembed, sandbox
        # 169.254.169.254 in each form: mapped, compatible, NAT64 well-known, NAT64 local-use (64:ff9b:1::/48, bits 48-63
        # and 72-87 hold the address), 6to4
        for spelling in ("::ffff:169.254.169.254", "::a9fe:a9fe", "64:ff9b::a9fe:a9fe", "64:ff9b:1:a9fe:a9:fe00::",
                         "2002:a9fe:a9fe::1", "169.254.169.254"):
            with self.subTest(spelling=spelling):
                ip = ipaddress.ip_address(spelling)
                self.assertEqual(str(ipembed.carried(ip)), "169.254.169.254")
                self.assertTrue(m._metadata_address([ip]), "a metadata target is refused")
                self.assertIn(ipaddress.ip_address("169.254.169.254"), list(sandbox._destinations(ip)))

    def test_nat64_local_use_prefix_carries_its_own_ipv4_address(self):
        import ipaddress
        from sampo import ipembed
        self.assertEqual(str(ipembed.carried(ipaddress.ip_address("64:ff9b:1:c000:2:2100::"))), "192.0.2.33")  # RFC 6052 /48
        self.assertFalse(m._metadata_address([ipaddress.ip_address("64:ff9b:1:c000:2:2100::")]))

    def test_loopback_is_read_through_the_mapped_form_only(self):
        import ipaddress
        from sampo import ipembed
        self.assertTrue(ipembed.mapped(ipaddress.ip_address("::ffff:127.0.0.1")).is_loopback)
        self.assertFalse(ipembed.mapped(ipaddress.ip_address("64:ff9b::7f00:1")).is_loopback,
                         "a NAT64 address reaches another host's loopback, not this one")
        self.assertFalse(m.is_loopback("64:ff9b::7f00:1"))
        self.assertTrue(m.is_loopback("::ffff:127.0.0.1"))


def _ev(event, task, ts, **data):
    return {"event": event, "task": task, "ts": ts, "data": data}


def _builder_lanes(events, n, model, start, findings=0, fixes=0, tag="B", red=(), escalate=()):
    """n shipped lanes of one builder model, one a minute from `start`: each with `findings` reported findings and `fixes`
    pilot_fix rounds; the lanes in `red` went red after merge, those in `escalate` were taken over by sonnet."""
    for i in range(n):
        tid, ts = f"T-{tag}{i:03d}", f"2026-11-{start:02d}T10:{i:02d}:00Z"
        events.append(_ev("lane_builder", tid, ts, model=model, path="x", chars=10))
        events += [_ev("finding", tid, ts, verdict="reported", text=f"MEDIUM f{k}") for k in range(findings)]
        events += [_ev("pilot_fix", tid, ts, round=k + 1, findings=1, ok=True) for k in range(fixes)]
        if i in escalate:
            events.append(_ev("lane_escalate", tid, ts, model="sonnet", why="2 failed rounds"))
        events.append(_ev("lane_merge", tid, ts, train=1))
        if i in red:
            events.append(_ev("lane_red_after_merge", tid, ts, sha="a" * 9, classes=["test_x"]))


class Parity(unittest.TestCase):  # T-6201: Haiku and local output against the earlier Opus/Sonnet lanes, from the ledger alone
    def table(self, events, **kw):
        return m.parity_table(events, **kw)

    def test_queue_report_preserves_all_tiers_and_normalizes_old_rows(self):
        events = [dict(event="run_lane", task=f"T-{i}", data=dict(tier=t, model="haiku"))
                  for i, t in enumerate(["xl", "HUGE", "GIANT", "m", "bad", None])]
        by = m.queue_funnel(events)["by_first_route"]
        self.assertEqual({name: counts["tasks"] for name, counts in by.items()},
                         {"haiku": 6, "haiku/XL": 1, "haiku/HUGE": 1, "haiku/GIANT": 1, "haiku/M": 1, "haiku/?": 2})

    def test_a_stub_ledger_gives_a_row_for_each_of_the_six_roles(self):
        got = self.table([])
        self.assertEqual(tuple(got["roles"]), ("builder", "fixer", "reviewer", "planner", "card writer", "resolver"))
        for role in got["roles"].values():
            self.assertEqual(role["verdicts"], {})  # no lanes: no cell, no verdict to give

    def test_haiku_builders_with_more_findings_than_sonnet_are_under_parity_on_findings(self):
        ev = []
        _builder_lanes(ev, 6, "haiku", 1, findings=2, fixes=1, tag="H")
        _builder_lanes(ev, 6, "sonnet", 2, findings=0, tag="S")
        b = self.table(ev)["roles"]["builder"]
        self.assertEqual((b["cells"]["haiku"]["units"], b["cells"]["opus/sonnet"]["units"]), (6, 6))
        self.assertEqual(b["cells"]["haiku"]["per_unit"]["findings"], 2.0)
        self.assertEqual(b["cells"]["haiku"]["per_unit"]["fix_rounds"], 1.0)
        v = b["verdicts"]["haiku"]
        self.assertEqual(v["verdict"], "under")
        self.assertEqual(v["top"], "findings")
        self.assertIn("fix_rounds", v["worse"])

    def test_equal_lanes_are_at_parity(self):
        ev = []
        _builder_lanes(ev, 6, "haiku", 1, findings=1, tag="H")
        _builder_lanes(ev, 6, "opus", 2, findings=1, tag="O")
        self.assertEqual(self.table(ev)["roles"]["builder"]["verdicts"]["haiku"]["verdict"], "at parity")

    def test_a_cell_under_the_sample_floor_is_thin_not_a_gap(self):
        ev = []
        _builder_lanes(ev, 2, "haiku", 1, findings=9, tag="H")
        _builder_lanes(ev, 8, "sonnet", 2, findings=0, tag="S")
        self.assertEqual(self.table(ev)["roles"]["builder"]["verdicts"]["haiku"]["verdict"], "thin")

    def test_no_sonnet_lanes_is_no_baseline(self):
        ev = []
        _builder_lanes(ev, 8, "haiku", 1, findings=3, tag="H")
        self.assertEqual(self.table(ev)["roles"]["builder"]["verdicts"]["haiku"]["verdict"], "no baseline")

    def test_reds_after_merge_reverts_and_fallbacks_count_against_the_first_builder(self):
        ev = []
        _builder_lanes(ev, 6, "haiku", 1, tag="H", red=(0, 1), escalate=(2,))
        _builder_lanes(ev, 6, "sonnet", 2, tag="S")
        got = self.table(ev, reverted={"T-H003"})["roles"]["builder"]["cells"]["haiku"]
        self.assertEqual((got["reds"], got["reverts"], got["fallbacks"]), (2, 1, 1))

    def test_a_lane_that_never_merged_is_no_shipped_lane(self):
        ev = [_ev("lane_builder", "T-X", "2026-11-01T10:00:00Z", model="haiku")]
        self.assertEqual(self.table(ev)["roles"]["builder"]["cells"], {})

    def test_a_model_the_ledger_lacks_comes_from_the_brief(self):
        ev = [_ev("lane_builder", "T-Y", "2026-11-01T10:00:00Z", path="x"), _ev("lane_merge", "T-Y", "2026-11-01T11:00:00Z")]
        got = self.table(ev, builders={"T-Y": "local"})["roles"]["builder"]["cells"]
        self.assertEqual(list(got), ["local"])

    def test_a_lane_taken_over_by_sonnet_began_on_haiku_even_when_its_brief_now_says_sonnet(self):
        ev = [_ev("lane_builder", "T-E", "2026-11-01T10:00:00Z", path="x"), _ev("lane_escalate", "T-E", "2026-11-01T11:00:00Z",
                                                                                 model="sonnet", why="2 failed rounds"),
              _ev("lane_merge", "T-E", "2026-11-01T12:00:00Z")]
        got = self.table(ev, builders={"T-E": "sonnet"})["roles"]["builder"]["cells"]
        self.assertEqual((list(got), got["haiku"]["fallbacks"]), (["haiku"], 1))

    def test_a_local_run_is_a_class_of_its_own(self):
        ev = []
        _builder_lanes(ev, 6, "local", 1, findings=4, tag="L")
        _builder_lanes(ev, 6, "sonnet", 2, findings=1, tag="S")
        self.assertEqual(self.table(ev)["roles"]["builder"]["verdicts"]["local"]["verdict"], "under")

    def test_a_fix_round_the_pilot_escalated_is_a_sonnet_round_and_the_rest_are_haiku(self):
        ev = []
        for i in range(6):
            tid = f"T-F{i}"
            ev += [_ev("pilot_fix", tid, f"2026-11-01T10:0{i}:00Z", round=1, findings=2, ok=True),
                   _ev("finding", tid, f"2026-11-01T10:0{i}:30Z", verdict="reported", text="LOW x")]
            ev += [_ev("pilot_escalate", tid, f"2026-11-01T11:0{i}:00Z", lens="fix round 2", **{"from": "haiku", "to": "sonnet"}),
                   _ev("pilot_fix", tid, f"2026-11-01T11:0{i}:10Z", round=2, findings=1, ok=True)]
        cells = self.table(ev)["roles"]["fixer"]["cells"]
        self.assertEqual((cells["haiku"]["units"], cells["opus/sonnet"]["units"]), (6, 6))
        self.assertEqual(cells["haiku"]["fix_rounds"], 6)  # each haiku round was followed by another one
        self.assertEqual(cells["opus/sonnet"]["fix_rounds"], 0)

    def test_the_local_reviewer_is_scored_against_claude_on_what_it_missed(self):
        ev = [_ev("local_parity", f"T-R{i}", f"2026-11-01T10:0{i}:00Z", lens="intent", **{"local": "pass", "claude": "changes needed",
                                                                                         "match": False, "claude_findings": 2, "matched": 0})
              for i in range(6)]
        r = self.table(ev)["roles"]["reviewer"]
        self.assertEqual(r["cells"]["local"]["per_unit"]["findings"], 2.0)  # Claude's findings the local read missed
        self.assertEqual(r["cells"]["local"]["fallbacks"], 6)  # a verdict that differs
        self.assertEqual(r["cells"]["opus/sonnet"]["per_unit"]["findings"], 0.0)  # Claude is the reference
        self.assertEqual(r["verdicts"]["local"]["verdict"], "under")

    def test_the_card_writer_is_scored_on_the_cards_the_admit_rules_threw_out(self):
        ev = [_ev("cards_grow", None, "2026-11-01T10:00:00Z", calls=10, kept=3, rejected=7, models={"haiku": 10}),
              _ev("cards_grow", None, "2026-11-02T10:00:00Z", calls=10, kept=9, rejected=1, models={"claude-sonnet-4-5": 10}),
              _ev("cards_author", None, "2026-11-03T10:00:00Z", admitted=2, rejected=0, calls=2)]  # no model: not scored
        cells = self.table(ev)["roles"]["card writer"]["cells"]
        self.assertEqual(cells["haiku"]["per_unit"]["findings"], 0.7)
        self.assertEqual(cells["opus/sonnet"]["per_unit"]["findings"], 0.1)

    def test_planner_and_resolver_say_no_model_is_recorded_when_the_ledger_has_none(self):
        ev = [_ev("task_plan", "T-P", "2026-11-01T10:00:00Z", ac=1, step=1), _ev("resolve_done", "T-P", "2026-11-01T10:00:00Z",
                                                                                 outcome="returned")]
        got = self.table(ev)["roles"]
        for role in ("planner", "resolver"):
            self.assertEqual((got[role]["cells"], got[role]["unclassed"]), ({}, 1), role)

    def test_a_model_the_ledger_names_scores_the_resolver(self):
        ev = [_ev("resolve_done", f"T-Z{i}", f"2026-11-01T10:0{i}:00Z", outcome="exception" if i < 3 else "returned", model="haiku")
              for i in range(6)]
        self.assertEqual(self.table(ev)["roles"]["resolver"]["cells"]["haiku"]["fallbacks"], 3)

    def test_an_uplift_reports_the_lanes_before_and_after_it_and_when_it_is_measured(self):
        ev = []
        _builder_lanes(ev, 6, "haiku", 1, findings=3, tag="H")  # before
        ev.append(_ev("parity_uplift", None, "2026-11-10T00:00:00Z", role="builder", kind="card", name="builder-checks"))
        _builder_lanes(ev, 4, "haiku", 12, findings=1, tag="A")  # after
        _builder_lanes(ev, 6, "sonnet", 2, findings=1, tag="S")
        u = self.table(ev)["uplifts"][0]
        self.assertEqual((u["role"], u["kind"], u["name"]), ("builder", "card", "builder-checks"))
        self.assertEqual((u["before"]["units"], u["after"]["units"]), (6, 4))
        self.assertEqual(u["delta"]["findings"], -2.0)
        self.assertFalse(u["measured"])  # 4 lanes of the next 10
        _builder_lanes(ev, 6, "haiku", 14, findings=1, tag="C")
        self.assertTrue(self.table(ev)["uplifts"][0]["measured"])

    def test_an_uplift_of_a_role_that_is_at_parity_is_still_listed_but_flags_nothing_under(self):
        ev = [_ev("parity_uplift", None, "2026-11-10T00:00:00Z", role="resolver", kind="check", name="x")]
        u = self.table(ev)["uplifts"][0]
        self.assertEqual((u["before"]["units"], u["after"]["units"], u["measured"]), (0, 0, False))

    def test_a_bad_event_row_is_skipped_not_raised(self):
        ev = [None, "x", {"event": "lane_builder"}, {"event": "finding", "data": "no"}, _ev("lane_merge", None, "")]
        self.assertEqual(self.table(ev)["roles"]["builder"]["cells"], {})

    def test_the_gap_reads_the_worst_role_first(self):
        ev = []
        _builder_lanes(ev, 6, "haiku", 1, findings=5, tag="H")
        _builder_lanes(ev, 6, "sonnet", 2, findings=0, tag="S")
        got = self.table(ev)
        self.assertEqual(got["worst"]["role"], "builder")
        self.assertEqual((got["worst"]["model"], got["worst"]["top"]), ("haiku", "findings"))

    def test_the_escalation_rule_is_unchanged_two_haiku_fails_brief_sonnet(self):
        from sampo import lanepilot, lanes
        self.assertEqual(lanes.ESCALATE_ROUNDS, 2)
        self.assertEqual(lanepilot.HAIKU_RUNS, 2)


class BusyWaitLedger(Base):  # T-10447: every call that sleeps on a 429 or a 5xx writes one model_wait ledger event
    def setUp(self):
        super().setUp()
        self.lane = unittest.mock.patch.object(c, "find_project", return_value=types.SimpleNamespace(lane="/lanes/T-10447"))
        self.lane.start()
        self.logged = unittest.mock.patch.object(c, "log_event")
        self.log = self.logged.start()
        self.addCleanup(self.lane.stop)
        self.addCleanup(self.logged.stop)

    def test_429_then_200_logs_one_event_with_seconds_and_endpoint(self):
        f = self.fake((429, {"error": "slow down"}, {"Retry-After": "3"}), (200, oa_reply("ok"), None))
        self.assertEqual(m.complete(self.profile(f), [{"role": "user", "content": "hi"}])["text"], "ok")
        self.assertEqual(self.log.call_count, 1)
        _, event = self.log.call_args.args[:2]
        data = self.log.call_args.kwargs["data"]
        self.assertEqual(event, m.WAIT_EVENT)
        self.assertEqual(data["seconds"], 3.0)
        self.assertEqual(data["retries"], 1)
        self.assertEqual(data["statuses"], [429])
        self.assertEqual(data["lane"], "/lanes/T-10447")
        self.assertTrue(data["endpoint"].startswith(f"http://127.0.0.1:{f.srv.server_address[1]}/v1"), data)
        self.assertNotIn("?", data["endpoint"])

    def test_plain_200_logs_nothing(self):
        f = self.fake((200, oa_reply("ok"), None))
        m.complete(self.profile(f), [{"role": "user", "content": "hi"}])
        self.log.assert_not_called()

    def test_5xx_waits_are_logged_and_a_failed_call_still_logs(self):
        f = self.fake((500, "", None))
        with self.assertRaises(m.ModelError):
            m.complete(self.profile(f), [{"role": "user", "content": "hi"}])
        self.assertEqual(self.log.call_count, 1)
        data = self.log.call_args.kwargs["data"]
        self.assertEqual(data["statuses"], [500])
        self.assertEqual(data["retries"], 2)
        self.assertEqual(data["seconds"], 3.0)  # 1 s, then 2 s (the 5xx backoff)

    def test_no_project_or_failing_ledger_never_fails_the_call(self):
        f = self.fake((429, "", {"Retry-After": "1"}), (200, oa_reply("ok"), None))
        self.log.side_effect = OSError("ledger gone")
        self.assertEqual(m.complete(self.profile(f), [{"role": "user", "content": "hi"}])["text"], "ok")
        with unittest.mock.patch.object(c, "find_project", return_value=None):
            self.log.reset_mock()
            m._note_wait("http://h:8/x?key=SECRET", [(429, 1.0)])
            self.log.assert_not_called()

    def test_endpoint_drops_the_query_string(self):
        self.log.side_effect = None
        m._note_wait("http://h:8/x?key=SECRET", [(429, 1.0)])
        self.assertEqual(self.log.call_args.kwargs["data"]["endpoint"], "http://h:8/x")


class _Opened:
    def __init__(self, body):
        self.body = body

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False

    def read(self, n):
        return self.body


class RetryRoom(Base):  # T-15066: one deadline over all attempts of a call, inside the time its caller gave
    def test_a_5xx_is_not_retried_when_the_next_try_would_end_past_the_callers_time(self):
        calls = []

        class Slow:  # each try takes 0.3 s and answers 500: the caller's room is 1 s
            def open(self, req, timeout=None):
                calls.append(timeout)
                time.sleep(0.3)
                raise urllib.error.HTTPError(req.full_url, 500, "boom", {}, io.BytesIO(b"down"))
        waits = []
        t0 = time.monotonic()
        with self.assertRaises(m.ModelError) as cm:
            m._send_retrying("http://127.0.0.1:9/v1", {"model": "m"}, {}, 1.0, "", waits, Slow())
        took = time.monotonic() - t0
        self.assertEqual(cm.exception.status, 500)
        self.assertEqual(len(calls), 1, "a 1 s backoff after 0.3 s and a 1 s try would end past the room: no retry")
        self.assertEqual(waits, [])
        self.assertLess(took, 1.0, "the whole call stays inside the caller's time")

    def test_a_5xx_retry_that_fits_the_callers_time_still_happens_and_the_tries_share_it(self):
        calls = []

        class Once:  # the first try answers 500 at once; the second answers the reply
            def open(self, req, timeout=None):
                calls.append(timeout)
                if len(calls) == 1:
                    raise urllib.error.HTTPError(req.full_url, 500, "boom", {}, io.BytesIO(b"down"))
                return _Opened(b'{"choices": []}')
        waits = []
        self.assertEqual(m._send_retrying("http://127.0.0.1:9/v1", {"model": "m"}, {}, 10.0, "", waits, Once()), {"choices": []})
        self.assertEqual(waits, [(500, 1.0)])
        self.assertEqual(len(calls), 2)
        self.assertLessEqual(calls[1], calls[0], "the second try gets what is left of the room, not a fresh one")


from helpers import ForemanTestCase  # noqa: E402  (the verb's tests need a project)
from sampo import core as c  # noqa: E402


class ParityVerb(ForemanTestCase):  # T-6201: sampo models parity --json, over a stub ledger
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)

    def log(self, event, task, **data):
        c.log_event(self.p, event, task=task, data=data)

    def test_parity_includes_queue_attrition_and_never_counts_a_route_as_a_launch(self):
        self.log("run_route", "T-0", model="opus")
        self.log("run_route", "T-1", model="haiku")
        self.log("run_lane", "T-1", tier="S")
        self.log("run_lane", "T-2", tier="M", model="haiku")
        for tip in ("a", "a", "b"):
            self.log("pilot_lens", "T-2", tip=tip, verdict="changes needed")
        self.log("run_lane", "T-2", tier="M", model="haiku")
        self.log("resume_escalated", "T-2", model="sonnet")
        self.log("run_lane", "T-2")
        self.log("lane_landed", "T-2,T-3", tasks=["T-2", "T-3"], tip="abc")
        self.log("task_done", "T-1", model="opus")
        got = json.loads(self.fm("models", "parity", "--json").stdout)["queue"]
        self.assertEqual(got["launches"], {"haiku": 3, "sonnet": 1})
        self.assertEqual(got["by_first_route"]["haiku/S"], {"tasks": 1, "close_attempt": 1})
        self.assertEqual(got["by_first_route"]["haiku/M"], dict(tasks=1, reviewed=1, changes_requested=1,
                         haiku_after_two_rejected_tips=1, restarted=1, changed_model=1, landed=1))
        self.log("lane_reopened_by_revert", "T-2")
        self.assertIn("0 landed in window", self.fm("models", "parity").stdout)

    def test_parity_json_is_the_table_of_the_ledger_and_text_names_the_gap(self):
        for i in range(6):
            for model, f in (("haiku", 3), ("sonnet", 0)):
                tid = f"T-{model[0]}{i}"
                self.log("lane_builder", tid, model=model, path="x", chars=1)
                for k in range(f):
                    self.log("finding", tid, verdict="reported", text=f"HIGH {k}")
                self.log("lane_merge", tid, train=1)
        got = json.loads(self.fm("models", "parity", "--json").stdout)
        self.assertEqual(got["roles"]["builder"]["verdicts"]["haiku"]["verdict"], "under")
        self.assertEqual(list(got["roles"]), ["builder", "fixer", "reviewer", "planner", "card writer", "resolver"])
        text = self.fm("models", "parity").stdout
        self.assertIn("builder", text)
        self.assertIn("under", text)

    def test_the_uplift_verb_logs_one_event_and_a_bad_role_is_refused(self):
        out = self.fm("models", "parity", "uplift", "builder", "card", "builder-checks", "--json")
        self.assertEqual(json.loads(out.stdout)["uplift"]["role"], "builder")
        got = json.loads(self.fm("models", "parity", "--json").stdout)
        self.assertEqual([u["name"] for u in got["uplifts"]], ["builder-checks"])
        bad = self.fm("models", "parity", "uplift", "janitor", "card", "x", check=False)
        self.assertEqual(bad.returncode, 2)

    def test_two_failed_rounds_still_brief_sonnet_for_the_next_builder(self):
        from sampo import lanes
        tid = json.loads(self.fm("task", "new", "Escalate S", "--type", "FEATURE", "--tier", "S", "--ac", "ok :: true",
                                 "--step", "s", "--scope", "made.txt", "--json").stdout)["id"]
        b = c.find_brief(self.p, tid)
        for n in (1, 2):
            self.log("finding", tid, verdict="reported", file="a.py", text=f"finding {n}")
            self.log("subagent", tid, agent_type="sampo:builder", agent_id=f"a{n}")
            self.assertEqual(lanes.escalation(self.p, b), (("sonnet", "2 failed rounds on this task's review") if n == 2 else None))


class T4166DefaultEngine(helpers.ForemanTestCase):
    """T-4166: Claude models stay permitted, and the local model is the default engine only where it is served here and its
    parity with Claude is measured on the lanes. Off here, or unmeasured, the default is claude."""

    def setUp(self):
        super().setUp()
        from sampo import core as c
        self.fm("init")
        self.p = c.find_project(self.repo)

    def seed(self, matched, claude, n, lens="correctness", cls="S/FEATURE"):
        from sampo import core as c
        for _ in range(n):
            c.log_event(self.p, "local_parity", data={"lens": lens, "class": cls, "matched": matched,
                                                       "claude_findings": claude})

    def test_t4166_local_off_here_the_default_is_claude_even_with_parity(self):
        self.seed(2, 2, 10)
        with unittest.mock.patch.dict(os.environ, {"FOREMAN_NO_LOCAL_MODELS": "1"}):
            self.assertEqual(m.default_engine(self.p), "claude")

    def test_t4166_local_on_without_measured_parity_the_default_is_still_claude(self):
        with unittest.mock.patch.dict(os.environ, {"FOREMAN_NO_LOCAL_MODELS": ""}):
            self.assertEqual(m.default_engine(self.p), "claude")
            self.seed(2, 2, 4)  # 4 samples: under the window of 10
            self.assertEqual(m.default_engine(self.p), "claude")

    def test_t4166_local_on_with_full_parity_is_the_default(self):
        self.seed(2, 2, 10)
        with unittest.mock.patch.dict(os.environ, {"FOREMAN_NO_LOCAL_MODELS": ""}):
            self.assertEqual(m.default_engine(self.p), "local")

    def test_t4166_one_lens_routed_back_sends_the_default_to_claude(self):
        self.seed(2, 2, 10)
        self.seed(0, 5, 10, lens="maintainer")  # finds none of Claude's: routed back
        with unittest.mock.patch.dict(os.environ, {"FOREMAN_NO_LOCAL_MODELS": ""}):
            self.assertEqual(m.default_engine(self.p), "claude")


class MetadataForms(unittest.TestCase):  # T-11362: a metadata address in every IPv6 carrying form is refused
    def test_T11362_a_metadata_address_carried_in_nat64_6to4_compat_or_mapped_form_is_refused(self):
        import ipaddress
        for form in ("::ffff:169.254.169.254", "64:ff9b::a9fe:a9fe", "2002:a9fe:a9fe::1", "::a9fe:a9fe",
                     "::ffff:100.100.100.200", "64:ff9b::6464:64c8"):
            ip = ipaddress.ip_address(form)
            self.assertTrue(m._metadata_address([ip]), form)
        for form in ("64:ff9b::808:808", "2002:808:808::1", "::ffff:8.8.8.8", "2606:4700::1111"):
            self.assertFalse(m._metadata_address([ipaddress.ip_address(form)]), form)




class ShadowModelIdentity(Base):  # T-10466: a booked answer says which served model made it; a swap splits the tallies
    def setUp(self):
        super().setUp()
        m._SERVED.clear()  # one test's cached identity must not answer another's

    def project(self):
        import types
        d = tempfile.mkdtemp(dir=self._tmp.name)
        with open(os.path.join(d, "meta.json"), "w") as f:
            json.dump({}, f)
        return types.SimpleNamespace(dir=d, root=d, slug="t")

    def test_a_swapped_model_is_served_under_a_new_identity(self):
        digests = {"m1": "aaa", "m2": "bbb"}
        prof = {"name": "near", "kind": "openai", "base_url": "http://127.0.0.1:9/v1", "model": "m1", "key_env": None}
        with unittest.mock.patch.object(m, "_tags", lambda base: [{"name": n, "digest": d} for n, d in digests.items()]):
            first = m.served_identity(prof)
            prof["model"] = "m2"
            second = m.served_identity(prof)
        self.assertEqual((first, second), ("m1@aaa", "m2@bbb"))

    def test_a_hidden_digest_falls_back_to_the_name_and_size(self):
        prof = {"name": "near", "kind": "openai", "base_url": "http://127.0.0.1:9/v1", "model": "m1", "key_env": None}
        with unittest.mock.patch.object(m, "_tags", lambda base: [{"name": "m1", "size": 42}]):
            self.assertEqual(m.served_identity(prof), "m1#42")

    def test_an_untagged_model_matches_the_latest_row_and_an_unknown_is_read_again(self):
        prof = {"name": "near", "kind": "openai", "base_url": "http://127.0.0.1:9/v1", "model": "m1", "key_env": None}
        reads = [[], [{"name": "m1:latest", "digest": "aaa"}]]  # a listing that failed in transit, then the real one
        with unittest.mock.patch.object(m, "_tags", lambda base: reads.pop(0)), \
                unittest.mock.patch.object(m, "_served_file", lambda root: None):
            self.assertIsNone(m.served_identity(prof))  # unknown: not cached
            self.assertEqual(m.served_identity(prof), "m1:latest@aaa")  # the next answer reads the listing again

    def test_a_llama_cpp_server_is_named_by_its_model_path_and_size(self):
        path = os.path.join(self._tmp.name, "model.gguf")
        with open(path, "wb") as fh:
            fh.write(b"12345")
        f = self.fake((200, {"model_path": path}, None))
        prof = {"name": "near", "kind": "openai", "base_url": f.url, "model": "m1", "key_env": None}
        self.assertEqual(m.served_identity(prof), f"{path}#5")

    def test_a_cloud_model_is_named_by_the_model_asked_for_and_no_server_is_read(self):
        prof = {"name": "far", "kind": "openai", "base_url": "https://api.example.com/v1", "model": "gpt-x",
                "key_env": None}
        with unittest.mock.patch.object(m, "_tags", side_effect=AssertionError("a cloud backend asked a local listing")):
            self.assertEqual(m.served_identity(prof), "gpt-x")

    def test_a_local_server_that_names_nothing_has_no_identity(self):
        f = self.fake((200, {"n_ctx": 4096}, None))
        prof = {"name": "near", "kind": "openai", "base_url": f.url, "model": "m1", "key_env": None}
        self.assertIsNone(m.served_identity(prof))

    def test_a_decided_answer_is_booked_with_the_identity_it_was_served_as(self):
        digests = {"m1": "aaa"}
        f = self.fake((200, oa_reply(json.dumps({"choice": "FIX", "probability": 0.9})), None))
        prof = {"name": "near", "kind": "openai", "base_url": f.url, "model": "m1", "key_env": None, "context": 8192}
        p = self.project()
        with unittest.mock.patch.object(m, "_tags", lambda base: [{"name": n, "digest": d} for n, d in digests.items()]):
            m.decide("intake-type", "fix the parser", ["FIX", "FEATURE"], p=p,
                     backends=[{"name": "near", "local": True, "profile": prof}])
            digests, prof["model"] = {"m2": "bbb"}, "m2"  # the endpoint now serves a different model
            m.decide("intake-type", "fix the parser", ["FIX", "FEATURE"], p=p,
                     backends=[{"name": "near", "local": True, "profile": prof}])
        with open(os.path.join(p.dir, "predictions.jsonl"), encoding="utf-8") as fh:
            booked = [json.loads(x) for x in fh]
        self.assertEqual([x["model_id"] for x in booked], ["m1@aaa", "m2@bbb"])

    def test_the_replay_splits_tallies_per_identity_and_the_newest_identity_starts_afresh(self):
        from sampo import foresight
        from sampo import louhi
        p = self.project()
        with open(os.path.join(p.dir, m.SHADOW), "w") as f:
            f.write("".join(json.dumps({"use": "dedupe", "id": f"s{i}", "input": f"pair {i}", "path": "same"}) + "\n"
                            for i in (1, 2, 3)))
        book = (("s1", "same", 0.9, "m1@aaa"), ("s2", "different", 0.7, "m1@aaa"), ("s3", "same", 0.8, "m2@bbb"))
        with open(os.path.join(p.dir, foresight.PREDICTIONS), "w") as f:
            for ref, choice, pr, mid in book:
                f.write(json.dumps({"kind": "decide", "id": f"d-{ref}", "use": "dedupe", "choice": choice,
                                    "probability": pr, "backend": "near", "ref": ref, "ms": 10, "model_id": mid}) + "\n")
        r = louhi.replay_models(p)["dedupe"]
        self.assertEqual((r["model_id"], r["model_n"], r["model_hits"]), ("m2@bbb", 1, 1))  # the newest identity alone
        self.assertEqual({x["model_id"]: (x["model_n"], x["model_hits"]) for x in r["models"]},
                         {"m1@aaa": (2, 1), "m2@bbb": (1, 1)})
        with open(os.path.join(p.dir, foresight.PREDICTIONS), "a") as f:  # a rule's call later is no model answer
            f.write(json.dumps({"kind": "decide", "id": "d-r", "use": "dedupe", "choice": "same", "probability": 1.0,
                                "backend": "rule", "ref": "s1", "ms": 0}) + "\n")
        r = louhi.replay_models(p)["dedupe"]
        self.assertEqual((r["model_id"], r["model_n"]), ("m2@bbb", 1))

    def test_the_identity_is_read_once_for_the_answer_booked_not_for_each_reply_taken(self):
        p = self.project()
        def backend(name, prob):  # below the bar (0.5): taken, not booked; the second clears it
            f = self.fake((200, oa_reply(json.dumps({"choice": "FIX", "probability": prob})), None))
            return {"name": name, "local": True, "profile": {"name": name, "kind": "openai", "base_url": f.url,
                                                             "model": "m1", "slots": 1, "key_env": None, "context": 8192}}
        b1, b2 = backend("first", 0.5), backend("second", 0.9)
        with unittest.mock.patch.object(m, "served_identity", wraps=m.served_identity) as ident:
            r = m.decide("intake-type", "fix it", ["FIX", "FEATURE"], p=p, backends=[b1, b2])
        self.assertEqual((r["backend"], ident.call_count), ("second", 1))
        self.assertEqual(ident.call_args[0][0]["name"], "second")


if __name__ == "__main__":
    unittest.main()
