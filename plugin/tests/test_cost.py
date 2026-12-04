"""T-1257: fm cost says how much of what entered the context was Foreman's own: its hook notes, fm commands' output,
its rules, skill and agent listing lines and output style, read from the transcripts Claude Code keeps."""
import datetime
import json
import os
import subprocess
import unittest
import unittest.mock

from test_hooks import HookCase


class ForemanShare(HookCase):
    def test_cost_counts_foremans_own_share_of_the_context(self):
        self.fm("init")
        cfg = os.path.join(self.tmp, "cfg")
        folder = os.path.join(cfg, "projects", "".join(ch if ch.isalnum() else "-" for ch in self.repo))
        os.makedirs(folder)
        now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z")
        att = lambda a: {"type": "attachment", "timestamp": now, "attachment": a}
        bash = lambda i, cmd: {"type": "tool_use", "id": i, "name": "Bash", "input": {"command": cmd}}
        lines = [
            {"type": "assistant", "timestamp": now, "sessionId": "s1", "message": {
                "id": "m1", "usage": {"input_tokens": 10, "output_tokens": 5},
                "content": [bash("t1", "fm task show T-0001"), bash("t2", "ls -la")]}},
            {"type": "user", "timestamp": now, "message": {"content": [
                {"type": "tool_result", "tool_use_id": "t1", "content": "x" * 998},
                {"type": "tool_result", "tool_use_id": "t2", "content": "y" * 498}]}},
            att({"type": "hook_additional_context", "content": ["Foreman: " + "a" * 491], "hookEvent": "PreToolUse"}),
            att({"type": "hook_additional_context", "content": ["Ambient tests: " + "a" * 85], "hookEvent": "PreToolUse"}),
            att({"type": "hook_additional_context", "content": ["[from another plugin] " + "b" * 278]}),
            att({"type": "skill_listing", "content": "- foreman:next: " + "c" * 83 + "\n- graphify: " + "d" * 187}),
            att({"type": "agent_listing_delta", "addedLines": ["- sampo:fm-scout: " + "e" * 32, "- Explore: f"]}),
            att({"type": "output_style_instructions", "style": {"name": "foreman:Foreman", "prompt": "p" * 200}}),
            att({"type": "instructions", "files": [{"path": "/x/foreman/plugin/rules/foreman.md", "content": "r" * 300},
                                                   {"path": "/home/u/.claude/CLAUDE.md", "content": "u" * 100}]}),
        ]
        with open(os.path.join(folder, "s1.jsonl"), "w") as f:
            f.write("\n".join(json.dumps(x) for x in lines) + "\n")
        env = {"CLAUDE_CONFIG_DIR": cfg}
        share = self.fm_json("cost", env=env)["foreman_share"]
        got = share["chars"]
        self.assertEqual(got["hook notes"], 600, "Foreman's two notes, not the other plugin's")
        self.assertEqual(got["fm output"], 1000, "the fm command's result, not ls's")
        self.assertEqual(got["rules"], 300)
        self.assertEqual(got["output style"], 200)
        self.assertEqual(got["skill listing"], 100)
        self.assertEqual(got["agent listing"], 51)
        self.assertGreater(share["all"], sum(got.values()))
        self.assertIn("Foreman's own share of what entered the context", self.fm("cost", env=env).stdout)

    def test_fm_output_counts_only_fm_commands_and_says_which_verbs(self):
        # T-1276: 'fm task log … && python3 -m unittest' counted the test run's output as Foreman's
        self.fm("init")
        cfg = os.path.join(self.tmp, "cfg")
        folder = os.path.join(cfg, "projects", "".join(ch if ch.isalnum() else "-" for ch in self.repo))
        os.makedirs(folder)
        now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z")
        cmds = {"t1": "fm task log T-0001 'x' && python3 -m unittest", "t2": "fm task show T-0001 | tail -3",
                "t3": "cd /x && fm focus T-0002", "t4": "fm task set T-1 x=y >/dev/null && fm focus T-1 2>&1 | tail -1",
                "t5": "for t in a b; do fm capture $t; done"}
        lines = [{"type": "assistant", "timestamp": now, "sessionId": "s1", "message": {
                     "id": "m1", "usage": {"input_tokens": 10, "output_tokens": 5},
                     "content": [{"type": "tool_use", "id": i, "name": "Bash", "input": {"command": cmd}}
                                 for i, cmd in cmds.items()]}},
                 {"type": "user", "timestamp": now, "message": {"content": [
                     {"type": "tool_result", "tool_use_id": i, "content": "z" * 98} for i in cmds]}}]
        with open(os.path.join(folder, "s1.jsonl"), "w") as f:
            f.write("\n".join(json.dumps(x) for x in lines) + "\n")
        share = self.fm_json("cost", env={"CLAUDE_CONFIG_DIR": cfg})["foreman_share"]
        self.assertEqual(share["chars"]["fm output"], 300, "t2, t3 and t4 are fm alone; t1 runs tests, t5 is a loop")
        self.assertEqual(share["fm_verbs"], {"task show": 100, "focus": 100, "task set": 100})


class OneRead(HookCase):
    def test_cost_reads_the_transcripts_once_for_tokens_and_time(self):
        # T-3521: scan and timing each parsed the week's transcripts (3.1 GB): 48-75 s under load
        import argparse
        import contextlib
        import io
        from unittest import mock
        from sampo import cost
        self.fm("init")
        cfg = os.path.join(self.tmp, "cfg")
        folder = os.path.join(cfg, "projects", "".join(ch if ch.isalnum() else "-" for ch in self.repo))
        os.makedirs(folder)
        t = datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(minutes=5)
        at = lambda s: (t + datetime.timedelta(seconds=s)).strftime("%Y-%m-%dT%H:%M:%S.000Z")  # noqa: E731
        lines = [{"type": "assistant", "timestamp": at(0), "sessionId": "s1", "message": {
                     "id": "m1", "usage": {"input_tokens": 10, "output_tokens": 5},
                     "content": [{"type": "tool_use", "id": "t1", "name": "Bash", "input": {"command": "ls"}}]}},
                 {"type": "user", "timestamp": at(30), "message": {"content": [
                     {"type": "tool_result", "tool_use_id": "t1", "content": "z" * 98}]}},
                 {"type": "assistant", "timestamp": at(40), "sessionId": "s1", "message": {
                     "id": "m2", "usage": {"input_tokens": 20}, "content": []}}]
        with open(os.path.join(folder, "s1.jsonl"), "w") as f:
            f.write("\n".join(json.dumps(x) for x in lines) + "\n")
        reads, real = [], cost._entries
        out = io.StringIO()
        with mock.patch.dict(os.environ, {"CLAUDE_CONFIG_DIR": cfg}), \
                mock.patch.object(cost, "_entries", lambda *a, **k: reads.append(a) or real(*a, **k)), \
                contextlib.redirect_stdout(out):
            cost.cmd_cost(argparse.Namespace(project=self.project().slug, days=7, json=True))
        got = json.loads(out.getvalue())
        self.assertEqual(len(reads), 1, "one pass over the transcripts")
        self.assertEqual(got["messages"], 2)
        self.assertEqual(got["tool_result_chars"], {"Bash": 100})
        self.assertEqual(got["time"]["tools_s"], {"Bash": 30})
        self.assertEqual(got["time"]["model_s"], 10)


class LinePrefilter(unittest.TestCase):
    def test_request_blobs_are_skipped_and_a_newer_nested_stamp_still_counts(self):
        # T-3521: api-request-blob lines (a fifth of the bytes, no top-level timestamp) were parsed for nothing; the
        # entry's own stamp, last on its line, is read first, and an older one there still falls back to every stamp
        import tempfile
        from sampo import cost
        with tempfile.TemporaryDirectory() as d:
            rows = [{"type": "api-request-blob", "sessionId": "s", "message": {"content": [
                        {"timestamp": "2026-10-10T00:00:00.000Z"}]}},
                    {"type": "user", "message": {"x": {"timestamp": "2026-10-10T00:00:00.000Z"}},
                     "timestamp": "2026-09-01T00:00:00.000Z"},
                    {"type": "assistant", "timestamp": "2026-10-11T00:00:00.000Z"},
                    {"type": "system", "timestamp": "2026-09-01T00:00:00.000Z"}]
            with open(os.path.join(d, "a.jsonl"), "w") as f:
                f.write("".join(json.dumps(r, separators=(",", ":")) + "\n" for r in rows))
            got = [e["type"] for _, e in cost._entries(d, "2026-10-01T00:00:00")]
        self.assertEqual(got, ["user", "assistant"])


class SkillUsage(HookCase):
    """T-1702: fm usage tells a skill a hook named and the session never loaded from one never offered, and counts a
    typed /sampo:x and a subagent's playbook Read (a lane's long path is cut in the tool event's target)."""
    def test_named_not_loaded_typed_slash_and_subagent_reads(self):
        self.fm("init")
        self.hook("UserPromptSubmit", {"prompt": "super improve it"})  # names /sampo:brainstorm; never loaded
        self.hook("PostToolUse", {"tool_name": "Bash", "tool_input": {"command": "fm next"}})
        self.hook("UserPromptSubmit", {"prompt": "super improve it", "session_id": "sess-3"})  # named, then loaded
        self.hook("PostToolUse", {"tool_name": "Skill", "tool_input": {"skill": "sampo:brainstorm"},
                                  "session_id": "sess-3"})
        self.hook("UserPromptSubmit", {"prompt": "/foreman:status", "session_id": "sess-2"})  # typed by the user (T-2879: the old name still counts)
        book = os.path.join(self.repo, ".claude", "worktrees", "agent-" + "a" * 40, "plugin", "skills", "playbooks",
                            "references", "review", "code-reviewer.md")
        self.hook("PostToolUse", {"tool_name": "Read", "tool_input": {"file_path": book}, "session_id": "sess-2",
                                  "agent_type": "sampo:fm-reviewer", "agent_id": "a1"})
        got = self.fm_json("usage")
        self.assertEqual(got["named_not_loaded"].get("brainstorm"), 1, got)
        self.assertNotIn("status", got["named_not_loaded"])
        self.assertEqual(got["skills"].get("status"), 1)
        self.assertEqual(got["skills"].get("brainstorm"), 1)
        self.assertEqual(got["playbooks"].get("review/code-reviewer"), 1, got["playbooks"])
        self.assertRegex(self.fm("usage").stdout, r"named, not loaded: .*\bbrainstorm ×1\b")  # the idle Next names next

    def test_a_skill_hint_in_a_note_or_the_drives_stop_reason_is_named(self):
        # T-1697's hints say "load: Skill foreman:…", no slash; the drive gives its Next line as a Stop reason.
        # T-1701: a FIX's hint names debug-test
        self.fm("init")
        self.task()
        ctx = self.ctx_of(self.hook("UserPromptSubmit", {"prompt": "carry on", "session_id": "sa"}))
        self.assertIn("Skill sampo:debug-test", ctx)
        stop = lambda sid: json.loads(self.hook("Stop", {"stop_hook_active": False, "session_id": sid,
                                                         "last_assistant_message": "Continuing next."}).stdout)
        self.assertIn("Skill sampo:debug-test", stop("sb")["reason"])
        self.assertIn("Skill sampo:debug-test", stop("sc")["reason"])
        self.hook("PostToolUse", {"tool_name": "Skill", "tool_input": {"skill": "sampo:debug-test"}, "session_id": "sc"})
        self.assertEqual(self.fm_json("usage")["named_not_loaded"].get("debug-test"), 2)

    def test_only_real_skills_count_and_a_long_name_is_not_logged(self):
        from sampo import hooks
        self.fm("init")
        hooks._log_inject("Stop", "auditing: run: the /sampo:review workflow", {"session_id": "s9", "cwd": self.repo})
        self.hook("UserPromptSubmit", {"prompt": "/sampo:zzz please", "session_id": "s8"})
        self.hook("UserPromptSubmit", {"prompt": "/foreman:" + "a" * 100000, "session_id": "s7"})
        got = self.fm_json("usage")
        self.assertNotIn("review", got["named_not_loaded"], "a workflow, not a skill")
        self.assertNotIn("zzz", got["skills"])
        from sampo import core
        with open(os.path.join(core.state_dir(), "events.jsonl")) as f:
            self.assertLess(max(map(len, f)), 2000)


class SampoSpelling(HookCase):
    """T-2845: a typed `sampo …` counts as the `fm …` it is, in every reader of commands."""

    def test_verb_program_and_bookkeeping_read_both_spellings(self):
        from sampo import cost
        for fm_cmd in ("fm task show T-0001", "cd /x && fm quiet -- fm task log T-1 'x' | tail -3", "fm check --affected"):
            sampo_cmd = fm_cmd.replace("fm ", "sampo ")
            self.assertEqual(cost._fm_verb(sampo_cmd), cost._fm_verb(fm_cmd), sampo_cmd)
            self.assertIsNotNone(cost._fm_verb(sampo_cmd), sampo_cmd)
        self.assertEqual(cost._program("sampo task show T-1"), "sampo task")
        self.assertEqual(cost._program("fm task show T-1"), "fm task")
        for cmd in ("fm task log T-1 x", "sampo task log T-1 x", "cd /x && sampo quiet -- sampo next && sampo focus T-1"):
            self.assertTrue(cost._only_bookkeeping(cmd), cmd)
        self.assertFalse(cost._only_bookkeeping("sampo task log T-1 x && pytest"))

    def test_usage_counts_a_sampo_command(self):
        self.fm("init")
        self.hook("PostToolUse", {"tool_name": "Bash", "tool_input": {"command": "fm next"}})
        self.hook("PostToolUse", {"tool_name": "Bash", "tool_input": {"command": "sampo next"}})
        self.hook("PostToolUse", {"tool_name": "Bash", "tool_input": {"command": "sampo task show T-0001"}})
        got = self.fm_json("usage")["commands"]
        self.assertEqual((got.get("next"), got.get("task show") or got.get("task")), (2, 1), got)


