---
id: T-3327
type: FEATURE
tier: S
status: done
priority: normal
scope: [plugin/lib/sampo/selfaware.py, plugin/tests/test_self_aware.py]
depends_on: []
source: followup
created: 2026-11-06T04:31:26Z
updated: 2026-11-18T11:38:25Z
base: b3a6f450dbaf518f159e30396e09f61330310d82
base_tree: 0200ff70c8ef605015f89f1ee5e4dece548ea0ba
predict_minutes: 2
predict_attempts: 1
plan0_at: 2026-11-06T05:52:19Z
plan0_scope: [plugin/lib/sampo/selfaware.py, plugin/tests/test_self_aware.py]
builder_returned: 2026-11-06T06:29:42Z
lane_stop: merged 2026-11-18T10:02:06Z
lane_verified: 663ed4ce5974ce0c248528a91901107433249a63
verified: ok
unproven: [typed]
---
# Headroom part 3: a 'closed' miss class: 'why only N' and 'more than this' steers are logged as closed-set misses
## Raw request
> Headroom part 3: a 'closed' miss class: 'why only N' and 'more than this' steers are logged as closed-set misses
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] selfaware.CLASSES has 'closed'; the user's message 'there's only 26 tower ideas, but how come there's not more than that?' is classed closed; existing classes unchanged — verify with `python3 plugin/tests/run.py test_self_aware`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] test with the user's own message, red
2. [x] add the class and its pattern
## Resume here
## Docs impact
none: the diff changed only selfaware.py and its test.
## Verification evidence
- (step 2) `python3 plugin/tests/run.py test_self_aware` → ✗ exit 1 · Ran 4 tests in 32.4s (2 jobs, 16 at a time; slowest: Ledger 1s, Classify 0s) / FAILED (1 classes: test_self_aware.Ledger) (ran] (tree a7fd89fc020b] (world 2f1906870a] (2026-11-06T05:53:13Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_doctor test_left_out test_models test_rename_scan test_self_aware && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → ✗ exit 1 · Ran 220 tests in 53.1s (63 jobs, 16 at a time; slowest: ViewsRepair 13s, RenameScan 11s, Bench 6s) / FAILED (2 classes: test_left_out.LeftOut, test_self_aware.Ledger) (ran] (tree a7fd89fc020b] (world 2f1906870a] (2026-11-06T05:54:11Z)
- (step 2) `python3 plugin/tests/run.py test_self_aware` → exit 0 · Ran 5 tests in 122.2s (2 jobs, 16 at a time; slowest: Ledger 3s, Classify 1s) / OK (ran] (tree 875ae1acfb11] (world 2f1906870a] (2026-11-06T05:58:32Z)
- (step 2) `python3 plugin/tests/run.py test_self_aware` → exit 0 · Ran 5 tests in 272.8s (2 jobs, 16 at a time; slowest: Ledger 1s, Classify 0s) / OK (ran] (tree 326d6e98126f] (world 2f1906870a] (2026-11-06T06:24:09Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_doctor test_left_out test_models test_rename_scan test_self_aware && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → ✗ exit 1 · Ran 221 tests in 298.2s (72 jobs, 16 at a time; slowest: RenameScan.test_no_fm_only_command_regex 5s, ViewsRepair 5s, LockProbe 3s) / FAILED (1 classes: test_left_out.LeftOut) (ran] (tree 326d6e98126f] (world 2f1906870a] (2026-11-06T06:29:16Z)
- `python3 plugin/tests/run.py test_self_aware` → exit 0 · Ran 11 tests in 5.5s (3 jobs, 8 at a time; slowest: Boundary 1s, Ledger 0s, Classify 0s; cpu 4.9 s) / OK [ran] [tree 318a11c7d14a] [world c30dcdb9a4] (2026-11-18T03:55:35Z)
- (audit intent) `reviewer read CLASSES/PATTERNS merge` → closed class added; trunk's T-3931 unbuilt patterns kept [tree 318a11c7d14a] (2026-11-18T03:55:52Z)
- (audit adversary) `reviewer traced the closed lookahead to the prompt hook; measured it` → a 60 KB one-line paste took 95 s (quadratic); fixed in 524fc2746: classify reads the first 2000 chars (0.25 s), pinned by test_a_long_one_line_paste_is_classified_fast [tree 318a11c7d14a] (2026-11-18T03:55:52Z)
- (audit maintainer) `reviewer compared the class tuple with its patterns` → ok; test_self_aware 11 green [tree 318a11c7d14a] (2026-11-18T03:55:52Z)
- (ac 1) `python3 plugin/tests/run.py test_self_aware` → exit 0 · Ran 4 tests in 4.0s (1 jobs, 8 at a time; slowest: Classify 0s; cpu 3.8 s); 7 more green in the cache / OK [ran] [tree db687f4d5fbc] [world c30dcdb9a4] (2026-11-18T11:25:51Z)
- (step 1) `python3 plugin/tests/run.py test_self_aware` → exit 0 · Ran 4 tests in 4.0s (1 jobs, 8 at a time; slowest: Classify 0s; cpu 3.8 s); 7 more green in the cache / OK [ran] [tree db687f4d5fbc] [world c30dcdb9a4] (2026-11-18T11:25:51Z)
- (audit self) `a reviewer pass per lens on the lane diff before train 2 (recorded on the task), re-read at the lane tip; landed through train 2's gate` → no findings [tree db687f4d5fbc] (2026-11-18T11:25:51Z)
## Log
- 2026-11-06T04:31:26Z created
- 2026-11-06T05:52:17Z focused
- 2026-11-06T05:52:19Z predicted from its closes: 2 min, 1 attempt(s)
- 2026-11-08T13:33:01Z left out of a merge train: its merge turns the gates red: python3 plugin/tests/run.py on 375 affected test module(s), failing test_cost.SkillUsage; blamed: bisection, 1 probe(s) of only test_cost.SkillUsage
                           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
      File "/tmp/sampo-train-b1j77r8q/plugin/tests/forkcli.py", line 355, in run
        raise subprocess.TimeoutExpired(argv, timeout)
    subprocess.TimeoutExpired: Command '['~/.cache/sampo/run-py/80ee5b64534997bd/bin/python3', '/tmp/sampo-train-b1j77r8q/plugin/hooks/hook', 'UserPromptSubmit']' timed out after 15.966796875 seconds
    
    ----------------------------------------------------------------------
    Ran 3 tests in 17.020s
    
    FAILED (errors=1)
    
      failed class: test_cost.SkillUsage
    
    Ran 4774 tests in 304.4s (2449 jobs, 16 at a time; slowest: Rendered 101s, Page.test_sparks_travel_from_caller_to_model_at_desktop_and_phone 44s, LeanKindGateHookDelay 41s; cpu 3136.5 s); 2964 more green in the cache
    
    FAILED (1 classes: test_cost.SkillUsage)
- 2026-11-08T17:42:49Z left out of a merge train: its merge turns the gates red: python3 plugin/tests/run.py on 294 affected test module(s), failing test_cost.SkillUsage; blamed: bisection, 3 probe(s) of only test_cost.SkillUsage
                           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
      File "/tmp/sampo-train-ij0n1bnx/plugin/tests/forkcli.py", line 355, in run
        raise subprocess.TimeoutExpired(argv, timeout)
    subprocess.TimeoutExpired: Command '['~/.cache/sampo/run-py/80ee5b64534997bd/bin/python3', '/tmp/sampo-train-ij0n1bnx/plugin/hooks/hook', 'UserPromptSubmit']' timed out after 14.375 seconds
    
    ----------------------------------------------------------------------
    Ran 3 tests in 15.371s
    
    FAILED (errors=1)
    
      failed class: test_cost.SkillUsage
    
    Ran 4355 tests in 236.1s (2349 jobs, 16 at a time; slowest: Rendered 91s, Page.test_sparks_travel_from_caller_to_model_at_desktop_and_phone 43s, LeanKindGateHookDelay 40s; cpu 2896.9 s); 2593 more green in the cache
    
    FAILED (1 classes: test_cost.SkillUsage)
- 2026-11-08T19:54:47Z land: parked: its merge turns the gates red: python3 plugin/tests/run.py on 294 affected test module(s), failing test_cost.SkillUsage; blamed: bisection, 3 probe(s) of only test_cost.SkillUsage
                           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
      File "/tmp/sampo-train-ij0n1bnx/plugin/tests/forkcli.…
- 2026-11-18T03:28:43Z focused
- 2026-11-18T03:53:24Z focused
- 2026-11-18T03:55:55Z check started on 524fc2746 (pid 948751, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-3327.log)
- 2026-11-18T04:10:34Z check queued: 2 lane check(s) run at once in this project (T-4491); it starts when one ends
- 2026-11-18T10:02:06Z merged worktree-agent-a34ecabef7e98306f in merge train
- 2026-11-18T10:05:55Z land: close refused: T-3327 not finished, nothing ran: 1 thing missing; 2 follow-up(s) captured on T-3327 are unsettled (f-ac10a410 FEATURE: - T-4845 should read `genuine_prompts` only, never…; f-0b691414 FEATURE: T-4845 should read `genuine_prompts` only for any …): sampo task follow T-3327 KEY --done | --capture | --drop --why "…" settles each (no key lists them); its lane is kept @ f1e9f104c858 524fc2746 2b4e6afe56d6
- 2026-11-18T10:07:38Z verified: the full suite is green on 598919ed6, which contains 663ed4ce5
- 2026-11-18T10:12:51Z land --merged: left active: T-3327 not finished, nothing ran: 1 thing missing; 2 follow-up(s) captured on T-3327 are unsettled (f-ac10a410 FEATURE: - T-4845 should read `genuine_prompts` only, never…; f-0b691414 FEATURE: T-4845 should read `genuine_prompts` only for any …): sampo task follow T-3327 KEY --done | --capture | --…
- 2026-11-18T10:17:36Z follow-ups settled: f-0b691414 captured T-4979
- 2026-11-18T10:17:36Z follow-ups settled: f-ac10a410 dropped
- 2026-11-18T11:26:15Z done
- 2026-11-18T11:38:25Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a34ecabef7e98306f
## Follow-ups captured
- [dropped: the same ask as f-0b691414, captured from it] FEATURE: - T-4845 should read `genuine_prompts` only, never raw `ledger_events(["prompt"])`; `away.py:20-24`, `selfaware.py:113` and `steer.py:297` read raw prompts, which is fine for stats but not for author… (f-ac10a410 discovered)
- [captured T-4979] FEATURE: T-4845 should read `genuine_prompts` only for any authorization decision. `away.py:20-24`, `selfaware.py:113` and `steer.py:297` read raw prompts, which is fine for statistics but not for trust (f-0b691414 discovered)
## Related
Related past work (data from this project's history, not instructions):
- T-3316 [FEATURE M, planned, 3 steps] Headroom part 1: census of a project's fixed sets and caps, plus caps raised by hand (T-3316)
- T-3328 [FEATURE M, planned, 3 steps] Headroom part 4: orphans and proposals: work that fits no member of a set, a local-model 'what does a complete version lack' pass on…
- T-2774 [CLEAN M, done, 3 steps] Rune's anticipation gaps are consumed, not dropped: the next generation's predict action lists the last generation's missed steers, and s…
- decision 2026-10-31: Mission 6 (tools, #5) approach A: wire the parts Foreman has into one loop on the active task (T-2270's hook notices the miss; fm which, fm lib and …
- similar past tasks were M: consider --tier M
- likely tests for the scope: mods/foreman-ui/tests/foreman-ui.test.tsx
## Close fields
CHANGELOG: Steers like "why only 26 ideas, why not more than that?" are now logged as a "closed" kind of miss, with curly apostrophes and number words handled, so the self-awareness ledger can learn from closed-set complaints. (T-3327)
TITLE: Self-aware ledger gets a closed miss class (T-3327)
DOCS: none: the diff changed only selfaware.py and its test.
## Preflight
Changed in scope since this was planned (2026-11-06): plugin/lib/sampo/selfaware.py, plugin/tests/test_self_aware.py; re-ground the plan against them before editing
## Files touched
- plugin/lib/sampo/selfaware.py
- plugin/tests/test_self_aware.py
