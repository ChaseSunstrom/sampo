"""T-4524: the drive never says 'the queue is empty ... say so and stop' while an open request names a plan document with
parts not yet built: its next action queues the next part. Under full autonomy the Stop hook refuses a final reply once
per part while one is left. A part is built when a done task names both the document and the part; the hook path reads the
briefs and the plan, never a model and never the concerns fold (steermeter.tick records the plan on the concern)."""
import json
import os
from unittest import mock

from test_concerns import stamp
from test_hooks import HookCase

from sampo import cli
from sampo import concerns as cn
from sampo import core as c

PLAN = "# Plan\n\n## Phase 0: scaffold\n\nText.\n\n## Phase 1: the store\n\nText.\n\n## Phase 2: the page\n\nText.\n"
TODAY = "say so and stop"
NEXT = "queue the next part of PLAN.md"


class PlanLeft(HookCase):
    def start(self, doc="PLAN.md", plan=PLAN, autonomy="full"):
        """An open concern whose user words name the plan document; the plan file written into the repo."""
        self.fm("init")
        self.fm("autonomy", autonomy)
        if plan is not None:
            with open(os.path.join(self.repo, doc), "w") as f:
                f.write(plan)
        p = self.project()
        row = {"session": "sess-1", "uuid": "u1", "at": stamp(hours=1), "model": "fake",
               "text": f"implement the plan in {doc}, all phases, under full autonomy", "kind": "steer",
               "avoidable": True, "root": "R7", "missed_thought": "finish the plan", "why": "it stopped",
               "concern": "implementing the plan", "surface": "the plan"}
        c.append_line(os.path.join(p.dir, "steers.jsonl"), json.dumps(row, ensure_ascii=False))
        cn.note_plans(p)  # what steermeter.tick does each round, model-free
        # the turn starts here, before any task is built: a done task counts as this turn's work only if it was
        # updated after the turn began (drive's `worked`), and a wall-clock margin of one second made it flaky
        self.hook("UserPromptSubmit", {"prompt": "carry on with the plan", "session_id": "sess-1"})

    def built(self, title):
        tid = self.task(title, focus=False)
        cli.mutate(self.project(), tid, lambda x: x.meta.update(status="done"), "test_done", {})
        return tid

    def empty_queue(self):
        tid = self.task("Current work")
        self.fm("task", "drop", tid, "done elsewhere", "--force")  # the active one: its drop is the drain

    def stop(self, msg="Working on it."):
        return self.hook("Stop", {"stop_hook_active": False, "last_assistant_message": msg,
                                  "session_id": "sess-1"}).stdout

    def block(self, msg):
        out = json.loads(self.stop(msg) or "{}")
        return out.get("decision"), out.get("reason", "")


class DrivePlanLeft(PlanLeft):
    def drive_out(self):
        """The offer gate refuses the first final reply once per part; the drive's own line is the second Stop's."""
        self.stop()
        return self.stop()

    def test_drive_plan_left_queues_the_next_part_of_the_plan(self):
        self.start()
        self.built("PLAN.md Phase 0: scaffold")
        self.empty_queue()
        out = self.drive_out()
        self.assertIn(NEXT, out)
        self.assertIn("Phase 1", out)  # the first unbuilt part, not the built Phase 0
        self.assertNotIn(TODAY, out)

    def test_drive_plan_left_all_phases_built_keeps_todays_line(self):
        self.start()
        for n in (0, 1, 2):
            self.built(f"PLAN.md Phase {n}: part")
        self.empty_queue()
        out = self.stop()  # no part left: the gate stays silent, so the drive's line is this Stop's
        self.assertNotIn(NEXT, out)
        self.assertIn(TODAY, out)

    def test_drive_plan_left_no_plan_file_keeps_todays_line(self):
        self.start(doc="NOPE.md", plan=None)
        self.built("PLAN.md Phase 0: scaffold")
        self.empty_queue()
        out = self.stop()
        self.assertNotIn(NEXT, out)
        self.assertIn(TODAY, out)

    def test_drive_plan_left_a_done_task_that_does_not_name_the_plan_builds_no_part(self):
        self.start()
        self.built("Phase 0 scaffold, no plan named")
        self.empty_queue()
        out = self.drive_out()
        self.assertIn(NEXT, out)
        self.assertIn("Phase 0", out)  # Phase 0 is not built: its task names no plan document


