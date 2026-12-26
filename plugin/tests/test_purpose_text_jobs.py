"""T-5138: the model calls of the look-ahead, the steer meter and the playbook evals say which job they are and ask a
profile that does not avoid it.

Each call site sends `purpose=` (text, structured or reasoning) to models.complete, and picks its local profile through
moonscale.local_for, which drops a profile whose avoid names the job (models.route) and falls to the next usable one, or to
the no-model path when there is none."""
import ast
import os
import unittest
from unittest import mock

import helpers  # noqa: F401  (puts plugin/lib on the path)
from sampo import ahead, models, moonscale, playbooks, steermeter

JOBS = {"text", "structured", "reasoning"}
LIB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib", "sampo")


class Rec:
    """A complete stub that records each call's kwargs and answers `says`."""

    def __init__(self, says="NONE"):
        self.calls, self.says = [], says

    def __call__(self, prof, messages, **kw):
        self.calls.append(kw)
        return {"text": self.says}


PROF = {"name": "fake", "base_url": "http://127.0.0.1:1", "model": "m", "kind": "openai"}


class Sends(unittest.TestCase):
    def purposes(self, rec):
        self.assertTrue(rec.calls, "the site made no model call")
        return {k.get("purpose") for k in rec.calls}

    def test_the_look_ahead_ask_sends_structured(self):
        rec = Rec("NONE")
        with mock.patch.object(models, "complete", rec), mock.patch.object(ahead, "verbs", lambda: {"state"}):
            ahead._ask(PROF, "p", {"asked": 0})
        self.assertLessEqual(self.purposes(rec), JOBS)
        self.assertNotIn(None, self.purposes(rec))

    def test_the_look_ahead_score_sends_a_job(self):
        rec = Rec("YES")
        with mock.patch.object(models, "complete", rec):
            ahead._said(PROF, {"text": "check the cpu"}, "is the cpu high", {"asked": 0})
        self.assertLessEqual(self.purposes(rec), JOBS)
        self.assertNotIn(None, self.purposes(rec))

    def test_the_steer_meter_asks_send_structured(self):
        rec = Rec('{"same_as": "new"}')
        with mock.patch.object(models, "complete", rec), mock.patch.object(steermeter, "_standing", lambda: []):
            steermeter._ask_fold(PROF, "a message", [])
            steermeter._ask(PROF, {"said": "s", "earlier": [], "text": "a message"}, {})
        self.assertLessEqual(self.purposes(rec), JOBS)
        self.assertNotIn(None, self.purposes(rec))
        self.assertGreaterEqual(len(rec.calls), 2)

    def test_a_playbook_eval_on_a_local_profile_sends_text(self):
        for options in ({}, {"project": mock.sentinel.project}):
            rec = Rec("done")
            with self.subTest(**options), mock.patch.object(
                    playbooks, "local_profile", autospec=True, return_value=dict(PROF, max_out=512)) as profile, \
                    mock.patch.object(models, "complete", rec):
                playbooks.real_model("fake", **options)("a task", "a book")
                profile.assert_called_once_with("fake", project=options.get("project"))
                self.assertEqual(self.purposes(rec), {"text"})


class Picks(unittest.TestCase):
    def test_a_profile_that_avoids_the_job_is_passed_over(self):
        weak, good = dict(PROF, name="weak", avoid=["structured"]), dict(PROF, name="good")
        with mock.patch.object(moonscale, "_local", return_value=weak), \
                mock.patch.object(moonscale, "_locals", side_effect=lambda s, purpose="text", **kw: iter([weak, good])):
            self.assertEqual(moonscale.local_for(False, "structured")["name"], "good")
            self.assertEqual(moonscale.local_for(False, "text")["name"], "weak")  # it avoids another job only

    def test_when_every_profile_avoids_the_job_none_answers(self):
        weak = dict(PROF, name="weak", avoid=["text"])
        with mock.patch.object(moonscale, "_local", return_value=weak), \
                mock.patch.object(moonscale, "_locals", side_effect=lambda s, purpose="text", **kw: iter([weak])):
            self.assertIsNone(moonscale.local_for(False, "text"))

    def test_no_local_model_up_stays_none(self):
        with mock.patch.object(moonscale, "_local", return_value=None):
            self.assertIsNone(moonscale.local_for(False, "text"))

    def test_complete_refuses_a_profile_that_avoids_the_job(self):
        weak = dict(PROF, name="weak", avoid=["text"])
        with self.assertRaises(models.ModelError):
            models.complete(weak, [{"role": "user", "content": "x"}], purpose="text")


