"""T-4920 (T-4838 part B): cardmine turns Sampo's own records of repeated work into card requests: pick misses, failed
bench scenarios, closed FIX tasks whose fixes repeat and tool-call sequences that repeat across sessions. A request
carries counts, verbs, tool names and file kinds only, never the words of a prompt, a file or a secret; a request
already covered by a card, or already open, is not filed again, so a second run adds nothing."""
import datetime
import json
import os
import sys
import unittest
from unittest import mock

from helpers import SampoTestCase
from test_callcards import CHECK_UPPER, SCHEMA, UPPER

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "lib"))
from sampo import callcards, cardmine, repeats  # noqa: E402
from sampo import core as c  # noqa: E402

SECRET = "sk-live-4f9a8b7c6d5e4f3a2b1c0d9e8f7a6b5c"
WORDS = ("fooBarQuux", "billing", "ledger", "jane@example.test", "hunter2")  # prompt, path and file words that stay home
KEYS = {"at", "source", "title", "key", "why", "count", "examples"}


def prompt(verb, rel="src/billing/ledger.py"):
    return f"{verb} the fooBarQuux helper in {rel} and mail jane@example.test, password hunter2, key {SECRET}"


class Base(SampoTestCase):
    def setUp(self):
        super().setUp()
        self.cards_dir = os.path.join(self.tmp, "cards")
        os.makedirs(self.cards_dir)
        env = mock.patch.dict(os.environ, {"SAMPO_CALLCARDS": self.cards_dir, "FOREMAN_NO_LOCAL_MODELS": "1"})
        env.start()
        self.addCleanup(env.stop)
        # only this test's cards: the shipped set would cover a request by one word it shares (the result then moves
        # with every card added to the plugin)
        dirs = mock.patch.object(callcards, "card_dirs", lambda root=None: [self.cards_dir])
        dirs.start()
        self.addCleanup(dirs.stop)
        self.p =c._project("mine", self.repo)
        os.makedirs(os.path.join(self.p.dir, "tasks"))
        self.bench = os.path.join(self.tmp, "bench.jsonl")
        self.seqs = []  # the routines `sampo repeats --sequences` finds: none unless a test sets some (no transcript walk)
        self.shapes = []  # T-14518: the Bash habits it finds, likewise
        seq = mock.patch.object(repeats, "sequences", lambda p, days=repeats.SEQ_DAYS: {
            "sequences": self.seqs, "shapes": self.shapes, "days": days, "truncated": False})
        seq.start()
        self.addCleanup(seq.stop)

    # --- fixtures, one per source
    def card(self, name, purpose):
        d = os.path.join(self.cards_dir, name)
        os.makedirs(d)
        with open(os.path.join(d, "card.json"), "w") as f:
            json.dump({"name": name, "purpose": purpose, "examples": [], "kind": "py", "inputs": SCHEMA,
                       "files": ["$path"], "deterministic": False}, f)
        for fn, text in (("gen.py", UPPER), ("check.py", CHECK_UPPER)):
            with open(os.path.join(d, fn), "w") as f:
                f.write(text)

    def rows(self, path, rows):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "a") as f:
            for r in rows:
                f.write(json.dumps(r) + "\n")

    def misses(self, n, verb="rename", rel="src/billing/ledger.py"):
        self.rows(callcards.requests_path(), [{"at": "2026-11-01T00:00:00Z", "text": prompt(verb, rel),
                                               "top": [["shout", 0.04 + i / 100]]} for i in range(n)])

    def failures(self, n, cls="loop", run="r1"):
        self.rows(self.bench, [{"run": run, "scenario": f"s{i}", "kind": "bug", "model": "m", "arm": arm,
                                "passed": False, "failure_class": cls, "split": "train", "trail": [prompt("fix")]}
                               for i in range(n) for arm in ("off", "on")]
                  + [{"run": run, "scenario": "ok", "kind": "bug", "model": "m", "arm": "on", "passed": True,
                      "failure_class": None}])

    def fixes(self, n, title="Fix the flaky parse of {n} in fooBarQuux", scope=("src/billing/ledger.py",),
              type_="FIX", status="done", first=100):
        for i in range(n):
            b = c.Brief.new(f"T-{first + i:04d}", title.format(n="x" * (i + 1)), type_, "S", scope=scope,
                            raw=prompt("fix"), status=status)
            with open(os.path.join(self.p.dir, "tasks", f"T-{first + i:04d}.md"), "w") as f:
                f.write(b.render())

    FILE_ROUTINE = ("Read", "Edit", "sampo task evidence", "git diff")  # 4 calls, reads and rewrites a file

    def routines(self, *rows):
        """What `sampo repeats --sequences` returns (T-3921), as cardmine reads it: rows are (calls, count, sessions)."""
        self.seqs = [{"calls": list(calls), "count": n, "sessions": s, "saved": n * (len(calls) - 1),
                      "example": [prompt("fix")] * len(calls)} for calls, n, s in rows]

    def refusals(self, n, gaps=("step",), tasks=2, where="focus", event="plan_gate_refused"):
        """n plan-gate refusals on `tasks` different tasks, each naming the gaps."""
        for i in range(n):
            c.log_event(self.p, event, task=f"T-{100 + i % tasks:04d}",
                        data={"kinds": sorted({c.gap_kind(g) for g in gaps}), "where": where})

    def mine(self, **kw):
        return cardmine.mine(self.p, bench=self.bench, **kw)

    def filed(self):
        return [r for r in callcards.bench_rows(callcards.requests_path()) if "source" in r]

    def by(self, source):
        return [r for r in self.filed() if r["source"] == source]


