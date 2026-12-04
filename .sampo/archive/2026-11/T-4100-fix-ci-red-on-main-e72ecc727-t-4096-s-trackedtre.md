---
id: T-4100
type: FIX
tier: S
status: done
priority: normal
scope: [plugin/tests/test_private_terms.py, plugin/tests/helpers.py, CHANGELOG.md]
depends_on: []
source: user
created: 2026-11-09T23:23:56Z
updated: 2026-11-09T23:38:47Z
base: 697cad987a87e7836f754ef9dbe42ae8966853b6
base_tree: 40c996acad9d50489cbe90fc399fdf103db27d72
predict_minutes: 14
predict_attempts: 1
plan0_at: 2026-11-09T23:24:02Z
plan0_scope: [plugin/tests/test_private_terms.py, plugin/tests/helpers.py, CHANGELOG.md]
verified: strong
unproven: [red]
lane_stop: merged 2026-11-09T23:35:51Z
lane_verified: 5511e7864cc92f56afca2dc43ece4c0232cfeff7
---
# FIX: CI red on main (e72ecc727): T-4096's TrackedTree test scans with the made-up CI term, which the tests themselves use; it must skip when no real private term is configured
## Raw request
> FIX: CI red on main (e72ecc727): T-4096's TrackedTree test scans with the made-up CI term, which the tests themselves use; it must skip when no real private term is configured
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] TrackedTree skips with only the made-up term and still scans with real ones — verify with `FOREMAN_STATE=$(mktemp -d) python3 plugin/tests/run.py test_private_terms -k tracked && python3 plugin/tests/run.py test_private_terms`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] red: the made-up term alone is skipped, not scanned
2. [x] fix: skip without a real term
## Resume here
## Docs impact
none: tests only
## Verification evidence
- (step 1) `FOREMAN_STATE=$(mktemp -d) python3 plugin/tests/run.py test_private_terms -k tracked` → red as expected (exit 1) · Ran 1 tests in 0.5s (1 jobs, 16 at a time; slowest: TrackedTree 0s; cpu 0.5 s) / FAILED (1 classes: test_private_terms.TrackedTree) [ran] [tree 40c996acad9d] [world 3c28630d6b] (2026-11-09T23:24:18Z)
- (step 2) `python3 plugin/tests/run.py test_private_terms` → exit 0 · Ran 1 tests in 2.1s (1 jobs, 16 at a time; slowest: TrackedTree 0s; cpu 2.1 s); 2 more green in the cache / OK [ran] [tree 1665621d0456] [world 3c28630d6b] (2026-11-09T23:24:47Z)
- (ac 1) `FOREMAN_STATE=$(mktemp -d) python3 plugin/tests/run.py test_private_terms -k tracked && python3 plugin/tests/run.py test_private_terms` → exit 0 · Ran 0 tests in 1.2s (0 jobs, 16 at a time; slowest: ; cpu 1.0 s); 3 more green in the cache / OK [ran] [tree 1665621d0456] [world 3c28630d6b] (2026-11-09T23:24:49Z)
- `FOREMAN_STATE=$(mktemp -d) python3 plugin/tests/run.py test_private_terms -k tracked` → exit 0 · Ran 1 tests in 2.0s (1 jobs, 16 at a time; slowest: TrackedTree 0s; cpu 1.9 s) / OK (start tree + this task's tests) [ran] [tree 1665621d0456] [world 3c28630d6b] (2026-11-09T23:24:52Z)
- `FOREMAN_STATE=$(mktemp -d) python3 plugin/tests/run.py test_private_terms -k tracked` → exit 0 · Ran 1 tests in 0.5s (1 jobs, 16 at a time; slowest: TrackedTree 0s; cpu 0.4 s) / OK [ran] [tree 1665621d0456] [world 3c28630d6b] (2026-11-09T23:24:52Z)
- (ac 1) `FOREMAN_STATE=$(mktemp -d) python3 plugin/tests/run.py test_private_terms -k tracked && python3 plugin/tests/run.py test_private_terms` → exit 0 · reused: the same command passed on this tree and world at 2026-11-09T23:24:49Z [ran] [tree 1665621d0456] [world 3c28630d6b] (2026-11-09T23:24:55Z)
- (audit intent) `self: read the diff: helpers adds PRIVATE_TERMS_REAL (the terms differ from the made-up fallback); TrackedTree skips without real terms and scans as before with them; reproduced CI with FOREMAN_STATE on an empty folder: red before (it listed test_lanes.py and others, which use the made-up host on purpose), skipped after; the local run with real terms is green` → CI goes green for this test without weakening the local scan: the user's real terms are still checked on every gate run here [tree 1665621d0456] (2026-11-09T23:24:55Z)
- (audit edge) `self: read the diff: helpers adds PRIVATE_TERMS_REAL (the terms differ from the made-up fallback); TrackedTree skips without real terms and scans as before with them; reproduced CI with FOREMAN_STATE on an empty folder: red before (it listed test_lanes.py and others, which use the made-up host on purpose), skipped after; the local run with real terms is green` → a machine with real terms that also include the made-up host still scans (the list differs); CI never has real terms, so the scan can't run there, and fm ship's own scan stays the backstop at push [tree 1665621d0456] (2026-11-09T23:24:55Z)
- (audit self) `self: read the diff: helpers adds PRIVATE_TERMS_REAL (the terms differ from the made-up fallback); TrackedTree skips without real terms and scans as before with them; reproduced CI with FOREMAN_STATE on an empty folder: red before (it listed test_lanes.py and others, which use the made-up host on purpose), skipped after; the local run with real terms is green` → no findings [tree 1665621d0456] (2026-11-09T23:24:55Z)
## Log
- 2026-11-09T23:23:56Z created
- 2026-11-09T23:23:59Z set scope=['plugin/tests/test_private_terms.py', 'plugin/tests/helpers.py', 'CHANGELOG.md']
- 2026-11-09T23:23:59Z lane: ~/.claude/foreman.lanes/T-4100 on foreman/T-4100
- 2026-11-09T23:24:02Z focused
- 2026-11-09T23:24:02Z predicted from its closes: 14 min, 1 attempt(s)
- 2026-11-09T23:24:18Z criterion 1 verify: `python3 plugin/tests/run.py test_private_terms` → `FOREMAN_STATE=$(mktemp -d) python3 plugin/tests/run.py test_private_terms -k tracked && python3 plugin/tests/run.py test_private_terms`
- 2026-11-09T23:30:28Z done
- 2026-11-09T23:30:31Z committed 657606519 (1 file)
- 2026-11-09T23:35:51Z merged foreman/T-4100 in merge train
- 2026-11-09T23:35:53Z lane removed: ~/.claude/foreman.lanes/T-4100
- 2026-11-09T23:38:47Z verified: the full suite is green on 5511e7864
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4096 [FIX S, done, 2 steps] FIX: ship refused on a private term (the JARVIS login) in test_misses_why.py, added by T-3931; nothing scans the tracked tree for the user'…
- T-3551 [SECURITY M, done, 3 steps] The genesis tower pushes site/genesis, site/cards and the stats file straight to the… — lesson: Every path that pushes to a public rem…
- T-3529 [SECURITY M, done, 3 steps] Private terms: the user's private domain names never reach the repo: sampo private add TERM (kept in state, outside git), the mirror e…
- decision 2026-11-07: T-3574: mirror file names holding the user's GitHub handle (T-2811, T-2846) are left as they are
- similar finished tasks took 2–3 steps
- likely tests for the scope: mods/foreman-ui/tests/foreman-ui.test.tsx
## Close fields
CHANGELOG: the tracked-tree private-term test skips where only the tests' made-up term is configured, as in CI, which it had turned red on main (T-4100)
TITLE: the private-term tree scan skips in CI (T-4100)
LESSON: a test that reads machine-local config must be run once without it before it merges; the local gate only ever saw the real terms, and the made-up fallback was in the very files it scans
NUMBERS: CI tests red on e72ecc727 on both Linux runners; one test
DOCS: none: tests only
## Measurements
CI tests red on e72ecc727 on both Linux runners; one test
## Why not caught
T-4096's gate ran only where real terms exist; nothing ran the new test without them, and its edge lens assumed the made-up glob matched nothing
## Lessons
- a test that reads machine-local config must be run once without it before it merges; the local gate only ever saw the real terms, and the made-up fallback was in the very files it scans
## Files touched
- plugin/tests/helpers.py
- plugin/tests/test_private_terms.py
