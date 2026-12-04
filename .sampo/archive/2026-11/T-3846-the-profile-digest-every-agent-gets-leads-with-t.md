---
id: T-3846
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-08T05:18:10Z
updated: 2026-11-08T09:07:54Z
base: ff58bfa51170c941210b907c7cb2fe532420f307
base_tree: 6b89feb4d2cf4cd4b0a60c540c4b0c0cb9ee8e59
predict_minutes: 8
predict_attempts: 1
plan0_at: 2026-11-08T05:26:05Z
plan0_scope: []
lane_stop: merged 2026-11-08T09:05:56Z
verified: ok
lane_verified: 38ab791698a2b82fc47e1aab58885f58c9aa97ce
---
# The profile digest every agent gets leads with the user's direction (the sampo-direction memory, T-3839), not after the first eight items where the digest cuts off
## Raw request
> The profile digest every agent gets leads with the user's direction (the sampo-direction memory, T-3839), not after the first eight items where the digest cuts off
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] a user memory named sampo-direction ranks first in the profile and so in the session and subagent digests — verify with `nice -n 10 python3 plugin/tests/run.py test_profile -k direction_leads`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] rank a memory named *direction* first in profile.items(); test
## Resume here
## Docs impact
none: profile.py's module docstring names the lead marker
## Verification evidence
- (ac 1) `nice -n 10 python3 plugin/tests/run.py test_profile -k direction_leads` → exit 0 · Ran 1 tests in 0.6s (1 jobs, 16 at a time; slowest: Profile 0s) / OK [ran] [tree 259e53398661] [world 3c28630d6b] (2026-11-08T05:30:27Z)
- (step 1) `nice -n 10 python3 plugin/tests/run.py test_profile` → exit 0 · Ran 15 tests in 5.4s (3 jobs, 16 at a time; slowest: Profile 2s, Stories 2s, Capture 1s); 95 more green in the cache / OK [ran] [tree 259e53398661] [world 3c28630d6b] (2026-11-08T05:30:33Z)
- (audit self) `diff read whole: only a user-typed memory with lead: true in its frontmatter ranks 0, ahead of the seed; others unchanged (16 profile tests green); the marker is an explicit opt-in on one memory, so nothing else jumps the queue; scrub and the privacy check still run on it` → no issues [tree 259e53398661] (2026-11-08T05:30:34Z)
- (ac 1) `nice -n 10 python3 plugin/tests/run.py test_profile -k direction_leads` → exit 0 · Ran 1 tests in 21.8s (1 jobs, 16 at a time; slowest: Profile 1s; cpu 0.8 s) / OK [ran] [tree 5ff7500b31f7] [world 3c28630d6b] (2026-11-08T09:06:47Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 7d1aafd5a)` → as recorded before the merge, after lane tip 7d1aafd5a [tree 5ff7500b31f7] (2026-11-08T09:06:47Z)
## Log
- 2026-11-08T05:18:10Z created
- 2026-11-08T05:25:50Z lane: ~/.claude/foreman.lanes/T-3846 on foreman/T-3846
- 2026-11-08T05:26:05Z focused
- 2026-11-08T05:26:05Z predicted from its closes: 8 min, 1 attempt(s)
- 2026-11-08T05:29:48Z focused
- 2026-11-08T09:05:56Z merged foreman/T-3846 in merge train
- 2026-11-08T09:07:06Z done
- 2026-11-08T09:07:09Z committed 45179c0e3 (1 file)
- 2026-11-08T09:07:11Z lane removed: ~/.claude/foreman.lanes/T-3846
- 2026-11-08T09:07:54Z verified: the full suite is green on 37fc1977f, which contains 38ab79169
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3690 [FIX S, active, 3 steps] Sampo profile's session digest cuts each item mid-sentence at ~110 chars and fits only 4…
- T-3746 [FEATURE M, active, 5 steps] sampo bench swe: run SWE-bench Verified through Sampo's own agent (Smith / sampo code) with any model profile: a stratified subset (d…
- T-3672 [FEATURE L, active, 5 steps] Every agent on this machine starts aware of the user, from a machine-local profile no public file carries: Sampo keeps the profile in…
- decision 2026-10-31: Narrow the code freeze during the long-tier runs: lanes off the session path (T-2294 builder doc, T-2156 ci-watch, T-2279 doctor, T-2296 friction di…
## Regression test
test_profile Profile.test_the_direction_leads_the_profile_and_both_digests failed in this lane before the change (items()[0] was the seed's 'Full autonomy' line), green after.
## Close fields
CHANGELOG: The user's direction leads the profile every agent starts with: a user memory marked lead: true comes before the seed lines, so the session and subagent digests, which keep only about the first eight items, always carry it (T-3846)
TITLE: The user's direction leads the profile digests (T-3846)
LESSON: A list that a reader cuts at a budget is a priority order; the most important item has to be placed first, not appended.
DOCS: none: profile.py's module docstring names the lead marker
## Lessons
- A list that a reader cuts at a budget is a priority order; the most important item has to be placed first, not appended.
## Files touched
- CHANGELOG.md
- plugin/lib/sampo/profile.py
- plugin/tests/test_profile.py
