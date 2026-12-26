"""T-10610: the hook events past a tool call on Codex, Gemini CLI and opencode. Each event goes in as that host documents its
payload and is judged by what it leaves behind: a held turn, a checkpoint, a freed checkout, a kept report.
plugin/data/harness_parity.json names these tests as the proof of each wired event (hook_hosts)."""
import contextlib
import hashlib
import io
import json
import os
import shutil
import subprocess
import unittest
from unittest import mock

import test_agents
from helpers import ForemanTestCase, read_text


class TurnEvents(ForemanTestCase):
    agent_hook, focus = test_agents.Hook.agent_hook, test_agents.Hook.focus

    def setUp(self):
        super().setUp()
        self.hook("SessionStart", {})
        from sampo import core as c
        self.c, self.proj = c, c.find_project(self.repo)

    def log(self):
        """Every row Sampo wrote under this test's own state folder."""
        out = []
        for root, _, files in os.walk(self.home):
            for f in files:
                if f.endswith(".jsonl"):
                    for line in read_text(os.path.join(root, f)).splitlines():
                        with contextlib.suppress(ValueError):
                            out.append(json.loads(line))
        return [e for e in out if isinstance(e, dict)]

    def ran(self, *calls):
        """The Claude Code events the adapter makes of (agent, event, payload) calls, with nothing run."""
        from sampo import agents
        seen = []
        with mock.patch.object(agents, "_run", side_effect=lambda ev, pl: seen.append((ev, pl)) or (0, "", "")), \
                contextlib.redirect_stdout(io.StringIO()):
            for agent, event, pl in calls:
                self.assertEqual(agents._hook(agent, event, json.dumps(dict({"session_id": "s", "cwd": self.repo}, **pl))), 0)
        return seen

    def test_the_first_events_do_their_work_on_each_host(self):
        tid = self.focus()
        hosts = {
            "codex": ("UserPromptSubmit", "PostToolUse",
                      {"tool_name": "shell", "tool_input": {"command": ["true"]}, "tool_response": {"stdout": ""}}),
            "gemini": ("BeforeAgent", "AfterTool",
                       {"tool_name": "run_shell_command", "tool_input": {"command": "true"}, "tool_response": {"llmContent": ""}}),
            "opencode": ("UserPromptSubmit", "PostToolUse", {"tool": "bash", "args": {"command": "true"}, "output": ""})}
        for agent, (prompt, after, tool) in hosts.items():
            with self.subTest(agent=agent):
                sid = f"{agent}-first"
                self.assertIn(tid, self.agent_hook(agent, "SessionStart", {"session_id": sid, "cwd": self.repo}).stdout)
                for event, pl in ((prompt, {"prompt": f"look at {tid} on {agent}"}), (after, tool)):
                    p = self.agent_hook(agent, event, dict(pl, session_id=sid, cwd=self.repo))
                    self.assertEqual(p.returncode, 0, p.stderr)
                self.assertIn("tool", {e.get("kind") for e in self.log() if e.get("session_id") == sid})

    def test_a_done_claim_with_no_evidence_is_held_once_on_codex_and_gemini(self):
        tid = self.focus()
        ends = {"codex": ("Stop", "last_assistant_message", "block"), "gemini": ("AfterAgent", "prompt_response", "deny")}
        for agent, (event, field, word) in ends.items():
            with self.subTest(agent=agent):
                pl = {"session_id": f"{agent}-end", "cwd": self.repo, "stop_hook_active": False,
                      field: "Done, all of it is implemented."}
                p = self.agent_hook(agent, event, pl)
                self.assertEqual(p.returncode, 0, p.stderr)
                said = json.loads(p.stdout)
                self.assertEqual(said["decision"], word)
                self.assertIn(f"{tid} step 1/1 has no recorded verification evidence", said["reason"])
                self.assertNotIn("hookSpecificOutput", said)
                again = self.agent_hook(agent, event, dict(pl, stop_hook_active=True))
                self.assertNotIn("verification evidence", again.stdout, "a turn held once is let go")

    def test_geminis_echo_of_a_held_turn_is_not_the_users_prompt(self):
        # Gemini runs BeforeAgent again for the reason AfterAgent gave: Sampo's own words never count as the user's
        from sampo import agents
        with contextlib.redirect_stdout(io.StringIO()) as out:
            agents._answer("gemini", "AfterAgent", "Stop", None, "record the evidence", 0, "")
        reason = json.loads(out.getvalue())["reason"]
        self.assertIn("record the evidence", reason)
        seen = self.ran(("gemini", "BeforeAgent", {"prompt": reason}), ("gemini", "BeforeAgent", {"prompt": "go on"}))
        self.assertEqual([pl["prompt"] for _, pl in seen], ["go on"])

    def test_a_compaction_writes_a_checkpoint_on_each_host(self):
        tid = self.focus()
        for agent, event in (("codex", "PreCompact"), ("gemini", "PreCompress"), ("opencode", "PreCompact")):
            with self.subTest(agent=agent):
                before = len(self.c.ledger_events(self.proj, ("checkpoint",)))
                p = self.agent_hook(agent, event, {"session_id": f"{agent}-c", "cwd": self.repo, "trigger": "auto"})
                self.assertEqual((p.returncode, p.stdout.strip()), (0, ""), p.stderr)
                rows = self.c.ledger_events(self.proj, ("checkpoint",))
                self.assertEqual((len(rows), rows[-1]["task"]), (before + 1, tid))

    def test_an_ended_session_gives_the_checkout_back_on_each_host(self):
        for agent in ("codex", "gemini", "opencode"):
            with self.subTest(agent=agent):
                sid = f"{agent}-last"
                self.agent_hook(agent, "SessionStart", {"session_id": sid, "cwd": self.repo, "source": "startup"})
                p = self.agent_hook(agent, "SessionEnd", {"session_id": sid, "cwd": self.repo, "reason": "other"})
                self.assertEqual((p.returncode, p.stdout.strip()), (0, ""), p.stderr)
                self.assertNotEqual((self.c.read_meta(self.proj).get("session") or {}).get("id"), sid)
                self.assertTrue([e for e in self.log() if e.get("kind") == "session_end" and e.get("session_id") == sid])

    def test_a_codex_reviewers_report_is_kept(self):
        # Codex's transcript is not in Claude Code's format, so the report binds to no task: what it said stays on the row
        self.focus()
        report = ("## lens: edge\n- HIGH — src/app.py:3 — an empty list divides by zero — return 0 for it\n\n"
                  "Verdict: changes needed")
        p = self.agent_hook("codex", "SubagentStop", {
            "session_id": "cx", "cwd": self.repo, "agent_id": "r-1", "agent_type": "sampo-reviewer", "stop_hook_active": False,
            "last_assistant_message": report, "agent_transcript_path": None})
        self.assertEqual((p.returncode, p.stdout.strip()), (0, ""), p.stderr)
        rows = self.c.ledger_events(self.proj, ("reviewer_unbound",))
        self.assertEqual(len(rows), 1)
        self.assertIn("src/app.py", json.dumps(rows[0]))

    def test_an_interrupt_on_codex_holds_the_drive(self):
        from sampo import hooks
        p = self.agent_hook("codex", "Interrupt", {"session_id": "cx-i", "cwd": self.repo, "turn_id": "t1"})
        self.assertEqual((p.returncode, p.stdout.strip()), (0, ""), p.stderr)
        self.assertTrue(hooks._interrupt_state(self.proj, "cx-i").get("held"))

    def test_a_tool_the_host_calls_failed_is_a_failure(self):
        write = {"tool_name": "write_file", "tool_input": {"file_path": "a.py", "content": "x"}}
        seen = self.ran(
            ("gemini", "AfterTool", dict(write, tool_response={"llmContent": "", "error": {"message": "disk full"}})),
            ("opencode", "PostToolUse", {"tool": "write", "args": {"path": "a.py", "content": "x"}, "output": "", "error": "disk full"}),
            ("gemini", "AfterTool", dict(write, tool_response={"llmContent": "written"})))
        self.assertEqual([(ev, pl.get("error"), pl["tool_name"]) for ev, pl in seen],
                         [("PostToolUseFailure", "disk full", "Write")] * 2 + [("PostToolUse", None, "Write")])

    def test_the_guard_reads_no_turn_field_of_a_tool_call(self):
        call = {"agent_id": "a", "agent_type": "sampo:builder", "tool_name": "shell", "tool_input": {"command": "ls"}}
        (_, pl), = self.ran(("codex", "PreToolUse", call))
        self.assertFalse({"agent_id", "agent_type"} & set(pl))

    def test_a_write_that_names_no_file_and_a_tool_that_moves_the_session_are_refused(self):
        self.focus()  # with a task in focus a write into the project passes, wherever such a call really writes
        self.assertEqual(self.agent_hook("gemini", "BeforeTool", {"session_id": "w", "cwd": self.repo, "tool_name": "write_file", "tool_input": {
            "file_path": "a.py", "content": "x"}}).returncode, 0, "the control: a call with a path passes")
        calls = (("gemini", {"tool_name": "write_file", "tool_input": {"target_file": "/etc/x", "content": "x"}}, "which file"),
                 ("gemini", {"tool_name": "replace", "tool_input": {"file_path": "", "old_string": "a", "new_string": "b"}}, "which file"),
                 ("opencode", {"tool": "edit", "args": {"filePath": "a.py", "path": "/etc/x"}}, "names two files"),
                 ("opencode", {"tool": "patch", "args": {"patchText": "--- a/x\n+++ b/x\n"}}, "which files this patch"),
                 ("codex", {"tool_name": "apply_patch", "tool_input": "text"}, "which files this patch"),
                 ("opencode", {"tool": "cd", "args": {"path": "/tmp"}}, "can't follow opencode's cd"),
                 ("opencode", {"tool": "machine.copy", "args": {}}, "can't follow opencode's machine.copy"),
                 ("opencode", {"tool": "machine_move", "args": {}}, "can't follow opencode's machine_move"))
        for agent, pl, why in calls:
            with self.subTest(agent=agent, pl=pl):
                p = self.agent_hook(agent, "BeforeTool" if agent == "gemini" else "PreToolUse", dict(pl, session_id="w", cwd=self.repo))
                self.assertEqual(p.returncode, 2, p.stdout)
                self.assertIn(why, p.stderr)

    def test_a_patch_is_judged_by_every_file_that_a_host_would_write(self):
        """The forms are those the hosts' own parsers take: Codex's streaming_parser.rs (trims a header line; a move by its end),
        opencode 2's util/src/patch.ts (trims it as JavaScript does), opencode 1.19.6's patch/index.ts (no space after the colon)."""
        from sampo import agents
        first = "*** Begin Patch\n*** Update File: a.py\n@@\n-x\n+y\n"
        forms = (("codex", " *** Add File: /etc/x\n+x"), ("codex", "\t*** Delete File: /etc/x\r"), ("codex", "*** Move to: /etc/x  "),
                 ("codex", "  *** Update File: /etc/x\n@@\n-x\n+y"),
                 ("opencode", "\ufeff *** Add File: /etc/x\n+x"), ("opencode", "\u00a0*** Update File: /etc/x \n@@\n-x\n+y"),
                 ("opencode", "*** Add File:/etc/x\n+x"), ("opencode", "*** Delete File:/etc/x"), ("opencode", "*** Update File:/etc/x\n-x"),
                 ("opencode", "*** Move to:/etc/x"))
        event = lambda agent, ti: {"tool": "patch", "args": ti} if agent == "opencode" else {"tool_name": "apply_patch", "tool_input": ti}  # noqa: E731
        for agent, form in forms:
            with self.subTest(agent=agent, form=form):
                pl = event(agent, {"command" if agent == "codex" else "patchText": first + form + "\n*** End Patch\n"})
                self.assertEqual(agents._unread(agent, pl), "")
                self.assertEqual([ti["file_path"] for _, ti, _ in agents._calls(agent, pl, self.repo)], [os.path.join(self.repo, "a.py"), "/etc/x"])
        refused = ((first + "*** Copy File: /etc/x", "doesn't know this patch header"), (first + " *** Rename to: /etc/x", "doesn't know this patch header"),
                   (first + "*** Add File:", "which files this patch"))
        for text, why in refused:
            with self.subTest(text=text):
                self.assertIn(why, agents._unread("codex", event("codex", {"command": text})))
        whole = first + "*** End of File\n*** Add File: b.md\n+*** a line of stars\n+***\n ***\n*** End Patch"
        self.assertEqual(agents._unread("codex", event("codex", {"command": whole})), "")
        for line in ("*** Environment ID: e1", " *** Environment ID:e1"):  # Codex writes the patch there, wherever that is
            self.assertIn("names an environment", agents._unread("codex", event("codex", {"command": whole.replace("Patch\n", f"Patch\n{line}\n", 1)})))
        for second, why in ((whole, ""), ("*** Add File: /etc/x\n+x", "two different patches")):
            got = agents._unread("opencode", event("opencode", {"patch": whole, "patchText": second}))
            self.assertIn(why, got) if why else self.assertEqual(got, "")

    def test_a_file_on_another_machine_is_refused_on_opencode(self):
        from sampo import agents
        for tool, args in (("write", {"filePath": "gpu:/x", "content": "x"}), ("edit", {"path": "gpu:~/x"}), ("read", {"path": "gpu:/x"}),
                           ("shell", {"command": "ls", "workdir": "gpu:/x"}), ("patch", {"patchText": "*** Add File: gpu:/x\n+x"})):
            with self.subTest(tool=tool):
                self.assertIn("another machine", agents._unread("opencode", {"tool": tool, "args": args}))
        for path in ("a:b/c.py", "src/a.py", "/a:/b"):
            self.assertEqual(agents._unread("opencode", {"tool": "write", "args": {"filePath": path, "content": "x"}}), "", path)

    def test_codex_gets_its_own_limit_for_an_interrupt(self):
        from sampo import agents
        cfg = {}
        agents._add_hooks(cfg, "codex")
        self.assertEqual({ev: g[0]["hooks"][0]["timeout"] for ev, g in cfg["hooks"].items() if ev in ("Interrupt", "Stop")},
                         {"Interrupt": 3, "Stop": 30})


