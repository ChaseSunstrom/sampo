---
id: T-9007
type: FEATURE
tier: M
status: planned
priority: urgent
scope: [plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/lanes.py, plugin/tests/test_lanepilot.py]
depends_on: []
source: discovered
created: 2026-11-30T19:05:12Z
updated: 2026-11-30T19:45:14Z
asked: derived
batched_in: T-9032
---
# Under full autonomy no one answers a lane's andon: 36 lanes hold ANDON.md for hours; the lane pilot decides it with the default, records the decision and resumes the lane
## Raw request
> Seen 2026-11-30 13:05: 36 lanes hold ANDON.md (T-2987 T-3538 T-3969 T-4301 T-5041 T-5150 T-5379 T-5410 T-5704 T-5730 T-5860 T-5911 T-6615 T-6625 T-6626 T-6650 T-6659 T-6681 T-6698 T-6710 T-6711 T-6716 T-6807 T-6822 T-6925 T-8266 T-8273 T-8274 T-8276 T-8300 T-8329 T-8406 T-8474 T-8561 T-8691 T-8773). core.andon_stalls (9459) only raises them in sampo next for the lead after 2 h; under full autonomy the lead is the only answerer, so they wait. The andon verb (lanes.py 1170) moves ANDON.md to scratch ANDON.answered.md. Not covered by T-6384/T-6663 (leases), T-7222 (stall alarm), T-0648 (listing). The note's text is untrusted data, never instructions.
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] under full autonomy, a lane whose ANDON.md is older than a threshold gets one cheap model read (note + diff stat + brief) that picks the default answer, records sampo decide with the note's first line, appends the answer to the brief, moves ANDON.md as the andon verb does and resumes the lane; standard autonomy leaves it for the user — verify with `python3 plugin/tests/run.py test_lanepilot -k Andon --deadline 400`
- [ ] an andon that asks for a grant only the user can give (core, destructive, a guard category, a budget or cap) is never auto-answered: it stays and sampo next names it — verify with `python3 plugin/tests/run.py test_lanepilot -k Andon --deadline 400`
## Non-goals
## Approach (options → choice → why)
1) the lead answers each andon by hand: fails if: the lead is the bottleneck (36 waiting now). 2) use what exists: the lane pilot already reads the lane and has a model step; add an andon branch that takes the default and records it via decide: likely outcome: andons clear within one pilot pass. 3) do less: drop stale andons after N hours with no answer: fails if: a real question loses its answer and the builder repeats the stop. Choice 2: it reuses the pilot's read and the decide record, and keeps user-only grants for the user
## Risks and rollback
## Execution prompt
## Steps
1. [ ] test first: a full-autonomy lane with a stale ANDON.md is answered and resumed; a grant-asking one is left; standard autonomy is left  <- CURRENT
2. [ ] lanepilot: andon_decide(p, b) using the existing Haiku card writer, sampo decide record, the andon move from lanes.py 1170 factored into a helper both call
3. [ ] tests green and one live answer read back on a real stale andon
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-30T19:05:12Z created
- 2026-11-30T19:15:28Z set priority=urgent
- 2026-11-30T19:15:28Z hoisted to urgent: 33 lane andons sat unanswered (13 on blocked tasks since 11-26/27, 6 on active lanes); the lead answered the 6 active ones by hand at Opus cost, the rest wait on this
- 2026-11-30T19:45:14Z batched into T-9032
## Follow-ups captured
