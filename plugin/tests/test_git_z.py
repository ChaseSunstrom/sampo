"""T-14145: git name listings are read with -z, and an unreadable listing is None, never an empty list.

The two AST sweeps read plugin/lib/sampo; the fixture tests run real git in a temporary repository, so a file name with
a quote, a tab or a newline is read as git wrote it.
"""
import ast
import glob
import os
import subprocess
import tempfile
import unittest
from types import SimpleNamespace
from unittest import mock

from helpers import ForemanTestCase  # noqa: F401  (puts plugin/lib on sys.path, as every suite module does)

from sampo import core as c

HERE = os.path.dirname(os.path.abspath(__file__))
SAMPO = os.path.normpath(os.path.join(HERE, "..", "lib", "sampo"))
READERS = {"git_paths", "git_log_names", "git_names"}
LISTING = {"--name-only", "--name-status", "ls-files", "ls-tree", "diff-tree", "merge-tree"}
NUL_FLAG = ("-z",)

# Listing calls that are safe as they are, reviewed in T-14145. Each is (module, enclosing function, reason): either the
# code checks that output exists and never reads a name, the call names one literal path, the output is a patch or a
# message, or the set is a list of subcommand words. A new entry needs a reason; a new listing that reads names does not.
SAFE_LISTINGS = {
    ("big.py", "_merge", "single literal path: CHANGELOG.md's mode"),
    ("cli.py", "_changelog_lines", "single literal path: CHANGELOG.md's mode"),
    ("cli.py", "_changed_lines", "single path, truthiness: the file is tracked"),
    ("cli.py", "_verified_file_set", "truthiness: a diff against one file is non-empty"),
    ("cli.py", "cut_by_us", "single path: its mode in the tree"),
    ("cli.py", "batch_others", "truthiness: the file changed"),
    ("cli.py", "_own_hunks", "truthiness: the file changed"),
    ("core.py", "<module>", "a frozenset of subcommand words, not a call"),
    ("core.py", "_inherited_andon", "single literal path: ANDON.md's mode"),
    ("core.py", "mode", "single literal path"),
    ("core.py", "snapshot", "truthiness: anything is tracked under the folder"),
    ("hitl.py", "_own_commits", "diff-tree -p: a patch for its id; the names are read from the two calls beside it, with -z"),
    ("hooks.py", "_untracked_folder", "truthiness: anything is tracked under the folder"),
    ("core.py", "tracked_index", "a message string, not a listing"),
    ("core.py", "_node_dir_misses", "pathspec truthiness: a package file is tracked"),
    ("core.py", "reverse_parent_change", "single literal path"),
    ("core.py", "reverse_early_change", "single literal path"),
    ("docs.py", "_added_text", "single literal path: tracked check"),
    ("draft.py", "ahead", "single literal path: the filename is in the tree"),
    ("evolve.py", "generation", "single literal path: the target's mode"),
    ("headroom.py", "_files", "a message string, not a listing"),
    ("lanepilot.py", "_split_strays", "diff-tree -p: a patch, names are not read"),
    ("lanepilot.py", "_local_fix_source", "single literal path"),
    ("lanepilot.py", "_restore_mirror", "truthiness: the mirror has tracked files"),
    ("lanes.py", "patch_ids", "diff-tree -p: a patch id, names are not read"),
    ("lanes.py", "_train_delta", "raw diff-tree --raw compared as text, never parsed for names"),
    ("lanes.py", "brief_name", "exit code only: is the brief copy tracked"),
    ("release.py", "_ui_changed", "truthiness: any changed UI file"),
    ("lanes.py", "without_functions", "truthiness: the one file is in the tree at rev"),
    ("lanes.py", "_main_free","truthiness: an unmerged path exists"),
    ("long.py", "_plant_door", "--error-unmatch on one path: exit code only"),
    ("louhi.py", "_check_one", "truthiness: the door file is untracked"),
    ("modmutate.py", "_tracked", "--error-unmatch on one path: exit code only"),
    ("pilotsig.py", "_unmerged", "truthiness: unmerged paths exist"),
    ("release.py", "_gated_pass", "truthiness: the .github folder changed"),
    ("repeats.py", "<module>", "a frozenset of subcommand words, not a call"),
    ("repeats.py", "_tracked", "--error-unmatch on one path: exit code only"),
    ("secrets.py", "_claude", "--error-unmatch on one path: exit code only"),
    ("selfcheck.py", "old_mirror", "truthiness: the old mirror is tracked"),
    ("selfgate.py", "_tree", "a stderr message, not a listing"),
    ("series.py", "step", "diff-tree -p: a patch, names are not read"),
    ("smith.py", "_proof_before", "single literal path: its mode in the tree"),
    ("split.py", "task_split", "a message string, not a listing"),
    ("sync.py", "move", "truthiness: the folder has tracked files"),
    ("syncgroups.py", "_config_text", "exit code only: the config exists at the rev"),
}


