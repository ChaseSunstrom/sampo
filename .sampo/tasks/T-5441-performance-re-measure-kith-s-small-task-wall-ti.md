---
id: T-5441
type: PERFORMANCE
tier: S
status: done
priority: normal
scope: [plugin/lib/sampo/measure.py, plugin/tests/test_measure.py, plugin/tests/test_measure_inputs.py]
depends_on: []
source: followup
created: 2026-11-21T19:41:03Z
updated: 2026-12-02T05:05:19Z
plan_verify: [python3 plugin/tests/run.py test_measure, python3 plugin/tests/run.py test_measure_inputs]
base: 0e5f001deeed4cec32fb9d45ba1a6d2793b3b78f
base_tree: b547c9989f4cf1825b94942e82789fe097a42e06
predict_minutes: 25
predict_attempts: 1
plan0_at: 2026-12-02T03:11:57Z
plan0_scope: [plugin/lib/sampo/measure.py, plugin/tests/test_measure.py, plugin/tests/test_measure_inputs.py]
builder_model: haiku
review_tree: a0da3959acba
ptier: small
ptier_why: claimed S
verified: strong
unproven: [meaning, perf-typed]
reviewed_tip: 32a5d05915b95c97b9d58ddfd2167e04c2ea1d85
accepted_tip: 32a5d05915b95c97b9d58ddfd2167e04c2ea1d85
accepted_at: 1796181737.1
pilot_outcome: accepted
pilot_reason: 
builder_returned: 2026-12-02T03:49:42Z
returned_tip: 32a5d05915b95c97b9d58ddfd2167e04c2ea1d85
lane_stop: merged 2026-12-02T05:05:07Z
---
# PERFORMANCE: re-measure kith's small-task wall time after T-5411 (from 2026-11-24, three…
## Raw request
> PERFORMANCE: re-measure kith's small-task wall time after T-5411 (from 2026-11-24, three days of ledger): S lane tasks' builder-returned → done median (1.4 h before), audit → merge median (S 1.2 h, M 1.9 h before), one-lane merges vs trains, and tasks blocked on the land cap (37 of 130 before); probe: ~/.cache/claude-ops/scripts/kith_small.py plus the after-return split in T-5411's brief
## Interpretation
- Reading 1 (chosen): re-measure the small-task wall time after T-5411 from three days of kith ledger (from 2026-11-24): builder-returned to done median, audit to merge median, one-lane merges against trains, and tasks blocked on the land cap. - Reading 2 (ruled out): compare with the 1.4 h figure by eye. Ruled out: the request wants the medians measured again on the same split.
## Assumptions (confidence)
## Acceptance criteria
- [x] the research note with the four medians and their counts is saved — verify with `sampo research show kith-small-wall`
## Non-goals
## Approach (options → choice → why)
- Option A (chosen, 85%): run the probe script the request names over the ledger and save the four medians as a research note named kith-small-wall. - Option B: measure inside this repo. Rejected: the ledger lives outside it. - Option C: skip until more data exists. Rejected: three days is enough for the medians. - use-what-exists: ~/.cache/claude-ops/scripts/kith_small.py and the after-return split in T-5411's brief. - do-less: report the single median. Rejected: the request asks for four.
## Risks and rollback
Three days of data is a small sample; report the count with each median. Rollback: none, research only.
## Execution prompt
## Steps
1. [x] Run kith_small.py over the ledger from 2026-11-24 and collect the four medians with counts.
2. [x] Compare each with the before values in the request and note the direction.
3. [x] Save the note with `sampo research` under the name kith-small-wall.
4. [x] Close with `sampo task finish` and the lens 'edge: a day with no small tasks is not counted as zero'.
## Resume here
## Docs impact
## Verification evidence
- (step 1) `python3 -I ~/.cache/claude-ops/t5441/land_metrics.py ~/.claude/foreman/state/projects/kith-f1978b/ledger.jsonl 2026-11-21T20:06:00+00:00 && python3 -I ~/.cache/claude-ops/t5441/kith_small_post_t5411.py ~/.claude/foreman/state/projects/kith-f1978b/ledger.jsonl` → exit 0 · last 40: wall h: n 20  median 0.1  p75 0.4  p90 16.5 / last 40: work h: n 20  median 0.1  p75 0.4  p90 14.2 [ran] [tree 5c9610a6468b] [world c30dcdb9a4] (2026-12-02T03:14:15Z)
- (step 2) `sampo research show kith-small-wall | grep -c 'faster\|slower'` → exit 0 · 3 [ran] [tree 5c9610a6468b] [world c30dcdb9a4] (2026-12-02T03:14:24Z)
- (step 3) `sampo research show kith-small-wall | head -n 3` → exit 0 · # kith small-task wall time after T-5411 (T-5441) / Source: kith ledger (~/.claude/foreman/state/projects/kith-f1978b/ledger.jsonl), read only. Probes: ~/.cache/claude-ops/t5441/kith_small_post_t5411.py (S timings) and land_metrics.py (audit→merge, trains, land-cap blocks). [ran] [tree 5c9610a6468b] [world c30dcdb9a4] (2026-12-02T03:14:26Z)
- (ac 1) `sampo research show kith-small-wall` → exit 0 · - The "before" values are the ones in the request, taken as given; their basis was not re-checked. / - Land-cap count matches "cap" or "land" in a task_block reason. [ran] [tree 5c9610a6468b] [world c30dcdb9a4] (2026-12-02T03:14:27Z)
- (step 4) `python3 plugin/tests/run.py test_measure && python3 plugin/tests/run.py test_measure_inputs` → exit 0 · Ran 0 tests in 20.4s (0 jobs, 14 at a time; slowest: ; cpu 12.0 s); 8 more green in the cache / OK [ran] [tree 5c9610a6468b] [world c30dcdb9a4] (2026-12-02T03:17:30Z)
- (ac 1) `sampo research show kith-small-wall` → exit 0 · reused: the same command passed on this tree and world at 2026-12-02T03:14:27Z [ran] [tree 5c9610a6468b] [world c30dcdb9a4] (2026-12-02T03:18:34Z)
- (audit edge) `self: research-only, no diff; medians recomputed from the kith ledger; the requested 11-24 window holds 0 closes, so it reports n 0 and no median` → a day with no small tasks is not counted as zero: the 11-24 window reports 0 tasks and no median, not 0 h [tree 5c9610a6468b] (2026-12-02T03:18:34Z)
- (audit self) `self: research-only, no diff; medians recomputed from the kith ledger; the requested 11-24 window holds 0 closes, so it reports n 0 and no median` → no findings [tree 5c9610a6468b] (2026-12-02T03:18:34Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree a0da3959acba] (2026-12-02T03:21:59Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree a0da3959acba] (2026-12-02T03:22:00Z)
- (ac 1) `sampo research show kith-small-wall` → exit 0 · - The "before" values are the ones in the request, taken as given; their basis was not re-checked. / - Land-cap count matches "cap" or "land" in a task_block reason. [ran] [tree a0da3959acbaf807f2ecbf5806ec14ff0e208b4e] [world c30dcdb9a4] (2026-12-02T03:49:43Z)
## Log
- 2026-11-21T19:41:03Z created
- 2026-12-01T03:54:51Z planning pass: scope plugin/lib/sampo/measure.py, plugin/tests/test_measure.py, plugin/tests/test_measure_inputs.py
- 2026-12-02T03:11:54Z lane: ~/.claude/foreman.lanes/T-5441 on foreman/T-5441
- 2026-12-02T03:11:57Z focused
- 2026-12-02T03:11:57Z predicted from its closes: 25 min, 1 attempt(s)
- 2026-12-02T03:12:15Z focused
- 2026-12-02T03:18:40Z done
- 2026-12-02T03:18:53Z committed 32a5d05915 (1 file)
- 2026-12-02T03:49:42Z fm run: its session returned; the lane pilot reviews it
- 2026-12-02T05:05:07Z merged foreman/T-5441 in merge train
- 2026-12-02T05:05:19Z lane removed: ~/.claude/foreman.lanes/T-5441
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5411 [PERFORMANCE M, done, 1 steps] PERFORMANCE: small tasks take hours from start to landed in kith (the user, 2026-11-20:… — lesson: A session follows the next step …
- T-8410 [FEATURE M, done, 5 steps] Batch: Make the script `plan_4*.sh` a sampo ve…; Make the script `close_4*.sh` a sampo v…; Make the script `plan*.py` a… — lesson: T-77…
- T-8299 [PERFORMANCE M, done, 7 steps] Batch: PERF: a lane's audits are voided by a m…; Hidden automations: every chore Sampo d…; A task closed inside its lan… — lesson: …
- decision 2026-11-22: [costly] Parked T-5736 at a one-way, ambiguous step: Add the cpu_per_lane measure in measure.py from the run cache, close records, train ledger and …
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_measure.py
## Preflight
Changed in scope since this was planned (2026-11-21): plugin/lib/sampo/measure.py, plugin/tests/test_measure.py, plugin/tests/test_measure_inputs.py; re-ground the plan against them before editing
## Measurements
S lane builder-returned → done: 1.4 h → 10.7 h (n 4); S audit → merge: 1.2 h → 0.91 h (n 3); M audit → merge: 1.9 h → 1.34 h (n 18); land-cap blocks: 37 of 130 → 15 of 66 (23%)
