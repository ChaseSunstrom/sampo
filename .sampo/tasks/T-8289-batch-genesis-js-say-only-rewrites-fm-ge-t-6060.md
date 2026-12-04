---
id: T-8289
type: FEATURE
tier: L
status: blocked
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-29T23:25:18Z
updated: 2026-12-03T12:51:17Z
asked: derived
batch: [T-5062, T-6071, T-6464, T-7455, T-7831, T-7981, T-8005, T-8012]
inferred_deps: [T-3971, T-7026, T-7047]
inferred_why: T-3971: named in its request; T-7026: named in its request; T-7047: named in its request
---
# Batch: genesis.js `say()` only rewrites "fm ge…; T-6060 follow-up: headless children (ri…; Before T-5021 wires place_ca…
## Raw request
> T-5062: genesis.js `say()` only rewrites "fm genesis", not "sampo genesis", in fields the export doesn't already rewrite
> (a follow-up captured on T-3971)
> T-6071: T-6060 follow-up: headless children (rival reads, calling cards, pilot reviewers via claude -p, fixers) record no per-lane tokens, so sampo cost --vs-native undercounts those roles; log each headless child's usage with its task and role so every role is priced
> T-6464: Before T-5021 wires place_capture (T-5011 review): cap models._send retries on the capture path (3x timeout plus 2x20 s per backend against the 8 s budget), add a capture-place exam kind so models.live can ever be true, and guard got is None at place.py:112 when timeout<=0
> (a follow-up captured on T-5246)
> T-7455: T-7047 step 3 claimed breaker.check in the smoke retry and train retry loops; neither calls it (only lanes.recover calls breaker.guard). Wire the breaker to those repeat loops, or confirm they are bounded by a counter and say so in the brief.
> (a follow-up captured on T-7047)
> T-7831: _kept_lanes reads fresh.meta after _set_resume, which returns find_brief's None for a vanished brief: an AttributeError in the pool pick (from T-7110's audit)
> T-7981: Shadow build child has no Sampo project since T-7834: HOME is a temp folder and no FOREMAN_HOME/FOREMAN_STATE is set, so find_project returns None and every shadow grade reads no commit. Seed a temp FOREMAN_STATE holding copies (never links) of only the project meta.json and the task's brief, and pin that the child still cannot write the real state or trust record
> (a follow-up captured on T-7834)
> T-8005: FEATURE: local parity record carries the Claude side's wall time, tokens and review verdicts too (T-7026 follow-up)
> T-8012: sweep the other unguarded b.meta["lane"] reads that can KeyError on a lane-less brief (core.py ~9474/9498, serve.py ~1522/1533, doctor.py ~3460, pilotsig.py ~1227, recover.py ~247): guard each or prove its filter, one test per real path (found by the T-7987 builder)
> (a follow-up captured on T-7987)
## Interpretation
Reading 1: do T-5062, T-6071, T-6464, T-7455, T-7831, T-7981, T-8005, T-8012 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-8289. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-5062: genesis.js `say()` only rewrites "fm genesis", not "sampo genesis", in fields the export… works
- [ ] T-6071: T-6060 follow-up: headless children (rival reads, calling cards, pilot reviewers via… works
- [ ] T-6464: Before T-5021 wires place_capture (T-5011 review): cap models._send retries on the… works
- [ ] T-7455: T-7047 step 3 claimed breaker.check in the smoke retry and train retry loops; neither… works
- [ ] T-7831: _kept_lanes reads fresh.meta after _set_resume, which returns find_brief's None for a… works
- [ ] T-7981: Shadow build child has no Sampo project since T-7834: HOME is a temp folder and no… works
- [ ] T-8005: FEATURE: local parity record carries the Claude side's wall time, tokens and review… works
- [ ] T-8012: Sweep the other unguarded b.meta["lane"] reads that can KeyError on a lane-less brief… works
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] T-5062: genesis.js `say()` only rewrites "fm genesis", not "sampo genesis", in fields the export…  <- CURRENT
2. [ ] T-6071: T-6060 follow-up: headless children (rival reads, calling cards, pilot reviewers via…
3. [ ] T-6464: Before T-5021 wires place_capture (T-5011 review): cap models._send retries on the…
4. [ ] T-7455: T-7047 step 3 claimed breaker.check in the smoke retry and train retry loops; neither…
5. [ ] T-7831: _kept_lanes reads fresh.meta after _set_resume, which returns find_brief's None for a…
6. [ ] T-7981: Shadow build child has no Sampo project since T-7834: HOME is a temp folder and no…
7. [ ] T-8005: FEATURE: local parity record carries the Claude side's wall time, tokens and review…
8. [ ] T-8012: Sweep the other unguarded b.meta["lane"] reads that can KeyError on a lane-less brief…
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-29T23:25:18Z created
- 2026-12-03T12:51:17Z blocked: L task: lane brief refuses L tiers until T-10304 (lane brief takes an L task) lands; it is accepted and in the priority landing wave; unblock and brief it to a Sonnet builder then
## Follow-ups captured
