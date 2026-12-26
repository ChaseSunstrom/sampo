"""T-2995: a green exam Smith run keeps its conversation journal beside its events; `sampo exam models --traces DIR`
exports the kept journals as chat JSONL. Fakes only: a fake fm code writes a journal the way Smith does."""
import json
import os
import tempfile
import unittest
from unittest import mock

from helpers import ForemanTestCase  # noqa: F401  (puts plugin/lib on the path)

from sampo import louhi, models, smithbench, traces

FAKE_FM = """import json, os, sys
d = os.path.join(os.environ["FOREMAN_HOME"], "state", "code") if not %r else os.path.join(os.getcwd(), "code")
os.makedirs(d)
recs = json.loads(%r)
with open(os.path.join(d, "T-0001.jsonl"), "w") as f:
    for r in recs: f.write(json.dumps(r) + "\\n")
for e in json.loads(%r): print(json.dumps(e))
"""
CALL = {"id": "c1", "type": "function", "function": {"name": "read_file", "arguments": '{"path": "a.py"}'}}


def journal(model="gemma", planner=None, worker=None):
    return [{"kind": "start", "task": "T-0001", "request": "fix it", "model": model, "planner": planner,
             "options": {"worker": worker, "escalate": None}, "messages": []},
            {"kind": "msg", "phase": "s1", "msg": {"role": "system", "content": "You are Smith."}},
            {"kind": "msg", "phase": "s1", "msg": {"role": "user", "content": "fix /home/zed/proj/a.py\n    indented"}},
            {"kind": "msg", "phase": "s1", "msg": {"role": "assistant", "content": "", "tool_calls": [CALL]}},
            {"kind": "msg", "phase": "s1", "msg": {"role": "tool", "tool_call_id": "c1", "content": "x = 1"}},
            {"kind": "msg", "phase": "s1", "msg": {"role": "assistant", "content": "done"}},
            {"kind": "end", "status": "done"}]


GREEN = [{"event": "verify", "label": "verify", "criterion": 1, "exit": 0}, {"event": "closed", "text": "ok"}]
RED = [{"event": "verify", "label": "verify", "exit": 1}, {"event": "blocked", "text": "no"}]


