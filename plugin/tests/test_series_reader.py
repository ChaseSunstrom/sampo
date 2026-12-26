"""T-14745: reviewed bundles replay into a disposable index. No worker, checkout, live state or network needed."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest import mock

from helpers import SampoTestCase  # noqa: F401  (puts plugin/lib on sys.path)
from sampo import core as c, series


class SeriesReader(unittest.TestCase):
    name = "two edits.txt"
    start = "first\r\n" + "middle\r\n" * 12 + "last"
    message = "Review café\n\nExact body.  \n\n"
    author = "Zoë Test <review@example.invalid>"

    def git(self, *args, repo=None, data=None):
        return subprocess.run(["git", "-C", repo or self.src, *args], env=self.env, check=True, capture_output=True,
                              input=data, timeout=15).stdout.decode().strip()

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.work = Path(folder.name)
        self.src, self.dest = self.work / "worker", self.work / "destination"
        self.manifest = self.work / "plan.json"
        self.env = dict(PATH=os.environ["PATH"], HOME=str(self.work), GIT_CONFIG_NOSYSTEM="1",
                        GIT_AUTHOR_NAME="Zoë Test", GIT_AUTHOR_EMAIL="review@example.invalid",
                        GIT_COMMITTER_NAME="Test", GIT_COMMITTER_EMAIL="test@example.invalid",
                        GIT_AUTHOR_DATE="1738610805 +0000", GIT_COMMITTER_DATE="2025-02-03T19:26:45+0000")
        for repo in (self.src, self.dest):
            repo.mkdir()
            self.git("init", "-q", "-b", "main", "--template=", repo=repo)
            (repo / self.name).write_bytes(self.start.encode())
            (repo / "unsafe\nfile").write_bytes(b"old")
            self.git("add", ".", repo=repo)
            self.git("commit", "-qm", "base", repo=repo)
        self.base = self.git("rev-parse", "HEAD")
        self.assertEqual(self.git("rev-parse", "HEAD", repo=self.dest), self.base)
        self.plan = dict(branch="main", base=self.base, groups=[])

    def commit(self, text=None):
        if text is not None:
            (self.src / self.name).write_bytes(text.encode())
        self.git("add", "-A")
        self.git("commit", "-q", "--cleanup=verbatim", "--allow-empty-message", "-F", "-", data=self.message.encode())
        return self.git("rev-parse", "HEAD")

    def group(self, base=None):
        base = base or self.base
        bundle = "part-%s.bundle" % (len(self.plan["groups"]) + 1)
        self.git("bundle", "create", self.work / bundle, base + "..HEAD")
        item = dict(bundle=bundle, base=base, tip=self.git("rev-parse", "HEAD"), tree=self.git("rev-parse", "HEAD^{tree}"))
        self.plan["groups"].append(item)
        return item

    def read(self):
        self.manifest.write_text(json.dumps(self.plan, indent=2) + "\n", encoding="utf-8")
        return series.read_series(str(self.dest), self.manifest)

    def snapshot(self):
        return {p.relative_to(self.dest): p.read_bytes() for p in self.dest.rglob("*") if p.is_file()}

    def test_independent_groups_on_one_file_preserve_metadata_bytes_and_the_destination(self):
        first = self.start.replace("first", "top")
        second = first.replace("top", "best")
        third = second.replace("last", "fin")
        sha1, sha2 = self.commit(first), self.commit(second)
        g1 = self.group()
        self.git("checkout", "-qb", "other", self.base)
        sha3 = self.commit(self.start.replace("last", "fin"))
        g2 = self.group()
        (self.src / self.name).write_bytes(third.encode())
        self.git("add", ".")
        g2["tree"] = self.git("write-tree")
        (self.dest / self.name).write_bytes(b"uncommitted")
        self.git("add", ".", repo=self.dest)
        (self.dest / self.name).write_bytes(b"more uncommitted")
        before = self.snapshot()
        with mock.patch.dict(os.environ, GIT_DIR=str(self.src / ".git"), GIT_INDEX_FILE=str(self.dest / ".git/index")):
            result = self.read()
        self.assertEqual(self.snapshot(), before)
        self.assertEqual(result, dict(base=self.base, branch="main",
                                      digest=hashlib.sha256(self.manifest.read_bytes()).hexdigest(),
                                      commits=[dict(source=sha, tree=tree, author=self.author, message=self.message,
                                                    date=self.env["GIT_AUTHOR_DATE"],
                                                    files={self.name: (old, new)})
                                               for sha, tree, old, new in [
                                                   (sha1, self.git("rev-parse", sha1 + "^{tree}"), self.start, first),
                                                   (sha2, g1["tree"], first, second),
                                                   (sha3, g2["tree"], second, third)]]))

    def test_private_additions_refuse_instead_of_rewriting_the_reviewed_tree(self):
        self.commit(self.start.replace("first", "introduced-private-value"))
        self.group()
        before = self.snapshot()
        with mock.patch.object(c, "redact_local", side_effect=lambda s: s.replace("introduced-private-value", "filtered")):
            with self.assertRaisesRegex(c.PolicyError, "private text") as stop:
                self.read()
        self.assertNotIn("introduced-private-value", str(stop.exception))
        self.assertEqual(before, self.snapshot())

    def test_author_date_keeps_seconds_and_original_utc_offset(self):
        self.env["GIT_AUTHOR_DATE"] = "1759300200 +0530"
        self.commit("morning")
        self.env["GIT_AUTHOR_DATE"] = "1759300400 -0330"
        self.commit("evening")
        self.group()
        self.assertEqual([row["date"] for row in self.read()["commits"]], ["1759300200 +0530", "1759300400 -0330"])

    def test_empty_and_carriage_return_messages_refuse_the_entire_series(self):
        for i, body in enumerate(("", " \n", "message\r\n", "subject\n\npart\rtwo\n")):
            with self.subTest(body=body), mock.patch.dict(self.plan, groups=[]):
                self.git("checkout", "-qb", f"bad-message-{i}", self.base)
                self.message = body
                self.commit("edit")
                self.group()
                with self.assertRaisesRegex(c.PolicyError, "group 1 commit 1.*message"):
                    self.read()

    def test_pins_must_match_even_when_tip_object_exists_locally(self):
        first = self.commit("one")
        self.commit("two")
        group = self.group()
        before = self.snapshot()
        for field, value in (("tree", "0" * 40), ("tip", first), ("tip", self.base), ("base", first[:10]),
                             ("base", group["tree"]), ("tip", "HEAD"), ("tip", group["tip"] + "^{}")):
            with self.subTest(field=field, value=value), mock.patch.dict(group, {field: value}):
                with self.assertRaisesRegex(c.PolicyError, "group 1"):
                    self.read()
        self.assertEqual(self.snapshot(), before)

    def test_a_later_group_must_start_from_the_pinned_cumulative_tree(self):
        self.commit("part one")
        group = self.group()
        self.commit("part two")
        self.group(group["tip"])
        self.assertEqual(len(self.read()["commits"]), 2)
        group["tree"] = self.plan["groups"][1]["tree"]
        with self.assertRaisesRegex(c.PolicyError, "group 1.*tree"):
            self.read()

    def test_overlapping_hunks_refuse_at_the_second_group(self):
        self.commit("part one")
        self.group()
        self.git("checkout", "-qb", "other", self.base)
        self.commit("part two")
        self.group()
        with self.assertRaisesRegex(c.PolicyError, "group 2.*commit 1"):
            self.read()

    def test_attribute_and_hook_paths_are_refused_at_any_depth(self):
        before = self.snapshot()
        for i, name in enumerate((".gitattributes", ".githooks/check", "sub/.GitAttributes", "sub/.GitHooks/check")):
            self.git("checkout", "-qb", f"change-{i}", self.base)
            path = self.src / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("# reviewed separately\n")
            self.commit()
            group = self.group()
            with self.subTest(name=name), self.assertRaisesRegex(c.PolicyError, r"group 1 commit 1.*\.git"):
                self.read()
            self.assertEqual(self.snapshot(), before)
            self.plan["groups"].clear()
            (self.work / group["bundle"]).unlink()

    def test_rejects_unsupported_edits(self):
        target = self.src / self.name
        for kind in ("executable", "binary", "non-utf8", "mode", "symlink", "delete", "rename", "path"):
            with self.subTest(kind=kind):
                self.git("checkout", "-qb", kind, self.base)
                if kind == "executable":
                    (self.src / "extra").write_text("new")
                    (self.src / "extra").chmod(0o755)
                elif kind == "path":
                    (self.src / "unsafe\nfile").write_bytes(b"new")
                elif kind == "binary":
                    target.write_bytes(b"binary\x00data")
                elif kind == "non-utf8":
                    target.write_bytes(b"invalid\xff")
                elif kind == "mode":
                    target.chmod(0o755)
                elif kind == "rename":
                    target.rename(self.src / "renamed")
                else:
                    target.unlink()
                    if kind == "symlink":
                        target.symlink_to("elsewhere")
                self.commit()
                self.group()
                with self.assertRaisesRegex(c.PolicyError, "group 1.*commit 1"):
                    self.read()
                self.plan["groups"].clear()
                (self.work / "part-1.bundle").unlink()

    def test_merge_and_nonancestor_ranges_refuse_before_returning_any_edits(self):
        first = self.commit("one")
        self.git("checkout", "-qb", "second", self.base)
        second = self.commit("two")
        merge = self.git("commit-tree", "HEAD^{tree}", "-p", first, "-p", second, "-m", "merge")
        self.git("update-ref", "HEAD", merge)
        group = self.group()
        for base in (self.base, first):
            group["base"] = base
            with self.subTest(base=base), self.assertRaisesRegex(c.PolicyError, "group 1 commit .*linear"):
                self.read()

    def test_bounds_prevent_reading_an_oversized_bundle_or_replaying_a_partial_range(self):
        self.commit("one")
        self.commit("two")
        group = self.group()
        with mock.patch.object(series, "_MAX_COMMITS", 1), self.assertRaisesRegex(c.PolicyError, "group 1.*range"):
            self.read()
        with (self.work / group["bundle"]).open("ab") as bundle:
            bundle.truncate(256 * 1024 * 1024 + 1)
        with self.assertRaisesRegex(c.PolicyError, "group 1.*file"):
            self.read()

    def test_bundles_must_be_regular_files_beside_the_manifest(self):
        self.commit("edit")
        g = self.group()
        link = self.work / "link.bundle"
        link.symlink_to(g["bundle"])
        for name in ("../part-1.bundle", "./part-1.bundle", "https://example.invalid/x", "link.bundle",
                     str(self.work / g["bundle"]), "--stdin", "absent", "sub\\part-1.bundle"):
            g["bundle"] = name
            with self.subTest(name=name), self.assertRaisesRegex(c.PolicyError, "group 1"):
                self.read()

    def test_strict_manifest_and_short_branch(self):
        self.commit("edit")
        self.group()
        for bad in (dict(base=self.base[:8]), dict(base="HEAD"), dict(base=self.plan["groups"][0]["tree"]),
                    dict(branch="refs/heads/main"), dict(branch="@{-1}"), dict(branch="--all"), dict(branch=""),
                    dict(branch="HEAD"), dict(branch="@"), dict(groups=[]), dict(groups=[None]), dict(extra="unknown")):
            with self.subTest(bad=bad), mock.patch.dict(self.plan, bad), self.assertRaises(c.PolicyError):
                self.read()
        duplicate = b'{"branch":"ignored", ' + json.dumps(self.plan).encode()[1:]
        for body in (b"{}", b"[]", b"\xff", duplicate, b"null"):
            self.manifest.write_bytes(body)
            with self.subTest(body=body), self.assertRaises(c.PolicyError):
                series.read_series(self.dest, self.manifest)
