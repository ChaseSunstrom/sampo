"""T-10531 (c3 of T-10492): the call gateway. gateway.call is the one door to a connector: permission (perms), then the
action's mode (auto, ask, notify or off), then the call itself with a timeout, every result and log line redacted, and one
ledger event per call. Connectors are tested against fakes only: the fake kind and a probe kind whose calls leave a file
behind, so a test can see whether the kind ran at all (a forked call cannot update the test's in-memory records)."""
import json
import os
import signal
import subprocess
import time
from unittest import mock

from helpers import ForemanTestCase

from sampo.connectors import fake, gateway, perms, registry
from sampo.connectors.registry import Action, Kind

TOKEN = "sk-live-0123456789abcdefABCDEF"  # pragma: allowlist secret
LANE_VARS = ("SAMPO_LANE_CHILD", "FOREMAN_LANE_CHILD", "FOREMAN_SESSION_ID")  # a lane's session: it cannot say yes


def as_person(test):
    """Run one test as a person at the main checkout: a yes to a held call is a person's grant, so the lane's variables
    (which the sampo runner sets in a lane) are cleared for the test and put back after it."""
    env = mock.patch.dict(os.environ)
    env.start()
    test.addCleanup(env.stop)
    for key in LANE_VARS:
        os.environ.pop(key, None)


class Probe(Kind):
    """A kind for the gateway's tests. act and read leave a marker file named by `marker`, so a test can see whether the
    call ran (the call runs in a child process). echo returns the secret it was given. hang never returns."""
    name = "probe"
    actions = {"read": Action("read", ("marker",)), "act": Action("act", ("marker",)),
               "echo": Action("read", ()), "hang": Action("act", ()), "send": Action("send", ("to", "text")),
               "stubborn": Action("act", ()), "refuse": Action("act", ()), "spawn": Action("act", ("marker",)),
               "detach": Action("act", ("marker",))}

    def call(self, action, args, cfg, env):
        if action == "hang":
            time.sleep(60)
        if action == "detach":  # starts a grandchild, then answers normally: the child must not leave it running
            child = subprocess.Popen(["sleep", "60"], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                                     stderr=subprocess.DEVNULL)  # a survivor must not hold the runner's output pipe open
            with open(args["marker"], "w", encoding="utf-8") as f:
                f.write(str(child.pid))
            return {"ok": True, "started": child.pid}
        if action == "spawn":  # starts a grandchild that outlives the call unless the timeout takes its group down
            child = subprocess.Popen(["sleep", "60"], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                                     stderr=subprocess.DEVNULL)  # a survivor must not hold the runner's output pipe open
            with open(args["marker"], "w", encoding="utf-8") as f:
                f.write(str(child.pid))
            time.sleep(60)
        if action == "stubborn":  # ignores SIGTERM, so only a kill stops it; it leaves its pid in the marker file
            signal.signal(signal.SIGTERM, signal.SIG_IGN)
            with open(args["marker"], "w", encoding="utf-8") as f:
                f.write(str(os.getpid()))
            time.sleep(60)
        if action == "send":
            return {"ok": True, "sent": args.get("to")}
        if action == "refuse":  # the kind answers, but says it did not do the thing
            return {"ok": False, "why": "the service said no"}
        if action == "echo":
            token = env.get("PROBE_TOKEN")
            return {"ok": True, "value": token, "text": f"token is {token}", "keyed": {token: 1}}
        with open(args["marker"], "w", encoding="utf-8") as f:
            f.write(action)
        return {"ok": True, "ran": action}


if "probe" not in registry.kinds():
    registry.register(Probe())


