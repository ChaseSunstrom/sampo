---
id: T-8336
type: FIX
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/pilotsig.py, plugin/tests/test_lanepilot_trigger.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/bus.py, plugin/agents/fm-builder.md]
depends_on: []
source: discovered
created: 2026-11-29T23:26:13Z
updated: 2026-12-01T03:32:27Z
asked: derived
batch: [T-6890, T-6981, T-7116, T-7482, T-7522, T-7542, T-7887]
inferred_deps: [T-6187, T-6387]
---
# Batch: Review findings left on T-6168 after it…; Review findings left on T-6967 after it…; Review findings left on T-63…
## Raw request
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-6890 no ANDON.md is tracked at the repo root, and a speed check finds a child started through a function reference such as git = subprocess.run followed by git([...]) — verify with `python3 plugin/tests/run.py test_lanes`
- [ ] T-6981 a busy project lock at _unask is retried by _locked, so a fix round still returns, and the test asserts the retry the code does — verify with `python3 plugin/tests/run.py test_lanepilot_trigger`
- [ ] T-7116 the repo root has no stray ANDON.md in the change, and the lane hold text on a removal says a removal is held, not a launch — verify with `python3 plugin/tests/run.py test_lanes`
- [ ] T-7482 fm-builder.md does not say both to write and not to write commit trailers, and the contract names the lease take command for an out-of-scope file — verify with `python3 plugin/tests/run.py test_builder`
- [ ] T-7482 the ContractAsksForTrailers test asserts what its name says, and the pilot's commit amend is covered by a test — verify with `python3 plugin/tests/run.py test_close_fields_trailer`
- [ ] T-7522 a MultiEdit whose later edit's old text occurs more than once in the file is refused by the lease check — verify with `python3 plugin/tests/run.py test_bus`
- [ ] T-7542 a changed file in the batch names every edit's text for the lease check, with a test for the duplicate-text case — verify with `python3 plugin/tests/run.py test_bus`
- [ ] T-7887 the batch's shared test modules pass with every new test from the eight members — verify with `python3 plugin/tests/run.py test_lanepilot_trigger test_lanes test_builder test_bus`
## Non-goals
## Approach (options → choice → why)
Scope: each finding is checked against the named line in its current form first; several have moved (the stray ANDON.md is no longer in the tree; the T-6981 _unask call site at pilotsig.py:1256 already runs under _locked). Areas: the pilot unask lock (plugin/lib/sampo/pilotsig.py _unask near line 633, call near 1256), the speed spawn check for a function reference (plugin/lib/sampo/lanes.py SPEED_SPAWN near line 4442, the 3497 example), the builder contract (plugin/agents/fm-builder.md lines 66, 78, 110), the MultiEdit lease check (plugin/lib/sampo/bus.py _unseen near line 499, its use near 765 and 964), and the pilot test (plugin/tests/test_lanepilot_trigger.py).  Options: 1. Fix every MEDIUM and LOW finding of all eight members in one pass, test-first. Fails if: the builder contract, bus and pilot changes share one gate run, so one red class blocks eight members. 2. Do less: fix the MEDIUM findings that change behaviour (the unask retry test that asserts a retry the code lacks, the builder contract contradiction on trailers, the MultiEdit duplicate-text lease, the spawn-through-a-reference gap) and close the ones already fixed with their current line as evidence. Log the LOW wording and naming items. Likely outcome: each user-visible defect has a test, and the stale findings are closed with evidence. 3. Use what exists: the test for the unask retry reuses the _locked helper already at pilotsig.py:1256, and the spawn check reuses SPEED_SPAWN_WORD; the MultiEdit check reuses _unseen with the existing 'every' flag. Fails if: a function-reference spawn needs a name the word list does not cover. Likely outcome: each fix is a few lines. 4. Do nothing: keep each finding open. Fails if: the builder reads both an instruction to write trailers and one not to write them. 5. Revert the lane's unrequested behaviour changes (the pilot amending a builder commit before review, lanes.py:1194) without a test that holds the old amend. Fails if: the amend is what keeps the M or L trailer complete.  Choice 2 (60%): option 2 keeps each behaviour-changing MEDIUM with its test, closes stale findings with evidence, and logs the wording items. Option 5 is ruled out for now because the amend is load-bearing for trailers.
## Risks and rollback
Affected: the pilot's fix round (a wrong retry hides a lock failure), the builder contract (a wrong instruction changes every builder's commits), and the lease check (a MultiEdit that passes unseen can overwrite another lane's edit). Rollback: revert the merge commit of this task; the pilot, contract, bus and speed changes are separate and can be reverted one at a time.
## Execution prompt
## Steps
1. [ ] Read each named line at its current position and close a finding that a passing test already covers, with that evidence. Write the failing tests for each remaining member first, grouped by module.  <- CURRENT
2. [ ] T-6981 and T-6890: in plugin/tests/test_lanepilot_trigger.py keep the retry test only if _unask (plugin/lib/sampo/pilotsig.py near 633) retries through _locked; in plugin/lib/sampo/lanes.py extend the speed spawn check to a function reference.
3. [ ] T-7116 and T-7482: correct plugin/agents/fm-builder.md so trailers are written once and the lease command is named for an out-of-scope file; fix plugin/tests/test_close_fields_trailer.py's name and assertions to match.
4. [ ] T-7522 and T-7542: in plugin/lib/sampo/bus.py make _unseen refuse a MultiEdit whose later old text is not unique in the file as read; test in plugin/tests/test_bus.py.
5. [ ] Run each member's new tests with -k only, then the full gates and one review at close.
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-29T23:26:13Z created
- 2026-12-01T03:32:27Z set scope=['plugin/lib/sampo/pilotsig.py', 'plugin/tests/test_lanepilot_trigger.py', 'plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/bus.py', 'plugin/agents/fm-builder.md']
## Follow-ups captured
