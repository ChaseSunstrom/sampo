import os
import shutil
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "lib"))
import fmguard  # noqa: E402


class ScriptVerdictKey(unittest.TestCase):
    def test_a_moved_state_fallback_is_not_judged_by_the_old_verdict(self):
        # T-1293: the cache key had the scratch folders but not where state lives
        base = os.path.realpath(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, base)
        fh, lane, moved = (os.path.join(base, x) for x in ("fh", "lane", "moved"))
        os.makedirs(os.path.join(fh, "state"))
        os.makedirs(lane)
        os.makedirs(moved)
        with open(os.path.join(lane, "s.sh"), "w") as f:
            f.write(f"echo x > {moved}/out.json\n")
        ctx = lambda fb: fmguard.Ctx(cwd=lane, project_root=lane, home=os.path.join(base, "h"), foreman_home=fh,
                                     state_fallbacks=fb)
        run = lambda c: fmguard.check("Bash", {"command": "bash s.sh"}, c)
        first = run(ctx([]))
        second = run(ctx([moved]))
        self.assertNotEqual(bool(first), bool(second), (first, second))


class RunFileScriptVerdict(unittest.TestCase):
    def test_run_file_reads_its_script_through_script_verdict_and_no_second_reader(self):
        # T-4942: `--run-file` judges its script through _script_verdict, the guard's one script reader
        from unittest import mock
        base = os.path.realpath(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, base)
        with open(os.path.join(base, "s.sh"), "w") as f:
            f.write("echo hi\n")
        ctx = fmguard.Ctx(cwd=base, project_root=base, home=os.path.join(base, "h"), foreman_home=os.path.join(base, "fh"))
        real = fmguard._script_verdict
        with mock.patch.object(fmguard, "_script_verdict", wraps=real) as spy:
            got = fmguard._run_file_text("s.sh", ctx, 0)
        spy.assert_called_once()
        self.assertEqual(spy.call_args.args[0], os.path.join(base, "s.sh"))
        self.assertEqual(got, real(os.path.join(base, "s.sh"), base, "sh", ctx, 0))

    def test_run_file_names_a_variable_path_as_a_finding_not_a_read(self):
        base = os.path.realpath(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, base)
        ctx = fmguard.Ctx(cwd=base, project_root=base, home=os.path.join(base, "h"), foreman_home=os.path.join(base, "fh"))
        found = fmguard._run_file_text("$HOME/x.sh", ctx, 0)
        self.assertEqual(found[0][0], "system")


if __name__ == "__main__":
    unittest.main()
