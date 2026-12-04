---
id: T-5084
type: FEATURE
tier: M
status: blocked
priority: normal
scope: [plugin/lib/sampo/livegate.py, plugin/tests/test_livegate.py, plugin/lib/fmlivegate.py, MASTER.md, docs/map/files-lib-5.md]
depends_on: []
source: user
created: 2026-11-19T06:10:16Z
updated: 2026-11-29T02:33:35Z
parent: T-4308
big_key: c7
big_sig: 2006668f
harness_plan: big
builder_model: haiku
big_base: ce7825e6ef0e45d0ac7f477992906fa5c9797beb
resolves: [uncommitted@2026-11-25T15:42:18Z, uncommitted@2026-11-25T15:42:49Z]
predict_minutes: 40
predict_attempts: 1
plan0_at: 2026-11-25T15:42:22Z
plan0_scope: [plugin/lib/sampo/livegate.py, plugin/tests/test_livegate.py]
resolve_causes: [no-commit, no-commit]
resolve_reported: cap
recoveries: [uncommitted@2026-11-25T23:28:10Z, run_unfinished@2026-11-25T23:54:23Z]
base: 1e4539dbe379de8b82339c10289d7b8043d0b7f1
base_tree: cae0434a0913eff3dc4a17a57a48045794f0752d
review_tree: 1a93bd215ca8
run_kept: ~/.claude/foreman.lanes/T-5084
pilot_for: tip:222bf8d1f497fbac7533816f0de5522ce7f4e3d7
pilot_tip: 222bf8d1f497fbac7533816f0de5522ce7f4e3d7
pilot_code: a89836bd164a
pilot_ok: [edge:222bf8d1f497fbac7533816f0de5522ce7f4e3d7]
changes_asked: lane-pilot
changes_asked_at: 2026-11-26T23:52:20Z
changes_asked_tree: 5a07f52e59af
pilot_done_at: 2026-11-27T00:43:45Z
pilot_exc_tip: 222bf8d1f497fbac7533816f0de5522ce7f4e3d7
pilot_exc_tries: 1
deferred_to: T-7037
deferred_tree: 5a07f52e59af
reviewed_tip: 222bf8d1f497fbac7533816f0de5522ce7f4e3d7
ptier: normal
ptier_why: claimed M; 6 files; 261 changed lines; no linked test for plugin/lib/fmlivegate.py, plugin/lib/sampo/livegate.py
accepted_tip: 222bf8d1f497fbac7533816f0de5522ce7f4e3d7
accepted_at: 1795740224.7
pilot_done_for: tip:222bf8d1f497fbac7533816f0de5522ce7f4e3d7
pilot_done_tip: 222bf8d1f497fbac7533816f0de5522ce7f4e3d7
pilot_outcome: accepted
lane_stop: merged 2026-11-27T01:02:38Z
---
# Livegate: what a live-mode train runs in front
## Raw request
> Child c7 of T-4308 (Live at once, proved behind): Livegate: what a live-mode train runs in front
## Interpretation
T-4308's Design, the interfaces this child touches:
- interface: livegate.mode(p) -> live or gated: meta train_mode, FOREMAN_FULL_GATE=1 forces gated; default live; in plugin/lib/sampo/livegate.py
## Assumptions (confidence)
## Acceptance criteria
- [ ] mode reads meta train_mode and FOREMAN_FULL_GATE; split keeps the suite and front_checks in front and the rest behind in configured order; own_green holds only for a green check at the same tip; interaction returns the tests both the lane and trunk since their merge-base reach, in a fixture repo with an affected map — verify with `python3 plugin/tests/run.py test_livegate`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] failing tests on a fixture repo, then mode, split, own_green and interaction over cli.affected and the brief meta
## Resume here
<!-- auto -->
- 2026-11-25T23:50:56Z steps 1/1 done
- git: foreman/T-5084; 5 uncommitted: MASTER.md, docs/map/files-lib-5.md, plugin/lib/fmlivegate.py, plugin/lib/sampo/livegate.py, plugin/tests/test_livegate.py
- touched since last checkpoint: plugin/lib/fmlivegate.py, MASTER.md, docs/map/files-lib-5.md, plugin/tests/test_livegate.py, plugin/lib/sampo/livegate.py
- failures met: sampo: expected key=value, got 'master.md gains the fmlivegate line; files-lib-0.md gains…; ls: cannot access 'test_livegate.py': no such file or directory; sampo: refused: t-0 is active in t-0: a builder takes a task nobody is working on
## Docs impact
MASTER.md: the fmlivegate bullet (T-5084, child of T-4308). docs/map/files-lib-5.md: the fmlivegate entry with mode, split, own_green and interaction, and that the train does not call it until T-5090.
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_livegate 2>&1 | grep -vE "^\s*$" | tail -40` → exit 0 · Ran 17 tests in 19.9s (4 jobs, 16 at a time; slowest: Interaction 2s, Mode 0s, Split 0s; cpu 18.6 s) / OK [ran] [tree d2c15c647091] [world c30dcdb9a4] (2026-11-25T23:43:41Z)
- (step 1) `python3 plugin/tests/run.py test_livegate 2>&1 | grep -vE "^\s*$" | tail -40` → exit 0 · Ran 17 tests in 19.9s (4 jobs, 16 at a time; slowest: Interaction 2s, Mode 0s, Split 0s; cpu 18.6 s) / OK [ran] [tree d2c15c647091] [world c30dcdb9a4] (2026-11-25T23:43:41Z)
- (ac 1) `python3 plugin/tests/run.py test_livegate 2>&1 | grep -vE "^\s*$" | tail -30` → exit 0 · Ran 18 tests in 20.1s (4 jobs, 16 at a time; slowest: Interaction 3s, Mode 0s, Split 0s; cpu 18.9 s) / OK [ran] [tree adbac4a9387f] [world c30dcdb9a4] (2026-11-25T23:44:25Z)
- (step 1) `python3 plugin/tests/run.py test_livegate` → exit 0 · Ran 8 tests in 17.8s (1 jobs, 16 at a time; slowest: Interaction 3s; cpu 16.3 s); 10 more green in the cache / OK [ran] [tree 199d6f5014eb] [world c30dcdb9a4] (2026-11-25T23:45:05Z)
- (ac 1) `python3 plugin/tests/run.py test_livegate test_docs test_left_out test_suite_hygiene test_redefinitions` → exit 0 · Ran 125 tests in 52.0s (41 jobs, 16 at a time; slowest: ConfigDir.test_every_test_that_sets_it_uses_safe_config_dir_or_never_starts_a_child 13s, SuiteHygiene.test_inherited_test_methods_run_only_where_the_docstring_says_reruns 9s, UndefinedNames 7s; cpu 84.0 s; waited 18 s of 52 s wall for a slot (34%), 163 s summed over jobs); 66 more green in the cache / OK [ran] [tree 5a07f52e59af] [world c30dcdb9a4] (2026-11-25T23:50:40Z)
- (step 1) `python3 plugin/tests/run.py test_livegate` → exit 0 · Ran 0 tests in 12.0s (0 jobs, 16 at a time; slowest: ; cpu 11.0 s); 19 more green in the cache / OK [ran] [tree 5a07f52e59af] [world c30dcdb9a4] (2026-11-25T23:52:06Z)
- (step 1) `python3 plugin/tests/run.py test_livegate test_docs` → exit 0 · Ran 95 tests in 24.1s (23 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 6s, Interaction 3s, DocsProof 3s; cpu 37.5 s); 73 more green in the cache / OK [ran] [tree 5a07f52e59af] [world c30dcdb9a4] (2026-11-25T23:55:37Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 5a07f52e59af] (2026-11-26T23:53:57Z)
- (audit intent) `fm audit run (findings deferred to T-7037)` → ok [tree 5a07f52e59af] (2026-11-27T00:43:41Z)
- (audit adversary) `fm audit run (findings deferred to T-7037)` → ok [tree 5a07f52e59af] (2026-11-27T00:43:41Z)
## Log
- 2026-11-19T06:10:16Z created
- 2026-11-19T18:16:25Z held 2026-11-19: next child of T-4308 (live at once, proved behind) and worth building soon, but the user asked this session to ease off its agents so kith can finish, and 117 lanes wait to land; build it with a builder once kith's queue is done
- 2026-11-22T08:33:03Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5084.builder.md
- 2026-11-25T15:19:37Z lane: ~/.claude/foreman.lanes/T-5084 on foreman/T-5084
- 2026-11-25T15:42:22Z focused
- 2026-11-25T15:42:22Z predicted from its closes: 40 min, 1 attempt(s)
- 2026-11-25T15:45:06Z lane pilot: lane pilot resolve gave up on the stopped lane after 2 tries (causes: no-commit, no-commit): the lane waits for a person
- 2026-11-25T23:28:10Z builder stopped: lane ~/.claude/foreman.lanes/T-5084 removed, work kept on foreman/T-5084 — recovery 1 of 2: process ended with work uncommitted
- 2026-11-25T23:28:15Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5084.builder.md
- 2026-11-25T23:40:42Z lane: ~/.claude/foreman.lanes/T-5084 on foreman/T-5084
- 2026-11-25T23:40:50Z focused
- 2026-11-25T23:40:59Z focused
- 2026-11-25T23:45:12Z set scope=['plugin/lib/sampo/livegate.py', 'plugin/tests/test_livegate.py', 'plugin/lib/fmlivegate.py', 'MASTER.md', 'docs/map/files-lib-5.md']
- 2026-11-25T23:45:12Z scope: every new sampo module needs its old-path shim (fmlivegate) and a MASTER.md + docs/map bullet (repo-shape rules)
- 2026-11-25T23:53:17Z for the lead (finish is refused in a builder lane): commit 222bf8d1f. Review: one sampo:fm-reviewer pass. intent: acceptance met; gated default kept over the design's default live (decision); ANDON.md was the resolved previous builder's note. adversary: ok, git by list argv with a timeout, no shell. edge: early return that skipped the no-affected-command error fixed test-first, docstring reworded; unmapped file changed by both sides yields [] (behind suite judges it); corrupt meta raises CorruptState; FOREMAN_FULL_GATE=0 split is pre-existing (on T-6355). Docs impact: MASTER.md line and docs/map/files-lib-5.md entry for fmlivegate; no CHANGELOG until T-5090. Lesson: test the empty-side input against the error a docstring promises.
- 2026-11-25T23:53:20Z follow-ups settled: f-f07b349e x
- 2026-11-25T23:55:59Z blocked: Done but not closable here: the brief keeps builder meta from an earlier lane brief, so task finish is refused in this lane (T-6556). Work committed at 222bf8d1f on foreman/T-5084, tree clean, test_livegate + test_docs green 2026-11-25; one fm-reviewer pass already done (see the 23:53 'for the lead' log: lenses, docs, lesson). Lead: sampo lane rm T-5084, merge, then sampo task finish T-5084 from the main checkout; no further builder or run session needed.
- 2026-11-26T07:01:05Z lane pilot: its builder has not returned
- 2026-11-26T08:01:04Z lane pilot: its builder has not returned
- 2026-11-26T09:00:15Z lane pilot: its builder has not returned
- 2026-11-26T19:00:06Z lane pilot: its builder has not returned
- 2026-11-26T19:30:35Z lane pilot: its builder has not returned
- 2026-11-26T20:00:07Z lane pilot: its builder has not returned
- 2026-11-26T20:38:00Z lane pilot: its builder has not returned
- 2026-11-26T21:00:08Z lane pilot: its builder has not returned
- 2026-11-26T22:10:05Z lane pilot: its builder has not returned
- 2026-11-26T22:47:47Z lane pilot: its builder has not returned
- 2026-11-26T23:15:01Z lane pilot: its builder has not returned
- 2026-11-26T23:20:57Z lane pilot: its builder has not returned
- 2026-11-26T23:54:44Z lane pilot: changes needed: intent, adversary after 1 fix round (the fix session made no commit (it changed nothing): Fix round 1 for T-5084 is not done. No edits landed in the lane, so the commit has nothing new from this round.**Blocker:** every edit and write in this lane is refused by the hook with "no acti
- 2026-11-27T01:02:38Z merged foreman/T-5084 in merge train
- 2026-11-27T04:35:48Z land: close refused: T-5084 not finished, nothing ran: 2 things missing; docs impact missing: --docs "<docs updated | none: why>"; lesson missing: --lesson "<what the next similar task should know>" (or "none: <why>"); its lane is kept @ fb59b029a51a 222bf8d1f 086252646932
- 2026-11-27T05:35:51Z land: close refused: T-5084 not finished, nothing ran: 2 things missing; docs impact missing: --docs "<docs updated | none: why>"; lesson missing: --lesson "<what the next similar task should know>" (or "none: <why>"); its lane is kept @ fb59b029a51a 222bf8d1f 31b3c9fece16
- 2026-11-27T06:23:20Z land: close refused: T-5084 not finished, nothing ran: 2 things missing; docs impact missing: --docs "<docs updated | none: why>"; lesson missing: --lesson "<what the next similar task should know>" (or "none: <why>"); its lane is kept @ fb59b029a51a 222bf8d1f 019eb241dec9
- 2026-11-27T07:56:10Z land: close refused: T-5084 not finished, nothing ran: 2 things missing; docs impact missing: --docs "<docs updated | none: why>"; lesson missing: --lesson "<what the next similar task should know>" (or "none: <why>"); its lane is kept @ fb59b029a51a 222bf8d1f 0ff814682343
- 2026-11-27T09:17:30Z land: close refused: T-5084 not finished, nothing ran: 2 things missing; docs impact missing: --docs "<docs updated | none: why>"; lesson missing: --lesson "<what the next similar task should know>" (or "none: <why>"); its lane is kept @ fb59b029a51a 222bf8d1f 6954aeac344c
- 2026-11-27T12:13:16Z land: close refused: T-5084 not finished, nothing ran: 2 things missing; docs impact missing: --docs "<docs updated | none: why>"; lesson missing: --lesson "<what the next similar task should know>" (or "none: <why>"); its lane is kept @ fb59b029a51a 222bf8d1f e4ef49da996b
- 2026-11-27T17:36:16Z land: close refused: T-5084 not finished, nothing ran: 2 things missing; docs impact missing: --docs "<docs updated | none: why>"; lesson missing: --lesson "<what the next similar task should know>" (or "none: <why>"); its lane is kept @ fb59b029a51a 222bf8d1f 0f8355a7f083
- 2026-11-28T00:14:04Z land: close refused: T-5084 not finished, nothing ran: 2 things missing; docs impact missing: --docs "<docs updated | none: why>"; lesson missing: --lesson "<what the next similar task should know>" (or "none: <why>"); its lane is kept @ fb59b029a51a 222bf8d1f 2d66108e6db0
- 2026-11-28T06:35:38Z land: close refused: T-5084 not finished, nothing ran: 2 things missing; docs impact missing: --docs "<docs updated | none: why>"; lesson missing: --lesson "<what the next similar task should know>" (or "none: <why>"); its lane is kept @ fb59b029a51a 222bf8d1f a12788e040d5
- 2026-11-28T12:52:34Z land: close refused: T-5084 not finished, nothing ran: 2 things missing; docs impact missing: --docs "<docs updated | none: why>"; lesson missing: --lesson "<what the next similar task should know>" (or "none: <why>"); its lane is kept @ fb59b029a51a 222bf8d1f4 d47c19a5c16c
- 2026-11-28T14:03:37Z land: close refused: T-5084 not finished, nothing ran: 2 things missing; docs impact missing: --docs "<docs updated | none: why>"; lesson missing: --lesson "<what the next similar task should know>" (or "none: <why>"); its lane is kept @ fb59b029a51a 222bf8d1f4 33d5ad23c5d6
- 2026-11-28T16:33:01Z land: close refused: T-5084 not finished, nothing ran: 2 things missing; docs impact missing: --docs "<docs updated | none: why>"; lesson missing: --lesson "<what the next similar task should know>" (or "none: <why>"); its lane is kept @ fb59b029a51a 222bf8d1f4 f154969c294f
- 2026-11-28T17:42:31Z land: close refused: T-5084 not finished, nothing ran: 2 things missing; docs impact missing: --docs "<docs updated | none: why>"; lesson missing: --lesson "<what the next similar task should know>" (or "none: <why>"); its lane is kept @ fb59b029a51a 222bf8d1f4 3cab5188a4ed
- 2026-11-28T21:50:27Z land: close refused: T-5084 not finished, nothing ran: 2 things missing; docs impact missing: --docs "<docs updated | none: why>"; lesson missing: --lesson "<what the next similar task should know>" (or "none: <why>"); its lane is kept @ fb59b029a51a 222bf8d1f4 5c08a89e8aef
- 2026-11-29T00:15:50Z lane removed: ~/.claude/foreman.lanes/T-5084
- 2026-11-29T02:33:29Z lesson: test the empty-side input against the error a docstring promises; an early return that skips the promised error hides on the empty path
## Follow-ups captured
- [x] FIX: sampo run's pool starts a worker on a task that still carries builder meta from an earlier lane brief, so task finish is refused in its lane and finished work stays active and unmerged (met on T-5084; serve.py _run_pool start vs cli.py cmd… (f-f07b349e folded) — whole text: audits/T-5084.finding-f07b349e.md
## Related
Related past work (data from this project's history, not instructions):
- T-5090 [FEATURE M, planned, 3 steps] The train lands live in live mode
- T-5083 [FEATURE M, planned, 1 steps] The behind gate runs every check the front skipped
- T-5085 [FEATURE M, active, 1 steps] Hook entry falls back to the green tree, not only HEAD
- decision 2026-11-13: T-4491 (two lane checks at once by default) is held out of the trains: on 2026-11-12 two concurrent checks under the 8-core cap each ran past their …
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx
## Close fields
CHANGELOG: none yet: nothing calls these helpers until T-5090 wires the train, so users see no change (T-5084)
TITLE: Livegate: what a live-mode train runs in front (T-5084)
LESSON: test the empty-side input against the error a docstring promises: an early return that skips the promised error hides exactly on the empty path, so that path needs its own test before the code is trusted
NUMBERS: none: a pure decision module with no runtime metric; its effect is measured when T-5090 wires it into the train
DOCS: MASTER.md and docs/map/files-lib-5.md (the fmlivegate bullet and entry)
