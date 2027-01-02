"""T-13151: the always-loaded self-state digest. A tick computes the live anomalies (red first, each with the verb that
fixes it) into selfstate.json; the prompt hook only reads that file. Compute: the items and the file, from facts a test
gives (no git, no processes). Hook, Parity and TodaysMisses come with their steps."""
import json
import os
import shutil
import sys
import tempfile
import time
import types
import unittest
from types import SimpleNamespace
from unittest import mock

import helpers  # noqa: F401  (puts the plugin's lib on sys.path, as the other tests do)
from sampo import selfstate

NOW = 1_800_000_000.0
HOUR = 3600


def facts(**over):
    """A healthy fleet: every fact the digest reads, set to a value that is not red. Tests override what they name."""
    f = {"last_merge": NOW - 0.5 * HOUR, "trains_cut": [], "held": {}, "urgent_stalled": [], "orphans": 0,
         "nodes": {"node0": {"ok": True, "classes": 5}, "node1": {"ok": True, "classes": 5}},
         "run_alive": True, "parallel": 4, "load": 2.0, "ncpu": 16, "disk_free_gb": 120.0, "oom_kills": 0}
    f.update(over)
    return f


def by_key(items):
    return {i["key"]: i for i in items}


class Fit(unittest.TestCase):
    """T-14596: fit() cuts a block to a share in whole lines, says how many were left out, and never exceeds the share."""

    def test_a_short_block_is_left_alone(self):
        text = "Self-state (live; red first):\nok: a 1"
        self.assertEqual(selfstate.fit(text, 200), text)

    def test_a_long_block_keeps_whole_lines_and_counts_the_rest(self):
        lines = ["Self-state (live; red first):"] + [f"RED k{i}: {'y' * 70} -> sampo run" for i in range(12)]
        out = selfstate.fit("\n".join(lines), 200)
        self.assertLessEqual(len(out.encode("utf-8")), 200)
        kept = out.split("\n")[:-1]
        self.assertEqual(kept, lines[:len(kept)], "every kept line is a whole line of the block, in order")
        self.assertEqual(out.split("\n")[-1], f"(+{len(lines) - len(kept)} more; sampo doctor)")

    def test_a_share_too_small_for_its_tail_is_empty_not_cut_mid_line(self):
        self.assertEqual(selfstate.fit("x" * 300, 10), "")

    def test_a_one_line_message_with_no_room_is_dropped_not_cut_to_its_tail(self):
        self.assertEqual(selfstate.fit("Self-state stale: last tick 90 min ago (sampo doctor).", 50), "")

    def test_a_block_render_already_cut_keeps_its_omitted_count(self):
        lines = ["Self-state (live; red first):"] + [f"RED k{i}: {'y' * 70} -> sampo run" for i in range(12)]
        cut = selfstate.fit("\n".join(lines), 200)  # render's own cut, ending in its "(+N more)" line
        self.assertIn("more; sampo doctor)", cut)
        out = selfstate.fit(cut, 120)  # the hook's smaller room
        kept = out.split("\n")[:-1]
        self.assertLessEqual(len(out.encode("utf-8")), 120)
        self.assertEqual(kept, lines[:len(kept)], "every kept line is a whole line of the block, in order")
        self.assertEqual(out.split("\n")[-1], f"(+{len(lines) - len(kept)} more; sampo doctor)",
                         "the tail counts every line not kept, the cut's own omitted lines included")

    def test_compact_prompt_counts_prior_omissions_and_preserves_whole_commands(self):
        digest = selfstate.render([selfstate._item("node", "雪" * 50, True, "sampo workers") for _ in range(40)])
        self.assertIn("more; sampo doctor)", digest)
        self.assertEqual(selfstate.prompt(digest, 100), "Self-state: RED node -> sampo workers\n(+39 more; sampo doctor)")
        for cap in (0, 30, 52, 99, 104, 399):
            self.assertLessEqual(len(selfstate.prompt(digest, cap).encode("utf-8")), cap)
        healthy = selfstate.render([selfstate._item("node", "ok" * 200, False, "")])
        self.assertEqual(selfstate.prompt(healthy, 100), "Self-state: ok (sampo doctor)")

    def test_oversized_first_fault_survives_storage_and_the_prompt_budget(self):
        nodes = {f"node{i:028d}": {"ok": False} for i in range(48)}
        items = selfstate.compute({"nodes": nodes, "run_alive": False}, NOW)
        self.assertGreater(len(items[0]["value"].encode()), selfstate.CAP_BYTES)
        digest = selfstate.render(items, NOW)
        self.assertLessEqual(len(digest.encode()), selfstate.CAP_BYTES)
        self.assertIn("RED nodes -> sampo workers", digest)
        self.assertIn("RED run: not running -> sampo run", digest)
        self.assertEqual(selfstate.prompt(digest, 70), "Self-state: RED nodes -> sampo workers\n(+1 more; sampo doctor)")

    def test_the_full_digest_includes_its_omission_line_in_the_byte_limit(self):
        items = [selfstate._item("node", "雪" * 12, True, "sampo workers") for _ in range(40)]
        with mock.patch.object(selfstate, "CAP_BYTES", 115):
            out = selfstate.render(items)
        self.assertLessEqual(len(out.encode("utf-8")), 115)
        self.assertIn("more; sampo doctor)", out)


