"""T-4704: sampo cost says where a session's context comes from: per ISO week the replies, the cache-read tokens per
reply, the replies per closed task, and the share of the context entering by source. Synthetic transcripts only: a
temp folder of made-up lines; the section prints numbers and tool names, never a transcript's text."""
import datetime
import json
import os

from helpers import ForemanTestCase

from sampo import core as c
from sampo import cost


def stamp(days_ago=0, hour=10):
    d = datetime.datetime.now(datetime.timezone.utc).replace(hour=hour, minute=0, second=0, microsecond=0)
    return (d - datetime.timedelta(days=days_ago)).strftime("%Y-%m-%dT%H:%M:%S.000Z")


def week(ts):
    y, w, _ = datetime.date.fromisoformat(ts[:10]).isocalendar()
    return f"{y}-W{w:02d}"


def reply(mid, ts, blocks, cache=1000, new=10, out=5):
    return {"type": "assistant", "timestamp": ts, "sessionId": "s1", "message": {
        "id": mid, "usage": {"input_tokens": new, "cache_read_input_tokens": cache, "output_tokens": out},
        "content": blocks}}


def use(i, name, **inp):
    return {"type": "tool_use", "id": i, "name": name, "input": inp}


def result(i, n):
    return {"type": "tool_result", "tool_use_id": i, "content": "x" * n}


def user(ts, *blocks):
    return {"type": "user", "timestamp": ts, "message": {"content": list(blocks)}}


