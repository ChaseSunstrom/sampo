"""T-11388: mining a finished session reads its whole transcript, subagents included, and files what it teaches. Each
finding carries its kind, the session and time it came from, and a quote that is byte-exact from the JSONL, so a
finding can be checked against its source. A subagent that repeats its parent's friction adds no second finding, and
the digest counts what was mined and filed by kind. The fixtures are three finished sessions (Sampo, Parlor, JARVIS)
with known findings."""
import json
import os
import sys
import time
import unittest
from unittest import mock

from helpers import SampoTestCase

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "lib"))
from sampo import mine  # noqa: E402

FIX = os.path.join(os.path.dirname(__file__), "fixtures", "mine")
SAMPO_SID = "5f1c0a00-0000-4000-8000-000000000001"
PARLOR_SID = "7c2e9d10-0000-4000-8000-000000000002"
JARVIS_SID = "9e4b1f20-0000-4000-8000-000000000003"
REFUSAL = ("PreToolUse:Bash hook error: Foreman guard: blocked state-direct: /work/sampo/state/tasks.json is Foreman "
           "state. Change it through the sampo CLI.")
ECONN = "Error: connect ECONNREFUSED 127.0.0.1:5432"
STEER = "Never push straight to main, open a branch for it."
STUCK = "T-10826 STUCK: waiting for its builder's next commit with no builder for 118 min"


def transcript(project, sid):
    return os.path.join(FIX, project, sid + ".jsonl")


class Mined(SampoTestCase):
    """One fixture session per project, mined the way the session-end trigger will call the miner."""

    def mined(self, project, sid):
        return mine.mine_transcript(transcript(project, sid))

    def by_kind(self, findings, kind):
        return [f for f in findings if f["kind"] == kind]


class EachProjectFilesItsKnownFindings(Mined):
    def test_sampo_session_files_its_guard_refusal_and_nothing_else(self):
        # the subagent's prompt says "Never trust ..." but it is the agent's brief, not the user's steer: no steer here
        r = self.mined("sampo", SAMPO_SID)
        kinds = sorted(f["kind"] for f in r["findings"])
        self.assertEqual(kinds, ["guard"])

    def test_parlor_session_files_the_repeated_failure_and_the_user_steer(self):
        r = self.mined("parlor", PARLOR_SID)
        self.assertEqual(sorted(f["kind"] for f in r["findings"]), ["retry", "steer"])
        retry = self.by_kind(r["findings"], "retry")[0]
        self.assertEqual(retry["count"], 3)
        self.assertIn(ECONN, retry["quote"])

    def test_jarvis_session_files_the_repeated_sequence_and_the_stuck_lane(self):
        r = self.mined("jarvis", JARVIS_SID)
        self.assertEqual(sorted(f["kind"] for f in r["findings"]), ["card", "stuck"])
        self.assertIn(STUCK, self.by_kind(r["findings"], "stuck")[0]["quote"])


class EvidenceIsByteExact(Mined):
    def test_every_quote_is_a_byte_exact_span_of_its_source_file_with_session_and_time(self):
        for project, sid in (("sampo", SAMPO_SID), ("parlor", PARLOR_SID), ("jarvis", JARVIS_SID)):
            path = transcript(project, sid)
            with open(path, encoding="utf-8") as f:
                raw = f.read()
            for fd in self.mined(project, sid)["findings"]:
                with self.subTest(kind=fd["kind"], project=project):
                    self.assertIn(fd["quote"], raw, "a quote must be copied from the JSONL, never paraphrased")
                    self.assertEqual(fd["session"], sid)
                    self.assertTrue(fd["ts"].startswith("2026-12-09T"), fd["ts"])
                    self.assertIn(fd["source"], ("main", "subagent"))


