---
id: T-10569
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/knobs/page.py, plugin/tests/test_knobs_page.py]
depends_on: [T-10566]
source: user
created: 2026-12-03T19:07:51Z
updated: 2026-12-03T19:07:51Z
asked: derived
parent: T-10493
big_key: k8
big_sig: 6bde6599
harness_plan: big
---
# The settings page: every setting, its default, what it changes, who wins
## Raw request
> Child k8 of T-10493 (Granular configuration of everything: every stage, gate, model route, budget, cap,…): The settings page: every setting, its default, what it changes, who wins
> CONTEXT: the user, 2026-12-03: "and stuff from things like grokbot, etc. not specific to code, etc. integrations wtih a bunch of things, able to granularly configure everything, humans in the loop at any point, or fully automatic, etc." Asked right after "what about all of the features? like that multi machine/organization stuff?" (T-6407 Sampo Factory, T-4311 other machines).
## Interpretation
T-10493's Design, the interfaces this child touches:
- none names its files: read T-10493's Design
## Assumptions (confidence)
## Acceptance criteria
- [ ] sampo config serve binds loopback, the one-time token and cookie, Host and Origin checks hold, the page lists every registered key with default, changes text, winning layer and per-layer values, a posted edit goes through layers.set and a refused one shows the reason, and a secret value is never in the HTML — verify with `python3 plugin/tests/run.py test_knobs_page`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] write the failing tests with the same socket pattern as test_settings_serve: auth, listing, edit, refused edit, secret, a key from a sibling module listed  <- CURRENT
2. [ ] write page.py as a subclass of settingsserve's Handler and Server with the registry as its schema; group by area with a search box; add the serve subcommand
3. [ ] run the tests and test_settings_serve
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-12-03T19:07:51Z created
## Follow-ups captured