class Traces(unittest.TestCase):
    def arm(self, recs, events, model="gemma", planner=None, tmp=None, plant=False, check="suite", suite_ok=True):
        base, work = os.path.join(tmp, "base"), os.path.join(tmp, "work")
        os.makedirs(os.path.join(base, "repo"), exist_ok=True)
        with open(os.path.join(base, "repo", "a.py"), "w") as h:
            h.write("x = 1\n")
        fm = os.path.join(tmp, "fm.py")
        with open(fm, "w") as h:
            h.write(FAKE_FM % (plant, json.dumps(recs), json.dumps(events)))
        log = os.path.join(tmp, "answers", "smith", "s1.events.jsonl")
        os.makedirs(os.path.dirname(log), exist_ok=True)
        key = {"id": "s1", "request": "fix it", "kind": "bug", "lang": "python", "origin": "minted",
               "defects": [{"kind": "bug", "check": {"type": check}}]}
        with mock.patch.object(louhi, "suite", return_value=(suite_ok, "")), \
                mock.patch.object(smithbench, "FM", fm), mock.patch.object(models, "resolve", lambda m: {"name": m}), \
                mock.patch.object(models, "complete", lambda *a, **k: {"text": "{}", "tool_calls": []}):
            louhi._smith_arm(base, key, work, model, None, log, planner)
        return log[:-len(".events.jsonl")] + ".journal.jsonl"

    def test_self_reported_green_needs_independent_proof_and_complete_verification(self):
        close = GREEN[-1]
        first = dict(GREEN[0], criterion=1)
        second = dict(first, criterion=2)
        for verdict, events, check in [
                (False, [first, close], "suite"),
                (True, [first, close], "intact"),
                (True, [dict(first, exit=None), close], "suite"),
                (True, [dict(first, exit=False), close], "suite"),
                (True, [dict(first, exit=1), second, close], "suite"),
                (True, [second, close], "suite"),
                (True, [close, first], "suite")]:
            with self.subTest(events=events, check=check), tempfile.TemporaryDirectory() as tmp, \
                    mock.patch.object(louhi, "passes", return_value=verdict):
                self.assertFalse(os.path.exists(self.arm(journal(), events, tmp=tmp, check=check)))

    def test_a_repaired_criterion_counts_its_last_result(self):
        first = GREEN[0]
        events = [dict(first, exit=1), dict(first, criterion=2), first, GREEN[1]]
        with tempfile.TemporaryDirectory() as tmp:
            self.assertTrue(os.path.isfile(self.arm(journal(), events, tmp=tmp)))

    def test_card_bench_grades_once_and_keeps_the_claim_without_crediting_a_false_close(self):
        from sampo import callcards
        with tempfile.TemporaryDirectory() as tmp:
            os.mkdir(os.path.join(tmp, "repo"))
            fm = os.path.join(tmp, "fm.py")
            key = {"id": "s1", "request": "fix it", "defects": [{"check": {"type": "suite"}}]}
            for grade, events in [(False, GREEN), (True, GREEN), (True, GREEN[-1:])]:
                with open(fm, "w") as f:
                    f.write(FAKE_FM % (False, json.dumps(journal()), json.dumps(events)))
                with self.subTest(grade=grade, events=events), mock.patch.object(smithbench, "FM", fm), \
                        mock.patch.object(models, "resolve", return_value={"name": "fixture"}), \
                        mock.patch.object(models, "complete", return_value={"text": "{}"}) as extra, \
                        mock.patch.object(louhi, "passes", return_value=grade) as check:
                    got = callcards._bench_one(tmp, key, "fixture", "on")
                    self.assertEqual((check.call_count, extra.call_count), (1, 0))
                    self.assertTrue(got["claimed_closed"])
                    self.assertEqual(got["passed"], grade)
                    self.assertEqual(got["closed"], grade and events == GREEN)
                    if not grade:
                        self.assertEqual(got["failure_class"], "false_done")

    def test_green_keeps_stripped_journal_red_keeps_none(self):
        with tempfile.TemporaryDirectory() as t1, tempfile.TemporaryDirectory() as t2:
            j = self.arm(journal(), GREEN, tmp=t1)
            self.assertTrue(os.path.isfile(j))
            with open(j) as f:
                text = f.read()
            self.assertNotIn("/home/zed", text)
            self.assertIn("    indented", text, "code keeps its indentation")
            meta = json.loads(text.splitlines()[0])["meta"]
            self.assertEqual((meta["origin"], meta["proof"]), ("minted", "independent-v1"))
            self.assertFalse(os.path.exists(self.arm(journal(), RED, tmp=t2, suite_ok=False)))

    def test_a_run_the_grader_calls_fixed_keeps_its_journal_without_a_close(self):  # live: 27B fixed 1 of 4, no close
        with tempfile.TemporaryDirectory() as t1, tempfile.TemporaryDirectory() as t2:
            timeout = [{"event": "timeout", "text": "used all 40 turns"}]
            with mock.patch.object(louhi, "passes", lambda base, key, d, target: True):
                self.assertTrue(os.path.isfile(self.arm(journal(), timeout, tmp=t1)))
            with mock.patch.object(louhi, "passes", lambda base, key, d, target: False):
                self.assertFalse(os.path.exists(self.arm(journal(), timeout, tmp=t2)))

    def test_only_proof_keeps_a_run(self):  # T-2995 review: a close with no verify, or a guard-only pass, proves nothing
        timeout = [{"event": "timeout", "text": "used all 40 turns"}]
        with tempfile.TemporaryDirectory() as t1, tempfile.TemporaryDirectory() as t2, \
                tempfile.TemporaryDirectory() as t3:
            with mock.patch.object(louhi, "passes", lambda base, key, d, target: False):
                self.assertFalse(os.path.exists(self.arm(journal(), [{"event": "closed", "text": "ok"}], tmp=t1)))
            with mock.patch.object(louhi, "passes", lambda base, key, d, target: True):
                self.assertFalse(os.path.exists(self.arm(journal(), timeout, tmp=t2, check="intact")))
                with open(self.arm(journal(), timeout, tmp=t3)) as f:
                    self.assertEqual(json.loads(f.readline())["meta"]["outcome"], "fixed")

    def test_a_journal_planted_in_the_repo_is_never_kept(self):  # T-2995 review: the model can write its repo
        with tempfile.TemporaryDirectory() as t:
            self.assertFalse(os.path.exists(self.arm(journal(), GREEN, tmp=t, plant=True)))

    def test_names_secrets_and_home_go_code_paths_stay_calls_stay_whole(self):  # T-2995 review
        big = json.dumps({"path": "a.py", "content": "x" * (traces.STR_CAP + 500)})
        call = {"id": "c2", "type": "function", "function": {"name": "write_file", "arguments": big}}
        text = ("zedx ran /home/zedx/p/a.py; key sk-ant-api03-" + "a" * 40 + "; app.get('/api/users'); "
                "#!/usr/bin/env python3")
        recs = journal()[:-2] + [{"kind": "msg", "phase": "s1", "msg": {"role": "user", "content": text}},
                                 {"kind": "msg", "phase": "s1", "msg": {"role": "assistant", "content": "y" * (traces.STR_CAP + 9),
                                                                     "tool_calls": [call]}}, journal()[-1]]
        with tempfile.TemporaryDirectory() as t, mock.patch.object(traces, "_user", return_value="zedx"):
            with open(self.arm(recs, GREEN, tmp=t)) as f:
                rows = [json.loads(x) for x in f]
        body = json.dumps(rows)
        for gone in ("zedx", "a" * 40):
            self.assertNotIn(gone, body)
        for kept in ("/api/users", "#!/usr/bin/env python3", "~/p/a.py", "<user> ran"):
            self.assertIn(kept, body)
        last = rows[-1]["msg"]
        self.assertEqual(len(last["content"]), traces.STR_CAP)
        self.assertEqual(json.loads(last["tool_calls"][0]["function"]["arguments"])["path"], "a.py")

    def test_a_claude_slot_keeps_nothing(self):
        for kw in ({"model": "claude-sonnet-5-5"}, {"planner": "my-opus"}):
            with tempfile.TemporaryDirectory() as t:
                self.assertFalse(os.path.exists(self.arm(journal(planner=kw.get("planner")), GREEN, tmp=t, **kw)))
        with tempfile.TemporaryDirectory() as t:
            self.assertFalse(os.path.exists(self.arm(journal(worker="claude"), GREEN, tmp=t)))

    def test_the_size_cap_bounds_a_journal(self):
        recs = journal() + [{"kind": "msg", "phase": "s1", "msg": {"role": "user", "content": "y" * 5000}}] * 400
        with tempfile.TemporaryDirectory() as t:
            j = self.arm(recs, GREEN, tmp=t)
            self.assertLessEqual(os.path.getsize(j), traces.CAP + 2)
            with open(j) as f:
                self.assertEqual(json.loads(f.readlines()[-1])["msg"]["role"], "assistant", "never ends mid-call")

    def export(self, files):
        with tempfile.TemporaryDirectory() as t:
            ans = os.path.join(t, "answers", "smith")
            os.makedirs(ans)
            for n, lines in files.items():
                with open(os.path.join(ans, n), "w") as f:
                    f.write("".join(json.dumps(x) + "\n" for x in lines))
            res = traces.export(ans, os.path.join(t, "out"))
            with open(res["file"]) as f:
                return {**res, "rows": [json.loads(x) for x in f]}

    def kept(self, model="gemma", planner=None, worker=None):
        meta = {"meta": {"scenario": "s1", "language": "python", "kind": "bug", "origin": "seeded", "model": model,
                         "planner": planner, "worker": worker, "outcome": "green", "proof": "independent-v1"}}
        return [meta] + [r for r in journal(model) if r["kind"] == "msg"]

    def test_export_chat_shape_provenance_and_dedupe(self):
        res = self.export({"s1.journal.jsonl": self.kept(), "s2.journal.jsonl": self.kept()})
        self.assertEqual((res["conversations"], res["dupes"], res["refused"]), (1, 1, 0))
        row = res["rows"][0]
        self.assertEqual([m["role"] for m in row["messages"]], ["system", "user", "assistant", "tool", "assistant"])
        self.assertEqual(row["messages"][2]["tool_calls"][0]["id"], "c1")
        self.assertEqual(row["provenance"], {"scenario": "s1", "language": "python", "kind": "bug", "origin": "seeded",
                                             "model": "gemma", "outcome": "green",
                                             "proof": "independent-v1"})

    def test_export_counts_old_and_inconsistent_journals_without_selecting_them(self):
        old, broken = self.kept(), self.kept()
        old[0]["meta"].pop("proof")
        broken[0]["meta"]["outcome"] = "failed"
        res = self.export({"old.journal.jsonl": old, "broken.journal.jsonl": broken,
                           "confirmed.journal.jsonl": self.kept()})
        self.assertEqual((res["conversations"], res["dupes"], res.get("unverified")), (1, 0, 2))

    def test_export_refuses_a_journal_with_no_model_in_its_meta(self):  # T-2995 review: fail closed
        res = self.export({"s1.journal.jsonl": [r for r in self.kept() if "meta" not in r]})
        self.assertEqual((res["conversations"], res["refused"]), (0, 1))

    def test_export_refuses_a_claude_slot(self):
        res = self.export({"s1.journal.jsonl": self.kept(model="claude-haiku-4-5"),
                           "s2.journal.jsonl": self.kept(planner="sonnet-x")})
        self.assertEqual((res["conversations"], res["refused"]), (0, 2))