def _strings(node):
    out = []
    for n in ast.walk(node):
        if isinstance(n, ast.Constant) and isinstance(n.value, str):
            out.append(n.value)
    return out


def _modules():
    return sorted(glob.glob(os.path.join(SAMPO, "**", "*.py"), recursive=True))


def _enclosing(tree):
    """{id(node): enclosing function name} for every node under a def."""
    names = {}

    def walk(node, func):
        for child in ast.iter_child_nodes(node):
            name = child.name if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef)) else func
            names[id(child)] = name
            walk(child, name)

    walk(tree, "<module>")
    return names


class NoFallbackAfterGitReads(unittest.TestCase):
    """A None from git_paths or git_log_names is an unreadable listing; `X or []` turns it into "nothing changed"."""

    def test_no_or_fallback_directly_after_a_reader(self):
        bad = []
        for path in _modules():
            with open(path, encoding="utf-8") as fh:
                tree = ast.parse(fh.read())
            for node in ast.walk(tree):
                if not (isinstance(node, ast.BoolOp) and isinstance(node.op, ast.Or)):
                    continue
                first = node.values[0]
                if isinstance(first, ast.Call):
                    f = first.func
                    name = f.attr if isinstance(f, ast.Attribute) else getattr(f, "id", "")
                    if name in READERS:
                        bad.append(f"{os.path.basename(path)}:{node.lineno}")
        self.assertEqual(bad, [], "a git_paths/git_log_names result must be checked for None, not defaulted")


class ListingsUseNul(unittest.TestCase):
    """Every git call that lists names passes -z, or is one of the reviewed truthiness-only sites."""

    def test_listing_calls_pass_z(self):
        bad = []
        for path in _modules():
            with open(path, encoding="utf-8") as fh:
                src = fh.read()
            tree = ast.parse(src)
            enclosing = _enclosing(tree)
            for node in ast.walk(tree):
                if not isinstance(node, ast.Call):
                    continue
                callee = node.func.attr if isinstance(node.func, ast.Attribute) else getattr(node.func, "id", "")
                if callee in ("git_names", "config_list"):  # the helper adds -z itself (core.git_names; py.config_list, T-15181: 8bab2811cb)
                    continue
                words = set()
                for s in _strings(node):
                    words.update(s.split())
                listing = {w for w in words if w in LISTING or w.startswith("--name-")}
                if not listing or listing == {"merge-tree"}:
                    continue
                if any(w == "-z" or (w.startswith("-") and not w.startswith("--") and "z" in w[1:]) for w in words):
                    continue
                func = enclosing.get(id(node), "<module>")
                if any(m == os.path.basename(path) and f == func for m, f, _ in SAFE_LISTINGS):
                    continue
                bad.append(f"{os.path.basename(path)}:{node.lineno} {func} {sorted(listing)}")
        self.assertEqual(bad, [], "git name listings without -z (read them with c.git_names):\n" + "\n".join(bad))

    def test_the_config_reader_adds_z_for_its_callers(self):  # they are left out above for this alone
        import subprocess
        from unittest import mock
        from sampo import core
        with mock.patch.object(subprocess, "Popen", side_effect=OSError) as started:
            for given in ({}, {"match": "^hook"}):
                self.assertIsNone(core.config_list(".", "--name-only", timeout=1, **given))
        self.assertEqual([("-z" in x.args[0], "--name-only" in x.args[0]) for x in started.call_args_list], [(True, True)] * 2)


