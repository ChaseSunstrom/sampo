---
id: T-4532
type: RESEARCH
tier: S
status: done
priority: normal
scope: [plugin/hooks/wait-timer, plugin/lib/sampo/livegate.py, plugin/tests/test_wait_deadline.py]
depends_on: []
source: followup
created: 2026-11-12T23:30:03Z
updated: 2026-12-01T06:09:20Z
plan_verify: [python3 plugin/tests/run.py test_wait_deadline]
base: dd48616afac59521641da8d4f7ffcf9308e96e72
base_tree: e482c42ae474626d3635a6e3a84292512df54fc5
predict_minutes: 4
predict_attempts: 1
plan0_at: 2026-12-01T04:39:13Z
plan0_scope: [plugin/hooks/wait-timer, plugin/lib/sampo/livegate.py, plugin/tests/test_wait_deadline.py]
builder_model: haiku
ptier: small
ptier_why: claimed S
verified: strong
unproven: [meaning, research-uncited]
pilot_for: tip:d74c34c52597526fdf6ae711688b2cc8737bce83
review_tree: 94f4d4fb2e5d
reviewed_tip: d74c34c52597526fdf6ae711688b2cc8737bce83
accepted_tip: d74c34c52597526fdf6ae711688b2cc8737bce83
accepted_at: 1796101895.6
pilot_outcome: accepted
pilot_reason: 
pilot_done_for: tip:d74c34c52597526fdf6ae711688b2cc8737bce83
pilot_done_tip: d74c34c52597526fdf6ae711688b2cc8737bce83
pilot_done_at: 2026-12-01T05:11:40Z
builder_returned: 2026-12-01T05:36:04Z
returned_tip: d74c34c52597526fdf6ae711688b2cc8737bce83
lane_stop: merged 2026-12-01T06:05:22Z
---
# RESEARCH: confirm in a live session that Claude Code wakes an idle session when T-4525's…
## Raw request
> RESEARCH: confirm in a live session that Claude Code wakes an idle session when T-4525's asyncRewake Stop hook exits 2 (start a background job that never ends with a short FOREMAN_WAIT_LIMIT_S, end the turn, watch for the wake line); if the Stop event does not honour it, add the fallback (the wait's last line tells the session to arm its own deadline)
## Interpretation
- Reading 1 (chosen): confirm in a live Claude Code session that an idle session wakes when T-4525's asyncRewake Stop hook exits 2 (a background job that never ends, a short FOREMAN_WAIT_LIMIT_S, end the turn, watch for the wake line). - Reading 2 (ruled out): trust the docs and add the fallback now. Ruled out: no live evidence yet.
## Assumptions (confidence)
## Acceptance criteria
- [x] the research note for the live wake check is saved — verify with `sampo research show asyncrewake-wake`
## Non-goals
## Approach (options → choice → why)
- Option A (chosen, 80%): run the live probe and save the result as a research note named asyncrewake-wake. - Option B: add the fallback now (the wait's last line arms its own deadline). Deferred until the probe says the hook does not wake the session. - Option C: skip the check. Rejected: the wake is the feature. - use-what-exists: the asyncRewake Stop hook from T-4525 (test_wait_deadline.py references it). - do-less: note the open question only. Rejected: the probe is cheap.
## Risks and rollback
A live probe leaves a background job running; it must end with the test. Rollback: none needed, research only.
## Execution prompt
## Steps
1. [x] Run the live probe as the request describes and record whether the wake line appears.
2. [x] If the Stop event does not wake the session, write the fallback decision into the note and capture a fix task.
3. [x] Save the note with `sampo research` under the name asyncrewake-wake.
4. [x] Close with `sampo task finish` and the lens 'edge: the probe job is killed when the probe ends'.
## Resume here
## Docs impact
## Verification evidence
- (step 1) `grep -c 'Stop hook blocking error from command .Stop.: WAKE-PROBE-LINE' ~/.claude/projects/-home-~--cache-sampo-probe-T4532-proj/fd3a5595-dd4e-422b-a5ac-f4c515eabc77.jsonl` → ✗ exit 1 · 0 [ran] [tree daecfa475695] [world c30dcdb9a4] (2026-12-01T04:45:34Z)
- (step 1) `grep -c 'WAKE-PROBE-LINE: the Stop hook' ~/.claude/projects/-home-~--cache-sampo-probe-T4532-proj/fd3a5595-dd4e-422b-a5ac-f4c515eabc77.jsonl` → exit 0 · 4 [ran] [tree daecfa475695] [world c30dcdb9a4] (2026-12-01T04:45:39Z)
- (ac 1) `sampo research show asyncrewake-wake | grep -c 'Answer: yes'` → exit 0 · 1 [ran] [tree daecfa475695] [world c30dcdb9a4] (2026-12-01T04:45:39Z)
- (step 2) `sampo research show asyncrewake-wake | grep -c 'Fallback decision: Not needed'` → ✗ exit 1 · 0 [ran] [tree daecfa475695] [world c30dcdb9a4] (2026-12-01T04:45:45Z)
- (step 3) `sampo research show asyncrewake-wake | grep -c 'Live check'` → exit 0 · 1 [ran] [tree daecfa475695] [world c30dcdb9a4] (2026-12-01T04:45:45Z)
- (step 4) `python3 plugin/tests/run.py test_wait_deadline` → exit 0 · Ran 0 tests in 14.8s (0 jobs, 14 at a time; slowest: ; cpu 11.9 s); 26 more green in the cache / OK [ran] [tree daecfa475695] [world c30dcdb9a4] (2026-12-01T04:46:01Z)
- (step 2) `sampo research show asyncrewake-wake | grep -c 'Fallback decision'` → exit 0 · 1 [ran] [tree daecfa475695] [world c30dcdb9a4] (2026-12-01T04:46:04Z)
- (ac 1) `sampo research show asyncrewake-wake` → exit 0 · ## Cleanup / The tmux server, the Claude session, the probe hook, and the `sleep 100000` background job were all gone after the session was killed. Nothing was left running. [ran] [tree daecfa475695] [world c30dcdb9a4] (2026-12-01T04:46:22Z)
- (audit edge) `self: research only, no repo edits; probe transcript, the saved note and the verify suite re-read` → the probe job is killed when the probe ends: yes, the sleep 100000 job and the tmux session were gone after the session was killed (ps and tmux ls checked) [tree daecfa475695] (2026-12-01T04:46:22Z)
- (audit self) `self: research only, no repo edits; probe transcript, the saved note and the verify suite re-read` → no findings [tree daecfa475695] (2026-12-01T04:46:22Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 94f4d4fb2e5d] (2026-12-01T05:11:12Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 94f4d4fb2e5d] (2026-12-01T05:11:13Z)
- (ac 1) `sampo research show asyncrewake-wake` → exit 0 · ## Cleanup / The tmux server, the Claude session, the probe hook, and the `sleep 100000` background job were all gone after the session was killed. Nothing was left running. [ran] [tree 94f4d4fb2e5d41ee18de7060fefd9a37c078e6b7] [world c30dcdb9a4] (2026-12-01T05:36:06Z)
## Log
- 2026-11-12T23:30:03Z created
- 2026-12-01T03:54:50Z planning pass: scope plugin/hooks/wait-timer, plugin/lib/sampo/livegate.py, plugin/tests/test_wait_deadline.py
- 2026-12-01T04:39:07Z lane: ~/.claude/foreman.lanes/T-4532 on foreman/T-4532
- 2026-12-01T04:39:13Z focused
- 2026-12-01T04:39:13Z predicted from its closes: 4 min, 1 attempt(s)
- 2026-12-01T04:46:26Z done
- 2026-12-01T04:46:35Z committed d74c34c525 (1 file)
- 2026-12-01T05:36:04Z fm run: its session returned; the lane pilot reviews it
- 2026-12-01T06:05:22Z merged foreman/T-4532 in merge train
- 2026-12-01T06:09:20Z lane removed: ~/.claude/foreman.lanes/T-4532
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-7060 [FEATURE M, planned, 4 steps] Sentinel: the lead knows of a pipeline breakage within seconds, at no token cost while healthy — lesson: Test fixtures must name the…
- T-9121 [FIX M, active, 4 steps] Headless claude sessions Sampo starts leave their tool shells' runs alive after exit: orphaned test runs held 12.4 GB and froze the deskt…
- T-8697 [FIX L, blocked, 3 steps] Returned-and-stuck lanes: record why builders stop, measure the backlog honestly — lesson: A read cap that ends the start search must no…
- decision 2026-11-30: A broken background-call Post keeps its typing stamp running under the fallback and names no job id
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_check.py, plugin/tests/test_affected_hubs.py, plugin/tests/test_affected_rules.py, plugin/tests/test_agents.py, plugin/tests/test_aud…
## Preflight
Changed in scope since this was planned (2026-11-12): plugin/hooks/wait-timer, plugin/lib/sampo/livegate.py, plugin/tests/test_wait_deadline.py; re-ground the plan against them before editing
## Decision
Recommendation: keep the asyncRewake Stop hook (T-4525) as built; no fallback. Its exit-2 wake reached an idle session in Claude Code 2.1.333. Would change if: the real wait-timer fails the same live check, or a repeat wake shows up for a job already named (the repeat guard in wait-timer is unverified live).
## Plan gaps
- failed first: step 1 Run the live probe as the request describes and record whether the wake line appears.
- failed first: step 2 If the Stop event does not wake the session, write the fallback decision into the note and capture …
