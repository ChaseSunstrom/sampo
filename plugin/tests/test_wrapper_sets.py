"""T-5383: every sampo scan's command-wrapper set reads one table. The table is fmguard._WRAPPER_SPEC's names that are not
runners (a runner's words are the command that runs, so skipping it would read the wrong command). core.WRAPPER_NAMES is
that set, spelled once; hooks, cost, smith and sinks hold the same object, and this test fails when the spec and it drift."""
from helpers import SampoTestCase

import fmguard
from sampo import core as c, cost, hooks, sinks, smith

# rustup is kind 'own' in the spec, but it strips only `rustup run TOOLCHAIN`: skipped as a plain prefix, the scans would
# read `run` as the command word (`rustup run stable pytest` is no test run). So the shared set leaves it out.
# flock's first positional is its lock file, not the command: skipped as a plain prefix, the scans read the lock file as the
# command word (`flock /tmp/pytest python3 publish.py` ran as a test). The base never skipped it, so the shared set leaves it out.
_NOT_A_PLAIN_PREFIX = frozenset(("rustup", "flock"))


class WrapperSetsSingleSource(SampoTestCase):
    def test_wrapper_sets_single_source(self):
        want = frozenset(n for n, (kind, _) in fmguard._WRAPPER_SPEC.items()
                         if kind != "runner" and n not in _NOT_A_PLAIN_PREFIX)
        self.assertEqual(c.WRAPPER_NAMES, want, "core.WRAPPER_NAMES drifted from fmguard._WRAPPER_SPEC's non-runners")
        for mod, attr in ((hooks, "_CMD_WRAPPERS"), (cost, "_WRAPPERS"), (smith, "_WRAPPERS"), (sinks, "_WRAPPERS")):
            with self.subTest(module=mod.__name__):
                self.assertIs(getattr(mod, attr), c.WRAPPER_NAMES)

    def test_the_installer_scan_and_the_strip_read_the_one_spec(self):  # T-4943: one table, both readers
        from unittest import mock
        with mock.patch.dict(fmguard._WRAPPER_SPEC, {"zzrunner": ("runner", ())}):
            self.assertTrue(fmguard._skips_to_runner("zzrunner"), "the installer scan reads the spec")
        with mock.patch.dict(fmguard._WRAPPER_SPEC, {"zzstrip": ("strip", ())}):
            self.assertEqual(fmguard._strip_wrappers(["zzstrip", "install.sh"])[0], ["install.sh"], "the strip reads it too")
        self.assertFalse(fmguard._skips_to_runner("zzstrip"), "restored after the patch")

    def test_a_sudo_valued_flag_hides_the_command_word_so_it_is_no_test_run(self):
        # sudo -u USER takes a value: after the flag the command word is unknown, so the part is not a test run (the
        # pre-T-5383 answer; reading `pytest` past `-u` let `sudo -u pytest rm -rf /tmp/x` count as a test run).
        self.assertFalse(c._is_test_run("sudo -u pytest rm -rf /tmp/x"))
        self.assertFalse(c._is_test_run("sudo -u root pytest -k x"))
        self.assertFalse(c._is_test_run("doas -u root pytest"))
        self.assertFalse(c._is_test_run("sudo pytest -k x"))  # T-8421: sudo is never a test run, flags or none

    def test_a_valued_flag_after_a_wrapper_hides_the_command_word_so_it_is_no_test_run(self):
        # review (T-5383): a wrapper's VALUED flag (env -u, exec -a, time -o, xargs -I, npx -p) takes the next word, so the
        # command word is unknown; `env -u pytest python3 publish.py` ran publish.py, not a test
        self.assertFalse(c._is_test_run("env -u pytest python3 publish.py"))
        self.assertFalse(c._is_test_run("exec -a pytest python3 publish.py"))
        self.assertFalse(c._is_test_run("time -o pytest python3 publish.py"))
        self.assertFalse(c._is_test_run("xargs -I pytest python3 publish.py"))
        self.assertFalse(c._is_test_run("npx -p pytest python3 publish.py"))
        self.assertFalse(c._is_test_run("sudo env -u pytest python3 publish.py"))
        self.assertFalse(c._is_test_run("env -i -u pytest python3 publish.py"))  # a boolean flag before a valued one
        self.assertFalse(c._is_test_run("sudo --user pytest rm -rf /tmp/x"))  # a long valued flag, its value spaced
        self.assertFalse(c._is_test_run("sudo -iu pytest rm -rf /tmp/x"))  # a cluster whose valued letter is last
        self.assertTrue(c._is_test_run("env pytest -k x"))  # no flag: still a test run

    def test_a_boolean_flag_after_a_wrapper_keeps_the_test_run(self):
        # review (T-5383): the base read these as test runs; a flag that takes no value does not hide the command word
        self.assertTrue(c._is_test_run("time -p pytest -k x"))
        self.assertTrue(c._is_test_run("env -i pytest -k x"))
        self.assertTrue(c._is_test_run("env -i PATH=/usr/bin:/bin python3 plugin/tests/run.py test_x"))
        self.assertTrue(c._is_test_run("env -i -0 pytest -k x"))  # two boolean flags in a row
        self.assertTrue(c._is_test_run("nice -10 pytest -k x"))  # nice's priority is no value

    def test_nice_with_a_separate_priority_value_is_still_a_test_run(self):  # T-14988
        # nice -n 10 takes the priority as the next word; the command after it is the test run
        self.assertTrue(c._is_test_run("nice -n 10 python3 plugin/tests/run.py test_x"))
        self.assertFalse(c._is_test_run("nice -n 10 rm -rf /tmp/x"))  # the same skip is no test run for rm

    def test_a_dotdot_test_script_path_and_a_sudo_run_are_no_test_run(self):  # T-8421 (T-7596)
        # a `..` climbs out of the tests folder the name reads as, so the script that runs is not a test; sudo runs as root
        self.assertFalse(c._is_test_run("python3 tests/../../tmp/evil/run.py"))
        self.assertFalse(c._is_test_run("python3 plugin/tests/../../evil/run.py test_x"))
        self.assertFalse(c._is_test_run("sudo python3 plugin/tests/run.py test_x"))
        self.assertTrue(c._is_test_run("python3 plugin/tests/run.py test_x"))
        self.assertTrue(c._is_test_run("python3 plugin/tests/a..b/run.py test_x"))

    def test_a_python_dash_reads_the_script_from_stdin_so_it_is_no_test_run(self):
        # adversary (T-6797): `python - tests/run.py` runs the text piped to it, not the file named after the dash
        self.assertFalse(c._is_test_run("python - tests/run.py"))
        self.assertFalse(c._is_test_run("python3 -u - tests/x/run.py"))
        self.assertFalse(c._is_test_run("python -- - tests/run.py"))
        self.assertTrue(c._is_test_run("python3 -u tests/run.py test_x"))  # a flag that is no dash: still a test run

    def test_a_python_valued_option_hides_the_script_so_it_is_no_test_run(self):
        # security review (T-6797): python -W takes the word after it, so `python -W tests/run.py evil.py` runs evil.py
        self.assertFalse(c._is_test_run("python -W tests/run.py evil.py"))
        self.assertFalse(c._is_test_run("python -X dev tests/run.py"))
        self.assertFalse(c._is_test_run("python -- tests/run.py"))
        self.assertFalse(c._is_test_run("python -Wignore tests/run.py evil.py"))
        self.assertTrue(c._is_test_run("python3 -u -m pytest -k x"))  # boolean flags before -m: still pytest

    def test_a_flock_lock_file_is_no_test_run(self):
        # review (T-6797): flock's lock file is its first operand; read as the command word it made a publish a test run
        self.assertFalse(c._is_test_run("flock /tmp/pytest python3 publish.py"))
        self.assertFalse(c._is_test_run("flock tests/run.py python3 publish.py"))
        self.assertTrue(c._is_test_run("python3 -P plugin/tests/run.py test_x"))  # -P is a boolean flag (python 3.11)

    def test_a_consumer_reads_through_a_shared_wrapper_it_used_to_read_as_the_command(self):
        # review (T-6797): hooks read the shared set, so xargs and doas (not in its old list) now pass through to the verb
        self.assertTrue(hooks._runs_ci_watch("xargs -0 sampo ci-watch"))
        self.assertTrue(hooks._runs_ci_watch("doas sampo ci-watch"))
        self.assertFalse(hooks._runs_ci_watch("echo xargs sampo ci-watch"))

    def test_the_boolean_flag_table_names_only_wrappers_in_the_shared_set(self):
        self.assertTrue(set(c._WRAPPER_BOOL_FLAGS) <= c.WRAPPER_NAMES)

    def test_every_boolean_flag_of_each_wrapper_is_no_valued_flag_in_the_guard_spec(self):
        # review (T-6797): a flag the guard spec gives a value must never read as a boolean one here
        for name, flags in c._WRAPPER_BOOL_FLAGS.items():
            valued = fmguard._WRAPPER_SPEC[name][1]
            for f in flags:
                self.assertNotIn(f if f.startswith("--") else "-" + f, valued, f"{name} {f} is valued in the guard spec")

    def test_every_boolean_flag_table_entry_keeps_the_test_run(self):
        # review (T-6797): one True per table entry, so an entry dropped or mistyped fails here, not silently
        # T-7596: sudo's entry reads past its flags elsewhere, but a run as root is never the project's test run
        for name, flags in c._WRAPPER_BOOL_FLAGS.items():
            for f in sorted(flags):
                flag = f if f.startswith("--") else "-" + f
                with self.subTest(wrapper=name, flag=flag):
                    self.assertEqual(c._is_test_run(f"{name} {flag} pytest -k x"), name != "sudo")

    def test_the_timeout_duration_is_its_first_word_and_a_flag_after_it_is_no_test_run(self):
        self.assertTrue(c._is_test_run("timeout -v 10 pytest -k x"))  # a boolean flag before the duration
        self.assertFalse(c._is_test_run("timeout 10 -v pytest -k x"))  # after the duration: its option parsing is unknown
        self.assertFalse(c._is_test_run("timeout -s KILL pytest -k x"))
        self.assertFalse(c._is_test_run("timeout 10 1 pytest -k x"))  # the command is `1`, not pytest

    def test_a_valued_flag_of_env_or_xargs_is_no_test_run(self):
        # review (T-6797): the guard spec gives env and xargs no valued flags, so these are listed here by hand
        for flag in ("-u", "-S", "-C", "--unset"):
            self.assertFalse(c._is_test_run(f"env {flag} x pytest -k x"), flag)
        for flag in ("-I", "-n", "-d", "-P", "-L", "-s", "-E", "-a"):
            self.assertFalse(c._is_test_run(f"xargs {flag} x pytest -k x"), flag)

    def test_python_dash_c_runs_its_own_text_so_no_later_script_is_a_test_run(self):
        # review (T-6797): `python3 -c X tests/run.py` names no script; `python -m pytest -c cfg` stays a test run
        self.assertFalse(c._is_test_run("python3 -c x plugin/tests/run.py"))
        self.assertFalse(c._is_test_run("python3 -c plugin/tests/run.py"))
        self.assertFalse(c._is_test_run("python3 -Bc x plugin/tests/run.py"))  # a cluster that holds c (security review)
        self.assertFalse(c._is_test_run("python3 -uc x plugin/tests/run.py"))
        self.assertTrue(c._is_test_run("python3 -m pytest -c pytest.ini -k x"))
        self.assertTrue(c._is_test_run("python3 plugin/tests/run.py test_x"))

    def test_npx_and_bunx_run_a_package_not_the_command_even_under_another_wrapper(self):
        # review (T-6797): `npx pytest` fetches an npm package named pytest; `npx env pytest` and `npx timeout 10 pytest`
        # hide npx behind the last wrapper, so the whole prefix is checked
        for cmd in ("npx pytest -k x", "bunx pytest -k x", "npx env pytest -k x", "npx timeout 10 pytest -k x",
                    "bunx nohup pytest -k x", "sudo npx pytest -k x"):
            with self.subTest(cmd=cmd):
                self.assertFalse(c._is_test_run(cmd))

    def test_a_package_runner_is_the_program_in_every_scan(self):  # T-11149: npx pytest runs the package, not pytest
        from sampo import smith
        self.assertEqual(cost._bash_kind("python3 -m pytest -k x"), "tests")
        self.assertEqual(cost._bash_kind("npx python3 -m pytest -k x"), "npx", "npx runs its package, the program")
        self.assertEqual(cost._bash_kind("sudo python3 -m pytest -k x"), "tests", "a plain wrapper is still skipped")
        self.assertEqual(smith._commands("npx pytest -k x"), [["npx", "pytest", "-k", "x"]])
        self.assertEqual(smith._commands("sudo pytest -k x"), [["pytest", "-k", "x"]])
        self.assertEqual(smith._targets("npx ./tool.py data.json")[:2], (set(), {"./tool.py", "data.json"}),
                         "npx names its package first: no file after it is the program")
        self.assertEqual(smith._targets("env ./tool.py data.json")[:2], ({"./tool.py"}, {"data.json"}))
        self.assertFalse(hooks._runs_ci_watch("npx sampo ci-watch"), "npx runs a package named sampo, not the verb")
        self.assertTrue(hooks._runs_ci_watch("sampo ci-watch"))
        self.assertTrue(hooks._runs_ci_watch("env sampo ci-watch"), "env is still skipped")