class OneSampoIdentity(unittest.TestCase):
    """T-10739: the lowercase sampo identity (train merges and lane commit-trees) is typed once, as core.SAMPO_IDENT. Two
    sites that type it apart could name different authors on a train merge and a lane's commit-tree. The capitalised
    "Sampo" identity of big.py and recover.py is a separate, reported split, not folded here (it would change authors)."""

    def test_identity_is_typed_only_in_core(self):
        where = set()
        for path in _modules():
            with open(path, encoding="utf-8") as fh:
                tree = ast.parse(fh.read())
            for node in ast.walk(tree):
                if isinstance(node, ast.Constant) and node.value == "user.name=sampo":
                    where.add(os.path.basename(path))
        self.assertEqual(where, {"core.py"}, "the sampo identity is typed in: " + ", ".join(sorted(where)))


class UnreadableIsNotEmpty(unittest.TestCase):
    """Real git output: a quoted, tabbed or newline name is read whole, or the read is None."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = self.tmp.name
        self.git("init", "-q")
        self.git("config", "user.email", "t@example.invalid")
        self.git("config", "user.name", "t")
        self.write("plain.txt", "a\n")
        self.write('q"uote\ttab.txt', "b\n")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "one (T-1)")
        self.first = self.git("rev-parse", "HEAD").strip()

    def git(self, *args):
        return subprocess.run(["git", "-C", self.root, *args], capture_output=True, text=True, check=True).stdout

    def write(self, name, text):
        with open(os.path.join(self.root, name), "w", encoding="utf-8") as fh:
            fh.write(text)

    def test_quote_and_tab_names_come_back_whole(self):
        out = subprocess.run(["git", "-C", self.root, "ls-files", "-z"], capture_output=True, text=True).stdout
        self.assertEqual(sorted(c.git_paths(out)), sorted(["plain.txt", 'q"uote\ttab.txt']))

    def test_newline_name_comes_back_whole(self):
        self.write("new\nline.py", "x = 1\n")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "two (T-2)")
        out = c.git_names(self.root, "diff", "--name-only", self.first, "HEAD")
        self.assertEqual(out, ["new\nline.py"], "a newline in a name is part of the name, not a line break")

    def test_log_headers_parse_per_commit(self):
        self.write("second.txt", "c\n")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "two (T-2)")
        raw = subprocess.run(["git", "-C", self.root, "log", "-z", "--name-only", "--format=%x01%H%x09%s", "--no-renames"],
                             capture_output=True, text=True).stdout
        rows = c.git_log_names(raw)
        self.assertEqual([subj for subj in (h.partition("\t")[2] for h, _ in rows)], ["two (T-2)", "one (T-1)"])
        self.assertEqual(rows[0][1], ["second.txt"])
        self.assertEqual(sorted(rows[1][1]), sorted(["plain.txt", 'q"uote\ttab.txt']))

    def test_unreadable_log_is_none_and_empty_log_is_empty(self):
        self.assertIsNone(c.git_log_names(None))
        self.assertEqual(c.git_log_names(""), [])

    def test_skip_gate_runs_when_a_changed_name_is_unreadable(self):
        """cli._paths_unchanged: a skip needs every changed name read. A newline name must run the gate, not skip it."""
        from sampo import cli
        self.write("new\nline.py", "x = 1\n")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "two (T-2)")
        head = self.git("rev-parse", "HEAD").strip()
        base_tree = self.git("rev-parse", f"{self.first}^{{tree}}").strip()
        tree = self.git("rev-parse", f"{head}^{{tree}}").strip()
        entry = {"env": "E", "tree": base_tree, "results": [{"cmd": "CMD", "tree": base_tree, "since": "2026-12-20T00:00:00Z"}]}
        p = mock.Mock(root=self.root)
        with mock.patch.object(c, "gate_history", return_value=[{"ts": "2026-12-20T00:00:00Z", "data": entry}]), \
                mock.patch.object(c, "env_id", return_value="E"), \
                mock.patch.object(c, "check_rows_passed", return_value=True), \
                mock.patch.object(c, "age_days", return_value=0.5), \
                mock.patch.object(c, "git_root", return_value=self.root):
            self.assertIsNone(cli._paths_unchanged(p, "CMD", ["*.py"], tree),
                              "an unreadable changed name must run the gate, never skip it")


WEIRD = ['q"uote.txt', "new\nline.py", "-dash.txt", "caf\u00e9.txt", "tab\tname.txt", "cr\rname.txt"]
SECRET = 'key = "AKIAZ9Q8W7E6R5T4Y3U2"\n'
IDENT = ("-c", "user.name=t", "-c", "user.email=t@example.invalid")


class WeirdNamesThroughRealCallers(unittest.TestCase):
    """T-14145: names with a quote, a newline, a leading dash, a non-ASCII letter and a tab are read whole by three real
    callers: the scope check (rules.changed_paths), the secret scan (secrets._tree) and tidy (tidy.stale_plans)."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = self.tmp.name
        self.git("init", "-q")
        self.write("plain.txt", "a\n")
        self.git("add", "-A")
        self.git(*IDENT, "commit", "-q", "-m", "one (T-1)")
        self.first = self.git("rev-parse", "HEAD").strip()
        for name in WEIRD:
            self.write(name, SECRET)
        self.git("add", "-A")
        self.git(*IDENT, "commit", "-q", "-m", "two (T-2)")

    def tearDown(self):
        self.tmp.cleanup()

    def git(self, *args):
        return subprocess.run(["git", "-C", self.root, *args], capture_output=True, text=True, check=True).stdout

    def write(self, name, text):
        with open(os.path.join(self.root, name), "w", encoding="utf-8") as fh:
            fh.write(text)

    def test_scope_check_reads_every_name(self):
        from sampo import rules
        self.write("untracked\tfile.txt", "u\n")
        self.assertEqual(rules.changed_paths(self.root, self.first), sorted([*WEIRD, "untracked\tfile.txt"]))

    def test_secret_scan_reads_every_name(self):
        from sampo import secrets
        found = secrets._tree(self.root)
        self.assertNotIn("couldn't list the files to scan", [f["kind"] for f in found])
        self.assertTrue(set(WEIRD) <= {f["path"] for f in found}, f"the scan missed a name: {found}")

    def test_tidy_scope_check_sees_each_name_as_changed(self):
        from types import SimpleNamespace
        from sampo import tidy
        briefs = []
        for n, name in enumerate(WEIRD):
            meta = {"updated": "2026-01-01T00:00:00Z", "scope": [name], "depends_on": []}
            briefs.append(SimpleNamespace(id=f"T-{n + 10}", status="planned", meta=meta))
        head, _dirty, _log = tidy._git_facts(self.root, 0)
        self.assertTrue(set(WEIRD) <= head, f"tidy's HEAD listing lost a name: {sorted(head)}")
        with mock.patch.object(c, "main_view", return_value=SimpleNamespace(root=self.root)):
            out = tidy.stale_plans(None, briefs)
        for b, name in zip(briefs, WEIRD):
            self.assertIn("changed since it was planned", out.get(b.id, ""), f"tidy missed {name!r}")

    def test_the_lane_tier_is_judged_on_each_name_whole(self):
        from types import SimpleNamespace
        from sampo import lanes
        brief = SimpleNamespace(meta={"base": self.first})
        with mock.patch.object(c, "ptier_of", return_value=("small", [])) as judged:
            self.assertEqual(lanes._lane_ptier(brief, self.root), "small")
        self.assertEqual(sorted(judged.call_args.args[1]), sorted(WEIRD))

    def test_unreadable_listing_is_none_not_empty(self):
        self.assertIsNone(c.git_names(os.path.join(self.root, "missing"), "ls-files"))
        self.assertEqual(sorted(c.git_names(self.root, "ls-files")), sorted([*WEIRD, "plain.txt"]))

    def test_name_that_is_not_utf8_is_unreadable(self):
        with open(os.path.join(self.root.encode(), b"bad\xffname.txt"), "w") as fh:
            fh.write("x\n")
        self.git("add", "-A")
        self.assertIsNone(c.git_names(self.root, "ls-files"), "a name that is not UTF-8 must not be read wrong")


