---
id: T-7106
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/templates/standing-intent.md, plugin/lib/sampo/userwords.py]
depends_on: []
source: followup
created: 2026-11-27T03:37:16Z
updated: 2026-11-29T23:24:55Z
asked: derived
planned_by: run-plan
plan_verify: [python3 -I -m pytest -q plugin/tests/test_standing_directions.py, python3 -I -m pytest -q plugin/tests/test_userwords.py]
inferred_deps: [T-6604, T-6612, T-6614]
inferred_why: T-6604: named in its request; T-6612: named in its request; T-6614: named in its request
batched_in: T-8268
---
# Build the standing-direction checks: plugin/tests/test_standing_directions.py, one runnable check per direction recorded in T-6611 (GIL design constraint T-3136; direction from all user messages T-3838; no 5-hour window for CC T-3848; full surface sweep T-3863; UI quality T-3894; conflict prevention T-5510; Sampo-wide not Claude Code-only T-5773; 10x cheaper cost goal T-6059). Each T-6611 decision's --check points here until it lands. Read T-6604, T-6612, T-6614 first (overlap).
## Raw request
> Build the standing-direction checks: plugin/tests/test_standing_directions.py, one runnable check per direction recorded in T-6611 (GIL design constraint T-3136; direction from all user messages T-3838; no 5-hour window for CC T-3848; full surface sweep T-3863; UI quality T-3894; conflict prevention T-5510; Sampo-wide not Claude Code-only T-5773; 10x cheaper cost goal T-6059). Each T-6611 decision's --check points here until it lands. Read T-6604, T-6612, T-6614 first (overlap).
## Interpretation
Reading 1: build test_standing_directions.py with one runnable check per direction in T-6611, reading T-6604, T-6612 and T-6614 for overlap first. Reading 2: one placeholder check that only confirms the file exists; ruled out because the criterion needs all 8 directions covered. Reading 1 holds: the criterion counts directions, and each T-6611 decision's --check should point here.
## Assumptions (confidence)
## Acceptance criteria
- [ ] test_standing_directions covers all 8 directions — verify with `python3 plugin/tests/run.py test_standing_directions`
## Non-goals
## Approach (options → choice → why)
1. use what exists: follow the plugin/tests/run.py module registration and read the T-6611 decision records as the source; fails if: T-6611 is not machine-readable, so the checks must parse prose. 2. do less: hard-code eight string assertions against the decisions document; likely outcome: it passes now but misses a direction that is later reworded. 3. generate the checks from a separate YAML file; fails if: no YAML parser is available in the standard library. Choice 1 (70%): the existing registration is the cheapest path, and checking each direction against its named source keeps each check meaningful.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Read T-6604, T-6612, T-6614 and the T-6611 decisions for the eight directions  <- CURRENT
2. [ ] Write test_standing_directions.py with one failing check per direction
3. [ ] Implement each check against the source named for it
4. [ ] Register the module in plugin/tests/run.py
5. [ ] Run python3 plugin/tests/run.py test_standing_directions until all eight pass
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-27T03:37:16Z created
- 2026-11-27T14:23:22Z planning pass: wrote interpretation, approach, steps from one model call
- 2026-11-27T14:23:35Z planning pass: scope plugin/templates/standing-intent.md, plugin/lib/sampo/userwords.py
- 2026-11-29T23:24:55Z batched into T-8268
## Follow-ups captured