class ContextSources(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.folder = os.path.join(self.tmp, "transcripts")
        os.makedirs(self.folder)

    def write(self, lines, name="s1.jsonl", raw=""):
        with open(os.path.join(self.folder, name), "a") as f:
            f.write("".join(json.dumps(x) + "\n" for x in lines) + raw)

    def scan(self, days=30):
        ctx = {}
        msgs, _ = cost.scan(self.folder, cost._since(days), ctx=ctx)
        return msgs, ctx

    def test_a_reply_split_over_several_lines_counts_once(self):
        ts = stamp()
        self.write([reply("m1", ts, [use("a", "Read", file_path="f")], cache=500),
                    reply("m1", ts, [use("b", "Bash", command="ls")], cache=500),
                    reply("m2", ts, [], cache=300)])
        msgs, ctx = self.scan()
        got = cost.context_weeks(msgs, ctx, {})[week(ts)]
        self.assertEqual(got["replies"], 2)
        self.assertEqual(got["cache_read_per_reply"], 400)

    def test_a_bash_result_and_a_read_result_land_in_their_own_rows(self):
        ts = stamp()
        self.write([reply("m1", ts, [use("a", "Read", file_path="f"), use("b", "Bash", command="ls")]),
                    user(ts, result("a", 1000), result("b", 3000), result("zz", 200))])
        msgs, ctx = self.scan()
        src = cost.context_weeks(msgs, ctx, {})[week(ts)]["sources"]
        self.assertGreaterEqual(src["Read"], 1000)
        self.assertGreaterEqual(src["Bash"], 3000)
        self.assertLess(src["Read"], 1100)
        self.assertIn("unknown tool", src, "a result whose call was not seen")

    def test_mcp_tools_fold_to_one_row_and_odd_names_to_other(self):
        ts = stamp()
        self.write([reply("m1", ts, [use("a", "mcp__srv__one"), use("b", "mcp__srv__two"), use("c", "/etc/passwd x")]),
                    user(ts, result("a", 100), result("b", 100), result("c", 100))])
        msgs, ctx = self.scan()
        src = cost.context_weeks(msgs, ctx, {})[week(ts)]["sources"]
        self.assertGreaterEqual(src["MCP"], 200)
        self.assertGreaterEqual(src["other"], 100)
        self.assertFalse([k for k in src if "mcp__" in k or "/" in k])

    def test_tool_call_inputs_reminders_and_user_text_are_their_own_sources(self):
        ts = stamp()
        self.write([reply("m1", ts, [use("a", "Write", file_path="p", content="y" * 700)]),
                    user(ts, {"type": "text", "text": "<system-reminder>" + "r" * 300 + "</system-reminder>"},
                         {"type": "text", "text": "u" * 120}),
                    {"type": "attachment", "timestamp": ts, "attachment": {
                        "type": "hook_additional_context", "content": ["n" * 250]}},
                    {"type": "attachment", "timestamp": ts, "attachment": {"type": "skill_listing", "content": "s" * 90}}])
        msgs, ctx = self.scan()
        src = cost.context_weeks(msgs, ctx, {})[week(ts)]["sources"]
        self.assertGreaterEqual(src["tool-call inputs"], 700)
        self.assertGreaterEqual(src["reminders"], 300)
        self.assertGreaterEqual(src["user text"], 120)
        self.assertLess(src["user text"], 200, "the reminder is not user text")
        self.assertEqual(src["hook notes"], 250)
        self.assertGreaterEqual(src["attachment: skill_listing"], 90)

    def test_weekly_attachments_only_count_the_text_given_to_the_model(self):
        ts = stamp()
        records = [
            {"type": ["malformed"]},
            {"type": "hook_success", "stdout": "x" * 20000, "content": ""},
            {"type": "hook_success", "content": "brief", "stdout": "copy" * 100},
            {"type": "skill_listing", "content": "run", "sessionId": "s" * 200},
            {"type": "queued_command", "prompt": "go", "stderr": "z" * 500},
        ]
        self.write([reply("m1", ts, [])] + [{"type": "attachment", "timestamp": ts, "attachment": row}
                                             for row in records])
        msgs, ctx = self.scan()
        sources = cost.context_weeks(msgs, ctx, {})[week(ts)]["sources"]
        self.assertEqual(sources, {"hook notes": 5, "attachment: skill_listing": 3, "attachment: queued_command": 2})

    def test_a_typed_prompt_arrives_as_a_string_and_a_reply_text_is_its_own_row(self):
        ts = stamp()
        self.write([{"type": "user", "timestamp": ts, "message": {"content": "u" * 80}},
                    {"type": "user", "timestamp": ts, "message": {"content": "<system-reminder>" + "r" * 60}},
                    reply("m1", ts, [{"type": "text", "text": "t" * 40}, {"type": "thinking", "thinking": "k" * 500}])])
        msgs, ctx = self.scan()
        src = cost.context_weeks(msgs, ctx, {})[week(ts)]["sources"]
        self.assertEqual((src["user text"], src["reply text"]), (80, 40))
        self.assertEqual(src["reminders"], 77)

    def test_a_split_reply_counts_its_tool_call_inputs_once(self):
        ts = stamp()
        block = use("a", "Write", content="y" * 500)
        self.write([reply("m1", ts, [block]), reply("m1", ts, [block])])
        msgs, ctx = self.scan()
        self.assertLess(cost.context_weeks(msgs, ctx, {})[week(ts)]["sources"]["tool-call inputs"], 600)

    def test_results_over_6000_characters_are_counted(self):
        ts = stamp()
        self.write([reply("m1", ts, [use("a", "Bash", command="x")]), user(ts, result("a", 7000))])
        msgs, ctx = self.scan()
        self.assertEqual(cost.context_weeks(msgs, ctx, {})[week(ts)]["big"], 1)

    def test_a_week_with_no_closed_task_prints_a_dash(self):
        ts = stamp()
        self.write([reply("m1", ts, [])])
        msgs, ctx = self.scan()
        got = cost.context_weeks(msgs, ctx, {})[week(ts)]
        self.assertIsNone(got["replies_per_closed"])
        self.assertIn("replies per closed task -", cost.context_text({week(ts): got}))
        got = cost.context_weeks(msgs, ctx, {week(ts): 4})[week(ts)]
        self.assertEqual(got["replies_per_closed"], 0.25)

    def test_an_unreadable_or_half_written_line_is_skipped(self):
        ts = stamp()
        self.write([reply("m1", ts, [use("a", "Bash", command="x")]), {"type": "user", "timestamp": ts, "message": 7},
                    {"type": "user", "timestamp": ts, "message": {"content": [3, None, {"type": "tool_result"}]}},
                    {"type": "attachment", "timestamp": ts, "attachment": "nope"}],
                   raw='{"type": "user", "timestamp": "' + ts + '", "mess\n')
        msgs, ctx = self.scan()
        self.assertEqual(cost.context_weeks(msgs, ctx, {})[week(ts)]["replies"], 1)

    def test_the_output_carries_numbers_and_tool_names_only(self):
        ts = stamp()
        secret = "SECRETWORDS-in-the-transcript"
        self.write([reply("m1", ts, [use("a", "Bash", command=secret), {"type": "text", "text": secret}]),
                    user(ts, {"type": "tool_result", "tool_use_id": "a", "content": secret},
                         {"type": "text", "text": secret}),
                    {"type": "attachment", "timestamp": ts, "attachment": {"type": secret, "content": secret}}])
        msgs, ctx = self.scan()
        weeks = cost.context_weeks(msgs, ctx, {})
        self.assertNotIn("SECRET", json.dumps(weeks) + cost.context_text(weeks))

    def test_closed_tasks_are_counted_by_the_week_of_their_close(self):
        self.fm("init")
        p = c.find_project(self.repo)
        ts = stamp(1)
        for tid, at, extra in (("T-0901", ts, ""), ("T-0902", ts, ""), ("T-0903", stamp(9), ""),
                               ("T-0904", ts, "done_in: T-0901\n")):
            c.save_brief(p, c.Brief.parse(f"---\nid: {tid}\ntype: FEATURE\ntier: M\nstatus: done\n{extra}---\n# t\n\n"
                                          f"## Log\n- {at} done\n"))
        c.save_brief(p, c.Brief.parse("---\nid: T-0905\ntype: FEATURE\ntier: M\nstatus: active\n---\n# t\n\n"
                                      f"## Log\n- {ts} done\n"))
        got = cost.closed_by_week(p)
        self.assertEqual(got[week(ts)], 2, "a folded task and an open one do not count")
        self.assertEqual(got[week(stamp(9))], 1)

    def test_sampo_cost_prints_the_section_and_keeps_its_lines(self):
        self.fm("init")
        cfg = os.path.join(self.tmp, "cfg")
        folder = os.path.join(cfg, "projects", "".join(ch if ch.isalnum() else "-" for ch in self.repo))
        os.makedirs(folder)
        ts = stamp()
        with open(os.path.join(folder, "s1.jsonl"), "w") as f:
            f.write("".join(json.dumps(x) + "\n" for x in [
                reply("m1", ts, [use("a", "Bash", command="ls")], cache=2000),
                user(ts, result("a", 9000))]))
        env = {"CLAUDE_CONFIG_DIR": cfg}
        out = self.fm("cost", env=env).stdout
        self.assertIn("By task:", out)
        self.assertIn("Tool results (what filled the context):", out)
        self.assertIn("Where the context comes from", out)
        self.assertIn(week(ts), out)
        self.assertIn("cache reads 2k/reply", out)
        self.assertIn("1 over 6000 chars", out)
        data = self.fm_json("cost", env=env)
        self.assertEqual(data["context"][week(ts)]["replies"], 1)
        self.assertIn("tokens", data)


def note(ts, body, origin=None):
    """A background-task notification as the harness writes it: a user line whose origin says so."""
    return {"type": "user", "timestamp": ts, "origin": origin or {"kind": "task-notification", "producer": "session-task"},
            "message": {"content": "<task-notification>" + body + "</task-notification>"}}


AGENT = '<task-id>a1</task-id><status>completed</status><summary>Agent "SECRETNAME" {what}</summary>' \
        "<result>SECRETRESULT is waiting on a background run</result><usage>u</usage><subagent_tokens>9</subagent_tokens>"
SHELL = '<task-id>b1</task-id><output-file>f</output-file><status>completed</status><summary>Background command ' \
        '"SECRETNAME" completed (exit code 0)</summary>'
MONITOR = '<task-id>b2</task-id><event>SECRETEVENT</event><summary>Monitor event: "SECRETNAME"</summary>'
HUMAN = {"type": "user", "timestamp": "", "origin": {"kind": "human"}, "message": {"content": "SECRETTYPED"}}


def stop(ts, event="Stop"):
    return {"type": "attachment", "timestamp": ts, "attachment": {
        "type": "hook_blocking_error", "hookEvent": event, "blockingError": "SECRETBLOCK"}}


def at(rec, ts):
    return dict(rec, timestamp=ts)


class TurnTriggers(ForemanTestCase):
    """T-4815: each main-thread turn is counted by what started it, from the transcript's own record fields; only the
    agent-waiting-versus-finished split reads a harness summary's words."""

    def setUp(self):
        super().setUp()
        self.folder = os.path.join(self.tmp, "transcripts")
        os.makedirs(self.folder)

    def write(self, lines, name="s1.jsonl"):
        with open(os.path.join(self.folder, name), "a") as f:
            f.write("".join(json.dumps(x) + "\n" for x in lines))

    def kinds(self, days=30):
        msgs, _ = cost.scan(self.folder, cost._since(days), sidechains=False, kinds=True)
        return [m[3] for m in sorted(msgs, key=lambda m: m[0])]

    def run_of(self, *gaps):
        """One reply after each gap (a list of records between two replies); timestamps rise a second per record."""
        lines, n = [], 0
        for i, gap in enumerate(gaps):
            for rec in gap:
                n += 1
                lines.append(at(rec, stamp().replace(".000Z", f".{n:03d}Z")))
            n += 1
            lines.append(reply(f"m{i}", stamp().replace(".000Z", f".{n:03d}Z"), []))
        self.write(lines)

    def test_every_kind_of_trigger_is_named_from_the_records(self):
        ts = stamp()
        self.run_of(
            [HUMAN],
            [user(ts, result("a", 5))],
            [note(ts, AGENT.format(what="finished"))],
            [note(ts, AGENT.format(what="is waiting on 2 background tasks"))],
            [note(ts, SHELL)],
            [note(ts, MONITOR)],
            [stop(ts), {"type": "user", "timestamp": ts, "isMeta": True, "message": {"content": "SECRETBLOCK"}}],
            [{"type": "system", "subtype": "compact_boundary", "timestamp": ts}],
            [])
        self.assertEqual(self.kinds(), ["user", "tool result", "agent finished", "agent waiting", "shell finished",
                                        "monitor event", "stop hook", "compaction", "other"])

    def test_only_the_summary_decides_waiting_never_the_result(self):
        self.run_of([note(stamp(), AGENT.format(what="finished"))])
        self.assertEqual(self.kinds(), ["agent finished"], "the result says waiting; the summary says finished")

    def test_an_agent_result_quoting_a_wrapper_tag_stays_an_agent(self):
        body = AGENT.format(what="finished").replace("SECRETRESULT", "<event>x</event>")
        self.run_of([note(stamp(), body)], [note(stamp(), MONITOR.replace("</summary>", "</summary><usage>u</usage>"))])
        self.assertEqual(self.kinds(), ["agent finished", "monitor event"])

    def test_a_typed_prompt_without_an_origin_is_a_user_turn_and_a_meta_line_is_not(self):
        ts = stamp()
        self.run_of([{"type": "user", "timestamp": ts, "message": {"content": "SECRETTYPED"}}],
                    [{"type": "user", "timestamp": ts, "isMeta": True, "message": {"content": "SECRETMETA"}}])
        self.assertEqual(self.kinds(), ["user", "other"])

    def test_a_post_tool_hook_error_is_not_a_stop_hook_continuation(self):
        ts = stamp()
        self.run_of([stop(ts, "PostToolUse"), user(ts, result("a", 5))])
        self.assertEqual(self.kinds(), ["tool result"])

    def test_a_person_beats_a_tool_result_and_a_notification_beats_one_too(self):
        ts = stamp()
        self.run_of([user(ts, result("a", 5)), HUMAN], [user(ts, result("a", 5)), note(ts, SHELL)])
        self.assertEqual(self.kinds(), ["user", "shell finished"])

    def test_a_reply_split_over_lines_has_the_trigger_of_its_first_line(self):
        ts = stamp()
        self.write([at(HUMAN, ts), reply("m1", ts, [use("a", "Bash", command="x")]), stop(ts), reply("m1", ts, [])])
        self.assertEqual(self.kinds(), ["user"])

    def test_the_first_record_of_each_file_starts_a_fresh_gap(self):
        ts = stamp()
        self.write([at(HUMAN, ts)], "a.jsonl")
        self.write([reply("m9", ts, [])], "b.jsonl")
        self.assertEqual(self.kinds(), ["other"], "the person's line was another file's")

    def test_odd_shapes_count_as_other_and_never_raise(self):
        ts = stamp()
        self.run_of([{"type": "user", "origin": 7, "message": {"content": [None, 3]}}],
                    [{"type": "user", "origin": {"kind": "task-notification"}, "message": {"content": 5}}],
                    [{"type": "attachment", "attachment": "nope"}, {"type": "system", "subtype": None}])
        self.assertEqual(self.kinds(), ["other", "other notification", "other"])

    def test_rows_sum_turns_and_cache_reads_by_kind(self):
        ts = stamp()
        self.write([at(HUMAN, ts), reply("m1", ts, [], cache=1000), user(ts, result("a", 5)),
                    reply("m2", ts, [], cache=3000), user(ts, result("a", 5)), reply("m3", ts, [], cache=5000)])
        msgs, _ = cost.scan(self.folder, cost._since(30), sidechains=False, kinds=True)
        rows = cost.trigger_rows(msgs)
        self.assertEqual(rows["user"], {"turns": 1, "cache_read": 1000})
        self.assertEqual(rows["tool result"], {"turns": 2, "cache_read": 8000})

    def test_sessions_print_and_export_the_kinds_with_numbers_only(self):
        self.fm("init")
        cfg = os.path.join(self.tmp, "cfg")
        folder = os.path.join(cfg, "projects", "".join(ch if ch.isalnum() else "-" for ch in self.repo))
        os.makedirs(folder)
        ts = stamp()
        with open(os.path.join(folder, "s1.jsonl"), "w") as f:
            f.write("".join(json.dumps(x) + "\n" for x in [
                at(HUMAN, ts), reply("m1", ts, [], cache=1000),
                note(ts, AGENT.format(what="is waiting on 1 background task")), reply("m2", ts, [], cache=2000),
                note(ts, MONITOR), reply("m3", ts, [], cache=3000),
                stop(ts), reply("m4", ts, [], cache=4000),
                user(ts, result("a", 5)), reply("m5", ts, [], cache=5000)]))
        env = {"CLAUDE_CONFIG_DIR": cfg}
        data = self.fm_json("cost", "--sessions", env=env)
        s = data["sessions"][0]["triggers"]
        self.assertEqual(s["agent waiting"], {"turns": 1, "cache_read": 2000})
        self.assertEqual(s["tool result"], {"turns": 1, "cache_read": 5000})
        self.assertEqual(data["by_trigger"]["monitor event"]["cache_read"], 3000)
        self.assertEqual(data["largest_avoidable"]["kind"], "stop hook")
        self.assertEqual(data["largest_avoidable"]["share_of_cache_read"], round(100 * 4000 / 15000))
        out = self.fm("cost", "--sessions", env=env).stdout
        self.assertIn("Turns by what started them", out)
        self.assertIn("stop hook 1 turn", out)
        self.assertIn("Largest avoidable kind: stop hook", out)
        self.assertNotIn("SECRET", out + json.dumps(data))


class OtherHarnesses(ForemanTestCase):
    """T-10615: a Codex, Gemini CLI or opencode session on this project is a reply in the transcript reports, read from
    that harness's own records (synthetic files in its documented shape; a file of another project is not counted)."""

    def setUp(self):
        super().setUp()
        import hashlib
        from unittest import mock
        self.repo = os.path.realpath(os.path.join(self.tmp, "repo"))
        os.makedirs(self.repo)
        self.folder = os.path.join(self.tmp, "transcripts")  # Claude Code's folder, empty here
        os.makedirs(self.folder)
        self.codex = os.path.join(self.tmp, "codex")
        self.gemini = os.path.join(self.tmp, "gemini")
        self.xdg = os.path.join(self.tmp, "xdg")
        patch = mock.patch.dict(os.environ, {"CODEX_HOME": self.codex, "GEMINI_CLI_HOME": self.gemini,
                                             "XDG_DATA_HOME": self.xdg})
        patch.start()
        self.addCleanup(patch.stop)
        self.hash = hashlib.sha256(self.repo.encode()).hexdigest()
        self.ts = stamp()
        self.ms = int(datetime.datetime.strptime(self.ts[:19], "%Y-%m-%dT%H:%M:%S").replace(
            tzinfo=datetime.timezone.utc).timestamp() * 1000)  # opencode's clock is epoch milliseconds

    def dump(self, path, obj):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w") as f:
            json.dump(obj, f) if not isinstance(obj, list) else f.write("".join(json.dumps(x) + "\n" for x in obj))

    def codex_session(self, sid, cwd):
        ts = self.ts
        self.dump(os.path.join(self.codex, "sessions", "2026", "12", "09", f"rollout-{sid}.jsonl"), [
            {"timestamp": ts, "type": "session_meta", "payload": {"id": sid, "cwd": cwd}},
            {"timestamp": ts, "type": "turn_context", "payload": {"cwd": cwd, "model": "gpt-5"}},
            {"timestamp": ts, "type": "response_item", "payload": {
                "type": "function_call", "name": "shell", "arguments": json.dumps({"command": ["ls"]}), "call_id": "c1"}},
            {"timestamp": ts, "type": "response_item", "payload": {
                "type": "function_call_output", "call_id": "c1", "output": "x" * 300}},
            {"timestamp": ts, "type": "event_msg", "payload": {"type": "token_count", "info": {"last_token_usage": {
                "input_tokens": 1000, "cached_input_tokens": 600, "output_tokens": 50, "total_tokens": 1050}}}}])

    def test_codex_custom_tool_calls_and_their_listed_output_are_read_as_a_real_rollout_writes_them(self):  # T-14080
        self.codex_session("custom", self.repo)
        path = os.path.join(self.codex, "sessions", "2026", "12", "09", "rollout-custom.jsonl")
        with open(path) as f:
            rows = [json.loads(x) for x in f]
        rows[2]["payload"] = {"type": "custom_tool_call", "id": "ctc_1", "status": "completed", "call_id": "c1",
                              "name": "exec", "input": "text(load('x'))"}
        rows[3]["payload"] = {"type": "custom_tool_call_output", "id": "ctco_1", "call_id": "c1", "output": [
            {"type": "input_text", "text": "Script completed\n"}, {"type": "input_text", "text": "y" * 300}]}
        self.dump(path, rows)
        store = next(s for s in cost.foreign_stores(self.repo) if s.harness == "codex")
        result, reply = [entry for _, entry in cost._codex_entries(store, 0)]
        self.assertEqual(reply["message"]["content"], [
            {"type": "tool_use", "id": "c1", "name": "exec", "input": {"input": "text(load('x'))"}}])
        self.assertIn("Script completed\\n" + "y" * 300, json.dumps(result))
        self.assertNotIn("input_text", json.dumps(result), "the text of the parts, not their JSON")

    def test_codex_returns_a_result_before_decoding_the_rest_of_the_rollout(self):
        from unittest import mock
        self.codex_session("stream", self.repo)
        store = next(s for s in cost.foreign_stores(self.repo) if s.harness == "codex")
        decode = json.loads
        kinds = []

        def read(line, *args, **kwargs):
            row = decode(line, *args, **kwargs)
            kinds.append(row.get("type"))
            return row

        with mock.patch.object(cost.json, "loads", read):
            entries = cost._codex_entries(store, 0)
            self.addCleanup(entries.close)
            self.assertEqual(next(entries)[1]["type"], "user")
            self.assertNotIn("event_msg", kinds, "a bounded reader must be able to stop after one record")
            self.assertEqual(kinds.count("session_meta"), 1)
            tail = list(entries)
        self.assertEqual(len(tail), 1)
        msg = tail[0][1]["message"]
        self.assertEqual(msg["usage"], {"input_tokens": 400, "cache_read_input_tokens": 600, "output_tokens": 50})
        self.assertEqual(msg["content"][0]["id"], "c1")

    def test_normalized_usage_and_calls_ignore_words_in_tool_output_without_reserializing_it(self):
        from unittest import mock
        self.codex_session("meter", self.repo)
        stores = cost.foreign_stores(self.repo)
        path = os.path.join(self.codex, "sessions", "2026", "12", "09", "rollout-meter.jsonl")
        with open(path, "a") as f:
            for word in ("usage", "tool_use"):
                print(json.dumps({"timestamp": self.ts, "type": "response_item", "payload": {
                    "type": "function_call_output", "call_id": "c1", "output": word}}), file=f)
        for marker in ('"usage"', '"tool_use"'):
            with self.subTest(marker=marker), mock.patch.object(cost.json, "dumps", wraps=json.dumps) as encoded:
                rows = list(cost._entries(stores, "", need=marker))
                self.assertEqual([e["type"] for _, e in rows], ["assistant"])
                encoded.assert_not_called()
        self.assertTrue(list(cost._entries(stores, "", need='"shell"')), "other literal filters still work")

    def test_codex_counts_advances_once_and_keeps_calls_across_a_meter_refresh(self):
        def usage(total, new=10):
            last = dict(input_tokens=new, cached_input_tokens=4, output_tokens=2, total_tokens=new+2)
            info = {"last_token_usage": last}
            if total is not None:
                info["total_token_usage"] = dict(input_tokens=10*total, cached_input_tokens=4*total,
                                                  output_tokens=2*total, total_tokens=12*total)
            return dict(timestamp=self.ts, type="event_msg", payload=dict(type="token_count", info=info))

        def call(name):
            return dict(timestamp=self.ts, type="response_item",
                        payload=dict(type="function_call", name=name, call_id=name))

        path = os.path.join(self.codex, "sessions", "rollout-meter.jsonl")
        meta = dict(timestamp=self.ts, type="session_meta", payload=dict(id="m", cwd=self.repo))
        self.dump(path, [meta, call("first"), usage(1), usage(1), call("second"), usage(1, 9), usage(2),
                         call("tail"), usage(2)])
        store = next(s for s in cost.foreign_stores(self.repo) if s.harness == "codex")
        msgs = [e["message"] for _, e in cost._codex_entries(store, 0)]
        self.assertEqual([m["usage"].get("input_tokens") for m in msgs], [6, 6, None])
        self.assertEqual([[x["name"] for x in m["content"]] for m in msgs], [["first"], ["second"], ["tail"]])
        self.assertEqual(sum(m["usage"].get("cache_read_input_tokens", 0) for m in msgs), 8)
        self.assertEqual(sum(m["usage"].get("output_tokens", 0) for m in msgs), 4)

        # Equal per-call numbers are normal. A reset, an absent total, a bad total
        # or a new transcript cannot establish that the previous row repeated.
        bad = usage(1)
        bad["payload"]["info"]["total_token_usage"]["input_tokens"] = True
        self.dump(path, [meta, usage(1), usage(2), usage(1), usage(None), usage(None), bad, bad, usage(1)])
        self.dump(os.path.join(self.codex, "sessions", "rollout-new.jsonl"), [meta, usage(1)])
        self.assertEqual(len(list(cost._codex_entries(store, 0))), 9)

    def test_a_codex_gemini_and_opencode_session_each_add_a_reply_and_another_project_adds_none(self):
        self.codex_session("cx1", self.repo)
        self.codex_session("cx-other", os.path.join(self.tmp, "elsewhere"))
        self.dump(os.path.join(self.gemini, "tmp", self.hash, "chats", "session-1.json"), {
            "sessionId": "gm1", "projectHash": self.hash, "startTime": self.ts, "lastUpdated": self.ts, "messages": [
                {"id": "u1", "timestamp": self.ts, "type": "user", "content": "hello"},
                {"id": "g1", "timestamp": self.ts, "type": "gemini", "content": "hi", "model": "gemini-2.5-pro",
                 "tokens": {"input": 800, "output": 40, "cached": 300, "thoughts": 10, "tool": 0, "total": 850},
                 "toolCalls": [{"id": "t1", "name": "read_file", "args": {"path": "a"}, "status": "success",
                                "timestamp": self.ts, "result": [{"functionResponse": {"response": {"output": "y" * 90}}}]}]}]})
        self.dump(os.path.join(self.xdg, "opencode", "storage", "session", "p1", "ses_o1.json"),
                  {"id": "ses_o1", "projectID": "p1", "directory": self.repo, "time": {"created": self.ms}})
        self.dump(os.path.join(self.xdg, "opencode", "storage", "message", "ses_o1", "msg_1.json"), {
            "id": "msg_1", "sessionID": "ses_o1", "role": "assistant", "modelID": "m", "providerID": "p",
            "time": {"created": self.ms}, "tokens": {"input": 500, "output": 30, "reasoning": 0,
                                                            "cache": {"read": 200, "write": 100}}})
        self.dump(os.path.join(self.xdg, "opencode", "storage", "part", "msg_1", "prt_1.json"), {
            "id": "prt_1", "messageID": "msg_1", "sessionID": "ses_o1", "type": "tool", "tool": "bash",
            "callID": "c9", "state": {"status": "completed", "input": {"command": "ls"}, "output": "z" * 200}})
        stores = cost.foreign_stores(self.repo)
        self.assertEqual(sorted(s.harness for s in stores), ["codex", "gemini", "opencode"])
        ctx = {}
        msgs, _ = cost.scan([self.folder] + stores, cost._since(30), ctx=ctx)
        self.assertEqual(sorted(m[1] for m in msgs), ["cx1", "gm1", "ses_o1"])
        got = cost.context_weeks(msgs, ctx, {})[week(self.ts)]
        self.assertEqual(got["replies"], 3)
        codex = next(u for _, s, u in msgs if s == "cx1")
        self.assertEqual((codex["input_tokens"], codex["cache_read_input_tokens"]), (400, 600))
        self.assertGreaterEqual(sum(got["sources"].values()), 300 + 90 + 200)

    def test_a_corrupt_codex_rollout_is_skipped_and_the_scan_goes_on(self):
        self.dump(os.path.join(self.codex, "sessions", "bad.jsonl"), [{"payload": "x"}])  # a non-dict payload
        self.dump(os.path.join(self.codex, "sessions", "bad2.jsonl"), [{"payload": {"cwd": self.repo, "id": "cxb"}},
            {"timestamp": self.ts, "type": "event_msg", "payload": {"type": "token_count", "info": "oops"}},
            {"timestamp": self.ts, "type": "event_msg", "payload": {"type": "token_count", "info": {
                "last_token_usage": {"input_tokens": "many", "cached_input_tokens": None, "output_tokens": 5}}}}])
        self.codex_session("cx2", self.repo)
        stores = cost.foreign_stores(self.repo)
        msgs, _ = cost.scan([self.folder] + stores, cost._since(30), ctx={})
        self.assertIn("cx2", [s for _, s, _ in msgs])

    def test_a_corrupt_opencode_time_reads_as_the_session_start_and_the_scan_goes_on(self):
        self.dump(os.path.join(self.xdg, "opencode", "storage", "session", "p1", "ses_o2.json"),
                  {"id": "ses_o2", "directory": self.repo, "time": {"created": self.ms}})
        self.dump(os.path.join(self.xdg, "opencode", "storage", "message", "ses_o2", "msg_a.json"),
                  {"id": "msg_a", "role": "assistant", "time": "soon", "tokens": {"input": 1, "output": 1}})
        self.dump(os.path.join(self.xdg, "opencode", "storage", "message", "ses_o2", "msg_b.json"),
                  {"id": "msg_b", "role": "assistant", "time": {"created": "never"}, "tokens": {}})
        stores = cost.foreign_stores(self.repo)
        msgs, _ = cost.scan([self.folder] + stores, cost._since(30), ctx={})
        self.assertIn("ses_o2", [s for _, s, _ in msgs])
        self.assertEqual({ts for ts, sid, _ in msgs if sid == "ses_o2"}, {cost._iso_ms(self.ms)})

    def test_a_corrupt_reply_of_an_old_session_is_placed_at_its_last_update(self):
        old = self.ms - 40 * 86400 * 1000
        root = os.path.join(self.xdg, "opencode", "storage")
        for sid, started, updated in (("resumed", old, str(self.ms)), ("bad_update", self.ms, "never")):
            self.dump(os.path.join(root, "session", "p1", sid + ".json"),
                      {"id": sid, "directory": self.repo, "time": {"created": started, "updated": updated}})
            for name, created in (("corrupt", "soon"), ("valid_old", str(old))):
                self.dump(os.path.join(root, "message", sid, name + ".json"),
                          {"id": sid + name, "role": "assistant", "time": {"created": created}, "tokens": {"input": 7}})
        messages, _ = cost.scan(cost.foreign_stores(self.repo), cost._since(30), ctx={})
        self.assertCountEqual([(ts, sid) for ts, sid, _ in messages],
                              [(cost._iso_ms(self.ms), sid) for sid in ("resumed", "bad_update")])

    def test_out_of_range_opencode_times_are_unknown_and_later_rows_still_read(self):  # T-14105: never the epoch
        root = os.path.join(self.xdg, "opencode", "storage")
        for sid, created in (("ses_good", self.ms), ("ses_bad", "bad")):
            self.dump(os.path.join(root, "session", "p1", sid + ".json"),
                      {"id": sid, "directory": self.repo, "time": {"created": created}})
            for i, stamp_ms in enumerate((-1, 10 ** 500, float("inf"), float("nan"))):
                mid = f"msg_{sid}_{i}"
                self.dump(os.path.join(root, "message", sid, mid + ".json"),
                          {"id": mid, "role": "assistant", "time": {"created": stamp_ms}, "tokens": {"input": 12}})
        mid = "msg_ses_bad_later"  # a later reply with a valid time is still read from the same session
        self.dump(os.path.join(root, "message", "ses_bad", mid + ".json"),
                  {"id": mid, "role": "assistant", "time": {"created": self.ms}, "tokens": {"input": 12}})
        stores = cost.foreign_stores(self.repo)
        recent, _ = cost.scan(stores, cost._since(30), ctx={})
        self.assertCountEqual([(ts[:19], sid) for ts, sid, _ in recent],
                              [(self.ts[:19], "ses_good")] * 4 + [(self.ts[:19], "ses_bad")])
        all_rows, _ = cost.scan(stores, "1970-01-01T00:00:00", ctx={})
        self.assertEqual([ts[:19] for ts, sid, _ in all_rows if sid == "ses_bad"], [self.ts[:19]],
                         "the four corrupt times are unknown and left out, not dated 1970")
        self.assertNotIn("1970-01-01T00:00:00", [ts[:19] for ts, _, _ in all_rows])

    def test_invalid_opencode_counts_do_not_break_weights_or_hide_valid_tokens(self):
        root = os.path.join(self.xdg, "opencode", "storage")
        self.dump(os.path.join(root, "session", "p1", "ses_bad_counts.json"),
                  {"id": "ses_bad_counts", "directory": self.repo, "time": {"created": self.ms}})
        self.dump(os.path.join(root, "message", "ses_bad_counts", "msg_counts.json"),
                  {"id": "msg_counts", "role": "assistant", "time": {"created": self.ms},
                   "tokens": {"input": "many", "output": 5, "cache": {"read": True, "write": -10}}})
        msgs, _ = cost.scan(cost.foreign_stores(self.repo), cost._since(30), ctx={})
        self.assertEqual(len(msgs), 1)
        self.assertEqual(cost.weighted(msgs[0][2]), cost.weighted({"output_tokens": 5}))

    def test_burden_keys_an_opencode_session_by_its_session_not_by_each_reply(self):
        for mid in ("msg_x", "msg_y"):
            self.dump(os.path.join(self.xdg, "opencode", "storage", "message", "ses_o3", mid + ".json"), {
                "id": mid, "role": "assistant", "time": {"created": self.ms}, "tokens": {"input": 1, "output": 1}})
            self.dump(os.path.join(self.xdg, "opencode", "storage", "part", mid, "prt.json"), {
                "id": "prt", "type": "tool", "tool": "bash", "callID": "c" + mid,
                "state": {"status": "completed", "input": {"command": "ls"}, "output": "z"}})
        self.dump(os.path.join(self.xdg, "opencode", "storage", "session", "p1", "ses_o3.json"),
                  {"id": "ses_o3", "directory": self.repo, "time": {"created": self.ms}})
        stores = cost.foreign_stores(self.repo)
        sessions = cost.burden([self.folder] + stores, cost._since(30))
        self.assertEqual(sorted(sessions), ["ses_o3"])  # one row for the session, not one per reply file
        self.assertEqual(sessions["ses_o3"]["turns"], 2)


class BareModelAlias(ForemanTestCase):  # T-8421 (T-7595): a review_cost event names its model by the bare alias fm audit runs
    def test_a_bare_alias_is_priced_to_its_claude_family_not_as_a_local_model(self):
        table = cost.prices()
        self.assertEqual(cost.model_family("haiku", table), ("haiku", False))
        self.assertEqual(cost.model_family("sonnet", table), ("sonnet", False))
        self.assertEqual(cost.model_family("qwen3:30b", table), ("local", False))
        got = cost.usd({"input": 1000, "output": 100, "turns": 2, "models": {"haiku": 2}}, table)
        self.assertFalse(got["local"], "a bare haiku alias is a Claude model, not this machine's")
        self.assertGreater(got["usd"], 0)
