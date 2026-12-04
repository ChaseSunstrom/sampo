---
id: T-4224
type: FEATURE
tier: M
status: planned
priority: normal
scope: []
depends_on: [T-4222, T-5007, T-5008, T-5010]
source: user
created: 2026-11-11T09:50:29Z
updated: 2026-11-26T01:50:46Z
base_note: Calibration: this plan states Choice 70% where FEATURE M closes (718) held on the first finish 94% of the time: 24 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
rival_at: 2026-11-18T20:58:09Z
rival_split: true
builder_model: haiku
builder: 2026-11-19T15:41:45Z
builder_proc: archbox-hardened|pid:[4026531836]|14205|23607949
batched_in: T-6728
---
# big tiers part C2 (T-4219): children land on the integration branch by train, the parent closes and lands once
## Raw request
> big tiers part C2 (T-4219): children land on the integration branch by train, the parent closes and lands once
## Interpretation
Reading 1 (taken): a big task's children land on its integration branch through the train with their affected tests only, and the parent closes and lands on the build branch once, with the full gates and the ship run once. Reading 2 (ruled out): each child through the full land: six lanes took over 90 minutes this night because every train ran the whole suite and shipped. Why (the user, 2026-11-11): 'add 3 new tiers of tasks, XL, Huge, Giant, that allow you to do a ton more in one turn, instead of having to constantly iterate, and able to take on bigger things at once and actually fully plan them out'. Evidence: an L may not go to a builder, so T-4188 was split by hand into three M tasks, planned three times, and landed in three trains with a full gate run each. Parent: T-4219 (its brief has the whole design; read it first). Shared vocabulary, fixed across the parts: core.TIERS = ('S','M','L','XL','HUGE','GIANT'); core.BIG_TIERS = ('XL','HUGE','GIANT'); core.is_big(tier_or_brief); a big task's children are briefs with meta parent=<id> (as sampo task split already writes); module plugin/lib/sampo/big.py and the verb `sampo big`; the integration branch is named big/<ID>. Sizes: XL 3 to 8 children; HUGE 9 to 25 in phases; GIANT milestones, each an XL or HUGE. Builds on part C1 (the integration branch, children's lanes cut from it).
A complete version has:
- sampo lane accept CHILD (child of a big task): queued for a train whose base and target are the parent's integration branch (a scratch merge tree on that branch, as the train does today for the build branch); the wave's lanes go in one train; the gate for that train is the lanes' affected tests on the merged tree (the bisecting path stays: a red train names the lane); no ship, no full suite. Trains for different big tasks and for the build branch never share a scratch tree or a lock they do not need.
- The child closes on landing there (its own criteria and evidence as today; audits per its tier), and its capsule goes to the parent (split.task_capsule).
- One review per wave: after a wave's train, `sampo big review ID` prints one audit brief for the wave's combined diff on the integration branch (sampo audit prep's format) for one reviewer pass; its findings become fix children (expand adds them) or captured tasks.
- `sampo big close ID`: refuses while a child is open (the existing done gate); syncs the build branch into the integration branch; runs the parent's Integration criteria there and records the evidence; runs the full gates once; then merges the integration branch into the build branch as one merge commit 'Merge T-…: <title>' whose body lists the children, writes one changelog entry for the parent (children's entries folded under it), closes the parent with its required audits, and hands the ship to the normal land path once. A red Integration criterion or gate leaves everything in place and names the failing check and the children whose files it touches.
- Recovery: a conflict when syncing or landing produces the same conflict brief the lanes make today; a crash mid-close can be re-run (each stage checks what is already done).
- The self-change and other guard gates apply to the parent's single merge exactly as they do to a lane merge today (never loosened; a child landing on the integration branch is not a merge into the build branch and is not held by the merge-time self-change gate, the parent's merge is, with the full diff).
- Any project; lanes of tasks with no big parent land exactly as today (pin with a test); MASTER.md; help.
## Assumptions (confidence)
## Acceptance criteria
- [ ] a wave's children land on the integration branch in one train with affected tests only and no ship — verify with `python3 plugin/tests/run.py test_big_land -k wave`
- [ ] the parent closes only when its integration criteria and the full gates pass, as one merge on the build branch — verify with `python3 plugin/tests/run.py test_big_land -k close`
- [ ] a red train names the lane, and a red close changes nothing — verify with `python3 plugin/tests/run.py test_big_land -k red`
- [ ] train and lane suites stay green — verify with `python3 plugin/tests/run.py test_train test_lanes`
## Non-goals
## Approach (options → choice → why)
1) A target-branch parameter through the train and land path, a light gate for integration trains, and a staged close; fails if: train.py assumes the build branch in its scratch tree, locks or ship step, so every such assumption is found by a test train on a temp repo and listed in the log.
2) Merge children into the integration branch with plain git merge, no train; fails if: a red combination is found only at the parent's close, with no lane named.
3) use what exists: train.py's scratch tree, probe tests, bisect and child argv; lanes.merge and _conflict_brief; split.task_capsule and the done gate on open children; sampo audit prep; the changelog writer and the land's ship step; likely outcome: choice 1.
4) do less: only big close (children land on build as today); fails if: the 90-minute serial land stays.
Choice: 1 on 3 (70%).
## Risks and rollback
## Execution prompt
## Steps
1. [ ] red tests in plugin/tests/test_big_land.py (a temp git repo with two child lanes): accept lands both on the integration branch in one train with affected tests and no ship; a red child is named; close runs integration criteria and full gates once and makes one merge on the build branch; a red integration criterion leaves all in place; a non-big lane lands as today  <- CURRENT
2. [ ] the target branch through train and accept; the light gate; children close with capsules
3. [ ] big review (one brief per wave) and big close (staged, re-runnable), one changelog entry
4. [ ] guards unchanged for the parent's merge; MASTER.md, help; affected check green
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-11T09:50:29Z created
- 2026-11-18T21:00:04Z slice: T-5007
- 2026-11-18T21:00:05Z slice: T-5008
- 2026-11-18T21:00:06Z slice: T-5010
- 2026-11-19T04:58:19Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4224.builder.md
- 2026-11-19T04:58:27Z builder slot freed
- 2026-11-19T04:58:57Z set depends_on=['T-4222', 'T-5007', 'T-5008', 'T-5010']
- 2026-11-19T04:58:57Z lane brief --ready briefed this parent although its slices T-5007, T-5008 and T-5010 hold lanes; brief released, and the slices are now its dependencies so --ready skips it
- 2026-11-19T15:41:45Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4224.builder.md
- 2026-11-26T01:50:46Z batched into T-6728
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- Likeliest: in the "big tiers" workflow, child tasks of a parent (T-4219's tier) merge via the train (`plugin/lib/sampo/train.py`) onto a parent-specific integration branch instead of main. The parent task then closes and lands that integration branch onto main in a single train entry. Children neve…
- Narrower: only the landing target changes. Children's train entries get a `base`/target field pointing at the integration branch, and the existing "parent closes → lands" step is reused unchanged. Close/land semantics stay as they are.
- Lifecycle reading: C2 also covers creating and deleting the integration branch (on first child accept, and after the parent lands or is abandoned), and the parent's state transitions (children done → parent closable → parent lands once).
- Policy reading: this is mostly a gate/guard change in `plugin/lib/fmguard.py` and `fmhooks.py`, which block direct-to-main child lands and permit integration-branch lands. The train code stays largely as is.
Approaches:
- Extend `train.py` with a per-entry target branch resolved from the task's parent (task files under `.sampo/tasks/`). Children rebase and verify against the integration branch. The parent's entry merges integration into main once. Accept-path tests (`test_accept_batch.py`, `test_accept_check.py`, `t…
- Model the integration branch as a train "lane": the train keeps a queue per target. Children enter the parent's lane, and the parent's close enqueues one entry in the main lane. This is cleaner for restart and batching, but it changes queue state shape, which `test_accept_restart.py` and `fm replay…
- Keep the train untouched and drive it from the CLI layer (`plugin/lib/sampo/cli.py`, `fmcli.py`). On child accept, the CLI calls the train with an overridden base. Smallest diff, but target logic lives in the caller and can drift from the train's own checks.
- Treat the integration branch as a long-lived worktree maintained by the parent task, with children landing by plain fast-forward. This avoids train changes, but loses the train's batching and verification for child lands.
Failure modes:
- The base is resolved in some places but not others. For example, the child's verify/rebase uses the integration branch while the accept check or `fm doctor` still diffs against main. Children then falsely conflict or pass with the wrong baseline. This is visible in `train.py` and the accept-check t…
- The parent lands while the integration branch is stale relative to main (main moved during the tier). The single land then needs a rebase or merge the train doesn't expect. Alternatively it lands un-verified, since children were only checked against the old main.
- Restart or replay after a crash mid-tier: the train state records the target as "main" by default, or loses the parent-lane association. `test_accept_restart.py` and `fm replay` then re-land a child onto main or double-land the parent.
- Guards in `fmguard.py`/`fmhooks.py` still treat non-main targets as unauthorized, or a parent closing with open or abandoned children lands partial work. The `bench_hooks.py` run and `workflowlint.py` don't catch either, because they check the hook path and workflow lint rather than tier semantics.
## Dissent
- [x] rival reading: Lifecycle reading: C2 also covers creating and deleting the integration branch (on first child accept, and after the parent lands or is abandoned), and the parent's state transitions (children done → parent closable → parent lands once). — answered: adopted in part: creating big/<ID> is already C1's (big.branch makes it lazily from the build head or the ancestor's tip, big.py:649); C2 adds the end of its life: big close deletes the branch after …
- [x] rival reading: Policy reading: this is mostly a gate/guard change in `plugin/lib/fmguard.py` and `fmhooks.py`, which block direct-to-main child lands and permit integration-branch lands. The train code stays largely as is. — answered: rejected: fmguard.py and fmhooks.py hold no rule about big/ or integration branches (grep finds none), so there is no direct-to-main child land to unblock; children land through lanes and the train, …
- [x] rival approach: Model the integration branch as a train "lane": the train keeps a queue per target. Children enter the parent's lane, and the parent's close enqueues one entry in the main lane. This is cleaner for restart and batching, but it changes queue state shape, which `test_accept_restart.py` and `fm replay… — answered: rejected: the train keeps no persistent per-target queue (accept stamps accepted_at; the land picks lanes), so a queue per target would add state the restart tests pin; one train run per wave with a …
- [x] rival approach: Keep the train untouched and drive it from the CLI layer (`plugin/lib/sampo/cli.py`, `fmcli.py`). On child accept, the CLI calls the train with an overridden base. Smallest diff, but target logic lives in the caller and can drift from the train's own checks. — answered: rejected: the target logic would live in the caller and drift from the train's own checks, as the rival says; the parameter goes through train() and _run so the scratch tree, probes and bisect see th…
- [x] rival approach: Treat the integration branch as a long-lived worktree maintained by the parent task, with children landing by plain fast-forward. This avoids train changes, but loses the train's batching and verification for child lands. — answered: rejected: plain fast-forwards lose the train's merged-tree gate and its bisect, so a red combination would surface only at the parent's close with no lane named (criterion 3 asks for the lane)
