"""T-5255: project fold counts are snapshots, independent of lane latency."""
# map-links: plugin/lib/sampo/measure.py
import json
from pathlib import Path
import time

from test_fold_page import FoldBase
from sampo import core as c, foldcheck, foldpage, measure


class FoldMeasures(FoldBase):
    def edit(self, tid, **fields):
        b = c.find_brief(self.p, tid)
        b.meta.update(fields)
        c.save_brief(self.p, b)

    def bound(self, name, count, *args, code=0):
        proc = self.fm("measure", name, "--json", *args, check=False)
        self.assertEqual(proc.returncode, code, proc.stderr + proc.stdout)
        row = json.loads(proc.stdout)
        self.assertEqual((row["median"], row["unit"]), (count, "tasks"))
        return row

    def test_counts_the_most_recent_proposal_cohort_including_its_boundary(self):
        now = int(time.time())
        a, b, newer, child, giant = [self.new(f"Fixture request {n}") for n in range(5)]
        for tid, age in ((a, 16), (b, 15), (newer, 14), (child, 18), (giant, 18)):
            self.edit(tid, created=c.iso(now - age))
        self.edit(child, parent=giant)
        self.edit(giant, tier="GIANT")
        self.bound("fold-unfolded", 3, "--max", "2", code=1)
        for age in (15, 20):
            c.log_event(self.p, "fold_propose", ts=c.iso(now - age))
        r = self.bound("fold-unfolded", 2, "--max", "2")
        self.assertEqual((r["newer"], r["newer_ids"]), (1, [newer]))
        self.assertIn(newer, self.fm("measure", "fold-unfolded").stdout)
        self.bound("standalone-open", 3, "--min", "4", code=1)
        self.assertEqual(measure.summary(self.p, "fold-unfolded")["value"], 2)

    def test_stale_reviews_return_to_the_sample_without_rewriting_history(self):
        a, b, old, closed = [self.new(f"Reviewed request {n}") for n in range(4)]
        path = Path(self.repo) / "demo.py"
        path.write_text("first\n")
        for tid in (a, b, old, closed):
            foldpage.set_verdict(self.p, tid, "built", evidence="demo.py:1")
            foldcheck.mark(self.p, tid, "ok")
        self.edit(closed, status="dropped")
        path.write_text("second\n")
        for tid in (b, old):
            foldcheck.mark(self.p, tid, "ok")
        self.edit(b, tier="L")
        ledger = Path(foldcheck.ledger_path(self.p))
        data = self.ledger()
        del data["rows"][old]["review_key"]
        ledger.write_text(json.dumps(data))
        before = ledger.read_bytes()
        res = json.loads(self.fm("fold", "check", "--json").stdout)
        self.assertEqual((res["ok"], res["unchecked"]), (1, 3))
        self.assertEqual({x["id"] for x in res["sample"]}, {a, b, old})
        self.assertFalse(any(t.get("checked") for t in foldpage.snapshot(self.p)["tasks"]))
        self.bound("fold-built-checked", 1)
        self.assertEqual(ledger.read_bytes(), before)
        foldcheck.mark(self.p, a, "ok")
        self.assertEqual(foldcheck.build(self.p)["unchecked"], 2)
        self.bound("fold-built-checked", 2)

    def test_marked_refutations_count_and_placed_items_do_not(self):
        a, b, unmarked, placed = [self.new(f"Checked request {n}") for n in range(4)]
        for tid in (a, b, unmarked, placed):
            foldpage.set_verdict(self.p, tid, "built", evidence="demo.py:1")
        (Path(self.repo) / "demo.py").write_text("verified = True\n")
        foldcheck.mark(self.p, a, "ok")
        foldcheck.mark(self.p, b, "refuted")
        foldcheck.mark(self.p, placed, "ok")
        self.edit(placed, parent=a)
        self.bound("fold-built-checked", 2, "--min", "2")
        self.bound("standalone-open", 1, "--max", "0", code=1)
        self.edit(a, status="dropped")
        self.bound("fold-built-checked", 2, "--min", "3", code=1)
        self.bound("fold-unfolded", 0, "--max", "0")
        self.assertEqual(measure.summary(self.p, "accept-to-live")["unit"], "min")
        help_text = self.fm("measure", "--help").stdout
        for name in ("standalone-open", "fold-unfolded", "fold-built-checked"):
            self.assertIn(name, help_text)
