# T-4151 draft test (uncommitted in its lane since 2026-11-11, saved before the lane was removed)

```diff
diff --git a/plugin/tests/test_verify_check.py b/plugin/tests/test_verify_check.py
index d6a564194..7f0276a39 100644
--- a/plugin/tests/test_verify_check.py
+++ b/plugin/tests/test_verify_check.py
@@ -1,6 +1,8 @@
 """T-1145: a verify that names a test module or script file that doesn't exist yet is kept with a note (test-first
 names tests before they exist); a missing npm script is refused when the criterion is added or edited."""
 import os
+import subprocess
+import sys
 from helpers import ForemanTestCase
 
 
@@ -16,6 +18,68 @@ class VerifyCheck(ForemanTestCase):
         self.fm("task", "new", "x", "--type", "FIX", "--tier", "S", "--step", "s", "--focus", check=False)
         return self.fm("task", "ac", "T-0001", "add", "works", "--verify", verify, check=False)
 
+    def _example(self, r):  # T-4151: the usage error's filled-in example line, or ""
+        for line in (r.stderr or "").splitlines():
+            low = line.strip().lower()
+            if low.startswith("example"):
+                return line.strip().split(":", 1)[1].strip().strip('"`')
+        return ""
+
+    def test_ac_usage_error_prints_runnable_example(self):  # T-4151: 120 of the 605 --help calls were task ac
+        self.setUp()
+        self.add("v")
+        r = self.fm("task", "ac", check=False)
+        self.assertNotEqual(r.returncode, 0)
+        example = self._example(r)
+        self.assertTrue(example, f"no example in the usage error: {r.stderr!r}")
+        self.assertIn("ac", example)
+        out = subprocess.run([self.bin, "task", "ac", "T-0001", "add", "works"],
+                             stdout=subprocess.PIPE, stderr=subprocess.PIPE, cwd=self.repo, timeout=120)
+        self.assertEqual(out.returncode, 0,
+                         f"the example {example!r} is not runnable: {out.stderr.decode(errors='replace')}")
+
+    def test_task_finish_example(self):  # T-4151: 56 of the 605 --help calls were task finish
+        self.setUp()
+        self.add("v")
+        r = self.fm("task", "finish", check=False)
+        self.assertNotEqual(r.returncode, 0)
+        example = self._example(r)
+        self.assertTrue(example, f"no example in the usage error: {r.stderr!r}")
+        self.assertIn("finish", example)
+        self.assertIn("T-0001", example)
+        sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
+        from sampo import cli
+        parser = cli._parser_for(["task", "finish", "T-0001"])  # the example parses
+        parser.parse_args(["task", "finish", "T-0001"])
+
+    def test_task_prove_example(self):  # T-4151
+        self.setUp()
+        r = self.fm("task", "prove", check=False)
+        self.assertNotEqual(r.returncode, 0)
+        example = self._example(r)
+        self.assertTrue(example, f"no example in the usage error: {r.stderr!r}")
+        self.assertIn("prove", example)
+        sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
+        from sampo import cli
+        parser = cli._parser_for(["task", "prove"])  # the example parses
+
+    def test_examples_cover(self):  # T-4151: every verb with required arguments has a parsing example
+        self.setUp()
+        self.fm("init", check=False)
+        self.fm("task", "new", "x", "--type", "FIX", "--tier", "S", "--step", "s", "--focus", check=False)
+        sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
+        from sampo import cli
+        for verb in (("task", "ac"), ("task", "finish"), ("task", "prove")):
+            with self.subTest(verb=verb):
+                r = self.fm(*verb, check=False)
+                self.assertNotEqual(r.returncode, 0)
+                example = self._example(r)
+                self.assertTrue(example, f"no example in the {verb} usage error: {r.stderr!r}")
+                argv = [w for w in example.split() if w not in ("sampo", "fm")]
+                self.assertTrue(argv, example)
+                parser = cli._parser_for(argv)
+                parser.parse_args(argv)  # the filled-in example parses
+
     def test_a_missing_module_or_file_warns_and_stores(self):
         for verify, named in (("python3 tests/run.py test_nowhere_x", "test_nowhere_x.py"),
                               ("python3 -m unittest test_nowhere_x", "test_nowhere_x.py"),
```