class TeachBack(Base):
    """T-5638: only a landed, explicit close can hand a chore to the writer queue."""

    def setUp(self):
        super().setUp()
        self.close_record()

    def close_record(self, status="done", verified="ok", pending=False, result="exit 0", verify="fixture", **meta):
        b = c.Brief.new("T-1234", "a private task title", "FIX", "S", raw=prompt("fix"), status=status)
        b.meta.update(verified=verified, **meta)
        b.add_ac("the requested change works", verify)
        if result:
            b.add_evidence("fixture", result, ac=1, ran=True, world="fixture")
            if c.passing_result(result):
                b.check_ac(1)
        if pending:
            b.append_mark(c.CLOSE_PENDING)
        c.write_atomic(os.path.join(self.p.dir, "tasks", b.id + ".md"), b.render())

    def finish(self, chore, *flags, rc=0):
        from sampo import cli
        args = cli._build_parser(only="task").parse_args(
            ["task", "finish", "T-1234", "--lesson", "not part of this request", "--card", chore,
             "--changelog", "nor is this", "--json", *flags])
        with mock.patch.object(cli, "_task_finish", return_value=rc), mock.patch.object(cli, "_queue_left_out"), \
                mock.patch.object(cli, "_log_steps"):
            self.assertEqual(cli.task_finish(self.p, args), rc)
        self.assertEqual((args.lesson, args.changelog), ("not part of this request", "nor is this"))

    def test_teach_back_finish_once_and_grow_finds_the_pending_chore(self):
        from sampo import cardauthor
        c.write_meta(self.p, {})
        with mock.patch.object(cardauthor, "author", side_effect=AssertionError("no writer at close")):
            self.finish("rename a symbol across files")
            self.finish("a second close must not enqueue more work")
        rows = cardmine._requests(callcards.requests_path())
        self.assertEqual([(r["source"], r["title"], r["why"]) for r in rows],
                         [("teach_back", "rename a symbol across files", "T-1234")])
        self.assertNotIn("not part", json.dumps(rows))
        self.assertNotIn(self.repo, json.dumps(rows))
        self.assertNotIn(SECRET, json.dumps(rows))
        self.assertNotIn("private task title", json.dumps(rows))
        with mock.patch.object(cardauthor, "author", return_value={
                "verdict": "covered", "card": None, "tries": 0, "reason": "fixture"}) as writer:
            cardauthor.grow(self.p, root=self.repo, mine=False, ideas=0, workers=1)
        writer.assert_called_once()
        self.assertEqual(writer.call_args.args[1]["text"], rows[0]["title"])

    def test_teach_back_skips_dry_failed_and_sensitive_closes(self):
        c.write_meta(self.p, {})
        self.finish("rename a symbol", "--dry")
        self.finish("rename a symbol", rc=1)
        c.write_meta(self.p, {"sensitive": True})
        with mock.patch("sys.stderr"):
            self.finish("rename a symbol")
        self.assertFalse(os.path.exists(callcards.requests_path()))

    def test_teach_back_unwritable_requests_warns_after_a_successful_close(self):
        c.write_meta(self.p, {})
        with mock.patch.object(cardmine, "teach_back", side_effect=OSError("busy")), mock.patch("sys.stderr") as err:
            self.finish("rename a symbol")
        self.assertIn("card request", str(err.write.call_args_list))

    def test_teach_back_zero_exit_is_not_a_settled_proven_close(self):
        c.write_meta(self.p, {})
        with mock.patch("sys.stderr"):
            for record in ({"status": "verifying"}, {"verified": "weak"}, {"unproven": ["test"]}, {"verify": "other"},
                           {"pending": True}, {"result": ""}, {"result": "✗ exit 1"}, {"changes_asked": True}):
                with self.subTest(record=record):
                    self.close_record(**record)
                    self.finish("sort records")
                    self.assertFalse(os.path.exists(callcards.requests_path()))
            self.close_record(lane="retained")
            with mock.patch("sampo.lanes.landing_wait", return_value="waiting for landing"):
                self.finish("sort records")
            self.assertFalse(os.path.exists(callcards.requests_path()))
            self.close_record()
            with mock.patch("sampo.ledger.pending_line", return_value="linked tests pending"):
                self.finish("sort records")
            self.assertFalse(os.path.exists(callcards.requests_path()))
            with mock.patch("sampo.ledger.pending_line", side_effect=OSError("unavailable")):
                self.finish("sort records")
            self.assertFalse(os.path.exists(callcards.requests_path()))

    def test_teach_back_retry_after_linked_checks_without_reclosing(self):
        from sampo import cli
        import io
        c.write_meta(self.p, {})
        with mock.patch.object(cli, "_task_finish", side_effect=AssertionError("retried close")):
            for reason, filed in (("deferred", False), ("", True), ("", False)):
                args = cli._build_parser(only="task").parse_args(
                    ["task", "finish", "T-1234", "--card", "sort records", "--json"])
                with mock.patch("sampo.ledger.pending_line", return_value=reason), \
                        mock.patch("sys.stdout", io.StringIO()) as output:
                    self.assertEqual(cli.task_finish(self.p, args), 0)
                row = json.loads(output.getvalue())
                self.assertEqual(row["card_filed"], filed)
                if reason:
                    self.assertIn("retry sampo task finish", row["reason"])
        self.assertEqual(len(cardmine._requests(callcards.requests_path())), 1)

    def test_teach_back_private_terms_hidden_and_unreadable_terms_fail_closed(self):
        c.write_meta(self.p, {})
        terms = os.path.join(c.state_dir(), c.PRIVATE_TERMS)
        c.write_atomic(terms, "{")
        with mock.patch("sys.stderr"):
            self.finish("sort privateword records")
        self.assertFalse(os.path.exists(callcards.requests_path()))
        c.write_atomic(terms, '["privateword"]')
        self.finish("sort privateword records")
        row, = cardmine._requests(callcards.requests_path())
        self.assertIn("sort", row["title"])
        self.assertNotIn("privateword", json.dumps(row))

    def test_teach_back_limits_the_flag_and_excludes_paths_and_multiline_text(self):
        for text in ("   ", "read src/only.py", "rename a symbol\nprivate body"):
            self.assertFalse(cardmine.teach_back("T-1", text))
        self.assertTrue(cardmine.teach_back("T-1", "change " + SECRET + " a " * 400))
        row, = cardmine._requests(callcards.requests_path())
        self.assertNotIn(SECRET, row["title"])
        self.assertLessEqual(len(row["title"]), 300)

    def test_teach_back_concurrent_closes_deduplicate_per_project_and_task(self):
        from concurrent.futures import ThreadPoolExecutor
        with ThreadPoolExecutor(2) as pool:
            added = list(pool.map(lambda tid: cardmine.teach_back(tid, "sort rows", project="first"),
                                  ["T-12", "t-12"]))
        self.assertEqual(sorted(added), [False, True])
        self.assertTrue(cardmine.teach_back("T-12", "sort rows", project="second"))
        self.assertEqual(len(cardmine._requests(callcards.requests_path())), 2)

    def test_teach_back_torn_or_rotated_mining_window_does_not_lose_dedup(self):
        path = callcards.requests_path()
        self.assertTrue(cardmine.teach_back("T-1", "count fields"))
        self.rows(path, [{"text": "unrelated"}])
        with open(path, "ab") as f:
            f.write(b'{"at":')
        with mock.patch.object(cardmine, "MAX_ROWS", 1):
            self.assertFalse(cardmine.teach_back("T-1", "same close"))
            self.assertTrue(cardmine.teach_back("T-2", "list fields"))
        self.assertEqual([r["why"] for r in cardmine._requests(path) if r.get("source")], ["T-1", "T-2"])


