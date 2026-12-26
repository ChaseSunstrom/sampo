"""T-5195. Resolve express wait from actual train boundaries and the recorded lane set."""
import json
import time

from helpers import SampoTestCase
from sampo import core as c, measure


def train(start, at, express, accepted):
    return {"event": "land_train", "data": {"start": start, "at": at, "express": express,
                                            "accepted": accepted, "lanes": list(accepted)}}


class Express(SampoTestCase):
    def test_wait_is_the_union_of_ordinary_trains_inside_the_acceptance_gap(self):
        own = train(100, 120, ["x", "y"], {"x": 20, "y": 90, "ordinary": 5})
        rows = [own, train(20, 25, [], {"a": 10}), train(30, 50, [], {"b": 10}),
                train(45, 55, [], {"c": 12}), train(68, 70, [], {"d": 14}),
                train(71, 80, ["u"], {"u": 65}), train(91, 105, [], {"late": 81})]
        # The window applies to the measured landing. Its earlier queue history still counts.
        self.assertEqual(measure.MEASURES["express-behind"](rows, 110), [27, 0])
        self.assertEqual(measure.MEASURES["express-to-live"](rows, 110), [100, 30])

    def test_malformed_unlabelled_and_empty_trains_cannot_supply_a_delay(self):
        old = train(22, 28, [], {"old": 10})
        del old["data"]["express"]
        bad = [None, {}, old, train(30, 40, [], {}), train(1, 99, "x", {"x": 20}),
               train(3, 10, ["x"], {"x": True}), train(35, 31, [], {"t": 4}),
               train(39, 41, ["no"], {"x": 8}), train(50, 51, [None], {"n": 10})]
        for name in ("express-behind", "express-to-live"):
            self.assertEqual(measure.MEASURES[name](bad, 0), [])
        rows = bad + [train(70, 80, ["x", "x"], {"x": 20})]
        self.assertEqual(measure.MEASURES["express-behind"](rows, 0), [0])
        self.assertEqual(measure.MEASURES["express-to-live"](rows, 0), [60])

    def test_cli_bounds_the_worst_delay_but_the_median_time_to_live(self):
        self.fm("init")
        p = c.find_project(self.repo)
        now = int(time.time())
        for row in (train(now - 320, now - 300, [], {"a": now - 600}),
                    train(now - 100, now - 60, ["x", "y", "z"],
                          {"x": now - 420, "y": now - 180, "z": now - 120, "normal": now - 700})):
            c.log_event(p, "land_train", data=row["data"])
        report = self.fm("measure", "express-behind", "--max", "0", "--json", check=False)
        self.assertEqual(report.returncode, 1)
        data = json.loads(report.stdout)
        self.assertEqual((data["maximum"], data["count"], data["unit"]), (20, 3, "seconds"))
        self.assertIn("misses", data["verdict"])
        self.assertEqual(measure.summary(p, "express-behind")["value"], 20)
        self.assertIn("maximum 20 seconds", self.fm("measure", "express-behind", "--max", "20").stdout)
        self.assertIn("median 2.0 min", self.fm("measure", "express-to-live").stdout)
        self.assertEqual(measure.summary(p, "express-to-live")["value"], 2)
        help_text = self.fm("measure", "--help").stdout
        help_text = "-".join(part.strip() for part in help_text.split("-\n"))
        for word in ("express-to-live", "express-behind", "maximum"):
            self.assertIn(word, help_text)
