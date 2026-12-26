"""T-6096: a local model's first call loads it cold (168-235 s), so a local brief sends one warm-up request, detached, at
write time. It is skipped while a call to the profile (or its model) kept the model warm in the last WARM_IDLE_S, or a
warm-up started in the last WARM_WAIT_S is still loading it. The warm-up never fails a brief."""
import json
import os
import sys
import time
import unittest
from unittest import mock

from helpers import SampoTestCase

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "lib"))
from sampo import localruns  # noqa: E402
from sampo import models  # noqa: E402

NOW = 1_800_000_000.0
PROF = {"name": "jarvis", "model": "qwen-local", "base_url": "http://10.0.0.5:8766/v1", "kind": "openai"}


def stamp(secs_ago):
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(NOW - secs_ago))


class Warm(SampoTestCase):
    def calls(self, *rows):
        path = os.path.join(models.state_dir(), models.CALLS)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            for r in rows:
                f.write(json.dumps(r) + "\n")

    def test_no_call_and_no_warm_up_means_due(self):
        self.assertTrue(localruns.warm_due("jarvis", "qwen-local", NOW))

    def test_a_call_to_the_profile_in_the_idle_window_keeps_it_warm(self):
        self.calls({"ts": stamp(120), "to": "jarvis", "where": "remote", "from": "sampo code"})
        self.assertFalse(localruns.warm_due("jarvis", "qwen-local", NOW))

    def test_a_call_to_the_model_on_a_local_server_keeps_it_warm(self):
        self.calls({"ts": stamp(60), "to": "qwen-local", "where": "local", "from": "sampo code"})
        self.assertFalse(localruns.warm_due("jarvis", "qwen-local", NOW))

    def test_a_call_older_than_the_idle_window_does_not(self):
        self.calls({"ts": stamp(localruns.WARM_IDLE_S + 30), "to": "jarvis", "where": "remote"})
        self.assertTrue(localruns.warm_due("jarvis", "qwen-local", NOW))

    def test_the_newest_call_decides_and_other_profiles_do_not_count(self):
        self.calls({"ts": stamp(900), "to": "jarvis", "where": "remote"},
                   {"ts": stamp(20), "to": "someone-else", "where": "remote"})
        self.assertTrue(localruns.warm_due("jarvis", "qwen-local", NOW))
        self.calls({"ts": stamp(900), "to": "jarvis", "where": "remote"}, {"ts": stamp(20), "to": "jarvis", "where": "remote"})
        self.assertFalse(localruns.warm_due("jarvis", "qwen-local", NOW))

    def test_a_torn_first_line_of_the_tail_is_skipped(self):
        path = os.path.join(models.state_dir(), models.CALLS)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write('{"ts": "2026-11-2')  # a line cut by the tail read
            f.write("\n" + json.dumps({"ts": stamp(10), "to": "jarvis", "where": "remote"}) + "\n")
        self.assertFalse(localruns.warm_due("jarvis", "qwen-local", NOW))

    def test_a_warm_up_still_loading_is_not_started_again(self):
        localruns._stamp_warm("jarvis", NOW - 100)
        self.assertFalse(localruns.warm_due("jarvis", "qwen-local", NOW))

    def test_an_old_warm_up_stamp_says_nothing_now(self):
        localruns._stamp_warm("jarvis", NOW - localruns.WARM_WAIT_S - 5)
        self.assertTrue(localruns.warm_due("jarvis", "qwen-local", NOW))

    def test_a_brief_starts_one_detached_warm_up_then_none_while_it_is_due_not(self):
        with mock.patch.object(models, "resolve", return_value=dict(PROF)), mock.patch.object(localruns.subprocess, "Popen") as popen:
            self.assertTrue(localruns.warm_at_brief("jarvis", NOW))
            self.assertFalse(localruns.warm_at_brief("jarvis", NOW + 10))
        self.assertEqual(popen.call_count, 1)
        argv = popen.call_args[0][0]
        self.assertIn("-I", argv)
        self.assertEqual(argv[-1], "jarvis")
        self.assertTrue(popen.call_args[1].get("start_new_session"))  # detached: the brief never waits on the load
        with open(os.path.join(models.state_dir(), localruns.WARM_STAMP), encoding="utf-8") as f:
            self.assertEqual(json.load(f)["jarvis"], NOW)

    def test_a_warm_up_is_skipped_when_a_call_kept_the_model_warm(self):
        self.calls({"ts": stamp(30), "to": "jarvis", "where": "remote"})
        with mock.patch.object(models, "resolve", return_value=dict(PROF)), mock.patch.object(localruns.subprocess, "Popen") as popen:
            self.assertFalse(localruns.warm_at_brief("jarvis", NOW))
        popen.assert_not_called()

    def test_an_unresolvable_profile_costs_the_warm_up_not_the_brief(self):
        with mock.patch.object(models, "resolve", side_effect=models.ModelError("no such profile")), \
                mock.patch.object(localruns.subprocess, "Popen") as popen:
            self.assertFalse(localruns.warm_at_brief("gone", NOW))
        popen.assert_not_called()

    def test_the_warm_up_is_one_token_to_the_profile_and_waits_out_the_cold_load(self):
        with mock.patch.object(models, "resolve", return_value=dict(PROF)), \
                mock.patch.object(models, "complete", return_value="ok") as complete:
            self.assertTrue(localruns.warm("jarvis"))
        args, kw = complete.call_args
        self.assertEqual(args[0], PROF)
        self.assertEqual(kw["max_tokens"], 1)
        self.assertEqual(kw["timeout"], localruns.WARM_WAIT_S)

    def test_a_failed_warm_up_says_so_and_raises_nothing(self):
        with mock.patch.object(models, "resolve", return_value=dict(PROF)), \
                mock.patch.object(models, "complete", side_effect=models.ModelError("down")):
            self.assertFalse(localruns.warm("jarvis"))


if __name__ == "__main__":
    unittest.main()
