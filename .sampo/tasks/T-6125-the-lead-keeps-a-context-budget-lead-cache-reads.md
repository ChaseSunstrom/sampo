---
id: T-6125
type: FEATURE
tier: M
status: done
priority: urgent
scope: []
depends_on: []
source: user
created: 2026-11-23T03:32:06Z
updated: 2026-11-23T04:32:41Z
asked: verbatim
builder_model: haiku
base: f3ebe427d42e459c5b6f99d11e683a4f1d49fc8f
base_tree: 7c93bf8b21ae99656f9d3c1ef61db80ef4550119
predict_minutes: 42
predict_attempts: 1
plan0_at: 2026-11-23T03:41:55Z
plan0_scope: []
base_note: Calibration: this plan states Choice 70% where FEATURE M closes (857) held on the first finish 96% of the time: 26 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
pilot_for: 2026-11-23T04:18:32Z
pilot_done_for: 2026-11-23T04:18:32Z
pilot_done_tip: 4306b94376359f2e9524abfe1a2c2b1e4d84e62c
pilot_outcome: exception
reviewed_tip: 4306b94376359f2e9524abfe1a2c2b1e4d84e62c
ptier: risky
ptier_why: sensitive: plugin/lib/sampo/setup.py
accepted_tip: 4306b94376359f2e9524abfe1a2c2b1e4d84e62c
accepted_at: 1795407523.3
lane_stop: merged 2026-11-23T04:31:32Z
lane_stop_tip: 22dcb0ba6320a0898da24850a5059eabf48a7ba4
builder_returned: 2026-11-23T04:18:32Z
verified: strong
unproven: [docs]
---
# The lead keeps a context budget. Lead cache reads, at 186k median context, are the…
## Raw request
> FEATURE!: The lead keeps a context budget. Lead cache reads, at 186k median context, are the largest single cost in the system. (1) A large whole-file Read by the lead with no range gets the file's outline (sampo outline) and the ranges for the active task's touched symbols instead of the file. Sampo's own tool outputs over 6,000 characters go to a file plus a digest. (2) At a task boundary with context over a measured threshold (start at 120k), Sampo's state is checkpointed, the lead compacts, and it resumes from sampo next. (3) sampo cost shows lead context per turn and cost per landed change before and after. Builders get (1) too, for files over 400 lines.
> CONTEXT: the user (2026-11-22): "I don't want to just integrate headroom, but remake its features in sampo if it would actually be useful… that's what I mean when I say decrease cost and token spend… genuinely groundbreaking ideas". Measured over 48 h of this project's transcripts by scratchpad tokmeasure.py. Cost is in input-token equivalents: cache read 0.1, cache write 1.25 (5 m) or 2 (1 h), output 5.
> DONE-WHEN: a whole Read of a 2,000-line file by the lead returns the outline and touched ranges; a ranged Read passes untouched; the boundary compaction trigger fires over the threshold only at a task boundary :: python3 plugin/tests/run.py test_hooks -k ContextBudget
## Interpretation
The lead's cache reads are 70% of its cost at 186k median context (265k p90), and its Read results average 32.6k characters; builders' Reads average 5.6k. Reading 1 (chosen): (1) the Read hook (hooks.py's Read branch near line 4184, beside T-6064's seen-read store, with the native fast path deferring this case to Python so both agree) answers a Read with no offset and no limit of a source file longer than 300 lines (lead) or 400 lines (a subagent: the payload carries agent_id) with a deny whose reason holds the file's outline (sampo outline's text, capped at 3k characters), the line ranges of the active task's touched symbols when a brief names them, and 'Read again with offset/limit, or limit: 100000 for the whole file'; a ranged Read, a file under the cap, a non-source file and a Read the user's own message names pass untouched, and a secret-looking path keeps its existing handling. (2) The lead's autoCompactWindow: Sampo's settings writer sets it for the lead from a measured threshold (start 120k; the agents already carry autoCompactWindow: 150000), after checking the installed Claude Code accepts the key, and the PreCompact/SessionStart compact path re-injects sampo next so the lead resumes. (3) sampo cost shows the lead's context per turn and cost per landed change before and after the change date. Reading 2: a hard cap that refuses large Reads outright; ruled out, a whole read must stay possible on purpose.
## Assumptions (confidence)
## Acceptance criteria
- [x] a whole Read of a 2,000-line source file by the lead is denied with the outline and the touched ranges; the same file read with offset/limit or limit 100000 passes; a 200-line file and a .md file pass; a subagent's cap is 400 lines; the native fast path and Python agree — verify with `python3 plugin/tests/run.py test_hooks -k ContextBudget`
- [x] the lead's autoCompactWindow is written by Sampo's settings writer only when the installed Claude Code knows the key, and sampo cost prints lead context per turn before and after — verify with `python3 plugin/tests/run.py test_cost -k LeadContext`
- [x] Sampo's own tool outputs over 6,000 characters go to a file plus a digest: they run through Bash, where compact-output (on) cuts them; T-6149 adds the shrinkers — verify with `sampo compact-output status`
- [x] the boundary compaction is Claude Code's autoCompactWindow, since a hook cannot run /compact: the PreCompact hook checkpoints the active task, and the post-compact SessionStart injects sampo next, so a compaction at any point resumes at the task boundary state — verify with `python3 plugin/tests/run.py test_hooks -k CompactResume`
## Non-goals
## Approach (options → choice → why)
1) Use what exists: hooks.py's Read branch and seen-read store (T-6064), sampo outline, the brief's touched-functions list, the agent frontmatter's autoCompactWindow, setup.py's settings writer, cost.py's per-session readers. fails if: the gate costs an extra turn for a file the model needed whole: the deny says how to read it whole in one call, and cost.py counts gate-then-whole-read pairs so the cap can rise if they are common. 2) Truncate the Read with updatedInput limit instead of deny. fails if: the model believes it saw the whole file. 3) Do less: outline gate only, no compaction window. fails if: context still grows from Bash output and conversation; the window is the bound on everything else. Choice 1 (70%).
## Risks and rollback
## Execution prompt
## Steps
1. [x] test-first: ContextBudget (lead and subagent caps, ranged pass, small and non-source pass, fast/Python equivalence) and LeadContext red on trunk
2. [x] Read gate in hooks.py with the native fast path deferring; outline and touched ranges in the reason
3. [x] autoCompactWindow for the lead via setup's settings writer behind a key check; cost.py lead context readout; docs/map line
## Resume here
<!-- auto -->
- 2026-11-23T03:49:42Z step 3/3: autoCompactWindow for the lead via setup's settings writer behind a key check; cost.py lead context readout; docs/map line
- git: worktree-agent-a4778d58d33bdd48e; 5 uncommitted: plugin/lib/sampo/hooks.py, plugin/native/crates/sampo-fast/src/main.rs, plugin/tests/test_big_read.py, plugin/tests/test_cost.py, plugin/tests/test_hooks.py
- touched since last checkpoint: plugin/tests/test_hooks.py, .fm-scratch/mirror.py, plugin/native/crates/sampo-fast/src/main.rs, plugin/lib/sampo/hooks.py, plugin/tests/test_big_read.py
## Docs impact
docs/map/ops-2.md (read gate, lead readout, autoCompactWindow)
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_hooks -k ContextBudget` → ✗ exit 1 · Ran 7 tests in 6.7s (1 jobs, 16 at a time; slowest: ContextBudget 1s; cpu 5.4 s) / FAILED (1 classes: test_hooks.ContextBudget) [ran] [tree e0fb9d109f17] [world c30dcdb9a4] (2026-11-23T03:45:05Z)
- (step 1) `python3 plugin/tests/run.py test_hooks -k CompactResume` → ✗ exit 1 · Ran 1 tests in 17.6s (1 jobs, 16 at a time; slowest: CompactResume 1s; cpu 1.7 s; waited 15 s of 18 s wall for a slot (87%), 15 s summed over jobs) / FAILED (1 classes: test_hooks.CompactResume) [ran] [tree e0fb9d109f17] [world c30dcdb9a4] (2026-11-23T03:45:24Z)
- (step 1) `python3 plugin/tests/run.py test_cost -k LeadContext` → ✗ exit 1 · Ran 2 tests in 2.0s (1 jobs, 16 at a time; slowest: LeadContext 0s; cpu 1.2 s) / FAILED (1 classes: test_cost.LeadContext) [ran] [tree e0fb9d109f17] [world c30dcdb9a4] (2026-11-23T03:45:28Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k ContextBudget` → ✗ exit 1 · ... [19919 characters truncated] ... / n cwd(pl: &Obj) -> Option<String> {\n    match pl.get("cwd") {\n        Some(Value::String(s)) if !s.is_empty() … };\n            return unsafe { access(c.as_ptr(), 2) } == 0;\n        }\n        match p.parent() {\n            Some(q) => p = q,\n            None => return false,\n        }\n    }\n}\n\nextern "C" {\n    fn getuid() -> u32;\n    fn access(path: *const std::ffi::c_char, mode: std::ffi::c_int) -> std::ffi::c_int;\n    fn getloadavg(loads: *mut f64, n: std::ffi::c_int) -> std::ffi::c_int;\n    fn sysconf(name: std::ffi::c_int) -> std::ffi: [ran] [tree 083bd782e37e] [world c30dcdb9a4] (2026-11-23T03:47:54Z)
- (step 2) `python3 plugin/tests/run.py test_hooks -k ContextBudget` → exit 0 · Ran 7 tests in 1.3s (1 jobs, 16 at a time; slowest: ContextBudget 1s; cpu 1.1 s) / OK [ran] [tree 55954c27656a] [world c30dcdb9a4] (2026-11-23T03:48:40Z)
- (ac 4) `python3 plugin/tests/run.py test_hooks -k CompactResume` → exit 0 · Ran 1 tests in 1.5s (1 jobs, 16 at a time; slowest: CompactResume 0s; cpu 1.2 s) / OK [ran] [tree 14d6d4410bee] [world c30dcdb9a4] (2026-11-23T03:50:47Z)
- (step 3) `python3 plugin/tests/run.py test_hooks -k CompactResume` → exit 0 · Ran 1 tests in 1.5s (1 jobs, 16 at a time; slowest: CompactResume 0s; cpu 1.2 s) / OK [ran] [tree 14d6d4410bee] [world c30dcdb9a4] (2026-11-23T03:50:47Z)
- (step 3) `python3 plugin/tests/run.py test_hooks -k CompactResume` → exit 0 · Ran 1 tests in 1.6s (1 jobs, 16 at a time; slowest: CompactResume 0s; cpu 1.3 s) / OK [ran] [tree 14d6d4410bee] [world c30dcdb9a4] (2026-11-23T03:50:51Z)
- (ac 2) `python3 plugin/tests/run.py test_cost -k LeadContext` → exit 0 · Ran 2 tests in 2.3s (1 jobs, 16 at a time; slowest: LeadContext 0s; cpu 1.3 s) / OK [ran] [tree c6da9882cffb] [world c30dcdb9a4] (2026-11-23T03:51:42Z)
- (step 4) `python3 plugin/tests/run.py test_cost -k LeadContext` → exit 0 · Ran 2 tests in 1.7s (1 jobs, 16 at a time; slowest: LeadContext 0s; cpu 1.2 s) / OK [ran] [tree c6da9882cffb] [world c30dcdb9a4] (2026-11-23T03:52:30Z)
- (ac 3) `sampo compact-output status` → exit 0 · sampo: running the lane's own plugin at ~/.claude/foreman/.claude/worktrees/agent-a4778d58d33bdd48e / compact output: off (fm compact-output on to shorten big outputs, shadow to measure first) [ran] [tree c6da9882cffb] [world c30dcdb9a4] (2026-11-23T03:52:31Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k ContextBudget` → exit 0 · Ran 7 tests in 1.9s (1 jobs, 16 at a time; slowest: ContextBudget 1s; cpu 1.6 s) / OK [ran] [tree 7c470bd0d2a3] [world c30dcdb9a4] (2026-11-23T03:53:22Z)
- (step 2) `python3 plugin/tests/run.py test_big_read` → exit 0 · Ran 7 tests in 10.5s (1 jobs, 16 at a time; slowest: BigRead 1s; cpu 9.7 s) / OK [ran] [tree 7c470bd0d2a3] [world c30dcdb9a4] (2026-11-23T03:54:01Z)
- (step 4) `python3 plugin/tests/run.py test_setup` → exit 0 · Ran 33 tests in 25.6s (8 jobs, 16 at a time; slowest: InstallScript 3s, NoClaude 2s, SessionLink 1s; cpu 27.9 s); 42 more green in the cache / OK [ran] [tree 7c470bd0d2a3] [world c30dcdb9a4] (2026-11-23T03:54:28Z)
- (audit intent) `read hooks._context_budget, the compact SessionStart resume line, setup's autoCompactWindow behind a bundle key check, cost.lead_cache_read` → covers the read gate, compaction resume and readout; per-landed-change cost deferred to T-6153 [tree 7c470bd0d2a3] (2026-11-23T03:55:25Z)
- (audit adversary) `outline text from an untrusted file goes through c.plain_lines, names cut to 60 chars, whole outline capped at 2800; line count stops at cap+1; any exception logs and falls back to the old big-read path; a range, limit 100000 or allow_large always passes` → no new write or escalation; a crafted file can only shape a capped, sanitized deny reason [tree 7c470bd0d2a3] (2026-11-23T03:55:25Z)
- (audit edge) `md files never refused; non-source passes; subagent cap 400; native constants match and a stale native binary defers to Python` → covered by ContextBudget 7 tests and test_big_read [tree 7c470bd0d2a3] (2026-11-23T03:55:25Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k ContextBudget` → exit 0 · Ran 7 tests in 2.2s (1 jobs, 16 at a time; slowest: ContextBudget 1s; cpu 1.7 s) / OK [ran] [tree 7747a4f58a43] [world c30dcdb9a4] (2026-11-23T04:17:36Z)
- (step 2) `python3 plugin/tests/run.py test_fast_equiv` → exit 0 · Ran 0 tests in 3.7s (0 jobs, 16 at a time; slowest: ; cpu 3.4 s); 65 more green in the cache / OK [ran] [tree 7747a4f58a43] [world c30dcdb9a4] (2026-11-23T04:18:18Z)
- (audit intent) `re-review after park: read_ok in sampo-fast no longer returns allow for a non-word session id before the size gate; test_fast_equiv case updated to expect defer, new small-file case expects a decision` → native and Python agree; test_fast_equiv 65 OK built from the lane's source [tree 7747a4f58a43] (2026-11-23T04:18:41Z)
- (audit adversary) `a non-word id now reaches the size gate instead of an early allow: strictly more denial, no new allow path` → safe [tree 7747a4f58a43] (2026-11-23T04:18:42Z)
- (audit edge) `word ids keep the read-store check; uncountable file defers to Python` → covered [tree 7747a4f58a43] (2026-11-23T04:18:42Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k ContextBudget` → exit 0 · Ran 7 tests in 1.9s (1 jobs, 16 at a time; slowest: ContextBudget 1s; cpu 1.6 s) / OK [ran] [tree 9037ec90b585] [world c30dcdb9a4] (2026-11-23T04:32:00Z)
- (ac 2) `python3 plugin/tests/run.py test_cost -k LeadContext` → exit 0 · Ran 2 tests in 1.2s (1 jobs, 16 at a time; slowest: LeadContext 0s; cpu 1.0 s) / OK [ran] [tree 9037ec90b585] [world c30dcdb9a4] (2026-11-23T04:32:00Z)
- (ac 3) `sampo compact-output status` → exit 0 · compact output: on (new sessions shorten Bash outputs over 6,000 characters) [ran] [tree 9037ec90b585] [world c30dcdb9a4] (2026-11-23T04:32:00Z)
- (ac 4) `python3 plugin/tests/run.py test_hooks -k CompactResume` → exit 0 · Ran 1 tests in 2.4s (1 jobs, 16 at a time; slowest: CompactResume 1s; cpu 1.5 s) / OK [ran] [tree 9037ec90b585] [world c30dcdb9a4] (2026-11-23T04:32:00Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 4306b9437)` → as recorded before the merge, after lane tip 4306b9437 [tree 9037ec90b585] (2026-11-23T04:32:00Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 4306b9437)` → as recorded before the merge, after lane tip 4306b9437 [tree 9037ec90b585] (2026-11-23T04:32:00Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 4306b9437)` → as recorded before the merge, after lane tip 4306b9437 [tree 9037ec90b585] (2026-11-23T04:32:00Z)
## Log
- 2026-11-23T03:32:06Z created
- 2026-11-23T03:41:39Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6125.builder.md
- 2026-11-23T03:41:55Z focused
- 2026-11-23T03:41:55Z predicted from its closes: 42 min, 1 attempt(s)
- 2026-11-23T03:55:00Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, lenses
- 2026-11-23T03:55:01Z lane pilot: a git attributes file names a driver: .gitattributes sets merge=sampo-map, which the git config defines (git would run it in the pilot's own calls)
- 2026-11-23T04:11:08Z left out of a merge train: its merge turns the repo-shape classes red (test_fast_equiv.Reads)
- 2026-11-23T04:13:05Z land: parked: its merge turns the repo-shape classes red (test_fast_equiv.Reads)
- 2026-11-23T04:18:32Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, lenses)
- 2026-11-23T04:18:33Z lane pilot: a git attributes file names a driver: .gitattributes sets merge=sampo-map, which the git config defines (git would run it in the pilot's own calls)
- 2026-11-23T04:31:32Z merged worktree-agent-a4778d58d33bdd48e in merge train
- 2026-11-23T04:32:14Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-23T04:32:25Z done
- 2026-11-23T04:32:25Z land: close commit pending
- 2026-11-23T04:32:39Z committed 09e18d13c (1 file)
- 2026-11-23T04:32:40Z land: close committed
- 2026-11-23T04:32:41Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a4778d58d33bdd48e
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6149 [FEATURE M, planned, 3 steps] Native output compression: delta reruns, JSON and log shrinkers, fetch saved output by part (Headroom's features remade)
- T-5597 [PERFORMANCE M, done, 4 steps] Big-Read auto-limit: a refused whole-file Read over the size cap is rewritten through… — lesson: A refusal that a mode can route ar…
- T-5501 [CLEAN M, planned, 2 steps] The agents lose the old Foreman prefix: sampo:builder, sampo:reviewer, sampo:recon,…
- decision 2026-11-02: Recommendation: Mission 5 builds three measured gaps (burden counts hook_success SessionStart context and splits it by source; a guard latency test …
- the similar finished task took 4 steps
## Close fields
CHANGELOG: The lead's whole reads of source files over 300 lines (400 for a subagent) are denied with the outline and the active task's symbol ranges, a compaction resumes from sampo next, and install sets autoCompactWindow when Claude Code knows the key (T-6125).
TITLE: The lead keeps a context budget (T-6125)
LESSON: A fixture dated in the future reads as no data where the reader filters files by mtime against a cutoff: anchor time fixtures to the wall clock.
NUMBERS: none: the lead readout needs a keeper compaction to produce a before and after figure; none measured yet.
DOCS: docs/map/ops-2.md (read gate, lead readout, autoCompactWindow)
LENSES: cost: one getsize per Read, a newline count up to 301 lines, outline only over the cap; error: any exception in _context_budget is logged and falls back to the existing refusal, fails closed; races: none (no shared state); test: test_hooks ContextBudget whole-read denial fails without the change; input: file path and file text are untrusted, read as data and capped
## Measurements
none: the lead readout needs a keeper compaction to produce a before and after figure; none measured yet.
## Lessons
- A fixture dated in the future reads as no data where the reader filters files by mtime against a cutoff: anchor time fixtures to the wall clock.
## Plan gaps
- failed first: step 1 test-first: ContextBudget (lead and subagent caps, ranged pass, small and non-source pass, fast/Pyt…
## Files touched
- plugin/tests/test_hooks.py
- plugin/tests/test_cost.py
- plugin/lib/sampo/hooks.py
- .fm-scratch/mirror.py
- plugin/native/crates/sampo-fast/src/main.rs
- plugin/tests/test_big_read.py
- plugin/lib/sampo/setup.py
- docs/map/ops-2.md
- plugin/tests/test_fast_equiv.py
