"""T-9657: cost fixes close only on a measured drop in the all-in bill. `sampo cost --all-in` prices every message once across
every transcript family (the lead, its subagents, the runner's headless lanes, the agent worktrees) and rolls the dollars
up per landed lane, per day and per bucket; a task touching cost work closes only with an all-in before/after line in its
Measurements; the daily ratchet files a FIX when the all-in dollars per landed lane rise 20 percent over the 7-day median.
Synthetic transcripts only: temp folders of made-up lines; no transcript text is read or printed."""
import datetime
import json
import os
import re
from unittest import mock

from helpers import ForemanTestCase

from sampo import allin
from sampo import core as c

OPUS = "claude-opus-5-5"
HAIKU = "claude-haiku-5-5"
# one opus reply of 1000 input and 100 output tokens: 1000 * $4 + 100 * $20 per million = $0.006 (T-14079)
OPUS_USD = 0.006


def stamp(days_ago=0, hour=10):
    d = datetime.datetime.now(datetime.timezone.utc).replace(hour=hour, minute=0, second=0, microsecond=0)
    return (d - datetime.timedelta(days=days_ago)).strftime("%Y-%m-%dT%H:%M:%S.000Z")


def day(days_ago=0):
    return (datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(days=days_ago)).strftime("%Y-%m-%d")


def reply(mid, ts, model=OPUS, inp=1000, cache_read=0, cache_write=0, out=100, sidechain=False):
    return {"type": "assistant", "timestamp": ts, "sessionId": "s1", "isSidechain": sidechain, "message": {
        "id": mid, "model": model, "content": [{"type": "text", "text": "reply"}],
        "usage": {"input_tokens": inp, "cache_read_input_tokens": cache_read,
                  "cache_creation_input_tokens": cache_write, "output_tokens": out}}}


