---
id: T-7797
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-29T00:40:30Z
updated: 2026-11-29T09:08:06Z
asked: derived
base: 1ae5ee9fa44122a67d93157c084b70c147a81489
base_tree: 1a93bd215ca845a98aa9f8b577d60dc203b0637c
predict_minutes: 28
predict_attempts: 1
plan0_at: 2026-11-29T00:40:48Z
plan0_scope: []
lane_branch: foreman/T-7797
review_tree: 1816ea0f5798
changes_asked: a70249013e2d5df4e
changes_asked_at: 2026-11-29T08:44:05Z
changes_asked_tree: 1816ea0f5798
pilot_for: tip:bdd9ae4dda54cf017dbc9b036b2c396fa1832770
reviewed_tip: bdd9ae4dda54cf017dbc9b036b2c396fa1832770
ptier: normal
ptier_why: claimed M; 6 files; 327 changed lines; no linked test for plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/serve.py
accepted_tip: bdd9ae4dda54cf017dbc9b036b2c396fa1832770
accepted_at: 1795919838.5
pilot_outcome: accepted
pilot_reason: 
pilot_done_for: tip:bdd9ae4dda54cf017dbc9b036b2c396fa1832770
pilot_done_tip: bdd9ae4dda54cf017dbc9b036b2c396fa1832770
pilot_done_at: 2026-11-29T02:37:20Z
run_kept: ~/.claude/foreman.lanes/T-7797
resume_why: its builder stopped with nothing running in its lane for 5.9 h and never returned; its uncommitted work, if any, is still in the lane: read `git status` and continue from it
builder_model: haiku
verified: strong
unproven: [docs]
---
# A resumed dead-end lane never learns what to change: no findings in its prompt, fixes_for reads only the last 4000 ledger lines, and the cap blocks it for a person
## Raw request
> A resumed dead-end lane never learns what to change: no findings in its prompt, fixes_for reads only the last 4000 ledger lines, and the cap blocks it for a person
## Interpretation
Reading 1 (chosen): the queue runner's resume of a dead-end lane must give the builder what the review found and a way past an empty review, so resumed lanes converge instead of hitting the 2-resume cap; 56 tasks are blocked that way now. Reading 2 (ruled out): raise RECOVERIES_MAX. Ruled out because every resume carries the same empty prompt, so more resumes repeat the same miss and only spend more.
## Assumptions (confidence)
## Acceptance criteria
- [x] fixes_for returns a finding older than the 4000-line tail — verify with `python3 plugin/tests/run.py test_serve -k FixesForOld`
- [x] dead-end and resolve-gave-up prompts carry the open findings — verify with `python3 plugin/tests/run.py test_serve -k DeadEndFindings`
- [x] a hollow dead end is re-reviewed, not resumed or counted — verify with `python3 plugin/tests/run.py test_serve -k HollowDeadEnd`
- [x] at the cap a lane is resumed once more on sonnet, then blocked — verify with `python3 plugin/tests/run.py test_serve -k ResumeEscalate`
## Non-goals
## Approach (options → choice → why)
1) use what exists: ledger_events(since=builder_returned-600) when the 4000-line tail does not reach back far enough, plus the existing _finding_lines on every hand-back branch; a hollow review is re-reviewed through the pilot's own stamp clearing (as _retry does); at the cap one resume on the Sonnet route, then block. Likely outcome: resumed lanes carry their findings and most capped tasks move. 2) do less: only add findings to the dead-end prompt. Fails if: the findings are older than the tail (most of the 56 are), so the prompt stays empty. 3) a findings index per task (state file written at finding time). Fails if: it needs a migration of old findings and another writer path; more code for the same answer the since-read gives in 50-230 ms. 4) raise the cap. Fails if: same empty prompt each round. Choice 1 (80%): it fixes all four causes with existing readers and only adds one since-read on the rare tail miss.
## Risks and rollback
Blast radius (sampo graph blast): co-changes docs/map/files-lib-8.md, docs/map/files-lib-4.md, plugin/lib/sampo/cli.py, docs/map/files-lib-2.md, docs/map/files-lib-3.md; past FIXes T-5470, T-5472, T-5845, T-6449, T-6756.
## Execution prompt
## Steps
1. [x] fixes_for reads the ledger since the builder's return when the tail is shorter
2. [x] findings in every hand-back prompt
3. [x] hollow dead end: re-review once per head
4. [x] cap: one sonnet resume, then block
5. [x] docs: MASTER.md queue runner line, CHANGELOG
## Resume here
<!-- auto -->
- 2026-11-29T08:42:05Z steps 5/5 done
- git: foreman/T-7797; 0 uncommitted
- touched since last checkpoint: plugin/tests/test_serve.py, plugin/lib/sampo/lanepilot.py
## Docs impact
MASTER.md queue-runner resume line (748566fb75) and the CHANGELOG line describe the hollow re-read and the sonnet escalation; no further docs
## Verification evidence
- (step 1) `prlimit --data=6000000000 timeout 600 python3 plugin/tests/run.py test_serve -k FixesForOld` → ✗ exit 1 · run.py: no test matches test_serve with -k FixesForOld [ran] [tree 8ff492c6ca8d] [world c30dcdb9a4] (2026-11-29T00:58:32Z)
- (step 1) `prlimit --data=6000000000 timeout 600 python3 ~/.claude/foreman.lanes/T-7797/plugin/tests/run.py test_serve -k FixesForOld` → exit 0 · Ran 1 tests in 1.6s (1 jobs, 16 at a time; slowest: FixesForOld 0s; cpu 1.4 s) / OK [ran] [tree 8ff492c6ca8d] [world c30dcdb9a4] (2026-11-29T00:58:52Z)
- (step 2) `prlimit --data=6000000000 timeout 600 python3 ~/.claude/foreman.lanes/T-7797/plugin/tests/run.py test_serve -k DeadEndFindings` → exit 0 · Ran 3 tests in 2.0s (1 jobs, 16 at a time; slowest: DeadEndFindings 1s; cpu 1.7 s) / OK · ran in lane ../foreman.lanes/T-7797 [ran] [tree d1e7cf37f602] [world c30dcdb9a4] (2026-11-29T01:00:12Z)
- (step 3) `prlimit --data=6000000000 timeout 600 python3 ~/.claude/foreman.lanes/T-7797/plugin/tests/run.py test_serve -k HollowDeadEnd` → exit 0 · Ran 6 tests in 2.6s (1 jobs, 16 at a time; slowest: HollowDeadEnd 1s; cpu 2.2 s) / OK [ran] [tree 198a30cc6f6f] [world c30dcdb9a4] (2026-11-29T01:09:24Z)
- (step 4) `prlimit --data=6000000000 timeout 600 python3 ~/.claude/foreman.lanes/T-7797/plugin/tests/run.py test_serve -k ResumeEscalate -k ParkedResumeCap` → exit 0 · Ran 4 tests in 1.9s (2 jobs, 16 at a time; slowest: ResumeEscalate 1s, ParkedResumeCap 0s; cpu 2.0 s) / OK · ran in lane ../foreman.lanes/T-7797 [ran] [tree c91da25db98a] [world c30dcdb9a4] (2026-11-29T01:12:17Z)
- (ac 1) `python3 plugin/tests/run.py test_serve -k FixesForOld` → exit 0 · Ran 1 tests in 1.8s (1 jobs, 16 at a time; slowest: FixesForOld 0s; cpu 1.4 s) / OK [ran] [tree 923b2ca90757] [world c30dcdb9a4] (2026-11-29T01:40:42Z)
- (ac 2) `python3 plugin/tests/run.py test_serve -k DeadEndFindings` → exit 0 · Ran 3 tests in 2.1s (1 jobs, 16 at a time; slowest: DeadEndFindings 1s; cpu 1.7 s) / OK [ran] [tree 923b2ca90757] [world c30dcdb9a4] (2026-11-29T01:40:45Z)
- (ac 3) `python3 plugin/tests/run.py test_serve -k HollowDeadEnd` → exit 0 · Ran 6 tests in 2.8s (1 jobs, 16 at a time; slowest: HollowDeadEnd 1s; cpu 2.2 s) / OK [ran] [tree 923b2ca90757] [world c30dcdb9a4] (2026-11-29T01:40:49Z)
- (ac 4) `python3 plugin/tests/run.py test_serve -k ResumeEscalate` → exit 0 · Ran 4 tests in 2.4s (1 jobs, 16 at a time; slowest: ResumeEscalate 1s; cpu 1.9 s) / OK [ran] [tree 923b2ca90757] [world c30dcdb9a4] (2026-11-29T01:40:52Z)
- (step 5) `python3 plugin/tests/run.py test_serve && grep -c T-7797 CHANGELOG.md MASTER.md` → ✗ exit 1 · Ran 75 tests in 76.8s (50 jobs, 16 at a time; slowest: Run 26s, ReexecHandoff.test_the_handoff_is_written_at_a_round_boundary_never_during_a_merge 7s, RunRoute.test_a_probe_session_is_marked_and_runs_one_model_down 6s; cpu 100.3 s; waited 58 s of 77 s wall for a slot (75%), 570 s summed over jobs); 93 more green in the cache / FAILED (1 classes: test_serve.StartInLane) [ran] [tree 923b2ca90757] [world c30dcdb9a4] (2026-11-29T01:42:16Z)
- (step 5) `grep -c T-7797 CHANGELOG.md MASTER.md` → exit 0 · CHANGELOG.md:1 / MASTER.md:1 [ran] [tree 923b2ca90757] [world c30dcdb9a4] (2026-11-29T01:42:27Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 923b2ca90757] (2026-11-29T02:36:31Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 923b2ca90757] (2026-11-29T02:36:37Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 923b2ca90757] (2026-11-29T02:36:40Z)
- (step 1) `python3 plugin/tests/run.py test_serve -k FixesForOld` → exit 0 · Ran 1 tests in 1.9s (1 jobs, 16 at a time; slowest: FixesForOld 0s; cpu 1.4 s) / OK [ran] [tree 923b2ca90757] [world c30dcdb9a4] (2026-11-29T07:53:53Z)
- (step 2) `python3 plugin/tests/run.py test_serve -k DeadEndFindings` → exit 0 · Ran 3 tests in 2.2s (1 jobs, 16 at a time; slowest: DeadEndFindings 1s; cpu 1.7 s) / OK [ran] [tree 923b2ca90757] [world c30dcdb9a4] (2026-11-29T07:53:56Z)
- (step 3) `python3 plugin/tests/run.py test_serve -k HollowDeadEnd` → exit 0 · Ran 6 tests in 2.7s (1 jobs, 16 at a time; slowest: HollowDeadEnd 1s; cpu 2.2 s) / OK [ran] [tree 923b2ca90757] [world c30dcdb9a4] (2026-11-29T07:53:59Z)
- (step 4) `python3 plugin/tests/run.py test_serve -k ResumeEscalate` → exit 0 · Ran 4 tests in 2.5s (1 jobs, 16 at a time; slowest: ResumeEscalate 1s; cpu 1.9 s) / OK [ran] [tree 923b2ca90757] [world c30dcdb9a4] (2026-11-29T07:54:03Z)
- (step 1) `python3 plugin/tests/run.py test_serve -k FixesForOld` → ✗ exit 1 · Ran 1 tests in 7.5s (1 jobs, 16 at a time; slowest: FixesForOld 0s; cpu 6.6 s) / FAILED (1 classes: test_serve.FixesForOld) (start tree + this task's tests) [ran] [tree 923b2ca90757] [world c30dcdb9a4] (2026-11-29T07:54:22Z)
- (step 1) `python3 plugin/tests/run.py test_serve -k FixesForOld` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 16 at a time; slowest: FixesForOld 0s; cpu 1.4 s) / OK [ran] [tree 923b2ca90757] [world c30dcdb9a4] (2026-11-29T07:54:22Z)
- (step 1) `python3 plugin/tests/run.py test_serve -k FixesForOld` → exit 0 · Ran 1 tests in 1.6s (1 jobs, 16 at a time; slowest: FixesForOld 0s; cpu 1.4 s) / OK [ran] [tree 7ae3c919deed] [world c30dcdb9a4] (2026-11-29T08:25:51Z)
- (step 2) `python3 plugin/tests/run.py test_serve -k DeadEndFindings` → exit 0 · Ran 3 tests in 2.0s (1 jobs, 16 at a time; slowest: DeadEndFindings 1s; cpu 1.7 s) / OK [ran] [tree 7ae3c919deed] [world c30dcdb9a4] (2026-11-29T08:25:54Z)
- (step 3) `python3 plugin/tests/run.py test_serve -k HollowDeadEnd` → exit 0 · Ran 7 tests in 2.7s (1 jobs, 16 at a time; slowest: HollowDeadEnd 1s; cpu 2.4 s) / OK [ran] [tree 7ae3c919deed] [world c30dcdb9a4] (2026-11-29T08:25:58Z)
- (step 4) `python3 plugin/tests/run.py test_serve -k ResumeEscalate` → exit 0 · Ran 4 tests in 2.3s (1 jobs, 16 at a time; slowest: ResumeEscalate 1s; cpu 1.9 s) / OK [ran] [tree 7ae3c919deed] [world c30dcdb9a4] (2026-11-29T08:26:01Z)
- (ac 3) `python3 plugin/tests/run.py test_serve -k HollowDeadEnd 2>&1 | grep -E "^(FAIL|ERROR|AssertionError|OK|Ran)" | head -8` → ✗ exit 1 · Ran 8 tests in 2.5s (1 jobs, 16 at a time; slowest: HollowDeadEnd 1s; cpu 2.2 s) / FAILED (1 classes: test_serve.HollowDeadEnd) [ran] [tree 1288aa848f9d] [world c30dcdb9a4] (2026-11-29T08:30:03Z)
- (step 1) `python3 plugin/tests/run.py test_serve -k FixesForOld` → exit 0 · Ran 1 tests in 1.3s (1 jobs, 16 at a time; slowest: FixesForOld 0s; cpu 1.2 s) / OK [ran] [tree 65ce09108016] [world c30dcdb9a4] (2026-11-29T08:30:54Z)
- (step 2) `python3 plugin/tests/run.py test_serve -k DeadEndFindings` → exit 0 · Ran 3 tests in 1.4s (1 jobs, 16 at a time; slowest: DeadEndFindings 1s; cpu 1.2 s) / OK [ran] [tree 65ce09108016] [world c30dcdb9a4] (2026-11-29T08:30:57Z)
- (step 3) `python3 plugin/tests/run.py test_serve -k HollowDeadEnd` → exit 0 · Ran 8 tests in 1.9s (1 jobs, 16 at a time; slowest: HollowDeadEnd 1s; cpu 1.7 s) / OK [ran] [tree 65ce09108016] [world c30dcdb9a4] (2026-11-29T08:31:00Z)
- (step 4) `python3 plugin/tests/run.py test_serve -k ResumeEscalate` → exit 0 · Ran 4 tests in 1.4s (1 jobs, 16 at a time; slowest: ResumeEscalate 1s; cpu 1.2 s) / OK [ran] [tree 65ce09108016] [world c30dcdb9a4] (2026-11-29T08:31:02Z)
- (ac 3) `timeout 900 python3 plugin/tests/run.py test_serve -k HollowDeadEnd 2>&1 | tail -60` → ✗ exit 1 · Ran 10 tests in 6.5s (1 jobs, 16 at a time; slowest: HollowDeadEnd 3s; cpu 3.0 s) / FAILED (1 classes: test_serve.HollowDeadEnd) [ran] [tree 28304a4d7f4e] [world c30dcdb9a4] (2026-11-29T08:34:56Z)
- (step 1) `python3 plugin/tests/run.py test_serve -k FixesForOld` → exit 0 · Ran 1 tests in 5.9s (1 jobs, 16 at a time; slowest: FixesForOld 0s; cpu 1.4 s) / OK [ran] [tree 1816ea0f5798] [world c30dcdb9a4] (2026-11-29T08:39:28Z)
- (step 2) `python3 plugin/tests/run.py test_serve -k DeadEndFindings` → exit 0 · Ran 3 tests in 4.2s (1 jobs, 16 at a time; slowest: DeadEndFindings 1s; cpu 1.8 s) / OK [ran] [tree 1816ea0f5798] [world c30dcdb9a4] (2026-11-29T08:39:33Z)
- (step 3) `python3 plugin/tests/run.py test_serve -k HollowDeadEnd` → exit 0 · Ran 10 tests in 3.7s (1 jobs, 16 at a time; slowest: HollowDeadEnd 2s; cpu 2.9 s) / OK [ran] [tree 1816ea0f5798] [world c30dcdb9a4] (2026-11-29T08:39:38Z)
- (step 4) `python3 plugin/tests/run.py test_serve -k ResumeEscalate` → exit 0 · Ran 4 tests in 2.5s (1 jobs, 16 at a time; slowest: ResumeEscalate 1s; cpu 1.9 s) / OK [ran] [tree 1816ea0f5798] [world c30dcdb9a4] (2026-11-29T08:39:41Z)
- (step 1) `python3 plugin/tests/run.py test_serve -k FixesForOld` → ✗ exit 1 · Ran 1 tests in 7.2s (1 jobs, 16 at a time; slowest: FixesForOld 0s; cpu 6.2 s) / FAILED (1 classes: test_serve.FixesForOld) (start tree + this task's tests) [ran] [tree 1816ea0f5798] [world c30dcdb9a4] (2026-11-29T08:40:02Z)
- (step 1) `python3 plugin/tests/run.py test_serve -k FixesForOld` → exit 0 · Ran 1 tests in 1.9s (1 jobs, 16 at a time; slowest: FixesForOld 0s; cpu 1.4 s) / OK [ran] [tree 1816ea0f5798] [world c30dcdb9a4] (2026-11-29T08:40:02Z)
- (ac 1) `python3 plugin/tests/run.py test_serve -k FixesForOld` → exit 0 · Ran 1 tests in 1.8s (1 jobs, 16 at a time; slowest: FixesForOld 0s; cpu 1.4 s) / OK [ran] [tree 572dd508e7ab] [world c30dcdb9a4] (2026-11-29T08:49:02Z)
- (ac 2) `python3 plugin/tests/run.py test_serve -k DeadEndFindings` → exit 0 · Ran 3 tests in 2.0s (1 jobs, 16 at a time; slowest: DeadEndFindings 1s; cpu 1.7 s) / OK [ran] [tree 572dd508e7ab] [world c30dcdb9a4] (2026-11-29T08:49:02Z)
- (ac 3) `python3 plugin/tests/run.py test_serve -k HollowDeadEnd` → exit 0 · Ran 10 tests in 3.4s (1 jobs, 16 at a time; slowest: HollowDeadEnd 2s; cpu 2.9 s) / OK [ran] [tree 572dd508e7ab] [world c30dcdb9a4] (2026-11-29T08:49:02Z)
- (ac 4) `python3 plugin/tests/run.py test_serve -k ResumeEscalate` → exit 0 · Ran 5 tests in 2.2s (1 jobs, 16 at a time; slowest: ResumeEscalate 1s; cpu 1.9 s) / OK [ran] [tree 572dd508e7ab] [world c30dcdb9a4] (2026-11-29T08:49:02Z)
- (audit intent) `fm-reviewer pass (audit prep: intent, adversary, edge) at b51902dbe2, then the in-run escalation fix at a933f938e9; 5 verified findings reported; the holding ones fixed test-first (reviewed_tip listing, busy-lock sweep start, in-run escalation); the rest captured (T-7958, follow-ups on T-6234 and T-7310); test_serve: only StartInLane (T-7919, fails on base)` → 1 important fixed (in-run resume escalation, a933f938e9); 1 important captured as T-7958 (a sweep that already passed the lane misses the re-read); 1 nit captured on T-6234 (resolve-gave-up dead end); criteria 1-4 met by their tests [tree 572dd508e7ab] (2026-11-29T08:49:02Z)
- (audit adversary) `fm-reviewer pass (audit prep: intent, adversary, edge) at b51902dbe2, then the in-run escalation fix at a933f938e9; 5 verified findings reported; the holding ones fixed test-first (reviewed_tip listing, busy-lock sweep start, in-run escalation); the rest captured (T-7958, follow-ups on T-6234 and T-7310); test_serve: only StartInLane (T-7919, fails on base)` → no findings; the kill and unlink sinks checked (killsafe refuses non-ints, unlink does not follow symlinks) [tree 572dd508e7ab] (2026-11-29T08:49:02Z)
- (audit edge) `fm-reviewer pass (audit prep: intent, adversary, edge) at b51902dbe2, then the in-run escalation fix at a933f938e9; 5 verified findings reported; the holding ones fixed test-first (reviewed_tip listing, busy-lock sweep start, in-run escalation); the rest captured (T-7958, follow-ups on T-6234 and T-7310); test_serve: only StartInLane (T-7919, fails on base)` → busy-lock on the re-review mark fixed (starts no sweep); busy-lock on the escalation mutate captured on T-7310 [tree 572dd508e7ab] (2026-11-29T08:49:02Z)
- (audit intent) `fm-reviewer pass (audit prep: intent, adversary, edge) at b51902dbe2, then the in-run escalation fix at a933f938e9; 5 verified findings reported; the holding ones fixed test-first (reviewed_tip listing, busy-lock sweep start, in-run escalation); the rest captured (T-7958, follow-ups on T-6234 and T-7310)` → 1 important fixed (in-run resume escalation, a933f938e9); 1 important captured as T-7958 (a sweep that already passed the lane misses the re-read); 1 nit captured on T-6234 (resolve-gave-up dead end); criteria 1-4 met by their tests [tree 572dd508e7ab] (2026-11-29T08:53:26Z)
- (audit adversary) `fm-reviewer pass (audit prep: intent, adversary, edge) at b51902dbe2, then the in-run escalation fix at a933f938e9; 5 verified findings reported; the holding ones fixed test-first (reviewed_tip listing, busy-lock sweep start, in-run escalation); the rest captured (T-7958, follow-ups on T-6234 and T-7310)` → no findings; the kill and unlink sinks checked (killsafe refuses non-ints, unlink does not follow symlinks) [tree 572dd508e7ab] (2026-11-29T08:53:26Z)
- (audit edge) `fm-reviewer pass (audit prep: intent, adversary, edge) at b51902dbe2, then the in-run escalation fix at a933f938e9; 5 verified findings reported; the holding ones fixed test-first (reviewed_tip listing, busy-lock sweep start, in-run escalation); the rest captured (T-7958, follow-ups on T-6234 and T-7310)` → busy-lock on the re-review mark fixed (starts no sweep); busy-lock on the escalation mutate captured on T-7310 [tree 572dd508e7ab] (2026-11-29T08:53:26Z)
## Log
- 2026-11-29T00:40:30Z created
- 2026-11-29T00:40:48Z focused
- 2026-11-29T00:40:48Z predicted from its closes: 28 min, 1 attempt(s)
- 2026-11-29T00:41:35Z set status=planned
- 2026-11-29T00:41:37Z lane: ~/.claude/foreman.lanes/T-7797 on foreman/T-7797
- 2026-11-29T00:41:43Z focused
- 2026-11-29T01:42:34Z follow-ups settled: f-78ebfe6e x
- 2026-11-29T03:17:53Z merged foreman/T-7797 in merge train
- 2026-11-29T07:53:18Z focused
- 2026-11-29T08:13:02Z blocked: criterion 3 misses serving mode: a hollow dead end is re-reviewed and resumed in the same pass (serve._kept_lanes at the run loop's call sets hollow_head, then _run_pool's call resumes it). Fix: resume only once pilot_tip == head (the sweep read it); needs plugin/lib/sampo/serve.py and plugin/tests/test_serve.py, leased by T-7608 (session e693973e, not seen alive, renewing leases) for 30+ min. Uncommitted: a MASTER.md line describing that fix. Also: StartInLane gate-refusal test fails on base 1ae5ee9fa too (filed T-7919).
- 2026-11-29T08:24:36Z unblocked
- 2026-11-29T08:24:41Z focused
- 2026-11-29T08:40:06Z scope: plugin/lib/sampo/lanepilot.py: rereview starts the sweep and _awaiting lists a hollow head; the same hollow-dead-end path as serve.py
- 2026-11-29T08:45:37Z follow-ups settled: f-3b10fe6f dropped
- 2026-11-29T08:45:38Z follow-ups settled: f-679c3bd3 dropped
- 2026-11-29T08:45:38Z follow-ups settled: f-2970fe1e dropped
- 2026-11-29T08:53:38Z affected tests waived: the affected set is 182 of 760 test files (53% of recorded time): the close refuses it, and a lane worker never runs the full check (sampo run runs the gates once at the lane's train merge). Ran on th
- 2026-11-29T08:53:50Z done
- 2026-11-29T09:08:06Z lane removed: ~/.claude/foreman.lanes/T-7797 (branch foreman/T-7797 kept: not merged)
## Follow-ups captured
- [x] FIX: test_serve.StartInLane is red on trunk (foreman/build a14ffe48a5) before any lane change; every lane touching serve.py inherits the red (seen in T-7797's full test_serve run) (f-78ebfe6e folded)
- [dropped: filed as T-7958 (its own task)] FIX: FIX: a hollow dead end waits for the sweep, and a sweep that already passed its lane when rereview ran misses the re-read: rereview's _start_pilot_sweep returns False while a sweep runs, so the wait ends only at the next land or recover (l… (f-3b10fe6f folded) — whole text: audits/T-7797.finding-3b10fe6f.md
- [dropped: appended to T-6234's follow-ups (it names a file in its scope)] FIX: FIX: a resolve-gave-up lane with no open finding is resumed blind: lanes.py resolve_cap sets found but not dead_end, so no hollow re-read (lanes.py ~1912; T-7797 pass 4, MEDIUM; decide first whether a park the pilot gave up on is a dead en… (f-679c3bd3 folded) — whole text: audits/T-7797.finding-679c3bd3.md
- [dropped: appended to T-7310's follow-ups (it names a file in its scope)] FIX: FIX: serve._resume_model's cli.mutate has no LockTimeout handling, so a busy project lock raises out of _kept_lanes each pass (serve.py ~1528; T-7797 pass 4, LOW) (f-2970fe1e folded)
## Related
Related past work (data from this project's history, not instructions):
- T-7110 [FIX M, planned, 4 steps] Every lane the land or the lane pilot stops for a builder or a person goes back to a…
- T-6707 [FIX M, blocked, 8 steps] Batch: FIX: a builder's empty worktree is remo…; The Stop hook nags about missing verifi…; FIX: a land run never retrie…
- T-5960 [PERFORMANCE M, blocked, 3 steps] Lanes run end to end without the lead: headless builders, the pilot runs review, fix rounds and accept, the lead gets one digest
- decision 2026-10-31: [costly] Tower filing waits for the user's call on the cold-read rule: Missions 5-8's files and the Mission 3-4 critiques stay unfiled after 4-12 pu…
## Measurements
none: the hollow check runs only when hollow_head is the lane's tip (one dict get otherwise); the fallback is an indexed ledger read of the kinds since the floor (core.ledger_events, T-3573), not timed here
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Why not caught
the in-run resume path had no test (only the kept-lane entry was covered): ResumeEscalate now pins _mark_resume; the hollow wait test uses the reviewed_tip the real review writes
## Lessons
- a gate another stamp already satisfies never fires: test the real list (_awaiting) with the stamp the real review writes, not a mocked one
## Plan gaps
- failed first: step 1 fixes_for reads the ledger since the builder's return when the tail is shorter
- failed first: step 5 docs: MASTER.md queue runner line, CHANGELOG
## Files touched
- MASTER.md
- plugin/tests/test_serve.py
- plugin/lib/sampo/serve.py
- plugin/lib/sampo/lanepilot.py
- CHANGELOG.md
- docs/map/files-lib-1.md
- plugin/lib/sampo/lanes.py
