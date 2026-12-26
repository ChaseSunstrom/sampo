"""T-5258. Follow drafts through review and placement in one isolated project."""
# map-links: plugin/lib/sampo/foldapply.py plugin/lib/sampo/foldcheck.py plugin/lib/sampo/foldpage.py plugin/lib/sampo/foldpropose.py plugin/lib/sampo/measure.py
from test_fold_propose import Fixture
from sampo import core as c, foldpropose


class FoldWhole(Fixture):
    def test_reader_and_rules_round_trip_through_explicit_review_to_measured_closure(self):
        done = self.update(self.new("Fix orbital drift"), status="done")
        self.cite(done)
        built = self.new("A previously delivered change")
        milestone = self.update(self.new("Monsoon weather prediction", "planned"), tier="XL")
        joined = self.new("Publish monsoon weather prediction charts")
        duplicate = "Recover encrypted walrus ledger from unreachable disk"
        primary, extra = [self.new(duplicate, "planned") for _ in range(2)]
        reader = self.source(dict(id=built, built_by=done, verdict="built", model="offline-reader"))
        self.assertEqual(self.counts("propose", "--from", reader)["proposed"], 1)
        self.counts("propose")
        drafts = foldpropose.load(self.p)
        self.assertEqual(drafts[built]["source"], "offline-reader")
        self.assertEqual(drafts[built]["evidence"], "plugin/feature.py:2")
        self.assertEqual((drafts[extra]["to"], drafts[joined]["to"]), (primary, milestone))
        expected = {built: "built", joined: "joined", primary: "stays", extra: "merged"}
        self.assertEqual({k: d["verdict"] for k, d in drafts.items()}, expected)
        self.assertFalse(self.counts("apply")["moved"], "drafts must never apply implicitly")

        self.assertCountEqual(self.counts("accept", *expected)["accepted"], expected)
        self.assertFalse(foldpropose.load(self.p))
        self.assertEqual({k: d["verdict"] for k, d in self.ledger()["rows"].items()}, expected)
        [sample] = self.counts("check", "--n", "1", "--seed", "8")["sample"]
        self.assertEqual(sample["id"], built)
        self.assertTrue(sample["file_exists"] and sample["line_exists"])
        self.counts("check", "--mark", built, "ok")
        self.assertEqual(self.ledger()["rows"][built]["checked"], "ok")

        before = self.counts("apply", "--dry-run")
        moved = self.counts("apply")
        self.assertEqual(before["moved"], moved["moved"])
        self.assertEqual(set(moved["moved"]), {built, joined, extra}, moved)
        self.assertFalse(self.counts("apply")["moved"])
        self.assertEqual(c.find_brief(self.p, joined).meta["folded_into"], milestone)
        self.assertEqual(sum(extra in step.text for step in c.find_brief(self.p, primary).steps()), 1)
        page = self.counts("page")
        self.assertEqual({x["id"]: x["verdict"] for x in page["tasks"]}, {primary: "stays", milestone: "placed"})
        closed = {x["id"]: x for x in page["closed_rows"]}
        self.assertEqual({k: v["verdict"] for k, v in closed.items()}, {k: expected[k] for k in moved["moved"]})
        self.assertEqual(closed[built]["checked"], "ok")
        for measure, count in (("fold-unfolded", 0), ("standalone-open", 1)):
            result = self.fm_json("measure", measure, "--max", str(count))
            self.assertEqual(result["median"], count)
