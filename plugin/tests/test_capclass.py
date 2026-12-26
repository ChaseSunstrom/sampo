"""T-5245: capclass.classify gives a capture's type and tier, each a verdict (choice, backend, probability, reason, rule,
model). A tag the user typed stands with no model call; an untagged type is the rule's FEATURE and an untagged tier the
rule's guess_tier of the chosen type. A use asked of a model only when it is live, one models.decide call per use under
the rule and BAR; a cleared answer replaces the rule, anything else keeps it. Shadow rows keep the rule as their path.
One deadline is shared: type first, tier gets what is left; a raise, a slow backend or a sensitive project leaves the
rule. models.decide, models.live_decision and models.shadow are stubbed: they are the only places a model is asked or logged."""
import time
from unittest import mock

from helpers import ForemanTestCase, recorded_exam

from sampo import capclass
from sampo import core as c
from sampo import models

KEYS = {"choice", "backend", "probability", "reason", "rule", "model"}


class Stub:
    """models.decide's stand-in: per kind an answer (choice, probability), an exception to raise, or ('sleep', secs)
    then an answer; a kind with no answer gets the rule's booked answer (backend 'rule', not cleared)."""

    def __init__(self, answers=None, backend="local-a"):
        self.answers, self.backend = answers or {}, backend
        self.calls = []

    def __call__(self, kind, prompt, choices, rule=None, bar=0.8, p=None, backends=None, timeout=60, ref=None):
        verb, pr = rule(prompt)
        self.calls.append({"kind": kind, "prompt": prompt, "backends": backends, "timeout": timeout, "rule": verb})
        got = self.answers.get(kind)
        if backends is not None and len(backends) == 0:  # decide asks no backend: the rule's booked answer
            got = None
        if isinstance(got, BaseException):
            raise got
        if isinstance(got, tuple) and got and got[0] == "sleep":
            time.sleep(got[1])
            got = got[2]
        if got is None:
            return {"choice": verb, "probability": pr, "backend": "rule", "cleared": False, "tried": []}
        choice, prob = got
        return {"choice": choice, "probability": prob, "backend": self.backend, "cleared": prob >= bar, "tried": []}


