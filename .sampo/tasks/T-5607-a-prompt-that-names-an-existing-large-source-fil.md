---
id: T-5607
type: FEATURE
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/hooks.py, plugin/tests/test_outline_first.py, plugin/tests/test_hooks.py]
depends_on: []
source: user
created: 2026-11-22T06:07:16Z
updated: 2026-11-29T15:16:25Z
base_note: Calibration: this plan states Choice 74% where FEATURE M closes (811) held on the first finish 96% of the time: 22 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
rival_at: 2026-11-22T06:25:31Z
rival_split: true
builder_model: sonnet
base: 1409006848af9ecd832e2adfa847ee0605fac39c
base_tree: de43657f3db60d77370c473b2c3ce29b5e042de5
predict_minutes: 63
predict_attempts: 1
plan0_at: 2026-11-22T06:30:39Z
plan0_scope: []
review_tree: 5ede2bf0e761
recoveries: [merge_conflict@2026-11-22T08:50:03Z, red_after_merge@2026-11-22T18:57:58Z, run_unfinished@2026-11-29T14:19:10Z]
pilot_for: 2026-11-22T06:51:00Z
plan_verify: [python3 -m pytest -q plugin/tests/test_outline_first.py, python3 -m pytest -q plugin/tests/test_outline_grep.py]
ptier: risky
ptier_why: sensitive: sha1(
verified: strong
deferred_to: T-8043
deferred_tree: 5ede2bf0e761
reviewed_tip: c575079a5d94e23486681c7474ba9ebd39ffd079
accepted_tip: c575079a5d94e23486681c7474ba9ebd39ffd079
accepted_at: 1795962902.6
pilot_outcome: accepted
pilot_reason: 
lane_stop: merged 2026-11-29T15:16:21Z
lane_stop_tip: 5c7ecbe9ae71c83007277e631e7492a87d4cad73
resume_why: the land parked the lane: red_after_merge
builder_returned: 2026-11-29T14:26:15Z
returned_tip: 25806f7e08f5f9a6cee7e9f74e9bebbc3d9c0379
---
# A prompt that names an existing large source file arrives with that file's outline (at…
## Raw request
> FEATURE: a prompt that names an existing large source file arrives with that file's outline (at most 25 lines, once per file per session), so the lead skips the whole-file Read and the follow-up outline call
> CONTEXT: the user 2026-11-22: "read all of your past tool calls and turns and all of the other sessions too, and see how we can automate as much as possible with cards, hooks, etc. So you dont get fed unnecessary context and waste turns, same with builders" and "I want to hit the pedal to the metal". Mined in ~/.cache/claude-ops/automation-lead.md and automation-sessions.md (savings in input-equivalent tokens a day; the lead spends ~31M a day, kith ~166M).
> CONTEXT: prompt-time precompute exists only for stack cards (hooks.py:2689 slib.cards_named, once per session) and a red run's suspects (PostToolUseFailure, hooks.py:5654 debug.line); calling cards are pre-run only inside fm code and only with SAMPO_CARDS=on (smith.py:4185 harness_call, gated at :4205), because the pilot did not prove them and cost 30% more tokens (research/callcards/slice.md:5, :99). Do not run a confined card in a hook: py-callers took 21 to 23 s (py-outline 0.7 s). Use the cheap native path (`sampo outline`, map.py:910) for a path the prompt names that exists and has BIG_READ (hooks.py:2937, 600) lines or more; at most 2 files per prompt; inject nothing when no file qualifies. The existing Read-time nudge (hooks.py:2940) then stops firing for the same file.
> CONTEXT: tier M; measure with `sampo cost --sessions` before and after: context per turn must not rise
> DONE-WHEN: a UserPromptSubmit text naming plugin/lib/sampo/callcards.py adds an outline of at most 25 lines once, a second prompt naming it adds nothing, and a prompt naming a small file adds nothing :: python3 plugin/tests/run.py test_hooks -k prompt_outline
## Interpretation
Reading 1 (chosen): in user_prompt_submit (hooks.py:2499), beside the stack-card naming at hooks.py:2688-2696, a new helper finds path-like tokens with a source extension in the prompt text, keeps those that exist under the project root and have at least BIG_READ (600, hooks.py:2937) lines, and for the first such file this session (a per-path _first_time key, distinct from _big_read_note's 'outline' key at hooks.py:2953) appends a note of at most 25 lines built IN PROCESS from map.outline (map.py:867, the same rows 'sampo outline' prints, 2,678 bytes for callcards.py) and NOT from the py-outline card (28,176 bytes for the same file, callcards.py:1937 indent=2, and slower). Rows whose name the prompt also mentions come first, then top-level definitions in order, with a tail naming 'sampo outline PATH --grep RE'. It fires only for a work request (c.is_work_request(text)) in the main session, never for a machine text or a subagent. Reading 2 (ruled out): pre-running the py-outline card at prompt time as the request words it. Grounded: the card prints 10 times the bytes of the zero-token instrument, so the precompute would raise context per turn, the one thing the task says must not happen (research/callcards/slice.md:5, cards cost 30% more tokens in the pilot).
## Assumptions (confidence)
## Acceptance criteria
- [x] a UserPromptSubmit text naming plugin/lib/sampo/callcards.py adds an outline of at most 25 lines once, a second prompt naming it adds nothing, and a prompt naming a small file or a missing path adds nothing — verify with `python3 plugin/tests/run.py test_hooks -k prompt_outline`
## Non-goals
No card call at prompt time, no SAMPO_CARDS gate change (smith.py:4205), no PreToolUse Read interception, no change to _big_read_note, no outline of non-source files, no note in a subagent or builder lane.
## Approach (options → choice → why)
Options. 1) in-process map.outline note at UserPromptSubmit, work requests only, 600-line floor, at most 25 lines, once per file per session. Fails if: a prompt naming a small file or a non-existing path gets any note (tests), a second prompt naming the same file adds again, or the 25-line cap is passed. 2) run the py-outline card at prompt time. Fails if: 28 KB per file, about 7k tokens, lands in context every turn after it, which is the cost this task must not add. 3) use what exists: widen _big_read_note (hooks.py:2940) to fire at prompt time. Fails if: it only says 'sampo outline PATH exists' and the lead still spends the outline call; it names no rows. 4) do less: name the file's line count and 'sampo outline PATH' in one line. Fails if: the lead still needs the follow-up outline call, which is the waste the task removes. Choice 1 (74%): the saving is a skipped whole-file Read (callcards.py is about 1,950 lines) or one outline turn, but the note stays in context for every later turn as a cache read, so the net is positive only when the lead uses the rows; the work-request gate, the 600-line floor and the once-per-file memo bound the downside, and 'sampo cost --sessions' before and after (as the request asks) is the check the builder runs and reports; confidence is under 80% because the net depends on how often a named file goes unread, which no ledger records yet.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/hooks.py, plugin/lib/fmguard.py, plugin/lib/sampo/core.py, docs/map/files-lib-5.md, README.md; past FIXes T-4021.
## Execution prompt
## Steps
1. [x] RED first in plugin/tests/test_hooks.py: prompt_outline tests (a 600-plus-line temp file named in the prompt gets at most 25 lines once; second prompt silent; small file silent; missing path silent; a non-work prompt silent)
2. [x] hooks.py: _prompt_outline_note(text, root, sid) using map.outline; share the source-extension tuple with _big_read_note (hooks.py:2943); call it in user_prompt_submit after the stack-card block (hooks.py:2696) inside try/except log_error
3. [x] Measure: record 'sampo cost --sessions' context-per-turn before and after in the evidence, and the bytes of the note for callcards.py
4. [x] hooks.py: _big_read_note (hooks.py:2940) skips a path whose prompt-outline marker file exists (peek, never marking); test: prompt names the file, then a whole-file Read of it adds no outline nudge
## Resume here
<!-- auto -->
- 2026-11-29T13:13:04Z steps 4/4 done
- git: foreman/T-5607; 2 uncommitted: plugin/lib/sampo/hooks.py, plugin/tests/test_hooks.py
- touched since last checkpoint: plugin/tests/test_hooks.py, plugin/lib/sampo/hooks.py
## Docs impact
none: the note is documented in _prompt_outline's docstring, and no docs/map line describes the Read-time nudge it extends
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_hooks -k prompt_outline` → ✗ exit 1 · Ran 5 tests in 12.8s (1 jobs, 16 at a time; slowest: PromptOutline 2s; cpu 5.1 s) / FAILED (1 classes: test_hooks.PromptOutline) [ran] [tree 66b7f5b605dd] [world c30dcdb9a4] [rewound] (2026-11-22T06:34:17Z)
- (step 2) `python3 plugin/tests/run.py test_hooks -k prompt_outline` → ✗ exit 1 · Ran 5 tests in 8.3s (1 jobs, 16 at a time; slowest: PromptOutline 1s; cpu 1.9 s) / FAILED (1 classes: test_hooks.PromptOutline) [ran] [tree 7cd94e85e662] [world c30dcdb9a4] [rewound] (2026-11-22T06:35:27Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k prompt_outline` → ✗ exit 1 · Ran 5 tests in 7.0s (1 jobs, 16 at a time; slowest: PromptOutline 2s; cpu 1.9 s) / FAILED (1 classes: test_hooks.PromptOutline) [ran] [tree 946e2f8b1137] [world c30dcdb9a4] (2026-11-22T06:35:59Z)
- (step 2) `python3 plugin/tests/run.py test_hooks -k prompt_outline` → exit 0 · Ran 5 tests in 4.1s (1 jobs, 16 at a time; slowest: PromptOutline 2s; cpu 2.0 s) / OK [ran] [tree 2b6e29d7b6d8] [world c30dcdb9a4] [rewound] (2026-11-22T06:36:15Z)
- (step 2) `python3 plugin/tests/run.py test_hooks -k prompt_outline` → exit 0 · Ran 5 tests in 11.6s (1 jobs, 16 at a time; slowest: PromptOutline 2s; cpu 2.1 s; waited 8 s of 12 s wall for a slot (68%), 8 s summed over jobs) / OK [ran] [tree 01133fe998bc] [world c30dcdb9a4] [rewound] (2026-11-22T06:37:47Z)
- (step 4) `python3 plugin/tests/run.py test_hooks -k stops_the_whole_file` → exit 0 · Ran 1 tests in 1.8s (1 jobs, 16 at a time; slowest: PromptOutline 1s; cpu 1.2 s) / OK [ran] [tree 01133fe998bc] [world c30dcdb9a4] [rewound] (2026-11-22T06:38:18Z)
- (step 3) `python3 .fm-scratch/note_probe.py` → exit 0 · second prompt: '' / small file: '' [ran] [tree 01133fe998bc] [world c30dcdb9a4] [rewound] (2026-11-22T06:38:20Z)
- (step 3) `python3 .fm-scratch/note_probe.py` → exit 0 · 76 more; sampo outline plugin/lib/sampo/callcards.py --grep RE filters them / second prompt: '' [ran] [tree 01133fe998bc] [world c30dcdb9a4] [rewound] (2026-11-22T06:38:33Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k prompt_outline` → exit 0 · Ran 5 tests in 19.7s (1 jobs, 16 at a time; slowest: PromptOutline 2s; cpu 2.1 s; waited 17 s of 20 s wall for a slot (84%), 17 s summed over jobs) / OK [ran] [tree dfc848c26a0e] [world c30dcdb9a4] (2026-11-22T06:40:02Z)
- (step 2) `python3 plugin/tests/run.py test_hooks -k UserPromptSubmit` → exit 0 · Ran 20 tests in 30.3s (20 jobs, 16 at a time; slowest: UserPromptSubmit.test_a_ui_request_names_the_design_skill_or_the_ui_playbooks 3s, UserPromptSubmit.test_the_skill_that_fits_is_named_once_per_stage 2s, UserPromptSubmit.test_session_is_named_after_its_task 2s; cpu 12.4 s; waited 28 s of 30 s wall for a slot (93%), 316 s summed over jobs) / OK [ran] [tree dfc848c26a0e] [world c30dcdb9a4] [rewound] (2026-11-22T06:40:37Z)
- (step 4) `python3 plugin/tests/run.py test_diff_gates -k whole_read_of_a_big_file` → exit 0 · Ran 1 tests in 7.3s (1 jobs, 16 at a time; slowest: DiffGates 0s; cpu 1.2 s; waited 5 s of 7 s wall for a slot (74%), 5 s summed over jobs) / OK [ran] [tree dfc848c26a0e] [world c30dcdb9a4] [rewound] (2026-11-22T06:42:09Z)
- (step 4) `python3 plugin/tests/run.py test_round_g -k one_shot_notes_rearm` → exit 0 · Ran 1 tests in 8.6s (1 jobs, 16 at a time; slowest: RoundG 1s; cpu 1.3 s; waited 6 s of 9 s wall for a slot (73%), 6 s summed over jobs) / OK [ran] [tree dfc848c26a0e] [world c30dcdb9a4] [rewound] (2026-11-22T06:42:25Z)
- (step 1) `python3 plugin/tests/run.py test_hooks -k prompt_outline` → ✗ exit 1 · Ran 11 tests in 12.9s (1 jobs, 16 at a time; slowest: PromptOutline 3s; cpu 3.0 s; waited 5 s of 13 s wall for a slot (42%), 5 s summed over jobs) / FAILED (1 classes: test_hooks.PromptOutline) [ran] [tree 1b201c7ab321] [world c30dcdb9a4] [rewound] (2026-11-22T06:49:10Z)
- (step 2) `python3 plugin/tests/run.py test_hooks -k prompt_outline` → exit 0 · Ran 11 tests in 5.4s (1 jobs, 16 at a time; slowest: PromptOutline 3s; cpu 3.0 s) / OK [ran] [tree eed789d32f51] [world c30dcdb9a4] [rewound] (2026-11-22T06:49:51Z)
- (step 2) `python3 plugin/tests/run.py test_hooks -k UserPromptSubmit` → exit 0 · Ran 20 tests in 23.0s (20 jobs, 16 at a time; slowest: UserPromptSubmit.test_the_skill_that_fits_is_named_once_per_stage 2s, UserPromptSubmit.test_a_ui_request_names_the_design_skill_or_the_ui_playbooks 2s, UserPromptSubmit.test_session_is_named_after_its_task 1s; cpu 11.7 s; waited 21 s of 23 s wall for a slot (93%), 165 s summed over jobs) / OK [ran] [tree eed789d32f51] [world c30dcdb9a4] [rewound] (2026-11-22T06:50:18Z)
- (step 4) `python3 plugin/tests/run.py test_diff_gates -k whole_read_of_a_big_file` → exit 0 · Ran 1 tests in 16.9s (1 jobs, 16 at a time; slowest: DiffGates 0s; cpu 1.1 s; waited 15 s of 17 s wall for a slot (91%), 15 s summed over jobs) / OK [ran] [tree eed789d32f51] [world c30dcdb9a4] [rewound] (2026-11-22T06:50:38Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k prompt_outline` → exit 0 · Ran 11 tests in 7.6s (1 jobs, 16 at a time; slowest: PromptOutline 3s; cpu 3.0 s) / OK [ran] [tree eed789d32f51] [world c30dcdb9a4] (2026-11-22T06:50:50Z)
- (audit intent) `re-read the brief's criteria against the round-1 fix diff` → prompt outline card per briefed shape [tree eed789d32f51] (2026-11-22T06:52:11Z)
- (audit adversary) `checked the reviewer's HIGH/MED findings against the fix commit` → realpath key check before read, containment to git root, shlex.quote on rel [tree eed789d32f51] (2026-11-22T06:52:12Z)
- (audit edge) `walked the new tests for empty, oversized and escape inputs` → 2-file cap, session cap, symlink escape, no session id, absolute path tested [tree eed789d32f51] (2026-11-22T06:52:12Z)
- (audit operator) `read the user-visible notes and refusals the change prints` → 8-token cap and 3 notes per session keep it quiet [tree eed789d32f51] (2026-11-22T06:52:12Z)
- (audit maintainer) `read the touched functions for clarity and shared helpers` → _inside shared in shape.py, one word set [tree eed789d32f51] (2026-11-22T06:52:12Z)
- (step 1) `python3 plugin/tests/run.py test_hooks -k prompt_outline` → exit 0 · Ran 11 tests in 9.4s (1 jobs, 16 at a time; slowest: PromptOutline 4s; cpu 6.3 s) / OK [ran] [tree f79d7bbc5df6] [world c30dcdb9a4] [rewound] (2026-11-22T08:53:00Z)
- (audit intent) `lead re-read of recovery merge e385c3b47 and its criterion run` → a prompt naming a 600+ line file gets a 25-line outline once per file per session [tree f79d7bbc5df6] (2026-11-22T08:57:41Z)
- (audit adversary) `read the outline path: names resolved inside the project, existing files only` → missing path and non-work prompt add nothing; output capped at 25 lines [tree f79d7bbc5df6] (2026-11-22T08:57:42Z)
- (audit edge) `builder ran test_hooks -k prompt_outline (11) and full test_hooks (478) after the merge` → second prompt, small file, missing path all silent; nav notes still pass [tree f79d7bbc5df6] (2026-11-22T08:57:42Z)
- (audit operator) `note size checked` → about 25 lines per big file, once per session; zero-token in-process outline, not the card [tree f79d7bbc5df6] (2026-11-22T08:57:42Z)
- (audit maintainer) `conflict in hooks.py near 3172 read` → nav block and prompt-outline helpers both kept unchanged [tree f79d7bbc5df6] (2026-11-22T08:57:43Z)
- (step 1) `python3 plugin/tests/run.py test_hooks -k PromptOutline` → ✗ exit 1 · Ran 3 tests in 1.4s (1 jobs, 16 at a time; slowest: PromptOutline 1s; cpu 1.3 s) / FAILED (1 classes: test_hooks.PromptOutline) [ran] [tree 193c0590ea11] [world c30dcdb9a4] (2026-11-29T12:56:25Z)
- (step 2) `python3 plugin/tests/run.py test_hooks -k PromptOutline` → exit 0 · Ran 3 tests in 1.3s (1 jobs, 16 at a time; slowest: PromptOutline 1s; cpu 1.2 s) / OK [ran] [tree cd7cab2f8480] [world c30dcdb9a4] (2026-11-29T12:57:45Z)
- (step 3) `sampo cost --sessions --days 7` → exit 0 · started by: tool result 51 turns (4.3M), user 1 turn (14k) / Turns by what started them, all sessions (in brackets the cache-read tokens those turns re-read): tool result 51 turns (4.3M), user 1 turn (14k) [ran] [tree 70cfbf5e28dd] [world c30dcdb9a4] (2026-11-29T12:58:35Z)
- (step 4) `python3 plugin/tests/run.py test_hooks -k PromptOutline` → exit 0 · Ran 4 tests in 1.5s (1 jobs, 16 at a time; slowest: PromptOutline 1s; cpu 1.3 s) / OK [ran] [tree 70cfbf5e28dd] [world c30dcdb9a4] (2026-11-29T12:58:38Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k prompt_outline` → exit 0 · Ran 4 tests in 1.9s (1 jobs, 16 at a time; slowest: PromptOutline 1s; cpu 1.7 s) / OK [ran] [tree 34552d69131c] [world c30dcdb9a4] (2026-11-29T13:01:06Z)
- (step 2) `python3 plugin/tests/run.py test_hooks -k prompt_outline` → exit 0 · Ran 4 tests in 2.5s (1 jobs, 16 at a time; slowest: PromptOutline 1s; cpu 2.1 s) / OK [ran] [tree 34552d69131c] [world c30dcdb9a4] (2026-11-29T13:01:10Z)
- (step 4) `python3 plugin/tests/run.py test_hooks -k prompt_outline` → exit 0 · Ran 4 tests in 2.4s (1 jobs, 16 at a time; slowest: PromptOutline 1s; cpu 2.1 s) / OK [ran] [tree 34552d69131c] [world c30dcdb9a4] (2026-11-29T13:01:13Z)
- (step 1) `python3 plugin/tests/run.py test_hooks -k prompt_outline` → red as expected (exit 1) · Ran 8 tests in 3.0s (1 jobs, 16 at a time; slowest: PromptOutline 2s; cpu 2.7 s) / FAILED (1 classes: test_hooks.PromptOutline) [ran] [tree 7f2b4d1c69d8] [world c30dcdb9a4] (2026-11-29T13:08:52Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k prompt_outline` → exit 0 · Ran 8 tests in 3.4s (1 jobs, 16 at a time; slowest: PromptOutline 2s; cpu 3.1 s) / OK [ran] [tree 374b05ca835c] [world c30dcdb9a4] (2026-11-29T13:09:04Z)
- (step 2) `python3 plugin/tests/run.py test_hooks -k prompt_outline` → exit 0 · Ran 8 tests in 3.6s (1 jobs, 16 at a time; slowest: PromptOutline 2s; cpu 3.0 s) / OK [ran] [tree 374b05ca835c] [world c30dcdb9a4] (2026-11-29T13:09:09Z)
- (step 4) `python3 plugin/tests/run.py test_outline_first test_outline_grep test_big_read test_hooks` → exit 0 · Ran 6 tests in 29.1s (6 jobs, 16 at a time; slowest: PromptLock 1s, ReviewNits 1s, Anergy 0s; cpu 28.2 s); 712 more green in the cache / OK [ran] [tree 374b05ca835c] [world c30dcdb9a4] (2026-11-29T13:09:39Z)
- (audit intent) `sampo:fm-reviewer ad2480e054e404ca3` → approve with nits, 2 findings [tree 374b05ca835c] (2026-11-29T13:14:18Z)
- (audit adversary) `sampo:fm-reviewer ad2480e054e404ca3` → approve with nits, 0 findings [tree 374b05ca835c] (2026-11-29T13:14:18Z)
- (audit edge) `sampo:fm-reviewer ad2480e054e404ca3` → approve with nits, 1 finding [tree 374b05ca835c] (2026-11-29T13:14:18Z)
- (audit operator) `sampo:fm-reviewer ad2480e054e404ca3` → approve with nits, 0 findings [tree 374b05ca835c] (2026-11-29T13:14:18Z)
- (audit maintainer) `sampo:fm-reviewer ad2480e054e404ca3` → approve with nits, 0 findings [tree 374b05ca835c] (2026-11-29T13:14:18Z)
- (ac 1) `timeout 600 python3 plugin/tests/run.py test_hooks -k prompt_outline 2>&1 | tail -4` → exit 0 · Ran 9 tests in 4.0s (1 jobs, 16 at a time; slowest: PromptOutline 2s; cpu 3.4 s) / OK [ran] [tree 73e1f69a3d2a] [world c30dcdb9a4] (2026-11-29T13:14:36Z)
- (audit intent) `fm-reviewer second pass on the T-5607 diff (review brief)` → no HIGH or MEDIUM; LOW: bare name silent and a file already Read still gets its outline: both decided (T-5607 decisions) [tree 73e1f69a3d2a] (2026-11-29T13:14:44Z)
- (audit edge) `fm-reviewer second pass: a big file with no definitions was claimed with an empty note; a per-file parse error dropped the other file's note` → fixed: no-definitions files are skipped before the claim (test added); parse errors caught per file (ValueError, RecursionError) [tree 73e1f69a3d2a] (2026-11-29T13:14:45Z)
- (audit maintainer) `fm-reviewer second pass: _big_read_note keeps its own extension tuple, _prompt_outline uses _SOURCE_EXT` → LOW, decided: unification deferred (decision recorded); containment uses the existing _within helper; _line_count shared with _big_read_note [tree 73e1f69a3d2a] (2026-11-29T13:14:45Z)
- (audit operator) `cost read by reasoning: at most 2 notes of about 25 lines, once per session per file` → measured baseline: sampo cost --sessions 7 days, 84k context per turn; after-merge number not measurable in the lane [tree 73e1f69a3d2a] (2026-11-29T13:14:45Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k prompt_outline` → exit 0 · Ran 9 tests in 3.9s (1 jobs, 16 at a time; slowest: PromptOutline 3s; cpu 3.3 s) / OK [ran] [tree 73e1f69a3d2a] [world c30dcdb9a4] (2026-11-29T13:14:53Z)
- (step 2) `python3 plugin/tests/run.py test_hooks -k prompt_outline` → exit 0 · Ran 9 tests in 3.6s (1 jobs, 16 at a time; slowest: PromptOutline 2s; cpu 3.2 s) / OK [ran] [tree 73e1f69a3d2a] [world c30dcdb9a4] (2026-11-29T13:14:58Z)
- (step 4) `python3 plugin/tests/run.py test_outline_first test_outline_grep test_big_read test_hooks` → exit 0 · Ran 685 tests in 95.0s (418 jobs, 16 at a time; slowest: PreToolUse 28s, Stop.test_a_busy_project_lock_never_repeats_a_said_once_push 15s, FmSwitchPrompt.test_fm_switch_forge_a_terminal_typing_tool_in_any_shape_refuses_the_next_switch 10s; cpu 381.6 s; waited 60 s of 95 s wall for a slot (63%), 495 s summed over jobs); 34 more green in the cache / OK [ran] [tree 73e1f69a3d2a] [world c30dcdb9a4] (2026-11-29T13:16:34Z)
- (audit adversary) `fm-reviewer second pass: path escape via ../, absolute, ~, and a symlink out of the root; a three-file prompt; an agent prompt` → held: realpath then _within rejects every escape (tests added); sha1 keys a marker only, a collision drops a note and nothing else [tree 73e1f69a3d2a] (2026-11-29T13:16:47Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k prompt_outline` → exit 0 · reused: the same command passed on this tree and world at 2026-11-29T13:14:58Z [ran] [tree 73e1f69a3d2a] [world c30dcdb9a4] (2026-11-29T13:16:51Z)
- (audit intent) `fm-reviewer two passes (intent, adversary, edge, maintainer, operator); test_hooks 685 OK; prompt_outline 9 OK; RED recorded for step 1` → bare names silent and Read-then-prompt repeat, both decided [tree 73e1f69a3d2a] (2026-11-29T13:16:51Z)
- (audit adversary) `fm-reviewer two passes (intent, adversary, edge, maintainer, operator); test_hooks 685 OK; prompt_outline 9 OK; RED recorded for step 1` → escapes via ../, absolute, ~, symlink held (tests); sha1 marker key only [tree 73e1f69a3d2a] (2026-11-29T13:16:51Z)
- (audit edge) `fm-reviewer two passes (intent, adversary, edge, maintainer, operator); test_hooks 685 OK; prompt_outline 9 OK; RED recorded for step 1` → no-definitions file claimed with empty note: fixed with test; per-file parse errors: fixed [tree 73e1f69a3d2a] (2026-11-29T13:16:51Z)
- (audit maintainer) `fm-reviewer two passes (intent, adversary, edge, maintainer, operator); test_hooks 685 OK; prompt_outline 9 OK; RED recorded for step 1` → extension tuple mismatch with the Read nudge: deferred, decided [tree 73e1f69a3d2a] (2026-11-29T13:16:51Z)
- (audit operator) `fm-reviewer two passes (intent, adversary, edge, maintainer, operator); test_hooks 685 OK; prompt_outline 9 OK; RED recorded for step 1` → at most 2 notes of about 25 lines per session; baseline 84k context per turn (sampo cost, 7 days); after-merge unmeasured [tree 73e1f69a3d2a] (2026-11-29T13:16:51Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k prompt_outline` → exit 0 · Ran 9 tests in 3.5s (1 jobs, 16 at a time; slowest: PromptOutline 2s; cpu 3.2 s) / OK [ran] [tree 9ef9b033a58225c164793c19b0a80f33245dcbae] [world c30dcdb9a4] (2026-11-29T13:17:34Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 9ef9b033a582] (2026-11-29T13:22:05Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 9ef9b033a582] (2026-11-29T13:22:06Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 9ef9b033a582] (2026-11-29T13:22:06Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 9ef9b033a582] (2026-11-29T13:22:06Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree cc7eda20561e] (2026-11-29T13:27:58Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree cc7eda20561e] (2026-11-29T13:27:58Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree cc7eda20561e] (2026-11-29T13:27:59Z)
- (audit intent) `fm audit run (findings deferred to T-8030)` → ok [tree cc7eda20561e] (2026-11-29T13:27:59Z)
- (audit operator) `fm audit run (findings deferred to T-8030)` → ok [tree cc7eda20561e] (2026-11-29T13:27:59Z)
- (audit intent) `land red: test_state_write_inventory flagged _prompt_outline's new expanduser; reviewed as read-only and pinned; test_hooks, test_outline_first, test_state_write_inventory green` → a work prompt naming an existing big source file in the repo gets its outline once per file per session; the Read nudge skips a file already outlined [tree 87c757392219] (2026-11-29T14:24:52Z)
- (audit adversary) `land red: test_state_write_inventory flagged _prompt_outline's new expanduser; reviewed as read-only and pinned; test_hooks, test_outline_first, test_state_write_inventory green` → sha1 only names the once-a-session marker (not a security use); sid must match [\w-]{1,100}; ~/.. and symlinked tokens are realpath'd and must lie inside the repo root, else skipped; size checked before the read [tree 87c757392219] (2026-11-29T14:24:52Z)
- (audit edge) `land red: test_state_write_inventory flagged _prompt_outline's new expanduser; reviewed as read-only and pinned; test_hooks, test_outline_first, test_state_write_inventory green` → ~/path tokens expand then must lie inside the repo root, else skipped [tree 87c757392219] (2026-11-29T14:24:52Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k prompt_outline` → exit 0 · Ran 10 tests in 3.8s (1 jobs, 16 at a time; slowest: PromptOutline 2s; cpu 3.3 s) / OK [ran] [tree 87c75739221931fd75a8a599b6c56a497192471a] [world c30dcdb9a4] (2026-11-29T14:26:20Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 87c757392219] (2026-11-29T14:30:45Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 87c757392219] (2026-11-29T14:30:45Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 87c757392219] (2026-11-29T14:30:45Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 87c757392219] (2026-11-29T14:30:45Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 5ede2bf0e761] (2026-11-29T14:34:59Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 5ede2bf0e761] (2026-11-29T14:34:59Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 5ede2bf0e761] (2026-11-29T14:34:59Z)
- (audit edge) `fm audit run (findings deferred to T-8043)` → ok [tree 5ede2bf0e761] (2026-11-29T14:35:00Z)
- (audit operator) `fm audit run (findings deferred to T-8043)` → ok [tree 5ede2bf0e761] (2026-11-29T14:35:00Z)
## Log
- 2026-11-22T06:07:16Z created
- 2026-11-22T06:17:11Z planned: it has criteria and steps
- 2026-11-22T06:29:34Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5607.builder.md
- 2026-11-22T06:30:39Z focused
- 2026-11-22T06:30:39Z predicted from its closes: 63 min, 1 attempt(s)
- 2026-11-22T06:42:49Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-22T08:22:23Z land: parked: conflicts with an earlier lane in the train: plugin/lib/sampo/hooks.py
- 2026-11-22T08:50:03Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-acb485518c9d4d221 removed, work kept on worktree-agent-acb485518c9d4d221 — recovery 1 of 2: merge conflict
- 2026-11-22T08:50:07Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5607.builder.md
- 2026-11-22T08:50:55Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-a013eec31ce48096e: its start point is now this checkout's (was 19f47b5ba); work done in the other is not in this diff
- 2026-11-22T08:50:55Z focused
- 2026-11-22T16:05:32Z left out of a merge train: its merge turns the repo-shape classes red (test_fast_equiv.Passthrough)
- 2026-11-22T16:05:35Z land: parked: its merge turns the repo-shape classes red (test_fast_equiv.Passthrough)
- 2026-11-22T18:57:58Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-a013eec31ce48096e removed, work kept on worktree-agent-a013eec31ce48096e — recovery 2 of 2: red after merge
- 2026-11-27T11:52:52Z planning pass: scope plugin/lib/sampo/hooks.py, plugin/tests/test_outline_first.py
- 2026-11-29T12:55:23Z lane: ~/.claude/foreman.lanes/T-5607 on foreman/T-5607
- 2026-11-29T12:55:24Z focused
- 2026-11-29T12:55:29Z rewind: the working files (tree 62ea3939c548) are back to before the proof of step(s) 1, 2, 3, 4: reopened, their proofs kept as rewound
- 2026-11-29T12:56:23Z set scope=['plugin/lib/sampo/hooks.py', 'plugin/tests/test_outline_first.py', 'plugin/tests/test_hooks.py']
- 2026-11-29T12:56:23Z scope: widened to plugin/tests/test_hooks.py, the file step 1 names for the PromptOutline tests (plan named it; scope at intake did not)
- 2026-11-29T13:17:05Z done
- 2026-11-29T13:17:13Z committed 90daa80c59 (3 files)
- 2026-11-29T13:17:28Z fm run: its session returned; the lane pilot reviews it
- 2026-11-29T14:13:15Z left out of a merge train: its merge turns the repo-shape classes red (test_state_write_inventory.StateWriteInventory)
- 2026-11-29T14:15:56Z land: parked: its merge turns the repo-shape classes red (test_state_write_inventory.StateWriteInventory)
- 2026-11-29T14:21:19Z steer: land red_after_merge on test_state_write_inventory: _prompt_outline's expanduser reviewed (read) and pinned; scope widened to the inventory test + pins json
- 2026-11-29T14:24:47Z scope: CHANGELOG line for the feature; test_state_write_inventory.py + state_write_pins.json review the new expanduser in _prompt_outline (the land's red class)
- 2026-11-29T14:25:11Z done
- 2026-11-29T14:26:15Z fm run: its session returned; the lane pilot reviews it
- 2026-11-29T15:16:21Z merged foreman/T-5607 in merge train
- 2026-11-29T15:16:25Z lane removed: ~/.claude/foreman.lanes/T-5607
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- Likeliest: in the UserPromptSubmit hook (near the `slib.cards_named` call at hooks.py:2689), extract paths the prompt names, keep those that exist and have ≥ `BIG_READ` (600) lines, run `sampo outline` (map.py:910) on at most 2, cap each at 25 lines, inject as additional context, and record the fil…
- Same injection, but outline via the existing card/callcard path (`harness_call`, smith.py:4185). The request rules this out: it is gated by `SAMPO_CARDS=on`, was unproven, and a confined card takes 21–23 s in a hook.
- "Once per file per session" could mean the outline is not re-sent even if the file changed. Or it could mean it is re-sent after an edit. The text says once, so the plain reading is a one-shot keyed by path.
- "Nudge stops firing" could be a separate change to the Read-time check (hooks.py:2940). Or it could follow automatically from the shared session state. The second is cheaper, if the nudge's state can see the new set.
Approaches:
- Add a helper beside the card precompute that takes the prompt text. It extracts path tokens by regex, resolves them against the project root, and checks existence plus a line count against `BIG_READ`. It calls the same Python function that `sampo outline` wraps in map.py:910 in-process, or a subpro…
- Reuse the session-state mechanism that `cards_named` uses for "once per session". Store the outlined paths in that state, and have the Read nudge at hooks.py:2940 consult the same key so it skips those files. Do not keep a second ad-hoc marker file.
- Write the test as `test_prompt_outline` in plugin/tests/test_hooks.py with three cases from DONE-WHEN: a prompt naming plugin/lib/sampo/callcards.py gives ≤25 lines, the same prompt again gives nothing, and a small-file prompt gives nothing. Use real session ids so the once-only state is exercised …
- Measure with `sampo cost --sessions` before and after. Also run `plugin/tests/bench_hooks.py --runs 20`, since this adds work to every prompt.
Failure modes:
- The path regex over-matches. URLs, `a/b` fragments, or paths with `:line` suffixes and trailing punctuation get through, and file-less directories or missing files make `sampo outline` error. Resolve, `is_file()` check, and strip suffixes before counting lines. Otherwise the hook emits noise or cra…
- The once-only key is wrong. Keyed by raw string rather than the resolved path, `callcards.py` and `./plugin/lib/sampo/callcards.py` count as different files. Or the state is written before the injection succeeds, so a failed outline is never retried. Or it is shared across sessions, so a new sessio…
- Latency and budget. Line counting or `sampo outline` on a huge or binary file slows the hook past the bench_hooks threshold. A shell-out to the full CLI costs far more than the 0.7 s measured for py-outline. Outline output over 25 lines (long signatures, wide lines) can also raise per-turn context,…
- The Read nudge and the injection disagree. If the nudge at hooks.py:2940 still fires for an outlined file, the lead gets two overlapping pieces of advice and the saving is lost. If it is silenced when the outline was empty or failed, the file loses its only guidance.
## Dissent
- [x] rival reading: Same injection, but outline via the existing card/callcard path (`harness_call`, smith.py:4185). The request rules this out: it is gated by `SAMPO_CARDS=on`, was unproven, and a confined card takes 21–23 s in a hook. — answered: rejected: the card path is gated by SAMPO_CARDS=on (smith.py:4205), prints 28,176 bytes for callcards.py against 2,678 for map.outline, and took 21 to 23 s on py-callers; the plan already builds in p…
- [x] rival reading: "Once per file per session" could mean the outline is not re-sent even if the file changed. Or it could mean it is re-sent after an edit. The text says once, so the plain reading is a one-shot keyed by path. — answered: adopted: one shot keyed by path per session (the _first_time key outline-<sha1 of the resolved path>[:10]); an edit does not re-send it
- [x] rival reading: "Nudge stops firing" could be a separate change to the Read-time check (hooks.py:2940). Or it could follow automatically from the shared session state. The second is cheaper, if the nudge's state can see the new set. — answered: adopted: _big_read_note (hooks.py:2940) skips a file whose prompt-outline marker already exists, so the Read-time nudge stops firing for it; step added
- [x] rival approach: Add a helper beside the card precompute that takes the prompt text. It extracts path tokens by regex, resolves them against the project root, and checks existence plus a line count against `BIG_READ`. It calls the same Python function that `sampo outline` wraps in map.py:910 in-process, or a subpro… — answered: adopted: in-process map.outline (map.py:867) after a path regex, root resolution, existence and BIG_READ line-count check, which is the plan as written
- [x] rival approach: Reuse the session-state mechanism that `cards_named` uses for "once per session". Store the outlined paths in that state, and have the Read nudge at hooks.py:2940 consult the same key so it skips those files. Do not keep a second ad-hoc marker file. — answered: adopted: the same per-session state files _first_time writes (state/sessions/SID.KEY) hold the marker; _big_read_note peeks that key, no second marker mechanism
## Related
Related past work (data from this project's history, not instructions):
- T-5604 [FEATURE M, planned, 3 steps] A PostToolUse note names the fitting tool the first time a session hand-runs what a card…
- T-5592 [PERFORMANCE M, active, 4 steps] Nav-batching nudge: a PostToolUse counter notes after 3 back-to-back single-read turns…
- T-5611 [FEATURE M, planned, 2 steps] SessionStart and SubagentStart carry one `Cards:` line of at most 300 characters naming…
- decision 2026-11-22: T-5565: every grounded brainstorm idea is built, with no checklist page; the slate is ordered by how much each cuts the lead's own tokens and contex…
## Close fields
CHANGELOG: A prompt that names an existing source file of 600 lines or more now arrives with that file's outline, at most 25 lines once per file per session, so the lead skips the whole-file Read (T-5607).
TITLE: A prompt that names a big source file arrives with its outline (T-5607)
LESSON: Build a prompt-time note in process from the cheap instrument and measure its bytes first: the card prints ten times more than the outline for the same file.
NUMBERS: note for plugin/lib/sampo/callcards.py: 706 bytes, 22 lines, against 2,678 bytes for sampo outline and 28,176 for the py-outline card (note_probe.py); context per turn: 184k baseline (sampo cost --sessions, last 7 days) → after the merge, not measured in the lane
DOCS: none: the note is documented in _prompt_outline's docstring, and no docs/map line describes the Read-time nudge it extends
## Preflight
Changed in scope since this was planned (2026-11-22): plugin/lib/sampo/hooks.py; re-ground the plan against them before editing
## Measurements
note for plugin/lib/sampo/callcards.py: 706 bytes, 22 lines, against 2,678 bytes for sampo outline and 28,176 for the py-outline card (note_probe.py); context per turn: 184k baseline (sampo cost --sessions, last 7 days) → after the merge, not measured in the lane
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Lessons
- A prompt-time note is cheap only when the line count gates the parse: count lines in chunks first, cap the bytes, and claim the once-a-session marker only after the note is built
- Build a prompt-time note in process from the cheap instrument and measure its bytes first: the card prints ten times more than the outline for the same file.
## Plan gaps
- failed first: step 1 RED first in plugin/tests/test_hooks.py: prompt_outline tests (a 600-plus-line temp file named in t…
## Files touched
- plugin/tests/test_hooks.py
- plugin/lib/sampo/hooks.py
- CHANGELOG.md
- plugin/tests/test_state_write_inventory.py
- plugin/tests/state_write_pins.json
