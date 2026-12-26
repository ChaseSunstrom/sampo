"""T-5254. Apply accepted local verdicts without dropping in-flight or unsupported work."""
# map-links: plugin/lib/sampo/foldapply.py
import os
from unittest import mock

from test_fold_page import FoldBase
from sampo import cli, core as c, foldcheck, foldpage


class ApplyBase(FoldBase):
    def update(self, tid, **fields):
        b = c.find_brief(self.p, tid)
        b.meta.update(fields)
        c.save_brief(self.p, b)

    def snapshot(self):
        return {b.id: c.brief_revision(b.path) for b in c.load_briefs(self.p)}

    def events(self):
        return [e["task"] for e in c.ledger_events(self.p, ("fold_apply",))]

    def apply(self, *args):
        return self.counts("apply", *args)


class Apply(ApplyBase):
    def test_open_batch_members_are_neither_independent_work_nor_move_candidates(self):
        host = self.new("Combined work", "planned")
        item = self.new("Held request")
        loose = self.new("Standalone request")
        self.update(item, batched_in=host)
        self.update(host, batch=[item])
        page = self.counts("page", "--json")
        self.assertEqual(page["standalone"], 2)  # host and unrelated task
        self.assertEqual(page["verdicts"]["placed"], 1)
        self.assertEqual(set(self.counts("propose", "--json")["drafts"]), {loose})
        good, refused = foldpage.set_verdicts(self.p, {i: {"verdict": "stays"} for i in (host, item)}, proposals=True)
        self.assertFalse(good)
        self.assertEqual(set(refused), {host, item})

    def test_old_verdict_cannot_drop_or_absorb_a_live_batch_member(self):
        host = self.new("Combined work", "planned")
        item = self.new("Held request")
        loose = self.new("Standalone request")
        self.update(item, batched_in=host)
        self.update(host, batch=[item])
        foldpage.set_verdict(self.p, item, "dropped", why="old verdict")
        foldpage.set_verdict(self.p, loose, "merged", to=item)
        before = self.snapshot()
        self.assertEqual(set(self.apply()["left"]), {item, loose})
        self.assertEqual(before, self.snapshot())
        self.assertFalse(self.events())

    def test_closed_or_missing_host_releases_members_to_the_standalone_list(self):
        closed = self.new("Older group", "planned")
        self.update(closed, status="dropped")
        for h in (closed, "T-9955"):
            self.update(self.new("Queued after " + h), batched_in=h)
        counts = self.fm_json("state", "--json")["fold"]
        self.assertEqual((counts["standalone"], counts["verdicts"]["unfolded"]), (2, 2))

    def test_dry_then_apply_then_repeat(self):
        target = self.new("Primary feature", "planned")
        a, b, d, e, f = [self.new(f"Additional request {n}") for n in range(5)]
        with open(os.path.join(self.repo, "feature.txt"), "w") as out:
            out.write("exists\n")
        foldpage.set_verdict(self.p, a, "merged", to=target)
        foldpage.set_verdict(self.p, b, "dropped", why="withdrawn by owner")
        foldpage.set_verdict(self.p, d, "built", evidence="feature.txt:1")
        foldcheck.mark(self.p, d, "ok")
        foldpage.set_verdict(self.p, e, "built", evidence="feature.txt:1")
        foldcheck.mark(self.p, e, "refuted")
        foldpage.set_verdict(self.p, f, "stays")
        before = self.snapshot()
        preview = self.apply("--dry-run")
        self.assertEqual(before, self.snapshot())
        self.assertFalse(self.events())
        got = self.apply()
        self.assertEqual(got["moved"], preview["moved"])
        self.assertEqual(set(got["moved"]), {a, b, d})
        self.assertEqual(set(got["left"]), {e, f})
        self.assertCountEqual(self.events(), [a, b, d])
        for tid, why in ((a, "merged into " + target), (b, "withdrawn by owner"), (d, "feature.txt:1")):
            item = c.find_brief(self.p, tid)
            self.assertEqual(item.status, "dropped")
            self.assertIn(why, item.section("Log"))
        t = c.find_brief(self.p, target)
        self.assertEqual(sum(a in x.text for x in t.steps()), 1)
        self.assertIn(a, t.section("Log"))
        after = self.snapshot()
        self.assertEqual(before.keys(), after.keys())
        self.assertFalse(self.apply()["moved"])
        self.assertEqual(self.snapshot(), after)
        self.assertEqual(len(self.events()), 3)

    def test_a_line_alone_or_an_old_review_cannot_discard_a_request(self):
        task = self.new("Keep the full contract")
        path = os.path.join(self.repo, "proof.txt")
        def write(text):
            with open(path, "w") as f:
                f.write(text)
        write("Mention only")
        foldpage.set_verdict(self.p, task, "built", evidence="proof.txt:1")
        self.assertIn(task, self.apply("--dry-run")["left"])
        self.assertIn(task, self.apply()["left"])
        foldcheck.mark(self.p, task, "ok")
        self.assertIn(task, self.apply("--dry-run")["moved"])
        write("Different content on the same line")
        self.assertIn(task, self.apply()["left"])
        foldcheck.mark(self.p, task, "ok")
        self.update(task, scope=["new.py"])
        self.assertIn(task, self.apply()["left"])
        foldcheck.mark(self.p, task, "ok")
        original = cli.cmd_task

        def changed(args, **kwargs):
            write("Changed after preview")
            return original(args, **kwargs)

        with mock.patch.object(cli, "cmd_task", side_effect=changed) as called:
            self.assertEqual(cli.main(["-p", self.p.slug, "fold", "apply", task]), 0)
            called.assert_called_once()
        self.assertEqual(c.find_brief(self.p, task).status, "captured")
        self.assertFalse(self.events())

    def test_lanes_missing_evidence_closed_target_and_chains_held(self):
        a, b, d, e, f = [self.new(f"Pending request {n}") for n in range(5)]
        self.update(a, lane="retained-work")
        self.update(f, status="done")
        foldpage.set_verdict(self.p, a, "dropped", why="withdrawn")
        foldpage.set_verdict(self.p, b, "built", evidence="missing-file:3")
        foldpage.set_verdict(self.p, d, "merged", to=f)
        foldpage.set_verdict(self.p, e, "merged", to=d)
        before = self.snapshot()
        got = self.apply()
        for tid, reason in ((a, "lane"), (b, "evidence"), (d, "closed"), (e, "verdict")):
            self.assertIn(reason, got["left"][tid])
        self.assertEqual(before, self.snapshot())

    def test_target_edit_blocks_the_drop_and_reopening_does_not_reapply_old_rulings(self):
        a, b = self.new("Keep this task", "planned"), self.new("Consolidate this")
        foldpage.set_verdict(self.p, b, "merged", to=a)
        original = cli.cmd_task

        def edited(args, **kw):
            self.update(a, status="done")
            return original(args, **kw)

        with mock.patch.object(cli, "cmd_task", side_effect=edited):
            self.assertEqual(cli.main(["-p", self.p.slug, "fold", "apply", b]), 0)
        self.assertFalse(self.apply()["moved"])
        self.assertEqual(c.find_brief(self.p, b).status, "captured")
        self.update(a, status="planned")
        self.assertIn(b, self.apply()["moved"])
        self.update(b, status="captured")
        self.assertFalse(self.apply()["moved"])
        self.assertEqual(self.events(), [b])
        self.assertEqual(c.find_brief(self.p, b).status, "captured")

    def test_changed_lane_after_preview_blocks_the_drop_and_retry_reuses_the_step(self):
        a, b = self.new("Primary request", "planned"), self.new("Extra request")
        foldpage.set_verdict(self.p, b, "merged", to=a)
        original = cli.cmd_task

        def acquired(args, **kw):
            self.update(b, lane="just-started")
            return original(args, **kw)

        with mock.patch.object(cli, "cmd_task", side_effect=acquired):
            self.assertEqual(cli.main(["-p", self.p.slug, "fold", "apply", b]), 0)
        self.assertEqual(c.find_brief(self.p, b).status, "captured")
        self.assertFalse(self.events())
        self.update(b, lane=None)
        self.assertIn(b, self.apply(b)["moved"])
        self.assertEqual(sum(b in x.text for x in c.find_brief(self.p, a).steps()), 1)


