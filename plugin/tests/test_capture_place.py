"""T-5021 (slice of T-4324): a user's capture prints where it was placed (place.place_capture, the rule's own answer: no model
is asked on the capture's path) with the reason. A join verdict, an open task of another type that nearly repeats the ask,
adds the capture as a step on that task and a log line on both briefs; a new verdict prints its line and touches nothing."""
import json

from helpers import ForemanTestCase, recorded_exam

from sampo import core as c


class CapturePlace(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        self.host = self.fm_json("task", "new", "Add the parser cache layer", "--type", "FEATURE", "--tier", "S",
                                 "--ac", "works :: true", "--step", "do it")["id"]

    def test_a_capture_that_belongs_nowhere_says_new_with_the_reason(self):
        out = self.fm("capture", "FEATURE: Show a spinner while the export runs", "--tier", "M").stdout
        self.assertIn("Captured as", out)
        self.assertRegex(out, r"Placed: new\b.*no open or done task shares its words")

    def test_a_join_adds_a_step_on_the_target_and_a_log_line_on_both_briefs(self):
        out = self.fm("capture", "FIX: Add the parser cache layer").stdout
        new = c.load_briefs(self.p)
        mine = [b for b in new if b.id != self.host][0]
        self.assertRegex(out, rf"Placed: join {self.host}\b.*nearly repeats it")
        target = c.find_brief(self.p, self.host)
        self.assertIn(f"{mine.id}: Add the parser cache layer", [s.text for s in target.steps()])
        self.assertIn(f"joined from {mine.id}", target.section("Log"))
        self.assertIn(f"placed: join {self.host}", mine.section("Log"))

    def test_failed_target_save_leaves_no_join_log(self):
        from unittest import mock
        from sampo import cli

        before = c.find_brief(self.p, self.host).render()
        b = c.Brief.new("T-9999", "Add the parser cache layer", "FIX", "M")
        advice = dict(where="join", target=self.host, reason="near match", backend="rule", probability=.8)
        with mock.patch.object(c, "save_brief", side_effect=OSError("disk full")), self.assertRaises(OSError):
            cli._apply_placed(self.p, b, mock.Mock(new=False, anyway=False), None, advice)
        self.assertEqual(c.find_brief(self.p, self.host).render(), before)
        self.assertNotIn("placed: join", b.section("Log"))

    def test_the_json_reply_carries_the_placement(self):
        got = json.loads(self.fm("capture", "FIX: Add the parser cache layer", "--json").stdout)
        self.assertEqual(got["placed"]["where"], "join")
        self.assertEqual(got["placed"]["target"], self.host)
        self.assertEqual(got["placed"]["backend"], "rule")
        self.assertIn("nearly repeats it", got["placed"]["reason"])

    def test_new_files_a_task_without_a_step_on_the_near_one(self):
        out = self.fm("capture", "FIX: Add the parser cache layer", "--new").stdout
        self.assertIn("Captured as", out)
        self.assertEqual(len(c.find_brief(self.p, self.host).steps()), 1, "the host keeps its one step")

    def _assert_separate(self, flag):
        got = self.fm_json("capture", "FIX: Add the parser cache layer", flag)
        placed = got["placed"]
        self.assertEqual(placed["where"], "new")
        self.assertIsNone(placed["target"])
        self.assertEqual(placed["place"]["where"], "new")
        self.assertNotIn("step", placed)
        self.assertEqual(c.ledger_events(self.p, ("capture",))[-1]["data"]["placed"], placed)
        self.assertIn("placed: new", c.find_brief(self.p, got["id"]).section("Log"))
        self.assertEqual(len(c.find_brief(self.p, self.host).steps()), 1)

    def test_new_reports_separate_placement(self):
        self._assert_separate("--new")

    def test_anyway_reports_separate_placement(self):
        self._assert_separate("--anyway")

    def test_a_discovered_capture_is_not_placed(self):
        out = self.fm("capture", "FIX: Add the parser cache layer", "--source", "discovered", "--anyway").stdout
        self.assertNotIn("Placed:", out)

    def test_a_placement_that_fails_never_costs_the_capture(self):
        from unittest import mock

        from sampo import cli, place
        with mock.patch.object(place, "place_capture", side_effect=RuntimeError("boom")):
            self.assertIsNone(cli._placed(self.p, mock.Mock(source="user", self_=False, new=False, from_file=None, scope=()),
                                          "FIX: Add the parser cache layer", "FIX", None))


class CaptureShadowRows(ForemanTestCase):
    """T-6458: capture runs capclass.classify (the tag, then type and tier) and writes one shadow row per use, each with the
    capture's task id: a typed tag, an untagged request and a given tier alike."""

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)

    def rows(self, tid):
        import os

        from sampo import models
        with open(os.path.join(self.p.dir, models.SHADOW), encoding="utf-8") as f:
            return [r for r in map(json.loads, f) if r.get("task") == tid]

    def test_an_untagged_capture_has_one_row_per_use_with_its_task_id(self):
        tid = self.fm_json("capture", "Show a spinner while the export runs")["id"]
        rows = self.rows(tid)
        self.assertEqual(sorted(r["use"] for r in rows), ["intake-tier", "intake-type"])
        self.assertEqual({r["use"]: r["path"] for r in rows}["intake-type"], "FEATURE")

    def test_a_tag_the_user_typed_is_the_type_and_still_has_its_rows(self):
        got = self.fm_json("capture", "FIX: the export spinner never stops")
        self.assertEqual(got["type"], "FIX")
        rows = {r["use"]: r["path"] for r in self.rows(got["id"])}
        self.assertEqual(sorted(rows), ["intake-tier", "intake-type"])
        self.assertEqual(rows["intake-type"], "FIX")

    def test_a_given_tier_stands_and_is_the_row(self):
        got = self.fm_json("capture", "Show a spinner while the export runs", "--tier", "L")
        self.assertEqual(got["tier"], "L")
        self.assertEqual({r["use"]: r["path"] for r in self.rows(got["id"])}["intake-tier"], "L")

    def test_a_classify_that_fails_files_the_capture_as_before(self):
        from unittest import mock

        from sampo import capclass, cli
        args = mock.Mock(type=None, tier=None)
        rows = [("intake-type", "x", "FEATURE")]
        with mock.patch.object(capclass, "classify", side_effect=RuntimeError("boom")):
            self.assertIsNone(cli._classified(self.p, args, "Show a spinner", rows))
        self.assertEqual(rows, [], "no half a verdict's rows are kept")


