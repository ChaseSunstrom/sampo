"""T-5728: a plan refusal costs one round: every gap on its own short line, a PLANS.json skeleton with a TODO per gap that
one `sampo task plan --file` call fills, and a choice under the race bar gets its cold rival read from lane brief itself."""
import argparse
import json
import os
import re
import unittest
from unittest import mock

import helpers  # noqa: F401
from helpers import ForemanTestCase

from sampo import core as c
from sampo import lanes

AP = "Approach (options → choice → why)"
GOOD_INTERP = "Reading 1: the gate counts options. Reading 2: the gate reads the words under each option."
GOOD_AP = ("1) use what exists: the existing gap list. likely outcome: the data is there. fails if: a caller cuts it. "
           "2) do less: one gap per line. fails if: the skeleton still costs a round. "
           "3) print every gap and write the skeleton. likely outcome: one round. fails if: the file is stale. "
           "Choice 3 ({pct}%): every measured extra round is removed.")


def new_task(t, tier="M", **kw):
    args = ["task", "new", "Plan in one round", "--type", "FIX", "--tier", tier, "--raw", "plan in one round"]
    for k, v in kw.items():
        args += [f"--{k}", v]
    return json.loads(t.fm(*args, "--json").stdout)["id"]


class OneRound(ForemanTestCase):
    def bare(self):
        """An M task with nothing planned but one criterion with no check and one step."""
        return new_task(self, ac="it works", step="edit calc.py: do it")

    def refusal(self, tid):
        r = self.fm("lane", "brief", tid, check=False)
        self.assertNotEqual(r.returncode, 0, r.stdout)
        return r.stderr + r.stdout

    def test_one_round_each_gap_is_one_short_line(self):
        tid = self.bare()
        text = self.refusal(tid)
        gaps = c.plan_gaps(c.find_brief(c.find_project(self.repo), tid), "standard")
        lines = [ln for ln in text.splitlines() if ln.startswith("- ")]
        self.assertGreaterEqual(len(lines), 3, text)
        self.assertTrue(all(len(ln) < 120 for ln in lines), [ln for ln in lines if len(ln) >= 120])
        self.assertLessEqual(len(lines), len(gaps), "no gap is printed twice")
        for want in ("Interpretation", "Approach", "verify command on criterion 1"):
            self.assertEqual(sum(want in ln for ln in lines), 1, f"{want}: one line\n{text}")
        self.assertFalse([ln for ln in text.splitlines() if ", Approach" in ln and "missing" in ln], "never one joined line")

    def test_one_round_the_skeleton_holds_the_sections_and_a_todo_per_gap(self):
        tid = self.bare()
        text = self.refusal(tid)
        path = re.search(r"(\S*PLANS\.json)", text).group(1)
        self.assertTrue(os.path.isfile(path), path)
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        e = data["plans"][0] if isinstance(data, dict) else data[0]
        self.assertEqual(e["id"], tid)
        self.assertIn("<TODO:", e["interpretation"])
        self.assertIn("<TODO:", e["approach"])
        self.assertEqual(len(e["criteria"]), 1)
        self.assertTrue(e["criteria"][0].startswith("it works") and "<TODO:" in e["criteria"][0], e["criteria"])
        self.assertEqual(e["steps"], ["edit calc.py: do it"], "the current steps are kept")
        lines = [ln for ln in text.splitlines() if ln.startswith("- ")]
        with open(path, encoding="utf-8") as f:
            self.assertEqual(f.read().count("<TODO:"), len(lines), "one TODO per gap")

    def test_one_round_the_skeleton_filled_is_one_plan_call(self):
        tid = self.bare()
        path = re.search(r"(\S*PLANS\.json)", self.refusal(tid)).group(1)
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        e = data["plans"][0] if isinstance(data, dict) else data[0]
        stale = self.fm("task", "plan", "--file", path, check=False)
        self.assertNotEqual(stale.returncode, 0)
        self.assertIn("TODO", stale.stderr + stale.stdout, "a skeleton not filled in is refused, nothing written")
        self.assertEqual(c.find_brief(c.find_project(self.repo), tid).section("Interpretation").strip(), "")
        e["interpretation"] = GOOD_INTERP
        e["approach"] = GOOD_AP.format(pct=90)
        e["criteria"] = ["it works :: true"]
        with open(path, "w", encoding="utf-8") as f:
            json.dump([e], f)
        self.fm("task", "plan", "--file", path)
        gaps = c._content_gaps(c.find_brief(c.find_project(self.repo), tid))
        self.assertEqual(gaps, [])
        self.assertNotIn("isn't planned enough", self.fm("lane", "brief", tid, check=False).stderr)

    def test_one_round_a_plan_call_that_leaves_gaps_prints_them_all_at_once(self):
        tid = self.bare()
        path = os.path.join(self.tmp, "mine.json")
        with open(path, "w", encoding="utf-8") as f:
            json.dump([{"id": tid, "interpretation": "just one reading", "approach": "do the thing", "replan": True,
                        "criteria": ["it works :: true"], "steps": ["edit calc.py: do it"]}], f)
        r = self.fm("task", "plan", "--file", path)
        lines = [ln for ln in r.stdout.splitlines() if ln.lstrip().startswith("- ")]
        self.assertGreaterEqual(len(lines), 3, r.stdout)
        self.assertTrue(all(len(ln) < 120 for ln in lines))
        self.assertIn("PLANS.json", r.stdout)


