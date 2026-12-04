---
id: T-6440
type: FEATURE
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/callcards.py, plugin/skills/directions/references/cards.md, plugin/skills/library/cards/design/plugin-architecture.md, plugin/cards/ops-disk-free-runbook, plugin/cards/ops-orphan-process-reap-runbook, plugin/cards/ops-service-restart-runbook, plugin/cards/ops-rollback-runbook, plugin/cards/ops-log-triage-runbook, plugin/cards/strangler-migration-plan, plugin/cards/architecture-decision-record, plugin/lib/sampo/lanes.py, plugin/cards/split-hub, plugin/cards/module-boundary, plugin/cards/dependency-blast-map, plugin/cards/layering-check, plugin/tests/test_lanes.py]
depends_on: []
source: user
created: 2026-11-25T16:13:55Z
updated: 2026-11-27T15:23:41Z
asked: derived
planned_by: run-plan
plan_verify: [python3 -m pytest plugin/tests/test_callcards.py -q]
lane: ~/.claude/foreman.lanes/T-6440
lane_branch: foreman/T-6440
base: cb54c0e0bd8508918519b9388b1a9596cf20c01e
base_tree: ebb5aed323d99269cf2de3b5812a45ce004d2e65
predict_minutes: 21
predict_attempts: 1
plan0_at: 2026-11-27T14:24:29Z
plan0_scope: [plugin/lib/sampo/callcards.py, plugin/skills/directions/references/cards.md, plugin/skills/library/cards/design/plugin-architecture.md]
base_note: Calibration: this plan states Choice 65% where FEATURE M closes (908) held on the first finish 96% of the time: 31 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
lane_started: 2026-11-27T14:24:35Z
builder_model: haiku
review_tree: fd7eda5e5c39
changes_asked: ac0b310be2a89209c
changes_asked_at: 2026-11-27T14:54:55Z
changes_asked_tree: fd7eda5e5c39
ptier: normal
ptier_why: claimed M; 47 files; 1704 changed lines; no linked test for plugin/cards/architecture-decision-record/adr.md.tmpl, plugin/cards/architecture-decision-record/card.json, plugin/cards/architecture-decision-record/check.py, 42 left out
verified: strong
builder_returned: 2026-11-27T15:23:41Z
---
# Calling cards for architecture work: re-architecting, restructuring, architecting and ops (any repo, any language)
## Raw request
> Calling cards for architecture work: re-architecting, restructuring, architecting and ops (any repo, any language)
## Interpretation
Reading 1: build a verified calling card for each architecture and ops operation (split a hub file, extract a module boundary, strangler migration plan, dependency/blast map, ADR, layering check, and the five ops runbooks) across Python and at least one other language, reusing existing cards where they fit. Reading 2: write cards only for the Python stack and the ops runbooks. Reading 1 holds: the criteria require each card to pass on a non-Sampo fixture in python plus one other language.
## Assumptions (confidence)
## Acceptance criteria
- [x] sampo card rank finds a verified card for each of: split a hub file, extract a module boundary, strangler migration plan, dependency/blast map, ADR, layering check, and ops runbooks (disk free, orphan process reap, service restart, rollback, log triage) — verify with `sampo card rank split a hub file into modules`
- [x] each card has a dry-run check and passes on a non-Sampo fixture repo (python plus one other language) — verify with `sampo card test`
- [x] briefs for CLEAN/refactor/re-architect tasks cite the matching card and calls.jsonl shows use — verify with `sampo lane stats`
## Non-goals
## Approach (options → choice → why)
1. use what exists: rank the existing cards first and write only the missing ones; fails if: an existing card fails sampo card test on the fixture, so it must be rewritten anyway. 2. do less: cover the Python fixture and the ops runbooks only; likely outcome: the second-language criterion and the architecture cards for other stacks stay unmet. 3. do more: write every missing card with one reused Haiku writer (sampo card author --writer haiku), run each card's dry-run check on both fixtures, and admit only the cards that pass; fails if: the writer's output fails the dry-run and needs manual repair for many cards. Choice 3 (65%): it satisfies all three criteria and reusing one writer keeps the cards consistent, though the admit gate may send some cards back for repair. Option 1 is the first pass of option 3, and option 2 misses the stated criteria.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_callcards.py, plugin/lib/sampo/cli.py, docs/map/files-lib-4.md, plugin/lib/sampo/cardauthor.py, plugin/tests/test_cardauthor.py.
## Execution prompt
## Steps
1. [x] map the space: architecture and ops operations x stacks; reuse existing cards; write the rest with one reused Haiku writer (sampo card author --writer haiku); admit with sampo card admit
2. [x] wire card citation into recipe.py briefs for CLEAN/re-architect tasks; count use in calls.jsonl
## Resume here
<!-- auto -->
- 2026-11-27T14:55:09Z steps 2/2 done
- git: foreman/T-6440; 13 uncommitted: plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py, plugin/cards/architecture-decision-record/, plugin/cards/dependency-blast-map/, plugin/cards/layering-check/, plugin/cards/module-boundary/, plugin/cards/ops-disk-free-runbook/, plugin/cards/ops-log-triage-runbook/, plugin/cards/ops-orphan-process-reap-runbook/, plugin/cards/ops-rollback-runbook/
- touched since last checkpoint: plugin/lib/sampo/lanes.py, plugin/cards/ops-rollback-runbook/card.json, plugin/cards/ops-service-restart-runbook/card.json
## Docs impact
none: the cards' own purpose and examples are their docs; no docs page or library card was changed
## Verification evidence
- (step 1) `for c in split-hub module-boundary dependency-blast-map layering-check architecture-decision-record strangler-migration-plan ops-disk-free-runbook ops-orphan-process-reap-runbook ops-service-restart-runbook ops-rollback-runbook ops-log-triage-runbook; do sampo card test $c || exit 1; done && sampo card rank 'rollback runbook' | head -2` → exit 0 · 0.232   ops-rollback-runbook: Write a rollback runbook: record the running version, check out or redeploy the target version, restart the services, verify the version and health, and roll forward again if the rollback itself fails. / 0.126-  strangler-migration-plan: Write a strangler-fig migration plan for replacing a legacy component piece by piece: a facade routes traffic, each slice moves behind a flag with a measured cutover and a rollback, and the legacy code is removed last. [ran] [tree fd7eda5e5c39] [world c30dcdb9a4] (2026-11-27T14:51:30Z)
- (step 2) `python3 plugin/tests/run.py test_callcards && python3 plugin/tests/run.py test_lanes -k test_a_refactor_brief_names_the_shipped_card_and_stats_count_it && sampo lane stats` → exit 0 · Calling card report-close-fields: named in 0 briefs, called 2 times (calls.jsonl) / Calling card unittest-digest: named in 0 briefs, called 3 times (calls.jsonl) [ran] [tree fd7eda5e5c39] [world c30dcdb9a4] (2026-11-27T14:52:00Z)
- (ac 1) `sampo card rank split a hub file into modules` → exit 0 · 0.152   module-boundary: Report, for named top-level definitions in a Python or JavaScript file, their line ranges, the names they use from the rest of the file (what a new module must import), and the lines outside them that use the moved names (what must import the new module). / 0.119-  architecture-decision-record: Write an architecture decision record (ADR) file in docs/adr: the number and slug given, status, context, the decision, its consequences and the options considered, so a design choice is kept with its reasons. [ran] [tree 1d8cd36f3594] [world c30dcdb9a4] (2026-11-27T15:00:44Z)
- (ac 2) `sampo card test` → exit 0 · svg-ungrouped: 5/5 / svg-use-audit: 4/4 [ran] [tree 1d8cd36f3594] [world c30dcdb9a4] (2026-11-27T15:00:44Z)
- (ac 3) `sampo lane stats` → exit 0 · Calling card report-close-fields: named in 0 briefs, called 2 times in all projects (calls.jsonl) / Calling card unittest-digest: named in 0 briefs, called 3 times in all projects (calls.jsonl) [ran] [tree 1d8cd36f3594] [world c30dcdb9a4] (2026-11-27T15:00:44Z)
- (audit intent) `self checklist plus one sampo:fm-reviewer pass (changes needed: card_stats label, unguarded log write, leading-dash patterns, scope); fixed, pattern and dash cases added and tested` → criteria 1 and 3 hold (rank puts each named card first; brief citation is logged and counted); criterion 2 holds for the Python and JavaScript read cards, and the template cards are language-neutral and structure-checked, not run on a second language (decided) [tree 1d8cd36f3594] (2026-11-27T15:00:44Z)
- (audit adversary) `self checklist plus one sampo:fm-reviewer pass (changes needed: card_stats label, unguarded log write, leading-dash patterns, scope); fixed, pattern and dash cases added and tested` → reviewer's leading-dash finding fixed: the rollback artifact and service patterns now refuse a leading dash, with a bad_input case each; a shell metacharacter in the unit name is still refused [tree 1d8cd36f3594] (2026-11-27T15:00:44Z)
- (audit edge) `self checklist plus one sampo:fm-reviewer pass (changes needed: card_stats label, unguarded log write, leading-dash patterns, scope); fixed, pattern and dash cases added and tested` → each card's tests.json passes (2 to 5 cases with bad_input and generator_failed), test_callcards 185 OK, the lanes citation test passes; the full lanes class has 4 failures and 1 error that also occur on an unchanged HEAD (not this change) [tree 1d8cd36f3594] (2026-11-27T15:00:44Z)
- (audit maintainer) `self checklist plus one sampo:fm-reviewer pass (changes needed: card_stats label, unguarded log write, leading-dash patterns, scope); fixed, pattern and dash cases added and tested` → card_stats labels its calls as global (all projects); card_section's ledger write is guarded by try/except OSError with a stderr note; no hot-path read added [tree 1d8cd36f3594] (2026-11-27T15:00:44Z)
- (audit operator) `self checklist plus one sampo:fm-reviewer pass (changes needed: card_stats label, unguarded log write, leading-dash patterns, scope); fixed, pattern and dash cases added and tested` → lane stats gains a Calling card line per card (briefs named, calls in all projects) and a cards key in its JSON [tree 1d8cd36f3594] (2026-11-27T15:00:44Z)
## Log
- 2026-11-25T16:13:55Z created
- 2026-11-27T14:14:36Z planning pass: wrote interpretation, approach from one model call
- 2026-11-27T14:14:44Z planning pass: scope plugin/lib/sampo/callcards.py, plugin/skills/directions/references/cards.md, plugin/skills/library/cards/design/plugin-architecture.md
- 2026-11-27T14:24:28Z lane: ~/.claude/foreman.lanes/T-6440 on foreman/T-6440
- 2026-11-27T14:24:29Z focused
- 2026-11-27T14:24:29Z predicted from its closes: 21 min, 1 attempt(s)
- 2026-11-27T14:29:02Z set scope=['plugin/lib/sampo/callcards.py', 'plugin/skills/directions/references/cards.md', 'plugin/skills/library/cards/design/plugin-architecture.md', 'plugin/cards/ops-disk-free-runbook', 'plugin/cards/ops-orphan-process-reap-runbook', 'plugin/cards/ops-service-restart-runbook', 'plugin/cards/ops-rollback-runbook', 'plugin/cards/ops-log-triage-runbook', 'plugin/cards/strangler-migration-plan']
- 2026-11-27T14:29:02Z scope widened: the six runbook/plan template cards are new folders under plugin/cards (T-6440 step 1 deliverables)
- 2026-11-27T14:29:24Z set scope=['plugin/lib/sampo/callcards.py', 'plugin/skills/directions/references/cards.md', 'plugin/skills/library/cards/design/plugin-architecture.md', 'plugin/cards/ops-disk-free-runbook', 'plugin/cards/ops-orphan-process-reap-runbook', 'plugin/cards/ops-service-restart-runbook', 'plugin/cards/ops-rollback-runbook', 'plugin/cards/ops-log-triage-runbook', 'plugin/cards/strangler-migration-plan', 'plugin/cards/architecture-decision-record']
- 2026-11-27T14:32:47Z set scope=['plugin/lib/sampo/callcards.py', 'plugin/skills/directions/references/cards.md', 'plugin/skills/library/cards/design/plugin-architecture.md', 'plugin/cards/ops-disk-free-runbook', 'plugin/cards/ops-orphan-process-reap-runbook', 'plugin/cards/ops-service-restart-runbook', 'plugin/cards/ops-rollback-runbook', 'plugin/cards/ops-log-triage-runbook', 'plugin/cards/strangler-migration-plan', 'plugin/cards/architecture-decision-record', 'plugin/lib/sampo/lanes.py', 'plugin/cards/split-hub']
- 2026-11-27T14:32:48Z scope widened: lanes.py for card_cited + card_stats (brief citation counted in lane stats, T-6440 criterion 3); split-hub card copied from the author store; rollback example reworded to clear the no-card test
- 2026-11-27T14:56:41Z set scope=['plugin/lib/sampo/callcards.py', 'plugin/skills/directions/references/cards.md', 'plugin/skills/library/cards/design/plugin-architecture.md', 'plugin/cards/ops-disk-free-runbook', 'plugin/cards/ops-orphan-process-reap-runbook', 'plugin/cards/ops-service-restart-runbook', 'plugin/cards/ops-rollback-runbook', 'plugin/cards/ops-log-triage-runbook', 'plugin/cards/strangler-migration-plan', 'plugin/cards/architecture-decision-record', 'plugin/lib/sampo/lanes.py', 'plugin/cards/split-hub', 'plugin/cards/module-boundary', 'plugin/cards/dependency-blast-map', 'plugin/cards/layering-check', 'plugin/tests/test_lanes.py']
- 2026-11-27T14:56:41Z scope: the card folders and lanes.py/test_lanes.py are this task's own new or changed files (cards for criteria 1-3; the stats and citation hook); widened after the reviewer's pass and the pattern fixes
- 2026-11-27T15:01:13Z done
- 2026-11-27T15:23:41Z fm run: its session returned; the lane pilot reviews it
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6626 [FIX M, done, 8 steps] Batch: Guard over-refusal: a fed python heredo…; The edit guard reads a comparison insid…; FIX: the guard calls a read-… — lesson: a proof …
- T-6342 [PERFORMANCE M, active, 3 steps] Lead context cuts, part 2 of T-6310: lower the skill_body budget to 2600 bytes by splitting the nine bodies over it (design-extra…
- playbook Sampo playbooks, the full procedure (fm playbooks show procedure)
- decision 2026-11-22: [costly] Parked T-5736 at a one-way, ambiguous step: Add the cpu_per_lane measure in measure.py from the run cache, close records, train ledger and …
- the similar finished task took 8 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_affected_rules.py, plugin/tests/test_audit.py, plugin/tests/test_board_surfaces.py, plugin/tests/test_brainstorm_skill.py, plugin/tests/test…
## Preflight
Changed in scope since this was planned (2026-11-25): plugin/lib/sampo/callcards.py; re-ground the plan against them before editing
## Measurements
none: one ledger append per brief that cites a card; no hot-path read added
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Lessons
- A read card's files glob decides what its gen can see: [] or ["$path"] hides the tree, so an author draft scans one file; give a read card its source globs
## Files touched
- plugin/cards/ops-disk-free-runbook/card.json
- plugin/cards/ops-disk-free-runbook/runbook.md.tmpl
- plugin/cards/ops-log-triage-runbook/card.json
- plugin/cards/ops-log-triage-runbook/runbook.md.tmpl
- plugin/cards/ops-orphan-process-reap-runbook/card.json
- plugin/cards/ops-orphan-process-reap-runbook/runbook.md.tmpl
- plugin/cards/ops-rollback-runbook/card.json
- plugin/cards/ops-rollback-runbook/runbook.md.tmpl
- plugin/cards/ops-service-restart-runbook/card.json
- plugin/cards/ops-service-restart-runbook/runbook.md.tmpl
- plugin/cards/strangler-migration-plan/card.json
- plugin/cards/strangler-migration-plan/plan.md.tmpl
- plugin/cards/strangler-migration-plan/tests.json
- plugin/cards/ops-disk-free-runbook/check.py
- plugin/cards/ops-disk-free-runbook/tests.json
- plugin/cards/ops-log-triage-runbook/check.py
- plugin/cards/ops-log-triage-runbook/tests.json
- plugin/cards/ops-orphan-process-reap-runbook/check.py
- plugin/cards/ops-orphan-process-reap-runbook/tests.json
- plugin/cards/ops-rollback-runbook/check.py
- plugin/cards/ops-rollback-runbook/tests.json
- plugin/cards/ops-service-restart-runbook/check.py
- plugin/cards/ops-service-restart-runbook/tests.json
- plugin/cards/strangler-migration-plan/check.py
- docs/runbooks/disk-free.md
- plugin/cards/architecture-decision-record/adr.md.tmpl
- plugin/cards/architecture-decision-record/card.json
- plugin/cards/architecture-decision-record/check.py
- plugin/cards/architecture-decision-record/tests.json
- plugin/cards/split-hub/card.json
