"""T-11373: a card that is offered again and again with no call stops being offered: a day's replay of subagent starts
(one per task) names a never-called card at most 20 times and cuts the offer lines by 90%; a task counts once per card;
a real call starts the card's count again (a bench or test call does not); a matcher change puts a backed-off card
back; the count survives the offers ledger rotating; a lane's start looks up its own lane's task; a card whose cached
reach is under the floor is not offered."""
import json
import os
import shutil
import types
from unittest import mock

from helpers import SampoTestCase
from test_callcards import Base

from sampo import callcards, core, hooks

BACKOFF_OFFERS = 20


def offered_count(name):
    """How many times the offer funnel has offered a card (0 when it never has)."""
    return {x["card"]: x for x in callcards.funnel()}.get(name, {}).get("offered", 0)


def shipped_deck():
    """T-11892: the deck is Sampo's own shipped folder alone, so no authored card or SAMPO_CALLCARDS folder is in it."""
    return mock.patch.object(callcards, "card_dirs", return_value=[os.path.join(core.PLUGIN_ROOT, "cards")])


class CardOffers(Base):
    def setUp(self):
        super().setUp()
        # Of the shipped deck only tests-for: a new shipped card that fits this small repo too would push the two below off the short list
        shipped, few, real = os.path.join(core.PLUGIN_ROOT, "cards"), os.path.join(self.tmp, "few-cards"), callcards.card_dirs
        shutil.copytree(os.path.join(shipped, "tests-for"), os.path.join(few, "tests-for"))
        self.few = patch = mock.patch.object(callcards, "card_dirs", lambda *a, **k: [few if x == shipped else x for x in real(*a, **k)])
        patch.start()
        self.addCleanup(patch.stop)
        self.card("shout", files=["**/*.txt"])  # the noisy card: fits every repo with a text file, never called
        self.card("upper", files=["**/*.txt"])
        self.reach(shout=1.0, upper=1.0)  # both cards reach themselves: the reach gate holds neither unless a test says so

    def reach(self, **rates):
        """Cache each named card's rate on its current matcher, as reach.json holds it (the gate reads it per card)."""
        found = callcards.cards(self.repo)[0]
        callcards._write_offer_state("reach.json", {"rates": {
            n: {"fp": callcards._fingerprint(found[n]), "rate": r} for n, r in rates.items()}})

    def starts(self, n, prefix="lane"):
        """n subagent starts, each in its own task (its lane's worktree): the Cards line each one carried."""
        return [callcards.start_line(self.repo, new=False, task=f"{self.tmp}/{prefix}-{i}") for i in range(n)]

    def offered(self, name):
        return {x["card"]: x for x in callcards.funnel()}.get(name, {}).get("offered", 0)

    def card_json(self, name):
        with open(os.path.join(self.cards_dir, name, "card.json")) as f:
            return json.load(f)

    def test_a_day_of_starts_offers_a_never_called_card_at_most_20_times_and_cuts_lines_by_90_percent(self):
        lines = self.starts(200)
        self.assertLessEqual(self.offered("shout"), BACKOFF_OFFERS, "a card never called is offered 20 times, then held")
        named = sum("shout" in line for line in lines)
        self.assertLessEqual(named, 20, "offer lines naming it: at most 10% of the 200 starts (a 90% drop)")
        self.assertGreater(named, 0, "the first offers still go out")

    def test_starts_at_the_same_moment_each_count_their_offer(self):  # T-13894: an unlocked read-modify-write lost some
        import threading
        import time
        callcards._write_offer_state("backoff.json", {"shout": {"fp": "x", "offers": 0}})
        read = callcards._offer_state

        def slow(name, default):
            got = read(name, default)
            time.sleep(0.02)  # the window another start would write in
            return got
        with mock.patch.object(callcards, "_offer_state", side_effect=slow):
            starts = [threading.Thread(target=callcards._mark_offers, args=(["shout"],)) for _ in range(8)]
            for t in starts:
                t.start()
            for t in starts:
                t.join(30)
        self.assertEqual(read("backoff.json", {})["shout"]["offers"], 8)

    def test_a_start_goes_on_while_another_process_keeps_the_offer_lock(self):  # a stopped holder held every start for good
        import time
        os.makedirs(os.path.join(core.state_dir(), "callcards"), exist_ok=True)
        held = core.lock_hold(os.path.join(core.state_dir(), "callcards", "offers.lock"))
        self.addCleanup(held.close)
        began = time.monotonic()
        with mock.patch.object(callcards, "OFFER_LOCK_S", 0.05):
            line = callcards.start_line(self.repo, new=False, task=f"{self.tmp}/lane-held")
        self.assertIn("shout", line)
        self.assertLess(time.monotonic() - began, 20)

    def test_the_ledgers_are_read_before_the_offer_lock_is_taken(self):
        taken = []
        real = callcards._offer_lock

        def lock():
            taken.append(1)
            return real()
        with mock.patch.object(callcards, "_offer_lock", side_effect=lock), \
                mock.patch.object(callcards, "call_stats", side_effect=lambda *a, **k: self.assertEqual(taken, []) or {}) as read:
            callcards._held_back(callcards.cards(self.repo)[0])
        read.assert_called_once()

    def test_without_the_back_off_every_start_names_the_never_called_card(self):  # the baseline the 90% is measured from
        with mock.patch.object(callcards, "BACKOFF_OFFERS", 10 ** 9):
            lines = self.starts(200)
        self.assertEqual(sum("shout" in line for line in lines), 200)

    def test_a_task_counts_once_per_card_not_once_per_start(self):
        with open(os.path.join(self.repo, "test_example.py"), "w") as f:
            f.write("def test_example(): pass\n")
        self.reach(shout=1.0, upper=1.0, **{"tests-for": 1.0})
        # Keep unrelated built-in additions from pushing either subject off this short list.
        deck, broken = callcards.cards(self.repo)
        selected = {key: deck[key] for key in ("shout", "upper", "tests-for")}
        with mock.patch.object(callcards, "cards", return_value=(selected, broken)):
            for _ in range(5):  # five subagents in one lane: one task
                line = callcards.start_line(self.repo, new=False, task=f"{self.tmp}/one-lane")
                self.assertIn("shout", line)
                self.assertIn("tests-for", line)
        self.assertEqual(self.offered("shout"), 1)
        self.assertEqual(self.offered("tests-for"), 1, "the built-in cards that fit the line count the same way")

    def test_a_real_call_starts_the_count_again(self):
        self.starts(BACKOFF_OFFERS + 1)  # held from the 21st start
        callcards._record_call("shout", callcards._result("shout", "applied"), 0.5, "cli")
        self.assertTrue(all("shout" in line for line in self.starts(BACKOFF_OFFERS, prefix="after")), "20 more offers")
        self.assertFalse(any("shout" in line for line in self.starts(3, prefix="again")))

    def test_a_bench_call_does_not_restart_the_count(self):
        self.starts(BACKOFF_OFFERS + 1)
        callcards._record_call("shout", callcards._result("shout", "applied"), 0.5, "bench")
        self.assertFalse(any("shout" in line for line in self.starts(2, prefix="still")))

    def test_a_matcher_change_puts_a_backed_off_card_back(self):
        self.starts(BACKOFF_OFFERS + 2)
        self.assertFalse(any("shout" in line for line in self.starts(2, prefix="held")))
        spec = self.card_json("shout")
        spec["files"] = ["**/*.md"]  # its matcher changed: its count starts again
        with open(os.path.join(self.cards_dir, "shout", "card.json"), "w") as f:
            json.dump(spec, f)
        self.assertTrue(any("shout" in line for line in self.starts(2, prefix="changed")))

    def test_the_count_survives_the_offers_ledger_rotating(self):
        self.starts(BACKOFF_OFFERS + 1)
        with mock.patch.object(callcards, "OFFERS_CAP", 1):  # every write rotates the ledger
            for i in range(5):
                callcards.record_offers([f"other-{i}"], "session")
        self.assertFalse(any("shout" in line for line in self.starts(2, prefix="rotated")))

    def test_a_lane_start_looks_up_its_own_lanes_task(self):  # the lane the start is for, not the main checkout's task
        p = types.SimpleNamespace(root=self.repo, lane=f"{self.tmp}/lane-x", dir=self.tmp)
        with mock.patch.object(core, "active_brief_fast", return_value=None) as looked:
            hooks._cards_line(p, new=False)
        self.assertEqual(looked.call_args.args[1:], (p.lane,))

    def test_a_card_whose_own_examples_never_reach_it_is_not_offered(self):
        self.reach(shout=0.0, upper=1.0)
        lines = self.starts(3, prefix="reach")
        self.assertFalse(any("shout" in line for line in lines), lines)
        self.assertTrue(any("upper" in line for line in lines), lines)

    def test_the_reach_gate_is_on_by_default_and_measures_each_card_once(self):
        callcards._write_offer_state("reach.json", {})  # no cache at all: a fresh install
        self.starts(1)
        rates = callcards._offer_state("reach.json", {})["rates"]
        found = callcards.cards(self.repo)[0]
        want = {n for n, c in found.items() if c.get("examples")}
        self.assertEqual(set(rates), want, "each card with examples is measured on its first start")
        for n in ("shout", "upper"):
            self.assertEqual(rates[n]["fp"], callcards._fingerprint(found[n]))
            self.assertIsInstance(rates[n]["rate"], float)

    def test_a_matcher_change_re_measures_only_that_card(self):
        spec = self.card_json("shout")
        spec["files"] = ["**/*.md"]  # shout's matcher changes; upper's does not
        with open(os.path.join(self.cards_dir, "shout", "card.json"), "w") as f:
            json.dump(spec, f)
        self.reach(upper=1.0)  # the cache still holds upper's rate on its own matcher
        self.starts(1, prefix="remeasure")
        rates = callcards._offer_state("reach.json", {})["rates"]
        found = callcards.cards(self.repo)[0]
        self.assertEqual(rates["shout"]["fp"], callcards._fingerprint(found["shout"]))
        self.assertEqual(rates["upper"], {"fp": callcards._fingerprint(found["upper"]), "rate": 1.0})

    def test_a_non_numeric_count_in_the_backoff_file_neither_breaks_an_offer_nor_hides_the_card(self):
        self.starts(1)
        marks = callcards._offer_state("backoff.json", {})
        marks["shout"]["offers"] = "x"  # a torn or hand-edited count
        callcards._write_offer_state("backoff.json", marks)
        callcards.record_offers(["shout"], "session")  # no raise
        self.assertIn("shout", self.starts(1, prefix="after-bad")[0])

    def test_a_held_back_card_is_not_picked(self):
        self.starts(BACKOFF_OFFERS + 1)  # both cards fit this text and are offered 20 times: both held
        callcards._record_call("upper", callcards._result("upper", "applied"), 0.5, "cli")  # a real call frees upper
        picked = callcards.pick("uppercase or lowercase one text file", root=self.repo)
        self.assertEqual([x["name"] for x in picked["cards"]], ["upper"], picked)

    def test_zero_slots_do_not_file_a_miss_or_touch_the_offer_state(self):
        with mock.patch.object(callcards, "_held_back", side_effect=AssertionError("unneeded scan")):
            picked = callcards.pick("uppercase or lowercase one text file", 0, root=self.repo)
        self.assertEqual(picked["cards"], [])
        self.assertFalse(os.path.exists(callcards.requests_path()))

    def test_held_front_runner_cannot_consume_the_only_offer_slot(self):
        query = "uppercase or lowercase one text file"
        first, second = [cd["name"] for _, cd in callcards.rank(query, k=2, root=self.repo)]
        self.reach(**{first: 0.0, second: 1.0})
        for file_miss in (True, False):
            result = callcards.pick(query, 1, root=self.repo, file_miss=file_miss)
            self.assertEqual([cd["name"] for cd in result["cards"]], [second], result)
        self.assertFalse(os.path.exists(callcards.requests_path()))

    def test_an_entire_held_shortlist_still_finds_the_next_five(self):
        self.few.stop()  # ten cards must fit: the words are weighed over the whole deck
        for i in range(8):
            self.card(f"extra-{i}")
        query = "uppercase or lowercase one text file"
        names = [cd["name"] for s, cd in callcards.rank(query, k=None, root=self.repo)
                 if s >= callcards.LEXICAL_FLOOR]
        self.assertEqual(len(names), 10)
        self.reach(**{name: float(i >= 5) for i, name in enumerate(names)})
        with mock.patch.object(callcards, "example_call", return_value="{}") as example:
            picked = callcards.pick(query, root=self.repo, with_examples=True)
        self.assertEqual([cd["name"] for cd in picked["cards"]], names[5:])
        self.assertEqual(example.call_count, 5)
        self.reach(**{name: 0.0 for name in names})
        held = callcards.pick(query, root=self.repo)
        self.assertEqual(held["cards"], [])
        self.assertIn("held back", held["error"])
        self.assertFalse(os.path.exists(callcards.requests_path()))

    def test_a_lane_start_offers_under_its_own_task(self):
        p = types.SimpleNamespace(root=self.repo, lane=f"{self.tmp}/lane-y", dir=self.tmp)
        with mock.patch.object(core, "active_brief_fast", return_value=types.SimpleNamespace(id="T-9999")), \
                mock.patch.object(callcards, "start_line", return_value="") as line:
            hooks._cards_line(p, new=False)
        self.assertEqual(line.call_args.kwargs["task"], "T-9999")


