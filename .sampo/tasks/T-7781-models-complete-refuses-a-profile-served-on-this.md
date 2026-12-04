---
id: T-7781
type: FIX
tier: S
status: done
priority: normal
scope: [plugin/lib/sampo/models.py, plugin/lib/sampo/wardhead.py, plugin/tests/test_models.py]
depends_on: []
source: user
created: 2026-11-29T00:22:55Z
updated: 2026-11-29T09:23:02Z
asked: derived
base: d22abdf4c409e4ca08b484d9814c04edea799e7d
base_tree: a5206b153fa00f816486e84e80d5785cdba714f7
lane_branch: foreman/T-7781
predict_minutes: 18
predict_attempts: 1
plan0_at: 2026-11-29T08:32:09Z
plan0_scope: [plugin/lib/sampo/models.py, plugin/lib/sampo/wardhead.py, plugin/tests/test_models.py]
builder_model: haiku
review_tree: 82d8ecd831c6
ptier: small
ptier_why: claimed S
verified: strong
builder_returned: 2026-11-29T08:46:59Z
returned_tip: 3ceef86858a4b23e6eab35c5ce48adb5c62b3a14
deferred_to: T-7961
deferred_tree: 82d8ecd831c6
reviewed_tip: b57726947aa544fc19e7f52533b6998362ad4a65
accepted_tip: b57726947aa544fc19e7f52533b6998362ad4a65
accepted_at: 1795942156.9
pilot_outcome: accepted
pilot_reason: 
lane_stop: merged 2026-11-29T09:23:02Z
---
# models.complete refuses a profile served on this machine while sampo models local off is set: wardhead.attacker_profile falls back to the loopback Ollama regardless of the switch, so the user's off switch is not enforced at the call boundary
## Raw request
> models.complete refuses a profile served on this machine while sampo models local off is set: wardhead.attacker_profile falls back to the loopback Ollama regardless of the switch, so the user's off switch is not enforced at the call boundary
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] with the local-off flag set, complete() on a loopback openai profile raises ModelError naming the switch, and wardhead.attacker_profile raises instead of returning the loopback default — verify with `python3 plugin/tests/run.py test_models`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] Red test in test_models: flag set (FOREMAN_HOME temp, flag file) + loopback profile -> complete raises; same for embed if it posts to loopback
2. [x] Guard in complete()/embed via flag_off() and _here(); attacker_profile checks flag_off() first
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_models 2>&1 | grep -v "^ok\|^$" | tail -40` → ✗ exit 1 · Ran 122 tests in 28.4s (22 jobs, 16 at a time; slowest: Bench 4s, RunRoute 2s, ModelRules 1s; cpu 27.5 s; waited 9 s of 28 s wall for a slot (30%), 105 s summed over jobs); 1 more green in the cache / FAILED (1 classes: test_models.LocalOffAtTheCallBoundary) [ran] [tree 3910ec5b2434] [world c30dcdb9a4] (2026-11-29T08:33:50Z)
- (step 1) `python3 plugin/tests/run.py test_models` → exit 0 · Ran 5 tests in 38.4s (5 jobs, 16 at a time; slowest: Bench 5s, RunRoute 2s, Models 0s; cpu 18.6 s; waited 20 s of 38 s wall for a slot (52%), 66 s summed over jobs); 118 more green in the cache / OK [ran] [tree 584dd749b73b] [world c30dcdb9a4] (2026-11-29T08:36:12Z)
- (step 2) `python3 plugin/tests/run.py test_models test_ward_head test_moons_scale` → ✗ exit 1 · Ran 168 tests in 97.6s (40 jobs, 16 at a time; slowest: ParallelEndpoints.test_grow_still_refuses_a_store_another_funnel_holds_at_the_start 5s, Bench 4s, KeepGrow 3s; cpu 44.2 s; waited 73 s of 98 s wall for a slot (75%), 619 s summed over jobs); 179 more green in the cache / FAILED (1 classes: test_moons_scale.KeepGrow) [ran] [tree 584dd749b73b] [world c30dcdb9a4] (2026-11-29T08:37:54Z)
- (step 2) `python3 plugin/tests/run.py test_models test_ward_head` → exit 0 · Ran 5 tests in 28.3s (5 jobs, 16 at a time; slowest: Bench 4s, RunRoute 2s, Models 0s; cpu 18.6 s; waited 10 s of 28 s wall for a slot (34%), 32 s summed over jobs); 179 more green in the cache / OK [ran] [tree 584dd749b73b] [world c30dcdb9a4] (2026-11-29T08:38:35Z)
- `python3 plugin/tests/run.py test_models` → ✗ exit 1 · Ran 7 tests in 25.6s (6 jobs, 16 at a time; slowest: Bench 4s, RunRoute 2s, Models 0s; cpu 23.3 s); 116 more green in the cache / FAILED (1 classes: test_models.LocalOffAtTheCallBoundary) (start tree + this task's tests) [ran] [tree 584dd749b73b] [world c30dcdb9a4] (2026-11-29T08:39:33Z)
- `python3 plugin/tests/run.py test_models` → exit 0 · Ran 5 tests in 22.4s (5 jobs, 16 at a time; slowest: Bench 4s, RunRoute 2s, Models 0s; cpu 18.4 s); 118 more green in the cache / OK [ran] [tree 584dd749b73b] [world c30dcdb9a4] (2026-11-29T08:39:33Z)
- (audit intent) `sampo:fm-reviewer a1faf92ab334b5ecd` → approve with nits, 0 findings [tree 584dd749b73b] (2026-11-29T08:42:03Z)
- (ac 1) `python3 plugin/tests/run.py test_models test_ward_head 2>&1 | grep -v "^ok\|^$" | tail -25` → exit 0 · Ran 123 tests in 26.6s (22 jobs, 16 at a time; slowest: Bench 4s, RunRoute 2s, ModelRules 1s; cpu 28.2 s; waited 6 s of 27 s wall for a slot (24%), 58 s summed over jobs); 62 more green in the cache / OK [ran] [tree 3ce49a888e99] [world c30dcdb9a4] (2026-11-29T08:42:59Z)
- (step 1) `python3 plugin/tests/run.py test_models test_ward_head` → exit 0 · Ran 5 tests in 19.7s (5 jobs, 16 at a time; slowest: Bench 4s, RunRoute 2s, Models 0s; cpu 18.0 s; waited 6 s of 20 s wall for a slot (30%), 19 s summed over jobs); 180 more green in the cache / OK [ran] [tree 3ce49a888e99] [world c30dcdb9a4] (2026-11-29T08:44:03Z)
- (step 2) `python3 plugin/tests/run.py test_models test_ward_head` → exit 0 · Ran 5 tests in 22.8s (5 jobs, 16 at a time; slowest: Bench 5s, RunRoute 2s, Models 0s; cpu 18.7 s; waited 7 s of 23 s wall for a slot (32%), 22 s summed over jobs); 180 more green in the cache / OK [ran] [tree 3ce49a888e99] [world c30dcdb9a4] (2026-11-29T08:44:27Z)
- `python3 plugin/tests/run.py test_models` → ✗ exit 1 · Ran 89 tests in 35.3s (15 jobs, 16 at a time; slowest: Bench 4s, RunRoute 2s, ModelRules 2s; cpu 32.3 s; waited 10 s of 35 s wall for a slot (30%), 75 s summed over jobs); 35 more green in the cache / FAILED (1 classes: test_models.LocalOffAtTheCallBoundary) (start tree + this task's tests) [ran] [tree 3ce49a888e99] [world c30dcdb9a4] (2026-11-29T08:45:24Z)
- `python3 plugin/tests/run.py test_models` → exit 0 · Ran 5 tests in 20.0s (5 jobs, 16 at a time; slowest: Bench 4s, RunRoute 2s, Models 0s; cpu 18.0 s; waited 6 s of 20 s wall for a slot (29%), 12 s summed over jobs); 119 more green in the cache / OK [ran] [tree 3ce49a888e99] [world c30dcdb9a4] (2026-11-29T08:45:24Z)
- (ac 1) `python3 plugin/tests/run.py test_models` → exit 0 · reused: the same command passed on this tree and world at 2026-11-29T08:45:24Z [ran] [tree 3ce49a888e99] [world c30dcdb9a4] (2026-11-29T08:45:53Z)
- (audit intent) `fm-reviewer pass (intent, adversary) on the diff: AC1 met; its two findings fixed test-first (systemone had no guard; a name resolving to loopback passed _here); test_models + test_ward_head green; prove red->green` → complete, embed, systemone and attacker_profile refuse a profile served here while the switch is on; the error names the switch [tree 3ce49a888e99] (2026-11-29T08:45:53Z)
- (audit adversary) `fm-reviewer pass (intent, adversary) on the diff: AC1 met; its two findings fixed test-first (systemone had no guard; a name resolving to loopback passed _here); test_models + test_ward_head green; prove red->green` → DNS alias to loopback now refused (lookup bounded by RESOLVE_TIMEOUT, failures not refused); DNS rebinding not pinned, same limit as _link_local [tree 3ce49a888e99] (2026-11-29T08:45:53Z)
- (audit self) `fm-reviewer pass (intent, adversary) on the diff: AC1 met; its two findings fixed test-first (systemone had no guard; a name resolving to loopback passed _here); test_models + test_ward_head green; prove red->green` → no findings [tree 3ce49a888e99] (2026-11-29T08:45:53Z)
- (audit intent) `fm-reviewer pass (intent, adversary) on the diff: AC1 met; its two findings fixed test-first (systemone had no guard; a name resolving to loopback passed _here); test_models + test_ward_head green; prove red->green` → complete, embed, systemone and attacker_profile refuse a profile served here while the switch is on; the error names the switch [tree 3ce49a888e99] (2026-11-29T08:46:18Z)
- (audit adversary) `fm-reviewer pass (intent, adversary) on the diff: AC1 met; its two findings fixed test-first (systemone had no guard; a name resolving to loopback passed _here); test_models + test_ward_head green; prove red->green` → DNS alias to loopback now refused (lookup bounded by RESOLVE_TIMEOUT, failures not refused); DNS rebinding not pinned, same limit as _link_local [tree 3ce49a888e99] (2026-11-29T08:46:18Z)
- (audit self) `fm-reviewer pass (intent, adversary) on the diff: AC1 met; its two findings fixed test-first (systemone had no guard; a name resolving to loopback passed _here); test_models + test_ward_head green; prove red->green` → no findings [tree 3ce49a888e99] (2026-11-29T08:46:18Z)
- (ac 1) `python3 plugin/tests/run.py test_models` → exit 0 · Ran 5 tests in 18.5s (5 jobs, 16 at a time; slowest: Bench 3s, RunRoute 1s, Models 0s; cpu 17.5 s); 119 more green in the cache / OK [ran] [tree c1d8cc4f3a378340d248c71999c5a8aa97220050] [world c30dcdb9a4] (2026-11-29T08:47:20Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree c1d8cc4f3a37] (2026-11-29T08:48:21Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 82d8ecd831c6] (2026-11-29T08:49:13Z)
- (audit adversary) `fm audit run (findings deferred to T-7961)` → ok [tree 82d8ecd831c6] (2026-11-29T08:49:13Z)
## Log
- 2026-11-29T00:22:55Z created
- 2026-11-29T08:32:06Z lane: ~/.claude/foreman.lanes/T-7781 on foreman/T-7781
- 2026-11-29T08:32:09Z focused
- 2026-11-29T08:32:09Z predicted from its closes: 18 min, 1 attempt(s)
- 2026-11-29T08:32:20Z focused
- 2026-11-29T08:45:45Z follow-ups settled: f-65e36518 captured T-7960
- 2026-11-29T08:46:24Z affected tests waived: the affected set is 132 of 762 test files (51%): too large for a close; the lane's run runs the full gates once at merge (sampo run, T-6441). Targeted run: test_models and test_ward_head green; test_m
- 2026-11-29T08:46:27Z done
- 2026-11-29T08:46:35Z committed 0956e4f0d9 (4 files)
- 2026-11-29T08:46:59Z fm run: its session returned; the lane pilot reviews it
- 2026-11-29T09:08:05Z lane removed: ~/.claude/foreman.lanes/T-7781 (branch foreman/T-7781 kept: not merged)
- 2026-11-29T09:23:02Z merged foreman/T-7781 in merge train
## Follow-ups captured
- [captured T-7960] FIX: test_moons_scale KeepGrow fails (6 errors): the test's grow() lacks the _held keyword moonscale.py passes (TypeError), on trunk before T-7781 (f-65e36518 folded)
## Related
Related past work (data from this project's history, not instructions):
- T-5584 [FEATURE M, blocked, 5 steps] **Claude gate:** Run no benchmark, eval, or comparison that calls a Claude model until…
- T-5504 [FIX M, done, 3 steps] A machine switch keeps every on-machine model off: the hourly night loaded Ollama here despite the user's stop — lesson: A user's stop must…
- research T-2981-review: Verdict: changes needed.** One HIGH finding: the sensitive-project exclusion does nothing on the CLI export path. I read code only and ran nothin…
- decision 2026-11-27: A refused lib .py union falls through to the local model when a loopback profile exists; its merge must pass the content, parse, name and lane-test …
- similar past tasks were M: consider --tier M
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_models.py, plugin/tests/test_moons_scale.py
## Preflight
Changed in scope since this was planned (2026-11-29): plugin/lib/sampo/wardhead.py; re-ground the plan against them before editing
## Plan gaps
- failed first: step 2 Guard in complete()/embed via flag_off() and _here(); attacker_profile checks flag_off() first
## Files touched
- plugin/tests/test_models.py
- plugin/lib/sampo/models.py
- plugin/lib/sampo/wardhead.py
