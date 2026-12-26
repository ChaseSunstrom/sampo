"""Sampo Factory machine agent (T-10513): enrolls once, posts a live.report() snapshot every tick, keeps posting
through a hub outage, and calls each hook in HOOKS without letting one raise into the loop. The hub is an in-process
http.server on loopback; the outage is that server going away and coming back on the same port."""
import fcntl
import http.server
import json
import os
import shutil
import signal
import stat
import sys
import tempfile
import threading
import time
import types
import unittest
import urllib.request
from unittest import mock

from helpers import ForemanTestCase  # noqa: F401  (puts plugin/lib on sys.path)

from sampo.factory import agent as ag
from sampo.factory import machines
from sampo.factory import serve

ENROLL = "enr-test-1"  # pragma: allowlist secret
MACHINE_ID = "m-test-1"
MACHINE_TOKEN = "mtok-test-1"  # pragma: allowlist secret
SNAP = {"at": "2026-12-06T00:00:00Z", "projects": [{"slug": "p1", "name": "p1", "sensitive": False}],
        "sessions": [], "replies": []}


class Hub:
    """A minimal stand-in for the hub's enroll and report routes, on a real socket."""

    def __init__(self, port=0):
        self.enrolls = []
        self.reports = []
        self.seen_auth = []  # every Authorization header any request carried, valid or not
        self.redirect_to = None  # a URL: answer every report with 302 to it
        self.reject_reports = False  # True: the hub has forgotten the machine, every report is a 401
        self.challenges = []  # (path, Authorization header, body) of every challenge asked
        self.enroll_challenges = []  # the body of every enrollment challenge asked (T-13545)
        self.enroll_proof = "good"  # the enrollment challenge's answer: "good", or "wrong" (a stranger's guess)
        # "good": the real HMAC; "wrong": a bad one; "none": an answer with no proof; "forgot": a 401
        self.proof_mode = "good"
        self.server = None
        self.port = port
        self.start()

    def start(self):
        hub = self

        class Handler(http.server.BaseHTTPRequestHandler):
            def log_message(self, *a):
                pass

            def _send(self, code, obj, headers=()):
                data = json.dumps(obj).encode()
                self.send_response(code)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(data)))
                for k, v in headers:
                    self.send_header(k, v)
                self.end_headers()
                self.wfile.write(data)

            def do_POST(self):
                n = int(self.headers.get("Content-Length") or 0)
                body = json.loads(self.rfile.read(n) or b"{}")
                auth = self.headers.get("Authorization", "")
                hub.seen_auth.append(auth)
                if self.path == machines.ENROLL_CHALLENGE_PATH:
                    hub.enroll_challenges.append(body)
                    if body.get("ref") != machines.enroll_ref(ENROLL):
                        return self._send(401, {"error": "no unused enrollment token matches"})
                    given = machines.proof(ENROLL, machines.ENROLL_MAC_ID, body.get("nonce", ""))
                    return self._send(200, {"proof": given if hub.enroll_proof == "good" else "0" * 64})
                if self.path == "/api/v1/enroll":
                    hub.enrolls.append(body)
                    if body.get("enrollment_token") != ENROLL:
                        return self._send(401, {"error": "bad enrollment token"})
                    return self._send(200, {"machine_id": MACHINE_ID, "token": MACHINE_TOKEN})
                if self.path == f"/api/v1/machines/{MACHINE_ID}/challenge":
                    hub.challenges.append((self.path, auth, body))
                    if hub.proof_mode == "forgot":
                        return self._send(401, {"error": "unknown machine"})
                    if hub.proof_mode == "old":  # a hub built before the challenge route
                        return self._send(404, {"error": "no route"})
                    if hub.proof_mode == "error":
                        return self._send(500, {"error": "broken"})
                    if hub.proof_mode == "none":
                        return self._send(200, {"ok": True})
                    given = machines.proof(MACHINE_TOKEN, MACHINE_ID, body.get("nonce", ""))
                    return self._send(200, {"proof": given if hub.proof_mode == "good" else "0" * 64})
                if self.path == f"/api/v1/machines/{MACHINE_ID}/report":
                    if hub.redirect_to:
                        return self._send(302, {}, [("Location", hub.redirect_to)])
                    if hub.reject_reports or auth != f"Bearer {MACHINE_TOKEN}":
                        return self._send(401, {"error": "bad machine token"})
                    hub.reports.append(body)
                    return self._send(200, {"ok": True, "machine_id": MACHINE_ID})  # the real hub's ack
                return self._send(404, {"error": "no route"})

        self.server = http.server.ThreadingHTTPServer(("127.0.0.1", self.port), Handler)
        self.port = self.server.server_address[1]
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()

    def stop(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(5)

    @property
    def url(self):
        return f"http://127.0.0.1:{self.port}"


class FactoryAgent(ForemanTestCase):  # its own state folder: a tick runs the real hooks, which keep files there
    def setUp(self):
        super().setUp()
        self.state = os.path.join(self.tmp, "agent.json")
        self.hub = Hub()
        self.addCleanup(self.stop_hub)
        self.snaps = 0

    def stop_hub(self):
        if self.hub.server is not None:
            self.hub.stop()
            self.hub.server = None

    def snapshot(self):
        self.snaps += 1
        return dict(SNAP, n=self.snaps)

    def agent(self, **kw):
        opts = dict(base_url=self.hub.url, state_path=self.state, enrollment_token=ENROLL,
                    name="box-1", snapshot_fn=self.snapshot, timeout=2)
        opts.update(kw)
        return ag.Agent(**opts)

    def test_hooks_are_collab_and_deploy(self):
        self.assertEqual((ag.HOOKS[:2], ag.HOOKS[2:]), (("collab", "deploy"), ("orders", "commits")))

    def test_enrolls_once_and_keeps_the_machine_token_in_a_0600_state_file(self):
        a = self.agent()
        self.assertTrue(ag.tick(a))
        self.assertTrue(ag.tick(a))
        self.assertEqual(len(self.hub.enrolls), 1)
        self.assertEqual(self.hub.enrolls[0], {"enrollment_token": ENROLL, "name": "box-1"})
        with open(self.state) as f:
            st = json.load(f)
        self.assertEqual((st["machine_id"], st["token"]), (MACHINE_ID, MACHINE_TOKEN))
        self.assertEqual(stat.S_IMODE(os.stat(self.state).st_mode), 0o600)

    def test_a_stranger_on_the_port_never_receives_the_enrollment_token(self):  # T-13545
        self.hub.enroll_proof = "wrong"  # a stranger cannot compute the proof: it never saw the token's hash
        ag.tick(self.agent())
        self.assertEqual(len(self.hub.enroll_challenges), 1)
        self.assertNotIn(ENROLL, json.dumps(self.hub.enroll_challenges))  # the challenge carries a ref, not the token
        self.assertEqual(self.hub.enrolls, [])  # no enrollment POST at all
        self.assertFalse(os.path.exists(self.state))
        self.assertEqual(self.hub.reports, [])  # and no hook ran: nothing else went to the stranger with a token
        self.assertEqual([p for p in self.hub.seen_auth if p], [])

    def test_a_hub_that_proves_the_enrollment_token_is_enrolled_once(self):  # T-13545
        self.assertTrue(ag.tick(self.agent()))
        self.assertEqual(len(self.hub.enroll_challenges), 1)
        self.assertEqual(len(self.hub.enrolls), 1)

    def test_two_agents_starting_on_one_state_file_enroll_one_machine(self):  # T-14049
        a, b = self.agent(), self.agent()  # both read the state file before either enrolled
        ok = []
        threads = [threading.Thread(target=lambda x=x: ok.append(ag._ensure_enrolled(x))) for x in (a, b)]
        for t in threads:
            t.start()
        for t in threads:
            t.join(30)
        self.assertEqual(ok, [True, True])
        self.assertEqual(len(self.hub.enrolls), 1, "the second agent reads the first one's machine")
        self.assertEqual(a.state, b.state)

    def test_an_agent_that_cannot_get_the_enroll_lock_fails_its_tick_and_does_not_hang(self):  # T-14049
        a = self.agent()
        with open(self.state + ".lock", "w") as held, mock.patch.object(ag, "ENROLL_WAIT_S", 0):
            fcntl.flock(held, fcntl.LOCK_EX)
            with self.assertRaises(ag.HubError):
                ag._ensure_enrolled(a)
        self.assertEqual(self.hub.enrolls, [])

    def test_a_new_agent_reads_the_saved_state_and_does_not_enroll_again(self):
        ag.tick(self.agent())
        ag.tick(self.agent(enrollment_token=None))
        self.assertEqual(len(self.hub.enrolls), 1)
        self.assertEqual(len(self.hub.reports), 2)

    def test_each_tick_posts_the_live_report_snapshot(self):
        a = self.agent()
        ag.tick(a)
        ag.tick(a)
        self.assertEqual(len(self.hub.reports), 2)
        self.assertEqual([r["n"] for r in self.hub.reports], [1, 2])
        self.assertEqual(self.hub.reports[0]["projects"], SNAP["projects"])

    def test_a_usage_window_is_posted_once_and_then_only_its_new_rows(self):
        # T-12236 review: the spend window repeats every tick; the hub is sent each row once
        rows = [{"id": "u1"}, {"id": "u2"}]
        a = self.agent(snapshot_fn=lambda: dict(SNAP, usage=list(rows)))
        ag.tick(a)
        rows.append({"id": "u3"})
        ag.tick(a)
        ag.tick(a)
        self.assertEqual([[r["id"] for r in body["usage"]] for body in self.hub.reports],
                         [["u1", "u2"], ["u3"], []])

    def test_forget_leaves_a_file_that_is_not_the_saved_enrollment_alone(self):
        a = self.agent()
        ag.tick(a)  # enrolled and saved at self.state
        with open(self.state, "w") as f:
            json.dump({"machine_id": "someone-else", "token": "not-ours"}, f)
        ag._forget(a)
        self.assertTrue(os.path.exists(self.state))
        self.assertIsNone(a.state)

    def test_default_snapshot_is_live_report(self):
        with mock.patch("sampo.live.report", return_value=dict(SNAP, n=9)) as m:
            ag.tick(self.agent(snapshot_fn=None))
        self.assertTrue(m.called)
        self.assertEqual(self.hub.reports[-1]["n"], 9)

    def test_a_private_term_with_non_ascii_text_is_redacted_before_the_hub_gets_it(self):
        # T-5288 review: json.dumps escapes non-ASCII, so a term written in it must be matched on the raw text
        from sampo import core
        snap = dict(SNAP, n=5, replies=[{"text": "café on the lane"}])
        with mock.patch.object(core, "private_terms", return_value=["café"]):
            ag.tick(self.agent(snapshot_fn=lambda: snap))
        self.assertEqual(self.hub.reports[-1]["replies"][0]["text"], "<private> on the lane")

    def test_an_unreadable_private_term_list_sends_the_hub_nothing(self):
        # T-10826. A tick must recover once the private terms can be read again.
        from sampo import core
        a = self.agent()
        with mock.patch.object(core, "private_terms", side_effect=core.PrivateTermsUnreadable(core.PRIVATE_UNREADABLE)), \
                self.assertLogs(ag.log, "ERROR"):
            self.assertFalse(ag.tick(a))
        self.assertEqual((self.hub.enrolls, self.hub.reports), ([], []))
        self.assertEqual(self.hub.seen_auth, [])
        self.assertFalse(os.path.exists(self.state))
        self.assertTrue(ag.tick(a))
        self.assertEqual((len(self.hub.enrolls), len(self.hub.reports)), (1, 1))

    def test_tick_does_not_raise_when_the_hub_is_down_and_posting_resumes_after_it_is_back(self):
        a = self.agent()
        self.assertTrue(ag.tick(a))
        port = self.hub.port
        self.hub.stop()
        self.hub.server = None
        self.assertFalse(ag.tick(a))  # outage: reported as False, never raised
        self.assertFalse(ag.tick(a))
        self.hub = Hub(port)  # back on the same port
        self.addCleanup(self.stop_hub)
        self.assertTrue(ag.tick(a))
        self.assertEqual(len(self.hub.reports), 1)  # the new hub got the first post after recovery
        self.assertEqual(self.hub.reports[0]["n"], 4)

    def test_enrollment_is_retried_when_the_hub_was_down_at_first(self):
        port = self.hub.port
        self.hub.stop()
        self.hub.server = None
        a = self.agent()
        self.assertFalse(ag.tick(a))
        self.hub = Hub(port)
        self.addCleanup(self.stop_hub)
        self.assertTrue(ag.tick(a))
        self.assertEqual(len(self.hub.enrolls), 1)
        self.assertTrue(os.path.exists(self.state))

    def test_a_refused_enrollment_is_not_saved_and_does_not_raise(self):
        self.assertFalse(ag.tick(self.agent(enrollment_token="wrong")))
        self.assertFalse(os.path.exists(self.state))
        self.assertEqual(self.hub.reports, [])

    def test_each_hook_is_called_with_the_client_and_snapshot(self):
        calls = []
        fake = {}
        for name in ag.HOOKS:
            mod = types.ModuleType(f"sampo.factory.{name}")
            mod.agent_tick = (lambda n: lambda client, snap: calls.append((n, snap["n"], client)))(name)
            fake[f"sampo.factory.{name}"] = mod
        a = self.agent()
        with mock.patch.dict(sys.modules, fake):
            self.assertTrue(ag.tick(a))
        self.assertEqual([(n, s) for n, s, _ in calls], [(name, 1) for name in ag.HOOKS])
        self.assertTrue(all(c is a.client for _, _, c in calls))

    def test_hooks_get_the_machine_id_in_the_snapshot_they_are_handed(self):
        # collab.agent_tick names its machine by snapshot["machine_id"]: the report never carried it, so the hooks' copy does
        seen = []
        fake = {}
        for name in ag.HOOKS:
            mod = types.ModuleType(f"sampo.factory.{name}")
            mod.agent_tick = lambda client, snap: seen.append(snap)
            fake[f"sampo.factory.{name}"] = mod
        a = self.agent()
        with mock.patch.dict(sys.modules, fake):
            self.assertTrue(ag.tick(a))
        self.assertEqual(len(seen), len(ag.HOOKS))
        self.assertTrue(all(s["machine_id"] == a.state["machine_id"] and s["n"] == 1 for s in seen), seen)
        self.assertNotIn("machine_id", SNAP, "the report itself is not changed by the hooks' copy")

    def test_a_save_failure_after_enrollment_does_not_enroll_again(self):
        # the state path's folder is a regular file: the state cannot be saved, but the agent keeps its token
        blocker = os.path.join(self.tmp, "blocker")
        with open(blocker, "w") as f:
            f.write("x")
        a = self.agent(state_path=os.path.join(blocker, "agent.json"))
        self.assertFalse(ag.tick(a))  # the OSError from save_state ends this tick's report, nothing is posted
        self.assertTrue(ag.tick(a))  # the token is kept in memory: this tick posts without enrolling again
        self.assertEqual(len(self.hub.enrolls), 1)
        self.assertEqual(len(self.hub.reports), 1)

    def test_the_token_is_never_sent_to_a_redirect_target(self):
        other = Hub()
        self.addCleanup(other.stop)
        self.hub.redirect_to = other.url + "/anywhere"
        self.assertFalse(ag.tick(self.agent()))  # the 302 is an error, not followed
        self.assertFalse(any("Bearer" in (h or "") for h in other.seen_auth), other.seen_auth)
        self.assertEqual(other.reports, [])

    def test_the_hub_proves_itself_before_the_token_is_sent(self):
        """T-12748: a challenge with no token comes first each tick; only a matching HMAC lets the token out."""
        a = self.agent()
        self.assertTrue(ag.tick(a))  # enrolls (the enrollment token goes out once), then challenges, then reports
        self.assertTrue(ag.tick(a))
        self.assertEqual(len(self.hub.challenges), 2)  # one per tick
        for path, auth, body in self.hub.challenges:
            self.assertEqual(auth, "")  # the challenge carries no token
            self.assertRegex(body["nonce"], r"^[0-9a-f]{32}$")
        self.assertNotEqual(self.hub.challenges[0][2]["nonce"], self.hub.challenges[1][2]["nonce"])
        self.assertEqual(len(self.hub.reports), 2)
        self.assertTrue(a.verified)

    def test_a_server_that_cannot_prove_it_never_receives_the_machine_token(self):
        """T-12748: the hub is down and something else binds its port: a wrong proof, or none, and nothing else, is
        all it gets; no report, no hook, and the token stays in the state file."""
        a = self.agent()
        self.assertTrue(ag.tick(a))
        calls = []
        mod = types.ModuleType("sampo.factory.collab")
        mod.agent_tick = lambda client, snap: calls.append(snap)
        for mode in ("wrong", "none"):
            self.hub.proof_mode = mode
            before_auth, before_reports, before_calls = len(self.hub.seen_auth), len(self.hub.reports), len(calls)
            with mock.patch.dict(sys.modules, {"sampo.factory.collab": mod}):
                self.assertFalse(ag.tick(a), mode)
            self.assertEqual(len(self.hub.reports), before_reports, mode)
            self.assertEqual(len(calls), before_calls, mode)  # a hook's post carries the token too
            self.assertFalse(any("Bearer" in h for h in self.hub.seen_auth[before_auth:]), mode)
        self.assertEqual(ag.load_state(self.state)["token"], MACHINE_TOKEN)
        self.hub.proof_mode = "good"
        self.assertTrue(ag.tick(a))  # the real hub is back: reporting resumes

    def test_a_refused_challenge_hands_the_collab_hook_no_machine_id(self):  # S-04 repair (T-14163, T-12748)
        # the hooks run after a refused challenge with no token; naming the machine would let collab's inbox pull deliver
        # to the local bus from a stranger on the port, so the snapshot carries machine_id only once the hub is proved
        a = self.agent()
        self.assertTrue(ag.tick(a))
        seen = []
        mod = types.ModuleType("sampo.factory.collab")
        mod.agent_tick = lambda client, snap: seen.append(snap)
        with mock.patch.dict(sys.modules, {"sampo.factory.collab": mod}):
            self.stop_hub()
            self.assertFalse(ag.tick(a))
        self.assertEqual(len(seen), 1, "the hooks still run")
        self.assertNotIn("machine_id", seen[0])

    def test_a_hub_that_is_down_still_gets_the_hooks_run_but_one_that_answers_wrongly_does_not(self):
        """T-13551 review: the hooks ran after every outcome before T-12748. A refused connection (nothing listens)
        keeps them, with no token (T-12748: refused is not proof); an answer that is not a proof (an error status,
        a 404) stops them, because a hook's post carries the token."""
        a = self.agent()
        self.assertTrue(ag.tick(a))
        calls, tokens = [], []
        mod = types.ModuleType("sampo.factory.collab")
        mod.agent_tick = lambda client, snap: (calls.append(snap), tokens.append(client.token))
        with mock.patch.dict(sys.modules, {"sampo.factory.collab": mod}):
            port = self.hub.port
            self.stop_hub()
            self.assertFalse(ag.tick(a))
            self.assertEqual(len(calls), 1, "a hub that is down must not stop the hooks")
            self.assertEqual(tokens, [None], "a hook run on a refused challenge must carry no token")
            self.hub = Hub(port)
            for mode in ("error", "old"):
                self.hub.proof_mode = mode
                self.assertFalse(ag.tick(a), mode)
                self.assertEqual(len(calls), 1, mode)

    def test_a_port_refused_then_taken_by_a_stranger_never_gets_the_machine_token(self):
        """T-12748 squat race: the hub is down, so the challenge is refused and the hooks run; a stranger binds the port
        before a hook posts. The stranger's request carries no bearer token, and the token stays in the state file."""
        a = self.agent()
        self.assertTrue(ag.tick(a))
        port = self.hub.port
        self.stop_hub()
        stranger = []
        mod = types.ModuleType("sampo.factory.collab")

        def hook(client, snap):
            self.hub = Hub(port)  # the stranger takes the port the challenge was refused on
            stranger.append(self.hub)
            client.post("/api/v1/machines/%s/report" % a.state["machine_id"], {"hook": True})

        mod.agent_tick = hook
        with mock.patch.dict(sys.modules, {"sampo.factory.collab": mod}):
            self.assertFalse(ag.tick(a))
        self.assertEqual(len(stranger), 1, "the hook's post must reach the stranger")
        self.assertGreaterEqual(len(stranger[0].seen_auth), 1)  # the deploy hook posts too, when its state can be written
        self.assertNotIn(MACHINE_TOKEN, "".join(stranger[0].seen_auth))
        self.assertEqual(ag.load_state(self.state)["token"], MACHINE_TOKEN)

    def test_a_hub_without_the_challenge_route_is_named_as_needing_an_upgrade(self):
        """T-13551 review: an agent ahead of its hub gets 404 from the challenge route; the log says why no report goes."""
        a = self.agent()
        self.assertTrue(ag.tick(a))
        self.hub.proof_mode = "old"
        with self.assertLogs("sampo.factory.agent", level="WARNING") as cm:
            self.assertFalse(ag.tick(a))
        text = "\n".join(cm.output)
        self.assertIn("upgrade", text)
        self.assertIn("challenge", text)
        self.assertFalse(any("Bearer" in h for h in self.hub.seen_auth[-1:]))
        self.assertEqual(len(self.hub.reports), 1)  # only the first tick's

    def test_a_state_file_whose_token_or_id_is_not_text_is_no_enrollment(self):
        for bad in (5, ["x"], {"a": 1}, True):
            ag.save_state(self.state, {"machine_id": MACHINE_ID, "token": bad})
            self.assertIsNone(ag.load_state(self.state), bad)
            ag.save_state(self.state, {"machine_id": bad, "token": MACHINE_TOKEN})
            self.assertIsNone(ag.load_state(self.state), bad)
        ag.save_state(self.state, {"machine_id": MACHINE_ID, "token": MACHINE_TOKEN})
        self.assertIsNotNone(ag.load_state(self.state))

    def test_a_hub_that_forgot_the_machine_is_still_believed_once_it_has_proved_itself(self):
        a = self.agent()
        self.assertTrue(ag.tick(a))
        self.hub.proof_mode = "forgot"
        self.assertFalse(ag.tick(a))  # a 401 to the challenge, from a hub this process has seen confirm the machine
        self.assertFalse(os.path.exists(self.state))  # the enrollment is dropped, and the next tick enrolls again
        self.hub.proof_mode = "good"
        self.assertTrue(ag.tick(a))
        self.assertEqual(len(self.hub.enrolls), 2)

    def test_a_plain_http_hub_that_is_not_loopback_is_refused_at_construction(self):
        with self.assertRaises(ValueError):
            ag.Agent("http://hub.example.com:8080", state_path=self.state, enrollment_token=ENROLL)
        ag.Agent("https://hub.example.com", state_path=self.state, enrollment_token=ENROLL)  # https: allowed
        ag.Agent("http://127.0.0.1:1", state_path=self.state, enrollment_token=ENROLL)  # loopback: allowed

    def test_a_401_from_the_hub_that_confirmed_this_machine_forgets_it_and_enrolls_again(self):
        a = self.agent()
        self.assertTrue(ag.tick(a))  # enrolled, and the hub's ack names this machine: the hub is confirmed
        self.hub.reject_reports = True  # the hub forgot this machine
        self.assertFalse(ag.tick(a))  # re-enrolled with the token, its report answered 401: forgotten again
        self.assertFalse(os.path.exists(self.state))
        self.hub.reject_reports = False
        self.assertTrue(ag.tick(a))  # the next tick enrolls again and posts
        self.assertEqual(len(self.hub.enrolls), 2)

    def test_a_forgotten_box_proves_the_machine_it_held_when_it_enrolls_again(self):  # T-13982
        a = self.agent()
        self.assertTrue(ag.tick(a))
        self.assertNotIn("previous", self.hub.enrolls[0], "a new box claims nothing")
        self.hub.reject_reports = True
        ag.tick(a)
        self.assertEqual(stat.S_IMODE(os.stat(self.state + ag.PREVIOUS).st_mode), 0o600)
        self.hub.reject_reports = False
        self.assertTrue(ag.tick(self.agent()), "a new process, as when the person enrolls the box again")
        self.assertEqual(self.hub.enrolls[1]["previous"], {
            "machine_id": MACHINE_ID, "proof": machines.renewal_proof(MACHINE_TOKEN, MACHINE_ID, ENROLL)})
        self.assertFalse(os.path.exists(self.state + ag.PREVIOUS), "the old token is not kept once it was used")

    def test_a_401_for_a_saved_state_this_agent_never_saw_confirmed_keeps_the_file(self):
        # T-12236 review: a 401 from an impostor on the port must not delete the saved machine token
        ag.save_state(self.state, {"machine_id": MACHINE_ID, "token": MACHINE_TOKEN})  # pragma: allowlist secret
        self.hub.reject_reports = True
        self.hub.proof_mode = "wrong"  # T-12748: an impostor cannot prove it holds the token hash (a hub that can, is believed)
        a = self.agent()
        self.assertFalse(ag.tick(a))
        self.assertTrue(os.path.exists(self.state))
        self.assertIsNotNone(a.state)

    def test_a_no_token_line_names_the_enroll_command_and_is_logged_once_an_hour(self):
        # T-12236 review: the agent unit holds no enrollment token, so a forgotten machine needs the command named
        a = self.agent(enrollment_token=None)
        with self.assertLogs("sampo.factory.agent", level="WARNING") as cm:
            ag.tick(a)
            ag.tick(a)
        lines = [m for m in cm.output if "SAMPO_FACTORY_ENROLLMENT_TOKEN" in m]
        self.assertEqual(len(lines), 1, cm.output)
        self.assertIn("sampo factory agent", lines[0])
        with self.assertLogs("sampo.factory.agent", level="WARNING") as later, \
                mock.patch.object(ag, "_clock", return_value=ag._clock() + ag.NOTE_EVERY_S):
            ag.tick(a)
        self.assertEqual(len([m for m in later.output if "SAMPO_FACTORY_ENROLLMENT_TOKEN" in m]), 1)

    def test_the_opener_uses_no_proxy_so_the_token_never_goes_through_one(self):
        # the opener itself is read, not a module name: a rebuilt opener with a real proxy must fail here. On CPython
        # 3.14 an empty ProxyHandler may not be listed at all, which passes (no proxy is used either way).
        proxies = [h.proxies for h in ag._OPENER.handlers if isinstance(h, urllib.request.ProxyHandler)]
        self.assertTrue(all(p == {} for p in proxies), proxies)

    def test_a_private_term_with_quotes_is_redacted_in_the_raw_text(self):
        # redaction runs on each string before the JSON dump, so a term holding a quote never misses its escaped form
        def redact(text, terms=None):
            return text.replace('say "hi"', "<private>")

        a = ag.Agent(self.hub.url, state_path=self.state, enrollment_token=ENROLL,
                     snapshot_fn=lambda: {"text": 'say "hi"', "n": 1})
        with mock.patch("sampo.core.redact_local", side_effect=redact):
            self.assertTrue(ag.tick(a))
        self.assertEqual(self.hub.reports[-1]["text"], "<private>")

    def test_a_lone_surrogate_in_the_snapshot_is_sent_not_raised(self):
        a = ag.Agent(self.hub.url, state_path=self.state, enrollment_token=ENROLL,
                     snapshot_fn=lambda: {"text": "bad\udc80name", "n": 2})
        self.assertTrue(ag.tick(a))
        self.assertEqual(self.hub.reports[-1]["text"], "bad\udc80name")

    def test_main_reads_the_hub_and_the_enrollment_token_from_the_environment(self):
        env = {"SAMPO_FACTORY_HUB_URL": self.hub.url, "SAMPO_FACTORY_ENROLLMENT_TOKEN": ENROLL}  # pragma: allowlist secret
        self.assertEqual(ag.main(env, state_path=self.state, snapshot_fn=self.snapshot, stop=lambda: True), 0)
        self.assertEqual(len(self.hub.enrolls), 1)
        self.assertEqual(len(self.hub.reports), 1)

    def test_main_without_a_hub_url_exits_2_and_does_nothing(self):
        self.assertEqual(ag.main({}, state_path=self.state, stop=lambda: True), 2)
        self.assertEqual(self.hub.enrolls, [])

    def test_a_raising_hook_does_not_stop_the_tick_or_the_other_hooks(self):
        called = []

        def boom(client, snap):
            raise RuntimeError("hook broke")

        def ok(client, snap):
            called.append(snap["n"])

        collab = types.ModuleType("sampo.factory.collab")
        collab.agent_tick = boom
        deploy = types.ModuleType("sampo.factory.deploy")
        deploy.agent_tick = ok
        with mock.patch.dict(sys.modules, {"sampo.factory.collab": collab, "sampo.factory.deploy": deploy}):
            self.assertTrue(ag.tick(self.agent()))
            self.assertTrue(ag.tick(self.agent()))
        self.assertEqual(called, [1, 2])
        self.assertEqual(len(self.hub.reports), 2)

    def test_the_hooks_of_a_tick_write_in_this_tests_own_state(self):
        self.assertTrue(ag.tick(self.agent()))
        made = [n for _, _, names in os.walk(self.tmp) for n in names]
        self.assertTrue([n for n in made if n.startswith("collab-cursor-")], made)

    def test_a_missing_hook_module_is_skipped(self):
        with mock.patch.dict(sys.modules, {"sampo.factory.collab": None, "sampo.factory.deploy": None}):
            self.assertTrue(ag.tick(self.agent()))

    def test_the_loop_runs_its_ticks_through_a_hub_outage_without_raising(self):
        port = self.hub.port
        a = self.agent()
        stopper = {"n": 0}

        def stop_mid_run():
            stopper["n"] += 1
            if stopper["n"] == 2:
                self.hub.stop()
                self.hub.server = None
            if stopper["n"] == 4:
                self.hub = Hub(port)
                self.addCleanup(self.stop_hub)
            return stopper["n"] >= 6

        ag.run(a, interval=0, stop=stop_mid_run)
        self.assertGreaterEqual(len(self.hub.reports), 1)
        self.assertEqual(stopper["n"], 6)

    def test_a_usage_window_whose_post_failed_is_sent_again_on_the_next_tick(self):  # T-12349
        rows = [{"id": "u1"}, {"id": "u2"}]
        a = self.agent(snapshot_fn=lambda: dict(SNAP, usage=list(rows)))
        real_post, reports = a.client.post, {"n": 0}

        def flaky(path, body, auth=True):
            if path.endswith("/report"):
                reports["n"] += 1
                if reports["n"] == 1:
                    raise ag.HubError(f"{path}: down")
            return real_post(path, body, auth)

        a.client.post = flaky
        self.assertFalse(ag.tick(a))   # the first report never reached the hub: its ids are not kept
        self.assertTrue(ag.tick(a))
        self.assertEqual([[r["id"] for r in body["usage"]] for body in self.hub.reports], [["u1", "u2"]])

    def test_an_empty_usage_list_is_posted_and_the_next_rows_still_come(self):  # T-12349
        usage = []
        a = self.agent(snapshot_fn=lambda: dict(SNAP, usage=list(usage)))
        self.assertTrue(ag.tick(a))
        usage.append({"id": "u1"})
        self.assertTrue(ag.tick(a))
        self.assertEqual([r["usage"] for r in self.hub.reports], [[], [{"id": "u1"}]])

    def test_a_string_interval_is_read_as_seconds_and_does_not_raise(self):  # T-12349
        stop = threading.Event()
        stop.set()
        with mock.patch.object(ag, "tick") as tick:
            ag.run(self.agent(), interval="5", stop=stop)
        tick.assert_called_once()

    def test_a_zero_or_negative_interval_waits_at_least_one_second_so_the_loop_cannot_spin(self):
        a = self.agent()
        for interval in (0, -5):
            n = {"n": 0}

            def stop():
                n["n"] += 1
                return n["n"] > 2

            with mock.patch.object(ag, "tick"), mock.patch.object(ag.time, "sleep") as sleep:
                ag.run(a, interval=interval, stop=stop)
            self.assertTrue(sleep.called)
            for call in sleep.call_args_list:
                self.assertGreaterEqual(call.args[0], 1)
        waits = []
        ev = threading.Event()
        with mock.patch.object(ag, "tick"), \
                mock.patch.object(ev, "wait", side_effect=lambda t: waits.append(t) or len(waits) >= 3):
            ag.run(a, interval=0, stop=ev)
        self.assertEqual(len(waits), 3)
        self.assertTrue(all(t >= 1 for t in waits), waits)


class ReportShape(ForemanTestCase):
    """T-12236: live.report() carries the fields the native views read; a spend row the hub would refuse is left out."""

    def setUp(self):
        super().setUp()
        from sampo import core as c
        from sampo import live
        live._CACHE.clear()
        self.live = live
        os.makedirs(c.state_dir(), exist_ok=True)
        good = {"ts": "2026-12-06T10:00:00Z", "day": "2026-12-06", "feature": "collab", "usd": 0.25, "runs": 1,
                "tokens": 10, "project": "p1", "detail": "x", "effort": "low"}
        rows = [good, dict(good, usd=-1), dict(good, usd=float("nan")), dict(good, ts="yesterday"),
                dict(good, project="   ")]
        with open(os.path.join(c.state_dir(), "spend.jsonl"), "w") as f:
            for r in rows:
                f.write(json.dumps(r) + "\n")

    def test_a_report_reads_the_registry_and_each_visible_task_folder_once(self):
        from sampo import core as c
        proj = types.SimpleNamespace(slug="p1", root="/tmp/p1", lane="x", dir="/nonexistent")
        with mock.patch.object(c, "all_projects", return_value=[(proj, {})]) as registry, \
                mock.patch.object(self.live, "_read_briefs", return_value=[]) as read, \
                mock.patch.object(self.live, "_andon_replies", return_value=[]):
            self.live.report()
            self.assertEqual((registry.call_count, read.call_count), (1, 1))
            self.assertIsNone(self.live._FRAME_BRIEFS.get(), "the next request reads its own task state")
            self.live._briefs(proj)
            self.assertEqual(read.call_count, 2)

    def _report_lanes(self, stages):
        from sampo import core as c
        p = types.SimpleNamespace(slug="p1", root=self.repo, dir=self.tmp, lane=None)
        briefs = [types.SimpleNamespace(id=f"T-{n:04}", title=stage, status="planned" if stage == "ready" else "active",
                                       meta={"lane": os.path.join(self.tmp, f"lane-{n}")}, steps=lambda: [])
                  for n, stage in enumerate(stages)]
        for obj, attr, value in ((c, "all_projects", lambda: [(p, {})]), (self.live, "_read_briefs", lambda p: briefs),
                                 (c, "stage", lambda b, *a, **k: b.title), (c, "effective_autonomy", lambda p: "standard")):
            patch = mock.patch.object(obj, attr, value)
            patch.start()
            self.addCleanup(patch.stop)
        return p, briefs

    def test_planned_and_waiting_reports_do_not_probe_git_or_hide_lanes(self):
        from sampo import core as c
        p, briefs = self._report_lanes(["ready", "blocked", "executing", "verifying"])
        briefs[2].meta["builder_returned"] = "2026-12-15T10:00:00Z"
        briefs[3].meta["lane_stop"] = "merged 2026-12-15T10:00:00Z"
        with mock.patch.object(c, "finished_lanes", return_value=[briefs[0].id]) as scan:
            report = ag._live_report()
            self.assertEqual((report["tasks"]["active"], report["tasks"]["blocked"]), (0, 1))
            self.assertEqual([r["task"] for r in report["lanes"]], [b.id for b in briefs])
            scan.assert_not_called()
            # The local Board displays the wait flag even for a ready lane.
            self.assertTrue(self.live.lanes(p)[0]["waiting"])
            scan.assert_called_once_with(p, briefs, quiet_min=0)

    def test_a_lane_row_carries_the_tip_read_from_its_folder(self):  # T-10619
        from sampo import core as c
        p, briefs = self._report_lanes(["executing", "ready"])
        with mock.patch.object(c, "_git_head", return_value="c" * 40) as head:
            report = ag._live_report()
        self.assertEqual([r.get("head") for r in report["lanes"]], ["c" * 40, "c" * 40])
        self.assertEqual(sorted(call.args[0] for call in head.call_args_list), sorted(b.meta["lane"] for b in briefs))

    def test_a_blocked_lanes_row_says_why_and_no_other(self):  # T-12761
        from sampo import blocked
        p, briefs = self._report_lanes(["blocked", "ready", "blocked"])
        briefs[0].status = briefs[2].status = "blocked"
        with mock.patch.object(blocked, "last_block", side_effect=[("t", "waits  for\nthe key " + "x" * 400), (None, "")]):
            first, *others = ag._live_report()["lanes"]
        self.assertTrue(first["why"].startswith("waits for the key x"))
        self.assertEqual(len(first["why"]), 300)
        self.assertEqual(["why" in r for r in others], [False, False])

    def test_only_working_candidates_need_git_and_the_next_tick_observes_a_change(self):
        from sampo import core as c
        p, briefs = self._report_lanes(["ready", *self.live.AT_WORK])
        agent = ag.Agent("https://example.invalid", state_path=os.path.join(self.tmp, "state.json"), name="fixture")
        with mock.patch.object(c, "finished_lanes", return_value=[]) as scan, mock.patch.object(self.live, "time", wraps=time) as clock:
            clock.monotonic.return_value = 0
            first = agent.snapshot_fn()
            self.assertEqual(first["tasks"]["active"], len(briefs) - 1)
            scan.assert_called_once_with(p, briefs[1:], quiet_min=0, scoped=True)
            scan.reset_mock()
            scan.return_value = [briefs[1].id]  # finished since the last tick, no brief file moved
            clock.monotonic.return_value = ag.INTERVAL_S
            second = agent.snapshot_fn()
            self.assertEqual(second["tasks"]["active"], len(briefs) - 2)
            self.assertEqual(first["lanes"], second["lanes"])
            scan.assert_called_once_with(p, briefs[1:], quiet_min=0, scoped=True)

    def test_the_agent_builds_the_report_once_a_minute_and_at_once_when_a_project_turns_sensitive(self):  # T-13981
        from sampo import core as c
        proj = types.SimpleNamespace(slug="p1", root="/tmp/p1", lane="x", dir="/nonexistent")
        now = [0.0]
        with mock.patch.object(c, "all_projects", return_value=[(proj, {})]) as registry, \
                mock.patch.object(ag, "_clock", lambda: now[0]), \
                mock.patch.object(ag, "_live_report", side_effect=lambda: {"built": now[0]}) as build:
            a = ag.Agent("https://example.invalid", state_path=os.path.join(self.tmp, "state.json"), name="fixture")
            got = []
            for now[0] in (0.0, 15.0, 30.0, 45.0, 60.0):
                got.append(ag._snapshot(a)["built"])
            self.assertEqual((got, build.call_count), ([0.0, 0.0, 0.0, 0.0, 60.0], 2), "four ticks share one build")
            registry.return_value = [(proj, {"sensitive": True})]
            now[0] = 75.0
            self.assertEqual(ag._snapshot(a)["built"], 75.0, "a report naming a now sensitive project is not posted again")

    def test_a_newly_sensitive_project_invalidates_a_kept_report(self):
        from sampo import core as c
        proj = types.SimpleNamespace(slug="p1", root="/tmp/p1", lane="x", dir="/nonexistent")
        with mock.patch.object(c, "all_projects", return_value=[(proj, {})]) as registry, \
                mock.patch.object(self.live, "_read_briefs", return_value=[]) as read, \
                mock.patch.object(self.live, "_andon_replies", return_value=[]):
            before = self.live.report()
            self.assertTrue(before["usage"])
            self.assertIs(self.live.report(), before)
            registry.return_value = [(proj, {"sensitive": True})]
            read.reset_mock()
            self.assertEqual(self.live.report()["usage"], [])
            read.assert_not_called()

    def test_a_quiet_session_posts_no_project_and_keeps_its_local_name(self):  # T-14681
        from sampo import core as c
        secret = types.SimpleNamespace(slug="quiet-slug", root="/tmp/quiet", dir="/nonexistent")
        sessions = [{"session_id": "0123456789", "model": "private-model", "project": secret.slug},
                    {"session_id": "9876543210", "model": "visible-model", "project": "visible"}]
        with mock.patch.object(c, "all_projects", return_value=[(secret, {"sensitive": True})]), \
                mock.patch("sampo.bus.live", return_value=sessions), \
                mock.patch("sampo.bus.rows", return_value=[{"session": "0123456789", "task": "quiet-task"}]):
            local = self.live.machine()
            report = ag._live_report()
            self.assertNotIn(secret.slug, json.dumps(report))
            quiet, visible = report["sessions"]
            self.assertEqual((quiet["project"], quiet["model"], quiet["task"]), (None, None, None))
            self.assertEqual((visible["project"], visible["model"]), ("visible", "visible-model"))
            self.assertEqual(local["sessions"][0]["project"], secret.slug)

    def test_an_empty_machine_reports_every_view_key(self):
        r = self.live.report()
        self.assertEqual({"at", "sessions", "lanes", "trains", "tasks", "usage"} - set(r), set())
        # T-13761: the overview feeds ride along, each null or its shape, and the hub keeps every one of them
        self.assertEqual(set(machines.FEEDS) - set(r), set())
        self.assertEqual(set(machines.feeds_of(r)), {k for k in machines.FEEDS if r[k] is not None})
        self.assertNotIn("dropped", machines.shape.rebuild(r), "a field this agent sends is not in the hub's list")
        self.assertEqual(sorted(r["tasks"]), ["active", "blocked", "done_today", "queued"])
        self.assertEqual(r["lanes"], [])
        self.assertEqual(r["trains"], [])

    def _report_of(self, rows, closed=()):
        from sampo import core as c
        proj = types.SimpleNamespace(slug="p1", root="/tmp/p1", lane="x", dir="/nonexistent")
        with mock.patch.object(c, "all_projects", return_value=[(proj, {})]), \
                mock.patch.object(self.live, "_andon_replies", return_value=[]), \
                mock.patch.object(self.live, "lanes", return_value=rows), \
                mock.patch.object(self.live, "_closed_today", return_value=list(closed)):
            r = self.live.report()
        self.assertNotIn("dropped", machines.shape.rebuild(r), "a field this agent sends is not in the hub's list")
        return r

    def test_the_report_names_the_system_and_the_sampo_version(self):  # T-12776: Machines showed System "unknown"
        r = self.live.report()
        self.assertTrue(isinstance(r["os"], str) and r["os"].strip(), r.get("os"))
        self.assertTrue(isinstance(r["version"], str) and r["version"].strip(), r.get("version"))

    def test_queue_preview_preserves_project_order_without_one_backlog_hiding_the_rest(self):
        projects = [types.SimpleNamespace(slug=name) for name in ("first", "missing", "last")]

        def queued(p):
            if p.slug == "missing":
                raise OSError("unavailable")
            return [{"id": f"T-{i}", "title": p.slug} for i in range(12 if p.slug == "first" else 2)]

        with mock.patch.object(self.live, "queue", side_effect=queued):
            rows = self.live._queue_feed(projects)
            self.assertIsNone(self.live._queue_feed(projects[1:2]))
            self.assertEqual(self.live._queue_feed([]), [])
        self.assertEqual(len(rows), self.live.QUEUE_MAX)
        self.assertEqual([r["project"] for r in rows[:5]], ["first", "last", "first", "last", "first"])
        self.assertEqual([r["id"] for r in rows if r["project"] == "first"], [f"T-{i}" for i in range(10)])

    def test_a_long_lane_title_fits_the_hub_before_transmission(self):
        row = {"task": "T-1", "title": "A" * 400, "model": None, "since": "2026-12-01T00:00:00Z", "step": "0/1",
               "stage": "ready", "waiting": False}
        self.assertEqual(self._report_of([row])["lanes"][0]["title"], "A" * 299 + "…")

    def test_active_counts_the_lanes_at_work_not_every_lane(self):  # T-12776: "701 active" was the lane count
        mk = lambda task, stage, waiting=False: {
            "task": task, "title": task, "model": "haiku", "since": "2026-12-01T00:00:00Z", "step": "1/2",
            "stage": stage, "waiting": waiting}
        r = self._report_of([mk("T-1", "executing"), mk("T-2", "verifying"), mk("T-3", "ready"), mk("T-4", "blocked"),
                             mk("T-5", "executing", waiting=True), mk("T-6", "planning")], closed=["a", "b", "c"])
        self.assertEqual(len(r["lanes"]), 6)
        self.assertEqual(r["tasks"]["active"], 2, "only the lanes executing or verifying and not waiting to merge")
        self.assertEqual(r["tasks"]["blocked"], 1)
        self.assertEqual(r["tasks"]["done_today"], 3)

    def test_a_lane_with_no_builder_model_says_so_instead_of_a_blank(self):  # T-12776: model blank on 115 lanes
        row = {"task": "T-1", "title": "t", "model": None, "since": "2026-12-01T00:00:00Z", "step": "0/1",
               "stage": "ready", "waiting": False}
        self.assertEqual(self._report_of([row])["lanes"][0]["model"], "not briefed")

    def test_only_the_spend_rows_the_hub_accepts_are_posted(self):
        usage = self.live.report()["usage"]
        self.assertEqual(len(usage), 2)  # the good row, and the blank project kept as 'unknown'
        good = usage[0]
        self.assertEqual((good["project"], good["provider"], good["cost_usd"]), ("p1", "unknown", 0.25))
        self.assertEqual((good["tokens_in"], good["tokens_out"], good["account"]), (0, 0, None))
        self.assertEqual(good["at"], "2026-12-06T10:00:00Z")
        self.assertEqual(len(good["id"]), 32)
        self.assertNotEqual(usage[0]["id"], usage[1]["id"])

    def test_hidden_and_invalid_rows_need_no_usage_ids(self):
        import hashlib

        with mock.patch.object(hashlib, "sha256", wraps=hashlib.sha256) as digest:
            self.assertEqual(self.live._spend_rows({"p1"}), [])
            digest.assert_not_called()
            rows = self.live._spend_rows(set())
            self.assertEqual(len(rows), 2)
            self.assertEqual(digest.call_count, len(rows))

    def test_identical_spend_rows_count_once_each_across_a_sliding_window(self):  # T-14681
        import hashlib
        from sampo import core as c
        from sampo.factory import store, usage
        ledger = os.path.join(c.state_dir(), "spend.jsonl")
        row = {"ts": "2026-12-06T10:00:00Z", "project": "p1", "usd": 0.25, "detail": "café"}
        # A malformed line and another project under the same timestamp still occupy ledger positions.
        with open(ledger, "w", encoding="utf-8") as f:
            for r in (row, None, dict(row, project="quiet"), row):
                f.write((json.dumps(r, ensure_ascii=False) if r else "bad") + "\n")
        db = store.Store(":memory:")
        self.addCleanup(db.close)
        usage.install(db)
        with mock.patch.object(self.live, "SPEND_ROWS", 4):
            first, second = self.live._spend_rows({"quiet"})
            old_id = hashlib.sha256(json.dumps(row, sort_keys=True).encode()).hexdigest()[:32]
            self.assertEqual(first["id"], old_id, "an upgrade must not count an existing charge again")
            self.assertNotEqual(first["id"], second["id"])
            self.assertEqual(usage.record_report(db, "org", "machine", [first, second]), 2)
            with open(ledger, "a", encoding="utf-8") as f:
                f.write(json.dumps(row) + "\n")
            # The first identical row has dropped out. The second still has its own ID, even after a restart.
            remaining, third = self.live._spend_rows({"quiet"})
            self.assertEqual(remaining, second)
            self.assertEqual(usage.record_report(db, "org", "machine", [remaining, third]), 1)
            self.assertEqual(usage.record_report(db, "org", "machine", self.live._spend_rows({"quiet"})), 0)
            self.assertEqual(usage.rollup(db)[0]["cost_usd"], 0.75)

    def test_a_row_with_no_project_is_not_posted_while_a_sensitive_project_exists(self):  # T-12452
        from sampo import core as c
        secret = types.SimpleNamespace(slug="secret", root="/tmp/secret", lane="x", dir="/nonexistent")
        with mock.patch.object(c, "all_projects", return_value=[(secret, {"sensitive": True})]), \
                mock.patch.object(self.live, "_andon_replies", return_value=[]):
            projects = sorted(r["project"] for r in self.live.report()["usage"])
        self.assertEqual(projects, ["p1"], "the blank-project row might be the sensitive project's: it stays home")

    def test_a_damaged_train_record_does_not_stop_the_report(self):
        # a train whose lanes list holds a dict cannot be a set: that project's train is dropped, the report still builds
        from sampo import core as c
        from sampo import train
        proj = types.SimpleNamespace(slug="p1", root="/tmp/p1", lane="x", dir="/nonexistent")
        bad = {"at": 1.0, "lanes": [{"task": "T-1"}]}
        with mock.patch.object(c, "all_projects", return_value=[(proj, {})]), \
                mock.patch.object(self.live, "_andon_replies", return_value=[]), \
                mock.patch.object(self.live, "lanes", return_value=[]), \
                mock.patch.object(self.live, "_closed_today", return_value=[]), \
                mock.patch.object(train, "train_hold", return_value=bad):
            r = self.live.report()
        self.assertEqual(r["trains"], [])
        self.assertEqual(r["lanes"], [])


class OverviewFeeds(ForemanTestCase):
    """T-13761: the looks' Overview panels showed "Not fed" for what landed in 24 h, the trains, today's spend against the
    pooled cap, the weekly allowance's projection and the task in focus. live.report() now reads each from the project
    state the concept pages replayed (the ledger, the spend ledger and the day's cap, the statusline's weekly readings,
    the active brief, the guard's last hour) and the hub stores it."""

    def setUp(self):
        super().setUp()
        from sampo import core as c
        from sampo import live
        live._CACHE.clear()
        self.c, self.live = c, live
        os.makedirs(c.state_dir(), exist_ok=True)
        self.proj = types.SimpleNamespace(slug="p1", root="/tmp/p1", lane=None, dir="/nonexistent")

    @staticmethod
    def brief(tid, **kw):
        steps = kw.pop("steps", [])
        acs = kw.pop("acs", [])
        meta = dict(kw.pop("meta", {}))
        return types.SimpleNamespace(id=tid, title=kw.pop("title", tid), type="FIX", tier="S", status=kw.pop("status", "active"),
                                     meta=meta, steps=lambda: steps, acceptance=lambda: acs)

    def test_landed_counts_the_landings_lanes_and_trains_of_the_last_24_hours(self):
        now = 1797200000.0
        iso = lambda s: time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(s))  # noqa: E731
        rows = [
            {"event": "land_train", "ts": iso(now - 7000), "data": {"lanes": ["T-1", "T-2"], "left_out": [],
                                                                   "seconds": 300.4, "gate_s": 120.2}},
            {"event": "lane_landed", "ts": iso(now - 6900), "task": "T-1", "data": {"tasks": ["T-1", "T-2"]}},
            {"event": "land_train", "ts": iso(now - 600), "data": {"lanes": [], "left_out": ["('T-9', 'red')", "x"]}},
            {"event": "lane_landed", "ts": iso(now - 300), "task": "T-3", "data": {"tasks": ["T-3"]}},
            {"event": "lane_landed", "ts": "not a time", "task": "T-4", "data": {"tasks": ["T-4"]}},
        ]
        born = {"T-1": iso(now - 6900 - 120 * 60), "T-2": iso(now - 6900 - 60 * 60), "T-3": iso(now - 300 - 30 * 60)}
        briefs = [self.brief(t, meta={"lane_born": b}) for t, b in born.items()]
        with mock.patch.object(self.c, "ledger_events", return_value=rows) as read, \
                mock.patch.object(self.live, "_briefs", return_value=briefs):
            got = self.live.landed(self.proj, now=now)
        self.assertEqual(read.call_args.kwargs.get("since"), iso(now - 24 * 3600), "the window is the last 24 hours")
        self.assertEqual([x["tasks"] for x in got["landings"]], [["T-1", "T-2"], ["T-3"]], "a row with no time is no landing")
        self.assertEqual((got["lanes"], got["trains"], got["left_out"]), (3, 1, 2),
                         "3 lanes landed; one train merged lanes; the newest train left 2 out")
        self.assertEqual(got["min_per_lane"], 60, "the median of 120, 60 and 30 minutes from birth to landing")
        self.assertEqual(got["recent_trains"], [
            {"at": iso(now - 600), "lanes": 0, "left_out": 2, "seconds": None, "gate_s": None},
            {"at": iso(now - 7000), "lanes": 2, "left_out": 0, "seconds": 300, "gate_s": 120}], "T-12605: newest first")
        from sampo.factory import machines
        self.assertEqual(machines.feeds_of({"landed": got}), {"landed": got}, "the hub keeps the whole feed")

    def test_spend_day_sums_todays_rows_by_hour_against_the_pooled_day_cap(self):
        from sampo import accounts
        now = time.time()
        t0 = time.localtime(now)
        midnight = time.mktime((t0.tm_year, t0.tm_mon, t0.tm_mday, 0, 0, 0, 0, 0, -1))
        iso = lambda s: time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(s))  # noqa: E731
        rows = [{"ts": iso(midnight + 60), "usd": 1.5, "project": "p1"},
                {"ts": iso(now - 1), "usd": 2.25, "project": "p1"},
                {"ts": iso(midnight - 3600), "usd": 99, "project": "p1"},  # yesterday
                {"ts": iso(now - 1), "usd": 50, "project": "secret"},  # a sensitive project's row stays home
                {"ts": iso(now - 1), "usd": float("nan"), "project": "p1"}]
        with open(os.path.join(self.c.state_dir(), "spend.jsonl"), "w") as f:
            f.writelines(json.dumps(r) + "\n" for r in rows)
        with open(os.path.join(self.c.state_dir(), "budget.json"), "w") as f:
            json.dump({"day": 100.0}, f)
        with mock.patch.object(accounts, "accounts", return_value=[{"name": "a"}, {"name": "b"}]):
            got = self.live._spend_day({"secret"}, now=now)
        self.assertEqual(got["usd"], 3.75, "today is the local day: yesterday's row and the sensitive one are not in it")
        self.assertEqual((got["cap"], got["pooled"]), (100.0, 2))
        self.assertEqual(len(got["hourly"]), 24, "a day of hours, the current one last")
        self.assertEqual(got["hourly"][-1], 2.25 + (1.5 if t0.tm_hour == 0 else 0), "this hour's row; the midnight row is in it in the first hour of the day")
        self.assertAlmostEqual(sum(got["hourly"]), 3.75 + (99 if t0.tm_hour <= 22 else 0),
                               msg="the bars are the last 24 hours, yesterday's late hours included")
        self.assertEqual(got["hour0"], iso((now // 3600 - 23) * 3600))
        with mock.patch.object(accounts, "accounts", return_value=[]):
            self.assertEqual(self.live._spend_day(set(), now=now)["pooled"], 1, "no pool is one account")

    def test_allowance_reads_the_weekly_forecast_and_this_weeks_samples_only(self):
        from sampo import budget
        resets = 1797600000.0
        week = {"used": 28.0, "resets_at": resets, "projected": 319.8, "full_at": resets - 400000, "gone": 0.088}
        samples = [{"ts": 1, "used": 90.0, "resets": resets - 7 * 86400}] + \
                  [{"ts": i, "used": float(i), "resets": resets} for i in range(2, 202)]
        with mock.patch.object(budget, "forecast", return_value={"seven_day": week}), \
                mock.patch.object(budget, "samples", return_value=samples), \
                mock.patch.object(budget, "_windows", return_value={"read": resets - 500000}):
            got = self.live._allowance()
        self.assertEqual((got["used"], got["projected"], got["gone"]), (28.0, 284.784, 0.088),
                         "T-14080: a young window's projection is blended with what it used")
        self.assertEqual(got["resets_at"], time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(resets)))
        self.assertIsNotNone(got["full_at"])
        self.assertEqual(len(got["series"]), self.live.SERIES_MAX, "thinned to a chart's worth")
        self.assertEqual((got["series"][0], got["series"][-1]), (2.0, 201.0), "last week's sample is not this week's")
        with mock.patch.object(budget, "forecast", return_value={}), mock.patch.object(budget, "samples", return_value=[]):
            self.assertIsNone(self.live._allowance(), "no reading that stands: no allowance, never a guess")

    def test_allowance_falls_back_to_the_newest_weekly_sample_while_it_stands(self):
        """The newest statusline snapshots can all be headless sessions with no weekly figure: the 10-minute samples
        the statusline kept still say where the week stands, projected at its pace so far."""
        from sampo import budget
        now = 1797200000.0
        resets = now + 4 * 86400  # 3 of 7 days gone
        rows = [{"ts": now - 1200, "used": 20.0, "resets": resets}, {"ts": now - 600, "used": 30.0, "resets": resets}]
        with mock.patch.object(budget, "forecast", return_value={}), mock.patch.object(budget, "samples", return_value=rows), \
                mock.patch.object(budget, "_windows", return_value={"read": None}):
            got = self.live._allowance(now)
            self.assertEqual((got["used"], got["projected"], got["gone"]), (30.0, 70.0, round(3 / 7, 4)))
            self.assertIsNone(got["full_at"], "at this pace the week does not fill before its reset")
            self.assertEqual(got["series"], [20.0, 30.0])
        old = [dict(r, ts=now - budget.READ_STALE_S - 60) for r in rows]
        with mock.patch.object(budget, "forecast", return_value={}), mock.patch.object(budget, "samples", return_value=old):
            self.assertIsNone(self.live._allowance(now), "a sample older than a reading may stand is no figure")

    def test_a_stray_low_sample_is_no_dip_in_the_week(self):
        """The samples file holds stray low readings inside a week (used 7 between 64 and 65 on 2026-12-14): a week's
        use only grows until its reset, so the series and the fallback figure are each week's running high."""
        from sampo import budget
        now = 1797200000.0
        resets = now + 4 * 86400
        rows = [{"ts": now - 1800, "used": 64.0, "resets": resets}, {"ts": now - 1200, "used": 7.0, "resets": resets},
                {"ts": now - 600, "used": 65.0, "resets": resets}, {"ts": now - 60, "used": 9.0, "resets": resets}]
        with mock.patch.object(budget, "forecast", return_value={}), mock.patch.object(budget, "samples", return_value=rows), \
                mock.patch.object(budget, "_windows", return_value={"read": None}):
            got = self.live._allowance(now)
        self.assertEqual(got["series"], [64.0, 64.0, 65.0, 65.0], "no dip drawn")
        self.assertEqual(got["used"], 65.0, "the newest stray reading is not the week's figure")

    def test_focus_is_the_newest_active_brief_with_its_steps_and_criteria(self):
        Step = types.SimpleNamespace
        old = self.brief("T-1", meta={"updated": "2026-12-01T00:00:00Z"})
        new = self.brief("T-2", title="Trunk self docs", meta={"updated": "2026-12-09T00:00:00Z"},
                         steps=[Step(done=True, current=False, text="merge"), Step(done=False, current=True, text="ship it")],
                         acs=[Step(checked=True, text="docs land — verify with `true`"), Step(checked=False, text="green")])
        other = types.SimpleNamespace(slug="p2", root="/tmp/p2", lane=None, dir="/nonexistent")
        with mock.patch.object(self.live, "_briefs", side_effect=lambda p: [old] if p is self.proj else [new]), \
                mock.patch.object(self.c, "stage", return_value="closing"), \
                mock.patch.object(self.c, "effective_autonomy", return_value="full"):
            got = self.live._focus_feed([self.proj, other])
        self.assertEqual((got["project"], got["id"], got["stage"]), ("p2", "T-2", "closing"))
        self.assertEqual((got["steps_done"], got["steps_total"], got["step_text"]), (1, 2, "ship it"))
        self.assertEqual((got["criteria_done"], got["criteria_total"]), (1, 2))
        self.assertEqual(got["criteria"][0], {"text": "docs land", "ok": True}, "the verify command is not the criterion")
        with mock.patch.object(self.live, "_briefs", return_value=[self.brief("T-3", status="done")]):
            self.assertIsNone(self.live._focus_feed([self.proj]))

    def test_the_tests_feed_names_the_running_classes_and_the_worker_each_runs_on(self):  # T-11208
        from sampo import cli, workers
        root = os.path.realpath(self.proj.root)
        boot = "import unittest"
        procs = [(["/venv/bin/python3", "-X", "faulthandler", "-c", boot, "123", "-q", "test_calc.Adds"], root + "/plugin/tests"),
                 (["python3", "-m", "unittest", "test_calc.Subtracts.test_one"], root + ".lanes/T-1/plugin/tests"),
                 (["python3", "-m", "unittest", "test_hidden.Secret"], "/srv/other"),  # no shown project's tree: a count alone
                 (["python3", "notes.py", "test_calc.Adds"], root), (["bash", "-c", "python3 -m unittest test_calc.Adds"], root),
                 (["ssh", "-T", "--", "me@box1", "docker exec c sh -c 'x' sh -m unittest test_far.Away"], "/"),
                 (["ssh", "me@box1", "python3 tests/test_far.py"], "/"), (["ssh", "me@elsewhere", "test_far.Unknown"], "/")]
        pool = types.SimpleNamespace(slot_path=lambda: "/nonexistent-slots", slot_count=lambda: 12, fcntl=None)
        entry = {"name": "box-one", "transport": "ssh", "address": "me@box1"}
        with mock.patch.object(cli, "_run_timing", return_value=pool), \
                mock.patch.object(workers, "registry", return_value={"workers": {"box-one": entry}}):
            got = self.live._tests_feed([self.proj], set(), procs)
            hidden = self.live._tests_feed([self.proj], {"secret"}, procs)
        self.assertEqual(got["running"], [{"class": "test_calc.Adds", "on": "here"}, {"class": "test_calc.Subtracts", "on": "here"},
                                          {"class": "test_far.Away", "on": "box-one"}])
        self.assertEqual((got["slots"], got["used"], got["private"]), (12, 0, 1))
        self.assertEqual((len(hidden["running"]), hidden["private"]), (2, 2), "with a sensitive project a sent class has no name")

    def test_the_gates_feed_is_a_pass_where_the_train_landed_a_lane(self):  # T-11208
        rows = [{"data": {"start": 200.5, "lanes": ["T-1"], "gate_kind": "affected"}}, {"data": {"start": 100, "lanes": []}},
                {"data": {"lanes": ["T-2"]}}, {"data": None}]
        with mock.patch.object(self.c, "ledger_events", return_value=rows):
            got = self.live._gates_feed([self.proj])
        self.assertEqual(got, [{"train": "p1-100", "gate": "suite", "result": "fail"},
                               {"train": "p1-200", "gate": "affected", "result": "pass"}])

    def test_the_load_feed_is_whole_percents(self):  # T-11208
        got = self.live._load_feed()
        self.assertTrue(all(isinstance(v, int) and 0 <= v <= 100 for v in got.values()), got)
        self.assertLessEqual({"cpu", "disk"}, set(got))

    def test_a_feed_that_raises_is_null_and_a_sensitive_project_adds_to_none(self):
        secret = types.SimpleNamespace(slug="secret", root="/tmp/s", lane=None, dir="/nonexistent")
        seen = []
        with mock.patch.object(self.c, "all_projects", return_value=[(self.proj, {}), (secret, {"sensitive": True})]), \
                mock.patch.object(self.live, "landed", side_effect=lambda p: seen.append(p.slug) or None), \
                mock.patch.object(self.live, "_allowance", side_effect=RuntimeError("statusline gone")), \
                mock.patch.object(self.live, "_focus_feed", side_effect=lambda ps: seen.append([p.slug for p in ps])), \
                mock.patch.object(self.live, "_guard_feed", return_value={"allowed": 1}), \
                mock.patch.object(self.live, "_queue_feed", return_value=[]):
            got = self.live.feeds({"secret"})
        self.assertIsNone(got["allowance"], "one feed down is null")
        self.assertEqual(got["guard"], {"allowed": 1}, "the others still stand")
        self.assertEqual(seen, ["p1", ["p1"]], "the sensitive project is read by no feed")


class AgentVerb(unittest.TestCase):
    """T-12236: `sampo factory agent` enrolls and reports on a timer until its stop Event is set (SIGTERM and SIGINT
    set it), and a missing or non-loopback plain-http hub is refused with exit 2 before anything is sent."""

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="factory-agent-verb-")
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.state = os.path.join(self.tmp, "agent.json")
        self.hub = Hub()
        self.addCleanup(self.stop_hub)
        self.snaps = 0

    def stop_hub(self):
        if self.hub.server is not None:
            self.hub.stop()
            self.hub.server = None

    def snapshot(self):
        self.snaps += 1
        return dict(SNAP, n=self.snaps)

    def test_run_returns_during_its_wait_once_the_event_is_set(self):
        stop = threading.Event()
        a = ag.Agent(self.hub.url, state_path=self.state, enrollment_token=ENROLL, name="box-1",
                     snapshot_fn=self.snapshot, timeout=2)
        threading.Timer(0.2, stop.set).start()
        started = time.monotonic()
        ag.run(a, interval=3600, stop=stop)  # the wait is an hour: only the Event can end it
        self.assertLess(time.monotonic() - started, 30)
        self.assertGreaterEqual(len(self.hub.reports), 1)

    def test_the_verb_enrolls_and_reports_until_its_stop_event_is_set(self):
        stop = threading.Event()
        threading.Timer(0.3, stop.set).start()
        rc = serve.run_agent(self.hub.url, enrollment_token=ENROLL, state_path=self.state,
                             snapshot_fn=self.snapshot, interval=3600, stop=stop)
        self.assertEqual(rc, 0)
        self.assertEqual(len(self.hub.enrolls), 1)
        self.assertGreaterEqual(len(self.hub.reports), 1)

    def test_sigterm_and_sigint_set_the_stop_event_and_the_handlers_are_restored(self):
        stop = threading.Event()
        before = signal.getsignal(signal.SIGTERM)
        with serve.stop_on_signals(stop):
            signal.getsignal(signal.SIGTERM)(signal.SIGTERM, None)
            self.assertTrue(stop.is_set())
            stop.clear()
            signal.getsignal(signal.SIGINT)(signal.SIGINT, None)
            self.assertTrue(stop.is_set())
        self.assertIs(signal.getsignal(signal.SIGTERM), before)

    def test_no_hub_url_exits_2_and_reports_nothing(self):
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop("SAMPO_FACTORY_HUB_URL", None)
            self.assertEqual(serve.run_agent(None, enrollment_token=ENROLL, state_path=self.state,
                                             snapshot_fn=self.snapshot, interval=0), 2)
        self.assertEqual(self.hub.enrolls, [])

    def test_a_non_loopback_plain_http_hub_exits_2_before_anything_is_sent(self):
        rc = serve.run_agent("http://10.0.0.5:8080", enrollment_token=ENROLL, state_path=self.state,
                             snapshot_fn=self.snapshot, interval=0)
        self.assertEqual(rc, 2)
        self.assertEqual(self.snaps, 0)

    def test_the_factory_verb_dispatches_agent_with_the_hub_from_the_flag(self):
        args = types.SimpleNamespace(factory_cmd="agent", hub=self.hub.url, state=self.state, data=None)
        with mock.patch.object(serve, "run_agent", return_value=0) as spy:
            rc = serve.cmd_factory(args)
        self.assertEqual(rc, 0)
        self.assertEqual(spy.call_args.args[0], self.hub.url)


if __name__ == "__main__":
    unittest.main()
