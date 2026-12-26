"""A removed rule cannot be read again. Running sessions must discard its old instructions."""
# map-links: plugin/lib/sampo/reach.py
from unittest import mock
from test_reach_needs import commit, SampoTestCase
from sampo import bus, reach


class RemovedRule(SampoTestCase):
    def test_a_moved_rule_requires_retiring_the_cached_old_rule_and_reading_the_new_one(self):
        before = commit(self.repo, {"plugin/rules/old.md": "Original text"}, "start")
        after = commit(self.repo, {"plugin/rules/new.md": "Original text"}, "rename",
                       removed=["plugin/rules/old.md"])
        result = reach.needs(self.repo, before, after)
        self.assertEqual(result["restart"], ["plugin/rules/old.md"])
        self.assertEqual(result["read"], ["plugin/rules/new.md"])
        with mock.patch.object(bus, "send") as send:
            reach.tell(self.repo, before, after)
        send.assert_called_once()
        text = send.call_args.args[1]
        self.assertIn("Restart", text)
        self.assertIn("plugin/rules/new.md", text)
        self.assertNotIn("old.md", text)
