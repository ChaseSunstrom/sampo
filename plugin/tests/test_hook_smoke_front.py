"""T-4308. A broken handler must stop the candidate before its front checks or publication."""
# map-links: plugin/lib/sampo/train.py plugin/lib/sampo/hooksmoke.py plugin/hooks/hook
from pathlib import Path
from unittest import mock

from test_reach_needs import commit
from sampo import core as c, greenref, lanes, train
from test_train_hooksmoke import GOOD_HOOK, HOOK
from test_train_live import FrontCase


class SmokeBeforePublish(FrontCase):
    def refused(self, extra, match):
        base = commit(self.repo, {HOOK: GOOD_HOOK}, "working hook")
        greenref.record_smoke(self.repo, base)
        task = self.lane(1, HOOK, extra + GOOD_HOOK)
        with mock.patch.object(c, "PLUGIN_ROOT", str(Path(self.repo, "plugin"))):
            with self.assertRaisesRegex(c.PolicyError, match):
                train._run(self.p, self.repo, [task], defer_verify=True)
        self.assertEqual(self.git("rev-parse", "HEAD"), base)
        self.assertEqual(greenref.read(self.repo), base)
        self.assertFalse(lanes.pm_records(self.p))
        self.assertFalse(self.writes.exists())

    def test_completion_handler_that_always_raises_is_refused(self):
        self.refused("""import sys
if sys.argv[1] == 'TaskCompleted':
    raise RuntimeError('broken completion gate')
""", "TaskCompleted")

    def test_guard_exception_hidden_behind_the_expected_exit_is_refused(self):
        self.refused("""import os, sys
from pathlib import Path
if sys.argv[1] == 'PreToolUse':
    log = Path(os.environ['FOREMAN_HOME'], 'state', 'logs', 'hooks.log')
    log.parent.mkdir(parents=True, exist_ok=True)
    log.write_text('PreToolUse the working copy of fmguard failed; using the committed guard')
""", "PreToolUse")
