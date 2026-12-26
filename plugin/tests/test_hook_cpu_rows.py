"""CPU accounting stays off the event feed for asynchronous hooks."""
import json
import os
from pathlib import Path
from unittest import mock

from helpers import ForemanTestCase
from sampo import core as c, proccpu


class HookCpu(ForemanTestCase):
    def test_real_pre_and_post(self):
        state = Path(self.tmp, 'isolated')
        payload = dict(tool_name='Read', tool_input=dict(file_path='a'))
        env = dict(FOREMAN_STATE=str(state))
        self.hook('PreToolUse', payload, env=env)
        events = state / 'events.jsonl'
        def timings():
            return [r for r in map(json.loads, events.read_text().splitlines()) if r['kind'] == 'hook_ms']
        before = timings()
        self.assertEqual(len(before), 1)
        self.assertGreater(before[0]['cpu'], 0)
        self.hook('PostToolUse', payload, env=env)
        self.assertEqual(timings(), before)
        rows = list(proccpu.rows(str(state)))
        self.assertEqual(len(rows), 1)
        row = rows[0]
        self.assertEqual((row['kind'], row['event'], row['tool']), ('hook_cpu', 'PostToolUse', 'Read'))
        self.assertGreater(row['cpu'], 0)
        self.assertNotIn('file_path', str(row))
        self.assertNotIn('hook_cpu', events.read_text())

    def test_rotates_reads_both_and_ignores_invalid_rows(self):
        with mock.patch.object(c, 'state_dir', return_value=self.tmp), mock.patch.object(proccpu, 'CAP', 30):
            proccpu.hook('SubagentStart', '')
            proccpu.hook('SubagentStop', '')
            path = Path(self.tmp, 'cpu.jsonl')
            self.assertTrue(Path(str(path) + '.1').is_file())
            self.assertEqual(path.stat().st_mode & 0o777, 0o600)
            with path.open('ab') as f:
                f.write(b'null\n[1]\n\xff\n{')
            self.assertEqual([r['event'] for r in proccpu.rows()], ['SubagentStart', 'SubagentStop'])

    def test_no_links_no_blocking_no_payload(self):
        with mock.patch.object(c, 'state_dir', return_value=self.tmp):
            link = Path(self.tmp, 'cpu.jsonl')
            target = Path(self.tmp, 'other')
            target.write_text('unchanged')
            link.symlink_to(target)
            proccpu.hook('PostToolUse', 'Read')
            self.assertFalse(list(proccpu.rows()))
            self.assertEqual(target.read_text(), 'unchanged')
            link.unlink()
            os.mkfifo(link)
            proccpu.hook('PostToolUse', 'Read')
            self.assertFalse(list(proccpu.rows()))
            link.unlink()
            proccpu.hook('PostToolUse', 'invalid/argument')
            self.assertNotIn('argument', link.read_text())

    def test_cpu_is_nonnegative(self):
        self.assertGreater(proccpu.own_cpu_ms(), 0)
        self.assertGreaterEqual(proccpu.kids_cpu_ms(), 0)
