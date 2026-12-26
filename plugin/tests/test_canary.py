"""T-7160: the merge-time canary module. Importing PipelineCanary here makes the repo-shape run (core.REPO_SHAPE) run the
fixture lane flow, so a change to the pipeline's own modules is refused at merge when its counts are wrong."""
import unittest

# T-5340. The full hold check selects modules, so export the three acceptance scans here too.
# Their original class IDs let the runner share them with explicitly named checks.
from test_core import LazyPatterns  # noqa: F401
from test_hooks import StageClock  # noqa: F401
from test_playbook_check import Repo  # noqa: F401
from test_lane_train import PipelineCanary  # noqa: F401  (the loader collects the class from this module's namespace)

if __name__ == "__main__":
    unittest.main()
