"""T-4194, T-4250: an M or L FIX whose Close fields carry a WHY-NOT-CAUGHT line is not refused for it at the land's accept
or land, and its close takes the line as the brief's 'Why not caught' section (unless the brief's own section is set).
The land's close check (train._close_gaps) reads the brief's Close fields; the close (sampo task finish) reads the
brief's Close fields for the section."""
# map-links: plugin/lib/sampo/train.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/lanes.py
from helpers import ForemanTestCase

from sampo import core as c
from sampo import train

WHY = "no test feeds an empty CSV to the exporter"
CLOSE = "CHANGELOG: Fixes the exporter (T-0001).\nLESSON: a lesson.\nDOCS: none: internal\n"


class Base(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)

    def task(self, tier="M", kind="FIX"):
        self.fm("task", "new", "Fix it", "--type", kind, "--tier", tier, "--ac", "ok :: true",
                "--step", "edit a.py: fix it; check: true")  # T-8920: an M or L step names its file
        for sec in ("Interpretation", "Approach (options → choice → why)"):  # what a planned task holds before it starts
            self.fm("task", "set", "T-0001", "--section", sec, "--text", "Reading 1: a. Reading 2: b. 1) a; fails if: x "
                    "2) use what exists: b; fails if: y 3) do less: c; fails if: z Choice 1 (80%): a")
        if tier == "L":  # an L plan holds its risks and rollback and its approval before it starts
            self.fm("task", "set", "T-0001", "--section", "Risks and rollback", "--text", "none: a test-only change")
            self.fm("task", "set", "T-0001", "approved=true")
        self.fm("focus", "T-0001")

    def brief(self, tid="T-0001"):
        return c.find_brief(self.p, tid)

    def close_fields(self, text, tid="T-0001"):
        self.fm("task", "set", tid, "--section", "Close fields", "--text", text)
        return self.brief(tid)


class WhyNotCaughtCloseFields(Base):
    """T-4194: the land's close-field check accepts the line in Close fields (the gap is not named)."""

    def test_why_not_caught_close_fields_clears_the_land_gap_on_an_m_fix(self):
        self.task()
        b = self.close_fields(CLOSE + f"WHY-NOT-CAUGHT: {WHY}\n")
        for ptier in (None, "normal", "risky"):
            gaps = train._close_gaps(b, ptier)
            self.assertFalse([g for g in gaps if g.startswith("why-not-caught")], (ptier, gaps))

    def test_why_not_caught_close_fields_clears_the_gap_on_an_l_fix(self):
        self.task("L")
        b = self.close_fields(CLOSE + f"WHY-NOT-CAUGHT: {WHY}\n")
        gaps = train._close_gaps(b, "normal")
        self.assertFalse([g for g in gaps if g.startswith("why-not-caught")], gaps)

    def test_why_not_caught_close_fields_without_the_line_is_still_named(self):  # the control
        self.task()
        b = self.close_fields(CLOSE)
        gaps = train._close_gaps(b, "normal")
        self.assertTrue([g for g in gaps if g.startswith("why-not-caught")], gaps)


class WhyNotCaughtSection(Base):
    """T-4250: the close takes the Close fields line as the brief's 'Why not caught' section, so the session need not set it."""

    def test_why_not_caught_section_is_read_from_close_fields_on_an_m_fix(self):
        self.task()
        b = self.close_fields(CLOSE + f"WHY-NOT-CAUGHT: {WHY}\n")
        self.assertEqual(b.section("Why not caught").strip(), "")  # the brief's own section is not set by hand
        self.assertFalse([g for g in train._close_gaps(b, "normal") if g.startswith("why-not-caught")])


class WhyNotCaughtRefusalNamesSection(Base):
    """T-4194: the refusal for a missing why-not-caught names the 'Why not caught' section and the Close fields line,
    so a session reading it can see where the answer goes."""

    def test_why_not_caught_refusal_names_the_section_and_close_fields(self):
        self.task()
        b = self.close_fields(CLOSE)
        gaps = [g for g in train._close_gaps(b, "normal") if g.startswith("why-not-caught")]
        self.assertTrue(gaps, gaps)
        self.assertIn("Why not caught", gaps[0])
        self.assertIn("WHY-NOT-CAUGHT", gaps[0])
