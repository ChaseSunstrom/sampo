---
id: T-3726
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-07T20:51:16Z
updated: 2026-11-07T22:02:24Z
base: 5eca25c4bf631a2a9bdd4331b18654494725cbf3
base_tree: b45037017731404c7f6f9faa136d84ceb5009129
predict_minutes: 4
predict_attempts: 1
plan0_at: 2026-11-07T20:51:18Z
plan0_scope: []
verified: strong
unproven: [docs, ui-unshot]
---
# Restore the 37 files a reboot left empty in the main checkout (Sampo's cli.py, core.py, the live page, tests: everything the last train merged), from HEAD
## Raw request
> Restore the 37 files a reboot left empty in the main checkout (Sampo's cli.py, core.py, the live page, tests: everything the last train merged), from HEAD
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] git status shows no modified file and sampo status runs — verify with `git -C ~/.claude/foreman status --short`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] write each zeroed file back from HEAD
## Resume here
## Docs impact
## Verification evidence
- (step 1) `git -C ~/.claude/foreman status --short` → exit 0 · (no output) [ran] [tree 673f04ab6c3f] [world 2f1906870a] (2026-11-07T20:53:15Z)
- (ac 1) `git -C ~/.claude/foreman status --short` → exit 0 · reused: the same command passed on this tree and world at 2026-11-07T20:53:15Z [ran] [tree 673f04ab6c3f] [world 2f1906870a] (2026-11-07T20:53:31Z)
- (audit edge) `restored all 37 zero-length files byte-for-byte from HEAD (git show HEAD:path > path); git status clean; sampo status runs; repo connectivity check clean, and the 5 empty loose objects from 14:46-47 are unreachable from every ref` → board-tokens.json needed a one-file credentials grant (a name-only false positive; captured) [tree 673f04ab6c3f] (2026-11-07T20:53:31Z)
- (audit adversary) `restored all 37 zero-length files byte-for-byte from HEAD (git show HEAD:path > path); git status clean; sampo status runs; repo connectivity check clean, and the 5 empty loose objects from 14:46-47 are unreachable from every ref` → every restored byte comes from HEAD's own blobs (git show HEAD:path); the diff against HEAD is empty, so nothing new entered the tree; board-tokens.json read before writing: colour hex values only [tree 673f04ab6c3f] (2026-11-07T20:53:31Z)
- (audit self) `restored all 37 zero-length files byte-for-byte from HEAD (git show HEAD:path > path); git status clean; sampo status runs; repo connectivity check clean, and the 5 empty loose objects from 14:46-47 are unreachable from every ref` → no findings [tree 673f04ab6c3f] (2026-11-07T20:53:31Z)
- (audit self) `re-read after the last change: git diff HEAD is empty, every one of the 37 files matches HEAD byte for byte (git status clean), sampo status runs` → no issues [tree 673f04ab6c3f] (2026-11-07T21:44:55Z)
- (audit adversary) `every restored byte came from HEAD's own blobs; the diff against HEAD is empty, so nothing new entered the tree; board-tokens.json read first: colour hex values only` → no issues [tree 673f04ab6c3f] (2026-11-07T21:44:55Z)
- (audit edge) `board-tokens.json needed a one-file credentials grant (name-only false positive); empty loose objects unreachable from every ref` → no issues [tree 673f04ab6c3f] (2026-11-07T21:44:55Z)
- (audit self) `restored all 37 zero-length files byte-for-byte from HEAD; git status clean; sampo status runs; repo connectivity check clean; the 5 empty loose objects are unreachable` → no findings [tree 673f04ab6c3f] (2026-11-07T21:45:04Z)
- (audit self) `restored all 37 zero-length files byte-for-byte from HEAD; git status clean; sampo status runs; repo connectivity check clean; doctor --repair moved the 5 empty loose objects aside (unreachable)` → no findings [tree 673f04ab6c3f] (2026-11-07T21:56:55Z)
## Log
- 2026-11-07T20:51:16Z created
- 2026-11-07T20:51:18Z focused
- 2026-11-07T20:51:18Z predicted from its closes: 4 min, 1 attempt(s)
- 2026-11-07T20:51:59Z guard authorization added: credentials
- 2026-11-07T20:51:59Z credentials grant only to restore plugin/web/live/board-tokens.json (design colour tokens, checked: no secrets), whose name the guard reads as an auth token file
- 2026-11-07T22:02:24Z done
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3696 [PERFORMANCE S, active, 4 steps] Sampo check --affected in a lane diffs from the task's start commit (cli.affected:…
- T-3544 [PERFORMANCE M, done, 3 steps] Merge trains test only what changed: the gate runs the tests affected by the batch's merged changes (plus the rule tests), the full…
- T-2527 [FEATURE M, done, 2 steps] fm ci-watch --last-ship watches the main commit the newest fm ship pushed — lesson: a falsy test on an optional CLI value turns a faile…
- decision 2026-11-04: Recommendation: build Sampo's own model family generic across every Sampo project in this order — the training lake (T-2974), a retrieval baseline d…
- similar past tasks were M: consider --tier M
## Regression test
none: a restore of files from HEAD after a crash; nothing in the code changed (the guard's crash recovery is captured separately with its own tests)
## Lessons
- A crash right after a merge can leave the files it wrote empty on disk while git's commit is intact: compare sizes against HEAD before trusting the checkout, and restore from HEAD.
## Files touched
- MASTER.md
- docs/board.md
- docs/map/files-1.md
- docs/map/files-lib-1.md
- plugin/lib/fmboard.py
- plugin/lib/sampo/board.py
- plugin/lib/sampo/cli.py
- plugin/lib/sampo/core.py
- plugin/lib/sampo/cpu.py
- plugin/lib/sampo/doors.py
- plugin/lib/sampo/live.py
- plugin/lib/sampo/louhi.py
- plugin/lib/sampo/map.py
- plugin/lib/sampo/recall.py
- plugin/lib/sampo/smith.py
- plugin/tests/fixtures/live/snap-1.json
- plugin/tests/fixtures/live/snap-2.json
- plugin/tests/fixtures/live/snap-3.json
- plugin/tests/fixtures/live/snap-4.json
- plugin/tests/fixtures/live/snap-5.json
- plugin/tests/test_affected_symbols.py
- plugin/tests/test_board.py
- plugin/tests/test_exam_smith_findings.py
- plugin/tests/test_gate_friction.py
- plugin/tests/test_genesis.py
- plugin/tests/test_help.py
- plugin/tests/test_judgment.py
- plugin/tests/test_live.py
- plugin/tests/test_live_page.py
- plugin/tests/test_recall.py
