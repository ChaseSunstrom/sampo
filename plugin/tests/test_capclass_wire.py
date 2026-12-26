"""T-6458. Classify the filed request once, within the original capture budget."""
# map-links: plugin/lib/sampo/cli.py, plugin/lib/sampo/capclass.py
import contextlib
import io
import json
from pathlib import Path
from unittest import mock

from helpers import SampoTestCase, recorded_exam
from sampo import capclass, cli, core as c, models
from test_capclass import Stub


class CaptureClassification(SampoTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)

    def rows(self):
        return [row for row in map(json.loads, Path(self.p.dir, models.SHADOW).read_text().splitlines())
                if row["use"] in ("intake-type", "intake-tier")]

    def test_attachment_read_does_not_restart_the_model_deadline(self):
        path = Path(self.tmp, "request.txt")
        path.write_text("Update chart labels\n")
        original = cli._attachment
        clock = mock.Mock(wraps=cli.time)
        clock.monotonic.return_value = 200

        def read(p, src):
            clock.monotonic.return_value += capclass.TIMEOUT + 1
            return original(p, src)

        recorded_exam(self.p, "s21-013")
        models._set_state(self.p, "live", "intake-type", "exam s21-013")
        answer = Stub({"intake-type": ("FIX", .95)})
        with mock.patch.object(cli, "time", clock), mock.patch.object(cli, "_attachment", read), \
                mock.patch.object(cli, "_score_new"), mock.patch.object(models, "decide", answer), \
                mock.patch.object(models, "own_backends", return_value=[dict(local=True, own=True, name="local-a")]), \
                contextlib.redirect_stdout(io.StringIO()) as buf:
            self.assertEqual(cli.main(["-p", self.p.slug, "capture", "--from-file", str(path), "--json"]), 0)
        result = json.loads(buf.getvalue())
        self.assertEqual(answer.calls, [])
        self.assertEqual(result["placed"]["type"]["choice"], "FEATURE")
        self.assertIn("no time", result["placed"]["type"]["reason"])
        self.assertCountEqual([(r["use"], r["task"]) for r in self.rows()],
                              [(use, result["id"]) for use in ("intake-type", "intake-tier")])

    def test_repeat_join_and_refusal_leave_only_the_original_intake_labels(self):
        title = "FIX: Restore the collapsed timeline labels"
        first = self.fm_json("capture", title, "--tier", "M")
        join = self.fm_json("capture", title, "--tier", "S")
        self.assertEqual(join["task"], first["id"])
        refused = self.fm("capture", title, "--tier", "M", "--json", check=False)
        self.assertEqual(json.loads(refused.stdout)["of"], first["id"])
        self.assertCountEqual([(r["task"], r["path"]) for r in self.rows()],
                              [(first["id"], "FIX"), (first["id"], "M")])
