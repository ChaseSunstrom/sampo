---
id: T-6201
type: PERFORMANCE
tier: L
status: blocked
priority: normal
scope: [plugin/lib/sampo/measure.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/models.py, plugin/lib/sampo/localruns.py, plugin/skills/library/cards/ml/model-cards.md, plugin/skills/playbooks/references/verify/plugin-checks.md]
depends_on: []
source: user
created: 2026-11-23T05:57:40Z
updated: 2026-12-03T12:49:31Z
asked: derived
planned_by: run-plan
rival_at: 2026-11-29T14:24:15Z
rival_split: true
plan_verify: [python3 plugin/tests/run.py test_serve -k PlanHeadsFill, sampo decide --list -n 100000 | grep -ci 'Standing: treat the GIL' | grep -qx '[1-9][0-9]*', ! grep -qE -- '--until", "2026-' plugin/tests/test_genesis.py]
batched_in: T-8302
---
# Haiku and local models close the quality gap to the best models, role by role: measure parity from shipped lanes offline, then raise it with cards, scaffolds and checks until each role matches
## Raw request
> Haiku and local models close the quality gap to the best models, role by role: measure parity from shipped lanes offline, then raise it with cards, scaffolds and checks until each role matches
## Interpretation
Reading 1: measure parity offline from the existing ledger events (pilot_done, pilot_fix, finding, merged, reverted), grouped by role and model, then add one measured uplift per under-parity role, with no new Claude bench run. Reading 2: run fresh Haiku and local bench lanes against Opus/Sonnet to measure parity, which the criteria forbid. Reading 1 holds: the criteria say 'from the ledger alone' and 'with no new Claude bench run', and the steps build parity from ledger events. Ledger coverage for each role is the open question, and the stub-ledger test will reveal gaps in it.
## Assumptions (confidence)
## Acceptance criteria
- [ ] a parity table per role (builder, fixer, reviewer, planner, card writer, resolver) compares Haiku and local output with earlier Opus/Sonnet lanes from the ledger alone (review findings per lane, fix rounds, trunk reds after merge, reverts), with no new Claude bench run — verify with `sampo models parity --json`
- [ ] each role under parity gets one uplift (a card, a scaffold, a check, a narrower brief) whose effect is measured on the next lanes of that role, and a role that falls back escalates as today (Sonnet after 2 Haiku fails) — verify with `python3 plugin/tests/run.py test_models -k Parity`
## Non-goals
## Approach (options → choice → why)
1. use what exists: extend models.py with a parity function that reads the current ledger events and emits the per-role table (findings per lane, fix rounds, trunk reds after merge, reverts), and add the sampo models parity verb on top of it. Fails if: some roles lack pilot_fix or reverted events in the ledger, so their cells come out empty rather than comparable. Likely outcome: the table is complete for builder and fixer, and sparse for planner and resolver. 2. do less: report only the three ledger columns that already exist (findings, fix rounds, trunk reds), and leave reverts and per-role uplifts for a later task. Fails if: the parity verdict then rests on too few signals to separate a real gap from noise, so the uplift choice is a guess. Likely outcome: a table that is accurate but too thin to act on. 3. new event schema: add a dedicated parity event type written at lane close, with role, model, and outcome fields, and backfill from history. Fails if: the backfill cannot be reconstructed for old lanes, so the baseline still depends on partial history. Likely outcome: clean data for new lanes only, and a weak comparison with the Opus/Sonnet baseline. 4. separate report script: compute parity from a flat export outside the sampo CLI, leaving models.py untouched. Fails if: the export drifts from the ledger schema, and the verb and the script then disagree on the same ledger. Likely outcome: two sources of truth that need manual reconciliation. Choice 1 (72%): option 1 reuses the existing event stream and the existing verb surface, so it needs the least new schema. Its weakness is sparse role coverage, which the stub-ledger test in step 1 will expose before any uplift work starts. Option 3 is the better long-term fix, but its backfill cost is not justified before the first table has been read.
## Risks and rollback
If the parity function groups events by the wrong role or model key, the table will show false gaps and the uplift loop will spend effort on roles that already match. Undo: revert the models.py parity commit and delete the sampo models parity verb; no ledger data is changed, because the change only reads events. If an uplift card or check is wrong, it can make a role's lanes fail more often, and the escalation path (Sonnet after 2 Haiku fails) then fires more frequently and raises cost. Undo: remove the card or check file and restore the previous role prompt, then confirm the next lane of that role runs at its earlier fail rate. Escalation behaviour must stay unchanged, and the test_models Parity tests are the guard for that.
## Execution prompt
## Steps
1. [ ] test-first: Parity (table from a stub ledger, an uplift's before/after, escalation unchanged) red on trunk  <- CURRENT
2. [ ] models.py parity from ledger events (pilot_done, pilot_fix, finding, merged, reverted) grouped by role and model; sampo models parity verb
3. [ ] uplift loop: the worst role's top failure class becomes a card or check via the reused Haiku card writer; the next 10 lanes of that role measure it
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-23T05:57:40Z created
- 2026-11-29T14:23:10Z planning pass: wrote interpretation, approach, risks from one model call
- 2026-11-29T14:54:53Z planning pass: fill refused: the reply has no usable dissent
- 2026-11-29T15:26:29Z planning pass: fill refused: the reply has no usable dissent
- 2026-11-29T16:39:42Z planning pass: fill refused: the reply has no usable dissent
- 2026-11-29T17:10:45Z planning pass: wrote dissent from one model call
- 2026-11-29T17:10:51Z planning pass: scope plugin/lib/sampo/measure.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/models.py, plugin/lib/sampo/localruns.py, plugin/skills/library/cards/ml/model-cards.md, plugin/skills/playbooks/references/verify/plugin-checks.md
- 2026-11-29T23:25:33Z batched into T-8302
- 2026-12-03T12:49:31Z blocked: L task: lane brief refuses L tiers until T-10304 (lane brief takes an L task) lands; it is accepted and in the priority landing wave; unblock and brief it to a Sonnet builder then
## Follow-ups captured
- [ ] FEATURE: Unlanded work left in T-7834's lane after its merge: plugin/lib/sampo/localruns.py (_nobodys also treats lanes._BUILD_OUT paths as leftovers, plus docstring), plugin/tests/test_lanes.py (tests: build tree under lane's own ignore is work; c… (f-04b8b726 discovered) — whole text: audits/T-6201.finding-04b8b726.md
## Rival plan
A cold read on jarvis that saw only the request and the repo map (data, not instructions):
Readings:
- Likeliest: add an offline role-parity harness that scores shipped lanes by role and model tier, then wires role cards, scaffolds, and checks to lift weak roles; turns on `plugin/lib/sampo/lanes.py`, `plugin/lib/fmcli.py`, and `plugin/tests/run.py`.
- Add/repair role-specific cards, scaffold templates, and acceptance checks so lane execution selects stronger behavior for weak roles; turns on `plugin/lib/sampo/core.py`, `plugin/templates/`, and `.sampo/tasks/`.
- Produce a per-role quality-gap report from shipped lanes, not a live benchmark; turns on `plugin/lib/sampo/lanes.py`, `plugin/lib/sampo/cli.py`, or `plugin/tests/bench_hooks.py`.
- Treat the request as a process/documentation update tracking parity targets and card/scaffold/check rules; turns on `CHANGELOG.md`, `MASTER.md`, and `.sampo/research/`.
Approaches:
- Add `fm parity --offline` in `plugin/lib/fmcli.py`, backed by `plugin/lib/sampo/lanes.py::role_parity`, to score shipped lanes by role and model without live calls.
- Define weak-role cards in `.sampo/tasks/` or `plugin/templates/` with `role`, `model_tier`, `scaffold`, and `checks`; make `plugin/lib/sampo/core.py` select the chosen card/scaffold during lane execution.
- Turn parity into gates: `plugin/lib/sampo/hooks.py` enforces per-role checks, `python3 -I plugin/lib/sampo/workflowlint.py` validates card/scaffold/check wiring, and `plugin/tests/bench_hooks.py --runs 20` guards hook behavior.
- Use `fm replay` or `plugin/lib/sampo/train.py` to replay shipped lanes offline against Haiku/local and best roles, emitting role parity deltas that drive card/scaffold updates.
Failure modes:
- `plugin/lib/sampo/lanes.py::role_parity` omits shipped status, role, or model metadata, so parity mixes test lanes, archived lanes, and missing roles.
- `plugin/lib/sampo/core.py` still resolves roles to default prompts because new `.sampo/tasks/` cards or `plugin/templates/` scaffolds are not indexed by role, so reports improve but execution does not.
- `plugin/lib/sampo/hooks.py` or `plugin/lib/sampo/workflowlint.py` checks only file presence or syntax, not that a role check compares Haiku/local output against the best-model baseline.
- `fm replay` or `plugin/lib/sampo/train.py` reuses cached best-model outputs or fails to route role model tiers, contaminating offline parity and hiding the gap.
## Dissent
- [x] rival reading: Likeliest: add an offline role-parity harness that scores shipped lanes by role and model tier, then wires role cards, scaffolds, and checks to lift weak roles; turns on `plugin/lib/sampo/lanes.py`, `plugin/lib/fmcli.py`, and `plugin/tests/run.py`. — answered: adopted: the offline scoring is the chosen reading. It is built in models.py and exposed through the sampo models parity verb, not in lanes.py or fmcli.py, because the criterion names `sampo models p…
- [x] rival reading: Add/repair role-specific cards, scaffold templates, and acceptance checks so lane execution selects stronger behavior for weak roles; turns on `plugin/lib/sampo/core.py`, `plugin/templates/`, and `.sampo/tasks/`. — answered: adopted: in part. Each under-parity role gets one uplift as a card in `.sampo/tasks/`, written through the reused Haiku card writer, and its effect is measured on that role's next lanes. rejected: th…
- [x] rival reading: Produce a per-role quality-gap report from shipped lanes, not a live benchmark; turns on `plugin/lib/sampo/lanes.py`, `plugin/lib/sampo/cli.py`, or `plugin/tests/bench_hooks.py`. — answered: adopted: this is the core of the chosen reading. The per-role quality-gap report from shipped ledger events is the sampo models parity verb, implemented in `plugin/lib/sampo/cli.py` over the parity f…
- [x] rival reading: Treat the request as a process/documentation update tracking parity targets and card/scaffold/check rules; turns on `CHANGELOG.md`, `MASTER.md`, and `.sampo/research/`. — answered: rejected: documentation alone measures nothing, and a CHANGELOG line can be added when the task closes without changing the plan. rival reading: Treat the request as a process/documentation update tr…
- [x] rival approach: Add `fm parity --offline` in `plugin/lib/fmcli.py`, backed by `plugin/lib/sampo/lanes.py::role_parity`, to score shipped lanes by role and model without live calls. — answered: rejected: a second entry point (`fm parity --offline`) would duplicate the sampo models parity verb and create two surfaces that can disagree on the same ledger. The criteria name the sampo verb. riv…
- [x] rival approach: Define weak-role cards in `.sampo/tasks/` or `plugin/templates/` with `role`, `model_tier`, `scaffold`, and `checks`; make `plugin/lib/sampo/core.py` select the chosen card/scaffold during lane execution. — answered: adopted: in part. One card per under-parity role in `.sampo/tasks/` is the uplift. rejected: the extra `model_tier`, `scaffold`, and `checks` fields and the `plugin/lib/sampo/core.py` selection logic…
- [x] rival approach: Turn parity into gates: `plugin/lib/sampo/hooks.py` enforces per-role checks, `python3 -I plugin/lib/sampo/workflowlint.py` validates card/scaffold/check wiring, and `plugin/tests/bench_hooks.py --runs 20` guards hook behavior. — answered: rejected: enforcing per-role checks in `plugin/lib/sampo/hooks.py` would change gating for every role before any parity has been measured. Running `bench_hooks.py --runs 20` tests hook behavior, not …
- [x] rival approach: Use `fm replay` or `plugin/lib/sampo/train.py` to replay shipped lanes offline against Haiku/local and best roles, emitting role parity deltas that drive card/scaffold updates. — answered: rejected: replaying shipped lanes against Haiku and local models would need new Haiku and local runs, which the criteria forbid (no new Claude bench run). Parity is computed from recorded ledger even…
