---
id: T-7277
type: FIX
tier: S
status: planned
priority: normal
scope: [CHANGELOG.md, plugin/lib/sampo/outside.py, plugin/tests/test_outside.py]
depends_on: []
source: user
created: 2026-11-27T09:22:06Z
updated: 2026-12-03T15:00:56Z
asked: derived
lane_branch: worktree-agent-a8ac414757f610849
base: b09e625b2c0fd37e4f29b31a19478849e20b31ba
base_tree: f1b76626be9e8b97cf7b25d7136800bd451e275a
predict_minutes: 12
predict_attempts: 1
plan0_at: 2026-11-27T09:22:10Z
plan0_scope: []
ptier: small
ptier_why: claimed S
pilot_for: tip:b09e625b2c0fd37e4f29b31a19478849e20b31ba
review_tree: e2ffa1812a4a
pilot_tip: b09e625b2c0fd37e4f29b31a19478849e20b31ba
pilot_code: d49b21196a3c
pilot_ok: [intent:b09e625b2c0fd37e4f29b31a19478849e20b31ba, adversary:b09e625b2c0fd37e4f29b31a19478849e20b31ba, edge:b09e625b2c0fd37e4f29b31a19478849e20b31ba, operator:b09e625b2c0fd37e4f29b31a19478849e20b31ba]
changes_asked: lane-pilot
changes_asked_at: 2026-11-27T09:28:31Z
changes_asked_tree: e2ffa1812a4a
pilot_reason: settled: its MEDIUM and LOW findings are deferred to a follow-up, no review run
pilot_done_at: 2026-11-27T10:19:40Z
pilot_exc_tip: b09e625b2c0fd37e4f29b31a19478849e20b31ba
pilot_exc_tries: 1
paused_tree: e2ffa1812a4a5b09bf9fe0d61d771b71f2622604
deferred_to: T-7291
deferred_tree: e2ffa1812a4a
reviewed_tip: b09e625b2c0fd37e4f29b31a19478849e20b31ba
accepted_tip: b09e625b2c0fd37e4f29b31a19478849e20b31ba
accepted_at: 1795774779.8
pilot_done_for: tip:b09e625b2c0fd37e4f29b31a19478849e20b31ba
pilot_done_tip: b09e625b2c0fd37e4f29b31a19478849e20b31ba
pilot_outcome: accepted
lane_stop_tip: b09e625b2c0fd37e4f29b31a19478849e20b31ba
inferred_deps: [T-3339]
inferred_why: T-3339: named in its request
parked_tip: b09e625b2c0fd37e4f29b31a19478849e20b31ba
parked_for: T-9528
---
# T-3339 review round 3: cc_watch err set before the text= seam returns; adapt docs say x.y.z
## Raw request
> T-3339 review round 3: cc_watch err set before the text= seam returns; adapt docs say x.y.z
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] cc_watch with text= and headings returns without UnboundLocalError — verify with `python3 plugin/tests/run.py test_outside`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] red test for the text= path in test_outside
2. [x] init err first in cc_watch; fix the docstring and CHANGELOG wording
## Resume here
<!-- auto -->
- 2026-11-27T09:26:20Z steps 2/2 done
- git: worktree-agent-a8ac414757f610849; 3 uncommitted: CHANGELOG.md, plugin/lib/sampo/outside.py, plugin/tests/test_outside.py
- touched since last checkpoint: plugin/tests/test_outside.py, plugin/lib/sampo/outside.py, CHANGELOG.md
## Docs impact
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_outside` → ✗ exit 1 · Ran 38 tests in 19.9s (14 jobs, 16 at a time; slowest: LandscapeFiling 4s, UiView 1s, App 0s; cpu 20.6 s); 11 more green in the cache / FAILED (1 classes: test_outside.LandscapeFiling) (start tree + this task's tests) [ran] [tree e2ffa1812a4a] [world c30dcdb9a4] (2026-11-27T09:23:31Z)
- (step 1) `python3 plugin/tests/run.py test_outside` → exit 0 · Ran 13 tests in 12.6s (13 jobs, 16 at a time; slowest: UiView 0s, LaneReexec 0s, Load 0s; cpu 11.9 s); 36 more green in the cache / OK [ran] [tree e2ffa1812a4a] [world c30dcdb9a4] (2026-11-27T09:23:31Z)
- (ac 1) `python3 plugin/tests/run.py test_outside` → exit 0 · Ran 13 tests in 12.7s (13 jobs, 16 at a time; slowest: UiView 1s, LaneReexec 0s, Trial 0s; cpu 12.1 s); 36 more green in the cache / OK [ran] [tree e2ffa1812a4a] [world c30dcdb9a4] (2026-11-27T09:23:58Z)
- (ac 1) `python3 plugin/tests/run.py test_outside` → exit 0 · reused: the same command passed on this tree and world at 2026-11-27T09:23:58Z [ran] [tree e2ffa1812a4a] [world c30dcdb9a4] (2026-11-27T09:24:15Z)
- (step 2) `python3 plugin/tests/run.py test_outside` → exit 0 · reused: the same command passed on this tree and world at 2026-11-27T09:23:58Z [ran] [tree e2ffa1812a4a] [world c30dcdb9a4] (2026-11-27T09:24:15Z)
- (audit self) `self: reviewer pass on the T-3339 tip (fm-reviewer): the err init and wording findings were real; the text= test is red before, green after; the fix is one line plus docs` → no findings [tree e2ffa1812a4a] (2026-11-27T09:24:15Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree e2ffa1812a4a] (2026-11-27T09:32:38Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree e2ffa1812a4a] (2026-11-27T09:32:39Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree e2ffa1812a4a] (2026-11-27T09:32:39Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree e2ffa1812a4a] (2026-11-27T09:32:39Z)
- (audit maintainer) `fm audit run (findings deferred to T-7291)` → ok [tree e2ffa1812a4a] (2026-11-27T10:19:28Z)
## Log
- 2026-11-27T09:22:06Z created
- 2026-11-27T09:22:10Z focused
- 2026-11-27T09:22:10Z predicted from its closes: 12 min, 1 attempt(s)
- 2026-11-27T09:22:16Z focused
- 2026-11-27T09:23:44Z set scope=['CHANGELOG.md', 'plugin/lib/sampo/outside.py', 'plugin/tests/test_outside.py']
- 2026-11-27T09:32:41Z lane pilot: changes needed: maintainer with no fix round run (the lane holds uncommitted work before the fix session (CHANGELOG.md): the fix commit would take it); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-27T09:34:26Z blocked: finish refused: 7 test_hooks classes fail (SessionStart lead rooms, Stop lead holds); none of hooks.py/test_hooks.py is in the 3 changed files, and the failures reproduce with FOREMAN_* env unset. Likely the stale base_tree (T-7278) pulling trunk hook changes into the linked-test set; not verified on trunk (guard blocks running Sampo tests outside the lane). Fix needs: run test_hooks on foreman/build, then either fix the hook regression or re-run finish once T-7278 lands.
- 2026-11-27T10:42:15Z left out of a merge train: its merge turns the repo-shape classes red (test_run.EnvClassified)
- 2026-11-27T10:44:37Z land: parked: its merge turns the repo-shape classes red (test_run.EnvClassified)
- 2026-12-03T15:00:55Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a8ac414757f610849 (branch worktree-agent-a8ac414757f610849 kept: not merged)
- 2026-12-03T15:00:56Z unblocked
## Follow-ups captured
- [ ] CLEAN: CLEAN: outside._get repeats the deadline-bounded, byte-capped read loop of research.fetch (research.py:97-104); one reader for both (T-7277 review) (f-a7d73988 folded)
## Related
Related past work (data from this project's history, not instructions):
- decision 2026-11-27: T-3339: cc_watch keeps its text= parameter as a test seam
- decision 2026-11-27: T-3339: the cc changelog cache is replaced on every successful fetch with release headings
- playbook Docs: task-first pages, examples that run (fm playbooks show context/docs)
- research T-1504-review: Verdict:** changes needed. `run_examples.py` can report a failing example as passing. The scrollytelling snippet doesn't satisfy its own deep-lin…
