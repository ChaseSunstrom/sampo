---
id: T-4020
type: CLEAN
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-09T01:47:13Z
updated: 2026-11-09T04:51:12Z
base: 980336296966bf312809873c05726cbf6c800dbe
verified: strong
unproven: [meaning]
base_tree: e133b6f89949ef844e47a8ef4d118929c846a57e
lane_stop: merged 2026-11-09T04:48:14Z
lane_verified: 3803897d4545755a3175016ad8e60213343e3920
---
# Sampo's refusal and notice lines still start with 'fm:' (e.g. 'fm: sampo task finish…
## Raw request
> Sampo's refusal and notice lines still start with 'fm:' (e.g. 'fm: sampo task finish needs --audit', 'fm: running the lane's own plugin'), the old name, visible in the README demo's chat; they should say sampo:
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] Sampo's printed lines say sampo:, never fm: — verify with `python3 plugin/tests/run.py test_rename_aliases`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] failing test, then every printed fm: prefix says sampo: and the parsers read both
## Resume here
## Docs impact
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_rename_aliases.RenameAliases.test_sampo_prints_its_own_name_not_fm` → ✗ exit 1 · Ran 1 tests in 2.7s (1 jobs, 16 at a time; slowest: RenameAliases 0s; cpu 2.3 s) / FAILED (1 classes: test_rename_aliases.RenameAliases) [ran] [tree 473b67bb018f] [world 3c28630d6b] (2026-11-09T03:05:11Z)
- (step 1) `python3 plugin/tests/run.py test_rename_aliases test_execution test_verification test_task_bulk test_recall test_hooks test_train test_demo` → ✗ exit 1 · Ran 374 tests in 28.4s (194 jobs, 16 at a time; slowest: Approvals 10s, NoTaskGateMulti 10s, Recall 10s; cpu 172.3 s); 27 more green in the cache / FAILED (1 classes: test_rename_aliases.RenameAliases [ran] [tree 2384b24e00a4] [world 3c28630d6b] (2026-11-09T03:06:17Z)
- (step 1) `python3 plugin/tests/run.py test_rename_aliases test_execution test_verification test_task_bulk test_recall test_hooks test_train test_demo` → exit 0 · Ran 179 tests in 24.6s (151 jobs, 16 at a time; slowest: RenameAliases.test_nothing_but_the_shims_names_an_old_module 7s, NoTaskGateQueue 6s, SessionStart.test_budget_holds_with_large_queue 5s; cpu 96 [ran] [tree e7aa01b454fc] [world 3c28630d6b] (2026-11-09T03:07:02Z)
- `python3 plugin/tests/run.py test_rename_aliases.RenameAliases.test_sampo_prints_its_own_name_not_fm` → ✗ exit 1 · Ran 1 tests in 5.0s (1 jobs, 16 at a time; slowest: RenameAliases 0s; cpu 4.7 s) / FAILED (1 classes: test_rename_aliases.RenameAliases) (start tree + this task's tests) [ran] [tree e7aa01b454fc] [world 3c28630d6b] (2026-11-09T03:07:17Z)
- `python3 plugin/tests/run.py test_rename_aliases.RenameAliases.test_sampo_prints_its_own_name_not_fm` → exit 0 · Ran 0 tests in 3.4s (0 jobs, 16 at a time; slowest: ; cpu 3.1 s); 10 more green in the cache / OK [ran] [tree e7aa01b454fc] [world 3c28630d6b] (2026-11-09T03:07:17Z)
- (ac 1) `python3 plugin/tests/run.py test_rename_aliases` → exit 0 · Ran 0 tests in 4.0s (0 jobs, 16 at a time; slowest: ; cpu 3.5 s); 10 more green in the cache / OK [ran] [tree e7aa01b454fc] [world 3c28630d6b] (2026-11-09T03:07:43Z)
- (audit edge) `self: read every changed line: only print/write prefixes, one Next hint and one notification text changed; the four readers (train, demo, recall, hooks) strip either prefix; grep found no other reader in mods, hooks or the guard` → lines logged before this change (fm: …) still parse in the train, recall and hooks readers; test fixtures holding old fm: text stay valid input [tree e7aa01b454fc] (2026-11-09T03:07:43Z)
- (audit adversary) `self: read every changed line: only print/write prefixes, one Next hint and one notification text changed; the four readers (train, demo, recall, hooks) strip either prefix; grep found no other reader in mods, hooks or the guard` → a printed prefix only; no input parsing beyond widening four fixed-string strips, no exec or path change [tree e7aa01b454fc] (2026-11-09T03:07:43Z)
- (audit self) `self: read every changed line: only print/write prefixes, one Next hint and one notification text changed; the four readers (train, demo, recall, hooks) strip either prefix; grep found no other reader in mods, hooks or the guard` → no findings [tree e7aa01b454fc] (2026-11-09T03:07:43Z)
## Log
- 2026-11-09T01:47:13Z created
- 2026-11-09T03:04:00Z lane: ~/.claude/foreman.lanes/T-4020 on foreman/T-4020
- 2026-11-09T03:05:08Z planned: it has criteria and steps
- 2026-11-09T03:05:11Z start point recorded late (no focus had kept one): its diff starts at afbe9be
- 2026-11-09T03:07:29Z scope: every file printing the prefix (16 in plugin/lib/sampo), the four parsers that read it (train, demo, recall, hooks), and the five tests that assert it
- 2026-11-09T03:13:28Z done
- 2026-11-09T03:13:30Z committed 8d1caf1b1 (25 files)
- 2026-11-09T04:48:14Z merged foreman/T-4020 in merge train
- 2026-11-09T04:48:16Z lane removed: ~/.claude/foreman.lanes/T-4020
- 2026-11-09T04:51:12Z verified: the full suite is green on ce048ca6f, which contains 3803897d4
## Follow-ups captured
## Close fields
CHANGELOG: Sampo's refusals, warnings and notices now start with sampo: instead of the old fm: name, and a retry hint says Next: sampo …; the readers of those lines accept both (T-4020).
## Plan gaps
- failed first: step 1 failing test, then every printed fm: prefix says sampo: and the parsers read both
## Files touched
- plugin/lib/sampo/cli.py
- plugin/lib/sampo/demo.py
- plugin/lib/sampo/design.py
- plugin/lib/sampo/find.py
- plugin/lib/sampo/hooks.py
- plugin/lib/sampo/ideas.py
- plugin/lib/sampo/img.py
- plugin/lib/sampo/integrations.py
- plugin/lib/sampo/lanes.py
- plugin/lib/sampo/motion.py
- plugin/lib/sampo/night.py
- plugin/lib/sampo/playbooks.py
- plugin/lib/sampo/py.py
- plugin/lib/sampo/recall.py
- plugin/lib/sampo/research.py
- plugin/lib/sampo/roll.py
- plugin/lib/sampo/rune.py
- plugin/lib/sampo/sandbox.py
- plugin/lib/sampo/scene.py
- plugin/lib/sampo/train.py
- plugin/tests/test_execution.py
- plugin/tests/test_rename_aliases.py
- plugin/tests/test_task_bulk.py
- plugin/tests/test_verification.py
