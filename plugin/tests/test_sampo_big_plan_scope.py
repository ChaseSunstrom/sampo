"""T-7290: sampo big plan --from FILE calls no measure, concerns or steers command and starts no process: it writes the
three sections, adopts through the same code as sampo big adopt, and runs the same check as sampo big check."""
# map-links: plugin/lib/sampo/big.py plugin/lib/sampo/core.py plugin/lib/sampo/cli.py
# map-links: plugin/lib/sampo/bigview.py
import contextlib
import inspect
import io
import os
import types
from unittest import mock

from big_plan_support import BigPlanCase, SECTIONS

from sampo import big, cli
from sampo import core as c


class BigPlanScope(BigPlanCase):
    def test_adopt_list_reads_archive_once_and_keeps_earlier_siblings(self):
        tid = self.parent("HUGE")
        # A child written before its parent recorded it still reserves its key in the archive.
        old = self.brief(self.kid("Earlier child", n=0))
        old.meta.update(parent=tid, big_key="a1", status="done")
        c.save_brief(self.p, old)
        archive = os.path.join(self.p.dir, "archive")
        os.makedirs(archive, exist_ok=True)
        archived = os.path.join(archive, os.path.basename(old.path))
        os.replace(old.path, archived)
        kids = [self.kid(f"Child {i}", n=i) for i in range(1, 5)]
        last = self.brief(kids[-1])
        last.meta["depends_on"] = [kids[0]]
        c.save_brief(self.p, last)
        args = types.SimpleNamespace(id=tid, source=self.plan_file(SECTIONS, kids), dry_run=False, json=True)
        with mock.patch.object(c, "_read_brief", wraps=c._read_brief) as reads, \
                mock.patch.object(c, "export_mirror", wraps=c.export_mirror) as exports, \
                contextlib.redirect_stdout(io.StringIO()):
            big.task_plan(self.p, args)
        self.assertEqual([self.brief(kid).meta["big_key"] for kid in kids], ["a2", "a3", "a4", "a5"])
        blocks, problems = big.parse_blocks(self.brief(tid).section("Breakdown"))
        self.assertEqual(problems, [])
        self.assertEqual(blocks[-1]["after"], ["a2"])
        self.assertEqual(sum(call.args[0] == archived for call in reads.call_args_list), 1)
        self.assertLessEqual(exports.call_count, 2)  # one for the sections, one for the list

    def test_a_close_after_preflight_keeps_the_earlier_adoption_and_a_retry_finishes(self):
        tid = self.parent()
        first, last = self.kid("First"), self.kid("Last", n=2)
        args = types.SimpleNamespace(id=tid, source=self.plan_file(SECTIONS, [first, last]), dry_run=False, json=True)
        mutate = cli.mutate

        def close_last(*a, **kw):
            result = mutate(*a, **kw)
            b = self.brief(last)
            b.meta["status"] = "done"
            c.save_brief(self.p, b)
            return result

        with mock.patch.object(cli, "mutate", close_last):
            with self.assertRaisesRegex(cli.UsageError, f"{last} is done.*rerun"):
                big.task_plan(self.p, args)
        self.assertEqual(self.brief(first).meta["parent"], tid)
        b = self.brief(last)
        self.assertEqual(b.status, "done")
        self.assertFalse(b.meta.get("parent"))
        b.meta["status"] = "planned"
        c.save_brief(self.p, b)
        # Only the last adoption changes data on retry. It must still refresh the views once.
        with contextlib.redirect_stdout(io.StringIO()), mock.patch.object(c, "render_state", wraps=c.render_state) as render:
            big.task_plan(self.p, args)
        render.assert_called_once()
        self.assertEqual([self.brief(k).meta["big_key"] for k in (first, last)], ["a1", "a2"])
        self.assertEqual(self.brief(tid).section("Children").count(first), 1)

    def test_the_verb_source_names_no_measure_concerns_or_steers_command(self):
        src = inspect.getsource(big.task_plan_from).lower()
        for word in ("measure", "concerns", "steers", "subprocess", "steermeter"):
            self.assertNotIn(word, src, word)

    def test_a_run_starts_no_process_and_touches_no_measure_concerns_or_steers(self):
        tid = self.parent("XL")
        kid = self.kid("Adopt me", "S", n=1)
        path = self.plan_file(SECTIONS, [kid])
        args = types.SimpleNamespace(id=tid, more=[], source=path, dry_run=False, json=True, key=None, after=None,
                                     move=False)
        with mock.patch("subprocess.run", side_effect=AssertionError("big plan started a process")):
            with contextlib.redirect_stdout(io.StringIO()):
                big.task_plan(self.p, args)
        self.assertEqual(self.brief(kid).meta.get("parent"), tid)
        self.assertEqual(self.brief(tid).section("Integration").strip(), SECTIONS["Integration"].strip())
