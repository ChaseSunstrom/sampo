"""Bundled art at the CLI boundary and the offline failure review. No service or rendering."""
import contextlib
import io
import json
import os
from unittest import mock

from helpers import SampoTestCase
from sampo import artfill, callcards, cli, core, models, night, scout, shot


class ArtCards(SampoTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = core.find_project(self.repo)
        self.enterContext(mock.patch.object(scout, "_is_home", return_value=True))
        self.enterContext(mock.patch.object(models, "local_off", return_value=False))
        self.profile = dict(name="tiny", kind="openai", model="tiny", base_url="http://127.0.0.1:8012/v1")
        self.enterContext(mock.patch.object(models, "_config", return_value=(None, {"tiny": self.profile})))
        self.enterContext(mock.patch.object(models, "registry", side_effect=AssertionError("no discovery")))
        self.complete = self.enterContext(mock.patch.object(models, "complete", side_effect=AssertionError("no model")))
        self.enterContext(mock.patch.object(shot, "find_browser", return_value=("fixture", "")))
        self.run_card = self.enterContext(mock.patch.object(callcards, "call", return_value=dict(
            status="checker_failed", ok=False, error="private content")))
        self.enterContext(mock.patch.dict(os.environ, {"FOREMAN_NO_BACKGROUND": "", "FOREMAN_NO_NET": "",
                                                    "FOREMAN_LOCAL_FIRST": "", "FOREMAN_CLAIMS_REMOTE": ""}))

    def card(self, *args):
        argv = ["card", *args, "--project", self.p.slug, "--json"]
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            rc = callcards.cmd_card(cli._parser_for(argv).parse_args(argv))
        return rc, json.loads(out.getvalue())

    def test_both_families_are_discoverable_from_their_own_briefs(self):
        found = callcards.cards(self.repo)[0]
        for name in ("art-abstract", "art-landscape"):
            card = found[name]
            self.assertEqual(card["post"], "works")
            self.assertLessEqual(len(card["inputs"]["properties"]), 8)
            picked = callcards.pick(card["examples"][0], root=self.repo)
            self.assertIn(name, [item["name"] for item in picked["cards"]])

    def test_explicit_check_pins_profile_retries_and_records_only_gate_facts(self):
        self.complete.side_effect = [{"text": "no"}, {"text": '{"title":"private content","layers":100}'},
                                     {"text": '{"title":"private content","terrain":"hills"}'}]
        rc, result = self.card("art-check", "art-landscape", "private content", "--model", "tiny")
        self.assertNotEqual(rc, 0)
        self.assertEqual(result["source"], "model")
        self.assertEqual(self.complete.call_count, 3)
        self.assertTrue(all(c.args[0] == self.profile and c.kwargs["purpose"] == "structured"
                            for c in self.complete.call_args_list))
        self.assertIn("layers", self.complete.call_args.args[1][-1]["content"])
        rows = core.ledger_events(self.p, ["art_fill_failed"])
        self.assertEqual([r["data"]["family"] for r in rows], ["art-landscape"])
        self.assertNotIn("private content", json.dumps(rows))

    def test_defaults_and_machine_failures_do_not_count_against_a_family(self):
        self.complete.side_effect = [{"text": "invalid"}] * 3 + [{"text": '{"title":"lake"}'}]
        args = ("art-check", "art-landscape", "lake", "--model", "tiny")
        self.assertEqual(self.card(*args)[1]["source"], "defaults")
        self.run_card.return_value.update(status="environment")
        self.assertEqual(self.card(*args)[1]["source"], "model")
        self.assertFalse(core.ledger_events(self.p, ["art_fill_failed"]))

    def test_no_paid_fallback_or_silent_budget_override(self):
        args = ("art-check", "art-abstract", "lines", "--model", "tiny")
        for extra in (["--writer", "haiku"], ["--max-calls", "0"], ["--read-only"]):
            with self.assertRaises(cli.UsageError):
                self.card(*args, *extra)
        with mock.patch.object(scout, "_is_home", return_value=False), self.assertRaises(cli.UsageError):
            self.card(*args)
        with mock.patch.dict(os.environ, FOREMAN_NO_NET="1"), self.assertRaises(cli.UsageError):
            self.card(*args)
        with mock.patch.object(models, "local_off", return_value=True), self.assertRaises(cli.UsageError):
            self.card(*args)
        self.profile["price"] = {"in": 1}
        with self.assertRaises(cli.UsageError):
            self.card(*args)
        self.complete.assert_not_called()
        self.run_card.assert_not_called()

    def test_job_selection_and_night_child_use_the_same_opt_in(self):
        meta = core.read_meta(self.p)
        self.assertEqual(night._art_jobs(self.p, meta), [])
        meta["night_art"] = True
        core.write_meta(self.p, meta)
        (name, argv, estimate), = night._art_jobs(self.p, meta)
        self.assertIn(name, night.NAMES)
        self.assertEqual(estimate, 0)
        with mock.patch.dict(os.environ, FOREMAN_NO_BACKGROUND="1"):
            self.assertFalse(night._art_jobs(self.p, meta))
            self.assertEqual(self.card(*argv[1:]), (0, {"filed": []}))
        self.complete.assert_not_called()
        self.run_card.assert_not_called()

    def test_review_is_opt_in_offline_and_once_per_family_in_a_rolling_week(self):
        now = 1799020800  # Monday, just after a week boundary
        for family in ("art-landscape", "art-abstract", "art-landscape", "unknown"):
            core.log_event(self.p, "art_fill_failed", ts=core.iso(now - 3600),
                           data=dict(family=family, source="model", status="checker_failed"))
        self.assertFalse(artfill.night_enabled(self.p))
        meta = core.read_meta(self.p)
        meta["night_art"] = True
        core.write_meta(self.p, meta)
        self.assertTrue(artfill.night_enabled(self.p))
        first = artfill.grow_requests(self.p, now=now - 60)
        self.assertEqual(sorted(r["failures"] for r in first), [1, 2])
        self.assertFalse(artfill.grow_requests(self.p, now=now + 60))
        for row in first:
            b = core.find_brief(self.p, row["task"])
            self.assertNotIn(b.status, core.RUNNABLE)
            self.assertIn("Opus", b.section("Raw request"))
        core.log_event(self.p, "art_fill_failed", ts=core.iso(now + 6 * 86400),
                       data=dict(family="art-landscape", source="model", status="generator_failed"))
        self.assertEqual(len(artfill.grow_requests(self.p, now=now + 7 * 86400)), 1)
        meta["sensitive"] = True
        core.write_meta(self.p, meta)
        self.assertFalse(artfill.night_enabled(self.p))
        self.complete.assert_not_called()
        self.run_card.assert_not_called()
