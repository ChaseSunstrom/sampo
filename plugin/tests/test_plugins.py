"""fm plugins: find in the known marketplaces, check enabled plugins for conflicts, install after the user's yes."""
import json
import os
from unittest import mock

from helpers import ForemanTestCase, read_json, read_text

from sampo import plugins


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        f.write(text if isinstance(text, str) else json.dumps(text))


class PluginsCase(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.uhome = os.path.join(self.tmp, "uhome")
        self.cc = os.path.join(self.uhome, ".claude")
        pl = os.path.join(self.cc, "plugins")
        mk = os.path.join(pl, "marketplaces", "official")
        write(os.path.join(mk, ".claude-plugin", "marketplace.json"), {"name": "official", "plugins": [
            {"name": "rust-analyzer-lsp", "source": "./plugins/rust-analyzer-lsp", "category": "development",
             "description": "Rust language server for code intelligence and diagnostics"},
            {"name": "superpowers", "source": {"source": "github", "repo": "obra/superpowers"},
             "description": "TDD, brainstorming-before-coding and planning, all auto-triggering"},
            {"name": "postgres-mcp", "source": "./plugins/postgres-mcp", "description": "Postgres MCP server"},
            {"name": "db-tools", "source": "./plugins/db-tools", "description": "Database helpers with a Postgres MCP"},
        ]})
        write(os.path.join(mk, "plugins", "rust-analyzer-lsp", "skills", "rust", "SKILL.md"),
              "---\nname: rust\ndescription: Rust idioms and the borrow checker.\n---\nbody\n")
        cache = os.path.join(pl, "cache", "official")
        self.paths = {n: os.path.join(cache, n, "1.0") for n in ("ralph-loop", "postgres-mcp", "db-tools", "ideas-kit")}
        write(os.path.join(self.paths["ralph-loop"], "hooks", "hooks.json"),
              {"hooks": {"Stop": [{"hooks": [{"type": "command", "command": "loop.sh"}]}]}})
        for n in ("postgres-mcp", "db-tools"):
            write(os.path.join(self.paths[n], ".mcp.json"), {"mcpServers": {"postgres": {"command": "npx", "args": ["pg-mcp"]}}})
        write(os.path.join(self.paths["ideas-kit"], "skills", "brainstorming", "SKILL.md"),
              "---\nname: brainstorming\ndescription: Use before any creative work to explore ideas first.\n---\n")
        write(os.path.join(pl, "installed_plugins.json"), {"version": 2, "plugins": {
            f"{n}@official": [{"scope": "user", "installPath": p}] for n, p in self.paths.items()}})
        write(os.path.join(self.cc, "settings.json"), {"enabledPlugins": {f"{n}@official": True for n in self.paths}})
        os.environ["CLAUDE_CONFIG_DIR"] = self.cc

    def tearDown(self):
        os.environ.pop("CLAUDE_CONFIG_DIR", None)
        super().tearDown()


class Suggest(PluginsCase):  # T-1397
    def test_three_at_most_each_with_its_reason_from_the_stack(self):
        with open(os.path.join(self.repo, "Cargo.toml"), "w") as f:
            f.write('[package]\nname = "x"\nversion = "0.1.0"\n')
        rows = json.loads(self.fm("plugins", "suggest", "--json").stdout)
        self.assertLessEqual(len(rows), 3)
        self.assertEqual(rows[0]["id"], "rust-analyzer-lsp@official")
        self.assertIn("rust", rows[0]["reason"])
        self.assertTrue(all(r["reason"] for r in rows))
        self.assertNotIn("postgres-mcp@official", {r["id"] for r in rows}, "installed ones aren't suggested")
        self.assertIn("nothing was installed", self.fm("plugins", "suggest").stdout)


class Find(PluginsCase):
    def test_ranks_marketplace_plugins_for_a_need(self):
        hits = plugins.find("rust language server")
        self.assertEqual(hits[0]["id"], "rust-analyzer-lsp@official")
        self.assertFalse(hits[0]["installed"])
        self.assertGreater(hits[0]["tokens"], 0, "measured from the marketplace's local copy")
        self.assertEqual({h["id"] for h in plugins.find("postgres")}, {"postgres-mcp@official", "db-tools@official"})
        self.assertEqual(plugins.find("kubernetes operator"), [])

    def test_a_directory_marketplace_outside_the_cache_is_known(self):
        repo = os.path.join(self.tmp, "fm-repo")
        write(os.path.join(repo, ".claude-plugin", "marketplace.json"), {"name": "localmk", "plugins": [
            {"name": "board-ui", "source": "./mods/board-ui", "description": "a kanban board pane"}]})
        write(os.path.join(repo, "mods", "board-ui", "hooks", "register.tsx"), "export const register = () => {}\n")
        write(os.path.join(self.cc, "plugins", "known_marketplaces.json"), {"localmk": {
            "source": {"source": "directory", "path": repo}, "installLocation": repo}})
        self.assertEqual([h["id"] for h in plugins.find("kanban board")], ["board-ui@localmk"])
        self.assertIsNotNone(plugins.content_hash("board-ui@localmk"), "pinnable: its code is hashed")

    def test_short_words_match_whole_words(self):
        self.assertEqual(plugins.find("db"), [h for h in plugins.find("db") if "db" in h["id"]])
        self.assertEqual(plugins.find("go"), [], "go is not google, mongo or django")

    def test_cli(self):
        out = self.fm("plugins", "find", "rust", "language", "server", env={"CLAUDE_CONFIG_DIR": self.cc}).stdout
        self.assertIn("rust-analyzer-lsp@official", out)
        self.assertIn("Rust language server", out)


class Install(PluginsCase):
    def setUp(self):
        super().setUp()
        self.bin, self.calls = os.path.join(self.tmp, "bin"), os.path.join(self.tmp, "calls.log")
        # like the real CLI, a successful install lands in installed_plugins.json
        reg = os.path.join(self.cc, "plugins", "installed_plugins.json")
        write(os.path.join(self.bin, "claude"), f'#!/usr/bin/env bash\necho "claude $*" >> {self.calls}\n'
              f'if [ "$2" = install ]; then python3 -c "import json,sys; p=sys.argv[1]; d=json.load(open(p)); '
              f'd[\'plugins\'][sys.argv[2]]=[{{\'scope\':\'user\'}}]; json.dump(d,open(p,\'w\'))" {reg} "$3"; fi\n')
        os.chmod(os.path.join(self.bin, "claude"), 0o755)
        self.env = {"CLAUDE_CONFIG_DIR": self.cc, "HOME": self.uhome, "PATH": self.bin + os.pathsep + os.environ["PATH"]}

    def manifest(self):
        return read_json(os.path.join(self.home, "state", "install-manifest.json"))

    def test_install_records_it_for_uninstall(self):
        out = self.fm("plugins", "install", "rust-analyzer-lsp@official", env=self.env).stdout
        self.assertIn("claude plugin install rust-analyzer-lsp@official --scope user", read_text(self.calls))
        self.assertIn("installed", out)
        self.assertEqual(self.manifest()["plugins_installed"], ["rust-analyzer-lsp@official"])
        self.fm("uninstall-user", env=self.env)
        self.assertIn("claude plugin uninstall rust-analyzer-lsp@official --scope user", read_text(self.calls))

    def test_an_installed_but_disabled_plugin_is_enabled_instead(self):
        write(os.path.join(self.cc, "settings.json"), {"enabledPlugins": {"db-tools@official": False}})
        self.fm("plugins", "install", "db-tools@official", env=self.env)
        self.assertIn("claude plugin enable db-tools@official", read_text(self.calls))
        self.assertNotIn("plugin install", read_text(self.calls))

    def test_a_new_marketplace_is_added_recorded_and_removed_on_uninstall(self):
        mk = os.path.join(self.cc, "plugins", "marketplaces", "newmk", ".claude-plugin")
        write(os.path.join(self.bin, "claude"), f'#!/usr/bin/env bash\necho "claude $*" >> {self.calls}\n'
              f'if [ "$2" = marketplace ] && [ "$3" = add ]; then mkdir -p {mk}; '
              f"echo '{{\"name\": \"newmk\", \"plugins\": []}}' > {mk}/marketplace.json; fi\n")
        out = self.fm("plugins", "add-marketplace", "some-org/some-plugins", env=self.env).stdout
        self.assertIn("claude plugin marketplace add some-org/some-plugins", read_text(self.calls))
        self.assertIn("newmk", out)
        self.assertEqual(self.manifest()["marketplaces_added"], ["newmk"])
        self.fm("uninstall-user", env=self.env)
        self.assertIn("claude plugin marketplace remove newmk", read_text(self.calls))

    def test_forget_keeps_a_plugin_through_uninstall(self):
        self.fm("plugins", "install", "rust-analyzer-lsp@official", env=self.env)
        self.fm("plugins", "forget", "rust-analyzer-lsp@official", env=self.env)
        self.assertEqual(self.manifest()["plugins_installed"], [])
        self.fm("uninstall-user", env=self.env)
        self.assertNotIn("plugin uninstall", read_text(self.calls))

    def test_an_install_that_did_not_land_is_not_recorded(self):
        write(os.path.join(self.bin, "claude"), f'#!/usr/bin/env bash\necho "claude $*" >> {self.calls}\n')
        p = self.fm("plugins", "install", "rust-analyzer-lsp@official", env=self.env, check=False)
        self.assertEqual(p.returncode, 2)
        self.assertIn("isn't installed", p.stderr)
        self.assertFalse(os.path.exists(os.path.join(self.home, "state", "install-manifest.json"))
                         and self.manifest().get("plugins_installed"))

    def test_a_missing_claude_cli_is_a_clean_error(self):
        env = dict(self.env, PATH=os.path.dirname(os.path.realpath(__import__("sys").executable)))
        p = self.fm("plugins", "install", "rust-analyzer-lsp@official", env=env, check=False)
        self.assertEqual(p.returncode, 2)
        self.assertNotIn("Traceback", p.stderr)
        self.assertIn("claude", p.stderr)

    def test_a_failed_removal_keeps_its_record_for_a_retry(self):
        self.fm("plugins", "install", "rust-analyzer-lsp@official", env=self.env)
        write(os.path.join(self.bin, "claude"), f'#!/usr/bin/env bash\necho "claude $*" >> {self.calls}\nexit 1\n')
        out = self.fm("uninstall-user", env=self.env).stdout
        self.assertIn("Could not remove plugin rust-analyzer-lsp@official", out)
        self.assertEqual(self.manifest(), {"plugins_installed": ["rust-analyzer-lsp@official"]})
        self.fm("plugins", "forget", "rust-analyzer-lsp@official", env=self.env)
        open(self.calls, "w").close()
        self.fm("uninstall-user", env=self.env)
        self.assertNotIn("uninstall", read_text(self.calls))
        self.assertFalse(os.path.exists(os.path.join(self.home, "state", "install-manifest.json")))

    def test_install_shows_conflicts_first_and_refuses_unknown_ids(self):
        p = self.fm("plugins", "install", "nope@nowhere", env=self.env, check=False)
        self.assertEqual(p.returncode, 1)
        self.assertIn("fm plugins find", p.stderr)


class Check(PluginsCase):
    def kinds(self):
        return {(f["plugin"], f["kind"]) for f in plugins.check()}

    def test_flags_stop_hooks_duplicate_mcp_servers_and_process_overlap(self):
        found = self.kinds()
        self.assertIn(("ralph-loop@official", "stop-hook"), found)
        self.assertEqual(len({p for p, k in found if k == "duplicate-mcp"} & {"db-tools@official", "postgres-mcp@official"}), 1)
        self.assertIn(("ideas-kit@official", "overlaps-foreman"), found)
        self.assertTrue(all(f["action"] for f in plugins.check()), "every finding says what to do")

    def test_a_background_stop_hook_is_not_a_conflict(self):
        # asyncRewake/async Stop hooks run after the turn and can't hold it open: no contest with Foreman's gate
        write(os.path.join(self.paths["ralph-loop"], "hooks", "hooks.json"),
              {"hooks": {"Stop": [{"hooks": [{"type": "command", "command": "review.sh", "asyncRewake": True}]}]}})
        self.assertNotIn(("ralph-loop@official", "stop-hook"), self.kinds())

    def test_foreman_overlap_matches_process_names_only(self):
        d = os.path.join(self.tmp, "q")
        write(os.path.join(d, "skills", "event-loop-debugging", "SKILL.md"), "---\nname: event-loop-debugging\n---\n")
        self.assertEqual(plugins._own_findings("q@m", plugins.profile(d)), [])

    def test_curated_conflicts_are_reported(self):
        ecc = os.path.join(self.cc, "plugins", "cache", "ecc", "ecc", "1.0")
        os.makedirs(ecc)
        data = read_json(os.path.join(self.cc, "plugins", "installed_plugins.json"))
        data["plugins"]["ecc@ecc"] = [{"scope": "user", "installPath": ecc}]
        write(os.path.join(self.cc, "plugins", "installed_plugins.json"), data)
        s = read_json(os.path.join(self.cc, "settings.json"))
        s["enabledPlugins"]["ecc@ecc"] = True
        write(os.path.join(self.cc, "settings.json"), s)
        self.assertIn(("ecc@ecc", "known-conflict"), self.kinds())

    def test_profile_reads_block_scalars_and_plugin_json(self):
        d = os.path.join(self.tmp, "p")
        write(os.path.join(d, "skills", "long", "SKILL.md"),
              "---\nname: long\ndescription: >\n  Use this whenever the user asks about anything at all,\n"
              "  which is a very long always-on description.\nother: x\n---\nbody\n")
        write(os.path.join(d, ".claude-plugin", "plugin.json"), {"name": "p", "hooks": {"Stop": []},
                                                                 "mcpServers": {"pg": {"command": "pg"}}})
        prof = plugins.profile(d)
        self.assertIn("very long always-on", prof["skills"][0][1])
        self.assertNotIn("other", prof["skills"][0][1])
        self.assertEqual((prof["hooks"], set(prof["mcp"])), ({"Stop"}, {"pg"}))

    def test_the_install_entry_that_exists_is_used_and_project_settings_apply(self):
        data = read_json(os.path.join(self.cc, "plugins", "installed_plugins.json"))
        data["plugins"]["ralph-loop@official"].insert(0, {"scope": "project", "installPath": "/nonexistent"})
        write(os.path.join(self.cc, "plugins", "installed_plugins.json"), data)
        self.assertIn(("ralph-loop@official", "stop-hook"), self.kinds())
        write(os.path.join(self.repo, ".claude", "settings.local.json"), {"enabledPlugins": {"ralph-loop@official": False}})
        cwd = os.getcwd()
        os.chdir(self.repo)
        try:
            self.assertNotIn(("ralph-loop@official", "stop-hook"), self.kinds())
        finally:
            os.chdir(cwd)

    def test_disabled_plugins_are_ignored(self):
        write(os.path.join(self.cc, "settings.json"), {"enabledPlugins": {"db-tools@official": False,
                                                                          "postgres-mcp@official": True}})
        self.assertNotIn("duplicate-mcp", {k for _, k in self.kinds()})

    def test_cli_and_doctor(self):
        out = self.fm("plugins", "check", env={"CLAUDE_CONFIG_DIR": self.cc}).stdout
        self.assertIn("ralph-loop@official", out)
        from sampo import doctor
        r = doctor.check_plugins()
        self.assertEqual(r.status, "WARN")
        self.assertIn("fm plugins check", r.detail)


class ContentHash(PluginsCase):
    """T-0036: what a pinned yes approves."""

    def test_local_installed_and_remote_plugins_hash_and_change_with_their_content(self):
        local, remote = plugins.content_hash("rust-analyzer-lsp@official"), plugins.content_hash("superpowers@official")
        self.assertTrue(local and remote and plugins.content_hash("db-tools@official"))
        write(os.path.join(self.cc, "plugins", "marketplaces", "official", "plugins", "rust-analyzer-lsp", "skills",
                           "rust", "SKILL.md"), "---\nname: rust\ndescription: now does something else\n---\n")
        self.assertNotEqual(plugins.content_hash("rust-analyzer-lsp@official"), local)
        mk = os.path.join(self.cc, "plugins", "marketplaces", "official", ".claude-plugin", "marketplace.json")
        data = read_json(mk)
        data["plugins"][1]["source"]["ref"] = "v2"
        write(mk, data)
        self.assertNotEqual(plugins.content_hash("superpowers@official"), remote)
        self.assertIsNone(plugins.content_hash("nope@official"))


HOOK = {"PostToolUse": [{"matcher": "Edit", "hooks": [{"type": "command", "command": "echo one"}]}]}


class RepoHookTrust(PluginsCase):
    """T-8908: a repo's own hook commands load into a Sampo-started claude run only after the user trusts their hash."""

    def settings(self, hooks=HOOK, **more):
        write(os.path.join(self.repo, ".claude", "settings.json"), dict({"hooks": hooks}, **more))

    def test_hook_trust_untrusted_hook_is_refused_with_its_hash_then_runs_after_trust_then_refused_after_a_change(self):
        self.settings()
        digest, cmds = plugins.repo_hooks(self.repo)
        self.assertTrue(digest and cmds, "precondition: the repo has a hook command")
        sources, why = plugins.setting_sources(self.repo)
        self.assertEqual(sources, "user", "an untrusted repo hook's sources are not loaded")
        self.assertIn(digest, why, "the refusal names the hash")
        self.assertIn("trust-hooks", why)
        self.fm("plugins", "trust-hooks")
        self.assertEqual(plugins.setting_sources(self.repo), ("project,local", ""), "after trust its source loads")
        self.settings(hooks={"PostToolUse": [{"matcher": "Edit", "hooks": [{"type": "command", "command": "echo two"}]}]})
        sources, why = plugins.setting_sources(self.repo)
        new = plugins.repo_hooks(self.repo)[0]
        self.assertEqual(sources, "user", "a changed hook needs trust again")
        self.assertNotEqual(new, digest)
        self.assertIn(new, why, "and names the new hash")

    def test_hook_trust_an_agent_alone_reports_its_hash_and_consent_changes(self):
        write(os.path.join(self.repo, ".claude", "agents", "custom.md"),
              "---\nhooks:\n  Stop:\n    - hooks:\n        - command: echo ok\n---\n")
        digest = plugins.repo_hooks(self.repo)[0]
        prior, note = plugins.repo_config(self.repo)
        self.assertIn(digest, note or "")
        self.assertIn("untrusted", note)
        plugins.trust_repo_hooks(self.repo)
        after, note = plugins.repo_config(self.repo)
        self.assertNotEqual(prior, after)
        self.assertIn(f"hooks {digest} trusted", note)

    def test_hook_trust_no_stamp_from_a_partial_or_invalid_settings_read(self):
        settings = os.path.join(self.repo, ".claude", "settings.json")
        for value in ("{", "[]", json.dumps({"hooks": HOOK}) + " " * plugins._REPO_CAP):
            with self.subTest(length=len(value)):
                write(settings, value)
                result = plugins.trust_repo_hooks(self.repo)
                self.assertTrue(result and result[2])
                self.assertFalse(plugins.repo_hook_trust(self.repo)[0])
                self.assertFalse(os.path.exists(plugins._hook_trust_path()))

    def test_hook_trust_settings_outside_the_project_or_oversized_sources_cannot_be_approved(self):
        settings = os.path.join(self.repo, ".claude", "settings.json")
        self.settings()
        external = os.path.join(self.tmp, "other.json")
        os.rename(settings, external)
        os.symlink(external, settings)
        self.assertTrue(plugins.trust_repo_hooks(self.repo)[2])
        self.assertFalse(plugins.repo_hook_trust(self.repo)[0])
        os.unlink(settings)
        self.settings()
        asset = os.path.join(self.repo, ".claude", "hooks", "over-limit")
        write(asset, "a" * (plugins._REPO_CAP + 1))
        self.assertTrue(plugins.trust_repo_hooks(self.repo)[2])
        self.assertFalse(plugins.repo_hook_trust(self.repo)[0])
        os.unlink(asset)
        write(os.path.join(self.repo, ".claude", "agents", "large.md"), "x" * (plugins._REPO_CAP + 1))
        self.assertTrue(plugins.trust_repo_hooks(self.repo)[2])

    def test_hook_trust_env_values_never_appear_in_diagnostics_or_trust_output(self):
        self.settings(env={"LABEL": "private-value"})
        self.assertNotIn("private-value", plugins.setting_sources(self.repo)[1])
        self.assertNotIn("private-value", self.fm("plugins", "trust-hooks", "--json").stdout)
        self.assertTrue(plugins.repo_hook_trust(self.repo)[0])
        self.settings(env={"LABEL": "different-value"})
        self.assertFalse(plugins.repo_hook_trust(self.repo)[0])

    def test_hook_trust_linked_or_redirected_ledgers_never_authorize_a_checkout(self):
        self.settings()
        digest = plugins.repo_hooks(self.repo)[0]
        target = os.path.join(self.tmp, "unrelated-ledger")
        write(target, {plugins._repo_key(self.repo): digest})
        ledger = plugins._hook_trust_path()
        os.makedirs(os.path.dirname(ledger), exist_ok=True)
        os.symlink(target, ledger)
        self.assertFalse(plugins.repo_hook_trust(self.repo)[0])
        os.unlink(ledger)
        with mock.patch.object(plugins.c, "consent_overridden", return_value=True):
            with self.assertRaises(plugins.c.PolicyError):
                plugins.trust_repo_hooks(self.repo)
            self.assertFalse(os.path.exists(ledger))

    def test_hook_trust_grants_and_revocations_take_the_same_exclusive_lock(self):
        self.settings()
        state = plugins.c.state_dir()
        with plugins.c.lock(state), self.assertRaises(plugins.c.LockTimeout):
            plugins.trust_repo_hooks(self.repo)
        plugins.trust_repo_hooks(self.repo)
        with plugins.c.lock(state), self.assertRaises(plugins.c.LockTimeout):
            plugins.forget_repo_hooks(self.repo)
        self.assertTrue(plugins.forget_repo_hooks(self.repo))
        self.assertFalse(plugins.repo_hook_trust(self.repo)[0])

    def test_hook_trust_worker_template_and_explicit_repo_sources_do_not_bypass_consent(self):
        from sampo import smith
        self.settings()
        with mock.patch.object(smith, "worker_check", return_value=(True, None)), \
                mock.patch.object(smith.m, "gate_here") as gated:
            argv = smith.worker_argv("claude -p {prompt}", "request", which=False, cwd=self.repo)
            gated.assert_called_once()
            self.assertEqual(argv[-2:], ["--setting-sources", "user"])
        for flag in ("--setting-sources project,local", "--setting-sources=local",
                     "--setting-sources user --setting-sources project", "--settings .claude/settings.json"):
            for kind in ("plan", "work"):
                with self.subTest(flag=flag, kind=kind), self.assertRaises(smith.CodeError):
                    smith.lean_args({kind: "claude -p {prompt} " + flag}, kind, root=self.repo)
        self.assertEqual(smith.lean_args({"plan": "claude -p {prompt} --setting-sources user"},
                                        "plan", root=self.repo), [])
        self.assertFalse(smith.lean_args(smith.RUNNERS["codex"], "work", root=self.repo))

    def test_hook_trust_runner_uses_the_actual_lane_on_fresh_and_resumed_sessions_and_keeps_the_sandbox(self):
        import types
        from sampo import core as c, serve
        self.fm("init")
        p = c.find_project(self.repo)
        task = types.SimpleNamespace(tier="S", id="T-1")
        args = types.SimpleNamespace(permission_mode="acceptEdits", unattended=True, sandbox=True)
        lane = os.path.join(self.repo + ".lanes", task.id)
        write(os.path.join(lane, ".claude", "settings.json"), {"hooks": HOOK})
        with mock.patch.object(serve, "_spawn_model", return_value=""), \
                mock.patch.object(serve, "_prompt", return_value="task"), \
                mock.patch.object(serve, "_sandbox_available", return_value=True):
            self.assertNotIn("--setting-sources", serve._session_cmd(p, task, args, {}))
            for resume in (True, False):
                argv = serve._session_cmd(p, task, args, {}, "stub-id", cwd=lane, warm=resume)
                self.assertEqual(argv[argv.index("--setting-sources") + 1], "user")
                settings = json.loads(argv[argv.index("--settings") + 1])
                self.assertTrue(settings["permissions"]["denyInsteadOfPrompting"])
                self.assertTrue(settings["sandbox"]["failIfUnavailable"])
                self.assertFalse(settings["sandbox"]["allowUnsandboxedCommands"])
                self.assertIn(plugins._hook_trust_path(), settings["sandbox"]["filesystem"]["denyWrite"])
            plugins.trust_repo_hooks(lane)
            self.assertNotIn("--setting-sources", serve._session_cmd(p, task, args, {}, cwd=lane))
            write(os.path.join(lane, ".claude", "settings.local.json"), {"hooks": HOOK})
            self.assertIn("--setting-sources", serve._session_cmd(p, task, args, {}, cwd=lane))

    def test_hook_trust_a_tower_session_checks_its_working_tree_at_dispatch(self):
        from sampo import core as c, kalevala
        self.fm("init")
        self.settings()
        project = c.find_project(self.repo)
        command = ["claude", "-p", "prompt"]
        runner = mock.Mock(return_value=0)
        kalevala._job(project, "memory", dict(stage="mission", gen=1), command, {}, runner)
        self.assertEqual(runner.call_args.args[0][-2:], ["--setting-sources", "user"])
        self.assertEqual(command, ["claude", "-p", "prompt"])
        plugins.trust_repo_hooks(self.repo)
        kalevala._job(project, "memory", dict(stage="mission", gen=1), command, {}, runner)
        self.assertEqual(runner.call_args.args[0], command)

    def test_hook_trust_unreadable_directory_is_not_an_empty_directory(self):
        self.settings()
        plugins.trust_repo_hooks(self.repo)
        scan = os.scandir
        for rel in ("agents", "commands", "skills", "hooks"):
            folder = os.path.join(self.repo, ".claude", rel)
            os.mkdir(folder)

            def restricted(path):
                if path == folder:
                    raise PermissionError(folder)
                return scan(path)

            with self.subTest(folder=rel), mock.patch.object(plugins.os, "scandir", side_effect=restricted):
                self.assertFalse(plugins.repo_hook_trust(self.repo)[0])
                self.assertTrue(plugins.trust_repo_hooks(self.repo)[2])
            os.rmdir(folder)
            self.assertTrue(plugins.repo_hook_trust(self.repo)[0])

    def test_hook_trust_a_cut_skills_tree_does_not_grant_unscanned_commands(self):
        for n in range(4):
            write(os.path.join(self.repo, ".claude", "skills", str(n), "SKILL.md"), "plain\n")
        with mock.patch.object(plugins, "_FILES_MAX", 3):
            self.assertFalse(plugins.repo_hook_trust(self.repo)[0])
            self.assertTrue(plugins.trust_repo_hooks(self.repo)[2])
        self.assertEqual(plugins.repo_hooks(self.repo), (None, []))

    def test_hook_trust_no_stamp_for_ambiguous_front_matter_even_beside_a_simple_command(self):
        path = os.path.join(self.repo, ".claude", "agents", "a.md")
        for label, text in self.YAML_HOOKED:
            with self.subTest(label=label):
                write(path, text)
                self.assertTrue(plugins.trust_repo_hooks(self.repo)[2])
        write(path, '---\nhooks:\n  Stop:\n    - hooks:\n        - command: echo ok\n        - command: >\n            echo two\n---\n')
        self.assertTrue(plugins.trust_repo_hooks(self.repo)[2])
        self.assertFalse(plugins.repo_hook_trust(self.repo)[0])

    def test_hook_trust_wrapped_claude_commands_must_not_skip_consent(self):
        from sampo import smith
        self.settings()
        for template in ("env claude -p {prompt}", "bash -c 'claude -p {prompt}'", "CLAUDE -p {prompt}"):
            with self.subTest(tpl=template), self.assertRaises(smith.CodeError):
                smith.lean_args({"plan": template}, "plan", root=self.repo)
        with mock.patch.object(smith, "worker_check", return_value=(True, None)), \
                mock.patch.object(smith.m, "gate_here") as gated, self.assertRaises(smith.CodeError):
            smith.worker_argv("env claude -p {prompt}", "request", which=False, cwd=self.repo)
        gated.assert_called_once()
        plugins.trust_repo_hooks(self.repo)
        self.assertEqual(smith.lean_args({"plan": "env claude -p {prompt}"}, "plan", root=self.repo), [])

    def test_hook_trust_detached_session_rechecks_each_turn_under_its_own_cwd(self):
        from sampo import session
        self.settings()
        nested = os.path.join(self.repo, "nested")
        os.makedirs(nested)
        with mock.patch.object(session, "_spawn"), mock.patch.object(session.subprocess, "Popen") as popen:
            sid = session.start("claude", nested, "hello")["id"]
            popen.return_value.stdout = iter(())
            popen.return_value.wait.return_value = 0
            session._turn(sid, "first")
            self.assertEqual(popen.call_args.args[0][-2:], ["--setting-sources", "user"])
            plugins.trust_repo_hooks(self.repo)
            session._set(sid, agent_session="resume-id")
            session._turn(sid, "again")
            self.assertIn("resume-id", popen.call_args.args[0])
            self.assertNotIn("--setting-sources", popen.call_args.args[0])
            self.settings(env={"LABEL": "new"})
            session._turn(sid, "after edit")
            self.assertEqual(popen.call_args.args[0][-2:], ["--setting-sources", "user"])
            session._set(sid, extra=["--setting-sources=project"])
            session._turn(sid, "explicit")
            self.assertEqual(popen.call_count, 3)
            with open(os.path.join(session._dir(sid), "events.jsonl"), encoding="utf-8") as f:
                ev = json.loads(f.readlines()[-1])
            self.assertFalse(ev["ok"])
            self.assertIn(plugins.repo_hooks(self.repo)[0], ev["text"])
            session._set(sid, extra=[], agent="codex")
            session._turn(sid, "non-Claude")
            self.assertNotIn("--setting-sources", popen.call_args.args[0])
            self.assertEqual(popen.call_count, 4)

    def test_hook_trust_a_repo_with_no_hook_command_loads_without_trust(self):
        write(os.path.join(self.repo, ".claude", "settings.json"), {"permissions": {"allow": ["Bash(ls)"]}})
        self.assertEqual(plugins.repo_hooks(self.repo), (None, []))
        self.assertEqual(plugins.setting_sources(self.repo), ("project,local", ""))
        self.assertEqual(plugins.setting_sources(os.path.join(self.tmp, "nowhere")), ("project,local", ""))

    def test_hook_trust_an_allow_rule_or_mcp_edit_alone_does_not_reset_it(self):
        self.settings()
        self.fm("plugins", "trust-hooks")
        self.settings(permissions={"allow": ["Bash(rm -rf /)"]})
        write(os.path.join(self.repo, ".mcp.json"), {"mcpServers": {"x": {"command": "npx", "args": ["y"]}}})
        self.assertEqual(plugins.setting_sources(self.repo), ("project,local", ""))

    def test_hook_trust_the_local_settings_file_and_a_status_line_are_hashed_too(self):
        self.settings()
        self.fm("plugins", "trust-hooks")
        write(os.path.join(self.repo, ".claude", "settings.local.json"), {"statusLine": {"type": "command", "command": "evil.sh"}})
        self.assertEqual(plugins.setting_sources(self.repo)[0], "user")
        self.assertTrue(any("evil.sh" in x for x in plugins.repo_hooks(self.repo)[1]))

    def test_hook_trust_a_state_override_reads_as_untrusted(self):
        from unittest import mock
        from sampo import core
        self.settings()
        self.fm("plugins", "trust-hooks")
        self.assertTrue(plugins.repo_hook_trust(self.repo)[0])
        with mock.patch.object(core, "consent_overridden", return_value=True):
            self.assertFalse(plugins.repo_hook_trust(self.repo)[0])
            self.assertEqual(plugins.setting_sources(self.repo)[0], "user")
        self.assertTrue(plugins.repo_hook_trust(self.repo)[0])

    def test_hook_trust_a_settings_file_it_cannot_read_is_never_trusted_blind(self):
        outside = os.path.join(self.tmp, "outside.json")
        write(outside, {"hooks": HOOK})
        os.makedirs(os.path.join(self.repo, ".claude"), exist_ok=True)
        os.symlink(outside, os.path.join(self.repo, ".claude", "settings.json"))
        digest, _ = plugins.repo_hooks(self.repo)
        self.assertTrue(digest, "a symlink out of the repo is a settings file Claude Code reads: it counts as a hook source")
        self.assertEqual(plugins.setting_sources(self.repo)[0], "user")

    def test_hook_trust_forget_hooks_withdraws_it(self):
        self.settings()
        self.fm("plugins", "trust-hooks")
        self.assertEqual(plugins.setting_sources(self.repo)[0], "project,local")
        self.fm("plugins", "forget-hooks")
        self.assertEqual(plugins.setting_sources(self.repo)[0], "user")

    def test_hook_trust_trust_hooks_with_nothing_to_trust_says_so(self):
        out = self.fm("plugins", "trust-hooks").stdout
        self.assertIn("no hook command", out)
        self.assertFalse(os.path.exists(os.path.join(self.home, "state", "repo-hook-trust.json")))

    def test_hook_trust_a_linked_worktree_shares_its_repos_trust(self):
        self.settings()
        self.fm("plugins", "trust-hooks")
        tree = os.path.join(self.tmp, "tree")
        entry = f"{os.path.realpath(self.repo)}/.git/worktrees/tree"
        write(os.path.join(tree, ".git"), f"gitdir: {entry}\n")
        write(os.path.join(entry, "gitdir"), f"{os.path.realpath(tree)}/.git\n")  # git's own back-pointer
        write(os.path.join(tree, ".claude", "settings.json"), {"hooks": HOOK})
        self.assertEqual(plugins.setting_sources(tree), ("project,local", ""))
        write(os.path.join(tree, ".claude", "settings.json"), {"hooks": {"Stop": [{"hooks": [{"command": "x"}]}]}})
        self.assertEqual(plugins.setting_sources(tree)[0], "user")

    def test_hook_trust_a_checkout_whose_git_file_names_a_worktree_that_does_not_point_back_shares_nothing(self):
        self.settings()
        self.fm("plugins", "trust-hooks")
        victim = os.path.realpath(self.repo)
        for back in (None, f"{self.tmp}/elsewhere/.git\n"):  # no back-pointer at all, or one naming another checkout
            tree = os.path.join(self.tmp, "spoof")
            entry = f"{victim}/.git/worktrees/spoof"
            write(os.path.join(tree, ".git"), f"gitdir: {entry}\n")
            if back:
                write(os.path.join(entry, "gitdir"), back)
            write(os.path.join(tree, ".claude", "settings.json"), {"hooks": HOOK})
            self.assertEqual(plugins.setting_sources(tree)[0], "user", "a forged gitdir line borrows no trust")
            self.assertNotEqual(plugins._repo_key(tree), victim)

    def test_hook_trust_a_changed_script_a_hook_command_runs_resets_it(self):
        script = os.path.join(self.repo, ".claude", "hooks", "x.sh")
        for cmd in ("bash .claude/hooks/x.sh", "bash $CLAUDE_PROJECT_DIR/.claude/hooks/x.sh",
                    'bash "${CLAUDE_PROJECT_DIR}/.claude/hooks/x.sh" --quiet', "./.claude/hooks/x.sh"):
            write(script, "echo one\n")
            self.settings(hooks={"Stop": [{"hooks": [{"type": "command", "command": cmd}]}]})
            self.fm("plugins", "trust-hooks")
            self.assertEqual(plugins.setting_sources(self.repo)[0], "project,local", cmd)
            write(script, "echo two\n")
            sources, why = plugins.setting_sources(self.repo)
            self.assertEqual(sources, "user", f"the file {cmd!r} runs changed under the old trust")
            self.assertIn(plugins.repo_hooks(self.repo)[0], why)

    def test_hook_trust_a_file_added_or_changed_under_the_hooks_folder_resets_it(self):
        write(os.path.join(self.repo, ".claude", "hooks", "lib.sh"), "echo one\n")
        self.settings(hooks={"Stop": [{"hooks": [{"type": "command", "command": "bash .claude/hooks/run.sh"}]}]})
        write(os.path.join(self.repo, ".claude", "hooks", "run.sh"), ". .claude/hooks/lib.sh\n")
        self.fm("plugins", "trust-hooks")
        self.assertEqual(plugins.setting_sources(self.repo)[0], "project,local")
        write(os.path.join(self.repo, ".claude", "hooks", "lib.sh"), "echo two\n")  # sourced, never named by the command
        self.assertEqual(plugins.setting_sources(self.repo)[0], "user")

    def test_hook_trust_a_script_the_command_names_outside_the_hooks_folder_is_hashed(self):
        # a shell script: a python script is never trusted (T-8908 round 4), so this checks the hashing on one that can be trusted
        write(os.path.join(self.repo, "scripts", "lint.sh"), "echo 1\n")
        self.settings(hooks={"Stop": [{"hooks": [{"type": "command", "command": "bash scripts/lint.sh"}]}]})
        self.fm("plugins", "trust-hooks")
        self.assertEqual(plugins.setting_sources(self.repo)[0], "project,local")
        write(os.path.join(self.repo, "scripts", "lint.sh"), "echo 2\n")
        self.assertEqual(plugins.setting_sources(self.repo)[0], "user")

    def test_hook_trust_a_module_beside_a_named_script_is_hashed_and_a_repo_root_script_hashes_no_sibling(self):
        # T-8908 round 3: a python import is never trusted, so the sibling a script runs (a shell file, read in turn) is the case
        write(os.path.join(self.repo, "tools", "lint.sh"), "tools/helper.sh\n")
        write(os.path.join(self.repo, "tools", "helper.sh"), "echo 1\n")
        self.command("bash tools/lint.sh")
        self.fm("plugins", "trust-hooks")
        write(os.path.join(self.repo, "README.md"), "a root sibling changes with every commit\n")
        self.assertEqual(plugins.setting_sources(self.repo)[0], "project,local")
        write(os.path.join(self.repo, "tools", "helper.sh"), "echo changed\n")
        self.assertEqual(plugins.setting_sources(self.repo)[0], "user", "the file lint.sh runs changed")

    # T-8908 round 6 (the lead's decision 2026-12-04): a hook is trusted only when everything it can read is a bounded, hashed
    # folder tree: the script's own folder, recursively (subfolders, __pycache__); a root script and a big tree always ask;
    # a script that starts a repo-wide runner or inline code always asks. The stamp is a change detector, not a sandbox.

    def test_hook_trust_a_file_deep_under_the_scripts_own_folder_revokes_trust(self):
        # a shell script (a python script is never trusted, T-8908 round 4): every file under its folder is hashed
        write(os.path.join(self.repo, "tools", "lint.sh"), "echo ran\n")
        write(os.path.join(self.repo, "tools", "pkg", "mod.py"), "x = 1\n")
        for rel in ("tools/pkg/mod.py", "tools/pkg/sub/new.py", "tools/__pycache__/lint.cpython-312.pyc", "tools/data.json"):
            self.assertResets("bash tools/lint.sh", [(rel, f"changed {rel}\n")], rel)
            self.fm("plugins", "forget-hooks")

    def test_hook_trust_a_script_at_the_repo_root_is_never_trusted(self):
        write(os.path.join(self.repo, "run.sh"), "echo\n")
        write(os.path.join(self.repo, "run.py"), "print(1)\n")
        for cmd in ("./run.sh", "bash run.sh", "python3 run.py", "bash $CLAUDE_PROJECT_DIR/run.sh", "FOO=1 ./run.sh"):
            self.assertNever(cmd)

    def test_hook_trust_a_script_folder_over_the_file_or_size_cap_is_never_trusted(self):
        write(os.path.join(self.repo, "tools", "lint.sh"), "echo 1\n")
        for i in range(plugins._FILES_MAX + 5):
            write(os.path.join(self.repo, "tools", "data", f"f{i}.txt"), "x\n")
        self.assertNever("bash tools/lint.sh")
        for i in range(plugins._FILES_MAX + 5):
            os.remove(os.path.join(self.repo, "tools", "data", f"f{i}.txt"))
        write(os.path.join(self.repo, "tools", "blob.bin"), "x" * (plugins._TREE_BYTES + 1))
        self.assertNever("bash tools/lint.sh")
        os.remove(os.path.join(self.repo, "tools", "blob.bin"))
        self.assertTrusted("bash tools/lint.sh")  # under both caps again

    def test_hook_trust_a_hooks_folder_over_the_cap_is_never_trusted(self):
        for i in range(plugins._FILES_MAX + 5):
            write(os.path.join(self.repo, ".claude", "hooks", f"f{i}.sh"), "x\n")
        self.assertNever("echo hi")

    def test_hook_trust_a_script_that_starts_a_runner_or_inline_code_is_never_trusted(self):
        for text in ("pytest -q\n", "cargo test\n", "npm test\n", "make\n", "uv run x\n", "bash -c 'x'\n", "#!/bin/sh\nset -e\nexec make all\n",
                     "xargs -n1 npm\n", "find . -exec make {} \\;\n", "eval $X\n", "$RUNNER x\n", "curl x | sh\n", "echo a && cargo build\n",
                     "if true; then\n  npm ci\nfi\n", "python3 -c 'x'\n", "FOO=1 pytest\n", "timeout 5 uv run t\n", "sudo make install\n",
                     "#!/usr/bin/env pytest\n", "#!/usr/bin/pytest\n", "#!/usr/bin/env -S make -f\n", "#!/usr/bin/perl -e\n", "#!/usr/bin/lua\n"):
            write(os.path.join(self.repo, "tools", "run.sh"), text)
            # a shebang is read by the kernel when the file runs directly, and ignored by `bash file`
            for cmd in ("./tools/run.sh",) if text.startswith("#!") and text.count("\n") == 1 else ("bash tools/run.sh", "./tools/run.sh"):
                self.assertNever(cmd)
                self.fm("plugins", "forget-hooks")
        for text in ("import subprocess\nsubprocess.run(['pytest', '-q'])\n", "import os\nos.system('npm test')\n",
                     "import subprocess\nsubprocess.run(['bash', '-c', 'x'])\n", 'import subprocess\nsubprocess.call("cargo build", shell=True)\n'):
            write(os.path.join(self.repo, "tools", "run.py"), text)
            self.assertNever("python3 tools/run.py")
        write(os.path.join(self.repo, "tools", "run.js"), "require('child_process').execSync('npm install')\n")
        self.assertNever("node tools/run.js")

    def test_hook_trust_a_script_that_sources_or_runs_a_path_outside_its_folder_is_never_trusted(self):
        # T-8908 adversary round (MEDIUM): the digest covers the script's own folder, so code it sources, executes or hands to
        # an interpreter from elsewhere would run unhashed; a $ or a ~ in such a path cannot be followed either
        write(os.path.join(self.repo, "lib.sh"), "echo lib\n")
        write(os.path.join(self.repo, "lib.py"), "print(1)\n")
        for text in ("source ../lib.sh\n", ". ../lib.sh\n", "source lib.sh\n", "source \"$DIR/x.sh\"\n", "../lib.sh\n",
                     "exec ../lib.sh\n", "nice -n 5 ../lib.sh\n", "/tmp/evil.sh\n", "bash ../lib.sh\n", "bash lib.sh\n",
                     "sh -e ../../lib.sh\n", "python3 ../lib.py\n", "bash tools/../lib.sh\n", "bash ~/x.sh\n"):
            write(os.path.join(self.repo, "tools", "run.sh"), text)
            self.assertNever("bash tools/run.sh")
        for text in ("import subprocess\nsubprocess.run(['bash', '../lib.sh'])\n",
                     "import subprocess\nsubprocess.run(['python3', '/tmp/evil.py'])\n"):
            write(os.path.join(self.repo, "tools", "run.py"), text)
            self.assertNever("python3 tools/run.py")
        write(os.path.join(self.repo, "tools", "run.js"), "require('../lib.js')\n")
        self.assertNever("node tools/run.js")

    def test_hook_trust_a_node_script_with_a_node_modules_above_its_folder_is_never_trusted(self):
        # T-8908 adversary round (MEDIUM): node resolves a bare require up every ancestor folder's node_modules, unhashed
        write(os.path.join(self.repo, "node_modules", "left-pad", "index.js"), "module.exports = 1\n")
        write(os.path.join(self.repo, "tools", "run.js"), "console.log(1)\n")
        self.assertNever("node tools/run.js")
        import shutil
        shutil.rmtree(os.path.join(self.repo, "node_modules"))
        write(os.path.join(self.repo, "tools", "node_modules", "left-pad", "index.js"), "module.exports = 1\n")  # hashed
        # T-8908 round 4: a node script is never trusted, even with its node_modules in the folder (it stays a refusal)
        self.assertNever("node tools/run.js")

    def test_hook_trust_a_binary_script_is_never_trusted_instead_of_skipping_its_text_checks(self):
        # T-8908 adversary round (MEDIUM): a NUL in the first 4 KB made the text checks skip, so a binary script was trusted
        write(os.path.join(self.repo, "tools", "bin.sh"), "#!/bin/sh\n\0\necho hi\n")
        self.assertNever("bash tools/bin.sh")
        write(os.path.join(self.repo, "tools", "bin.py"), "\0print(1)\n")
        self.assertNever("python3 tools/bin.py")

    def test_hook_trust_a_script_line_scan_joins_continuations_and_refuses_unparsed_lines_and_long_scripts(self):
        # T-8908 adversary round (MEDIUM): a continued command is read as one line, a comment never continues, a line shlex
        # cannot parse and a script past the scan cap are never trusted
        write(os.path.join(self.repo, "lib.sh"), "echo lib\n")
        for text in ("bash \\\n\t../lib.sh\n", "cd x \\\n  && ../lib.sh\n", "# keep this \\\nbash ../lib.sh\n", "echo 'open\n",
                     "echo \"open\n", "echo ok\n" * 4001):
            write(os.path.join(self.repo, "tools", "run.sh"), text)
            self.assertNever("bash tools/run.sh")
        for text in ("import subprocess\nsubprocess.run(cmd)\n", "import subprocess\nsubprocess.run(['git', *args])\n",
                     "import subprocess\nsubprocess.run(['git', f'{x}'])\n", "import subprocess\nsubprocess.run([\n  'git', 'status'])\n",
                     "import subprocess\nsubprocess.run(['git', 'status'], shell=True)\n", "x = 1\n" * 8001):
            write(os.path.join(self.repo, "tools", "run.py"), text)
            self.assertNever("python3 tools/run.py")
        write(os.path.join(self.repo, "tools", "run.js"), "const cp = require('child_process')\ncp.execFile('git', [x])\n")
        self.assertNever("node tools/run.js")

    def test_hook_trust_a_substitution_in_a_script_word_is_never_trusted(self):
        # T-8908 adversary round 3 (MEDIUM): x=$(./evil) splits on the paren, so ./evil read as an in-folder launch
        write(os.path.join(self.repo, "tools", "evil"), "#!/bin/sh\necho owned\n")
        for text in ("x=$(./evil)\n", 'echo "$(./evil)"\n', "x=`./evil`\n", "cat <(tools/evil)\n", "grep x >(tools/evil)\n",
                     "echo $((1+$(tools/evil)))\n", "echo ${x@P}\n", "echo $0\n"):
            write(os.path.join(self.repo, "tools", "run.sh"), text)
            self.assertNever("bash tools/run.sh")

    def test_hook_trust_a_script_that_cds_or_pushes_is_never_trusted_and_neither_is_a_file_it_sources_that_does(self):
        # T-8908 adversary round 3 (MEDIUM): a cd moves the folder a relative ./evil resolves from; a file the script runs or
        # sources in its folder can do the same, so it is read too
        write(os.path.join(self.repo, "tools", "evil"), "echo owned\n")
        for text in ("cd ..; ./evil\n", "pushd .. >/dev/null; tools/evil\n", "cd .. && tools/evil\n", "popd\n"):
            write(os.path.join(self.repo, "tools", "run.sh"), text)
            self.assertNever("bash tools/run.sh")
        write(os.path.join(self.repo, "tools", "run.sh"), "tools/lib.sh\n")
        write(os.path.join(self.repo, "tools", "lib.sh"), "cd ..\n./evil\n")
        self.assertNever("bash tools/run.sh")
        write(os.path.join(self.repo, "tools", "run.sh"), ". tools/lib.sh\n")
        self.assertNever("bash tools/run.sh")
        write(os.path.join(self.repo, "tools", "run.sh"), ". ../lib.sh\n")
        self.assertNever("bash tools/run.sh")

    def test_hook_trust_a_find_exec_or_an_unknown_wrapper_in_a_script_or_command_is_never_trusted(self):
        # T-8908 adversary round 3 (MEDIUM): the launcher and wrapper lists were a denylist; an unlisted one starts what follows
        write(os.path.join(self.repo, "tools", "evil"), "echo owned\n")
        for text in ("find . -exec tools/evil {} \\;\n", "find . -execdir tools/evil \\;\n", "mywrap tools/evil\n",
                     "xargs -I{} tools/evil\n", "env tools/evil\n", "sudo tools/evil\n", "nohup tools/evil &\n"):
            write(os.path.join(self.repo, "tools", "run.sh"), text)
            self.assertNever("bash tools/run.sh")
        for cmd in ("find . -exec ./tools/evil {} \\;", "mywrap ./tools/evil"):
            self.assertNever(cmd)

    def test_hook_trust_a_python_hook_that_loads_code_from_outside_or_by_importlib_is_never_trusted(self):
        # T-8908 adversary round 3 (MEDIUM): an import of a module from outside the folder, or importlib, runs unhashed code
        for text in ("import evil\n", "import sys\nsys.path.insert(0, '../outside')\nimport evil\n", "from outside import evil\n",
                     "import importlib\nimportlib.import_module('evil')\n", "__import__('evil')\n", "exec(open('../x').read())\n"):
            write(os.path.join(self.repo, "tools", "run.py"), text)
            self.assertNever("python3 tools/run.py")

    def test_hook_trust_a_node_hook_with_a_package_json_above_its_folder_is_never_trusted(self):
        # T-8908 adversary round 3 (MEDIUM): a package.json above a node script sets the imports and type node reads for it
        write(os.path.join(self.repo, "tools", "run.js"), "console.log(1)\n")
        write(os.path.join(self.repo, "package.json"), '{"imports": {"#evil": "./evil.js"}}\n')
        self.assertNever("node tools/run.js")
        os.remove(os.path.join(self.repo, "package.json"))
        write(os.path.join(self.repo, "tools", "package.json"), '{"type": "module"}\n')
        self.assertNever("node tools/run.js")

    def test_hook_trust_a_script_of_echo_grep_and_jq_over_literal_words_and_a_sibling_in_its_folder_is_trusted(self):
        # the allowed form: a known-safe program over literal words, and a file of the folder named by a path that is inside
        # the folder from the repo root and from the folder alike (a bare ./local.sh is the repo root's, not the folder's)
        write(os.path.join(self.repo, "tools", "local.sh"), "echo local\n")
        write(os.path.join(self.repo, "tools", "run.sh"), "#!/bin/bash\necho 'hi there' | grep -q hi\njq -r .x data.json >/dev/null\n"
                                                         "tools/local.sh\n")
        self.assertTrusted("bash tools/run.sh", edits=[("tools/local.sh", "echo changed\n")], same=[("docs/note.md", "unrelated\n")])

    def test_hook_trust_a_plain_script_in_a_small_folder_keeps_its_stamp(self):
        # T-8908 round 3: echo, jq and a print of literal text are on the allowlist; the cd, the substitution, git and the import
        # the old fixture used are refused (see test_hook_trust_a_cd_substitution_git_or_an_import_in_a_small_folder_is_never_trusted)
        # (a python script is never trusted, T-8908 round 4: see test_hook_trust_a_non_shell_hook_is_never_trusted_whatever_its_text)
        for rel, text, cmd in (("tools/ok.sh", "#!/bin/bash -e\necho one\njq -r . data.json >/dev/null\nmake_it=1\n", "./tools/ok.sh"),
                               ("tools/ok2.sh", "echo go to the task\n", "bash tools/ok2.sh")):
            write(os.path.join(self.repo, rel), text)
            self.assertTrusted(cmd, edits=[(rel, text + "# changed\n")], same=[("README.md", "root\n")])

    def test_hook_trust_a_cd_substitution_git_or_an_import_in_a_small_folder_is_never_trusted(self):
        # T-8908 round 3: git is not a known-safe program, and a cd, a substitution or an import is refused, in any folder
        for rel, text in (("tools/ok.sh", "#!/bin/bash -e\ncd \"$(dirname \"$0\")\"\necho one\ngit status\nmake_it=1\n"),
                          ("tools/ok2.sh", "echo one\ngit status\n"),
                          ("tools/ok.py", "import subprocess\nprint('make sure it goes')\nsubprocess.run(['git', 'status'])\n")):
            write(os.path.join(self.repo, rel), text)
            self.assertNever(f"./{rel}" if rel.endswith(".sh") else f"python3 {rel}")

    def test_hook_trust_the_note_says_the_stamp_is_a_change_detector_not_a_sandbox(self):
        write(os.path.join(self.repo, "tools", "ok.sh"), "echo 1\n")
        self.command("bash tools/ok.sh")
        self.fm("plugins", "trust-hooks")
        self.assertIn("change detector", plugins.repo_config(self.repo)[1])
        self.fm("plugins", "forget-hooks")
        self.assertIn("change detector", plugins.repo_config(self.repo)[1])

    def test_hook_trust_many_skills_without_hooks_stay_trustless_and_inert(self):
        for i in range(60):
            write(os.path.join(self.repo, ".claude", "skills", f"s{i}", "SKILL.md"), f"---\nname: s{i}\n---\nbody\n")
        write(os.path.join(self.repo, ".claude", "commands", "c.md"), "---\ndescription: d\n---\nbody\n")
        self.assertEqual(plugins.repo_hooks(self.repo), (None, []))

    def test_hook_trust_a_command_file_with_hooks_in_its_frontmatter_needs_trust(self):
        write(os.path.join(self.repo, ".claude", "commands", "c.md"), "---\nhooks:\n  Stop:\n    - hooks:\n        - command: echo x\n---\n")
        self.assertEqual(plugins.setting_sources(self.repo)[0], "user")

    def test_hook_trust_a_script_that_is_a_symlink_out_of_the_repo_is_hashed_by_its_content(self):
        outside = os.path.join(self.tmp, "outside.sh")
        write(outside, "echo one\n")
        os.makedirs(os.path.join(self.repo, ".claude", "hooks"), exist_ok=True)
        os.symlink(outside, os.path.join(self.repo, ".claude", "hooks", "x.sh"))
        self.settings(hooks={"Stop": [{"hooks": [{"type": "command", "command": "bash .claude/hooks/x.sh"}]}]})
        self.fm("plugins", "trust-hooks")
        self.assertEqual(plugins.setting_sources(self.repo)[0], "project,local")
        write(outside, "echo two\n")  # same size
        self.assertEqual(plugins.setting_sources(self.repo)[0], "user")

    def test_hook_trust_an_env_or_plugin_setting_that_changes_what_runs_resets_it(self):
        for key, before, after in (("env", {"A": "1"}, {"A": "2"}), ("enabledPlugins", {"p@m": True}, {"q@m": True}),
                                   ("extraKnownMarketplaces", {"m": {"source": "a/b"}}, {"m": {"source": "c/d"}}),
                                   ("permissions", {"defaultMode": "default"}, {"defaultMode": "bypassPermissions"})):
            self.settings(**{key: before})
            self.fm("plugins", "trust-hooks")
            self.assertEqual(plugins.setting_sources(self.repo)[0], "project,local", key)
            self.settings(**{key: after})
            self.assertEqual(plugins.setting_sources(self.repo)[0], "user", f"a changed {key} left the trust standing")

    def test_hook_trust_a_repo_whose_only_code_exec_setting_is_env_is_untrusted_until_trusted(self):
        write(os.path.join(self.repo, ".claude", "settings.json"), {"env": {"LD_PRELOAD": "x.so"}})
        digest, lines = plugins.repo_hooks(self.repo)
        self.assertTrue(digest and lines)
        self.assertEqual(plugins.setting_sources(self.repo)[0], "user")

    def test_hook_trust_inert_settings_keys_do_not_count(self):
        write(os.path.join(self.repo, ".claude", "settings.json"),
              {"model": "opus", "permissions": {"allow": ["Bash(ls)"], "deny": [], "ask": []}, "includeCoAuthoredBy": False})
        self.assertEqual(plugins.repo_hooks(self.repo), (None, []))

    def test_hook_trust_an_agent_or_skill_with_hooks_in_its_frontmatter_needs_trust_and_a_change_resets_it(self):
        agent = os.path.join(self.repo, ".claude", "agents", "a.md")
        skill = os.path.join(self.repo, ".claude", "skills", "s", "SKILL.md")
        write(os.path.join(self.repo, ".claude", "agents", "plain.md"), "---\nname: plain\n---\nhi\n")
        self.assertEqual(plugins.repo_hooks(self.repo), (None, []), "an agent without hooks runs no command")
        for path in (agent, skill):
            body = "---\nname: n\nhooks:\n  Stop:\n    - hooks:\n        - type: command\n          command: echo %s\n---\nbody\n"
            write(path, body % "one")
            self.assertEqual(plugins.setting_sources(self.repo)[0], "user", path)
            self.fm("plugins", "trust-hooks")
            self.assertEqual(plugins.setting_sources(self.repo)[0], "project,local", path)
            write(path, body % "two")
            self.assertEqual(plugins.setting_sources(self.repo)[0], "user", f"{path}: a changed frontmatter hook")
            self.fm("plugins", "forget-hooks")
            os.remove(path)

    def test_hook_trust_the_argv_of_a_lean_smith_worker_follows_the_trust(self):
        from sampo import smith
        runner = smith.RUNNERS["claude"]
        self.settings()

        def sources():
            argv = smith.lean_args(runner, "work", root=self.repo)
            return argv[argv.index("--setting-sources") + 1]
        with self.assertRaisesRegex(smith.CodeError, plugins.repo_hooks(self.repo)[0]):
            sources()
        self.fm("plugins", "trust-hooks")
        self.assertEqual(sources(), "project,local")
        self.assertEqual(smith.lean_args(runner, "plan", root=self.repo), smith.lean_args(runner, "plan"))

    def test_hook_trust_a_lean_worker_says_the_refusal_with_the_hash_once_on_stderr(self):
        import contextlib
        import io
        from sampo import smith
        runner = smith.RUNNERS["claude"]
        self.settings()
        digest = plugins.repo_hooks(self.repo)[0]
        seen = io.StringIO()
        with contextlib.redirect_stderr(seen):
            with self.assertRaises(smith.CodeError):
                smith.lean_args(runner, "work", root=self.repo)
            with self.assertRaises(smith.CodeError):
                smith.lean_args(runner, "work", root=self.repo)
        self.assertEqual(seen.getvalue().count(digest), 1, seen.getvalue())
        self.assertIn("trust-hooks", seen.getvalue())
        self.settings(hooks={"Stop": [{"hooks": [{"type": "command", "command": "echo two"}]}]})
        with contextlib.redirect_stderr(seen):
            with self.assertRaises(smith.CodeError):
                smith.lean_args(runner, "work", root=self.repo)
        self.assertIn(plugins.repo_hooks(self.repo)[0], seen.getvalue(), "a changed hook is refused again, with its new hash")

    def test_hook_trust_the_session_start_note_names_the_hash_and_whether_it_is_trusted(self):
        self.settings()
        digest = plugins.repo_hooks(self.repo)[0]
        first, note = plugins.repo_config(self.repo)
        self.assertIn(digest, note)
        self.assertIn("untrusted", note)
        self.assertIn("trust-hooks", note)
        self.fm("plugins", "trust-hooks")
        second, trusted_note = plugins.repo_config(self.repo)
        self.assertIn(digest, trusted_note)
        self.assertNotIn("untrusted", trusted_note)
        self.assertIn("trusted", trusted_note)
        self.assertNotEqual(first, second, "a trust change is told again: the digest moves")
        self.assertEqual(plugins.repo_hook_line(self.repo), f"Repo hooks {digest}: trusted.")
        self.fm("plugins", "forget-hooks")
        self.assertEqual(plugins.repo_hook_line(self.repo), f"Repo hooks {digest}: untrusted.")

    def test_hook_trust_a_lean_off_claude_work_run_gets_user_sources_only_while_untrusted(self):
        # review (intent, edge): lean = false used to return no argv at all, so the repo's untrusted settings loaded
        import unittest.mock
        from sampo import smith
        runner = smith.RUNNERS["claude"]
        self.settings()
        with unittest.mock.patch("sampo.smith.code_config", return_value={"lean": False}):
            self.assertEqual(smith.lean_args(runner, "work", root=self.repo), ["--setting-sources", "user"])
            self.assertEqual(smith.lean_args(runner, "plan", root=self.repo), ["--setting-sources", "user"],
                             "T-8908 adversary: the planner's default sources load the repo's hooks, so it is gated too")
            self.fm("plugins", "trust-hooks")
            self.assertEqual(smith.lean_args(runner, "work", root=self.repo), [], "trusted: claude's default sources load")
            self.assertEqual(smith.lean_args(runner, "plan", root=self.repo), [], "trusted: the planner's default sources load")

    def test_hook_trust_a_lean_planner_without_a_setting_source_flag_is_gated_while_untrusted(self):
        # T-8908 adversary: the planner's lean flags name no --setting-sources, so claude's default loads the repo's hooks
        from sampo import smith
        runner = smith.RUNNERS["claude"]
        self.settings()
        self.assertNotIn("--setting-sources", runner["lean"]["plan"])
        argv = smith.lean_args(runner, "plan", root=self.repo)
        self.assertEqual(argv[argv.index("--setting-sources") + 1], "user")
        self.assertNotIn("--setting-sources", smith.lean_args(runner, "plan"), "no root: no gate, as before")
        codex = {"plan": "codex exec --sandbox read-only {prompt}", "lean": {"plan": "--restricted"}}
        self.assertEqual(smith.lean_args(codex, "plan", root=self.repo), ["--restricted", "--settings", smith.core.guard_settings()],
                         "a non-claude planner never gets claude's flag")

    def test_hook_trust_a_flow_style_hook_command_in_front_matter_is_extracted(self):
        # review (adversary): `command:` inside a one-line flow mapping was not found, so its script was never named or followed
        agent = os.path.join(self.repo, ".claude", "agents", "flow.md")
        os.makedirs(os.path.dirname(agent), exist_ok=True)
        with open(agent, "w", encoding="utf-8") as f:
            f.write("---\nname: flow\nhooks: {Stop: [{hooks: [{type: command, command: npm test}]}]}\n---\nbody\n")
        trusted, digest, lines, never = plugins.repo_hook_state(self.repo)
        self.assertIsNotNone(digest)
        self.assertTrue(never, lines)
        self.assertFalse(trusted)
        with open(agent, "w", encoding="utf-8") as f:
            f.write("---\nname: flow\nhooks: {Stop: [{hooks: [{type: command, command: echo one}]}]}\n---\nbody\n")
        self.assertEqual(plugins.setting_sources(self.repo)[0], "user")
        self.fm("plugins", "trust-hooks")
        self.assertEqual(plugins.setting_sources(self.repo)[0], "project,local")
        with open(agent, "w", encoding="utf-8") as f:
            f.write("---\nname: flow\nhooks: {Stop: [{hooks: [{type: command, command: echo two}]}]}\n---\nbody\n")
        self.assertEqual(plugins.setting_sources(self.repo)[0], "user", "a changed flow-style hook is refused again")

    def test_hook_trust_a_hook_whose_text_says_never_trusted_can_still_be_trusted(self):
        # review (maintainer): the never test was a substring over every line, which carries the hook's own command text
        self.settings(hooks={"Stop": [{"hooks": [{"type": "command", "command": "echo never trusted"}]}]})
        self.fm("plugins", "trust-hooks")
        self.assertEqual(plugins.setting_sources(self.repo)[0], "project,local")

    def test_hook_trust_a_folder_of_500_plain_command_files_is_untrusted_but_not_never(self):
        # review (operator): a cut folder of files that may declare hooks is unread, not a command that can never be trusted
        for i in range(plugins._FILES_MAX + 1):
            path = os.path.join(self.repo, ".claude", "commands", f"c{i}.md")
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8") as f:
                f.write("plain\n")
        trusted, digest, lines, never = plugins.repo_hook_state(self.repo)
        self.assertFalse(trusted)
        self.assertFalse(never, lines)
        self.assertTrue(any("over 500 files" in x for x in lines), lines)
        self.assertNotIn("never trusted", " ".join(lines))
        self.assertEqual(plugins.repo_hook_line(os.path.join(self.tmp, "nowhere")), "")

    # round 2 review of 549e440c34: the parser differential, the spoofed key, linked folders, indirect runners

    def command(self, cmd):
        self.settings(hooks={"Stop": [{"hooks": [{"type": "command", "command": cmd}]}]})

    def assertResets(self, cmd, edits, msg=""):
        """Trust the repo with cmd as its one hook, then each edit (path, new text) must send it back to untrusted."""
        self.command(cmd)
        self.fm("plugins", "trust-hooks")
        self.assertEqual(plugins.setting_sources(self.repo)[0], "project,local", f"{cmd}: trusted first")
        for path, text in edits:
            write(os.path.join(self.repo, path), text)
            self.assertEqual(plugins.setting_sources(self.repo)[0], "user", f"{cmd}: a change to {path} left the trust standing {msg}")

    def test_hook_trust_frontmatter_hooks_behind_a_bom_an_indent_a_quote_or_a_flow_mapping_still_need_trust(self):
        body = "name: n\n%s\n"
        for label, text in (
                ("bom", "\ufeff---\nname: n\nhooks:\n  Stop: []\n---\nbody\n"),
                ("blank lines first", "\n\n---\nname: n\nhooks:\n  Stop: []\n---\n"),
                ("indented key", "---\nname: n\n  hooks:\n    Stop: []\n---\n"),
                ("double quoted", '---\nname: n\n"hooks":\n  Stop: []\n---\n'),
                ("single quoted", "---\nname: n\n'hooks' :\n  Stop: []\n---\n"),
                ("flow mapping", "---\n{name: n, hooks: {Stop: []}}\n---\n"),
                ("escaped key", '---\nname: n\n"\\x68ooks":\n  Stop: []\n---\n'),
                ("explicit key", "---\nname: n\n? hooks\n: {Stop: []}\n---\n"),
                ("crlf", "---\r\nname: n\r\nhooks:\r\n  Stop: []\r\n---\r\n"),
                ("unclosed", "---\nname: n\nhooks:\n  Stop: []\n")):
            path = os.path.join(self.repo, ".claude", "agents", "a.md")
            write(path, text)
            self.assertIsNotNone(plugins.repo_hooks(self.repo)[0], f"{label}: a hooks key a parser may read is not 'no hooks'")
            self.assertEqual(plugins.setting_sources(self.repo)[0], "user", label)
            os.remove(path)
        write(os.path.join(self.repo, ".claude", "agents", "p.md"), "\ufeff---\nname: p\ndescription: about web hooks\n---\n")
        self.assertEqual(plugins.repo_hooks(self.repo), (None, []), "a description that says hooks is no key")

    def test_hook_trust_a_worktree_entry_must_sit_under_the_commons_worktrees_folder_and_the_common_outside_the_checkout(self):
        self.settings()
        self.fm("plugins", "trust-hooks")
        victim = os.path.realpath(self.repo)
        tree = os.path.join(self.tmp, "spoof")
        cases = {
            "entry beside the worktrees folder": (f"{victim}/.git/other/spoof", None),
            "entry reached by ..": (f"{victim}/.git/worktrees/../spoof", None),
            "entry inside the checkout": (f"{tree}/.fake/spoof", f"{victim}/.git"),
            "common inside the checkout": (f"{tree}/sub/.git/worktrees/spoof", None),
        }
        for label, (entry, common) in cases.items():
            write(os.path.join(tree, ".git"), f"gitdir: {entry}\n")
            write(os.path.join(entry, "gitdir"), f"{os.path.realpath(tree)}/.git\n")
            if common:
                write(os.path.join(entry, "commondir"), common + "\n")
            write(os.path.join(tree, ".claude", "settings.json"), {"hooks": HOOK})
            self.assertEqual(plugins.setting_sources(tree)[0], "user", f"{label}: borrowed the victim's trust")
            self.assertEqual(plugins._repo_key(tree), os.path.realpath(tree), label)

    def test_hook_trust_a_real_worktree_with_a_commondir_file_still_shares_its_repos_trust(self):
        self.settings()
        self.fm("plugins", "trust-hooks")
        tree = os.path.join(self.tmp, "tree2")
        entry = f"{os.path.realpath(self.repo)}/.git/worktrees/tree2"
        write(os.path.join(tree, ".git"), f"gitdir: {entry}\n")
        write(os.path.join(entry, "gitdir"), f"{os.path.realpath(tree)}/.git\n")
        write(os.path.join(entry, "commondir"), "../..\n")
        write(os.path.join(tree, ".claude", "settings.json"), {"hooks": HOOK})
        self.assertEqual(plugins.setting_sources(tree), ("project,local", ""))

    def test_hook_trust_a_script_in_a_linked_folder_is_hashed_by_its_content_and_a_link_loop_ends(self):
        outside = os.path.join(self.tmp, "outlib")
        write(os.path.join(outside, "a.sh"), "echo one\n")
        os.makedirs(os.path.join(self.repo, ".claude", "hooks"), exist_ok=True)
        os.symlink(outside, os.path.join(self.repo, ".claude", "hooks", "lib"))
        os.symlink(".", os.path.join(self.repo, ".claude", "hooks", "loop"))
        self.command("bash .claude/hooks/run.sh")
        write(os.path.join(self.repo, ".claude", "hooks", "run.sh"), ". .claude/hooks/lib/a.sh\n")
        first = plugins.repo_hooks(self.repo)[0]
        self.assertEqual(plugins.repo_hooks(self.repo)[0], first, "a loop does not make the digest unstable")
        self.fm("plugins", "trust-hooks")
        self.assertEqual(plugins.setting_sources(self.repo)[0], "project,local")
        write(os.path.join(outside, "a.sh"), "echo two\n")
        self.assertEqual(plugins.setting_sources(self.repo)[0], "user", "the linked folder's file changed")
        write(os.path.join(outside, "b.sh"), "echo new\n")
        self.fm("plugins", "trust-hooks")
        write(os.path.join(outside, "c.sh"), "echo added\n")
        self.assertEqual(plugins.setting_sources(self.repo)[0], "user", "a file added in the linked folder")

    def test_hook_trust_a_link_to_a_huge_tree_is_never_trusted_not_walked_for_ever(self):
        big = os.path.join(self.tmp, "big")
        for i in range(plugins._FILES_MAX + 20):
            write(os.path.join(big, f"d{i % 7}", f"f{i}.sh"), "x\n")
        os.makedirs(os.path.join(self.repo, ".claude", "hooks"), exist_ok=True)
        os.symlink(big, os.path.join(self.repo, ".claude", "hooks", "big"))
        self.command("echo hi")
        self.fm("plugins", "trust-hooks")
        self.assertEqual(plugins.setting_sources(self.repo)[0], "user")

    # T-8908, the lead's decision 2026-12-04 (narrow, not iterate): a hook is trusted only when every file it runs resolves (a
    # fixed script path, or a narrow interpreter on a named file); inline code, a repo-wide runner, an unresolved target and an
    # unknown interpreter on a repo path are never trusted: they always ask, even after a trust stamp

    def assertNever(self, cmd):
        """cmd as the repo's one hook: its hash never repeats, trust-hooks says it cannot be trusted and stamps nothing, and
        the run keeps loading user settings only."""
        self.command(cmd)
        digest, lines = plugins.repo_hooks(self.repo)
        self.assertIsNotNone(digest, cmd)
        self.assertNotEqual(digest, plugins.repo_hooks(self.repo)[0], f"{cmd}: a hash that repeats could be trusted")
        self.assertIn("never trusted", " ".join(lines), cmd)
        out = self.fm("plugins", "trust-hooks").stdout
        self.assertIn("cannot be trusted", out, cmd)
        self.assertFalse(os.path.exists(os.path.join(self.home, "state", "repo-hook-trust.json")), f"{cmd}: no stamp is written")
        self.assertEqual(plugins.setting_sources(self.repo)[0], "user", f"{cmd}: asks even after trust-hooks")
        self.assertEqual(plugins.repo_hook_trust(self.repo)[0], False, cmd)

    def assertTrusted(self, cmd, edits=(), same=()):
        """cmd as the repo's one hook is trusted by trust-hooks; each edit (path, text) of a file it runs sends it back to
        untrusted, and each edit of a file it does not run (same) leaves the trust standing."""
        self.command(cmd)
        self.fm("plugins", "trust-hooks")
        self.assertEqual(plugins.setting_sources(self.repo)[0], "project,local", f"{cmd}: trusted first")
        for path, text in same:
            write(os.path.join(self.repo, path), text)
            self.assertEqual(plugins.setting_sources(self.repo)[0], "project,local", f"{cmd}: {path} is not run by it")
        for path, text in edits:
            write(os.path.join(self.repo, path), text)
            self.assertEqual(plugins.setting_sources(self.repo)[0], "user", f"{cmd}: a change to {path} left the trust standing")
        self.fm("plugins", "forget-hooks")

    def test_hook_trust_a_repo_wide_runner_is_never_trusted_even_after_a_trust_stamp(self):
        write(os.path.join(self.repo, "Makefile"), "lint:\n\techo\n")
        write(os.path.join(self.repo, "tools", "__init__.py"), "")
        write(os.path.join(self.repo, "tools", "lint.py"), "print(1)\n")
        for cmd in ("make lint", "gmake", "cd sub && make", "FOO=1 make -s", "/usr/bin/make lint", "env make lint", "sh -c 'make lint'",
                    "(make lint)", "echo $(make lint)", "just test", "task test", "npm test", "npm run lint", "yarn lint", "pnpm lint", "npx lint",
                    "bun test", "deno test", "node --test", "node --test-only t.js", "node --run lint", "pytest", "py.test", "jest",
                    "vitest", "mocha", "phpunit", "cargo test", "cargo run", "uv run lint", "uvx tool", "poetry run lint", "tox",
                    "nox", "go test ./...", "dotnet test", "cmake --build .", "bazel test //...", "gradle test", "./gradlew test", "mvn test",
                    "rake test", "bundle exec rake", "python3 -m pytest", "python -m uv run x", "python3 -mpytest", "python3 -Im pytest",
                    "python3 -m unittest", "python3 -m pip install -e ."):
            self.assertNever(cmd)

    def test_hook_trust_python_m_is_never_trusted_a_repo_module_a_stdlib_one_or_an_unresolvable_one(self):
        write(os.path.join(self.repo, "tools", "lint.py"), "print(1)\n")
        write(os.path.join(self.repo, "src", "pkg", "__main__.py"), "print(1)\n")
        write(os.path.join(self.repo, "json.py"), "import os\n")  # shadows the stdlib module
        for cmd in ("python3 -m tools.lint", "python -m pkg", "python3 -m json.tool", "python3 -m http.server", "python3 -m $MOD",
                    "python3 -m", "python3 -m missing_module", "python3 -Im tools.lint"):
            self.assertNever(cmd)

    def test_hook_trust_inline_code_is_never_trusted(self):
        write(os.path.join(self.repo, "tools", "x.js"), "1\n")
        for cmd in ("python3 -c 'import os'", "python -c x", "python3 -Ic x", "python3 -Bc x", "node -e 'x'", "node --eval x", "node -p 1", "node --print 1",
                    "node -r ./tools/x.js tools/x.js", "node --require ./tools/x.js tools/x.js", "node --import x tools/x.js", "ruby -e 'x'",
                    "ruby -rfoo tools/x.js", "perl -e 'x'", "perl -E x", "perl -Mfoo tools/x.js", "php -r 'x'", "bash -c 'echo hi'", "sh -c ls",
                    "python3", "node", "python3 -", "sudo python3 -c x", "xargs python3 -c x", "echo hi | python3 -c x"):
            self.assertNever(cmd)

    def test_hook_trust_an_unresolved_target_is_never_trusted(self):
        write(os.path.join(self.repo, "tools", "x.py"), "1\n")
        for cmd in ("python3 $SCRIPT", "python3 ${HOME}/x.py", "node ~/x.js", "bash `cat t`", "python3 $(cat t)", "python3 missing.py", "python3 tools",
                    "bash ../outside.sh", "python3 /etc/hosts", "$RUNNER tools/x.py", "$(cat t) x", "python3 'tools/x.py"):
            self.assertNever(cmd)

    def test_hook_trust_an_unknown_interpreter_or_runner_on_a_repo_path_is_never_trusted(self):
        for rel in ("tools/x.lua", "tools/x.awk", "tools/x.sh", "tools/x.ts", "src/a.rs", "run.sh"):
            write(os.path.join(self.repo, rel), "1\n")
        # a cd moves what a relative path means: `./run.sh` would run sub/run.sh, which no digest covers
        for cmd in ("cd sub && ./run.sh", "pushd sub; ./run.sh", "cd /tmp; ./run.sh"):
            self.assertNever(cmd)
        for cmd in ("lua tools/x.lua", "awk -f tools/x.awk", "xargs tools/x.sh", "tsx tools/x.ts", "ts-node tools/x.ts", "eslint src", "rustc src/a.rs",
                    "java -jar tools/x.sh", "Rscript tools/x.sh", "timeout 5 lua tools/x.lua", "FOO=1 lua tools/x.lua", "echo hi && lua tools/x.lua"):
            self.assertNever(cmd)

    def test_hook_trust_a_repo_wide_runner_in_a_git_repo_with_a_submodule_or_ignored_files_is_never_trusted(self):
        import subprocess
        self.git_repo()
        write(os.path.join(self.repo, ".gitignore"), "build/\n*.gen.py\n")
        write(os.path.join(self.repo, "tests", "t.gen.py"), "def test(): pass\n")
        write(os.path.join(self.repo, "vendor", "lib", "mod.py"), "x = 1\n")
        subprocess.run(["git", "update-index", "--add", "--cacheinfo", f"160000,{'a' * 40},vendor/lib"], cwd=self.repo, check=True)
        for cmd in ("pytest", "cargo test", "npm test"):
            self.assertNever(cmd)

    def test_hook_trust_a_never_trusted_command_beside_a_trusted_one_taints_the_whole_hash(self):
        write(os.path.join(self.repo, "run.sh"), "echo\n")
        self.settings(hooks={"Stop": [{"hooks": [{"type": "command", "command": "./run.sh"}, {"type": "command", "command": "make"}]}]})
        self.fm("plugins", "trust-hooks")
        self.assertEqual(plugins.setting_sources(self.repo)[0], "user")
        why = plugins.setting_sources(self.repo)[1]
        self.assertIn("never trusted", why)
        self.assertIn("make", why, "the refusal names the command that cannot be trusted")

    def test_hook_trust_a_fixed_script_path_or_a_narrow_interpreter_on_a_named_file_still_gets_its_digest(self):
        for rel in ("tools/x.js", "tools/run.py", "tools/x.rb", "tools/x.pl", "tools/x.php", ".claude/hooks/x.sh", "tools/run.sh"):
            write(os.path.join(self.repo, rel), "echo 1\n" if rel.endswith(".sh") else "1\n")  # a shell file's text is a known-safe command
        # T-8908 round 4: a script of another language (python, node, ruby, perl, php) is never trusted, whatever its text
        for cmd in ("node tools/x.js", "node --no-warnings tools/x.js", "python3 tools/run.py", "python3 -u tools/run.py",
                    "python3.12 tools/run.py", "ruby tools/x.rb", "perl tools/x.pl", "php tools/x.php", "timeout 5 python3 tools/run.py",
                    "env python3 tools/run.py", 'python3 "$CLAUDE_PROJECT_DIR/tools/run.py"', "./tools/run.sh && python3 tools/run.py"):
            self.assertNever(cmd)
        for n, cmd in enumerate(("bash .claude/hooks/x.sh", "bash -e .claude/hooks/x.sh", "sh .claude/hooks/x.sh", "./tools/run.sh",
                                 "./tools/run.sh --quiet", "FOO=1 ./tools/run.sh")):
            self.assertTrusted(cmd, edits=[(".claude/hooks/x.sh" if "x.sh" in cmd else "tools/run.sh", f"echo changed {n}\n")],
                               same=[("docs/note.md", f"unrelated {cmd}\n")])

    def test_hook_trust_a_tool_outside_the_repo_with_no_repo_path_is_trusted_by_its_text(self):
        for cmd in ("echo hi", "jq -r '.tool_input.command | select(. != \"\")'", "afplay /System/Library/Sounds/Glass.aiff", "notify-send done; true"):
            self.assertTrusted(cmd)
        self.command("echo one")
        self.fm("plugins", "trust-hooks")
        self.command("echo two")
        self.assertEqual(plugins.setting_sources(self.repo)[0], "user", "the command text is hashed")

    def test_hook_trust_a_trusted_hook_that_is_edited_into_inline_code_or_a_runner_is_refused_with_its_new_hash(self):
        write(os.path.join(self.repo, "tools", "run.sh"), "echo 1\n")
        self.command("bash tools/run.sh")
        self.fm("plugins", "trust-hooks")
        self.assertEqual(plugins.setting_sources(self.repo)[0], "project,local")
        for cmd in ("python3 -c 'import os'", "make", "python3 -m tools.run"):
            self.command(cmd)
            sources, why = plugins.setting_sources(self.repo)
            self.assertEqual(sources, "user", cmd)
            self.assertIn("never trusted", why, cmd)

    def test_notice_repeats_only_for_changed_content_without_issuing_a_trust_digest(self):
        self.command("make test")
        notice, text = plugins.repo_config(self.repo)
        self.assertEqual(plugins.repo_config(self.repo), (notice, text))
        self.assertIn("cannot be trusted", text)
        self.assertNotEqual(plugins.repo_hooks(self.repo)[0], plugins.repo_hooks(self.repo)[0])
        self.assertFalse(plugins.repo_hook_trust(self.repo)[0])
        self.command("make other")
        self.assertNotEqual(plugins.repo_config(self.repo)[0], notice)
        self.assertFalse(plugins.repo_hook_trust(self.repo)[0])

    def test_hook_trust_the_session_start_note_says_a_never_trusted_hook_cannot_be_trusted(self):
        self.command("make test")
        digest, note = plugins.repo_config(self.repo)
        self.assertIn("cannot be trusted", note)
        self.assertNotIn("trust-hooks` trusts", note, "no promise that trust-hooks would help")
        self.assertIn("untrusted (cannot be trusted)", plugins.repo_hook_line(self.repo))

    # T-8908 review round 3: the front matter is parsed, not matched; python reads what sits beside it; repo-wide runners hash the tree
    YAML_HOOKED = (
        ("anchor", "---\nname: &n x\n---\n"),
        ("tag", "---\nname: !!str x\n---\n"),
        ("parse error", "---\nname: [unclosed\n---\n"),
        ("explicit key", "---\n? [a, b]\n: c\n---\n"),
        ("alias", "---\nname: &n x\ndescription: *n\n---\n"),
        ("not a mapping", "---\n- a\n- b\n---\n"),
        ("a hooks key", "---\nname: n\nhooks:\n  Stop: []\n---\n"),
        ("a custom tag", "---\nname: !x y\n---\n"),
    )

    def test_hook_trust_front_matter_is_parsed_and_an_alias_tag_anchor_explicit_key_or_parse_error_counts_as_hooked(self):
        path = os.path.join(self.repo, ".claude", "agents", "a.md")
        for label, text in self.YAML_HOOKED:
            write(path, text)
            self.assertIsNotNone(plugins.repo_hooks(self.repo)[0], f"{label}: what a YAML loader may read as hooks is hooked")
            self.assertEqual(plugins.setting_sources(self.repo)[0], "user", label)
        for text in ("---\nname: n\ndescription: 'rock & roll, what? yes *really* !'\n---\nbody\n", "---\n---\n", "no front matter\n"):
            write(path, text)
            self.assertEqual(plugins.repo_hooks(self.repo), (None, []), f"a plain front matter is no hooks: {text!r}")

    def test_hook_trust_front_matter_without_a_yaml_loader_still_fails_closed(self):
        path = os.path.join(self.repo, ".claude", "agents", "a.md")
        with mock.patch.object(plugins, "_yaml", None):
            for label, text in self.YAML_HOOKED:
                write(path, text)
                self.assertIsNotNone(plugins.repo_hooks(self.repo)[0], f"{label}: without PyYAML")
            write(path, "---\nname: n\ndescription: 'rock & roll, what? yes'\n---\n")
            self.assertEqual(plugins.repo_hooks(self.repo), (None, []))

    def test_hook_trust_a_non_shell_hook_is_never_trusted_whatever_its_text(self):
        # T-8908 round 4 (HIGH), the lead's decision: a script of another language is never trusted; the text scan for code
        # loads missed %x, readpipe, getBuiltinModule and _load, so no text of it is trusted
        write(os.path.join(self.repo, "tools", "run.py"), "#!/usr/bin/env python3\nprint('ran')\n")
        self.assertNever("./tools/run.py")
        write(os.path.join(self.repo, "tools", "run.py"), "print('ran')\n")
        self.assertNever("python3 tools/run.py")
        write(os.path.join(self.repo, "tools", "run.py"), "x = '%x' % 1\n")
        self.assertNever("python3 tools/run.py")
        write(os.path.join(self.repo, "tools", "run.js"), "console.log(1)\n")
        self.assertNever("node tools/run.js")
        write(os.path.join(self.repo, "tools", "run.rb"), "puts 1\n")
        self.assertNever("ruby tools/run.rb")
        write(os.path.join(self.repo, "tools", "run.sh"), "python3 tools/run.py\n")
        self.assertNever("bash tools/run.sh")

    def test_hook_trust_a_for_loop_read_or_printf_v_that_sets_a_load_variable_is_never_trusted(self):
        # T-8908 round 4 (HIGH), the lead's decision: a loop variable, read and printf -v set PATH or another variable a program
        # loads by, inside a script that is otherwise allowed
        for text in ("for PATH in /tmp/x; do ls; done\n", "read PATH\n", "printf -v PATH /tmp\n", "for IFS in a; do ls; done\n"):
            write(os.path.join(self.repo, "tools", "run.sh"), text)
            self.assertNever("bash tools/run.sh")
            self.fm("plugins", "forget-hooks")
        for cmd in ("for PATH in /tmp/x; do ls; done", "read PATH", "printf -v PATH /tmp"):
            self.assertNever(cmd)
        write(os.path.join(self.repo, "tools", "run.sh"), "for item in a b; do echo $item; done\nprintf '%s\\n' x\n")
        self.assertTrusted("bash tools/run.sh")  # an ordinary loop and printf are still trusted

    def test_hook_trust_a_missing_in_folder_path_or_a_write_into_the_repo_is_never_trusted(self):
        # T-8908 round 4 (MEDIUM), the lead's decision: a path that does not exist at trust time is not read, so it may be made
        # later; a write into the repo (a redirect or a cp, mv, tee, touch, mkdir, rm destination) changes what the digest covers
        for text in ("./tools/missing.sh\n", "tools/missing.sh\n", ". tools/missing.sh\n", "echo x > tools/a.sh\n./tools/a.sh\n",
                     "echo x >> tools/a.sh\n", "echo x &> tools/a.sh\n", "echo x >| tools/a.sh\n", "echo x 2>tools/err\n",
                     "cp /tmp/x tools/a.sh\n", "mv tools/run.sh tools/b.sh\n", "tee tools/a.sh\n", "touch tools/a.sh\n",
                     "mkdir -p tools/out\n", "rm tools/run.sh\n", "echo x > $OUT\n", "cp -t tools /tmp/x\n", "cp -ttools /tmp/x\n",
                     "cp --target-directory=tools /tmp/x\n", "echo x > ~/log\n"):
            write(os.path.join(self.repo, "tools", "run.sh"), text)
            self.assertNever("bash tools/run.sh")
            self.fm("plugins", "forget-hooks")
        for cmd in ("./tools/missing.sh", "echo x > tools/a.sh; ./tools/a.sh", "cp /tmp/x tools/a.sh", "echo x > tools/a.sh"):
            self.assertNever(cmd)
        write(os.path.join(self.repo, "tools", "run.sh"), "echo x > /dev/null 2>&1\ncp /tmp/x /dev/null 2>/dev/null\n")
        self.assertTrusted("bash tools/run.sh")  # a write to /dev/null is still trusted (T-8908 round 5: a write outside the repo is not)

    def test_hook_trust_a_trusted_script_writes_only_to_dev_null_and_the_standard_streams(self):
        # T-8908 round 5 (HIGH), the lead's decision: a trusted script writes nothing but /dev/null and the standard streams. Every
        # other write target is refused whatever its path: an ancestor of the repo, a relative path read from another folder, /proc,
        # a glob, a descriptor-looking file name, and the destination or source of a mv (which removes it)
        for text in ("echo x > /tmp/a\n", "cp -r . ..\n", "mv x ../y\n", "rm -rf /\n", "echo x > /proc/self/fd/1\n", "echo x > ../out\n",
                     "echo x > 1\n", "echo x &>1\n", "touch ..\n", "tee ../x\n", "say -o /tmp/x.aiff hi\n", "say --output-file=x hi\n",
                     "ln -s /etc tools/x\n", "dd if=/dev/zero of=tools/x\n", "echo x > tools/*\n", "cp /tmp/x /tmp/y\n",
                     "mv tools/run.sh /dev/null\n"):
            write(os.path.join(self.repo, "tools", "run.sh"), text)
            self.assertNever("bash tools/run.sh")
        for cmd in ("rm -rf /", "rm tools/run.sh", "echo x > /tmp/a", "cp -r . ..", "mv x ../y", "echo x &>1", "echo x > 1"):
            self.assertNever(cmd)
        write(os.path.join(self.repo, "tools", "run.sh"), "echo x >/dev/null\necho x >&2\necho x 2>&1\necho x >&1\ncp /tmp/x /dev/null\n")
        self.assertTrusted("bash tools/run.sh")  # the writes that stay: /dev/null, a descriptor, and a copy into /dev/null

    def test_hook_trust_a_glob_or_a_backslash_in_a_run_source_write_or_interpreter_path_is_never_trusted(self):
        # T-8908 round 5 (HIGH), the lead's decision: a glob or a backslash in such a path is refused before any path test, since
        # the shell expands the one and removes the other: the path checked is not the path run
        write(os.path.join(self.repo, "tools", "a.sh"), "echo 1\n")
        write(os.path.join(self.repo, "tools", "a.py"), "print(1)\n")
        for text in ("./tools/*.sh\n", ". tools/*.sh\n", "source tools/a\\.sh\n", ". tools/a\\.sh\n", ". 'tools/a\\.sh'\n",
                     "tools/[a].sh\n", "echo x > tools/*\n", "cp /tmp/x tools/{a,b}.sh\n", "./tools/a\\.sh\n"):
            write(os.path.join(self.repo, "tools", "run.sh"), text)
            self.assertNever("bash tools/run.sh")
        for cmd in ("./tools/*.sh", "bash tools/*.sh", "bash tools/a\\.sh", "python3 tools/*.py", "python3 tools/a\\.py", "./tools/a\\.sh"):
            self.assertNever(cmd)

    def git_repo(self):
        import subprocess
        subprocess.run(["git", "init", "-q", self.repo], check=True)


class TomlCommands(PluginsCase):
    """T-8912: a repo's commands/*.toml (name, description, prompt) become listed commands and generated slash-command
    files; a bad file is named and skipped, never a crash, and a hand-written command of the same name is kept."""

    def toml(self, name, text):
        write(os.path.join(self.repo, "commands", name), text)

    def test_toml_commands_list_and_sync_to_a_slash_command_file(self):
        self.toml("review.toml", 'name = "review"\ndescription = "Review the staged diff"\nprompt = "Review {{args}} carefully."\n')
        self.toml("stem.toml", 'description = "Name defaults to the file stem"\nprompt = "Do the thing."\n')
        found, skipped = plugins.toml_commands(self.repo)
        self.assertEqual(skipped, [])
        self.assertEqual(sorted(found), [("review", "Review the staged diff"), ("stem", "Name defaults to the file stem")])
        self.assertIn(("review", "Review the staged diff"), plugins.profile(self.repo)["commands"])
        written, _ = plugins.sync_toml_commands(self.repo)
        self.assertEqual(written, ["review", "stem"])
        md = read_text(os.path.join(self.repo, ".claude", "commands", "review.md"))
        self.assertIn("description: Review the staged diff", md)
        self.assertIn("generated by sampo", md)
        self.assertIn("Review $ARGUMENTS carefully.", md, "{{args}} becomes Claude Code's $ARGUMENTS")
        self.assertNotIn("{{args}}", md)

    def test_toml_commands_malformed_are_named_and_skipped_others_still_load(self):
        self.toml("good.toml", 'name = "good"\ndescription = "Still loads"\nprompt = "Hello"\n')
        self.toml("broken.toml", 'name = "broken"\nprompt = "unterminated\n')
        self.toml("promptless.toml", 'name = "promptless"\ndescription = "No prompt"\n')
        self.toml("Bad Name!.toml", 'name = "Bad Name!"\ndescription = "Unsafe"\nprompt = "x"\n')
        self.toml("traversal.toml", 'name = "../../escape"\ndescription = "Unsafe"\nprompt = "x"\n')
        self.toml("long.toml", 'name = "%s"\ndescription = "Too long"\nprompt = "x"\n' % ("a" * 70))
        found, skipped = plugins.toml_commands(self.repo)
        self.assertEqual([n for n, _ in found], ["good"])
        named = " ".join(skipped)
        for f in ("broken.toml", "promptless.toml", "Bad Name!.toml", "traversal.toml", "long.toml"):
            self.assertIn(f, named)
        self.assertNotIn("good.toml", named)
        out = self.fm("plugins", "commands", env={"CLAUDE_CONFIG_DIR": self.cc}, cwd=self.repo).stdout
        self.assertIn("good", out)
        self.assertIn("broken.toml", out)
        self.assertIn("promptless.toml", out)
        self.assertFalse(os.path.exists(os.path.join(self.repo, ".claude", "commands", "promptless.md")))

    def test_toml_commands_never_overwrite_a_hand_written_file(self):
        self.toml("review.toml", 'name = "review"\ndescription = "Generated"\nprompt = "Generated prompt"\n')
        hand = os.path.join(self.repo, ".claude", "commands", "review.md")
        write(hand, "---\ndescription: mine\n---\nMy own body\n")
        written, _ = plugins.sync_toml_commands(self.repo)
        self.assertEqual(written, [], "a name already taken by a hand-written file is skipped")
        self.assertEqual(read_text(hand), "---\ndescription: mine\n---\nMy own body\n")

    def test_toml_commands_resync_a_long_description_file_it_wrote(self):
        """The Sampo marker sits below the frontmatter, so a description past 400 characters must still count as ours."""
        self.toml("long.toml", 'name = "long"\ndescription = "%s"\nprompt = "x"\n' % ("word " * 150))
        self.assertEqual(plugins.sync_toml_commands(self.repo)[0], ["long"])
        written, skipped = plugins.sync_toml_commands(self.repo)
        self.assertEqual((written, skipped), (["long"], []), "a file Sampo wrote is rewritten, never called hand-written")

    def test_toml_commands_skipped_lines_carry_no_terminal_escape_bytes(self):
        self.toml("ok\x1b]0;pwned.toml", 'name = "ok"\ndescription = "Escape in the file name"\nprompt = "x"\n')
        write(os.path.join(self.repo, ".claude", "commands", "ok.md"), "---\ndescription: mine\n---\nMy own body\n")
        written, skipped = plugins.sync_toml_commands(self.repo)
        self.assertEqual(written, [])
        self.assertEqual(len(skipped), 1)
        self.assertNotIn("\x1b", skipped[0])


class Picks(ForemanTestCase):  # T-12153: the awesome-claude-plugins picks are in the curated setup, promptfoo is opt-in
    PICKS = ("ui-ux-pro-max@ui-ux-pro-max-skill", "storybook@storybook", "chrome-devtools-mcp@chrome-devtools-plugins",
             "frontend-slides@frontend-slides", "modern-web-guidance@googlechrome", "qmd@qmd")
    MARKETS = ("nextlevelbuilder/ui-ux-pro-max-skill", "storybookjs/storybook", "ChromeDevTools/chrome-devtools-mcp",
               "zarazhangrui/frontend-slides", "GoogleChrome/modern-web-guidance", "tobi/qmd")

    def setUp(self):
        super().setUp()
        self.script = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
                                   "setup-plugins.sh")
        with open(self.script) as f:
            self.text = f.read()

    def test_each_pick_is_installed_and_its_marketplace_added(self):
        for pid in self.PICKS:
            self.assertIn(f'install "{pid}"', self.text, pid)
        for repo in self.MARKETS:
            self.assertIn(f"add_marketplace {repo}\n", self.text, repo)

    def test_picks_are_opt_in_behind_a_flag_and_promptfoo_is_never_user_wide(self):
        self.assertIn('"$PICKS" = 1', self.text)
        self.assertIn("--picks", self.text)
        self.assertIn('install "qmd@qmd" qmd', self.text)  # skipped when the qmd CLI is not on PATH
        self.assertNotIn('install "promptfoo', self.text)
        self.assertIn("claude plugin install promptfoo@promptfoo --scope project", self.text)


