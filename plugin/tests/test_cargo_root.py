"""T-5440: lane cargo folders and the train gate lived under Sampo's cache on the root disk (a remote build host: a 912 GB root at 100%,
0 bytes free mid-task, while /models had 134 GB free). SAMPO_CARGO_ROOT (one absolute path per host) moves the cargo-lanes
home, and every reader of that home (the lane folders, the gate, the sweeps, the orphan rows) must follow it."""
import io
import os
import tempfile
import types
import unittest.mock

from test_cargo_disk import RustCase

from sampo import core as c
from sampo import lanes


class CargoRootSettingTotals(unittest.TestCase):
    """T-6710: doctor still accounts for builds left on the state disk after a move."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.p = types.SimpleNamespace(root=tmp.name, slug="rust")
        self.new = os.path.join(tmp.name, "models")
        os.makedirs(self.new)  # T-13938: an absent root falls back to the cache, so the root is a folder here
        self.cache = os.path.join(tmp.name, "cache")
        for patch in (unittest.mock.patch.object(c, "state_dir", return_value=tmp.name),
                      unittest.mock.patch.dict(os.environ, {"FOREMAN_CARGO_ROOT": "", "SAMPO_CARGO_ROOT": self.new}),
                      unittest.mock.patch.object(c, "main_worktree", return_value=tmp.name),
                      unittest.mock.patch.object(c, "git_root", return_value=tmp.name),
                      unittest.mock.patch.object(lanes, "_lane_targets", return_value=[]),
                      unittest.mock.patch.object(lanes, "cargo_shortfall", return_value=0)):
            patch.start()
            self.addCleanup(patch.stop)

    def build(self, root, folder, blocks):
        base = os.path.join(root, c.CARGO_LANES, self.p.slug, folder)
        os.makedirs(base)
        path = os.path.join(base, "lib.rlib")
        with open(path, "wb") as f:
            f.write(b"x" * (8192 * blocks))
        return os.stat(path).st_blocks * 512

    def test_setting_counts_both_copies_of_a_lane_and_gate_but_charges_only_lanes(self):
        lane = "same-lane-aaaaaaaaaa"
        own = self.build(self.cache, lane, 1) + self.build(self.new, lane, 2)
        gates = self.build(self.cache, c.CARGO_GATE, 4) + self.build(self.new, c.CARGO_GATE, 8)
        gates += self.build(self.cache, "gate-p123-abcdef", 16)
        self.build(self.new, "other-user-output", 32)
        label, total, lines = lanes.lane_build_output(self.p)
        self.assertEqual(total, own + gates)
        self.assertIn("2 cargo folders", label)
        self.assertEqual(sum(line.startswith("lane " + lane + " ") for line in lines), 2)
        self.assertTrue(any(line.startswith(f"cargo lane folders {lanes.human(own)} of ") for line in lines), lines)
        self.assertTrue(any(line.startswith(f"gate cargo folder {lanes.human(gates)} ") for line in lines), lines)

    def test_setting_an_alias_of_the_state_cache_counts_each_build_once(self):
        own = self.build(self.cache, "old-lane-bbbbbbbbbb", 1)
        gate = self.build(self.cache, c.CARGO_GATE, 2)
        self.build(self.new, "other-lane-cccccccccc", 4)
        alias = os.path.join(self.p.root, "cache-link")
        os.symlink(self.cache, alias)
        with unittest.mock.patch.dict(os.environ, {"FOREMAN_CARGO_ROOT": alias}):
            self.assertEqual(c.cargo_lanes_home(), os.path.join(alias, c.CARGO_LANES))
            self.assertEqual(lanes.lane_build_output(self.p)[1], own + gate)

    def test_setting_reports_both_unregistered_copies_without_charging_registered_projects_as_orphans(self):
        import time
        from sampo import tidy
        expected = []
        for root in (self.cache, self.new):
            self.build(root, "live-lane-aaaaaaaaaa", 1)
            path = os.path.join(root, c.CARGO_LANES, "retired")
            os.makedirs(path)
            with open(os.path.join(path, "lib.rlib"), "wb") as f:
                f.write(b"old build")
            expected.append(path)
        with unittest.mock.patch.object(c, "all_projects", return_value=[(self.p, {})]):
            report = next(f for _, kind, f in tidy._machine_units([]) if kind == "cargo_lanes_orphan")
            row, = report(time.monotonic() + 10)
        self.assertEqual(row["count"], 2)
        self.assertCountEqual([item["path"] for item in row["items"]], expected)


class CargoRootSetting(RustCase):
    def setUp(self):
        super().setUp()
        os.makedirs(os.path.join(self.tmp, "models"))  # T-13938: the roots these tests name are folders (an absent one falls back)

    def test_setting_the_cargo_root_moves_the_lane_folders_and_the_gate_and_the_sweeps_see_them(self):
        other = os.path.join(self.tmp, "models")
        with unittest.mock.patch.dict(os.environ, {"FOREMAN_CARGO_ROOT": "", "SAMPO_CARGO_ROOT": other}):
            base = c.cargo_lanes_base(self.slug)
            self.assertEqual(base, os.path.join(other, c.CARGO_LANES, self.slug))
            self.assertTrue(c.cargo_gate_dir(self.slug).startswith(base + os.sep), "the gate lives under the root too")
            lane = os.path.join(self.lane_root, "T-5440")
            folder = self.fake(os.path.join(c.cargo_lane_dir(self.slug, lane), "debug", "deps", "x.rlib"), 1)
            self.assertTrue(folder.startswith(base + os.sep))
            self.assertTrue(c.cargo_owned(folder), "Sampo's own folder under the setting is not a user's choice")
            self.assertEqual(lanes._lanes_root(self.slug), os.path.realpath(base), "the cap and the sweeps find the folder")
            self.assertEqual([n for n, _ in lanes._lane_folders(lanes._lanes_root(self.slug))], [c.cargo_lane_name(lane)])

    def test_setting_a_folder_made_before_it_is_still_ours_and_not_a_users_choice(self):
        old = self.fake(os.path.join(self.base, "old-lane-aaaaaaaaaa", "debug", "x.rlib"), 1)  # made before the setting
        with unittest.mock.patch.dict(os.environ, {"FOREMAN_CARGO_ROOT": "", "SAMPO_CARGO_ROOT": os.path.join(self.tmp, "models")}):
            self.assertTrue(c.cargo_owned(old), "a stale CARGO_TARGET_DIR in the state cache is replaced, not kept")

    def test_a_folder_made_before_the_setting_is_the_roots_until_the_new_home_has_one(self):  # T-6710: the full-root case
        self.fake(os.path.join(self.base, "old-lane-aaaaaaaaaa", "debug", "x.rlib"), 1)  # made before the setting
        with unittest.mock.patch.dict(os.environ, {"FOREMAN_CARGO_ROOT": "", "SAMPO_CARGO_ROOT": os.path.join(self.tmp, "models")}):
            root = lanes._lanes_root(self.slug)
            self.assertEqual(root, os.path.realpath(self.base), "the cap prunes the folders made before the setting")
            self.assertEqual([n for n, _ in lanes._lane_folders(root)], ["old-lane-aaaaaaaaaa"])

    def test_a_folder_made_before_the_setting_is_still_sized_once_the_new_home_has_one(self):  # T-6710 review
        self.fake(os.path.join(self.base, "old-lane-aaaaaaaaaa", "debug", "x.rlib"), 1)  # made before the setting
        new = os.path.join(self.tmp, "models")
        with unittest.mock.patch.dict(os.environ, {"FOREMAN_CARGO_ROOT": "", "SAMPO_CARGO_ROOT": new}):
            self.fake(os.path.join(c.cargo_lanes_base(self.slug), "new-lane-bbbbbbbbbb", "debug", "x.rlib"), 1)
            root = lanes._lanes_root(self.slug)
            self.assertEqual(root, os.path.realpath(c.cargo_lanes_base(self.slug)), "the new home wins once it has a folder")
            stale = lanes._stale_lanes_root(self.slug, root)
            self.assertEqual(stale, os.path.realpath(self.base), "the old cache folder is still counted, not forgotten")
            self.assertEqual([n for n, _ in lanes._lane_folders(stale)], ["old-lane-aaaaaaaaaa"])

    def test_the_old_home_loses_the_folders_of_gone_and_moved_lanes_and_keeps_the_rest(self):  # T-13938 (T-8930)
        lane = lambda n: os.path.join(self.lane_root, n)  # noqa: E731
        os.makedirs(lane("T-1"))
        os.makedirs(lane("T-2"))
        gone, moved, waits, fresh = (self.cfolder("T-9", 3), self.cfolder("T-1", 3), self.cfolder("T-2", 3), self.cfolder("T-8", 0.1))
        with unittest.mock.patch.dict(os.environ, {"FOREMAN_CARGO_ROOT": "", "SAMPO_CARGO_ROOT": os.path.join(self.tmp, "models")}):
            new = self.cfolder("T-1", 3)
            self.assertNotEqual(os.path.dirname(new), os.path.dirname(moved))
            would = lanes.orphan_lane_folders(self.p, held=[], dry=True)
            self.assertCountEqual([n for n, _ in would], [os.path.basename(gone), os.path.basename(moved)])
            self.assertEqual(lanes.orphan_lane_folders(self.p, held=[os.path.join(gone, "debug"), os.path.join(moved, "debug")]), [])
            self.assertCountEqual(lanes.orphan_lane_folders(self.p, held=[]), would)
        self.assertEqual([os.path.isdir(x) for x in (gone, moved, waits, fresh, new)], [False, False, True, True, True])

    def test_a_relative_foreman_value_does_not_hide_an_absolute_sampo_root(self):  # T-6710 review
        want = os.path.join(self.tmp, "models", c.CARGO_LANES)
        with unittest.mock.patch.dict(os.environ, {"FOREMAN_CARGO_ROOT": "models", "SAMPO_CARGO_ROOT": os.path.join(self.tmp, "models")}):
            self.assertEqual(c.cargo_lanes_home(), want, "the absolute name wins over a relative one")

    def test_setting_unset_empty_or_relative_keeps_the_cache_on_the_state_disk(self):
        for value in ("", "models/cargo"):
            with unittest.mock.patch.dict(os.environ, {"FOREMAN_CARGO_ROOT": "", "SAMPO_CARGO_ROOT": value}):
                self.assertEqual(c.cargo_lanes_base(self.slug), self.base, repr(value))
        with unittest.mock.patch.dict(os.environ, {"FOREMAN_CARGO_ROOT": "", "SAMPO_CARGO_ROOT": ""}):
            self.assertEqual(c.cargo_lanes_base(self.slug), self.base)
            self.assertIsNone(lanes._lanes_root(self.slug), "no folder yet: nothing to size")

    def test_the_empty_folder_of_an_unmounted_disk_falls_back_too(self):  # T-13938 (T-8925)
        disk = os.path.join(os.path.realpath(self.tmp), "big disk")
        fstab, mounts = os.path.join(self.tmp, "fstab"), os.path.join(self.tmp, "mountinfo")
        point = disk.replace(" ", "\\040")
        with open(fstab, "w", encoding="utf-8") as f:
            f.write(f"# <disk> <point>\n#UUID=0 {self.tmp} ext4\nUUID=1 / ext4 defaults 0 1\n/srv/x {point} none bind 0 0\n")
        root = "45 1 254:0 / / rw,relatime shared:1 - ext4 /dev/x rw\n"
        with unittest.mock.patch.dict(os.environ, {"FOREMAN_CARGO_ROOT": "", "SAMPO_CARGO_ROOT": os.path.join(disk, "builds")}), \
                unittest.mock.patch.object(c, "FSTAB", fstab), unittest.mock.patch.object(c, "MOUNTINFO", mounts), \
                unittest.mock.patch("sys.stderr", io.StringIO()):
            os.makedirs(os.path.join(disk, "builds"))
            there = os.path.join(disk, "builds", c.CARGO_LANES, self.slug)
            for row, home in (("", self.base), (f"99 45 254:0 /srv/x {point} rw,relatime shared:1 - ext4 /dev/x rw\n", there)):
                with open(mounts, "w", encoding="utf-8") as f:
                    f.write(root + row)  # a bind mount on the same disk: os.path.ismount calls it no mount
                self.assertEqual(c.cargo_lanes_base(self.slug), home, row)
            os.remove(mounts)
            for mounted, home in ((False, self.base), (True, there)):  # no /proc: ismount answers
                with unittest.mock.patch.object(os.path, "ismount", side_effect=lambda x, m=mounted: m and x == disk):
                    self.assertEqual(c.cargo_lanes_base(self.slug), home, mounted)
        with unittest.mock.patch.object(c, "FSTAB", os.path.join(self.tmp, "none")):
            self.assertFalse(c._unmounted(disk), "no fstab: the folder check alone, as before")

    def test_a_missing_root_falls_back_to_the_cache_and_is_said_once(self):  # T-13938: an unmounted disk fills nothing
        missing = os.path.join(self.tmp, "unmounted")
        c._CARGO_ROOT_SAID.clear()
        err = io.StringIO()
        with unittest.mock.patch.dict(os.environ, {"FOREMAN_CARGO_ROOT": "", "SAMPO_CARGO_ROOT": missing}), unittest.mock.patch("sys.stderr", err):
            self.assertEqual(c.cargo_lanes_base(self.slug), self.base, "the cache, not the missing root")
            self.assertEqual(c.cargo_lanes_base(self.slug), self.base)
        self.assertFalse(os.path.exists(missing), "nothing is created on the root disk")
        self.assertEqual(err.getvalue().count("not a folder"), 1, err.getvalue())
