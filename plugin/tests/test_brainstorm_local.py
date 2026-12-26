"""T-3040: the brainstorm procedure tries --model local when a local profile is up and says when it didn't (the latest
brainstorm after T-2910 still ran sonnet). The routing and the 'Haiku did' line are tested in test_ideas.py
(IdeasLocal); this holds the procedure to them: step 3 reads `sampo models`, adds --model local only when local
models are on, and keeps sonnet and says so when they are off."""
import os
import unittest

import helpers  # noqa: F401  (puts plugin/lib on sys.path)

# T-5601: the full steps live in references/procedure.md; SKILL.md is the stub a compaction re-attaches
PROCEDURE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "skills", "brainstorm",
                         "references", "procedure.md")


def step_3():
    with open(PROCEDURE, encoding="utf-8") as f:
        return f.read().split("3. **Fan out", 1)[1].split("\n4. ", 1)[0]


class LocalFirst(unittest.TestCase):
    def test_step_3_reads_sampo_models_before_fanning_out(self):
        step = step_3()
        self.assertIn("sampo models", step)
        self.assertIn("local models here: on", step)
        self.assertLess(step.index("sampo models"), step.index("sampo ideas --pack"))

    def test_local_on_adds_model_local_to_every_ideas_line(self):
        step = step_3()
        self.assertIn("add `--model local` to every `sampo ideas` line", step)

    def test_on_alone_is_not_enough_a_local_profile_must_answer(self):
        # the 'on' line only means the off-flag is absent; a machine with no local server must keep sonnet
        step = step_3()
        self.assertIn("a local profile answers", step)
        self.assertIn("no local profile answers", step)
        self.assertIn("keep the default `--model sonnet`", step)

    def test_local_off_keeps_sonnet_and_says_it_was_not_tried(self):
        step = step_3()
        self.assertIn("When it says `off`", step)
        self.assertIn("keep the default `--model sonnet`", step)
        self.assertIn("the local model was not tried", step)

    def test_a_run_that_fell_back_to_haiku_is_reported_not_hidden(self):
        step = step_3()
        self.assertIn("no local model answered N of M children: Haiku did", step)
        self.assertIn("report that line in the catalogue", step)


class CliContract(unittest.TestCase):
    def test_ideas_accepts_model_local_and_keeps_sonnet_as_the_default(self):  # the procedure's two spellings
        from sampo import cli
        parser = cli.build_parser()
        args = parser.parse_args(["ideas", "--pack", "x.md", "--model", "local"])
        self.assertEqual(args.model, "local")
        self.assertEqual(parser.parse_args(["ideas", "--pack", "x.md"]).model, "sonnet")


if __name__ == "__main__":
    unittest.main()
