"""T-10642: hazard cards. A scheduled routine (sampo do foresight-mine) reads the ledger's red events (lane_train_red,
lane_train_shape_cull, trunk_red_shape, with the files and rule fields T-10636 adds) over a 14 day window and writes one
card per file (the classes that went red after it changed, counts, the last lane) and one per rule; sampo hazards PATH
prints a file's card. A pure function over events: no model, no process, the same output on a second run. The clock is
pinned (FOREMAN_NOW) so the decay is exact."""
import datetime
import json
import os
import subprocess
from unittest import mock

from helpers import ForemanTestCase

from sampo import core as c
from sampo import hazards as hz

T0 = datetime.datetime(2026, 12, 4, 0, 0, 0, tzinfo=datetime.timezone.utc)  # a day's start: the cards' clock is the day


def at(days=0.0, hours=0.0):
    return (T0 + datetime.timedelta(days=days, hours=hours)).strftime("%Y-%m-%dT%H:%M:%SZ")


def ev(kind, days=0.0, task=None, **data):
    return {"ts": at(days=days), "event": kind, "task": task, "data": data}


def red(lane, files, failing, days=-1.0, rule=None):
    d = {"cmd": "repo-shape", "failing": failing, "blamed": "shape bisection", "files": files}
    if rule:
        d["rule"] = rule
    return ev("lane_train_red", days, lane, **d)


NOW = T0.timestamp()


class Schema(ForemanTestCase):
    def test_the_event_schema_is_pinned(self):  # a field renamed in train.py must fail here, not silently empty the cards
        self.assertEqual(hz.SCHEMA, {
            "lane_train_red": {"lane": "task", "classes": "failing", "files": "files", "rule": "rule"},
            "lane_train_shape_cull": {"lane": "parked", "classes": "classes", "files": "files", "rule": "rule"},
            "trunk_red_shape": {"lane": None, "classes": "classes", "files": "files", "rule": "rule"},
        })
        self.assertEqual(hz.WINDOW_D, 14)

    def test_the_routine_is_registered_and_runs_one_verb_that_costs_no_model_call(self):
        from sampo import macros
        routines, problems = macros.load()
        self.assertEqual(problems, [])
        self.assertEqual(routines["foresight-mine"]["steps"], [["hazards", "--mine"]])
        with open(hz.__file__, encoding="utf-8") as f:
            src = f.read()
        for word in ("subprocess", "import claude", "urllib", "socket", "os.system", "Popen"):
            self.assertNotIn(word, src, word)


