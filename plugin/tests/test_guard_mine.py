"""T-1187: fm guard mine lists real guard refusals from this project's Claude Code transcripts, each with its full
command, today's verdict and what the session did next."""
import json
import os
import re
import unittest

from helpers import ForemanTestCase

# as a real transcript holds it (T-1187 review: the fixture lacked the hook-error prefix, so real refusals were missed)
REFUSAL = ("PreToolUse:Bash hook error: Foreman guard: blocked state-direct: {p} is Foreman state. Change it through "
           "fm (fm task …, fm capture, fm checkpoint).")


class GuardMine(ForemanTestCase):
    def seed(self, name, calls, at=None, junk=False, same_msg=False):
        """calls: (command, result text, is_error) in order; one transcript file in the folder Claude Code names after
        the session's cwd (`at`, default the repo root); same_msg: all calls come from one assistant message."""
        cfg = os.path.join(self.tmp, "cfg")
        at = at or self.repo
        folder = os.path.join(cfg, "projects", re.sub(r"[^A-Za-z0-9]", "-", os.path.realpath(at)))
        os.makedirs(folder, exist_ok=True)
        with open(os.path.join(folder, name + ".jsonl"), "w") as f:
            if junk:
                f.write('{"is_error": broken "Bash"\n')
            for i, (cmd, result, err) in enumerate(calls):
                f.write(json.dumps({"type": "assistant", "cwd": at, "message": {
                    "id": "m0" if same_msg else f"m{i}", "content": [
                    {"type": "tool_use", "id": f"t{i}", "name": "Bash", "input": {"command": cmd}}]}}) + "\n")
                f.write(json.dumps({"type": "user", "message": {"content": [
                    {"type": "tool_result", "tool_use_id": f"t{i}", "content": result, "is_error": err}]}}) + "\n")
        return {"CLAUDE_CONFIG_DIR": cfg}

    def read_mine(self, env, limit=500):
        from unittest import mock
        from sampo import claude, replay

        def verdicts(pairs):
            return {replay._key(cmd, cwd): "fixture" for cmd, cwd in pairs}

        with mock.patch.object(claude, "config_dir", return_value=env["CLAUDE_CONFIG_DIR"]), \
                mock.patch.object(replay, "MINE_CAP", limit), mock.patch.object(replay, "verdicts", side_effect=verdicts) as check:
            rows = replay.mine(root=self.repo)
        return rows, list(check.call_args.args[0])

    def transcript(self, env, name):
        from pathlib import Path
        return next(Path(env["CLAUDE_CONFIG_DIR"], "projects").glob("*/" + name + ".jsonl"))

    def test_replayed_tool_rows_count_once_and_actual_retries_keep_their_own_labels(self):
        call = ("echo sample", REFUSAL.format(p="/fixture"), True)
        env = self.seed("sample", [call, call])
        path = self.transcript(env, "sample")
        lines = path.read_text().splitlines(True)
        path.write_text("".join(lines[:2] * 2 + lines[2:]))
        rows, checks = self.read_mine(env)
        self.assertEqual([r["label"] for r in rows], ["retried-unchanged", "abandoned"])
        self.assertEqual(checks, [("echo sample", self.repo)])
        self.assertTrue(all(r["today"] == "fixture" for r in rows))

    def test_copied_messages_do_not_hide_a_distinct_session_with_the_same_command(self):
        call = ("echo sample", REFUSAL.format(p="/fixture"), True)
        env = self.seed("sample", [call])
        first = self.transcript(env, "sample")
        original = "".join(json.dumps({**json.loads(line), "sessionId": "one"}) + "\n"
                           for line in first.read_text().splitlines())
        first.write_text(original)
        first.with_name("copy.jsonl").write_text(original)
        first.with_name("other.jsonl").write_text(original.replace('"one"', '"two"'))
        rows, checks = self.read_mine(env)
        self.assertEqual(len(rows), 2)
        self.assertEqual(len(checks), 1)

    def test_old_or_repeated_results_do_not_spend_the_current_window_limit(self):
        msg = REFUSAL.format(p="/fixture")
        env = self.seed("dated", [("echo old", msg, True), ("echo first", msg, True), ("echo second", msg, True)])
        path = self.transcript(env, "dated")
        lines = path.read_text().splitlines(True)
        lines[0] = json.dumps({**json.loads(lines[0]), "timestamp": "2001-01-01T01:00:00Z"}) + "\n"
        path.write_text("".join(lines[:4] + lines[3:]))
        rows, _ = self.read_mine(env, limit=2)
        self.assertEqual([r["command"] for r in rows], ["echo first", "echo second"])

    def test_repeating_a_call_73_times_is_counted_but_only_checked_once(self):
        call = ("echo sample", REFUSAL.format(p="/fixture"), True)
        env = self.seed("many", [call] * 73)
        path = self.transcript(env, "many")
        text = path.read_text()
        path.write_text(text + text)
        rows, checks = self.read_mine(env)
        self.assertEqual(len(rows), 73)
        self.assertEqual(sum(r["label"] == "retried-unchanged" for r in rows), 72)
        self.assertEqual(len(checks), 1)

    def test_diagnostic_rows_redact_display_fields_before_clipping_and_check_the_original(self):
        command = "echo report-contact@sample.invalid"
        msg = REFUSAL.format(p="/fixture").ljust(590) + "long-contact@sample.invalid"
        env = self.seed("session-contact@sample.invalid", [(command, msg, True)])
        rows, checks = self.read_mine(env)
        self.assertEqual(checks, [(command, self.repo)])
        self.assertEqual(len(rows), 1)
        self.assertLessEqual(len(rows[0]["message"]), 600)
        for private in ("report-contact", "long-contact", "session-contact", "_raw"):
            self.assertNotIn(private, json.dumps(rows))

    def test_a_command_is_judged_once_and_what_the_time_does_not_allow_waits_for_the_next_run(self):  # T-12932
        from unittest import mock
        from sampo import replay
        path, cmds = os.path.join(self.tmp, "guard-mine.json"), [("make a", self.repo), ("make secret-b", self.repo)]
        keys = [replay._key(*x) for x in cmds]

        def verdicts(pairs):
            return {replay._key(*x): "error: ValueError" if "secret" in x[0] else "allow" for x in pairs}

        with mock.patch.object(replay, "verdicts", side_effect=verdicts) as check:
            self.assertEqual(replay.judge_within(0, path)(cmds), {}, "no time: nothing judged, nothing invented")
            self.assertFalse(os.path.exists(path))
            self.assertEqual(replay.judge_within(60, path)(cmds), {keys[0]: "allow", keys[1]: "error: ValueError"})
            self.assertEqual(check.call_count, 2)
            self.assertEqual(replay.judge_within(0, path)(cmds), {keys[0]: "allow"}, "the verdict is kept, the error is not")
            with open(path) as f:
                self.assertNotIn("make", f.read())
            with mock.patch.object(replay, "_code_stamp", return_value="another guard"):
                self.assertEqual(replay.judge_within(0, path)(cmds), {}, "a changed guard judges anew")

    def test_the_report_counts_the_refusals_it_had_no_time_to_judge(self):  # T-12932
        from types import SimpleNamespace
        from unittest import mock
        from sampo import claude, replay
        env = self.seed("retry", [("rm x", REFUSAL.format(p="x"), True)])
        said = []
        with mock.patch.object(claude, "config_dir", return_value=env["CLAUDE_CONFIG_DIR"]), \
                mock.patch.object(replay, "MINE_JUDGE_S", 0), mock.patch.object(replay.c, "state_dir", return_value=self.tmp), \
                mock.patch.object(os, "getcwd", return_value=self.repo):
            replay.cmd_mine(SimpleNamespace(days=1), SimpleNamespace(out=lambda a, doc, text: said.append((doc, text))))
        doc, text = said[0]
        self.assertEqual((doc["unjudged"], doc["refusals"][0]["today"]), (1, replay.UNJUDGED))
        self.assertIn("1 not judged by today's guard yet", text)

    def test_each_refusal_is_labelled_from_what_the_session_did_next(self):
        bad = f"echo x > {self.home}/state/a.json"
        msg = REFUSAL.format(p=f"{self.home}/state/a.json")
        env = self.seed("retry", [(bad, msg, True), (bad, msg, True)])
        self.seed("rewrite", [("rm -f " + self.home + "/state/b.json", msg, True), ("fm task list", "ok", False)])
        self.seed("abandon", [("echo c > " + self.home + "/state/c.json", msg, True)])
        # outputs that merely quote the refusal: a cat of a file, and an error that doesn't open with the prefix
        self.seed("quote", [("cat notes.txt", "see: " + msg, False), ("cat gone.txt", "cat: gone.txt: " + msg, True),
                            ("cat ok.txt", msg, False)])
        out = json.loads(self.fm("guard", "mine", "--json", env=env).stdout)
        got = {r["command"]: r for r in out["refusals"]}
        self.assertEqual(len(out["refusals"]), 4, out)  # the retry's two are both listed
        self.assertEqual([r["label"] for r in out["refusals"] if r["command"] == bad], ["retried-unchanged", "abandoned"])
        self.assertEqual(got["rm -f " + self.home + "/state/b.json"]["label"], "rewritten-not-refused")
        c = got["echo c > " + self.home + "/state/c.json"]
        self.assertEqual(c["label"], "abandoned")
        self.assertEqual(c["rule"].split(":")[0], "state-direct")
        self.assertEqual(c["today"], "state-direct")  # the guard still blocks it, no grants
        self.assertNotIn("cat notes.txt", got)
        self.assertEqual(out["rules"]["state-direct"], 4)

    def test_subdirectory_and_worktree_sessions_and_other_projects(self):
        msg = REFUSAL.format(p="/x")
        sub = os.path.join(self.repo, "sub")
        wt = os.path.join(self.repo, ".claude", "worktrees", "agent-1")
        for d in (sub, wt):
            os.makedirs(d)
        env = self.seed("a", [("echo sub", msg, True)], at=sub, junk=True)
        self.seed("b", [("echo wt", msg, True)], at=wt)
        self.seed("c", [("echo other", msg, True)], at=self.repo + "-other")  # a sibling project shares the prefix
        got = {r["command"] for r in json.loads(self.fm("guard", "mine", "--json", env=env).stdout)["refusals"]}
        self.assertEqual(got, {"echo sub", "echo wt"})

    def test_from_a_linked_worktree_it_reads_the_main_checkouts_sessions(self):
        # T-1203: a builder runs it in its own worktree, whose transcript folder is empty; the sessions are the main's
        import subprocess
        subprocess.run(["git", "-C", self.repo, "commit", "-q", "--allow-empty", "-m", "base"], check=True)
        wt = os.path.join(self.tmp, "wt")
        subprocess.run(["git", "-C", self.repo, "worktree", "add", "-q", "--detach", wt], check=True)
        env = self.seed("main", [("echo main", REFUSAL.format(p="/x"), True)])
        got = {r["command"] for r in json.loads(self.fm("guard", "mine", "--json", cwd=wt, env=env).stdout)["refusals"]}
        self.assertEqual(got, {"echo main"})

    def test_from_home_and_clamped_days(self):
        env = self.seed("a", [("ls", "x", False)])
        out = self.fm("guard", "mine", "--json", "--days", "-5", cwd=os.path.expanduser("~"), env=env)
        self.assertEqual(json.loads(out.stdout)["days"], 1)

    def test_parallel_siblings_are_not_the_next_call_and_output_is_inert(self):
        msg = REFUSAL.format(p="/x") + " " + "y" * 5000
        env = self.seed("a", [("echo \x1b]0;pwned\x07 ‮ hi", msg, True), ("echo sibling", "ok", False),
                              ("echo later", "ok", False)], same_msg=True)
        out = json.loads(self.fm("guard", "mine", "--json", env=env).stdout)["refusals"]
        self.assertEqual(out[0]["label"], "abandoned")  # siblings of one message are no reaction to it
        self.assertLessEqual(len(out[0]["message"]), 600)
        text = self.fm("guard", "mine", env=env).stdout
        self.assertNotIn("\x1b", text)
        self.assertNotIn("‮", text)

    def test_text_output_and_empty(self):
        env = self.seed("none", [("ls", "a b", False)])
        self.assertIn("No guard refusals", self.fm("guard", "mine", env=env).stdout)
        msg = REFUSAL.format(p="/x")
        env = self.seed("one", [("echo x > " + self.home + "/state/a.json", msg, True)])
        self.assertIn("abandoned", self.fm("guard", "mine", "--days", "3", env=env).stdout)


if __name__ == "__main__":
    unittest.main()