class Sources(Base):
    def test_repeated_pick_misses_become_one_request_with_a_verb_and_file_kinds(self):
        self.misses(3)
        self.misses(2, verb="sort", rel="data/ids.json")
        self.misses(1, verb="inline", rel="x.rs")  # once is not a repeat
        r = self.mine()
        got = self.by("pick_miss")
        self.assertEqual(len(got), 2, got)
        top = max(got, key=lambda x: x["count"])
        self.assertEqual((top["count"], set(top), top["examples"][0]["verb"], top["examples"][0]["kinds"]),
                         (3, KEYS, "rename", ["python"]))
        self.assertEqual(len(r["added"]), 2)
        self.assertIn("rename", top["title"])
        self.assertIn("python", top["title"])

    def test_a_failed_bench_scenario_becomes_a_request_by_its_class(self):
        self.failures(2)
        self.failures(1, cls="timeout", run="r2")
        self.mine()
        got = {r["title"]: r for r in self.by("bench_fail")}
        self.assertEqual(len(got), 2, got)
        loop = next(r for r in got.values() if "loop" in r["title"])
        self.assertEqual(loop["count"], 2, "two scenarios, each failed on both arms")
        self.assertEqual(loop["examples"][0]["class"], "loop")
        self.assertEqual(loop["examples"][0]["kind"], "bug")

    def test_a_scenario_that_failed_with_cards_off_alone_is_not_a_request(self):
        self.rows(self.bench, [{"run": "r1", "scenario": "s0", "kind": "bug", "model": "m", "arm": "off",
                                "passed": False, "failure_class": "loop"},
                               {"run": "r1", "scenario": "s0", "kind": "bug", "model": "m", "arm": "on",
                                "passed": True, "failure_class": None}])
        self.mine()
        self.assertEqual(self.by("bench_fail"), [], "the cards answered it")

    def test_a_class_or_kind_outside_louhis_lists_is_unknown(self):
        self.rows(self.bench, [{"run": "r1", "scenario": f"s{i}", "split": "train", "kind": "ledger-billing", "model": "m", "arm": "on",
                                "passed": False, "failure_class": "hunter2_fooBarQuux"} for i in range(2)])
        self.mine()
        got = self.by("bench_fail")
        self.assertEqual([(r["examples"][0]["class"], r["examples"][0]["kind"], r["count"]) for r in got],
                         [("unknown", "unknown", 2)])
        with open(callcards.requests_path()) as f:
            text = f.read()
        for bad in ("hunter2", "fooBar", "billing", "ledger"):
            self.assertNotIn(bad, text)

    def test_bench_misses_filed_by_the_bench_itself_count_with_its_rows_once(self):
        self.failures(1)
        self.rows(callcards.requests_path(), [{"at": "x", "text": prompt("fix"), "top": [], "scenario": "s0",
                                               "run": "r1", "model": "m", "arm": "on", "split": "train", "failure_class": "loop"}])
        self.mine()
        self.assertEqual([(r["source"], r["count"]) for r in self.filed()], [("bench_fail", 1)])

    def test_only_graded_training_misses_reach_mining_and_authoring_including_legacy_files(self):
        from sampo import cardauthor, louhi
        train, other, held = louhi.draw(31, ["bug"], ["python"], 3)
        self.assertEqual([s["split"] for s in (train, other, held)], ["train", "train", "holdout"])
        legacy = dict(run="s31-001", model="m", kind="bug", arm="on", failure_class="loop")
        rows = [dict(legacy, scenario=train["id"], text="learn this"),
                dict(legacy, run="s4-018", scenario="s4-018-m04", text="minted train"),
                dict(legacy, scenario=held["id"], text="held"),
                dict(legacy, scenario=held["id"], split="train", text="conflicting"),
                dict(legacy, scenario=other["id"], split="invalid", text="ambiguous"),
                dict(legacy, scenario="unknown", text="missing"),
                dict(legacy, scenario="reserved", split="holdout", text="withheld"),
                dict(legacy, scenario="infra", split="train", text="ungraded", error=prompt("fix"))]
        self.rows(self.bench, [dict(r, passed=False) for r in rows])
        self.rows(callcards.requests_path(), rows + [{"text": "ordinary pick miss"}])
        self.assertCountEqual([r["text"] for r in cardauthor.requests()], ["learn this", "minted train", "ordinary pick miss"])
        self.mine()
        self.assertEqual([r["count"] for r in self.by("bench_fail")], [2])
        self.assertEqual([r["count"] for r in cardmine._bench_fails([], rows)], [2])

    def test_a_holdout_with_no_id_is_not_an_ordinary_pick_miss(self):
        self.rows(callcards.requests_path(), [{"split": "holdout", "text": prompt("fix")} for _ in range(5)])
        self.mine()
        self.assertEqual(self.by("pick_miss"), [])

    def test_repeated_closed_fixes_become_a_request(self):
        self.fixes(4)
        self.fixes(1, title="Add a CSV export", type_="FEATURE", first=200)  # not a FIX
        self.fixes(3, title="Fix the flaky parse of {n} in fooBarQuux", status="active", first=300)  # not closed
        self.mine()
        got = self.by("fix_repeat")
        self.assertEqual(len(got), 1, got)
        self.assertEqual(got[0]["count"], 4)
        ex = got[0]["examples"][0]
        self.assertEqual((ex["verbs"], ex["kinds"], ex["tiers"]), (["fix"], ["python"], {"S": 4}))

    def test_two_fixes_are_not_a_repeat(self):
        self.fixes(2)
        self.mine()
        self.assertEqual(self.by("fix_repeat"), [])

    def test_a_four_call_file_reading_routine_sequence_in_five_sessions_is_filed_by_calls_saved(self):
        # the smallest routine filed (3 calls in 2 sessions) saves 2 * 2 = 4: a 2-saving one cannot pass the filter
        self.routines((self.FILE_ROUTINE, 5, 5), (("Read", "Edit", "Write"), 2, 2))  # saves 15, then 4
        self.mine()
        got = self.by("routine")
        self.assertEqual([x["examples"][0]["saved"] for x in got], [15, 4], got)
        self.assertEqual(got[0]["examples"][0]["tools"], list(self.FILE_ROUTINE))
        self.assertEqual(got[0]["examples"][0]["sessions"], 5)
        self.assertEqual(got[0]["count"], 5)

    def test_a_routine_of_only_sampo_bookkeeping_or_waits_files_no_request(self):
        self.routines((("sampo task evidence", "sampo check", "sampo task log"), 9, 5),
                      (("pgrep -f pilot", "tail -n 20 run.log", "sleep 30"), 9, 5),
                      (("git status", "sampo next", "pgrep -f lane"), 9, 5))
        self.mine()
        self.assertEqual(self.by("routine"), [])

    def test_nothing_recorded_files_nothing(self):
        self.assertEqual(self.mine()["added"], [])
        self.assertFalse(os.path.exists(callcards.requests_path()))

    def test_a_torn_line_and_a_foreign_row_are_skipped(self):
        self.misses(2)
        with open(callcards.requests_path(), "a") as f:
            f.write('{"text": "cut\n[1, 2]\n"just text"\n')
        self.assertEqual(len(self.mine()["added"]), 1)

    def test_a_dry_run_writes_nothing(self):
        self.misses(3)
        r = cardmine.mine(self.p, bench=self.bench, write=False)
        self.assertEqual(len(r["added"]), 1)
        self.assertEqual(self.filed(), [])


