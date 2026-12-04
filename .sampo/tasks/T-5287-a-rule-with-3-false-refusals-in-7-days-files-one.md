---
id: T-5287
type: FEATURE
tier: S
status: blocked
priority: normal
scope: [plugin/lib/sampo/risk.py, plugin/tests/test_refusal_nominate.py]
depends_on: [T-5285]
source: user
created: 2026-11-19T06:13:29Z
updated: 2026-11-30T04:44:18Z
parent: T-4332
big_key: nominate
big_sig: a607509f
harness_plan: big
base: 33af694c8309a563bf370099a851daf954382d9b
base_tree: 0608cf726c1f75649a03abbdb37c2d9dd5f16550
predict_minutes: 24
predict_attempts: 1
plan0_at: 2026-11-25T23:49:59Z
plan0_scope: [plugin/lib/sampo/risk.py, plugin/tests/test_refusal_nominate.py]
builder_model: haiku
paused_tree: 0608cf726c1f75649a03abbdb37c2d9dd5f16550
---
# A rule with 3 false refusals in 7 days files one FIX in the Sampo project
## Raw request
> Child nominate of T-4332 (The mined guard batch): A rule with 3 false refusals in 7 days files one FIX in the Sampo project
## Interpretation
T-4332's Design, the interfaces this child touches:
- interface: risk.note_block and risk.forgive in plugin/lib/sampo/risk.py already decide that an allowed call is the rewrite of a refused one (T-3752, T-4742 pick and _rewrite); the record reuses that matching and never adds a second one
- decision: a rule with 3 or more false refusals in 7 days files one FIX in the Sampo project itself (c.foreman_home, as bench.capture_findings does), once per rule, marked confirm, naming the rule and its counts and never a command. It starts on the pass that records the third (forgive, after its event), detached as announce starts its notice (_spawn_tell), so no hook loads briefs. Not from announce: it returns unless the project is at full autonomy (risk.py:693) and runs on the block, before any rewrite is known. Not from the SessionStart collision line: that read is caches only (hooks.py:1151)
## Assumptions (confidence)
## Acceptance criteria
- [ ] the pass that records the third guard_false_refusal of one rule in 7 days files one FIX in the Sampo project naming the rule and its counts, never a command, marked confirm, once per rule however many passes and sessions follow, none at 2, and the hook path loads no briefs — verify with `python3 plugin/tests/run.py test_refusal_nominate`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] forgive, after its event, counts that rule in 7 days with the ledger kinds index; at 3 with the rule absent from a marker in the project risk folder it marks the rule and starts the capture detached as announce starts its notice  <- CURRENT
2. [ ] the detached capture files through eco.capture_once into the c.foreman_home project, keyed by the rule, source self, confirm set
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:13:29Z created
- 2026-11-25T23:49:47Z lane: ~/.claude/foreman.lanes/T-5287 on foreman/T-5287
- 2026-11-25T23:49:59Z focused
- 2026-11-25T23:49:59Z predicted from its closes: 24 min, 1 attempt(s)
- 2026-11-25T23:52:12Z follow-ups settled: f-c4b4e486 x
- 2026-11-25T23:52:15Z blocked: Dependency T-5285 is done but not landed: 3 uncommitted files in ~/.claude/foreman.lanes/T-5285 (risk.py, test_false_refusals.py, test_risk_collisions.py; list also showed README.md modified), and foreman/build (36505a812) has no guard_false_refusal event nor its forgive change, which T-5287 counts and extends. Unblock: commit and land T-5285 from the main checkout (sampo lane recover T-5285), restart this lane on that trunk. No T-5287 code written. Defect: T-6555
- 2026-11-25T23:52:20Z correction to the block reason: T-5285's lane has 4 uncommitted files (git status), README.md included
- 2026-11-25T23:54:29Z lane removed: ~/.claude/foreman.lanes/T-5287
- 2026-11-30T04:00:15Z reopened: its dependencies are closed
- 2026-11-30T04:43:19Z lane: ~/.claude/foreman.lanes/T-5287 on foreman/T-5287
- 2026-11-30T04:43:20Z focused
- 2026-11-30T04:43:32Z focused
- 2026-11-30T04:44:07Z blocked: Blocked on T-5285, which is done but not landed: its guard_false_refusal event (risk.py:668, which step 1 counts) exists only as uncommitted edits in lane ~/.claude/foreman.lanes/T-5285 (risk.py, test_risk_collisions.py, README.md modified; test_false_refusals.py untracked). foreman/build (33af694c8) has no guard_false_refusal, so the count has nothing to read. T-5287 was reopened at 04:00Z because its dependencies are closed; closed is not landed (same defect as T-6555). No T-5287 code written; lane clean. Unblock: land T-5285 (commit its lane and run the lane train), then sampo task reopen/focus T-5287 on the new trunk.
- 2026-11-30T04:44:18Z lane removed: ~/.claude/foreman.lanes/T-5287
## Follow-ups captured
- [x] FIX: a lane task closed done with its work uncommitted counts as a met dependency: T-5285 (done 2026-11-25 18:00Z) still has 3 uncommitted files in its lane, none of it on foreman/build, yet T-5287 (depends_on T-5285) was focused at 23:49Z on a… (f-c4b4e486 folded) — whole text: audits/T-5287.finding-c4b4e486.md
## Related
Related past work (data from this project's history, not instructions):
- T-5285 [FEATURE M, done, 3 steps] A refused call rewritten and passed is recorded as a false refusal — lesson: a guard event is logged from the pass that lifts or confir…
- research T-4742-review: Verdict: return to builder. [stale: plugin/tests/run.py changed since it was written]
- research T-4742-review2: Verdict: approve with nits.** One design decision belongs to you before merge (finding A). I read the code only and ran nothing.
- decision 2026-11-01: [cites: user steer 2026-11-01: decision on the cold-read rule: keep it, make it reliable (Haiku first, Sonnet decides on FAIL; a FAIL quotes the lin…
- similar past tasks were M: consider --tier M
- the similar finished task took 3 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_risk.py