class RivalRead(ForemanTestCase):
    """A choice under 80% gets its cold rival read from lane brief itself, in the background, never a bare refusal."""
    def setUp(self):
        super().setUp()
        saved = os.environ.pop("FOREMAN_NO_RIVAL", None)
        self.addCleanup(lambda: os.environ.__setitem__("FOREMAN_NO_RIVAL", saved) if saved is not None
                        else os.environ.pop("FOREMAN_NO_RIVAL", None))

    def planned(self, pct=70, **kw):
        return new_task(self, interpretation=GOOD_INTERP, approach=GOOD_AP.format(pct=pct), ac="it works :: true",
                        step="edit calc.py: do it", **kw)

    def brief(self, tid):
        p = c.find_project(self.repo)
        return p, c.find_brief(p, tid)

    def test_one_round_a_choice_under_80_starts_the_rival_read_in_the_background(self):
        tid = self.planned(70)
        p, b = self.brief(tid)
        with mock.patch.object(lanes, "_rival_spawn", return_value=True) as spawn, mock.patch.object(lanes, "RIVAL_WAIT", 0):
            with self.assertRaises(c.PolicyError) as cm:
                lanes.builder_brief(p, b, argparse.Namespace())
        spawn.assert_called_once()
        self.assertEqual(spawn.call_args.args[1].id, tid)
        said = str(cm.exception)
        self.assertIn("rival", said)
        self.assertIn("pending", said, "the read is named pending when the wait ends")
        self.assertNotIn("sampo second rival", said.split("pending")[0].split("\n")[0], "never a refusal that hands the command back")

    def test_one_round_the_rival_read_starts_beside_the_other_gaps_without_waiting(self):
        tid = new_task(self, interpretation=GOOD_INTERP, approach=GOOD_AP.format(pct=70), ac="it works", step="edit calc.py: do it")
        p, b = self.brief(tid)
        with mock.patch.object(lanes, "_rival_spawn", return_value=True) as spawn, \
                mock.patch.object(lanes, "_rival_wait", side_effect=AssertionError("waited with gaps left")):
            with self.assertRaises(c.PolicyError) as cm:
                lanes.builder_brief(p, b, argparse.Namespace())
        spawn.assert_called_once()
        said = str(cm.exception)
        self.assertIn("verify command on criterion 1", said)
        self.assertIn("rival read started in the background", said)
        self.assertEqual(len([ln for ln in said.splitlines() if ln.startswith("- ")]), 1, "the rival is no gap line of its own")

    def test_one_round_a_choice_at_80_or_more_starts_no_read(self):
        tid = self.planned(85)
        p, b = self.brief(tid)
        self.assertEqual(c.rival_gap(b), [])
        with mock.patch.object(lanes, "_rival_spawn") as spawn:
            try:
                lanes.builder_brief(p, b, argparse.Namespace())
            except Exception:  # whatever stops it later (load, slots) is not the plan gate
                pass
        spawn.assert_not_called()

    def test_one_round_the_read_lands_in_time_and_the_brief_goes_on(self):
        tid = self.planned(70)
        p, b = self.brief(tid)

        def land(p_, tid_, secs):
            def save(x):
                x.meta["rival_at"] = c.now()
            from sampo import cli
            cli.mutate(p_, tid_, save, "rival", {})
            return True
        with mock.patch.object(lanes, "_rival_spawn", return_value=True), mock.patch.object(lanes, "_rival_wait", side_effect=land):
            try:
                lanes.builder_brief(p, b, argparse.Namespace())
            except c.PolicyError as e:
                self.assertNotIn("rival", str(e))
            except Exception:
                pass

    def test_one_round_second_rival_takes_model_local(self):
        from sampo import second
        seen = {}

        def fake(p, system, prompt, **kw):
            seen["asked"] = True
            return "## Readings\n- the gate reads every option\n## Approaches\n- print the gaps\n## Failure modes\n- none\n", "qwen"
        p, b = self.brief(self.planned(70))
        from sampo import moonscale
        with mock.patch.object(moonscale, "_ask", fake):
            lines, _split, note = second.rival(p, b, model="local", timeout=5)
        self.assertTrue(seen.get("asked"))
        self.assertTrue(c.find_brief(p, b.id).meta.get("rival_at"), note)


