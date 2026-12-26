"""T-5250. The placement seen in the reply, brief and ledger describes the same actual capture."""
# map-links: plugin/lib/sampo/cli.py plugin/lib/sampo/place.py
import contextlib
import io
import json
from unittest import mock

from helpers import ForemanTestCase
from sampo import big, capclass, cli, core as c, models, place, placebench
from test_place_child import Stub


class Placement(ForemanTestCase):
    title = "Migrate the billing ledger to the new store"

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        self.host = self.fm_json("task", "new", self.title, "--type", "FEATURE", "--tier", "S", "--ac",
                                 "works :: true", "--step", "write it")["id"]
        self.update(tier="XL")
        stack = contextlib.ExitStack()
        self.addCleanup(stack.close)
        self.backend = Stub("child")
        self.query = stack.enter_context(mock.patch.object(models, "decide", side_effect=self.backend))
        self.live = stack.enter_context(mock.patch.object(models, "live", return_value=True))
        self.local = stack.enter_context(mock.patch.object(models, "own_backends", return_value=[
            {"name": "local-a", "local": True}, {"name": "remote", "own": True}]))
        stack.enter_context(mock.patch.object(cli, "_score_new"))

    def update(self, **fields):
        parent = c.find_brief(self.p, self.host)
        parent.meta.update(fields)
        c.save_brief(self.p, parent)

    def capture(self, *extra, tag="FIX", tier="M"):
        with contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(cli.main(["-p", self.p.slug, "capture", f"{tag}: {self.title}", "--tier", tier,
                                       *extra, "--json"]), 0)
        return json.loads(out.getvalue())

    def event(self):
        return c.ledger_events(self.p, ("capture",))[-1]

    def test_child_uses_remaining_budget_and_records_real_fold(self):
        classify = capclass.classify
        with mock.patch.object(capclass, "classify", side_effect=lambda *a, **kw: dict(classify(*a, **kw), left=.75)), \
                mock.patch.object(place, "place_capture", wraps=place.place_capture) as call:
            r = self.capture()
        self.assertLessEqual(call.call_args.kwargs["timeout"], .75)
        self.assertEqual(call.call_args.kwargs["escalate"], [])
        self.assertEqual([b["name"] for b in call.call_args.kwargs["backends"]], ["local-a"])
        self.assertLessEqual(self.query.call_args.kwargs["timeout"], .75)
        placement = r["placed"]
        self.assertEqual(placement, self.event()["data"]["placed"])
        self.assertEqual((placement["place"]["where"], placement["new"]), ("child", r["id"]))
        self.assertEqual(placement["place"]["model"]["backend"], "local-a")
        self.assertEqual(placement["place"]["rule"]["where"], "join")
        for key in ("type", "tier", "place"):
            self.assertTrue({"backend", "probability", "reason"} <= placement[key].keys())
        self.assertIn(f"sampo big check {self.host}", placement["next"])
        b = c.find_brief(self.p, r["id"])
        self.assertEqual((b.meta["folded_into"], b.status, r["status"]), (self.host, "dropped", "dropped"))
        self.assertIn(b.id, big.folded(c.find_brief(self.p, self.host)))
        self.assertEqual(placebench.rows(self.p)[0].truth, "child")
        lines = [x for x in b.section("Log").splitlines() if "placed:" in x.lower()]
        self.assertEqual(len(lines), 1)
        for word in ("FIX", "M", "child", "local-a", "90%", self.host):
            self.assertIn(word, lines[0])

    def test_refused_fold_falls_back_and_user_override_never_folds(self):
        with mock.patch.object(big, "task_fold", side_effect=cli.UsageError("plan changed")):
            r = self.capture()
        self.assertEqual((r["status"], r["placed"]["where"]), ("captured", "new"))
        self.assertIn("plan changed", r["placed"]["reason"])
        self.assertFalse(self.event()["data"]["placed"]["place"]["target"])
        for flag in ("--new", "--anyway"):
            self.assertEqual(self.capture(flag)["status"], "captured")
        self.assertFalse(big.folded(c.find_brief(self.p, self.host)))

    def test_merge_and_duplicate_keep_new_brief_and_target_advice(self):
        self.live.return_value = False
        self.backend.choice = None
        a = self.capture("--anyway", tag="FEATURE")
        self.assertEqual((a["placed"]["where"], a["placed"]["target"]), ("merge", self.host))
        self.assertIn(self.host, a["placed"]["next"])
        self.update(status="done")
        self.assertEqual(a["status"], "captured")
        d = self.capture("--anyway", tag="FIX")
        self.assertEqual((d["placed"]["where"], d["placed"]["target"]), ("duplicate", self.host))
        self.assertEqual(d["status"], "captured")
        self.assertNotEqual(d["id"], self.host)
        self.local.assert_not_called()

    def test_stale_parent_does_not_absorb_new_work(self):
        old = big.task_fold

        def closed(p, args, **kw):
            self.update(status="done")
            return old(p, args, **kw)

        with mock.patch.object(big, "task_fold", side_effect=closed):
            r = self.capture()
        self.assertEqual((r["status"], r["placed"]["where"]), ("captured", "new"))
        self.assertIn("closed", r["placed"]["reason"])
        self.assertFalse(big.folded(c.find_brief(self.p, self.host)))

    def test_late_child_is_never_applied(self):
        now = [50.0]

        def delayed(*args, **kw):
            now[0] += 2
            return self.backend(*args, **kw)

        self.query.side_effect = delayed
        with mock.patch.object(place.time, "monotonic", side_effect=lambda: now[0]):
            hit = cli._placed(self.p, mock.Mock(source="user", self_=False, scope=(), new=False, anyway=False),
                              self.title, "FIX", None, timeout=.25)
        self.assertEqual(hit["where"], "join")
        self.assertEqual(hit["backend"], "rule")

    def test_join_is_proven_only_while_the_exact_step_remains_on_a_done_target(self):
        self.live.return_value = False
        self.backend.choice = None
        self.update(tier="S")
        r = self.capture()
        self.assertIn(r["id"], r["placed"]["step"])
        self.assertFalse(placebench.rows(self.p))
        self.update(status="done")
        self.assertEqual([x.truth for x in placebench.rows(self.p)], ["join"])
        host = c.find_brief(self.p, self.host)
        host.set_section("Steps", "")
        c.save_brief(self.p, host)
        self.assertFalse(placebench.rows(self.p))

    def test_sensitive_and_exhausted_deadline_keep_rule_without_discovery(self):
        self.backend.choice = None
        with mock.patch.object(capclass, "_sensitive", return_value=True):
            self.assertEqual(self.capture()["placed"]["place"]["backend"], "rule")
        classify = capclass.classify
        with mock.patch.object(capclass, "classify", side_effect=lambda *a, **kw: dict(classify(*a, **kw), left=0)):
            self.capture(tag="CLEAN")
        self.local.assert_not_called()

    def test_small_join_retains_the_only_task_and_reports_the_target(self):
        self.update(tier="S")
        r = self.capture(tag="FEATURE", tier="S")
        self.assertEqual((r["folded"], r["task"]), ("joined", self.host))
        self.assertEqual(self.event()["data"]["placed"], r["placed"])
        self.assertIn("placed: join", c.find_brief(self.p, self.host).section("Log").lower())
        self.assertEqual(len(c.load_briefs(self.p)), 1)

    def test_an_unsure_local_answer_asks_claude_once_only_where_the_user_allows_it(self):
        """T-6823 (T-5770): the capture command itself escalates; before, only a direct call of place_capture did."""
        claude = {"name": "hai", "local": False, "profile": {"kind": "anthropic", "model": "claude-haiku-4-5"}}

        def names():
            return [[b["name"] for b in x.kwargs.get("backends") or []] for x in self.query.call_args_list]
        self.backend.probability = .5
        with mock.patch.object(place, "claude_backends", return_value=[claude]):
            self.capture("--new")
            self.assertNotIn(["hai"], names(), "claude_bench is off: nothing is sent")
            c.update_meta(self.p, claude_bench=True)
            self.capture("--new", tag="CLEAN")
            self.assertEqual(names().count(["hai"]), 1)
            self.query.reset_mock()
            self.backend.probability = .9
            self.capture("--new", tag="FEATURE")
            self.assertNotIn(["hai"], names(), "a sure local answer costs no call")
