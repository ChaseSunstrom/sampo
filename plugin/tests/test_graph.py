"""T-0707 (Frontier 07, first slice): one local graph of code, tasks and commits with time on its edges, queried for a
change's blast radius and a task's ranked read-set, as of any moment."""
import json
import os
import subprocess
import time

from helpers import ForemanTestCase

FILES = {"app/auth.py": "def check_token(t):\n    return bool(t)\n",
         "app/session.py": "import auth\n\n\ndef open_session(t):\n    return auth.check_token(t)\n",
         "app/billing.py": "def invoice(total):\n    return round(total, 2)\n",
         "tests/test_auth.py": "import auth\n"}


class Base(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.fm("task", "new", "Fix login token expiry", "--type", "FIX", "--tier", "S")
        self.fm("task", "new", "Add invoices", "--type", "FEATURE", "--tier", "S")
        for rel, text in FILES.items():
            self.write(rel, text)
        self.commit("base", "2026-01-01T10:00:00Z")
        self.write("app/auth.py", FILES["app/auth.py"] + "\n\nTTL = 60\n")
        self.write("app/session.py", FILES["app/session.py"] + "\n\nREFRESH = True\n")
        self.commit("Fix login token expiry\n\nForeman-Task: T-0001", "2026-02-01T10:00:00Z")
        self.write("app/billing.py", FILES["app/billing.py"] + "\n\nCURRENCY = 'EUR'\n")
        self.commit("Add invoices\n\nForeman-Task: T-0002", "2026-03-01T10:00:00Z")

    def write(self, rel, text):
        path = os.path.join(self.repo, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w") as f:
            f.write(text)

    def empty_commits(self, n):
        for i in range(n):
            subprocess.run(["git", "-C", self.repo, "commit", "-q", "--allow-empty", "-m", f"empty {i}"], check=True)

    def commit(self, msg, when):
        env = dict(os.environ, GIT_AUTHOR_DATE=when, GIT_COMMITTER_DATE=when)
        subprocess.run(["git", "-C", self.repo, "add", "-A"], check=True, env=env)
        subprocess.run(["git", "-C", self.repo, "commit", "-qm", msg], check=True, env=env)


class Blast(Base):
    def test_dependents_co_change_tests_and_past_fixes_as_of_a_moment(self):
        out = self.fm("graph", "blast", "app/auth.py").stdout
        self.assertIn("app/session.py", out)
        self.assertIn("tests/test_auth.py", out)
        self.assertIn("T-0001", out)
        self.assertIn("co-change", out)
        before = self.fm("graph", "blast", "app/auth.py", "--as-of", "2026-01-15T00:00:00Z").stdout
        self.assertNotIn("T-0001", before)
        self.assertNotIn("co-change: app/session.py", before)


    def test_a_test_naming_a_plugin_path_in_a_string_is_a_text_reader_in_blast(self):
        """T-10648: a test that reads source as text is no importer; its string constant names the path"""
        self.write("plugin/lib/sampo/guard.py", "N = 1\n")
        self.write("tests/test_reads.py", "PATH = 'plugin/lib/sampo/guard.py'\n")
        self.write("tests/test_other.py", "PATH = 'app/auth.py'\n")
        self.commit("text reader", "2026-04-01T10:00:00Z")
        d = json.loads(self.fm("graph", "blast", "plugin/lib/sampo/guard.py", "--json").stdout)
        self.assertEqual(d["text_tests"], ["tests/test_reads.py"])
        self.assertEqual(json.loads(self.fm("graph", "blast", "app/auth.py", "--json").stdout)["text_tests"], [])


class _BlastPlan(Base):
    """plan() and risks(), no tests of their own (T-3815): BlastInPlan and BlastReach share them without rerunning
    each other's tests."""
    AP ="Approach (options → choice → why)"

    def plan(self, tid_title, scope, tier="M"):
        self.fm("task", "new", tid_title, "--type", "FEATURE", "--tier", tier, *(["--scope", scope] if scope else []))
        tid = "T-0003"
        self.fm("task", "set", tid, "--section", self.AP, "--text", "1) a; fails if: x 2) use what exists: b; fails if: y 3) do less: c; fails if: z Choice 1 (80%): a")
        self.fm("task", "set", tid, "--section", "Interpretation", "--text", "Reading 1: a. Reading 2: b.")
        self.fm("task", "ac", tid, "add", "works", "--verify", "true")
        self.fm("task", "step", tid, "add", "build it in extra.md")
        return tid

    def risks(self):
        from sampo import core as c
        return c.find_brief(c.find_project(self.repo), "T-0003").section("Risks and rollback")


class BlastInPlan(_BlastPlan):
    """T-2277: fm focus writes the blast line into an M/L task's Risks once."""

    def test_names_neighbours_and_past_fixes_once(self):
        tid = self.plan("Touch the session", "app/session.py")
        self.fm("graph", "build")
        import time
        from sampo import core as c
        from sampo import graph
        t0 = time.monotonic()
        line = graph.blast_line(c.find_project(self.repo), ["app/session.py"])
        self.assertLess(time.monotonic() - t0, graph.BLAST_BUDGET)  # the seeded graph answers well inside the cap; wall clock: BLAST_BUDGET deadline (blast_line runs git)
        self.assertIn("app/auth.py", line)
        self.fm("focus", tid)
        r = self.risks()
        self.assertIn("Blast radius (sampo graph blast):", r)
        self.assertIn("app/auth.py", r)
        self.assertIn("T-0001", r)
        self.fm("focus", tid)
        self.assertEqual(self.risks().count("Blast radius"), 1)

    def test_a_brief_holding_the_old_fm_line_is_not_annotated_again(self):  # T-2847
        tid = self.plan("Touch the session", "app/session.py")
        self.fm("graph", "build")
        self.fm("task", "set", tid, "--section", "Risks and rollback", "--text", "Blast radius (fm graph blast): old line.")
        self.fm("focus", tid)
        self.assertEqual(self.risks().count("Blast radius"), 1)
        self.assertNotIn("Blast radius (sampo graph blast)", self.risks())  # T-10641: the rules-and-shape line is its own

    def test_empty_scope_glob_or_unbuilt_graph_skips(self):
        tid = self.plan("Touch the session", "app/*.py")
        self.fm("graph", "build")
        self.fm("focus", tid)
        self.assertNotIn("Blast radius", self.risks())

    def test_no_graph_skips_and_focus_does_not_build_one(self):
        tid = self.plan("Touch the session", "app/session.py")
        self.fm("focus", tid)
        self.assertNotIn("Blast radius", self.risks())


class BlastReach(_BlastPlan):
    """T-2336: the line reaches plans with no scope (files named in the text), a graph a few commits old, and says
    'unknown' for files with no history."""

    def named(self, text):
        tid = self.plan("Touch the session", None)
        self.fm("task", "set", tid, "--section", "Interpretation", "--text", text)
        return tid

    def line(self, text, scope=None):
        from sampo import core as c
        from sampo import graph
        return graph.blast_line(c.find_project(self.repo), scope, text=text)

    def test_files_named_in_the_text_get_the_line_once(self):
        tid = self.named("Reading 1: change `app/session.py::open_session`, not billing. Reading 2: skip.")
        self.fm("graph", "build")
        self.fm("focus", tid)
        r = self.risks()
        self.assertIn("Blast radius (sampo graph blast): co-changes app/auth.py", r)
        self.fm("focus", tid)
        self.assertEqual(self.risks().count("Blast radius"), 1)

    def test_a_scope_wins_over_the_text(self):
        self.write("app/lonely.py", "x = 1\n")
        self.commit("lonely", "2026-04-01T10:00:00Z")
        self.fm("graph", "build")
        line = self.line("touch app/lonely.py", ["app/session.py"])
        self.assertIn("app/auth.py", line)
        self.assertNotIn("lonely", line)

    def test_words_that_are_not_repo_files_say_nothing(self):
        self.fm("graph", "build")
        self.assertEqual(self.line("see ../../etc/passwd, nope/none.py, e.g. v1.2 and /etc/hostname"), "")

    def test_a_graph_10_commits_old_is_read_and_one_60_old_is_not(self):
        self.fm("graph", "build")
        self.empty_commits(10)
        self.assertIn("app/auth.py", self.line("app/session.py"))
        self.empty_commits(50)
        from unittest import mock
        with mock.patch.dict(os.environ, {"FOREMAN_NO_BACKGROUND": "1"}):
            self.assertEqual(self.line("app/session.py"), "")

    def test_a_graph_60_commits_old_starts_a_build(self):
        self.fm("graph", "build")
        self.empty_commits(60)
        line, pop = BlastBuild.run_line(self, True)
        self.assertEqual((line, pop.call_count), (["", ""], 1))

    def test_no_co_change_history_says_unknown(self):
        self.write("app/lonely.py", "x = 1\n")
        self.commit("lonely", "2026-04-01T10:00:00Z")
        self.fm("graph", "build")
        self.assertEqual(self.line("only app/lonely.py"),
                         "Blast radius (sampo graph blast): unknown, no co-change history for app/lonely.py.")


class BlastBuild(Base):
    """T-2277: a missing or stale graph at focus starts one detached fm graph build and writes no line."""

    def run_line(self, background):
        from unittest import mock
        from sampo import core as c
        from sampo import graph
        p = c.find_project(self.repo)
        env = {} if background else {"FOREMAN_NO_BACKGROUND": "1"}
        real = subprocess.Popen
        pop = mock.MagicMock()

        def fake(argv, *a, **k):  # git runs through Popen too: only the build is stubbed
            return pop(argv, *a, **k) if argv[-2:] == ["graph", "build"] else real(argv, *a, **k)
        with mock.patch.dict(os.environ, env), mock.patch("subprocess.Popen", fake):
            if background:
                os.environ.pop("FOREMAN_NO_BACKGROUND", None)
            line = [graph.blast_line(p, ["app/session.py"]) for _ in range(2)]
        return line, pop

    def test_a_missing_graph_starts_one_build_and_no_line(self):
        line, pop = self.run_line(True)
        self.assertEqual(line, ["", ""])
        self.assertEqual(pop.call_count, 1)  # the second call sees the build in flight
        args, kw = pop.call_args
        self.assertEqual(args[0][-2:], ["graph", "build"])
        self.assertTrue(kw["start_new_session"])

    def test_a_stale_graph_starts_a_build(self):
        self.fm("graph", "build")
        self.write("app/new.py", "x = 1\n")
        self.commit("move head", "2026-04-01T10:00:00Z")
        self.empty_commits(60)  # T-2336: a graph this far behind HEAD is stale
        line, pop = self.run_line(True)
        self.assertEqual((line, pop.call_count), (["", ""], 1))

    def test_a_ledger_append_alone_does_not_make_it_stale(self):  # review: hooks append events all the time
        from sampo import core as c
        from sampo import graph
        self.fm("graph", "build")
        p = c.find_project(self.repo)
        with open(os.path.join(p.dir, "ledger.jsonl"), "a") as f:
            f.write('{"event": "noise"}\n')
        line, pop = self.run_line(True)
        self.assertEqual(pop.call_count, 0)
        self.assertIn("app/auth.py", graph.blast_line(p, ["app/session.py"]))

    def test_the_build_removes_its_lock_and_a_future_lock_is_expired(self):
        from sampo import core as c
        from sampo import graph
        p = c.find_project(self.repo)
        lock = os.path.join(p.dir, "graph.building")
        with open(lock, "w") as f:
            f.write("1")
        self.fm("graph", "build")
        self.assertFalse(os.path.exists(lock))
        with open(lock, "w") as f:
            f.write("1")
        future = __import__("time").time() + 86400
        os.utime(lock, (future, future))
        self.write("app/new.py", "x = 1\n")
        self.commit("move head", "2026-04-01T10:00:00Z")
        self.empty_commits(60)  # the graph is stale again
        line, pop = self.run_line(True)
        self.assertEqual(pop.call_count, 1)

    def test_the_line_is_computed_before_the_project_lock(self):
        from sampo import core as c  # source order: git and sqlite waits must not sit inside the lock every verb queues on
        src = open(os.path.join(c.PLUGIN_ROOT, "lib", "sampo", "cli.py")).read()
        body = src.split("def cmd_focus")[1].split("\ndef ")[0]
        self.assertLess(body.index("blast_line"), body.index("with c.lock(p.dir)"))

    def test_no_background_starts_none(self):
        line, pop = self.run_line(False)
        self.assertEqual((line, pop.call_count), (["", ""], 0))


class Pack(Base):
    def test_a_tasks_words_reach_files_through_past_tasks(self):
        data = json.loads(self.fm("graph", "pack", "login token refresh is broken", "--json").stdout)
        files = [f["path"] for f in data["files"]]
        self.assertEqual(set(files[:2]), {"app/auth.py", "app/session.py"}, files)
        self.assertTrue("app/billing.py" not in files or files.index("app/billing.py") > 1)


class PackBudget(Base):
    """T-5624: `graph pack WORDS --budget N` names the source files the task names, with their outline signatures, in
    one call capped at N tokens (characters / 4); a builder's worktree copy and the changelog never lead."""

    def setUp(self):
        super().setUp()
        self.write("plugin/lib/sampo/callcards.py", "def rank(text, k=5, root=None):\n    return []\n\n"
                                                   "def pick(text):\n    return rank(text)\n")
        self.write("plugin/lib/sampo/other.py", "def unrelated():\n    return 1\n")
        self.write(".claude/worktrees/agent-1/plugin/lib/sampo/callcards.py", "def rank(text):\n    return None\n")
        self.write("CHANGELOG.md", "# Changes\n\n## callcards rank\n\nthe calling card rank function, fixed\n" * 40)
        self.commit("Add the calling card rank function\n\nForeman-Task: T-0002", "2026-04-01T10:00:00Z")

    def test_pack_budget_names_the_file_first_with_signatures_under_the_cap(self):
        text = "fix the calling card rank function in callcards"
        got = json.loads(self.fm("graph", "pack", text, "--budget", "1500", "--json").stdout)
        paths = [f["path"] for f in got["files"]]
        self.assertIn("plugin/lib/sampo/callcards.py", paths[:3], paths)
        self.assertFalse([x for x in paths if x.startswith(".claude/worktrees/")], paths)
        mine = next(f for f in got["files"] if f["path"] == "plugin/lib/sampo/callcards.py")
        self.assertIn("def rank(text, k=5, root=None):", mine["signatures"])
        self.assertLessEqual(got["tokens"], 1500)
        out = self.fm("graph", "pack", text, "--budget", "1500").stdout
        self.assertLessEqual(len(out) // 4, 1500)
        self.assertIn("def rank(text, k=5, root=None):", out)

    def test_pack_budget_leads_with_a_named_definition_beyond_the_first_thirty(self):
        # The real calling-card ranker appears thousands of lines into its module.
        path = "plugin/lib/sampo/callcards.py"
        self.write(path, "def ranker(): pass\n" + "".join(f"def extra_{i}(): pass\n" for i in range(40))
                   + "def rank(text, k=5, root=None): return []\n")
        text = "fix the calling card rank function in callcards"
        got = json.loads(self.fm("graph", "pack", text, "--budget", "24", "--top", "1", "--json").stdout)
        self.assertEqual(got["files"][0]["path"], path)
        self.assertEqual(got["files"][0]["signatures"][0], "def rank(text, k=5, root=None):")
        self.assertLessEqual(got["tokens"], 24)
        ordinary = self.fm("graph", "pack", "callcards", "--budget", "24", "--top", "1").stdout
        self.assertIn("def ranker():", ordinary, "without a named definition, preserve source order")

    def test_pack_budget_preserves_whole_snake_case_names_and_skips_a_match_that_cannot_fit(self):
        self.write("plugin/lib/sampo/callcards.py", "def rank(): pass\n" + "def rank_card(" + "x" * 120 +
                   "): pass\nclass Cards:\n    def rank_card(self): pass\n")
        out = self.fm("graph", "pack", "callcards Cards.RANK_CARD()", "--budget", "18", "--top", "1").stdout
        self.assertIn("def rank_card(self):", out)
        self.assertNotIn("def rank():", out)
        self.assertLessEqual(len(out), 72)

    def test_pack_budget_counts_each_printed_signature_so_the_text_stays_under_the_cap(self):
        # the printed line is the indent, the " i. " prefix and the signature: the cap must count all of it
        text = "fix the calling card rank function in callcards"
        for cap in (150, 300):
            out = self.fm("graph", "pack", text, "--budget", str(cap)).stdout
            self.assertLessEqual(len(out) // 4, cap, (cap, len(out)))

    def test_pack_budget_stops_at_the_cap_and_says_so(self):
        got = json.loads(self.fm("graph", "pack", "rank callcards", "--budget", "20", "--json").stdout)
        self.assertLessEqual(got["tokens"], 20)
        self.assertEqual(got["budget"], 20)

    def test_the_default_pack_never_ranks_the_changelog_above_the_source_file_the_text_names(self):  # T-6815 review
        text = "changelog entry: the calling card rank function in callcards"
        got = json.loads(self.fm("graph", "pack", text, "--json").stdout)  # the default --top, no budget
        paths = [f["path"] for f in got["files"]]
        self.assertIn("plugin/lib/sampo/callcards.py", paths, paths)
        if "CHANGELOG.md" in paths:
            self.assertLess(paths.index("plugin/lib/sampo/callcards.py"), paths.index("CHANGELOG.md"), paths)

    def test_t8153_every_file_the_text_names_ranks_above_an_unnamed_one(self):  # T-8153: two named sources, not one
        text = "changelog entry: the rank function in callcards and the other module"
        got = json.loads(self.fm("graph", "pack", text, "--json").stdout)
        paths = [f["path"] for f in got["files"]]
        named = ["plugin/lib/sampo/callcards.py", "plugin/lib/sampo/other.py"]
        for n in named:
            self.assertIn(n, paths, paths)
        self.assertEqual(sorted(paths[:2]), sorted(named), paths)

    def test_pack_budget_includes_a_prefix_of_a_large_outline_without_overflow(self):
        self.write("plugin/lib/sampo/callcards.py", "def rank(x):\n    return x\n" +
                   "".join(f"def extra_{i}():\n    pass\n" for i in range(80)))
        out = self.fm("graph", "pack", "callcards", "--budget", "24", "--top", "1").stdout
        self.assertIn("def rank(x):", out)
        self.assertLessEqual(len(out), 96)
        self.assertLessEqual(len(self.fm("graph", "pack", "callcards", "--budget", "1").stdout), 4)
        self.assertNotEqual(self.fm("graph", "pack", "callcards", "--budget", "-1", check=False).returncode, 0)

    def test_pack_does_not_read_symlinks_or_paths_outside_the_project(self):
        from sampo import core as c, graph
        p = c.find_project(self.repo)
        target = os.path.join(self.tmp, "outside.py")
        with open(target, "w") as f:
            f.write("def outside(): pass\n")
        os.symlink(target, os.path.join(self.repo, "linked.py"))
        os.symlink(self.tmp, os.path.join(self.repo, "other"))
        paths = ["linked.py", "../outside.py", "other/outside.py", target,
                 ".claude/worktrees/agent-1/plugin/lib/sampo/callcards.py"]
        self.assertEqual(graph._budgeted(p, [(path, 1) for path in paths], 1500), ([], 0))


class StemLookup(Base):
    def test_word_names_do_not_grow_the_expression_or_hide_punctuated_names(self):
        from sampo import graph
        import re
        from types import SimpleNamespace
        from unittest import mock
        stems = {f"feature_{i}" for i in range(1000)} | {"source", "dash-name", "dash", "name", "café",
                                                           "name-part", "-part", "part", "plus+", "plus"}
        sources = {"src/" + s + ".py" for s in stems} | {"other/café.py"}
        source = "src/source.py"
        self.write(source, "feature_17 feature_8x prefeature_99 feature_12_more café CAFÉ dash-name-part plus+word")
        import_fn = re.compile
        with mock.patch.object(graph.re, "compile", wraps=import_fn) as build:
            edges = graph._code_edges(SimpleNamespace(root=self.repo), sources)
        self.assertEqual({b for a, b, kind, _, _ in edges if a == source and kind == "uses"},
                         {"src/feature_17.py", "src/café.py", "other/café.py", "src/dash-name.py", "src/-part.py", "src/plus+.py"})
        self.assertFalse(any("feature_17" in str(args[0]) for args, _ in build.call_args_list),
                         "ordinary stems belong in the lookup table, not a growing alternation")

    def test_overlapping_names_keep_the_previous_longest_word_boundary_match(self):
        from sampo import graph
        import re
        from types import SimpleNamespace
        stems = {"case", "case-name", "case-name-long", "name", "long", "long+", "long++", "abcd", "écho"}
        names = {"src/" + s + ".py" for s in stems}
        pat = re.compile(r"\b(" + "|".join(sorted(map(re.escape, stems), key=len, reverse=True)) + r")\b")
        corpus = ["case-name-long", "case-names", "case-name_long", "écase", "_abcd", "long++text",
                  "long++.", "abcd Écho écho", "long+word", "case-name-long+next", "unrelated"]
        for i, text in enumerate(corpus):
            file = f"src/caller{i}.py"
            self.write(file, text)
            edges = graph._code_edges(SimpleNamespace(root=self.repo), names | {file})
            self.assertEqual({b for a, b, _, _, _ in edges if a == file},
                             {"src/" + stem + ".py" for stem in pat.findall(text)}, text)


class WorktreeCopy(Base):
    """T-5834: a builder's copy under .claude/worktrees/ is not the project's file: the hooks' touched events carry its
    absolute path, and the graph must not turn it into a node or an edge."""

    def touched(self, p, *paths):
        with open(os.path.join(p.dir, "ledger.jsonl"), "a") as f:
            for rel in paths:
                f.write(json.dumps({"ts": "2026-03-02T10:00:00Z", "event": "touched", "task": "T-0002",
                                    "data": {"file": os.path.join(p.root, rel)}}) + "\n")

    def test_a_worktree_copy_gets_no_node_or_edge(self):
        from sampo import core as c
        from sampo import graph
        p = c.find_project(self.repo)
        copy = ".claude/worktrees/agent-1/app/auth.py"
        self.touched(p, "app/auth.py", copy, ".claude/worktrees/agent-1/plugin/lib/x.py")
        con = graph.db(p)
        seen = {x for s, d, k, t, w in con.execute("SELECT src, dst, kind, t, w FROM edges").fetchall() for x in (s, d)}
        self.assertFalse([x for x in seen if ".claude/worktrees/" in x], seen)
        self.assertIn(("task:T-0002", "app/auth.py"),
                      con.execute("SELECT src, dst FROM edges WHERE kind='touched'").fetchall())  # the real file stays

    def test_a_rebuild_drops_the_old_worktree_copy_edges(self):
        from sampo import core as c
        from sampo import graph
        p = c.find_project(self.repo)
        con = graph.db(p)
        con.execute("INSERT INTO edges VALUES ('task:T-0002', '.claude/worktrees/a/app/auth.py', 'touched', NULL, 1.0)")
        con.commit()
        self.touched(p, "app/auth.py")  # the ledger grew: the stamp moved, so the next db() rebuilds
        con = graph.db(p)
        self.assertEqual(con.execute("SELECT COUNT(*) FROM edges WHERE dst LIKE '%worktrees%'").fetchone()[0], 0)


class Graphify(Base):
    def test_graphify_edges_become_file_edges(self):
        self.write("graphify-out/graph.json", json.dumps({
            "nodes": [{"id": "inv", "source_file": os.path.join(self.repo, "app/billing.py")},
                      {"id": "sess", "source_file": "app/session.py"}],
            "links": [{"source": "inv", "target": "sess", "relation": "calls"}]}))
        out = self.fm("graph", "blast", "app/session.py").stdout
        self.assertIn("app/billing.py", out.split("co-change")[0])


class RulesAndShape(_BlastPlan):
    """T-10641: graph blast and the focus brief (every tier) name the user's path rules, the repo-shape modules and test
    classes, and the past FIXes a change reaches; silent on a stale or missing graph, the blast line kept."""
    FM = "plugin/lib/sampo/fastmerge.py"
    SECTION = "Rules and shape (sampo graph blast"

    def setUp(self):
        super().setUp()
        self.write(self.FM, "def _run():\n    pass\n")
        self.write("plugin/tests/run.py", "# the runner\n")
        self.write("plugin/tests/test_run.py",
                   "class ClosureReuse:\n    sites = ('fastmerge.py', '_run')\n\n\nclass Other:\n    sites = ('nothing',)\n")
        self.commit("Fix login token expiry again\n\nForeman-Task: T-0001", "2026-04-01T10:00:00Z")
        self.fm("rule", "add", "sampo/fastmerge", "--on", "path", "--warn", "--why", "the quick land")
        self.fm("graph", "build")

    def notes(self, paths):
        from sampo import core as c
        from sampo import graph
        return graph.rules_and_shape(c.find_project(self.repo), paths)

    def test_fastmerge_yields_closure_reuse_with_rule_shape_and_hazard(self):
        out = self.fm("graph", "blast", self.FM).stdout
        sec = out[out.index("Rules and shape"):]
        self.assertIn("rule 1 (warn)", sec)
        self.assertIn("all repo-shape modules", sec)
        self.assertIn("test_run.ClosureReuse", sec)
        self.assertNotIn("Other", sec)
        self.assertIn("T-0001", sec)
        self.assertRegex(sec, r"graph as of 20\d\d-\d\d-\d\dT")
        got = json.loads(self.fm("graph", "blast", self.FM, "--json").stdout)["rules_and_shape"]
        self.assertEqual((got["classes"], [r["id"] for r in got["rules"]], got["shape"]["all"]),
                         (["test_run.ClosureReuse"], [1], True))

    def test_a_docs_page_names_only_the_modules_that_read_it(self):
        self.write("docs/map/x.md", "x\n")
        self.commit("map", "2026-04-02T10:00:00Z")
        got = self.notes(["docs/map/x.md"])
        self.assertEqual((got["shape"]["all"], got["shape"]["modules"]), (False, ["test_docs", "test_rename_scan"]))
        self.assertEqual((got["rules"], got["classes"]), ([], []))

    def test_a_tree_with_no_runner_names_no_shape(self):
        os.remove(os.path.join(self.repo, "plugin/tests/run.py"))
        got = self.notes([self.FM])
        self.assertIsNone(got["shape"])
        self.assertEqual(got["classes"], [])

    def test_the_focus_brief_carries_it_at_s_tier_next_to_the_blast_line_once(self):
        tid = self.plan("Touch the quick land", self.FM, tier="S")
        self.fm("focus", tid)
        r = self.risks()
        self.assertIn(self.SECTION, r)
        self.assertIn("test_run.ClosureReuse", r)
        self.assertIn("Blast radius (sampo graph blast)", r)
        self.fm("focus", tid)
        self.assertEqual((self.risks().count("Blast radius"), self.risks().count(self.SECTION)), (1, 1))

    def test_a_brief_holding_the_blast_line_still_gets_the_section(self):
        tid = self.plan("Touch the quick land", self.FM, tier="S")
        self.fm("task", "set", tid, "--section", "Risks and rollback", "--text", "Blast radius (fm graph blast): old line.")
        self.fm("focus", tid)
        r = self.risks()
        self.assertEqual((r.count("Blast radius"), r.count(self.SECTION)), (1, 1))

    def test_a_stale_or_missing_graph_is_silent(self):
        from unittest import mock
        from sampo import core as c
        from sampo import graph
        p = c.find_project(self.repo)
        with mock.patch.dict(os.environ, {"FOREMAN_NO_BACKGROUND": "1"}):
            self.assertIn(self.SECTION, graph.blast_line(p, [self.FM], section=True))
            self.empty_commits(60)
            self.assertIsNone(graph.rules_and_shape(p, [self.FM]))
            self.assertEqual(graph.blast_line(p, [self.FM], section=True), "")
            os.remove(os.path.join(p.dir, "graph.sqlite"))
            self.assertIsNone(graph.rules_and_shape(p, [self.FM]))
            self.assertEqual(graph.blast_line(p, [self.FM], section=True), "")

    def test_the_blast_line_alone_when_the_section_has_nothing(self):
        from sampo import core as c
        from sampo import graph
        p = c.find_project(self.repo)
        os.remove(os.path.join(self.repo, "plugin/tests/run.py"))  # not a Sampo tree: no shape; billing has no FIX or rule
        line = graph.blast_line(p, ["app/billing.py"], section=True)
        self.assertEqual(line, graph.blast_line(p, ["app/billing.py"]))
        self.assertNotIn("Rules and shape", line)


class AgentGraph(ForemanTestCase):
    """T-3033 (step 1): the agent graph: agents, models and tools as nodes, their calls as edges, from the call log and
    the tool rows; one static HTML view and the same model as JSON."""

    def setUp(self):
        super().setUp()
        self.fm("init")

    def rows(self, name, rows):
        from sampo import core as c
        with open(os.path.join(c.state_dir(), name), "w") as f:
            for r in rows:
                f.write(json.dumps(r) + "\n")

    def traffic(self):
        from sampo import core as c
        now = c.iso(time.time())
        p = c.find_project(self.repo)
        self.rows("calls.jsonl", [{"ts": now, "from": "card grow", "to": "claude-opus-5-5", "kind": "write"},
                                  {"ts": now, "from": "card grow", "to": "claude-opus-5-5", "kind": "write"},
                                  {"ts": now, "from": "card grow", "to": "<script>x</script>", "kind": "judge"}])
        self.rows("events.jsonl", [{"ts": now, "kind": "tool", "tool": "Edit", "project": p.slug, "agent_type": "builder"},
                                   {"ts": now, "kind": "tool_fail", "tool": "Bash", "project": p.slug,
                                    "agent_type": "builder"},
                                   {"ts": now, "kind": "tool", "tool": "Read", "project": "other-project"}])
        return p

    def test_t3033_the_model_has_agents_models_and_tools_with_their_edges(self):
        from sampo import agentnet
        p = self.traffic()
        g = agentnet.build(p)
        ids = {n["id"]: n for n in g["nodes"]}
        self.assertIn("agent:card grow", ids)
        self.assertIn("model:claude-opus-5-5", ids)
        self.assertIn("tool:Edit", ids)
        self.assertNotIn("tool:Read", ids)  # another project's tool row is not this graph's
        self.assertEqual(ids["tool:Bash"]["status"], "failed")
        self.assertEqual(ids["model:claude-opus-5-5"]["status"], "running")  # a call in the last minute
        edges = {(e["from"], e["to"], e["kind"]): e for e in g["edges"]}
        self.assertEqual(edges[("agent:card grow", "model:claude-opus-5-5", "model call")]["count"], 2)
        self.assertEqual(edges[("agent:builder", "tool:Bash", "tool call")]["failed"], 1)
        self.assertEqual(edges[("agent:builder", "tool:Edit", "tool call")]["count"], 1)

    def test_t3033_the_html_view_is_static_and_escapes_every_name(self):
        from sampo import agentnet
        p = self.traffic()
        page = agentnet.render_html(agentnet.build(p))
        self.assertIn("<svg", page)
        self.assertIn("Sampo agent graph", page)
        self.assertNotIn("<script", page)  # no script and no network: the view is only what the model says
        self.assertNotIn("src=", page)
        self.assertIn("&lt;script&gt;", page)

    def test_t3033_an_empty_window_says_so(self):
        from sampo import agentnet
        from sampo import core as c
        page = agentnet.render_html(agentnet.build(c.find_project(self.repo)))
        self.assertIn("No agent traffic in the last five minutes.", page)

    def test_t3033_the_cli_writes_the_view_and_prints_the_model(self):
        self.traffic()
        data = json.loads(self.fm("graph", "agents", "--json").stdout)
        self.assertIn("model:claude-opus-5-5", [n["id"] for n in data["nodes"]])
        path = os.path.join(self.home, "state", "agents.html")
        with open(path, encoding="utf-8") as f:
            self.assertIn("<svg", f.read())
        self.assertIn(path, self.fm("graph", "agents").stdout)

    def test_roster_has_every_kind_of_live_agent_once(self):  # T-12917
        from unittest import mock
        from sampo import agentnet, live, serve
        from sampo import core as c
        p = c.find_project(self.repo)
        now = c.iso(time.time())
        self.rows("events.jsonl", [
            {"ts": now, "kind": "subagent_start", "agent_id": "a1", "agent_type": "Explore", "session_id": "abcd1234-x",
             "project": p.slug},
            {"ts": now, "kind": "subagent_start", "agent_id": "a2", "session_id": "abcd1234-x", "project": p.slug},
            {"ts": now, "kind": "subagent_stop", "agent_id": "a2", "session_id": "abcd1234-x", "project": p.slug},
            {"ts": now, "kind": "subagent_start", "agent_id": "a3", "session_id": "dead0000-x", "project": p.slug},
            {"ts": now, "kind": "subagent_start", "agent_id": "a4", "session_id": "abcd1234-x", "project": "other"}])
        sessions = [{"id": "abcd1234", "mine": True, "task": "T-1", "age_s": 5},
                    {"id": "zz000000", "mine": False, "task": "T-9", "age_s": 1}]
        lanes = [{"task": "T-2", "title": "builder", "waiting": False}, {"task": "T-3", "title": "", "waiting": True}]
        with mock.patch.object(live, "lanes", return_value=lanes), \
                mock.patch.object(serve, "_run_state", return_value={"tasks": ["T-3", "T-4"]}):
            rows = agentnet.roster(p, sessions)
        self.assertEqual(sorted(r["id"] for r in rows),
                         ["lane:T-2", "session:abcd1234", "subagent:a1", "worker:T-3", "worker:T-4"])
        sub = next(r for r in rows if r["kind"] == "subagent")
        self.assertEqual(sub["parent"], "session:abcd1234")  # a stopped, dead-session or other-project agent is absent

    def test_the_board_sessions_part_carries_the_roster(self):  # T-12917
        from unittest import mock
        from sampo import agentnet, board, bus
        from sampo import core as c
        p = c.find_project(self.repo)
        live_rows = [{"session_id": "abcd1234-x", "project": p.slug, "ts": c.iso(time.time())}]
        roster = [{"id": "session:abcd1234", "kind": "session", "label": "T-1", "parent": None, "state": "running"}]
        with mock.patch.object(bus, "live", return_value=live_rows), mock.patch.object(bus, "rows", return_value=[]), \
                mock.patch.object(board, "_hidden", return_value=set()), \
                mock.patch.object(agentnet, "roster", return_value=roster):
            self.assertEqual(board.part_sessions(p)["agents"], roster)
        with mock.patch.object(bus, "live", return_value=live_rows), mock.patch.object(bus, "rows", return_value=[]), \
                mock.patch.object(board, "_hidden", return_value={p.slug}), \
                mock.patch.object(agentnet, "roster", return_value=roster) as ro:
            self.assertEqual(board.part_sessions(p)["agents"], [], "a sensitive project has no roster")
            ro.assert_not_called()
