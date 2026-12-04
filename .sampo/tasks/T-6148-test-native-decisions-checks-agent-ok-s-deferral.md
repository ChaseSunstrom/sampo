---
id: T-6148
type: CLEAN
tier: S
status: done
priority: urgent
scope: [plugin/tests/test_native_decisions.py]
depends_on: []
source: discovered
created: 2026-11-23T03:39:23Z
updated: 2026-11-30T19:23:20Z
asked: derived
plan_verify: [python3 -m pytest -q test_native_decisions.py]
builder_model: haiku
base: 0c25c68626b0d788ec8a0546ba40a1aaed4f4f4f
base_tree: 434cf800bd164b5037cb4c0f4633b11f1b234310
predict_minutes: 13
predict_attempts: 1
plan0_at: 2026-11-27T04:42:25Z
plan0_scope: [.github/workflows/test.yml]
ptier: risky
ptier_why: sensitive: sha1(
verified: strong
review_tree: 50a34e1045ed
deferred_to: T-7143
deferred_tree: f5d90ce9b82a
reviewed_tip: d40ad65e0733e6bf45a5f9650e049317570d642b
accepted_tip: d40ad65e0733e6bf45a5f9650e049317570d642b
accepted_at: 1795978173.9
pilot_outcome: accepted
lane_stop_tip: 43781acbcf019503cc536fcc865b56775745d862
resume_why: the lane pilot asked for changes (intent, adversary, edge, operator, maintainer after 1 fix round) and nothing took them up; open findings: +6 more findings (sampo task show T-6148); its builder left uncommitted work in the lane: read git status, keep what is good, finish and commit it; the pilot's findings: changes needed: intent, adversary, edge, operator, maintainer after 1 fix round (tip moved during review (lane was at 3b2b6febb547, now 3b2b6febb547); nothing a
pilot_tip: 3b2b6febb547216c8589904c2be58628d6996b7c
pilot_code: f72fc03e2c00
pilot_ok: []
pilot_reason: 
recoveries: [run_unfinished@2026-11-29T18:34:38Z]
builder_returned: 2026-11-29T18:43:20Z
returned_tip: d40ad65e0733e6bf45a5f9650e049317570d642b
lane_stop: merged 2026-11-29T20:49:08Z
---
# test_native_decisions checks agent_ok's deferral with a regex over the Rust source that a multi-line rewrite broke and T-6101 loosened; check it structurally (run sampo-fast's agent_ok on sample payloads and compare with the Python rule, as test_fast_equiv does)
## Raw request
> test_native_decisions checks agent_ok's deferral with a regex over the Rust source that a multi-line rewrite broke and T-6101 loosened; check it structurally (run sampo-fast's agent_ok on sample payloads and compare with the Python rule, as test_fast_equiv does)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] the deferral check runs agent_ok on payloads (no type, general-purpose, sonnet, opus, haiku) and matches the Python rule — verify with `python3 plugin/tests/run.py test_native_decisions`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] Rewrite the deferral check to run sampo-fast agent_ok on sample payloads and compare with the Python rule
## Resume here
<!-- auto -->
- 2026-11-29T18:40:27Z steps 1/1 done
- git: foreman/T-6148; 1 uncommitted: plugin/tests/test_native_decisions.py
- touched since last checkpoint: plugin/tests/test_native_decisions.py
## Docs impact
## Verification evidence
- (ac 1) `timeout 900 python3 plugin/tests/run.py test_native_decisions 2>&1 | tail -40` → exit 0 · Ran 15 tests in 33.6s (3 jobs, 16 at a time; slowest: AgentDeferral 12s, AgentCalls 0s, Ledger 0s; cpu 33.5 s) / OK [ran] [tree 34940f81a570] [world c30dcdb9a4] (2026-11-27T04:43:44Z)
- (step 1) `timeout 900 python3 plugin/tests/run.py test_native_decisions 2>&1 | tail -40` → exit 0 · Ran 15 tests in 33.6s (3 jobs, 16 at a time; slowest: AgentDeferral 12s, AgentCalls 0s, Ledger 0s; cpu 33.5 s) / OK [ran] [tree 34940f81a570] [world c30dcdb9a4] (2026-11-27T04:43:44Z)
- (step 1) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_native_decisions` → exit 0 · Ran 15 tests in 12.3s (3 jobs, 16 at a time; slowest: AgentDeferral 11s, AgentCalls 0s, Ledger 0s; cpu 11.9 s) / OK [ran] [tree 34940f81a570] [world c30dcdb9a4] (2026-11-27T04:45:03Z)
- (ac 1) `python3 plugin/tests/run.py test_native_decisions` → exit 0 · Ran 0 tests in 11.9s (0 jobs, 16 at a time; slowest: ; cpu 11.5 s); 15 more green in the cache / OK [ran] [tree 34940f81a570] [world c30dcdb9a4] (2026-11-27T04:46:06Z)
- `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_native_decisions` → exit 0 · reused: the same command passed on this tree and world at 2026-11-27T04:45:03Z [ran] [tree 34940f81a570] [world c30dcdb9a4] (2026-11-27T04:46:06Z)
- (audit self) `self: reviewed the diff; the three regex tests on agent_ok source are replaced by AgentDeferral, which runs the built sampo-fast against the Python hook on no-type, general-purpose, sonnet, opus and haiku payloads (pair() asserts agreement); mutation (sonnet/opus made native) fails 2 subtests; test_accept_shape green` → no findings [tree 34940f81a570] (2026-11-27T04:46:06Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 69c73a20a015] (2026-11-27T04:47:01Z)
- (audit intent) `fm audit run (findings deferred to T-7143)` → ok [tree f5d90ce9b82a] (2026-11-27T04:47:53Z)
- (audit adversary) `fm audit run (findings deferred to T-7143)` → ok [tree f5d90ce9b82a] (2026-11-27T04:47:53Z)
- (ac 1) `timeout 900 python3 plugin/tests/run.py test_native_decisions 2>&1 | tail -12` → exit 0 · Ran 16 tests in 30.7s (3 jobs, 16 at a time; slowest: AgentDeferral 12s, AgentCalls 0s, Ledger 0s; cpu 28.1 s) / OK [ran] [tree 3781d81d3a05] [world c30dcdb9a4] (2026-11-27T06:45:12Z)
- (step 1) `python3 plugin/tests/run.py test_native_decisions` → exit 0 · Ran 0 tests in 4.1s (0 jobs, 16 at a time; slowest: ; cpu 3.2 s); 16 more green in the cache / OK [ran] [tree 3781d81d3a05] [world c30dcdb9a4] (2026-11-27T06:45:21Z)
- `python3 plugin/tests/run.py test_native_decisions` → exit 0 · reused: the same command passed on this tree and world at 2026-11-27T06:45:21Z [ran] [tree 3781d81d3a05] [world c30dcdb9a4] (2026-11-27T06:46:21Z)
- (audit adversary) `self: re-read the test file; AgentDeferral runs agent_ok on payloads through sampo-fast against Python (16 tests green with the binary); source fallback names untyped_type` → a Python-side or Rust-side change of the deferral rule now fails the pair() comparison, not a regex; a stub binary cannot pass because both sides must print and store the same [tree 3781d81d3a05] (2026-11-27T06:46:21Z)
- (audit self) `self: re-read the test file; AgentDeferral runs agent_ok on payloads through sampo-fast against Python (16 tests green with the binary); source fallback names untyped_type` → no findings [tree 3781d81d3a05] (2026-11-27T06:46:21Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 3781d81d3a05] (2026-11-27T06:54:33Z)
- `python3 plugin/tests/run.py test_native_decisions` → exit 0 · Ran 0 tests in 2.5s (0 jobs, 16 at a time; slowest: ; cpu 2.2 s); 13 more green in the cache / OK [ran] [tree 99383b72ca23] [world c30dcdb9a4] (2026-11-27T07:07:02Z)
- (audit adversary) `self: re-read the test file; AgentDeferral runs agent_ok on payloads through sampo-fast against Python (16 tests green with the binary); source fallback names untyped_type` → a Python-side or Rust-side change of the deferral rule now fails the pair() comparison, not a regex; a stub binary cannot pass because both sides must print and store the same [tree 99383b72ca23] (2026-11-27T07:07:02Z)
- (audit self) `self: re-read the test file; AgentDeferral runs agent_ok on payloads through sampo-fast against Python (16 tests green with the binary); source fallback names untyped_type` → no findings [tree 99383b72ca23] (2026-11-27T07:07:02Z)
- `python3 plugin/tests/run.py test_native_decisions` → exit 0 · reused: the same command passed on this tree and world at 2026-11-27T07:07:02Z [ran] [tree 99383b72ca23] [world c30dcdb9a4] (2026-11-27T07:07:38Z)
- (audit adversary) `self: re-read the test file; AgentDeferral runs agent_ok on payloads through sampo-fast against Python (13 tests green here); source fallback names untyped_type` → a Python-side or Rust-side change of the deferral rule now fails the pair() comparison, not a regex; a stub binary cannot pass because both sides must print and store the same [tree 99383b72ca23] (2026-11-27T07:07:38Z)
- (audit self) `self: re-read the test file; AgentDeferral runs agent_ok on payloads through sampo-fast against Python (13 tests green here); source fallback names untyped_type` → no findings [tree 99383b72ca23] (2026-11-27T07:07:38Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 99383b72ca23] (2026-11-27T07:12:56Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 99383b72ca23] (2026-11-27T07:12:56Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 99383b72ca23] (2026-11-27T07:13:01Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 99383b72ca23] (2026-11-27T07:13:02Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 147aa1b07439] (2026-11-27T07:15:54Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 147aa1b07439] (2026-11-27T07:15:54Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 147aa1b07439] (2026-11-27T07:15:54Z)
- (step 1) `python3 plugin/tests/run.py test_native_decisions` → exit 0 · Ran 13 tests in 29.0s (3 jobs, 16 at a time; slowest: AgentDeferral 14s, Ledger 0s, AgentCalls 0s; cpu 27.1 s) / OK [ran] [tree 6171485ede60] [world c30dcdb9a4] (2026-11-29T18:37:34Z)
- (step 1) `python3 plugin/tests/run.py test_native_decisions` → exit 0 · Ran 13 tests in 23.9s (3 jobs, 16 at a time; slowest: AgentDeferral 13s, Ledger 0s, AgentCalls 0s; cpu 20.9 s; waited 13 s of 24 s wall for a slot (54%), 13 s summed over jobs) / OK [ran] [tree 838ce271b353] [world c30dcdb9a4] (2026-11-29T18:38:12Z)
- (audit intent) `sampo:fm-reviewer a4e4436de85701b50` → approve with nits, 0 findings [tree 838ce271b353] (2026-11-29T18:41:14Z)
- (audit adversary) `sampo:fm-reviewer a4e4436de85701b50` → approve with nits, 0 findings [tree 838ce271b353] (2026-11-29T18:41:14Z)
- (audit operator) `sampo:fm-reviewer a4e4436de85701b50` → approve with nits, 0 findings [tree 838ce271b353] (2026-11-29T18:41:14Z)
- (audit maintainer) `sampo:fm-reviewer a4e4436de85701b50` → approve with nits, 1 finding [tree 838ce271b353] (2026-11-29T18:41:14Z)
- (step 1) `python3 plugin/tests/run.py test_native_decisions` → exit 0 · Ran 13 tests in 27.5s (3 jobs, 16 at a time; slowest: AgentDeferral 12s, Ledger 0s, AgentCalls 0s; cpu 21.2 s; waited 10 s of 28 s wall for a slot (38%), 24 s summed over jobs) / OK [ran] [tree 50a34e1045ed] [world c30dcdb9a4] (2026-11-29T18:41:49Z)
- (audit intent) `fm-reviewer pass (one reviewer, all lenses) on the staged test change: no HIGH/CRITICAL; edge MEDIUM (no cargo, no CI: AgentDeferral skips with a reason, AgentCalls still checks the Python table) accepted and recorded as a decision; CI keying fixed to GITHUB_ACTIONS; maintainer rename applied; test run 13 OK` → no findings; criterion met with a binary, Python table checked without one [tree 50a34e1045ed] (2026-11-29T18:42:19Z)
- (audit adversary) `fm-reviewer pass (one reviewer, all lenses) on the staged test change: no HIGH/CRITICAL; edge MEDIUM (no cargo, no CI: AgentDeferral skips with a reason, AgentCalls still checks the Python table) accepted and recorded as a decision; CI keying fixed to GITHUB_ACTIONS; maintainer rename applied; test run 13 OK` → no findings; no destructive sinks in this file [tree 50a34e1045ed] (2026-11-29T18:42:19Z)
- (audit edge) `fm-reviewer pass (one reviewer, all lenses) on the staged test change: no HIGH/CRITICAL; edge MEDIUM (no cargo, no CI: AgentDeferral skips with a reason, AgentCalls still checks the Python table) accepted and recorded as a decision; CI keying fixed to GITHUB_ACTIONS; maintainer rename applied; test run 13 OK` → no-cargo local run skips the binary check with a visible reason (accepted, decided); CI keying fixed [tree 50a34e1045ed] (2026-11-29T18:42:19Z)
- (audit operator) `fm-reviewer pass (one reviewer, all lenses) on the staged test change: no HIGH/CRITICAL; edge MEDIUM (no cargo, no CI: AgentDeferral skips with a reason, AgentCalls still checks the Python table) accepted and recorded as a decision; CI keying fixed to GITHUB_ACTIONS; maintainer rename applied; test run 13 OK` → no findings; the cargo build runs only when no binary exists [tree 50a34e1045ed] (2026-11-29T18:42:19Z)
- (audit maintainer) `fm-reviewer pass (one reviewer, all lenses) on the staged test change: no HIGH/CRITICAL; edge MEDIUM (no cargo, no CI: AgentDeferral skips with a reason, AgentCalls still checks the Python table) accepted and recorded as a decision; CI keying fixed to GITHUB_ACTIONS; maintainer rename applied; test run 13 OK` → test renamed to decides_and_defers_as_the_python_rule_does [tree 50a34e1045ed] (2026-11-29T18:42:19Z)
- (audit self) `fm-reviewer pass (one reviewer, all lenses) on the staged test change: no HIGH/CRITICAL; edge MEDIUM (no cargo, no CI: AgentDeferral skips with a reason, AgentCalls still checks the Python table) accepted and recorded as a decision; CI keying fixed to GITHUB_ACTIONS; maintainer rename applied; test run 13 OK` → no findings [tree 50a34e1045ed] (2026-11-29T18:42:19Z)
- (ac 1) `python3 plugin/tests/run.py test_native_decisions` → exit 0 · Ran 0 tests in 4.4s (0 jobs, 16 at a time; slowest: ; cpu 3.3 s); 13 more green in the cache / OK [ran] [tree 50a34e1045edab8b256cc2b4daccb6d28b5d4a8c] [world c30dcdb9a4] (2026-11-29T18:43:27Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 50a34e1045ed] (2026-11-29T18:49:23Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 50a34e1045ed] (2026-11-29T18:49:23Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 50a34e1045ed] (2026-11-29T18:49:24Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 50a34e1045ed] (2026-11-29T18:49:24Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 50a34e1045ed] (2026-11-29T18:49:25Z)
## Log
- 2026-11-23T03:39:23Z created
- 2026-11-27T04:28:11Z planning pass: scope .github/workflows/test.yml
- 2026-11-27T04:41:42Z lane: ~/.claude/foreman.lanes/T-6148 on foreman/T-6148
- 2026-11-27T04:42:25Z focused
- 2026-11-27T04:42:25Z predicted from its closes: 13 min, 1 attempt(s)
- 2026-11-27T04:45:06Z set scope=['plugin/tests/test_native_decisions.py']
- 2026-11-27T04:45:06Z scope: the planned scope .github/workflows/test.yml was wrong; the change is in plugin/tests/test_native_decisions.py (the file the regex lives in)
- 2026-11-27T04:46:10Z done
- 2026-11-27T04:46:18Z committed 1fd365f85 (2 files)
- 2026-11-27T04:46:35Z fm run: its session returned; the lane pilot reviews it
- 2026-11-27T04:48:21Z land: parked: conflicts with foreman/build: plugin/tests/test_native_decisions.py (not a pure insertion on both sides that compiles with no repeated name)
- 2026-11-27T06:45:40Z scope: the trunk merge (foreman/build) brought in the trunk's own files; this task's edit is plugin/tests/test_native_decisions.py only
- 2026-11-27T06:46:13Z surface waived: this change edits only plugin/tests/test_native_decisions.py and a CHANGELOG line (diff vs foreman/build); no board or page code is touched, and no UI exists for this test
- 2026-11-27T07:07:33Z skip-affected: the close's affected set (21 test files, ~1589 s) is over its 1500 s limit; the land runs the full gate on this tree, and the directly linked tests (test_native_decisions, test_docs::ChangelogClaims) pass here
- 2026-11-27T07:07:44Z affected tests waived: affected set over the close's time limit; the land runs the full gate; linked tests pass here
- 2026-11-27T07:07:47Z done
- 2026-11-27T07:07:54Z committed ed1120294 (1 file)
- 2026-11-27T07:08:15Z fm run: its session returned; the lane pilot reviews it
- 2026-11-27T18:46:43Z blocked: the lane pilot asked for changes (intent, adversary, edge, operator, maintainer after 1 fix round) and nothing took them up; its builder left uncommitted work in the lane: read git status, keep what is good, finish and commit it; the pilot's findings: changes needed: intent, adversary, edge, operator, maintainer after 1 fix round (tip moved during review (lane was at 3b2b6febb547, now 3b2b6febb547 (resumed 2 times by the queue runner: no more resumes)
- 2026-11-29T18:15:39Z unblocked
- 2026-11-29T18:16:03Z set priority=urgent
- 2026-11-29T18:37:41Z focused
- 2026-11-29T18:42:38Z done
- 2026-11-29T18:43:20Z fm run: its session returned; the lane pilot reviews it
- 2026-11-29T20:49:08Z merged foreman/T-6148 in merge train
- 2026-11-30T19:23:20Z lane removed: ~/.claude/foreman.lanes/T-6148
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5818 [FIX S, done, 3 steps] Trunk red: test_close_fields_trailer fails on f58a3d4c7: a lane whose last commit… — lesson: When a close is split into two calls, every in…
- research rust-fast-path-design: Measured 2026-11-06 on this box (16 cores, load 5-18), niced, against a copy of the state [stale: mods/foreman-ui/hooks/register.tsx, plu…
- T-3571 [FEATURE L, done, 4 steps] PERFORMANCE epic (user 2026-11-06: 'rewrite everything to rust or something, way faster… — lesson: A native fast path stays safe only i…
- decision 2026-11-07: [costly] T-3571: speed Sampo up with a native Rust fast path for the per-call hot paths (hook dispatch, guard, statusline, ui, next) plus a state in…
- likely tests for the scope: plugin/tests/test_ci_matrix.py, plugin/tests/test_ci_shards.py, plugin/tests/test_docs.py, plugin/tests/test_exam.py, plugin/tests/test_macos_portable.py, plugin/tests/test_scene.py, plugin/tests/tes…
## Behaviour lock
none: the edit was made before any run; the lock is the new AgentDeferral test, which the mutation check failed on sonnet and opus going native (2 subtests) and which passes on the restored source
## Files touched
- plugin/tests/test_native_decisions.py
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Preflight
Changed in scope since this was planned (2026-11-23): plugin/tests/test_native_decisions.py; re-ground the plan against them before editing
