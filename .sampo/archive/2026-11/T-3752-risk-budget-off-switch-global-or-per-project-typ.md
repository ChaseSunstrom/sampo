---
id: T-3752
type: FEATURE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-07T22:45:49Z
updated: 2026-11-08T20:45:17Z
builder_model: haiku
base: 4d3cb0cb23de9353d1ba6111d8514206ad4119d9
base_tree: 0d24a5cea87ace41937f90bf6075bc027f031243
predict_minutes: 4
predict_attempts: 1
plan0_at: 2026-11-07T22:46:16Z
plan0_scope: []
builder_returned: 2026-11-07T23:29:02Z
lane_stop: merged 2026-11-08T01:59:53Z
lane_verified: 6109c1c0f670c71da6027a7442b06e2425fd101d
verified: strong
unproven: [docs, ui-unshot]
---
# Risk budget off switch, global or per project, typed by the user: /fm-risk off|on [here] in the Claude Code mod (user-typed, like /fm-trust, written straight to disk, never by a tool call, so an agent still can't lift its own brake) writes a machine-wide (or this project's) risk record; risk.slowed honours it for every project, sampo risk, the status band and doctor say 'risk budget off (by you, <when>)'; and blocks the agent later passed with a rewrite stop spending risk
## Raw request
> Risk budget off switch, global or per project, typed by the user: /fm-risk off|on [here] in the Claude Code mod (user-typed, like /fm-trust, written straight to disk, never by a tool call, so an agent still can't lift its own brake) writes a machine-wide (or this project's) risk record; risk.slowed honours it for every project, sampo risk, the status band and doctor say 'risk budget off (by you, <when>)'; and blocks the agent later passed with a rewrite stop spending risk
## Interpretation
Reading 1 (chosen): give the user their own off switch for the risk budget, globally or per project. They type it (a Claude Code mod command, like /fm-trust), because the budget is a brake on agents and an agent must never be able to lift it. Also stop false refusals from draining it: yeerr spent 13 of 6 points today, mostly on refusals it then rewrote and passed (pipe-shell 6×, credentials 2×, system 2×). The user said: "yeerr is running into risk budget issues, can we have a way to turn that off globally too". Reading 2 (ruled out): remove the risk budget, or let agents raise it. That breaks T-1080's rule that the braked can't lift the brake; the user asked for a way to turn it off, not for it to be gone for everyone.
## Assumptions (confidence)
## Acceptance criteria
- [x] /fm-risk off writes the global record and every project's autonomy stops stepping down for risk; /fm-risk off here does it for one project; /fm-risk on restores; an agent's tool call that writes the record or runs an equivalent verb is refused by the guard — verify with `python3 plugin/tests/run.py test_risk test_guard`
- [x] sampo risk, the band and doctor name the switch and who set it, and when — verify with `python3 plugin/tests/run.py test_risk test_ui`
- [x] a guard block the same session then passes with the hint's rewrite spends no risk point (only a block that stays refused counts), so false refusals stop draining the budget — verify with `python3 plugin/tests/run.py test_risk`
## Non-goals
## Approach (options → choice → why)
1) A user-typed mod command writing a global or project record beside the trust record, honoured by risk.slowed. Blocks later passed with a rewrite stop counting. Likely: one keystroke for the user, and the brake still can't be lifted by an agent. Fails if: the mod isn't loaded (another surface); then sampo risk off typed with ! by the user does the same, refused for agents by the guard as risk set already is. 2) A settings.json key. Fails if: Claude may edit settings under trust, so an agent could lift its own brake. 3) Use what exists: the /fm-trust path (core.trust_path, the mod's command, the guard's USER_ONLY_FM) and sampo risk set's cap. Likely: mostly reuse. Fails if: a cap of infinity reads as a number in the band (show 'off' instead). 4) Do less: raise yeerr's cap only. Fails if: the user asked for global, and the drain by false refusals goes on. Choice 1 on 3's paths (85%).
## Risks and rollback
## Execution prompt
## Steps
1. [x] failing tests
2. [x] the global and project risk records beside the trust record; risk.slowed reads them
3. [x] the mod's /fm-risk command, the band and status text
4. [x] rewritten-and-passed blocks stop spending risk
## Resume here
<!-- auto -->
- 2026-11-07T23:12:39Z step 2/4: the global and project risk records beside the trust record; risk.slowed reads them
- git: worktree-agent-aaa2cfc84ac38990a; 12 uncommitted: README.md, mods/foreman-ui/hooks/register.tsx, mods/foreman-ui/tests/foreman-ui.test.tsx, mods/foreman-ui/types/index.d.ts, plugin/lib/fmguard.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/doctor.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/risk.py, plugin/lib/sampo/watch.py
- touched since last checkpoint: README.md, plugin/lib/ui-demo.json, plugin/tests/test_risk.py
## Docs impact
README.md (Risk budget off switch paragraph)
## Verification evidence
- (step 1) `nice python3 plugin/tests/run.py test_risk` → exit 0 · Ran 13 tests in 29.8s (1 jobs, 16 at a time; slowest: Risk 7s) / OK [ran] [tree 673f04ab6c3f] [world 2f1906870a] (2026-11-07T22:48:05Z)
- (step 4) `python3 plugin/tests/run.py test_risk` → exit 0 · Ran 0 tests in 4.2s (0 jobs, 16 at a time; slowest: ); 17 more green in the cache / OK [ran] [tree 51f46327bc35] [world 2f1906870a] (2026-11-07T23:28:53Z)
- (audit self) `read its merged commits on foreman/build and the 19:59 train's gate (395 affected modules green with it merged); close lines written from its commits and the session's measurements` → no issues [tree 3c5eceb8ac7d] (2026-11-08T02:21:13Z)
- (audit intent) `its merged change does what its request asked (checked against the brief's request and the commit)` → no issues [tree 3c5eceb8ac7d] (2026-11-08T02:21:14Z)
- (audit intent) `diffed the landed merge 6109c1c0f against its first parent against the three criteria: risk.py reads a machine-wide or per-project risk_off.json in slowed(), cmd_risk off/on [--here] writes or removes it, the mod's /fm-risk (register.tsx) writes it only from a composer or bridge origin, fmguard.USER_ONLY_FM now refuses risk off with set, sampo risk, the band (risk off chip) and doctor's risk budget WARN name the switch and when; risk.note_block/forgive (hooks.py) refund a point when the same session's next allowed call reads alike within ten minutes. Steps 2 and 3 are unticked in the brief but their code is in the diff` → no issues [tree 281b9f00f686] (2026-11-08T04:25:20Z)
- (audit adversary) `read fmguard.py USER_ONLY_FM (('set','off') now both refused for an agent; 'on' only removes the record and lifts nothing), risk.cmd_risk (the record lives in Sampo state, not a path an agent tool call may write), register.tsx command.run (refuses any origin but composer or bridge, validates off|on|here, writes a fixed record); forgive() needs the same session id, the same tool, a block within 600 s and a text ratio of at least 0.45, and each refund is used once and logged as guard_forgiven, so an agent gains nothing without its rewrite actually passing the guard; the looseness of the match was tightened by the later T-3812` → no issues [tree 281b9f00f686] (2026-11-08T04:25:21Z)
- (step 2) `python3 plugin/tests/run.py test_risk` → exit 0 · Ran 18 tests in 46.0s (2 jobs, 16 at a time; slowest: Risk 4s, RiskOff 2s; cpu 6.2 s) / OK [ran] [tree 2e10ced241f2] [world 3c28630d6b] (2026-11-08T16:19:02Z)
- (step 2) `nice -n 10 python3 plugin/tests/run.py test_risk` → exit 0 · Ran 13 tests in 3.1s (1 jobs, 16 at a time; slowest: Risk 1s; cpu 2.9 s); 5 more green in the cache / OK [ran] [tree 5c36e2e359fd] [world 3c28630d6b] (2026-11-08T17:58:25Z)
- (step 3) `nice -n 10 python3 plugin/tests/run.py test_risk test_ui` → exit 0 · Ran 4 tests in 3.3s (1 jobs, 16 at a time; slowest: UiSkills 0s; cpu 3.1 s); 118 more green in the cache / OK [ran] [tree 5c36e2e359fd] [world 3c28630d6b] (2026-11-08T17:58:29Z)
- (audit adversary) `Tried to lift the brake as an agent: fmguard USER_ONLY_FM now refuses both 'risk set' and 'risk off'; the mod's /fm-risk only acts when origin is composer or bridge; 'on' only removes the record. Residual: risk.forgive refunds a block when a same-tool allowed call reads >=45% alike within 10 minutes, so a near-duplicate rewrite can recover a point; bounded to destructive blocks and one pending record per session, which is the stated intent` → held; forgiveness is by design [tree 5c36e2e359fd] (2026-11-08T17:58:35Z)
- (ac 1) `python3 plugin/tests/run.py test_risk test_guard` → exit 0 · Ran 92 tests in 16.2s (35 jobs, 16 at a time; slowest: Mutation 13s, GuardAgainstBash.test_fuzzed_forms_never_run_a_dangerous_call_unblocked 3s, GuardAgainstBash.test_every_form_that_runs_a_dangerous_ [ran] [tree 1bc42a6716fb] [world 3c28630d6b] (2026-11-08T20:44:58Z)
- (ac 2) `python3 plugin/tests/run.py test_risk test_ui` → exit 0 · Ran 25 tests in 3.4s (9 jobs, 16 at a time; slowest: UiCache 1s, CloseOut 0s, SkillRoute 0s; cpu 5.2 s); 88 more green in the cache / OK [ran] [tree 1bc42a6716fb] [world 3c28630d6b] (2026-11-08T20:44:58Z)
- (ac 3) `python3 plugin/tests/run.py test_risk` → exit 0 · Ran 0 tests in 1.4s (0 jobs, 16 at a time; slowest: ; cpu 1.2 s); 18 more green in the cache / OK [ran] [tree 1bc42a6716fb] [world 3c28630d6b] (2026-11-08T20:44:58Z)
- `fm prove --infra` → exit 0 · pass     setup-plugins.sh [shellcheck] / infra: 5 passed, 0 failed, 0 unproven [ran] [tree 1bc42a6716fb] [world 3c28630d6b] (2026-11-08T20:44:58Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip b22449d54)` → as recorded before the merge, after lane tip b22449d54 [tree 1bc42a6716fb] (2026-11-08T20:44:58Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip b22449d54)` → as recorded before the merge, after lane tip b22449d54 [tree 1bc42a6716fb] (2026-11-08T20:44:58Z)
## Log
- 2026-11-07T22:45:49Z created
- 2026-11-07T22:46:01Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-3752.builder.md
- 2026-11-07T22:46:16Z focused
- 2026-11-07T22:46:16Z predicted from its closes: 4 min, 1 attempt(s)
- 2026-11-08T01:59:53Z merged worktree-agent-aaa2cfc84ac38990a in merge train
- 2026-11-08T02:11:35Z verified: the full suite is green on e956de971, which contains 6109c1c0f
- 2026-11-08T17:58:35Z close-prep: step 2/3 evidence rerun (test_risk, test_ui), Docs impact, fresh adversary audit
- 2026-11-08T20:45:10Z done
- 2026-11-08T20:45:17Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-aaa2cfc84ac38990a
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3222 [FEATURE L, done, 5 steps] Network and filesystem sandboxing as a Sampo feature: one sampo sandbox verb that turns… — lesson: running the whole suite inside the n…
- T-2807 [CLEAN M, done, 3 steps] The foreman-ui mod says Sampo on screen: pane, band, toasts, README and tools text (T-2742 step 5) — lesson: Merge overlapping renames by…
- T-3049 [FIX M, done, 3 steps] Weekly usage never leans this project: no economy mode, halved caps or paused subagents past 80% weekly — lesson: A per-project switch over…
- decision 2026-10-16: T-1080 self-approved under full autonomy: risk points from today's ledger (destructive guard blocks 1, failed closes 2) and today's Revert commits (…
## Close fields
CHANGELOG: The risk budget has an off switch only the user can set: /fm-risk off|on [here] in the Claude Code mod (typed by the user and written straight to disk, never by a tool call, so an agent still can't lift its own brake), globally or for one project; and a guard block the agent rewrites around no longer spends a point (T-3752)
TITLE: Risk budget off switch only the user sets (/fm-risk) (T-3752)
LESSON: A brake an agent works under needs an off switch only a person can reach: a typed slash command written to disk, never a verb the agent can call.
NUMBERS: none: no metric moves
DOCS: README.md (Risk budget off switch paragraph)
## Measurements
none: no metric moves
## Lessons
- A brake an agent works under needs an off switch only a person can reach: a typed slash command written to disk, never a verb the agent can call.
## Files touched
- plugin/tests/test_risk.py
- plugin/lib/sampo/risk.py
- plugin/lib/sampo/cli.py
- plugin/lib/fmguard.py
- plugin/lib/sampo/hooks.py
- plugin/lib/sampo/doctor.py
- plugin/lib/sampo/watch.py
- mods/foreman-ui/hooks/register.tsx
- mods/foreman-ui/types/index.d.ts
- mods/foreman-ui/tests/foreman-ui.test.tsx
- README.md
- plugin/lib/ui-demo.json
- plugin/tests/test_ui.py
- plugin/tests/test_ui_cache.py
- plugin/lib/sampo/shot.py
- plugin/tests/helpers.py
- plugin/tests/runcover.py
- plugin/tests/test_affected_rules.py
- plugin/tests/test_cli_speed.py
- plugin/tests/test_code.py
- plugin/tests/test_ecosystem.py
- plugin/tests/test_gate_friction.py
- plugin/tests/test_guard_cpu.py
- plugin/tests/test_helpers_env.py
- plugin/tests/test_outcomes.py
- plugin/tests/test_recall.py
- plugin/tests/test_run_cache.py
- plugin/tests/test_scene.py
