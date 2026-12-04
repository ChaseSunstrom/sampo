---
id: T-5190
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/night.py, plugin/tests/test_moons_night.py]
depends_on: [T-5188, T-3265, T-5293]
source: user
created: 2026-11-19T06:11:37Z
updated: 2026-12-01T18:56:56Z
parent: T-4338
big_key: k11
big_sig: a6c1088d
harness_plan: big
batched_in: T-6734
---
# The fill runs unattended: the night by deadline, the hourly tick when idle
## Raw request
> Child k11 of T-4338 (Moons at scale): The fill runs unattended: the night by deadline, the hourly tick when idle
## Interpretation
T-4338's Design, the interfaces this child touches:
- note: live store on 2026-11-19: 64,925 candidates, 2,496 kept (about 50 a day since 2026-11-11; 1,828 user grid, 668 sampo grid), 1,173 pooled; vectors.jsonl 523 MB for 60,469 bge-m3 rows; the exported catalogue holds 321 kept from 2026-11-04; no moons_drawn event was ever logged; the night grows with --max-calls 250 once a night (plugin/lib/sampo/night.py:119) and the fill otherwise runs by hand.
- decision: moonscale.py is edited by k1, k2, k6, k7 and k9 only, in that order; rune.py and cli.py by k10 only; night.py by k11 only; site/genesis/genesis.js, site/genesis/index.html and plugin/tests/genesis_page.js by k14 only
## Assumptions (confidence)
## Acceptance criteria
- [ ] the night's moons grow runs --keep 10000 --hours inside JOB_TIMEOUT instead of 250 calls, then a small local moons held, and moons ground runs every night a kept moon exists; the timer's tick (never the Stop hook's sweep) starts one detached grow --keep 10000 --hours 1 --local-only at nice 19 only while kept is under TARGET, no grow holds the store, a local model answers, the box is not busy, the project is not sensitive and no fill stopped on low-yield or bar-slipped in the last 24 hours — verify with `python3 plugin/tests/run.py test_moons_night`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] start after T-3265 merges: it rewrites night.jobs and _kalevala_rounds  <- CURRENT
2. [ ] tests first on night.jobs and night.tick with the model probe, store lock, load and the last moons_grow event faked
3. [ ] the jobs and tick changes; the started fill's pid kept so the next tick sees it running; tick's docstring names the child
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:11:37Z created
- 2026-11-19T06:19:00Z set depends_on=['T-5188', 'T-3265', 'T-5293']
- 2026-11-26T01:50:50Z batched into T-6734
## Follow-ups captured
- [ ] FIX: night.py:131's nightly 'cards grow --keep' job passes no --max-calls (moons passes 250), so it can run about 3 h each night; give it --max-calls 250 or a shorter timeout (post-merge review of T-3105) (f-5890feab followup)
- [ ] FIX: Night's heavy-job land wait (T-4278 review): night.py:740 waits after the spend, usage, panic and breaker checks, so a paid heavy job can start on a usage reading 30 minutes old; each heavy job gets its own 30-minute wait, so a stuck land … (f-8d610ee3 discovered) — whole text: audits/T-5190.finding-8d610ee3.md
- [ ] FIX: the CHANGELOG entry serves no plan step (recurring nit); the decision log's nightly premise is wrong (night.py:112 runs `--file`, not plain repeats) (f-ae359468 discovered)
