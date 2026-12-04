---
id: T-3908
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-08T12:33:14Z
updated: 2026-11-08T22:35:15Z
base: ef69471faef8b3bf178ccd18af41cc54631eceb5
base_tree: b94d5940999818f47e5c17b28a8734a5a49c46ae
predict_minutes: 18
predict_attempts: 1
plan0_at: 2026-11-08T12:33:29Z
plan0_scope: []
verified: strong
lane_stop: merged 2026-11-08T22:21:38Z
lane_verified: fc2569741b6e31acb29c818a3b7deac62f63677f
---
# The Ward reads a UI component named Tokens.svelte as a credentials file
## Raw request
> The Ward reads a UI component named Tokens.svelte as a credentials file
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] a UI source file (svelte, vue, jsx, tsx, astro, css, scss, html) whose name says token is code, not a credentials store, while tokens.json and .token files outside design or web folders stay credentials — verify with `python3 plugin/tests/run.py -k test_ui_component_named_tokens_is_not_a_credential`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] failing test
2. [x] UI source extensions out of the token rule in fmguard._is_credential
## Resume here
## Docs impact
CHANGELOG.md
## Verification evidence
- `python3 plugin/tests/run.py -k test_ui_component_named_tokens_is_not_a_credential` → ✗ exit 1 · Ran 1 tests in 2.3s (1 jobs, 16 at a time; slowest: ScratchNames 0s; cpu 2.1 s) / FAILED (1 classes: test_guard.ScratchNames) (start tree + this task's tests) [ran] [tree bfd61ae91512] [world 3c28630d6b] (2026-11-08T12:33:52Z)
- `python3 plugin/tests/run.py -k test_ui_component_named_tokens_is_not_a_credential` → exit 0 · Ran 1 tests in 0.6s (1 jobs, 16 at a time; slowest: ScratchNames 0s; cpu 0.5 s) / OK [ran] [tree bfd61ae91512] [world 3c28630d6b] (2026-11-08T12:33:52Z)
- (step 1) `python3 plugin/tests/run.py -k test_ui_component_named_tokens_is_not_a_credential` → exit 0 · Ran 1 tests in 0.6s (1 jobs, 16 at a time; slowest: ScratchNames 0s; cpu 0.5 s) / OK [ran] [tree bfd61ae91512] [world 3c28630d6b] (2026-11-08T12:33:53Z)
- (step 2) `python3 plugin/tests/run.py test_guard` → exit 0 · Ran 382 tests in 16.9s (100 jobs, 16 at a time; slowest: Mutation 13s, GuardAgainstBash 7s, Latency 6s; cpu 70.6 s); 21 more green in the cache / OK [ran] [tree bfd61ae91512] [world 3c28630d6b] (2026-11-08T12:34:10Z)
- (ac 1) `python3 plugin/tests/run.py -k test_ui_component_named_tokens_is_not_a_credential` → exit 0 · reused: the same command passed on this tree and world at 2026-11-08T12:33:53Z [ran] [tree bfd61ae91512] [world 3c28630d6b] (2026-11-08T12:34:18Z)
- (audit adversary) `test first (8 UI file names refused before, allowed after; tokens.json and a bare token file still refused); test_guard green` → the secrets/credentials name rule runs before this one, so credentials.svelte or secrets.css are still refused; only the token-word rule skips UI source extensions, which hold markup and styles, not stored tokens [tree bfd61ae91512] (2026-11-08T12:34:18Z)
- (audit self) `test first (8 UI file names refused before, allowed after; tokens.json and a bare token file still refused); test_guard green` → no findings [tree bfd61ae91512] (2026-11-08T12:34:18Z)
## Log
- 2026-11-08T12:33:14Z created
- 2026-11-08T12:33:18Z lane: ~/.claude/foreman.lanes/T-3908 on foreman/T-3908
- 2026-11-08T12:33:29Z focused
- 2026-11-08T12:33:29Z predicted from its closes: 18 min, 1 attempt(s)
- 2026-11-08T12:37:49Z done
- 2026-11-08T20:14:40Z merged foreman/T-3908 in merge train
- 2026-11-08T22:21:38Z merged foreman/T-3908 in merge train
- 2026-11-08T22:21:47Z lane removed: ~/.claude/foreman.lanes/T-3908
- 2026-11-08T22:35:15Z verified: the full suite is green on fc2569741, which contains fc2569741
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3810 [FIX S, done, 1 steps] Ward: plugin/web/live/board-tokens.json (the Board's design tokens: colours, sizes) is… — lesson: A name rule needs the context that tells …
- T-3222 [FEATURE L, done, 5 steps] Network and filesystem sandboxing as a Sampo feature: one sampo sandbox verb that turns… — lesson: running the whole suite inside the n…
- T-3188 [SECURITY S, done, 2 steps] Ward treats every file under ~/.config/sampo as a credential (secrets.env, selfgate.key and any later key), not only by file name, wit…
- decision 2026-11-05: Recommendation: keep the notes as the cold read for these files; the fm*.py aliases point at plugin/lib/sampo, so a session reading them should open…
## Files touched
- CHANGELOG.md
- plugin/lib/fmguard.py
