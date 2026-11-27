"""T-5042 (a slice of T-4308): a merge train runs the hook smoke (hooksmoke.run) on the merged tree before it fast-forwards.
A tree whose hooks cannot answer their payloads lands nothing and the refusal names the smoke failure; a green smoke adds
no gate run. Other projects (no plugin/hooks/hook in the merged tree) are not smoked."""
# map-links: plugin/lib/sampo/train.py, plugin/lib/sampo/hooksmoke.py
import os

import test_lane_train as tlt
from sampo import train

# a hook dispatcher stand-in: answers the smoke's four payloads like a sound tree (the guard refuses curl | sh, exit 2)
GOOD_HOOK = ("#!/usr/bin/env python3\nimport sys\nbody = sys.stdin.read()\n"
             "if sys.argv[1] == 'PreToolUse' and '| sh' in body:\n    sys.exit(2)\n")
# a hook that raises on every event: exit 1 with a traceback on stderr
BROKEN_HOOK = "#!/usr/bin/env python3\nraise RuntimeError('boom in the dispatcher')\n"
HOOK = os.path.join("plugin", "hooks", "hook")


# a hook that is sound only while another lane's BREAK file is in the tree (the root is three folders up from this file)
NEEDS_OTHER_LANE_HOOK = ("#!/usr/bin/env python3\nimport os, sys\n"
                         "root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))\n"
                         "if not os.path.exists(os.path.join(root, 'BREAK')):\n"
                         "    raise RuntimeError('needs the BREAK file of another lane')\n"
                         "if sys.argv[1] == 'PreToolUse' and '| sh' in sys.stdin.read():\n    sys.exit(2)\n")


