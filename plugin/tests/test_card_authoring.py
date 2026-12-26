"""T-4927: authoring retries through the real queue, with stand-in replies only."""
from test_cardauthor import Base, Writer

from sampo import cardauthor


class QueueRetries(Base):
    def grow(self, writer, **opts):
        return cardauthor.grow(self.p, writer="local", ask=writer, root=self.repo, workers=1, mine=False, ideas=0,
                               batch=1, **opts)

    def test_local_unfit_and_covered_wait_for_retry_then_move_on(self):
        first, second = "list active contributors", "check a poetry environment"
        self.request(first, count=9)
        self.request(second)
        decline = '{"unfit":"not a tool"}'
        covered = "=== covered\npy-callers\n"
        initial = self.grow(Writer(decline, covered), drain=True)
        self.assertEqual(initial["reasons"], {"unfit": 1, "covered": 1})
        self.assertEqual(self.grow(Writer())["calls"], 0)
        writer = Writer(*([decline] * 5))
        run = self.grow(writer, retry=True, drain=True, max_calls=5)
        self.assertEqual((run["calls"], run["remaining"]), (2, 2), run)
        self.assertIn(first, writer.asked[0][1])
        self.assertIn(second, writer.asked[1][1])
        self.assertEqual(self.grow(Writer(covered), retry=True)["calls"], 1)

    def test_long_requests_keep_their_distinct_ledger_keys_after_prompt_clipping(self):
        common = "compare invoice fields " * 40
        texts = [common + suffix for suffix in ("one", "two")]
        for text in texts:
            self.request(text)
        writer = Writer(*(['{"unfit":"not a tool"}'] * 4))
        run = self.grow(writer, drain=True, max_calls=4)
        self.assertEqual((run["calls"], run["remaining"]), (2, 0), run)
        self.assertEqual(set(cardauthor.outcomes()), {cardauthor.request_id(text) for text in texts})
        self.assertEqual(self.grow(Writer())["calls"], 0)
        self.assertEqual(self.grow(writer, retry=True, drain=True, max_calls=4)["stopped"], "retry_pass_complete")

    def test_confirmed_decline_does_not_spend_a_retry(self):
        text = "show the order of package imports"
        self.request(text)
        writer = Writer(*(["=== covered\npy-callers\n"] * 2))
        result = cardauthor.author(self.p, {"text": text}, ask=writer, root=self.repo, max_calls=2)
        self.assertEqual(result["asked"], ["local", "haiku"])
        self.assertEqual(self.grow(Writer(), retry=True, drain=True, max_calls=4)["calls"], 0)

    def test_a_retry_drain_still_honors_its_cap_and_rejects_an_unbounded_run(self):
        self.request("list authors by file")
        self.request("group paths by team")
        writer = Writer('{"unfit":"not a tool"}')
        with self.assertRaisesRegex(ValueError, "--max-calls"):
            self.grow(writer, retry=True, drain=True)
        run = self.grow(writer, retry=True, drain=True, max_calls=1)
        self.assertEqual((run["stopped"], run["calls"], len(writer.asked)), ("max_calls", 1, 1))
