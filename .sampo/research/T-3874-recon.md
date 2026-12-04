## 1. Answer

Sampo has no self-update. Updating is manual: `git pull` in the repo, or rerunning `install.sh`, which does a `--ff-only` pull. Only `sampo migrate plugins` (@foreman to @sampo) exists as a migration helper. Sampo is installed as a directory marketplace, so it loads in place from `~/.claude/foreman/plugin` and the plugin cache never pins it. A running session can pick up new hooks, skills and MCP servers with `/reload-plugins`, but monitors need a restart. Sampo already has a "turn ends, reloaded mod resumes the task" pattern (`resume_after_reload`) to copy.

## 2. Findings

**A. Existing code**
- `install.sh` is 260 lines with no shell functions beyond `say`, `die`, `py_ok`, `had` and `asset`. `say` is `printf '\033[1m==>\033[0m %s\n'` (line 47). Representative output lines:
  - `==> Updating $FOREMAN_HOME` (87)
  - `==> Setting up plugins` (110)
  - `==> Installing the Sampo plugin` (117)
  - `==>   moved the plugin to sampo@sampo (sampo migrate plugins --undo puts it back; restart open sessions)` (125)
  - `==>   ! the plugin keeps its old id: sampo migrate plugins --dry-run says why` (127)
  - `==> Wiring Sampo into ~/.claude (...)` (193)
  - Long prose prompts at 150-152 and 246.
  - Steps are numbered 0 to 6, and there are two steps labelled "6". High confidence.
- The update step pulls only if the tree is clean and the branch is `main` (`install.sh:86-93`). Otherwise it prints "not pulling". This branch would skip the pull in a dev checkout like `foreman/build`.
- The installer registers the plugin with `claude plugin marketplace add "$FOREMAN_HOME"` and `claude plugin install sampo@sampo --scope user` (`install.sh:130-131`). If an old `@foreman` id is present it runs `sampo migrate plugins` instead (`install.sh:121-128`).
- The live record confirms the in-place load: `sampo@sampo` has `installPath: ~/.claude/foreman/plugin` and `version: 1.2.51` (`~/.claude/plugins/installed_plugins.json:172-179`). The marketplace version is 1.2.51 (`.claude-plugin/marketplace.json:8`).
- `sampo migrate` has two modes, `home` and `plugins`, each with `--undo` and `--dry-run` (`plugin/lib/sampo/cli.py:8134-8143`).
  - `home` is `homemove.py`. It renames the folders, leaves symlinks, backs up the record and writes a manifest with tree hashes (`homemove.py:1-15`).
  - `plugins` is `pluginmove.py`. It rewrites three files atomically after byte-copy backups (`pluginmove.py:1-19`): `settings.json`, `installed_plugins.json` and `known_marketplaces.json`. The backups go in `<config>/sampo-migrate-plugins`.
  - The old ids come from `core.py:277-291` (`MARKET`, `OLD_MARKET`, `plugin_ids`, `old_plugin_ids`).
- I found nothing for update, version-check or self-update in `plugin/lib/sampo`. `release` and `ship` live in `cli.py:5750` and `fmrelease.py`; I did not read them. The version-skew checks in doctor only warn: `doctor.py:1192-1204` and `doctor.py:1186-1188` ("restart that session").
- Settings are under `plugin/lib/sampo/settings.py`:
  - `tui.toml` and `settings.json` `pluginConfigs` (`settings.py:1-8`).
  - Env switches include `FOREMAN_HOME`, `FOREMAN_STATE`, `FOREMAN_LOAD_GATE` and `FOREMAN_NO_RIVAL` (`core.py:256,426,690,3935`).
  - Per-project flags go through `c.update_meta`, for example `drive` at `cli.py:5077`.
  - There is no `SAMPO_*` update switch.
- I could not run `sampo --help` because I have no shell.