class Compute(unittest.TestCase):
    def test_healthy_fleet_has_no_red(self):
        items = selfstate.compute(facts(), NOW)
        self.assertFalse([i for i in items if i["red"]])

    def test_red_items_come_first_and_name_a_fix_verb(self):
        items = selfstate.compute(facts(last_merge=NOW - 5 * HOUR, load=40.0), NOW)
        reds = [i for i in items if i["red"]]
        self.assertTrue(reds)
        self.assertEqual([i["red"] for i in items], sorted((i["red"] for i in items), reverse=True))
        for i in reds:
            self.assertTrue(i["fix"], i)
            self.assertTrue(i["value"], i)
        self.assertEqual(by_key(items)["merge"]["fix"], "sampo lane train")

    def test_low_memory_is_red_at_the_floor_that_holds_a_lane_start(self):  # T-14539
        from sampo import core as c
        with mock.patch.object(c, "_mem_floor_default", return_value=6144.0):
            low, fine = (by_key(selfstate.compute(facts(mem_free_mb=x), NOW))["memory"] for x in (5000, 40000))
        self.assertEqual((low["red"], fine["red"], fine["value"]), (True, False, "39 GB available"))
        self.assertTrue(low["fix"])
        self.assertNotIn("memory", by_key(selfstate.compute(facts(mem_free_mb=None), NOW)))

    def test_none_facts_are_not_shown(self):
        # a source that could not be read is unknown: no item, rather than a false red or ok
        items = selfstate.compute(facts(run_alive=None, trains_cut=None, held=None), NOW)
        keys = set(by_key(items))
        self.assertNotIn("run", keys)
        self.assertNotIn("trains", keys)
        self.assertNotIn("held", keys)

    def test_inbox_flow_is_an_item_and_an_alarm_makes_it_red(self):  # T-13175: the in/out flow in the check-in digest
        ok = by_key(selfstate.compute(facts(inbox={"line": "flow: 3.1/day in, 2.0/day out", "alarm": []}), NOW))["inbox"]
        self.assertFalse(ok["red"])
        self.assertIn("flow:", ok["value"])
        bad = by_key(selfstate.compute(facts(inbox={"line": "flow: 9/day in", "alarm": ["user ask T-1 3d old"]}), NOW))["inbox"]
        self.assertTrue(bad["red"])
        self.assertEqual(bad["fix"], "sampo backlog")
        self.assertIn("user ask T-1", bad["value"])
        self.assertNotIn("inbox", by_key(selfstate.compute(facts(inbox=None), NOW)), "unknown: no item")

    def test_down_node_is_red(self):
        items = selfstate.compute(facts(nodes={"node2": {"ok": False, "classes": 0}}), NOW)
        self.assertTrue(by_key(items)["nodes"]["red"])

    def test_recent_worker_failure_count_never_replays_output_or_changes_availability(self):
        from sampo import workers
        reason = "test_example.One.test_broken AssertionError"
        rows = {"current": {"ok": True, "ran": [[NOW, 1]], "last_red": {"ts": NOW, "reason": reason}},
                "stale": {"ok": True, "ran": [[NOW, 1]], "last_red": {"ts": NOW - workers.LOSS_WINDOW_S - 1, "reason": reason}},
                "future": {"ok": True, "ran": [[NOW, 1]], "last_red": {"ts": NOW + 1, "reason": reason}},
                "damaged": {"ok": True, "ran": [[NOW, 1]], "last_red": {"ts": NOW, "reason": "/private/host\\nraw"}}}
        with mock.patch.object(workers, "health", return_value=rows) as read:
            nodes = selfstate._nodes(NOW)
        read.assert_called_once_with()
        item = by_key(selfstate.compute(facts(nodes=nodes), NOW))["nodes"]
        self.assertFalse(item["red"])
        self.assertIn("4/4 nodes up", item["value"])
        self.assertIn("1 with recent test failures", item["value"])
        self.assertNotIn("test_broken", repr(nodes))
        self.assertNotIn("private", repr(nodes))

    def test_run_not_alive_is_red(self):
        items = selfstate.compute(facts(run_alive=False), NOW)
        self.assertTrue(by_key(items)["run"]["red"])

    def test_render_stays_under_the_size_cap(self):
        # 60 red items of 100 bytes each would be 6 KB: the block stops at the cap, whole lines only, and says so
        items = [selfstate._item(f"k{i}", "x" * 80, True, "sampo run") for i in range(60)]
        text = selfstate.render(items, NOW)
        self.assertLessEqual(len(text.encode("utf-8")), selfstate.CAP_BYTES)
        self.assertLessEqual(selfstate.CAP_BYTES, 1500)
        self.assertIn("more; sampo doctor", text)
        for line in text.splitlines():
            if line.startswith("RED"):
                self.assertTrue(line.endswith("sampo run"), line)  # whole lines, each with its fix

    def test_tick_writes_the_file_and_survives_a_bare_directory(self):
        # no git, no run, no workers: gather reads what it can and never raises; the file is written atomically
        d = tempfile.mkdtemp()
        p = SimpleNamespace(dir=d, root=d, slug="t")
        got = selfstate.tick(p, now=NOW)
        path = os.path.join(d, selfstate.STATE)
        self.assertTrue(os.path.exists(path))
        with open(path, encoding="utf-8") as f:
            st = json.load(f)
        self.assertEqual(st["at"], NOW)
        self.assertIsInstance(st["items"], list)
        self.assertEqual(got["text"], st["text"])

    def test_tick_respects_staleness_read_by_the_hook(self):
        d = tempfile.mkdtemp()
        p = SimpleNamespace(dir=d, root=d, slug="t")
        selfstate.tick(p, now=time.time() - 3 * 60 * 60)  # three hours old
        self.assertIn("stale", selfstate.read(p, now=time.time()).lower())


