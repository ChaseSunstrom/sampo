"""T-7290: a GIANT task written by sampo big plan --from has its Design, milestones (Breakdown) and Integration sections,
exactly as the file gave them, and sampo big check passes them."""
from big_plan_support import BigPlanCase

MILESTONES = ("[m1] Parsing lands\ntier: XL\noutcome: the parser exists and reads every block\ncovers: 1\n\n"
              "[m2] Running lands\ntier: HUGE\noutcome: the runner runs parsed blocks\nafter: m1\ncovers: 2\n")
GIANT_INTEGRATION = "criterion: parse and run work together :: grep -q together lib/runner.py\ncovers: 3\n"
GIANT_SECTIONS = {"Design": "interface: parse(text) -> list of dicts, in lib/parser.py\n",
                  "Breakdown": MILESTONES, "Integration": GIANT_INTEGRATION}


class BigPlanSections(BigPlanCase):
    def test_a_giant_task_gets_design_milestones_and_integration_from_the_file(self):
        tid = self.parent("GIANT")
        self.fm("big", "plan", tid, "--from", self.plan_file(GIANT_SECTIONS))
        b = self.brief(tid)
        for name, text in GIANT_SECTIONS.items():
            self.assertEqual(b.section(name).strip(), text.strip(), name)
        code, data = self.check(tid)
        self.assertEqual((code, data["problems"]), (0, []), data)

    def test_a_plan_file_with_an_empty_section_is_refused_and_writes_nothing(self):
        tid = self.parent("GIANT")
        bad = dict(GIANT_SECTIONS, Integration="")
        r = self.fm("big", "plan", tid, "--from", self.plan_file(bad, name="bad.json"), check=False)
        self.assertNotEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("Integration", r.stdout + r.stderr)
        self.assertEqual(self.brief(tid).section("Design").strip(), "")

    def test_an_adopt_id_that_cannot_be_adopted_is_refused_before_anything_is_written(self):
        tid = self.parent("GIANT")
        closed = self.kid("Already closed", "XL", n=3)
        self.fm("task", "drop", closed, "not needed")
        for bad in (closed, "T-9999", tid):
            with self.subTest(adopt=bad):
                r = self.fm("big", "plan", tid, "--from", self.plan_file(GIANT_SECTIONS, [bad], "bad-adopt.json"),
                            check=False)
                self.assertNotEqual(r.returncode, 0, r.stdout + r.stderr)
                self.assertEqual(self.brief(tid).section("Design").strip(), "")

    def test_an_empty_from_value_is_a_missing_file_not_a_skeleton_write(self):
        tid = self.parent("GIANT")
        r = self.fm("big", "plan", tid, "--from", "", check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertEqual(self.brief(tid).section("Design").strip(), "")

    def test_a_task_below_xl_is_refused_with_the_way_forward(self):
        tid = self.parent("M")
        r = self.fm("big", "plan", tid, "--from", self.plan_file(GIANT_SECTIONS), check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("full plan is for", r.stdout + r.stderr)

    def test_a_section_the_user_wrote_is_never_overwritten_by_a_plan_file(self):
        tid = self.parent("GIANT")
        self.fm("task", "set", tid, "--section", "Design", "--text", "my own design, written by hand\n")
        r = self.fm("big", "plan", tid, "--from", self.plan_file(GIANT_SECTIONS), check=False)
        self.assertNotEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.brief(tid).section("Design").strip(), "my own design, written by hand")
        self.assertEqual(self.brief(tid).section("Breakdown").strip(), "")

    def test_a_section_the_user_wrote_as_comment_lines_only_is_kept_not_overwritten(self):
        # a '#'-only section is the user's own text, not a guide: a plan file must not replace it
        tid = self.parent("GIANT")
        self.fm("task", "set", tid, "--section", "Design", "--text", "# notes kept by hand\n")
        r = self.fm("big", "plan", tid, "--from", self.plan_file(GIANT_SECTIONS), check=False)
        self.assertNotEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.brief(tid).section("Design").strip(), "# notes kept by hand")
        self.assertEqual(self.brief(tid).section("Breakdown").strip(), "")

    def test_an_adopt_the_parent_cannot_take_is_refused_before_the_sections_are_written(self):
        tid = self.parent("GIANT")
        small = self.kid("Too small for a milestone", "S", n=3)
        r = self.fm("big", "plan", tid, "--from", self.plan_file(GIANT_SECTIONS, [small], "small-adopt.json"),
                    check=False)
        self.assertNotEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.brief(tid).section("Design").strip(), "")
        self.assertEqual(self.brief(tid).section("Breakdown").strip(), "")

    def test_a_rerun_of_the_same_plan_file_after_an_adopt_finishes_and_keeps_the_adopt(self):
        # adopt appends its block to Breakdown, so the rerun must read the file's text as a prefix, not as a conflict
        tid = self.parent("GIANT")
        kid = self.kid("Parse the block format", "XL", n=3)
        plan = self.plan_file(GIANT_SECTIONS, [kid], "adopt-plan.json")
        self.fm("big", "plan", tid, "--from", plan)
        r = self.fm("big", "plan", tid, "--from", plan, check=False)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn(kid, self.brief(tid).section("Children"))

    def test_a_skeleton_written_by_plain_big_plan_is_replaced_by_the_file(self):
        # the guides sampo big plan ID writes are comment-only: they are empty, not text the user wrote
        tid = self.parent("GIANT")
        self.fm("big", "plan", tid)
        self.fm("big", "plan", tid, "--from", self.plan_file(GIANT_SECTIONS))
        for name, text in GIANT_SECTIONS.items():
            self.assertEqual(self.brief(tid).section(name).strip(), text.strip(), name)
