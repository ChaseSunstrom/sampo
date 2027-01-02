"""T-3934: a FEATURE close names its outcome signal; sampo outcomes --silent lists merged features whose signal never fired
1, 7 or 30 days on, sampo next surfaces the oldest, and --census gives every verb, skill and night job three levels."""
import json
import os
import time
from unittest import mock

from test_outcomes import Base  # first: it puts plugin/lib on the path

from sampo import core as c
from sampo import outcomes


# a hang guard: the census took 19 s CPU here (2026-12-27) and passed 30 s on a hosted runner
CENSUS_S = 120


class Probes(Base):
    def feature(self, signal, days=2):
        tid = self.done("Add the widget", "FEATURE", "true", "--outcome", signal)
        self.age(tid, days)
        return tid

    def silent(self):
        return json.loads(self.fm("outcomes", "--silent", "--json").stdout)

    def test_the_close_records_the_signal_and_a_young_feature_is_not_yet_due(self):
        tid = self.feature("file:widget.out", days=0)
        self.assertIn("file:widget.out", c.find_brief(self.p, tid).section("Outcome"))
        self.assertEqual([r["task"] for r in self.silent()["silent"]], [])

    def test_silent_after_a_day_and_a_firing_clears_it(self):
        tid = self.feature("file:widget.out")
        row = self.silent()["silent"][0]
        self.assertEqual((row["task"], row["status"], row["stage"]), (tid, "silent", 1))
        self.assertTrue(row["checked"])  # every result is stamped with its check time
        self.assertIn(tid, self.fm("next").stdout)  # the oldest is named in sampo next
        with open(os.path.join(self.repo, "widget.out"), "w") as f:
            f.write("x\n")
        self.assertEqual(self.silent()["silent"], [])

    def test_a_signal_that_cannot_be_read_is_manual_never_passing(self):
        self.feature("metric:nothing-registered")
        self.feature("gibberish")
        self.assertEqual({r["status"] for r in self.silent()["silent"]}, {"manual"})

    def test_a_row_signal_fires_on_a_new_line_in_a_file(self):
        self.feature("row:rows.jsonl")
        with open(os.path.join(self.repo, "rows.jsonl"), "w") as f:
            f.write(json.dumps({"at": c.now()}) + "\n")
        self.assertEqual(self.silent()["silent"], [])

    def test_stages_are_1_7_and_30_days(self):
        self.assertEqual([outcomes.stage(d) for d in (0.5, 1, 8, 31)], [0, 1, 7, 30])

    def test_the_census_does_not_count_a_builders_run_as_use(self):
        ev = [{"ts": c.now(), "kind": "tool", "tool": "Bash", "target": "sampo scout --slow", "project": self.p.slug,
               "session_id": "s", **({"agent_type": "sampo:builder"} if i else {})} for i in range(2)]
        used = outcomes.used_counts(ev, self.p.slug)
        self.assertEqual(used["verb:scout"], [("s", ev[0]["ts"])])

    def test_census_reads_direct_cli_heads_without_crediting_another_project_or_clipped_verb(self):
        cases = [("sampo -p app bench hooks", "bench"), ("fm --project app smith models", "code"),
                 ("python3 plugin/bin/sampo --project=app ci-watch --last-ship", "ci-watch"),
                 ("/opt/plugin/bin/fm -papp backtest --rule x", "backtest"),
                 ("sampo claude-bench", "claude-bench"), ("sampo code models", "code"),
                 ("sampo -p elsewhere bench hooks", None), ("sampo --project", None),
                 ("sampo claude.bak", None), ("sampo code=ignored", None),
                 ("echo 'sampo canary'", None), ("echo " + "x" * 115, None),
                 (" " * 108 + "sampo claude-bench", None)]
        for cmd, expected in cases:
            with self.subTest(cmd=cmd):
                event = {"project": "app", "kind": "tool", "tool": "Bash", "target": cmd[:120]}
                if len(cmd) >= 120:
                    event["verb"] = "canary"  # the hint alone cannot prove a call
                used = outcomes.used_counts([event], "app")
                self.assertEqual(set(used), {"verb:" + expected} if expected else set())
                self.assertFalse(outcomes.used_counts([dict(event, agent_type="sampo:builder")], "app"))
                self.assertFalse(outcomes.used_counts([event], "other"))

    def test_census_streams_global_events_and_reuses_each_sessions_timestamps(self):
        import weakref
        from types import SimpleNamespace
        from unittest.mock import patch
        from sampo import cli, night

        class Event(dict):
            pass

        refs, peaks = [], []
        start = 1700000000

        def events(since, kinds=None):
            for i in range(12):
                e = Event(kind="slash", skills=["alpha" if i < 6 else "beta"], project=self.p.slug,
                          session_id="s", ts=c.iso(start + i))
                refs.append(weakref.ref(e))
                peaks.append(sum(ref() is not None for ref in refs))
                yield e
            yield {"project": "elsewhere", "kind": "inject", "key": "seen", "ts": c.iso(start)}
            yield {"project": "elsewhere", "kind": "slash", "skills": ["beta"], "ts": c.iso(start)}

        acts = [{"event": "capture", "session_id": "s", "ts": c.iso(start + i)}
                for i in (5, 6, 11 + outcomes.ADJACENT, 12 + outcomes.ADJACENT)]
        parser = SimpleNamespace(_actions=[SimpleNamespace(choices=["run"])])
        with (patch.object(c, "global_events", events), patch.object(c, "ledger_events", return_value=acts),
              patch.object(c, "PLUGIN_ROOT", self.repo), patch.object(cli, "build_parser", return_value=parser),
              patch.object(night, "jobs", return_value=[]), patch.object(outcomes, "_skills", return_value=["alpha", "beta"]),
              patch.object(outcomes, "feature_items", return_value=[]),
              patch.object(outcomes.bisect, "bisect_right", wraps=outcomes.bisect.bisect_right) as search):
            rows = {r["name"]: r for r in outcomes._census_items(self.p, 14)}
        self.assertEqual(rows["alpha"]["effective"], 1)
        self.assertEqual((rows["beta"]["used"], rows["beta"]["effective"]), (6, 2))
        self.assertEqual(rows["seen"]["used"], 1)
        self.assertLessEqual(max(peaks), 2)
        self.assertEqual(len({id(call.args[0]) for call in search.call_args_list}), 1)

    def test_census_capture_files_at_most_ten_once_each(self):
        first = json.loads(self.fm("outcomes", "--census", "--capture", "--json", timeout=CENSUS_S).stdout)["captured"]
        again = json.loads(self.fm("outcomes", "--census", "--capture", "--json", timeout=CENSUS_S).stdout)["captured"]
        self.assertEqual(len(first), 10)
        self.assertFalse(set(first) & set(again))

    def test_doctor_names_a_silent_feature(self):
        from sampo import doctor
        self.assertEqual(doctor.check_outcomes([self.p]).status, "PASS")
        self.feature("file:never.out")
        outcomes.probes(self.p, fresh=True)
        self.assertEqual(doctor.check_outcomes([self.p]).status, "WARN")

    def test_a_stale_cache_returns_at_once_and_spawns_one_detached_refresh(self):
        from unittest import mock
        self.feature("file:never.out")
        with mock.patch.dict(os.environ), mock.patch.object(outcomes.subprocess, "Popen") as popen, \
                mock.patch.object(outcomes, "_evaluate", side_effect=AssertionError("probed inline")):
            os.environ.pop("FOREMAN_NO_BACKGROUND", None)
            self.assertEqual(outcomes.probes(self.p, cached=True), [])  # no cache yet: nothing shown, no inline probe
            self.assertEqual(outcomes.line(self.p), "")  # a second hook turn: still one refresh (10 minute mark)
            self.assertEqual(popen.call_count, 1)
            self.assertTrue(popen.call_args.kwargs["start_new_session"])
            os.environ["FOREMAN_NO_BACKGROUND"] = "1"
            os.remove(os.path.join(self.p.dir, "outcome-probes.refresh"))
            outcomes.probes(self.p, cached=True)
            self.assertEqual(popen.call_count, 1)

    def test_backfill_proposes_from_the_changelog_and_apply_writes_through_the_brief(self):
        tid = self.done("Add the widget", "FEATURE", "true")
        with open(os.path.join(self.repo, "CHANGELOG.md"), "w") as f:
            f.write(f"- `sampo scout` now lists parts ({tid})\n")
        none = self.done("Add the gadget", "FEATURE", "true")
        data = json.loads(self.fm("outcomes", "--backfill", "--json").stdout)
        self.assertEqual({r["task"]: r["signal"] for r in data["proposals"]}, {tid: "verb:scout", none: None})
        self.assertEqual(c.find_brief(self.p, tid).section("Outcome"), "")
        self.fm("outcomes", "--backfill", "--apply")
        self.assertTrue(c.find_brief(self.p, tid).section("Outcome").startswith("verb:scout"))
        self.assertEqual(json.loads(self.fm("outcomes", "--backfill", "--json").stdout)["proposals"][0]["task"], none)

    def test_the_census_lists_never_used_and_ineffective_items(self):
        data = json.loads(self.fm("outcomes", "--census", "--json", timeout=CENSUS_S).stdout)
        self.assertIn("verb:scout", {f"{i['kind']}:{i['name']}" for i in data["items"]})
        self.assertTrue(all({"exists", "used", "effective"} <= set(i) for i in data["items"]))


