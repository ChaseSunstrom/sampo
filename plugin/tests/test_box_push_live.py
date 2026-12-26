"""Detached refreshes cannot carry the initiating session's lease identity."""
# map-links: plugin/lib/sampo/reach.py
import os
from types import SimpleNamespace
from unittest import mock

from helpers import ForemanTestCase
from sampo import core as c, reach


class BoxIsolation(ForemanTestCase):
    def test_detached_handoff_strips_all_session_ids_and_keeps_operator_holds(self):
        inherited = {key: "lead" for key in c.SESSION_ENV}
        with mock.patch.dict(os.environ, inherited, FOREMAN_NO_PUSH="1"), \
                mock.patch.object(reach.subprocess, "Popen") as spawn, mock.patch.object(c, "reap_later"):
            reach._spawn(SimpleNamespace(root=self.repo))
            child = dict(spawn.call_args.kwargs.get("env", os.environ))
        self.assertEqual(child["FOREMAN_NO_PUSH"], "1")
        self.assertFalse(set(child).intersection(c.SESSION_ENV))
