"""T-14296. One final decision per task, even if a task was folded then reopened."""
# map-links: plugin/lib/sampo/steward_labels.py
import json
import os

from helpers import SampoTestCase
from sampo import core as c, steward_labels as labels


class FinalOutcome(SampoTestCase):
    def test_reopened_task_labels_follow_the_last_outcome_in_ledger_order(self):
        p = c._project(c.slug_for(self.repo), self.repo)
        b = c.Brief.new("T-0101", "Restore export", "FIX", "S", status="dropped")
        briefs = {b.id: b}
        events = []

        def event(kind, **data):
            events.append(dict(task=b.id, event=kind, ts=f"2026-11-01T10:00:0{len(events)}Z", data=data))

        def rows(use):
            return labels._rows(p, use, None, briefs, events)

        event("task_done_in", host="T-0102")
        event("task_drop", reason="duplicate of T-0103")
        self.assertEqual([(label, t) for _, label, t, _ in rows("dedupe")], [("same", events[-1]["ts"])])
        event("task_drop", reason="obsolete")
        self.assertEqual(rows("dedupe"), [])
        b.meta["status"] = "done"
        event("task_done", type="FEATURE", changed=15)
        self.assertEqual(rows("dedupe"), [])
        event("task_done_in", host="T-0111")
        for use, expected in (("dedupe", "same"), ("intake-type", "FIX"), ("intake-tier", "S")):
            self.assertEqual([(label, t) for _, label, t, _ in rows(use)], [(expected, events[-1]["ts"])])

    def test_a_later_ordinary_close_suppresses_a_fold_even_when_the_clock_moves_back(self):
        p = c._project(c.slug_for(self.repo), self.repo)
        b = c.Brief.new("T-0101", "Restore export", "FIX", "S", status="done")
        other = c.Brief.new("T-0102", "Keep imports", "FIX", "S", status="done")
        briefs = {b.id: b, other.id: other}
        late, early = "2026-11-01T10:03:00Z", "2026-11-01T10:01:00Z"
        events = [dict(task=b.id, event="task_done_in", ts=late, data={}),
                  dict(task=other.id, event="task_done_in", ts=late, data={}),
                  dict(task=b.id, event="task_done", ts=early, data={"type": "FEATURE"})]
        same = labels._rows(p, "dedupe", None, briefs, events)
        self.assertEqual([(text, label) for text, label, _, _ in same], [("Keep imports", "same")])
        intake = labels._rows(p, "intake-type", None, briefs, events)
        self.assertEqual([(label, at) for _, label, at, _ in intake], [("FEATURE", early), ("FIX", late)])

    def test_dedupe_reads_a_single_ledger_pass_and_keeps_only_the_final_pair(self):
        p = c._project(c.slug_for(self.repo), self.repo)
        a = c.Brief.new("T-0101", "Restore export", "FIX", "S", status="dropped")
        b = c.Brief.new("T-0102", "Export a report", "FIX", "S", status="done")
        old = c.Brief.new("T-0103", "Other request", "FIX", "S", status="done")
        briefs = {x.id: x for x in (a, b, old)}
        # A second scan would exhaust a streamed ledger and lose the only
        # training pair. The last outcome must also choose the right host.
        events = iter([
            dict(task=a.id, event="task_done_in", ts="2026-11-01T10:02:00Z", data={"host": old.id}),
            dict(task=b.id, event="task_done", ts="2026-11-01T10:01:00Z", data={}),
            dict(task=a.id, event="task_drop", ts="2026-11-01T10:00:00Z", data={"reason": "duplicate of T-0102"}),
        ])
        self.assertEqual(labels._rows(p, "dedupe", None, briefs, events),
                         [("Restore export || Export a report", "same", "2026-11-01T10:00:00Z", p.slug)])

    def test_labels_reports_the_count_without_exposing_unreadable_files(self):
        self.fm("init")
        p = c.find_project(self.repo)
        path = os.path.join(p.dir, "tasks", "T-1234-private.md")
        os.makedirs(path)
        out = self.fm("steward", "labels", "--json").stdout
        self.assertEqual(json.loads(out)["unreadable"], 1)
        self.assertNotIn("private", out)
