"""T-0724: outline-first reads. A first full Read of a big file gets its outline and a pointer to read a range, so the
model reads the part it needs (T-0717: 925 Read results over 5k tokens held 8.6M tokens in 30 days)."""
import json
import os
import time

from helpers import ForemanTestCase


class Base(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.big = os.path.join(self.repo, "big.py")
        with open(self.big, "w") as f:
            for i in range(400):  # T-6125: the outline is capped at CONTEXT_OUTLINE_CHARS, so 400 names don't all fit
                f.write(f"def handler_{i}(x):\n    return x\n\n")

    def pre(self, tool_input, **extra):
        p = self.hook("PreToolUse", dict({"tool_name": "Read", "tool_input": tool_input}, **extra))
        try:
            return json.loads(p.stdout or "{}").get("hookSpecificOutput") or {}
        except ValueError:
            return {}

    def write(self, name, text):
        path = os.path.join(self.repo, name)
        with open(path, "w") as f:
            f.write(text)
        return path


class OutlineFirst(Base):
    def test_a_first_full_read_of_a_big_file_gets_its_outline(self):
        # T-6231: T-6125's whole-read denial answers a source file over the lead's cap every time (asked again too, the
        # T-6179 refused-again pin in test_hooks.py), so the outline is the answer, not a first-ask-only pointer; 80 defs
        # fit its 2800-character outline, so each is named (the production outline; the old assertion of a first ask only
        # was the wrong one, not the outline)
        out = self.pre({"file_path": self.big})
        self.assertEqual(out.get("permissionDecision"), "deny")
        reason = out["permissionDecisionReason"]
        self.assertIn("1 handler_0 · ", reason)  # T-3670: names packed several per line, no def prefix
        self.assertIn("handler_79", reason, "80 defs fit the outline's character cap: each is named")
        self.assertIn("more", reason, "400 defs don't fit: the rest are counted")
        self.assertLessEqual(len(reason.splitlines()), 8, "T-3670: the terminal shows it as an error block")
        self.assertIn("offset", reason)
        self.assertEqual(self.pre({"file_path": self.big}).get("permissionDecision"), "deny",
                         "T-6125: denied every time, not once (asked again too): a range or limit is the way in")

    def test_a_range_a_small_file_or_another_agent_reads(self):
        self.assertEqual(self.pre({"file_path": self.big, "offset": 100, "limit": 50}), {})
        small = self.write("small.py", "x = 1\n")
        self.assertEqual(self.pre({"file_path": small}), {})
        out = self.pre({"file_path": os.path.join(self.repo, "nope.py")})
        self.assertNotIn("permissionDecision", out, "read: the third lookup in a row only gets a hint beside it")
        self.pre({"file_path": self.big})
        self.assertEqual(self.pre({"file_path": self.big}, agent_id="sub-1").get("permissionDecision"), "deny",
                         "a subagent has its own context")

    def test_markdown_and_diffs_outline_too(self):
        md = self.write("notes.md", "".join(f"## Part {i}\n" + "text\n" * 20 for i in range(40)))
        self.assertEqual(self.pre({"file_path": md}), {}, "T-6125: a Markdown file is read whole, never refused")
        diff = self.write("t.diff", "".join(f"diff --git a/f{i}.py b/f{i}.py\n@@ -1 +1 @@\n" + "+x\n" * 30
                                            for i in range(25)))
        reason = self.pre({"file_path": diff}).get("permissionDecisionReason", "")
        self.assertIn("f24.py", reason)

    def test_a_compaction_resets_it(self):
        self.pre({"file_path": self.big})
        self.hook("SessionStart", {"source": "compact"})
        self.assertEqual(self.pre({"file_path": self.big}).get("permissionDecision"), "deny")


class ReadHookSafety(Base):
    def test_its_own_entry_fails_closed_and_stays_fast(self):
        with open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "hooks",
                               "hooks.json")) as f:
            entries = json.load(f)["hooks"]["PreToolUse"]
        read = [e for e in entries if "Read" in e["matcher"].split("|")]
        self.assertEqual(len(read), 1)
        # T-3571 (security review): the entry runs sampo-fast first, and a native crash (exit 101) must not read as
        # an allow; a failure inside the Python check still lets the read through (below)
        self.assertEqual(read[0]["hooks"][0].get("onFailure"), "block")
        guard = [e for e in entries if "Bash" in e["matcher"].split("|")]
        self.assertNotIn("Read", guard[0]["matcher"].split("|"))
        unreadable = self.write("locked.py", "x\n" * 900)
        os.chmod(unreadable, 0)
        try:
            self.assertEqual(self.pre({"file_path": unreadable}), {}, "can't judge it: the Read decides")
        finally:
            os.chmod(unreadable, 0o644)
        small = self.write("small.py", "x = 1\n")
        t0 = time.monotonic()
        self.pre({"file_path": small})
        self.assertLess(time.monotonic() - t0, read[0]["hooks"][0]["timeout"])  # T-2152: inside what CC gives it (wall clock: the hook's timeout deadline, run in a child)
