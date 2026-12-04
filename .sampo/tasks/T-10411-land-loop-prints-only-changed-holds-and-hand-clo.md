---
id: T-10411
type: FIX
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-03T15:37:36Z
updated: 2026-12-03T15:37:59Z
asked: derived
---
# Land loop prints only changed holds and hand-closes: an announce ledger plus one still-held summary line
## Raw request
> Land loop prints only changed holds and hand-closes: an announce ledger plus one still-held summary line
## Interpretation
Reading 1 (chosen): the land loop in plugin/lib/sampo/train.py repeats the same hold and hand-close announcements every pass (86.7% of 20,676 announcements repeat; hand-close lines print in three forms, 63% of the 12.4 MB land.log). Print each only when its (reason family, tip, brief mtime) changed, add one 'still held: N, oldest Xh, by reason' line, keep one hand-close form, and move the full backlog behind sampo lane land --list. Reading 2 (ruled out): rotate or truncate land.log only, because that hides the size but leaves the median pass near 6.6k tokens and the hand-close hook still loading its skill on every repeat.
## Assumptions (confidence)
## Acceptance criteria
- [ ] two identical land passes print the same hold or hand-close line only once, and a median pass prints under 2 KB — verify with `python3 plugin/tests/run.py test_train -k AnnounceOnlyChanges`
## Non-goals
## Approach (options → choice → why)
Option 1: an announce ledger per task keyed by hash of (reason family, tip, brief mtime), checked before each print in close_landed, the hold prints and _hand_close_lines; likely outcome: repeats vanish, small code, one persisted dict. Option 2: use-what-exists: the land already has named_dead (once per tip) and held/held_why sets; extend that pattern into a shared ledger rather than a new store; likely outcome: consistent with T-9431 and cheap. Option 3: do-less: only drop two of the three hand-close forms; fails if the hold lines still repeat each pass, which are most of the volume. Option 4: log-level filter at write time in the log writer; fails if the hook and the lead read stderr directly, so tokens are not saved. Choice 2 (70%): extend the existing once-per-tip pattern into one ledger with a summary line, since it fixes both log size and token cost where the lines are printed.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] test-first in test_train: AnnounceOnlyChanges, two identical land passes print each hold and hand-close line once; a changed tip or reason prints again  <- CURRENT
2. [ ] add an announce ledger keyed by (task, reason family, tip, brief mtime) in train.py; route the held, left-for-a-hand-close and grouped hand-close forms through it and keep one form
3. [ ] print one still-held summary line per pass and add sampo lane land --list for the full backlog; verify the hand-close hook in hooks.py still fires on a changed line
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_train -k AnnounceOnlyChanges` → ✗ exit 1 · run.py: no test matches test_train with -k AnnounceOnlyChanges [ran] [world c30dcdb9a4] (2026-12-03T15:37:59Z)
## Log
- 2026-12-03T15:37:36Z created
## Follow-ups captured