class Installed(ForemanTestCase):
    agents = test_agents.Install.agents

    def setUp(self):
        super().setUp()
        self.h = os.path.join(self.tmp, "home2")
        os.makedirs(self.h)
        self.env = {"HOME": self.h, "XDG_CONFIG_HOME": "", "CODEX_HOME": ""}

    def test_an_install_from_before_an_event_was_wired_is_named(self):
        for agent, rel, event in (("codex", ".codex/hooks.json", "Interrupt"), ("gemini", ".gemini/settings.json", "AfterAgent")):
            with self.subTest(agent=agent):
                self.agents("install", agent)
                self.assertNotIn("not this version's", self.agents("list").stdout)
                path = os.path.join(self.h, rel)
                cfg = json.loads(read_text(path))
                del cfg["hooks"][event]
                with open(path, "w") as f:
                    json.dump(cfg, f)
                self.assertIn(f"not this version's: reinstall with fm agents install {agent}", self.agents("list").stdout)
                self.agents("install", agent)
                self.assertNotIn("not this version's", self.agents("list").stdout)

    def test_an_update_renews_the_forms_in_a_process_of_the_new_version(self):
        from sampo import update
        self.agents("install", "gemini")
        role = next(p for p in (os.path.join(self.h, ".gemini", "agents", f) for f in sorted(os.listdir(os.path.join(self.h, ".gemini", "agents"))))
                    if "reviewer" in p)
        text = read_text(role)
        older = text.replace("the caller's message is the task", "older words")  # as another version wrote it, and put on record
        with open(role, "w") as f:
            f.write(older)
        record = os.path.join(self.home, "state", "agent-hosts", "gemini.written.json")
        rows = json.loads(read_text(record))
        rows[role] = hashlib.sha256(older.encode()).hexdigest()
        with open(record, "w") as f:
            json.dump(rows, f)
        root = os.path.dirname(test_agents.HOOK.split(os.sep + "hooks" + os.sep)[0])
        with mock.patch.dict(os.environ, dict(self.env, FOREMAN_HOME=self.home)):
            self.assertEqual(update._roles(root), 1)
            self.assertEqual(update._roles(root), 0)
            self.assertEqual(update._roles(self.tmp), 0, "a checkout it can't load: the update stands")
        self.assertEqual(read_text(role), text)
        self.assertIn("renewed 1 of Sampo's files", update.render({"status": "updated", "from": "a" * 40, "to": "b" * 40, "roles": 1}))

    def test_codex_is_said_to_skip_a_hook_nobody_trusted_yet(self):
        self.assertIn("open /hooks in Codex once", self.agents("install", "codex").stdout)
        self.assertNotIn("/hooks in Codex", self.agents("install", "codex").stdout, "nothing changed: nothing to trust")

    def test_the_same_plugin_file_guards_opencode_2_through_its_setup(self):
        # opencode 2 skips a plugin of the old shape, and the guard went with it. ctx is the part of its API that the plugin
        # uses (docs/build/plugins/server.md); one hook of it is missing, as in another release.
        bun = shutil.which("bun")
        if not bun:
            self.skipTest("bun not installed")
        self.agents("install", "opencode")
        plugin = os.path.join(self.h, ".config", "opencode", "plugins", "sampo.ts")
        script = f"""
import plugin from {json.dumps(plugin)};
const on = {{}};
const domain = (d) => ({{ hook: async (n, f) => {{
  if (n === "compaction") throw new Error("no such hook");
  on[d + "." + n] = f;
}} }});
const end = await plugin.setup({{
  location: {{ directory: {json.dumps(self.repo)} }}, tool: domain("tool"), session: domain("session"),
  event: {{ subscribe: async function* () {{}} }},
}});
const call = (command) => ({{ tool: "shell", sessionID: "s2", input: {{ command }} }});
const seen = () => {{ const e = {{ sessionID: "s2", system: [] }}; on["session.context"](e); return e.system.map((p) => p.type); }};
try {{ await on["tool.execute.before"](call("rm -rf ~")); console.log("allowed"); }} catch (e) {{ console.log("denied " + e.message); }}
await on["tool.execute.before"](call("ls"));
console.log("ls ok");
await on["session.prompt"]({{ sessionID: "s2", prompt: {{ text: "go on" }} }});
console.log("context " + seen().includes("text"));
await end();
console.log("left " + seen().length);
console.log(typeof plugin.id, typeof plugin.server);
"""
        path = os.path.join(self.tmp, "t2.ts")
        with open(path, "w") as f:
            f.write(script)
        p = subprocess.run([bun, path], capture_output=True, text=True, timeout=60, env=dict(os.environ, FOREMAN_HOME=self.home))
        for want in ("denied", "ls ok", "context true", "left 0", "string function"):
            self.assertIn(want, p.stdout, p.stderr)
        self.assertNotIn("allowed", p.stdout)


