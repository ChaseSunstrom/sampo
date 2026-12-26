"""T-5192 (child of T-4310, the express lane): a discovered PERFORMANCE capture is an express item, so the fold never
appends, folds or holds it. It files as its own task at once, past the allowance too, and triggers.exempt agrees with
train.is_express (T-5023) for every type and priority, so the two express rules cannot drift apart."""
import types

from helpers import ForemanTestCase

from sampo import core as c
from sampo import train
from sampo import triggers


def brief(**kw):
    return types.SimpleNamespace(**{"type": "FEATURE", "priority": "normal", "meta": {}, **kw})


class ExemptMatchesExpress(ForemanTestCase):
    """The fold's exempt rule is train.is_express for the folded sources, for every type and priority."""

    def test_exempt_equals_is_express_for_discovered_and_followup_every_type_and_priority(self):
        for source in triggers.FOLDED:
            for type_ in c.TYPES:
                for priority in (None, "normal", "urgent"):
                    express = train.is_express(brief(type=type_, priority=priority or "normal"))
                    self.assertEqual(triggers.exempt(type_, source, priority), express,
                                     f"{source} {type_} {priority}")

    def test_performance_is_exempt_from_the_fold_as_security_and_urgent_are(self):
        self.assertTrue(triggers.exempt("PERFORMANCE", "discovered"))
        self.assertTrue(triggers.exempt("PERFORMANCE", "followup"))
        self.assertFalse(triggers.exempt("FIX", "discovered"))
        self.assertFalse(triggers.exempt("FEATURE", "followup", "normal"))


class PerformanceCaptureFiles(ForemanTestCase):
    """A discovered PERFORMANCE capture is never appended, folded or held, even past the day's allowance."""

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)

    def new(self, title, scope=None, type_="FIX"):
        args = ["task", "new", title, "--type", type_, "--tier", "S"]
        return self.fm_json(*args, *(["--scope", scope] if scope else []))["id"]

    def history(self, trigger, done, dropped):
        """Closed captures of a trigger: its record, which sets its daily allowance."""
        for status, n in (("done", done), ("dropped", dropped)):
            for i in range(n):
                tid = triggers.file_item(self.p, {"text": f"FIX: {trigger} history {status} {i}", "type": "FIX",
                                                  "source": trigger, "tier": "S", "direct": True})  # not today's filings
                b = c.find_brief(self.p, tid)
                b.meta["status"] = status
                c.save_brief(self.p, b, touch=False)

    def test_a_performance_item_naming_an_open_scope_is_not_appended_but_a_fix_is(self):
        host = self.new("Rework the retry loop", scope="plugin/net/retry.py")
        text = "the retry loop in plugin/net/retry.py rebuilds its backoff table on every call"
        self.assertEqual(triggers.fold(self.p, "PERF: " + text, "PERFORMANCE", "discovered"), (None, None))
        self.assertNotIn(text, c.find_brief(self.p, host).section("Follow-ups captured"))
        kind, tid = triggers.fold(self.p, "FIX: " + text, "FIX", "discovered")  # the control: a FIX does append here
        self.assertEqual((kind, tid), ("appended", host))
        self.assertIn(text, c.find_brief(self.p, host).section("Follow-ups captured"))

    def test_the_cli_files_a_performance_capture_naming_an_open_scope_as_its_own_task(self):
        host = self.new("Rework the retry loop", scope="plugin/net/retry.py")
        n = len(c.load_briefs(self.p))
        out = self.fm("capture", "PERF: the retry loop in plugin/net/retry.py rebuilds its backoff table per call",
                      "--source", "discovered").stdout
        self.assertIn("Captured as", out)
        self.assertNotIn("appended", out)
        self.assertEqual(len(c.load_briefs(self.p)), n + 1)
        self.assertNotIn("rebuilds its backoff", c.find_brief(self.p, host).section("Follow-ups captured"))

    def test_a_performance_item_is_not_foldable_into_a_lanes_round(self):  # the lane path: cli capture --parent / a named task
        self.assertFalse(triggers.foldable("PERFORMANCE", "discovered"))
        self.assertFalse(triggers.foldable("PERFORMANCE", "followup"))
        self.assertTrue(triggers.foldable("FIX", "discovered"))

    def test_a_performance_item_past_the_allowance_is_filed_at_once_never_held(self):
        self.history("discovered", done=1, dropped=19)  # precision 0.05: the learned allowance is 2 a day
        self.assertEqual(triggers.allowance(self.p, "discovered"), 2)
        for i in range(2):  # fill the day's room with ordinary discovered items
            self.assertIsNotNone(triggers.file_or_hold(self.p, {"text": f"FIX: ordinary finding {i}", "type": "FIX",
                                                                "source": "discovered", "tier": "S"}))
        n = len(c.load_briefs(self.p))
        for i in range(3):  # past the allowance: a FIX would be held, a PERFORMANCE item files
            tid = triggers.file_or_hold(self.p, {"text": f"PERF: the export path rebuilds its index per row {i}",
                                                 "type": "PERFORMANCE", "source": "discovered", "tier": "S"})
            self.assertIsNotNone(tid)
            self.assertEqual(c.find_brief(self.p, tid).type, "PERFORMANCE")
        self.assertEqual(triggers.held(self.p), [])
        self.assertEqual(len(c.load_briefs(self.p)), n + 3)

    def test_a_performance_item_is_not_folded_onto_a_near_repeat(self):
        self.new("PERF: the export path rebuilds its index per row", type_="PERFORMANCE")
        n = len(c.load_briefs(self.p))
        self.assertEqual(triggers.fold(self.p, "PERF: the export path rebuilds its index per row", "PERFORMANCE",
                                       "discovered"), (None, None))
        self.assertEqual(len(c.load_briefs(self.p)), n)  # the fold does not file it; the caller does, as its own task
