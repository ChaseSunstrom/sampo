---
id: T-5178
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/moonstore.py, plugin/lib/fmmoonstore.py, plugin/lib/sampo/moonscale.py, plugin/tests/test_moons_store.py]
depends_on: [T-3051, T-5135]
source: user
created: 2026-11-19T06:11:36Z
updated: 2026-11-26T01:51:12Z
parent: T-4338
big_key: k1
big_sig: 1c1ff049
harness_plan: big
batched_in: T-6778
---
# The moons store reads only what was appended
## Raw request
> Child k1 of T-4338 (Moons at scale): The moons store reads only what was appended
## Interpretation
T-4338's Design, the interfaces this child touches:
- note: existing (done): T-3045 write normalisation of with_this, the Sampo grid, kill repair, data-fed prompts; T-3046 grow --keep in rounds, the night counts survivors (night_ready), families from stored links; T-3047 every kept moon exported as sharded moons-catalogue files, the Moons page lists them, promote draws from all and logs moons_drawn (moonscale.py:1923); T-3310 parallel endpoints, yield per model (moons yield), Sampo-aware kill judge, unique low and medium pool; T-3514 keep_pace rate and ETA (moonscale.py:1072).
- note: in-flight files the children wait on: T-3051 (its lane is dormant) adds 210 lines to moonscale.py and edits rune.py's moonshot branch, so k1, k2, k6, k7, k9 and k10 start after it merges; T-3265 rewrites night.jobs (jobs takes a warn list) and _kalevala_rounds, so k11 starts after it; T-3971's genesis.js change is light, k14 rebases on it; T-5005 and T-5014 own the files k5 and k12 extend.
- note: captured items this plan answers without copying them: T-3525 (fill pace), T-3202 (yield measured: moons-kept-per-day), T-3037 (night gate on survivors, met by T-3046), T-3041 and T-3260 (the user's 10,000 ask). T-3622 stays its own fix: each endpoint takes at most FAILS calls at once (moonscale.py:772), so grow --workers 4 to 8 runs 3; the fill's pace gains from it landing first.
- interface: moonstore.py: snapshot(p) brings moons/index.json up to date by reading only the bytes appended to funnel.jsonl and candidates.jsonl since its stored offsets (a replaced or shrunk file is read whole); the index is written with core.write_atomic, so two readers at once leave a whole one; moonscale.status, survivors and pace read it; moonscale.rows and fate keep their names and results
- decision: catalogue rows take the grid from the row's cell (today every sampo-grid moon exports as user, moonscale.py:2026 reads r.get grid, which rows never hold), plus ground (new, partial, built or empty), evidence (at most 3 task ids, verbs or module names) and drawn (the block, M-NN or gen-N); the index counts each ground state
- decision: moonscale.py is edited by k1, k2, k6, k7 and k9 only, in that order; rune.py and cli.py by k10 only; night.py by k11 only; site/genesis/genesis.js, site/genesis/index.html and plugin/tests/genesis_page.js by k14 only
## Assumptions (confidence)
## Acceptance criteria
- [ ] moonstore.snapshot brings moons/index.json up to date by reading only the bytes appended to funnel.jsonl and candidates.jsonl (a counting opener shows a warm status after 100 appends to a 20,000-row synthetic store reads under 1 percent of its bytes), equals a full read after appends, a torn last line and a replaced or shrunk file, is written atomically, and moonscale.status, survivors and pace give the same numbers from it as from a full read — verify with `python3 plugin/tests/run.py test_moons_store`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] start after T-3051 merges: its lane adds 210 lines to moonscale.py  <- CURRENT
2. [ ] tests first on a synthetic store; moonstore.snapshot with stored offsets and compact fates
3. [ ] moonscale.status, survivors and pace read the snapshot; rows and fate keep their results
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:11:36Z created
- 2026-11-19T06:18:58Z set depends_on=['T-3051', 'T-5135']
- 2026-11-26T01:51:12Z batched into T-6778
## Follow-ups captured
