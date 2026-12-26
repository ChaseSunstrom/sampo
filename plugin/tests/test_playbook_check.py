"""T-1505: fm check playbooks lints the playbook library: every file is in SKILL.md or its stage INDEX.md and every
listed path exists, SKILL.md stays in its budget, no two playbooks share a title or most of their text, each has a
Use-when line and a numbered procedure, none grew past its recorded size, every `fm lib show NAME` is a card, and every
python block not marked no-run runs; a reach report names the playbooks nobody read lately."""
import json
import os
import time
import unittest
from unittest import mock

from helpers import ForemanTestCase

from sampo import core as c
from sampo import playbooks as pb

CARDS = {"real-card", "three-js", "web/three-js"}  # as fmplaybooks._cards() lists them: name and dir/name


def book(title, use="Use when the alpha widget misbehaves under load.", steps="1. Measure it.\n2. Fix it.\n",
         extra=""):
    return f"# {title}\n\n{use}\n\n## The procedure\n\n{steps}\n{extra}"


CONTRACT = ("\n## UI contract\n\n- motion: no motion here.\n- contrast: proven by the contrast script.\n"
            "- keyboard: n/a: paper.\n- small screens: sketched at 360 px first.\n- states: empty and error sketched.\n")


class Fixture(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.root = os.path.join(self.tmp, "playbooks")
        self.write("references/fix/alpha.md", book("Alpha"))
        self.write("references/ui/INDEX.md", "# UI\n\n- `references/ui/beta.md` — beta.\n")
        self.write("references/ui/beta.md", book(
            "Beta", "Use before a gamma screen ships to the store.",
            "1. Sketch the screen on paper first.\n2. Count every tap a person needs.\n", CONTRACT))
        self.write("SKILL.md", "---\nname: playbooks\n---\n\n- `references/fix/alpha.md` — alpha.\n"
                               "- `references/ui/INDEX.md` — the UI index.\n")

    def write(self, rel, text):
        path = os.path.join(self.root, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)
        return path

    def problems(self, **kw):
        return pb.problems(self.root, card_names=CARDS, **kw)

    def assertFlags(self, needle, **kw):
        got = self.problems(**kw)
        self.assertTrue(any(needle in x for x in got), f"{needle!r} not in {got}")
        return got


class Index(Fixture):
    def test_the_fixture_is_clean(self):
        self.assertEqual(self.problems(), [])

    def test_an_unlisted_file(self):
        self.write("references/fix/stray.md", book("Stray", "Use when a stray file turns up in a review."))
        self.assertFlags("references/fix/stray.md: in no index")

    def test_a_file_in_an_unnamed_stage_index_is_unlisted(self):
        self.write("SKILL.md", "---\nname: playbooks\n---\n\n- `references/fix/alpha.md` — alpha.\n")
        got = self.assertFlags("references/ui/beta.md: in no index")
        self.assertTrue(any("references/ui/INDEX.md: in no index" in x for x in got), got)

    def test_a_template_is_indexed_but_no_playbook(self):  # a DESIGN.md template has no Use-when line or procedure
        self.write("references/ui/templates/DESIGN.md", "# DESIGN\n\nFill this in.\n")
        self.assertFlags("references/ui/templates/DESIGN.md: in no index")
        self.write("references/ui/INDEX.md", "# UI\n\n- `references/ui/beta.md` — beta.\n"
                                             "- `references/ui/templates/DESIGN.md` — the template.\n")
        self.assertEqual(self.problems(), [])

    def test_the_skill_procedure_is_named_but_no_playbook(self):  # T-6342: the stub names its full procedure
        self.write("references/procedure.md", "# Sampo playbooks, the full procedure\n\nRouting rules, no Use-when.\n")
        self.write("SKILL.md", "---\nname: playbooks\n---\n\n- `references/fix/alpha.md` — alpha.\n"
                               "- `references/ui/INDEX.md` — the UI index.\n"
                               "- `references/procedure.md` — the full procedure.\n")
        self.assertEqual(self.problems(), [])

    def test_an_index_line_naming_a_folder_covers_its_files(self):  # T-1785: the worked examples
        self.write("references/ui/examples/beta.html", "<!doctype html>\n")
        self.assertFlags("references/ui/examples/beta.html: in no index")
        self.write("references/ui/INDEX.md", "# UI\n\n- `references/ui/beta.md` — beta.\n"
                                             "- `references/ui/examples/` — one page per playbook.\n")
        self.assertEqual(self.problems(), [])
        self.write("references/fix/examples/x.html", "<!doctype html>\n")
        self.assertFlags("references/fix/examples/x.html: in no index")  # only the folder it names

    def test_a_dead_index_line(self):
        self.write("references/ui/INDEX.md", "# UI\n\n- `references/ui/beta.md` — beta.\n"
                                             "- `references/ui/gone.md` — gone.\n")
        self.assertFlags("references/ui/INDEX.md:4: references/ui/gone.md doesn't exist")

    def test_skill_md_over_its_budget(self):
        from sampo import doctor
        cap = doctor.skill_max()
        with open(os.path.join(self.root, "SKILL.md"), "a", encoding="utf-8") as f:
            f.write("x" * cap)
        self.assertFlags(f"over its {cap:,}-character budget")


class UiContract(Fixture):  # T-1623
    def test_a_ui_playbook_states_each_of_the_five_rules(self):
        beta = book("Beta", "Use before a gamma screen ships to the store.", "1. Sketch it.\n2. Count taps.\n")
        self.write("references/ui/beta.md", beta)
        self.assertFlags("references/ui/beta.md: no ## UI contract section")
        self.write("references/ui/beta.md", beta + CONTRACT.replace("- states: empty and error sketched.\n", "")
                   .replace("- keyboard: n/a: paper.\n", "- keyboard:\n"))
        self.assertFlags("references/ui/beta.md: its ## UI contract doesn't say keyboard, states")
        self.write("references/fix/alpha.md", book("Alpha"))  # outside ui/: no contract asked
        self.write("references/ui/beta.md", beta + CONTRACT)
        self.assertEqual(self.problems(), [])

    def test_the_shipped_ui_playbooks_all_carry_it(self):
        self.assertEqual([x for x in pb.problems(run=False) if "UI contract" in x], [])
        with open(os.path.join(pb.ROOT, "references", "ui", "INDEX.md"), encoding="utf-8") as f:
            index = f.read()
        for rule in pb.UI_CONTRACT:
            self.assertIn(f"**{rule}**", index, "the rules are written down where the UI playbooks are indexed")


class Coverage(Fixture):  # T-1623
    def test_each_stage_counts_the_playbooks_naming_a_card_of_each_area(self):
        self.write("references/ui/gamma.md", book("Gamma", "Use when a three-js scene stutters.", extra=CONTRACT))
        self.write("references/ui/INDEX.md", "# UI\n\n- `references/ui/beta.md` — beta.\n"
                                            "- `references/ui/gamma.md` — gamma.\n")
        cards = [("web", "three-js"), ("lang", "real-card"), ("lang", "go")]  # go: under 3 characters, not counted
        cov = pb.coverage(self.root, cards)
        self.assertEqual(cov["ui"], {"lang": 0, "web": 1})
        self.assertEqual(cov["fix"], {"lang": 0, "web": 0})
        text = pb.coverage_text(cov)
        self.assertIn("\nui        · ░", text)  # areas sorted (lang, web): none, one
        self.assertIn("░ 1", text, "a legend")

    def test_fm_playbooks_coverage_on_the_shipped_library(self):
        out = self.fm("playbooks", "coverage").stdout
        for stage in ("ui", "fix", "review"):
            self.assertRegex(out, rf"(?m)^{stage}\s")
        got = json.loads(self.fm("playbooks", "coverage", "--json").stdout)
        self.assertIn("python", got["ui"])
        self.assertNotEqual(self.fm("playbooks", "show", check=False).returncode, 0, "show still needs a NAME")


class Duplicates(Fixture):
    def test_a_shared_title(self):
        self.write("references/fix/alpha2.md", book("alpha", "Use when nothing else in this file is alike at all.",
                                                    "1. Totally different words appear here.\n"))
        self.write("SKILL.md", self.read("SKILL.md") + "- `references/fix/alpha2.md` — again.\n")
        self.assertFlags("same title as references/fix/alpha.md")

    def test_untitled_playbooks_never_share_a_title(self):  # ported reviewers have no '# ' heading: review/cpp.md
        self.write("references/fix/cpp.md", "Use when C++ changes land in a fix.\n\n1. Read the diff first.\n")
        self.write("references/ui/cpp.md", "Use for C++ widgets in a native toolkit.\n\n1. Build the demo app.\n"
                   + CONTRACT)  # T-1623: a UI playbook carries the contract
        self.write("SKILL.md", self.read("SKILL.md") + "- `references/fix/cpp.md` — cpp.\n")
        self.write("references/ui/INDEX.md", self.read("references/ui/INDEX.md") + "- `references/ui/cpp.md` — c.\n")
        self.assertEqual(self.problems(), [])

    def test_a_near_duplicate(self):
        body = " ".join(f"word{i}" for i in range(300))
        self.write("references/fix/alpha.md", book("Alpha", extra=body))
        self.write("references/fix/copy.md", book("Copy", extra=body + " and one more line at the end"))
        self.write("SKILL.md", self.read("SKILL.md") + "- `references/fix/copy.md` — copy.\n")
        self.assertFlags("references/fix/copy.md: shares")

    def read(self, rel):
        with open(os.path.join(self.root, rel), encoding="utf-8") as f:
            return f.read()


class Shape(Fixture):
    def test_no_use_when_line(self):
        self.write("references/fix/alpha.md", book("Alpha", "A playbook about alpha things."))
        self.assertFlags("references/fix/alpha.md: no Use-when line")

    def test_no_numbered_procedure(self):
        self.write("references/fix/alpha.md", book("Alpha", steps="- Measure it.\n- Fix it.\n"))
        self.assertFlags("references/fix/alpha.md: no numbered procedure")

    def test_a_numbered_line_inside_a_fence_is_no_procedure(self):
        self.write("references/fix/alpha.md", book("Alpha", steps="```text\n1. Measure it.\n```\n"))
        self.assertFlags("no numbered procedure")

    def test_card_names_resolve(self):
        self.write("references/fix/alpha.md", book("Alpha", extra="Cards: `fm lib show real-card`, "
                                                   "`fm lib show web/three-js`, `fm lib show look-NAME`, "
                                                   "then fm lib show three-js.\n"))
        self.assertEqual(self.problems(), [])
        self.write("references/fix/alpha.md", book("Alpha", extra="See `fm lib show no-such-card`.\n"))
        self.assertFlags("references/fix/alpha.md:10: fm lib show no-such-card: no such card")


class Ratchet(Fixture):
    def test_over_its_ratchet_until_recorded(self):
        pb.ratchet(self.root)
        self.assertEqual(self.problems(), [])
        self.write("references/fix/alpha.md", book("Alpha", extra="A new paragraph that adds tokens. " * 10))
        self.assertFlags("references/fix/alpha.md: grew")
        pb.ratchet(self.root)
        self.assertEqual(self.problems(), [])

    def test_growth_inside_the_slack_passes(self):  # 10% plus 50 tokens: an edit in passing needs no ratchet run
        pb.ratchet(self.root)
        self.write("references/fix/alpha.md", book("Alpha", extra="A few more words. " * 8))
        self.assertEqual(self.problems(), [])

    def test_ratchet_lowers_a_ceiling_when_a_playbook_shrinks(self):
        self.write("references/fix/alpha.md", book("Alpha", extra="Padding that a later edit trims. " * 20))
        pb.ratchet(self.root)
        high = json.loads(self.read_skill(pb.RATCHET))["references/fix/alpha.md"]
        self.write("references/fix/alpha.md", book("Alpha"))
        self.assertEqual(pb.ratchet(self.root)["references/fix/alpha.md"][0], high)
        self.assertLess(json.loads(self.read_skill(pb.RATCHET))["references/fix/alpha.md"], high)

    def test_a_new_playbook_needs_no_record(self):
        pb.ratchet(self.root)
        self.write("references/fix/fresh.md", book("Fresh", "Use when a fresh lane adds a playbook later on.",
                                                   "1. Write it down plainly.\n"))
        self.write("SKILL.md", self.read_skill() + "- `references/fix/fresh.md` — fresh.\n")
        self.assertEqual(self.problems(), [])

    def test_a_record_that_isnt_json_is_a_problem_not_a_crash(self):
        self.write(pb.RATCHET, "{nope")
        self.assertFlags(pb.RATCHET)

    def read_skill(self, rel="SKILL.md"):
        with open(os.path.join(self.root, rel), encoding="utf-8") as f:
            return f.read()


class Snippets(Fixture):
    def snippet(self, code, info="python"):
        self.write("references/fix/alpha.md", book("Alpha", extra=f"\n```{info}\n{code}\n```\n"))

    def test_a_passing_block_runs_isolated_in_an_empty_folder(self):
        self.snippet("import os, sys\nassert sys.flags.isolated\nassert os.listdir('.') == [], os.listdir('.')\n"
                     "assert sys.stdin.read() == ''\nassert 'FOREMAN_HOME' not in os.environ, sorted(os.environ)")
        self.assertEqual(self.problems(), [])

    def test_a_block_runs_under_memory_and_process_limits(self):
        # T-1828: macOS ignores RLIMIT_AS and fm adds NPROC only with /proc, so there only FSIZE is checked
        self.snippet("import resource, sys\nrs = (resource.RLIMIT_FSIZE,) + ((resource.RLIMIT_AS, resource.RLIMIT_NPROC) "
                     "if sys.platform.startswith('linux') else ())\nfor r in rs:\n"
                     "    assert resource.getrlimit(r)[0] != resource.RLIM_INFINITY, r")
        self.assertEqual(self.problems(), [])

    def test_a_block_inherits_the_cover_record_so_its_reads_are_recorded(self):  # T-3646: else the class is whole-tree
        self.snippet("import os, sys\nsys.exit(0 if os.environ.get('RUNPY_COVER') == '/cover/x' else 1)")
        with mock.patch.dict(os.environ, {"RUNPY_COVER": "/cover/x"}):
            self.assertEqual(self.problems(), [])

    def test_a_failing_block_names_path_and_line(self):
        self.snippet("raise SystemExit(3)")
        self.assertFlags("references/fix/alpha.md:11: python block exited 3")

    def test_a_block_marked_no_run_is_skipped(self):
        self.snippet("raise SystemExit(3)", info="python no-run")
        self.assertEqual(self.problems(), [])

    def test_a_no_run_block_that_doesnt_parse_names_its_line(self):  # T-1587
        self.snippet("def f(:\n    pass", info="python no-run")
        self.assertFlags("references/fix/alpha.md:11: python no-run block doesn't parse")

    def child(self, then):
        self.pidfile = os.path.join(self.tmp, "child.pid")
        self.snippet("import subprocess, time\n"
                     f"p = subprocess.Popen(['sleep', '30'])\nopen({self.pidfile!r}, 'w').write(str(p.pid))\n" + then)

    def assertChildGone(self):
        with open(self.pidfile) as f:
            pid = int(f.read())
        for _ in range(50):
            try:
                os.kill(pid, 0)
                with open(f"/proc/{pid}/stat") as f:
                    if f.read().split()[2] == "Z":
                        return  # killed, waiting for init to reap it
            except (ProcessLookupError, FileNotFoundError):
                return
            time.sleep(0.1)
        self.fail(f"the snippet's child {pid} outlived the check")

    def test_a_timeout_fails_and_kills_the_process_group(self):
        self.child("time.sleep(30)")
        t0 = time.time()
        self.assertFlags("timed out after 2 s", timeout=2)
        self.assertLess(time.time() - t0, 15)  # wall clock: the timeout=2 kill deadline
        self.assertChildGone()

    def test_a_child_left_running_by_a_passing_block_is_killed(self):
        self.child("")
        self.assertEqual(self.problems(), [])
        self.assertChildGone()


class Reach(Fixture):
    def event(self, rel, days_ago):
        with open(os.path.join(c.state_dir(), "events.jsonl"), "a", encoding="utf-8") as f:
            f.write(json.dumps({"ts": c.iso(time.time() - days_ago * 86400), "kind": "tool", "tool": "Read",
                                "project": "any", "target": f"/x/skills/playbooks/{rel}"}) + "\n")

    def test_names_the_playbooks_no_one_read_in_the_window(self):
        os.makedirs(c.state_dir(), exist_ok=True)
        self.event("references/fix/alpha.md", 3)
        self.event("references/ui/beta.md", 90)
        got = pb.reach(self.root, days=60)
        self.assertEqual(got["unread"], ["references/ui/beta.md"])
        self.assertEqual(got["read"], {"references/fix/alpha.md": 1})

    def test_a_truncated_target_still_counts(self):
        os.makedirs(c.state_dir(), exist_ok=True)
        self.event("references/ui/be", 1)  # fmhooks keeps 120 characters of a target
        self.assertEqual(pb.reach(self.root, days=60)["read"], {"references/ui/beta.md": 1})


class Cli(Fixture):
    def check(self, *words):
        return self.fm("check", "playbooks", *words, check=False, env={"FOREMAN_PLAYBOOKS": self.root})

    def test_a_finding_exits_1(self):
        self.assertEqual(self.check().returncode, 0)
        self.write("references/fix/stray.md", book("Stray", "Use when a stray file turns up in a review."))
        r = self.check()
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("references/fix/stray.md: in no index", r.stdout)

    def test_ratchet_records_and_a_stray_word_writes_nothing(self):
        r = self.check("ratchet", "typo")
        self.assertNotEqual(r.returncode, 0)
        self.assertFalse(os.path.exists(os.path.join(self.root, pb.RATCHET)))
        self.assertEqual(self.check("ratchet").returncode, 0)
        with open(os.path.join(self.root, pb.RATCHET), encoding="utf-8") as f:
            self.assertEqual(sorted(json.load(f)), ["references/fix/alpha.md", "references/ui/beta.md"])

    def test_many_findings_dont_flood_the_terminal(self):
        for i in range(60):
            self.write(f"references/fix/stray{i}.md", f"# Stray {i}\n\nUse when stray number {i} turns up.\n\n1. Go.\n")
        r = self.check()
        self.assertEqual(r.returncode, 1)
        self.assertLess(len(r.stdout.splitlines()), 40, r.stdout)
        self.assertIn("more (--json lists them all)", r.stdout)
        self.assertEqual(len(json.loads(self.check("--json").stdout)["problems"]), 60)


class Repo(ForemanTestCase):
    def test_the_repos_own_playbooks_pass(self):
        r = self.fm("check", "playbooks", check=False)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("unread in", r.stdout)


class SqlBlocks(Fixture):
    def test_lint_reports_the_fence_location_even_after_a_quoted_semicolon(self):
        self.write("references/fix/alpha.md", book("Alpha", extra="```sql\nSELECT ';';\nSELEC 2;\n```"))
        got = self.problems()
        self.assertEqual(len(got), 1)
        self.assertRegex(got[0], r"references/fix/alpha.md:\d+: SQL syntax error .*block line 2")

    def test_invalid_sql_is_a_problem_even_without_a_final_semicolon(self):
        for text in ("SELECT FROM", "SELECT 'unfinished", "SELECT 1; SELECT (", "SELECT \0"):
            with self.subTest(text=text):
                self.assertTrue(pb._sql_check(["sql"], text)[0])

    def test_the_examples_are_prepared_not_executed(self):
        self.write("references/fix/alpha.md", book("Alpha", extra="```sqlite\nCREATE TABLE t(id INTEGER); SELECT * FROM t;\n```"))
        incomplete = []
        self.assertEqual(self.problems(incomplete=incomplete), [])
        self.assertIn("schema", incomplete[0], "no table should have been created")
        self.assertTrue(pb._sql_check(["sql"], "PRAGMA database_list;")[1])

    def test_no_run_and_index_only_reads_do_not_even_open_memory(self):
        for info, run in (("sql no-run", True), ("sql", False)):
            self.write("references/fix/alpha.md", book("Alpha", extra=f"```{info}\nSELECT 1;\n```"))
            with mock.patch("sqlite3.connect", side_effect=AssertionError):
                self.assertEqual(self.problems(run=run), [])


class SqlSkip(Fixture):
    def test_postgres_is_named_and_never_sent_to_sqlite_or_a_client(self):
        for info, sql in (("postgres", "SELECT 1"), ("sql postgresql", "SELECT 1"), ("sql", "SELECT x::uuid;")):
            self.write("references/fix/alpha.md", book("Alpha", extra=f"```{info}\n{sql}\n```"))
            for tool in (None, "/bin/stub"):
                notes = []
                with mock.patch("shutil.which", return_value=tool), mock.patch("sqlite3.connect", side_effect=AssertionError), \
                        mock.patch("subprocess.Popen", side_effect=AssertionError):
                    self.assertEqual(self.problems(incomplete=notes), [])
                self.assertIn("PostgreSQL skipped", notes[0])
                self.assertIn("offline" if tool else "psql is missing", notes[0])

    def test_cli_exposes_the_incomplete_check_in_json_and_text(self):
        self.write("references/fix/alpha.md", book("Alpha", extra="```postgres\nSELECT 1;\n```"))
        for mode in ([], ["--json"]):
            result = self.fm("check", "playbooks", *mode, env={"FOREMAN_PLAYBOOKS": self.root})
            if mode:
                self.assertIn("PostgreSQL skipped", json.loads(result.stdout)["incomplete"][0])
            else:
                self.assertIn("SQL verification incomplete", result.stdout)


class SqlShipped(unittest.TestCase):
    def test_shipped_keyset_query_prepares_and_rls_example_is_postgres(self):
        def check(path):
            blocks, _ = pb._blocks(pb._read(os.path.join(pb.ROOT, "references", path)))
            checks = [pb._sql_check(info, body) for _, info, body in blocks if info and info[0] == "sql"]
            self.assertTrue(checks, path)
            return checks
        self.assertEqual(check("fix/sql.md"), [("", "")])
        with mock.patch("sqlite3.connect", side_effect=AssertionError), mock.patch("shutil.which", return_value=None):
            self.assertIn("PostgreSQL skipped", check("security/security-review.md")[0][1])


if __name__ == "__main__":
    unittest.main()