class Classify(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        self.live_uses = set()
        self.shadow_rows = []
        self.backends = [{"name": "local-a", "profile": {}, "local": True, "own": True}]
        self.sensitive = False

    def live_row(self, p, use):
        return f"model-live: {use}: exam s30-001" if use in self.live_uses else None

    def run_classify(self, text, stub=None, type_=None, tier=None, backends=None, timeout=8, live=(), sensitive=None,
                     own=None):
        stub = stub or Stub()
        self.live_uses = set(live)
        rows = self.shadow_rows
        def shadow(p, use, text_, path, task=None, *, local_input=False):
            rows.append((use, path))
        flag = self.sensitive if sensitive is None else sensitive
        with mock.patch.object(models, "decide", stub), \
                mock.patch.object(models, "live_decision", self.live_row), \
                mock.patch.object(models, "shadow", shadow), \
                mock.patch.object(models, "own_backends", own or (lambda n=2: list(self.backends))), \
                mock.patch.object(capclass, "_sensitive", return_value=flag):
            got = capclass.classify(self.p, text, type_, tier, backends=backends, timeout=timeout)
        return got, stub

    def test_a_verdict_has_the_fields_and_the_left_time(self):
        got, _ = self.run_classify("Add the parser cache layer")
        self.assertEqual(set(got), {"type", "tier", "left"})
        self.assertEqual(set(got["type"]), KEYS)
        self.assertEqual(set(got["tier"]), KEYS)
        self.assertTrue(0 <= got["left"] <= 8)

    def test_a_tag_the_user_typed_stands_with_no_model_call(self):
        stub = Stub({"intake-type": ("FIX", 0.99), "intake-tier": ("XL", 0.99)})
        got, _ = self.run_classify("Make it faster", stub, type_="FEATURE", tier="S",
                                   live=("intake-type", "intake-tier"))
        self.assertEqual((got["type"]["choice"], got["type"]["backend"], got["type"]["probability"]),
                         ("FEATURE", "user", 1.0))
        self.assertEqual((got["tier"]["choice"], got["tier"]["backend"]), ("S", "user"))
        self.assertEqual(stub.calls, [])
        self.assertEqual(self.shadow_rows, [])

    def test_a_tag_is_normalised_and_checked(self):
        got, _ = self.run_classify("x", type_="bug", tier="m")
        self.assertEqual((got["type"]["choice"], got["tier"]["choice"]), ("FIX", "M"))
        with self.assertRaises(ValueError):
            self.run_classify("x", type_="NOPE")
        with self.assertRaises(ValueError):
            self.run_classify("x", tier="HUGER")

    def test_an_untagged_request_in_shadow_is_the_rule_with_no_model_call(self):
        stub = Stub()
        got, _ = self.run_classify("Add the parser cache layer", stub)
        self.assertEqual(got["type"]["choice"], "FEATURE")
        self.assertEqual((got["type"]["backend"], got["type"]["model"]), ("rule", None))
        self.assertIn("shadow", got["type"]["reason"])
        self.assertEqual(got["tier"]["choice"], c.guess_tier("FEATURE", "Add the parser cache layer"))
        self.assertEqual(stub.calls, [])
        self.assertEqual([use for use, _ in self.shadow_rows], ["intake-type", "intake-tier"])

    def test_the_shadow_row_keeps_the_rule_even_when_a_live_model_answered(self):
        stub = Stub({"intake-type": ("FIX", 0.95)})
        got, _ = self.run_classify("Fix the importer retry loop", stub, live=("intake-type",))
        self.assertEqual(got["type"]["choice"], "FIX")
        self.assertIn(("intake-type", "FEATURE"), self.shadow_rows)

    def test_a_live_use_above_the_bar_answers_with_its_backend_and_probability(self):
        stub = Stub({"intake-type": ("RESEARCH", 0.91), "intake-tier": ("L", 0.85)})
        got, _ = self.run_classify("Compare two vector stores", stub, live=("intake-type", "intake-tier"))
        self.assertEqual(got["type"]["choice"], "RESEARCH")
        self.assertEqual((got["type"]["backend"], got["type"]["probability"]), ("local-a", 0.91))
        self.assertIn("local-a read it as RESEARCH at 91%", got["type"]["reason"])
        self.assertEqual((got["tier"]["choice"], got["tier"]["backend"]), ("L", "local-a"))
        self.assertEqual({c_["kind"] for c_ in stub.calls}, {"intake-type", "intake-tier"})

    def test_a_live_answer_under_the_bar_keeps_the_rule_and_the_model_answer_beside_it(self):
        stub = Stub({"intake-type": ("FIX", 0.5)})
        got, _ = self.run_classify("Something odd", stub, live=("intake-type",))
        self.assertEqual((got["type"]["choice"], got["type"]["backend"]), ("FEATURE", "rule"))
        self.assertEqual(got["type"]["rule"], "FEATURE")
        self.assertEqual((got["type"]["model"]["choice"], got["type"]["model"]["cleared"]), ("FIX", False))
        self.assertIn("under the 80% bar", got["type"]["reason"])

    def test_a_steward_head_that_is_live_is_asked_under_its_own_name(self):
        stub = Stub({"steward-intake-type": ("CLEAN", 0.9)})
        got, _ = self.run_classify("Tidy the docs folder", stub, live=("steward-intake-type",))
        self.assertEqual(got["type"]["choice"], "CLEAN")
        self.assertEqual(stub.calls[0]["kind"], "steward-intake-type")

    def test_a_backend_that_raises_leaves_the_rule(self):
        stub = Stub({"intake-type": RuntimeError("backend down")})
        got, _ = self.run_classify("Fix the importer", stub, live=("intake-type",))
        self.assertEqual((got["type"]["choice"], got["type"]["backend"]), ("FEATURE", "rule"))
        self.assertIn("raised", got["type"]["reason"])

    def test_a_backend_past_the_deadline_leaves_the_rule_and_returns_in_time(self):
        stub = Stub({"intake-type": ("sleep", 2.0, ("FIX", 0.95))})
        start = time.monotonic()
        got, _ = self.run_classify("Fix the importer", stub, live=("intake-type",), timeout=0.3)
        self.assertLess(time.monotonic() - start, 1.5)
        self.assertEqual((got["type"]["choice"], got["type"]["backend"]), ("FEATURE", "rule"))
        self.assertIn("deadline", got["type"]["reason"])
        self.assertEqual(got["left"], 0.0)

    def test_discovery_is_inside_the_shared_deadline_and_cannot_start_a_late_request(self):
        import threading
        release, returned = threading.Event(), threading.Event()
        def discover(limit):
            release.wait(2)
            returned.set()
            return self.backends

        stub = Stub({"intake-type": ("FIX", 0.95)})
        with mock.patch.object(models, "live_decision", return_value="model-live: intake-type: exam s30-001"), \
                mock.patch.object(models, "decide", stub), mock.patch.object(models, "own_backends", discover):
            began = time.monotonic()
            try:
                got = capclass.classify(self.p, "Fix the importer", timeout=0.15, rows=[])
                elapsed = time.monotonic() - began
            finally:
                release.set()
            self.assertTrue(returned.wait(3))
            self.assertLess(elapsed, 1.5)
            time.sleep(0.05)
        self.assertEqual(stub.calls, [])
        self.assertEqual(got["type"]["backend"], "rule")
        self.assertIn("deadline", got["type"]["reason"])
        self.assertIn("no time", got["tier"]["reason"])

    def test_the_tier_gets_only_the_time_the_type_left(self):
        stub = Stub({"intake-type": ("sleep", 0.3, ("FIX", 0.9)), "intake-tier": ("S", 0.9)})
        got, _ = self.run_classify("Fix the importer", stub, live=("intake-type", "intake-tier"), timeout=1.0)
        by_kind = {c_["kind"]: c_["timeout"] for c_ in stub.calls}
        self.assertLess(by_kind["intake-tier"], by_kind["intake-type"])
        self.assertLessEqual(by_kind["intake-tier"], 0.75)
        self.assertLess(got["left"], 0.75)

    def test_a_sensitive_project_asks_no_model_and_the_rule_answers(self):
        stub = Stub({"intake-type": ("FIX", 0.99), "intake-tier": ("XL", 0.99)})
        got, _ = self.run_classify("Fix the importer", stub, live=("intake-type", "intake-tier"), sensitive=True)
        self.assertEqual(stub.calls, [])
        self.assertEqual((got["type"]["choice"], got["tier"]["choice"]), ("FEATURE", capclass.c.guess_tier("FEATURE", "Fix the importer")))
        self.assertIn("sensitive", got["type"]["reason"])

    def test_no_backend_still_books_the_rule_through_decide(self):
        stub = Stub()
        got, _ = self.run_classify("Fix the importer", stub, live=("intake-type",), backends=[])
        self.assertEqual(stub.calls[0]["backends"], [])
        self.assertEqual(got["type"]["backend"], "rule")

    def test_the_backends_given_are_the_ones_asked(self):
        stub = Stub({"intake-type": ("FIX", 0.9)})
        mine = [{"name": "mine", "profile": {}, "local": True, "own": True}]
        got, _ = self.run_classify("Fix the importer", stub, live=("intake-type",), backends=mine)
        self.assertEqual(stub.calls[0]["backends"], mine)
        self.assertEqual(got["type"]["backend"], "local-a")

    def test_an_empty_request_is_the_rule_with_no_model_call_or_shadow_row(self):
        stub = Stub({"intake-type": ("FIX", 0.99)})
        got, _ = self.run_classify("   ", stub, live=("intake-type",))
        self.assertEqual((got["type"]["choice"], got["tier"]["choice"]), ("FEATURE", "M"))
        self.assertEqual(stub.calls, [])

    def test_a_user_tier_with_an_untagged_type_asks_only_the_type(self):
        stub = Stub({"intake-type": ("CLEAN", 0.9)})
        got, _ = self.run_classify("Tidy the docs folder", stub, tier="XL", live=("intake-type", "intake-tier"))
        self.assertEqual((got["tier"]["choice"], got["tier"]["backend"]), ("XL", "user"))
        self.assertEqual([c_["kind"] for c_ in stub.calls], ["intake-type"])
        self.assertEqual(got["type"]["choice"], "CLEAN")

    def test_the_tier_rule_follows_the_type_the_classifier_chose(self):
        stub = Stub({"intake-type": ("FIX", 0.9)})
        got, _ = self.run_classify("Fix a small typo", stub, live=("intake-type",))
        self.assertEqual(got["tier"]["rule"], c.guess_tier("FIX", "Fix a small typo"))

    def test_a_corrupt_model_config_or_meta_leaves_the_rule(self):
        # review (T-5245 edge): an unreadable models.json or meta.json raised out of classify; it leaves the rule
        stub = Stub({"intake-type": ("FIX", 0.99)})
        self.live_uses = {"intake-type"}
        with mock.patch.object(models, "decide", stub), mock.patch.object(models, "live_decision", self.live_row), \
                mock.patch.object(models, "shadow", lambda *a, **k: None), \
                mock.patch.object(models, "own_backends", side_effect=ValueError("bad models.json")):
            got = capclass.classify(self.p, "Fix the importer", None, None, backends=None, timeout=8)
        self.assertEqual((got["type"]["choice"], got["type"]["backend"]), ("FEATURE", "rule"))
        with mock.patch.object(c, "read_meta", side_effect=c.CorruptState("bad meta.json")):
            got = capclass.classify(self.p, "Fix the importer", None, None, backends=[], timeout=8)
        self.assertEqual(got["type"]["choice"], "FEATURE")

    def test_no_project_is_the_rule_with_no_model_or_shadow_call(self):
        # review (T-5245 edge): classify(None, text) raised AttributeError; with no project nothing is logged or asked
        stub = Stub({"intake-type": ("FIX", 0.99)})
        with mock.patch.object(models, "decide", stub), mock.patch.object(models, "live_decision", return_value="model-live: intake-type: exam s30-001"):
            got = capclass.classify(None, "Fix the importer", backends=[], timeout=8)
        self.assertEqual((got["type"]["choice"], got["type"]["backend"]), ("FEATURE", "rule"))
        self.assertEqual(stub.calls, [])

    def test_the_backends_are_read_only_when_a_use_is_live(self):
        # review (T-5245 edge): own_backends probes the local servers; it costs the deadline when nothing is asked
        seen = []

        def own(n=2):
            seen.append(n)
            return list(self.backends)

        stub = Stub()
        self.run_classify("Fix the importer", stub, type_="FIX", tier="S", live=("intake-type",), own=own)
        self.assertEqual(seen, [])
        self.run_classify("Fix the importer", stub, live=(), own=own)
        self.assertEqual(seen, [])
        self.run_classify("Fix the importer", stub, live=("intake-type",), own=own)
        self.assertEqual(seen, [2])


class PromotedBackend(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        self.backends = [{"name": name, "local": True, "profile": {"name": name, "kind": "systemone"}}
                         for name in ("other", "backup", "winner")]

    def promote(self, detail):
        recorded_exam(self.p, "m20261215-123456789")
        models._set_state(self.p, "live", "intake-type", "exam m20261215-123456789: " + detail)

    def classified(self, probability=0.98):
        calls = []
        def decide(profile, prompt, choices, timeout):
            calls.append(profile["name"])
            return {"choice": "FIX" if profile["name"] == "winner" else "CLEAN", "probability": probability}
        with mock.patch.object(models, "registry", return_value=self.backends), \
                mock.patch.object(models, "systemone_profiles", return_value=[]), \
                mock.patch.object(models, "systemone", side_effect=decide), \
                mock.patch.object(models, "complete", side_effect=AssertionError("unexpected chat model")):
            got = capclass.classify(self.p, "Fix the importer", tier="S", rows=[])["type"]
        return got, calls

    def test_the_promoted_backend_can_be_third_without_asking_either_substitute(self):
        self.promote("backend winner beat the rules path by 12 points")
        got, calls = self.classified()
        self.assertEqual(calls, ["winner"])
        self.assertEqual((got["choice"], got["backend"]), ("FIX", "winner"))

    def test_a_held_out_winner_keeps_its_validated_confidence_floor(self):
        self.promote("winner at confidence >= 0.95 beat today's path by +0.2")
        got, calls = self.classified(0.9)
        self.assertEqual(calls, ["winner"])
        self.assertEqual(got["backend"], "rule")
        self.assertIn("95%", got["reason"])
        self.assertEqual(self.classified(0.96)[0]["backend"], "winner")

    def test_neither_an_unavailable_winner_nor_a_benchmark_only_arm_can_promote_a_substitute(self):
        for name in ("missing", "pipeline", "bm25", "majority"):
            self.promote(f"{name} at confidence >= 0.9 beat today's path by +0.1")
            got, calls = self.classified()
            self.assertEqual((got["backend"], calls), ("rule", []))
            self.assertIn(name, got["reason"])

    def test_a_remote_unowned_winner_or_a_duplicate_name_falls_back_without_a_call(self):
        self.promote("backend winner beat the rules path by 12 points")
        self.backends[-1]["local"] = False
        self.assertEqual(self.classified()[1], [])
        self.backends[-1]["local"] = True
        self.backends.append(dict(self.backends[-1]))
        self.assertEqual(self.classified()[1], [])

    def test_an_exam_cannot_lower_the_standard_bar_or_select_a_chat_profile(self):
        self.promote("winner at confidence >= 0.0 beat today's path by +0.1")
        self.assertEqual(self.classified(0.79)[0]["backend"], "rule")
        self.backends[-1]["profile"]["kind"] = "openai"
        got, calls = self.classified()
        self.assertEqual((got["backend"], calls), ("rule", []))
        self.assertIn("winner", got["reason"])

    def test_an_auto_discovered_systemone_winner_must_be_local(self):
        self.promote("backend auto beat the rules path by 12 points")
        profile = {"kind": "systemone", "name": "auto", "base_url": "http://127.0.0.1:11434/v1"}
        with mock.patch.object(models, "registry", return_value=[]), \
                mock.patch.object(models, "systemone_profiles", return_value=[profile]), \
                mock.patch.object(models, "systemone", return_value={"choice": "FIX", "probability": 0.99}) as ask:
            self.assertEqual(capclass.classify(self.p, "Fix", tier="S", rows=[])["type"]["backend"], "auto")
            profile["base_url"] = "https://fixture.invalid"
            self.assertEqual(capclass.classify(self.p, "Fix", tier="S", rows=[])["type"]["backend"], "rule")
            self.assertEqual(ask.call_count, 1)

    def test_a_demotion_takes_effect_on_the_next_capture(self):
        self.promote("backend winner beat the rules path by 12 points")
        models._set_state(self.p, "shadow", "intake-type", "agreement fell")
        got, calls = self.classified()
        self.assertEqual((got["backend"], calls), ("rule", []))


class Rows(ForemanTestCase):
    """T-6458: rows given, the shadow rows are kept for the caller (to write with the task id) and none is written here."""

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)

    def test_the_rows_are_kept_for_the_caller_and_none_is_written(self):
        kept = []
        with mock.patch.object(models, "shadow", lambda *a, **k: self.fail("written here")), \
                mock.patch.object(models, "live_decision", return_value=None):
            got = capclass.classify(self.p, "Add the parser cache layer", backends=[], rows=kept)
        self.assertEqual([(use, ans) for use, _, ans in kept], [("intake-type", "FEATURE"), ("intake-tier", got["tier"]["choice"])])
        self.assertTrue(all(text == "Add the parser cache layer" for _, text, _ in kept))

    def test_a_tag_the_user_typed_leaves_no_row(self):
        kept = []
        capclass.classify(self.p, "Make it faster", type_="FIX", tier="S", backends=[], rows=kept)
        self.assertEqual(kept, [])

    def test_a_live_answer_is_booked_under_its_row_and_the_night_asks_only_what_no_model_answered(self):
        """T-15065: both ways a row is written; a row whose live ask fell back to the rule still waits for the night."""
        backend = {"name": "local-a", "local": True, "profile": {"name": "local-a", "kind": "openai", "model": "m",
                                                                "base_url": "http://127.0.0.1:1/v1"}}
        reply = {"text": '{"choice": "FIX", "probability": 0.95}', "stop": "end"}
        live = lambda p, use: f"model-live: {use}: exam s30-001" if use == "intake-type" else None  # noqa: E731
        with mock.patch.object(models, "live_decision", live), mock.patch.object(models, "_reachable", return_value=True), \
                mock.patch.object(models, "complete", return_value=reply) as ask:
            capclass.classify(self.p, "The chart labels vanish", tier="S", backends=[backend])
            kept = []
            capclass.classify(self.p, "The axis labels vanish", tier="S", backends=[backend], rows=kept)
            for row in kept:
                self.assertEqual(models.shadow(self.p, *row, task="T-0001", row_id=row.id), row.id)
            self.assertEqual(ask.call_count, 2)
            self.assertEqual(models.shadow_pass(self.p, backends=[backend]), {"answered": 0, "rows": 0})
            capclass.classify(self.p, "The legend vanishes", tier="S", backends=[])  # no backend up: the rule is booked
            self.assertEqual(models.shadow_pass(self.p, backends=[backend]), {"answered": 1, "rows": 1})
            self.assertEqual(models.shadow_pass(self.p, backends=[backend])["rows"], 0)
