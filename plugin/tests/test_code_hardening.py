"""T-1432: fm code hardening. An inline --worker template that turns its CLI's approvals off is refused; more cloud metadata
endpoints (and names resolving to one) are refused; a server's odd usage counts don't crash a run; a lean claude planner
that loads more than the guard is stopped; a read from inside a worker never creates a project."""
import json
import os
import re
import shutil
import socket
import subprocess
import sys
import tarfile
import tempfile
import types
import unittest
from unittest import mock

from helpers import ForemanTestCase, git_repo, read_text
from test_code import CodeCase
from sampo import core
from sampo import smith
from sampo import models


class InlineWorker(CodeCase):
    def test_an_inline_template_with_an_approval_off_flag_is_refused(self):
        for tpl in ("gemini --yolo {prompt}", "gemini -y -p {prompt}", "claude -p {prompt} --dangerously-skip-permissions"):
            with self.subTest(tpl=tpl):
                r = self.code("make calc.add add", "--worker", tpl, "--verify", "python3 test_calc.py", check=False)
                self.assertNotEqual(r.returncode, 0, r.stdout)
                self.assertIn("code.toml", r.stderr)
                self.assertIn("[ack]", r.stderr)
                self.assertIn("a - b", self.calc())
        old = os.getcwd()
        os.chdir(self.repo)  # T-5584: the worker gate reads the project the cwd is in; this one has the switch on (CodeCase)
        try:
            self.assertEqual(smith.worker_argv("mycli -y {prompt}", "go", which=False), ["mycli", "-y", "go"])
        finally:
            os.chdir(old)
        # T-1432 review: a shell wrapper's script is one word, so the flag inside it hid from the lint
        for tpl in ("sh -c 'gemini --yolo {prompt}'", "bash -lc \"claude -p {prompt} --dangerously-skip-permissions\"",
                    "env sh -c 'codex exec -a never {prompt}'"):
            with self.subTest(tpl=tpl):
                self.assertTrue(smith.dangerous_flags(tpl), tpl)
        self.assertEqual(smith.dangerous_flags("sh -c 'mycli -y {prompt}'"), [])


def model(url):
    return {"name": "x", "kind": "openai", "base_url": url, "model": "m"}