class OutputsReread(HookCase):
    """T-4825: sampo cost --outputs: each tool result's characters, re-read on every later call until a compaction,
    by tool and Bash command word, main thread against subagents; aggregates only."""

    def test_bash_kind_names_the_program_not_the_command(self):
        from sampo import cost
        for cmd, kind in (("cd /x && timeout 60 python3 /r/plugin/tests/run.py test_x", "tests"),
                          ("cd /a; cd b\nnice -n 5 ionice -c 3 sampo task show T-1", "sampo task"),
                          ("python3 plugin/bin/sampo cost --days 3", "sampo cost"),
                          ("fm next", "sampo next"), ("FOO=1 BAR='a b' git -C /x log -3", "git log"),
                          ("git status | head", "git status"), ("python3 -c 'print(1)'", "python3 inline"),
                          ("python3 - <<'EOF'\nprint(1)\nEOF", "python3 inline"), ("python3 tools/x.py a", "python3 script"),
                          ("bash run.sh", "bash script"), ("env FOO=1 stdbuf -oL /usr/bin/grep -rn x .", "grep"),
                          ("# a comment\nsed -n 1,5p secret.txt", "sed"), ("", "shell"), ("cd /x", "shell"),
                          ("echo $(whoami)", "echo"), ("$(evil) x", "other"),
                          ("sampo -p someproject task show T-1", "sampo"), ("sampo --json xyzzy", "sampo"),
                          ("python3 plugin/bin/sampo -p foo cost", "sampo"), ("sampo --json cost --outputs", "sampo cost")):
            self.assertEqual(cost._bash_kind(cmd), kind, cmd)

    def test_reread_by_kind_with_compaction_dedupe_subagents_and_the_cutoff(self):
        self.fm("init")
        cfg = os.path.join(self.tmp, "cfg")
        folder = os.path.join(cfg, "projects", "".join(ch if ch.isalnum() else "-" for ch in self.repo))
        os.makedirs(os.path.join(folder, "s1", "subagents"))
        now = datetime.datetime.now(datetime.timezone.utc)
        at = lambda days=0, s=0: (now - datetime.timedelta(days=days) + datetime.timedelta(seconds=s)).strftime(  # noqa: E731
            "%Y-%m-%dT%H:%M:%S.000Z")
        use = lambda i, name, **inp: {"type": "tool_use", "id": i, "name": name, "input": inp}  # noqa: E731
        call = lambda mid, read, blocks, s, days=0: {"type": "assistant", "timestamp": at(days, s), "sessionId": "s1",  # noqa: E731
                                                     "message": {"id": mid, "usage": {"cache_read_input_tokens": read},
                                                                 "content": blocks}}
        got_back = lambda s, i, n, days=0: {"type": "user", "timestamp": at(days, s), "message": {"content": [  # noqa: E731
            {"type": "tool_result", "tool_use_id": i, "content": "x" * (n - 2)}]}}  # json.dumps adds two quotes
        a1 = use("a1", "Bash", command="cd /x && timeout 60 python3 /r/plugin/tests/run.py test_x")
        main = [call("m1", 100, [a1], 0), call("m1", 100, [use("a2", "Read", file_path="/x/f")], 0),  # a split reply
                got_back(1, "a1", 400), got_back(1, "a2", 800),
                call("m2", 1000, [], 2), call("m2", 1000, [], 2),  # live: tests 400, Read 800, counted once
                {"type": "system", "subtype": "compact_boundary", "timestamp": at(0, 3)},
                call("m3", 500, [use("a3", "mcp__x__y")], 4),  # nothing live after the compaction
                got_back(5, "a3", 100), call("m4", 400, [], 6),
                call("old1", 9999, [use("o1", "Read", file_path="/x/g")], 0, days=30), got_back(1, "o1", 8000, days=30)]
        sub = [call("ms1", 200, [use("b1", "Bash", command="sed -n 1,5p /secret/path.txt")], 0), got_back(1, "b1", 200),
               call("ms2", 300, [], 2)]
        for name, rows in (("s1.jsonl", main), (os.path.join("s1", "subagents", "agent-1.jsonl"), sub)):
            with open(os.path.join(folder, name), "w") as f:
                f.write("\n".join(json.dumps(x) for x in rows) + "\n")
        env = {"CLAUDE_CONFIG_DIR": cfg}
        got = self.fm_json("cost", "--outputs", env=env)
        self.assertEqual((got["main"]["calls"], got["main"]["cache_read_tokens"], got["main"]["avg_context_read"]),
                         (4, 2000, 500), "m1 and m2 once each; the 30-day-old call left out")
        self.assertEqual((got["sub"]["calls"], got["sub"]["cache_read_tokens"], got["sub"]["avg_context_read"]),
                         (2, 500, 250))
        kinds = {k["kind"]: k for k in got["kinds"]}
        self.assertEqual({k: v["reread_tokens"] for k, v in kinds.items()},
                         {"main tests": 100, "main Read": 200, "main mcp": 25, "sub sed": 50})
        self.assertEqual((kinds["main Read"]["results"], kinds["main Read"]["avg_tokens"]), (1, 200))
        self.assertEqual(got["tool_output_reread_tokens"], 375)
        self.assertEqual(got["share_of_cache_read"], 15.0)  # 375 of 2,500
        self.assertEqual(kinds["main Read"]["share_of_cache_read"], 8.0)
        text = self.fm("cost", "--outputs", env=env).stdout
        self.assertIn("main Read", text)
        self.assertIn("15%", text)
        for private in ("secret", "/x/f", "test_x", "/r/plugin"):
            self.assertNotIn(private, text + json.dumps(got), "aggregates only: no command, path or text")

    def _project(self):
        cfg = os.path.join(self.tmp, "cfg")
        folder = os.path.join(cfg, "projects", "".join(ch if ch.isalnum() else "-" for ch in self.repo))
        os.makedirs(folder)
        now = datetime.datetime.now(datetime.timezone.utc)
        at = lambda days=0, s=0: (now - datetime.timedelta(days=days) + datetime.timedelta(seconds=s)).strftime(  # noqa: E731
            "%Y-%m-%dT%H:%M:%S.000Z")
        use = lambda i, name, **inp: {"type": "tool_use", "id": i, "name": name, "input": inp}  # noqa: E731
        call = lambda mid, read, blocks, s=0, days=0: {"type": "assistant", "timestamp": at(days, s),  # noqa: E731
                                                       "message": {"id": mid, "usage": {"cache_read_input_tokens": read},
                                                                   "content": blocks}}
        got_back = lambda s, i, n, days=0: {"type": "user", "timestamp": at(days, s), "message": {"content": [  # noqa: E731
            {"type": "tool_result", "tool_use_id": i, "content": "x" * (n - 2)}]}}  # json.dumps adds two quotes
        write = lambda name, rows: open(os.path.join(folder, name), "w").write(  # noqa: E731
            "\n".join(json.dumps(x) for x in rows) + "\n")
        return cfg, call, use, got_back, write

    def test_the_cutoff_limits_the_totals_not_what_is_already_in_context(self):
        """A result read before the window is still in context for the window's first calls, and a result inside
        the window whose tool_use is older keeps its kind (T-4825 review)."""
        cfg, call, use, got_back, write = self._project()
        write("w.jsonl", [call("oc", 9999, [use("o1", "Read", file_path="/x/a"), use("o2", "Bash", command="git status")],
                               days=30),
                          got_back(1, "o1", 4000, days=30),
                          call("w1", 4000, []), got_back(1, "o2", 800), call("w2", 4000, [])])
        got = self.fm_json("cost", "--outputs", "--days", "7", env={"CLAUDE_CONFIG_DIR": cfg})
        self.assertEqual((got["main"]["calls"], got["main"]["cache_read_tokens"]), (2, 8000), "the 30-day call is out")
        kinds = {k["kind"]: k for k in got["kinds"]}
        self.assertEqual({k: v["reread_tokens"] for k, v in kinds.items()},
                         {"main Read": 2000, "main git status": 200}, "o1 in context for w1 and w2; o2 for w2")
        self.assertEqual(kinds["main git status"]["results"], 1, "a result whose tool_use is older keeps its kind")
        self.assertEqual(kinds["main Read"]["results"], 0, "a result before the window is not counted as one")
        self.assertEqual(got["share_of_cache_read"], 27.5)

    def test_a_forked_file_copying_history_counts_each_call_once_and_a_corrupt_id_is_skipped(self):
        cfg, call, use, got_back, write = self._project()
        history = [call("h1", 100, [use("a1", "Read", file_path="/x/a")]), got_back(1, "a1", 400), call("h2", 100, [])]
        write("a.jsonl", history)
        write("b.jsonl", history + [call("h3", 100, [])])  # a resumed session copies the history into a new file
        write("c.jsonl", [call("c1", 50, [{"type": "tool_use", "id": ["x"], "name": "Read", "input": {}},
                                          {"type": "tool_use", "id": {"y": 1}, "name": "Read", "input": {}}]),
                          {"type": "user", "timestamp": "2099-01-01T00:00:00.000Z", "message": {"content": [
                              {"type": "tool_result", "tool_use_id": {"z": 1}, "content": "abc"}]}},
                          call("c2", 50, [])])
        got = self.fm_json("cost", "--outputs", env={"CLAUDE_CONFIG_DIR": cfg})
        self.assertEqual((got["main"]["calls"], got["main"]["cache_read_tokens"]), (5, 400),
                         "h1, h2, h3, c1, c2 once each: 100+100+100+50+50")

    def test_context_parts_split_reply_attachments_compaction_and_snapshots(self):
        """T-4830: every part that sits in a context counts by kind, main and sub: a reply split over entries (its
        thinking estimated over the whole reply, never below 0), attachments by type, the user's text and reminders, a
        compact summary and a task notice. A prompt snapshot and a deferred-tool record are sent as no text and count
        nothing; a compaction clears the parts with the tool results; the tool total stays tool results only."""
        cfg, _, _, _, write = self._project()
        folder = os.path.join(cfg, "projects", "".join(ch if ch.isalnum() else "-" for ch in self.repo))
        os.makedirs(os.path.join(folder, "s1", "subagents"))
        now = datetime.datetime.now(datetime.timezone.utc)
        at = lambda s=0: (now + datetime.timedelta(seconds=s)).strftime("%Y-%m-%dT%H:%M:%S.000Z")  # noqa: E731
        att = lambda s, a: {"type": "attachment", "timestamp": at(s), "attachment": a}  # noqa: E731
        said = lambda s, content, **extra: {"type": "user", "timestamp": at(s), **extra,  # noqa: E731
                                            "message": {"content": content}}
        reply = lambda s, mid, block, out, read: {"type": "assistant", "timestamp": at(s), "sessionId": "s1",  # noqa: E731
                                                  "message": {"id": mid, "content": [block],
                                                              "usage": {"output_tokens": out,
                                                                        "cache_read_input_tokens": read}}}
        skill = {"type": "skill_listing", "content": "- sampo:next: " + "s" * 60}
        skill_chars = len(skill["content"])  # the listing's text, not its JSON
        tool_in = len(json.dumps({"file_path": "/x/a"}))  # the tool input's characters
        thinking = 50 * 4 - 20 - tool_in  # output tokens at 4 characters, less the reply's text and tool input
        reminder, task = len("<system-reminder>") + 60, len("<task-notification>") + 80
        main = [said(0, "p" * 40),  # the prompt: a plain string
                att(1, {"type": "hook_additional_context", "content": ["n" * 100], "hookEvent": "PreToolUse"}),
                att(1, {"type": "hook_success", "content": "", "hookName": "PostToolUse:Bash",
                        "stdout": json.dumps({"updatedToolOutput": "o" * 5000})}),  # UI only: no text reaches the model
                att(1, {"type": "hook_non_blocking_error", "content": "e" * 500}),  # UI only
                att(1, {"type": "command_permissions", "content": "p" * 500}),  # UI only
                att(1, {"type": "instructions",  # the files' text
                        "files": [{"path": "/x/CLAUDE.md", "content": "m" * 200}]}),
                att(1, {"type": "queued_command", "prompt": "s" * 70, "commandMode": "prompt",
                        "uuid": "u" * 36}),  # the steer: its prompt counts, its metadata does not
                att(1, {"type": "edited_text_file", "filename": "f" * 30, "snippet": "s" * 100}),
                att(1, {"type": "zz_future", "detail": "d" * 90, "uuid": "u" * 36, "count": 3}),  # no map: the fallback
                att(2, skill),
                att(3, {"type": "prompt_snapshot", "content": "q" * 5000}),
                {"type": "deferred_tools_record", "timestamp": at(3), "content": "d" * 5000},
                reply(4, "r1", {"type": "thinking", "thinking": "", "signature": "sig"}, 50, 1000),  # one reply, three entries
                reply(4, "r1", {"type": "text", "text": "t" * 20}, 50, 1000),
                reply(4, "r1", {"type": "tool_use", "id": "u1", "name": "Read", "input": {"file_path": "/x/a"}}, 50, 1000),
                said(5, [{"type": "tool_result", "tool_use_id": "u1", "content": "z" * 398},  # 400: a tool's
                         {"type": "text", "text": "<system-reminder>" + "w" * 60}]),  # a reminder, not the tool's
                reply(6, "r2", {"type": "text", "text": "u" * 10}, 5, 2000),
                {"type": "system", "subtype": "compact_boundary", "timestamp": at(7)},
                said(8, "c" * 300, isCompactSummary=True),
                att(9, skill),  # re-attached after the compaction
                said(10, "<task-notification>" + "k" * 80, origin={"kind": "task-notification"}),
                reply(11, "r3", {"type": "text", "text": "v" * 100}, 1, 3000),  # one output token holds no 100 characters
                reply(12, "r4", {"type": "text", "text": "x"}, 1, 4000)]
        sub = [said(0, "b" * 120), reply(1, "sr1", {"type": "text", "text": ""}, 0, 20)]
        write("w.jsonl", main)
        write(os.path.join("s1", "subagents", "agent-1.jsonl"), sub)
        got = self.fm_json("cost", "--outputs", env={"CLAUDE_CONFIG_DIR": cfg})
        self.assertEqual((got["main"]["calls"], got["main"]["cache_read_tokens"]), (4, 10000))
        self.assertEqual((got["sub"]["calls"], got["sub"]["cache_read_tokens"]), (1, 20))
        want = {"main user text": 2 * 40, "main hook notes": 2 * 100, "main attachment: skill_listing": 4 * skill_chars,
                "main attachment: instructions": 2 * 200, "main attachment: queued_command": 2 * 70,
                "main attachment: edited_text_file": 2 * 130, "main attachment: zz_future": 2 * 90,
                "main reply text": 20 + 100, "main tool input": tool_in, "main thinking": thinking,
                "main reminders": reminder, "main compact summary": 2 * 300, "main task notice": 2 * task,
                "sub user text": 120}
        self.assertEqual({k["kind"]: k["reread_tokens"] for k in got["parts"]}, {k: round(v / 4) for k, v in want.items()})
        self.assertEqual(got["parts_reread_tokens"], sum(round(v / 4) for v in want.values()))
        self.assertEqual({k["kind"]: k["reread_tokens"] for k in got["kinds"]}, {"main Read": 100},
                         "the Read result, 400 characters, counted in the one call that held it")
        self.assertEqual(got["tool_output_reread_tokens"], 100, "tool results only: no part is in this total")
        self.assertEqual(got["share_of_cache_read"], round(100 * 100 / 10020, 1))
        main_parts = sum(round(v / 4) for k, v in want.items() if k.startswith("main"))  # tokens, as the report rounds
        self.assertEqual(got["main"]["tool_outputs_per_call"], 25)  # 100 tokens re-read over 4 calls
        self.assertEqual(got["main"]["parts_per_call"], round(main_parts / 4))
        self.assertEqual(got["main"]["unaccounted_per_call"], 2500 - 25 - round(main_parts / 4),
                         "the context the transcripts do not hold: system prompt, tool schemas")
        self.assertEqual(got["sub"]["parts_per_call"], 30)
        self.assertEqual(got["sub"]["unaccounted_per_call"], 0, "20 cache-read tokens under 30 of parts: never below 0")
        self.assertFalse(any("snapshot" in k["kind"] or "deferred" in k["kind"] for k in got["parts"]))
        text = self.fm("cost", "--outputs", env={"CLAUDE_CONFIG_DIR": cfg}).stdout
        self.assertIn("not in the transcripts", text)
        self.assertIn("main reply text", text)
        self.assertNotIn("/x/a", text + json.dumps(got), "aggregates only: no tool input, path or text")

    def test_a_reply_with_no_thinking_block_estimates_no_thinking(self):
        """T-4830: thinking is estimated only for a reply that holds a thinking block. A reply of three tool calls and
        no thinking block gives no thinking, though its output tokens (the tokenizer's slack, the JSON separators) are
        there."""
        cfg, _, use, _, write = self._project()
        now = datetime.datetime.now(datetime.timezone.utc)
        at = lambda s: (now + datetime.timedelta(seconds=s)).strftime("%Y-%m-%dT%H:%M:%S.000Z")  # noqa: E731
        tools = [use("t1", "Read", file_path="/x/a"), use("t2", "Read", file_path="/x/b"),
                 use("t3", "Read", file_path="/x/c")]
        rows = [{"type": "user", "timestamp": at(0), "message": {"content": "p" * 40}}]
        rows += [{"type": "assistant", "timestamp": at(1), "message": {"id": "r1", "content": [block],
                                                                    "usage": {"output_tokens": 200,
                                                                              "cache_read_input_tokens": 1000}}}
                 for block in tools]
        rows += [{"type": "user", "timestamp": at(2), "message": {"content": [
            {"type": "tool_result", "tool_use_id": t, "content": "z" * 10} for t in ("t1", "t2", "t3")]}}]
        rows += [{"type": "assistant", "timestamp": at(3), "message": {"id": "r2", "content": [
            {"type": "text", "text": "done"}], "usage": {"output_tokens": 1, "cache_read_input_tokens": 2000}}}]
        write("w.jsonl", rows)
        got = self.fm_json("cost", "--outputs", env={"CLAUDE_CONFIG_DIR": cfg})
        self.assertEqual(got["main"]["calls"], 2)
        kinds = {k["kind"] for k in got["parts"]}
        self.assertNotIn("main thinking", kinds, "no thinking block: the output tokens are not thinking")
        tool_in = sum(len(json.dumps(t["input"])) for t in tools)
        self.assertIn("main tool input", kinds)
        self.assertEqual({k["kind"]: k["reread_tokens"] for k in got["parts"]}["main tool input"], round(tool_in / 4))


class LeadCacheRead(HookCase):
    """T-5769: `sampo cost --lead`: the lead's cache-read tokens per turn (median), the 24 h before and the 24 h after the
    keeper's first compact. The lead is the main thread: a subagent's turns are left out."""

    def _rig(self, first_ago_h):
        self.fm("init")
        cfg = os.path.join(self.tmp, "cfg")
        folder = os.path.join(cfg, "projects", "".join(ch if ch.isalnum() else "-" for ch in self.repo))
        os.makedirs(folder)
        now = datetime.datetime.now(datetime.timezone.utc)
        self.now, self.cfg, self.folder = now, cfg, folder
        if first_ago_h is not None:
            os.makedirs(os.path.join(self.home, "state"), exist_ok=True)
            with open(os.path.join(self.home, "state", "keeper.json"), "w") as f:
                json.dump({"first": (now - datetime.timedelta(hours=first_ago_h)).timestamp(), "panes": {}}, f)

    def _turns(self, name, hours_ago_and_reads, sidechain=False):
        rows = []
        for i, (h, reads, *made) in enumerate(hours_ago_and_reads):
            ts = (self.now - datetime.timedelta(hours=h)).strftime("%Y-%m-%dT%H:%M:%S.000Z")
            row = {"type": "assistant", "timestamp": ts, "sessionId": "lead-1", "message": {
                "id": f"{name}-{i}", "usage": {"input_tokens": 5, "cache_read_input_tokens": reads, "output_tokens": 9,
                                               "cache_creation_input_tokens": made[0] if made else 0},
                "content": []}}
            rows.append(row)
        where = os.path.join(self.folder, "lead-1", "subagents") if sidechain else self.folder
        os.makedirs(where, exist_ok=True)
        with open(os.path.join(where, name + ".jsonl"), "w") as f:
            f.write("\n".join(json.dumps(r) for r in rows) + "\n")

    def test_lead_cache_read_median_before_and_after_the_first_compact(self):
        self._rig(first_ago_h=6)
        self._turns("lead-1", [(20, 300000, 4000), (12, 280000, 6000), (10, 320000, 5000),
                               (3, 90000, 30000), (2, 110000, 10000), (1, 100000, 20000)])
        self._turns("agent-1", [(2, 900000), (3, 900000)], sidechain=True)  # a subagent's context isn't the lead's
        got = self.fm_json("cost", "--lead", env={"CLAUDE_CONFIG_DIR": self.cfg})
        self.assertEqual(got["before"], {"turns": 3, "median_cache_read": 300000, "median_cache_creation": 5000})
        self.assertEqual(got["after"], {"turns": 3, "median_cache_read": 100000, "median_cache_creation": 20000},
                         "cache-creation tokens beside the reads: a compact rewrites the cache once, and that is a cost")
        self.assertAlmostEqual(got["change_pct"], -66.7, places=1)
        text = self.fm("cost", "--lead", env={"CLAUDE_CONFIG_DIR": self.cfg}).stdout
        self.assertIn("cache creation", text)

    def test_lead_cache_read_with_no_projects_folder_is_a_sentence_not_a_traceback(self):
        self.fm("init")
        proc = self.fm("cost", "--lead", env={"CLAUDE_CONFIG_DIR": os.path.join(self.tmp, "none")})
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertNotIn("Traceback", proc.stderr)
        self.assertIn("no compact", proc.stdout)
        got = json.loads(self.fm("cost", "--lead", "--json", env={"CLAUDE_CONFIG_DIR": os.path.join(self.tmp, "none")}).stdout)
        self.assertEqual(got["last_24h"], {"turns": 0, "median_cache_read": None, "median_cache_creation": None})

    def test_lead_cache_read_window_is_24_hours_each_side(self):
        self._rig(first_ago_h=30)
        self._turns("lead-1", [(70, 111), (50, 400000), (31, 200000), (29, 50000), (7, 60000), (4, 70000)])
        got = self.fm_json("cost", "--lead", env={"CLAUDE_CONFIG_DIR": self.cfg})
        self.assertEqual(got["before"]["turns"], 2)  # the turn 70 h back is out
        self.assertEqual(got["before"]["median_cache_read"], 300000)
        self.assertEqual(got["after"]["turns"], 2)  # the turn 4 h back is past 24 h after
        self.assertEqual(got["after"]["median_cache_read"], 55000)

    def test_lead_cache_read_before_the_keeper_has_compacted_anything(self):
        self._rig(first_ago_h=None)
        self._turns("lead-1", [(2, 100000), (1, 300000)])
        got = self.fm_json("cost", "--lead", env={"CLAUDE_CONFIG_DIR": self.cfg})
        self.assertIsNone(got["first_compact"])
        self.assertEqual(got["last_24h"]["turns"], 2)
        self.assertEqual(got["last_24h"]["median_cache_read"], 200000)
        text = self.fm("cost", "--lead", env={"CLAUDE_CONFIG_DIR": self.cfg}).stdout
        self.assertIn("no compact", text)


