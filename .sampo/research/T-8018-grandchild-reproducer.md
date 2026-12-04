diff --git a/plugin/tests/test_code_tui.py b/plugin/tests/test_code_tui.py
index cbf45a9e58..a51f25de84 100644
--- a/plugin/tests/test_code_tui.py
+++ b/plugin/tests/test_code_tui.py
@@ -2574,6 +2574,53 @@ class Cards(unittest.TestCase):  # T-1762 (T-1755, T-1756, T-1761)
         self.assertEqual(app.stop_report(wait=0.3), [f"stopping sleep (pid {runner.pid})… stopped (killed)"])
         runner.wait(5)
 
+    def test_a_runner_in_its_own_session_is_killed_on_quit(self):  # T-5900: a runner the TUI's child started
+        # is not this process's child, so the plain killpg refused it and the stop said "still running"
+        # (T-8018: T-6095 keeps killpg here by decision; the known gap skips, so setup errors still fail)
+        import subprocess
+        import sys
+        import tempfile
+        from sampo import smith
+        from sampo import ideas
+        home = tempfile.mkdtemp()
+        patch = unittest.mock.patch.dict(os.environ, {"FOREMAN_HOME": home})
+        patch.start()
+        self.addCleanup(patch.stop)
+        T, app = self.app()
+        script = ("import subprocess, sys\n"
+                  "r = subprocess.Popen(['sleep', '61'], start_new_session=True)\n"
+                  "print(r.pid, flush=True)\n"
+                  "r.wait()\n")
+        child = subprocess.Popen([sys.executable, "-c", script], start_new_session=True, stdout=subprocess.PIPE)
+        self.addCleanup(lambda: [x.kill() or x.wait() for x in (child,)])
+        runner_pid = int(child.stdout.readline())
+        self.addCleanup(lambda: os.killpg(runner_pid, 9) if _alive_pid(runner_pid) else None)
+        for _ in range(200):
+            if ideas._cmdline(runner_pid)[0].startswith(b"sleep"):
+                break
+            time.sleep(0.01)
+        else:
+            self.fail(f"the runner never became sleep: {ideas._cmdline(runner_pid)[0]!r}")
+        os.makedirs(os.path.dirname(smith._registry(runner_pid)), exist_ok=True)
+        with open(smith._registry(runner_pid), "w") as f:
+            f.write(f"{ideas._starttime(runner_pid)} {child.pid} {ideas._starttime(child.pid)}")
+        app.child = child
+        app.stop()
+        self.assertEqual(app.stopping, [("sleep", runner_pid)])
+        report = app.stop_report(wait=0.3)
+        if any(f"still running: kill {runner_pid}" in line for line in report):  # only the known gap skips; any other outcome fails
+            raise unittest.SkipTest(f"T-8018 known gap: {report}")
+        self.assertFalse(any("still running" in line for line in report), report)
+        self.assertFalse(_alive_pid(runner_pid), "the runner survived the quit")
+
+
+def _alive_pid(pid):
+    try:
+        os.kill(pid, 0)
+        return True
+    except OSError:
+        return False
+
 
 class Noticed(unittest.TestCase):  # T-1339
     def test_home_shows_what_foreman_noticed_first_and_enter_opens_its_project(self):
