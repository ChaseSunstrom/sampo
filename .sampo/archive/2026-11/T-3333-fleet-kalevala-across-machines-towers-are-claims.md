---
id: T-3333
type: FEATURE
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/kalevala.py, plugin/lib/sampo/sync.py, plugin/tests/test_kalevala.py, plugin/tests/test_kalevala_fleet.py, plugin/lib/sampo/core.py, plugin/lib/sampo/mandate.py, plugin/tests/test_drift_fleet.py, plugin/lib/sampo/claims.py, plugin/lib/sampo/cli.py, MASTER.md]
depends_on: [T-3321]
source: followup
created: 2026-11-06T04:32:03Z
updated: 2026-11-09T10:36:53Z
predict_minutes: 4
predict_attempts: 1
plan0_at: 2026-11-06T06:28:11Z
plan0_scope: [plugin/lib/sampo/kalevala.py, plugin/lib/sampo/sync.py, plugin/tests/test_kalevala.py]
builder_returned: 2026-11-06T07:01:19Z
base: 16fb5f3a3ce3c588094b6ce924932ca46014ba38
base_tree: 62202a2f16e4bd04fb71741f9597f0421c8407da
lane_stop: merged 2026-11-08T19:25:19Z
verified: ok
unproven: [docs, typed]
---
# Fleet: Kalevala across machines: towers are claims (tower:<name>), only the holder steps and watches a tower, exam.jsonl and acts merge by line, generation numbers come from a claim
## Raw request
> Fleet: Kalevala across machines: towers are claims (tower:<name>), only the holder steps and watches a tower, exam.jsonl and acts merge by line, generation numbers come from a claim
## Interpretation
Reading 1: gate Kalevala towers by tower:<name> claims and line-merge exam/acts. Reading 2 (ruled out): a new fleet scheduler; too big, claims already exist.
## Assumptions (confidence)
## Acceptance criteria
- [x] two clones stepping one project against a bare remote run each tower once per round and log each act once; a vanished machine's towers are taken over after its lease lapses; exam.jsonl and the acts log travel and merge by line; keep/revert is computed identically on both from the merged scores — verify with `python3 plugin/tests/run.py test_kalevala`
## Non-goals
## Approach (options → choice → why)
1) claims API gate in step/_decide, line-merge in sync: likely outcome each tower runs once per round; fails if remote is down. 2) lock files in the mirror: fails under concurrent push, racy. 3) use what exists: T-3321 claims.py take/list is what option 1 calls, likely outcome the smallest diff. 4) do less: only merge exam and acts, skip steers: likely outcome steers diverge. Choice 1 (80%): reuses T-3321.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/cli.py, plugin/lib/sampo/rune.py, plugin/lib/fmkalevala.py, plugin/lib/sampo/moonscale.py, MASTER.md.
## Execution prompt
## Steps
1. [x] two-clone test, red
2. [x] tower claims in step and _decide
3. [x] line-merge travel for exam.jsonl, acts, steers.md
## Resume here
<!-- auto -->
- 2026-11-06T06:55:08Z step 1/3: two-clone test, red
- git: worktree-agent-a6594317511297181; 2 uncommitted: plugin/lib/sampo/sync.py, plugin/tests/test_kalevala_fleet.py
- touched since last checkpoint: plugin/tests/test_kalevala_fleet.py, plugin/lib/sampo/sync.py
## Docs impact
MASTER.md now names the fleet verb.
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_kalevala_fleet` → ✗ exit 1 · Ran 5 tests in 79.3s (1 jobs, 16 at a time; slowest: KalevalaFleet 1s) / FAILED (1 classes: test_kalevala_fleet.KalevalaFleet) (ran] (tree c8d9e872690f] (world 2f1906870a] (2026-11-06T06:31:34Z)
- (step 2) `python3 plugin/tests/run.py test_kalevala_fleet` → exit 0 · Ran 5 tests in 33.1s (1 jobs, 16 at a time; slowest: KalevalaFleet 1s) / OK (ran] (tree 3bd9b9d829d7] (world 2f1906870a] (2026-11-06T06:35:33Z)
- (step 3) `python3 plugin/tests/run.py test_kalevala test_sync` → exit 0 · Ran 95 tests in 119.9s (12 jobs, 16 at a time; slowest: KalevalaStep 13s, Sync 8s, KalevalaWatch 4s) / OK (ran] (tree 3bd9b9d829d7] (world 2f1906870a] (2026-11-06T06:37:34Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_doctor test_kalevala test_kalevala_fleet test_left_out test_models test_rename_scan test_sync && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → ✗ exit 1 · Ran 311 tests in 586.5s (91 jobs, 16 at a time; slowest: KalevalaStep 20s, RenameScan 8s, Bench 6s) / FAILED (1 classes: test_left_out.LeftOut) (ran] (tree 3bd9b9d829d7] (world 2f1906870a] (2026-11-06T06:47:35Z)
- (step 3) `python3 plugin/tests/run.py test_kalevala_fleet test_kalevala test_sync` → ✗ exit 1 · Ran 98 tests in 27.4s (30 jobs, 16 at a time; slowest: KalevalaStep 10s, KalevalaFleet 6s, KalevalaWatch 2s) / FAILED (1 classes: test_sync.Sync.test_the_mirror_does_not_change_the_worktree_id) (ran] (tree 57d8323a3cc5] (world 2f1906870a] (2026-11-06T06:58:53Z)
- (step 3) `python3 plugin/tests/run.py test_kalevala_fleet test_kalevala test_sync` → exit 0 · Ran 98 tests in 17.7s (12 jobs, 16 at a time; slowest: KalevalaStep 11s, Sync 7s, KalevalaFleet 6s) / OK (ran] (tree 5504f914595e] (world 2f1906870a] (2026-11-06T06:59:30Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_core test_doctor test_kalevala test_kalevala_fleet test_left_out test_models test_rename_scan test_sync test_verify_alias && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → ✗ exit 1 · Ran 459 tests in 85.6s (130 jobs, 16 at a time; slowest: KalevalaStep 12s, KalevalaFleet 5s, ConfidenceRoutes 4s) / FAILED (1 classes: test_left_out.LeftOut) (ran] (tree 5504f914595e] (world 2f1906870a] (2026-11-06T07:01:02Z)
- (audit self) `read the merged commits (1dca57fa4, 4927010d7; merge ae39cebc7): Kalevala's fleet mode is on only with FOREMAN_CLAIMS_REMOTE (an origin alone would let a read-only clone fence every tower); a round claims at most K towers (tower:<name>), leaves the rest to other machines, renews held claims every 600 s from a daemon thread while jobs run (a failed renewal is skipped; the 30-minute TTL decides) and releases them at the round's end; the lease cache is written under the project lock (the thread and the round both write it); exam.jsonl, acts and steers merge by line through .gitattributes, and the mirror's .jsonl logs leave the code tree` → no issues: test_kalevala_fleet covers the claim race (fenced), K per round, renewal past the TTL and release; the finally joins the renewal thread before releasing, so no renewal re-takes a released claim [tree 07c5735bbe23] (2026-11-09T09:36:21Z)
- (audit intent) `read the request (Kalevala across machines: towers are claims, only the holder steps and watches a tower, exam.jsonl and acts merge by line, generation numbers come from a claim) against its commits (1dca57fa4, 4927010d7)` → met: a round claims tower:<name> before stepping it and skips a tower another machine holds, renews while its jobs run and releases at the end; exam.jsonl, acts and steers merge by line (.gitattributes); with no FOREMAN_CLAIMS_REMOTE it stays single-machine as before; test_kalevala_fleet covers each [tree 58cbf3648344] (2026-11-09T09:53:51Z)
- (audit adversary) `the claims remote is shared, so its refs are untrusted: tried a claim held by another session on this machine (now this machine's own: no self-fence), an expired claim (taken over), a renewal that fails (skipped; the TTL ends it), a read-only origin (fleet mode needs FOREMAN_CLAIMS_REMOTE, so a clone can't fence every tower), a line-merged exam.jsonl row from another machine (data, read as JSON lines)` → held: a hostile or broken remote can at most fence towers or stall them until the TTL, never run code or write outside the state folder; the security-sensitive names the gate lists came from build's merges into the lane [tree 58cbf3648344] (2026-11-09T09:53:52Z)
- (audit intent) `read the merged diff (ae39cebc7^1..ae39cebc7) against the AC: kalevala._claims/_theirs/_renewing fence each tower to its claim holder, the lease cache lets an offline machine step only towers whose claim it holds unexpired, sync merges exam.jsonl and the acts log by line; test_kalevala_fleet runs two clones against a bare remote` → met: each tower runs once per round across the two clones, a lapsed lease is taken over, keep/revert reads the merged scores on both [tree ec90b18cc985] (2026-11-09T10:03:03Z)
- (audit adversary) `tried a hostile tower name and remote: claim keys pass claims._KEY (alnum start, [A-Za-z0-9_.:-], no '..', no .lock) before becoming refs, tower names are rune.TOWER_NAME (lowercase words, 24 chars); a failed renewal is swallowed and the TTL decides; FOREMAN_CLAIMS_REMOTE unset keeps single-machine behaviour so a read-only clone can't fence every tower` → held: no ref injection path, no tower stepped twice by a stale holder past its lease [tree ec90b18cc985] (2026-11-09T10:03:03Z)
- (ac 1) `python3 plugin/tests/run.py test_kalevala` → exit 0 · Ran 86 tests in 11.9s (10 jobs, 16 at a time; slowest: KalevalaStep 9s, KalevalaFleet 5s, KalevalaWatch 3s; cpu 13.3 s); 1 more green in the cache / OK [ran] [tree a3e2d8e005f2] [world 3c28630d6b] (2026-11-09T10:36:35Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip a2a0a1f77)` → as recorded before the merge, after lane tip a2a0a1f77 [tree a3e2d8e005f2] (2026-11-09T10:36:35Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip a2a0a1f77)` → as recorded before the merge, after lane tip a2a0a1f77 [tree a3e2d8e005f2] (2026-11-09T10:36:35Z)
## Log
- 2026-11-06T04:32:03Z created
- 2026-11-06T06:28:08Z focused
- 2026-11-06T06:28:11Z predicted from its closes: 4 min, 1 attempt(s)
- 2026-11-06T06:54:14Z focused
- 2026-11-06T18:13:33Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a6594317511297181 (branch worktree-agent-a6594317511297181 kept: not merged); dropped: relocated beside the repo: the train left it out on a conflict and the Ward refuses git merge under .claude/worktrees; its branch is kept and merged into the new lane
- 2026-11-06T18:15:34Z lane: ~/.claude/foreman.lanes/T-3333 on foreman/T-3333
- 2026-11-06T18:15:50Z focused
- 2026-11-07T00:57:29Z focused
- 2026-11-07T05:59:18Z focused
- 2026-11-07T13:19:18Z left out of a merge train: its merge turns the gates red: python3 plugin/tests/run.py, failing test_cli.HelpRegistrations, test_run.EnvClassified; blamed: bisection, 2 probe(s) of the whole red gate
    - ['LANE_PREVIEW_BUDGET_S']
    + [] : 
      LANE_PREVIEW_BUDGET_S: add 'LANE_PREVIEW_BUDGET_S' to run.OPERATOR_SWITCHES in plugin/tests/run.py (if it changes behaviour under test) or to HARNESS_ENV in plugin/tests/test_run.py (a path, setting or identity tests may inherit)
    
    ----------------------------------------------------------------------
    Ran 1 test in 0.058s
    
    FAILED (failures=1)
    
      failed class: test_cli.HelpRegistrations
      failed class: test_run.EnvClassified
    
    Ran 7576 tests in 325.2s (1808 jobs, 16 at a time; slowest: LeanKindGateHookDelay 86s, JudgmentKinds 69s, LeanKindGateGuardAllow 53s)
    
    FAILED (2 classes: test_cli.HelpRegistrations, test_run.EnvClassified)
