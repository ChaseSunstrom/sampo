"""Follow-ups from the session-wide review (T-0296): docs drift (T-0292), operator gaps (T-0293), duel rivals must be
installed plugins (T-0294)."""
import json
import os
import subprocess

from helpers import PLUGIN, ForemanTestCase, read_doc, read_text

MASTER = os.path.join(os.path.dirname(PLUGIN), "MASTER.md")


class Docs(ForemanTestCase):
    def test_master_matches_the_code(self):
        lines = read_doc(MASTER).splitlines()
        at = next(i for i, ln in enumerate(lines) if ln.startswith("CLI (on the Bash tool PATH)"))
        cli = " ".join(lines[at:next(i for i in range(at, len(lines)) if not lines[i].strip())])  # T-2915: wrapped
        for word in ("landscape", "deps", "replay [", "--cmd TEXT", "duel", "versions", "court", "soak"):
            self.assertIn(word, cli)
        hunks = next(ln for ln in lines if ln.startswith("- Hunk mutation proof (T-0271"))
        self.assertNotIn("git apply", hunks)  # T-0286 replaced it
        bench = next(ln for ln in lines if ln.startswith("- `sampo/bench.py` "))  # T-1713: one bullet per plugin/lib
        # module; T-3516 names it sampo/bench.py, not the fm shim (this check read the old name and was red since)
        self.assertIn("duel", bench)


class Operator(ForemanTestCase):
    def test_doctor_checks_routing(self):
        from sampo import doctor
        good = os.path.join(PLUGIN, "skills", "routing.json")
        self.assertEqual(doctor.check_routing(good).status, "PASS")
        bad = os.path.join(self.tmp, "routing.json")
        with open(bad, "w") as f:
            json.dump({"lens_words": {"adversary": "security"}}, f)
        self.assertEqual(doctor.check_routing(bad).status, "FAIL")
        with open(bad, "w") as f:
            f.write("{not json")
        self.assertEqual(doctor.check_routing(bad).status, "FAIL")

    def test_ignored_flags_are_refused(self):
        self.fm("init")
        p = self.fm("replay", "--cwd", self.repo, check=False)
        self.assertNotEqual(p.returncode, 0)
        self.assertIn("--cmd", p.stderr)
        tid = json.loads(self.fm("capture", "x", "--json").stdout)["id"]
        p = self.fm("second", "debate", tid, "--review", "x", "--model", "opus", check=False)
        self.assertNotEqual(p.returncode, 0)
        self.assertIn("--model", p.stderr)
        p = self.fm("second", "debate", tid, "--review", "x", check=False)  # no --model: refused for another reason
        self.assertNotIn("--model", p.stderr)

    def test_another_projects_damage_warns(self):
        from sampo import core as c
        from sampo import doctor
        self.fm("init")
        here = c.find_project(self.repo)
        other = os.path.join(self.tmp, "other")
        os.makedirs(other)
        subprocess.run(["git", "init", "-q", other], check=True)
        self.fm("init", cwd=other)
        there = c.find_project(other)
        with open(os.path.join(there.dir, "meta-copy.json"), "w") as f:
            f.write("{truncated")
        r = doctor.check_integrity([], [here, there], current=here)
        self.assertEqual(r.status, "WARN")
        self.assertIn(there.slug, r.detail)
        with open(os.path.join(here.dir, "meta-copy.json"), "w") as f:
            f.write("{truncated")
        self.assertEqual(doctor.check_integrity([], [here, there], current=here).status, "FAIL")
        os.remove(os.path.join(here.dir, "meta-copy.json"))
        os.remove(os.path.join(there.dir, "meta-copy.json"))
        for root in (other, self.repo):  # a crash's empty object, old enough to count
            obj = os.path.join(root, ".git", "objects", "ab", "c" * 38)
            os.makedirs(os.path.dirname(obj), exist_ok=True)
            open(obj, "w").close()
            os.utime(obj, (1, 1))
        self.assertEqual(doctor.check_integrity([other], [here, there], current=here).status, "WARN")
        self.assertEqual(doctor.check_integrity([self.repo], [here, there], current=here).status, "FAIL")
        # review: from a lane, the project's repo is still the current one; from no project, only Foreman's own fails
        wt = os.path.join(self.tmp, "lane")
        subprocess.run(["git", "-C", self.repo, "worktree", "add", "-q", "-b", "lane", wt], check=True)
        self.assertEqual(doctor.check_integrity([self.repo], [here], current=c.find_project(wt)).status, "FAIL")
        self.assertEqual(doctor.check_integrity([self.repo, other], [here, there], current=False).status, "WARN")


