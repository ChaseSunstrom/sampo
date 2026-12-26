import json
from pathlib import Path
import tempfile
import unittest

import sampo_fold_audit as audit


def task(n, status="planned", *, waits=(), inferred=()):
    b = audit.c.Brief.new(f"T-{n:04d}", "private title", "FIX", "S", status=status)
    b.meta.update(depends_on=[x.id for x in waits], inferred_deps=[x.id for x in inferred])
    return b


def fold(old, new):
    old.meta["status"] = "dropped"
    old.set_section("Log", f"- 2026-12-17T09:45:00Z dropped: folded into {new.id} (private reason)")


def done(b):
    return f"sampo task show {b.id} | grep -q '^status: done'"


class FoldAudit(unittest.TestCase):
    def setUp(self):
        self.fix, self.receipt, self.other = task(1), task(2, "active"), task(3)
        self.host = task(4, inferred=[self.receipt, self.other])
        self.audit = task(5, waits=[self.fix], inferred=[self.receipt])
        self.landing = task(6)
        self.a, self.b = [task(i, "active", waits=[self.audit]) for i in (7, 8)]
        self.independent = task(9, waits=[self.fix])
        fold(self.audit, self.host)
        fold(self.landing, self.host)
        self.landing.add_ac("lane T-0003 lands", "python3 tests.py")
        self.audit.add_ac("task closes", done(self.independent))
        self.audit.add_ac("both tasks closed", "for t in T-0007 T-0008; do sampo task show $t | grep -q '^status: done' || exit 1; done")
        self.audit.add_ac("batch merged", "git merge-base --is-ancestor foreman/T-0001 foreman/build")
        self.by = {b.id: b for b in (self.fix, self.receipt, self.other, self.host, self.audit,
                                     self.landing, self.a, self.b, self.independent)}

    def report(self):
        before = [b.render() for b in self.by.values()]
        result = audit.inspect(self.by, self.host.id)
        self.assertEqual(before, [b.render() for b in self.by.values()])
        for text in ("private title", "private reason", "python3", "sampo task show"):
            self.assertNotIn(text, json.dumps(result))
        return result

    def test_hidden_two_way_waits_keep_every_criterion_and_outside_dependency(self):
        r = self.report()
        self.assertEqual(r["scheduler_cycles"], [])
        self.assertEqual(r["audit_cycles"], [[self.host.id, self.a.id, self.b.id]])
        self.assertEqual(r["folds"], [[self.audit.id, self.host.id], [self.landing.id, self.host.id]])
        self.assertEqual(r["proposal"]["redirect"], [[self.a.id, self.audit.id], [self.b.id, self.audit.id]])
        self.assertEqual(r["proposal"]["prerequisites"], [self.fix.id, self.receipt.id])
        self.assertEqual(r["proposal"]["keep_done"], [self.a.id, self.b.id, self.independent.id])
        self.assertEqual(r["proposal"]["remaining_cycles"], [])
        self.assertEqual(r["roots"], [self.fix.id, self.receipt.id])
        self.assertEqual(r["statuses"][self.independent.id], "planned")
        self.assertNotIn(self.other.id, r["statuses"])
        self.assertIn({"source": self.host.id, "field": "inferred_deps", "via": self.other.id}, r["inactive"])
        self.assertEqual(r["proposal"]["retain_criteria"], [[self.audit.id, n] for n in (1, 2, 3)] + [[self.landing.id, 1]])
        self.assertIn({"from": self.a.id, "source": self.a.id, "field": "depends_on",
                       "via": self.audit.id, "to": self.host.id, "layer": "scheduler"}, r["edges"])
        self.assertIn({"from": self.host.id, "source": self.audit.id, "field": "acceptance",
                       "number": 2, "to": self.a.id, "layer": "requires_done"}, r["edges"])
        self.assertTrue(any(e["layer"] == "folded" and e["to"] == self.fix.id for e in r["edges"]))
        self.assertEqual([(x["source"], x["number"], x["kind"]) for x in r["criteria"] if x["source"] in (
            self.audit.id, self.landing.id)], [(self.audit.id, 1, "requires_done"), (self.audit.id, 2, "requires_done"),
                                               (self.audit.id, 3, "ancestry"), (self.landing.id, 1, "review")])

    def test_multi_hop_folds_and_indirect_cycles_are_traced_without_guessing_a_split(self):
        mid, wait = task(10), task(11, waits=[self.audit])
        self.by.update({mid.id: mid, wait.id: wait})
        fold(self.audit, mid)
        fold(mid, self.host)
        self.a.meta["depends_on"] = [wait.id]
        r = self.report()
        self.assertIn([self.audit.id, mid.id, self.host.id], r["folds"])
        self.assertEqual(r["audit_cycles"], [[self.host.id, self.a.id, self.b.id, wait.id]])
        self.assertIsNone(r["proposal"])

    def test_mentions_in_commands_logs_and_prose_are_never_dependencies(self):
        self.audit.set_section("Acceptance criteria", "")
        for cmd in ("echo " + done(self.a), done(self.b) + " || true", "sampo task show T-0007",
                    "for t in T-0007 T-0008; do sampo task show $x | grep -q '^status: done' || exit 1; done"):
            self.audit.add_ac("example T-0007 should close", cmd)
        self.host.set_section("Log", "- 2026-12-16T20:40:00Z mentioned T-0008")
        r = self.report()
        self.assertEqual(r["audit_cycles"], [])
        self.assertIsNone(r["proposal"])
        self.assertNotIn(self.a.id, r["statuses"])
        self.assertTrue(all(row["kind"] == "review" for row in r["criteria"]))

    def test_literal_status_check_is_not_met_by_a_drop_or_an_old_checkmark(self):
        fold(self.independent, self.fix)
        self.audit.set_section("Acceptance criteria", self.audit.section("Acceptance criteria").replace("[ ]", "[x]"))
        r = self.report()
        self.assertEqual(r["unresolved"], [self.independent.id])
        self.assertIsNone(r["proposal"])
        self.assertTrue(r["audit_cycles"])
        self.independent.meta["status"] = "done"
        r = self.report()
        self.assertEqual(r["unresolved"], [])
        self.assertIn(self.independent.id, r["proposal"]["keep_done"])

    def test_newer_ordinary_drop_cancels_the_fold_and_a_changed_graph_blocks_the_proposal(self):
        self.fix.meta["depends_on"] = [self.a.id]
        self.assertIsNone(self.report()["proposal"])
        self.audit.append_log("dropped: separate issue")
        r = self.report()
        self.assertEqual(r["folds"], [[self.landing.id, self.host.id]])
        self.assertEqual(r["audit_cycles"], [])

    def test_missing_explicit_wait_or_invalid_redirect_prevents_a_proposal(self):
        # A missing ordinary dependency is invisible to open_deps. A partial snapshot cannot prove it done.
        del self.by[self.fix.id]
        r = self.report()
        self.assertIsNone(r["proposal"])
        self.assertEqual(r["unresolved"], [self.fix.id])
        self.by[self.fix.id] = self.fix
        self.fix.meta["status"] = "dropped"
        self.fix.set_section("Log", "- 2026-12-18T00:00:00Z dropped: folded into T-0009 and T-0004")
        self.assertIn(self.fix.id, self.report()["unresolved"])

    def test_batch_member_source_and_urgent_omission_follow_open_deps(self):
        member = task(10, waits=[self.fix], inferred=[self.receipt])
        self.by[member.id] = member
        member.meta["batched_in"] = self.independent.id
        self.independent.meta.update(batch=[member.id], priority="urgent", depends_on=[])
        r = self.report()
        self.assertEqual([e for e in r["edges"] if e["from"] == self.independent.id], [
            {"from": self.independent.id, "source": member.id, "field": "depends_on", "via": self.fix.id,
             "to": self.fix.id, "layer": "scheduler"}])
        self.assertIn({"source": member.id, "field": "inferred_deps", "via": self.receipt.id}, r["inactive"])

    def test_either_folded_request_finds_the_current_audit(self):
        for task_id in (self.audit.id, self.landing.id):
            self.assertEqual(audit.inspect(self.by, task_id), self.report())
        self.audit.append_log("dropped: ordinary drop")
        with self.assertRaises(ValueError):
            audit.inspect(self.by, self.audit.id)

    def test_snapshot_is_read_only_and_uses_only_the_sampo_task_store(self):
        with tempfile.TemporaryDirectory() as d:
            repo = Path(d).resolve()
            folder = repo / "state/projects/foreman-4a056f/tasks"
            folder.mkdir(parents=True)
            for tid, b in self.by.items():
                (folder / f"{tid}-item.md").write_text(b.render())
            untouched = {p: p.stat().st_mtime_ns for p in repo.rglob("*")}
            r = audit.snapshot(repo, self.host.id)
            self.assertEqual(r["proposal"], self.report()["proposal"])
            self.assertEqual(untouched, {p: p.stat().st_mtime_ns for p in repo.rglob("*")})
            bad = folder / "T-9999-extra.md"
            bad.symlink_to(folder / "T-0001-item.md")
            with self.assertRaises((ValueError, OSError)):
                audit.snapshot(repo, self.host.id)
            bad.unlink()
            bad.write_text(self.a.render())
            with self.assertRaises(ValueError):
                audit.snapshot(repo, self.host.id)
