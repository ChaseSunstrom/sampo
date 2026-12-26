"""Live knobs can only reduce concurrency and spend. Blocked exam steps stay blocked."""
from unittest import mock

from test_kalevala_inputs import GenerationCase
from helpers import read_text
from sampo import budget, core as c, kalevala as k, kalevala_setups as setups, kalevala_stack as stack, rune


class DepthRun(GenerationCase):
    SEED = {"kind": "ok", "stage": "seed", "action": "seed", "gen": 1, "command": "fm genesis seed 1"}

    def adopt(self, width):
        knobs = {"k": width, "share": .2, "caps_max": 10, "stage_model": "haiku"}
        setups.adopt(self.p, 1, setups.make(knobs, parent=setups.live(self.p, 1)["id"]), "test constraints")

    def test_knobs_hold_inside_machine_limits_and_do_not_authorize_a_blocked_command(self):
        blocked = {"kind": "blocked", "stage": "exam", "command": "fm exam run r1 --agent foreman"}
        with mock.patch.object(rune, "step", return_value=blocked):
            self.assertEqual(k._stage(self.p, "memory"), blocked)
        self.assertEqual(k.share(self.p), k.share())
        self.adopt(2)
        self.assertEqual(k.share(self.p), budget.effective()[0]["day"] * .2)
        with mock.patch.object(rune, "step", return_value=blocked):
            st = k._stage(self.p, "memory")
            self.assertIn("--model haiku", st["command"])
            self.assertIsNone(k.job_argv("memory", st, self.p))
            self.assertIsNone(k.session_argv("memory", st, self.p))
        for i in range(14):
            c.log_event(self.p, "task_done", task=f"T-{i+10}", data={"areas": ["memory"]})
        k.gen(self.p)
        pack = read_text(k._caps_path(self.p, "memory"))
        self.assertEqual(pack.count("- T-"), 10)
        self.assertIn("T-23", pack)
        self.assertNotIn("T-10", pack)
        with mock.patch.object(rune, "step", return_value=self.SEED), mock.patch.object(k, "_slots", return_value=1):
            jobs = mock.Mock(return_value=0)
            out = k.step(self.p, runner=jobs)
        self.assertEqual(out["k"], 1)
        self.assertEqual(jobs.call_count, 1)

    @mock.patch.object(rune, "step", return_value=SEED)
    def test_cap_and_stack_deadline_after_real_round_only(self, _step):
        self.adopt(1)
        with mock.patch.object(stack, "tick", return_value=[]) as tick, mock.patch.object(k, "_slots", return_value=5):
            jobs = mock.Mock(return_value=0)
            k.step(self.p, runner=jobs)
            self.assertEqual(jobs.call_count, 1)
            tick.assert_not_called()
            k.start(self.p, depth=3)
            result = k.step(self.p, runner=jobs, deadline=123456)
            self.assertEqual(tick.call_count, 1)
            self.assertEqual(tick.call_args[0][1], result["rounds"])
            self.assertEqual(tick.call_args.kwargs["deadline"], 123456)
            self.assertEqual(tick.call_args.kwargs["base"], k.share(self.p))

    def test_single_level_stays_single(self):
        m = k.load(self.p)
        m.update(depth=1, towers={"memory": m["towers"]["memory"]})
        k._save(self.p, m)
        with mock.patch.object(stack, "tick", side_effect=AssertionError):
            k.step(self.p, runner=lambda *a: 0)
            k.step(self.p, dry_run=True)

    def test_status_and_read_only_projection_by_level(self):
        k.start(self.p, depth=4)
        for sid in ("session-one", "session-two"):
            with mock.patch.object(c, "session_id", return_value=sid):
                k.step(self.p, k=1, runner=lambda *a: 0)
        from sampo import kalevala_journal
        kalevala_journal.mark_compaction(self.p, "session-one")
        c.log_event(self.p, "checkpoint", session="unrelated", data={"auto": True})
        old = k.load(self.p)
        status = self.fm("kalevala", "status").stdout
        self.assertIn("2 sessions", status)
        self.assertIn("1 compaction", status)
        projection = self.fm("kalevala", "step", "--dry-run").stdout
        for level in range(1, 5):
            self.assertIn(f"level {level}", status)
            self.assertIn(f"level {level}", projection)
        for word in ("Claude", "GPU hours", "wall"):
            self.assertEqual(projection.count(word), 4)
        self.assertEqual(k.load(self.p), old)
        self.assertEqual(stack.journal(self.p), [])
