---
id: T-5182
type: FEATURE
tier: S
status: done
priority: normal
scope: [site/genesis/genesis.js, site/genesis/index.html, plugin/tests/genesis_page.js, plugin/tests/test_moons_page.py, site/genesis/genesis.css]
depends_on: []
source: user
created: 2026-11-19T06:11:36Z
updated: 2026-11-25T17:42:24Z
parent: T-4338
big_key: k14
big_sig: 5b31d5c3
harness_plan: big
builder_model: haiku
lane_branch: foreman/T-5182
base: 792be2ca6d31f9d0ba1d95191dcd49f775b4c6e3
base_tree: 8d19c3cc0a4cae39f64431a95b44847beead393c
predict_minutes: 22
predict_attempts: 1
plan0_at: 2026-11-25T16:43:29Z
plan0_scope: [site/genesis/genesis.js, site/genesis/index.html, plugin/tests/genesis_page.js, plugin/tests/test_moons_page.py]
ptier: small
ptier_why: claimed S
verified: strong
---
# The Moons page filters by grounding and badges a drawn moon
## Raw request
> Child k14 of T-4338 (Moons at scale): The Moons page filters by grounding and badges a drawn moon
## Interpretation
T-4338's Design, the interfaces this child touches:
- note: in flight (lanes): T-3051 misses into prompts and a miss rate per generation; T-3130 the live Moons tile sparkline; T-4868 the site's daily stats and genesis export refresh; T-5005 sampo measure and its MEASURES registry (plugin/lib/sampo/measure.py); T-5014 kalevala gen writes a GIANT task (plugin/lib/sampo/kalevala_giant.py); T-5025 kalevala select records what landed; T-3265 night's Kalevala rounds get a wall-clock cap (night.jobs and _kalevala_rounds); T-3971 an Uplift stage on the tower page (32 lines of site/genesis/genesis.js). T-3042 step 4 (the fill to 10,000) is what this milestone's unattended fill completes.
- note: in-flight files the children wait on: T-3051 (its lane is dormant) adds 210 lines to moonscale.py and edits rune.py's moonshot branch, so k1, k2, k6, k7, k9 and k10 start after it merges; T-3265 rewrites night.jobs (jobs takes a warn list) and _kalevala_rounds, so k11 starts after it; T-3971's genesis.js change is light, k14 rebases on it; T-5005 and T-5014 own the files k5 and k12 extend.
- decision: moonscale.py is edited by k1, k2, k6, k7 and k9 only, in that order; rune.py and cli.py by k10 only; night.py by k11 only; site/genesis/genesis.js, site/genesis/index.html and plugin/tests/genesis_page.js by k14 only
## Assumptions (confidence)
## Acceptance criteria
- [x] in a new grounding mode of genesis_page.js (the catalogue mode's output unchanged, test_genesis asserts it whole), a Grounding select (any, new, partial, built) filters the rows with the other filters, a drawn moon shows its block as a badge, rows without ground or drawn still render, and the new text goes in through textContent only — verify with `python3 plugin/tests/run.py test_moons_page test_genesis`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] rebase on T-3971's genesis.js change if it merged first
2. [x] tests first through node and genesis_page.js on synthetic catalogue rows with the fields Design names
3. [x] the select in index.html, the filter and badge in genesis.js's moonsCatalogue
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `timeout 300 python3 plugin/tests/run.py test_moons_page test_genesis 2>&1 | tail -40` → exit 0 · Ran 250 tests in 68.0s (27 jobs, 16 at a time; slowest: GenerationReview 14s, ProofBeforePresentation 14s, GenesisLive 12s; cpu 122.3 s; waited 32 s of 68 s wall for a slot (47%), 200 s summed over jobs) / OK [ran] [tree 7916f588669a] [world c30dcdb9a4] (2026-11-25T16:46:50Z)
- (step 2) `timeout 300 python3 plugin/tests/run.py test_moons_page test_genesis 2>&1 | tail -40` → exit 0 · Ran 250 tests in 68.0s (27 jobs, 16 at a time; slowest: GenerationReview 14s, ProofBeforePresentation 14s, GenesisLive 12s; cpu 122.3 s; waited 32 s of 68 s wall for a slot (47%), 200 s summed over jobs) / OK [ran] [tree 7916f588669a] [world c30dcdb9a4] (2026-11-25T16:46:50Z)
- (step 2) `python3 plugin/tests/run.py test_moons_page` → exit 0 · Ran 0 tests in 11.9s (0 jobs, 16 at a time; slowest: ; cpu 11.0 s); 3 more green in the cache / OK [ran] [tree 7916f588669a] [world c30dcdb9a4] (2026-11-25T16:47:07Z)
- (step 3) `python3 plugin/tests/run.py test_moons_page test_genesis` → exit 0 · Ran 0 tests in 26.3s (0 jobs, 16 at a time; slowest: ; cpu 24.5 s); 250 more green in the cache / OK [ran] [tree 7916f588669a] [world c30dcdb9a4] (2026-11-25T16:47:35Z)
- (step 3) `python3 plugin/tests/run.py test_moons_page test_genesis` → exit 0 · Ran 0 tests in 26.8s (0 jobs, 16 at a time; slowest: ; cpu 24.7 s); 250 more green in the cache / OK [ran] [tree 85bb6b5fec19] [world c30dcdb9a4] (2026-11-25T16:49:34Z)
- (step 1) `git merge-base --is-ancestor 20cd7c081 HEAD && echo T-3971 in base` → exit 0 · T-3971 in base [ran] [tree 85bb6b5fec19] [world c30dcdb9a4] (2026-11-25T16:49:40Z)
- (step 3) `sampo shot http://127.0.0.1:8765/genesis/index.html` → ✗ exit 1 · sampo: running the lane's own plugin at ~/.claude/foreman.lanes/T-5182 / ✗ http://127.0.0.1:8765/genesis/index.html: did not load: net::ERR_CONNECTION_REFUSED [ran] [tree 85bb6b5fec19] [world c30dcdb9a4] (2026-11-25T16:52:33Z)
- (step 3) `sampo shot http://127.0.0.1:8765/genesis/index.html` → exit 0 · frame-00.png … frame-04.png (5 frames 250 ms apart, real time) / poster.png (frame-00.png: the most painted of 5) [ran] [tree 85bb6b5fec19] [world c30dcdb9a4] (2026-11-25T16:52:56Z)
- (ac 1) `python3 plugin/tests/run.py test_moons_page test_genesis` → exit 0 · reused: the same command passed on this tree and world at 2026-11-25T16:49:34Z [ran] [tree 85bb6b5fec19] [world c30dcdb9a4] (2026-11-25T16:53:07Z)
- (audit self) `self: reviewed the diff. Grounding text and chip go in through textContent, class names sanitized; catalogue mode output unchanged (test_genesis green); the grounding filter only forces the sharded path when set, plain paging unchanged; rows with no ground or no draw render. genesis.css is a logged scope widening. Visual check of the Grounding select and badge in a browser is NOT done: the Moons catalogue did not load in headless capture` → no findings [tree 85bb6b5fec19] (2026-11-25T16:53:07Z)
- `python3 plugin/tests/run.py test_moons_page test_genesis` → exit 0 · reused: the same command passed on this tree and world at 2026-11-25T16:53:07Z [ran] [tree 85bb6b5fec19] [world c30dcdb9a4] (2026-11-25T16:53:32Z)
- (audit self) `self: reviewed the diff. Grounding text and chip go in through textContent, class names sanitized; catalogue mode output unchanged (test_genesis green); the grounding filter only forces the sharded path when set, plain paging unchanged; rows with no ground or no draw render. genesis.css is a logged scope widening. Visual check of the Grounding select and badge in a browser is NOT done: the Moons catalogue did not load in headless capture` → no findings [tree 85bb6b5fec19] (2026-11-25T16:53:32Z)
## Log
- 2026-11-19T06:11:36Z created
- 2026-11-25T16:43:19Z lane: ~/.claude/foreman.lanes/T-5182 on foreman/T-5182
- 2026-11-25T16:43:29Z focused
- 2026-11-25T16:43:29Z predicted from its closes: 22 min, 1 attempt(s)
- 2026-11-25T16:43:33Z focused
- 2026-11-25T16:45:38Z set scope=['site/genesis/genesis.js', 'site/genesis/index.html', 'plugin/tests/genesis_page.js', 'plugin/tests/test_moons_page.py', 'site/genesis/genesis.css']
- 2026-11-25T16:45:38Z scope widened: site/genesis/genesis.css — the chip and badge styles and the filter bar's fourth column live there; the page's markup has no other stylesheet
- 2026-11-25T16:47:37Z step 1: rebase not needed — T-3971's genesis.js change (20cd7c081) is already an ancestor of the base 792be2ca6
- 2026-11-25T16:52:34Z surface: the Genesis page served over HTTP renders its data (genesis.json 200). The Moons catalogue loads its shards only when scrolled near, and headless capture never fetched them, so the Grounding select and the badge were NOT seen in a browser; they are covered by test_moons_page's stub-DOM run only. Visual check of the catalogue bar is open.
- 2026-11-25T16:53:36Z affected tests waived: sampo run worker: the lane runs its own tests and the merge runs the affected gate once (T-6441); test_moons_page and test_genesis pass here
- 2026-11-25T16:53:39Z done
- 2026-11-25T16:53:47Z committed aae9fbfe4 (6 files)
- 2026-11-25T17:42:24Z lane removed: ~/.claude/foreman.lanes/T-5182 (branch foreman/T-5182 kept: not merged)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5186 [FEATURE S, planned, 1 steps] A Kalevala generation's GIANT task carries its moon draw
- T-5181 [FEATURE M, planned, 3 steps] Measures of the moons in sampo measure
- T-5188 [FEATURE M, planned, 3 steps] The moons verbs: ground, held, draw and grow --hours
- decision 2026-11-04: [cites: user steer 2026-11-04: MOON CATALOGUE AT SCALE: grow the Moons catalogue to 10,000 candidate moons, all about what Sampo can do for its user…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_bench_hooks.py, plugin/tests/test_design_gates.py, plugin/tests/test_design_lint.py, plugin/tests/test_design_sprint.py, plugin/tests/test_d…
## Files touched
- plugin/tests/genesis_page.js
- plugin/tests/test_moons_page.py
- site/genesis/genesis.js
- site/genesis/index.html
- site/genesis/genesis.css
