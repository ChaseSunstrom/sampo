"""T-5906: a local lane that stops is resumed or recovered as a local run (`sampo lane local ID`), never as a Claude agent;
its stopped run's process record is cleared; and the commit's LESSON and NUMBERS trailers come from the run, not a bare none.

Kept apart from test_lanes.py (the LocalBuilder class there covers the brief itself)."""
import argparse
import contextlib
import io
import json
import os
import subprocess
import tempfile
import shutil
from unittest import mock

from helpers import ForemanTestCase

from sampo import core as c
from sampo import lanes as slanes
from sampo import smith


class LocalBuilderResume(ForemanTestCase):
    """T-5906: the resume of a local lane (its branch kept) keeps it local unless the local run escalated to Claude."""

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.fm("lane", "max", "20")
        self.p = c.find_project(self.repo)

    def task(self, tier="S"):
        out = self.fm("task", "new", f"Local {tier}", "--type", "FEATURE", "--tier", tier, "--ac", "ok :: true",
                      "--step", "s", "--scope", "made.txt", "--json").stdout
        tid = json.JSONDecoder().raw_decode(out)[0]["id"]
        self.fm("task", "set", tid, "approved=true", check=False)
        return tid

    def brief(self, tid, resume=False, profile="jarvis"):
        """The brief in this process with the local profile probe stubbed: (json answer, stderr). resume: the kept-branch
        brief a resume or recover writes (resume_branch set), as slanes.resume does."""
        out, err = io.StringIO(), io.StringIO()
        kw = {"resume_branch": f"foreman/{tid}", "check": False, "resumed": True} if resume else {}
        with mock.patch.object(slanes, "local_profile", return_value=profile), contextlib.redirect_stdout(out), \
                contextlib.redirect_stderr(err):
            slanes.builder_brief(self.p, c.find_brief(self.p, tid), argparse.Namespace(model=("local" if not resume else None),
                                                                                       json=True), **kw)
        return json.loads(out.getvalue()), err.getvalue()

    def test_a_resumed_local_lane_relaunches_its_local_run_never_a_claude_agent(self):
        tid = self.task()
        self.brief(tid)
        got, _ = self.brief(tid, resume=True)
        self.assertEqual(got["model"], "local", got)
        self.assertEqual(got["agent"], f"sampo lane local {tid}", "the relaunch is the local run's command")
        self.assertNotIn("subagent_type", got["agent"])
        self.assertEqual(c.find_brief(self.p, tid).meta["builder_model"], "local")

    def test_a_local_lane_whose_local_run_escalated_resumes_as_a_claude_builder(self):
        tid = self.task()
        self.brief(tid)
        b = c.find_brief(self.p, tid)
        b.meta["local_escalated"] = c.now()
        c.save_brief(self.p, b)
        got, _ = self.brief(tid, resume=True)
        self.assertNotEqual(got["model"], "local", "the escalation hands the lane to Claude, as before")
        self.assertIn('subagent_type: "sampo:fm-builder"', got["agent"])

    def test_resuming_a_stopped_local_run_clears_its_builder_proc(self):
        tid = self.task()
        self.brief(tid)
        b = c.find_brief(self.p, tid)
        b.meta["builder_proc"] = "some-host|999999|123"  # a dead run's process record
        b.meta["lane"] = os.path.join(self.repo, "no-such-lane")  # the worktree is gone: nothing to keep
        c.save_brief(self.p, b)
        with mock.patch.object(slanes, "local_profile", return_value="jarvis"):
            slanes.resume(self.p, c.find_brief(self.p, tid), self.repo,
                          argparse.Namespace(model=None, json=True, force=None), ended=True)
        self.assertNotIn("builder_proc", c.find_brief(self.p, tid).meta, "a stopped run's process record goes with the lane")


class LocalRunTrailers(ForemanTestCase):
    """T-5906: `sampo code --lane` writes LESSON and NUMBERS from the run's own record (its first red check, its turns,
    its tokens), and says none only when the run had nothing to say."""

    ENV = {"GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t"}

    def lane_repo(self):
        d = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, d, True)
        git = lambda *a: subprocess.run(["git", "-C", d, "-c", "user.name=t", "-c", "user.email=t@t", *a],  # noqa: E731
                                        check=True, capture_output=True, text=True).stdout
        git("init", "-q")
        git("commit", "-q", "--allow-empty", "-m", "start")
        return d, git

    def finish(self, d, **facts):
        """Run smith._finish_lane on lane d with the run's facts set (a Run stand-in with every field the lane reads)."""
        run = mock.Mock(root=d, tid="T-9999", plan={"title": "Make the thing"}, worker=None, usd=None, check_secs=None,
                        first_red=None, turns=0, tokens=[0, 0], count={"first_edit": None})
        for k, v in facts.items():
            setattr(run, k, v)
        with mock.patch.dict(os.environ, self.ENV):
            smith._finish_lane(run, {"name": "jarvis"})

    def trailers(self, d, base):
        from sampo import lanes
        return lanes.lane_trailers(d, base, "T-9999")

    def test_the_lesson_names_the_first_red_check_and_the_numbers_the_run(self):
        d, git = self.lane_repo()
        base = git("rev-parse", "HEAD").strip()
        with open(os.path.join(d, "made.py"), "w", encoding="utf-8") as f:
            f.write("x\n")
        self.finish(d, first_red=(2, "python3 check_calc.py"), turns=7, tokens=[1200, 340], check_secs=12.4,
                    count={"first_edit": 3})
        got = self.trailers(d, base)
        self.assertEqual(got.get("lesson"), "criterion 2 went red on its first check (python3 check_calc.py); the run fixed "
                                            "it before the commit")
        self.assertEqual(got.get("numbers"), "7 turns, first edit on turn 3, tokens 1200 in / 340 out, checks 12 s")

    def test_a_run_green_on_its_first_check_says_so_and_has_no_bare_none(self):
        d, git = self.lane_repo()
        base = git("rev-parse", "HEAD").strip()
        with open(os.path.join(d, "made.py"), "w", encoding="utf-8") as f:
            f.write("x\n")
        self.finish(d, turns=2, tokens=[90, 10], count={"first_edit": None})
        got = self.trailers(d, base)
        self.assertEqual(got.get("lesson"), "none: every criterion passed on the run's first check")
        self.assertEqual(got.get("numbers"), "2 turns, no edit, tokens 90 in / 10 out")
        self.assertNotIn("none: local run, not measured", git("log", "-1", "--format=%B"))
