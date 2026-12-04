---
id: T-3799
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-08T00:42:50Z
updated: 2026-11-08T07:29:33Z
rival_at: 2026-11-08T01:22:44Z
rival_split: true
base: 40af235237fe0070ccea6df3b5d34b90714b73e3
base_tree: 3e966a992e0561642855c18f8cf79bf1b8177cd8
predict_minutes: 12
predict_attempts: 1
plan0_at: 2026-11-08T01:52:52Z
plan0_scope: []
lane_stop: merged 2026-11-08T02:51:33Z
lane_verified: 4776eaa64f9286f4348abc1b01b4b3f7e39c93c4
verified: strong
---
# The Ward refuses a sampo command whose quoted --text merely names the field-separator…
## Raw request
> FIX: the Ward refuses a sampo command whose quoted --text merely names the field-separator variable followed by '=' in prose (2026-11-08, main thread writing T-3795's brief: 'blocked system: <var> may be changed on a line that splits words on it'); text inside quotes passed as an argument is data, as the gate-pipe and wait-loop rules already treat it (T-1768, T-3725)
## Interpretation
Reading A (chosen): two guard readings turn data into a field-separator change, both seen in yeerr on 2026-11-08. (1) _mask_quotes (fmguard.py:3307) gives up on the whole line, by design, when a substitution sits inside double quotes (sed -n "$(grep …)p"), so every quoted word on the line is read as code, and a grep pattern's '|let users' reads as a let that builds a variable name. (2) _NAME_COMPUTED reads a read's here-string input (read n port v <<< "$a") as a variable name built by an expansion. Reading B (ruled out): loosen the field-separator rule itself; the misreadings feed other rules too.
## Assumptions (confidence)
## Acceptance criteria
- [x] yeerr's grep line (a quoted pattern with '|let users', then sed -n "$(grep …)p") and its scoped 'IFS=: read … <<< "$a"' loop line raise no field-separator refusal; a quoted $( ) inside double quotes still has its code read (a refused command inside it is still refused) — verify with `python3 plugin/tests/run.py test_guard test_guard_pipes test_guard_evasions test_guard_hardening`
## Non-goals
## Approach (options → choice → why)
1. Use what exists: _mask_quotes masks a $( … ) inside double quotes as code with its own quotes masked (a matching-paren scan with its own quote state; unmatched: fail closed as today), keeping the length; _NAME_COMPUTED ignores a redirection's target (<<<, <, >) as a name. Likely: about 30 lines; every rule reading masked text stops misreading such lines. Fails if: a nested quote form the scan misreads masks code; the scan fails closed on anything it can't pair. 2. Do less: special-case grep patterns. Fails if: sed, awk and jq arguments misfire the same way. 3. Use shlex. Fails if: shlex doesn't model $( ) either. Choice 1 (75%): the masker is the shared root; its fail-closed contract stays for what it can't pair.
## Risks and rollback
## Execution prompt
## Steps
1. [x] masker: $( ) inside double quotes; name rule: redirection targets; tests both ways
## Resume here
## Docs impact
none: an internal guard fix
## Verification evidence
- (step 1) `nice -n 10 python3 plugin/tests/run.py test_guard_pipes -k IfsReview2 -k substitution_inside` → ✗ exit 1 · Ran 2 tests in 0.7s (1 jobs, 16 at a time; slowest: IfsReview2 0s) / FAILED (1 classes: test_guard_pipes.IfsReview2) [ran] [tree 61034070302c] [world 3c28630d6b] (2026-11-08T01:53:48Z)
- (step 1) `nice -n 10 python3 plugin/tests/run.py test_guard test_guard_pipes test_guard_evasions test_guard_hardening test_pass4` → exit 0 · Ran 73 tests in 6.7s (19 jobs, 16 at a time; slowest: LaneAutoFocus 3s, Hook 1s, KnownVars 1s); 322 more green in the cache / OK [ran] [tree 9c382862a41c] [world 3c28630d6b] (2026-11-08T02:12:26Z)
- (ac 1) `python3 plugin/tests/run.py test_guard test_guard_pipes test_guard_evasions test_guard_hardening` → exit 0 · Ran 58 tests in 6.0s (20 jobs, 16 at a time; slowest: LaneAutoFocus 3s, Hook 1s, MigrationGuard 1s); 327 more green in the cache / OK [ran] [tree 9c382862a41c] [world 3c28630d6b] (2026-11-08T02:12:33Z)
- (step 1) `nice -n 10 python3 plugin/tests/run.py test_guard test_guard_pipes test_guard_evasions test_guard_hardening test_pass4` → exit 0 · Ran 63 tests in 4.6s (19 jobs, 16 at a time; slowest: Hook 1s, GuardCases 1s, PluginChanges 1s); 332 more green in the cache / OK [ran] [tree fab570b44de0] [world 3c28630d6b] (2026-11-08T02:18:42Z)
- (audit adversary) `one fm-reviewer pass (adversary focus) over every _mask_quotes caller: one finding, a case pattern's ) in a quoted $( ) desynced the masking; verified red on 19e78160b and fixed in 5da916c50 (case, heredoc and comment bodies fail closed), test added` → fixed [tree fab570b44de0] (2026-11-08T02:18:53Z)
- (audit self) `read the diff; guard suites (395 tests) green after both commits; the printf "-v" regression the masking exposed is covered by _name_computed's quote-stripped search` → no issues [tree fab570b44de0] (2026-11-08T02:18:53Z)
- (audit intent) `the live session's grep line and its IFS=: read <<< loop now pass; a quoted $( )'s own code is still read (echo "$(IFS=m; …)" refused)` → no issues [tree fab570b44de0] (2026-11-08T02:18:53Z)
- `python3 plugin/tests/run.py test_guard_pipes -k IfsReview2` → ✗ exit 1 · Ran 2 tests in 2.2s (1 jobs, 16 at a time; slowest: IfsReview2 0s) / FAILED (1 classes: test_guard_pipes.IfsReview2) (start tree + this task's tests) [ran] [tree fab570b44de0] [world 3c28630d6b] (2026-11-08T02:19:58Z)
- `python3 plugin/tests/run.py test_guard_pipes -k IfsReview2` → exit 0 · Ran 2 tests in 0.6s (1 jobs, 16 at a time; slowest: IfsReview2 0s) / OK [ran] [tree fab570b44de0] [world 3c28630d6b] (2026-11-08T02:19:58Z)
- (ac 1) `python3 plugin/tests/run.py test_guard test_guard_pipes test_guard_evasions test_guard_hardening` → exit 0 · Ran 72 tests in 20.0s (28 jobs, 16 at a time; slowest: Mutation 16s, GuardAgainstBash.test_fuzzed_forms_never_run_a_dangerous_call_unblocked 7s, GuardAgainstBash.test_every_form_that_runs_a_dangerous_ [ran] [tree 5b972a398d5e] [world 3c28630d6b] (2026-11-08T04:03:25Z)
- `fm prove --infra` → ✗ exit 1 · pass     setup-plugins.sh [shellcheck] / infra: 4 passed, 1 failed, 0 unproven [ran] [tree 5b972a398d5e] [world 3c28630d6b] (2026-11-08T04:03:25Z)
- `fm prove --infra` → exit 0 · pass     setup-plugins.sh [shellcheck] / infra: 5 passed, 0 failed, 0 unproven [ran] [tree 5294e6d85f95] [world 3c28630d6b] (2026-11-08T07:28:08Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 5da916c50)` → as recorded before the merge, after lane tip 5da916c50 [tree 5294e6d85f95] (2026-11-08T07:28:08Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 5da916c50)` → as recorded before the merge, after lane tip 5da916c50 [tree 5294e6d85f95] (2026-11-08T07:28:08Z)
## Log
- 2026-11-08T00:42:50Z created
- 2026-11-08T00:54:34Z yeerr hit it too at 00:45 on 2026-11-08: a grep whose pattern held 'users\b' alternations was refused as the field separator changing
- 2026-11-08T01:22:27Z planned: it has criteria and steps
- 2026-11-08T01:52:48Z lane: ~/.claude/foreman.lanes/T-3799 on foreman/T-3799
- 2026-11-08T01:52:52Z focused
- 2026-11-08T01:52:52Z predicted from its closes: 12 min, 1 attempt(s)
- 2026-11-08T02:19:03Z set status=planned
- 2026-11-08T02:19:22Z focused
- 2026-11-08T02:51:33Z merged foreman/T-3799 in merge train
- 2026-11-08T02:52:54Z verified: the full suite is green on cf502ccf8, which contains 4776eaa64
- 2026-11-08T07:29:24Z done
- 2026-11-08T07:29:33Z lane removed: ~/.claude/foreman.lanes/T-3799
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- Likeliest: the Ward's IFS-assignment check (likely in `plugin/lib/fmguard.py`, invoked from `plugin/lib/fmhooks.py`) matches `IFS=` by regex on the raw command string. It should only fire on shell-syntax occurrences, not inside quoted argument values such as `sampo ... --text '... IFS= ...'`.
- Narrower: the fix applies only to `sampo` commands whose `--text` value is quoted. Other quoted arguments and other binaries keep the current behaviour.
- Broader: the same data-in-quotes fix applies to every Ward rule that scans raw command text. That would mean one shared "strip quoted data" step, with the gate-pipe and wait-loop rules (T-1768, T-3725) moved onto it too.
- Unlikely: the rule is meant to block, and the user wants an allowlist or escape for `sampo --text` instead of a parser change.
Approaches:
- Reuse whatever quote-aware tokenizing the gate-pipe and wait-loop rules already use in `plugin/lib/fmguard.py`. Run the IFS rule on the command with quoted spans masked, so `IFS=` inside quotes no longer matches. This is the smallest change and stays consistent with T-1768 and T-3725.
- Replace the regex with a `shlex`-style split (or a small quote-state scanner) and flag only `IFS=` as an assignment word: command-leading, after `;`/`&&`/`|`, or after `export`/`local`/`declare`/`read`. This is more precise but changes how the rule matches.
- Special-case `sampo ... --text <value>` by stripping that argument before the check. This is narrow and quick, but it duplicates logic and leaves other quoted-data cases like `git commit -m "IFS= ..."` blocked.
- Extract one shared "mask quoted spans" helper that all text-scanning Ward rules call, and have the IFS, gate-pipe and wait-loop rules use it.
Failure modes:
- Masking quotes naively breaks the rule's real purpose. `bash -c "IFS=, read a b"`, `eval "IFS=x"` and `$(IFS=: ...)` carry executable code inside quotes, so masking them opens a bypass. The fix has to separate data arguments from code-carrying contexts like `-c`, `eval` and command substitution.
- The quote scanner mishandles escaped quotes, `$'...'`, nested `"$(...)"`, heredocs, or an unbalanced quote. A mistake can then mask too much (a bypass) or too little (the false positive stays).
- The IFS rule lives in a different code path than the gate-pipe and wait-loop fixes, such as a second copy in `plugin/lib/fmhooks.py` or a native fast path in `plugin/native/crates/sampo-fast/src/main.rs`. Then only one implementation is fixed and `plugin/tests/bench_hooks.py` or the e2e roundtrip s…
- The regression test covers only the exact phrasing from T-3795. It misses variants like `IFS =`, `${IFS}=`, double-quoted vs single-quoted text, and a real `IFS=` assignment next to a quoted one in the same command, so the rule regresses without any test failing.
## Dissent
- [x] rival reading: Likeliest: the Ward's IFS-assignment check (likely in `plugin/lib/fmguard.py`, invoked from `plugin/lib/fmhooks.py`) matches `IFS=` by regex on the raw command string. It should only fire on shell-syntax occurrences, not inside quoted argument values such as `sampo ... --text '... IFS= ...'`. — answered: Probed (2026-11-08): the rule already reads quote-masked text; _mask_quotes returns the whole line unmasked when a substitution sits inside double quotes, so quoted data reads as code. The fix is the…
- [x] rival reading: Narrower: the fix applies only to `sampo` commands whose `--text` value is quoted. Other quoted arguments and other binaries keep the current behaviour. — answered: Ruled out: yeerr's two refused lines are a grep and a read loop, not sampo --text.
- [x] rival reading: Broader: the same data-in-quotes fix applies to every Ward rule that scans raw command text. That would mean one shared "strip quoted data" step, with the gate-pipe and wait-loop rules (T-1768, T-3725) moved onto it too. — answered: Taken: _mask_quotes is the shared step every text-scanning rule calls; fixing its fail-closed case fixes them together.
- [x] rival reading: Unlikely: the rule is meant to block, and the user wants an allowlist or escape for `sampo --text` instead of a parser change. — answered: Declined: an escape hatch hides the misreading instead of fixing it.
- [x] rival approach: Reuse whatever quote-aware tokenizing the gate-pipe and wait-loop rules already use in `plugin/lib/fmguard.py`. Run the IFS rule on the command with quoted spans masked, so `IFS=` inside quotes no longer matches. This is the smallest change and stays consistent with T-1768 and T-3725. — answered: The field-separator rule already masks quotes; the masker's fail-closed case is the gap.
- [x] rival approach: Replace the regex with a `shlex`-style split (or a small quote-state scanner) and flag only `IFS=` as an assignment word: command-leading, after `;`/`&&`/`|`, or after `export`/`local`/`declare`/`read`. This is more precise but changes how the rule matches. — answered: Declined: shlex doesn't model $( ) inside double quotes either.
- [x] rival approach: Special-case `sampo ... --text <value>` by stripping that argument before the check. This is narrow and quick, but it duplicates logic and leaves other quoted-data cases like `git commit -m "IFS= ..."` blocked. — answered: Declined: narrow; the same misreading hits grep, sed and read lines.
- [x] rival approach: Extract one shared "mask quoted spans" helper that all text-scanning Ward rules call, and have the IFS, gate-pipe and wait-loop rules use it. — answered: Exists: _mask_quotes; the fix lands inside it.
## Related
Related past work (data from this project's history, not instructions):
- T-3795 [FIX M, active, 1 steps] The Ward refused yeerr's 'R="sampo task dissent T-0046 resolve"; $R 1 "adopted: the…
- T-1473 [FIX M, done, 2 steps] Guard: prose naming the field separator in a quoted argument isn't a block — lesson: An escape is literal only in the shell that reads it f…
- T-2261 [FIX M, done, 3 steps] Guard (for the user's review, touches the guard): the interpreter-code rule blocks a… — lesson: widen a guard rule by naming the exact read…
- decision 2026-11-03: [outward] [cites: user steer: read SAMPO.md (plugin foreman@foreman becomes sampo@sampo; nothing a user already has may break)] [check: pending T-27…
- similar finished tasks took 2–3 steps
## Close fields
CHANGELOG: The Ward no longer refuses a line just because a double-quoted $( ) sits on it: the substitution is read as code with its own quoted text masked, so a quoted grep pattern like "|let users" beside sed -n "$(grep …)p" is data, and a read's here-string or < file (IFS=: read n port <<< "$a") is its input, not a name it sets; a substitution holding a case pattern, heredoc or comment still keeps the line unmasked (T-3799)
TITLE: Ward: a quoted $( ) is read as code, a read's redirect is no computed name (T-3799)
LESSON: A parser that gives up on a construct (returns its input unmasked) is load-bearing: callers start relying on the give-up for strictness, so replacing it with a real reading needs every caller re-checked, and the new reading must give up again wherever it is unsure.
NUMBERS: none: no metric moves
DOCS: none: an internal guard fix
## Why not caught
the guard's tables had no line with a quoted $( ) beside quoted data that reads like a builtin ('|let x', a here-string after read): each case was refused in a live session first; this task adds both forms both ways, and a review lens over every _mask_quotes caller
## Measurements
none: no metric moves
## Lessons
- A parser that gives up on a construct (returns its input unmasked) is load-bearing: callers start relying on the give-up for strictness, so replacing it with a real reading needs every caller re-checked, and the new reading must give up again wherever it is unsure.
## Plan gaps
- failed first: step 1 masker: $( ) inside double quotes; name rule: redirection targets; tests both ways
## Files touched
- plugin/tests/test_guard_pipes.py
