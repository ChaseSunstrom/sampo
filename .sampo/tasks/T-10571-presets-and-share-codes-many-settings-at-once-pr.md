---
id: T-10571
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/knobs/presets.py, plugin/tests/test_knobs_presets.py]
depends_on: [T-10570]
source: user
created: 2026-12-03T19:07:51Z
updated: 2026-12-03T19:07:51Z
asked: derived
parent: T-10493
big_key: k10
big_sig: a2065e54
harness_plan: big
---
# Presets and share codes: many settings at once, previewed
## Raw request
> Child k10 of T-10493 (Granular configuration of everything: every stage, gate, model route, budget, cap,…): Presets and share codes: many settings at once, previewed
> CONTEXT: the user, 2026-12-03: "and stuff from things like grokbot, etc. not specific to code, etc. integrations wtih a bunch of things, able to granularly configure everything, humans in the loop at any point, or fully automatic, etc." Asked right after "what about all of the features? like that multi machine/organization stuff?" (T-6407 Sampo Factory, T-4311 other machines).
## Interpretation
T-10493's Design, the interfaces this child touches:
- none names its files: read T-10493's Design
## Assumptions (confidence)
## Acceptance criteria
- [ ] the presets cautious, frugal and full-auto each list the keys they set, config preset NAME --layer L --dry-run prints the diff and writes nothing, applying it is one history entry that one undo reverses, pinned keys are skipped with the reason, and a share code round trips every key and refuses an unknown one before writing — verify with `python3 plugin/tests/run.py test_knobs_presets`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] write the failing tests: dry run writes nothing, apply, undo, pinned skip, export then import, unknown key  <- CURRENT
2. [ ] write presets.py (PRESETS table only over registered keys, apply, export, import) and the preset, export and import subcommands
3. [ ] run the tests
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-12-03T19:07:51Z created
## Follow-ups captured
