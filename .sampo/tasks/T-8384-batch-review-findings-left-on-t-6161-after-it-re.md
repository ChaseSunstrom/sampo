---
id: T-8384
type: FIX
tier: M
status: planned
priority: normal
scope: [plugin/skills/playbooks/SKILL.md, plugin/skills/release/SKILL.md, plugin/skills/routing.json, plugin/tests/test_lean_skills.py, plugin/lib/sampo/smith.py, plugin/tests/test_smith_keep_passing.py]
depends_on: []
source: discovered
created: 2026-11-29T23:27:12Z
updated: 2026-12-01T03:37:11Z
asked: derived
batch: [T-7064, T-7091, T-7223, T-7317, T-7689, T-7849]
inferred_deps: [T-6161]
---
# Batch: Review findings left on T-6161 after it…; Review findings left on T-6617 after it…; Review findings left on T-66…
## Raw request
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-7223: a plan that names more than half of the passing tests exempts none of them beyond the share, and one of two named tests is not exempt — verify with `python3 plugin/tests/run.py test_smith_keep_passing -k ShareCapFailsClosed`
- [ ] T-7091: an exemption names a whole test id, so a bare test name exempts nothing — verify with `python3 plugin/tests/run.py test_smith_keep_passing -k BareNameNotExempt`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
Blast radius: smith.py decides which failing tests hold a keep decision for every smith run; a looser exemption lets a real regression keep green, a stricter one holds a planned migration red. Rollback: revert the batch merge commit; no state migration.
## Execution prompt
## Steps
1. [ ] For each in-scope member (T-7223, T-7091), read the cited code and say live or stale in the brief; write each failing test first in plugin/tests/test_smith_keep_passing.py and run its -k command; each must fail for the stated reason.  <- CURRENT
2. [ ] Fix _keep_expect (plugin/lib/sampo/smith.py:9893, 9900) and the exemption match (line 2852); run both -k tests.
3. [ ] Full gates and one review run once at close, not per step.
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-29T23:27:12Z created
- 2026-12-01T03:37:11Z set scope=['plugin/skills/playbooks/SKILL.md', 'plugin/skills/release/SKILL.md', 'plugin/skills/routing.json', 'plugin/tests/test_lean_skills.py', 'plugin/lib/sampo/smith.py', 'plugin/tests/test_smith_keep_passing.py']
## Follow-ups captured
