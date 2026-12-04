---
id: T-5533
type: FIX
tier: M
status: done
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-22T03:10:59Z
updated: 2026-11-22T08:08:39Z
builder_model: haiku
base: 91d6c91699e50cc4dc1a9b07e3f2feea4774b8a8
base_tree: 0ab6f6078ba0d104f4f3b22bacfc5291b4bbeabd
predict_minutes: 62
predict_attempts: 1
plan0_at: 2026-11-22T03:14:28Z
plan0_scope: []
builder_returned: 2026-11-22T03:21:10Z
reviewed_tip: 2446f6e3fb464becad6aec20e8b66629d8282178
accepted_at: 1795317932.8
lane_stop: merged 2026-11-22T08:00:14Z
verified: strong
unproven: [meaning]
---
# Sampo's PreToolUse hook times out under load and blocks the call: hooks.json gives…
## Raw request
> FIX: Sampo's PreToolUse hook times out under load and blocks the call: hooks.json gives hooks/fast 5 s with onFailure block, and at load 50-65 on 16 cores the Python fallback (hooks/hook) for any call the native fast path can't prove passes past 5 s. On 2026-11-21 it blocked 4 of the lead's Bash calls and a builder's Edit twice plus its test run (T-5517's builder stopped with its fix unapplied). The hook answers within its limit at that load, by measuring its own wall under load, caching the import-heavy parts, nicing the work around it, or raising the limit with the cost multiplied out; a timeout is logged as hook_timeout with the tool
## Interpretation
1. The user wants no turn lost to Sampo's own guard being slow: plugin/hooks/hooks.json gives every PreToolUse entry (hooks/fast, then hooks/hook in Python for any call sampo-fast can't prove) a 5 s timeout with onFailure block. At load 50-65 on 16 cores on 2026-11-21 the Python path passed 5 s, and Claude Code blocked the call as if refused: 4 of the lead's Bash calls, and a builder's two Edits and a test run (T-5517's builder stopped with its fix unapplied). Done when the hook's own wall is measured per call (a hook_slow event when over 2 s, with tool and phase), the limit no longer cuts a slow-but-working hook at that load, and the cost of a longer limit is multiplied out in the task's notes.
2. A wider reading, make the guard always fast (a resident hook server, more calls proved natively): kept as a follow-up once the measurement shows where the seconds go.
## Assumptions (confidence)
## Acceptance criteria
- [x] each PreToolUse hook entry has a 20 s timeout — verify with `python3 plugin/tests/run.py test_hooks -k pretool_timeout`
- [x] a hook call over 2 s logs hook_slow with the tool and the slowest phase, at most once per 30 s per session — verify with `python3 plugin/tests/run.py test_hooks -k hook_slow`
## Non-goals
## Approach (options → choice → why)
1) Measure and widen: hooks/hook records its wall from process start to answer and logs hook_slow (tool, ms, the slowest phase: import, guard, ledger) when over 2 s, sampled to at most one per 30 s per session; the four PreToolUse entries go from 5 s to 20 s (a hung hook now delays one call by 15 s more; the timeouts blocked whole calls, each costing a turn and a retry); test_hooks checks the timeouts and the hook_slow event from a stubbed slow phase. Fails if the hook is slow for a reason a longer limit hides (the hook_slow events show it, and sampo next can name a rising rate later).
2) use what exists: the native sampo-fast path (T-3571) already answers provable calls in milliseconds; extend its proofs to loops and pipes of known-safe commands. Fails: a large change in protected Rust, and any unproven call still takes the Python path.
3) do less: only raise the limit. Fails: no measurement, so the cause stays unknown and the next regression is silent.
4) a resident hook server answering over a socket (no per-call imports): fails for now, it is the bigger build and needs the measurement first.
Choice 1 (80%): the limit change stops the lost turns at once, and hook_slow tells the follow-up which of 2 or 4 pays.
## Risks and rollback
## Execution prompt
## Steps
1. [x] tests: timeouts in hooks.json, hook_slow from a stubbed slow phase and its rate cap; see them fail
2. [x] phase timing and hook_slow in hooks/hook's PreToolUse path; hooks.json timeouts 5 -> 20
3. [x] run the criteria, test_hooks narrowly, and test_docs once (hooks.json changed)
## Resume here
<!-- auto -->
- 2026-11-22T03:18:04Z step 3/3: run the criteria, test_hooks narrowly, and test_docs once (hooks.json changed)
- git: worktree-agent-a3d88fc113bd0fa5f; 3 uncommitted: plugin/hooks/hooks.json, plugin/lib/sampo/hooks.py, plugin/tests/test_hooks.py
- touched since last checkpoint: plugin/hooks/hooks.json, plugin/lib/sampo/hooks.py, plugin/tests/test_hooks.py
## Docs impact
none: the limit is in hooks.json and the constant's comment in hooks.py
## Verification evidence
- (step 1) `nice -n 10 python3 plugin/tests/run.py test_hooks -k pretool_timeout -k hook_slow` → ✗ exit 1 · Ran 5 tests in 10.8s (2 jobs, 16 at a time; slowest: HookSlow 3s, PreToolTimeout 0s; cpu 4.5 s) / FAILED (2 classes: test_hooks.HookSlow, test_hooks.PreToolTimeout) [ran] [tree 27711b7a099c] [world c30dcdb9a4] (2026-11-22T03:17:04Z)
- (ac 2) `nice -n 10 python3 plugin/tests/run.py test_hooks -k hook_slow` → ✗ exit 1 · Ran 4 tests in 6.2s (1 jobs, 16 at a time; slowest: HookSlow 3s; cpu 1.1 s) / FAILED (1 classes: test_hooks.HookSlow) [ran] [tree 27711b7a099c] [world c30dcdb9a4] (2026-11-22T03:17:14Z)
- (step 2) `nice -n 10 python3 plugin/tests/run.py test_hooks -k pretool_timeout -k hook_slow` → exit 0 · Ran 5 tests in 3.8s (2 jobs, 16 at a time; slowest: HookSlow 3s, PreToolTimeout 0s; cpu 1.3 s) / OK [ran] [tree 3466b2685b0c] [world c30dcdb9a4] (2026-11-22T03:18:04Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k pretool_timeout` → exit 0 · Ran 1 tests in 1.5s (1 jobs, 16 at a time; slowest: PreToolTimeout 0s; cpu 1.0 s) / OK [ran] [tree 3466b2685b0c] [world c30dcdb9a4] (2026-11-22T03:18:35Z)
- (ac 2) `python3 plugin/tests/run.py test_hooks -k hook_slow` → exit 0 · Ran 4 tests in 3.9s (1 jobs, 16 at a time; slowest: HookSlow 3s; cpu 1.2 s) / OK [ran] [tree 3466b2685b0c] [world c30dcdb9a4] (2026-11-22T03:18:40Z)
- (step 3) `nice -n 10 python3 plugin/tests/run.py test_hooks -k HookDeadline -k slow -k stage -k pretool -k hook_slow` → exit 0 · Ran 31 tests in 22.5s (7 jobs, 16 at a time; slowest: HookSlow 3s, UserPromptSubmit 2s, HookDeadline 2s; cpu 4.0 s; waited 19 s of 22 s wall for a slot (86%), 82 s summed over jobs) / OK [ran] [tree 3466b2685b0c] [world c30dcdb9a4] (2026-11-22T03:20:11Z)
- `nice -n 10 python3 plugin/tests/run.py test_hooks -k pretool_timeout -k hook_slow` → ✗ exit 1 · Ran 5 tests in 11.3s (2 jobs, 16 at a time; slowest: HookSlow 3s, PreToolTimeout 0s; cpu 5.4 s) / FAILED (2 classes: test_hooks.HookSlow, test_hooks.PreToolTimeout) (start tree + this task's tests) [ran] [tree 3466b2685b0c] [world c30dcdb9a4] (2026-11-22T03:20:42Z)
- `nice -n 10 python3 plugin/tests/run.py test_hooks -k pretool_timeout -k hook_slow` → exit 0 · Ran 5 tests in 4.0s (2 jobs, 16 at a time; slowest: HookSlow 3s, PreToolTimeout 0s; cpu 1.3 s) / OK [ran] [tree 3466b2685b0c] [world c30dcdb9a4] (2026-11-22T03:20:42Z)
- (audit intent) `lead read the full T-5533 diff (hooks.json four timeouts, hooks.py _hook_slow and _hook_slow_due, 88 test lines) at 2446f6e3f; merges clean with trunk` → approve: 20 s limit stops load-time blocks; hook_slow names tool and slowest phase, rate-capped per session [tree 3466b2685b0c] (2026-11-22T03:25:31Z)
- (audit adversary) `lead read the full T-5533 diff (hooks.json four timeouts, hooks.py _hook_slow and _hook_slow_due, 88 test lines) at 2446f6e3f; merges clean with trunk` → approve: session id bounded by _SID, rate file pruned to the 30 s window, record-only path wrapped in try [tree 3466b2685b0c] (2026-11-22T03:25:31Z)
- (audit edge) `lead read the full T-5533 diff (hooks.json four timeouts, hooks.py _hook_slow and _hook_slow_due, 88 test lines) at 2446f6e3f; merges clean with trunk` → approve with nit: unlocked read-modify-write can double-log two simultaneous slow calls (documented); a call killed at 20 s writes no row, the 1 s stage line covers it [tree 3466b2685b0c] (2026-11-22T03:25:31Z)
- (audit operator) `lead read the full T-5533 diff (hooks.json four timeouts, hooks.py _hook_slow and _hook_slow_due, 88 test lines) at 2446f6e3f; merges clean with trunk` → approve: a hung guard call now costs up to 15 s more, versus a lost turn per timeout before; HOOK_DEADLINE_S 3.5 s keeps optional parts short [tree 3466b2685b0c] (2026-11-22T03:25:31Z)
- (audit maintainer) `lead read the full T-5533 diff (hooks.json four timeouts, hooks.py _hook_slow and _hook_slow_due, 88 test lines) at 2446f6e3f; merges clean with trunk` → approve with nit: HOOK_DEADLINE_S comment still says 5 s kill (hooks.py:272) [tree 3466b2685b0c] (2026-11-22T03:25:31Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k pretool_timeout` → exit 0 · Ran 1 tests in 1.5s (1 jobs, 16 at a time; slowest: PreToolTimeout 0s; cpu 1.0 s) / OK [ran] [tree 2848963cabc1] [world c30dcdb9a4] (2026-11-22T08:07:54Z)
- (ac 2) `python3 plugin/tests/run.py test_hooks -k hook_slow` → exit 0 · Ran 4 tests in 4.0s (1 jobs, 16 at a time; slowest: HookSlow 3s; cpu 1.2 s) / OK [ran] [tree 2848963cabc1] [world c30dcdb9a4] (2026-11-22T08:07:54Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 2446f6e3f)` → as recorded before the merge, after lane tip 2446f6e3f [tree 2848963cabc1] (2026-11-22T08:07:54Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 2446f6e3f)` → as recorded before the merge, after lane tip 2446f6e3f [tree 2848963cabc1] (2026-11-22T08:07:54Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 2446f6e3f)` → as recorded before the merge, after lane tip 2446f6e3f [tree 2848963cabc1] (2026-11-22T08:07:54Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 2446f6e3f)` → as recorded before the merge, after lane tip 2446f6e3f [tree 2848963cabc1] (2026-11-22T08:07:54Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 2446f6e3f)` → as recorded before the merge, after lane tip 2446f6e3f [tree 2848963cabc1] (2026-11-22T08:07:54Z)
## Log
- 2026-11-22T03:10:59Z created
- 2026-11-22T03:14:04Z set tier=M
- 2026-11-22T03:14:09Z planned: it has criteria and steps
- 2026-11-22T03:14:10Z plan: files it changes: plugin/hooks/hooks.json, plugin/lib/sampo/hooks.py, plugin/tests/test_hooks.py
- 2026-11-22T03:14:13Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5533.builder.md
- 2026-11-22T03:14:28Z focused
- 2026-11-22T03:14:28Z predicted from its closes: 62 min, 1 attempt(s)
- 2026-11-22T03:21:10Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-22T08:00:14Z merged worktree-agent-a3d88fc113bd0fa5f in merge train
- 2026-11-22T08:08:09Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T08:08:22Z done
- 2026-11-22T08:08:22Z land: close commit pending
- 2026-11-22T08:08:37Z committed a7d992ad0 (1 file)
- 2026-11-22T08:08:39Z land: close committed
- 2026-11-22T08:08:39Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a3d88fc113bd0fa5f
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4780 [FIX M, done, 1 steps] The PreToolUse Bash hook timed out three times on 2026-11-15 while a train ran (load 17… — lesson: a measurement added to a security hook m…
- research rust-fast-path-design: Measured 2026-11-06 on this box (16 cores, load 5-18), niced, against a copy of the state [stale: mods/foreman-ui/hooks/register.tsx, plu…
- T-5076 [FIX M, active, 3 steps] PreToolUse hook keeps under its 5 s timeout under load: one deadline for the whole hook, the snapshot and notes give way first, never the…
- decision 2026-11-06: No Rust rewrite now: a Bash tool call costs ~37 ms of process floor plus ~90 ms of Python handler work that tripled in three days; the handler's gro…
## Close fields
CHANGELOG: PreToolUse guard calls get a 20 s harness limit (was 5 s), and a guard call over 2 s logs one hook_slow event per session per 30 s naming its tool and slowest phase (T-5533)
TITLE: PreToolUse guard limit 5 s to 20 s, with a hook_slow record (T-5533)
LESSON: A fail-closed hook's kill limit must clear the load the box runs at, not its idle time; log the slow calls so the next limit is set from data.
NUMBERS: PreToolUse harness kill limit: 5 s -> 20 s (hooks.json); a hung guard call now delays one call by up to 15 s more; hook_slow rows: at most 1 per session per 30 s, one per call of 2 s or more (test_hooks -k hook_slow)
DOCS: none: the limit is in hooks.json and the constant's comment in hooks.py
WHY-NOT-CAUGHT: no test read the PreToolUse timeout from hooks.json; the stage log only covered 1 s calls, not the harness limit under load
## Measurements
PreToolUse harness kill limit: 5 s -> 20 s (hooks.json); a hung guard call now delays one call by up to 15 s more; hook_slow rows: at most 1 per session per 30 s, one per call of 2 s or more (test_hooks -k hook_slow)
## Why not caught
no test read the PreToolUse timeout from hooks.json; the stage log only covered 1 s calls, not the harness limit under load
## Lessons
- A fail-closed hook's kill limit must clear the load the box runs at, not its idle time; log the slow calls so the next limit is set from data.
## Plan gaps
- failed first: step 1 tests: timeouts in hooks.json, hook_slow from a stubbed slow phase and its rate cap; see them fail
## Files touched
- plugin/tests/test_hooks.py
- plugin/hooks/hooks.json
- plugin/lib/sampo/hooks.py
