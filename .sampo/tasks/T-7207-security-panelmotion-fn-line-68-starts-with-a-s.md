---
id: T-7207
type: SECURITY
tier: S
status: planned
priority: normal
scope: [plugin/lib/sampo/panelmotion.py]
depends_on: []
source: discovered
created: 2026-11-27T06:51:13Z
updated: 2026-12-03T08:08:06Z
asked: derived
---
# SECURITY: panelmotion._FN (line ~68) starts with a \s*,?\s* prefix; a long whitespace…
## Raw request
> SECURITY: panelmotion._FN (line ~68) starts with a \s*,?\s* prefix; a long whitespace run in a transform attribute may backtrack super-linearly. Reached via _base with additive="sum" for a non-kit svg. Prove with a timed input, then bound the regex.
## Interpretation
Reading 1 (chosen): panelmotion._BASE parse of a transform attribute (plugin/lib/sampo/panelmotion.py _base, line ~371) uses re.sub(_FN, ...) and _FN.finditer, whose unanchored search with the leading \s*,?\s* retries at every start position of a long whitespace run, so a run of n spaces costs O(n^2); prove it with a timed input, then make it linear. Reading 2 (ruled out): exponential catastrophic backtracking; the pattern is only quadratic (two adjacent \s* quantifiers around an optional comma), and the fix is the same: stop re-scanning from every start.
## Assumptions (confidence)
## Acceptance criteria
- [ ] a transform attribute holding 30000 spaces then a stray letter is refused with ValueError in under 1 second (red today: quadratic) — verify with `python3 plugin/tests/run.py test_panel_motion -k test_a_long_whitespace_transform_is_refused_in_bounded_time`
- [ ] ordinary transforms with commas and spaces between functions, and trailing junk, still parse or refuse as before, tested by the new test_base_scan_keeps_the_grammar (a comma-and-space separated translate, rotate list parses; a trailing word is refused) — verify with `python3 plugin/tests/run.py test_panel_motion -k test_base_scan_keeps_the_grammar`
## Non-goals
## Approach (options → choice → why)
Option 1: scan with an anchored _FN.match(v, pos) loop in _base (consume one function with its separators, advance pos, then refuse any non-blank remainder); each match attempt is linear and runs once per function, so the whole parse is linear; likely outcome: same accepted and refused transforms, bounded time. Option 2: use-what-exists: none; no shared safe-regex helper in plugin/lib/sampo for this, and the pattern is private to panelmotion. Option 3: do-less: only cap len(v) (say 2000 chars) and raise ValueError past it; fails if: a short input still stays quadratic and the cap rejects nothing legitimate yet leaves the regex itself unbounded for other callers. Option 4: rewrite the prefix as [\s,]* with a possessive/atomic group; fails if: Python 3.10 lacks atomic groups and [\s,]* widens the grammar to accept repeated commas. Choice 1 (75%): anchored match loop keeps the grammar identical and removes the quadratic cause; add a small length cap as a second bound only if the timed test still shows slowness.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Test first: in plugin/tests/test_panel_motion.py class Refusals add test_a_long_whitespace_transform_is_refused_in_bounded_time: build body '<g transform="' + ' ' * 30000 + 'x">' + an animateTransform with additive="sum" via anim(...) + '</g>', time at(body, 0) with time.monotonic, assertRaises ValueError, assert elapsed < 1.0; run it and confirm red (slow) on trunk. Also add test_base_scan_keeps_the_grammar in the same class family: a transform 'translate(1 2), rotate(30)' with additive="sum" renders, and 'translate(1 2) junk' is refused by name.  <- CURRENT
2. [ ] In plugin/lib/sampo/panelmotion.py _base: replace the re.sub(_FN, "", v) check and the finditer loop with one loop: pos = 0; while (m := _FN.match(v, pos)) is not None and m.end() > pos: validate and append as today; pos = m.end(); then if v[pos:].strip(): raise the same ValueError('the transform ... is outside the subset'). Keep _FN as is.
3. [ ] Run python3 plugin/tests/run.py test_panel_motion (all green, new test now fast), then sampo check --affected; commit with sampo task finish.
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_panel_motion -k test_a_long_whitespace_transform_is_refused_in_bounded_time` → ✗ exit 1 · run.py: no test matches test_panel_motion with -k test_a_long_whitespace_transform_is_refused_in_bounded_time [ran] [world c30dcdb9a4] (2026-12-03T08:08:06Z)
- (ac 2) `python3 plugin/tests/run.py test_panel_motion -k test_base_scan_keeps_the_grammar` → ✗ exit 1 · run.py: no test matches test_panel_motion with -k test_base_scan_keeps_the_grammar [ran] [world c30dcdb9a4] (2026-12-03T08:08:06Z)
## Log
- 2026-11-27T06:51:13Z created
## Follow-ups captured
