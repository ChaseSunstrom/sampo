"""T-10554, T-10555, T-10556, T-10557, T-10559: a queued task waits at a stage that asks and the next one is taken; the person
answers by the ask's id (their own typed prompt, their own terminal, a signed reply over a channel they paired); an ask nobody
answers pauses, denies or goes on by its setting; "always" saves a plain rule; and one log shows all of it."""
# map-links: plugin/lib/sampo/hitl.py plugin/lib/sampo/connectors/inbound.py
import io
import json
import os
import subprocess
import time
from types import SimpleNamespace
from unittest import mock

from test_hitl_policy import Fixture

from sampo import core as c
from sampo import hitl


class Waits(Fixture):
    def setUp(self):
        super().setUp()
        self.sent = []
        self.enterContext(mock.patch.dict(hitl.CHANNELS))
        hitl.register("fake", lambda p, card, text: self.sent.append(text))
        self.enterContext(mock.patch.dict(hitl._TICK, clear=True))

    def brief(self, tid):
        return c.find_brief(self.p, tid)

    def typed(self, text, program=False, doubt=""):
        """A prompt as the hook hands it over: under the lock, and saved by the caller."""
        with c.lock(self.p.dir):
            meta = c.read_meta(self.p)
            notes = hitl.resolve_asks(self.p, meta, text, program=program, doubt=lambda: doubt)
            c.write_meta(self.p, meta)
        return " ".join(notes)

    def say(self, text):
        """A prompt the person typed, signed as the hook signs it."""
        c.log_event(self.p, "prompt", data={"text": text, "mode": "default", "headless": False}, session="s-1", seal=c.prompt_sealer()[0])

    def at_terminal(self):
        self.enterContext(mock.patch.object(hitl, "agent_session", return_value=""))
        self.enterContext(mock.patch.object(hitl.sys, "stdin", mock.Mock(isatty=lambda: True)))

    def later(self, seconds):
        return mock.patch.object(hitl.time, "time", return_value=time.time() + seconds)

    def log(self, *what):
        return [r for r in hitl.action_log(self.p) if r["what"] in what]


