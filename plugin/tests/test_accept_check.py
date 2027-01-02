"""T-4286: sampo lane accept starts the lane's affected check itself when the lane has no run at its tip (detached and
niced, never waited on); green queues the lane, red leaves it out with the failing classes named and no retry until the
tip moves, a cut-off check is started once more. The check always holds the four repo-shape classes, and a merge-commit
tip is checked against the whole branch's files. The detached start is one function (train._spawn_check) these tests
replace: none of them starts a real check or leaves a process behind."""
# map-links: plugin/lib/sampo/train.py plugin/lib/sampo/cli.py
import contextlib
import fcntl
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import types
import unittest
from unittest import mock

from helpers import ForemanTestCase, busy_factor
from test_lane_land import LandCase, OLD

from sampo import cli
from sampo import concerns
from sampo import core as c
from sampo import lanes
from sampo import train

HERE = os.path.dirname(os.path.abspath(__file__))


class CriterionOfALaneScript(unittest.TestCase):
    """T-15853: accept refused T-5454's checks as 'the draft statusline, which names Sampo's modules': the lane's own file."""

    def setUp(self):
        self.tmp = os.path.realpath(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.main, self.lane = os.path.join(self.tmp, "app"), os.path.join(self.tmp, "app.lanes", "T-1")
        self.shape = [("plugin/lib/sampo/core.py", "X = 1\n"), ("plugin/tests/run.py", "X = 1\n")]
        self.make([("plugin/lib/fmguard.py", "X = 1\n"), ("plugin/hooks/line", "from sampo import core\nprint(core)\n"), *self.shape])
        no_scratch = mock.patch("fmguard._draft_folders", return_value=[])  # a real lane is in no scratch folder
        no_scratch.start()
        self.addCleanup(no_scratch.stop)

    def make(self, files):
        for rel, text in files:
            os.makedirs(os.path.dirname(os.path.join(self.main, rel)), exist_ok=True)
            with open(os.path.join(self.main, rel), "w", encoding="utf-8") as f:
                f.write(text)
        git = ["git", "-C", self.main, "-c", "user.name=t", "-c", "user.email=t@example.com"]
        for a in (["init", "-q"], ["add", "."], ["commit", "-qm", "x"], ["worktree", "add", "-q", "-b", "l", self.lane]):
            subprocess.run([*git, *a], check=True, capture_output=True, timeout=60)

    def test_lane_script_of_its_own_plugin_passes_the_guard(self):
        for cmd in ("python3 plugin/hooks/line | grep -q x", f"cd {self.main} && python3 plugin/hooks/line | grep -q x"):
            cli.guard_criterion(None, self.lane, cmd)
            lanes.guard_criteria(None, None, [cmd], self.lane)  # the merge and the land judge it alike

    def test_lane_script_of_another_project_is_still_judged(self):  # failure case: a plugin folder the lane adds makes it no Sampo
        for rel, _ in self.shape:
            os.unlink(os.path.join(self.main, rel))  # the main checkout is not Sampo's; the lane still holds the shape
        with self.assertRaises(c.PolicyError):
            cli.guard_criterion(None, self.lane, "python3 plugin/hooks/line | grep -q x")

    def test_lane_script_elsewhere_and_a_write_outside_the_lane_are_refused(self):  # failure cases
        other = os.path.join(self.tmp, "line")
        shutil.copy(os.path.join(self.lane, "plugin/hooks/line"), other)
        for cmd in (f"python3 {other}", f"echo x > {self.main}/plugin/hooks/line"):
            with self.assertRaises(c.PolicyError, msg=cmd):
                cli.guard_criterion(None, self.lane, cmd)


class T6707DirtyLaneCountsIgnoredOutput(unittest.TestCase):
    """T-6707 review: git status omits ignored files, so a criterion's ignored output (out/result) passed accept's dirty
    check and ran on a tree that is not the tip. Such output makes the lane dirty; scratch and rebuilt folders do not."""

    def lane(self):
        d = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, d, True)
        subprocess.run(["git", "init", "-q", d], check=True, capture_output=True, timeout=60)
        with open(os.path.join(d, ".git", "info", "exclude"), "a", encoding="utf-8") as f:
            f.write("out/\n__pycache__/\n")
        return d

    def test_ignored_output_a_criterion_reads_makes_the_lane_dirty(self):
        d = self.lane()
        os.makedirs(os.path.join(d, "out"))
        with open(os.path.join(d, "out", "result"), "w", encoding="utf-8") as f:
            f.write("x\n")
        self.assertTrue(train._dirty_lane(d))

    def test_a_scratch_or_rebuilt_folder_is_not_dirty(self):
        d = self.lane()
        os.makedirs(os.path.join(d, "__pycache__"))
        with open(os.path.join(d, "__pycache__", "x.pyc"), "w", encoding="utf-8") as f:
            f.write("x")
        self.assertEqual(train._dirty_lane(d), "")

    def test_a_rebuilt_folder_in_a_subfolder_is_not_dirty(self):  # T-6707 review: plugin/tests/__pycache__/ is ignored too
        d = self.lane()
        os.makedirs(os.path.join(d, "plugin", "tests", "__pycache__"))
        with open(os.path.join(d, "plugin", "tests", "__pycache__", "x.pyc"), "w", encoding="utf-8") as f:
            f.write("x")
        self.assertEqual(train._dirty_lane(d), "")

    def test_a_guard_script_cache_in_state_is_not_dirty(self):  # T-6707 review: the guard writes state/guard-scripts.json
        d = self.lane()
        with open(os.path.join(d, ".git", "info", "exclude"), "a", encoding="utf-8") as f:
            f.write("state/\n")
        os.makedirs(os.path.join(d, "state"))
        with open(os.path.join(d, "state", "guard-scripts.json"), "w", encoding="utf-8") as f:
            f.write("{}\n")
        self.assertEqual(train._dirty_lane(d), "")

    def test_t6707_review_an_ignored_secret_in_a_cache_named_folder_is_dirty(self):  # the lanes' policy: build/.env is work
        d = self.lane()
        with open(os.path.join(d, ".git", "info", "exclude"), "a", encoding="utf-8") as f:
            f.write("build/\n")
        os.makedirs(os.path.join(d, "build"))
        with open(os.path.join(d, "build", ".env"), "w", encoding="utf-8") as f:
            f.write("TOKEN=x\n")
        self.assertNotEqual(train._dirty_lane(d), "", "an ignored secret is the lane's work, never a rebuilt cache")


class HiddenIndexEdits(unittest.TestCase):
    def test_the_gate_refuses_hidden_edits_without_changing_the_index(self):
        for flag in ("assume-unchanged", "skip-worktree"):
            with self.subTest(flag=flag), tempfile.TemporaryDirectory() as d:
                def git(*args):
                    return subprocess.run(["git", "-C", d, *args], check=True, capture_output=True, timeout=30).stdout

                git("init", "-q")
                name = "two words.py"
                with open(os.path.join(d, name), "w", encoding="utf-8") as f:
                    f.write("first")
                git("add", name)
                git("-c", "user.name=Fixture", "-c", "user.email=test@localhost", "commit", "-qm", "initial")
                self.assertFalse(train._dirty_lane(d))
                git("update-index", "--" + flag, "--", name)
                with open(os.path.join(d, name), "w", encoding="utf-8") as f:
                    f.write("other")
                before = git("ls-files", "-v")
                self.assertFalse(git("status", "--porcelain"))
                why = train._dirty_lane(d)
                self.assertIn(name, why)
                self.assertIn(flag, why)
                self.assertEqual(git("ls-files", "-v"), before)
                git("update-index", "--no-" + flag, "--", name)
                self.assertIn(name, train._dirty_lane(d))  # status may quote paths containing spaces

    def test_index_read_failure_is_not_clean(self):
        clean = subprocess.CompletedProcess([], 0, "")
        unreadable = subprocess.CompletedProcess([], 128, "")
        with mock.patch.object(train, "_git", side_effect=[clean, unreadable]):
            self.assertIn("index", train._dirty_lane("."))


class PluginTestOutputIsNotDirty(T6707DirtyLaneCountsIgnoredOutput):  # T-13244
    """T-13244: a mod's own test run (`claude plugin test`) writes .claude-plugin/types/ and a one-line tsconfig.json beside
    the mod; batch 9's accept refused its lane for them. They are regenerated each run: not the lane's work. A tsconfig.json
    with anything else in it is the mod's source and still dirty."""
    test_ignored_output_a_criterion_reads_makes_the_lane_dirty = None  # the parent's own cases run in the parent class
    test_a_scratch_or_rebuilt_folder_is_not_dirty = None
    test_a_rebuilt_folder_in_a_subfolder_is_not_dirty = None
    test_a_guard_script_cache_in_state_is_not_dirty = None
    test_t6707_review_an_ignored_secret_in_a_cache_named_folder_is_dirty = None

    def mod(self, tsconfig):
        d = self.lane()
        with open(os.path.join(d, ".git", "info", "exclude"), "a", encoding="utf-8") as f:
            f.write("mods/ui/.claude-plugin/types/\nmods/ui/tsconfig.json\n")
        types = os.path.join(d, "mods", "ui", ".claude-plugin", "types", "claude-code")
        os.makedirs(types)
        with open(os.path.join(types, "index.d.ts"), "w", encoding="utf-8") as f:
            f.write("export {}\n")
        with open(os.path.join(d, "mods", "ui", "tsconfig.json"), "w", encoding="utf-8") as f:
            f.write(tsconfig)
        return d

    def test_a_mods_test_kit_output_is_deleted_so_the_lane_is_clean(self):
        from sampo import lanes
        d = self.mod('{\n  "extends": "./.claude-plugin/types/tsconfig.json"\n}\n')
        self.assertNotEqual(train._dirty_lane(d), "", "still the lane's until deleted: nothing hidden there is skipped")
        self.assertEqual(sorted(lanes.drop_plugin_test_output(d)), ["mods/ui/.claude-plugin/types/", "mods/ui/tsconfig.json"])
        self.assertEqual(train._dirty_lane(d), "")
        self.assertFalse(os.path.exists(os.path.join(d, "mods", "ui", ".claude-plugin", "types")))

    def test_the_land_sweep_drops_it_before_its_dirty_check(self):
        # T-13244: accept was fixed; the sweep's own dirty check (land's left-out lanes) must drop the output too. The
        # sweep's probe is a closure of _merged_lanes, so the call is checked in its source, as a wiring test.
        import ast
        with open(train.__file__, encoding="utf-8") as f:
            tree = ast.parse(f.read())
        sweep = next(n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name == "_merged_lanes")
        calls = [ast.unparse(n.func) for n in ast.walk(sweep) if isinstance(n, ast.Call)]
        self.assertIn("_lanes.drop_plugin_test_output", calls)
        self.assertLess(
            min(n.lineno for n in ast.walk(sweep) if isinstance(n, ast.Call) and ast.unparse(n.func).endswith("drop_plugin_test_output")),
            min(n.lineno for n in ast.walk(sweep) if isinstance(n, ast.Call) and ast.unparse(n.func).endswith("_worktree_dirty")))

    def test_an_untracked_file_beside_ignored_output_in_types_is_kept_and_named(self):
        from sampo import lanes  # batch 10 adversary review: only the paths git calls ignored are deleted
        d = self.lane()
        with open(os.path.join(d, ".git", "info", "exclude"), "a", encoding="utf-8") as f:
            f.write("*.log\n")
        types = os.path.join(d, "mods", "ui", ".claude-plugin", "types")
        os.makedirs(types)
        for name, text in (("x.log", "out\n"), ("notes.txt", "a builder's file\n")):
            with open(os.path.join(types, name), "w", encoding="utf-8") as f:
                f.write(text)
        self.assertEqual(lanes.drop_plugin_test_output(d), ["mods/ui/.claude-plugin/types/x.log"])
        self.assertTrue(os.path.exists(os.path.join(types, "notes.txt")))
        self.assertEqual(train._dirty_lane(d), "mods/ui/.claude-plugin/types/notes.txt")

    def test_an_ignored_carriage_return_name_is_not_a_tracked_newline_name(self):
        from sampo import lanes
        d = self.lane()
        rel = "mods/ui/.claude-plugin/types/"
        os.makedirs(os.path.join(d, rel))
        kept, ignored = rel + "a\nb.log", rel + "a\rb.log"
        with open(os.path.join(d, ".git", "info", "exclude"), "a", encoding="utf-8") as f:
            f.write("a?b.log\n")
        for name in (kept, ignored):
            with open(os.path.join(d, name), "w", encoding="utf-8") as f:
                f.write("fixture")
        subprocess.run(["git", "-C", d, "add", "-f", "--", kept], check=True)
        subprocess.run(["git", "-C", d, "-c", "user.name=Fixture", "-c", "user.email=test@example.invalid",
                        "commit", "-qm", "tracked newline"], check=True)
        self.assertEqual(lanes.drop_plugin_test_output(d), [ignored])
        self.assertTrue(os.path.exists(os.path.join(d, kept)))
        self.assertFalse(os.path.exists(os.path.join(d, ignored)))

    def test_a_quoted_name_is_read_raw_so_its_escaped_twin_is_kept(self):
        from sampo import lanes  # review round 2: git C-quotes a tab name; the escaped text names another, untracked file
        d = self.lane()
        with open(os.path.join(d, ".git", "info", "exclude"), "a", encoding="utf-8") as f:
            f.write("a?b.log\ncaf*.log\n")  # the tab name and the accented one are ignored; the backslash-t one is not
        types = os.path.join(d, "mods", "ui", ".claude-plugin", "types")
        os.makedirs(types)
        for name in ("a\tb.log", "a\\tb.log", "café.log"):
            with open(os.path.join(types, name), "w", encoding="utf-8") as f:
                f.write("x\n")
        gone = lanes.drop_plugin_test_output(d)
        self.assertEqual(sorted(gone), sorted(["mods/ui/.claude-plugin/types/a\tb.log", "mods/ui/.claude-plugin/types/café.log"]))
        self.assertFalse(os.path.exists(os.path.join(types, "a\tb.log")))
        self.assertFalse(os.path.exists(os.path.join(types, "café.log")))
        self.assertTrue(os.path.exists(os.path.join(types, "a\\tb.log")), "the untracked escaped twin is the lane's: kept")

    def test_a_template_prefix_cannot_discard_a_longer_config(self):
        from sampo import lanes
        text = lanes._PLUGIN_TSCONFIG + " " * 32 + "// maintained here\n"
        d = self.mod(text)
        self.assertNotIn("mods/ui/tsconfig.json", lanes.drop_plugin_test_output(d))
        with open(os.path.join(d, "mods", "ui", "tsconfig.json"), encoding="utf-8") as f:
            self.assertEqual(f.read(), text)
        self.assertEqual(train._dirty_lane(d), "mods/ui/tsconfig.json")

    def test_a_hand_written_tsconfig_is_kept_and_still_the_lanes_work(self):
        from sampo import lanes
        d = self.mod('{\n  "extends": "./.claude-plugin/types/tsconfig.json",\n  "compilerOptions": {"strict": true}\n}\n')
        lanes.drop_plugin_test_output(d)
        self.assertTrue(os.path.exists(os.path.join(d, "mods", "ui", "tsconfig.json")))
        self.assertEqual(train._dirty_lane(d), "mods/ui/tsconfig.json")


class T6707CheckAliveNeedsAStart(unittest.TestCase):
    """T-6707 review: a check_ticks of 0 (no start time recorded yet, read right after spawn) is no start time: a live pid
    is alive, a dead one is not; a recorded start time must match the pid's."""

    def test_a_recorded_zero_start_is_alive_for_a_live_pid(self):
        self.assertTrue(train._check_alive({"check_pid": str(os.getpid()), "check_ticks": "0"}))

    def test_a_recorded_start_that_does_not_match_the_pid_is_not_alive(self):
        self.assertFalse(train._check_alive({"check_pid": str(os.getpid()), "check_ticks": "1"}))

    def test_a_recorded_start_that_matches_the_pid_is_alive(self):
        self.assertTrue(train._check_alive({"check_pid": str(os.getpid()),
                                            "check_ticks": str(train._ticks(os.getpid()))}))


class T5701CheckRecordKeepsNoZeroStart(unittest.TestCase):
    """T-5701 (T-4286 close review): a check record never keeps a 0 start time. A 0 read after the spawn is a process
    already gone, so the record keeps no pid either: a later process that takes the number is not the check, and
    stop_check never signals it."""

    def test_a_check_whose_process_is_already_gone_records_no_pid_or_start(self):
        proc = subprocess.Popen(["true"])
        proc.wait()
        self.assertEqual(train._start_record(proc.pid), {"check_pid": None, "check_ticks": None})
        self.assertFalse(train._check_alive(train._start_record(proc.pid)))

    def test_a_live_check_records_its_pid_and_start_time(self):
        rec = train._start_record(os.getpid())
        self.assertEqual(rec, {"check_pid": os.getpid(), "check_ticks": train._ticks(os.getpid())})
        self.assertTrue(train._check_alive({k: str(v) for k, v in rec.items()}))


FRESH ="2026-06-01T00:00:00Z"  # after OLD, the lane commit's date: a run at its tip
STALE = "2025-12-01T00:00:00Z"  # before it
CMD = c.repo_shape_cmd()  # a clean run's command: the repo-shape modules the train judges (T-10628: not the old four classes)
ASKED_ROW = [["self", "read the diff", "no findings"]]


def stub(exit_code=0, failed=(), cut_off=False, text=None, **extra):
    """A stand-in for the lane's `sampo check --affected --json`: prints what the real one's JSON carries (extra keys
    too, as cli's held record adds them: T-4491's deadline line)."""
    data = {"exit": exit_code, "failed": list(failed), "cut_off": cut_off, "tests": [], "changed": [], **extra}
    shown = json.dumps(data, indent=2)  # T-4418: over many lines, as cli.out prints it; one line was never the real form
    return [sys.executable, "-c", f"import sys; print({text!r} or ''); print({shown!r}); sys.exit({exit_code})"]


