---
id: T-10498
type: FEATURE
tier: M
status: active
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-03T19:02:31Z
updated: 2026-12-04T01:01:33Z
asked: derived
builder: 2026-12-04T00:44:46Z
builder_model: haiku
builder_proc: archbox-hardened|pid:[4026531836]|4374|1448734
lane: ~/.claude/foreman/.claude/worktrees/wf_6d4234eb-e87-115
lane_branch: worktree-wf_6d4234eb-e87-115
base: 52d370569bfbd8255ba6fb6153b03fd5a2ef6b4e
base_tree: 241c7cf1b43de099d5a28e5842588c15fa7dbaed
predict_minutes: 43
predict_attempts: 1
plan0_at: 2026-12-04T00:58:11Z
plan0_scope: []
base_note: Calibration: this plan states Choice 75% where FEATURE M closes (968) held on the first finish 96% of the time: 21 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
lane_started: 2026-12-04T00:58:36Z
---
# Session promise ledger: a reply's closing Next line is recorded and the next turn that does not start it is told 'you said X next' (T-4131 part 1)
## Raw request
> Session promise ledger: a reply's closing Next line is recorded and the next turn that does not start it is told 'you said X next' (T-4131 part 1)
## Interpretation
Reading 1 (chosen): the Stop hook records the closing 'Next: X' line of each reply in a small per-session file, and the next UserPromptSubmit adds one line 'you said X next' when no tool or task event followed that reply, once per reply. Reading 2 (ruled out): turning every promise into an inbox task: capture_promises already does that for 'I will also' items (T-0899) and filing each Next line would flood the task list.
## Assumptions (confidence)
## Acceptance criteria
- [ ] A reply ending in a 'Next: X' line is recorded per session by the Stop hook; the next prompt hook output names it ('you said X next') while no tool or task event has followed, is silent once one has, and says it once per reply; no model call or subprocess on the hook path — verify with `python3 plugin/tests/run.py test_session_promises`
## Non-goals
## Approach (options → choice → why)
Option 1: a per-session JSON file under the project's sessions folder written by the Stop hook and read by the prompt hook; likely outcome: one small file read per turn, no model, testable with a fixture hook payload. Option 2: use-what-exists: reuse capture_promises and the held-list fold; likely outcome: Next lines become tasks, noise in the queue, and no per-turn reminder. Option 3: do-less: only print the Next line in the status band; fails if the next turn still does not start it, since nothing tells the agent what it promised. Option 4: re-read the transcript JSONL at each prompt; fails if the transcript format changes or the parse cost lands on every hook. Choice 1 (75%): a per-session file keeps the hook path cheap and works in sampo code and headless runs.
## Risks and rollback
## Execution prompt
## Steps
1. [x] Test first (red today): record, nag, silence after an event, once per reply, size bound
2. [ ] Record the closing Next line in the Stop hook beside capture_promises into a per-session state file  <- CURRENT
3. [ ] Add the one-line reminder in user_prompt_submit; clear when started or replaced; run the suite and sampo check
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_session_promises` → ✗ exit 1 · run.py: no test matches test_session_promises [ran] [world c30dcdb9a4] (2026-12-03T19:03:19Z)
- (ac 1) `python3 plugin/tests/run.py test_session_promises` → ✗ exit 1 · run.py: no test matches test_session_promises [ran] [world c30dcdb9a4] (2026-12-04T00:44:26Z)
- (ac 1) `nice -n 15 python3 plugin/tests/run.py test_session_promises 2>&1 | tail -30` → ✗ exit 1 · Ran 11 tests in 17.7s (1 jobs, 16 at a time; slowest: PromiseLedger 5s; cpu 9.0 s) / FAILED (1 classes: test_session_promises.PromiseLedger) [ran] [tree 0db36d9ee8c1] [world c30dcdb9a4] (2026-12-04T01:00:35Z)
- (ac 1) `nice -n 15 python3 plugin/tests/run.py test_session_promises 2>&1 | tail -30` → exit 0 · Ran 11 tests in 30.0s (1 jobs, 16 at a time; slowest: PromiseLedger 8s; cpu 16.5 s) / OK [ran] [tree b52f16bf1c48] [world c30dcdb9a4] (2026-12-04T01:01:33Z)
- (step 1) `nice -n 15 python3 plugin/tests/run.py test_session_promises 2>&1 | tail -30` → exit 0 · Ran 11 tests in 30.0s (1 jobs, 16 at a time; slowest: PromiseLedger 8s; cpu 16.5 s) / OK [ran] [tree b52f16bf1c48] [world c30dcdb9a4] (2026-12-04T01:01:33Z)
## Log
- 2026-12-03T19:02:31Z created
- 2026-12-04T00:44:46Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-10498.builder.md
- 2026-12-04T00:58:11Z focused
- 2026-12-04T00:58:11Z predicted from its closes: 43 min, 1 attempt(s)
- 2026-12-04T00:58:29Z focused
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4131 [FEATURE L, blocked, 5 steps] FEATURE!: a session's length doesn't degrade the work: (1) promises tracked: each…
- T-8697 [FIX L, blocked, 3 steps] Returned-and-stuck lanes: record why builders stop, measure the backlog honestly — lesson: A read cap that ends the start search must no…
- T-6716 [FIX M, done, 3 steps] Batch: 'fixed' is reported without checking th…; The friction digest reports a swallowed…; Friction's 'notes repeated 3… — lesson: A lane s…
- decision 2026-11-25: [check: python3 plugin/tests/run.py test_blocked_soon] T-5227: the review records each kept task's open waits; due() turns true at once on a new blo…
- the similar finished task took 3 steps