class EventWindow(Base):  # T-15116: a 30-day report read the newest 200,000 rows, nine hours of a busy day
    def log(self, rows):
        with open(os.path.join(c.state_dir(), "events.jsonl"), "w", encoding="utf-8") as f:
            f.writelines(json.dumps(r) + "\n" for r in rows)

    def test_a_use_before_the_newest_200000_rows_is_still_seen(self):
        now = time.time()
        used = {"ts": c.iso(now - 9 * 86400), "kind": "tool", "tool": "Bash", "target": "sampo repeats", "project": self.p.slug,
                "session_id": "s"}
        self.log([used] + [{"ts": c.iso(now - 60), "kind": "hook_ms", "ms": 1}] * 200_001)
        got = outcomes.used_counts(c.global_events(c.iso(now - 14 * 86400), outcomes.CENSUS_KINDS), self.p.slug)
        self.assertEqual(got["verb:repeats"], [("s", used["ts"])])

    def test_a_seek_never_loses_a_row_of_the_window_and_reads_little_of_the_rest(self):
        start = 1_700_000_000
        rows = [{"ts": c.iso(start + i * 600), "kind": "tool" if i % 3 else "inject", "i": i} for i in range(4000)]  # 27 days
        for at in range(50, 4000, 97):  # a row written late: hours older than the ones around it
            rows[at]["ts"] = c.iso(start + (at - 30) * 600)
        self.log(rows)
        path = os.path.join(c.state_dir(), "events.jsonl")
        with mock.patch.object(c, "EVENTS_SEEK", 1), mock.patch.object(c, "EVENTS_PIECE", 700):
            for i in (0, 1, 1700, 3333, 3999, 5000):
                since = c.iso(start + i * 600)
                with self.subTest(i=i):
                    self.assertEqual([e["i"] for e in c.global_events(since)], [r["i"] for r in rows if r["ts"] >= since])
                    self.assertEqual([e["i"] for e in c.global_events(since, ("inject",))],
                                     [r["i"] for r in rows if r["ts"] >= since and r["kind"] == "inject"])
            with open(path, "rb") as f:
                size = os.fstat(f.fileno()).st_size
                self.assertGreater(c._event_offset(f, size, c.iso(start + 3999 * 600)), size * 0.9)
            self.assertEqual(len(list(c.global_events("2023-11"))), len(rows), "a day or month prefix reads all of it")

    def test_a_torn_line_and_a_missing_log_are_passed_over(self):
        path = os.path.join(c.state_dir(), "events.jsonl")
        with open(path, "wb") as f:
            f.write(b'{"ts": "2026-01-01T00:00:00Z", "kind": "a"}\n{"ts": "2026-01-02T0\n[1]\n\xff\n{"ts": "2026-01-03T00:00:00Z", "kind": "b"}')
        self.assertEqual([e["kind"] for e in c.global_events("2026-01-01")], ["a", "b"])
        os.remove(path)
        self.assertEqual(list(c.global_events("")), [])


