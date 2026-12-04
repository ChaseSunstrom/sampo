---
id: T-6698
type: FIX
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/localruns.py, plugin/lib/sampo/worksarm.py, plugin/lib/sampo/works.py, plugin/tests/test_localruns.py, plugin/tests/test_wants_hardening.py]
depends_on: []
source: discovered
created: 2026-11-26T01:50:31Z
updated: 2026-12-03T05:11:23Z
asked: derived
batch: [T-3914, T-4367, T-4389, T-4897, T-4941]
planned_by: run-plan
plan_verify: [python3 -m pytest plugin/tests/test_localruns.py -q, python3 -m pytest plugin/tests/test_wants_hardening.py -q]
base: c35970a19f252578736568347c958934f043e1ed
base_tree: 47fdd1e3dfb5e767ccfadb12546f037efd0e54a4
predict_minutes: 30
predict_attempts: 1
plan0_at: 2026-11-28T02:44:15Z
plan0_scope: [plugin/lib/sampo/localruns.py, plugin/lib/sampo/worksarm.py, plugin/lib/sampo/works.py, plugin/tests/test_localruns.py, plugin/tests/test_wants_hardening.py]
base_note: Calibration: this plan states Choice 60% where FIX M closes (372) held on the first finish 89% of the time: 29 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
builder_model: haiku
review_tree: da17f47d0b9d
changes_asked: lane-pilot
changes_asked_at: 2026-11-28T03:40:03Z
changes_asked_tree: df405bea9bac
ptier: risky
ptier_why: sensitive: sha1(
verified: strong
unproven: [meaning]
builder_returned: 2026-11-28T03:07:17Z
returned_tip: 38251e5dadcbc7224caed694943d4aa1f3a2dced
pilot_for: 2026-11-28T03:07:17Z
pilot_tip: 38251e5dadcbc7224caed694943d4aa1f3a2dced
pilot_code: a7a5d43c8df2
pilot_ok: [adversary:38251e5dadcbc7224caed694943d4aa1f3a2dced, edge:38251e5dadcbc7224caed694943d4aa1f3a2dced, operator:38251e5dadcbc7224caed694943d4aa1f3a2dced]
pilot_reason: 
pilot_done_at: 2026-11-28T05:31:58Z
pilot_exc_tip: 38251e5dadcbc7224caed694943d4aa1f3a2dced
pilot_exc_tries: 3
deferred_to: T-7582
deferred_tree: df405bea9bac
pilot_done_for: 2026-11-28T03:07:17Z
pilot_done_tip: 38251e5dadcbc7224caed694943d4aa1f3a2dced
pilot_outcome: accepted
reviewed_tip: 38251e5dadcbc7224caed694943d4aa1f3a2dced
accepted_tip: 38251e5dadcbc7224caed694943d4aa1f3a2dced
accepted_at: 1795860592.7
lane_stop: merged 2026-11-28T10:22:21Z
---
# Batch: A test run on 2026-11-06T02:25Z wrote a…; FIX: sampo code: a local model that spe…; FIX: sampo code's wants_work…
## Raw request
> T-3914: A test run on 2026-11-06T02:25Z wrote a state-fallback marker into the real ~/.local/state/foreman (default /nonexistent-home/state): some test runs Sampo with FOREMAN_HOME faked but HOME and XDG_STATE_HOME real; find it (grep tests for /nonexistent-home and state-fallback paths), isolate XDG_STATE_HOME in ForemanTestCase, and have sampo tidy name a marker whose default is not this home's
> T-4367: FIX: sampo code: a local model that spends a whole reply reasoning although the call was sent with thinking off ends the run ('model: reasoning used the whole budget: no text in 8192 tokens'): smith.complete_retrying retries an all-reasoning reply only when thinking was on (T-4210), so with think already False the ModelError is raised and the run is over. Seen 2026-11-11 exam s8-048 goal-rust-ea4f63, an ordinary action turn at step 2 of 8 under --reason off (1 of about 75 runs today). An all-reasoning reply with thinking off is a bad draw, not a state: ask once more (same messages, thinking off, a note 'no text although thinking was off: asked again'), and only a second one in a row ends the run; count it in the journal so the rate per model is known
> T-4389: FIX: sampo code's wants_work asks the planner's profile but gates on the worker's locality (run.guided), so a paid planner with a local worker pays a cloud call for it (the same slip T-4362's review found in the judge of a failure; one free-or-paid test, smith._free, for every such ask)
> T-4897: run.py's class kill paths (~2763, ~2768) swallow every killpg OSError but ESRCH/EPERM handling, hiding the failure T-4829 made visible in the orphan path; and the runner's cache may report a class green at the same code after run.py's helpers changed — check the cache key covers run.py
> T-4941: a test (or tool run) leaks Sampo's state-fallback marker into the real home: ~/.local/state/foreman/.foreman-state.json exists with a state folder under a FOREMAN_HOME of /fh4780 (no such folder); core._activate_fallback (core.py ~488-503) writes it when FOREMAN_HOME/state is unwritable and XDG_STATE_HOME/foreman is usable, so a test that sets FOREMAN_HOME but not HOME/XDG_STATE_HOME writes into the user's real XDG folder; the native fast path then defers every call on this machine (found by T-3608's builder). Find the writer (grep tests for FOREMAN_HOME without HOME or XDG_STATE_HOME isolation), isolate it, and add a run.py check that fails a run which creates or changes that real marker; do not delete the user's file without knowing what wrote it
> (a follow-up captured on T-3288)
## Interpretation
Reading 1: do T-3914, T-4367, T-4389, T-4897, T-4941 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6698. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-3914: A test run on 2026-11-06T02:25Z wrote a state-fallback marker into the real… works — verify with `python3 plugin/tests/run.py test_core -k StateFallbackIsolated`
- [x] T-4367: FIX: sampo code: a local model that spends a whole reply reasoning although the call was… works — verify with `python3 plugin/tests/run.py test_code_retry -k AllReasoningRetry`
- [x] T-4389: FIX: sampo code's wants_work asks the planner's profile but gates on the worker's… works — verify with `python3 plugin/tests/run.py test_smith_small -k WantsWorkLocality`
- [x] T-4897: run.py's class kill paths (~2763, ~2768) swallow every killpg OSError but ESRCH/EPERM… works — verify with `python3 plugin/tests/run.py test_run -k KillPathErrors`
- [x] T-4941: A test (or tool run) leaks Sampo's state-fallback marker into the real home:… works — verify with `python3 plugin/tests/run.py test_run -k FallbackMarkerLeak`
## Non-goals
## Approach (options → choice → why)
1. One test-first pass over all five members, then fixes in one tree: fails if the test-isolation fix (T-3914, T-4941) changes the state-fallback path that the native fast path reads, so the other members' runs see a different home; likely outcome: the isolation fix is the first change and the rest are checked after it. 2. use what exists: reuse ForemanTestCase for the home isolation, the existing complete_retrying loop for the reasoning retry, the existing run.guided and smith._free helpers for locality, and the existing killpg call sites for the kill paths: fails if the cache key in the runner omits run.py, in which case add run.py's hash to the key, which is part of T-4897. 3. do less: fix only the test-isolation leak (T-3914, T-4941) now and leave the model, locality and kill-path fixes for later: likely outcome: the leak stops, but the reasoning-only run still ends a run on the first bad draw. Choice 1 (60%): fix all five now, because the isolation fix is small and the other four are each a few lines behind existing helpers, and one gate and one review cover them at no extra cost.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/lanes.py, docs/map/ops-1.md, plugin/lib/sampo/cli.py, plugin/tests/test_worksarm.py, docs/map/files-lib-4.md; past FIXes T-6950.
## Execution prompt
## Steps
1. [x] T-3914: A test run on 2026-11-06T02:25Z wrote a state-fallback marker into the real…
2. [x] T-4367: FIX: sampo code: a local model that spends a whole reply reasoning although the call was…
3. [x] T-4389: FIX: sampo code's wants_work asks the planner's profile but gates on the worker's…
4. [x] T-4897: run.py's class kill paths (~2763, ~2768) swallow every killpg OSError but ESRCH/EPERM…
5. [x] T-4941: A test (or tool run) leaks Sampo's state-fallback marker into the real home:…
## Resume here
<!-- auto -->
- 2026-11-28T03:01:49Z steps 5/5 done
- git: foreman/T-6698; 7 uncommitted: plugin/lib/sampo/smith.py, plugin/tests/helpers.py, plugin/tests/run.py, plugin/tests/test_code_retry.py, plugin/tests/test_core.py, plugin/tests/test_run.py, plugin/tests/test_smith_small.py
- touched since last checkpoint: plugin/lib/sampo/smith.py, plugin/tests/helpers.py, plugin/tests/run.py, plugin/tests/test_code_retry.py, plugin/tests/test_core.py, plugin/tests/test_run.py, plugin/tests/test_smith_small.py
## Docs impact
none: the change is test harness and retry internals; no doc describes them
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_core -k StateFallbackIsolated` → exit 0 · Ran 2 tests in 1.0s (1 jobs, 16 at a time; slowest: StateFallbackIsolated 0s; cpu 0.9 s) / OK [ran] [tree 023927514824] [world c30dcdb9a4] (2026-11-28T02:49:55Z)
- (step 2) `python3 plugin/tests/run.py test_code_retry -k AllReasoningRetry` → exit 0 · Ran 3 tests in 1.0s (1 jobs, 16 at a time; slowest: AllReasoningRetry 0s; cpu 0.9 s) / OK [ran] [tree 023927514824] [world c30dcdb9a4] (2026-11-28T02:49:57Z)
- (step 3) `python3 plugin/tests/run.py test_smith_small -k WantsWorkLocality` → exit 0 · Ran 4 tests in 1.0s (1 jobs, 16 at a time; slowest: WantsWorkLocality 0s; cpu 0.9 s) / OK [ran] [tree 023927514824] [world c30dcdb9a4] (2026-11-28T02:49:59Z)
- (step 4) `python3 plugin/tests/run.py test_run -k KillPathErrors` → exit 0 · Ran 3 tests in 1.0s (1 jobs, 16 at a time; slowest: KillPathErrors 0s; cpu 0.8 s) / OK [ran] [tree 023927514824] [world c30dcdb9a4] (2026-11-28T02:50:00Z)
- (step 5) `python3 plugin/tests/run.py test_run -k FallbackMarkerLeak` → exit 0 · Ran 3 tests in 1.0s (1 jobs, 16 at a time; slowest: FallbackMarkerLeak 0s; cpu 0.8 s) / OK [ran] [tree 023927514824] [world c30dcdb9a4] (2026-11-28T02:50:02Z)
- (step 3) `python3 plugin/tests/run.py test_smith_small -k WantsWorkLocality` → ✗ exit 1 · Ran 4 tests in 6.8s (1 jobs, 16 at a time; slowest: WantsWorkLocality 0s; cpu 6.4 s) / FAILED (1 classes: test_smith_small.WantsWorkLocality) (start tree + this task's tests) [ran] [tree 73a1e13d3b50] [world c30dcdb9a4] (2026-11-28T03:03:30Z)
- (step 3) `python3 plugin/tests/run.py test_smith_small -k WantsWorkLocality` → exit 0 · Ran 4 tests in 1.6s (1 jobs, 16 at a time; slowest: WantsWorkLocality 0s; cpu 1.3 s) / OK [ran] [tree 73a1e13d3b50] [world c30dcdb9a4] (2026-11-28T03:03:30Z)
- (step 1) `python3 plugin/tests/run.py test_core -k StateFallbackIsolated` → exit 0 · Ran 2 tests in 6.6s (1 jobs, 16 at a time; slowest: StateFallbackIsolated 0s; cpu 6.2 s) / OK (start tree + this task's tests) [ran] [tree 73a1e13d3b50] [world c30dcdb9a4] (2026-11-28T03:03:43Z)
- (step 1) `python3 plugin/tests/run.py test_core -k StateFallbackIsolated` → exit 0 · Ran 2 tests in 1.7s (1 jobs, 16 at a time; slowest: StateFallbackIsolated 0s; cpu 1.3 s) / OK [ran] [tree 73a1e13d3b50] [world c30dcdb9a4] (2026-11-28T03:03:43Z)
- (step 2) `python3 plugin/tests/run.py test_code_retry -k AllReasoningRetry` → ✗ exit 1 · Ran 3 tests in 7.0s (1 jobs, 16 at a time; slowest: AllReasoningRetry 0s; cpu 6.4 s) / FAILED (1 classes: test_code_retry.AllReasoningRetry) (start tree + this task's tests) [ran] [tree 73a1e13d3b50] [world c30dcdb9a4] (2026-11-28T03:03:53Z)
- (step 2) `python3 plugin/tests/run.py test_code_retry -k AllReasoningRetry` → exit 0 · Ran 3 tests in 1.7s (1 jobs, 16 at a time; slowest: AllReasoningRetry 0s; cpu 1.3 s) / OK [ran] [tree 73a1e13d3b50] [world c30dcdb9a4] (2026-11-28T03:03:53Z)
- (ac 1) `timeout 300 python3 plugin/tests/run.py test_core -k StateFallbackIsolated 2>&1 | grep -v '^{"' | grep -E "^(FAIL|ERROR|OK|FAILED|Ran|AssertionError)" | head -8` → ✗ exit 1 · Ran 2 tests in 1.9s (1 jobs, 16 at a time; slowest: StateFallbackIsolated 0s; cpu 1.3 s) / FAILED (1 classes: test_core.StateFallbackIsolated) [ran] [tree 8f87010d3510] [world c30dcdb9a4] (2026-11-28T03:04:04Z)
- (step 4) `python3 plugin/tests/run.py test_run -k KillPathErrors` → ✗ exit 1 · Ran 3 tests in 6.6s (1 jobs, 16 at a time; slowest: KillPathErrors 0s; cpu 6.1 s) / FAILED (1 classes: test_run.KillPathErrors) (start tree + this task's tests) [ran] [tree 73a1e13d3b50] [world c30dcdb9a4] (2026-11-28T03:04:24Z)
- (step 4) `python3 plugin/tests/run.py test_run -k KillPathErrors` → exit 0 · Ran 3 tests in 1.5s (1 jobs, 16 at a time; slowest: KillPathErrors 0s; cpu 1.2 s) / OK [ran] [tree 73a1e13d3b50] [world c30dcdb9a4] (2026-11-28T03:04:24Z)
- (step 5) `python3 plugin/tests/run.py test_run -k FallbackMarkerLeak` → ✗ exit 1 · Ran 3 tests in 6.8s (1 jobs, 16 at a time; slowest: FallbackMarkerLeak 0s; cpu 6.2 s) / FAILED (1 classes: test_run.FallbackMarkerLeak) (start tree + this task's tests) [ran] [tree 73a1e13d3b50] [world c30dcdb9a4] (2026-11-28T03:04:34Z)
- (step 5) `python3 plugin/tests/run.py test_run -k FallbackMarkerLeak` → exit 0 · Ran 3 tests in 1.5s (1 jobs, 16 at a time; slowest: FallbackMarkerLeak 0s; cpu 1.3 s) / OK [ran] [tree 73a1e13d3b50] [world c30dcdb9a4] (2026-11-28T03:04:34Z)
- (audit intent) `fm-reviewer pass on audits/T-6698.review.md, intent lens` → two intent items fixed: retry note wording when sent with thinking off, journal model field; both asserted in AllReasoningRetry [tree 73a1e13d3b50] (2026-11-28T03:04:53Z)
- (audit edge) `fm-reviewer pass, edge lens` → live session marker during a test run: accepted, markers only when the state folder is unwritable [tree 73a1e13d3b50] (2026-11-28T03:04:53Z)
- (audit adversary) `fm-reviewer pass, adversary lens` → sinks cleared (kill_group int pid); temp-dir fallbacks and os._exit path captured as follow-ups [tree 73a1e13d3b50] (2026-11-28T03:04:54Z)
- (audit operator) `fm-reviewer pass, operator lens` → all-profile retry bounded to one call; kept, as non-think=False calls already retried on any profile [tree 73a1e13d3b50] (2026-11-28T03:04:54Z)
- (audit maintainer) `fm-reviewer pass, maintainer lens` → dead FOREMAN_STATE_FALLBACK setting removed from test_core [tree 73a1e13d3b50] (2026-11-28T03:04:55Z)
- (ac 1) `python3 plugin/tests/run.py test_core -k StateFallbackIsolated` → exit 0 · reused: the same command passed on this tree and world at 2026-11-28T03:03:43Z [ran] [tree 73a1e13d3b50] [world c30dcdb9a4] (2026-11-28T03:05:32Z)
- (ac 2) `python3 plugin/tests/run.py test_code_retry -k AllReasoningRetry` → exit 0 · reused: the same command passed on this tree and world at 2026-11-28T03:03:53Z [ran] [tree 73a1e13d3b50] [world c30dcdb9a4] (2026-11-28T03:05:32Z)
- (ac 3) `python3 plugin/tests/run.py test_smith_small -k WantsWorkLocality` → exit 0 · reused: the same command passed on this tree and world at 2026-11-28T03:03:30Z [ran] [tree 73a1e13d3b50] [world c30dcdb9a4] (2026-11-28T03:05:32Z)
- (ac 4) `python3 plugin/tests/run.py test_run -k KillPathErrors` → exit 0 · reused: the same command passed on this tree and world at 2026-11-28T03:04:24Z [ran] [tree 73a1e13d3b50] [world c30dcdb9a4] (2026-11-28T03:05:32Z)
- (ac 5) `python3 plugin/tests/run.py test_run -k FallbackMarkerLeak` → exit 0 · reused: the same command passed on this tree and world at 2026-11-28T03:04:34Z [ran] [tree 73a1e13d3b50] [world c30dcdb9a4] (2026-11-28T03:05:32Z)
- (audit intent) `fm-reviewer pass on the audit brief, five lenses; the reviewer's intent items and the dead setting fixed; the rest captured or decided` → two items fixed (note wording, journal model), both asserted [tree 73a1e13d3b50] (2026-11-28T03:05:32Z)
- (audit edge) `fm-reviewer pass on the audit brief, five lenses; the reviewer's intent items and the dead setting fixed; the rest captured or decided` → live-session marker edge accepted (markers only when the state folder is unwritable) [tree 73a1e13d3b50] (2026-11-28T03:05:32Z)
- (audit adversary) `fm-reviewer pass on the audit brief, five lenses; the reviewer's intent items and the dead setting fixed; the rest captured or decided` → sinks cleared; temp-dir fallbacks and os._exit path captured [tree 73a1e13d3b50] (2026-11-28T03:05:32Z)
- (audit operator) `fm-reviewer pass on the audit brief, five lenses; the reviewer's intent items and the dead setting fixed; the rest captured or decided` → all-profile retry bounded to one call; kept [tree 73a1e13d3b50] (2026-11-28T03:05:32Z)
- (audit maintainer) `fm-reviewer pass on the audit brief, five lenses; the reviewer's intent items and the dead setting fixed; the rest captured or decided` → dead FOREMAN_STATE_FALLBACK removed [tree 73a1e13d3b50] (2026-11-28T03:05:32Z)
- (audit intent) `fm-reviewer pass on the audit brief, five lenses; the reviewer's intent items and the dead setting fixed; the rest captured or decided` → two items fixed (note wording, journal model), both asserted [tree 73a1e13d3b50] (2026-11-28T03:05:59Z)
- (audit edge) `fm-reviewer pass on the audit brief, five lenses; the reviewer's intent items and the dead setting fixed; the rest captured or decided` → live-session marker edge accepted (markers only when the state folder is unwritable) [tree 73a1e13d3b50] (2026-11-28T03:05:59Z)
- (audit adversary) `fm-reviewer pass on the audit brief, five lenses; the reviewer's intent items and the dead setting fixed; the rest captured or decided` → sinks cleared; temp-dir fallbacks and os._exit path captured [tree 73a1e13d3b50] (2026-11-28T03:05:59Z)
- (audit operator) `fm-reviewer pass on the audit brief, five lenses; the reviewer's intent items and the dead setting fixed; the rest captured or decided` → all-profile retry bounded to one call; kept [tree 73a1e13d3b50] (2026-11-28T03:05:59Z)
- (audit maintainer) `fm-reviewer pass on the audit brief, five lenses; the reviewer's intent items and the dead setting fixed; the rest captured or decided` → dead FOREMAN_STATE_FALLBACK removed [tree 73a1e13d3b50] (2026-11-28T03:05:59Z)
- (ac 1) `python3 plugin/tests/run.py test_core -k StateFallbackIsolated` → exit 0 · Ran 2 tests in 1.6s (1 jobs, 16 at a time; slowest: StateFallbackIsolated 0s; cpu 1.3 s) / OK [ran] [tree da17f47d0b9d34965df2e8bd366540bef9c0532d] [world c30dcdb9a4] (2026-11-28T03:07:29Z)
- (ac 2) `python3 plugin/tests/run.py test_code_retry -k AllReasoningRetry` → exit 0 · Ran 3 tests in 1.6s (1 jobs, 16 at a time; slowest: AllReasoningRetry 0s; cpu 1.3 s) / OK [ran] [tree da17f47d0b9d34965df2e8bd366540bef9c0532d] [world c30dcdb9a4] (2026-11-28T03:07:29Z)
- (ac 3) `python3 plugin/tests/run.py test_smith_small -k WantsWorkLocality` → exit 0 · Ran 4 tests in 1.6s (1 jobs, 16 at a time; slowest: WantsWorkLocality 0s; cpu 1.3 s) / OK [ran] [tree da17f47d0b9d34965df2e8bd366540bef9c0532d] [world c30dcdb9a4] (2026-11-28T03:07:29Z)
- (ac 4) `python3 plugin/tests/run.py test_run -k KillPathErrors` → exit 0 · Ran 3 tests in 1.5s (1 jobs, 16 at a time; slowest: KillPathErrors 0s; cpu 1.3 s) / OK [ran] [tree da17f47d0b9d34965df2e8bd366540bef9c0532d] [world c30dcdb9a4] (2026-11-28T03:07:29Z)
- (ac 5) `python3 plugin/tests/run.py test_run -k FallbackMarkerLeak` → exit 0 · Ran 3 tests in 1.5s (1 jobs, 16 at a time; slowest: FallbackMarkerLeak 0s; cpu 1.3 s) / OK [ran] [tree da17f47d0b9d34965df2e8bd366540bef9c0532d] [world c30dcdb9a4] (2026-11-28T03:07:29Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree da17f47d0b9d] (2026-11-28T03:46:26Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree da17f47d0b9d] (2026-11-28T03:46:26Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree da17f47d0b9d] (2026-11-28T03:46:26Z)
- (audit intent) `fm audit run (findings deferred to T-7582)` → ok [tree df405bea9bac] (2026-11-28T04:39:14Z)
- (audit maintainer) `fm audit run (findings deferred to T-7582)` → ok [tree df405bea9bac] (2026-11-28T04:39:15Z)
- (audit intent) `fm audit run (findings deferred to T-7582)` → ok [tree df405bea9bac] (2026-11-28T05:31:56Z)
- (audit maintainer) `fm audit run (findings deferred to T-7582)` → ok [tree df405bea9bac] (2026-11-28T05:31:56Z)
- (audit adversary) `fm audit run (cached verdict)` → ok [tree df405bea9bac] (2026-11-28T10:09:49Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree df405bea9bac] (2026-11-28T10:09:49Z)
- (audit operator) `fm audit run (cached verdict)` → ok [tree df405bea9bac] (2026-11-28T10:09:49Z)
- (audit intent) `fm audit run (findings deferred to T-7582)` → ok [tree df405bea9bac] (2026-11-28T10:09:49Z)
- (audit maintainer) `fm audit run (findings deferred to T-7582)` → ok [tree df405bea9bac] (2026-11-28T10:09:50Z)
## Log
- 2026-11-26T01:50:31Z created
- 2026-11-27T14:07:21Z planning pass: wrote approach, criteria from one model call
- 2026-11-27T14:07:29Z planning pass: scope plugin/lib/sampo/localruns.py, plugin/lib/sampo/worksarm.py, plugin/lib/sampo/works.py, plugin/tests/test_localruns.py, plugin/tests/test_wants_hardening.py
- 2026-11-28T02:44:13Z lane: ~/.claude/foreman.lanes/T-6698 on foreman/T-6698
- 2026-11-28T02:44:15Z focused
- 2026-11-28T02:44:15Z predicted from its closes: 30 min, 1 attempt(s)
- 2026-11-28T02:49:50Z criterion 1 verify: `python3 plugin/tests/run.py test_foreman -k StateFallbackIsolated` → `python3 plugin/tests/run.py test_core -k StateFallbackIsolated`
- 2026-11-28T02:49:50Z criterion 2 verify: `python3 plugin/tests/run.py test_smith -k AllReasoningRetry` → `python3 plugin/tests/run.py test_code_retry -k AllReasoningRetry`
- 2026-11-28T02:49:50Z criterion 3 verify: `python3 plugin/tests/run.py test_run -k WantsWorkLocality` → `python3 plugin/tests/run.py test_smith_small -k WantsWorkLocality`
- 2026-11-28T02:49:51Z criterion 5 verify: `python3 plugin/tests/run.py test_core -k FallbackMarkerLeak` → `python3 plugin/tests/run.py test_run -k FallbackMarkerLeak`
- 2026-11-28T02:59:37Z scope: T-3914/T-4941/T-4897 need the test harness (helpers.py, run.py, test_run.py, test_core.py); T-4367 and T-4389 need smith.py and their test modules (test_code_retry.py, test_smith_small.py); the criteria name them
- 2026-11-28T03:02:51Z hypothesis: the reviewer's intent items (note wording for think=False, journal lacks model) are real; fix both, then assert them in AllReasoningRetry; rules out: no behaviour change beyond text and a log field
- 2026-11-28T03:05:15Z scope: after the last edits, helpers.py, run.py and smith.py changed for T-3914, T-4941, T-4897 and T-4367/T-4389 (the criteria name them); test_core, test_run, test_code_retry, test_smith_small hold the tests
- 2026-11-28T03:05:15Z follow-ups settled: f-74669c54 captured T-7561
- 2026-11-28T03:06:08Z affected tests waived: the affected set is 725 of 746 files, too many for a close: the touched modules ran here (test_run, test_core, test_code_retry, test_smith_small, test_code, test_smith_budget: 748 and 815 tests, 4 cla
- 2026-11-28T03:06:12Z done
- 2026-11-28T03:06:25Z committed a4c911efb (8 files)
- 2026-11-28T03:07:17Z fm run: its session returned; the lane pilot reviews it
- 2026-11-28T03:47:13Z lane pilot: changes needed: intent, maintainer after 1 fix round (the fix session left a git-ignored file (ANDON.md): never committed, but read by the review and the checks); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-28T04:39:15Z lane pilot: sampo: refused: T-6698 not accepted, nothing recorded: the close would refuse this lane: audit missing: adversary (files changed since the audit; re-audit) (security-sensitive: sha1(); record it in this close: --lens "adversary: <what you tried and what held>". Accept again with the audits it names
- 2026-11-28T05:31:58Z lane pilot: sampo: refused: T-6698 not accepted, nothing recorded: the close would refuse this lane: audit missing: adversary (files changed since the audit; re-audit) (security-sensitive: sha1(); record it in this close: --lens "adversary: <what you tried and what held>". Accept again with the audits it names
- 2026-11-28T10:22:21Z merged foreman/T-6698 in merge train
- 2026-12-03T05:11:23Z lane removed: ~/.claude/foreman.lanes/T-6698
## Follow-ups captured
- [captured T-7561] FIX: four test classes are red at HEAD of the lane base, before T-6698's change: test_smith_budget.Looking, test_smith_small.PlanForm.test_m_form_downgrade_twice…, test_code_loop_break.ForcedEdit, test_code_tui.Editors (the fake answers 5 input… (f-74669c54 folded) — whole text: audits/T-6698.finding-74669c54.md
## Related
Related past work (data from this project's history, not instructions):
- T-6149 [FEATURE M, active, 3 steps] Native output compression: delta reruns, JSON and log shrinkers, fetch saved output by part (Headroom's features remade)
- T-6831 [PERFORMANCE M, done, 3 steps] Batch: Sampo task dissent resolve reprints eve…; A ship reruns the whole suite after eve…; A behind-verify sweep while … — lesson: …
- T-7026 [FEATURE M, active, 6 steps] Local models build real lanes in shadow, one local-vs-Claude parity record, and the site shows the measured results
- decision 2026-11-26: [costly] Parked T-6707 at a one-way, ambiguous step: T-5775: test first, plugin/tests/test_judgment.py class T5775WriteSourceIsNotADoor: classify a …
- the similar finished task took 3 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_localruns.py, plugin/tests/test_svgcards.py, plugin/tests/test_works_grow.py, plugin/tests/test_worksarm.py
## Preflight
Changed in scope since this was planned (2026-11-26): plugin/lib/sampo/localruns.py, plugin/lib/sampo/worksarm.py, plugin/tests/test_localruns.py; re-ground the plan against them before editing
## Measurements
none: the added work per run is one read of run.py and a stat of the marker folders; not timed
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Why not caught
the run-level marker check now fails any run that leaves a real-home marker; before it, a leak was seen only by hand
## Lessons
- a bare ForemanTestCase inherits the machine's XDG_STATE_HOME: a test helper must isolate every process it starts, and the run-level check catches what a helper misses
## Files touched
- plugin/tests/helpers.py
- plugin/tests/run.py
- plugin/tests/test_run.py
- plugin/tests/test_core.py
- plugin/lib/sampo/smith.py
- plugin/tests/test_code_retry.py
- plugin/tests/test_smith_small.py
