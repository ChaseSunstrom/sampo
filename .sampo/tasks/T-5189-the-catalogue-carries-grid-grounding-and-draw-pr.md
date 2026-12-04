---
id: T-5189
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/moonscale.py, plugin/tests/test_moons_export.py]
depends_on: [T-5179, T-5184, T-5187, T-3051]
source: user
created: 2026-11-19T06:11:37Z
updated: 2026-11-26T01:51:12Z
parent: T-4338
big_key: k9
big_sig: 6cc504ad
harness_plan: big
batched_in: T-6778
---
# The catalogue carries grid, grounding and draw; promote shares the draw lock
## Raw request
> Child k9 of T-4338 (Moons at scale): The catalogue carries grid, grounding and draw; promote shares the draw lock
## Interpretation
T-4338's Design, the interfaces this child touches:
- note: existing (done): T-3045 write normalisation of with_this, the Sampo grid, kill repair, data-fed prompts; T-3046 grow --keep in rounds, the night counts survivors (night_ready), families from stored links; T-3047 every kept moon exported as sharded moons-catalogue files, the Moons page lists them, promote draws from all and logs moons_drawn (moonscale.py:1923); T-3310 parallel endpoints, yield per model (moons yield), Sampo-aware kill judge, unique low and medium pool; T-3514 keep_pace rate and ETA (moonscale.py:1072).
- note: in-flight files the children wait on: T-3051 (its lane is dormant) adds 210 lines to moonscale.py and edits rune.py's moonshot branch, so k1, k2, k6, k7, k9 and k10 start after it merges; T-3265 rewrites night.jobs (jobs takes a warn list) and _kalevala_rounds, so k11 starts after it; T-3971's genesis.js change is light, k14 rebases on it; T-5005 and T-5014 own the files k5 and k12 extend.
- note: captured items this plan answers without copying them: T-3525 (fill pace), T-3202 (yield measured: moons-kept-per-day), T-3037 (night gate on survivors, met by T-3046), T-3041 and T-3260 (the user's 10,000 ask). T-3622 stays its own fix: each endpoint takes at most FAILS calls at once (moonscale.py:772), so grow --workers 4 to 8 runs 3; the fill's pace gains from it landing first.
- decision: catalogue rows take the grid from the row's cell (today every sampo-grid moon exports as user, moonscale.py:2026 reads r.get grid, which rows never hold), plus ground (new, partial, built or empty), evidence (at most 3 task ids, verbs or module names) and drawn (the block, M-NN or gen-N); the index counts each ground state
- decision: moonscale.py is edited by k1, k2, k6, k7 and k9 only, in that order; rune.py and cli.py by k10 only; night.py by k11 only; site/genesis/genesis.js, site/genesis/index.html and plugin/tests/genesis_page.js by k14 only
## Assumptions (confidence)
## Acceptance criteria
- [ ] a catalogue row takes its grid from its cell (a sampo-grid moon exports as sampo), carries ground, evidence and drawn (M-NN or gen-N); the index counts each ground state; promote takes moondraw.draw_lock instead of store_lock, so it promotes while a keep run holds the store and never takes a moon a draw already took — verify with `python3 plugin/tests/run.py test_moons_export`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] on moonscale.py as T-3051 left it  <- CURRENT
2. [ ] tests first: a fixture store with both grids, grounding and a draw, exported to a temp folder; promote with store_lock held elsewhere
3. [ ] catalogue and _write_catalogue fields; promote's lock
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:11:37Z created
- 2026-11-19T06:18:59Z set depends_on=['T-5179', 'T-5184', 'T-5187', 'T-3051']
- 2026-11-26T01:51:12Z batched into T-6778
## Follow-ups captured