class CostBoundary(unittest.TestCase):
    def test_an_excluded_local_playbook_never_falls_through_to_a_paid_cli(self):
        weak = dict(PROF, avoid=["text"])
        with mock.patch.object(models, "resolve", return_value=weak), \
                mock.patch.object(moonscale, "_generative", return_value=iter([weak])), \
                mock.patch("sampo.ideas.run_child") as paid, mock.patch.object(models, "_complete") as local:
            with self.assertRaisesRegex(ValueError, "avoid"):
                playbooks.real_model("fake")("task", "")
            paid.assert_not_called()
            local.assert_not_called()

    def test_missing_local_or_disabled_server_does_not_switch_to_a_paid_cli(self):
        with mock.patch.object(moonscale, "_generative", return_value=iter([])), mock.patch("sampo.ideas.run_child") as paid:
            with mock.patch.object(models, "resolve", return_value=PROF), self.assertRaises(ValueError):
                playbooks.real_model("fake")("task", "")
            with mock.patch.object(models, "resolve", side_effect=models.ModelError("models here are off")), \
                    self.assertRaises(ValueError):
                playbooks.real_model("fake")("task", "")
            paid.assert_not_called()

    def test_cli_only_alias_is_distinct_from_an_unavailable_local_profile(self):
        with mock.patch.object(models, "resolve", side_effect=models.UnknownProfile("unknown")):
            self.assertIsNone(playbooks.local_profile("cli-only"))
            with self.assertRaises(ValueError):
                playbooks.local_profile(models.LOCAL[0][0])

    def test_an_excluded_job_cannot_reuse_a_cached_reply_or_call_the_model(self):
        weak = dict(PROF, avoid=["structured"])
        with mock.patch("sampo.respcache.get") as cached, mock.patch.object(models, "_complete") as ask:
            for job in ("structured", None, "guess"):
                with self.assertRaises(models.ModelError):
                    models.complete(weak, [], purpose=job, deterministic=True)
            cached.assert_not_called()
            ask.assert_not_called()

    def test_avoid_is_validated_and_exclusion_precedes_preference(self):
        for avoid in ("text", [], [None], ["typo"]):
            with self.assertRaises(models.ModelError):
                models._profile("weak", dict(PROF, avoid=avoid), "fixture")
        weak = models._profile("weak", dict(PROF, avoid=["text"]), "fixture")
        self.assertEqual(weak["avoid"], ["text"])
        targeted = dict(PROF, purposes=["text"])
        self.assertEqual(models.route([weak, PROF, targeted], "text"), [targeted])
        self.assertEqual(models.route([weak], "text"), [])


class Sites(unittest.TestCase):
    """Every model call of the three modules names its job and every local pick goes through local_for."""

    FILES = ("ahead.py", "steermeter.py", "playbooks.py")

    def calls(self, name):
        with open(os.path.join(LIB, name), encoding="utf-8") as f:
            tree = ast.parse(f.read())
        return [n for n in ast.walk(tree) if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)]

    def test_every_models_complete_call_sends_a_literal_job(self):
        seen = 0
        for name in self.FILES:
            for n in self.calls(name):
                if n.func.attr == "complete" and getattr(n.func.value, "id", "") == "models":
                    seen += 1
                    kw = {k.arg: k.value for k in n.keywords}
                    self.assertIn("purpose", kw, f"{name}:{n.lineno} sends no purpose")
                    self.assertIn(getattr(kw["purpose"], "value", None), JOBS, f"{name}:{n.lineno}")
        self.assertGreaterEqual(seen, 5)

    def test_no_site_picks_a_local_profile_around_the_router(self):
        for name in self.FILES:
            calls = self.calls(name)
            routed = {id(x) for n in calls if n.func.attr == "route" for a in n.args for x in ast.walk(a)}
            for n in calls:
                if getattr(n.func.value, "id", "") == "moonscale":
                    self.assertNotIn(n.func.attr, ("_local", "_locals"), f"{name}:{n.lineno}")
                    if n.func.attr == "_generative":  # the picker's own list: only inside models.route(..., job)
                        self.assertIn(id(n), routed, f"{name}:{n.lineno}")


if __name__ == "__main__":
    unittest.main()