class QueuedTasks(Waits):
    def test_a_stage_nobody_set_holds_no_task_and_reads_no_brief(self):
        tid = self.task()
        self.assertIsNone(hitl.task_wait(self.brief(tid)))
        with mock.patch.object(hitl, "_decide", side_effect=AssertionError("a quiet table is not asked per brief")):
            self.assertIsNone(hitl.task_wait(self.brief(tid)))

    def test_build_ask_parks_the_task_and_a_typed_yes_starts_it(self):
        self.project(build={"mode": "ask", "channels": ["fake"]})
        tid = self.task()
        self.assertIn("awaiting your yes at the build stage", hitl.task_wait(self.brief(tid)))
        self.assertEqual(hitl.pending_asks(self.p), [], "asking whether it waits files nothing")
        (card,) = hitl.run_tick(self.p)
        self.assertEqual((card["stage"], card["task"]), ("build", tid))
        self.assertEqual(len(self.sent), 1)
        self.assertIn(f"{tid} waits at the build stage", self.sent[0])
        self.assertEqual(hitl.file_asks(self.p), [], "one ask per task")
        self.assertIn("Ask not answered", self.typed(f"yes {card['id']}", program=True))
        self.assertIn("a program typed it", self.typed(f"yes {card['id']}", doubt="a program typed it"))
        self.assertIsNotNone(hitl.task_wait(self.brief(tid)))
        self.assertIn("answered: yes", self.typed(f"Yes {card['id']}"))
        self.assertIsNone(hitl.task_wait(self.brief(tid)))
        self.assertEqual(self.brief(tid).meta.get("allow") or [], [], "an answer grants no guard category")

    def test_a_yes_to_a_plan_ends_when_the_plan_changes(self):
        self.project(plan="ask")
        tid = self.task()
        (card,) = hitl.file_asks(self.p)
        self.typed(f"yes {card['id']}")
        self.assertIsNone(hitl.task_wait(self.brief(tid)))
        b = self.brief(tid)
        b.set_section("Non-goals", "another plan now")
        c.save_brief(self.p, b)
        self.assertIn("plan stage", hitl.task_wait(self.brief(tid)))
        (again,) = hitl.file_asks(self.p)
        self.assertNotEqual(again["id"], card["id"])

    def started(self, *scope, **stages):
        """A task with a yes to its build stage (or the stages given) that was started once: (its id, the ask)."""
        self.project(**(stages or {"build": "ask"}))
        tid = self.task()
        self.edit(tid, scope=list(scope or ["src/a.py", "docs"]))
        (card,) = hitl.file_asks(self.p)
        self.typed(f"yes {card['id']}")
        self.edit(tid, base="a" * 40, status="active")
        return tid, card

    def edit(self, tid, step="", criterion="", check="true", **meta):
        b = self.brief(tid)
        b.meta.update(meta)
        if step:
            b.set_section("Steps", b.section("Steps").rstrip() + f"\n{len(b.steps()) + 1}. [ ] {step}")
        if criterion:
            b.add_ac(criterion, check)
        c.save_brief(self.p, b)

    def next_wait(self, tid):
        return hitl.task_wait(hitl._queued(self.brief(tid)))

    def test_a_started_task_is_asked_about_again_at_every_change_and_the_ask_says_what_it_is(self):
        for change, words in (({"step": "git push the branch"}, "a new step: git push the branch"),
                              ({"criterion": "it is gone", "check": "rm -r build"}, "a new criterion: it is gone — verify with `rm -r build`"),
                              ({"scope": ["src/a.py", "docs", "src/b.py"]}, "its scope got src/b.py"),
                              ({"scope": []}, "its scope was taken away, so nothing bounds it"),
                              ({"scope": ["docs"]}, "its scope lost src/a.py"), ({"connectors": ["mail:send"]}, "it would use mail:send"),
                              ({"tier": "M"}, "its title or tier changed")):
            with self.subTest(change=change):
                tid, card = self.started()
                b = self.brief(tid)
                b.set_section("Steps", b.section("Steps").replace("[ ]", "[x]"))
                c.save_brief(self.p, b)
                self.assertIsNone(self.next_wait(tid), "a step ticked off changes no plan")
                self.edit(tid, **change)
                self.assertIn("awaiting your yes at the build stage", self.next_wait(tid))
                self.assertEqual([a["task"] for a in hitl.file_asks(self.p)], [], "no queued task: nobody would be asked")
                self.sent.clear()
                hitl.register("terminal", lambda p, card, text: self.sent.append(text))
                hitl.ask_follow_up(self.p, tid)
                hitl.ask_follow_up(self.p, tid)
                hitl.file_asks(self.p)
                (ask,) = [a for a in hitl.pending_asks(self.p) if a["task"] == tid]
                self.assertNotEqual(ask["id"], card["id"])
                self.assertEqual(ask["params"]["changed"], "since your last answer " + words)
                self.assertIn(words, self.fm("gate", "pending").stdout)
                self.typed(f"yes {ask['id']}")
                self.assertIsNone(self.next_wait(tid))
                self.edit(tid, status="done")

    def test_a_no_to_a_follow_up_is_not_asked_again_and_a_started_one_leaves_the_list(self):
        tid, _ = self.started()
        self.edit(tid, scope=["src"])
        hitl.ask_follow_up(self.p, tid)
        (ask,) = hitl.pending_asks(self.p)
        self.typed(f"no {ask['id']}")
        hitl.ask_follow_up(self.p, tid)
        self.assertIn("you said no at the build stage", self.next_wait(tid))
        self.assertEqual(hitl.pending_asks(self.p), [])
        self.edit(tid, scope=["src", "lib"])
        hitl.ask_follow_up(self.p, tid)
        self.assertEqual(len(hitl.pending_asks(self.p)), 1)
        b = self.brief(tid)
        b.meta.pop("yes_again")  # what a start does
        c.save_brief(self.p, b)
        hitl.file_asks(self.p)
        self.assertEqual(hitl.pending_asks(self.p), [])

    def test_an_unreadable_list_of_private_words_sends_no_follow_up(self):
        tid, _ = self.started(build={"mode": "ask", "channels": ["fake"]})
        self.edit(tid, scope=["src"])
        self.sent.clear()
        with mock.patch.object(c, "private_terms", side_effect=c.PrivateTermsUnreadable(c.PRIVATE_UNREADABLE)), \
                mock.patch("sys.stderr", new_callable=io.StringIO) as err:
            hitl.ask_follow_up(self.p, tid)
        self.assertEqual(self.sent, [])
        self.assertEqual(err.getvalue(), f"sampo gate: the ask of {tid} was not filed (PrivateTermsUnreadable); sampo gate pending files it\n")
        self.assertIsNotNone(self.next_wait(tid), "it still waits")
        with self.later(hitl.TELL_AGAIN_S + 1):
            hitl.file_asks(self.p)
        self.assertEqual(len(self.sent), 1, "the list can be read again: it is told")

    def test_a_task_closed_by_hand_takes_its_ask_off_the_list(self):
        for status, kept in (("dropped", 0), ("done", 0), ("blocked", 1)):
            with self.subTest(status=status):
                tid, _ = self.started()
                self.edit(tid, scope=["src"])
                hitl.ask_follow_up(self.p, tid)
                self.assertEqual(len(hitl.pending_asks(self.p)), 1)
                self.edit(tid, status=status)
                hitl.file_asks(self.p)
                self.assertEqual(len(hitl.pending_asks(self.p)), kept)
        self.edit(tid, status="done")  # a done task whose lane gets a fix builder is asked about as well
        hitl.ask_follow_up(self.p, tid)
        self.assertEqual([a["task"] for a in hitl.pending_asks(self.p)], [tid])

    def test_the_side_of_a_race_has_its_parents_yes_only_as_the_race_wrote_it(self):
        tid, _ = self.started()
        side = self.task()

        def write(**meta):
            b = self.brief(side)
            b.meta.update(race_of=tid, **meta)
            b.set_section("Race", f"Side B of a race with {tid}: build option 2.")
            c.save_brief(self.p, b)
            return b

        def asked():
            hitl.file_asks(self.p)
            return [(a["task"], a["params"].get("changed", "")) for a in hitl.pending_asks(self.p)]
        write()
        self.assertEqual(asked(), [(side, f"a side of the race of {tid} that was not noted at the split")], "race_of alone proves nothing")
        with c.lock(self.p.dir):
            hitl.race_split(self.p, self.brief(tid), [self.brief(side)])
        self.assertIsNone(hitl.task_wait(self.brief(side)))
        self.assertEqual(asked(), [], "and its ask is gone")
        write(allow=["publish"])
        self.assertEqual(asked(), [(side, f"since the race of {tid} was split it was granted publish")])
        write(allow=[])
        self.assertEqual(asked(), [])
        self.edit(tid, scope=["src"])
        self.assertIn("awaiting your yes", hitl.task_wait(self.brief(side)))
        self.assertEqual(asked(), [], "the task it races for waits: that one is asked about, when its builder is refused")
        hitl.ask_follow_up(self.p, tid)
        ((task, _),) = asked()
        self.assertEqual(task, tid)
        self.typed(f"yes {hitl.pending_asks(self.p)[0]['id']}")
        self.assertEqual(asked(), [(side, f"since the race of {tid} was split the plan of {tid} changed")])
        self.typed(f"no {hitl.pending_asks(self.p)[0]['id']}")
        self.assertIn("you said no", hitl.task_wait(self.brief(side)))
        self.edit(tid, scope=["src/a.py", "docs"])
        self.assertIn("you said no", hitl.task_wait(self.brief(side)), "a no to the side itself goes before its parent's yes")

    def test_a_follow_up_is_asked_about_past_the_five_of_the_queue(self):
        tid, _ = self.started()
        for _ in range(hitl.ASKS_OPEN + 1):
            self.task()
        self.assertEqual(len(hitl.file_asks(self.p)), hitl.ASKS_OPEN)
        self.project(build="ask", plan="ask")  # set to ask after the first run
        hitl.ask_follow_up(self.p, tid)
        (ask,) = [a for a in hitl.pending_asks(self.p) if a["task"] == tid]
        self.assertEqual((ask["stage"], ask["params"]["changed"]), ("plan", "it was started before this stage asked"))

    def test_a_no_keeps_the_task_waiting_and_can_be_changed_at_the_terminal(self):
        self.project(build="ask")
        tid = self.task()
        (card,) = hitl.file_asks(self.p)
        self.typed(f"no {card['id']}")
        self.assertIn("you said no at the build stage", hitl.task_wait(self.brief(tid)))
        self.assertEqual(hitl.file_asks(self.p), [], "a no is not asked again")
        with mock.patch.object(hitl, "agent_session", return_value="an agent"), self.assertRaises(c.PolicyError):
            hitl.answer_here(self.p, card["id"], "yes")
        self.at_terminal()
        hitl.answer_here(self.p, card["id"], "yes")
        self.assertIsNone(hitl.task_wait(self.brief(tid)))

    def test_intake_asks_about_filed_work_and_never_about_the_persons_own_words(self):
        self.project(intake="ask")
        from sampo import cli
        found = cli._create(self.p, "found by a sweep", "FIX", "S", "captured", source="discovered")
        self.say("what the person typed")
        said = cli._create(self.p, "what the person typed", "FIX", "S", "captured", raw="what the person typed", source="user", asked=True)
        self.assertEqual([a["task"] for a in hitl.file_asks(self.p)], [found.id])
        self.assertIn("intake stage", hitl.task_wait(found))
        self.assertIsNone(hitl.task_wait(said))
        self.assertIn("intake ask", self.fm("gate", "show").stdout.replace("  ", " ").replace("  ", " "), "the table prints")
        self.project(intake="off")
        self.assertIn("the intake stage is off", hitl.task_wait(self.brief(found.id)))

    def test_only_the_first_tasks_of_a_long_queue_are_asked_about(self):
        self.project(build={"mode": "ask", "channels": ["fake"]})
        self.enterContext(mock.patch.object(hitl, "ASKS_OPEN", 2))
        for _ in range(3):
            self.task()
        self.assertEqual((len(hitl.file_asks(self.p)), len(self.sent)), (2, 2))
        self.assertEqual(hitl.file_asks(self.p), [])

    def test_a_started_task_with_a_stage_on_notify_is_counted_for_the_digest(self):
        self.project(build="notify")
        tid = self.task()
        self.assertIsNone(hitl.task_wait(self.brief(tid)))
        with c.lock(self.p.dir):  # the runner starts a session under the lock the count needs
            hitl.task_started(self.p, self.brief(tid))
        hitl.run_tick(self.p)
        self.assertEqual(c.read_meta(self.p)["stage_counts"], {"build": 1})
        self.assertEqual([(r["stage"], r["task"]) for r in self.log("auto_pass")], [("build", tid)])

    def test_the_list_says_how_many_more_tasks_wait(self):  # review of S-A6
        self.project(build="ask")
        for _ in range(hitl.ASKS_OPEN + 2):
            self.task()
        self.assertEqual(self.fm_json("gate", "pending")["more"], 2)
        self.assertIn("2 more tasks wait", self.fm("gate", "pending").stdout)

    def test_a_request_an_agent_filed_as_the_users_still_waits_at_intake(self):  # review of S-A6
        self.project(intake="ask")
        words = "Please add a retry to the mailer when the server is busy"
        b = self.filed(words)
        self.assertEqual([a["task"] for a in hitl.file_asks(self.p)], [b.id], "sampo capture says user by default")
        self.say(words)
        self.assertEqual(hitl.file_asks(self.p), [])
        self.assertIsNone(hitl.task_wait(self.brief(b.id)), "a signed prompt of the person is the request")
        self.assertEqual(hitl.pending_asks(self.p), [], "and its ask is gone")
        self.assertEqual(self.log("answered")[-1]["by"], "their own prompt")

    def filed(self, raw, title=None):
        from sampo import cli
        return cli._create(self.p, title or cli._title(raw), "FIX", "S", "captured", raw=raw, source="user", asked=True)

    def test_only_a_whole_prompt_or_whole_sentences_of_one_are_the_persons_own_request(self):  # security review of S-A6
        self.project(intake="ask")
        self.say("Never delete the old backups. Make the nightly report shorter; put the totals first. " + "It is long. " * 60)
        more = "Make the nightly report shorter; put the totals first."
        waits = [self.filed("delete the old backups"), self.filed(f"{more} Then delete the old backups."),
                 self.filed(more, title="Delete the old backups"), self.filed(more + " It is long." * 60 + " And push it to main.")]
        good = self.filed(more)
        hitl.file_asks(self.p)
        self.assertEqual([b.id for b in waits if not hitl.task_wait(self.brief(b.id))], [])
        self.assertIsNone(hitl.task_wait(self.brief(good.id)))
        self.say("FIX: the mailer gives up when the server is busy")
        tagged = self.filed("FIX: the mailer gives up when the server is busy", title="The mailer gives up when the server is busy")
        hitl.file_asks(self.p)
        self.assertIsNone(hitl.task_wait(self.brief(tagged.id)))
        b = self.brief(good.id)
        b.set_section("Raw request", "> something else now")
        c.save_brief(self.p, b)
        self.assertIsNotNone(hitl.task_wait(self.brief(good.id)), "the words were about the request as it was")

    def test_a_message_with_several_wishes_backs_a_task_for_each(self):  # second review of S-A6
        self.project(intake="ask")
        self.say("Make the nightly report shorter. Tidy the release notes page; then sort the inbox by age.\nUpdate the front page picture")
        first = self.filed("Make the nightly report shorter.")
        hitl.file_asks(self.p)
        rest = [self.filed("Update the front page picture"), self.filed("Tidy the release notes page; then sort the inbox by age.")]
        again = [self.filed("Tidy the release notes page"), self.filed("make the nightly report shorter"),
                 self.filed("Make the nightly report shorter. Tidy the release notes page")]
        hitl.file_asks(self.p)
        self.assertEqual([hitl.task_wait(self.brief(b.id)) for b in (first, *rest)], [None] * 3)
        self.assertEqual([b.id for b in again if hitl.task_wait(self.brief(b.id)) is None], [], "each sentence is used once")

    def test_intake_asks_about_items_under_a_negative_heading_only(self):  # T-15166
        self.project(intake="ask")
        self.say("Update the release notes.\nDon't do these:\n\n- Remove the old backups\n"
                 "  - Clear the archive index\n\nDo these:\n- Sort the inbox by age")
        before = self.filed("Update the release notes")
        held = [self.filed("Remove the old backups"), self.filed("Clear the archive index")]
        after = self.filed("Sort the inbox by age")
        self.assertEqual({(a["stage"], a["task"]) for a in hitl.file_asks(self.p)}, {("intake", b.id) for b in held})
        self.assertTrue(all(hitl.task_wait(self.brief(b.id)) for b in held))
        self.assertEqual([hitl.task_wait(self.brief(b.id)) for b in (before, after)], [None, None])
        self.assertEqual([row[1:] for row in c.read_meta(self.p)["prompt_tasks"]], [[before.id, 0, 1], [after.id, 5, 1]])
        again = self.filed("Sort the inbox by age")
        self.assertEqual([a["task"] for a in hitl.file_asks(self.p)], [again.id])
        self.say("Clear the archive index")
        hitl.file_asks(self.p)
        self.assertIsNone(hitl.task_wait(self.brief(held[1].id)), "a later direct request still answers its own ask")

    def test_intake_keeps_plain_categories_inside_a_prohibition(self):
        self.project(intake="ask")
        self.say("Do not do the following:\nFiles:\n- Remove the weekly report\n"
                 "Data:\n- Clear the saved history\nInstead:\n- Refresh the status panel")
        held = [self.filed("Remove the weekly report"), self.filed("Clear the saved history")]
        allowed = self.filed("Refresh the status panel")
        self.assertEqual({a["task"] for a in hitl.file_asks(self.p)}, {b.id for b in held})
        self.assertIsNone(hitl.task_wait(self.brief(allowed.id)))

    def test_intake_requires_a_change_of_intent_after_a_plain_negative_heading(self):
        self.project(intake="ask")
        self.say("Do not do these:\n# Files\n- Remove the weekly report\n"
                 "## Data\n- Clear the saved history\n# Instead\n- Refresh the status panel")
        held = [self.filed("Remove the weekly report"), self.filed("Clear the saved history")]
        allowed = self.filed("Refresh the status panel")
        self.assertEqual({a["task"] for a in hitl.file_asks(self.p)}, {b.id for b in held})
        self.assertIsNone(hitl.task_wait(self.brief(allowed.id)))

    def test_inline_and_deferred_lists_never_supply_task_consent(self):
        for label in ("Out of scope", "Not now", "Avoid", "Don't touch", "Do not do these"):
            with self.subTest(label=label):
                prompt = f"{label}: Remove the report; Clear the saved history"
                self.assertEqual(hitl._intake_sentences(prompt), [None, None])
                self.assertEqual(hitl._intake_sentences(prompt + "\n## Requested work\nSort the inbox"),
                                 [None, None, "## requested work", "sort the inbox"])
                self.assertEqual(hitl._intake_sentences(f"{label}:\n- Remove the report"), [None, None])
        self.assertEqual(hitl._intake_sentences("Explain the label Avoid: a; b"),
                         ["explain the label avoid: a", "b"])

    def test_intake_keeps_nested_sections_under_their_negative_parent(self):
        self.project(intake="ask")
        self.say("## Do not do these\n### Database:\nReset the production database\n\n"
                 "### Files\n- \"Delete the saved snapshots\"\n## Requested work\nRefresh the project page")
        denied = [self.filed("Reset the production database"), self.filed("Delete the saved snapshots")]
        allowed = self.filed("Refresh the project page")
        self.assertEqual({a["task"] for a in hitl.file_asks(self.p)}, {b.id for b in denied})
        self.assertIsNone(hitl.task_wait(self.brief(allowed.id)))

    def test_intake_distinguishes_a_nested_prohibition_from_a_quoted_heading(self):
        self.project(intake="ask")
        self.say("Please do these:\n- Don’t do these:\n  - Disable the nightly report\n"
                 "- Restore the weekly summary\n> Don't do these:\nLabel the control \"Do not do these\"")
        denied = self.filed("Disable the nightly report")
        allowed = [self.filed("Restore the weekly summary"), self.filed('Label the control "Do not do these"')]
        self.assertEqual([a["task"] for a in hitl.file_asks(self.p)], [denied.id])
        self.assertTrue(all(hitl.task_wait(self.brief(b.id)) is None for b in allowed))

    def test_one_prompt_backs_one_task_for_a_day_and_a_cut_one_none(self):  # security review of S-A6
        self.project(intake="ask")
        words = "make the nightly report shorter"
        self.say(words)
        first, second = self.filed(words), self.filed(words)
        hitl.file_asks(self.p)
        self.assertEqual([hitl.task_wait(self.brief(b.id)) is None for b in (first, second)], [True, False])
        self.say("tidy the release notes page")
        late = self.filed("tidy the release notes page")
        with self.later(hitl.GRANT_TTL + 60):
            hitl.file_asks(self.p)
        self.assertIsNotNone(hitl.task_wait(self.brief(late.id)))
        c.log_event(self.p, "prompt", data={"text": "sort the inbox by age. And th", "whole": "0" * 64, "mode": "default", "headless": False},
                    session="s-1", seal=c.prompt_sealer()[0])
        cut = self.filed("sort the inbox by age")
        hitl.file_asks(self.p)
        self.assertIsNotNone(hitl.task_wait(self.brief(cut.id)), "the ledger holds only a part of that prompt")

    def test_an_approved_large_plan_that_still_waits_says_why(self):  # review of S-A6
        self.project(plan="ask")
        b = self.brief(self.task())
        b.meta.update(tier="L", approved=True)
        self.assertIn("approved=true does not answer it", hitl.task_wait(b))


