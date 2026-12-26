"""T-5143. Paired card outcomes on saved tasks, with no generation or external services."""
# map-links: plugin/lib/sampo/cardgap.py plugin/lib/sampo/callcards.py
import contextlib
import io
import json
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

from helpers import SampoTestCase
from sampo import callcards as cc, cardgap as cg, cli, core, louhi, rune, yardstick


def row(sid, side, passed=True, **kw):
    local = side == "local"
    return dict(dict(suite="exam", project="p", run="s4-010", id=sid, arm=side, kind="exam:bug",
                     model="ollama" if local else "sonnet", harness="cards" if local else "sampo",
                     passed=passed, excluded=""), **kw)


class Gap(SampoTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = core.find_project(self.repo)

    def test_only_the_same_project_run_and_scenario_pair_and_only_the_cards_arm_counts(self):
        data = [row("a", "claude"), row("a", "local", False), row("a", "local", harness="sampo"),
                row("b", "local"), row("b", "claude", project="q"), row("c", "local"),
                row("c", "claude", run="s4-011"), row("d", "local"), row("d", "smoke", model="haiku"),
                row("e", "local", excluded="infra"), row("e", "claude"), row("f", "local"),
                row("f", "claude", model="claude-haiku-4")]
        with mock.patch.object(yardstick, "gap", wraps=yardstick.gap) as paired:
            got = cg.gap(data, {"exam:bug", "cases:docs"})
            paired.assert_called_once()
        g = got["exam:bug"]
        self.assertEqual((g["paired"], g["local"], g["claude"], g["gap"]), (1, 0, 1, 1))
        self.assertIsNone(got["cases:docs"]["gap"])

    def test_saved_exam_and_bench_rows_require_real_reference_grades(self):
        run = "s4-001"
        ids = ["one", "two", "three", "four"]
        scenarios = [dict(id=i, kind="bug", split="holdout") for i in ids]
        self.put(Path(louhi.root(self.p), run, "run.json"), [{"scenarios": scenarios}])
        grade = dict(run=run, agent="foreman", model="claude-sonnet-4", answered={"holdout": ids[:3]},
                     closed={"holdout": ["one"]}, ungraded=["three: grading error"])
        self.put(Path(rune.home(self.p), "exam.jsonl"), [grade, dict(grade, model="haiku", answered={"holdout": ids})])
        base = dict(run=run, model="ollama", kind="bug", arm="on", passed=True)
        self.put(Path(self.repo, "research", "callcards", "bench.jsonl"),
                 [dict(base, scenario=i) for i in ids] + [dict(base, arm="off", scenario="one", passed=False),
                  dict(base, scenario="two", model="haiku", passed=False)])
        with mock.patch.object(yardstick, "rows", return_value=[]):
            rows = cg.rows(self.p)
        self.assertEqual({r["id"] for r in rows if r["arm"] == "claude"}, {"one", "two"})
        self.assertTrue(all(r["model"] != "haiku" for r in rows))
        result = cg.gap(rows, {"exam:bug"})["exam:bug"]
        self.assertEqual((result["paired"], result["local"], result["claude"]), (2, 1, .5))

    def put(self, path, rows):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("".join(json.dumps(x) + "\n" for x in rows))

    def test_card_gap_command_cannot_pass_missing_or_underpowered_kinds(self):
        got = self.fm("card", "gap", "--json", check=False)
        self.assertEqual(got.returncode, 1)
        self.assertIsNone(json.loads(got.stdout)["gap"])
        data = [row(str(i), arm) for i in range(cg.MIN_N) for arm in ("claude", "local")]
        with mock.patch.object(cli, "resolve", return_value=self.p), mock.patch.object(cg, "rows", return_value=data), \
                mock.patch.object(cg, "carded_kinds", return_value={"exam:bug"}):
            def command():
                out = io.StringIO()
                with contextlib.redirect_stdout(out):
                    rc = cc.cmd_card(SimpleNamespace(action="gap", json=True))
                return rc, json.loads(out.getvalue())["gap"]
            self.assertEqual(command(), (0, 0))
            data[-1]["passed"] = False
            rc, gap = command()
            self.assertEqual(rc, 1)
            self.assertGreater(gap, 0)
            data.pop()
            self.assertEqual(command(), (1, None))

    def test_the_gap_verb_names_a_card_whose_kinds_count_for_nothing(self):  # T-14203: only tests read the reasons
        why = {"by_kind": {}, "left_out": {"odd-card": "'bug' is not suite:kind"}}
        out = io.StringIO()
        with mock.patch.object(cli, "resolve", return_value=self.p), mock.patch.object(cg, "report", return_value=why), \
                mock.patch.object(cg, "rows", return_value=[]), contextlib.redirect_stdout(out):
            cc.cmd_card(SimpleNamespace(action="gap", json=False))
        self.assertIn("left out: odd-card: 'bug' is not suite:kind", out.getvalue())

    def test_held_applies_the_grades_before_limit_and_omits_prior_ungraded_arms(self):
        run = "s4-002"
        ids = ["train", "smoke", "broken", "paired", "later"]
        scenarios = [dict(id=i, split="train" if i == "train" else "holdout", lang="python", kind="bug") for i in ids]
        self.put(Path(louhi.root(self.p), run, "run.json"), [{"scenarios": scenarios}])
        base = dict(run=run, agent="foreman", model="opus", answered={"holdout": ["train", "broken", "paired", "later"]},
                    closed={"holdout": []}, ungraded=["broken: no grade"])
        self.put(Path(rune.home(self.p), "exam.jsonl"), [base, dict(base, run="s4-003", answered={"holdout": ids}),
                                                        dict(base, model="haiku", answered={"holdout": ids})])
        out = Path(self.tmp, "bench.jsonl")
        fake = dict(passed=True, tokens=10, seconds=1, card_calls=0, error=None)
        self.put(out, [dict(fake, model="ollama", run=run, scenario="smoke", arm=a) for a in cc.ARMS])
        with mock.patch.object(cc, "_answering", return_value=("ollama", [])) as probe, \
                mock.patch.object(louhi, "_key", return_value={}), mock.patch.object(cc, "_bench_one", return_value=fake) as arm:
            summary = cc.bench(self.p, run, ["ollama"], out, held=True, limit=1, log=lambda _: None)
            self.assertEqual(summary["pairs"], 1)
            self.assertEqual([Path(call.args[0]).name for call in arm.call_args_list], ["paired", "paired"])
            self.assertEqual([call.args[3] for call in arm.call_args_list], ["off", "on"])
            probe.reset_mock()
            with mock.patch.object(cg, "reference_ids", return_value=set()), self.assertRaisesRegex(ValueError, "graded"):
                cc.bench(self.p, run, ["ollama"], out, held=True)
            probe.assert_not_called()
        self.assertIn("--held", self.fm("card", "--help").stdout)

    def test_measure_exits_on_a_miss_or_incomplete_coverage_and_reads_the_same_worst_gap(self):
        from sampo import measure
        self.assertIn("cards-gap", measure.MEASURES)
        unmeasured = self.fm("measure", "cards-gap", "--json", "--max", "1", check=False)
        self.assertEqual(unmeasured.returncode, 1)
        self.assertIsNone(json.loads(unmeasured.stdout)["median"])
        data = [row(str(i), arm, at=core.now()) for i in range(cg.MIN_N) for arm in ("claude", "local")]
        data[1]["passed"] = False
        with mock.patch.object(cg, "rows", return_value=data), mock.patch.object(cli, "resolve", return_value=self.p), \
                mock.patch.object(cg, "carded_kinds", return_value={"exam:bug"}):
            number = cg.comparison(self.p)["gap"]
            self.assertEqual(measure.values(self.p, "cards-gap", None), [number])
            for limit, code in ((0, 1), (1, 0)):
                args = SimpleNamespace(name="cards-gap", max=limit, min=None, window=None, json=True)
                with contextlib.redirect_stdout(io.StringIO()) as out:
                    self.assertEqual(measure.cmd_measure(args), code)
                self.assertEqual(json.loads(out.getvalue())["median"], round(number, 2))
            data[1]["at"] = "2000-01-01T00:00:00Z"
            self.assertEqual(measure.values(self.p, "cards-gap", 1), [])
            self.assertEqual(measure.values(self.p, "cards-gap", None), [number])

    def test_held_never_probes_a_paid_cloud_or_an_excluded_profile(self):
        from sampo import models
        profile = dict(name="my-test", kind="openai", base_url="http://127.0.0.1:1/v1")
        with mock.patch.object(models, "complete") as send:
            for change in ({"price": {"in": 1}}, {"base_url": "https://example.org"}, {"avoid": ["code"]},
                           {"cli_fallback": True}, {"purposes": ["vision"]}):
                with mock.patch.object(models, "resolve", return_value=dict(profile, **change)), \
                        self.assertRaisesRegex(ValueError, "local code"):
                    cc._answering(["my-test"], held_project=self.p)
            send.assert_not_called()
            with mock.patch.object(models, "resolve", return_value=profile):
                self.assertEqual(cc._answering(["my-test"], held_project=self.p), ("my-test", []))
            self.assertEqual(send.call_args.kwargs["purpose"], "text")