class Aggregates(Base):
    def plant(self):
        self.misses(3)
        self.failures(2)
        self.fixes(4)
        # a planted call that is not a command name: it never reaches a request either
        self.routines((self.FILE_ROUTINE, 6, 6), ((prompt("fix"), "Edit", "Read"), 6, 6))

    def test_no_secret_prompt_word_or_path_reaches_a_request(self):
        self.plant()
        self.mine()
        rows = self.filed()
        self.assertEqual({r["source"] for r in rows}, {"pick_miss", "bench_fail", "fix_repeat", "routine"})
        with open(callcards.requests_path()) as f:
            mined = "".join(line for line in f if '"source"' in line)
        for bad in (SECRET, "sk-live", *WORDS, "src/", ".py", "fooBar", "password", "mail"):
            self.assertNotIn(bad, mined)
        for r in rows:
            self.assertEqual(set(r), KEYS, r)
            self.assertIsInstance(r["count"], int)
            self.assertIsInstance(r["examples"], list)

    def test_every_example_value_is_a_number_a_vocabulary_word_or_a_tool_name(self):
        self.plant()
        self.mine()

        def leaves(x):
            if isinstance(x, dict):
                for k, v in x.items():
                    yield str(k)
                    yield from leaves(v)
            elif isinstance(x, list):
                for v in x:
                    yield from leaves(v)
            else:
                yield x
        allowed = set(cardmine.VERBS) | set(cardmine.KINDS) | set(cardmine.COUNTED) | {"S", "M", "L"}
        allowed |= {cardmine._call_name(t) for t in self.FILE_ROUTINE}  # a routine's call names are command names
        for r in self.filed():
            for leaf in leaves(r["examples"]):
                ok = isinstance(leaf, (int, float)) or leaf in allowed or leaf in {"Read", "Edit", "Bash"} \
                    or leaf in ("bug", "loop", "unknown")
                self.assertTrue(ok, f"{leaf!r} in {r['source']}")

    def test_a_planted_secret_in_the_ledger_target_never_leaves_it(self):
        self.routines((self.FILE_ROUTINE, 6, 6))
        self.mine()
        with open(callcards.requests_path()) as f:
            self.assertNotIn(SECRET, f.read())

    def test_mined_rows_are_not_read_back_as_pick_misses(self):
        self.misses(3)
        self.mine()
        r = cardmine.mine(self.p, bench=self.bench, write=False)
        self.assertEqual(r["added"], [])
        self.assertEqual(r["found"], 1, "the one group, not the filed request as a miss")