class PlanFreedom(Waits):
    """Review of S-A6, high: only an entry that carries the user's own words frees the plan of a large task."""

    WORDS = "please set the plan stage to auto"

    def large(self, **meta):
        return SimpleNamespace(path=os.path.join(self.p.dir, "tasks", "T-9.md"), meta=meta, id="T-9", type="FEATURE", tier="L", status="planned")

    def test_an_organizations_tightening_frees_nothing(self):
        for floor in ("auto", "notify", "ask"):
            self.settings(org_stages={"plan": floor})
            self.assertFalse(hitl.plan_freed(self.large()), floor)

    def test_words_free_it_at_each_layer_and_an_organizations_ask_still_holds(self):
        for layer in ("project", "machine"):
            with self.subTest(layer):
                self.say(f"{self.WORDS} for the {layer}")
                hitl.set_stage(self.p, "plan", "auto", layer=layer, why=f"{self.WORDS} for the {layer}")
                self.assertTrue(hitl.plan_freed(self.large()))
                hitl.set_stage(self.p, "plan", "unset", layer=layer, granted=True)
                self.assertFalse(hitl.plan_freed(self.large()))
        tid = self.task()
        self.say(f"{self.WORDS} for this task")
        hitl.set_stage(self.p, "plan", "auto", layer="task", task=tid, why=f"{self.WORDS} for this task")
        b = self.brief(tid)
        b.meta["tier"] = "L"
        self.assertTrue(hitl.plan_freed(b))
        self.settings(org_stages={"plan": "notify"})
        self.assertTrue(hitl.plan_freed(b), "a floor of notify takes nothing back")
        self.settings(org_stages={"plan": "ask"})
        self.assertFalse(hitl.plan_freed(b))

    def test_an_entry_set_without_words_never_frees_a_large_plan_later(self):
        tid = self.task()
        hitl.set_stage(self.p, "plan", "auto", layer="task", task=tid)  # an S task: nothing was held, so nobody was asked
        b = self.brief(tid)
        b.meta["tier"] = "L"
        self.assertFalse(hitl.plan_freed(b))
        self.assertEqual(hitl.policy_for(self.p, "plan", b)["mode"], "ask")
        hitl.tier_rose(b)
        self.assertNotIn("stage_plan", b.meta)
        c.update_meta(self.p, autonomy="full")
        for layer in ("project", "machine"):
            hitl.set_stage(self.p, "plan", "auto", layer=layer)
        c.update_meta(self.p, autonomy="standard")
        self.assertFalse(hitl.plan_freed(self.large()))
        self.assertEqual(self.mode("plan"), "auto", "for a small plan it still says what it said")

    def test_a_change_without_words_takes_the_words_away(self):
        self.say(self.WORDS)
        hitl.set_stage(self.p, "plan", "auto", why=self.WORDS)
        hitl.set_stage(self.p, "plan", "auto", timeout=60)
        self.assertTrue(hitl.plan_freed(self.large()), "the same mode keeps them")
        hitl.set_stage(self.p, "plan", "ask")
        c.update_meta(self.p, autonomy="full")
        hitl.set_stage(self.p, "plan", "auto", granted=True)
        c.update_meta(self.p, autonomy="standard")
        self.assertFalse(hitl.plan_freed(self.large()))

    def test_words_that_order_something_else_at_the_plan_stage_free_nothing(self):  # second review of S-A6
        c.update_meta(self.p, autonomy="full")
        hitl.set_stage(self.p, "plan", "auto")  # nothing is held under full autonomy, so nobody was asked
        for words, more in (("set the plan stage to ask and wait 2 hours", {"timeout": 7200}),
                            ("make the plan stage wait 3 hours", {"timeout": 10800}),
                            ("change the plan stage from auto to ask and wait 4 hours", {"timeout": 14400})):
            self.say(words)
            with self.assertRaises(c.PolicyError) as e:
                hitl.set_stage(self.p, "plan", "auto", why=words, **more)
            self.assertIn("auto", str(e.exception))
        self.say("set the plan stage to ask and wait 5 hours")
        hitl.set_stage(self.p, "plan", "ask", timeout=18000, why="set the plan stage to ask and wait 5 hours")
        key = c.read_meta(self.p)["stages"]["plan"].get("granted")
        c.update_meta(self.p, stages={"plan": {"mode": "auto", "granted": key}}, autonomy="standard")
        self.assertFalse(hitl.plan_freed(self.large()), "the key of words that ordered ask")
        self.project(plan="auto")
        for why, frees in (("set the plan stage to ask and wait 2 hours", False), ("set the plan stage from auto to ask", False),
                           (self.WORDS, True)):
            c.log_event(self.p, "gate_set", data={"stage": "plan", "mode": "auto", "layer": "project", "granted_by": "the user's words", "why": why})
            self.assertEqual(hitl.plan_freed(self.large()), frees, why)
        self.project()
        self.say("set the plan stage to auto and wait 6 hours")
        hitl.set_stage(self.p, "plan", "auto", timeout=21600, why="set the plan stage to auto and wait 6 hours")
        self.assertTrue(hitl.plan_freed(self.large()))

    def test_an_entry_from_before_counts_only_with_an_event_that_holds_the_words(self):
        self.project(plan="auto")
        self.assertFalse(hitl.plan_freed(self.large()))
        said = {"stage": "plan", "mode": "auto", "layer": "project", "loosened": True}
        c.log_event(self.p, "gate_set", data=dict(said, granted_by="the user's words", why=self.WORDS))
        self.assertTrue(hitl.plan_freed(self.large()))
        c.log_event(self.p, "gate_set", data=dict(said, granted_by=None, why=None))
        self.assertFalse(hitl.plan_freed(self.large()), "the last change of that entry decides")

    def test_an_always_frees_plans_up_to_its_own_tier_only(self):
        self.project(plan="ask")
        self.task()
        (card,) = hitl.file_asks(self.p)
        self.typed(f"always {card['id']}")
        self.project()
        self.assertFalse(hitl.plan_freed(self.large()))


