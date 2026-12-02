"""T-5378: release.py as a test runs it. release.py hands the release to `fm release` in a child process; this loads it as a
module and points its FM command at fm_trusting.py, so that child runs bin/fm with the same consent patch. The publish
grant (--push) is a consent read that fails closed under a state override, so the release tests need this to reach the
push they test. It refuses to run unless the test harness marked the home it runs against (harness_guard).
"""
import importlib.util
import os
import sys

PLUGIN = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import harness_guard  # noqa: E402

harness_guard.check(PLUGIN)  # first: runs only against a home the test harness made and marked
release = os.path.join(os.path.dirname(PLUGIN), "release.py")  # the repo's own release.py, beside plugin/
spec = importlib.util.spec_from_file_location("release_under_test", release)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)  # defines main; its __main__ guard does not run
mod.FM = [sys.executable, os.path.join(PLUGIN, "tests", "fixtures", "fm_trusting.py")]
sys.argv[0] = release
mod.main()
