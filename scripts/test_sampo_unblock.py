import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import sampo_unblock as u
from sampo import core as c


class Release(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.p = c.Project("fixture", str(self.root), str(self.root))
        self.folder = self.root / "journal"
        self.tasks = self.root / "tasks"
        self.tasks.mkdir()
        self.by = {}
        for i in range(1, 7):
            b = c.Brief.new(f"T-{i:04d}", "work", "FIX", "S", status="planned")
            b.add_ac("check", f"grep {i} x")
            b.add_step("implement")
            self.by[b.id] = b
        self.left, self.right, self.a, self.b, self.x, self.y = self.by.values()
        for h, pair in ((self.left, (self.a, self.b)), (self.right, (self.x, self.y))):
            h.meta["batch"] = [b.id for b in pair]
            for member in pair:
                member.meta["batched_in"] = h.id
                h.add_ac(f"{member.id}: check", "grep green x")
        self.a.meta["depends_on"] = [self.x.id]
        self.y.meta["depends_on"] = [self.b.id]
        for b in self.by.values():
            c.save_brief(self.p, b)

    def prepared(self):
        plan = u.release_plan(self.by)
        return u.prepare(self.p, self.by, plan, [])

    def test_preserve_every_check_and_dependency_while_releasing_only_one_group(self):
        before = {x: Path(b.path).read_bytes() for x, b in self.by.items()}
        rows = self.prepared()
        self.assertEqual(before, {x: Path(b.path).read_bytes() for x, b in self.by.items()})
        self.assertEqual(len(rows), 3)
        self.assertIsNone(u.release_plan(self.by | rows))
        host, = [x for x in rows.values() if x.meta.get("batch_verify")]
        self.assertEqual(host.meta["batch_verify"], self.by[host.id].meta["batch"])
        self.assertEqual(host.meta["depends_on"], host.meta["batch_verify"])
        self.assertEqual(host.verify_cmds(), self.by[host.id].verify_cmds())
        self.assertEqual(u.batches.inspect(self.by)["cycles"], [[self.left.id, self.right.id]])

    def test_joint_siblings_stay_together_and_each_command_survives(self):
        self.y.meta["depends_on"] = [self.b.id, self.x.id]
        self.x.meta["depends_on"] = [self.y.id]
        self.a.meta["depends_on"] = [self.x.id]
        c.save_brief(self.p, self.x)
        c.save_brief(self.p, self.y)
        plan = dict(release={self.left.id: [self.a.id, self.b.id], self.right.id: [self.x.id, self.y.id]},
                    together=[[self.x.id, self.y.id]])
        rows = u.prepare(self.p, self.by, plan, ["T-0100"])
        self.assertEqual(rows["T-0100"].verify_cmds(), [(1, "grep 5 x"), (2, "grep 6 x")])
        self.assertEqual(rows[self.y.id].meta["batched_in"], "T-0100")
        self.assertEqual(rows["T-0100"].meta["depends_on"], [self.b.id])
        with self.assertRaises(ValueError):
            u.prepare(self.p, self.by, plan, [self.a.id])
        digest = u.save_plan(self.p, self.by, rows, self.folder)
        u.publish(self.p, self.folder, digest)
        self.assertIn("T-0100", u.snapshot(self.p))
        u.publish(self.p, self.folder, digest, undo=True)
        self.assertNotIn("T-0100", u.snapshot(self.p))
        self.assertTrue((self.folder / "T-0100-joint-verification.md").exists())

    def test_no_automatic_or_reviewed_transfer(self):
        plan = u.release_plan(self.by)
        host = self.by[next(iter(plan["release"]))]
        for flag in ("accepted_tip", "hand_close", "lane_batch", "run_batch", "run_contracts", "returned_tip"):
            with patch.dict(host.meta, {flag: "held"}), self.assertRaises(ValueError):
                u.prepare(self.p, self.by, plan, [])
        for owner in ("alive", "unknown"):
            with patch.object(u.bus, "proc_state", return_value=owner), self.assertRaises(ValueError):
                u.prepare(self.p, self.by, plan, [])
        with patch.object(u.pilotsig, "held", return_value=True), self.assertRaises(ValueError):
            u.prepare(self.p, self.by, plan, [])
        host.clear_section("Acceptance criteria")
        with self.assertRaises(ValueError):
            u.prepare(self.p, self.by, plan, [])

    def test_stop_and_recover_partial_writes_and_keep_all_original_bytes(self):
        rows = self.prepared()
        digest = u.save_plan(self.p, self.by, rows, self.folder)
        write, calls = c.write_atomic, []

        def cut(path, *args, **kwargs):
            if calls:
                raise OSError("interrupted")
            calls.append(path)
            return write(path, *args, **kwargs)
        with patch.object(c, "write_atomic", cut), self.assertRaises(OSError):
            u.publish(self.p, self.folder, digest)
        self.assertEqual(u.publish(self.p, self.folder, digest), 2)
        self.assertEqual(u.publish(self.p, self.folder, digest), 0)
        self.assertEqual(u.publish(self.p, self.folder, digest, undo=True), 3)
        self.assertEqual(self.read(), {tid: b.render() for tid, b in self.by.items()})

    def read(self):
        return {tid: b.render() for tid, b in u.snapshot(self.p).items()}

    def test_changed_last_member_or_journal_prevents_even_the_first_write(self):
        rows = self.prepared()
        digest = u.save_plan(self.p, self.by, rows, self.folder)
        last = self.by[list(rows)[-1]]
        last.append_log("intervening work")
        c.save_brief(self.p, last)
        before = self.read()
        for sign in (digest, "other"):
            with self.assertRaises(ValueError):
                u.publish(self.p, self.folder, sign)
        self.assertEqual(self.read(), before)
        Path(last.path).unlink()
        Path(last.path).symlink_to(self.left.path)
        with self.assertRaises(ValueError):
            u.publish(self.p, self.folder, digest)
