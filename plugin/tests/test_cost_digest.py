"""T-14105: the digest's own tests (cmd_digest), split out of test_cost.py: its cards line and its token sum."""
import datetime
import json
import os
import unittest.mock
from types import SimpleNamespace

from test_hooks import HookCase


class DigestCards(HookCase):
    """T-5620: the digest's last line says what the calling cards did in the period: real calls, tokens saved against
    each card's hand estimate, and the asks that matched no card. No real call, no line and no cards key."""

    def setUp(self):
        super().setUp()
        self.fm("init")

    def seed(self, rows=(), asks=()):
        from sampo import callcards
        now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        os.makedirs(os.path.dirname(callcards.calls_path()), exist_ok=True)
        with open(callcards.calls_path(), "w") as f:
            for r in rows:
                f.write(json.dumps({"at": now, "card": "a-card", "class": "pass", "cached": False, "seconds": 0.5,
                                    "via": "cli", **r}) + "\n")
        with open(callcards.requests_path(), "w") as f:
            for t in asks:
                f.write(json.dumps({"at": now, "text": t}) + "\n")

    def test_digest_cards_prefers_measured_replacements_and_ignores_training_or_old_requests(self):
        from sampo import callcards
        self.seed(rows=[{"replaced_tokens": 800, "result_tokens": 500, "hand_tokens": 9000},
                        {"replaced_tokens": 1250, "result_tokens": 350},
                        {"at": "2000-01-01T00:00:00Z", "replaced_tokens": 5000, "result_tokens": 20}],
                  asks=["rename widget"])
        with open(callcards.requests_path()) as f:
            row = json.load(f)
        with open(callcards.requests_path(), "a") as f:
            for extra in ({"at": "2000-01-01T00:00:00Z"}, {"source": "mine"}, {"scenario": "x"},
                          {"split": "holdout"}, {"failure_class": "x"}):
                f.write(json.dumps(row | extra) + "\n")
            f.write("{")
        got = json.loads(self.fm("digest", "--json").stdout)["cards"]
        self.assertEqual(got, {"calls": 2, "saved_tokens": 1200, "missed_asks": 1, "capped": False})

    def test_digest_cards_a_seeded_ledger_counts_calls_saved_tokens_and_misses(self):
        self.seed(rows=[{"hand_tokens": 3000, "result_tokens": 500}, {"hand_tokens": 2000, "result_tokens": 400},
                        {"via": "bench"}, {"via": "test", "card": "b-card"}],
                  asks=["rename the widget", "rename the gadget"])
        got = json.loads(self.fm("digest", "--json").stdout)
        self.assertEqual(got["cards"], {"calls": 2, "saved_tokens": 4100, "missed_asks": 2, "capped": False})

    def test_digest_cards_the_last_line_says_the_three_numbers(self):
        self.seed(rows=[{"hand_tokens": 3000, "result_tokens": 500}, {"hand_tokens": 2000, "result_tokens": 400}],
                  asks=["rename the widget", "rename the gadget"])
        lines = self.fm("digest").stdout.rstrip("\n").splitlines()
        self.assertEqual(lines[-1], "cards: 2 calls, ~4k tokens saved, 2 asks missed")

    def test_digest_cards_without_hand_estimates_the_saving_is_left_out(self):
        self.seed(rows=[{}, {"hand_tokens": "lots", "result_tokens": 9}, {"hand_tokens": 3000, "result_tokens": -1}])
        got = json.loads(self.fm("digest", "--json").stdout)
        self.assertEqual(got["cards"], {"calls": 3, "saved_tokens": None, "missed_asks": 0, "capped": False})
        self.assertEqual(self.fm("digest").stdout.rstrip("\n").splitlines()[-1], "cards: 3 calls, 0 asks missed")

    def test_digest_cards_a_refused_call_saves_nothing_even_with_a_receipt(self):
        # T-6815: the saving reads T-5616's receipt (hand_tokens less result_tokens) on passed calls only
        self.seed(rows=[{"class": "refused", "hand_tokens": 3000, "result_tokens": 10},
                        {"hand_tokens": 1000, "result_tokens": 200}])
        got = json.loads(self.fm("digest", "--json").stdout)
        self.assertEqual(got["cards"], {"calls": 2, "saved_tokens": 800, "missed_asks": 0, "capped": False})

    def test_digest_cards_a_net_loss_says_more_than_by_hand_never_a_negative_saving(self):
        self.seed(rows=[{"hand_tokens": 100, "result_tokens": 1600}])
        self.assertEqual(json.loads(self.fm("digest", "--json").stdout)["cards"]["saved_tokens"], -1500)
        self.assertEqual(self.fm("digest").stdout.rstrip("\n").splitlines()[-1],
                         "cards: 1 calls, ~2k tokens above baseline, 0 asks missed")

    def test_digest_cards_reads_the_rows_card_stats_reads(self):  # a row with impossible seconds counts in neither
        from sampo import callcards
        self.seed(rows=[{"seconds": -1, "hand_tokens": 3000, "result_tokens": 500},
                        {"hand_tokens": 1000, "result_tokens": 200}])
        got = json.loads(self.fm("digest", "--json").stdout)["cards"]
        self.assertEqual((got["calls"], got["saved_tokens"]), (1, 800))
        self.assertEqual(callcards.call_stats()["a-card"]["saved"], got["saved_tokens"])

    def test_digest_cards_with_no_real_call_prints_no_line_and_no_key(self):
        self.seed(rows=[{"via": "bench", "hand_tokens": 9000, "result_tokens": 1}], asks=["rename the widget"])
        self.assertNotIn("cards", json.loads(self.fm("digest", "--json").stdout))
        self.assertNotIn("cards:", self.fm("digest").stdout)


class DigestTokens(HookCase):
    """T-14105: the digest's 'Tokens: ≈' line is the weighted sum of every reply the digest scans (cost.weighted: input 1,
    cache writes 1.25, cache reads 0.1, output 5), in input-equivalent tokens."""

    def test_tokens_line_is_the_weighted_sum_of_every_scanned_reply(self):
        from sampo import cli, cost
        self.fm("init")
        msgs = [("2026-12-20T10:00:00", "s1", {"input_tokens": 2000000}),
                ("2026-12-20T11:00:00", "s1", {"input_tokens": 500000, "output_tokens": 100000,
                                               "cache_read_input_tokens": 1000000})]
        # 2,000,000 + (500,000 + 100,000 x 5 + 1,000,000 x 0.1) = 3,100,000 input-equivalent
        lines = []
        with unittest.mock.patch.object(cost, "_live", return_value=["/fixture/source"]), \
                unittest.mock.patch.object(cost, "scan", return_value=(msgs, {})), \
                unittest.mock.patch.object(cli, "out", side_effect=lambda args, data, text: lines.append(text)):
            cost.cmd_digest(SimpleNamespace(days=7, json=False, project=None))
        self.assertEqual(len(lines), 1)
        self.assertIn("Tokens: ≈ 3.1M input-equivalent", lines[0])
        self.assertAlmostEqual(cost.weighted(msgs[0][2]) + cost.weighted(msgs[1][2]), 3100000)
