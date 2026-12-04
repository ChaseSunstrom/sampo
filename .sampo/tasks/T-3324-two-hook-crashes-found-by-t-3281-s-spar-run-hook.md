---
id: T-3324
type: FIX
tier: S
status: done
priority: normal
scope: [plugin/lib/sampo/hooks.py, plugin/tests/test_hooks.py, plugin/tests/test_breaker.py]
depends_on: []
source: discovered
created: 2026-11-06T04:30:12Z
updated: 2026-11-18T11:38:25Z
base: b3a6f450dbaf518f159e30396e09f61330310d82
base_tree: 0200ff70c8ef605015f89f1ee5e4dece548ea0ba
predict_minutes: 2
predict_attempts: 1
plan0_at: 2026-11-06T05:52:11Z
plan0_scope: [plugin/lib/sampo/hooks.py, plugin/tests/test_hooks.py]
builder_returned: 2026-11-06T06:48:23Z
lane_stop: merged 2026-11-18T10:02:06Z
lane_verified: 5391ad6bd81129f65581e5392299ea27a974f63d
verified: ok
unproven: [meaning, typed]
---
# Two hook crashes the spar fuzzer found are clean refusals
## Raw request
> Two hook crashes found by T-3281's spar run: hooks.py:1417 meta.pop('resume_after_reload') has no default and raises KeyError; hooks.py:130 json.loads on hook stdin is unguarded, so malformed input is a traceback, not a clean refusal. Test each with the malformed payload
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] malformed JSON on a hook's stdin exits cleanly with a one-line refusal, no traceback (hooks.py:~130); meta without resume_after_reload no longer raises KeyError (hooks.py:~1417) — verify with `python3 plugin/tests/run.py test_hooks`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] two failing tests with the malformed payloads
2. [x] guard json.loads; pop with a default
## Resume here
## Docs impact
none: the diff changed only hooks.py and its test.
## Verification evidence
- (step 2) `python3 plugin/tests/run.py test_hooks` → exit 0 · Ran 261 tests in 305.1s (153 jobs, 16 at a time; slowest: SessionStart.test_budget_holds_with_large_queue 27s, Approvals 26s, UserPromptSubmit 25s) / OK (ran] (tree fd3904144fd6] (world 2f1906870a] (2026-11-06T05:58:47Z)
- (step 1) `python3 plugin/tests/run.py test_hooks.SparCrashes` → exit 0 · Ran 2 tests in 207.5s (1 jobs, 16 at a time; slowest: SparCrashes 4s) / OK (ran] (tree fd3904144fd6] (world 2f1906870a] (2026-11-06T05:58:53Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_compact test_core test_doctor test_hooks test_left_out test_models test_rename_scan && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → ✗ exit 1 · Ran 630 tests in 981.6s (376 jobs, 16 at a time; slowest: SessionStart.test_budget_holds_with_large_queue 12s, NoTaskGateMulti.test_at_stop_the_requests_with_evidence_close_when_every_python_start_tak (ran] (tree 70abc01ad1ea] (world 2f1906870a] (2026-11-06T06:34:44Z)
- (step 2) `python3 plugin/tests/run.py test_hooks` → exit 0 · Ran 263 tests in 976.1s (249 jobs, 16 at a time; slowest: SessionStart.test_budget_holds_with_large_queue 12s, NoTaskGateMulti.test_at_stop_the_requests_with_evidence_close_when_every_python_start_tak (ran] (tree 70abc01ad1ea] (world 2f1906870a] (2026-11-06T06:36:54Z)
- (step 2) `python3 plugin/tests/run.py test_compact test_core test_doctor test_left_out test_models test_rename_scan` → ✗ exit 1 · Ran 372 tests in 608.9s (104 jobs, 16 at a time; slowest: ConfidenceRoutes 9s, Bench 8s, RenameScan.test_no_fm_only_command_regex 6s) / FAILED (1 classes: test_left_out.LeftOut) (ran] (tree 70abc01ad1ea] (world 2f1906870a] (2026-11-06T06:47:12Z)
- (step 2) `python3 plugin/tests/run.py test_breaker test_cost test_hooks` → exit 0 · Ran 329 tests in 72.3s (268 jobs, 16 at a time; slowest: NoTaskGateMulti.test_at_stop_the_requests_with_evidence_close_when_every_python_start_takes_0_4_s 7s, Breaker.test_three_failures_pause_an_even [ran] [tree 259b40ba4f35] [world 3c28630d6b] (2026-11-08T17:47:52Z)
- (audit self) `re-read the lane diff after 000d31f3e: test_breaker.bad() now plants a json.loads fault via a sitecustomize on PYTHONPATH (the helpers.slow_start trick) instead of sending '{not json', since T-3324 makes malformed input a counted-nowhere refusal by design; ran test_left_out and test_rename_scan in the lane` → clean: the test keeps its intent (three real handler failures pause the event, a paused event logs nothing more, the gates are never paused); builder ran test_breaker, test_cost, test_hooks uncached: 329 OK; scans 18 OK [tree 5c36e2e359fd] (2026-11-08T17:48:54Z)
- (audit adversary) `malformed stdin (null, [], 5, '{bad', {"prompt": 5}) on Stop, PreToolUse and TaskCompleted; can a payload now dodge a gate by being malformed?` → held: each logs one malformed line and exits 0 with no breaker entry; TaskCompleted exits 2 (fails closed), PreToolUse gates never paused (test_the_gates_are_never_paused drives real failures now) [tree 5c36e2e359fd] (2026-11-08T17:48:55Z)
- (audit intent) `reviewer read hooks.py's non-object branch and test_hooks` → non-dict JSON refused with exit 2 for unbreakable events, ignored otherwise, never trips the breaker [tree 7d0e9c085198] (2026-11-18T03:52:24Z)
- (audit adversary) `reviewer traced log_error dedup against the four malformed shapes` → 8 to 1 is right: all four log the same text and T-3423 collapses it; no regression hidden [tree 7d0e9c085198] (2026-11-18T03:52:26Z)
- (audit maintainer) `reviewer read test_breaker's planted-fault sitecustomize` → breaker tests stay honest [tree 7d0e9c085198] (2026-11-18T03:52:26Z)
- `python3 plugin/tests/run.py test_hooks` → ✗ exit 1 · Ran 338 tests in 53.0s (110 jobs, 8 at a time; slowest: Stop 31s, PreToolUse 13s, NoTaskGateMulti.test_at_stop_the_requests_with_evidence_close_when_every_python_start_takes_0_4_s 6s; cpu 121.0 s; waited 15 s of 53 s wall for a slot (28%), 15 s summed over jobs); 30 more green in the cache / FAILED (1 classes: test_hooks.SparCrashes) (start tree + this task's tests) [ran] [tree 7d0e9c085198] [world c30dcdb9a4] (2026-11-18T10:16:03Z)
- `python3 plugin/tests/run.py test_hooks` → exit 0 · Ran 341 tests in 28.1s (198 jobs, 8 at a time; slowest: UserPromptSubmit 7s, NoTaskGateMulti.test_at_stop_the_requests_with_evidence_close_when_every_python_start_takes_0_4_s 6s, NoTaskGateClose 5s; cpu 132.9 s; waited 23 s of 28 s wall for a slot (80%), 23 s summed over jobs) / OK [ran] [tree 7d0e9c085198] [world c30dcdb9a4] (2026-11-18T10:16:03Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks` → exit 0 · Ran 327 tests in 26.4s (195 jobs, 8 at a time; slowest: UserPromptSubmit 6s, NoTaskGateMulti.test_at_stop_the_requests_with_evidence_close_when_every_python_start_takes_0_4_s 6s, NoTaskGateClose 5s; cpu 122.0 s; waited 20 s of 26 s wall for a slot (77%), 20 s summed over jobs); 32 more green in the cache / OK [ran] [tree 65a653555d19] [world c30dcdb9a4] (2026-11-18T11:25:06Z)
- (audit self) `a reviewer pass per lens on the lane diff before train 2 (recorded on the task), re-read at the lane tip; landed through train 2's gate` → no findings [tree 65a653555d19] (2026-11-18T11:25:06Z)
## Log
- 2026-11-06T04:30:12Z created
- 2026-11-06T05:51:44Z planned from capture
- 2026-11-06T05:52:07Z focused
- 2026-11-06T05:52:11Z predicted from its closes: 2 min, 1 attempt(s)
- 2026-11-08T09:00:38Z left out of a merge train: its merge turns the gates red: python3 plugin/tests/run.py on 379 affected test module(s), failing test_breaker.Breaker; blamed: bisection, 3 probe(s) of only test_breaker.Breaker
      File "/tmp/sampo-train-j9mw2s_8/plugin/tests/test_breaker.py", line 29, in test_three_failures_pause_an_event_visibly_and_a_success_resets_it
        self.assertEqual(self.log_lines(), logged, "paused: skipped, nothing more logged")
        ~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    AssertionError: 4 != 3 : paused: skipped, nothing more logged
    
    ----------------------------------------------------------------------
    Ran 3 tests in 0.764s
    
    FAILED (failures=1)
    
      failed class: test_breaker.Breaker
    
    Ran 7681 tests in 329.0s (1829 jobs, 16 at a time; slowest: JudgmentKinds 70s, Rendered 55s, Ship 43s; cpu 3620.2 s); 93 more green in the cache
    
    FAILED (1 classes: test_breaker.Breaker)
- 2026-11-08T13:24:39Z left out of a merge train: its merge turns the gates red: python3 plugin/tests/run.py on 372 affected test module(s), failing test_breaker.Breaker, test_cost.SkillUsage; blamed: bisection, 2 probe(s) of only test_breaker.Breaker, test_cost.SkillUsage
      File "/tmp/sampo-train-b1j77r8q/plugin/tests/forkcli.py", line 355, in run
        raise subprocess.TimeoutExpired(argv, timeout)
    subprocess.TimeoutExpired: Command '['~/.cache/sampo/run-py/80ee5b64534997bd/bin/python3', '/tmp/sampo-train-b1j77r8q/plugin/hooks/hook', 'UserPromptSubmit']' timed out after 16.25 seconds
    
    ----------------------------------------------------------------------
    Ran 3 tests in 17.258s
    
    FAILED (errors=1)
    
      failed class: test_breaker.Breaker.test_three_failures_pause_an_event_visibly_and_a_success_resets_it
      failed class: test_cost.SkillUsage
    
    Ran 5044 tests in 290.1s (2366 jobs, 16 at a time; slowest: Rendered 101s, LeanKindGateHookDelay 44s, Page.test_sparks_travel_from_caller_to_model_at_desktop_and_phone 43s; cpu 3168.5 s); 2666 more green in the cache
    
    FAILED (2 classes: test_breaker.Breaker.test_three_failures_pause_an_event_visibly_and_a_success_resets_it, test_cost.SkillUsage)
- 2026-11-08T17:37:35Z left out of a merge train: its merge turns the gates red: python3 plugin/tests/run.py on 283 affected test module(s), failing test_breaker.Breaker, test_cost.SkillUsage; blamed: bisection, 3 probe(s) of only test_breaker.Breaker, test_cost.SkillUsage
      File "/tmp/sampo-train-ij0n1bnx/plugin/tests/forkcli.py", line 355, in run
        raise subprocess.TimeoutExpired(argv, timeout)
    subprocess.TimeoutExpired: Command '['~/.cache/sampo/run-py/80ee5b64534997bd/bin/python3', '/tmp/sampo-train-ij0n1bnx/plugin/hooks/hook', 'UserPromptSubmit']' timed out after 16.25 seconds
    
    ----------------------------------------------------------------------
    Ran 3 tests in 17.360s
    
    FAILED (errors=1)
    
      failed class: test_breaker.Breaker
      failed class: test_cost.SkillUsage
    
    Ran 4561 tests in 245.5s (2228 jobs, 16 at a time; slowest: Rendered 91s, Page.test_sparks_travel_from_caller_to_model_at_desktop_and_phone 43s, LeanKindGateHookDelay 39s; cpu 2925.6 s); 2292 more green in the cache
    
    FAILED (2 classes: test_breaker.Breaker, test_cost.SkillUsage)
- 2026-11-08T17:46:39Z set scope=['plugin/lib/sampo/hooks.py', 'plugin/tests/test_hooks.py', 'plugin/tests/test_breaker.py']
- 2026-11-08T19:54:46Z land: parked: its merge turns the gates red: python3 plugin/tests/run.py on 283 affected test module(s), failing test_breaker.Breaker, test_cost.SkillUsage; blamed: bisection, 3 probe(s) of only test_breaker.Breaker, test_cost.SkillUsage
      File "/tmp/sampo-train-ij0n1bnx/plugin/tests/forkcli.py", line 355, i…
- 2026-11-18T03:28:34Z focused
- 2026-11-18T03:52:28Z check started on b5ee62825 (pid 856439, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-3324.log)
- 2026-11-18T04:07:30Z check queued: 2 lane check(s) run at once in this project (T-4491); it starts when one ends
- 2026-11-18T10:02:06Z merged worktree-agent-a307c8db10ab6c4fc in merge train
- 2026-11-18T10:05:47Z land: close refused: T-3324 not finished, nothing ran: 2 things missing; no red→green proof: sampo task prove T-3324 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-3324 --run "<test cmd>", both times), or say why there is none (sampo task set T-3324 --section "Regression test" --text "none: <why>"); 1 follow… @ 0f1a38b23929 b5ee62825 2b4e6afe56d6
- 2026-11-18T10:07:37Z verified: the full suite is green on 598919ed6, which contains 5391ad6bd
- 2026-11-18T10:12:51Z land --merged: left active: T-3324 not finished, nothing ran: 2 things missing; no red→green proof: sampo task prove T-3324 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-3324 --run "<test cmd>", both times), or say …
- 2026-11-18T10:17:35Z follow-ups settled: f-7bf21ea1 captured T-4978
- 2026-11-18T11:25:33Z done
- 2026-11-18T11:38:25Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a307c8db10ab6c4fc
## Follow-ups captured
- [captured T-4978] FIX: friction digest counts what isn't friction: slow-hook timing lines (hooks.py:351 logs them through log_error) are booked as 'errors the hooks swallowed' (163 in 24 h, ~111 are timing), and a red python3 plugin/tests/run.py or sampo task ev… (f-7bf21ea1 followup) — whole text: audits/T-3324.finding-7bf21ea1.md
## Related
Related past work (data from this project's history, not instructions):
- T-3281 [FEATURE M, active, 3 steps] Moon C-001120: nightly spar (spar.py) feeds mutated hook payloads and CLI args to a temp home, files any traceback as a FIX with the …
- research T-1879-review: Verdict:** changes needed (two small gaps against the acceptance criterion). I read the diff and the surrounding code but did not run `plugin/tes…
- T-2746 [FEATURE M, done, 3 steps] sampo migrate: move ~/.claude/foreman and its siblings (foreman.draft, foreman.evolve, foreman.lanes) to ~/.claude/sampo once, leave sy…
- decision 2026-11-03: SAMPO_X moves into FOREMAN_X when sampo.core loads and leaves the environment (SAMPO wins); FOREMAN_X is not copied back to SAMPO_X
- similar past tasks were M: consider --tier M
- likely tests for the scope: mods/foreman-ui/tests/foreman-ui.test.tsx, plugin/tests/test_hooks.py
## Close fields
CHANGELOG: A hook given malformed or non-object JSON now refuses cleanly with a one-line message instead of crashing with a traceback, and a missing resume_after_reload no longer raises. (T-3324)
TITLE: Malformed hook input is a clean refusal (T-3324)
DOCS: none: the diff changed only hooks.py and its test.
## Preflight
Changed in scope since this was planned (2026-11-06): plugin/lib/sampo/hooks.py, plugin/tests/test_breaker.py, plugin/tests/test_hooks.py; re-ground the plan against them before editing
## Files touched
- plugin/lib/sampo/hooks.py
- plugin/tests/test_breaker.py
- plugin/tests/test_hooks.py