class AcceptCase(LandCase):
    def lane(self, *a, checked=False, **k):  # T-4767: accept's own tests start from a lane with no run on record
        return super().lane(*a, checked=checked, **k)

    def green_at_an_older_tip(self, tid):  # T-6369: a green check recorded at another tip; accept must not trust it
        cli.mutate(self.p, tid, lambda b: b.meta.update(check_state="green", check_tip="1" * 40), "x", {})

    def setUp(self):
        super().setUp()
        self.spawned = []  # (the keyword arguments _spawn_check was asked with)
        self.pid = os.getpid()  # a live process whose start time _ticks can read: the "running" check
        spawn = mock.patch.object(train, "_spawn_check", side_effect=self._spawn)
        spawn.start()
        self.addCleanup(spawn.stop)
        land = mock.patch.object(train, "spawn_land", return_value=(4242, "land.log"))
        self.land_started = land.start()
        self.addCleanup(land.stop)
        self.p = c.find_project(self.repo)

    def _spawn(self, p, b, main, **kw):
        self.spawned.append(kw)
        return self.pid, os.path.join(self.tmp, "check.log")

    def a_lane(self, n=1, run=None, name=None):
        """A finished lane (and its id); `run`: the timestamp of an affected run recorded on it, with the command."""
        tid = self.lane(n, name or f"f{n}.txt", when=OLD)
        if run:
            self.record_run(tid, run)
        return tid

    def record_run(self, tid, ts, cmd=CMD, result="exit 0 · 10 tests / OK"):
        b = c.find_brief(self.p, tid)
        b.add_evidence(c.AFFECTED_LABEL + cmd, result, step=1, affected=True, ts=ts, ran=True)
        c.save_brief(self.p, b)

    def accept(self, tid, no_check=False, no_land=False, unattended=True):  # T-13392: the pipeline's accept lands by default
        args = types.SimpleNamespace(audit=ASKED_ROW, json=False, no_check=no_check, no_land=no_land, unattended=unattended)
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            train.accept(self.p, c.find_brief(self.p, tid), self.repo, args)
        return out.getvalue()

    def brief(self, tid):
        return c.find_brief(self.p, tid)

    def meta_of(self, tid):
        return dict(self.brief(tid).meta)

    def queued(self):
        return train.first_ids(self.p)

    def tip(self, n):
        return self.git("rev-parse", "HEAD", cwd=os.path.join(self.tmp, f"lane{n}"))

    def child(self, tid, n, argv, tries=1, since=None):
        """The detached check process's own function, run here with a stub for the lane's check command."""
        return train._accept_check_child({"project": [self.p.slug, self.p.root, self.p.dir, self.p.lane], "main": self.repo,
                                          "id": tid, "tip": self.tip(n), "tries": tries, "argv": argv, "since": since})


class Lenses(AcceptCase):
    """T-4487: accept refuses, recording nothing, a lane whose close would refuse it for the audits it lacks: the
    lenses its tier needs, and adversary when its own diff is security-sensitive."""

    def accept_rows(self, tid, rows):
        args = types.SimpleNamespace(audit=rows, json=False, no_check=False)
        with contextlib.redirect_stdout(io.StringIO()):
            train.accept(self.p, c.find_brief(self.p, tid), self.repo, args)

    def test_lenses_m_lane_with_one_audit_is_refused_and_records_nothing(self):  # T-4487
        tid = self.lane(1, "f1.py", when=OLD, tier="M")  # T-5715: code with no linked test scores normal; a text file reads trivial
        with self.assertRaises(c.PolicyError) as e:
            self.accept_rows(tid, [["edge", "read the diff", "no findings"]])
        self.assertIn("audit missing: --lens 'intent: <result>'", str(e.exception))
        self.assertFalse(list(self.brief(tid).audits()), "nothing recorded when accept refuses")

    def test_lenses_security_sensitive_diff_also_needs_adversary(self):  # T-4487
        tid = self.lane(1, "auth.py", when=OLD, tier="M")
        b = self.brief(tid)
        rows = [["intent", "read the diff", "fine"], ["edge", "read the diff", "no findings"]]
        gaps = train._accept_gaps(b, os.path.join(self.tmp, "lane1"), self.repo, [(r[0], r[1], r[2]) for r in rows])
        # the close's own words (cli._audit_gaps): edge does not stand in for adversary on a sensitive diff
        self.assertTrue(any(g.startswith("audit missing: adversary (security-sensitive: auth.py)") for g in gaps), gaps)
        self.assertTrue(all("security-sensitive" in g for g in gaps), gaps)
        with self.assertRaises(c.PolicyError) as e:
            self.accept_rows(tid, rows)
        self.assertIn("audit missing: adversary", str(e.exception))
        self.assertFalse(list(self.brief(tid).audits()), "nothing recorded when accept refuses")

    def test_lenses_full_set_is_accepted(self):  # T-4487
        tid = self.lane(1, "auth.py", when=OLD, tier="M")
        rows = [(lens, "read the diff", "fine") for lens in ("intent", "edge", "adversary")]
        self.assertEqual(train._accept_gaps(self.brief(tid), os.path.join(self.tmp, "lane1"), self.repo, rows), [])


class Starts(AcceptCase):
    def test_a_lane_that_changes_during_criteria_cannot_inherit_the_audit(self):
        for i, change in enumerate(("worktree", "commit"), 1):
            with self.subTest(change=change):
                tid = self.lane(i, f"f{i}.txt", when=OLD, reviewed=False)
                before = self.brief(tid).audits()

                def move(b, path, slug):
                    self.assertEqual(slug, self.p.slug)
                    if change == "commit":
                        subprocess.run(["git", "-C", path, "commit", "--allow-empty", "-qm", "another tip"], check=True)
                    else:
                        with open(os.path.join(path, "late.py"), "w") as f:
                            f.write("unreviewed = True\n")
                    return []

                with mock.patch.object(train, "_criteria_red", side_effect=move), c.git_seen():
                    with self.assertRaisesRegex(c.PolicyError, "changed during review"):
                        self.accept(tid)
                b = self.brief(tid)
                self.assertEqual(b.audits(), before)
                self.assertFalse(b.meta.get("reviewed_tip"))
                self.assertFalse(b.meta.get("accepted_tip"))
                self.assertEqual(self.spawned, [])
                self.land_started.assert_not_called()

    def test_a_stale_run_starts_the_check_detached_and_accept_returns_at_once(self):  # starts
        tid = self.a_lane(1, run=STALE)
        out = self.accept(tid)
        self.assertEqual(len(self.spawned), 1, out)
        self.assertEqual(self.spawned[0]["tip"], self.tip(1))
        self.assertIn("check started", out)
        self.assertEqual(self.queued(), [], "queued only when the check is green")
        self.land_started.assert_not_called()
        m = self.meta_of(tid)
        self.assertEqual((m["check_state"], m["check_tip"], m["check_pid"], m["check_tries"]), ("running", self.tip(1), str(self.pid), "1"))  # meta holds strings
        self.assertIn("(audit self)", open(self.brief(tid).path).read(), "the review is recorded before the check starts")

    def test_a_lane_with_no_run_at_all_starts_the_check(self):  # starts
        tid = self.a_lane(1)
        self.accept(tid)
        self.assertEqual(len(self.spawned), 1)
        self.assertEqual(self.queued(), [])

    def test_live_accept_queues_the_lane_with_no_check(self):  # T-5447: the behind suite judges a live merge
        tid = self.a_lane(1, run=STALE)
        with mock.patch.object(train, "live_mode", return_value=True):
            out = self.accept(tid)
        self.assertEqual(self.spawned, [], out)
        self.assertEqual(self.queued(), [tid])

    def test_no_check_start_under_no_background_says_the_command_to_run_by_hand(self):  # starts
        tid = self.a_lane(1)
        with mock.patch.object(train, "_spawn_check", return_value=None):
            out = self.accept(tid)
        self.assertIn(f"sampo check --affected --hold --evidence {tid}", out)
        self.assertEqual(self.queued(), [])


class Green(AcceptCase):
    def test_a_green_check_queues_the_lane_first_and_starts_the_land(self):  # green
        tid = self.a_lane(1, run=STALE)
        self.accept(tid)
        self.assertEqual(self.child(tid, 1, stub(0)), 0)
        m = self.meta_of(tid)
        self.assertEqual(m["check_state"], "green")
        self.assertIn("accepted_at", m)
        self.assertEqual(self.queued(), [tid])
        self.land_started.assert_called_once()
        self.assertIn("check green", self.brief(tid).section("Log"))

    def test_a_green_check_child_leaves_one_accepted_event_the_replay_reads_and_an_unrounded_stamp(self):  # T-13915
        tid = self.a_lane(1, run=STALE)
        self.accept(tid)
        self.assertEqual(self.child(tid, 1, stub(0)), 0)
        events = c.ledger_events(self.p, ("accepted",), task=tid)
        self.assertEqual(len(events), 1, events)  # one accept, one 'accepted' event: what ledgerreplay reads
        stamp = self.meta_of(tid)["accepted_at"]
        self.assertNotEqual(float(stamp), round(float(stamp), 1), "accepted_at is stored unrounded")

    def test_a_green_check_joins_a_running_land_without_starting_another(self):  # green
        tid = self.a_lane(1)
        self.accept(tid)
        with mock.patch.object(train, "landing", return_value=True):
            self.child(tid, 1, stub(0))
        self.assertEqual(self.queued(), [tid])
        self.land_started.assert_not_called()


class NoLand(AcceptCase):  # T-12610: accept --no-land queues the lane and starts no background land
    def test_no_land_queues_a_fresh_lane_and_starts_no_land(self):
        tid = self.a_lane(1, run=FRESH)
        out = self.accept(tid, no_land=True)
        self.assertEqual(self.queued(), [tid], out)
        self.land_started.assert_not_called()
        self.assertIn("no land started", out)

    def test_no_land_green_check_queues_but_its_process_starts_no_land(self):
        tid = self.a_lane(1, run=STALE)
        self.accept(tid, no_land=True)
        self.assertEqual(self.child(tid, 1, stub(0)), 0)
        self.assertEqual(self.queued(), [tid])
        self.land_started.assert_not_called()

    def test_a_plain_accept_after_no_land_starts_the_land_again(self):
        tid = self.a_lane(1, run=FRESH)
        self.accept(tid, no_land=True)
        self.land_started.assert_not_called()
        self.accept(tid)
        self.land_started.assert_called_once()


class LeadAccept(AcceptCase):  # T-13392: a lead's accept queues its lane and starts no land, so its merge is never refused by one
    def test_a_lead_accept_queues_the_lane_and_starts_no_land(self):
        tid = self.a_lane(1, run=FRESH)
        out = self.accept(tid, unattended=False)
        self.assertEqual(self.queued(), [tid], out)
        self.land_started.assert_not_called()
        self.assertIn("no land started", out)
        self.assertFalse(train.train_live(self.p), "no land holds the train lock for the lead's merge")

    def test_a_lead_accept_with_a_green_check_starts_no_land_either(self):
        tid = self.a_lane(1, run=STALE)
        self.accept(tid, unattended=False)
        self.assertEqual(self.child(tid, 1, stub(0)), 0)
        self.assertEqual(self.queued(), [tid])
        self.land_started.assert_not_called()

    def test_an_unattended_accept_still_starts_the_land(self):
        tid = self.a_lane(1, run=FRESH)
        self.accept(tid, unattended=True)
        self.land_started.assert_called_once_with(self.p, self.repo, [tid], approved=False)

    def test_the_lane_pilot_accepts_unattended(self):  # the pilot's accept is the pipeline's: its argv carries --unattended
        from sampo import breaker, lanepilot
        argv = []

        class Stop(Exception):
            pass

        def popen(cmd, **kw):
            argv.extend(cmd)
            raise Stop()

        with mock.patch.object(lanepilot.subprocess, "Popen", side_effect=popen), \
                mock.patch.object(breaker, "stage", side_effect=lambda *a, **k: contextlib.nullcontext(
                    types.SimpleNamespace(remaining=lambda: 60, limit=60))):
            with self.assertRaises(Stop):
                lanepilot._accept("T-1", self.repo)
        self.assertIn("--unattended", argv)


class Running(AcceptCase):
    def test_a_second_accept_says_the_check_is_running_and_starts_none(self):  # running
        tid = self.a_lane(1)
        self.accept(tid)
        out = self.accept(tid)
        self.assertEqual(len(self.spawned), 1, out)
        self.assertRegex(out, rf"check is running \(pid {self.pid},")
        self.assertEqual(self.queued(), [])

    def test_a_check_whose_process_is_gone_is_not_running(self):  # running
        tid = self.a_lane(1)
        self.accept(tid)
        cli.mutate(self.p, tid, lambda b: b.meta.__setitem__("check_ticks", 1), "x", {})  # the pid's start is another's now
        out = self.accept(tid)
        self.assertEqual(len(self.spawned), 2, "a dead check is cut off: started once more\n" + out)
        self.assertEqual(self.meta_of(tid)["check_tries"], "2")


class Red(AcceptCase):
    def test_a_red_check_leaves_the_lane_out_with_the_failing_classes_on_the_task(self):  # red
        tid = self.a_lane(1)
        self.accept(tid)
        self.assertEqual(self.child(tid, 1, stub(1, failed=["test_docs.PluginFiles", "test_run.EnvClassified"])), 1)
        m = self.meta_of(tid)
        self.assertEqual(m["check_state"], "red")
        self.assertEqual(m["check_failed"], "test_docs.PluginFiles test_run.EnvClassified")
        self.assertIn("test_docs.PluginFiles", self.brief(tid).section("Log"))
        self.assertEqual(self.queued(), [])
        self.land_started.assert_not_called()

    def test_a_red_lane_is_not_checked_again_until_its_tip_moves(self):  # red
        tid = self.a_lane(1)
        self.accept(tid)
        self.child(tid, 1, stub(1, failed=["test_docs.PluginFiles"]))
        out = self.accept(tid)
        self.assertEqual(len(self.spawned), 1, out)
        self.assertIn("test_docs.PluginFiles", out)
        self.assertIn("no retry until", out)
        lane = os.path.join(self.tmp, "lane1")
        with open(os.path.join(lane, "fix.txt"), "w") as f:
            f.write("fix\n")
        self.git("add", "fix.txt", cwd=lane)
        subprocess.run(["git", "-C", lane, "commit", "-qm", "fix"], check=True, capture_output=True,
                       env=dict(os.environ, GIT_AUTHOR_DATE=OLD, GIT_COMMITTER_DATE=OLD))
        self.accept(tid)
        self.assertEqual(len(self.spawned), 2, "the tip moved: checked again")
        self.assertEqual(self.meta_of(tid)["check_tip"], self.tip(1))
        self.assertNotIn("check_failed", self.meta_of(tid))

    def test_the_land_leaves_a_red_lane_out_and_names_the_classes(self):  # red
        tid = self.a_lane(1)
        self.accept(tid)
        self.child(tid, 1, stub(1, failed=["test_docs.PluginFiles"]))
        r = self.land(check=False)
        self.assertIn(tid, r.stdout + r.stderr)
        self.assertIn("test_docs.PluginFiles", r.stdout + r.stderr)
        self.assertFalse(os.path.exists(os.path.join(self.repo, "f1.txt")), "left out, not trained")


class CutOff(AcceptCase):
    def test_a_cut_off_check_is_started_once_more_by_its_own_process(self):  # cut_off
        tid = self.a_lane(1)
        self.accept(tid)
        self.child(tid, 1, stub(124, cut_off=True))
        self.assertEqual(len(self.spawned), 2)
        self.assertEqual(self.spawned[1]["tries"], 2)
        self.assertEqual(self.meta_of(tid)["check_state"], "running")
        self.assertEqual(self.queued(), [])

    def test_a_check_cut_off_twice_is_left_out_by_the_land_not_started_a_third_time(self):  # cut_off
        # T-4404: an explicit accept starts it again (test_accept_restart); the land and the check itself never do
        tid = self.a_lane(1)
        self.accept(tid)
        self.child(tid, 1, stub(124, cut_off=True))
        self.child(tid, 1, stub(124, cut_off=True), tries=2)
        self.assertEqual(len(self.spawned), 2)
        self.assertEqual(self.meta_of(tid)["check_state"], "cut_off")
        self.assertIn("cut off or ended without a result twice", train._check_hold(self.brief(tid), self.tip(1), self.repo))
        self.assertEqual(len(self.spawned), 2)

    def test_a_check_with_no_command_to_run_is_held_and_the_line_names_the_command_to_set(self):  # T-14658: a hand merge too
        from sampo import cli
        tid = self.a_lane(1)
        self.accept(tid)
        said = "import sys; sys.exit('sampo: no affected-tests command: sampo check affected CMD')"
        self.child(tid, 1, [sys.executable, "-c", said], tries=2)
        log = os.path.join(self.tmp, "check.log")
        with open(log, "w") as f:
            f.write("sampo: " + str(cli.NoAffectedRunner("no affected-tests command: sampo check affected '<cmd>'")) + "\n")
        b = self.brief(tid)
        b.meta["check_log"] = log
        why = train._check_hold(b, self.tip(1), self.repo)
        self.assertIn("this repo names no affected-tests command", why)
        self.assertIn("sampo check affected '<cmd", why)
        self.assertNotIn("cut off", why)

    def test_a_check_that_printed_no_result_counts_as_cut_off(self):  # cut_off
        tid = self.a_lane(1)
        self.accept(tid)
        self.child(tid, 1, [sys.executable, "-c", "print('boom')"], tries=2)
        self.assertEqual(self.meta_of(tid)["check_state"], "cut_off")


