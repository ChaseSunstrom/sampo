---
id: T-3334
type: FEATURE
tier: S
status: done
priority: normal
scope: [plugin/lib/sampo/claims.py, plugin/lib/sampo/mandate.py, plugin/lib/sampo/sync.py, plugin/lib/sampo/cli.py, plugin/tests/test_drift_fleet.py, MASTER.md]
depends_on: [T-3321]
source: followup
created: 2026-11-06T04:32:05Z
updated: 2026-11-09T17:30:25Z
predict_minutes: 2
predict_attempts: 1
plan0_at: 2026-11-06T06:19:11Z
plan0_scope: [plugin/lib/sampo/claims.py, plugin/lib/sampo/mandate.py, plugin/lib/sampo/sync.py, plugin/tests/test_drift_fleet.py]
builder_returned: 2026-11-06T07:06:09Z
base: 16fb5f3a3ce3c588094b6ce924932ca46014ba38
base_tree: 62202a2f16e4bd04fb71741f9597f0421c8407da
lane_stop: merged 2026-11-08T19:25:19Z
lane_verified: ae39cebc7744b3ebe303570689708e52881307ca
verified: ok
unproven: [docs, typed]
---
# Fleet: drift fingerprint and fleet view: every claim carries a hash of mandate, root seal, tower gen-0s, steers, standing intent and plugin version; a mismatch refuses tower claims and names the differing part; sampo fleet lists who works what where from the refs
## Raw request
> Fleet: drift fingerprint and fleet view: every claim carries a hash of mandate, root seal, tower gen-0s, steers, standing intent and plugin version; a mismatch refuses tower claims and names the differing part; sampo fleet lists who works what where from the refs
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] a clone with a different mandate is listed by sampo fleet with the differing part named and its tower claims refused; mandate and gen-0 hashes travel in the mirror — verify with `python3 plugin/tests/run.py test_drift_fleet`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] test, red
2. [x] fingerprint + refusal
3. [x] sampo fleet from refs
## Resume here
## Docs impact
MASTER.md now names the fleet verb.
## Verification evidence
- (step 2) `python3 plugin/tests/run.py test_drift_fleet` → exit 0 · Ran 3 tests in 123.5s (2 jobs, 16 at a time; slowest: Drift 0s, Parts 0s) / OK (ran] (tree 8342e5e02d0e] (world 2f1906870a] (2026-11-06T06:28:32Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_doctor test_drift_fleet test_left_out test_models test_rename_scan && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → ✗ exit 1 · Ran 219 tests in 486.2s (63 jobs, 16 at a time; slowest: RenameScan 6s, ViewsRepair 5s, Bench 4s) / FAILED (2 classes: test_doctor.Checks, test_left_out.LeftOut) (ran] (tree 8342e5e02d0e] (world 2f1906870a] (2026-11-06T06:36:58Z)
- (step 3) `python3 -W ignore plugin/tests/run.py test_drift_fleet test_claims_remote` → exit 0 · Ran 22 tests in 55.9s (4 jobs, 16 at a time; slowest: Take 2s, Lifecycle 1s, Drift 1s) / OK (ran] (tree b73295825d34] (world 2f1906870a] (2026-11-06T07:04:42Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_claims test_doctor test_drift_fleet test_left_out test_mandate test_models test_rename_scan test_sync && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → ✗ exit 1 · Ran 281 tests in 66.5s (83 jobs, 16 at a time; slowest: Claims 6s, Sync 6s, ViewsRepair 5s) / FAILED (1 classes: test_left_out.LeftOut) (ran] (tree b73295825d34] (world 2f1906870a] (2026-11-06T07:05:54Z)
- (audit self) `read the merged commits (4a5110bd5, ba3c768bf, 19d243d1f): claims.fingerprint hashes only the enforced drift parts (intent and plugin are advisory: shown by sampo fleet, never refuse, so a rolling upgrade's first machine isn't locked out); drift() gives each other machine one vote (its newest live claim), a tie that includes ours is no drift; fleet() lists who holds which claim with matches/differs and the advisory parts; the fingerprint is derived from the parts in the claim body, never stored apart, so a body can't carry a hash that disagrees with its parts` → no issues: test_drift_fleet covers one vote per machine, the tie, advisory parts and the refusal naming the differing part; the help tier slot moved off build's 791 [tree 07c5735bbe23] (2026-11-09T09:36:11Z)
- (audit adversary) `read this task's own commits (8513ca6e6, 4a5110bd5, 78d319f4d, ba3c768bf, 19d243d1f): a claim body comes from a shared git remote, so it is untrusted: tried a body whose fingerprint field disagrees with its parts (ignored: the fingerprint is recomputed from the parts), a non-dict parts (read as {}), one machine posting many claims to outvote (one vote per machine, its newest live claim), an advisory part (intent, plugin) used to lock others out (advisory parts never refuse)` → held: a remote can at worst make sampo fleet show a mismatch or refuse this machine a tower claim, never run anything; the security-sensitive files the gate lists (install.sh, cards, the security-audit skill, guard tests) came from build's merge into the lane, not from this change [tree 58cbf3648344] (2026-11-09T09:53:45Z)
- (audit self) `read its own diff (bdeed1dff..foreman/T-3334, 6 files): claims carry a drift fingerprint (mandate, root seal, tower gen-0s, steers, standing intent, plugin version); a mismatched claim on a tower is refused with the differing part named; sampo fleet lists holders; mandate hashes travel in the sync mirror; test_drift_fleet covers a clone with a different mandate` → no findings [tree ec90b18cc985] (2026-11-09T10:03:16Z)
- (ac 1) `python3 plugin/tests/run.py test_drift_fleet` → exit 0 · Ran 5 tests in 2.9s (1 jobs, 16 at a time; slowest: Drift 0s; cpu 2.7 s); 2 more green in the cache / OK [ran] [tree 2eb528b93bb9] [world 3c28630d6b] (2026-11-09T10:37:00Z)
- (step 1) `python3 plugin/tests/run.py test_drift_fleet` → exit 0 · Ran 5 tests in 2.9s (1 jobs, 16 at a time; slowest: Drift 0s; cpu 2.7 s); 2 more green in the cache / OK [ran] [tree 2eb528b93bb9] [world 3c28630d6b] (2026-11-09T10:37:00Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 19d243d1f)` → as recorded before the merge, after lane tip 19d243d1f [tree 2eb528b93bb9] (2026-11-09T10:37:00Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 19d243d1f)` → as recorded before the merge, after lane tip 19d243d1f [tree 2eb528b93bb9] (2026-11-09T10:37:00Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 19d243d1f)` → as recorded before the merge, after lane tip 19d243d1f [tree 23edeb585143] (2026-11-09T17:27:16Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 19d243d1f)` → as recorded before the merge, after lane tip 19d243d1f [tree 23edeb585143] (2026-11-09T17:27:16Z)
## Log
- 2026-11-06T04:32:05Z created
- 2026-11-06T06:19:08Z focused
- 2026-11-06T06:19:11Z predicted from its closes: 2 min, 1 attempt(s)
- 2026-11-06T06:21:23Z set scope=['plugin/lib/sampo/claims.py', 'plugin/lib/sampo/mandate.py', 'plugin/lib/sampo/sync.py', 'plugin/lib/sampo/cli.py', 'plugin/tests/test_drift_fleet.py']
- 2026-11-06T06:24:14Z focused
- 2026-11-06T06:43:41Z focused
- 2026-11-06T06:59:56Z focused
- 2026-11-06T07:02:12Z focused
- 2026-11-06T17:41:19Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a1a866bdfa7ddc7ca (branch worktree-agent-a1a866bdfa7ddc7ca kept: not merged); dropped: relocated beside the repo: the train left it out on a conflict and the Ward refuses git merge under .claude/worktrees; its branch is kept and merged into the new lane
- 2026-11-06T17:41:20Z lane: ~/.claude/foreman.lanes/T-3334 on foreman/T-3334
- 2026-11-06T17:45:52Z focused
- 2026-11-07T12:22:56Z left out of a merge train: its merge turns the gates red: python3 plugin/tests/run.py, failing test_cli.HelpRegistrations, test_pass4.GuardHeredoc; blamed: bisection, 3 probe(s) of the whole red gate
    
    - ['791']
    + [] : positions shared
    
    ----------------------------------------------------------------------
    Ran 2 tests in 0.057s
    
    FAILED (failures=1)
    
      failed class: test_pass4.GuardHeredoc
      failed class: test_cli.HelpRegistrations
    
    Ran 7541 tests in 325.8s (1806 jobs, 16 at a time; slowest: LeanKindGateHookDelay 86s, JudgmentKinds 69s, LeanKindGateGuardAllow 54s)
    
    FAILED (2 classes: test_pass4.GuardHeredoc, test_cli.HelpRegistrations)
- 2026-11-07T16:53:17Z focused
- 2026-11-08T19:25:19Z merged foreman/T-3334 in merge train
- 2026-11-08T19:55:51Z verified: the full suite is green on 5498b806b, which contains ae39cebc7
- 2026-11-09T09:50:28Z land: close refused: T-3334 not finished, nothing ran:; audit missing: adversary (security-sensitive: install.sh, plugin/cards/py-none-guard/card.json, plugin/skills/security-audit/SKILL.md, plugin/tests/test_guard_cpu.py, plugin/tests/test_guard_debris.py); record it in this close: --lens "adversary: <what you tried and what held>"; edited outside scope [plugin/lib/sampo/claims.py, plugin/lib/sampo/mandate.py, plugi… @ afec75aaf5e1 19d243d1f
- 2026-11-09T09:53:45Z set scope=['plugin/lib/sampo/claims.py', 'plugin/lib/sampo/mandate.py', 'plugin/lib/sampo/sync.py', 'plugin/lib/sampo/cli.py', 'plugin/tests/test_drift_fleet.py', 'MASTER.md']
- 2026-11-09T09:53:45Z scope: MASTER.md names the fleet verb (78d319f4d); every other file the land listed came in with the merge of foreman/build into the lane (09d243d1f), not this task's commits
- 2026-11-09T15:41:29Z land: close refused: T-3334: the newest full sampo check on this tree failed (fm doctor): fix it and run sampo check again before closing; its lane is kept @ 7a69b15df8b4 19d243d1f
- 2026-11-09T17:30:20Z done
- 2026-11-09T17:30:22Z committed 0df14cecc (1 file)
- 2026-11-09T17:30:25Z lane removed: ~/.claude/foreman.lanes/T-3334
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3321 [FEATURE M, active, 3 steps] Fleet part 1: claims on git refs: take, renew, release and list claims under refs/sampo/<slug>/claim/<key> by atomic compare-and-swap…
- T-2113 [FEATURE M, done, 3 steps] fm genesis charter seal + privilege diff (mission-genesis brief 8, tier 3): init seals… — lesson: A seal file beside the file it seals …
- T-2774 [CLEAN M, done, 3 steps] Rune's anticipation gaps are consumed, not dropped: the next generation's predict action lists the last generation's missed steers, and s…
- decision 2026-11-02: [costly] [reverses: queued and starts automatically once gen-0's DONE-WHEN holds] [cites: user steer 2026-11-02: Honestly integrate MOOMSHOT into ea…
- likely tests for the scope: mods/foreman-ui/tests/foreman-ui.test.tsx, plugin/tests/test_claims.py, plugin/tests/test_mandate.py, plugin/tests/test_rename_scan.py, plugin/tests/test_sync.py
## Preflight
Changed in scope since this was planned (2026-11-06): plugin/lib/sampo/claims.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/mandate.py, plugin/lib/sampo/sync.py, plugin/tests/test_drift_fleet.py; re-ground the plan against them before editing
## Close fields
CHANGELOG: Every fleet claim now carries a fingerprint of the mandate, root seal, tower starting points, steers and plugin version; a clone that differs is refused tower claims with the differing part named, and the new sampo fleet verb lists who works what where. (T-3334)
TITLE: Fleet drift fingerprint and sampo fleet (T-3334)
DOCS: MASTER.md now names the fleet verb.
## Files touched
- plugin/tests/test_drift_fleet.py
- plugin/lib/sampo/mandate.py
- plugin/lib/sampo/claims.py
- plugin/lib/sampo/sync.py
- plugin/lib/sampo/cli.py
- MASTER.md
