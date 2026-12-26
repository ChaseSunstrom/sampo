"""T-5316: at disk fail the Stop sweep starts the closed-lane tidy itself, at most once an hour. selfcheck.disk_low's hit
carries `sampo tidy --apply --finished` (T-13538; it was --lanes-only) and a one-hour backoff; act writes its acted stamp BEFORE it starts the child
and starts nothing when the stamp cannot be written (the disk is full, which is when this runs).

Safety: every test builds its own scratch repo; the disk reading is pinned (FOREMAN_DISK_FREE) and the spawn is a
stand-in that records the argv: nothing is started and nothing outside the test's temp folder is touched."""
# map-links: plugin/lib/sampo/selfcheck.py
import json
import os
from pathlib import Path
import time
import unittest.mock

from test_disk_pressure import DiskCase

from sampo import core as c
from sampo import selfcheck


class Spawns:
    """A stand-in for selfcheck._spawn: the argv of each start, and a pid."""

    def __init__(self):
        self.argvs = []

    def __call__(self, p, argv):
        self.argvs.append(list(argv))
        return 4242


class DiskRepair(DiskCase):
    def pin(self, free):
        return unittest.mock.patch.dict(os.environ, {"FOREMAN_DISK_FREE": free, "SAMPO_DISK_TIDY": self.p.slug})

    def act(self, spawn, now):
        return selfcheck.act(self.p, c.load_briefs(self.p), now, checks=[selfcheck.disk_low], spawn=spawn,
                             tell=lambda p, text: None)

    def test_a_fail_hit_carries_the_closed_lane_tidy_and_an_hour(self):
        with self.pin("3e9"):
            hit = selfcheck.disk_low(self.p, c.load_briefs(self.p), time.time())
        self.assertEqual(hit.action[-3:], ["tidy", "--apply", "--lanes-only"])  # T-13538: the fail level frees closed lanes
        self.assertEqual(hit.backoff, 3600)
        self.assertTrue(hit.tell, "the user still hears of a fail once a day")

    def test_keeper_acts_under_12_gb_and_says_nothing_above_a_fail(self):  # T-13538
        with self.pin("10e9"):
            hit = selfcheck.disk_low(self.p, c.load_briefs(self.p), time.time())
        self.assertEqual(hit.action[-3:], ["tidy", "--apply", "--finished"])
        self.assertFalse(hit.tell, "a warn under 12 GB acts without a Next line")
        with self.pin("13e9"):
            self.assertIsNone(selfcheck.disk_low(self.p, c.load_briefs(self.p), time.time()))

    def test_the_keepers_sweeps_never_spend_the_fail_levels_and_the_user_hears_of_the_fail(self):  # T-13538
        spawn, told, now = Spawns(), [], time.time()

        def act(free, at):
            with self.pin(free):
                selfcheck.act(self.p, [], at, checks=[selfcheck.disk_low], spawn=spawn, tell=lambda p, text: told.append(text))
        for i in range(5):  # a disk that rests at 10 GB
            act("10e9", now + i * 3601)
        self.assertEqual([a[-1] for a in spawn.argvs], ["--finished"] * selfcheck.ACT_PER_DAY)
        told.clear()
        act("4e9", now + 4 * 3601 + 60)  # then it falls, with the keeper's three sweeps of the day spent
        self.assertEqual([a[-1] for a in spawn.argvs[selfcheck.ACT_PER_DAY:]], ["--lanes-only"])
        self.assertEqual(len(told), 1, "a keeper line told earlier the same day does not silence the fail")
        act("4e9", now + 4 * 3601 + 120)
        self.assertEqual(len(spawn.argvs), selfcheck.ACT_PER_DAY + 1, "the fail level keeps its own hour")

    def test_keeper_spawn_rechecks_grant_and_floor(self):  # T-13538
        from types import SimpleNamespace
        finished, lanes_only = selfcheck._fm("tidy", "--apply", "--finished"), selfcheck._fm("tidy", "--apply", "--lanes-only")
        env = {"SAMPO_DISK_TIDY": self.p.slug}

        def start(free, argv, grant=True):
            with unittest.mock.patch.dict(os.environ, env if grant else {}), \
                    unittest.mock.patch("subprocess.Popen") as child, \
                    unittest.mock.patch("sampo.lanes.disk_usage", return_value=SimpleNamespace(free=free, total=100e9)):
                os.environ.pop("FOREMAN_DISK_FREE", None)
                os.environ.pop("FOREMAN_NO_BACKGROUND", None)
                pid = selfcheck._spawn(self.p, argv)
            return pid, child.called
        self.assertTrue(start(10e9, finished)[1], "under 12 GB the keeper starts")
        self.assertEqual(start(13e9, finished), (None, False), "above the floor it starts nothing")
        self.assertEqual(start(10e9, lanes_only), (None, False), "the closed-lane tidy keeps its 5 GB floor")
        self.assertEqual(start(10e9, finished, grant=False), (None, False), "no grant, no child")

    def test_act_starts_one_tidy_and_logs_it_then_none_inside_the_hour(self):
        spawn, now = Spawns(), time.time()
        with self.pin("3e9"):
            self.act(spawn, now)
            self.assertEqual(len(spawn.argvs), 1)
            self.assertEqual(spawn.argvs[0][-3:], ["tidy", "--apply", "--lanes-only"])  # the fail level (3 GB)
            logged = c.ledger_events(self.p, ("self_act",))
            self.assertEqual([e["data"]["check"] for e in logged], ["disk_low"])
            self.act(spawn, now + 1800)  # past the default half hour, inside the hour
            self.assertEqual(len(spawn.argvs), 1, "a second act within the hour starts none")
            self.act(spawn, now + 3601)
            self.assertEqual(len(spawn.argvs), 2, "past the hour it starts the next")

    def test_nothing_starts_when_the_act_state_cannot_be_written(self):
        spawn, now = Spawns(), time.time()
        real = c.write_atomic

        def refuse(path, text, *a, **k):
            if os.path.basename(path) == "selfcheck-act.json":
                raise OSError("no space left on device")
            return real(path, text, *a, **k)
        with self.pin("3e9"), unittest.mock.patch.object(c, "write_atomic", side_effect=refuse):
            self.act(spawn, now)
        self.assertEqual(spawn.argvs, [], "no stamp, no child: a full disk must not start one every sweep")

    def test_the_stamp_is_on_disk_before_the_child_starts(self):
        now, seen = time.time(), []
        path = os.path.join(self.p.dir, "selfcheck-act.json")

        def spawn(p, argv):
            seen.append(os.path.exists(path) and json.loads(Path(path).read_text())["disk_low"]["acted"] == [now])
            return 1
        with self.pin("3e9"):
            self.act(spawn, now)
        self.assertEqual(seen, [True])

    def test_explicit_permission_is_local_and_pauses_and_sensitive_projects_hold(self):
        for settings in ({}, {"SAMPO_DISK_TIDY": "other"}):
            with unittest.mock.patch.dict(os.environ, {"FOREMAN_DISK_FREE": "3e9", **settings}):
                hit = selfcheck.disk_low(self.p, [], time.time())
                self.assertIsNone(hit.action)
                self.assertTrue(hit.tell)
        with self.pin("3e9"):
            for k in ("paused", "sensitive"):
                c.update_meta(self.p, **{k: True})
                self.assertIsNone(selfcheck.disk_low(self.p, [], time.time()).action)
                c.update_meta(self.p, **{k: False})
            with unittest.mock.patch.object(c, "panicked", return_value=True):
                self.assertIsNone(selfcheck.disk_low(self.p, [], time.time()).action)

    def test_a_synthetic_reading_never_launches_real_cleanup(self):
        with self.pin("3e9"), unittest.mock.patch("subprocess.Popen") as child:
            os.environ.pop("FOREMAN_NO_BACKGROUND", None)
            self.assertIsNone(selfcheck._spawn(self.p, selfcheck._fm("tidy", "--apply", "--lanes-only")))
            child.assert_not_called()

    def test_one_hour_and_daily_limits_survive_flicker(self):
        spawn, now = Spawns(), time.time()
        for i in range(4):
            with self.pin("3e9"):
                self.act(spawn, now)
            with self.pin("500e9/600e9"):
                self.act(spawn, now + 10)
            with self.pin("3e9"):
                self.act(spawn, now + 60)
            self.assertEqual(len(spawn.argvs), min(i + 1, selfcheck.ACT_PER_DAY))
            now += 3601

    def test_unreadable_or_damaged_state_does_not_forget_a_previous_launch(self):
        path = Path(self.p.dir, "selfcheck-act.json")
        with self.pin("3e9"):
            for broken in ("{", "[]", '{"disk_low":{"acted":["later"]}}', '{"disk_low":{"acted":[NaN]}}'):
                path.write_text(broken)
                spawn = Spawns()
                self.act(spawn, time.time())
                self.assertEqual(spawn.argvs, [])
                self.assertEqual(path.read_text(), broken)

    def test_duplicate_keys_cannot_erase_a_recent_stamp_and_next_names_the_problem(self):
        path = Path(self.p.dir, "selfcheck-act.json")
        now, spawn = time.time(), Spawns()
        broken = '{"disk_low":{"acted":[' + str(now) + '],"acted":[]}}'
        path.write_text(broken)
        with self.pin("3e9"):
            self.act(spawn, now + 60)
        self.assertEqual(spawn.argvs, [])
        self.assertEqual(path.read_text(), broken)
        self.assertIn(selfcheck.action_state, selfcheck.CHECKS)
        problem = selfcheck.action_state(self.p, [], now)
        self.assertIn("selfcheck-act.json", problem)
        self.assertIn("restore", problem)
        self.assertTrue(problem.lead)
        self.assertIsNone(problem.action)
        path.write_text("{}")
        self.assertIsNone(selfcheck.action_state(self.p, [], now))

    def test_a_linked_reservation_file_is_left_in_place(self):
        path = Path(self.p.dir, "selfcheck-act.json")
        other = Path(self.tmp, "linked.json")
        other.write_text("{}")
        path.symlink_to(other)
        spawn = Spawns()
        with self.pin("3e9"):
            self.act(spawn, time.time())
        self.assertEqual(spawn.argvs, [])
        self.assertTrue(path.is_symlink())
        self.assertEqual(other.read_text(), "{}")
        self.assertIn("selfcheck-act.json", selfcheck.action_state(self.p, [], time.time()))

    def test_an_overlapping_sweep_cannot_take_the_same_action_or_tell_twice(self):
        # A second sweep races the first while its spawn is returning.
        spawn, tells, now = Spawns(), [], time.time()

        def overlapping(p, argv):
            spawn(p, argv)
            selfcheck.act(p, [], now + 1, checks=[selfcheck.disk_low], spawn=spawn,
                          tell=lambda p, text: tells.append(text))
            return 4242

        with self.pin("3e9"):
            selfcheck.act(self.p, [], now, checks=[selfcheck.disk_low], spawn=overlapping,
                          tell=lambda p, text: tells.append(text))
        self.assertEqual((len(spawn.argvs), len(tells)), (1, 1))

    def test_a_warn_or_ok_reading_starts_nothing(self):
        for free in ("20e9/100e9", "500e9/600e9"):
            with self.subTest(free=free):
                spawn = Spawns()
                with self.pin(free):
                    self.act(spawn, time.time())
                self.assertEqual(spawn.argvs, [])