class Listed(AcceptCase):
    def test_lane_list_and_next_say_checking_then_the_red_classes(self):  # running
        tid = self.a_lane(1)
        self.accept(tid)
        self.assertEqual(train.check_notes(c.load_briefs(self.p), self.repo), {tid: "checking"})
        listed = json.loads(self.fm("lane", "list", "--json").stdout)["lanes"]
        self.assertEqual([r["check"] for r in listed if r["tasks"]], ["checking"])
        self.child(tid, 1, stub(1, failed=["test_run.EnvClassified"]))
        self.assertEqual(train.check_notes(c.load_briefs(self.p), self.repo), {tid: "check red: test_run.EnvClassified"})
        self.assertIn("check red: test_run.EnvClassified", self.fm("lane", "list").stdout)


class Fresh(AcceptCase):
    def test_a_lane_with_a_fresh_run_queues_as_today_and_starts_no_check(self):  # fresh
        tid = self.a_lane(1, run=FRESH)
        out = self.accept(tid)
        self.assertEqual(self.spawned, [], out)
        self.assertEqual(self.queued(), [tid])
        self.land_started.assert_called_once()
        self.assertNotIn("check_state", self.meta_of(tid))

    def test_a_fresh_run_that_did_not_hold_the_repo_shape_classes_counts_as_stale_and_starts_the_check(self):  # fresh
        tid = self.lane(1, "f1.txt", when=OLD)
        self.record_run(tid, FRESH, cmd="python3 plugin/tests/run.py test_x")
        out = self.accept(tid)
        self.assertEqual(len(self.spawned), 1, out)
        self.assertEqual(self.queued(), [], "queued only when its own check, holding the classes, is green")


class NoCheck(AcceptCase):
    def test_no_check_on_a_lane_whose_fresh_run_held_the_classes_queues_as_today(self):  # no_check
        tid = self.a_lane(1, run=FRESH)
        self.accept(tid, no_check=True)
        self.assertEqual(self.spawned, [])
        self.assertEqual(self.queued(), [tid])
        self.assertIn("accepted_at", self.meta_of(tid))

    def test_no_check_with_no_run_at_its_tip_is_refused_with_the_command_that_runs_the_classes(self):  # no_check repo_shape
        tid = self.a_lane(1, run=STALE)
        with self.assertRaises(c.PolicyError) as e:
            self.accept(tid, no_check=True)
        msg = str(e.exception)
        self.assertIn("Drop --no-check", msg)  # T-10628: accept runs the shape modules and queues without the long check
        for name in c.repo_shape_modules():
            self.assertIn(name, msg)
        self.assertEqual(self.spawned, [])
        self.assertEqual(self.queued(), [])
        self.assertNotIn("(audit self)", open(self.brief(tid).path).read(), "nothing recorded")


class LiveLauncher(AcceptCase):
    """T-5359: a workflow agent's lane has builder_proc = the launching session (alive for days) and no builder_returned.
    The accept's review of its tip is its return: the same accept queues it, a commit after that un-finishes it."""

    def launched(self, n=1):
        from sampo import bus
        tid = self.a_lane(n)
        self.record_clean_run(tid)
        b = self.brief(tid)
        b.meta["builder_proc"] = f"{bus.host_id()}|{os.getpid()}|{bus._proc(os.getpid())[1]}"
        self.assertNotIn("builder_returned", b.meta)
        c.save_brief(self.p, b)
        return tid

    def unstamp(self, tid):
        """The lane fixture stamps the accept a lane merge reads (T-5968): the accept under test makes its own."""
        b = self.brief(tid)
        for k in ("accepted_tip", "reviewed_tip"):
            b.meta.pop(k, None)
        c.save_brief(self.p, b)

    def commit_in(self, n, name):
        lane = os.path.join(self.tmp, f"lane{n}")
        with open(os.path.join(lane, name), "w") as f:
            f.write("more\n")
        self.git("add", name, cwd=lane)
        later = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(time.time() + 60))  # after accepted_at, whatever its rounding
        subprocess.run(["git", "-C", lane, "commit", "-qm", "after the accept"], check=True, capture_output=True,
                       env=dict(os.environ, GIT_AUTHOR_DATE=later, GIT_COMMITTER_DATE=later))

    def test_the_first_accept_queues_it_and_a_commit_after_it_un_finishes_it_until_the_next_accept(self):
        tid = self.launched()
        out = self.accept(tid, no_check=True)
        self.assertNotIn("not queued", out)
        self.assertEqual(self.queued(), [tid])
        self.assertIn("accepted_at", self.meta_of(tid))
        self.commit_in(1, "more.txt")
        self.assertNotIn(tid, c.finished_lanes(self.p, c.load_briefs(self.p), 0, fresh=True), "a commit past the review")
        self.record_clean_run(tid, ts=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(time.time() + 120)))  # after the commit
        self.assertNotIn("not queued", self.accept(tid, no_check=True), "the next accept reviews the new tip")
        self.assertIn(tid, c.finished_lanes(self.p, c.load_briefs(self.p), 0, fresh=True))

    def test_t15594_the_pilot_takes_a_return_only_when_its_sweep_runs(self):  # T-15594: lead mode, pilot off, escalated
        from sampo import lanedrive, lanes, pilotsig
        tid = self.launched()
        b = self.brief(tid)
        with mock.patch.object(pilotsig, "_off", return_value=False):
            self.assertTrue(lanes._pilot_takes_return(self.p, b), "the pilot on, not lead, not escalated: its sweep takes it")
            b.meta["pilot_escalated"] = "why"
            self.assertFalse(lanes._pilot_takes_return(self.p, b), "an escalated lane is the lead's")
            b.meta.pop("pilot_escalated")
            lanedrive.set_mode(self.p, "lead")
            self.assertFalse(lanes._pilot_takes_return(self.p, b), "lead mode: lanepilot._awaiting lists no lane")
            lanedrive.set_mode(self.p, "pilot")
        with mock.patch.object(pilotsig, "_off", return_value=True):
            self.assertFalse(lanes._pilot_takes_return(self.p, b), "the pilot off: no sweep takes the return")

    def test_t15594_a_stop_with_no_return_stamp_is_named_apart_not_the_pilots(self):  # T-15594: no stamp, not "returned"
        from sampo import pilotsig, recover
        tid = self.launched()
        causes = {tid: ("no_report", ""), "T-99999": ("uncommitted", "")}
        with mock.patch.object(pilotsig, "_off", return_value=False):
            self.assertEqual(recover.pilot_split(self.p, [self.brief(tid)], [tid, "T-99999"], causes),
                             ([], [], [tid], ["T-99999"]), "no return stamp: named apart; the uncommitted one still relaunches")
            b = self.brief(tid)
            b.meta["builder_returned"] = c.iso(time.time())
            c.save_brief(self.p, b)
            self.assertEqual(recover.pilot_split(self.p, [self.brief(tid)], [tid], {tid: ("no_report", "")}), ([tid], [], [], []),
                             "a stamped return is the pilot's")
            b.meta["pilot_escalated"] = "why"
            self.assertEqual(recover.pilot_split(self.p, [b], [tid], {tid: ("no_report", "")}), ([], [tid], [], []),
                             "a lane the pilot gave up is the lead's")
        with mock.patch.object(pilotsig, "_off", return_value=True):
            self.assertEqual(recover.pilot_split(self.p, [self.brief(tid)], [tid], {tid: ("no_report", "")}), ([], [tid], [], []),
                             "the pilot off: the return is the lead's")

    def test_t15388_a_fresh_question_waits_30_seconds_for_git_status_and_a_time_out_stays_not_ready(self):  # T-15388
        tid = self.launched()
        self.accept(tid, no_check=True)
        real, seen = c._git, []

        def timed(root, *args, **k):
            if "status" in args and "--porcelain" in args:
                seen.append(k.get("timeout"))
            return real(root, *args, **k)

        with mock.patch.object(c, "_git", timed):
            self.assertIn(tid, c.finished_lanes(self.p, c.load_briefs(self.p), 0, fresh=True), "a clean queued lane is ready")
        self.assertEqual(set(seen), {30}, "a fresh question gives git status 30 s, not the 2 s of a listing")

        def timed_out(root, *args, **k):  # failure case: git status times out; the lane is held, never read as clean
            if "status" in args and "--porcelain" in args:
                return subprocess.CompletedProcess(args, 124, "", "timed out")
            return real(root, *args, **k)

        with mock.patch.object(c, "_git", timed_out):
            self.assertNotIn(tid, c.finished_lanes(self.p, c.load_briefs(self.p), 0, fresh=True),
                             "a time-out is not a clean tree")

    def test_refused_tip_records_review_but_explains_the_park_before_another_accept(self):
        from sampo import lanes
        tid = self.launched()
        self.unstamp(tid)
        tip = self.git("rev-parse", "HEAD", cwd=os.path.join(self.tmp, "lane1"))
        lanes.stop_mark(self.p, tid, "refused", tip=tip)
        out = self.accept(tid, no_check=True)
        self.assertIn("parked by an earlier land", out)
        self.assertIn("refused", out)
        self.assertIn(tip[:12], out)
        self.assertNotIn("not a finished lane", out)
        self.assertEqual(self.queued(), [])
        self.assertEqual(self.meta_of(tid).get("reviewed_tip"), tip)
        self.assertNotIn("accepted_tip", self.meta_of(tid))

    def test_an_accept_names_the_lenses_a_reviewer_read_at_its_tip_and_never_a_self_audit(self):  # T-14038
        tid = self.launched()
        tip = self.git("rev-parse", "HEAD", cwd=os.path.join(self.tmp, "lane1"))
        for from_main in (True, False):  # the lead by hand, then a builder from its own lane
            with mock.patch.object(train, "_accept_from_main", return_value=from_main):
                self.accept(tid, no_check=True)
            self.assertTrue(self.brief(tid).audits())
            self.assertEqual(self.meta_of(tid)["reviewed_ok"], [], "no reviewer read it: a later review reads it all")
        b = self.brief(tid)
        b.add_audit("edge", "claude review", "ok", tree=c.worktree_id(b.meta["lane"]), review=True)
        c.save_brief(self.p, b)
        self.accept(tid, no_check=True)
        self.assertEqual(self.meta_of(tid)["reviewed_ok"], [f"edge:{tip}"])

    def test_an_accept_that_queues_nothing_leaves_no_accepted_at(self):  # T-4239: accepted_at means queued
        tid = self.launched()
        self.unstamp(tid)
        lane = os.path.join(self.tmp, "lane1")
        with open(os.path.join(lane, "wip.txt"), "w") as f:
            f.write("uncommitted\n")  # work in hand
        out = self.accept(tid, no_check=True)
        self.assertIn("not queued", out)
        self.assertEqual(self.queued(), [])
        self.assertNotIn("accepted_at", self.meta_of(tid))
        self.assertNotIn("accepted_tip", self.meta_of(tid), "T-5968 review 6: no queue, no review stamp a land could read")

    def test_t6707_review_no_check_on_a_dirty_lane_runs_no_criterion_and_records_no_audit(self):  # T-6369: the tip, not the tree
        tid = self.launched()
        self.unstamp(tid)
        with open(os.path.join(self.tmp, "lane1", "wip.txt"), "w") as f:
            f.write("uncommitted\n")
        with mock.patch.object(train, "_criteria_red", return_value=[]) as red:
            out = self.accept(tid, no_check=True)
        red.assert_not_called()
        self.assertIn("not queued", out)
        self.assertFalse(list(self.brief(tid).audits()), "a dirty tree records no audit: nothing is judged at its tip")

    def test_a_queued_accept_stamps_the_tip_it_reviewed(self):  # T-5968 review 6
        tid = self.launched()
        self.unstamp(tid)
        self.assertNotIn("not queued", self.accept(tid, no_check=True))
        self.assertEqual(self.meta_of(tid).get("accepted_tip"), self.git("rev-parse", "HEAD", cwd=os.path.join(self.tmp, "lane1")))

    def test_a_refused_accept_marks_no_review(self):
        tid = self.launched()
        b = self.brief(tid)
        b.meta["tier"] = "M"  # T-5516: an S lane's self audit is implicit, so with none typed an M lane (intent needed) refuses
        c.save_brief(self.p, b)
        args = types.SimpleNamespace(audit=[], json=False, no_check=True)
        # T-5715: the lane's file is a plain one-line text file, which scores trivial; the claimed tier is what's tested here
        with mock.patch.dict(os.environ, {"FOREMAN_PROCESS_TIER": "off"}), self.assertRaises(cli.UsageError), \
                contextlib.redirect_stdout(io.StringIO()):
            train.accept(self.p, self.brief(tid), self.repo, args)
        self.assertNotIn(tid, c.finished_lanes(self.p, c.load_briefs(self.p), 0, fresh=True))

    def test_a_review_mark_for_another_tip_is_no_review(self):
        tid = self.launched()
        b = self.brief(tid)
        b.meta["reviewed_tip"] = "0" * 40  # stale or damaged
        c.save_brief(self.p, b)
        self.assertNotIn(tid, c.finished_lanes(self.p, c.load_briefs(self.p), 0, fresh=True))
        b.meta["reviewed_tip"] = self.tip(1)
        c.save_brief(self.p, b)
        self.assertIn(tid, c.finished_lanes(self.p, c.load_briefs(self.p), 0, fresh=True))


class RepoShape(AcceptCase):
    def test_the_started_check_holds_the_repo_shape_classes(self):  # repo_shape
        tid = self.a_lane(1)
        self.accept(tid)
        argv = train._check_argv(self.brief(tid), None)
        self.assertEqual(argv[argv.index("check") + 1:][:1], ["--affected"])
        self.assertIn("--hold", argv)
        self.assertIn(f"--evidence", argv)
        # T-10628: the sweeps follow (2026-12-04: three of them); T-5340 added the last three scans (LazyPatterns,
        # StageClock, playbook Repo) to REPO_SHAPE without this expectation: T-14596 brings it up to date
        self.assertEqual(c.repo_shape_classes(), ("test_docs.PluginFiles", "test_left_out.LeftOut",
                                                  "test_rename_aliases.RenameAliases", "test_run.EnvClassified",
                                                  *c.REPO_SWEEP, "test_core.LazyPatterns", "test_hooks.StageClock",
                                                  "test_playbook_check.Repo"))
        self.assertEqual(c.REPO_SWEEP[0], "test_run.ClosureReuse")

    def test_hold_adds_the_classes_to_an_affected_run_that_links_no_test(self):  # repo_shape
        os.makedirs(os.path.join(self.repo, "plugin", "tests"), exist_ok=True)
        with open(os.path.join(self.repo, "plugin", "tests", "run.py"), "w") as f:
            f.write("# the runner\n")
        self.fm("check", "affected", "python3 -m pytest -q {tests}")
        cmd, tests, _ = cli.affected(self.p, since="HEAD", hold=True)
        for name in c.repo_shape_classes():
            self.assertIn(name, cmd)
        self.assertTrue(tests)
        plain, _, _ = cli.affected(self.p, since="HEAD")
        self.assertFalse(plain and "PluginFiles" in plain, "a plain affected run is unchanged")

    def test_hold_runs_the_classes_outside_the_green_modules_with_or_without_links(self):  # T-14090
        remaining = ("test_train.ExcuseSitesKnownRed", "test_train.EveryPathToTrunkIsReviewed",
                     "test_core.LazyPatterns", "test_hooks.StageClock", "test_playbook_check.Repo")
        covered = tuple(n for n in c.repo_shape_classes() if n.split(".")[0] in c.repo_shape_modules())
        self.assertEqual(c.repo_shape_classes(), covered + remaining)
        os.makedirs(os.path.join(self.repo, "plugin", "tests"), exist_ok=True)
        with open(os.path.join(self.repo, "plugin", "tests", "run.py"), "w") as f:
            f.write("# the runner\n")
        self.fm("check", "affected", "python3 -m pytest -q {tests}")
        only = ["plugin/tests/test_zz_shape.py"]
        with open(os.path.join(self.repo, *only[0].split("/")), "w") as f:  # T-11715: a linked test that exists (build drops a missing one)
            f.write("import unittest\n\n\nclass ZZ(unittest.TestCase):\n    def test_ok(self):\n        pass\n")
        cmd, tests, _ = cli.affected(self.p, since="HEAD", hold=True, only=only, shape_green=True)
        self.assertIn("test_zz_shape", cmd)
        with self.subTest(linked=True):
            self.assertEqual(cmd.split(" && ")[-1], c.repo_shape_cmd(remaining))
        os.remove(os.path.join(self.repo, *only[0].split("/")))
        cmd, _, _ = cli.affected(self.p, since="HEAD", hold=True, shape_green=True)
        with self.subTest(linked=False):
            self.assertEqual(cmd, c.repo_shape_cmd(remaining))
        cmd, _, _ = cli.affected(self.p, since="HEAD", hold=True)
        self.assertEqual(cmd, c.repo_shape_cmd(c.REPO_SHAPE), "no credit after a cut stage")

    def test_hold_counts_an_independently_linked_whole_module_only_for_the_native_runner(self):
        folder = os.path.join(self.repo, "plugin", "tests")
        os.makedirs(folder, exist_ok=True)
        for file in ("run.py", "test_train.py"):
            with open(os.path.join(folder, file), "w") as f:
                f.write("# fixture CLASS_IDS\n")
        path = "plugin/tests/test_train.py"
        runner = "python3 plugin/tests/run.py {names}"
        for template, narrow in ((runner, False), (runner, True), ("python3 -m pytest -q {tests}", False)):
            ids = {path: ["ExcuseSitesKnownRed"]} if narrow else {}
            with self.subTest(template=template, narrow=narrow), mock.patch.object(cli, "_class_ids", return_value=ids):
                self.fm("check", "affected", template)
                cmd, _, _ = cli.affected(self.p, since="HEAD", hold=True, only=[path], shape_green=True)
                linked, _, extra = cmd.partition(" && ")
                self.assertIn("test_train::ExcuseSitesKnownRed" if narrow else "test_train", linked)
                self.assertIn("test_core.LazyPatterns", extra)
                self.assertEqual("test_train.ExcuseSitesKnownRed" in extra, template != runner)
                self.assertEqual("test_train.EveryPathToTrunkIsReviewed" in extra, narrow or template != runner)

    def test_shape_green_needs_the_held_lanes_own_tip_even_with_since(self):
        tip = "a" * 40
        brief = types.SimpleNamespace(meta={})
        project = types.SimpleNamespace(root=self.repo, lane=self.repo)
        args = types.SimpleNamespace(hold=True, shape_green=True, evidence="T-1")
        with mock.patch.object(cli, "_held_lane_tip", return_value=tip), \
                mock.patch.object(c, "find_brief", return_value=brief), \
                mock.patch.object(cli, "affected", side_effect=StopIteration) as selection:
            for args.since in (None, "HEAD"):
                for recorded in (None, "b" * 40, tip):
                    brief.meta["check_shape"] = recorded
                    with self.assertRaises(StopIteration):
                        cli._check_affected(project, args)
                    self.assertIs(selection.call_args.kwargs["shape_green"], recorded == tip)
                    self.assertIs(selection.call_args.kwargs["b"], None if args.since else brief)
            args.evidence = None
            with self.assertRaises(StopIteration):
                cli._check_affected(project, args)
            self.assertFalse(selection.call_args.kwargs["shape_green"])

    def a_template_in_its_own_folder(self):
        """A by-extension template that changes directory first (as the mod's runner does) and a changed test for it."""
        os.makedirs(os.path.join(self.repo, "plugin", "tests"), exist_ok=True)
        with open(os.path.join(self.repo, "plugin", "tests", "run.py"), "w") as f:
            f.write("# the runner\n")
        os.makedirs(os.path.join(self.repo, "sub"), exist_ok=True)
        with open(os.path.join(self.repo, "sub", "a.test.ts"), "w") as f:
            f.write("// a test\n")
        self.fm("check", "affected", "python3 -m pytest -q {tests}")
        self.fm("check", "affected", "--for", ".ts", "cd sub && true {tests}")

    def test_a_template_that_changes_directory_leaves_the_held_classes_at_the_project_root(self):  # T-4409
        self.a_template_in_its_own_folder()
        cmd, _, _ = cli.affected(self.p, since="HEAD", hold=True)
        self.assertIn("cd sub && true", cmd)
        self.assertIn("PluginFiles", cmd.split("cd sub", 1)[1], "the held classes follow the template")
        r = subprocess.run(cmd, shell=True, cwd=self.repo, capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, "the command after the template ran in sub/: " + r.stderr.strip()[-200:])

    def test_a_template_that_changes_directory_and_comes_last_is_joined_as_before(self):  # T-4409
        self.a_template_in_its_own_folder()
        cmd, _, _ = cli.affected(self.p, since="HEAD")
        # T-10628: this tree has its own runner, so the library sweep follows a change that is not docs-only; with no
        # runner (the project's own tree) nothing follows the template: no subshell
        os.remove(os.path.join(self.repo, "plugin", "tests", "run.py"))
        cmd, _, _ = cli.affected(self.p, since="HEAD")
        self.assertTrue(cmd.endswith("cd sub && true sub/a.test.ts"), cmd)
        self.assertNotIn("(", cmd, "nothing follows it: no subshell")


