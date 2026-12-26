"""T-4320. The task wait CLI reports separate elapsed and typical times for each live command."""
# map-links: plugin/lib/sampo/cli.py, plugin/lib/sampo/selfcheck.py
import json
import os
from pathlib import Path
import time

from test_hooks import HookCase
from sampo import cli, core as c


class WaitElapsed(HookCase):
    def test_cli_mixes_late_normal_and_untrained_evidence_without_finishing_a_run(self):
        self.fm("init")
        tid = self.task()
        p = self.project()
        d = Path(cli._bg_dir(p, tid))
        d.mkdir(parents=True, exist_ok=True)
        pid = os.getpid()
        for step, elapsed, typical in [(1, 210, 100), (2, 40, 85), (3, 140, None)]:
            cmd = f"pytest checks/part{step}.py"
            if typical:
                for n in [typical + 10, typical, typical - 10]:
                    c.log_event(p, "evidence", task=tid, data=dict(result="exit 0", s=n, cmd=cmd))
            rec = dict(step=step, id=tid, cmd=cmd, pid=pid, start=cli._bg_start(pid), started=time.time() - elapsed)
            (d / f"{step}.json").write_text(json.dumps(rec))
        markers = {path: path.read_bytes() for path in d.glob("*.json")}
        def wait(*args):
            proc = self.fm("task", "wait", tid, "--timeout", "0", *args, check=False)
            self.assertEqual(proc.returncode, 124, proc.stderr)
            return proc.stdout
        text = wait()
        self.assertEqual(text.count("s so far"), 3)
        self.assertIn("typical 100 s", text)
        self.assertIn("typical 85 s", text)
        self.assertEqual(text.count("typical"), 2)
        self.assertEqual(text.count("past its usual time"), 1)
        self.assertIn("1.log", text)
        self.assertNotIn("2.log", text)
        rows = json.loads(wait("--json"))["running"]
        self.assertEqual([(row["step"], row["typical_s"], row["late"]) for row in rows],
                         [(1, 100, True), (2, 85, False), (3, None, False)])
        self.assertGreaterEqual(rows[0]["elapsed_s"], 210)
        self.assertEqual(markers, {path: path.read_bytes() for path in d.glob("*.json")})
