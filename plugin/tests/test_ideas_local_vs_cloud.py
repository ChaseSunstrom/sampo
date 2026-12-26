"""T-2921 (T-2910 criterion 3): the head-to-head for `sampo ideas --model local` against the cloud arm, on the same pack and
lenses. Each arm books its own children under its own model, the local arm never calls claude -p, and the two arms
produce the same shape of run. A stubbed local endpoint and a stubbed claude stand in for the live models; the
40-idea blind-judged numbers need the local model up, which this machine does not run."""
import argparse
import glob
import json
import os
import shutil
import time
import warnings
from unittest import mock

from helpers import ForemanTestCase, read_text
import test_ideas as ti  # the claude stub and the local profile the local arm's stubs use (not its test classes)
from sampo import core as c


def _manifests(p):
    return [json.loads(read_text(m)) for m in sorted(glob.glob(os.path.join(p.dir, "research", "brainstorm-*", "manifest.json")))]


class IdeasHeadToHead(ForemanTestCase):
    def setUp(self):
        super().setUp()
        bindir = os.path.join(self.tmp, "bin")
        os.makedirs(bindir)
        with open(os.path.join(bindir, "claude"), "w") as f:
            f.write(ti.STUB)
        os.chmod(os.path.join(bindir, "claude"), 0o755)
        self.log = os.path.join(self.tmp, "stub.log")
        self.env = {"PATH": bindir + os.pathsep + os.environ["PATH"], "STUB_LOG": self.log}
        self.pack = os.path.join(self.tmp, "pack.md")
        with open(self.pack, "w") as f:
            f.write("Project: a tiny calculator app.\nUser: super improve it\n")
        self.fm("init")
        self.p = c.find_project(self.repo)
        self.lenses = ["reliability", "bold bets"]

    def calls(self):
        return [json.loads(x) for x in read_text(self.log).splitlines()] if os.path.exists(self.log) else []

    def cloud(self):
        res = json.loads(self.fm("ideas", "--pack", self.pack, *sum((["--lens", x] for x in self.lenses), []),
                                 "--model", "haiku", "--json", env=self.env).stdout)
        return res

    def local(self):
        from sampo import ideas, models, moonscale
        args = argparse.Namespace(pack=self.pack, lens=self.lenses, model="local", rounds=1, dry=3, seen=None,
                                  seen_latest=None, deepen=1, falsify=True, crossbreed=True, timeout=30,
                                  project=self.p.slug, json=False)
        asked = []
        prof = dict(ti.IdeasLocal.PROFILE, base_url="https://127.0.0.1:9/v1", own=True)

        def complete(pr, msgs, **k):
            asked.append(pr["name"])
            if msgs[-1]["content"].startswith("KILL"):
                return {"text": "1: run it once"}
            return {"text": "- **Local idea %d** — FEATURE — value 4 — effort S — risk low — category: speed" % len(asked)}
        with mock.patch.dict(os.environ, {"MOONS_LOCAL": "jarvis", "MOONS_TEST_KEY": "k", **self.env}), \
                mock.patch.object(models, "resolve", return_value=prof), \
                mock.patch.object(moonscale, "_up", return_value=True), \
                mock.patch.object(models, "complete", side_effect=complete), \
                mock.patch("sys.stdout"):
            ideas.cmd_ideas(args)
        return asked

    def test_named_local_lenses_run_with_an_empty_path(self):
        # T-14495: exercise profile resolution, both prompts and the chat parser with transport stubbed.
        from sampo import ideas, models, moonscale
        args = argparse.Namespace(pack=self.pack, lens=self.lenses, model="local", rounds=1, dry=3, seen=None,
                                  timeout=30, project=self.p.slug, json=False)
        url = "http://127.0.0.1:8080/v1"
        profile = {"base_url": url, "model": "tiny", "purposes": ["text"], "tools": False,
                   "slots": 1}  # a width: the slot probe (T-4251) would post its own streams first
        with open(os.path.join(self.tmp, "models.json"), "w") as f:
            json.dump({"profiles": {"brainstorm": profile}}, f)
        idea = "- **Local idea** — FEATURE — value 4 — effort S — risk low — category: speed"
        reply = {"choices": [{"message": {"content": idea}, "finish_reason": "stop"}]}
        with mock.patch.dict(os.environ, PATH="", MOONS_LOCAL="brainstorm"), \
                mock.patch.object(models, "foreman_home", return_value=self.tmp), \
                mock.patch.object(moonscale, "_up", return_value=True), \
                mock.patch.object(models, "_own_post", return_value=reply) as post, \
                mock.patch.object(ideas, "run_child", side_effect=AssertionError("paid fallback")), \
                mock.patch("sys.stdout"), warnings.catch_warnings(record=True) as seen:
            warnings.simplefilter("always", ResourceWarning)
            self.assertIsNone(shutil.which("claude"))
            ideas.cmd_ideas(args)
        self.assertFalse([str(w.message) for w in seen if w.category is ResourceWarning and self.pack in str(w.message)])
        self.assertEqual(post.call_count, len(self.lenses))
        for call, lens in zip(post.call_args_list, self.lenses):
            self.assertEqual(call.args[1], url + "/chat/completions")
            self.assertEqual(call.args[2]["messages"][-1]["content"], ideas.lens_prompt(lens))
        manifest, = _manifests(self.p)
        self.assertEqual(manifest["children"], [{"detail": lens, "model": "brainstorm"} for lens in self.lenses])

    def test_the_same_pack_and_lenses_book_the_same_run_shape_on_each_arm(self):
        cloud = self.cloud()
        cloud_calls = len(self.calls())
        time.sleep(1.1)  # a run's folder is named to the second: the two arms must not share one
        asked = self.local()
        self.assertTrue(cloud["results"] and all(r["ok"] for r in cloud["results"]), cloud)
        self.assertGreater(cloud_calls, 0, "the cloud arm runs claude -p children")
        by_model = {m["model"]: m for m in _manifests(self.p)}
        self.assertEqual(set(by_model), {"haiku", "local"})  # the manifest names each arm's --model
        self.assertEqual(set(asked), {"jarvis"}, "every local ask went to the local profile")
        self.assertEqual(len(by_model["local"]["children"]), len(asked), "and every one is booked")
        self.assertEqual({k["model"] for k in by_model["local"]["children"]}, {"jarvis"})
        self.assertEqual(by_model["haiku"]["lenses"], by_model["local"]["lenses"], "the same lenses on both arms")
        written = "".join(read_text(f) for f in glob.glob(os.path.join(self.p.dir, "research", "brainstorm-*", "*.md")))
        self.assertIn("Local idea", written, "the local arm's ideas are written beside the cloud arm's")
        self.assertIn("Idea for reliability", written)
        self.assertEqual(len(self.calls()), cloud_calls, "the local arm never calls claude -p")