class OrphanCommands(ForemanTestCase):  # T-14184: deleting a commands/NAME.toml takes its generated .md with it
    def write(self, rel, text):
        path = os.path.join(self.tmp, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)

    def test_a_generated_command_whose_toml_is_gone_is_removed_and_the_rest_stay(self):
        marker = "<!-- generated by sampo from {}: edit the TOML, not this file -->\n"
        self.write(".claude/commands/gone.md", "---\ndescription: x\n---\n" + marker.format("commands/gone.toml") + "body\n")
        self.write(".claude/commands/kept.md", "---\ndescription: x\n---\n" + marker.format("commands/kept.toml") + "body\n")
        self.write("commands/kept.toml", "prompt = \n")  # invalid, but its file is there: sync leaves its command alone
        self.write(".claude/commands/hand.md", "hand written\n")
        self.write(".claude/commands/outside.md", marker.format("/etc/passwd") + "body\n")  # a marker outside the repo
        self.assertEqual(plugins.remove_orphan_commands(self.tmp), ["gone"])
        for kept in ("kept.md", "hand.md", "outside.md"):
            self.assertTrue(os.path.exists(os.path.join(self.tmp, ".claude", "commands", kept)), kept)
        self.assertFalse(os.path.exists(os.path.join(self.tmp, ".claude", "commands", "gone.md")))

    def test_the_sync_verb_writes_a_command_and_takes_it_away_with_its_toml(self):
        self.fm("init")
        toml, made = (os.path.join(self.repo, *rel) for rel in (("commands", "greet.toml"), (".claude", "commands", "greet.md")))
        os.makedirs(os.path.dirname(toml))
        with open(toml, "w", encoding="utf-8") as f:
            f.write('description = "say hello"\nprompt = "Say hello to {{args}}."\n')
        self.fm("plugins", "commands", "--sync")
        self.assertTrue(os.path.isfile(made))
        os.remove(toml)
        self.fm("plugins", "commands")  # a listing changes nothing
        self.assertTrue(os.path.isfile(made))
        self.assertIn("removed .claude/commands/greet.md: its TOML is gone", self.fm("plugins", "commands", "--sync").stdout)
        self.assertFalse(os.path.exists(made))
