---
id: T-10418
type: FEATURE
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-03T15:38:02Z
updated: 2026-12-03T15:38:24Z
asked: derived
---
# Hand-close sweep: close derivable hand-close lanes headlessly with a cheap model and add an oldest-hand-close SLO line
## Raw request
> Hand-close sweep: close derivable hand-close lanes headlessly with a cheap model and add an oldest-hand-close SLO line
## Interpretation
Reading 1 (chosen): a runner sweep step that closes merged lanes left for a hand close whose missing field is derivable (changelog line, why-not-caught, audit at the tip), re-evaluating refused closes when a field becomes derivable, ranked oldest first with age escalation, plus an oldest-hand-close age line in sampo next and the status band. Reading 2 (ruled out): only adding the age line, because the 13.5 h median wait comes from closes nobody retries, so a display alone fixes nothing. Reading 3 (ruled out): the pilot recording audits at accept time (T-9328, T-9061), because those prevent new hand closes while this clears the lanes already waiting.
## Assumptions (confidence)
## Acceptance criteria
- [ ] A merged lane left for a hand close whose missing field is derivable is closed by one runner sweep step through sampo do sweep-lanes with no lead turn, a refused close is re-evaluated when its field becomes derivable at an unchanged brief and tip, the queue is ranked oldest first, and the oldest hand-close age shows in sampo next and the status band — verify with `python3 plugin/tests/run.py test_lanes -k HandCloseSweep`
## Non-goals
## Approach (options → choice → why)
Option 1: a sweep step in the runner (serve.py) that, per waiting lane, derives the missing close fields (changelog from the diff, why-not-caught from the builder report, audit via one cheap-model review cached by diff) and finishes the close, with a ranked queue in lanes.py and the age line in hand_close_line; likely outcome: median wait drops to under 30 min for derivable classes. Option 2: use-what-exists: extend sampo do sweep-lanes (already recovers stopped lanes) with a close pass and reuse hand_close_line's Log marks for the queue; likely outcome: least new code, the same result, chosen as the base of Option 1. Option 3: do-less: only print the oldest age; fails if: the lanes still wait, since no one closes them. Option 4: close inside every land cycle; fails if: it holds the train lock longer (T-4537, T-5823 show retries under the lock cost 17-minute waits). Choice 2 folded into 1 (75%): the sweep runs outside the train lock, reuses existing recovery plumbing and adds the age line.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] test-first: HandCloseSweep in plugin/tests/test_lanes.py red (derivable lane closes in one sweep, refused close re-evaluated when its field becomes derivable, queue ranked by age with escalation, oldest-age line shown)  <- CURRENT
2. [ ] sweep step in serve.py runner with lanes.py and train.py helpers: classify derivable close classes, close them headlessly on a cheap model through sampo do sweep-lanes, rank by age, outside the train lock
3. [ ] oldest hand-close age line in hand_close_line and the status band; docs/map line; NUMBERS: median merge-to-done hours before and after
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_lanes -k HandCloseSweep` → ✗ exit 1 · run.py: no test matches test_lanes with -k HandCloseSweep [ran] [world c30dcdb9a4] (2026-12-03T15:38:24Z)
## Log
- 2026-12-03T15:38:02Z created
## Follow-ups captured