class FailedReadIsNoAnswer(ForemanTestCase):
    """T-8253: a read that decides what a gate or a write does next is never taken for an empty answer when git failed."""

    def setUp(self):
        super().setUp()
        with open(os.path.join(self.repo, "new.txt"), "w", encoding="utf-8") as f:
            f.write("one\n")
        self.dead = subprocess.CompletedProcess(["git"], 128, "", "fatal: index file corrupt")
        self.index = os.path.join(self.repo, ".git", "index")

    def test_the_lane_and_the_main_checkout_are_not_clean(self):
        from sampo import big, lanes, serve
        os.remove(os.path.join(self.repo, "new.txt"))
        self.assertTrue(lanes._clean(lanes._git, self.repo))
        self.assertFalse(lanes._clean(lambda *a: self.dead, self.repo), "lane start, a stop's cause and a trailer's amend read this")
        branch = c._git(self.repo, "rev-parse", "--abbrev-ref", "HEAD").strip()
        real = lambda root, *a: self.dead if a[0] == "status" else lanes._git(root, *a)  # noqa: E731
        self.assertIn("could not read", serve._main_moved(real, self.repo, branch))
        self.assertEqual(serve._main_moved(lanes._git, self.repo, branch), "")
        with mock.patch.object(big, "_g", return_value=self.dead), self.assertRaisesRegex(c.PolicyError, "was not moved"):
            big._checked_out(SimpleNamespace(root=self.repo), "build")

    def test_the_trains_merge_checks_stop_on_an_unread_diff(self):
        from sampo import train
        head = c._git(self.repo, "rev-parse", "HEAD").strip()
        self.assertFalse(train._twins_in_merge(self.repo, head, head))
        for check in (lambda: train._twins_in_merge(self.repo, "0" * 40, head), lambda: train._over_files(self.repo, "0" * 40)):
            with self.assertRaises(train._Lost):
                check()
        with mock.patch.object(train.pymerge, "recorded", return_value={"x"}), self.assertRaises(train._Lost):
            train._driver_unions(self.repo, "0" * 40, head)
        b = SimpleNamespace(meta={"base": "the lane's start"})
        self.assertIsNone(train._check_since(self.repo, b, head))
        self.assertEqual(train._check_since(self.repo, b, "0" * 40), "the lane's start")

    def test_a_map_file_the_lane_deleted_lists_nothing_twice_and_an_unread_one_stops_the_check(self):
        from sampo import train
        page = os.path.join(self.repo, "MASTER.md")
        with open(page, "w", encoding="utf-8") as f:
            f.write("# map\n")
        for step in (("add", "MASTER.md"), ("commit", "-qm", "map"), ("rm", "-q", "MASTER.md"), ("commit", "-qm", "gone")):
            c._git(self.repo, *step)
        self.assertFalse(train._twins_in_merge(self.repo, "HEAD~1", "HEAD"))
        c._git(self.repo, "revert", "--no-edit", "HEAD")
        real = train._git
        with mock.patch.object(train, "_git", side_effect=lambda wt, *a: self.dead if a[:2] == ("show", "HEAD:MASTER.md") else real(wt, *a)), \
                self.assertRaises(train._Lost):
            train._twins_in_merge(self.repo, "HEAD~1", "HEAD")

    def test_an_unread_lane_is_named_after_a_restart_and_an_unread_doc_is_the_tasks(self):
        from sampo import docs, recover
        with open(self.index, "wb") as f:
            f.write(b"not an index")
        lane = SimpleNamespace(meta={"lane": self.repo}, status="active")
        with mock.patch("sampo.lanes.stopped", return_value=["T-1"]), mock.patch.object(c, "find_brief", return_value=lane):
            self.assertEqual(recover.dead_dirty_lanes(None), {"T-1": self.repo})
        tracked = subprocess.CompletedProcess(["git"], 0, "", "")
        with mock.patch.object(docs.subprocess, "run", side_effect=[tracked, self.dead]):
            self.assertIsNone(docs._added_text(self.repo, "new.txt"))

    def test_the_judge_raises_and_the_changed_lines_are_unknown(self):
        from sampo import cli, smith
        self.assertEqual(set(smith._dirty(self.repo)), {"new.txt"})
        self.assertEqual(cli._changed_lines(None, SimpleNamespace(root=self.repo), "new.txt"), ["one"])
        with open(self.index, "wb") as f:
            f.write(b"not an index")
        for read in (smith._dirty, smith._flags, smith._untracked_dirs):
            with self.assertRaises(subprocess.CalledProcessError):
                read(self.repo)
        self.assertIsNone(cli._changed_lines(None, SimpleNamespace(root=self.repo), "new.txt"))
        with tempfile.TemporaryDirectory() as plain:
            self.assertEqual(smith._dirty(plain), {}, "a folder with no repository has nothing to list")


