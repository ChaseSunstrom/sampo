"""T-5253. Real project-local draft and verdict files with no model calls."""
# map-links: plugin/lib/sampo/foldpropose.py plugin/lib/sampo/foldpage.py
import json
from pathlib import Path

from test_fold_page import FoldBase
from sampo import core as c, foldpropose as proposals


class Fixture(FoldBase):
    def update(self, tid, children=None, **kw):
        b = c.find_brief(self.p, tid)
        b.meta.update(kw)
        if children:
            b.set_section("Children", children)
        c.save_brief(self.p, b)
        return tid

    def cite(self, tid):
        d = Path(self.repo, "plugin")
        d.mkdir(exist_ok=True)
        (d / "feature.py").write_text(f"# {tid}0 near miss\n# {tid} landed\n")
        self.assertEqual(c._git(self.repo, "add", "plugin/feature.py", proc=True).returncode, 0)

    def source(self, *rows):
        path = Path(self.tmp, "drafts.jsonl")
        path.write_text("".join(json.dumps(x) + "\n" for x in rows))
        return str(path)


class Reader(Fixture):
    def test_tracked_evidence_programme_target_and_explicit_bulk_accept(self):
        done = self.update(self.new("Earlier engine"), status="done")
        other = self.update(self.new("Missing engine"), status="done")
        self.cite(done)
        Path(self.repo, "plugin", "ignored").write_text(other)
        milestone = self.update(self.new("The fold"), tier="XL")
        self.update(self.new("PROGRAMME 4 Work shaping"), tier="GIANT", children=f"m3 → {milestone}  The fold  (block 90f07c62)")
        built, loose, joined, fixed = [self.new(f"Different item {n}") for n in range(4)]
        self.fm("fold", "set", fixed, "stays")
        file = self.source(dict(id=int(built[2:]), verdict="built", built_by=done, model="reader-a"),
                           dict(id=loose, built_by=other), dict(id=joined, to="P4.m3"), dict(id=fixed, verdict="dropped"))
        out = self.counts("propose", "--from", file)
        self.assertEqual((out["proposed"], out["skipped"]), (3, 1))
        drafts = proposals.load(self.p)
        self.assertNotIn(fixed, drafts)
        self.assertEqual(drafts[built]["source"], "reader-a")
        self.assertEqual(drafts[built]["evidence"], "plugin/feature.py:2")
        self.assertEqual(drafts[loose]["verdict"], "stays")
        self.assertIn("no tracked", drafts[loose]["why"])
        self.assertEqual(drafts[joined]["to"], milestone)
        self.assertEqual([e["event"] for e in c.ledger_tail(self.p) if e["event"] == "fold_propose"], ["fold_propose"])
        self.assertEqual(self.counts("accept", "--only", "built")["accepted"], [built])
        self.assertEqual(self.counts("accept", joined)["accepted"], [joined])
        self.assertEqual(set(proposals.load(self.p)), {loose})
        self.assertEqual(self.ledger()["rows"][joined]["verdict"], "joined")
        self.assertEqual(c.find_brief(self.p, built).status, "captured")

    def test_invalid_line_aborts_import_and_corrupt_file_is_preserved(self):
        tid = self.new("The original")
        file = self.source(dict(id=tid, verdict="stays"), {"verdict": "built"})
        r = self.fm("fold", "propose", "--from", file, check=False)
        self.assertIn("line 2", r.stderr)
        path = Path(proposals.path(self.p))
        self.assertFalse(path.exists())
        path.write_text("bad")
        file = self.source(dict(id=tid, verdict="stays"))
        self.assertNotEqual(self.fm("fold", "propose", "--from", file, check=False).returncode, 0)
        self.assertEqual(path.read_text(), "bad")

    def test_partial_accept_keeps_refused_and_preserves_intervening_verdict(self):
        a, b, d = [self.new(f"Request number {n}") for n in range(3)]
        file = self.source(dict(id=a, verdict="stays"), dict(id=b, verdict="merged", to=b), dict(id=d, verdict="dropped"))
        self.counts("propose", "--from", file)
        self.fm("fold", "set", d, "stays")
        r = self.fm("fold", "accept", a, b, d, "--json", check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertEqual(set(json.loads(r.stdout)["refused"]), {b, d})
        self.assertEqual(set(proposals.load(self.p)), {b, d})
        self.assertEqual(self.ledger()["rows"][d]["verdict"], "stays")
        self.assertNotEqual(self.fm("fold", "accept", check=False).returncode, 0)


class Rules(Fixture):
    def test_every_unplaced_item_in_order_of_evidence_and_reader_survives(self):
        done = self.update(self.new("Repair lunar orbit solver"), status="done")
        self.cite(done)
        built = self.new("Repair lunar orbit solver again")
        older = self.new("Recover encrypted walrus ledger from unreachable disk", "planned")
        newer = self.new("Recover encrypted walrus ledger from unreachable disk", "planned")
        self.update(self.new("Monsoon weather"), tier="XL")
        best = self.update(self.new("Monsoon weather prediction"), tier="XL")
        joined = self.new("Publish monthly monsoon weather prediction charts")
        loose = self.new("Inspect zebras")
        reader = self.new("Trim the hedges")
        placed = self.update(self.new("Watch sparrows"), parent=best)
        ruled = self.new("Finish courtyard")
        self.fm("fold", "set", ruled, "stays")
        self.counts("propose", "--from", self.source(dict(id=reader, verdict="dropped", model="milestone")))
        before = proposals.load(self.p)[reader]
        drafts = self.counts("propose")["drafts"]
        self.assertEqual(set(drafts), {built, older, newer, joined, loose})
        self.assertEqual(drafts[built]["verdict"], "built")
        self.assertEqual(drafts[built]["evidence"], "plugin/feature.py:2")
        self.assertEqual((drafts[newer]["verdict"], drafts[newer]["to"]), ("merged", older))
        self.assertEqual((drafts[joined]["verdict"], drafts[joined]["to"]), ("joined", best))
        self.assertEqual(drafts[loose]["verdict"], "stays")
        self.assertTrue(all(r["why"] and r["source"] == r["rule"] for r in drafts.values()))
        self.assertEqual(proposals.load(self.p)[reader], before)
        self.assertNotIn(placed, proposals.load(self.p))
        self.assertEqual(self.counts("propose")["drafts"], drafts)
        self.assertEqual(set(self.ledger()["rows"]), {ruled})

    def test_partial_search_said_and_uncited_done_task_does_not_count(self):
        import contextlib
        import io
        from types import SimpleNamespace
        from unittest import mock
        from sampo import steward_dup
        self.update(self.new("Explain rainfall variance"), status="done")
        tid = self.new("Explain rainfall variance simply")

        def partial(opened, **kwargs):
            self.assertEqual(kwargs["max_tasks"], len(opened))
            kwargs["info"].update(timed_out=True, skipped=3)
            return []

        args = SimpleNamespace(words=[], from_file=None)
        with mock.patch.object(proposals.cli, "resolve", return_value=self.p), \
                mock.patch.object(steward_dup, "find", partial), contextlib.redirect_stdout(io.StringIO()) as out:
            proposals.cmd_propose(args)
        self.assertIn("Partial steward_dup", out.getvalue())
        self.assertIn("skipped=3", out.getvalue())
        self.assertEqual(proposals.load(self.p)[tid]["verdict"], "stays")
