"""T-6396: a security-guidance commit-review finding is filed as a SECURITY capture on the task its commit names, once per
file and finding, and a finding nobody's recent commit touched is not filed."""
import json
import os
import subprocess
import tempfile
import time
import unittest
from unittest import mock

from helpers import SampoTestCase

from sampo import core as c
from sampo import secfind


class RecentCommits(unittest.TestCase):
    def setUp(self):
        root = self.enterContext(tempfile.TemporaryDirectory())
        self.p = c.Project("fixture", root, os.path.join(root, "state"))
        self.git("init", "-b", "trunk")

    def git(self, *args):
        out = subprocess.check_output(["git", "-C", self.p.root, "-c", "user.name=t", "-c", "user.email=t@t", *args])
        return out.decode() if "-z" in args else out.decode().rstrip("\n")

    def commit(self, name, subject, body=""):
        with open(os.path.join(self.p.root, name), "a") as f:
            f.write("line\n")
        self.git("add", "--", name)
        self.git("commit", "-qm", subject, "-m", body)
        return self.git("rev-parse", "HEAD")

    def test_one_read_keeps_the_latest_task_and_literal_names_across_empty_and_merge_commits(self):
        self.commit("root", "root T-1")
        odd = "\nodd\t\x01name"
        older = self.commit(odd, "two", "T-2 in body")
        self.commit("changed", "old T-3")
        self.git("switch", "-qc", "side")
        side = self.commit("side", "side T-4")
        self.git("switch", "-q", "trunk")
        newer = self.commit("changed", "latest T-5", "T-6 later")
        self.git("merge", "--no-ff", "-qm", "merge T-7", "side")
        self.git("commit", "--allow-empty", "-qm", "empty")
        self.git("mv", "side", "moved")
        self.git("commit", "-qm", "move T-8")
        last = self.git("rev-parse", "HEAD")
        files = [odd, "root", "changed", "missing", "moved", "side"]
        expected = {}
        for sha in self.git("log", "-10", "--format=%H").splitlines():
            names = self.git("diff-tree", "--no-commit-id", "--name-only", "-r", "-z", sha)
            for name in names.split("\0"):
                if name in files:
                    expected.setdefault(name, sha)
        with mock.patch.object(c, "_git", wraps=c._git) as read:
            got = secfind._latest_commit_for(self.p, files)
        self.assertEqual({name: row[0] for name, row in got.items()}, expected)
        self.assertEqual(got[odd], (older, "two", "T-2"))
        self.assertEqual(got["changed"], (newer, "latest T-5", "T-5"))
        self.assertEqual(got["moved"], (last, "move T-8", "T-8"))
        self.assertIn(got["side"][0], (side, last))
        self.assertNotIn("root", got)
        self.assertEqual(read.call_count, 1)

    def test_a_folder_without_git_publishes_the_sweep_stamp_once(self):
        with tempfile.TemporaryDirectory() as root, mock.patch.object(secfind, "state_dir", return_value=root):
            p = c.Project("plain", root, os.path.join(root, "state"))
            os.mkdir(p.dir)
            self.assertIsNone(c.git_root(root))
            path = os.path.join(root, "security_warnings_state_first.json")
            with open(path, "w", encoding="utf-8") as f:
                json.dump({"previous_findings": [{"filePath": "x.py", "category": "test", "vulnerableCode": "line"}]}, f)
            with mock.patch.object(secfind, "_latest_commit_for", wraps=secfind._latest_commit_for) as history:
                self.assertEqual(secfind.sweep(p), [])
                with open(os.path.join(p.dir, "secfind.stamp"), "rb") as stamp:
                    self.assertEqual(secfind._read_stamp(stamp)["newest"], os.stat(path).st_mtime_ns)
                self.assertEqual(secfind.sweep(p), [])
                history.assert_called_once_with(p, ["x.py"])

    def test_no_commits_yet_has_no_attribution(self):
        self.assertEqual(secfind._latest_commit_for(self.p, ["uncommitted"]), {})

    def test_a_missing_or_incomplete_history_read_requires_retry(self):
        self.commit("root", "one")
        self.commit("changed", "two")
        for raw in (None, "partial", "\0malformed\0"):
            with self.subTest(raw=raw), mock.patch.object(c, "_git", return_value=raw):
                with self.assertRaises(c.PolicyError):
                    secfind._latest_commit_for(self.p, ["changed"])