class OfferPlanLeft(PlanLeft):
    def test_a_final_reply_with_no_offer_wording_is_refused_while_a_part_is_left(self):
        self.start()
        self.built("PLAN.md Phase 0: scaffold")
        self.empty_queue()
        decision, reason = self.block("Done with Phase 0.")
        self.assertEqual(decision, "block")
        self.assertIn("nothing is queued for them", reason)
        self.assertIn("yours to start", reason)  # names the action, not just the refusal

    def test_offer_is_not_refused_under_standard_autonomy(self):
        self.start(autonomy="standard")
        self.built("PLAN.md Phase 0: scaffold")
        decision, reason = self.block("Phase 1 is ready. Say the word when you want it.")
        self.assertNotIn("parts left", reason)

    def test_offer_is_not_refused_when_no_part_is_left(self):
        self.start()
        for n in (0, 1, 2):
            self.built(f"PLAN.md Phase {n}: part")
        decision, reason = self.block("All phases are built.")
        self.assertNotIn("parts left", reason)

    def test_offer_of_the_same_part_is_not_refused_twice_whatever_the_reply_says(self):
        self.start()
        self.built("PLAN.md Phase 0: scaffold")
        self.assertEqual(self.block("Done with Phase 0.")[0], "block")
        reason = self.block("Something else entirely.")[1]  # keyed on the part, not the words
        self.assertNotIn("parts left", reason, "the same part is refused once per session")

    def test_offer_of_a_new_part_is_refused_once_more(self):
        self.start()
        self.built("PLAN.md Phase 0: scaffold")
        self.assertEqual(self.block("Done with Phase 0.")[0], "block")
        self.built("PLAN.md Phase 1: the store")
        decision, reason = self.block("Done with Phase 1.")
        self.assertEqual(decision, "block")
        self.assertIn("Phase 2", reason)  # the next part left, not the one already refused


