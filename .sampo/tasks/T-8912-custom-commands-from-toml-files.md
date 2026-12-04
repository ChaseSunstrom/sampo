---
id: T-8912
type: FEATURE
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-30T16:44:22Z
updated: 2026-12-03T06:37:24Z
asked: verbatim
inferred_deps: [T-0217, T-3761, T-6803, T-8376, T-8620]
inferred_why: T-0217: named in its request; T-3761: named in its request; T-6803: named in its request; T-8376: named in its request; T-8620: named in its request
---
# Custom commands from TOML files
## Raw request
> FEATURE: Custom commands from TOML files
> CONTEXT: T-8877, the user 2026-11-30: "research features and things from all top harnesses/plugins, and add wants/needs from them to sampo? in all aspects". Three grounded reports (merge throughput, harnesses, Claude Code plugins) are saved as research note rivals-20261130. Already built and not refiled: best-of-N lane race, messageable background agents, headless auto-approve, sandbox tiers, waves, shape-cull bisection, stacked and live trains, affected-test gate, merge-tree clash prediction, re-review of the fix delta. Duplicates linked, not refiled: review-verdict reuse (T-8620, T-8607, T-8177), a global agent cap (T-7018, T-8376, T-7920), WorktreeCreate/Remove hooks (T-5459, T-5452, T-6803), semantic recall (T-3761), usage-limit failover (T-6403, T-5646), instincts with confidence (T-0217, deferred).
> CONTEXT: Rival: Gemini CLI custom commands. Only deps.py:161 reads TOML. A repo's commands/*.toml (name, description, prompt) becomes a slash command through the plugin's command list.
> DONE-WHEN: a commands TOML file becomes a listed command with its prompt, and a malformed one is named and skipped :: python3 plugin/tests/run.py test_plugins -k toml_commands
## Interpretation
Reading 1 (chosen): a repo's commands/*.toml files (keys name, description, prompt) are read by Sampo (tomllib), listed as commands in plugins.profile()['commands'], and written as generated .claude/commands/NAME.md files so Claude Code shows each as a slash command with its prompt; a malformed or incomplete file is named and skipped, never a crash. Reading 2 (ruled out): a new command runner or a Gemini-style TOML dispatcher inside Sampo code because Claude Code already lists commands from .md files and the request says it becomes a slash command through the plugin's command list. Trunk has no such reader today (deps.py:161 only greps config files).
## Assumptions (confidence)
## Acceptance criteria
- [ ] a repo commands/*.toml with name, description and prompt becomes a listed command (profile commands) and a generated .claude/commands/NAME.md carrying the description and the prompt — verify with `python3 plugin/tests/run.py test_plugins -k toml_commands`
- [ ] a malformed TOML file or one missing prompt, or with an unsafe name, is named in the skipped list and the output of `sampo plugins commands`, and the other files still load — verify with `python3 plugin/tests/run.py test_plugins -k toml_commands_malformed`
## Non-goals
## Approach (options → choice → why)
Option 1: new functions toml_commands(root) and sync_toml_commands(root) in plugin/lib/sampo/plugins.py, profile() lists them, a new `sampo plugins commands [--sync]` action renders generated .md files; likely outcome: small, reuses _spec_file caps and _frontmatter listing, testable in test_plugins.py. Option 2: use-what-exists: just document that users write commands/*.md; likely outcome: not the TOML feature, no Gemini-compatible files, fails the done-when. Option 3: do-less: list TOML commands in profile() only without writing .md; fails if the done-when needs a usable slash command, since Claude Code would not see it. Option 4: a new module sampo/tomlcmds.py with a SessionStart hook sync; fails if hook cost on every session start is unjustified (speed standing) and adds a hook path. Choice 1 (75%): smallest change in the module that already owns plugin command profiles, explicit sync verb, no hook cost.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Write failing tests in plugin/tests/test_plugins.py (class TomlCommands, methods test_toml_commands_*): a good file lists and syncs; a malformed, promptless or badly named file is skipped and named; a hand-written .md of the same name is never overwritten; {{args}} becomes $ARGUMENTS  <- CURRENT
2. [ ] Add toml_commands(root) to plugin/lib/sampo/plugins.py: read commands/*.toml with tomllib under a size cap (reuse _REPO_CAP, regular files inside root only), validate name ([a-z0-9][a-z0-9_-]*, default the file stem), description, prompt; return (commands, skipped reasons); extend profile() to append them to out['commands']
3. [ ] Add sync_toml_commands(root): write .claude/commands/NAME.md with description frontmatter and the prompt, marked generated; skip names that already exist as hand-written files; add the 'commands' action to cmd_plugins and the argparse choices in plugin/lib/sampo/cli.py (flag --sync), print listed and skipped; run test_plugins, the CLI inventory tests and sampo check --affected
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_plugins -k toml_commands` → ✗ exit 1 · run.py: no test matches test_plugins with -k toml_commands [ran] [world c30dcdb9a4] (2026-12-03T06:37:24Z)
- (ac 2) `python3 plugin/tests/run.py test_plugins -k toml_commands_malformed` → ✗ exit 1 · run.py: no test matches test_plugins with -k toml_commands_malformed [ran] [world c30dcdb9a4] (2026-12-03T06:37:24Z)
## Log
- 2026-11-30T16:44:22Z created
## Follow-ups captured
