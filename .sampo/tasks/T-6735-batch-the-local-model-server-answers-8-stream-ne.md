---
id: T-6735
type: PERFORMANCE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/measure.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/core.py, plugin/lib/sampo/auditrun.py, plugin/lib/sampo/models.py, plugin/tests/test_lanes.py]
depends_on: [T-6322]
source: user
created: 2026-11-26T01:50:50Z
updated: 2026-12-02T09:48:37Z
asked: derived
batch: [T-4251, T-5799, T-6098, T-6120, T-6216, T-6334, T-6498, T-6523]
builder_model: haiku
---
# Batch: The local model server answers 8 stream…; next_for's stop_causes/recovery_line ru…; Local model throughput is th…
## Raw request
> T-4251: the local model server answers 8 streams at the speed of one (qwen3.8-27b: 250 tokens in 4.9 s alone and for each of 8 at once; refused with HTTP 429 at 24), but every local run, exam and bulk pass in Sampo uses one stream: probe a profile's parallel capacity once (kept on the profile, re-probed on a 429), and let sampo code lanes, sampo exam, the fold and moons use it; local work then runs about 8 times faster for free
> T-5799: next_for's stop_causes/recovery_line run about 49 git calls per fm ui build (2.0 s of the 3.4 s T-5789 measured): cache per lane keyed on its tip and lane_stop
> T-6098: PERF: local model throughput is the cap on local-first: the home server serves 2 session slots, so about 6 local lanes an hour at ~20 min each, while ~100 Claude lanes can run; measure tokens per second per stream at 2, 4 and 8 parallel slots on the existing server (parallel decoding / continuous batching), and raise the box-wide session slots to the count that keeps per-stream speed within 20% (record the table); route the overflow to the cheapest Claude model only when every slot is busy past a wait bound
> T-6120: PERF: the pilot's local reviews run one lens at a time (up to 120 s each, five lenses = 10 min) and are never cached: ask lenses in parallel up to the endpoint's free session slots, and cache local verdicts with T-6044's key (diff hash, lens, model, prompt version)
> T-6216: next_for's stop_causes/recovery_line run about 49 git calls per fm ui build (2.0 s of the 3.4 s before T-5789): cache them per lane keyed on its tip and lane_stop, so a ui build makes no git call for an unchanged lane
> T-6334: auditrun.write_deferred drops a deferred ok audit on LockTimeout or PolicyError with no ledger line, and lanes._pilot_says_changes scans the whole ledger on every _review_hold call: record the drop, and read pilot_lens lines through a bounded per-task tail
> T-6498: PERF: steward_labels rows re-reads the ledger and every brief on each call (_context); run with all five uses reads them five times: build the context once and pass it in
> T-6523: PERFORMANCE: exam_rows reads all of exam.jsonl on every long-horizon measure call with no cap; cap it like the ledger's TAIL/MAXTAIL (T-5323 review)
## Interpretation
Reading 1 (chosen): one PERFORMANCE batch of eight members: T-4251 probe the local server's parallel capacity once per profile (kept on the profile, re-probed on a 429) and use it for shadow and idle-time local work only; T-6098 measure tokens per second at 2, 4 and 8 slots on the LAN endpoint first and record the table, raising session slots only within a per-stream speed bound and never past the loopback duty cap; T-6120 run the pilot's local lenses in parallel up to free slots and cache verdicts on the T-6044 key, the local lens staying non-gating; T-5799 and T-6216 cache next_for's stop causes and recovery line per lane on (tip, lane_stop, brief mtime); T-6334 record dropped deferred audits and bound the pilot_lens scan to a per-task tail; T-6498 build steward_labels context once; T-6523 cap exam_rows to the ledger-style tail. One plan read, one gate run, one review and one commit. Reading 2: each member alone; ruled out because the lane git calls, the ledger scans and the pilot lens loop share the test_lanes and test_watch fixtures. Reading 3: T-4251 and T-6098 only (server throughput), the rest deferred; ruled out because the caches and tail bounds are small and measured in the same run. T-6322 (its dependency) is done, so nothing blocks the batch.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-4251: the parallel capacity is probed once per profile, stored on the profile, re-probed on a 429, and used only by shadow and idle-time local work — verify with `python3 plugin/tests/run.py test_serve -k parallel_probe`
- [ ] T-6098: tokens per second at 2, 4 and 8 slots are recorded, and the session slot count stays under the loopback duty cap — verify with `grep -q 'tokens per second' research/T-6735-slots.md`
- [ ] T-6120: the pilot's local lenses run in parallel up to the free slots, cache on the T-6044 key, and never gate a land — verify with `python3 plugin/tests/run.py test_lanes -k lenses_in_parallel`
- [ ] T-5799: a second fm ui build with no lane change makes no git call from stop_causes or recovery_line — verify with `python3 plugin/tests/run.py test_watch -k next_for_git_calls`
- [ ] T-6216: a ui build over unchanged lanes makes no git call for stop causes — verify with `python3 plugin/tests/run.py test_watch -k stop_causes_cached`
- [ ] T-6334: a dropped deferred audit writes one ledger line, and _review_hold reads at most a bounded per-task ledger tail — verify with `python3 plugin/tests/run.py test_lanes -k DeferDropAndBoundedScan`
- [ ] T-6498: steward_labels builds its context once and passes it in, so five uses read the ledger and briefs once — verify with `python3 plugin/tests/run.py test_lanes -k steward_labels_one_read`
- [ ] T-6523: exam_rows reads at most a capped tail of exam.jsonl on each long-horizon measure call — verify with `python3 plugin/tests/run.py test_lanes -k exam_rows_capped`
## Non-goals
## Approach (options → choice → why)
1. use what exists: the endpoint profile and its slots (models.py), the parallel call pattern already used by moons grow, the ledger TAIL and MAXTAIL bounds, and the per-lane git calls in lanes.stop_causes (lanes.py:2204) and recovery_line (lanes.py:2359). fails if: a per-lane cache keeps a stale stop cause after a brief edit, so a lane shows the wrong action. 2. do less: only the git-call cache (T-5799, T-6216) and the ledger bounds (T-6334, T-6523); likely outcome: local throughput stays at one stream and the pilot lenses stay serial. 3. raise the server's slots to 8 without a probe; fails if the box runs past the duty cap. Choice 1 (60%): the caches and bounds are small and measurable; the probe runs first and the slot count follows its table; local work stays off the lane critical path, as the local-model rule requires (T-8197 duty cap, LAN first).
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Red first: the eight named tests (test_serve parallel_probe, test_watch next_for_git_calls and stop_causes_cached, test_lanes lenses_in_parallel, DeferDropAndBoundedScan, steward_labels_one_read, exam_rows_capped); each fails on trunk now  <- CURRENT
2. [ ] T-6098: measure tokens per second at 2, 4 and 8 slots on the LAN endpoint first, within the duty cap; record the table in research/T-6735-slots.md
3. [ ] T-4251: probe once per profile, store on the profile, re-probe on a 429; wire into shadow and idle-time local work only
4. [ ] T-5799 and T-6216: cache stop causes and recovery line per lane keyed on (tip, lane_stop, brief mtime); a second build makes no git call
5. [ ] T-6120: run the pilot's local lenses in parallel up to free slots; cache verdicts on (diff hash, lens, model, prompt version); the lens stays non-gating
6. [ ] T-6334: ledger line on a dropped deferred audit; c.ledger_tail(p, N, kinds=('pilot_lens',)) in _review_hold
7. [ ] T-6498 and T-6523: build steward_labels context once; cap exam_rows to the ledger-style tail
8. [ ] Close: sampo task finish T-6735 with the lens edge: a 429 during the probe re-probes and does not wedge a lane
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-26T01:50:50Z created
- 2026-11-26T02:41:51Z lane: ~/.claude/foreman.lanes/T-6735 on foreman/T-6735
- 2026-11-26T02:43:41Z lane removed: ~/.claude/foreman.lanes/T-6735
- 2026-11-26T02:43:45Z blocked: fm run: no progress in its lane (exit 0)
- 2026-11-30T04:00:25Z reopened: its dependencies are closed
- 2026-11-30T18:41:25Z from T-8878 (research brainstorm-20261130-intelligence, cluster C11, 14 ideas): idle-time local work only, never on a critical path: shadow lanes, pre-chewing queued briefs, re-scoring ledger rows, writing distinguishing-test drafts, all under T-8197's duty cap
- 2026-12-01T03:21:16Z set scope=['plugin/lib/sampo/measure.py', 'plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/core.py', 'plugin/lib/sampo/auditrun.py', 'plugin/lib/sampo/models.py', 'plugin/tests/test_lanes.py']
## Follow-ups captured