class RivalSpawn(ForemanTestCase):
    """T-5728 review round 1: the real claim, spawn, deadline and release, with only Popen and the model stubbed."""
    def setUp(self):
        super().setUp()
        for k in ("FOREMAN_NO_RIVAL", "FOREMAN_NO_BACKGROUND"):
            saved = os.environ.pop(k, None)
            self.addCleanup(lambda k=k, saved=saved: os.environ.__setitem__(k, saved) if saved is not None
                            else os.environ.pop(k, None))
        tid = new_task(self, interpretation=GOOD_INTERP, approach=GOOD_AP.format(pct=70), ac="it works :: true",
                       step="edit calc.py: do it")
        self.p = c.find_project(self.repo)
        self.b = c.find_brief(self.p, tid)

    def mark(self):
        from sampo import second
        return second.rival_mark(self.p, self.b.id)

    def held(self):
        with open(self.mark(), encoding="utf-8") as f:
            return f.read().strip()

    def popen(self, pid=None):
        proc = mock.Mock()
        proc.pid = os.getpid() if pid is None else pid
        return mock.patch.object(lanes.subprocess, "Popen", return_value=proc)

    def test_one_round_two_spawns_at_once_start_one_read(self):
        import threading
        res, go = [], threading.Barrier(2)

        def one():
            go.wait()
            res.append(lanes._rival_spawn(self.p, self.b))
        with self.popen() as popen:
            ts = [threading.Thread(target=one) for _ in range(2)]
            [t.start() for t in ts]
            [t.join() for t in ts]
        self.assertEqual(popen.call_count, 1, "only the creator of the claim spawns")
        self.assertEqual(res, [True, True])
        self.assertEqual(self.held(), str(os.getpid()), "the marker names the child's pid")
        self.assertEqual(popen.call_args.kwargs["env"]["FOREMAN_RIVAL_MARK"], self.mark())

    def test_one_round_a_dead_pids_marker_is_retaken(self):
        import subprocess
        import sys
        done = subprocess.Popen([sys.executable, "-c", "pass"])
        done.wait()
        os.makedirs(os.path.dirname(self.mark()), exist_ok=True)
        with open(self.mark(), "w") as f:
            f.write(f"{done.pid}\n")
        with self.popen() as popen:
            self.assertTrue(lanes._rival_spawn(self.p, self.b))
        self.assertEqual(popen.call_count, 1)
        self.assertEqual(self.held(), str(os.getpid()))

    def test_one_round_a_live_pids_marker_holds_the_next_spawn_off_however_old(self):
        os.makedirs(os.path.dirname(self.mark()), exist_ok=True)
        with open(self.mark(), "w") as f:
            f.write(f"{os.getpid()}\n")
        os.utime(self.mark(), (1_000_000_000, 1_000_000_000))  # an old file: age alone never frees it past the ceiling...
        with mock.patch("sampo.second.MARK_MAX_S", 10 ** 12), self.popen() as popen:
            self.assertTrue(lanes._rival_spawn(self.p, self.b))
        popen.assert_not_called()

    def test_one_round_no_background_spawns_nothing(self):
        os.environ["FOREMAN_NO_BACKGROUND"] = "1"
        with self.popen() as popen:
            self.assertFalse(lanes._rival_spawn(self.p, self.b))
        popen.assert_not_called()
        self.assertFalse(os.path.exists(self.mark()))

    def test_one_round_a_failed_spawn_leaves_no_marker(self):
        with mock.patch.object(lanes.subprocess, "Popen", side_effect=OSError("no")):
            self.assertFalse(lanes._rival_spawn(self.p, self.b))
        self.assertFalse(os.path.exists(self.mark()))

    def test_one_round_the_child_removes_its_marker_even_when_the_read_fails(self):
        from sampo import second
        os.makedirs(os.path.dirname(self.mark()), exist_ok=True)
        with open(self.mark(), "w") as f:
            f.write("1\n")
        args = argparse.Namespace(what="rival", id=self.b.id, model="local", timeout=5, json=False, project=self.p.slug)
        env = mock.patch.dict(os.environ, {"FOREMAN_RIVAL_MARK": self.mark(), "FOREMAN_PROJECT": self.p.slug})
        with env, mock.patch.object(second, "rival", side_effect=RuntimeError("boom")):
            with self.assertRaises(RuntimeError):
                second.cmd_second(args)
        self.assertFalse(os.path.exists(self.mark()))

    def test_one_round_a_mark_env_naming_another_file_is_never_removed(self):
        from sampo import second
        other = os.path.join(self.tmp, "keep.txt")
        with open(other, "w") as f:
            f.write("x")
        args = argparse.Namespace(what="rival", id=self.b.id, model="local", timeout=5, json=False, project=self.p.slug)
        with mock.patch.dict(os.environ, {"FOREMAN_RIVAL_MARK": other, "FOREMAN_PROJECT": self.p.slug}), \
                mock.patch.object(second, "rival", return_value=([], False, "")):
            second.cmd_second(args)
        self.assertTrue(os.path.exists(other))

    def test_one_round_a_sensitive_project_with_no_local_model_sends_nothing(self):
        from sampo import ideas, moonscale, second
        self.fm("sensitive", "on")
        with mock.patch.object(moonscale, "_locals", return_value=[]), \
                mock.patch.object(second, "_child", side_effect=AssertionError("a child was asked")) as child, \
                mock.patch.object(ideas, "run_child", side_effect=AssertionError("sent to a model")) as sent:
            _lines, _split, note = second.rival(self.p, self.b, model="local", timeout=5)
        child.assert_not_called()
        sent.assert_not_called()
        self.assertIn("no rival read", note)
        self.assertIn("local model", note)

    def test_one_round_the_read_has_one_deadline_split_between_local_and_the_child(self):
        from sampo import moonscale, second
        seen, t0 = {}, __import__("time").monotonic()

        def ask(p, system, prompt, **kw):
            seen["deadline"] = kw.get("deadline")
            raise ValueError("no local model answered")

        def child(p, feature, system, prompt, model, timeout, *, task, role):
            self.assertEqual((task, role), (self.b.id, "rival"))
            seen["child"] = timeout
            return "## Readings\n- a specific reading\n## Approaches\n- a specific approach\n## Failure modes\n- none\n"
        with mock.patch.object(moonscale, "_ask", ask), mock.patch.object(second, "_child", child):
            second.rival(self.p, self.b, model="local", timeout=100)
        self.assertLessEqual(seen["deadline"] - t0, 51,"the local model gets at most half")
        self.assertGreater(seen["child"], 40)
        self.assertLessEqual(seen["child"], 100 - 0, "the child gets what is left of the one deadline")

    def test_one_round_a_past_deadline_asks_no_further_local_model(self):
        import time
        from sampo import models, moonscale
        with mock.patch.object(moonscale, "_locals", return_value=[{"name": "x"}, {"name": "y"}]), \
                mock.patch.object(models, "complete", side_effect=AssertionError("asked past the deadline")) as comp:
            with self.assertRaises(Exception):
                moonscale._ask(self.p, "s", "u", writer="local", deadline=time.monotonic() - 1)
        comp.assert_not_called()

    def test_one_round_each_local_model_gets_what_is_left_of_the_deadline(self):
        import time
        from sampo import models, moonscale
        got = []

        def complete(prof, msgs, **kw):
            got.append(kw["timeout"])
            raise models.ModelError("down")
        with mock.patch.object(moonscale, "_locals", return_value=[{"name": "x"}, {"name": "y"}]), \
                mock.patch.object(models, "complete", complete):
            with self.assertRaises(Exception):
                moonscale._ask(self.p, "s", "u", writer="local", timeout=500, deadline=time.monotonic() + 30)
        self.assertTrue(got and all(0 < t <= 30.5 for t in got), got)

    def test_set_mark_pid_refuses_a_planted_symlink_at_the_mark(self):  # T-12890: the hand-off never writes through a link
        from sampo import second
        mark = self.mark()
        os.makedirs(os.path.dirname(mark), exist_ok=True)
        victim = os.path.join(self.tmp, "victim.txt")
        with open(victim, "w", encoding="utf-8") as f:
            f.write("keep me")
        os.symlink(victim, mark)  # a link planted at the marker: the open must refuse it, not truncate the target
        second.set_mark_pid(self.p, self.b.id, 424242)  # the OSError is suppressed: refused, never redirected
        with open(victim, encoding="utf-8") as f:
            self.assertEqual(f.read(), "keep me")
        self.assertTrue(os.path.islink(mark), "the planted link stands: neither written through nor removed")


