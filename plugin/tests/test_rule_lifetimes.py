"""K05 (recurrence batch 6): a rule line tagged [until T-NNNN] waits for a mechanism; once that task is done the line is
prose that no longer pays, and doctor names it."""
import os
from unittest import mock

from helpers import ForemanTestCase

from sampo import core as c
from sampo import doctor


class RuleLifetimes(ForemanTestCase):
    def test_plugin_project_owns_the_tag_and_archived_tasks_count(self):
        self.fm("init")
        p = c.find_project(self.repo)
        self.fm("capture", "temporary workaround")
        task, = c.load_briefs(p)
        task.meta["status"] = "done"
        c.save_brief(p, task)
        archive = os.path.join(p.dir, "archive")
        os.makedirs(archive, exist_ok=True)
        os.replace(task.path, os.path.join(archive, os.path.basename(task.path)))
        rules = os.path.join(self.tmp, "rules.md")
        with open(rules, "w") as f:
            f.write(f"temporary [until {task.id}]\nunknown [until T-9999]\n")
        with mock.patch.object(c, "rules_path", return_value=rules), \
                mock.patch.object(c, "find_project", return_value=p) as find, \
                mock.patch.object(c, "archived_paths", wraps=c.archived_paths) as paths:
            result = doctor._rule_lifetimes()
        find.assert_called_once_with(doctor.PLUGIN, create=False)
        paths.assert_called_once_with(p)
        self.assertIn(f"{task.id} (done) on line 1", result.detail)
        self.assertNotIn("T-9999", result.detail)

    def test_a_line_whose_task_is_done_is_named_for_review(self):
        text = "- the old habit prose [until T-1001]\n- the kept line [until T-1002]\n- a plain line\n"
        r = doctor.check_rule_lifetimes(text, {"T-1001": "done", "T-1002": "planned"}.get)
        self.assertEqual(r.status, "WARN")
        self.assertIn("T-1001 (done)", r.detail)
        self.assertNotIn("T-1002 (", r.detail, "an open task keeps its line")

    def test_a_dropped_task_also_retires_its_line(self):
        r = doctor.check_rule_lifetimes("- prose [until T-2001]\n", {"T-2001": "dropped"}.get)
        self.assertEqual(r.status, "WARN")

    def test_no_tags_or_open_tasks_pass(self):
        self.assertEqual(doctor.check_rule_lifetimes("- plain\n", {}.get).status, "PASS")
        r = doctor.check_rule_lifetimes("- prose [until T-3001]\n", {"T-3001": "active"}.get)
        self.assertEqual(r.status, "PASS")
        self.assertIn("1 tagged", r.detail)

    def test_a_tag_with_no_task_on_file_is_kept_not_judged_done(self):
        r = doctor.check_rule_lifetimes("- prose [until T-4001]\n", {}.get)
        self.assertEqual(r.status, "PASS", "an unknown task is not a done one")