class MergeTip(AcceptCase):
    def merged_lane(self):
        tid = self.a_lane(1)
        lane = os.path.join(self.tmp, "lane1")
        with open(os.path.join(self.repo, "m.txt"), "w") as f:
            f.write("main moved\n")
        self.git("add", "m.txt")
        self.git("commit", "-qm", "main moved")
        subprocess.run(["git", "-C", lane, "merge", "-q", "--no-ff", "-m", "merge main", "main"], check=True,
                       capture_output=True, env=dict(os.environ, GIT_AUTHOR_DATE=OLD, GIT_COMMITTER_DATE=OLD))
        return tid, lane

    def test_a_merge_commit_tip_is_checked_against_the_whole_branchs_files(self):  # merge_tip
        tid, lane = self.merged_lane()
        self.accept(tid)
        since = self.spawned[0]["since"]
        self.assertTrue(since, "a merge tip names where the branch's own work started")
        self.assertEqual(since, self.brief(tid).meta["base"])
        self.fm("check", "affected", "python3 -m pytest -q {tests}")
        lane_p = c.find_project(lane)
        _, _, whole = cli.affected(lane_p, since=since, hold=True)
        self.assertIn("f1.txt", whole)

    def test_a_plain_tip_names_no_since(self):  # merge_tip
        tid = self.a_lane(1)
        self.accept(tid)
        self.assertIsNone(self.spawned[0]["since"])

    def hook_child(self, cwd, msg):
        os.makedirs(os.path.join(cwd, "plugin", "hooks"), exist_ok=True)
        with open(os.path.join(cwd, "plugin", "hooks", "probe.py"), "w") as f:
            f.write("import subprocess\nout = subprocess.run(['true'])\n")
        subprocess.run(["git", "-C", cwd, "add", "plugin/hooks/probe.py"], check=True, capture_output=True)
        subprocess.run(["git", "-C", cwd, "commit", "-qm", msg], check=True, capture_output=True)

    def test_trunks_own_hook_child_merged_in_never_blocks_the_lane(self):  # T-7292
        tid = self.a_lane(1)
        lane = os.path.join(self.tmp, "lane1")
        self.hook_child(self.repo, "trunk adds a hook child")
        subprocess.run(["git", "-C", lane, "merge", "-q", "--no-ff", "-m", "merge main", "main"], check=True,
                       capture_output=True, env=dict(os.environ, GIT_AUTHOR_DATE=OLD, GIT_COMMITTER_DATE=OLD))
        try:
            self.accept(tid)
        except c.PolicyError as e:
            self.assertNotIn("hook path blocks accept", str(e),
                             "the child came in with trunk's merge: it is trunk's, not this lane's change")

    def no_start_lane_past_main(self):
        """T-7325: the main checkout's branch has moved past `main` with a hook child; a lane forks from it and its task
        keeps no start (captured, then handed a lane: T-7190, T-5851, T-6660)."""
        self.git("checkout", "-qb", "build")
        self.hook_child(self.repo, "trunk adds a hook child")
        tid = self.a_lane(1)
        b = self.brief(tid)
        for k in ("base", "base_tree"):
            b.meta.pop(k, None)
        c.save_brief(self.p, b)
        return tid, os.path.join(self.tmp, "lane1")

    def test_a_lane_with_no_start_is_read_from_where_it_left_trunk(self):  # T-7325
        tid, _ = self.no_start_lane_past_main()
        try:
            self.accept(tid)
        except c.PolicyError as e:
            self.assertNotIn("hook path blocks accept", str(e),
                             "trunk's child was on the branch before the lane forked: it isn't the lane's change")

    def test_a_no_start_lanes_own_hook_child_still_blocks(self):  # T-7325
        tid, lane = self.no_start_lane_past_main()
        with open(os.path.join(lane, "plugin", "hooks", "probe.py"), "a") as f:
            f.write("more = subprocess.run(['true'])\n")
        subprocess.run(["git", "-C", lane, "commit", "-qam", "lane adds a hook child"], check=True, capture_output=True)
        with self.assertRaisesRegex(c.PolicyError, "hook path blocks accept"):
            self.accept(tid)

    def test_the_lanes_own_hook_child_still_blocks_after_a_trunk_merge(self):  # T-7292
        tid, lane = self.merged_lane()
        self.hook_child(lane, "lane adds a hook child")
        with self.assertRaisesRegex(c.PolicyError, "hook path blocks accept"):
            self.accept(tid)

    def test_the_since_rides_the_started_checks_command_line(self):  # merge_tip
        tid, _ = self.merged_lane()
        argv = train._check_argv(self.brief(tid), "abc123")
        self.assertEqual(argv[argv.index("--since") + 1], "abc123")


RED_TS = "2026-07-01T00:00:00Z"  # a red check's own evidence line
GREEN_TS = "2026-07-02T00:00:00Z"  # a later green run in the lane


class Review(AcceptCase):
    """T-4286's review: the check's own evidence line (red too) must not read as a run that lets accept queue, one hold
    rule for accept and the land, one claim before a spawn, and the small ends."""

    def checked(self, tid, n, code, failed=(), ts=None):
        """The lane's check as the real one ends: its evidence line recorded on the task (a red one '✗ exit 1'), its JSON printed."""
        def run(argv, cwd):
            self.record_run(tid, ts or c.now(), result=c.run_result(code, "boom" if code else "ok"))
            return subprocess.run(stub(code, failed), capture_output=True, text=True), False
        with mock.patch.object(train, "_run_check", side_effect=run):
            return self.child(tid, n, ["unused"])

    def red(self, tid, failed=("test_docs.PluginFiles",)):
        self.accept(tid)
        self.checked(tid, 1, 1, failed, ts=RED_TS)

    # -- 1: a red check's evidence line is not a fresh run
    def test_accept_after_a_red_check_that_recorded_its_evidence_is_held_and_not_queued(self):  # hold
        tid = self.a_lane(1)
        self.red(tid)
        self.assertIn("✗ exit 1", "\n".join(self.brief(tid).evidence()), "the real evidence line is on the task")
        out = self.accept(tid)
        self.assertIn("held: check red: test_docs.PluginFiles", out)
        self.assertNotIn("queued first", out)
        self.assertNotIn("land started", out)
        self.assertEqual(self.queued(), [])
        self.land_started.assert_not_called()
        self.assertEqual(len(self.spawned), 1, "no second check either")

    def test_the_land_says_the_same_hold_for_that_lane(self):  # hold
        tid = self.a_lane(1)
        self.red(tid)
        r = self.land(check=False)
        self.assertIn(f"{tid}: held: check red: test_docs.PluginFiles", r.stdout + r.stderr)
        self.assertFalse(os.path.exists(os.path.join(self.repo, "f1.txt")), "left out, not trained")

    def test_a_failing_run_by_hand_is_not_a_fresh_run_either(self):  # hold
        tid = self.a_lane(1)
        self.record_run(tid, FRESH, result="✗ exit 1 · boom")
        out = self.accept(tid)
        self.assertEqual(len(self.spawned), 1, "no passing run at its tip: its own check decides\n" + out)
        self.assertEqual(self.queued(), [])

    # -- 2: a newer green run clears the hold, one rule for both
    def test_a_newer_green_run_that_held_the_classes_clears_the_red_hold_for_accept_and_the_land(self):  # hold
        tid = self.a_lane(1)
        self.red(tid)
        self.record_run(tid, GREEN_TS)
        self.assertIsNone(train._check_hold(self.brief(tid), self.tip(1), self.repo))
        out = self.accept(tid)
        self.assertEqual(self.queued(), [tid], out)
        self.assertEqual(self.meta_of(tid)["check_state"], "green", "the remedy leaves no red behind")
        self.assertEqual(len(self.spawned), 1)
        self.assertNotIn(tid, train.check_notes(c.load_briefs(self.p), self.repo))

    def test_a_newer_green_run_that_did_not_hold_the_classes_clears_nothing(self):  # hold
        tid = self.a_lane(1)
        self.red(tid)
        self.record_run(tid, GREEN_TS, cmd="python3 plugin/tests/run.py test_x")
        self.assertIn("check red", train._check_hold(self.brief(tid), self.tip(1), self.repo))

    def test_an_older_green_run_does_not_clear_a_newer_red_one(self):  # hold
        tid = self.a_lane(1, run=FRESH)
        cli.mutate(self.p, tid, lambda b: b.meta.update(check_state="red", check_tip=self.tip(1), check_failed="test_run.EnvClassified"), "x", {})
        self.record_run(tid, RED_TS, result="✗ exit 1 · boom")
        self.assertIn("test_run.EnvClassified", train._check_hold(self.brief(tid), self.tip(1), self.repo))

    # -- 3: the dead-check message is true
    def test_a_check_that_died_twice_is_started_again_by_accept_and_names_the_hand_way_too(self):  # dead
        # T-4404: a dead second try is restartable like a cut-off one (a reboot or an OOM kill took both), as try 1
        tid = self.a_lane(1)
        self.accept(tid)
        cli.mutate(self.p, tid, lambda b: b.meta.update(check_ticks=1, check_tries="2"), "x", {})
        why = train._check_hold(self.brief(tid), self.tip(1), self.repo)
        self.assertIn("ended without a result twice", why)
        self.assertIn(f"sampo lane accept {tid} starts it again", why)
        self.assertIn(f"sampo check --affected --hold --evidence {tid}", why)
        out = self.accept(tid)
        self.assertEqual(len(self.spawned), 2, out)
        self.assertEqual(self.spawned[1]["tries"], 1)
        self.assertIn("ended without a result twice", out)
        self.assertIn("again as try 1", out)

    def test_a_check_that_died_once_says_accept_starts_it_again_and_does(self):  # dead
        tid = self.a_lane(1)
        self.accept(tid)
        cli.mutate(self.p, tid, lambda b: b.meta.update(check_ticks=1), "x", {})
        self.assertIn(f"sampo lane accept {tid} starts it again", train._check_hold(self.brief(tid), self.tip(1), self.repo))
        self.accept(tid)
        self.assertEqual(len(self.spawned), 2)

    # -- 4: one claim before the spawn
    def test_two_accepts_at_once_start_one_check(self):  # claim
        tid = self.a_lane(1)
        before = self.brief(tid)  # the second accept read the task before the first claimed it
        self.accept(tid)
        args = types.SimpleNamespace(audit=ASKED_ROW, json=False, no_check=False)
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            train.accept(self.p, before, self.repo, args)
        self.assertEqual(len(self.spawned), 1, out.getvalue())
        self.assertIn("check is running", out.getvalue())

    def test_the_claim_is_on_the_task_before_the_check_is_spawned(self):  # claim
        tid = self.a_lane(1)
        seen = []
        def spawn(p, b, main, **kw):
            seen.append(self.meta_of(tid).get("check_state"))
            return self.pid, os.path.join(self.tmp, "check.log")
        with mock.patch.object(train, "_spawn_check", side_effect=spawn):
            self.accept(tid)
        self.assertEqual(seen, ["running"])

    def test_a_check_not_started_gives_the_claim_back(self):  # claim
        tid = self.a_lane(1)
        with mock.patch.object(train, "_spawn_check", return_value=None):
            self.accept(tid)
        self.assertNotIn("check_state", self.meta_of(tid))
        self.accept(tid)
        self.assertEqual(len(self.spawned), 1, "the next accept is not told a check is running")

    # -- 5: one rule for what skips the check
    def test_a_fresh_run_that_held_the_classes_skips_the_check_and_one_that_did_not_cannot_use_no_check(self):  # no_check
        tid = self.lane(1, "f1.txt", when=OLD)
        self.record_run(tid, FRESH, cmd="python3 plugin/tests/run.py test_x")
        with self.assertRaises(c.PolicyError) as e:
            self.accept(tid, no_check=True)
        self.assertIn("Drop --no-check", str(e.exception))  # T-10628

    def test_the_builder_brief_leaves_the_accept_check_to_the_main_thread(self):  # no_check
        # T-4514: the builder no longer runs the wide check (it doubled a 30 to 50 minute run); accept starts it
        with open(os.path.join(c.PLUGIN_ROOT, "agents", "builder.md"), encoding="utf-8") as f:
            text = f.read()
        self.assertIn("Never run `sampo check --affected` or the full `sampo check`", text)
        self.assertIn("sampo lane accept", text)

    # -- 6: the small ends
    def test_a_check_whose_tip_moved_clears_every_check_key(self):  # tip_moved
        tid = self.a_lane(1)
        self.accept(tid)
        cli.mutate(self.p, tid, lambda b: b.meta.update(check_failed="x", check_tries="2"), "x", {})
        got = train._accept_check_child({"project": [self.p.slug, self.p.root, self.p.dir, self.p.lane], "main": self.repo,
                                         "id": tid, "tip": "0" * 40, "tries": 1, "argv": stub(0), "since": None})
        self.assertEqual(got, 0)
        self.assertEqual([k for k in self.meta_of(tid) if k.startswith("check_")], [])

    def test_a_second_accept_of_the_same_review_adds_no_duplicate_audit_row(self):  # audits
        tid = self.a_lane(1)
        self.accept(tid)
        out = self.accept(tid)
        self.assertEqual(open(self.brief(tid).path).read().count("(audit self)"), 1)
        self.assertIn("already on the brief", out)

    def test_the_scrub_drops_the_legacy_test_run_id_too(self):  # scrub
        got = train._scrub_env({"FOREMAN_TEST_RUN_ID": "a", "SAMPO_TEST_RUN_ID": "b", "FM_STALL_CACHE_S": "0", "PATH": "/x"})
        self.assertEqual(got, {"PATH": "/x"})

    def test_stop_check_ends_the_recorded_check_process_and_only_that_one(self):  # rm
        proc = subprocess.Popen([sys.executable, "-c", "import sys; sys.stdin.read()"], stdin=subprocess.PIPE,
                                start_new_session=True)
        self.addCleanup(proc.kill)
        tid = self.a_lane(1)
        cli.mutate(self.p, tid, lambda b: b.meta.update(check_state="running", check_pid=proc.pid,
                                                        check_ticks=train._ticks(proc.pid)), "x", {})
        self.assertTrue(train.stop_check(self.brief(tid)))
        self.assertEqual(proc.wait(timeout=20), -15)
        cli.mutate(self.p, tid, lambda b: b.meta.update(check_ticks=1), "x", {})  # a reused pid is not it
        self.assertFalse(train.stop_check(self.brief(tid)))

    def test_lane_rm_ends_the_check_and_clears_its_record(self):  # rm
        tid = self.a_lane(1)
        self.accept(tid)
        with mock.patch.object(train, "stop_check", return_value=True) as stop:
            from sampo import lanes
            lanes.remove(self.p, self.brief(tid), self.repo, drop={"why": "x"})
        stop.assert_called_once()
        self.assertEqual([k for k in self.meta_of(tid) if k.startswith("check_")], [])

    def test_a_check_with_no_tests_to_run_reports_exit_cut_off_and_failed(self):  # no_tests
        self.fm("check", "affected", "python3 -m pytest -q {tests}")
        with open(os.path.join(self.repo, "notes.txt"), "w") as f:
            f.write("a note\n")
        got = json.loads(self.fm("check", "--affected", "--json", "--since", "HEAD", check=False).stdout)
        self.assertEqual((got["exit"], got["cut_off"], got["failed"]), (0, False, []))


