---
id: T-6685
type: FIX
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/hooks.py, plugin/lib/sampo/userwords.py, plugin/tests/test_asked_first.py]
depends_on: []
source: discovered
created: 2026-11-26T01:50:25Z
updated: 2026-11-30T04:06:23Z
asked: derived
batch: [T-3762, T-6190]
planned_by: run-plan
plan_verify: [python3 -m pytest -q plugin/tests/test_asked_first.py, python3 -m pytest -q plugin/tests/test_hooks.py]
lane_branch: foreman/T-6685
base: 6f55c5dc8d03391ed7d3937f493c0e0f3f4c31e9
base_tree: 40241e8bdea4b167c66d385514260ba4efbcd962
predict_minutes: 28
predict_attempts: 1
plan0_at: 2026-11-30T02:12:33Z
plan0_scope: [plugin/lib/sampo/hooks.py, plugin/lib/sampo/userwords.py, plugin/tests/test_asked_first.py]
builder_model: haiku
review_tree: bc4d90898b5d
changes_asked: a1b197f554c489b32
changes_asked_at: 2026-11-30T02:21:24Z
changes_asked_tree: 28fcc305c162
ptier: normal
ptier_why: claimed M; 101 changed lines
verified: strong
pilot_for: tip:c0288e95179d8d6588ef2725ddf41371617af7bd
builder_returned: 2026-11-30T02:36:12Z
returned_tip: 5807ca649e0b15234adefbdd08e491b05350769c
pilot_outcome: accepted
pilot_reason: 
pilot_done_for: tip:c0288e95179d8d6588ef2725ddf41371617af7bd
pilot_done_tip: c0288e95179d8d6588ef2725ddf41371617af7bd
pilot_done_at: 2026-11-30T02:42:22Z
pilot_exc_tip: c0288e95179d8d6588ef2725ddf41371617af7bd
pilot_exc_tries: 1
pilot_exc_code: f763ae50c11c
pilot_exc_at: 2026-11-30T02:42:22Z
deferred_to: T-8528
deferred_tree: bc4d90898b5d
reviewed_tip: 125178c8078242afa98df73f59f1904124d9fe59
accepted_tip: 125178c8078242afa98df73f59f1904124d9fe59
accepted_at: 1796006689.1
lane_stop: refused 2026-11-30T04:06:23Z
lane_stop_tip: 125178c8078242afa98df73f59f1904124d9fe59
---
# Batch: The Stop hook's asks-the-user check fla…; The Stop hook's asks-the-user check fir…
## Raw request
> T-3762: FIX: the Stop hook's asks-the-user check flags a reply that answers the user's own question under a heading echoing it ('Would they help?') as asking the user; a question the reply itself answers right after, or one quoting the user, isn't an ask
> T-6190: The Stop hook's asks-the-user check fires on question marks inside a quoted or listed description (lens names glossed as 'does it do what the task asked?'), costing a turn and a repeated reply
## Interpretation
Reading 1: do T-3762, T-6190 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6685. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-3762: The Stop hook's asks-the-user check flags a reply that answers the user's own question... works — verify with `python3 plugin/tests/run.py test_hooks -k AnswersOwnQuestion`
- [x] T-6190: a reply whose only question marks sit inside list items that gloss a term, quotes or code is not flagged; a closing sentence that asks the user still is — verify with `python3 plugin/tests/run.py test_hooks -k AsksUserGloss`
## Non-goals
## Approach (options → choice → why)
1. use what exists: in the existing Stop-hook ask detector, strip list items that gloss a term, quoted spans and code before looking for question marks, and keep a closing sentence that asks the user; fails if: a closing sentence that asks the user sits inside a list item and gets stripped too. 2. do less: exclude only list items and leave quotes and code counted; likely outcome: quoted or code-embedded question marks still fire the hook and cost a turn. 3. answer-detection: skip a question when the reply itself answers it in the next sentence; fails if: it misses genuine asks that a later sentence happens to touch. Choice 1 (70%): stripping glosses, quotes and code covers the T-6190 cause directly, and the same pass lets T-3762's answered-question case be handled by the same reader of the reply's own sentences.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_hooks.py, plugin/tests/test_lanes.py, plugin/lib/sampo/core.py, plugin/lib/sampo/lanes.py, plugin/tests/test_cost.py; past FIXes T-6359, T-6441, T-6689, T-6706, T-6756.
## Execution prompt
## Steps
1. [x] T-3762: The Stop hook's asks-the-user check flags a reply that answers the user's own question…
2. [x] T-6190: test-first: AsksUserGloss red on trunk; the Stop hook's ask detector reads only the reply's own sentences outside list glosses, quotes and code
## Resume here
## Docs impact
none: the heuristic is internal to needs_user
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_hooks -k AnswersOwnQuestion` → exit 0 · Ran 4 tests in 1.5s (1 jobs, 16 at a time; slowest: AnswersOwnQuestion 0s; cpu 1.3 s) / OK [ran] [tree 28fcc305c162] [world c30dcdb9a4] (2026-11-30T02:14:47Z)
- (step 2) `python3 plugin/tests/run.py test_hooks -k AsksUserGloss` → exit 0 · Ran 5 tests in 1.6s (1 jobs, 16 at a time; slowest: AsksUserGloss 0s; cpu 1.3 s) / OK [ran] [tree 28fcc305c162] [world c30dcdb9a4] (2026-11-30T02:14:52Z)
- `python3 plugin/tests/run.py test_hooks -k AnswersOwnQuestion` → ✗ exit 1 · Ran 4 tests in 5.2s (1 jobs, 16 at a time; slowest: AnswersOwnQuestion 0s; cpu 5.0 s) / FAILED (1 classes: test_hooks.AnswersOwnQuestion) (start tree + this task's tests) [ran] [tree 28fcc305c162] [world c30dcdb9a4] (2026-11-30T02:17:59Z)
- `python3 plugin/tests/run.py test_hooks -k AnswersOwnQuestion` → exit 0 · Ran 4 tests in 1.5s (1 jobs, 16 at a time; slowest: AnswersOwnQuestion 0s; cpu 1.3 s) / OK [ran] [tree 28fcc305c162] [world c30dcdb9a4] (2026-11-30T02:17:59Z)
- `python3 plugin/tests/run.py test_hooks -k AsksUserGloss` → ✗ exit 1 · Ran 5 tests in 6.6s (1 jobs, 16 at a time; slowest: AsksUserGloss 0s; cpu 6.3 s) / FAILED (1 classes: test_hooks.AsksUserGloss) (start tree + this task's tests) [ran] [tree 28fcc305c162] [world c30dcdb9a4] (2026-11-30T02:18:12Z)
- `python3 plugin/tests/run.py test_hooks -k AsksUserGloss` → exit 0 · Ran 5 tests in 1.5s (1 jobs, 16 at a time; slowest: AsksUserGloss 0s; cpu 1.2 s) / OK [ran] [tree 28fcc305c162] [world c30dcdb9a4] (2026-11-30T02:18:12Z)
- (step 1) `python3 plugin/tests/run.py test_hooks -k AnswersOwnQuestion` → exit 0 · Ran 6 tests in 1.8s (1 jobs, 16 at a time; slowest: AnswersOwnQuestion 0s; cpu 1.3 s) / OK [ran] [tree bb8656949d5f] [world c30dcdb9a4] (2026-11-30T02:24:13Z)
- (step 2) `python3 plugin/tests/run.py test_hooks -k AsksUserGloss` → exit 0 · Ran 8 tests in 1.7s (1 jobs, 16 at a time; slowest: AsksUserGloss 0s; cpu 1.3 s) / OK [ran] [tree bb8656949d5f] [world c30dcdb9a4] (2026-11-30T02:24:15Z)
- (audit intent) `fm-reviewer round 1 read by hand; fixes tested` → changes needed, fixed: an echoed heading that starts with an ask phrase was flagged; answered headings are now dropped before the ask check (test added). A heading is exempt only when the next line shares a term (test: a heading with a non-answer is still flagged) [tree bb8656949d5f] (2026-11-30T02:24:22Z)
- (audit adversary) `fm-reviewer round 1, read by hand` → changes needed, fixed: numbered questions with a label were dropped as glosses; only bullets are gloss items now (test). A heading question with a non-answer was exempt; now it is flagged (test) [tree bb8656949d5f] (2026-11-30T02:24:22Z)
- (audit maintainer) `fm-reviewer round 1, read by hand` → changes needed, fixed: the quote and code tests passed on the old code; they now hold an ask phrase inside quotes or code (red on the old code). Heading check reuses _QUESTION_LINE; _ASK_PHRASES avoids an eager compile [tree bb8656949d5f] (2026-11-30T02:24:23Z)
- (audit operator) `fm-reviewer round 1` → ok; NUMBERS: needs_user per Stop reply on a 2.2 KB reply: 25 us -> 125 us, once per turn [tree bb8656949d5f] (2026-11-30T02:24:24Z)
- (audit edge) `fm-reviewer round 1` → ok: empty or None reply, CRLF, Unicode line breaks, tail slicing: no wrong behaviour found [tree bb8656949d5f] (2026-11-30T02:24:24Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k AnswersOwnQuestion` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T02:24:13Z [ran] [tree bb8656949d5f] [world c30dcdb9a4] (2026-11-30T02:24:46Z)
- (ac 2) `python3 plugin/tests/run.py test_hooks -k AsksUserGloss` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T02:24:15Z [ran] [tree bb8656949d5f] [world c30dcdb9a4] (2026-11-30T02:24:46Z)
- (audit edge) `fm-reviewer round 1 (5 lenses, read by hand), fixes tested; test_hooks -k AnswersOwnQuestion and -k AsksUserGloss green (14 tests); full test_hooks: only 3 reds that fail on the untouched base too (captured as T-8509)` → ok, no wrong behaviour found [tree bb8656949d5f] (2026-11-30T02:24:46Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k AnswersOwnQuestion` → exit 0 · Ran 6 tests in 5.5s (1 jobs, 16 at a time; slowest: AnswersOwnQuestion 0s; cpu 1.3 s) / OK [ran] [tree 3c4d755a1e333ecf76d54c894de191c429f0365e] [world c30dcdb9a4] (2026-11-30T02:36:25Z)
- (ac 2) `python3 plugin/tests/run.py test_hooks -k AsksUserGloss` → exit 0 · Ran 8 tests in 4.2s (1 jobs, 16 at a time; slowest: AsksUserGloss 0s; cpu 1.3 s) / OK [ran] [tree 3c4d755a1e333ecf76d54c894de191c429f0365e] [world c30dcdb9a4] (2026-11-30T02:36:25Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 3c4d755a1e33] (2026-11-30T02:40:17Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 3c4d755a1e33] (2026-11-30T02:40:18Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 3c4d755a1e33] (2026-11-30T02:42:20Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree bc4d90898b5d] (2026-11-30T02:44:44Z)
- (audit intent) `fm audit run (findings deferred to T-8528)` → ok [tree bc4d90898b5d] (2026-11-30T02:44:44Z)
- (audit adversary) `fm audit run (findings deferred to T-8528)` → ok [tree bc4d90898b5d] (2026-11-30T02:44:45Z)
- (audit edge) `fm audit run (findings deferred to T-8528)` → ok [tree bc4d90898b5d] (2026-11-30T02:44:45Z)
- (audit maintainer) `fm audit run (findings deferred to T-8528)` → ok [tree bc4d90898b5d] (2026-11-30T02:44:46Z)
## Log
- 2026-11-26T01:50:25Z created
- 2026-11-27T15:19:52Z planning pass: wrote approach, criteria from one model call
- 2026-11-27T15:19:58Z planning pass: scope plugin/lib/sampo/hooks.py, plugin/lib/sampo/userwords.py, plugin/tests/test_asked_first.py
- 2026-11-30T02:12:31Z lane: ~/.claude/foreman.lanes/T-6685 on foreman/T-6685
- 2026-11-30T02:12:33Z focused
- 2026-11-30T02:12:33Z predicted from its closes: 28 min, 1 attempt(s)
- 2026-11-30T02:12:45Z focused
- 2026-11-30T02:18:31Z NUMBERS: needs_user per Stop reply (2.2 KB, once per turn): 25 us -> 109 us; the Stop hook spawn costs ms
- 2026-11-30T02:18:34Z scope: plugin/tests/test_hooks.py is outside the scope globs, and the two criteria's verify commands (run.py test_hooks -k AnswersOwnQuestion / -k AsksUserGloss) name classes in it
- 2026-11-30T02:25:02Z done
- 2026-11-30T02:25:14Z committed c0288e9517 (3 files)
- 2026-11-30T02:36:12Z fm run: its session returned; the lane pilot reviews it
- 2026-11-30T02:42:23Z lane pilot: tip moved during review (lane was at 5807ca649e0b, now 125178c80782); nothing accepted, rerun the pilot
- 2026-11-30T03:59:45Z lane removed: ~/.claude/foreman.lanes/T-6685 (branch foreman/T-6685 kept: not merged)
- 2026-11-30T04:06:23Z land: parked: its change lands in plugin/tests/test_hooks.py::test_a_truncated_post_still_ends_its_call (task T-6753 (session 4de5841b)), which another lane's builder leases: wait for that lane to land or return, then the train takes it
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6797 [CLEAN M, blocked, 2 steps] Batch: Wrapper sets outside the guard drift fr…; fastbuild.corpus and test_fast_equiv ke… — lesson: a flag after any wrapper hides the…
- T-6712 [FEATURE S, done, 2 steps] Batch: Catch it earlier (T-3929): no test ran …; Catch it earlier (T-4445): the survey, …
- T-6716 [FIX M, done, 3 steps] Batch: 'fixed' is reported without checking th…; The friction digest reports a swallowed…; Friction's 'notes repeated 3… — lesson: A lane s…
- decision 2026-11-27: [costly] Parked T-6598 at a one-way, ambiguous step: T-3708: Never disable a useful capability outright (`rm`, `mv`, `git clean`, `truncate`, `dd`,…
- similar finished tasks took 2–3 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_breaker.py, plugin/tests/test_hooks.py, plugin/tests/test_userwords.py
## Preflight
Changed in scope since this was planned (2026-11-26): plugin/lib/sampo/hooks.py; re-ground the plan against them before editing
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Why not caught
the tests written first covered the reported shapes only; the audit's maintainer lens found the quote and code tests passed on the old code
## Lessons
- A fix for one ask shape must be checked against the sibling shapes the old code already gets right: a 'not flagged' test that the old code also passes proves nothing; the ask-phrase-in-quote and -in-code cases are the ones that show it
## Files touched
- plugin/tests/test_hooks.py
- plugin/lib/sampo/hooks.py
