"""T-5249. The promoted classifier runs before deduplication. The shadow path still measures the rule."""
# map-links: plugin/lib/sampo/cli.py
import contextlib
import io
import json
from unittest import mock

from helpers import ForemanTestCase
from sampo import cli, core as c, models
from test_capclass import Stub


class Classified(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        stack = contextlib.ExitStack()
        self.addCleanup(stack.close)
        self.decide = Stub({"intake-type": ("FIX", .94), "intake-tier": ("L", .87)})
        stack.enter_context(mock.patch.object(models, "decide", self.decide))
        stack.enter_context(mock.patch.object(models, "own_backends", return_value=[{"name": "local-a", "local": True}]))
        stack.enter_context(mock.patch.object(models, "live_decision", side_effect=lambda p, use:
                            f"model-live: {use}: exam m20261215-123456789" if use.startswith("intake-") else None))
        stack.enter_context(mock.patch.object(cli, "_score_new"))
        self.shadow = stack.enter_context(mock.patch.object(models, "shadow"))

    def call(self, *args):
        with contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(cli.main(["-p", self.p.slug, *args]), 0)
        return out.getvalue()

    def rows(self, tid):
        return [(x.args[1], x.args[3]) for x in self.shadow.call_args_list if x.kwargs.get("task") == tid]

    def test_untagged_uses_live_answers_for_near_and_keeps_rule_for_shadow(self):
        with mock.patch.object(cli, "_near", wraps=cli._near) as near:
            out = self.call("capture", "Restore the report filter")
        b = c.load_briefs(self.p)[0]
        self.assertEqual((near.call_args.args[3], b.type, b.tier), ("FIX", "FIX", "L"))
        self.assertIn("local-a", out)
        self.assertIn("94%", out)
        self.assertIn("87%", out)
        self.assertCountEqual(self.rows(b.id), [("intake-type", "FEATURE"), ("intake-tier", "S")])
        self.assertEqual([r["kind"] for r in self.decide.calls], ["intake-type", "intake-tier"])

    def test_tag_and_explicit_tier_are_never_replaced(self):
        data = json.loads(self.call("capture", "FEATURE: Add a report filter", "--tier", "M", "--json"))
        self.assertEqual((data["type"], data["tier"]), ("FEATURE", "M"))
        self.assertCountEqual(self.rows(data["id"]), [("intake-type", "FEATURE"), ("intake-tier", "M")])
        self.assertFalse(self.decide.calls)

    def test_intake_classifies_each_tier_before_taking_the_write_lock(self):
        from sampo import capclass
        classify = capclass.classify

        def before_lock(*args, **kw):
            with c.lock(self.p.dir, timeout=0.2):
                pass
            return classify(*args, **kw)

        with mock.patch.object(capclass, "classify", side_effect=before_lock):
            data = json.loads(self.call("intake", "FIX: Restore the report filter\nFEATURE: Add export workflow", "--json"))
        a, b = data["created"]
        self.assertEqual([(i["type"], i["tier"]) for i in (a, b)], [("FIX", "L"), ("FEATURE", "L")])
        self.assertCountEqual(self.rows(a["id"]), [("intake-tier", "S"), ("intake-type", "FIX")])
        self.assertCountEqual(self.rows(b["id"]), [("intake-tier", "M"), ("intake-type", "FEATURE")])
