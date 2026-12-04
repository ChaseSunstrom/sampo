---
id: T-8908
type: FEATURE
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-30T16:44:22Z
updated: 2026-12-04T00:56:12Z
asked: verbatim
inferred_deps: [T-0217, T-3761, T-6803, T-8376, T-8620]
inferred_why: T-0217: named in its request; T-3761: named in its request; T-6803: named in its request; T-8376: named in its request; T-8620: named in its request
builder: 2026-12-04T00:56:12Z
builder_model: haiku
builder_proc: archbox-hardened|pid:[4026531836]|4374|1448734
---
# Repo hooks refused until trusted
## Raw request
> FEATURE: Repo hooks refused until trusted
> CONTEXT: T-8877, the user 2026-11-30: "research features and things from all top harnesses/plugins, and add wants/needs from them to sampo? in all aspects". Three grounded reports (merge throughput, harnesses, Claude Code plugins) are saved as research note rivals-20261130. Already built and not refiled: best-of-N lane race, messageable background agents, headless auto-approve, sandbox tiers, waves, shape-cull bisection, stacked and live trains, affected-test gate, merge-tree clash prediction, re-review of the fix delta. Duplicates linked, not refiled: review-verdict reuse (T-8620, T-8607, T-8177), a global agent cap (T-7018, T-8376, T-7920), WorktreeCreate/Remove hooks (T-5459, T-5452, T-6803), semantic recall (T-3761), usage-limit failover (T-6403, T-5646), instincts with confidence (T-0217, deferred).
> CONTEXT: plugins.py:212 hashes repo config and hooks.py:1310 names repo hooks to the model, but only fixes.py:163 holds untrusted content until trust. A repo's hook commands run only after the user trusts that hash; a changed hook needs trust again.
> DONE-WHEN: an untrusted repo hook is refused with its hash, runs after trust, and is refused again after it changes :: python3 plugin/tests/run.py test_plugins -k hook_trust
## Interpretation
Reading 1 (chosen): a repo's own hook commands (the hooks, statusLine and fileSuggestion commands in .claude/settings.json and .claude/settings.local.json) are hashed on their own; Sampo keeps a per-repo trust ledger of that hash (state file, read through core.consent_overridden like plugin-trust.json); every place Sampo itself starts a claude run that loads project settings (--setting-sources with project/local: ideas.NO_TOOLS, research.py, smith lean work) refuses that source while the hash is untrusted, saying the hash and how to trust, loads it once trusted, and refuses again as soon as the hash changes; the SessionStart note names the hash and its state. Granting is a user-only step under the existing guard category plugin (sampo ask ID plugin), like plugins install. Reading 2 (ruled out): stop Claude Code's own interactive session from running repo hooks. Sampo cannot stop those (the note says so, plugins.py REPO_HEAD note) and Claude Code has its own workspace trust; the pilot and lane runs already use --setting-sources user. Reading 3 (ruled out): reuse fixes.py trust, which is for learned fixes, not commands.
## Assumptions (confidence)
## Acceptance criteria
- [ ] an untrusted repo hook is refused with its hash, runs (its source loads) after trust, and is refused again after the hook changes — verify with `python3 plugin/tests/run.py test_plugins -k hook_trust`
- [ ] the guard refuses `sampo plugins trust-hooks` until the plugin category is granted, and the grant path stays user-only — verify with `python3 plugin/tests/run.py test_plugins test_guard -k hook_trust`
- [ ] the SessionStart repo-config note names the hook hash and whether it is trusted — verify with `python3 plugin/tests/run.py test_hooks test_plugins -k hook_trust`
## Non-goals
## Approach (options → choice → why)
Option 1: new plugins.py helpers repo_hooks(root) (hash and command list over the hook-bearing keys only, so an allow-rule or MCP edit does not reset hook trust), a repo-hook-trust.json ledger keyed by realpath, repo_hook_trust(root) -> (trusted, hash, why), plus a `sampo plugins trust-hooks` action in cmd_plugins and the guard's plugin category pattern; one helper setting_sources(root) used at each project-settings launch site; likely outcome: small, testable with fixtures in test_plugins. Option 2: use-what-exists: reuse the plugin-trust.json ledger with a repo key instead of a new file; likely outcome: less code, mixes two identities in one ledger and the plugin readers (trust(row)) iterate it, risking a plugin read of a repo key; reject. Option 3: do-less: only add the hash and trusted state to the SessionStart note; fails if: nothing is refused, so the DONE-WHEN (refused with its hash, runs after trust, refused again after change) is not met. Option 4: block every claude launch in a repo that has any untrusted hook; fails if: lanes and the pilot already pass --setting-sources user and never load repo hooks, so it would refuse safe runs and stall the train. Choice 1 (80%): own hook hash, own ledger, refuse at the launch sites that load project sources, grant via the plugin category.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Red tests first in plugin/tests/test_plugins.py (class and test names containing hook_trust): untrusted hook gives refused with its hash, trust makes it load, an edited hook is refused again, a changed allow rule or MCP entry alone does not reset it, consent_overridden state reads as untrusted  <- CURRENT
2. [ ] plugins.py: repo_hooks(root) hash over hook, statusLine, fileSuggestion and the settings commands only; repo-hook-trust.json ledger; repo_hook_trust(root); `trust-hooks` and `forget-hooks` actions in cmd_plugins; add the action to the guard's plugin category pattern in the guard module so the model cannot self-grant
3. [ ] Find every claude launch that loads project or local settings (grep setting-sources: ideas.NO_TOOLS, research.py, smith lean work) and route each through one helper that returns user only while untrusted and prints the refusal with the hash; keep user-only launches unchanged
4. [ ] SessionStart repo-config note and the short model line carry the hook hash and trusted or untrusted; keep the model line under the existing byte room (T-6342); docs: one line in the plugins verb help and the repo docs page
5. [ ] Run the three criteria, then sampo check --affected
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_plugins -k hook_trust` → ✗ exit 1 · run.py: no test matches test_plugins with -k hook_trust [ran] [world c30dcdb9a4] (2026-12-03T19:10:09Z)
- (ac 2) `python3 plugin/tests/run.py test_plugins test_guard -k hook_trust` → ✗ exit 1 · run.py: no test matches test_plugins, test_guard with -k hook_trust [ran] [world c30dcdb9a4] (2026-12-03T19:10:09Z)
- (ac 3) `python3 plugin/tests/run.py test_hooks test_plugins -k hook_trust` → ✗ exit 1 · run.py: no test matches test_hooks, test_plugins with -k hook_trust [ran] [world c30dcdb9a4] (2026-12-03T19:10:09Z)
- (ac 1) `python3 plugin/tests/run.py test_plugins -k hook_trust` → ✗ exit 1 · run.py: no test matches test_plugins with -k hook_trust [ran] [world c30dcdb9a4] (2026-12-04T00:55:53Z)
- (ac 2) `python3 plugin/tests/run.py test_plugins test_guard -k hook_trust` → ✗ exit 1 · run.py: no test matches test_plugins, test_guard with -k hook_trust [ran] [world c30dcdb9a4] (2026-12-04T00:55:53Z)
- (ac 3) `python3 plugin/tests/run.py test_hooks test_plugins -k hook_trust` → ✗ exit 1 · run.py: no test matches test_hooks, test_plugins with -k hook_trust [ran] [world c30dcdb9a4] (2026-12-04T00:55:53Z)
## Log
- 2026-11-30T16:44:22Z created
- 2026-12-04T00:56:12Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-8908.builder.md
## Follow-ups captured
