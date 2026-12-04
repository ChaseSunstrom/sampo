---
id: T-8450
type: FIX
tier: M
status: blocked
priority: normal
scope: [plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/train.py, plugin/lib/sampo/doctor.py, plugin/lib/fmguard.py, plugin/tests/test_lanes.py]
depends_on: []
source: discovered
created: 2026-11-29T23:28:29Z
updated: 2026-12-03T00:59:34Z
asked: derived
batch: [T-8068, T-8095, T-8124, T-8125, T-8210, T-8211, T-8212, T-8249]
inferred_deps: [T-6659, T-6807]
inferred_why: T-6659: named in its request; T-6807: named in its request
rival_at: 2026-12-02T11:17:37Z
rival_split: true
planned_by: run-plan
base: 69371cc1102f879550b7202528a7d6e608272e1d
base_tree: c8d79213d22eba9a5da42963375223a31f048e01
lane_born: 2026-12-03T00:57:33Z
predict_minutes: 52
predict_attempts: 1
plan0_at: 2026-12-03T00:57:36Z
plan0_scope: [plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/train.py, plugin/lib/sampo/doctor.py, plugin/lib/fmguard.py, plugin/tests/test_lanes.py]
builder_model: haiku
paused_tree: c8d79213d22eba9a5da42963375223a31f048e01
---
# Batch: accepted_at can tie within one second, …; accepted_at can tie within one second, …; MCP doctor check: sampo doct…
## Raw request
> T-8068: FIX: accepted_at can tie within one second, so two accepts of one lane in the same second can order wrong (builder's note on T-5362 follow-up 4, unreproduced); prove with a same-second accept pair first, then fix
> T-8095: accepted_at can tie within one second, so two accepts of one lane in the same second can order wrong (builder's note on T-5362 follow-up 4, unreproduced); prove with a same-second accept pair first, then fix
> (a follow-up captured on T-6659)
> T-8124: MCP doctor check: sampo doctor should start each configured MCP server and report one that fails its handshake (landscape T-6263; only the SSE transport is checked today, doctor.py:2952). MUST: prove red first. Source: T-6848 triage
> (a follow-up captured on T-6848)
> T-8125: guard a Write over an existing file the session never read (landscape T-6266 silent data loss; fmguard.py:168 guards file writes but not this). MUST: prove red first. Source: T-6848 triage
> (a follow-up captured on T-6848)
> T-8210: T-5537 heredoc hint: a PreToolUse hint that points builders from cat > .fm-scratch heredocs to Write (the intent review found it missing from T-6807's diff, T-6807 criterion 1)
> (a follow-up captured on T-6807)
> T-8211: T-5757 stamp order: a lane's pilot stamp releases it before the running-review hold is checked (edge review of T-6807; hold must come first)
> (a follow-up captured on T-6807)
> T-8212: T-5757 aborted review holds its lane forever: an aborted review leaves the running-review hold set with no end (operator review of T-6807; add a stale-review release)
> (a follow-up captured on T-6807)
> T-8249: lanes.recover (lanes.py ~2853) calls remove() on any open task stamped 'merged' with a lane folder, so a reopened task with new off-trunk work loses its lane; same stale-stamp class as T-8015 (sibling reads: lanes.py:5898, 1574, triggers.py:549, 967, hooks.py:2516, 9800, watch.py:619, live.py:206). Judge landed by lanes.landed, not the stamp. Reproduce first (T-8015 review, pre-existing)
> (a follow-up captured on T-5782)
## Interpretation
Reading 1: do T-8068, T-8095, T-8124, T-8125, T-8210, T-8211, T-8212, T-8249 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-8450. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-8068: two accepts of one lane in the same second order by their accepted_at — verify with `python3 plugin/tests/run.py test_lanes`
- [ ] T-8095: the same-second accept pair is proven red before the fix and green after — verify with `python3 plugin/tests/run.py test_lanes`
- [ ] T-8124: doctor starts each configured MCP server and reports one that fails its handshake (gap: test_doctor outside scope) — verify with `python3 plugin/tests/run.py test_doctor`
- [ ] T-8125: a Write over an existing file the session never read is refused (gap: test_guard outside scope; read record source not located) — verify with `python3 plugin/tests/run.py test_guard`
- [ ] T-8210: a cat heredoc into .fm-scratch gets the hint that points to Write — verify with `python3 plugin/tests/run.py test_lanes`
- [ ] T-8211: the running-review hold is checked before the pilot stamp releases the lane — verify with `python3 plugin/tests/run.py test_lanes`
- [ ] T-8212: an aborted review's hold is released after its stale window — verify with `python3 plugin/tests/run.py test_lanes`
- [ ] T-8249: lanes recover does not remove a reopened task that has new off-trunk work — verify with `python3 plugin/tests/run.py test_lanes`
## Non-goals
## Approach (options → choice → why)
Eight follow-ups from T-6659, T-6848, T-6807 and T-5782. Each is grounded by function. Two are gaps for scope: the MCP handshake doctor check and the unread-file Write guard need tests and a read-record source outside the six-file cap. The rest are fixed in place. 1. Fix each member in place: accepted_at (train.py 7670, 7750, 8289 and lanepilot _accept 2358) keeps sub-second resolution so two accepts in one second order correctly; doctor.py check_mcp_transport (2952) starts each configured MCP server with a handshake timeout and reports one that fails, beside the SSE check; fmguard.py classify_write (1734) refuses a Write over an existing file that the session never read, with the read record as the source; fmguard.py adds the PreToolUse hint that points a cat heredoc into .fm-scratch at the Write tool (T-8210); lanepilot _accept and the land hold check (lanepilot 430-432 land_holds) run the running-review hold before the pilot stamp releases the lane (T-8211); lanes.py land_holds gives an aborted review a stale-release so its hold cannot stay set forever (T-8212); lanes.py recover (2555) does not remove a task stamped merged when the lane has new off-trunk work (T-8249). fails if: the unread-file guard needs a read record that the session does not keep, which then needs its own task. 2. Reuse helpers: lanes already has land_holds and recover, so the hold order and the stale release go in those functions; train already stamps accepted_at in three places; doctor already has check_mcp_transport and its scope loop; fmguard already has classify_write and the FILE_TOOLS set. likely outcome: each diff is a few lines in an existing function. fails if: the MCP handshake needs a new subprocess timeout helper that doctor does not have, which then is a separate change. 3. Do less: fix the accepted_at tie, the review hold order and stale release, the recover removal and the heredoc hint; record the MCP handshake check and the unread-file Write guard as gaps for their own tests. likely outcome: a smaller diff; two new checks wait for a scope that can hold their tests. Choice 2 (61%): fix each member in place with the existing helper, one test per member in test_lanes, one shared gate run at close. Gaps: the MCP handshake check needs test_doctor and the unread-file guard needs test_guard, both outside the six-file scope cap; the unread-file read record source is not located.
## Risks and rollback
Touches lane accept ordering (every accept), the land hold check (every land), lanes recover (removes lane folders, a destructive path), the PreToolUse guard (every Write and Bash call), and doctor (sampo doctor). Affected: lanes, lanepilot, train, guard, doctor. Rollback: revert the merge commit; accepted_at keeps its float type so older readers still compare it. The recover change must keep the removal for a task with no off-trunk work.
Blast radius (sampo graph blast): co-changes CHANGELOG.md, plugin/tests/test_lanepilot.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py, plugin/lib/sampo/hooks.py; past FIXes T-10000, T-3538, T-5906, T-5907, T-6188.
## Execution prompt
## Steps
1. [ ] Prove T-8068 red with a same-second accept pair in test_lanes; prove T-8211, T-8212 and T-8249 red the same way.  <- CURRENT
2. [ ] Fix T-8068 and T-8095 in train accepted_at writes and lanepilot _accept.
3. [ ] Fix T-8211 and T-8212 in lanepilot _accept and lanes land_holds.
4. [ ] Fix T-8249 in lanes recover; fix T-8210 in fmguard.py hint.
5. [ ] Record the T-8124 and T-8125 gaps; their tests need scope beyond the six-file cap.
6. [ ] Run the full gates once at close.
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-29T23:28:29Z created
- 2026-12-01T03:32:22Z set scope=['plugin/lib/sampo/lanepilot.py', 'plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/train.py', 'plugin/lib/sampo/doctor.py', 'plugin/lib/fmguard.py', 'plugin/tests/test_lanes.py']
- 2026-12-02T16:32:48Z planning pass: wrote dissent from one model call
- 2026-12-03T00:57:33Z lane: ~/.claude/foreman.lanes/T-8450 on foreman/T-8450
- 2026-12-03T00:57:36Z focused
- 2026-12-03T00:57:36Z predicted from its closes: 52 min, 1 attempt(s)
- 2026-12-03T00:57:51Z focused
- 2026-12-03T00:59:19Z blocked: Batch of 8 not finishable inside its six-file scope. (1) T-8068/T-8095: the reader is core.py finished_lanes returned() (~line 10376: accepted_at >= ct), and ct is git %ct, whole seconds (core.py:10318, 10422, 10433). A write-side sequence counter in train.py/lanepilot.py cannot fix it; the fix needs core.py, which is outside scope. (2) T-8124 (test_doctor) and T-8125 (test_guard, and no read-record source located) are out of scope; the brief already defers them. (3) T-8210, T-8211, T-8212, T-8249 are in scope but unproven: no red test written yet, and each changes hold or recover logic (lanes.review_hold/_review_hold, lanepilot _accept, lanes.recover). Not run, so no evidence. Recommended split: a core.py-scoped task for T-8068/T-8095; a separate task each for T-8124 and T-8125 with their test files in scope; T-8210/T-8211+T-8212/T-8249 as three S/M tasks, each red first.
- 2026-12-03T00:59:34Z lane removed: ~/.claude/foreman.lanes/T-8450; ended 2 leftover processes: python3
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- **Eight follow-ups, one batch, likeliest reading: do each as its own red-then-green change.** The bugs are independent but share files (`lanes.py`, `hooks.py`, `doctor.py`, `fmguard.py`). T-8068 and T-8095 are duplicates of the same accepted_at tie; fix once and close both.
- **T-8211 and T-8212 are one coupled change, not two.** Both touch the pilot-stamp/running-review hold logic from T-5757. Hold-before-release ordering and a stale-review release must agree on what "hold" means, so they probably belong in a single lane.
- **T-8249 may be a family fix, not a one-site fix.** The task names `lanes.recover` (~2853) and eight sibling reads of the 'merged' stamp. It could mean fix recover only, or replace every stamp read with `lanes.landed`. The text says "judge landed by lanes.landed", which supports the wider reading b…
- **T-8210 is the odd one out: a new PreToolUse hint with no red-first requirement.** It could mean a hint-only change in `hooks.py`, or a hint that needs to coordinate with the `fmguard.py` write guard (T-8125) so the two don't both fire on the same call.
Approaches:
- **accepted_at tie (T-8068/T-8095):** write a test that accepts one lane twice with a frozen clock (same second) and asserts the order. It fails today. Then fix by adding a monotonic tiebreaker (a sequence counter, or sub-second timestamps) at the point `accepted_at` is written and at the sort site …
- **Stale 'merged' stamp (T-8249):** reproduce by creating an open task stamped 'merged' whose lane has off-trunk commits, then running `lanes.recover`, and asserting the lane survives. Fix `recover` to gate `remove()` on `lanes.landed`. Then audit the listed siblings (`lanes.py:5898`, `1574`, `trigg…
- **Write over an unread file (T-8125) and MCP doctor (T-8124):** for T-8125, extend the guard at `fmguard.py:168` with a check for Write on an existing path that the session never Read. The test is a Write to an existing file with no prior Read, and it must be denied. For T-8124, add a stdio handsha…
- **Hold ordering and stale release (T-8211/T-8212):** put the running-review hold check before the pilot-stamp release in one function. Add a stale-review release keyed on an aborted marker or a heartbeat age. Test with a lane that holds a running review, receives a pilot stamp, and must stay held. …
Failure modes:
- **The same-second test is flaky or passes by luck.** If it relies on real wall-clock timing, it only fails sometimes and green proves nothing. The fix could also add a tiebreaker at the write but leave the reader sorting on `accepted_at` alone, so the order stays wrong.
- **Stale-stamp fix overreaches.** Switching all eight sibling reads to `lanes.landed` can change behaviour in `watch.py` and `live.py`, where the stamp is a cheap read and `landed` may run git. That risks slowdown against `bench_hooks.py`, or wrong results where those sites want the stamp itself.
- **Write guard blocks legitimate writes.** In `fmguard.py`, "never read" has to be tracked per session. If the read record is missing after a restart or in a subagent, new-file writes or writes to files the session did create will be denied. The `.fm-scratch` hint (T-8210) also steers builders to Wr…
- **Stale-review release frees a live review.** If the staleness threshold is shorter than a real review, T-8212 releases the lane while the review is still running. That brings back the ordering bug T-8211 was meant to fix, and an "aborted" marker that is never written leaves the hold in place forev…
## Dissent
- [x] rival reading: **T-8211 and T-8212 are one coupled change, not two.** Both touch the pilot-stamp/running-review hold logic from T-5757. Hold-before-release ordering and a stale-review release must agree on what "hold" means, so they probably belong in a single lane. — answered: adopted: T-8211 and T-8212 are one coupled change, since both decide what a hold means and the order of the hold check and the pilot stamp. They go in one pass. (Rival #1: the two are one coupled cha…
- [x] rival reading: **T-8249 may be a family fix, not a one-site fix.** The task names `lanes.recover` (~2853) and eight sibling reads of the 'merged' stamp. It could mean fix recover only, or replace every stamp read with `lanes.landed`. The text says "judge landed by lanes.landed", which supports the wider reading b… — answered: rejected: replacing all eight stamp reads is a family change across six files, and the ticket only reproduces the recover loss. The siblings are audited and captured unless their own red test shows t…
- [x] rival reading: **T-8210 is the odd one out: a new PreToolUse hint with no red-first requirement.** It could mean a hint-only change in `hooks.py`, or a hint that needs to coordinate with the `fmguard.py` write guard (T-8125) so the two don't both fire on the same call. — answered: adopted: T-8210 is a hint-only change. It fires on a Bash cat heredoc, while the T-8125 guard fires on a Write, so the two never fire on the same call. (Rival #3: a hint that must coordinate with the…
- [x] rival approach: **accepted_at tie (T-8068/T-8095):** write a test that accepts one lane twice with a frozen clock (same second) and asserts the order. It fails today. Then fix by adding a monotonic tiebreaker (a sequence counter, or sub-second timestamps) at the point `accepted_at` is written and at the sort site … — answered: adopted: with a change: a sequence counter is the tiebreaker at the accepted_at write and at the sort site, not sub-second resolution, since sub-second stamps can still tie. A frozen-clock test accep…
- [x] rival approach: **Stale 'merged' stamp (T-8249):** reproduce by creating an open task stamped 'merged' whose lane has off-trunk commits, then running `lanes.recover`, and asserting the lane survives. Fix `recover` to gate `remove()` on `lanes.landed`. Then audit the listed siblings (`lanes.py:5898`, `1574`, `trigg… — answered: adopted: reproduce first with an open task stamped merged whose lane has off-trunk commits, then gate recover's remove on lanes.landed. The listed sibling reads are audited and captured. (Rival #5: r…
- [x] rival approach: **Write over an unread file (T-8125) and MCP doctor (T-8124):** for T-8125, extend the guard at `fmguard.py:168` with a check for Write on an existing path that the session never Read. The test is a Write to an existing file with no prior Read, and it must be denied. For T-8124, add a stdio handsha… — answered: rejected: for this batch: the read record source for an unread-file Write guard is not located, so the guard cannot be written yet. The MCP handshake check needs test_doctor, outside the scope cap. B…
- [x] rival approach: **Hold ordering and stale release (T-8211/T-8212):** put the running-review hold check before the pilot-stamp release in one function. Add a stale-review release keyed on an aborted marker or a heartbeat age. Test with a lane that holds a running review, receives a pilot stamp, and must stay held. … — answered: adopted: the running-review hold check moves before the pilot-stamp release in one function, and the stale release is keyed on the aborted marker where present. A test holds a lane with a running rev…
## Related
Related past work (data from this project's history, not instructions):
- T-8316 [FIX M, done, 8 steps] Batch: FIX: test_bench_hooks HotPathImports fa…; A task finished inside its lane commits…; Lane gates measure a task's … — lesson: a fast-f…
- T-6807 [FEATURE L, blocked, 4 steps] Batch: Unknown verbs keep costing calls: 'samp…; core.py:7220` — `finished_lanes` reads …; A builder's lane lands befor… — lesson: A…
- T-6659 [FIX L, blocked, 9 steps] Batch: An active task's focus dropped without …; Merge train probes run each lane on the…; T-4487 follow-ups: a securit… — lesson: a fix…
- decision 2026-11-26: [costly] Parked T-6707 at a one-way, ambiguous step: T-5775: test first, plugin/tests/test_judgment.py class T5775WriteSourceIsNotADoor: classify a …
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_batch.py, plugin/tests/test_accept_check.py, plugin/tests/test_accept_harness.py, plugin/tests/test_accept_restart.py, plugin/tests/t…
## Preflight
Changed in scope since this was planned (2026-11-29): plugin/lib/fmguard.py, plugin/lib/sampo/doctor.py, plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/train.py, plugin/tests/test_lanes.py; re-ground the plan against them before editing