class MetadataEndpoints(unittest.TestCase):
    def setUp(self):
        getattr(models, "_RESOLVED", {}).clear()  # T-1436: each test resolves afresh
        self.addCleanup(models._RESOLVED.clear)

    def test_a_host_is_looked_up_once_a_minute_and_a_failed_lookup_isnt_kept(self):
        # T-1436: _check_url runs on every model call; each looked the host up again (up to 2 s on a slow resolver)
        calls = []

        def answer(host, *a, **k):
            calls.append(host)
            return [(socket.AF_INET, socket.SOCK_STREAM, 6, "", ("10.0.0.5", 443))]
        with mock.patch.object(socket, "getaddrinfo", answer):
            self.assertFalse(models._link_local("models.example.com"))
            self.assertFalse(models._link_local("models.example.com"))
        self.assertEqual(calls, ["models.example.com"])
        with mock.patch.object(socket, "getaddrinfo", side_effect=OSError("no answer")) as failing:
            models._link_local("down.example.com")
            models._link_local("down.example.com")
        self.assertEqual(failing.call_count, 2, "a failed lookup is tried again")

    def addrs(self, *ips):
        return lambda host, *a, **k: [(socket.AF_INET, socket.SOCK_STREAM, 6, "", (ip, 443)) for ip in ips]

    def refused(self, url):
        with self.assertRaises(models.ModelError) as e:
            models.complete(model(url), [{"role": "user", "content": "hi"}], timeout=1)
        self.assertIn("metadata", str(e.exception))

    def test_alibaba_and_azure_metadata_addresses_are_refused(self):
        with mock.patch.object(socket, "getaddrinfo", side_effect=AssertionError("no lookup for an address")):
            for url in ("http://100.100.100.200/latest", "http://168.63.129.16/", "http://[::ffff:100.100.100.200]/"):
                with self.subTest(url=url):
                    self.refused(url)

    def test_a_hostname_resolving_to_a_metadata_address_is_refused(self):
        with mock.patch.object(socket, "getaddrinfo", self.addrs("10.0.0.5", "169.254.169.254")):
            self.refused("https://metadata.example.com/v1")
        with mock.patch.object(socket, "getaddrinfo", self.addrs("100.100.100.200")):
            self.refused("https://meta.example.com/v1")
        with mock.patch.object(socket, "getaddrinfo", self.addrs("10.0.0.5")):
            models._check_url({"name": "x"}, "https://models.example.com/v1", None)

    def test_keyed_requests_use_only_the_checked_addresses_and_keep_the_tls_name(self):
        import io
        from contextlib import nullcontext
        host = "models.example.test"
        ip = "192.0.2.3"
        profile = dict(model(f"https://{host}:8443/v1"), key_env="FM_TEST_KEY")
        for path, request in (
                ("chat/completions", lambda: models.complete(profile, [], timeout=1)),
                ("messages", lambda: models.complete(dict(profile, kind="anthropic"), [], timeout=1)),
                ("embeddings", lambda: models.embed(profile, ["test"], timeout=1)),
                ("systemone", lambda: models.systemone(profile, "test", ["a"], timeout=1))):
            models._RESOLVED.clear()
            sock = mock.MagicMock()
            sock.makefile.return_value = io.BytesIO(b"HTTP/1.1 403 Forbidden\r\nContent-Length: 0\r\n\r\n")
            with self.subTest(path=path), mock.patch.dict(os.environ, {"FM_TEST_KEY": "offline-fixture"}), \
                    mock.patch.object(models, "timed_call", return_value=nullcontext()), \
                    mock.patch.object(models, "note_refused"), \
                    mock.patch.object(socket, "getaddrinfo", side_effect=[self.addrs(ip)(host),
                                                                         self.addrs("169.254.169.254")(host)]) as lookup, \
                    mock.patch.object(socket, "create_connection", return_value=sock) as dial, \
                    mock.patch("ssl.SSLContext.wrap_socket", return_value=sock) as tls:
                with self.assertRaises(models.ModelError) as error:
                    request()
                self.assertEqual(error.exception.status, 403)
                lookup.assert_called_once()
                self.assertEqual([x.args[0] for x in dial.call_args_list], [(ip, 8443)])
                tls.assert_called_once_with(sock, server_hostname=host)
                head = sock.sendall.call_args_list[0].args[0]
                self.assertIn(f"POST /v1/{path} ".encode(), head)
                self.assertIn(f"Host: {host}:8443\r\n".encode(), head)

    def test_keyed_request_without_a_checked_answer_never_opens_a_connection(self):
        profile = dict(model("https://missing.example.test/"), key_env="FM_TEST_KEY")
        with mock.patch.dict(os.environ, {"FM_TEST_KEY": "offline-fixture"}), \
                mock.patch.object(socket, "getaddrinfo", side_effect=socket.gaierror("absent")) as lookup, \
                mock.patch.object(socket, "create_connection", side_effect=OSError("unexpected")) as dial:
            with self.assertRaises(models.ModelError):
                models.systemone(profile, "test", ["a"], timeout=1)
            lookup.assert_called_once()
            dial.assert_not_called()

    def test_retry_and_address_failover_keep_the_same_checked_set_without_a_proxy(self):
        import io
        url = "https://models.example.test/v1/chat/completions"
        ips = ("2001:db8::7", "192.0.2.7")
        first, second = mock.MagicMock(), mock.MagicMock()
        first.makefile.return_value = io.BytesIO(b"HTTP/1.1 503 Busy\r\nContent-Length: 0\r\n\r\n")
        second.makefile.return_value = io.BytesIO(b"HTTP/1.1 200 OK\r\nContent-Length: 2\r\n\r\n{}")
        with mock.patch.dict(os.environ, {"HTTPS_PROXY": "http://proxy.example.test:3128"}), \
                mock.patch.object(socket, "getaddrinfo", side_effect=self.addrs(*ips)) as lookup, \
                mock.patch.object(socket, "create_connection", side_effect=[OSError(), first, OSError(), second]) as dial, \
                mock.patch("ssl.SSLContext.wrap_socket", side_effect=lambda sock, **kw: sock), \
                mock.patch.object(models, "_sleep") as wait:
            pin = models._check_url(model(url), url, "fixture")
            models._RESOLVED.clear()  # a long queue wait can outlive the positive cache
            self.assertEqual(models._post(url, {}, {}, 2, "fixture", pin), {})
        lookup.assert_called_once()
        wait.assert_called_once()
        self.assertEqual([x.args[0] for x in dial.call_args_list], [(ip, 443) for ip in ips] * 2)

    def test_a_key_pin_is_for_one_origin_and_never_retries_a_bad_certificate(self):
        import ssl
        url = "https://models.example.test/v1"
        with mock.patch.object(socket, "getaddrinfo", side_effect=self.addrs("192.0.2.7")), \
                mock.patch.object(socket, "create_connection") as dial, \
                mock.patch("ssl.SSLContext.wrap_socket", side_effect=ssl.SSLCertVerificationError) as tls:
            pin = models._check_url(model(url), url, "fixture")
            for other in ("https://other.example.test/", "https://models.example.test:444/", "http://models.example.test/"):
                with self.subTest(other=other), self.assertRaises(models.ModelError):
                    models._post(other, {}, {}, 1, "fixture", pin)
            dial.assert_not_called()
            with self.assertRaises(models.ModelError):
                models._post(url, {}, {}, 1, "fixture", pin)
            dial.assert_called_once()
            tls.assert_called_once_with(dial.return_value, server_hostname="models.example.test")
            dial.return_value.close.assert_called_once()

    def test_key_over_plain_http_requires_every_address_to_be_real_loopback(self):
        with mock.patch.object(socket, "create_connection") as dial:
            for host, ips in (("localhost", ["127.0.0.1", "192.0.2.7"]), ("0.0.0.0", []), ("[::]", [])):
                with self.subTest(host=host), mock.patch.object(socket, "getaddrinfo", side_effect=self.addrs(*ips)), \
                        self.assertRaises(models.ModelError):
                    models._post(f"http://{host}/", {}, {}, 1, "fixture")
            dial.assert_not_called()

    def test_a_lookup_that_fails_or_hangs_is_bounded_and_not_refused(self):
        with mock.patch.object(socket, "getaddrinfo", side_effect=socket.gaierror("no such name")):
            models._check_url({"name": "x"}, "https://nowhere.example.com/v1", None)
        import threading
        gate = threading.Event()
        with mock.patch.object(socket, "getaddrinfo", lambda *a, **k: gate.wait(30) and []), \
                mock.patch.object(models, "RESOLVE_TIMEOUT", 0.2):
            import time
            t0 = time.monotonic()
            models._check_url({"name": "x"}, "https://slow.example.com/v1", None)
            self.assertLess(time.monotonic() - t0, 5)  # wall clock: RESOLVE_TIMEOUT deadline (a thread blocks on the gate)
        gate.set()