class Join(ApplyBase):
    def milestone(self):
        tid = self.new(f"Roll out milestone {len(self.snapshot())}", "planned")
        self.update(tid, tier="XL")
        return tid

    def test_fold_capture_but_adopt_criteria_plan_and_lane(self):
        m = self.milestone()
        a = self.new("Unplanned request")
        b, d, e = [self.new(f"Planned piece {n}", "planned") for n in range(3)]
        self.update(b, scope=["b.py"])
        self.update(d, scope=["d.py"], status="captured")
        self.update(e, scope=["e.py"], lane="retained-lane")
        for tid in (a, b, d, e):
            foldpage.set_verdict(self.p, tid, "joined", to=m)
        before = self.snapshot()
        preview = self.apply("--dry-run")
        self.assertEqual(before, self.snapshot())
        self.assertFalse(self.events())
        r = self.apply()
        self.assertEqual(preview["moved"], r["moved"])
        self.assertEqual(r["left"], {})
        self.assertEqual(r["needs_folds"], [m])
        self.assertCountEqual(self.events(), [a, b, d, e])
        self.assertEqual(c.find_brief(self.p, a).meta["folded_into"], m)
        for tid in (b, d, e):
            child = c.find_brief(self.p, tid)
            self.assertEqual(child.meta["parent"], m)
            self.assertTrue(child.acceptance())
            self.assertNotIn(child.status, c.CLOSED)
        self.assertEqual(c.find_brief(self.p, e).meta["lane"], "retained-lane")
        target = c.find_brief(self.p, m)
        self.assertIn(a, target.section("Folded"))
        self.assertEqual(set(target.meta["depends_on"]), {b, d, e})
        after = self.snapshot()
        self.assertFalse(self.apply()["moved"])
        self.assertEqual(after, self.snapshot())

    def test_invalid_target_and_existing_adopt_gate_hold(self):
        m = self.milestone()
        other = self.new("Smaller task")
        closed = self.milestone()
        self.update(closed, status="done")
        a, b, d = [self.new(f"Request in queue {i}") for i in range(3)]
        self.update(d, lane="without-criteria")
        for item, target in ((a, other), (b, closed), (d, m)):
            foldpage.set_verdict(self.p, item, "joined", to=target)
        before = self.snapshot()
        held = self.apply()["left"]
        for tid, reason in ((a, "big"), (b, "closed"), (d, "criterion")):
            self.assertIn(reason, held[tid])
        self.assertEqual(self.snapshot(), before)

    def test_partial_adoption_does_not_take_changed_scope(self):
        from sampo import big
        m, a = self.milestone(), self.new("Adoptable", "planned")
        self.update(a, scope=["original.py"])
        foldpage.set_verdict(self.p, a, "joined", to=m)
        member = c.find_brief(self.p, a)
        text = big._block_text("a1", member, False, [])
        sig = big._sig(big.parse_blocks(text)[0][0])
        parent = c.find_brief(self.p, m)
        parent.set_section("Breakdown", text)
        parent.set_section("Children", big._child_line("a1", a, member.title, sig))
        parent.meta["depends_on"] = [a]
        c.save_brief(self.p, parent)
        self.update(a, scope=["different.py"])
        self.assertIn("changed", self.apply()["left"][a])
        self.assertFalse(self.events())
        self.update(a, scope=["original.py"])
        self.assertIn(a, self.apply()["moved"])
        self.assertEqual(c.find_brief(self.p, a).meta["parent"], m)
        self.assertEqual(c.find_brief(self.p, m).section("Children").count(a), 1)

    def test_replaced_verdict_does_not_adopt_from_the_old_preview(self):
        from sampo import big
        m, a = self.milestone(), self.new("Adoptable", "planned")
        self.update(a, scope=["piece.py"])
        foldpage.set_verdict(self.p, a, "joined", to=m)
        before = self.snapshot()
        original = big.task_adopt

        def replaced(p, args, **kw):
            foldpage.set_verdict(p, a, "stays")
            return original(p, args, **kw)

        with mock.patch.object(big, "task_adopt", side_effect=replaced) as call:
            self.assertEqual(cli.main(["-p", self.p.slug, "fold", "apply", a]), 0)
            call.assert_called_once()
        self.assertEqual(before, self.snapshot())
        self.assertFalse(self.events())

    def test_changed_source_after_parent_write_is_not_closed_on_resume(self):
        m = self.milestone()
        a = self.new("Unplanned addendum")
        foldpage.set_verdict(self.p, a, "joined", to=m)
        original = cli.mutate

        def edited(p, tid, *args, **kw):
            r = original(p, tid, *args, **kw)
            if tid == m:
                self.update(a, lane="new-lane")
            return r

        with mock.patch.object(cli, "mutate", side_effect=edited):
            self.assertEqual(cli.main(["-p", self.p.slug, "fold", "apply", a]), 0)
        self.assertIn(a, c.find_brief(self.p, m).section("Folded"))
        self.assertFalse(self.apply()["moved"])
        self.assertEqual(c.find_brief(self.p, a).status, "captured")
        self.assertFalse(self.events())
        self.update(a, lane=None)
        self.assertIn(a, self.apply()["moved"])
        self.assertEqual(c.find_brief(self.p, m).section("Folded").count(a), 1)
        self.assertEqual(self.events(), [a])
