---
id: T-4983
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-18T10:59:20Z
updated: 2026-11-27T12:45:01Z
base: 11a7f66f9f8e3f84947fe13f2052fe436efacc0a
base_tree: 1fa622173f77df8ae61ce312aba8cb3ef73f9bb1
predict_minutes: 68
predict_attempts: 1
plan0_at: 2026-11-18T12:03:14Z
plan0_scope: []
inferred_deps: [T-4931]
inferred_why: T-4931: named in its request
lane_stop: merged 2026-11-22T00:05:00Z
verified: strong
unproven: [meaning]
---
# Ward false block: _line_literals (fmguard.py ~10240) drops a name set once…
## Raw request
> Ward false block: _line_literals (fmguard.py ~10240) drops a name set once (S=/scratch/dir) when the bare word S appears anywhere else on the line, so 'S=/x; cat > $S/f <<EOF … EOF; sampo task set T-1 --file $S/f | tail -1; sampo capture "x" --tier S' is refused as an unbriefed write to an unknown path (repro: scratchpad t4932_try.py + t4932_vars.py; 'echo S' after also triggers). A bare mention should count only where it can write: a setter builtin's argument (read, declare, local, export, unset, mapfile, getopts, printf -v, let), for/select, arithmetic, NAME= / NAME+= / NAME[ — not an argument of a program like sampo; bash diff FORMS for each
> (a follow-up captured on T-4931)
## Interpretation
Reading 1 (chosen): the Ward's line-literal reader is over-cautious: a name's bare mention as an argument to an external program can't rebind it, so it shouldn't drop the literal. Reading 2: the bare-word check is right and callers should avoid one-letter names (rejected: the user's own scripts and Claude's use S, T, M as tier and type words daily, and the refusal names the wrong cause).
## Assumptions (confidence)
## Acceptance criteria
- [x] A name set once to a literal stays known when its only other mentions are whole words handed to an external program (sampo capture x --tier S): a write through $S/f is read as that path, not refused as unknown — verify with `python3 plugin/tests/run.py test_guard_overrefusal -k LineLiterals`
- [x] Every way the line could rebind or alias it still drops it, one table row each: read, for, select, declare/local/unset, getopts, mapfile, printf -v, let, (( )), ${S:=x}, a function defined on the line, a builtin or computed command word, the name inside a longer word or quoted text, set -- S, an alias or enable on the line; and an unquoted heredoc body that assigns it (S=; : <<EOF ${S:=rm} EOF; $S -rf ~ was let through) — verify with `python3 plugin/tests/run.py test_guard_overrefusal -k LineLiterals`
- [x] The guard suites stay green — verify with `python3 plugin/tests/run.py test_guard_cases test_guard_evasions test_guard_exec_vectors test_guard_hardening test_guard_overrefusal test_guard_pipes test_guard test_guard_sampo test_guard_verb test_guard_mine`
## Non-goals
## Approach (options → choice → why)
1) use what exists: _literals_hold (fmguard ~9850) already decides whether every command word on a line is an external program, an inert builtin or a keyword; gate a count-match on it: the literal holds when every bare mention is an exact argument word of such a command. Likely outcome: the false block goes, every rebind form stays dropped; fails if the tokenizer splits a word differently from the raw text, which only drops (safe). 2) do less: strip --flag S patterns from the text. Likely outcome: fixes --tier S only; fails on a positional S (sampo task new T S). 3) drop the bare-word check and rely on _seq_literals. Fails: lits also feed eval and sh -c readings and computed command names without the order check, so read S would pass (unsafe). 4) tokenize with spans and cut the inert spans. Likely outcome: the same answer as 1; fails on cost: a second span-keeping tokenizer to maintain. Choice 1 (85%): conservative by construction: any mention it can't account for keeps today's drop.
## Risks and rollback
## Execution prompt
## Steps
1. [x] Failing table: the false block and every rebind row (test_guard_overrefusal LineLiterals)
2. [x] _line_literals takes the line's commands; inert mentions counted; rows green
3. [x] Guard suites green; adversary audit of the relaxation
## Resume here
## Docs impact
docs/map/files-lib-5.md (fmguard line literals)
## Verification evidence
- `python3 plugin/tests/run.py test_guard_overrefusal -k LineLiterals` → ✗ exit 1 · Ran 3 tests in 3.9s (1 jobs, 8 at a time; slowest: LineLiterals 0s; cpu 3.2 s) / FAILED (1 classes: test_guard_overrefusal.LineLiterals) (start tree + this task's tests) [ran] [tree 5e79ec1a561f] [world c30dcdb9a4] (2026-11-18T12:15:43Z)
- `python3 plugin/tests/run.py test_guard_overrefusal -k LineLiterals` → exit 0 · Ran 3 tests in 1.2s (1 jobs, 8 at a time; slowest: LineLiterals 0s; cpu 0.8 s) / OK [ran] [tree 5e79ec1a561f] [world c30dcdb9a4] (2026-11-18T12:15:43Z)
- (step 1) `python3 plugin/tests/run.py test_guard_overrefusal -k LineLiterals` → exit 0 · Ran 4 tests in 0.9s (1 jobs, 8 at a time; slowest: LineLiterals 0s; cpu 0.7 s) / OK [ran] [tree 685b8c391a36] [world c30dcdb9a4] (2026-11-18T12:18:49Z)
- (step 2) `python3 plugin/tests/run.py test_guard_overrefusal -k LineLiterals` → exit 0 · Ran 4 tests in 0.9s (1 jobs, 8 at a time; slowest: LineLiterals 0s; cpu 0.7 s) / OK [ran] [tree 685b8c391a36] [world c30dcdb9a4] (2026-11-18T12:18:50Z)
- (ac 1) `python3 plugin/tests/run.py test_guard_overrefusal -k LineLiterals` → exit 0 · Ran 4 tests in 0.8s (1 jobs, 8 at a time; slowest: LineLiterals 0s; cpu 0.7 s) / OK [ran] [tree 685b8c391a36] [world c30dcdb9a4] (2026-11-18T12:18:51Z)
- (ac 2) `python3 plugin/tests/run.py test_guard_overrefusal -k LineLiterals` → exit 0 · Ran 4 tests in 0.8s (1 jobs, 8 at a time; slowest: LineLiterals 0s; cpu 0.7 s) / OK [ran] [tree 685b8c391a36] [world c30dcdb9a4] (2026-11-18T12:18:53Z)
- (ac 3) `python3 plugin/tests/run.py test_guard_cases test_guard_evasions test_guard_exec_vectors test_guard_hardening test_guard_overrefusal test_guard_pipes test_guard test_guard_sampo test_guard_verb test_guard_mine` → exit 0 · Ran 603 tests in 388.9s (137 jobs, 8 at a time; slowest: ScriptReadSpeed 16s, Mutation 15s, AllowCorpus.test_an_inherited_pythonpath_doesnt_change_the_replay 9s; cpu 165.5 s; waited 383 s of 389 s wall for a slot (99%), 2838 s summed over jobs; left free slots to others: a priority run 83 s of 389 s wall); 22 more green in the cache / OK [ran] [tree 685b8c391a36] [world c30dcdb9a4] (2026-11-18T12:25:22Z)
- (step 3) `python3 plugin/tests/run.py test_guard_cases test_guard_evasions test_guard_exec_vectors test_guard_hardening test_guard_overrefusal test_guard_pipes test_guard test_guard_sampo test_guard_verb test_guard_mine` → exit 0 · Ran 76 tests in 110.2s (34 jobs, 8 at a time; slowest: Latency 7s, AllowCorpus.test_every_everyday_command_passes 4s, NativeBuild 4s; cpu 31.3 s; waited 104 s of 110 s wall for a slot (95%), 775 s summed over jobs; left free slots to others: a priority run 36 s of 110 s wall); 549 more green in the cache / OK [ran] [tree 685b8c391a36] [world c30dcdb9a4] (2026-11-18T12:27:12Z)
- (audit intent) `read the three criteria and the captured false block (T-4931's script: S=/scratch, cat > $S/f <<EOF, a pipe, sampo capture --tier S) against the diff` → met: the captured line now passes (the write resolves to the scratch path) and the plain-word rows pass; every rebind row stays refused; the heredoc bypass found while probing (S=; : <<EOF ${S:=rm} EOF; $S -rf ~) is refused; guard suites green [tree 685b8c391a36] (2026-11-18T12:27:32Z)
- (audit adversary) `one fm-reviewer pass on the diff, then probes run as table rows: decoy assignments, keyword prefixes, fd-name redirects on builtins, arithmetic, subscripts, heredoc bodies, functions, aliases, enable, computed command words` → held after two fixes: (1) the reviewer's line if true; then S=rm; fi; echo S=ls; env $S -rf ~ passed (echo's S=ls balanced the real assignment): a name with two NAME=literal words is never a literal and an assignment-shaped word never counts as inert; (2) time -p read S read -p as an external program: time's -p and -- are stripped. Both are table rows. Residual: lone decoys (echo X=ls with X unset) were credited before this change too; their args are still read as the command (rm-outside) [tree 685b8c391a36] (2026-11-18T12:27:32Z)
- (audit edge) `a quoted multiword argument, --tier=S, a comment naming the name, a name mentioned only in a redirect target or a here-string, a line with arithmetic, an inert builtin's {S}> redirect, an empty-literal name with a quoted-delimiter heredoc` → a quoted or --x=S word counts as plain; a comment, redirect target or here-string mention isn't an argument word, so the name drops as before (safe, only stricter); arithmetic lines get no relaxation; {S} words are never plain; a quoted-delimiter heredoc expands nothing and stays unflagged [tree 685b8c391a36] (2026-11-18T12:27:33Z)
- (audit adversary) `fm-reviewer (Sonnet) read each merge's net change on trunk foreman/build on 2026-11-21 (read-only; no test runs), lenses as named per task` → approve: no name is rebound through the bare-argument path in _line_literals/_inert_args; a count mismatch fails toward not-a-literal [tree 7f18b1f144a7] (2026-11-22T03:50:38Z)
- (ac 1) `python3 plugin/tests/run.py test_guard_overrefusal -k LineLiterals` → exit 0 · Ran 4 tests in 2.5s (1 jobs, 16 at a time; slowest: LineLiterals 0s; cpu 1.2 s) / OK [ran] [tree cee9961689ce] [world c30dcdb9a4] (2026-11-22T05:26:38Z)
- (ac 2) `python3 plugin/tests/run.py test_guard_overrefusal -k LineLiterals` → exit 0 · Ran 4 tests in 2.5s (1 jobs, 16 at a time; slowest: LineLiterals 0s; cpu 1.2 s) / OK [ran] [tree cee9961689ce] [world c30dcdb9a4] (2026-11-22T05:26:38Z)
- (ac 3) `python3 plugin/tests/run.py test_guard_cases test_guard_evasions test_guard_exec_vectors test_guard_hardening test_guard_overrefusal test_guard_pipes test_guard test_guard_sampo test_guard_verb test_guard_mine` → exit 0 · Ran 152 tests in 714.6s (82 jobs, 16 at a time; slowest: GuardAgainstBash.test_fuzzed_forms_never_run_a_dangerous_call_unblocked 25s, SameAsFm 22s, GuardFriction 18s; cpu 130.8 s; waited 683 s of 715 s wall for a slot (96%), 4887 s summed over jobs); 548 more green in the cache / OK [ran] [tree cee9961689ce] [world c30dcdb9a4] (2026-11-22T05:26:38Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 55be70f64)` → as recorded before the merge, after lane tip 55be70f64 [tree cee9961689ce] (2026-11-22T05:26:38Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 55be70f64)` → as recorded before the merge, after lane tip 55be70f64 [tree cee9961689ce] (2026-11-22T05:26:38Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 55be70f64)` → as recorded before the merge, after lane tip 55be70f64 [tree cee9961689ce] (2026-11-22T05:26:38Z)
## Log
- 2026-11-18T10:59:20Z created
- 2026-11-18T12:02:02Z lane: ~/.claude/foreman.lanes/T-4983 on foreman/T-4983
- 2026-11-18T12:02:20Z set tier=M
- 2026-11-18T12:02:20Z planned: it has criteria and steps
- 2026-11-18T12:03:14Z focused
- 2026-11-18T12:03:14Z predicted from its closes: 68 min, 1 attempt(s)
- 2026-11-18T12:12:42Z steer: widened to the heredoc bypass found while probing: S=; : <<EOF / ${S:=rm} / EOF; $S -rf ~ passed the Ward (a builtin expands its heredoc in this shell; checked in bash). Same function, same question (can the line rebind the name), AC 2's table gains its rows
- 2026-11-18T12:12:43Z criterion 2 text: Every way the line could rebind or alias it still drops it, one table row each: read, for, select, declare/local/export/unset, getopts, mapfile, printf -v, let, (( )), ${S:=x}, a function defined on the line, a builtin or computed command word, the name inside a longer word or quoted text, set -- S, an alias or enable on the line → Every way the line could rebind or alias it still drops it, one table row each: read, for, select, declare/local/unset, getopts, mapfile, printf -v, let, (( )), ${S:=x}, a function defined on the line, a builtin or computed command word, the name inside a longer word or quoted text, set -- S, an alias or enable on the line; and an unquoted heredoc body that assigns it (S=; : <<EOF ${S:=rm} EOF; $S -rf ~ was let through)
- 2026-11-18T12:15:51Z scope: docs/map/files-lib-5.md is the guard's map line for this change
- 2026-11-21T21:03:03Z merged foreman/T-4983 in merge train
- 2026-11-21T21:20:26Z land: close refused: T-4983 not finished, nothing ran: 1 thing missing; why-not-caught missing: --why-not-caught "<the test, gate or guard that would have caught it earlier>" (or "none: <why>"); it becomes a follow-up; its lane is kept @ 60489e4f26b0 55be70f64 5655358fee6c
- 2026-11-22T00:05:00Z merged foreman/T-4983 in merge train
- 2026-11-22T00:37:00Z land --merged: left active: the trunk's gates are red, so no close rides on them: gate lock held by sampo check (pid 19982); waiting; sampo check: the load is sustained (39.2 over 5 minutes, 16 CPUs); going ahead, with a longer timeout
- 2026-11-22T01:59:20Z land: close refused: T-4983 not finished, nothing ran: 1 thing missing; why-not-caught missing: --why-not-caught "<the test, gate or guard that would have caught it earlier>" (or "none: <why>"); it becomes a follow-up; its lane is kept @ 60489e4f26b0 55be70f64 c17377dad809
- 2026-11-22T02:43:32Z land: close refused: T-4983 not finished, nothing ran: 1 thing missing; why-not-caught missing: --why-not-caught "<the test, gate or guard that would have caught it earlier>" (or "none: <why>"); it becomes a follow-up; its lane is kept @ 60489e4f26b0 55be70f64 022bffa543a5
- 2026-11-22T05:26:46Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T05:26:54Z done
- 2026-11-22T05:27:01Z committed 6be08f992 (1 file)
- 2026-11-22T05:27:05Z lane removed: ~/.claude/foreman.lanes/T-4983
- 2026-11-27T12:45:01Z not reverted for test_big_tiers.TiersUnchanged, test_cli.HelpRegistrations, test_design_lint.Site, test_docexamples.DocExamples, test_docs.PluginFiles, test_kalevala_landed.Landed, test_map_room.MapRoom, test_night.KalevalaNight, 8 left out: already fail on 41b4738bc's first parent (trunk-red)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3803 [FIX S, done, 1 steps] Ward: a value spelled like a variable's name (tier=S) no longer makes $S unknown, so a scratch write through it isn't refused as a project …
- research T-4811-review: Verdict** — approve with nits. I found no confirmed bypass. I had no way to run commands, so every finding comes from reading the code and none w…
- T-4934 [SECURITY M, planned, 3 steps] SECURITY: Ward misses bash arithmetic's recursive evaluation of a variable's value:…
- decision 2026-10-16: T-0275: a script over the guard's parse budget stays allowed after the literal scan, not refused
- the similar finished task took 1 steps
- start here (files T-3803 touched): CHANGELOG.md, plugin/tests/test_guard.py
## Close fields
CHANGELOG: The command guard no longer refuses a write through a name set once on the line (S=/scratch) just because the same letter is also a plain word given to a program (--tier S). It now also refuses a line whose built-in here-document assigns the name (S=; : <<EOF with ${S:=rm}, then $S -rf ~), which it used to let through.
TITLE: The guard keeps a set-once name through plain words (T-4983)
LESSON: A rule that drops a value on any mention must count each mention, never balance totals: a decoy word of the same shape (echo S=ls) balanced the real assignment until assignment-shaped words were kept out of the count.
NUMBERS: 4 tests, about 50 table rows; 621 guard tests green; 1 bypass found by hand (builtin heredoc) and 2 by review (time -p, a decoy NAME=literal argument), each now a row
DOCS: docs/map/files-lib-5.md (fmguard line literals)
INSIGHT: Three siblings decide whether a name holds (_line_literals, _prefix_vars's counts, _set_once); the false block needed two of them changed, and the heredoc gap sat in what all three skip: bodies stripped before reading.
DIFFERENTLY: Write the adversary rows (decoys of the same shape, keyword prefixes like time -p) before relaxing a count, not after the review.
## Why not caught
test_guard_overrefusal had no case of a name assigned once and then passed bare as an argument to an external program; the over-refusal corpus now has it (this task's tests)
## Measurements
4 tests, about 50 table rows; 621 guard tests green; 1 bypass found by hand (builtin heredoc) and 2 by review (time -p, a decoy NAME=literal argument), each now a row
## Lessons
- A rule that drops a value on any mention must count each mention, never balance totals: a decoy word of the same shape (echo S=ls) balanced the real assignment until assignment-shaped words were kept out of the count.
## Files touched
- plugin/tests/test_guard_overrefusal.py
