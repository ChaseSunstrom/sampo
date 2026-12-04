---
id: T-3395
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-06T07:11:46Z
updated: 2026-11-09T09:54:46Z
base: fc2569741b6e31acb29c818a3b7deac62f63677f
base_tree: e6664845a42c0b90472837338cce1f557f210536
predict_minutes: 8
predict_attempts: 1
plan0_at: 2026-11-06T07:43:04Z
plan0_scope: []
builder_returned: 2026-11-06T08:00:43Z
lane_stop: merged 2026-11-08T23:06:47Z
lane_verified: 001659765748ecacfa6e18aa07996c83378067cc
verified: strong
---
# fm sync import relabels a task's own recorded audits as '(audit X, imported)', and…
## Raw request
> FIX: fm sync import relabels a task's own recorded audits as '(audit X, imported)', and imported audits don't count at close, so with sync on every T-3279 close attempt lost its intent/edge/adversary audits (2026-11-06, two mirror dirs present); an import must never downgrade local audit rows that match the brief's own
## Interpretation
Reading 1: an import must keep audit rows the local brief already has; only mirror-new rows get ', imported'. Reading 2: never mark any audit imported; ruled out, foreign audits must not count here (existing test).
## Assumptions (confidence)
## Acceptance criteria
- [x] local audit survives export+import and counts at close; foreign audit still imported — verify with `python3 plugin/tests/run.py test_sync -k audit`
## Non-goals
## Approach (options → choice → why)
1) In _from_mirror, leave audit lines identical to a local line unmarked; fails if export changes the row text. 2) Re-merge local audit rows after import_ writes; likely outcome: a window where rows are marked. 3) Skip import when only audit rows differ; fails when a foreign audit arrives with other edits. 4) use what exists: _from_mirror and c.plain_lines already normalise both sides; likely outcome: works with a few lines. Choice 4 (80%): single choke point, smallest diff, keyed by the full row text incl. timestamp and tree.
## Risks and rollback
## Execution prompt
## Steps
1. [x] test then fix _from_mirror
## Resume here
## Docs impact
none: the diff changed only sync.py and its test.
## Verification evidence
- (step 1) `python3 plugin/tests/run.py -k test_sync` → ✗ exit 1 · Ran 34 tests in 25.2s (2 jobs, 16 at a time; slowest: Sync 17s, BoardSurfaces 0s) / FAILED (1 classes: test_sync.Sync) [ran] [tree b512cdd9a1b6] [world 2f1906870a] (2026-11-06T07:44:34Z)
- (step 1) `python3 plugin/tests/run.py -k test_sync` → exit 0 · Ran 34 tests in 9.3s (2 jobs, 16 at a time; slowest: Sync 9s, BoardSurfaces 0s) / OK [ran] [tree bdf5dacd9865] [world 2f1906870a] (2026-11-06T07:45:12Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_doctor test_left_out test_models test_rename_scan test_sync && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → exit 0 · 0 fail / Ran 174 tests across 6 files. [21.67s] [ran] [tree bdf5dacd9865] [world 2f1906870a] (2026-11-06T07:45:57Z)
- (step 1) `python3 plugin/tests/run.py -k test_sync` → exit 0 · Ran 35 tests in 4.3s (35 jobs, 16 at a time; slowest: Sync.test_explicit_off_is_respected_and_checkpoints_ignore_the_mirror 1s, Sync.test_a_failed_move_commit_keeps_uncommitted_mirror_edits 0s, Sync.t [ran] [tree 2fd0f6e1e111] [world 2f1906870a] (2026-11-06T08:00:35Z)
- (audit self) `main-thread review of merge 001659765 (sync.py, test_sync)` → no findings: only a row identical to one this machine's own brief already holds keeps counting, so a pulled mirror gains nothing it didn't have; every other audit row is still relabelled imported; the archived-copy case is tested [tree d35440978ebc] (2026-11-08T23:07:10Z)
- (audit intent) `read the request (sampo sync import relabelled a task's own recorded audits as imported, so this machine's own close lost them) against the merged diff (001659765): _from_mirror takes this machine's exported text and keeps any audit row identical to one of its own (same text, time and tree) as counted; import_ passes the local copy from tasks/ or archive/` → met: test_sync covers an own row kept and a foreign row still relabelled imported [tree 07c5735bbe23] (2026-11-09T09:33:40Z)
- (audit adversary) `tried to make a pulled brief's audit count here: a row with a new time or tree, a row whose text differs by one character or an invisible character (plain_lines runs on both sides first), a row copied from another task's brief` → held: only a row byte-identical to one already in this machine's own brief for the same task stays counted, and that row was recorded here, so the pull adds no audit this machine didn't make; everything else is relabelled imported as before; terminal sequences are still stripped first [tree 07c5735bbe23] (2026-11-09T09:33:40Z)
- (ac 1) `python3 plugin/tests/run.py test_sync -k audit` → exit 0 · Ran 4 tests in 22.2s (1 jobs, 16 at a time; slowest: Sync 1s; cpu 1.4 s) / OK [ran] [tree 58cbf3648344] [world 3c28630d6b] (2026-11-09T09:54:09Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip b6bcbc02d)` → as recorded before the merge, after lane tip b6bcbc02d [tree 58cbf3648344] (2026-11-09T09:54:09Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip b6bcbc02d)` → as recorded before the merge, after lane tip b6bcbc02d [tree 58cbf3648344] (2026-11-09T09:54:09Z)
## Log
- 2026-11-06T07:11:46Z created
- 2026-11-06T07:42:40Z planned: it has criteria and steps
- 2026-11-06T07:43:03Z focused
- 2026-11-06T07:43:04Z predicted from its closes: 8 min, 1 attempt(s)
- 2026-11-06T09:43:38Z criterion 1 verify: `python3 -m unittest plugin/tests/test_sync.py -k Audit` → `python3 plugin/tests/run.py test_sync -k Audit`
- 2026-11-06T09:43:38Z criterion 1 verify moved from a bare 'python3 -m unittest' form (fails from the repo root, where lane merge runs it) to plugin/tests/run.py (T-3411 makes this automatic)
- 2026-11-07T16:58:31Z criterion 1 verify: `python3 plugin/tests/run.py test_sync -k Audit` → `python3 plugin/tests/run.py test_sync -k audit`
- 2026-11-08T23:06:47Z merged worktree-agent-adca3e24caa3672f9 in merge train
- 2026-11-08T23:09:50Z verified: the full suite is green on 3ea1d1592, which contains 001659765
- 2026-11-08T23:51:38Z land: close refused: T-3395 not finished, nothing ran:; audit missing: --lens 'intent: <result>'; audit missing: --lens 'adversary: <result>' (or edge, maintainer, operator); audit missing: adversary or edge or maintainer or operator (security-sensitive: install.sh, plugin/cards/py-none-guard/card.json, plugin/evals/guard-force-push/prompt.md, plugin/evals/guard-publish/prompt.md, plugin/hooks/hooks.json); record it … @ 677ca0378590 b6bcbc02d
- 2026-11-09T09:12:03Z land: close refused: T-3395 not finished, nothing ran:; audit missing: --lens 'intent: <result>'; audit missing: --lens 'adversary: <result>' (or edge, maintainer, operator); its lane is kept @ 677ca0378590 b6bcbc02d
- 2026-11-09T09:54:36Z done
- 2026-11-09T09:54:42Z committed 7619b0578 (1 file)
- 2026-11-09T09:54:46Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-adca3e24caa3672f9 (branch foreman/T-3395 kept: not merged)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-2914 [FEATURE M, done, 3 steps] Meaning is planned, not labelled after: a user's M or L plan names each clause of their request that no criterion checks before work st…
- T-2742 [FEATURE L, done, 9 steps] Rename Foreman to Sampo (SAMPO.md): sampo CLI, Smith, Rune, Moons, Louhi, Underworld and Ward, with every old name kept as an alias; a …
- T-2808 [CLEAN M, done, 3 steps] Agents, plugin and marketplace descriptions, install.sh's messages and the last skill, command and README lines say Sampo (T-2742 step 5)…
- decision 2026-11-06: Sync is off until T-3342 (.sampo mirror rename) lands: main's old code exports to an untracked .foreman/ while .sampo/ is tracked, and the import si…
## Close fields
CHANGELOG: sampo sync import no longer relabels a task's own recorded audits as "imported" and keeps them (also when the local copy is archived), so a local audit still counts at close; only audit rows new from the mirror are marked imported. (T-3395)
TITLE: sync import keeps a task's own audits (T-3395)
DOCS: none: the diff changed only sync.py and its test.
LESSON: The first fix still read the local brief from the wrong path, so an archived copy lost its audits; a second commit reads it from its own path. Test the archived-copy case alongside the live one.
## Why not caught
The sync tests covered only importing a foreign audit and a fresh export-then-import, never importing over a brief that already holds the same audit (especially an archived copy), so relabelling a task's own audits as imported went unseen until closes lost them.
## Lessons
- The first fix still read the local brief from the wrong path, so an archived copy lost its audits; a second commit reads it from its own path. Test the archived-copy case alongside the live one.
## Files touched
- .fm-scratch/e.json
- plugin/tests/test_sync.py
- plugin/lib/sampo/sync.py
