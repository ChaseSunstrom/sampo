"""T-5121 (slice of T-4315, the steward): steward_labels.rows(p, use) gives the training rows each steward head learns
from, labelled by what happened. On a planted project: intake-type is the type as closed (the tag cut from the words),
intake-tier is the size that shipped (task_done's changed count through jeffexport.tier_of, then the scope count, then
the tier it was filed at), lead-triage is real for a done finder task and noise for a dropped or reverted one,
audit-LENS is hit when the result reads as a find or fix by cost.yields' rule, dedupe is same for a task dropped as a
duplicate or done in its host; every row carries its time. A project with no closed work gives no rows."""
import json
import os
import subprocess
import sys
import types
import unittest
from unittest import mock

from helpers import SampoTestCase

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "lib"))
from sampo import core as c  # noqa: E402
from sampo import cost  # noqa: E402
from sampo import steward_labels as sl  # noqa: E402


class Labels(SampoTestCase):
    def setUp(self):
        super().setUp()
        self.p = c._project(c.slug_for(self.repo), self.repo)
        os.makedirs(os.path.join(self.p.dir, "tasks"), exist_ok=True)

    def brief(self, tid, title, request, typ="FEATURE", tier="M", status="planned", scope=None, finder=None):
        b = c.Brief.new(tid, title, typ, tier, status=status)
        b.set_section("Raw request", "".join(f"> {ln}\n" for ln in request.splitlines()))
        if scope:
            b.meta["scope"] = list(scope)
        if finder:
            b.meta["finder"] = finder
        with open(os.path.join(self.p.dir, "tasks", f"{tid}.md"), "w") as f:
            f.write(b.render())
        return tid

    def event(self, kind, task, ts, **data):
        rec = {"ts": ts, "event": kind, "task": task, "data": data, "project": self.p.slug, "session_id": "t"}
        with open(os.path.join(self.p.dir, "ledger.jsonl"), "a", encoding="utf-8") as f:
            f.write(json.dumps(rec) + "\n")

    def rows(self, use, **kw):
        return sl.rows(self.p, use, **kw)

    def label(self, use, needle):
        """The labels of the use's rows whose text carries needle."""
        return [label for text, label, _, _ in self.rows(use) if needle in text]

    def plant(self):
        """Four closed tasks with different sizes and tags, one finder lead, one audit, two duplicates."""
        self.brief("T-0101", "Toggle theme", "FEATURE: add a dark theme toggle to the header", typ="FEATURE", tier="S",
                   status="done")
        self.event("task_done", "T-0101", "2026-11-01T10:00:00Z", type="FIX", tier="S", changed=1, planned=3)
        self.brief("T-0102", "Cache layer", "FEATURE: wire the cache layer through every loader", tier="S",
                   status="done")
        self.event("task_done", "T-0102", "2026-11-02T10:00:00Z", type="FEATURE", tier="L", changed=9, planned=2)
        self.brief("T-0103", "Tidy parser", "CLEAN: tidy the imports in the parser", typ="CLEAN", tier="S",
                   status="done", scope=["a.py", "b.py", "c.py"])
        self.event("task_done_in", "T-0103", "2026-11-03T10:00:00Z", host="T-0102", reason="")
        self.brief("T-0104", "Stray tier", "PERF: the cache hit rate is poor on cold start", tier="L", status="done")
        self.brief("T-0105", "Parser comma", "FIX: the parser drops a trailing comma", typ="FIX", tier="S",
                   status="done", finder="bugs")
        self.event("task_done", "T-0105", "2026-11-04T10:00:00Z", type="FIX", tier="S", changed=1, planned=1)
        self.brief("T-0106", "Stale lead", "FIX: the lock file never shrinks", typ="FIX", tier="S",
                   status="dropped", finder="bugs")
        self.event("task_drop", "T-0106", "2026-11-05T10:00:00Z", reason="not a bug")
        self.brief("T-0107", "Reverted lead", "FIX: the stash is never popped", typ="FIX", tier="S",
                   status="done", finder="style")
        self.event("task_done", "T-0107", "2026-11-06T10:00:00Z", type="FIX", tier="S", changed=1, planned=1)
        self.event("audit", "T-0102", "2026-11-07T10:00:00Z", lens="edge", how="inputs",
                   result="found 2 gaps in the loader")
        self.event("audit", "T-0102", "2026-11-08T10:00:00Z", lens="edge", how="inputs",
                   result="no issues found")
        self.event("audit", "T-0101", "2026-11-09T10:00:00Z", lens="adversary", how="inputs",
                   result="1 false positive, nothing else")
        self.brief("T-0108", "Shadowed copy", "FEATURE: show the usage legend once", status="dropped")
        self.event("task_drop", "T-0108", "2026-11-10T10:00:00Z", reason="duplicate of T-0101")
        self.event("task_drop", "T-0109", "2026-11-10T11:00:00Z", reason="not needed")
        self.brief("T-0109", "Unneeded", "FEATURE: a thing nobody needs", status="dropped")

    def test_intake_type_is_the_type_as_closed_with_the_tag_cut(self):
        self.plant()
        got = {(text, label) for text, label, _, _ in self.rows("intake-type")}
        self.assertIn(("add a dark theme toggle to the header", "FIX"), got)  # filed FEATURE, closed FIX
        self.assertIn(("wire the cache layer through every loader", "FEATURE"), got)
        self.assertIn(("tidy the imports in the parser", "CLEAN"), got)  # done in a host: type from the brief
        self.assertFalse(any(text.startswith("FEATURE:") for text, _, _, _ in self.rows("intake-type")))

    def test_intake_tier_is_the_size_that_shipped_not_the_tag(self):
        self.plant()
        got = {text: label for text, label, _, _ in self.rows("intake-tier")}
        self.assertEqual(got["add a dark theme toggle to the header"], "S")  # changed 1, filed S
        self.assertEqual(got["wire the cache layer through every loader"], "L")  # changed 9: L, not the tag's S
        self.assertEqual(got["tidy the imports in the parser"], "M")  # no close row: the 3-file scope count
        self.assertEqual(got["the cache hit rate is poor on cold start"], "L")  # no close row, no scope: the tag last

    def test_tier_falls_back_to_planned_then_scope_then_tag(self):
        self.brief("T-0201", "No change", "FIX: a doc typo", typ="FIX", tier="S", status="done", scope=["a", "b"])
        self.event("task_done", "T-0201", "2026-11-01T10:00:00Z", type="FIX", tier="S", changed=0, planned=5)
        self.assertEqual({label for _, label, _, _ in self.rows("intake-tier")}, {"M"})  # changed 0 -> planned 5 -> M

    def test_only_whole_file_counts_can_override_the_next_size_source(self):
        for i, count in enumerate(("9", True, 1.7)):
            tid = f"T-0{205 + i}"
            self.brief(tid, "Bad count", f"FIX: file count {i}", tier="L", status="done")
            self.event("task_done", tid, "2026-11-01T10:00:00Z", changed=count, planned=3)
        self.brief("T-0208", "Bad plan", "FIX: planned files", tier="S", status="done", scope=["a", "b", "c"])
        self.event("task_done", "T-0208", "2026-11-01T11:00:00Z", changed=False, planned="12")
        self.assertEqual([label for _, label, _, _ in self.rows("intake-tier")], ["M"] * 4)

    def test_a_hand_edited_infinite_size_is_no_size_and_does_not_crash(self):
        # the reviewer's MEDIUM: int(inf) raises OverflowError, which _int did not catch
        self.brief("T-0202", "Inf", "FIX: a doc typo", typ="FIX", tier="S", status="done", scope=["a"])
        self.event("task_done", "T-0202", "2026-11-01T10:00:00Z", type="FIX", tier="S", changed=float("inf"), planned=5)
        self.assertEqual({label for _, label, _, _ in self.rows("intake-tier")}, {"M"})  # inf reads as 0 -> planned 5 -> M
        self.event("task_done", "T-0203", "2026-11-01T11:00:00Z", type="FIX", tier="S", changed=float("-inf"))
        self.rows("intake-tier")  # -inf reads as no size, no raise

    def test_lead_triage_is_real_for_done_and_noise_for_dropped_or_reverted(self):
        self.plant()
        self.assertEqual(self.label("lead-triage", "trailing comma"), ["real"])
        self.assertEqual(self.label("lead-triage", "lock file"), ["noise"])  # dropped
        self.assertEqual(self.label("lead-triage", "stash is never popped"), ["real"])  # done, no revert
        self.assertEqual(self.label("lead-triage", "usage legend"), [])  # a non-finder task is no lead
        with mock.patch("sampo.outcomes.outcomes", return_value={"T-0107": {"fate": "reverted"}}):
            self.assertEqual(self.label("lead-triage", "stash is never popped"), ["noise"])  # reverted: noise

    def test_lead_triage_is_no_row_for_a_done_lead_when_git_cannot_say_what_was_reverted(self):
        self.plant()
        real_run = subprocess.run

        def no_git(args, *a, **kw):  # no git on PATH: the revert scan cannot run at all
            if "log" in args:
                raise FileNotFoundError("git")
            return real_run(args, *a, **kw)

        with mock.patch("sampo.outcomes.subprocess.run", side_effect=no_git):
            self.assertEqual(self.label("lead-triage", "trailing comma"), [])  # its fate is unknown, not real
            self.assertEqual(self.label("lead-triage", "stash is never popped"), [])
            self.assertEqual(self.label("lead-triage", "lock file"), ["noise"])  # dropped needs no revert scan

    def test_lead_triage_is_no_row_for_a_done_lead_when_the_revert_scan_fails(self):
        # the reviewer's MEDIUM: a git log that fails (here: rc 128) read as "nothing reverted", so the lead was real
        self.plant()
        real_run = subprocess.run

        def failing_log(args, *a, **kw):
            if "log" in args:
                return subprocess.CompletedProcess(args, 128, "", "fatal: not a git repository")
            return real_run(args, *a, **kw)

        with mock.patch("sampo.outcomes.subprocess.run", side_effect=failing_log):
            self.assertEqual(self.label("lead-triage", "trailing comma"), [])  # its fate is unknown, not real
            self.assertEqual(self.label("lead-triage", "stash is never popped"), [])
            self.assertEqual(self.label("lead-triage", "lock file"), ["noise"])  # dropped needs no revert scan

    def test_lead_triage_is_real_for_a_done_lead_outside_any_git_repo(self):
        # the reviewer's MEDIUM: no repo means no commit to revert, so the done lead's fate is known: real, not no row
        self.plant()
        with mock.patch.object(sl, "_in_repo", return_value=False), \
                mock.patch("sampo.outcomes.subprocess.run", side_effect=FileNotFoundError("git")):
            self.assertEqual(self.label("lead-triage", "trailing comma"), ["real"])
            self.assertEqual(self.label("lead-triage", "stash is never popped"), ["real"])

    def test_a_hand_edited_row_with_a_non_dict_data_or_list_host_does_not_crash(self):
        # the reviewer's MEDIUMs: data as a string and a list host made every use raise (AttributeError, TypeError)
        self.brief("T-0120", "Odd", "FEATURE: an odd row", status="done")
        self.brief("T-0121", "Host", "FEATURE: the host of an odd row", status="done")
        for kind, task, ts, data in (("task_done", "T-0120", "2026-11-14T10:00:00Z", "a string, not a dict"),
                                      ("task_done", "T-0121", "2026-11-14T11:00:00Z",
                                       {"type": "FEATURE", "tier": "S", "changed": 1}),
                                      ("task_done_in", "T-0120", "2026-11-14T12:00:00Z", {"host": ["T-0121"]})):
            with open(os.path.join(self.p.dir, "ledger.jsonl"), "a", encoding="utf-8") as f:
                f.write(json.dumps({"ts": ts, "event": kind, "task": task, "data": data}) + "\n")
        for use in sl.USES:
            self.rows(use)  # no AttributeError, no TypeError
        self.assertEqual(self.label("dedupe", "an odd row"), ["same"])  # its host is no id: its own text alone

    def test_audit_lens_is_hit_when_the_result_reads_as_a_find(self):
        self.plant()
        got = self.rows("audit-LENS")
        labels = sorted(label for _, label, _, _ in got)
        self.assertEqual(labels, ["hit", "miss", "miss"])
        self.assertTrue(all(text.startswith(("edge: ", "adversary: ")) for text, _, _, _ in got))
        self.assertEqual([label for _, label, _, _ in self.rows("audit-LENS", lens="adversary")], ["miss"])

    def test_audits_without_briefs_are_counted_by_lens_without_disclosing_text(self):
        for i, lens in enumerate(("edge", "edge", "intent")):
            self.event("audit", f"T-06{i:02d}", "2026-11-11T10:00:00Z", lens=lens, result="private fixture")
        skipped = {}
        self.assertEqual(self.rows("audit-LENS", lens="edge", skipped=skipped), [])
        self.assertEqual(skipped, {"audit-LENS": 2})
        result = self.fm("steward", "labels", "--use", "audit-LENS", "--lens", "intent", "--json")
        self.assertEqual(json.loads(result.stdout), {"uses": {"audit-LENS": {}}, "skipped": {"audit-LENS": 1}})
        report = self.fm("steward", "labels", "--use", "audit-LENS")
        self.assertIn("Skipped 3 audit", report.stdout)
        self.assertNotIn("private fixture", report.stdout)

    def test_audit_lens_agrees_with_cost_yields(self):
        self.plant()
        lenses, _ = cost.yields(self.p, "")
        for lens in ("edge", "adversary"):
            hits = sum(label == "hit" for _, label, _, _ in self.rows("audit-LENS", lens=lens))
            self.assertEqual(hits, lenses[lens]["hit"], lens)

    def test_dedupe_is_same_for_a_duplicate_drop_or_a_done_in_host(self):
        self.plant()
        got = self.rows("dedupe")
        self.assertEqual(sorted(label for _, label, _, _ in got), ["same", "same"])
        texts = [text for text, _, _, _ in got]
        self.assertTrue(any("show the usage legend once" in t and "||" in t and "add a dark theme" in t for t in texts))
        self.assertTrue(any("tidy the imports" in t and "||" in t for t in texts))  # done in T-0102
        self.assertFalse(any("a thing nobody needs" in t for t in texts))  # dropped, not as a duplicate

    def test_duplicate_names_its_target_after_a_review_ticket(self):
        self.brief("T-0001", "Review", "Reorder the queue")
        self.brief("T-0002", "Match", "Fix the missing receipt")
        for n, phrase in enumerate(("dup of", "duplicate of", "same as", "Duplicate:"), 3):
            tid = f"T-{n:04}"
            self.brief(tid, "Repeat", "Missing receipt", status="dropped")
            self.event("task_drop", tid, "2026-11-12T10:00:00Z",
                       reason=f"re-rank (T-0001, review): {phrase} T-0002 (open)")
        rows = self.rows("dedupe")
        self.assertEqual(len(rows), 4)
        for text, label, _, _ in rows:
            self.assertEqual(label, "same")
            self.assertIn("Fix the missing receipt", text)
            self.assertNotIn("Reorder the queue", text)

    def test_do_not_guess_a_pair_from_conflicting_or_invalid_targets(self):
        self.brief("T-0001", "Review", "Reorder the queue")
        self.brief("T-0002", "Match", "Fix the missing receipt")
        for n, reason in enumerate(("duplicate of T-0001 or duplicate of T-0002",
                                    "duplicate of T-0004 per T-0001",
                                    {"reason": "duplicate of T-0001"}), 3):
            tid = f"T-{n:04}"
            self.brief(tid, "Repeat", "Missing receipt", status="dropped")
            self.event("task_drop", tid, "2026-11-12T10:00:00Z", reason=reason)
        self.assertEqual(self.rows("dedupe"), [])

    def test_an_unavailable_target_never_substitutes_the_review_ticket(self):
        self.brief("T-0001", "Review", "Reorder the queue")
        self.brief("T-0002", "Repeat", "Missing receipt", status="dropped")
        self.event("task_drop", "T-0002", "2026-11-12T10:00:00Z", reason="T-0001: dup of T-9999")
        [(text, _, _, _)] = self.rows("dedupe")
        self.assertNotIn("||", text)
        self.assertIn("Missing receipt", text)

    def test_batch_members_and_denied_folds_are_not_training_duplicates(self):
        reasons = ("batch", "anticipation gap consumed", "not folded, kept separate",
                   "wasn’t covered by the host", "not a duplicate of T-0101",
                   "folded into the host with no changes left", "duplicate of T-0101")
        for i, reason in enumerate(reasons):
            tid = f"T-0{325 + i}"
            self.brief(tid, "Fold", f"FEATURE: item {i}", status="done")
            self.event("task_done_in", tid, "2026-11-12T10:00:00Z", host="T-0101", reason=reason)
            self.assertEqual(self.label("dedupe", f"item {i}"), ["same"] if i >= 5 else [], reason)

    def test_fold_reasons_distinguish_emphasis_from_a_denial(self):
        self.brief("T-0101", "Host", "Fold destination", status="done")
        cases = (("no doubt covered by T-0101", True),
                 ("NO QUESTION folded into T-0101", True),
                 ("not really a fold", False),
                 ("not actually the fold", False),
                 ("not a real fold", False),
                 ("no doubt not covered by T-0101", False),
                 ("wasn’t really a fold", False),
                 ("not folded at first, later covered by T-0101", True))
        for n, (reason, _) in enumerate(cases):
            tid = self.brief(f"T-04{n:02d}", "Member", f"fold example {n}", status="done")
            self.event("task_done_in", tid, "2026-11-12T10:00:00Z", host="T-0101", reason=reason)
        rows = self.rows("dedupe")
        for n, (reason, positive) in enumerate(cases):
            with self.subTest(reason=reason):
                labels = [label for text, label, _, _ in rows if f"fold example {n}" in text]
                self.assertEqual(labels, ["same"] if positive else [])

    def test_same_as_needs_a_task_target_but_explicit_duplicates_can_stand_alone(self):
        self.brief("T-0101", "Host", "Matching request", status="done")
        cases = (("same as last sprint", False),
                 ("review T-0101: same as last sprint", False),
                 ("same as T-0101", True),
                 ("same as T-0999", True),
                 ("not the same as T-0101", False),
                 ("no doubt a duplicate of T-0101", True),
                 ("no question this is not a duplicate", False),
                 ("duplicate", True))
        for n, (reason, _) in enumerate(cases):
            tid = self.brief(f"T-05{n:02d}", "Copy", f"drop example {n}", status="dropped")
            self.event("task_drop", tid, "2026-11-12T10:00:00Z", reason=reason)
        rows = self.rows("dedupe")
        for n, (reason, positive) in enumerate(cases):
            with self.subTest(reason=reason):
                labels = [label for text, label, _, _ in rows if f"drop example {n}" in text]
                self.assertEqual(labels, ["same"] if positive else [])

    def test_missing_audit_briefs_do_not_annotate_the_dedupe_report(self):
        self.event("audit", "T-0601", "2026-11-11T10:00:00Z", lens="edge", result="missing brief")
        report = self.fm("steward", "labels", "--use", "dedupe")
        self.assertIn("dedupe", report.stdout)
        self.assertNotIn("without a readable task brief", report.stdout)

    def test_every_row_carries_its_time_and_the_project(self):
        self.plant()
        for use in sl.USES:
            for text, label, at, project in self.rows(use):
                self.assertTrue(at and at[:2] == "20", (use, at))
                self.assertEqual(project, self.p.slug)
                self.assertTrue(text and label)

    def test_rows_are_oldest_first(self):
        self.plant()
        ats = [at for _, _, at, _ in self.rows("audit-LENS")]
        self.assertEqual(ats, sorted(ats))

    def test_a_project_with_no_closed_work_gives_no_rows(self):
        for use in sl.USES:
            self.assertEqual(self.rows(use), [], use)
        self.assertEqual(sl.run(self.p, types.SimpleNamespace(use=None)),
                         {u: {} for u in sl.USES})

    def test_run_counts_each_use_per_label(self):
        self.plant()
        counts = sl.run(self.p, types.SimpleNamespace(use="intake-tier"))
        # 0101, 0105, 0107 ship one file (S); 0102 nine (L); 0104 has no size and its tag is L; 0103 is done in a host
        # with a 3-file scope (M); the two dropped tasks never closed, so they are no close row here
        self.assertEqual(counts, {"intake-tier": {"L": 2, "M": 1, "S": 3}})
        self.assertEqual(sl.run(self.p, types.SimpleNamespace(use=None)).keys(), set(sl.USES))

    def test_labels_cli_reports_only_counts_for_the_requested_use(self):
        self.plant()
        result = self.fm("steward", "labels", "--use", "intake-tier", "--json")
        self.assertEqual(json.loads(result.stdout), {"uses": {"intake-tier": {"L": 2, "M": 1, "S": 3}}})

    def test_all_uses_share_one_snapshot_of_briefs_and_ledger(self):
        from unittest import mock
        self.plant()
        expected = {u: sl.run(self.p, types.SimpleNamespace(use=u))[u] for u in sl.USES}
        with mock.patch.object(sl, "_context", wraps=sl._context) as snapshot:
            self.assertEqual(sl.run(self.p), expected)
        self.assertEqual(snapshot.call_count, 1)

    def test_unknown_use_is_refused(self):
        with self.assertRaises(ValueError):
            self.rows("not-a-use")
        from sampo.cli import UsageError
        with self.assertRaises(UsageError):
            sl.run(self.p, types.SimpleNamespace(use="bogus"))

    def test_a_not_a_duplicate_reason_is_no_dedupe_row(self):
        self.plant()
        self.brief("T-0110", "Kept lock", "FIX: keep the lock file", typ="FIX", status="dropped")
        self.event("task_drop", "T-0110", "2026-11-12T10:00:00Z", reason="not a duplicate of T-0101: needed")
        self.assertEqual(sorted(label for _, label, _, _ in self.rows("dedupe")), ["same", "same"])

    def test_a_denied_duplicate_reason_is_no_dedupe_row(self):
        # the reviewer's MEDIUM: "isn't a duplicate" and "never a duplicate" deny one, so they are no dedupe row
        for n, reason in enumerate(["isn't a duplicate: out of scope", "never a duplicate of anything",
                                    "is no duplicate, it was needed"]):
            self.brief(f"T-013{n}", f"Denied {n}", f"FIX: a denied copy {n}", status="dropped")
            self.event("task_drop", f"T-013{n}", "2026-11-12T10:00:00Z", reason=reason)
        self.assertEqual(self.rows("dedupe"), [])

    def test_a_contracted_or_curly_denial_is_no_dedupe_row(self):
        # the review's MEDIUM: wasn't / can't / don't / won't and a curly apostrophe deny a duplicate too
        for n, reason in enumerate(["wasn't a duplicate of T-0101: needed", "can't be a duplicate", "don't call it a dup",
                                    "it won’t be a duplicate", "cannot be a duplicate of T-0101"]):
            self.brief(f"T-014{n}", f"Contracted {n}", f"FIX: a contracted denial {n}", status="dropped")
            self.event("task_drop", f"T-014{n}", "2026-11-12T10:00:00Z", reason=reason)
        self.assertEqual(self.rows("dedupe"), [])

    def test_a_not_the_same_as_reason_is_no_dedupe_row(self):
        # the reviewer's MEDIUM: "not the same as T-0101" denies a duplicate, as "not a duplicate of" does
        self.brief("T-0115", "Not the same", "FIX: a denied twin", status="dropped")
        self.event("task_drop", "T-0115", "2026-11-12T10:00:00Z", reason="not the same as T-0101: a different bug")
        self.assertEqual(self.label("dedupe", "a denied twin"), [])

    def test_a_done_task_with_an_old_duplicate_drop_is_no_dedupe_row(self):
        self.brief("T-0111", "Reopened", "FEATURE: reopen the legend", status="done")
        self.event("task_drop", "T-0111", "2026-11-11T10:00:00Z", reason="duplicate of T-0101")
        self.assertEqual(self.rows("dedupe"), [])  # dropped, then reopened and done: not a duplicate any more

    def test_a_repeated_duplicate_drop_is_one_row(self):
        self.brief("T-0112", "Twice", "FEATURE: a repeated copy", status="dropped")
        self.event("task_drop", "T-0112", "2026-11-11T10:00:00Z", reason="duplicate of T-0101")
        self.event("task_drop", "T-0112", "2026-11-12T10:00:00Z", reason="duplicate of T-0101")
        self.assertEqual(len(self.label("dedupe", "a repeated copy")), 1)

    def test_a_filed_tier_beyond_l_is_labelled_l_never_xl(self):
        self.brief("T-0113", "Giant", "FEATURE: a giant change", tier="XL", status="done")
        self.event("task_done", "T-0113", "2026-11-13T10:00:00Z", type="FEATURE", tier="XL")
        self.assertEqual([label for _, label, _, _ in self.rows("intake-tier")], ["L"])

    def test_a_close_with_no_time_at_all_is_no_row(self):
        self.brief("T-0114", "Timeless", "FEATURE: a timeless task", status="done")
        self.event("task_done", "T-0114", "", type="FEATURE", tier="S", changed=1)
        with mock.patch.object(sl, "_done_at", return_value=""):
            self.assertEqual(self.rows("intake-type"), [])

    def test_a_long_folded_task_keeps_its_host_in_the_joined_text(self):
        # the reviewer's LOW: a folded task's own long text used to clip the host's text away entirely
        self.brief("T-0302", "Folded", "FEATURE: " + "fold word " * 300, status="done")
        self.brief("T-0303", "Host", "FEATURE: HOSTMARK " + "host word " * 300, status="done")
        self.event("task_done", "T-0302", "2026-11-01T10:00:00Z", type="FEATURE", tier="S", changed=1)
        self.event("task_done", "T-0303", "2026-11-01T10:00:00Z", type="FEATURE", tier="S", changed=1)
        self.event("task_done_in", "T-0302", "2026-11-02T10:00:00Z", host="T-0303", reason="")
        texts = [text for text, label, _, _ in self.rows("dedupe") if label == "same"]
        self.assertEqual(len(texts), 1)
        self.assertIn("HOSTMARK", texts[0])
        self.assertIn(" || ", texts[0])
        self.assertLessEqual(len(texts[0]), sl.CAP)

    def test_text_is_clipped(self):
        self.brief("T-0301", "Huge", "FEATURE: " + "word " * 2000, status="done")
        self.event("task_done", "T-0301", "2026-11-01T10:00:00Z", type="FEATURE", tier="S", changed=1)
        for text, _, _, _ in self.rows("intake-type"):
            self.assertLessEqual(len(text), sl.CAP)


if __name__ == "__main__":
    unittest.main()
