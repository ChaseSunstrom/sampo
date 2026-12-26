"""T-3227. Bounded UI backfill on a synthetic store, with no model or browser."""
import json
import os
from unittest import mock

import helpers  # put plugin/lib on the path before importing Sampo
import test_small_cards as cards
from sampo import budget, shot, works


def green():
    return {"h": 120, "gates": [cards.gate(k, True) for k in ("blank", "overflow", "height", "contrast")]}


class Backfill(cards._Cards):
    def setUp(self):
        super().setUp()
        rows = [cards.ui_card(title=f"Check button contrast in React, case {i}") for i in range(5)]
        self.ids = sorted(i for i, v, _ in self.sc.add(self.p, rows, cards.ui_cell(), "local", 1) if v == "kept")
        self.assertEqual(len(self.ids), 5)
        self.ask = self.enterContext(mock.patch.object(self.sc.ms, "_ask", return_value=(cards.SAFE, "fixture")))
        self.lookup = self.enterContext(mock.patch.object(self.sc.ms, "_local", return_value={"slots": 1}))
        self.browser = self.enterContext(mock.patch.object(shot, "find_browser", return_value=("fixture", "")))
        self.render = self.enterContext(mock.patch.object(works, "check_html", return_value=[green()]))

    def test_budget_counts_each_attempt_before_issuing_another(self):
        paid = []

        def answer(*args, **kw):
            paid.append(kw["paid"])
            if kw["paid"] == 0:
                raise OSError("response lost")
            if kw["paid"] >= 2:
                raise budget.BudgetError("run cap")
            return cards.SAFE, "haiku"

        self.ask.side_effect = answer
        result = self.sc.write_examples(self.p, workers=3, max_calls=5, writer="haiku")
        self.assertEqual(paid, [0, 1, 2])
        self.assertEqual((result["stopped"], result["calls"], result["kept"]), ("budget", 3, 1))
        self.lookup.assert_not_called()

    def test_no_work_needs_no_model_lookup_and_bad_bounds_are_refused(self):
        for kw in (dict(max_calls=True), dict(max_calls=1.5), dict(workers=0), dict(workers=True)):
            with self.assertRaises(ValueError):
                self.sc.write_examples(self.p, **kw)
        self.assertEqual(self.sc.write_examples(self.p, max_calls=0)["calls"], 0)
        self.lookup.assert_not_called()
        self.browser.assert_not_called()
        self.ask.assert_not_called()

    def test_resume_requires_usable_examples_and_respects_retry_exhaustion(self):
        with open(os.path.join(self.sc.home(), self.sc.EXAMPLES), "w") as f:
            for i in range(5):
                html = "<script>bad()</script>" if i == 1 else cards.SAFE
                for _ in range(self.sc.TRIES if i == 2 else 1):
                    print(json.dumps(dict(card=self.ids[i], html=html, kept=i != 2, h=100)), file=f)
        stats = self.sc.write_examples(self.p, workers=1)
        self.assertEqual((stats["calls"], stats["kept"]), (1, 1))
        self.assertEqual(set(self.sc.examples()), set(self.ids) - {self.ids[2]})
        self.assertEqual(self.ask.call_args.kwargs["writer"], "local")
        self.assertEqual(set(self.render.call_args.args[1][0]), set(works.THEMES))

    def test_missing_or_partial_render_result_is_a_recorded_rejection(self):
        self.render.side_effect = [[], [{"h": 1, "gates": [cards.gate("contrast", True)]}]]
        result = self.sc.write_examples(self.p, workers=1, max_calls=2)
        self.assertEqual((result["calls"], result["kept"], result["rejected"]), (2, 0, 2))
        self.assertEqual(result["reasons"], {"render": 2})
        self.assertFalse(self.sc.examples())