class Rival(ForemanTestCase):
    def test_only_installed_plugins_duel(self):
        from sampo import bench as sbench
        cc = os.path.join(self.tmp, "cc")
        rival = os.path.join(self.tmp, "rival")
        os.makedirs(os.path.join(rival, ".claude-plugin"))
        with open(os.path.join(rival, ".claude-plugin", "plugin.json"), "w") as f:
            f.write('{"name": "rival"}')
        stray = os.path.join(self.tmp, "stray")
        os.makedirs(os.path.join(stray, ".claude-plugin"))
        with open(os.path.join(stray, ".claude-plugin", "plugin.json"), "w") as f:
            f.write('{"name": "stray"}')
        os.makedirs(os.path.join(cc, "plugins"))
        with open(os.path.join(cc, "plugins", "installed_plugins.json"), "w") as f:
            json.dump({"version": 2, "plugins": {"rival@m": [{"scope": "user", "installPath": rival}]}}, f)
        os.environ["CLAUDE_CONFIG_DIR"] = cc
        try:
            self.assertEqual(sbench._contender("rival@m")[0], rival)
            self.assertEqual(sbench._contender("rival")[0], rival)
            self.assertEqual(sbench._contender(rival)[0], rival)  # the folder of an installed one
            self.assertIsNone(sbench._contender(stray)[0])  # any other folder isn't
        finally:
            del os.environ["CLAUDE_CONFIG_DIR"]


class Lfs(ForemanTestCase):
    def test_a_planted_lfs_driver_runs_only_git_lfs(self):
        # background security review: 'git-lfs smudge -- %f; <cmd>' passed the old prefix check
        from sampo import bench as sbench
        repo = os.path.join(self.tmp, "r")
        os.makedirs(repo)
        subprocess.run(["git", "init", "-q", repo], check=True)
        for k, v in (("user.email", "t@t"), ("user.name", "t")):
            subprocess.run(["git", "-C", repo, "config", k, v], check=True)
        with open(os.path.join(repo, ".gitattributes"), "w") as f:
            f.write("*.txt filter=lfs\n")
        with open(os.path.join(repo, "a.txt"), "w") as f:
            f.write("hi\n")
        subprocess.run(["git", "-C", repo, "add", "-A"], check=True)
        subprocess.run(["git", "-C", repo, "commit", "-qm", "base"], check=True)
        marker = os.path.join(self.tmp, "ran")
        for key, cmd in (("clean", "git-lfs clean -- %f"), ("smudge", "git-lfs smudge -- %f")):
            subprocess.run(["git", "-C", repo, "config", f"filter.lfs.{key}", f"{cmd}; touch {marker}"], check=True)
        subprocess.run(["git", "-C", repo, "config", "filter.lfs.process", f"git-lfs filter-process; touch {marker}"],
                       check=True)
        with open(os.path.join(repo, "a.txt"), "w") as f:
            f.write("changed\n")
        sbench._safe_git(repo, "add", "-A")
        sbench._safe_git(repo, "checkout", "HEAD", "--", "a.txt")
        self.assertFalse(os.path.exists(marker))