class CheckAffectedDeadline(unittest.TestCase):
    def test_check_affected_tail_ends_with_its_failing_classes_once_even_when_cut_off(self):
        # T-6673: a long hub list must neither bury the names nor turn never-started jobs into failures.
        failed = ["test_red.First", "test_red.Second"]
        output = "".join(f"  failed class: {name}\n" for name in failed) + "diagnostic\n" * 60
        record = dict(classes=4, classes_not_run=1, not_run=["test_wait.Pending"],
                      failed=[{"class": name} for name in failed])
        args = types.SimpleNamespace(timeout=30, evidence=None)

        def selection(p, *, detail, **kwargs):
            for i in range(30):
                detail[f"hub{i}.py"] = dict(tests=["test_red.py"], symbols=["start"])
            return "python3 plugin/tests/run.py test_red test_wait", ["test_red.py", "test_wait.py"], list(detail)

        with tempfile.TemporaryDirectory() as root, tempfile.TemporaryDirectory() as state, \
                mock.patch.object(cli, "affected", selection), \
                mock.patch.object(cli, "_venv_env", return_value=({}, None)), \
                mock.patch.object(cli, "_lane_cli", return_value={}), mock.patch.object(c, "load_briefs", return_value=[]), \
                mock.patch.object(cli, "guard_stored"), mock.patch.object(cli, "_self_docs_affected", return_value=None), \
                mock.patch.object(cli, "_gate_lines", return_value=[]), mock.patch.object(c, "load_scaled", return_value=30), \
                mock.patch.object(c, "run_command", return_value=(124, output)), \
                mock.patch.object(c, "run_record", return_value=record), mock.patch.object(cli, "out") as shown:
            with open(os.path.join(state, "meta.json"), "w", encoding="utf-8") as f:
                json.dump({"ambient": False}, f)
            self.assertEqual(cli._check_affected(c.Project("fixture", root, state), args), 1)
        _, row, text = shown.call_args.args
        self.assertEqual(row["failed"], failed)
        self.assertIn("NOT_STARTED", text)
        self.assertIn("not run: test_wait.Pending", text)
        self.assertLess(text.index("hub hub29.py"), text.index("the full gates still decide"))
        lines = [line.strip() for line in text.splitlines()]
        self.assertEqual([line for line in lines if line in failed], failed)
        self.assertEqual(lines[-3:-1], failed)
        self.assertEqual(lines[-1], "verdict: red: test_red.First, test_red.Second; cut off: 3 of 4 ran")


class CheckAffectedTail(AcceptCase):
    """T-3774, T-4203: check --affected's text ends with the failing classes, after the hub lines, so a red run's names
    are the last lines a builder reads (the output used to end on the footer, with the names above the hubs)."""

    def test_check_affected_tail_ends_with_its_failing_class_names_after_the_hub_lines(self):  # output
        self.fm("check", "affected", "python3 -m unittest {tests}")
        with open(os.path.join(self.repo, "test_red.py"), "w") as f:
            f.write("import unittest\n\n\nclass Red(unittest.TestCase):\n    def test_it(self):\n        self.assertTrue(False)\n")
        r = self.fm("check", "--affected", "--since", "HEAD", check=False)
        lines = r.stdout.rstrip().splitlines()
        self.assertIn("test_red.Red", lines[-1], r.stdout)
        self.assertNotIn("sampo check", lines[-1], "the footer comes before the names")
        # T-4203: the hub lines, the notes and the footer come before the failing names: everything after the footer names one
        footer = max(i for i, line in enumerate(lines) if "the full gates still decide" in line)
        self.assertLess(footer, len(lines) - 1, r.stdout)
        for line in lines[footer + 1:]:
            self.assertIn("test_red", line, r.stdout)


class Result(AcceptCase):
    """T-4418: the check's result is read in the form the real check prints it. From T-4286's landing every accept
    check (10 of 10 on 2026-11-11) ended 'cut off 2x at its deadline' after running its suite twice: sampo check
    --json prints an object over 17 lines and the reader looked for it on one."""

    def shown(self, text):
        return train._result_of(subprocess.CompletedProcess([], 0, text, ""))

    def test_a_result_printed_by_the_real_check_is_read(self):  # result
        self.fm("check", "affected", "python3 -m pytest -q {tests}")
        with open(os.path.join(self.repo, "new.txt"), "w") as f:
            f.write("a change\n")
        r = self.fm("check", "--affected", "--hold", "--json", "--since", "HEAD", check=False)
        self.assertGreater(len(r.stdout.splitlines()), 3, "the real check prints its result over many lines: " + r.stderr[-300:])
        got = self.shown("sampo: running the lane's own plugin at /lane\n" + r.stdout)
        self.assertIsNotNone(got, "the accept check found no result in what the check printed")
        self.assertEqual((got["exit"], got["cut_off"], got["failed"]), (0, False, []))

    def test_the_last_result_is_read_with_other_output_around_it(self):  # result
        first_one = json.dumps({"exit": 1, "failed": ["a.B"], "cut_off": False}, indent=2)
        last = json.dumps({"exit": 0, "failed": [], "cut_off": False, "hubs": {"x.py": {"tests": None}}}, indent=2)
        got = self.shown(f"noise\n{first_one}\n{{'not': json}}\n{last}\na line a hook printed after it\n")
        self.assertEqual(got["exit"], 0)
        self.assertEqual(got["hubs"], {"x.py": {"tests": None}})

    def test_an_object_that_is_not_a_result_and_no_object_at_all_are_no_result(self):  # result
        self.assertIsNone(self.shown("usage: sampo check\nsampo: error: unrecognized arguments: --hold\n"))
        self.assertIsNone(self.shown(json.dumps({"tests": 3}, indent=2) + "\n"), "a test's own JSON is not the check's")
        self.assertIsNone(self.shown(""))

    def test_a_green_result_over_many_lines_queues_the_lane(self):  # result
        tid = self.a_lane(1)
        self.accept(tid)
        self.child(tid, 1, stub(0, text="Ran 3 tests\nOK"))
        self.assertEqual(self.meta_of(tid)["check_state"], "green")
        self.assertEqual(self.queued(), [tid])

    def test_a_red_result_over_many_lines_names_its_classes(self):  # result
        tid = self.a_lane(1)
        self.accept(tid)
        self.child(tid, 1, stub(1, failed=["test_x.Y"]))
        m = self.meta_of(tid)
        self.assertEqual((m["check_state"], m["check_failed"]), ("red", "test_x.Y"))


class NamedTask(AcceptCase):
    """T-4418: the accept check answers for the task it is given. It took its changed files from the lane's active
    task; for a lane whose task was not focused there (T-4416's, accepted while 'planned') the list was empty and
    the check ran the four held classes and nothing of the change."""

    def test_the_check_lists_the_named_task_changes_when_it_is_not_the_lanes_active_task(self):  # named_task
        tid = self.a_lane(1)
        lane = os.path.join(self.tmp, "lane1")

        self.fm("check", "affected", "python3 -m pytest -q {tests}")

        def park(x):
            x.meta["status"] = "planned"
        cli.mutate(self.p, tid, park, "test", {})
        self.assertIsNone(c.active_brief(c.load_briefs(self.p), lane), "the lane has no active task now")
        r = self.fm("check", "--affected", "--hold", "--evidence", tid, "--json", cwd=lane, check=False)
        got = train._result_of(r)
        self.assertIsNotNone(got, r.stdout[-300:] + r.stderr[-300:])
        self.assertIn("f1.txt", got["changed"], "the lane's own commit is what the check answers for")

    def test_a_plain_affected_run_still_follows_the_active_task(self):  # named_task
        self.a_lane(1)
        self.fm("check", "affected", "python3 -m pytest -q {tests}")
        lane = os.path.join(self.tmp, "lane1")
        r = self.fm("check", "--affected", "--json", cwd=lane, check=False)
        self.assertIn("f1.txt", json.loads(r.stdout)["changed"], r.stderr[-300:])


def probe(d, gate=None):
    """A stand-in check (T-4491): it holds the file `busy` in d while it runs, and leaves `overlap` there when another one
    finds it held; with a gate file it waits for that file to exist before it ends. Then a green result."""
    code = "\n".join([
        "import json, os, time",
        f"d, gate = {d!r}, {gate!r}",
        "try:",
        "    os.close(os.open(os.path.join(d, 'busy'), os.O_CREAT | os.O_EXCL))",
        "except FileExistsError:",
        "    open(os.path.join(d, 'overlap'), 'w').close()",
        "else:",
        "    end = time.time() + 30",
        "    while gate and not os.path.exists(gate) and time.time() < end:",
        "        time.sleep(0.05)",
        "    time.sleep(0.2)",
        "    os.remove(os.path.join(d, 'busy'))",
        "print(json.dumps({'exit': 0, 'failed': [], 'cut_off': False, 'tests': [], 'changed': []}))",
    ])
    return [sys.executable, "-c", code]


class Queued(AcceptCase):
    """T-4491: sampo lane accept runs at most SAMPO_LANE_CHECKS checks at a time (default 2). A further check waits as
    'check queued' (its own detached process, no session open) and starts when a running one ends."""

    def setUp(self):
        super().setUp()
        env = mock.patch.dict(os.environ, {"SAMPO_LANE_CHECKS": "1"})
        env.start()
        self.addCleanup(env.stop)

    def hold(self, n=1):
        """n slots taken the way another lane's check process takes one: an flock on its own open file."""
        d = os.path.join(self.p.dir, "check")
        os.makedirs(d, exist_ok=True)
        held = [open(os.path.join(d, f"turn-{i}.lock"), "a") for i in range(n)]
        for f in held:
            fcntl.flock(f, fcntl.LOCK_EX)
        self.addCleanup(lambda: [f.close() for f in held])
        return held

    def start(self, tid, n, argv):
        t = threading.Thread(target=self.child, args=(tid, n, argv), daemon=True)
        t.start()
        return t

    def notes(self):
        return train.check_notes(c.load_briefs(self.p), self.repo)

    def until(self, done, seconds=30):
        end = time.time() + seconds
        while time.time() < end and not done():
            time.sleep(0.05)

    def test_accept_help_names_the_real_lane_check_default(self):  # T-13927
        """T-13927: the help says the default is one per four CPUs (one or two), as train.lane_checks computes it."""
        text = " ".join(self.fm("lane", "accept", "--help").stdout.split())  # argparse wraps the lines
        self.assertNotIn("SAMPO_LANE_CHECKS (default 2)", text)
        self.assertIn("SAMPO_LANE_CHECKS (default one per four", text)

    def test_three_accepts_with_one_slot_are_queued_and_run_one_check_at_a_time(self):  # queued
        tids = [self.a_lane(n, name=f"f{n}.txt") for n in (1, 2, 3)]
        for tid in tids:
            self.accept(tid)
        held = self.hold(1)  # the one slot is another lane's check: all three wait behind it
        threads = [self.start(tid, n, probe(self.tmp)) for n, tid in zip((1, 2, 3), tids)]
        self.until(lambda: all(self.notes().get(t) == "check queued" for t in tids))
        self.assertEqual([self.notes().get(t) for t in tids], ["check queued"] * 3, "sampo lane list says queued")
        held[0].close()
        for t in threads:
            t.join(60)
        self.assertFalse(os.path.exists(os.path.join(self.tmp, "overlap")), "two checks ran at once with one slot")
        self.assertEqual([self.meta_of(t)["check_state"] for t in tids], ["green"] * 3)

    def test_with_two_slots_a_third_check_is_queued_behind_the_two_running(self):  # queued
        os.environ["SAMPO_LANE_CHECKS"] = "2"  # this case needs two slots even on a small CPU allocation
        tids = [self.a_lane(n, name=f"f{n}.txt") for n in (1, 2, 3)]
        for tid in tids:
            self.accept(tid)
        gate = os.path.join(self.tmp, "gate")
        held = self.hold(1)  # one slot is taken elsewhere: the first of ours runs, the other two queue
        threads = [self.start(tid, n, probe(self.tmp, gate)) for n, tid in zip((1, 2, 3), tids)]
        want = ["checking", "check queued", "check queued"]
        self.until(lambda: sorted(self.notes().get(t, "") for t in tids) == sorted(want))
        self.assertEqual(sorted(self.notes().get(t, "") for t in tids), sorted(want))
        open(gate, "w").close()
        held[0].close()
        for t in threads:
            t.join(60)
        self.assertEqual([self.meta_of(t)["check_state"] for t in tids], ["green"] * 3, "the queued ones start when one ends")


class Deadline(AcceptCase):
    """T-4491: a check stopped at its deadline says so in one line (the limit, the classes that ran of how many, the
    rerun with a larger one), and the lane's record keeps that line."""

    def test_a_check_stopped_at_its_deadline_records_the_deadline_line(self):  # deadline
        tid = self.a_lane(1)
        self.accept(tid)
        line = (f"stopped at its deadline (540 s): 315 of 1685 classes ran; rerun with a larger one: "
                f"sampo check --affected --timeout 1200 --hold --evidence {tid}")
        self.child(tid, 1, stub(124, cut_off=True, deadline=line), tries=2)
        self.assertEqual(self.meta_of(tid)["check_state"], "cut_off")
        self.assertIn(line, open(self.brief(tid).path).read())
        self.assertEqual(self.meta_of(tid)["check_cut_timeout"], "1200", "T-4767: the land's hold line sizes its rerun from it")

    def test_the_deadline_line_names_the_limit_the_classes_that_ran_and_the_larger_rerun(self):  # deadline
        line = cli.deadline_line(600, 540, {"classes": 1685, "n_not_run": 1370}, hold=True, evidence="T-1")
        for part in ("stopped at its deadline (540 s)", "315 of 1685 classes ran", "sampo check --affected --timeout 1200",
                     "--hold", "--evidence T-1"):
            self.assertIn(part, line)
        self.assertNotIn("\n", line, "one line")

    def test_a_deadline_with_no_run_record_still_names_the_limit_and_the_rerun(self):  # deadline
        line = cli.deadline_line(600, 540, None)
        self.assertIn("(540 s)", line)
        self.assertIn("--timeout 1200", line)
        self.assertIn("classes ran not recorded", line)

    def test_a_run_ended_from_outside_is_not_called_a_deadline_and_suggests_no_larger_timeout(self):  # deadline
        for code in (143, 130):
            line = cli.deadline_line(600, 540, {"classes": 1685, "n_not_run": 1370}, hold=True, evidence="T-1", code=code)
            self.assertIn(f"ended from outside (exit {code})", line)
            self.assertIn("315 of 1685 classes ran", line)
            self.assertNotIn("deadline", line)
            self.assertNotIn("--timeout", line, "a larger timeout would not have kept it from being killed")
            self.assertNotIn("\n", line)
        self.assertIn("stopped at its deadline", cli.deadline_line(600, 540, None, code=124))

    def test_no_limit_says_so_instead_of_failing(self):  # deadline
        line = cli.deadline_line(0, None, {"classes": 10, "n_not_run": 4}, code=124)
        self.assertIn("no limit", line)
        self.assertIn("6 of 10 classes ran", line)


class QueuedFlag(AcceptCase):
    """T-4491: check_queued is a state of waiting: a check that has its turn never carries it, however it ends."""

    def stale(self, tid):
        cli.mutate(self.p, tid, lambda b: b.meta.update(check_queued="1"), "check", {})

    def test_a_green_check_leaves_no_queued_flag(self):  # queued
        tid = self.a_lane(1)
        self.accept(tid)
        self.stale(tid)
        self.child(tid, 1, stub(0))
        self.assertNotIn("check_queued", self.meta_of(tid))

    def test_a_red_check_leaves_no_queued_flag(self):  # queued
        tid = self.a_lane(1)
        self.accept(tid)
        self.stale(tid)
        self.child(tid, 1, stub(1, ["test_x.X"]))
        self.assertEqual(self.meta_of(tid)["check_state"], "red")
        self.assertNotIn("check_queued", self.meta_of(tid))

    def test_a_restarted_check_claims_without_the_queued_flag(self):  # queued
        tid = self.a_lane(1)
        self.accept(tid)
        self.stale(tid)
        b = cli.need_brief(self.p, tid)
        with mock.patch.object(train, "_spawn_check", return_value=(1234, "/x.log")):
            train._start_check(self.p, b, self.repo, self.tip(1), None, 2)
        self.assertNotIn("check_queued", self.meta_of(tid))

    def test_the_number_of_slots_is_bounded(self):  # queued
        with mock.patch.dict(os.environ, {"SAMPO_LANE_CHECKS": "100000"}):
            self.assertEqual(train.lane_checks(), 64)
        with mock.patch.dict(os.environ, {"SAMPO_LANE_CHECKS": "0"}):
            self.assertEqual(train.lane_checks(), 1)