class SweepRaces(unittest.TestCase):
    """Overlapping PostToolUse calls, without worker timing or a real task."""
    def setUp(self):
        tree = tempfile.TemporaryDirectory()
        self.addCleanup(tree.cleanup)
        self.p = c.Project("fixture", tree.name, os.path.join(tree.name, "state"))
        os.mkdir(self.p.dir)
        self.state = os.path.join(tree.name, "security_warnings_state_first.json")
        self.t = time.time_ns()
        self.write("first")
        for change in (mock.patch.object(secfind, "state_dir", return_value=tree.name),
                       mock.patch.object(c, "lock", side_effect=AssertionError("project lock outside capture_once")),
                       mock.patch.object(secfind, "_latest_commit_for", return_value={"x.py": ("a" * 40, "test", None)}),
                       mock.patch.dict(os.environ, SAMPO_SECFIND_AS_TASK="0", FOREMAN_SECFIND_AS_TASK="0")):
            change.start()
            self.addCleanup(change.stop)

    def write(self, *texts):
        with open(self.state, "w", encoding="utf-8") as f:
            rows = [{"filePath": "x.py", "category": "test", "vulnerableCode": text} for text in texts]
            json.dump({"previous_findings": rows}, f)
        self.t += 10 ** 9
        os.utime(self.state, ns=(self.t, self.t))

    def rows(self):
        with open(os.path.join(self.p.dir, secfind.RECORD), encoding="utf-8") as f:
            return [json.loads(row)["code"] for row in f]

    def fixture_capture(self):
        from pathlib import Path
        from sampo import trials
        tasks = Path(self.p.dir, "tasks")
        tasks.mkdir()
        path = tasks / "T-1-note.md"
        key = "security x.py test " + secfind._findings([self.state], self.p.root)[0][-1]
        note = "---\nid: T-1\ntype: SECURITY\nstatus: planned\ncapture_key: " + trials.key_hash("capture:" + key) + "\n---\n"
        path.write_text(note)
        Path(self.p.dir, "secfind.filed.json").write_text(json.dumps({key: "T-1"}))
        return key, path

    def test_mixed_sweep_indexes_once_and_keeps_only_names_between_changed_sweeps(self):
        key, path = self.fixture_capture()
        (path.parent / "T-2.md").write_text("---\nid: T-2\ntype: FIX\nstatus: planned\nlane: /fixture/owner\n---\n")
        with mock.patch.object(c, "brief_paths", wraps=c.brief_paths) as scans, \
                mock.patch.object(secfind, "_latest_commit_for", return_value={"x.py": ("a"*40, "sample", "T-2")}), \
                mock.patch("sampo.eco.capture_once", return_value=(mock.Mock(id="T-3"), False)):
            self.write("first", "new")
            self.assertEqual(secfind.sweep(self.p), [("T-1", False), ("T-3", False)])
            self.assertEqual(scans.call_count, 1, "a named owner must share the confirmation index")
            self.write("first")
            self.assertEqual(secfind.sweep(self.p), [("T-1", False)])
            self.assertEqual(scans.call_count, 1, "unchanged folder names need no second listing")
            c._task_paths(self.p, fresh=True)
            self.assertEqual(scans.call_count, 2, "explicit fresh reads still force a scan")

    def test_brief_confirmation_rereads_same_size_in_place_edits_with_preserved_mtime(self):
        key, path = self.fixture_capture()
        os.utime(path, (1, 1))  # old enough for the ordinary brief memo
        original = path.read_text()
        hints = {key: "T-1"}
        self.assertEqual(secfind._confirmed(self.p, hints), hints)
        path.write_text(original.replace("SECURITY", "ORDINARY"))
        os.utime(path, (1, 1))
        self.assertEqual(secfind._confirmed(self.p, hints), {})
        path.write_text(original.replace("T-1", "T-2"))
        self.assertEqual(secfind._confirmed(self.p, hints), {})

    def test_owner_routing_reopens_a_brief_replaced_during_parsing(self):
        _, path = self.fixture_capture()
        parse = c.Brief.parse
        versions = []

        def update_once(text, name):
            versions.append(text)
            if len(versions) == 1:
                c.write_atomic(name, "---\nid: T-1\ntype: FIX\nstatus: planned\nlane: /fixture/new\n---\n", durable=False)
            return parse(text, name)

        self.write("replacement")
        with mock.patch.object(c.Brief, "parse", side_effect=update_once), \
                mock.patch.object(secfind, "_latest_commit_for", return_value={"x.py": ("a"*40, "sample", "T-1")}), \
                mock.patch("sampo.eco.capture_once", return_value=(mock.Mock(id="T-3"), False)), \
                mock.patch.object(secfind, "_record", return_value=True) as record:
            secfind.sweep(self.p)
        row = record.call_args.args[1]
        self.assertEqual((row["task"], row["lane"]), ("T-1", "/fixture/new"))
        self.assertEqual(len(versions), 2)

    def test_confirmation_discards_a_brief_replaced_while_being_parsed(self):
        key, path = self.fixture_capture()
        parse = c.Brief.parse

        def replace(text, name):
            c.write_atomic(name, "---\nid: T-1\ntype: FIX\n---\n", durable=False)
            return parse(text, name)

        with mock.patch.object(c.Brief, "parse", side_effect=replace):
            self.assertEqual(secfind._confirmed(self.p, {key: "T-1"}), {})
        self.assertIn("type: FIX", path.read_text())

    def test_archive_evidence_does_not_override_a_new_live_name_or_survive_removal(self):
        from pathlib import Path
        key, path = self.fixture_capture()
        archive = Path(self.p.dir, "archive", "batch")
        archive.mkdir(parents=True)
        saved = path.rename(archive / path.name)
        hints = {key: "T-1"}
        self.assertEqual(secfind._confirmed(self.p, hints), hints)
        live = path.parent.stat()
        path.write_text("---\nid: T-1\ntype: FIX\n---\n")
        os.utime(path.parent, ns=(live.st_atime_ns, live.st_mtime_ns))
        self.assertEqual(secfind._confirmed(self.p, hints), {})
        path.unlink()
        self.assertEqual(secfind._confirmed(self.p, hints), hints)
        saved.unlink()
        self.assertEqual(secfind._confirmed(self.p, hints), {})

    def test_planted_dedupe_entry_naming_a_real_rollup_still_records_a_new_key(self):
        from sampo import eco
        with mock.patch.object(eco, "capture_once", return_value=(mock.Mock(id="T-1001"), False)):
            secfind.sweep(self.p)
            self.write("first", "second")
            path = os.path.join(self.p.dir, "secfind.filed.json")
            digest = secfind._findings([self.state], self.p.root)[1][3]
            with open(path, encoding="utf-8") as f:
                entries = json.load(f)
            entries["security x.py test " + digest] = "T-1001"
            with open(path, "w", encoding="utf-8") as f:
                json.dump(entries, f)
            secfind.sweep(self.p)
            self.assertEqual(self.rows(), ["first", "second"])

    def test_a_parallel_hook_skips_the_pending_capture_and_leaves_new_input_for_the_next_sweep(self):
        from sampo import eco
        rollup = mock.Mock(id="T-1001")
        second = []

        def capture(*a, **kw):
            if ask.call_count == 1:
                second.append(secfind.sweep(self.p))
                self.write("later")
                second.append(secfind.sweep(self.p))
            return rollup, ask.call_count == 1

        with mock.patch.object(eco, "capture_once", side_effect=capture) as ask:
            secfind.sweep(self.p)
            self.assertEqual(ask.call_count, 1)
            self.assertEqual(second, [[], []])
            self.assertEqual(self.rows(), ["first"])
            secfind.sweep(self.p)
            self.assertEqual(self.rows(), ["first", "later"])
            self.write("later")
            secfind.sweep(self.p)
            self.assertEqual(ask.call_count, 2)
            self.assertEqual(self.rows(), ["first", "later"])

    def test_an_interrupted_capture_releases_its_claim_without_advancing_the_stamp(self):
        from sampo import eco
        replies = [c.LockTimeout("busy"), (mock.Mock(id="T-1002"), True)]
        with mock.patch.object(eco, "capture_once", side_effect=replies) as ask:
            with self.assertRaises(c.LockTimeout):
                secfind.sweep(self.p)
            self.assertEqual(secfind.sweep(self.p), [("T-1002", True)])
            self.assertEqual(ask.call_count, 2)
            self.assertEqual(self.rows(), ["first"])

    def test_a_hook_with_a_replaced_stamp_cannot_start_work_or_overwrite_the_newer_stamp(self):
        from sampo import eco
        stamp = os.path.join(self.p.dir, "secfind.stamp")
        saved = c.open_regular
        newer = str(self.t + 100)

        def replaced(path):
            opened = saved(path)
            if path == stamp:
                c.write_atomic(stamp, newer, durable=False)  # winner published between this open and this claim
            return opened

        with mock.patch.object(c, "open_regular", side_effect=replaced), mock.patch.object(eco, "capture_once") as ask:
            ask.return_value = mock.Mock(id="T-1002"), True
            self.assertEqual(secfind.sweep(self.p), [])
            ask.assert_not_called()
        with open(stamp, encoding="utf-8") as f:
            self.assertEqual(f.read(), newer)

    def test_simultaneous_first_sweep_does_not_clear_the_other_hooks_filed_keys(self):
        from sampo import eco
        filed = os.path.join(self.p.dir, "secfind.filed.json")
        exists = os.path.exists

        def created_meanwhile(path):
            if path == filed and not exists(path):
                with open(path, "x", encoding="utf-8") as f:
                    json.dump({"other": "T-1005"}, f)
                return False
            return exists(path)

        with mock.patch.object(os.path, "exists", side_effect=created_meanwhile), \
                mock.patch.object(eco, "capture_once", return_value=(mock.Mock(id="T-1001"), True)):
            secfind.sweep(self.p)
        with open(filed, encoding="utf-8") as f:
            self.assertEqual(json.load(f).get("other"), "T-1005")

    def test_only_successful_appends_count_as_filed_without_retrying_every_tool_call(self):
        from sampo import eco
        saved = c.append_line
        missed = []

        def append(path, text, **kw):
            self.assertTrue(kw.get("nofollow"))
            if not missed:
                missed.append(json.loads(text)["key"])
                raise OSError("record temporarily unavailable")
            return saved(path, text, **kw)

        self.write("first", "second")
        with mock.patch.object(eco, "capture_once", return_value=(mock.Mock(id="T-1003"), False)) as ask:
            with mock.patch.object(c, "append_line", side_effect=append):
                secfind.sweep(self.p)
            self.assertEqual(self.rows(), ["second"])
            with open(os.path.join(self.p.dir, "secfind.filed.json"), encoding="utf-8") as f:
                self.assertNotIn(missed[0], json.load(f))
            self.assertEqual(secfind.sweep(self.p), [])
            self.assertEqual(ask.call_count, 1)
            self.write("first", "second")  # another review presents both keys
            secfind.sweep(self.p)
            self.assertEqual(self.rows(), ["second", "first"])
            self.write("first", "second")
            secfind.sweep(self.p)
            self.assertEqual(ask.call_count, 2)
            self.assertEqual(self.rows(), ["second", "first"])