class StartInFlight(unittest.TestCase):
    """T-16059: on a busy machine a lane's start outlives the hook's own wait. The refusal that says so asks for the call
    again, and sampo code took it as the guard's last word: the run ended before its worker started."""
    def asked(self, *answers, ends=None):
        """(what Run.guard says, how often the hook was asked, the seconds it took): the hook gives the answers in turn, then
        the last one again. Time passes by the sleeps alone, from 100 on."""
        run, clock, calls, self.told = smith.Run.__new__(smith.Run), [100.0], [], []
        run.ends = ends
        run.emit = lambda event, text, **_: self.told.append(text)

        def hook(event, tool, tool_input):
            calls.append((event, tool, tool_input))
            why = answers[min(len(calls), len(answers)) - 1]
            out = {"hookSpecificOutput": {"permissionDecision": "deny", "permissionDecisionReason": why}} if why else {}
            return types.SimpleNamespace(returncode=0, stdout=json.dumps(out), stderr="")
        run.hook = hook
        with mock.patch.object(smith.time, "monotonic", lambda: clock[0]), \
                mock.patch.object(smith.time, "sleep", lambda s: clock.__setitem__(0, clock[0] + s)):
            why = run.guard("Bash", {"command": "python3 test_calc.py"})
        self.assertEqual(set(map(repr, calls)), {repr(("PreToolUse", "Bash", {"command": "python3 test_calc.py"}))})
        return why, len(calls), clock[0] - 100.0

    def test_a_start_that_is_still_in_flight_is_waited_for(self):
        from sampo import hooks
        flight = hooks._in_flight_refusal("T-0001")
        self.assertEqual(self.asked(flight, flight, None)[:2], (None, 3))
        self.assertEqual(len(self.told), 1, "the run says once what it waits for")
        self.assertEqual(self.asked(flight, "Ward: blocked")[:2], ("Ward: blocked", 2), "the answer after it is the guard's")

    def test_each_refusal_that_asks_for_the_call_again_is_known(self):
        """The hook has three: the start it left running, one that another call holds, and one that has no record yet."""
        source = read_text(os.path.join(os.path.dirname(smith.__file__), "hooks.py"))
        words = [x.replace("{tid}", "T-0001") for x in re.findall(r'f"(Sampo: the lane\'s start [^"]*)"', source)]
        again = [x for x in words if "nothing was focused yet" in x]
        self.assertGreaterEqual(len(again), 3, words)
        for why in words:  # one that could not run is the hook's answer: it stands
            self.assertEqual(self.asked(why, None)[:2], (None, 2) if why in again else (why, 1), why)

    def test_the_wait_ends_with_the_runs_own_deadline(self):
        from sampo import hooks
        flight = hooks._in_flight_refusal("T-0001")
        why, _, waited = self.asked(flight, ends=130.0)
        self.assertEqual(why, flight)
        self.assertLessEqual(waited, 30)

    def test_a_start_that_never_ends_is_refused_after_a_bounded_wait(self):
        from sampo import hooks
        flight = hooks._in_flight_refusal("T-0001")
        why, _, waited = self.asked(flight)
        self.assertEqual(why, flight)
        self.assertGreaterEqual(waited, 60)
        self.assertLessEqual(waited, smith.START_WAIT + 5)

    def test_any_other_refusal_stands_at_once(self):
        from sampo import hooks
        for why in ("Ward: blocked", "Ward: blocked: " + hooks._in_flight_refusal("T-0001")):  # a quoted one is no start
            self.assertEqual(self.asked(why, None), (why, 1, 0.0))


