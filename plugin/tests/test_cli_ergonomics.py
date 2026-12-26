"""T-1957, T-1962: fm CLI gaps hit in use: task new --json --focus, fm gates ID, fm task finish --numbers, step edit/rm."""
import json
import os

from helpers import ForemanTestCase

from sampo import core as c


class CliErgonomics(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")

    def perf_task(self, focus=False):
        r = self.fm("task", "new", "faster", "--type", "PERFORMANCE", "--tier", "S", "--ac", "fast :: true",
                    "--step", "speed it up", *(["--focus"] if focus else []), "--json")
        return json.loads(r.stdout)["id"]

    def test_json_focus_prints_one_json_document(self):
        # T-1954: fm focus's text followed the JSON on stdout, so piping it into jq failed
        tid = self.perf_task(focus=True)
        self.assertEqual(c.active_brief(c.load_briefs(c.find_project(self.repo))).id, tid)

    def test_gates_takes_a_task_id(self):
        # T-1955: fm focus says "Done needs: … (fm gates)", and fm gates T-… was a usage error
        tid = self.perf_task()
        r = self.fm("gates", tid)
        self.assertIn("(PERFORMANCE S)", r.stdout)
        self.assertIn("numbers", r.stdout)
        r = self.fm("focus", tid)
        self.assertIn(f"(sampo gates {tid})", r.stdout, "T-1961: focus names the id sampo gates takes")
        r = self.fm("gates", "BOGUS", check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("BOGUS", r.stderr)

    def test_gates_names_the_audits_the_change_itself_still_owes(self):  # T-7840: not the type's and tier's static list
        tid = self.perf_task(focus=True)
        self.assertNotIn("still owes", self.fm("gates", tid).stdout, "nothing changed yet: nothing to score")
        os.makedirs(os.path.join(self.repo, "auth"))
        with open(os.path.join(self.repo, "auth", "login.py"), "w") as f:
            f.write("def check_password(token):\n    return token == 'x'\n")
        said = self.fm_json("gates", tid)
        self.assertIn("audit missing: adversary", said["audits_owed"])
        self.assertIn(f"Audits this change still owes ({tid}, 1 files): adversary", self.fm("gates", tid).stdout)
        self.assertNotIn("still owes", self.fm("gates", "FIX").stdout, "a bare type is the general list")

    def test_finish_numbers_fills_measurements(self):
        # T-1956: a PERFORMANCE close took a separate fm task set for its numbers
        tid = self.perf_task(focus=True)
        r = self.fm("task", "finish", tid, "--run", "true", "--audit", "read it", check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("--numbers", r.stdout + r.stderr)
        self.fm("task", "finish", tid, "--run", "true", "--audit", "read it", "--numbers", "runs: 2 → 1 (counted)")
        b = c.find_brief(c.find_project(self.repo), tid)
        self.assertEqual(b.status, "done")
        self.assertIn("runs: 2 → 1", b.section("Measurements"))

    def test_ac_list_rm_and_bare_words_T3372(self):
        tid = self.perf_task()
        n0 = len(c.find_brief(c.find_project(self.repo), tid).acceptance())
        r = self.fm("task", "ac", tid, "list")
        self.assertEqual(len(r.stdout.strip().splitlines()), n0)
        for word in ("works", "show login"):  # a lone word is refused; `show X` is not a list
            args = ("task", "ac", tid, *word.split())
            self.assertNotEqual(self.fm(*args, check=False).returncode, 0, word)
        self.fm("task", "ac", tid, "list view loads")  # quoted multi-word text still adds
        self.fm("task", "ac", tid, "add", "second")
        b = c.find_brief(c.find_project(self.repo), tid)
        self.assertEqual(len(b.acceptance()), n0 + 2)
        self.assertNotEqual(self.fm("task", "ac", tid, "rm", "99", check=False).returncode, 0)
        self.fm("task", "evidence", tid, "--ac", str(n0 + 1), "--run", "true")
        r = self.fm("task", "ac", tid, "rm", str(n0), check=False)  # evidence on a later criterion
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("evidence", r.stdout + r.stderr)
        self.fm("task", "ac", tid, "rm", str(n0 + 2))
        self.assertEqual(len(c.find_brief(c.find_project(self.repo), tid).acceptance()), n0 + 1)

    def test_ac_list_with_none_says_so_T3372(self):
        self.fm("task", "new", "empty", "--type", "FIX", "--tier", "S")
        self.assertIn("(no criteria)", self.fm("task", "ac", "T-0001", "list").stdout)

    def test_step_edit_and_rm_renumber(self):
        # T-1959: a batch's copied member steps took a whole Steps rewrite by hand
        tid = self.perf_task()
        for t in ("two", "three", "four"):
            self.fm("task", "step", tid, "add", t)
        self.fm("task", "step", tid, "edit", "2", "TWO")
        self.fm("task", "step", tid, "rm", "3")
        steps = [(s.n, s.text) for s in c.find_brief(c.find_project(self.repo), tid).steps()]
        self.assertEqual(steps, [(1, "speed it up"), (2, "TWO"), (3, "four")])
        r = self.fm("task", "step", tid, "rm", "9", check=False)
        self.assertNotEqual(r.returncode, 0)
        self.fm("task", "evidence", tid, "--step", "3", "--run", "true")
        r = self.fm("task", "step", tid, "rm", "2", check=False)  # evidence is keyed by step number: renumbering would move it
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("evidence", r.stdout + r.stderr)

    def test_every_refusal_names_one_parseable_next(self):  # T-8662: check each parser exit separately
        import contextlib
        import io
        import shlex
        from sampo import cli

        parser = cli.build_parser()
        for argv, want in ((["--json"], "sampo next"),
                           (["night", "--print-timer"], "sampo night --help"),
                           (["queue", "--status", "blocked"], "sampo help blocked"),
                           (["no-such-verb"], "sampo help"),
                           (["lane", "bogusverb"], "sampo lane list"),
                           (["board", "panel", "bogusverb"], "sampo board panel --help"),
                           (["task", "ac", "--bogus"], "sampo task ac --help")):
            with self.subTest(argv=argv):
                p = self.fm(*argv, check=False)
                self.assertEqual(p.returncode, 2, p.stderr)
                nexts = [s.strip()[6:] for s in p.stderr.splitlines() if s.strip().startswith("Next: ")]
                self.assertEqual(nexts, [want], p.stderr)
                with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                    try:
                        parser.parse_args(shlex.split(nexts[0])[1:])
                    except SystemExit as ex:
                        self.assertEqual(ex.code, 0, want)  # --help exits without running the command

    def test_every_refusal_that_prints_a_next_command_names_one_the_parser_takes(self):  # T-8662: no dead-end next call
        # Each refusal below prints `Next: sampo …`; that command must parse with the CLI's own parser (its help exits 0).
        import contextlib
        import io
        import shlex
        tid = self.perf_task()
        nexts = []
        for argv in (["--json"], ["lane", "bogusverb"], ["lane", "accept", tid], ["task", "done", tid]):
            p = self.fm(*argv, check=False)
            nexts += [line.split("Next:", 1)[1].strip() for line in (p.stdout + p.stderr).splitlines() if "Next: sampo " in line]
        self.assertGreaterEqual(len(nexts), 4, nexts)  # the walk reached the refusals
        from sampo import cli
        parser = cli.build_parser()
        for line in nexts:
            words = shlex.split(line)[1:]
            with self.subTest(next=line), contextlib.redirect_stdout(io.StringIO()), \
                    contextlib.redirect_stderr(io.StringIO()):
                with self.assertRaises(SystemExit) as got:
                    parser.parse_args(words + ["--help"])
                self.assertEqual(got.exception.code, 0, line)
