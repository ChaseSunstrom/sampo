"""T-10496 (child 2 of T-3011): sampo bigmodel route reads a routing log (JSONL, one token per line: its layer and the
experts it chose), gives each expert a hit share, marks the hot and the cold ones and builds a precision plan (hot at
4 bit or more, cold at 2 to 3 bit, the near-zero ones merged or pruned) that meets a footprint in GB, or says it can't."""
import json
import os
import sys

from helpers import ForemanTestCase, SampoTestCase

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "lib"))
from sampo import bigmodel as bm  # noqa: E402

# 100B weights at 8 bits: shared 20 GB, 80 B of routed weights over 2 layers x 8 experts = 5 B each, so an expert is
# 5 * bits / 8 GB: 1.25 at 2 bit, 1.875 at 3, 2.5 at 4, 3.75 at 6 and 5 at 8.
MODEL = {"name": "skew-100b", "total_b": 100, "active_b": 40, "experts": 8, "experts_active": 2, "layers": 2, "bits": 8}
HITS = [100, 60, 30, 8, 2, 0, 0, 0]  # one layer's 200 routing choices over its 8 experts: lift 4, 2.4, 1.2, .32, .08, 0
DENSE = {"name": "dense-12b", "total_b": 12, "active_b": 12, "experts": 0, "experts_active": 0, "layers": 40, "bits": 4}


