"""T-0709 (Frontier 09, first slice): a big task splits along the code's seams into child tasks, and only a capsule
comes back up."""
import json
import os
import subprocess

from helpers import ForemanTestCase, read_text

from sampo import core as c

CLUSTERS = {"a": ["alpha_core.py", "alpha_view.py", "alpha_store.py"],
            "b": ["beta_core.py", "beta_view.py", "beta_store.py"]}


class Base(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        for k, files in CLUSTERS.items():
            for f in files:  # each file names the others in its cluster: the code graph's 'uses' edges
                others = " ".join(os.path.splitext(o)[0] for o in files if o != f)
                self.write(f, f"# uses {others}\nX = 1\n")
        self.git("add", "-A")
        self.git("commit", "-qm", "base")
        for k, files in CLUSTERS.items():  # and they change together
            for f in files:
                self.write(f, read_text(os.path.join(self.repo, f)) + f"# {k}\n")
            self.git("commit", "-qam", f"cluster {k}")
        self.fm("task", "new", "Rework everything", "--type", "FEATURE", "--tier", "L", "--scope", "*.py",
                "--ac", "all fine :: true")

    def write(self, rel, text):
        with open(os.path.join(self.repo, rel), "w") as f:
            f.write(text)

    def git(self, *a):
        subprocess.run(["git", "-C", self.repo, *a], check=True, capture_output=True)


class Split(Base):
    def test_strict_children_need_their_own_outcome_at_plan_dispatch_and_close(self):
        from sampo import cli, serve
        p = c.find_project(self.repo)
        c.write_atomic(os.path.join(p.dir, "run.require-proof"), "1")
        data = json.loads(self.fm("task", "split", "T-0001", "--parts", "2", "--json").stdout)
        b = c.find_brief(p, data["children"][0]["id"])
        self.assertTrue(any("child-specific" in g for g in c.plan_gaps(b, root=self.repo)))
        self.assertFalse(serve._contract_ok(b, "worker"))
        with self.assertRaisesRegex(c.PolicyError, "child-specific"):
            cli._proof_required(p, b)
        # A renamed no-op and a second generic parent check still prove nothing about this part.
        b.add_ac("the child's work is present", "true")
        b.add_ac("the parent's check 2 still passes", "python3 -m unittest test_unrelated")
        b.add_ac("same command with a different name", "python3 -m unittest test_unrelated")
        self.assertFalse(serve._contract_ok(b, "worker"))
        name = b.meta["scope"][0]
        b.add_ac(f"{name} exports the new value", f"grep -q '^X = 2$' {name}")
        self.assertFalse(any("child-specific" in g for g in c.plan_gaps(b, root=self.repo)))
        self.assertTrue(serve._contract_ok(b, "worker"))
        self.assertFalse(serve._contract_ok(b, ""))
        self.assertEqual(len(b.acceptance()), 5, "keep the original parent regression checks")

    def test_coupled_files_stay_together_and_the_parent_waits_for_its_children(self):
        data = json.loads(self.fm("task", "split", "T-0001", "--parts", "2", "--json").stdout)
        parts = [set(x["files"]) for x in data["children"]]
        self.assertIn(set(CLUSTERS["a"]), parts)
        self.assertIn(set(CLUSTERS["b"]), parts)
        p = c.find_project(self.repo)
        kids = [b for b in c.load_briefs(p) if b.meta.get("parent") == "T-0001"]
        self.assertEqual(len(kids), 2)
        self.assertTrue(all(set(k.meta.get("scope") or []) in parts for k in kids))
        r = self.fm("task", "done", "T-0001", check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn(kids[0].id, r.stdout + r.stderr)

    def test_no_run_starts_a_split_parent_beside_its_open_parts_and_the_last_close_frees_it(self):  # T-7150
        from sampo import serve
        self.fm("task", "split", "T-0001", "--parts", "2")
        p = c.find_project(self.repo)
        self.assertEqual(serve._batch(p, c.find_brief(p, "T-0001"), {}, 1), [], "the serial run passes the parent over")
        queue = [b.id for b in c.order_queue(c.load_briefs(p))[0]]
        self.assertEqual(queue[-1], "T-0001", queue)
        for kid in [b for b in c.load_briefs(p) if b.meta.get("parent") == "T-0001"]:
            self.assertTrue(c.open_deps(c.find_brief(p, "T-0001"), {b.id: b for b in c.load_briefs(p)}))
            self.fm("task", "drop", kid.id, "not needed")
        self.assertEqual([b.id for b in serve._batch(p, c.find_brief(p, "T-0001"), {}, 1)], ["T-0001"])


class PartFoldedIntoItsParent(Base):  # T-7150 review
    def test_a_part_folded_into_its_parent_holds_the_parent_no_more(self):
        from sampo import serve
        self.fm("task", "split", "T-0001", "--parts", "2")
        p = c.find_project(self.repo)
        kids = [b.id for b in c.load_briefs(p) if b.meta.get("parent") == "T-0001"]
        self.fm("task", "drop", kids[0], "folded into T-0001")
        briefs = c.load_briefs(p)
        by = {b.id: b for b in briefs}
        self.assertEqual(c.open_deps(by["T-0001"], by), kids[1:], "the open part still holds it, the folded one does not")
        self.assertEqual(c.order_queue(briefs)[1], [], "and it is no cycle")
        self.fm("task", "drop", kids[1], "not needed")
        self.assertEqual([b.id for b in serve._batch(p, c.find_brief(p, "T-0001"), {}, 1)], ["T-0001"])
        b = c.find_brief(p, "T-0001")
        b.meta["depends_on"] = ["T-0001"]
        self.assertEqual(c.open_deps(b, {b.id: b}), ["T-0001"], "a task told to wait on itself is a cycle still")


class ChildrenCover(Base):  # T-8994: children must cover every file the parent names

    def kids(self):
        return [b for b in c.load_briefs(c.find_project(self.repo)) if b.meta.get("parent") == "T-0001"]

    def test_children_cover_a_split_that_leaves_a_scope_file_uncovered_is_refused(self):
        files = CLUSTERS["a"] + CLUSTERS["b"][:2]  # beta_store.py is in the parent's scope, in no part
        r = self.fm("task", "split", "T-0001", "--parts", "2", "--files", *files, check=False)
        self.assertNotEqual(r.returncode, 0, r.stdout)
        self.assertIn("beta_store.py", r.stdout + r.stderr, "the refusal names the uncovered file")
        self.assertEqual(self.kids(), [], "a refused split makes no child")

    def test_children_cover_a_dry_run_is_refused_too(self):
        r = self.fm("task", "split", "T-0001", "--parts", "2", "--dry-run", "--files", *CLUSTERS["a"], check=False)
        self.assertNotEqual(r.returncode, 0, r.stdout)
        self.assertIn("beta_core.py", r.stdout + r.stderr)

    def test_children_cover_a_file_the_request_names_counts_as_the_parents(self):
        self.fm("task", "new", "Cites a file", "--type", "FEATURE", "--tier", "L", "--ac", "all fine :: true",
                "--raw", "change alpha_core.py and beta_core.py together")
        r = self.fm("task", "split", "T-0002", "--parts", "2", "--files", *CLUSTERS["a"], check=False)
        self.assertNotEqual(r.returncode, 0, r.stdout)
        self.assertIn("beta_core.py", r.stdout + r.stderr, "a path the request cites is named by the parent")

    def test_children_cover_a_full_cover_is_not_refused(self):
        r = self.fm("task", "split", "T-0001", "--parts", "2", "--files", *(CLUSTERS["a"] + CLUSTERS["b"]),
                    check=False)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(len(self.kids()), 2)

    def test_children_cover_a_split_whose_file_list_cannot_be_read_is_refused(self):  # T-8994: no list, no cover
        import types
        from unittest import mock
        from sampo import cli, split
        p = c.find_project(self.repo)
        args = types.SimpleNamespace(id="T-0001", files=list(CLUSTERS["a"]), parts=2, dry_run=False)
        with mock.patch.object(c, "_git", return_value=None), self.assertRaises(cli.UsageError):
            split.task_split(p, args)
        self.assertEqual(self.kids(), [], "a refused split makes no child")


class ParentAllPartsClosed(Base):  # T-3954 (T-6708): a parent whose parts all closed is named ready by next
    def _archived_split(self, other="done"):
        self.fm("task", "split", "T-0001", "--parts", "2")
        p = c.find_project(self.repo)
        kids = [b for b in c.load_briefs(p) if b.meta.get("parent") == "T-0001"]
        self.assertEqual(len(kids), 2)
        archive = os.path.join(p.dir, "archive", "2026-09")
        os.makedirs(archive)
        for i, child in enumerate(kids):
            child.meta["status"] = "done" if i == 0 else other
            c.save_brief(p, child)
            if i == 0 or other == "done":
                dest = os.path.join(archive, os.path.basename(child.path))
                os.rename(child.path, dest)
                child.path = dest
        return p, kids

    def test_an_archived_done_part_counts_beside_a_live_drop(self):
        p, kids = self._archived_split("dropped")
        nxt = self.fm("next", check=False).stdout
        self.assertIn("parent ready", nxt)
        for child in kids:
            self.assertIn(child.id, nxt)
        self.assertEqual(c.find_brief(p, "T-0001").status, "planned")

    def test_all_archived_parts_are_counted_without_reading_unrelated_bodies(self):
        from unittest import mock
        p, kids = self._archived_split()
        self.assertIn("parent ready", self.fm("next", check=False).stdout)
        extra = os.path.join(os.path.dirname(kids[0].path), "T-9999-unrelated.md")
        with open(extra, "w") as f:
            f.write("unrelated")
        c.load_briefs(p)
        c._BRIEF_MEMO.clear()
        briefs = c.load_briefs(p)
        paths = []
        read = c._read_brief

        def observe(path, *a, **kw):
            paths.append(path)
            return read(path, *a, **kw)
        with mock.patch.object(c, "_read_brief", observe):
            ready = c.ready_parents(briefs, p)
        self.assertEqual([(b.id, set(ids)) for b, ids in ready], [("T-0001", {k.id for k in kids})])
        self.assertCountEqual(paths, [k.path for k in kids], "no reread of warm parent bodies or other archive files")

    def test_a_missing_or_invalid_split_part_cannot_hide_behind_a_live_done_part(self):
        p, kids = self._archived_split()
        child = kids[0]
        os.rename(kids[1].path, os.path.join(p.dir, "tasks", os.path.basename(kids[1].path)))
        os.unlink(child.path)
        self.assertNotIn("parent ready", self.fm("next", check=False).stdout)
        briefs = c.load_briefs(p)
        with open(child.path, "w") as f:
            f.write("malformed")
        self.assertEqual(c.ready_parents(briefs, p), [])
        for changes in ({"parent": "T-0009"}, {"status": "active"}, {"id": "T-9999"}):
            wrong = child.copy()
            wrong.meta.update(changes)
            with open(child.path, "w") as f:
                f.write(wrong.render())
            self.assertEqual(c.ready_parents(briefs, p), [])

    def test_archive_probe_avoids_full_path_index_and_checks_only_real_candidates(self):
        from unittest import mock
        p, kids = self._archived_split()
        tasks = os.path.join(p.dir, "tasks")
        with mock.patch.object(c, "brief_paths", side_effect=AssertionError("full path rebuild")), \
                mock.patch.object(os, "listdir", wraps=os.listdir) as listing:
            self.assertEqual(list(c._archived_parts(p, {"T-9999"})), [])
            self.assertNotIn(mock.call(tasks), listing.call_args_list)
            want = {b.id for b in kids}
            self.assertEqual({x.id for x in c._archived_parts(p, want)}, want)
            with open(os.path.join(tasks, kids[0].id + ".md"), "wb") as f:
                f.write(b"\xff")
            self.assertEqual([x.id for x in c._archived_parts(p, want)], [kids[1].id])
            self.assertEqual(len(want), 2)

    def test_a_superseded_copy_or_ambiguous_archive_never_proves_a_part(self):
        p, kids = self._archived_split()
        briefs = c.load_briefs(p)
        path = kids[0].path
        duplicate = os.path.join(os.path.dirname(path), f"{kids[0].id}-copy.md")
        with open(duplicate, "w") as f:
            f.write(kids[0].render())
        self.assertFalse(c.ready_parents(briefs, p))
        os.rename(duplicate, os.path.join(p.dir, "tasks", os.path.basename(path)))
        self.assertFalse(c.ready_parents(briefs, p), "an unlisted live version shadows the archive")
        briefs[0].set_section("Log", "")
        briefs[0].meta["depends_on"] = [k.id for k in kids]
        self.assertFalse(c.ready_parents(briefs, p), "ordinary dependencies never make a split parent")

    def test_a_parent_whose_parts_all_closed_is_named_ready_by_next(self):
        # T-3954: nothing owned the moment a parent's parts all closed: next must name it ready (the land closes it)
        self.fm("task", "split", "T-0001", "--parts", "2")
        kids = [b for b in c.load_briefs(c.find_project(self.repo)) if b.meta.get("parent") == "T-0001"]
        self.assertEqual(len(kids), 2)
        for kid in kids:
            f = sorted(kid.meta["scope"])[0]
            self.fm("focus", kid.id)
            self.write(f, "X = 3\n")
            self.fm("task", "finish", kid.id, "--audit", "self", "--run", "true", "--commit", f"Part {kid.id}")
        kids = [b for b in c.load_briefs(c.find_project(self.repo)) if b.meta.get("parent") == "T-0001"]
        self.assertTrue(all(k.status in c.CLOSED for k in kids), "every part is closed")
        nxt = self.fm("next", check=False).stdout
        self.assertIn("parent ready", nxt, "a parent whose parts all closed is named ready by next")
        self.assertIn("sampo focus T-0001", nxt)
        p = c.find_project(self.repo)
        for closed, ready in (("", []), ("a" * 40, ["T-0001"])):  # its pieces lie on big/ID: only its own close lands them
            b = c.find_brief(p, "T-0001")
            b.meta.update(tier="XL", big_closed=closed)
            c.save_brief(p, b)
            self.assertEqual([x.id for x, _ in c.ready_parents(c.load_briefs(p), p)], ready, "a big task is ready after big close")

    def test_the_pass_that_closes_the_last_part_closes_the_parent_and_a_refused_one_stays_open(self):  # T-10143
        from unittest import mock
        from sampo import train
        p = c.find_project(self.repo)
        parent = c.find_brief(p, "T-0001")
        parts = [mock.Mock(id=t, status="done") for t in ("T-0002", "T-0003")]
        for code, want in ((0, ([("T-0001", "Rework everything — its parts T-0002, T-0003 are done")], [])), (1, None)):
            with mock.patch.object(c, "ready_parents", side_effect=lambda *a: [(parent, ["T-0002", "T-0003"])]), \
                    mock.patch.object(c, "load_briefs", return_value=parts), \
                    mock.patch.object(train, "_sampo", return_value=(code, "", "sampo: T-0001 can't be marked done")) as run:
                got = train.close_ready_parents(p, ["T-0003"])
                self.assertEqual(run.call_count, 1, "one try per pass")
                self.assertEqual(run.call_args.args[0][:3], ["task", "finish", "T-0001"])
                self.assertEqual(train.close_ready_parents(p, ["T-0009"]), ([], []), "none of its parts closed in this pass")
                self.assertEqual(run.call_count, 1)
            if want:
                self.assertEqual(got, want)
            else:
                self.assertEqual(got[0], [])
                self.assertIn("can't be marked done", got[1][0][1])

    def test_a_parent_with_a_dropped_part_a_held_checkout_or_another_closer_is_never_closed_by_the_land(self):  # T-10143 review
        from unittest import mock
        from sampo import train
        p, kids = self._archived_split("dropped")
        with mock.patch.object(train, "_sampo", return_value=(0, "", "")) as run:
            lines, left = train.close_ready_parents(p, [kids[0].id])
            self.assertEqual((lines, [t for t, _ in left], run.call_count), ([], ["T-0001"], 0), "the parent stays open")
            self.assertIn(f"{kids[1].id} was dropped, not done", left[0][1])
            self.assertNotIn(kids[0].id, left[0][1])
            kids[1].meta["status"] = "done"
            c.save_brief(p, kids[1])
            with mock.patch.object(train, "held_by_active", return_value="T-9 is active in the main checkout") as held:
                self.assertIn("T-9 is active", train.close_ready_parents(p, [kids[0].id])[1][0][1])
            self.assertEqual(held.call_args.kwargs, {"ids": ["T-0001"]})
            with c.lock(os.path.join(p.dir, "closing", "1"), timeout=0):
                self.assertIn(train.CLOSING_ELSEWHERE, train.close_ready_parents(p, [kids[0].id])[1][0][1])
            self.assertEqual(run.call_count, 0, "no finish was started for any of the three")
            self.assertEqual([t for t, _ in train.close_ready_parents(p, [kids[0].id])[0]], ["T-0001"], "nothing in the way")
            audit = run.call_args.args[0][-1]
        self.assertTrue(audit.startswith("every part is done: ") and all(k.id in audit for k in kids), audit)

    def test_the_parent_is_really_done_after_its_last_part_closed(self):  # T-10143: the real finish, nothing stubbed
        from sampo import train
        self.fm("task", "set", "T-0001", "tier=S")
        self.fm("task", "split", "T-0001", "--parts", "2")
        p = c.find_project(self.repo)
        kids = [b for b in c.load_briefs(p) if b.meta.get("parent") == "T-0001"]
        for kid in kids:
            self.fm("focus", kid.id)
            self.write(sorted(kid.meta["scope"])[0], "X = 3\n")
            self.fm("task", "finish", kid.id, "--audit", "self", "--run", "true", "--commit", f"Part {kid.id}")
        lines, left = train.close_ready_parents(p, [kids[-1].id])
        self.assertEqual(([t for t, _ in lines], left), (["T-0001"], []))
        self.assertEqual(c.find_brief(p, "T-0001").status, "done")

    def test_a_parent_with_one_part_dropped_and_the_rest_done_is_named_ready(self):  # T-6708 review: dropped counts as closed
        self.fm("task", "split", "T-0001", "--parts", "2")
        kids = [b for b in c.load_briefs(c.find_project(self.repo)) if b.meta.get("parent") == "T-0001"]
        self.assertEqual(len(kids), 2)
        self.fm("task", "drop", kids[0].id, "superseded by the other part")  # T-10300: drop is the verb that drops (set refuses it)
        kid = kids[1]
        f = sorted(kid.meta["scope"])[0]
        self.fm("focus", kid.id)
        self.write(f, "X = 4\n")
        self.fm("task", "finish", kid.id, "--audit", "self", "--run", "true", "--commit", f"Part {kid.id}")
        nxt = self.fm("next", check=False).stdout
        self.assertIn("parent ready", nxt, "a parent whose other part was dropped is still named ready by next")
        self.assertIn("sampo focus T-0001", nxt)


class Capsule(Base):
    def test_a_finished_child_returns_a_bounded_capsule(self):
        self.fm("task", "split", "T-0001", "--parts", "2")
        kid = next(b for b in c.load_briefs(c.find_project(self.repo)) if b.meta.get("parent") == "T-0001")
        f = sorted(kid.meta["scope"])[0]
        self.fm("focus", kid.id)
        self.write(f, "X = 2\n")
        self.fm("task", "finish", kid.id, "--audit", "self", "--run", "true", "--commit", "Part one")
        out = self.fm("task", "capsule", kid.id).stdout
        self.assertLessEqual(len(out.strip().splitlines()), 15)
        self.assertIn(f, out)
        self.assertIn("done", out)
        self.assertIn("verif", out.lower())