class ShippedCardOffers(Base):
    """T-11892: the fixtures-only deck above cannot show that a shipped card fitting the line is offered, so this one runs
    on the shipped deck alone (Sampo's own cards, no SAMPO_CALLCARDS folder)."""

    def setUp(self):
        super().setUp()
        deck = shipped_deck()
        deck.start()
        self.addCleanup(deck.stop)
        with open(os.path.join(self.repo, "test_sample.py"), "w") as f:  # a Python test file: failing-frame fits it
            f.write("def test_sample():\n    assert 1 == 2\n")

    def test_a_built_in_card_fitting_the_line_is_offered(self):
        # failing-frame is suggest=false (T-14533: called by name only), so the line never names it. A **/*.py card
        # such as dependency-blast-map fits this Python file and is offered.
        line = callcards.start_line(self.repo, new=False, task=f"{self.tmp}/shipped")
        self.assertIn("dependency-blast-map", line, line)
        self.assertNotIn("failing-frame", line, line)
        self.assertGreaterEqual(offered_count("dependency-blast-map"), 1)

    def test_the_new_cards_are_offered_over_the_whole_deck(self):  # T-15903
        # The Cards line names a card only when its files entry is a glob or an input with a pattern (T-7228), which none of
        # the new cards that may be suggested has: they are offered by a task's words (card find)
        for card, asked in (("py-call-tree", "show the call tree of this Python function"),
                            ("lock-duplicates", "which crate does the lockfile hold in two versions"),
                            ("junit-failures", "list the failed tests in the junit xml report"),
                            ("md-word-counts", "count the words under each heading of the markdown files"),
                            ("tests-without-asserts", "find the test functions that assert nothing")):
            with self.subTest(card=card):
                got = [cd["name"] for cd in callcards.pick(asked, root=self.repo)["cards"]]
                self.assertIn(card, got, got)


