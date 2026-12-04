---
id: T-4642
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-14T12:03:30Z
updated: 2026-11-15T02:12:27Z
verified: strong
unproven: [meaning]
---
# MacOS portability leftovers from T-4633: hooks._heal_note, live._ticks and…
## Raw request
> macOS portability leftovers from T-4633: hooks._heal_note, live._ticks and core._self_ticks read /proc with no fallback, and three library cards (testing/concurrency-tests.md, cc-monitors.md, cc-lsp-plugins.md) suggest the timeout command macOS lacks; test_land_ship.Times, test_code.Review deadline and a socket.getfqdn abort in test_models.LocalContext are unverified until the next macOS CI run (probes in T-4633's report)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
## Resume here
## Docs impact
## Verification evidence
- `python3 plugin/tests/run.py test_macos_portable` → exit 0 · Ran 16 tests in 6.0s (5 jobs, 8 at a time; slowest: SetsidFreeChild 2s, NoTimeoutCommand 0s, StartTimeWithoutProc 0s; cpu 4.4 s); 8 more green in the cache / OK [ran] [tree 1b312a1b2d22] [world c30dcdb9a4] (2026-11-15T02:07:48Z)
- (audit edge) `folded into T-4672's lane and merged with it in train n (hooks._heal_note, live._ticks, core._self_ticks fallbacks and the three library cards)` → each reader returns its documented unknown value when /proc is absent [tree 1b312a1b2d22] (2026-11-15T02:07:48Z)
- (audit self) `folded into T-4672's lane and merged with it in train n (hooks._heal_note, live._ticks, core._self_ticks fallbacks and the three library cards)` → no findings [tree 1b312a1b2d22] (2026-11-15T02:07:48Z)
## Log
- 2026-11-14T12:03:30Z created
- 2026-11-14T19:03:40Z folded into T-4672's lane (same fault, same files): close this one when T-4672 lands
- 2026-11-15T02:12:27Z done
## Follow-ups captured
## Regression test
none of its own: its three readers' tests are in test_macos_portable, proved red then green under T-4672 (same lane, same commit)
## Why not caught
none: same cause as T-4672
## Lessons
- none: same lesson as T-4672
