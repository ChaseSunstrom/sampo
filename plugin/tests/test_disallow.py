"""T-15175: `sampo task set ID --disallow CATEGORY` takes a guard permission back from a task. Anybody may narrow the list,
nothing on the way may widen it, and the next guarded call of a session that is already running is judged without it."""
from unittest import mock

from helpers import ForemanTestCase

from sampo import core as c
from sampo import grants, selfgate

SYSTEM, SECRET = "systemctl stop nginx", "cat ~/.ssh/id_rsa"


class Disallow(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.fm("task", "new", "shared task", "--type", "FIX", "--tier", "S", "--ac", "x :: true", "--step", "one", "--focus")
        self.p = c.find_project(self.repo)

    def allow(self, *cats):
        with c.lock(self.p.dir):
            b = c.find_brief(self.p, "T-0001")
            b.meta["allow"] = list(cats)
            c.save_brief(self.p, b)

    def allowed(self):
        return c.find_brief(self.p, "T-0001").meta.get("allow") or []

    def take(self, *cats, check=True, **kw):
        return self.fm("task", "set", "T-0001", *[x for cat in cats for x in ("--disallow", cat)], check=check, **kw)

    def refused(self, cmd, **extra):
        r = self.hook("PreToolUse", {"tool_name": "Bash", "tool_input": {"command": cmd}, **extra})
        return r.returncode == 2 or '"deny"' in r.stdout

    def events(self, kind="grant_withdrawn"):
        return c.ledger_events(self.p, (kind,), task="T-0001")

    def test_the_next_call_of_a_running_session_is_refused(self):
        self.fm("task", "set", "T-0001", "--allow", "system", "--allow", "credentials")
        for who in ({}, {"agent_id": "agent-a"}):  # one session, its lead and an agent of it
            self.assertFalse(self.refused(SYSTEM, **who))
            self.assertFalse(self.refused(SECRET, **who))
        for cat in ("credentials", "core"):  # the guard lets anybody say it, for a user-only category too
            self.assertFalse(self.refused(f"sampo task set T-0001 --disallow {cat}", agent_id="agent-a"))
        self.take("credentials")
        for who in ({}, {"agent_id": "agent-a"}):
            self.assertTrue(self.refused(SECRET, **who))
            self.assertFalse(self.refused(SYSTEM, **who), "the other permission stands")
        self.take("system")
        self.assertTrue(self.refused(SYSTEM))

    def test_it_is_written_to_the_tasks_log_and_the_ledger(self):
        self.allow("system", "publish")
        self.assertIn("system", self.take("system").stdout)
        self.assertEqual(self.allowed(), ["publish"])
        self.assertIn("guard authorization taken back: system", c.find_brief(self.p, "T-0001").section("Log"))
        self.assertEqual([e["data"]["allow"] for e in self.events()], [["system"]])

    def test_nothing_widens(self):
        self.allow("system", "publish", "system")
        for cat in ("sys", "systems", "xsystem", "System", "--system", "", " ", ",", "core", "system=publish"):
            with self.subTest(cat=cat):
                self.fm("task", "set", "T-0001", f"--disallow={cat}", check=False)
                self.assertEqual(self.allowed(), ["system", "publish", "system"])
        self.take(" system , credentials", "system")  # a list with spaces, one that isn't there, one named twice
        self.assertEqual(self.allowed(), ["publish"], "each copy of it is gone")
        self.assertEqual(self.fm("task", "set", "T-0001", "--allow", "system", "--disallow", "publish", check=False).returncode, 1)
        self.assertEqual(self.allowed(), ["publish"], "one call gives or takes, never both")

    def test_one_that_is_not_there_or_not_known_is_said_and_leaves_the_brief(self):
        self.allow("system")
        path = c.find_brief(self.p, "T-0001").path
        with open(path) as f:
            before = f.read()
        r = self.take("publish")
        self.assertIn("publish is not on T-0001's list", r.stdout)
        self.assertIn("system", r.stdout)
        r = self.take("system", "credentals", check=False)
        self.assertEqual(r.returncode, 1, "a misspelt name must not read as taken back")
        self.assertIn("credentals", r.stderr)
        self.assertIn("credentials", r.stderr)
        with open(path) as f:
            self.assertEqual(f.read(), before)
        self.assertEqual([e["data"]["allow"] for e in self.events()], [["publish"]], "a run may hold a yes the list does not show")

    def test_a_builder_may_narrow(self):
        from sampo import cli
        self.allow("system")
        args = cli.build_parser().parse_args(["task", "set", "T-0001", "--disallow", "system"])
        with mock.patch.object(c, "builder_why", return_value="a lane"):
            cli.task_set(self.p, args)
        self.assertEqual(self.allowed(), [])

    def test_a_standing_yes_that_still_covers_it_is_named(self):
        self.allow("core")
        meta = c.read_meta(self.p)
        meta["standing"] = {"core": c.now()}
        with mock.patch.object(c, "consent_standing", return_value={"core"}):
            from sampo import cli
            import contextlib
            import io
            args = cli.build_parser().parse_args(["task", "set", "T-0001", "--disallow", "core"])
            with contextlib.redirect_stdout(io.StringIO()) as said:
                cli.task_set(self.p, args)
        self.assertIn("standing", said.getvalue())

    def test_a_publish_run_does_not_give_it_back(self):
        # a ship that fails gives its publish grant back unless the newest word on it is a no
        self.fm("task", "set", "T-0001", "--allow", "publish")
        self.assertFalse(grants.said_no(self.p, "T-0001", "publish"))
        self.take("publish")
        self.assertTrue(grants.said_no(self.p, "T-0001", "publish"))

    def test_a_used_core_yes_no_longer_passes_a_refused_commit(self):
        b = c.find_brief(self.p, "T-0001")
        c.log_event(self.p, "self_change_refused", task=b.id, data={"sha": "abc"})
        c.log_event(self.p, "approval_granted", task=b.id, data={"allow": ["core"]})
        self.assertTrue(selfgate.approved(self.p, b, "abc"))
        self.allow("core")
        self.take("core")
        self.assertFalse(selfgate.approved(self.p, b, "abc"))

    def test_the_grant_says_how_it_ends(self):
        r = self.fm("task", "set", "T-0001", "--allow", "system")
        self.assertIn("sampo task set T-0001 --disallow system", r.stdout)

    def yes(self, sha="abc", via=":yes"):
        selfgate._log_pass(self.p, c.find_brief(self.p, "T-0001"), sha, via)

    def test_a_recorded_yes_pass_ends_with_its_core_yes(self):
        b = c.find_brief(self.p, "T-0001")
        with mock.patch.object(selfgate, "_secret", return_value=b"k" * 32):
            def passed():
                return selfgate.passed(self.p, ["abc", "own"])
            c.log_event(self.p, "self_change_refused", task=b.id, data={"sha": "abc"})
            c.log_event(self.p, "approval_granted", task=b.id, data={"allow": ["core"]})
            self.yes()
            self.yes("own", "")  # the gate passed this one by itself
            self.assertEqual(passed(), {"abc", "own"})
            c.log_event(self.p, "grant_withdrawn", task="T-0002", data={"allow": ["core"]})
            c.log_event(self.p, "grant_withdrawn", task=b.id, data={"allow": ["publish"]})
            self.assertEqual(passed(), {"abc", "own"}, "another task's yes, or another permission, is not this one")
            self.take("core")
            self.assertEqual(passed(), {"own"})
            self.yes()  # a hold that read the yes just before it went writes its record just after
            self.assertEqual(passed(), {"own"})
            c.log_event(self.p, "approval_granted", task=b.id, data={"allow": ["core"]})
            self.assertEqual(passed(), {"own"}, "a new yes is recorded anew, it revives no old record")
            self.assertTrue(selfgate.approved(self.p, b, "abc"))
            self.yes()
            self.assertEqual(passed(), {"abc", "own"})

    def test_a_ledger_that_cannot_be_read_passes_nothing(self):
        import os
        b = c.find_brief(self.p, "T-0001")
        live = os.path.join(self.p.dir, "ledger.jsonl")
        with mock.patch.object(selfgate, "_secret", return_value=b"k" * 32):
            c.log_event(self.p, "self_change_refused", task=b.id, data={"sha": "abc"})
            c.log_event(self.p, "approval_granted", task=b.id, data={"allow": ["core"]})
            self.yes()
            os.makedirs(os.path.join(self.p.dir, "archive"), exist_ok=True)
            os.rename(live, os.path.join(self.p.dir, "archive", "ledger-2026-11.jsonl"))
            os.mkdir(live)  # the older month still reads, the newest lines do not
            self.assertEqual(selfgate.passed(self.p, ["abc"]), set())
            self.assertFalse(selfgate.approved(self.p, b, "abc"))
            self.assertTrue(grants.said_no(self.p, b.id, "core"))

    def test_a_races_side_loses_its_copy(self):
        self.fm("task", "new", "a side", "--type", "FIX", "--tier", "S", "--ac", "x :: true", "--step", "one")
        self.allow("system", "publish")
        with c.lock(self.p.dir):
            side = c.find_brief(self.p, "T-0002")
            side.meta.update(race_of="T-0001", allow=["system", "publish"])  # as lanes.race copies it
            c.save_brief(self.p, side)
        self.assertIn("T-0002", self.take("system").stdout)
        self.assertEqual(c.find_brief(self.p, "T-0002").meta["allow"], ["publish"])
        self.assertEqual([e["data"]["allow"] for e in c.ledger_events(self.p, ("grant_withdrawn",), task="T-0002")], [["system"]])

    def spent(self, tid="T-0001"):
        """A yes for publish that a ship has taken off the list to use, and gives back if its push fails."""
        c.log_event(self.p, "approval_granted", task=tid, data={"allow": ["publish"]})
        self.assertFalse(grants.said_no(self.p, tid, "publish"))

    def test_a_race_side_with_the_yes_in_use_does_not_get_it_back(self):
        self.fm("task", "new", "a side", "--type", "FIX", "--tier", "S", "--ac", "x :: true", "--step", "one")
        self.allow("publish", "system")
        with c.lock(self.p.dir):
            side = c.find_brief(self.p, "T-0002")
            side.meta.update(race_of="T-0001", allow=["system"])  # its copy of publish is in use
            c.save_brief(self.p, side)
        self.spent("T-0002")
        self.take("publish")
        self.assertTrue(grants.said_no(self.p, "T-0002", "publish"))
        self.assertEqual(c.find_brief(self.p, "T-0002").meta["allow"], ["system"])

    def test_a_withdrawal_with_an_unread_ledger_file_still_lasts(self):
        import os
        self.spent()
        broken = os.path.join(self.p.dir, "archive", "ledger-2026-10.jsonl")
        os.makedirs(broken)  # a file that does not open
        self.take("publish")
        os.rmdir(broken)
        self.assertTrue(grants.said_no(self.p, "T-0001", "publish"), "the run may not give it back once the ledger reads again")

    def test_a_ledger_that_takes_no_line_fails_the_withdrawal_aloud(self):
        from sampo import cli
        self.allow("system")
        args = cli.build_parser().parse_args(["task", "set", "T-0001", "--disallow", "system"])
        with mock.patch.object(c, "log_event", side_effect=OSError(13, "Permission denied")), \
                self.assertRaisesRegex(c.PolicyError, "T-0001 keeps its list.*Permission denied"):
            cli.task_set(self.p, args)
        self.assertEqual(self.allowed(), ["system"])
