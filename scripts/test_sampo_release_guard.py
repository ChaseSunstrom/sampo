"""Small deterministic tests. No service manager, real verifier or game."""
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import Mock, patch

import sampo_release_guard as guard


def reading(mib=30000, stall=0, app=False):
    return dict(available_mib=mib, full10=stall, reserved=app)


class Reserve(unittest.TestCase):
    def test_browser_cannot_burst_across_siblings_and_spend_the_whole_period_early(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for cpu in range(16):
                folder = root / f"cpu{cpu}" / "topology"
                folder.mkdir(parents=True)
                (folder / "thread_siblings_list").write_text(f"{cpu % 8},{cpu % 8 + 8}\n")
            self.assertEqual(guard.release_cpus(set(range(16)), root), set(range(2, 8)))
            self.assertEqual(guard.release_cpus({0, 5, 8}, root), {0, 5, 8})
            limited = {1, 5, 8, 9, 10, 11, 12}
            self.assertEqual(guard.release_cpus(limited, root), limited - {9})
            picked = guard.release_cpus(limited, root / "missing")
            self.assertEqual(len(picked), 6)
            self.assertTrue(picked <= limited)

    def test_only_the_admitted_child_is_bound_and_a_denied_affinity_stops_the_launch(self):
        with (patch.object(guard, "require_limits"), patch.object(guard.cpu, "own_scope", return_value="/fake.scope"),
              patch.object(guard, "sample", return_value=reading()), patch.object(guard, "protect_desktop"),
              patch.object(guard.os, "sched_getaffinity", return_value=set(range(16))),
              patch.object(guard.os, "sched_setaffinity", side_effect=PermissionError()) as bind,
              patch.object(guard, "emit"), patch.object(guard.os, "execvp", side_effect=OSError()) as launch):
            self.assertEqual(guard.main(["--inside", "fake.scope", "never"]), 75)
            launch.assert_not_called()
            self.assertEqual(bind.call_args.args[0], 0)
            self.assertEqual(len(bind.call_args.args[1]), 6)

    def test_only_the_checked_child_inherits_an_increased_oom_score(self):
        with tempfile.TemporaryDirectory() as tmp:
            proc = Path(tmp)
            path = proc / "oom_score_adj"
            for initial, expected in ((0, 500), (800, 800)):
                path.write_text(str(initial))
                guard.protect_desktop(proc)
                self.assertEqual(int(path.read_text()), expected)
            path.write_text("0")
            with patch.object(guard.cpu, "_write_control"), self.assertRaises(ValueError):
                guard.protect_desktop(proc)

    def test_child_score_refusal_cannot_start_a_worker_or_change_the_monitor(self):
        with (patch.object(guard, "require_limits", side_effect=[ValueError(), None, None]),
              patch.object(guard.cpu, "own_scope", return_value="/fake.scope"),
              patch.object(guard, "sample", side_effect=[reading(app=True), reading()]),
              patch.object(guard, "protect_desktop", side_effect=PermissionError()) as protect,
              patch.object(guard, "emit"), patch.object(guard.os, "execvp") as launch):
            for count in (0, 0, 1):
                self.assertEqual(guard.main(["--inside", "fake.scope", "never"]), 75)
                self.assertEqual(protect.call_count, count)
            launch.assert_not_called()

    def test_no_launch_for_app_pressure_or_bad_telemetry(self):
        with patch.object(guard.subprocess, "Popen") as launch, patch.object(guard, "emit"), \
                patch.object(guard, "sample", side_effect=[reading(app=True), reading(24000),
                                                           reading(stall=3.1), ValueError()]):
            for _ in range(4):
                self.assertEqual(guard.main(["--", "never"]), 75)
            launch.assert_not_called()

    def test_rules_and_pressure_are_required(self):
        with patch.object(guard.cpu, "_app_state", return_value=(None, None, {})):
            with self.assertRaises(ValueError):
                guard.sample()
        app = {"rules": [{"match": "test"}]}
        with patch.object(guard.cpu, "_app_state", return_value=(None, None, app)):
            for stall in (None, -1, float("nan"), 101):
                with patch.object(guard.core, "_memory_stall", return_value=stall):
                    with self.assertRaises(ValueError):
                        guard.sample()

    def test_host_survival_does_not_wait_for_a_second_sample(self):
        self.assertEqual(guard.pressure(reading(9100)), "host reserve")
        self.assertEqual(guard.pressure(reading(app=True)), "foreground reservation")
        for row in (reading(11000), reading(stall=3.1)):
            self.assertEqual(guard.pressure(row), "watch")
            self.assertEqual(guard.pressure(row, previous=True), "memory pressure")
        self.assertIsNone(guard.pressure(reading(12288, 3), previous=True))

    def test_bounded_command_preserves_argv_and_checks_actual_limits(self):
        unit = "sampo-release-test.scope"
        args = ["test", "a b", "$HOME"]
        call = guard.command(unit, args)
        self.assertEqual(call[-3:], args)
        self.assertIn("--property=MemoryMax=9G", call)
        self.assertIn("--property=OOMPolicy=kill", call)
        self.assertIn("--property=KillMode=control-group", call)
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp) / unit
            folder.mkdir()
            for name, value in guard.LIMITS.items():
                (folder / name).write_text(str(value))
            (folder / "cpu.max").write_text("600000 100000")
            (folder / "io.weight").write_text("default 10\n")
            guard.require_limits(folder, unit)
            with self.assertRaises(ValueError):
                guard.require_limits(folder, "another.scope")
            for key, bad in (("memory.max", "max"), ("memory.oom.group", "0"),
                             ("cpu.max", "700000 100000"), ("io.weight", "default 100")):
                path = folder / key
                saved = path.read_text()
                path.write_text(bad)
                with self.assertRaises(ValueError):
                    guard.require_limits(folder, unit)
                path.write_text(saved)

    def simulate(self, events, expected):
        proc = Mock(pid=123)
        proc.wait.side_effect = [subprocess.TimeoutExpired("child", 2) for _ in events] + [12]
        proc.poll.return_value = None
        with patch.object(guard.subprocess, "Popen", return_value=proc) as start, \
                patch.object(guard, "sample", side_effect=[reading(), *events]), \
                patch.object(guard, "emit"), patch.object(guard, "require_limits"), \
                patch.object(guard, "usage", return_value={}), patch.object(Path, "read_text", return_value="0::/unit"), \
                patch.object(guard, "stop") as stop:
            self.assertEqual(guard.main(["--", "test"]), expected)
            unit, = [a.split("=")[1] for a in start.call_args.args[0] if a.startswith("--unit=")]
            self.assertRegex(unit, r"^sampo-release-[a-f0-9]{32}\.scope$")
            stop.assert_called_once_with(unit, proc)
            self.assertEqual(proc.wait.call_count, len(events) + int(expected != 75))

    def test_mid_run_stop_and_cleanup_on_observer_failure(self):
        for events in ([reading(app=True)], [reading(11000), reading(10000)], [OSError()], [KeyboardInterrupt()]):
            self.simulate(events, 75)

    def test_transient_pressure_resets_and_preserves_real_exit_status(self):
        self.simulate([reading(11000), reading(), reading(stall=4)], 12)

    def test_even_a_normal_parent_exit_drains_its_scope_only(self):
        proc = Mock()
        with patch.object(guard.subprocess, "run", return_value=Mock(returncode=0)) as call:
            guard.stop("sampo-release-test.scope", proc)
        self.assertEqual(call.call_args.args[0], ["systemctl", "--user", "stop", "sampo-release-test.scope"])
        proc.wait.assert_called_once()