class TracesShortest(unittest.TestCase):
    """T-3008: the concise-reasoning set: only runs of the --reason state arm, per scenario the one green run that
    spent the fewest tokens (ties: fewer messages); and the base against tuned comparison."""

    def run_dir(self, t, name, reason, files, thinking="off"):
        """files: {scenario: (tokens, extra messages, outcome)}; one answers dir with its reason and thinking stamps."""
        d = os.path.join(t, name, "answers", "smith")
        os.makedirs(d)
        for fname, text in (("reason", reason), ("thinking", thinking)):
            if text is not None:
                with open(os.path.join(d, fname), "w") as f:
                    f.write(text)
        for sid, (tokens, extra, outcome) in files.items():
            meta = {"meta": {"scenario": sid, "language": "python", "kind": "bug", "origin": "seeded", "model": "gemma",
                             "planner": None, "worker": None, "outcome": outcome, "proof": "independent-v1"}}
            msgs = [r for r in journal("gemma") if r["kind"] == "msg"]
            msgs += [{"kind": "msg", "phase": "s1", "msg": {"role": "user", "content": f"{name} more {i}"}} for i in range(extra)]
            with open(os.path.join(d, sid + traces.SUFFIX), "w") as f:
                f.write("".join(json.dumps(x) + "\n" for x in [meta, *msgs]))
            if tokens is not None:
                with open(os.path.join(d, sid + ".json"), "w") as f:
                    json.dump({"tokens": tokens}, f)
        return d

    def export(self, t, dirs, **kw):
        res = traces.export(dirs, os.path.join(t, "out"), **kw)
        with open(res["file"]) as f:
            return {**res, "rows": [json.loads(x) for x in f]}

    def test_shortest_keeps_the_fewest_tokens_green_run_of_a_scenario(self):
        with tempfile.TemporaryDirectory() as t:
            long_ = self.run_dir(t, "r1", "state", {"s1": (900, 0, "green"), "s2": (400, 0, "green")})
            short = self.run_dir(t, "r2", "state", {"s1": (300, 2, "green")})
            res = self.export(t, [long_, short], reason="state", shortest=True)
        by = {r["provenance"]["scenario"]: r for r in res["rows"]}
        self.assertEqual(sorted(by), ["s1", "s2"])
        self.assertEqual(by["s1"]["provenance"]["tokens"], 300)
        self.assertIn("r2 more 1", json.dumps(by["s1"]["messages"]))
        self.assertEqual(res["conversations"], 2)

    def test_a_tie_in_tokens_goes_to_the_run_with_fewer_messages(self):
        with tempfile.TemporaryDirectory() as t:
            a = self.run_dir(t, "ra", "state", {"s1": (300, 5, "green")})
            b = self.run_dir(t, "rb", "state", {"s1": (300, 1, "green")})
            res = self.export(t, [a, b], reason="state", shortest=True)
        self.assertEqual(len(res["rows"]), 1)
        self.assertIn("rb more 0", json.dumps(res["rows"][0]["messages"]))

    def test_only_the_state_arm_is_kept_a_native_or_unstamped_run_is_skipped(self):
        with tempfile.TemporaryDirectory() as t:
            nat = self.run_dir(t, "n", "native", {"s1": (10, 0, "green")}, thinking="native")
            bare = self.run_dir(t, "b", None, {"s1": (5, 0, "green")})
            st = self.run_dir(t, "s", "state", {"s1": (700, 0, "green")})
            res = self.export(t, [nat, bare, st], reason="state", shortest=True)
            self.assertEqual([r["provenance"]["tokens"] for r in res["rows"]], [700])
            only = self.export(t, [nat, bare], reason="state")
            self.assertEqual(only["conversations"], 0)

    def test_provenance_holds_reason_tokens_and_thinking(self):
        with tempfile.TemporaryDirectory() as t:
            d = self.run_dir(t, "r", "state", {"s1": (321, 0, "green")}, thinking="state")
            row = self.export(t, [d], reason="state", shortest=True)["rows"][0]
        prov = row["provenance"]
        self.assertEqual((prov["reason"], prov["tokens"], prov["thinking"]), ("state", 321, "state"))
        self.assertEqual(prov["model"], "gemma")

    def test_shortest_needs_green_and_a_measured_token_count(self):
        with tempfile.TemporaryDirectory() as t:
            fixed = self.run_dir(t, "f", "state", {"s1": (10, 0, "fixed")})
            blind = self.run_dir(t, "u", "state", {"s2": (None, 0, "green")})
            ok = self.run_dir(t, "g", "state", {"s3": (50, 0, "green")})
            res = self.export(t, [fixed, blind, ok], reason="state", shortest=True)
        self.assertEqual([r["provenance"]["scenario"] for r in res["rows"]], ["s3"])

    def test_a_tokens_event_in_the_events_log_counts_when_the_answer_has_none(self):
        with tempfile.TemporaryDirectory() as t:
            d = self.run_dir(t, "e", "state", {"s1": (None, 0, "green")})
            with open(os.path.join(d, "s1.events.jsonl"), "w") as f:
                f.write(json.dumps({"event": "tokens", "total_in": 100, "total_out": 23}) + "\n")
            res = self.export(t, [d], reason="state", shortest=True)
        self.assertEqual(res["rows"][0]["provenance"]["tokens"], 123)

    def test_the_claude_refusal_still_holds_with_the_selectors(self):
        with tempfile.TemporaryDirectory() as t:
            d = self.run_dir(t, "c", "state", {"s1": (10, 0, "green")})
            p = os.path.join(d, "s1" + traces.SUFFIX)
            with open(p) as f:
                text = f.read().replace('"model": "gemma"', '"model": "claude-haiku-4-5"')
            with open(p, "w") as f:
                f.write(text)
            res = self.export(t, [d], reason="state", shortest=True)
        self.assertEqual((res["conversations"], res["refused"]), (0, 1))

    def test_no_selector_leaves_the_export_as_it_was(self):
        with tempfile.TemporaryDirectory() as t:
            d = self.run_dir(t, "x", None, {"s1": (10, 0, "green")})
            res = self.export(t, [d])
        self.assertNotIn("tokens", res["rows"][0]["provenance"])
        self.assertEqual(res["conversations"], 1)

    def arm(self, ids, closed, tokens):
        return {"ids": ids, "closed": closed, "tokens": tokens}

    def test_compare_arms_gives_each_arm_fix_rate_and_tokens_per_fix(self):
        ids = ["h1", "h2", "h3", "h4"]
        res = traces.compare_arms({"base-native": self.arm(ids, ["h1"], 4000), "base-off": self.arm(ids, [], 900),
                                   "tuned-native": self.arm(ids, ["h1", "h2", "h3"], 1500),
                                   "tuned-off": self.arm(list(reversed(ids)), ["h1", "h2"], 600)})
        self.assertEqual(res["scenarios"], 4)
        a = res["arms"]
        self.assertEqual((a["base-native"]["fix_rate"], a["base-native"]["tokens_per_fix"]), (0.25, 4000))
        self.assertEqual((a["base-off"]["fix_rate"], a["base-off"]["tokens_per_fix"]), (0.0, None))
        self.assertEqual((a["tuned-native"]["fix_rate"], a["tuned-native"]["tokens_per_fix"]), (0.75, 500))
        self.assertEqual((a["tuned-off"]["fix_rate"], a["tuned-off"]["tokens_per_fix"]), (0.5, 300))

    def test_compare_arms_refuses_arms_whose_scenario_ids_differ(self):
        with self.assertRaises(ValueError) as e:
            traces.compare_arms({"base-off": self.arm(["h1", "h2"], ["h1"], 10), "tuned-off": self.arm(["h1", "h3"], ["h1"], 10)})
        self.assertIn("tuned-off", str(e.exception))
        with self.assertRaises(ValueError):
            traces.compare_arms({})

    def test_compare_arms_ignores_a_closed_id_outside_the_ids(self):
        res = traces.compare_arms({"a": self.arm(["h1", "h2"], ["h1", "zz"], 10)})
        self.assertEqual(res["arms"]["a"]["closed"], 1)

    def line(self, model, arm, closed, tokens, ids=("h1", "h2"), run="r1", split="holdout", agent="smith"):
        return {"run": run, "agent": agent, "model": model, "thinking": arm, "split": split, "scenarios": len(ids),
                "answered": {"holdout": list(ids)}, "closed": {"train": [], "holdout": list(closed)}, "tokens": tokens}

    def test_compare_lines_picks_each_models_newest_holdout_line_per_thinking_arm(self):
        lines = [self.line("base", "off", [], 50), self.line("base", "off", ["h1"], 80), self.line("base", "native", ["h1"], 700),
                 self.line("tuned", "off", ["h1", "h2"], 120), self.line("tuned", "native", ["h1", "h2"], 500),
                 self.line("other", "off", [], 1, run="r0")]
        res = louhi.compare_lines(lines, "base", "tuned")
        self.assertEqual(res["run"], "r1")
        self.assertEqual(sorted(res["arms"]), ["base native", "base off", "tuned native", "tuned off"])
        self.assertEqual(res["arms"]["base off"]["fix_rate"], 0.5)
        self.assertEqual(res["arms"]["tuned off"]["tokens_per_fix"], 60)

    def test_compare_lines_refuses_a_line_that_is_not_held_out_only_and_differing_ids(self):
        with self.assertRaises(ValueError):
            louhi.compare_lines([self.line("base", "off", [], 1, split="all"), self.line("tuned", "off", [], 1)], "base", "tuned")
        with self.assertRaises(ValueError):
            louhi.compare_lines([self.line("base", "off", [], 1), self.line("tuned", "off", [], 1, ids=("h1", "h9"))],
                                "base", "tuned")
        with self.assertRaises(ValueError):  # one model against itself compares nothing
            louhi.compare_lines([self.line("base", "off", [], 1)], "base", "base")
        with self.assertRaises(ValueError):  # a Claude model is never an arm
            louhi.compare_lines([self.line("claude-haiku-4-5", "off", [], 1), self.line("tuned", "off", [], 1)],
                                "claude-haiku-4-5", "tuned")


class TracesExport(ForemanTestCase):
    def test_a_sensitive_project_exports_no_traces(self):  # T-2995 review
        self.fm("init")
        self.fm("sensitive", "on")
        r = self.fm("exam", "models", "--traces", os.path.join(self.tmp, "out"), check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("sensitive", r.stderr)
        self.assertFalse(os.path.exists(os.path.join(self.tmp, "out", "traces.jsonl")))


if __name__ == "__main__":
    unittest.main()