class Mine(ForemanTestCase):
    def test_a_file_card_names_the_classes_that_went_red_after_it_changed_with_counts_and_the_last_lane(self):
        evs = [red("T-1", ["a/x.py", "a/y.py"], ["test_a.One", "test_a.Two"], days=-3),
               red("T-2", ["a/x.py"], ["test_a.One"], days=-1)]
        doc = hz.mine(evs, NOW)
        card = doc["files"]["a/x.py"]
        self.assertEqual(card["count"], 2)
        self.assertEqual(card["last_lane"], "T-2")
        self.assertEqual(card["last_at"], at(days=-1))
        self.assertEqual([(k["class"], k["count"]) for k in card["classes"]], [("test_a.One", 2), ("test_a.Two", 1)])
        self.assertEqual(doc["files"]["a/y.py"]["count"], 1)
        self.assertEqual(doc["files"]["a/y.py"]["last_lane"], "T-1")

    def test_a_rule_card_holds_the_classes_and_files_of_that_rule(self):
        evs = [red("T-1", ["a/x.py"], ["test_a.One"], rule="R-7"), red("T-2", ["b/z.py"], ["test_b.Two"], rule="R-7"),
               red("T-3", ["b/z.py"], ["test_b.Two"], rule="R-9")]
        doc = hz.mine(evs, NOW)
        self.assertEqual(sorted(doc["rules"]), ["R-7", "R-9"])
        r7 = doc["rules"]["R-7"]
        self.assertEqual(r7["count"], 2)
        self.assertEqual(sorted(k["class"] for k in r7["classes"]), ["test_a.One", "test_b.Two"])
        self.assertEqual(sorted(k["file"] for k in r7["files"]), ["a/x.py", "b/z.py"])
        self.assertEqual(r7["last_lane"], "T-2")

    def test_a_gap_class_rule_carries_the_short_name_from_escape_gaps_json(self):
        doc = hz.mine([red("T-1", ["a.py"], ["test_a.One"], rule="criterion-missed-class")], NOW)
        self.assertTrue(doc["rules"]["criterion-missed-class"]["short"])

    def test_a_shape_cull_names_each_parked_lane_and_a_trunk_red_has_no_lane(self):
        evs = [ev("lane_train_shape_cull", -2, parked=["T-4", "T-5"], kept=[], classes="test_c.A, test_c.B",
                  trees=3, files=["c.py"]),
               ev("trunk_red_shape", -1, classes=["test_c.A"], left_out=0, files=["c.py", "d.py"], rule="R-1")]
        doc = hz.mine(evs, NOW)
        c_card = doc["files"]["c.py"]
        self.assertEqual(c_card["count"], 2)  # one cull event (both lanes are one red) and one trunk red
        self.assertEqual(c_card["last_lane"], "T-4, T-5")  # the trunk red names no lane: the last lane stays the cull's
        self.assertEqual(doc["files"]["d.py"]["last_lane"], "")
        self.assertEqual(doc["rules"]["R-1"]["count"], 1)

    def test_a_cull_dedupes_a_lane_whose_own_red_row_the_train_wrote_just_before(self):
        evs = [red("T-4", ["c.py"], ["test_c.A"], days=-2.01), ev("lane_train_shape_cull", -2, parked=["T-4"], kept=[],
                                                                  classes="test_c.A", trees=3, files=["c.py"])]
        self.assertEqual(hz.mine(evs, NOW)["files"]["c.py"]["count"], 1)

    def test_a_cull_with_one_file_list_for_several_lanes_credits_no_single_one(self):  # train.py writes the union
        evs = [ev("lane_train_shape_cull", -2, parked=["T-5", "T-4"], kept=[], classes="test_c.A", trees=3,
                  files=["c.py"], rule="R-2")]
        doc = hz.mine(evs, NOW)
        self.assertEqual(doc["files"]["c.py"]["last_lane"], "T-4, T-5")
        self.assertEqual(doc["rules"]["R-2"]["last_lane"], "T-4, T-5")

    def test_a_cull_files_may_be_a_dict_by_lane(self):
        evs = [ev("lane_train_shape_cull", -2, parked=["T-4", "T-5"], kept=[], classes="test_c.A", trees=3,
                  files={"T-4": ["c.py"], "T-5": ["e.py"]})]
        doc = hz.mine(evs, NOW)
        self.assertEqual(doc["files"]["c.py"]["last_lane"], "T-4")
        self.assertEqual(doc["files"]["e.py"]["last_lane"], "T-5")

    def test_old_events_without_files_or_rule_count_but_make_no_card(self):  # T-10636 not landed: old rows still parse
        evs = [ev("lane_train_red", -1, "T-1", cmd="repo-shape", failing=["test_a.One"], blamed="shape bisection"),
               ev("lane_train_shape_cull", -1, parked=["T-1"], kept=[], classes="test_a.One", trees=3),
               ev("trunk_red_shape", -1, classes=["test_a.One"], left_out=0)]
        doc = hz.mine(evs, NOW)
        self.assertEqual((doc["files"], doc["rules"], doc["events"], doc["unattributed"]), ({}, {}, 2, 2))  # the cull is T-1's red row again

    def test_a_bad_event_is_skipped_never_raised(self):
        evs = [{"ts": at(-1), "event": "lane_train_red", "task": 7, "data": "x"}, {"event": "lane_train_red"},
               {"ts": "nope", "event": "trunk_red_shape", "data": {"files": ["a.py"], "classes": ["t.X"]}},
               ev("trunk_red_shape", -1, classes=["t.X"], files=[1, None, "ok.py", "../../etc/passwd", "a\nb", "x" * 400]),
               ev("trunk_red_shape", -1, classes=5, files="z.py"), "junk", None]
        doc = hz.mine(evs, NOW)
        self.assertEqual(sorted(doc["files"]), ["ok.py"])

    def test_files_per_event_are_capped_at_40(self):
        files = [f"f{i:03d}.py" for i in range(100)]
        doc = hz.mine([red("T-1", files, ["t.X"])], NOW)
        self.assertEqual(len(doc["files"]), 40)

    def test_cards_are_capped_by_weight(self):
        evs = [red(f"T-{i}", [f"f{i:03d}.py"], ["t.X"], days=-1) for i in range(hz.CARDS_CAP + 20)]
        evs.append(red("T-9999", ["hot.py"], ["t.X"], days=-1))
        evs.append(red("T-9998", ["hot.py"], ["t.X"], days=-1))
        doc = hz.mine(evs, NOW)
        self.assertEqual(len(doc["files"]), hz.CARDS_CAP)
        self.assertIn("hot.py", doc["files"])


