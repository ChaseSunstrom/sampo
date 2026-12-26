"""T-12279, T-7670: what one `sampo lane brief` reads. On 22 December it took 84 s and read 960 MB on this project, with every
cache warm: 19,000 closed task files opened, every Python file below the checkout read, the same 60 lanes diffed again. Each
test here pins one of those reads by counting it, on a small project."""
# map-links: plugin/lib/sampo/lanes.py, plugin/lib/sampo/outcomes.py, plugin/lib/sampo/quality.py, plugin/lib/sampo/core.py
import contextlib
import io
import json
import os
import subprocess
import tempfile
import time
import types
import unittest
from unittest import mock

from helpers import ForemanTestCase, read_text

from sampo import core as c
from sampo import lanes, outcomes, quality, workset

G = ["git", "-c", "user.name=t", "-c", "user.email=t@localhost", "-c", "commit.gpgsign=false"]


def git(cwd, *a):
    return subprocess.run(G + list(a), cwd=cwd, capture_output=True, text=True, check=True).stdout.strip()


class LaneFunctionOverlap(ForemanTestCase):
    """The diff of a commit against its fork point never changes, so a brief asks for each once, not each brief."""

    def setUp(self):
        super().setUp()
        self.main, self.lane = os.path.join(self.tmp, "main"), os.path.join(self.tmp, "lane")
        os.makedirs(self.main)
        git(self.main, "init", "-q")
        self.write(self.main, "def keep():\n    return 1\n\n\ndef frobnicate():\n    return 2\n")
        git(self.main, "add", "-A")
        git(self.main, "commit", "-qm", "base")
        self.base = git(self.main, "rev-parse", "HEAD")
        git(self.main, "worktree", "add", "-q", "-b", "other", self.lane)
        self.write(self.lane, "def keep():\n    return 1\n\n\ndef frobnicate():\n    return 3\n")
        git(self.lane, "commit", "-qam", "change frobnicate")
        step = types.SimpleNamespace(text="make `frobnicate` and `keep` faster")
        self.mine = types.SimpleNamespace(id="T-1", title="Speed", meta={"scope": ["a.py"]}, steps=lambda: [step])
        self.other = types.SimpleNamespace(id="T-2", title="Other work", status="active", meta={"lane": self.lane})

    def write(self, root, text):
        with open(os.path.join(root, "a.py"), "w") as f:
            f.write(text)

    def warn(self):
        """(the warning lines, the merge-base and diff calls they took)."""
        real, calls = lanes._git, []

        def seen(root, *a, **k):
            if a[0] in ("merge-base", "diff"):
                calls.append(a[0])
            self.assertNotEqual(a[0], "show", "git show works out each merge's combined diff, even with -s: 12 s for 410 tips")
            return real(root, *a, **k)
        with mock.patch.object(lanes, "_git", seen):
            return lanes.lane_fn_overlap(None, self.mine, self.main, self.base, [self.mine, self.other]), calls

    def test_an_unchanged_lane_is_not_diffed_again_and_a_new_commit_is_read(self):
        first, calls = self.warn()
        self.assertIn("frobnicate in a.py", first[0])
        self.assertTrue(calls)
        self.assertEqual(self.warn(), (first, []), "the same two commits: the kept answer")
        self.write(self.lane, "def keep():\n    return 9\n\n\ndef frobnicate():\n    return 3\n")
        git(self.lane, "commit", "-qam", "change keep too")
        again, calls = self.warn()
        self.assertIn("keep in a.py", again[0])
        self.assertTrue(calls)

    def test_a_file_that_is_new_in_the_lane_is_not_diffed_again(self):
        new = os.path.join(self.main, "b.py")
        with open(new, "w") as f:
            f.write("def keep():\n    return 1\n")
        git(self.main, "add", "-A")
        git(self.main, "commit", "-qm", "b")
        self.base = git(self.main, "rev-parse", "HEAD")
        with open(os.path.join(self.lane, "b.py"), "w") as f:
            f.write("def keep():\n    return 2\n")
        git(self.lane, "add", "-A")
        git(self.lane, "commit", "-qm", "b too")
        self.mine.meta["scope"] = ["b.py"]
        first, calls = self.warn()
        self.assertIn("diff", calls)
        self.assertEqual(self.warn(), (first, []))

    def test_a_damaged_memo_or_a_failed_git_call_is_never_the_answer(self):
        with mock.patch.object(lanes, "_git", side_effect=lambda root, *a, **k: subprocess.CompletedProcess(
                a, 1 if a[0] == "diff" else 0, "" if a[0] == "diff" else git(root, *a), "")):
            lanes.lane_fn_overlap(None, self.mine, self.main, self.base, [self.mine, self.other])
        self.assertIn("frobnicate in a.py", self.warn()[0][0], "a diff that failed was not kept as no change")
        path = os.path.join(c.state_dir(), "cache", lanes.FN_MEMO)
        self.assertTrue(os.path.isfile(path))
        for bad in ("{", "[]", '{"x": 1}', json.dumps({"v": lanes.FN_MEMO_V, "e": {k: "x" for k in json.loads(read_text(path))["e"]}}),
                    json.dumps({"v": lanes.FN_MEMO_V + 1, "e": {k: {} for k in json.loads(read_text(path))["e"]}})):
            with open(path, "w") as f:
                f.write(bad)
            self.assertIn("frobnicate in a.py", self.warn()[0][0], bad)


