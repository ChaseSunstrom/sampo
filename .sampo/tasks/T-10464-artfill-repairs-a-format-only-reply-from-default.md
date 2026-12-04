---
id: T-10464
type: PERFORMANCE
tier: S
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-03T16:58:58Z
updated: 2026-12-03T16:59:23Z
asked: derived
---
# artfill repairs a format-only reply from defaults before asking the model again
## Raw request
> artfill repairs a format-only reply from defaults before asking the model again
## Interpretation
Reading 1 (chosen): in artfill.fill_slots, a reply that parses as a JSON object but breaks the schema only by absent optional-by-default keys or wrong scalar types (a numeric string or whole float for an integer) is repaired from the card defaults with no further model call, the result source is 'repaired' and each repair is listed in the result; anything else (missing subject-like required verdict, enum break, bad JSON) still re-asks with the refusal text. Reading 2 (ruled out): change callcards._validate or auditrun's paid repair child, because the spec's local fill harness is where a format-only miss costs a second model call and the callcards check is shared by many cards.
## Assumptions (confidence)
## Acceptance criteria
- [ ] A reply with a missing key, a string-for-int or a float-for-int is repaired from defaults with one model call, source 'repaired', repairs listed; a reply with an enum break or bad JSON still re-asks — verify with `python3 plugin/tests/run.py test_art_fill -k ArtfillRepair`
## Non-goals
## Approach (options → choice → why)
Option 1: add artfill._repair(value, schema, defaults) run between json parse and _validate; fills absent keys from defaults, coerces numeric strings and whole floats to int, returns the repairs; likely outcome: one extra call saved per format-only miss, small contained diff. Option 2: use-what-exists: reuse callcards._near and _validate errors to drive repairs generically; likely outcome: over-general, the error strings are prose and parsing them is brittle. Option 3: do-less: only fill missing keys; fails if string-for-int replies (the common weak-model slip) still cost a call. Option 4: also repair enum near-misses with callcards._near; fails if a repaired wrong palette passes silently and changes the art, so enum breaks stay refusals. Choice 1 (80%): contained, deterministic, keeps required verdict fields and enums as refusals.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Red tests in plugin/tests/test_art_fill.py class ArtfillRepair: missing key, string-for-int, float-for-int, enum break still re-asks, unrepairable reply escalates to the next prompt  <- CURRENT
2. [ ] Add _repair in plugin/lib/sampo/artfill.py, call it in _judge before the schema error is returned; fill_slots reports source 'repaired' and a repairs list, other sources unchanged
3. [ ] Run test_art_fill and test_callcards in full; check that the refusal text still goes to the next prompt and the defaults still stand after the retries
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_art_fill -k ArtfillRepair` → ✗ exit 1 · run.py: no test matches test_art_fill with -k ArtfillRepair [ran] [world c30dcdb9a4] (2026-12-03T16:59:23Z)
## Log
- 2026-12-03T16:58:58Z created
## Follow-ups captured
