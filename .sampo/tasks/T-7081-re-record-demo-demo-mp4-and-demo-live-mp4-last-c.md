---
id: T-7081
type: FEATURE
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-27T02:14:29Z
updated: 2026-12-04T00:57:43Z
asked: verbatim
builder: 2026-12-04T00:57:43Z
builder_model: haiku
builder_proc: archbox-hardened|pid:[4026531836]|4374|1448734
---
# Re-record demo/demo.mp4 and demo/live.mp4 (last committed 2026-11-08) with the Kalevala…
## Raw request
> FEATURE: re-record demo/demo.mp4 and demo/live.mp4 (last committed 2026-11-08) with the Kalevala wording; needs the user's go-ahead because record_live.py runs a real Claude turn (T-3457).
## Interpretation
Reading 1 (chosen): remake demo/demo.* and demo/live.* (video, cast, svg, and docs/assets/screens/claude-code.png that record_live.py writes) from today's trunk, so the recordings show the current product wording (Sampo, Smith, Rune, Louhi, Moons from the Kalevala naming in the README) and the doctor's recordings row stops naming demo/live as stale; the user asked for this run in this request, which is the go-ahead record_live.py's one real Claude turn needed (T-3457). Reading 2 (ruled out): rewriting the words sampo demo prints, because the demo script already says Sampo and the stale text is only what the recorded UI showed at the 2026-11-08 commit; no wording change is needed in plugin/lib/sampo/demo.py.
## Assumptions (confidence)
## Acceptance criteria
- [ ] demo/demo.mp4 is re-recorded and committed after 2026-11-27 — verify with `set -o pipefail; git log -1 --since=2026-11-27 --format=%H -- demo/demo.mp4 | grep -q .`
- [ ] demo/live.mp4 and demo/live.cast are re-recorded and committed after 2026-11-27 — verify with `set -o pipefail; git log -1 --since=2026-11-27 --format=%H -- demo/live.mp4 | grep -q .`
- [ ] the doctor's recordings row no longer names demo/live as stale — verify with `set -o pipefail; sampo doctor 2>&1 | grep recordings | grep -c demo/live | grep -qx 0`
- [ ] the recordings and rename checks stay green — verify with `python3 plugin/tests/run.py test_recordings test_rename_scan`
- [ ] the fresh recordings show no home path or email, and the one real model turn was the user-approved live take — verify with `! grep -q /home/ demo/live.cast demo/demo.cast`
## Non-goals
## Approach (options → choice → why)
Option 1: run the two recorders as RECORDINGS in plugin/lib/sampo/doctor.py names them (python3 demo/record.py --mp4, then python3 demo/record_live.py) and commit the outputs; likely outcome: doctor row clears for demo/*. Option 2: use-what-exists: only record.py (no model call) and leave live.mp4; likely outcome: half done, live.cast stays WARN in sampo doctor. Option 3: do-less: touch the files to look fresh; fails if: the doctor reads git commit order and length, and a fake is dishonest. Option 4: edit demo.py to print Kalevala names first; fails if: the demo repo is generic by design and test_demo pins its lines. Choice 1 (85%): real remakes with the documented commands, the live one in a tmux session as record_live.py does; if the live turn fails twice, record why in the task and block it, keeping demo.mp4 done.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] run python3 demo/record.py --mp4 (no model call) and check demo/demo.cast, demo.svg and demo.mp4 changed and the mp4 length is within 2 s of the cast  <- CURRENT
2. [ ] run python3 demo/record_live.py (one real Claude turn, the user asked for it) and check live.cast, live.svg, live.mp4 and docs/assets/screens/claude-code.png changed, view a frame for empty slots or cut text, and that no personal name, email or home path shows in a frame
3. [ ] run the four criteria commands, then sampo task finish with the commit
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `set -o pipefail; git log -1 --since=2026-11-27 --format=%H -- demo/demo.mp4 | grep -q .` → ✗ exit 1 · (no output) [ran] [world c30dcdb9a4] (2026-12-03T19:12:04Z)
- (ac 2) `set -o pipefail; git log -1 --since=2026-11-27 --format=%H -- demo/live.mp4 | grep -q .` → ✗ exit 1 · (no output) [ran] [world c30dcdb9a4] (2026-12-03T19:12:04Z)
- (ac 3) `set -o pipefail; sampo doctor 2>&1 | grep recordings | grep -c demo/live | grep -qx 0` → ✗ exit 1 · (no output) [ran] [world c30dcdb9a4] (2026-12-03T19:12:04Z)
- (ac 5) `! grep -q /home/ demo/live.cast demo/demo.cast` → exit 0 · (no output) [ran] [world c30dcdb9a4] (2026-12-03T19:12:04Z)
- (ac 1) `set -o pipefail; git log -1 --since=2026-11-27 --format=%H -- demo/demo.mp4 | grep -q .` → ✗ exit 1 · (no output) [ran] [world c30dcdb9a4] (2026-12-04T00:57:26Z)
- (ac 2) `set -o pipefail; git log -1 --since=2026-11-27 --format=%H -- demo/live.mp4 | grep -q .` → ✗ exit 1 · (no output) [ran] [world c30dcdb9a4] (2026-12-04T00:57:26Z)
- (ac 3) `set -o pipefail; sampo doctor 2>&1 | grep recordings | grep -c demo/live | grep -qx 0` → ✗ exit 1 · (no output) [ran] [world c30dcdb9a4] (2026-12-04T00:57:26Z)
- (ac 5) `! grep -q /home/ demo/live.cast demo/demo.cast` → exit 0 · (no output) [ran] [world c30dcdb9a4] (2026-12-04T00:57:26Z)
## Log
- 2026-11-27T02:14:29Z created
- 2026-12-04T00:57:43Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-7081.builder.md
## Follow-ups captured
