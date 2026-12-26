"""T-5161. Only the latest QA result is a verdict, and a missing result never passes."""
import contextlib
import io
import json
from argparse import Namespace
from unittest import mock
from pathlib import Path

from helpers import SampoTestCase
from sampo import core as c, measure, panels


class KitMeasure(SampoTestCase):
    def test_qa_exit_and_counts_only_ledger(self):
        p = c.init_project(self.repo)
        self.assertIn("kit-gaps", measure.MEASURES)
        self.assertIn("kit-gaps", self.fm("measure", "--help").stdout)
        cmd = ("measure", "kit-gaps", "--max", "0", "--json")
        self.assertEqual(1, self.fm(*cmd, check=False).returncode)
        path = Path(self.repo, "spec.json")
        args = Namespace(target=str(path), root=self.repo, action="qa", json=True, live=False,
                         stats=False, out=None, term=False, html=False, width=None, treatment=None, style=None, feed=None)
        path.write_text(json.dumps(panels.kit().sample_spec(names=["tiles"])))
        for fail in (False, True, False):
            if fail:
                out = io.StringIO()
                with mock.patch.dict(panels.kit().KINDS["tiles"], draw=lambda *a: []), contextlib.redirect_stdout(out):
                    with self.assertRaises(SystemExit) as exc:
                        panels.cmd_panels(args)
                self.assertEqual(1, exc.exception.code)
                row = json.loads(out.getvalue())
            else:
                row = self.fm_json("panels", "qa", str(path))
            history = c.ledger_tail(p, 50, ["panel_qa"])
            self.assertEqual({"checks": row["checks"], "faults": row["count"]}, history[-1]["data"])
            res = self.fm(*cmd, check=False)
            self.assertEqual(int(fail), res.returncode, res.stdout)
            self.assertEqual(row["count"], json.loads(res.stdout)["median"])
        c.log_event(p, "panel_qa", data={"faults": False})
        self.assertEqual(1, self.fm(*cmd, check=False).returncode)
