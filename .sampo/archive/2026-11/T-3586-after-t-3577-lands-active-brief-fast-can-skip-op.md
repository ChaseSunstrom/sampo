---
id: T-3586
type: PERFORMANCE
tier: M
status: done
priority: normal
scope: [CHANGELOG.md, .fm-scratch/**, .sampo/archive, .sampo/decisions.md, .sampo/fixes.md, .sampo/fleet, .sampo/fleet.md, .sampo/README.md, .sampo/research, .sampo/tasks, scripts/probe-plugin-rename.sh, plugin/lib/sampo/cli.py, plugin/lib/sampo/contract.py, plugin/lib/sampo/cost.py, plugin/lib/sampo/grants.py, plugin/lib/sampo/graph.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/ideas.py, plugin/lib/sampo/mcp.py, plugin/lib/sampo/night.py, plugin/lib/sampo/outcomes.py, plugin/lib/sampo/playbooks.py, plugin/lib/sampo/recall.py, plugin/lib/sampo/rune.py, plugin/tests/test_ledger_kinds_guard.py]
depends_on: []
source: discovered
created: 2026-11-07T03:07:54Z
updated: 2026-11-09T17:40:15Z
base: 509223c5aa8e2ed065a2cde80e671304482c41e4
base_tree: b64c0eadb800fa3f5dbc9023d53b4ebe77d5b8f3
predict_minutes: 6
predict_attempts: 1
plan0_at: 2026-11-07T10:55:19Z
plan0_scope: []
builder_returned: 2026-11-07T11:16:58Z
lane_stop: merged 2026-11-07T11:44:28Z
verified: ok
unproven: [meaning, perf-typed, typed]
---
# After T-3577 lands, active_brief_fast can skip open non-active briefs by T-3573's…
## Raw request
> PERFORMANCE: after T-3577 lands, active_brief_fast can skip open non-active briefs by T-3573's briefs-open.json keys directly (T-3573 widened briefs-closed.json to every non-active brief instead, leaving active_brief_fast's text untouched to avoid a merge clash); also move the ~40 ledger_tail(p, 3000-50000) readers that filter one or two kinds (cost.py, night.py, cli.py, outcomes.py, contract.py) to ledger_tail(p, n, kinds=...) or ledger_events(kinds), which T-3573 made cheap
## Interpretation
Reading 1 (chosen): pass kinds= to the ledger_tail readers that keep one or two event kinds (same last-n semantics, fewer lines decoded); active_brief_fast's skip by index keys already holds since T-3573 widened briefs-closed.json to every non-active brief, so part 1 is verify+measure. Reading 2 (ruled out): rewrite readers to ledger_events(kinds) over the whole history, because that changes which events are seen (n-window) and risks behaviour.
## Assumptions (confidence)
## Acceptance criteria
- [x] single-kind ledger readers pass kinds=; cost tests pass — verify with `python3 plugin/tests/test_cost.py`
- [x] native fast path still equals Python — verify with `python3 plugin/tests/test_fast_equiv.py`
## Non-goals
## Approach (options → choice → why)
1) kinds= on each single-kind ledger_tail call; likely outcome: identical results, less JSON decoding; fails if a reader also uses other kinds. 2) use what exists: ledger_events(kinds) over the whole history; likely outcome: wider window, behaviour change; fails if a report was meant to see only the last n. 3) do less: only cost.py; likely outcome: partial win; fails if other readers dominate. Choice 1 (85%): same semantics, mechanical, the filter stays in place as a guard.
## Risks and rollback
A reader that needs a second kind silently loses it: each edit kept the original event filter and I checked each loop body. Rollback: git revert.
## Execution prompt
## Steps
1. [x] Measure active_brief_fast and ledger readers before
2. [x] Add kinds= to single-kind ledger_tail readers
3. [x] Measure after; run tests
## Resume here
## Docs impact
none: internal reader change with no user-facing behaviour or documented interface
## Verification evidence
- (step 2) `python3 plugin/tests/test_fast_equiv.py` → exit 0 · Ran 15 tests in 35.743s / OK [ran] [tree dfe21ab972ac] [world 2f1906870a] (2026-11-07T10:57:45Z)
- `sampo check --affected (affected tests only): cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → ✗ exit 1 · 1 fail / Ran 180 tests across 6 files. [52.16s] [ran] [tree dfe21ab972ac] [world 2f1906870a] (2026-11-07T10:58:59Z)
- (step 3) `python3 plugin/tests/test_cost.py` → exit 0 · Ran 7 tests in 2.130s / OK [ran] [tree dfe21ab972ac] [world 2f1906870a] (2026-11-07T11:05:54Z)
- (step 3) `python3 plugin/tests/test_ledger_kinds_guard.py` → exit 0 · Ran 3 tests in 3.063s / OK [ran] [tree 96e311a40a93] [world 2f1906870a] (2026-11-07T11:11:07Z)
- (audit self) `builder lane reviewed by one fm-reviewer before merge; its should-level findings fixed by the builder in a further round and committed; merged diff re-read at merge` → no open findings [tree 6b52754c9c2b] (2026-11-07T17:22:06Z)
- `python3 plugin/tests/run.py test_ledger_kinds_guard` → ✗ exit 1 · ^^^^^^^^^^^^^^^^ / AttributeError: module 'sampo.core' has no attribute 'load_factor' (start tree + this task's tests) [ran] [tree 6b52754c9c2b] [world 2f1906870a] (2026-11-07T17:22:20Z)
- `python3 plugin/tests/run.py test_ledger_kinds_guard` → exit 0 · Ran 3 tests in 4.1s (1 jobs, 16 at a time; slowest: LedgerKindsGuard 3s) / OK [ran] [tree 6b52754c9c2b] [world 2f1906870a] (2026-11-07T17:22:20Z)
- (step 1) `builder's before run: ledger_tail over a 50k-line ledger, one kind, CPU-s per call (measure.py, before the kinds= change)` → 0.224 CPU-s per call before (0.060 after, step 3); 29 single-kind readers found [tree 5164b4270094] (2026-11-07T17:22:39Z)
- (audit intent) `Read merge 8c0737c (14 files) against both criteria: about 29 single-kind ledger_tail callers in cost.py, night.py, cli.py, recall.py, outcomes.py, contract.py and others pass kinds=, core.ledger_tail keeps last-n then filters by kind (same window, fewer lines decoded); test_ledger_kinds_guard.py is the new pin; part 1 (active_brief_fast skip) already held since T-3573, as the brief says` → no issues [tree 281b9f00f686] (2026-11-08T04:23:18Z)
- (audit edge) `Compared each changed call's kinds= tuple against the event names its loop body tests: catch_rates in cost.py reads prove, evidence and finish (fixed in 712f8b237 after the first cut dropped two), lane_merge and lane_rm for the lane loop, a model lookup using task_done data; core.ledger_tail's byte regex only pre-filters and the exact event check follows, so a kind name inside another field cannot leak in; test_ledger_kinds_guard.py walks the AST of every kinds= call against the event names tested in its function` → no issues [tree 281b9f00f686] (2026-11-08T04:23:18Z)
- (audit maintainer) `The new AST guard test (86 lines) fails if a later edit to a reader tests an event kind that its kinds= tuple omits, so the silent-drop mistake caught once is pinned; hooks.py's two callers are the only hot ones touched and keep their windows` → no issues [tree 281b9f00f686] (2026-11-08T04:23:18Z)
- (audit intent) `re-read git diff 8c0737cb8^1 8c0737cb8 (14 files: ~29 ledger_tail callers get kinds=, new AST guard test) against the brief; read core.ledger_tail (rx pre-filter then e.event in kinds on the last n lines)` → verified: kinds= selects the same rows as the old in-loop event test over the same n-line window, so results are unchanged and decoding is cheaper; each caller's kinds tuple covers the events its body tests (catch_rates prove/evidence/finish, lane_merge/lane_rm); no behaviour change [tree 2e10ced241f2] (2026-11-08T15:37:52Z)
- (audit edge) `walked each changed call vs its loop body's event names; read test_ledger_kinds_guard._problems logic (ast scope = enclosing loop/func, compares on e.get('event'))` → clean: no omitted kind found. Guard limit: it only sees literal string compares on event, so a kind tested via a variable or set would pass unflagged (acceptable, documented in the test) [tree 2e10ced241f2] (2026-11-08T15:37:53Z)
- (audit maintainer) `read test_ledger_kinds_guard.py (86 lines) and the shared kinds= idiom across night/recall/cost/cli/hooks` → clean: the mistake once caught (catch_rates dropping evidence/finish) is pinned by a guard test plus a behavioural catch_rates test; kinds tuple duplicates the in-body test but the guard keeps them in sync [tree 2e10ced241f2] (2026-11-08T15:37:53Z)
- (audit self) `read git diff 8c0737cb8^1 8c0737cb8 (14 lib files, ~29 ledger_tail callers, test_ledger_kinds_guard.py); ran test_ledger_kinds_guard once niced: OK` → no issues [tree 5c36e2e359fd] (2026-11-08T17:56:15Z)
- (audit edge) `compared each changed call's kinds= tuple against the event names its loop body tests (prove/evidence/finish, lane_merge/lane_rm, task_done, correction, first_brief, night_tick etc.); core.ledger_tail applies kinds inside the same n-line window, so window semantics are unchanged; the regex prefilter only widens, an exact event check follows` → clean: no caller loses a kind it reads [tree 5c36e2e359fd] (2026-11-08T17:56:15Z)
- (audit maintainer) `AST guard test fails if a reader's kinds= omits an event name its loop uses; kinds= idiom is uniform across callers and documented in core.ledger_tail docstring` → clean [tree 5c36e2e359fd] (2026-11-08T17:56:15Z)
- (audit intent) `re-read git diff 8c0737cb8^1 8c0737cb8: about 29 single-kind ledger_tail readers pass kinds= and an AST guard test pins it; criteria covered` → verified [tree 5c36e2e359fd] (2026-11-08T17:57:30Z)
- (audit adversary) `read its merged diff (8c0737cb8, 14 files): the flagged test_ledger_kinds_guard.py is an ast-only static check of sampo's own modules (reads files under plugin/lib/sampo, parses, never executes or imports them); the lib edits only widen ledger_tail kinds tuples; tried a hostile module text in my head: ast.parse on a file it can't parse raises in the test, failing loudly rather than passing` → held: no executable or network path added [tree 057f9295ed83] (2026-11-09T10:04:28Z)
- (ac 1) `python3 plugin/tests/test_cost.py` → exit 0 · Ran 9 tests in 0.755s / OK [ran] [tree 59ef86396f2f] [world 3c28630d6b] (2026-11-09T17:37:36Z)
- (ac 2) `python3 plugin/tests/test_fast_equiv.py` → exit 0 · Ran 15 tests in 6.454s / OK [ran] [tree 59ef86396f2f] [world 3c28630d6b] (2026-11-09T17:37:36Z)
- `fm prove --infra` → exit 0 · pass     setup-plugins.sh [shellcheck] / infra: 5 passed, 0 failed, 0 unproven [ran] [tree 59ef86396f2f] [world 3c28630d6b] (2026-11-09T17:37:36Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip dc239e506)` → as recorded before the merge, after lane tip dc239e506 [tree 59ef86396f2f] (2026-11-09T17:37:36Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip dc239e506)` → as recorded before the merge, after lane tip dc239e506 [tree 59ef86396f2f] (2026-11-09T17:37:36Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip dc239e506)` → as recorded before the merge, after lane tip dc239e506 [tree 59ef86396f2f] (2026-11-09T17:37:36Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip dc239e506)` → as recorded before the merge, after lane tip dc239e506 [tree 59ef86396f2f] (2026-11-09T17:37:36Z)
## Log
- 2026-11-07T03:07:54Z created
- 2026-11-07T10:55:08Z set approved=True
- 2026-11-07T10:55:15Z planned: it has criteria and steps
- 2026-11-07T10:55:16Z set approved=True
- 2026-11-07T10:55:19Z focused
- 2026-11-07T10:55:19Z predicted from its closes: 6 min, 1 attempt(s)
- 2026-11-07T11:44:28Z merged worktree-agent-a48d7f3424df2e0ae in merge train
- 2026-11-07T17:22:06Z set scope=['CHANGELOG.md', '.fm-scratch/**', '.sampo/archive', '.sampo/decisions.md', '.sampo/fixes.md', '.sampo/fleet', '.sampo/fleet.md', '.sampo/README.md', '.sampo/research', '.sampo/tasks', 'scripts/probe-plugin-rename.sh', 'plugin/lib/sampo/cli.py', 'plugin/lib/sampo/contract.py', 'plugin/lib/sampo/cost.py', 'plugin/lib/sampo/grants.py', 'plugin/lib/sampo/graph.py', 'plugin/lib/sampo/hooks.py', 'plugin/lib/sampo/ideas.py', 'plugin/lib/sampo/mcp.py', 'plugin/lib/sampo/night.py', 'plugin/lib/sampo/outcomes.py', 'plugin/lib/sampo/playbooks.py', 'plugin/lib/sampo/recall.py', 'plugin/lib/sampo/rune.py', 'plugin/tests/test_ledger_kinds_guard.py']
- 2026-11-07T17:22:06Z scope: widened at merge to the reviewed lane's own diff (8c0737cb8), the CHANGELOG line this close adds, the builder's gitignored .fm-scratch files, and .sampo/** (the sync mirror moved from .foreman/ in 63f19d902), and scripts/probe-plugin-rename.sh (an untracked stray copy T-3549 removed between closes; a base taken before that counts its removal)
- 2026-11-08T17:56:15Z close-prep: fresh self + edge + maintainer audits on current tree; guard test green
- 2026-11-08T20:21:34Z land: close refused: T-3586 not finished, nothing ran:; audit missing: adversary or edge or maintainer or operator (files changed since the audit; re-audit) (security-sensitive: plugin/tests/test_ledger_kinds_guard.py); record it in this close: --lens "adversary: <what you tried and what held>"; audit missing: adversary (security-sensitive: plugin/tests/test_ledger_kinds_guard.py); record it in this close: --lens "ad… @ 1f269614eae8 dc239e506
- 2026-11-09T02:56:56Z land: close refused: T-3586 not finished, nothing ran:; audit missing: adversary or edge or maintainer or operator (files changed since the audit; re-audit) (security-sensitive: plugin/tests/test_ledger_kinds_guard.py); record it in this close: --lens "adversary: <what you tried and what held>"; audit missing: adversary (security-sensitive: plugin/tests/test_ledger_kinds_guard.py); record it in this close: --lens "ad… @ 1f269614eae8 dc239e506
- 2026-11-09T09:19:51Z land: close refused: T-3586 not finished, nothing ran:; audit missing: adversary or edge or maintainer or operator (files changed since the audit; re-audit) (security-sensitive: plugin/tests/test_ledger_kinds_guard.py); record it in this close: --lens "adversary: <what you tried and what held>"; audit missing: adversary (security-sensitive: plugin/tests/test_ledger_kinds_guard.py); record it in this close: --lens "ad… @ 1f269614eae8 dc239e506
- 2026-11-09T15:41:29Z land: close refused: T-3586: the newest full sampo check on this tree failed (fm doctor): fix it and run sampo check again before closing; its lane is kept @ 008e0f54701e dc239e506
- 2026-11-09T17:40:05Z done
- 2026-11-09T17:40:15Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a48d7f3424df2e0ae
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-2915 [FEATURE M, done, 4 steps] MASTER.md opens whole in one Read: each over-long section moves to docs/map shards, MASTER.md keeps a one-line-per-entry index with lin…
- T-2610 [FIX M, done, 3 steps] Calibration reads compare like with like: a close or a task or choice bet counts once its 30-day window finished — lesson: When one read of…
- T-3573 [PERFORMANCE M, active, 4 steps] A state index so reads stop re-parsing everything: sampo next reads ~2,345 brief files…
- decision 2026-10-31: [costly] Tower filing waits for the user's call on the cold-read rule: Missions 5-8's files and the Mission 3-4 critiques stay unfiled after 4-12 pu…
- similar finished tasks took 3–4 steps
## Close fields
CHANGELOG: Sampo's cost, night, outcomes and recall reports read only the ledger events they use, so a report over a 50,000-line ledger costs about a quarter of the CPU it did. (T-3586)
TITLE: Single-kind ledger readers pass kinds= to decode fewer lines (T-3586)
LESSON: When narrowing a reader to fewer event kinds, check every kind its loop body tests for, and pin it with an AST test: the first cut silently dropped evidence and finish events from catch_rates.
NUMBERS: ledger_tail over a 50,000-line ledger, one kind, CPU seconds per call: 0.224 → 0.060 (builder's measure.py before and after the kinds= change; 29 single-kind readers found)
DOCS: none: internal reader change with no user-facing behaviour or documented interface
## Measurements
ledger_tail over a 50,000-line ledger, one kind, CPU seconds per call: 0.224 → 0.060 (builder's measure.py before and after the kinds= change; 29 single-kind readers found)
## Lessons
- When narrowing a reader to fewer event kinds, check every kind its loop body tests for, and pin it with an AST test: the first cut silently dropped evidence and finish events from catch_rates.
## Files touched
- .fm-scratch/bench.py
- .fm-scratch/edits.json
- plugin/lib/sampo/cli.py
- plugin/lib/sampo/contract.py
- plugin/lib/sampo/cost.py
- plugin/lib/sampo/grants.py
- plugin/lib/sampo/graph.py
- plugin/lib/sampo/hooks.py
- plugin/lib/sampo/ideas.py
- plugin/lib/sampo/lanes.py
- plugin/lib/sampo/mcp.py
- plugin/lib/sampo/night.py
- plugin/lib/sampo/outcomes.py
- plugin/lib/sampo/playbooks.py
- plugin/lib/sampo/recall.py
- plugin/lib/sampo/rune.py
- plugin/tests/test_ledger_kinds_guard.py
