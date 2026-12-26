"""fm docs: markdown that drifted from the repo (missing paths, npm/make commands that don't exist)."""
import json
import os
import subprocess

from helpers import ForemanTestCase

from test_prove import cli, write

from sampo import docs


class _Repo(ForemanTestCase):
    """The fixture repo with drift in it, and kinds(); no tests of its own (T-3815), so TaskDocsDrift shares it without
    rerunning DocsDrift's tests."""
    def setUp(self):
        super().setUp()
        files = {
            "src/app.py": "x = 1\n",
            "package.json": json.dumps({"scripts": {"test": "jest"}}),
            "Makefile": "test:\n\tpytest\n",
            ".gitignore": "local/\nnode_modules/\n",
            "README.md": "Run `src/app.py` or `src/gone.py`; build with `npm run build`, test with `npm run test`.\n"
                         "```\nsrc/in-a-code-block.py\n```\n`local/notes.md` is machine-specific.\n",
            "docs/guide.md": "See `../README.md`, `docs/setup.md`, `./install.md`, `STATE.md`, `org/repo`, "
                             "`foreman/build` and `make deploy`.\n",
            "node_modules/pkg/README.md": "`missing/everywhere.js`\n",
        }
        for rel, text in files.items():
            path = os.path.join(self.repo, rel)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w") as f:
                f.write(text)

    def kinds(self, findings):
        return sorted((f["file"], f["kind"], f["detail"]) for f in findings)

    def append(self, rel, text):
        with open(os.path.join(self.repo, rel), "a") as f:
            f.write(text)

    def commit_all(self, msg="base"):
        subprocess.run(["git", "-C", self.repo, "add", "-A"], check=True)
        subprocess.run(["git", "-C", self.repo, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", msg],
                       check=True)


class DocsDrift(_Repo):
    def test_scan_reports_drift_only(self):
        found = self.kinds(docs.scan(self.repo))
        self.assertEqual(found, [
            ("README.md", "command", "npm run build"),
            ("README.md", "path", "src/gone.py"),
            ("docs/guide.md", "command", "make deploy"),
            ("docs/guide.md", "path", "./install.md"),
            ("docs/guide.md", "path", "docs/setup.md"),
        ])  # bare names, other repos and branch names aren't repo paths: never reported

    def test_a_folder_holding_only_ignored_files_is_not_a_repo_path(self):
        # Claude Code drops .claude/scheduled_tasks.lock (ignored) into repos; `.claude/…` in docs means the user's
        os.makedirs(os.path.join(self.repo, ".claude"))
        open(os.path.join(self.repo, ".claude", "scheduled_tasks.lock"), "w").close()
        with open(os.path.join(self.repo, ".git", "info", "exclude"), "a") as f:
            f.write("**/.claude/scheduled_tasks.lock\n")
        with open(os.path.join(self.repo, "SETUP.md"), "w") as f:
            f.write("Put overrides in `.claude/settings.local.json`; the app is `src/app.py`, not `src/old.py`.\n")
        found = [f["detail"] for f in docs.scan(self.repo) if f["file"] == "SETUP.md"]
        self.assertEqual(found, ["src/old.py"])

    def test_ignored_markdown_is_not_scanned(self):
        # T-0030: point-in-time notes in ignored folders (Foreman's state/, local/) aren't the repo's docs
        os.makedirs(os.path.join(self.repo, "local"), exist_ok=True)
        with open(os.path.join(self.repo, "local", "notes.md"), "w") as f:
            f.write("Audit note: `src/gone-long-ago.py:12` was the bug.\n")
        self.assertNotIn("local/notes.md", {f["file"] for f in docs.scan(self.repo)})

    def test_stack_cards_and_changelogs_name_other_trees(self):
        # T-1817: a card's paths are the detected project's (./gradlew); a changelog's, files as they were then
        os.makedirs(os.path.join(self.repo, "cards"), exist_ok=True)
        with open(os.path.join(self.repo, "cards", "gradle.md"), "w") as f:
            f.write("---\nname: gradle\ndetect: [file:gradlew]\n---\nRun `./gradlew build`; see `src/gone.py`.\n")
        with open(os.path.join(self.repo, "CHANGELOG.md"), "w") as f:
            f.write("## 1.0\n- `src/removed.py` is gone; `./gradlew` too.\n")
        found = {f["file"] for f in docs.scan(self.repo)}
        self.assertFalse(found & {"cards/gradle.md", "CHANGELOG.md"}, found)
        self.assertIn("README.md", found)  # drift elsewhere still reports

    def test_cli(self):
        p = self.fm("docs", "--json", cwd=self.repo)
        self.assertEqual(len(json.loads(p.stdout)["findings"]), 5)
        self.assertEqual(self.fm("docs", "--strict", cwd=self.repo, check=False).returncode, 1)
        for rel in ("README.md", "docs/guide.md"):
            with open(os.path.join(self.repo, rel), "w") as f:
                f.write("Nothing to check.\n")
        self.assertEqual(self.fm("docs", "--strict", cwd=self.repo).returncode, 0)


class TaskDocsDrift(_Repo):
    """T-0035: a doc's old drift must not hold up the task that touched it; drift it added must."""

    def setUp(self):
        super().setUp()
        subprocess.run(["git", "-C", self.repo, "add", "-A"], check=True)
        subprocess.run(["git", "-C", self.repo, "commit", "-qm", "docs with old drift"], check=True)

    def test_task_docs_old_drift_is_a_note_not_a_blocker(self):
        self.append("README.md", "The app entry point is `src/app.py`.\n")
        blockers, notes = docs.task_docs(self.repo, "README.md")
        self.assertEqual(blockers, [])
        self.assertTrue(any("src/gone.py" in n for n in notes))

    def test_task_docs_drift_the_task_added_still_blocks(self):
        self.append("README.md", "Run `src/never-written.py` next.\n")
        blockers, _ = docs.task_docs(self.repo, "README.md")
        self.assertEqual(len(blockers), 1)
        self.assertIn("src/never-written.py", blockers[0])

    def test_a_missing_named_doc_suggests_the_tracked_path_it_meant(self):
        # T-1995: "rules/foreman.md" for plugin/rules/foreman.md was refused with no hint
        os.makedirs(os.path.join(self.repo, "plugin", "rules"))
        with open(os.path.join(self.repo, "plugin", "rules", "foreman.md"), "w") as f:
            f.write("# Rules\n")
        subprocess.run(["git", "-C", self.repo, "add", "-A"], check=True)
        blockers, _ = docs.task_docs(self.repo, "rules/foreman.md and gone/NOPE.md")
        # T-6026: a path suffix that exactly one touched doc has is that doc (the file is staged, so the task touched it)
        self.assertEqual(blockers, ["docs impact names gone/NOPE.md, which doesn't exist"])
        os.makedirs(os.path.join(self.repo, "mods", "rules"))  # T-2000: several matches are all suggested
        with open(os.path.join(self.repo, "mods", "rules", "foreman.md"), "w") as f:
            f.write("# Rules\n")
        subprocess.run(["git", "-C", self.repo, "add", "-A"], check=True)
        blockers, _ = docs.task_docs(self.repo, "rules/foreman.md")
        self.assertEqual(blockers, ["docs impact names rules/foreman.md, which doesn't exist "
                                    "(one of mods/rules/foreman.md, plugin/rules/foreman.md?)"])

    def test_id_a_pytest_id_names_its_file_and_an_existing_file_is_not_missing(self):
        # T-4148: `tests/test_app.py::App::test_it` read as a missing path; the file before :: is what is checked
        write(self.repo, {"tests/test_app.py": "x = 1\n"})
        self.append("README.md", "Run `tests/test_app.py::App::test_it` and `tests/test_app.py::test_other[param]`; "
                                 "not `tests/test_gone.py::Gone::test_it`.\n")
        details = [f["detail"] for f in docs.scan(self.repo) if f["file"] == "README.md"]
        self.assertNotIn("tests/test_app.py", " ".join(details))
        self.assertIn("tests/test_gone.py::Gone::test_it", details, "a test file that is gone is still drift, as written")
        self.assertEqual(len([d for d in details if "test_gone" in d]), 1, details)
        blockers, _ = docs.task_docs(self.repo, "README.md")
        self.assertEqual([b for b in blockers if "tests/test_app.py" in b], [])
        self.assertEqual(len([b for b in blockers if "tests/test_gone.py" in b]), 1, blockers)

    def test_id_a_bare_doc_name_that_one_tracked_doc_has_is_that_doc(self):
        # T-4148: "docs impact names verification.md, which doesn't exist" (11 refusals) for docs/verification.md
        write(self.repo, {"docs/verification.md": "# Verifying\nSee `src/app.py`.\n"})
        subprocess.run(["git", "-C", self.repo, "add", "-A"], check=True)
        self.append("docs/verification.md", "And `src/never-written.py`.\n")
        blockers, notes = docs.task_docs(self.repo, "verification.md")
        self.assertEqual(len(blockers), 1, blockers)
        self.assertIn("src/never-written.py", blockers[0], "its drift is checked as docs/verification.md's")
        self.assertFalse([b for b in blockers if "doesn't exist" in b], blockers)
        self.assertTrue(any("docs/verification.md" in n for n in notes), notes)  # says which doc it took it for

    def test_id_a_bare_doc_name_two_docs_share_is_still_missing_and_names_both(self):
        write(self.repo, {"docs/verification.md": "# A\n", "ops/verification.md": "# B\n"})
        subprocess.run(["git", "-C", self.repo, "add", "-A"], check=True)
        blockers, _ = docs.task_docs(self.repo, "verification.md")
        self.assertEqual(blockers, ["docs impact names verification.md, which doesn't exist "
                                    "(one of docs/verification.md, ops/verification.md?)"])

    def test_id_a_bare_name_of_a_doc_the_task_never_touched_stays_missing(self):
        # T-4155: vendor/x/CHANGELOG.md is tracked and unchanged: "CHANGELOG.md" named in a docs impact is not it
        write(self.repo, {"vendor/x/CHANGELOG.md": "# Vendored\n"})
        self.commit_all()
        blockers, notes = docs.task_docs(self.repo, "CHANGELOG.md")
        self.assertEqual(blockers, ["docs impact names CHANGELOG.md, which doesn't exist (vendor/x/CHANGELOG.md?)"])
        self.assertFalse([n for n in notes if "taken as" in n], notes)
        self.append("vendor/x/CHANGELOG.md", "more\n")  # the task changed it: now it is that doc
        blockers, notes = docs.task_docs(self.repo, "CHANGELOG.md")
        self.assertEqual(blockers, [])
        self.assertTrue(any("taken as vendor/x/CHANGELOG.md" in n for n in notes), notes)

    def test_id_a_bare_name_of_a_doc_removed_from_disk_stays_missing(self):
        # T-4155: git ls-files still lists a tracked doc that was deleted on disk; there is no doc to have updated
        write(self.repo, {"docs/verification.md": "# Verifying\n"})
        self.commit_all()
        os.unlink(os.path.join(self.repo, "docs", "verification.md"))
        blockers, notes = docs.task_docs(self.repo, "verification.md")
        self.assertEqual(blockers, ["docs impact names verification.md, which doesn't exist (docs/verification.md?)"])
        self.assertFalse([n for n in notes if "taken as" in n], notes)

    def test_id_an_ignore_entry_matches_the_file_of_a_pytest_id(self):
        # T-4155: findings are named by the file part of path::Class::test; git's ignore rules must see that file too
        self.append(".gitignore", "src/gen_*.py\n")
        self.append("README.md", "Run `src/gen_x.py::T::test_it`, not `src/other_gone.py::T::test_it`.\n")
        details = [f["detail"] for f in docs.scan(self.repo) if f["file"] == "README.md"]
        self.assertFalse([d for d in details if "gen_x" in d], details)
        self.assertIn("src/other_gone.py::T::test_it", details)

    def test_claims_ignore_entry_matches_the_file_of_a_pytest_id(self):  # T-4757: the prove rung, as well as scan()
        self.append(".gitignore", "src/gen_*.py\n")
        self.append("README.md", "Run `src/gen_x.py::T::test_it`, not `src/other_gone.py::T::test_it`.\n")
        found, _ = docs.claims(self.repo)
        details = [c["detail"] for c in found if c["file"] == "README.md" and c["kind"] == "path"]
        self.assertFalse([d for d in details if "gen_x" in d], details)
        self.assertIn("src/other_gone.py::T::test_it", details)

    def test_a_placeholder_and_a_run_time_file_are_unproven_and_an_ordinary_miss_fails(self):  # T-14127
        self.append("README.md", "See `./towers/NAME/notes.md`, `./.sampo/automations.toml`, `./.sampo/team-rules.md` "
                                 "and `./docs/ordinary-gone.md`.\n")
        found, _ = docs.claims(self.repo)
        verdict = {c["detail"]: c["verdict"] for c in found if c["file"] == "README.md" and c["kind"] == "path"}
        self.assertEqual(verdict.get("./towers/NAME/notes.md"), "unproven", verdict)
        self.assertEqual(verdict.get("./.sampo/automations.toml"), "unproven", verdict)
        self.assertEqual(verdict.get("./.sampo/team-rules.md"), "unproven", verdict)  # T-14886
        self.assertEqual(verdict.get("./docs/ordinary-gone.md"), "failed", verdict)

    def test_a_real_file_name_with_an_extension_after_capitals_is_not_a_placeholder(self):  # T-14127 review
        self.append("README.md", "See `docs/DESIGN.md`, which was deleted.\n")
        found, _ = docs.claims(self.repo)
        verdict = {c["detail"]: c["verdict"] for c in found if c["file"] == "README.md" and c["kind"] == "path"}
        self.assertEqual(verdict.get("docs/DESIGN.md"), "failed", verdict)

    def test_task_docs_docs_proof_a_renamed_flag_blocks_and_prose_checks_nothing(self):
        # T-2381: the static rung of fm prove --docs runs on the lines the task added to the docs it names
        write(self.repo, {"bin/mycli": cli("/dev/null"), "CHANGELOG.md": "# Changes\n"})
        os.chmod(os.path.join(self.repo, "bin", "mycli"), 0o755)
        subprocess.run(["git", "-C", self.repo, "add", "-A"], check=True)
        subprocess.run(["git", "-C", self.repo, "commit", "-qm", "a cli"], check=True)
        self.append("README.md", "Build with `mycli build --out dist`.\n")
        self.assertEqual(docs.task_docs(self.repo, "README.md")[0], [])
        self.append("README.md", "Or `mycli build --renamed-flag`.\n")
        blockers, _ = docs.task_docs(self.repo, "README.md")
        self.assertEqual(len(blockers), 1, blockers)
        self.assertIn("--renamed-flag", blockers[0])
        subprocess.run(["git", "-C", self.repo, "checkout", "README.md"], check=True)
        self.append("CHANGELOG.md", "- the mycli --renamed-flag option is gone.\n")
        self.append("README.md", "A prose line, no command.\n")
        self.assertEqual(docs.task_docs(self.repo, "CHANGELOG.md and README.md")[0], [])

    def test_task_docs_a_new_doc_is_all_added(self):
        self.append("NEW.md", "See `src/missing.py`.\n")
        blockers, _ = docs.task_docs(self.repo, "NEW.md")
        self.assertTrue(any("src/missing.py" in b for b in blockers))


class FixRoundDocs(ForemanTestCase):  # T-14126: a fix round's brief asks for the CHANGELOG and docs lines in that fix
    def test_the_fix_round_brief_requires_the_docs_lines(self):
        from sampo import core, pilotsig
        self.fm("init")
        tid = self.fm("task", "new", "Say hello", "--type", "FEATURE", "--tier", "S").stdout.split()[0].strip(":")
        p = core.find_project(self.repo)
        b = next(x for x in core.load_briefs(p) if x.title == "Say hello")
        prompt = pilotsig._asked_prompt(p, b, self.repo)  # the prompt the fix round's builder is started with
        self.assertIn("asked for changes", prompt)
        self.assertIn("write the task's CHANGELOG line and any doc its Docs impact names", prompt, tid)


class DocsImpactResolve(_Repo):
    """T-6026: a bare file name or path suffix that exactly one doc the task touched has is that doc: the close takes
    it, writes the path into the brief and goes on. Zero or several candidates still refuse, and name them."""

    def setUp(self):
        super().setUp()
        self.commit_all("docs with old drift")

    def head(self):
        return subprocess.run(["git", "-C", self.repo, "rev-parse", "HEAD"], capture_output=True, text=True,
                              check=True).stdout.strip()

    def lane_edit(self, rel):
        """The task: its start, then an edit the lane committed (HEAD moved past it, the working tree is clean)."""
        base = self.head()
        with open(os.path.join(self.repo, rel), "a") as f:
            f.write("Updated by the task.\n")
        self.commit_all("the lane's commit")
        return base

    def test_a_bare_name_one_touched_doc_has_resolves_and_is_written_into_the_impact(self):
        write(self.repo, {"docs/planning.md": "# Plan\n"})
        self.commit_all("planning doc")
        base = self.lane_edit("docs/planning.md")
        blockers, notes, impact = docs.check_docs(self.repo, "planning.md", base)
        self.assertEqual(blockers, [])
        self.assertEqual(impact, "docs/planning.md", "the brief records the resolved path")
        self.assertTrue(any("taken as docs/planning.md" in n for n in notes), notes)

    def test_a_path_suffix_with_one_touched_match_resolves(self):
        write(self.repo, {"docs/references/audit.md": "# Audit\n"})
        self.commit_all("audit doc")
        base = self.lane_edit("docs/references/audit.md")
        blockers, _, impact = docs.check_docs(self.repo, "references/audit.md", base)
        self.assertEqual(blockers, [])
        self.assertEqual(impact, "docs/references/audit.md")

    def test_two_names_in_one_line_each_resolve_to_their_own_doc(self):
        write(self.repo, {"docs/planning.md": "# Plan\n", "docs/references/audit.md": "# Audit\n"})
        self.commit_all("two docs")
        base = self.head()
        self.append("docs/planning.md", "Changed.\n")
        self.append("docs/references/audit.md", "Changed.\n")
        self.commit_all("the lane's commit")
        blockers, _, impact = docs.check_docs(self.repo, "planning.md and references/audit.md", base)
        self.assertEqual(blockers, [])
        self.assertEqual(impact, "docs/planning.md and docs/references/audit.md")

    def test_several_touched_matches_refuse_and_name_each_one(self):
        write(self.repo, {"docs/a/audit.md": "# A\n", "ops/audit.md": "# B\n"})
        self.commit_all("two audits")
        base = self.head()
        self.append("docs/a/audit.md", "Changed.\n")
        self.append("ops/audit.md", "Changed.\n")
        self.commit_all("the lane's commit")
        blockers, _, impact = docs.check_docs(self.repo, "audit.md", base)
        self.assertEqual(blockers, ["docs impact names audit.md, which doesn't exist "
                                    "(one of docs/a/audit.md, ops/audit.md?)"])
        self.assertEqual(impact, "audit.md", "nothing resolved, so nothing is written")

    def test_zero_matches_refuse_without_a_candidate(self):
        blockers, _, impact = docs.check_docs(self.repo, "reproducer.md", self.head())
        self.assertEqual(blockers, ["docs impact names reproducer.md, which doesn't exist"])
        self.assertEqual(impact, "reproducer.md")

    def test_a_folder_part_that_matches_no_path_suffix_refuses(self):
        # a typo in the folder part is no suffix of any tracked doc, so it is not taken for the one that has the name
        write(self.repo, {"docs/planning.md": "# Plan\n"})
        self.commit_all("planning doc")
        base = self.lane_edit("docs/planning.md")
        blockers, _, impact = docs.check_docs(self.repo, "guide/planning.md", base)
        self.assertEqual(blockers, ["docs impact names guide/planning.md, which doesn't exist"])
        self.assertEqual(impact, "guide/planning.md")

    def test_an_untouched_single_match_still_refuses(self):
        # T-4155: a doc the task never changed is not the doc it updated, even when it is the only one of that name
        write(self.repo, {"vendor/x/CHANGELOG.md": "# Vendored\n"})
        self.commit_all("vendored")
        base = self.head()
        blockers, notes, impact = docs.check_docs(self.repo, "CHANGELOG.md", base)
        self.assertEqual(blockers, ["docs impact names CHANGELOG.md, which doesn't exist (vendor/x/CHANGELOG.md?)"])
        self.assertEqual(impact, "CHANGELOG.md")

    def test_finish_takes_the_one_doc_the_lane_committed_and_writes_its_path_into_the_brief(self):
        # the close: the lane's commit is the task's change (it moved HEAD), the close goes on, the brief keeps the path
        self.fm("init")
        self.fm("task", "new", "Mid", "--type", "FEATURE", "--tier", "M", "--interpretation", "Reading 1: a. Reading 2: b.",
                "--approach", "1) a; fails if: x 2) use what exists: b; fails if: y 3) do less: c; fails if: z Choice 1 (80%): a",
                "--ac", "works :: python3 -c 'print(1)'", "--step", "build it in calc.py", "--focus")
        write(self.repo, {"docs/planning.md": "# Plan\n"})
        self.commit_all("the lane's commit")
        self.fm("task", "step", "T-0001", "done", "1", "--evidence", "python3 -c 'print(0)'", "ok")
        # S tier: the M-tier hunk proof needs linked tests, which this docs-only lane has none of; this test is about docs impact
        # T-10455: an M close proves its hunks; this fixture tests the docs-impact close, not the proof
        p = self.fm("task", "finish", "T-0001", "--audit", "self", "--lens", "intent: ok", "--lens", "edge: ok",
                    "--docs", "planning.md", "--lesson", "the path is recorded", "--skip-ablate", check=False)
        self.assertEqual(p.returncode, 0, p.stderr)
        from sampo import core as c
        b = next(b for b in c.load_briefs(c.find_project(self.repo)) if b.id == "T-0001")
        self.assertEqual(b.status, "done")
        self.assertEqual(b.section("Docs impact").strip(), "docs/planning.md")

    def test_drift_the_lane_committed_in_the_doc_it_names_stays_a_note(self):
        # T-6026: 'touched' is the task's own change (its commits count), but drift stays measured against HEAD, as it
        # was: drift in a committed doc is a note, not a blocker (the T-0035 rule for old drift)
        write(self.repo, {"docs/planning.md": "# Plan\n"})
        self.commit_all("planning doc")
        base = self.head()
        self.append("docs/planning.md", "See `src/never-written.py`.\n")
        self.commit_all("the lane's commit")
        blockers, notes, impact = docs.check_docs(self.repo, "planning.md", base)
        self.assertEqual(blockers, [])
        self.assertTrue(any("src/never-written.py" in n for n in notes), notes)
        self.assertEqual(impact, "docs/planning.md")

    def test_finish_closes_a_lane_whose_own_commit_carries_drift_and_prints_the_note(self):
        # the close goes on past drift the lane committed in the doc it names, and prints that drift as a note
        self.fm("init")
        self.fm("task", "new", "Mid", "--type", "FEATURE", "--tier", "M", "--interpretation", "Reading 1: a. Reading 2: b.",
                "--approach", "1) a; fails if: x 2) use what exists: b; fails if: y 3) do less: c; fails if: z Choice 1 (80%): a",
                "--ac", "works :: python3 -c 'print(1)'", "--step", "build it in calc.py", "--focus")
        write(self.repo, {"docs/planning.md": "# Plan\n"})
        self.commit_all("planning doc")
        self.append("docs/planning.md", "See `src/never-written.py`.\n")
        self.commit_all("the lane's commit")
        self.fm("task", "step", "T-0001", "done", "1", "--evidence", "python3 -c 'print(0)'", "ok")
        # S tier: the M-tier hunk proof needs linked tests, which this docs-only lane has none of; this test is about docs impact
        # T-10455: an M close proves its hunks; this fixture tests the docs-impact close, not the proof
        p = self.fm("task", "finish", "T-0001", "--audit", "self", "--lens", "intent: ok", "--lens", "edge: ok",
                    "--docs", "planning.md", "--lesson", "drift stays a note", "--skip-ablate", check=False)
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertIn("src/never-written.py", p.stdout + p.stderr, "the drift is printed as a note")
        from sampo import core as c
        b = next(b for b in c.load_briefs(c.find_project(self.repo)) if b.id == "T-0001")
        self.assertEqual(b.status, "done")
        self.assertEqual(b.section("Docs impact").strip(), "docs/planning.md")

    def test_the_resolved_impact_resolves_again_to_nothing(self):
        # a second close reads the path the first one wrote: it exists, so there is nothing to resolve
        write(self.repo, {"docs/planning.md": "# Plan\n"})
        self.commit_all("planning doc")
        base = self.lane_edit("docs/planning.md")
        _, _, impact = docs.check_docs(self.repo, "planning.md", base)
        blockers, _, again = docs.check_docs(self.repo, impact, base)
        self.assertEqual((blockers, again), ([], "docs/planning.md"))

    def test_a_touched_non_ascii_doc_resolves(self):  # T-14126: git quotes such a name in the plain listing
        write(self.repo, {"docs/résumé.md": "# R\n"})
        self.commit_all("non-ASCII doc")
        base = self.lane_edit("docs/résumé.md")
        blockers, _, impact = docs.check_docs(self.repo, "résumé.md", base)
        self.assertEqual(blockers, [])
        self.assertEqual(impact, "docs/résumé.md")

    def test_x_md_old_does_not_name_x_md(self):  # T-14126: a longer token that merely starts with a doc name
        write(self.repo, {"docs/x.md": "# X\n"})
        self.commit_all("x doc")
        base = self.lane_edit("docs/x.md")
        blockers, _, impact = docs.check_docs(self.repo, "x.md-old", base)
        self.assertEqual((blockers, impact), ([], "x.md-old"))
