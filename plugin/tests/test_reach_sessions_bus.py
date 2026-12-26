"""The one local rollout note must fit the mail budget even for a large tree."""
# map-links: plugin/lib/sampo/reach.py, plugin/lib/sampo/bus.py
from unittest import mock
from test_reach_needs import SampoTestCase, commit, head
from sampo import bus, reach


class RolloutNote(SampoTestCase):
    def test_all_instructions_survive_the_bus_limit_and_link_to_the_exact_revision_range(self):
        before = head(self.repo)
        rules = {f"plugin/rules/feature-{i:03d}-full-length-name.md": str(i) for i in range(80)}
        after = commit(self.repo, {**rules, "plugin/hooks/hooks.json": "{}", "plugin/monitors/monitors.json": "{}"}, "batch")
        with mock.patch.object(bus, "send") as send:
            counts, _ = reach.tell(self.repo, before, after)
        self.assertEqual(counts["read"], len(rules))
        send.assert_called_once()
        text = send.call_args.args[1]
        self.assertLessEqual(len(text), 2000)
        for item in ("Restart", "/reload-plugins", "Read", before[:12], after[:12], "80", "plugin/rules"):
            self.assertIn(item, text)