class Decay(ForemanTestCase):
    def test_the_window_is_14_days_and_the_weight_falls_linearly_to_zero_at_its_edge(self):
        doc = hz.mine([red("T-1", ["a.py"], ["t.X"], days=0), red("T-2", ["b.py"], ["t.X"], days=-7),
                       red("T-3", ["c.py"], ["t.X"], days=-14), red("T-4", ["d.py"], ["t.X"], days=-14.5)], NOW)
        w = {f: doc["files"][f]["weight"] for f in doc["files"]}
        self.assertEqual(sorted(w), ["a.py", "b.py"])  # the edge and past it are out
        self.assertAlmostEqual(w["a.py"], 1.0)
        self.assertAlmostEqual(w["b.py"], 0.5)

    def test_a_newer_red_ranks_a_file_above_an_older_one_of_equal_count(self):
        doc = hz.mine([red("T-1", ["old.py"], ["t.X"], days=-10), red("T-2", ["new.py"], ["t.X"], days=-1)], NOW)
        self.assertEqual(hz.ranked(doc)[0], "new.py")

    def test_an_event_after_the_clock_weighs_one_not_more(self):
        doc = hz.mine([red("T-1", ["a.py"], ["t.X"], days=2)], NOW)
        self.assertEqual(doc["files"]["a.py"]["weight"], 1.0)

    def test_the_day_is_the_clock_so_two_runs_hours_apart_agree(self):
        evs = [red("T-1", ["a.py"], ["t.X"], days=-3)]
        self.assertEqual(hz.mine(evs, NOW), hz.mine(evs, NOW + 5 * 3600 - 1))


class Twice(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo, create=False)
        self.enterContext(mock.patch.dict(os.environ, {"FOREMAN_NOW": at()}))

    def ledger(self):
        for i in range(6):
            c.log_event(self.p, "lane_train_red", task=f"T-{i}", ts=at(days=-i - 1),
                        data={"cmd": "repo-shape", "failing": [f"test_m.C{i % 3}"], "blamed": "x",
                              "files": [f"lib/f{i % 2}.py", "lib/shared.py"], "rule": f"R-{i % 2}"})
        c.log_event(self.p, "trunk_red_shape", ts=at(days=-2), data={"classes": ["test_m.C0"], "left_out": 0,
                                                                     "files": ["lib/shared.py"]})
        c.log_event(self.p, "lane_train_red", task="T-old", ts=at(days=-30),
                    data={"failing": ["test_m.Old"], "files": ["old.py"]})

    def test_running_it_twice_gives_byte_identical_cards_and_the_second_writes_nothing(self):
        self.ledger()
        path = os.path.join(self.p.dir, hz.FILE)
        a = hz.mine_ledger(self.p)
        with open(path, "rb") as f:
            first = f.read()
        m1 = os.stat(path).st_mtime_ns
        b = hz.mine_ledger(self.p)
        with open(path, "rb") as f:
            second = f.read()
        self.assertEqual((a["files"], a["rules"]), (b["files"], b["rules"]))
        self.assertEqual(first, second)
        self.assertEqual(m1, os.stat(path).st_mtime_ns)  # unchanged: not rewritten
        self.assertNotIn("old.py", json.loads(first)["files"])
        self.assertEqual(first, (json.dumps(json.loads(first), indent=1, sort_keys=True, ensure_ascii=True) + "\n").encode())

    def test_the_miner_runs_no_process_and_no_model(self):
        self.ledger()
        boom = mock.Mock(side_effect=AssertionError("a process was started"))
        with mock.patch.object(subprocess, "Popen", boom), mock.patch.object(subprocess, "run", boom), \
                mock.patch.object(os, "system", boom):
            hz.mine_ledger(self.p)
        boom.assert_not_called()


