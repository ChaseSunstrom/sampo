---
id: T-9027
type: FEATURE
tier: L
status: planned
priority: normal
scope: [plugin/lib/sampo/owedreport.py, plugin/lib/sampo/hooks.py, plugin/tests/test_owed_report.py, plugin/data/steer-mechanisms.json, CHANGELOG.md]
depends_on: []
source: discovered
created: 2026-11-30T19:21:58Z
updated: 2026-12-03T18:44:48Z
asked: derived
inferred_deps: [T-6835]
inferred_why: T-6835: named in its request
---
# FEATURE: Cut avoidable steers from 14.86 per day toward the target of 1: the 7-day meter…
## Raw request
> FEATURE: Cut avoidable steers from 14.86 per day toward the target of 1: the 7-day meter reads 104 avoidable of 208 messages (50 per 100, flat over 30 days); top roots R7 runs-is-not-done 11.5, R1 read-alone 10.6, R3 stopped-to-ask 9.6, R8 not-visible 8.7 per 100. Carries the steers members of T-6835: T-5998, T-6275, T-6366
## Interpretation
Reading 1 (chosen): the steer meter (steermeter.py, data/steer-roots.json) reads 104 avoidable of 208 messages in 7 days; the newest avoidable rows for R7, R8 and R3 are overwhelmingly the user asking for a status, throughput, cost or timeline report the lead should have sent unasked (or stopping to report instead of acting under the standing full-autonomy grant). Cut that class with one mechanism at turn end: an owed-report check that fires when work moved since the last report (lanes landed or parked, queue changed, cost moved) or the user's last message asked for status, and the lead's last reply carries no status block (done, in flight, blocked, throughput/cost, a time for the rest). Reading 2 (ruled out): retune the classifier or the roots so fewer rows count as avoidable, because that games the meter and models only advise; Reading 3 (ruled out): one more steer-recur meta-task, because steerrecur.py already files those and the rate stayed flat over 30 days.
## Assumptions (confidence)
## Acceptance criteria
- [ ] owed() names the missing status parts when lanes landed or parked since the last report, or the last user message asks for status, throughput, cost or a timeline, and the reply has no status block; and names nothing for a turn where nothing moved — verify with `python3 plugin/tests/run.py test_owed_report`
- [ ] The Stop hook returns the owed-report reason once per change (no loop), logs a stop_gate event with kind owed_report, and never fires in a headless, lane or sub-agent session — verify with `python3 plugin/tests/run.py test_owed_report -k StopHook`
- [ ] steer-mechanisms.json lists owed_report in the R7 and R8 kinds so steerrecur reads its firings — verify with `python3 plugin/tests/run.py test_steer_recur`
## Non-goals
## Approach (options → choice → why)
Option 1: a new module plugin/lib/sampo/owedreport.py with a pure function owed(state, last_reply, last_user) returning the missing parts, wired into the Stop hook beside the existing idle_stop/stop_gate and logging a stop_gate event with kind owed_report; steer-mechanisms.json R7/R8 kinds gain owed_report; likely outcome: deterministic, testable, fires only when something moved so it does not nag. Option 2: use-what-exists: extend the PushNotification nudge (_push_nudge) and sampo status; likely outcome: only reaches an away user and does nothing for a present one who asks mid-turn, so R8 stays. Option 3: do-less: rely on steerrecur's why-did-the-mechanism-not-catch-it tasks; fails if: they already exist and the 30-day rate is flat (44.8 to 47.5 per 100). Option 4: prompt-only rule text in rules/sampo.md; fails if: rules were already added (rules 19-26) and the rate did not move, and rule text costs about 2 KB per prompt. Choice 1 (60%): the only option that acts at the moment the steer happens, is checkable without a model, and is bounded to one hook path call with no model call.
## Risks and rollback
Risk: the hook nags a lead mid-flow or loops. Bounded by a once-per-change key, skipped for headless, lane and sub-agent sessions, no model call on the hook path. Rollback: drop the one owedreport call in hooks._stop; the module and data kinds are inert without it.
## Execution prompt
## Steps
1. [ ] Write plugin/tests/test_owed_report.py first: owed() cases (landed since report, status-ask, nothing moved, reply with block, away session) and the Stop-hook cases (once per change, no headless/lane/sub-agent); run red  <- CURRENT
2. [ ] Add plugin/lib/sampo/owedreport.py (pure owed(), reads only the ledger, the queue and the last two messages, no model) and wire it into hooks._stop beside stop_gate with a once-per-change key
3. [ ] Add owed_report to the R7 and R8 kinds in plugin/data/steer-mechanisms.json; keep test_steer_recur green; add a CHANGELOG line
4. [ ] Run the full gates once (sampo check), then record the meter read: sampo steers --json 7d per-100 before and after as a note in the task log (the rate itself is a lagging check, not a gate)
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-30T19:21:58Z created
- 2026-12-03T18:44:48Z set scope=['plugin/lib/sampo/owedreport.py', 'plugin/lib/sampo/hooks.py', 'plugin/tests/test_owed_report.py', 'plugin/data/steer-mechanisms.json', 'CHANGELOG.md']
## Follow-ups captured