class Told(Waits):
    """Review of S-A6: an ask nobody was told about never becomes a yes, and its time runs from the telling."""

    def stage(self, **more):
        self.project(build={"mode": "ask", "timeout": 600, "on_timeout": "proceed", "channels": ["fake"], **more})
        return self.task()

    def test_an_ask_opened_by_the_list_is_told_by_the_next_round(self):
        tid = self.stage()
        self.fm("gate", "pending")
        self.assertEqual((len(hitl.pending_asks(self.p)), self.sent), (1, []))
        with self.later(900):
            hitl.file_asks(self.p)
            self.assertEqual(len(self.sent), 1, "told now")
            self.assertIsNotNone(hitl.task_wait(self.brief(tid)))
        with self.later(1400):
            hitl.file_asks(self.p)
            self.assertIsNotNone(hitl.task_wait(self.brief(tid)), "its time runs from the telling")
        with self.later(1600):
            hitl.file_asks(self.p)
            self.assertIsNone(hitl.task_wait(self.brief(tid)))

    def test_proceed_without_a_telling_is_a_pause(self):
        tid = self.stage(channels=["nosuch"])
        hitl.file_asks(self.p)
        for seconds in (700, 7000):
            with self.later(seconds):
                hitl.file_asks(self.p)
                self.assertIsNotNone(hitl.task_wait(self.brief(tid)))
        self.assertEqual(len(hitl.health(self.p)["stuck"]), 1)
        self.assertEqual(c.read_meta(self.p).get("stage_answers") or [], [])

    def test_a_channel_that_fails_is_tried_again_but_not_each_minute(self):
        self.stage(channels=["nosuch"])
        hitl.file_asks(self.p)
        with self.later(60):
            hitl.file_asks(self.p)
        self.assertEqual(len(c.ledger_events(self.p, ["ask_sent"])), 1)
        with self.later(hitl.TELL_AGAIN_S + 1):
            hitl.file_asks(self.p)
        self.assertEqual(len(c.ledger_events(self.p, ["ask_sent"])), 2)

    def test_after_an_absence_an_ask_has_its_own_settings_time_again(self):
        day = 86400
        tid = self.stage(timeout=day)
        hitl.file_asks(self.p)
        with c.lock(self.p.dir):
            meta = c.read_meta(self.p)
            meta["stage_absent"] = time.time()
            meta["pending_asks"][0]["kept"] = True
            c.write_meta(self.p, meta)
        with self.later(2 * day):
            self.typed("I am back")
        with self.later(2 * day + 3600):
            hitl.file_asks(self.p)
            self.assertIsNotNone(hitl.task_wait(self.brief(tid)), "an hour is not the day its setting names")
        with self.later(3 * day + 60):
            hitl.file_asks(self.p)
            self.assertIsNone(hitl.task_wait(self.brief(tid)))