class Dedupe(Base):
    def test_dedupe_a_second_run_adds_nothing(self):
        self.misses(3)
        self.failures(2)
        self.fixes(4)
        self.routines((self.FILE_ROUTINE, 6, 6))
        first = self.mine()
        n = len(self.filed())
        self.assertGreaterEqual(n, 4)
        self.assertEqual(len(first["added"]), n)
        second = self.mine()
        self.assertEqual(second["added"], [])
        self.assertEqual(len(self.filed()), n)
        self.assertEqual(second["open"], n)

    def test_dedupe_against_a_card_that_covers_the_request(self):
        self.card("rename-symbol", "rename a symbol in python files")
        self.misses(3)
        self.misses(3, verb="sort", rel="data/ids.json")
        r = self.mine()
        self.assertEqual([x["examples"][0]["verb"] for x in self.by("pick_miss")], ["sort"])
        self.assertEqual(r["covered"], 1)

    def test_dedupe_a_card_below_the_floor_does_not_cover(self):
        self.card("shout", "uppercase the text of one file")
        self.misses(3)
        self.assertEqual(len(self.mine()["added"]), 1)

    def test_dedupe_against_an_open_request_with_the_same_normalized_title(self):
        self.misses(3)
        self.mine()
        title = self.by("pick_miss")[0]["title"]
        os.remove(callcards.requests_path())
        self.misses(3)
        self.rows(callcards.requests_path(), [{"at": "x", "source": "hand", "title": title.upper() + "!!", "why": "w",
                                               "count": 1, "examples": []}])
        r = self.mine()
        self.assertEqual(r["added"], [])
        self.assertEqual(r["open"], 1)

    def test_dedupe_against_an_open_request_with_a_near_identical_token_set(self):
        self.misses(3)
        self.mine()
        title = self.by("pick_miss")[0]["title"]
        os.remove(callcards.requests_path())
        self.misses(3)
        self.rows(callcards.requests_path(), [{"at": "x", "source": "hand", "title": title + " again", "why": "w",
                                               "count": 1, "examples": []}])
        self.assertEqual(self.mine()["added"], [])

    def test_dedupe_a_different_request_is_not_taken_for_an_open_one(self):
        self.misses(3)
        self.misses(3, verb="sort", rel="data/ids.json")
        self.mine()
        self.assertEqual(len({r["title"] for r in self.by("pick_miss")}), 2)

    def test_dedupe_two_fix_clusters_keep_their_own_requests(self):
        self.fixes(3)
        self.fixes(3, title="Repair the broken export of {n} totals", scope=("web/app.js",), first=200)
        self.mine()
        self.assertEqual(len(self.by("fix_repeat")), 2)

    def test_dedupe_two_fix_clusters_of_one_verb_and_kind_are_told_apart_by_their_key(self):
        self.fixes(3)
        self.fixes(3, title="Fix the broken render of {n} widget", first=200)  # same verb, same python scope
        self.mine()
        got = self.by("fix_repeat")
        self.assertEqual(len(got), 2, got)
        self.assertEqual(len({r["key"] for r in got}), 2)
        self.assertTrue(all(r["key"].startswith("fix:") for r in got))
        self.assertEqual(self.mine()["added"], [], "a second run files neither again")
        self.fixes(3, title="Fix the stale cache of {n} session", first=300)  # a third one, in a later run
        self.assertEqual(len(self.mine()["added"]), 1)
        self.assertEqual(len(self.by("fix_repeat")), 3)

    def test_dedupe_a_request_without_a_key_still_matches_by_title_but_a_keyed_one_does_not(self):
        self.fixes(3)
        self.mine()
        row = self.by("fix_repeat")[0]
        os.remove(callcards.requests_path())
        self.rows(callcards.requests_path(), [{k: v for k, v in row.items() if k != "key"}])
        self.assertEqual(self.mine()["added"], [], "an old row with no key: its title holds")

    def test_dedupe_a_bench_failure_and_a_repeated_fix_are_covered_by_a_card_like_a_pick_miss(self):
        self.card("loop-bug", "a bug that loops")
        self.card("fix-python", "fix python")
        self.failures(2)
        self.fixes(3)
        r = self.mine()
        self.assertEqual((self.by("bench_fail"), self.by("fix_repeat")), ([], []))
        self.assertEqual(r["covered"], 2)

    def test_a_busy_lock_files_nothing_and_says_why(self):
        self.misses(3)
        with mock.patch.object(c, "lock", side_effect=c.LockTimeout("lock busy: x")):
            r = self.mine()
        self.assertEqual((r["added"], r["found"]), ([], 1))
        self.assertIn("busy", r["reason"])
        self.assertEqual(self.filed(), [])
        self.assertEqual(len(self.mine()["added"]), 1, "the next run files it")

    def test_dedupe_a_cap_per_source_keeps_a_second_run_empty(self):
        for i in range(cardmine.TOP + 3):
            self.misses(2, verb=cardmine.VERBS[i], rel=f"a{i}.py")
        first = self.mine()
        self.assertEqual(len(first["added"]), cardmine.TOP)
        second = self.mine()
        self.assertEqual(second["added"], [])
        self.assertEqual(second["found"], cardmine.TOP, "the three left out stay out: no reaching further down")

    def test_dedupe_writes_hold_while_two_runs_race(self):
        self.misses(3)
        import threading
        out = []
        ts = [threading.Thread(target=lambda: out.append(len(self.mine()["added"]))) for _ in range(4)]
        for t in ts:
            t.start()
        for t in ts:
            t.join()
        self.assertEqual(sorted(out), [0, 0, 0, 1])
        self.assertEqual(len(self.filed()), 1)