class Stale(ForemanTestCase):  # T-14225: the night tick mines when the stored cards are missing or a day old
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo, create=False)

    def test_no_cards_or_cards_mined_on_another_day_are_stale_and_todays_are_not(self):
        self.assertTrue(hz.stale(self.p, now=T0.timestamp()))  # no store yet
        hz.mine_ledger(self.p, now=T0.timestamp())
        self.assertFalse(hz.stale(self.p, now=T0.timestamp() + 3600))  # the same UTC day: nothing to do
        self.assertTrue(hz.stale(self.p, now=T0.timestamp() + 86400))  # the next day: mine once


class Replay(ForemanTestCase):  # T-13311: the plan line's classes, scored on what went red next
    def test_a_named_class_counts_right_only_when_it_went_red_after_the_plan(self):
        events = [red("T-1", ["lib/a.py"], ["test_m.C0", "test_m.C1"], days=-5),
                  red("T-2", ["lib/a.py"], ["test_m.C0"], days=-3),   # named C0 and C1; C0 went red: one right, one false
                  red("T-4", ["lib/new.py"], ["test_m.C9"], days=-2)]  # no card before it: no line
        landed = [(at(days=-2.5), "T-2", ["lib/a.py"]),               # the same task's landing is no second plan
                  (at(days=-1), "T-3", ["lib/a.py", "lib/z.py"])]     # named C0 and C1, nothing went red: two false
        got = hz.replay(events, landed, NOW)
        self.assertEqual({k: got[k] for k in ("tasks", "with_line", "hit", "named", "false", "false_rate")},
                         {"tasks": 4, "with_line": 2, "hit": 1, "named": 4, "false": 3, "false_rate": 0.75})
        self.assertEqual(got["examples"], [{"task": "T-2", "at": at(days=-3), "classes": ["test_m.C0"]}])
        self.assertIn("75% false", hz.replay_text(got))
        self.assertIsNone(hz.replay([], [], NOW)["false_rate"])


class Verb(ForemanTestCase):
    def test_hazards_replay_reads_the_ledger_and_the_landed_diffs(self):
        def git(*args):
            return subprocess.run(["git", "-C", self.repo, *args], check=True, capture_output=True, text=True).stdout.strip()
        base = git("rev-parse", "HEAD")
        os.makedirs(os.path.join(self.repo, "lib"), exist_ok=True)
        with open(os.path.join(self.repo, "lib", "a.py"), "w") as f:
            f.write("a = 1\n")
        git("add", "-A")
        git("commit", "-qm", "a")
        c.log_event(self.p, "lane_landed", task="T-9", ts=at(days=-0.5),
                    data={"base": base, "tip": git("rev-parse", "HEAD"), "tasks": ["T-9"]})
        got = json.loads(self.fm("hazards", "--replay", "--json").stdout)
        self.assertEqual((got["tasks"], got["with_line"], got["named"], got["false"]), (2, 1, 2, 2))
        self.assertFalse(os.path.exists(os.path.join(self.p.dir, hz.FILE)), "a replay writes no cards")

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo, create=False)
        self.enterContext(mock.patch.dict(os.environ, {"FOREMAN_NOW": at()}))
        c.log_event(self.p, "lane_train_red", task="T-3", ts=at(days=-1),
                    data={"cmd": "repo-shape", "failing": ["test_m.C0", "test_m.C1"], "blamed": "x",
                          "files": ["lib/a.py"], "rule": "R-1"})

    def test_hazards_mine_writes_the_cards_and_hazards_path_prints_the_card(self):
        mined = self.fm("hazards", "--mine")
        self.assertIn("1 file card", mined.stdout)
        got = self.fm("hazards", "lib/a.py")
        self.assertIn("lib/a.py", got.stdout)
        self.assertIn("test_m.C0", got.stdout)
        self.assertIn("T-3", got.stdout)
        as_json = json.loads(self.fm("hazards", "lib/a.py", "--json").stdout)
        self.assertEqual(as_json["card"]["count"], 1)

    def test_the_do_routine_writes_the_cards(self):
        out = self.fm("do", "foresight-mine")
        self.assertIn("do foresight-mine", out.stdout)
        self.assertIn("1 file card", out.stdout)
        self.assertTrue(os.path.exists(os.path.join(self.p.dir, hz.FILE)))

    def test_a_path_is_read_as_the_repo_names_it(self):
        self.fm("hazards", "--mine")
        self.assertIn("test_m.C0", self.fm("hazards", "./lib/a.py").stdout)
        self.assertIn("test_m.C0", self.fm("hazards", os.path.join(self.repo, "lib", "a.py")).stdout)

    def test_a_file_with_no_card_and_a_missing_store_say_so_and_exit_zero(self):
        self.assertIn("run sampo do foresight-mine", self.fm("hazards", "lib/a.py").stdout)
        self.fm("hazards", "--mine")
        self.assertIn("no hazard card", self.fm("hazards", "lib/none.py").stdout)

    def test_a_damaged_store_reads_as_no_cards(self):
        with open(os.path.join(self.p.dir, hz.FILE), "w") as f:
            f.write("{not json")
        self.assertIn("run sampo do foresight-mine", self.fm("hazards", "lib/a.py").stdout)

    def test_a_rule_card_prints_with_rule(self):
        self.fm("hazards", "--mine")
        self.assertIn("test_m.C1", self.fm("hazards", "--rule", "R-1").stdout)

    def test_ledger_text_is_printed_plain_never_as_control_bytes(self):
        c.log_event(self.p, "trunk_red_shape", ts=at(days=-1),
                    data={"classes": ["test_m.\x1b[31mRED"], "files": ["lib/e.py"]})
        self.fm("hazards", "--mine")
        self.assertNotIn("\x1b", self.fm("hazards", "lib/e.py").stdout)

    def test_a_store_with_cards_of_the_wrong_shape_never_raises(self):
        with open(os.path.join(self.p.dir, hz.FILE), "w") as f:
            json.dump({"files": {"lib/a.py": 5, "lib/b.py": {"classes": 3, "rules": "x", "gaps": [1]}},
                       "rules": {"R-1": "x"}}, f)
        self.assertIn("no hazard card", self.fm("hazards", "lib/a.py").stdout)
        self.assertIn("no hazard card for rule R-1", self.fm("hazards", "--rule", "R-1").stdout)
        self.assertIn("rules: none", self.fm("hazards", "lib/b.py").stdout)

    def test_mine_with_a_path_is_refused_not_dropped(self):
        got = self.fm("hazards", "--mine", "lib/a.py", check=False)
        self.assertNotEqual(got.returncode, 0)
        self.assertFalse(os.path.exists(os.path.join(self.p.dir, hz.FILE)))

    def test_json_has_one_shape_with_and_without_a_store(self):
        before = json.loads(self.fm("hazards", "lib/a.py", "--json").stdout)
        self.assertEqual((before["file"], before["card"]), ("lib/a.py", None))