class T6369AcceptRunsCriteriaAtTip(AcceptCase):
    """T-6369: every accept runs the task's criteria at the exact tip it accepts and refuses on red. A green check at an
    older tip clears nothing (T-6313 was accepted with its criterion red and the land trained it)."""

    def test_a_red_criterion_refuses_accept_though_a_green_check_is_at_an_older_tip(self):  # T-6369
        tid = self.lane(1, "f1.txt", when=OLD, ac="false")
        self.green_at_an_older_tip(tid)
        with self.assertRaises(c.PolicyError) as e:
            self.accept(tid)
        self.assertIn("criterion 1", str(e.exception))
        self.assertIn("`false`", str(e.exception))
        self.assertEqual(self.spawned, [], "no check starts for a refused accept")
        self.assertFalse(list(self.brief(tid).audits()), "nothing recorded when accept refuses")

    def test_a_green_criterion_at_the_tip_lets_accept_go_on(self):  # T-6369
        tid = self.lane(1, "f1.txt", when=OLD, ac="true")
        self.green_at_an_older_tip(tid)
        out = self.accept(tid)
        self.assertEqual(len(self.spawned), 1, out)

    def test_a_criterion_background_child_does_not_hold_accept(self):  # T-6707 review: no capture pipes for a criterion
        held = 6 * busy_factor()  # T-16034: an accept under load takes seconds of its own; only the child's whole sleep says it waited
        tid = self.lane(1, "f1.txt", when=OLD, ac=f"sleep {held:.1f} & true")
        self.green_at_an_older_tip(tid)
        t0 = time.monotonic()
        self.accept(tid)
        self.assertLess(time.monotonic() - t0, held, "accept waited on a background child's pipes")

    def test_a_lane_checked_off_its_branch_tip_is_refused(self):  # T-6707 review: criteria run at HEAD, the record names the tip
        import subprocess
        tid = self.lane(1, "f1.txt", when=OLD, ac="true")
        subprocess.run(["git", "-C", self.brief(tid).meta["lane"], "checkout", "-q", "--detach", "HEAD~1"], check=True,
                       capture_output=True, timeout=60)
        with self.assertRaises(c.PolicyError) as e:
            self.accept(tid)
        self.assertIn("branch tip", str(e.exception))
        self.assertFalse(list(self.brief(tid).audits()), "nothing recorded when accept refuses")

    def test_t6707_review_a_credential_file_in_the_lane_is_never_offered_a_git_clean(self):  # the message names no clean of a .env
        tid = self.lane(1, "f1.txt", when=OLD, ac="true")
        with mock.patch.object(train, "_dirty_lane", return_value="build/.env"), self.assertRaises(c.PolicyError) as e:
            self.accept(tid)
        self.assertNotIn("git clean -fX", str(e.exception))
        self.assertIn("move it out of the lane", str(e.exception))