class WardRefusalsAreMined(Mined):  # T-11388: the guard's current refusal text (Ward: blocked) is mined, not only the old one
    def test_a_ward_refusal_in_a_tool_result_files_a_guard_finding(self):
        path = os.path.join(self.tmp, "ward.jsonl")
        ward = ("PreToolUse:Bash hook error: Ward: blocked state-direct: /work/sampo/state/tasks.json is Foreman state. "
                "Change it through the sampo CLI.")
        rows = [{"type": "assistant", "timestamp": "2026-12-09T12:00:00Z", "message": {"role": "assistant", "content": [
                    {"type": "tool_use", "id": "t1", "name": "Bash", "input": {"command": "echo state >> tasks.json"}}]}},
                {"type": "user", "timestamp": "2026-12-09T12:00:01Z", "message": {"role": "user", "content": [
                    {"type": "tool_result", "tool_use_id": "t1", "content": ward, "is_error": True}]}}]
        with open(path, "w", encoding="utf-8") as f:
            f.write("".join(json.dumps(r) + "\n" for r in rows))
        guards = self.by_kind(mine.mine_transcript(path)["findings"], "guard")
        self.assertEqual([g["key"] for g in guards], ["guard:rule:state-direct"])
        self.assertIn(ward, guards[0]["quote"])


class SubagentsReadButDoNotDuplicate(Mined):
    def test_the_subagent_repeat_of_the_guard_refusal_is_one_finding_with_both_sources(self):
        r = self.mined("sampo", SAMPO_SID)
        guards = self.by_kind(r["findings"], "guard")
        self.assertEqual(len(guards), 1, "the subagent saw the same refusal: one finding, not two")
        self.assertEqual(sorted(guards[0]["sources"]), ["main", "subagent"])
        self.assertIn("state-direct", guards[0]["key"])

    def test_the_finding_keys_are_stable_across_two_mines_of_one_session(self):
        a = sorted(f["key"] for f in self.mined("parlor", PARLOR_SID)["findings"])
        b = sorted(f["key"] for f in self.mined("parlor", PARLOR_SID)["findings"])
        self.assertEqual(a, b)
        self.assertEqual(len(a), len(set(a)))


