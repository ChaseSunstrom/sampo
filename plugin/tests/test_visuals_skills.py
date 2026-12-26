"""T-5280. Every documented example must be accepted by the actual parser."""
from pathlib import Path
from helpers import SampoTestCase, PLUGIN
from test_docexamples import examples, check


class Skills(SampoTestCase):
    def test_start_with_the_public_pipeline_then_allow_individual_redraws(self):
        for skill in ("readme-visuals", "board-panels"):
            with self.subTest(skill=skill):
                text = Path(PLUGIN, "skills", skill, "SKILL.md").read_text()
                self.assertLess(len(text), 6000)
                sample = examples(text)
                self.assertTrue(sample[0][1].startswith("sampo visuals ROOT"))
                for action in ("visuals check", "readme draft", "readme shots", "readme diagram", "panels plan", "panels render"):
                    self.assertIn("sampo " + action, text[:3000])
                for line, raw in sample:
                    self.assertEqual(check(raw), [], (line, raw))
