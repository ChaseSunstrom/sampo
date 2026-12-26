"""T-1057: the forever loop. With fm loop on, an empty queue starts an improvement round on its own (fm next names it,
the Stop drive continues into it); a round's brief says what shipped since the last one and runs a brainstorm past every
earlier one; two dry rounds in a row end the loop with a recorded decision."""
import json
import os
import time
import unittest

from helpers import ForemanTestCase

from sampo import core as c


def parse(proc):
    out = proc.stdout.strip()
    return json.loads(out) if out.startswith("{") else None


class Loop(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")

    def stop(self, msg="Done."):
        return parse(self.hook("Stop", {"stop_hook_active": False, "last_assistant_message": msg, "session_id": "sess-1"})) or {}

    def project_dir(self):
        return c.find_project(self.repo).dir

    def test_on_off_and_an_empty_queue_names_the_round(self):
        self.assertIn("off", self.fm("loop").stdout)
        self.assertIn("queue is empty", self.fm("next").stdout)
        self.fm("loop", "on")
        self.assertIn("on", self.fm("loop").stdout)
        nxt = self.fm("next").stdout
        self.assertIn("forever loop round 1", nxt)
        self.assertIn("fm loop round", nxt)
        tid = json.loads(self.fm("task", "new", "Real work", "--type", "FIX", "--tier", "S", "--json").stdout)["id"]
        self.assertNotIn("forever loop", self.fm("next").stdout, "queued work comes first")
        self.fm("task", "drop", tid, "test")
        self.fm("loop", "off")
        self.assertIn("queue is empty", self.fm("next").stdout)

    def test_a_round_brief_says_what_shipped_and_runs_past_earlier_brainstorms(self):
        d = os.path.join(self.project_dir(), "research", "brainstorm-20260101-000000")
        os.makedirs(d)
        with open(os.path.join(d, "ideas.md"), "w", encoding="utf-8") as f:
            f.write("# Ideas\n- an old idea\n")
        self.fm("loop", "on")  # the round reports what shipped since the loop began
        tid = self.fm_json("task", "new", "Shipped thing", "--type", "CLEAN", "--tier", "S", "--ac", "ok :: true",
                           "--step", "a")["id"]
        self.fm("focus", tid)
        self.fm("task", "finish", tid, "--run", "true", "--audit", "self check")
        brief = self.fm("loop", "round").stdout
        self.assertIn("round 1", brief)
        self.assertIn("Shipped thing", brief)  # what shipped since the loop started
        self.assertIn("fm ideas", brief)
        self.assertIn(os.path.join(d, "ideas.md"), brief)  # --seen every earlier run
        self.assertIn("fm loop yield", brief)
        self.assertIn("forever loop round 2", self.fm("next").stdout)

    def test_a_round_ahead_of_pace_drops_the_ideas_fan_out(self):
        # T-1966: the brief sent the model to fm ideas while usage was ahead of pace and its lens subagents waited
        from unittest import mock
        from sampo import loop as sloop
        self.fm("loop", "on")
        p = c.find_project(self.repo)
        with mock.patch("sampo.budget.degrade", return_value=None):
            self.assertIn("fm ideas --pack", sloop.round_brief(p))
        with mock.patch("sampo.budget.degrade", return_value="weekly usage 80%"):
            brief = sloop.round_brief(p)
        self.assertNotIn("fm ideas", brief)
        self.assertIn("Optional work is dropped (weekly usage 80%)", brief)  # or the spent risk budget: not usage
        self.assertIn("isn't counted dry", brief)  # T-1990: T-1986's rule, said where the yield is asked for

    def test_a_main_thread_round_names_the_lenses_to_sweep(self):
        # T-2004: "review what shipped" alone shrank rounds to 1-3 follow-ups and the user asked for breadth again
        from unittest import mock
        from sampo import loop as sloop
        self.fm("loop", "on")
        with mock.patch("sampo.budget.degrade", return_value="weekly usage 80%"):
            brief = sloop.round_brief(c.find_project(self.repo))
        self.assertIn("one grounded idea per lens", brief)
        for lens in sloop.MAIN_LENSES:
            self.assertIn(lens, brief)

    def test_an_unbalanced_round_is_told_to_queue_product_work_first(self):
        # T-5705 (the user: "I dont want you to get stuck in analysis paralysis doing micro optimizations")
        from types import SimpleNamespace as Brief
        from unittest import mock
        from sampo import loop as sloop
        self.fm("loop", "on")
        p = c.find_project(self.repo)

        def brief(*types):
            done = [Brief(id=f"T-{i}", title="x", type=t) for i, t in enumerate(types)]
            with mock.patch.object(sloop, "shipped", return_value=(done, [])):
                return sloop.round_brief(p)
        self.assertIn("50% of these are features and fixes, 50% are performance work", brief(*["PERFORMANCE", "FIX"] * 4))
        self.assertIn("Effort is off balance", brief(*["CLEAN"] * 5, *["FEATURE"] * 4), "too little the user sees")
        self.assertNotIn("Effort", brief(*["FEATURE", "FIX", "FIX", "PERFORMANCE"] * 3))
        self.assertNotIn("Effort", brief(*["PERFORMANCE"] * 3), "three tasks say nothing")

    def test_a_round_lists_what_recent_work_left_behind_learned_from_history(self):
        # T-2073: the user had to ask for the site, skills and playbooks to catch up; no folder list, the repo's own
        # history says what usually moves with what
        import subprocess
        from sampo import loop as sloop

        def commit(files, msg):
            for path, text in files.items():
                os.makedirs(os.path.dirname(os.path.join(self.repo, path)) or self.repo, exist_ok=True)
                with open(os.path.join(self.repo, path), "a", encoding="utf-8") as f:
                    f.write(text)
            subprocess.run(["git", "-C", self.repo, "add", *files], check=True)
            subprocess.run(["git", "-C", self.repo, "commit", "-qm", msg], check=True)
        hub = {"CHANGELOG.md": "- x\n"}  # in every commit: its weak links must never add up to "owed"
        for i in range(3):
            commit({**hub, "old.txt": f"{i}\n"}, f"old {i}")
        for i in range(4):
            commit({**hub, "lib.py": f"x{i} = 1\n", "site/page.html": f"<p>{i}</p>\n"}, f"both {i}")
        p = c.find_project(self.repo)
        self.assertEqual(sloop.lag(p), [], "everything that moves together just moved")
        for i in range(4):  # the page now moves with the code half the time, and missed the last 4
            commit({**hub, "lib.py": f"y{i} = 1\n"}, f"code {i}")
        left = sloop.lag(p)
        self.assertEqual(left, ["- site/page.html: owes ~2.0 updates (lib.py changed in 4 commits since it last did; "
                                "they move together 50% of the time)"])  # old.txt: 27% with the hub, 8 commits: noise
        self.fm("loop", "on")
        brief = sloop.round_brief(p)
        self.assertIn("- site/page.html: owes", brief)
        self.assertIn("Surfaces: every area of this repo (CHANGELOG.md, README.md, lib.py, old.txt, site)", brief)
        os.rename(os.path.join(self.repo, ".git"), os.path.join(self.repo, "git-gone"))
        self.assertIsNone(sloop.lag(p))  # no history is unknown, never "nothing owed"

    def test_a_round_lists_the_asks_no_brainstorm_predicted(self):
        # T-2076: the round brief carries the brainstorms' misses, so the main thread asks what would have caught them
        import re
        from sampo import loop as sloop
        p = c.find_project(self.repo)
        d = os.path.join(p.dir, "research", "brainstorm-20250101-000000")
        os.makedirs(d)
        with open(os.path.join(d, "ideas.json"), "w") as f:
            json.dump({"lenses": {"user value": ["Speed up the parser"]}, "created": "2025-01-01T00:00:00Z"}, f)
        out = self.fm("capture", "Add more playbooks for every stage", "--source", "user").stdout
        tid = re.search(r"T-\d+", out).group(0)
        self.fm("loop", "on")
        brief = sloop.round_brief(p)
        self.assertIn("Asks no brainstorm predicted", brief)
        self.assertIn(f"- {tid}: Add more playbooks for every stage", brief)

    def test_next_names_a_finished_brainstorm_nobody_grounded_and_a_run_that_died(self):  # T-6004
        from sampo import watch
        p = c.find_project(self.repo)
        d = os.path.join(p.dir, "research", "brainstorm-20260101-000000")
        os.makedirs(d)
        ideas = os.path.join(d, "ideas.md")
        with open(ideas, "w", encoding="utf-8") as f:
            f.write("# Ideas\n- Speed up the parser\n- Cache the lenses\n")
        two_h = time.time() - 2 * 3600
        os.utime(ideas, (two_h, two_h))
        os.utime(d, (two_h, two_h))
        self.assertIn("2 idea(s) not grounded", watch.brainstorm_note(p))
        with open(os.path.join(p.dir, "research", "brainstorm-20260101-grounded.md"), "w", encoding="utf-8") as f:
            f.write("grounded\n")  # a research note newer than the ideas grounds them
        self.assertEqual(watch.brainstorm_note(p), "")
        died = os.path.join(p.dir, "research", "brainstorm-20260102-000000")  # no ideas.md: the run stopped
        os.makedirs(died)
        with open(os.path.join(died, "status.json"), "w", encoding="utf-8") as f:
            json.dump({"started": "2026-01-02T00:00:00Z", "lenses": ["a"], "rounds": 1}, f)
        os.utime(died, (two_h, two_h))
        self.assertIn("it died", watch.brainstorm_note(p))
        self.assertIn("brainstorm-20260102-000000", self.fm("next").stdout)

    def test_the_night_grounds_a_brainstorm_and_next_says_so_until_somebody_has(self):  # T-6004
        from sampo import night, watch
        p = c.find_project(self.repo)
        self.fm("task", "new", "Speed up the config parser", "--type", "FEATURE", "--tier", "S", "--ac", "ok :: true", "--step", "s")
        self.assertNotIn("brainstorm ground", [n for n, *_ in night.jobs(p)])
        d = os.path.join(p.dir, "research", "brainstorm-20260101-000000")
        os.makedirs(d)
        ideas = os.path.join(d, "ideas.md")
        with open(ideas, "w", encoding="utf-8") as f:
            f.write("# Ideas\n\n## Round 1\n- Speed up the config parser again\n- Zebra crossing choreography for umbrellas\n"
                    "\n## New ideas per lens\n- speed: 2\n")
        old = time.time() - 5 * 86400  # five days: the line went silent after one
        os.utime(ideas, (old, old))
        os.utime(d, (old, old))
        self.assertIn("2 idea(s) not grounded 120 h", watch.brainstorm_note(p))
        self.assertIn("brainstorm ground", [n for n, *_ in night.jobs(p)])
        out = self.fm("night", "--only", "brainstorm ground", "--json").stdout
        [row] = json.loads(out)["ran"]
        self.assertEqual((row["name"], row["exit"]), ("brainstorm ground", 0), row)
        self.assertIn("1 of 2 idea(s) match nothing", row["tail"])
        with open(d + "-grounded.md", encoding="utf-8") as f:
            text = f.read()
        self.assertIn("- Speed up the config parser again: near T-0001 (open), Speed up the config parser", text)
        self.assertIn("## Nothing like it found (1)\n- Zebra crossing choreography for umbrellas\n", text)
        self.assertIn("no code was read", text)
        self.assertIn("the night grounded brainstorm-20260101-000000: 1 of 2", watch.brainstorm_note(p))
        self.assertNotIn("brainstorm ground", [n for n, *_ in night.jobs(p)], "once is enough")
        os.utime(d + "-grounded.md", (old + 3600, old + 3600))
        self.assertEqual(watch.brainstorm_note(p), "", "said for a day")

    def test_a_budget_limited_round_leaves_the_dry_streak_alone(self):
        # T-1986: with optional work dropped there is no ideas fan-out; a spent budget ended the loop as "2 dry rounds"
        from unittest import mock
        from sampo import loop as sloop
        self.fm("loop", "on")
        p = c.find_project(self.repo)
        with mock.patch("sampo.budget.degrade", return_value="today's risk budget is spent"):
            for _ in range(3):
                s, stop = sloop.record_yield(p, 1)
        self.assertFalse(stop)
        self.assertEqual(s["dry"], 0)
        self.assertTrue(s["limited"])
        self.assertIn("on", self.fm("loop").stdout)

    def test_two_dry_rounds_end_the_loop_with_a_decision(self):
        self.fm("loop", "on")
        self.fm("loop", "round")
        self.fm("loop", "yield", "1")
        self.assertIn("on", self.fm("loop").stdout, "one dry round is not the end")
        self.fm("loop", "round")
        self.fm("loop", "yield", "6")  # a fruitful round resets the count
        self.fm("loop", "round")
        self.fm("loop", "yield", "0")
        self.fm("loop", "round")
        out = self.fm("loop", "yield", "2").stdout
        self.assertIn("off", out)
        self.assertIn("off", self.fm("loop").stdout)
        self.assertIn("forever loop", self.fm("decide", "--list").stdout)
        self.assertIn("queue is empty", self.fm("next").stdout)

    def test_the_loop_says_what_it_shipped(self):
        # T-2011: a loop that ran for days ended with only its round number; how much it got done went unsaid
        self.fm("loop", "on")
        p = c.find_project(self.repo)
        s = c.read_meta(p)["loop"]
        c.update_meta(p, loop=dict(s, started=c.iso(time.time() - 7200)))  # clear of the clock's second
        with open(os.path.join(p.dir, "ledger.jsonl"), "a", encoding="utf-8") as f:
            f.write(json.dumps({"ts": c.iso(time.time() - 3600), "event": "task_done", "task": "T-0001"}) + "\n")
        self.fm("loop", "round")
        self.fm("loop", "yield", "0")
        self.assertIn("1 round, 1 task closed since", self.fm("loop").stdout)
        self.fm("loop", "round")
        self.fm("loop", "yield", "1")
        self.assertIn("2 rounds, 1 task closed since", self.fm("decide", "--list").stdout)
        self.fm("loop", "on")
        self.assertIn("0 rounds, 0 tasks closed since", self.fm("loop", "off").stdout, "a new run counts afresh")

    def test_the_drive_holds_the_loop_while_the_genesis_round_is_open(self):
        # T-2466: with fm drive --round-first on, the Stop hook still pushed the next loop round (a brainstorm of new
        # work), which the user's steer holds until the Genesis round is done
        g = os.path.join(self.project_dir(), "research", "genesis")
        os.makedirs(os.path.join(g, "gen-1"))
        for rel in ("gen-0.md", "gen-1/seed.md"):
            with open(os.path.join(g, rel), "w", encoding="utf-8") as f:
                f.write("# x\n")
        self.fm("autonomy", "full")
        self.fm("loop", "on")
        self.fm("drive", "on", "--round-first", "on")
        self.assertNotIn("fm loop round", self.stop().get("reason", ""))

    def test_the_drive_continues_into_each_round(self):
        self.fm("autonomy", "full")
        self.assertNotIn("fm loop round", self.stop().get("reason", ""))
        self.fm("loop", "on")
        r = self.stop()
        self.assertEqual(r.get("decision"), "block")
        self.assertIn("fm loop round", r["reason"])
        self.assertEqual(self.stop().get("decision"), None, "a round not started yet is pushed once, not fifty times")
        self.fm("loop", "round")
        self.assertEqual(self.stop().get("decision"), "block", "the next round is pushed after this one ran")

    def test_fm_ui_carries_the_loop(self):
        self.fm("loop", "on")
        self.fm("loop", "round")
        v = self.fm_json("ui")
        self.assertEqual(v["loop"]["on"], True)
        self.assertEqual(v["loop"]["round"], 1)


class LagKept(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")

    def test_a_decision_naming_a_lagging_file_mutes_it_until_the_file_changes(self):
        # T-2075: a file fm decide kept (why it stays) was listed again every round
        import subprocess
        from unittest import mock
        from sampo import loop as sloop

        def commit(path, date):
            with open(os.path.join(self.repo, path), "a", encoding="utf-8") as f:
                f.write(date + "\n")
            subprocess.run(["git", "-C", self.repo, "add", path], check=True)
            subprocess.run(["git", "-C", self.repo, "commit", "-qm", "c"], check=True,
                           env={**os.environ, "GIT_COMMITTER_DATE": date + "T12:00:00", "GIT_AUTHOR_DATE": date + "T12:00:00"})
        commit("page.html", "2026-01-01")
        commit("data.py", "2026-01-01")
        p = c.find_project(self.repo)
        drift = [("page.html", 2.0, "lib.py", 4, 0.5), ("data.py", 2.0, "lib.py", 4, 0.5)]
        with mock.patch("sampo.map.drift", return_value=drift):
            self.assertEqual(len(sloop.lag(p)), 2)
            with open(os.path.join(p.dir, "decisions.md"), "a", encoding="utf-8") as f:
                f.write("| 2026-01-02 | [x] page.html stays: nothing in it changes with lib.py | why |\n")
            left = sloop.lag(p)  # "a.py" must not match inside "data.py", nor "page.html" inside "mypage.html"
            self.assertEqual([x.split(":")[0] for x in left], ["- data.py"])
            commit("page.html", "2026-02-01")  # changed after the decision: listed again
            self.assertEqual(len(sloop.lag(p)), 2)


class LoopReview(ForemanTestCase):
    """T-1057 review: the dry stop is Foreman's, not the model's memory; a yield counts once; a new round is progress."""
    def setUp(self):
        super().setUp()
        self.fm("init")

    def test_a_round_left_without_a_yield_counts_the_tasks_it_queued(self):
        self.fm("loop", "on")
        self.fm("loop", "round")
        self.assertIn("fm loop round --next", self.fm("next").stdout, "a drained open round is ended with --next")
        self.age_round()
        self.fm("loop", "round", "--next")  # nothing queued in round 1 and no yield: dry, counted by Foreman
        self.assertIn("1 dry", self.fm("loop").stdout)
        self.age_round()
        self.fm("loop", "round", "--next")  # round 2: dry again, so the loop ends
        self.assertIn("off", self.fm("loop").stdout)

    def age_round(self, minutes=20):
        p = c.find_project(self.repo)
        s = dict(c.read_meta(p)["loop"])
        s["last"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(time.time() - minutes * 60))
        c.update_meta(p, loop=s)

    def test_next_on_a_round_that_just_started_reprints_it(self):
        # T-2569: three fm loop round --next calls to read the brief ended two rounds dry and switched the loop off
        self.fm("loop", "on")
        self.fm("loop", "round")
        for _ in range(3):
            again = self.fm("loop", "round", "--next").stdout
            self.assertIn("round 1", again)
        out = self.fm("loop").stdout
        self.assertIn("round 1", out)
        self.assertNotIn("dry", out)
        self.assertIn("on", out)

    def test_reading_the_open_round_again_does_not_advance_it(self):
        # T-1153: a second fm loop round mid-round (re-reading the brief) counted round 1 dry and started round 2
        self.fm("loop", "on")
        self.fm("loop", "round")
        again = self.fm("loop", "round").stdout
        self.assertIn("round 1", again)
        self.assertIn("fm loop yield", again)
        out = self.fm("loop").stdout
        self.assertIn("round 1", out)
        self.assertNotIn("dry", out)
        self.fm("loop", "yield", "5")
        self.fm("loop", "round")  # a recorded yield closes the round: the next call starts round 2
        self.assertIn("round 2", self.fm("loop").stdout)

    def test_tasks_captured_during_a_round_are_its_yield(self):
        self.fm("loop", "on")
        self.fm("loop", "round")
        for i in range(4):
            self.fm("capture", f"idea {i}", "--source", "self")
        self.fm("loop", "round", "--next")
        out = self.fm("loop").stdout
        self.assertNotIn("dry", out)
        self.assertIn("round 2", out)

    def test_a_round_takes_one_yield(self):
        self.fm("loop", "on")
        self.fm("loop", "round")
        self.fm("loop", "yield", "0")
        self.assertNotEqual(self.fm("loop", "yield", "0", check=False).returncode, 0, "a second yield for one round")
        self.assertIn("on", self.fm("loop").stdout)

    def test_yield_before_any_round_is_refused(self):
        self.fm("loop", "on")
        self.assertNotEqual(self.fm("loop", "yield", "4", check=False).returncode, 0)

    def test_a_new_round_resets_the_drive_cap(self):
        self.fm("autonomy", "full")
        self.fm("loop", "on")
        gate = os.path.join(c.find_project(self.repo).dir, "gate.json")
        parse(self.hook("Stop", {"stop_hook_active": False, "last_assistant_message": "x", "session_id": "sess-1"}))
        with open(gate) as f:
            g = json.load(f)
        g["drive"]["sess-1"]["count"] = 49
        with open(gate, "w") as f:
            json.dump(g, f)
        self.fm("loop", "round")
        r = parse(self.hook("Stop", {"stop_hook_active": False, "last_assistant_message": "x", "session_id": "sess-1"})) or {}
        self.assertEqual(r.get("decision"), "block")
        with open(gate) as f:
            self.assertLess(json.load(f)["drive"]["sess-1"]["count"], 5, "a round started is progress, not a spin")

    def test_round_brief_quotes_seen_paths_and_survives_a_missing_git(self):
        d = os.path.join(c.find_project(self.repo).dir, "research", "brainstorm-1 x")
        os.makedirs(d)
        with open(os.path.join(d, "ideas.md"), "w", encoding="utf-8") as f:
            f.write("- an idea\n")
        self.fm("loop", "on")
        self.fm("loop", "round")
        out = self.fm("loop", "round", env={"PATH": "/nonexistent"}).stdout
        self.assertIn("'", out.split("--seen", 1)[1].split("\n", 1)[0])  # the path with a space is quoted


if __name__ == "__main__":
    unittest.main()
