"""T-10547, T-10491: while a non-code task (DOCUMENT, ANALYSIS, OPS, MESSAGE) is focused, its files stay in its workspace and
its sends go through the outbox. A link, a `..` or a write elsewhere is refused with the workspace as the way forward."""
import os
import re

from test_hooks import HookCase

from sampo import core as c
from sampo import work


class NonCodeGuard(HookCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = self.project()
        self.tid = self.task("Write the brief", type_="DOCUMENT", tier="S", steps=("draft",))
        self.ws = work.workspace(self.tid, project=self.p)

    def pre(self, tool, ti):
        proc = self.hook("PreToolUse", {"session_id": "sess-1", "cwd": self.repo, "tool_name": tool, "tool_input": ti})
        return proc.stdout + proc.stderr

    def test_a_file_inside_the_workspace_is_allowed_though_the_state_folder_blocks_it_elsewhere(self):
        # the workspace sits in the state folder: only that folder's own finding is lifted for it
        text = self.pre("Write", {"file_path": os.path.join(self.ws, "brief.md"), "content": "x"})
        self.assertNotIn("is a DOCUMENT task", text)
        self.assertNotIn("Ward: blocked", text)
        self.assertNotIn("state-direct", text)

    def test_a_file_outside_the_workspace_is_refused_naming_the_workspace(self):
        text = self.pre("Write", {"file_path": os.path.join(self.repo, "f.py"), "content": "x"})
        self.assertIn("is a DOCUMENT task", text)
        self.assertIn(self.ws, text)

    def test_a_dot_dot_out_of_the_workspace_is_refused(self):
        text = self.pre("Write", {"file_path": os.path.join(self.ws, "..", "x.md"), "content": "x"})
        self.assertIn("is a DOCUMENT task", text)

    def test_a_shell_write_to_the_state_folder_outside_the_workspace_is_refused(self):
        # the guard finds this write (state-direct); the write is not in the workspace, so it is refused with the way forward
        target = os.path.join(self.home, "state", "scratch.txt")
        text = self.pre("Bash", {"command": f"echo x > {target}"})
        self.assertIn("is a DOCUMENT task", text)
        self.assertIn(self.ws, text)

    def test_a_symlinked_workspace_is_refused_even_for_a_write_inside_it(self):
        elsewhere = os.path.join(self.tmp, "elsewhere")
        os.rename(self.ws, elsewhere)
        os.symlink(elsewhere, self.ws)
        text = self.pre("Write", {"file_path": os.path.join(self.ws, "brief.md"), "content": "x"})
        self.assertIn("is a DOCUMENT task", text)

    def denial(self, tool, ti, found):
        """_noncode_denial for a call made from the workspace, with the guard's findings given."""
        from sampo import hooks
        p = self.project()
        pl = {"session_id": "sess-1", "cwd": self.ws, "tool_name": tool, "tool_input": ti}
        return hooks._noncode_denial(pl, p, c.find_brief(p, self.tid), found)

    def test_a_sentence_finding_on_the_state_folder_is_kept_for_the_guard_not_lifted(self):
        # T-10547: 'git update-ref into refs/sampo/' is a sentence, not a path: the workspace lifts nothing for it
        found = [("state-direct", "git update-ref into refs/sampo/ (Sampo's recovery and state refs)")]
        den, kept = self.denial("Bash", {"command": "git update-ref -d refs/sampo/ids"}, found)
        self.assertIsNone(den)
        self.assertEqual(kept, found)

    def test_a_state_finding_on_a_real_workspace_file_is_still_lifted(self):
        target = os.path.join(self.ws, "brief.md")
        den, kept = self.denial("Write", {"file_path": target, "content": "x"}, [("state-direct", target)])
        self.assertIsNone(den)
        self.assertEqual(kept, [])

    def test_a_write_through_a_link_named_with_a_paren_into_the_state_folder_is_refused(self):
        # T-10547: the path is cut at ' (' for the workspace check, so 'out (1)' read as the folder 'out', inside it
        os.symlink(os.path.join(self.home, "state"), os.path.join(self.ws, "out (1)"))
        target = os.path.join(self.ws, "out (1)", "meta.json")
        den, _ = self.denial("Bash", {"command": f"echo x > '{target}'"}, [("state-direct", f"{target}")])
        self.assertIn("its files go only inside its workspace", den)

    def test_a_publish_detail_that_is_no_path_is_left_to_the_guard(self):
        # T-10547: 'git push --tags' is a sentence, not a path: the guard's own finding (and any grant) decides it
        found = [("publish", "git push --tags")]
        den, kept = self.denial("Bash", {"command": "git push --tags"}, found)
        self.assertIsNone(den)
        self.assertEqual(kept, found)

    def test_a_direct_send_is_refused(self):
        text = self.pre("SendMessage", {"to": "someone", "message": "hi"})
        self.assertIn("can't send from here", text)

    def test_a_read_of_an_outward_tool_is_not_refused_as_a_send(self):  # T-10547: the action decides, as _outward_denial does
        for tool, ti in (("ArtifactData", {"action": "list"}), ("ArtifactData", {"action": "get"}),
                         ("Artifact", {"action": "read"}), ("Artifact", {"action": "list"})):  # T-10547: list only reads too
            with self.subTest(tool=tool, ti=ti):
                self.assertNotIn("can't send from here", self.pre(tool, ti))
        with self.subTest(tool="Artifact", ti={}):
            self.assertIn("can't send from here", self.pre("Artifact", {}))

    def test_a_read_word_in_an_action_does_not_make_a_send_or_an_unlisted_tool_a_read(self):  # T-10547, security review
        from sampo import hooks
        for tool, ti in (("SendMessage", {"action": "get"}), ("PushNotification", {"action": "list"}),
                         ("RemoteTrigger", {"action": "read"}), ("ArtifactData", {"action": "export"})):
            with self.subTest(tool=tool, ti=ti):
                self.assertIn("can't send from here", self.pre(tool, ti))
                self.assertFalse(hooks._is_read(tool, ti))
        self.assertFalse(hooks._is_read("NewOutwardTool", {"action": "get"}))
        self.assertIn("can't send from here", self.pre(hooks.OUTWARD_MCP + "send", {}))
        self.assertTrue(hooks._is_read("ArtifactData", {"action": "query"}))

    def test_an_outbox_send_is_not_refused_by_the_noncode_check(self):
        text = self.pre("Bash", {"command": "sampo connect outbox send 0123456789ab"})
        self.assertNotIn("can't send from here", text)

    def test_the_refusal_names_a_verb_the_command_line_has(self):  # it said `sampo outbox send`, which is no command
        text = self.pre("SendMessage", {"to": "x", "message": "hi"})
        named = re.search(r"`sampo ([a-z ]+) ID`", text)
        self.assertIsNotNone(named, text)
        words = named.group(1).split()
        self.assertEqual(words, ["connect", "outbox", "send"])
        proc = self.fm(*words, "0123456789ab", check=False)
        self.assertIn("no draft '0123456789ab' in the outbox", proc.stderr)

    def test_a_code_task_is_unchanged(self):
        code = self.task("Fix login", type_="FIX", tier="S")
        self.assertEqual(c.find_brief(self.p, code).type, "FIX")
        text = self.pre("Write", {"file_path": os.path.join(self.repo, "f.py"), "content": "x"})
        self.assertNotIn("is a DOCUMENT task", text)