def log_lines(layers=(0, 1), hits=HITS):
    """Two chosen experts per token, drawn so that expert i is chosen hits[i] times in each layer."""
    out = []
    for layer in layers:
        pool = [e for e, n in enumerate(hits) for _ in range(n)]
        out += [{"layer": layer, "experts": [pool[i], pool[i + len(pool) // 2]]} for i in range(len(pool) // 2)]
    return out


def tallies(layers=(0, 1), hits=HITS):
    return {(layer, e): n for layer in layers for e, n in enumerate(hits) if n}


def model():
    return bm.check_catalog([MODEL])[0]


class Hits(SampoTestCase):
    def write(self, rows, raw=None):
        path = os.path.join(self.tmp, "route.jsonl")
        with open(path, "w", encoding="utf-8") as f:
            for r in rows:
                f.write(json.dumps(r) + "\n")
            f.write(raw or "")
        return path

    def test_large_or_fractional_shapes_are_refused_before_loading_the_log(self):
        path = self.write([{"layer": 0, "expert": 0}])
        for layers, experts in ((500, 1000), (1.5, 8), (2, 3.25)):
            with self.subTest(layers=layers, experts=experts), self.assertRaisesRegex(ValueError, "layers"):
                bm.read_routing_log(path, layers, experts)

    def test_a_single_huge_row_has_its_own_limit(self):
        path = self.write([{"layer": 0, "expert": 0, "note": "z" * 262144}])
        with self.assertRaisesRegex(ValueError, "line 1"):
            bm.read_routing_log(path, 2, 8)

    def test_the_log_is_tallied_per_layer_and_expert(self):
        got = bm.read_routing_log(self.write([{"layer": 0, "experts": [1, 2]}, {"layer": 0, "experts": [1]},
                                              {"layer": 1, "expert": 3}]), layers=2, experts=8)
        self.assertEqual(got["hits"], {(0, 1): 2, (0, 2): 1, (1, 3): 1})
        self.assertEqual(got["tokens"], 3)
        self.assertEqual(got["skipped"], 0)

    def test_torn_and_foreign_lines_are_counted_not_fatal(self):
        got = bm.read_routing_log(self.write([{"layer": 0, "experts": [1]}, {"hello": 1}], raw="{torn\n"), layers=2, experts=8)
        self.assertEqual(got["hits"], {(0, 1): 1})
        self.assertEqual(got["skipped"], 2)

    def test_an_expert_or_layer_the_model_does_not_have_is_refused_by_name(self):
        for row in ({"layer": 2, "experts": [0]}, {"layer": 0, "experts": [8]}, {"layer": -1, "experts": [0]}):
            with self.assertRaises(ValueError) as e:
                bm.read_routing_log(self.write([row]), layers=2, experts=8)
            self.assertIn("line 1", str(e.exception), row)

    def test_a_log_with_no_routing_rows_is_refused(self):
        with self.assertRaises(ValueError) as e:
            bm.read_routing_log(self.write([{"hello": 1}]), layers=2, experts=8)
        self.assertIn("no routing rows", str(e.exception))

    def test_a_missing_or_folder_log_is_refused_not_a_traceback(self):
        with self.assertRaises(ValueError):
            bm.read_routing_log(os.path.join(self.tmp, "none.jsonl"), layers=2, experts=8)
        with self.assertRaises(ValueError):
            bm.read_routing_log(self.tmp, layers=2, experts=8)  # a folder


class Route(SampoTestCase):
    def test_hit_shares_and_the_hot_cold_and_near_zero_marks(self):
        r = bm.route(model(), tallies(), target_gb=1000)
        e = {(x["layer"], x["expert"]): x for x in r["experts"]}
        self.assertAlmostEqual(e[0, 0]["share"], 0.5)
        self.assertAlmostEqual(e[1, 2]["share"], 0.15)
        self.assertEqual([e[0, i]["class"] for i in range(8)], ["hot", "hot", "cold", "cold", "near-zero", "near-zero",
                                                                 "near-zero", "near-zero"])
        self.assertEqual((r["hot"], r["cold"], r["near_zero"]), (4, 4, 8))

    def test_a_target_below_the_floor_says_it_cannot_and_by_how_much(self):
        r = bm.route(model(), tallies(), target_gb=30)  # shared 20 + hot 4 x 2.5 + cold 4 x 1.25 = 35 GB at the floor
        self.assertFalse(r["meets"])
        self.assertAlmostEqual(r["floor_gb"], 35.0)
        self.assertAlmostEqual(r["short_gb"], 5.0)
        self.assertIn("5.0 GB", r["why"])

    def test_a_target_at_the_floor_is_the_floor_plan(self):
        r = bm.route(model(), tallies(), target_gb=35)
        self.assertTrue(r["meets"])
        self.assertAlmostEqual(r["footprint_gb"], 35.0)
        self.assertEqual(r["bits_used"], {"0": 8, "2": 4, "4": 4})  # pruned, cold, hot: the experts at each width

    def test_the_spare_gb_goes_to_the_most_hit_experts_first(self):
        r = bm.route(model(), tallies(), target_gb=40)  # 5 GB over the floor: four hot experts up from 4 to 6 bit
        self.assertTrue(r["meets"])
        self.assertAlmostEqual(r["footprint_gb"], 40.0)
        self.assertEqual(r["bits_used"], {"0": 8, "2": 4, "6": 4})
        self.assertEqual(r["bits"][0][:2], [6, 6])

    def test_a_generous_target_tops_out_at_8_bit_hot_and_3_bit_cold_and_still_prunes(self):
        r = bm.route(model(), tallies(), target_gb=1000)
        self.assertEqual(r["bits_used"], {"0": 8, "3": 4, "8": 4})
        self.assertAlmostEqual(r["footprint_gb"], 47.5)  # 20 + 4 x 5 + 4 x 1.875

    def test_the_footprint_never_passes_the_target_and_each_class_keeps_its_widths(self):
        for target in (35, 36, 37.3, 38, 41.1, 44, 47.4):
            r = bm.route(model(), tallies(), target_gb=target)
            self.assertLessEqual(r["footprint_gb"], target + 1e-9, target)
            for x in r["experts"]:
                if x["class"] == "hot":
                    self.assertGreaterEqual(x["bits"], 4, target)
                elif x["class"] == "cold":
                    self.assertIn(x["bits"], (2, 3), target)
                else:
                    self.assertEqual(x["bits"], 0, target)

    def test_a_layer_with_too_few_routing_choices_is_never_pruned(self):
        hits = {**tallies(layers=(0,)), (1, 0): 3, (1, 1): 1}  # layer 1 has 4 choices over 8 experts: noise, not a verdict
        r = bm.route(model(), hits, target_gb=1000)
        e1 = [x for x in r["experts"] if x["layer"] == 1]
        self.assertNotIn("near-zero", {x["class"] for x in e1})
        self.assertEqual(r["thin_layers"], [1])

    def test_a_layer_the_log_never_reaches_is_kept_not_pruned(self):
        r = bm.route(model(), tallies(layers=(0,)), target_gb=1000)
        self.assertEqual(r["unobserved_layers"], [1])
        self.assertEqual({x["class"] for x in r["experts"] if x["layer"] == 1}, {"cold"})

    def test_a_dense_model_has_no_experts_to_route(self):
        with self.assertRaises(ValueError) as e:
            bm.route(bm.check_catalog([DENSE])[0], {}, target_gb=10)
        self.assertIn("dense", str(e.exception))

    def test_integral_json_numbers_produce_the_same_plan(self):
        floats = dict(model(), layers=2.0, experts=8.0, experts_active=2.0)
        self.assertEqual(bm.route(floats, tallies(), 40), bm.route(model(), tallies(), 40))

    def test_the_width_matrix_keeps_each_experts_layer_and_order(self):
        m = dict(model(), layers=37)
        hits = {(layer, e): (layer + e) % 23 for layer in range(37) for e in range(8)}
        r = bm.route(m, hits, 51)
        self.assertEqual(len(r["bits"]), 37)
        self.assertEqual(sum(map(len, r["bits"])), len(r["experts"]))
        for item in r["experts"]:
            self.assertEqual(r["bits"][item["layer"]][item["expert"]], item["bits"])

    def test_the_same_log_gives_the_same_plan(self):
        self.assertEqual(bm.route(model(), tallies(), 39.3), bm.route(model(), tallies(), 39.3))


class Cli(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.catalog = os.path.join(self.tmp, "cat.json")
        with open(self.catalog, "w") as f:
            json.dump([MODEL], f)
        self.log = os.path.join(self.tmp, "route.jsonl")
        with open(self.log, "w") as f:
            f.writelines(json.dumps(r) + "\n" for r in log_lines())

    def route(self, *a, check=True):
        return self.fm("bigmodel", "route", self.log, "--catalog", self.catalog, "--model", "skew", *a, check=check)

    def test_the_verb_reports_shares_marks_and_a_plan_that_meets_the_target(self):
        out = self.route("--target", "40").stdout
        for word in ("hot 4", "cold 4", "near-zero 8", "40.0 GB", "meets"):
            self.assertIn(word, out)

    def test_json_carries_the_plan_per_layer(self):
        d = json.loads(self.route("--target", "40", "--json").stdout)
        self.assertTrue(d["meets"])
        self.assertEqual(len(d["bits"]), 2)  # one list of bits per layer, one entry per expert
        self.assertEqual(len(d["bits"][0]), 8)
        self.assertEqual(d["bits"][0][4:], [0, 0, 0, 0])

    def test_json_carries_each_experts_share_and_mark(self):
        d = json.loads(self.route("--target", "40", "--json").stdout)
        e = {(x["layer"], x["expert"]): x for x in d["experts"]}
        self.assertAlmostEqual(e[0, 0]["share"], 0.5)
        self.assertEqual(e[0, 0]["class"], "hot")
        self.assertEqual(e[0, 2]["class"], "cold")
        self.assertEqual(e[0, 4]["class"], "near-zero")

    def test_an_unreachable_target_exits_nonzero_and_says_how_far(self):
        r = self.route("--target", "30", check=False)
        self.assertEqual(r.returncode, 1)
        self.assertIn("cannot", r.stdout)
        self.assertIn("5.0 GB", r.stdout)

    def test_the_target_is_required_and_checked(self):
        for extra in ((), ("--target", "0"), ("--target", "nan"), ("--target", "-3")):
            r = self.route(*extra, check=False)
            self.assertNotEqual(r.returncode, 0, extra)
            self.assertNotIn("Traceback", r.stderr + r.stdout, extra)
            self.assertIn("--target", r.stderr + r.stdout, extra)

    def test_a_missing_log_is_a_usage_error_not_a_traceback(self):
        r = self.fm("bigmodel", "route", "--target", "40", "--catalog", self.catalog, "--model", "skew", check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertNotIn("Traceback", r.stderr + r.stdout)
        self.assertIn("LOG", r.stderr + r.stdout)