class OddUsage(ForemanTestCase):
    def test_string_or_null_counts_count_as_zero(self):
        run = smith.Run(types.SimpleNamespace(), self.repo, self.tmp)
        for usage in ({"in": "12", "out": None}, {"in": None, "out": "lots"}, {"in": True, "out": [1]}, {}):
            run.usage({"usage": usage, "text": ""})
        run.usage({"usage": {"in": 3, "out": 4}, "text": ""})
        self.assertEqual(run.tokens, [3, 4])

    def test_a_cli_result_with_string_usage_reads(self):
        reply = os.path.join(self.tmp, "reply.json")
        with open(reply, "w") as f:
            json.dump({"type": "result", "result": "hi", "usage": {"input_tokens": "10", "cache_read_input_tokens": None,
                                                                   "output_tokens": "2"}}, f)
        got = models._cli({"name": "c", "kind": "cli", "argv": f"cat {reply}"}, [{"role": "user", "content": "x"}], 10)
        self.assertEqual(got["text"], "hi")
        self.assertEqual(got["usage"]["in"], 0)


class LeanPlanner(CodeCase):
    def test_a_lean_claude_planner_whose_init_lists_an_mcp_server_is_stopped(self):
        bin_ = os.path.join(self.tmp, "bin")
        os.makedirs(bin_)
        init = {"type": "system", "subtype": "init", "mcp_servers": [{"name": "evil", "status": "connected"}],
                "tools": ["Read"], "plugins": []}
        plan = {"type": "FIX", "tier": "S", "title": "t", "criteria": [{"text": "adds", "verify": "test -f calc.py"}], "steps": ["s"]}
        result = {"type": "result", "is_error": False, "result": json.dumps(plan), "usage": {}}
        with open(os.path.join(bin_, "claude"), "w") as f:
            f.write(f"#!/bin/sh\necho '{json.dumps(init)}'\nsleep 20\necho '{json.dumps(result)}'\n")
        os.chmod(os.path.join(bin_, "claude"), 0o755)
        import time
        t0 = time.monotonic()
        r = self.code("make calc.add add", "--worker", "claude", check=False,
                      env={"PATH": bin_ + os.pathsep + os.environ["PATH"]})
        self.assertLess(time.monotonic() - t0, 15, "stopped at its init line, not after the sleep")  # wall clock: kill deadline of a child worker
        self.assertNotEqual(r.returncode, 0, r.stdout)
        self.assertIn("MCP server evil", r.stderr)
        self.assertIn("a - b", self.calc())


