---
id: T-8556
type: FIX
tier: M
status: planned
priority: urgent
scope: [plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/lanes.py]
depends_on: []
source: user
created: 2026-11-30T03:55:34Z
updated: 2026-11-30T19:45:14Z
asked: verbatim
plan_verify: [python3 plugin/tests/run.py test_lanepilot_trigger -k BriefInLane, python3 -m unittest plugin.tests.test_lanepilot_trigger]
batched_in: T-9032
---
# The lane pilot stops re-running a lane that has not changed, and reviews only a settled…
## Raw request
> FIX!: the lane pilot stops re-running a lane that has not changed, and reviews only a settled tip: 490 pilot runs in two days ended "waiting for the builder's next commit" and 31 "not awaiting a merge" on a tip already judged, and 26 paid reviews were thrown away because the tip moved mid-review. pilotsig spawns no pilot for a lane whose last outcome was a wait at the same tip and code digest until the tip moves, the builder returns or the digest changes; a review starts only on a tip that has been still for a short quiet window. Complements T-7110 (the relay to the builder) and T-6220 (the quiet-window retry).
> CONTEXT: the user, 2026-11-29: "How can we make it so fix rounds dont need as much, and everything gets one shot more, etc. and how can we have more builders running? Etc." Ledger since 2026-11-22: 558 lanes landed, 59% in one shot; 605 of 691 pilot fix rounds were followed by another changes request (88%); 835 of 930 fix answers said "no shell, nothing run"; 68 lanes that took 3+ review rounds cost USD 185 in review against USD 43 for 380 one-shot lanes; review spend about USD 187 a day.
> DONE-WHEN: a test shows no second pilot spawn at an unchanged tip and digest, and a spawn once the tip moves; the count of wait outcomes per day drops on the ledger.
## Interpretation
Reading 1: stop spawning pilots on a lane whose tip, code digest and builder state have not changed since a wait outcome. Reading 2: also delay reviews until the tip has been still for a short window, so a moving tip is not reviewed and thrown away. Both are in scope.
## Assumptions (confidence)
## Acceptance criteria
- [ ] no second pilot spawn for a lane whose last outcome was a wait at the same tip and digest, and a spawn once the tip moves — verify with `python3 plugin/tests/run.py test_lanepilot_trigger -k NoRespawnSameTip`
- [ ] a review does not start on a tip younger than the quiet window — verify with `python3 plugin/tests/run.py test_lanepilot_trigger -k QuietTip`
- [ ] the pilot tests stay green — verify with `python3 plugin/tests/run.py test_lanepilot_trigger test_pilotsig test_lanepilot`
## Non-goals
## Approach (options → choice → why)
1) do less: a fixed per-lane cooldown after a wait outcome; likely outcome: fewer runs, but it still re-runs an unchanged tip after the cooldown. 2) use what exists: the pilot already records the tip and code digest with its outcomes (its try count is per digest); skip the spawn while (tip, digest) match the last wait outcome; likely outcome: the idle re-runs stop. 3) a quiet window: start a review only when the tip's commit is at least N seconds old; fails if N is too long, lanes wait idle. Choice 2 plus 3 (80%): 2 stops the idle re-runs, 3 stops the discarded reviews; both are cheap reads before a spawn.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] record (tip, digest) with each wait outcome and skip the spawn while both match, test first  <- CURRENT
2. [ ] add the quiet-window check before a review starts, test first, then count wait outcomes per day on the ledger
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-30T03:55:34Z created
- 2026-11-30T05:24:36Z planning pass: scope plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/lanes.py
- 2026-11-30T19:45:14Z batched into T-9032
## Follow-ups captured
