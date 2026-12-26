"""T-2643: fm doctor probes each pinned model name once a day with a one-line claude -p call."""
import datetime
import json
import os
import stat
import unittest
from unittest import mock

from helpers import ForemanTestCase

from sampo import doctor as d


class ModelProbe(ForemanTestCase):
    def stub(self, dead=(), expiry=None):
        """A fake claude on PATH: refuses the models in `dead`, logs every call."""
        bin_ = os.path.join(self.tmp, "bin")
        os.makedirs(bin_, exist_ok=True)
        log = os.path.join(self.tmp, "calls")
        path = os.path.join(bin_, "claude")
        with open(path, "w") as f:
            f.write("#!/bin/sh\necho \"$@\" >> %s\ncase \"$*\" in\n" % log)
            for m in dead:
                f.write("  *\"--model %s \"*) echo 'model not found' >&2; exit 1;;\n" % m)
            row = {"type": "result", "is_error": False, "total_cost_usd": 0, "result": "OK"}
            if expiry is not None:
                row["credential_expires_at"] = expiry
            f.write(f"esac\ncat >/dev/null\necho '{json.dumps(row)}'\n")
        os.chmod(path, os.stat(path).st_mode | stat.S_IXUSR)
        self._path = os.environ["PATH"]
        os.environ["PATH"] = bin_ + os.pathsep + self._path
        self.addCleanup(lambda: os.environ.__setitem__("PATH", self._path))
        return log

    def calls(self, log):
        return len(open(log).read().splitlines()) if os.path.exists(log) else 0

    def test_dead_model_warns_names_module_and_caches(self):
        log = self.stub(dead=["opus"])
        r = d.check_model_pins()
        self.assertEqual(r.status, "WARN")
        self.assertIn("opus", r.detail)
        self.assertIn("rune", r.detail)
        self.assertNotIn("haiku", r.detail)
        n = self.calls(log)
        self.assertGreater(n, 0)
        r2 = d.check_model_pins()  # same day: from the cache, no new calls
        self.assertEqual(r2.status, "WARN")
        self.assertEqual(self.calls(log), n)

    def test_fresh_probe_warns_without_caching_another_profiles_expiry(self):
        expiry = datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(days=5)
        log = self.stub(expiry=expiry.isoformat())
        pins = {"opus": ["rune"]}
        result = d.check_model_pins(pins)
        self.assertEqual(result.status, "WARN")
        self.assertIn("within 5 days", result.detail)
        self.assertNotIn(expiry.isoformat(), result.detail)
        self.assertEqual(d.check_model_pins(pins).status, "PASS")
        self.assertEqual(self.calls(log), 1)

    def test_bad_expiry_cannot_change_the_probe_result(self):
        self.stub(expiry={"unexpected": "private"})
        self.assertEqual(d.check_model_pins({"opus": ["rune"]}).status, "PASS")

    def test_quiet_when_all_answer(self):
        self.stub()
        self.assertEqual(d.check_model_pins().status, "PASS")

    def test_paused_skips_the_probe_and_is_not_cached(self):
        """T-4196: the probe starts a claude child, which a pause refuses: the doctor died of it, every gate run with it."""
        from sampo import core as c
        log = self.stub(dead=["opus"])
        # T-14694: only the question is stubbed. A pause really set here is the user's, and inside a live session (its id in
        # the environment) set_panic(False) rightly refuses to lift it
        with mock.patch.dict(os.environ, {"CLAUDE_CODE_SESSION_ID": "fixture-session"}):
            with mock.patch.object(c, "panicked", return_value=True):
                r = d.check_model_pins()
            self.assertEqual(r.status, "PASS")
            self.assertIn("paused", r.detail)
            self.assertEqual(self.calls(log), 0)
            self.assertEqual(d.check_model_pins().status, "WARN")  # the skip was not cached for the day

    def test_a_projects_own_pause_skips_the_probe_too(self):
        # T-14694: the probe's child is refused by the project's hold as by the machine's, and the doctor died of it again:
        # exit 2, so a full check could not pass in a paused project
        from sampo import core as c
        log = self.stub(dead=["opus"])
        self.fm("init")
        p = c.find_project(self.repo)
        c.set_project_pause(p, True)
        with mock.patch.object(c, "launch_target", return_value=p):
            r = d.check_model_pins()
        self.assertEqual(r.status, "PASS")
        self.assertIn("paused", r.detail)
        self.assertEqual(self.calls(log), 0)
        self.assertEqual(d.check_model_pins().status, "WARN", "the skip was not cached for the day")

    def test_quiet_without_claude(self):
        old = os.environ["PATH"]
        os.environ["PATH"] = os.path.join(self.tmp, "empty")
        self.addCleanup(lambda: os.environ.__setitem__("PATH", old))
        self.assertEqual(d.check_model_pins().status, "PASS")

    def test_auth_status_expiry_warns_every_run(self):  # T-10930: never cached, so each doctor run reads the login again
        bin_ = os.path.join(self.tmp, "bin")
        os.makedirs(bin_, exist_ok=True)
        soon = (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(days=3)).strftime(
            "%Y-%m-%dT%H:%M:%S.000Z")
        status = os.path.join(self.tmp, "status.json")
        with open(status, "w", encoding="utf-8") as f:
            json.dump({"loggedIn": True, "authMethod": "claude.ai", "loginExpiresAt": soon}, f, indent=2)
        path = os.path.join(bin_, "claude")
        with open(path, "w") as f:
            f.write('#!/bin/sh\nif [ "$1 $2" = "auth status" ]; then cat %s; fi\n' % status)
        os.chmod(path, os.stat(path).st_mode | stat.S_IXUSR)
        with mock.patch.dict(os.environ, {"PATH": bin_ + os.pathsep + os.environ["PATH"]}):
            for _ in range(2):  # T-10930: one check per run (check_login_expiry, the doctor's only login read)
                r = d.check_login_expiry()
                self.assertEqual((r.name, r.status), ("claude login", "WARN"))
                self.assertIn("expires in 3 days", r.detail)
            with open(status, "w", encoding="utf-8") as f:
                json.dump({"loggedIn": True, "loginExpiresAt": "2099-01-01T00:00:00.000Z"}, f)
            self.assertEqual(d.check_login_expiry().status, "PASS")


if __name__ == "__main__":
    unittest.main()
