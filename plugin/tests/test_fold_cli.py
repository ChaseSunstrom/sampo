"""T-5252. Fold commands and shared bulk verdict validation."""
# map-links: plugin/lib/sampo/cli.py plugin/lib/sampo/foldpage.py
import contextlib
import io
from pathlib import Path
import sys
from types import SimpleNamespace
from unittest import mock

from test_fold_page import FoldBase
from sampo import core as c, foldpage as fold


class FoldCli(FoldBase):
    def test_many_rows_one_write_and_individual_refusals(self):
        a, b, bad = [self.new(f"Project item {n}") for n in range(3)]
        with mock.patch.object(c, "write_atomic", wraps=c.write_atomic) as save:
            good, refused = fold.set_verdicts(self.p, {a: {"verdict": "stays"}, b: {"verdict": "merged", "to": a},
                                                      bad: {"verdict": "built"}, "T-9999": {"verdict": "stays"}})
        save.assert_called_once()
        self.assertEqual(self.ledger()["rows"], good)
        self.assertEqual(set(good), {a, b})
        self.assertEqual(set(refused), {bad, "T-9999"})
        self.assertIn("evidence", refused[bad])

    def test_placed_not_standalone(self):
        big, child = self.new("The entire project", "planned"), self.new("One project piece")
        for tid, meta in ((big, {"tier": "XL"}), (child, {"parent": big})):
            b = c.find_brief(self.p, tid)
            b.meta.update(meta)
            c.save_brief(self.p, b)
        self.fm("fold", "set", child, "stays")
        d = self.counts("page")
        self.assertEqual((d["standalone"], d["verdicts"]["unfolded"], d["verdicts"]["placed"]), (0, 0, 2))
        self.assertEqual({x["verdict"] for x in d["tasks"]}, {"placed"})
        self.assertIn("placed", self.fm("fold", "page").stdout)

    def test_sample_and_mark_through_cli(self):
        ids = [self.new(f"Project feature {n}") for n in range(4)]
        fold.set_verdicts(self.p, {i: dict(verdict="built", evidence="plugin/example:4") for i in ids})
        d = self.counts("check", "--n", "3", "--seed", "1")
        self.assertEqual((d["seed"], len(d["sample"])), (1, 3))
        result = self.fm("fold", "check", "--mark", ids[0], "ok", check=False)
        self.assertNotEqual(result.returncode, 0)
        self.assertIsNone(self.ledger()["rows"][ids[0]]["checked"])
        evidence = Path(self.repo) / "plugin/example"
        evidence.parent.mkdir(exist_ok=True)
        evidence.write_text("one\ntwo\nthree\nfour\n")
        self.assertEqual(self.counts("check", "--mark", ids[0], "ok")["checked"], "ok")
        self.assertEqual(self.counts("check", "--mark", ids[1], "refuted", "--why", "incomplete")["verdict"], "stays")

    def test_lazy_actions_when_absent(self):
        for action, module in (("propose", "foldpropose"), ("accept", "foldpropose"), ("apply", "foldapply")):
            with mock.patch.dict(sys.modules, {"sampo." + module: None}), contextlib.redirect_stdout(io.StringIO()) as out:
                self.assertEqual(fold.cmd_fold(SimpleNamespace(action=action)), 1)
            self.assertIn("not built yet", out.getvalue())
