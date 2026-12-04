---
id: T-6182
type: CLEAN
tier: S
status: done
priority: normal
scope: [plugin/lib/sampo/big.py, plugin/tests/test_outline_first.py, plugin/lib/sampo/hooks.py, plugin/tests/test_hooks.py, plugin/tests/test_fast_equiv.py, plugin/native/crates/sampo-fast/src/main.rs]
depends_on: []
source: discovered
created: 2026-11-23T04:46:00Z
updated: 2026-11-30T03:59:42Z
asked: derived
plan_verify: [python3 -m pytest plugin/tests/test_outline_first.py -q, python3 -m pytest plugin/tests/test_big_read.py -q]
lane_branch: foreman/T-6182
base: 6f55c5dc8d03391ed7d3937f493c0e0f3f4c31e9
base_tree: 40241e8bdea4b167c66d385514260ba4efbcd962
predict_minutes: 13
predict_attempts: 1
plan0_at: 2026-11-30T00:05:08Z
plan0_scope: [plugin/lib/sampo/big.py, plugin/tests/test_outline_first.py]
builder_model: haiku
ptier: small
ptier_why: claimed S
verified: ok
builder_returned: 2026-11-30T00:43:27Z
returned_tip: 3e3ea2dc2f05f06bb987e7596a67e415582b2960
review_tree: eb0129c4bbe3
deferred_to: T-8482
deferred_tree: eb0129c4bbe3
reviewed_tip: cde6f60eb50bc3fda789a334576ffad2649dd3e5
accepted_tip: cde6f60eb50bc3fda789a334576ffad2649dd3e5
accepted_at: 1796000107.6
pilot_outcome: accepted
pilot_reason: 
lane_stop: refused 2026-11-30T03:29:52Z
lane_stop_tip: cde6f60eb50bc3fda789a334576ffad2649dd3e5
---
# The outline-first refusal's name and message (_outline_first: 'asked again, reads whole') contradict T-6125's rule that a whole read of a big source file is refused every time
## Raw request
> The outline-first refusal's name and message (_outline_first: 'asked again, reads whole') contradict T-6125's rule that a whole read of a big source file is refused every time
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] the refusal's text, function name and docs match the T-6125 rule (whole source reads refused every time; allow_large or a range passes) — verify with `python3 plugin/tests/run.py test_hooks -k ContextBudget`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] rename and reword _outline_first's message and docs to the T-6125 rule; pin the text in ContextBudget
## Resume here
## Docs impact
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_hooks -k ContextBudge` → exit 0 · Ran 8 tests in 2.2s (1 jobs, 7 at a time; slowest: ContextBudget 1s; cpu 1.7 s) / OK [ran] [tree dbbb736c0ab5] [world c30dcdb9a4] (2026-11-30T00:42:09Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k ContextBudget` → exit 0 · Ran 8 tests in 2.7s (1 jobs, 7 at a time; slowest: ContextBudget 1s; cpu 1.8 s) / OK [ran] [tree dbbb736c0ab5] [world c30dcdb9a4] (2026-11-30T00:42:38Z)
- `python3 plugin/tests/run.py test_hooks -k ContextBudge` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T00:42:09Z [ran] [tree dbbb736c0ab5] [world c30dcdb9a4] (2026-11-30T00:42:38Z)
- (audit self) `self: diff reviewed; _outline_first renamed _non_source_outline, scoped in its docstring to non-source big files (source files are refused first by _context_budget, T-6125); mirror hashes in sampo-fast MIRRORS recomputed; the test_fast_equiv, test_outline_first, test_big_read, test_firewall, test_rename_scan, test_affected_symbols, test_affected_subprocess runs are all green` → no findings [tree dbbb736c0ab5] (2026-11-30T00:42:38Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k ContextBudget` → exit 0 · Ran 8 tests in 3.1s (1 jobs, 7 at a time; slowest: ContextBudget 1s; cpu 1.9 s) / OK [ran] [tree 63f60eb9c573eb3b73e7dc67f7555ef84ae5c5c1] [world c30dcdb9a4] (2026-11-30T00:44:32Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 63f60eb9c573] (2026-11-30T00:48:27Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 63f60eb9c573] (2026-11-30T00:48:27Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 63f60eb9c573] (2026-11-30T00:48:27Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree eb0129c4bbe3] (2026-11-30T00:55:01Z)
- (audit intent) `fm audit run (findings deferred to T-8482)` → ok [tree eb0129c4bbe3] (2026-11-30T00:55:02Z)
- (audit adversary) `fm audit run (findings deferred to T-8482)` → ok [tree eb0129c4bbe3] (2026-11-30T00:55:03Z)
- (audit edge) `fm audit run (findings deferred to T-8482)` → ok [tree eb0129c4bbe3] (2026-11-30T00:55:03Z)
- (audit maintainer) `fm audit run (findings deferred to T-8482)` → ok [tree eb0129c4bbe3] (2026-11-30T00:55:03Z)
## Log
- 2026-11-23T04:46:00Z created
- 2026-11-27T12:24:57Z planning pass: scope plugin/lib/sampo/big.py, plugin/tests/test_outline_first.py
- 2026-11-30T00:05:06Z lane: ~/.claude/foreman.lanes/T-6182 on foreman/T-6182
- 2026-11-30T00:05:08Z focused
- 2026-11-30T00:05:08Z predicted from its closes: 13 min, 1 attempt(s)
- 2026-11-30T00:06:46Z scope widened to plugin/lib/sampo/hooks.py: _outline_first is a live path (non-source big files) and its docstring contradicts T-6125; renamed to _non_source_outline, scoped to non-source files
- 2026-11-30T00:06:50Z set scope=['plugin/lib/sampo/big.py', 'plugin/tests/test_outline_first.py', 'plugin/lib/sampo/hooks.py', 'plugin/tests/test_hooks.py', 'plugin/tests/test_fast_equiv.py', 'plugin/native/crates/sampo-fast/src/main.rs']
- 2026-11-30T00:42:59Z done
- 2026-11-30T00:43:11Z committed 22b7388d2a (6 files)
- 2026-11-30T00:43:27Z fm run: its session returned; the lane pilot reviews it
- 2026-11-30T03:29:52Z land: parked: its change lands in plugin/lib/sampo/hooks.py::_closing (task T-6827 (session 654ce701)), plugin/lib/sampo/hooks.py::_live_close (task T-6827 (session 654ce701)), which another lane's builder leases: wait for that lane to land or return, then the train takes it
- 2026-11-30T03:59:42Z lane removed: ~/.claude/foreman.lanes/T-6182 (branch foreman/T-6182 kept: not merged)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5604 [FEATURE M, blocked, 3 steps] A PostToolUse note names the fitting tool the first time a session hand-runs what a card… — lesson: A regex on a hook path needs its…
- T-6626 [FIX M, blocked, 8 steps] Batch: Guard over-refusal: a fed python heredo…; The edit guard reads a comparison insid…; FIX: the guard calls a read-… — lesson: a pro…
- T-6815 [FEATURE L, done, 8 steps] Batch: `sampo digest` ends with one `cards:` l…; `sampo graph pack WORDS --budget N` ret…; `sampo data FILE --sql "<sel… — lesson: a mo…
- decision 2026-11-29: Named-file outline: a bare file name with no directory is silent; a file the lead already Read this session still gets its outline
- similar past tasks were L: consider --tier L
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_kalevala_landed.py
## Preflight
Changed in scope since this was planned (2026-11-23): plugin/lib/sampo/big.py; re-ground the plan against them before editing
## Behaviour lock
none before the first edit (not run then); the edit is a rename plus docstrings, and the hook path's behaviour is unchanged (the source-file rule was already _context_budget's). Pinned after the edit: test_hooks ContextBudge (incl. the new source-file/diff test), test_outline_first, test_big_read, test_firewall, test_fast_equiv, test_rename_scan, test_affected_symbols, test_affected_subprocess: all green.
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Files touched
- plugin/lib/sampo/hooks.py
- plugin/native/crates/sampo-fast/src/main.rs
- plugin/tests/test_fast_equiv.py
- plugin/tests/test_outline_first.py
- plugin/tests/test_hooks.py