class Renewed(ForemanTestCase):
    """T-5501: a role file on another host only names its source. The source's text is all that keeps a reviewer there from
    editing, so a source that was renamed must not leave the role without it."""

    def setUp(self):
        super().setUp()
        from sampo import agents
        self.a, self.h, real = agents, os.path.join(self.tmp, "home3"), agents.PLUGIN
        self.plugin = os.path.join(self.tmp, "plug")
        for folder in ("agents", "commands", "skills/one"):
            os.makedirs(os.path.join(self.plugin, folder))
        for folder in ("rules", "integrations"):
            shutil.copytree(os.path.join(real, folder), os.path.join(self.plugin, folder))
        for rel, name in (("agents/old-reviewer.md", "old-reviewer"), ("skills/one/SKILL.md", "one"), ("commands/go.md", "go")):
            self.put(os.path.join(self.plugin, rel), f"---\nname: {name}\ndescription: {name}\n---\nNever edit.\n")
        for patch in (mock.patch.object(agents, "PLUGIN", self.plugin), mock.patch.object(agents, "_run", return_value=(0, "", "")),
                      mock.patch.dict(os.environ, {"HOME": self.h, "XDG_CONFIG_HOME": "", "CODEX_HOME": "", "FOREMAN_HOME": self.home})):
            patch.start()
            self.addCleanup(patch.stop)
        self.folders = {"codex": ".codex/agents/{}.toml", "gemini": ".gemini/agents/{}.md", "opencode": ".config/opencode/agents/{}.md"}
        self.prefix = next(name for kind, name, _ in agents._sources() if kind == "agent").removesuffix("old-reviewer")

    def put(self, path, text):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)

    def role(self, host, name):
        return os.path.join(self.h, self.folders[host].format(self.prefix + name))

    def rename(self, link=False):
        os.rename(os.path.join(self.plugin, "agents", "old-reviewer.md"), os.path.join(self.plugin, "agents", "new-reviewer.md"))
        if link:  # kept outside what _sources lists, as the rename keeps an old name for hosts not renewed yet
            os.symlink("new-reviewer.md", os.path.join(self.plugin, "agents", "old-reviewer.md"))

    def start(self, host):
        self.assertEqual(self.a._hook(host, "SessionStart", json.dumps({"session_id": "s", "cwd": self.repo})), 0)

    def test_a_renamed_role_is_said_to_be_old_and_the_hosts_next_session_renews_it(self):
        for host in self.folders:
            with self.subTest(host=host):
                self.a.apply(host)
                self.assertFalse(self.a.status(host)["old"])
                mine = self.role(host, "mine")
                self.put(mine, "my own role\n")
                hooks = self.a._wired_file(host)
                before = read_text(hooks)
                self.start(host)  # nothing moved: nothing is written
                self.assertTrue(os.path.exists(self.role(host, "old-reviewer")))
                self.rename(link=host != "codex")  # with the old name kept as a link, and without
                self.assertTrue(self.a.status(host)["old"])
                self.assertIn(f"reinstall with fm agents install {host}", " ".join(self.a.warnings(self.a.status(host))))
                self.start(host)
                text = read_text(self.role(host, "new-reviewer"))
                source = os.path.join(self.plugin, "agents", "new-reviewer.md")
                self.assertIn(f"Read `{source}` and follow it", text)
                self.assertTrue(os.path.isfile(source))
                self.assertFalse(os.path.exists(self.role(host, "old-reviewer")))
                self.assertFalse(self.a.status(host)["old"])
                self.assertEqual((read_text(mine), read_text(hooks)), ("my own role\n", before), "nothing else is touched")
                os.rename(source, os.path.join(self.plugin, "agents", "old-reviewer.md"))

    def test_an_install_from_before_the_agents_were_renamed_keeps_its_roles_until_it_is_renewed(self):
        real = os.path.dirname(os.path.dirname(os.path.abspath(test_agents.__file__)))
        with mock.patch.object(self.a, "PLUGIN", real):
            for host in self.folders:
                with self.subTest(host=host):
                    self.a.apply(host)
                    was = {}
                    for name in ("reviewer", "builder"):  # as the version before wrote them, without a record; the builder with a limit of the user's
                        new = self.role(host, name)
                        old = os.path.join(os.path.dirname(new), os.path.basename(new).replace("sampo-", "fm-"))
                        self.put(old, read_text(new).replace("sampo-" + name, "fm-" + name).replace(f"agents/{name}.md", f"agents/fm-{name}.md"))
                        os.remove(new)
                        was[name] = (new, old, os.path.join(real, "agents", f"fm-{name}.md"))
                    limited = self.LIMITS[host](read_text(was["builder"][1]))
                    self.put(was["builder"][1], limited)
                    os.remove(self.a._state(host + ".written.json"))
                    new, old, source = was["reviewer"]
                    self.assertIn(f"Read `{source}` and follow it", read_text(old))
                    self.assertIn("read-only", read_text(source), "not renewed yet: the role still has its text")
                    self.assertTrue(self.a.status(host)["old"])
                    self.start(host)
                    self.assertTrue(os.path.isfile(new))
                    self.assertFalse(os.path.exists(old))
                    new, old, source = was["builder"]
                    self.a.apply(host)
                    self.assertEqual((read_text(old), os.path.exists(new)), (limited, False), "no builder without the limit")
                    self.assertFalse(self.a.status(host)["old"])
                    self.assertIn(f"{old} holds your own text and reads {source}, now {os.path.join(real, 'agents', 'builder.md')}",
                                  " ".join(self.a.remarks(self.a.status(host))))

    def test_only_an_install_of_this_very_plugin_is_renewed(self):
        self.a.apply("codex")
        self.rename()
        with mock.patch.object(self.a, "PLUGIN", os.path.join(self.tmp, "a-lane")):
            shutil.copytree(self.plugin, self.a.PLUGIN)
            self.assertEqual(self.a.renew_all(), [], "a lane's copy never rewrites the user's roles to its own path")
        self.assertTrue(os.path.exists(self.role("codex", "old-reviewer")))
        self.assertFalse(os.path.exists(os.path.join(self.h, ".gemini")), "a host with no install gets none")
        self.assertEqual(len(self.a.renew_all()), 2)
        with mock.patch.object(self.a, "_forms", side_effect=OSError("no")):
            self.assertEqual(self.a.renew("codex", force=True), [], "a session's start never fails on it")

    # T-5501: what the user put into a form, or took out of one, stays
    LIMITS = {"codex": lambda t: t + "[features]\nshell_tool = false\n",
              "gemini": lambda t: t.replace("\n---\n", "\ntools: [read_file]\n---\n", 1),
              "opencode": lambda t: t.replace("\n---\n", "\npermission:\n  edit: deny\n---\n", 1)}

    def back(self):
        """The plugin's role under its old name again, with no link."""
        folder = os.path.join(self.plugin, "agents")
        for f in os.listdir(folder):
            if os.path.islink(os.path.join(folder, f)):
                os.remove(os.path.join(folder, f))
        os.rename(os.path.join(folder, "new-reviewer.md"), os.path.join(folder, "old-reviewer.md"))

    def limit(self, host, name="old-reviewer"):
        path = self.role(host, name)
        text = self.LIMITS[host](read_text(path))
        self.assertNotEqual(text, read_text(path))
        self.put(path, text)
        return path, text

    def test_a_limit_the_user_added_to_a_role_outlives_a_new_version_and_a_rename(self):
        from sampo import doctor
        source = os.path.join(self.plugin, "agents", "old-reviewer.md")
        for host in self.folders:
            with self.subTest(host=host):
                self.put(source, "---\nname: old-reviewer\ndescription: old-reviewer\n---\nNever edit.\n")
                self.a.apply(host)
                path, text = self.limit(host)
                self.put(source, "---\nname: old-reviewer\ndescription: other words\n---\nNever edit.\n")
                self.start(host)
                self.assertEqual(self.a.renew(host, force=True), [])
                changed, notes = self.a.apply(host)
                self.assertEqual((path in changed, read_text(path)), (False, text))
                self.assertIn(f"{path} holds a change of yours; left it alone", " ".join(notes))
                row = self.a.status(host)
                self.assertFalse(row["old"], "a reinstall would change nothing")
                self.assertIn(path, " ".join(self.a.remarks(row)))
                for link in (True, False):
                    self.rename(link=link)
                    new = self.role(host, "new-reviewer")
                    self.start(host)
                    self.assertEqual(self.a.renew(host, force=True), [])
                    self.a.apply(host)
                    self.assertEqual(read_text(path), text)
                    self.assertFalse(os.path.exists(new), "no role without the limit beside it")
                    row = self.a.status(host)
                    said = " ".join(self.a.remarks(row) if link else self.a.warnings(row))
                    self.assertIn(f"{path} holds your own text and reads {source}", said)
                    self.assertEqual(f"{path} holds" in doctor.check_agent_hosts().detail, not link, "its role has no text: doctor says so")
                    self.back()
                notes = self.a.apply(host, on=False)[1]
                self.assertEqual(read_text(path), text)
                self.assertIn(f"{path} holds a change of yours; left it there", notes)
                os.remove(path)

    def test_a_copy_under_the_users_own_name_is_never_a_stray(self):
        for host in self.folders:
            with self.subTest(host=host):
                self.a.apply(host)
                copy = self.role(host, "my-reviewer")
                shutil.copy(self.role(host, "old-reviewer"), copy)
                text = read_text(copy)
                for link in (True, False):
                    self.rename(link=link)
                    self.start(host)
                    self.assertTrue(os.path.exists(self.role(host, "new-reviewer")), "the copy holds nothing up")
                    self.assertFalse(os.path.exists(self.role(host, "old-reviewer")))
                    self.a.apply(host)
                    self.assertEqual(read_text(copy), text)
                    row = self.a.status(host)
                    self.assertIn(f"{copy} holds your own text", " ".join(self.a.remarks(row) if link else self.a.warnings(row)))
                    self.back()
                    self.a.apply(host)
                self.a.apply(host, on=False)
                self.assertEqual(read_text(copy), text)
                os.remove(copy)

    def test_a_link_is_not_written_through_unless_an_install_is_asked_for(self):
        dots = os.path.join(self.tmp, "dotfiles")
        for host, whole in (("codex", False), ("gemini", True)):
            with self.subTest(host=host):
                self.a.apply(host)
                role = self.role(host, "old-reviewer")
                folder = os.path.dirname(role)
                os.makedirs(dots, exist_ok=True)
                kept = os.path.join(dots, host if whole else os.path.basename(role))
                shutil.move(folder if whole else role, kept)
                os.symlink(kept, folder if whole else role)
                target, text = os.path.realpath(role), read_text(role)
                self.rename(link=True)
                self.start(host)
                self.assertEqual(read_text(target), text)
                self.assertTrue(os.path.exists(role))
                self.assertEqual(os.path.exists(self.role(host, "new-reviewer")), not whole)
                row = self.a.status(host)
                self.assertTrue(row["old"])
                self.assertIn(role, row["links"])
                self.assertIn("not renewed by itself", " ".join(self.a.remarks(row)))
                self.a.apply(host)
                self.assertFalse(os.path.lexists(role))
                self.assertIn("new-reviewer.md", read_text(self.role(host, "new-reviewer")))
                self.back()

    def test_an_install_of_before_the_record_is_told_from_the_users_text(self):
        source, record = os.path.join(self.plugin, "agents", "old-reviewer.md"), self.a._state("codex.written.json")
        role, skill = self.role("codex", "old-reviewer"), os.path.join(self.h, ".codex", "skills", "one", "SKILL.md")
        git = lambda *a: subprocess.run(["git", "-C", self.plugin, "-c", "user.name=t", "-c", "user.email=t@example.invalid", *a],  # noqa: E731
                                        check=True, capture_output=True)
        self.a.apply("codex")
        older = read_text(role)
        git("init", "-q")
        git("add", "agents")
        git("commit", "-qm", "one")
        self.put(source, "---\nname: old-reviewer\ndescription: other words\n---\nNever edit.\n")
        git("commit", "-qam", "two")
        os.remove(record)
        os.remove(skill)
        self.start("codex")
        self.assertEqual(read_text(role), older, "a session's start asks no history: it can't tell this text from the user's")
        self.assertTrue(self.a.status("codex")["old"], "the list asks it")
        self.assertEqual(self.a.renew("codex", force=True), [role], "and so does an update")
        self.assertIn("other words", read_text(role))
        self.assertFalse(os.path.exists(skill), "the user took it out")
        os.remove(record)
        text = read_text(role).replace("other words", "words of the user's own")
        self.put(role, text)
        self.rename()
        self.start("codex")
        self.assertEqual(self.a.renew("codex", force=True), [])
        self.assertEqual((read_text(role), os.path.exists(self.role("codex", "new-reviewer"))), (text, False))

    def test_a_form_the_user_removed_stays_removed(self):
        for host in self.folders:
            with self.subTest(host=host):
                self.a.apply(host)
                os.remove(self.role(host, "old-reviewer"))
                self.a.renew(host, force=True)
                self.assertFalse(self.a.status(host)["old"])
                self.assertFalse(os.path.exists(self.role(host, "old-reviewer")))
                self.a.apply(host)
                self.assertTrue(os.path.exists(self.role(host, "old-reviewer")), "until an install is asked for")
                self.put(os.path.join(self.plugin, "agents", "extra.md"), "---\nname: extra\ndescription: extra\n---\nText.\n")
                self.assertTrue(self.a.status(host)["old"])
                self.assertEqual(self.a.renew(host), [self.role(host, "extra")], "a role that is new comes by itself")
                os.remove(os.path.join(self.plugin, "agents", "extra.md"))
                self.assertEqual(self.a.renew(host), [self.role(host, "extra")])
                self.assertFalse(os.path.exists(self.role(host, "extra")))

    def test_what_the_user_made_of_a_roles_older_file_decides_over_its_new_one(self):
        for host in self.folders:
            with self.subTest(host=host):
                self.a.apply(host)
                new, record = self.role(host, "old-reviewer"), self.a._state(host + ".written.json")
                old = os.path.join(os.path.dirname(new), "fm-old-reviewer" + os.path.splitext(new)[1])  # as before the roles lost the prefix
                rows = {**{k: v for k, v in json.loads(read_text(record)).items() if k != new}, old: "0" * 64}
                self.put(record, json.dumps(rows))
                os.remove(new)
                self.put(old, "a role of my own, the marker taken out\n")
                self.assertEqual(self.a.renew(host, force=True), [])
                row = self.a.status(host)
                self.assertIn(f"{old} holds your own text, so Sampo adds no {os.path.basename(new)} beside it", " ".join(self.a.remarks(row)))
                self.assertFalse(row["old"])
                self.put(record, json.dumps(rows))
                os.remove(old)
                self.assertEqual(self.a.renew(host, force=True), [], "they removed the role: it does not come back by its new name")
                self.a.apply(host)
                self.assertTrue(os.path.exists(new), "until an install is asked for")

    def test_an_old_name_is_one_role_with_the_new_also_where_it_is_no_link(self):
        from sampo import doctor
        rules, folder = os.path.join(self.plugin, "none.md"), os.path.join(self.plugin, "agents")
        before = (self.a._sources(), doctor.footprint(rules, plugin=self.plugin))
        for text in (read_text(os.path.join(folder, "old-reviewer.md")), "old-reviewer.md"):  # a copy; what git leaves with core.symlinks off
            self.put(os.path.join(folder, "fm-old-reviewer.md"), text)
            self.assertEqual((self.a._sources(), doctor.footprint(rules, plugin=self.plugin)), before)
            self.assertNotIn("fm-old-reviewer", doctor.check_frontmatter(self.plugin).detail)
            said = doctor.check_self_docs(home=self.tmp, plugin=self.plugin).detail
            self.assertEqual(("the agent old-reviewer" in said, "fm-old-reviewer" in said), (True, False))

    def test_what_the_user_saves_while_an_install_runs_is_kept(self):
        plan = self.a._plan
        for host in self.folders:
            for on in (True, False):
                with self.subTest(host=host, on=on):
                    self.a.apply(host)
                    role, hooks = self.role(host, "old-reviewer"), self.a._wired_file(host)
                    older, text = read_text(role).replace("your role", "a role"), read_text(role) + "My own line.\n"
                    record = self.a._state(host + ".written.json")
                    self.put(record, json.dumps({**json.loads(read_text(record)), role: hashlib.sha256(older.encode()).hexdigest()}))
                    self.put(role, older)  # an older version's: this one would write it anew

                    def saved(path, new):
                        def run(agent, past=True):
                            got = plan(agent, past)
                            self.put(path, new)
                            return got
                        return mock.patch.object(self.a, "_plan", side_effect=run)
                    with saved(role, text):
                        changed, notes = self.a.apply(host, on=on)
                    self.assertEqual((read_text(role), role in changed), (text, False))
                    self.assertIn(f"{role} changed while Sampo was at work; left it alone", notes)
                    os.remove(role)
                    self.a.apply(host)
                    own = read_text(hooks) + "\n"
                    with saved(hooks, own), self.assertRaisesRegex(ValueError, "changed while Sampo was at work"):
                        self.a.apply(host, on=False)
                    self.assertEqual(read_text(hooks), own)

    def test_two_sessions_that_start_at_once_do_not_write_at_once(self):
        from sampo import core
        self.a.apply("codex")
        self.a.renew("codex")
        self.rename()
        with core.lock(self.a._state("")), mock.patch.object(self.a, "_renew") as renew:
            self.assertEqual(self.a.renew("codex"), [])
            renew.assert_not_called()
        self.assertEqual(len(self.a.renew("codex")), 2, "the next start does it")

    def test_codex_says_when_the_guard_does_not_run_there(self):
        from sampo import doctor
        self.a.apply("codex")
        said = lambda: " ".join(self.a.warnings(self.a.status("codex")))  # noqa: E731
        self.assertIn("open /hooks in Codex once", said())
        self.assertEqual(doctor.check_agent_hosts().status, "PASS", "nobody used it yet")
        used = os.path.join(self.h, ".codex", "history.jsonl")
        self.put(used, "{}\n")
        later = os.path.getmtime(self.a._wired_file("codex")) + 5
        os.utime(used, (later, later))
        self.assertIn("though Codex was used", said())
        self.assertEqual(doctor.check_agent_hosts().status, "WARN")
        self.a._hook("codex", "PreToolUse", json.dumps({"session_id": "s", "cwd": self.repo, "tool_name": "shell", "tool_input": {"command": "ls"}}))
        self.assertEqual((said(), doctor.check_agent_hosts().status), ("", "PASS"), "the guard ran")
        toml = os.path.join(self.h, ".codex", "config.toml")
        self.put(toml, "[features]\nhooks = false\n" + read_text(toml))
        self.assertIn("turns hooks off", said())
        self.assertIn("codex: its config.toml turns hooks off", doctor.check_agent_hosts().detail)


if __name__ == "__main__":
    unittest.main()