class AcceptCriteriaEachOwnCap(AcceptCase):
    """T-6633 review: no wall budget is shared by accept's criteria. Each one has its own cap (CRITERION_TIMEOUT): criteria
    that each pass are not refused for their sum, and one past its own cap is red (accept refuses)."""

    def test_criteria_that_each_pass_within_their_cap_are_not_refused_for_their_sum(self):  # T-6633 review
        tid = self.lane(1, "f1.txt", when=OLD, ac="sleep 0.6 && sleep 0.6")
        self.green_at_an_older_tip(tid)
        with mock.patch.object(train, "CRITERION_TIMEOUT", 2):
            self.accept(tid)
        self.assertEqual(len(self.spawned), 1, "a passing criterion set is not refused")

    def test_a_criterion_past_its_own_cap_is_cut_and_refuses_accept(self):  # T-6633 review
        tid = self.lane(1, "f1.txt", when=OLD, ac="sleep 30")
        t0 = time.monotonic()
        with mock.patch.object(train, "CRITERION_TIMEOUT", 1), self.assertRaises(c.PolicyError) as e:
            self.accept(tid)
        self.assertLess(time.monotonic() - t0, 10, "accept waited out the criterion, not its cap")
        self.assertIn("criterion 1", str(e.exception))
        self.assertIn("timed out after 1 s", str(e.exception))
        self.assertFalse(list(self.brief(tid).audits()), "nothing recorded when accept refuses")

    def test_a_criterions_run_gets_the_accepts_cap_as_its_run_deadline(self):  # T-12565
        # run.py's own default deadline is short (a few class timers); a land's slot yield (up to 600 s) spent it, and
        # accept refused T-12175 twice on exit 124. The criterion's run takes accept's cap instead, as a gate's does.
        d = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, d, True)
        out = os.path.join(d, "dl")
        tid = self.lane(1, "f1.txt", when=OLD, ac=f"printenv FM_RUN_DEADLINE > {out}")
        self.green_at_an_older_tip(tid)
        with mock.patch.dict(os.environ, {"FM_RUN_DEADLINE": "5"}):
            self.accept(tid)
        with open(out, encoding="utf-8") as f:
            got = int(f.read().strip())
        self.assertLess(got, train.CRITERION_TIMEOUT, "the run ends, naming its slow class, before accept kills it")
        self.assertGreater(got, train.CRITERION_TIMEOUT // 2, "the accept's cap, not an inherited or a short default")

    def test_a_criterions_run_takes_freed_slots_first_unless_told_not_to(self):  # T-12578
        # an ordinary run yields its slots to a live land for 600 s; a criterion's run is one accept waits on (the land's
        # next train takes the lane), so it takes freed slots first, as T-5589's accept check does. An explicit 0 is kept.
        name = c.SLOT_PRIORITY
        for n, (given, want) in enumerate(((None, "1"), ("0", "0")), 1):
            with self.subTest(given=given):
                d = tempfile.mkdtemp()
                self.addCleanup(shutil.rmtree, d, True)
                out = os.path.join(d, "prio")
                tid = self.lane(n, f"f{n}.txt", when=OLD, ac=f"printenv {name} > {out}")
                self.green_at_an_older_tip(tid)
                env = {k: v for k, v in os.environ.items() if k != name}
                if given is not None:
                    env[name] = given
                with mock.patch.dict(os.environ, env, clear=True):
                    self.accept(tid)
                with open(out, encoding="utf-8") as f:
                    self.assertEqual(want, f.read().strip())


class AdjacentCriteria(unittest.TestCase):
    command = "python3 plugin/tests/run.py test_accept_check.CriterionDeadline"

    def criteria(self, commands, reason="", missing=None):
        brief = types.SimpleNamespace(id="T-1", meta={}, verify_cmds=lambda: list(enumerate(commands, 1)))
        with mock.patch.object(c, "no_such_tests", return_value=missing), \
                mock.patch.object(train, "_criterion_status", return_value=reason) as run:
            red = train._criteria_red(brief, HERE)
        return red, [call.args[0] for call in run.call_args_list]

    def test_one_fresh_selection_per_accept_attempt_with_all_criterion_numbers(self):
        for cmd in (self.command, "python3 plugin/tests/run.py --deadline 90 test_a test_b.B"):
            with self.subTest(cmd=cmd):
                self.assertEqual(self.criteria([cmd] * 3), ([], [cmd]))
                red, calls = self.criteria([cmd] * 3, "exit 1")
                self.assertEqual(calls, [cmd])
                self.assertEqual(red, [(i, cmd, "exit 1") for i in range(1, 4)])
                self.assertEqual(self.criteria([cmd] * 2), ([], [cmd]))
                self.assertEqual(self.criteria([cmd] * 2, missing=["missing"]),
                                 ([(1, cmd, "missing"), (2, cmd, "missing")], []))

    def test_no_sharing_past_a_boundary_or_for_general_shell_commands(self):
        cmd = self.command
        for middle in (None, "typed: note", "true", cmd + " test_x"):
            with self.subTest(middle=middle):
                self.assertEqual(self.criteria([cmd, middle, cmd])[1],
                                 [cmd] + ([] if middle in (None, "typed: note") else [middle]) + [cmd])
        for other in ("true", cmd + " && true", cmd + " -k word", cmd + " > log", "python3 plugin/tests/run.py"):
            with self.subTest(other=other):
                self.assertEqual(self.criteria([other, other])[1], [other, other])


class CriterionDeadline(unittest.TestCase):
    """T-12311: a criterion's child is told its deadline the way run_command tells one: FM_RUN_DEADLINE derived from
    CRITERION_TIMEOUT, so run.py ends its own run past its 100 s default instead of exiting 124 under load. A deadline
    the caller inherited, smaller or larger, is the caller's own run's: the criterion's cap wins (T-12565)."""

    def child_deadline(self, inherited=None):
        b = types.SimpleNamespace(id="T-1", meta={}, verify_cmds=lambda: [(1, "echo ok")])
        env = {k: v for k, v in os.environ.items() if k != "FM_RUN_DEADLINE"}
        if inherited is not None:
            env["FM_RUN_DEADLINE"] = inherited
        with mock.patch.dict(os.environ, env, clear=True), mock.patch.object(train.subprocess, "Popen") as popen:
            popen.return_value.wait.return_value = 0
            self.assertEqual(train._criteria_red(b, HERE), [])
        return popen.call_args.kwargs["env"].get("FM_RUN_DEADLINE")

    def test_a_criterion_child_gets_its_deadline_from_the_criterion_cap(self):
        self.assertEqual(self.child_deadline(), str(c.run_deadline(train.CRITERION_TIMEOUT)))
        self.assertEqual(self.child_deadline(), "1170")

    def test_a_smaller_inherited_deadline_is_the_callers_not_the_criterions(self):  # T-12565: a land's 5 s one went red
        self.assertEqual(self.child_deadline("600"), "1170")
        self.assertEqual(self.child_deadline("5"), "1170")

    def test_a_larger_inherited_deadline_is_capped_at_the_criterion_budget_deadline(self):
        self.assertEqual(self.child_deadline("5000"), "1170")

    def child_slot_priority(self, inherited=None):
        b = types.SimpleNamespace(id="T-1", meta={}, verify_cmds=lambda: [(1, "echo ok")])
        env = {k: v for k, v in os.environ.items() if k != c.SLOT_PRIORITY}
        if inherited is not None:
            env[c.SLOT_PRIORITY] = inherited
        with mock.patch.dict(os.environ, env, clear=True), mock.patch.object(train.subprocess, "Popen") as popen:
            popen.return_value.wait.return_value = 0
            self.assertEqual(train._criteria_red(b, HERE), [])
        return popen.call_args.kwargs["env"].get(c.SLOT_PRIORITY)

    def test_a_criterion_child_gets_run_commands_slot_priority(self):  # T-12311 review: accept's criteria queue ahead
        self.assertEqual(self.child_slot_priority(), "1")

    def test_an_inherited_slot_priority_is_kept_for_the_criterion(self):  # T-12311 review: =0 opts out, as run_command keeps it
        self.assertEqual(self.child_slot_priority("0"), "0")

    def test_a_criterion_run_for_real_sees_the_deadline_and_the_default_would_be_red(self):  # T-12311 review: real bash
        b = types.SimpleNamespace(id="T-1", meta={}, verify_cmds=lambda: [(1, 'test "$FM_RUN_DEADLINE" = 1170')])
        env = {k: v for k, v in os.environ.items() if k != "FM_RUN_DEADLINE"}
        with mock.patch.dict(os.environ, env, clear=True):
            self.assertEqual(train._criteria_red(b, HERE), [], "the child's shell reads 1170")
        with mock.patch.dict(os.environ, {**env, "FM_RUN_DEADLINE": "100"}, clear=True):
            self.assertEqual(train._criteria_red(b, HERE), [], "an inherited 100 s is the caller's: the child still reads 1170")


class CriterionSlots(unittest.TestCase):
    """T-13249: a criterion's run queues for a CPU slot like a gate (SLOT_PRIORITY=1 unless told otherwise), an inherited
    low rank (the post-merge verify's SLOT_LOW=1, set on purpose) stays low, and a criterion red for lack of a slot says
    how long its run.py waited for one: 2026-12-13 batch 9's accept read a slot-starved timeout as a red criterion."""

    def run_criteria(self, output=b"", code=0, timeout=False, env=None):
        """(red, child env) of one criterion whose child writes `output` to its stdout file and ends with `code`, or is
        killed at the cap; a stand-in process, no test suite runs."""
        b = types.SimpleNamespace(id="T-1", meta={}, verify_cmds=lambda: [(1, "echo ok")])
        seen = {}

        def popen(*_a, **k):
            if hasattr(k["stdout"], "write"):  # what run.py leaves in the criterion's output (none when it is DEVNULL)
                k["stdout"].write(output)
            seen.update(k)
            proc = mock.Mock()
            if timeout:
                proc.wait.side_effect = [subprocess.TimeoutExpired("bash", train.CRITERION_TIMEOUT), 0]
            else:
                proc.wait.return_value = code
            return proc

        with mock.patch.dict(os.environ, env or {}, clear=True), \
                mock.patch.object(train.subprocess, "Popen", side_effect=popen), mock.patch.object(c, "kill_group"):
            red = train._criteria_red(b, HERE)
        return red, seen["env"]

    SUMMARY = b"; waited 900 s of 1100 s wall for a slot (82%), 900 s summed over jobs\n"

    def test_criterion_keeps_only_the_last_output_window_without_spooling_to_disk(self):
        # T-13699. The first summary must fall out of the window even with no newlines.
        cmd = ("echo '; waited 100 s of 110 s wall for a slot'; head -c 4194304 /dev/zero; "
               "echo '; waited 12 s of 30 s wall for a slot' >&2; exit 7")
        b = types.SimpleNamespace(id="T-1", meta={}, verify_cmds=lambda: [(1, cmd)])
        with mock.patch.object(train.tempfile, "TemporaryFile", side_effect=AssertionError("unbounded output file")):
            red = train._criteria_red(b, HERE)
        self.assertEqual(len(red), 1)
        self.assertIn("exit 7 (waited 12 s for a CPU slot", red[0][2])

    def test_a_success_exit_cannot_mask_a_zero_test_run_or_a_failure_summary(self):
        for summary in ("Ran 0 tests in 0.0s", "collected 0 items", "FAILED (failures=1)"):
            with self.subTest(summary):
                red, _ = self.run_criteria(output=summary.encode(), code=0)
                self.assertTrue(red)
                self.assertIn("output", red[0][2])
        self.assertFalse(self.run_criteria(output=b"Ran 3 tests in 1s\nOK")[0])
        self.assertFalse(self.run_criteria(output=b"")[0])

    def test_real_criterion_stream_is_checked_even_when_the_process_exits_successfully(self):
        # A wrapper can lose the exit status of its test runner. Exercise the real pipe,
        # including a failure reported on stderr, independently of the mocked writer.
        b = types.SimpleNamespace(id="T-1", meta={}, verify_cmds=lambda: [
            (1, "printf 'Ran 0 tests in 0.0s\\nOK\\n'"),
            (2, "printf 'FAILED (failures=1)\\n' >&2"),
            (3, "printf 'Ran 3 tests in 1s\\nOK\\n'"),
        ])
        red = train._criteria_red(b, HERE)
        self.assertEqual([index for index, _, _ in red], [1, 2])
        self.assertIn("no tests ran", red[0][2])
        self.assertIn("tests failed", red[1][2])

    def test_a_run_cut_short_starts_again_and_a_red_one_does_not(self):
        with tempfile.TemporaryDirectory() as d, mock.patch.object(train, "CUT_REST_S", 0):
            def runs(script):
                log = os.path.join(d, "log")
                open(log, "w").close()
                b = types.SimpleNamespace(id="T-1", meta={}, verify_cmds=lambda: [(1, f"echo x >> {log}; n=$(wc -l < {log}); {script}")])
                red = train._criteria_red(b, HERE)
                with open(log) as f:
                    return len(f.readlines()), [why for _, _, why in red]
            full = "{ echo 'INCOMPLETE (worker or local admission deadline, suite limit 60s)'; exit 124; }"
            self.assertEqual(runs(f'[ "$n" = 2 ] || {full}'), (2, []))  # the machine had room the second time
            self.assertEqual(runs("echo 'INCOMPLETE (stopped at its deadline)'; exit 124"), (1, ["exit 124"]))  # a hang is red
            self.assertEqual(runs("timeout 0.1 sleep 5"), (1, ["exit 124"]))
            n, why = runs(full)
            self.assertEqual(n, train.CUT_TRIES)
            self.assertIn("no test failed: the machine was too busy", why[0])
            self.assertEqual(runs("exit 1"), (1, ["exit 1"]))
            with mock.patch.object(train, "CRITERION_TIMEOUT", 2):  # the time of one full run is spent after the second
                self.assertLess(runs(f"sleep 1.2; {full}")[0], train.CUT_TRIES)

    def test_continuous_output_still_hits_the_deadline(self):
        b = types.SimpleNamespace(id="T-1", meta={}, verify_cmds=lambda: [(1, "while true; do echo noise; done")])
        with mock.patch.object(train, "CRITERION_TIMEOUT", 0.15):
            start = time.monotonic()
            red = train._criteria_red(b, HERE)
        self.assertLess(time.monotonic() - start, 3)
        self.assertIn("timed out", red[0][2])

    def test_an_inherited_low_rank_is_kept_for_the_criterion(self):  # T-13249: the verify's low rank was set on purpose
        _, env = self.run_criteria(env={c.SLOT_LOW: "1"})
        self.assertIsNone(env.get(c.SLOT_PRIORITY), "low stays low: no gate rank added over it")
        self.assertEqual(env.get(c.SLOT_LOW), "1")

    def test_a_criterion_without_a_low_rank_still_gets_the_gate_rank(self):
        _, env = self.run_criteria(env={})
        self.assertEqual(env.get(c.SLOT_PRIORITY), "1")

    def test_a_timeout_that_waited_for_slots_says_so(self):  # T-13249: a slot-starved cap is not a red criterion's cause
        red, _ = self.run_criteria(output=self.SUMMARY, timeout=True, env={})
        self.assertEqual(len(red), 1, "a timeout is still not green")
        self.assertIn("timed out after 1200 s", red[0][2])
        self.assertIn("waited 900 s for a CPU slot", red[0][2])

    def test_an_exit_that_waited_for_slots_says_so(self):
        red, _ = self.run_criteria(output=self.SUMMARY, code=124, env={})
        self.assertEqual(len(red), 1)
        self.assertIn("exit 124", red[0][2])
        self.assertIn("waited 900 s for a CPU slot", red[0][2])

    def test_a_timeout_with_no_slot_wait_reads_as_before(self):
        red, _ = self.run_criteria(output=b"", timeout=True, env={})
        self.assertEqual(red, [(1, "echo ok", "timed out after 1200 s")])


class ChildPath(unittest.TestCase):
    """T-4455: the detached child is started with the trunk's lib on PYTHONPATH so `-m sampo.train` imports; what the
    child then runs (a lane's check, the ship's tests) must not inherit that entry: with it, every Python the tests
    start imported the trunk's sampo, and two classes went red in each lane check that selected them."""

    def test_the_childs_pythonpath_entry_is_dropped_and_the_callers_kept(self):
        lib = os.path.dirname(os.path.dirname(os.path.abspath(train.__file__)))
        for had, want in ((lib + os.pathsep, None), (lib + os.pathsep + "/opt/x", "/opt/x"),
                          ("/opt/x" + os.pathsep + lib, "/opt/x"), ("/opt/x", "/opt/x")):
            with self.subTest(had=had), mock.patch.dict(os.environ, {"PYTHONPATH": had}):
                train._own_path_off()
                self.assertEqual(os.environ.get("PYTHONPATH"), want)

    def test_a_check_the_child_runs_sees_no_pythonpath_of_the_childs(self):
        lib = os.path.dirname(os.path.dirname(os.path.abspath(train.__file__)))
        arg = json.dumps({"probe_pythonpath": True})
        r = subprocess.run([sys.executable, "-m", "sampo.train", arg], capture_output=True, text=True, timeout=60,
                           env=dict(os.environ, PYTHONPATH=lib + os.pathsep))
        self.assertEqual(r.stdout.strip(), "None", r.stderr)


class RerunHint(unittest.TestCase):
    """T-4864: the deadline line's rerun names a timeout larger than the limit that was hit; it doubled the asked
    --timeout, so a 600 s default scaled to 1200 s under load said 'rerun with --timeout 1200' (T-4892 fixed the line
    too: these pin it for a load-scaled limit as well as a sized one)."""

    def test_rerun_hint_is_larger_than_the_scaled_limit_hit(self):  # rerun_hint
        line = cli.deadline_line(600, 1200, {"classes": 1921, "n_not_run": 1817}, hold=True, evidence="T-1")
        self.assertIn("(1200 s)", line)
        self.assertIn("--timeout 2400", line)

    def test_rerun_hint_after_a_sized_limit(self):  # rerun_hint
        line = cli.deadline_line(600, 1437.5, None)
        hint = float(line.split("--timeout ", 1)[1].split()[0])
        self.assertGreater(hint, 1437.5)
        self.assertEqual(hint, int(hint), "a whole number of seconds")

    def test_rerun_hint_still_doubles_an_asked_timeout_over_its_limit(self):  # rerun_hint
        self.assertIn("--timeout 1200", cli.deadline_line(600, 540, None))
        self.assertIn("--timeout 1200", cli.deadline_line(0, None, None))


SRC = "def add(a, b):\n    return a + b\n"


class SizedDeadline(ForemanTestCase):
    """T-4864: sampo check --affected with no --timeout sizes its deadline by T-4892's rule (cli.sized_limit over run.py
    --estimate: the selection's recorded seconds over the CPU slots, never under the fixed 600 s), as the lane's own
    --hold check does; an explicit --timeout wins for a foreground run; no record keeps the fixed 600 s. The layout is
    Sampo's own (plugin/tests/run.py with the suite beside it), as test_close_affected.CloseSized's."""

    def setUp(self):
        super().setUp()
        self.fm("init")
        tests = os.path.join(self.repo, "plugin", "tests")
        os.makedirs(tests)
        shutil.copy(os.path.join(HERE, "run.py"), os.path.join(tests, "run.py"))
        self.times = os.path.join(self.tmp, "times.json")
        self.write("calc.py", SRC)
        self.write("plugin/tests/test_calc.py",
                   "import os, sys, unittest\nsys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname("
                   "os.path.abspath(__file__)))))\nimport calc\n\n\nclass Calc(unittest.TestCase):\n    def test_add(self):\n"
                   "        self.assertEqual(calc.add(1, 2), 3)\n")
        for i in range(4):  # T-10996: a header naming a scope declares it, so the module is no standing rule
            self.write(f"plugin/tests/test_other{i}.py", "# map-links: calc_later.py\nimport unittest\n\n\nclass Other(unittest.TestCase):\n"
                       "    def test_it(self):\n        pass\n")
        self.write(".gitignore", "__pycache__/\n")
        subprocess.run(["git", "-C", self.repo, "add", "-A"], check=True)
        subprocess.run(["git", "-C", self.repo, "commit", "-qm", "suite"], check=True)
        self.fm("check", "affected", "python3 plugin/tests/run.py {names}")
        self.p = c.find_project(self.repo)
        self.tid = self.fm_json("task", "new", "Change add", "--type", "FEATURE", "--tier", "S", "--ac", "works :: true",
                                "--step", "s", "--scope", "calc.py")["id"]
        self.fm("focus", self.tid)
        self.write("calc.py", SRC + "# tidy\n")

    def write(self, rel, text):
        with open(os.path.join(self.repo, rel), "w") as f:
            f.write(text)

    def record(self, calc, others, cpus=1):
        with open(self.times, "w") as f:
            json.dump({"test_calc.Calc": calc, **{f"test_other{i}.Other": others for i in range(4)}}, f)
        self.host = {"FM_TEST_TIMES": self.times, "FOREMAN_HOST": f"load=0,cpus={cpus}", "FOREMAN_SENTINEL": "off",
                     "SAMPO_SLOTS": str(cpus)}

    def check(self, *extra):
        """sampo check --affected --json in this process, the run.py command stubbed green: (exit, result, text, limits)."""
        seen, real = [], c.run_command

        def run(root, cmd, timeout_s, env=None, **kw):
            if "run.py" not in cmd:
                return real(root, cmd, timeout_s, env=env, **kw)
            seen.append(timeout_s)
            return 0, "Ran 1 test\nOK\n"
        out, err, cwd = io.StringIO(), io.StringIO(), os.getcwd()
        os.chdir(self.repo)
        try:
            with mock.patch.dict(os.environ, self.host), mock.patch.object(c, "run_command", side_effect=run), \
                    contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                try:
                    code = cli.main(["check", "--affected", "--json", *extra])
                except SystemExit as e:
                    code = e.code
        finally:
            os.chdir(cwd)
        got = train._result_of(subprocess.CompletedProcess([], 0, out.getvalue(), ""))
        return code, got, out.getvalue() + err.getvalue(), seen

    def test_sized_deadline_from_the_recorded_seconds(self):  # sized_deadline
        self.record(calc=800.0, others=300.0)  # the selection is calc: 800 s on one slot x 1.5 = 1200 s
        code, got, text, seen = self.check()
        self.assertEqual(code, 0, text)
        self.assertEqual(seen, [1200], text)

    def test_sized_deadline_never_below_the_fixed_one(self):  # sized_deadline
        self.record(calc=2.0, others=100.0)  # 2 s of work: the fixed 600 s is more, and a run never stops sooner
        code, got, text, seen = self.check()
        self.assertEqual(seen, [600], text)

    def test_sized_deadline_explicit_timeout_wins(self):  # sized_deadline
        self.record(calc=800.0, others=300.0)
        code, got, text, seen = self.check("--timeout", "700")
        self.assertEqual(seen, [700], text)

    def test_sized_deadline_with_no_record_keeps_the_fixed_one(self):  # sized_deadline
        with open(self.times, "w") as f:
            json.dump({}, f)
        self.host = {"FM_TEST_TIMES": self.times, "FOREMAN_HOST": "load=0,cpus=1", "FOREMAN_SENTINEL": "off",
                     "SAMPO_SLOTS": "1"}
        code, got, text, seen = self.check()
        self.assertEqual((code, seen), (0, [600]), text)

    def test_sized_deadline_is_the_hold_checks_rule_not_a_second_one(self):  # sized_deadline
        self.record(calc=800.0, others=300.0)
        code, got, text, seen = self.check("--hold", "--evidence", self.tid)
        self.assertEqual(seen, [1200], "the lane's own check and a bare run size the same way: cli.sized_limit")


class OwnViewAdversary(AcceptCase):
    """T-5341: accept judges a lane's diff the way the close does, its own commits: trunk's sensitive files that the lane
    merged in are not the lane's to audit, its own sensitive change still is."""

    def merge_trunk_sensitive_file(self, n):
        """Trunk gains install.sh after the lane's base, and the lane merges trunk in."""
        with open(os.path.join(self.repo, "install.sh"), "w") as f:
            f.write("echo install\n")
        self.git("add", "install.sh")
        self.git("commit", "-qm", "trunk: installer")
        trunk = self.git("rev-parse", "HEAD")
        self.git("merge", "-q", "--no-edit", trunk, cwd=os.path.join(self.tmp, f"lane{n}"))

    def test_a_lane_that_merged_trunk_is_not_asked_adversary_for_trunks_sensitive_file(self):
        tid = self.lane(1, "guide.md", when=OLD, tier="M")
        self.merge_trunk_sensitive_file(1)
        rows = [(lens, "read the diff", "fine") for lens in ("intent", "edge")]
        gaps = train._accept_gaps(self.brief(tid), os.path.join(self.tmp, "lane1"), self.repo, rows)
        self.assertEqual(gaps, [], gaps)

    def test_a_lane_that_merged_trunk_still_asked_for_its_own_sensitive_change(self):
        tid = self.lane(1, "auth.py", when=OLD, tier="M")
        self.merge_trunk_sensitive_file(1)
        rows = [(lens, "read the diff", "fine") for lens in ("intent", "edge")]
        gaps = train._accept_gaps(self.brief(tid), os.path.join(self.tmp, "lane1"), self.repo, rows)
        self.assertTrue(any(g.startswith("audit missing: adversary (security-sensitive: auth.py)") for g in gaps), gaps)


class RefusedAcceptAsksAdversaryOnce(AcceptCase):
    """T-5362 (2), T-4502: a worktree lane whose diff is security-sensitive, accepted without an adversary lens, is
    refused by _accept_gaps with the adversary line once: not also as the tier group's line."""

    def test_a_worktree_accept_of_a_sensitive_diff_without_adversary_is_refused_with_one_adversary_line(self):
        tid = self.lane(1, "auth.py", when=OLD, tier="M")
        rows = [(lens, "read the diff", "fine") for lens in ("intent", "edge")]
        gaps = train._accept_gaps(self.brief(tid), os.path.join(self.tmp, "lane1"), self.repo, rows)
        adv = [g for g in gaps if "adversary" in g]
        self.assertEqual(len(adv), 1, gaps)
        self.assertTrue(adv[0].startswith("audit missing: adversary (security-sensitive: auth.py)"), gaps)


class CriterionWaitsForRunningCheck(unittest.TestCase):
    """T-12601: a criterion whose command is sampo check --affected, run by accept on a lane whose own check holds the
    affected claim of the same tree, waits for that check (bounded by the criterion's deadline) instead of exiting 2 as
    red. The claim is waited on only when the criterion asks for it (FOREMAN_CHECK_WAIT, which _criteria_red sets); a
    plain second check is still refused at once with the holder's pid."""

    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.root = os.path.join(self.tmp, "lane")
        os.makedirs(self.root)
        self.p = c.Project("proj", self.root, os.path.join(self.tmp, "state"))
        os.makedirs(self.p.dir)

    def hold(self, seconds):
        """Another check of the same tree holds its affected claim for `seconds`, then lets it go."""
        held = threading.Event()

        def run():
            with c.check_claim(self.p, "affected", log=None):
                held.set()
                time.sleep(seconds)
        t = threading.Thread(target=run)
        t.start()
        self.addCleanup(t.join)
        self.assertTrue(held.wait(10))

    def test_a_check_asked_to_wait_gets_the_claim_once_the_running_check_is_over(self):
        self.hold(1.0)
        start = time.monotonic()
        with mock.patch.dict(os.environ, {"FOREMAN_CHECK_WAIT": "20"}):
            with c.check_claim(self.p, "affected", log=None):
                waited = time.monotonic() - start
        self.assertGreater(waited, 0.5)
        self.assertLess(waited, 10)

    def test_the_wait_gives_up_at_its_deadline_and_refuses_with_the_holder(self):
        self.hold(4.0)
        start = time.monotonic()
        with mock.patch.dict(os.environ, {"FOREMAN_CHECK_WAIT": "0.5"}):
            with self.assertRaises(c.PolicyError) as got:
                with c.check_claim(self.p, "affected", log=None):
                    self.fail("the claim was taken while another check held it")
        self.assertLess(time.monotonic() - start, 3.0)
        self.assertIn("already running", str(got.exception))

    def test_without_the_ask_a_second_check_is_refused_at_once(self):
        self.hold(4.0)
        start = time.monotonic()
        with mock.patch.dict(os.environ, {}):
            os.environ.pop("FOREMAN_CHECK_WAIT", None)
            with self.assertRaises(c.PolicyError):
                with c.check_claim(self.p, "affected", log=None):
                    self.fail("the claim was taken while another check held it")
        self.assertLess(time.monotonic() - start, 2.0)

    def test_a_criterion_runs_with_the_wait_asked_for(self):
        # the criterion exits 0 only when the environment carries the wait, as its sampo check needs it
        code = "import os,sys; sys.exit(0 if float(os.environ.get('FOREMAN_CHECK_WAIT') or 0) > 0 else 3)"
        b = types.SimpleNamespace(id="T-1", meta={}, verify_cmds=lambda: [(1, f'"{sys.executable}" -c "{code}"')])
        with mock.patch.object(c, "normalize_verify", side_effect=lambda path, cmd: (path, cmd, None)):
            self.assertEqual(train._criteria_red(b, self.root), [])


class CheckLockRetry(AcceptCase):
    """T-5430: a lane check's own state writes wait out a busy project lock (a train's accept or a land holds it for
    minutes) rather than ending the check: the check that already ran still ends green and queues its lane; a lock busy
    past every window ends the check with one line on stderr and the record as it was, never a traceback out of it."""

    def child_args(self, tid, argv):
        return {"accept": {"project": [self.p.slug, self.p.root, self.p.dir, self.p.lane], "main": self.repo,
                           "id": tid, "tip": self.tip(1), "tries": 1, "argv": argv, "since": None}}

    def busy(self, n):
        """cli.mutate raises LockTimeout for its first n check writes (the lock busy), then goes on as it does."""
        real, seen = cli.mutate, []

        def flaky(p, tid, fn, event, data=None, wait=None):
            if event == "check":
                seen.append(tid)
                if len(seen) <= n:
                    raise c.LockTimeout("project lock busy (holder: fm lane land)")
            return real(p, tid, fn, event, data, wait)
        return mock.patch.object(cli, "mutate", side_effect=flaky), seen

    def test_a_green_check_whose_writes_hit_a_busy_lock_still_ends_green_and_queued(self):  # T-5430
        tid = self.a_lane(1, run=STALE)
        self.accept(tid)
        patch, seen = self.busy(2)
        err = io.StringIO()
        with patch, contextlib.redirect_stderr(err), mock.patch.object(train, "_own_path_off"):
            self.assertEqual(train._main(json.dumps(self.child_args(tid, stub(0)))), 0)
        self.assertGreaterEqual(len(seen), 3, "the busy write was tried again after each busy window")
        self.assertEqual(self.meta_of(tid)["check_state"], "green")
        self.assertEqual(self.queued(), [tid])
        self.assertIn("project lock is busy", err.getvalue())

    def test_a_lock_busy_past_every_window_ends_the_check_with_a_line_and_the_record_intact(self):  # T-5430
        tid = self.a_lane(1, run=STALE)
        self.accept(tid)
        before = self.meta_of(tid)["check_state"]
        patch, _ = self.busy(10 ** 6)
        err = io.StringIO()
        with patch, mock.patch.object(train, "CHECK_LOCK_TRIES", 3), contextlib.redirect_stderr(err), \
                mock.patch.object(train, "_own_path_off"):
            rc = train._main(json.dumps(self.child_args(tid, stub(0))))  # no traceback out of the child
        self.assertEqual(rc, 1)
        self.assertIn("stayed busy for 3 window", err.getvalue())
        self.assertEqual(self.meta_of(tid)["check_state"], before, "the record is as the last write left it")
        self.assertEqual(self.queued(), [], "a check that could not record its green queues nothing")


class CheckLockWait(AcceptCase):
    """T-5430: the accept check child waits up to CHECK_LOCK_WAIT_S on the project lock for each of its writes, and
    puts core.LOCK_WAIT back when it ends, however it ends."""

    def test_the_accept_child_raises_the_lock_wait_while_it_runs_and_restores_it_after(self):  # T-5430
        seen = []
        saved = c.LOCK_WAIT
        with mock.patch.object(train, "_accept_check_child", side_effect=lambda a: seen.append(c.LOCK_WAIT) or 0), \
                mock.patch.object(train, "_own_path_off"):
            self.assertEqual(train._main(json.dumps({"accept": {"id": "x"}})), 0)
        self.assertGreaterEqual(seen[0], train.CHECK_LOCK_WAIT_S)
        self.assertGreaterEqual(seen[0], 300)
        self.assertEqual(c.LOCK_WAIT, saved)

    def test_the_lock_wait_is_put_back_when_the_child_raises(self):  # T-5430
        saved = c.LOCK_WAIT

        def boom(a):
            raise RuntimeError("boom")
        with mock.patch.object(train, "_accept_check_child", side_effect=boom), mock.patch.object(train, "_own_path_off"):
            with self.assertRaises(RuntimeError):
                train._main(json.dumps({"accept": {"id": "x"}}))
        self.assertEqual(c.LOCK_WAIT, saved)


class CriteriaEnvCarriesTheLaneCargoFolder(unittest.TestCase):  # T-7062: accept's criteria get the lane's cargo env, as its gate
    def test_criteria_red_passes_the_lane_cargo_env_to_each_criterion(self):
        from unittest import mock
        b = mock.Mock(id="T-1")
        b.verify_cmds.return_value = [(1, "true")]
        seen = {}

        def status(cmd, cwd, env):
            seen.update(env)
            return None
        with mock.patch.object(train.c, "cargo_lane_env", return_value={"CARGO_TARGET_DIR": "/lane/target"}) as cle, \
                mock.patch.object(train.c, "no_such_tests", return_value=None), \
                mock.patch.object(train.c, "normalize_verify", side_effect=lambda path, cmd: (path, cmd, None)), \
                mock.patch.object(train, "_criterion_status", side_effect=status):
            self.assertEqual(train._criteria_red(b, "/nonexistent-lane", "proj"), [])
        self.assertEqual(seen.get("CARGO_TARGET_DIR"), "/lane/target")
        self.assertEqual(cle.call_args[0][2], "proj")

    def test_the_lane_lock_covers_every_editing_agent_not_only_the_builder(self):  # T-7062: a fixer's worktree is locked too
        from unittest import mock
        from sampo import hooks
        with mock.patch.object(hooks.c, "find_project", return_value=None) as find:
            hooks._lock_builder_lane({"agent_type": hooks.c.ns_names("fixer")[0], "agent_id": "a1"})
            self.assertEqual(find.call_count, 1)
            hooks._lock_builder_lane({"agent_type": "general-purpose", "agent_id": "a2"})
            self.assertEqual(find.call_count, 1, "a non-editing agent is not locked")


class CloseShotTargets(AcceptCase):
    """T-14042 (T-13026, T-13094, T-12385): a merged UI task's close shoots the trunk page that shows its changed file (a
    stylesheet or script no page is mapped to), or the URL a start command serves (meta visual_map), light and dark, once."""

    def trunk_page(self, name, text):
        """A page committed on trunk before the lane is made, so the lane's own tree holds it too."""
        with open(os.path.join(self.repo, name), "w") as f:
            f.write(text)
        self.git("add", name)
        self.git("commit", "-qm", f"trunk {name}")

    def ui_lane(self, name="style.css"):
        tid = self.lane(1, name, text="body { color: red }\n")
        return self.p, c.find_brief(self.p, tid)

    def test_a_stylesheet_is_shot_through_the_trunk_page_that_names_it_once(self):  # T-13026
        self.trunk_page("index.html", '<link rel="stylesheet" href="style.css">\n')
        p, b = self.ui_lane()
        shot = mock.Mock(return_value=True)
        self.assertEqual(concerns.visual_proof(p, b, shoot=shot), ["index.html"])
        shot.assert_called_once()
        self.assertTrue(shot.call_args.args[0].endswith("index.html"), shot.call_args)
        self.assertIn("sampo shot index.html --scheme both", " ".join(c.find_brief(p, b.id).evidence()))

    def test_a_stylesheet_no_trunk_page_names_is_not_shot(self):  # T-13026: the refusal stands
        self.trunk_page("about.html", "<p>nothing here</p>\n")
        p, b = self.ui_lane()
        shot = mock.Mock(return_value=True)
        self.assertEqual(concerns.visual_proof(p, b, shoot=shot), [])
        shot.assert_not_called()

    def test_a_file_reached_only_through_a_start_command_is_shot_at_its_url_light_and_dark(self):  # T-13094
        self.trunk_page("about.html", "<p>nothing here</p>\n")  # no page names style.css: a page list cannot show it
        p, b = self.ui_lane()
        url = "http://127.0.0.1:8765/showcase"
        meta = c.read_meta(p)
        meta["visual_map"] = {"*.css": url}
        c.write_meta(p, meta)
        shot, said = mock.Mock(return_value=True), []
        self.assertEqual(concerns.visual_proof(p, b, shoot=shot, failed=said), [], "the server there may be the main checkout's")
        shot.assert_not_called()
        self.assertIn(f"sampo shot {url} --scheme both", said[0])
        self.merge_lane(b)  # a close from the main checkout, whose server it is: main serves the change only once merged
        self.assertEqual(concerns.visual_proof(p, b, shoot=shot), [url])
        self.assertEqual(shot.call_args.args[0], url)
        self.assertIn(f"sampo shot {url} --scheme both", " ".join(c.find_brief(p, b.id).evidence()))

    def test_a_start_command_url_is_not_shot_when_no_main_checkout_is_found(self):  # T-14042: None means lane, not main
        self.trunk_page("about.html", "<p>nothing here</p>\n")
        p, b = self.ui_lane()
        url = "http://127.0.0.1:8765/showcase"
        meta = c.read_meta(p)
        meta["visual_map"] = {"*.css": url}
        c.write_meta(p, meta)
        shot, said = mock.Mock(return_value=True), []
        linked = c.Project(p.slug, b.meta["lane"], p.dir)  # its .git is a file: None from main_worktree is no main checkout
        with mock.patch.object(c, "main_worktree", return_value=None):
            self.assertEqual(concerns.visual_proof(linked, b, shoot=shot, failed=said), [], "no main found: fail closed as a lane")
        shot.assert_not_called()
        self.assertIn(f"sampo shot {url} --scheme both", said[0])

    def start_command_lane(self):
        """A lane whose stylesheet no trunk page names, with a start command's URL mapped to it."""
        self.trunk_page("about.html", "<p>nothing here</p>\n")
        p, b = self.ui_lane()
        url = "http://127.0.0.1:8765/showcase"
        meta = c.read_meta(p)
        meta["visual_map"] = {"*.css": url}
        c.write_meta(p, meta)
        return p, b, url

    def test_a_lane_whose_git_file_is_gone_is_no_main_checkout_when_closed_from_main(self):  # T-14042 MEDIUM: no lane .git, no main
        p, b, url = self.start_command_lane()
        os.remove(os.path.join(b.meta["lane"], ".git"))  # task_root falls back to the main checkout: the lane must still count
        shot, said = mock.Mock(return_value=True), []
        self.assertEqual(concerns.visual_proof(p, b, shoot=shot, failed=said), [], "the main checkout's server is no proof")
        shot.assert_not_called()
        self.assertIn(f"sampo shot {url} --scheme both", said[0])

    def merge_lane(self, b):
        subprocess.run(["git", "-C", self.repo, "merge", "-q", "--no-ff", "-m", "land", b.meta["lane_branch"]],
                       check=True, capture_output=True, timeout=60)

    def test_an_unmerged_lane_with_no_git_file_is_not_proved_by_mains_old_page(self):  # T-14042 review: main's page lacks the change
        self.trunk_page("index.html", '<link rel="stylesheet" href="style.css">\n')
        p, b = self.ui_lane()
        os.remove(os.path.join(b.meta["lane"], ".git"))
        shot, said = mock.Mock(return_value=True), []
        self.assertEqual(concerns.visual_proof(p, b, shoot=shot, failed=said), [], "main's page does not hold the change")
        shot.assert_not_called()
        self.assertIn("is not merged into", said[0])
        self.assertNotIn("sampo shot index.html", " ".join(c.find_brief(p, b.id).evidence()))

    def test_an_unmerged_lane_whose_folder_is_gone_is_not_shot_at_the_start_commands_url(self):  # T-14042 review
        p, b, url = self.start_command_lane()
        shutil.rmtree(os.path.join(self.tmp, "lane1"))  # this test's own lane folder; its branch stays, out of main
        shot, said = mock.Mock(return_value=True), []
        self.assertEqual(concerns.visual_proof(p, b, shoot=shot, failed=said), [], "the main checkout's server is no proof")
        shot.assert_not_called()
        self.assertIn(f"sampo shot {url} --scheme both", said[0])

    def test_a_project_in_a_subfolder_of_a_checkout_is_shot_at_its_start_commands_url(self):  # T-14042 review: it is no lane
        sub = os.path.join(self.repo, "web")
        os.makedirs(sub)
        with open(os.path.join(sub, "style.css"), "w") as f:
            f.write("body { color: red }\n")
        tid = json.loads(self.fm("task", "new", "Colour", "--type", "FEATURE", "--tier", "S", "--ac", "ok :: true",
                                 "--step", "s", "--scope", "style.css", "--json").stdout)["id"]
        url = "http://127.0.0.1:8765/showcase"
        meta = c.read_meta(self.p)
        meta["visual_map"] = {"*.css": url}
        c.write_meta(self.p, meta)
        p, shot, said = c.Project(self.p.slug, sub, self.p.dir), mock.Mock(return_value=True), []
        self.assertEqual(concerns.visual_proof(p, c.find_brief(p, tid), shoot=shot, failed=said), [url], said)

    def test_a_merged_lane_that_was_removed_is_still_shot_from_main(self):  # T-14042: a merged task's close is as before
        self.trunk_page("index.html", '<link rel="stylesheet" href="style.css">\n')
        p, b = self.ui_lane()
        b.meta["scope"] = ["style.css"]  # with the branch gone too, the task's scope is what names the file
        c.save_brief(p, b)
        self.merge_lane(b)
        self.git("worktree", "remove", "--force", os.path.join(self.tmp, "lane1"))
        self.git("branch", "-d", b.meta["lane_branch"])
        shot = mock.Mock(return_value=True)
        self.assertEqual(concerns.visual_proof(p, b, shoot=shot), ["index.html"])

    def test_a_lane_whose_git_file_is_a_folder_is_a_lane_closed_inside_it(self):  # T-14042 LOW: a .git folder is no main checkout
        p, b, url = self.start_command_lane()
        lane = os.path.realpath(b.meta["lane"])
        os.remove(os.path.join(lane, ".git"))
        os.mkdir(os.path.join(lane, ".git"))
        lane_p = c.Project(p.slug, lane, p.dir)  # the closer runs inside the lane: its root is the lane
        shot, said = mock.Mock(return_value=True), []
        self.assertEqual(concerns.visual_proof(lane_p, b, shoot=shot, failed=said), [], "the lane's .git folder is no main")
        shot.assert_not_called()
        self.assertIn(f"sampo shot {url} --scheme both", said[0])

    def test_in_lane_tells_a_main_checkout_and_a_submodule_from_a_lane(self):  # T-14042 LOW: a submodule is no lane
        brief = types.SimpleNamespace(meta={})  # no lane recorded: the checkout's own git layout decides
        self.assertFalse(concerns._in_lane(self.p, brief, os.path.realpath(self.p.root)), "the main checkout")
        sub = os.path.join(self.repo, "sub")
        os.makedirs(sub)
        gitdir = os.path.join(self.repo, ".git", "modules", "sub")  # a submodule: .git is a file, its git dir is the common dir
        os.makedirs(os.path.dirname(gitdir))  # git makes the git dir, not its missing parents
        subprocess.run(["git", "init", "-q", "--separate-git-dir", gitdir, sub], check=True)
        self.assertFalse(concerns._in_lane(self.p, brief, os.path.realpath(sub)), "a submodule's own repo is no lane")
        lane = self.lane(1, "style.css", text="body { color: red }\n")  # a linked worktree: git dir apart from the common dir
        self.assertTrue(concerns._in_lane(self.p, brief, os.path.realpath(c.find_brief(self.p, lane).meta["lane"])))

    def test_a_start_command_target_that_is_no_web_address_is_not_shot(self):  # T-13094: a file or script is no page
        self.trunk_page("about.html", "<p>nothing here</p>\n")
        p, b = self.ui_lane()
        meta = c.read_meta(p)
        meta["visual_map"] = {"*.css": "file:///etc/passwd"}
        c.write_meta(p, meta)
        shot = mock.Mock(return_value=True)
        self.assertEqual(concerns.visual_proof(p, b, shoot=shot), [])
        shot.assert_not_called()

    def test_a_page_that_only_names_a_component_does_not_show_it(self):  # T-13026: a page links styles and scripts only
        self.trunk_page("index.html", "<p>the panel lives in panel.tsx</p>\n")
        p, b = self.ui_lane("panel.tsx")
        shot = mock.Mock(return_value=True)
        self.assertEqual(concerns.visual_proof(p, b, shoot=shot), [])
        shot.assert_not_called()

    def test_a_start_command_url_that_holds_a_password_is_not_shot(self):  # it would be written into the brief
        self.trunk_page("about.html", "<p>nothing here</p>\n")
        p, b = self.ui_lane()
        meta = c.read_meta(p)
        meta["visual_map"] = {"*.css": "http://" + "user:pw" + "@127.0.0.1:8765/"}
        c.write_meta(p, meta)
        shot = mock.Mock(return_value=True)
        self.assertEqual(concerns.visual_proof(p, b, shoot=shot), [])
        shot.assert_not_called()

    def test_a_stylesheet_closes_on_the_trunk_page_shot_with_no_gap_left(self):  # T-13026: the real close path (safe_gaps)
        self.trunk_page("index.html", '<link rel="stylesheet" href="style.css">\n')
        p, b = self.ui_lane()
        shot = mock.Mock(return_value=True)
        with mock.patch.object(concerns, "_shot_both", shot):
            self.assertEqual(concerns.safe_gaps(p, b, strict=True, auto_shot=True), [])
        shot.assert_called_once()

    def test_a_stylesheet_no_page_names_is_still_refused_on_the_close_path(self):  # T-13026: no shot, the gap names the file
        self.trunk_page("about.html", "<p>nothing here</p>\n")
        p, b = self.ui_lane()
        shot = mock.Mock(return_value=True)
        with mock.patch.object(concerns, "_shot_both", shot):
            gaps = concerns.safe_gaps(p, b, strict=True, auto_shot=True)
        self.assertIn("style.css", " ".join(gaps))
        shot.assert_not_called()

    def test_a_second_close_of_the_same_stylesheet_shoots_nothing_more(self):  # T-12354: the first close's run is the surface run
        self.trunk_page("index.html", '<link rel="stylesheet" href="style.css">\n')
        p, b = self.ui_lane()
        shot = mock.Mock(return_value=True)
        with mock.patch.object(concerns, "_shot_both", shot):
            self.assertEqual(concerns.safe_gaps(p, b, strict=True, auto_shot=True), [])
            self.assertEqual(concerns.safe_gaps(p, c.find_brief(p, b.id), strict=True, auto_shot=True), [])
        shot.assert_called_once()

    def test_a_close_of_a_non_ui_change_takes_no_shot_though_a_page_links_a_stylesheet(self):  # T-13842: no UI file, no look owed
        self.trunk_page("index.html", '<link rel="stylesheet" href="style.css">\n')
        tid = self.lane(1, "notes.txt", text="a note\n")
        p, b = self.p, c.find_brief(self.p, tid)
        shot = mock.Mock(return_value=True)
        with mock.patch.object(concerns, "_shot_both", shot):
            self.assertEqual(concerns.visual_proof(p, b, shoot=shot), [])
            self.assertEqual(concerns.safe_gaps(p, b, strict=True, auto_shot=True), [])
        shot.assert_not_called()

    def test_a_close_another_gate_refuses_shoots_nothing(self):  # T-12385: the shot waits for the gap list to be empty
        tid = self.lane(1, "index.html", text="<p>changed</p>\n")
        lane = c.find_brief(self.p, tid).meta["lane"]
        out = io.StringIO()
        with mock.patch.object(cli, "_check_file_gaps", return_value=["check file refused: the owner's check changed"]), \
                mock.patch.object(concerns, "_shot_both", return_value=True) as shot, \
                contextlib.chdir(lane), contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            try:  # the close is refused: the refusal, not a return code, is what this test reads
                cli.main(["task", "finish", tid, "--run", "true", "--audit", "self: the lane's own change",
                          "--changelog", "Stylesheet change"])
            except (SystemExit, c.PolicyError, cli.UsageError):
                pass
        self.assertIn("check file refused", out.getvalue())
        shot.assert_not_called()

    def test_owed_field_drafts_are_cached_per_lane_tip(self):  # T-12385: a second accept at the same tip drafts nothing
        tid = self.lane(1, "f1.txt")
        p = self.p
        calls = []

        class Drafter:
            def __init__(self, *args, **kwargs):
                pass

            def __call__(self, kind):
                calls.append(kind)
                return f"drafted {kind}"
        with mock.patch.object(train, "_Drafter", Drafter):
            self.assertEqual(cli._close_drafter(p, self.brief(tid))("lesson"), "drafted lesson")
            self.assertEqual(cli._close_drafter(p, self.brief(tid))("lesson"), "drafted lesson")
            self.assertEqual(calls, ["lesson"], "the same lane tip reads the first draft")
            lane = self.brief(tid).meta["lane"]
            with open(os.path.join(lane, "f2.txt"), "w") as f:
                f.write("more\n")
            self.git("add", "f2.txt", cwd=lane)
            self.git("commit", "-qm", "more", cwd=lane)
            self.assertEqual(cli._close_drafter(p, self.brief(tid))("lesson"), "drafted lesson")
        self.assertEqual(calls, ["lesson", "lesson"], "a new tip is drafted again")

    def test_a_kept_draft_names_no_home_folder(self):  # T-15873: a model's reading of the lane is kept redacted
        tid = self.lane(1, "f1.txt")
        with mock.patch.object(train, "_Drafter", lambda *a, **k: lambda kind: "read /home/someone/notes first"):
            cli._close_drafter(self.p, self.brief(tid))("lesson")
        with open(os.path.join(self.p.dir, "drafts", f"{tid}.json"), encoding="utf-8") as f:
            self.assertEqual(json.load(f)["drafts"], {"lesson": "read ~/notes first"})

    def test_a_draft_that_cannot_be_kept_is_still_given(self):  # T-14042: the store is only a cache
        tid = self.lane(1, "f1.txt")
        with open(os.path.join(self.p.dir, "drafts"), "w") as f:  # a file where the folder belongs
            f.write("in the way\n")
        with mock.patch.object(train, "_Drafter", lambda *a, **k: lambda kind: f"drafted {kind}"):
            self.assertEqual(cli._close_drafter(self.p, self.brief(tid))("lesson"), "drafted lesson")

    def test_a_target_no_url_reader_can_split_is_no_web_address(self):  # T-14042: it ended the close with a ValueError
        self.assertFalse(concerns._web_address("http://[::1"))
        self.assertTrue(concerns._web_address("http://[::1]:8765/"))
        for unquoted in ("http://127.0.0.1:8765/p?a=1&b=2", "http://127.0.0.1:8765/;id", "http://127.0.0.1:8765/a b",
                         "http://127.0.0.1:8765/$(id)"):  # recorded as a command the gate reads back, so a shell reads one word
            self.assertFalse(concerns._web_address(unquoted), unquoted)


if __name__ == "__main__":  # T-4491: last, so every class above is defined when it runs
    unittest.main()
