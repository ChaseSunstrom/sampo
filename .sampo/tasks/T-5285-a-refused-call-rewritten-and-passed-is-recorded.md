---
id: T-5285
type: FEATURE
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/risk.py, plugin/tests/test_false_refusals.py]
depends_on: []
source: user
created: 2026-11-19T06:13:29Z
updated: 2026-11-25T18:01:42Z
parent: T-4332
big_key: record
big_sig: 77d3941c
harness_plan: big
lane: ~/.claude/foreman.lanes/T-5285
builder_model: haiku
lane_branch: foreman/T-5285
base: d9ea18a014a228e07c1f385906cbabb1674a4336
base_tree: 7c42f6fc033360d176ff519859a0438d8a1c4b6c
predict_minutes: 32
predict_attempts: 1
plan0_at: 2026-11-25T17:27:49Z
plan0_scope: [plugin/lib/sampo/risk.py, plugin/tests/test_false_refusals.py]
lane_started: 2026-11-25T17:27:53Z
review_tree: d6d18c1cd9ed
ptier: normal
ptier_why: claimed M; 4 files; 208 changed lines; no linked test for plugin/lib/sampo/risk.py
verified: strong
unproven: [docs]
---
# A refused call rewritten and passed is recorded as a false refusal
## Raw request
> Child record of T-4332 (The mined guard batch): A refused call rewritten and passed is recorded as a false refusal
## Interpretation
T-4332's Design, the interfaces this child touches:
- interface: risk.note_block and risk.forgive in plugin/lib/sampo/risk.py already decide that an allowed call is the rewrite of a refused one (T-3752, T-4742 pick and _rewrite); the record reuses that matching and never adds a second one
- decision: a rule with 3 or more false refusals in 7 days files one FIX in the Sampo project itself (c.foreman_home, as bench.capture_findings does), once per rule, marked confirm, naming the rule and its counts and never a command. It starts on the pass that records the third (forgive, after its event), detached as announce starts its notice (_spawn_tell), so no hook loads briefs. Not from announce: it returns unless the project is at full autonomy (risk.py:693) and runs on the block, before any rewrite is known. Not from the SessionStart collision line: that read is caches only (hooks.py:1151)
## Assumptions (confidence)
## Acceptance criteria
- [x] a block the same session rewrote and passed is one guard_false_refusal event in any category but credentials and self-authorize, also past the refund cap, counted once, never after a focus or grant lifted it, never with command text, the refund of a spending block unchanged, and sampo risk shows the week per rule — verify with `python3 plugin/tests/run.py test_false_refusals`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/core.py, plugin/lib/sampo/hooks.py, docs/map/files-lib-3.md, plugin/tests/test_risk_collisions.py, plugin/tests/test_risk.py.
## Execution prompt
## Steps
1. [ ] note_block keeps every category but credentials and self-authorize, with the focus and grants at block time, and a non-spending block never pushes a spending one out of the PENDING_KEEP window  <- CURRENT
2. [x] forgive logs guard_false_refusal (category, rule) to the project ledger on each match, before the half-cap refund check, and settles the entry once whether or not the point comes back
3. [x] collisions and sampo risk show the week of false refusals per rule beside its blocks
## Resume here
<!-- auto -->
- 2026-11-25T17:53:14Z steps 3/3 done
- git: foreman/T-5285; 3 uncommitted: plugin/lib/sampo/risk.py, plugin/tests/test_risk_collisions.py, plugin/tests/test_false_refusals.py
- touched since last checkpoint: plugin/tests/test_false_refusals.py
## Docs impact
README.md: rewrite-pass rule now logs guard_false_refusal and sampo risk shows it per rule
## Verification evidence
- (ac 1) `timeout 900 python3 plugin/tests/run.py test_false_refusals 2>&1 | tail -60` → ✗ exit 1 · Ran 9 tests in 29.2s (1 jobs, 16 at a time; slowest: FalseRefusals 4s; cpu 8.9 s) / FAILED (1 classes: test_false_refusals.FalseRefusals) [ran] [tree 1a186fc3d807] [world c30dcdb9a4] (2026-11-25T17:30:57Z)
- (step 1) `cd plugin/tests && python3 -m unittest test_false_refusals test_risk test_risk_collisions` → exit 0 · OK / <sys>:0: ResourceWarning: unclosed file <_io.TextIOWrapper name='/tmp/fmfork-2687024-gizmd9z4/.runlock' mode='w' encoding='UTF-8'> [ran] [tree a19d07727009] [world c30dcdb9a4] (2026-11-25T17:48:19Z)
- (step 2) `cd plugin/tests && python3 -m unittest test_false_refusals` → exit 0 · Ran 9 tests in 2.552s / OK [ran] [tree a19d07727009] [world c30dcdb9a4] (2026-11-25T17:48:25Z)
- (step 3) `cd plugin/tests && python3 -m unittest test_risk_collisions test_false_refusals` → exit 0 · OK / <sys>:0: ResourceWarning: unclosed file <_io.TextIOWrapper name='/tmp/fmfork-2734649-6l2eg7f3/.runlock' mode='w' encoding='UTF-8'> [ran] [tree a19d07727009] [world c30dcdb9a4] (2026-11-25T17:48:49Z)
- (step 2) `cd plugin/tests && python3 -m unittest test_false_refusals test_risk test_risk_collisions` → ✗ exit 1 · FAILED (failures=1) / <sys>:0: ResourceWarning: unclosed file <_io.TextIOWrapper name='/tmp/fmfork-2776232-ujpq3plb/.runlock' mode='w' encoding='UTF-8'> [ran] [tree 9966c4bba897] [world c30dcdb9a4] (2026-11-25T17:49:28Z)
- (step 2) `cd plugin/tests && python3 -m unittest test_false_refusals test_risk test_risk_collisions` → exit 0 · OK / <sys>:0: ResourceWarning: unclosed file <_io.TextIOWrapper name='/tmp/fmfork-2831350-_k1tyvac/.runlock' mode='w' encoding='UTF-8'> [ran] [tree d6d18c1cd9ed] [world c30dcdb9a4] (2026-11-25T17:50:11Z)
- (step 3) `cd plugin/tests && python3 -m unittest test_false_refusals test_risk test_risk_collisions` → exit 0 · OK / <sys>:0: ResourceWarning: unclosed file <_io.TextIOWrapper name='/tmp/fmfork-2881105-0wo9vxn3/.runlock' mode='w' encoding='UTF-8'> [ran] [tree d6d18c1cd9ed] [world c30dcdb9a4] (2026-11-25T17:50:40Z)
- (step 1) `cd plugin/tests && python3 -m unittest test_false_refusals test_risk test_risk_collisions` → exit 0 · OK / <sys>:0: ResourceWarning: unclosed file <_io.TextIOWrapper name='/tmp/fmfork-2928557-eaa3cxrn/.runlock' mode='w' encoding='UTF-8'> [ran] [tree d6d18c1cd9ed] [world c30dcdb9a4] (2026-11-25T17:51:12Z)
- (audit intent) `sampo:fm-reviewer a2adb94c90ba7a007` → approve with nits, 0 findings [tree d6d18c1cd9ed] (2026-11-25T17:54:32Z)
- (audit adversary) `sampo:fm-reviewer a2adb94c90ba7a007` → approve with nits, 0 findings [tree d6d18c1cd9ed] (2026-11-25T17:54:32Z)
- (audit edge) `sampo:fm-reviewer a2adb94c90ba7a007` → approve with nits, 1 finding [tree d6d18c1cd9ed] (2026-11-25T17:54:32Z)
- (step 2) `cd plugin/tests && python3 -m unittest test_false_refusals test_risk test_risk_collisions` → exit 0 · OK / <sys>:0: ResourceWarning: unclosed file <_io.TextIOWrapper name='/tmp/fmfork-3213582-7cy22guf/.runlock' mode='w' encoding='UTF-8'> [ran] [tree 81cc4a78e537] [world c30dcdb9a4] (2026-11-25T17:55:21Z)
- (step 3) `cd plugin/tests && python3 -m unittest test_false_refusals test_risk test_risk_collisions` → exit 0 · OK / <sys>:0: ResourceWarning: unclosed file <_io.TextIOWrapper name='/tmp/fmfork-3246280-ley_mc8s/.runlock' mode='w' encoding='UTF-8'> [ran] [tree 81cc4a78e537] [world c30dcdb9a4] (2026-11-25T17:55:52Z)
- (step 1) `cd plugin/tests && python3 -m unittest test_false_refusals test_risk test_risk_collisions` → exit 0 · OK / <sys>:0: ResourceWarning: unclosed file <_io.TextIOWrapper name='/tmp/fmfork-3271328-xndb95xw/.runlock' mode='w' encoding='UTF-8'> [ran] [tree 81cc4a78e537] [world c30dcdb9a4] (2026-11-25T17:56:20Z)
- (audit intent) `the reviewer's report` → clean [tree 81cc4a78e537] (2026-11-25T17:56:30Z)
- (audit adversary) `the reviewer's report` → clean [tree 81cc4a78e537] (2026-11-25T17:56:30Z)
- (audit edge) `the reviewer's report` → clean [tree 81cc4a78e537] (2026-11-25T17:56:30Z)
- (step 1) `cd plugin/tests && python3 -m unittest test_false_refusals test_risk test_risk_collisions` → exit 0 · OK / <sys>:0: ResourceWarning: unclosed file <_io.TextIOWrapper name='/tmp/fmfork-3384464-989cpxw8/.runlock' mode='w' encoding='UTF-8'> [ran] [tree 52a1b130338e] [world c30dcdb9a4] (2026-11-25T17:58:18Z)
- (ac 1) `python3 plugin/tests/run.py test_false_refusals` → exit 0 · Ran 10 tests in 25.1s (1 jobs, 16 at a time; slowest: FalseRefusals 5s; cpu 20.7 s) / OK [ran] [tree 52a1b130338e] [world c30dcdb9a4] (2026-11-25T17:59:06Z)
- (audit edge) `intent, edge, adversary: fm-reviewer pass; edge finding fixed test-first; test_false_refusals, test_risk and test_risk_collisions (86 tests) OK; test_hooks DurableWrites error also on base` → unreadable grant state at block and pass logs nothing (test-first) [tree 52a1b130338e] (2026-11-25T17:59:06Z)
- (audit adversary) `intent, edge, adversary: fm-reviewer pass; edge finding fixed test-first; test_false_refusals, test_risk and test_risk_collisions (86 tests) OK; test_hooks DurableWrites error also on base` → no findings; redacted segment as spending blocks already store [tree 52a1b130338e] (2026-11-25T17:59:06Z)
- (audit intent) `intent, edge, adversary: fm-reviewer pass; edge finding fixed test-first; test_false_refusals, test_risk and test_risk_collisions (86 tests) OK; test_hooks DurableWrites error also on base` → all acceptance criteria met in code and tests [tree 52a1b130338e] (2026-11-25T17:59:06Z)
- (step 1) `sampo prove --docs` → ✗ exit 1 · · unproven site/genesis/moonshot.md: subcommand sampo demo: text in a file; a run of a documented command proves it (--yes-run) / Does not prove: that the prose is right: only that each documented command, flag or path exists or ran. [ran] [tree 52a1b130338e] [world c30dcdb9a4] (2026-11-25T18:01:42Z)
## Log
- 2026-11-19T06:13:29Z created
- 2026-11-25T17:27:34Z lane: ~/.claude/foreman.lanes/T-5285 on foreman/T-5285
- 2026-11-25T17:27:49Z focused
- 2026-11-25T17:27:49Z predicted from its closes: 32 min, 1 attempt(s)
- 2026-11-25T17:27:57Z focused
- 2026-11-25T17:31:47Z hypothesis: the new false-refusal path (spending/non-spending pick, state snapshot, collision tags) is correct; test_false_refusals plus test_risk*.py will show any regression
- 2026-11-25T17:32:10Z scope: plugin/tests/test_risk_collisions.py changed one line: its 'brief is not stored' premise no longer holds (every non-credentials category is noted now, T-5285 step 1); it now uses credentials, which is still never stored
- 2026-11-25T17:47:48Z pre-existing: test_hooks.DurableWrites.test_hook_caches_are_written_without_fsync errors in the combined run on base d9ea18a01 too (errors=1 in both, 614 tests); it passes alone on both trees
- 2026-11-25T17:56:48Z scope: README.md line 297 describes the rewrite-pass rule this change extends (false refusal logged, shown by sampo risk)
- 2026-11-25T17:59:39Z done
- 2026-11-25T18:00:12Z done
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5287 [FEATURE S, planned, 2 steps] A rule with 3 false refusals in 7 days files one FIX in the Sampo project
- research T-4742-review: Verdict: return to builder. [stale: plugin/tests/run.py changed since it was written]
- research T-4742-review2: Verdict: approve with nits.** One design decision belongs to you before merge (finding A). I read the code only and ran nothing.
- decision 2026-11-01: [cites: user steer 2026-11-01: decision on the cold-read rule: keep it, make it reliable (Haiku first, Sonnet decides on FAIL; a FAIL quotes the lin…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_risk.py
## Lessons
- a guard event is logged from the pass that lifts or confirms a block: judge both sides on a readable state, or a missing read logs a false event
- a guard event is logged from the pass that lifts or confirms a block: judge both sides on a readable state, or a missing read logs a false event
## Files touched
- plugin/lib/sampo/risk.py
- plugin/tests/test_false_refusals.py
- plugin/tests/test_risk_collisions.py
- README.md
