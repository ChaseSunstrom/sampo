"""T-3282: locally authored exam scenarios need a distinct author and a checked plant."""
# map-links: plugin/lib/sampo/louhi.py plugin/lib/sampo/models.py plugin/lib/sampo/rune.py
import json
import os
import re
from unittest import mock

from helpers import ForemanTestCase, read_text
from sampo import core as c
from sampo import louhi, models, rune


class LocalAuthor(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        self.prof = dict(name="writer", model="writer-9b", kind="openai", base_url="http://127.0.0.1:9001/v1",
                         purposes=["structured"])
        self.enterContext(mock.patch.dict(os.environ, {"SAMPO_UNMETERED_MODEL_URL": self.prof["base_url"]}))
        self.enterContext(mock.patch.object(models, "configured", return_value=(None, {"writer": self.prof})))
        self.enterContext(mock.patch.object(models, "flag_off", return_value=False))
        self.complete = self.enterContext(mock.patch.object(models, "complete", side_effect=self.reply))
        self.enterContext(mock.patch("sampo.ideas.run_child", side_effect=AssertionError("no Claude fallback")))

    def reply(self, profile, messages, **kw):
        self.assertIs(profile, self.prof)
        self.assertEqual(kw["purpose"], "structured")
        self.assertEqual([r["role"] for r in messages], ["system", "user"])
        name = re.search(r"def (\w+)\(x, lo, hi\)", messages[1]["content"])[1]
        plant = {"function": name, "source": f"def {name}(x, lo, hi):\n    return max(lo, x if x == hi + 1 else min(x, hi))\n",
                 "test": f"assert {name}(4, 0, 3) == 3", "says": f"{name} accepts hi + 1",
                 "request": "Some results lie outside the requested range. Fix the bug."}
        return {"text": json.dumps(plant), "usage": {"in": 90, "out": 120}}

    def gen(self, **kw):
        return louhi.gen(self.p, kinds=["bug"], langs=["python"], author="child", model="local:writer", **kw)

    def test_local_author_requires_the_declared_free_route_without_automatic_fallback(self):
        for bad in (dict(base_url="http://127.0.0.1:9001/other"), dict(base_url="https://remote.invalid/v1"),
                    dict(key_env="KEY"), dict(price={"in": 1}), dict(cli_fallback=True), dict(kind="anthropic"),
                    dict(model=""), dict(avoid=["structured"])):
            with self.subTest(bad=bad), mock.patch.dict(self.prof, bad), self.assertRaises(ValueError):
                self.gen(per_kind=1)
        with mock.patch.object(models, "flag_off", return_value=True), self.assertRaises(ValueError):
            self.gen(per_kind=1)
        self.complete.assert_not_called()
        self.assertFalse(os.path.exists(louhi.root(self.p)))

    def test_local_author_rechecks_permission_and_the_selected_profile_before_sending(self):
        author = louhi._local_author(self.p, "local:writer")
        for changed in ({"price": {"in": 1}}, {"key_env": "KEY"}, {"model": "different"}, {"cli_fallback": True}):
            with self.subTest(changed=changed), mock.patch.object(
                    models, "configured", return_value=(None, {"writer": dict(self.prof, **changed)})):
                with self.assertRaises(ValueError):
                    louhi._author_reply(author, "system", "module", "case", project=self.p)
        with mock.patch.dict(os.environ, {"SAMPO_UNMETERED_MODEL_URL": ""}), self.assertRaises(ValueError):
            louhi._author_reply(author, "system", "module", "case", project=self.p)
        with self.assertRaises(ValueError):
            louhi._author_reply(author._replace(project="other"), "system", "module", "case", project=self.p)
        self.complete.assert_not_called()

    def test_requesting_only_the_held_out_third_creates_one_sound_case_and_records_the_source(self):
        meta = self.gen(per_kind=3, split="holdout")
        self.assertEqual(self.complete.call_count, 1)
        self.assertEqual(meta["dropped"], [])
        s, = meta["scenarios"]
        self.assertTrue(louhi.holdout(s["id"]))
        self.assertEqual((s["author"], s["author_model"]), ("child", "writer-9b"))
        self.assertTrue(louhi.check(self.p, meta["run"])["ok"])
        result = louhi.run_agent(self.p, meta["run"], "oracle")
        self.assertEqual(result["author_models"], ["writer-9b"])
        changed = louhi._author_stamp([dict(s, plant_hash="different")])
        self.assertIn("authored cases", louhi._set_differs(result, dict(result, **changed)))
        self.assertNotIn(self.prof["base_url"], read_text(os.path.join(louhi.root(self.p), meta["run"], "run.json")))
        self.fm("claude-bench", "on")
        with mock.patch.object(louhi, "_session_arm", side_effect=AssertionError("session started")):
            for name in (None, "writer-9b"):
                with self.assertRaisesRegex(ValueError, "author"):
                    louhi.run_agent(self.p, meta["run"], "foreman", model=name)
        with mock.patch.object(models, "resolve", return_value=dict(self.prof, name="other-alias")), \
             mock.patch.object(louhi, "_smith_arm", side_effect=AssertionError("started the author as solver")):
            with self.assertRaisesRegex(ValueError, "author"):
                louhi.run_agent(self.p, meta["run"], "smith", model="other-alias")

    def test_a_planner_alias_of_the_local_author_is_refused_too(self):
        meta = self.gen(per_kind=3, split="holdout")
        def resolve(name):
            return dict(self.prof, name=name, model="solver" if name == "solver" else self.prof["model"])
        with mock.patch.object(models, "resolve", side_effect=resolve), \
             mock.patch.object(louhi, "_smith_arm", side_effect=AssertionError("planner started")):
            with self.assertRaisesRegex(ValueError, "author"):
                louhi.run_agent(self.p, meta["run"], "smith", model="solver", planner="alias")

    def test_three_failures_stop_local_authoring_without_template_credit_or_a_paid_retry(self):
        self.complete.side_effect = models.ModelError("offline")
        meta = self.gen(per_kind=9)
        self.assertEqual(self.complete.call_count, 3)
        self.assertEqual(meta["scenarios"], [])
        self.assertEqual(len(meta["dropped"]), 9)

    def test_a_bad_plant_cannot_earn_child_credit(self):
        self.complete.side_effect = None
        self.complete.return_value = {"text": "{}"}
        meta = self.gen(per_kind=1)
        self.assertEqual(meta["scenarios"], [])
        self.assertEqual(len(meta["dropped"]), 1)


class RoundPlan(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)

    def spec(self, capabilities, langs="python"):
        rows = "".join(f"{i}. **Area {i}.** Test. Exam: {k}.\n" for i, k in enumerate(capabilities, 1))
        self.fm("genesis", "init", "--file", "-", input="go\n\n## 2. The capability spec\n\n" + rows + "\n## 3. The tower\n")
        with open(os.path.join(rune.home(self.p), "spec.md"), "w") as f:
            f.write(f"Exam run (seed 1, 9 per kind, {langs}): a third of each kind is held out.\n")

    def add(self, held, closed=()):
        rune.exam_line(self.p, {"agent": "foreman", "answered": {"holdout": held, "child": held},
                                "closed": {"holdout": list(closed)}})

    def test_rank_six_by_coverage_even_if_the_best_covered_capability_fails(self):
        kinds = ["bug", "vuln", "slow", "dep", "docs", "untested", "flaky"]
        self.spec(kinds + ["bug, clean", "package"])
        for j, kind in enumerate(kinds):
            ids = [f"{kind}-python-{i:06x}" for i in range(j + 3)]
            self.add(ids, ids if j < 6 else [])
        r = self.fm("exam", "scorecard", "--json", check=False)
        self.assertEqual(r.returncode, 1)
        card = json.loads(r.stdout)
        self.assertFalse(card["ok"])
        self.assertEqual(card["rows"][6]["state"], "under")
        plan = card["round_plan"]
        self.assertEqual(plan["first"], [7, 6, 5, 4, 3, 2])
        self.assertEqual(plan["eligible"], 7)
        self.assertEqual([(j["kind"], j["held"]) for j in plan["local"]], [("clean", 1)])
        self.assertIn("evaluate first", self.fm("exam", "scorecard", check=False).stdout)

    def test_plan_avoids_repeated_ids_and_pays_once_for_shared_gaps(self):
        self.spec(["bug", "bug, docs", "bug"], "python, js")
        def held(seed, kind, lang, per_kind):
            return [s["id"] for s in louhi.draw(seed, [kind], [lang], per_kind) if s["split"] == "holdout"]
        old = held(1, "bug", "python", 3)
        self.add(old)
        plan = rune.scorecard(self.p, plan=True)["round_plan"]
        self.assertEqual(plan["first"], [])
        self.assertEqual(sum(j["held"] for j in plan["local"]), 3)
        for j in plan["local"]:
            self.assertEqual(j["per_kind"], 3 * j["held"])
            ids = held(j["seed"], j["kind"], j["lang"], j["per_kind"])
            self.assertEqual(len(ids), j["held"])
            self.assertTrue(set(old).isdisjoint(ids))
            self.assertTrue(all(i not in json.dumps(plan) for i in ids))
            self.add(ids)
        updated = rune.scorecard(self.p, plan=True)["round_plan"]
        self.assertEqual(updated["eligible"], 3)
        self.assertEqual(updated["first"], [2, 1])
        self.assertEqual(updated["local"], [])
        self.assertFalse(rune.scorecard(self.p)["ok"])
