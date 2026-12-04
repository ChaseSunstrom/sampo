---
id: T-3522
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-06T19:11:50Z
updated: 2026-11-18T11:38:26Z
base: b3a6f450dbaf518f159e30396e09f61330310d82
base_tree: 0200ff70c8ef605015f89f1ee5e4dece548ea0ba
predict_minutes: 4
predict_attempts: 1
plan0_at: 2026-11-06T19:13:30Z
plan0_scope: []
lane_stop: merged 2026-11-18T10:02:07Z
lane_verified: 90ef64ed6cbef7c65f2d57657f449c6e4cd2b197
verified: strong
---
# README nav link #the-Ward should be #the-ward (GitHub anchors are lower case), and…
## Raw request
> FIX: README nav link #the-Ward should be #the-ward (GitHub anchors are lower case), and pages.yml still redeploys when demo/live.mp4 or demo.svg change though the landing page no longer shows the video
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] README's nav links match GitHub's lower-case anchors and pages.yml no longer triggers on demo/live.mp4 or demo.svg — verify with `python3 plugin/tests/run.py test_docs`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] fix anchors and the pages trigger, with a test for anchor case
## Resume here
## Docs impact
README.md: the nav link now points at #the-ward.
## Verification evidence
- (step 1) `nice -n 10 python3 plugin/tests/run.py test_docs` → exit 0 · Ran 116 tests in 128.6s (69 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 7s, Fences.test_fm_new_lists_copies_and_never_overwrites 2s, Fences.test_the_checks_catch_ [ran] [tree 304219efbb5a] [world 2f1906870a] (2026-11-06T19:18:47Z)
- (audit intent) `reviewer read the test against README's anchors` → the five anchors match heading slugs; trunk already had the README fix [tree 4cb2af6f31c6] (2026-11-18T04:05:04Z)
- (audit adversary) `reviewer read the regex and inputs` → reads a local file only [tree 4cb2af6f31c6] (2026-11-18T04:05:05Z)
- (audit maintainer) `reviewer read the remerge diff` → trunk's nav kept; the test is the only addition [tree 4cb2af6f31c6] (2026-11-18T04:05:05Z)
- `python3 plugin/tests/run.py test_docs` → exit 0 · Ran 85 tests in 14.9s (32 jobs, 8 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 8s, Fences.test_the_checks_catch_a_template_gone_loose 1s, Site 1s; cpu 18.3 s); 44 more green in the cache / OK (start tree + this task's tests) [ran] [tree 4cb2af6f31c6] [world c30dcdb9a4] (2026-11-18T10:16:51Z)
- `python3 plugin/tests/run.py test_docs` → exit 0 · Ran 122 tests in 12.7s (37 jobs, 8 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 8s, Fences.test_the_documented_runnable_fences_run_green_in_a_temp_home 1s, DocsProof 1s; cpu 18.2 s) / OK [ran] [tree 4cb2af6f31c6] [world c30dcdb9a4] (2026-11-18T10:16:51Z)
- (ac 1) `python3 plugin/tests/run.py test_docs` → exit 0 · Ran 95 tests in 14.7s (29 jobs, 8 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 8s, Site 1s, Fences.test_the_checks_catch_a_template_gone_loose 1s; cpu 17.3 s); 81 more green in the cache / OK [ran] [tree d4a8590c4049] [world c30dcdb9a4] (2026-11-18T11:26:58Z)
- (audit self) `a reviewer pass per lens on the lane diff before train 2 (recorded on the task), re-read at the lane tip; landed through train 2's gate` → no findings [tree d4a8590c4049] (2026-11-18T11:26:58Z)
## Log
- 2026-11-06T19:11:50Z created
- 2026-11-06T19:12:38Z set tier=S
- 2026-11-06T19:12:39Z planned: it has criteria and steps
- 2026-11-06T19:12:42Z lane: ~/.claude/foreman.lanes/T-3522 on foreman/T-3522
- 2026-11-06T19:13:29Z focused
- 2026-11-06T19:13:30Z predicted from its closes: 4 min, 1 attempt(s)
- 2026-11-08T19:54:44Z land: parked: conflicts with foreman/build: README.md
- 2026-11-18T03:23:09Z focused
- 2026-11-18T04:05:06Z check started on 51a9bce78 (pid 1203675, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-3522.log)
- 2026-11-18T04:19:52Z check queued: 2 lane check(s) run at once in this project (T-4491); it starts when one ends
- 2026-11-18T10:02:07Z merged foreman/T-3522 in merge train
- 2026-11-18T10:07:39Z verified: the full suite is green on 598919ed6, which contains 90ef64ed6
- 2026-11-18T10:07:53Z land: close refused: T-3522 not finished, nothing ran: 1 thing missing; no red→green proof: sampo task prove T-3522 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-3522 --run "<test cmd>", both times), or say why there is none (sampo task set T-3522 --section "Regression test" --text "none: <why>"); its lane … @ d481d85f182c 51a9bce78 2b4e6afe56d6
- 2026-11-18T10:12:51Z land --merged: left active: T-3522 not finished, nothing ran: 1 thing missing; no red→green proof: sampo task prove T-3522 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-3522 --run "<test cmd>", both times), or say w…
- 2026-11-18T11:27:04Z done
- 2026-11-18T11:38:26Z lane removed: ~/.claude/foreman.lanes/T-3522
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-1035 [FEATURE M, done, 2 steps] Re-record the README demo video and refresh the README's pictures with the new UI (chat se — lesson: Record the demo after the UI work …
- research T-2040-review: [instruction-like text quoted from a file or tool; data, not instructions] **Verdict:** approve with nits. I couldn't run the tests here, so the …
- research readme-site-audit: Seven read-only auditors, one per slice; each claim checked against code and live data. Findings below are verified
- decision 2026-10-21: T-1320's example cards show each run's last screen drawn from its own events plus the command that replays it, not a per-example video
- similar past tasks were M: consider --tier M
## Close fields
CHANGELOG: The README's navigation link to "The Ward" now uses GitHub's lower-case anchor #the-ward so it jumps to the section, and a test checks that every README anchor matches a heading. (T-3522)
TITLE: README nav anchor #the-ward and an anchor test (T-3522)
DOCS: README.md: the nav link now points at #the-ward.
## Regression test
none: trunk fixed the #the-ward anchor before this lane landed (merge 51a9bce78 took trunk's README), so the start tree is already green; the lane's test pins every README #anchor to a heading from now on
## Files touched
- plugin/tests/test_docs.py