class ScopeWarnings(ForemanTestCase):
    """The two warnings about other lanes' files and rules read one lane once between them."""

    def test_what_was_read_of_a_lane_answers_both_warnings(self):
        from sampo import lane_overlap
        lane = os.path.join(self.tmp, "lane")
        os.makedirs(lane)
        fact = {"files": ["a.py", "b.py"], "defs": [], "rules": {}, "scanned": True}
        mine = types.SimpleNamespace(id="T-1", title="One", meta={"scope": ["a.py"]}, steps=lambda: [])
        other = types.SimpleNamespace(id="T-2", title="Two", status="active", meta={"lane": lane})
        with mock.patch.object(lane_overlap, "facts", return_value=fact) as read:
            seen = lane_overlap.many([lane, lane], "b" * 40)
            self.assertEqual((seen, read.call_count), ({lane: fact}, 1))
            self.assertIn("a.py", lanes.scope_lane_lines(None, mine, "b" * 40, [mine, other], seen)[0])
            self.assertEqual(lane_overlap.brief_lines(mine, "b" * 40, [mine, other], seen), [])
            self.assertEqual(read.call_count, 1)
            self.assertIn("a.py", lanes.scope_lane_lines(None, mine, "b" * 40, [mine, other])[0])
        with mock.patch.object(lane_overlap, "LANE_RULE_S", -1):
            self.assertEqual(lane_overlap.many([lane], "b" * 40), {}, "past its time nothing is said of a lane")


class FindingRows(ForemanTestCase):
    def test_only_the_scope_files_findings_are_held_against_the_rejected_ones(self):
        self.fm("init")
        p = c.find_project(self.repo)
        for where, text, verdict in (("a.py", "the lock is never released on error", "confirmed"),
                                     ("b.py", "the retry loops without an end", "confirmed"),
                                     ("a.py", "the cache key drops the user name", "confirmed"),
                                     ("", "cache key drops the user name", "rejected")):
            c.log_event(p, "finding", task="T-0001", data={"file": where, "text": text, "verdict": verdict})
        every = lanes._finding_rows(p)
        self.assertEqual([w for w, _ in every], ["a.py", "b.py"])
        self.assertEqual(lanes._finding_rows(p, files=["a.py"]), [every[0]])


