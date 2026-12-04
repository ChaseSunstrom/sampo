---
id: T-4825
type: RESEARCH
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-16T18:49:11Z
updated: 2026-12-03T17:53:56Z
base_note: Calibration: this plan states Choice 75% where RESEARCH M closes (36) held on the first finish 95% of the time: 20 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
rival_at: 2026-11-16T18:53:05Z
rival_split: true
builder_model: haiku
base: 973bbdc0d416764d2bddac7a70d9e9a41c9bebf4
base_tree: 105c39efcf5822331853053a7ac0a8680c63a52c
predict_minutes: 5
predict_attempts: 1
plan0_at: 2026-11-16T18:54:03Z
plan0_scope: []
builder_returned: 2026-11-16T19:18:37Z
lane_stop: merged 2026-11-16T19:56:50Z
verified: ok
unproven: [docs, research-uncited, typed]
lane_verified: f820dee0085e9e66b1df2e91218b16b0dc38fcff
---
# RESEARCH: can Sampo use rtk (github.com/rtk-ai/rtk) or ideas from it to cut tokens…
## Raw request
> RESEARCH: can Sampo use rtk (github.com/rtk-ai/rtk) or ideas from it to cut tokens without lowering output quality? (user, 2026-11-16)
## Interpretation
Reading 1: measure where this project's re-read tokens come from, set rtk's covered commands against that, and build only the parts of rtk's approach that pay without hiding what the agent needs (taken: the user said not decreasing output quality). Reading 2: install rtk as is, in front of Sampo's guard (ruled out: its rewrite changes the command the guard reads as typed, and its engine is BUSL). Reading 3: port rtk's filters for every command it covers (ruled out until the measure shows those commands carry a share worth the build).
## Assumptions (confidence)
## Acceptance criteria
- [x] sampo cost --outputs prints re-read shares by tool and Bash command word for main and subagents, aggregates only — verify with `python3 plugin/tests/run.py test_cost`
- [x] sampo quiet keeps a cut run's full output in a file and names it — verify with `python3 plugin/tests/run.py test_quiet`
## Non-goals
## Approach (options → choice → why)
1) Install rtk's binary and hook: likely saves 2-3% of re-reads (its commands are about 4% of them here); fails if its rewrite sits in front of the guard, which reads commands as typed, or a cut grep hides the line the agent needed. 2) Port its per-command filters into sampo quiet and a hook: same 2-3% ceiling at a larger build; fails the same way on grep. 3) Use what exists and borrow two ideas: fold the measure into sampo cost (rtk gain/discover) and give sampo quiet a kept full output (rtk tee/recall); likely no quality loss and it points later cuts at the largest share (the main thread's 184K-per-call context); fails if nobody reads the measure. 4) Do less: only report the verdict; fails because the next token decision is again guessed. Choice 3 (75%): the measure shows rtk's targets are a small slice, and the two borrowed pieces cost little and keep every byte recoverable.
## Risks and rollback
## Execution prompt
## Steps
1. [x] Measure which tool outputs fill the context, weighted by later re-reads, over 7 days of this project's transcripts, and set rtk's covered commands (git, grep, ls, tests) against that share
2. [x] Fold the measure into sampo cost --outputs (aggregates only: tool, Bash command word, main vs subagent; never transcript text), with a test on a synthetic transcript
3. [x] sampo quiet keeps a cut run's full output in a file and prints its path with the tail (rtk's tee/recall), with a test
4. [x] Record the verdict on rtk and the larger levers the measure found (main-thread context: T-3856; subagent whole-file reads)
## Resume here
<!-- auto -->
- 2026-11-16T19:13:18Z step 4/4: Record the verdict on rtk and the larger levers the measure found (main-thread context: T-3856; subagent whole-file reads)
- git: worktree-agent-a13cf8c74d5151118; 1 uncommitted: plugin/tests/test_cost.py
- touched since last checkpoint: plugin/lib/sampo/cost.py, plugin/tests/test_quiet.py, plugin/lib/sampo/cli.py, docs/map/ops-2.md, plugin/tests/test_cost.py
## Docs impact
docs/map/ops-2.md (sampo cost --outputs and the kept quiet output), sampo quiet's help text
## Verification evidence
- (step 2) `python3 plugin/tests/run.py test_cost -k OutputsReread` → exit 0 · Ran 2 tests in 0.8s (1 jobs, 8 at a time; slowest: OutputsReread 0s; cpu 0.6 s) / OK [ran] [tree 28b60fcc4f2e] [world c30dcdb9a4] (2026-11-16T18:56:16Z)
- (ac 2) `python3 plugin/tests/run.py test_quiet` → exit 0 · Ran 26 tests in 11.3s (6 jobs, 8 at a time; slowest: Quiet 6s, ActHook 1s, Quiet 1s; cpu 7.3 s); 4 more green in the cache / OK [ran] [tree b84b8b661fdd] [world c30dcdb9a4] (2026-11-16T18:57:13Z)
- (step 3) `python3 plugin/tests/run.py test_quiet` → exit 0 · Ran 26 tests in 11.3s (6 jobs, 8 at a time; slowest: Quiet 6s, ActHook 1s, Quiet 1s; cpu 7.3 s); 4 more green in the cache / OK [ran] [tree b84b8b661fdd] [world c30dcdb9a4] (2026-11-16T18:57:13Z)
- (step 3) `python3 plugin/tests/run.py test_quiet -k QuietKeepsTheFullRun` → exit 0 · Ran 3 tests in 0.8s (1 jobs, 8 at a time; slowest: QuietKeepsTheFullRun 0s; cpu 0.7 s) / OK [ran] [tree b84b8b661fdd] [world c30dcdb9a4] (2026-11-16T18:57:19Z)
- (step 2) `python3 plugin/tests/run.py test_cost -k OutputsReread` → exit 0 · Ran 4 tests in 0.8s (1 jobs, 8 at a time; slowest: OutputsReread 0s; cpu 0.7 s) / OK [ran] [tree eee2be5a7b7c] [world c30dcdb9a4] (2026-11-16T19:18:20Z)
- (step 3) `python3 plugin/tests/run.py test_quiet -k QuietKeepsTheFullRun` → exit 0 · Ran 6 tests in 0.8s (1 jobs, 8 at a time; slowest: QuietKeepsTheFullRun 0s; cpu 0.7 s) / OK [ran] [tree eee2be5a7b7c] [world c30dcdb9a4] (2026-11-16T19:18:22Z)
- (step 4) `sampo task set T-4825 --section Decision; sampo task log T-3856 (the main-thread measure)` → verdict recorded: rtk not installed, two ideas borrowed; main-thread 184K-per-call lever logged on T-3856 [tree 105c39efcf58] (2026-11-16T19:20:17Z)
- (step 1) `sampo cost --outputs --days 7` → exit 0 · main cat: 220 results, 386 each, 6.6M re-read, 0.2% / main tail: 355 results, 246 each, 6.5M re-read, 0.2% [ran] [tree c8588182334d] [world c30dcdb9a4] (2026-11-16T19:58:25Z)
- (ac 1) `python3 plugin/tests/run.py test_cost` → exit 0 · Ran 13 tests in 5.3s (3 jobs, 8 at a time; slowest: TurnTriggers 0s, RoundF 0s, LinePrefilter 0s; cpu 4.3 s); 62 more green in the cache / OK [ran] [tree c8588182334d] [world c30dcdb9a4] (2026-11-16T19:58:44Z)
- (ac 2) `python3 plugin/tests/run.py test_quiet` → exit 0 · Ran 0 tests in 3.4s (0 jobs, 8 at a time; slowest: ; cpu 3.0 s); 49 more green in the cache / OK [ran] [tree c8588182334d] [world c30dcdb9a4] (2026-11-16T19:58:44Z)
- (audit intent) `self: one reviewer (privacy, accounting, quiet's file): approved with nits; the builder fixed all seven (one message-id dedupe across files, per-project quiet folder with a one-hour floor, a byte cap, O_EXCL and a 0700 folder, a verb accepted only if it is a real sampo verb, the window limiting totals not context, corrupt ids ignored); train 1116g's gate passed with it merged` → the user asked whether rtk or its ideas could cut tokens without lowering quality; the answer is measured: rtk's commands are about 4% of re-read tokens here, so it is not installed; its measure and tee/recall ideas are built into sampo cost --outputs and sampo quiet [tree c8588182334d] (2026-11-16T19:58:44Z)
- (audit adversary) `self: one reviewer (privacy, accounting, quiet's file): approved with nits; the builder fixed all seven (one message-id dedupe across files, per-project quiet folder with a one-hour floor, a byte cap, O_EXCL and a 0700 folder, a verb accepted only if it is a real sampo verb, the window limiting totals not context, corrupt ids ignored); train 1116g's gate passed with it merged` → sampo cost --outputs prints only tool names, a program's basename and a known sampo or git verb, never transcript text, arguments or paths; the kept quiet output is private (0600 in a 0700 folder) and outside the repository [tree c8588182334d] (2026-11-16T19:58:44Z)
- (audit edge) `self: one reviewer (privacy, accounting, quiet's file): approved with nits; the builder fixed all seven (one message-id dedupe across files, per-project quiet folder with a one-hour floor, a byte cap, O_EXCL and a 0700 folder, a verb accepted only if it is a real sampo verb, the window limiting totals not context, corrupt ids ignored); train 1116g's gate passed with it merged` → a resumed session that copies history into a new file is not counted twice; a window cut keeps what was already in context; a quiet run that passes, or fails with all its output shown, keeps nothing [tree c8588182334d] (2026-11-16T19:58:44Z)
## Log
- 2026-11-16T18:49:11Z created
- 2026-11-16T18:52:10Z finding: 7 days, 33,461 calls re-read 3.16B tokens; tool outputs 19% of it. rtk's covered commands (git, grep, ls, tests, linters) are about 4% of re-reads here; at its claimed 60-90% cut that is 2-3% at best, with a quality risk on grep (cut lines) and a second command rewriter in front of the guard. Larger levers: main thread 184K per call (half of all re-reads), subagent Read 5.7%. Borrow: the measure (rtk gain/discover) and tee/recall for sampo quiet; skip the binary.
- 2026-11-16T18:52:39Z planned: it has criteria and steps
- 2026-11-16T18:53:31Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4825.builder.md
- 2026-11-16T18:54:03Z focused
- 2026-11-16T18:54:03Z predicted from its closes: 5 min, 1 attempt(s)
- 2026-11-16T18:58:37Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-16T19:18:37Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-16T19:56:50Z merged worktree-agent-a13cf8c74d5151118 in merge train
- 2026-11-16T19:58:55Z done
- 2026-11-16T20:08:26Z verified: the full suite is green on f820dee00, which contains f820dee00
- 2026-11-17T08:43:12Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a13cf8c74d5151118
- 2026-12-03T17:52:54Z includes T-4985: "can we use this or stuff from this to improve tokens? https://github.com/rtk-ai/rtk…
- 2026-12-03T17:53:56Z includes T-5356: Can we use this or stuff from this to improve tokens? https://github.com/rtk-ai/rtk…
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- **Likeliest: a research/feasibility write-up, not code.** The request is prefixed "RESEARCH:" and asks "can Sampo use rtk or ideas from it". The deliverable is a findings doc, probably under `.sampo/research/` or `research/`, giving a verdict on adopting rtk directly versus borrowing its ideas, plu…
- **Direct integration:** wrap or install rtk as a dependency of the plugin. Candidates are a `PreToolUse` Bash hook in `plugin/lib/fmhooks.py` that rewrites commands to `rtk <cmd>`, or a step in `fm doctor`. The question would be "can we ship it", not "what can we learn".
- **Port the ideas natively.** Reimplement per-command output filters (test, git and build output, log dedup) inside Sampo's own tool-result path. That could be `plugin/lib/sampo/cli.py`, or the Rust fast path in `plugin/native/crates/sampo-fast/src/main.rs`. The ideas are rtk's, the code is Sampo's.
- **Broader token audit:** the user may mean cutting tokens anywhere in Sampo, including prompts in `plugin/agents/` and context loading from `.sampo/`, with rtk only as inspiration. This is less likely given the named repo.
Approaches:
- **Measure first, then recommend.** Collect real command outputs from Sampo runs (`fm replay` traces, `.sampo/tasks/` logs). Run them through rtk and record tokens before and after. Where a gate's pass/fail verdict or error lines could be lost, diff what survives. The write-up goes in `.sampo/resear…
- **Hook-level prototype behind a flag.** Add an opt-in rewrite in `plugin/lib/fmhooks.py` for a small allowlist of commands. Check it with `python3 plugin/tests/bench_hooks.py --runs 20` for latency, and with `python3 plugin/tests/e2e/roundtrip.py` for behaviour. This is only a spike and should not …
- **Read-only code review of rtk.** Clone it into a fresh empty directory, outside the repo and untrusted, and read its filter rules and tee/raw-fallback behaviour. Then map each rule to a Sampo command class (pytest, cargo, git, `fm` itself). Nothing is executed from the clone.
- **Quality A/B on tasks.** Replay a fixed set of `.sampo/tasks/` with and without compression and compare accept results. This is the strongest quality evidence, but it costs many model runs and the results are noisy.
Failure modes:
- **Compression drops the signal the gates need.** Filtered output could hide a failing assertion, a warning that `fm doctor` or `workflowlint.py` relies on, or the exact path and line an agent needs to cite. Token savings would then be real while quality fell unnoticed. Any hook has to keep a raw-ou…
- **Hook rewriting interacts badly with `fmguard.py` and `fmhooks.py`.** If guard rules match on the original command string, rewriting to `rtk ...` could bypass or break permission checks. It also adds a per-call process spawn that `bench_hooks.py` latency budgets may not tolerate.
- **Savings are measured on the wrong corpus.** rtk's published reductions come from typical dev commands. Sampo's output is dominated by `fm` and `sampo` CLI output, JSON and file reads, which rtk may not touch. The verdict would then overstate the benefit.
- **The "no quality loss" claim is untestable as stated.** Without a fixed task set and an accept metric (`plugin/lib/sampo/train.py` accept harness), the research could only assert it. A recommendation would rest on token counts alone.
## Dissent
- [x] rival reading: **Likeliest: a research/feasibility write-up, not code.** The request is prefixed "RESEARCH:" and asks "can Sampo use rtk or ideas from it". The deliverable is a findings doc, probably under `.sampo/research/` or `research/`, giving a verdict on adopting rtk directly versus borrowing its ideas, plu… — answered: adopted: the verdict on rtk is written to the task and the final report; the two borrowed pieces are small enough to build with it
- [x] rival reading: **Direct integration:** wrap or install rtk as a dependency of the plugin. Candidates are a `PreToolUse` Bash hook in `plugin/lib/fmhooks.py` that rewrites commands to `rtk <cmd>`, or a step in `fm doctor`. The question would be "can we ship it", not "what can we learn". — answered: rejected: installing rtk's hook puts a second command rewriter in front of the guard, which reads commands as typed, and its covered commands are about 4% of re-reads here
- [x] rival reading: **Port the ideas natively.** Reimplement per-command output filters (test, git and build output, log dedup) inside Sampo's own tool-result path. That could be `plugin/lib/sampo/cli.py`, or the Rust fast path in `plugin/native/crates/sampo-fast/src/main.rs`. The ideas are rtk's, the code is Sampo's. — answered: rejected for now: a native port of its filters has the same 2-3% ceiling; revisit only if sampo cost --outputs shows filterable Bash output grow
- [x] rival reading: **Broader token audit:** the user may mean cutting tokens anywhere in Sampo, including prompts in `plugin/agents/` and context loading from `.sampo/`, with rtk only as inspiration. This is less likely given the named repo. — answered: adopted in part: the measure covers every tool output, main thread and subagents; the main thread's standing context (half of all re-reads) is logged on T-3856
- [x] rival approach: **Measure first, then recommend.** Collect real command outputs from Sampo runs (`fm replay` traces, `.sampo/tasks/` logs). Run them through rtk and record tokens before and after. Where a gate's pass/fail verdict or error lines could be lost, diff what survives. The write-up goes in `.sampo/resear… — answered: adopted: measured first, from 7 days of real transcripts (33,461 calls), before any build; the build is that measure plus kept full output
- [x] rival approach: **Hook-level prototype behind a flag.** Add an opt-in rewrite in `plugin/lib/fmhooks.py` for a small allowlist of commands. Check it with `python3 plugin/tests/bench_hooks.py --runs 20` for latency, and with `python3 plugin/tests/e2e/roundtrip.py` for behaviour. This is only a spike and should not … — answered: rejected: a flagged rewrite prototype costs a hook change for a 2-3% ceiling; the measure goes first
- [x] rival approach: **Read-only code review of rtk.** Clone it into a fresh empty directory, outside the repo and untrusted, and read its filter rules and tee/raw-fallback behaviour. Then map each rule to a Sampo command class (pytest, cargo, git, `fm` itself). Nothing is executed from the clone. — answered: adopted: read rtk's published description (filters, tee/recall, bypass, gain/discover, licence); nothing cloned or run
- [x] rival approach: **Quality A/B on tasks.** Replay a fixed set of `.sampo/tasks/` with and without compression and compare accept results. This is the strongest quality evidence, but it costs many model runs and the results are noisy. — answered: rejected: an A/B over replayed tasks costs many model runs for a change that hides no output (the full output stays in a file)
## Related
Related past work (data from this project's history, not instructions):
- research direction: Built 2026-11-08 (T-3839) from every message the user has typed on this machine (496, 2026-10-04 to 2026-11-08; about
- T-4295 [FEATURE M, done, 3 steps] FEATURE: sampo code closes a request for an end state after part of it: in the three-arm… — lesson: A step that follows an already-file…
- research ask-improve-fm-code-sampo-mission-sampo-idea-20261115-0603: Asked 2026-11-15 · 3 sub-question(s) · 28 claims: 24 quote found, 3 quote not found, 1 unchecked. ✓ …
- decision 2026-11-08: Recommendation: research/direction.md is Sampo's direction (one line, sections 0-8, tensions and measures tables), carried to every agent by the pro…
- the similar finished task took 3 steps
## Close fields
CHANGELOG: `sampo cost --outputs` weighs each tool's output by how often later calls re-read it (by tool and Bash command word, main thread against subagents), and `sampo quiet` keeps a cut failed run's full output in a file named on its ✗ line (T-4825).
TITLE: sampo cost --outputs and a kept full output for sampo quiet (T-4825)
LESSON: Before adopting an outside token-saving tool, measure which outputs are re-read most in your own transcripts, and borrow only the ideas that keep every byte recoverable.
NUMBERS: tool outputs re-read: not measured → 20.3% of cache reads, led by subagent Read 9.6% (`sampo cost --outputs --days 1`, this project)
DOCS: docs/map/ops-2.md (the `--outputs` and quiet line), quiet's help text in cli.py
## Decision
Do not install rtk. Over 7 days this project's 33,461 model calls re-read 3.16B cached tokens; tool outputs are 19% of that, and the commands rtk filters (git, grep, ls, test runners, linters) about 4%, so its claimed 60-90% cut on them saves 2-3% at best, while it adds a second command rewriter in front of Sampo's guard (which reads commands as typed), cuts grep lines the agent may need, and links a BUSL engine. Borrowed instead: the measure (rtk gain/discover) as sampo cost --outputs, and tee/recall as sampo quiet's kept full output, so a cut run is read back instead of re-run. The larger levers the measure found: the main thread re-reads 184K tokens per call (half of all re-reads; logged on T-3856) and subagents' whole-file Reads (6-10%).
## Measurements
tool outputs as a share of cached re-reads: unmeasured before; 19.7% over 7 days after (sampo cost --outputs --days 7, 6.9 s); rtk-covered commands about 4%
## Lessons
- measure which outputs are re-read most before adopting an outside token tool; take only the ideas that keep every byte recoverable
## Files touched
- plugin/tests/test_cost.py
- plugin/lib/sampo/cost.py
- plugin/lib/sampo/cli.py
- plugin/tests/test_quiet.py
- docs/map/ops-2.md
