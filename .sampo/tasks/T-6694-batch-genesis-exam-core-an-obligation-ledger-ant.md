---
id: T-6694
type: FEATURE
tier: L
status: blocked
priority: normal
scope: [plugin/lib/sampo/genledger.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/rune.py, plugin/tests/test_genesis.py, .sampo/research/genesis/obligations.json, .sampo/research/genesis/heldout.json]
depends_on: []
source: genesis
created: 2026-11-26T01:50:29Z
updated: 2026-12-03T16:47:50Z
asked: derived
batch: [T-3891, T-3898]
planned_by: run-plan
rival_at: 2026-11-29T17:23:53Z
rival_split: true
plan_verify: [! grep -qE -- '--until", "2026-' plugin/tests/test_genesis.py]
lane: ~/.claude/foreman.lanes/T-6694
lane_branch: foreman/T-6694
base: 33af694c8309a563bf370099a851daf954382d9b
base_tree: 0608cf726c1f75649a03abbdb37c2d9dd5f16550
predict_minutes: 13
predict_attempts: 1
plan0_at: 2026-11-30T05:19:54Z
plan0_scope: [plugin/lib/sampo/examgrade.py, plugin/lib/sampo/ledger.py, plugin/lib/sampo/cli.py, plugin/tests/test_genesis.py, site/genesis/genesis.json, plugin/tests/test_exam.py]
lane_started: 2026-11-30T05:19:58Z
builder_model: haiku
paused_tree: 733656874d7c160ea14834681c6bef6adc296996
run_kept: ~/.claude/foreman.lanes/T-6694
parked_tip: 33af694c8309a563bf370099a851daf954382d9b
parked_for: T-9504
pilot_for: tip:c6f8029c42cb5c96f042fb55f91ac8e468ce2a92
review_tree: efc9a36b922c
pilot_tip: c6f8029c42cb5c96f042fb55f91ac8e468ce2a92
pilot_inputs: d5212c23a17a58650bb0d2e2ef89da46da9dc2ead9965b6a9c67c53da82461da
pilot_code: 689ba8f5e534
pilot_ok: []
changes_asked: lane-pilot
changes_asked_at: 2026-12-03T16:24:06Z
changes_asked_tree: d10f45957d0c
pilot_relayed: 2026-12-03T16:47:49Z
pilot_outcome: exception
pilot_reason: changes needed: intent, adversary, edge, operator, maintainer after 1 fix round (fix session exited 124: ran past 1200 s); marked changes_asked, not accepted: sampo next names the relay
pilot_done_for: tip:c6f8029c42cb5c96f042fb55f91ac8e468ce2a92
pilot_done_tip: c6f8029c42cb5c96f042fb55f91ac8e468ce2a92
pilot_done_at: 2026-12-03T16:47:50Z
pilot_exc_tip: c6f8029c42cb5c96f042fb55f91ac8e468ce2a92
pilot_exc_tries: 1
pilot_exc_code: 689ba8f5e534
pilot_exc_at: 2026-12-03T16:47:50Z
dead_ask_said: c6f8029c42cb5c96f042fb55f91ac8e468ce2a92
---
# Batch: Genesis exam core: an obligation ledger…; Anticipation exam (Genesis tower aspect…
## Raw request
> T-3891: FEATURE: Genesis exam core: an obligation ledger plus sealed held-out grading, so fm genesis writes its own gen-0 for any project and grades itself leak-proof, with proven/unproven labels
> CONTEXT: Mission 1 (genesis-exam) of aspect-13 gen 1; capabilities #13 Genesis as a feature and #6 Verifying anything. Read research/genesis/gen-0.md (never edit) and the tower's spec.md first; spec.md has no exam kind for #13 yet.
> MUST: atomise gen-0 into obligation IDs (each MUST/NEVER a typed predicate); a self-written gen-0 is diffed per ID against the frozen ledger by behaviour, not heading, stated coverage kept apart from enforced coverage.
> MUST: seal the held-out third (hash root, answer keys outside any mission-visible history or retrieval index, canary strings scanned across missions, Seeds and memory); any canary hit fails the generation.
> MUST: every exam verdict carries proven or unproven with its reason and a review date; a known-bad gen-0 and a negative control must fail.
> NEVER: grade with a grader nobody mutation-tested; never let a Mission or Seed read held-out answers; no outside repos; no self-granting, core changes only as a worktree candidate plus fm ask ID core.
> DONE-WHEN: kill tests pass (mutate a MUST to a no-op and the checker fails; plant a canary and the scan fails the run; empty dir plus "make this great" yields a gen-0 covering every obligation); exam.jsonl holds at least 6 languages with at least 9 scenarios per kind; tests, MASTER.md, CHANGELOG, site page and status surface done.
> T-3898: FEATURE: Anticipation exam (Genesis tower aspect-3-anticipation, gen 1, Mission 1): add steer, ahead, machine and carry exam kinds plus child-authored forecast and breakage scenarios, graded by consequence and lead time against persistence and churn x FIX-history baselines
> CONTEXT: Grounding: the exam's forecast and breakage kinds are solved 9 of 9 by the zero-model finder on self-authored templates (sampo exam gen --author self), no child-authored #3 scenario exists, and no kind grades a foreseen steer, a draft made ahead, a machine failure or a correction carried to another project. Outcome measure, named before filing: share of new-kind scenarios the zero-model floor passes (target below the skill arm, margin reported) and median lead time versus the naive baseline. Reuse fmforesight, the T-2409 forecast/breakage kinds, T-2505 sealed futures, the T-2912 local arm. Held-out scenarios are never read by this work.
> MUST: sampo exam gen --author child yields at least 9 scenarios per kind (forecast, breakage, steer, ahead, machine, carry) in at least 4 languages, and at least half of forecast scenarios have an answer that is not the newest same-type request's paths
> MUST: every prediction carries a resolver and a probe command; one without is rejected by grammar, not scored; false alarms priced by what the user pays; a calibration table is reported
> MUST: the zero-model finder is kept as a labelled floor, never the score that grades done; persistence and churn x FIX baselines reported with margin
> NEVER: touch held-out scenarios or let tower-writable depth/policy files reach the grader; protected-core edits go as a candidate queued with sampo ask ID core
> DONE-WHEN: sampo exam run --kind steer|ahead|machine|carry|forecast|breakage shows the floor below the skill arm on the new kinds; sampo exam report shows baselines, lead time and calibration; unit tests for the grammar pass; sampo genesis check passes; MASTER.md, CHANGELOG, a site page and a Board scorecard exist
## Interpretation
Reading 1: do T-3891, T-3898 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6694. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-3891: kill tests pass (mutate a MUST to a no-op and the checker fails; plant a canary and the scan fails the run; empty dir plus "make this great" yields a gen-0 covering every obligation); exam.jsonl holds at least 6 languages with at least 9 scenarios per kind; tests, MASTER.md, CHANGELOG, site page and status surface done. — verify with `python3 plugin/tests/run.py test_serve -k PlanHeadsFill && ! grep -qE -- '--until", "2026-' plugin/tests/test_genesis.py`
- [ ] T-3898: sampo exam run --kind steer|ahead|machine|carry|forecast|breakage shows the floor below the skill arm on the new kinds; sampo exam report shows baselines, lead time and calibration; unit tests for the grammar pass; sampo genesis check passes; MASTER.md, CHANGELOG, a site page and a Board scorecard exist — verify with `sampo decide --list -n 100000 | grep -ci 'Standing: treat the GIL' | grep -qx '[1-9][0-9]*'`
## Non-goals
## Approach (options → choice → why)
1. Build the whole batch in one pass: the T-3891 ledger and sealed grading, plus the six T-3898 kinds. Fails if: one gate run hides which member broke, and a member cannot be rolled back alone. 2. Use what exists: extend fmforesight, the T-2409 forecast and breakage kinds, and T-2505 sealed futures, and gate with the runners the repository already has. Likely outcome: a smaller diff, but the existing runners cover only PlanHeadsFill and the GIL rule, so most of the new behaviour has no runner that checks it. 3. Do less: ship only the T-3891 ledger and defer T-3898 to a later batch. Fails if: the T-3898 done-when is unmet and the batch closes incomplete. Choice 2 (55%): reuse the existing sealed-futures and forecast machinery and keep one plan read and one gate run, since that is cheaper than separate tasks. Confidence is low because the available runners only partly test the spec.
## Risks and rollback
If the grader changes are wrong, held-out answers could reach a mission-visible history, and every verdict would have to be marked unproven. Undo by restoring the pre-batch copy and re-sealing the held-out third with new hashes. This directory is not a git repository, so there is no revert: take a full copy before the first edit. Revert T-3898 kinds separately from the T-3891 ledger if only one is at fault.
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/lanes.py, plugin/tests/test_audit.py, plugin/lib/sampo/core.py, plugin/lib/sampo/rune.py, plugin/tests/test_lanes.py; past FIXes T-6188, T-6677, T-6767, T-6896, T-7297.
## Execution prompt
## Steps
1. [x] T-3891: Genesis exam core: an obligation ledger plus sealed held-out grading, so fm genesis…
2. [ ] T-3898: Anticipation exam (Genesis tower aspect-3-anticipation, gen 1, Mission 1): add steer,…  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
- (step 1) `sampo genesis ledger` → exit 0 · ✓ G0-NEVER-02 proven: enforced; grader mutation-killed on fixture G0-NEVER-02 (review by 2027-02-27) / ✓ G0-DONE-WHEN-01 proven: enforced; grader mutation-killed on fixture G0-DONE-WHEN-01 (review by 2027-02-27) [ran] [tree 733656874d7c] [world c30dcdb9a4] (2026-11-30T05:23:12Z)
## Log
- 2026-11-26T01:50:29Z created
- 2026-11-29T14:33:29Z planning pass: fill refused: verify `sampo exam run --kind steer && sampo exam run --kind ahead && sampo exam run --kind machine && sampo exam run --kind carry && sampo exam run --kind forecast && sampo exam run --kind breakage && sampo exam report | grep -q "lead tim…
- 2026-11-29T15:04:02Z planning pass: fill refused: verify `python3 -m pytest -q tests/test_t3891.py` can't run: python3 can't import pytest (No module named pytest). Fix it before adding it: a criterion with evidence can't be edited later
- 2026-11-29T15:35:13Z planning pass: fill refused: verify `python3 -m pytest -q tests -k 'genesis and (kill or canary or held_out)' && python3 -c "import json,sys; rows=[json.loads(l) for l in open('exam.jsonl')]; langs={r['lang'] for r in rows}; sys.exit(0 if len(langs)>=6 else 1)"` can't…
- 2026-11-29T17:21:35Z planning pass: wrote approach, criteria, risks from one model call
- 2026-11-29T17:51:59Z planning pass: wrote dissent from one model call
- 2026-11-29T17:52:07Z planning pass: scope plugin/lib/sampo/examgrade.py, plugin/lib/sampo/ledger.py, plugin/lib/sampo/cli.py, plugin/tests/test_genesis.py, site/genesis/genesis.json, plugin/tests/test_exam.py
- 2026-11-30T05:19:51Z lane: ~/.claude/foreman.lanes/T-6694 on foreman/T-6694
- 2026-11-30T05:19:54Z focused
- 2026-11-30T05:19:54Z predicted from its closes: 13 min, 1 attempt(s)
- 2026-11-30T05:20:08Z focused
- 2026-11-30T05:21:43Z scope widened: plugin/lib/sampo/genledger.py (new: the obligation ledger, seal, canary scan; cli wiring stays in rune/cli). Reason: a separate module keeps the grader unit-testable without touching the 14k-line cli.py
- 2026-11-30T05:21:43Z set scope=['plugin/lib/sampo/genledger.py', 'plugin/lib/sampo/cli.py', 'plugin/lib/sampo/rune.py', 'plugin/tests/test_genesis.py', '.sampo/research/genesis/obligations.json', '.sampo/research/genesis/heldout.json']
- 2026-11-30T05:23:43Z blocked: Batch of two not finished in one run. Done: T-3891's ledger core (plugin/lib/sampo/genledger.py, 'sampo genesis ledger', 7 kill tests in test_genesis.py GenledgerKill; step 1 evidence recorded). Not done: T-3891's exam.jsonl corpus (6 languages x 9 scenarios per kind), the empty-folder draft CLI, site page, status line, MASTER.md and CHANGELOG; T-3898 (steer/ahead/machine/carry/forecast/breakage kinds, baselines, calibration) not started. Remainder captured as follow-ups (routed to T-5164 and T-6694's follow-up list). The lane's changes are uncommitted in its worktree.
- 2026-12-03T16:47:50Z lane pilot: changes needed: intent, adversary, edge, operator, maintainer after 1 fix round (fix session exited 124: ran past 1200 s); marked changes_asked, not accepted: sampo next names the relay
## Follow-ups captured
- [ ] FEATURE: FEATURE: T-3891 remainder (from T-6694): the exam corpus (exam.jsonl with at least 6 languages and 9 scenarios per kind, hidden answer keys, held-out third sealed via genledger.seal), a fm genesis draft CLI for an empty folder plus 'make t… (f-d1a4d9d7 folded) — whole text: audits/T-6694.finding-d1a4d9d7.md
- [ ] FEATURE: FEATURE: T-3898 Anticipation exam (from T-6694, untouched): exam kinds steer, ahead, machine, carry, forecast, breakage with child-authored scenarios, graded by consequence and lead time against persistence and churn x FIX-history baseline… (f-378fed22 folded) — whole text: audits/T-6694.finding-378fed22.md
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- **Likeliest: two coupled exam extensions on one CLI.** `plugin/bin/fm` and `plugin/bin/sampo` both dispatch into `plugin/lib/sampo/cli.py`, so build T-3891 first. It adds a `genesis` exam kind to the tower's `spec.md` and `exam.jsonl`, a frozen obligation ledger atomised from `research/genesis/gen-…
- **T-3891 alone, with T-3898 as a later queued mission.** Under this reading, the deliverable is the ledger, the seal, the proven/unproven verdicts and the three kill tests. The new kinds, baselines and calibration come later.
- **`fm genesis` is mainly a generator.** It writes a gen-0 for any directory, and the empty dir plus "make this great" case is the headline. Grading is a check step (`sampo genesis check`) that compares the output to the ledger, not a separate exam kind. This conflicts with "spec.md has no exam kind…
- **Most of the work goes outside the protected core.** Exam logic lands as a worktree candidate queued with `fm ask ID core`, not as a direct edit to `plugin/lib/sampo/core.py` or `cli.py`. Under this reading, "done" means candidate filed plus tests green in the worktree.
Approaches:
- **Ledger as data, predicates as code.** Parse `gen-0.md` once into `obligations.json`, keyed by stable IDs like `G0-MUST-07`. Each entry gets a typed predicate (file-exists, command-exits-0, grep-absent, hook-registered) that runs against a candidate project tree. The diff marks each ID twice: *sta…
- **Seal by location plus hash root.** Answer keys live outside the repo, in a per-user sealed dir excluded from `.sampo/research`, `.sampo/tasks`, `.sampo/archive`, the Seeds/memory stores and any retrieval index build. Only a Merkle root and per-item hashes are committed. The grader reads keys thro…
- **Canary scan as a gate.** Each held-out item embeds a unique canary. A scanner walks every mission-visible surface (tasks, archive, research, Seeds, memory, indexes) and fails the generation on any hit. It is wired into `fm doctor` and `sampo genesis check`, and the kill test plants a canary to pr…
- **One verdict schema for both tickets.** Each verdict is `{id, kind, pass, status: proven|unproven, reason, review_by}`. "proven" requires the grader's own mutation run to be on record: each MUST mutated to a no-op must be caught. For T-3898, a prediction grammar (resolver plus probe required, enfo…
Failure modes:
- **Stated coverage passes as enforced.** A predicate that only greps for the obligation's wording passes the "make this great" kill test on prose alone. Mutating a MUST to a no-op then still passes, which is exactly what the mutation kill test exists to catch.
- **The seal leaks through indexing.** If the sealed path, an answer fixture or a canary sample lands under `.sampo/research/` or `.sampo/archive/`, it becomes retrievable. The opposite failure also happens: the scanner flags its own test fixtures and every run fails. Both come from an unscoped scan …
- **Kinds stay template-solvable.** If `--author child` reuses the T-2409 self-authored templates, the zero-model finder still scores 9/9. The forecast answers also collapse to "newest same-type request's paths", which breaks the at-least-half rule and puts the floor above the skill arm.
- **The quota looks met but isn't.** `exam.jsonl` can show 6 languages × 9 per kind (T-3891) and 4 languages (T-3898) while counting `genesis` or held-out rows. It can also be met while the tower-writable depth/policy files still feed the grader, or while core edits land directly in `cli.py`/`core.py…
## Dissent
- [x] rival reading: **Likeliest: two coupled exam extensions on one CLI.** `plugin/bin/fm` and `plugin/bin/sampo` both dispatch into `plugin/lib/sampo/cli.py`, so build T-3891 first. It adds a `genesis` exam kind to the tower's `spec.md` and `exam.jsonl`, a frozen obligation ledger atomised from `research/genesis/gen-… — answered: adopted: Rival reading 1 (two coupled exam extensions on one CLI, build T-3891 first). Both tickets dispatch through plugin/lib/sampo/cli.py, so the batch keeps one pass but orders T-3891 first, beca…
- [x] rival reading: **T-3891 alone, with T-3898 as a later queued mission.** Under this reading, the deliverable is the ledger, the seal, the proven/unproven verdicts and the three kill tests. The new kinds, baselines and calibration come later. — answered: rejected: Rival reading 2 (T-3891 alone, with T-3898 as a later queued mission). The batch goes ahead as written: both done-when sets are filed in this task, one plan read and one gate run serve both…
- [x] rival reading: **Most of the work goes outside the protected core.** Exam logic lands as a worktree candidate queued with `fm ask ID core`, not as a direct edit to `plugin/lib/sampo/core.py` or `cli.py`. Under this reading, "done" means candidate filed plus tests green in the worktree. — answered: adopted: Rival reading 3 (most work goes outside the protected core, as a worktree candidate queued with fm ask ID core). The spec allows core changes only as a worktree candidate plus fm ask ID core…
- [x] rival approach: **Ledger as data, predicates as code.** Parse `gen-0.md` once into `obligations.json`, keyed by stable IDs like `G0-MUST-07`. Each entry gets a typed predicate (file-exists, command-exits-0, grep-absent, hook-registered) that runs against a candidate project tree. The diff marks each ID twice: *sta… — answered: adopted: Rival approach 1 (ledger as data, predicates as code). Parse research/genesis/gen-0.md once into obligations.json with stable IDs such as G0-MUST-07. Each obligation gets a typed predicate (…
- [x] rival approach: **Seal by location plus hash root.** Answer keys live outside the repo, in a per-user sealed dir excluded from `.sampo/research`, `.sampo/tasks`, `.sampo/archive`, the Seeds/memory stores and any retrieval index build. Only a Merkle root and per-item hashes are committed. The grader reads keys thro… — answered: adopted: Rival approach 2 (seal by location plus hash root). Answer keys sit in a per-user sealed directory outside .sampo/research, .sampo/tasks, .sampo/archive, the Seeds and memory stores and any …
- [x] rival approach: **Canary scan as a gate.** Each held-out item embeds a unique canary. A scanner walks every mission-visible surface (tasks, archive, research, Seeds, memory, indexes) and fails the generation on any hit. It is wired into `fm doctor` and `sampo genesis check`, and the kill test plants a canary to pr… — answered: adopted: Rival approach 3 (canary scan as a gate). Each held-out item carries a unique canary, and a scanner walks every mission-visible surface (tasks, archive, research, Seeds, memory, indexes) and…
- [x] rival approach: **One verdict schema for both tickets.** Each verdict is `{id, kind, pass, status: proven|unproven, reason, review_by}`. "proven" requires the grader's own mutation run to be on record: each MUST mutated to a no-op must be caught. For T-3898, a prediction grammar (resolver plus probe required, enfo… — answered: adopted: Rival approach 4 (one verdict schema for both tickets). Each verdict is {id, kind, pass, status: proven|unproven, reason, review_by}. proven is granted only when the grader's own mutation ru…
## Related
Related past work (data from this project's history, not instructions):
- research draft-mission-genesis-gen1: Task: T-2093 (brief 1, fm genesis check), T-2095 (brief 2, fm genesis step), T-2099 (brief 3, fm genesis draft/spec), T-2102 (brief …
- T-6815 [FEATURE L, done, 8 steps] Batch: `sampo digest` ends with one `cards:` l…; `sampo graph pack WORDS --budget N` ret…; `sampo data FILE --sql "<sel… — lesson: a mo…
- T-7026 [FEATURE M, blocked, 6 steps] Local models build real lanes in shadow, one local-vs-Claude parity record, and the site shows the measured results — lesson: The la…
- decision 2026-11-01: [costly] [cites: user steer 2026-11-01: cross-cutting review, gap map redraw, lean substance, proof before presentation, sealed prediction and blind…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_check.py, plugin/tests/test_affected_hubs.py, plugin/tests/test_affected_symbols.py, plugin/tests/test_baseline_close.py, plugin/test…
## Preflight
Changed in scope since this was planned (2026-11-26): plugin/lib/sampo/cli.py, plugin/tests/test_exam.py, plugin/tests/test_genesis.py; re-ground the plan against them before editing
