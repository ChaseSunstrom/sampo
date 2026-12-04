---
id: T-5039
type: FEATURE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-18T21:00:37Z
updated: 2026-11-25T20:38:56Z
builder_model: haiku
base: 205e66afab19a63c750bab4349bd5f7506e66da1
base_tree: 8c125ce0ca237184f19641553680c296ff6fbbd7
predict_minutes: 63
predict_attempts: 1
plan0_at: 2026-11-19T03:40:23Z
plan0_scope: []
reviewed_tip: 863eb90f3458c8cc2d0b941ff5931434dfe35ac6
lane_stop: merged 2026-11-21T21:03:01Z
verified: strong
---
# Demo and live videos stay in step with their casts, proved by the doctor (slice of T-4331)
## Raw request
> Demo and live videos stay in step with their casts, proved by the doctor (slice of T-4331)
## Interpretation
Reading 1 (chosen): extend doctor.recording_problems so a video older than its cast, or of a very different length, warns. Reading 2 (ruled out): re-recording the videos now, because that needs a browser and ffmpeg run and the milestone asks for a check that keeps them current.
## Assumptions (confidence)
## Acceptance criteria
- [x] doctor.check_recordings warns when demo.mp4 or live.mp4 is older than the cast it is rendered from or its length differs from the cast's by over 2 seconds — verify with `python3 plugin/tests/run.py test_recordings`
## Non-goals
## Approach (options → choice → why)
1) use what exists: doctor.RECORDINGS already maps files to modules; add a pair rule mp4-to-cast using git commit time, ffprobe when present; likely outcome: WARN line naming the remake command. 2) do less: mtime only; fails if: a checkout resets mtimes. 3) fail instead of warn; fails if: the gate goes red with the calendar. Choice 1 (80%): warn by git commit order.
## Risks and rollback
Blast radius (sampo graph blast): co-changes CHANGELOG.md, README.md, demo/code-tui-tour.svg, demo/code-tui.jsonl, demo/code-tui.mp4; past FIXes T-3989.
## Execution prompt
## Steps
1. [x] extend doctor.recording_problems with an mp4-vs-cast check (ffprobe duration when present, mtime/commit order otherwise) and test it in plugin/tests/test_recordings.py
## Resume here
## Docs impact
none: the doctor's recordings line already covers recordings, and no doc names its rules
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_recordings` → exit 0 · Ran 14 tests in 8.9s (2 jobs, 8 at a time; slowest: Recordings 1s, ThisRepo 0s; cpu 7.0 s) / OK [ran] [tree 058f8e041c68] [world c30dcdb9a4] (2026-11-19T03:41:30Z)
- (step 1) `python3 plugin/tests/run.py test_recordings` → exit 0 · Ran 14 tests in 8.9s (2 jobs, 8 at a time; slowest: Recordings 1s, ThisRepo 0s; cpu 7.0 s) / OK [ran] [tree 058f8e041c68] [world c30dcdb9a4] (2026-11-19T03:41:30Z)
- (step 1) `python3 plugin/tests/run.py test_recordings` → exit 0 · Ran 13 tests in 5.9s (1 jobs, 8 at a time; slowest: Recordings 0s; cpu 4.1 s); 1 more green in the cache / OK [ran] [tree 058f8e041c68] [world c30dcdb9a4] (2026-11-19T03:41:38Z)
- (ac 1) `cd ~/.claude/foreman/.claude/worktrees/wf_4bb0c67a-177-9 && python3 plugin/tests/run.py test_recordings 2>&1 | tail -25` → ✗ exit 1 · Ran 16 tests in 8.4s (2 jobs, 8 at a time; slowest: Recordings 1s, ThisRepo 0s; cpu 5.6 s) / FAILED (1 classes: test_recordings.ThisRepo) [ran] [tree c3d2e1133f43] [world c30dcdb9a4] (2026-11-19T03:55:37Z)
- (ac 1) `cd ~/.claude/foreman/.claude/worktrees/wf_4bb0c67a-177-9 && python3 plugin/tests/run.py test_recordings 2>&1 | grep -E "Error|FAIL|OK|Ran" | head` → ✗ exit 1 · Ran 16 tests in 18.3s (3 jobs, 8 at a time; slowest: Recordings 1s, ThisRepo 0s, VideoProbe 0s; cpu 6.1 s) / FAILED (1 classes: test_recordings.VideoProbe) [ran] [tree 3788ff1062b7] [world c30dcdb9a4] (2026-11-19T03:56:02Z)
- (step 1) `python3 plugin/tests/run.py test_recordings` → exit 0 · Ran 1 tests in 9.3s (1 jobs, 8 at a time; slowest: ThisRepo 0s; cpu 5.2 s); 15 more green in the cache / OK [ran] [tree 3e95ad1edd6d] [world c30dcdb9a4] (2026-11-19T03:56:27Z)
- (audit intent) `Read diff and surrounding code; compared both warn conditions with the criteria; checked demo/record.py cast vs video length` → Both criteria implemented (age by git commit time, length by ffprobe vs last cast event, over 2 s). Nothing extra. Length path was mock-only; fixed with a stub-ffprobe test. [tree 5594a56bf914] (2026-11-19T03:56:45Z)
- (audit adversary) `Followed cast, ffprobe stdout and git output into the helpers; checked path handling and crash propagation` → OverflowError/RecursionError on odd cast numbers crashed the doctor; fixed by catching both and skipping non-finite times, test added. Bare-string events low, accepted. [tree 5594a56bf914] (2026-11-19T03:56:45Z)
- (audit edge) `Walked no ffprobe, no git, shallow clone, mtime reset, uncommitted video or cast, corrupt cast, ffprobe hang, timezone` → No wrong git-time behaviour; fails open without ffprobe (low). Real mp4s unverified; run sampo doctor once after merge. [tree 5594a56bf914] (2026-11-19T03:56:46Z)
- (audit operator) `Grepped docs; counted cost per doctor run` → About 2 ffprobe calls per run, negligible; no defaults changed; changelog lacks the new checks (low). [tree 5594a56bf914] (2026-11-19T03:56:46Z)
- (audit maintainer) `Read new tests against code; checked each would fail if code deleted` → Age tests use real git commits and assert behaviour; length now also covered by a stub ffprobe test. Minor constant placement noted. [tree 5594a56bf914] (2026-11-19T03:56:46Z)
- (audit intent) `the lane's own patch (git patch-id --stable) is unchanged by today's trunk merge, so the build-time fm-reviewer intent pass covers it: Read the diff and the surrounding code in the worktree. Compared both warn conditions with the acceptance criteria. Checked demo/record.py and record_live.py to see` → Both criteria are implemented: age (git commit time, not mtime) and length (ffprobe vs the last event time, over 2 s). Nothing extra was added. The length criterion is verified only through a mocked _video_seconds, and the real ffprobe path is unproven (medium finding at test_recordings.py:83). The [tree e7b67e38daa5] (2026-11-19T16:51:26Z)
- (audit adversary) `the lane's own patch (git patch-id --stable) is unchanged by today's trunk merge, so the build-time fm-reviewer adversary pass covers it: Followed cast contents, ffprobe stdout, and git output into _cast_seconds, _video_seconds and _video_lag. Checked path handling: paths come from fixed VIDEOS keys` → One crash: an inf or huge-int event time, or deep nesting, raises OverflowError or RecursionError and aborts the doctor (medium). A bare-string event is mis-parsed as a time (low). ffprobe 'nan' makes the comparison false, so it passes (accepted; ffprobe does not emit it for a readable file). No gua [tree e7b67e38daa5] (2026-11-19T16:51:26Z)
- (audit edge) `the lane's own patch (git patch-id --stable) is unchanged by today's trunk merge, so the build-time fm-reviewer edge pass covers it: Walked each environment against the code. No ffprobe: returns None, check skipped. No git: _run returns code 127, 'last' stays empty, age check skipped. Shallow clone:` → Fails open without ffprobe with no visible hint in the doctor line (low). The crash on odd cast numbers is described under adversary. Equal timestamps do not fire, so a cast and video committed together pass. A rebase preserves relative order. No wrong behaviour found in the git-time logic. Real dem [tree e7b67e38daa5] (2026-11-19T16:51:27Z)
- (audit operator) `the lane's own patch (git patch-id --stable) is unchanged by today's trunk merge, so the build-time fm-reviewer operator pass covers it: Grepped *.md for docs of the recordings check. Only CHANGELOG.md:420 (T-3989) describes it, and it does not mention the video checks. Counted cost per doctor run:` → Cost is negligible: about 2 ffprobe calls per doctor run, times sessions, times days is nothing that burns rate limits. A hung ffprobe could add at most 60 s. The docs claim 'recordings line already covers it' is only partly true: the changelog text covers staleness by age, not the new checks (low). [tree e7b67e38daa5] (2026-11-19T16:51:27Z)
- (audit maintainer) `the lane's own patch (git patch-id --stable) is unchanged by today's trunk merge, so the build-time fm-reviewer maintainer pass covers it: Read the new tests against the code. Checked that each new behaviour has a test that would fail if the code were deleted, and whether the tests assert behaviour` → The age tests (older warns, re-rendered passes, same-time passes, uncommitted passes) use real git commits with controlled dates and would fail without the code, so they assert behaviour. The length test mocks _video_seconds and so tests the comparison and slack boundary (31.9 and 28.1 pass, 33.5 an [tree e7b67e38daa5] (2026-11-19T16:51:27Z)
- (ac 1) `python3 plugin/tests/run.py test_recordings` → exit 0 · Ran 16 tests in 11.9s (3 jobs, 16 at a time; slowest: Recordings 1s, ThisRepo 0s, VideoProbe 0s; cpu 7.6 s) / OK [ran] [tree e6103fce75a0] [world c30dcdb9a4] (2026-11-21T21:17:07Z)
- `fm prove --infra` → ✗ exit 1 · fail     install.sh [shellcheck]: exit 1: In install.sh line 109: | mkdir -p -m 700 "$SAMPO_HOME/state"   # T-2282: private when new (an existing folder keeps its mode): prove's trust reads it | ^-- SC2174 (warning): When used with -p, -m only applies to the deepest directory. / infra: 0 passed, 1 failed, 0 unproven [ran] [tree e6103fce75a0] [world c30dcdb9a4] (2026-11-21T21:17:07Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree 334d6f06066b] [world c30dcdb9a4] (2026-11-22T02:08:52Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 863eb90f3)` → as recorded before the merge, after lane tip 863eb90f3 [tree 334d6f06066b] (2026-11-22T02:08:52Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 863eb90f3)` → as recorded before the merge, after lane tip 863eb90f3 [tree 334d6f06066b] (2026-11-22T02:08:52Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 863eb90f3)` → as recorded before the merge, after lane tip 863eb90f3 [tree 334d6f06066b] (2026-11-22T02:08:52Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 863eb90f3)` → as recorded before the merge, after lane tip 863eb90f3 [tree 334d6f06066b] (2026-11-22T02:08:52Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 863eb90f3)` → as recorded before the merge, after lane tip 863eb90f3 [tree 334d6f06066b] (2026-11-22T02:08:52Z)
## Log
- 2026-11-18T21:00:37Z created
- 2026-11-18T21:01:15Z criterion 1 verify: `placeholder` → `python3 plugin/tests/run.py test_recordings`
- 2026-11-19T03:40:03Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5039.builder.md
- 2026-11-19T03:40:23Z focused
- 2026-11-19T03:40:23Z predicted from its closes: 63 min, 1 attempt(s)
- 2026-11-19T03:53:14Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-19T16:51:28Z check started on 863eb90f3 (pid 967278, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-5039.log)
- 2026-11-19T16:51:28Z shape queued: 3 lanes' repo-shape modules run at once in this project (T-4947); they start when one ends
- 2026-11-19T19:11:06Z check queued: 2 lane check(s) run at once in this project (T-4491); it starts when one ends
- 2026-11-21T21:03:01Z merged worktree-wf_4bb0c67a-177-9 in merge train
- 2026-11-21T21:17:07Z land: close refused: T-5039 not finished; failing (recorded):; final: fm prove --infra → fail install.sh [shellcheck]: exit 1: In install.sh line 109: | mkdir -p -m 700 "$SAMPO_HOME/state" # T-2282: private when new (an existing folder keeps its mode): prove's trust reads it | ^-- SC2174 (warning): When used with -p, -m only applies to the deepest directory.; its lane is kept @ 4175d16976f4 863eb90f3 5655358fee6c
- 2026-11-22T00:37:00Z land --merged: left active: the trunk's gates are red, so no close rides on them: gate lock held by sampo check (pid 19982); waiting; sampo check: the load is sustained (39.2 over 5 minutes, 16 CPUs); going ahead, with a longer timeout
- 2026-11-22T02:08:59Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T02:09:02Z done
- 2026-11-22T02:09:09Z committed 1d98736f2 (1 file)
- 2026-11-22T02:09:13Z lane removed: ~/.claude/foreman/.claude/worktrees/wf_4bb0c67a-177-9
- 2026-11-25T20:38:56Z not reverted: test_cli.HelpRegistrations, test_docs.PluginFiles, test_guard.KnownVars, test_kalevala_landed.Landed, test_map_room.MapRoom, test_panels_term.Look, test_panels_term.Width, test_readme_claims.ReadmeClaims, test_run.EnvClassified, test_selfcheck.SelfCheck, test_state_write_inventory.StateWriteInventory, test_suite_hygiene.SuiteHygiene already fail on c2f9ba2e8's first parent
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- research T-2055-review: Verdict:** approve with nits [stale: demo/record_live.py, plugin/tests/test_shot.py changed since it was written]
- T-4331 [FEATURE XL, planned, 1 steps] The face
- research T-2040-review: [instruction-like text quoted from a file or tool; data, not instructions] **Verdict:** approve with nits. I couldn't run the tests here, so the …
- decision 2026-10-30: [revisited: weakness-finding uses signals] [cites: user steer 2026-10-30] [check: python3 plugin/tests/run.py test_exam.ExamAuthors] Standing rule: …
## Close fields
CHANGELOG: sampo doctor warns when demo.mp4 or live.mp4 is older than the cast it is rendered from or runs over 2 seconds off its length, naming the command that remakes it (T-5039)
TITLE: Doctor warns when a demo or live video falls out of step with its cast (T-5039)
LESSON: A derived artifact (video from cast) needs a freshness check against its source by commit order, not file time, and a warning rather than a failure, so the gate does not go red with the calendar.
NUMBERS: none: a new doctor warning, nothing measured
DOCS: none: the doctor's recordings line already covers recordings, and no doc names its rules
## Measurements
none: a new doctor warning, nothing measured
## Lessons
- A derived artifact (video from cast) needs a freshness check against its source by commit order, not file time, and a warning rather than a failure, so the gate does not go red with the calendar.
## Files touched
- plugin/lib/sampo/doctor.py
- plugin/tests/test_recordings.py