class Repeats(Base):
    """T-5887: the sessions' own repeated chores are card requests too: routines `sampo repeats --sequences` ranks, the
    plan gate's refusals by the kind of gap, and the guard refusals Sampo forgave."""
    ROUTINE = ("sampo task evidence", "git status", "Edit")  # a file step: only those are card-shaped (T-5633)

    def test_a_routine_of_three_calls_in_two_sessions_becomes_a_request_naming_its_source_and_count(self):
        self.routines((self.ROUTINE, 5, 3))
        r = self.mine()
        got = self.by("routine")
        self.assertEqual(len(got), 1, got)
        row = got[0]
        self.assertEqual((set(row), row["count"], row["key"].startswith("routine:")), (KEYS, 5, True))
        self.assertEqual(row["examples"][0]["tools"], list(self.ROUTINE))
        self.assertEqual(row["examples"][0]["sessions"], 3)
        self.assertIn("sampo task evidence", row["title"])
        self.assertIn("5", row["why"])
        self.assertIn("sampo repeats", row["why"])
        self.assertEqual(len(r["added"]), 1)

    def test_a_routine_of_two_calls_or_one_session_is_not_a_request(self):
        self.routines((("git status", "git diff"), 9, 4), (self.ROUTINE, 6, 1))
        self.mine()
        self.assertEqual(self.by("routine"), [])

    def test_only_the_top_routines_are_requested_per_run_and_a_second_run_adds_nothing(self):
        self.routines(*[((f"sampo task {w}", f"git {w}", "Edit"), 10 - i, 2) for i, w in enumerate(
            ["alpha", "beta", "gamma", "delta", "epsilon", "zeta", "eta", "theta"])])
        first = self.mine()
        self.assertEqual(len(self.by("routine")), cardmine.NEW_TOP)
        self.assertEqual(self.by("routine")[0]["count"], 10)
        second = self.mine()
        self.assertEqual((second["added"], len(self.by("routine"))), ([], cardmine.NEW_TOP))
        self.assertEqual(len(first["added"]), cardmine.NEW_TOP)

    def test_a_routine_is_deduped_against_an_open_request_and_a_card(self):
        self.routines((self.ROUTINE, 5, 3))
        self.mine()
        title = self.by("routine")[0]["title"]
        os.remove(callcards.requests_path())
        self.rows(callcards.requests_path(), [{"at": "x", "source": "hand", "title": title, "why": "w", "count": 1,
                                               "examples": []}])
        self.assertEqual(self.mine()["added"], [], "an open hand-written request with the same title")
        os.remove(callcards.requests_path())
        self.card("sampo-evidence", "sampo task evidence git status sampo lane accept")
        r = self.mine()
        self.assertEqual((r["added"], r["covered"]), ([], 1), "a card that ranks for it covers it")

    def test_a_routine_keeps_command_names_and_drops_other_words(self):
        self.routines((("sampo task evidence", "grep fooBarQuux hunter2 " + SECRET, "Agent sampo:builder"), 4, 2),
                      (("Read", f"curl https://jane@example.test/{SECRET}", "Edit"), 4, 2))
        self.mine()
        with open(callcards.requests_path()) as f:
            mined = f.read()
        for bad in (SECRET, "sk-live", "fooBar", "hunter2", "jane", "example.test"):
            self.assertNotIn(bad, mined)
        self.assertIn("grep", mined)

    def test_a_routine_the_repeats_scan_cannot_read_files_nothing(self):
        with mock.patch.object(repeats, "sequences", side_effect=OSError("no transcripts")):
            self.assertEqual(self.mine()["added"], [])

    def test_a_repeated_plan_gate_refusal_kind_becomes_a_request_naming_its_source_and_count(self):
        self.refusals(4, gaps=("Approach (options → choice → why): 3+ options", "step"))
        self.refusals(3, gaps=("acceptance criterion",), where="lane")
        self.mine()
        got = {r["key"]: r for r in self.by("plan_refusal")}
        self.assertEqual(set(got), {"plan:approach", "plan:steps", "plan:criteria"}, got)
        self.assertEqual((got["plan:approach"]["count"], got["plan:criteria"]["count"]), (4, 3))
        self.assertIn("plan gate", got["plan:approach"]["why"])
        self.assertIn("4", got["plan:approach"]["why"])
        self.assertEqual(set(got["plan:approach"]), KEYS)

    def test_a_plan_kind_refused_twice_or_on_one_task_is_not_a_repeat(self):
        self.refusals(2, gaps=("step",))
        self.refusals(5, gaps=("acceptance criterion",), tasks=1)  # one task asked again and again is that task's gap
        self.mine()
        self.assertEqual(self.by("plan_refusal"), [])

    def test_plan_refusals_are_deduped_on_a_second_run(self):
        self.refusals(4, gaps=("step",))
        self.assertEqual(len(self.mine()["added"]), 1)
        self.assertEqual(self.mine()["added"], [])

    def test_a_guard_refusal_sampo_forgave_three_times_becomes_a_request(self):
        for _ in range(3):
            c.log_event(self.p, "guard_forgiven", data={"category": "rewrite", "rule": "sed-in-place"})
        c.log_event(self.p, "guard_forgiven", data={"category": "other", "rule": "x"})
        self.mine()
        got = self.by("guard_false")
        self.assertEqual([(r["key"], r["count"]) for r in got], [("guard:rewrite:sed-in-place", 3)])
        self.assertIn("forgave", got[0]["why"])

    def test_the_new_sources_carry_no_secret_or_prompt_word(self):
        self.routines((("sampo task evidence", "git status", "Edit"), 4, 2))
        self.refusals(3, gaps=("step",))
        for _ in range(3):
            c.log_event(self.p, "guard_forgiven", data={"category": "rewrite", "rule": prompt("fix")})
        self.mine()
        self.assertEqual({r["source"] for r in self.filed()}, {"routine", "plan_refusal"})
        with open(callcards.requests_path()) as f:
            mined = f.read()
        for bad in (SECRET, "fooBar", "jane", "hunter2"):
            self.assertNotIn(bad, mined)

    def test_a_refused_plan_gate_logs_the_kinds_of_gap_it_named(self):
        c.log_plan_gate_refused(self.p, ["Interpretation: 2 readings", "step", "a cold rival read (x)",
                                         "approval (M tier needs it)", "an Undo: line on step 2", "something new"],
                                task="T-0001", where="lane")
        ev = c.ledger_tail(self.p, 5, kinds=["plan_gate_refused"])
        self.assertEqual(len(ev), 1)
        self.assertEqual(ev[0]["task"], "T-0001")
        self.assertEqual(ev[0]["data"], {"kinds": ["approval", "door", "interpretation", "other", "rival", "steps"],
                                         "where": "lane"})

    def test_a_focus_refusal_for_a_thin_plan_is_logged_as_a_plan_gate_refusal(self):
        from sampo import cli
        b = c.Brief.new("T-0777", "Thin plan", "FIX", "S", raw="x")
        with mock.patch.object(c, "effective_autonomy", lambda p, meta=None: "standard"), \
                self.assertRaises(c.PolicyError):
            cli._focus_refusal(self.p, b)
        ev = c.ledger_tail(self.p, 5, kinds=["plan_gate_refused"])
        self.assertEqual([(e["task"], e["data"]["where"]) for e in ev], [("T-0777", "focus")])
        self.assertIn("criteria", ev[0]["data"]["kinds"])


