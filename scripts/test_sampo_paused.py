import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from sampo_paused import inspect_pause


class TestPause(unittest.TestCase):
    def test_service_summary_uses_only_show_and_survives_missing_user_manager(self):
        from sampo_paused import services
        with patch("sampo_paused.subprocess.check_output", side_effect=[
                "ActiveState=inactive\nUnitFileState=enabled\nExtra=ignore", OSError(), "ActiveState=inactive"]) as read:
            values = list(services().values())
        self.assertEqual(len(values), 3)
        self.assertEqual(values[0], dict(ActiveState="inactive", UnitFileState="enabled"))
        self.assertEqual(values[1], dict(ActiveState="unknown"))
        self.assertTrue(all(c.args[0][3] == "show" for c in read.call_args_list))

    def test_memory_only_counts_saved_stopped_identities_and_never_signals(self):
        with tempfile.TemporaryDirectory() as folder:
            state = Path(folder)
            (state / "repair-paused.boot").write_text(Path("/proc/sys/kernel/random/boot_id").read_text())
            (state / "repair-paused.json").write_text(json.dumps([[100, 1], [200, 2], [300, 2]]))
            with patch("os.pidfd_open", return_value=9999), patch("os.close"), \
                    patch("psutil.Process") as proc, patch("signal.pidfd_send_signal") as send:
                p = proc.return_value
                p.create_time.return_value = 2
                p.status.side_effect = ["zombie", "stopped"]
                p.memory_full_info.return_value.uss = 3 * 1024**2
                report = inspect_pause(state, memory=True)
                self.assertEqual(report["private_mib"], 3)
                self.assertEqual(report["measured"], 1)
                self.assertEqual(report["paused"], 1)
                self.assertEqual(report["exited"], 1)
                self.assertEqual(report["reused"], 1)
                self.assertGreater(report["host_available_mib"], 0)
                p.memory_full_info.assert_called_once()
                with self.assertRaises(ValueError):
                    inspect_pause(state, resume=True, memory=True)
                send.assert_not_called()

    def test_only_stopped_matching_identities_get_a_new_watchdog_window(self):
        from sampo_paused import _watch_resume
        with tempfile.TemporaryDirectory() as folder:
            state = Path(folder)
            def proc_line(status, ticks):
                return b"234 (a) name) " + status + b" " + b"0 " * 18 + str(ticks).encode()
            with patch("pathlib.Path.read_bytes", side_effect=[proc_line(b"T", 44), proc_line(b"S", 45),
                                                              proc_line(b"T", 46), OSError()]), \
                    patch("psutil.Process") as proc, patch("time.time", return_value=120):
                proc.return_value.create_time.return_value = 5
                _watch_resume(state, [[234, 5], [235, 5], [236, 6], [237, 5]], "boot1")
            self.assertEqual(json.loads((state / "watch-resume.json").read_text()),
                             dict(boot="boot1", at=120, jobs=[[234, 44]]))

    def test_retry_only_preserves_the_same_boot_and_manifest_with_valid_timestamps(self):
        from sampo_paused import _prior_windows
        with tempfile.TemporaryDirectory() as folder:
            record = Path(folder) / "watch-resume.json"
            record.write_text(json.dumps(dict(boot="b", at=300, jobs=[
                [20, 7], [21, 8], [22, 9], [23, 10], [24, 11], [25, 0], [26, 1], None],
                earlier={"20:7": 140, "21:8": True, "22:9": 350})))
            remaining = {20, 21, 22, 24, 25}
            self.assertEqual(_prior_windows(record, "b", remaining, 500), {(20, 7): 140, (24, 11): 300})
            self.assertEqual(_prior_windows(record, "b", remaining, 290), {})
            self.assertEqual(_prior_windows(record, "another-boot", remaining, 500), {})

    def test_default_never_signals_and_reused_pids_are_skipped(self):
        with tempfile.TemporaryDirectory() as folder:
            state = Path(folder)
            (state / "repair-paused.boot").write_text(Path("/proc/sys/kernel/random/boot_id").read_text())
            (state / "repair-paused.json").write_text(json.dumps([[100, 1], [200, 2]]))
            with patch("os.pidfd_open", return_value=9999), patch("os.close"), \
                    patch.object(Path, "read_bytes", return_value=b"200 (worker) T " + b"0 " * 18 + b"44"), \
                    patch("psutil.Process") as proc, patch("signal.pidfd_send_signal") as send:
                proc.return_value.create_time.return_value = 2
                proc.return_value.status.return_value = "stopped"
                self.assertEqual(inspect_pause(state), {"paused": 1, "reused": 1})
                send.assert_not_called()
                self.assertEqual(inspect_pause(state, resume=True), {"continued": 1, "reused": 1})
                send.assert_called_once()
                proc.return_value.status.return_value = "zombie"
                self.assertEqual(inspect_pause(state, resume=True), {"exited": 1, "reused": 1})
                send.assert_called_once()
                (state / "repair-paused.boot").write_text("previous boot")
                with self.assertRaises(RuntimeError):
                    inspect_pause(state, resume=True)

    def test_detects_independent_launchers_without_inspecting_unrelated_commands(self):
        from sampo_paused import launchers
        root = Path('/test/foreman')
        rows = [
            (1, 'sleeping', root, ['bash', '/local/pilot-when-free.sh', 'T-1']),
            (2, 'sleeping', root, ['timeout', '3600', 'sampo', 'lane', 'pilot', 'T-1']),
            (3, 'running', root, ['python3', '/bin/sampo', 'lane', 'accept', 'T-2']),
            (4, 'sleeping', root, ['bash', '/local/run_keeper8.sh']),
            (5, 'stopped', root, ['sampo', 'run']),
            (6, 'running', root.parent / 'foreman.lanes/T-32', ['/bin/claude', 'private prompt']),
            (7, 'running', root.parent / 'foreman-other', ['sampo', 'run']),
            (8, 'running', root, ['bash', '-c', 'echo sampo run']),
            (9, 'running', root, ['python3', 'scripts/sampo_paused.py']),
            (10, 'running', root, ['sampo', 'status']),
            (11, 'running', root, ['python3', 'plugin/bin/sampo', 'run', '--parallel', '2']),
        ]
        self.assertEqual(launchers(root, rows),
                         {1: 'pilot helper', 2: 'lane pilot', 3: 'lane accept',
                          4: 'run keeper', 6: 'claude', 11: 'run'})
