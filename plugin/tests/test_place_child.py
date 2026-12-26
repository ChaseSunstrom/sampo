"""T-5246 (slice of T-4324): place_capture offers an open big task (XL, HUGE or GIANT) as `child`, and every verdict keeps
the model's answer it got in `model` (shadow, live, or None when no backend answered). models.decide is stubbed: it is
the one place a model is asked, as in test_place.py."""
import json
from unittest import mock

from helpers import ForemanTestCase

from sampo import core as c
from sampo import models
from sampo import place


class Stub:
    """models.decide's stand-in: answers (choice, probability, cleared); keeps every question it was asked. With no
    rule it is a backend's call (no answer when it refuses); with the rule it is the booking call (the rule's answer)."""

    def __init__(self, choice=None, probability=0.9, backend="local-a", fail=False):
        self.choice, self.probability, self.backend, self.fail = choice, probability, backend, fail
        self.calls = []

    def __call__(self, kind, prompt, choices, rule=None, bar=0.8, **kw):
        self.calls.append({"kind": kind, "prompt": prompt, "choices": choices, "rule": rule(prompt) if rule else None})
        if self.fail:
            raise RuntimeError("backend down")
        if self.choice is None:
            if rule is None:
                return None
            verb, pr = rule(prompt)
            return {"choice": verb, "probability": pr, "backend": "rule", "cleared": False, "tried": []}
        return {"choice": self.choice, "probability": self.probability, "backend": self.backend,
                "cleared": self.probability >= bar, "tried": []}


