"""T-5378: the check the consent-patching fixtures (fm_trusting.py, hook_trusting.py) make before they patch anything.

Those fixtures make core.consent_overridden answer False for the whole process, so any consent a state holds is read as
the user's. That is only safe for a test's own scratch home. The harness (helpers.mark_harness, called by helpers.fm and
helpers.hook) writes a marker beside the home it made: a file in the home's parent that this uid owns, whose text names
this tree's helpers.py. A fixture run by hand against a planted state has no such marker and refuses. There is no
environment variable that skips the check, and the user's own default home is refused whatever stands beside it.
"""
import os

MARKER = ".sampo-test-harness"


def marker_text(tests_dir):
    """What the harness writes: the real path of the helpers.py of the tree the fixture belongs to."""
    return "sampo test harness: " + os.path.realpath(os.path.join(tests_dir, "helpers.py"))


def refusal(home, default_home, tests_dir):
    """"" when home is a scratch home the harness marked, else the sentence that says why the fixture won't run."""
    why = "this fixture belongs to the test harness (plugin/tests/helpers.py) and runs only against a home it made"
    if not home:
        return f"{why}: FOREMAN_HOME is not set"
    real = os.path.realpath(os.path.expanduser(home))
    if real == os.path.realpath(default_home):
        return f"{why}: {home} is your own home"
    path = os.path.join(os.path.dirname(real), MARKER)
    try:
        st = os.lstat(path)
        if not os.path.isfile(path) or os.path.islink(path) or st.st_uid != os.getuid():
            return f"{why}: {path} is not the harness's own file"
        with open(path, encoding="utf-8") as f:
            text = f.read(4096)
    except OSError:
        return f"{why}: {home} has no marker beside it"
    return "" if text == marker_text(tests_dir) else f"{why}: the marker beside {home} is not this tree's"


def check(plugin):
    """Exit with the refusal, when there is one; the fixtures call this first, before any import of core's state."""
    import sys
    sys.path.insert(0, os.path.join(plugin, "lib"))
    from sampo import core
    # the account's own default home, not $HOME's: a test moves HOME to a scratch folder (test_migrate) and must still
    # be able to run its own scratch home beside that marker
    why = refusal(os.environ.get("FOREMAN_HOME"), core._default_home(core._account()[1]), os.path.join(plugin, "tests"))
    if why:
        sys.stderr.write(f"refusing to run: {why}\n")
        sys.exit(2)
