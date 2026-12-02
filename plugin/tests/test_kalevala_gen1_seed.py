"""T-3212: a fresh tower's gen-1 seed is written by Kalevala as a job, from gen-0 alone. Before, rune.step left it to a
session's put (T-3081 ANDON): a new tower had no grid, critiques or ancestor, so no session had anything to build it from."""
import os
from unittest import mock

from helpers import CLEAN_READER, ForemanTestCase, read_text
from sampo import models


def setUpModule():  # every put here passes its cold read (as test_genesis does)
    os.environ["PATH"] = CLEAN_READER + os.pathsep + os.environ["PATH"]


def tearDownModule():
    os.environ["PATH"] = os.environ["PATH"].replace(CLEAN_READER + os.pathsep, "", 1)


GEN0 = ("# Goal\n\ngo\n\n## 1. Standing rules\n\nMUST: full autonomy.\nNEVER: lower the guard.\n\n"
        "## 2. The capability spec\n\n1. **Initiative.** Find the real bugs. Then fix them.\n"
        "2. **Exhaustive thinking.** List every reading.\n"
        "3. **Taste.** Picks good names.\n\n## 3. The tower\n")


class GenOneSeedIsAJob(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        from sampo import core as c
        self.p = c.find_project(self.repo)

    def start(self, gen0=GEN0):
        """A tower with gen-0 and its spec.md (gen-0's exam spec comes before gen 1's seed)."""
        from sampo import rune
        rune.init(self.p, gen0.encode())
        with open(os.path.join(rune.home(self.p), "spec.md"), "w", encoding="utf-8") as f:
            f.write("# Spec\n")
        return rune

    @staticmethod
    def caps(seed):
        """The capability column of the Missions rows that name a capability (the moonshot row names none)."""
        from sampo import rune
        return [r[2].strip() for r in rune.ROW.findall(seed) if "#" in r[2]]

    def test_a_fresh_tower_steps_to_a_seed_job_for_gen_1(self):
        rune = self.start()
        s = rune.step(self.p)
        self.assertEqual((s["stage"], s["gen"], s["command"]), ("seed", 1, "fm genesis seed 1"), s)
        self.assertEqual(s["kind"], "ok")

    def test_kalevala_runs_that_step_as_a_job_and_no_session(self):
        from sampo import kalevala
        rune = self.start()
        st = rune.step(self.p)
        with mock.patch.object(models, "open_here", return_value=True):  # T-5584: the seed's cold read is a Claude call
            argv = kalevala.job_argv("memory", st)
            self.assertEqual(argv[-5:], ["genesis", "seed", "1", "--tower", "memory"], argv)
            self.assertIsNone(kalevala.session_argv("memory", st), "a job is not a headless session")

    def test_a_gen_2_seed_job_waits_on_claude_bench_too(self):
        # gen 2+ seeds were jobs before T-3212; their cold read is a Claude call, so the same gate holds for them
        from sampo import kalevala
        st = {"stage": "seed", "gen": 2, "command": "fm genesis seed 2", "kind": "ok", "action": "write gen-2/seed.md"}
        with mock.patch.object(models, "open_here", return_value=False):
            self.assertIsNone(kalevala.job_argv("memory", st))
        with mock.patch.object(models, "open_here", return_value=True):
            self.assertEqual(kalevala.job_argv("memory", st)[-5:], ["genesis", "seed", "2", "--tower", "memory"])

    def test_gen_1_seed_job_runs_with_claude_bench_off_because_it_makes_no_claude_call(self):  # T-3212 review
        from sampo import kalevala
        rune = self.start()
        st = rune.step(self.p)
        with mock.patch.object(models, "open_here", return_value=False):
            self.assertEqual(kalevala.job_argv("memory", st)[-5:], ["genesis", "seed", "1", "--tower", "memory"],
                             "a fresh tower runs its gen-1 seed unattended: gen 1 is built from gen-0 alone")
            self.assertIsNone(kalevala.session_argv("memory", st), "a job is not a headless session")

    def test_a_named_towers_job_command_writes_its_own_gen_1(self):
        from sampo import kalevala, rune
        rune.set_tower("memory")
        try:
            rune.init(self.p, GEN0.encode())
            with open(os.path.join(rune.home(self.p), "spec.md"), "w", encoding="utf-8") as f:
                f.write("# Spec\n")
            with mock.patch.object(models, "open_here", return_value=True):
                argv = kalevala.job_argv("memory", rune.step(self.p))
            self.assertEqual(argv[-5:], ["genesis", "seed", "1", "--tower", "memory"], argv)
            self.fm("genesis", "seed", "1", "--tower", "memory")  # the job's own command, run for this tower
            self.assertTrue(os.path.isfile(os.path.join(rune.home(self.p), "gen-1", "seed.md")))
        finally:
            rune.set_tower(None)

    def test_a_capability_named_moonshot_does_not_take_the_moonshot_file(self):
        rune = self.start("go\n\n## 2. The capability spec\n\n1. **Moonshot.** x.\n2. **Taste.** y.\n\n## 3. The tower\n")
        seed = read_text(rune.seed(self.p, 1)["path"])
        files = [r[1] for r in rune.ROW.findall(seed)]
        self.assertEqual(len(files), len(set(files)), files)
        self.assertEqual(files.count("mission-moonshot"), 1, files)  # the moonshot row keeps its file; the capability gets -2

    def test_gen_1_is_written_from_gen_0_alone_and_points_to_gen_0_for_its_constraints(self):
        rune = self.start()
        path = rune.seed(self.p, 1)["path"]
        seed = read_text(path)
        self.assertEqual(self.caps(seed), ["#1 Initiative", "#2 Exhaustive thinking", "#3 Taste"], seed)
        self.assertLessEqual(len(self.caps(seed)), rune.COVER)
        self.assertIn("Written by fm genesis seed 1 from gen-0's seed", " ".join(seed.split()))
        self.assertIn("gen-0", seed, "the seed points at gen-0 for its goal, MUSTs and NEVERs")
        self.assertEqual(rune._constraints(seed), [], "a seed adds no MUST/NEVER line of its own (drift would flag it)")

    def test_the_seed_is_never_overwritten(self):
        from sampo import rune
        rune.init(self.p, GEN0.encode())
        rune.seed(self.p, 1)
        with self.assertRaises(ValueError) as err:
            rune.seed(self.p, 1)
        self.assertIn("never overwrites", str(err.exception))

    def test_the_step_moves_on_once_the_seed_exists(self):
        rune = self.start()
        rune.seed(self.p, 1)
        self.assertNotEqual(rune.step(self.p)["command"], "fm genesis seed 1")

    def test_gen_0_with_one_capability_still_gets_a_seed_job(self):
        rune = self.start("go\n\n## 2. The capability spec\n\n1. **Taste.** Picks good names.\n\n## 3. The tower\n")
        path = rune.seed(self.p, 1)["path"]
        self.assertEqual(self.caps(read_text(path)), ["#1 Taste"])

    def test_the_tower_aspect_ranks_its_capabilities_first(self):
        # A tower's gen-0 is the root's plus '## Aspect'; its gen 1 works the aspect's capabilities first
        gen0 = GEN0.replace("3. **Taste.** Picks good names.\n", "3. **Taste.** Picks good names.\n"
                            "4. **Memory recall.** Keeps what the user said.\n") + "\n## Aspect\nMemory: this tower's focus.\n"
        rune = self.start(gen0)
        seed = read_text(rune.seed(self.p, 1)["path"])
        self.assertEqual(self.caps(seed)[0], "#4 Memory recall", seed)
        self.assertEqual(self.caps(seed)[1:], ["#1 Initiative", "#2 Exhaustive thinking", "#3 Taste"], "file order otherwise")

    def test_a_gen_0_that_names_no_capability_is_refused(self):
        rune = self.start("go\n\n## 2. The capability spec\n\nNo numbered list here.\n")
        with self.assertRaises(ValueError) as err:
            rune.seed(self.p, 1)
        self.assertIn("names no capability", str(err.exception))
        self.assertFalse(os.path.exists(os.path.join(rune.home(self.p), "gen-1", "seed.md")))

    def test_a_bar_in_a_capability_name_keeps_its_row_whole(self):
        rune = self.start("go\n\n## 2. The capability spec\n\n1. **Foo | bar.** Does it.\n\n## 3. The tower\n")
        seed = read_text(rune.seed(self.p, 1)["path"])
        self.assertEqual(self.caps(seed), ["#1 Foo / bar"], seed)

    def test_a_zero_capability_gen_0_is_a_fatal_step_naming_the_fix(self):
        rune = self.start("go\n\n## 2. The capability spec\n\nNo numbered list here.\n")
        s = rune.step(self.p)
        self.assertEqual(s["kind"], "fatal", s)
        self.assertIn("names no capability", s["action"])
        self.assertIn("--tower", s["command"], "gen-0 is sealed: the fix names a new tower, not init again")
        self.assertFalse(os.path.exists(os.path.join(rune.home(self.p), "gen-1", "seed.md")))

    def test_the_job_command_writes_gen_1s_seed_from_a_fresh_tower(self):
        # the argv Kalevala runs for the step (kalevala.job_argv) is 'fm genesis seed 1': run it, see the file
        rune = self.start()
        self.fm("genesis", "seed", "1")
        seed = os.path.join(rune.home(self.p), "gen-1", "seed.md")
        self.assertTrue(os.path.isfile(seed), "the job's command writes gen-1/seed.md with no session")
        self.assertNotEqual(rune.step(self.p)["command"], "fm genesis seed 1", "the step moves on once the job wrote it")

    def test_an_aspect_that_shares_no_word_keeps_file_order(self):
        gen0 = GEN0 + "\n## Aspect\nZebra: nothing shared.\n"
        seed = read_text(self.start(gen0).seed(self.p, 1)["path"])
        self.assertEqual(self.caps(seed), ["#1 Initiative", "#2 Exhaustive thinking", "#3 Taste"], seed)

    def test_suffixed_slugs_that_collide_still_give_each_mission_its_own_file(self):
        rune = self.start("go\n\n## 2. The capability spec\n\n1. **A 3.** x.\n2. **A.** y.\n3. **A!.** z.\n\n## 3. The tower\n")
        seed = read_text(rune.seed(self.p, 1)["path"])
        files = [r[1] for r in rune.ROW.findall(seed) if "#" in r[2]]
        self.assertEqual(len(files), 3, files)
        self.assertEqual(len(files), len(set(files)), files)

    def test_capabilities_that_slug_alike_get_their_own_mission_files(self):
        rune = self.start("go\n\n## 2. The capability spec\n\n1. **Foo bar.** A.\n2. **Foo-bar.** B.\n\n## 3. The tower\n")
        seed = read_text(rune.seed(self.p, 1)["path"])
        files = [r[1] for r in rune.ROW.findall(seed) if "#" in r[2]]
        self.assertEqual(len(files), 2, files)
        self.assertEqual(len(files), len(set(files)), files)