class HelperInventory(unittest.TestCase):
    """Only the project's own files are searched for a helper: not what git ignores (research clones, build output)."""

    def test_ignored_files_are_not_read_and_new_ones_are(self):
        root = self.enterContext(tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR")))
        git(root, "init", "-q")
        os.makedirs(os.path.join(root, "research"))
        for rel in (".gitignore", "kept.py", "new.py", "research/clone.py", "gone.py"):
            with open(os.path.join(root, rel), "w") as f:
                f.write("research/\n" if rel == ".gitignore" else f"def zebra_{os.path.basename(rel)[:-3]}():\n    return 1\n")
        git(root, "add", ".gitignore", "kept.py", "gone.py")
        git(root, "commit", "-qm", "base")
        os.unlink(os.path.join(root, "gone.py"))
        self.assertEqual([os.path.basename(x) for x in quality._py_files(os.path.join(root, "research"))], ["clone.py"],
                         "a project in a folder that the repository around it ignores")
        got = sorted(os.path.relpath(x, root) for x in quality._py_files(root))
        self.assertEqual(got, ["kept.py", "new.py"])
        self.assertTrue(any("zebra_new" in x for x in quality.inventory(root, "count the zebra stripes")))
        with mock.patch("subprocess.run", side_effect=OSError("no git here")):  # a folder git can't list is walked, as before
            self.assertEqual(len(list(quality._py_files(root))), 3)


class ClosedBriefs(ForemanTestCase):
    """A closed task's file is opened once for what the reports need of it, then only when it changed."""

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        self.ids = []
        for i in range(4):
            r = json.loads(self.fm("task", "new", f"Work {i}", "--type", "FIX", "--tier", "S", "--json").stdout)
            self.ids.append(r["id"])
            self.close(r["id"], f"2026-12-0{i + 1}T00:00:00Z")
            c.log_event(self.p, "lane_workset", task=r["id"], data={"split": True})
            c.log_event(self.p, "finish", task=r["id"], data={"failed": i == 0})
        c.load_briefs(self.p, include_archive=True)

    def close(self, tid, ts):
        path = c._task_paths(self.p)[tid]
        text = read_text(path)
        text = text.replace("status: captured", "status: done").replace("status: planned", "status: done")
        with open(path, "w", encoding="utf-8") as f:
            f.write(text.replace("## Follow-ups captured", f"- {ts} done\n## Follow-ups captured"))
        os.utime(path, (1_700_000_000, 1_700_000_000 + len(ts)))  # older than the 2 s in which a file is never indexed

    def parsed(self, fn):
        """(fn(), how many task files were parsed for it), as a new process would: no brief kept from before."""
        c._BRIEF_MEMO.clear()
        real, n = c.Brief.parse, []

        def parse(text, *a, **k):
            n.append(1)
            return real(text, *a, **k)
        with mock.patch.object(c.Brief, "parse", side_effect=parse):
            return fn(), len(n)

    def test_the_outcomes_parse_no_unchanged_closed_task_and_read_a_changed_one_again(self):
        first, _ = self.parsed(lambda: outcomes.outcomes(self.p))
        self.assertEqual(set(first), set(self.ids))
        self.assertEqual(self.parsed(lambda: outcomes.outcomes(self.p)), (first, 0))
        self.close(self.ids[0], "2026-12-21T00:00:00Z")
        facts = outcomes.brief_facts(self.p, c.load_briefs(self.p, include_archive=True))
        self.assertEqual([facts[t][0] for t in self.ids], ["2026-12-21T00:00:00Z", *(f"2026-12-0{i}T00:00:00Z" for i in (2, 3, 4))])

    def test_a_damaged_facts_file_costs_a_read_never_the_answer(self):
        want = outcomes.outcomes(self.p)
        path = os.path.join(self.p.dir, outcomes.FACTS)
        for bad in ("{", "[]", json.dumps({k: [1] for k in json.loads(read_text(path))})):
            with open(path, "w") as f:
                f.write(bad)
            self.assertEqual(outcomes.outcomes(self.p), want, bad)

    def test_a_task_saved_a_moment_ago_is_not_kept(self):
        path = c._task_paths(self.p)[self.ids[0]]
        os.utime(path, (time.time() - 30,) * 2)
        outcomes.brief_facts(self.p, c.load_briefs(self.p))
        kept = os.path.join(self.p.dir, outcomes.FACTS)
        self.assertEqual(sorted(json.loads(read_text(kept))), self.ids[1:])
        before = os.stat(kept).st_ino
        outcomes.brief_facts(self.p, c.load_briefs(self.p))
        self.assertEqual(os.stat(kept).st_ino, before, "nothing new to keep: the file is not written again")

    def test_an_archived_task_is_parsed_once_too(self):
        path = c._task_paths(self.p)[self.ids[0]]
        moved = os.path.join(self.p.dir, "archive", "2026-12", os.path.basename(path))
        os.makedirs(os.path.dirname(moved), exist_ok=True)
        os.rename(path, moved)
        first, n = self.parsed(lambda: [b.id for b in c.load_briefs(self.p, include_archive=True)])
        self.assertEqual((sorted(first), n), (self.ids, 1))
        self.assertEqual(self.parsed(lambda: [b.id for b in c.load_briefs(self.p, include_archive=True)]), (first, 0))
        self.assertEqual(self.parsed(lambda: len(outcomes.outcomes(self.p)))[0], 4)
        self.close(self.ids[1], "2026-12-22T00:00:00Z")
        os.replace(c._task_paths(self.p)[self.ids[1]], moved.replace(self.ids[0], self.ids[1]))
        got = {b.id: outcomes.done_at(b) for b in c.load_briefs(self.p, include_archive=True)}
        self.assertEqual(got[self.ids[1]], "2026-12-22T00:00:00Z")

    def test_the_class_gate_and_the_effort_gate_ask_the_index_for_a_closed_task(self):
        b = types.SimpleNamespace(id="T-9999", type="FIX", tier="S")
        gate, n = self.parsed(lambda: workset.class_gate(self.p, b))
        self.assertEqual(n, 0)
        self.assertTrue(gate)
        with mock.patch.object(outcomes, "outcomes", side_effect=AssertionError("the effort gate needs no fates")):
            rows, n = self.parsed(lambda: lanes.effort_rows(self.p))
        self.assertEqual([r["passed"] for r in rows], [False, True, True, True])
        self.assertEqual(n, 0)


class LedgerLines(ForemanTestCase):
    """Lines of one kind that stand near each other in the ledger come in one read, not one read each."""

    def test_near_lines_share_a_read_and_far_ones_do_not_pull_in_what_is_between(self):
        path = os.path.join(self.tmp, "ledger.jsonl")
        near = [json.dumps({"ts": f"2026-12-22T00:00:{i:02d}Z", "event": "finding", "n": i}).encode() + b"\n" for i in range(50)]
        far = b'{"ts": "2026-12-22T00:01:00Z", "event": "touched", "pad": "' + b"x" * 400_000 + b'"}\n'
        long = b'{"ts": "2026-12-22T00:02:00Z", "event": "finding", "pad": "' + b"y" * 90_000 + b'"}\n'
        lines = [*near, far, long, near[0]]
        offs, at = [], 0
        for x in lines:
            if x is not far:
                offs.append(at)
            at += len(x)
        with open(path, "wb") as f:
            f.write(b"".join(lines))
        real, reads = os.pread, []

        def pread(fd, n, o):
            data = real(fd, n, o)
            reads.append(len(data))
            return data
        got = []
        with open(path, "rb") as f, mock.patch.object(os, "pread", pread):
            c._indexed_lines(f, at, offs, "", got.append)
        self.assertEqual(got, [*near, long, near[0]])
        self.assertLess(len(reads), 12)
        self.assertLess(sum(reads), 400_000, "the long line between was not read")
        with open(path, "rb") as f, self.assertRaises(ValueError):
            c._indexed_lines(f, at + 5, offs, "", got.append)  # shorter than its index says: the caller scans instead


class GateReadAgain(ForemanTestCase):
    """The holds and the builder cap are judged a second time only when a criterion's verify ran in between (T-12337)."""

    def brief(self, *, verify):
        from sampo import cli
        env = {"FOREMAN_BRIEF_VERIFY": "1" if verify else "0", "FOREMAN_HOME": self.home}
        real, calls = lanes._slots, []

        def slots(*a, **k):
            calls.append(1)
            return real(*a, **k)
        with mock.patch.dict(os.environ, env), mock.patch.object(lanes, "_slots", slots), \
                mock.patch.object(lanes, "verify_at_head", return_value=None), \
                contextlib.redirect_stdout(io.StringIO()):
            cwd = os.getcwd()
            os.chdir(self.repo)
            try:
                cli.main(["lane", "brief", self.tid])
            finally:
                os.chdir(cwd)
        return len(calls)

    def test_the_lanes_are_scanned_once_when_no_verify_ran_and_twice_after_one(self):
        self.fm("init")
        with open(os.path.join(self.repo, "a.py"), "w") as f:
            f.write("def one():\n    return 1\n")
        with open(os.path.join(self.repo, "test_x.py"), "w") as f:
            f.write("import unittest\n\n\nclass X(unittest.TestCase):\n    def test_one(self):\n        self.fail()\n")
        git(self.repo, "add", "-A")
        git(self.repo, "commit", "-qm", "base")
        made = self.fm("task", "new", "Make one faster", "--type", "FIX", "--tier", "S", "--scope", "a.py",
                       "--ac", "it is fast :: python3 -m unittest test_x", "--step", "change one", "--json")
        self.tid = json.loads(made.stdout)["id"]
        self.assertEqual(self.brief(verify=False), 1)
        self.assertEqual(self.brief(verify=True), 2)


if __name__ == "__main__":
    unittest.main()
