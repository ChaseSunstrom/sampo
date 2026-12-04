---
id: T-6355
type: FIX
tier: S
status: planned
priority: normal
scope: [plugin/lib/sampo/lanes.py, plugin/lib/sampo/hooks.py]
depends_on: [T-5960]
source: discovered
created: 2026-11-25T09:27:21Z
updated: 2026-11-27T08:26:54Z
asked: derived
batched_in: T-6765
---
# T-5960 review follow-ups: headless_run's LockTimeout paths, a refused headless launch keeps its lane, and the opt-in Stop kick
## Raw request
> T-5960 review follow-ups: headless_run's LockTimeout paths, a refused headless launch keeps its lane, and the opt-in Stop kick
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] a headless run whose project lock stays busy past _busy_mutate's tries ends with a park line and a digest line (no LockTimeout escapes), the paused and refused branches unmark through _busy_mutate, and a headless brief whose launch is refused removes the lane it made — verify with `python3 plugin/tests/run.py test_lanes -k HeadlessLockBusy`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] test-first: HeadlessLockBusy red on trunk  <- CURRENT
2. [ ] fix: post-run writes (lanes.py ~7298-7315, evidence ~7185) inside the handler with a park line; _headless_unmark via _busy_mutate; paused gate unmarks (7080); builder_brief's lane is removed when headless_launch's gate refuses (6103-6105); Stop kick spawns nothing when no planned S/M task is ready (hooks.py ~7259); one spelling of brief --ready N; fm-headless-builder.md names no state-writing verb; map row for fm-headless-builder.md; one filecmp helper in fmguard (8718); ship auto guard only when the pilot vars point at a real lane
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-25T09:27:21Z created
- 2026-11-26T01:51:06Z batched into T-6765
- 2026-11-26T23:11:32Z follow-ups settled: f-3ba2e14e captured T-6989, f-7434c743 captured T-6990
- 2026-11-26T23:19:46Z follow-ups settled: f-0e845d8d captured T-6999
- 2026-11-26T23:29:25Z follow-ups settled: f-9c48671a captured T-7006
## Follow-ups captured
- [captured T-6989] FIX: FOREMAN_FULL_GATE=0 is read two ways: train._affected_gate (train.py:153) forces the full suite on any non-empty value, train.live_mode treats 0 as unset; lanes.py:7387 and train.py:5271 also read meta train_mode directly instead of live_m… (f-3ba2e14e discovered) — whole text: audits/T-6355.finding-3ba2e14e.md
- [captured T-6990] FIX: FIX: lanes.py lists git names without -z in its remaining calls (diff --name-only sha^1 sha ~8423; ls-tree --name-only ~8440, ~8621): quoted names (a double quote, backslash, tab, newline) come back C-quoted and miss their files; sweep eve… (f-7434c743 discovered) — whole text: audits/T-6355.finding-7434c743.md
- [captured T-6999] FIX: lane brief: the backlog refusal offers --why REASON, but with 20+ waiting lanes the unmerged cap then refuses the same brief with no override (lanes.py ~6244: --why passes the 16 bar, not UNMERGED_MAX); the hint is a dead end. Either --why… (f-0e845d8d discovered) — whole text: audits/T-6355.finding-0e845d8d.md
- [captured T-7006] FIX: lanes.py never_started treats a builder stamp with no lane as dead after 1800 s, while T-6977's stale window is FM_BRIEF_STALE_H (6 h): two clocks for one question; derive both from one constant and document FM_BRIEF_STALE_H (f-9c48671a discovered)
- [ ] FIX: the accept speed gate's getattr pattern (lanes.py SPEED_SPAWN, T-6168) flags getattr(os, "O_NOFOLLOW", 0) as a child process on a hook path: any getattr on os/subprocess/multiprocessing/asyncio/pty matches, so a constant lookup blocks acce… (f-f62ca607 discovered) — whole text: audits/T-6355.finding-f62ca607.md
- [ ] FIX: FIX: the lane brief's refused label is shared by several reasons (lanes.py builder close paths, train.py), so a refused report and another refusal read alike; give the review-feedback path its own reason (f-d4191470 discovered)
- [ ] FIX: CARGO_INCREMENTAL=0 is set in both cargo_lane_env and the gate run path, and trim_gate duplicates lanes.py _gate_stale; one setter, reuse the helpers (T-4968 maintainer lens) (f-ebe2e087 discovered)
- [ ] FIX: FIX: test_serve PlanGate.test_a_gapped_head_beside_a_free_task and DeadEndResume are red on foreman/build code too: the PlanGate expectation 'no lane can take it' predates the Haiku-default routing (lanes.py: 'M lanes on haiku, the default… (f-9bbcceaf discovered) — whole text: audits/T-6355.finding-9bbcceaf.md
