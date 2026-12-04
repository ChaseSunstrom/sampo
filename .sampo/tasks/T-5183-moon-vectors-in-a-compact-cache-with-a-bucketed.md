---
id: T-5183
type: PERFORMANCE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/moonvec.py, plugin/lib/fmmoonvec.py, plugin/lib/sampo/moonscale.py, plugin/tests/test_moons_vectors.py]
depends_on: [T-5178, T-3051]
source: user
created: 2026-11-19T06:11:36Z
updated: 2026-11-19T06:18:58Z
parent: T-4338
big_key: k2
big_sig: 462c60a9
harness_plan: big
---
# Moon vectors in a compact cache with a bucketed nearest search
## Raw request
> Child k2 of T-4338 (Moons at scale): Moon vectors in a compact cache with a bucketed nearest search
## Interpretation
T-4338's Design, the interfaces this child touches:
- note: existing (done): T-3045 write normalisation of with_this, the Sampo grid, kill repair, data-fed prompts; T-3046 grow --keep in rounds, the night counts survivors (night_ready), families from stored links; T-3047 every kept moon exported as sharded moons-catalogue files, the Moons page lists them, promote draws from all and logs moons_drawn (moonscale.py:1923); T-3310 parallel endpoints, yield per model (moons yield), Sampo-aware kill judge, unique low and medium pool; T-3514 keep_pace rate and ETA (moonscale.py:1072).
- note: in-flight files the children wait on: T-3051 (its lane is dormant) adds 210 lines to moonscale.py and edits rune.py's moonshot branch, so k1, k2, k6, k7, k9 and k10 start after it merges; T-3265 rewrites night.jobs (jobs takes a warn list) and _kalevala_rounds, so k11 starts after it; T-3971's genesis.js change is light, k14 rebases on it; T-5005 and T-5014 own the files k5 and k12 extend.
- note: captured items this plan answers without copying them: T-3525 (fill pace), T-3202 (yield measured: moons-kept-per-day), T-3037 (night gate on survivors, met by T-3046), T-3041 and T-3260 (the user's 10,000 ask). T-3622 stays its own fix: each endpoint takes at most FAILS calls at once (moonscale.py:772), so grow --workers 4 to 8 runs 3; the fill's pace gains from it landing first.
- interface: moonvec.py: vectors.bin (float32 rows via the array module) plus vectors.idx (id, model, row), migrated once from vectors.jsonl and appended after; load(p, model, ids) reads only those rows; nearest(method, rep, x, pool) scans random-hyperplane buckets and agrees with the linear scan over the merge bar; moonscale._vectors, _reps and _nearest delegate
- decision: catalogue rows take the grid from the row's cell (today every sampo-grid moon exports as user, moonscale.py:2026 reads r.get grid, which rows never hold), plus ground (new, partial, built or empty), evidence (at most 3 task ids, verbs or module names) and drawn (the block, M-NN or gen-N); the index counts each ground state
- decision: moonscale.py is edited by k1, k2, k6, k7 and k9 only, in that order; rune.py and cli.py by k10 only; night.py by k11 only; site/genesis/genesis.js, site/genesis/index.html and plugin/tests/genesis_page.js by k14 only
## Assumptions (confidence)
## Acceptance criteria
- [ ] vectors.jsonl migrates once to vectors.bin and vectors.idx and later embeds append to both; load reads only the ids asked; on a seeded 20,000-vector fixture of 64 dimensions the bucketed nearest finds the linear scan's neighbour for every query whose neighbour is over the merge bar while comparing under a tenth of the pool; the shingle fallback is unchanged — verify with `python3 plugin/tests/run.py test_moons_vectors`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] on moonscale.py as T-3051 left it  <- CURRENT
2. [ ] tests first: migration, append, partial load, agreement with the linear scan
3. [ ] moonscale._vectors, _reps and _nearest delegate to moonvec
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:11:36Z created
- 2026-11-19T06:18:58Z set depends_on=['T-5178', 'T-3051']
## Follow-ups captured