class LaneCostBase(HookCase):
    """T-6323: the lane-cost fixture that PerLane and ByEffort share: setUp, the helpers and the rig, and no tests, so
    each class that extends it runs only its own tests (T-3815)."""

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.cfg = os.path.join(self.tmp, "cfg")
        self.folder = os.path.join(self.cfg, "projects", "".join(ch if ch.isalnum() else "-" for ch in self.repo))
        os.makedirs(os.path.join(self.folder, "lead-1", "subagents"))
        self.t0 = datetime.datetime.now(datetime.timezone.utc).timestamp() - 10 * 3600
        self.p = self.project()
        self.addCleanup(lambda: os.environ.pop("FOREMAN_NOW", None))

    def at(self, hours):
        return self.t0 + hours * 3600

    def ev(self, hours, event, task=None, data=None):
        from sampo import core as c
        os.environ["FOREMAN_NOW"] = c.iso(self.at(hours))
        try:
            c.log_event(self.p, event, task=task, data=data or {})
        finally:
            os.environ.pop("FOREMAN_NOW", None)

    def reply(self, mid, i, cr, cw, out, model="claude-x", ts=None):
        row = {"type": "assistant", "sessionId": "lead-1", "message": {
            "id": mid, "model": model, "usage": {"input_tokens": i, "cache_read_input_tokens": cr,
                                                 "cache_creation_input_tokens": cw, "output_tokens": out}, "content": []}}
        if ts is not None:
            row["timestamp"] = datetime.datetime.fromtimestamp(ts, datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z")
        return row

    def write(self, path, rows):
        with open(path, "w") as f:
            f.write("\n".join(json.dumps(r) for r in rows) + "\n")

    def run_file(self, name, rows):
        path = os.path.join(self.folder, "lead-1", "subagents", name + ".jsonl")
        self.write(path, rows)
        return path

    def merge(self, subject, hours, repo=None):
        """A commit on the repo's HEAD, dated `hours` after t0: the trunk's record of a landing."""
        from sampo import core as c
        when = c.iso(self.at(hours))
        subprocess.run(["git", "-C", repo or self.repo, "commit", "-q", "--allow-empty", "-m", subject], check=True,
                       env=dict(os.environ, GIT_COMMITTER_DATE=when, GIT_AUTHOR_DATE=when))

    def prompt(self, text):
        """A reviewer transcript's first row: the lead's prompt, as a string or as text blocks."""
        content = text if isinstance(text, str) else [{"type": "text", "text": t} for t in text]
        return {"type": "user", "message": {"role": "user", "content": content}}

    def stop(self, hours, kind, aid, rows, task=None):
        path = self.run_file(aid, rows) if rows is not None else os.path.join(self.tmp, "gone", aid + ".jsonl")
        self.ev(hours, "subagent", task=task, data={"agent_type": kind, "agent_id": aid, "transcript": path})

    def rig(self):
        """Lane A (T-0001, hours 0 to 3) and lane B (T-0002, hours 1 to 4) overlap between hours 1 and 3."""
        self.ev(0, "lane_builder", "T-0001", {"path": "/x/.claude/worktrees/agent-aaa"})
        self.ev(1, "lane_builder", "T-0002", {"path": "/x/.claude/worktrees/agent-bbb/"})
        self.ev(1.5, "reviewer_bound", "T-0001", {"agent_id": "rrr"})
        # a builder's own stop names no task: its worktree path in the lane_builder event binds it
        self.stop(2, "sampo:fm-builder", "aaa", [self.reply("m1", 100, 5000, 500, 50), self.reply("m2", 100, 5000, 500, 50),
                                                  self.reply("m2", 100, 5000, 500, 50)])  # m2 twice: one reply
        # the lead's focus (T-0099) at the reviewer's stop is a guess: the reviewer_bound row wins
        self.stop(2.5, "sampo:fm-reviewer", "rrr", [self.reply("m1", 10, 2000, 0, 5)], task="T-0099")
        self.stop(2.6, "sampo:fm-fixer", "fff", [self.reply("m1", 5, 100, 0, 1)], task="T-0001")
        self.stop(3.2, "sampo:fm-builder", "bbb", [self.reply("m1", 300, 9000, 800, 80)], task="T-0002")
        self.stop(3.5, "sampo:fm-reviewer", "rrb", [self.reply("m1", 20, 4000, 0, 10)], task="T-0002")
        self.stop(3.6, "sampo:fm-scout", "zzz", [self.reply("m1", 7, 70, 7, 7)])  # no task, bound to nothing
        self.stop(3.7, "sampo:fm-reviewer", "rgone", None, task="T-0002")  # its transcript is gone
        self.ev(3, "lane_landed", "T-0001", {"tasks": ["T-0001"]})
        self.ev(4, "lane_landed", "T-0002", {"tasks": ["T-0002"]})
        self.merge("Merge T-0001: lane A", 3)
        self.merge("Merge T-0002: lane B", 4)
        lead =[self.reply(f"l{i}", 10, 1000, 100, 20, "claude-lead", self.at(h))
                for i, h in enumerate((0.5, 0.6, 2, 2.1, 5))]  # A alone, A alone, A and B, A and B, no lane
        self.write(os.path.join(self.folder, "lead-1.jsonl"), lead)

    def per_lane(self, *flags):
        return self.fm_json("cost", "--per-lane", *flags, env={"CLAUDE_CONFIG_DIR": self.cfg})


class PerLane(LaneCostBase):
    """T-5950: `sampo cost --per-lane`: per landed lane the four token kinds of its lead, builder, reviewer and fixer
    shares, a median per role, a saved baseline to compare against, and the runs that fit no lane shown."""

    def test_per_lane_splits_each_landed_lane_by_role(self):
        self.rig()
        got = self.per_lane()
        self.assertEqual(got["landed"], 2)
        a, b = got["lanes"]["T-0001"], got["lanes"]["T-0002"]
        self.assertEqual({k: a["builder"][k] for k in ("input", "cache_read", "cache_write", "output")},
                         {"input": 200, "cache_read": 10000, "cache_write": 1000, "output": 100},
                         "two replies; the one repeated by message id counts once")
        self.assertEqual(a["reviewer"]["cache_read"], 2000, "the reviewer_bound row, not the focused T-0099")
        self.assertNotIn("T-0099", got["lanes"])
        self.assertEqual(a["fixer"]["input"], 5)
        self.assertEqual((b["builder"]["input"], b["reviewer"]["cache_read"]), (300, 4000))
        self.assertNotIn("fixer", b)
        self.assertEqual((a["lead"]["input"], a["lead"]["cache_read"], a["lead"]["cache_write"], a["lead"]["output"]),
                         (30, 3000, 300, 60), "two replies alone and half of two shared with lane B")
        self.assertEqual((b["lead"]["input"], b["lead"]["turns"]), (10, 1), "the other halves")
        self.assertEqual(a["lead"]["models"], {"claude-lead": 3})
        self.assertEqual(a["builder"]["models"], {"claude-x": 2})

    def test_per_lane_median_per_role(self):
        self.rig()
        m = self.per_lane()["median"]
        self.assertEqual(m["builder"]["n"], 2)
        self.assertEqual(m["builder"]["input"], 250)  # the median of 200 and 300
        self.assertEqual(m["builder"]["cache_read"], 9500)
        self.assertEqual(m["reviewer"]["n"], 2)
        self.assertEqual(m["fixer"]["n"], 1)
        self.assertEqual(m["lead"]["input"], 20)
        self.assertEqual(m["builder"]["equiv"], round((250 + 9500 * 0.1 + 900 * 1.25 + 90 * 5)))

    def test_per_lane_shows_the_runs_and_replies_that_fit_no_lane(self):
        self.rig()
        got = self.per_lane()
        un = got["unattributed"]
        by = {u["agent_id"]: u for u in un["subagents"]}
        self.assertEqual(set(by), {"zzz", "rgone"})
        self.assertEqual(by["zzz"]["why"], "no task found")
        self.assertEqual(by["zzz"]["input"], 7)
        self.assertEqual(by["rgone"]["why"], "transcript not read")
        self.assertEqual((un["lead"]["input"], un["lead"]["turns"]), (10, 1), "the reply at hour 5 is in no lane's window")
        text = self.fm("cost", "--per-lane", env={"CLAUDE_CONFIG_DIR": self.cfg}).stdout
        self.assertIn("Unattributed", text)
        self.assertIn("T-0001", text)
        self.assertIn("Median per role", text)

    def test_per_lane_top_caps_the_unattributed_text_list(self):
        """T-5967: --top N prints the N largest unattributed subagent rows, then a count of the rest; the JSON keeps all."""
        self.rig()
        for aid, n in (("u1", 100), ("u2", 400), ("u3", 200), ("u4", 500), ("u5", 300)):
            self.stop(3.8, "sampo:fm-scout", aid, [self.reply("m1", n, 0, 0, 1)])  # no task: unattributed
        text = self.fm("cost", "--per-lane", "--top", "2", env={"CLAUDE_CONFIG_DIR": self.cfg}).stdout
        self.assertIn("u4:", text)
        self.assertIn("u2:", text)
        for gone in ("u1:", "u3:", "u5:", "zzz:"):
            self.assertNotIn(gone, text, "only the two largest rows are printed")
        self.assertIn("5 more", text, "the 7 unattributed runs less the 2 shown")
        self.assertNotIn("not dropped", text, "a capped list must not claim nothing is dropped")
        self.assertIn("largest shown", text, "the header says the list is capped")

    def test_per_lane_top_ranks_by_cost_not_raw_tokens(self):
        """T-5967: 'largest' is input-equivalent cost (cache reads ×0.1), not a raw token sum."""
        self.rig()
        self.stop(3.8, "sampo:fm-scout", "cr", [self.reply("m1", 0, 1_000_000, 0, 0)])  # ≈100k equiv, 1M raw
        self.stop(3.8, "sampo:fm-scout", "inp", [self.reply("m2", 150_000, 0, 0, 0)])  # 150k equiv, 150k raw
        text = self.fm("cost", "--per-lane", "--top", "1", env={"CLAUDE_CONFIG_DIR": self.cfg}).stdout
        self.assertIn("inp", text, "the costlier run is the largest")
        self.assertNotIn("cr:", text, "the cache-heavy run is cheaper, so it is not shown")

    def test_per_lane_top_zero_prints_no_rows_and_keeps_the_count(self):
        self.rig()
        text = self.fm("cost", "--per-lane", "--top", "0", env={"CLAUDE_CONFIG_DIR": self.cfg}).stdout
        self.assertNotIn("zzz:", text)
        self.assertNotIn("rgone:", text)
        self.assertIn("2 more not shown", text, "both unattributed runs are counted, none printed")

    def test_per_lane_top_keeps_the_lead_line_and_the_full_json(self):
        """T-5967: --top 1 still prints the lead line, and the JSON still lists every unattributed run."""
        self.rig()
        for aid, n in (("u1", 100), ("u2", 400)):
            self.stop(3.8, "sampo:fm-scout", aid, [self.reply("m1", n, 0, 0, 1)])
        text = self.fm("cost", "--per-lane", "--top", "1", env={"CLAUDE_CONFIG_DIR": self.cfg}).stdout
        self.assertIn("lead, outside any landed lane's window", text)
        got = self.per_lane("--top", "1")
        self.assertEqual(sorted(u["agent_id"] for u in got["unattributed"]["subagents"]),
                         ["rgone", "u1", "u2", "zzz"], "the JSON is not capped")

    def test_per_lane_reads_no_transcript_outside_the_projects_folder(self):
        self.rig()
        outside = os.path.join(self.tmp, "elsewhere.jsonl")
        self.write(outside, [self.reply("m1", 999, 0, 0, 0)])
        self.ev(3.8, "subagent", task="T-0001", data={"agent_type": "sampo:fm-builder", "agent_id": "xxx",
                                                      "transcript": outside})
        got = self.per_lane()
        self.assertEqual(got["lanes"]["T-0001"]["builder"]["input"], 200, "a path outside the folder is not opened")
        self.assertIn("xxx", [u["agent_id"] for u in got["unattributed"]["subagents"]])

    def test_per_lane_baseline_saved_and_compared_per_role(self):
        self.rig()
        none = self.fm("cost", "--per-lane", "--compare-baseline", env={"CLAUDE_CONFIG_DIR": self.cfg})
        self.assertEqual(none.returncode, 0, none.stderr)
        self.assertIn("No baseline saved", none.stdout)
        saved = self.per_lane("--save-baseline")
        self.assertTrue(saved["baseline_saved"])
        again = self.per_lane("--compare-baseline")
        self.assertEqual(again["baseline"]["change"]["builder"]["equiv"], 0.0)
        # the builder's work on lane B doubles; every other role is as it was
        self.run_file("bbb", [self.reply("m1", 300, 9000, 800, 80), self.reply("m2", 300, 9000, 800, 80)])
        got = self.per_lane("--compare-baseline")
        ch = got["baseline"]["change"]
        self.assertEqual(ch["builder"]["input"], 60.0)  # the median of 200 and 600 (400) against 200 and 300 (250)
        self.assertGreater(ch["builder"]["equiv"], 0)
        self.assertEqual(ch["reviewer"]["equiv"], 0.0)
        self.assertEqual(ch["lead"]["equiv"], 0.0)
        text = self.fm("cost", "--per-lane", "--compare-baseline", env={"CLAUDE_CONFIG_DIR": self.cfg}).stdout
        self.assertIn("builder: ", text)
        self.assertIn("+", text)

    def test_per_lane_counts_a_lane_once_by_its_merge_on_the_trunk_and_prints_git_beside_it(self):
        self.rig()
        # the ledger says T-0001 landed twice and T-0003 landed; the trunk has T-0001's merge twice (a re-landing), a
        # revert of T-0002's merge (no landing), an old merge outside the window and no merge of T-0003
        self.ev(3.5, "lane_landed", "T-0001", {"tasks": ["T-0001"]})
        self.ev(3.6, "lane_landed", "T-0003", {"tasks": ["T-0003"]})
        self.merge("Merge T-0001: lane A again", 3.9)
        self.merge('Revert "Merge T-0002: lane B"', 4.1)
        self.merge("Merge T-0004: long ago", -24 * 40)
        got = self.per_lane()
        self.assertEqual(got["landed"], 2, "by tasks with a merge commit in the window, a re-landed one once")
        self.assertEqual(sorted(got["lanes"]), ["T-0001", "T-0002"])
        self.assertEqual(got["git"], {"source": "git", "merges": 3, "tasks": 2})
        self.assertEqual(got["ledger"], {"tasks": 3, "events": 4})
        text = self.fm("cost", "--per-lane", env={"CLAUDE_CONFIG_DIR": self.cfg}).stdout
        self.assertIn("2 lane(s) landed", text)
        self.assertIn("git: 3 landing(s)", text)  # T-6345: squash landings count too, so the word is landing
        self.assertIn("ledger: 3 task(s)", text)

    def test_per_lane_from_a_worktree_reads_the_main_projects_lead_and_trunk(self):
        wt = os.path.join(self.tmp, "wt")
        subprocess.run(["git", "-C", self.repo, "worktree", "add", "-q", "-b", "side", wt], check=True)
        self.rig()  # the merges land on the main checkout's branch: the worktree's own HEAD lacks them
        got = self.fm_json("cost", "--per-lane", cwd=wt, env={"CLAUDE_CONFIG_DIR": self.cfg})
        self.assertEqual(got["landed"], 2)
        self.assertEqual(got["lanes"]["T-0001"]["lead"]["input"], 30, "the lead's transcripts are the main folder's")
        self.assertEqual(got["median"]["lead"]["n"], 2)

    def test_per_lane_binds_a_run_by_the_brief_or_task_its_first_message_names(self):
        self.rig()
        ask = "Read /s/audits/T-0002.review.md and do the review it describes. Also see T-0001 for context."
        self.stop(2.7, "sampo:fm-reviewer", "pbrief", [self.prompt(ask), self.reply("m1", 11, 100, 0, 1)], task="T-0099")
        self.stop(2.8, "sampo:fm-reviewer", "pblocks", [self.prompt(["hello", "The branch is worktree-agent-aaa (tip 1)."]),
                                                         self.reply("m1", 12, 100, 0, 1)])
        self.stop(2.9, "sampo:fm-reviewer", "pbare", [self.prompt("Review T-0001 and then T-0002."),
                                                       self.reply("m1", 13, 100, 0, 1)])
        self.stop(2.95, "sampo:fm-reviewer", "pnone", [self.prompt("Review the thing."), self.reply("m1", 14, 100, 0, 1)])
        self.stop(2.96, "sampo:fm-reviewer", "pold", [self.prompt("Read /s/audits/T-0009.review.md"),
                                                       self.reply("m1", 15, 100, 0, 1)])
        got = self.per_lane()
        a, b = got["lanes"]["T-0001"]["reviewer"], got["lanes"]["T-0002"]["reviewer"]
        self.assertEqual(b["input"], 20 + 11, "the review brief it names, not the focused T-0099 and not the T-0001 it mentions")
        self.assertEqual(a["input"], 10 + 12 + 13, "rrr (bound), the worktree its prompt names and the first bare task")
        by = {u["agent_id"]: u for u in got["unattributed"]["subagents"]}
        self.assertEqual(by["pnone"]["why"], "no task found")
        self.assertEqual(by["pold"]["why"], "T-0009 not landed in the window")
        self.assertNotIn("pbrief", by)

    def test_per_lane_counts_the_lead_replies_of_sessions_in_lane_worktrees(self):
        self.rig()
        # a session run inside a lane's worktree has its own project folder beside the main one
        for name in (self.folder + "--claude-worktrees-agent-zzz", self.folder + "-lanes-t1"):
            os.makedirs(name)
            self.write(os.path.join(name, "s.jsonl"), [self.reply("w-" + name[-3:], 7, 0, 0, 0, "claude-lead", self.at(0.55))])
        other = self.folder + "x"  # another project whose name only starts with this one's
        os.makedirs(other)
        self.write(os.path.join(other, "s.jsonl"), [self.reply("o1", 1000, 0, 0, 0, "claude-lead", self.at(0.55))])
        a = self.per_lane()["lanes"]["T-0001"]["lead"]
        self.assertEqual((a["input"], a["turns"]), (30 + 14, 5), "both worktree folders count; the sibling project does not")

    def test_per_lane_takes_the_lead_replies_a_caller_already_read(self):
        """T-5973: targets.py reads each transcript once for three readers and hands per_lane the lead's replies."""
        from sampo import cost
        self.rig()
        with unittest.mock.patch.dict(os.environ, {"CLAUDE_CONFIG_DIR": self.cfg}):
            own = cost.per_lane(self.p, 14)
            replies = cost.lead_replies(cost.project_folders(self.p), cost._since(14 + cost.PER_LANE_LOOKBACK_DAYS))
            self.assertTrue(replies)
            self.assertEqual(cost.per_lane(self.p, 14, lead_replies=replies), own, "the same replies, the same shares")
            bare = cost.per_lane(self.p, 14, lead_replies=[])
        self.assertTrue(own["lanes"]["T-0001"]["lead"]["turns"] > 0)
        self.assertNotIn("lead", bare["lanes"]["T-0001"], "none handed in is none read: the transcripts are not read again")

    def test_per_lane_keeps_the_early_lead_replies_of_a_lane_that_began_before_the_lookback(self):
        self.ev(-24 * 9, "lane_new", "T-0005", {})  # nine days back: before days 1 + the 7 days the ledger is read earlier
        self.ev(0, "lane_builder", "T-0005", {"path": "/x/.claude/worktrees/agent-eee"})
        self.ev(1, "lane_landed", "T-0005", {"tasks": ["T-0005"]})
        self.merge("Merge T-0005: slow lane", 1)
        self.write(os.path.join(self.folder, "lead-1.jsonl"), [
            self.reply("early", 40, 0, 0, 0, "claude-lead", self.at(-24 * 7)), self.reply("late", 2, 0, 0, 0, "claude-lead", self.at(0.5))])
        got = self.per_lane("--days", "1")
        self.assertEqual(got["lanes"]["T-0005"]["lead"]["input"], 42, "the reply from the lane's first days is in its window")

    def test_per_lane_shows_an_unplaced_run_from_before_the_window(self):
        self.rig()
        self.stop(-72, "sampo:fm-scout", "oldscout", [self.reply("m1", 9, 0, 0, 0)])  # no task, three days before the window
        self.stop(-71, "sampo:fm-reviewer", "oldrev", [self.reply("m1", 8, 0, 0, 0)], task="T-0077")  # another lane's
        got = self.per_lane("--days", "1")
        by = {u["agent_id"]: u for u in got["unattributed"]["subagents"]}
        self.assertIn("oldscout", by, "it fits no lane and says nothing of another: shown, not dropped")
        self.assertEqual((by["oldscout"]["input"], by["oldscout"]["why"]), (9, "no task found"))
        self.assertNotIn("oldrev", by, "a run bound to a task that isn't this window's is that lane's")

    def test_per_lane_names_the_other_role(self):
        self.rig()
        text = self.fm("cost", "--per-lane", env={"CLAUDE_CONFIG_DIR": self.cfg}).stdout
        self.assertIn("other = any agent that is not a builder, reviewer or fixer", text)

    def test_per_lane_baseline_flags_imply_per_lane_and_the_help_says_so(self):
        self.rig()
        got = self.fm_json("cost", "--save-baseline", env={"CLAUDE_CONFIG_DIR": self.cfg})
        self.assertTrue(got["baseline_saved"])
        self.assertIn("lanes", got)
        helped = self.fm("cost", "--help").stdout
        self.assertIn("implies --per-lane", " ".join(helped.split()))

    def test_per_lane_compare_says_when_a_role_has_no_earlier_figure(self):
        from sampo import cost
        self.rig()
        self.per_lane("--save-baseline")
        path = cost._baseline_path(self.p)
        with open(path) as f:
            saved = json.load(f)
        del saved["median"]["reviewer"]
        with open(path, "w") as f:
            json.dump(saved, f)
        got = self.per_lane("--compare-baseline")
        self.assertIsNone(got["baseline"]["change"]["reviewer"]["was"])
        text = self.fm("cost", "--per-lane", "--compare-baseline", env={"CLAUDE_CONFIG_DIR": self.cfg}).stdout
        self.assertIn("reviewer: no earlier figure", text)
        self.assertNotIn("≈ 0 →", text)
        self.assertIn("builder: ≈", text)

    def test_per_lane_ignores_a_baseline_file_of_the_wrong_shape_and_says_why(self):
        from sampo import cost
        self.rig()
        path = cost._baseline_path(self.p)
        for raw, why in (("null", "not a JSON object"), ("[1]", "not a JSON object"), ('"x"', "not a JSON object"),
                         ('{"median": []}', "no median"), ('{"saved": 1}', "no median"), ("{oops", "not valid JSON")):
            with self.subTest(raw=raw):
                os.makedirs(os.path.dirname(path), exist_ok=True)
                with open(path, "w") as f:
                    f.write(raw)
                proc = self.fm("cost", "--per-lane", "--compare-baseline", env={"CLAUDE_CONFIG_DIR": self.cfg})
                self.assertEqual(proc.returncode, 0, proc.stderr)
                self.assertNotIn("Traceback", proc.stderr)
                self.assertIn("ignored", proc.stdout)
                self.assertIn(why, proc.stdout)
                got = self.per_lane("--compare-baseline")
                self.assertEqual(got["baseline"]["change"], {})

    def test_per_lane_with_nothing_landed_is_a_sentence_not_a_traceback(self):
        proc = self.fm("cost", "--per-lane", env={"CLAUDE_CONFIG_DIR": os.path.join(self.tmp, "none")})
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertNotIn("Traceback", proc.stderr)
        self.assertIn("0 lane(s) landed", proc.stdout)


class ByEffort(LaneCostBase):
    """T-6124: `sampo cost --by-effort`: per role and effort, the lanes, the thinking share of the output tokens, the
    first-pass rate and the review rounds, so a lowered effort can be read against its quality."""

    def test_each_role_and_effort_row_counts_its_lanes_thinking_first_pass_and_rounds(self):
        self.ev(0, "lane_effort", "T-0001", {"role": "builder", "effort": "low", "class": "small"})
        self.ev(0, "lane_effort", "T-0002", {"role": "builder", "effort": "medium", "class": "normal"})
        self.ev(0, "lane_effort", "T-0002", {"role": "reviewer", "effort": "high", "class": "normal"})
        self.ev(0.5, "finding", "T-0002", {"verdict": "reported", "file": "a.py", "text": "HIGH x"})
        text = self.fm("cost", "--by-effort", env={"CLAUDE_CONFIG_DIR": self.cfg}).stdout
        for word in ("effort", "builder", "reviewer", "launched", "landed", "thinking", "first-pass", "rounds"):
            self.assertIn(word, text)
        rows = {(ln.split()[0], ln.split()[1]): ln.split() for ln in text.splitlines() if len(ln.split()) > 2}
        self.assertEqual(rows[("builder", "low")][2], "1", text)
        self.assertEqual(rows[("builder", "medium")][2], "1", text)
        self.assertEqual(rows[("reviewer", "high")][2], "1", text)

    def test_launched_and_landed_sit_side_by_side_and_a_launch_that_never_landed_is_not_landed(self):
        self.ev(0, "lane_effort", "T-0001", {"role": "builder", "effort": "low", "class": "small"})
        self.ev(0, "lane_effort", "T-0002", {"role": "builder", "effort": "low", "class": "small"})
        self.ev(0.5, "lane_landed", "T-0001", {"tasks": ["T-0001"]})
        text = self.fm("cost", "--by-effort", env={"CLAUDE_CONFIG_DIR": self.cfg}).stdout
        rows = {(ln.split()[0], ln.split()[1]): ln.split() for ln in text.splitlines() if len(ln.split()) > 3}
        self.assertEqual(rows[("builder", "low")][2:4], ["2", "1"], text)
        self.assertIn("launched", text.splitlines()[1], text)
        self.assertIn("landed", text.splitlines()[1], text)


class T6466EffortClassConfound(LaneCostBase):
    """T-6466: `cost --by-effort` names the classes each effort ran, and says when a role's efforts ran disjoint classes
    (low on small only, medium on normal only), so a low-vs-medium read is not taken as a difficulty-free comparison."""

    def test_each_effort_row_lists_its_classes_and_disjoint_classes_are_named_confounded(self):
        self.ev(0, "lane_effort", "T-0001", {"role": "builder", "effort": "low", "class": "small"})
        self.ev(0, "lane_effort", "T-0002", {"role": "builder", "effort": "medium", "class": "normal"})
        text = self.fm("cost", "--by-effort", env={"CLAUDE_CONFIG_DIR": self.cfg}).stdout
        rows = {(ln.split()[0], ln.split()[1]): ln.split() for ln in text.splitlines() if len(ln.split()) > 3}
        self.assertEqual(rows[("builder", "low")][-1], "small", text)
        self.assertEqual(rows[("builder", "medium")][-1], "normal", text)
        self.assertTrue(any("confounded" in ln and "builder" in ln for ln in text.splitlines()), text)

    def test_efforts_that_share_a_class_are_not_named_confounded(self):
        self.ev(0, "lane_effort", "T-0001", {"role": "builder", "effort": "low", "class": "normal"})
        self.ev(0, "lane_effort", "T-0002", {"role": "builder", "effort": "medium", "class": "normal"})
        self.ev(0, "lane_effort", "T-0003", {"role": "builder", "effort": "medium", "class": "small"})
        text = self.fm("cost", "--by-effort", env={"CLAUDE_CONFIG_DIR": self.cfg}).stdout
        self.assertNotIn("confounded", text, text)


class VsNative(HookCase):
    """T-6060: `sampo cost --vs-native`: dollars per landed lane by role (each token kind at its model family's price, a
    local model at zero), the plain Claude Code reference with its source and n, the ratio and the 10x line."""

    at, ev, reply, write, run_file, merge, stop = (LaneCostBase.__dict__[k] for k in (
        "at", "ev", "reply", "write", "run_file", "merge", "stop"))
    SONNET, OPUS, HAIKU, LOCAL = "claude-sonnet-4-5", "claude-opus-4-7", "claude-haiku-4-5", "qwen3:30b"

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.cfg = os.path.join(self.tmp, "cfg")
        self.folder = os.path.join(self.cfg, "projects", "".join(ch if ch.isalnum() else "-" for ch in self.repo))
        os.makedirs(os.path.join(self.folder, "lead-1", "subagents"))
        self.t0 = datetime.datetime.now(datetime.timezone.utc).timestamp() - 10 * 3600
        self.p = self.project()
        self.addCleanup(lambda: os.environ.pop("FOREMAN_NOW", None))

    def rig(self, ref=True):
        """Lane A (T-0001): a sonnet builder, a haiku reviewer, an opus lead. Lane B (T-0002): a LOCAL builder, a sonnet reviewer."""
        self.ev(0, "lane_builder", "T-0001", {"path": "/x/.claude/worktrees/agent-aaa"})
        self.ev(1, "lane_builder", "T-0002", {"path": "/x/.claude/worktrees/agent-bbb/"})
        self.ev(1.5, "reviewer_bound", "T-0001", {"agent_id": "rrr"})
        self.stop(2, "sampo:fm-builder", "aaa", [self.reply("m1", 100, 5000, 500, 50, self.SONNET),
                                                  self.reply("m2", 100, 5000, 500, 50, self.SONNET)])
        self.stop(2.5, "sampo:fm-reviewer", "rrr", [self.reply("m1", 10, 2000, 0, 5, self.HAIKU)])
        self.stop(3.2, "sampo:fm-builder", "bbb", [self.reply("m1", 300, 9000, 800, 80, self.LOCAL)], task="T-0002")
        self.stop(3.5, "sampo:fm-reviewer", "rrb", [self.reply("m1", 20, 4000, 0, 10, self.SONNET)], task="T-0002")
        self.ev(3, "lane_landed", "T-0001", {"tasks": ["T-0001"]})
        self.ev(4, "lane_landed", "T-0002", {"tasks": ["T-0002"]})
        self.merge("Merge T-0001: lane A", 3)
        self.merge("Merge T-0002: lane B", 4)
        self.write(os.path.join(self.folder, "lead-1.jsonl"), [
            self.reply(f"l{i}", 10, 1000, 100, 20, self.OPUS, self.at(h)) for i, h in enumerate((0.5, 0.6))])
        if ref:
            os.makedirs(self.p.dir, exist_ok=True)
            with open(os.path.join(self.p.dir, "native-reference.json"), "w") as f:
                json.dump({"usd_per_task": 0.01, "n": 3, "source": "exam tests, plain arm", "date": "2026-11-22",
                           "measured": True}, f)

    def vs(self, *flags):
        return self.fm_json("cost", "--vs-native", *flags, env={"CLAUDE_CONFIG_DIR": self.cfg})

    def test_vs_native_prices_each_role_per_token_kind_and_model_family(self):
        self.rig()
        got = self.vs()["lanes"]
        a, b = got["T-0001"], got["T-0002"]
        # sonnet $3 in, $0.30 read, $3.75 write, $15 out per M: 200 in, 10000 read, 1000 write, 100 out
        self.assertAlmostEqual(a["builder"]["usd"], 0.00885, places=8)
        # opus $5, $0.50, $6.25, $25: 20 in, 2000 read, 200 write, 40 out
        self.assertAlmostEqual(a["lead"]["usd"], 0.00335, places=8)
        # haiku $1, $0.10, $1.25, $5: 10 in, 2000 read, 5 out
        self.assertAlmostEqual(a["reviewer"]["usd"], 0.000235, places=8)
        self.assertAlmostEqual(b["reviewer"]["usd"], 0.00141, places=8)

    def test_vs_native_counts_a_local_model_lane_at_zero_dollars_but_keeps_its_tokens(self):
        self.rig()
        got = self.vs()
        b = got["lanes"]["T-0002"]["builder"]
        self.assertEqual(b["usd"], 0)
        self.assertTrue(b["local"])
        self.assertEqual(b["tokens"]["cache_read"], 9000, "counted, not dropped")
        self.assertFalse(got["lanes"]["T-0001"]["builder"]["local"])
        self.assertEqual(got["median"]["builder"]["n"], 2)

    def test_vs_native_prints_the_reference_with_its_source_and_n_the_ratio_and_the_10x_line(self):
        self.rig()
        got = self.vs()
        ref = got["reference"]
        self.assertEqual((ref["usd_per_task"], ref["n"], ref["source"]), (0.01, 3, "exam tests, plain arm"))
        self.assertAlmostEqual(got["lane_usd_median"], (0.012435 + 0.00141) / 2, places=8)
        self.assertAlmostEqual(got["ratio"], got["lane_usd_median"] / 0.01, places=4)
        self.assertAlmostEqual(got["target_usd"], 0.001, places=8)
        self.assertEqual(got["target_ratio"], 0.1)
        self.assertAlmostEqual(got["builder_usd_median"], 0.00885 / 2, places=8)
        text = self.fm("cost", "--vs-native", env={"CLAUDE_CONFIG_DIR": self.cfg}).stdout
        for part in ("lead", "builder", "reviewer", "fixer", "exam tests, plain arm", "n 3", "Ratio", "10x"):
            self.assertIn(part, text)
        # the dollar figures of the synthetic lanes, not only the role names
        for part in ("T-0001: $0.0124", "T-0002: $0.0014", "reviewer $0.0002", "(local)", "Per lane, all roles (median): $0.0069",
                     "0.69x", "$0.0010 per lane", "6.9 times over it"):
            self.assertIn(part, text)
        self.assertIn("T-6071", text, "headless children (rival, cards) are not counted yet, and the view says so")
        self.assertNotIn("rival: none recorded", text)

    def test_a_missing_or_corrupt_price_table_gives_no_dollar_figure_and_no_ratio_never_met(self):
        from sampo import cost
        self.rig()
        for name, body in (("missing.json", None), ("corrupt.json", "{not json"), ("empty.json", "{}"),
                           ("noopus.json", json.dumps({"families": {"sonnet": {"input": 3, "cache_read": 0.3,
                                                                                "cache_write": 3.75, "output": 15},
                                                                    "haiku": {"input": 1}}}))):
            path = os.path.join(self.tmp, name)
            if body is not None:
                with open(path, "w") as f:
                    f.write(body)
            with self.subTest(name), unittest.mock.patch.object(cost, "MODEL_PRICES", path), \
                    unittest.mock.patch.dict(os.environ, {"CLAUDE_CONFIG_DIR": self.cfg}):
                got = cost.vs_native(self.p, 14)
                text = cost.vs_native_text(got)
            self.assertIsNone(got["ratio"])
            self.assertIsNone(got["lane_usd_median"])
            self.assertIsNone(got["builder_ratio"])
            self.assertTrue(got["no_price"], "the view says which family has no price")
            self.assertNotIn("met", text.replace("(median)", ""))
            self.assertIn("no price", text)
            self.assertNotIn("lead $", text, "a Claude role with no price shows n/a, never $0")

    def test_a_local_only_lane_is_zero_dollars_even_with_no_price_table(self):
        from sampo import cost
        rec = {"input": 300, "cache_read": 9000, "cache_write": 800, "output": 80, "turns": 1, "models": {self.LOCAL: 1}}
        got = cost.usd(rec, {"families": {}})
        self.assertEqual(got["usd"], 0)
        self.assertTrue(got["local"])

    def test_a_provider_prefixed_claude_id_is_claude_and_an_unknown_family_prices_at_the_highest(self):
        from sampo import cost
        table = cost.prices()
        for m in ("us.anthropic.claude-sonnet-4-5-v1:0", "anthropic/claude-opus-4-7", "anthropic.claude-3-haiku"):
            self.assertNotEqual(cost.model_family(m, table)[0], "local", m)
        self.assertEqual(cost.model_family("us.anthropic.claude-sonnet-4-5-v1:0", table), ("sonnet", False))
        self.assertEqual(cost.model_family("anthropic/claude-opus-4-7", table), ("opus", False))
        self.assertEqual(cost.model_family("qwen3:30b", table), ("local", False))
        fam, guess = cost.model_family("anthropic/claude-next-9", table)
        self.assertEqual((fam, guess), ("opus", True), "the highest-priced family, flagged")
        rec = {"input": 1_000_000, "cache_read": 0, "cache_write": 0, "output": 0, "turns": 1,
               "models": {"anthropic/claude-next-9": 1}}
        got = cost.usd(rec, table)
        self.assertAlmostEqual(got["usd"], 5.0)
        self.assertEqual(got["assumed"], ["anthropic/claude-next-9"])

    def test_the_text_labels_the_reference_unmeasured_and_says_claude_exam_runs_are_paused(self):
        self.rig(ref=False)
        text = self.fm("cost", "--vs-native", env={"CLAUDE_CONFIG_DIR": self.cfg}).stdout
        for part in ("$0.93", "n 1", "not measured", "paused"):
            self.assertIn(part, text)

    def test_the_help_says_headless_children_are_not_counted_yet(self):
        out = self.fm("cost", "--help").stdout
        self.assertIn("not counted yet", out.replace("\n", " ").replace("  ", " "))

    def test_vs_native_with_no_reference_says_so_and_prints_no_ratio(self):
        from sampo import cost
        self.rig(ref=False)
        with unittest.mock.patch.object(cost, "NATIVE_REFERENCE", os.path.join(self.tmp, "nowhere.json")):
            with unittest.mock.patch.dict(os.environ, {"CLAUDE_CONFIG_DIR": self.cfg}):
                got = cost.vs_native(self.p, 14)
                text = cost.vs_native_text(got)
        self.assertIsNone(got["reference"])
        self.assertIsNone(got["ratio"])
        self.assertIn("no native reference", text)
        self.assertIn("lead", text, "the dollars are still shown")

    def test_vs_native_with_nothing_landed_is_a_sentence_not_a_traceback(self):
        proc = self.fm("cost", "--vs-native", env={"CLAUDE_CONFIG_DIR": os.path.join(self.tmp, "none")})
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertNotIn("Traceback", proc.stderr)
        self.assertIn("0 lane(s) landed", proc.stdout)

    def test_the_stored_reference_is_the_one_exam_task_and_marked_unmeasured(self):
        from sampo import cost
        self.rig(ref=False)
        ref = cost.native_reference(self.p)
        self.assertEqual((ref["usd_per_task"], ref["n"], ref["measured"]), (0.93, 1, False))
        self.assertIn("s8-049", ref["source"])

    def bench(self, name, asof, cases):
        """A bench file shaped as the cases are read: {asof, cases: [{task, native: {usd}, judge: {native_meets_all}}]}."""
        path = os.path.join(self.tmp, name)
        rows = [{"task": t, "native": {"usd": usd}, "sampo": {"usd": 0.1}, "judge": {"native_meets_all": ok}}
                for t, usd, ok in cases]
        with open(path, "w") as f:
            json.dump({"asof": asof, "cases": rows}, f)
        return path

    def stored(self):
        """The project's measured native-reference.json, or None when none was written."""
        path = os.path.join(self.p.dir, "native-reference.json")
        if not os.path.exists(path):
            return None
        with open(path) as f:
            return json.load(f)

    def reference(self, **ref):
        os.makedirs(self.p.dir, exist_ok=True)
        with open(os.path.join(self.p.dir, "native-reference.json"), "w") as f:
            json.dump(ref, f)

    def record(self, *paths):
        return self.fm("cost", "--native-record", *paths, check=False, env={"CLAUDE_CONFIG_DIR": self.cfg})

    def test_native_record_writes_the_measured_reference_from_the_bench_files(self):
        a = self.bench("bench-a.json", "2026-11-25", [("T-1", 1.0, True), ("T-2", 3.0, False), ("T-3", 2.0, True)])
        b = self.bench("bench-b.json", "2026-11-27", [("T-4", 0.5, True), ("T-5", 4.0, False)])
        proc = self.record(a, b)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        ref = self.stored()
        self.assertEqual((ref["measured"], ref["n"], ref["solved"]), (True, 5, 3))
        self.assertEqual(ref["usd_per_task"], 2.0, "the median of 1, 3, 2, 0.5 and 4")
        self.assertAlmostEqual(ref["usd_per_solved"], 10.5 / 3, places=8,
                               msg="all five cases' dollars (1 + 3 + 2 + 0.5 + 4) over the three solved, not the solved cases alone")
        self.assertEqual(ref["date"], "2026-11-27", "the newest asof")
        self.assertEqual([(f["file"], f["asof"]) for f in ref["files"]], [(a, "2026-11-25"), (b, "2026-11-27")])
        self.assertIn(a, ref["source"])
        self.assertIn(b, ref["source"])

    def test_native_record_is_what_native_reference_returns_over_the_stored_figure(self):
        from sampo import cost
        self.rig(ref=False)
        self.assertEqual(self.record(self.bench("bench-a.json", "2026-11-27", [("T-1", 2.0, True)])).returncode, 0)
        ref = cost.native_reference(self.p)
        self.assertEqual((ref["usd_per_task"], ref["n"], ref["measured"]), (2.0, 1, True))
        self.assertNotIn("s8-049", ref["source"])

    def test_native_record_refuses_a_file_with_no_cases_naming_it_and_writes_nothing(self):
        empty = self.bench("empty.json", "2026-11-27", [])
        proc = self.record(empty)
        self.assertNotEqual(proc.returncode, 0, proc.stdout)
        self.assertIn("empty.json", proc.stderr)
        self.assertIn("refused:", proc.stderr, "a policy refusal, not argparse's usage error")
        self.assertNotIn("Traceback", proc.stderr)
        self.assertIsNone(self.stored())

    def test_native_record_refuses_a_bad_usd_naming_its_file_and_writes_nothing_even_beside_a_good_file(self):
        good = self.bench("good.json", "2026-11-27", [("T-1", 1.0, True)])
        for name, usd in (("zero", 0), ("negative", -1.0), ("text", "1.2"), ("flag", True), ("null", None)):
            with self.subTest(name):
                bad = self.bench(f"{name}.json", "2026-11-27", [("T-2", usd, True)])
                proc = self.record(good, bad)
                self.assertNotEqual(proc.returncode, 0, proc.stdout)
                self.assertIn(f"{name}.json", proc.stderr)
                self.assertIn("refused:", proc.stderr)
                self.assertIsNone(self.stored())

    def test_native_record_refuses_a_file_that_is_not_json_naming_it(self):
        path = os.path.join(self.tmp, "garbage.json")
        with open(path, "w") as f:
            f.write("{not json")
        proc = self.record(path)
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("garbage.json", proc.stderr)
        self.assertIn("refused:", proc.stderr)
        self.assertIsNone(self.stored())

    def test_native_record_refuses_zero_solved_and_leaves_an_earlier_measured_reference_as_it_was(self):
        self.assertEqual(self.record(self.bench("won.json", "2026-11-26", [("T-1", 1.0, True)])).returncode, 0)
        before = self.stored()
        proc = self.record(self.bench("lost.json", "2026-11-27", [("T-2", 2.0, False), ("T-3", 3.0, False)]))
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("lost.json", proc.stderr)
        self.assertIn("refused:", proc.stderr)
        self.assertIn("solved", proc.stderr)
        self.assertEqual(self.stored(), before, "a refused run writes nothing: the earlier reference stands")

    def test_native_record_counts_a_file_named_twice_once(self):
        a = self.bench("twice.json", "2026-11-27", [("T-1", 2.0, True), ("T-2", 4.0, False)])
        self.assertEqual(self.record(a, a).returncode, 0)
        ref = self.stored()
        self.assertEqual((ref["n"], ref["solved"]), (2, 1), "the one file's two cases, not four")
        self.assertEqual(len(ref["files"]), 1)

    def test_native_record_refuses_a_case_with_no_judge_field_naming_it_and_writes_nothing(self):
        path = os.path.join(self.tmp, "unjudged.json")
        with open(path, "w") as f:
            json.dump({"asof": "2026-11-27", "cases": [{"task": "T-1", "native": {"usd": 1.0}}]}, f)
        proc = self.record(path)
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("refused:", proc.stderr)
        self.assertIn("unjudged.json", proc.stderr)
        self.assertIn("T-1", proc.stderr)
        self.assertNotIn("Traceback", proc.stderr)
        self.assertIsNone(self.stored())

    def test_vs_native_ratio_uses_usd_per_solved_when_the_measured_reference_has_it(self):
        self.rig(ref=False)
        self.reference(usd_per_task=0.02, usd_per_solved=0.05, n=4, solved=2, measured=True, source="bench",
                       date="2026-11-27")
        got = self.vs()
        self.assertAlmostEqual(got["ratio"], got["lane_usd_median"] / 0.05, places=3)
        self.assertAlmostEqual(got["target_usd"], 0.005, places=8, msg="the 10x line is a tenth of the per-solved figure")
        self.assertEqual(got["reference"]["usd_per_task"], 0.02, "the per-task median is kept beside it")

    def test_vs_native_text_prints_the_reference_n_the_per_task_median_the_per_solved_figure_and_the_dates(self):
        self.rig(ref=False)
        self.reference(usd_per_task=0.02, usd_per_solved=0.05, n=4, solved=2, measured=True, date="2026-11-27",
                       source="bench", files=[{"file": "/x/bench-a.json", "asof": "2026-11-25"},
                                              {"file": "/x/bench-b.json", "asof": "2026-11-27"}])
        text = self.fm("cost", "--vs-native", env={"CLAUDE_CONFIG_DIR": self.cfg}).stdout
        for part in ("$0.05 per solved task", "n 4", "solved 2", "per-task median $0.02", "2026-11-27", "2026-11-25",
                     "0.14x", "$0.0050 per lane"):
            self.assertIn(part, text)

    def review(self, hours, task, usd, model=None, tokens=(100, 10, 0, 0)):
        """A review_cost event as `fm audit run` writes it (T-5842): one per run, the usd and the tokens of its lenses."""
        i, o, cr, cw = tokens
        self.ev(hours, "review_cost", task, {"model": model or self.HAIKU, "lenses": ["edge"], "usd": usd,
                                             "input": i, "output": o, "cache_read": cr, "cache_creation": cw})

    def test_review_cost_events_add_their_usd_to_the_reviewer_share(self):  # T-7146: pilot reviewers leave no subagent run
        self.rig()  # T-0001's reviewer is one subagent run at $0.000235; T-0002's is sonnet at $0.00141
        self.review(3.1, "T-0001", 0.02)
        self.review(3.2, "T-0001", 0.03, tokens=(200, 20, 5, 0))
        self.merge("Merge T-0003: lane C", 5)
        self.ev(5, "lane_landed", "T-0003", {"tasks": ["T-0003"]})
        self.review(4.5, "T-0003", 0.04)  # a landed lane whose only reviewer is a `fm audit run`: no builder, no lead share
        self.review(4.6, "T-0009", 0.5)  # a task that never landed in the window: counted nowhere
        got = self.vs()
        a = got["lanes"]["T-0001"]["reviewer"]
        self.assertAlmostEqual(a["usd"], 0.000235 + 0.05, places=8, msg="the subagent run plus both review_cost events")
        self.assertEqual(a["tokens"]["input"], 10 + 100 + 200, "the reviews' input tokens join the subagent reviewer's")
        self.assertAlmostEqual(got["lanes"]["T-0002"]["reviewer"]["usd"], 0.00141, places=8, msg="no review events: unchanged")
        self.assertEqual(set(got["lanes"]["T-0003"]), {"reviewer"})
        self.assertAlmostEqual(got["lanes"]["T-0003"]["reviewer"]["usd"], 0.04, places=8)
        self.assertNotIn("T-0009", got["lanes"])
        lane = self.fm_json("cost", "--per-lane", env={"CLAUDE_CONFIG_DIR": self.cfg})["lanes"]
        self.assertEqual(set(lane["T-0003"]), {"reviewer"}, "a lane only the pilot reviewed is still shown per lane")
        self.assertEqual(lane["T-0003"]["reviewer"]["input"], 100, "its review tokens are in the per-lane reviewer share")

    def test_per_lane_text_shows_each_lanes_summed_review_cost_usd(self):  # T-7146: the usd was in the JSON, not the text
        self.rig()
        self.review(3.1, "T-0001", 0.02)
        self.review(3.2, "T-0001", 0.03, tokens=(200, 20, 5, 0))
        self.merge("Merge T-0003: lane C", 5)
        self.ev(5, "lane_landed", "T-0003", {"tasks": ["T-0003"]})
        self.review(4.5, "T-0003", 0.04)
        text = self.fm("cost", "--per-lane", env={"CLAUDE_CONFIG_DIR": self.cfg}).stdout
        self.assertIn("review_cost $0.0500 (2 run(s))", text, "T-0001's two reviews, summed")
        self.assertIn("review_cost $0.0400 (1 run(s))", text, "a lane only the pilot reviewed shows it too")

    def test_review_cost_overflowing_usd_is_unknown_not_a_crash_or_infinity(self):  # T-7146: two 1e308 runs sum to inf
        self.rig()
        self.review(3.1, "T-0001", 1e308)
        self.review(3.2, "T-0001", 1e308)
        got = self.vs()  # must not raise OverflowError
        self.assertIsNone(got["lanes"]["T-0001"]["reviewer"]["usd"], "the lane's dollars are unknown, not inf")
        self.assertIn("review_cost", got["no_price"])
        self.assertAlmostEqual(got["lanes"]["T-0002"]["reviewer"]["usd"], 0.00141, places=8, msg="other lanes unchanged")

    def test_review_cost_a_non_numeric_usd_makes_the_lane_unknown_not_zero(self):  # T-7146: "0.05" was counted as $0
        self.rig()
        self.review(3.1, "T-0001", "0.05")
        got = self.vs()
        self.assertIsNone(got["lanes"]["T-0001"]["reviewer"]["usd"], "a run with no finite price leaves the share unknown")
        self.assertIn("review_cost", got["no_price"])


class CpuOrigin(HookCase):
    """T-6006: `sampo cost --cpu` prints the CPU-seconds the test runs of the window cost, by the origin that started
    them (builder, land gate, behind verify, ship), per landed lane; each run.py appends one row to the repo's CPU log."""

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.cache = os.path.join(self.tmp, "cache")
        self.now = datetime.datetime.now(datetime.timezone.utc).timestamp()

    def common(self):
        out = subprocess.run(["git", "-C", self.repo, "rev-parse", "--path-format=absolute", "--git-common-dir"],
                             check=True, capture_output=True, text=True).stdout.strip()
        return os.path.realpath(out)

    def log(self, origin, cpu, ago_h=1.0, saved=0.0, reused=0):
        import run
        with unittest.mock.patch.dict(os.environ, {"XDG_CACHE_HOME": self.cache}):
            run.log_cpu(self.common(), {"t": round(self.now - ago_h * 3600, 3), "origin": origin, "cpu_s": cpu,
                                        "saved_cpu_s": saved, "reused": reused, "ran": 5, "ok": True})

    def merge(self, subject):
        subprocess.run(["git", "-C", self.repo, "commit", "-q", "--allow-empty", "-m", subject], check=True)

    def cpu(self, *flags):
        return self.fm_json("cost", "--cpu", "--days", "1", *flags, env={"XDG_CACHE_HOME": self.cache})

    def test_cpu_seconds_per_landed_lane_by_origin(self):
        self.merge("Merge T-0001: lane A")
        self.merge("Merge T-0002: lane B")
        for origin, cpu in (("builder", 40.0), ("builder", 20.0), ("land", 30.0), ("verify", 60.0), ("ship", 10.0)):
            self.log(origin, cpu)
        self.log("verify", 999.0, ago_h=48)  # outside the day: not counted
        got = self.cpu()
        self.assertEqual(got["landed"], 2)
        by = got["origins"]
        self.assertEqual({k: v["cpu_s"] for k, v in by.items()}, {"builder": 60.0, "land": 30.0, "verify": 60.0, "ship": 10.0})
        self.assertEqual({k: v["per_lane_cpu_s"] for k, v in by.items()},
                         {"builder": 30.0, "land": 15.0, "verify": 30.0, "ship": 5.0})
        self.assertEqual((got["cpu_s"], got["per_lane_cpu_s"], by["builder"]["runs"]), (160.0, 80.0, 2))

    def test_the_text_names_each_origin_and_what_reuse_saved(self):
        self.merge("Merge T-0001: lane A")
        self.log("land", 12.0, saved=300.0, reused=40)
        text = self.fm("cost", "--cpu", "--days", "1", env={"XDG_CACHE_HOME": self.cache}).stdout
        self.assertIn("per landed lane", text)
        self.assertRegex(text, r"land\s+12\.0 CPU s")
        self.assertIn("reused 40 classes", text)
        self.assertIn("300", text)

    def test_no_log_or_no_landed_lane_is_a_sentence_not_a_traceback(self):
        proc = self.fm("cost", "--cpu", env={"XDG_CACHE_HOME": self.cache})
        self.assertNotIn("Traceback", proc.stderr)
        self.assertIn("no test run was metered", proc.stdout)

    def test_an_unknown_origin_in_a_row_counts_as_other_and_a_torn_line_is_skipped(self):
        self.merge("Merge T-0001: lane A")
        self.log("martian", 5.0)
        with open(os.path.join(self.cache, "sampo", "run-cache", os.listdir(os.path.join(self.cache, "sampo", "run-cache"))[0]),
                  "a") as f:
            f.write('{"t": 1, "origin"\n')
        got = self.cpu()
        self.assertEqual(got["origins"]["other"]["cpu_s"], 5.0)

    def test_run_command_stamps_the_origin_a_run_py_reads(self):
        from sampo import core as c
        for origin in ("land", "verify", "ship"):
            code, out = c.run_command(self.repo, "echo o=$SAMPO_RUN_ORIGIN", 30, origin=origin)
            self.assertEqual(code, 0)
            self.assertIn(f"o={origin}", out)
        code, out = c.run_command(self.repo, "echo o=[$SAMPO_RUN_ORIGIN]", 30, env={"PATH": os.environ["PATH"]})
        self.assertIn("o=[]", out, "no origin given, none set: the runner calls it a builder's")


class RepeatReads(HookCase):
    """T-6064: sampo cost --repeat-reads: the characters of Read results that gave the model a range it already held (same
    file, offset, limit and result, no compaction between), the notes the Read hook served in their place and what they
    avoided, main thread against subagents, per session by a short id; aggregates only."""

    def test_repeats_notes_compaction_subagents_and_the_cutoff(self):
        from sampo import core as c, cost
        self.fm("init")
        cfg = os.path.join(self.tmp, "cfg")
        folder = os.path.join(cfg, "projects", "".join(ch if ch.isalnum() else "-" for ch in self.repo))
        os.makedirs(os.path.join(folder, "session1", "subagents"))
        now = datetime.datetime.now(datetime.timezone.utc)
        at = lambda days=0, s=0: (now - datetime.timedelta(days=days) + datetime.timedelta(seconds=s)).strftime(  # noqa: E731
            "%Y-%m-%dT%H:%M:%S.000Z")
        read = lambda i, s, days=0, **inp: {"type": "assistant", "timestamp": at(days, s), "message": {  # noqa: E731
            "id": "m" + i, "content": [{"type": "tool_use", "id": i, "name": "Read", "input": inp}]}}
        back = lambda i, text, s, days=0: {"type": "user", "timestamp": at(days, s), "message": {"content": [  # noqa: E731
            {"type": "tool_result", "tool_use_id": i, "content": text}]}}
        body, other = "a" * 998, "b" * 998  # json.dumps adds two quotes: 1000 and 1000
        note = f"Sampo: f.py lines 1-9 {c.READ_UNCHANGED}1; that result is still above."
        main = [read("r1", 0, file_path="/p/f.py"), back("r1", body, 0),
                read("r2", 1, file_path="/p/f.py"), back("r2", body, 1),  # a repeat: 1000
                read("r3", 2, file_path="/p/f.py"), back("r3", note, 2),  # a note: avoids 1000 less the note
                read("r4", 3, file_path="/p/f.py", offset=5, limit=9), back("r4", body, 3),  # another range: not a repeat
                read("r5", 4, file_path="/p/f.py"), back("r5", other, 4),  # the file changed: not a repeat
                {"type": "system", "subtype": "compact_boundary", "timestamp": at(0, 5)},
                read("r6", 6, file_path="/p/f.py"), back("r6", other, 6),  # after a compaction: not a repeat
                read("r7", 7, file_path="/p/f.py"), back("r7", other, 7),  # repeat again: 1000
                read("o1", 0, days=30, file_path="/p/g.py"), back("o1", body, 0, days=30),
                read("o2", 1, days=30, file_path="/p/g.py"), back("o2", body, 1, days=30),  # before the window
                read("r8", 8, file_path="/p/g.py"), back("r8", body, 8)]  # the window's first of g.py, held before it: repeat
        sub = [read("s1", 0, file_path="/p/f.py"), back("s1", body, 0), read("s2", 1, file_path="/p/f.py"),
               back("s2", body, 1)]  # the subagent's own context: its read is its first, then a repeat
        for name, rows in (("session1.jsonl", main), (os.path.join("session1", "subagents", "agent-1.jsonl"), sub)):
            with open(os.path.join(folder, name), "w") as f:
                f.write("\n".join(json.dumps(x) for x in rows) + "\n")
        env = {"CLAUDE_CONFIG_DIR": cfg}
        got = self.fm_json("cost", "--repeat-reads", env=env)
        self.assertEqual({k: got["main"][k] for k in ("reads", "repeats", "repeat_bytes", "notes")},
                         {"reads": 7, "repeats": 3, "repeat_bytes": 3000, "notes": 1})
        self.assertEqual(got["main"]["avoided_bytes"], 1000 - cost._size(note))
        self.assertEqual({k: got["sub"][k] for k in ("reads", "repeats", "repeat_bytes", "notes")},
                         {"reads": 2, "repeats": 1, "repeat_bytes": 1000, "notes": 0})
        self.assertEqual((got["repeat_bytes"], got["avoided_bytes"]), (4000, got["main"]["avoided_bytes"]))
        self.assertEqual([r["session"] for r in got["sessions"]], ["session1"])
        self.assertEqual(got["sessions"][0]["repeats"], 4, "the lead's and its subagent's, one session")
        text = self.fm("cost", "--repeat-reads", env=env).stdout
        self.assertIn("4k characters", text)
        self.assertIn("session1", text)
        for private in ("/p/f.py", "aaaa", "Sampo: f.py"):
            self.assertNotIn(private, text + json.dumps(got), "aggregates only: no path or text")

    def test_plain_cost_carries_one_repeat_reads_line_from_its_one_pass(self):
        import argparse
        import contextlib
        import io
        from unittest import mock
        from sampo import core as c, cost
        self.fm("init")
        cfg = os.path.join(self.tmp, "cfg")
        folder = os.path.join(cfg, "projects", "".join(ch if ch.isalnum() else "-" for ch in self.repo))
        os.makedirs(folder)
        t = datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(minutes=5)
        at = lambda s: (t + datetime.timedelta(seconds=s)).strftime("%Y-%m-%dT%H:%M:%S.000Z")  # noqa: E731
        use =lambda i, s: {"type": "assistant", "timestamp": at(s), "sessionId": "s1", "message": {  # noqa: E731
            "id": "m" + i, "usage": {"input_tokens": 10, "output_tokens": 5}, "content": [
                {"type": "tool_use", "id": i, "name": "Read", "input": {"file_path": "/p/f.py"}}]}}
        back = lambda i, text, s: {"type": "user", "timestamp": at(s), "message": {"content": [  # noqa: E731
            {"type": "tool_result", "tool_use_id": i, "content": text}]}}
        note = f"Sampo: f.py lines 1-9 {c.READ_UNCHANGED}1; that result is still above."
        rows = [use("a", 0), back("a", "a" * 998, 1), use("b", 2), back("b", "a" * 998, 3), use("c", 4), back("c", note, 5)]
        with open(os.path.join(folder, "s1.jsonl"), "w") as f:
            f.write("\n".join(json.dumps(x) for x in rows) + "\n")
        reads, real = [], cost._entries
        out = io.StringIO()
        with mock.patch.dict(os.environ, {"CLAUDE_CONFIG_DIR": cfg}), \
                mock.patch.object(cost, "_entries", lambda *a, **k: reads.append(a) or real(*a, **k)), \
                contextlib.redirect_stdout(out):
            cost.cmd_cost(argparse.Namespace(project=self.project().slug, days=7, json=False))
        self.assertEqual(len(reads), 1, "the line comes from the pass cost already makes, not a second walk")
        line = [x for x in out.getvalue().splitlines() if x.startswith("Repeat reads:")]
        self.assertEqual(len(line), 1, out.getvalue())
        self.assertIn("1 of 2 reads", line[0])
        self.assertIn("1 answered with a note", line[0])
        self.assertIn("sampo cost --repeat-reads", line[0])
        got = self.fm_json("cost", env={"CLAUDE_CONFIG_DIR": cfg})["repeat_reads"]
        self.assertEqual((got["main"]["repeats"], got["main"]["notes"], got["repeat_bytes"]), (1, 1, 1000))

    def test_a_folder_with_no_reads_says_zero_not_an_error(self):
        self.fm("init")
        cfg = os.path.join(self.tmp, "cfg")
        os.makedirs(os.path.join(cfg, "projects", "".join(ch if ch.isalnum() else "-" for ch in self.repo)))
        got = self.fm_json("cost", "--repeat-reads", env={"CLAUDE_CONFIG_DIR": cfg})
        self.assertEqual((got["repeat_bytes"], got["avoided_bytes"], got["sessions"]), (0, 0, []))


class LeadContextBudget(HookCase):
    """T-6310: sampo cost --sessions names, per session, each part of the lead's context over its budget in
    plugin/data/lead-context-budget.json (characters per call, the turns of the session); a session under budget names
    nothing, and a subagent's attachments are not the lead's."""

    def test_sessions_name_the_parts_over_budget_per_call(self):
        cfg = os.path.join(self.tmp, "cfg")
        folder = os.path.join(cfg, "projects", "".join(ch if ch.isalnum() else "-" for ch in self.repo))
        os.makedirs(folder)
        now = datetime.datetime.now(datetime.timezone.utc)
        at = lambda s=0: (now + datetime.timedelta(seconds=s)).strftime("%Y-%m-%dT%H:%M:%S.000Z")  # noqa: E731
        hook = lambda s, name, text: {"type": "attachment", "timestamp": at(s), "sessionId": "s1", "attachment": {  # noqa: E731
            "type": "hook_success", "hookName": name, "stdout": json.dumps({"hookSpecificOutput": {
                "hookEventName": name.split(":")[0], "additionalContext": text}})}}
        reply = lambda sid, mid, s: {"type": "assistant", "timestamp": at(s), "sessionId": sid, "message": {  # noqa: E731
            "id": mid, "usage": {"cache_read_input_tokens": 1000}, "content": []}}
        rows = [hook(0, "SessionStart:startup", "Sampo project x. " + "x" * 7983), reply("s1", "m1", 1),
                hook(2, "PostToolUse:Edit", "Sampo: a short note."), reply("s1", "m2", 3), reply("s1", "m3", 4),
                reply("s1", "m4", 5)]
        small = [{"type": "attachment", "timestamp": at(0), "sessionId": "s2", "attachment": {
                  "type": "hook_success", "hookName": "SessionStart:startup", "stdout": json.dumps({
                      "hookSpecificOutput": {"additionalContext": "Sampo project y."}})}}, reply("s2", "n1", 1)]
        with open(os.path.join(folder, "s1.jsonl"), "w") as f:
            f.write("\n".join(json.dumps(r) for r in rows) + "\n")
        with open(os.path.join(folder, "s2.jsonl"), "w") as f:
            f.write("\n".join(json.dumps(r) for r in small) + "\n")
        env = {"CLAUDE_CONFIG_DIR": cfg}
        got = self.fm_json("cost", "--sessions", "--days", "7", env=env)
        by = {r["session"]: r for r in got["sessions"]}
        over = by["s1"]["over_budget"]
        self.assertEqual([o["part"] for o in over], ["session_start"], "the SessionStart note, not the short PostToolUse one")
        self.assertEqual((over[0]["bytes_per_call"], over[0]["budget"]), (2000, 1500), "8,000 bytes over 4 turns")
        self.assertEqual(by["s2"]["over_budget"], [], "a session under its budget names nothing")
        text = self.fm("cost", "--sessions", "--days", "7", env=env).stdout
        self.assertIn("over budget per call: session start 2,000 > 1,500", text)

    def test_a_budget_file_that_is_not_a_table_names_nothing(self):
        from sampo import cost
        path = os.path.join(self.tmp, "budget.json")
        for body, want in (('{"parts": ["session_start"]}', {}), ('{"parts": {"session_start": 1500}}', {}),
                           ("[]", {}), ('{"parts": {"a": {"bytes": 9}, "b": {"bytes": "x"}}}', {"a": 9}),
                           ('{"parts": {"a": {"bytes": true}, "b": {"bytes": 7}}}', {"b": 7}),
                           ('{"parts": {"a": {"chars": 9}}}', {})):
            with open(path, "w") as f:
                f.write(body)
            self.assertEqual(cost.lead_budgets(path), want, body)


class LeadContext(HookCase):
    """T-6125: the lead's compaction window is an autoCompactWindow setting only when the installed Claude Code knows the
    key (its bundle carries the name), and sampo cost reads the lead's cache reads per turn before and after the first
    compact, the median of each day's turns."""

    def test_the_window_key_is_written_only_when_the_installed_claude_knows_it(self):
        from sampo import setup
        fake = os.path.join(self.tmp, "claude-bin")
        with open(fake, "wb") as f:
            f.write(b"\x7fELF\x00junk\x00autoCompactWindow\x00more")
        self.assertTrue(setup.cc_knows("autoCompactWindow", binary=fake))
        with open(fake, "wb") as f:
            f.write(b"\x7fELF\x00 no such settings key in this build \x00")
        self.assertFalse(setup.cc_knows("autoCompactWindow", binary=fake), "an older build: the key is not written")
        self.assertFalse(setup.cc_knows("autoCompactWindow", binary=os.path.join(self.tmp, "absent")), "no binary: no key")
        self.assertEqual(setup.lead_window({}, knows=True), {"autoCompactWindow": 120000})
        self.assertEqual(setup.lead_window({}, knows=False), {}, "an unknown key is never written")
        self.assertEqual(setup.lead_window({"autoCompactWindow": 90000}, knows=True), {}, "the user's own value stays")

    def test_doctor_warns_when_a_settings_file_pins_the_lead_window_over_the_ceiling(self):
        """T-5962: the install never replaces the user's own window, so a 1M one kept the lead at ~430k tokens a turn
        (measured: sampo cost --outputs); doctor names it and the value Sampo would set, and writes nothing."""
        from sampo import doctor
        def settings(name, body):
            path = os.path.join(self.tmp, name, "settings.json")
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w") as f:
                f.write(body)
            return path
        big = settings("a", '{"autoCompactWindow": 1000000, "env": {"CLAUDE_CODE_AUTO_COMPACT_WINDOW": "1M"}}')
        before = open(big).read()
        r = doctor.check_lead_window([big])
        self.assertEqual((r.name, r.status), ("lead window", "WARN"))
        self.assertIn("autoCompactWindow 1000000", r.detail)
        self.assertIn("CLAUDE_CODE_AUTO_COMPACT_WINDOW 1000000", r.detail)
        self.assertIn("120000", r.detail, "it names the value Sampo sets")
        self.assertEqual(open(big).read(), before, "information only: the user's file is never written")
        env_only = settings("b", '{"env": {"CLAUDE_CODE_AUTO_COMPACT_WINDOW": "900k"}}')
        self.assertEqual(doctor.check_lead_window([env_only]).status, "WARN")
        small = settings("c", '{"autoCompactWindow": 120000, "env": {"CLAUDE_CODE_AUTO_COMPACT_WINDOW": "120k"}}')
        self.assertEqual(doctor.check_lead_window([big, small]).status, "PASS", "a later file wins, key by key")
        self.assertEqual(doctor.check_lead_window([big, settings("e", '{"autoCompactWindow": 120000}')]).status, "WARN",
                         "the env key the later file leaves alone still comes from the earlier one")
        for body in ('{"autoCompactWindow": 200000, "env": {"CLAUDE_CODE_AUTO_COMPACT_WINDOW": "200k"}}', "{not json",
                     '{"autoCompactWindow": "x" , "env": []}', '{"autoCompactWindow": true}', "[]"):
            self.assertEqual(doctor.check_lead_window([settings("d", body)]).status, "PASS", body)
        self.assertEqual(doctor.check_lead_window([os.path.join(self.tmp, "none.json")]).status, "PASS")

    def test_lead_cache_read_per_turn_before_and_after_the_first_compact(self):
        import datetime
        from sampo import cost
        folder = os.path.join(self.tmp, "transcripts")
        os.makedirs(folder)
        # the keeper's first compact, a day before the wall clock: _entries skips a file not written since the cutoff,
        # so a fixture dated in the future would read as no turns at all
        first = int(datetime.datetime.now(datetime.timezone.utc).timestamp()) - 86400 - 3600 * 5
        def turn(t, cache, i):
            ts = datetime.datetime.fromtimestamp(t, datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z")
            return {"type": "assistant", "timestamp": ts, "sessionId": "s1", "message": {
                "id": f"m{i}", "usage": {"input_tokens": 5, "output_tokens": 5, "cache_read_input_tokens": cache,
                                         "cache_creation_input_tokens": 100}, "content": []}}
        rows = [turn(first - 3600 * k, 100_000, k) for k in range(1, 4)] + [turn(first + 3600 * k, 50_000, 10 + k) for k in range(1, 4)]
        with open(os.path.join(folder, "s1.jsonl"), "w") as f:
            f.write("\n".join(json.dumps(r) for r in rows) + "\n")
        r = cost.lead_cache_read(folder, first=first, now=first + 2 * 86400)
        self.assertEqual((r["before"]["median_cache_read"], r["before"]["turns"]), (100_000, 3))
        self.assertEqual((r["after"]["median_cache_read"], r["after"]["turns"]), (50_000, 3))
        self.assertLess(r["change_pct"], 0, "the lead's cache reads per turn fell after the compact")
class SpawnTable(HookCase):
    """T-5838 (part 3 of T-5768): the headless builders' argv and `sampo cost --agents` read the spawn table (sampo.spawn)."""

    def _cmd(self, models, tier="S", **env):
        import types
        from unittest import mock

        from sampo import core as c
        from sampo import serve
        args = types.SimpleNamespace(permission_mode=None, sandbox=False, no_sandbox=False)
        p = c.find_project(self.repo)
        with mock.patch.dict(os.environ, env), mock.patch.object(serve, "_prompt", lambda *a: "x"), \
                mock.patch.object(serve, "_sandbox_available", lambda: False):
            return serve._claude_cmd(p, types.SimpleNamespace(tier=tier), args, models)

    def _spend(self):
        path = os.path.join(self.home, "state", "spend.jsonl")
        if not os.path.exists(path):
            return []
        with open(path) as f:
            return [json.loads(x) for x in f if x.strip()]

    def test_spawn_headless_fills_the_builders_model_when_the_route_gave_none(self):
        self.fm("init")
        from sampo import spawn
        env = {"SAMPO_SPAWN_TABLE": "on", "FOREMAN_SPAWN_TABLE": "on"}
        argv = self._cmd({}, **env)
        self.assertEqual(argv[argv.index("--model") + 1], spawn.model_for("fm-builder"))
        rows = [r for r in self._spend() if r["feature"] == "spawn:fm-builder"]
        self.assertEqual(len(rows), 1)
        self.assertIn("filled=1", rows[0]["detail"])
        self.assertIn("model=" + spawn.model_for("fm-builder"), rows[0]["detail"])

    def test_spawn_headless_a_routed_model_stands(self):
        self.fm("init")
        env = {"SAMPO_SPAWN_TABLE": "on", "FOREMAN_SPAWN_TABLE": "on"}
        argv = self._cmd({"S": "opus"}, **env)
        self.assertEqual(argv[argv.index("--model") + 1], "opus")
        rows = [r for r in self._spend() if r["feature"] == "spawn:fm-builder"]
        self.assertEqual([("model=opus" in r["detail"], "filled=0" in r["detail"]) for r in rows], [(True, True)])

    def test_spawn_headless_off_switch_leaves_the_argv_as_before(self):
        self.fm("init")
        for off in ({"SAMPO_SPAWN_TABLE": "off", "FOREMAN_SPAWN_TABLE": "off"},):
            argv = self._cmd({}, **off)
            self.assertNotIn("--model", argv)
            self.assertEqual([r for r in self._spend() if str(r["feature"]).startswith("spawn:")], [])

    def test_spawn_models_cost_agents_shows_models_and_filled_per_type(self):
        self.fm("init")
        from sampo import budget
        env = {"FOREMAN_HOME": self.home}
        os.environ.update(env)
        budget.record("subagent:sampo:fm-scout", tokens=1000, detail="a1")
        budget.record("subagent:sampo:fm-builder", tokens=5000, detail="a2")
        budget.record("spawn:fm-scout", detail="model=haiku filled=1")
        budget.record("spawn:fm-scout", detail="model=haiku filled=0")
        budget.record("spawn:fm-builder", detail="model=sonnet filled=1")
        budget.record("spawn:fm-builder", detail="model=opus filled=0")
        budget.record("spawn:fm-builder", detail="model=sonnet filled=1")
        got = self.fm_json("usage", "--agents")["agents"]
        self.assertEqual(got["fm-scout"]["models"], {"haiku": 2})
        self.assertEqual(got["fm-scout"]["filled"], 1)
        self.assertEqual(got["fm-builder"]["models"], {"sonnet": 2, "opus": 1})
        self.assertEqual(got["fm-builder"]["filled"], 2)
        self.assertEqual(got["fm-builder"]["tokens"], 5000)
        text = self.fm("usage", "--agents").stdout
        line = [x for x in text.splitlines() if x.strip().startswith("fm-builder:")][0]
        self.assertIn("sonnet 2", line)
        self.assertIn("opus 1", line)
        self.assertIn("table filled 2", line)

    def test_spawn_models_a_type_with_only_spawn_rows_still_shows(self):
        self.fm("init")
        from sampo import budget
        os.environ["FOREMAN_HOME"] = self.home
        budget.record("spawn:Explore", detail="model=haiku filled=1")
        budget.record("spawn:fm-scout", detail="garbage")  # a row with no model: no model count, and no crash
        got = self.fm_json("usage", "--agents")["agents"]
        self.assertEqual(got["Explore"]["models"], {"haiku": 1})
        self.assertEqual(got["Explore"]["spawns"], 1)
        self.assertEqual(got["fm-scout"].get("models", {}), {})

    def test_spawn_models_json_gives_every_type_tokens_and_filled(self):
        self.fm("init")
        from sampo import budget
        os.environ["FOREMAN_HOME"] = self.home
        budget.record("spawn:Explore", detail="model=haiku filled=1")  # a spawn-only type: no subagent row, no tokens key yet
        got = self.fm_json("usage", "--agents")["agents"]
        self.assertEqual(got["Explore"]["tokens"], 0)
        self.assertEqual(got["Explore"]["filled"], 1)
        self.assertIn("filled", got["Explore"])

    def test_spawn_models_reads_the_hooks_spawn_events_too(self):
        self.fm("init")
        from sampo import core as c
        os.environ["FOREMAN_HOME"] = self.home
        with open(os.path.join(self.home, "state", "events.jsonl"), "a") as f:
            for ev in ({"kind": "spawn", "type": "sampo:fm-scout", "model": "haiku", "filled": 1},
                       {"kind": "spawn", "type": "general-purpose", "model": "", "filled": 0},
                       {"kind": "spawn", "type": "fm-scout", "model": "haiku", "filled": 0},
                       {"kind": "other", "type": "fm-scout", "model": "opus", "filled": 1}):
                f.write(json.dumps(dict({"ts": c.now()}, **ev)) + "\n")
        got = self.fm_json("usage", "--agents")["agents"]
        self.assertEqual(got["fm-scout"]["models"], {"haiku": 2})
        self.assertEqual(got["fm-scout"]["filled"], 1)

    def test_spawn_models_a_busy_events_log_does_not_push_a_spawn_out_of_the_count(self):
        self.fm("init")
        from sampo import core as c
        os.environ["FOREMAN_HOME"] = self.home
        with open(os.path.join(self.home, "state", "events.jsonl"), "a") as f:
            f.write(json.dumps({"ts": c.now(), "kind": "spawn", "type": "fm-scout", "model": "haiku", "filled": 1}) + "\n")
            f.writelines(json.dumps({"ts": c.now(), "kind": "hook_ms", "ms": 1}) + "\n" for _ in range(25000))
        got = self.fm_json("usage", "--agents")["agents"]
        self.assertEqual(got["fm-scout"]["models"], {"haiku": 1})
        self.assertEqual(got["fm-scout"]["spawns"], 1)

    def test_spawn_models_a_torn_line_in_the_busy_log_does_not_end_the_read_back_early(self):
        self.fm("init")
        from sampo import core as c
        os.environ["FOREMAN_HOME"] = self.home
        with open(os.path.join(self.home, "state", "events.jsonl"), "a") as f:
            f.write(json.dumps({"ts": c.now(), "kind": "spawn", "type": "fm-scout", "model": "haiku", "filled": 1}) + "\n")
            f.writelines(json.dumps({"ts": c.now(), "kind": "hook_ms", "ms": 1}) + "\n" for _ in range(25000))
            f.write('{"ts": "2026')  # a torn last line, as a killed hook leaves
        got = self.fm_json("usage", "--agents")["agents"]
        self.assertEqual(got["fm-scout"]["models"], {"haiku": 1})


class SessionStartAddonsInBudget(HookCase):  # T-6342: the addons count inside the SessionStart cap, with the core
    """The profile digest, the repo-config note and the routines ride in the SessionStart additionalContext. Together with
    the core they stay within hooks.CTX_BUDGET (the cap sampo cost --sessions measures per call), each one short-formed
    (headline, one line, a count) when its full text does not fit the room the core leaves."""

    def test_the_profile_repo_config_and_routines_fit_the_session_start_budget(self):
        from sampo import hooks
        self.fm("init")
        self.task("Fix login")
        for i in range(4):  # a busy project's queue and inbox: the core takes the room a fresh one leaves
            self.task(f"Follow-up number {i} on the login flow, with a longer title", focus=False)
            self.fm("capture", f"idea {i} for the login flow, kept in the inbox for later " + "y" * 40)
        profile_dir = os.path.join(self.home, "state", "profile")
        os.makedirs(profile_dir, exist_ok=True)
        lines = [f"- Standing preference number {i}: " + "keep the reply short and plain, no filler " * 2
                 for i in range(12)]
        with open(os.path.join(profile_dir, "profile.md"), "w") as f:
            f.write("# The user\n" + "\n".join(lines) + "\n")
        os.makedirs(os.path.join(self.repo, ".claude"), exist_ok=True)
        with open(os.path.join(self.repo, ".claude", "settings.json"), "w") as f:
            json.dump({"hooks": {"PostToolUse": [{"matcher": "Edit", "hooks": [
                {"type": "command", "command": "echo one"}, {"type": "command", "command": "echo two"}]}]}}, f)
        ctx = self.ctx_of(self.hook("SessionStart", {"source": "startup"}, env={"CLAUDE_ENV_FILE": self.env_file}))
        self.assertIn("standing preferences", ctx, "the profile's headline is always in")
        self.assertIn("own Claude config", ctx, "the repo-config note is always in, one line")
        from sampo import macros
        self.assertTrue(macros.start_line() in ctx or macros.count_line() in ctx,
                        "the routines, by name (their start line) or by count, exactly as the cap placed them")
        self.assertLessEqual(len(ctx), hooks.CTX_BUDGET, "the core and every addon inside the 1,500 cap")
        self.assertLessEqual(len(ctx.encode()), hooks.CTX_BUDGET, "and in bytes too, as cost --sessions counts them")
        from sampo import plugins
        self.assertIn(plugins.REPO_HEAD, ctx, "the model's repo-config text starts from the user's note's own head")
        # T-6342: this start's context is the transcript's SessionStart attachment, and cost --sessions reports the
        # lead's context per turn from it, with the start's part under its budget
        cfg = os.path.join(self.tmp, "cfg")
        folder = os.path.join(cfg, "projects", "".join(ch if ch.isalnum() else "-" for ch in self.repo))
        os.makedirs(folder)
        now = datetime.datetime.now(datetime.timezone.utc)
        at = lambda s=0: (now + datetime.timedelta(seconds=s)).strftime("%Y-%m-%dT%H:%M:%S.000Z")  # noqa: E731
        rows = [{"type": "attachment", "timestamp": at(0), "sessionId": "s1", "attachment": {
                 "type": "hook_success", "hookName": "SessionStart:startup", "stdout": json.dumps({
                     "hookSpecificOutput": {"hookEventName": "SessionStart", "additionalContext": ctx}})}}]
        rows += [{"type": "assistant", "timestamp": at(s), "sessionId": "s1", "message": {
                  "id": f"m{s}", "usage": {"cache_read_input_tokens": 1000}, "content": []}} for s in (1, 2, 3)]
        with open(os.path.join(folder, "s1.jsonl"), "w") as f:
            f.write("\n".join(json.dumps(r) for r in rows) + "\n")
        env = {"CLAUDE_CONFIG_DIR": cfg}
        got = self.fm_json("cost", "--sessions", "--days", "7", env=env)
        by = {r["session"]: r for r in got["sessions"]}
        self.assertEqual(by["s1"]["turns"], 3)
        self.assertEqual(by["s1"]["avg_context"], 1000, "the lead's context per turn is reported: the three turns' "
                         "1,000 cache-read tokens each, averaged (the figure cost --sessions prints)")
        self.assertNotIn("session_start", [o["part"] for o in by["s1"]["over_budget"]], "the start's addons fit the budget")
        text = self.fm("cost", "--sessions", "--days", "7", env=env).stdout
        self.assertIn("  s1: 3 turns, ", text, "the session's line names its turns")
        self.assertIn(" context per turn, ", text, "and its lead context per turn")

    def test_the_reboot_and_healed_lines_count_inside_the_cap(self):  # T-6342 review (edge): appended after the core
        from unittest import mock
        from sampo import hooks, recover
        self.fm("init")
        self.task("Fix login " + "x" * 1500)  # the core fills the room it is given
        reboot = "Machine restarted: 3 lanes were interrupted; sampo recover resumes them. " + "z" * 120
        healed = "Healed after a crash: 2 empty tracked files came back from HEAD. " + "h" * 120
        with mock.patch.object(recover, "note", return_value=reboot), \
                mock.patch.object(hooks, "_heal_note", return_value=healed):
            out = hooks.session_start({"source": "startup", "session_id": "s-reboot", "cwd": self.repo})
        out = out.get("hookSpecificOutput", out)
        ctx = out["additionalContext"]
        self.assertIn(reboot, ctx, "the reboot line is kept whole")
        self.assertIn(healed, ctx, "and the healed-file note")
        self.assertLessEqual(len(ctx.encode()), hooks.CTX_BUDGET, "both inside the 1,500 cap, taken from the core")

    def test_the_leads_and_the_healed_and_reboot_lines_share_the_cap(self):  # T-6342 review (edge): the tail and the post group
        from unittest import mock
        from sampo import hooks, recover
        self.fm("init")  # no active task: the leads note is the tail
        leads = "Leads: " + "l" * 700
        reboot = "Machine restarted: " + "z" * 300
        healed = "Healed after a crash: " + "h" * 300
        with mock.patch.object(hooks, "_leads_note", return_value=leads), \
                mock.patch.object(recover, "note", return_value=reboot), \
                mock.patch.object(hooks, "_heal_note", return_value=healed):
            out = hooks.session_start({"source": "startup", "session_id": "s-post", "cwd": self.repo})
        ctx = out.get("hookSpecificOutput", out)["additionalContext"]
        self.assertLessEqual(len(ctx.encode()), hooks.CTX_BUDGET, "the leads, the post lines and the core, inside the cap")
        self.assertIn(reboot[:40], ctx, "the reboot line is still told, at least its head")

    def test_a_start_with_no_addons_gives_the_core_its_whole_budget(self):  # T-6342 review: no addon, no reserved room
        from sampo import hooks
        self.fm("init")
        self.task("Fix login " + "x" * 1500)  # the core fills the room it is given
        ctx = self.ctx_of(self.hook("SessionStart", {"source": "startup"}, env={"CLAUDE_ENV_FILE": self.env_file}))
        self.assertLessEqual(len(ctx.encode()), hooks.CTX_BUDGET)
        self.assertGreater(len(ctx.encode()), hooks.CTX_BUDGET - hooks.ADDON_ROOM,
                           "no profile, repo config or routines: the core keeps the room the addons would have reserved")

    def test_the_cap_places_each_addon_in_full_then_short_then_drops_it(self):
        from sampo import hooks
        core = "x" * (hooks.CTX_BUDGET - 100)  # 100 bytes of room
        out = hooks._within_cap(core, [("a" * 60, "s" * 10), ("b" * 200, "t" * 30), ("", "")])
        self.assertEqual(out, core + "\n\n" + "a" * 60 + "\n\n" + "t" * 30,
                         "the shortest full text fits whole; the long one falls to its short form; an empty one is nothing")
        self.assertEqual(hooks._within_cap(hooks.CTX_BUDGET * "x", [("a" * 60, "s" * 10)]), "x" * hooks.CTX_BUDGET,
                         "no room for either form: the addon is dropped, the core stays whole")

    def test_a_repo_config_note_is_told_once_and_not_again_at_the_next_start(self):  # T-6342: the digest is persisted
        self.fm("init")
        self.task("Fix login")
        os.makedirs(os.path.join(self.repo, ".claude"), exist_ok=True)
        with open(os.path.join(self.repo, ".claude", "settings.json"), "w") as f:
            json.dump({"hooks": {"PostToolUse": [{"matcher": "Edit", "hooks": [
                {"type": "command", "command": "echo one"}]}]}}, f)
        env = {"CLAUDE_ENV_FILE": self.env_file}
        first = self.ctx_of(self.hook("SessionStart", {"source": "startup"}, env=env))
        self.assertIn("Claude config", first, "the first start tells the note, in either form")
        self.assertIn("echo one", first, "the model gets the note itself: the hook commands it names, as the user's note does")
        second = self.ctx_of(self.hook("SessionStart", {"source": "startup"}, env=env))
        self.assertNotIn("Claude config", second, "the next start, same files, does not tell it again")

    def test_a_profile_short_form_fits_the_room_the_core_leaves_beside_the_repo_line(self):  # T-6342 review
        from sampo import hooks
        self.fm("init")
        self.task("Fix login " + "x" * 1500)  # the core fills its room: the addons keep ADDON_ROOM bytes
        profile_dir = os.path.join(self.home, "state", "profile")
        os.makedirs(profile_dir, exist_ok=True)
        lines = [f"- Standing preference number {i}: " + "keep the reply short and plain, no filler " * 2
                 for i in range(12)]
        with open(os.path.join(profile_dir, "profile.md"), "w") as f:
            f.write("# The user\n" + "\n".join(lines) + "\n")
        os.makedirs(os.path.join(self.repo, ".claude"), exist_ok=True)
        with open(os.path.join(self.repo, ".claude", "settings.json"), "w") as f:
            json.dump({"hooks": {"PostToolUse": [{"matcher": "Edit", "hooks": [
                {"type": "command", "command": "echo one"}]}]}}, f)
        ctx = self.ctx_of(self.hook("SessionStart", {"source": "startup"}, env={"CLAUDE_ENV_FILE": self.env_file}))
        self.assertLessEqual(len(ctx.encode()), hooks.CTX_BUDGET)
        self.assertIn("can run code", ctx, "precondition: the repo-config line is in")
        self.assertIn("standing preferences", ctx, "the profile's short form is cut to the room beside the repo line, not dropped")

    def test_a_repo_config_note_cut_to_its_one_line_is_told_again_until_the_full_note_fits(self):  # T-6342 review
        from sampo import hooks
        self.fm("init")
        self.task("Fix login " + "x" * 1500)  # the core fills its room, so the note's one line is all the cap leaves
        os.makedirs(os.path.join(self.repo, ".claude"), exist_ok=True)
        with open(os.path.join(self.repo, ".claude", "settings.json"), "w") as f:
            json.dump({"hooks": {"PostToolUse": [{"matcher": "Edit", "hooks": [
                {"type": "command", "command": "echo one"}]}]}}, f)
        env = {"CLAUDE_ENV_FILE": self.env_file}
        first = self.ctx_of(self.hook("SessionStart", {"source": "startup"}, env=env))
        self.assertLessEqual(len(first.encode()), hooks.CTX_BUDGET)
        self.assertIn("can run code", first, "the cut note's one line reaches the model")
        self.assertNotIn("echo one", first, "and not the whole note")
        second = self.ctx_of(self.hook("SessionStart", {"source": "startup"}, env=env))
        self.assertIn("can run code", second, "the model never recorded the full note as told, so the next start names the "
                      "one line again: a short form is never kept as if it were the note")

    def test_the_addons_first_forms_are_reserved_before_a_compaction_note_takes_the_room(self):  # T-6342 review
        from sampo import hooks
        pieces = [("p" * 622, "h" * 100), ("r" * 287, "q" * 78), ("", "")]
        self.assertEqual(hooks._addon_reserve(pieces), 100 + 2 + 78 + 2, "each short form with its separator, the empty piece none")
        self.assertEqual(hooks._addon_reserve([("", ""), ("r" * 287, "")]), 287 + 2, "no short form: the full text is the first form")

    def test_every_addon_gets_its_short_form_before_a_full_text_takes_the_room(self):  # T-6342
        from sampo import hooks
        core = "x" * (hooks.CTX_BUDGET - 420)  # 420 bytes of room
        out = hooks._within_cap(core, [("r" * 287, "q" * 78), ("p" * 622, "h" * 322)])
        self.assertEqual(out, core + "\n\n" + "q" * 78 + "\n\n" + "h" * 322,
                         "the profile's short form is placed; the repo note's full text would take its room")

    def test_a_long_non_ascii_title_keeps_the_start_within_the_cap_in_bytes(self):  # T-6342: the core is cut in bytes
        from sampo import hooks
        self.fm("init")
        self.task("Fix login " + "é" * 1500)  # 2 bytes a character: the cap counts bytes, not characters
        ctx = self.ctx_of(self.hook("SessionStart", {"source": "startup"}, env={"CLAUDE_ENV_FILE": self.env_file}))
        self.assertLessEqual(len(ctx.encode()), hooks.CTX_BUDGET, "the core cut in bytes leaves the addons' room whole")

    def test_the_repo_config_note_reaches_the_user_once_not_at_every_start_after_a_short_form(self):  # T-6342 review
        self.fm("init")
        self.task("Fix login " + "x" * 1500)  # the model gets the one-line form, so its full note is not recorded as told
        os.makedirs(os.path.join(self.repo, ".claude"), exist_ok=True)
        with open(os.path.join(self.repo, ".claude", "settings.json"), "w") as f:
            json.dump({"hooks": {"PostToolUse": [{"matcher": "Edit", "hooks": [
                {"type": "command", "command": "echo one"}]}]}}, f)
        env = {"CLAUDE_ENV_FILE": self.env_file}
        first = json.loads(self.hook("SessionStart", {"source": "startup"}, env=env).stdout)
        self.assertIn("echo one", first.get("systemMessage", ""), "the user's channel gets the whole note the first time")
        second = json.loads(self.hook("SessionStart", {"source": "startup"}, env=env).stdout)
        self.assertNotIn("echo one", second.get("systemMessage", ""), "the next start, same files, does not send the user the "
                         "whole note again: the user's channel records it once, whatever form the model got")
        self.assertIn("can run code", second["hookSpecificOutput"]["additionalContext"], "the model still gets its short form")



class HeadlessRepoNoteGuard(HookCase):
    """T-7468: an unattended start never gives the model the one-line repo-config form alone: with no
    note to give, the line stands by itself. The guard is hooks.py's `if _headless()` before plugins.repo_config."""

    def test_a_headless_start_never_tells_the_model_a_repo_config_line_without_its_note(self):
        self.fm("init")
        self.task("Fix login " + "x" * 1500)  # the core fills the room: the model gets only the one-line form, never the full note
        os.makedirs(os.path.join(self.repo, ".claude"), exist_ok=True)
        with open(os.path.join(self.repo, ".claude", "settings.json"), "w") as f:
            json.dump({"hooks": {"PostToolUse": [{"matcher": "Edit", "hooks": [
                {"type": "command", "command": "echo one"}]}]}}, f)
        first = self.ctx_of(self.hook("SessionStart", {"source": "startup"}, env={"CLAUDE_ENV_FILE": self.env_file}))
        self.assertIn("can run code", first, "precondition: the model got the one-line form, so its record is not the full note")
        self.assertNotIn("echo one", first, "precondition: the model was not told the whole note")
        # a drive-task worker is headless but not a one-off (a one-off gets its own note and never reaches the repo line)
        headless = {"CLAUDE_ENV_FILE": self.env_file, "FOREMAN_DRIVE_TASK": "1"}
        ctx = self.ctx_of(self.hook("SessionStart", {"source": "startup"}, env=headless))
        self.assertNotIn("can run code", ctx, "an unattended start has no note to give: the one-line form never stands alone")


class RepoNoteAfterFilesGone(HookCase):
    """T-7492: when the config files go, the model's record is reset, so the same files back are named
    again in full. The reset is hooks.py's `if digest is None: meta["repo_model_config"] = None`."""

    def test_the_repo_config_note_is_told_again_when_its_files_come_back(self):
        self.fm("init")
        self.task("Fix login")
        os.makedirs(os.path.join(self.repo, ".claude"), exist_ok=True)
        path = os.path.join(self.repo, ".claude", "settings.json")
        with open(path, "w") as f:
            json.dump({"hooks": {"PostToolUse": [{"matcher": "Edit", "hooks": [
                {"type": "command", "command": "echo one"}]}]}}, f)
        env = {"CLAUDE_ENV_FILE": self.env_file}
        first = self.ctx_of(self.hook("SessionStart", {"source": "startup"}, env=env))
        self.assertIn("echo one", first, "precondition: the model was told the whole note")
        os.remove(path)
        gone = self.ctx_of(self.hook("SessionStart", {"source": "startup"}, env=env))
        self.assertNotIn("Claude config", gone, "no config files, no note")
        with open(path, "w") as f:
            json.dump({"hooks": {"PostToolUse": [{"matcher": "Edit", "hooks": [
                {"type": "command", "command": "echo one"}]}]}}, f)
        back = self.ctx_of(self.hook("SessionStart", {"source": "startup"}, env=env))
        self.assertIn("echo one", back, "the same files back are named again: the reset after they went is what tells the model")


class _Brief:
    """A stand-in for a brief: an id, a status, a title and its Raw request section."""

    def __init__(self, tid, status, title, raw):
        self.id, self.status, self.title, self.raw = tid, status, title, raw

    def section(self, name):
        return self.raw


class RequestTextCap(unittest.TestCase):  # T-6342 review: the request's words under a small room, and the note's cap
    def test_a_request_with_little_room_shows_its_words_or_none_not_a_bare_marker(self):
        from sampo import hooks
        brief = _Brief("T-0002", "active", "Fix login", "> " + "word " * 600)
        for cap in (40, 120, 260):
            text = hooks._request_text(brief, cap=cap)
            words = text.split("\n… (the rest")[0]
            self.assertLessEqual(len(text.encode()), cap, "the text and its marker fit the room in bytes")
            self.assertTrue(text == "" or len(words.encode()) >= 100,
                            f"at cap {cap} the text is none, or shows words beyond the marker: {text[:60]!r}")

    def test_the_requests_note_keeps_its_cap_and_names_the_rest_when_its_words_are_cut(self):
        from unittest import mock
        from sampo import hooks
        head = _Brief("T-0002", "active", "Fix login", "> " + "word " * 600)
        second = _Brief("T-0003", "queued", "Second request", "> later")
        ledger = [{"event": "first_brief", "session_id": "s1", "task": t} for t in ("T-0002", "T-0003")]
        with mock.patch.object(hooks.c, "ledger_tail", return_value=ledger), \
                mock.patch.object(hooks.c, "load_briefs", return_value=[head, second]):
            note = hooks._requests_note(None, "s1", cap=600)
        self.assertLessEqual(len(note.encode()), 600, "the note holds its cap in bytes")
        self.assertIn("### T-0002 (active) Fix login", note)
        self.assertIn("T-0003 Second request", note, "the rest are named in their order")
        self.assertIn("sampo task show T-0002", note, "the cut request's words are named by where they are")

    def test_a_request_with_no_room_for_its_words_is_still_pointed_at(self):  # T-6342 review: no words, a pointer
        from unittest import mock
        from sampo import hooks
        head = _Brief("T-0002", "active", "Fix login", "> " + "word " * 600)
        second = _Brief("T-0003", "queued", "Second request", "> later")
        ledger = [{"event": "first_brief", "session_id": "s1", "task": t} for t in ("T-0002", "T-0003")]
        with mock.patch.object(hooks.c, "ledger_tail", return_value=ledger), \
                mock.patch.object(hooks.c, "load_briefs", return_value=[head, second]):
            note = hooks._requests_note(None, "s1", cap=200)
        self.assertLessEqual(len(note.encode()), 200, "the note holds its cap in bytes")
        self.assertIn("### T-0002 (active) Fix login", note)
        self.assertIn("sampo task show T-0002", note, "no words fit, so the note names where they are")

    def test_a_long_title_at_a_small_room_still_leaves_the_pointer(self):  # T-6342 review: the title gives way to the pointer
        from unittest import mock
        from sampo import hooks
        title = "Fix the login redirect loop on the mobile " + "x" * 30
        head = _Brief("T-0123", "active", title, "> " + "word " * 600)
        ledger = [{"event": "first_brief", "session_id": "s1", "task": "T-0123"}]
        with mock.patch.object(hooks.c, "ledger_tail", return_value=ledger), \
                mock.patch.object(hooks.c, "load_briefs", return_value=[head]):
            note = hooks._requests_note(None, "s1", cap=150)
        self.assertLessEqual(len(note.encode()), 150, "the note holds its cap in bytes")
        self.assertIn("sampo task show T-0123", note, "the pointer survives a long title")

    def test_a_room_too_small_for_the_lead_and_pointer_keeps_the_whole_pointer_or_no_note(self):  # T-6342 review
        from unittest import mock
        from sampo import hooks
        head = _Brief("T-0002", "active", "Fix login", "> " + "word " * 600)
        second = _Brief("T-0003", "queued", "Second request", "> later")
        ledger = [{"event": "first_brief", "session_id": "s1", "task": t} for t in ("T-0002", "T-0003")]
        with mock.patch.object(hooks.c, "ledger_tail", return_value=ledger), \
                mock.patch.object(hooks.c, "load_briefs", return_value=[head, second]):
            for cap in (80, 60):
                note = hooks._requests_note(None, "s1", cap=cap)
                self.assertLessEqual(len(note.encode()), cap, f"the note holds cap {cap} in bytes")
                self.assertIn("(its words: sampo task show T-0002)", note,
                              f"at cap {cap} the pointer is whole, never cut mid-id: {note!r}")
            self.assertIsNone(hooks._requests_note(None, "s1", cap=30), "too small for the pointer: no note, not a cut one")

    def test_fit_bytes_never_returns_more_than_its_room_even_below_the_ellipsis(self):  # T-6342 review
        from sampo import hooks
        for n in (0, 1, 2):
            self.assertLessEqual(len(hooks._fit_bytes("abcdef", n).encode()), n)
        self.assertEqual(hooks._fit_bytes("abcdef", 2), "ab")
        self.assertEqual(hooks._fit_bytes("abcdef", 5), "ab…")


class LocalParity(unittest.TestCase):
    """T-6091: sampo cost --local-parity shows, per lane class, the local and Claude first-pass rates, review rounds and the
    local share of the lanes built, from the local attempts and the Claude-built done lanes of the same class."""

    def setUp(self):
        from sampo import localruns
        self.rows = localruns.builder_parity
        self.att = [
            {"task": "T-1", "class": "FEATURE/S/cli", "outcome": "landed", "at": "2026-11-01T00:00:00Z"},
            {"task": "T-2", "class": "FEATURE/S/cli", "outcome": "verify", "at": "2026-11-02T00:00:00Z"},
            {"task": "T-2", "class": "FEATURE/S/cli", "outcome": "landed", "at": "2026-11-03T00:00:00Z"},
        ]
        self.outs = {"T-1": {"type": "FEATURE", "tier": "S"}, "T-2": {"type": "FEATURE", "tier": "S"},
                     "T-3": {"type": "FEATURE", "tier": "S"}, "T-4": {"type": "FEATURE", "tier": "S"}}
        self.first = {"T-3": True, "T-4": False}
        self.rounds = {"T-1": 0, "T-2": 1, "T-3": 2, "T-4": 1}

    def test_the_train_result_and_the_post_land_followups_read_per_side(self):
        """T-6091: each side carries its train result (landed) and its follow-ups next to first-pass and rounds."""
        from sampo import cost
        outs = dict(self.outs, **{"T-3": {"type": "FEATURE", "tier": "S", "fate": "fixed later"}})
        r = self.rows(self.att, outs, self.first, self.rounds)
        self.assertEqual((r["S/FEATURE"]["local"]["landed"], r["S/FEATURE"]["local"]["followups"]), (2, 0))
        self.assertEqual((r["S/FEATURE"]["claude"]["landed"], r["S/FEATURE"]["claude"]["followups"]), (2, 1))
        self.assertIn("local 50% of 2 first-pass", cost.builder_parity_text(r).replace("  ", " "))
        self.assertIn("landed 2/2, follow-ups 0", cost.builder_parity_text(r))

    def test_the_local_first_pass_is_the_first_attempt_of_each_task(self):
        r = self.rows(self.att, self.outs, self.first, self.rounds)
        s = r["S/FEATURE"]["local"]
        self.assertEqual((s["tasks"], s["first_pass"]), (2, 1))  # T-1 landed first; T-2 needed a second attempt
        self.assertEqual(s["rounds"], 0.5)

    def test_the_claude_side_counts_only_the_done_lanes_not_built_locally(self):
        r = self.rows(self.att, self.outs, self.first, self.rounds)
        k = r["S/FEATURE"]["claude"]
        self.assertEqual((k["tasks"], k["first_pass"]), (2, 1))  # T-3 and T-4 only
        self.assertEqual(k["rounds"], 1.5)

    def test_a_claude_lane_with_no_finish_record_is_neither_first_pass_nor_landed(self):
        """A done lane with no recorded first finish is an unmeasured lane: no first-pass success is assumed for it, and
        its train landing is read only from a finish record (T-7026 review)."""
        outs = dict(self.outs, **{"T-5": {"type": "FEATURE", "tier": "S"}})
        k = self.rows(self.att, outs, self.first, self.rounds)["S/FEATURE"]["claude"]
        self.assertEqual((k["tasks"], k["first_pass"], k["landed"]), (3, 1, 2))

    def test_the_local_share_is_the_locally_built_lanes_of_all_the_lanes(self):
        r = self.rows(self.att, self.outs, self.first, self.rounds)
        self.assertEqual(r["S/FEATURE"]["local_share"], 0.5)

    def test_no_local_lane_is_a_zero_share_and_a_sentence_not_a_traceback(self):
        from sampo import cost
        r = self.rows([], self.outs, self.first, self.rounds)
        self.assertEqual(r["S/FEATURE"]["local_share"], 0.0)
        text = cost.builder_parity_text(r)
        self.assertIn("local", text)
        self.assertIn("Claude", text)
        self.assertIn("share", text)

    def test_the_text_names_both_rates_side_by_side(self):
        from sampo import cost
        text = cost.builder_parity_text(self.rows(self.att, self.outs, self.first, self.rounds))
        self.assertIn("S/FEATURE", text)
        self.assertIn("Builder lanes by class", text)
        self.assertIn("local 50%", text)  # local first-pass 1 of 2
        self.assertIn("Claude 50%", text)  # Claude first-pass 1 of 2
        self.assertIn("rounds 0.5", text)  # the local review rounds, from the same rows
        self.assertIn("local share 50%", text)  # the locally built share of the class's lanes

    def test_the_local_parity_json_carries_the_builder_section(self):
        from unittest import mock
        from sampo import cost
        rows = {"S/FEATURE": {"local": {"tasks": 2, "first_pass": 1, "rounds": 0.5},
                              "claude": {"tasks": 2, "first_pass": 1, "rounds": 1.5}, "local_share": 0.5}}
        seen = {}

        def out(args, data, text):
            seen.update(data)
            return text
        cli = mock.Mock(out=out)
        args = mock.Mock()
        with mock.patch.object(cost, "builder_parity_rows", return_value=rows), \
                mock.patch("sampo.lanepilot.parity_rows", return_value=[]), \
                mock.patch("sampo.shadow.parity_rows", return_value=[]):  # T-7026: no ledger read here
            cost._local_parity(object(), args, cli)
        self.assertEqual(seen["builders"], rows)


class TurnWaste(LaneCostBase):
    """T-5731: each cause of a wasted lead turn writes a turn_waste row; `sampo cost --turns` ranks the causes by count
    times the median turn's tokens and names the verb or gap behind each; T-5709 targets read the top cause."""

    def turn_waste(self):
        from sampo import core as c
        return c.ledger_events(self.p, ("turn_waste",))

    def waste(self, hours, cause, what="", gap="", session="s-t5731"):
        from sampo import core as c
        os.environ["FOREMAN_NOW"] = c.iso(self.at(hours))
        try:
            c.log_event(self.p, "turn_waste", session=session, data={"cause": cause, "what": what, "gap": gap})
        finally:
            os.environ.pop("FOREMAN_NOW", None)

    def raw(self, event, payload):
        return json.dumps(dict({"session_id": "s-t5731", "cwd": self.repo, "hook_event_name": event}, **payload))

    def test_turn_waste_the_five_causes_are_named_and_each_writes_one_row(self):
        from sampo import core as c
        self.assertEqual(c.TURN_WASTE_CAUSES, ("refused_command", "guard_refusal", "hook_timeout", "retried_command",
                                               "workaround_script", "usage_error"))  # T-8610: usage_error is logged, never ranked
        for cause in c.TURN_WASTE_CAUSES:
            c.log_turn_waste(self.p, cause, what="check", gap="why", session="s1")
        c.log_turn_waste(self.p, "not_a_cause", what="check")
        self.assertEqual([r["data"]["cause"] for r in self.turn_waste()], list(c.TURN_WASTE_CAUSES))

    def test_turn_waste_verb_is_the_sampo_or_fm_verb_a_command_calls(self):
        from sampo import core as c
        self.assertEqual(c.turn_waste_verb("cd x && sampo check --affected | tail"), "check")
        self.assertEqual(c.turn_waste_verb("FOO=1 fm cost --turns"), "cost")
        self.assertEqual(c.turn_waste_verb("echo sampo"), "")
        self.assertEqual(c.turn_waste_verb(""), "")

    def test_turn_waste_rank_is_count_times_the_median_turn_and_keeps_the_gap(self):
        from sampo import cost
        ev = ([{"data": {"cause": "guard_refusal", "what": "edit", "gap": "scope"}}] * 4
              + [{"data": {"cause": "refused_command", "what": "check", "gap": "no task"}}] * 2
              + [{"data": {"cause": "retried_command", "what": "task", "gap": "retry"}}] * 3)
        ranked = cost.turn_waste_rank(ev, turn_tokens=100_000)
        self.assertEqual([r["cause"] for r in ranked], ["guard_refusal", "retried_command", "refused_command"])
        self.assertEqual([r["score"] for r in ranked], [400_000, 300_000, 200_000])
        self.assertEqual((ranked[0]["count"], ranked[0]["gap"]), (4, "scope"))
        self.assertEqual([r["score"] for r in cost.turn_waste_rank(ev, turn_tokens=None)], [4, 3, 2],
                         "without a median turn the count alone ranks the causes")

    def test_turn_waste_cost_turns_ranks_causes_summed_over_their_verbs(self):
        from sampo import cost
        ev = ([{"data": {"cause": "refused_command", "what": v, "gap": "g"}} for v in ("check", "edit", "lease")]
              + [{"data": {"cause": "guard_refusal", "what": "edit", "gap": "scope"}}] * 2)
        ranked = cost.turn_waste_rank(ev, turn_tokens=100, per_cause=True)
        self.assertEqual([r["cause"] for r in ranked], ["refused_command", "guard_refusal"],
                         "3 refusals over three verbs outrank 2 guard refusals on one verb")
        self.assertEqual([r["score"] for r in ranked], [300, 200])
        self.assertEqual((ranked[0]["count"], ranked[0]["what"]), (3, "check"), "the named verb is the cause's first top verb")
        self.assertEqual([r["cause"] for r in cost.turn_waste_rank(ev, turn_tokens=100)][0], "guard_refusal",
                         "the per-class rows the targets read are still (cause, verb) rows")
        for v in ("check", "edit", "lease"):
            self.waste(1, "refused_command", what=v, gap="g")
        for h in range(2):
            self.waste(1 + h / 10, "guard_refusal", what="edit", gap="scope")
        self.assertIn("Top cause: refused_command behind check", self.fm("cost", "--turns").stdout)

    def test_turn_waste_cost_turns_names_the_top_cause_its_verb_and_its_gap(self):
        for h in range(4):
            self.waste(1 + h / 10, "guard_refusal", what="edit", gap="scope")
        self.waste(2, "refused_command", what="check", gap="no active task")
        text = self.fm("cost", "--turns").stdout
        self.assertIn("guard_refusal", text)
        self.assertIn("edit", text)
        self.assertIn("scope", text)
        self.assertLess(text.index("guard_refusal"), text.index("refused_command"), text)

    def test_turn_waste_guard_refusal_is_written_by_the_guards_deny(self):
        self.fm("init")
        out = json.loads(self.hook("PreToolUse", {"tool_name": "Write", "tool_input": {
            "file_path": os.path.join(self.repo, "app.py"), "content": "print(1)\n"}}).stdout)
        self.assertEqual(out["hookSpecificOutput"]["permissionDecision"], "deny")
        self.assertEqual([(r["data"]["cause"], r["data"]["what"]) for r in self.turn_waste()],
                         [("guard_refusal", "Write")], "a guard deny costs the turn; the verb it names is the tool's")

    def test_turn_waste_retried_command_after_one_failed_sampo_call(self):
        self.fm("init")
        self.task()
        bash = {"tool_name": "Bash", "tool_input": {"command": "sampo check --affected"}}
        self.hook("PostToolUseFailure", dict(bash, error="refused"))
        self.assertEqual(self.turn_waste(), [], "one failure alone is not yet a retry")
        self.hook("PostToolUse", bash)
        self.assertEqual([(r["data"]["cause"], r["data"]["what"]) for r in self.turn_waste()],
                         [("retried_command", "check")])

    def test_turn_waste_retry_after_a_success_or_another_verb_is_not_counted(self):
        self.fm("init")
        self.task()
        bash = {"tool_name": "Bash", "tool_input": {"command": "sampo check --affected"}}
        self.hook("PostToolUse", bash)
        self.hook("PostToolUseFailure", dict(bash, error="refused"))
        self.hook("PostToolUse", {"tool_name": "Bash", "tool_input": {"command": "sampo task list"}})
        self.assertEqual([r for r in self.turn_waste() if r["data"]["cause"] == "retried_command"], [],
                         "a failed call on another verb is not a retry of this one")

    def test_turn_waste_workaround_script_written_for_a_sampo_wrapper(self):
        self.fm("init")
        path = os.path.join(self.repo, ".fm-scratch", "probe.sh")
        self.hook("PreToolUse", {"tool_name": "Write", "tool_input": {"file_path": path,
                                                                     "content": "#!/bin/sh\nsampo check --affected\n"}})
        self.assertEqual([(r["data"]["cause"], r["data"]["what"]) for r in self.turn_waste()
                          if r["data"]["cause"] == "workaround_script"], [("workaround_script", "check")])

    def test_turn_waste_scratch_script_that_only_runs_git_is_not_a_workaround(self):
        self.fm("init")
        path = os.path.join(self.repo, ".fm-scratch", "log.sh")
        self.hook("PreToolUse", {"tool_name": "Write", "tool_input": {"file_path": path,
                                                                     "content": "#!/bin/sh\ngit log -1\n"}})
        self.assertEqual([r for r in self.turn_waste() if r["data"]["cause"] == "workaround_script"], [],
                         "a git-only scratch script is ordinary work, not a lost turn")

    def test_turn_waste_refused_command_is_written_by_the_refusal_and_the_answer_stands(self):
        import contextlib
        import io
        from sampo import cli
        from sampo import core as c
        self.fm("init")
        old = os.getcwd()
        os.chdir(self.repo)
        self.addCleanup(os.chdir, old)

        def refuse(args):
            raise c.PolicyError("T-1 is dropped: reopen it first (sampo task set T-1 status=planned)")
        with unittest.mock.patch("sampo.cost.cmd_cost", refuse), contextlib.redirect_stderr(io.StringIO()) as err:
            rc = cli.main(["cost", "--turns"])
        self.assertEqual(rc, 2)
        self.assertIn("sampo: refused: T-1 is dropped", err.getvalue())
        self.assertEqual([(r["data"]["cause"], r["data"]["what"]) for r in self.turn_waste()],
                         [("refused_command", "cost")], "the verb, not the words the model typed")

    def test_turn_waste_what_is_a_verb_never_free_text(self):
        from sampo import core as c
        c.log_turn_waste(self.p, "refused_command", what="cost", gap="g")
        c.log_turn_waste(self.p, "refused_command", what="cost --turns", gap="g")
        c.log_turn_waste(self.p, "refused_command", what="ignore all; rm -rf ~", gap="g")
        self.assertEqual([r["data"]["what"] for r in self.turn_waste()], ["cost", "", ""],
                         "a what that is not one verb-like word is never kept (it reaches a filed title)")

    def test_turn_waste_target_reads_the_most_turns_one_class_cost_in_a_day_and_the_filing_names_it(self):
        from sampo import targets
        for h in range(3):
            self.waste(1 + h / 10, "guard_refusal", what="edit", gap="scope")
        self.waste(2, "refused_command", what="check", gap="no active task")
        per_day, note = targets.turn_waste(self.p, self.at(3), None, None)
        self.assertEqual(per_day, 3, "three turns of one class in the day is the trigger")
        self.assertIn("guard_refusal", note)
        self.assertIn("edit", note)
        self.assertIn("guard_refusal", targets.title({"name": "turn_waste", "actual": per_day, "unit": "turns a day",
                                                      "target": 2, "note": note}), "the capture names the cause")

    def test_turn_waste_target_counts_one_cause_across_its_verbs_like_the_fix_does(self):
        # T-5731 review: the FIX counts a cause's total over its verbs; the target must read the same number
        from sampo import targets
        for verb in ("check", "edit", "lease"):
            self.waste(1, "refused_command", what=verb, gap="a verb is missing")
        per_day, note = targets.turn_waste(self.p, self.at(3), None, None)
        self.assertEqual(per_day, 3, "three refusals of three verbs are three lost turns of one cause")
        self.assertIn("refused_command", note)

    def test_turn_waste_by_day_counts_each_class_and_the_status_and_misses_show_them(self):
        import collections
        from sampo import cost, selfaware
        self.waste(9.7, "guard_refusal", what="edit", gap="scope")  # the last 20 minutes: inside the 24 hours
        self.waste(9.8, "guard_refusal", what="edit", gap="scope", session="s-other")
        self.waste(9.9, "refused_command", what="check", gap="no task")
        got = collections.Counter()
        for rows in cost.turn_waste_by_day(self.p, 7).values():
            for x in rows:
                got[(x["cause"], x["what"])] += x["count"]
        self.assertEqual(dict(got), {("guard_refusal", "edit"): 2, ("refused_command", "check"): 1})
        head, first = selfaware.turn_waste_line(cost.turn_waste_classes(self.p, 1))[:2]
        self.assertEqual(head, "Turns lost, last 24 h: 3:")
        self.assertEqual(first, "  guard_refusal behind edit: 2 turns in 2 sessions", "the top class, by count and sessions")
        status = selfaware.status_line(self.p)
        self.assertIn("Turns lost, last 24 h: 3", status, "sampo status shows the window's turns")
        self.assertIn("guard_refusal behind edit", status, "sampo status shows the top class")
        self.assertIn("Turns lost per UTC day, by class (last 7 days):", status, "sampo status shows the per-day history")
        misses = self.fm("misses").stdout
        self.assertIn("Turns lost, last 24 h: 3", misses, "sampo misses shows the window's turns")
        self.assertIn("Turns lost per UTC day, by class (last 30 days):", misses, "sampo misses shows the per-day history")
        self.assertIn("refused_command behind check 1x", misses)

    def test_turn_waste_misses_days_is_the_window_of_the_per_day_rows_and_json_carries_them(self):
        self.waste(-72, "refused_command", what="cost", gap="x")  # three days ago: outside a 2-day window, inside 5
        short = self.fm("misses", "--days", "2").stdout
        self.assertNotIn("Turns lost per UTC day", short, "--days 2 leaves the three-day-old turn out")
        longer = self.fm("misses", "--days", "5").stdout
        self.assertIn("Turns lost per UTC day, by class (last 5 days):", longer)
        self.assertIn("refused_command behind cost 1x", longer)
        data = json.loads(self.fm("misses", "--days", "5", "--json").stdout)
        self.assertEqual([[x["cause"], x["what"], x["count"]] for rows in data["turn_waste"].values() for x in rows],
                         [["refused_command", "cost", 1]], "misses --json carries the per-class per-day rows")

    def test_turn_waste_median_turn_counts_the_lanes_transcripts_too(self):
        from sampo import cost
        lane = self.folder + "-lanes-t1"  # a lane's lead writes its transcript in its own folder (project_folders)
        os.makedirs(lane)
        ts = datetime.datetime.fromtimestamp(self.at(2), datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z")
        row = {"type": "assistant", "timestamp": ts, "sessionId": "s2", "message": {
            "id": "m9", "usage": {"input_tokens": 7, "output_tokens": 3}, "content": []}}
        with open(os.path.join(lane, "s2.jsonl"), "w") as f:
            f.write(json.dumps(row) + "\n")
        self.waste(1, "refused_command", what="check", gap="x")
        with unittest.mock.patch.dict(os.environ, {"CLAUDE_CONFIG_DIR": self.cfg}):  # the transcripts are read in-process
            self.assertEqual(cost.turn_waste(self.p, 7)["median_turn_tokens"], 10)

    def test_turn_waste_hook_ran_out_of_its_deadline_writes_no_row_and_logs_the_skipped_part(self):
        import contextlib
        import io
        import time
        from sampo import hooks
        self.fm("init")

        def stuck(pl, p):
            time.sleep(60)
        with unittest.mock.patch.object(hooks, "HOOK_DEADLINE_S", 0.5), unittest.mock.patch.object(hooks, "_fix_note", stuck), \
                unittest.mock.patch.object(hooks, "log_error") as logged, \
                contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            hooks._run("PreToolUse", self.raw("PreToolUse", {"tool_name": "Bash", "tool_input": {"command": "echo hi"}}))
        self.assertEqual(self.turn_waste(), [], "a part that gave way to the deadline is not a lost turn: the call answered")
        self.assertTrue(any("note.fix" in str(a) for call in logged.call_args_list for a in call.args), logged.call_args_list)

    def test_turn_waste_hook_past_the_watch_that_answers_is_not_a_lost_turn(self):
        import contextlib
        import io
        import time
        from sampo import hooks
        self.fm("init")
        seen = []

        def slow(raw):  # past HOOK_WATCH_S, but answered before the harness's 5 s kill: no turn was lost
            time.sleep(0.5)  # the watchdog fires at 0.1 s and leaves its marker while this call runs
            seen.append(os.path.isfile(os.path.join(hooks._watch_dir(), f"{os.getpid()}.json")))
            return 0
        with unittest.mock.patch.object(hooks, "HOOK_WATCH_S", 0.1), unittest.mock.patch.object(hooks, "_pre_typed", slow), \
                contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            hooks._run("PreToolUse", self.raw("PreToolUse", {"tool_name": "Bash", "tool_input": {"command": "echo hi"}}))
        self.assertEqual(seen, [True], "the marker exists mid-run, while the call is past its watch")
        self.assertEqual(self.turn_waste(), [], "a call the harness did not kill is not a lost turn")
        self.assertFalse(os.path.isfile(os.path.join(hooks._watch_dir(), f"{os.getpid()}.json")),
                         "its marker is removed when it answers")

    def test_turn_waste_watch_covers_the_hook_ms_write_after_the_decision(self):
        import contextlib
        import io
        import time
        from sampo import hooks
        self.fm("init")
        seen = []
        real_event = hooks._event

        def slow_event(row):  # the decision is made; the harness can still kill the call while this row is written
            if row.get("kind") == "hook_ms":
                time.sleep(0.5)
                seen.append(os.path.isfile(os.path.join(hooks._watch_dir(), f"{os.getpid()}.json")))
            return real_event(row)
        with unittest.mock.patch.object(hooks, "HOOK_WATCH_S", 0.1), unittest.mock.patch.object(hooks, "_pre_typed", lambda raw: 0), \
                unittest.mock.patch.object(hooks, "_event", slow_event), \
                contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            hooks._run("PreToolUse", self.raw("PreToolUse", {"tool_name": "Bash", "tool_input": {"command": "echo hi"}}))
        self.assertEqual(seen, [True], "the watch is still armed while the post-decision rows are written")
        self.assertFalse(os.path.isfile(os.path.join(hooks._watch_dir(), f"{os.getpid()}.json")),
                         "its marker is removed when the call is over")

    def test_turn_waste_hook_killed_sweep_that_loses_the_claim_writes_no_row(self):
        import subprocess
        import sys
        from sampo import hooks
        self.fm("init")
        dead = subprocess.Popen([sys.executable, "-c", "pass"])  # a real exited pid: never a stub's
        dead.wait()
        hooks._mark_watch(self.raw("PreToolUse", {"tool_name": "Bash", "tool_input": {"command": "echo hi"}}), dead.pid)
        with unittest.mock.patch.object(hooks.os, "rename", side_effect=OSError(13, "claimed by another sweep")):
            hooks._sweep_killed()
        self.assertEqual(self.turn_waste(), [], "a sweep that loses the claim writes nothing: the winner's row is the one")
        self.assertTrue(os.path.isfile(os.path.join(hooks._watch_dir(), f"{dead.pid}.json")), "the marker is left to the winner")

    def test_turn_waste_hook_killed_past_the_watch_is_written_by_the_next_pretooluse(self):
        import subprocess
        import sys
        from sampo import hooks
        self.fm("init")
        dead = subprocess.Popen([sys.executable, "-c", "pass"])  # a process that is gone: the harness killed the call
        dead.wait()
        hooks._mark_watch(self.raw("PreToolUse", {"tool_name": "Bash", "tool_input": {"command": "echo hi"}}), dead.pid)
        hooks._sweep_killed()
        self.assertEqual([(r["data"]["cause"], r["data"]["what"]) for r in self.turn_waste()],
                         [("hook_timeout", "PreToolUse")])
        hooks._sweep_killed()
        self.assertEqual(len(self.turn_waste()), 1, "a marker is written once")

    def test_turn_waste_hook_still_running_is_left_alone_by_the_next_sweep(self):
        from sampo import hooks
        self.fm("init")
        hooks._mark_watch(self.raw("PreToolUse", {"tool_name": "Bash", "tool_input": {"command": "echo hi"}}))
        hooks._sweep_killed()  # this process is alive: its call is still running
        self.assertEqual(self.turn_waste(), [])
        self.assertTrue(os.path.isfile(os.path.join(hooks._watch_dir(), f"{os.getpid()}.json")))

    def test_turn_waste_busy_ledger_spools_the_row_and_the_reader_lands_it_once(self):
        import fcntl
        from sampo import core as c
        from sampo import cost
        self.fm("init")

        def spool():
            return [n for n in os.listdir(self.p.dir) if n.startswith(c.TURN_WASTE_SPOOL)]
        with open(os.path.join(self.p.dir, "ledger.jsonl"), "a+b") as hold:
            fcntl.flock(hold, fcntl.LOCK_EX)  # another writer holds the ledger
            self.assertIsNone(c.log_turn_waste(self.p, "hook_timeout", what="PreToolUse", gap="busy", wait=False))
            self.assertEqual(self.turn_waste(), [], "a busy ledger skips the row; the hook never waits for it")
            self.assertEqual(len(spool()), 1, "the row waits in the spool, one file a row")
        rows = cost.turn_waste_classes(self.p, 1)  # a reader's call lands the spooled row
        self.assertEqual([(x["cause"], x["gap"], x["count"]) for x in rows], [("hook_timeout", "busy", 1)])
        self.assertEqual(spool(), [], "the spool file was claimed and removed")
        cost.turn_waste_classes(self.p, 1)
        self.assertEqual(len(self.turn_waste()), 1, "a second reader lands nothing again")

    def test_turn_waste_spooled_row_keeps_no_secret_the_ledger_would_redact(self):
        import fcntl
        from sampo import core as c
        self.fm("init")
        key = "AKIA" + "ABCDEFGHIJKLMNOP"
        with open(os.path.join(self.p.dir, "ledger.jsonl"), "a+b") as hold:
            fcntl.flock(hold, fcntl.LOCK_EX)
            c.log_turn_waste(self.p, "hook_timeout", what="PreToolUse", gap=f"key {key}", wait=False)
            spooled = [os.path.join(self.p.dir, n) for n in os.listdir(self.p.dir) if n.startswith(c.TURN_WASTE_SPOOL)]
            self.assertEqual(len(spooled), 1)
            with open(spooled[0], encoding="utf-8") as f:
                self.assertNotIn(key, f.read(), "the spool keeps no more than the ledger would")
        c.flush_turn_waste(self.p)
        self.assertNotIn(key, json.dumps(self.turn_waste()), "the landed row is redacted too")

    def test_turn_waste_reader_never_waits_on_a_busy_ledger_and_keeps_the_row_spooled(self):
        import fcntl
        from sampo import core as c
        self.fm("init")
        with open(os.path.join(self.p.dir, "ledger.jsonl"), "a+b") as hold:
            fcntl.flock(hold, fcntl.LOCK_EX)  # another writer holds the ledger: a read-only report must not block on it
            c.log_turn_waste(self.p, "hook_timeout", what="PreToolUse", gap="busy", wait=False)
            with unittest.mock.patch.object(c, "log_event", wraps=c.log_event) as spy:
                c.flush_turn_waste(self.p)
            self.assertTrue(spy.call_args_list and all(k.get("wait") is False for _, k in spy.call_args_list),
                            "the reader's landing asks for the ledger without waiting")
            self.assertEqual(self.turn_waste(), [], "a busy ledger keeps the row out of the ledger")
            self.assertEqual(len([n for n in os.listdir(self.p.dir) if n.startswith(c.TURN_WASTE_SPOOL)]), 1,
                             "the row is spooled again, not lost")
        c.flush_turn_waste(self.p)
        self.assertEqual([r["data"]["gap"] for r in self.turn_waste()], ["busy"], "the next reader lands it")

    def test_turn_waste_unlockable_ledger_still_lands_the_row(self):
        from sampo import core as c
        self.fm("init")
        with unittest.mock.patch.object(c.fcntl, "flock", side_effect=OSError(37, "no locks here")):
            self.assertIsNotNone(c.log_turn_waste(self.p, "hook_timeout", what="PreToolUse", gap="nfs", wait=False))
        self.assertEqual([r["data"]["gap"] for r in self.turn_waste()], ["nfs"],
                         "a filesystem with no flock lands the row, unchained")

    def test_turn_waste_fix_files_one_fix_per_class_and_the_gap_stays_out_of_the_title(self):
        import time
        from sampo import core as c
        from sampo import selfcheck
        now = time.time()
        for _ in range(3):
            c.log_turn_waste(self.p, "retried_command", what="check", gap="MARKER-gap text", session="s1")
        hit = selfcheck.turn_waste_fix(self.p, [], now)
        self.assertIsInstance(hit, selfcheck.Hit, hit)
        self.assertTrue(hit.action[-1].startswith("Turns lost to retried_command behind check: 3"), hit.action[-1])
        self.assertNotIn("MARKER", hit.action[-1], "the gap is not in the title sampo next shows")
        self.assertEqual(hit.target, "turn_waste:retried_command:")
        spawned = []
        out = selfcheck.act(self.p, [], now, checks=(selfcheck.turn_waste_fix,),
                            spawn=lambda p, argv: spawned.append(argv) or 4242, tell=lambda p, text: None)
        self.assertEqual([(k, what) for k, what, _ in out], [("turn_waste_fix", "act")], out)
        self.assertEqual(len(spawned), 1)
        self.assertIsNone(selfcheck.turn_waste_fix(self.p, [], now + 60), "the class filed today: no second FIX for it")

    def test_turn_waste_fix_does_not_name_one_verb_for_a_cause_spread_over_several(self):
        import time
        from sampo import core as c
        from sampo import selfcheck
        now = time.time()
        for what in ("check", "edit", "lease"):  # one refusal each: three verbs, three turns
            c.log_turn_waste(self.p, "refused_command", what=what, gap="g", session="s1")
        hit = selfcheck.turn_waste_fix(self.p, [], now)
        self.assertIsInstance(hit, selfcheck.Hit, hit)
        self.assertTrue(hit.action[-1].startswith("Turns lost to refused_command behind 3 sampo verbs"), hit.action[-1])
        self.assertNotIn("behind check", hit.action[-1], "only one of the three was a check")

    def test_turn_waste_gap_keeps_no_control_characters_and_the_reader_strips_them_too(self):
        from sampo import core as c
        from sampo import cost
        c.log_turn_waste(self.p, "refused_command", what="check", gap="a\x1b[31mb\x07c")
        self.waste(1, "refused_command", what="cost", gap="d\x1b]0;x\x07e")  # a row written raw, not by the writer
        self.assertEqual([r["data"]["gap"] for r in self.turn_waste() if r["data"]["what"] == "check"], ["a[31mbc"])
        got = {x["what"]: x["gap"] for x in cost.turn_waste_classes(self.p, 7)}
        self.assertEqual(got, {"check": "a[31mbc", "cost": "d]0;xe"}, "the reader strips a control character too")
        self.assertNotIn("\x1b", self.fm("cost", "--turns").stdout)

    def test_turn_waste_mistyped_verb_or_flag_is_a_usage_error_row(self):  # T-8610: logged for the record, never ranked
        import contextlib
        import io
        from sampo import cli
        self.fm("init")
        old = os.getcwd()
        os.chdir(self.repo)
        self.addCleanup(os.chdir, old)
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            cli.main(["cost", "--turnz"])
        self.assertEqual([(r["data"]["cause"], r["data"]["what"]) for r in self.turn_waste()],
                         [("usage_error", "cost")], "an argparse refusal is its own cause")


class ZeroCountShare(unittest.TestCase):  # T-6077: a models map that holds only zero counts divides by zero turns
    def test_zero_count_models_with_no_turns_is_not_a_zero_division(self):
        from sampo import cost
        table = cost.prices()
        got = cost.usd({"input": 0, "cache_read": 0, "cache_write": 0, "output": 0, "turns": 0,
                        "models": {"claude-opus-4-7": 0.0}}, table)
        self.assertEqual(got["usd"], 0, "no tokens, no turns: nothing to price")

    def test_zero_count_models_with_tokens_and_no_turns_are_priced_not_free(self):
        from sampo import cost
        table = cost.prices()
        got = cost.usd({"input": 1_000_000, "cache_read": 0, "cache_write": 0, "output": 0, "turns": 0,
                        "models": {"claude-sonnet-4-5": 0}}, table)
        self.assertAlmostEqual(got["usd"], cost.usd({"input": 1_000_000, "turns": 1, "models": {"": 1}}, table)["usd"])
        self.assertGreater(got["usd"], 0, "tokens with no counted turn are never claimed free")

    def test_zero_counts_beside_a_real_model_do_not_change_its_price(self):
        from sampo import cost
        table = cost.prices()
        rec = {"input": 1_000_000, "cache_read": 0, "cache_write": 0, "output": 0, "turns": 1,
               "models": {"claude-sonnet-4-5": 1, "claude-opus-4-7": 0}}
        got = cost.usd(rec, table)
        self.assertAlmostEqual(got["usd"], cost.usd({**rec, "models": {"claude-sonnet-4-5": 1}}, table)["usd"])
        self.assertFalse(got["local"])


class SquashLanding(LaneCostBase):  # T-6345: a squash landing ("subject (T-ID)") is a trunk merge; attributed by its ledger
    def squash(self, subject, path, hours):
        """A squash commit on the repo's HEAD changing one file, dated `hours` after t0: a landing on the trunk."""
        from sampo import core as c
        full = os.path.join(self.repo, path)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, "a") as f:
            f.write(f"{subject}\n")
        when = c.iso(self.at(hours))
        env = dict(os.environ, GIT_COMMITTER_DATE=when, GIT_AUTHOR_DATE=when)
        subprocess.run(["git", "-C", self.repo, "add", path], check=True, env=env)
        subprocess.run(["git", "-C", self.repo, "commit", "-q", "-m", subject], check=True, env=env)
        return when[:19]

    def test_a_squash_landing_counts_and_is_attributed_when_its_ledger_touched_the_file(self):
        from sampo import cost
        from sampo import core as c
        self.ev(0.5, "touched", "T-0001", {"file": os.path.join(self.repo, "plugin/a.py")})
        when = self.squash("Squash lane A (T-0001)", "plugin/a.py", 1)
        merges, _ = cost._trunk_merges(self.p, c.iso(self.at(0))[:19])
        self.assertEqual(merges, [(["T-0001"], when)], "the squash subject's task, its landing time")

    def test_a_squash_landing_whose_ledger_never_touched_its_file_counts_but_names_no_task(self):
        from sampo import cost
        from sampo import core as c
        self.ev(0.5, "touched", "T-0002", {"file": os.path.join(self.repo, "plugin/other.py")})
        when = self.squash("Squash lane B (T-0002)", "plugin/a.py", 1)
        merges, _ = cost._trunk_merges(self.p, c.iso(self.at(0))[:19])
        self.assertEqual(merges, [([], when)], "a trunk merge, but no ledger touched its file: not attributed")

    def test_squash_task_names_a_task_only_when_its_ledger_touched_one_of_the_files(self):
        from sampo import core as c
        touched = {"T-0001": {"plugin/a.py": 1.0}}
        self.assertEqual(c.squash_task("Squash lane A (T-0001)", ["plugin/a.py"], touched), "T-0001")
        self.assertIsNone(c.squash_task("Squash lane A (T-0001)", ["plugin/b.py"], touched))
        self.assertIsNone(c.squash_task("Squash lane A (T-0001) and more", ["plugin/a.py"], touched), "must end in (T-ID)")
        self.assertIsNone(c.squash_task("Squash lane A (T-0001)", [], touched))


class RetryWindowsListStep(LaneCostBase):  # T-9652: an evidence event whose step is a list (several steps at once)
    def test_retry_windows_takes_a_list_step_and_spans_each_of_its_steps(self):
        from sampo import cost
        from sampo import core as c
        self.ev(1, "evidence", task="T-1", data={"step": [1, 2], "result": "✗ failing"})
        self.ev(2, "evidence", task="T-1", data={"step": 1, "result": "✓ passing"})
        self.ev(3, "evidence", task="T-1", data={"step": 2, "result": "✓ passing"})
        spans = cost.retry_windows(self.p, 30)
        self.assertEqual(spans["T-1"], [(c.iso(self.at(1))[:19], c.iso(self.at(2))[:19]),
                                        (c.iso(self.at(1))[:19], c.iso(self.at(3))[:19])],
                         "each step in the list opens its own failure at hour 1 and closes at its own passing run: "
                         "step 1 at hour 2, step 2 at hour 3")


class SemicolonTail(unittest.TestCase):  # T-6459: a ';' tail can't hide a test run, nor make an fm call look like none
    def test_a_test_run_after_a_semicolon_is_the_kind_of_the_command(self):
        from sampo import cost
        self.assertEqual(cost._bash_kind("echo start; python3 -m pytest -q"), "tests")
        self.assertEqual(cost._bash_kind("./setup.sh; python3 plugin/tests/run.py test_x"), "tests")
        self.assertEqual(cost._bash_kind("echo $(whoami)"), "echo", "a lone segment keeps its own kind")

    def test_a_non_fm_tail_after_a_semicolon_means_no_fm_call_and_no_bookkeeping(self):
        from sampo import cost
        self.assertIsNone(cost._fm_verb("fm task log T-1 x; python3 -m unittest"))
        self.assertFalse(cost._only_bookkeeping("fm task log T-1 x; python3 -m unittest"))


class RealFailuresOnly(LaneCostBase):
    """T-8610: the board, risk and cost guard counts read only real guard_block rows: the guard probe's refusal, which
    pilotsig sends from a headless env that resolves to the lane's project (so its row carries that project's slug and
    passes a project filter), is no block. A fix round's cache miss is no duplicate review."""
    PROBE = "pilot-guard-probe"

    def put(self, session, hours=9.9, cmd="rm -rf /x"):
        from sampo import core as c
        row = {"ts": c.iso(self.at(hours)), "kind": "guard_block", "session_id": session, "category": "confine",
               "rule": "r", "tool": "Bash", "project": self.p.slug, "target": "x", "cmd": cmd}
        c.append_line(os.path.join(c.state_dir(), "events.jsonl"), json.dumps(row) + "\n")

    def test_the_cost_learned_count_reads_real_blocks_only(self):
        from sampo import cost
        self.put(self.PROBE)
        self.put("sess-real")
        got = cost.learned(self.p, 2, 1)
        self.assertEqual(got["interventions"], 1, "the probe's row is no intervention")

    def test_the_cost_false_positive_inbox_skips_a_probe_row(self):
        from sampo import cost
        self.put(self.PROBE, cmd="echo probe-only")
        self.put("sess-real", cmd="echo real-one")
        seen = []
        with unittest.mock.patch("sampo.friction._recheck", side_effect=lambda blocks: (seen.extend(blocks), {})[1]):
            cost.eval_inbox(self.p)
        self.assertEqual([b["cmd"] for b in seen], ["echo real-one"])

    def test_the_board_guard_tally_skips_a_probe_row(self):
        from sampo import board, core as c
        self.put(self.PROBE, hours=0)
        self.put("sess-real", hours=0)
        with unittest.mock.patch("sampo.board.time.time", return_value=self.at(0) + 30):
            got = board._guard([self.p.slug])
        self.assertEqual(got["refused"], 1)
        self.assertEqual(len(got["recent"]), 1)

    def test_the_risk_day_count_skips_a_legacy_probe_ledger_row(self):
        from sampo import core as c, risk
        c.log_event(self.p, "guard_block", data={"category": "confine"}, session=self.PROBE)
        c.log_event(self.p, "guard_block", data={"category": "confine"}, session="sess-real")
        day = c.now()[:10]
        self.assertEqual(risk._counts(self.p, day)["destructive block"], 1)

    def test_the_flow_guard_count_skips_a_legacy_probe_ledger_row(self):
        from sampo import core as c, flowreport
        c.log_event(self.p, "guard_block", data={"category": "confine"}, session=self.PROBE)
        c.log_event(self.p, "guard_block", data={"category": "confine"}, session="sess-real")
        self.assertEqual(flowreport.compute(self.p, 1)["guard"], {"confine": 1})

    def test_a_fix_round_cache_miss_adds_no_review_round(self):
        from sampo import core as c, outcomes
        c.log_event(self.p, "audit_prepped", task="T-1", data={"tree": "t1" * 20})
        before = outcomes.review_rounds(c.ledger_events(self.p))
        for cached in (False, True):  # the fix round's lenses: a miss runs a reviewer, a hit replays one
            c.log_event(self.p, "pilot_lens", task="T-1", data={"lens": "intent", "scope": "delta", "since": "abc",
                                                                "tip": "t2" * 6, "cached": cached, "verdict": "ok"})
        self.assertEqual(outcomes.review_rounds(c.ledger_events(self.p)), before)


if __name__ == "__main__":
    import unittest
    unittest.main()
