---
id: T-8285
type: FIX
tier: M
status: active
priority: normal
scope: [plugin/lib/sampo/hooks.py, plugin/hooks/compact, plugin/tests/test_compact.py, plugin/tests/test_hooks.py]
depends_on: []
source: discovered
created: 2026-11-29T23:25:14Z
updated: 2026-12-03T14:16:31Z
asked: derived
batch: [T-4565, T-8132]
planned_by: run-plan
plan_verify: [python3 plugin/tests/run.py test_compact, python3 plugin/tests/run.py test_hooks]
rival_at: 2026-12-02T11:17:29Z
rival_split: true
lane_branch: worktree-wf_26d65610-899-109
base: 2b73589b7ccded85c4ea91da2528b7c7fd872afa
base_tree: 07c8d01cc3c5d2ca76849f8987e1eecd9c4ed7c3
lane_born: 2026-12-02T16:44:09Z
predict_minutes: 52
predict_attempts: 1
plan0_at: 2026-12-02T16:44:13Z
plan0_scope: [plugin/lib/sampo/hooks.py, plugin/hooks/compact, plugin/tests/test_compact.py, plugin/tests/test_hooks.py]
builder_model: haiku
run_kept: ~/.claude/foreman.lanes/T-8285
recoveries: [run_unfinished@2026-12-02T17:19:13Z]
review_tree: 6a51ea0020fd
changes_asked: a680d7037ec62d981
changes_asked_at: 2026-12-02T17:28:17Z
changes_asked_tree: 6a51ea0020fd
builder: 2026-12-03T06:05:37Z
builder_proc: archbox-hardened|pid:[4026531836]|70132|36316
lane: ~/.claude/foreman/.claude/worktrees/wf_26d65610-899-109
base_note: Calibration: this plan states Choice 65% where FIX M closes (506) held on the first finish 91% of the time: 26 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
lane_started: 2026-12-03T08:29:37Z
reviewed_tip: f46f9e6ae9bc95efaa89a268cf843b48d123a37a
ptier: risky
ptier_why: hook, guard, schema or migration path: plugin/hooks/compact
accepted_tip: f46f9e6ae9bc95efaa89a268cf843b48d123a37a
accepted_at: 1796307392.0
---
# Batch: FIX: hooks._mask_quotes leaves an unter…; Compact hook: \S+ admits a pipe, so cat…
## Raw request
> T-4565: FIX: hooks._mask_quotes leaves an unterminated quote unmasked, so a pipe after a stray quote is read as a pipe inside the quote and a piped gate passes the refusal; test it and mask to the end of the line
> T-8132: FIX: compact hook: \S+ admits a pipe, so cat a|b counts as an explicit read and its output passes uncut; exclude | & ; < > from the file token
## Interpretation
Reading 1: do T-4565, T-8132 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-8285. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-4565: FIX: hooks._mask_quotes leaves an unterminated quote unmasked, so a pipe after a stray… works — verify with `python3 plugin/tests/run.py test_hooks -k unterminated_quote`
- [ ] T-8132: Compact hook: \S+ admits a pipe, so cat a|b counts as an explicit read and its output… works — verify with `python3 plugin/tests/run.py test_compact -k pipe_in_the_file_token`
## Non-goals
## Approach (options → choice → why)
1. use what exists: change _mask_quotes to mask an unterminated quote to the end of the line, and have the compact hook split its file token on | & ; < >; fails if: the mask change breaks a quote that closes on a later line. 2. do less: mask unterminated quotes only (T-4565) and leave the file-token regex; likely outcome: cat a|b still counts as an explicit read. 3. write a separate parser for the hook; fails if: the second parser disagrees with the gate's, so the two can be out of step. Choice 1 (65%): both members sit in the same quote and token handling, so one change in place fixes both and avoids a second parser.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/core.py, plugin/tests/test_lanes.py, plugin/tests/test_cost.py, plugin/lib/sampo/lanes.py, CHANGELOG.md; past FIXes T-6441, T-6668, T-6689, T-6705, T-6706.
## Execution prompt
## Steps
1. [x] T-4565: FIX: hooks._mask_quotes leaves an unterminated quote unmasked, so a pipe after a stray…
2. [x] T-8132: Compact hook: \S+ admits a pipe, so cat a|b counts as an explicit read and its output…
## Resume here
<!-- auto -->
- 2026-12-02T18:03:06Z steps 2/2 done
- git: foreman/T-8285; 4 uncommitted: plugin/hooks/compact, plugin/lib/sampo/hooks.py, plugin/tests/test_compact.py, plugin/tests/test_hooks.py
## Docs impact
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_hooks -k unterminated_quote` → exit 0 · Ran 1 tests in 5.4s (1 jobs, 14 at a time; slowest: GatePipe 0s; cpu 1.5 s) / OK [ran] [tree 6a51ea0020fd] [world c30dcdb9a4] (2026-12-02T16:48:32Z)
- (step 2) `python3 plugin/tests/run.py test_compact -k pipe_in_the_file_token` → exit 0 · Ran 1 tests in 4.3s (1 jobs, 14 at a time; slowest: Compact 0s; cpu 1.5 s) / OK [ran] [tree 6a51ea0020fd] [world c30dcdb9a4] (2026-12-02T16:48:41Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k unterminated_quote` → exit 0 · Ran 1 tests in 5.1s (1 jobs, 14 at a time; slowest: GatePipe 0s; cpu 1.5 s) / OK [ran] [tree 6a51ea0020fd] [world c30dcdb9a4] (2026-12-02T17:23:23Z)
- (ac 2) `python3 plugin/tests/run.py test_compact -k pipe_in_the_file_token` → exit 0 · Ran 1 tests in 5.2s (1 jobs, 14 at a time; slowest: Compact 1s; cpu 1.6 s) / OK [ran] [tree 6a51ea0020fd] [world c30dcdb9a4] (2026-12-02T17:23:32Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k unterminated_quote` → ✗ exit 1 · Ran 1 tests in 22.4s (1 jobs, 14 at a time; slowest: GatePipe 1s; cpu 7.4 s) / FAILED (1 classes: test_hooks.GatePipe) (start tree + this task's tests) [ran] [tree 6a51ea0020fd] [world c30dcdb9a4] (2026-12-02T17:24:08Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k unterminated_quote` → exit 0 · Ran 1 tests in 5.6s (1 jobs, 14 at a time; slowest: GatePipe 1s; cpu 1.5 s) / OK [ran] [tree 6a51ea0020fd] [world c30dcdb9a4] (2026-12-02T17:24:08Z)
- (ac 2) `python3 plugin/tests/run.py test_compact -k pipe_in_the_file_token` → ✗ exit 1 · Ran 1 tests in 20.4s (1 jobs, 14 at a time; slowest: Compact 1s; cpu 7.5 s) / FAILED (1 classes: test_compact.Compact) (start tree + this task's tests) [ran] [tree 6a51ea0020fd] [world c30dcdb9a4] (2026-12-02T17:24:38Z)
- (ac 2) `python3 plugin/tests/run.py test_compact -k pipe_in_the_file_token` → exit 0 · Ran 1 tests in 4.3s (1 jobs, 14 at a time; slowest: Compact 1s; cpu 1.6 s) / OK [ran] [tree 6a51ea0020fd] [world c30dcdb9a4] (2026-12-02T17:24:38Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k unterminated_quote` → exit 0 · Ran 1 tests in 12.2s (1 jobs, 14 at a time; slowest: GatePipe 1s; cpu 1.6 s; waited 5 s of 12 s wall for a slot (43%), 5 s summed over jobs) / OK [ran] [tree 89520f414d5d] [world c30dcdb9a4] (2026-12-02T18:04:08Z)
- (ac 2) `python3 plugin/tests/run.py test_compact -k pipe_in_the_file_token` → exit 0 · Ran 1 tests in 29.3s (1 jobs, 14 at a time; slowest: Compact 2s; cpu 1.8 s; waited 20 s of 29 s wall for a slot (69%), 20 s summed over jobs) / OK [ran] [tree 89520f414d5d] [world c30dcdb9a4] (2026-12-02T18:04:41Z)
- (ac 1) `cd ~/.claude/foreman/.claude/worktrees/wf_26d65610-899-109 && nice -n 15 python3 plugin/tests/run.py test_hooks -k unterminated_quote 2>&1 | tail -15` → exit 0 · Ran 1 tests in 15.9s (1 jobs, 16 at a time; slowest: GatePipe 0s; cpu 6.7 s) / OK [ran] [tree cb2a42befa26] [world c30dcdb9a4] (2026-12-03T14:15:47Z)
- (ac 2) `cd ~/.claude/foreman/.claude/worktrees/wf_26d65610-899-109 && nice -n 15 python3 plugin/tests/run.py test_compact -k pipe_in_the_file_token 2>&1 | tail -15` → exit 0 · Ran 1 tests in 8.5s (1 jobs, 16 at a time; slowest: Compact 1s; cpu 1.5 s; waited 6 s of 8 s wall for a slot (66%), 6 s summed over jobs) / OK [ran] [tree cb2a42befa26] [world c30dcdb9a4] (2026-12-03T14:15:57Z)
- (audit intent) `builder self-review at tip f46f9e6ae9; lead check: trunk merged, criteria re-run in the lane` → test_hooks -k unterminated_quote OK (1 test); test_compact -k pipe_in_the_file_token OK (1 test); diff matches both members [tree cb2a42befa26] (2026-12-03T14:16:23Z)
- (audit adversary) `builder self-review at tip f46f9e6ae9; lead check: trunk merged, criteria re-run in the lane` → read hooks.py _mask_quotes/_mask_shell_quotes as adversary: unterminated quote falls back to per-line masking so a pipe after a stray quote is no longer hidden; length-preserving spans; escapes, comments, dollar-quote handled; no new exec or secret path; no secfindings for T-8285 [tree cb2a42befa26] (2026-12-03T14:16:24Z)
- (audit edge) `builder self-review at tip f46f9e6ae9; lead check: trunk merged, criteria re-run in the lane` → edge: no-quote hot path unchanged; multi-line valid quotes masked; unterminated quote per-line; trailing backslash slice safe; criteria pass [tree cb2a42befa26] (2026-12-03T14:16:25Z)
## Log
- 2026-11-29T23:25:14Z created
- 2026-11-30T02:54:06Z planning pass: wrote approach, criteria from one model call
- 2026-11-30T02:54:24Z planning pass: scope plugin/lib/sampo/hooks.py, plugin/hooks/compact, plugin/tests/test_compact.py, plugin/tests/test_hooks.py
- 2026-12-02T16:32:47Z planning pass: wrote dissent from one model call
- 2026-12-02T16:44:09Z lane: ~/.claude/foreman.lanes/T-8285 on foreman/T-8285
- 2026-12-02T16:44:13Z focused
- 2026-12-02T16:44:13Z predicted from its closes: 52 min, 1 attempt(s)
- 2026-12-02T17:23:00Z criterion 2 verify: `python3 plugin/tests/run.py test_compact_hook -k pipe_token` → `python3 plugin/tests/run.py test_compact -k pipe_in_the_file_token`
- 2026-12-02T17:23:01Z criterion 2 verify corrected: test_compact_hook/pipe_token do not exist; the covering test is test_compact.test_a_pipe_in_the_file_token_is_not_an_explicit_read
- 2026-12-03T06:02:54Z lane removed: ~/.claude/foreman.lanes/T-8285 (branch foreman/T-8285 kept: not merged)
- 2026-12-03T06:05:37Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-8285.builder.md
- 2026-12-03T08:21:04Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/wf_26d65610-899-109: its start point is now this checkout's (was 411e87d4a); work done in the other is not in this diff
- 2026-12-03T08:21:04Z focused
- 2026-12-03T08:28:21Z focused
- 2026-12-03T08:28:54Z focused
- 2026-12-03T14:16:16Z follow-ups settled: f-4c6a4fe0 captured T-10392
## Follow-ups captured
- [captured T-10392] FIX: FIX: compact hook crashes on non-dict stdin: json null or a list reaches pl.get and raises AttributeError (plugin/hooks/compact:95) (f-4c6a4fe0 discovered)
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- Two independent bug fixes in `plugin/lib/sampo/hooks.py`: (T-4565) `_mask_quotes` must mask an unterminated quote through end of line, so a `|` after a stray quote isn't treated as quoted and the piped-gate refusal still fires; (T-8132) the compact hook's file-token regex `\S+` must stop at `| & ; …
- Narrower reading: both live in the same function family (command parsing for gates and the compact hook), and share a tokenizer/mask helper, so one shared fix is expected. Likely not: the two tickets name different symbols.
- Possibly the compact hook lives in `plugin/hooks/` or a separate module (not `hooks.py`); the ticket says "compact hook", so the regex location needs a grep before assuming.
- "Mask to the end of the line" could mean replacing the remainder with mask characters (same length) vs. truncating; the former keeps offsets valid for downstream regexes.
Approaches:
- Edit `_mask_quotes` in place: when the scan reaches end of line (or string) while still inside a quote, fill the rest with the mask char, preserving length. Add tests in `plugin/tests/` for `echo "a | b`, `echo 'a | b`, and a balanced case to confirm no regression.
- For T-8132, change the file-token pattern from `\S+` to `[^\s|&;<>]+` in the compact hook's explicit-read detector; add tests for `cat a|b` (should not count as explicit read, or count only `a`), `cat a b`, and `cat a; ls`.
- Run `_mask_quotes` before the explicit-read regex so quoted pipes don't split tokens; this couples the two fixes but handles `cat "a|b"` (a legal filename) correctly.
- Land as two separate commits/tasks (T-4565, T-8132) since each has its own test and gate; run `python3 -m pytest -q` and `python3 plugin/tests/run.py` after each.
Failure modes:
- Multi-line input: "to the end of the line" vs. the whole command string. If `_mask_quotes` processes a multi-line command, a stray quote on line 1 must not swallow line 2, or legitimate pipes later are masked and gates are bypassed in the other direction. Newline handling is the thing to check.
- Escaped quotes and mixed quotes: `\"`, `'it"s'`, and `$'...'` may already be handled by the existing state machine; a fix that only adds an end-of-input fill may mis-handle a backslash-terminated final char or apostrophes in prose, causing false refusals.
- Over-tightening `[^\s|&;<>]+` rejects legitimate paths: quoted filenames containing those characters (`cat "a|b"`), or `2>&1` / `&&` adjacent to a filename (`cat a&&ls`) now split differently, so the token may change which file is counted as read and alter the cut/pass decision for existing compact…
- A second copy of the regex or mask logic elsewhere (e.g. `plugin/lib/fmguard.py`, `plugin/native/crates/sampo-fast/src/main.rs`, the Rust fast path) keeps the old behaviour, so the Python fix passes tests while the native hook path (`bench_hooks.py`, `fm replay`) still lets the pipe through.
## Dissent
- [x] rival reading: Two independent bug fixes in `plugin/lib/sampo/hooks.py`: (T-4565) `_mask_quotes` must mask an unterminated quote through end of line, so a `|` after a stray quote isn't treated as quoted and the piped-gate refusal still fires; (T-8132) the compact hook's file-token regex `\S+` must stop at `| & ; … — answered: adopted: these are two defects, each with its own test and criterion, though the approach fixes them in one place. (Rival #1: two independent fixes in hooks.py, one for the unterminated quote and one…
- [x] rival reading: Narrower reading: both live in the same function family (command parsing for gates and the compact hook), and share a tokenizer/mask helper, so one shared fix is expected. Likely not: the two tickets name different symbols. — answered: rejected: the tickets name different symbols, _mask_quotes and the compact file-token regex, so a shared fix is not assumed. Each is fixed where its own symbol sits. (Rival #2: the two share a helper…
- [x] rival reading: Possibly the compact hook lives in `plugin/hooks/` or a separate module (not `hooks.py`); the ticket says "compact hook", so the regex location needs a grep before assuming. — answered: adopted: the compact hook's location is grepped before the edit, since the skeleton names plugin/hooks/compact but the regex may sit elsewhere. (Rival #3: the compact hook may live in plugin/hooks/ o…
- [x] rival reading: "Mask to the end of the line" could mean replacing the remainder with mask characters (same length) vs. truncating; the former keeps offsets valid for downstream regexes. — answered: adopted: masking runs to the end of the line with mask characters of the same length, so offsets stay valid for downstream regexes. (Rival #4: mask in place versus truncate.)
- [x] rival approach: Edit `_mask_quotes` in place: when the scan reaches end of line (or string) while still inside a quote, fill the rest with the mask char, preserving length. Add tests in `plugin/tests/` for `echo "a | b`, `echo 'a | b`, and a balanced case to confirm no regression. — answered: adopted: this is the in-place edit of choice 1. Tests cover an unterminated double-quoted pipe, an unterminated single-quoted pipe, and a balanced quote that must not change. (Rival #5: edit _mask_qu…
- [x] rival approach: Run `_mask_quotes` before the explicit-read regex so quoted pipes don't split tokens; this couples the two fixes but handles `cat "a|b"` (a legal filename) correctly. — answered: rejected: running the mask before the explicit-read regex would change how a quoted filename such as cat with a|b in quotes is read, which neither ticket asks for. Capture it as a follow-up. (Rival #…
## Related
Related past work (data from this project's history, not instructions):
- T-6841 [SECURITY M, done, 2 steps] Batch: core._git returns an empty string on fa…; sensitive() string stripping (core.py _… — lesson: A string-literal scanner needs a t…
- T-8418 [FIX M, done, 2 steps] Batch: Merged lanes become hand closes because…; A land leaves merged lanes for a hand c… — lesson: Blob equality proves content, not a fil…
- T-6738 [FEATURE M, blocked, 4 steps] Batch: Flaky test classes are read from the ru…; Express lane: perf and safety lanes are…; Flaky under load:…
- decision 2026-11-26: [costly] Parked T-6707 at a one-way, ambiguous step: T-5775: test first, plugin/tests/test_judgment.py class T5775WriteSourceIsNotADoor: classify a …
- similar finished tasks took 2–2 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_check.py, plugin/tests/test_affected_hubs.py, plugin/tests/test_affected_rules.py, plugin/tests/test_agents.py, plugin/tests/test_aud…
## Preflight
Changed in scope since this was planned (2026-11-29): plugin/lib/sampo/hooks.py, plugin/tests/test_hooks.py; re-ground the plan against them before editing
