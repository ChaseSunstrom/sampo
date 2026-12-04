---
id: T-10415
type: PERFORMANCE
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-03T15:37:42Z
updated: 2026-12-03T15:38:11Z
asked: derived
---
# Stop respawning the pilot for lanes it refuses from state alone: key every gate() refusal as a wait, call gate before pilotsig.spawn, file dead ends from _settle, narrow _code_digest
## Raw request
> Stop respawning the pilot for lanes it refuses from state alone: key every gate() refusal as a wait, call gate before pilotsig.spawn, file dead ends from _settle, narrow _code_digest
## Interpretation
Reading 1 (chosen): extend T-9372's keyed wait (pilot_gate_key, _note_gate, _gate_wait) from the close gate's refusal to every gate() refusal, so a lane refused from state alone spawns no pilot process until its tip or brief inputs change; also call dead ends from the detached land _settle and narrow _code_digest so a merge of unrelated lanepilot.py or pilotsig.py code no longer resets the 3-try cap. Reading 2 (ruled out): just raise the try cap or lengthen the cooldown, because that only slows the respawns and still resets on every digest change.
## Assumptions (confidence)
## Acceptance criteria
- [ ] A lane refused by gate() spawns no pilot process until its tip or brief inputs change, and a repeated deterministic refusal files one defect task — verify with `python3 plugin/tests/run.py test_pilotsig -k GateRefusalKeyed`
- [ ] _code_digest changes only when the pilot's decision logic changes, not on any edit of lanepilot.py or pilotsig.py — verify with `python3 plugin/tests/run.py test_pilotsig -k CodeDigestNarrow`
## Non-goals
## Approach (options → choice → why)
Option 1: key every gate() refusal as a wait (reuse _note_gate/_gate_wait), check gate before pilotsig.spawn, call _dead_end from _settle, hash only the decision-logic functions in _code_digest; likely outcome: spawns drop to those with a changed tip or brief, one defect task per repeated refusal. Option 2: use-what-exists: only widen _gate_refusal to match more reasons; likely outcome: covers refusals that arrive as pilot exceptions but still spawns a process to learn them, so the 62% remain. Option 3: do-less: narrow _code_digest only; fails if refusals still respawn on the 30 s sweep and cap resets stay per tip. Option 4: lengthen EXCEPTION_COOLDOWN_S; fails if a tip or brief change should wake the lane at once and 19 h of waits persist. Choice 1 (80%): it removes the spawn itself, reuses the T-9372 mechanism, and keeps a changed tip or brief as the only wake.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Tests first: GateRefusalKeyed (a gate refusal spawns nothing until tip or brief changes; one defect task on repeat) and CodeDigestNarrow, red on trunk  <- CURRENT
2. [ ] Key every gate() refusal like T-9372's close-gate wait (_note_gate/_gate_wait), call gate before pilotsig.spawn, and call _dead_end from the detached land _settle
3. [ ] Narrow _code_digest to the decision-logic functions, run test_pilotsig and the lanepilot tests, record before/after spawn counts
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_pilotsig -k GateRefusalKeyed` → ✗ exit 1 · run.py: no test matches test_pilotsig with -k GateRefusalKeyed [ran] [world c30dcdb9a4] (2026-12-03T15:38:11Z)
- (ac 2) `python3 plugin/tests/run.py test_pilotsig -k CodeDigestNarrow` → ✗ exit 1 · run.py: no test matches test_pilotsig with -k CodeDigestNarrow [ran] [world c30dcdb9a4] (2026-12-03T15:38:11Z)
## Log
- 2026-12-03T15:37:42Z created
## Follow-ups captured
