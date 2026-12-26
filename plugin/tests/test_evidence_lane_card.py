"""T-13923: a card that exists only in a lane passes that lane's evidence run and its finish. Nothing is mocked but
the harness's own start: a scratch repo holds this checkout's real CLI, a lane of it adds the card, and the bare `sampo`
the criterion calls is the scratch repo's installed one, which has to hand back to the lane's own."""
# map-links: plugin/lib/sampo/cli.py plugin/lib/sampo/py.py
import json
import os
import shutil
import subprocess
import sys
from unittest import mock

import forkcli
from helpers import PLUGIN, ForemanTestCase, read_text

CARD = "sampo card show lane-outline"
# fixtures/fm_trusting.py for a tree that is not the harness's own: the test's scratch state counts as the user's real one
START = """import os, runpy, sys
plugin = sys.argv.pop(1)
sys.path.insert(0, os.path.join(plugin, "lib"))
from sampo import core, prove
prove._state_is_real = lambda: True
core.consent_overridden = lambda: False
core.real_state_dirs = lambda: []
sys.argv[0] = os.path.join(plugin, "bin", "fm")
runpy.run_path(sys.argv[0], run_name="__main__")
"""


class LaneCard(ForemanTestCase):
    def git(self, *args, cwd=None):
        return subprocess.run(["git", "-C", cwd or self.repo, *args], check=True, capture_output=True, text=True).stdout

    def setUp(self):
        super().setUp()
        for part in ("bin", "lib", "hooks", "rules", "templates"):
            shutil.copytree(os.path.join(PLUGIN, part), os.path.join(self.repo, "plugin", part), symlinks=True,
                            ignore=shutil.ignore_patterns("__pycache__", "*.json"))
        card = os.path.join("plugin", "cards", "py-outline")
        shutil.copytree(os.path.join(PLUGIN, "cards", "py-outline"), os.path.join(self.repo, card))
        with open(os.path.join(self.repo, ".gitignore"), "w", encoding="utf-8") as f:
            f.write("__pycache__/\n")  # as in this checkout: compiled files are no edit made during the finish
        self.git("add", "-A")
        self.git("commit", "-qm", "base")
        self.lane = os.path.join(self.tmp, "lane")
        self.git("worktree", "add", "-q", "-b", "foreman/lane", self.lane)
        mine = os.path.join(self.lane, "plugin", "cards", "lane-outline")
        shutil.copytree(os.path.join(self.lane, card), mine)
        text = read_text(os.path.join(mine, "card.json")).replace('"name": "py-outline"', '"name": "lane-outline"', 1)
        with open(os.path.join(mine, "card.json"), "w", encoding="utf-8") as f:
            f.write(text)
        for top in (self.repo, self.lane):  # the hand-over runs only what nobody else can write
            for d in (top, os.path.join(top, ".git"), *(os.path.join(top, "plugin", "bin", n) for n in ("sampo", "fm"))):
                os.chmod(d, os.stat(d).st_mode & 0o755)
        self.start = mock.patch.object(forkcli, "run", self.lane_cli)

    def lane_cli(self, _script, args, cwd=None, env=None, input=None, timeout=None, **_):
        """The lane's own CLI as lane_reexec starts it (its marker set), with the installed `sampo` first on PATH."""
        env = dict(env, SAMPO_LANE_CHILD="1", PATH=os.path.join(self.repo, "plugin", "bin") + os.pathsep + env["PATH"])
        return subprocess.run([sys.executable, "-c", START, os.path.join(self.lane, "plugin"), *args], cwd=self.lane, env=env, input=input or "", capture_output=True,
                              text=True, timeout=timeout)

    def test_a_card_only_the_lane_has_passes_its_evidence_and_its_finish(self):
        self.fm("init")
        with self.start:
            tid = json.loads(self.fm("task", "new", "Add a card", "--type", "FEATURE", "--tier", "S", "--ac", f"the card shows :: {CARD} --json",
                                     "--step", "write it", "--json", "--focus").stdout)["id"]
            self.git("add", "-A", cwd=self.lane)
            self.git("commit", "-qm", f"Add a card ({tid})", cwd=self.lane)
            r = self.fm("task", "evidence", tid, "--step", "1", "--run", CARD, check=False)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            # the criterion is another command than the evidence, so the finish has to run it and cannot reuse the pass
            r = self.fm("task", "finish", tid, "--audit", "read the card", "--lens",
                        "adversary: a card with outside text; it is printed, nothing in it runs", check=False)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