class RoutineAnalysis(SampoTestCase):
    @staticmethod
    def reference(sigs):
        """Direct enumeration on small inputs, counting every start, including overlaps."""
        for size in range(len(sigs) // mine.CARD_REPEATS, mine.CARD_LEN - 1, -1):
            windows = [sigs[i:i + size] for i in range(len(sigs) - size + 1)]
            for first, seq in enumerate(windows):
                if len(set(seq)) > 1 and windows.count(seq) >= mine.CARD_REPEATS:
                    return list(seq), windows.count(seq), first
        return None

    def test_longest_routine_matches_enumeration_for_overlaps_ties_and_uniform_runs(self):
        import itertools
        import random
        for size in range(8, 12):
            for calls in itertools.product("ab", repeat=size):
                self.assertEqual(mine._routine(calls), self.reference(calls), calls)
        rng = random.Random(11388)
        cases = ["", "abababa", "abcdXbcdeYbcdeZabcd", "a" * 42 + "b", "ab" * 40, "a" * 20 + "ba" * 4]
        cases.extend("".join(rng.choices("abc", k=n)) for n in range(8, 65))
        for calls in cases:
            self.assertEqual(mine._routine(calls), self.reference(calls), calls)

    def test_routine_search_limits_signature_reads_including_slices(self):
        class Signatures(list):
            reads = 0

            def __getitem__(self, key):
                result = super().__getitem__(key)
                self.reads += len(result) if isinstance(key, slice) else 1
                return result

        reads = []
        for size in (128, 256, 512):
            calls = Signatures(str(i) for i in range(size))
            start = time.process_time()
            self.assertIsNone(mine._routine(calls))
            reads.append(calls.reads)
            if os.environ.get("FM_RUN_PROGRESS"):
                print(f"Routine search {size} calls, {calls.reads} signature reads, {time.process_time() - start:.6f}s CPU")
        self.assertLessEqual(reads[-1], 8 * reads[0])
        self.assertLessEqual(reads[-1], 8 * size * size.bit_length())

    def test_retry_uses_the_first_matching_call_even_with_duplicate_or_missing_ids(self):
        path = os.path.join(self.tmp, "duplicate.jsonl")
        blocks = []
        for i, cid in enumerate(("same", None, ["a"], {"a": 1})):
            error = {"type": "tool_result", "tool_use_id": cid, "is_error": True, "content": f"failed {i}"}
            blocks.extend([{"type": "tool_use", "id": cid, "name": "Read"}, error,
                           {"type": "tool_use", "id": cid, "name": "Edit"}, error, error])
        with open(path, "w", encoding="utf-8") as f:
            f.write(json.dumps({"message": {"content": blocks}}) + "\n")
        found = mine.mine_transcript(path)["findings"]
        self.assertEqual([x["count"] for x in found if x["kind"] == "retry"], [3] * 4)

    def test_steering_tries_each_sentence_once_and_preserves_the_first_quote(self):
        # A failed search starting at every character rescans the entire suffix of a long command.
        text = "x" * 8192 + ".  Do not rewrite it! Never again?\nAlways check."
        self.assertIsNone(mine.STEER.match("Before always", 1))
        self.assertEqual([m[0] for m in mine.STEER.finditer(text)],
                         ["  Do not rewrite it!", " Never again?", "Always check."])
        path = os.path.join(self.tmp, "steering.jsonl")
        with open(path, "w", encoding="utf-8") as f:
            f.write(json.dumps({"type": "user", "message": {"content": text}}) + "\n")
        finding, = mine.mine_transcript(path)["findings"]
        self.assertEqual(finding["quote"], "Do not rewrite it!")

    def test_routine_keeps_only_the_quote_from_each_large_call_line(self):
        import weakref

        class RawLine(str):
            pass

        path = os.path.join(self.tmp, "long.jsonl")
        with open(path, "w", encoding="utf-8"):
            pass
        refs = []

        def entries(*args):
            for i in range(16):
                raw = RawLine("  " + str(i) + "x" * 8192)
                refs.append(weakref.ref(raw))
                block = {"type": "tool_use", "name": ("Read", "Edit")[i % 2]}
                yield {"message": {"content": [block]}}, raw
            # The iterator and its caller may still refer to the current line.
            self.assertFalse(any(ref() is not None for ref in refs[:-1]))

        with mock.patch.object(mine, "_entries", entries):
            finding, = mine.mine_transcript(path)["findings"]
        self.assertEqual(finding["quote"], "0" + "x" * (mine.QUOTE_CAP - 1))

    def test_matching_failed_calls_uses_linear_id_comparisons(self):
        class CallId(str):
            comparisons = 0
            __hash__ = str.__hash__

            def __eq__(self, other):
                CallId.comparisons += 1
                return super().__eq__(other)

        path = os.path.join(self.tmp, "calls.jsonl")
        with open(path, "w", encoding="utf-8"):
            pass
        size = 512
        blocks = []
        for i in range(size):
            blocks.append({"type": "tool_use", "id": CallId(i), "name": "Read"})
            blocks.append({"type": "tool_result", "tool_use_id": CallId(i), "is_error": True, "content": "failed"})
        entry = {"message": {"content": blocks}}
        with mock.patch.object(mine, "_entries", return_value=[(entry, "")]), mock.patch.object(mine, "_routine", return_value=None):
            start = time.process_time()
            finding, = mine.mine_transcript(path)["findings"]
            if os.environ.get("FM_RUN_PROGRESS"):
                print(f"Retry lookup {size} calls, {CallId.comparisons} ID comparisons, {time.process_time() - start:.6f}s CPU")
        self.assertEqual(finding["count"], size)
        self.assertLessEqual(CallId.comparisons, 3 * size)


class DigestCountsByKind(Mined):
    def test_the_digest_says_how_many_sessions_were_mined_and_what_each_kind_filed(self):
        results = [self.mined(p, s) for p, s in (("sampo", SAMPO_SID), ("parlor", PARLOR_SID),
                                                  ("jarvis", JARVIS_SID))]
        d = mine.digest(results)
        self.assertEqual(d["sessions"], 3)
        self.assertEqual(d["by_kind"], {"guard": 1, "retry": 1, "steer": 1, "card": 1, "stuck": 1})


class FilingDedupes(Mined):
    """Filing: each finding becomes one discovered task, and a second mine of the same session files nothing new."""

    def setUp(self):
        super().setUp()
        from sampo import core as c
        self.p = c.init_project(os.path.join(self.tmp, "mined"))

    def test_mining_a_session_files_each_finding_once_and_a_second_mine_joins_them(self):
        r = mine.mine_session(self.p, transcript("parlor", PARLOR_SID))
        self.assertEqual(r["filed"], {"filed": 2})
        again = mine.mine_session(self.p, transcript("parlor", PARLOR_SID))
        self.assertEqual(again["filed"], {"joined": 2}, "the same keys are already open: joined, not filed twice")

    def test_the_sweep_mines_only_sessions_it_has_not_mined_and_reports_the_counts(self):
        base = os.path.join(self.tmp, "projects")
        for project, sid in (("sampo", SAMPO_SID), ("parlor", PARLOR_SID), ("jarvis", JARVIS_SID)):
            folder = os.path.join(base, project)
            os.makedirs(folder, exist_ok=True)
            with open(transcript(project, sid), encoding="utf-8") as src, \
                    open(os.path.join(folder, sid + ".jsonl"), "w", encoding="utf-8") as dst:
                dst.write(src.read())
        first = mine.sweep(self.p, base=base)
        self.assertEqual(first["sessions"], 3)
        self.assertEqual(first["by_kind"], {"guard": 1, "retry": 1, "steer": 1, "card": 1, "stuck": 1})
        self.assertEqual(first["filed"], {"filed": 5})
        second = mine.sweep(self.p, base=base)
        self.assertEqual((second["sessions"], second["filed"]), (0, {}), "a mined session is not read twice")


class ReadsTheCopiedJsonlOnly(Mined):
    def test_a_transcript_that_is_not_jsonl_is_skipped_and_counted_not_crashed_on(self):
        bad = os.path.join(self.tmp, "broken.jsonl")
        with open(bad, "w", encoding="utf-8") as f:
            f.write('{"type": broken\n')
            f.write(json.dumps({"type": "user", "timestamp": "2026-12-09T00:00:00Z", "sessionId": "x",
                                "message": {"role": "user", "content": "hello"}}) + "\n")
        r = mine.mine_transcript(bad)
        self.assertEqual(r["findings"], [])
        self.assertEqual(r["skipped_lines"], 1)


class AutomaticMining(SampoTestCase):
    def setUp(self):
        super().setUp()
        from sampo import core as c
        self.p = c.init_project(os.path.join(self.tmp, "auto"))
        self.base = os.path.join(self.tmp, "projects")
        self.ledger = os.path.join(self.p.dir, mine.LEDGER)
        config = mock.patch.dict(os.environ, {"CLAUDE_CONFIG_DIR": self.tmp})
        config.start()
        self.addCleanup(config.stop)

    def session(self, sid, age=0, project="[one]"):
        folder = os.path.join(self.base, project)
        os.makedirs(folder, exist_ok=True)
        path = os.path.join(folder, sid + ".jsonl")
        entry = {"type": "user", "timestamp": "2026-12-09T12:34:56Z",
                 "message": {"role": "user", "content": "Always check " + sid + " " + "x" * 600}}
        with open(path, "w", encoding="utf-8") as f:
            f.write(json.dumps(entry) + "\n")
        when = time.time() - age
        os.utime(path, (when, when))
        return path

    def rows(self):
        with open(self.ledger, encoding="utf-8") as f:
            return [json.loads(line) for line in f]

    def test_end_and_catch_up_record_evidence_only_in_the_ended_project(self):
        from sampo import core as c, eco
        ended = self.session("ended")
        self.session("quiet", 3600)
        self.session("fresh", 60)
        self.session("old", 90000)
        self.session("elsewhere", 3600, project="o")  # would match [one] as a glob
        with mock.patch.object(eco, "capture_once", wraps=eco.capture_once) as capture:
            caught = mine.run(self.p, ended)
            again = mine.run(self.p, ended)
        self.assertEqual(caught, {"sessions": 1, "findings": 1, "by_kind": {"steer": 1}, "filed": {}})
        self.assertEqual(again["sessions"], 0)
        capture.assert_not_called()
        self.assertEqual(c.load_briefs(self.p), [])
        rows = self.rows()
        self.assertEqual([r["session"] for r in rows], ["ended", "quiet"])
        for row in rows:
            self.assertEqual((row["kinds"], row["filed"], row["joined"]), ({"steer": 1}, 0, 0))
            finding, = row["findings"]
            self.assertEqual((finding["kind"], finding["sources"], finding["count"]), ("steer", ["main"], 1))
            self.assertTrue(finding["key"].startswith("steer:"))
            self.assertEqual(finding["ts"], "2026-12-09T12:34:56Z")
            self.assertNotIn("quote", finding)

    def test_an_observation_keeps_evidence_without_copying_private_text_into_the_ledger(self):
        path = self.session("private")
        private = "private detail"
        with open(path, "w", encoding="utf-8") as f:
            f.write(json.dumps({"type": "user", "message": {"content": "Always check " + private}}) + "\n")
        mine.run(self.p, path)
        self.assertIn(private, mine.mine_transcript(path)["findings"][0]["quote"])
        row, = self.rows()
        self.assertNotIn(private, json.dumps(row))
        self.assertNotIn("quote", row["findings"][0])

    def test_quiet_siblings_do_not_follow_links_or_mistake_a_directory_for_a_session(self):
        ended = self.session("ended")
        other = self.session("elsewhere", 3600, project="other")
        os.symlink(other, os.path.join(os.path.dirname(ended), "linked.jsonl"))
        folder = os.path.join(os.path.dirname(ended), "folder.jsonl")
        os.mkdir(folder)
        ago = time.time() - 3600
        os.utime(folder, (ago, ago))
        mine.run(self.p, ended)
        self.assertEqual([r["session"] for r in self.rows()], ["ended"])

    def test_manual_sweep_can_file_recorded_sessions_and_skips_legacy_filings(self):
        self.session("legacy", 3600)
        with open(self.ledger, "w", encoding="utf-8") as f:
            f.write(json.dumps({"session": "legacy", "filed": 1}) + "\n")
        ended = self.session("ended")
        self.session("quiet", 3600)
        mine.run(self.p, ended)
        self.assertEqual(mine.mined_sessions(self.p), {"legacy", "ended", "quiet"})
        first = mine.sweep(self.p, base=self.base)
        self.assertEqual((first["sessions"], first["filed"]), (2, {"filed": 2}))
        self.assertEqual(mine.sweep(self.p, base=self.base)["sessions"], 0)
        self.assertEqual(mine.mine_session(self.p, ended)["filed"], {"joined": 1})

    def test_two_workers_that_read_the_same_session_record_it_once(self):
        ended = self.session("ended")
        read = mine.mine_transcript

        def finish_other_worker(path):
            result = read(path)
            with mock.patch.object(mine, "mine_transcript", read):
                mine.run(self.p, ended)
            return result

        with mock.patch.object(mine, "mine_transcript", side_effect=finish_other_worker):
            mine.run(self.p, ended)
        self.assertEqual([r["session"] for r in self.rows()], ["ended"])


class DetachedMiner(SampoTestCase):  # T-11388: session_end starts the miner detached, and the sweep skips a live session
    def setUp(self):
        super().setUp()
        from sampo import core as c
        self.p = c.init_project(os.path.join(self.tmp, "detached"))

    def test_start_launches_one_detached_miner_for_the_ended_transcript(self):
        for name in ("SAMPO_MINE", "FOREMAN_MINE"):  # T-11138: in a hook the first is already the second (core.mirror_env)
            env = dict({k: v for k, v in os.environ.items() if k != "FOREMAN_NO_BACKGROUND"}, **{name: "on"})
            with mock.patch.dict(os.environ, env, clear=True), mock.patch.object(mine.subprocess, "Popen") as popen:
                mine.start(self.p, transcript("sampo", SAMPO_SID))
            self.assertEqual(popen.call_count, 1, name)
        self.assertTrue(popen.call_args.kwargs["start_new_session"], "the hook does not wait for the miner")
        self.assertEqual(popen.call_args.args[0][-1], transcript("sampo", SAMPO_SID))

    def test_the_switch_works_under_the_name_a_hook_reads_it_by(self):  # T-14089: importing the core renames SAMPO_MINE to FOREMAN_MINE
        env = dict({k: v for k, v in os.environ.items() if k not in ("FOREMAN_NO_BACKGROUND", "SAMPO_MINE")}, FOREMAN_MINE="on")
        with mock.patch.dict(os.environ, env, clear=True), mock.patch.object(mine.subprocess, "Popen") as popen:
            mine.start(self.p, transcript("sampo", SAMPO_SID))
        popen.assert_called_once()

    def test_nothing_starts_at_a_session_end_unless_the_miner_is_switched_on(self):  # nothing starts by itself unless switched on
        env = {k: v for k, v in os.environ.items() if k not in ("FOREMAN_NO_BACKGROUND", "SAMPO_MINE", "FOREMAN_MINE")}
        with mock.patch.dict(os.environ, env, clear=True), mock.patch.object(mine.subprocess, "Popen") as popen:
            self.assertIsNone(mine.start(self.p, transcript("sampo", SAMPO_SID)))
        popen.assert_not_called()

    def test_the_detached_miner_never_imports_a_module_of_the_users_repository(self):
        # T-11388 review: `python -c` puts the working folder first on sys.path, so a json.py there ran at every session end.
        marker = os.path.join(self.tmp, "shadowed")
        os.makedirs(self.p.root, exist_ok=True)
        with open(os.path.join(self.p.root, "json.py"), "w", encoding="utf-8") as f:
            f.write(f"open({marker!r}, 'w').close()\n")
        env = dict({k: v for k, v in os.environ.items() if k != "FOREMAN_NO_BACKGROUND"}, SAMPO_MINE="on")
        with mock.patch.dict(os.environ, env, clear=True):
            proc = mine.start(self.p, transcript("sampo", SAMPO_SID))
        self.assertIsNotNone(proc)
        proc.wait(timeout=120)
        self.assertFalse(os.path.exists(marker), "a json.py in the user's repository must not be imported")
        self.assertIn(SAMPO_SID, mine.mined_sessions(self.p), "the detached miner still mines the ended session")

    def test_start_starts_nothing_under_no_background_or_without_a_transcript(self):
        with mock.patch.dict(os.environ, {"FOREMAN_NO_BACKGROUND": "1"}), mock.patch.object(mine.subprocess, "Popen") as popen:
            mine.start(self.p, transcript("sampo", SAMPO_SID))
        with mock.patch.object(mine.subprocess, "Popen") as popen2:
            mine.start(self.p, None)
        popen.assert_not_called()
        popen2.assert_not_called()

    def test_a_quiet_sweep_leaves_a_transcript_still_being_written_for_a_later_sweep(self):
        base = os.path.join(self.tmp, "projects")
        folder = os.path.join(base, "sampo")
        os.makedirs(folder)
        path = os.path.join(folder, SAMPO_SID + ".jsonl")
        with open(transcript("sampo", SAMPO_SID), encoding="utf-8") as src, open(path, "w", encoding="utf-8") as dst:
            dst.write(src.read())
        self.assertEqual(mine.sweep(self.p, base=base, quiet=mine.QUIET_S)["sessions"], 0, "still being written")
        os.utime(path, (time.time() - 2 * mine.QUIET_S, time.time() - 2 * mine.QUIET_S))
        self.assertEqual(mine.sweep(self.p, base=base, quiet=mine.QUIET_S)["sessions"], 1, "quiet now: mined")


if __name__ == "__main__":
    unittest.main()