class AllIn(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        self.families = os.path.join(self.tmp, "projects")
        # the lead's folder, its lane folder (-lanes-) and its agent worktree folder (--claude-worktrees-)
        self.lead = os.path.join(self.families, "lead")
        self.lane = os.path.join(self.families, "lead-lanes-T-1")
        self.agent = os.path.join(self.families, "lead--claude-worktrees-agent-a")
        for folder in (self.lead, self.lane, self.agent):
            os.makedirs(folder)

    def write(self, folder, name, lines):
        with open(os.path.join(folder, name), "w") as f:
            f.write("".join(json.dumps(x) + "\n" for x in lines))

    def rollup(self, landed=None, table=None, folders=None):
        return allin.rollup(self.p, days=7, folders=folders or [self.lead, self.lane, self.agent],
                            landed=landed if landed is not None else {"T-1": day(1), "T-2": day(0)}, table=table)

    def test_a_message_repeated_in_two_files_counts_once(self):
        ts = stamp()
        self.write(self.lead, "s1.jsonl", [reply("m1", ts), reply("m2", ts)])
        self.write(self.agent, "a.jsonl", [reply("m1", ts)])  # the same reply written again by another file
        r = self.rollup()
        self.assertAlmostEqual(r["total_usd"], 2 * OPUS_USD, places=6)
        self.assertEqual(r["messages"], 2)

    def test_split_usage_keeps_one_largest_observation_in_every_reader(self):
        ts = stamp()
        small = reply("m", ts, model=HAIKU, inp=40)
        small["message"]["content"] = [{"type": "thinking"}]
        large = reply("m", ts)
        for rows in ([small, large], [large, small]):
            self.write(self.lead, "s1.jsonl", rows)
            with self.subTest(first=rows[0]["message"]["model"]):
                self.assertEqual(self.rollup()["total_usd"], OPUS_USD)
                ((usage, model),) = allin.cost._replies(os.path.join(self.lead, "s1.jsonl"))
                self.assertEqual((usage["input_tokens"], model, usage["thinking"]), (1000, OPUS, True))
                ((_, usage, model, *_),) = allin.cost.lead_replies(self.lead, day(1))
                self.assertEqual((usage["input_tokens"], model), (1000, OPUS))

    def test_a_malformed_copy_cannot_hide_billable_usage_or_supply_free_tokens(self):
        ts = stamp()
        good = reply("m", ts)
        path = os.path.join(self.lead, "s1.jsonl")
        for bad in ("unreadable", -1, True, "NaN", [1]):
            invalid = reply("m", ts, inp=bad, out=5000)
            with self.subTest(bad=bad):
                self.write(self.lead, "s1.jsonl", [invalid])
                self.assertIsNone(self.rollup()["total_usd"])
                self.write(self.lead, "s1.jsonl", [reply("other", ts), invalid])
                mixed = self.rollup()
                self.assertIsNone(mixed["total_usd"])
                self.assertEqual(mixed["unpriced"], ["malformed usage"])
                for rows in ([invalid, good], [good, invalid]):
                    self.write(self.lead, "s1.jsonl", rows)
                    self.assertEqual(self.rollup()["total_usd"], OPUS_USD)
                    ((usage, _),) = allin.cost._replies(path)
                    self.assertEqual(usage["input_tokens"], 1000)
                    ((_, usage, *_),) = allin.cost.lead_replies(self.lead, day(1))
                    self.assertEqual(usage["input_tokens"], 1000)

    def test_largest_copy_owns_the_charge_across_transcript_families(self):
        ts = stamp()
        self.write(self.lead, "main.jsonl", [reply("m", ts, inp=10)])
        self.write(self.agent, "copy.jsonl", [reply("m", ts)])
        for folders in ([self.lead, self.agent], [self.agent, self.lead]):
            got = self.rollup(folders=folders)
            self.assertEqual(got["messages"], 1)
            self.assertEqual(got["buckets"]["agent"], OPUS_USD)
            self.assertEqual(got["buckets"]["lead"], 0)

    def test_every_transcript_family_is_read_and_bucketed(self):
        ts = stamp()
        self.write(self.lead, "s1.jsonl", [reply("lead-1", ts)])
        self.write(self.lead, "sub.jsonl", [reply("sub-1", ts, sidechain=True)])
        self.write(self.lane, "runner.jsonl", [reply("lane-1", ts)])
        self.write(self.agent, "worktree.jsonl", [reply("agent-1", ts)])
        r = self.rollup()
        self.assertAlmostEqual(r["total_usd"], 4 * OPUS_USD, places=6)
        self.assertEqual(sorted(r["buckets"]), ["agent", "lane", "lead", "subagent"])
        for bucket in r["buckets"]:
            self.assertAlmostEqual(r["buckets"][bucket], OPUS_USD, places=6, msg=bucket)

    def test_one_hour_writes_are_a_subset_billed_once_at_twice_input(self):
        cost = allin.cost
        for hours, expected in ((0, 0.005), (400, 0.0062), (1000, 0.008)):
            row = reply("m", stamp(), inp=0, out=0, cache_write=1000)
            usage = row["message"]["usage"]
            usage["cache_creation"] = {"ephemeral_1h_input_tokens": hours, "ephemeral_5m_input_tokens": 1000 - hours}
            self.write(self.lead, "s1.jsonl", [row])
            with self.subTest(hours=hours):
                got = self.rollup(landed={"T-1": day(0)})
                self.assertEqual(got["total_usd"], expected)
                self.assertEqual(got["usd_per_landed"], expected)
                share = cost._share_new()
                cost._share_add(share, usage, OPUS, 0.5)
                self.assertEqual(share["cache_write"], 500)
                self.assertEqual(cost.equiv(share), cost.weighted(usage) / 2)
                self.assertEqual(cost.usd(share)["usd"], expected / 2)
                self.assertEqual(sum(cost.usd(share)["tokens"].values()), 500)

    def test_one_hour_counters_follow_the_other_counter_rules(self):
        cost = allin.cost
        for count in ("400", 400.0, 400):
            row = reply("m", stamp(), inp=0, out=0, cache_write=1000)
            usage = row["message"]["usage"]
            usage["cache_creation"] = {"ephemeral_1h_input_tokens": count}
            self.write(self.lead, "s1.jsonl", [row])
            with self.subTest(count=count):
                self.assertEqual(self.rollup()["total_usd"], 0.0062)
                self.assertEqual(cost.weighted(usage), 1550)
                self.assertEqual(cost.one_hour(usage), 400)
        for bad in (True, False, -1, 1001, "NaN", "1e3", [], {}):
            usage["cache_creation"]["ephemeral_1h_input_tokens"] = bad
            self.write(self.lead, "s1.jsonl", [row])
            with self.subTest(bad=bad):
                self.assertIsNone(self.rollup()["total_usd"])

    def test_bad_usage_counts_never_enter_arithmetic_or_buy_a_priced_lane(self):
        cost = allin.cost
        for bad in ([], {}, True, False, [1], {"count": 1}, -1, 1.25, float("nan"), float("inf"),
                    2**53, 10**400, "-2", "9e3", "12345678901234567"):
            with self.subTest(value=repr(bad)[:30]):
                ordinary = {"input_tokens": bad, "output_tokens": 2}
                hour = {"cache_creation_input_tokens": "8", "cache_creation": {"ephemeral_1h_input_tokens": bad}}
                for usage in (ordinary, hour):
                    self.assertIsNone(cost._lane_tokens(usage))
                    self.assertEqual(cost.weighted(usage), 10, "retain only independently known counts")
        inconsistent = {"cache_creation_input_tokens": 8, "cache_creation": {"ephemeral_1h_input_tokens": 9}}
        self.assertEqual(cost.weighted(inconsistent), 10)
        self.assertIsNone(cost._lane_tokens(inconsistent))
        self.assertEqual(cost.weighted({"output_tokens": "2", "input_tokens": 3.0}), 13)
        self.assertEqual(cost.weighted({}), 0)

    def test_a_subagents_ancestor_does_not_reclassify_the_lead(self):
        root = os.path.join(self.tmp, "subagents", "projects", "lead")
        child = os.path.join(root, "session", "subagents")
        os.makedirs(child)
        self.write(root, "main.jsonl", [reply("lead", stamp())])
        self.write(child, "copy.jsonl", [reply("child", stamp())])
        got = self.rollup(folders=[root])
        self.assertEqual(got["buckets"]["lead"], OPUS_USD)
        self.assertEqual(got["buckets"]["subagent"], OPUS_USD)
        self.assertEqual(len(allin.cost.lead_replies(root, day(1))), 1)

    def test_equal_usage_across_files_has_a_stable_bucket_when_walk_order_changes(self):
        child = os.path.join(self.lead, "z", "subagents")
        parent = os.path.join(self.lead, "a")
        ts = stamp()
        for folder in (child, parent):
            os.makedirs(folder)
            self.write(folder, "s.jsonl", [reply("same", ts)])
        original = os.walk

        def reversed_dirs(root):
            for path, dirs, names in original(root):
                dirs.sort(reverse=True)
                yield path, dirs, names

        with mock.patch.object(os, "walk", reversed_dirs):
            got = self.rollup(folders=[self.lead])
        self.assertEqual(got["messages"], 1)
        self.assertEqual(got["buckets"]["lead"], OPUS_USD)
        self.assertEqual(got["buckets"]["subagent"], 0)

    def test_subagent_directory_counts_even_without_a_sidechain_flag(self):
        folder = os.path.join(self.agent, "session", "subagents")
        os.makedirs(folder)
        self.write(folder, "worker.jsonl", [reply("child", stamp())])
        self.write(self.agent, "parent.jsonl", [reply("parent", stamp())])
        result = self.rollup()
        self.assertEqual(result["messages"], 2)
        self.assertEqual(result["buckets"]["subagent"], OPUS_USD)
        self.assertEqual(result["buckets"]["agent"], OPUS_USD)

    def test_nested_timestamps_cannot_pull_an_old_reply_into_the_window(self):
        old = reply("same", stamp(10))
        old["nested"] = {"timestamp": stamp()}
        self.write(self.lead, "history.jsonl", [old, reply("same", stamp(), model=HAIKU)])
        result = self.rollup()
        self.assertEqual(result["messages"], 1)
        self.assertEqual(result["covered_days"], [day(0)])
        self.assertEqual(result["total_usd"], 0.00015)

    def test_usd_per_landed_lane_is_the_total_over_the_tasks_that_landed(self):
        ts = stamp()
        self.write(self.lead, "s1.jsonl", [reply("m1", ts), reply("m2", ts), reply("m3", ts), reply("m4", ts)])
        r = self.rollup(landed={"T-1": day(1), "T-2": day(0)})
        self.assertEqual(r["landed"], 2)
        self.assertAlmostEqual(r["usd_per_landed"], 4 * OPUS_USD / 2, places=6)

    def test_per_day_and_per_bucket_split_both_add_up_to_the_total(self):
        self.write(self.lead, "old.jsonl", [reply("d2", stamp(2))])
        self.write(self.lane, "today.jsonl", [reply("d0", stamp(0)), reply("d0b", stamp(0), model=HAIKU)])
        r = self.rollup()
        self.assertAlmostEqual(sum(x["usd"] for x in r["per_day"]), r["total_usd"], places=6)
        self.assertAlmostEqual(sum(r["buckets"].values()), r["total_usd"], places=6)
        self.assertEqual([x["day"] for x in r["per_day"]], [day(2), day(0)])  # only the days that have messages
        self.assertEqual(r["covered_days"], [day(2), day(0)])

    def test_each_model_pays_for_its_own_tokens_in_a_shared_bucket(self):
        ts = stamp()
        # Same counts and same token totals. Swapping the models must change every dollar view.
        for large, small, expected in ((OPUS, HAIKU, 0.0154001), (HAIKU, OPUS, 0.000399)):
            with self.subTest(large=large):
                self.write(self.lead, "s1.jsonl", [
                    reply("large", ts, model=large, inp=1000, out=100, cache_read=2000, cache_write=1800),
                    reply("small", ts, model=small, inp=1, out=0)])
                r = self.rollup()
                self.assertEqual(r["messages"], 2)
                self.assertAlmostEqual(r["total_usd"], expected, places=8)
                self.assertAlmostEqual(r["usd_per_landed"], expected / 2, places=8)
                self.assertEqual(r["per_day"], [dict(day=ts[:10], usd=expected)])
                self.assertEqual(r["buckets"]["lead"], expected)
                self.assertEqual(r["per_day_buckets"][ts[:10]]["lead"], expected)

    def test_local_tokens_do_not_inflate_the_price_of_a_paid_message(self):
        ts = stamp()
        self.write(self.lane, "a.jsonl", [reply("paid", ts), reply("local", ts, model="local", inp=100000)])
        r = self.rollup()
        self.assertEqual((r["messages"], r["total_usd"], r["buckets"]["lane"]), (2, OPUS_USD, OPUS_USD))

    def test_a_model_with_no_price_is_never_zero(self):
        self.write(self.lead, "s1.jsonl", [reply("m1", stamp())])
        no_prices = {"date": "2026-12-08", "source": "test", "families": {}, "highest": None}
        r = self.rollup(table=no_prices)
        self.assertIsNone(r["total_usd"], "an unpriced model has no dollar figure, not $0")
        self.assertIsNone(r["usd_per_landed"])
        self.assertIn("opus", r["unpriced"])

    def test_unattributed_landing_still_counts_toward_all_in_cost(self):
        self.write(self.lead, "s1.jsonl", [reply("paid", stamp())])
        history = [(["T-1", "T-2"], stamp(1))]
        with mock.patch.object(allin.cost, "_trunk_merges", return_value=(history, 1)):
            roles = allin.cost.per_lane(self.p, 7)
            self.assertEqual(roles["landed"], 2)
            self.assertFalse(roles["lanes"])
            result = allin.rollup(self.p, folders=[self.lead])
        self.assertEqual(result["landed"], roles["landed"])
        self.assertEqual(result["usd_per_landed"], OPUS_USD / 2)

    def test_all_in_reads_only_landing_dates_instead_of_reconstructing_role_costs(self):
        self.write(self.lead, "s1.jsonl", [reply("paid", stamp())])
        rows = [(["T-1", "T-2"], stamp(2)), (["T-1"], stamp(1)), (["T-1"], stamp(3)), ([], stamp())]
        for merges, expected in (((rows, 4), {"T-1": day(1), "T-2": day(2)}), (([], 0), {})):
            with self.subTest(merges=len(merges[0])), \
                    mock.patch.object(allin.cost, "_trunk_merges", return_value=merges) as history, \
                    mock.patch.object(allin.cost, "per_lane", side_effect=AssertionError("second attribution pass")):
                result = allin.rollup(self.p, folders=[self.lead])
                history.assert_called_once()
                self.assertEqual(result["landed_at"], expected)
                self.assertEqual(result["landed"], len(expected))
                self.assertEqual(result["total_usd"], OPUS_USD)

    def test_missing_history_uses_latest_ledger_landing_even_without_role_costs(self):
        rows = [dict(task="T-4,T-5", ts=stamp(2), event="lane_landed"),
                dict(task="T-4", ts=stamp(1), event="lane_landed"),
                dict(task="T-5", ts=stamp(4), event="lane_landed"),
                dict(task="T-6", ts=stamp(9), event="lane_landed")]
        with mock.patch.object(allin.cost, "_trunk_merges", return_value=None), \
                mock.patch.object(c, "ledger_events", return_value=rows), \
                mock.patch.object(allin.cost, "per_lane", side_effect=AssertionError("second attribution pass")):
            result = allin.rollup(self.p, folders=[self.lead])
            self.assertEqual(result["landed_at"], {"T-4": day(1), "T-5": day(2)})
            self.assertIsNone(result["usd_per_landed"])

    def test_landings_without_usage_cannot_establish_zero_cost(self):
        for lines in ([], [reply("unknown", stamp())]):
            if lines:
                lines[0]["message"]["usage"] = {}
            self.write(self.lead, "s1.jsonl", lines)
            r = self.rollup()
            self.assertEqual(r["landed"], 2)
            self.assertIsNone(r["usd_per_landed"])
            self.assertIsNone(r["total_usd"])
            self.assertIsNone(r["buckets"])
            self.assertIn("no usage", allin.text(r))
            self.assertNotIn("$", allin.text(r))

    def test_observed_zero_tokens_are_distinct_from_absent_usage(self):
        self.write(self.lead, "s1.jsonl", [reply("m1", stamp(), inp=0, out=0)])
        r = self.rollup()
        self.assertEqual((r["messages"], r["total_usd"], r["usd_per_landed"]), (1, 0, 0))


class CloseGate(ForemanTestCase):
    """A task touching cost, token or model files, or titled as cost work, closes only with an all-in line in Measurements."""

    def brief(self, title="Trim the cost meter", scope=("plugin/lib/sampo/cost.py",)):
        b = c.Brief.new("T-0001", title, "FIX", "S", now="2026-01-01T00:00:00Z")
        b.meta["scope"] = list(scope)
        return b

    def allin_reasons(self, b):
        return [r for r in b.done_blockers() if "all-in" in r]

    def test_a_cost_file_task_without_an_all_in_line_is_refused(self):
        self.assertTrue(self.allin_reasons(self.brief()), "no all-in before/after line: the close is refused")

    def test_a_passing_test_alone_is_not_an_all_in_measurement(self):
        b = self.brief()
        b.set_section("Measurements", "tests: 12 passed")
        self.assertTrue(self.allin_reasons(b))

    def test_an_all_in_before_and_after_line_lets_the_close_through(self):
        b = self.brief()
        b.set_section("Measurements", "all-in USD per landed lane: 1.20 → 0.90 (sampo cost --all-in)")
        self.assertEqual(self.allin_reasons(b), [])

    def test_a_task_not_yet_landed_closes_with_the_pending_line(self):
        b = self.brief()
        b.set_section("Measurements", "all-in USD per landed lane: pending (filled at landing)")
        self.assertEqual(self.allin_reasons(b), [])

    def test_unmeasured_claims_do_not_pass_the_cost_gate(self):
        for claim in ("not all-in", "sampo cost --all-in", "<before> → <after>", "0.2", "n/a → 0.1",
                      "NaN → 0", "1 → -1", "1 → 2 percent", "pending eventually", "1 → 2 (no evidence)"):
            with self.subTest(claim=claim):
                b = self.brief()
                b.set_section("Measurements", "all-in USD per landed lane: " + claim)
                self.assertTrue(self.allin_reasons(b))

    def test_pending_measurement_expires_when_the_merge_is_verified(self):
        b = self.brief()
        b.meta["lane_verified"] = "a" * 40
        b.set_section("Measurements", "all-in USD per landed lane: pending (filled at landing)")
        self.assertTrue(self.allin_reasons(b))
        b.set_section("Measurements", "Observed all-in USD per landed lane $5.1803 → $3.3259 "
                      "(37 vs 15 landings, sampo allin.daily_series, estimates).")
        self.assertEqual(self.allin_reasons(b), [])

    def test_cost_work_is_recognised_by_its_title_too(self):
        self.assertTrue(self.allin_reasons(self.brief(title="Cost fixes close on a measured drop", scope=())))

    def test_a_task_that_touches_no_cost_token_or_model_file_is_not_asked(self):
        self.assertEqual(self.allin_reasons(self.brief(title="Fix the docs map", scope=("plugin/docs/map.md",))), [])


class Ratchet(ForemanTestCase):
    """The daily ratchet: a day whose all-in dollars per landed lane are 20 percent over the 7-day median breaches; the
    breach names the bucket that grew most."""

    def series(self, today, buckets_today=None):
        days = []
        for back in range(7, 0, -1):
            days.append({"day": day(back), "usd_per_lane": 1.0, "buckets": {"lead": 0.5, "lane": 0.5}})
        days.append({"day": day(0), "usd_per_lane": today, "buckets": buckets_today or {"lead": 0.5, "lane": 0.5 + (today - 1.0)}})
        return days

    def test_a_rise_of_25_percent_files_a_breach_naming_the_bucket_that_grew(self):
        hit = allin.ratchet(self.series(1.25, {"lead": 0.5, "lane": 0.75}))
        self.assertIsNotNone(hit)
        self.assertEqual(hit["bucket"], "lane")
        self.assertAlmostEqual(hit["median"], 1.0)
        self.assertAlmostEqual(hit["rise"], 0.25, places=6)

    def test_a_rise_of_19_percent_files_nothing(self):
        self.assertIsNone(allin.ratchet(self.series(1.19)))

    def test_the_all_in_target_is_a_row_of_the_outcome_targets_table(self):
        from sampo import targets
        self.assertIn("allin_per_lane", [r["name"] for r in targets.load()])


class Cli(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.config = self.safe_config_dir()  # the subprocess's CLAUDE_CONFIG_DIR: its projects folder (T-11714)
        name = re.sub(r"[^A-Za-z0-9]", "-", c.main_worktree(self.repo) or self.repo)
        self.folder = os.path.join(self.config, "projects", name)
        os.makedirs(self.folder)
        ts = stamp()
        with open(os.path.join(self.folder, "s1.jsonl"), "w") as f:
            f.write(json.dumps(reply("m1", ts)) + "\n" + json.dumps(reply("m2", ts, model=HAIKU)) + "\n")

    def env(self):
        return {"CLAUDE_CONFIG_DIR": self.config}

    def test_empty_history_is_unavailable_in_both_command_formats(self):
        os.remove(os.path.join(self.folder, "s1.jsonl"))
        text = self.fm("cost", "--all-in", env=self.env(), check=False)
        self.assertEqual(text.returncode, 1)
        self.assertIn("no usage", text.stdout)
        data = self.fm("cost", "--all-in", "--json", env=self.env(), check=False)
        self.assertEqual(data.returncode, 1)
        self.assertIsNone(json.loads(data.stdout)["total_usd"])

    def test_the_json_verb_prints_the_per_lane_dollars_buckets_and_days(self):
        got = self.fm_json("cost", "--all-in", "--days", "7", env=self.env())
        for key in ("usd_per_landed", "total_usd", "buckets", "per_day", "covered_days", "landed"):
            self.assertIn(key, got)
        self.assertGreater(got["total_usd"], 0)

    def test_the_text_verb_prints_the_all_in_figure_and_the_days_covered(self):
        out = self.fm("cost", "--all-in", "--days", "7", env=self.env()).stdout
        self.assertIn("all-in", out.lower())
        self.assertIn("per landed lane", out)
        self.assertIn(day(0), out)
        # m1 (opus: $0.006) and m2 (haiku: $0.00015) are both in the lead's folder: the lead bucket is their sum
        self.assertIn("Buckets: lead $0.0062", out)