class NodeClasses(unittest.TestCase):  # T-13151: the classes each node ran in the last hour, so an idle node reads idle
    def test_a_node_counts_the_classes_it_ran_in_the_last_hour_and_an_idle_one_reads_zero(self):
        import contextlib
        from unittest import mock
        from sampo import workers
        now = 1_800_000_000.0
        rows = {"node0": {"ok": True, "ran": [[now - 120, 5], [now - 2 * 3600, 9]]},
                "node1": {"ok": True, "ran": [[now - 2 * 3600, 4]]}}
        with mock.patch.object(workers, "health", return_value=rows), mock.patch.object(workers, "red_reason", return_value=""):
            nodes = selfstate._nodes(now)
        self.assertEqual(nodes["node0"]["classes"], 5, "the run two hours back is outside the hour")
        self.assertEqual(nodes["node1"]["classes"], 0, "a node with no run in the hour is idle")
        saved = {}
        row = {"ok": True}
        with mock.patch.object(workers, "health", side_effect=lambda: {"node2": row}), \
                mock.patch.object(workers, "_health_lock", side_effect=contextlib.nullcontext), \
                mock.patch.object(workers, "_save_state", side_effect=lambda path, data: saved.update(data)):
            workers.note_speed("node2", 3, 12.0, 0, 0.0)
        self.assertEqual(saved["node2"]["ran"][-1][1], 3)
        with mock.patch.object(workers, "health", return_value=saved):
            self.assertEqual(workers.ran_classes("node2", time.time()), 3)


