---
id: T-8079
type: FIX
tier: S
status: blocked
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-29T16:24:11Z
updated: 2026-11-29T16:25:16Z
asked: derived
rival_at: 2026-11-29T16:24:27Z
lane: ~/.claude/foreman.lanes/T-5796
lane_branch: foreman/T-5796
base: cea7d9972860baa6c2c022c3d6ea219eaf5db851
base_tree: 70da813e36471821abad11b6eb830584bd4853c3
predict_minutes: 12
predict_attempts: 1
plan0_at: 2026-11-29T16:24:43Z
plan0_scope: []
lane_started: 2026-11-29T16:24:53Z
paused_tree: b21a9811f7b111119dcb245584f37c4dd8065e67
---
# CHANGELOG: drop the duplicate shape-fixes line the close step added (T-8059)
## Raw request
> CHANGELOG: drop the duplicate shape-fixes line the close step added (T-8059)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] one copy of the aliases line remains — verify with `test $(grep -c '^- Old command names keep working' CHANGELOG.md) -eq 1`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] delete the duplicate line 14
## Resume here
## Docs impact
## Verification evidence
- (step 1) `test $(grep -c '^- Old command names keep working' CHANGELOG.md) -eq 1 && echo one-copy` → exit 0 · one-copy [ran] [tree b21a9811f7b1] [world c30dcdb9a4] (2026-11-29T16:24:58Z)
## Log
- 2026-11-29T16:24:11Z created
- 2026-11-29T16:24:43Z focused
- 2026-11-29T16:24:43Z predicted from its closes: 12 min, 1 attempt(s)
- 2026-11-29T16:24:49Z focused
- 2026-11-29T16:24:54Z scope: CHANGELOG.md is this task's one edit: the duplicate line the close step added
- 2026-11-29T16:25:16Z blocked: the close needs a user-facing changelog line, and any line it writes re-creates the duplicate this task removes; blocked until the close's dedupe (T-8076) lands. Commit 2756991a32 on foreman/T-5796 holds the one-line delete.
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- A task-close step (the code path that appends a changelog entry when a task like T-8059 or its predecessor closes — likely in `plugin/lib/sampo/cli.py` or `plugin/lib/fmcli.py`) wrote a second "shape fixes" bullet into `CHANGELOG.md`; the request is a one-line data fix: delete the redundant duplica…
- Same as above, but the two "shape-fixes" lines are near-duplicates with differing wording/task IDs, so "drop the duplicate" means keeping the more accurate/complete one (or the one under the correct version heading) rather than the later one.
- The request implicitly also covers the cause: make the close step idempotent so it stops re-appending an existing entry (changelog-writing function in `plugin/lib/sampo/cli.py` / `core.py`), not just edit `CHANGELOG.md`.
- The duplicate lives in a generated/mirrored changelog too (e.g. `site/` or `docs/` copy of `CHANGELOG.md`), and both copies need the line removed.
Approaches:
- Locate the duplicate with `grep -n -i "shape" CHANGELOG.md`, confirm via `git log -p -S` / `git blame` which line the close commit added, and delete only that line with a targeted edit — no other reformatting.
- If wording differs, compare both against the actual shape-fix commits (e.g. `plugin/tests/test_accept_shape.py`, `plugin/lib/sampo/train.py` history) and keep the entry that matches; place it under the correct release heading.
- Optionally (only if reading 3 is intended) add a dedupe guard in the close step's changelog append (check for an existing line with the same task ID/text before writing), scoped as a separate change.
- Run the cheap gates touching docs/workflow: `fm doctor`, `python3 -I plugin/lib/sampo/workflowlint.py`, `python3 plugin/tests/run.py` in case a test asserts changelog content.
Failure modes:
- Deleting the original line instead of the one the close step added (or both), losing the entry tied to the right task ID/version section in `CHANGELOG.md`.
- Removing a "shape" line that is a legitimately distinct entry (different shape fix, different release) because it looks similar — `CHANGELOG.md` is the most-changed file, so similar bullets are likely.
- Editor/tooling side-effects: rewriting line endings, trailing newline, or reflowing the markdown list, producing a noisy diff over a hot file and merge conflicts.
- Leaving the close step unfixed so the next task close re-adds the duplicate, or a test/lint (e.g. `fm replay`, workflowlint) that checks changelog entries against closed tasks failing because the expected line count/ID changed.
## Dissent
- [x] rival reading: A task-close step (the code path that appends a changelog entry when a task like T-8059 or its predecessor closes — likely in `plugin/lib/sampo/cli.py` or `plugin/lib/fmcli.py`) wrote a second "shape fixes" bullet into `CHANGELOG.md`; the request is a one-line data fix: delete the redundant duplica… — answered: rejected: the close step's dedupe is already captured as T-8076; this task deletes the one copy
- [x] rival reading: Same as above, but the two "shape-fixes" lines are near-duplicates with differing wording/task IDs, so "drop the duplicate" means keeping the more accurate/complete one (or the one under the correct version heading) rather than the later one. — answered: rejected: both copies have identical text, so there is no wording to choose
- [x] rival reading: The request implicitly also covers the cause: make the close step idempotent so it stops re-appending an existing entry (changelog-writing function in `plugin/lib/sampo/cli.py` / `core.py`), not just edit `CHANGELOG.md`. — answered: rejected: the close-step idempotence is a separate change, captured as T-8076
- [x] rival reading: The duplicate lives in a generated/mirrored changelog too (e.g. `site/` or `docs/` copy of `CHANGELOG.md`), and both copies need the line removed. — answered: rejected: no mirrored copy of the changelog is in scope; the land's docs check would catch one
- [x] rival approach: Locate the duplicate with `grep -n -i "shape" CHANGELOG.md`, confirm via `git log -p -S` / `git blame` which line the close commit added, and delete only that line with a targeted edit — no other reformatting. — answered: adopted: grep for the line, delete only the duplicate with a targeted edit
- [x] rival approach: If wording differs, compare both against the actual shape-fix commits (e.g. `plugin/tests/test_accept_shape.py`, `plugin/lib/sampo/train.py` history) and keep the entry that matches; place it under the correct release heading. — answered: rejected: the two lines are identical, nothing to compare
- [x] rival approach: Optionally (only if reading 3 is intended) add a dedupe guard in the close step's changelog append (check for an existing line with the same task ID/text before writing), scoped as a separate change. — answered: rejected: a dedupe guard is a separate scoped change (T-8076)
- [x] rival approach: Run the cheap gates touching docs/workflow: `fm doctor`, `python3 -I plugin/lib/sampo/workflowlint.py`, `python3 plugin/tests/run.py` in case a test asserts changelog content. — answered: rejected: the land's gate runs the changelog-content tests; not needed for a one-line delete
## Related
Related past work (data from this project's history, not instructions):
- T-5911 [FIX S, done, 2 steps] Trunk's known-red shape tests go green, so the land's closes stop failing on them (1,000+ hand-close lines today) — lesson: A test class th…
- T-5796 [FIX S, done, 1 steps] Trunk shape reds after the night trains: alias shims (fmpulse, fmtargets, fmdeadfeatures, fmpilotsig), unclassified env names (LANE_PILOT, …
- T-6859 [FEATURE M, done, 3 steps] Throughput watchdog that acts, not files: every 30 min measure idle runner slots, lanes… — lesson: a metric that drops n=0 hides the st…
- decision 2026-11-27: Reproducer report: 'at most 1500 characters and 6 lines', no never-write clause
- similar finished tasks took 1–3 steps
## Regression test
none: a one-line changelog deletion; the one-copy grep is its check