class Gateway(ForemanTestCase):
    """The gateway against a store path in the test's folder. Each test adds its own connector and rules."""

    def setUp(self):
        super().setUp()
        as_person(self)
        self.path = os.path.join(self.tmp, "connectors.json")
        self.marker = os.path.join(self.tmp, "ran")
        self.events = []
        self.notes = []
        fake.reset()

    def add(self, name="ops", kind="probe", config=None, secret_refs=()):
        return registry.add(self.path, name, kind, config=config, secret_refs=secret_refs)

    def call(self, action, args=None, actor="task:T-1", **kw):
        kw.setdefault("notifier", self.notes.append)
        return gateway.call(self.path, "ops", action, args if args is not None else {"marker": self.marker}, actor,
                            ledger=self.events.append, **kw)

    def ran(self):
        return os.path.exists(self.marker)

    def test_an_allowed_read_runs_at_once_in_auto_mode(self):
        self.add()
        perms.set_rule(self.path, "ops", "allow", "access:read")
        res = self.call("read")
        self.assertEqual(res.status, "done")
        self.assertEqual(res.data, {"ok": True, "ran": "read"})
        self.assertTrue(self.ran())
        self.assertEqual(len(self.events), 1)

    def test_an_act_in_the_default_ask_mode_is_held_then_runs_after_a_yes(self):
        self.add()
        perms.set_rule(self.path, "ops", "allow", "access:act")
        held = self.call("act")
        self.assertEqual(held.status, "pending")
        self.assertFalse(self.ran(), "a held act does not run")
        self.assertEqual([p["id"] for p in gateway.pending(self.path)], [held.event_id])
        done = gateway.answer(self.path, held.event_id, True, ledger=self.events.append, person=lambda: True)
        self.assertEqual(done.status, "done")
        self.assertTrue(self.ran())
        self.assertEqual(gateway.pending(self.path), [], "an answered hold is gone: a second yes runs nothing")
        again = gateway.answer(self.path, held.event_id, True, ledger=self.events.append, person=lambda: True)
        self.assertEqual(again.status, "failed")
        self.assertEqual(len(self.events), 3, "the hold, its answer and the second answer, which found nothing, each write one")

    def test_a_no_drops_the_held_act_and_nothing_runs(self):
        self.add()
        perms.set_rule(self.path, "ops", "allow", "access:act")
        held = self.call("act")
        res = gateway.answer(self.path, held.event_id, False, ledger=self.events.append)
        self.assertEqual(res.status, "denied")
        self.assertFalse(self.ran())
        self.assertEqual(gateway.pending(self.path), [])

    def test_the_asker_can_say_yes_at_once(self):
        self.add()
        perms.set_rule(self.path, "ops", "allow", "access:act")
        res = self.call("act", asker=lambda request: True)
        self.assertEqual(res.status, "done")
        self.assertTrue(self.ran())

    def test_a_notify_mode_act_runs_and_then_notifies(self):
        self.add(config={"mode.act": "notify"})
        perms.set_rule(self.path, "ops", "allow", "access:act")
        res = self.call("act")
        self.assertEqual(res.status, "done")
        self.assertTrue(res.notified)
        self.assertTrue(self.ran())
        self.assertEqual(len(self.notes), 1, "one notice, after the call ran")
        self.assertIn("act", str(self.notes[0]))

    def test_an_off_mode_refuses_and_never_runs_even_when_a_rule_allows(self):
        self.add(config={"mode.act": "off"})
        perms.set_rule(self.path, "ops", "allow", "access:act")
        res = self.call("act")
        self.assertEqual(res.status, "denied")
        self.assertFalse(self.ran())
        self.assertEqual(len(self.events), 1)

    def test_a_denied_action_never_runs(self):
        self.add(config={"mode.act": "auto"})
        perms.set_rule(self.path, "ops", "allow", "*")
        perms.set_rule(self.path, "ops", "deny", "act", actor="role:reviewer")
        res = self.call("act", actor="role:reviewer")
        self.assertEqual(res.status, "denied")
        self.assertIn("deny", res.error)
        self.assertFalse(self.ran())

    def test_a_call_no_rule_names_is_held_for_a_person(self):
        self.add()
        res = self.call("read")
        self.assertEqual(res.status, "pending", "perms asks a person when no rule names the call")
        self.assertFalse(self.ran())

    def test_a_secret_is_redacted_from_the_result_and_the_ledger(self):
        self.add(config={"mode.read": "auto"}, secret_refs=["PROBE_TOKEN"])
        perms.set_rule(self.path, "ops", "allow", "*")
        with mock.patch.dict(os.environ, {"PROBE_TOKEN": TOKEN}):
            res = self.call("echo", {}, environ={"PROBE_TOKEN": TOKEN})
        self.assertEqual(res.status, "done")
        self.assertNotIn(TOKEN, json.dumps(res.data))
        self.assertIn("[REDACTED]", res.data["text"])
        self.assertNotIn(TOKEN, json.dumps(self.events))
        self.assertNotIn(TOKEN, repr(res))

    def test_a_yes_from_a_lane_is_refused_and_the_held_call_stays(self):
        self.add()
        perms.set_rule(self.path, "ops", "allow", "access:act")
        held = self.call("act")
        with mock.patch.dict(os.environ, {"SAMPO_LANE_CHILD": "1"}):
            res = gateway.answer(self.path, held.event_id, True, ledger=self.events.append, person=lambda: True)
        self.assertEqual(res.status, "failed")
        self.assertIn("person", res.error)
        self.assertFalse(self.ran())
        self.assertEqual([p["id"] for p in gateway.pending(self.path)], [held.event_id], "the hold is still there")

    def test_a_call_that_ignores_sigterm_is_killed_at_its_timeout(self):
        self.add(config={"mode.stubborn": "auto"})
        perms.set_rule(self.path, "ops", "allow", "*")
        started = time.monotonic()
        res = self.call("stubborn", {"marker": self.marker}, timeout=1)
        self.assertLess(time.monotonic() - started, 20, "a child that ignores SIGTERM is killed, not waited out")
        self.assertEqual(res.status, "failed")
        self.assertIn("timeout", res.error)
        with open(self.marker, encoding="utf-8") as f:
            pid = int(f.read())
        with self.assertRaises(ProcessLookupError, msg="the child is gone, not left running"):
            os.kill(pid, 0)

    def test_a_grandchild_of_a_timed_out_call_is_killed_too(self):
        self.add(config={"mode.spawn": "auto"})
        perms.set_rule(self.path, "ops", "allow", "*")
        res = self.call("spawn", {"marker": self.marker}, timeout=1)
        self.assertEqual(res.status, "failed")
        self.assertIn("timeout", res.error)
        with open(self.marker, encoding="utf-8") as f:
            pid = int(f.read())
        for _ in range(50):  # the grandchild is reaped by init once its parent is gone: poll for it, not a fixed sleep
            try:
                os.kill(pid, 0)
            except ProcessLookupError:
                break
            time.sleep(0.1)
        with self.assertRaises(ProcessLookupError, msg="the grandchild is gone, not left running after the timeout"):
            os.kill(pid, 0)

    def test_a_grandchild_left_running_by_a_call_that_answered_is_killed_too(self):
        self.add(config={"mode.detach": "auto"})
        perms.set_rule(self.path, "ops", "allow", "*")
        res = self.call("detach", {"marker": self.marker}, timeout=5)
        self.assertEqual(res.status, "done", "the call answered normally")
        with open(self.marker, encoding="utf-8") as f:
            pid = int(f.read())
        for _ in range(50):  # the killed grandchild is reaped by init: poll for it, not a fixed sleep
            try:
                os.kill(pid, 0)
            except ProcessLookupError:
                break
            time.sleep(0.1)
        with self.assertRaises(ProcessLookupError, msg="a process the call started is gone once the call returns"):
            os.kill(pid, 0)

    def test_a_pipe_the_system_refuses_is_a_failed_call_not_a_crash(self):
        self.add()
        perms.set_rule(self.path, "ops", "allow", "*")
        with mock.patch("multiprocessing.connection.Pipe", side_effect=OSError(24, "Too many open files")):
            res = self.call("read")
        self.assertEqual(res.status, "failed")
        self.assertIn("could not start", res.error)
        self.assertFalse(self.ran(), "the kind never ran")
        self.assertEqual(len(self.events), 1, "one ledger event whatever the outcome")

    def test_a_process_the_system_refuses_is_a_failed_call_not_a_crash(self):
        self.add()
        perms.set_rule(self.path, "ops", "allow", "*")
        refused = OSError(11, "Resource temporarily unavailable")
        with mock.patch("multiprocessing.context.ForkProcess.start", side_effect=refused):
            res = self.call("read")
        self.assertEqual(res.status, "failed")
        self.assertIn("could not start", res.error)
        self.assertFalse(self.ran(), "the kind never ran")
        self.assertEqual(len(self.events), 1, "one ledger event whatever the outcome")

    def test_a_claimed_caller_with_an_allow_rule_is_still_asked_from_the_cli(self):
        self.add()
        perms.set_rule(self.path, "ops", "allow", "access:act", actor="role:ops")
        res = gateway.call(self.path, "ops", "act", {"marker": self.marker}, "role:ops", ledger=self.events.append,
                           trusted=False)
        self.assertEqual(res.status, "pending", "a --as claim cannot skip the human ask")
        self.assertFalse(self.ran())
        self.assertEqual([p["id"] for p in gateway.pending(self.path)], [res.event_id])

    def test_a_library_caller_with_an_allow_rule_runs_without_the_ask(self):
        self.add(config={"mode.act": "auto"})  # the mode is the second gate: an act in ask mode is still held (see above)
        perms.set_rule(self.path, "ops", "allow", "access:act", actor="role:ops")
        res = gateway.call(self.path, "ops", "act", {"marker": self.marker}, "role:ops", ledger=self.events.append)
        self.assertEqual(res.status, "done")
        self.assertTrue(self.ran())

    def test_a_ledger_that_cannot_be_written_does_not_crash_the_call(self):
        self.add()
        perms.set_rule(self.path, "ops", "allow", "access:read")

        def unwritable(event):
            raise OSError(30, "read-only file system")

        res = gateway.call(self.path, "ops", "read", {"marker": self.marker}, "task:T-1", ledger=unwritable)
        self.assertEqual(res.status, "done", "the read ran; only its ledger line failed")
        self.assertTrue(self.ran())
        self.assertIn("ledger", res.error)

    def test_a_raising_asker_still_writes_one_ledger_event(self):
        self.add()
        perms.set_rule(self.path, "ops", "allow", "access:act")

        def broken(entry):
            raise RuntimeError("the asker's delivery failed")

        res = self.call("act", asker=broken)
        self.assertEqual(res.status, "pending", "its delivery failed, so the call stays held for a yes")
        self.assertIn("asker", res.error)
        self.assertFalse(self.ran())
        self.assertEqual([p["id"] for p in gateway.pending(self.path)], [res.event_id])
        self.assertEqual([e["status"] for e in self.events], ["pending"])

    def test_a_raising_notifier_leaves_the_done_call_done_and_writes_one_event(self):
        self.add(config={"mode.act": "notify"})
        perms.set_rule(self.path, "ops", "allow", "access:act")

        def broken(text):
            raise OSError("no channel")

        res = self.call("act", notifier=broken)
        self.assertEqual(res.status, "done", "the act ran; only the notice failed")
        self.assertFalse(res.notified)
        self.assertIn("notice", res.error)
        self.assertTrue(self.ran())
        self.assertEqual([e["status"] for e in self.events], ["done"])

    def test_a_secret_of_no_known_shape_is_not_held_in_the_arguments(self):
        self.add(secret_refs=["PROBE_TOKEN"])
        perms.set_rule(self.path, "ops", "allow", "access:act")
        with mock.patch.dict(os.environ, {"PROBE_TOKEN": "plainvalue1"}):  # pragma: allowlist secret
            res = self.call("act", {"marker": self.marker, "note": "plainvalue1"}, environ={"PROBE_TOKEN": "plainvalue1"})  # pragma: allowlist secret
        self.assertEqual(res.status, "failed")
        self.assertEqual(gateway.pending(self.path), [], "a configured secret's value is never written to pending.json")
        self.assertNotIn("plainvalue1", json.dumps(self.events))

    def test_a_secret_as_an_argument_key_is_not_held_either(self):
        self.add(secret_refs=["PROBE_TOKEN"])
        perms.set_rule(self.path, "ops", "allow", "access:act")
        res = self.call("act", {"marker": self.marker, TOKEN: "v"}, environ={"PROBE_TOKEN": "s3cr3t-value-9"})  # pragma: allowlist secret
        self.assertEqual(res.status, "failed")
        self.assertEqual(gateway.pending(self.path), [])
        self.assertNotIn(TOKEN, json.dumps(gateway.pending(self.path)))

    def test_a_call_whose_secret_is_missing_is_refused_before_it_is_held(self):
        self.add(secret_refs=["PROBE_TOKEN"])
        perms.set_rule(self.path, "ops", "allow", "access:act")
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop("PROBE_TOKEN", None)
            res = self.call("act", asker=lambda entry: True)
        self.assertEqual(res.status, "failed")
        self.assertIn("PROBE_TOKEN", res.error)
        self.assertEqual(gateway.pending(self.path), [], "a call that cannot run is not held for a yes")
        self.assertFalse(self.ran())

    def test_a_notified_failure_says_it_failed_not_that_it_ran(self):
        self.add(config={"mode.refuse": "notify"})
        perms.set_rule(self.path, "ops", "allow", "*")
        res = self.call("refuse", {})
        self.assertEqual(res.status, "failed")
        self.assertIn("failed", res.notice)
        self.assertNotIn("ran for", res.notice)

    def test_a_held_call_whose_secret_is_missing_at_yes_is_kept(self):
        self.add(secret_refs=["PROBE_TOKEN"])
        perms.set_rule(self.path, "ops", "allow", "access:act")
        held = self.call("act", environ={"PROBE_TOKEN": "s3cr3t-value-9"})  # pragma: allowlist secret
        self.assertEqual(held.status, "pending")
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop("PROBE_TOKEN", None)
            res = gateway.answer(self.path, held.event_id, True, ledger=self.events.append, person=lambda: True)
        self.assertEqual(res.status, "failed")
        self.assertIn("PROBE_TOKEN", res.error)
        self.assertEqual([p["id"] for p in gateway.pending(self.path)], [held.event_id], "the yes did not lose the call")
        self.assertFalse(self.ran())

    def test_a_bool_timeout_is_refused(self):
        self.add(config={"mode.read": "auto"})
        perms.set_rule(self.path, "ops", "allow", "*")
        res = self.call("read", timeout=True)
        self.assertEqual(res.status, "failed")
        self.assertIn("timeout", res.error)

    def test_a_pending_store_that_cannot_be_written_is_a_named_refusal(self):
        self.add()
        perms.set_rule(self.path, "ops", "allow", "access:act")
        os.makedirs(gateway.pending_path(self.path))  # a folder where the held-calls file goes
        res = self.call("act")
        self.assertEqual(res.status, "failed")
        self.assertIn("pending.json", res.error)

    def test_a_secret_in_the_arguments_is_redacted_from_the_ledger(self):
        self.add(config={"mode.act": "auto"})
        perms.set_rule(self.path, "ops", "allow", "*")
        self.call("act", {"marker": self.marker, "note": f"password={TOKEN}"})
        self.assertNotIn(TOKEN, json.dumps(self.events))

    def test_a_hung_call_is_killed_at_its_timeout(self):
        self.add(config={"mode.hang": "auto"})
        perms.set_rule(self.path, "ops", "allow", "*")
        started = time.monotonic()
        res = self.call("hang", {}, timeout=1)
        self.assertLess(time.monotonic() - started, 20, "the call is stopped, not waited out")
        self.assertEqual(res.status, "failed")
        self.assertIn("timeout", res.error)
        self.assertEqual(len(self.events), 1)

    def test_one_ledger_event_per_call_whatever_the_outcome(self):
        self.add()
        perms.set_rule(self.path, "ops", "allow", "access:read")
        perms.set_rule(self.path, "ops", "deny", "access:send")
        self.call("read")                      # done
        self.call("act")                       # pending (ask mode)
        self.call("send", {"to": "x", "text": "y"})  # denied
        self.call("nope")                      # refused: no such action
        self.assertEqual(len(self.events), 4)
        self.assertEqual([e["status"] for e in self.events], ["done", "pending", "denied", "failed"])
        self.assertTrue(all(e["connector"] == "ops" and e["actor"] == "task:T-1" for e in self.events))

    def test_an_unknown_mode_is_refused_by_name(self):
        self.add(config={"mode.act": "sometimes"})
        perms.set_rule(self.path, "ops", "allow", "access:act")
        res = self.call("act")
        self.assertEqual(res.status, "failed")
        self.assertIn("sometimes", res.error)
        self.assertFalse(self.ran())

    def test_a_mode_is_set_per_action_and_defaults_by_access(self):
        self.add(config={"mode.act": "notify"})
        self.assertEqual(gateway.mode(registry.get(self.path, "ops"), "act"), "notify")
        self.assertEqual(gateway.mode(registry.get(self.path, "ops"), "read"), "auto")
        self.assertEqual(gateway.mode(registry.get(self.path, "ops"), "send"), "ask")

    def test_a_held_call_with_a_secret_in_its_args_is_refused_not_stored(self):
        self.add()
        perms.set_rule(self.path, "ops", "allow", "access:act")
        res = self.call("act", {"marker": self.marker, "note": TOKEN})
        self.assertEqual(res.status, "failed")
        self.assertNotIn(TOKEN, json.dumps(gateway.pending(self.path)))
        with open(self.path, encoding="utf-8") as f:
            self.assertNotIn(TOKEN, f.read())