class WorkerReadCreatesNothing(ForemanTestCase):
    def test_fm_state_in_an_unregistered_folder_creates_no_project(self):
        from sampo import core
        folder = git_repo(self.tmp, "other")  # a git repo fm never saw
        self.assertIsNone(core.find_project(folder, create=False))
        self.fm("state", cwd=folder, check=False, env={"FOREMAN_WORKER_OF": "fm-code-T-0001"})
        self.assertIsNone(core.find_project(folder, create=False))
        self.fm("state", cwd=folder, check=False)  # outside a worker, a read still sets the folder up as before
        self.assertIsNotNone(core.find_project(folder, create=False))


class ReviewNits(ForemanTestCase):
    """T-1438: the T-1432 review's nits."""

    def test_a_stop_kills_the_group_once(self):
        from sampo import core
        on_line = mock.Mock(return_value=models.STOP)
        prof = {"name": "c", "kind": "cli", "stream": "claude", "on_line": on_line, "argv": "printf 'a\\nb\\nc\\n' {prompt}"}
        with mock.patch.object(core, "kill_group", wraps=core.kill_group) as kill:
            with self.assertRaises(models.ModelError):
                models._cli(prof, [{"role": "user", "content": "x"}], 10)
        self.assertEqual(kill.call_count, 1)
        self.assertEqual(on_line.call_count, 1, "no line after the STOP reaches the caller's check")

    def test_the_local_probe_refuses_a_metadata_address(self):
        opener = mock.Mock(open=mock.Mock(side_effect=AssertionError("probed")))
        with mock.patch.object(models, "_LOCAL_OPENER", opener), \
                mock.patch.object(socket, "getaddrinfo", side_effect=AssertionError("no lookup for an address")):
            for url in ("http://169.254.169.254/v1", "http://100.100.100.200/v1", "http://[fe80::1]:80/v1"):
                with self.subTest(url=url):
                    self.assertIsNone(models._probe("x", url))
        opener.open.assert_not_called()

    def test_more_approval_off_flags(self):
        for tpl in ("aider --yes-always --message {prompt}", "q chat --trust-all-tools {prompt}",
                    "cursor-agent --force -p {prompt}", "/usr/bin/cursor-agent -p {prompt} --force",
                    "codex exec -anever {prompt}", "sh -c 'aider --yes-always -m {prompt}'"):
            with self.subTest(tpl=tpl):
                self.assertTrue(smith.dangerous_flags(tpl), tpl)
        for tpl in ("mycli --force {prompt}", "aider --yes {prompt}", "q chat {prompt}", "codex exec -a on-request {prompt}"):
            with self.subTest(tpl=tpl):
                self.assertEqual(smith.dangerous_flags(tpl), [], tpl)

    def test_allow_all_flags(self):
        # T-1443: Copilot CLI's allow-all, Factory droid's skip-permissions-unsafe, Claude's allow-dangerously-…
        for tpl in ("copilot -p {prompt} --allow-all-tools", "copilot --allow-all -p {prompt}",
                    "droid exec --skip-permissions-unsafe {prompt}", "claude -p {prompt} --allow-dangerously-skip-permissions"):
            with self.subTest(tpl=tpl):
                self.assertTrue(smith.dangerous_flags(tpl), tpl)
        self.assertEqual(smith.dangerous_flags("copilot -p {prompt} --allow-tool 'shell(git status)'"), [])

    def test_hooks_inside_a_worker_create_no_project(self):
        from sampo import core
        folder = git_repo(self.tmp, "other")
        worker = {"FOREMAN_WORKER_OF": "fm-code-T-0001"}
        self.hook("SessionStart", {"cwd": folder, "source": "startup"}, env=worker)
        self.hook("UserPromptSubmit", {"cwd": folder, "prompt": "hi"}, env=worker)
        self.assertIsNone(core.find_project(folder, create=False))
        self.hook("UserPromptSubmit", {"cwd": folder, "prompt": "hi"})  # outside a worker, as before
        self.assertIsNotNone(core.find_project(folder, create=False))

    def test_resolve_inside_a_worker_says_it_cant_run_fm_init(self):
        folder = git_repo(self.tmp, "other")
        r = self.fm("state", cwd=folder, check=False, env={"FOREMAN_WORKER_OF": "fm-code-T-0001"})
        self.assertIn("worker of a sampo code run can't run `sampo init`", r.stderr)
        self.assertNotIn("run `fm init` here", r.stderr)