class PlanNamedBy(PlanLeft):
    """T-4530: plans.json is refreshed at the prompt and from the booked messages, not only at the steer meter's tick;
    a request that names a plan with no open concern is covered; a Raw request that mentions a 'Phase N' builds nothing."""
    def setup_plan(self):
        self.fm("init")
        self.fm("autonomy", "full")
        with open(os.path.join(self.repo, "PLAN.md"), "w") as f:
            f.write(PLAN)
        return self.project()

    def test_a_plan_a_booked_message_names_is_listed_with_no_open_concern(self):
        p = self.setup_plan()
        row = {"session": "sess-1", "uuid": "u9", "at": stamp(hours=1), "model": "fake", "kind": "ack",
               "text": "carry on with PLAN.md", "avoidable": False}
        c.append_line(os.path.join(p.dir, "steers.jsonl"), json.dumps(row, ensure_ascii=False))
        found = cn.note_plans(p)
        self.assertIn("PLAN.md", [x["doc"] for x in found])

    def test_a_plan_the_prompt_names_is_the_next_part_before_any_tick(self):
        p = self.setup_plan()
        self.hook("UserPromptSubmit", {"prompt": "implement PLAN.md, all phases", "session_id": "sess-1"})
        with open(os.path.join(p.dir, cn.PLANS)) as f:
            self.assertIn("PLAN.md", [x["doc"] for x in json.load(f)["plans"]])
        nxt = cn.plan_next(p)
        self.assertEqual(nxt and nxt["label"], "Phase 0", "the steer meter's tick is not needed to see the plan")

    def test_a_done_task_whose_raw_request_mentions_a_phase_builds_no_part(self):
        p = self.setup_plan()
        cn.note_prompt_plans(p, "PLAN.md")
        tid = self.task("Other work", focus=False)
        self.fm("task", "set", tid, "--section", "Raw request", "--text", "PLAN.md Phase 0 came up in passing")
        cli.mutate(p, tid, lambda x: x.meta.update(status="done"), "test_done", {})
        nxt = cn.plan_next(p)
        self.assertEqual(nxt and nxt["label"], "Phase 0", "a Raw request that merely mentions Phase 0 builds nothing")

    def test_a_prompt_plan_survives_the_steer_meters_model_free_tick(self):
        """note_plans rewrites plans.json each tick; the plan the prompt named has no open concern and no booked row."""
        p = self.setup_plan()
        self.hook("UserPromptSubmit", {"prompt": "implement PLAN.md, all phases", "session_id": "sess-1"})
        cn.note_plans(p)  # steermeter.tick runs this before its model check
        nxt = cn.plan_next(p)
        self.assertEqual(nxt and nxt["label"], "Phase 0", "the prompt's plan is still the next part after a tick")

    def test_sticky_scan_releases_lock_for_prompt_then_refreshes_under_lock(self):
        p = self.setup_plan()
        cn.note_prompt_plans(p, "PLAN.md")
        c.write_atomic(os.path.join(self.repo, "NEW.md"), PLAN)
        read, write, next_part = cn._read_plans, cn._write_plans, cn._next_part
        reads = []

        def load(project):
            with c.lock(project.dir, timeout=0):
                return []

        def scan(project, doc, briefs):
            cn.note_prompt_plans(project, "NEW.md")  # a real prompt arrives during the document scan
            return next_part(project, doc, briefs)

        def refresh(project):
            try:
                with c.lock(project.dir, timeout=0):
                    reads.append("free")
            except c.LockTimeout:
                reads.append("held")
            return read(project)

        def save(project, rows):
            with self.assertRaises(c.LockTimeout):
                with c.lock(project.dir, timeout=0):
                    pass
            return write(project, rows)

        with mock.patch.object(cn, "open_concerns", return_value=[]), mock.patch.object(c, "load_briefs", load), \
                mock.patch.object(cn, "_next_part", scan), mock.patch.object(cn, "_read_plans", refresh), \
                mock.patch.object(cn, "_write_plans", save):
            rows = cn.note_plans(p)
        self.assertEqual(reads, ["free", "held", "held"])  # snapshot, prompt merge, final refresh
        self.assertEqual([x["doc"] for x in rows], ["PLAN.md", "NEW.md"])
        self.assertEqual(rows, read(p))

    def test_sticky_scan_preserves_replacements_and_does_not_restore_removed_entries(self):
        p = self.setup_plan()
        for doc in ("OLD.md", "BOOK.md"):
            c.write_atomic(os.path.join(self.repo, doc), PLAN)
        cn.note_prompt_plans(p, "PLAN.md and OLD.md and BOOK.md")
        # A stale mention in the current tail must not restore an entry removed while this tick was scanning.
        c.append_line(os.path.join(p.dir, "steers.jsonl"), json.dumps({"uuid": "old", "text": "continue BOOK.md"}))
        replaced = {"concern": "msg:new", "doc": "PLAN.md"}
        scan = cn._next_part

        def competing_tick(project, doc, briefs):
            if doc == "PLAN.md":
                cn._write_plans(project, [replaced])  # atomic replacement after this tick took its snapshot
            return scan(project, doc, briefs)

        with mock.patch.object(cn, "_next_part", competing_tick):
            self.assertEqual(cn.note_plans(p), [replaced])
        self.assertEqual(cn._read_plans(p), [replaced])

    def test_sticky_scan_and_concern_fold_share_one_brief_read(self):
        p = self.setup_plan()
        cn.note_prompt_plans(p, "PLAN.md")
        row = {"session": "sess-1", "uuid": "u9", "at": stamp(hours=1), "model": "fake", "kind": "steer",
               "text": "continue the work", "avoidable": True, "root": "R7", "missed_thought": "finish the plan",
               "why": "it stopped", "concern": "implementing the plan", "surface": "the plan"}
        c.append_line(os.path.join(p.dir, "steers.jsonl"), json.dumps(row))
        with mock.patch.object(c, "load_briefs", wraps=c.load_briefs) as load:
            self.assertEqual(cn.note_plans(p), [{"concern": "prompt", "doc": "PLAN.md"}])
        load.assert_called_once_with(p)

    def test_fresh_book_entry_needs_no_sticky_brief_scan(self):
        p = self.setup_plan()
        cn.note_prompt_plans(p, "PLAN.md")
        row = {"uuid": "fresh", "text": "continue PLAN.md"}
        c.append_line(os.path.join(p.dir, "steers.jsonl"), json.dumps(row))
        with mock.patch.object(cn, "open_concerns", return_value=[]), mock.patch.object(c, "load_briefs") as load:
            self.assertEqual(cn.note_plans(p), [{"concern": "msg:fresh", "doc": "PLAN.md"}])
        load.assert_not_called()

    def test_a_plan_a_message_named_stays_listed_once_its_row_scrolls_out_of_the_tail(self):
        p = self.setup_plan()
        row = {"session": "sess-1", "uuid": "u9", "at": stamp(hours=1), "model": "fake", "kind": "ack",
               "text": "carry on with PLAN.md", "avoidable": False}
        path = os.path.join(p.dir, "steers.jsonl")
        c.append_line(path, json.dumps(row, ensure_ascii=False))
        cn.note_plans(p)
        c.append_line(path, json.dumps({"session": "sess-1", "uuid": "f1", "text": "x" * (cn.PLAN_TAIL + 10)}))
        found = cn.note_plans(p)  # the row is no longer in the tail: it was booked earlier, so it stays
        self.assertIn("PLAN.md", [x["doc"] for x in found])

    def test_a_message_that_defers_the_plan_names_no_plan(self):
        """T-6756 review: 'don't build PLAN.md yet' is a refusal, not a plan the drive should build."""
        p = self.setup_plan()
        self.assertEqual(cn.plan_docs(p, "don't build PLAN.md yet, it's on hold"), [])
        self.assertEqual(cn.plan_docs(p, "PLAN.md is deferred until next week"), [])
        self.assertEqual(cn.plan_docs(p, "implement PLAN.md, don't stop until it is done"), ["PLAN.md"])

    def test_a_plan_a_message_named_is_dropped_once_every_part_is_built(self):
        """T-6756 review: a sticky entry for a built plan is not kept forever, so plans.json does not grow."""
        p = self.setup_plan()
        row = {"session": "sess-1", "uuid": "u9", "at": stamp(hours=1), "model": "fake", "kind": "ack",
               "text": "carry on with PLAN.md", "avoidable": False}
        path = os.path.join(p.dir, "steers.jsonl")
        c.append_line(path, json.dumps(row, ensure_ascii=False))
        cn.note_plans(p)
        for n in (0, 1, 2):
            self.built(f"PLAN.md Phase {n}: part")
        c.append_line(path, json.dumps({"session": "sess-1", "uuid": "f1", "text": "x" * (cn.PLAN_TAIL + 10)}))
        found = cn.note_plans(p)
        self.assertNotIn("PLAN.md", [x["doc"] for x in found])

    def test_a_plan_a_message_named_is_kept_once_per_document_not_once_per_message(self):
        """T-6756 review: many messages naming one unbuilt plan leave one sticky entry, not one each."""
        p = self.setup_plan()
        path = os.path.join(p.dir, "steers.jsonl")
        for uuid in ("u9", "u10", "u11"):
            row = {"session": "sess-1", "uuid": uuid, "at": stamp(hours=1), "model": "fake", "kind": "ack",
                   "text": "carry on with PLAN.md", "avoidable": False}
            c.append_line(path, json.dumps(row, ensure_ascii=False))
            cn.note_plans(p)
        c.append_line(path, json.dumps({"session": "sess-1", "uuid": "f1", "text": "x" * (cn.PLAN_TAIL + 10)}))
        found = cn.note_plans(p)
        self.assertEqual([x["doc"] for x in found].count("PLAN.md"), 1)

    def test_a_text_that_is_not_a_string_names_no_plan(self):
        """T-6756 review: a steer row whose text is a number (hand-edited) must not raise on the steer tick."""
        p = self.setup_plan()
        self.assertEqual(cn.plan_docs(p, 5), [])
        self.assertEqual(cn.plan_docs(p, None), [])
        c.append_line(os.path.join(p.dir, "steers.jsonl"), json.dumps({"session": "sess-1", "uuid": "n1", "text": 5}))
        self.assertIsInstance(cn.note_plans(p), list)

    def test_defer_words_that_are_everyday_words_do_not_defer_a_plan(self):
        """T-6756 review: 'later' and 'yet' are ordinary; a sentence with them still names the plan to build."""
        p = self.setup_plan()
        self.assertEqual(cn.plan_docs(p, "implement PLAN.md later today"), ["PLAN.md"])
        self.assertEqual(cn.plan_docs(p, "implement PLAN.md, the yet-unbuilt part"), ["PLAN.md"])

    def test_skip_and_postpone_defer_a_plan_too(self):
        p = self.setup_plan()
        self.assertEqual(cn.plan_docs(p, "postpone PLAN.md"), [])
        self.assertEqual(cn.plan_docs(p, "pause PLAN.md until the release"), [])

    def test_a_symlink_out_of_the_repo_is_no_plan(self):
        """T-6756 review: a PLAN.md link that points outside the repo is read by no hook path."""
        p = self.setup_plan()
        outside = os.path.join(self.tmp, "outside-plan.md")
        with open(outside, "w") as f:
            f.write(PLAN)
        os.symlink(outside, os.path.join(self.repo, "LINK.md"))
        self.assertEqual(cn.plan_docs(p, "implement LINK.md"), [])
        row = {"session": "sess-1", "uuid": "s1", "at": stamp(hours=1), "text": "implement LINK.md", "kind": "ack"}
        c.append_line(os.path.join(p.dir, "steers.jsonl"), json.dumps(row, ensure_ascii=False))
        self.assertNotIn("LINK.md", [x["doc"] for x in cn.note_plans(p)])

    def test_a_hand_edited_entry_whose_doc_is_a_list_is_ignored(self):
        """T-6756 review: a plans.json entry whose doc is a list must not break the prompt hook or the next part."""
        p = self.setup_plan()
        with open(os.path.join(p.dir, "plans.json"), "w") as f:
            json.dump({"plans": [{"concern": "x", "doc": ["PLAN.md"]}]}, f)
        self.assertEqual(cn.note_prompt_plans(p, "implement PLAN.md"), [{"concern": "prompt", "doc": "PLAN.md"}])
        self.assertEqual(cn.plan_next(p)["label"], "Phase 0")

    def test_a_plan_named_by_many_booked_messages_is_one_entry(self):
        """T-6756 review: one entry per document, not one per message in the tail, on the same tick."""
        p = self.setup_plan()
        path = os.path.join(p.dir, "steers.jsonl")
        for uuid in ("u20", "u21", "u22"):
            row = {"session": "sess-1", "uuid": uuid, "at": stamp(hours=1), "text": "carry on with PLAN.md"}
            c.append_line(path, json.dumps(row, ensure_ascii=False))
        found = cn.note_plans(p)
        self.assertEqual([x["doc"] for x in found].count("PLAN.md"), 1)

    def test_a_worker_prompt_naming_a_plan_writes_no_plan_list(self):
        """T-6756 review: a worker's prompt is not the user's plan (the same guard as the steer expansion)."""
        self.setup_plan()
        self.hook("UserPromptSubmit", {"prompt": "implement PLAN.md, all phases", "session_id": "sess-1"},
                  env={"FOREMAN_WORKER_OF": "T-1"})
        self.assertFalse(os.path.exists(os.path.join(self.project().dir, "plans.json")))