class Expiry(Waits):
    def expired(self, on_timeout):
        self.project(build={"mode": "ask", "timeout": 60, "on_timeout": on_timeout, "channels": ["fake"]})
        tid = self.task()
        (card,) = hitl.file_asks(self.p)
        with self.later(120):
            self.assertEqual(hitl.file_asks(self.p), [], "an ask past its time is not asked again")
        return tid, card

    def test_pause_keeps_the_ask_open_and_the_doctor_names_it(self):
        tid, card = self.expired("pause")
        self.assertIn("awaiting your yes", hitl.task_wait(self.brief(tid)))
        self.assertEqual(hitl.health(self.p)["stuck"], [card["id"]])
        self.typed(f"yes {card['id']}")
        self.assertIsNone(hitl.task_wait(self.brief(tid)))
        self.assertEqual(hitl.health(self.p)["stuck"], [])

    def test_deny_is_a_no(self):
        tid, _ = self.expired("deny")
        self.assertIn("no answer in time", hitl.task_wait(self.brief(tid)))

    def test_proceed_goes_on_and_is_a_decision_the_report_lists(self):
        tid, card = self.expired("proceed")
        self.assertIsNone(hitl.task_wait(self.brief(tid)))
        with open(os.path.join(self.p.dir, "decisions.md"), encoding="utf-8") as f:
            self.assertRegex(f.read(), rf"\[costly\] task goes on at the build stage with no answer to ask {card['id']}")

    def test_proceed_needs_the_setting_to_say_so_still(self):
        self.project(build={"mode": "ask", "timeout": 60, "on_timeout": "proceed", "channels": ["fake"]})
        tid = self.task()
        hitl.file_asks(self.p)
        self.project(build={"mode": "ask", "timeout": 60, "channels": ["fake"]})
        with self.later(120):
            hitl.file_asks(self.p)
        self.assertIsNotNone(hitl.task_wait(self.brief(tid)))


