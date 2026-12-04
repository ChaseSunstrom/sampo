---
id: T-5133
type: FEATURE
tier: S
status: done
priority: normal
scope: [plugin/cards/failing-frame/card.json, plugin/cards/py-none-guard/card.json, plugin/cards/py-outline/card.json, plugin/cards/py-callers/card.json, plugin/cards/locate-function/card.json, plugin/cards/pick-function/card.json, plugin/lib/sampo/cardgap.py, plugin/tests/test_card_kinds.py]
depends_on: []
source: user
created: 2026-11-19T06:10:54Z
updated: 2026-11-22T19:14:13Z
parent: T-4316
big_key: h9
big_sig: b782c73c
harness_plan: big
builder_model: sonnet
big_base: fdf50b3b0d21fdb1db6d19c8e42cf4a5f22654ba
base: b522e91d67e8397b16b0fc42ca5d9733626781d5
base_tree: 7c86cbe986dfcce436fc9aaa4803a4527edc3448
predict_minutes: 4
predict_attempts: 1
plan0_at: 2026-11-22T08:31:43Z
plan0_scope: [plugin/cards/failing-frame/card.json, plugin/cards/py-none-guard/card.json, plugin/cards/py-outline/card.json, plugin/cards/py-callers/card.json, plugin/cards/locate-function/card.json, plugin/cards/pick-function/card.json, plugin/lib/sampo/cardgap.py, plugin/tests/test_card_kinds.py]
builder_returned: 2026-11-22T08:37:26Z
pilot_for: 2026-11-22T08:37:26Z
review_tree: 13d9529f7dbe
reviewed_tip: d890617e0005a1220e396150fa08ac0ccb6fc2e4
accepted_at: 1795337302.6
lane_stop: merged 2026-11-22T19:08:28Z
ptier: risky
ptier_why: sensitive: plugin/cards/py-none-guard/card.json; hook, guard, schema or migration path: plugin/cards/py-none-guard/card.json
verified: strong
unproven: [docs]
---
# Carded task kinds: each code card names the yardstick kinds it serves
## Raw request
> Child h9 of T-4316 (Hands): Carded task kinds: each code card names the yardstick kinds it serves
## Interpretation
T-4316's Design, the interfaces this child touches:
- interface: card.json may carry kinds, the yardstick task kinds a card serves, each suite:kind (exam:bug, exam:vuln, exam:none, cases:TYPE); cardgap.carded_kinds(root) is their union over loaded cards, plugin and admitted store
- interface: card.json post: works asks the parent, after the confined checker passed the source gates, to render the scratch SVGs dark and light through works outside the jail and apply the gates before any byte is written (cardrender.post_check); no browser is status environment, never applied
- decision: smith.py is touched by h4 then h7; callcards.py by h6, h8, h10 and h10b in that order; test_purpose_named.py by h3 then h4; test_modelcard.py by h2 then h2b; test_card_render.py by h8 then h8b; test_cardgap.py and cli.py by h10 then h10b; so no two children in a wave share a file
## Assumptions (confidence)
## Acceptance criteria
- [x] carded_kinds reads kinds from every loaded card, plugin and admitted store, leaves out a card whose kinds entry is not suite:kind with its reason, and the six code cards each name at least exam:bug — verify with `python3 plugin/tests/run.py test_card_kinds`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] test first over a temp card root
2. [x] cardgap.carded_kinds and a kinds line in the six card.json files
## Resume here
## Docs impact
MASTER.md fmcardgap bullet and docs/map/files-lib-4.md line
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_card_kinds` → ✗ exit 1 (never ran: no tests ran) · Ran 0 tests in 12.2s (1 jobs, 16 at a time; slowest: loader._FailedTest 0s; cpu 5.2 s; waited 5 s of 12 s wall for a slot (42%), 5 s summed over jobs) / FAILED (1 classes: unittest.loader._FailedTest) [ran] [tree d398ddba5db1] [world c30dcdb9a4] (2026-11-22T08:33:19Z)
- (step 2) `python3 plugin/tests/run.py test_card_kinds` → exit 0 · Ran 8 tests in 8.6s (1 jobs, 16 at a time; slowest: Kinds 1s; cpu 6.6 s) / OK [ran] [tree 66fc58506392] [world c30dcdb9a4] (2026-11-22T08:33:52Z)
- (audit adversary) `sampo:fm-reviewer af8a84ac5934d8820` → approve with nits, 2 findings [tree 13d9529f7dbe] (2026-11-22T08:38:40Z)
- (audit intent) `fm-reviewer (sonnet) read the diff against the brief` → kinds field, carded_kinds union and report match AC1; six code cards tagged exam:bug [tree 13d9529f7dbe] (2026-11-22T08:48:19Z)
- (audit adversary) `fm-reviewer read cardgap validator and card_dirs` → read-only field, no sink; non-str rejected before set(); repo-internal folders refused; LOW: unbounded repr in left_out (captured) [tree 13d9529f7dbe] (2026-11-22T08:48:19Z)
- (audit edge) `fm-reviewer checked bad entries, no kinds, load failure, env folder` → covered by 8 tests; a bad entry drops the whole card by design [tree 13d9529f7dbe] (2026-11-22T08:48:19Z)
- (audit operator) `fm-reviewer checked docs and shim` → MASTER.md bullet and files-lib-4 line follow the convention; fmcardgap shim matches fmcardmine [tree 13d9529f7dbe] (2026-11-22T08:48:19Z)
- (audit maintainer) `fm-reviewer compared vocabularies` → EXAM_KINDS duplicates part of louhi.KINDS: captured to pin them to one source [tree 13d9529f7dbe] (2026-11-22T08:48:20Z)
- (ac 1) `python3 plugin/tests/run.py test_card_kinds` → exit 0 · Ran 8 tests in 2.8s (1 jobs, 16 at a time; slowest: Kinds 0s; cpu 2.1 s) / OK [ran] [tree 02bb6508d93a] [world c30dcdb9a4] (2026-11-22T19:13:53Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip d890617e0)` → as recorded before the merge, after lane tip d890617e0 [tree 02bb6508d93a] (2026-11-22T19:13:53Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip d890617e0)` → as recorded before the merge, after lane tip d890617e0 [tree 02bb6508d93a] (2026-11-22T19:13:53Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip d890617e0)` → as recorded before the merge, after lane tip d890617e0 [tree 02bb6508d93a] (2026-11-22T19:13:53Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip d890617e0)` → as recorded before the merge, after lane tip d890617e0 [tree 02bb6508d93a] (2026-11-22T19:13:53Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip d890617e0)` → as recorded before the merge, after lane tip d890617e0 [tree 02bb6508d93a] (2026-11-22T19:13:53Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip d890617e0)` → as recorded before the merge, after lane tip d890617e0 [tree 02bb6508d93a] (2026-11-22T19:13:53Z)
## Log
- 2026-11-19T06:10:54Z created
- 2026-11-22T08:30:15Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5133.builder.md
- 2026-11-22T08:31:43Z focused
- 2026-11-22T08:31:43Z predicted from its closes: 4 min, 1 attempt(s)
- 2026-11-22T08:37:27Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-22T19:08:28Z merged worktree-agent-a9e2705b3929e6012 in merge train
- 2026-11-22T19:13:55Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T19:14:04Z done
- 2026-11-22T19:14:04Z land: close commit pending
- 2026-11-22T19:14:12Z committed eb0cea7b9 (1 file)
- 2026-11-22T19:14:13Z land: close committed
- 2026-11-22T19:14:13Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a9e2705b3929e6012
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5134 [FEATURE M, planned, 2 steps] Model-tags card: a model calling card reads a model card into purposes, sampling and avoid
- T-5142 [FEATURE S, planned, 2 steps] The two art cards deliver through the render post-check
- T-5140 [FEATURE M, planned, 2 steps] Card render post-check: a post works card is rendered and gated outside the jail
- decision 2026-10-30: [cites: the user's steer 2026-10-30 (sixth): the frame may grow, never shrink] [check: pending T-2188] Standing rule from gen 2 on: the Genesis fram…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx
## Close fields
CHANGELOG: Calling cards may carry kinds, the yardstick task kinds they serve (suite:kind), cardgap.carded_kinds reads them over the plugin and admitted cards and names a card whose entry is bad, and the six code cards name exam:bug (T-5133).
TITLE: Carded task kinds: each code card names the yardstick kinds it serves (T-5133)
LESSON: a card field read by a later gate is validated where it is read, and a bad entry drops the whole card with its reason rather than half of it.
NUMBERS: none: a new reader and six data lines, no measured metric
DOCS: MASTER.md fmcardgap bullet and docs/map/files-lib-4.md line
## Measurements
none: a new reader and six data lines, no measured metric
## Lessons
- a card field read by a later gate is validated where it is read, and a bad entry drops the whole card with its reason rather than half of it.
## Plan gaps
- failed first: step 1 test first over a temp card root
## Files touched
- plugin/tests/test_card_kinds.py
- plugin/lib/sampo/cardgap.py
- plugin/lib/fmcardgap.py
- .fm-scratch/edit.json
- plugin/cards/failing-frame/card.json
- plugin/cards/locate-function/card.json
- plugin/cards/pick-function/card.json
- plugin/cards/py-callers/card.json
- plugin/cards/py-none-guard/card.json
- plugin/cards/py-outline/card.json
- MASTER.md
- docs/map/files-lib-4.md
