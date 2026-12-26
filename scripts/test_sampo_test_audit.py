import pathlib
import tempfile
import unittest

from sampo_test_audit import audit


class Audit(unittest.TestCase):
    def check(self, source, times=None):
        with tempfile.TemporaryDirectory() as root:
            path = pathlib.Path(root) / "test_example.py"
            path.write_text(source)
            return audit(path.parent, times or {})

    def test_shadowed_classes_and_methods_are_distinct_from_equal_tests(self):
        report = self.check("""raise RuntimeError()
class Verify(TestCase):
    def test_missing(self): self.fail()
class Verify(TestCase):
    def test_live(self): self.fail()
    async def test_live(self): self.assertTrue(True)
class Other(TestCase):
    def test_live(self): self.assertTrue(True)
""")
        self.assertEqual(report["shadowed"], [
            {"name": "test_example.Verify", "line": 2, "replaced_at": 4},
            {"name": "test_example.Verify.test_live", "line": 5, "replaced_at": 6},
        ])
        self.assertEqual(report["scanned"], 2)

    def test_reports_equal_bodies_and_their_helper_without_running_them(self):
        report = self.check("""raise RuntimeError()
class Example(TestCase):
    def check(self):
        self.assertTrue(True)
    def test_a(self):
        self.check()
    def test_b(self):
        'same assertions'
        self.check()
""", {"test_example.Example": 10, "test_example.Example.test_b": 4.5})
        row, = report["duplicates"]
        self.assertEqual(row["same_class"], True)
        self.assertEqual(row["class_seconds"], 10)
        self.assertIsNone(row["method_seconds"])
        self.assertEqual(row["methods"][1]["measured_seconds"], 4.5)
        self.assertIsNone(row["methods"][0]["measured_seconds"])
        self.assertEqual(row["helpers"], ["test_example.Example.check"])

    def test_measured_groups_rank_by_method_time_ahead_of_incomplete_groups(self):
        report = self.check("""class SlowFixture(TestCase):
    def test_a(self): self.assertTrue(True)
    def test_b(self): self.assertTrue(True)
    def test_c(self): self.assertTrue(1)
    def test_d(self): self.assertTrue(1)
class FastFixture(TestCase):
    def test_a(self): self.assertTrue(2)
    def test_b(self): self.assertTrue(2)
""", {"test_example.SlowFixture": 100, "test_example.FastFixture": 10,
      "test_example.SlowFixture.test_a": 0.01, "test_example.SlowFixture.test_b": 0.02,
      "test_example.SlowFixture.test_c": 30, "test_example.SlowFixture.test_d": float("nan"),
      "test_example.FastFixture.test_a": 2, "test_example.FastFixture.test_b": 4})
        self.assertEqual([r["method_seconds"] for r in report["duplicates"]], [6, 0.03, None])

    def test_setup_candidates_rank_by_observed_class_cost_only(self):
        report = self.check("""class Fixture(TestCase):
    def setUp(self):
        self.data = 1
class One(Fixture):
    def test_simple(self):
        self.assertEqual(1, 1)
    def test_state(self):
        self.assertEqual(self.data, 1)
    def test_pass_fixture(self):
        helper(self)
class Two(Fixture):
    def test_other(self):
        self.assertEqual(1, 1)
""", {"test_example.One": 2, "test_example.Two": 7})
        self.assertFalse(report["duplicates"][0]["same_class"])
        first, second = report["setup_review"]
        self.assertEqual(first["class"], "test_example.Two")
        self.assertEqual(second["methods"], ["test_simple"])
        self.assertEqual(second["setup"], "test_example.Fixture.setUp")

    def test_different_decorators_and_dynamic_bodies_are_not_duplicates(self):
        report = self.check("""class Thing(TestCase):
    @skip('reason')
    def test_a(self):
        self.assertTrue(True)
    def test_b(self):
        self.assertTrue(True)
    def test_c(self): pass
    def test_d(self): pass
""")
        self.assertEqual(report["duplicates"], [])

    def test_unreadable_source_gives_an_incomplete_report(self):
        self.assertEqual(self.check("def test(")["unreadable"], ["test_example.py"])