class SkeletonFiles(ForemanTestCase):
    def test_one_round_each_task_gets_its_own_skeleton_file(self):
        a, b = new_task(self, ac="it works", step="edit calc.py: do it"), new_task(self, ac="it works", step="edit calc.py: do it")
        path = os.path.join(self.tmp, "mine.json")
        with open(path, "w", encoding="utf-8") as f:
            json.dump([{"id": t, "interpretation": "just one reading", "approach": "do the thing", "replan": True,
                        "criteria": ["it works :: true"], "steps": ["edit calc.py: do it"]} for t in (a, b)], f)
        out = self.fm("task", "plan", "--file", path).stdout
        paths = re.findall(r"(\S*\.PLANS\.json)", out)
        self.assertEqual(sorted(set(os.path.basename(x) for x in paths)), sorted(f"{t}.PLANS.json" for t in (a, b)), out)
        self.assertNotIn(" PLANS.json", out.replace("\n", " ").replace("/", " "), "no shared file")
        for x in set(paths):
            with open(x, encoding="utf-8") as f:
                self.assertEqual(len(json.load(f)), 1, "one task per file")


class PlanRisks(ForemanTestCase):
    """T-7606: an L plan's Risks and rollback is a plan-file field: the planning pass fills it, and a TODO mark left in it
    refuses the whole file, as it does for the other fields."""

    GOOD = {"interpretation": GOOD_INTERP, "approach": GOOD_AP.format(pct=90), "criteria": ["it works :: true"],
            "steps": ["edit calc.py: do it"], "replan": True}

    def write(self, entry, name="mine.json"):
        path = os.path.join(self.tmp, name)
        with open(path, "w", encoding="utf-8") as f:
            json.dump([entry], f)
        return path

    def test_one_round_a_risks_field_is_written_as_the_Risks_and_rollback_section(self):
        tid = new_task(self, tier="L", ac="it works", step="edit calc.py: do it")  # not approved yet: a replan of an approved plan is refused
        path = self.write(dict(self.GOOD, id=tid, risks="a bad merge: revert it, the change is one file"))
        self.fm("task", "plan", "--file", path)
        b = c.find_brief(c.find_project(self.repo), tid)
        self.assertEqual(b.section("Risks and rollback").strip(), "a bad merge: revert it, the change is one file")
        self.assertFalse([g for g in c._content_gaps(b) if g.startswith("Risks")], "the written Risks closes its gap")

    def test_approved_plan_accepts_missing_risks_without_replacing_its_criteria_or_steps(self):
        tid = new_task(self, tier="L", ac="it works :: true", step="do it")
        self.fm("task", "set", tid, "approved=true")
        p = c.find_project(self.repo)
        before = c.find_brief(p, tid)
        risks = "a bad merge: revert the single change"
        path = self.write(dict(self.GOOD, id=tid, risks=risks))
        result = self.fm("task", "plan", "--file", path, check=False)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("is approved", result.stderr)
        self.assertEqual(c.find_brief(p, tid).render(), before.render())
        self.fm("task", "plan", "--file", self.write(dict(id=tid, risks=risks)))
        after = c.find_brief(p, tid)
        self.assertTrue(after.meta["approved"])
        self.assertEqual(after.section("Risks and rollback").strip(), risks)
        for section in ("Acceptance criteria", "Steps"):
            self.assertEqual(after.section(section), before.section(section))

    def test_one_round_a_TODO_mark_in_the_risks_field_refuses_the_file_and_writes_nothing(self):
        tid = new_task(self, tier="L", ac="it works", step="edit calc.py: do it")
        self.fm("task", "set", tid, "approved=true")
        path = self.write(dict(self.GOOD, id=tid, risks="<TODO: what fails and what undoes it>"))
        r = self.fm("task", "plan", "--file", path, check=False)
        self.assertNotEqual(r.returncode, 0, r.stdout)
        self.assertIn("TODO", r.stderr + r.stdout)
        self.assertEqual(c.find_brief(c.find_project(self.repo), tid).section("Risks and rollback").strip(), "")
        self.assertEqual(c.find_brief(c.find_project(self.repo), tid).section("Interpretation").strip(), "",
                         "one refusal writes nothing")


