---
id: T-6830
type: FIX
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/cli.py, plugin/lib/sampo/doctor.py, plugin/lib/sampo/core.py, plugin/tests/test_cli.py, plugin/tests/test_core.py, plugin/tests/test_doctor.py]
depends_on: []
source: discovered
created: 2026-11-26T01:51:41Z
updated: 2026-12-01T03:36:16Z
asked: derived
batch: [T-5921, T-6378, T-6379, T-6520, T-6536, T-6541, T-6553, T-6554]
inferred_deps: [T-3249, T-4865, T-5121, T-5584, T-5715]
inferred_why: T-3249: named in its request; T-4865: named in its request; T-5121: named in its request; T-5584: named in its request; T-5715: named in its request
---
# Batch: Recurring failure across 3 tasks: sampo…; Recurring obstacle: sampo: can't open .…; Recurring obstacle: fm fsck:…
## Raw request
> T-5921: Recurring failure across 3 tasks: sampo: `pytest` is missing. find it: sampo which "pytest" (every shelf; an install needs sampo ask id plugin), or build…
> recurring-failure ac348c155a90
> (hit in T-5584, T-5715, T-5841: find the cause and fix it once; fm recall and fm whyred help)
> T-6378: Recurring obstacle: sampo: can't open .lock: permission denied; restore its permissions (sampo fsck lists unr… (met 3 times, no known fix): remove its cause, or teach the fix with fm fix add
> T-6379: Recurring obstacle: fm fsck: 0 broken lanes, 0 stale locks; fm fsck --fix removes the stale locks; the rest i… (met 3 times, no known fix): remove its cause, or teach the fix with fm fix add
> T-6520: Recurring failure across 3 tasks: python0: can't open file 'run.py': [errno 0] no such file or directory
> recurring-failure 88471bfb8106
> (hit in T-4865, T-5121, T-5197: find the cause and fix it once; fm recall and fm whyred help)
> T-6536: Recurring failure across 3 tasks: sampo: refused: t-0 not finished: the linked tests are too many to run in a close (affected set is 0 of 0 test files (0…
> recurring-failure 280c27e6abf3
> (hit in T-5066, T-6359, T-6441: find the cause and fix it once; fm recall and fm whyred help)
> T-6541: Recurring failure across 3 tasks: traceback (most recent call last):
> recurring-failure 49e1c2997b1d
> (hit in T-2742, T-3249, T-6158: find the cause and fix it once; fm recall and fm whyred help)
> T-6553: Recurring obstacle: 0. changelog line missing: a lane close needs --changelog "<what changed, for the user>" … (met 3 times, no known fix): remove its cause, or teach the fix with fm fix add
> T-6554: Recurring failure across 3 tasks: 0. changelog line missing: a lane close needs --changelog "<what changed, for the user>" (or a changelog: line in its c…
> recurring-failure 924377f2a91c
> (hit in T-5066, T-5089, T-6359: find the cause and fix it once; fm recall and fm whyred help)
## Interpretation
Eight recurring-failure and recurring-obstacle members, each hit in three tasks with no known fix: T-5921 (pytest missing), T-6378 (a .lock's permission denied), T-6379 (fsck reports stale locks it does not clear), T-6520 (python0 cannot open run.py, errno 0), T-6536 (a close refused as too many linked tests when the affected set is 0 of 0), T-6541 (a traceback), T-6553 and T-6554 (the lane close's CHANGELOG line missing). Reading 1: one batch, one plan read, one gate run and one review at close, each member keeping its own criterion. Reading 2 (each alone) is ruled out: they share the failure classifier in core.py and the close refusals in cli.py, so one review covers them. Open point: T-5921 and T-6541 name no cause yet; the builder must reproduce each with fm recall and fm whyred before it fixes anything, and an install needs the user's grant (sampo ask), which the builder cannot give.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-5921: a missing tool named in a failure is reported with the shelf that holds it, and no install runs without the user's grant — verify with `python3 plugin/tests/run.py test_core -k MissingToolNamesShelf`
- [ ] T-6378: a lock file that is unreadable because of its permissions is restored by fsck --fix to the owner's read and write — verify with `python3 plugin/tests/run.py test_doctor -k LockPermissionRestored`
- [ ] T-6379: fsck --fix removes a stale lock it can prove stale and leaves a live holder's lock alone — verify with `python3 plugin/tests/run.py test_doctor -k FixRemovesOnlyStaleLocks`
- [ ] T-6520: a can't-open-file error for a missing script names the script and the folder it was run from — verify with `python3 plugin/tests/run.py test_core -k MissingScriptNamed`
- [ ] T-6536: a close with an affected set of 0 of 0 test files runs its gate and is not refused as too many linked tests — verify with `python3 plugin/tests/run.py test_cli -k ZeroAffectedCloses`
- [ ] T-6541: the traceback failure class is classified by its last exception line, and fm whyred names it — verify with `python3 plugin/tests/run.py test_core -k TracebackClassified`
- [ ] T-6553: a lane close with no --changelog and no CHANGELOG line is told at once, with the exact flag to pass — verify with `python3 plugin/tests/run.py test_cli -k ChangelogLineHint`
- [ ] T-6554: a lane close with a CHANGELOG line in its commit message passes the changelog check — verify with `python3 plugin/tests/run.py test_cli -k ChangelogFromCommit`
## Non-goals
## Approach (options → choice → why)
1. One lane, one builder pass: per member, reproduce from its recorded failure (fm whyred, fm recall) first, failing test second, fix third, in brief order. Fails if: T-5921 and T-6541 have no reproducible cause and the pass ends with two members open, which the next batch must take. 2. Two lanes: lane A takes the close refusals (T-6536, T-6553, T-6554) in cli.py, lane B takes the fsck and lock members (T-6378, T-6379) in doctor.py and the classifier members (T-6520, T-5921, T-6541) in core.py. Fails if: lane B's classifier change and lane A's close change both touch the test_cli module, so the second merge needs a resolver pass. 3. Reuse what exists: the classifier in core.py already names a missing file or module from the command's own output (the can't-open-file and no-such-file patterns), and cli.py already has the early CHANGELOG line check (line 1957) and the too-many-tests refusal (line 2703); extend those. Likely outcome: T-6520 and T-6536 are small changes to existing branches. Choice 3 (70%): it extends tested branches instead of adding a new one. 4. Do less: fix the three close refusals (T-6536, T-6553, T-6554) and the fsck members, and capture the rest. Likely outcome: the traceback and the missing pytest recur at the next batch. 5. Do nothing: keep the batch planned. Likely outcome: the same three refusals recur at every close, and fsck keeps listing locks it cannot clear. Choice 3 (70%).
## Risks and rollback
The close refusals in cli.py gate every lane close: a looser CHANGELOG or affected-set rule can let an unchecked change close, so the refusal must keep its existing cases. The fsck lock fix in doctor.py edits files under state/; it must only restore permissions or remove a stale lock it can prove stale, never a live holder's lock. The classifier in core.py feeds the failure record every task reads, so a changed reason text changes what fm whyred returns for old records. Rollback: git revert of the single merge commit; no state migration is needed. Scope note: T-5921 needs a tool installed by the user; the builder must stop at the sampo ask refusal, not work around it.
## Execution prompt
## Steps
1. [ ] Per member: fm whyred and fm recall on its recurring failure, then one failing test per member in the module named by its criterion  <- CURRENT
2. [ ] T-6536 and T-6553 and T-6554: failing tests in test_cli; then the close refusal branches in cli.py (line 2703 and the CHANGELOG early check at line 1957)
3. [ ] T-6378 and T-6379: failing tests in test_doctor; then the lock permission restore and the stale-lock removal in doctor.py
4. [ ] T-6520, T-5921, T-6541: failing tests in test_core; then the classifier branches in core.py (line 3519 and the failure classifier near line 3501)
5. [ ] Full gate and one fm-reviewer pass once at close
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-26T01:51:41Z created
- 2026-12-01T03:31:17Z set scope=['plugin/lib/sampo/cli.py', 'plugin/lib/sampo/doctor.py', 'plugin/lib/sampo/core.py', 'plugin/tests/test_cli.py', 'plugin/tests/test_core.py', 'plugin/tests/test_doctor.py']
## Follow-ups captured