class TodaysMisses(unittest.TestCase):
    """Each miss of 2026-12-12 shows red on its fixture, with the verb that fixes it."""

    def test_todays_misses_are_red_on_their_fixtures(self):
        # the misses the brief names: each one must show red with its own fix verb
        items = selfstate.compute(facts(
            last_merge=NOW - 5 * HOUR,
            trains_cut=["shape", "shape", "shape", "shape"],
            held={"changes asked, no round left": 17},
            urgent_stalled=[("T-1", 34.0)],
            orphans=8,
            nodes={"node0": {"ok": True, "classes": 5}, "node1": {"ok": True, "classes": 0}},
        ), NOW)
        m = by_key(items)
        for key in ("merge", "trains", "held", "urgent", "orphans", "nodes"):
            self.assertIn(key, m, key)
            self.assertTrue(m[key]["red"], key)
            self.assertTrue(m[key]["fix"], key)


class Hook(unittest.TestCase):
    """The prompt hook reads the file the tick wrote: no subprocess, under 5 ms, one line when it is missing or stale."""

    def setUp(self):
        self.d = tempfile.mkdtemp()
        self.p = SimpleNamespace(dir=self.d, root=self.d, slug="t")
        from sampo import hooks
        told = mock.patch.object(hooks, "_told_path", return_value=None)  # each call here is a session's first (T-14634)
        told.start()
        self.addCleanup(told.stop)

    def test_missing_file_adds_nothing_and_an_unreadable_one_says_so_in_one_line(self):
        # T-13806: a project no run ticks gets no line on every prompt (it broke two prompt-size budgets)
        self.assertEqual(selfstate.read(self.p, now=NOW), "")
        with open(selfstate._path(self.p), "w", encoding="utf-8") as f:
            f.write("{not json")
        text = selfstate.read(self.p, now=NOW)
        self.assertEqual(len(text.splitlines()), 1)
        self.assertIn("unreadable", text)

    def test_read_is_fast_and_runs_no_process(self):
        selfstate.tick(self.p, now=time.time())
        with mock.patch("subprocess.run", side_effect=AssertionError("no subprocess on the hook path")), \
                mock.patch("subprocess.Popen", side_effect=AssertionError("no subprocess on the hook path")):
            selfstate.read(self.p)  # warm
            times = []
            for _ in range(20):
                t0 = time.perf_counter()
                text = selfstate.read(self.p)
                times.append(time.perf_counter() - t0)
        self.assertTrue(text.startswith("Self-state"))
        self.assertLess(sorted(times)[len(times) // 2], 0.005)

    def test_prompt_hook_appends_the_block_and_keeps_its_reply(self):
        from sampo import hooks
        selfstate.tick(self.p, now=time.time())
        reply = {"hookSpecificOutput": {"hookEventName": "UserPromptSubmit", "additionalContext": "Sampo: x."}}
        with mock.patch.object(hooks, "_user_prompt_submit", return_value=reply), \
                mock.patch.object(hooks.c, "find_project", return_value=self.p), \
                mock.patch("subprocess.run", side_effect=AssertionError("no subprocess")), \
                mock.patch("subprocess.Popen", side_effect=AssertionError("no subprocess")):
            out = hooks.user_prompt_submit({"prompt": "hi", "session_id": "s"})
        ctx = out["hookSpecificOutput"]["additionalContext"]
        self.assertTrue(ctx.startswith("Sampo: x."))
        self.assertIn("Self-state", ctx)
        room = hooks.PROMPT_BUDGET - len("Sampo: x.") - 1  # the separator costs a character
        self.assertLessEqual(len(ctx.split("\n", 1)[1].encode("utf-8")), room)
        self.assertLessEqual(len(ctx), hooks.PROMPT_BUDGET)

    def test_prompt_hook_gives_the_self_state_block_the_room_the_note_leaves(self):
        # T-14596 fix round: the block is cut to the room under PROMPT_BUDGET, not to a fixed 200 bytes
        from sampo import hooks
        heading = "Self-state (live; red first):"
        long = heading + "\n" + "\n".join(f"RED k{i}: {'x' * 60} -> sampo run" for i in range(30))
        reply = {"hookSpecificOutput": {"hookEventName": "UserPromptSubmit", "additionalContext": "Sampo: x."}}
        with mock.patch.object(hooks, "_user_prompt_submit", return_value=reply), \
                mock.patch.object(hooks.c, "find_project", return_value=self.p), \
                mock.patch.object(selfstate, "read", return_value=long):
            out = hooks.user_prompt_submit({"prompt": "hi", "session_id": "s"})
        ctx = out["hookSpecificOutput"]["additionalContext"]
        block = ctx.split("\n", 1)[1]
        room = hooks.PROMPT_BUDGET - len("Sampo: x.") - 1  # the separator costs a character
        self.assertGreater(len(block.encode("utf-8")), 200, "the digest is not capped at 200 bytes any more")
        self.assertLessEqual(len(block.encode("utf-8")), room)
        self.assertLessEqual(len(ctx), hooks.PROMPT_BUDGET)
        self.assertTrue(block.startswith(heading), "the heading and the first whole line are kept")
        self.assertIn("more; sampo doctor)", block)
        self.assertTrue(ctx.startswith("Sampo: x."))

    def test_prompt_reserves_the_separator_and_never_trims_an_existing_note_or_outline(self):
        from sampo import hooks
        for n in (0, 199, 200, 355, 399, 400, 1200):
            body = "x" * n
            state = "Self-state:\n" + "雪" * 62 + "ok"
            reply = {"hookSpecificOutput": {"hookEventName": "UserPromptSubmit", "additionalContext": body}}
            with self.subTest(n=n), mock.patch.object(hooks, "_user_prompt_submit", return_value=reply), \
                    mock.patch.object(hooks.c, "find_project", return_value=self.p), \
                    mock.patch.object(selfstate, "read", return_value=state):
                result = hooks.user_prompt_submit({"prompt": "hi", "session_id": "s"})
                ctx = result["hookSpecificOutput"]["additionalContext"]
                self.assertTrue(ctx.startswith(body))
                self.assertLessEqual(len(ctx), max(n, 400))
                self.assertLessEqual(len(ctx[n:].encode()), max(0, 400 - n))
                if n <= 199:
                    self.assertEqual(ctx, "\n".join(filter(None, (body, state))))
                elif n >= 399:
                    self.assertEqual(ctx, body)

    def test_blocking_reply_is_returned_untouched(self):
        from sampo import hooks
        block = {"decision": "block", "reason": "state answer"}
        with mock.patch.object(hooks, "_user_prompt_submit", return_value=block), \
                mock.patch.object(hooks.c, "find_project", return_value=self.p):
            self.assertEqual(hooks.user_prompt_submit({"prompt": "status"}), block)


class Parity(unittest.TestCase):
    """A run worker turn and sampo code carry the block the prompt hook carries, from the same file."""

    def setUp(self):
        self.d = tempfile.mkdtemp()
        self.p = SimpleNamespace(dir=self.d, root=self.d, slug="t")
        selfstate.tick(self.p, now=time.time())

    def test_run_and_hook_read_the_same_text(self):
        from sampo import smith
        with mock.patch.object(selfstate.c, "find_project", return_value=self.p):
            block = smith.selfstate_block(self.d)
        self.assertEqual(block, selfstate.read(self.p) + "\n\n")

    def test_no_project_adds_nothing(self):
        from sampo import smith
        with mock.patch.object(selfstate.c, "find_project", return_value=None):
            self.assertEqual(smith.selfstate_block(self.d), "")

    def test_both_worker_paths_carry_the_block(self):
        import inspect
        from sampo import smith
        self.assertIn("selfstate_block(self.root)", inspect.getsource(smith.Run.work))  # the CLI worker's prompt
        self.assertIn("selfstate_block(self.root)", inspect.getsource(smith.Run.phase))  # sampo code's system prompt


class GatherFacts(unittest.TestCase):  # T-14057: the six facts gather() read as None, each from a source a test plants
    def brief(self, tid, status="active", priority="normal", stop=""):
        from sampo import core as c
        b = c.Brief.new(tid, f"task {tid}", "FIX", "S", now="2026-01-01T00:00:00Z")
        b.meta["status"], b.meta["priority"], b.meta["lane"] = status, priority, f"/lanes/{tid}"
        if stop:
            b.meta["lane_stop"] = stop
        return b

    def test_held_counts_parked_lanes_by_stop(self):
        stamp = "2026-12-20T10:00:00Z"  # lanes._stop reads "kind stamp arg"
        briefs = [self.brief("T-1", "planned", stop=f"conflict {stamp} x"),
                  self.brief("T-2", "planned", stop=f"conflict {stamp} x"),
                  self.brief("T-3", "planned", stop=f"refused {stamp} x"), self.brief("T-4", "planned", stop=f"merged {stamp} x")]
        self.assertEqual(selfstate._held(briefs), {"conflict": 2, "refused": 1})

    def test_urgent_stalled_names_idle_urgent_lanes_in_hours(self):
        from sampo import lanes
        briefs = [self.brief("T-1", priority="urgent"), self.brief("T-2")]
        with mock.patch.object(lanes, "stalled", return_value={"T-1": 180.0, "T-2": 300.0}):
            self.assertEqual(selfstate._urgent_stalled(None, briefs), [("T-1", 3.0)])

    def test_building_separates_orphaned_lanes_from_the_ones_in_parallel(self):
        from sampo import lanes
        briefs = [self.brief("T-1"), self.brief("T-2"), self.brief("T-3", "planned")]
        with mock.patch.object(lanes, "_cwds", return_value=set()), \
                mock.patch.object(lanes, "orphaned", side_effect=lambda b, busy, now: b.id == "T-2"):
            self.assertEqual(selfstate._building(briefs, NOW), (1, 1))

    def test_train_cuts_are_the_trailing_run_of_trains_that_landed_nothing(self):
        events = [{"data": {"lanes": ["T-1"]}}, {"data": {"lanes": [], "left_out": ["T-2", "T-3"]}},
                  {"data": {"lanes": []}}]
        with mock.patch.object(selfstate.c, "ledger_events", return_value=events):
            self.assertEqual(selfstate._train_cuts(None, NOW), ["2 lanes left out", "nothing landed"])

    def test_oom_kills_count_the_kernel_lines_of_the_last_hour(self):
        out = "Out of memory: Killed process 311 (node) total-vm:1kB\nusb 1-1: new device\nKilled process 402 (x)\n"
        with mock.patch.object(selfstate.subprocess, "run", return_value=SimpleNamespace(returncode=0, stdout=out)):
            self.assertEqual(selfstate._oom_kills(), 2)
        with mock.patch.object(selfstate.subprocess, "run", return_value=SimpleNamespace(returncode=1, stdout="")):
            self.assertIsNone(selfstate._oom_kills())

    def test_gather_fills_the_six_facts_and_says_none_for_an_unreadable_source(self):
        from sampo import core as c
        from sampo import lanes
        p = SimpleNamespace(dir=tempfile.mkdtemp(), root=tempfile.mkdtemp(), lane=None, slug="x")
        briefs = [self.brief("T-1", "active", stop="conflict 2026-12-20T10:00:00Z x")]
        fixed = {(selfstate, "_last_merge"): NOW, (selfstate, "_nodes"): None, (selfstate, "_run_alive"): True,
                 (selfstate, "_inbox"): None, (selfstate, "_oom_kills"): 0, (selfstate, "_orphan_waits"): 0, (c, "load_briefs"): briefs,
                 (c, "ledger_events"): [], (lanes, "_cwds"): set(), (lanes, "orphaned"): 0, (lanes, "stalled"): {}}
        for (owner, name), value in fixed.items():
            patch = mock.patch.object(owner, name, return_value=value)
            patch.start()
            self.addCleanup(patch.stop)
        got = selfstate.gather(p, NOW)
        for key, want in (("trains_cut", []), ("held", {"conflict": 1}), ("urgent_stalled", []), ("orphans", 0),
                          ("parallel", 1), ("oom_kills", 0)):
            self.assertEqual(got[key], want, key)
        with mock.patch.object(c, "load_briefs", side_effect=OSError("unreadable")):
            self.assertIsNone(selfstate.gather(p, NOW)["held"])

    def test_orphaned_wait_loops_are_counted_as_the_sweep_judges_them_and_apart_from_lanes(self):
        from sampo import ideas
        proc = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, proc, True)
        for name in ("11", "12", "13", "self"):
            os.mkdir(os.path.join(proc, name))
        with mock.patch.object(ideas, "PROC", proc), \
                mock.patch.object(ideas, "_reapable_waiter", side_effect=lambda pid, now: pid in (11, 13)):
            self.assertEqual(selfstate._orphan_waits(NOW), 2)
        with mock.patch.object(ideas, "PROC", os.path.join(proc, "none")):
            self.assertIsNone(selfstate._try(selfstate._orphan_waits, NOW), "no process table: unknown, not zero")
        got = by_key(selfstate.compute(facts(orphans=0, orphan_lanes=3), NOW))
        self.assertFalse(got["orphans"]["red"], "three lanes are no wait loops")
        self.assertTrue(got["orphan-lanes"]["red"])
        self.assertNotIn("orphan-lanes", by_key(selfstate.compute(facts(orphan_lanes=0), NOW)))


class TmpQuota(unittest.TestCase):  # T-13534: what this user holds of a /tmp in memory, as the kernel says
    def share(self, blocks=(100, 90), files=(100, 90), mine=None, tmpfs=True):
        whole = types.SimpleNamespace(f_blocks=blocks[0], f_bavail=blocks[1], f_files=files[0], f_favail=files[1])
        with mock.patch.object(selfstate, "_tmp_is_tmpfs", return_value=tmpfs), mock.patch.object(os, "statvfs", return_value=whole), \
                mock.patch.object(selfstate, "_tmp_quota", return_value=mine):
            return selfstate._tmp_share("/tmp")

    def test_the_nearest_limit_counts_space_or_files_the_users_or_everybodys(self):
        self.assertAlmostEqual(self.share(), 0.1)
        self.assertAlmostEqual(self.share(mine=(5_400, 26_000, 70, 0)), 5.4 / 26)
        self.assertAlmostEqual(self.share(files=(100, 5)), 0.95)
        self.assertAlmostEqual(self.share(mine=(1, 100, 80, 100)), 0.8)
        self.assertIsNone(self.share(tmpfs=False))

    def test_red_from_three_quarters_and_no_line_where_it_is_unknown(self):
        items = by_key(selfstate.compute(facts(tmp_share=0.75), NOW))
        self.assertTrue(items["tmp"]["red"])
        self.assertIn("scratch", items["tmp"]["fix"])
        self.assertNotIn("claude-ops", items["tmp"]["fix"], "no one machine's folder in the advice")
        self.assertFalse(by_key(selfstate.compute(facts(tmp_share=0.5), NOW))["tmp"]["red"])
        self.assertNotIn("tmp", by_key(selfstate.compute(facts(tmp_share=None), NOW)))

    @unittest.skipUnless(sys.platform == "linux", "the kernel's own count")
    def test_the_kernel_is_asked_and_its_answer_has_four_numbers_or_none(self):
        got = selfstate._tmp_quota("/tmp")
        self.assertTrue(got is None or len(got) == 4 and all(isinstance(x, int) and x >= 0 for x in got), got)

    def test_the_quota_is_read_only_where_tmp_is_a_tmpfs(self):  # T-13534: a /tmp on disk has no per-user quota to be red against
        mounts = "tmpfs /tmp tmpfs rw 0 0\n/dev/sda1 / ext4 rw 0 0\n"
        with mock.patch("builtins.open", mock.mock_open(read_data=mounts)):
            self.assertTrue(selfstate._tmp_is_tmpfs("/tmp/claude-1000"))
            self.assertFalse(selfstate._tmp_is_tmpfs("/var/tmp/claude-1000"))


if __name__ == "__main__":
    unittest.main()