class HookSmoke(tlt.TrainCase):
    def setUp(self):
        super().setUp()
        os.makedirs(os.path.join(self.repo, "plugin", "hooks"))
        with open(os.path.join(self.repo, HOOK), "w") as f:
            f.write(GOOD_HOOK)
        self.git("add", "plugin")
        self.git("commit", "-qm", "a Sampo-shaped tree with its hook")
        self.fm("lane", "mode", "gated")

    def test_a_merged_tree_whose_hooks_fail_the_smoke_lands_nothing_and_names_the_smoke_failure(self):
        bad = self.lane(1, HOOK, BROKEN_HOOK)
        r = self.train(bad, check=False, env={"FOREMAN_NO_BACKGROUND": "1"})
        self.assertNotEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("hook smoke", r.stderr + r.stdout)
        self.assertIn("SessionStart", r.stderr + r.stdout)
        self.assertEqual(self.gate_runs(), 0, "refused before the gate runs")
        with open(os.path.join(self.repo, HOOK)) as f:
            self.assertEqual(f.read(), GOOD_HOOK, "the broken hook never reached trunk")

    def test_the_tree_that_lands_is_smoked_after_the_gate_blame_drops_a_lane(self):
        # lane a's hook is sound only with lane b's BREAK in the tree: the merged pair passes the smoke, the gate blames b
        # and a lands alone, where its hook is broken. The landing tree is the one smoked, so nothing lands.
        a = self.lane(1, HOOK, NEEDS_OTHER_LANE_HOOK)
        b = self.lane(2, "BREAK")
        r = self.train(a, b, check=False, env={"FOREMAN_NO_BACKGROUND": "1"})
        self.assertNotEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("hook smoke", r.stderr + r.stdout)
        self.assertFalse(os.path.exists(os.path.join(self.repo, "BREAK")), "lane b did not land either")
        with open(os.path.join(self.repo, HOOK)) as f:
            self.assertEqual(f.read(), GOOD_HOOK, "lane a's broken hook never reached trunk")

    def test_a_green_smoke_adds_no_gate_run_and_the_lane_lands(self):
        ok = self.lane(1, "a.txt")
        r = self.train(ok, env={"FOREMAN_NO_BACKGROUND": "1"})
        self.assertTrue(os.path.exists(os.path.join(self.repo, "a.txt")), r.stdout + r.stderr)
        self.assertEqual(self.gate_runs(), 1, "the smoke is not a gate run: one train, one gate run")

    def test_a_tree_without_sampo_hooks_is_not_smoked(self):
        self.assertEqual(train._hook_smoke(os.path.join(self.tmp, "no-hooks-here")), "")

    def test_a_merged_tree_that_deleted_the_base_hook_is_refused_not_skipped(self):
        # T-5042 review: a lane that deletes or moves the hook leaves no hook to smoke; the base had one, so it is refused
        base = self.git("rev-parse", "HEAD").strip()
        why = train._hook_smoke(os.path.join(self.tmp, "no-hooks-here"), self.repo, base)
        self.assertIn("hook", why)
        self.assertIn("gone", why)

    def test_a_base_without_a_hook_still_skips_a_tree_without_one(self):
        self.git("rm", "-q", "-r", "plugin")
        self.git("commit", "-qm", "no hooks on trunk")
        base = self.git("rev-parse", "HEAD").strip()
        self.assertEqual(train._hook_smoke(os.path.join(self.tmp, "no-hooks-here"), self.repo, base), "")

    def test_a_lane_integrated_outside_the_train_is_not_refused_by_the_hook_smoke(self):
        # the smoke gates the train's merged tree only; fm serve's fast-forward (a lane integrated outside the train) does not
        # run it, so a hook-smoke failure the user never asked about cannot refuse that landing
        import inspect
        from sampo import serve
        self.assertNotIn("_hook_smoke", inspect.getsource(serve._integrate_lane))

    def test_a_merged_tree_that_lacks_the_hook_trunk_has_is_refused_even_when_the_base_lacked_it(self):
        # T-5042 audit (adversary): the train's base can predate a trunk commit that added the hook; the trunk's HEAD counts too
        self.git("rm", "-q", "-r", "plugin")
        self.git("commit", "-qm", "no hooks at the base")
        base = self.git("rev-parse", "HEAD").strip()
        os.makedirs(os.path.join(self.repo, "plugin", "hooks"))
        with open(os.path.join(self.repo, HOOK), "w") as f:
            f.write(GOOD_HOOK)
        self.git("add", "plugin")
        self.git("commit", "-qm", "trunk adds the hook after the base")
        why = train._hook_smoke(os.path.join(self.tmp, "no-hooks-here"), self.repo, base)
        self.assertIn("gone", why)

    def test_a_symlinked_hook_is_refused_before_anything_runs_it(self):
        # T-5042 audit (adversary): a lane that commits plugin/hooks/hook as a link would run a file outside its tree
        wt = os.path.join(self.tmp, "linked")
        os.makedirs(os.path.join(wt, "plugin", "hooks"))
        target = os.path.join(self.tmp, "outside-hook")
        with open(target, "w") as f:
            f.write(GOOD_HOOK)
        os.symlink(target, os.path.join(wt, HOOK))
        base = self.git("rev-parse", "HEAD").strip()
        why = train._hook_smoke(wt, self.repo, base)
        self.assertIn("symlink", why)

    def test_a_hook_reached_through_a_symlinked_folder_is_refused_too(self):
        # T-5042 audit (adversary): plugin/hooks as a link to a folder outside the tree; isfile follows it, so only the
        # resolved path shows the hook is not the tree's own
        wt = os.path.join(self.tmp, "linked-dir")
        os.makedirs(os.path.join(wt, "plugin"))
        outside = os.path.join(self.tmp, "outside-hooks")
        os.makedirs(outside)
        with open(os.path.join(outside, "hook"), "w") as f:
            f.write(GOOD_HOOK)
        os.symlink(outside, os.path.join(wt, "plugin", "hooks"))
        base = self.git("rev-parse", "HEAD").strip()
        self.assertIn("symlink", train._hook_smoke(wt, self.repo, base))

    def test_a_gate_that_dirties_the_scratch_tree_does_not_change_what_the_smoke_checks(self):
        # T-5042 audit (adversary): the smoke checks the tree that lands (the committed tip), not what a gate left in the
        # scratch tree: the gate here copies a broken hook over the lane's sound one, and the sound lane still lands
        broken = os.path.join(self.tmp, "broken-hook")
        with open(broken, "w") as f:
            f.write(BROKEN_HOOK)
        self.fm("check", "add", f"cp {broken} {HOOK}")
        ok = self.lane(1, "a.txt")
        r = self.train(ok, check=False, env={"FOREMAN_NO_BACKGROUND": "1"})
        self.assertTrue(os.path.exists(os.path.join(self.repo, "a.txt")), r.stdout + r.stderr)
        with open(os.path.join(self.repo, HOOK)) as f:
            self.assertEqual(f.read(), GOOD_HOOK)

    def test_the_refusal_names_the_smoke_failure_without_raw_control_sequences(self):
        # T-5042 audit (adversary): a hook's stderr is copied into the refusal; terminal control sequences are stripped
        from unittest import mock
        with mock.patch.object(train.hooksmoke, "run", return_value=(False, "boom\x1b]0;pwned\x07 in the dispatcher")):
            why = train._hook_smoke(os.path.join(self.repo), self.repo, None)
        self.assertIn("boom", why)
        self.assertNotIn("\x1b", why)
        self.assertNotIn("\x07", why)

    def test_a_gitignored_leftover_of_a_gate_does_not_reach_the_smoke(self):
        # T-5042 audit (adversary): clean without -x kept a gitignored file the gate wrote, and the smoke read it
        leftover_hook = GOOD_HOOK.replace(
            "import sys\n",
            "import sys, os\nif os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'leftover.ignored')):\n"
            "    raise RuntimeError('a gate left a gitignored file behind')\n", 1)
        with open(os.path.join(self.repo, ".gitignore"), "w") as f:
            f.write("*.ignored\n")
        self.git("add", ".gitignore")
        self.git("commit", "-qm", "ignore the leftovers of gates")
        ok = self.lane(1, HOOK, leftover_hook)
        self.fm("check", "add", f"touch {os.path.join('plugin', 'hooks', 'leftover.ignored')}")
        r = self.train(ok, check=False, env={"FOREMAN_NO_BACKGROUND": "1"})
        with open(os.path.join(self.repo, HOOK)) as f:
            self.assertEqual(f.read(), leftover_hook, r.stdout + r.stderr)
        self.assertFalse(os.path.exists(os.path.join(self.repo, "plugin", "hooks", "leftover.ignored")))

    def test_a_green_train_smokes_its_merged_tree_once_when_no_blame_rebuilt_it(self):
        # T-5042 performance (reviewer): the tree that lands is the tree the first smoke read; no second pass then.
        # The hook appends one line per run: four payloads make one smoke
        count = os.path.join(self.tmp, "smoke-count")
        counting = GOOD_HOOK.replace("import sys\n", f"import sys\nopen({count!r}, 'a').write('x')\n", 1)
        ok = self.lane(1, HOOK, counting)
        r = self.train(ok, env={"FOREMAN_NO_BACKGROUND": "1"})
        self.assertTrue(os.path.exists(os.path.join(self.repo, HOOK)), r.stdout + r.stderr)
        with open(count) as f:
            self.assertEqual(len(f.read()), 4, "one smoke of four payloads, not two")
