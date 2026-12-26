"""T-7034: the lead works a task on the main checkout only with a stated reason. `sampo focus ID --lead-why "<reason>"`
records a lead_direct ledger event and a 'lead-direct:' task-log line on the first main-checkout focus (any tier); without
a reason it is recorded as "unstated" and the focus says a builder takes the task. A focus inside a lane is a builder's own
and prints no such line. The reason is one redacted line, capped at 200 characters (review)."""
import os
import subprocess

from helpers import ForemanTestCase

from sampo import core as c

NUDGE = "A builder takes it"


def git(cwd, *a):
    return subprocess.run(["git", "-C", cwd, "-c", "user.email=t@t", "-c", "user.name=t", "-c", "commit.gpgsign=false",
                           *a], capture_output=True, text=True, check=True).stdout.strip()


class LeadDirect(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.fm("task", "new", "Fix the login", "--type", "FIX", "--tier", "S", "--ac", "works :: true", "--step", "do it")
        self.p = c.find_project(self.repo)

    def lead_events(self):
        return c.ledger_events(self.p, ("lead_direct",))

    def lane(self, name="lane1"):
        path = os.path.join(self.tmp, name)
        git(self.repo, "worktree", "add", "-q", "-b", name, path)
        return os.path.realpath(path)

    def test_a_main_checkout_focus_with_a_reason_records_a_lead_direct_event(self):
        r = self.fm("focus", "T-0001", "--lead-why", "the runner is stuck and a builder would wait an hour")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        ev = self.lead_events()
        self.assertEqual(len(ev), 1, ev)
        self.assertEqual(ev[0]["task"], "T-0001")
        self.assertIn("the runner is stuck", ev[0]["data"]["why"])
        self.assertIn("lead-direct: the runner is stuck", c.find_brief(self.p, "T-0001").section("Log"))
        self.assertNotIn(NUDGE, r.stdout + r.stderr)

    def test_a_main_checkout_focus_without_a_reason_still_succeeds_names_the_builder_and_is_recorded(self):
        r = self.fm("focus", "T-0001")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn(NUDGE, r.stdout + r.stderr)
        self.assertIn("sampo lane brief T-0001", r.stdout + r.stderr)
        ev = self.lead_events()  # review: an unstated direct take is recorded, not silent
        self.assertEqual([e["data"]["why"] for e in ev], ["unstated"])
        self.assertIn("lead-direct: unstated", c.find_brief(self.p, "T-0001").section("Log"))

    def test_a_repeat_focus_with_a_reason_records_nothing_new(self):
        self.fm("focus", "T-0001", "--lead-why", "the runner is stuck")
        self.fm("focus", "T-0001", "--lead-why", "the runner is still stuck")
        self.assertEqual(len(self.lead_events()), 1)

    def test_a_later_different_reason_is_said_to_be_ignored(self):
        # review: the second reason is not dropped silently; the first recorded reason stays
        self.fm("focus", "T-0001", "--lead-why", "the runner is stuck")
        r = self.fm("focus", "T-0001", "--lead-why", "the runner is still stuck")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("--lead-why ignored", r.stdout + r.stderr)
        self.assertEqual([e["data"]["why"] for e in self.lead_events()], ["the runner is stuck"])

    def test_a_reason_with_a_newline_cannot_inject_a_frontmatter_line(self):
        # review: one line only, so the brief's frontmatter cannot gain a key from the reason text
        r = self.fm("focus", "T-0001", "--lead-why", "stuck\nstatus: verified")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        brief = c.find_brief(self.p, "T-0001")
        self.assertEqual(brief.status, "active")
        with open(brief.path, encoding="utf-8") as f:
            self.assertNotIn("\nstatus: verified\n", f.read())

    def test_a_secret_in_the_reason_is_not_stored_in_the_brief(self):
        # review: the reason is redacted in the brief's frontmatter as it is in the Log and the ledger
        token = "ghp_" + "A" * 36
        self.fm("focus", "T-0001", "--lead-why", f"use token {token} to push")
        with open(c.find_brief(self.p, "T-0001").path, encoding="utf-8") as f:
            text = f.read()
        self.assertNotIn(token, text)
        self.assertNotIn(token, str(self.lead_events()))

    def test_a_lead_focus_while_a_builder_lane_holds_the_task_is_refused_and_records_nothing(self):
        # review: a task a builder's lane holds is refused on main (the held-elsewhere guard), so no direct take slips in
        # under a reason; the lead releases the lane first. The refusal is the existing guard, not this change.
        self.fm("focus", "T-0001", cwd=self.lane())
        r = self.fm("focus", "T-0001", "--lead-why", "the builder's lane is dead", check=False)
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("held by lane", r.stdout + r.stderr)
        self.assertEqual(self.lead_events(), [])
        self.assertNotIn("lead-direct:", c.find_brief(self.p, "T-0001").section("Log"))

    def test_the_rule_names_the_lead_why_flag_and_the_ledger_event(self):
        # the check for plugin/rules/sampo.md's lead clause: the rule the lead reads must name the flag and the event
        rule = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "rules", "sampo.md")
        with open(rule, encoding="utf-8") as f:
            text = f.read()
        self.assertIn("sampo focus ID --lead-why", text)
        self.assertIn("lead_direct", text)

    def test_a_focus_inside_a_lane_prints_no_builder_line(self):
        lane = self.lane()
        r = self.fm("focus", "T-0001", cwd=lane)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertNotIn(NUDGE, r.stdout + r.stderr)
        self.assertEqual(self.lead_events(), [])
