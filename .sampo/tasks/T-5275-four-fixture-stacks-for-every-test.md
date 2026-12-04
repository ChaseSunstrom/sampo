---
id: T-5275
type: FEATURE
tier: S
status: planned
priority: normal
scope: [plugin/tests/stackrepos.py, plugin/tests/test_panels.py, plugin/tests/test_stackrepos.py]
depends_on: [T-3733, T-5151]
source: user
created: 2026-11-19T06:13:24Z
updated: 2026-11-26T01:51:13Z
parent: T-4330
big_key: repos
big_sig: 1d220da0
harness_plan: big
batched_in: T-6779
---
# Four fixture stacks for every test
## Raw request
> Child repos of T-4330 (Skills for any project): Four fixture stacks for every test
## Interpretation
T-4330's Design, the interfaces this child touches:
- interface: plugin/tests/stackrepos.py builds four fixture repos that every test of this milestone uses: pyapi, nodeq and gocli moved out of the T-3733 test_panels.py (one copy, test_panels imports them), and webapp (pages, its own DESIGN.md and a start command)
## Assumptions (confidence)
## Acceptance criteria
- [ ] stackrepos builds four repos in a temp folder (pyapi, nodeq and gocli moved out of test_panels.py, and webapp with pages, its own DESIGN.md and a start command), none holding a Sampo file; readme.scan(root, parts=True) finds the parts each promises, readme.palette reads the webapp DESIGN.md and readme.plan finds its start command; test_panels builds its repos from stackrepos and stays green — verify with `python3 plugin/tests/run.py test_stackrepos test_panels`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] failing test_stackrepos.py, then stackrepos.py with the three builders moved from test_panels.py and webapp added; test_panels imports them  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:13:24Z created
- 2026-11-19T06:19:56Z set depends_on=['T-3733', 'T-5151']
- 2026-11-26T01:51:13Z batched into T-6779
## Follow-ups captured