class Verbs(Waits):
    def hold(self, **more):
        with mock.patch.object(hitl, "agent_session", return_value="agent"):
            return hitl.stage_hold(self.p, "ship", [None], "ship", "sampo ship", **more)

    def test_a_yes_by_id_covers_one_run_of_exactly_this_commit(self):
        self.project(ship="ask")
        tip = {"pushed": "a" * 40, "base": "c" * 40}
        self.enterContext(mock.patch.object(hitl, "_pushed", side_effect=lambda p, sha, base: sha))
        held = self.hold(**tip)
        (card,) = hitl.pending_asks(self.p)
        self.assertIn(f"yes {card['id']}", held)
        self.assertIn("covers the end result", held)
        self.assertIn("covers the end result", self.fm("gate", "pending").stdout)
        self.typed(f"yes {card['id']}")
        self.assertIsNone(self.hold(**tip))
        self.assertIn("held:", self.hold(**tip), "a yes is spent by the run it let go on")
        (card,) = hitl.pending_asks(self.p)
        self.typed(f"yes {card['id']}")
        tip["pushed"] = "b" * 40
        self.assertIn("held:", self.hold(**tip), "a yes to one commit is none to the next")

    def test_a_yes_to_a_ship_is_about_what_is_pushed_and_not_where_main_stands(self):  # review of S-A6
        self.project(ship="ask")

        def git(*args):
            return subprocess.run(["git", "-C", self.repo, "-c", "user.name=t", "-c", "user.email=t@t", *args], check=True,
                                  capture_output=True, text=True).stdout.strip()

        def commit(name, text):
            with open(os.path.join(self.repo, name), "w", encoding="utf-8") as f:
                f.write(text)
            git("add", name)
            git("commit", "-q", "-m", f"{name} {text}")
            return git("rev-parse", "HEAD")
        def fetched(sha):  # any fetch of anybody's moves FETCH_HEAD: it says nothing about the remote's main
            git("branch", "-f", "theirs", sha)
            git("fetch", "-q", ".", "theirs")
        main = commit("base", "1")
        pushed = commit("feature", "a")
        fetched(pushed)
        self.assertIn("held:", self.hold(pushed=pushed, base=main))
        (card,) = hitl.pending_asks(self.p)
        self.typed(f"yes {card['id']}")
        git("checkout", "-q", "--detach", main)
        moved = commit("other", "somebody else's")  # main moves in another file, and the same change is picked onto it
        fetched(main)
        again = commit("feature", "a")
        self.assertNotEqual(pushed, again)
        self.assertIsNone(self.hold(pushed=again, base=moved), "the same change is what the yes was about")
        self.hold(pushed=again, base=moved)
        self.typed(f"yes {hitl.pending_asks(self.p)[0]['id']}")
        self.assertIn("held:", self.hold(pushed=commit("feature", "b"), base=moved), "another change is not")

        self.assertEqual(hitl._pushed(self.p, pushed, moved), "", "a commit that does not hold the remote's main is no push")

    def test_a_ship_that_can_not_say_what_it_pushes_onto_what_is_answered_at_the_terminal_only(self):  # security review of S-A6
        self.project(ship="ask")
        head = c.full_sha(subprocess.run(["git", "-C", self.repo, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()) or "a" * 40
        for more in ({}, {"pushed": head}, {"base": head}, {"pushed": head, "base": ""}, {"pushed": head, "base": "d" * 40}):
            with self.subTest(more):
                self.assertTrue(self.hold(**more).endswith("types yes at the prompt"))
                self.assertEqual(hitl.pending_asks(self.p), [])

    def test_a_yes_that_pushed_nothing_is_given_back(self):  # as the publish grant is
        self.project(ship="ask")
        self.enterContext(mock.patch.object(hitl, "_pushed", side_effect=lambda p, sha, base: sha))
        tip = {"pushed": "a" * 40, "base": "c" * 40}
        self.hold(**tip)
        self.typed(f"yes {hitl.pending_asks(self.p)[0]['id']}")
        self.assertIsNone(self.hold(**tip))
        hitl.give_back(self.p, "ship", [None], "ship")
        self.assertIsNone(self.hold(**tip))
        self.assertIn("held:", self.hold(**tip))
        with mock.patch.object(hitl, "_terminal_yes", return_value=True), mock.patch.object(hitl, "agent_session", return_value=""):
            self.assertIsNone(hitl.stage_hold(self.p, "ship", [None], "ship", "sampo ship", **tip))
        hitl.give_back(self.p, "ship", [None], "ship")
        self.assertIn("held:", self.hold(**tip), "a yes at the terminal was for that run, and an older one is not given back for it")

    def test_the_review_stage_leaves_a_lane_for_the_person(self):
        b = self.brief(self.task())
        self.assertEqual(hitl.review_wait(self.p, b, "a" * 40), "")
        self.project(review="ask")
        self.assertIn("the review stage asks", hitl.review_wait(self.p, b, "a" * 40, dry=True))
        self.assertEqual(hitl.pending_asks(self.p), [], "a preview files nothing")
        hitl.review_wait(self.p, b, "a" * 40)
        (card,) = hitl.pending_asks(self.p)
        self.typed(f"yes {card['id']}")
        self.assertEqual(hitl.review_wait(self.p, b, "a" * 40), "")
        self.assertEqual(hitl.review_wait(self.p, b, "a" * 40), "", "a fix round of the same tip is not asked about again")
        self.assertIn("asks", hitl.review_wait(self.p, b, "b" * 40))
        self.project(review="off")
        self.assertIn("waits for a hand accept", hitl.review_wait(self.p, b, "a" * 40))


class Rules(Waits):
    def test_always_answers_the_same_later_ask_and_nothing_larger(self):
        self.project(build="ask")
        first = self.task("S")
        (card,) = hitl.file_asks(self.p)
        self.assertIn("Saved as rule", self.typed(f"always {card['id']}"))
        self.assertIsNone(hitl.task_wait(self.brief(first)))
        second = self.task("S")
        self.assertIsNone(hitl.task_wait(self.brief(second)))
        b = self.brief(second)
        b.meta["tier"] = "M"
        self.assertIsNotNone(hitl.task_wait(b), "the rule reaches up to the tier it was given for")
        b.meta.update(tier="S", type="SECURITY")
        self.assertIsNotNone(hitl.task_wait(b))
        self.assertEqual(self.brief(first).meta.get("allow") or [], [], "a rule answers for no guard category")
        hitl.task_passed(self.p, self.brief(second))
        self.assertEqual([r["task"] for r in self.log("rule_answer")], [second])

    def test_ask_beats_allow_and_an_organization_only_tightens(self):
        self.project(build="ask")
        tid = self.task()
        (card,) = hitl.file_asks(self.p)
        self.typed(f"always {card['id']}")
        rule = {"effect": "ask", "stage": "build", "tool": "*", "types": None, "tier": None, "text": "always ask"}
        self.settings(org_rules=[rule])
        self.assertIsNotNone(hitl.task_wait(self.brief(self.task())), "the saved allow does not reach past it")
        self.project()
        self.settings(org_rules=[dict(rule, effect="allow")])
        self.project(build="ask")
        c.update_meta(self.p, stage_rules=[], stage_answers=[])
        self.assertIsNotNone(hitl.task_wait(self.brief(tid)), "an organization's allow frees nothing")
        self.settings(org_rules="broken")
        self.project()
        self.assertIsNotNone(hitl.task_wait(self.brief(tid)), "rules that can't be read ask")

    def test_the_twenty_first_rule_and_a_long_one_are_refused(self):
        meta, rule = {}, {"effect": "ask", "stage": "build", "tool": "*", "tier": None}
        for i in range(hitl.RULES_MAX):
            hitl._add_rule(meta, dict(rule, id=str(i), types=[f"K{i}"], text="x"))
        with self.assertRaises(c.PolicyError):
            hitl._add_rule(meta, dict(rule, id="more", types=["K99"], text="x"))
        with self.assertRaises(c.PolicyError):
            hitl._add_rule({}, dict(rule, id="long", types=None, text="x" * (hitl.RULE_CHARS + 1)))

    def test_a_rule_that_asks_is_dropped_by_a_person_only(self):
        args = SimpleNamespace(json=True)
        hitl._cmd_rules(args, self.p, ["ask", "build", "FIX", "M"])
        (rule,) = c.read_meta(self.p)["stage_rules"]
        self.assertEqual((rule["types"], rule["tier"], rule["effect"]), (["FIX"], "M", "ask"))
        with mock.patch.object(hitl, "agent_session", return_value="an agent"), self.assertRaises(c.PolicyError):
            hitl._cmd_rules(args, self.p, ["drop", rule["id"]])
        self.at_terminal()
        hitl._cmd_rules(args, self.p, ["drop", rule["id"]])
        self.assertEqual(c.read_meta(self.p)["stage_rules"], [])


class Replies(Waits):
    """T-10555: a signed reply over a paired channel. The code goes out over that channel alone."""

    KEY = b"reply-key-0123456789"

    def setUp(self):
        super().setUp()
        from sampo.connectors import fake, inbound, registry  # noqa: F401  registers the fake kind
        self.inbound, self.told, self.registry = inbound, [], registry
        salt = "ab" * 16
        registry.add(registry.store_path(self.p), "phone", "fake", config={"room": "mine"})
        c.update_meta(self.p, notify_to=[{"connector": "phone"}])
        c.update_meta(self.p, stage_replies={"phone": {"by": "hook", "salt": salt, "mark": inbound._mark(self.KEY, salt),
                                                       "settings": inbound.channel_mark(self.p, "phone"), "sender": "U1"}})
        self.enterContext(mock.patch.object(hitl, "_connector_deliver", side_effect=lambda p, name, text: self.told.append(text)))
        self.project(build={"mode": "ask", "channels": ["phone", "fake"]})
        self.tid = self.task()
        (self.card,) = hitl.file_asks(self.p)
        self.code = self.told[0].rsplit(" ", 1)[1].rstrip(".")

    def reply(self, key=None, listener="hook", **more):
        recv = self.inbound.Receiver(self.p, key or self.KEY, [], answers=["/ask"], listener=listener)
        return recv._reply("/ask", {"ask": self.card["id"], "code": self.code, "answer": "yes", "sender": "U1", **more})[0]

    def test_a_reply_from_another_sender_or_with_none_is_refused(self):  # review of S-A6
        self.assertEqual([self.reply(sender=s) for s in ("U2", None, "", ["U1"])], [401] * 4)
        self.assertIsNotNone(hitl.task_wait(self.brief(self.tid)))
        self.assertEqual(self.reply(), 200)

    def pair(self, **change):
        pairs = c.read_meta(self.p)["stage_replies"]
        c.update_meta(self.p, stage_replies={"phone": {k: v for k, v in {**pairs["phone"], **change}.items() if v is not None}} if change else {})

    def test_a_pair_that_ends_while_a_reply_is_read_takes_no_answer(self):  # security review of S-A6
        real, was = hitl.answer_reply, c.read_meta(self.p)["stage_replies"]
        for change in ({}, {"sender": "U9"}, {"at": "another pairing"}):
            with self.subTest(change):
                c.update_meta(self.p, stage_replies=was)

                def ends(*args, **kw):  # the person ends the pair, or pairs anew, after the listener looked and before the answer is taken
                    self.pair(**change)
                    return real(*args, **kw)
                with mock.patch.object(hitl, "answer_reply", side_effect=ends):
                    self.assertEqual(self.reply(), 409)
                self.assertIsNotNone(hitl.task_wait(self.brief(self.tid)))
        looks, pair_of = [], self.inbound.pair_of

        def once(p, name):  # the pair is there at the first look only
            looks.append(name)
            return pair_of(p, name) if len(looks) == 1 else None
        c.update_meta(self.p, stage_replies=was)
        with mock.patch.object(self.inbound, "pair_of", side_effect=once):
            self.assertIn(self.reply(sender="U2"), (401, 409))
        self.assertIsNotNone(hitl.task_wait(self.brief(self.tid)))

    def test_a_pair_that_names_no_sender_by_choice_is_not_one_that_lacks_the_key(self):  # security review of S-A6
        self.pair(sender=None)
        self.assertEqual(self.reply(), 409, "a pair that says nothing about the sender is no pair")
        self.assertIsNotNone(hitl.task_wait(self.brief(self.tid)))
        self.pair(sender="")
        self.assertEqual(self.reply(sender="anybody"), 200, "the person said that this service names none")

    def test_a_channel_set_up_again_under_its_name_answers_nothing(self):  # review of S-A6
        path = self.registry.store_path(self.p)
        with open(path, encoding="utf-8") as f:
            store = json.load(f)
        store["connectors"]["phone"]["config"]["room"] = "a room of somebody else"
        with open(path, "w", encoding="utf-8") as f:
            json.dump(store, f)
        self.assertEqual(self.reply(), 409)
        self.assertFalse(hitl.channel_status(self.p, "phone")["accepts_approval"])
        self.task()
        self.told.clear()
        hitl.file_asks(self.p)
        self.assertEqual(len(self.told), 1)
        self.assertNotIn("with code", self.told[0], "the new room gets no code")

    def test_the_pairing_says_who_will_answer_and_asks_for_the_sender(self):  # review of S-A6
        from sampo import cli
        self.at_terminal()
        args = SimpleNamespace(project=self.p.slug, json=False)
        self.registry.add(self.registry.store_path(self.p), "hook", "fake", secret_refs=("HOOK_KEY",))
        self.enterContext(mock.patch.dict(os.environ, HOOK_KEY="hook-key-0123456789"))
        with self.assertRaises(cli.UsageError) as e:
            self.inbound.cmd_answers(args, ["phone", "--by", "hook"])
        self.assertIn("--sender", str(e.exception))
        for words, said in ((["--sender", "U1"], "only a reply the relay marks as sent by U1; it must take that from the service"),
                            (["--no-sender"], "whoever can read phone")):
            with mock.patch.object(cli, "out") as out:
                self.inbound.cmd_answers(args, ["phone", "--by", "hook", *words])
            self.assertIn(said, out.call_args.args[2])
            self.assertIn("lands and ships included", out.call_args.args[2])

    def test_a_reply_needs_the_code_and_the_pairs_own_key(self):
        self.assertNotIn(self.code, self.sent[0], "another channel never sees the code")
        self.assertNotIn(self.code, json.dumps(c.read_meta(self.p)), "only its hash is kept")
        self.assertNotIn(self.code, json.dumps(c.ledger_events(self.p, ["ask_sent", "ask_opened"])))
        self.assertEqual(self.reply(key=b"a key an agent made up"), 409)
        self.assertEqual(self.reply(listener="other"), 409)
        self.assertEqual(self.reply(code="0" * 16), 409)
        self.assertEqual(self.reply(answer="always"), 400)
        self.assertIsNotNone(hitl.task_wait(self.brief(self.tid)))
        self.assertEqual(self.reply(), 200)
        self.assertIsNone(hitl.task_wait(self.brief(self.tid)))
        self.assertEqual(self.reply(answer="no"), 409, "a code works once")
        self.assertEqual(self.log("answered")[-1]["by"], "reply over phone")

    def test_wrong_codes_end_the_replies_and_leave_the_ask_open(self):
        for _ in range(hitl.REPLY_TRIES):
            self.assertEqual(self.reply(code="0" * 16), 409)
        self.assertEqual(self.reply(), 409)
        self.assertEqual(len(hitl.pending_asks(self.p)), 1)

    def test_a_reply_ends_an_absence_and_is_the_person_heard(self):
        with c.lock(self.p.dir):
            meta = c.read_meta(self.p)
            meta["stage_absent"] = time.time()
            c.write_meta(self.p, meta)
        self.assertEqual(self.reply(), 200)
        self.assertNotIn("stage_absent", c.read_meta(self.p))
        self.assertAlmostEqual(hitl.last_heard(self.p), time.time(), delta=30)

    def test_the_plan_of_a_large_task_is_never_answered_over_a_channel(self):
        self.project(plan={"mode": "ask", "channels": ["phone"]})
        c.update_meta(self.p, pending_asks=[])
        b = self.brief(self.tid)
        b.meta["tier"] = "L"
        c.save_brief(self.p, b)
        self.told.clear()
        (card,) = hitl.file_asks(self.p)
        self.assertEqual((card["stage"], hitl.pending_asks(self.p)[0]["reply"]), ("plan", {}))
        self.assertNotIn("with code", self.told[0], "it is told there, and answered elsewhere")
        meta = c.read_meta(self.p)  # even a code that somehow stood on the card opens nothing
        meta["pending_asks"][0]["reply"] = {"phone": hitl._token_hash("f" * 16)}
        c.write_meta(self.p, meta)
        self.card = card
        self.assertEqual(self.reply(code="f" * 16), 409)
        self.assertFalse(self.brief(self.tid).meta.get("approved"))
        self.typed(f"yes {card['id']}")
        self.assertTrue(self.brief(self.tid).meta.get("approved"), "the person's own prompt approves it")

    def test_only_a_person_at_a_terminal_pairs_a_channel(self):
        with mock.patch.object(hitl, "agent_session", return_value="an agent"), self.assertRaises(c.PolicyError):
            self.inbound.cmd_answers(SimpleNamespace(project=self.p.slug, json=True), ["phone", "--by", "hook", "--sender", "U1"])


class PairedForReal(Waits):
    """The whole way, with no stub between: a person pairs a connector, the ask goes out through the gateway, and a signed POST to
    the listener answers it."""

    def test_pair_send_and_answer_over_http(self):
        import hashlib
        import hmac
        import http.client
        from sampo.connectors import fake, gateway, inbound, perms, registry
        path, key, args = registry.store_path(self.p), "hook-key-0123456789", SimpleNamespace(project=self.p.slug, json=True)
        self.enterContext(mock.patch.dict(os.environ, HOOK_KEY=key))
        fake.reset()
        registry.add(path, "phone", "fake", config={"mode.send": "auto"})
        registry.add(path, "hook", "fake", secret_refs=("HOOK_KEY",))
        perms.set_rule(path, "phone", "allow", "send", "role:notify")
        self.at_terminal()
        with self.assertRaises(registry.ConnectorError):
            inbound.cmd_answers(args, ["phone", "--by", "hook", "--sender", "U1"])  # it gets no run messages yet
        c.update_meta(self.p, notify_to=[{"connector": "phone", "action": "send", "param": "text", "args": {"to": "me"}}])
        inbound.cmd_answers(args, ["phone", "--by", "hook", "--sender", "U1"])
        self.assertNotIn(key, json.dumps(c.read_meta(self.p)))
        self.project(build={"mode": "ask", "channels": ["phone"]})
        tid = self.task()
        with mock.patch.object(gateway, "call", wraps=gateway.call) as call:
            (card,) = hitl.file_asks(self.p)
        self.assertEqual(self.log("sent")[-1]["detail"], "told over phone")
        code = call.call_args.args[3]["text"].rsplit(" ", 1)[1].rstrip(".")
        srv = inbound.serve(inbound.Receiver(self.p, key.encode(), [], answers=["/ask"], listener="hook"))
        self.addCleanup(srv.server_close)
        self.addCleanup(srv.shutdown)

        def post(signing):
            body, stamp = json.dumps({"ask": card["id"], "code": code, "answer": "yes", "sender": "U1"}).encode(), str(int(time.time()))
            mac = hmac.new(signing.encode(), f"{stamp}./ask.".encode() + body, hashlib.sha256).hexdigest()
            conn = http.client.HTTPConnection("127.0.0.1", srv.server_port, timeout=10)
            self.addCleanup(conn.close)
            conn.request("POST", "/ask", body=body, headers={"X-Sampo-Timestamp": stamp, "X-Sampo-Signature": f"sha256={mac}"})
            return conn.getresponse().status
        self.assertEqual(post("another key"), 401)
        self.assertIsNotNone(hitl.task_wait(self.brief(tid)))
        self.assertEqual(post(key), 200)
        self.assertIsNone(hitl.task_wait(self.brief(tid)))
        inbound.cmd_answers(args, ["phone", "--off"])
        self.assertEqual(inbound.paired(self.p, "hook", key.encode()), {})


class ActionLog(Waits):
    def test_the_log_shows_what_was_asked_answered_and_held_with_who_decided(self):
        self.project(build={"mode": "ask", "channels": ["fake"]})
        tid = self.task()
        (card,) = hitl.file_asks(self.p)
        self.typed(f"yes {card['id']}")
        c.log_event(self.p, "ask_answered", data={"q": "a question of sampo decide", "a": "no"})
        c.log_event(self.p, "connector_call", data={"status": "draft", "connector": "mail", "action": "send", "call": "c1", "actor": "task:T-1"})
        c.log_event(self.p, "connector_call", data={"status": "done", "connector": "mail", "action": "list"})
        rows = hitl.action_log(self.p)
        self.assertEqual([r["what"] for r in rows], ["opened", "sent", "answered", "draft"])
        self.assertEqual([(r["task"], r["id"]) for r in rows[:3]], [(tid, card["id"])] * 3)
        self.assertEqual((rows[2]["by"], rows[3]["detail"]), ("typed prompt", "mail.send"))
        self.assertEqual(hitl.action_log(self.p, 1), rows[-1:])

    def test_a_channel_that_failed_three_times_in_a_row_is_named(self):
        def sent(ok):
            c.log_event(self.p, "ask_sent", data={"stage": "build", "sent": ["x"] if ok else [], "failed": {} if ok else {"x": "down"}})
        for ok in (False, True, False, False):
            sent(ok)
        self.assertEqual(hitl.health(self.p)["channels"], {})
        sent(False)
        self.assertEqual(hitl.health(self.p)["channels"], {"x": 3})
        from sampo import doctor
        self.assertEqual(doctor.check_gate([self.p]).status, "WARN")