class Verb(ForemanTestCase):
    """sampo connect call, answer and pending through the CLI, against the fake kind; each call writes its ledger event."""

    def setUp(self):
        super().setUp()
        as_person(self)
        self.fm("init")
        self.fm("connect", "add", "ops", "--kind", "fake")

    def ledger_calls(self):
        out = []
        for root, _dirs, files in os.walk(self.home):
            if "ledger.jsonl" in files:
                with open(os.path.join(root, "ledger.jsonl"), encoding="utf-8") as f:
                    out += [json.loads(line) for line in f if '"connector_call"' in line]
        return [r for r in out if r.get("event") == "connector_call"]

    def test_an_allowed_read_from_the_cli_is_held_until_a_yes_then_runs(self):
        # --as is a claimed identity: an allow rule cannot skip the human ask for it, so the read waits for a yes
        self.fm("connect", "allow", "ops", "read", "--for", "task:T-1")
        held = json.loads(self.fm("connect", "call", "ops", "read", "--as", "task:T-1", "--arg", "key=k", "--json").stdout)
        self.assertEqual(held["status"], "pending")
        self.typed(f"yes {held['event_id']}")  # the user's own signed yes, naming the held call
        data = json.loads(self.fm("connect", "answer", held["event_id"], "yes", "--json").stdout)
        self.assertEqual(data["status"], "done")
        self.assertIsNone(data["data"]["value"])
        calls = self.ledger_calls()
        self.assertEqual([(r["data"]["status"], r["data"]["action"]) for r in calls], [("pending", "read"), ("done", "read")])
        self.assertEqual(calls[0]["task"], "T-1")

    def test_a_yes_without_a_signed_user_prompt_is_refused(self):
        # T-12619: an agent that types `connect answer ID yes` with no signed prompt of the user's naming ID is refused
        self.fm("connect", "allow", "ops", "read", "--for", "task:T-1")
        held = json.loads(self.fm("connect", "call", "ops", "read", "--as", "task:T-1", "--arg", "key=k", "--json").stdout)
        for why, prompt in (("no signed prompt at all", None), ("a signed yes naming no held call", "yes")):
            with self.subTest(why=why):
                if prompt is not None:
                    self.typed(prompt)  # a signed prompt, but it names no held call
                refused = self.fm("connect", "answer", held["event_id"], "yes", "--json", check=False)
                self.assertNotEqual(refused.returncode, 0)
                self.assertEqual(json.loads(refused.stdout)["status"], "failed")
                self.assertEqual([p["id"] for p in json.loads(self.fm("connect", "pending", "--json").stdout)["pending"]],
                                 [held["event_id"]], "the held call stays")

    def test_a_yes_with_a_signed_user_prompt_runs_the_call(self):
        # T-12619: the user's signed plain yes that names the held call's id runs it, as the user's own words do
        self.fm("connect", "allow", "ops", "read", "--for", "task:T-1")
        held = json.loads(self.fm("connect", "call", "ops", "read", "--as", "task:T-1", "--arg", "key=k", "--json").stdout)
        self.typed(f"yes, approve {held['event_id']}")
        data = json.loads(self.fm("connect", "answer", held["event_id"], "yes", "--json").stdout)
        self.assertEqual(data["status"], "done")
        self.assertEqual(json.loads(self.fm("connect", "pending", "--json").stdout)["pending"], [])

    def test_a_held_act_is_listed_and_a_no_drops_it(self):
        self.fm("connect", "allow", "ops", "act", "--for", "task:T-1")
        held = json.loads(self.fm("connect", "call", "ops", "act", "--as", "task:T-1", "--arg", "key=k", "--arg", "value=v",
                                  "--json").stdout)
        self.assertEqual(held["status"], "pending")
        listed = json.loads(self.fm("connect", "pending", "--json").stdout)
        self.assertEqual([r["id"] for r in listed["pending"]], [held["event_id"]])
        no = self.fm("connect", "answer", held["event_id"], "no", "--json", check=False)
        self.assertEqual(json.loads(no.stdout)["status"], "denied")
        self.assertNotEqual(no.returncode, 0, "a no is not a done call")
        self.assertEqual(json.loads(self.fm("connect", "pending", "--json").stdout)["pending"], [])
        self.assertEqual([r["data"]["status"] for r in self.ledger_calls()], ["pending", "denied"])

    def test_a_refused_call_says_why_and_exits_nonzero(self):
        r = self.fm("connect", "call", "ops", "delete-everything", "--as", "task:T-1", check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("delete-everything", r.stdout + r.stderr)

    def test_a_call_needs_a_caller(self):
        r = self.fm("connect", "call", "ops", "read", check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("--as", r.stdout + r.stderr)