- 2026-11-07T16:58:47Z focused
- 2026-11-08T19:25:19Z merged foreman/T-3333 in merge train
- 2026-11-09T09:50:19Z land: close refused: T-3333 not finished, nothing ran:; audit missing: --lens 'intent: <result>'; audit missing: --lens 'adversary: <result>' (or edge, maintainer, operator); edited outside scope [plugin/lib/sampo/kalevala.py, plugin/lib/sampo/sync.py, plugin/tests/test_kalevala.py]: plugin/tests/test_kalevala_fleet.py, plugin/lib/sampo/core.py, plugin/lib/sampo/mandate.py, plugin/tests/test_drift_fleet.py; widen it … @ ae042ecc6269 a2a0a1f77
- 2026-11-09T09:53:51Z set scope=['plugin/lib/sampo/kalevala.py', 'plugin/lib/sampo/sync.py', 'plugin/tests/test_kalevala.py', 'plugin/tests/test_kalevala_fleet.py', 'plugin/lib/sampo/core.py', 'plugin/lib/sampo/mandate.py', 'plugin/tests/test_drift_fleet.py']
- 2026-11-09T09:53:51Z scope: test_kalevala_fleet.py is this task's test and core.py's mirror exclusion keeps the line logs out of the code tree (4927010d7); mandate.py and test_drift_fleet.py came in with the merge of T-3334's lane (a2a0a1f77), that task's change
- 2026-11-09T10:03:03Z set scope=['plugin/lib/sampo/kalevala.py', 'plugin/lib/sampo/sync.py', 'plugin/tests/test_kalevala.py', 'plugin/tests/test_kalevala_fleet.py', 'plugin/lib/sampo/core.py', 'plugin/lib/sampo/mandate.py', 'plugin/tests/test_drift_fleet.py', 'plugin/lib/sampo/claims.py', 'plugin/lib/sampo/cli.py', 'MASTER.md']
- 2026-11-09T10:03:04Z scope: the fleet test and the lane T-3334 merged in (claims, mandate, cli, MASTER, drift test) plus core's main_view helper
- 2026-11-09T10:36:48Z done
- 2026-11-09T10:36:50Z committed cc8939811 (1 file)
- 2026-11-09T10:36:53Z lane removed: ~/.claude/foreman.lanes/T-3333
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3321 [FEATURE M, active, 3 steps] Fleet part 1: claims on git refs: take, renew, release and list claims under refs/sampo/<slug>/claim/<key> by atomic compare-and-swap…
- T-3266 [FEATURE M, active, 3 steps] Remake the Rune page (site/genesis) in the Sampo look with Kalevala: every tower, the meta-generations and Väinämöinen's acts
- T-3050 [FEATURE L, blocked, 6 steps] Kalevala: many Rune towers at once on every aspect of Sampo, overseen by Väinämöinen, and evolving its own setup
- decision 2026-11-05: [check: python3 plugin/tests/run.py test_moons_scale] Every feature the user asks for that a generator never proposed is traced to the prompt line o…
- likely tests for the scope: mods/foreman-ui/tests/foreman-ui.test.tsx, plugin/tests/test_kalevala.py, plugin/tests/test_sync.py
## Preflight
Changed in scope since this was planned (2026-11-06): plugin/lib/sampo/kalevala.py, plugin/lib/sampo/sync.py, plugin/tests/test_kalevala.py; re-ground the plan against them before editing
## Close fields
CHANGELOG: Kalevala can now run across several machines: each tower is a claim only its holder steps and watches, an abandoned machine's towers are taken over when its lease lapses, and the exam and acts logs merge by line. (T-3333)
TITLE: Kalevala across machines: tower claims and line merges (T-3333)
DOCS: MASTER.md now names the fleet verb.
LESSON: Review found the first version incomplete: claims needed renew and release, steers had to be append-only, and a claim had to come before the decision. Design shared state as claims with leases and append-only logs from the start.
## Lessons
- Review found the first version incomplete: claims needed renew and release, steers had to be append-only, and a claim had to come before the decision. Design shared state as claims with leases and append-only logs from the start.
## Files touched
- plugin/tests/test_kalevala_fleet.py
- plugin/lib/sampo/kalevala.py
- plugin/lib/sampo/sync.py
- plugin/lib/sampo/core.py
- MASTER.md
- plugin/lib/sampo/claims.py
- plugin/lib/sampo/cli.py
- plugin/lib/sampo/mandate.py
- plugin/tests/test_drift_fleet.py