class StepFilesGate(ForemanTestCase):
    """T-8920: each step of an M/L plan names the file it touches (a path token in the step text); a step naming none is a
    gap of the plan, and a verify-only step (run, verify, commit) is exempt."""

    def planned(self, step):
        return new_task(self, interpretation=GOOD_INTERP, approach=GOOD_AP.format(pct=90), ac="it works :: true", step=step)

    def gaps(self, tid):
        b = c.find_brief(c.find_project(self.repo), tid)
        return c.plan_gaps(b, "standard")

    def test_step_files_a_step_naming_no_file_is_a_gap_naming_the_step(self):
        gaps = self.gaps(self.planned("change the thing"))  # no file in the step text
        named = [g for g in gaps if "step 1" in g and "names no file" in g]
        self.assertEqual(len(named), 1, gaps)

    def test_step_files_a_step_naming_a_file_passes(self):
        gaps = self.gaps(self.planned("edit plugin/lib/sampo/core.py: add step_files"))
        self.assertFalse([g for g in gaps if "names no file" in g], gaps)

    def test_step_files_a_verify_only_step_is_exempt(self):
        for step in ("run the tests", "verify the result", "commit the change"):
            self.assertEqual(c.step_file_gaps([(1, "edit calc.py: add q"), (2, step)]), [], step)

    def test_step_files_a_plan_of_only_verify_steps_names_no_file(self):  # "run the fix" is no way past the gate
        gaps = self.gaps(self.planned("run the fix"))
        self.assertEqual(len([g for g in gaps if "step 1 names no file" in g]), 1, gaps)
        self.assertEqual(len(c.step_file_gaps([(1, "run the reproduction"), (2, "run the fix")])), 1, "one file is asked for")
        self.assertEqual(c.step_file_gaps([(1, "run plugin/tests/test_x.py")]), [])

    def test_step_files_steps_sampo_writes_itself_pass(self):
        from sampo import concerns
        for text in (concerns.SURFACE_STEP, concerns.DEEPER_STEP):  # a look at the real thing: it changes no file
            self.assertEqual(c.step_file_gaps([(1, "edit calc.py: add q"), (2, f"{text} (C-1): look")]), [])
        self.assertEqual(c.step_with_file("make it work", ["lib/a.py", "src/**"]), "make it work (in lib/a.py, src/)")
        self.assertEqual(c.step_with_file("make it work", [f"lib/{x}.py" for x in "abcde"]),
                         "make it work (in lib/a.py, lib/b.py, lib/c.py, 2 left out)", "a cut list says so")
        self.assertEqual(c.step_with_file("edit b.py: x", ["lib/a.py"]), "edit b.py: x")
        self.assertEqual(c.step_with_file("make it work", ["*"]), "make it work", "no file to name: the gate asks")
        self.assertEqual(c.step_file_gaps([(1, "T-0001: edit a.py: x"), (2, "T-0002: run the tests")]), [], "a batch host's")
        self.assertEqual(len(c.step_file_gaps([(1, "T-0001: edit a.py: x"), (2, "T-0002: do it")])), 1)

    def test_step_files_a_big_tasks_own_steps_are_not_asked_its_breakdown_is(self):
        tid = self.planned("expand it, land the children")
        b = c.find_brief(c.find_project(self.repo), tid)
        b.meta["tier"] = "XL"
        gaps = c.plan_gaps(b, "standard")
        self.assertFalse([g for g in gaps if "names no file" in g], gaps)
        self.assertTrue([g for g in gaps if g.startswith("a full plan")], gaps)

    def test_step_files_core_parses_plain_and_backticked_paths(self):
        self.assertEqual(c.step_files("edit plugin/lib/sampo/core.py: x"), ["plugin/lib/sampo/core.py"])
        self.assertEqual(sorted(c.step_files("edit `plugin/tests/test_plan_gate.py` and `docs/a.md`: x")),
                         ["docs/a.md", "plugin/tests/test_plan_gate.py"])
        self.assertEqual(c.step_files("change the thing"), [])
        self.assertEqual(c.step_files("check and/or review"), [], "a word with a slash is no file")

    def test_step_files_brief_lists_the_files_of_its_steps(self):
        tid = self.planned("edit plugin/lib/sampo/core.py: add step_files")
        b = c.find_brief(c.find_project(self.repo), tid)
        self.assertEqual(b.step_files(), ["plugin/lib/sampo/core.py"])

    def test_step_files_a_step_in_the_gap_form_names_its_file_in_every_shape(self):  # T-8920: no shape the message asks for is refused
        self.assertEqual(c.step_files("edit Makefile: add a lint target; check: make lint"), ["Makefile"])
        self.assertEqual(c.step_files("edit deploy/Dockerfile: pin the base image"), ["deploy/Dockerfile"])
        self.assertEqual(c.step_files("edit go.mod: add a module"), ["go.mod"])
        self.assertEqual(c.step_files("edit .gitignore: ignore the build"), [".gitignore"])
        self.assertEqual(c.step_files("edit App.swift: add a view"), ["App.swift"])
        self.assertEqual(c.step_files("edit Program.cs: add a route"), ["Program.cs"])
        self.assertEqual(c.step_files("edit Main.kt: add a main"), ["Main.kt"])
        self.assertEqual(c.step_files("edit index.php: add a page"), ["index.php"])
        self.assertEqual(c.step_files("record a decision and ask the user"), [], "a step with no file by nature")

    def test_step_files_a_plan_in_the_gap_form_is_not_refused(self):
        gaps = self.gaps(self.planned("edit Makefile: add a lint target; check: make lint"))
        self.assertFalse([g for g in gaps if "names no file" in g], gaps)

    def test_step_files_a_plan_made_before_the_rule_is_not_held_by_it(self):  # T-8920: an upgrade holds no queued plan
        tid = self.planned("change the thing")
        b = c.find_brief(c.find_project(self.repo), tid)
        b.meta["created"] = "2026-12-01T00:00:00Z"
        self.assertFalse([g for g in c.plan_gaps(b, "standard") if "names no file" in g])
        b.meta["created"] = "2026-12-22T09:00:00Z"
        self.assertTrue([g for g in c.plan_gaps(b, "standard") if "names no file" in g])
        for stamp in ("", "last week", None):  # no age to show, or one that cannot be read: held as a new plan
            b.meta["created"] = stamp
            self.assertTrue([g for g in c.plan_gaps(b, "standard") if "names no file" in g], stamp)
        del b.meta["created"]
        self.assertTrue([g for g in c.plan_gaps(b, "standard") if "names no file" in g])