**B. Claude Code**
- Quote: "Apply pending plugin changes to the running session without restarting it" (https://code.claude.com/docs/en/plugins/cli-reference.md, `/reload-plugins` section; primary; undated, current docs).
- Quote: "Run `/reload-plugins` to switch hooks, MCP servers, and LSP servers to the new path. Monitors require a session restart." (https://code.claude.com/docs/en/plugins/loading.md; primary).
- Quote: "`claude plugin update` ends with `Restart to apply changes.`" (loading.md; primary).
- Quote: "Your edits to the source directory take effect at the next session start or `/reload-plugins`, and you don't need to increase the version." This applies to local-path marketplaces (loading.md; primary).
- Quote: "The running session keeps the versions it loaded" (loading.md; primary).
- `/reload-plugins` is slash-only. It also works headless on v2.1.260 or later, but it is not a shell command.
- `--force` is needed when the reload changes MCP tools and would break the prompt cache.
- Auto-update is off by default for third-party marketplaces. `DISABLE_AUTOUPDATER` and related variables turn it off for everyone (loading.md; primary).
- SessionStart sources are startup, resume, clear, compact and fork. Its output accepts `initialUserMessage`, `watchPaths` and `reloadSkills` (https://code.claude.com/docs/en/hooks; primary). Sampo already emits `initialUserMessage` at `hooks.py:744`.
- I could not run `claude --help` or `claude plugin --help` because I have no shell. Their contents come from the docs only.

**C. Carrying on**
- Existing reload-and-resume: when the UI mod changed, the Stop hook ends the turn on purpose and writes `resume_after_reload` into the project meta (`hooks.py:5072-5078`). The next turn clears it (`hooks.py:1780-1781`), and the Stop path skips its nudges while `reloading` is set (`hooks.py:4305-4372`). High confidence.
- The bus can deliver mail on the next tool call, or hold a stopping session for its mail. `--wake` types a line into a tmux pane via `tmux send-keys` (`bus.py:1-5,124-136`).
- The only "restart" in `kalevala.py:619` is for stalled towers, which is unrelated. There is no mechanism that restarts sessions after a merge.

**D. Risks**
- Hooks and `sampo-fast` run from the live repo, so a `git pull` changes them under running sessions.
- `hooks/fast` checks `sampo-fast` against `sampo-fast.sha256`. On a mismatch, or exit 126/127, it falls back to the Python `hooks/hook` (`hooks/fast:7-24`). The Rust binary and its sum must change together, or the fast path silently drops out.

## 3. Risks / surprises
- `install.sh` skips the pull on a dirty tree or a non-`main` branch, so auto-update must apply the same rule.
- Ward guards `settings.json` and plugin changes, and `claude plugin update` triggers a guard category (`fmguard.py:6182`). A background updater therefore needs a guard-safe path.
- Two sessions may hit a half-pulled tree. `git pull --ff-only` is not atomic across files.
- I have not read `Ward`'s core-file list or the `ship` release code.

## 4. Not checked
Not read:
- `sampo ship` and `fmrelease.py` internals.
- The Ward core-file list.
- `doctor --repair` internals.
- The `sampo-fast` Rust source.
- `uninstall.sh`.

I also could not run any CLI.

**Approaches**
1. **Stop-hook self-update, then `/reload-plugins`, with resume via `resume_after_reload`.** It reuses existing code, but Claude cannot type a slash command itself.
2. **Update at SessionStart only (pull + migrate), with no mid-session reload.** It is safest, but running sessions stay stale until they restart.
3. **Update, then `sampo bus --wake` to type `/reload-plugins` into tmux panes.** It reaches sessions without any user action, but only works inside tmux.
4. **Background detached updater, plus a hook nudge asking the user to run `/reload-plugins`.** It is simple, but it breaks the "no user action" requirement.
5. **Use Claude Code's own marketplace `autoUpdate`.** It needs no Sampo code, but it does not apply to in-place directory marketplaces, and it does not run Sampo's migration.

**Noticed:**
- `install.sh` labels two steps "6" (lines 209 and 241).
- `install.sh:105-106` runs `chmod +x "$FOREMAN_HOME"/*.sh` without checking that the files exist.
- The README says "`git pull` (then `/reload-plugins`)" while `INSTALL.md:69` says not to count on `/reload-plugins`, so the two docs disagree.
