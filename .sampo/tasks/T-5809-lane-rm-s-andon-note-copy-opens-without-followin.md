---
id: T-5809
type: SECURITY
tier: S
status: planned
priority: urgent
scope: [plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py]
depends_on: [T-5807, T-6237]
source: user
created: 2026-11-22T10:16:23Z
updated: 2026-11-27T12:24:57Z
builder_model: haiku
base: a2ddcfeb90c37d3016a77c2cd0733242e7de39f5
base_tree: 67116d86bb8c2fef2f814fe9b5982ee83ea08c95
predict_minutes: 6
predict_attempts: 1
plan0_at: 2026-11-22T10:32:57Z
plan0_scope: []
pilot_for: 2026-11-22T10:34:49Z
lane_stop_tip: a4807cb7ab1d5d64be4b5e6c18d8b05e9d32ba05
recoveries: [red_after_merge@2026-11-22T18:58:43Z]
builder: 2026-11-22T18:58:46Z
builder_proc: archbox-hardened|pid:[4026531836]|1917135|243432
plan_verify: [python3 -m pytest plugin/tests/test_lanes.py -q, python3 -m pytest plugin/tests/test_lane_flow.py -q]
---
# lane rm's ANDON note copy opens without following links and reads at most the cap
## Raw request
> lane rm's ANDON note copy opens without following links and reads at most the cap
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] _keep_andon opens ANDON.md with O_NOFOLLOW, fstat-checks a regular file within _ANDON_MAX, copies at most the cap and refuses a swap to a link or a bigger file — verify with `python3 plugin/tests/run.py test_lanes -k andon_nofollow`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] Red test: ANDON.md swapped to a symlink after the check; a file grown past the cap
2. [x] Open with os.open O_RDONLY|O_NOFOLLOW|O_NONBLOCK, fstat S_ISREG and size, bounded copy
## Resume here
## Docs impact
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_lanes -k andon_nofollow` → exit 0 · Ran 4 tests in 3.1s (4 jobs, 16 at a time; slowest: Lanes.test_andon_nofollow_refuses_a_note_swapped_to_a_link_after_the_check 1s, Lanes.test_andon_nofollow_reads_at_most_the_cap_when_the_file_grows_mid_copy 1s, Lanes.test_andon_nofollow_refuses_a_note_grown_past_the_cap 0s; cpu 2.1 s) / OK [ran] [tree 49b391bbb3df] [world c30dcdb9a4] (2026-11-22T10:34:14Z)
- `python3 plugin/tests/run.py test_lanes -k andon_nofollow` → ✗ exit 1 · Ran 4 tests in 8.9s (4 jobs, 16 at a time; slowest: Lanes.test_andon_nofollow_still_keeps_a_small_regular_note 1s, Lanes.test_andon_nofollow_reads_at_most_the_cap_when_the_file_grows_mid_copy 1s, Lanes.test_andon_nofollow_refuses_a_note_swapped_to_a_link_after_the_check 0s; cpu 6.3 s) / FAILED (3 classes: test_lanes.Lanes.test_andon_nofollow_refuses_a_note_swapped_to_a_link_after_the_check, test_lanes.Lanes.test_andon_nofollow_reads_at_most_the_cap_when_the_file_grows_mid_copy, test_lanes.Lanes.test_andon_nofollow_refuses_a_note_grown_past_the_cap) (start tree + this task's tests) [ran] [tree 49b391bbb3df] [world c30dcdb9a4] (2026-11-22T10:34:28Z)
- `python3 plugin/tests/run.py test_lanes -k andon_nofollow` → exit 0 · Ran 4 tests in 2.5s (4 jobs, 16 at a time; slowest: Lanes.test_andon_nofollow_refuses_a_note_swapped_to_a_link_after_the_check 0s, Lanes.test_andon_nofollow_refuses_a_note_grown_past_the_cap 0s, Lanes.test_andon_nofollow_still_keeps_a_small_regular_note 0s; cpu 2.1 s) / OK [ran] [tree 49b391bbb3df] [world c30dcdb9a4] (2026-11-22T10:34:28Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k andon` → exit 0 · Ran 7 tests in 3.3s (7 jobs, 16 at a time; slowest: Lanes.test_rm_andon_note_never_overwrites_an_earlier_one 1s, Lanes.test_rm_andon_note_is_kept_beside_the_brief_and_the_lane_goes 1s, Lanes.test_andon_nofollow_reads_at_most_the_cap_when_the_file_grows_mid_copy 1s; cpu 3.2 s) / OK [ran] [tree 49b391bbb3df] [world c30dcdb9a4] (2026-11-22T10:34:37Z)
- (audit intent) `read the _keep_andon diff; andon_nofollow 4 tests green, prove red to green` → pass: the copy re-checks on the opened descriptor [tree 49b391bbb3df] (2026-11-22T10:35:19Z)
- (audit adversary) `tried a symlink swap, a FIFO, a directory and a file growing mid-copy` → pass: O_NOFOLLOW refuses links, O_NONBLOCK never hangs, fstat S_ISREG and size, cap+1 read refuses growth [tree 49b391bbb3df] (2026-11-22T10:35:19Z)
- (audit edge) `checked a refusal leaves no half copy` → pass: dst created only after a good read; the note stays in the lane on refusal [tree 49b391bbb3df] (2026-11-22T10:35:20Z)
- (audit operator) `read the refusal path` → pass: PolicyError naming the cause, nothing discarded [tree 49b391bbb3df] (2026-11-22T10:35:20Z)
- (audit maintainer) `read the docstring` → pass: names the two moments and each flag's reason [tree 49b391bbb3df] (2026-11-22T10:35:20Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k andon_nofollow` → ✗ exit 1 · run.py: no test matches test_lanes with -k andon_nofollow [ran] [world c30dcdb9a4] (2026-11-26T22:47:18Z)
## Log
- 2026-11-22T10:16:23Z created
- 2026-11-22T10:16:29Z set depends_on=['T-5807']
- 2026-11-22T10:16:30Z set priority=urgent
- 2026-11-22T10:32:25Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5809.builder.md
- 2026-11-22T10:32:57Z focused
- 2026-11-22T10:32:57Z predicted from its closes: 6 min, 1 attempt(s)
- 2026-11-22T10:34:50Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-22T16:05:32Z left out of a merge train: its merge turns the repo-shape classes red (test_fast_equiv.Passthrough)
- 2026-11-22T16:05:34Z land: parked: its merge turns the repo-shape classes red (test_fast_equiv.Passthrough)
- 2026-11-22T18:58:43Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-a2abd04a6cc64f24d removed, work kept on worktree-agent-a2abd04a6cc64f24d — recovery 1 of 2: red after merge
- 2026-11-22T18:58:46Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5809.builder.md
- 2026-11-26T22:47:53Z set depends_on=['T-5807', 'T-6237']
- 2026-11-27T12:24:57Z planning pass: scope plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4340 [FIX M, done, 3 steps] FIX: after sampo focus T-ID ran in a .claude/worktrees lane (it printed 'running the… — lesson: A guard that reads state keyed by the calle…
- T-4217 [FEATURE S, done, 2 steps] FEATURE: sampo next leads with the top open concern (T-4188 follow-up): today lane-merge… — lesson: A hook path that must not fold a le…
- T-4831 [FIX S, done, 2 steps] FIX: profile.rebuild() returns without rewriting when build() is empty (no seed, no… — lesson: a derived file whose sources went empty is r…
- decision 2026-11-04: T-2852 andon: the section pages' shell and section language live in a new site/sections.css (linked after style.css, hash-versioned); bespoke compon…
## Close fields
CHANGELOG: lane rm's ANDON note copy now opens the file without following links, checks the opened file is a regular one within the size cap and reads at most the cap, refusing a swap to a link or a grown file (T-5809).
TITLE: ANDON note copy opens O_NOFOLLOW and reads at most the cap (T-5809)
LESSON: a check and the use that follows it are two moments: re-check on the opened descriptor, never on the path.
NUMBERS: none: a hardening of one copy, no metric moves
DOCS: none: internal behaviour of an existing refusal