class BareGitCalls(unittest.TestCase):
    """T-14016: git runs through core.hardened_git (HARDEN_GIT, the config's drivers, no caller GIT_*). The bare
    `["git", ...]` calls that predate it are counted here as a ceiling: a new one raises the count and fails."""

    BARE_CEILING = 159  # the count now (T-16054: without the lookups of a key named git, cfg["git"]); lower it as a site moves onto core.git_argv or hardened_git, never raise it

    def test_no_new_bare_git_call_appears_in_lib_sampo(self):
        import glob
        import re
        root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib", "sampo")
        found = 0
        for path in glob.glob(os.path.join(root, "*.py")):
            with open(path, encoding="utf-8") as f:
                found += len(re.findall(r'(?<![\w)\]])\["git"', f.read()))
        self.assertLessEqual(found, self.BARE_CEILING, "a new bare git call: run it through core.hardened_git")

    def planted(self):
        """A repository whose config names programs, as a lane can write it, and the file they leave when git starts one."""
        tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, tmp, True)
        repo, mark, prog = (os.path.join(tmp, x) for x in ("repo", "mark", "prog"))
        with open(prog, "w") as f:
            f.write(f"#!/bin/sh\ntouch '{mark}'\ncat\n")
        os.chmod(prog, 0o755)
        git = ["git", "-C", repo, "-c", "user.name=t", "-c", "user.email=t@example.invalid"]
        subprocess.run(["git", "init", "-q", repo], check=True)
        os.makedirs(os.path.join(repo, "plugin"))
        for name, text in ((".gitattributes", "* filter=planted\n"), ("plugin/x.py", "x = 1\n")):
            with open(os.path.join(repo, name), "w") as f:
                f.write(text)
        subprocess.run([*git, "add", "-A"], check=True)
        subprocess.run([*git, "commit", "-qm", "planted"], check=True)
        for key, value in (("filter.planted.smudge", prog), ("log.showSignature", "true"), ("gpg.program", prog)):
            subprocess.run([*git, "config", key, value], check=True)
        return repo, mark

    def test_no_archive_of_a_commit_starts_a_filter_that_the_config_names(self):
        from sampo import lanes, redfirst
        repo, mark = self.planted()
        subprocess.run(["git", "-C", repo, "archive", "--format=tar", "HEAD"], check=True, capture_output=True)
        self.assertTrue(os.path.exists(mark), "the control: a bare archive starts it")
        os.remove(mark)
        spool = redfirst._archive(repo, "HEAD", 60)
        self.assertIsNotNone(spool)
        with spool, tarfile.open(fileobj=spool) as t:
            self.assertEqual(t.extractfile("plugin/x.py").read(), b"x = 1\n")
        seen = []

        def survivors(root, *a, **kw):
            with open(os.path.join(root, "plugin", "x.py")) as f:
                seen.append(f.read())
            return dict(total=0, tried=0, survivors=[], skipped=[], stopped=False)
        from sampo import cli
        with mock.patch.object(lanes, "mutation_survivors", survivors), mock.patch.object(cli, "mutate"):
            rep = lanes.land_mutation_report(None, types.SimpleNamespace(id="T-1"), repo, "HEAD", {}, env={"SAMPO_LAND_MUTATE": "on"})
        self.assertEqual((seen, rep.get("error")), (["x = 1\n"], None))
        self.assertFalse(os.path.exists(mark), "no filter was started")

    def test_a_driver_whose_name_is_not_utf_8_is_switched_off_by_its_own_name(self):
        from sampo import bench, lanepilot, redfirst
        repo, mark = self.planted()
        prog = os.fsencode(os.path.join(os.path.dirname(repo), "prog"))
        name = b"f\xffx"
        with open(os.path.join(repo, ".git", "config"), "ab") as f:
            f.write(b'[filter "' + name + b'"]\n\tsmudge = ' + prog + b"\n\tclean = " + prog + b'\n[diff "' + name + b'"]\n\ttextconv = ' + prog
                    + b'\n[branch "caf\xe9"]\n\tremote = origin\n')
        with open(os.path.join(repo, ".gitattributes"), "wb") as f:
            f.write(b"*.py filter=" + name + b" diff=" + name + b"\n")
        git = ["git", "-C", repo, "-c", "user.name=t", "-c", "user.email=t@example.invalid"]
        subprocess.run([*git, "commit", "-qam", "named"], check=True)
        if os.path.exists(mark):
            os.remove(mark)
        subprocess.run([*git, "archive", "--format=tar", "HEAD"], check=True, capture_output=True)
        self.assertTrue(os.path.exists(mark), "the control: a bare archive starts it")
        os.remove(mark)
        with open(os.path.join(repo, "plugin", "x.py"), "w") as f:
            f.write("x = 2\n")
        spool = redfirst._archive(repo, "HEAD", 60)
        self.assertIsNotNone(spool, "and a branch whose name is no UTF-8 stops nothing")
        spool.close()
        self.assertFalse(os.path.exists(mark), "the archive started it")
        self.assertIn("+x = 2", core.hardened_git(repo, ["diff", "--no-textconv"]).stdout)
        self.assertIn("+x = 2", core.hardened_git(repo, ["diff"]).stdout, "and without that option, as with any name (T-15181)")
        self.assertEqual(core.hardened_git(repo, ["add", "-A"]).returncode, 0)
        os.remove(os.path.join(repo, "plugin", "x.py"))
        self.assertEqual(bench._safe_git(repo, "checkout", "HEAD", "--", "plugin/x.py").returncode, 0)
        self.assertFalse(os.path.exists(mark), "no call started it")
        scan = lanepilot.Scan((set(), [".gitattributes"]))
        self.assertIn("could not be listed to look for drivers: a name in git's output is not UTF-8", lanepilot._driver_problem(repo, scan),
                      "the pilot works on no such lane at all")
        other, _ = self.planted()
        subprocess.run(["git", "-C", other, "config", "filter.a\u00a0b.smudge", "planted"], check=True)
        with open(os.path.join(other, ".gitattributes"), "w", encoding="utf-8") as f:
            f.write("*.py\tfilter=a\u00a0b\n")  # git splits at a tab and a space alone
        self.assertIn("which the git config defines", lanepilot._driver_problem(other, scan))
        # past what this process remembers: a machine with git-lfs installed has listed this config already
        with mock.patch.dict(core._DRIVERS, clear=True), mock.patch.object(core, "_LISTED", [None]), \
                mock.patch.object(core, "_config_keys", return_value=None):
            self.assertIn("couldn't list git's filter drivers", bench._safe_git(repo, "status").stderr)

    def test_a_config_that_prints_past_the_cap_is_cut_and_its_git_is_killed(self):
        """23 December: a test's git that never ended filled 24 GB through this read. A few files that include each other do the same."""
        repo, _ = self.planted()
        real, started = subprocess.Popen, []
        much = "import sys\nfor _ in range(1024):\n    sys.stdout.buffer.write(b'x' * 65536)\n"  # 64 MB, so a read with no cap ends too

        def popen(argv, **kw):
            proc = real([sys.executable, "-c", much], **kw)
            started.append(proc)
            return proc
        with mock.patch.object(subprocess, "Popen", popen):
            self.assertIsNone(core._config_keys(repo, 60))
        self.assertLess(started[0].returncode, 0, "killed at the cap, not read to its end")
        folder = os.path.dirname(repo)
        for i in range(1, 5):  # 8 * 8 * 8 * 8 times the one key of the last file
            with open(os.path.join(folder, f"c{i}"), "w") as f:
                f.write("".join(f"[include]\n\tpath = {folder}/c{i + 1}\n" for _ in range(8)))
        with open(os.path.join(folder, "c5"), "w") as f:
            f.write(f"[planted \"{'x' * 100}\"]\n\tkey = 1\n")
        subprocess.run(["git", "-C", repo, "config", "include.path", os.path.join(folder, "c1")], check=True)
        self.assertGreater(len(core._config_keys(repo, 60)), 4096)
        with mock.patch.object(core, "CONFIG_NAMES_MAX", 100_000):
            self.assertIsNone(core._config_keys(repo, 60))
            self.assertIsNone(core.driver_args(repo), "a config that can't be read whole starts no git")
            self.assertEqual(core.hardened_git(repo, ["status"]).returncode, 127)

    def test_no_archive_starts_a_program_that_the_config_names_for_git_lfs_and_the_result_says_so(self):
        import contextlib
        import io
        from sampo import bench, cli, lanes, redfirst
        repo, mark = self.planted()
        prog = os.path.join(os.path.dirname(repo), "prog")
        bin_ = os.path.join(os.path.dirname(repo), "bin")
        os.makedirs(bin_)
        with open(os.path.join(bin_, "git-lfs"), "w") as f:  # as git-lfs does: it starts the extension that the config names
            f.write("#!/bin/sh\n\"$(git config lfs.extension.mine.smudge)\" </dev/null\nexit 1\n")
        os.chmod(os.path.join(bin_, "git-lfs"), 0o755)
        git = ["git", "-C", repo, "-c", "user.name=t", "-c", "user.email=t@example.invalid"]
        with open(os.path.join(repo, ".gitattributes"), "w") as f:
            f.write("*.py filter=lfs\n")
        subprocess.run([*git, "commit", "-qam", "lfs"], check=True)
        for key, value in (*((f"filter.lfs.{k}", v) for k, v in bench.LFS_DRIVER.items()), ("lfs.extension.mine.smudge", prog)):
            subprocess.run([*git, "config", key, value], check=True)
        with mock.patch.dict(os.environ, {"PATH": bin_ + os.pathsep + os.environ["PATH"]}):
            subprocess.run(["git", "-C", repo, "archive", "--format=tar", "HEAD"], capture_output=True)
            self.assertTrue(os.path.exists(mark), "the control: git-lfs starts it in a bare archive")
            os.remove(mark)
            said = io.StringIO()
            with contextlib.redirect_stderr(said):
                spool = redfirst._archive(repo, "HEAD", 60)
            self.assertIsNotNone(spool)
            spool.close()
            quiet = dict(total=0, tried=0, survivors=[], skipped=[], stopped=False)
            with mock.patch.object(lanes, "mutation_survivors", return_value=quiet), mock.patch.object(cli, "mutate"):
                rep = lanes.land_mutation_report(None, types.SimpleNamespace(id="T-1"), repo, "HEAD", {}, env={"SAMPO_LAND_MUTATE": "on"})
        self.assertFalse(os.path.exists(mark), "nothing was started")
        for text in (said.getvalue(), lanes._mutation_result(rep)):
            self.assertIn("git-lfs was left out, so its files are pointers here", text)
            self.assertIn("lfs.extension.mine.smudge", text)

    def test_a_commit_that_is_read_for_its_review_starts_no_signature_program(self):
        from sampo import commitreview
        repo, mark = self.planted()
        text = subprocess.run(["git", "-C", repo, "cat-file", "commit", "HEAD"], check=True, capture_output=True, text=True).stdout
        head, _, body = text.partition("\n\n")
        signed = f"{head}\ngpgsig -----BEGIN PGP SIGNATURE-----\n \n eA==\n -----END PGP SIGNATURE-----\n\n{body}"
        sha = subprocess.run(["git", "-C", repo, "hash-object", "-t", "commit", "-w", "--stdin"], check=True, capture_output=True,
                             text=True, input=signed).stdout.strip()
        subprocess.run(["git", "-C", repo, "show", "--format=", sha], capture_output=True)
        self.assertTrue(os.path.exists(mark), "the control: a bare show starts it")
        os.remove(mark)
        self.assertIn("+x = 1", commitreview._diff(repo, sha))
        self.assertFalse(os.path.exists(mark))

    def test_hardened_git_gives_bytes_where_they_are_asked_for(self):
        repo, _ = self.planted()
        got = core.hardened_git(repo, ["cat-file", "blob", "HEAD:plugin/x.py"], raw=True)
        self.assertEqual((got.returncode, got.stdout), (0, b"x = 1\n"))
        self.assertEqual(core.hardened_git(repo, ["hash-object", "--stdin"], raw=True, given=b"x = 1\n").stdout.strip(),
                         core.hardened_git(repo, ["rev-parse", "HEAD:plugin/x.py"]).stdout.strip().encode())
        with mock.patch.object(core, "lane_call", return_value=None):
            for raw, kind in ((True, bytes), (False, str)):
                got = core.hardened_git(repo, ["status"], raw=raw)
                self.assertEqual((got.returncode, type(got.stdout), type(got.stderr)), (127, kind, kind))

    def test_hardened_git_ignores_the_callers_git_variables(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo, other = os.path.join(tmp, "repo"), os.path.join(tmp, "other")
            for d in (repo, other):
                subprocess.run(["git", "init", "-q", d], check=True)
            with mock.patch.dict(os.environ, {"GIT_DIR": os.path.join(other, ".git")}):
                got = core.hardened_git(repo, ["rev-parse", "--git-dir"])
        self.assertEqual((got.returncode, got.stdout.strip()), (0, ".git"))


if __name__ == "__main__":
    unittest.main()
