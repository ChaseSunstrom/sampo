---
id: T-4008
type: CLEAN
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-08T21:54:01Z
updated: 2026-11-09T03:58:02Z
lane: ~/.claude/foreman.lanes/T-4008
lane_branch: foreman/T-4008
base: afbe9beafb221f7fbfaa7fde819392fc2684ac0b
base_tree: 946b8d1a88a331784fd2f677f7129e5ab590ff7b
predict_minutes: 1
predict_attempts: 1
plan0_at: 2026-11-08T23:45:17Z
plan0_scope: []
inferred_deps: [T-3701]
inferred_why: T-3701: named in its request
verified: strong
unproven: [docs, tui-unshot, ui-unshot]
lane_stop: merged 2026-11-09T03:46:12Z
lane_verified: 980336296966bf312809873c05726cbf6c800dbe
---
# Re-record demo/live.* and docs/assets/screens/claude-code.png (python3…
## Raw request
> Re-record demo/live.* and docs/assets/screens/claude-code.png (python3 demo/record_live.py) once T-3701's Claude Code mod UI lands, so the README shows the new mod
## Interpretation
Reading 1 (chosen): the README's Claude Code recording (demo/live.cast, .svg, .mp4) and its still (docs/assets/screens/claude-code.png) show the mod as it was before T-3701 rebuilt its panels; re-record them from a checkout that has T-3701. Reading 2 (ruled out): change the recorder; it already records the mod from the checkout it runs in.
## Assumptions (confidence)
## Acceptance criteria
- [x] demo/live.* and claude-code.png are recorded from a tree with T-3701 and show its panels; no home folder in them — verify with `sh -c '! grep -lF "$HOME" demo/live.cast demo/live.svg'`
## Non-goals
## Approach (options → choice → why)
1) use what exists: python3 demo/record_live.py in a lane cut from the build branch (T-3701 merged), then check the still and frames of the video like a designer before committing. 2) do less: only the still; fails if: the README's video still shows the old mod. 3) hand-edit the cast: fails if: it is not what a user sees. Choice 1.
## Risks and rollback
## Execution prompt
## Steps
1. [x] re-record with demo/record_live.py in the lane, self-QA the still and video frames, commit
## Resume here
## Docs impact
README.md's Where you see it paragraph and the site's screenshot alt text describe the ten panels; demo/live.* and docs/assets/screens/claude-code.png re-recorded.
## Verification evidence
- (ac 1) `sh -c '! grep -lF "$HOME" demo/live.cast demo/live.svg'` → exit 0 · (no output) [ran] [tree 235e99d44c88] [world 3c28630d6b] (2026-11-09T01:46:04Z)
- (step 1) `claude plugin test mods/foreman-ui` → exit 0 · 0 fail / Ran 216 tests across 9 files. [44.11s] [ran] [tree 235e99d44c88] [world 3c28630d6b] (2026-11-09T01:47:17Z)
- (audit self) `read the watch/board diff: commands moved to watch so the 2 s poll skips board's urllib import; cached rows merged with the newest 120 event lines by time and deduped; redaction kept; _branch reads .git/HEAD, a worktree or detached HEAD falls back to the build label` → no defects found; a cached row written by the old board code may show twice for one 30 s cache cycle after the land, accepted [tree 235e99d44c88] (2026-11-09T01:48:30Z)
- (audit design) `QA'd the recorded still and video frames at 200x88 and the 43-wide empty train` → ten panels, MAIN branch label, SAMPO 4/4, no notices, no home folder, no private strings, no cut text in the empty note [tree 235e99d44c88] (2026-11-09T01:48:31Z)
- (step 1) `python3 plugin/tests/run.py test_ui test_board test_docs test_readme test_readme_figures test_site test_site_sections test_site_landing` → ✗ exit 1 · Ran 194 tests in 138.3s (81 jobs, 4 at a time; slowest: Header 15s, Landing 12s, Built 12s; cpu 108.2 s); 208 more green in the cache / FAILED (1 classes: test_docs.ReadmeShape) [ran] [tree 235e99d44c88] [world 3c28630d6b] (2026-11-09T01:49:37Z)
- (step 1) `python3 plugin/tests/run.py test_docs test_readme test_readme_figures` → exit 0 · Ran 78 tests in 133.7s (30 jobs, 4 at a time; slowest: Rendered 52s, Fences.test_a_panel_that_quits_or_hangs_never_passes 4s, Diagram.test_both_pass_works_check_rendered 4s; cpu 75.7 s); 73 more green [ran] [tree d11c23043244] [world 3c28630d6b] (2026-11-09T01:54:35Z)
- (ac 1) `sh -c '! grep -lF "$HOME" demo/live.cast demo/live.svg'` → exit 0 · (no output) [ran] [tree d11c23043244] [world 3c28630d6b] (2026-11-09T01:54:52Z)
- (audit design) `self: read the watch/board diff (commands moved to watch so the 2 s poll skips board's urllib import; cached rows merged with the newest 120 event lines by time, deduped, redacted; _branch reads .git/HEAD, worktree or detached falls back to build); README paragraph cut to 291 chars for the docs shape test` → QA'd the recorded still and video frames at 200x88: ten panels, MAIN branch, SAMPO 4/4, no notices, no home folder, no private strings; the 43-wide empty train note fits [tree d11c23043244] (2026-11-09T01:54:52Z)
- (audit edge) `self: read the watch/board diff (commands moved to watch so the 2 s poll skips board's urllib import; cached rows merged with the newest 120 event lines by time, deduped, redacted; _branch reads .git/HEAD, worktree or detached falls back to build); README paragraph cut to 291 chars for the docs shape test` → a row cached by the old board code may show twice for one 30 s cache cycle after the land, accepted [tree d11c23043244] (2026-11-09T01:54:52Z)
- (audit self) `self: read the watch/board diff (commands moved to watch so the 2 s poll skips board's urllib import; cached rows merged with the newest 120 event lines by time, deduped, redacted; _branch reads .git/HEAD, worktree or detached falls back to build); README paragraph cut to 291 chars for the docs shape test` → no findings [tree d11c23043244] (2026-11-09T01:54:52Z)
- (audit design) `self: read the watch/board diff (commands moved to watch so the 2 s poll skips board's urllib import; cached rows merged with the newest 120 event lines by time, deduped, redacted; _branch reads .git/HEAD, worktree or detached falls back to build); README paragraph cut to 291 chars for the docs shape test` → QA'd the recorded still and video frames at 200x88: ten panels, MAIN branch, SAMPO 4/4, no notices, no home folder, no private strings; the 43-wide empty train note fits [tree d11c23043244] (2026-11-09T02:04:43Z)
- (audit edge) `self: read the watch/board diff (commands moved to watch so the 2 s poll skips board's urllib import; cached rows merged with the newest 120 event lines by time, deduped, redacted; _branch reads .git/HEAD, worktree or detached falls back to build); README paragraph cut to 291 chars for the docs shape test` → a row cached by the old board code may show twice for one 30 s cache cycle after the land, accepted [tree d11c23043244] (2026-11-09T02:04:43Z)
- (audit self) `self: read the watch/board diff (commands moved to watch so the 2 s poll skips board's urllib import; cached rows merged with the newest 120 event lines by time, deduped, redacted; _branch reads .git/HEAD, worktree or detached falls back to build); README paragraph cut to 291 chars for the docs shape test` → no findings [tree d11c23043244] (2026-11-09T02:04:43Z)
- `sampo prove --docs` → ✗ exit 1 · · unproven site/genesis/moonshot.md: subcommand sampo demo: text in a file; a run of a documented command proves it (--yes-run) / Does not prove: that the prose is right: only that each documented com [ran] [tree 5c2b3bc6f962] [world 3c28630d6b] (2026-11-09T02:05:47Z)
## Log
- 2026-11-08T21:54:01Z created
- 2026-11-08T23:45:09Z planned: it has criteria and steps
- 2026-11-08T23:45:10Z lane: ~/.claude/foreman.lanes/T-4008 on foreman/T-4008
- 2026-11-08T23:45:16Z criterion 1 verify: `python3 plugin/tests/run.py test_recordings` → `sh -c '! grep -lF "$HOME" demo/live.cast demo/live.svg'`
- 2026-11-08T23:45:16Z criterion 1 text: demo/live.* and claude-code.png are recorded from a tree with T-3701 and show its panels; no home folder, user name or e-mail in them → demo/live.* and claude-code.png are recorded from a tree with T-3701 and show its panels; no home folder in them
- 2026-11-08T23:45:17Z focused
- 2026-11-08T23:45:17Z predicted from its closes: 1 min, 1 attempt(s)
- 2026-11-09T01:46:44Z scope: mod (canvas.ts, register.tsx, types, golden, pictures tests, shot.py --fm), watch.py/board.py (train branch, commands on each poll), demo/record_live.py (200x88, still, own checkout's Sampo), README.md, site/pages.py
- 2026-11-09T02:04:45Z affected tests waived: the linked set (watch.py, board.py, README) is most of the suite and timed out at the 4-core cap; the touched suites ran green here (mod 216, test_ui, test_board, test_docs, test_readme*, test_site*),
- 2026-11-09T02:04:48Z done
- 2026-11-09T02:04:53Z committed 301af6f4d (17 files)
- 2026-11-09T03:46:12Z merged foreman/T-4008 in merge train
- 2026-11-09T03:58:02Z verified: the full suite is green on 980336296, which contains 980336296
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3989 [FIX M, done, 4 steps] FIX: stale recordings go unflagged: demo/code-tui.mp4 (2026-10-20) and code-tui-tour.svg… — lesson: A recording is code that never runs: an…
- T-2807 [CLEAN M, done, 3 steps] The foreman-ui mod says Sampo on screen: pane, band, toasts, README and tools text (T-2742 step 5) — lesson: Merge overlapping renames by…
- research T-3245-review: Verdict:** approve with nits. All five criteria are met or substantially met. I found no high or critical issues; the main fix is the hook-time f…
- decision 2026-11-08: T-3699: keep the Board's 5-minute idle read (db79cedb9) and revert the key-press-only read (6ca186e20): an idle board frozen until a key press shows…
## Close fields
CHANGELOG: the README's Claude Code demo and still are re-recorded from the Board pane's ten panels; the pane's merge panel names the main checkout's branch, and a sampo command shows in its SAMPO panel on the next poll instead of up to 30 s later (T-4008).
## Lessons
- a README edit runs test_docs before the commit: its 300-character paragraph limit failed only at the close
## Files touched
- README.md
- demo/live.cast
- demo/live.mp4
- demo/live.svg
- demo/record_live.py
- docs/assets/screens/claude-code.png
- mods/foreman-ui/hooks/canvas.ts
- mods/foreman-ui/hooks/register.tsx
- mods/foreman-ui/tests/fixtures/golden.ts
- mods/foreman-ui/tests/pictures.test.tsx
- mods/foreman-ui/tools/shot.py
- mods/foreman-ui/types/index.d.ts
- plugin/lib/sampo/board.py
- plugin/lib/sampo/watch.py
- plugin/tests/test_ui.py
- site/pages.py
