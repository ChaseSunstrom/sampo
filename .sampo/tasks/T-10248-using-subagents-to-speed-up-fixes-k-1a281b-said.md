---
id: T-10248
type: FIX
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-02T22:32:42Z
updated: 2026-12-03T18:33:20Z
asked: derived
trigger: discovered
group: recurring user feedback, no cause linked
---
# Using subagents to speed up fixes (K-1A281B, said 3x)
## Raw request
> using subagents to speed up fixes (K-1A281B, said 3x)
> CONTEXT: K-1A281B reported again on 2026-12-02T01:55:02Z: said again and again within 7 days with no task linked; the earlier cause was wrong or incomplete
## Interpretation
Reading 1 (chosen): the user said three times in two days (K-1A281B) to use subagents or a script to speed up fixes; the latest steer named 34 tasks closed by hand one at a time. The piece of the mechanism that leaves this to the lead's memory is sampo next's hand_close_line (lanes.py), which names at most 3 tasks left for a hand close and the count, but never says how to clear a pile of them fast. So: when 3 or more tasks wait for a hand close, that line adds the parallel route (fill each task's close fields in parallel, one Agent call per task in one message, then one `sampo lane land --merged` closes them all in one gate pass), and the sampo:hand-close procedure says the same, so a lead or a headless run reads one route in both places. Reading 2 (ruled out): a new fan-out verb or a daemon that closes tasks by itself, because land --merged, the lane pilot and the hand-close skill already exist and the fix is to the line that should have steered the lead (never a new mechanism beside it). Reading 3 (ruled out): changing the runner or builder caps, because the steers named closes done by hand, not a builder shortage.
## Assumptions (confidence)
## Acceptance criteria
- [ ] hand_close_line names the parallel route (one Agent call per task in one message, then one sampo lane land --merged) once 3 or more tasks wait for a hand close, and stays unchanged for 1 or 2 — verify with `python3 plugin/tests/run.py test_hand_close_fanout`
- [ ] the hand-close procedure says the several-at-once route in parallel terms — verify with `grep -q 'one Agent call per task' plugin/skills/hand-close/references/procedure.md`
## Non-goals
## Approach (options → choice → why)
Option 1: extend hand_close_line with a fan-out sentence once HAND_FAN_MIN (3) tasks wait, naming the parallel fill and the single land --merged, plus a sentence in plugin/skills/hand-close/references/procedure.md; test in a new test_hand_close_fanout.py. Likely outcome: the line stays one short sentence (hooks notes must stay small), no new state, works in the CC plugin and headless runs because sampo next prints it for both. Option 2: use-what-exists: only edit the skill's procedure.md. Likely outcome: no behaviour change in sampo next, the lead never loads the skill before it has already started closing by hand, so the steer repeats. Option 3: do-less: close the concern as answered. fails if: the user says it a fourth time, which the repeat pass then files again. Option 4: a new `sampo lane close-left` verb that runs the parallel closers itself. fails if: it duplicates land --merged and the pilot, and a headless closer needs the guard grants a hand close touches (task finish commits to trunk), so it adds a second path to keep in step. Choice 1 (80%): smallest change on the line that already carries the left-for-hand-close list, general for any repo, cheap (one sentence, only when 3 or more wait).
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Write plugin/tests/test_hand_close_fanout.py first (red): three briefs each with a left-for-hand-close Log line make hand_close_line include the fan-out sentence and land --merged; one or two briefs do not; the line stays under 600 characters with 40 tasks waiting  <- CURRENT
2. [ ] Add HAND_FAN_MIN = 3 and the fan-out sentence to hand_close_line in plugin/lib/sampo/lanes.py (named count kept at 3 plus 'and N more'), keeping the existing test_recover hand close test green
3. [ ] Add the parallel route to plugin/skills/hand-close/references/procedure.md (fill close fields and record audits in parallel, never finish in the subagents, then one sampo lane land --merged), and a one-line changelog entry if the repo keeps one
4. [ ] Run the new test, test_recover and test_skill_output_route, then sampo check --affected
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_hand_close_fanout` → ✗ exit 1 · run.py: no test matches test_hand_close_fanout [ran] [world c30dcdb9a4] (2026-12-03T18:33:20Z)
- (ac 2) `grep -q 'one Agent call per task' plugin/skills/hand-close/references/procedure.md` → ✗ exit 1 · (no output) [ran] [world c30dcdb9a4] (2026-12-03T18:33:20Z)
## Log
- 2026-12-02T22:32:42Z created
## Follow-ups captured
