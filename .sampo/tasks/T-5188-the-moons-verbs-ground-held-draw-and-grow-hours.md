---
id: T-5188
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/rune.py, plugin/lib/sampo/cli.py, plugin/tests/test_moons_verbs.py]
depends_on: [T-5179, T-5180, T-5184, T-5185, T-3051, T-5314]
source: user
created: 2026-11-19T06:11:37Z
updated: 2026-11-30T08:28:51Z
parent: T-4338
big_key: k10
big_sig: 4fb75cb8
harness_plan: big
batched_in: T-6781
---
# The moons verbs: ground, held, draw and grow --hours
## Raw request
> Child k10 of T-4338 (Moons at scale): The moons verbs: ground, held, draw and grow --hours
## Interpretation
T-4338's Design, the interfaces this child touches:
- note: in-flight files the children wait on: T-3051 (its lane is dormant) adds 210 lines to moonscale.py and edits rune.py's moonshot branch, so k1, k2, k6, k7, k9 and k10 start after it merges; T-3265 rewrites night.jobs (jobs takes a warn list) and _kalevala_rounds, so k11 starts after it; T-3971's genesis.js change is light, k14 rebases on it; T-5005 and T-5014 own the files k5 and k12 extend.
- decision: moonscale.py is edited by k1, k2, k6, k7 and k9 only, in that order; rune.py and cli.py by k10 only; night.py by k11 only; site/genesis/genesis.js, site/genesis/index.html and plugin/tests/genesis_page.js by k14 only
## Assumptions (confidence)
## Acceptance criteria
- [ ] sampo moons ground, held --sample N, draw --gen N --max K --dry-run and grow --keep N --hours H reach their functions with those arguments and print one line each and their --json; funnel --status adds the grounded and held counts; grow --hours on a held store exits with the busy code, while ground, held and draw run with the store held — verify with `python3 plugin/tests/run.py test_moons_verbs`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] on rune.py as T-3051 left it (it edits the moonshot branch)  <- CURRENT
2. [ ] tests first through the CLI entry with the functions faked
3. [ ] choices and flags in cli.py, dispatch in rune.py's moonshot branch
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:11:37Z created
- 2026-11-19T06:18:59Z set depends_on=['T-5179', 'T-5180', 'T-5184', 'T-5185', 'T-3051', 'T-5314']
- 2026-11-26T01:51:14Z batched into T-6781
## Follow-ups captured
- [ ] FEATURE: long.py:1234 counts unanswered goals as failures; rune.py:2452 done() drops them: confirm which is intended (f-bb85147b discovered)
- [ ] FEATURE: Existing gen-2+ genesis seeds fail the verbatim standing-intent check (rune.py:3608) after rules 11-18 were added; re-seed them with fm genesis put (f-9c63964e discovered)
