"""T-2169: the rebuild-from-gen-0 challenger. Gen N's seed is set against one rebuilt from gen-0 alone (gen 1's builder: no
ancestor, critiques, grid or lineage). Advisory: drift notes the comparison and select never reads it, so no tower's step order changes."""
import os

from helpers import CLEAN_READER, ForemanTestCase, read_text


def setUpModule():  # every put here passes its cold read (as test_genesis does)
    os.environ["PATH"] = CLEAN_READER + os.pathsep + os.environ["PATH"]


def tearDownModule():
    os.environ["PATH"] = os.environ["PATH"].replace(CLEAN_READER + os.pathsep, "", 1)


GEN0 = ("# Goal\n\ngo\n\n## 1. Standing rules\n\nMUST: full autonomy.\nNEVER: lower the guard.\n\n"
        "## 2. The capability spec\n\n1. **Initiative.** Find the real bugs. Then fix them.\n"
        "2. **Exhaustive thinking.** List every reading.\n\n## 3. The tower\n")


class GenesisGen2Challenger(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        from sampo import core as c
        self.p = c.find_project(self.repo)

    def tower(self):
        from sampo import rune
        return rune, rune.home(self.p)

    def test_challenge_rebuilds_gen_1_from_gen_0_alone_and_writes_both_files(self):
        rune, d = self.tower()
        rune.init(self.p, GEN0.encode())
        self.fm("genesis", "seed", "1")  # gen 1's seed: the builder the challenger reuses
        res = self.fm_json("genesis", "challenge", "1")
        self.assertTrue(os.path.isfile(os.path.join(d, "gen-1", "challenger.md")))
        report = read_text(res["path"])
        self.assertIn("Both name: #1, #2", report)
        self.assertIn("Only the seed names: none", report)
        self.assertIn("Only the challenger names: none", report)
        self.assertEqual(res["both"], ["1", "2"], res)

    def test_the_challenger_lists_only_gen_0s_capabilities_in_order(self):
        rune, d = self.tower()
        rune.init(self.p, GEN0.encode())
        self.fm("genesis", "seed", "1")
        self.fm("genesis", "challenge", "1")
        chal = read_text(os.path.join(d, "gen-1", "challenger.md"))
        rows = rune.ROW.findall(chal)
        self.assertEqual([r[2].strip() for r in rows], ["#1 Initiative", "#2 Exhaustive thinking"], chal)
        self.assertIn("rebuilt from gen-0 alone", chal)

    def test_a_seed_that_names_a_capability_the_challenger_does_not_is_reported(self):
        rune, d = self.tower()
        rune.init(self.p, GEN0.encode())
        self.fm("genesis", "seed", "1")
        # a hand-written gen 2 seed (fixture: put would also be fine) naming #9, which gen-0 alone never builds
        seed = ("# Seed\n\n| # | Mission file | Capabilities | Gaps closed (gap-map tier) | Depends on |\n|---|---|---|---|---|\n"
                "| 1 | mission-initiative.md | #1 | grid (3) | — |\n| 2 | mission-moonshot.md | #9 | pick (3) | 1 |\n")
        os.makedirs(os.path.join(d, "gen-2"), exist_ok=True)
        with open(os.path.join(d, "gen-2", "seed.md"), "w") as f:
            f.write(seed)
        res = self.fm_json("genesis", "challenge", "2")
        self.assertEqual(res["only_seed"], ["9"], res)
        self.assertEqual(res["both"], ["1"], res)
        self.assertEqual(res["only_challenger"], ["2"], res)

    def test_challenge_needs_its_seed_and_changes_no_tower_step(self):
        rune, d = self.tower()
        rune.init(self.p, GEN0.encode())
        before = rune.step(self.p)
        out = self.fm("genesis", "challenge", "1", check=False)
        self.assertNotEqual(out.returncode, 0, "no gen-1 seed yet: nothing to challenge")
        self.assertIn("needs gen-0.md and gen-1/seed.md", out.stderr + out.stdout)
        self.assertEqual(before, rune.step(self.p))
        self.fm("genesis", "seed", "1")
        step_before = rune.step(self.p)
        self.fm("genesis", "challenge", "1")
        self.assertEqual(step_before, rune.step(self.p), "the challenge moves no tower stage")
        self.assertFalse(os.path.exists(os.path.join(d, "gen-1", "drift.md")), "the challenge is advisory: no drift ran")

    def test_drift_compares_the_challenger_as_an_advisory_note(self):  # T-2169: drift reads challenge.md, never gates on it
        rune, d = self.tower()
        rune.init(self.p, GEN0.encode())
        self.fm("genesis", "seed", "1")
        self.fm("genesis", "challenge", "1")
        self.fm("genesis", "drift", "1")
        drift = read_text(os.path.join(d, "gen-1", "drift.md"))
        self.assertIn("challenger check (gen-0 alone), Both name: #1, #2", drift)
        self.assertIn("Verdict: clean", drift, "the challenger comparison never changes the verdict")