class PlaceChild(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        new = ("--tier", "S", "--ac", "works :: true", "--step", "do it")
        self.fm("task", "new", "Add the parser cache layer", "--type", "FEATURE", *new)  # T-0001, open, small
        self.fm("task", "new", "Fix the importer retry loop", "--type", "FIX", *new)  # T-0002, open, small
        self.fm("task", "new", "Render the settings dialog", "--type", "FEATURE", "--scope",
                "plugin/lib/sampo/dialog.py", *new)  # T-0003, open, small, scoped
        self.fm("task", "new", "Retire the legacy export pipeline", "--type", "FEATURE", "--scope",
                "plugin/lib/export/legacy.py", *new)  # T-0004, done below, big
        self.fm("task", "new", "Rebuild the scheduler core", "--type", "FEATURE", "--scope",
                "plugin/lib/sched/core.py", *new)  # T-0005, open, big, scope covers a file
        self.fm("task", "new", "Migrate the billing ledger", "--type", "FEATURE", *new)  # T-0006, open, big, by title
        self.fm("task", "new", "Trim the old audit trail", "--type", "FEATURE", "--scope",
                "plugin/lib/audit/old.py", *new)  # T-0007, dropped below, big
        self.fm("task", "new", "Overhaul the sampo modules", "--type", "FEATURE", "--scope",
                "plugin/lib/sampo/*.py", *new)  # T-0008, open, big, a broad glob over the dialog's file
        self.p = c.find_project(self.repo)
        self.set_brief("T-0004", status="done", tier="HUGE")
        self.set_brief("T-0005", tier="HUGE")
        self.set_brief("T-0006", tier="XL")
        self.set_brief("T-0007", status="dropped", tier="HUGE")
        self.set_brief("T-0008", tier="HUGE")

    def set_brief(self, tid, **meta):
        b = c.find_brief(self.p, tid)
        b.meta.update(meta)
        c.save_brief(self.p, b)

    def place(self, text, type_="FEATURE", scope=(), stub=None, live=True):
        backend = {"name": "local-a", "profile": {}, "local": True}  # the loop asks it; decide is stubbed
        with mock.patch.object(models, "decide", stub or Stub()), mock.patch.object(models, "live", return_value=live):
            return place.place_capture(self.p, text, type_, scope, backends=[backend])

    def test_a_big_open_task_whose_scope_covers_a_named_file_is_offered_as_child(self):
        text = "The scheduler core retry in plugin/lib/sched/core.py drops jobs"
        got = self.place(text)
        self.assertEqual((got["where"], got["target"], got["backend"]), ("join", "T-0005", "rule"))  # the rule never picks child
        self.assertEqual(place.candidates(self.p, text, "FEATURE")["child"][0], "T-0005")
        self.assertIn("T-0005", got["reason"])
        self.assertLess(got["probability"], place.BAR)

    def test_a_closed_or_small_task_is_never_a_child_target(self):
        dup = self.place("Retire the legacy export pipeline")  # done and big: a duplicate, not a child
        self.assertEqual((dup["where"], dup["target"]), ("duplicate", "T-0004"))
        self.assertNotIn("child", place.candidates(self.p, "Retire the legacy export pipeline", "FEATURE"))
        under_done = self.place("Trim plugin/lib/export/legacy.py output")  # the done big task's file is no open task's
        self.assertEqual((under_done["where"], under_done["target"]), ("new", None))
        dropped = self.place("Trim plugin/lib/audit/old.py output")  # a dropped big task is never a target
        self.assertEqual((dropped["where"], dropped["target"]), ("new", None))
        small = self.place("The settings dialog cancel button misaligns in plugin/lib/sampo/dialog.py", "FIX")  # small: a join
        self.assertEqual((small["where"], small["target"]), ("join", "T-0003"))
        self.assertNotIn("child", place.candidates(self.p, "The settings dialog cancel button misaligns in plugin/lib/sampo/dialog.py", "FIX"))

    def test_a_big_merge_or_join_target_is_also_offered_as_a_child(self):
        merge = self.place("Migrate the billing ledger to the new store", "FEATURE")  # same type, big
        self.assertEqual((merge["where"], merge["target"]), ("merge", "T-0006"))  # the rule keeps its own verdict
        self.assertEqual(place.candidates(self.p, "Migrate the billing ledger to the new store", "FEATURE")["child"][0], "T-0006")
        join = self.place("Migrate the billing ledger to the new store", "FIX")  # another type, big
        self.assertEqual((join["where"], join["target"]), ("join", "T-0006"))
        self.assertEqual(place.candidates(self.p, "Migrate the billing ledger to the new store", "FIX")["child"][0], "T-0006")

    def test_a_narrower_small_scope_joins_over_a_broader_big_one(self):
        got = self.place("The settings dialog cancel button misaligns in plugin/lib/sampo/dialog.py", "FIX")  # T-0003 exact, T-0008 glob
        self.assertEqual((got["where"], got["target"]), ("join", "T-0003"))

    def test_the_child_is_offered_to_the_model_as_a_choice(self):
        stub = Stub("child", 0.5)
        self.place("The scheduler core retry in plugin/lib/sched/core.py drops jobs", stub=stub)
        self.assertEqual(set(stub.calls[0]["choices"]), {"new", "join", "child"})
        self.assertIsNone(stub.calls[0]["rule"])  # a backend is asked alone (T-5246)
        self.assertIn("T-0005", stub.calls[0]["prompt"])

    def test_a_model_answer_under_the_rules_own_confidence_is_still_kept(self):
        prof = {"name": "local-a", "profile": {"kind": "chat"}, "local": True}
        with mock.patch.object(models, "complete", return_value={"text": json.dumps({"choice": "new", "probability": 0.65})}), \
                mock.patch.object(models, "live", return_value=True):
            got = place.place_capture(self.p, "The scheduler core retry in plugin/lib/sched/core.py drops jobs", "FEATURE", (),
                                      backends=[prof])
        self.assertEqual((got["where"], got["backend"]), ("join", "rule"))  # under the bar: the rule's verdict
        self.assertEqual(got["model"], {"choice": "new", "probability": 0.65, "backend": "local-a", "cleared": False})

    def test_an_answer_a_backend_gave_survives_a_later_backend_that_raises(self):
        def decide(kind, prompt, choices, rule=None, bar=0.8, backends=None, **kw):
            if backends[0]["name"] == "local-b":
                raise RuntimeError("local-b: down")
            return {"choice": "new", "probability": 0.75, "backend": "local-a", "cleared": False, "tried": []}
        bs = [{"name": "local-a", "profile": {}, "local": True}, {"name": "local-b", "profile": {}, "local": True}]
        with mock.patch.object(models, "decide", decide), mock.patch.object(models, "live", return_value=True):
            got = place.place_capture(self.p, "The scheduler core retry in plugin/lib/sched/core.py drops jobs", "FEATURE", (),
                                      backends=bs)
        self.assertEqual((got["where"], got["backend"]), ("join", "rule"))
        self.assertEqual(got["model"]["choice"], "new")

    def test_the_model_field_keeps_the_answer_it_got_in_shadow_live_and_none(self):
        text = "The scheduler core retry in plugin/lib/sched/core.py drops jobs"
        shadow = self.place(text, stub=Stub("new", 0.95), live=False)
        self.assertEqual((shadow["where"], shadow["backend"]), ("join", "rule"))
        self.assertIn("shadow", shadow["reason"])
        self.assertEqual(shadow["model"], {"choice": "new", "probability": 0.95, "backend": "local-a", "cleared": True})
        live = self.place(text, stub=Stub("new", 0.95), live=True)
        self.assertEqual((live["where"], live["target"], live["backend"]), ("new", None, "local-a"))
        self.assertEqual(live["model"], {"choice": "new", "probability": 0.95, "backend": "local-a", "cleared": True})
        under = self.place(text, stub=Stub("new", 0.5))
        self.assertEqual((under["where"], under["backend"]), ("join", "rule"))
        self.assertEqual(under["model"], {"choice": "new", "probability": 0.5, "backend": "local-a", "cleared": False})
        for stub in (Stub(None), Stub(fail=True)):  # no backend answered: nothing to keep
            self.assertIsNone(self.place(text, stub=stub)["model"])
        self.assertIsNone(self.place("Something nobody asked yet")["model"])  # nothing to land on: no model asked