class WhichFindsIt(ForemanTestCase):
    def test_one_round_which_finds_task_plan_file_for_plan_in_one_call(self):
        for q in ("fill a whole plan in one call", "plan several tasks in one call"):
            out = self.fm("which", q).stdout
            self.assertIn("task plan --file", out, q)


class ClauseMapping(unittest.TestCase):
    """T-4398: the clause mapping (T-4363) is redone for each plan the gate is shown, and a set-aside names only the
    clauses the final plan does not map."""
    WHY = ('fm focus refused the plan: the plan gate refused it: a criterion for "keep the tests as they are" '
           "(sampo task ac T-0001 add ...)")
    PLAN = {"type": "FIX", "tier": "M", "title": "fix add", "criteria": [{"text": "add works", "verify": "python3 t.py"}],
            "steps": ["edit calc.py"]}

    def run_(self, plan):
        from types import SimpleNamespace
        return SimpleNamespace(plan=plan, request="fix add, and keep the tests as they are", emit=mock.Mock(),
                               plan_msgs=[{"role": "user", "content": "x"}], root=".", planner=None, clause_aside=False,
                               unproven=[], own_plan=False, waived={})

    def test_clause_mapping_redone_per_plan(self):
        from sampo import smith
        replan = dict(self.PLAN, criteria=[{"text": "add works", "verify": "python3 t2.py"}])
        mapped = smith._ClauseMap(replan, criteria=list(replan["criteria"]), steps=list(replan["steps"]))
        mapped.mapped = [{"clause": "keep the tests as they are", "criterion": 1}]
        run = self.run_(dict(self.PLAN))
        filed = []

        def remake(run, profile, tid, why, repaired, how):  # the plan the gate is shown next, as _remake files it
            filed.append(run.plan)
            return "made"
        # the first clause question finds nothing; the re-plan (JSON) is shown to the gate with its clause mapped again
        with mock.patch.object(smith, "_piece", side_effect=[None, mapped]) as piece, \
                mock.patch.object(smith, "slot", return_value=replan), \
                mock.patch.object(smith, "_plan_problem", return_value=None), \
                mock.patch.object(smith, "_remake", side_effect=remake):
            self.assertEqual(smith._replan(run, None, None, self.WHY, 0, 1), "made")
        self.assertEqual(piece.call_count, 2, "the clause question asked again for the re-plan, not only for the first plan")
        self.assertEqual(getattr(filed[-1], "mapped", None), mapped.mapped, "the re-plan the gate sees keeps its mapping")

    def test_clause_aside_names_only_the_clauses_the_final_plan_does_not_map(self):
        from sampo import smith
        final = smith._ClauseMap(self.PLAN, criteria=list(self.PLAN["criteria"]), steps=list(self.PLAN["steps"]))
        final.mapped = [{"clause": "keep the tests as they are", "criterion": 1}]
        run = self.run_(final)
        why = ('fm focus refused the plan: the plan gate refused it: a criterion for "keep the tests as they are", '
               '"ship it" (sampo task ac T-0001 add ...)')
        self.assertTrue(smith._clause_aside(run, why, final))
        self.assertEqual([x["text"] for x in run.unproven], ["ship it"])


