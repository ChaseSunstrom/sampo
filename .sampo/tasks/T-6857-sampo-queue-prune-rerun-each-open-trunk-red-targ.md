---
id: T-6857
type: FEATURE
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-26T01:52:16Z
updated: 2026-12-03T18:44:46Z
asked: derived
rival_at: 2026-12-03T18:43:56Z
rival_split: true
---
# Sampo queue prune: rerun each open 'trunk red'/'target regressed'/test-gap item's own…
## Raw request
> FEATURE: sampo queue prune: rerun each open 'trunk red'/'target regressed'/test-gap item's own check on today's trunk and close the ones now passing with that run as evidence; then a Haiku pass compares each remaining item with the code and closes ones already built (evidence: file:line); report counts before/after
## Interpretation
Reading 1 (chosen): a new verb `sampo queue --prune [--apply] [--json]` in plugin/lib/sampo/cli.py (cmd_queue), logic in a new module plugin/lib/sampo/queueprune.py. Pass 1 (cheap, no model): for every open (captured or planned, not active, not closed) task that is a trunk red (meta trigger trunk-red, eco.TRUNK_RED), an outcome-target regression (title starts with targets.PREFIX) or a test-gap capture, rerun the item's own check (its criteria verify commands; for a target item the target's own reading via targets.evaluate) on today's trunk through c.run_command; one that now passes closes (sampo task drop --done-in style close as already done, with the passing run recorded as the reason and evidence). Pass 2 (Haiku, only on the items left): one batched `claude -p --model haiku` call (gated like the other headless starts) compares each remaining item with the code and answers built or open with file:line evidence; a built answer closes the item only if the cited file:line exists and the cited line is readable (checked by code, never trusted), otherwise it stays. The default is a dry run printing the plan; --apply closes. It prints counts before and after (open items, per class, closed by rerun, closed by Haiku, left). Reading 2 (ruled out): a background sentinel that closes stale items on every land, because the request names a verb with a before/after report and a Haiku pass run on demand, and trunk_red looks in train.py (look_red) already cover the land-time case; a second always-on closer would race the land lock.
## Assumptions (confidence)
## Acceptance criteria
- [ ] sampo queue --prune rerun pass: with three open fixtures (a trunk-red FIX whose verify now exits 0, one whose verify still fails, a target-regressed capture whose reading is now fine) the dry run lists the first and third as closable and the second as left, --apply closes exactly those two with the passing run as the close reason, and the output reports open counts before and after — verify with `python3 plugin/tests/run.py test_queue_prune`
- [ ] sampo queue --prune Haiku pass: with a stubbed model answer, an item judged built with a real file:line is closed with that evidence, one judged built with a missing file or line out of range stays open, malformed model output closes nothing, and --prune without --apply never closes anything — verify with `python3 plugin/tests/run.py test_queue_prune`
- [ ] the verb is listed in sampo queue --help and in the docs/changelog gates the repo runs — verify with `python3 plugin/tests/run.py test_docs`
## Non-goals
## Approach (options → choice → why)
Option 1: new queueprune.py with pure functions (select open candidates by trigger/title, rerun checks with run_command, parse a Haiku JSON answer, verify file:line, close via the same close path as sampo task drop --done-in/--reason), wired as `sampo queue --prune`; the model call is injectable (a function argument, an env stub for tests) so the tests never spawn claude. likely outcome: red test today (the flag does not exist), green after; counts before/after printed; Haiku pass cheap (one batched call). Option 2: use-what-exists: extend eco.sweep (fm sweep) or train.look_red to also close passing items. likely outcome: sweep closes FIX by pattern only and look_red is land-scoped, so neither reruns each item's own check nor reports counts; bolting on mixes concerns. Option 3: do-less: only the rerun pass, no Haiku pass. fails if: items that were built by another task without a check that goes green (test-gap captures, features) stay open forever, which is most of the backlog the request names. Option 4: run Haiku first on every item. fails if: it costs a model call per item and trusts a model claim as evidence, where a rerun of the item's own check is free and conclusive. Choice 1 (75%): rerun first (free, conclusive evidence), Haiku second on the remainder with its file:line checked by code, injectable for tests, dry-run by default so a bad pass closes nothing.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Write plugin/tests/test_queue_prune.py first (fixtures for the rerun pass and the stubbed Haiku pass; red today because --prune does not exist)  <- CURRENT
2. [ ] Add plugin/lib/sampo/queueprune.py: candidate selection (trigger trunk-red, targets.PREFIX title, test-gap captures), the rerun pass via c.run_command, the batched Haiku pass behind an injectable model call with file:line verified by code, and the close helper reusing the sampo task drop path with the run as the reason
3. [ ] Wire --prune/--apply into cmd_queue and its parser in cli.py (dry run by default, --json, counts before and after), then add the help line, a CHANGELOG entry and the docs the gates name
4. [ ] Run the new tests and the docs/help gates, then sampo queue --prune (dry run) once on this repo to see real counts
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_queue_prune` → ✗ exit 1 · run.py: no test matches test_queue_prune [ran] [world c30dcdb9a4] (2026-12-03T18:44:46Z)
- (ac 2) `python3 plugin/tests/run.py test_queue_prune` → ✗ exit 1 · run.py: no test matches test_queue_prune [ran] [world c30dcdb9a4] (2026-12-03T18:44:46Z)
## Log
- 2026-11-26T01:52:16Z created
## Follow-ups captured
## Rival plan
A cold read on jarvis that saw only the request and the repo map (data, not instructions):
Readings:
- New `sampo queue prune` CLI operation in `plugin/lib/sampo/cli.py` / `plugin/bin/sampo`: select open queue items in `.sampo/tasks/` or `plugin/lib/sampo/lanes.py` whose status/kind is `trunk red`, `target regressed`, or `test-gap`; rerun each item’s own check on current trunk (`HEAD edfdf46c`); clo…
- A post-HEAD-move maintenance job wired into `plugin/lib/sampo/hooks.py` or `plugin/lib/fmguard.py`: after trunk moves, automatically prune stale queue items in `.sampo/tasks/`, update lane/archive state, and log or publish before/after counts without requiring a manual command.
- A Foreman UI / web action in `mods/foreman-ui` or `plugin/templates/web/index.html`: the user clicks “prune queue”, the UI calls a backend endpoint backed by `plugin/lib/sampo/lanes.py`, and the rendered queue updates with before/after counts and evidence links.
- A report-only or dry-run audit: rerun the selected checks and Haiku-compare remaining items, but write evidence/candidate closures only unless an explicit `--close` flag mutates `.sampo/tasks/` or lane state.
Approaches:
- Add a `queue prune` dispatch in `plugin/lib/sampo/cli.py` to a new `prune_queue` helper, probably in `plugin/lib/sampo/lanes.py` or `plugin/lib/sampo/core.py`; load the current open item set from `.sampo/tasks/` / lane store, filter to `trunk red`, `target regressed`, and `test-gap`, and capture a …
- Rerun each selected item’s recorded `check` through the existing checker path in `plugin/lib/sampo/hooks.py` / `plugin/lib/sampo/core.py` against today’s trunk; on success, call the existing close/archive behavior in `plugin/lib/sampo/lanes.py` and append run evidence such as command, exit code, ou…
- For items still open after the check pass, run a Haiku pass through the existing LLM/agent path in `plugin/agents/` or `plugin/hooks/`; prompt with the item spec plus targeted repo slices and require structured `file:line` evidence, then validate the claimed path/line exists in the working tree bef…
- Produce the report from the same open-item query used by the prune pass: recompute after-state from `plugin/lib/sampo/lanes.py`, report before/after counts by kind/status, and separate closed IDs into `check-passed` and `haiku-built` evidence buckets.
Failure modes:
- An item’s “own check” is missing, stale, or not executable because the task record lacks a valid command/path; the build must treat missing check or failed runner as not-closeable rather than defaulting to pass, keyed to the task schema and `plugin/lib/sampo/lanes.py` item fields.
- The Haiku pass hallucinates `file:line` evidence; closing without validating the referenced path, line, and code context can silently remove unresolved work, so the build needs a repository read-back step before any `close_item` call.
- The checks run against a dirty local worktree, detached checkout, or old worktree instead of “today’s trunk”; `plugin/lib/sampo/hooks.py`’s check runner must pin the intended commit or clean worktree behavior, otherwise results for `HEAD edfdf46c` are unreliable.
- Prune mutates `.sampo/tasks/` or `.sampo/archive/` by direct file edits or uses a stale before-snapshot; that can bypass lane invariants, corrupt counts, or fail `plugin/lib/sampo/workflowlint.py` / `plugin/tests/run.py`, so it should use existing close/archive APIs and recompute after-state from t…
## Dissent
- [x] rival reading: A post-HEAD-move maintenance job wired into `plugin/lib/sampo/hooks.py` or `plugin/lib/fmguard.py`: after trunk moves, automatically prune stale queue items in `.sampo/tasks/`, update lane/archive state, and log or publish before/after counts without requiring a manual command. — answered: rejected: the request names an on-demand verb with a before/after report; an always-on post-move job would race the land lock and look_red already covers the land-time case
- [x] rival reading: A Foreman UI / web action in `mods/foreman-ui` or `plugin/templates/web/index.html`: the user clicks “prune queue”, the UI calls a backend endpoint backed by `plugin/lib/sampo/lanes.py`, and the rendered queue updates with before/after counts and evidence links. — answered: rejected: a UI action is a later surface over the same verb; this task ships the CLI core the UI would call
- [x] rival reading: A report-only or dry-run audit: rerun the selected checks and Haiku-compare remaining items, but write evidence/candidate closures only unless an explicit `--close` flag mutates `.sampo/tasks/` or lane state. — answered: adopted: the plan's default is a dry run that lists closable items; --apply is the explicit flag that closes, and criterion 2 asserts --prune alone closes nothing
- [x] rival approach: Rerun each selected item’s recorded `check` through the existing checker path in `plugin/lib/sampo/hooks.py` / `plugin/lib/sampo/core.py` against today’s trunk; on success, call the existing close/archive behavior in `plugin/lib/sampo/lanes.py` and append run evidence such as command, exit code, ou… — answered: adopted: pass 1 reruns each item's own recorded verify commands through c.run_command and closes through the existing drop path with the passing run as the reason
- [x] rival approach: For items still open after the check pass, run a Haiku pass through the existing LLM/agent path in `plugin/agents/` or `plugin/hooks/`; prompt with the item spec plus targeted repo slices and require structured `file:line` evidence, then validate the claimed path/line exists in the working tree bef… — answered: adopted: pass 2 is one batched Haiku call on the remainder with structured file:line answers, and the cited path and line are verified by code before any close (plan step 2, criterion 2)
- [x] rival approach: Produce the report from the same open-item query used by the prune pass: recompute after-state from `plugin/lib/sampo/lanes.py`, report before/after counts by kind/status, and separate closed IDs into `check-passed` and `haiku-built` evidence buckets. — answered: adopted: counts before and after come from one open-item selection used by both passes, split into closed by rerun, closed by Haiku and left (criterion 1)