class StackRules(Base):
    """T-5639: one request per Avoid bullet of each stack card the project's map matches."""
    CARD = """---
name: fixture-stack
title: Fixture stack
area: python
tags: [python]
detect: [dep:fixture]
licence: MIT
---
A fixture stack card for the tests.

## Verify
- `pytest -q`.

## Avoid
- Do not call `eval` on input.
- Do not pin floating versions.
- Do not swallow `KeyError` silently.
"""

    def setUp(self):
        super().setUp()
        self.stack = os.path.join(self.tmp, "library", "cards")
        os.makedirs(os.path.join(self.stack, "python"))
        with open(os.path.join(self.stack, "python", "fixture-stack.md"), "w", encoding="utf-8") as f:
            f.write(self.CARD)
        lib_cards = mock.patch.object(cardmine.lib, "CARDS", self.stack)
        lib_cards.start()
        self.addCleanup(lib_cards.stop)

    def map_names(self, *names):
        with open(os.path.join(self.p.dir, "map.json"), "w", encoding="utf-8") as f:
            json.dump({"lib_cards": [{"name": n, "detect": ["dep:fixture"], "score": 1} for n in names]}, f)

    def test_stack_rule_each_avoid_bullet_of_a_matching_card_is_one_request_with_its_card_section_and_licence(self):
        self.map_names("fixture-stack")
        self.mine()
        got = self.by("stack_rule")
        self.assertEqual(len(got), 3, got)
        self.assertEqual({r["examples"][0]["card"] for r in got}, {"fixture-stack"})
        self.assertEqual({r["examples"][0]["section"] for r in got}, {"Avoid"})
        self.assertEqual({r["examples"][0]["licence"] for r in got}, {"MIT"})
        self.assertIn("Do not call `eval` on input.", {r["title"].split(": ", 1)[1] for r in got})
        self.assertTrue(all("fixture-stack" in r["why"] and "Avoid" in r["why"] and "MIT" in r["why"] for r in got))
        self.assertTrue(all(set(r) == KEYS for r in got))

    def test_stack_rule_a_second_run_files_none(self):
        self.map_names("fixture-stack")
        self.mine()
        again = self.mine()
        self.assertEqual(again["added"], [])
        self.assertEqual(len(self.by("stack_rule")), 3)

    def test_stack_rule_a_long_avoid_bullet_is_capped_in_its_title_subject_and_why(self):  # T-6814 review: intent MEDIUM
        long = "Do not " + "very " * 320 + "trust input."
        with open(os.path.join(self.stack, "python", "fixture-stack.md"), "w", encoding="utf-8") as f:
            f.write(self.CARD.replace("- Do not call `eval` on input.", "- " + long))
        self.map_names("fixture-stack")
        self.mine()
        got = self.by("stack_rule")
        self.assertEqual(len(got), 3, got)
        self.assertTrue(all(len(r["title"]) <= 200 for r in got), [len(r["title"]) for r in got])
        self.assertTrue(all(len(r["why"]) <= 300 for r in got), [len(r["why"]) for r in got])

    def test_stack_rule_an_unmatched_card_files_none(self):
        self.map_names("some-other-stack")
        self.mine()
        self.assertEqual(self.by("stack_rule"), [])

    def test_stack_rule_a_card_without_an_open_licence_files_no_request(self):  # review: the NEVER line, intent lens
        for lic in (None, "Proprietary", "CC-BY-NC-4.0"):
            text = self.CARD.replace("licence: MIT\n", "" if lic is None else f"licence: {lic}\n")
            with open(os.path.join(self.stack, "python", "fixture-stack.md"), "w", encoding="utf-8") as f:
                f.write(text)
            self.map_names("fixture-stack")
            self.mine()
            self.assertEqual(self.by("stack_rule"), [], f"licence {lic!r} is not open: no rule is requested")

    def test_stack_rule_a_card_matched_twice_files_nothing(self):  # review: a glob with two folders
        for sub in ("python", "other"):
            os.makedirs(os.path.join(self.stack, sub), exist_ok=True)
            with open(os.path.join(self.stack, sub, "fixture-stack.md"), "w", encoding="utf-8") as f:
                f.write(self.CARD)
        self.map_names("fixture-stack")
        self.mine()
        self.assertEqual(self.by("stack_rule"), [], "two cards with one name are ambiguous: none is read")


