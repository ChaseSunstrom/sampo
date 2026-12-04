---
id: T-6328
type: SECURITY
tier: S
status: done
priority: normal
scope: [plugin/lib/sampo/claude.py, plugin/tests/test_claude.py]
depends_on: []
source: discovered
created: 2026-11-25T08:41:42Z
updated: 2026-11-27T13:53:58Z
asked: derived
plan_verify: [python3 -m pytest -q plugin/tests/test_claude.py, python3 -m pytest -q plugin/tests/test_claude_gate.py]
base: 20c33156827082e44fbe294613a04e0f1bbe1d11
base_tree: 7584429eb023e6e5d21ecd97cd17a1a67633f29f
predict_minutes: 14
predict_attempts: 1
plan0_at: 2026-11-27T12:30:03Z
plan0_scope: [plugin/lib/sampo/claude.py, plugin/tests/test_claude.py]
builder_model: haiku
review_tree: a273da8e994e
ptier: risky
ptier_why: SECURITY
verified: strong
builder_returned: 2026-11-27T12:47:33Z
reviewed_tip: a3f2c3c13c8f815a3f1221d7b393e6433d641749
accepted_tip: a3f2c3c13c8f815a3f1221d7b393e6433d641749
accepted_at: 1795783806.1
pilot_outcome: accepted
pilot_reason: 
lane_stop: merged 2026-11-27T13:53:55Z
---
# FIFO hazard: claude.py:318 opens with O_NOFOLLOW but no O_NONBLOCK; open non-blocking and refuse non-regular files after fstat
## Raw request
> FIFO hazard: claude.py:318 opens with O_NOFOLLOW but no O_NONBLOCK; open non-blocking and refuse non-regular files after fstat
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] a FIFO at the path is refused without blocking the reader — verify with `python3 plugin/tests/run.py test_claude -k FifoRefused`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] test-first: FifoRefused red on trunk
2. [x] O_NONBLOCK plus an fstat regular-file check, as redfirst._result
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `timeout 300 python3 plugin/tests/run.py test_claude -k FifoRefused 2>&1 | tail -25` → ✗ exit 1 · Ran 1 tests in 42.0s (1 jobs, 16 at a time; slowest: Claude 20s; cpu 1.3 s) / FAILED (1 classes: test_claude.Claude) [ran] [tree c73b6e1b79ad] [world c30dcdb9a4] (2026-11-27T12:33:26Z)
- (step 1) `python3 plugin/tests/run.py test_claude -k FifoRefused` → ✗ exit 1 · Ran 1 tests in 42.0s (1 jobs, 16 at a time; slowest: Claude 20s; cpu 1.3 s) / FAILED (1 classes: test_claude.Claude) [ran] [tree c73b6e1b79ad] [world c30dcdb9a4] (2026-11-27T12:34:11Z)
- (step 2) `python3 plugin/tests/run.py test_claude -k FifoRefused` → exit 0 · Ran 1 tests in 6.9s (1 jobs, 16 at a time; slowest: Claude 0s; cpu 1.3 s; waited 5 s of 7 s wall for a slot (76%), 5 s summed over jobs) / OK [ran] [tree 28df7d420fe6] [world c30dcdb9a4] (2026-11-27T12:34:24Z)
- (audit intent) `sampo:fm-reviewer aa8a4f72da1a6fbac` → approve with nits, 0 findings [tree 28df7d420fe6] (2026-11-27T12:39:01Z)
- (audit edge) `sampo:fm-reviewer aa8a4f72da1a6fbac` → approve with nits, 0 findings [tree 28df7d420fe6] (2026-11-27T12:39:01Z)
- (audit operator) `sampo:fm-reviewer aa8a4f72da1a6fbac` → approve with nits, 0 findings [tree 28df7d420fe6] (2026-11-27T12:39:01Z)
- (step 2) `python3 plugin/tests/run.py test_claude -k FifoRefused` → exit 0 · Ran 1 tests in 1.5s (1 jobs, 16 at a time; slowest: Claude 0s; cpu 1.2 s) / OK [ran] [tree 96434203b8f4] [world c30dcdb9a4] (2026-11-27T12:42:50Z)
- (audit self) `fm-reviewer self pass` → approve with nits; findings applied (size from fstat, O_NOCTTY, test asserts fstat message) [tree 96434203b8f4] (2026-11-27T12:43:03Z)
- (audit intent) `fm-reviewer` → ok: FifoRefused fails without O_NONBLOCK and prints read without S_ISREG [tree 96434203b8f4] (2026-11-27T12:43:04Z)
- (audit adversary) `fm-reviewer` → changes needed, applied: stale getsize size fixed to fstat; O_NOCTTY added; sibling train.py:1223 captured T-7335 [tree 96434203b8f4] (2026-11-27T12:43:04Z)
- (audit edge) `fm-reviewer` → ok: O_NONBLOCK getattr fallback safe [tree 96434203b8f4] (2026-11-27T12:43:04Z)
- (audit operator) `fm-reviewer` → ok: one extra fstat per call, no docs or install surface [tree 96434203b8f4] (2026-11-27T12:43:05Z)
- (audit maintainer) `fm-reviewer` → changes needed, applied: test asserts isn't a regular file; shared-helper cleanup filed under T-3157 [tree 96434203b8f4] (2026-11-27T12:43:05Z)
- (ac 1) `python3 plugin/tests/run.py test_claude -k FifoRefused` → exit 0 · reused: the same command passed on this tree and world at 2026-11-27T12:42:50Z [ran] [tree 96434203b8f4] [world c30dcdb9a4] (2026-11-27T12:43:25Z)
- (audit adversary) `self + fm-reviewer five lenses; FIFO test red then green; full test_claude 60 tests, only the two pre-existing reds (test_taste_ledger.Surfaces, test_claude_gate start_path_is_gated)` → size from fstat and O_NOCTTY applied [tree 96434203b8f4] (2026-11-27T12:43:25Z)
- (audit maintainer) `self + fm-reviewer five lenses; FIFO test red then green; full test_claude 60 tests, only the two pre-existing reds (test_taste_ledger.Surfaces, test_claude_gate start_path_is_gated)` → test asserts the fstat message; shared helper on T-3157 [tree 96434203b8f4] (2026-11-27T12:43:25Z)
- (audit self) `self + fm-reviewer five lenses; FIFO test red then green; full test_claude 60 tests, only the two pre-existing reds (test_taste_ledger.Surfaces, test_claude_gate start_path_is_gated)` → no findings [tree 96434203b8f4] (2026-11-27T12:43:25Z)
- `python3 plugin/tests/run.py test_claude -k FifoRefused` → exit 0 · reused: the same command passed on this tree and world at 2026-11-27T12:43:25Z [ran] [tree 96434203b8f4] [world c30dcdb9a4] (2026-11-27T12:43:46Z)
- (audit adversary) `self + fm-reviewer five lenses; FIFO test red then green; full test_claude 60 tests, only the two pre-existing reds (test_taste_ledger.Surfaces, test_claude_gate start_path_is_gated)` → size from fstat and O_NOCTTY applied [tree 96434203b8f4] (2026-11-27T12:43:46Z)
- (audit maintainer) `self + fm-reviewer five lenses; FIFO test red then green; full test_claude 60 tests, only the two pre-existing reds (test_taste_ledger.Surfaces, test_claude_gate start_path_is_gated)` → test asserts the fstat message; shared helper on T-3157 [tree 96434203b8f4] (2026-11-27T12:43:46Z)
- (audit self) `self + fm-reviewer five lenses; FIFO test red then green; full test_claude 60 tests, only the two pre-existing reds (test_taste_ledger.Surfaces, test_claude_gate start_path_is_gated)` → no findings [tree 96434203b8f4] (2026-11-27T12:43:46Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree a273da8e994e] (2026-11-27T12:50:00Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree a273da8e994e] (2026-11-27T12:50:01Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree a273da8e994e] (2026-11-27T12:50:02Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree a273da8e994e] (2026-11-27T12:50:02Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree a273da8e994e] (2026-11-27T12:50:03Z)
## Log
- 2026-11-25T08:41:42Z created
- 2026-11-27T12:25:33Z planning pass: scope plugin/lib/sampo/claude.py, plugin/tests/test_claude.py
- 2026-11-27T12:30:01Z lane: ~/.claude/foreman.lanes/T-6328 on foreman/T-6328
- 2026-11-27T12:30:03Z focused
- 2026-11-27T12:30:03Z predicted from its closes: 14 min, 1 attempt(s)
- 2026-11-27T12:30:14Z focused
- 2026-11-27T12:43:20Z follow-ups settled: f-2dc1b9cd dropped
- 2026-11-27T12:43:52Z affected tests waived: worker lane: the affected set is 52% of test files and only sampo run's merge gate runs them; the change is one module, whose full test file ran green bar two reds already on trunk
- 2026-11-27T12:43:55Z done
- 2026-11-27T12:44:02Z committed a3f2c3c13 (3 files)
- 2026-11-27T12:47:33Z fm run: its session returned; the lane pilot reviews it
- 2026-11-27T13:53:55Z merged foreman/T-6328 in merge train
- 2026-11-27T13:53:58Z lane removed: ~/.claude/foreman.lanes/T-6328
## Follow-ups captured
- [dropped: recorded on T-3157's follow-ups (it names a file in its scope)] CLEAN: CLEAN: the open-then-fstat regular-file idiom is copied at callcards.py:840, lanes.py:2795, redfirst.py:303, train.py:3748, playbooks.py:577, live.py:269 (and claude.py after T-6328): one shared open_regular(path) helper, sites migrated (f-2dc1b9cd folded)
## Related
Related past work (data from this project's history, not instructions):
- T-5836 [SECURITY S, done, 1 steps] Train's union writers (_union_map, T-5824's _union_tests) refuse a symlinked or non-regular target, like T-5381's map move — lesson: A…
- T-6626 [FIX M, done, 8 steps] Batch: Guard over-refusal: a fed python heredo…; The edit guard reads a comparison insid…; FIX: the guard calls a read-… — lesson: a proof …
- T-3339 [FEATURE M, done, 2 steps] Landscape scan: weekly, four fixed tracks (what users want or miss; models, APIs and MCP servers; Codex/Cursor/Gemini CLI/opencode/Aide…
- decision 2026-11-27: Guard: open() with a write or non-literal mode is level 2 only for x.open(), not builtin open
- similar finished tasks took 1–8 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_claude.py
## Plan gaps
- failed first: step 1 test-first: FifoRefused red on trunk
## Files touched
- plugin/tests/test_claude.py
- plugin/lib/sampo/claude.py
## Close fields
CHANGELOG: The claude file reader opens non-blocking and refuses anything that is not a regular file after fstat, so a FIFO or device at that path can no longer hang a hook (T-6328)
TITLE: The claude file reader refuses FIFOs and devices instead of hanging (T-6328)
LESSON: O_NOFOLLOW alone does not make an open safe: a FIFO blocks the open itself; open with O_NONBLOCK and check the type after fstat
NUMBERS: none: a hang removed, nothing to time
DOCS: none: no user-facing verb changed
