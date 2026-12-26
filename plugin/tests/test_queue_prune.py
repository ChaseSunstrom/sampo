"""T-6857: sampo queue --prune. Pass 1 reruns each open trunk-red, outcome-target-regressed or test-gap item's own check on
today's trunk and closes the ones now passing, with that run as the close reason. Pass 2 (Haiku, one batched call on what
is left) closes the ones already built, and only when the cited file:line is really in the repo. A dry run closes nothing.
Temp repos; the model is a stub and no suite is started."""
import json
import os
from unittest import mock

from helpers import ForemanTestCase

from sampo import core as c
from sampo import eco
from sampo import queueprune
from sampo import targets

DOCS = "X = 1\nY = 2\n"
ROWS = [{"name": "cpu_per_lane", "status": "ok", "actual": 7, "target": 8, "unit": "ms"}]


class _QueueRepo(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        os.makedirs(os.path.join(self.repo, "plugin", "lib", "sampo"), exist_ok=True)
        with open(os.path.join(self.repo, "plugin", "lib", "sampo", "docs.py"), "w") as f:
            f.write(DOCS)

    def task(self, title, ac, type_="FIX", trigger=None):
        tid = json.loads(self.fm("task", "new", title, "--type", type_, "--tier", "S", "--ac", ac, "--step", "a",
                                 "--json").stdout)["id"]
        if trigger:  # what the filing sets: the trigger a trunk-red FIX or a test-gap capture carries
            b = c.find_brief(self.p, tid)
            b.meta["trigger"] = trigger
            c.save_brief(self.p, b)
        return tid

    def status(self, tid):
        return c.find_brief(self.p, tid).status


class QueuePruneRerun(_QueueRepo):
    def setUp(self):
        super().setUp()
        self.a = self.task("Trunk red: test_docs.Agents", "test_docs.Agents passes :: true", trigger=eco.TRUNK_RED)
        self.b = self.task("Trunk red: test_map.Tree", "test_map.Tree passes :: false", trigger=eco.TRUNK_RED)
        self.c = json.loads(self.fm("capture", "Outcome target regressed: cpu_per_lane 12 ms vs target 8 ms",
                                    "--type", "PERFORMANCE", "--tier", "S", "--json").stdout)["id"]
        self.f = json.loads(self.fm("capture", "Catch it earlier (T-1): no test covers the board stat", "--type", "FIX",
                                    "--tier", "S", "--json").stdout)["id"]
        b = c.find_brief(self.p, self.f)
        b.add_ac("board stat test passes", "true")  # a test-gap capture's own check: its verify, which now passes
        c.save_brief(self.p, b)

    def prune(self, apply):
        with mock.patch.object(targets, "evaluate", lambda p, now=None: ROWS):
            return queueprune.prune(self.p, c.load_briefs(self.p), apply=apply, haiku=False)

    def test_dry_run_lists_the_passing_ones_and_closes_nothing(self):
        res = self.prune(apply=False)
        self.assertEqual([x["id"] for x in res["close"]], [self.a, self.c, self.f])
        self.assertEqual(res["closed"], [], "a dry run never closes")
        self.assertEqual(res["left"], [self.b])
        self.assertEqual((res["before"]["open"], res["after"]["open"]), (4, 4), "listing closes nothing: the count is unchanged")
        self.assertEqual(self.status(self.a), "planned")

    def test_apply_lists_the_passing_ones_and_closes_none_of_them(self):  # F6 (T-6857, lead): a rerun is no gate, so nothing closes
        res = self.prune(apply=True)
        self.assertEqual(res["closed"], [], "the passing items are listed, never closed here")
        self.assertEqual([x["id"] for x in res["close"]], [self.a, self.c, self.f])
        for tid in (self.a, self.c, self.f):
            self.assertIn(self.status(tid), ("captured", "planned"), "still open")
        reason = next(x["reason"] for x in res["close"] if x["id"] == self.a)
        self.assertIn("`true` exits 0", reason, "the passing run is the listed reason")

    def test_a_criterion_with_no_verify_command_keeps_the_item_open(self):  # T-6857: every criterion is checked, not some
        g = self.task("Trunk red: retry path", "retries pass :: true", trigger=eco.TRUNK_RED)
        b = c.find_brief(self.p, g)
        b.add_ac("retries are capped")  # no command: nothing checks it, so the item can't close on the others' passing
        c.save_brief(self.p, b)
        res = self.prune(apply=True)
        self.assertNotIn(g, [x["id"] for x in res["close"]], "its criteria pass only in part: not a close")
        self.assertNotIn(g, res["closed"])
        self.assertEqual(self.status(g), "planned")
        self.assertIn(g, res["left"])

    def test_a_stored_command_the_guard_refuses_is_never_run(self):  # T-6857: guard_stored, as every other runner of one
        with mock.patch("sampo.cli.guard_stored", side_effect=c.PolicyError("refused by the guard")), \
                mock.patch.object(c, "run_command", return_value=(0, "")) as run:
            res = self.prune(apply=True)
        self.assertNotIn(self.a, res["closed"], "a refused command closes nothing")
        self.assertFalse([x for x in run.call_args_list if x.args and x.args[1] == "true"], "the command never ran")


class QueuePruneHaiku(_QueueRepo):
    def setUp(self):
        super().setUp()
        self.b = self.task("Trunk red: test_map.Tree", "test_map.Tree passes :: false", trigger=eco.TRUNK_RED)
        self.d = self.task("FEATURE: docs.py gets a Z constant", "Z exists :: false", type_="FEATURE")
        self.e = self.task("FEATURE: a missing module", "missing.py exists :: false", type_="FEATURE")

    def ask(self, reply):
        seen = []

        def ask(prompt):
            seen.append(prompt)
            return reply
        return ask, seen

    def prune(self, apply, ask):
        with mock.patch.object(targets, "evaluate", lambda p, now=None: []):
            return queueprune.prune(self.p, c.load_briefs(self.p), apply=apply, haiku=True, ask=ask)

    def answers(self, *rows):
        return json.dumps({"answers": list(rows)})

    def test_built_with_a_real_file_line_is_suggested_and_never_closed(self):  # T-6857: Haiku suggests, a person closes
        reply = self.answers({"id": self.d, "verdict": "built", "file": "plugin/lib/sampo/docs.py", "line": 2},
                             {"id": self.e, "verdict": "built", "file": "plugin/lib/sampo/missing.py", "line": 1},
                             {"id": self.b, "verdict": "built", "file": "plugin/lib/sampo/docs.py", "line": 99})
        ask, seen = self.ask(reply)
        res = self.prune(apply=True, ask=ask)
        self.assertEqual(res["closed"], [], "a cited line that exists is a suggestion, never a close")
        self.assertEqual([x["id"] for x in res["suggest"]], [self.d], "a missing file or an out-of-range line is no suggestion")
        self.assertEqual(self.status(self.d), "planned")
        self.assertEqual(self.status(self.e), "planned")
        self.assertEqual(self.status(self.b), "planned")
        self.assertIn(self.d, seen[0], "the one batched call names each remaining item")
        self.assertEqual(len(seen), 1)

    def test_a_dry_run_never_closes_even_when_built(self):
        reply = self.answers({"id": self.d, "verdict": "built", "file": "plugin/lib/sampo/docs.py", "line": 1})
        ask, _ = self.ask(reply)
        res = self.prune(apply=False, ask=ask)
        self.assertEqual([x["id"] for x in res["suggest"]], [self.d])
        self.assertEqual(res["close"], [])
        self.assertEqual(res["closed"], [])
        self.assertEqual(self.status(self.d), "planned")

    def test_malformed_model_output_closes_nothing(self):
        for reply in ("I think they are all built", "{\"answers\": [", json.dumps({"answers": "yes"}), ""):
            ask, _ = self.ask(reply)
            res = self.prune(apply=True, ask=ask)
            self.assertEqual(res["closed"], [], f"reply {reply!r} must close nothing")
            self.assertFalse(res["haiku"]["ok"])
        self.assertEqual(self.status(self.d), "planned")

    def test_a_path_outside_the_repo_is_refused(self):
        reply = self.answers({"id": self.d, "verdict": "built", "file": "../../etc/hosts", "line": 1},
                             {"id": self.e, "verdict": "built", "file": "/etc/hosts", "line": 1})
        ask, _ = self.ask(reply)
        res = self.prune(apply=True, ask=ask)
        self.assertEqual(res["closed"], [])


class QueuePruneCli(_QueueRepo):
    def test_help_lists_the_verb_and_dry_run_is_the_default(self):
        self.assertIn("--prune", self.fm("queue", "--help").stdout)
        self.assertIn("--apply", self.fm("queue", "--help").stdout)
        self.task("FIX: something open", "it works :: false")
        data = json.loads(self.fm("queue", "--prune", "--no-haiku", "--json").stdout)
        self.assertEqual(data["closed"], [])
        self.assertIn("before", data)
        self.assertIn("after", data)

    def test_apply_needs_prune(self):
        r = self.fm("queue", "--apply", check=False)
        self.assertNotEqual(r.returncode, 0)

    def test_prune_apply_is_refused_and_closes_nothing(self):  # F6 (T-6857, lead): the verb lists; a close goes through its gates
        self.task("Untested: parser error path", "tests exist :: true", trigger=None)
        r = self.fm("queue", "--prune", "--apply", "--no-haiku", check=False)
        self.assertNotEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("only lists", r.stdout + r.stderr)
        open_ids = [b.id for b in c.load_briefs(self.p) if b.status in ("captured", "planned")]
        self.assertTrue(open_ids, "the capture is still open")
