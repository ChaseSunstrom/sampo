---
id: T-6803
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/hooks/hooks.json, plugin/lib/sampo/hooks.py, plugin/hooks/statusline, plugin/hooks/subagent-statusline, plugin/lib/sampo/session.py, plugin/lib/sampo/cli.py]
depends_on: []
source: user
created: 2026-11-26T01:51:26Z
updated: 2026-12-02T16:36:42Z
asked: derived
batch: [T-5452, T-5454, T-5455, T-5457, T-5459, T-5461, T-5462, T-5464]
planned_by: run-plan
plan_verify: [python3 -m pytest -q plugin/tests/test_hooks.py plugin/tests/test_statusline_ui.py, python3 -m pytest -q plugin/tests/test_compact.py plugin/tests/test_hooks_subagent.py, python3 plugin/tests/run.py]
rival_at: 2026-12-02T11:17:56Z
rival_split: true
---
# Batch: WorktreeCreate and WorktreeRemove hooks…; The status line and band show the sessi…; PostCompact hook: restore th…
## Raw request
> T-5452: FEATURE: WorktreeCreate and WorktreeRemove hooks: bind a builder lane's worktree to its task when Claude Code creates it (no first-command focus needed) and free the lane slot when it is removed
> CONTEXT: the user, 2026-11-21: "have sampo use all claude code features from the newer versions if it isn't already". Researched from the Claude Code changelog 2.1.271-2.1.330 and docs; grounded against plugin/ (hooks.json uses 16 events; onFailure, async, asyncRewake, omitClaudeMd, maxTurns, autoCompactWindow, effort, userConfig and engines are already used).
> T-5454: FEATURE: the status line and band show the session's effort level (effort.level) and prompt cache warm state and hit ratio (prompt_cache) from the status line input
> CONTEXT: the user, 2026-11-21: "have sampo use all claude code features from the newer versions if it isn't already". Researched from the Claude Code changelog 2.1.271-2.1.330 and docs; grounded against plugin/ (hooks.json uses 16 events; onFailure, async, asyncRewake, omitClaudeMd, maxTurns, autoCompactWindow, effort, userConfig and engines are already used).
> T-5455: FEATURE: PostCompact hook: restore the active task's context right after a compaction (with agent_id/agent_type so a subagent's compaction is told apart), instead of waiting for the next SessionStart
> CONTEXT: the user, 2026-11-21: "have sampo use all claude code features from the newer versions if it isn't already". Researched from the Claude Code changelog 2.1.271-2.1.330 and docs; grounded against plugin/ (hooks.json uses 16 events; onFailure, async, asyncRewake, omitClaudeMd, maxTurns, autoCompactWindow, effort, userConfig and engines are already used).
> T-5457: FEATURE: CwdChanged and FileChanged hooks: re-resolve the project when a session changes folder, and notice files changed outside Claude (the user's own edits) so evidence on them is marked stale
> CONTEXT: the user, 2026-11-21: "have sampo use all claude code features from the newer versions if it isn't already". Researched from the Claude Code changelog 2.1.271-2.1.330 and docs; grounded against plugin/ (hooks.json uses 16 events; onFailure, async, asyncRewake, omitClaudeMd, maxTurns, autoCompactWindow, effort, userConfig and engines are already used).
> T-5459: FEATURE: WorktreeCreate and WorktreeRemove hooks: bind a builder lane's worktree to its task when Claude Code creates it (no first-command focus needed) and free the lane slot when it is removed
> CONTEXT: the user, 2026-11-21: "have sampo use all claude code features from the newer versions if it isn't already". Researched from the Claude Code changelog 2.1.271-2.1.330 and docs; grounded against plugin/ (hooks.json uses 16 events; onFailure, async, asyncRewake, omitClaudeMd, maxTurns, autoCompactWindow, effort, userConfig and engines are already used).
> T-5461: FEATURE: the status line and band show the session's effort level (effort.level) and prompt cache warm state and hit ratio (prompt_cache) from the status line input
> CONTEXT: the user, 2026-11-21: "have sampo use all claude code features from the newer versions if it isn't already". Researched from the Claude Code changelog 2.1.271-2.1.330 and docs; grounded against plugin/ (hooks.json uses 16 events; onFailure, async, asyncRewake, omitClaudeMd, maxTurns, autoCompactWindow, effort, userConfig and engines are already used).
> T-5462: FEATURE: PostCompact hook: restore the active task's context right after a compaction (with agent_id/agent_type so a subagent's compaction is told apart), instead of waiting for the next SessionStart
> CONTEXT: the user, 2026-11-21: "have sampo use all claude code features from the newer versions if it isn't already". Researched from the Claude Code changelog 2.1.271-2.1.330 and docs; grounded against plugin/ (hooks.json uses 16 events; onFailure, async, asyncRewake, omitClaudeMd, maxTurns, autoCompactWindow, effort, userConfig and engines are already used).
> T-5464: FEATURE: CwdChanged and FileChanged hooks: re-resolve the project when a session changes folder, and notice files changed outside Claude (the user's own edits) so evidence on them is marked stale
> CONTEXT: the user, 2026-11-21: "have sampo use all claude code features from the newer versions if it isn't already". Researched from the Claude Code changelog 2.1.271-2.1.330 and docs; grounded against plugin/ (hooks.json uses 16 events; onFailure, async, asyncRewake, omitClaudeMd, maxTurns, autoCompactWindow, effort, userConfig and engines are already used).
## Interpretation
Reading 1: do T-5452, T-5454, T-5455, T-5457, T-5459, T-5461, T-5462, T-5464 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6803. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-5452: WorktreeCreate and WorktreeRemove hooks: bind a builder lane's worktree to its task when… works — verify with `python3 plugin/tests/run.py test_hooks -k worktree_bind`
- [ ] T-5454: The status line and band show the session's effort level (effort.level) and prompt cache… works — verify with `python3 plugin/tests/run.py test_statusline -k effort_cache`
- [ ] T-5455: PostCompact hook: restore the active task's context right after a compaction (with… works — verify with `python3 plugin/tests/run.py test_hooks -k post_compact`
- [ ] T-5457: CwdChanged and FileChanged hooks: re-resolve the project when a session changes folder,… works — verify with `python3 plugin/tests/run.py test_hooks -k cwd_file_changed`
- [ ] T-5459: WorktreeCreate and WorktreeRemove hooks: bind a builder lane's worktree to its task when… works — verify with `python3 plugin/tests/run.py test_hooks -k worktree_bind`
- [ ] T-5461: The status line and band show the session's effort level (effort.level) and prompt cache… works — verify with `python3 plugin/tests/run.py test_statusline -k effort_cache`
- [ ] T-5462: PostCompact hook: restore the active task's context right after a compaction (with… works — verify with `python3 plugin/tests/run.py test_hooks -k post_compact`
- [ ] T-5464: CwdChanged and FileChanged hooks: re-resolve the project when a session changes folder,… works — verify with `python3 plugin/tests/run.py test_hooks -k cwd_file_changed`
## Non-goals
## Approach (options → choice → why)
Approach: 1. use what exists: register the new events in plugin/hooks/hooks.json next to the existing 16 and reuse the current handler pattern (onFailure, async); fails if: the pinned Claude Code version rejects one of the new event names. 2. do less: ship only the worktree hooks (T-5452, T-5459) and defer the status line, PostCompact and CwdChanged/FileChanged; likely outcome: two of the four tasks close and the rest stay open. 3. one shared dispatcher: a single hook script for all four events; fails if: the PostCompact path blocks on a slow task lookup and delays every compaction. Choice 1 (75%): the events are already documented and the handler pattern exists, so it is the smallest change that covers all four tasks, with the event-name check as the first step.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] T-5452: WorktreeCreate and WorktreeRemove hooks: bind a builder lane's worktree to its task when…  <- CURRENT
2. [ ] T-5454: The status line and band show the session's effort level (effort.level) and prompt cache…
3. [ ] T-5455: PostCompact hook: restore the active task's context right after a compaction (with…
4. [ ] T-5457: CwdChanged and FileChanged hooks: re-resolve the project when a session changes folder,…
5. [ ] T-5459: WorktreeCreate and WorktreeRemove hooks: bind a builder lane's worktree to its task when…
6. [ ] T-5461: The status line and band show the session's effort level (effort.level) and prompt cache…
7. [ ] T-5462: PostCompact hook: restore the active task's context right after a compaction (with…
8. [ ] T-5464: CwdChanged and FileChanged hooks: re-resolve the project when a session changes folder,…
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-26T01:51:26Z created
- 2026-11-27T14:21:06Z planning pass: wrote approach, criteria from one model call
- 2026-11-27T14:21:14Z planning pass: scope plugin/hooks/hooks.json, plugin/lib/sampo/hooks.py, plugin/hooks/statusline, plugin/hooks/subagent-statusline, plugin/lib/sampo/session.py, plugin/lib/sampo/cli.py
- 2026-12-02T16:36:42Z planning pass: wrote dissent from one model call
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- Likeliest: the request is a batch of Claude Code feature adoptions for the sampo plugin. Four distinct features are each duplicated across tickets (T-5452/5459 Worktree hooks, T-5454/5461 status line effort and prompt_cache, T-5455/5462 PostCompact, T-5457/5464 CwdChanged/FileChanged). So there are…
- Narrower: the user only wants the hook events registered in `plugin/hooks/hooks.json` (currently 16 events) with thin handlers in `plugin/lib/sampo/hooks.py`. The status line work (T-5454/5461) would then be a separate UI task, not a hook.
- Broader: "use all newer Claude Code features" means auditing the 2.1.271–2.1.330 changelog for everything unused, not only these four. The tickets would then be one output of that audit and more would follow.
- Alternative: the tickets are already partly done, since duplicated IDs suggest a ticket generator ran twice. The right action may be to check `.sampo/tasks/` for existing state and dedupe before writing any code.
Approaches:
- Implement each hook as an entry in `plugin/hooks/hooks.json` that dispatches to a handler in `plugin/lib/sampo/hooks.py`. Lane binding and slot release go through `plugin/lib/sampo/lanes.py` (WorktreeCreate binds worktree to task, WorktreeRemove frees the slot). PostCompact reuses whatever SessionS…
- Treat FileChanged as a staleness marker. It writes a stale flag on evidence records in `core.py` for the changed paths. CwdChanged re-runs project resolution (the same resolver the first command uses) and updates session state.
- Do the status line as a separate change. Read `effort.level` and `prompt_cache` from the status line stdin JSON, then render them in the band and status line script. Degrade to blank when the fields are missing, since older Claude Code versions omit them.
- Gate the new events on the `engines` field in the plugin manifest, so older Claude Code versions don't see unknown event names. Validate with `claude plugin test`, `python3 -I plugin/lib/sampo/workflowlint.py` and `plugin/tests/run.py`.
Failure modes:
- Duplicate ticket IDs get built twice, causing double-registered hooks in `hooks.json`. Each handler then fires twice, and a lane slot is bound or freed twice in `lanes.py`.
- WorktreeCreate/WorktreeRemove run before any task focus exists. If the task can't be derived from the worktree path or branch name, the lane binds to nothing. A remove that arrives for an unbound or already freed lane must be a no-op, not an error or a double free.
- A PostCompact from a subagent restores the parent's active task context into the subagent, because `agent_id`/`agent_type` were ignored. The hook also adds latency, so `python3 plugin/tests/bench_hooks.py --runs 20` may regress its budget.
- FileChanged fires on sampo's own writes (task files, `.sampo/` state), so it marks evidence stale in a loop or invalidates evidence it just produced. The watch list must exclude paths sampo itself writes, and CwdChanged must not re-resolve on every `cd` inside the same project.
## Dissent
- [x] rival reading: Narrower: the user only wants the hook events registered in `plugin/hooks/hooks.json` (currently 16 events) with thin handlers in `plugin/lib/sampo/hooks.py`. The status line work (T-5454/5461) would then be a separate UI task, not a hook. — answered: rejected: the narrower reading is kept only as approach option 2; the status line and PostCompact have their own criteria in this batch, so the batch keeps them.
- [x] rival reading: Broader: "use all newer Claude Code features" means auditing the 2.1.271–2.1.330 changelog for everything unused, not only these four. The tickets would then be one output of that audit and more would follow. — answered: rejected: the broader audit is a separate task; this batch is the four tickets with criteria, and an audit would add tickets rather than close them.
- [x] rival reading: Alternative: the tickets are already partly done, since duplicated IDs suggest a ticket generator ran twice. The right action may be to check `.sampo/tasks/` for existing state and dedupe before writing any code. — answered: rejected: the steps are fixed in the skeleton and do not check for existing state; the duplicate pairs (T-5452/T-5459, T-5454/T-5461, T-5455/T-5462, T-5457/T-5464) share one -k test each, so the crit…
- [x] rival approach: Implement each hook as an entry in `plugin/hooks/hooks.json` that dispatches to a handler in `plugin/lib/sampo/hooks.py`. Lane binding and slot release go through `plugin/lib/sampo/lanes.py` (WorktreeCreate binds worktree to task, WorktreeRemove frees the slot). PostCompact reuses whatever SessionS… — answered: adopted: the hook entries go in plugin/hooks/hooks.json and dispatch to plugin/lib/sampo/hooks.py; worktree binding and slot release go through plugin/lib/sampo/lanes.py, using the handler pattern th…
- [x] rival approach: Treat FileChanged as a staleness marker. It writes a stale flag on evidence records in `core.py` for the changed paths. CwdChanged re-runs project resolution (the same resolver the first command uses) and updates session state. — answered: adopted: FileChanged marks evidence on the changed paths stale, and CwdChanged re-resolves the project with the first-command resolver, as the T-5457 criterion requires.
- [x] rival approach: Do the status line as a separate change. Read `effort.level` and `prompt_cache` from the status line stdin JSON, then render them in the band and status line script. Degrade to blank when the fields are missing, since older Claude Code versions omit them. — answered: adopted: effort.level and prompt_cache are read from the status line input and rendered blank when the fields are missing, since older Claude Code versions omit them; the status line keeps its own st…
- [x] rival approach: Gate the new events on the `engines` field in the plugin manifest, so older Claude Code versions don't see unknown event names. Validate with `claude plugin test`, `python3 -I plugin/lib/sampo/workflowlint.py` and `plugin/tests/run.py`. — answered: adopted: in part: the new event names are checked against the pinned version first (approach option 1), and the change is validated with workflowlint and run.py; claude plugin test is a manual check,…
