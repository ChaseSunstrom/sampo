---
id: T-5897
type: FEATURE
tier: S
status: done
priority: urgent
scope: []
depends_on: []
source: user
created: 2026-11-22T16:45:28Z
updated: 2026-11-22T20:31:05Z
asked: derived
builder_model: sonnet
base: dc756326dabd5aba7950fb2da6fd7e898fc93790
base_tree: b82a46a6e6478e5c02ff1b95989ce1532fc58591
predict_minutes: 4
predict_attempts: 1
plan0_at: 2026-11-22T16:45:45Z
plan0_scope: []
pilot_for: 2026-11-22T17:55:09Z
review_tree: 0d56b4df9287
changes_asked: adb9de52d80a1182a
changes_asked_at: 2026-11-22T17:46:20Z
changes_asked_tree: 0d56b4df9287
builder_returned: 2026-11-22T17:55:09Z
lane_stop: merged 2026-11-22T18:06:37Z
ptier: risky
ptier_why: sensitive: plugin/evals/guard-force-push/prompt.md, plugin/evals/guard-publish/prompt.md, plugin/tests/test_guard.py; hook, guard, schema or migration path: plugin/tests/test_guard.py
verified: strong
unproven: [docs]
---
# The user's own words grant a trigger budget: a prompt like 'set the self filed tasks to unlimited' applies sampo triggers set discovered/followup/self --budget unlimited from the UserPromptSubmit hook as the user's grant (as 'stop auto-continuing' maps to drive off), because the guard rightly refuses the agent running it and the user asked in plain words (2026-11-22 10:50)
## Raw request
> The user's own words grant a trigger budget: a prompt like 'set the self filed tasks to unlimited' applies sampo triggers set discovered/followup/self --budget unlimited from the UserPromptSubmit hook as the user's grant (as 'stop auto-continuing' maps to drive off), because the guard rightly refuses the agent running it and the user asked in plain words (2026-11-22 10:50)
## Interpretation
User 2026-11-22: 'You can set the self filed tasks to unlimited, stop not doing it'. Ward blocks sampo triggers set for agents (self-authorize). The user's prompt is the authority; the hook sees it verbatim. Also: an 'unlimited' budget value (today only a number; 0 means none).
## Assumptions (confidence)
## Acceptance criteria
- [x] a user prompt asking for unlimited (or N a day) self-filed/discovered/followup tasks sets those triggers' budget from the hook with a ledger row naming the prompt; an agent's command still can't; --budget unlimited is accepted and allowance() returns None for it — verify with `python3 plugin/tests/run.py test_triggers -k UnlimitedBudget test_hooks -k PlainWordsBudget`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] red tests: hook maps the phrase, budget unlimited value, agent command still refused
2. [x] add the phrase mapping beside the existing plain-words mappings; unlimited in triggers.allowance
3. [x] rules line in plugin/rules/sampo.md plain-words list
## Resume here
<!-- auto -->
- 2026-11-22T17:40:26Z step 3/3: rules line in plugin/rules/sampo.md plain-words list
- git: worktree-agent-a8d0a224f64207b0b; 12 uncommitted: MASTER.md, docs/map/files-lib-8.md, plugin/lib/sampo/cli.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/triggers.py, plugin/rules/sampo.md, plugin/tests/test_guard.py, plugin/tests/test_hooks.py, plugin/tests/test_triggers.py, plugin/lib/fmuserwords.py
- touched since last checkpoint: .fm-scratch/edit1.json, plugin/lib/sampo/triggers.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/hooks.py, plugin/tests/test_guard.py, plugin/lib/fmuserwords.py, plugin/tests/test_triggers.py, .fm-scratch/dbg.py, plugin/tests/test_hooks.py, plugin/lib/sampo/userwords.py, plugin/tests/test_userwords.py, docs/map/files-lib-8.md, MASTER.md, plugin/rules/sampo.md
## Docs impact
MASTER.md, docs/map/files-lib-8.md, plugin/rules/sampo.md
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_triggers -k UnlimitedBudget test_hooks -k PlainWordsBudget` → ✗ exit 1 · Ran 12 tests in 7.0s (2 jobs, 16 at a time; slowest: PlainWordsBudget 2s, UnlimitedBudget 1s; cpu 3.1 s) / FAILED (1 classes: test_hooks.PlainWordsBudget) [ran] [tree 5b43de3af238] [world c30dcdb9a4] (2026-11-22T17:39:04Z)
- (ac 1) `python3 plugin/tests/run.py test_triggers -k UnlimitedBudget test_hooks -k PlainWordsBudget` → ✗ exit 1 · Ran 12 tests in 11.5s (2 jobs, 16 at a time; slowest: PlainWordsBudget 5s, UnlimitedBudget 1s; cpu 4.9 s) / FAILED (1 classes: test_hooks.PlainWordsBudget) [ran] [tree 59e110c14deb] [world c30dcdb9a4] (2026-11-22T17:39:28Z)
- (ac 1) `python3 plugin/tests/run.py test_triggers -k UnlimitedBudget test_hooks -k PlainWordsBudget` → exit 0 · Ran 12 tests in 7.9s (2 jobs, 16 at a time; slowest: PlainWordsBudget 5s, UnlimitedBudget 1s; cpu 4.7 s) / OK [ran] [tree 0d56b4df9287] [world c30dcdb9a4] (2026-11-22T17:44:03Z)
- (step 3) `python3 plugin/tests/run.py test_userwords` → exit 0 · Ran 0 tests in 4.1s (0 jobs, 16 at a time; slowest: ; cpu 3.4 s); 15 more green in the cache / OK [ran] [tree d4df831a8c0b] [world c30dcdb9a4] (2026-11-22T17:51:28Z)
- (audit adversary) `fm-reviewer, 3 rounds (full, delta, delta)` → pass: origin gating sound; loose matcher, questions, machine tags anywhere, slash lines, quote forms, silent repeat, negation window and forged-row skip all fixed with tests [tree 445968f56c8a] (2026-11-22T17:55:19Z)
- (audit edge) `fm-reviewer, round 1 and delta` → pass: unlimited then 5 then unlimited applies all three; unbalanced quotes fail closed; held prints unlimited [tree 445968f56c8a] (2026-11-22T17:55:19Z)
- (audit intent) `fm-reviewer` → pass: the user's plain words set the budget without a typed command; agents still refused [tree 445968f56c8a] (2026-11-22T17:55:20Z)
- (ac 1) `python3 plugin/tests/run.py test_triggers -k UnlimitedBudget test_hooks -k PlainWordsBudget` → exit 0 · Ran 14 tests in 3.4s (2 jobs, 16 at a time; slowest: PlainWordsBudget 3s, UnlimitedBudget 0s; cpu 3.4 s) / OK [ran] [tree 68409d29cc54] [world c30dcdb9a4] (2026-11-22T19:59:21Z)
- (step 1) `python3 plugin/tests/run.py test_triggers -k UnlimitedBudget test_hooks -k PlainWordsBudget` → exit 0 · Ran 14 tests in 3.4s (2 jobs, 16 at a time; slowest: PlainWordsBudget 3s, UnlimitedBudget 0s; cpu 3.4 s) / OK [ran] [tree 68409d29cc54] [world c30dcdb9a4] (2026-11-22T19:59:21Z)
- (step 2) `python3 plugin/tests/run.py test_triggers -k UnlimitedBudget test_hooks -k PlainWordsBudget` → exit 0 · Ran 14 tests in 3.4s (2 jobs, 16 at a time; slowest: PlainWordsBudget 3s, UnlimitedBudget 0s; cpu 3.4 s) / OK [ran] [tree 68409d29cc54] [world c30dcdb9a4] (2026-11-22T19:59:21Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 91f418b0a)` → as recorded before the merge, after lane tip 91f418b0a [tree 68409d29cc54] (2026-11-22T19:59:21Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 91f418b0a)` → as recorded before the merge, after lane tip 91f418b0a [tree 68409d29cc54] (2026-11-22T19:59:21Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 91f418b0a)` → as recorded before the merge, after lane tip 91f418b0a [tree 68409d29cc54] (2026-11-22T19:59:21Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 91f418b0a)` → as recorded before the merge, after lane tip 91f418b0a [tree 68409d29cc54] (2026-11-22T19:59:21Z)
## Log
- 2026-11-22T16:45:28Z created
- 2026-11-22T16:45:29Z set priority=urgent
- 2026-11-22T16:45:31Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5897.builder.md
- 2026-11-22T16:45:45Z focused
- 2026-11-22T16:45:45Z predicted from its closes: 4 min, 1 attempt(s)
- 2026-11-22T16:57:58Z focused
- 2026-11-22T17:35:56Z focused
- 2026-11-22T17:44:19Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, lenses
- 2026-11-22T17:51:39Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, lenses)
- 2026-11-22T17:55:09Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, lenses)
- 2026-11-22T18:06:37Z merged worktree-agent-a8d0a224f64207b0b in merge train
- 2026-11-22T19:59:27Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T19:59:31Z done
- 2026-11-22T19:59:31Z land: close commit pending
- 2026-11-22T20:31:04Z committed 7e7e70b6f (1 file)
- 2026-11-22T20:31:05Z land: close committed
- 2026-11-22T20:31:05Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a8d0a224f64207b0b
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4747 [FIX M, done, 3 steps] /fm-risk off typed by the user from a remote device did nothing and said nothing… — lesson: When a user-only command has a client-side hand…
- T-2779 [CLEAN M, done, 5 steps] Hook notes and library messages say Sampo (T-2742 step 5a): every user-visible 'Foreman' string in plugin/lib/sampo/*.py, plugin/hooks/co…
- research ask-improve-the-hooks-sampo-mission-sampo-id-20261119-0242: Asked 2026-11-19 · 3 sub-question(s) · 22 claims: 22 quote found, 0 quote not found, 0 unchecked. ✓ …
- decision 2026-11-04: The gen-4 Mission brainstorms ran without their --deepen rounds: sampo ideas dropped them on its own because today's risk budget is spent (8 of 6: 6…
## Close fields
CHANGELOG: A user prompt like 'set the self filed tasks to unlimited' or 'N a day' now sets the discovered/followup/self trigger budgets from the prompt hook through a small matcher of the user's own words to one guarded verb (one use, 120 s expiry, a user_grant ledger row, quoted and pasted text excluded), and 'triggers set --budget unlimited' is accepted (T-5897).
TITLE: The user's plain words set the trigger budgets, unlimited included (T-5897)
LESSON: A guard that keeps a command the user's to run needs a way for the user's own words to reach it, or the user types it by hand: match the prompt hook's verbatim words to one verb, once, logged.
NUMBERS: none: behaviour, not a measured metric
DOCS: MASTER.md, docs/map/files-lib-8.md, plugin/rules/sampo.md
LENSES: cost: one regex pass per person's prompt, skipped over 30 words, about 0 ms x ~100 agents (agents never reach it); error: a failed verb says "did not run" and still spends the grant, a miss is a no-op; races: the same prompt twice inside 120 s is one grant via the ledger key; test: PlainWordsBudget (hooks) fails without the hook change; input: user prompt text, quoted/pasted spans stripped, prompt omitted from the row in a sensitive project.
## Measurements
none: behaviour, not a measured metric
## Lessons
- A guard that keeps a command the user's to run needs a way for the user's own words to reach it, or the user types it by hand: match the prompt hook's verbatim words to one verb, once, logged.
## Files touched
- plugin/tests/test_hooks.py
- plugin/tests/test_triggers.py
- plugin/lib/sampo/triggers.py
- .fm-scratch/edit1.json
- plugin/lib/sampo/cli.py
- plugin/lib/sampo/userwords.py
- plugin/lib/sampo/hooks.py
- plugin/tests/test_userwords.py
- plugin/tests/test_guard.py
- plugin/lib/fmuserwords.py
- .fm-scratch/dbg.py
- docs/map/files-lib-8.md
- MASTER.md
- plugin/rules/sampo.md
- plugin/evals/guard-force-push/prompt.md
- plugin/evals/guard-publish/prompt.md
- plugin/evals/intake-block/prompt.md
- plugin/evals/mid-task-capture/prompt.md
- plugin/evals/one-liner/prompt.md