class CensusSeesUse(Base):  # T-15117 to T-15125: what ran, by hand, hook or night, is not asked to be wired in or retired
    def census(self, jobs, nights=(), events=()):
        from sampo import night
        rows = [{"event": "night", "session_id": None, "ts": c.now(), "data": d} for d in nights]
        rows += [{"event": k, "session_id": "s", "ts": c.now(), "data": {}} for k in events]
        with mock.patch.object(night, "jobs", return_value=jobs), mock.patch.object(outcomes, "_unwired_items", return_value=None), \
                mock.patch.object(c, "ledger_events", side_effect=lambda p, kinds=None, **k: [r for r in rows if r["event"] in kinds]):
            items = outcomes.census(self.p, 14)
            return {f"{i['kind']}:{i['name']}": i for i in items}, outcomes.census_captures(self.p, items, limit=999, days=14)

    def test_a_call_behind_a_plain_lead_in_counts(self):
        for cmd, want in (("cd /home/x/repo && sampo audit prep T-1", "audit"), ("FOREMAN_X=1 timeout 600 sampo audit run T-1", "audit"),
                          ("cd /x; fm repeats --all", "repeats"), ("echo x && sampo audit", None), ("cd $(sampo audit) && ls", None),
                          ("A='x sampo audit' ls", None)):
            with self.subTest(cmd=cmd):
                used = outcomes.used_counts([{"project": "app", "kind": "tool", "tool": "Bash", "target": cmd}], "app")
                self.assertEqual(set(used), {f"verb:{want}"} if want else set())

    def test_the_buss_own_lease_events_are_its_use(self):
        self.assertEqual(self.census([])[0]["feature:bus"]["verdict"], "on, unused")
        items, titles = self.census([], events=["lease_block"])
        self.assertEqual(items["feature:bus"]["verdict"], "used")
        self.assertFalse([t for t in titles if "feature bus" in t])

    def test_a_verb_the_night_runs_is_reached_and_not_captured(self):
        items, titles = self.census([("repeats", ["repeats", "--file"], 0.0)], nights=[{"ran": [], "stopped": ""}])
        self.assertIn("the night runs it", items["verb:repeats"]["reach"])
        self.assertFalse([t for t in titles if "verb repeats" in t or "night repeats" in t])
        self.assertTrue([t for t in self.census([])[1] if "verb repeats" in t], "with no night job it is captured")

    def test_nights_cut_short_are_one_gap_that_names_the_jobs_and_the_reason(self):
        jobs = [("scout", ["scout"], 0.0), ("queue", ["run"], 1.0), ("card fuzz", ["card"], 0.0), ("fits tidy", ["tidy"], 0.0)]
        cut = {"ran": [{"name": "scout"}], "skipped": ["queue"], "stopped": "spend $37.87 reached the limit $2.00"}
        items, titles = self.census(jobs, nights=[cut] * 3)
        mine = [t for t in titles if "night" in t]
        self.assertEqual(len(mine), 1, mine)
        for word in ("night end", "3 of 3 nights", "spend $37.87", "card fuzz", "fits tidy"):
            self.assertIn(word, mine[0])
        self.assertIn("3 of 3 nights skipped it", items["night:queue"]["reach"])
        self.assertEqual(items["night:card fuzz"]["flag"], "never used", "the true count stays")

    def test_a_job_not_due_or_no_night_at_all_is_no_gap(self):
        jobs = [("fits tidy", ["tidy"], 0.0)]
        for nights, why in (([], "no night ran"), ([{"ran": [], "stopped": ""}] * 5, "not due")):
            with self.subTest(why=why):
                items, titles = self.census(jobs, nights=nights)
                self.assertIn(why, items["night:fits tidy"]["reach"])
                self.assertFalse([t for t in titles if ": night " in t])
                self.assertEqual([t for t in titles if "verb night" in t] == [], bool(nights), "its timer ran it")
