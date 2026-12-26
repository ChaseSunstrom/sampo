"""T-4169: the agent thinks the problem through before the user has to. The steer meter's rows say which roots (R1..R8)
cost the most avoidable steers; plugin/data/thoughts.json holds one short question per root at each moment (a request,
a task's finish, an idle stop, a decision); the question for the worst roots is shown at that moment, a ledger event
says it was, and the meter's rate before and after the first firing says whether it helped. No model is called.
Rows are written as the meter books them (steers.jsonl)."""
import datetime
import getpass
import json
import os
from unittest import mock

from helpers import ForemanTestCase, git_repo
from test_hooks import HookCase

from sampo import core as c
from sampo import steerrecur as sr
from sampo import thoughts as th

FIX = {  # a fixture: every root has a question at every moment, the default order is R7, R1, R8
    "default": ["R7", "R1", "R8"],
    "prefix": {"request": "Start:", "finish": "Finish:", "idle": "Idle:", "decide": "Decide:"},
    "questions": {f"R{i}": {m: f"Q{i} {m}?" for m in ("request", "finish", "idle", "decide")} for i in range(1, 9)},
}


def stamp(days=0.0, hours=0.0):
    t = c.clock() - datetime.timedelta(days=days, hours=hours)
    return t.strftime("%Y-%m-%dT%H:%M:%SZ")


