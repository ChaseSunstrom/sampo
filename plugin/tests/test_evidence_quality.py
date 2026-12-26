"""Evidence quality (T-0261): a run that proves nothing never counts (T-0255), the brief's assumptions say whether they
were checked (T-0254), and where the model of the code was wrong is logged and comes back (T-0253)."""
import json
import os
import re
import time
import unittest

from helpers import ForemanTestCase
from test_hooks import HookCase

from sampo import core as c


class _Base(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.tid = json.loads(self.fm("task", "new", "Cache the session token", "--type", "FEATURE", "--tier", "M",
                                      "--ac", "it caches :: true", "--step", "work in notes.md",
                                      "--interpretation", "Reading 1: cache it. Reading 2: memoize it.", "--approach", "1) a; fails if: x 2) use what exists: b; fails if: y 3) do less: c; fails if: z Choice 1 (80%): a", "--json").stdout)["id"]


class Inconclusive(_Base):
    def test_an_inconclusive_run_never_counts(self):
        self.fm("focus", self.tid)
        self.fm("task", "evidence", self.tid, "--step", "1", "--run", "true", "--inconclusive")
        brief = self.fm("task", "show", self.tid).stdout
        self.assertIn("[inconclusive]", brief)
        p = self.fm("task", "step", self.tid, "done", "1", check=False)
        self.assertNotEqual(p.returncode, 0)
        self.assertIn("inconclusive", p.stderr)
        p = self.fm("task", "done", self.tid, "--lesson", "none: test", check=False)
        self.assertNotEqual(p.returncode, 0)
        self.assertIn("no verification evidence", p.stderr)

    def test_a_multi_line_command_is_one_evidence_line_that_keeps_its_exit(self):  # T-4116 (the JARVIS box's 9d09d60c)
        from sampo import core as c
        p = c.find_project(self.repo)
        b = c.find_brief(p, self.tid)
        b.add_evidence("python3 - <<'EOF'\nprint(1)\nEOF", c.run_result(0, "1"), step=1, ran=True)
        c.save_brief(p, b)
        lines = [ln for ln in c.find_brief(p, self.tid).evidence() if "print(1)" in ln]
        self.assertEqual(len(lines), 1, lines)
        self.assertIn("→ exit 0", lines[0])

    def test_next_asks_for_a_sharper_check(self):
        self.fm("focus", self.tid)
        self.fm("task", "evidence", self.tid, "--step", "1", "--run", "true", "--inconclusive")
        self.assertIn("sharper check", self.fm("next").stdout)

    def test_a_failing_inconclusive_run_is_not_a_failed_run(self):
        self.fm("focus", self.tid)
        self.fm("task", "evidence", self.tid, "--step", "1", "--run", "false", "--inconclusive", check=False)
        self.fm("task", "evidence", self.tid, "--step", "1", "--run", "true")
        self.fm("task", "step", self.tid, "done", "1")


class Assume(_Base):
    def test_add_and_verify_set_the_tags(self):
        self.fm("task", "assume", self.tid, "add", "the token lives in auth.py")
        self.fm("task", "assume", self.tid, "add", "the cache is per process")
        self.fm("task", "assume", self.tid, "verify", "1", "--run", "true")
        self.fm("task", "assume", self.tid, "verify", "2", "--run", "false", check=False)
        section = self.fm("task", "show", self.tid).stdout.split("## Assumptions", 1)[1].split("\n## ", 1)[0]
        self.assertRegex(section, r"- \[verified: `true` → exit 0[^\]]*\] the token lives in auth.py")
        self.assertIn("[false: `false` → ✗ exit 1", section)
        self.assertIn("the cache is per process", section)

    def test_a_typed_verification_is_kept(self):
        self.fm("task", "set", self.tid, "--section", "Assumptions (confidence)", "--text", "- tests exist (high)")
        self.fm("task", "assume", self.tid, "verify", "1", "--evidence", "read plugin/tests/run.py:6")
        self.assertIn("- [verified: read plugin/tests/run.py:6] tests exist (high)", self.fm("task", "show", self.tid).stdout)

    def test_done_warns_on_unverified_assumptions(self):
        self.fm("task", "assume", self.tid, "add", "the token lives in auth.py")
        self.fm("focus", self.tid)
        self.fm("task", "evidence", self.tid, "--step", "1", "--run", "true")
        out = self.fm("task", "finish", self.tid, "--audit", "self", "--lens", "intent: ok", "--lens", "edge: ok",
                      "--docs", "none: test", "--lesson", "none: test", check=False)
        self.assertIn("unverified assumption", out.stdout + out.stderr)
        self.assertIn("the token lives in auth.py", out.stdout + out.stderr)

    def test_an_unknown_assumption_is_a_usage_error(self):
        p = self.fm("task", "assume", self.tid, "verify", "3", "--run", "true", check=False)
        self.assertNotEqual(p.returncode, 0)
        self.assertIn("no assumption 3", p.stderr)


class Surprise(_Base):
    def test_a_surprise_reaches_friction_and_recall(self):
        self.fm("focus", self.tid)
        self.fm("surprise", "the session token is cached per process → it is cached per request in middleware")
        self.assertIn("cached per request in middleware", self.fm("friction").stdout)
        out = self.fm("recall", "where is the session token cached").stdout
        self.assertIn("surprise", out)
        self.assertIn("cached per request in middleware", out)
        self.assertIn(self.tid, out)

    def test_an_unknown_task_is_refused(self):
        p = self.fm("surprise", "a → b", "--task", "T-9999", check=False)
        self.assertNotEqual(p.returncode, 0)

    def test_a_surprise_needs_text(self):
        p = self.fm("surprise", " ", check=False)
        self.assertNotEqual(p.returncode, 0)


class Bench(_Base):
    """T-2284: fm task evidence --bench times a command on the task's start tree and on this one."""

    def _commit(self, text):
        import os
        import subprocess
        with open(os.path.join(self.repo, "work.py"), "w") as f:
            f.write(text)
        subprocess.run(["git", "-C", self.repo, "add", "-A"], check=True)
        subprocess.run(["git", "-C", self.repo, "commit", "-qm", "w"], check=True)

    def _perf(self):
        return json.loads(self.fm("task", "new", "faster", "--type", "PERFORMANCE", "--tier", "S", "--ac", "fast :: true",
                                  "--step", "speed it up", "--json").stdout)["id"]

    def test_medians_before_and_after_are_recorded_and_finish_accepts_them(self):
        self._commit("import time\ntime.sleep(0.3)\n")
        tid = self._perf()
        self.fm("focus", tid)
        self._commit("pass\n")
        r = self.fm("task", "evidence", tid, "--step", "1", "--bench", "python3 work.py", "--repeat", "3")
        self.assertIn("(3 runs each)", r.stdout)
        shown = self.fm("task", "show", tid).stdout
        self.assertRegex(shown, r"python3 work.py: 0\.[3-9]\d*s → 0\.\d+s \(3 runs each\)")
        self.assertIn("(3 runs each)", shown.split("Measurements", 1)[1])
        self.fm("task", "finish", tid, "--audit", "read it")  # no --numbers: the bench is the numbers

    def test_a_scratch_worktree_takes_no_other_worktrees_record_along(self):  # T-3309
        import os
        import shutil
        import subprocess
        from types import SimpleNamespace
        from unittest import mock
        from sampo import cli
        self._commit("pass\n")
        tid = self._perf()
        self.fm("focus", tid)
        lane = self.repo + "-lane"  # its folder is away for a while, as on a disk that is not mounted
        git = lambda *a: subprocess.run(["git", "-C", self.repo, *a], check=True, capture_output=True, text=True).stdout  # noqa: E731
        git("worktree", "add", "-q", "--detach", lane)
        shutil.rmtree(lane)
        self.fm("task", "evidence", tid, "--step", "1", "--bench", "python3 work.py", "--repeat", "1")
        with mock.patch.object(cli, "guard_stored"), mock.patch.object(cli.c, "load_briefs", return_value=[]), \
                mock.patch.object(cli.c, "active_brief", return_value=None):
            code, _ = cli._run_at(SimpleNamespace(root=self.repo, lane=None), "HEAD", "test -f work.py", 60)
        self.assertEqual(code, 0)
        left = [ln for ln in git("worktree", "list", "--porcelain").splitlines() if ln.startswith("worktree ")]
        self.assertEqual([os.path.basename(ln) for ln in left], [os.path.basename(self.repo), os.path.basename(lane)])

    def test_a_failing_side_is_recorded_as_a_failure(self):
        self._commit("pass\n")
        tid = self._perf()
        self.fm("focus", tid)
        self._commit("raise SystemExit(3)\n")
        r = self.fm("task", "evidence", tid, "--bench", "python3 work.py", "--repeat", "2", check=False)
        self.assertEqual(r.returncode, 3)
        self.assertIn("failed on the current tree", r.stdout)

    def _tool_on_path(self, text):
        """A bin/tool in the repo, reached through a symlink in a PATH folder outside it (like ~/.local/bin/fm)."""
        import os
        import stat
        import subprocess
        os.makedirs(os.path.join(self.repo, "bin"), exist_ok=True)
        tool = os.path.join(self.repo, "bin", "tool")
        with open(tool, "w") as f:
            f.write(text)
        os.chmod(tool, os.stat(tool).st_mode | stat.S_IXUSR)
        subprocess.run(["git", "-C", self.repo, "add", "-A"], check=True)
        subprocess.run(["git", "-C", self.repo, "commit", "-qm", "t"], check=True)
        linkdir = os.path.join(self.home, "linkbin")
        os.makedirs(linkdir, exist_ok=True)
        if not os.path.islink(os.path.join(linkdir, "tool")):
            os.symlink(tool, os.path.join(linkdir, "tool"))
        return {"PATH": linkdir + os.pathsep + os.environ["PATH"]}

    def test_a_command_resolving_into_the_tree_runs_the_start_trees_copy_before(self):
        env = self._tool_on_path("#!/bin/sh\nexit 0\n")  # base copy: fine
        tid = self._perf()
        self.fm("focus", tid)
        self._tool_on_path("#!/bin/sh\necho CURRENT-COPY\nexit 3\n")
        for cmd in ("tool --x", "FOO=1 tool", "time tool", '"tool"', "tool | tool", "true && tool"):
            r = self.fm("task", "evidence", tid, "--bench", cmd, "--repeat", "1", check=False, env=env)
            self.assertEqual(r.returncode, 3, cmd + r.stdout + r.stderr)  # the before side passed: it ran the base copy
            self.assertIn("failed on the current tree", r.stdout, cmd)
            self.assertIn("CURRENT-COPY", r.stdout, cmd)

    def test_a_command_with_no_word_in_the_tree_says_it_may_time_the_same_code(self):
        import os
        import stat
        self._commit("pass\n")
        tid = self._perf()
        self.fm("focus", tid)
        other = self.repo + "-other"  # shares the repo's path as a string prefix, but is not inside it
        os.makedirs(other, exist_ok=True)
        with open(os.path.join(other, "tool"), "w") as f:
            f.write("#!/bin/sh\nexit 0\n")
        os.chmod(os.path.join(other, "tool"), 0o755 | stat.S_IXUSR)
        env = {"PATH": other + os.pathsep + os.environ["PATH"]}
        for cmd in ("tool", "python3 'unclosed"):
            r = self.fm("task", "evidence", tid, "--bench", cmd, "--repeat", "1", check=False, env=env)
            self.assertNotIn("Traceback", r.stderr)
        r = self.fm("task", "evidence", tid, "--bench", "tool", "--repeat", "1", env=env)
        self.assertIn("neither side's entry point is in the tree", r.stdout)

    def test_a_path_into_the_tree_as_an_argument_is_no_warning(self):
        self._commit("pass\n")
        tid = self._perf()
        self.fm("focus", tid)
        r = self.fm("task", "evidence", tid, "--bench", "python3 work.py", "--repeat", "1")
        self.assertIn("(1 runs each)", r.stdout)
        self.assertNotIn("neither side", r.stdout)

    def test_an_entry_point_new_in_the_task_says_the_before_side_ran_the_current_copy(self):
        self._commit("pass\n")
        tid = self._perf()
        self.fm("focus", tid)
        env = self._tool_on_path("#!/bin/sh\nexit 0\n")  # bin/tool is added after the start commit
        r = self.fm("task", "evidence", tid, "--bench", "tool", "--repeat", "1", env=env)
        self.assertIn("the start tree has no bin/tool: the before side ran the current copy", r.stdout)

    def test_a_command_in_the_tree_has_no_same_code_warning(self):
        env = self._tool_on_path("#!/bin/sh\nexit 0\n")
        tid = self._perf()
        self.fm("focus", tid)
        r = self.fm("task", "evidence", tid, "--bench", "tool", "--repeat", "1", env=env)
        self.assertNotIn("neither side", r.stdout)

    def test_no_base_commit_is_refused(self):
        tid = self._perf()  # never focused: no start commit
        r = self.fm("task", "evidence", tid, "--bench", "true", check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("start commit", r.stderr)

    def test_bench_does_not_mix_with_run_or_a_huge_repeat(self):
        tid = self._perf()
        for extra in (("--run", "true"), ("--repeat", "999")):
            r = self.fm("task", "evidence", tid, "--bench", "true", *extra, check=False)
            self.assertNotEqual(r.returncode, 0)


class Pipefail(_Base):
    def test_a_failing_pipe_stage_fails_the_record(self):  # T-3383
        self.fm("focus", self.tid)
        bad = self.fm("task", "evidence", self.tid, "--step", "1", "--run", "false | cat", check=False)
        self.assertNotEqual(bad.returncode, 0)
        good = self.fm("task", "evidence", self.tid, "--step", "1", "--run", "true | cat", check=False)
        self.assertEqual(good.returncode, 0, good.stderr)

    def test_a_head_that_ends_early_is_named_sigpipe(self):  # T-3383
        from sampo import core as c
        code, out = c.run_command(None, "yes | head -1", pipefail=True)
        self.assertEqual(code, 141)
        self.assertIn("SIGPIPE", out)
        self.assertNotIn("SIGPIPE", c.run_command(None, "yes | head -1")[1])

    def test_a_plain_run_command_keeps_the_pipes_last_exit(self):  # T-3383: configured gates like `grep x | head`
        from sampo import core as c
        self.assertEqual(c.run_command(None, "false | cat")[0], 0)
        self.assertNotEqual(c.run_command(None, "false | cat", pipefail=True)[0], 0)


def _fixture_runner(repo):
    # Hook payloads below report this fixture's run. The criterion must name an existing runner.
    path = os.path.join(repo, "plugin", "tests")
    os.makedirs(path, exist_ok=True)
    with open(os.path.join(path, "run.py"), "w") as stream:
        stream.write("import sys\nassert sys.argv[1:] == ['test_a']\n")
    with open(os.path.join(path, "test_a.py"), "w") as stream:  # T-8612: the module the criterion names holds a test
        stream.write("import unittest\n\n\nclass A(unittest.TestCase):\n    def test_a(self):\n        pass\n")


class RedactionText(unittest.TestCase):
    """Text-only checks. CLI, hook and ledger cases keep their full project in EvidenceRedacts."""

    def test_redact_covers_a_short_secret_assignment_and_no_other_key(self):
        self.assertEqual(c.redact_command("SECRET_TOKEN=x true"), "SECRET_TOKEN=[REDACTED] true")
        self.assertEqual(c.redact_command("MY_PASSWORD='a b' run"), "MY_PASSWORD=[REDACTED] run")
        self.assertEqual(c.redact_command('{"cmd": "SECRET_TOKEN=\\"x\\" true"}'), '{"cmd": "SECRET_TOKEN=[REDACTED] true"}')
        for text in ("run pytest -q", "monkey=3 keyboard=us", "sort -k3 file",  # a valued --keys=3 is a secret flag
                     "git log --token-file x", "TOKENIZERS_PARALLELISM=false run"):
            self.assertEqual(c.redact_command(text), text)
        # the keyword rule blanks pwd= as the base did (core._KEYWORDS); OLDPWD is the shell's own and stays
        self.assertEqual(c.redact_command("PWD=/srv/x OLDPWD=/srv/y"), "PWD=[REDACTED] OLDPWD=/srv/y")

    def test_a_secret_flag_with_a_space_or_equals_value_is_redacted(self):  # review: mysql --password hunter2
        self.assertEqual(c.redact_command("mysql --password hunter2 run"), "mysql --password [REDACTED] run")
        self.assertEqual(c.redact_command("tool --token=x run"), "tool --token=[REDACTED] run")
        self.assertEqual(c.redact_command("tool --token 'a b' run"), "tool --token [REDACTED] run")

    def test_a_secret_flag_with_a_prefix_in_its_name_is_redacted(self):  # review: --client-secret=x leaked
        self.assertEqual(c.redact_command("tool --client-secret=hunter2 run"), "tool --client-secret=[REDACTED] run")
        self.assertEqual(c.redact_command("tool --db-password=hunter2 run"), "tool --db-password=[REDACTED] run")
        self.assertEqual(c.redact_command("tool --github-token abc run"), "tool --github-token [REDACTED] run")
        self.assertEqual(c.redact_command("tool --db_password=hunter2 run"), "tool --db_password=[REDACTED] run")

    def test_a_secret_flag_whose_value_is_named_by_a_suffix_is_redacted(self):  # T-6300 review: aws --secret-string
        self.assertEqual(c.redact_command("aws secretsmanager put-secret-value --secret-id prod --secret-string hunter2"),
                         "aws secretsmanager put-secret-value --secret-id prod --secret-string [REDACTED]")
        self.assertEqual(c.redact_command("tool --token-value=abc run"), "tool --token-value=[REDACTED] run")
        self.assertEqual(c.redact_command("tool --password-value abc run"), "tool --password-value [REDACTED] run")
        self.assertEqual(c.redact_command("tool --secret-id prod run"), "tool --secret-id prod run")  # an id is no secret

    def test_a_secret_name_with_a_suffix_or_hyphen_run_is_fast_and_redacted(self):  # review: quadratic scans
        self.assertEqual(c.redact_command("STRIPE_SECRET_KEY_LIVE=sk_live_abc run"), "STRIPE_SECRET_KEY_LIVE=[REDACTED] run")
        self.assertEqual(c.redact_command("DEPLOY_KEY_BASE64=ab run"), "DEPLOY_KEY_BASE64=[REDACTED] run")
        started = time.monotonic()
        for text in ("-" * 20000 + " x", "TOKEN=" + "a " * 10000 + "' x", "T" + "-token" * 3000 + " run"):
            c.redact_command(text)
        self.assertLess(time.monotonic() - started, 5.0)

    def test_a_backslash_newline_continuation_keeps_a_secret_whole(self):  # review: \ + newline ended the value
        self.assertEqual(c.redact_command("TOKEN=abc\\\ndef run"), "TOKEN=[REDACTED] run")

    def test_an_ansi_c_quoted_secret_is_redacted_whole(self):  # review: TOKEN=$'…' kept its value
        self.assertEqual(c.redact_command("TOKEN=$'a b c' run"), "TOKEN=[REDACTED] run")
        self.assertEqual(c.redact_command("TOKEN=$'it\\'s x' run"), "TOKEN=[REDACTED] run")

    def test_an_escaped_quote_inside_a_secret_does_not_leak_its_tail(self):  # review: the tail after \" stayed visible
        self.assertEqual(c.redact_command('TOKEN="ab\\"cd secret" run'), "TOKEN=[REDACTED] run")

    def test_a_bare_value_with_a_space_inside_a_quoted_word_is_redacted_whole(self):  # T-6300 review
        self.assertEqual(c.redact_command("env 'DB_PASSWORD=a word' img"), "env 'DB_PASSWORD=[REDACTED]' img")

    def test_a_value_split_across_quotes_is_redacted_whole(self):  # T-6300 review
        self.assertEqual(c.redact_command('TOKEN=ab"cd ef" run'), "TOKEN=[REDACTED] run")

    def test_a_token_split_by_empty_quotes_or_a_continuation_is_redacted_whole(self):  # T-6850 review: adversary
        for text in ('echo ghp_AAAAAAAAAA""AAAAAAAAAAAAAAAAAAAAAAAAAA', 'echo ghp_AAAAAAAAAA"AAAAAAAAAAAAAAAAAAAAAAAAAA"',
                     "echo ghp_AAAAAAAAAA\\\nAAAAAAAAAAAAAAAAAAAAAAAAAA"):
            out = c.redact_command(text)
            self.assertNotIn("AAAAAAAA", out, text)
            self.assertIn("[REDACTED]", out)
        self.assertEqual(c.redact_command('TOKEN=ab"cd ef" run'), "TOKEN=[REDACTED] run")  # a spaced quote is no splice

    def test_key_names_with_a_suffix_or_plural_are_redacted(self):  # T-6300 review: _1, _BASE, bare _KEY, plurals
        for text in ("API_KEY_1=abcd run", "OPENAI_KEY=abcd run", "DB_PASSWORDS=abcd run", "TOKEN_BASE=abcd run"):
            self.assertNotIn("abcd", c.redact_command(text), text)
        self.assertEqual(c.redact_command("TOKEN=ab\\ cd run"), "TOKEN=[REDACTED] run")

    def test_more_secret_key_names_and_append_forms_are_redacted(self):  # review: pass, credential, private_key, +=
        self.assertEqual(c.redact_command("PASS=x run"), "PASS=[REDACTED] run")
        self.assertEqual(c.redact_command("DB_CREDENTIAL=x run"), "DB_CREDENTIAL=[REDACTED] run")
        self.assertEqual(c.redact_command("PRIVATE_KEY=x run"), "PRIVATE_KEY=[REDACTED] run")
        self.assertEqual(c.redact_command("TOKEN+=x run"), "TOKEN+=[REDACTED] run")
        self.assertEqual(c.redact_command("API_TOKEN_VALUE=x run"), "API_TOKEN_VALUE=[REDACTED] run")

    def test_a_secret_is_not_left_behind_by_the_next_assignment_or_a_long_name(self):  # T-6300 review
        text = c.redact_command("TOKEN=abc SIGNING_KEY=hunter2 python3 -c 'print(1)'")
        self.assertNotIn("abc", text)
        self.assertNotIn("hunter2", text)
        self.assertNotIn("=hunter2", text)
        self.assertEqual(c.redact_command("PASSPHRASE=a run"), "PASSPHRASE=[REDACTED] run")
        self.assertEqual(c.redact_command("DBPASS=hunter2 run"), "DBPASS=[REDACTED] run")
        long_name = "A" * 70 + "_PASSWORD"
        self.assertEqual(c.redact_command(f'{long_name}="horse battery" run'), f"{long_name}=[REDACTED] run")

    def test_a_bare_secret_flag_whose_value_looks_like_a_path_is_still_redacted_unless_it_is_one(self):  # T-6300 review
        self.assertEqual(c.redact_command("tool --auth AbC/dEf+gh1234 run"), "tool --auth [REDACTED] run")
        self.assertEqual(c.redact_command("tool --auth abc.def.ghi run"), "tool --auth [REDACTED] run")  # a dotted JWT
        self.assertEqual(c.redact_command("tool --key ~/id_rsa run"), "tool --key ~/id_rsa run")  # a path: kept
        self.assertEqual(c.redact_command("tool --key keys/id.pem run"), "tool --key keys/id.pem run")

    def test_basic_auth_password_is_redacted_in_a_command_and_the_prose_redact_keeps_its_forms(self):  # T-6300 review
        self.assertEqual(c.redact_command("curl -u user:hunter2 https://x"), "curl -u user:[REDACTED] https://x")
        self.assertEqual(c.redact_command("curl --user=user:hunter2 x"), "curl --user=user:[REDACTED] x")
        self.assertEqual(c.redact("run DBPASS=hunter2 x"), "run DBPASS=hunter2 x")  # the prose redact has no shell forms

    def test_cmd_for_log_redacts_before_it_cuts_and_flattens_control_characters(self):
        token = "ghp_" + "A" * 36
        text = "x" * 50 + f" {token} tail"
        for width in range(40, 110, 7):  # every cut point: through the token's head, middle and tail
            self.assertNotIn("ghp_A", c.cmd_for_log(text, width))
        self.assertEqual(c.cmd_for_log("TOKEN=a\x1b[31mbc run", 80), "TOKEN=[REDACTED] run")  # plain first
        self.assertEqual(c.cmd_for_log(None, 10), "")
        self.assertLessEqual(len(c.cmd_for_log("y" * 500, 200)), 200)

    def test_quoted_names_and_flags_of_every_shape_are_redacted(self):  # T-6300 review: adversary's shapes
        self.assertEqual(c.redact_command('env "MY_KEY"=hunter2 run'), 'env "MY_KEY"=[REDACTED] run')
        self.assertEqual(c.redact_command("export 'STRIPE_KEY'=abc run"), "export 'STRIPE_KEY'=[REDACTED] run")
        self.assertEqual(c.redact_command("x 'DB_PASSWORD=a word' run"), "x 'DB_PASSWORD=[REDACTED]' run")
        self.assertEqual(c.redact_command("docker run -eTOKEN=abc img"), "docker run -eTOKEN=[REDACTED] img")
        self.assertEqual(c.redact_command("DB_PASSWORD=x mysql --password=abc -e 'select 1'"),
                         "DB_PASSWORD=[REDACTED] mysql --password=[REDACTED] -e 'select 1'")
        self.assertEqual(c.redact_command("gpg --batch --passphrase hunter2 -c f.txt"),
                         "gpg --batch --passphrase [REDACTED] -c f.txt")
        self.assertEqual(c.redact_command("mysql --pass=hunter2 -e x"), "mysql --pass=[REDACTED] -e x")

    def test_a_noisy_flag_with_an_equals_value_and_a_pwd_flag_are_redacted(self):  # T-6300 review: adversary's shapes
        self.assertEqual(c.redact_command("gh-tool --pat=abcdefgh1234 list"), "gh-tool --pat=[REDACTED] list")
        self.assertEqual(c.redact_command("tool --auth=abcd run"), "tool --auth=[REDACTED] run")
        self.assertEqual(c.redact_command("mytool --pwd hunter2secret run"), "mytool --pwd [REDACTED] run")
        self.assertEqual(c.redact_command("mytool --pwd=hunter2 run"), "mytool --pwd=[REDACTED] run")
        self.assertEqual(c.redact_command("tool --key file.pem run"), "tool --key file.pem run")  # a bare space-separated --key is a file
        self.assertEqual(c.redact_command("PWD=/srv/x run"), "PWD=[REDACTED] run")  # the keyword rule blanks pwd= as the base did

    def test_a_prompt_with_an_ordinary_config_assignment_is_not_a_pasted_secret(self):  # T-6300 review
        for text in ("the table uses PRIMARY_KEY=id", "set AUTH_METHOD=basic in the config", "use PAT=x later",
                     "set max_tokens=1024 for the call", "raise MAX_TOKENS=4096 and TOKENS=8"):  # the plural is no secret in prose
            self.assertEqual(c.secret_kinds(text), [], text)
        # the shell forms are no pasted-secret note (hooks._secret_note): redact takes DBPASS=x, secret_kinds names patterns only
        self.assertEqual(c.secret_kinds("run DBPASS=hunter2 now"), [])
        self.assertEqual(c.secret_kinds("run API_KEY=abcd1234 now"), ["a password or secret value"])
        self.assertEqual(c.redact_command("PRIMARY_KEY=id run"), "PRIMARY_KEY=[REDACTED] run")  # the ledger still redacts it
        # T-6300 review round 2: a token word that is not the name's last part is config (TOKEN_BUDGET), not a pasted secret
        self.assertEqual(c.secret_kinds("set TOKEN_BUDGET=4000 and MAX_TOKEN_LIMIT=2048"), [])

    def test_a_bearer_flag_and_unicode_spaces_inside_a_value_are_redacted(self):  # T-6300 review round 2: adversary, edge
        self.assertEqual(c.redact_command("curl --oauth2-bearer abc123token https://x"), "curl --oauth2-bearer [REDACTED] https://x")
        self.assertEqual(c.redact_command("TOKEN=abc def-tail true"), "TOKEN=[REDACTED] true")  # a no-break space is no word break
        self.assertEqual(c.redact_command("TOKEN=abcdef　tail true"), "TOKEN=[REDACTED] true")  # nor an ideographic space

    def test_a_short_password_flag_is_redacted(self):  # T-6300 review: sshpass -p and mysql's glued -p
        self.assertEqual(c.redact_command("sshpass -p hunter2 ssh host"), "sshpass -p [REDACTED] ssh host")
        self.assertEqual(c.redact_command("mysql -u root -psecret123 db"), "mysql -u root -p[REDACTED] db")
        self.assertEqual(c.redact_command("mysql -p -e x"), "mysql -p -e x")  # a prompting -p: the next flag is no value

    def test_a_keyword_followed_by_more_letters_in_one_word_is_not_a_secret_name(self):
        for text in ("TOKENIZER=abc run", "PASSIVE=abc run", "PASSWORDLESS=abc run", "SECRETARY=abc run",
                     "KEYBOARD=us run", "tool --keyboard-layout us", "tool --tokenizer abc run"):
            self.assertEqual(c.redact_command(text), text)

    def test_the_value_is_the_whole_shell_word_and_may_hold_an_equals_sign(self):  # T-6300
        self.assertEqual(c.redact_command("run --password=hun'ter2' x"), "run --password=[REDACTED] x")
        self.assertEqual(c.redact_command("run --password='hun'\"ter2\" x"), "run --password=[REDACTED] x")
        self.assertEqual(c.redact_command("DB_PASSWORD=x=y run"), "DB_PASSWORD=[REDACTED] run")
        self.assertEqual(c.redact_command("tool --passphrase hunter2 run"), "tool --passphrase [REDACTED] run")
        self.assertEqual(c.redact_command("tool --password hunter2 run"), "tool --password [REDACTED] run")
        self.assertEqual(c.redact_command("tool --pass=abc run"), "tool --pass=[REDACTED] run")  # an argparse prefix of --password
        self.assertEqual(c.redact_command("docker run -eTOKEN=abc img"), "docker run -eTOKEN=[REDACTED] img")
        self.assertEqual(c.redact_command("docker run -e TOKEN=abc img"), "docker run -e TOKEN=[REDACTED] img")
        for short in ("TOKEN=a run", "PASS=ab run", "SECRET=xyz run", "tool --token 12 run"):
            self.assertIn("[REDACTED]", c.redact_command(short), short)

    def test_a_long_run_of_name_text_is_linear(self):  # T-6300: no nested \w* in the name scan
        started = time.monotonic()
        c.redact_command("token" * 20000 + "= x")
        self.assertLess(time.monotonic() - started, 0.5)
        started = time.monotonic()
        for text in ("a_token" * 20000 + "= x", "--" + "token-" * 20000 + " x", "TOKEN=" + "'a" * 20000, "-e" * 20000 + "TOKEN"):
            c.redact_command(text)
        self.assertLess(time.monotonic() - started, 2.0)

    def test_review_shapes_short_passwords_bare_flags_prose_and_keyword_values(self):  # T-6300 review, round 2
        self.assertEqual(c.redact_command("mariadb -u root -psecret123 db"), "mariadb -u root -p[REDACTED] db")
        self.assertEqual(c.redact_command("zip -P hunter2 out.zip f"), "zip -P [REDACTED] out.zip f")
        self.assertEqual(c.redact_command("7z x -ps3cret archive.7z"), "7z x -p[REDACTED] archive.7z")
        self.assertEqual(c.redact_command("mytool --pat hunter2secret run"), "mytool --pat [REDACTED] run")
        self.assertEqual(c.redact_command("tool --key file.pem run"), "tool --key file.pem run")  # a path is no secret
        self.assertEqual(c.redact_command("DB_PASSWORD=$(printf '%s' hunter2) ./run"), "DB_PASSWORD=[REDACTED] ./run")
        self.assertEqual(c.redact_command("DB_PASSWORD=`printf hunter2` ./run"), "DB_PASSWORD=[REDACTED] ./run")
        self.assertEqual(c.redact_command('{"passphrase": "abcd"}'), '{"passphrase": "[REDACTED]"}')
        for text in ("set AWS_REGION=eu-west-1 before the deploy", "export SSH_AUTH_SOCK=/run/user/1000/keyring/ssh"):
            self.assertEqual(c.secret_kinds(text), [], text)  # a prompt's benign variable is no pasted secret
        self.assertEqual(c.redact_command("set AWS_REGION=eu-west-1 run"), "set AWS_REGION=eu-west-1 run")  # not a secret name

    def test_a_flag_value_that_starts_with_a_dash_is_redacted_but_a_next_flag_is_not(self):  # T-6300 review
        self.assertEqual(c.redact_command("mycli --password -hunter2 run"), "mycli --password [REDACTED] run")
        self.assertEqual(c.redact_command("tool --password --verbose run"), "tool --password --verbose run")

    def test_a_command_substitution_or_backtick_value_is_redacted_whole(self):  # T-6300 review: a space inside $(…)
        self.assertEqual(c.redact_command("DB_PASSWORD=$(printf '%s' hunter2) ./run"), "DB_PASSWORD=[REDACTED] ./run")
        self.assertEqual(c.redact_command("DB_PASSWORD=`printf '%s' hunter2` ./run"), "DB_PASSWORD=[REDACTED] ./run")
        self.assertEqual(c.redact_command("tool --password $(cat my pass) run"), "tool --password [REDACTED] run")

    def test_a_bare_pass_or_bearer_word_in_prose_is_not_redacted_but_an_assignment_is(self):  # T-6300 review: Pass: tests
        self.assertEqual(c.redact_command("Pass: tests failed"), "Pass: tests failed")
        self.assertEqual(c.redact_command("Bearer: tests failed"), "Bearer: tests failed")
        self.assertEqual(c.redact_command('{"pass": "abcd"}'), '{"pass": "[REDACTED]"}')
        self.assertEqual(c.redact_command("PASS=hunter2 run"), "PASS=[REDACTED] run")

    def test_review_round_three_values_after_equals_long_gaps_and_json_shapes(self):  # T-6300 review, round 3
        self.assertEqual(c.redact_command("curl --token-value=--hunter2 https://x"), "curl --token-value=[REDACTED] https://x")
        self.assertEqual(c.redact_command("tool --password --verbose run"), "tool --password --verbose run")  # a next flag is no value
        long_args = "mysql " + "--opt " * 60 + "-phunter2 db"  # the -p 360 characters after the tool name
        self.assertEqual(c.redact_command(long_args), "mysql " + "--opt " * 60 + "-p[REDACTED] db")
        self.assertEqual(c.redact_command('{"token": "ab"}'), '{"token": "[REDACTED]"}')  # a short quoted value at any length
        self.assertEqual(c.redact_command('{"password": "$(printf \')\') hunter2"}'), '{"password": "[REDACTED]"}')  # quotes in $(…)
        self.assertEqual(c.redact_command('{"password": "`printf hunter2`"}'), '{"password": "[REDACTED]"}')

    def test_a_flag_value_after_a_line_continuation_is_redacted(self):  # T-6300 review
        self.assertEqual(c.redact_command("tool --password \\\n    hunter2 run"), "tool --password [REDACTED] run")

    def test_cmd_for_log_redacts_a_line_start_assignment_after_a_newline(self):  # T-6300 review: plain() joined the lines
        self.assertEqual(c.cmd_for_log("echo done\nSECRET_TOKEN=s3cr3t-value run", 200), "echo done SECRET_TOKEN=[REDACTED] run")

    def test_a_quoted_json_or_key_value_with_a_blank_is_redacted_to_its_quote(self):  # T-6300 review: the first blank leaked
        self.assertEqual(c.redact_command('{"password": "hunter two words"}'), '{"password": "[REDACTED]"}')
        self.assertEqual(c.redact_command("password: 'correct horse battery' x"), "password: '[REDACTED]' x")

    def test_quoted_values_end_at_their_quote_and_glued_basic_auth_is_redacted(self):  # T-6300 review
        self.assertEqual(c.redact_command('{"password": "it\'s secret"}'), '{"password": "[REDACTED]"}')
        self.assertEqual(c.redact_command('{"token": "ab\\"cd"}'), '{"token": "[REDACTED]"}')
        self.assertEqual(c.redact_command("curl -uadmin:hunter2 https://x"), "curl -uadmin:[REDACTED] https://x")
        self.assertEqual(c.redact_command("git push -u origin HEAD:main"), "git push -u origin HEAD:main")

    def test_basic_auth_with_a_quoted_user_or_a_numeric_password_is_redacted(self):  # T-6300 review: adversary, intent
        self.assertEqual(c.redact_command('curl -u "john doe:hunter2" https://x'), 'curl -u "john doe:[REDACTED]" https://x')
        self.assertEqual(c.redact_command("docker run --user bob:1234 img"), "docker run --user bob:[REDACTED] img")
        self.assertEqual(c.redact_command("curl --user 1234:5678 https://x"), "curl --user 1234:[REDACTED] https://x")  # never a leak
        self.assertEqual(c.redact_command("docker run --user 1000:1000 img"), "docker run --user 1000:[REDACTED] img")  # over-redacts

    def test_t7823_docker_login_password_is_redacted(self):  # T-8444: T-7823, already green: the -p rule holds its ticket
        self.assertEqual(c.cmd_for_log("docker login -p <password> reg.io", 200), "docker login -p [REDACTED] reg.io")
        self.assertEqual(c.cmd_for_log('docker login -p "pa ss" reg.io', 200), "docker login -p [REDACTED] reg.io")

    def test_t7824_a_quoted_basic_auth_password_with_a_space_leaves_no_word_of_the_secret(self):  # T-8444: T-7824, red
        self.assertEqual(c.redact_command('curl -u "john:pa ss word" https://x'), 'curl -u "john:[REDACTED]" https://x')
        self.assertEqual(c.redact_command("curl -u 'john:pa ss word' https://x"), "curl -u 'john:[REDACTED]' https://x")
        self.assertEqual(c.redact_command('curl -u "john doe:hunter2" https://x'), 'curl -u "john doe:[REDACTED]" https://x')
        self.assertEqual(c.redact_command('curl -u "john doe":hunter2 https://x'), 'curl -u "john doe":[REDACTED] https://x')
        self.assertEqual(c.redact_command("curl -u 'john:pa'\"ss word\" https://x"), "curl -u 'john:[REDACTED] https://x")  # joined words

    def test_t7825_an_env_assignment_in_quotes_keeps_the_text_after_its_closing_quote(self):  # T-8444: T-7825, red
        self.assertEqual(c.redact_command('env "PASS=hunter2" run'), 'env "PASS=[REDACTED]" run')
        self.assertEqual(c.redact_command('env "MY_KEY=hunter2 x" run'), 'env "MY_KEY=[REDACTED]" run')
        self.assertEqual(c.redact_command("env 'PASS=a b' run --flag x"), "env 'PASS=[REDACTED]' run --flag x")
        self.assertEqual(c.redact_command('env "MY_KEY=" run'), 'env "MY_KEY=" run')  # an empty value holds no secret
        self.assertEqual(c.redact_command('env "PASS=ab"cd run'), 'env "PASS=[REDACTED] run')  # cd is the same word: the secret
        self.assertNotIn("hunter2", c.redact_command('env "MY_KEY="hunter2 run'))  # the quotes join: the value is the secret

    def test_a_quote_inside_a_quoted_value_that_is_not_followed_by_a_boundary_does_not_end_it(self):  # T-6300 review: adversary
        self.assertNotIn("def", c.redact_command(r'TOKEN=\"abc\"def\" run'))
        self.assertEqual(c.redact_command(r'SECRET_TOKEN=\"x\" true'), "SECRET_TOKEN=[REDACTED] true")

    def test_the_command_only_words_stay_out_of_prose_redaction(self):  # T-6300 review: intent, the prose rule is unchanged
        self.assertEqual(c.redact('{"credential": "abc def"}'), '{"credential": "abc def"}')
        self.assertEqual(c.redact_command('{"credential": "abc def"}'), '{"credential": "[REDACTED]"}')
        self.assertEqual(c.redact('{"passphrase": "hunter2"}'), '{"passphrase": "hunter2"}')

    def test_a_short_quoted_value_is_kept_by_prose_redact_and_redacted_in_a_command(self):  # T-6300 review: prose floor
        self.assertEqual(c.redact('{"token": "x"}'), '{"token": "x"}')  # prose keeps its 4-character floor
        self.assertEqual(c.redact('{"token": "abcd"}'), '{"token": "[REDACTED]"}')
        self.assertEqual(c.redact_command('{"token": "x"}'), '{"token": "[REDACTED]"}')  # a command takes any length

    def test_a_basic_auth_password_quoted_after_its_colon_is_redacted_whole(self):  # T-6300 review: quoted after the colon
        self.assertEqual(c.redact_command("curl -u user:'p@ss!' https://x"), "curl -u user:[REDACTED] https://x")
        self.assertEqual(c.redact_command('curl --user=user:"p w" https://x'), "curl --user=user:[REDACTED] https://x")
        self.assertNotIn("ss", c.redact_command('curl -u user:pa"ss"'))

    def test_an_openssl_passin_or_passout_pass_word_is_redacted(self):  # T-6300 review: -passin pass:SECRET
        self.assertEqual(c.redact_command("openssl rsa -in k.pem -passin pass:hunter2 -out o"),
                         "openssl rsa -in k.pem -passin [REDACTED] -out o")
        self.assertEqual(c.redact_command("openssl enc -passout pass:s3cr3t -e"), "openssl enc -passout [REDACTED] -e")

    def test_a_password_starting_with_a_dash_after_a_short_password_flag_is_redacted(self):  # T-6300 review
        self.assertEqual(c.redact_command("sshpass -p -secret ssh host"), "sshpass -p [REDACTED] ssh host")
        self.assertEqual(c.redact_command("zip -P -secret out.zip f"), "zip -P [REDACTED] out.zip f")
        self.assertEqual(c.redact_command("mysql -p-secret123 db"), "mysql -p[REDACTED] db")
        self.assertEqual(c.redact_command("mysql -p -e x"), "mysql -p -e x")  # a prompting -p: the next flag is no value

    def test_a_dotted_flag_name_with_a_short_value_is_redacted(self):  # T-6300 review: the flag rule stopped at the dot
        self.assertEqual(c.redact_command("tool --db.password=abc run"), "tool --db.password=[REDACTED] run")

    def test_a_hyphenated_mariadb_or_mysql_tool_and_a_continuation_line_short_password_are_redacted(self):  # T-6300 review
        self.assertEqual(c.redact_command("mariadb-dump -u root -p hunter2 shop"), "mariadb-dump -u root -p [REDACTED] shop")
        self.assertEqual(c.redact_command("sshpass \\\n -p hunter2 ssh host"), "sshpass \\\n -p [REDACTED] ssh host")


class EvidenceRedacts(HookCase):
    """T-6300: a secret-named assignment in a command (KEY=… cmd) never reaches ledger.jsonl or the brief's evidence,
    whichever writer records it: sampo task evidence --run, the hook's auto-evidence (as T-5686's events redact)."""
    LEAK = "SECRET_TOKEN=x"  # a one-character value: the four-character floor in redact let it through

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.tid = self.task()  # its criterion 1 is `pytest`
        self.ledger = os.path.join(self.project().dir, "ledger.jsonl")

    def ledger_text(self):
        with open(self.ledger, encoding="utf-8") as f:
            return f.read()

    def evidence_text(self):
        return "\n".join(c.find_brief(self.project(), self.tid).evidence())

    def test_a_cli_run_with_a_secret_assignment_is_stored_redacted(self):
        self.fm("focus", self.tid)
        self.fm("task", "evidence", self.tid, "--step", "1", "--run", f"{self.LEAK} true")
        self.assertIn('"event": "evidence"', self.ledger_text())
        self.assertNotIn(self.LEAK, self.ledger_text())
        self.assertNotIn(self.LEAK, self.evidence_text())
        self.assertIn("SECRET_TOKEN=[REDACTED]", self.evidence_text())

    def test_the_hooks_auto_evidence_is_stored_redacted(self):
        _fixture_runner(self.repo)
        run = "python3 plugin/tests/run.py test_a"
        self.fm("task", "ac", self.tid, "add", "suite passes", "--verify", run)
        ok = {"stdout": "Ran 3 tests in 0.1s\n\nOK", "stderr": "", "interrupted": False}
        self.hook("PostToolUse", {"tool_name": "Bash", "tool_input": {"command": f"{self.LEAK} {run}"},
                                  "tool_response": ok})
        self.assertIn('"auto": true', self.ledger_text())
        self.assertNotIn(self.LEAK, self.ledger_text())
        self.assertNotIn(self.LEAK, self.evidence_text())

    def test_the_runner_evidence_of_a_verify_with_a_secret_is_stored_redacted(self):  # review: the runner writer
        from sampo import hooks
        tid = self.task("Ship the fix", steps=("fix",))  # a step the runner's red-step word doesn't name
        _fixture_runner(self.repo)
        run = f"{self.LEAK} python3 plugin/tests/run.py test_a"
        self.fm("task", "ac", tid, "add", "suite passes", "--verify", run)
        ok = {"stdout": "Ran 3 tests in 0.1s\n\nOK", "stderr": "", "interrupted": False}
        p = self.project()
        hooks._runner_evidence({"session_id": "sess-1", "tool_response": ok}, p, c.find_brief(p, tid), run)
        self.assertIn('"auto": "runner"', self.ledger_text())
        self.assertNotIn(self.LEAK, self.ledger_text())
        self.assertNotIn(self.LEAK, "\n".join(c.find_brief(p, tid).evidence()))

    def test_check_evidence_on_every_step_with_a_secret_is_stored_redacted(self):  # review: the check --evidence writer
        from sampo import cli
        p = self.project()
        cmd = f"{self.LEAK} python3 plugin/tests/run.py test_a"
        result = c.run_result(0, "Ran 3 tests\n\nOK")

        def add(b, step, ac):
            b.add_evidence(cmd, result, step=step, ac=ac, ran=True)
        args = type("A", (), {"evidence": self.tid, "all_steps": True, "step": None, "ac": None})
        cli._record_check(p, args, add, cmd, result)
        self.assertIn('"event": "evidence"', self.ledger_text())
        self.assertNotIn(self.LEAK, self.ledger_text())
        self.assertNotIn(self.LEAK, self.evidence_text())

    def test_a_secret_cut_by_the_hooks_200_character_limit_is_still_redacted(self):
        """The hook cut the command to 200 characters before redacting it, so a token straddling the cut kept its head."""
        _fixture_runner(self.repo)
        run = "python3 plugin/tests/run.py test_a"
        self.fm("task", "ac", self.tid, "add", "suite passes", "--verify", run)
        token = "ghp_" + "A" * 36  # a GitHub token: the pattern needs 20 characters after its prefix
        pad = "x" * 186  # the token starts at character 190 of "P='<pad> <token>'", so the cut at 200 splits it
        cmd = f"P='{pad} {token}' {run}"  # an env prefix (_WRAP strips it), so the run still matches its criterion
        ok = {"stdout": "Ran 3 tests in 0.1s\n\nOK", "stderr": "", "interrupted": False}
        self.hook("PostToolUse", {"tool_name": "Bash", "tool_input": {"command": cmd}, "tool_response": ok})
        self.assertIn('"auto": true', self.ledger_text())
        self.assertNotIn("ghp_A", self.ledger_text())

    def test_the_ledger_writer_redacts_any_event_data(self):  # review: every event passes log_event's redact_obj
        c.log_event(self.project(), "probe", task=self.tid, data={"cmd": f"{self.LEAK} true"})
        self.assertIn('"event": "probe"', self.ledger_text())
        self.assertNotIn(self.LEAK, self.ledger_text())

    def test_a_long_check_command_finds_the_key_of_its_own_evidence_row(self):  # T-6300 review: keys past 200 characters
        from sampo import cli
        p = self.project()
        cmd = "python3 plugin/tests/run.py " + "test_a " * 40  # over 200 characters, no secret
        c.log_event(p, "evidence", task=self.tid, data={"step": 1, "cmd": cmd, "result": "exit 0"})
        row = [json.loads(x) for x in self.ledger_text().splitlines() if '"event": "evidence"' in x][-1]
        stored = row["data"]["cmd"]
        self.assertGreater(len(stored), 200)
        self.assertIn(stored, cli._ledger_keys(cmd))  # the warning's lookup keys hold the form the row was written in

    def test_the_run_ledgers_key_hides_shell_form_secrets_and_reuse_still_matches_it(self):
        """T-10828 review (adversary, MEDIUM): the ran_green/ran_red record's whole-command key was c.redact(base), which
        keeps the shell forms (`-p hunter2`, `-u user:pw`), so `sshpass -p hunter2 pytest` reached ledger.jsonl in plain
        text. The key is redact_command's now, and the reuse that matches it (cli._green_reuse) spells it the same way."""
        import inspect

        from sampo import cli, hooks
        self.assertNotIn("hunter2", c.redact_command("sshpass -p hunter2 python3 -m pytest"))
        writer, reader = inspect.getsource(hooks._run_seen), inspect.getsource(cli._green_reuse)
        # and spaced as the reader spaces it (review LOW: a double space was written as one key and read as another)
        self.assertIn('key = c.redact_command(" ".join(base.split()))', writer, "the ledger key keeps shell-form secrets")
        self.assertIn("want = c.redact_command(want)", reader, "reuse would no longer find the key it wrote")
        # review MEDIUM: a redacted key is shared by every secret it hid, so a command carrying one is never reused
        self.assertIn("[REDACTED]", c.redact_command("python3 -m pytest --password hunter2"))
        self.assertIn('if "[REDACTED]" in want:', reader)

    def test_every_ledger_cmd_is_written_through_cmd_for_log(self):  # T-6300: the class, not 22 instances
        """A cut before the redact keeps the head of a secret that straddles the cut, and a redact then a cut by hand is
        one more spelling to get wrong. Every "cmd" a dict carries (and the sig and do of a fixes `add`) is either a
        plain name (log_event redacts it whole, uncut) or built by cmd_for_log: no fit, slice or redact of its own."""
        import ast
        lib = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib", "sampo")
        bad, seen = [], 0

        def callee(node):
            f = node.func if isinstance(node, ast.Call) else None
            return f.attr if isinstance(f, ast.Attribute) else f.id if isinstance(f, ast.Name) else ""

        def by_hand(value):  # a cut or a redact outside every cmd_for_log call in the value
            if isinstance(value, ast.Call) and callee(value) == "cmd_for_log":
                return False
            if isinstance(value, ast.Subscript) and isinstance(value.slice, ast.Slice):
                return True
            if isinstance(value, ast.Attribute):  # T-6300 review: "cmd": args.run is a raw field read, never redacted
                return True
            if isinstance(value, ast.Call) and callee(value) in ("fit", "redact", "redact_command", "redact_local"):
                return True  # T-6300 review: a redact of its own is a spelling to get wrong, as a cut is
            # T-6300 review: a call's own callee (" ".join, c.fit) is no raw field: only its arguments are looked at
            return any(by_hand(x) for x in ast.iter_child_nodes(value) if not (isinstance(value, ast.Call) and x is value.func))

        # the stored commands that are raw on purpose: report_oracle's case list: the command is run in the bwrap sandbox,
        # never written; its report goes through cmd_for_log (replay.py's found line)
        # custompanels._def_from: a panel's {"cmd": ARGV} is the argv the panel runs (custompanels.py:349), so it is stored
        # raw in the user's def file, never a ledger line; redacting it would break the panel
        # (T-6364: hooks._stamp_lastcmd is no longer exempt: its file is a state file, written through cmd_for_log)
        raw_on_purpose = {("replay.py", "report_oracle"), ("custompanels.py", "_def_from")}

        def inside(node, parents):  # the name of the function a node sits in
            while node is not None:
                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    return node.name
                node = parents.get(id(node))
            return ""

        def template(node, parents):  # {"fmt": {"cmd": f'sampo task ac …'}}: a command to type, not one that ran
            up = parents.get(id(node))
            if isinstance(up, ast.Dict):
                return any(v is node and isinstance(k, ast.Constant) and k.value == "fmt" for k, v in zip(up.keys, up.values))
            return False

        for name in sorted(os.listdir(lib)):
            if not name.endswith(".py"):
                continue
            with open(os.path.join(lib, name), encoding="utf-8") as f:
                tree = ast.parse(f.read())
            parents = {id(k): n for n in ast.walk(tree) for k in ast.iter_child_nodes(n)}
            for node in ast.walk(tree):
                if not isinstance(node, ast.Dict):
                    continue
                up = parents.get(id(node))
                keys = {"cmd"} | ({"sig", "do"} if callee(up) == "add" else set())
                for k, v in zip(node.keys, node.values):
                    if isinstance(k, ast.Constant) and k.value in keys and not template(node, parents):
                        seen += 1
                        if by_hand(v) and (name, inside(node, parents)) not in raw_on_purpose:
                            bad.append(f"{name}:{v.lineno}")
        self.assertGreater(seen, 30)  # the scan reads the writers: a rename of the key must not empty it
        self.assertEqual(bad, [])

    def test_the_fixes_store_cuts_after_redacting_its_sig_do_and_cmd(self):  # T-6300: fixes.py cut first
        from sampo import fixes
        token = "ghp_" + "B" * 36
        # each field's token starts a few characters before its cut (160 for the sig, 300 for the do and the cmd)
        self.teach(f"{'s' * 140} {token}", "--do", f"{'d' * 280} {token}", "--run", f"{'c' * 280} {token}")
        stored = []
        for path in fixes.stores(self.project()):
            if os.path.exists(path):
                with open(path, encoding="utf-8") as f:
                    stored.append(f.read())
        self.assertTrue(stored and any("ddd" in t for t in stored), stored)
        self.assertNotIn("ghp_B", "\n".join(stored))

    def test_the_secret_vocabulary_is_one(self):  # T-6300: env names, --flags and JSON keys agree, sandbox.secret too
        from sampo import sandbox
        for name in ("PRIVATE_KEY", "DB_CREDENTIAL", "GPG_PASSPHRASE", "DB_PWD", "MYSQLPWD", "SSHPASS", "DBPASS", "TOKEN",
                     "API_KEY", "NGROK_AUTHTOKEN", "CLIENT_SECRET"):
            self.assertTrue(c.secret_name(name), name)
        for name in ("AWS_REGION", "AWS_DEFAULT_REGION", "SSH_AUTH_SOCK"):  # T-6300 review: not secrets for the ledger
            self.assertFalse(c.secret_name(name), name)
        # T-6300 review: the job's env scrub keeps its own, wider rule (sandbox.secret: a keyword anywhere in a name), so
        # the ledger's narrower one doesn't reach it: DB_PASSWORDVALUE is still scrubbed from a job
        for name in ("PRIVATE_KEY", "GPG_PASSPHRASE", "DB_PWD", "TOKEN", "API_KEY", "NGROK_AUTHTOKEN", "CLIENT_SECRET",
                     "AWS_REGION", "SSH_AUTH_SOCK", "GPG_AGENT_INFO", "DBUS_SESSION_BUS_ADDRESS", "DB_PASSWORDVALUE"):
            self.assertTrue(sandbox.secret(name), name)
        for name in ("PWD", "OLDPWD", "KEYBOARD", "MONKEY", "PASSIVE", "HOME"):
            self.assertFalse(c.secret_name(name), name)
            self.assertFalse(sandbox.secret(name), name)
        for name in ("SECRETARY", "TOKENIZERS_PARALLELISM"):
            self.assertFalse(c.secret_name(name), name)  # the ledger keeps a word that only starts with a keyword
        # the same name in each spelling
        for name, flag, key in (("PRIVATE_KEY", "--private-key", "private_key"), ("DB_CREDENTIAL", "--db-credential", "db_credential"),
                                ("GPG_PASSPHRASE", "--gpg-passphrase", "gpg_passphrase"), ("DB_PASSWORD", "--db-password", "db_password")):
            self.assertEqual(c.redact_command(f"{name}=abcd run"), f"{name}=[REDACTED] run")
            self.assertEqual(c.redact_command(f"tool {flag} abcd run"), f"tool {flag} [REDACTED] run")
            self.assertEqual(c.redact_command(f'{{"{key}": "abcd"}}'), f'{{"{key}": "[REDACTED]"}}')
        self.assertEqual(c.redact_command('{"pwd": "/srv/x", "tokens": 1234}'), '{"pwd": "[REDACTED]", "tokens": 1234}')
        long_name = "A" * 200 + "_TOKEN"
        self.assertEqual(c.redact_command(f"{long_name}=abc run"), f"{long_name}=[REDACTED] run")

    def test_secret_kinds_names_patterns_and_the_pasted_secret_note_follows_it(self):  # T-6300: no shell form in the note
        self.assertEqual(c.secret_kinds("run"), [])
        self.assertEqual(c.secret_kinds("DB_PASSWORD=hunter2 run"), ["a password or secret value"])
        self.assertEqual(c.secret_kinds("SECRET_TOKEN=x run"), [])  # a value under the keyword pattern's floor: redact takes it
        self.assertEqual(c.secret_kinds("add a --password flag to the CLI"), [])  # prose, not a pasted secret
        from sampo import hooks
        self.assertIn("Pasted secret", hooks._secret_note("export DB_PASSWORD=hunter2"))
        self.assertEqual(hooks._secret_note("add a --password flag to the CLI"), "")

    def test_a_prompt_note_names_a_pasted_secret_key_and_not_an_env_assignment(self):  # T-6300 review: no new note
        from sampo import hooks
        self.assertEqual(hooks._secret_note("run TOKEN=abc make"), "")
        self.assertEqual(hooks._secret_note("run DBPASS=hunter2 make"), "")
        self.assertIn("Pasted secret", hooks._secret_note('{"password": "hunter2 abc"}'))

    def test_a_secret_flag_with_a_version_suffix_is_redacted(self):  # T-6300 review: secret_name read only the V2 part
        self.assertEqual(c.redact_command("tool --token-v2=hunter2 run"), "tool --token-v2=[REDACTED] run")
        self.assertEqual(c.redact_command("tool --password-1 hunter2 run"), "tool --password-1 [REDACTED] run")
        self.assertFalse(c.secret_name("token-file", last=True))  # a path, not a secret: the version rule is no widening

    def test_the_job_env_scrub_keeps_its_wider_rule_for_a_secret_word_inside_a_name(self):  # T-6300 review
        from sampo import sandbox
        self.assertTrue(sandbox.secret("DB_PASSWORDVALUE"))
        self.assertTrue(sandbox.secret("GITHUB_TOKEN"))

    def test_prose_written_with_redact_keeps_words_that_look_like_shell_forms(self):  # T-6300 review: assumption text
        prose = "assumed mysql -p is set and the sshpass -p flag is unused"
        self.assertEqual(c.fit(c.redact(prose), 300), prose)  # the prose writers take redact, never cmd_for_log


class StateFilesRedact(HookCase):
    """T-6347, T-6364: a planted token reaches no file in the project's state folder. Each writer that keeps a command
    (evidence, the hooks' auto evidence, the affected-tests record, the fix recall store, the guard's lastcmd stamp) is
    run with the token in its command, then every state file is searched for it. The pilot's fix answer is cut only
    after it is redacted: a private key cut at the bound is no longer one, so its head would stay."""
    TOKEN = "ghp_" + "A" * 36  # a GitHub token: redact's pattern, 20 characters after the prefix

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.tid = self.task()
        self.p = self.project()

    def state_text(self):  # the project's folder and the shared state folder (fixes.py keeps its store there)
        out = []
        for top in (self.p.dir, c.state_dir()):
            for root, _, names in os.walk(top):
                for name in names:
                    try:
                        with open(os.path.join(root, name), encoding="utf-8") as f:
                            out.append(f.read())
                    except (OSError, UnicodeDecodeError):
                        pass
        return "\n".join(out)

    def test_the_evidence_run_stores_no_token(self):  # cli.py: task evidence --run
        self.fm("focus", self.tid)
        self.fm("task", "evidence", self.tid, "--step", "1", "--run", f"echo {self.TOKEN}")
        self.assertIn('"event": "evidence"', self.state_text())
        self.assertNotIn(self.TOKEN, self.state_text())

    def test_the_hooks_auto_evidence_stores_no_token(self):  # hooks.py: _auto_evidence
        _fixture_runner(self.repo)
        run = "python3 plugin/tests/run.py test_a"
        self.fm("task", "ac", self.tid, "add", "suite passes", "--verify", run)
        ok = {"stdout": "Ran 3 tests in 0.1s\n\nOK", "stderr": "", "interrupted": False}
        self.hook("PostToolUse", {"tool_name": "Bash", "tool_input": {"command": f"P={self.TOKEN} {run}"},
                                  "tool_response": ok})
        self.assertIn('"auto": true', self.state_text())
        self.assertNotIn(self.TOKEN, self.state_text())

    def test_the_affected_tests_record_stores_no_token(self):  # ambient.py: _record and _write_pass
        from sampo import ambient
        ambient._record(self.p, f"P={self.TOKEN} python3 -m pytest -q", ["test_a"], 0, "1 passed")
        self.assertNotIn(self.TOKEN, self.state_text())

    def test_the_gate_flake_ledger_holds_no_token(self):  # T-6850: core.note_flakes keys a failing gate by its command
        c.note_flakes(self.p, [(f"P={self.TOKEN} python3 -m pytest", 1, "FAILED test_a")], "tree-1")
        self.assertIn("pytest", self.state_text())  # the ledger was written: the check below is not vacuous
        self.assertNotIn(self.TOKEN, self.state_text())

    def test_the_fix_recall_store_holds_no_token(self):  # fixes.py: on_failure and on_success
        from sampo import fixes
        fixes.on_failure(self.p, "sess-1", f"echo {self.TOKEN} && false", "boom")
        fixes.on_success(self.p, "sess-1", f"echo {self.TOKEN} && true")
        self.assertIn("echo", self.state_text())  # the store was written: the check below is not vacuous
        self.assertNotIn(self.TOKEN, self.state_text())

    def test_the_guard_lastcmd_stamp_holds_no_token(self):  # T-6364: hooks._stamp_lastcmd wrote the raw command
        from sampo import hooks
        hooks._stamp_lastcmd(self.p, self.tid, f"echo {self.TOKEN}")
        self.assertNotIn(self.TOKEN, self.state_text())

    def test_the_pilots_fix_answer_is_cut_only_after_redaction(self):  # T-6364: lanepilot _answer cut before it redacted
        from sampo import lanepilot
        # a key block whose end sits past the 20000-character slice: cut there, it is no key and its head would stay
        text = "-----BEGIN PRIVATE KEY-----" + "M" * 19950 + "\n-----END PRIVATE KEY-----"  # pragma: allowlist secret
        self.assertNotIn("BEGIN PRIVATE KEY", lanepilot._answer(text))