class SecurityCapture(SampoTestCase):
    def setUp(self):
        super().setUp()
        self.fm("task", "new", "Probe the review", "--type", "FIX", "--tier", "S", "--ac", "x :: true", "--step", "s",
                "--focus")
        self.p = c.find_project(self.repo)
        self.task = c.load_briefs(self.p)[0].id
        self.sg = os.path.join(self.tmp, "sg")
        os.makedirs(self.sg)
        env = mock.patch.dict(os.environ, {"SECURITY_WARNINGS_STATE_DIR": self.sg})
        env.start()
        self.addCleanup(env.stop)

    def _commit(self, path, message):
        full = os.path.join(self.repo, path)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, "w", encoding="utf-8") as f:
            f.write("import os\nos.system(cmd)\n")
        subprocess.run(["git", "-C", self.repo, "add", path], check=True)
        subprocess.run(["git", "-C", self.repo, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-m",
                        message], check=True)

    def _state(self, findings, name="security_warnings_state_s1.json"):
        path = os.path.join(self.sg, name)
        with open(path, "w", encoding="utf-8") as f:
            json.dump({"previous_findings": findings}, f)
        later = time.time() + 5  # a fresh mtime: the sweep reads a state it has not seen
        os.utime(path, (later, later))

    def _finding(self, rel, cat="command_injection"):
        return {"filePath": os.path.join(self.repo, rel), "category": cat, "vulnerableCode": "os.system(cmd)"}

    def test_late_reviews_use_one_recorded_assignment_without_entering_the_lane(self):
        owner = c.load_briefs(self.p)[0]
        owner.meta.update(lane="/fixture/nonexistent/worktree", lane_branch="foreman/" + self.task)
        c.write_atomic(owner.path, owner.render(), durable=False)
        self._state([])
        rows = [("x.py", "sample", "example", "1"), ("x.py", "other", "example", "2")]
        commits = {"x.py": ("123456789abc", "sample", self.task)}
        with mock.patch.object(secfind, "_as_task", return_value=False), \
                mock.patch.object(secfind, "_findings", return_value=rows), \
                mock.patch.object(secfind, "_latest_commit_for", return_value=commits), \
                mock.patch.object(c, "_git", side_effect=AssertionError("no lane lookup")), \
                mock.patch.object(c, "load_briefs", side_effect=AssertionError("no whole-project scan")), \
                mock.patch.object(c, "open_regular", wraps=c.open_regular) as reads, \
                mock.patch("sampo.eco.capture_once", return_value=(owner, False)) as capture:
            secfind.sweep(self.p)
            self.assertEqual(reads.call_args_list.count(mock.call(owner.path)), 1)
            self.assertEqual(capture.call_count, 1)
            secfind.sweep(self.p)
            self.assertEqual(reads.call_args_list.count(mock.call(owner.path)), 1)
        with open(os.path.join(self.p.dir, secfind.RECORD), encoding="utf-8") as f:
            routes = [(row["lane"], row["branch"]) for row in map(json.loads, f)]
        self.assertEqual(routes, [(owner.meta["lane"], owner.meta["lane_branch"])] * 2)

    def test_a_finding_on_a_commit_files_one_capture_on_the_task_the_commit_names(self):
        self._commit("lib/x.py", f"{self.task} add the runner")
        self._state([self._finding("lib/x.py")])
        first = secfind.sweep(self.p)
        self.assertEqual([new for _, new in first], [True])
        sec = [b for b in c.load_briefs(self.p) if b.type == "SECURITY"]
        self.assertEqual(len(sec), 1)
        self.assertIn("lib/x.py", sec[0].title)
        self.assertIn(f"on {self.task}", sec[0].section("Raw request"))

    def test_by_default_findings_are_recorded_and_one_open_roll_up_names_the_record(self):
        # T-13858: the user, 2026-12-14: keep track of the small auto-filed things, don't add them (188 open, none closed)
        os.environ.pop("FOREMAN_SECFIND_AS_TASK", None)
        self._commit("lib/x.py", f"{self.task} add the runner")
        self._commit("lib/y.py", "tidy y")
        self._state([self._finding("lib/x.py"), self._finding("lib/x.py", "path_traversal"), self._finding("lib/y.py")])
        first = secfind.sweep(self.p)
        sec = [b for b in c.load_briefs(self.p) if b.type == "SECURITY"]
        self.assertEqual(len(sec), 1)  # one roll-up, not three tasks
        self.assertEqual(first, [(sec[0].id, True)])
        self.assertIn(secfind.ROLLUP_KEY, sec[0].section("Raw request"))
        with open(os.path.join(self.p.dir, secfind.RECORD), encoding="utf-8") as f:
            rows = [json.loads(ln) for ln in f]
        self.assertEqual(sorted((r["file"], r["category"], r["task"]) for r in rows),
                         [("lib/x.py", "command_injection", self.task), ("lib/x.py", "path_traversal", self.task),
                          ("lib/y.py", "command_injection", None)])
        self._state([self._finding("lib/x.py"), self._finding("lib/x.py", "path_traversal"), self._finding("lib/y.py")])
        self.assertEqual(secfind.sweep(self.p), [(sec[0].id, False)] * 3)  # recorded once: no second line, no task
        with open(os.path.join(self.p.dir, secfind.RECORD), encoding="utf-8") as f:
            self.assertEqual(len(f.readlines()), 3)
        self.fm("task", "drop", sec[0].id, "--reason", "triaged")
        self._commit("lib/z.py", "add z")
        self._state([self._finding("lib/z.py")], name="security_warnings_state_s2.json")
        again = secfind.sweep(self.p)
        fresh = [b for b in c.load_briefs(self.p) if b.type == "SECURITY" and b.status not in c.CLOSED]
        self.assertEqual((len(fresh), again), (1, [(fresh[0].id, True)]))  # a closed roll-up: the next finding opens one
        self.assertNotEqual(fresh[0].id, sec[0].id)
        with mock.patch.dict(os.environ, {"SAMPO_SECFIND_AS_TASK": "1"}):  # the switch files one task per finding again
            self._commit("lib/w.py", f"{self.task} add w")
            self._state([self._finding("lib/w.py")], name="security_warnings_state_s3.json")
            secfind.sweep(self.p)
        self.assertTrue(any("lib/w.py" in b.title for b in c.load_briefs(self.p) if b.type == "SECURITY"))

    def test_the_same_file_and_finding_asks_once_when_the_state_is_written_again(self):
        self._commit("lib/x.py", f"{self.task} add the runner")
        self._state([self._finding("lib/x.py")])
        secfind.sweep(self.p)
        self._state([self._finding("lib/x.py"), self._finding("lib/x.py")])  # the plugin rewrote its state
        second = secfind.sweep(self.p)
        self.assertEqual([new for _, new in second], [False])
        self.assertEqual(len([b for b in c.load_briefs(self.p) if b.type == "SECURITY"]), 1)

    def test_a_filed_finding_takes_no_lock_and_no_capture_when_the_state_is_written_again(self):
        # T-13766: the plugin rewrites its state on every review, and each sweep re-asked every old finding through
        # capture_once, which holds the project lock while it reads every brief (~1.5 s, 42 holds a minute)
        self._commit("lib/x.py", f"{self.task} add the runner")
        self._state([self._finding("lib/x.py")])
        first = secfind.sweep(self.p)
        self._state([self._finding("lib/x.py")])  # rewritten: a new mtime, the same finding
        from sampo import eco
        with mock.patch.object(eco, "capture_once", side_effect=AssertionError("asked again")), \
                mock.patch.object(c, "lock", side_effect=AssertionError("locked again")):
            second = secfind.sweep(self.p)
        self.assertEqual(second, [(first[0][0], False)])

    def test_a_key_another_hook_recorded_meanwhile_is_kept_when_this_one_records(self):
        self._commit("lib/x.py", f"{self.task} add the runner")
        self._state([self._finding("lib/x.py")])
        from sampo import eco
        real = eco.capture_once
        path = os.path.join(self.p.dir, "secfind.filed.json")

        def parallel_hook(p, text, *a, **k):  # another hook records its key while this one captures
            with open(path, "w", encoding="utf-8") as f:
                json.dump({"security other.py cat 123": "T-1"}, f)
            return real(p, text, *a, **k)
        with mock.patch.object(eco, "capture_once", side_effect=parallel_hook):
            secfind.sweep(self.p)
        with open(path, encoding="utf-8") as f:
            self.assertIn("security other.py cat 123", json.load(f))

    def test_only_state_files_changed_since_the_last_sweep_are_read(self):
        # T-13766: ~/.claude/security held 6,099 state files on 2026-12-13, and every PostToolUse read them all whenever
        # any one changed (some session's review rewrites one every few seconds)
        self._commit("lib/x.py", f"{self.task} add the runner")
        self._state([self._finding("lib/x.py")], name="security_warnings_state_old.json")
        secfind.sweep(self.p)
        self._state([self._finding("lib/x.py")], name="security_warnings_state_new.json")
        later = time.time() + 10
        os.utime(os.path.join(self.sg, "security_warnings_state_new.json"), (later, later))
        real, read = secfind._findings, []

        def spy(paths, root):
            read.extend(os.path.basename(x) for x in paths)
            return real(paths, root)
        with mock.patch.object(secfind, "_findings", side_effect=spy):
            secfind.sweep(self.p)
        self.assertEqual(read, ["security_warnings_state_new.json"])

    def test_planted_dedupe_entry_requires_the_matching_security_capture(self):
        with mock.patch.object(secfind, "_as_task", return_value=True):
            self._commit("lib/x.py", "fixture")
            first, second = (self._finding("lib/x.py", cat) for cat in ("first", "second"))
            self._state([first])
            tid = secfind.sweep(self.p)[0][0]
            self._state([first, second])
            digest = secfind._findings(secfind._state_files(self.sg), self.repo)[1][3]
            path = os.path.join(self.p.dir, "secfind.filed.json")
            with open(path, encoding="utf-8") as f:
                entries = json.load(f)
            entries["security lib/x.py second " + digest] = tid
            with open(path, "w", encoding="utf-8") as f:
                json.dump(entries, f)
            got = secfind.sweep(self.p)
            self.assertEqual([new for _, new in got], [False, True])
            self.assertNotEqual(got[1][0], tid)

    def test_a_planted_null_or_odd_record_entry_does_not_hide_a_finding(self):  # review
        self._commit("lib/x.py", f"{self.task} add the runner")
        self._state([self._finding("lib/x.py")])
        key = f"security lib/x.py command_injection {secfind._findings(secfind._state_files(self.sg), self.repo)[0][3]}"
        with open(os.path.join(self.p.dir, "secfind.filed.json"), "w", encoding="utf-8") as f:
            json.dump({key: None}, f)
        first = secfind.sweep(self.p)
        self.assertEqual([new for _, new in first], [True])

    def test_the_record_exists_after_a_sweep_with_no_finding(self):  # review: a deny binds only a file that is there
        self._state([])
        secfind.sweep(self.p)
        self.assertTrue(os.path.exists(os.path.join(self.p.dir, "secfind.filed.json")))

    def test_the_record_and_stamp_exist_after_a_sweep_with_no_state_file_at_all(self):  # review: the early return
        secfind.sweep(self.p)
        self.assertTrue(os.path.exists(os.path.join(self.p.dir, "secfind.filed.json")))
        self.assertTrue(os.path.exists(os.path.join(self.p.dir, "secfind.stamp")))

    def test_sandbox_deny_records_exist_before_a_first_sweep_and_keep_existing_values(self):
        from sampo import serve
        denied = serve._sandbox_denied(self.p, "")
        for name, initial in (("secfind.stamp", 0), ("secfind.filed.json", {})):
            path = os.path.join(self.p.dir, name)
            self.assertIn(path, denied)
            self.assertTrue(os.path.isfile(path))
            with open(path, encoding="utf-8") as f:
                self.assertEqual(json.load(f), initial)
        path = os.path.join(self.p.dir, "secfind.filed.json")
        with open(path, "w", encoding="utf-8") as f:
            json.dump({"previous": "T-1"}, f)
        serve._sandbox_denied(self.p, "")
        with open(path, encoding="utf-8") as f:
            self.assertEqual(json.load(f), {"previous": "T-1"})

    def test_sandbox_trust_stores_are_made_empty_when_missing_and_a_real_one_is_kept(self):  # T-14022
        from sampo import serve
        st = c.state_dir()
        names = ("trust.json", "plugin-trust.json", "repo-hook-trust.json")
        for n in names:
            if os.path.exists(os.path.join(st, n)):
                os.remove(os.path.join(st, n))
        denied = serve._sandbox_denied(self.p, "")
        for n in names:
            path = os.path.join(st, n)
            self.assertIn(path, denied)
            self.assertTrue(os.path.isfile(path))
            self.assertEqual(os.path.getsize(path), 0)  # empty reads as none, the same as absent
        self.assertIsNone(c.trusted())
        with open(os.path.join(st, "trust.json"), "w", encoding="utf-8") as f:
            f.write("{}")
        serve._sandbox_denied(self.p, "")
        with open(os.path.join(st, "trust.json"), encoding="utf-8") as f:
            self.assertEqual(f.read(), "{}")

    def test_sandbox_control_files_are_there_to_deny_and_read_as_absent(self):  # T-14022: a deny binds only what is there
        from sampo import budget, risk, serve
        st = c.state_dir()
        there = [os.path.join(st, n) for n in ("risk_off.json", "budget.json", "pause-stamp.json", "guard-scripts.json")]
        there.append(os.path.join(self.p.dir, "risk_off.json"))
        for path in there:
            if os.path.exists(path):
                os.remove(path)
        before = budget.caps()
        denied = serve._sandbox_denied(self.p, "")
        for path in [*there, *(os.path.join(st, n) for n in ("profile", "automations", "typed", c.FIX_KEY_FILE))]:
            self.assertIn(path, denied)
            self.assertTrue(os.path.exists(path), path)
        self.assertEqual((risk.off(self.p), c._pause_stamps(), budget.caps(), budget._raw_or_refuse()), (None, {}, before, {}))
        self.assertFalse(os.path.exists(os.path.join(st, "PANIC")), "it would stop all work by being there")
        with open(there[-1], "w", encoding="utf-8") as f:
            json.dump({"on": True}, f)
        serve._sandbox_denied(self.p, "")
        self.assertEqual(risk.off(self.p)["scope"], "here", "the user's own switch is kept")
        self.assertEqual([n for n in os.listdir(st) if n.endswith(".tmp")], [])

    def test_sandbox_deny_record_creation_failure_refuses_the_worker(self):
        from sampo import serve
        real = os.open
        for name in ("secfind.stamp", "secfind.filed.json", secfind.RECORD, "findings-deferred.jsonl"):
            path = os.path.join(self.p.dir, name)
            if os.path.exists(path):
                os.remove(path)

            def unavailable(target, *args, **kwargs):
                if target in (name, path):
                    raise PermissionError("cannot create the record")
                return real(target, *args, **kwargs)
            with self.subTest(name=name), mock.patch.object(os, "open", unavailable), self.assertRaises(c.PolicyError):
                serve._sandbox_denied(self.p, "")

    def test_sandbox_deny_record_must_be_a_regular_file(self):
        from sampo import serve
        os.mkdir(os.path.join(self.p.dir, "secfind.stamp"))
        with self.assertRaises(c.PolicyError):
            serve._sandbox_denied(self.p, "")

    def test_a_sandboxed_worker_may_not_write_the_sweep_s_record(self):  # review: a planted record hides a finding
        from sampo import serve
        denied = serve._sandbox_denied(self.p, "")  # T-12934: the git dir is the second argument now; none here
        self.assertIn(os.path.join(self.p.dir, "secfind.filed.json"), denied)
        self.assertIn(os.path.join(self.p.dir, "secfind.stamp"), denied)

    def test_the_findings_records_are_denied_made_up_front_and_never_written_through_a_link(self):
        # T-13954 (security review of T-13858): a worker could forge, erase or redirect the findings records
        from sampo import lanepilot, serve
        for name in (secfind.RECORD, lanepilot.DEFERRED_RECORD):
            path = os.path.join(self.p.dir, name)
            self.assertFalse(os.path.exists(path))
        denied = serve._sandbox_denied(self.p, "")  # T-12934: the git dir is the second argument now; none here
        for name in (secfind.RECORD, lanepilot.DEFERRED_RECORD):
            path = os.path.join(self.p.dir, name)
            self.assertIn(path, denied)
            self.assertTrue(os.path.isfile(path) and not os.path.islink(path))  # there, so the deny binds
        target = os.path.join(self.tmp, "elsewhere.txt")
        with open(target, "w", encoding="utf-8") as f:
            f.write("keep\n")
        record = os.path.join(self.p.dir, secfind.RECORD)
        os.remove(record)
        os.symlink(target, record)
        secfind._record(self.p, {"file": "x.py", "category": "c"})  # refused quietly: the roll-up task still stands
        with open(target, encoding="utf-8") as f:
            self.assertEqual(f.read(), "keep\n")
        with self.assertRaises(OSError):
            c.append_line(record, "x", nofollow=True)

    def test_a_lock_timeout_on_one_finding_keeps_the_ones_filed_before_it(self):
        self._commit("lib/x.py", f"{self.task} add the runner")
        self._commit("lib/y.py", f"{self.task} add the other runner")
        self._state([self._finding("lib/x.py"), self._finding("lib/y.py")])
        from sampo import eco
        real, calls = eco.capture_once, []

        def flaky(p, text, *a, **k):
            calls.append(text)
            if len(calls) == 2:
                raise c.LockTimeout("lock busy")
            return real(p, text, *a, **k)
        with mock.patch.object(eco, "capture_once", side_effect=flaky):
            with self.assertRaises(c.LockTimeout):
                secfind.sweep(self.p)
        calls.clear()
        with mock.patch.object(eco, "capture_once", side_effect=flaky):
            secfind.sweep(self.p)
        self.assertEqual(len(calls), 1)  # only the finding the timeout stopped is asked again
        self.assertEqual(len([b for b in c.load_briefs(self.p) if b.type == "SECURITY"]), 2)

    def test_a_second_finding_of_the_same_category_in_the_same_file_is_its_own_capture(self):
        self._commit("lib/x.py", f"{self.task} add the runner")
        first = dict(self._finding("lib/x.py"), vulnerableCode="os.system(cmd)")
        second = dict(self._finding("lib/x.py"), vulnerableCode="os.popen(other)")
        self._state([first, second])
        self.assertEqual([new for _, new in secfind.sweep(self.p)], [True, True])
        self.assertEqual(len([b for b in c.load_briefs(self.p) if b.type == "SECURITY"]), 2)

    def test_control_characters_in_the_captured_code_are_not_written(self):
        self._commit("lib/x.py", f"{self.task} add the runner")
        self._state([dict(self._finding("lib/x.py"), vulnerableCode="os.system(cmd)\x07\x1b[31m")])
        secfind.sweep(self.p)
        sec = [b for b in c.load_briefs(self.p) if b.type == "SECURITY"]
        self.assertEqual(len(sec), 1)
        raw = sec[0].section("Raw request")
        self.assertNotIn("\x07", raw)
        self.assertNotIn("\x1b", raw)
        self.assertIn("os.system(cmd)", raw)

    def test_a_state_file_removed_after_the_glob_is_skipped_not_fatal(self):
        self._commit("lib/x.py", f"{self.task} add the runner")
        self._state([self._finding("lib/x.py")])
        gone = os.path.join(self.sg, "security_warnings_state_gone.json")
        real = [os.path.join(self.sg, "security_warnings_state_s1.json")]
        with mock.patch.object(secfind, "_state_files", return_value=[gone] + real):
            got = secfind.sweep(self.p)
        self.assertEqual([new for _, new in got], [True])

    def test_a_quiet_directory_with_no_recent_writers_needs_zero_state_file_stats(self):
        # T-13839: zero applies when the hot set is empty. An in-place write to a
        # recent file does not advance the directory mtime (see the mixed case below).
        cold = time.time() - 2 * secfind.HOT_S
        for n in range(64):
            name = f"security_warnings_state_old{n}.json"
            self._state([], name)
            os.utime(os.path.join(self.sg, name), (cold, cold))
        self.assertEqual(secfind.sweep(self.p), [])
        with mock.patch.object(secfind, "_state_files", side_effect=AssertionError("relisted")), \
                mock.patch.object(secfind.os, "stat", wraps=os.stat) as stat:
            self.assertEqual(secfind.sweep(self.p), [])
        paths = [str(call.args[0]) for call in stat.call_args_list]
        self.assertIn(self.sg, paths)
        self.assertEqual([p for p in paths if p.startswith(self.sg + os.sep)], [])

    def test_a_still_folder_lists_nothing_and_stats_only_its_recent_files(self):
        # T-13839: 14,087 state files were stat'd on every PostToolUse (54 ms) though ~6 changed in 10 minutes
        self._commit("lib/x.py", f"{self.task} add the runner")
        cold = os.path.join(self.sg, "security_warnings_state_cold.json")
        with open(cold, "w", encoding="utf-8") as f:
            json.dump({"previous_findings": []}, f)
        os.utime(cold, (time.time() - 7200, time.time() - 7200))  # a session idle for two hours
        self._state([self._finding("lib/x.py")])  # a hot one
        secfind.sweep(self.p)
        real_stat, stated = os.stat, []

        def spy(path, *a, **k):
            stated.append(os.path.basename(str(path)))
            return real_stat(path, *a, **k)
        with mock.patch.object(secfind, "_state_files", side_effect=AssertionError("listed")), \
                mock.patch.object(secfind.os, "stat", side_effect=spy):
            self.assertEqual(secfind.sweep(self.p), [])
        self.assertNotIn("security_warnings_state_cold.json", stated)
        self.assertIn("security_warnings_state_s1.json", stated)
        with open(os.path.join(self.sg, "security_warnings_state_s1.json"), "w", encoding="utf-8") as f:  # in place
            json.dump({"previous_findings": [self._finding("lib/x.py", cat="path_traversal")]}, f)
        later = time.time() + 20
        os.utime(os.path.join(self.sg, "security_warnings_state_s1.json"), (later, later))
        self.assertEqual([new for _, new in secfind.sweep(self.p)], [True], "an in-place write to a hot file is seen")

    def test_an_unchanged_state_is_not_read_again(self):
        self._commit("lib/x.py", f"{self.task} add the runner")
        self._state([self._finding("lib/x.py")])
        secfind.sweep(self.p)
        self.assertEqual(secfind.sweep(self.p), [])

    def test_a_finding_in_a_file_no_recent_commit_touched_files_nothing(self):
        self._commit("lib/other.py", f"{self.task} unrelated")
        self._state([self._finding("lib/x.py")])
        self.assertEqual(secfind.sweep(self.p), [])
        self.assertEqual([b for b in c.load_briefs(self.p) if b.type == "SECURITY"], [])

    def test_a_finding_outside_the_project_is_not_filed_here(self):
        self._commit("lib/x.py", f"{self.task} add the runner")
        self._state([{"filePath": "/elsewhere/lib/x.py", "category": "xss", "vulnerableCode": "x"}])
        self.assertEqual(secfind.sweep(self.p), [])

    def test_a_commit_that_names_no_task_files_its_capture_unattached(self):
        self._commit("lib/x.py", "add the runner with no task id")
        self._state([self._finding("lib/x.py")])
        got = secfind.sweep(self.p)
        self.assertEqual([new for _, new in got], [True])
        sec = [b for b in c.load_briefs(self.p) if b.type == "SECURITY"]
        self.assertEqual(len(sec), 1)
        self.assertNotIn(f"on {self.task}", sec[0].section("Raw request"))

    def test_a_bash_call_after_the_review_files_the_finding_through_the_hook(self):
        from sampo import hooks
        self._commit("lib/x.py", f"{self.task} add the runner")
        self._state([self._finding("lib/x.py")])
        hooks.post_tool_use({"session_id": "s1", "tool_name": "Bash", "tool_input": {"command": "ls"},
                             "tool_response": {"stdout": ""}, "cwd": self.repo})
        self.assertEqual(len([b for b in c.load_briefs(self.p) if b.type == "SECURITY"]), 1)


if __name__ == "__main__":
    import unittest
    unittest.main()
