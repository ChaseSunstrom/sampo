"""A damaged mail row cannot suppress good notes before or after the monitor reloads."""
# map-links: plugin/lib/sampo/bus.py
import io
from pathlib import Path
from unittest import mock

from test_hooks import HookCase
from sampo import bus


class MailReload(HookCase):
    def poll(self, start, old, new):
        out = io.StringIO()
        with mock.patch.object(bus, "CODE_CHECK_S", 0), mock.patch.object(bus, "_code_id", side_effect=[old, new]):
            cursor = bus.watch("fixture-1", out=out, since=start)
        return cursor, out.getvalue()

    def test_reload_retains_good_mail_and_acknowledges_none(self):
        first = bus.send("fixture-1", "one message", sender="fixture-2")
        path = Path(bus._dir(), "mail.jsonl")
        with path.open("a") as stream:
            stream.write('{"broken"\n[]\n{"t":true}\n{"t":1e999}\n')
        cursor, before = self.poll(0, "a", "b")
        self.assertEqual(cursor, first["t"])
        self.assertEqual(before.count("one message"), 1)
        second = bus.send("fixture-1", "next message", sender="fixture-2")
        cursor, after = self.poll(cursor, "b", "c")
        self.assertEqual(cursor, second["t"])
        self.assertNotIn("one message", after)
        self.assertEqual(after.count("next message"), 1)
        self.assertEqual([r["text"] for r in bus.unread("fixture-1", mark=False)], ["one message", "next message"])

    def test_malformed_timestamp_cannot_poison_the_restart_cursor(self):
        first = bus.send("fixture-1", "valid", sender="fixture-2")
        with Path(bus._dir(), "mail.jsonl").open("ab") as stream:
            stream.write(b'{"t":"late"}\n42\n{"t":1e999}\n')
        self.assertEqual(self.poll(0, "a", "b")[0], first["t"])
