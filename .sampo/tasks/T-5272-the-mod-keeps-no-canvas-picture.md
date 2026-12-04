---
id: T-5272
type: CLEAN
tier: M
status: planned
priority: normal
scope: [mods/sampo-ui/hooks/canvas.ts, mods/sampo-ui/tests/pictures.test.tsx, mods/sampo-ui/README.md, plugin/tests/test_mod_kitpane.py]
depends_on: [T-5270, T-5059]
source: user
created: 2026-11-19T06:13:19Z
updated: 2026-11-29T19:40:10Z
parent: T-4329
big_key: unpaint
big_sig: 1cc39a12
harness_plan: big
batched_in: T-6783
---
# The mod keeps no canvas picture
## Raw request
> Child unpaint of T-4329 (The mod and the terminal): The mod keeps no canvas picture
## Interpretation
T-4329's Design, the interfaces this child touches:
- decision: the pane keeps the frames it holds until a poll brings a new digest; before the first kit arrives each panel shows its empty-state words, never a blank slot; once the board page mounts the kit (pane), the canvas.ts mechanism pictures (canvas.ts:260 to 933: merge, lanes, task, cpu, models, note, library, sampo, state, tests, sessions) and their tests are deleted (unpaint)
## Assumptions (confidence)
## Acceptance criteria
- [ ] canvas.ts keeps none of the mechanism pictures (merge, lanes, task, cpu, models, note, library, sampo, state, tests, sessions) and goes when nothing else draws with it, no file of the mod imports one, pictures.test.tsx tests none, and the mod README describes the kit pane and names no canvas picture — verify with `python3 plugin/tests/run.py test_mod_kitpane`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] failing checks in test_mod_kitpane.py over the mod sources and its README  <- CURRENT
2. [ ] the pictures and their tests deleted; the README pane paragraph rewritten for the kit pane
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:13:19Z created
- 2026-11-19T06:19:51Z set depends_on=['T-5270', 'T-5059']
- 2026-11-26T01:51:15Z batched into T-6783
## Follow-ups captured
- [ ] FIX: README census paragraph says the night runs the census each night; since T-5239 it runs only in Sampo's home project (README.md:408) (f-362ea0cd discovered)
- [ ] CLEAN: CLEAN: T-5811 review nits: test_shape_red_class_with_no_failing_ids_is_refused_not_forgiven is commented 'T-3982 review' but tests T-5811; the pictures.test.tsx helpers (spinMs, frameBudget export) and its duplicate lower-quartile loop (f-1b75ed42 discovered)