class ReplanFallback(unittest.TestCase):
    """T-4405: the plan _replan falls back to (the refused plan with its clauses set aside) goes through the plan checks
    before it is filed, as a re-plan does."""

    def test_replan_fallback_runs_plan_problem(self):  # T-4405
        from sampo import smith
        orig = dict(ClauseMapping.PLAN)
        replan = dict(ClauseMapping.PLAN, criteria=[{"text": "add works", "verify": "python3 t2.py"}])
        run = ClauseMapping().run_(orig)
        seen = []  # the plan each check ran on: the two re-plan checks, then the fallback's

        def check(r, profile=None):
            seen.append(r.plan)
            return "criterion 1's verify can't run here"
        with mock.patch.object(smith, "_piece", return_value=None), \
                mock.patch.object(smith, "slot", return_value=replan), \
                mock.patch.object(smith, "_plan_problem", side_effect=check), \
                mock.patch.object(smith, "_remake", return_value="made") as remake:
            with self.assertRaises(smith.CodeError):
                smith._replan(run, None, None, ClauseMapping.WHY, 0, 1)
        self.assertEqual(len(seen), 3, "the set-aside fallback is checked before it is filed")
        self.assertIs(seen[-1], orig, "the check runs on the plan it falls back to")
        remake.assert_not_called()  # a fallback the plan checks refuse is not filed as the next task

