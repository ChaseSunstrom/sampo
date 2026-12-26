"""K04 (recurrence batch 6): the instruction stack is versioned, and one command puts a version back. The tests use
temp files only: the user's own CLAUDE.md and memory are never read or written here.

Review hardening (T-14456, security review): a version names each file's real path and its project; a version whose
bytes do not hash to the recorded sha is refused; the store and its objects folder are not symlinks; the user-only
apply is refused to an agent whether it is confined or not."""
import json
import os

from helpers import ForemanTestCase

import fmguard as g
from sampo import instructions


class InstructionVersions(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.dir = os.path.join(self.tmp, "stack")
        os.makedirs(self.dir)
        self.files = {"rules": os.path.join(self.dir, "sampo.md"), "claude": os.path.join(self.dir, "CLAUDE.md")}
        self.write("rules", "# rules v1\n")
        self.write("claude", "# how to think v1\n")
        self.store = os.path.join(self.tmp, "store")

    def write(self, name, text):
        with open(self.files[name], "w", encoding="utf-8") as f:
            f.write(text)

    def read(self, name):
        with open(self.files[name], encoding="utf-8") as f:
            return f.read()

    def test_a_changed_file_is_a_new_version_and_an_unchanged_stack_is_not(self):
        v1 = instructions.snapshot(self.store, self.files, project="alpha")
        self.assertIsNotNone(v1)
        self.assertIsNone(instructions.snapshot(self.store, self.files, project="alpha"), "nothing changed: no version")
        self.write("rules", "# rules v2\n")
        v2 = instructions.snapshot(self.store, self.files, project="alpha")
        vs = instructions.versions(self.store)
        self.assertEqual([v["id"] for v in vs], [v2["id"], v1["id"]], "newest first")
        self.assertEqual(sorted(vs[1]["files"]), ["claude", "rules"])
        self.assertEqual(vs[1]["project"], "alpha", "a version says which project it came from")
        self.assertEqual(vs[1]["paths"]["rules"], self.files["rules"], "and each file's real path")

    def test_revert_dry_run_shows_the_diff_and_writes_nothing_until_applied(self):
        v1 = instructions.snapshot(self.store, self.files, project="alpha")
        self.write("rules", "# rules v2\n")
        entries = instructions.revert(self.store, v1["id"], self.files)
        self.assertEqual([(e["key"], e["status"]) for e in entries], [("rules", "changed")])
        self.assertIn("-# rules v2", entries[0]["diff"], "the dry run shows the change, line by line")
        self.assertIn("+# rules v1", entries[0]["diff"])
        self.assertEqual(self.read("rules"), "# rules v2\n", "a dry run writes nothing")
        self.assertEqual(len(instructions.versions(self.store)), 1, "and takes no version")
        instructions.revert(self.store, v1["id"], self.files, apply=True, project="alpha")
        self.assertEqual(self.read("rules"), "# rules v1\n")
        self.assertEqual(self.read("claude"), "# how to think v1\n", "an unchanged file is left alone")
        self.assertEqual(len(instructions.versions(self.store)), 2, "the apply first takes a version of what it replaces")

    def test_a_revert_writes_through_a_symlinked_file_and_keeps_the_link(self):  # T-14456: CLAUDE.md can link into dotfiles
        v1 = instructions.snapshot(self.store, self.files, project="alpha")
        dotfiles = os.path.join(self.tmp, "dotfiles", "CLAUDE.md")
        os.makedirs(os.path.dirname(dotfiles))
        with open(dotfiles, "w", encoding="utf-8") as f:
            f.write("# how to think v2\n")
        os.remove(self.files["claude"])
        os.symlink(dotfiles, self.files["claude"])
        instructions.revert(self.store, v1["id"], self.files, apply=True, project="alpha")
        self.assertTrue(os.path.islink(self.files["claude"]), "the link stays")
        with open(dotfiles, encoding="utf-8") as f:
            self.assertEqual(f.read(), "# how to think v1\n", "the file it links to is the one reverted")

    def test_a_history_line_that_is_valid_json_but_not_a_version_is_skipped(self):  # T-14456: no traceback in the log
        v1 = instructions.snapshot(self.store, self.files, project="alpha")
        with open(os.path.join(self.store, "versions.jsonl"), "a", encoding="utf-8") as f:
            f.write("1\n")
        self.assertEqual([v["id"] for v in instructions.versions(self.store)], [v1["id"]])

    def test_a_file_missing_from_the_version_is_left_alone_by_revert(self):
        v1 = instructions.snapshot(self.store, {"rules": self.files["rules"]}, project="alpha")  # CLAUDE.md not in it
        self.write("claude", "# how to think v2\n")
        self.assertEqual(instructions.revert(self.store, v1["id"], self.files, apply=True, project="alpha"), [],
                         "rules matches the version")
        self.assertEqual(self.read("claude"), "# how to think v2\n", "a file the version never held is not reverted")

    def test_an_unknown_version_is_refused(self):
        instructions.snapshot(self.store, self.files, project="alpha")
        with self.assertRaises(KeyError):
            instructions.revert(self.store, "nope", self.files)

    def test_another_projects_memory_is_never_written_into_this_one(self):
        mem_a = os.path.join(self.dir, "a-MEMORY.md")
        mem_b = os.path.join(self.dir, "b-MEMORY.md")
        with open(mem_a, "w", encoding="utf-8") as f:
            f.write("alpha memory\n")
        with open(mem_b, "w", encoding="utf-8") as f:
            f.write("beta memory\n")
        v = instructions.snapshot(self.store, {"memory:alpha": mem_a}, project="alpha")
        with open(mem_a, "w", encoding="utf-8") as f:
            f.write("alpha memory changed\n")
        entries = instructions.revert(self.store, v["id"], {"memory:beta": mem_b}, apply=True, project="beta")
        self.assertEqual(entries, [], "a key of another project is not this project's file")
        with open(mem_b, encoding="utf-8") as f:
            self.assertEqual(f.read(), "beta memory\n")

    def test_a_same_key_at_another_path_is_refused_not_written(self):
        v = instructions.snapshot(self.store, self.files, project="alpha")
        other = os.path.join(self.dir, "elsewhere.md")
        with open(other, "w", encoding="utf-8") as f:
            f.write("elsewhere\n")
        entries = instructions.revert(self.store, v["id"], {"rules": other, "claude": self.files["claude"]},
                                      apply=True, project="alpha")
        self.assertEqual([(e["key"], e["status"]) for e in entries], [("rules", "refused")])
        with open(other, encoding="utf-8") as f:
            self.assertEqual(f.read(), "elsewhere\n", "a path that is not the recorded one is never written")

    def test_a_tampered_object_is_refused_and_nothing_is_written(self):
        v = instructions.snapshot(self.store, self.files, project="alpha")
        self.write("rules", "# rules v2\n")
        with open(os.path.join(self.store, "objects", v["files"]["rules"]), "w", encoding="utf-8") as f:
            f.write("forged\n")
        with self.assertRaises(ValueError):
            instructions.revert(self.store, v["id"], self.files, apply=True, project="alpha")
        self.assertEqual(self.read("rules"), "# rules v2\n")

    def test_a_version_whose_sha_is_not_a_sha_is_refused(self):
        os.makedirs(self.store)
        bad = {"id": "bad1", "at": "x", "project": "alpha", "files": {"rules": "../../etc/passwd"},
               "paths": {"rules": self.files["rules"]}}
        with open(os.path.join(self.store, "versions.jsonl"), "w", encoding="utf-8") as f:
            f.write(json.dumps(bad) + "\n")
        with self.assertRaises(ValueError):
            instructions.revert(self.store, "bad1", self.files)

    def test_a_symlinked_object_is_not_followed(self):
        v = instructions.snapshot(self.store, self.files, project="alpha")
        target = os.path.join(self.dir, "decoy.md")
        with open(target, "w", encoding="utf-8") as f:
            f.write("# rules v1\n")
        obj = os.path.join(self.store, "objects", v["files"]["rules"])
        os.remove(obj)
        os.symlink(target, obj)
        self.write("rules", "# rules v2\n")
        with self.assertRaises((OSError, ValueError)):
            instructions.revert(self.store, v["id"], self.files)

    def test_a_symlinked_store_is_refused_for_a_revert_too(self):
        v = instructions.snapshot(self.store, self.files, project="alpha")
        link = os.path.join(self.tmp, "link-store")
        os.symlink(self.store, link)
        with self.assertRaises(ValueError):
            instructions.revert(link, v["id"], self.files)

    def test_a_symlinked_store_is_refused_for_a_snapshot(self):
        real = os.path.join(self.tmp, "real-store")
        os.makedirs(real)
        link = os.path.join(self.tmp, "link-store")
        os.symlink(real, link)
        with self.assertRaises(ValueError):
            instructions.snapshot(link, self.files, project="alpha")


class InstructionsVerb(ForemanTestCase):  # K04: the verb reads a fake CLAUDE_CONFIG_DIR, never the user's own ~/.claude
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.cc = os.path.join(self.tmp, "cc")
        os.makedirs(self.cc)
        with open(os.path.join(self.cc, "CLAUDE.md"), "w", encoding="utf-8") as f:
            f.write("# how to think\n")
        self.env = {"CLAUDE_CONFIG_DIR": self.cc}

    def test_log_with_no_versions_says_so(self):
        self.assertIn("No instruction versions yet", self.fm("instructions", "log", env=self.env).stdout)

    def test_snap_takes_one_version_then_log_lists_it_and_a_second_snap_adds_nothing(self):
        self.assertIn("Version", self.fm("instructions", "snap", env=self.env).stdout)
        self.assertIn("No change", self.fm("instructions", "snap", env=self.env).stdout)
        self.assertIn("claude", self.fm("instructions", "log", env=self.env).stdout)

    def test_revert_of_an_unknown_version_is_refused_and_writes_nothing(self):
        r = self.fm("instructions", "revert", "nope", env=self.env, check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("no instruction version", r.stdout + r.stderr)


class RevertApplyIsUsersToRun(ForemanTestCase):  # the guard: --apply puts older rules, CLAUDE.md and memory back
    def check(self, cmd, confine=None):
        ctx = g.Ctx(cwd=self.tmp, project_root=self.tmp, home=self.tmp, foreman_home=os.path.join(self.tmp, "fh"),
                    scratch=[], confine=confine)
        return g.check("Bash", {"command": cmd}, ctx)

    def test_apply_is_refused_for_an_unconfined_agent(self):
        self.assertIsNotNone(self.check("sampo instructions revert ID --apply"))

    def test_apply_is_refused_for_a_confined_agent(self):
        self.assertIsNotNone(self.check("sampo instructions revert ID --apply", confine=(self.tmp, self.tmp)))

    def test_an_abbreviated_apply_is_refused_too(self):
        self.assertIsNotNone(self.check("sampo instructions revert ID --app"))

    def test_the_dry_run_and_the_log_are_not_refused(self):
        self.assertIsNone(self.check("sampo instructions revert ID"))
        self.assertIsNone(self.check("sampo instructions log"))
