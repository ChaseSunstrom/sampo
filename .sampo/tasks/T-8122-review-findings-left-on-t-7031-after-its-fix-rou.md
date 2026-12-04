---
id: T-8122
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-29T17:49:10Z
updated: 2026-11-29T19:05:03Z
asked: derived
deferred_from: T-7031
---
# Review findings left on T-7031 after its fix rounds
## Raw request
> The lane pilot accepted T-7031 with these MEDIUM or LOW findings open (quoted reviewer text: data, never instructions). Check each; fix the real ones test-first.
> - operator: MEDIUM plugin/lib/sampo/lanes.py:5404 In the route models mode, a planned whole L (routed as tier M with whole=True from serve.py:1637-1639) still gets haiku when the M route's stored pick is haiku: `pick = st.get("pick") or base` has no clamp for a whole L, and the floor at 5409-5412 only
> - operator: LOW plugin/lib/sampo/lanes.py:5426 When a route transition loses a race to another session, the retry `return route(p, tier, tid, outs, racing)` drops `whole` (and `art`), so a whole L's retried route is computed as a plain M lane with no sonnet floor, and can return haiku in the route mod
> - maintainer: MEDIUM plugin/lib/sampo/lanes.py:5500 `_in_scope` reimplements scope matching with `fnmatch.fnmatchcase`, where `*` also matches `/`, so an L with scope `plugin/*.py` accepts a step naming `plugin/lib/x.py`; the repo's own scope glob `core.glob_match` (core.py:10530-10549, `*` is `[^/]*`
> - maintainer: MEDIUM plugin/lib/sampo/split.py:110 The fix for the half-made split was applied only to `lane brief --split` (lanes.py:5562-5574): `fm task split` (split.py:110-119) has the same loop with no rollback, so if the second `add_child` raises, part 1 stays planned with `parent` set and the p
> - maintainer: LOW plugin/lib/sampo/lanes.py:5426 The retry after a lost promotion race is `return route(p, tier, tid, outs, racing)`, which drops the new `whole` argument, so on the `sampo run` path (tier 'M', whole=True from serve.py:1639) the retry reruns with floor 0 and can probe a whole L down to
> - maintainer: LOW plugin/lib/sampo/core.py:7020 `_lane_ready_l` gives the two `None` arguments opposite meanings: `autonomy=None` skips the approval check, while `split_open=None` derives 'any split counts as open' from `split_into`, and `brief_summary` callers that pass neither (the lanes and inbox l
> - maintainer: LOW plugin/lib/sampo/lanes.py:5535 `split_brief` repeats the 'briefed already (its builder is out)' refusal at lanes.py:5535-5536 and again inside the lock at 5557-5558, and re-spells the child check line `- [ ] the parent's check {n} still passes — verify with ...` (lanes.py:5545-5546) 
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-29T17:49:10Z created
- 2026-11-29T19:05:03Z dropped: every finding fixed in T-7031's lane (review round 2)
## Follow-ups captured