class FiledAndParked(ForemanTestCase):
    """T-12251: a self-filed review finding dedupes on (parent, normalised reason); a dropped or done task releases the
    lanes parked on it; the one-time fold leaves at most one open 'Review findings left on <parent>' per parent."""

    def _project(self):
        from sampo import core as c
        self.fm("init")
        return c.find_project(self.repo)

    def _parent(self, p, title):
        from sampo import cli
        return cli._create(p, title, "FIX", "S", "captured", source="user")

    def _open_reviews(self, p, parent_id):
        from sampo import core as c
        return [x for x in c.load_briefs(p) if x.title.startswith(f"Review findings left on {parent_id}")
                and x.status not in c.CLOSED]

    def test_by_default_left_findings_are_recorded_and_no_task_is_filed(self):
        # T-13850: the user, 2026-12-14: "have it keep track of them and record them ... just don't have them added"
        import json
        from unittest import mock
        from sampo import core as c
        from sampo import lanepilot
        p = self._project()
        parent = self._parent(p, "parent with leftovers")
        with mock.patch.dict(os.environ, {"FOREMAN_DEFER_AS_TASK": "0"}):
            fid = lanepilot._file_deferred(p, c.find_brief(p, parent.id), ["MEDIUM: the guard skips empty input",
                                                                           "LOW: the message lost its period"], "tree-1")
        self.assertEqual(fid, parent.id, "the marker names the parent: the acceptance still goes through")
        self.assertEqual(self._open_reviews(p, parent.id), [], "no task is added")
        log = c.find_brief(p, parent.id).section("Log")
        self.assertIn("recorded not filed", log)
        self.assertIn("the guard skips empty input", log)
        with open(os.path.join(p.dir, lanepilot.DEFERRED_RECORD), encoding="utf-8") as f:
            rows = [json.loads(x) for x in f]
        self.assertEqual([(r["task"], r["tree"]) for r in rows], [(parent.id, "tree-1")] * 2)
        self.assertIn("lost its period", rows[1]["finding"])

    def test_a_repeat_review_round_appends_to_the_open_task(self):
        from sampo import core as c
        from sampo import lanepilot
        p = self._project()
        parent = self._parent(p, "parent with findings")
        lanepilot._file_deferred(p, c.find_brief(p, parent.id), ["MEDIUM: the guard skips empty input"], "tree-1")
        lanepilot._file_deferred(p, c.find_brief(p, parent.id), ["LOW: the message lost its period"], "tree-2")
        opened = self._open_reviews(p, parent.id)
        self.assertEqual(len(opened), 1)  # the second round joins the first's task, files none
        self.assertIn("tree-2", opened[0].section("Log"))  # and its findings are recorded on that task
        self.assertIn("the message lost its period", opened[0].section("Log"))

    def test_two_reasons_on_one_parent_stay_apart(self):
        from sampo import core as c
        from sampo import eco, lanepilot
        p = self._project()
        parent = self._parent(p, "parent with two reasons")
        lanepilot._file_deferred(p, c.find_brief(p, parent.id), ["MEDIUM: the guard skips empty input"], "tree-1")
        eco.capture_once(p, f"lane stuck: {parent.id}", "FIX", "discovered", key=f"lane stuck: {parent.id}",
                         trigger="lane-stuck", open_only=True)
        open_titles = [x.title for x in c.load_briefs(p) if x.status not in c.CLOSED]
        self.assertTrue(any(t.startswith(f"Review findings left on {parent.id}") for t in open_titles))
        self.assertTrue(any(t.startswith(f"Lane stuck: {parent.id}") for t in open_titles))  # _title capitalises the line
        self.assertEqual(lanepilot.defer_key(parent.id, "Review findings left on X after its fix rounds"),
                         lanepilot.defer_key(parent.id, "review  findings left on X after its fix rounds."))
        self.assertNotEqual(lanepilot.defer_key(parent.id, "Review findings left on X after its fix rounds"),
                            lanepilot.defer_key(parent.id, "lane stuck: X"))

    def test_the_parent_id_matches_as_a_whole_id_only(self):
        from sampo import lanepilot
        self.assertEqual(lanepilot.defer_key("T-1", "blocked by T-12 here"), "blocked by t-12 here")
        self.assertEqual(lanepilot.defer_key("T-1", "T-1 is stuck."), "<parent> is stuck")

    def test_a_closed_review_task_takes_no_new_round(self):
        from sampo import cli
        from sampo import core as c
        from sampo import lanepilot
        p = self._project()
        parent = self._parent(p, "parent whose review task closed")
        lanepilot._file_deferred(p, c.find_brief(p, parent.id), ["MEDIUM: first"], "tree-1")
        (first,) = self._open_reviews(p, parent.id)
        cli.mutate(p, first.id, lambda b: b.meta.update(status="done"), None)
        lanepilot._file_deferred(p, c.find_brief(p, parent.id), ["LOW: second"], "tree-2")
        opened = self._open_reviews(p, parent.id)
        self.assertEqual(len(opened), 1)  # the next round files a new task rather than reopening the closed one
        self.assertNotEqual(opened[0].id, first.id)

    def test_a_drop_releases_the_lanes_parked_on_it(self):
        from sampo import core as c
        from sampo import cli
        p = self._project()
        parent = self._parent(p, "task the lane waits on")
        lane = self._parent(p, "the parked lane")
        cli.mutate(p, lane.id, lambda b: b.meta.update(lane="/x", parked_tip="abc123def456", parked_for=parent.id), None)
        self.fm("task", "drop", parent.id, "--why", "the host will not run")
        left = c.find_brief(p, lane.id)
        self.assertFalse(left.meta.get("parked_for"))  # the lane returns to the pilot
        self.assertFalse(left.meta.get("parked_tip"))

    def test_a_done_task_releases_the_lanes_parked_on_it(self):
        from sampo import core as c
        from sampo import cli
        p = self._project()
        parent = self._parent(p, "task finished with a lane parked on it")
        lane = self._parent(p, "the parked lane")
        cli.mutate(p, lane.id, lambda b: b.meta.update(lane="/x", parked_tip="abc123def456", parked_for=parent.id), None)
        cli.mutate(p, parent.id, lambda b: b.meta.update(status="done"), None)
        left = c.find_brief(p, lane.id)
        self.assertFalse(left.meta.get("parked_for"))
        self.assertFalse(left.meta.get("parked_tip"))

    def test_a_task_done_in_or_as_a_batch_member_releases_the_lanes_parked_on_it(self):
        """T-12251: the two close paths that bypass cli.mutate (task drop --done-in, a batch host's settlement)."""
        import types
        from unittest import mock
        from sampo import core as c
        from sampo import cli
        p = self._project()
        host = self._parent(p, "host that did the work")
        host = c.find_brief(p, host.id)
        host.set_section("Verification evidence", "- ran the suite: green")
        host.meta["status"] = "active"  # a host that did the work: task_done_in refuses one that is still captured
        c.save_brief(p, host)
        for label in ("done in", "batch"):
            parent = self._parent(p, f"task closed {label}")
            lane = self._parent(p, f"the lane parked on it {label}")
            cli.mutate(p, lane.id, lambda b: b.meta.update(lane="/x", parked_tip="abc123def456", parked_for=parent.id), None)
            with mock.patch.object(cli, "_proof_required"), mock.patch.object(cli, "_fix_at_close"), \
                    mock.patch.object(cli, "_lane_batch_tree", return_value=None):
                if label == "done in":
                    cli.task_done_in(p, types.SimpleNamespace(id=parent.id, done_in=host.id, reason="covered there",
                                                              json=False))
                else:
                    cur = c.find_brief(p, host.id)
                    cur.meta.update(status="done", batch=[parent.id])
                    c.save_brief(p, cur)
                    parent = c.find_brief(p, parent.id)
                    parent.meta["batched_in"] = host.id
                    c.save_brief(p, parent)
                    cli._settle_batch(p, cur, True)
            self.assertEqual(c.find_brief(p, parent.id).status, "done", label)
            left = c.find_brief(p, lane.id)
            self.assertFalse(left.meta.get("parked_for"), label)
            self.assertFalse(left.meta.get("parked_tip"), label)

    def test_the_fold_leaves_one_open_review_per_parent(self):
        import contextlib
        import io
        from sampo import cli, lanepilot
        p = self._project()
        parents = [self._parent(p, f"parent {n}") for n in ("first", "second")]
        for parent in parents:
            for n in range(3):  # three fix rounds each filed its own task before the dedupe
                cli._create(p, f"Review findings left on {parent.id} after its fix rounds", "FIX", "S", "captured",
                            source="discovered", raw=f"round {n}: MEDIUM: finding {n}", meta={"deferred_from": parent.id})
        self.assertEqual(sum(len(self._open_reviews(p, x.id)) for x in parents), 6)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            dry = lanepilot.fold_reviews(p, apply=False)
        self.assertIn("dry run", buf.getvalue())  # the counts print first
        self.assertEqual(sum(len(self._open_reviews(p, x.id)) for x in parents), 6)  # and the dry run changes nothing
        self.assertEqual(dry["left"], 2)
        lanepilot.fold_reviews(p, apply=True)
        for parent in parents:
            self.assertEqual(len(self._open_reviews(p, parent.id)), 1)
        self.assertEqual(lanepilot.fold_reviews(p, apply=True)["folded"], 0)  # a second run has nothing left to fold

    def _fold_fixture(self, p):
        from sampo import cli
        parents = [self._parent(p, f"parent {n}") for n in ("first", "second")]
        for parent in parents:
            for n in range(3):
                cli._create(p, f"Review findings left on {parent.id} after its fix rounds", "FIX", "S", "captured",
                            source="discovered", raw=f"round {n}: MEDIUM: finding {n}", meta={"deferred_from": parent.id})
        return parents

    def test_the_fold_verb_dry_runs_then_applies(self):
        import json
        p = self._project()
        parents = self._fold_fixture(p)
        dry = json.loads(self.fm("triggers", "--fold-reviews", "--json").stdout)["fold_reviews"]
        self.assertEqual((dry["left"], dry["folded"]), (2, 4))  # the verb reports the plan as JSON
        self.assertEqual(sum(len(self._open_reviews(p, x.id)) for x in parents), 6)  # and a dry run changes nothing
        self.assertIn("dry run", self.fm("triggers", "--fold-reviews").stdout)
        applied = json.loads(self.fm("triggers", "--fold-reviews", "--apply", "--json").stdout)["fold_reviews"]
        self.assertEqual((applied["left"], applied["folded"]), (2, 4))
        for parent in parents:
            self.assertEqual(len(self._open_reviews(p, parent.id)), 1)
        again = json.loads(self.fm("triggers", "--fold-reviews", "--apply", "--json").stdout)["fold_reviews"]
        self.assertEqual(again["folded"], 0)

    def test_a_keeper_dropped_between_plan_and_apply_takes_no_fold(self):
        from sampo import cli
        from sampo import core as c
        from sampo import lanepilot
        p = self._project()
        (parent, _) = self._fold_fixture(p)
        _total, _groups, plan = lanepilot._fold_plan(p)
        ((keeper, *rest),) = [v for v in plan.values() if v[0].meta["deferred_from"] == parent.id]
        cli.mutate(p, keeper.id, lambda b: b.meta.update(status="dropped"), None)  # the keeper closes after the plan
        lanepilot._fold_apply(p, plan)
        for d in rest:
            left = c.find_brief(p, d.id)
            self.assertNotIn(left.status, c.CLOSED)  # the group is skipped: no duplicate is closed into a closed keeper
            self.assertFalse(left.meta.get("folded_into"))