class Rows(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        self.n = 0

    def book(self, root=None, days=1.0, p=None, n=1):
        """n rows as the meter books them: avoidable under `root`, or read and not avoidable when root is None."""
        for _ in range(n):
            self.n += 1
            r = {"session": "s1", "uuid": f"u{self.n}", "at": stamp(days=days, hours=self.n * 0.001), "model": "fake",
                 "text": f"message number {self.n} about something", "kind": "steer" if root else "other",
                 "avoidable": bool(root), "root": root or "none", "missed_thought": f"check {self.n}",
                 "why": "it said done", "concern": f"concern {self.n}", "surface": "the page"}
            c.append_line(os.path.join((p or self.p).dir, "steers.jsonl"), json.dumps(r))

    def fill(self, n=20, p=None):
        self.book(None, days=7, p=p, n=n)  # read and not avoidable, older than any firing a test makes (4 days ago)

    def fire(self, root, n=1, days=0.0, moment="finish"):
        for i in range(n):
            c.log_event(self.p, "thought", data={"moment": moment, "root": root}, ts=stamp(days=days, hours=i * 0.001))

    def pick(self, moment="finish", p=None):
        with mock.patch.object(th, "data", return_value=FIX):
            return th.pick(p or self.p, moment)


class Pick(Rows):
    def test_pick_the_roots_with_the_most_avoidable_steers_come_first_and_at_most_two(self):
        self.fill(20)
        self.book("R2", n=5)
        self.book("R4", n=3)
        self.book("R1", n=1)
        self.assertEqual(self.pick(), [("R2", "Q2 finish?"), ("R4", "Q4 finish?")])

    def test_pick_a_tie_goes_by_the_default_order(self):
        self.fill(20)
        self.book("R8", n=2)
        self.book("R1", n=2)
        self.assertEqual([r for r, _ in self.pick()], ["R1", "R8"])

    def test_pick_with_zero_rows_is_the_fixed_default_order(self):
        self.assertEqual([r for r, _ in self.pick("request")], ["R7", "R1"])
        self.assertEqual([r for r, _ in self.pick("decide")], ["R7", "R1"])

    def test_pick_a_default_root_with_no_question_at_the_moment_is_skipped(self):
        fix = json.loads(json.dumps(FIX))
        del fix["questions"]["R7"]["idle"]
        with mock.patch.object(th, "data", return_value=fix):
            self.assertEqual([r for r, _ in th.pick(self.p, "idle")], ["R1", "R8"])

    def test_pick_never_asks_for_a_root_with_no_data_and_no_default(self):
        self.fill(20)
        self.book("R2", n=1)
        got = [r for r, _ in self.pick()]
        self.assertEqual(got, ["R2", "R7"])  # R2 has data; R7 is the first default; R3..R6 have neither
        fix = dict(FIX, default=[])
        with mock.patch.object(th, "data", return_value=fix):
            self.assertEqual([r for r, _ in th.pick(self.p, "finish")], ["R2"])
        self.assertEqual(th.pick(self.p, "no-such-moment"), [])

    def test_pick_a_root_without_any_question_is_never_returned_even_with_data(self):
        self.fill(20)
        self.book("R3", n=4)
        fix = json.loads(json.dumps(FIX))
        del fix["questions"]["R3"]
        with mock.patch.object(th, "data", return_value=fix):
            self.assertEqual([r for r, _ in th.pick(self.p, "finish")], ["R7", "R1"])

    def test_pick_a_project_with_under_20_read_rows_uses_every_projects_rows(self):
        other = c.init_project(git_repo(self.tmp, "other"))
        self.fill(30, p=other)
        self.book("R8", n=9, p=other)
        self.book("R5", n=4, p=other)
        self.fill(5)
        self.book("R1", n=3)  # 8 read rows here: under 20
        self.assertEqual([r for r, _ in self.pick()], ["R8", "R5"])

    def test_pick_a_project_with_20_read_rows_uses_its_own(self):
        other = c.init_project(git_repo(self.tmp, "other"))
        self.fill(30, p=other)
        self.book("R8", n=9, p=other)
        self.fill(17)
        self.book("R1", n=3)  # exactly 20 read rows
        self.assertEqual([r for r, _ in self.pick()], ["R1", "R7"])

    def test_pick_unread_rows_and_rows_older_than_the_window_do_not_count(self):
        self.fill(20)
        self.book("R2", days=90, n=6)
        c.append_line(os.path.join(self.p.dir, "steers.jsonl"), json.dumps(
            {"session": "s1", "uuid": "unread", "at": stamp(days=1), "unread": True, "text": "x y z"}))
        self.assertEqual([r for r, _ in self.pick()], ["R7", "R1"])

    def test_pick_a_torn_book_or_marks_file_asks_the_defaults_and_never_raises(self):
        c.append_line(os.path.join(self.p.dir, "steers.jsonl"), "{not json")
        with open(os.path.join(self.p.dir, "thoughts-marks.json"), "w") as f:
            f.write("[[[")
        self.assertEqual([r for r, _ in self.pick()], ["R7", "R1"])


class Prompt(HookCase):
    REQUEST = "add a --verbose flag to the export command"

    def setUp(self):
        super().setUp()
        self.fm("init")

    def line(self, prompt, env=None):
        ctx = self.ctx_of(self.hook("UserPromptSubmit", {"prompt": prompt, "session_id": "s1"}, env=env))
        got = [x for x in ctx.split("\n") if x.startswith(th.LEAD)]
        self.assertLessEqual(len(got), 1, ctx)
        return got[0] if got else None

    def test_prompt_a_request_gets_one_line_of_at_most_300_characters_with_its_questions(self):
        got = self.line(self.REQUEST)
        self.assertIsNotNone(got)
        self.assertLessEqual(len(got), 300)
        for _, q in th.pick(self.project(), "request"):
            self.assertIn(q, got)
        self.assertEqual(got, th.line(self.project(), "request", fire=False))

    def test_prompt_the_line_is_not_cut_by_the_context_budget_and_comes_before_an_outline(self):
        ctx = self.ctx_of(self.hook("UserPromptSubmit", {"prompt": self.REQUEST, "session_id": "s1"}))
        self.assertTrue(ctx.rstrip().endswith(th.line(self.project(), "request", fire=False)), ctx)

    def test_prompt_a_request_in_plain_words_gets_one_too(self):
        self.assertIsNotNone(self.line("the export should also include the dates of every row we have"))

    def test_prompt_none_for_an_urge_chat_a_question_a_slash_command_or_a_pasted_log(self):
        for text in ("continue", "keep going please", "thanks, that looks good", "hello there", "how does the cache work?",
                     "yes please do that for me and then go on with the next one", "/sampo:help add a flag",
                     "<pasted_content>2026-01-01 ERROR add a retry to the fetch\n" * 3 + "</pasted_content>",
                     "\n".join("2026-01-01 12:00:%02d ERROR add retry in fetch" % i for i in range(30)),
                     ""):
            self.assertIsNone(self.line(text), text[:40])

    def test_prompt_a_correction_is_a_steer_not_a_request(self):
        self.assertIsNone(self.line("no, that is not what I asked for, change it back to how it was"))

    def test_prompt_a_headless_run_shows_the_same_line(self):
        plain = self.line(self.REQUEST)
        self.assertEqual(self.line(self.REQUEST, env=self.HEADLESS), plain)

    def test_prompt_the_line_calls_no_model(self):
        import sampo.steermeter as sm
        with mock.patch.object(sm, "_ask", side_effect=AssertionError("a model was asked")), \
                mock.patch("subprocess.Popen", side_effect=AssertionError("a process was started")):
            self.assertTrue(th.line(self.project(), "request"))
        src = open(th.__file__, encoding="utf-8").read()
        self.assertNotRegex(src, r"subprocess|urllib|socket|_ask\(|http")

    HEADLESS = {"CLAUDE_CODE_ENTRYPOINT": "sdk-cli", "FOREMAN_BENCH": "1"}


class Moments(HookCase):
    def setUp(self):
        super().setUp()
        self.fm("init")

    def thought_events(self):
        return [e for e in c.ledger_events(self.project(), kinds=["thought"])]

    def finish(self, env=None):
        tid = self.fm_json("task", "new", "Tidy one", "--type", "CLEAN", "--tier", "S", "--step", "Fix it and check it")["id"]
        return self.fm("task", "auto", tid, "--step", "1", "--run", "true", "--audit", "self: checked", env=env)

    def test_moments_a_task_finish_carries_its_moments_line(self):
        want = th.line(self.project(), "finish", fire=False)
        self.assertTrue(want.startswith(th.LEAD))
        self.assertIn(want, self.finish().stdout)

    def test_moments_a_decision_carries_its_moments_line(self):
        want = th.line(self.project(), "decide", fire=False)
        out = self.fm("decide", "use the plain way", "--why", "it is simple").stdout
        self.assertIn("Decision recorded", out)
        self.assertIn(want, out)

    def test_moments_the_json_form_of_a_decision_stays_one_json_document(self):
        j = json.loads(self.fm("decide", "use the plain way", "--why", "it is simple", "--json").stdout)
        self.assertEqual(j["decision"], "use the plain way")
        self.assertEqual(j.get("thought"), th.line(self.project(), "decide", fire=False))

    def test_moments_the_idle_stop_message_carries_its_moments_line(self):
        self.task()
        self.fm("drive", "off")
        out = json.loads(self.hook("Stop", {"last_assistant_message": "Paused here.", "session_id": "s1"}).stdout)
        self.assertIsNone(out.get("decision"))
        self.assertIn(th.line(self.project(), "idle", fire=False), out.get("systemMessage", ""))

    def test_moments_a_stop_the_drive_nudges_or_one_waiting_on_background_work_carries_none(self):
        self.task()
        self.fm("drive", "on")
        out = json.loads(self.hook("Stop", {"last_assistant_message": "Paused here.", "session_id": "s1"}).stdout)
        self.assertEqual(out.get("decision"), "block")
        self.assertNotIn(th.LEAD, json.dumps(out))
        self.assertEqual(self.thought_events(), [])

    def test_moments_a_headless_run_shows_the_same_lines_as_the_plugin(self):
        head = {"CLAUDE_CODE_ENTRYPOINT": "sdk-cli"}
        want = th.line(self.project(), "decide", fire=False)
        self.assertIn(want, self.fm("decide", "use the plain way", "--why", "it is simple", env=head).stdout)
        want = th.line(self.project(), "finish", fire=False)
        self.assertIn(want, self.finish(env=head).stdout)

    def test_moments_no_line_when_there_is_no_question_for_the_moment(self):
        fix = dict(FIX, questions={})
        with mock.patch.object(th, "data", return_value=fix):
            self.assertEqual(th.line(self.project(), "finish"), "")
            self.assertEqual(th.line(self.project(), "nowhere"), "")
        self.assertEqual(self.thought_events(), [])

    def test_moments_each_firing_writes_a_thought_event_with_its_moment_and_root(self):
        self.fm("decide", "use the plain way", "--why", "it is simple")
        got = [(e["data"]["moment"], e["data"]["root"]) for e in self.thought_events()]
        self.assertEqual(got, [("decide", r) for r, _ in th.pick(self.project(), "decide")])
        self.assertTrue(got)

    def test_moments_a_ledger_that_cannot_be_written_still_gives_the_line(self):
        with mock.patch.object(c, "log_event", side_effect=OSError("disk full")):
            self.assertTrue(th.line(self.project(), "finish"))


class Measure(Rows):
    def test_measure_the_verb_gives_per_root_firings_and_the_rate_before_and_after_with_p(self):
        self.book("R7", days=6, n=12)  # before the first firing: 12 of 30 read
        self.fill(18)
        self.fire("R7", n=12, days=4)
        self.book("R7", days=1, n=2)    # after: 2 of 30
        self.book(None, days=1, n=28)
        j = json.loads(self.fm("thoughts", "--json").stdout)
        r = j["roots"]["R7"]
        self.assertEqual(r["firings"], 12)
        self.assertEqual((r["before"]["avoidable"], r["after"]["avoidable"]), (12, 2))
        self.assertLess(r["diff"], 0)
        self.assertLess(r["p"], 0.05)
        self.assertFalse(r["marked"])
        self.assertEqual(set(r), {"firings", "first", "before", "after", "diff", "p", "marked"})
        self.assertNotIn("R1", j["roots"])  # a root never shown has no firings to measure
        self.assertIn("firings", self.fm("thoughts").stdout)

    def test_measure_a_root_whose_rate_did_not_fall_after_enough_firings_is_marked_and_rotated_out(self):
        self.book("R7", days=6, n=3)
        self.fill(27, )
        self.fire("R7", n=th.MIN_FIRINGS, days=4)
        self.book("R7", days=1, n=9)  # up, not down
        self.book(None, days=1, n=21)
        self.book("R2", days=1, n=2)
        self.assertEqual([r for r, _ in self.pick()][:1], ["R7"])  # the most steers, until it is measured
        self.assertEqual(th.learn(self.p), ["R7"])
        self.assertEqual([r for r, _ in self.pick()], ["R2", "R1"])  # R7 gives its place to the next
        self.assertTrue(json.loads(self.fm("thoughts", "--json").stdout)["roots"]["R7"]["marked"])

    def test_measure_a_rate_that_fell_is_not_marked_and_few_firings_are_never_marked(self):
        self.book("R7", days=6, n=9)
        self.fill(21)
        self.fire("R7", n=th.MIN_FIRINGS, days=4)
        self.book("R7", days=1, n=1)
        self.book(None, days=1, n=29)
        self.book("R1", days=6, n=1)
        self.fire("R1", n=th.MIN_FIRINGS - 1, days=4)  # one short
        self.book("R1", days=1, n=9)
        self.assertEqual(th.learn(self.p), [])

    def test_measure_a_mark_is_lifted_when_the_rate_falls_later(self):
        self.book("R7", days=6, n=3)
        self.fill(27)
        self.fire("R7", n=th.MIN_FIRINGS, days=4)
        self.book("R7", days=1, n=9)
        self.assertEqual(th.learn(self.p), ["R7"])
        self.book(None, days=0.5, n=300)  # a long calm stretch: the rate after is under the rate before
        self.assertEqual(th.learn(self.p), [])

    def test_measure_the_tick_learns_and_a_failure_is_logged_not_raised(self):
        self.book("R7", days=6, n=3)
        self.fill(27)
        self.fire("R7", n=th.MIN_FIRINGS, days=4)
        self.book("R7", days=1, n=9)
        self.assertEqual(th.safe_learn(self.p), ["R7"])
        with mock.patch.object(th, "learn", side_effect=ValueError("boom")):
            self.assertEqual(th.safe_learn(self.p), [])
        with open(os.path.join(c.state_dir(), "logs", "hooks.log")) as f:
            self.assertIn("thoughts.learn", f.read())

    def test_measure_the_weights_are_read_from_one_small_file_the_tick_refreshes(self):
        """The prompt hook's path: a second line reads no steer book, a new book counts after the tick or WEIGHTS_TTL."""
        self.book("R7", n=20)
        self.assertEqual(self.pick()[0][0], "R7")
        with mock.patch("sampo.steermeter.rows", side_effect=AssertionError("a book was read")):
            self.assertEqual(self.pick()[0][0], "R7")
        self.book("R6", n=30)
        self.assertEqual(self.pick()[0][0], "R7")  # still the cached counts
        th.safe_learn(self.p)
        self.assertEqual(self.pick()[0][0], "R6")
        self.book("R5", n=40)
        later = c.clock().timestamp() + th.WEIGHTS_TTL + 60
        with mock.patch.object(th.c, "clock", return_value=th.c.clock().fromtimestamp(later, th.c.clock().tzinfo)):
            self.assertEqual(self.pick()[0][0], "R5")
        with open(os.path.join(self.p.dir, th.WEIGHTS), "w") as f:
            f.write("{torn")
        self.assertEqual(self.pick()[0][0], "R5")  # a torn file is read again from the books

    def test_measure_the_meter_tick_runs_it(self):
        self.book("R7", days=6, n=3)
        self.fill(27)
        self.fire("R7", n=th.MIN_FIRINGS, days=4)
        self.book("R7", days=1, n=9)
        self.fm("steers", "--tick", "--json", env={"FOREMAN_NO_BACKGROUND": "1"}, check=False)
        with open(os.path.join(self.p.dir, "thoughts-marks.json")) as f:
            self.assertEqual(json.load(f)["marked"], ["R7"])

    def test_measure_no_data_gives_an_empty_report(self):
        j = json.loads(self.fm("thoughts", "--json").stdout)
        self.assertEqual(j["roots"], {})
        self.assertEqual(j["marked"], [])
        self.assertIn("No thought", self.fm("thoughts").stdout)


class Data(Rows):
    def test_data_the_shipped_questions_hold_no_personal_text(self):
        d = th.data()
        texts = [t for qs in d["questions"].values() for t in qs.values()] + list(d["prefix"].values())
        me = {getpass.getuser(), os.path.basename(os.path.expanduser("~"))} - {"", "root"}
        for t in texts:
            self.assertEqual(c.redact(t), t, t)
            self.assertNotRegex(t, r"(?i)https?://|@\w|/home/|/Users/|\\\\|[\w.-]+\.(com|net|org|io)\b|\d{3,}", t)
            for name in me:
                self.assertNotIn(name.lower(), t.lower())
            self.assertLessEqual(len(t), 120, t)
        self.assertTrue(texts)

    def test_data_the_file_travels_with_the_plugin_and_is_read_from_it(self):
        want = os.path.join(c.PLUGIN_ROOT, "data", "thoughts.json")
        self.assertTrue(os.path.isfile(want))
        self.assertEqual(os.path.realpath(th.DATA), os.path.realpath(want))
        with open(want, encoding="utf-8") as f:
            self.assertEqual(th.data(), json.load(f))

    def test_data_a_missing_or_torn_file_gives_no_questions_and_never_raises(self):
        with mock.patch.object(th, "DATA", os.path.join(self.tmp, "nowhere.json")):
            self.assertEqual(th.pick(self.p, "finish"), [])
            self.assertEqual(th.line(self.p, "finish"), "")
        bad = os.path.join(self.tmp, "bad.json")
        with open(bad, "w") as f:
            f.write('{"questions": ["x"], "default": 3}')
        with mock.patch.object(th, "DATA", bad):
            self.assertEqual(th.line(self.p, "finish"), "")

    def test_data_a_firing_is_listed_in_the_recurrence_filers_task_for_its_own_root_only(self):
        for d in (1, 2, 3):
            self.book("R7", days=d)
        self.fire("R7", moment="finish")
        self.fire("R2", moment="request")
        (g,) = sr.tick(self.p)
        raw = next(b for b in c.load_briefs(self.p) if b.id == g["task"]).section("Raw request")
        self.assertIn('"moment": "finish"', raw)
        self.assertIn('"root": "R7"', raw)
        self.assertNotIn('"moment": "request"', raw)

    def test_data_every_root_names_the_thought_kind_with_its_own_root(self):
        specs = sr.mechanisms()["roots"]
        for rid, spec in specs.items():
            self.assertIn("thought", spec["kinds"], rid)
            self.assertEqual(spec["kind_match"], {"thought": {"root": rid}}, rid)


class Coverage(ForemanTestCase):
    def test_coverage_every_root_in_the_roots_file_has_a_question_at_some_moment(self):
        from sampo import steermeter as sm
        d = th.data()
        for rid in sm.roots():
            self.assertTrue(any(d["questions"].get(rid, {}).values()), f"{rid} has no question")

    def test_coverage_every_moment_has_a_prefix_and_a_question_and_every_question_names_a_known_one(self):
        d = th.data()
        for m in th.MOMENTS:
            self.assertIn(m, d["prefix"])
            self.assertTrue(any(m in qs for qs in d["questions"].values()), m)
        for rid, qs in d["questions"].items():
            self.assertLessEqual(set(qs), set(th.MOMENTS), rid)
        self.assertLessEqual(set(d["default"]), set(d["questions"]))

    def test_coverage_the_longest_line_the_data_can_make_fits_300_characters(self):
        d = th.data()
        for m in th.MOMENTS:
            qs = sorted((q[m] for q in d["questions"].values() if m in q), key=len, reverse=True)[:th.MAX_QUESTIONS]
            self.assertLessEqual(len(d["prefix"][m] + " " + " ".join(qs)), 300, m)
        self.assertEqual(th.MAX_QUESTIONS, 2)

    def test_coverage_the_rules_text_is_unchanged_in_size(self):
        with open(c.rules_path(c.PLUGIN_ROOT), encoding="utf-8") as f:
            self.assertLessEqual(len(f.read()), 6400)