class BoxDisk(DiskCase):  # T-5320: a box at disk fail gets the conductor repair; a paused one is named only
    def test_a_fail_box_gets_the_repair_and_a_paused_one_is_named_not_repaired(self):
        from sampo import bus

        def health(name, registered=None):
            return {"disk": {"level": "fail", "free": 1e9}, "pause": {"by": "user", "until": None} if name == "b" else None}
        with unittest.mock.patch.object(bus, "remotes", return_value={"a": {}, "b": {}}), \
                unittest.mock.patch.object(bus, "box_stale", return_value=False), \
                unittest.mock.patch.object(bus, "box_health", side_effect=health):
            hit = selfcheck.box_disk(self.p, [], time.time())
        self.assertEqual(hit.action, selfcheck._fm("conductor", "remote", "repair"))  # one repair; a is fail, b is paused
        self.assertIn("a (1.0 GB free)", str(hit))
        self.assertIn("paused, not repaired: b (1.0 GB free)", str(hit))

    def test_a_sweep_refreshes_a_record_past_ten_minutes_once_and_a_fresh_one_never(self):  # T-6788 (T-5320)
        from sampo import bus
        old, fresh = c.iso(time.time() - 601), c.iso(time.time() - 60)
        with unittest.mock.patch.dict(os.environ), \
                unittest.mock.patch.object(bus, "remotes", return_value={"old": {"target": "x"}, "new": {"target": "y"}}), \
                unittest.mock.patch.object(bus, "_box_cache", side_effect=lambda n, r: {"at": old if n == "old" else fresh}), \
                unittest.mock.patch.object(bus.subprocess, "Popen") as spawn:
            for k in ("FOREMAN_NO_BACKGROUND", "SAMPO_NO_BACKGROUND", "FOREMAN_NO_NET", "SAMPO_NO_NET"):
                os.environ.pop(k, None)
            for _ in range(2):  # the second sweep finds the first refresh still going
                self.assertIsNone(selfcheck.box_disk(self.p, [], time.time()))
        self.assertEqual([call.args[0][-3:] for call in spawn.call_args_list], [["conductor", "refresh", "old"]])
        self.assertTrue(spawn.call_args.kwargs["start_new_session"], "detached: a sweep never waits on ssh")


if __name__ == "__main__":
    unittest.main()
