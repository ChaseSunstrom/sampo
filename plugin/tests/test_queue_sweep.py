"""T-6921: the queue's upkeep (tidy._sweep_queue, the night's `queue` step): a not-started M plan that is small goes to S
with its reason logged, related queued tasks are batched, and a second run changes nothing."""
# map-links: plugin/lib/sampo/tidy.py plugin/lib/sampo/night.py plugin/lib/sampo/cli.py
import json
import os

from helpers import ForemanTestCase
from sampo import core as c, tidy


class QueueSweep(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        os.makedirs(os.path.join(self.p.dir, "tasks"), exist_ok=True)

    def task(self, n, title, tier="M", scope=("a.py",), steps=3, status="planned"):
        tid = f"T-{n:04d}"
        b = c.Brief.new(tid, title, "FEATURE", tier, scope=list(scope), status=status)
        b.set_section("Steps", "\n".join(f"{i}. [ ] step {i}" for i in range(1, steps + 1)))
        with open(os.path.join(self.p.dir, "tasks", tid + ".md"), "w", encoding="utf-8") as f:
            f.write(b.render())
        return tid

    def briefs(self):
        return {b.id: b for b in c.load_briefs(self.p)}

    def test_retier_down_moves_a_small_not_started_m_plan_to_s_and_the_rest_stay_m(self):  # T-6921
        small = self.task(1, "Retune the cache eviction", scope=("cache.py",))
        wide = self.task(2, "Rework the mailer", scope=("mail.py", "send.py", "queue.py"))
        long = self.task(3, "Rebuild the scheduler", scope=("sched.py",), steps=4)
        glob = self.task(4, "Reshape the parser", scope=("parse/*.py",))
        lane = self.task(5, "Move the importer", scope=("imp.py",))
        b = c.find_brief(self.p, lane)
        b.meta["lane"] = "/tmp/lane-5"
        c.save_brief(self.p, b)
        actions = []
        findings = tidy._sweep_queue(self.p, True, actions)
        tiers = {k: v.tier for k, v in self.briefs().items()}
        self.assertEqual(tiers[small], "S")
        self.assertEqual({tiers[x] for x in (wide, long, glob, lane)}, {"M"})
        self.assertIn("retiered from M to S", self.briefs()[small].render())
        self.assertIn(("retier", small), actions)
        self.assertIn("queue_retier", [f["kind"] for f in findings])

    def test_retier_down_leaves_a_task_flagged_explore_or_confirm(self):  # T-6921: S would skip slow autonomy's approval
        ids = [self.task(61, "Retune the cache eviction", scope=("cache.py",)), self.task(62, "Rework the mailer", scope=("mail.py",)),
               self.task(63, "Rebuild the scheduler", scope=("sched.py",))]
        for tid, flag in zip(ids, ("explore", "confirm")):
            b = c.find_brief(self.p, tid)
            b.meta[flag] = True
            c.save_brief(self.p, b)
        actions = []
        tidy._sweep_queue(self.p, True, actions)
        self.assertEqual([self.briefs()[t].tier for t in ids], ["M", "M", "S"])
        self.assertEqual([x for x in actions if x[0] == "retier"], [("retier", ids[2])])

    def test_batch_related_batches_the_related_queued_tasks(self):  # T-6921
        first = self.task(11, "Add a CSV export to the report", tier="S", scope=("report/export.py",))
        second = self.task(12, "Add a CSV export option to the report page", tier="S", scope=("report/export.py",))
        before = set(self.briefs())
        actions = []
        findings = tidy._sweep_queue(self.p, True, actions)
        after = self.briefs()
        self.assertEqual(len(set(after) - before), 1, "one batch host is made")
        self.assertTrue(c.batched(after[first], after) or c.batched(after[second], after))
        self.assertIn("queue_batch", [f["kind"] for f in findings])
        self.assertIn(("batch", 1), actions)

    def flagged(self, tid, **meta):
        b = c.find_brief(self.p, tid)
        b.meta.update(meta)
        c.save_brief(self.p, b)
        return tid

    def test_explore_confirm_dependent_started_and_batched_tasks_are_left_alone(self):
        small = dict(scope=("report/export.py",))
        kept = [self.flagged(self.task(51, "Add a CSV export to the report", **small), explore=True),
                self.flagged(self.task(52, "Add a CSV export to the report page", **small), confirm=True),
                self.task(53, "Add a CSV export to the report list", status="active", **small),
                self.flagged(self.task(54, "Add a CSV export to the report mail", **small), batched_in="T-0055")]
        self.flagged(self.task(55, "The report exports", status="active", scope=("report/all.py",)), batch=[kept[3]])
        waits = self.flagged(self.task(56, "Retune the cache eviction", scope=("cache.py",)), depends_on=[kept[2]])
        before = {k: b.render() for k, b in self.briefs().items()}
        actions = []
        self.assertEqual(tidy._sweep_queue(self.p, True, actions), [])
        self.assertEqual(actions, [])
        self.assertEqual({k: b.render() for k, b in self.briefs().items()}, before)
        self.assertEqual({before[k].count("tier: M") for k in (*kept, waits)}, {1})

    def test_a_dry_run_names_the_three_related_tasks_and_apply_keeps_each_ones_criteria(self):
        ids = [self.task(n, f"Add a CSV export to the report {w}", tier="S", scope=("report/export.py",))
               for n, w in ((61, "page"), (62, "list"), (63, "mail"))]
        for tid in ids:
            b = c.find_brief(self.p, tid)
            b.set_section("Acceptance criteria", f"- [ ] {tid} exports — verify with `true {tid}`")
            c.save_brief(self.p, b)
        small = self.task(64, "Retune the cache eviction", scope=("cache.py",))
        before, actions = {k: b.render() for k, b in self.briefs().items()}, []
        said = {f["kind"]: f["detail"] for f in tidy._sweep_queue(self.p, False, actions)}
        self.assertIn(" + ".join(ids), said["queue_batch"])
        self.assertIn(small, said["queue_retier"])
        self.assertEqual((actions, {k: b.render() for k, b in self.briefs().items()}), ([], before), "a dry run changes nothing")
        tidy._sweep_queue(self.p, True, [])
        after = self.briefs()
        host, = set(after) - set(before)
        self.assertEqual({after[t].meta.get("batched_in") for t in ids}, {host})
        for t in ids:
            self.assertIn(f"{t} exports", after[t].section("Acceptance criteria"))
            self.assertIn(f"{t} exports", after[host].section("Acceptance criteria"))

    def test_a_brief_taken_between_the_scan_and_the_save_is_left_as_it_is(self):  # T-6921: judged again under the lock
        from unittest import mock
        tid = self.task(31, "Retune the cache eviction", scope=("cache.py",))
        real, calls = c.load_briefs, []

        def load_then_lane(p, *a, **kw):  # another session focuses it after the scan read its copy
            out = real(p, *a, **kw)
            if not calls:
                calls.append(1)
                b = c.find_brief(self.p, tid)
                b.meta["lane"] = "/tmp/lane-31"
                c.save_brief(self.p, b)
            return out
        actions = []
        with mock.patch.object(c, "load_briefs", side_effect=load_then_lane):
            tidy._sweep_queue(self.p, True, actions)
        b = c.find_brief(self.p, tid)
        self.assertEqual(b.tier, "M", "the lane taken meanwhile keeps the task M")
        self.assertEqual(b.meta.get("lane"), "/tmp/lane-31", "and its lane field is not overwritten")
        self.assertNotIn(("retier", tid), actions)

    def test_a_plan_with_no_steps_is_not_a_small_plan(self):  # T-6921: at most three steps means one to three
        tid = self.task(41, "Retune the cache eviction", scope=("cache.py",), steps=0)
        tidy._sweep_queue(self.p, True, [])
        self.assertEqual(c.find_brief(self.p, tid).tier, "M", "nothing says what the task will do: it stays M")

    def test_a_group_that_cannot_be_a_host_is_said_and_the_other_groups_still_run(self):  # T-6921: a cycle between batches
        from unittest import mock
        from sampo import cli
        self.task(51, "Add a CSV export to the report", tier="S", scope=("report/export.py",))
        self.task(52, "Add a CSV export option to the report page", tier="S", scope=("report/export.py",))
        self.task(53, "Add a PDF export to the invoice", tier="S", scope=("invoice/pdf.py",))  # its own folder: its own group
        self.task(54, "Add a PDF export option to the invoice page", tier="S", scope=("invoice/pdf.py",))
        real, calls = cli._make_batch, []

        def first_refused(p, ids, *a, **kw):
            calls.append(list(ids))
            if len(calls) == 1:
                raise cli.UsageError("a batch is two or more items")  # the split made a cycle between the batches
            return real(p, ids, *a, **kw)
        real_split = cli._split_batch

        def two_groups(p, members):  # the split a cycle needs: two groups where one host would fit
            ids = [b.id for b in members]
            return [ids[:2], ids[2:]] if len(ids) > 2 else real_split(p, members)
        with mock.patch.object(cli, "_make_batch", side_effect=first_refused), \
                mock.patch.object(cli, "_split_batch", side_effect=two_groups):
            findings = tidy._sweep_queue(self.p, True, [])
        self.assertEqual(len(calls), 2, "the second group is still made after the first one's refusal")
        said = [f for f in findings if f["kind"] == "queue_batch" and f["severity"] == "warn"]
        self.assertEqual(len(said), 1, "the refused group is named in a finding")
        self.assertIn("not made", said[0]["detail"])

    def test_the_project_lock_is_free_while_groups_are_worked_out_and_between_two_batches(self):  # T-15386
        from unittest import mock
        from sampo import cli
        for n, (what, scope) in enumerate((("a CSV export to the report", "report/export.py"), ("a PDF export to the invoice", "invoice/pdf.py"))):
            self.task(70 + 2 * n, f"Add {what}", tier="S", scope=(scope,))
            self.task(71 + 2 * n, f"Add {what} page", tier="S", scope=(scope,))
        free, split, make = [], cli._split_batch, cli._make_batch

        def lock_is_free(name, real):
            def call(p, *a, **kw):
                with c.lock(self.p.dir, timeout=0.2):  # a LockTimeout when the sweep holds it
                    free.append(name)
                return real(p, *a, **kw)
            return call
        with mock.patch.object(cli, "_split_batch", side_effect=lock_is_free("split", split)), \
                mock.patch.object(cli, "_make_batch", side_effect=lock_is_free("make", make)):
            tidy._sweep_queue(self.p, True, [])
        self.assertIn("split", free)
        self.assertIn("make", free)
        self.assertTrue(all(b.meta.get("batched_in") for t, b in self.briefs().items() if t in ("T-0070", "T-0071", "T-0072", "T-0073")))

    def test_a_second_run_changes_nothing_and_the_night_runs_the_step(self):  # T-6921: idempotent_and_night
        from sampo import night as snight
        self.task(21, "Retune the cache eviction", scope=("cache.py",))
        self.task(22, "Add a CSV export to the report", tier="S", scope=("report/export.py",))
        self.task(23, "Add a CSV export option to the report page", tier="S", scope=("report/export.py",))
        first = json.loads(self.fm("tidy", "--apply", "--queue", "--json").stdout)
        self.assertTrue(first["findings"])
        second = json.loads(self.fm("tidy", "--apply", "--queue", "--json").stdout)
        self.assertEqual(second["findings"], [])
        self.assertEqual(second["actions"], [])
        self.assertEqual(dict((n, a) for n, a, _ in snight.jobs(self.p))["queue sweep"], ["tidy", "--apply", "--queue"])
