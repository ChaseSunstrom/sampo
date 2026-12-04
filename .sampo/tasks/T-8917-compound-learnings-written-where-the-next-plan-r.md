---
id: T-8917
type: FEATURE
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-30T16:44:23Z
updated: 2026-12-03T06:40:05Z
asked: verbatim
inferred_deps: [T-0217, T-3761, T-6803, T-8376, T-8620]
inferred_why: T-0217: named in its request; T-3761: named in its request; T-6803: named in its request; T-8376: named in its request; T-8620: named in its request
---
# Compound learnings written where the next plan reads them
## Raw request
> FEATURE: Compound learnings written where the next plan reads them
> CONTEXT: T-8877, the user 2026-11-30: "research features and things from all top harnesses/plugins, and add wants/needs from them to sampo? in all aspects". Three grounded reports (merge throughput, harnesses, Claude Code plugins) are saved as research note rivals-20261130. Already built and not refiled: best-of-N lane race, messageable background agents, headless auto-approve, sandbox tiers, waves, shape-cull bisection, stacked and live trains, affected-test gate, merge-tree clash prediction, re-review of the fix delta. Duplicates linked, not refiled: review-verdict reuse (T-8620, T-8607, T-8177), a global agent cap (T-7018, T-8376, T-7920), WorktreeCreate/Remove hooks (T-5459, T-5452, T-6803), semantic recall (T-3761), usage-limit failover (T-6403, T-5646), instincts with confidence (T-0217, deferred).
> CONTEXT: Rival: compound-engineering's docs/solutions. --lesson is recorded and recall shows lessons, but a plan for a similar task does not get them. The planning pass reads the top matching lessons by files and kind into the brief.
> DONE-WHEN: a new task touching a file with a recorded lesson gets that lesson in its brief :: python3 plugin/tests/run.py test_recall -k lesson_into_plan
## Interpretation
Reading 1 (chosen): when a task is first focused, the Related section of its brief (written by cli.py focus -> recall.recall + recall.render) also lists the live lessons of finished tasks that touched a file in the new task's scope, ranked by file match then same task type, top 3, so the plan reads them. Today Related matches only by words, so a lesson whose words differ from the new title is missed even when the same file is named. Reading 2 (ruled out): a new lesson store or a semantic index (T-3761 covers semantic recall; edit-time tripwires and export_rules already exist) because the rival gap is only that the plan does not get the lessons.
## Assumptions (confidence)
## Acceptance criteria
- [ ] Compound learnings written where the next plan reads them: a new task touching a file with a recorded lesson gets that lesson in its brief (its Related section on first focus, even when no words match) — verify with `python3 plugin/tests/run.py test_recall -k lesson_into_plan`
- [ ] a retired lesson and the task's own lessons are not shown, at most 3 lessons, none when scope is empty — verify with `python3 plugin/tests/run.py test_recall -k lesson_into_plan_skips`
## Non-goals
## Approach (options → choice → why)
Option 1: add recall.file_lessons(p, scope, type_, skip) reading the small tripwires.json index (file -> [task id, lesson]), exact file or directory-prefix match, same-type first, newest first, max 3, retired lessons already excluded by write_tripwires; render() or the focus recalled() in cli.py appends a 'lessons for files in scope' line (defanged, fitted). likely outcome: small, about 30 lines, cheap read of one JSON file. Option 2: use-what-exists: rely on word recall plus edit tripwires. likely outcome: the plan still misses file-keyed lessons, the stated gap stays. Option 3: do-less: only widen brief_query to include scope file basenames. fails if: a lesson never shares words with the file name, and it gives no type or recency ranking. Option 4: scan all done briefs at focus. fails if: it slows every focus (a brief scan per call; tripwires.json is already the cheap index). Choice 1 (80%): reuse tripwires.json, the existing cheap file-to-lesson index, and add it to the Related text the plan already reads.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Test first in plugin/tests/test_recall.py (class Recall): test_lesson_into_plan_by_scope_file (done task with Files touched and a lesson of unrelated words, new task with --scope that file, focus, read Related) and test_lesson_into_plan_skips_retired_and_empty_scope; both red today  <- CURRENT
2. [ ] Add recall.file_lessons(p, scope, type_=None, skip=None) in plugin/lib/sampo/recall.py reading tripwires.json (rebuild with write_tripwires if missing), exact or directory-prefix match, same type first then newest, max 3, text through c.defang(c.plain())
3. [ ] In plugin/lib/sampo/cli.py focus recalled() append the 'lessons for files in scope' lines to the Related text (inside TOTAL budget) when the target has a scope; log lesson_shown via recall.log_shown-style event
4. [ ] Run test_recall and test_hooks tests that read Related; note the feature in docs (MASTER.md recall line) if one lists Related contents
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_recall -k lesson_into_plan` → ✗ exit 1 · run.py: no test matches test_recall with -k lesson_into_plan [ran] [world c30dcdb9a4] (2026-12-03T06:40:05Z)
- (ac 2) `python3 plugin/tests/run.py test_recall -k lesson_into_plan_skips` → ✗ exit 1 · run.py: no test matches test_recall with -k lesson_into_plan_skips [ran] [world c30dcdb9a4] (2026-12-03T06:40:05Z)
## Log
- 2026-11-30T16:44:23Z created
## Follow-ups captured