class CaptureDecisions(ForemanTestCase):
    """Follow a real capture from tags or a measured decision through to the saved brief and event."""
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)

    def capture(self, text, stub, *extra):
        import contextlib
        import io
        from unittest import mock
        from sampo import cli, models
        pool = [{"name": "local-a", "local": True, "own": True}]
        with mock.patch.object(models, "own_backends", return_value=pool), \
                mock.patch.object(models, "decide", stub), mock.patch.object(cli, "_score_new"), \
                contextlib.redirect_stdout(io.StringIO()) as stream:
            self.assertEqual(cli.main(["-p", self.p.slug, "capture", text, *extra, "--json"]), 0)
        result = json.loads(stream.getvalue())
        event = c.ledger_events(self.p, ("capture",))[-1]
        self.assertEqual(result["placed"], event["data"]["placed"])
        b = c.find_brief(self.p, result["id"])
        self.assertEqual(b.section("Log").lower().count("placed: "), 1)
        return result, b

    def test_stale_join_is_rechecked_when_filing(self):
        from unittest import mock
        from sampo import cli

        tid = self.fm_json("task", "new", "Parser cache", "--type", "FEATURE", "--tier", "S",
                           "--ac", "works :: true", "--step", "build")["id"]
        host = c.find_brief(self.p, tid)
        host.meta["status"] = "done"
        c.save_brief(self.p, host)
        for tid in (host.id, "T-9898"):
            advice = dict(where="join", target=tid, reason="near match", backend="rule", probability=.8)
            with self.subTest(tid=tid), mock.patch.object(cli, "_placed", return_value=advice):
                got, b = self.capture("FIX: Restore parser cache " + tid, mock.Mock(), "--tier", "M")
                placed = got["placed"]
                self.assertIn("placed: new", b.section("Log"))
                self.assertEqual((placed["where"], placed["target"], placed["backend"]), ("new", None, "policy"))
                self.assertIsNone(placed["place"]["target"])
                self.assertNotIn("step", placed)
                self.assertEqual(c.find_brief(self.p, host.id).render(), host.render())

    def test_models_decide_live_above_bar_and_user_tags_override(self):
        from sampo import models
        from test_capclass import Stub
        recorded_exam(self.p, "s21-013")
        for use in ("intake-type", "intake-tier"):
            models._set_state(self.p, "live", use, "exam s21-013")
        stub = Stub({"intake-type": ("FIX", .96), "intake-tier": ("L", .97)})
        result, b = self.capture("Remove duplicate timeline labels", stub)
        self.assertEqual((b.type, b.tier), ("FIX", "L"))
        self.assertEqual([row["kind"] for row in stub.calls], ["intake-type", "intake-tier"])
        self.assertEqual(result["placed"]["type"]["backend"], "local-a")
        self.assertIn("local-a 97%", b.section("Log"))
        stub.calls.clear()
        _, b = self.capture("CLEAN: simplify printer margins", stub, "--tier", "M")
        self.assertEqual((b.type, b.tier), ("CLEAN", "M"))
        self.assertEqual(stub.calls, [])

    def test_models_decide_low_confidence_and_shadow_leave_the_rule(self):
        from sampo import models
        from test_capclass import Stub
        recorded_exam(self.p, "s21-013")
        models._set_state(self.p, "live", "intake-type", "exam s21-013")
        stub = Stub({"intake-type": ("FIX", .2), "intake-tier": ("L", .97)})
        result, b = self.capture("Show a badge for pinned items", stub)
        self.assertEqual([row["kind"] for row in stub.calls], ["intake-type"])
        self.assertEqual(b.type, "FEATURE")
        for key in ("type", "tier"):
            self.assertEqual(result["placed"][key]["backend"], "rule")

    def test_record_retains_user_attribution_even_with_a_broken_classifier(self):
        from unittest import mock
        from sampo import capclass
        with mock.patch.object(capclass, "classify", side_effect=ValueError("offline")):
            result, b = self.capture("FIX: Restore tooltip", mock.Mock(), "--tier", "M")
        for key, value in (("type", "FIX"), ("tier", "M")):
            field = result["placed"][key]
            self.assertEqual((field["choice"], field["backend"], field["probability"]), (value, "user", 1))
            self.assertIn(f"{value} (user 100%", b.section("Log"))

    def test_child_record_comes_from_a_cited_live_use_and_keeps_the_rule(self):
        from sampo import big, models
        from test_place_child import Stub
        title = "Migrate the calendar renderer to the new panel"
        host = self.fm_json("task", "new", title, "--type", "FEATURE", "--tier", "S", "--ac",
                            "works :: true", "--step", "implement")["id"]
        parent = c.find_brief(self.p, host)
        parent.meta["tier"] = "XL"
        c.save_brief(self.p, parent)
        recorded_exam(self.p, "m20261109-130000001")
        models._set_state(self.p, "live", "capture-place", "exam m20261109-130000001")
        result, b = self.capture("FIX: " + title, Stub("child"), "--tier", "M")
        place = result["placed"]["place"]
        self.assertEqual((place["where"], place["target"], place["rule"]["where"]), ("child", host, "join"))
        self.assertEqual(place["model"], {"backend": "local-a", "choice": "child", "probability": .9, "cleared": True})
        self.assertIn(b.id, big.folded(c.find_brief(self.p, host)))
        self.assertIn("child " + host, b.section("Log"))