class TrunkRedFiles(ForemanTestCase):
    """T-13310: a trunk red blames the files trunk changed to reach it (since the base it was last seen red on, else its
    first parent), so trunk reds make file cards as lane reds do. Before this, trunk_red_shape carried no files (0 of 90)."""

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo, create=False)

    def commit(self, path):
        os.makedirs(os.path.dirname(os.path.join(self.repo, path)), exist_ok=True)
        with open(os.path.join(self.repo, path), "w") as f:
            f.write("X = 1\n")
        subprocess.run(["git", "-C", self.repo, "add", "-A"], check=True, capture_output=True)
        subprocess.run(["git", "-C", self.repo, "commit", "-qm", path], check=True, capture_output=True)
        return subprocess.run(["git", "-C", self.repo, "rev-parse", "HEAD"], check=True, capture_output=True,
                              text=True).stdout.strip()

    def test_a_trunk_red_logs_the_files_trunk_changed_since_the_base_it_was_last_red_on(self):
        from sampo import train
        prev = self.commit("lib/a.py")
        base = self.commit("lib/b.py")
        train._trunk_red_capture(self.p, base, ["test_m.C0"], prev=prev)
        (e,) = c.ledger_events(self.p, ["trunk_red_shape"])
        self.assertEqual(e["data"]["files"], ["lib/b.py"], "only what changed since the last red base, not the whole tree")

    def test_the_first_trunk_red_blames_its_first_parent_and_the_miner_makes_a_card_from_it(self):
        from sampo import train
        self.commit("lib/a.py")
        base = self.commit("lib/b.py")
        train._trunk_red_capture(self.p, base, ["test_m.C0"])
        (e,) = c.ledger_events(self.p, ["trunk_red_shape"])
        self.assertEqual(e["data"]["files"], ["lib/b.py"])
        self.fm("hazards", "--mine")
        self.assertIn("test_m.C0", self.fm("hazards", "lib/b.py").stdout, "one mine run over the ledger writes the card")