class HabitShapes(Base):  # T-14518: the Bash habits sessions run by hand, from the transcripts, as card requests
    def shape(self, shape, count=4, sessions=2, weeks=None):
        self.shapes.append({"shape": shape, "count": count, "sessions": sessions,
                            "weeks": weeks or {"2026-W50": count}, "example": "sampo task show T-0001"})

    def test_a_bash_habit_run_in_two_sessions_becomes_a_transcript_request_with_its_weeks(self):
        self.shape("sampo task show …")
        r = self.mine()
        got = self.by("transcript")
        self.assertEqual(len(got), 1, got)
        self.assertEqual((got[0]["title"], got[0]["count"], got[0]["examples"][0]["tools"]),
                         ("habit: sampo task show …", 4, ["Bash"]))
        self.assertEqual(r["transcript_by_week"], {"2026-W50": 1})

    def test_a_habit_below_three_calls_or_in_one_session_files_nothing(self):
        self.shape("sampo task show …", count=2, sessions=2)
        self.shape("sampo lane list …", count=5, sessions=1)
        self.assertEqual(self.by("transcript"), [])

    def test_a_habit_title_keeps_command_words_and_drops_paths_and_secrets(self):
        self.shape("cat /home/alice/secret-plan.md …", count=3)
        self.mine()
        text = json.dumps(self.filed())
        self.assertEqual(self.by("transcript")[0]["title"], "habit: cat …")
        self.assertNotIn("secret", text)
        self.assertNotIn("home", text)

    def test_a_second_run_adds_no_habit_again(self):
        self.shape("sampo task show …")
        self.mine()
        self.mine()
        self.assertEqual(len(self.by("transcript")), 1)


if __name__ == "__main__":
    unittest.main()
