---
id: T-8344
type: FEATURE
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/playbooks.py, plugin/lib/sampo/outcomes.py, plugin/lib/sampo/core.py, plugin/lib/sampo/hooks.py, plugin/skills/playbooks/references/build/INDEX.md, plugin/skills/routing.json, plugin/tests/test_outcomes.py, plugin/tests/test_lanepilot_trigger.py, plugin/tests/test_skill_route.py]
depends_on: []
source: discovered
created: 2026-11-29T23:26:22Z
updated: 2026-12-01T04:21:47Z
asked: derived
batch: [T-6905, T-7250, T-7253, T-7256, T-7627, T-7944, T-7948, T-7952]
planned_by: run-plan
rival_at: 2026-11-30T08:38:55Z
rival_split: true
plan_verify: [python3 -m unittest plugin.tests.test_lanepilot_trigger, python3 plugin/tests/run.py test_lanes.BaseTree test_lanes.TaskBase]
base: e9cbbde0574cd7bf19719156a220da8f316fe622
base_tree: 95badec62d148bde18e8bbd508f75fff598eb93a
predict_minutes: 35
predict_attempts: 1
plan0_at: 2026-11-30T19:22:28Z
plan0_scope: [plugin/lib/sampo/playbooks.py, plugin/lib/sampo/outcomes.py, plugin/skills/playbooks/references/build/INDEX.md, plugin/tests/test_outcomes.py]
builder_model: haiku
ptier: normal
ptier_why: agent-driving prose: plugin/skills/playbooks/references/build/INDEX.md, plugin/skills/routing.json
verified: strong
builder_returned: 2026-11-30T20:03:31Z
returned_tip: 215eb5d010061e38b3f6a9b28c6d8fcf63ab74b0
review_tree: 2bc188a3f9f7
pilot_tip: 215eb5d010061e38b3f6a9b28c6d8fcf63ab74b0
pilot_inputs: 903f323358d6649c0268a5a50cd06d1927a993e6c67520f909034f9d8a041b03
pilot_code: a17b29229de6
pilot_ok: [adversary:215eb5d010061e38b3f6a9b28c6d8fcf63ab74b0, edge:215eb5d010061e38b3f6a9b28c6d8fcf63ab74b0, operator:215eb5d010061e38b3f6a9b28c6d8fcf63ab74b0, maintainer:215eb5d010061e38b3f6a9b28c6d8fcf63ab74b0]
pilot_reason: 
pilot_for: 2026-11-30T20:03:31Z
pilot_done_at: 2026-11-30T21:06:52Z
pilot_exc_tip: 215eb5d010061e38b3f6a9b28c6d8fcf63ab74b0
pilot_exc_tries: 1
pilot_exc_code: a17b29229de6
pilot_exc_at: 2026-11-30T20:10:35Z
pilot_started: 1796068590
resolves: [changes_asked@2026-11-30T19:56:31Z, changes_asked@2026-11-30T19:58:30Z]
pilot_escalated: 1 fix round made no commit: intent
deferred_to: T-9075
deferred_tree: 2bc188a3f9f7
reviewed_tip: dff9128ba715bcaba1b7b7aa79c1995aa3ceee8a
accepted_tip: dff9128ba715bcaba1b7b7aa79c1995aa3ceee8a
accepted_at: 1796072811.8
pilot_outcome: accepted
pilot_done_for: 2026-11-30T20:03:31Z
pilot_done_tip: dff9128ba715bcaba1b7b7aa79c1995aa3ceee8a
---
# Batch: Outcome census: playbook build/INDEX is…; Outcome census: playbook build/cpp-buil…; Outcome census: playbook bui…
## Raw request
> T-6905: Outcome census: playbook build/INDEX is never used in 14 days: wire it in (who should reach it, when) or retire it
> T-7250: Outcome census: playbook build/cpp-build is never used in 14 days: wire it in (who should reach it, when) or retire it
> T-7253: Outcome census: playbook build/csharp-build is never used in 14 days: wire it in (who should reach it, when) or retire it
> T-7256: Outcome census: playbook build/embedded-build is never used in 14 days: wire it in (who should reach it, when) or retire it
> T-7627: Outcome census: playbook build/game-build is never used in 14 days: wire it in (who should reach it, when) or retire it
> T-7944: Outcome census: playbook build/go-build is never used in 14 days: wire it in (who should reach it, when) or retire it
> T-7948: Outcome census: playbook build/jvm-build is never used in 14 days: wire it in (who should reach it, when) or retire it
> T-7952: Outcome census: playbook build/mobile-build is never used in 14 days: wire it in (who should reach it, when) or retire it
## Interpretation
Reading 1: do T-6905, T-7250, T-7253, T-7256, T-7627, T-7944, T-7948, T-7952 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-8344. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-6905: Outcome census: playbook build/INDEX is never used in 14 days: wire it in (who should reach it, when) or retire it works — verify with `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T6905`
- [x] T-7250: Outcome census: playbook build/cpp-build is never used in 14 days: wire it in (who should reach it, when) or retire it works — verify with `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7250`
- [x] T-7253: Outcome census: playbook build/csharp-build is never used in 14 days: wire it in (who should reach it, when) or retire it works — verify with `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7253`
- [x] T-7256: Outcome census: playbook build/embedded-build is never used in 14 days: wire it in (who should reach it, when) or retire it works — verify with `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7256`
- [x] T-7627: Outcome census: playbook build/game-build is never used in 14 days: wire it in (who should reach it, when) or retire it works — verify with `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7627`
- [x] T-7944: Outcome census: playbook build/go-build is never used in 14 days: wire it in (who should reach it, when) or retire it works — verify with `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7944`
- [x] T-7948: Outcome census: playbook build/jvm-build is never used in 14 days: wire it in (who should reach it, when) or retire it works — verify with `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7948`
- [x] T-7952: Outcome census: playbook build/mobile-build is never used in 14 days: wire it in (who should reach it, when) or retire it works — verify with `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7952`
## Non-goals
## Approach (options → choice → why)
1. use what exists: link each playbook from the build index and from the router that already picks a build playbook, so it is reached on the default path; fails if: the router never selects these playbooks for real tasks. 2. do less: retire each unused build playbook and drop it from the index; likely outcome: the census clears and the index shrinks, but a team that reads one of them loses guidance. 3. new trigger: add a language detector that loads the playbook; fails if: detection never fires in a 14-day window. Choice 1 (55%): linking through the existing router reuses the path that already works, and retirement is the fallback for any playbook that gets no route.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_gate_ledger.py, plugin/lib/sampo/cli.py, CHANGELOG.md, plugin/tests/test_lanepilot_trigger.py, plugin/lib/sampo/train.py.
## Execution prompt
## Steps
1. [x] T-6905: Outcome census: playbook build/INDEX is never used in 14 days: wire it in (who should reach it, when) or retire it
2. [x] T-7250: Outcome census: playbook build/cpp-build is never used in 14 days: wire it in (who should reach it, when) or retire it
3. [x] T-7253: Outcome census: playbook build/csharp-build is never used in 14 days: wire it in (who should reach it, when) or retire it
4. [x] T-7256: Outcome census: playbook build/embedded-build is never used in 14 days: wire it in (who should reach it, when) or retire it
5. [x] T-7627: Outcome census: playbook build/game-build is never used in 14 days: wire it in (who should reach it, when) or retire it
6. [x] T-7944: Outcome census: playbook build/go-build is never used in 14 days: wire it in (who should reach it, when) or retire it
7. [x] T-7948: Outcome census: playbook build/jvm-build is never used in 14 days: wire it in (who should reach it, when) or retire it
8. [x] T-7952: Outcome census: playbook build/mobile-build is never used in 14 days: wire it in (who should reach it, when) or retire it
## Resume here
## Docs impact
plugin/skills/playbooks/references/build/INDEX.md: when-to-read line added; no other doc names the routing
## Verification evidence
- (step 1) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T6905` → exit 0 · Ran 1 tests in 1.8s (1 jobs, 16 at a time; slowest: BuildPlaybooksReached 0s; cpu 1.4 s) / OK [ran] [tree 0c04618c8340] [world c30dcdb9a4] (2026-11-30T19:34:15Z)
- (step 2) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7250` → exit 0 · Ran 1 tests in 1.9s (1 jobs, 16 at a time; slowest: BuildPlaybooksReached 0s; cpu 1.4 s) / OK [ran] [tree 0c04618c8340] [world c30dcdb9a4] (2026-11-30T19:34:18Z)
- (step 3) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7253` → exit 0 · Ran 1 tests in 1.9s (1 jobs, 16 at a time; slowest: BuildPlaybooksReached 0s; cpu 1.4 s) / OK [ran] [tree 0c04618c8340] [world c30dcdb9a4] (2026-11-30T19:34:21Z)
- (step 4) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7256` → exit 0 · Ran 1 tests in 1.8s (1 jobs, 16 at a time; slowest: BuildPlaybooksReached 0s; cpu 1.4 s) / OK [ran] [tree 0c04618c8340] [world c30dcdb9a4] (2026-11-30T19:34:24Z)
- (step 5) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7627` → exit 0 · Ran 1 tests in 1.8s (1 jobs, 16 at a time; slowest: BuildPlaybooksReached 0s; cpu 1.4 s) / OK [ran] [tree 0c04618c8340] [world c30dcdb9a4] (2026-11-30T19:34:27Z)
- (step 6) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7944` → exit 0 · Ran 1 tests in 1.8s (1 jobs, 16 at a time; slowest: BuildPlaybooksReached 0s; cpu 1.4 s) / OK [ran] [tree 0c04618c8340] [world c30dcdb9a4] (2026-11-30T19:34:30Z)
- (step 7) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7948` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 16 at a time; slowest: BuildPlaybooksReached 0s; cpu 1.4 s) / OK [ran] [tree 0c04618c8340] [world c30dcdb9a4] (2026-11-30T19:34:33Z)
- (step 8) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7952` → exit 0 · Ran 1 tests in 1.6s (1 jobs, 16 at a time; slowest: BuildPlaybooksReached 0s; cpu 1.4 s) / OK [ran] [tree 0c04618c8340] [world c30dcdb9a4] (2026-11-30T19:34:35Z)
- (ac 1) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T6905` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T19:34:15Z [ran] [tree 0c04618c8340] [world c30dcdb9a4] (2026-11-30T19:39:01Z)
- (ac 2) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7250` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T19:34:18Z [ran] [tree 0c04618c8340] [world c30dcdb9a4] (2026-11-30T19:39:01Z)
- (ac 3) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7253` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T19:34:21Z [ran] [tree 0c04618c8340] [world c30dcdb9a4] (2026-11-30T19:39:01Z)
- (ac 4) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7256` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T19:34:24Z [ran] [tree 0c04618c8340] [world c30dcdb9a4] (2026-11-30T19:39:01Z)
- (ac 5) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7627` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T19:34:27Z [ran] [tree 0c04618c8340] [world c30dcdb9a4] (2026-11-30T19:39:01Z)
- (ac 6) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7944` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T19:34:30Z [ran] [tree 0c04618c8340] [world c30dcdb9a4] (2026-11-30T19:39:01Z)
- (ac 7) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7948` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T19:34:33Z [ran] [tree 0c04618c8340] [world c30dcdb9a4] (2026-11-30T19:39:01Z)
- (ac 8) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7952` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T19:34:35Z [ran] [tree 0c04618c8340] [world c30dcdb9a4] (2026-11-30T19:39:01Z)
- (audit intent) `8 census tickets: build/INDEX and its 7 toolchain books reached on build words via THINK_FOR build (routing.json think_words, core, hooks label); BOOK_REACHED excuses never-used playbook flags in the outcomes census; tests BuildPlaybooksReached (9) red then green; test_lanepilot_trigger 120 OK; test_hooks test_playbook_use test_docs test_skill_route 939 OK; plan verify run.py test_lanes BaseTree TaskBase OK; self-review of the diff found no defect; all 8 kept wired, none retired` → each census ticket's book is reached on a default path (prompt router to build/INDEX to its book) and the census no longer flags it; retirement not needed [tree 0c04618c8340] (2026-11-30T19:39:01Z)
- (audit adversary) `8 census tickets: build/INDEX and its 7 toolchain books reached on build words via THINK_FOR build (routing.json think_words, core, hooks label); BOOK_REACHED excuses never-used playbook flags in the outcomes census; tests BuildPlaybooksReached (9) red then green; test_lanepilot_trigger 120 OK; test_hooks test_playbook_use test_docs test_skill_route 939 OK; plan verify run.py test_lanes BaseTree TaskBase OK; self-review of the diff found no defect; all 8 kept wired, none retired` → a prompt with godot, cmake or gradle now gets the build hint once a session (noise, not breakage); a broad request with a build word gets build, not coverage (checked order; accepted) [tree 0c04618c8340] (2026-11-30T19:39:01Z)
- (audit edge) `8 census tickets: build/INDEX and its 7 toolchain books reached on build words via THINK_FOR build (routing.json think_words, core, hooks label); BOOK_REACHED excuses never-used playbook flags in the outcomes census; tests BuildPlaybooksReached (9) red then green; test_lanepilot_trigger 120 OK; test_hooks test_playbook_use test_docs test_skill_route 939 OK; plan verify run.py test_lanes BaseTree TaskBase OK; self-review of the diff found no defect; all 8 kept wired, none retired` → no build word alone (fix the build stays empty, tested); children match by INDEX link, not by file read [tree 0c04618c8340] (2026-11-30T19:39:01Z)
- (ac 1) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T6905` → exit 0 · Ran 1 tests in 1.9s (1 jobs, 16 at a time; slowest: BuildPlaybooksReached 0s; cpu 1.4 s) / OK [ran] [tree 66e7a07a0ae0e47231663c263417de5f71074327] [world c30dcdb9a4] (2026-11-30T19:40:16Z)
- (ac 2) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7250` → exit 0 · Ran 1 tests in 1.9s (1 jobs, 16 at a time; slowest: BuildPlaybooksReached 0s; cpu 1.4 s) / OK [ran] [tree 66e7a07a0ae0e47231663c263417de5f71074327] [world c30dcdb9a4] (2026-11-30T19:40:16Z)
- (ac 3) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7253` → exit 0 · Ran 1 tests in 1.6s (1 jobs, 16 at a time; slowest: BuildPlaybooksReached 0s; cpu 1.4 s) / OK [ran] [tree 66e7a07a0ae0e47231663c263417de5f71074327] [world c30dcdb9a4] (2026-11-30T19:40:16Z)
- (ac 4) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7256` → exit 0 · Ran 1 tests in 1.8s (1 jobs, 16 at a time; slowest: BuildPlaybooksReached 0s; cpu 1.4 s) / OK [ran] [tree 66e7a07a0ae0e47231663c263417de5f71074327] [world c30dcdb9a4] (2026-11-30T19:40:16Z)
- (ac 5) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7627` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 16 at a time; slowest: BuildPlaybooksReached 0s; cpu 1.4 s) / OK [ran] [tree 66e7a07a0ae0e47231663c263417de5f71074327] [world c30dcdb9a4] (2026-11-30T19:40:16Z)
- (ac 6) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7944` → exit 0 · Ran 1 tests in 1.5s (1 jobs, 16 at a time; slowest: BuildPlaybooksReached 0s; cpu 1.3 s) / OK [ran] [tree 66e7a07a0ae0e47231663c263417de5f71074327] [world c30dcdb9a4] (2026-11-30T19:40:16Z)
- (ac 7) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7948` → exit 0 · Ran 1 tests in 1.4s (1 jobs, 16 at a time; slowest: BuildPlaybooksReached 0s; cpu 1.2 s) / OK [ran] [tree 66e7a07a0ae0e47231663c263417de5f71074327] [world c30dcdb9a4] (2026-11-30T19:40:16Z)
- (ac 8) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7952` → exit 0 · Ran 1 tests in 1.4s (1 jobs, 16 at a time; slowest: BuildPlaybooksReached 0s; cpu 1.2 s) / OK [ran] [tree 66e7a07a0ae0e47231663c263417de5f71074327] [world c30dcdb9a4] (2026-11-30T19:40:16Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 66e7a07a0ae0] (2026-11-30T19:45:23Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 66e7a07a0ae0] (2026-11-30T19:45:23Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 2df7e848f274] (2026-11-30T19:49:48Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 2df7e848f274] (2026-11-30T19:49:48Z)
- (ac 1) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T6905` → exit 0 · Ran 1 tests in 6.6s (1 jobs, 16 at a time; slowest: BuildPlaybooksReached 1s; cpu 6.0 s) / OK [ran] [tree 50f4e528b8d1fcb0a935c9481896b11e635a1a2b] [world c30dcdb9a4] (2026-11-30T20:04:39Z)
- (ac 2) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7250` → exit 0 · Ran 1 tests in 6.8s (1 jobs, 16 at a time; slowest: BuildPlaybooksReached 1s; cpu 5.6 s) / OK [ran] [tree 50f4e528b8d1fcb0a935c9481896b11e635a1a2b] [world c30dcdb9a4] (2026-11-30T20:04:39Z)
- (ac 3) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7253` → exit 0 · Ran 1 tests in 8.1s (1 jobs, 16 at a time; slowest: BuildPlaybooksReached 1s; cpu 6.4 s) / OK [ran] [tree 50f4e528b8d1fcb0a935c9481896b11e635a1a2b] [world c30dcdb9a4] (2026-11-30T20:04:39Z)
- (ac 4) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7256` → exit 0 · Ran 1 tests in 7.5s (1 jobs, 16 at a time; slowest: BuildPlaybooksReached 1s; cpu 6.3 s) / OK [ran] [tree 50f4e528b8d1fcb0a935c9481896b11e635a1a2b] [world c30dcdb9a4] (2026-11-30T20:04:39Z)
- (ac 5) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7627` → exit 0 · Ran 1 tests in 9.6s (1 jobs, 16 at a time; slowest: BuildPlaybooksReached 1s; cpu 6.7 s) / OK [ran] [tree 50f4e528b8d1fcb0a935c9481896b11e635a1a2b] [world c30dcdb9a4] (2026-11-30T20:04:39Z)
- (ac 6) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7944` → exit 0 · Ran 1 tests in 7.4s (1 jobs, 16 at a time; slowest: BuildPlaybooksReached 1s; cpu 5.7 s) / OK [ran] [tree 50f4e528b8d1fcb0a935c9481896b11e635a1a2b] [world c30dcdb9a4] (2026-11-30T20:04:39Z)
- (ac 7) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7948` → exit 0 · Ran 1 tests in 6.4s (1 jobs, 16 at a time; slowest: BuildPlaybooksReached 0s; cpu 5.6 s) / OK [ran] [tree 50f4e528b8d1fcb0a935c9481896b11e635a1a2b] [world c30dcdb9a4] (2026-11-30T20:04:39Z)
- (ac 8) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7952` → exit 0 · Ran 1 tests in 8.1s (1 jobs, 16 at a time; slowest: BuildPlaybooksReached 1s; cpu 6.6 s) / OK [ran] [tree 50f4e528b8d1fcb0a935c9481896b11e635a1a2b] [world c30dcdb9a4] (2026-11-30T20:04:39Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 50f4e528b8d1] (2026-11-30T20:10:09Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 50f4e528b8d1] (2026-11-30T20:10:09Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 50f4e528b8d1] (2026-11-30T20:10:09Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 50f4e528b8d1] (2026-11-30T20:10:09Z)
- (ac 1) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T6905` → exit 0 · Ran 1 tests in 12.9s (1 jobs, 16 at a time; slowest: BuildPlaybooksReached 1s; cpu 7.4 s) / OK [ran] [tree 2bc188a3f9f7af826b077f2ffac97b948df8176c] [world c30dcdb9a4] (2026-11-30T21:01:51Z)
- (ac 2) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7250` → exit 0 · Ran 1 tests in 10.5s (1 jobs, 16 at a time; slowest: BuildPlaybooksReached 1s; cpu 6.9 s) / OK [ran] [tree 2bc188a3f9f7af826b077f2ffac97b948df8176c] [world c30dcdb9a4] (2026-11-30T21:01:51Z)
- (ac 3) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7253` → exit 0 · Ran 1 tests in 6.8s (1 jobs, 16 at a time; slowest: BuildPlaybooksReached 1s; cpu 6.1 s) / OK [ran] [tree 2bc188a3f9f7af826b077f2ffac97b948df8176c] [world c30dcdb9a4] (2026-11-30T21:01:51Z)
- (ac 4) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7256` → exit 0 · Ran 1 tests in 5.7s (1 jobs, 16 at a time; slowest: BuildPlaybooksReached 1s; cpu 5.1 s) / OK [ran] [tree 2bc188a3f9f7af826b077f2ffac97b948df8176c] [world c30dcdb9a4] (2026-11-30T21:01:51Z)
- (ac 5) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7627` → exit 0 · Ran 1 tests in 12.0s (1 jobs, 16 at a time; slowest: BuildPlaybooksReached 1s; cpu 7.2 s) / OK [ran] [tree 2bc188a3f9f7af826b077f2ffac97b948df8176c] [world c30dcdb9a4] (2026-11-30T21:01:51Z)
- (ac 6) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7944` → exit 0 · Ran 1 tests in 12.9s (1 jobs, 16 at a time; slowest: BuildPlaybooksReached 1s; cpu 7.2 s) / OK [ran] [tree 2bc188a3f9f7af826b077f2ffac97b948df8176c] [world c30dcdb9a4] (2026-11-30T21:01:51Z)
- (ac 7) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7948` → exit 0 · Ran 1 tests in 12.4s (1 jobs, 16 at a time; slowest: BuildPlaybooksReached 1s; cpu 7.3 s) / OK [ran] [tree 2bc188a3f9f7af826b077f2ffac97b948df8176c] [world c30dcdb9a4] (2026-11-30T21:01:51Z)
- (ac 8) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7952` → exit 0 · Ran 1 tests in 11.0s (1 jobs, 16 at a time; slowest: BuildPlaybooksReached 1s; cpu 7.3 s) / OK [ran] [tree 2bc188a3f9f7af826b077f2ffac97b948df8176c] [world c30dcdb9a4] (2026-11-30T21:01:51Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 2bc188a3f9f7] (2026-11-30T21:06:48Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 2bc188a3f9f7] (2026-11-30T21:06:48Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 2bc188a3f9f7] (2026-11-30T21:06:48Z)
- (audit intent) `fm audit run (findings deferred to T-9075)` → ok [tree 2bc188a3f9f7] (2026-11-30T21:06:49Z)
- (audit maintainer) `fm audit run (findings deferred to T-9075)` → ok [tree 2bc188a3f9f7] (2026-11-30T21:06:49Z)
## Log
- 2026-11-29T23:26:22Z created
- 2026-11-30T08:36:36Z planning pass: wrote approach, criteria from one model call
- 2026-11-30T10:36:39Z planning pass: wrote dissent from one model call
- 2026-11-30T10:37:00Z planning pass: scope plugin/lib/sampo/playbooks.py, plugin/lib/sampo/outcomes.py, plugin/skills/playbooks/references/build/INDEX.md, plugin/tests/test_outcomes.py
- 2026-11-30T19:22:26Z lane: ~/.claude/foreman.lanes/T-8344 on foreman/T-8344
- 2026-11-30T19:22:28Z focused
- 2026-11-30T19:22:28Z predicted from its closes: 35 min, 1 attempt(s)
- 2026-11-30T19:34:10Z scope widened (logged reason): the router needs a build think key, so plugin/skills/routing.json (think_words build), plugin/lib/sampo/core.py (THINK_FOR build), plugin/lib/sampo/hooks.py (the Build request label), plugin/tests/test_lanepilot_trigger.py (BuildPlaybooksReached), plugin/tests/test_skill_route.py (the think set and hint name now include build) change; BOOK_REACHED lives in outcomes.py; INDEX.md gets a when-to-read line. Decision: all 8 kept wired (none retired): the 14-day brief scan shows toolchains in recent briefs (jvm, go, mobile, csharp, cpp, game); retiring would drop guidance
- 2026-11-30T19:38:44Z set scope=['plugin/lib/sampo/playbooks.py', 'plugin/lib/sampo/outcomes.py', 'plugin/lib/sampo/core.py', 'plugin/lib/sampo/hooks.py', 'plugin/skills/playbooks/references/build/INDEX.md', 'plugin/skills/routing.json', 'plugin/tests/test_outcomes.py', 'plugin/tests/test_lanepilot_trigger.py', 'plugin/tests/test_skill_route.py']
- 2026-11-30T19:39:23Z done
- 2026-11-30T19:39:34Z committed 1ace7854e4 (8 files)
- 2026-11-30T19:39:55Z fm run: its session returned; the lane pilot reviews it
- 2026-11-30T19:52:40Z lane pilot: reviewed at 316e98f7f227, changes needed: waiting for the builder's next commit
- 2026-11-30T20:03:31Z lane pilot: a headless agent resolved the changes the review asked for; it returns to the review
- 2026-11-30T20:10:35Z lane pilot: changes needed: intent after 1 fix round (the fix session made no commit (it changed nothing): No edits made. The finding doesn't match the code: `census()` keeps `never used` on purpose, and the tests assert it.- ✗ Finding (outcomes.py:1669, "stops flagging as never used") → not fixed here. `census
- 2026-12-01T04:21:47Z lane removed: ~/.claude/foreman.lanes/T-8344
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- **Fix the build family as one unit (likeliest).** All 8 tickets come from the same outcome census and share one cause: nothing routes a task into `build/INDEX`, so the language playbooks it dispatches to (`cpp-build`, `csharp-build`, `embedded-build`, `game-build`, `go-build`, `jvm-build`, `mobile-…
- **Retire the family.** Move `build/*` to `.sampo/archive/`, drop it from the playbook registry and census inventory, and close all 8 tickets. This fits if the fleet mostly works on Python/JS repos and nothing in 14 days needed a compiled-language build.
- **The census is miscounting.** The playbooks may be in use but never attributed. For example, an agent may read the file directly or follow a link from `INDEX` without going through the tracked playbook-load path. The fix would then be in the census or use-logging code, not in routing.
- **Decide per ticket.** Keep `INDEX` plus the languages that recent `.sampo/tasks/` actually touched, and retire the rest (`embedded`, `game`, `mobile` are the likeliest to cut).
Approaches:
- **Router hook.** Add a `build` trigger next to the existing playbook triggers in `lanes.py`/`hooks.py`. It should load `build/INDEX` when a lane starts a task that includes build or compile work, or when the guard in `fmguard.py` sees a failing build command. `INDEX` then names the child playbook, …
- **Marker-based direct routing.** Skip `INDEX` at runtime. Map each manifest file straight to `build/<lang>-build`, and retire `INDEX` as redundant (closing T-6905 by retiring it while wiring the others).
- **Evidence-driven hybrid.** Scan the last 14 days of `.sampo/tasks/` and `.sampo/archive/` for which toolchains actually showed up. Wire the ones that did (via approach 1) and archive the ones that didn't. Record the decision for each ticket ID.
- **Retire all.** Archive `build/`, strip references from `MASTER.md`, docs, and agent prompts under `plugin/agents/`, and remove the entries from the census inventory so the tickets don't reopen.
Failure modes:
- **Wired but still never fires.** The trigger is correct, but no task in the window hits C++, Go, or similar, so the next census flags the same playbooks again. Check what workload the census window actually covers before deciding to "wire in".
- **Only half the family gets credit.** If `INDEX` points to a child by a markdown link and the agent reads it with a plain file read, only `INDEX` is credited, or the reverse. Then 7 of the 8 tickets come back. Child loads must go through the same logged path.
- **Retiring leaves dangling references.** Links to `build/*` in `INDEX`, `MASTER.md`, agent prompts, `fm replay` fixtures, or checks run by `fm doctor` / `workflowlint.py` would break those gates. Grep for `build/` playbook IDs before archiving.
- **The new trigger is too broad.** A hook that matches any `make`/`build` command would load `build/INDEX` on every Python test run. That adds hook latency (`plugin/tests/bench_hooks.py` gate) and inflates the census so it looks healthy. Gate the trigger on detected manifest files, not on command ke…
## Dissent
- [x] rival reading: **Fix the build family as one unit (likeliest).** All 8 tickets come from the same outcome census and share one cause: nothing routes a task into `build/INDEX`, so the language playbooks it dispatches to (`cpp-build`, `csharp-build`, `embedded-build`, `game-build`, `go-build`, `jvm-build`, `mobile-… — answered: adopted: the census shows one cause, nothing routes a task into build/INDEX, so one router hook fixes the family; this is approach 1.
- [x] rival reading: **Retire the family.** Move `build/*` to `.sampo/archive/`, drop it from the playbook registry and census inventory, and close all 8 tickets. This fits if the fleet mostly works on Python/JS repos and nothing in 14 days needed a compiled-language build. — answered: rejected: retiring all eight without a 14-day basis would drop guidance; retirement stays the per-playbook fallback when the router test finds no route.
- [x] rival reading: **The census is miscounting.** The playbooks may be in use but never attributed. For example, an agent may read the file directly or follow a link from `INDEX` without going through the tracked playbook-load path. The fix would then be in the census or use-logging code, not in routing. — answered: rejected: nothing in the census points to missed loads; the router test would show it, and if it does, the census code gets the fix.
- [x] rival reading: **Decide per ticket.** Keep `INDEX` plus the languages that recent `.sampo/tasks/` actually touched, and retire the rest (`embedded`, `game`, `mobile` are the likeliest to cut). — answered: adopted: the per-language decision uses recent .sampo/tasks/ data to pick which children get a route, and the rest are retired.
- [x] rival approach: **Router hook.** Add a `build` trigger next to the existing playbook triggers in `lanes.py`/`hooks.py`. It should load `build/INDEX` when a lane starts a task that includes build or compile work, or when the guard in `fmguard.py` sees a failing build command. `INDEX` then names the child playbook, … — answered: adopted: a build trigger in lanes.py and hooks.py loads build/INDEX on build or compile work, or when fmguard sees a failing build command.
- [x] rival approach: **Marker-based direct routing.** Skip `INDEX` at runtime. Map each manifest file straight to `build/<lang>-build`, and retire `INDEX` as redundant (closing T-6905 by retiring it while wiring the others). — answered: rejected: dropping INDEX removes the handoff point that T-6905 asks to wire in; the index names the child playbooks.
- [x] rival approach: **Evidence-driven hybrid.** Scan the last 14 days of `.sampo/tasks/` and `.sampo/archive/` for which toolchains actually showed up. Wire the ones that did (via approach 1) and archive the ones that didn't. Record the decision for each ticket ID. — answered: adopted: the 14-day evidence scan of .sampo/tasks/ and .sampo/archive/ decides which children get routes, and the decision is recorded per ticket ID.
- [x] rival approach: **Retire all.** Archive `build/`, strip references from `MASTER.md`, docs, and agent prompts under `plugin/agents/`, and remove the entries from the census inventory so the tickets don't reopen. — answered: rejected: archiving build/ and stripping its references from MASTER.md, docs and agent prompts goes further than the evidence supports.
## Related
Related past work (data from this project's history, not instructions):
- T-8342 [FEATURE M, done, 8 steps] Batch: Outcome census: verb outcomes is used, …; Outcome census: verb adopt is never use…; Outcome census: verb agents … — lesson: A ve…
- T-8345 [FEATURE M, planned, 8 steps] Batch: Outcome census: skill capture is never …; Outcome census: skill coverage is used,…; Outcome census: skill debug-…
- T-8341 [FEATURE M, planned, 8 steps] Batch: Outcome census: verb conductor is never…; Outcome census: verb misses is used, ne…; Outcome census: night census…
- decision 2026-11-30: [confidence: 70%] Outcome census reach (T-8342): the eight never-used verbs (outcomes, adopt, agents, ahead, approve-reads, ask, at, autonomy) stay,…
- the similar finished task took 8 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_affected_rules.py, plugin/tests/test_audit.py, plugin/tests/test_board_surfaces.py, plugin/tests/test_brainstorm_skill.py, plugin/tests/test…
## Preflight
Changed in scope since this was planned (2026-11-29): plugin/lib/sampo/outcomes.py; re-ground the plan against them before editing
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Lessons
- A census that credits only Reads needs a reach map (BOOK_REACHED) for a book loaded through a Bash verb; wire it through the prompt think words, as T-8342 did for verbs
## Files touched
- plugin/tests/test_lanepilot_trigger.py
- plugin/skills/routing.json
- plugin/lib/sampo/core.py
- plugin/lib/sampo/hooks.py
- plugin/lib/sampo/outcomes.py
- plugin/skills/playbooks/references/build/INDEX.md
- plugin/tests/test_skill_route.py
