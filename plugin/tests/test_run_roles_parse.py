"""T-10521 (role runners 1/3 of T-6423): `sampo run --roles build=N,land=M,chores=K` parses into caps; build=N is the lane
pool width (what --parallel N gives), land stays the one merge worker, chores is parsed and kept for its pool (T-10522)."""
import argparse
import json
import os
import unittest

from helpers import ForemanTestCase

from sampo import cli
from sampo import roles


class ParseRoles(unittest.TestCase):
    def test_a_full_spec_parses_into_caps(self):
        self.assertEqual(roles.parse_roles("build=3,land=1,chores=2"), {"build": 3, "land": 1, "chores": 2})

    def test_a_partial_spec_holds_only_the_roles_typed_and_spaces_are_fine(self):
        self.assertEqual(roles.parse_roles("build=2"), {"build": 2})
        self.assertEqual(roles.parse_roles(" chores = 4 , build=1 "), {"chores": 4, "build": 1})

    def test_zero_is_a_cap_when_another_role_runs(self):
        self.assertEqual(roles.parse_roles("build=2,chores=0"), {"build": 2, "chores": 0})

    def test_each_bad_spec_is_refused_naming_the_problem(self):
        bad = {
            "build=2,build=3": "repeated",
            "lunch=1": "unknown role",
            "build=two": "not a whole number",
            "build=-1": "negative",
            "build=1.5": "not a whole number",
            "build=": "not a whole number",
            "build": "role=N",
            "land=2": "land",
            "build=0,land=0,chores=0": "all zero",
            "build=0": "all zero",
            "": "empty",
            "build=2,,land=1": "empty",
            "build=²": "not a whole number",  # a superscript two: int() refuses it, isdigit() does not
            "build=" + "9" * 40: "too large",
        }
        for text, word in bad.items():
            with self.subTest(text=text):
                with self.assertRaises(cli.UsageError) as cm:
                    roles.parse_roles(text)
                self.assertIn(word, str(cm.exception))
                self.assertIn("--roles", str(cm.exception))

    def test_land_above_one_names_the_one_at_a_time_train(self):
        with self.assertRaises(cli.UsageError) as cm:
            roles.parse_roles("build=2,land=2")
        self.assertIn("one lane at a time", str(cm.exception))


class ApplyRoles(unittest.TestCase):
    def ns(self, **kw):
        return argparse.Namespace(**{"roles": None, "parallel": 1, **kw})

    def test_build_sets_the_pool_width_like_parallel(self):
        a = self.ns(roles="build=3,land=1,chores=2")
        roles.apply_roles(a)
        self.assertEqual(a.parallel, 3)
        self.assertEqual(a.role_caps, {"build": 3, "land": 1, "chores": 2})

    def test_without_roles_the_args_are_untouched(self):
        a = self.ns(parallel=2)
        roles.apply_roles(a)
        self.assertEqual(a.parallel, 2)
        self.assertIsNone(getattr(a, "role_caps", None))

    def test_roles_without_build_leave_the_width_alone(self):
        a = self.ns(roles="chores=2,land=1", parallel=2)
        roles.apply_roles(a)
        self.assertEqual(a.parallel, 2)

    def test_a_parallel_that_disagrees_with_build_is_refused(self):
        with self.assertRaises(cli.UsageError) as cm:
            roles.apply_roles(self.ns(roles="build=3", parallel=2))
        self.assertIn("--parallel", str(cm.exception))
        a = self.ns(roles="build=2", parallel=2)  # the same number says it twice: fine
        roles.apply_roles(a)
        self.assertEqual(a.parallel, 2)

    def test_a_build_or_land_of_zero_waits_for_its_pool(self):
        for text in ("build=0,land=1", "build=2,land=0", "build=0,chores=2"):
            with self.subTest(text=text):
                with self.assertRaises(cli.UsageError) as cm:
                    roles.apply_roles(self.ns(roles=text))
                self.assertIn("T-10522", str(cm.exception))


class RunRoles(ForemanTestCase):
    def run_roles(self, *argv):
        self.fm("init")
        return self.fm("run", *argv, check=False, env={"PATH": os.environ["PATH"]})

    def test_a_bad_roles_value_is_a_usage_error_before_anything_runs(self):
        for text, word in (("land=2", "land"), ("build=1,build=2", "repeated"), ("x=1", "unknown role"),
                           ("build=0,land=0,chores=0", "all zero")):
            with self.subTest(text=text):
                r = self.run_roles("--roles", text)
                self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
                self.assertIn(word, r.stdout + r.stderr)

    def test_a_queued_chore_runs_only_when_the_run_has_a_chores_cap(self):  # T-10522: the pool T-10521 had no place for
        from sampo import core as c
        self.fm("init")
        p = c.find_project(self.repo)
        self.fm("chores", "add", "--", "status")
        self.fm("chores", "add", "--", "status", "--no-such-option")
        r = self.run_roles("--roles", "build=1")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual([x["status"] for x in roles.load_chores(p)], ["queued", "queued"], "no chores=K, no chore")
        r = self.run_roles("--roles", "build=1,chores=2")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        good, bad = roles.load_chores(p)
        self.assertEqual((good["status"], good["exit"]), ("done", 0), good)
        self.assertEqual(bad["status"], "failed", bad)
        self.assertNotIn(bad["exit"], (0, None), "it ran and its own exit code is on record")

    def test_the_cli_parser_accepts_roles_and_the_caps_reach_the_run(self):
        # the user-visible path: argparse must know --roles (the unit tests above call apply_roles on a Namespace)
        r = self.run_roles("--roles", "build=1,chores=2")
        self.assertNotIn("unrecognized arguments", r.stdout + r.stderr)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_the_flag_is_in_run_help(self):
        r = self.fm("run", "--help")
        self.assertIn("--roles", r.stdout)
        self.assertIn("build=N", r.stdout)

    def test_a_service_unit_refuses_a_bad_roles_value_before_it_is_written(self):
        r = self.fm("run", "--service", "on", "--roles", "land=3", check=False)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("land", r.stdout + r.stderr)

    def test_the_caps_reach_the_state_a_raise_of_max_reads(self):
        from sampo import core as c
        from sampo import serve
        self.fm("init")
        p = c.find_project(self.repo)
        serve._publish_run(p, 10, 0, 0, roles={"build": 2, "land": 1})
        with open(os.path.join(p.dir, serve.RUN_STATE), encoding="utf-8") as f:
            self.assertEqual(json.load(f)["roles"], {"build": 2, "land": 1})
        self.assertIsNotNone(serve._run_state(p), "the extra key leaves the state readable")
        serve._publish_run(p, 10, 0, 0)
        with open(os.path.join(p.dir, serve.RUN_STATE), encoding="utf-8") as f:
            self.assertNotIn("roles", json.load(f), "a run without --roles writes the state it always did")


if __name__ == "__main__":
    unittest.main()