class ShippedCardsReach(SampoTestCase):
    def setUp(self):
        super().setUp()
        # T-11892: the shipped folder alone, so this machine's authored deck (Sampo's state, not the repo) and the
        # caller's SAMPO_CALLCARDS never change the result. This is a necessary check, not the runtime rate: the live gate
        # also scores each card against the authored deck, and a competitor can only push a card out of the top 3.
        deck = shipped_deck()
        deck.start()
        self.addCleanup(deck.stop)

    def test_every_shipped_card_with_examples_clears_the_reach_floor_on_its_own_examples(self):
        """T-11892: REACH_OFFER_MIN holds a card for good when its own held-out examples don't reach it, so every shipped
        card's examples must reach it: a shipped card is never held by its own examples. Authored cards are not pinned
        here (T-12005 re-authors the seven that are still held)."""
        found = callcards.cards(None)[0]
        rates = callcards._own_rates(found, names=sorted(found))
        self.assertGreater(len(rates), 40, "the shipped deck is read, not an empty folder")
        held = {n: r for n, r in sorted(rates.items()) if r < callcards.REACH_OFFER_MIN}
        self.assertEqual({}, held, "shipped cards whose own examples reach them under REACH_OFFER_MIN")


if __name__ == "__main__":
    import unittest
    unittest.main()
