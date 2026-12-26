"""T-4481: sampo code near its clock. A model told to finish answers each remaining step with a `done` that changed
nothing; the run stops at the first such step as out of time (resumable), naming the steps left, instead of taking each
as a finished step."""
import time

from test_code import CodeCase

from sampo import smith

PLAN = {"type": "FIX", "steps": ["read calc.py", "fix calc.add", "run the check"]}


class ClockStep(CodeCase):
    def run_object(self, left, deadline=100.0, edited=False, plan=PLAN):
        run = smith.Run(type("A", (), {})(), self.repo, self.tmp)
        run.emit = lambda *a, **k: None
        run.plan, run.deadline, run.tid = plan, deadline, "T-1"
        run.ends = time.monotonic() + left
        run.step_edited = edited
        run.lines = []
        run.log = lambda **f: run.lines.append(f)
        return run

    def test_clock_step_done_with_no_edit_in_the_last_tenth_stops_out_of_time_naming_the_steps_left(self):
        run = self.run_object(left=5)
        with self.assertRaises(smith.CodeError) as cm:
            run.clock_done("step:2")
        self.assertEqual(cm.exception.status, smith.CODE_OUT_OF_TIME)
        msg = str(cm.exception)
        self.assertIn("out of time", msg)
        self.assertIn("2. fix calc.add", msg)
        self.assertIn("3. run the check", msg)
        self.assertNotIn("read calc.py", msg)
        self.assertIn("--resume T-1", msg)

    def test_clock_step_done_with_time_left_an_edit_the_last_step_or_no_deadline_stands(self):
        self.run_object(left=50).clock_done("step:2")  # plenty of time
        self.run_object(left=5, edited=True).clock_done("step:2")  # the step changed a file
        self.run_object(left=5).clock_done("step:3")  # the last step goes on to the verify
        self.run_object(left=5).clock_done("fix:1")  # a fix round is no plan step
        self.run_object(left=5, plan={"type": "RESEARCH", "steps": ["a", "b"]}).clock_done("step:1")
        run = self.run_object(left=5)
        run.deadline = None
        run.clock_done("step:1")
