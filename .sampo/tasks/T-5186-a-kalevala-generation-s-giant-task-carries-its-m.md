---
id: T-5186
type: FEATURE
tier: S
status: planned
priority: normal
scope: [plugin/lib/sampo/kalevala_giant.py, plugin/tests/test_kalevala_moons.py]
depends_on: [T-5184, T-5014, T-5328]
source: user
created: 2026-11-19T06:11:37Z
updated: 2026-11-26T01:50:50Z
parent: T-4338
big_key: k12
big_sig: 1738228a
harness_plan: big
batched_in: T-6734
---
# A Kalevala generation's GIANT task carries its moon draw
## Raw request
> Child k12 of T-4338 (Moons at scale): A Kalevala generation's GIANT task carries its moon draw
## Interpretation
T-4338's Design, the interfaces this child touches:
- note: in flight (lanes): T-3051 misses into prompts and a miss rate per generation; T-3130 the live Moons tile sparkline; T-4868 the site's daily stats and genesis export refresh; T-5005 sampo measure and its MEASURES registry (plugin/lib/sampo/measure.py); T-5014 kalevala gen writes a GIANT task (plugin/lib/sampo/kalevala_giant.py); T-5025 kalevala select records what landed; T-3265 night's Kalevala rounds get a wall-clock cap (night.jobs and _kalevala_rounds); T-3971 an Uplift stage on the tower page (32 lines of site/genesis/genesis.js). T-3042 step 4 (the fill to 10,000) is what this milestone's unattended fill completes.
## Assumptions (confidence)
## Acceptance criteria
- [ ] kalevala gen's GIANT task Design gains one input line per drawn moon (id, title, grounding and evidence); the draw is picked dry before the project lock and recorded with block gen-N only after the task is saved, so a rerun for the same gen draws nothing; a project with no kept moon writes none and the task still passes big check — verify with `python3 plugin/tests/run.py test_kalevala_moons`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] tests first on T-5014's fixture once it is merged; giant_task calls moondraw.draw  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:11:37Z created
- 2026-11-19T06:18:59Z set depends_on=['T-5184', 'T-5014', 'T-5328']
- 2026-11-26T01:50:50Z batched into T-6734
## Follow-ups captured