class NewFilesShow(unittest.TestCase):
    """status.showUntrackedFiles=no is a common setting for large repositories. With it, git's plain status calls a lane whose only
    work is new files clean, and a clean lane is removed."""

    def test_a_status_names_new_files_whatever_the_users_git_config_says(self):
        from sampo import lanes
        with tempfile.TemporaryDirectory() as root:
            subprocess.run(["git", "init", "-q", root], check=True)
            subprocess.run(["git", "-C", root, "config", "status.showUntrackedFiles", "no"], check=True)
            self.assertTrue(lanes._clean(lanes._git, root))
            with open(os.path.join(root, "new.py"), "w") as f:
                f.write("x = 1\n")
            self.assertEqual(c._git(root, "status", "--porcelain", fresh=True), "?? new.py\n")
            self.assertFalse(lanes._clean(lanes._git, root), "the only copy of that work would go with the lane")
            self.assertEqual(c._git(root, "status", "--porcelain", "--untracked-files=no", fresh=True), "", "a caller's own word stands")
            self.assertEqual(c._git(root, "status", "--porcelain", "-uno", "--", "new.py", fresh=True), "")

    def lane(self):
        """(main checkout, lane) whose only work is a new file, in a repository with that setting."""
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        main, lane = os.path.join(d.name, "main"), os.path.join(d.name, "lane")
        subprocess.run(["git", "init", "-q", main], check=True)
        for args in (("config", "status.showUntrackedFiles", "no"), (*IDENT, "commit", "-q", "--allow-empty", "-m", "one"), ("worktree", "add", "-q", "--detach", lane)):
            subprocess.run(["git", "-C", main, *args], check=True, capture_output=True)
        with open(os.path.join(lane, "new.py"), "w") as f:
            f.write("x = 1\n")
        return main, lane

    def test_git_itself_refuses_to_remove_a_worktree_with_a_new_file(self):
        main, lane = self.lane()
        self.assertNotEqual(c._git(main, "worktree", "remove", lane, timeout=30, proc=True).returncode, 0)
        self.assertTrue(os.path.exists(os.path.join(lane, "new.py")), "the only copy of that work")
        self.assertEqual(c._git(main, "worktree", "remove", "--force", lane, timeout=30, proc=True).returncode, 0, "a forced removal is the caller's word")

    def test_a_lane_with_a_new_file_is_neither_handed_back_nor_empty(self):
        from sampo import serve
        main, lane = self.lane()
        b = SimpleNamespace(status="active", meta={"lane": lane}, steps=lambda: [SimpleNamespace(done=True)], acceptance=lambda: [None])
        with mock.patch.object(serve, "_criterion_red", return_value=False), mock.patch.object(serve, "_is_own_worktree", return_value=True):
            self.assertFalse(serve._handed_back(b, lane), "it would be reviewed without that file")
            self.assertTrue(serve._lane_commits_ahead(SimpleNamespace(root=main), lane))
            os.remove(os.path.join(lane, "new.py"))
            self.assertTrue(serve._handed_back(b, lane))
            self.assertFalse(serve._lane_commits_ahead(SimpleNamespace(root=main), lane))


if __name__ == "__main__":
    unittest.main()