class LocalDoLess(unittest.TestCase):
    """T-13035: a local planner writes its Approach as free text, and names its do-less option in its own words
    ('change nothing', 'leave the code alone'). The gate reads only 'do less', 'do nothing' and a few more, so a plan that
    does name a do-less option is refused for form. (smith's own rendering always writes 'do less:', so only a raw
    reply reaches this gap.)"""

    HEAD = "1) write a new check in calc; fails if: callers break. 2) use what exists: reuse the existing add helper; fails if: tests import something else. 3) "
    TAIL = "; fails if: the test stays red. Choice 2 (70%): the smallest change."

    def gaps(self, option3):
        import types
        from sampo import core as cc
        sec = {"Interpretation": GOOD_INTERP, AP: self.HEAD + option3 + self.TAIL}
        stub = types.SimpleNamespace(id="the plan", tier="M", type="FIX", meta={}, path="", ASSUMPTIONS=cc.Brief.ASSUMPTIONS,
                                     section=lambda n: sec.get(n, ""), assumptions=lambda: [], steps=lambda: [],
                                     has_evidence=lambda **k: False, acceptance=lambda: [])
        return cc._content_gaps(stub, pt="normal")

    def test_a_do_less_option_in_the_words_a_local_planner_writes_passes_the_gate(self):
        for text in ("do less: leave calc.py as it is", "change nothing, the check stays as it is",
                     "leave the code alone and keep the current behaviour", "do not change calc.py",
                     "don’t change the check", "make no edits to the check",
                     "a no-op: the current check runs unchanged", "keep things as they are, no edits"):
            with self.subTest(text=text):
                self.assertEqual(self.gaps(text), [], "a do-less option is named and the rest of the form passes")

    def test_an_option_that_is_not_a_do_less_one_is_still_refused(self):
        for text in ("write the check a second time, in a new file",
                     "rewrite the parser; leave the old tests alone",  # a build option's constraint, not its verdict
                     "add a cache; don't change the public signature",
                     "add v2; the old path runs unchanged"):
            with self.subTest(text=text):
                gaps = self.gaps(text)
                self.assertTrue(any("do-less option" in g for g in gaps), gaps)


if __name__ == "__main__":
    unittest.main()
