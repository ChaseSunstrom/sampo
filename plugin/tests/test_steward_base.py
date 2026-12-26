"""T-5124 (slice of T-4315, the steward): the shared model. `sampo steward train --shared` trains each head over every
project on the machine that the training lake keeps (never a sensitive or opted-out one) into the machine state folder,
never into a repo; a project with no finished tasks classifies from it at once, and one with history leans on its own rows
by the share n/(n+K)."""
import json
import os
import subprocess
import sys

from helpers import SampoTestCase

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "lib"))
from sampo import core as c  # noqa: E402
from sampo import steward as sw  # noqa: E402
from sampo import steward_base as sb  # noqa: E402

FROB = "Frobnicator queue drops item"
EXPORT = "Add export option to the report"


class SharedModel(SampoTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.n = 0

    def sub(self, name):
        root = os.path.join(self.tmp, name)
        os.makedirs(root)
        subprocess.run(["git", "init", "-q", "-b", "main", root], check=True)
        subprocess.run(["git", "-C", root, "config", "user.email", "t@e.com"], check=True)
        subprocess.run(["git", "-C", root, "config", "user.name", "t"], check=True)
        subprocess.run(["git", "-C", root, "commit", "-q", "--allow-empty", "-m", "init"], check=True)
        self.fm("init", cwd=root)
        return c.find_project(root)

    def task(self, p, title, typ, tier="S", status="done"):
        self.n += 1
        tid = f"T-{200 + self.n:04d}"
        b = c.Brief.new(tid, title, typ, tier, raw=title, status=status)
        os.makedirs(os.path.join(p.dir, "tasks"), exist_ok=True)
        with open(os.path.join(p.dir, "tasks", f"{tid}.md"), "w") as f:
            f.write(b.render())

    def history(self, p, n_fix=12, n_feature=12):
        for i in range(n_fix):
            self.task(p, f"{FROB} {i}", "FIX", "S")
        for i in range(n_feature):
            self.task(p, f"{EXPORT} {i}", "FEATURE", "M")

    def test_a_new_project_answers_from_the_shared_model_at_once(self):
        rich = self.sub("rich")
        self.history(rich)
        new = self.sub("fresh")
        before = sw.classify(new, f"{FROB} 99")
        self.assertEqual((before["source"], before["trained_on"]), ("priors", 0))
        res = sb.train_shared()
        self.assertEqual(res["projects"], 1, res)
        got = sw.classify(new, f"{FROB} 99")
        self.assertEqual((got["source"], got["type"], got["trained_on"]), ("shared", "FIX", 0), got)
        self.assertGreater(got["shared_on"], 0)
        self.assertGreater(got["type_p"], before["type_p"], "the shared history raised the answer's confidence")

    def test_the_shared_model_lives_in_the_state_folder_and_never_in_a_repo(self):
        rich = self.sub("rich")
        self.history(rich)
        res = sb.train_shared()
        self.assertTrue(res["path"].startswith(c.state_dir() + os.sep), res["path"])
        self.assertTrue(os.path.isfile(res["path"]))
        for root in (rich.root, self.repo):
            self.assertFalse(os.path.exists(os.path.join(root, "research", "models", "steward.json")), root)

    def test_a_sensitive_or_opted_out_project_never_enters_the_shared_weights(self):
        hidden = self.sub("hidden")
        self.history(hidden)
        c.update_meta(hidden, sensitive=True)
        quiet = self.sub("quiet")
        for i in range(12):
            self.task(quiet, f"Zorblax gizmo {i} wobbles", "SECURITY", "L")
        c.update_meta(quiet, lake_optout=True)
        res = sb.train_shared()
        self.assertEqual(res["projects"], 0, res)
        self.assertEqual(res["trained_on"], 0)
        with open(res["path"]) as f:
            model = json.load(f)
        self.assertEqual(model["heads"]["type"]["docs"], {}, "no row of a left-out project is in the weights")

    def test_a_project_with_history_leans_on_its_own_rows_by_share(self):
        rich = self.sub("rich")
        self.history(rich, n_fix=20, n_feature=0)  # the machine says FIX
        sb.train_shared()  # before the next two have finished tasks: the machine knows only the rich project
        own = self.sub("own")
        for i in range(60):  # this project calls its frobnicator work a FEATURE
            self.task(own, f"{FROB} {i}", "FEATURE", "M")
        sw.train(own)  # a project's own model is the one its own `steward train` writes
        self.assertEqual(sw.classify(own, f"{FROB} 99")["type"], "FEATURE", "its own 60 rows outweigh the machine's 20")
        thin = self.sub("thin")
        self.task(thin, f"{FROB} 1", "FEATURE", "M")
        sw.train(thin)
        self.assertEqual(sw.classify(thin, f"{FROB} 99")["type"], "FIX", "one row of its own does not outvote the machine")
        self.assertAlmostEqual(sb.share(60), 60 / (60 + sw.K))
        self.assertEqual(sb.share(0), 0.0)

    def test_an_unreadable_shared_model_reads_as_none(self):
        rich = self.sub("rich")
        self.history(rich)
        res = sb.train_shared()
        with open(res["path"], "w") as f:
            f.write('{"v":1,"trained_on":{"type":-3,"tier":0},"heads":{}}')
        got = sw.classify(self.sub("fresh"), f"{FROB} 99")
        self.assertEqual(got["source"], "priors")

    def test_the_cli_verb_trains_it(self):
        rich = self.sub("rich")
        self.history(rich)
        out = self.fm("steward", "train", "--shared", "--json", cwd=rich.root)
        res = json.loads(out.stdout)
        self.assertEqual(res["projects"], 1, res)
        self.assertGreater(res["trained_on"], 0)
